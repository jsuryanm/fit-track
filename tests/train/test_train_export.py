import json
import sys
from types import SimpleNamespace

import numpy as np
import onnxruntime as ort
import torch

from ippt.common.config import default_rulebook, default_scoring
from ippt.data.synth import RepSpec, synth_attempt
from ippt.inference.onnx_models import REASON_CODES, OnnxLearnedJudge, OnnxPhaseModel, resample
from ippt.scoring.features import FEATURE_NAMES
from ippt.scoring.judge import judge_rep
from ippt.scoring.segmenter import PHASES, ThresholdPhaseModel
from ippt.train.export import export_onnx
from ippt.train.judge_model import JudgeConfig, JudgeNet, train_judge
from ippt.train.pose import PoseTrainConfig, train_pose
from ippt.train.tcn import TCN, TcnConfig, train_tcn

F = len(FEATURE_NAMES)


def losses(path):
    return json.loads((path.parent / "metrics.json").read_text())["train_loss"]


def test_tcn_is_causal_and_small():
    model = TCN(F).eval()
    assert sum(p.numel() for p in model.parameters()) < 150_000
    x = torch.randn(1, 40, F)
    y = x.clone()
    y[:, 30:] += 5.0  # change only the future
    with torch.no_grad():
        assert torch.allclose(model(x)[:, :30], model(y)[:, :30], atol=1e-5)


def test_train_tcn_loss_drops_and_onnx_matches_torch(tmp_path):
    cfg = TcnConfig(out_dir=str(tmp_path), epochs=3, synth_attempts=6, batch_size=8, seq_len=96, seed=0)
    ckpt = train_tcn(cfg)
    hist = losses(ckpt)
    assert len(hist) == 3 and hist[-1] < hist[0]

    model = TCN(F)
    model.load_state_dict(torch.load(ckpt))
    model.eval()
    frames = synth_attempt("push_up", [RepSpec(None)] * 2)
    from ippt.scoring.features import frame_features

    window = np.array([frame_features(f.detections[0].keypoints) for f in frames], np.float32)
    onnx_path = tmp_path / "tcn.onnx"
    export_onnx(model, torch.from_numpy(window[None]), onnx_path)

    with torch.no_grad():
        want = model(torch.from_numpy(window[None])).numpy()
    sess = ort.InferenceSession(str(onnx_path))
    got = sess.run(None, {sess.get_inputs()[0].name: window[None]})[0]
    np.testing.assert_allclose(got, want, atol=1e-4)
    # A shorter window works too (dynamic time axis), and OnnxPhaseModel returns a phase name.
    phase = OnnxPhaseModel(onnx_path).predict(window[:50])
    assert phase in PHASES
    assert phase == PHASES[int(model(torch.from_numpy(window[None, :50]))[0, -1].argmax())]


def test_train_judge_loss_drops_and_onnx_matches_torch(tmp_path):
    cfg = JudgeConfig(out_dir=str(tmp_path), epochs=3, synth_reps=64, batch_size=16, seed=0)
    ckpt = train_judge(cfg)
    hist = losses(ckpt)
    assert len(hist) == 3 and hist[-1] < hist[0]

    model = JudgeNet(F, len(REASON_CODES))
    model.load_state_dict(torch.load(ckpt))
    model.eval()
    frames = synth_attempt("push_up", [RepSpec("P1")], lead_s=0, tail_s=0)
    from ippt.scoring.features import frame_features

    feats = np.array([frame_features(f.detections[0].keypoints) for f in frames], np.float32)
    sample = torch.from_numpy(resample(feats, 64)[None])
    onnx_path = tmp_path / "judge.onnx"
    export_onnx(model, sample, onnx_path)

    judge = OnnxLearnedJudge(onnx_path, default_scoring().judge_threshold)
    with torch.no_grad():
        want = model(sample).numpy()[0]
    np.testing.assert_allclose(judge.logits(feats), want, atol=1e-4)
    verdict = judge.judge("push_up", feats)
    assert verdict.judge == "learned" and verdict.result in ("valid", "no_count")
    assert all(r.startswith("P") for r in verdict.reasons)


def test_resample_keeps_endpoints_and_length():
    x = np.arange(20, dtype=np.float32).reshape(10, 2)
    r = resample(x, 64)
    assert r.shape == (64, 2) and r[0, 0] == x[0, 0] and r[-1, 0] == x[-1, 0]


def test_train_pose_passes_config_to_ultralytics(tmp_path, monkeypatch):
    calls = {}

    class FakeYOLO:
        def __init__(self, base):
            calls["base"] = base

        def train(self, **kw):
            calls["train"] = kw
            return SimpleNamespace(save_dir=tmp_path / "run")

    monkeypatch.setitem(sys.modules, "ultralytics", SimpleNamespace(YOLO=FakeYOLO))
    (tmp_path / "run" / "weights").mkdir(parents=True)
    (tmp_path / "run" / "weights" / "best.pt").write_text("w")
    cfg = PoseTrainConfig(base="yolo26n-pose.pt", data="data.yaml", epochs=2, project=str(tmp_path))
    out = train_pose(cfg)
    assert out == tmp_path / "run" / "weights" / "best.pt"
    assert calls["base"] == "yolo26n-pose.pt"
    assert calls["train"]["data"] == "data.yaml" and calls["train"]["epochs"] == 2


def test_baseline_phase_model_labels_are_learnable_targets():
    # Guard for the synthetic training labels: the baseline must emit all four phases on a clean Attempt.
    frames = synth_attempt("push_up", [RepSpec(None)] * 2)
    from ippt.scoring.features import frame_features

    feats = np.array([frame_features(f.detections[0].keypoints) for f in frames])
    m = ThresholdPhaseModel("push_up", default_scoring())
    assert {m.predict(feats[: i + 1]) for i in range(len(feats))} == set(PHASES)
    cfg = default_scoring()
    assert judge_rep("push_up", feats[15:64], default_rulebook(), cfg.min_conf, cfg.unclear_frac).result in (
        "valid",
        "no_count",
        "unclear",
    )
