#!/usr/bin/env python3
"""A WOODEN SYNAGOGUE of the Polish-Lithuanian small towns, 17th and 18th centuries: assets/architecture/wooden-synagogue.json.

GENERIC, after the best recorded: Wolpa (its roofs in tiers, its tiered vault on the four pillars of the bimah, its two-storeyed corner pavilions, an oak ark 10 m high) and Gwozdziec (its painted
inside, 15 m high). None of the hundreds stands: those that wars and fires had left were burnt with their people between 1939 and 1944; what is known is from the surveys and photographs
made before. WELL KNOWN: the square hall with the bimah in the middle and the ark in the east wall, windows set high, the vault hidden under the roofs, women in low side rooms and a gallery
behind lattices, a low way in. ESTIMATED: every measure. NOT BUILT: the painted inscriptions and beasts one by one (a pattern stands for them).

+z west (the way in), -z east (the ark).
    python3 code/tools/archgen/wooden_synagogue.py
"""
import math
from castlekit import Keep, seg
from kit import Doc, FLAT, ROUND, op, r4
from meshkit import Mesh, band, rect_contour

D = Doc(); K = Keep(D)
H, T, WH = 6.8, .32, 7.3                             # half the hall outside, the log walls, their height
GF, VZ, GE = 3.1, 11.8, 5.4                          # the gallery's floor, the vestibule's front, its eaves
PX0, PX1, PZ1, PH = 4.8, 10.6, 12.6, 6.0             # a corner pavilion (from the hall's west wall), its walls' height
TB = "timber"
box = lambda n, w, l, h, at_, about=None, role=TB, **kw: K.add(n, {"type": "box", "width": w, "length": l, "height": h, "at": [[r4(c) for c in (*p, 0)[:4]] for p in at_], **kw}, about, role)
win = lambda at_, w, s, spr, glass=True: op(at_, w, s, spr, ROUND, glass=glass)
way = lambda at_, w=1.1, h=2.0: op(at_, w, 0, h, FLAT, glass=False)

# ------------------------------------------------------------------------------------------------ the hall
K.mass("plinth", [(-H - .15, -H - .15), (H + .15, -H - .15), (H + .15, H + .15), (-H - .15, H + .15)], -.3, .06, role="rubble", walked=True)
K.add("hall floor", {"type": "box", "width": r4(2 * (H - T)), "length": r4(2 * (H - T)), "height": .03, "walked": True, "at": [[0, .06, 0, 0]]}, None, TB)
D.add("hall within", {"type": "interior", "plan": {"rect": [r4(2 * H - T), r4(2 * H - T)]}, "height": 7.0, "at": [[0, .06, 0, 0]]})
inner = [win(c, .5, 1.3, 1.9, False) for c in (-4.2, -1.4, 1.4)]                       # (slits from the women's rooms)
high = [win(c, 1.1, 4.5, 5.9) for c in (-3.6, 0, 3.6)]
K.wall("hall west wall", (H, H - T / 2), (-H, H - T / 2), T, 0, WH, [way(0, 1.6, 2.1), *[op(c, 1.3, GF + .95, GF + 1.9, FLAT, glass=False) for c in (-3.1, -1.1, 1.1, 3.1)]], "THE HALL, a square of squared logs boarded over, its floor a step below the street's: out of the depths I call to thee")
K.wall("hall south wall", (H - T / 2, H - T), (H - T / 2, -H + T), T, 0, WH, [*inner, *high]); K.wall("hall north wall", (-H + T / 2, -H + T), (-H + T / 2, H - T), T, 0, WH, [*inner, *high])
K.wall("hall east wall", (-H, -H + T / 2), (H, -H + T / 2), T, 0, WH, [win(s * 4.4, 1.1, 4.5, 5.9) for s in (-1, 1)])
sq = rect_contour(-H, H, -H, H)
box("hall corner posts", .42, .42, WH, [(s * (H - .1), 0, q * (H - .1)) for s in (-1, 1) for q in (-1, 1)])

# THE ROOFS in tiers, hollow over the vault; each slope a little concave, as the shingles lie
tier = lambda *pts: [*pts, *[(e - .18, y - .26) for e, y in pts[::-1]]]
K.add("roof lower", band(sq, tier((.95, 6.95), (-.15, 7.75), (-1.7, 9.7))).part(), "THE ROOFS, three tiers of shingles one over the other: outside one sees only these, and no hint of the vault they hide", "shingle")
K.add("roof step", band(sq, [(-1.72, 9.4), (-1.72, 10.9), (-1.95, 10.9), (-1.95, 9.4)]).part(), None, "timber")
K.add("roof middle", band(sq, tier((-.95, 10.55), (-1.9, 11.3), (-3.5, 13.2))).part(), None, "shingle")
K.add("roof step upper", band(sq, [(-3.52, 12.9), (-3.52, 14.2), (-3.75, 14.2), (-3.75, 12.9)]).part(), None, "timber")
K.add("roof top", {"type": "roof", "form": "gablet", "width": 6.6, "length": 6.6, "pitch": 48, "overhang": .55, "at": [[0, 14.15, 0, 0]]}, None, "shingle")

# THE VAULT within, hung in the roof and borne by the bimah's four pillars: cove, drum, cove, an eight-sided dome
i_ = H - T - .02; cove = lambda a, y0, b, y1, n=5: [(b + (a - b) * math.cos(t), y0 + (y1 - y0) * (.5 * math.sin(t) + .5 * (1 - math.cos(t)))) for t in (k / n * math.pi / 2 for k in range(n + 1))]   # (half an arc, half straight: clear of the roof)
def ring(name, P, t, about=None, role="paint"):
    """a skin through (half width, height), square on plan, t thick outward"""
    K.add(name, band(rect_contour(0, 0, 0, 0), [*P, *[(a + t, y + t) for a, y in P[::-1]]]).part(), about, role)
ring("vault lower cove", cove(i_, 7.0, 4.7, 8.4), .1, "THE VAULT: a wooden sky in tiers, called the finest of all wooden ceilings at Wolpa, like the tent of the wilderness")
K.add("vault drum", band(rect_contour(0, 0, 0, 0), [(4.7, 8.38), (4.7, 9.7), (4.85, 9.7), (4.85, 8.38)]).part(), None, "paint")
ring("vault upper cove", cove(4.72, 9.68, 3.3, 10.8), .1)
def sky(k, y):
    """the ring between the square and the dome's eight sides: a point of its inner and of its outer edge, `k` sixteenths round"""
    t = k * math.pi / 8; c, s_ = math.sin(t), math.cos(t); o = 2.7 * (1 if k % 2 else math.cos(math.pi / 8)); q = 3.42 / max(abs(c), abs(s_)); return (o * c, y, o * s_), (q * c, y, q * s_)
K.add("vault ring", Mesh().rings([[sky(k, y)[i] for k in range(16)] for i, y in ((0, 10.78), (1, 10.78), (1, 10.94), (0, 10.94))], loop=True).part(), None, "paint")
K.add("vault dome", {"type": "dome", "sides": 8, "radius": 2.78, "thickness": .08, "head": {"profile": "segmental", "rise": 2.1}, "at": [[0, 10.94, 0, 0]]}, None, "paint")
K.add("vault boss", Mesh().lathe([(0, 12.5), (.14, 12.55), (.24, 12.72), (.7, 12.8), (.7, 13.15)], 12).part(), None, "gilt")
for nm, a, y in (("lower", 4.62, 8.36), ("upper", 3.24, 10.77)):                       # mouldings at the foot of each tier, a little balustrade on the lower
    n = round(2 * a / .34); u = [-a + 2 * a * (k + .5) / n for k in range(n)]
    K.add(f"vault ledge {nm}", band(rect_contour(0, 0, 0, 0), [(a - .1, y - .06), (a - .1, y + .02), (a + .12, y + .02), (a + .12, y - .06)]).part(), None, "trim")
    if nm == "upper": continue
    box(f"vault balusters {nm}", .07, .07, .5, [(x, y, s * a) for x in u for s in (-1, 1)] + [(s * a, y, z) for z in u for s in (-1, 1)], role="trim")
    K.add(f"vault rails {nm}", band(rect_contour(0, 0, 0, 0), [(a - .07, y + .5), (a - .07, y + .6), (a + .09, y + .6), (a + .09, y + .5)]).part(), None, "trim")

# ------------------------------------------------------------------------------------------------ the bimah, the ark
P = 2.14
K.add("bimah pillars", Mesh().lathe([(.36, .0), (.36, .5), (.3, .6), (.26, .75), (.3, 3.0), (.24, 5.6), (.34, 5.75), (.34, 5.95), (.22, 6.1), (.2, 10.2), (.34, 10.6), (.34, 10.8)], 12).part(at=[[s * P, 0, q * P, 0] for s in (-1, 1) for q in (-1, 1)]), "the four pillars round the bimah, which carry the vault", "trim")
K.mass("bimah", [(1.75 * math.sin(a), 1.75 * math.cos(a)) for a in (math.pi * (k + .5) / 4 for k in range(8))], .06, .78, "THE BIMAH in the middle of the hall, where the Torah is read, steps up to it on two sides", "trim", walked=True, railing=False)
ap = 1.75 * math.cos(math.pi / 8)
for s in (-1, 1): K.flight(f"bimah steps {'south' if s > 0 else 'north'}", (s * (ap + 4 * .28), 0), (s * .2, 0), 1.0, .06, .78, run=.28, role="trim", railing=False)
faces = [k for k in range(8) if k not in (2, 6)]                                       # (k: the face that looks along k * 45 degrees from +z; the steps' two left open)
side = 2 * 1.75 * math.sin(math.pi / 8) - .1; at_ = lambda r, y, k, u=0: (r * math.sin(k * math.pi / 4) + u * math.cos(k * math.pi / 4), y, r * math.cos(k * math.pi / 4) - u * math.sin(k * math.pi / 4), k * math.pi / 4)
box("bimah rail", r4(side), .09, .08, [at_(ap - .07, .78 + .92, k) for k in faces], role="trim"); box("bimah balusters", .06, .06, .92, [at_(ap - .07, .78, k, (j - 3) * .19) for k in faces for j in range(7)], role="trim")
box("reading table", 1.3, .75, .92, [(0, .78, 0)], "the table for the scroll"); box("reading table cloth", 1.4, .85, .05, [(0, 1.7, 0)], role="velvet")
E0 = -H + T                                                                            # the east wall's face
K.mass("ark platform", [(-2.3, E0), (2.3, E0), (2.3, E0 + 1.7), (-2.3, E0 + 1.7)], .06, .6, role="trim", walked=True, railing=False); K.flight("ark steps", (0, E0 + 1.7 + 3 * .3), (0, E0 + 1), 2.4, .06, .6, run=.3, role="trim", railing=False)
def storey(k, w, y, h, about=None):
    """one storey of the ark: a shrine between twisted columns under its cornice"""
    d = .62 - .1 * k
    box(f"ark storey {k + 1}", w, d, h, [(0, y, E0 + d / 2)], about, "ark"); box(f"ark cornice {k + 1}", w + .34, d + .2, .2, [(0, y + h, E0 + d / 2 + .1)], role="gilt"); box(f"ark foot {k + 1}", w + .24, d + .14, .14, [(0, y, E0 + d / 2 + .07)], role="gilt")
    M = Mesh(); n = 16
    M.rings([[(.085 * math.cos(t + 7 * j / n) * (1.25 if i % 2 else .95), .14 + (h - .14) * j / n, .085 * math.sin(t + 7 * j / n) * (1.25 if i % 2 else .95)) for i in range(8) for t in (i * math.pi / 4,)][::-1] for j in range(n + 1)])
    K.add(f"ark columns {k + 1}", M.part(at=[[r4(s * (w / 2 - q)), y, r4(E0 + d + .11), 0] for s in (-1, 1) for q in ((.16, .52) if not k else (.14,))]), None, "gilt")
storey(0, 3.3, .6, 2.5, "THE ARK (aron ha-kodesh) in the east wall, toward Jerusalem, carved and gilt, the scrolls behind its curtain"); storey(1, 2.3, 3.3, 1.5); storey(2, 1.4, 5.0, .9)
box("ark curtain", 1.25, .05, 2.0, [(0, .84, E0 + .66)], "the curtain", "velvet"); box("ark curtain border", 1.5, .04, .2, [(0, 2.84, E0 + .67)], role="gilt")
for s in (-1, 1): K.add(f"ark wing {'south' if s > 0 else 'north'}", Mesh().plate([(0, 0), (.62, .06), (.8, .3), (.5, .5), (.56, .95), (.28, .9), (.2, 1.35), (0, 1.45)] if s > 0 else [(0, 1.45), (-.2, 1.35), (-.28, .9), (-.56, .95), (-.5, .5), (-.8, .3), (-.62, .06), (0, 0)], E0, E0 + .12).part(at=[[s * 1.15, 3.3, 0, 0], [s * .7, 5.0, 0, 0]]), None, "gilt")
K.add("ark tablets", Mesh().plate([(-.3, 0), (.3, 0), (.3, .5), (.22, .62), (.08, .62), (0, .5), (-.08, .62), (-.22, .62), (-.3, .5)], E0 + .05, E0 + .22, y=6.1).part(), "the two tablets of the Law over it", "gilt")
box("ark tablets' foot", .5, .2, .12, [(0, 6.05, E0 + .15)], role="gilt")
# the lamps
K.item("hall chandeliers", "items/furniture/chandelier", (-4.3, 3.2, 4.2, 0), (4.3, 3.2, 4.2, 0), (-4.3, -3.4, 4.2, 0), (4.3, -3.4, 4.2, 0), solid=False)
ml, M = [], Mesh().lathe([(.28, .06), (.24, .14), (.06, .24), (.05, 1.0), (.09, 1.1), (.04, 1.25)], 10).lathe([(.035, 1.2), (.035, 2.35)], 8)
for k in range(1, 5): ml.append([[s * .17 * k * math.sin(t), 2.1 - .17 * k * math.cos(t)  * 1.15, 0] for s in (1,) for t in (math.pi / 2 * j / 8 for j in range(-8, 9))])
K.add("lampstand", M.part(at=[[3.4, 0, r4(E0 + 1.0), 0]]), "the great brass lamp of Hanukkah, eight arms and the one that lights them", "brass")
K.add("lampstand arms", {"type": "bars", "w": .05, "h": .05, "paths": [[[r4(c) for c in p] for p in q] for q in ml], "at": [[3.4, 0, r4(E0 + 1.0), 0]]}, None, "brass")
K.add("lampstand cups", Mesh().lathe([(.03, 0), (.055, .05), (.055, .09)], 8).part(at=[[r4(3.4 + .17 * k), 2.09 if k else 2.34, r4(E0 + 1.0), 0] for k in range(-4, 5)]), None, "brass")
K.item("benches", "items/furniture/bench", *[(s * (i_ - .3), z, .06, math.pi / 2) for s in (-1, 1) for z in (-4.6, -2.6, -.6, 1.4, 3.4)], *[(s * x, E0 + .35, .06, 0) for s in (-1, 1) for x in (4.6,)], *[(s * x, i_ - .35, .06, 0) for s in (-1, 1) for x in (2.6, 4.6)])
K.item("lecterns", "items/furniture/lectern", *[(s * 3.9, z, .06, s * math.pi / 2) for s in (-1, 1) for z in (-4.0, -2.2, 3.6)])

# ------------------------------------------------------------------------------------------------ the vestibule, the women's gallery over it
K.mass("vestibule floor", [(-PX0, H), (PX0, H), (PX0, VZ), (-PX0, VZ)], -.3, .18, role="rubble", walked=True)
K.wall("vestibule front", (-PX0, VZ - T / 2), (PX0, VZ - T / 2), T, .0, GE, [op(0, 1.7, .18, 2.3, seg(.3), glass=False), win(-3.1, .8, 1.3, 2.1), win(3.1, .8, 1.3, 2.1), *[win(c, .8, GF + .8, GF + 1.5) for c in (-3.1, -1.0, 1.0, 3.1)]], "THE VESTIBULE, where quarrels were settled and the community's court sat; over it the women's gallery")
K.door((-PX0, VZ - T / 2), (PX0, VZ - T / 2), 0, .18, 1.7, 2.4, "tower", 2)
K.floor("gallery floor", (-PX0, H, PX0, VZ - T), GF, .22, role="timber")
K.shed("vestibule roof", (-PX0, H), (PX0, H), VZ - H + .5, GE - .1, 6.9, role="shingle", shell=.16)
lat = [-3.1, -1.1, 1.1, 3.1]
box("gallery lattice uprights", .035, .035, .95, [(c + .13 * k, GF + .95, H - T / 2) for c in lat for k in range(-4, 5)], "the lattice before the women's places", "trim"); box("gallery lattice bars", 1.3, .03, .035, [(c, GF + .95 + .16 * k, H - T / 2) for c in lat for k in range(1, 6)], role="trim")
K.item("gallery benches", "items/furniture/bench", *[(x, H + .8, GF, 0) for x in (-3.1, -1.1, 1.1, 3.1)])

# ------------------------------------------------------------------------------------------------ the corner pavilions, the women's low rooms
for s, nm in ((1, "south"), (-1, "north")):
    X = lambda x: s * x
    xa, xb = PX0, PX1; z0, z1 = H, PZ1; cx, cz = (xa + xb) / 2, (z0 + z1) / 2; W = xb - xa
    K.mass(f"{nm} pavilion floor", [(X(xa), z0), (X(xb), z0), (X(xb), z1), (X(xa), z1)], -.3, .18, role="rubble", walked=True)
    lower, upper = [win(c, .8, 1.3, 2.1) for c in (-1.3, 1.3)], [op(c, 1.15, GF + .95, GF + 2.0, ROUND, glass=False) for c in (-1.85, 0, 1.85)]
    K.wall(f"{nm} pavilion front", (X(xa), z1 - T / 2), (X(xb), z1 - T / 2), T, 0, PH, [*lower, *upper], "THE CORNER PAVILIONS, like a manor's, an open arcade upstairs" if s > 0 else None)
    K.wall(f"{nm} pavilion side", (X(xb - T / 2), z1 - T), (X(xb - T / 2), z0), T, 0, PH, [*lower, *upper])
    K.wall(f"{nm} pavilion inner wall", (X(xa + T / 2), z0), (X(xa + T / 2), z1 - T), T, 0, PH, [op(-1.0, 1.0, .18, 2.2, FLAT, glass=False), op(1.55, 1.0, GF, GF + 1.95, FLAT, glass=False)])
    K.wall(f"{nm} pavilion back", (X(xb), z0 + T / 2), (X(H), z0 + T / 2), T, 0, PH, [op(0, 1.0, .18, 2.2, FLAT, glass=False)])
    hole = [(X(xb - T - 1.25), z0 + T, X(xb - T), z0 + T + 16 * .26)] if s > 0 else []
    K.floor(f"{nm} pavilion upper floor", (min(X(xa + T), X(xb - T)), z0 + T, max(X(xa + T), X(xb - T)), z1 - T), GF, .22, hole, role="timber")
    if s > 0: K.flight("gallery stair", (X(xb - T - .62), z0 + T + .02), (X(xb - T - .62), z1), 1.15, .18, GF, run=.26, rise=.19, role="timber", about="the women's stair")
    c = rect_contour(min(X(xa), X(xb)), max(X(xa), X(xb)), z0, z1)
    K.add(f"{nm} pavilion roof", band(c, tier((.55, PH - .25), (-.3, PH + .3), (-1.4, PH + 1.75))).part(), None, "shingle"); K.add(f"{nm} pavilion roof step", band(c, [(-1.42, PH + 1.5), (-1.42, PH + 2.4), (-1.6, PH + 2.4), (-1.6, PH + 1.5)]).part())
    K.add(f"{nm} pavilion top", {"type": "roof", "form": "pyramid", "width": r4(W - 2.0), "length": r4(W - 2.0), "pitch": 46, "at": [[r4(X(cx)), PH + 2.35, r4(cz), 0]]}, None, "shingle")
    K.add(f"{nm} pavilion finial", Mesh().lathe([(.05, 0), (.05, .5), (.16, .62), (.16, .74), (.04, .9), (.02, 1.3)], 8).part(at=[[r4(X(cx)), r4(PH + 2.35 + (W - 2.0) / 2 * math.tan(math.radians(46)) - .15), r4(cz), 0]]), None, "trim")
    # the women's room along the hall's side
    X2, ZE = 10.1, -5.6
    K.mass(f"{nm} women's floor", [(X(H), ZE), (X(X2), ZE), (X(X2), z0), (X(H), z0)], -.3, .18, role="rubble", walked=True)
    K.wall(f"{nm} women's room wall", (X(X2 - T / 2), z0), (X(X2 - T / 2), ZE), T, 0, 2.75, [win(c, .7, 1.25, 1.85) for c in (-4.2, -1.4, 1.4, 4.2)], "THE WOMEN'S ROOMS along the hall, slits in the wall to hear through" if s > 0 else None)
    K.wall(f"{nm} women's room end", (X(H), ZE + T / 2), (X(X2 - T), ZE + T / 2), T, 0, 2.75, [])
    K.shed(f"{nm} women's roof", *[(X(H), z) for z in (z0, ZE - .35)[::s]], X2 - H + .5, 2.65, 4.25, role="shingle", shell=.16)
    K.add(f"{nm} women's gable", Mesh().rings([[(X(H), 2.72, z), (X(X2 - .15), 2.72, z), (X(H), 4.08, z)] for z in (ZE, ZE + T)]).part(), None, "timber")
    K.item(f"{nm} women's benches", "items/furniture/bench", *[(X(7.3), z, .18, math.pi / 2) for z in (-4, -1.6, 1)])
box("doorstep", 2.6, .9, .1, [(0, 0, VZ + .5)], role="rubble")

R = K.roles; OAK = ["#8a7054", "#75604a", "#9a8164", "#56452f"]; GREY = ["#7b7266", "#6a6257", "#8b8376", "#544d43"]
PAINT = ["#d9b25a", "#8a4230", "#d8c9a0", "#e4c878", "#56776f", "#5f2a1f"]
indoors = [n for n in R["stone"] if n.startswith("hall")]
K.write("wooden-synagogue", "Wooden Synagogue", era="1640 - 1941", region="Poland, Lithuania, Ukraine", railing={"type": "wood", "height": .95},
        about=("A WOODEN SYNAGOGUE, as the Jewish carpenters and painters of the small towns of Poland, Lithuania and Ukraine built them in the 17th and 18th centuries: outside three tiers of shingled roof between two corner pavilions, inside one square hall rising unseen into a tiered wooden sky, painted all over, "
               "held up by the four pillars of the bimah, from which the Torah is read. The ark stands in the east wall; the women sat in the low rooms along the sides and behind the lattices of the gallery. Most of those left were burnt in the years 1939 to 1944, and their congregations murdered; Gwozdziec's painted roof has been built again in Warsaw's museum. "
               "No one of them but the kind, after Wolpa and Gwozdziec. (code/tools/archgen/wooden_synagogue.py)"),
        finish_about="Weathered boards and shingles outside, paint and gilding inside.", stone={"color": OAK[0], "accent": OAK[3], "pat": "wood"},
        rules=[{"parts": R["shingle"], "surface": "roof", "pattern": "roofs/beaver tail", "palette": GREY, "scale": .8}, {"parts": R["shingle"], "pattern": "timber/boards", "palette": GREY}, {"parts": R["gilt"], "color": "#c19a45", "accent": "#8a6526", "pat": "metal"}, {"parts": R["ark"], "color": "#35506a", "accent": "#26394d", "pat": "plain"},
               {"parts": R["velvet"], "color": "#7a1f2c", "accent": "#5a1420", "pat": "plain"}, {"parts": R["brass"], "color": "#b08d45", "accent": "#7d6228", "pat": "metal"}, {"parts": R["rubble"], "surface": "floor", "pattern": "floors/flagstones", "palette": ["#8f8878", "#7d7667", "#a09885", "#676154"]}, {"parts": R["rubble"], "pattern": "stone/field rubble", "palette": "fieldstone"},
               {"parts": R["paint"], "pattern": "painted/russian floral", "palette": PAINT, "scale": 1.4}, {"parts": R["trim"], "pattern": "timber/wood", "palette": ["#8c5a3a", "#77492e", "#a06c48", "#5a3522"]}, {"parts": indoors, "surface": "wall", "side": "in", "pattern": "painted/russian floral", "palette": PAINT, "scale": 1.4},
               {"parts": R["timber"], "surface": "floor", "pattern": "timber/boards", "palette": OAK}, {"pattern": "timber/weatherboard", "palette": OAK}])
