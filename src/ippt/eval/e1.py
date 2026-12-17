"""Experiment E1 (SPEC §9.4): does side-on or 45° diagonal give better scoring?"""

import numpy as np


def summarise_e1(rows: list[dict]) -> dict:
    """rows: {angle, count_abs_err, joint_conf} per clip. Winner: lowest count MAE, then higher confidence."""
    by_angle: dict[str, dict[str, float]] = {}
    for angle in sorted({r["angle"] for r in rows}):
        mine = [r for r in rows if r["angle"] == angle]
        by_angle[angle] = {
            "clips": len(mine),
            "count_mae": round(float(np.mean([r["count_abs_err"] for r in mine])), 6),
            "joint_conf": round(float(np.mean([r["joint_conf"] for r in mine])), 6),
        }
    winner = min(by_angle, key=lambda a: (by_angle[a]["count_mae"], -by_angle[a]["joint_conf"]))
    lines = ["| Angle | Clips | Count MAE | Joint confidence |", "|---|---|---|---|"]
    lines += [f"| {a} | {v['clips']} | {v['count_mae']} | {v['joint_conf']} |" for a, v in by_angle.items()]
    lines.append(f"\nWinner: **{winner}**. Narrow the Setup Check angle range to it and record an ADR.")
    return {"winner": winner, "by_angle": by_angle, "markdown": "\n".join(lines)}
