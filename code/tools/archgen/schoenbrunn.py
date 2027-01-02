#!/usr/bin/env python3
"""SCHOENBRUNN PALACE, VIENNA (2027-01-01): the Habsburgs' summer palace -- Johann Bernhard Fischer von Erlach's from 1696,
made what it is by Nicolaus Pacassi for Maria Theresia (1743-49), its plain yellow front by Johann Aman (1817-19) -- with
its EHRENHOF, and the GLORIETTE of its hill as a piece of its own (Johann Ferdinand Hetzendorf von Hohenberg, 1775).

    python3 code/tools/archgen/schoenbrunn.py [palace] [gloriette]   (architecture/, finishes/, doors/<key>.json)

THE PLAN is OpenStreetMap's ((c) OpenStreetMap contributors, ODbL 1.0), turned so that the axis is z, the court (north) +z,
the garden -z, made even on both sides: the palace 179 m by 58, the court ranges, the links to them, the gate, the two
fountains; the Gloriette 130.7 m long. Blocks as belvedere.py's (blocks.py): the middle with the two galleries, a range and
a wing of four blocks round a small court on either side. SOURCED (schoenbrunn.at's guide): the Great Gallery 43 m by
nearly 10. ESTIMATED: every height, the window axes, the rooms but the two galleries; the court's double stair is straight
in two flights where the real one curves. NOT BUILT: the theatre and the kitchens in the court's outer ranges; the garden,
Neptune's fountain and the Gloriette, 750 m away on its hill: too far for one place, so the Gloriette stands by itself.
"""
import sys
from blocks import *
from kit import write_json, index_add
from stairs import dogleg, flight_foot, top_flight
from statuary import statue, capped
from nabataean import eagle

r4 = lambda v: round(v, 4)
OCHRE = ["#e9c872", "#dcb962", "#f1d68a", "#c9a552"]
box = lambda x0, x1, z0, z1, y, h, **kw: {"type": "box", "width": r3(x1 - x0), "length": r3(z1 - z0), "height": r3(h), "at": [[r3((x0 + x1) / 2), r3(y), r3((z0 + z1) / 2), 0]], **kw}
deck = lambda pts, top, h, **kw: {"type": "prism", "plan": {"points": [[r3(x), r3(z)] for x, z in pts]}, "height": r3(h), "at": [[0, r3(top - h), 0, 0]], **kw}
flow = lambda at, **data: {"type": "marker", "role": "flow", "at": at, "data": data}
SIDES = ((1, "east"), (-1, "west"))


def write(key, name, about, rules, doors):
    """the building, its finish, its doors, and their places in the index"""
    about += " Plan (c) OpenStreetMap contributors, ODbL 1.0."
    for k, v in BAL.parts("balustrade").items(): add(k, v)
    write_json(f"assets/architecture/{key}.json", {"name": name, "_about": about, "era": "baroque", "region": "Vienna, Austria", "params": {"detail": 4},
                                                   "railing": {"type": "balusters"}, "site": {"glazed": True}, "build": build + late, "parts": parts})
    write_json(f"assets/finishes/{key}.json", {"name": name, "building": f"architecture/{key}", "_about": f"{name}: see code/tools/archgen/schoenbrunn.py",
                                               "stone": {"color": "#efe7d2", "accent": "#ddd2b6", "pat": "ashlar"}, "rules": rules})
    index_add(("Architecture", f"architecture/{key}"), ("Finishes", f"finishes/{key}"))
    if doors:
        write_json(f"assets/doors/{key}.json", {"name": f"{name}: doors", "building": key, "doors": doors})
        index_add(("Doors", f"doors/{key}"))
    print(key, len(parts), "parts")


# ================================================================ THE PALACE
FG, BEL, UP, TOP, ATTIC = .36, 6.6, 14.6, 19.4, 23.8       # the floors; the walls' head; the middle's
S3, S4, SR, SG = [BEL - FG, 8.0, 4.8], [BEL - FG, 8.0, 4.8, 4.4], [4.04, 3.6], [5.64]   # (the walls stand on the platform: a doorway from their foot is hung with its door)
GROUND = win(1.34, 1.45, 2.7, FLAT, {"head": False, "keystone": True})
STATE = win(.95, 1.6, 4.3, FLAT, {"head": "pediment", "pediment": "segmental", "sill": True})
SIDE = win(.95, 1.5, 4.0, FLAT, {"head": "cornice", "sill": True})
SMALL = win(1.1, 1.4, 1.8, FLAT, {"head": False, "sill": True})
LOW, LOFT = win(.9, 1.3, 2.2, FLAT, {"head": False, "sill": True}), win(.7, 1.3, 1.7, FLAT, {"head": False, "sill": True})
GX, RX, WX, CX0, CX1, OX = 22.5, 35.0, 50.0, 64.0, 76.0, 89.7        # the middle's half width; the ranges' step; the wing, its court
GZ, RZ, PZ, CZ, SZ, NZ, WZ = -3.2, -2.6, -5.8, 15.5, 29.0, 12.0, 51.0   # garden fronts of middle, range, wing; the court fronts; the wing court's start; its front
LX, LX1, RX0, RX1, RZ1, GATE = 82.5, 89.7, 81.0, 97.3, 213.8, 19.5
OUTLINE = [[GX, CZ], [RX, CZ], [RX, SZ], [WX, SZ], [WX, WZ], [OX, WZ], [OX, PZ], [WX, PZ], [WX, RZ], [GX, RZ]]
STAIR, Z_STAIR, W_STAIR, G_STAIR = 42.5, 17.5, 2.4, .4


def blocks():
    giant = [{"tier": 1, "kind": "ionic", "span": 2}]
    block("middle", rect_pts(-GX, GX, GZ, CZ + .8), S4, lambda n, k: [GROUND, STATE, SMALL, LOFT][k], orders=[{"tier": 1, "kind": "corinthian", "span": 2}], y=FG,
          about="THE MIDDLE: the passage from the court to the garden below, above it the Great Gallery to the court and the Small Gallery to the garden, an attic over the cornice", floor=0)
    std = lambda n, k: [GROUND, SIDE, SMALL][k]
    for sx, side in SIDES:
        P = (lambda p: p) if sx > 0 else mirror; X = lambda x: sx * x
        mk = lambda nm, p, about=None, w=std, **kw: block(f"{side} {nm}", P(p), kw.pop("st", S3), w, orders=kw.pop("orders", giant), y=FG, floor=0, about=about if sx > 0 else None, **kw)
        mk("range", [[GX, CZ], [RX, CZ], [RX, SZ], [WX, SZ], [WX, RZ], [GX, RZ]], "the range: the state rooms to the garden, in its step toward the court the stairs")
        mk("garden pavilion", rect_pts(WX, OX, PZ, NZ), "the wing's garden end")
        mk("inner wing", rect_pts(WX, CX0, NZ, WZ), "the wing along the court")
        mk("outer wing", rect_pts(CX1, OX, NZ, WZ)); mk("wing front", rect_pts(CX0, CX1, 39.0, WZ), "the wing's front to the court, the small court behind it")
        low = lambda n, k: [LOW, LOFT][k]
        mk("link", rect_pts(LX, LX1, WZ, 82.0), "the low link between wing and court range", w=lambda n, k: win(0, 2.4, 4.2, SEMI, {"head": False, "keystone": True}) if abs(n[0]) > .5 else None, st=SG, orders=None, bay=4.4)
        mk("court range", rect_pts(RX0, RX1, 82.0, RZ1), "THE EHRENHOF's two long ranges, the cavaliers' and the servants' lodgings", w=low, st=SR, orders=None, bay=3.9)
        mk("gate range", [[GATE, RZ1], [RX0, RZ1], [RX0, 185.0], [66.3, 185.0], [63.2, 189.6], [57.0, 194.0], [GATE, 194.0]], "the one-storey range from the gate to the corner, rounded inside", w=lambda n, k: LOW, st=SG, orders=None, bay=3.9)
        n = lambda nm: f"{side} {nm}"
        party("middle", n("range"), (X(GX), RZ), (X(GX), CZ), doors=[(X(GX), .9)], h=3.4)
        for nm in ("middle", n("range")): doorway(nm, X(GX), 10.0, (0, 1), 2.0, 3.4)
        party(n("range"), n("garden pavilion"), (X(WX), RZ), (X(WX), NZ), doors=[(X(WX), .9)], h=3.4)
        party(n("range"), n("inner wing"), (X(WX), NZ), (X(WX), SZ), doors=[(X(WX), 21.0)], h=3.4)
        party(n("garden pavilion"), n("inner wing"), (X(WX), NZ), (X(CX0), NZ), doors=[(X(57.0), NZ)], h=3.4)
        party(n("garden pavilion"), n("outer wing"), (X(CX1), NZ), (X(OX), NZ), doors=[(X(83.0), NZ)], h=3.4)
        for w, x in (("inner wing", CX0), ("outer wing", CX1)): party(n("wing front"), n(w), (X(x), 39.0), (X(x), WZ), doors=[(X(x), 45.0)], h=3.4)
        party(n("outer wing"), n("link"), (X(LX), WZ), (X(LX1), WZ), doors=[(X(86.1), WZ)], storeys=(0,), h=3.0)
        party(n("link"), n("court range"), (X(LX), 82.0), (X(LX1), 82.0), doors=[(X(86.1), 82.0)], storeys=(0,), h=3.0)
        party(n("court range"), n("gate range"), (X(RX0), 185.0), (X(RX0), RZ1), doors=[(X(RX0), 200.0)], storeys=(0,), h=3.0)
        doorway(n("range"), X(29.0), CZ, w=1.9, h=3.6); doorway(n("range"), X(36.25), RZ, w=1.9, h=3.6)
        doorway(n("inner wing"), X(WX), 40.0, w=1.9, h=3.6); doorway(n("inner wing"), X(CX0), 25.5, w=1.9, h=3.6); doorway(n("wing front"), X(70.0), WZ, w=1.9, h=3.6)
        for z in (105.0, 148.0): doorway(n("court range"), X(RX0), z, w=1.8, h=2.6, head=FLAT)
        doorway(n("gate range"), X(40.0), 194.0, w=1.8, h=2.8, head=FLAT)
    for x in (-4.09, 0, 4.09):
        for z in (GZ, CZ + .8): doorway("middle", x, z, w=2.7, h=4.9); doorway("middle", x, z, (1,), 1.6, 5.2, FLAT, 0.0, sur={"head": "pediment", "pediment": "segmental"})


def platforms():
    """what the blocks stand on"""
    ring = [[GX, CZ + .8], *OUTLINE, [GX, GZ]]
    add("platform", deck(inset(ring + [[-x, z] for x, z in ring[::-1]], -.12), FG, FG, railing=False, walked=True, _about="what the palace stands on: its ground floor and its two small courts"))
    for sx, side in SIDES:
        p = [[GATE, RZ1], [RX1, RZ1], [RX1, 82.0], [LX1, 82.0], [LX1, WZ + .24], [LX, WZ + .24], [LX, 82.0], [RX0, 82.0], [RX0, 185.0], [66.3, 185.0], [63.2, 189.6], [57.0, 194.0], [GATE, 194.0]]
        add(f"{side} platform", deck(inset(p if sx > 0 else mirror(p), -.12), FG, FG, railing=False, walked=True))


def floors():
    """the upper floors with the stairs' wells, the ceilings; the stairs"""
    half, well = W_STAIR + G_STAIR / 2, (Z_STAIR - .14, 27.3)
    for name, B in list(BLOCKS.items()):
        p = inset(B["pts"], T - .02); hs = [r3(FG + sum(B["storeys"][:k])) for k in range(1, len(B["storeys"]) + 1)]
        for y in ([BEL, TOP, ATTIC] if name == "middle" else hs):
            d = deck(p, y, .3); side = name.split()[0]; sx = 1 if side == "east" else -1
            hole = (2 * half, well[1] - well[0], STAIR, (well[0] + well[1]) / 2) if name.endswith(" range") and len(hs) == 3 else (3.5, 5.9, 89.5, 120.2) if "court range" in name else None
            if hole and y < hs[-1] - .1: d["plan"]["well"] = {"rect": [r3(hole[0]), r3(hole[1])], "at": [r3(sx * hole[2]), r3(hole[3])]}
            add(f"{name} {'ceiling' if y == hs[-1] else f'floor {y}'}", d)
    add("small gallery upper floor", deck(rect_pts(-GX + .98, GX - .98, GZ + .98, 4.9), UP, .3))
    part, run = top_flight(18.0, 3.4, "+x", UP, TOP, 1.6, rise=.165)
    parts["middle floor 19.4"]["plan"]["well"] = {"rect": [r3(run), 1.9], "at": [r3(18.0 - run / 2), 3.4]}
    add("attic stair", part, last=True)
    for sx, side in SIDES:
        foot = sx * STAIR - (W_STAIR + G_STAIR) / 2
        for k, (y0, y1, n) in enumerate(((FG, BEL, 40), (BEL, UP, 50))):
            add(f"{side} stair {k + 1}", dogleg(r4((y1 - y0) / n), .3, n // 2, W_STAIR, G_STAIR, 2.0, -(W_STAIR + G_STAIR) / 2, [r3(foot), y0, Z_STAIR, -Q], .15), last=True)
        add(f"{side} court range stair", dogleg(r4((4.4 - FG) / 26), .3, 13, 1.6, .3, 1.8, -.95, [r3(sx * 89.5 - .95), FG, 117.4, -Q], .15), last=True)


def walls():
    """the walls between the rooms"""
    L3 = [(FG, BEL - FG), (0.0, 8.0), (0.0, 4.5)]
    iwall("galleries' wall", (-GX + .6, 4.7), (GX - .6, 4.7), [[13.1, 21.9, 30.7]] * 2, [(FG, BEL - FG), (0.0, TOP - BEL - .3)], dw=2.6, dh=4.6,
          about="between the GREAT GALLERY (43 m by 10, toward the court) and the SMALL GALLERY, three ways through; below it the passage")
    for sx, side in SIDES:
        X = lambda x: sx * x
        iwall(f"{side} range spine", (X(GX + .6), 6.4), (X(WX - .6), 6.4), [[6.0, 19.0]] * 3, L3, about="the state rooms to the garden, the small rooms behind" if sx > 0 else None)
        for k, x in enumerate((31.8, 41.0)): iwall(f"{side} range cross wall {k + 1}", (X(x), RZ + .6), (X(x), 6.3), [[2.9]] * 3, L3)
        iwall(f"{side} stair hall wall", (X(RX + .6), CZ - .4), (X(WX - .6), CZ - .4), [[3.0, 11.0]] * 3, L3)
        iwall(f"{side} pavilion spine", (X(WX + .6), 3.6), (X(OX - .6), 3.6), [[7.0, 20.0, 32.0]] * 3, L3)
        for k, x in enumerate((63.2, 76.8)): iwall(f"{side} pavilion cross wall {k + 1}", (X(x), PZ + .6), (X(x), 3.5), [[6.1]] * 3, L3)
        for nm, a, b, zs in (("inner wing", WX, CX0, (24.0, 36.5)), ("outer wing", CX1, OX, (24.0, 36.5))):
            for k, z in enumerate(zs): iwall(f"{side} {nm} wall {k + 1}", (X(a + .6), z), (X(b - .6), z), [[6.5]] * 3, L3)
        for k, z in enumerate((100.0, 126.0, 160.0)): iwall(f"{side} court range wall {k + 1}", (X(RX0 + .6), z), (X(RX1 - .6), z), [[4.0]] * 2, [(FG, 4.4 - FG), (0.0, 3.3)], dh=2.4)


def rooms():
    """the galleries' dress, a few state rooms furnished"""
    zs, ze, xs = 5.0, CZ - .36, [-18.4 + 4.09 * k for k in range(10)]
    add("gallery pilasters", {"type": "box", "width": .7, "length": .22, "height": r3(17.5 - BEL), "at": [[r3(x), BEL, z, 0] for x in xs for z in (zs, ze + .05) if z > 6 or min(abs(x - c) for c in (-8.8, 0, 8.8)) > 1.9],
                              "_about": "THE GREAT GALLERY: white and gold, its pilasters, the gilt cornice under Guglielmi's ceiling, two rows of chandeliers, mirrors facing the windows"})
    add("gallery cornice", {"type": "bars", "w": .5, "h": .45, "closed": True, "kind": "moulding", "paths": [[[x, 17.7, z] for x, z in ((-21.35, 5.1), (21.35, 5.1), (21.35, 15.1), (-21.35, 15.1))]]})
    item = lambda kind, at: add(f"furniture {kind}", {"type": "item", "item": f"items/furniture/{kind}", "at": [[r3(v) for v in p] for p in at], **({"solid": False} if kind == "chandelier" else {})})
    item("chandelier", [(x, 15.2, z, 0) for x in (-16.4, -8.2, 0, 8.2, 16.4) for z in (8.0, 12.4)] + [(x, 12.6, .9, 0) for x in (-12, 0, 12)]
         + [(sx * x, 12.6, z, 0) for sx, _ in SIDES for x, z in ((27.2, 1.8), (36.4, 1.8), (45.5, 1.8), (57, -1.2), (70, -1.2), (83, -1.2), (70, 8), (57, 30.5), (83, 30.5), (70, 45))])
    add("mirrors", {"type": "marker", "role": "mirror", "at": [[x, BEL + 2.9, 4.9, 0] for x in (-16.36, -12.27, -4.09, 4.09, 12.27, 16.36)], "data": {"w": 1.9, "h": 4.2}})
    item("console-table", [(x, BEL, 5.25, 0) for x in (-16.4, 16.4)] + [(sx * x, BEL, 6.0, math.pi) for sx, _ in SIDES for x in (36.4,)])
    item("fauteuil", [(sx * x, BEL, z, 0) for sx, _ in SIDES for x in (25.2, 29.2, 56, 59) for z in (-.9,)])
    item("sofa", [(sx * 27.2, BEL, 5.5, math.pi) for sx, _ in SIDES]); item("four-poster", [(45.5, BEL, 3.9, math.pi), (-57.0, BEL, .6, math.pi)])
    item("bureau", [(-45.5, BEL, 5.6, math.pi)]); item("gate-leg-table", [(70.0, BEL, -1.6, 0)]); item("baroque-armchair", [(68.6, BEL, -1.6, Q), (71.4, BEL, -1.6, -Q)])
    item("harpsichord", [(-70.0, BEL, -1.6, 0)]); item("longcase-clock", [(-62.2, BEL, 1.5, -Q)])


def roofs():
    def hip(name, x0, x1, z0, z1, y, pitch=17, **kw):
        w, l = x1 - x0, z1 - z0
        add(name, {"type": "roof", "form": "hip", "width": r3(min(w, l)), "length": r3(max(w, l)), "pitch": pitch, "overhang": 0, "at": [[r3((x0 + x1) / 2), y, r3((z0 + z1) / 2), Q if w > l else 0]], **kw})
    hip("middle roof", -GX + .9, GX - .9, GZ + .9, CZ - .1, ATTIC)
    for sx, side in SIDES:
        X = lambda a, b: sorted((sx * a, sx * b))
        for nm, a, b, z0, z1 in (("range", GX + .1, WX + 9.0, RZ + .9, CZ - .9), ("step", RX + .9, WX + 8.0, 4.0, SZ - .9), ("pavilion", WX + .9, OX - .9, PZ + .9, NZ - .5), ("inner wing", WX + .9, CX0 - .9, .5, WZ - .9),
                                 ("outer wing", CX1 + .9, OX - .9, .5, WZ - .9), ("wing front", WX + 4, OX - 4, 39.9, WZ - 1.1)): hip(f"{side} {nm} roof", *X(a, b), z0, z1, TOP)
        hip(f"{side} link roof", *X(LX - .3, LX1 + .3), 51.0, 84.0, 6.0, 24); hip(f"{side} court range roof", *X(RX0 - .4, RX1 + .4), 81.6, RZ1 + .4, 8.0, 24)
        hip(f"{side} gate range roof", *X(GATE - .4, RX0 + 6), 193.6, RZ1 + .4, 6.0, 22); add(f"{side} corner roof", {"type": "roof", "outline": [[r3(v[0]), r3(v[1])] for v in ([[sx * x, z] for x, z in ((57.0, 193.7), (66.0, 184.7), (82.0, 184.7), (82.0, 200.0), (57.0, 200.0))][::-sx])], "pitch": 18, "at": [[0, 6.0, 0, 0]]})
    add("chimneys", {"type": "box", "width": 1.0, "length": 2.0, "height": 4.6, "at": [[r3(sx * x), TOP, z, 0] for sx, _ in SIDES for x, z in ((28.0, 6.4), (39.0, 6.4), (57.0, 20.0), (57.0, 33.0), (70.0, 3.2), (83.0, 20.0), (83.0, 33.0))]})
    # the balustrade round it all, statues on the long fronts
    for side, p in (("east", OUTLINE), ("west", mirror(OUTLINE))):
        sx = 1 if side == "east" else -1
        block("outline", p, S3, lambda n, k: None); at = lambda x, z: face_of("outline", sx * x, z)
        roofline("outline", faces_out("outline", [(sx * GX, (RZ + CZ) / 2)]), TOP, statues_on=[at(28, RZ), at(42, SZ), at(28, CZ), at(70, PZ)]); del BLOCKS["outline"]
    roofline("middle", y=ATTIC, statues_on=[face_of("middle", 0, GZ), face_of("middle", 0, CZ + .8)])


def stone(stat):
    """the rooflines' piers, urns, figures"""
    add("roofline piers", {"type": "box", "width": .62, "length": .62, "height": 1.25, "kind": "moulding", "at": [[r3(v) for v in p] + [0] for p in PIERS]})
    for k, ((x, y, z), face) in enumerate(RSTAT[::-1]):
        stat[f"roof figure {k + 1}"] = statue((r3(x), r3(y), r3(z)), kind="woman" if k % 3 == 1 else "man", style="roman", stone="limestone", scale=1.2, seed=40 + k, face=face,
                                              **({"hold": {"R": "items/weapons/spear"}} if k % 4 == 0 else {}))
    kept = capped(stat)
    lost = [p for k, (p, _) in enumerate(RSTAT[::-1]) if f"roof figure {k + 1}" not in kept]       # (past the limit an urn stands there)
    add("roofline urns", {**URN, "at": [[r3(v) for v in p] + [0] for p in URNS + lost]})
    for k, v in kept.items(): add(k, v)


def court():
    """the double stair and its balcony, the garden's altane; the Ehrenhof's ground, fountains and gate"""
    stat, z0 = {}, CZ + .8
    n1, n2, run = 26, 12, .32; y1 = BEL * n1 / (n1 + n2)
    zl, xb = z0 + 2.5, 14.4 - n2 * run
    add("balcony columns", {"type": "column", "radius": .38, "height": r3(BEL - .45), "sides": 16, "at": [[sx * x, 0, r3(z0 + 3.35), 0] for sx in (1, -1) for x in (2.05, 6.13, 9.8)]})
    add("balcony", deck(rect_pts(-xb, xb, z0, z0 + 3.9), BEL, .45, walked=True, _about="the balcony before the Great Gallery on its columns, the carriages' way under it, the DOUBLE STAIR up to it from the court"))
    for sx, side in SIDES:
        x, z, a = flight_foot((sx * 16.0, zl + n1 * run), (0, -1), 3.2)
        add(f"{side} court stair", {"type": "flight", "run": run, "width": 3.2, "base": 0, "top": r3(y1), "steps": n1, "landing": 0, "at": [[r3(x), 0, r3(z), r4(a)]]}, last=True)
        add(f"{side} court stair landing", deck(rect_pts(*sorted((sx * 14.4, sx * 17.6)), z0, zl), y1, y1, walked=True))
        x, z, a = flight_foot((sx * 14.4, z0 + 1.25), (-sx, 0), 2.5)
        add(f"{side} court stair upper", {"type": "flight", "run": run, "width": 2.5, "base": r3(y1), "top": BEL, "steps": n2, "landing": 0, "soffit": .4, "at": [[r3(x), 0, r3(z), r4(a)]]}, last=True)
    edge_ = [(20.2, GZ), (19.8, -4.9), (18.9, -6.2), (17.4, -6.9), (15.8, -7.2)]
    add("altane arcade", {"type": "wall", "width": 31.6, "height": r3(BEL - .5), "thickness": .8, "glass": False, "openings": {"pattern": "9", "width": 2.5, "gap": .95, "sill": 0, "springing": 3.9, "head": SEMI, "glass": False, "surround": {"head": False, "keystone": True}}, "at": [[0, 0, -7.1, math.pi]]})
    add("altane columns", {"type": "column", "radius": .36, "height": r3(BEL - .5), "sides": 16, "at": [[sx * 18.9, 0, -5.4, 0] for sx in (1, -1)]})
    add("altane", deck([(x, z) for x, z in edge_[::-1]] + [(-x, z) for x, z in edge_], BEL, .5, walked=True, _about="the altane along the garden front, before the Small Gallery"))
    add("ground", {"type": "prism", "plan": {"points": rect_pts(-RX1, RX1, -16.0, RZ1 + 3)}, "height": .08, "walked": True, "railing": False, "at": [[0, 0, 0, 0]], "_about": "the court's and the garden front's gravel"})
    add("door steps", {"type": "box", "width": 3.0, "length": 1.0, "height": .2, "walked": True, "at": [[r3(sx * x), 0, r3(z), a] for sx in (1, -1) for x, z, a in
        ((29, CZ + .5, 0), (36.25, RZ - .5, 0), (WX - .5, 40, Q), (CX0 + .5, 25.5, Q), (70, WZ + .5, 0), (RX0 - .5, 105, Q), (RX0 - .5, 148, Q), (40, 193.5, 0))]
        + [[r3(x), 0, r3(z), 0] for x in (-4.09, 0, 4.09) for z in (GZ - .5, z0 + .5)]})
    # THE TWO FOUNTAINS: a lobed basin, rocks, three figures each
    F = [(sx * 42.0, 137.0) for sx in (1, -1)]; lobes = [[r3((8.6 + .25 * math.cos(8 * t)) * math.cos(t)), r3((8.6 + .25 * math.cos(8 * t)) * math.sin(t))] for t in (-k * math.pi / 24 for k in range(48))]
    add("fountain basins", {"type": "enclosure", "plan": {"points": lobes}, "thickness": .5, "height": .75, "glass": False, "interior": False, "openings": [], "at": [[x, 0, z, 0] for x, z in F],
                            "_about": "the Ehrenhof's two fountains: the rivers Danube, Inn and Enns; Transylvania, Galicia and Lodomeria (Zauner, Hagenauer, 1776)"})
    add("fountain waters", flow([[x, .55, z, 0] for x, z in F], kind="pool", r=8.35, seg=36)); add("fountain jets", flow([[x, 3.3, z, 0] for x, z in F], kind="spray", h=3.0, r=.1, n=8, spread=.8))
    add("fountain rocks", {"type": "column", "radius": 2.5, "height": 1.5, "sides": 9, "taper": .7, "at": [[x, 0, z, 0] for x, z in F]}); add("fountain plinths", {"type": "column", "radius": .7, "height": 3.3, "sides": 8, "at": [[x, 0, z, 0] for x, z in F]})
    for i, (x, z) in enumerate(F):
        for k in range(3):
            a = Q + k * math.tau / 3; stat[f"fountain figure {i + 1} {k + 1}"] = statue((r3(x + 1.25 * math.cos(a)), 1.5, r3(z + 1.25 * math.sin(a))), kind=("man", "woman", "man")[k], pose=("contrapposto", "aloft", "frontal")[k], style="greek", stone="limestone", scale=1.15, seed=10 * i + k, face=r4(-a))
    # THE GATE: two obelisks with gilt eagles, the grille between
    ox, z = 9.0, RZ1 - .8
    add("gate pedestals", {"type": "box", "width": 2.6, "length": 2.6, "height": 3.0, "kind": "moulding", "at": [[sx * ox, 0, z, 0] for sx in (1, -1)], "_about": "the main gate's two obelisks, their gilt eagles set up in Napoleon's time (1809)"})
    add("gate obelisks", {"type": "column", "sides": 4, "radius": 1.35, "height": 9.5, "taper": .55, "at": [[sx * ox, 3.0, z, r4(Q / 2)] for sx in (1, -1)]}); add("gate globes", {"type": "column", "sides": 12, "radius": .42, "height": .5, "at": [[sx * ox, 12.5, z, 0] for sx in (1, -1)]})
    for k, v in eagle(1.7).items(): add(f"gate eagle {k}", {**v, "at": [[sx * ox, 13.0, z, 0] for sx in (1, -1)]})
    bars, rail = [], []
    for a, b in ((ox + 1.3, GATE + .1), (-GATE - .1, -ox - 1.3), (4.2, ox - 1.3), (-ox + 1.3, -4.2)):
        rail += [[r3(a), y, z, r3(b), y, z] for y in (.5, 2.9)]; n = round((b - a) / .16); bars += [[r3(a + (b - a) * (i + .5) / n), .08, z, r3(a + (b - a) * (i + .5) / n), 3.5, z] for i in range(n)]
    add("gate bars", {"type": "bars", "w": .035, "h": .035, "lines": bars}); add("gate rails", {"type": "bars", "w": .06, "h": .08, "lines": rail})
    add("gate posts", {"type": "box", "width": .22, "length": .22, "height": 4.0, "at": [[sx * 4.2, 0, z, 0] for sx in (1, -1)]})
    return stat


def palace():
    blocks(); platforms(); write_blocks(); walls(); floors(); rooms(); stat = court(); roofs(); stone(stat)
    names = [*BLOCKS]; main = [n for n in names if not n.endswith(("link", "court range", "gate range"))]; low = [n for n in names if n not in main]
    white, gilt = {"pattern": "stone/plaster", "palette": "plaster-white"}, {"pattern": "roofs/gold leaf", "palette": "gold"}
    GREAT = [-GX, 4.8, GX, CZ + .5]; HALLS = [-GX, GZ, GX, CZ + .5]
    rules = [
        {"parts": "kind:glass", "pattern": "glass/quarries", "palette": ["#5f7178", "#54656c", "#6d8087", "#64767d"], "turn": 90},
        {"parts": ["gallery cornice", "gate eagle body", "gate eagle wings", "gate globes", "furniture chandelier"], **gilt},
        {"parts": ["gallery pilasters"], **white}, {"parts": ["kind:railing", "gate bars", "gate rails", "gate posts"], "color": "#26302a", "accent": "#1c241f"},
        {"parts": "kind:roof", "pattern": "roofs/sheet metal", "palette": "lead"}, {"parts": ["chimneys"], "pattern": "stone/plaster", "palette": OCHRE},
        {"parts": ["ground"], "surface": "floor", "pattern": "stone/sand", "palette": "loire-gravel"},
        {"within": GREAT, "side": "in", "surface": "ceiling", "above": TOP - 1, "pattern": "panels/baroque sky", "_about": "Guglielmi's ceilings"},
        {"within": HALLS, "side": "in", "surface": "wall", "above": BEL + .2, "pattern": "panels/wainscot", "palette": "baroque", "_about": "the galleries: white and gold"},
        {"parts": ["galleries' wall"], "above": BEL + .2, "pattern": "panels/wainscot", "palette": "baroque"},
        {"surface": "wall", "side": "in", "parts": main, "above": BEL + .2, "below": UP - .3, "pattern": "fabrics/damask", "palette": "damask-red", "_about": "the state rooms' damask"},
        {"surface": "floor", "side": "in", "above": BEL - .2, "pattern": "timber/herringbone", "palette": "oak"}, {"surface": "floor", "side": "in", "pattern": "floors/checker", "palette": "marble-grey"},
        {"side": "in", **white}, {"parts": ["platform", "east platform", "west platform", "balcony", "altane", "door steps"] + [f"{s} court stair{t}" for s in ("east", "west") for t in ("", " upper", " landing")], "pattern": "floors/flagstones", "palette": "limestone"},
        {"parts": ["fountain basins", "fountain rocks", "fountain plinths", "gate obelisks", "gate pedestals"], "pattern": "stone/ashlar fine", "palette": "limestone"},
        {"parts": ["kind:moulding", "kind:column", "kind:bars", "roofline piers", "roofline urns"], **white, "_about": "orders, surrounds, balustrades: near white"},
        {"surface": "wall", "parts": main, "side": "out", "below": BEL, "pattern": "stone/stucco lines", "palette": OCHRE, "_about": "SCHOENBRUNN YELLOW, the ground storey banded"},
        {"pattern": "stone/plaster", "palette": OCHRE}]
    z = CZ + .8; D = {"style": "baroque"}
    doors = [{"_about": "the passage's arches, court and garden", "part": "middle", "near": [[x, zz] for zz in (z, GZ) for x in (-4.09, 0, 4.09)], "below": 6, "from": [0, 6], **D},
             {"_about": "the French doors to balcony and altane", "part": "middle", "near": [[x, zz] for zz in (z, GZ) for x in (-4.09, 0, 4.09)], "above": 6, "below": 12, "from": [0, 6], "style": "french"}]
    for sx, side in SIDES:
        doors += [{"part": f"{side} {nm}", "near": [[sx * x, zz] for x, zz in at], "below": 5, "from": [sx * c[0], c[1]], **D} for nm, at, c in
                  (("range", [(29, CZ), (36.25, RZ)], (36, 6)), ("inner wing", [(WX, 40), (CX0, 25.5)], (57, 32)), ("wing front", [(70, WZ)], (70, 45)), ("court range", [(RX0, 105), (RX0, 148)], (89, 130)), ("gate range", [(40, 194)], (40, 204)))]
    write("schoenbrunn", "Schönbrunn Palace", "SCHÖNBRUNN, VIENNA: the Habsburgs' summer palace (Johann Bernhard Fischer von Erlach, 1696; Nicolaus Pacassi for Maria Theresia, 1743-49; Johann Aman's plain front, 1817-19) and its EHRENHOF. The long yellow front steps back to the middle; there a double stair climbs to the balcony of the Great Gallery (43 m by 10), and the carriages drove under it to the garden. Two fountains in the court, low ranges round it, the gate's two obelisks with their gilt eagles. Estimated: the heights and the rooms beside the galleries; the court stair is straight in two flights where the real one curves. Not built: the garden and, 750 m off on its hill, the Gloriette (architecture/gloriette).", rules, doors)


# ================================================================ THE GLORIETTE
F, WH, H, X0, X1, X2, D = 1.6, 9.6, 18.0, 13.7, 42.5, 46.7, 3.15      # the floor; the wings' roof; the middle's; the wing from and to, its end's; half its depth
BAYX, SPR, END = [X0 + 7.2 * k for k in (1, 2, 3)], 5.7, 67.65         # the columns' middles; where the arches stand; the stairs' foot


def middle_arch():
    """the triumphal arch: three arches a side, its steps"""
    block("middle", rect_pts(-X0, X0, -7.3, 7.3), [11.2, H - F - 11.2], lambda n, k: None, orders=[{"tier": 0, "kind": "doric", "span": 1}, {"tier": 1, "kind": "tuscan", "span": 1}], y=F, floor=0,
          about="THE MIDDLE: a triumphal arch of three, glazed, over it the emperor's eagle on its globe")
    for sg in (1, -1):
        for x, w, h in ((0, 5.8, 8.9), (-8.3, 4.4, 7.6), (8.3, 4.4, 7.6)): doorway("middle", x, sg * 7.3, w=w, h=h, glass=None if x else False, sur={"head": False, "keystone": True})
        doorway("middle", sg * X0, 0, w=2.4, h=5.0); doorway("middle", sg * X0, 1.9, w=1.1, h=2.2, head=FLAT, sill=WH - F)
        x, z, a = flight_foot((0, sg * (7.7 + 10 * .33)), (0, -sg), 2 * X0)
        add(f"{'front' if sg > 0 else 'back'} steps", {"type": "flight", "run": .33, "width": 2 * X0, "base": 0, "top": F, "steps": 10, "landing": 0, "railing": False, "at": [[r3(x), 0, r3(z), r4(a)]]}, last=True)


def eagle_and_galleries():
    """inside the middle and on its roof"""
    well = [[sx * 11.4, WH - .3, 0, 0] for sx in (1, -1)]
    add("galleries", {"type": "prism", "plan": {"points": rect_pts(-1.32, 1.32, -6.32, 6.32), "well": {"radius": 1.14, "sides": 24, "at": [0, -4.9]}}, "height": .3, "at": well, "_about": "a gallery at either end, from the spiral stair out to the wing's roof"})
    add("spirals", {"type": "spiral-stair", "radius": 1.12, "newel": .14, "turn": 24, "top": r3(WH - F), "soffit": .2, "at": [[x, F, -4.9, 0] for x, *_ in well]}, last=True)
    add("middle columns", {"type": "column", "radius": .45, "height": 8.5, "sides": 18, "taper": .88, "at": [[r3(sx * x), F, sz * 7.5, 0] for sx in (1, -1) for x in (3.9, 5.1, 11.6, 12.8) for sz in (1, -1)]})
    add("middle capitals", {"type": "box", "width": 2.3, "length": 1.1, "height": .42, "kind": "moulding", "at": [[sx * x, r3(F + 8.5), sz * 7.5, 0] for sx in (1, -1) for x in (4.5, 12.2) for sz in (1, -1)]})
    add("attic panels", {"type": "box", "width": 6.6, "length": .3, "height": 2.1, "kind": "moulding", "at": [[x, r3(F + 12.2), sz * 7.3, 0] for x in (-8.3, 0, 8.3) for sz in (1, -1)]})
    add("middle ceiling", deck(rect_pts(-X0 + .98, X0 - .98, -6.32, 6.32), H, .35, railing=False, flatRoof=True))
    add("eagle steps", {"type": "box", "width": 8.4, "length": 4.6, "height": 1.3, "kind": "moulding", "at": [[0, H, 0, 0]]}); add("eagle pedestal", {"type": "box", "width": 5.0, "length": 3.0, "height": 2.3, "kind": "moulding", "at": [[0, r3(H + 1.3), 0, 0]]})
    add("eagle globe", {"type": "loft", "axis": "y", "sides": 20, "smooth": 2, "sections": [{"s": r3(.75 * (1 - math.cos(t))), "a": r3(.75 * math.sin(t) + .03), "b": r3(.75 * math.sin(t) + .03)} for t in (k * math.pi / 8 for k in range(9))], "at": [[0, r3(H + 3.55), 0, 0]]})
    for k, v in eagle(3.0).items(): add(f"eagle {k}", {**v, "at": [[0, r3(H + 5.0), 0, 0]]})


def wing(sx, side):
    """four arches a side on entablature blocks over paired columns, the closed end with its way through, the long stair"""
    about = lambda t: {"_about": t} if sx > 0 else {}
    X = lambda a, b: sorted((sx * a, sx * b)); cx, zc = sx * (X0 + X1) / 2, D - .45
    at = lambda xs, y: [[r3(sx * x), r3(y), r3(sz * zc), 0] for x in xs for sz in (1, -1)]
    add(f"{side} columns", {"type": "column", "radius": .42, "height": r3(SPR - 1.0 - F), "sides": 18, "taper": .88, "at": at([x + d for x in BAYX for d in (-.62, .62)], F), **about("the arches stand on entablature blocks over paired columns; the stone came from the unfinished Neugebaeude palace")})
    add(f"{side} capitals", {"type": "box", "width": 2.34, "length": 1.1, "height": .3, "kind": "moulding", "at": at(BAYX, SPR - 1.0)})
    add(f"{side} blocks", {"type": "box", "width": 2.2, "length": .9, "height": .7, "kind": "moulding", "at": at(BAYX, SPR - .7)})
    add(f"{side} end piers", {"type": "box", "width": 1.1, "length": .9, "height": r3(SPR - F), "at": at((X0 + .55, X1 - .55), F)})
    for sz, nm in ((1, "front"), (-1, "back")):
        add(f"{side} {nm} arches", {"type": "wall", "width": r3(X1 - X0), "height": r3(WH - SPR), "thickness": .9, "glass": False, "courses": True,
            "tiers": [{"openings": [{"at": r3(7.2 * (k - 1.5)), "width": 5.0, "sill": 0, "springing": .05, "head": SEMI, "surround": {"head": False, "keystone": True}} for k in range(4)]}], "at": [[r3(cx), SPR, sz * D, 0 if sz > 0 else r4(math.pi)]]})
        zr = sz * (D - .4)
        BAL.run((sx * (X0 + .1), zr), (sx * (X1 + .2), zr), WH); BAL.run((sx * (X1 + .4), zr + sz * .2), (sx * (X1 + .4), sz * (D + .9)), WH); BAL.run((sx * (X1 + .2), sz * (D + 1.1)), (sx * (X2 - .2), sz * (D + 1.1)), WH)
    BAL.run((sx * (X2 - .4), -D - .9), (sx * (X2 - .4), D + .9), WH)
    add(f"{side} roof terrace", deck(rect_pts(*X(X0, X1), -D + .88, D - .88), WH, .35, railing=False, walked=True, **about("the wings' roofs: the terrace with the view of the palace")))
    add(f"{side} end roof", deck(rect_pts(*X(X1 + .98, X2 - .98), -D - .52, D + .52), WH, .35, railing=False, walked=True))
    x, land = X2 + .4, (END - X2 - .4 - 4 * 3 * .35) / 3
    for k in range(4):                                  # (four short flights, a long landing after each but the last)
        y, foot = F - .4 * k, x + 3 * .35
        fx, fz, yaw = flight_foot((sx * foot, 0), (-sx, 0), 2 * D)
        add(f"{side} end stair {k + 1}", {"type": "flight", "run": .35, "width": 2 * D, "base": r3(y - .4), "top": r3(y), "steps": 3, "landing": 0, "ground": 0, "railing": False, "at": [[r3(fx), 0, r3(fz), r4(yaw)]]}, last=True)
        x = foot + land
        if k < 3: add(f"{side} landing {k + 1}", box(*X(foot, x), -D, D, 0, y - .4, walked=True))


def gloriette():
    """the crown of the hill: 84.3 m by 14.6, 135.3 with its stairs, 25.95 high (published measures)"""
    plan = [(X0 + .4, 7.7), (X0 + .4, D + .4), (X1 - .4, D + .4), (X1 - .4, D + 1.9), (X2 + .4, D + 1.9)]
    ring = plan + [(x, -z) for x, z in plan[::-1]]; ring += [(-x, z) for x, z in ring[::-1]]
    add("podium", deck(ring, F, F, railing=False, walked=True, _about="the podium under it all"))
    middle_arch()
    for sx, side in SIDES:
        block(f"{side} end", rect_pts(*sorted((sx * X1, sx * X2)), -D - 1.5, D + 1.5), [WH - F], lambda n, k: None, orders=[{"tier": 0, "kind": "doric", "span": 1}], y=F, floor=0)
        for x in (X1, X2): doorway(f"{side} end", sx * x, 0, w=3.2, h=5.6, sur={"head": False, "keystone": True})
    write_blocks(); eagle_and_galleries()
    for sx, side in SIDES: wing(sx, side)
    lions = [(sx * (X2 + 7.0 + 6.5 * k), sz * (D + .9)) for sx, _ in SIDES for k in (0, 1, 2) for sz in (1, -1)]
    add("stair lions", {"type": "component", "use": "components/couchant-lion", "params": {"S": 2.2, "plinthH": 2.4}, "at": [[r3(x), 0, r3(z), 0 if z > 0 else r4(math.pi)] for x, z in lions], "_about": "stone lions along the end stairs, where the real ones lie among trophies of armour"})
    white = {"pattern": "stone/plaster", "palette": "ivory"}
    rules = [{"parts": "kind:glass", "pattern": "glass/quarries", "palette": ["#7d9098", "#71848c", "#8a9da4", "#788b93"], "turn": 90},
             {"parts": ["spirals", "spirals railing"], "color": "#3a403c", "accent": "#2c312e"}, {"surface": "floor", "side": "in", "pattern": "floors/checker", "palette": "marble-grey"}, {"side": "in", **white},
             {"parts": ["eagle body", "eagle wings", "eagle globe", "stair lions"], "pattern": "stone/ashlar fine", "palette": "limestone"}, {"surface": "floor", "pattern": "floors/flagstones", "palette": "limestone"},
             {"parts": ["podium", *[p for p in parts if "stair" in p or "landing" in p or "steps" in p]], "pattern": "stone/ashlar fine", "palette": "limestone"}, {"parts": ["kind:moulding", "kind:column", "kind:bars"], **white}, {"pattern": "stone/plaster", "palette": ["#ece0bd", "#e2d4ad", "#f4ebcf", "#d3c39a"], "_about": "pale yellow-grey stone"}]
    write("gloriette", "Gloriette", "THE GLORIETTE, VIENNA (Johann Ferdinand Hetzendorf von Hohenberg, 1775): the open arcade that crowns the hill 750 m south of Schönbrunn (architecture/schoenbrunn), a monument to a just war that had led to peace. A triumphal arch of three, glazed, under the imperial eagle; to either side a wing of four arches on paired columns, a terrace on its roof, a long low stair at its end. Measures as published: 84.3 m long, 135.3 with the stairs, 14.6 deep, 25.95 high. Estimated: the storeys' heights, the stairs inside, the podium; the trophies of armour on the end stairs are lions alone. Not built: the hill, the pool before it.", rules, [])


def reset():
    for c in (parts, build, late, BLOCKS, PARTY, PIERS, URNS, RSTAT, BAL.rails, BAL.plinths, BAL.posts): c.clear()


if __name__ == "__main__":
    for what in sys.argv[1:] or ("palace",):
        reset(); globals()[what]()
