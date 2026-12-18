"""Fail if executed notebooks printed deprecation warnings. Exit 1 on any hit.

Run it on the *executed copies* (nbconvert --output-dir), not the committed output-free notebooks.
IPython shows DeprecationWarning for code run in the notebook itself, so a hit means the lesson
uses an API its library has deprecated: look the replacement up in Context7 and fix the source.

Usage: python check_deprecations.py EXECUTED.ipynb [EXECUTED.ipynb ...]
"""

import json
import re
import sys
from pathlib import Path

HIT = re.compile(
    r"\b(DeprecationWarning|PendingDeprecationWarning|FutureWarning)\b|is deprecated|will be removed"
)


def output_text(out: dict) -> str:
    if out.get("output_type") == "stream":  # stdout is teaching prints; warnings go to stderr
        return "".join(out.get("text", "")) if out.get("name") == "stderr" else ""
    if out.get("output_type") == "error":
        return "\n".join(out.get("traceback", []))
    return ""


def hits(path: Path) -> list[str]:
    found = []
    for i, cell in enumerate(json.loads(path.read_text(encoding="utf-8"))["cells"]):
        for out in cell.get("outputs", []):
            for line in output_text(out).splitlines():
                if HIT.search(line):
                    found.append(f"cell {i}: {line.strip()[:200]}")
    return found


if __name__ == "__main__":
    bad = 0
    for arg in sys.argv[1:]:
        found = hits(Path(arg))
        bad += bool(found)
        print(f"{'FAIL' if found else 'ok  '} {arg}" + "".join(f"\n     - {h}" for h in found))
    sys.exit(1 if bad else 0)
