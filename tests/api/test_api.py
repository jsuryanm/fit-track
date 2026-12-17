import time
from datetime import UTC, datetime

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from services.api.auth import Verifier
from services.api.deps import current_user, get_s3, get_session, get_verifier
from services.api.main import app
from sqlalchemy.orm import Session

from ippt.db.models import Attempt, Base, Clip, Rep, User
from ippt.db.session import make_engine
from ippt.exceptions import AuthError
from ippt.points import station_points
from ippt.settings import Settings


@pytest.fixture
def engine():
    engine = make_engine("sqlite://")
    Base.metadata.create_all(engine)
    return engine


@pytest.fixture
def client(engine):
    def session_dep():
        with Session(engine) as s:
            yield s
            s.commit()

    with Session(engine) as s:
        alice, bob = User(cognito_sub="alice"), User(cognito_sub="bob")
        s.add_all([alice, bob])
        s.commit()
        ids = {"alice": alice.id, "bob": bob.id}

    who = {"sub": "alice"}

    def user_dep():
        with Session(engine) as s:
            return s.get(User, ids[who["sub"]])

    app.dependency_overrides[get_session] = session_dep
    app.dependency_overrides[current_user] = lambda: user_dep()
    c = TestClient(app)
    c.who, c.ids, c.engine = who, ids, engine
    yield c
    app.dependency_overrides.clear()


def reps(n_valid=3, extra=()):
    out = [
        {"rep_no": i, "result": "valid", "start_ms": i * 2000, "end_ms": i * 2000 + 1500}
        for i in range(n_valid)
    ]
    for j, (result, reasons) in enumerate(extra, start=n_valid):
        out.append(
            {
                "rep_no": j,
                "result": result,
                "reasons": reasons,
                "start_ms": j * 2000,
                "end_ms": j * 2000 + 1500,
            }
        )
    return out


def post(client, station="push_up", **kw):
    body = {"station": station, "reps": reps(**kw.pop("rep_kw", {})), **kw}
    return client.post("/attempts", json=body)


def test_full_crud_flow(client):
    r = post(client, rep_kw={"n_valid": 4, "extra": [("no_count", ["P1"])]})
    assert r.status_code == 201
    out = r.json()
    assert (out["valid_reps"], out["no_counts"], out["source"]) == (4, 1, "live")
    detail = client.get(f"/attempts/{out['id']}").json()
    assert [x["reasons"] for x in detail["reps"]][-1] == ["P1"] and len(detail["reps"]) == 5
    assert client.get("/attempts").json()["items"][0]["id"] == out["id"]


def test_station_points_computed_server_side(client):
    assert client.put("/me", json={"birth_year": 2004}).status_code == 200
    out = post(client, rep_kw={"n_valid": 20}).json()
    assert out["station_points"] == station_points("push_up", datetime.now(UTC).year - 2004, 20).points


def test_client_cannot_inject_counts(client):
    body = {"station": "push_up", "reps": reps(2), "valid_reps": 99, "station_points": 25}
    out = client.post("/attempts", json=body).json()
    assert out["valid_reps"] == 2 and out["station_points"] is None


def test_other_users_attempt_is_404(client):
    mine = post(client).json()["id"]
    client.who["sub"] = "bob"
    assert client.get(f"/attempts/{mine}").status_code == 404
    assert client.post(f"/attempts/{mine}/clip", json={}).status_code == 404
    assert client.get("/attempts").json()["items"] == []


@pytest.mark.parametrize(
    "body",
    [
        {"station": "burpee", "reps": []},
        {"station": "push_up", "reps": [{"rep_no": 0, "result": "maybe", "start_ms": 0, "end_ms": 1}]},
        {"station": "push_up"},
    ],
)
def test_invalid_body_is_422(client, body):
    assert client.post("/attempts", json=body).status_code == 422


def test_history_filters_and_paginates(client):
    for station in ("push_up", "push_up", "sit_up", "push_up", "sit_up"):
        post(client, station=station)
    assert len(client.get("/attempts", params={"station": "sit_up"}).json()["items"]) == 2
    first = client.get("/attempts", params={"limit": 2}).json()
    assert len(first["items"]) == 2 and first["next_cursor"]
    second = client.get("/attempts", params={"limit": 2, "cursor": first["next_cursor"]}).json()
    third = client.get("/attempts", params={"limit": 2, "cursor": second["next_cursor"]}).json()
    ids = [a["id"] for page in (first, second, third) for a in page["items"]]
    assert len(ids) == len(set(ids)) == 5 and third["next_cursor"] is None


def test_delete_me_cascades_and_removes_clips(client):
    client.put("/me", json={"consent_rescore": True})

    class FakeS3:
        deleted = []

        def generate_presigned_post(self, **kw):
            return {"url": "https://s3.example/clips", "fields": {"key": kw["Key"]}}

        def delete_object(self, **kw):
            self.deleted.append(kw["Key"])

    s3 = FakeS3()
    app.dependency_overrides[get_s3] = lambda: s3
    attempt = post(client).json()["id"]
    assert client.post(f"/attempts/{attempt}/clip", json={}).status_code == 200
    assert client.delete("/me").status_code == 204
    with Session(client.engine) as s:
        assert s.query(Attempt).count() == s.query(Rep).count() == s.query(Clip).count() == 0
        assert s.query(User).count() == 1  # bob is untouched
    assert s3.deleted and s3.deleted[0].startswith("clips/")


def test_clip_upload_needs_consent_then_returns_presigned_post(client):
    class FakeS3:
        def generate_presigned_post(self, **kw):
            return {
                "url": "https://s3.example/clips",
                "fields": {"key": kw["Key"], "Content-Type": kw["Fields"]["Content-Type"]},
            }

    app.dependency_overrides[get_s3] = lambda: FakeS3()
    attempt = post(client).json()["id"]
    assert client.post(f"/attempts/{attempt}/clip", json={}).status_code == 403
    client.put("/me", json={"consent_rescore": True})
    r = client.post(f"/attempts/{attempt}/clip", json={"content_type": "video/webm"})
    body = r.json()
    assert r.status_code == 200 and body["s3_key"].endswith(f"{attempt}.webm") and "/" in body["s3_key"]
    assert body["fields"]["Content-Type"] == "video/webm"
    assert client.post(f"/attempts/{attempt}/clip", json={"content_type": "image/png"}).status_code == 422


def test_me_update_validates(client):
    assert client.put("/me", json={"birth_year": 1850}).status_code == 422
    assert client.get("/me").json()["consent_rescore"] is False


def test_health(client):
    body = client.get("/health").json()
    assert body["status"] == "ok" and body["db"] is True


# --- JWT -------------------------------------------------------------------------------------------

KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
SETTINGS = Settings(
    cognito_region="ap-southeast-1", cognito_user_pool_id="ap-southeast-1_abc", cognito_client_id="client-1"
)
ISS = "https://cognito-idp.ap-southeast-1.amazonaws.com/ap-southeast-1_abc"


class FakeJwks:
    def get_signing_key_from_jwt(self, token):
        return type("K", (), {"key": KEY.public_key()})()


def token(**over):
    claims = {
        "sub": "alice-sub",
        "aud": "client-1",
        "iss": ISS,
        "token_use": "id",
        "exp": int(time.time()) + 600,
        **over,
    }
    return jwt.encode(claims, KEY, algorithm="RS256")


def test_verifier_accepts_a_valid_token():
    assert Verifier(SETTINGS, FakeJwks()).verify(token())["sub"] == "alice-sub"


@pytest.mark.parametrize(
    "over",
    [
        {"aud": "someone-else"},
        {"iss": "https://evil.example"},
        {"exp": int(time.time()) - 10},
        {"token_use": "access"},
    ],
)
def test_verifier_rejects_bad_tokens(over):
    with pytest.raises(AuthError):
        Verifier(SETTINGS, FakeJwks()).verify(token(**over))


def test_verifier_rejects_garbage_and_a_token_signed_by_another_key():
    with pytest.raises(AuthError):
        Verifier(SETTINGS, FakeJwks()).verify("not-a-jwt")
    other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    forged = jwt.encode(
        {"sub": "x", "aud": "client-1", "iss": ISS, "token_use": "id", "exp": int(time.time()) + 60},
        other,
        algorithm="RS256",
    )
    with pytest.raises(AuthError):
        Verifier(SETTINGS, FakeJwks()).verify(forged)


def test_current_user_is_created_on_first_call_and_reused(engine):
    def session_dep():
        with Session(engine) as s:
            yield s
            s.commit()

    app.dependency_overrides[get_session] = session_dep
    app.dependency_overrides[get_verifier] = lambda: Verifier(SETTINGS, FakeJwks())
    try:
        c = TestClient(app)
        assert c.get("/me").status_code == 401  # no token
        assert c.get("/me", headers={"Authorization": "Bearer junk"}).status_code == 401
        h = {"Authorization": f"Bearer {token(sub='new-person')}"}
        first, second = c.get("/me", headers=h).json(), c.get("/me", headers=h).json()
        assert first["id"] == second["id"]
        with Session(engine) as s:
            assert s.query(User).filter_by(cognito_sub="new-person").count() == 1
    finally:
        app.dependency_overrides.clear()
