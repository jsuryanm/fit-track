"""Re-score Lambda: an opt-in clip lands in S3 → score it on the server → store it beside the live result.

Triggered by S3 ObjectCreated for keys `clips/<user_id>/<attempt_id>.webm|mp4`. The live-vs-server gap is
the drift signal the monitoring dashboard watches (SPEC §12).
"""

import json
import tempfile
import uuid
from pathlib import Path
from urllib.parse import unquote_plus

import numpy as np

from ippt.common.config import Station, default_rulebook, default_scoring
from ippt.common.keypoints import Detection
from ippt.common.log import get_logger
from ippt.common.settings import get_settings
from ippt.db.models import Attempt, User
from ippt.db.service import save_attempt
from ippt.db.session import session_scope
from ippt.eval.monitoring import emf_line
from ippt.inference.video import score_video
from ippt.scoring.scorer import Scorer

log = get_logger(__name__)


def parse_key(key: str) -> tuple[uuid.UUID, uuid.UUID] | None:
    """`clips/<user_id>/<attempt_id>.webm` → (user_id, attempt_id); None for any other key."""
    parts = key.split("/")
    if len(parts) != 3 or parts[0] != "clips":
        return None
    try:
        return uuid.UUID(parts[1]), uuid.UUID(Path(parts[2]).stem)
    except ValueError:
        return None


class ConfidenceMeter:
    """Wraps a PoseEstimator and records the Subject's mean keypoint confidence per frame."""

    def __init__(self, pose):
        self.pose, self.values = pose, []

    def __call__(self, image: np.ndarray) -> list[Detection]:
        dets = self.pose(image)
        if dets:
            self.values.append(float(max(dets, key=lambda d: d.area).keypoints[:, 2].mean()))
        return dets

    @property
    def mean(self) -> float:
        return float(np.mean(self.values)) if self.values else 0.0


def build_runtime():
    """(s3 client, pose factory, scorer factory(station), model_versions) from the bundled model files."""
    import boto3

    from ippt.inference.onnx_models import OnnxLearnedJudge, OnnxPhaseModel
    from ippt.inference.pose import OnnxPose
    from ippt.scoring.segmenter import ThresholdPhaseModel

    models = Path(get_settings().models_dir)
    rulebook, cfg = default_rulebook(), default_scoring()
    judge = (
        OnnxLearnedJudge(models / "judge.onnx", cfg.judge_threshold)
        if (models / "judge.onnx").exists()
        else None
    )
    if judge is None:
        log.warning("no {} : learned judge off", models / "judge.onnx")

    def scorer(station: Station) -> Scorer:
        tcn = models / f"tcn_{station}.onnx"
        if not tcn.exists():
            log.warning("no {} : using the threshold phase model", tcn)
        phase = OnnxPhaseModel(tcn) if tcn.exists() else ThresholdPhaseModel(station, cfg)
        return Scorer(station, phase, rulebook, cfg, judge)

    versions_file = models / "versions.json"
    versions = json.loads(versions_file.read_text()) if versions_file.exists() else {}
    pose = OnnxPose(models / "pose.onnx")
    return boto3.client("s3"), lambda: pose, scorer, versions


def handler(event: dict, context) -> None:
    runtime = None
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])
        ids = parse_key(key)
        if ids is None:
            log.warning("ignoring unexpected key {}", key)
            continue
        user_id, attempt_id = ids
        with session_scope() as session:
            live, user = session.get(Attempt, attempt_id), session.get(User, user_id)
            clip = live.clip if live is not None else None
            if live is None or user is None or clip is None or live.user_id != user.id:
                log.warning("no clip request for {}; skipping", key)
                continue
            runtime = runtime or build_runtime()
            s3, pose_factory, scorer_for, versions = runtime
            meter = ConfidenceMeter(pose_factory())
            with tempfile.TemporaryDirectory() as tmp:
                local = str(Path(tmp) / Path(key).name)
                s3.download_file(bucket, key, local)
                result = score_video(
                    local,
                    live.station,
                    meter,
                    lambda s=live.station, f=scorer_for: f(s),
                    sample_fps=15,
                )
            # save_attempt owns the age rule: Station Points use the year the Attempt was made.
            save_attempt(
                session, user, result, source="rescore", model_versions=versions, started_at=live.started_at
            )
            clip.status = "rescored"
            print(emf_line(live.station, abs(live.valid_reps - result.valid_reps), meter.mean))
