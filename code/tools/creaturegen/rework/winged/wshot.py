#!/usr/bin/env python3
"""wshot.py OUTDIR VIEWS NAME [NAME...]: insects/mshot.py for the WINGED ones -- several species of assets/creatures/others
in ONE browser run (cshot.py's lock: one browser at a time), framed by winged/views/<name>.json. The species written
here are not in assets/index.json yet (the caller lists them from NEW.txt), so the page is served an index.json with
every winged/views/* name added to "Others" -- in memory: the file on disk is never touched.
Views: side, top, q, head, headside, rear, front, under."""
import http.server, json, os, sys
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "/home/martin/store/apps/multiverse/"
sys.path.insert(0, REPO + "code/tools/creaturegen/dozen")
import cshot

class Aug(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?")[0].endswith("/multiverse/assets/index.json"):
            d = json.load(open(REPO + "assets/index.json"))
            cat = next(c for c in d["categories"] if c["name"] == "Others")
            for f in sorted(os.listdir(os.path.join("/home/martin/store/apps/multiverse/temp/views", os.path.basename(HERE)))):
                p = "creatures/others/" + f[:-5]
                if f.endswith(".json") and p not in cat["paths"]: cat["paths"].append(p)
            body = json.dumps(d).encode(); print("  (index served with the winged ones)", flush=True)
            self.send_response(200); self.send_header("content-type", "application/json"); self.send_header("content-length", str(len(body)))
            self.end_headers(); self.wfile.write(body)
        else: super().do_GET()
http.server.SimpleHTTPRequestHandler = Aug

out, views, names = sys.argv[1], sys.argv[2].split(","), sys.argv[3:]
os.makedirs(out, exist_ok=True)
pre = "creatures/others/"
ready = "__assets.bodies.ready() && performance.now() > 4000"
def W(p): return [-p[2], p[1], p[0]]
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
    else: return cshot.LOOK % v
    e, a = W(eye), W(at)
    return ("(() => { const B = __assets.assetBox(); const e = B.min.clone().set(%r, %r, %r), a = B.min.clone().set(%r, %r, %r);"
            " __assets.nav.lookAt(e, a); return 1; })()" % (*e, *a))
extra = []
for i, n in enumerate(names):
    if i:
        extra.append({"js": f"__assets.show({json.dumps(pre + n)}); 1", "wait": 2500})
        extra.append({"until": ready, "timeout": 300, "wait": 1500})
    extra.append({"js": "(()=>{const B=__assets.assetBox(); return [%s, B.min.toArray().map(v=>+v.toFixed(4)), B.max.toArray().map(v=>+v.toFixed(4)), document.getElementById('err').textContent.slice(0,300), __assets.source.has(%s), (__assets.person||[]).length]})()" % (json.dumps(n), json.dumps(pre + n))})
    for v in views: extra.append({"js": look(n, v), "wait": 700, "shot": os.path.join(out, f"{n}_{v}.png")})
sys.argv = ["cshot.py", pre + names[0], names[0], out, "", "--extra", json.dumps(extra)]
cshot.main()
try: os.remove(os.path.join(out, names[0] + "_.png"))
except OSError: pass
