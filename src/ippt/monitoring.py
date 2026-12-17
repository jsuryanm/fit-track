"""Production monitoring: CloudWatch metric lines and a small drift report.

Drift is judged per feature with the Population Stability Index (PSI > 0.25 = drifted) and a
two-sample KS test (p < 0.01). Dependency-light on purpose; Evidently can render the same
inputs as an HTML report offline (scripts/drift_report.py).
"""

import json
import time

import numpy as np

PSI_THRESHOLD = 0.25
KS_P_THRESHOLD = 0.01


def emf_line(station: str, gap: int, conf: float, now_ms: int | None = None) -> str:
    """One CloudWatch Embedded Metric Format JSON line (CloudWatch turns it into metrics)."""
    doc = {
        "_aws": {
            "Timestamp": int(time.time() * 1000) if now_ms is None else now_ms,
            "CloudWatchMetrics": [
                {
                    "Namespace": "IPPT/Rescore",
                    "Dimensions": [["Station"]],
                    "Metrics": [
                        {"Name": "live_vs_server_gap", "Unit": "Count"},
                        {"Name": "mean_keypoint_conf", "Unit": "None"},
                    ],
                }
            ],
        },
        "Station": station,
        "live_vs_server_gap": gap,
        "mean_keypoint_conf": round(conf, 4),
    }
    return json.dumps(doc)


def psi(reference: np.ndarray, current: np.ndarray, bins: int = 10) -> float:
    """Population Stability Index over reference-quantile bins."""
    edges = np.unique(np.quantile(reference, np.linspace(0, 1, bins + 1)))
    edges[0], edges[-1] = -np.inf, np.inf
    ref = np.histogram(reference, edges)[0] / len(reference)
    cur = np.histogram(current, edges)[0] / len(current)
    ref, cur = np.clip(ref, 1e-4, None), np.clip(cur, 1e-4, None)
    return float(np.sum((cur - ref) * np.log(cur / ref)))


def drift_report(reference: dict[str, np.ndarray], current: dict[str, np.ndarray]) -> dict:
    """Compare each feature present in both; `drifted` lists features past either threshold."""
    from scipy.stats import ks_2samp

    features, drifted = {}, []
    for name in reference.keys() & current.keys():
        ref, cur = np.asarray(reference[name], float), np.asarray(current[name], float)
        score = psi(ref, cur)
        p = float(ks_2samp(ref, cur).pvalue)
        features[name] = {"psi": score, "ks_p": p}
        if score > PSI_THRESHOLD or p < KS_P_THRESHOLD:
            drifted.append(name)
    return {"features": features, "drifted": sorted(drifted)}
