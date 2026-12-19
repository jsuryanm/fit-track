"""Learned judge (v1.1): a small GRU that reads one Rep and predicts which No-count Reasons apply."""

from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from pydantic import BaseModel
from torch import nn

from ippt.common.config import Station
from ippt.common.log import get_logger
from ippt.data.synth import RepSpec, synth_attempt
from ippt.inference.onnx_models import JUDGE_LEN, REASON_CODES, resample
from ippt.scoring.features import FEATURE_NAMES, frame_features
from ippt.train._common import record_run, seed_everything

log = get_logger(__name__)


class JudgeConfig(BaseModel):
    out_dir: str = "models/judge"
    data: str | None = None  # .npz with reps [N, 64, F] and reasons [N, 8]; None → synthetic
    synth_reps: int = 0
    epochs: int = 30
    batch_size: int = 32
    lr: float = 1e-2
    hidden: int = 32
    seed: int = 0


class JudgeNet(nn.Module):
    """[B, 64, F] resampled Rep features → [B, n_reasons] logits (multi-label)."""

    mean: torch.Tensor  # registered buffers
    std: torch.Tensor

    def __init__(self, n_features: int, n_reasons: int, hidden: int = 32):
        super().__init__()
        self.register_buffer("mean", torch.zeros(n_features))
        self.register_buffer("std", torch.ones(n_features))
        self.gru = nn.GRU(n_features, hidden, batch_first=True)
        self.head = nn.Linear(hidden, n_reasons)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        _, h = self.gru((x - self.mean) / self.std)
        return self.head(h[-1])


def synth_reps(n: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """n synthetic Reps, each clean or with one fault, with multi-hot reason targets."""
    rng = np.random.default_rng(seed)
    xs, ys = [], np.zeros((n, len(REASON_CODES)), np.float32)
    for k in range(n):
        station: Station = "push_up" if k % 2 == 0 else "sit_up"
        codes = [c for c in REASON_CODES if c[0] == ("P" if station == "push_up" else "S")]
        fault = [None, *codes][int(rng.integers(0, len(codes) + 1))]
        spec = RepSpec(fault, duration_s=float(rng.uniform(1.2, 2.2)))
        frames = synth_attempt(station, [spec], lead_s=0, tail_s=0, seed=seed * 1000 + k)
        feats = np.array([frame_features(f.detections[0].keypoints) for f in frames], np.float32)
        xs.append(resample(feats, JUDGE_LEN))
        if fault:
            ys[k, REASON_CODES.index(fault)] = 1.0
    return np.stack(xs), ys


def train_judge(cfg: JudgeConfig) -> Path:
    seed_everything(cfg.seed)
    if cfg.data:
        z = np.load(cfg.data)
        x, y = z["reps"].astype(np.float32), z["reasons"].astype(np.float32)
    else:
        x, y = synth_reps(cfg.synth_reps, cfg.seed)
    model = JudgeNet(len(FEATURE_NAMES), len(REASON_CODES), cfg.hidden)
    flat = x.reshape(-1, x.shape[-1])
    model.mean.copy_(torch.from_numpy(flat.mean(0)))
    model.std.copy_(torch.from_numpy(flat.std(0) + 1e-3))
    opt = torch.optim.AdamW(model.parameters(), lr=cfg.lr)
    xt, yt = torch.from_numpy(x), torch.from_numpy(y)

    history: dict[str, list[float]] = {"train_loss": []}
    for epoch in range(cfg.epochs):
        order, total = torch.randperm(len(xt)), 0.0
        for i in range(0, len(order), cfg.batch_size):
            idx = order[i : i + cfg.batch_size]
            loss = F.binary_cross_entropy_with_logits(model(xt[idx]), yt[idx])
            opt.zero_grad()
            loss.backward()
            opt.step()
            total += loss.item() * len(idx)
        history["train_loss"].append(total / len(xt))
        log.info("judge epoch {} loss {:.4f}", epoch, history["train_loss"][-1])

    out = Path(cfg.out_dir)
    record_run(out, "judge", cfg.model_dump(), history)
    torch.save(model.state_dict(), out / "judge.pt")
    return out / "judge.pt"
