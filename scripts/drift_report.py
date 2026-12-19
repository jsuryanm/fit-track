"""Compare reference metrics to recent production metrics: `python scripts/drift_report.py ref.json cur.json`.

Each file is {"feature": [values...]}. Exit code 1 when any feature drifted (use it in a scheduled workflow).
"""

import json
import sys

from ippt.eval.monitoring import drift_report


def main(ref_path: str, cur_path: str) -> int:
    with open(ref_path) as f, open(cur_path) as g:
        report = drift_report(json.load(f), json.load(g))
    print(json.dumps(report, indent=2))
    return 1 if report["drifted"] else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
