"""
# 🔐 Lesson 08: Authentication with OAuth2 & JWT

**FastAPI 0.167+ | Mixed Level Class**

Run it:   python 08_authentication_with_oauth2_and_jwt.py

---

## 🎯 Learning Objectives
By the end of this lesson, you will:
1. Tell **authentication** (who are you?) from **authorization** (what may you do?)
2. Store **password hashes** with a salt, never passwords
3. Log in with the **OAuth2 password flow**: **OAuth2PasswordRequestForm** and a **/token** endpoint
4. Issue and verify **JWT access tokens** with **PyJWT**, including **expiry**
5. Protect routes with a **get_current_user** dependency and **OAuth2PasswordBearer**
6. Add **role checks** and return correct **401 vs 403** responses

---

## 📖 Table of Contents
1. Setup & Helper
2. Hashing Passwords 🧂
3. The Token Endpoint (OAuth2 Password Flow) 🎟️
4. JSON Web Tokens 🪪
5. Protecting Routes: get_current_user 🛡️
6. Roles & Permissions 👮
7. Comparison & Best Practices
8. Summary & Exercises
"""

import hashlib
import hmac
import os
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated

import httpx
import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.testclient import TestClient
from jwt.exceptions import InvalidTokenError
from pydantic import BaseModel

app = FastAPI(title="Lesson 08: Authentication with OAuth2 & JWT")

# Secrets come from the environment; for this demo we generate a random one per run.
SECRET_KEY = os.environ.get("JWT_SECRET_KEY") or secrets.token_urlsafe(32)
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


# =============================================================================
# 1. Setup & Helper
# =============================================================================
# 🔰 BEGINNER: Same helper as every lesson, plus `bearer(token)` to build the
# Authorization header a logged-in client sends.


def show(client: TestClient, method: str, url: str, **kw) -> httpx.Response:
    response = client.request(method, url, **kw)
    mark = "✅" if response.is_success else "❌"
    try:
        body = response.json()
    except ValueError:  # not JSON (empty, HTML, plain text)
        body = response.text
    print(f"{mark} {method} {url} → {response.status_code} {body}")
    return response


def bearer(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# =============================================================================
# 2. Hashing Passwords 🧂
# =============================================================================
# 🔰 BEGINNER: Never store a password. Store a *hash*: a one-way fingerprint.
# At login you hash what the user typed and compare fingerprints. A random
# *salt* per user means two people with the same password get different
# hashes, so a stolen table can't be cracked with a pre-built list.
#
# ❌ BAD:  users["ada"]["password"] = "s3cret"                # readable by anyone with the DB
# ❌ BAD:  hashlib.sha256(password).hexdigest()               # fast hashes are cheap to brute-force
# ✅ GOOD: a slow, salted hash (scrypt / argon2) + constant-time compare
#
# 🎓 INTERMEDIATE: We use stdlib `hashlib.scrypt` so the lesson needs no extra
# package. The FastAPI docs use `pwdlib` with Argon2 (PasswordHash.recommended()),
# a good choice for real projects. Always compare with hmac.compare_digest.


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return f"scrypt${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    _, salt_hex, digest_hex = stored.split("$")
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), n=2**14, r=8, p=1)
    return hmac.compare_digest(digest.hex(), digest_hex)


class User(BaseModel):
    username: str
    full_name: str
    role: str = "customer"
    disabled: bool = False


class UserInDB(User):
    hashed_password: str


USERS_DB = {
    "ada": UserInDB(
        username="ada", full_name="Ada Admin", role="admin", hashed_password=hash_password("ada-pass-123")
    ),
    "bob": UserInDB(username="bob", full_name="Bob Buyer", hashed_password=hash_password("bob-pass-456")),
    "eve": UserInDB(
        username="eve", full_name="Eve Gone", disabled=True, hashed_password=hash_password("eve-pass-789")
    ),
}
DUMMY_HASH = hash_password("dummy-password")  # used to keep timing equal for unknown users


def demo_hashing() -> None:
    print("\n🧂 2. Hashing Passwords")
    first, second = hash_password("same-password"), hash_password("same-password")
    print(f"✅ hash 1: {first[:40]}…")
    print(f"✅ hash 2: {second[:40]}…")
    print(f"✅ verify right password: {verify_password('same-password', first)}")
    print(f"❌ verify wrong password: {verify_password('guess', first)}")
    print("💡 Same password, different salts, different hashes.")


# =============================================================================
# 3. The Token Endpoint (OAuth2 Password Flow) 🎟️
# =============================================================================
# 🔰 BEGINNER: Logging in is like showing ID at a concert entrance and getting
# a wristband. The client POSTs username + password (as a *form*, not JSON)
# to /token once, and gets back an access token: the wristband it shows on
# every later request.
#
# OAuth2PasswordRequestForm reads the standard form fields (username,
# password, scope). OAuth2PasswordBearer(tokenUrl="token") tells /docs where
# to log in and reads "Authorization: Bearer <token>" on protected routes.
#
# 🎓 INTERMEDIATE: Return the same error for "no such user" and "wrong
# password", and hash a dummy password for unknown users, so attackers can't
# discover usernames by message or timing. The form needs python-multipart.

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


class Token(BaseModel):
    access_token: str
    token_type: str


def authenticate_user(username: str, password: str) -> UserInDB | None:
    user = USERS_DB.get(username)
    if user is None:
        verify_password(password, DUMMY_HASH)
        return None
    return user if verify_password(password, user.hashed_password) else None


def create_access_token(subject: str, role: str, expires_delta: timedelta) -> str:
    now = datetime.now(UTC)
    claims = {"sub": subject, "role": role, "iat": now, "exp": now + expires_delta}
    return jwt.encode(claims, SECRET_KEY, algorithm=ALGORITHM)


@app.post("/token")
def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]) -> Token:
    user = authenticate_user(form_data.username, form_data.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(user.username, user.role, timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    return Token(access_token=token, token_type="bearer")


def demo_token_endpoint(client: TestClient) -> dict[str, str]:
    print("\n🎟️ 3. The Token Endpoint (OAuth2 Password Flow)")
    tokens = {}
    for username, password in [("ada", "ada-pass-123"), ("bob", "bob-pass-456"), ("eve", "eve-pass-789")]:
        response = client.post("/token", data={"username": username, "password": password})
        tokens[username] = response.json()["access_token"]
        print(f"✅ POST /token as {username} → {response.status_code}, token {tokens[username][:25]}…")
    show(client, "POST", "/token", data={"username": "bob", "password": "wrong"})
    show(client, "POST", "/token", data={"username": "nobody", "password": "x"})
    print("💡 data=... sends a form, as OAuth2 requires; both failures look identical.")
    return tokens


# =============================================================================
# 4. JSON Web Tokens 🪪
# =============================================================================
# 🔰 BEGINNER: A JWT is three base64 pieces joined by dots:
# header.payload.signature. The payload ("claims") is readable by anyone, but
# only someone with SECRET_KEY can produce a valid signature, so the server
# can trust it without a database lookup.
#
#   sub  → subject (who)      exp → expiry time     iat → issued at
#
# ❌ BAD:  putting a password or card number in the payload (it is NOT encrypted)
# ❌ BAD:  jwt.decode(token, key)                       # no algorithms list
# ✅ GOOD: jwt.decode(token, key, algorithms=["HS256"])
#
# 🎓 INTERMEDIATE: PyJWT checks `exp` automatically and raises
# ExpiredSignatureError (a subclass of InvalidTokenError). Use timezone-aware
# datetimes: datetime.now(UTC), never the deprecated datetime.utcnow().


def demo_jwt(tokens: dict[str, str]) -> None:
    print("\n🪪 4. JSON Web Tokens")
    claims = jwt.decode(tokens["ada"], SECRET_KEY, algorithms=[ALGORITHM])
    lifetime = claims["exp"] - claims["iat"]
    print(f"✅ decoded claims: sub={claims['sub']}, role={claims['role']}, lifetime={lifetime}s")
    unverified = jwt.decode(tokens["ada"], options={"verify_signature": False})
    print(f"💡 Anyone can read the payload without the key: {unverified['sub']!r}")
    for label, token, key in [
        ("expired", create_access_token("ada", "admin", timedelta(seconds=-5)), SECRET_KEY),
        ("wrong key", tokens["ada"], "not-the-secret-key-at-all-32-bytes!!"),
    ]:
        try:
            jwt.decode(token, key, algorithms=[ALGORITHM])
        except InvalidTokenError as exc:
            print(f"❌ {label}: {type(exc).__name__}: {exc}")


# =============================================================================
# 5. Protecting Routes: get_current_user 🛡️
# =============================================================================
# 🔰 BEGINNER: A protected route asks for the current user through a
# dependency chain (Lesson 05):
#
#   oauth2_scheme      → reads the Bearer token (401 if missing)
#   get_current_user   → verifies the JWT and loads the user (401 if invalid)
#   get_active_user    → rejects disabled accounts (400)
#
# Any route that declares `user: CurrentUser` is now protected.
#
# 🎓 INTERMEDIATE: Always send `WWW-Authenticate: Bearer` with a 401; it is
# part of the HTTP spec and tells clients how to authenticate.

credentials_error = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> User:
    try:
        claims = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except InvalidTokenError:
        raise credentials_error from None
    user = USERS_DB.get(claims.get("sub", ""))
    if user is None:
        raise credentials_error
    return User(**user.model_dump(exclude={"hashed_password"}))


def get_active_user(user: Annotated[User, Depends(get_current_user)]) -> User:
    if user.disabled:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user")
    return user


CurrentUser = Annotated[User, Depends(get_active_user)]


@app.get("/users/me")
def read_me(user: CurrentUser) -> User:
    return user


@app.get("/orders/mine")
def my_orders(user: CurrentUser):
    return {"owner": user.username, "orders": ["#1001", "#1002"]}


def demo_protected_routes(client: TestClient, tokens: dict[str, str]) -> None:
    print("\n🛡️ 5. Protecting Routes: get_current_user")
    show(client, "GET", "/users/me", headers=bearer(tokens["bob"]))
    show(client, "GET", "/orders/mine", headers=bearer(tokens["bob"]))
    response = show(client, "GET", "/users/me")
    print(f"   WWW-Authenticate: {response.headers['www-authenticate']}")
    show(client, "GET", "/users/me", headers=bearer("not.a.jwt"))
    show(client, "GET", "/users/me", headers=bearer(tokens["eve"]))


# =============================================================================
# 6. Roles & Permissions 👮
# =============================================================================
# 🔰 BEGINNER: Logged in is not the same as allowed. Bob may see his orders
# but not delete products. A small dependency factory checks the role:
#
#   401 Unauthorized → we don't know who you are (log in)
#   403 Forbidden    → we know who you are, and the answer is no
#
# ❌ BAD:  if user.username == "ada": ...       # hard-coded people in code
# ✅ GOOD: dependencies=[Depends(require_role("admin"))]
#
# 🎓 INTERMEDIATE: For finer control, OAuth2 *scopes* (Security(...,
# scopes=[...]) + SecurityScopes) put permissions in the token itself. A role
# claim in the token can go stale: re-check the DB for critical actions.


def require_role(role: str):
    def checker(user: CurrentUser) -> User:
        if user.role != role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"Requires role {role!r}")
        return user

    return checker


@app.delete("/products/{product_id}", dependencies=[Depends(require_role("admin"))])
def delete_product(product_id: int):
    return {"deleted": product_id}


def demo_roles(client: TestClient, tokens: dict[str, str]) -> None:
    print("\n👮 6. Roles & Permissions")
    show(client, "DELETE", "/products/7", headers=bearer(tokens["ada"]))
    show(client, "DELETE", "/products/7", headers=bearer(tokens["bob"]))
    show(client, "DELETE", "/products/7")
    print("💡 Admin → 200, customer → 403, anonymous → 401.")


# =============================================================================
# 7. Comparison & Best Practices ⚖️
# =============================================================================
# | Option                              | Use when                                        |
# |-------------------------------------|-------------------------------------------------|
# | API key header                      | Server-to-server, simple integrations           |
# | OAuth2 password flow + JWT          | Your own first-party apps log users in          |
# | Session cookie                      | Classic server-rendered web apps                |
# | External identity provider (OIDC)   | "Log in with ...", enterprise SSO               |
# | Role check dependency               | Coarse permissions (admin vs customer)          |
# | OAuth2 scopes (Security)            | Fine-grained, per-token permissions             |
#
# ✅ Best practices
# - Load SECRET_KEY from the environment; rotate it if it leaks.
# - Short-lived access tokens (15-30 min); refresh tokens for longer sessions.
# - Always pass algorithms=[...] to jwt.decode.
# - Slow salted hashes (argon2/scrypt) and constant-time comparison.
# - Serve over HTTPS only: a Bearer token is as good as a password.


# =============================================================================
# 8. Summary & Exercises 🎉
# =============================================================================
# 🎉 What You Learned
# - Store salted password hashes, verify in constant time
# - /token takes a form and returns a bearer token
# - A JWT is signed (tamper-proof) but readable; exp is checked for you
# - get_current_user turns a token into a user; CurrentUser protects routes
# - 401 = unknown caller, 403 = known but not allowed
#
# 💡 Practice Exercises
# 🔰 BEGINNER:
#   1. Add a user "cara" with role "staff" and log in as her.
#   2. Add GET /admin/stats that only admins can call.
#   3. Change ACCESS_TOKEN_EXPIRE_MINUTES to 1 and print the exp claim.
# 🎓 INTERMEDIATE:
#   1. Add a POST /register endpoint that hashes the password and rejects duplicates (409).
#   2. Add an "iss" claim and verify it with jwt.decode(..., issuer=...).
#   3. Replace the role claim with OAuth2 scopes using Security() and SecurityScopes.
#
# 📚 Next: Lesson 09 - Databases with SQLAlchemy & PostgreSQL!


def main() -> None:
    client = TestClient(app)
    print("✅ Lesson 08 ready\n")
    demo_hashing()
    tokens = demo_token_endpoint(client)
    demo_jwt(tokens)
    demo_protected_routes(client, tokens)
    demo_roles(client, tokens)
    print("\n🎉 Lesson complete!")


if __name__ == "__main__":
    main()
