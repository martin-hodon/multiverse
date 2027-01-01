#!/usr/bin/env python3
"""THE DUMPED FILES STAY DUMPS (2026-12-01): the world files code/tools/jsonedit.py edits by path (periods.json, farms.json,
ships.json, shrines.json) are each written exactly as a json dump writes them -- one hand-laid line (a list kept on
one line, an indent off by two) and jsonedit refuses the whole file. Names each file that is not, and its first line
that differs from its own dump.

    python3 test/formcheck.py
"""
import difflib, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "code", "tools"))
from jsonedit import form   # noqa: E402

FILES = {"assets/world/periods.json": 2, "assets/world/farms.json": 1, "assets/world/ships.json": 1, "assets/world/shrines.json": 1}
bad = 0
for rel, ind in FILES.items():
    raw = open(os.path.join(ROOT, rel), encoding="utf-8").read()
    if form(raw):
        continue
    bad += 1
    out = json.dumps(json.loads(raw), indent=ind, ensure_ascii=False) + ("\n" if raw.endswith("\n") else "")
    first = next((l for l in difflib.unified_diff(raw.splitlines(), out.splitlines(), lineterm="", n=0) if l.startswith("@@")), "")
    print(f"{rel}: not a plain json dump (indent {ind}) -- first difference {first}; lay the lines out as the dump does")
print("FAIL" if bad else "PASS")
sys.exit(1 if bad else 0)
