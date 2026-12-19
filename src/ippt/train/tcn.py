"""Learned Rep segmenter: a small causal TCN that labels each frame top / going_down / bottom / going_up."""

from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from pydantic import BaseModel
from torch import nn

from ippt.common.config import Station, default_scoring
from ippt.common.log import get_logger
from ippt.data.synth import RepSpec, synth_attempt
from ippt.scoring.features import FEATURE_NAMES, frame_features
from ippt.scoring.segmenter import PHASES, ThresholdPhaseModel
from ippt.train._common import record_run, seed_everything

log = get_logger(__name__)


class TcnConfig(BaseModel):
    station: Station = "push_up"
    out_dir: str = "models/segmenter"
    data: str | None = None  # .npz with feats [N, F], labels [N], offsets [M+1]; None → synthetic
    synth_attempts: int = 0
    epochs: int = 20
    steps_per_epoch: int = 20
    batch_size: int = 16
    seq_len: int = 128
    lr: float = 3e-3
    channels: int = 96
    layers: int = 4
    seed: int = 0


class TCN(nn.Module):
    """[B, T, F] features → [B, T, 4] phase logits. Causal: frame t never sees frame t+1."""

    mean: torch.Tensor  # registered buffers
    std: torch.Tensor

    def __init__(self, n_features: int, n_classes: int = 4, channels: int = 96, layers: int = 4):
        super().__init__()
        self.register_buffer("mean", torch.zeros(n_features))
        self.register_buffer("std", torch.ones(n_features))
        self.inp = nn.Conv1d(n_features, channels, 1)
        self.convs = nn.ModuleList(nn.Conv1d(channels, channels, 3, dilation=2**i) for i in range(layers))
        self.head = nn.Conv1d(channels, n_classes, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = self.inp(((x - self.mean) / self.std).transpose(1, 2))
        for i, conv in enumerate(self.convs):
            h = h + F.relu(conv(F.pad(h, (2 * 2**i, 0))))  # left-pad only → causal
        return self.head(h).transpose(1, 2)


def synth_sequences(station: Station, n: int, seed: int) -> tuple[list[np.ndarray], list[np.ndarray]]:
    """Synthetic Attempts labelled by the threshold baseline: enough to prove the pipeline learns."""
    rng = np.random.default_rng(seed)
    baseline = ThresholdPhaseModel(station, default_scoring())
    seqs, labels = [], []
    for k in range(n):
        reps = [
            RepSpec(None, duration_s=float(rng.uniform(1.2, 2.2))) for _ in range(int(rng.integers(3, 7)))
        ]
        frames = synth_attempt(station, reps, seed=seed * 1000 + k)
        feats = np.array([frame_features(f.detections[0].keypoints) for f in frames], np.float32)
        y = [PHASES.index(baseline.predict(feats[max(0, i - 44) : i + 1])) for i in range(len(feats))]
        seqs.append(feats)
        labels.append(np.array(y))
    return seqs, labels


def load_sequences(path: str | Path) -> tuple[list[np.ndarray], list[np.ndarray]]:
    z = np.load(path)
    cut = z["offsets"]
    return (
        [z["feats"][a:b] for a, b in zip(cut[:-1], cut[1:], strict=True)],
        [z["labels"][a:b] for a, b in zip(cut[:-1], cut[1:], strict=True)],
    )


def train_tcn(cfg: TcnConfig) -> Path:
    """Train, save `tcn.pt` and `metrics.json` in cfg.out_dir, return the checkpoint path."""
    seed_everything(cfg.seed)
    seqs, labels = (
        load_sequences(cfg.data) if cfg.data else synth_sequences(cfg.station, cfg.synth_attempts, cfg.seed)
    )
    keep = [(s, y) for s, y in zip(seqs, labels, strict=True) if len(s) >= cfg.seq_len]
    seqs, labels = [s for s, _ in keep], [y for _, y in keep]
    stacked = np.concatenate(seqs)
    model = TCN(len(FEATURE_NAMES), len(PHASES), cfg.channels, cfg.layers)
    model.mean.copy_(torch.from_numpy(stacked.mean(0)))
    model.std.copy_(torch.from_numpy(stacked.std(0) + 1e-3))
    opt = torch.optim.AdamW(model.parameters(), lr=cfg.lr)
    rng = np.random.default_rng(cfg.seed)

    history: dict[str, list[float]] = {"train_loss": [], "train_acc": []}
    for epoch in range(cfg.epochs):
        total, correct, count = 0.0, 0, 0
        for _ in range(cfg.steps_per_epoch):
            xs, ys = [], []
            for i in rng.integers(0, len(seqs), cfg.batch_size):
                a = int(rng.integers(0, len(seqs[i]) - cfg.seq_len + 1))
                xs.append(seqs[i][a : a + cfg.seq_len])
                ys.append(labels[i][a : a + cfg.seq_len])
            x, y = torch.from_numpy(np.stack(xs)), torch.from_numpy(np.stack(ys))
            logits = model(x)
            loss = F.cross_entropy(logits.reshape(-1, len(PHASES)), y.reshape(-1))
            opt.zero_grad()
            loss.backward()
            opt.step()
            total += loss.item()
            correct += int((logits.argmax(-1) == y).sum())
            count += y.numel()
        history["train_loss"].append(total / cfg.steps_per_epoch)
        history["train_acc"].append(correct / count)
        log.info(
            "tcn epoch {} loss {:.4f} acc {:.3f}", epoch, history["train_loss"][-1], history["train_acc"][-1]
        )

    out = Path(cfg.out_dir)
    record_run(out, "tcn", cfg.model_dump(), history)
    torch.save(model.state_dict(), out / "tcn.pt")
    return out / "tcn.pt"
