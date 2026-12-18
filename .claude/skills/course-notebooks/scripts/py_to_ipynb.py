"""Convert a percent-format .py source into an output-free nbformat-4 notebook.

Cells start with `# %%` (code) or `# %% [markdown]` (markdown). In markdown cells
every line is prefixed with `# ` (or is a bare `#`), which is stripped.

Usage: python py_to_ipynb.py SOURCE.py [OUT.ipynb]   (default: same name, .ipynb)
"""

import json
import re
import sys
from pathlib import Path

MARKER = re.compile(r"^# %%( \[markdown\])?\s*$")


def _strip_md(line: str) -> str:
    if line in ("#", ""):
        return ""
    if line.startswith("# "):
        return line[2:]
    raise ValueError(f"markdown line not prefixed with '# ': {line!r}")


def _source(lines: list[str]) -> list[str]:
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return [ln + "\n" for ln in lines[:-1]] + lines[-1:]


def convert(text: str) -> dict:
    cells: list[dict] = []
    kind, buf = None, []

    def flush() -> None:
        if kind is None:
            return
        body = [_strip_md(ln) for ln in buf] if kind == "markdown" else buf
        src = _source(list(body))
        if not src:
            return
        cell = {"cell_type": kind, "metadata": {}, "source": src}
        if kind == "code":
            cell |= {"execution_count": None, "outputs": []}
        cells.append(cell)

    for line in text.splitlines():
        m = MARKER.match(line)
        if m:
            flush()
            kind, buf = ("markdown" if m.group(1) else "code"), []
        elif kind is not None:
            buf.append(line)
    flush()
    if not cells:
        raise ValueError("no '# %%' cells found")
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "pygments_lexer": "ipython3"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


if __name__ == "__main__":
    src = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_suffix(".ipynb")
    nb = convert(src.read_text(encoding="utf-8"))
    for i, c in enumerate(nb["cells"]):
        c["id"] = f"cell-{i:02d}"
    out.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{out}: {len(nb['cells'])} cells")
