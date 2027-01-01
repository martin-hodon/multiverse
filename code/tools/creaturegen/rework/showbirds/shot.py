#!/usr/bin/env python3
# shot.py NAME VIEWS [--fly] [--dress JSON SUFFIX] : dozen/cshot.py renders of one showbird into the scratch folder (one
#   browser at a time: cshot flocks). --fly: after the standing views the `fly` box ticked and the bird shot aloft from
#   the side, the front three-quarter and below-side, at two moments of the wing beat (NAME_fly_side1.png ...)
import sys, os, json, subprocess
CG = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, CG + "/dozen")
from cshot import LOOK
OUT = "/home/martin/store/apps/multiverse/temp/shots/species2/showbirds"
name, views = sys.argv[1], sys.argv[2]
tag = name; cmd_x = []
if "--dress" in sys.argv:
    i = sys.argv.index("--dress"); cmd_x = ["--dress", sys.argv[i + 1]]; tag = name + "_" + sys.argv[i + 2]
extra = []
if "--fly" in sys.argv:
    extra.append({"js": "document.getElementById('fly').click(); 1", "wait": 3500})
    for k in (1, 2):
        for v in ("side", "q", "front"):
            extra.append({"js": LOOK % v, "wait": 350 if k == 1 else 200, "shot": os.path.join(OUT, f"{tag}_fly_{v}{k}.png")})
os.makedirs(OUT, exist_ok=True)
cmd = ["timeout", "600", "python3", CG + "/dozen/cshot.py", "creatures/birds/" + name, tag, OUT, views or "side"] + cmd_x
if extra: cmd += ["--extra", json.dumps(extra)]
r = subprocess.run(cmd, cwd="/home/martin/store/apps/multiverse", capture_output=True, text=True)
for ln in (r.stdout + r.stderr).splitlines():
    if "shot " in ln and ln.strip().startswith("shot"): continue
    print(ln[:300])
