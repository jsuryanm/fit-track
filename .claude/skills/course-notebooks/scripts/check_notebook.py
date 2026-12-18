"""Check that course notebooks follow the house template. Exit 1 on any problem.

Usage: python check_notebook.py NB.ipynb [NB.ipynb ...]
"""

import json
import re
import sys
from pathlib import Path

H1 = re.compile(r"^# \S+ Notebook \d{2}: .+", re.M)
LEVEL = re.compile(r"^\*\*.+\| Mixed Level Class\*\*", re.M)
REQUIRED = [
    ("## 🎯 Learning Objectives", "objectives heading"),
    ("## 📖 Table of Contents", "table of contents heading"),
    ("🔰", "a 🔰 BEGINNER block"),
    ("🎓", "a 🎓 INTERMEDIATE/ADVANCED block"),
    ("### 🎉 What You Learned", "'What You Learned' heading"),
    ("### 💡 Practice Exercises", "'Practice Exercises' heading"),
]
TOC_LINK = re.compile(r"\]\(#([\w-]+)\)")
ANCHOR = re.compile(r'<a id="([\w-]+)"></a>')


def check(path: Path) -> list[str]:
    nb = json.loads(path.read_text(encoding="utf-8"))
    cells = nb["cells"]
    md = "\n".join("".join(c["source"]) for c in cells if c["cell_type"] == "markdown")
    errs = []
    first = "".join(cells[0]["source"]) if cells else ""
    if cells[0]["cell_type"] != "markdown" or not H1.search(first):
        errs.append("first cell must be markdown with '# <emoji> Notebook NN: <Topic>'")
    if not LEVEL.search(first):
        errs.append("first cell needs '**<Framework> <version>+ | Mixed Level Class**'")
    errs += [f"missing {what}" for needle, what in REQUIRED if needle not in md]
    if not re.search(r"### 📚 Next|### 🎓 Course Complete", md):
        errs.append("missing '### 📚 Next: Notebook NN - ...' (or '### 🎓 Course Complete' in the last)")
    links, anchors = set(TOC_LINK.findall(md)), set(ANCHOR.findall(md))
    errs += [f"TOC link #{a} has no <a id> anchor" for a in sorted(links - anchors)]
    if len(links) < 4:
        errs.append(f"TOC has {len(links)} linked sections, expected >= 4")
    code = [c for c in cells if c["cell_type"] == "code"]
    if not code or "✅" not in "".join(code[0]["source"]):
        errs.append("first code cell should be the '# Setup' cell printing '✅ ...'")
    if any(c.get("outputs") or c.get("execution_count") for c in code):
        errs.append("code cells must have no saved outputs (clear them)")
    n_md = len(cells) - len(code)
    if not 12 <= len(cells) <= 40 or not 0.5 <= n_md / max(len(code), 1) <= 2.5:
        errs.append(f"{len(cells)} cells ({n_md} md / {len(code)} code): want 12-40, about 1:1")
    return errs


if __name__ == "__main__":
    bad = 0
    for arg in sys.argv[1:]:
        errs = check(Path(arg))
        bad += bool(errs)
        print(f"{'FAIL' if errs else 'ok  '} {arg}" + "".join(f"\n     - {e}" for e in errs))
    sys.exit(1 if bad else 0)
