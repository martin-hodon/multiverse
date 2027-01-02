# WORKS OF THE ENGINEER, THE SECOND SET (2027-01-01): a river barrage, a storm-surge barrier, an open-pit mine, an underground station --
# and the drying house of the Turfan vineyards. Each a whole `asm` document with its finish, on waterworks.py's Work (its frame: y 0 the
# ground round the work, what lies below it opened by `site.dig`).
#     python3 code/tools/archgen/works_modern.py             # all of them
#     python3 code/tools/archgen/works_modern.py pit metro   # those whose name holds a word
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import FLAT, ROOT, op, r4, tiles
from lettering import raised
from meshkit import Mesh, Solid
from bridges import at1, bars, box, ensure_setup, prism, railing, round_profile, screen, sweep
from waterworks import Work as Base, along, block, through

Q, PI = math.pi / 2, math.pi
CONCRETE = {"pattern": "stone/plaster", "palette": "gg-concrete", "moss": False}
PAINT = lambda *c: {"pattern": "materials/paint", "palette": list(c)}
WORKS = {}


def work(fn): WORKS[fn.__name__.replace("_", "-")] = fn; return fn


class Work(Base):
    def write(self, about, dig=(), category="Village"):
        self.about = about + " (code/tools/archgen/works_modern.py)"
        super(Base, self).write(category=category, by="works_modern.py", site={"origin": True, **({"dig": [list(d) for d in dig]} if dig else {})})


def mirror(s, a, b): return (a, b) if s > 0 else (-b, -a)               # (the span a..b on the side s of the middle)


# ================================================================ THE RIVER BARRAGE
@work
def river_barrage():
    """a barrage of five lifting gates across a river, a road over it"""
    B = Work("river-barrage", "River barrage", "1900-today", "the great rivers of the world",
             {"concrete": CONCRETE, "gate": {"pattern": "materials/paint", "palette": "bridge-green"}, "house": {"pattern": "stone/plaster", "palette": "concrete-white"}, "riprap": {"pattern": "stone/rubble", "palette": "granite"}, "yellow": PAINT("#d9a520", "#c79518", "#e6b636", "#8d6a14")})
    n, wide, pier = 5, 12.0, 2.6; W = (n * wide + (n + 1) * pier) / 2; xe = W + 15      # (the river's half width, the work's half length)
    up, low, bed, sill, road = -1.0, -4.2, -7.0, -6.0, 1.2                    # the two waters, the river's bed, the gates' sill, the road
    zu, zd, top = -34.0, 40.0, 13.0                                          # the work's two ends, the piers' top
    xs = [-W + pier / 2 + (wide + pier) * k for k in range(n + 1)]; mid = [(a + b) / 2 for a, b in zip(xs, xs[1:])]
    lift = (0.0, 2.2, .7, 2.2, 0.0)
    B.add("river bed above", block(-W, W, bed - .8, bed, zu, -11), "riprap"); B.add("river bed below", block(-W, W, bed - .8, bed, 27, zd), "riprap", "stones laid on the bed below, where the water still runs hard")
    B.add("apron", along([(-11, bed - .8), (-11, bed), (-9, sill), (3, sill), (6, bed - .4), (21, bed - .4), (21, bed + .6), (22.2, bed + .6), (23, bed), (27, bed), (27, bed - .8)], (-W, W)), "concrete", "THE FLOOR: the sill under the gates, the basin where the water spends its force, the raised edge that holds it there")
    B.add("baffles", box(1.3, 1.5, 1.3, [at1(-W + 2.0 + 2.6 * k, bed - .45, 13 + 2.8 * (k % 2)) for k in range(int((2 * W - 2) / 2.6))]), "concrete")
    nose = [(-pier / 2, -9), (0, -11), (pier / 2, -9), (pier / 2, 9), (.5, 10.4), (-.5, 10.4), (-pier / 2, 9)][::-1]
    B.add("piers", prism(nose, road - .5 - sill + .3, [at1(x, sill - .3, 0) for x in xs]), "concrete", "THE PIERS, pointed against the stream")
    # the towers the gates hang in, the walk along their tops and the winches on it
    zg = -5.0                                                               # (where the gates slide)
    B.add("gate towers", box(1.7, 1.1, top - road + .6, [at1(x, road - .55, zg + d) for x in xs for d in (-1.15, 1.15)]), "concrete", "the towers the gates are drawn up between"); B.add("tower heads", box(pier, 4.2, .7, [at1(x, top, zg) for x in xs]), "concrete")
    B.add("winch walk", box(2 * W + .2, 4.0, .5, [at1(0, top + .65, zg)]), "concrete"); railing(B, "winch rail", -W, W, top + 1.15, [zg - 1.9, zg + 1.9])
    B.add("winch houses", box(3.4, 2.4, 2.3, [at1(x, top + 1.1, zg) for x in mid]), "house", "a winch over every gate"); B.add("winch roofs", box(3.9, 2.9, .2, [at1(x, top + 3.38, zg) for x in mid]), "concrete"); B.add("winch windows", box(2.4, 2.46, .7, [at1(x, top + 2.1, zg) for x in mid]), "glass")
    H = up + .7 - sill
    for i, (x, l) in enumerate(zip(mid, lift)):
        y = sill + l
        B.add(f"gate {i + 1}", box(wide + .5, .22, H, [at1(x, y, zg - .25)]), "gate", "THE GATES, plates of steel 12 m wide on rollers: shut, they hold the river up; raised a little, they let it out below" if not i else None)
        B.add(f"gate beams {i + 1}", box(wide + .3, .55, .3, [at1(x, y + h, zg + .1) for h in (.15, 1.5, 3.0, H - .8)]), "gate"); B.add(f"gate ribs {i + 1}", box(.2, .4, H - .4, [at1(x - 5 + 2.5 * k, y + .2, zg + .03) for k in range(5)]), "gate")
        B.add(f"gate ropes {i + 1}", bars([[x + d, y + H - .1, zg - .1, x + d, top + .7, zg - .1] for d in (-5.2, 5.2)], .09), "cable")
    # the road over the piers, on the lower side
    B.add("road", box(2 * xe, 8.4, .55, [at1(0, road - .55, 4.3)], walked=True), "road", "the road across the river, on the barrage's piers"); B.add("road beams", box(2 * W, .5, .9, [at1(0, road - 1.4, z) for z in (1.6, 4.3, 7.0)]), "concrete")
    B.add("footway", box(2 * xe, 1.5, .18, [at1(0, road - .04, 7.6)], walked=True), "walk"); railing(B, "road rail", -xe, xe, road + .1, [.3, 8.3])
    B.add("lamp posts", bars([[x, road, .55, x, road + 6.5, .55] for x in (-24, -8, 8, 24)], .14), "lamp"); B.add("lamp heads", box(.3, 1.3, .14, [at1(x, road + 6.4, 1.1) for x in (-24, -8, 8, 24)], cantilever=.8), "lamp")
    # the banks: walls of concrete by the work, slopes of stone above and below it
    for s, nm in ((1, "east"), (-1, "west")):
        B.add(f"bank {nm}", block(*mirror(s, W + .9, xe), bed - .8, .06, zu, zd, walked=True), "grass"); B.add(f"quay wall {nm}", block(*mirror(s, W, W + 1.0), bed - .8, .3, zu, zd), "concrete", "the walls that hold the banks" if s > 0 else None)
        B.add(f"quay rail {nm}", bars([[s * (W + .5), .25, z, s * (W + .5), 1.35, z] for z in range(int(zu) + 1, int(zd), 3) if not -1 < z < 9] + [[s * (W + .5), y, a, s * (W + .5), y, b] for y in (.8, 1.35) for a, b in ((zu + 1, -2), (11, zd - 2))], .07), "rail")
        B.add(f"road ramp {nm}", screen([(xe - .5, .0), (xe - .5, road - .02), (xe + 9, .08), (xe + 9, .0)][::s], 8.4, [at1(0, 0, 8.5) if s > 0 else at1(0, 0, .1, PI)], walked=True), "road")
    # the control house on the other bank
    hx = -(W + 8.5); B.add("control house", {"type": "enclosure", "plan": {"rect": [8, 7]}, "thickness": .3, "height": 3.4, "glass": True, "at": [at1(hx, .1, -11)], "faces": {"0": [op(-2, 1.9, .9, 2.4, FLAT), op(1.6, 1.2, 0, 2.2, FLAT, glass=False)], "1": [op(0, 4.5, .9, 2.5, FLAT)], "2": [op(0, 5, .9, 2.5, FLAT)]}}, "house", "the house the gates are worked from")
    B.add("control floor", box(8, 7, .2, [at1(hx, -.05, -11)], walked=True), "concrete"); B.add("control roof", box(8.8, 7.8, .35, [at1(hx, 3.5, -11)]), "concrete"); B.add("control desk", box(4.0, .8, .95, [at1(hx, .15, -13.6)]), "gate")
    B.add("gauge boards", box(.1, .4, 6.5, [at1(s * (W - .04), -6.2, z) for s in (1, -1) for z in (-14, 24)]), "yellow", "the gauges the water's height is read from")
    B.water("river above", [[0, up, (zu + zg) / 2, 0]], kind="sheet", r=W, h=(zg - zu) / 2, run=[0, .4])
    B.water("river below", [[0, low, (zd + zg + 1) / 2, 0]], kind="sheet", r=W, h=(zd - zg - 1) / 2, run=[0, 1.0])
    B.water("under the gates", [[x, sill + l + .1, zg + .2, 0] for x, l in zip(mid, lift) if l > 1], kind="fall", w=wide - .2, h=1.2, out=3.0)
    B.write("A RIVER BARRAGE, as built across navigable and irrigating rivers since about 1900: not a wall like a dam but a row of gates, which hold the river at one height in dry months and are drawn up out of its way in the flood. "
            f"Five openings of 12 m between piers of concrete; the upper water (-z) stands {up - low:.1f} m over the lower. Every gate hangs on ropes from its winch on the walk above; two stand half open, one is just cracked, two are shut. Below them the basin with its teeth, and over the piers a road", [[-W - 1, zu, W + 1, zd]])


# ================================================================ THE STORM-SURGE BARRIER
def hood(w, L, h, tail):
    """the steel shell over a pier's machines: w wide, L long (z from 0 back to -L), a pointed vault that leaps up to h at its front and runs down to `tail` behind"""
    M = Mesh(); n = 9; rings = []
    for k in range(15):
        t = k / 14; z = -L * t; top = (tail + (h - tail) * (1 - t) ** 1.5) if t > .1 else h * (.9 + t) ; a = w / 2 * (1 - .35 * t ** 2)
        side = [(a * math.cos(u) ** .8, top * math.sin(u) ** .75) for u in [Q * j / n for j in range(n + 1)]]
        rings.append([(x, y, z) for x, y in side] + [(-x, y, z) for x, y in side[-2::-1]])
    return M.rings(rings)


@work
def surge_barrier():
    """a storm-surge barrier of the Thames type: gates that lie on the river's bed and turn up against the sea"""
    B = Work("surge-barrier", "Storm-surge barrier", "1982-today", "river mouths of north-west Europe",
             {"concrete": CONCRETE, "shell": PAINT("#c3c8cb", "#b2b8bc", "#d3d7d9", "#7f868a"), "gate": PAINT("#8f979b", "#80888c", "#a1a8ac", "#5b6266"), "yellow": PAINT("#d9a520", "#c79518", "#e6b636", "#8d6a14"), "house": {"pattern": "stone/plaster", "palette": "concrete-white"}, "ground": {"pattern": "materials/grass", "palette": "lawn"}, "water": {"color": "#5d6a5e", "accent": "#525f54", "pat": "plaster"}, "green": PAINT("#2f9a4a", "#28863f", "#39ad56", "#1b5f2c"), "red": PAINT("#c23a2c", "#a93125", "#d24a3a", "#7a231b")}, folder="harbour")
    main, side, pier, zp = 61.5, 31.5, 11.0, 32.5                            # the four openings' widths; a pier's width and half length
    px = [-main - pier, 0.0, main + pier]; out = px[2] + pier / 2 + side; X = out + 34; Z = 62
    top, deck = 6.5, 5.2                                                     # the piers' top, the embankment's
    # the river and its banks: water between embankment walls
    B.add("water", block(-out, out, -3, 0, -Z, Z), "water", "the tidal river, the sea at +z"); B.ground_first.append("water")
    for s, nm in ((1, "east"), (-1, "west")):
        B.add(f"bank {nm}", screen([(out + 1.2, -3), (out + 1.2, deck), (out + 20, deck), (X + 6, 0), (X + 6, -3)][::s] if s > 0 else [(-out - 1.2, -3), (-X - 6, -3), (-X - 6, 0), (-out - 20, deck), (-out - 1.2, deck)], 2 * Z, [at1(0, 0, Z)], walked=True), "ground", "the raised banks the barrier joins on to" if s > 0 else None)
        B.add(f"bank wall {nm}", block(*mirror(s, out, out + 1.3), -3, deck + 1.1, -Z, Z), "concrete")
        B.add(f"abutment {nm}", block(*mirror(s, out - .05, out + 9), -3, top, -zp + 8, zp - 8), "concrete")
    hull = lambda w, l, n: [(-w / 2, -l + n), (-w / 2 * .55, -l + n * .35), (0, -l), (w / 2 * .55, -l + n * .35), (w / 2, -l + n), (w / 2, l - n), (w / 2 * .55, l - n * .35), (0, l), (-w / 2 * .55, l - n * .35), (-w / 2, l - n)][::-1]
    B.add("piers", prism(hull(pier, zp, 9), top + 3, [at1(x, -3, 0) for x in px]), "concrete", "THE PIERS, shaped like boats, founded in the chalk 15 m and more under the river"); B.add("pier fenders", prism(hull(pier + .9, zp + .6, 9.3), 1.0, [at1(x, 1.6, 0) for x in px]), "timber")
    # the gates: a leaf like a slice of a drum between two great discs; up, it stands against the sea, down, it lies in its sill and ships pass over
    yc, R = -4.6, 12.0; disc = [(R * math.cos(t), yc + R * math.sin(t)) for t in [PI * k / 30 for k in range(31)]]; rim = [q for q in disc if q[1] > -2.5]; rim = [(rim[0][0], -2.5), *rim, (rim[-1][0], -2.5)]
    faces = [(s * (pier / 2 + .06), x) for x in px for s in (1, -1)] + [(-s * .06, s * out) for s in (1, -1)]
    B.add("gate discs", screen(rim, .9, [at1(x + o + (.9 if o > 0 else 0), 0, 0, Q) for o, x in faces]), "gate", "THE DISCS the gates turn with, 24 m across, more than half of each under water")
    B.add("disc hubs", {"type": "column", "radius": 1.0, "height": .5, "sides": 16, "at": [[r4(x + o * 1.6 if abs(o) < 1 else x + math.copysign(pier / 2 + 1.0, o)), 3.0, 0, 0] for o, x in faces]}, "gate")
    spans = [(px[0] + pier / 2, px[1] - pier / 2), (px[1] + pier / 2, px[2] - pier / 2), (px[2] + pier / 2, out), (-out, px[0] - pier / 2)]
    leaf = [(R * .97 * math.cos(t), yc + R * .97 * math.sin(t)) for t in [-.1 + 1.13 * k / 12 for k in range(13)]]; leaf = [q for q in leaf if q[1] > -2.6]
    for i, nm in ((0, "main"), (3, "side")):
        a, b = spans[i]; B.add(f"raised gate {nm}", along([(leaf[0][0], -2.8), *leaf, (4.6, leaf[-1][1]), (4.6, -2.8)], (a + .95, b - .95)), "gate", "a GATE raised against a storm tide, 20 m from its foot to its crest" if i == 0 else None)
        B.add(f"gate ribs {nm}", box(.3, 1.2, 7.2, [at1(a + .95 + (b - a - 1.9) * (k + .5) / round((b - a) / 6), -2.0, 4.1) for k in range(round((b - a) / 6))]), "gate")
    # on each pier: the great shell and the small one over the machines, the yellow beams that turn the gates
    B.add("great shells", {**hood(8.6, 25, 17.0, 3.2).part(), "at": [at1(x, top - .03, 27.0) for x in px]}, "shell", "THE SHELLS of steel over the machines, bright as sails: the barrier's sign from far off")
    B.add("small shells", {**hood(7.0, 13, 8.5, 2.4).part(), "at": [at1(x, top - .03, -27.0, PI) for x in px]}, "shell")
    B.add("abutment shells", {**hood(7.4, 18, 11.0, 2.6).part(), "at": [at1(s * (out + 4.6), top - .03, 12.0) for s in (1, -1)]}, "shell")
    arms = [(x + d, 1) for x in px for d in (-3.0, 3.0)]
    B.add("rocking beams", screen([(-3.2, 0), (3.6, 0), (5.0, 2.6), (1.4, 4.2), (-2.0, 3.4)], .7, [at1(x + .35, top - .05, -5.5, Q) for x, _ in arms]), "yellow", "the rocking beams, moved by oil under pressure: they take the discs round"); B.add("rams", bars([[x, top + .6, -12.0, x, top + 2.6, -7.3] for x, _ in arms], .6, .6), "yellow"); B.add("ram feet", box(1.4, 1.6, 1.2, [at1(x, top - .05, -12.4) for x, _ in arms]), "yellow")
    for nm, d in (("east", 5.1), ("west", -5.1)): B.add(f"pier rail {nm}", bars([[x + d, top - .05, z, x + d, top + 1.1, z] for x in px for z in range(-22, 23, 4)] + [[x + d, top + h, -22, x + d, top + h, 22] for x in px for h in (.55, 1.1)], .07), "rail")
    # the lights that tell a ship which opening is free, the jetties by the piers
    B.add("signal masts", box(.25, .25, 5.55, [at1(x, top - .05, s * 29.5) for x in px for s in (1, -1)]), "lamp")
    for i, c in ((1, "green"), (0, "red")):
        B.add(f"signals {c}", box(2.2, .25, .9, [at1(px[i], top + 4.4, s * 29.62) for s in (1, -1)]), c, "green arrows where ships may pass, red crosses where a gate is up" if i else None)
    # the control tower on the bank
    cx = -(out + 12); B.add("control tower", box(7, 7, 15, [at1(cx, deck - .1, -18)]), "house", "the CONTROL TOWER"); B.add("control glass", box(7.8, 7.8, 2.6, [at1(cx, deck + 14.9, -18)]), "glass"); B.add("control roof", box(8.6, 8.6, .6, [at1(cx, deck + 17.5, -18)]), "house")
    B.add("control wing", box(14, 9, 4.4, [at1(cx + .5, deck - .1, -29.9)]), "house"); B.add("control wing glass", box(12, 9.06, 1.3, [at1(cx + .5, deck + 1.5, -29.9)]), "glass"); B.add("control wing roof", box(14.6, 9.6, .35, [at1(cx + .5, deck + 4.28, -29.9)]), "concrete")
    B.write(f"A STORM-SURGE BARRIER of the Thames type (London, 1982), {2 * out:.0f} m of river shut by four rising gates, two of 61.5 m for ships and two of 31.5 (the real one has ten openings and is 520 m long). Each gate is a slice of a steel drum hung between two discs: it lies in a hollow sill on the bed, so that "
            "ships sail over it, and is turned up through a quarter circle when the sea (+z) runs high; turned further it comes out of the water for repair. Two gates stand raised, two lie down, the green lights over the free openings. On the piers the machines, under shells of steel", category="Harbour")


# ================================================================ THE OPEN-PIT MINE
@work
def open_pit_mine():
    """an open pit, its benches and the haul road winding down to the floor"""
    B = Work("open-pit-mine", "Open-pit mine", "1905-today", "Anywhere",
             {"soil": {"pattern": "stone/sand", "palette": ["#a5764a", "#93673f", "#b6875a", "#6f4c2e"]}, "rock 1": {"pattern": "stone/rock face", "moss": False, "palette": ["#b08f6a", "#9a7b59", "#7d6347", "#c3a37e"]}, "rock 2": {"pattern": "stone/rock face", "moss": False, "palette": ["#9a8f86", "#857b73", "#665e58", "#ada39a"]}, "rock 3": {"pattern": "stone/rock face", "moss": False, "palette": ["#7c8478", "#697166", "#4f564d", "#8f978a"]},
              "ore": {"pattern": "stone/rock face", "moss": False, "palette": ["#5f7468", "#4e6257", "#3a4b43", "#739081"]}, "road": {"pattern": "stone/sand", "palette": ["#9b8b76", "#8a7b67", "#ab9b86", "#6d604f"]}, "steppe": {"pattern": "materials/grass", "palette": "yanshan-scrub"}, "rubble ore": {"pattern": "stone/rubble", "palette": ["#5f7468", "#4e6257", "#739081", "#3a4b43"]}})
    a, b, D, wr, bench, nb = 104.0, 82.0, 40.0, 12.0, 5.0, 4; cot = 1 / math.tan(math.radians(66)); n = 144; h = D / nb
    X, Z = 130.0, 108.0
    E = []                                                                  # the rim's points with their normals outward, evenly along it
    fine = [2 * PI * k / 7200 for k in range(7201)]; S = [0.0]
    for u, v in zip(fine, fine[1:]): S.append(S[-1] + math.dist((a * math.cos(u), b * math.sin(u)), (a * math.cos(v), b * math.sin(v))))
    j = 0
    for k in range(n + 1):
        while j < 7200 and S[j] < S[-1] * k / n: j += 1
        t = fine[j]; nx, nz = math.cos(t) / a, math.sin(t) / b; m = math.hypot(nx, nz); E.append((a * math.cos(t), b * math.sin(t), nx / m, nz / m))
    at_ = lambda k, d, y: (E[k][0] - E[k][2] * d, y, E[k][1] - E[k][3] * d)
    # across the pit's side, from the rim in: a face, a bench, a face ... and the road, one turn from the rim to the floor
    def side(k):
        """the band of each bench at station k: its points [(in from the rim, height)], the road's two among them wherever it runs"""
        yr, d, out = -D * k / n, -wr * (1 - k / n), []
        for i in range(nb):
            y0, y1 = -h * i, -h * (i + 1); y = min(y0, max(y1, yr)); here = (y0 >= yr > y1) or (i == nb - 1 and yr <= y1) or (i == 0 and k == 0)
            P = [(d, y0)]; d += (y0 - y) * cot; P.append((d, y)); d += wr if here else 0; P.append((d, y)); d += (y - y1) * cot; P.append((d, y1))
            if i < nb - 1: d += bench; P.append((d, y1))
            out.append(P)
        return out
    sides = [side(k) for k in range(n + 1)]
    def skin(rows):
        V = [r4(c) for row in rows for p in row for c in p]; m = len(rows[0]); F = []
        for i in range(len(rows) - 1):
            for q in range(m - 1):
                u, v, w, x = i * m + q, (i + 1) * m + q, (i + 1) * m + q + 1, i * m + q + 1
                P = [rows[i][q], rows[i + 1][q], rows[i + 1][q + 1], rows[i][q + 1]]
                if math.dist(P[0], P[1]) > 1e-4 and math.dist(P[1], P[2]) > 1e-4: F += [u, w, v]
                if math.dist(P[0], P[3]) > 1e-4: F += [u, x, w]
        return {"type": "mesh", "verts": V, "faces": F, "walked": True}
    for i, m in enumerate(("rock 1", "rock 2", "rock 3", "ore")):
        B.add(f"bench {i + 1}", skin([[at_(k, d, y) for d, y in sides[k][i]] for k in range(n + 1)]), m, "THE BENCHES, steps 10 m high, blasted and dug off one after another as the pit goes down; the haul road, 12 m wide, winds once round from the rim to the floor" if not i else "the ore body, which the pit was dug to reach" if i == 3 else None)
    edge = [at_(k, sides[k][-1][-1][0], -D) for k in range(n + 1)]; mid = (edge[0][0] + edge[n // 2][0]) / 2, (edge[n // 4][2] + edge[3 * n // 4][2]) / 2
    fan = [(mid[0], -D, mid[1]), *edge]
    B.add("floor", {"type": "mesh", "verts": [r4(c) for p in fan for c in p], "faces": [i for k in range(1, n + 1) for i in (0, k + 1, k)] + [0, 1, n + 1], "walked": True}, "ore", "THE FLOOR, 40 m down")
    # the ground round the rim, out to a square edge
    rim = [at_(k, sides[k][0][0][0], 0) for k in range(n + 1)]
    far = lambda p: (lambda q: (p[0] * q, 0, p[2] * q))(min(X / max(1e-6, abs(p[0])), Z / max(1e-6, abs(p[2]))))
    V = [r4(c) for p in rim for c in p] + [r4(c) for p in rim for c in far(p)]; F = []
    for k in range(n):
        F += [k, k + 1, n + 2 + k, k, n + 2 + k, n + 1 + k]
        p, q = far(rim[k]), far(rim[k + 1])
        if abs(p[0] - q[0]) > 1e-3 and abs(p[2] - q[2]) > 1e-3: V += [math.copysign(X, p[0]), 0, math.copysign(Z, p[2])]; F += [n + 1 + k, n + 2 + k, len(V) // 3 - 1]
    for o in (-1, 1):                                                       # (its outer edge turned down into the ground, closing it against the land beyond)
        for p, q in (((o * X, -Z), (o * X, Z)), ((-X, o * Z), (X, o * Z))):
            V += [v for u in (p, q) for y in (0, -.6) for v in (u[0], y, u[1])]; k = len(V) // 3 - 4; F += [k, k + 2, k + 1, k + 1, k + 2, k + 3, k, k + 1, k + 2, k + 1, k + 3, k + 2]
    B.add("rim", {"type": "mesh", "verts": V, "faces": F, "walked": True}, "steppe", "the ground round the pit")
    # the road's own surface, and the bank along its edge that stops a truck
    lane = lambda k, d, up: at_(k, [q for P in sides[k] for q in P if abs(q[1] + D * k / n) < 1e-6][0][0] + d, -D * k / n + up)
    ks = range(1, n)
    def strip(d0, d1, up): return skin([[lane(k, d0, up), lane(k, d1, up)] for k in ks])
    B.add("haul road", strip(.3, wr - 1.6, .06), "road", "the haul road, one metre down in ten")
    B.add("windrow", skin([[lane(k, wr - 1.9, .0), lane(k, wr - 1.05, .95), lane(k, wr - .15, .0)] for k in ks]), "rock 2", "the bank of rubble along the road's edge, as high as half a wheel")
    B.add("road head", block(X - 24.5, X - 14.3, -.3, .05, -Z + 2, 0), "road"); B.D.parts["road head"]["walked"] = True; B.D.parts["road head"].pop("flatRoof", None)
    # the work on the floor and the benches
    fx, fz = mid; y = -D
    heap = lambda r, t: {"type": "loft", "axis": "y", "sides": 12, "sections": [{"s": -.3, "u": 0, "v": 0, "a": r, "b": r4(r * .8), "n": 2}, {"s": r4(t * .6), "u": .2, "v": 0, "a": r4(r * .5), "b": r4(r * .42), "n": 2}, {"s": t, "u": .3, "v": 0, "a": .3, "b": .25, "n": 2}]}
    B.add("blasted ore", {**heap(7.5, 4.2), "at": [at1(fx - 32, y, fz + 4, .4), at1(fx - 24, y, fz + 9, 1.9)]}, "rubble ore", "ore lying where the last blast threw it"); B.add("bench rubble", {**heap(3.0, 1.9), "at": [at1(*at_(k, sides[k][i][-1][0] - 2.9, -h * (i + 1)), .7 * k) for k, i in ((20, 1), (100, 0), (118, 1), (66, 0))]}, "rock 2")
    B.item("excavator", "modern/machines/excavator", [[fx - 20, y + .02, fz + 1, PI]], "the excavator that loads"); B.item("haul truck", "modern/machines/haul-truck", [[fx - 13.0, y + .02, fz + 8.5, 2.6]]); B.item("bulldozer", "modern/machines/bulldozer", [[fx + 12, y + .02, fz - 9, .6]])
    k = 52; p, q = lane(k, 4.2, .1), lane(k + 1, 4.2, .1); B.item("haul truck on the road", "modern/machines/haul-truck", [[*map(r4, p), r4(math.atan2(-(q[2] - p[2]), q[0] - p[0]) + PI)]], "one on its way up")
    B.water("sump water", [[r4(fx + 30), y + .08, r4(fz + 2), 0]], kind="sheet", r=8, h=6)
    B.write(f"AN OPEN-PIT MINE, as copper and iron have been dug since the first great pits of about 1905 (a small one: {2 * a:.0f} by {2 * b:.0f} m and {D:.0f} m deep; the largest are four kilometres across and a thousand metres deep). The sides go down in benches 10 m high, steep faces and narrow steps, for the rock would "
            "not stand in one wall; the rock changes as one goes down, from the brown weathered top to the grey-green ore. One haul road winds round the pit from the rim to the floor, where the excavator loads what the last blast broke", [[-X, -Z, X, Z]])


# ================================================================ THE GRAPE-DRYING HOUSE
@work
def chunche():
    """a chunche: a house of mud brick all holes, where the wind dries grapes in the shade"""
    B = Work("chunche", "Chunche, a grape-drying house", "1750-today", "Turfan, Xinjiang", {"mud": {"pattern": "stone/brick", "palette": ["#a88e6a", "#c4a67c", "#b3956c", "#d0b48b"]}, "clay": {"pattern": "stone/plaster", "palette": ["#c0a47c", "#b3976f", "#cdb18a", "#94795a"]}, "earth": {"pattern": "stone/sand", "palette": ["#b99a72", "#a88a64", "#c9ab83", "#8d7250"]},
                                                                                                        "poplar": {"pattern": "timber/wood", "palette": "ash"}, "reed": {"pattern": "roofs/thatch", "palette": "thatch"}, "grapes": PAINT("#8fa04c", "#7c8d3e", "#a5b35f", "#5f6c2d"), "raisins": PAINT("#6f7a35", "#8a7a3a", "#7d6a34", "#4f4a22")})
    L, W, H, t, foot, post = 12.0, 4.4, 4.1, .28, .75, .42                  # the house outside, its walls' thickness, the solid foot, the piers between the lattices
    y0 = .15; lat = H - foot - .45; n = 5; bay = (L - post) / n - post
    def lattice(w):
        """a panel of mud bricks laid with gaps, each course's holes over the bricks of the last but one: one mesh, its middle on x 0"""
        S = Solid(); S.add(-w / 2, w / 2, .06, .2, 0, lat); k = max(3, round(w / .36)); p = w / k; c, g = .17, .08; rows = int((lat - .1) / (c + g))
        for r in range(rows):
            for i in range(k + (r % 2) - 1 + (1 - r % 2)):
                x = -w / 2 + p * (i + (.5 if r % 2 == 0 else 0)); u, v = max(-w / 2 + .06, x - .11), min(w / 2 - .06, x + .11)
                if v - u > .08: S.cut(u, v, -.1, t + .1, .1 + (c + g) * r, .1 + (c + g) * r + c)
        return S.part()
    yl = y0 + foot; xs = [-L / 2 + post + bay / 2 + (bay + post) * k for k in range(n)]; end = (W - 3 * post) / 2
    B.add("ground", block(-L / 2 - 1.6, L / 2 + 3.2, -.2, y0, -W / 2 - 1.6, W / 2 + 1.6, walked=True), "earth", "the bare rise it stands on, where the wind is never still")
    for s, nm in ((1, "south"), (-1, "north")):
        B.add(f"foot {nm}", block(-L / 2, L / 2, y0 - .1, yl, *mirror(s, W / 2 - t, W / 2)), "mud"); B.add(f"head {nm}", block(-L / 2, L / 2, yl + lat, y0 + H, *mirror(s, W / 2 - t, W / 2)), "mud")
        B.add(f"piers {nm}", box(post, t + .06, lat + .1, [at1(-L / 2 + post / 2 + (bay + post) * k, yl - .05, s * (W / 2 - t / 2 + .0)) for k in range(n + 1)]), "mud")
    B.add("lattice", {**lattice(bay), "at": [at1(x, yl, W / 2 - t) for x in xs] + [at1(x, yl, -W / 2 + t, PI) for x in xs]}, "clay", "THE WALLS, mud bricks laid with a gap between each and the next: the hot wind blows through, the sun stays out, and the grapes dry green")
    dw = 1.1; zi = W / 2 - t; e = zi - post
    B.add("back foot", block(-L / 2, -L / 2 + t, y0 - .1, yl, -zi, zi), "mud"); B.add("back head", block(-L / 2, -L / 2 + t, yl + lat, y0 + H, -zi, zi), "mud"); B.add("back pier", box(t + .06, post, lat + .1, [at1(-L / 2 + t / 2, yl - .05, 0)]), "mud")
    wb = zi - post / 2; B.add("back lattice", {**lattice(wb), "at": [at1(-L / 2 + t, yl, s * (post / 2 + wb / 2), -Q) for s in (1, -1)]}, "clay")
    wf = zi - dw / 2 - .12; B.add("front foot", box(t, zi - dw / 2, foot + .1, [at1(L / 2 - t / 2, y0 - .1, s * (zi + dw / 2) / 2) for s in (1, -1)]), "mud"); B.add("front head", block(L / 2 - t, L / 2, yl + lat, y0 + H, -zi, zi), "mud"); B.add("front lattice", {**lattice(wf), "at": [at1(L / 2 - t, yl, s * (zi - wf / 2), Q) for s in (1, -1)]}, "clay")
    dh = 2.05; B.add("door posts", box(t + .08, .12, lat + foot + .05, [at1(L / 2 - t / 2, y0 - .02, s * (dw / 2 + .06)) for s in (1, -1)]), "poplar"); B.add("door lintel", box(t + .1, dw + .24, .14, [at1(L / 2 - t / 2, y0 + dh, 0)]), "poplar"); B.add("over door", block(L / 2 - t, L / 2, y0 + dh + .12, yl + lat + .02, -dw / 2, dw / 2), "mud")
    B.add("door", box(.05, dw - .06, dh - .04, [at1(L / 2 + .08 + (dw / 2) * math.sin(.5), y0 + .02, -dw / 2 - (dw / 2) * math.cos(.5) + .02, -.5)]), "poplar", "the door, opened right back")
    # the roof: poplar poles, reed and mud
    B.last(["head south", "head north"])
    k = 13; B.add("roof poles", bars([[x, y0 + H + .04, -W / 2 - .35, x, y0 + H + .04, W / 2 + .35] for x in [-L / 2 + .3 + (L - .6) * i / (k - 1) for i in range(k)]], .13), "poplar", "the flat roof: poplar poles, reed, a hand of mud"); B.add("roof reed", box(L + .2, W + .3, .08, [at1(0, y0 + H + .1, 0)]), "reed"); B.add("roof mud", box(L + .1, W + .2, .2, [at1(0, y0 + H + .17, 0)]), "clay")
    # inside: posts with pegs, the bunches hung on them from floor to ceiling
    hang = [(x, z) for x in [-L / 2 + 1.1 + 1.25 * i for i in range(8)] for z in (-1.05, 0, 1.05) if not (z == 0 and i_odd(x))]
    B.add("hanging poles", bars([[x, y0 - .02, z, x, y0 + H + .05, z] for x, z in hang], .07), "poplar", "the poles with their pegs")
    bunch = {"type": "loft", "axis": "y", "sides": 6, "sections": [{"s": -.3, "u": 0, "v": 0, "a": .03, "b": .03, "n": 2}, {"s": -.12, "u": 0, "v": 0, "a": .09, "b": .08, "n": 2}, {"s": 0, "u": 0, "v": 0, "a": .07, "b": .07, "n": 2}]}
    B.add("bunches", {**bunch, "at": [at1(x + .12 * math.cos(q * 2.1 + j), y0 + 3.7 - .36 * j, z + .12 * math.sin(q * 2.1 + j), q + j) for x, z in hang for j in range(8) for q in range(3)]}, "grapes", "THE GRAPES, seedless and green, hung for thirty or forty days")
    B.add("drying mat", box(2.2, 1.6, .04, [at1(L / 2 + 1.75, y0 - .005, 1.2)]), "reed"); B.add("raisins", {"type": "loft", "axis": "y", "sides": 12, "sections": [{"s": 0, "u": 0, "v": 0, "a": .8, "b": .55, "n": 2}, {"s": .12, "u": 0, "v": 0, "a": .5, "b": .35, "n": 2}, {"s": .2, "u": 0, "v": 0, "a": .1, "b": .08, "n": 2}], "at": [at1(L / 2 + 1.75, y0 + .03, 1.2)]}, "raisins", "raisins, shaken down and waiting to be sorted")
    B.item("baskets", "tools/basket", [[L / 2 + .9, y0, 1.95, 0], [L / 2 + 2.9, y0, .5, .8]])
    B.write("A CHUNCHE, the drying house of the vineyards round Turfan in Xinjiang: a long room of mud brick, 12 by 4.4 m, on a bare rise outside the village, its walls laid so that there is a hole beside every brick. The desert wind, hotter than 40 degrees, blows through and dries the grapes in the shade in thirty or forty days, "
            "so that the raisins stay green. Poles stand in rows inside, hung with bunches from top to bottom; the roof is flat, of poplar, reed and mud, for it hardly ever rains. Sizes estimated")


def i_odd(x): return round((x + 4.9) / 1.25) % 2 == 1                     # (every other pole of the middle row left out: the way in)


# ================================================================ THE UNDERGROUND STATION
def annex(B, name, x, z, yaw, without=()):
    """another work of the village set into this one: its parts by their own names under `name`, each in the material its finish gives it, its digging with it"""
    doc, fin = (json.load(open(os.path.join(ROOT, "assets", p, f"{name}.json"))) for p in ("architecture/village", "finishes"))
    rule = {n: {k: v for k, v in r.items() if k not in ("parts", "surface")} for r in fin["rules"] for n in r.get("parts", []) if "surface" not in r}
    with B.frame(x, z, yaw):
        for n in doc["build"]:
            if n in without: continue
            p = doc["parts"][n]; key = "annex " + json.dumps(rule[n], sort_keys=True); B.mats.setdefault(key, rule[n]); B.add(f"{name} {n}", {k: v for k, v in p.items() if k != "_about"}, key, p.get("_about"))
    return doc["site"]["dig"]


@work
def metro_station():
    """an underground station: the street's entrance, the booking hall, the platform between its two tracks"""
    B = Work("metro-station", "Underground station", "1930-today", "the great cities",
             {"tile": {"pattern": "stone/brick", "palette": "bridge-white"}, "band": {"pattern": "stone/brick", "palette": "glazed-blue"}, "step": {"pattern": "stone/granite", "palette": "granite"}, "concrete": CONCRETE, "floor": {"pattern": "floors/terracotta", "palette": "granite"}, "light": {"color": "#fff6df", "accent": "#f6ead0", "pat": "plaster"},
              "sign": {"pattern": "materials/paint", "palette": "prussian-blue"}, "yellow": PAINT("#e0b32a", "#d0a31f", "#ecc448", "#9a7714"), "ceiling": {"pattern": "stone/plaster", "palette": "plaster-white"}, "steel": "steel"})
    hall = -4.85; p = hall - 23 * .165; rail = p - 1.1; form = rail - .642   # the booking hall's floor (the entrance's passage), the platform, the rail's top, the formation
    half, tz, wz = 4.0, 5.5, 7.9                                             # the platform's half width, the tracks' middle, the walls
    x0, xs, x1, xt = -32.0, 16.0, 32.0, 36.0                                 # the platform hall's end, the booking hall's edge over the stairs, its end wall, the tunnels' ends
    low, high, lid = p + 4.4, hall + 3.1, -.35                               # the platform's ceiling, the booking hall's; the roof's top, under the street
    xl = 7.0                                                                 # (where the ceiling steps up over the stairs)
    B.add("base", block(x0 - 4, xt, form - .5, form, -wz - .5, wz + .5), "concrete", "the floor of the cut the station was built in")
    for s, nm in ((1, "south"), (-1, "north")):
        z = mirror(s, wz, wz + .5)
        B.add(f"wall {nm}", block(x0 - 4, xt, form - .1, low + .02, *z), "tile", "THE PLATFORM'S TUNNEL, lined with white tiles" if s > 0 else None); B.add(f"wall {nm} over", block(xl - .3, x1, low, high + .02, *z), "tile")
        B.add(f"wall band {nm}", block(x0, xt - 2.2, p + 2.0, p + 2.5, *mirror(s, wz - .03, wz + .1)), "band")
        for i, x in enumerate((-22, -6, 10)):
            B.add(f"name board {nm} {i + 1}", box(4.2, .08, .9, [at1(x, p + 1.0, s * (wz - .03))]), "sign")
            with B.frame(x, s * (wz - .08), PI if s > 0 else 0): B.add(f"name {nm} {i + 1}", raised("CENTRAL", .42, p + 1.24, 0, 3.2, depth=.04), "white")
    # the platform, an island between the tracks, its edge marked
    B.add("platform", block(x0 + 1, x1 - 2, form - .05, p, -half, half, walked=True), "floor", "THE PLATFORM, 61 m long and 8 m wide, an island between its two tracks, level with the trains' floors")
    B.add("platform edge", box(x1 - x0 - 3, .5, .06, [at1((x0 + x1 - 1) / 2, p - .03, s * (half - .2)) for s in (1, -1)], walked=True), "step"); B.add("platform line", box(x1 - x0 - 3, .14, .02, [at1((x0 + x1 - 1) / 2, p + .025, s * (half - .62)) for s in (1, -1)]), "yellow", "the line to stand behind")
    B.item("track", "modern/infra/track-straight", [[x, form, s * tz, 0] for s in (1, -1) for x in range(-30, 40, 10) if x < 36 - 4.9], "the two tracks, standard gauge"); B.add("third rails", box(xt - x0 + 3, .09, .12, [at1((x0 - 4 + xt) / 2, rail + .02, s * (tz + 1.25)) for s in (1, -1)]), "steel2", "the third rail, which carries the current"); B.add("third rail feet", box(.2, .2, rail - form - .2, [at1(x, form + .24, s * (tz + 1.25)) for s in (1, -1) for x in range(-34, 36, 5)]), "white")
    B.item("train", "modern/rail/metro-car", [[x, rail, -tz, 0] for x in (-21.5, -3.1, 15.3)], "a train of three cars standing at the platform")
    # the tunnels go on at both ends into the dark
    under = hall - .38                                                      # (at the hall's end the tunnels run under its floor and the passage)
    bore = [(tz - 2.35, form - .1), (tz - 2.35, p + 1.6), (tz - 1.9, p + 2.6), (tz - .9, p + 3.05), (tz + .9, p + 3.05), (tz + 1.9, p + 2.6), (tz + 2.35, p + 1.6), (tz + 2.35, form - .1)]
    for nm, x, y, e in (("west", x0 - .2, low + .1, x0 - 3.8), ("east", x1 + .3, under, xt - .15)):
        B.add(f"tunnel mouths {nm}", screen([(-wz - .1, form - .1), (-wz - .1, y), (wz + .1, y), (wz + .1, form - .1)] + bore[::-1] + [(-z, h) for z, h in bore], .5, [at1(x, 0, 0, Q)]), "concrete", "the mouths of the running tunnels" if x < 0 else None)
        B.add(f"tunnel end {nm}", box(.3, 2 * wz, y - form, [at1(e, form, 0)]), "dark")
    B.add("tunnel roof", block(x1 + .05, xt, under - .02, hall - .2, -wz - .5, wz + .5), "concrete")
    for nm, x, y in (("west", x0 + .6, low), ("east", x1 - 1.4, hall - .2)): B.add(f"pier between {nm}", box(1.0, 2 * (tz - 2.35), y - p + .05, [at1(x, p - .05, 0)]), "tile")
    # the ceilings and the columns
    B.add("platform ceiling", block(x0 - 4, xl, low, low + .5, -wz - .5, wz + .5), "ceiling"); B.add("ceiling step", block(xl - .3, xl + .1, low + .02, high + .5, -wz, wz), "tile")
    B.add("hall ceiling", block(xl - .3, x1 + .4, high, lid, -wz - .5, wz + .5), "ceiling"); cx = [-27, -21, -15, -9, -3, 3]
    col = lambda y, h: {"type": "column", "radius": .36, "height": h, "sides": 20, "at": [at1(x, y, s * 2.1) for x in cx for s in (1, -1)]}
    B.add("columns", col(p - .02, low - p + .04), "tile", "the columns that hold up the street"); B.add("column feet", {**col(p - .01, .3), "radius": .42}, "band"); B.add("column heads", box(1.3, 1.1, .35, [at1(x, low - .33, s * 2.1) for x in cx for s in (1, -1)]), "ceiling")
    B.add("beams", box(x0 * -1 + xl - 1, .6, .3, [at1((x0 + xl) / 2 - .4, low - .28, s * 2.1) for s in (1, -1)]), "ceiling")
    # the stairs up to the booking hall, the hall over the tracks
    run, n = .3, 23; foot = xs - n * run; B.add("stairs", {"type": "flight", "width": 3.0, "run": run, "rise": .165, "base": p, "top": hall, "landing": 0, "railing": False, "at": [at1(foot, 0, 1.5, 0)]}, "step", "the stairs up to the booking hall")
    B.add("stair walls", screen([(foot + .6, p - .02), (foot + .6, p + .9), (xs, hall + .92), (xs + .1, hall + .92), (xs + .1, p - .02)], .25, [at1(0, 0, 1.75), at1(0, 0, -1.5)]), "tile")
    B.add("handrails", bars([[foot + .5, p + 1.15, z, xs + .2, hall + 1.1, z] for z in (1.42, -1.42)], .05), "steel"); B.add("handrail brackets", bars([[x, p + 1.15 + (x - foot - .5) * .55, s * 1.42, x, p + 1.15 + (x - foot - .5) * .55 - .06, s * 1.6] for x in (foot + 1.2, foot + 3.5, xs - .7) for s in (1, -1)], .05), "steel")
    B.add("hall floor", block(xs, x1 + .05, hall - .4, hall, -wz - .05, wz + .05, walked=True), "floor", "THE BOOKING HALL, over the tracks, its edge open on the stairs"); B.add("hall edge", box(.3, wz - 1.75, 1.0, [at1(xs + .15, hall - .02, s * (wz + 1.75) / 2) for s in (1, -1)]), "tile"); B.add("hall edge coping", box(.4, wz - 1.75, .1, [at1(xs + .15, hall + .97, s * (wz + 1.75) / 2) for s in (1, -1)]), "step")
    B.add("hall posts", box(.5, .5, high - p + .05, [at1(xs + .6, p - .02, s * 3.4) for s in (1, -1)]), "tile"); B.add("hall posts 2", box(.5, .5, hall - .35 - p, [at1(25.5, p - .02, s * 2.6) for s in (1, -1)]), "tile")
    B.add("hall end", {"type": "wall", "width": 2 * wz, "height": r4(high - hall + .05), "thickness": .4, "glass": False, "openings": [op(wz, 3.0, 0, 2.7, FLAT)], "at": [at1(x1, hall, 0, Q)]}, "tile")
    gates = [-3.4 + 1.14 * k for k in range(7)]
    B.add("ticket gates", box(1.5, .22, 1.0, [at1(23, hall - .02, z) for z in gates]), "steel", "the ticket gates"); B.add("gate lights", box(.16, .16, .05, [at1(23.6, hall + .97, z) for z in gates]), "green"); B.add("gate barriers", bars([[23, hall + y, s * a, 23, hall + y, s * (wz - .1)] for s, a in ((1, 3.44), (-1, 3.4)) for y in (.5, 1.0)] + [[23, hall - .02, s * z, 23, hall + 1.0, s * z] for s in (1, -1) for z in (4.5, 5.7, 6.9)], .05), "steel"); B.mats["green"] = PAINT("#37b24d", "#2f9a42", "#45c45c", "#1f6b2d")
    B.item("ticket machines", "modern/infra/ticket-machine", [[x, hall, wz - .45, PI] for x in (26.5, 28.0, 29.5)]); B.add("ticket office", box(5.0, 1.9, 2.5, [at1(28.3, hall - .02, -wz + .95)]), "band", "the ticket office"); B.add("ticket windows", box(1.1, .06, 1.0, [at1(x, hall + 1.1, -wz + 1.9) for x in (27.0, 29.6)]), "glass"); B.add("ticket sills", box(1.3, .3, .06, [at1(x, hall + 1.03, -wz + 2.0) for x in (27.0, 29.6)]), "steel")
    B.add("line map", box(2.6, .06, 1.5, [at1(19.5, hall + .9, -wz + .03)]), "sign", "the map of the lines"); B.add("line map face", box(2.4, .03, 1.3, [at1(19.5, hall + 1.0, -wz + .07)]), "white")
    for c, dx, dy in (("red", -.3, .5), ("green", .1, .75), ("yellow", .2, .35)): B.add(f"line map {c}", box(1.5, .02, .05, [at1(19.5 + dx * .5, hall + 1.0 + dy, -wz + .09)]), c)
    # light, seats and signs
    B.add("platform lights", box(1.4, .2, .08, [at1(x, low - .07, s * (half - .9)) for x in range(-29, 6, 3) for s in (1, -1)]), "light"); B.add("hall lights", box(1.4, .2, .08, [at1(x, high - .07, z) for x in (10, 13, 18, 21, 24, 27, 30) for z in (-5, 0, 5)]), "light")
    B.item("benches", "modern/infra/bench", [[x, p, 0, Q] for x in (-24, -12, 0)])
    hang = [(-18, 0), (-6, 0)]; B.add("hanging signs", box(.12, 3.0, .5, [at1(x, low - 1.35, z) for x, z in hang]), "sign"); B.add("sign rods", bars([[x, low - .9, z + d, x, low + .02, z + d] for x, z in hang for d in (-1.3, 1.3)], .04), "steel")
    for i, (x, z) in enumerate(hang):
        for k, (d, yaw) in enumerate(((.07, Q), (-.07, -Q))):
            with B.frame(x + d, z, yaw): B.add(f"way out {2 * i + k + 1}", raised("WAY OUT", .22, low - 1.21, 0, 2.2, depth=.03), "white")
    dig = annex(B, "metro-entrance", x1 + 15.0 + .05, 0, 0, without=("passage end", "shutter"))
    B.write("AN UNDERGROUND STATION dug from above under a street: the stairs and the lit sign of the metro entrance (architecture/village/metro-entrance, here with its shutter up), the booking hall 4.9 m down with its gates, machines and ticket office, and by another stair, 8.6 m under the street, the platform: an island 61 m long between "
            "two tracks of standard gauge, with room for a train of three cars, one of which stands there. White tiles with a blue band, so that it is light and can be washed. The running tunnels go on at both ends and stop in the dark", [[x1 + 15.05 + d[0], d[1], x1 + 15.05 + d[2], d[3]] for d in dig])


if __name__ == "__main__":
    ensure_setup()
    for k, fn in WORKS.items():
        if not sys.argv[1:] or any(a in k for a in sys.argv[1:]): fn()
