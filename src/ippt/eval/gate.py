"""Eval gate (SPEC §9.2): a candidate model ships only if every row passes."""

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path

from pydantic import BaseModel

from ippt.common.config import CONFIG_DIR, load_yaml


class GateTargets(BaseModel):
    min_pck_gain: float = 5.0
    max_coco_drop: float = 2.0
    max_count_mae: float = 1.0
    min_obo: float = 0.85
    max_id_switches: int = 0
    min_browser_fps: float = 20.0
    max_rescore_ratio: float = 1.0


@dataclass
class GateRow:
    name: str
    value: float | None
    target: str
    passed: bool


@dataclass
class GateResult:
    rows: list[GateRow]

    @property
    def passed(self) -> bool:
        return all(r.passed for r in self.rows)

    def markdown(self) -> str:
        lines = ["| Check | Value | Target | Result |", "|---|---|---|---|"]
        for r in self.rows:
            value = "not measured" if r.value is None else f"{r.value:.3g}"
            lines.append(f"| {r.name} | {value} | {r.target} | {'✅' if r.passed else '❌'} |")
        lines.append(f"\n**Gate: {'PASS' if self.passed else 'FAIL'}**")
        return "\n".join(lines)


# metric → (True if higher is better); used for the "no regression vs production" rows.
HIGHER_BETTER = {"pck": True, "coco_map": True, "count_mae": False, "obo": True, "id_switches": False,
                 "browser_fps": True, "rescore_s_per_60s": False}  # fmt: skip


def check_gate(candidate: dict, baseline: dict, production: dict | None, t: GateTargets) -> GateResult:
    c = candidate

    def row(name: str, value: float | None, target: str, ok) -> GateRow:
        return GateRow(name, value, target, value is not None and bool(ok(value)))

    gain = None if "pck" not in c else c["pck"] - baseline["pck"]
    drop = None if "coco_map" not in c else baseline["coco_map"] - c["coco_map"]
    ratio = None if "rescore_s_per_60s" not in c else c["rescore_s_per_60s"] / 60
    rows = [
        row("PCK@0.1 gain over off-the-shelf", gain, f"≥ +{t.min_pck_gain}", lambda v: v >= t.min_pck_gain),
        row("COCO pose mAP drop", drop, f"≤ {t.max_coco_drop}", lambda v: v <= t.max_coco_drop),
        row("Count MAE", c.get("count_mae"), f"≤ {t.max_count_mae}", lambda v: v <= t.max_count_mae),
        row("Off-by-one accuracy", c.get("obo"), f"≥ {t.min_obo}", lambda v: v >= t.min_obo),
        row(
            "Subject ID switches",
            c.get("id_switches"),
            f"≤ {t.max_id_switches}",
            lambda v: v <= t.max_id_switches,
        ),
        row("Browser fps", c.get("browser_fps"), f"≥ {t.min_browser_fps}", lambda v: v >= t.min_browser_fps),
        row(
            "Re-score time ÷ clip length",
            ratio,
            f"≤ {t.max_rescore_ratio}",
            lambda v: v <= t.max_rescore_ratio,
        ),
    ]
    for metric, higher in HIGHER_BETTER.items():
        if production is None or metric not in production:
            continue
        value = c.get(metric)
        ok = (lambda v, p=production[metric]: v >= p) if higher else (lambda v, p=production[metric]: v <= p)
        rows.append(
            row(f"no regression: {metric}", value, f"{'≥' if higher else '≤'} {production[metric]}", ok)
        )
    return GateResult(rows)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Check a metrics.json against the eval gate")
    p.add_argument("metrics")
    p.add_argument("--targets", default=str(CONFIG_DIR / "gate.yaml"))
    args = p.parse_args(argv)
    data = json.loads(Path(args.metrics).read_text())
    result = check_gate(
        data["candidate"], data["baseline"], data.get("production"), load_yaml(args.targets, GateTargets)
    )
    print(result.markdown())
    return 0 if result.passed else 1


if __name__ == "__main__":
    sys.exit(main())
