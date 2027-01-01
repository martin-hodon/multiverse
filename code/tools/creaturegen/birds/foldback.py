#!/usr/bin/env python3
"""EVERY FEATHER FOLDED POINTING BACK (2026-12-29): foldback.py [--dry] [NAME ...] (default: every bird with a spread wing).
A spread wing's feathers wait inside the standing body, each on two bones that carry it out (nbwing.aloft). They were laid
there whichever way round hid them best, half of them pointing FORWARD: opening, those swung back through 150 degrees while
their neighbours swung out the other way -- two wings crossing each other. A folded wing's feathers all point back. So each
that points forward is turned end for end about its own middle, on the line it lay on, and its turn aloft worked out anew:
the spread wing is where it was (asked: SAME), and the whole of it opens one way. nbwing.aloft lays them so itself now;
this is for the assets already written -- idempotent."""
import json, math, os, sys
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bg import fmt
from nbwing import _rx, _ry, unfold
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../assets/creatures/birds")
SAME = 5e-4   # (m: how far a feather's ends may lie from where they were aloft)

def world(P, pid):
    o = [0, 0, 0]
    while pid: o = [a + b for a, b in zip(o, P[pid]["pos"])]; pid = P[pid].get("parent")
    return o

def aloft(P, yb, v):
    """where a rest point on the bones `yb` y, x stands aloft (in the wing's own frame: the arm's dihedral left out)"""
    xb = yb[:-2] + "x" + yb[-1]
    for b, turn, k in ((xb, _rx, 0), (yb, _ry, 1)):
        o = world(P, b); v = [a + c for a, c in zip(turn([a - c for a, c in zip(v, o)], math.radians(P[b]["flyRot"][k])), o)]
    return v

def run(name, dry):
    path = os.path.join(D, name + ".json"); d = read(path)
    P = {p["id"]: p for p in d.get("parts") or []}
    rows = {}
    for s in d.get("sculpt", {}).get("shape", []):
        for r in (s.get("rows") or []) if s.get("type") == "feathers" else []:
            if r.get("bone", "").startswith("ws") and r["bone"].endswith("xL"): rows.setdefault(r["bone"], []).append(r)
    turned, worst, turns = 0, 0, []
    for xb, rs in rows.items():
        yb = xb[:-2] + "yL"; main = max(rs, key=lambda r: math.dist(r["at"], r["to"])); a, b = main["at"], main["to"]
        if b[0] > a[0]:
            old = [aloft(P, yb, v) for v in (a, b)]; mid = [(p + q) / 2 for p, q in zip(a, b)]
            be = (P[yb]["flyRot"][1] + 360) % 360 - 180
            for r in rs:
                for k in ("at", "to"): r[k] = [round(2 * mid[0] - r[k][0], 4), round(2 * mid[1] - r[k][1], 4), r[k][2]]
            be, q, c = unfold(main["at"], old[0], be)
            wing = world(P, P[yb]["parent"])
            for s, sg in (("L", 1), ("R", -1)):
                rel = lambda u, v: [round(u[0] - v[0], 4), round(u[1] - v[1], 4), round((u[2] - v[2]) * sg, 4)]
                Y, X = P[xb[:-2] + "y" + s], P[xb[:-2] + "x" + s]
                Y["pos"], Y["flyRot"], X["pos"] = rel(q, wing), [0, round(be * sg, 2), 0], rel(c, q)
            worst = max(worst, *(math.dist(p, aloft(P, yb, v)) for p, v in zip(old, (main["at"], main["to"])))); turned += 1
        turns.append(P[yb]["flyRot"][1])
    if not turns: return
    print(f"{name}: {turned} of {len(turns)} turned round; now they open by {min(turns):.0f}..{max(turns):.0f} degrees; aloft {worst * 1000:.2f} mm off{'  <--' if worst > SAME else ''}")
    if turned and not dry: open(path, "w").write(fmt(d) + "\n")

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--dry"]
    for n in a or sorted(f[:-5] for f in os.listdir(D) if f.endswith(".json")): run(n, "--dry" in sys.argv)
