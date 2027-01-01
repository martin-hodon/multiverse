#!/usr/bin/env python3
"""PRIMARY COVERTS ON THE HAND (2026-12-19): pcovfix.py [--dry] [NAME ...] (default: every bird with a spread wing) -- the
spread wing's primary coverts (nbwing `sppcov`, a band along the hand's leading edge) lay ahead of the primaries' roots
with sky between: aloft, from below, they read as a strip floating in front of the hand. Each pcov row is moved back
(chordwise, in the spread wing's frame -- by forward kinematics of its row bones, as flyck.py) until its rear edge
overlaps the primaries' roots by a quarter of its width. nbwing.aloft lays them there itself now (x0f .16 -> .28);
this is for the assets already written -- idempotent (a row already overlapping is left)."""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nbwing import _rx, _ry, _rz
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../assets/creatures/birds")

def fk(P, r):
    """the row's (rotation, map) aloft: v -> its spread position"""
    def world(pid):
        o = [0, 0, 0]; q = pid
        while q: o = [a + b for a, b in zip(o, P[q]["pos"])]; q = P[q].get("parent")
        return o
    xb = r["bone"]; zb = P[xb]["parent"] if P[xb]["parent"].startswith("wz") else None; yb = P[zb or xb]["parent"]
    c = world(xb); q = world(yb); pz = world(zb) if zb else None
    al = math.radians(P[xb]["flyRot"][0]); be = math.radians(P[yb]["flyRot"][1]); ga = math.radians(P[zb]["flyRot"][2]) if zb else 0
    def T(v):
        v = [v[k] - c[k] for k in range(3)]; v = _rx(v, al); v = [v[k] + c[k] for k in range(3)]
        if zb: v = [v[k] - pz[k] for k in range(3)]; v = _rz(v, ga); v = [v[k] + pz[k] for k in range(3)]
        v = [v[k] - q[k] for k in range(3)]; v = _ry(v, be); return [v[k] + q[k] for k in range(3)]
    def Rinv(u):   # (a direction aloft back to the rest frame)
        u = _ry(u, -be)
        if zb: u = _rz(u, -ga)
        return _rx(u, -al)
    return T, Rinv

def run(name, dry):
    path = os.path.join(D, name + ".json"); txt = open(path).read(); d = json.loads(txt)
    S = {s.get("id"): s for s in d.get("sculpt", {}).get("shape", []) if s.get("type") == "feathers"}
    if "sppcov" not in S or "spprim" not in S: return
    P = {p["id"]: p for p in d["parts"]}
    ends = lambda r: (r["at"], r.get("to") or [r["at"][k] + r["dir"][k] * r["len"] for k in range(3)])
    roots = []
    for r in S["spprim"]["rows"]:
        T, _ = fk(P, r); roots.append(T(ends(r)[0]))
    moved = []
    for r in S["sppcov"]["rows"]:
        T, Rinv = fk(P, r); a, b = (T(v) for v in ends(r))
        zc = (a[2] + b[2]) / 2; xc = (a[0] + b[0]) / 2
        near = min(roots, key=lambda q: abs(q[2] - zc))   # (the primary rooted nearest along the span)
        need = (xc - r["w"] / 2) - (near[0] + .25 * r["w"])   # (> 0: the covert's rear edge (w: its full width) short of that root)
        if need <= 1e-4: continue
        u = Rinv([-need, 0, 0])
        for k in ("at", "to"):
            if k in r: r[k] = [round(r[k][i] + u[i], 4) for i in range(3)]
        moved.append(round(need, 4))
    if not moved: return print(name, "-- ok")
    print(name, "pcov moved back", moved)
    if dry: return
    L = txt.split("\n"); i = next(k for k, l in enumerate(L) if '"id": "sppcov"' in l)
    m = re.match(r'(\s*)(\{.*\})(,?)\s*$', L[i]); L[i] = m.group(1) + json.dumps(S["sppcov"]) + m.group(3)
    out = "\n".join(L); json.loads(out); open(path, "w").write(out)

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--dry"]; dry = "--dry" in sys.argv
    for n in a or sorted(f[:-5] for f in os.listdir(D) if f.endswith(".json")): run(n, dry)
