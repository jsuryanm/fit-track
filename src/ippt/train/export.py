from pathlib import Path

import torch
from torch import nn


def export_onnx(model: nn.Module, sample: torch.Tensor, path: str | Path) -> Path:
    """Export to ONNX with a dynamic batch axis (and a dynamic time axis for per-frame models)."""
    model.eval()
    with torch.no_grad():
        per_frame = model(sample).ndim == 3
    axes = {"feats": {0: "batch"}, "logits": {0: "batch"}}
    if per_frame:  # the TCN accepts any window length
        axes = {"feats": {0: "batch", 1: "time"}, "logits": {0: "batch", 1: "time"}}
    torch.onnx.export(
        model,
        (sample,),
        str(path),
        input_names=["feats"],
        output_names=["logits"],
        dynamic_axes=axes,
        dynamo=False,
    )
    return Path(path)
