#!/usr/bin/env python3
"""THE DUMPED FILES STAY DUMPS (2026-12-01): the world files code/tools/jsonedit.py edits by path (periods.json, farms.json,
ships.json, shrines.json) are each written exactly as a json dump writes them -- one hand-laid line (a list kept on
one line, an indent off by two) and jsonedit refuses the whole file. Names each file that is not, and its first line
that differs from its own dump. And no part of a building stands on its head (2027-01-01): a height below nothing is a
generator's sum gone wrong (a pier whose bank is already over its top), and draws the part inside out or not at all.

    python3 test/formcheck.py
"""
import difflib, glob, json, os, re, sys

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
for path in sorted(glob.glob(os.path.join(ROOT, "assets/architecture/**/*.json"), recursive=True)):
    upside = re.findall(r'"height":\s*-[\d.]+', open(path, encoding="utf-8").read())
    if upside:
        bad += 1
        print(f"{os.path.relpath(path, ROOT)}: {len(upside)} part(s) with a height below nothing ({upside[0]})")
print("FAIL" if bad else "PASS")
sys.exit(1 if bad else 0)
