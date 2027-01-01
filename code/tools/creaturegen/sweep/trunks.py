#!/usr/bin/env python3
"""TRUNKS AS SWEEPS (2026-12-30): a whale's trunk built as a round tube a bone (sc/sea3/gen/cetlib.py trunk_tubes), each
blended into the next, stands proud at every joint -- the smooth union of a surface with itself lies k/4 outside it --
and the short KEELS on its stock are beads of their own: the bumpy rear of the blue whale. Made ONE `sweep` (sculpt.js):
the tubes' own centres and radii end to end, the keels gone into its section (`aspect`: as deep as they stood).

  python3 trunks.py sea/dolphin sea/beluga ...      RE-RUN after the species' own generator (it writes the tubes back)
  python3 trunks.py --blend sea/orca ...            a PATTERNED trunk stays tubes (its coat is laid in the tubes' frame):
                                                    only the joints' blend is brought down
Idempotent."""
import math, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import creaturefold as cf
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))


def lerp_at(P, x, k):
    for a, b in zip(P, P[1:]):
        if a[0] >= x >= b[0]: t = (a[0] - x) / ((a[0] - b[0]) or 1); return a[k] + (b[k] - a[k]) * t
    return (P[0] if x > P[0][0] else P[-1])[k]


def join(sp):
    f = os.path.join(ROOT, "assets", "creatures", sp + ".json"); d = cf.unfold(cf.read(f)); sh = d["sculpt"]["shape"]
    T = [p for p in sh if re.match(r"trunk\d*$", p.get("id", "")) and p.get("type") == "tube"]
    if len(T) < 2: print(sp, "skipped: no trunk of tubes"); return
    pts, knots = [list(p) for p in T[0]["pts"]], []
    for a, b in zip(T, T[1:]):
        xm = (a["pts"][-1][0] + b["pts"][0][0]) / 2          # (the overlap's middle: where the one bone hands over to the next)
        pts = [p for p in pts if p[0] > xm] + [list(p) for p in b["pts"] if p[0] <= xm]; knots.append(xm)
    out = [pts[0]]
    for p in pts[1:-1]:
        if out[-1][0] - p[0] > .25 * p[3]: out.append(p)
    pts = out + [pts[-1]]
    # (the keels: how far above and below they stand, as a smooth swell of the section's depth along the stock)
    K = [p for p in sh if re.match(r"keel[DV]\d*$", p.get("id", "")) and p.get("type") == "tube"]
    if K:
        xs = [q[0] for k in K for q in k["pts"]]; x0, x1 = max(xs), min(xs); gain = {}
        for side, sg in (("D", 1), ("V", -1)):
            g = [sg * (q[1] + sg * q[3] - lerp_at(pts, q[0], 1)) - lerp_at(pts, q[0], 3) for k in K if k["id"][4] == side for q in k["pts"]]
            gain[side] = max(0.0, sum(g) / len(g)) if g else 0.0
        for q in pts:
            m = 1.6 * (x0 - x1) / 2 + 1e-9; w = max(0.0, 1 - ((q[0] - (x0 + x1) / 2) / m) ** 2) ** 2 * 1.2
            u, v = gain["D"] * w, gain["V"] * w; q[1] += (u - v) / 2; q.append(round(1 + (u + v) / 2 / q[3], 4))
    S = [0.0]
    for a, b in zip(pts, pts[1:]): S.append(S[-1] + math.dist(a[:3], b[:3]))
    share = lambda x: next(S[i] + (S[i + 1] - S[i]) * (pts[i][0] - x) / (pts[i][0] - pts[i + 1][0]) for i in range(len(pts) - 1) if pts[i][0] >= x >= pts[i + 1][0]) / S[-1]
    one = {k: v for k, v in T[1].items() if k not in ("bone", "pts", "id", "type")}
    chain, at = [T[0].get("bone") or "body"], []
    for t, x in zip(T[1:], knots):
        if (t.get("bone") or "body") != chain[-1]: chain.append(t.get("bone") or "body"); at.append(round(share(x), 4))
    one = {"id": "trunk", "type": "sweep", "bones": chain, "knotsAt": at, "spread": .7, **one, "pts": [[round(v, 4) for v in p] for p in pts]}
    i = sh.index(T[0]); gone = [id(p) for p in T + K]; d["sculpt"]["shape"] = [one if p is T[0] else p for p in sh if p is T[0] or id(p) not in gone]
    cf.write(f, d); print(sp, f"{len(T)} tubes, {len(K)} keels -> one sweep of {len(pts)} points along", " ".join(chain))


def blend(sp):
    f = os.path.join(ROOT, "assets", "creatures", sp + ".json"); d = cf.unfold(cf.read(f)); n = 0
    for p in d["sculpt"]["shape"]:
        if re.match(r"trunk\d*$", p.get("id", "")) and p.get("type") == "tube":
            k = round(.12 * min(q[3] for q in p["pts"]), 4)
            if p.get("k", 0) > k: p["kc"] = p.get("kc", p["k"]); p["k"] = k; n += 1
    # (its stub keels, a bead each: one ridge above and one below, laid along the trunk's own line, sinking into it at both ends)
    sh = d["sculpt"]["shape"]; T = sorted((q for p in sh if re.match(r"trunk\d*$", p.get("id", "")) for q in p["pts"]), key=lambda q: -q[0])
    for side, sg in (("D", 1), ("V", -1)):
        K = [p for p in sh if re.match(f"keel{side}\\d*$", p.get("id", "")) and p.get("type") == "tube"]
        if len(K) < 2: continue
        Q = [q for k in K for q in k["pts"]]; r = sum(q[3] for q in Q) / len(Q); x0, x1 = max(q[0] for q in Q), min(q[0] for q in Q); w = x0 - x1
        up = sum(sg * (q[1] - lerp_at(T, q[0], 1)) + q[3] - lerp_at(T, q[0], 3) for q in Q) / len(Q); pts = []
        for i in range(13):
            x = x0 + .25 * w - 1.35 * w * i / 12; e = math.sin(math.pi * i / 12) ** .7; R = lerp_at(T, x, 3)
            pts.append([round(x, 4), round(lerp_at(T, x, 1) + sg * (R + up * e - r - r * .6 * (1 - e)), 4), 0, round(r * (.6 + .4 * e), 4)])
        bones = []
        for k in K:
            if (k.get("bone") or "body") not in bones: bones.append(k.get("bone") or "body")
        one = {**{k: v for k, v in K[0].items() if k not in ("bone", "pts", "id", "type")}, "id": f"keel{side}", "type": "sweep", "bones": bones, "pts": pts}
        if len(bones) == 1: one.pop("bones"); one["bone"] = bones[0]
        gone = [id(p) for p in K]; sh[:] = [one if p is K[0] else p for p in sh if p is K[0] or id(p) not in gone]
    cf.write(f, d); print(sp, n, "joints' blend brought down")


if __name__ == "__main__":
    a = sys.argv[1:]; todo = blend if "--blend" in a else join
    for sp in a:
        if not sp.startswith("--"): todo(sp)
