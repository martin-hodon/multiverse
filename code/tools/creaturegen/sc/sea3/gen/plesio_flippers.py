#!/usr/bin/env python3
# plesio_flippers.py (2026-11-21): the plesiosaur's FLIPPERS from plesio.py put into today's plesiosaurus.json, and
# nothing else of it -- plesio.py no longer reproduces the file (sharp/teeth.py made its teeth horns afterwards), so it
# is run, its flipper lines (fore0..2, hind0..2: one `sheet` a layer since 2026-11-21) taken, and the file put back
# with those lines in place of its old flipper lines (fore0_0 ... hind2_31: the `tri` faces they were, or the sheets).
# Every other line stays as it was. Run from anywhere: python3 code/tools/creaturegen/sc/sea3/gen/plesio_flippers.py
import json, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, "../..", "..", "..", "..", "..", "assets", "creatures", "sea", "plesiosaurus.json")
keep = tempfile.NamedTemporaryFile(suffix=".json", delete=False).name
shutil.copy(F, keep)
try:
    subprocess.run([sys.executable, "plesio.py"], cwd=HERE, check=True)
    gen = open(F).read().split("\n")
finally:
    shutil.copy(keep, F); os.unlink(keep)
cur = open(F).read().split("\n")
sid = lambda l: (re.match(r'\s*\{"id": "([^"]+)"', l) or [None, None])[1]
FLIP = re.compile(r"^(fore|hind)\d(_\d+)?$")
new = [l.rstrip().rstrip(",") + "," for l in gen if sid(l) and FLIP.match(sid(l))]
out, done = [], False
for l in cur:
    if sid(l) and FLIP.match(sid(l)):
        if not done: out += new; done = True
        continue
    out.append(l)
for i in range(1, len(out)):   # (no comma before the list's end)
    if out[i].lstrip().startswith("]") and out[i - 1].rstrip().endswith(","): out[i - 1] = out[i - 1].rstrip()[:-1]
txt = "\n".join(out)
d = json.loads(txt)
open(F, "w").write(txt)
print("plesiosaurus: flippers", len(new), "shapes", len(d["sculpt"]["shape"]))
