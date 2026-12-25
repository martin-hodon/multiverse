"""THE TANG BRICK PAGODA (2026-12-23, wild_goose_pagoda.py): the square storeyed pagoda of the Tang (louge-shi, "pavilion
style"), a timber tower imitated in brick -- every storey a square of thick brick walls round a hollow chamber, its faces
divided by flat brick PILASTERS (the timber columns) under a brick ARCHITRAVE and the bracket blocks on it, an arched
opening in the middle bay of every face, and over every storey the EAVES not of timber but of brick, CORBELLED out course
by course (the dieshe, with a course of bricks set diagonally -- the "water-chestnut teeth", lingjiao yazi) and then
stepped back in (the fan dieshe) to the foot of the smaller storey above. Inside, the timber floors and a timber stair
climbing round the chamber's walls from storey to storey. The Giant and the Small Wild Goose Pagodas (Xi'an), the
Xuanzang pagoda at Xingjiao Si, the Fawang Si pagoda are of this kind.

The pieces are written as the engine's own parts for a generator's `add(name, part)`:
    corbel_section(steps)               the corbelled eave as a course's section (metres): `courses` on a storey's enclosure
    stepback_section(reach, step, h)    the stepped-back courses at a storey's foot (its "plinth" course)
    bay_lines(w, bays, mid)             where the pilasters stand along a face (the middle bay wider: the doorway's)
    face_points(w, us, out)             points along all four faces of a square (placements, turned to face out)
    square_spiral(c, w, start, y0, y1)  a timber stair round the inside of a square chamber: flights, corner landings,
                                        the floor's well over its head (rectangles), where it arrives
    storeys(add, prefix, S, ...)        the whole stack of storeys: enclosures, pilasters, architraves, blocks, teeth
"""
import math
from stairs import flight_foot

r4 = lambda v: round(v, 4)
Q = math.pi / 2


def corbel_section(steps):
    """the corbelled eave's section: `steps` [(out, h), ...] from the foot up -- each course standing `out` metres from
    the wall's face (cumulative, not added) and `h` high; returns (pts, height) for a course { y, h, out, pts }"""
    pts, u = [[0, 0]], 0.0
    for o, h in steps:
        pts += [[r4(o), r4(u)], [r4(o), r4(u + h)]]
        u += h
    pts.append([0, r4(u)])
    # (the same out twice in a row: one point, so no face of zero width)
    clean = [pts[0]]
    for p in pts[1:]:
        if p != clean[-1]: clean.append(p)
    # (collinear points on a vertical run are merged: [o, a] [o, b] [o, c] -> [o, a] [o, c])
    out = []
    for p in clean:
        if len(out) >= 2 and out[-1][0] == p[0] == out[-2][0]: out[-1] = p
        else: out.append(p)
    return out, r4(u)


def section_bands(pts, y):
    """a stepped section (corbel_section's, stepback_section's: vertical and level runs only) as a list of plain `band`
    courses, one a step, from `y` -- the form an enclosure's `courses` list takes (a course's own `pts` is not read
    from a definition)"""
    out = []
    for (o0, u0), (o1, u1) in zip(pts, pts[1:]):
        if abs(o0 - o1) < 1e-9 and o0 > 1e-9 and u1 > u0 + 1e-9:
            out.append({"y": r4(y + u0), "h": r4(u1 - u0), "out": r4(o0), "profile": "band"})
    return out


def stepback_section(reach, step=.25, h=.13, last=.2):
    """the courses stepped back in at a storey's FOOT, from `reach` out (over the eave of the storey below) in steps of
    `step` to `last`, each `h` high: (pts, height) for a course at y 0 -- the pilasters stand on its top step"""
    os_ = []
    o = reach
    while o > last + 1e-6:
        os_.append(o); o -= step
    os_.append(last)
    pts, u = [[0, 0]], 0.0
    for o in os_:
        pts += [[r4(o), r4(u)], [r4(o), r4(u + h)]]
        u += h
    pts.append([0, r4(u)])
    out = []
    for p in pts:
        if out and p == out[-1]: continue
        if len(out) >= 2 and out[-1][0] == p[0] == out[-2][0]: out[-1] = p
        else: out.append(p)
    return out, r4(u)


def bay_lines(w, bays, mid=1.6, pw=.5):
    """the pilasters' centres along a face `w` wide divided into `bays` bays, the middle one `mid` times the others (the
    doorway's): -w/2 + pw/2 ... w/2 - pw/2 (the corner ones held in by half their width)"""
    if bays % 2 == 0: raise ValueError("bay_lines: an odd number of bays (a middle one)")
    b = w / (bays - 1 + mid)
    xs, x = [], -w / 2
    for k in range(bays + 1):
        xs.append(x)
        if k < bays: x += b * (mid if k == bays // 2 else 1)
    xs[0] += pw / 2; xs[-1] -= pw / 2
    return [r4(v) for v in xs], r4(b)


def face_points(w, us, out, y, cx=0.0, cz=0.0):
    """placements [x, y, z, yaw] at each u of `us` along every face of a square `w` wide (centred cx, cz), `out` metres
    out from the face, each turned so its local +z faces out (south face first, then east, north, west)"""
    pl = []
    for f in range(4):
        yaw = f * Q; c, s = math.cos(yaw), math.sin(yaw)
        for u in us:
            lx, lz = u, w / 2 + out
            pl.append([r4(cx + lx * c + lz * s), r4(y), r4(cz - lx * s + lz * c), r4(yaw)])
    return pl


# the four lanes round a square chamber, walked with the walls on the left hand: up the west wall (north), along the
# north (east), down the east (south), along the south (west) -- each a direction and the lane's start
def _lane(c, w, i):
    a = c - w / 2
    return [((-a, c - w), (0, -1)), ((-c + w, -a), (1, 0)), ((a, -c + w), (0, 1)), ((c - w, a), (-1, 0))][i]


def lane_rect(c, w, i, u0, u1):
    """the rectangle (x0, z0, x1, z1) of lane i from u0 to u1 along it (u past its length runs into the corner square)"""
    (sx, sz), (dx, dz) = _lane(c, w, i)
    ax, az = sx + dx * u0, sz + dz * u0
    bx, bz = sx + dx * u1, sz + dz * u1
    nx, nz = -dz * w / 2, dx * w / 2
    xs = [ax + nx, ax - nx, bx + nx, bx - nx]; zs = [az + nz, az - nz, bz + nz, bz - nz]
    return (r4(min(xs)), r4(min(zs)), r4(max(xs)), r4(max(zs)))


def square_spiral(c, w, start, y0, y1, rise=.19, run=.28, head=2.3, landing_t=.22, ox=0.0, oz=0.0):
    """A TIMBER STAIR ROUND A SQUARE CHAMBER (the Tang pagoda's: straight flights up its walls, a landing in each corner)
    from floor y0 to floor y1. The chamber is 2c square (centred ox, oz), the stair `w` wide in a lane along its walls;
    `start` (lane, u) where its foot is (lane 0 the west wall climbing north, 1 the north wall east, 2 the east south, 3
    the south west; u metres along the lane from its start corner). Returns
      flights  [(placement, steps, run, rise)] -- `flight` parts climbing local +x (stairs.flight_foot);
      landings [(x0, z0, x1, z1, y)] -- the level runs to and through the corners, slabs `landing_t` thick under y;
      well     [(x0, z0, x1, z1)] -- the floor above left open over the flights where a walker's head (`head`) would
               meet it;
      arrive   (lane, u) -- where it arrives on the floor above (the next storey's stair starts on from here);
      rails    [(x0, z0, x1, z1)] -- the well's open sides on the floor above (its inner side and its back end), for a
               balustrade."""
    L = 2 * c - 2 * w
    n = max(2, math.ceil((y1 - y0) / rise - 1e-6)); r = (y1 - y0) / n
    i, u, y = start[0] % 4, start[1], y0
    flights, landings, pieces = [], [], []
    while True:
        m = min(n, int((L - u + 1e-6) // run))
        if m > 0:
            (sx, sz), d = _lane(c, w, i)
            foot = (ox + sx + d[0] * u, oz + sz + d[1] * u)
            fx, fz, yaw = flight_foot(foot, d, w)
            flights.append(([r4(fx), r4(y), r4(fz), r4(yaw)], m, run, r4(r)))
            pieces.append(("f", i, u, u + m * run, y, y + m * r))
            u += m * run; y += m * r; n -= m
        if n == 0: break
        # (level to the corner and across it: the next lane starts at the corner square's far edge)
        x0, z0, x1, z1 = lane_rect(c, w, i, u, L + w)
        landings.append((r4(ox + x0), r4(oz + z0), r4(ox + x1), r4(oz + z1), r4(y)))
        pieces.append(("l", i, u, L + w, y, y))
        i, u = (i + 1) % 4, 0.0
    well, rails = [], []
    cut = y1 - head
    for kind, li, u0, u1, ya, yb in pieces:
        if yb <= cut + 1e-6: continue
        ua = u0 if ya >= cut else u0 + (cut - ya) / (yb - ya) * (u1 - u0)
        ua = max(u0, ua - .3)
        x0, z0, x1, z1 = lane_rect(c, w, li, ua, u1)
        well.append((r4(ox + x0), r4(oz + z0), r4(ox + x1), r4(oz + z1)))
        # (the inner side, toward the chamber's middle, a rail; the back end where the well starts, another)
        (sx, sz), d = _lane(c, w, li)
        nin = (-d[1], d[0])                          # (the lane's left: toward the middle -- walls on the right... checked below)
        mx, mz = sx + d[0] * (ua + u1) / 2, sz + d[1] * (ua + u1) / 2
        if mx * nin[0] + mz * nin[1] > 0: nin = (-nin[0], -nin[1])
        ex, ez = sx + nin[0] * w / 2, sz + nin[1] * w / 2
        ub = min(u1, L)                              # (not on across a corner: the next lane goes on from there)
        a = (ex + d[0] * ua, ez + d[1] * ua); b = (ex + d[0] * ub, ez + d[1] * ub)
        rails.append((r4(ox + a[0]), r4(oz + a[1]), r4(ox + b[0]), r4(oz + b[1])))
    # (the back end of the well: across the lane where the first piece in it starts)
    first = next(((li, ua) for (kind, li, u0, u1, ya, yb) in pieces if yb > cut + 1e-6
                  for ua in [max(u0, (u0 if ya >= cut else u0 + (cut - ya) / (yb - ya) * (u1 - u0)) - .3)]), None)
    if first:
        li, ua = first
        (sx, sz), d = _lane(c, w, li)
        nx, nz = -d[1] * w / 2, d[0] * w / 2
        px, pz = sx + d[0] * ua, sz + d[1] * ua
        rails.append((r4(ox + px + nx), r4(oz + pz + nz), r4(ox + px - nx), r4(oz + pz - nz)))
    return {"flights": flights, "landings": landings, "well": well, "arrive": (i, r4(u)), "rails": rails, "steps": n}


def rail_parts(add, name, segs, y, h=1.0, t=.08, about=None):
    """a plain timber balustrade along each (x0, z0, x1, z1) at floor y: a board `h` high (a stairwell's edge)"""
    groups = {}
    for x0, z0, x1, z1 in segs:
        L = math.hypot(x1 - x0, z1 - z0)
        if L < .05: continue
        groups.setdefault(r4(L), []).append([r4((x0 + x1) / 2), r4(y), r4((z0 + z1) / 2), r4(math.atan2(-(z1 - z0), x1 - x0))])
    out = []
    for k, (L, places) in enumerate(sorted(groups.items())):
        nm = name if k == 0 else f"{name} {k + 1}"
        d = {"type": "box", "width": L, "length": t, "height": h, "at": places}
        if about and k == 0: d["_about"] = about
        add(nm, d); out.append(nm)
    return out


def tang_storeys(add, prefix, S, y0, C, eave, teeth=None, step=.25, step_h=.13, pw=.5, proj=.12, arch=(.25, .12), block=(.6, .22, .2),
                 floor_t=.25, about=None):
    """THE STOREYS OF A TANG BRICK PAGODA, stacked from `y0`: `S` [{ w, h, bays, openings, faces }] from the ground up --
    w the storey's width (a square), h its wall from its foot to the eave's foot, bays its bays a face (odd: the middle
    one wider, the doorway's), openings / faces as an enclosure's; every storey a hollow square round a chamber `C` wide
    (walls (w - C) / 2 thick). Each storey is ONE `enclosure` "<prefix> storey N" whose `courses` are its brick trim:
      - the stepped-back courses at its foot (not the first storey's), from over the eave below in to its face;
      - the ARCHITRAVE, a band `arch` (h, out) round it at the pilasters' heads;
      - the corbelled EAVE over it, `eave` [(out, h), ...] (corbel_section);
    and the parts round it: the PILASTERS on every face ("<prefix> pilasters N"), the bracket BLOCKS on the architrave
    over them ("<prefix> blocks N"), the course of diagonal bricks in the eave ("<prefix> teeth": `teeth` (step index,
    spacing, size) -- in the step `teeth[0]` of the eave, set on the course under it). Returns { floors: [each storey's
    foot], top, names: {...} }."""
    sec, eh = corbel_section(eave)
    names = {"storeys": [], "pilasters": [], "blocks": [], "teeth": []}
    floors, y = [], y0
    teeth_pl = []
    for k, s in enumerate(S):
        w, h = s["w"], s["h"]
        t = (w - C) / 2
        courses = []
        sb_h = 0.0
        if k > 0:
            reach = (S[k - 1]["w"] - w) / 2 + eave[-1][0] - .3
            spts, sb_h = stepback_section(reach, step, step_h, last=proj + .08)
            rings = [b for b in section_bands(spts, 0.0)]
        ah, ao = arch
        ya = h - block[2] - ah - .05
        courses.append({"y": r4(ya), "h": ah, "out": ao, "profile": "band"})
        courses += section_bands(sec, h)
        nm = f"{prefix} storey {k + 1}"
        d = {"type": "enclosure", "plan": {"rect": [r4(w), r4(w)]}, "thickness": r4(t), "height": r4(h + eh), "glass": False, "interior": True,
             "courses": courses, "at": [[0, r4(y), 0, 0]]}
        if "faces" in s: d["faces"] = {str(f): v for f, v in s["faces"].items()}
        d["openings"] = s.get("openings", [])
        if about and k == 0: d["_about"] = about
        add(nm, d); names["storeys"].append(nm)
        # (the steps back in at its foot: each a ring of brick round the storey's foot, set into its wall -- a wall's head,
        #  not a ledge to stand on -- gapped where an opening comes down through it)
        if k > 0:
            gaps = [{"at": o["at"], "width": o["width"], "sill": 0, "head": {"profile": "flat"}}
                    for o in s.get("openings", []) if o.get("sill", 0) < sb_h]
            for j, b in enumerate(rings):
                rn = f"{prefix} storey {k + 1} step {j + 1}"
                o = b["out"]
                rd = {"type": "enclosure", "plan": {"rect": [r4(w + 2 * o), r4(w + 2 * o)]}, "thickness": r4(o + .3), "height": b["h"], "glass": False,
                      "openings": [{**g, "springing": b["h"]} for g in gaps], "at": [[0, r4(y + b["y"]), 0, 0]]}
                if k == 1 and j == 0: rd["_about"] = "the courses stepped back in over every eave to the foot of the storey above (the fan dieshe)"
                add(rn, rd); names.setdefault("steps", []).append(rn)
        xs, b = bay_lines(w, s["bays"], s.get("mid", 1.6), pw)
        ph = ya - sb_h
        pn = f"{prefix} pilasters {k + 1}"
        pd = {"type": "box", "width": pw, "length": proj + .02, "height": r4(ph), "at": face_points(w, xs, proj / 2 - .01, y + sb_h)}
        if k == 0: pd["_about"] = "the flat brick PILASTERS, the timber columns imitated in brick: nine bays a face on the two lowest storeys, seven on the next two, five above"
        add(pn, pd); names["pilasters"].append(pn)
        bn = f"{prefix} blocks {k + 1}"
        bd = {"type": "box", "width": block[0], "length": r4(block[1]), "height": block[2], "at": face_points(w, xs, block[1] / 2 - .01, y + ya + ah)}
        if k == 0: bd["_about"] = "the bracket blocks (ludou) on the architrave over every pilaster, in brick"
        add(bn, bd); names["blocks"].append(bn)
        if teeth:
            ti, sp, sz = teeth
            yt = y + h + sum(e[1] for e in eave[:ti])
            o_ = eave[ti - 1][0] if ti > 0 else 0.0
            n = int((w - 1.0) // sp)
            us = [-(n - 1) * sp / 2 + j * sp for j in range(n)]
            for p in face_points(w, us, o_, yt):
                p[3] = r4(p[3] + Q / 2)
                teeth_pl.append((r4(eave[ti][1]), p))
        floors.append(r4(y))
        y += h + eh
    if teeth_pl:
        sz = teeth[2]
        groups = {}
        for th, p in teeth_pl: groups.setdefault(th, []).append(p)
        for j, (th, pl) in enumerate(sorted(groups.items())):
            tn = f"{prefix} teeth" + (f" {j + 1}" if j else "")
            add(tn, {"type": "box", "width": sz, "length": sz, "height": th, "at": pl,
                     **({"_about": "the course of bricks set diagonally in every eave, their corners out: the water-chestnut teeth (lingjiao yazi)"} if j == 0 else {})})
            names["teeth"].append(tn)
    return {"floors": floors, "top": r4(y), "names": names, "eave_h": eh}


# ---- THE TEMPLE ROUND IT: lesser halls and walls (the Da Ci'en Si's, Xi'an) -------------------------------------------
def simple_hall(add, name, cx, cz, L, D, y, front, H=4.6, plat=.45, out=.9, pitch=30, over=1.3, door=(2.0, 2.9), windows=True, about=None):
    """A LESSER HALL of a Chinese temple (a monks' range, a guest hall, a library): a low stone platform, walls on the
    rectangle L (along its front) by D, a door in the middle of the front and windows either side, and a hip-and-gable
    roof (xieshan) of grey tile turned up at its corners -- no columns or brackets drawn (the axis halls are the
    `chinese-hall` component). `front` the way its front faces: "s" (+z), "n", "e" (+x), "w". Returns its parts' names."""
    yaw = {"s": 0.0, "e": Q, "n": math.pi, "w": -Q}[front]
    c, s = math.cos(yaw), math.sin(yaw)
    loc = lambda lx, lz: (cx + lx * c + lz * s, cz - lx * s + lz * c)
    names = []
    pn = f"{name} platform"
    add(pn, {"type": "box", "width": r4(L + 2 * out), "length": r4(D + 2 * out), "height": plat, "walked": True, "at": [[r4(cx), r4(y), r4(cz), r4(yaw)]],
             **({"_about": about} if about else {})}); names.append(pn)
    fx, fz = loc(0, D / 2 + out)                    # (the top edge's middle: the platform's front edge)
    from stairs import top_flight
    st, _ = top_flight(fx, fz, {"s": "-z", "n": "+z", "e": "-x", "w": "+x"}[front], y, y + plat, 2.4, run=.3, rise=.16)
    fn = f"{name} steps"
    add(fn, st); names.append(fn)
    win = [{"at": r4(k * L / 4), "width": 1.4, "sill": 1.0, "springing": 2.4, "head": {"profile": "flat"}, "glass": True} for k in (-1, 1)] if windows else []
    wn = f"{name} walls"
    add(wn, {"type": "enclosure", "plan": {"rect": [r4(L), r4(D)]}, "thickness": .45, "height": H, "glass": True, "interior": True,
             "faces": {"0": [{"at": 0, "width": door[0], "sill": 0, "springing": door[1], "head": {"profile": "flat"}, "glass": False}] + win},
             "openings": [], "at": [[r4(cx), r4(y + plat), r4(cz), r4(yaw)]]}); names.append(wn)
    rn = f"{name} roof"
    add(rn, {"type": "roof", "form": "gablet", "width": r4(D), "length": r4(L), "hipH": .5, "pitch": pitch, "overhang": over, "lo": .35, "hi": 1.2,
             "upturn": .55, "flare": .45, "at": [[r4(cx), r4(y + plat + H), r4(cz), r4(yaw + Q)]]}); names.append(rn)
    return names


def temple_wall(add, name, a, b, y, H=3.4, T=.8, pitch=32, about=None):
    """a temple's enclosing wall on the line a -> b (x, z), centred on it: plastered, under a coping of grey tile (a
    gable roof with its ridge): returns its parts' names"""
    L = math.dist(a, b); yaw = math.atan2(-(b[1] - a[1]), b[0] - a[0])
    mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    add(name, {"type": "box", "width": r4(L), "length": T, "height": H, "at": [[r4(mx), r4(y), r4(mz), r4(yaw)]], **({"_about": about} if about else {})})
    add(f"{name} coping", {"type": "roof", "form": "gable", "width": r4(T + .7), "length": r4(L + .2), "pitch": pitch, "overhang": 0,
                           "at": [[r4(mx), r4(y + H), r4(mz), r4(yaw + Q)]]})
    return [name, f"{name} coping"]
