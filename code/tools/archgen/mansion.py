"""mansion.py -- A GREAT HOUSE OF BLOCKS ON A STAGE (2027-01-01; royal_pavilion.py, winter_palace.py): blocks.py's enclosures, the walls they share
found by themselves, their floors, and all of it handed to a Stage beside its meshes.

    block("saloon", ...) ...                       blocks.py
    meet([(x, z), (x, z, (0, 1)) ...])             where two blocks stand wall to wall: no windows, a doorway at every point given (on these storeys)
    decks({"stair hall": [(storey, (w, l, x, z))]})    their floors and ceilings, with the stairs' wells
    take(S, lambda name: "stone")                  into the stage, each painted as the role says"""
import math
import blocks
from blocks import BAL, BLOCKS, FLAT, add, build, doorway, edge, inset, late, party, parts, r3


def shared(a, b):
    """the stretches (p, q) along which two blocks stand face to face"""
    A, B, out = BLOCKS[a], BLOCKS[b], []
    for i in range(len(A["pts"])):
        p, _, L, e = edge(A, i)
        for j in range(len(B["pts"])):
            r, s, M, f = edge(B, j); w = lambda c: ((c[0] - p[0]) * e[0] + (c[1] - p[1]) * e[1], (c[0] - p[0]) * e[1] - (c[1] - p[1]) * e[0])
            if e[0] * f[0] + e[1] * f[1] > -.999 or abs(w(r)[1]) > .06: continue
            u, v = max(0, min(w(r)[0], w(s)[0])), min(L, max(w(r)[0], w(s)[0]))
            if v - u > .6: out.append(((p[0] + e[0] * u, p[1] + e[1] * u), (p[0] + e[0] * v, p[1] + e[1] * v)))
    return out


def meet(doors=(), w=1.6, h=3.0, head=FLAT, skip=(), middle=None):
    """every shared wall a `party`, and the doorways through them; `middle(a, b)`: the storeys with a doorway in the middle of every wall two blocks share"""
    left = list(doors); names = list(BLOCKS)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if {a, b} in skip: continue
            for p, q in shared(a, b):
                party(a, b, p, q); L = math.dist(p, q)
                if middle and L > 4.5: [doorway(nm, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, middle(a, b), w, h, head) for nm in (a, b)]
                for d in list(left):
                    t = ((d[0] - p[0]) * (q[0] - p[0]) + (d[1] - p[1]) * (q[1] - p[1])) / L / L
                    if not 0 < t < 1 or math.hypot(p[0] + (q[0] - p[0]) * t - d[0], p[1] + (q[1] - p[1]) * t - d[1]) > .3: continue
                    left.remove(d)
                    for nm in (a, b): doorway(nm, d[0], d[1], d[2] if len(d) > 2 else (0,), d[3] if len(d) > 3 else w, d[4] if len(d) > 4 else h, head)
    if left: print("  doors on no shared wall:", left)


def decks(wells={}, t=.3, skip=()):
    """a floor over every storey but the last, a ceiling over that; `wells` {block: [(storey, (w, l, x, z))]}; `skip` (block, storey)"""
    for name, B in BLOCKS.items():
        for k in range(len(B["storeys"])):
            if (name, k) in skip: continue
            y = r3(B["y"] + sum(B["storeys"][:k + 1])); d = {"type": "prism", "plan": {"points": inset(B["pts"], blocks.T - .02)}, "height": t, "at": [[0, r3(y - t), 0, 0]], "walked": True, "railing": k < len(B["storeys"]) - 1, "flatRoof": True}
            for q, (w, l, x, z) in wells.get(name, ()):
                if q == k: d["plan"]["well"] = {"rect": [r3(w), r3(l)], "at": [r3(x), r3(z)]}
            add(f"{name} {'ceiling' if k == len(B['storeys']) - 1 else f'floor {k + 1}'}", d)


def take(S, role):
    """all the blocks' parts into the stage `S`, the role of each by its name; what was `late` stays last"""
    for k, v in BAL.parts("balustrade").items() if BAL.rails else (): add(k, v)
    for n in build + late:
        d = dict(parts[n]); about = d.pop("_about", None); at = d.pop("at", [[0, 0, 0, 0]])
        if d["type"] in ("interior", "marker", "item"): S.part(n, {**d, "at": at}, about)
        else: S.role.setdefault(role(n), []).append(n); S.parts.append((n, {**d, "at": at}, about))
    S.after(*late)


def inside(x, z):
    """the block over a point"""
    for n, B in BLOCKS.items():
        P = B["pts"]
        if sum((a[1] > z) != (b[1] > z) and x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(P, P[1:] + P[:1])) % 2: return n


def bays(skip=lambda x, z: False):
    """the free bays of every face, as the windows stand in them: (block, face, a, b, outward); `skip(x, z)` of a point before the wall: no bay there (a court's)"""
    for n, B in BLOCKS.items():
        for i in range(len(B["pts"])):
            p, q, L, e = edge(B, i); w = (-e[1], e[0]); k = max(1, round(L / B["bay"])); at = lambda t: (p[0] + e[0] * L * t, p[1] + e[1] * L * t)
            for j in range(k):
                x, z = at((j + .5) / k); x += w[0] * 1.5; z += w[1] * 1.5
                if not inside(x, z) and not skip(x, z): yield n, i, at(j / k), at((j + 1) / k), w
