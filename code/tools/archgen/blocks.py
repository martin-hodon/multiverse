#!/usr/bin/env python3
"""A PALACE AS ITS BLOCKS (out of belvedere.py, 2026-12-31): each block ONE enclosure on its outline, its storeys' windows laid
out by the bay, its doorways; two blocks face to face share a `party` line -- no windows there, the doorways cut through both
walls, the strip between them the rooms'. write_blocks() adds them all to `parts` (and `build`, `late` last). Beside them their
inner walls (`iwall`), mansards, and the rooflines' balustrades (`BAL`), piers, urns and statues' places.

    from blocks import *          (belvedere.py the Upper Belvedere, belvedere_lower.py the Lower, schoenbrunn.py)
"""
import math
from neoclassical import Balusters
from statuary import FACE_PX, FACE_NX, FACE_PZ, FACE_NZ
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


Q = math.pi / 2


def iwall(name, a, b, doors, levels, y0=0.0, t=0.35, dw=1.6, dh=3.6, about=None):
    """an inner wall from a to b (x, z), centred on that line, through the storeys `levels` [(foot, height), ...] with a
    doorway at each distance from a in doors[k]"""
    L = math.dist(a, b); dx, dz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    tiers = []
    for k, (f, sh) in enumerate(levels):
        dd = doors[k] if k < len(doors) else []
        ops = [opening(d - L / 2, dw, f, min(dh, sh - 0.8), FLAT, glass=False) for d in dd]
        tiers.append({"h": r3(sh + (f if k == 0 else 0)), "openings": ops} if k < len(levels) - 1 else {"openings": ops})
    H = sum(sh for _, sh in levels) + levels[0][0]
    mx, mz = (a[0] + b[0]) / 2 - t / 2 * dz, (a[1] + b[1]) / 2 + t / 2 * dx
    d = {"type": "wall", "width": r3(L), "height": r3(H - y0), "thickness": t, "tiers": tiers, "glass": False,
         "at": [[r3(mx), y0, r3(mz), r3(math.atan2(-dz, dx))]]}
    if about: d["_about"] = about
    return add(name, d)


def mansard(name, x0, x1, z0, z1, y, along="x", pitch=22, lower=72, brk=3.0, chamfer=0.0, about=None):
    """a mansard over x0..x1 by z0..z1 from the wall top y: the steep swept lower slope all round (its dormers), the low
    hip over it with its ridge `along` x or z -- each block its own roof"""
    w, l = (z1 - z0, x1 - x0) if along == "x" else (x1 - x0, z1 - z0)
    d = {"type": "roof", "form": "mansard", "width": r3(w), "length": r3(l), "pitch": pitch, "lowerPitch": lower, "breakH": brk, "overhang": 0,
         "at": [[r3((x0 + x1) / 2), r3(y), r3((z0 + z1) / 2), Q if along == "x" else 0]]}
    if chamfer: d["chamfer"] = chamfer
    if about: d["_about"] = about
    return add(name, d)


BAL = Balusters(h=1.1, every=0.38, post=0.14, rail=(0.4, 0.16), plinth=(0.42, 0.2))
PIERS, URNS, RSTAT = [], [], []


def roofline(name, faces=None, y=None, statues_on=()):
    """a balustrade along the block's top on the faces given (outward faces only), piers at its corners and over its
    pilasters, urns on them -- and statues on the faces in `statues_on`"""
    B = BLOCKS[name]; y = B["H"] if y is None else y
    ip = inset(B["pts"], 0.4)
    n = len(ip)
    for i in faces if faces is not None else range(n):
        a, b = ip[i], ip[(i + 1) % n]
        p, q, L, e = edge(B, i)
        nb = max(1, round(L / B["bay"]))
        ts = [k / nb for k in range(nb + 1)]
        pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in ts]
        for c, d in zip(pts, pts[1:]):
            l = math.dist(c, d); ux, uz = (d[0] - c[0]) / l, (d[1] - c[1]) / l
            BAL.run((c[0] + ux * 0.35, c[1] + uz * 0.35), (d[0] - ux * 0.35, d[1] - uz * 0.35), y)
        nrm = (-e[1], e[0])
        face = FACE_PZ if nrm[1] > 0.5 else FACE_NZ if nrm[1] < -0.5 else FACE_PX if nrm[0] > 0 else FACE_NX
        for k, c in enumerate(pts):
            PIERS.append((c[0], y, c[1]))
            if i in statues_on and 0 < k < len(pts) - 1:
                RSTAT.append(((c[0], y + 1.25, c[1]), face))
            else:
                URNS.append((c[0], y + 1.25, c[1]))


def faces_out(name, skip_pts):
    """the faces of a block not against another (their midpoints far from every point in skip_pts)"""
    B = BLOCKS[name]; out = []
    for i in range(len(B["pts"])):
        p, q, L, e = edge(B, i)
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        if all(math.dist(m, s) > 0.6 for s in skip_pts): out.append(i)
    return out


URN = {"type": "loft", "axis": "y", "sides": 12, "smooth": 2,
       "sections": [{"s": 0, "a": 0.2, "b": 0.2}, {"s": 0.1, "a": 0.1, "b": 0.1}, {"s": 0.24, "a": 0.24, "b": 0.24}, {"s": 0.48, "a": 0.25, "b": 0.25},
                    {"s": 0.64, "a": 0.13, "b": 0.13}, {"s": 0.72, "a": 0.18, "b": 0.18}, {"s": 0.82, "a": 0.06, "b": 0.06}, {"s": 0.98, "a": 0.0, "b": 0.0}]}
