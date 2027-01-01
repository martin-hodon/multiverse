# FUSHIMI INARI TAISHA, Kyoto (the shrine at the foot of Mount Inari since 816; the main hall of 1499, the tower gate of
# 1589): the head shrine of Inari, built again on 2026-12-30 from its surveyed plan.
#   PLAN: OpenStreetMap ((c) OpenStreetMap contributors, ODbL 1.0; code/tools/archgen/osm/fushimi-inari.json): where every
#     hall stands and how large its roof is, and the lines of the two tunnels of the senbon torii. The frame is the
#     shrine's own axis: it faces WEST, so +z here is west (the approach, the front), -z east (the mountain), +x south.
#   THE WAY IN: the first torii, the second torii before a stair, the tower gate (romon) between its corridors, foxes on
#     pedestals either side; the outer worship hall (gehaiden), an open stage in the middle of the court; a stair of eleven
#     steps; the inner worship hall (naihaiden) with its cusped gable, joined to the main hall (honden) behind it.
#   BESIDE THEM: the kagura hall and the offerings hall to the south, the amulet office and the gonden to the north, the
#     palanquin store, the small shrines (Tamayama, Choja, Ryogu, Byakko...).
#   THE TORII: up twenty-two steps behind the halls, along the path under large torii, to where it parts in two -- the
#     SENBON TORII proper, two tunnels side by side of small torii almost touching -- and down to the okusha, the inner
#     shrine's worship hall, with the omokaru stones behind it.
#   ESTIMATED: heights over the ground (the terrain tiles see the tree tops, not the paths: the levels are the stairs'
#     counted steps and the lie of the land between), the walls under the surveyed roofs. DRAWN IN: the first torii (it
#     stands 80 m farther out), the hill behind the okusha, which really climbs on to 233 m.
import math, random
from kit import Doc, Q, ROOT, comp, plant, write_json
from dem import ground_parts, Grid
from osmplan import Site
import japanese

r4 = lambda v: round(v, 4)
S = Site("fushimi-inari", origin=(34.96726, 135.77330))
AXIS, HEART = math.radians(3.9), (5.4, 9.4)              # the axis off due west; the main hall's middle, the frame's 0


def place(e, s):
    """a surveyed point (metres east, south) in the shrine's frame"""
    a, b = e - HEART[0], s - HEART[1]
    return a * math.sin(AXIS) + b * math.cos(AXIS), -(a * math.cos(AXIS) - b * math.sin(AXIS))


# ---- the levels: the court, the halls' terrace, the terrace over the twenty-two steps, the okusha --------------------
STEP = 0.16
Y_GATE = 1.2 + 8 * STEP                                   # the approach has climbed 1.2 m to the stair before the gate
Y_HALLS = Y_GATE + 11 * STEP
Y_UPPER = Y_HALLS + 22 * STEP
Y_FORK, Y_OKU = Y_UPPER + 9.0, Y_UPPER + 12.0             # where the tunnels part; the inner shrine
Z_GATE, Z_HALLS, Z_UPPER = 71.0, 31.5, -46.0              # each stair's top, along the axis
FLATS = [((-34, 27.5, 50, Z_GATE), Y_GATE), ((-34, -39, 50, Z_HALLS), Y_HALLS), ((-32, -66, 12, Z_UPPER), Y_UPPER),
         ((58, -222, 86, -190), Y_OKU)]                   # (x0, z0, x1, z1) level ground

UP = [place(*p) for p in ((61.3, 10.9), (85.7, 10.6), (97.7, 13.5), (112.0, 20.5), (128.8, 28.6), (132.3, 31.0))]
LANES = sorted((f.rings[0] for f in S.find() if f.name == "千本鳥居"), key=len)
SOUTH, NORTH = ([place(*p) for p in lane] for lane in LANES)
if math.dist(NORTH[0], UP[-1]) > 1: NORTH = NORTH[::-1]
if math.dist(SOUTH[0], UP[-1]) > 1: SOUTH = SOUTH[::-1]


def smooth(t): t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)


def length(pts): return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


WAYS = [(UP, Y_UPPER, Y_FORK), (NORTH, Y_FORK, Y_OKU), (SOUTH, Y_FORK, Y_OKU)]


def on_way(x, z):
    """(distance, height) of the nearest point of the climbing ways"""
    best = (1e9, 0.0)
    for pts, y0, y1 in WAYS:
        L, s = length(pts), 0.0
        for (ax, az), (bx, bz) in zip(pts, pts[1:]):
            l = math.dist((ax, az), (bx, bz)); t = min(1.0, max(0.0, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / (l * l)))
            d = math.hypot(ax + (bx - ax) * t - x, az + (bz - az) * t - z)
            if d < best[0]: best = (d, y0 + (y1 - y0) * (s + l * t) / L)
            s += l
    return best


BOX = (-92, -304, 148, 136)


def land(x, z):
    """the ground: the climb along the axis, higher away from the ways on the mountain, level under the halls, falling to
    the plain at the plot's edges"""
    climb = 1.2 * smooth((118 - z) / 38) + (Y_GATE - 1.2) * smooth((79 - z) / 8) + (Y_HALLS - Y_GATE) * smooth((Z_HALLS + 3 - z) / 5) \
        + (Y_UPPER - Y_HALLS) * smooth((-38 - z) / 9) + 9.0 * smooth((-60 - z) / 70) + 3.0 * smooth((-130 - z) / 70) + 9.0 * smooth((-205 - z) / 45)
    d, yw = on_way(x, z)
    hill = climb + 2.2 * smooth((d - 4) / 22) * smooth((-55 - z) / 25)
    y = yw + (hill - yw) * smooth((d - 2.5) / 9)
    for (x0, z0, x1, z1), yf in FLATS:
        off = math.hypot(max(x0 - x, 0, x - x1), max(z0 - z, 0, z - z1))
        y = yf + (y - yf) * smooth(off / 7)
    edge = min((x - BOX[0]) / 45, (BOX[2] - x) / 45, (z - BOX[1]) / 62, 1.0)
    return y * smooth(edge)


GROUND = Grid(BOX, 4.0, lambda x, z: land(x, z) - .12)    # (a hand under the paving and the floors)
D = Doc()
add = D.add
Y = lambda x, z: GROUND.y(x, z)

# ---- the torii ---------------------------------------------------------------------------------------------------------
GREAT = {"span": 6.4, "height": 7.2, "r": .42, "over": 1.9, "sori": .6}
LARGE = {"span": 2.7, "height": 3.9, "r": .15, "over": .62, "sori": .2, "plaque": "no"}
SMALL = {"span": 1.36, "height": 2.35, "r": .075, "over": .3, "sori": .1, "plaque": "no"}
D.comp("great torii", "components/torii", GREAT, [[0, r4(Y(0, 118)), 118, 0], [0, r4(Y(0, 82)), 82, 0]], "the first torii on the approach and the second before the gate's stair")


def stair(name, x, z, w, n, y0, run=.36, about=None):
    """n steps w wide climbing the axis (-z) from z, y0"""
    add(name, {"type": "flight", "width": w, "run": run, "rise": STEP, "base": r4(y0), "top": r4(y0 + n * STEP), "landing": .6, "ground": 0,
               "at": [[r4(x + w / 2), 0, z, Q]]}, about)


def climb(name, pts, y0, y1, w, about):
    """a way of broad low steps along the polyline pts, from y0 up to y1: whole steps shared out over its stretches (one
    that gets none is a level slab), a landing at each bend -> its stretches, for what stands on them"""
    L, N = length(pts), round((y1 - y0) / .15)
    rise, s, done, marks = (y1 - y0) / N, 0.0, 0, []
    for k, ((ax, az), (bx, bz)) in enumerate(zip(pts, pts[1:])):
        l = math.dist((ax, az), (bx, bz)); n = round(N * (s + l) / L) - done
        a, yaw = y0 + done * rise, math.atan2(-(bz - az), bx - ax)
        if n: part = {"type": "flight", "width": w, "run": r4(l / n), "rise": r4(rise), "base": r4(a), "top": r4(a + n * rise), "landing": 0, "ground": 0,
                      "at": [[r4(ax + w / 2 * math.sin(yaw)), 0, r4(az + w / 2 * math.cos(yaw)), r4(yaw)]]}
        else: part = {"type": "prism", "plan": {"rect": [r4(l), w]}, "height": .3, "walked": True, "at": [[r4((ax + bx) / 2), r4(a - .3), r4((az + bz) / 2), r4(yaw)]]}
        add(f"{name} {k + 1}", part, about if k == 0 else None)
        s += l; done += n
        marks.append((s - l, l, a, rise if n else 0.0, l / max(1, n), (ax, az), (bx, bz)))
        if k < len(pts) - 2:
            add(f"{name} bend {k + 1}", {"type": "prism", "plan": {"sides": 12, "radius": r4(w * .54)}, "height": .3, "walked": True, "at": [[r4(bx), r4(y0 + done * rise - .29), r4(bz), 0]]})
    return marks


def gates(marks, gap, start=.4):
    """a torii every `gap` metres along a climb, each on the step it stands on, across the way"""
    out, due = [], start
    for s, l, a, rise, run, (ax, az), (bx, bz) in marks:
        while due < s + l:
            t = due - s; f = t / l
            out.append([r4(ax + (bx - ax) * f), r4(a + rise * (int(t / run) + 1)), r4(az + (bz - az) * f), r4(math.atan2(bx - ax, bz - az))])
            due += gap
    return out


up = climb("torii path", UP, Y_UPPER, Y_FORK, 3.4, "the path up from the halls, broad low stone steps")
D.comp("torii walk", "components/torii", LARGE, gates(up, 1.7), "the large torii over the path up to the fork")
for name, lane in (("senbon north", NORTH), ("senbon south", SOUTH)):
    way = climb(f"{name} path", lane, Y_FORK, Y_OKU, 1.9, "one of the two ways of the senbon torii")
    D.comp(name, "components/torii", SMALL, gates(way, .52), "the SENBON TORII: small torii one close behind another, each a worshipper's gift; two tunnels side by side")

# ---- the halls ---------------------------------------------------------------------------------------------------------
ROOF = {"pitch": 27, "overhang": 1.9, "lo": .35, "hi": 1.0, "upturn": .22, "flare": .18}
bays = lambda every, w, spring, sill=.0, lattice=True: {"every": every, "width": w, "end": .3, "sill": sill, "springing": spring, "head": {"profile": "flat"}, "glass": lattice}


def hall(name, x, z, w, l, h, y, floor=.6, top=None, about=None, eaves=None, brackets=.42, open_=None, door="s", dw=2.0, gables=None, yaw=0.0, **kw):
    """a hall of one storey w by l on a boarded floor `floor` over the ground, its bays standing open (`open_`) or walled"""
    o = eaves if eaves is not None else 1.9
    add(f"{name} floor", {"type": "prism", "plan": {"rect": [r4(w + 1.6), r4(l + 1.6)]}, "height": r4(floor + .3), "walked": True, "at": [[r4(x), r4(y - .3), r4(z), yaw]]}, None)
    storey = {"w": w, "l": l, "h": h, **({"gables": gables} if gables else {})}
    add(name, {"type": "tiered", "storeys": [storey], "wall": {"t": .24}, "windows": open_ or False, "roof": {**ROOF, "overhang": o},
               "top": {"pitch": 30, "hipH": .45, "overhang": o, **(top or {})}, "floors": False, **({"brackets": {"s": brackets, "every": 1.5}} if brackets else {}),
               **({"door": {"side": door, "width": dw, "height": r4(min(2.5, h - .75 - brackets))}} if door else {}), "at": [[r4(x), r4(y + floor), r4(z), yaw]], **kw}, about)
    if floor > .25:                                       # (its steps, in front)
        n = max(1, math.ceil(floor / .2)); fz = z + (l + 1.6) / 2
        add(f"{name} steps", {"type": "flight", "width": r4(dw + 1.2), "run": .32, "rise": r4(floor / n), "base": r4(y), "top": r4(y + floor), "landing": 0, "ground": 0,
                              "at": [[r4(x + (dw + 1.2) / 2), 0, r4(fz + n * .32), Q]]})


# the TOWER GATE: a storey of posts, its middle bay the passage, a railed balcony, the upper storey under one great roof
gx, gz = place(-59.0, 14.0)[0], 63.0
W, L, H1, H2 = 9.6, 5.6, 4.5, 3.6
side_bays = lambda: [{"at": s * 3.2, "width": 1.9, "sill": .7, "springing": 2.9, "head": {"profile": "flat"}, "glass": True} for s in (-1, 1)]
gate_face = [*side_bays(), {"at": 0, "width": 3.2, "sill": 0, "springing": 3.3, "head": {"profile": "flat"}, "glass": False}]
upper = [{"at": x, "width": 1.6, "sill": .7, "springing": 2.0, "head": {"profile": "flat"}, "glass": True} for x in (-3.2, 0, 3.2)]
add("romon", {"type": "tiered", "storeys": [{"w": W, "l": L, "h": H1, "roof": False, "faces": {"0": gate_face, "2": gate_face, "1": [], "3": []}},
                                            {"w": W, "l": L, "h": H2, "faces": {"0": upper, "2": upper, "1": [], "3": []}}],
              "wall": {"t": .3}, "windows": False, "roof": {**ROOF, "overhang": 2.4}, "top": {"pitch": 31, "hipH": .5, "overhang": 2.4}, "floors": False,
              "brackets": {"s": .55, "every": 1.6}, "at": [[r4(gx), Y_GATE, gz, 0]]},
    "the TOWER GATE (romon, 1589, the gift of Toyotomi Hideyoshi): three bays, two storeys under one hip-and-gable roof, the passage through the middle")
japanese.deck(add, "romon balcony", W / 2 + 1.0, L / 2 + 1.0, W / 2 - .1, L / 2 - .1, Y_GATE + H1 + .16, x=gx, z=gz)
bx, bz = W / 2 + .9, L / 2 + .9
japanese.rail_path(add, "romon rail", [(gx - bx, gz - bz), (gx + bx, gz - bz), (gx + bx, gz + bz), (gx - bx, gz + bz)], Y_GATE + H1 + .16, .8, closed=True)
for name, s in (("north", -1), ("south", 1)):
    add(f"corridor {name}", {"type": "tiered", "storeys": [{"w": 9.0, "l": 3.6, "h": 3.0}], "wall": {"t": .2}, "windows": bays(2.2, 1.7, 2.2, .5), "roof": {**ROOF, "overhang": 1.0},
                             "top": {"form": "gable", "pitch": 28, "overhang": 1.0}, "floors": False, "at": [[r4(gx + s * (W / 2 + 4.7)), Y_GATE, gz - .4, 0]]}, "the corridor beside the gate")
stair("gate stair", 0, Z_GATE + 2.9, 9.0, 8, 1.2, about="the stair up to the gate")

# the foxes, Inari's messengers, on their pedestals either side of the gate's stair and before the inner worship hall
D.comp("foxes", "components/inari-fox", {"S": 1.7, "baseH": 1.9}, [[s * 6.4, r4(Y_GATE - .1), 69.4, 0] for s in (-1, 1)], "the bronze foxes before the gate")
D.comp("hall foxes", "components/inari-fox", {"S": 1.2, "baseH": 1.3}, [[s * 6.0, r4(Y_HALLS - .1), 28.6, 0] for s in (-1, 1)], "the foxes at the head of the stair")

ox, oz = place(-39.5, 12.5)
hall("gehaiden", ox, oz, 13.2, 8.6, 4.0, Y_GATE, floor=.95, open_=bays(2.6, 2.3, 3.1, .12, lattice=False), door="s", dw=2.3, eaves=2.0,
     about="the OUTER WORSHIP HALL (gehaiden): a stage of five bays by three, open all round between its posts under a cypress-bark roof")
stair("hall stair", 0, Z_HALLS, 12.0, 11, Y_GATE, about="the eleven steps up to the inner worship hall")
nx, nz = place(-9.6, 10.5)
hall("naihaiden", nx, nz, 17.4, 8.4, 5.0, Y_HALLS, floor=.7, open_=bays(2.9, 2.4, 3.4, .5), dw=3.4, eaves=2.2, brackets=.5, gables=[{"side": "s", "kind": "kara", "width": 7.2}],
     about="the INNER WORSHIP HALL (naihaiden, 1961), the cusped gable of its porch over the entrance")
porch = [(s * a, nz + 4.2 + 3.1) for s in (-1, 1) for a in (3.1,)]
add("porch posts", {"type": "box", "width": .34, "length": .34, "height": 4.4, "at": [[r4(nx + x), r4(Y_HALLS), r4(z), 0] for x, z in porch]}, "the porch's posts (kohai), carved and gilded about their heads")
add("porch beam", {"type": "box", "width": 6.9, "length": .3, "height": .42, "at": [[r4(nx), r4(Y_HALLS + 3.7), r4(nz + 7.3), 0]]})
hx, hz = place(5.4, 9.4)
hall("honden", hx, hz - .6, 12.6, 8.8, 5.6, Y_HALLS, floor=1.1, top={"form": "gable", "pitch": 33, "overhang": 2.4}, eaves=2.4, dw=2.6, brackets=.5,
     about="the MAIN HALL (honden, 1499): five bays under one long gabled roof of cypress bark sweeping out over the front")
add("link", {"type": "tiered", "storeys": [{"w": 7.0, "l": 3.2, "h": 4.2}], "wall": {"t": .2}, "windows": False, "roof": {**ROOF, "overhang": .3}, "top": {"form": "gable", "pitch": 28, "overhang": .3},
             "floors": False, "at": [[r4(nx), r4(Y_HALLS + .7), r4((nz + hz) / 2 - .1), 0]]}, "the room joining the worship hall to the main hall")
FENCE = [(hx - 9.4, nz - 4.4), (hx - 9.4, hz - 8.6), (hx + 9.4, hz - 8.6), (hx + 9.4, nz - 4.4)]
japanese.rail_path(add, "tamagaki", FENCE, Y_HALLS, 1.5, posts=.42, w=.1, _about="the vermilion fence (tamagaki) round the main hall")

# the halls beside them: name, surveyed middle (east, south), walls w (south) by l (east), wall height, about
for name, e, s, w, l, h, form, about in (
        ("kaguraden", -5.4, 39.4, 14.0, 18.6, 4.4, None, "the KAGURA HALL, where the shrine's dances are given"),
        ("shinsensho", 19.5, 45.0, 9.0, 13.0, 3.8, None, "the kitchen of the gods' offerings (shinsensho)"),
        ("juyosho", -19.5, -9.6, 7.6, 25.0, 3.6, None, "the office of amulets and prayers (juyosho)"),
        ("gonden", 15.0, -7.6, 7.2, 5.6, 4.0, {"form": "gable", "pitch": 33}, "the GONDEN, the gods' lodging while the main hall is repaired"),
        ("mikoshiko", 20.0, 25.6, 5.8, 12.6, 3.8, {"form": "gable", "pitch": 28}, "the store of the festival's palanquins (mikoshi)")):
    x, z = place(e, s)
    hall(name, x, z, w, l, h, Y_HALLS, floor=.6, top=form, eaves=1.8, open_=bays(2.4, 1.6, 2.3, .8), dw=1.8, brackets=0 if h < 4 else .4, about=about)
SMALL_SHRINES = [("tamayama", 46.5, -20.0, 2.4, 2.2), ("choja", 17.0, -30.5, 2.4, 2.0), ("ryogu", 39.0, -28.5, 2.2, 1.6), ("horse", 37.0, 7.0, 3.0, 2.8),
                 ("byakko", 67.0, -14.0, 3.6, 2.0), ("gosha", 67.0, -2.0, 6.0, 4.6)]
for name, e, s, w, l in SMALL_SHRINES:
    x, z = place(e, s); y = Y_UPPER if e > 50 else Y_HALLS
    if e > 40 and e < 50: z = -36.0                       # (the Tamayama shrine at the foot of the upper stair, on the halls' terrace)
    hall(f"shrine {name}", x, z, w, l, 2.7, y, floor=.45, top={"form": "gable", "pitch": 34, "overhang": .9}, eaves=.9, dw=1.1, brackets=0)
stair("upper stair", -9.0, Z_UPPER + 22 * .36, 4.2, 22, Y_HALLS, about="the twenty-two steps up behind the halls")
D.comp("stair torii", "components/torii", {**LARGE, "span": 3.6, "height": 4.4, "r": .19}, [[-9.0, r4(Y_HALLS), r4(Z_UPPER + 22 * .36 + 1.6), 0], [-9.0, r4(Y_UPPER), Z_UPPER - 2.4, 0]], "the torii at the foot and the head of the upper stair")

# the okusha: the inner shrine's worship hall, the stones behind it
kx, kz = place(208.0, 80.0)
hall("okusha", kx, kz, 10.6, 4.8, 3.4, Y_OKU, floor=.5, eaves=1.4, open_=bays(2.1, 1.6, 2.4, .7), dw=2.0, brackets=.35, about="the OKUSHA, the inner shrine's worship hall: from here the mountain itself is prayed to")
sx, sz = place(219.0, 84.0)
LANTERN = {"s": .42}
D.comp("omokaru lanterns", "components/stone-lantern", LANTERN, [[r4(sx + d), r4(Y_OKU - .1), r4(sz), 0] for d in (-1.1, 1.1)], "the two lanterns of the omokaru stones: a stone that feels light grants the wish")

# the lanterns along the approach, and the paving
D.comp("lanterns", "components/stone-lantern", LANTERN, [[s * 6.6, r4(Y(s * 6.6, z) + .02), z, 0] for z in (110, 102, 94, 86) for s in (-1, 1)], "the stone lanterns along the approach")
D.slabs("court paving", [(-4.5, 27.5 + 8, 4.5, 59.4)], Y_GATE - .1, .12, "the stone way across the court")

# ---- the mountain: its ground and its trees ------------------------------------------------------------------------------
halls_box = [(x0 - 1, z0 - 1, x1 + 1, z1 + 1) for (x0, z0, x1, z1), _ in FLATS]


def kind_of(x, z, slope):
    if on_way(x, z)[0] < 3: return "gravel"
    if any(x0 <= x <= x1 and z0 <= z <= z1 for x0, z0, x1, z1 in halls_box) or (abs(x) < 7 and z > 60): return "gravel"
    return "wood" if z < -34 else "moss"


ground_parts(add, GROUND, [], kind_of, 0, prefix="ground", walked=True, about="the ground: level under the halls, climbing the foot of Mount Inari")
rnd, wood = random.Random(816), []
for _ in range(6000):
    x, z = rnd.uniform(BOX[0] + 14, BOX[2] - 14), rnd.uniform(BOX[1] + 14, 60)
    if kind_of(x, z, 0) != "wood" and not (abs(x) > 40 and z < 45): continue
    if on_way(x, z)[0] < 4.2 or any(x0 - 3 < x < x1 + 3 and z0 - 3 < z < z1 + 3 for x0, z0, x1, z1 in halls_box) or (abs(x + 9) < 4 and -50 < z < -30): continue
    if any((x - a) ** 2 + (z - b) ** 2 < 49 for a, _, b in wood): continue
    wood.append((x, Y(x, z) - .2, z))
    if len(wood) >= 330: break
cedars, leafy = [p for i, p in enumerate(wood) if i % 3], [p for i, p in enumerate(wood) if i % 3 == 0]
turned = [[r4(x), r4(y), r4(z), r4(k * 2.39996 % 6.2832)] for k, (x, y, z) in enumerate(cedars)]
lift = lambda dy: [[x, r4(y + dy), z, a] for x, y, z, a in turned]
add("cedar trunks", {"type": "column", "radius": .3, "height": 8.0, "sides": 5, "taper": .6, "at": turned}, "the Japanese cedars (sugi) of the mountain")
add("cedar crowns", {"type": "loft", "axis": "y", "sides": 7, "at": lift(4.0), "sections": [{"s": 0, "a": .6, "b": .6}, {"s": 1.4, "a": 2.3, "b": 2.1}, {"s": 5.5, "a": 1.7, "b": 1.8}, {"s": 9.5, "a": .9, "b": .8}, {"s": 12.5, "a": .08, "b": .08}]})
plant(D, "broadleaf", leafy, about="the evergreen oaks and maples between them")

doc = {
    "name": "Fushimi Inari Taisha",
    "_about": "FUSHIMI INARI TAISHA, the head shrine of Inari at the foot of Mount Inari: the torii of the approach, the tower gate of 1589, the open outer worship "
              "hall, the inner one joined to the main hall of 1499, the halls and small shrines beside them, and behind, up the wooded slope, the path under large torii and the "
              "SENBON TORII, two tunnels side by side down to the okusha. Plan (c) OpenStreetMap contributors, ODbL 1.0; the heights estimated from the stairs. "
              "Generated by code/tools/archgen/fushimi_inari.py -- edit the script. It faces +z (west in Kyoto); +x is south.",
    "params": {"detail": 4}, "railing": False, "build": D.build, "parts": D.parts,
}
write_json("assets/architecture/fushimi-inari.json", doc)

# ---- its surfaces ----------------------------------------------------------------------------------------------------------
SHU, SHU2 = "#d6431c", "#b53614"
write_json("assets/finishes/fushimi-inari.json", {
    "name": "Fushimi Inari Taisha", "building": "architecture/fushimi-inari",
    "_about": "Fushimi Inari's surfaces: every torii and every hall's timber in vermilion (shu, the colour said to ward off evil), the torii's lintels capped in black; white "
              "plaster between the halls' posts, cypress-bark roofs, granite steps, raked gravel, the mountain's dark cedars.",
    "stone": {"color": "#a39e94", "accent": "#857f75", "pat": "ashlar"},
    "rules": [
        {"parts": ["ground wood"], "color": "#4a5a34", "accent": "#3a4a2a", "pat": "marble", "_about": "the forest floor"},
        {"parts": ["ground moss"], "color": "#6d8046", "accent": "#5b6f3a", "pat": "marble"},
        {"parts": ["ground gravel"], "pattern": "stone/sand", "palette": "gravel"},
        {"parts": ["cedar trunks", "broadleaf trunks"], "pattern": "timber/bark", "palette": "chestnut"},
        {"parts": "cedar crowns", "color": "#2f4a2a", "accent": "#243c22"},
        {"parts": "broadleaf crowns", "color": "#4c6a30", "accent": "#3b5626"},
        {"parts": ["fox body", "fox head", "fox ear", "fox foreleg", "fox haunch", "fox tail"], "color": "#5d6b5c", "accent": "#46534a", "_about": "the foxes, green-grey bronze"},
        {"parts": "fox bib", "color": "#c8261c", "accent": "#a01c14", "_about": "their red bibs"},
        {"parts": "fox base", "pattern": "stone/ashlar fine", "palette": "granite"},
        {"parts": ["pillars", "nuki", "shimaki"], "color": SHU, "accent": SHU2, "_about": "the torii, vermilion"},
        {"parts": "kasagi", "color": "#26221f", "accent": "#1a1715", "_about": "the kasagi capped in black"},
        {"parts": "gaku", "color": "#2c2824", "accent": "#d9b44a", "_about": "the plaque, black lacquer, its writing gilt"},
        {"parts": "footings", "pattern": "stone/granite", "palette": "granite"},
        {"parts": "kind:roof", "surface": "roof", "pattern": "roofs/slate", "palette": "walnut", "_about": "cypress-bark shingles"},
        {"parts": "kind:roof", "pattern": "timber/planks", "palette": "shu-vermilion", "_about": "the undersides, the rafters vermilion"},
        {"parts": ["dou", "arm 1", "tongue 1", "blocks 1", "arm 2", "tongue 2", "blocks 2", "arm 3", "beams", "romon rail", "tamagaki", "porch posts"], "color": SHU, "accent": SHU2, "_about": "the bracket sets, the railings, the fence"},
        {"parts": "porch beam", "color": "#c79a3a", "accent": "#2f6a58", "_about": "the porch's carved beam, gilt and green"},
        {"parts": "kind:flight", "pattern": "stone/ashlar fine", "palette": "granite"},
        {"parts": "court paving", "pattern": "floors/flagstones", "palette": "granite"},
        {"parts": ["lanterns", "omokaru lanterns"], "pattern": "stone/granite", "palette": "granite"},
        {"parts": ["romon", "corridor north", "corridor south"], "surface": "floor", "pattern": "floors/flagstones", "palette": "granite"},
        {"parts": ["torii path", "torii path bend", "senbon north path", "senbon north path bend", "senbon south path", "senbon south path bend"], "pattern": "floors/flagstones", "palette": "granite"},
        {"surface": "floor", "pattern": "timber/planks", "palette": "oak"},
        {"parts": "kind:glass", "pattern": "timber/renji", "palette": "shu-vermilion", "_about": "the slat windows and lattices"},
        {"parts": ["gehaiden"], "surface": "wall", "color": SHU, "accent": SHU2, "_about": "the open stage: nothing but posts, beams and a low rail"},
        {"surface": "wall", "side": "in", "pattern": "stone/plaster", "palette": "plaster-white"},
        {"surface": "wall", "pattern": "timber/shinkabe", "palette": "shu-vermilion", "_about": "vermilion posts and tie beams, white plaster between them"},
    ]})
print("fushimi-inari:", len(D.parts), "parts;", len(wood), "trees;", sum(len(p["at"]) for n, p in D.parts.items() if p.get("use") == "components/torii"), "torii")
