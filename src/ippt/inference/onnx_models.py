"""ONNX Runtime wrappers for the learned models. No torch import: these run in the Lambda and in tests."""

import hashlib
import json
from pathlib import Path

import numpy as np
import onnxruntime as ort

from ippt.common.config import Station
from ippt.common.exceptions import ModelError
from ippt.scoring.judge import RepVerdict
from ippt.scoring.segmenter import PHASES

# Output order of JudgeNet: four push-up reasons, then four sit-up reasons.
REASON_CODES = ("P1", "P2", "P3", "P4", "S1", "S2", "S3", "S4")
JUDGE_LEN = 64  # a Rep's features are resampled to this many frames before the judge sees them


def resample(feats: np.ndarray, n: int = JUDGE_LEN) -> np.ndarray:
    """Linear-resample [T, F] to [n, F], so reps of any speed look alike to the judge."""
    src, dst = np.linspace(0, 1, len(feats)), np.linspace(0, 1, n)
    return np.column_stack([np.interp(dst, src, feats[:, j]) for j in range(feats.shape[1])]).astype(
        np.float32
    )


def _session(path: str | Path) -> ort.InferenceSession:
    if not Path(path).exists():
        raise ModelError(f"model not found: {path}")
    return ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])


class OnnxPhaseModel:
    """PhaseModel backed by the exported TCN: phase of the last frame of the window."""

    def __init__(self, path: str | Path):
        self.session = _session(path)
        self.input = self.session.get_inputs()[0].name

    def predict(self, window: np.ndarray) -> str:
        logits = self.session.run(None, {self.input: window[None].astype(np.float32)})[0]
        return PHASES[int(np.argmax(logits[0, -1]))]


class OnnxLearnedJudge:
    """LearnedJudge backed by the exported JudgeNet (shadow mode in production, ADR 0003)."""

    def __init__(self, path: str | Path, threshold: float):
        self.session = _session(path)
        self.input = self.session.get_inputs()[0].name
        self.threshold = threshold

    def logits(self, feats: np.ndarray) -> np.ndarray:
        return self.session.run(None, {self.input: resample(feats)[None]})[0][0]

    def judge(self, station: Station, feats: np.ndarray) -> RepVerdict:
        probs = 1 / (1 + np.exp(-self.logits(feats)))
        own = [i for i, c in enumerate(REASON_CODES) if c[0] == ("P" if station == "push_up" else "S")]
        reasons = [REASON_CODES[i] for i in own if probs[i] >= self.threshold]
        measurements = {REASON_CODES[i]: float(probs[i]) for i in own}
        return RepVerdict("no_count" if reasons else "valid", reasons, measurements, judge="learned")


def write_versions(models_dir: str | Path) -> dict[str, str]:
    """Write `versions.json`: a short content hash of every model file the re-score Lambda may load.

    The hash changes exactly when the file does, so each stored Attempt says which model scored it.
    """
    models = Path(models_dir)
    versions = {
        f.stem: hashlib.sha256(f.read_bytes()).hexdigest()[:12]
        for f in sorted(models.glob("*.onnx"))
        if f.stem == "pose" or f.stem == "judge" or f.stem.startswith("tcn_")
    }
    if "pose" not in versions:
        raise ModelError(f"no pose.onnx in {models}")
    (models / "versions.json").write_text(json.dumps(versions, indent=2) + "\n")
    return versions
