#!/usr/bin/env python3
"""hshot.py (rework/herps2 copy, 2026-12-19: its views/ folder) OUTDIR VIEWS NAME [NAME...]: (a copy of rework/insects/mshot.py) several species of assets/creatures/others in ONE
browser run -> OUTDIR/<name>_<view>.png, framed by views/<name>.json (written by the herps scripts: box and head,
creature coords). Views: side, top, q, head, headside, rear, under, front, headtop, headfront."""
import json, os, sys
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/martin/store/apps/multiverse/code/tools/creaturegen/dozen")
import cshot
out, views, names = sys.argv[1], sys.argv[2].split(","), sys.argv[3:]
os.makedirs(out, exist_ok=True)
pre = os.environ.get("MSHOT_DIR", "creatures/others/")
ready = "__assets.bodies.ready() && performance.now() > 4000"
def W(p): return [-p[2], p[1], p[0]]   # creature (x fwd, y up, z left) -> the viewer's world (rotY -pi/2)
def look(n, v):
    f = os.path.join("/home/martin/store/apps/multiverse/temp/views", os.path.basename(HERE), n + ".json")
    if not os.path.exists(f): return cshot.LOOK % v
    V = read(f); lo, hi = V["box"]
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]; S = [hi[i] - lo[i] for i in range(3)]; L = max(S[0], S[2])
    h, hr = V["head"], V["headR"]
    at = c
    if v == "side": eye = [c[0], c[1] + L * .15, c[2] - L * 1.25]
    elif v == "top": eye = [c[0] - L * .02, c[1] + L * 1.5, c[2]]
    elif v == "q": eye = [c[0] + L * .85, c[1] + L * .6, c[2] + L * .85]
    elif v == "rear": eye = [c[0] - L * .9, c[1] + L * .55, c[2] - L * .8]
    elif v == "front": eye = [c[0] + L * 1.3, c[1] + L * .2, c[2]]
    elif v == "under": eye = [c[0] + L * .3, c[1] - L * .9, c[2] - L * .9]
    elif v == "head": at = h; eye = [h[0] + hr * 4.2, h[1] + hr * 2.2, h[2] + hr * 3.2]
    elif v == "headside": at = h; eye = [h[0] + hr * .5, h[1] + hr * .8, h[2] - hr * 5]
    elif v == "headtop": at = h; eye = [h[0] - hr * .3, h[1] + hr * 5.5, h[2] + hr * .01]
    elif v == "headfront": at = h; eye = [h[0] + hr * 5, h[1] + hr * 1.2, h[2] + hr * .8]
    elif v == "headback": at = [h[0] - hr * 1.5, h[1] - hr * 2.5, h[2]]; eye = [h[0] - hr * 7, h[1] + hr * .5, h[2] + hr * 1.5]
    elif v == "headrear": at = h; eye = [h[0] - hr * 3.5, h[1] + hr * 2.5, h[2] - hr * 3.5]
    else: return cshot.LOOK % v
    e, a = W(eye), W(at)
    return ("(() => { const B = __assets.assetBox(); const e = B.min.clone().set(%r, %r, %r), a = B.min.clone().set(%r, %r, %r);"
            " __assets.nav.lookAt(e, a); return 1; })()" % (*e, *a))
extra = []
# (a name may carry a variant: giant-tortoise@saddleback -- picked as the bar does, shot as <name>-<variant>_<view>.png)
prev = None
for i, nv in enumerate(names):
    n, _, var = nv.partition("@")
    if i and n != prev:
        extra.append({"js": f"__assets.show({json.dumps(pre + n)}); 1", "wait": 2500})
        extra.append({"until": ready, "timeout": 300, "wait": 1500})
    extra.append({"js": f"__assets.pickDress({json.dumps({'variant': var} if var else None)}); 1", "wait": 1500})
    extra.append({"until": ready, "timeout": 300, "wait": 1500})
    prev = n
    tag = n + ("-" + var.replace(" ", "_") if var else "")
    for v in views: extra.append({"js": look(n, v), "wait": 700, "shot": os.path.join(out, f"{tag}_{v}.png")})
names[0] = names[0].partition("@")[0]
sys.argv = ["cshot.py", pre + names[0], names[0], out, "", "--extra", json.dumps(extra)]
cshot.main()   # (cshot's own view list is empty: it leaves one stray <first>_.png, removed here)
try: os.remove(os.path.join(out, names[0] + "_.png"))
except OSError: pass
