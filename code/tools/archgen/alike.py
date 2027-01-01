"""alike.py -- SOLIDS OF ONE MAKE SAID TOGETHER (2026-12-29): a grid of steel is two thousand struts, each a solid of its own.

    {"rods": r, "lines": "..."}                     square struts, r half their thickness: x y z of each one's foot, x y z on to its head, both
                                                    said from the strut before (ravenna.py `rails` made them so; code/js/arch/solids.js makes them again)
    {"walk": .., "side": .., "of": points, "many": "..."}    carved solids (carved.py) walked the same way, each standing once: x y z of its place,
    {"rings": n, "of": points, "many": "..."}                said from the one before it, then its points; rings of one size the same
`gather(list)` finds them in the list solids.py wrote. Lengths are thousandths of a metre (`per` others)."""
import json, math
import carved

size = lambda v: len(json.dumps(v, separators=(",", ":")))
BOX = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
STRUT = carved.walk([t for q in BOX for t in ((q[0], q[2], q[1]), (q[0], q[3], q[2]))])   # (how a strut is walked: its corners' order, ops, side numbers)
OFF = 2.2   # (how far, in the solid's thousandths, a corner may be from where the strut's rule puts it: rounding, twice)


def frame(d):
    """the two ways across a strut that runs along d (a unit)"""
    u = (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0); a = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]); m = math.sqrt(sum(c * c for c in a)) or 1; a = [c / m for c in a]
    return a, [a[1] * d[2] - a[2] * d[1], a[2] * d[0] - a[0] * d[2], a[0] * d[1] - a[1] * d[0]]


def strut(Q):
    """eight corners in the walk's order, whole numbers -> (r, foot and head) if `rails` would make them"""
    P = [None] * 8
    for v, q in zip(STRUT[0], Q): P[v] = q
    a, b = ([sum(p[c] for p in P[k:k + 4]) / 4 for c in range(3)] for k in (0, 4)); d = [q - p for p, q in zip(a, b)]; l = math.sqrt(sum(c * c for c in d))
    if l < 1: return None
    r = (math.dist(P[0], P[2]) + math.dist(P[4], P[6])) / 4 / math.sqrt(2); A, B = frame([c / l for c in d]); ends = [round(c) for c in a + b]
    for o, k in ((ends[:3], 0), (ends[3:], 4)):
        for p, (s, t) in zip(P[k:k + 4], ((-1, -1), (1, -1), (1, 1), (-1, 1))):
            if any(abs(o[c] + r * (s * A[c] + t * B[c]) - p[c]) > OFF for c in range(3)): return None
    return r, ends


def gather(S, pack, unpack):
    said = (carved.three(STRUT[1]), pack(STRUT[2])); rods, many, out = {}, {}, []
    for s in S:
        at, per = s.get("at", [0, 0, 0]), s.get("per", 1000)
        if "pts" not in s or isinstance(at, str) or len(at) != 3: out.append(s); continue
        o = [round(v * per) for v in at]
        if any(v / per != w for v, w in zip(o, at)): out.append(s); continue
        L = unpack(s["pts"])
        if (s.get("walk"), s.get("side")) == said:
            q = strut([tuple(c + d for c, d in zip(p, o)) for p in carved.walked(STRUT[1], STRUT[2], L)[0]])
            if q:
                near = next((k for k in rods if k[1] == per and abs(k[0] - q[0]) <= 1), (q[0], per)); rods.setdefault(near, []).append((q, s)); continue
        head = {k: v for k, v in s.items() if k not in ("at", "pts")}
        head["of"] = len(L) // 3
        many.setdefault(json.dumps(head), (head, []))[1].append((o, L, s))
    for (_, per), L in rods.items():
        r = sum(q[0] for q, _ in L) / len(L); was, dir_, T = [0] * 3, [0] * 3, []
        for (_, e), _ in L: d = [e[c + 3] - e[c] for c in range(3)]; T += [e[c] - was[c] for c in range(3)] + [d[c] - dir_[c] for c in range(3)]; was, dir_ = e[:3], d
        new = {"rods": round(r / per, 4), "lines": pack(T), **({"per": per} if per != 1000 else {})}; old = [s for _, s in L]
        out += [new] if size(new) < size(old) else old
    for head, L in many.values():
        was, T = [0] * 3, []
        for o, pts, _ in L: T += [a - b for a, b in zip(o, was)] + pts; was = o
        new = {**head, "many": pack(T)}; old = [s for *_, s in L]; out += [new] if size(new) < size(old) else old
    return out
