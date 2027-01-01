#!/usr/bin/env python3
"""A PALACE AS ITS BLOCKS (out of belvedere.py, 2026-12-31): each block ONE enclosure on its outline, its storeys' windows laid
out by the bay, its doorways; two blocks face to face share a `party` line -- no windows there, the doorways cut through both
walls, the strip between them the rooms'. write_blocks() adds them all to `parts` (and `build`, `late` last).

    from blocks import *          (belvedere.py the Upper Belvedere, belvedere_lower.py the Lower)
"""
import math
parts, build, late = {}, [], []
r3 = lambda v: round(v, 3)
SEMI, FLAT = {"profile": "semicircular"}, {"profile": "flat"}
T, BAY, FLOOR = 1.0, 4.1, 0.9                 # (a wall; a bay; a ground floor over the block's foot, where a door names no sill)


def add(n, d, last=False):
    assert n not in parts, n
    parts[n] = d
    (late if last else build).append(n)
    return n


def area(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2


def inset(pts, d):
    """the outline moved in by d on every side, mitred (melk.py's, for this winding)"""
    n, out = len(pts), []
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        e0 = (p1[0] - p0[0], p1[1] - p0[1]); e1 = (p2[0] - p1[0], p2[1] - p1[1])
        l0, l1 = math.hypot(*e0), math.hypot(*e1)
        n0, n1 = (e0[1] / l0, -e0[0] / l0), (e1[1] / l1, -e1[0] / l1)
        k = d / (1 + n0[0] * n1[0] + n0[1] * n1[1])
        out.append([r3(p1[0] + (n0[0] + n1[0]) * k), r3(p1[1] + (n0[1] + n1[1]) * k)])
    return out


def rect_pts(x0, x1, z0, z1):   # (faces 0 south (+z), 1 east, 2 north, 3 west)
    return [[x0, z1], [x1, z1], [x1, z0], [x0, z0]]


def octagon(x0, x1, z0, z1, c):
    return [[x0 + c, z1], [x1 - c, z1], [x1, z1 - c], [x1, z0 + c], [x1 - c, z0], [x0 + c, z0], [x0, z0 + c], [x0, z1 - c]]


def mirror(pts):
    """the outline mirrored across x 0, kept turning the same way, starting again at its south-west corner"""
    m = [[-x, z] for x, z in pts][::-1]
    k = min(range(len(m)), key=lambda i: (-m[i][1], m[i][0]))       # (the south-west-most corner)
    return m[k:] + m[:k]


win = lambda sill, w, h, head=FLAT, sur=None: (sill, w, h, head, sur)


def opening(u, w, sill, h, head=FLAT, sur=None, glass=None):
    o = {"at": r3(u), "width": r3(w), "sill": r3(sill), "springing": r3(sill + h - (w / 2 if head is SEMI else 0)), "head": head}
    if sur: o["surround"] = sur
    if glass is not None: o["glass"] = glass
    return o


BLOCKS = {}


def block(name, pts, storeys, wins, orders=None, about=None, plain=(), glass=True, bay=BAY, y=0, floor=FLOOR):
    """a block: ONE enclosure on its outline (faces counted round it from its south-west corner), its storeys; `wins`
    (face's outward normal, storey) -> a window or None; doors and party spans are added before it is written"""
    assert area(pts) < 0, f"{name}: outline turned the wrong way"
    BLOCKS[name] = {"pts": [[r3(x), r3(z)] for x, z in pts], "storeys": storeys, "wins": wins, "orders": orders, "about": about,
                    "doors": {}, "party": {}, "plain": set(plain), "glass": glass, "H": sum(storeys), "bay": bay, "y": y, "floor": floor}
    return BLOCKS[name]


def edge(B, i):
    p, q = B["pts"][i], B["pts"][(i + 1) % len(B["pts"])]
    L = math.dist(p, q)
    return p, q, L, ((q[0] - p[0]) / L, (q[1] - p[1]) / L)


def face_of(name, x, z):
    """the face of the block nearest the point"""
    B = BLOCKS[name]
    def d(i):
        p, q, L, e = edge(B, i)
        t = max(0, min(L, (x - p[0]) * e[0] + (z - p[1]) * e[1]))
        return math.hypot(p[0] + e[0] * t - x, p[1] + e[1] * t - z)
    return min(range(len(B["pts"])), key=d)


def u_on(B, i, x, z):
    p, q, L, e = edge(B, i)
    return (x - (p[0] + q[0]) / 2) * e[0] + (z - (p[1] + q[1]) / 2) * e[1]


def doorway(name, x, z, storeys=(0,), w=1.8, h=3.4, head=SEMI, sill=None, glass=False, sur=None):
    B = BLOCKS[name]
    i = face_of(name, x, z)
    for k in storeys:
        s = (B["floor"] if k == 0 else 0.0) if sill is None else sill
        hh = min(h, B["storeys"][k] - s - 0.6) if k < len(B["storeys"]) - 1 else h
        B["doors"].setdefault(i, []).append((u_on(B, i, x, z), k, w, hh, head, s, glass) + ((sur,) if sur else ()))


PARTY = []


def party(a, b, p0, p1, doors=(), storeys=(0, 1, 2), w=2.0, h=4.0, head=SEMI):
    """two blocks face to face along p0-p1 (each its own wall): no windows there on the storeys they share, the courses
    stopped as high as the lower one; a doorway through both walls at each of `doors` on each of `storeys`"""
    ha = min(BLOCKS[a]["H"], BLOCKS[b]["H"])
    for nm in (a, b):
        B = BLOCKS[nm]
        i = face_of(nm, (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        u0, u1 = sorted((u_on(B, i, *p0), u_on(B, i, *p1)))
        ks = {k for k in range(len(B["storeys"])) if sum(B["storeys"][:k]) < ha - 0.5}
        B["party"].setdefault(i, []).append((u0, u1, ks, ha))
        for d in doors:
            doorway(nm, d[0], d[1], [k for k in storeys if k < len(B["storeys"])], w, h, head)
    PARTY.append((a, b, p0, p1, ha))


def face_tiers(B, i):
    p, q, L, e = edge(B, i)
    nrm = (-e[1], e[0])                                          # (outward)
    storeys, bay = B.get("ftiers", {}).get(i, B["storeys"]), B["bay"]
    nb = max(1, round(L / bay))
    us = [-L / 2 + L / nb * (j + 0.5) for j in range(nb)]
    doors = B["doors"].get(i, [])
    skips = B["party"].get(i, [])
    tiers = []
    for k, sh in enumerate(storeys):
        ops = [opening(u, w, s, h, hd, (d[7:] or [None])[0], glass=gl) for d in doors for (u, dk, w, h, hd, s, gl) in [d[:7]] if dk == k] + B.get("extra", {}).get((i, k), [])
        wk = None if i in B["plain"] or (i, k) in B.get("blind", ()) else B["wins"](nrm, k)
        if wk:
            for u in us:
                if any(a - 1.4 < u < b + 1.4 for a, b, ks, _ in skips if k in ks): continue
                if any(abs(d[0] - u) < (d[2] + 1.7) / 2 + 0.4 for d in doors if d[1] == k): continue
                if u < -L / 2 + 1.1 or u > L / 2 - 1.1: continue
                if wk[0] == "oculus":
                    d = wk[1]; s0 = sh / 2 - 0.1
                    ops.append({"at": r3(u), "width": d, "sill": r3(s0), "springing": r3(s0), "head": SEMI, "foot": SEMI, "surround": {"head": False}})
                else:
                    sill, w, h, head, sur = wk
                    ops.append(opening(u, w, sill, h, head, sur))
        tiers.append({"h": sh, "openings": ops} if k < len(storeys) - 1 else {"openings": ops})
    return tiers


def write_blocks(PREFIX=""):
    for name, B in BLOCKS.items():
        pts, faces, clear = B["pts"], {}, {}
        for i in range(len(pts)):
            p, q, L, e = edge(B, i)
            faces[str(i)] = face_tiers(B, i)
            sk = B["party"].get(i, [])
            if sk: clear[str(i)] = [[r3(L / 2 + a), r3(L / 2 + b), -1, r3(ha + 0.05)] for a, b, ks, ha in sk]
        d = {"type": "enclosure", "plan": {"points": pts}, "thickness": T, "height": r3(B["H"]), "glass": B["glass"], "interior": True,
             "faces": faces, "courses": {"clear": clear} if clear else True, "at": [[0, B["y"], 0, 0]]}
        if B["orders"]: d["orders"] = B["orders"]
        if B["about"]: d["_about"] = B["about"]
        add(name, d)
    for k, (a, b, p0, p1, ha) in enumerate(PARTY):   # (the strip from one wall's middle to the other's is the rooms')
        L = math.dist(p0, p1); ex, ez = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
        nx, nz = -ez, ex
        pts = [[r3(p0[0] + nx * T), r3(p0[1] + nz * T)], [r3(p1[0] + nx * T), r3(p1[1] + nz * T)],
               [r3(p1[0] - nx * T), r3(p1[1] - nz * T)], [r3(p0[0] - nx * T), r3(p0[1] - nz * T)]]
        if area(pts) > 0: pts = pts[::-1]
        add(f"{PREFIX}party interior {k + 1}", {"type": "interior", "plan": {"points": pts}, "height": r3(ha), "at": [[0, BLOCKS[a]["y"], 0, 0]],
                                        **({"_about": "where two blocks stand face to face: the strip between their walls is the rooms' (the doorways' reveals inside)"} if k == 0 else {})})
