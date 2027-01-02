# WORKS OF THE ENGINEER IN EARTH, WATER AND STONE: a canal lock, a sea dike with its sluice, a gravity dam, a graving dock, a tunnel's
# portal, a metro's entrance, salt pans and a qanat, each a whole `asm` document with its finish.
#     python3 code/tools/archgen/waterworks.py            # all of them
#     python3 code/tools/archgen/waterworks.py lock dam   # those whose name holds a word
# Built on bridges.py's Bridge (each part added with its MATERIAL, the finish written from that). FRAME: y 0 the ground round the work, what
# lies below it opened by `site.dig`; x along the canal, the dike, the dam's crest or the dock. Most of it is one section drawn along x
# (`along`: a profile of (z, y)) or along z (`through`: a profile of (x, y)).
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import FLAT, op, r4, tiles
from lettering import raised
from monument import heightfield, lines
from bridges import Bridge, arch_curve, at1, bars, box, ensure_setup, prism, railing, round_profile, screen, site, sweep

Q = math.pi / 2
GRASS = {"pattern": "materials/grass", "palette": "lawn"}
WORKS = {}


def work(fn): WORKS[fn.__name__.replace("_", "-")] = fn; return fn


def along(profile, *spans):
    """a section [(z, y), ...] drawn along x over each span (x0, x1); the spans of one part are equally long"""
    x0, x1 = spans[0]
    return screen([(-z, y) for z, y in profile], x1 - x0, [at1(b, 0, 0, Q) for _, b in spans])


def through(profile, z0, z1, *more):
    """a section [(x, y), ...] drawn along z from z0 to z1 (`more`: the further ends z1 of copies)"""
    return screen(profile, z1 - z0, [at1(0, 0, z) for z in (z1, *more)])


def block(x0, x1, y0, y1, z0, z1, **kw): return box(x1 - x0, z1 - z0, y1 - y0, [at1((x0 + x1) / 2, y0, (z0 + z1) / 2)], **kw)
def mirrored(profile): return [(-z, y) for z, y in profile]


def turned(profile, sides, places):
    """a solid of revolution: the profile [(r, y), ...] round y, from its inner foot over its top to its outer one"""
    n = len(profile); V, F = [], []
    for i in range(sides):
        t = 2 * math.pi * i / sides; V += [r4(v) for r, y in profile for v in (r * math.cos(t), y, r * math.sin(t))]
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n; c, d = (a + n) % (sides * n), (b + n) % (sides * n); F += [a, d, b, a, c, d]
    return {"type": "mesh", "verts": V, "faces": F, "at": places}


class Work(Bridge):
    """a Bridge that stands in the village's catalogue: its ground, its water and the things on it"""
    def __init__(self, name, title, era, region, mats=None, folder="village"):
        super().__init__(f"{folder}/{name}", title, era, region, "", mats={"grass": GRASS, **(mats or {})})

    def slabs(self, name, rects, y, h, mat, about=None, **kw):
        for n in self.D.slabs(name, rects, y, h, about=about, walked=True, **kw): self.mat[n] = mat

    def water(self, name, places, **data): self.D.add(name, {"type": "marker", "role": "flow", "at": places, "data": data})
    def item(self, name, item, places, about=None, **kw): self.D.add(name, {"type": "item", "item": f"items/{item}", "solid": False, "at": places, **kw}, about)

    def write(self, about, dig=(), category="Village"):
        self.about = about + " (code/tools/archgen/waterworks.py)"
        super().write(category=category, by="waterworks.py", site={"origin": True, **({"dig": [list(d) for d in dig]} if dig else {})})


# ================================================================ THE CANAL LOCK
def lock_leaf(B, name, pivot, tip, y0, y1, deck=.95):
    """one leaf of a pair of mitre gates, from its heel post at `pivot` to its mitre post at `tip`: the rails and the planking, the balance
    beam over both posts and out over the bank, the plank to cross by, the paddle's rack and its gear"""
    (x, z), dx, dz = pivot, tip[0] - pivot[0], tip[1] - pivot[1]
    L, H = math.hypot(dx, dz), y1 - y0
    side = 1 if z > 0 else -1                       # (the planking is on the upper water's side, the crossing plank on the other)
    with B.frame(x, z, math.atan2(-dz, dx)):
        B.add(name + " posts", box(.28, .28, deck - y0 + .02, [at1(0, y0, 0), at1(L - .14, y0, 0)]), "timber")
        n = max(3, round(H / .75))
        B.add(name + " rails", box(L - .3, .2, .22, [at1(L / 2 - .07, y0 + (H - .22) * k / (n - 1), 0) for k in range(n)]), "timber")
        B.add(name + " planking", box(L - .3, .07, H, [at1(L / 2 - .07, y0, side * .12)]), "timber2")
        B.add(name + " beam", box(L + 3.9, .34, .36, [at1((L - 3.9) / 2, deck, 0)]), "beam", "the BALANCE BEAM: leaned on with the back, it swings the gate")
        B.add(name + " beam end", box(.5, .38, .4, [at1(-3.95, deck - .02, 0)]), "white")
        B.add(name + " plank", box(L - .2, .42, .06, [at1(L / 2, y1 - .05, side * -.3)], walked=True), "timber")
        B.add(name + " brackets", box(.1, .42, .3, [at1(d, y1 - .34, side * -.28) for d in (.3, L - .45)]), "iron")
        B.add(name + " handrail", bars([[d, y1, side * -.48, d, y1 + 1.0, side * -.48] for d in (.3, L - .3)] + [[.3, y1 + h, side * -.48, L - .3, y1 + h, side * -.48] for h in (.55, 1.0)], .045), "iron")
        B.add(name + " paddle gear", box(.2, .2, .34, [at1(L * .55, deck + .36, 0)]), "iron", "the PADDLE's gear: the rack wound up opens a hole low in the gate")
        B.add(name + " paddle rack", box(.06, .05, .95, [at1(L * .55 + .05, deck + .3, 0)]), "iron")
        B.add(name + " spindle", bars([[L * .55, deck + .55, 0, L * .55, deck + .55, side * -.24]], .05), "iron")


@work
def canal_lock():
    """a broad lock of the canal age, empty, its lower gates open to a barge"""
    B = Work("canal-lock", "Canal lock", "1770-today", "Europe and North America",
             {"brick": "munich-brick", "coping": {"pattern": "stone/granite", "palette": "pennant-sandstone"}, "beam": {"pattern": "materials/paint", "palette": "kwai-black"}, "iron": {"pattern": "materials/paint", "palette": "iron"}, "path": {"pattern": "stone/pebbles", "palette": "gravel"}})
    w, out, zn, zp = 2.15, 4.2, -8.0, 10.0                                  # the chamber's half width, the walls' backs, the work's two sides
    up, low, sill, bed = -.35, -2.6, -1.9, -4.1                              # the two waters, the upper canal's bed, the lower one's
    top, tail, leaf = -11.0, 11.5, 2.6                                       # the two pairs of hollow quoins, a gate's recess
    plan = [(-15, w), (top - leaf, w), (top - leaf, w + .4), (top, w + .4), (top, w), (tail - leaf, w), (tail - leaf, w + .4), (tail, w + .4), (tail, w), (15, w), (15, out), (-15, out)]
    for s, nm in ((1, "south"), (-1, "north")):
        pts = [(x, s * z) for x, z in plan][::s]; end = zp if s > 0 else -zn
        B.add(f"lock wall {nm}", prism(pts, 4.5, [at1(0, -4.6, 0)]), "brick", "THE CHAMBER, 4.3 m wide, its walls recessed where the gates fold back" if s > 0 else None)
        B.add(f"coping {nm}", prism(pts, .22, [at1(0, -.1, 0)], walked=True), "coping")
        B.add(f"bank {nm}", block(-15, 15, -4.6, .06, *sorted((s * out, s * end)), walked=True), "grass")
        B.add(f"return walls {nm}", box(.8, end - w, 4.5, [at1(x, -4.6, s * (w + end) / 2) for x in (-15.4, 15.4)]), "brick", "the walls that hold the banks at either end" if s > 0 else None)
        B.add(f"return coping {nm}", box(.9, end - w, .22, [at1(x, -.1, s * (w + end) / 2) for x in (-15.45, 15.45)], walked=True), "coping")
    B.add("upper floor", block(-15.8, -10.7, -4.6, sill, -w - .4, w + .4), "coping", "the floor above the top gates: its edge is the cill a boat must keep clear of")
    B.add("chamber floor", block(-10.7, 15.8, -4.6, bed, -w - .4, w + .4), "brick")
    B.add("upper canal", along([(zn, .06), (-5, .06), (-3.2, sill), (3.2, sill), (5, .06), (zp, .06), (zp, -2.4), (zn, -2.4)], (-26, -15.8)), "grass", "the UPPER POUND, brim-full")
    B.add("lower canal", along([(zn, .06), (-7.2, .06), (-3.4, low + .1), (-2.9, bed), (2.9, bed), (3.4, -2.1), (5.6, -2.1), (9, .06), (zp, .06), (zp, -4.6), (zn, -4.6)], (15.8, 30)), "grass", "the LOWER POUND in its cutting, the towpath beside it")
    B.add("towpaths", box(10.2, 1.6, .3, [at1(-20.9, -.2, 6.6)], walked=True), "path"); B.add("lower towpath", box(14.2, 1.7, .3, [at1(22.9, -2.36, 4.6)], walked=True), "path")
    n = 12; B.add("steps", {"type": "flight", "width": 1.3, "run": .3, "rise": .1817, "base": -2.1, "top": .12, "landing": 0, "railing": False, "at": [at1(15.8 + n * .3, 0, 4.0, math.pi)]}, "coping", "the steps down to the lower towpath")
    for s, nm in ((1, "south"), (-1, "north")):
        zq = s * (w + .18)
        lock_leaf(B, f"top gate {nm}", (top - .16, zq), (top - .92, s * .02), sill, .3)
        lock_leaf(B, f"tail gate {nm}", (tail - .16, zq), (tail - 2.5, zq), bed, .3)
    places = [at1(x, .12, s * 3.3) for x in (-7, 1.5, 7.5) for s in (1, -1)]
    B.add("bollards", {"type": "column", "radius": .13, "height": .5, "sides": 12, "at": places}, "iron", "the bollards a boat's rope is turned round as the water moves"); B.add("bollard heads", {"type": "column", "radius": .19, "height": .1, "sides": 12, "at": [[x, .62, z, 0] for x, _, z, _ in places]}, "iron")
    gear = [at1(top - 3.3, .12, s * 3.3) for s in (1, -1)]
    B.add("ground paddles", box(.3, .3, 1.1, gear), "beam", "the GROUND PADDLES: wound up, they let the upper water in through culverts under the walls"); B.add("ground paddle racks", box(.07, .05, .7, [[x, 1.2, z, a] for x, _, z, a in gear]), "iron")
    B.add("ground paddle heads", box(.34, .34, .07, [[x, 1.2, z, a] for x, _, z, a in gear]), "white")
    B.add("ladder", bars([[x, -3.6, 2.1, x, .5, 2.1] for x in (3.0, 3.4)] + [[3.0, -3.4 + .3 * k, 2.1, 3.4, -3.4 + .3 * k, 2.1] for k in range(12)], .04), "iron")
    B.water("water above", [[-20.5, up, 0, 0]], kind="sheet", r=5.5, h=4.66)
    B.water("water at the top gates", [[-13.2, up, 0, 0]], kind="basin", pts=[-1.8, 2.5, 2.05, 2.5, 1.35, 0, 2.05, -2.5, -1.8, -2.5])
    B.water("water in the lock", [[2.3, low, 0, 0]], kind="sheet", r=13.5, h=2.5); B.water("water below", [[22.9, low, 0, 0]], kind="sheet", r=7.1, h=3.6)
    B.water("leaks", [[top - .62, -.7, .0, Q], [top - .3, -1.1, 1.3, Q], [top - .3, -.9, -1.5, Q]], kind="fall", w=[.14, .3, .22], h=[1.9, 1.5, 1.7], out=[.9, .4, .5])
    B.item("barge", "ships/barge", [[1.0, low, 0, math.pi]], "a barge come in from below")
    B.write("A CANAL LOCK, the broad kind of the canal age (1770 on): a chamber of brick 4.3 m wide and 22 m between its gates, lifting a boat 2.25 m from the lower canal (+x) to the upper (-x). Each end is shut by a pair of mitre gates "
            "that meet at an angle pointing up the canal, so that the water itself holds them closed; they are swung by their balance beams, and the chamber is filled and emptied through paddles, sluices wound up by rack and pinion on the gates "
            "and beside them. It stands empty: the top gates hold the upper water and leak a little, the lower ones are folded back into their recesses", [[-26, zn, 30, zp]])


# ================================================================ THE SEA DIKE AND ITS SLUICE
@work
def dike_sluice():
    """a sea dike of grass with its foot in stone, a brick sluice of two openings through it"""
    B = Work("dike-sluice", "Sea dike with a sluice", "1550-today", "the Low Countries and the North Sea coast",
             {"grass": "carcassonne-grass", "brick": "hanse-brick", "basalt": {"pattern": "stone/rubble", "palette": "basalt"}, "coping": {"pattern": "stone/ashlar", "palette": "granite"}, "mud": {"pattern": "stone/plaster", "palette": "mud"}, "path": {"pattern": "floors/terracotta", "palette": "munich-brick"}, "gate": {"pattern": "timber/planks", "palette": "tarred"}})
    X, W, top, sea, drain, bed = 26, 4.9, 5.5, -.5, -1.0, -2.4                # half the length, the sluice's half width, the crest, the two waters, the bed
    zi, zo, edge = -17.0, 24.0, 30.0                                         # the inner toe, the outer one, the work's outer edge
    face = lambda z: top - (z - 2) * (top - bed) / (zo - 2) if z > 0 else top + (z + 2) * top / (-zi - 2)    # the dike's height at z
    spans = ((-X, -W), (W, X)); part = lambda a, b, lo=bed - .6: [(a, face(a)), (b, face(b)), (b, lo), (a, lo)]
    B.add("dike", along([(zi, 0), (-2, top), (2, top), (10, face(10)), (10, -3), (zi, -3)], *spans), "grass", "THE DIKE: clay under grass, steep to the land, long and low to the sea, so that a wave runs out on it")
    B.add("stone slope", along(part(10, zo), *spans), "basalt", "its foot under stone against the waves")
    B.add("foreshore", along([(zo, bed), (edge, bed), (edge, -3), (zo, -3)], (-X, X)), "mud")
    for i, h in enumerate((.5, .5, .5)): B.add(f"pile rows {i + 1}", box(.18, .18, 1.5, [at1(s * (W + 2 + 1.5 * k), face(19 + 2 * i) - 1.0, 19 + 2 * i) for s in (1, -1) for k in range(13)]), "gate", "rows of oak piles that break the waves" if not i else None)
    B.add("crest road", box(2 * X, 2.6, .2, [at1(0, top - .1, 0)], walked=True), "path")
    # the sluice: a block of brick under the crest with two vaulted openings, between the channel's walls
    half, pier, spring, za, zb = 1.5, .6, .4, -8.0, 9.0
    openings = [(s * (half + pier), k) for s in (-1, 1) for k in (0,)]
    arch = [(x, y + spring) for x, y in arch_curve("segmental", 2 * half, .7, 10)]
    outline = [(-W, 3.3), (-W, bed)] + [q for c, _ in openings for q in [(c - half, bed)] + [(c + x, y) for x, y in arch] + [(c + half, bed)]] + [(W, bed), (W, 3.3)]
    B.add("sluice", through(outline, za, zb), "brick", "THE SLUICE: two openings 3 m wide under brick vaults, 17 m through the dike")
    B.add("sluice floor", along([(-24, bed), (edge, bed), (edge, -3), (-24, -3)], (-W, W)), "coping")
    B.add("sluice cover", along([(za + .5, face(za + .5)), (-2, top), (2, top), (zb - .5, face(zb - .5)), (zb - .5, 2.9), (za + .5, 2.9)], (-W, W)), "grass")
    B.add("head walls", box(2 * W, .5, 1.0, [at1(0, 3.3, za + .25), at1(0, 3.3, zb - .25)]), "brick"); B.add("head copings", box(2 * W + .1, .7, .2, [at1(0, 4.3, za + .25), at1(0, 4.3, zb - .25)]), "coping", "the year it was built is cut in the sea side's")
    for word, c in (("ANNO", -2.1), ("MDCCL", 2.1)): B.add(f"date {word}", {**raised(word, .42, 3.6, 0, 2.5, x=c, depth=.06), "at": [at1(0, 0, zb + .02)]}, "coping")
    wing = lambda a, b: [(a, face(a) + .35), (b, face(b) + .35), (b, -3), (a, -3)]
    B.add("sea wings", along(wing(zb, zo), (-W, -W + .7), (W - .7, W)), "brick", "the walls that hold the dike back from the channel"); B.add("land wings", along([(za, face(za) + .35), (za, -3), (zi, -3), (zi, .35)], (-W, -W + .7), (W - .7, W)), "brick")
    lid = lambda a, b: [(a, face(a) + .55), (b, face(b) + .55), (b, face(b) + .2), (a, face(a) + .2)]
    B.add("sea wing copings", along(lid(zb, zo), (-W - .05, -W + .75), (W - .75, W + .05)), "coping"); B.add("land wing copings", along(lid(za, zi), (-W - .05, -W + .75), (W - .75, W + .05)), "coping")
    # the gates on the sea side: a leaf in each opening, hung from a windlass in the timber frame over it
    gz, beam = zb + .35, 6.4
    B.add("gate piers", box(.5, 1.0, 5.2, [at1(x, bed, zb + .5) for x in (-W + .95, 0, W - .95)]), "coping", "the grooved posts the gates slide in")
    B.add("gate frame posts", box(.28, .28, beam - 2.8, [at1(x, 2.8, gz) for x in (-W + .95, 0, W - .95)]), "timber"); B.add("gate frame beam", box(2 * W - .8, .34, .34, [at1(0, beam, gz)]), "timber")
    for (c, _), lift, nm in zip(openings, (1.9, 0), ("west", "east")):
        B.add(f"gate {nm}", box(2 * half + .3, .16, 3.5, [at1(c, bed + lift, gz)]), "gate", "one GATE is raised to let the land's water out at low tide, the other stands down" if lift else None)
        B.add(f"gate straps {nm}", box(2 * half + .2, .05, .12, [at1(c, bed + lift + h, gz + .1) for h in (.5, 1.7, 2.9)]), "steel2")
        B.add(f"gate racks {nm}", box(.09, .09, beam - bed - lift - 3.5 + .9, [at1(c + d, bed + lift + 3.45, gz) for d in (-.8, .8)]), "steel2"); B.add(f"gate gear {nm}", box(2.2, .3, .3, [at1(c, beam + .34, gz)]), "steel2")
    B.add("gate platform", box(2 * W - 1.0, 1.1, .12, [at1(0, 4.5, zb - .45)], walked=True), "timber", "the platform the gates are wound from")
    railing(B, "crest rail", -W + .3, W - .3, top, [2.0 - .1], kind="timber", h=1.0)
    # the drain behind, the sea before
    zd = -24
    B.add("drain banks", along([(zd, .05), (zi, .05), (zi, -3), (zd, -3)], (-W - 3, -W + .7), (W - .7, W + 3)), "grass")
    B.water("sea", [[0, sea, (zb + 1 + edge) / 2, 0]], kind="sheet", r=X, h=(edge - zb - 1) / 2); B.water("drain", [[0, drain, (zd + zb) / 2, 0]], kind="sheet", r=W - .7, h=(zb - zd) / 2, run=[0, .5])
    B.write("A SEA DIKE WITH ITS SLUICE, as built along the North Sea from the sixteenth century on: a bank of clay 5.5 m over the land, steep and grassed on the land side (-z), long and low toward the sea (+z), its foot laid with basalt behind rows of oak "
            "piles, a brick road on the crest. The sluice, two brick vaults through the dike, drains the low land: at low tide its gates are wound up and the drain runs out, at high tide they are let down in their grooves", [[-X, zi, X, edge], [-W - 3, zd, W + 3, zi]])


# ================================================================ THE GRAVITY DAM
@work
def dam():
    """a concrete gravity dam across a valley, its gated spillway in the middle, the powerhouse at its foot"""
    B = Work("gravity-dam", "Gravity dam", "1900-today", "Anywhere", {"concrete": {"pattern": "stone/plaster", "palette": "gg-concrete", "moss": False}, "ground": {"pattern": "materials/grass", "palette": "carcassonne-grass"}, "gate": {"pattern": "materials/paint", "palette": "bridge-green"}, "house": {"pattern": "stone/plaster", "palette": "concrete-white"}})
    H, lake, ogee, river = 30.0, 26.4, 21.4, 1.0                             # the crest, the lake, the spillway's lip, the river below
    floor, slope, up, down = 46.0, .8, -3.0, 3.0                             # the valley floor's half width and its sides, the crest's two edges
    wide, pier, bays = 12.0, 2.0, 3; S = (bays * wide + (bays + 1) * pier) / 2
    # the valley: its floor and its sides, closed behind the lake, falling to the ground round it
    def land(x, z, _):
        side = (abs(x) - floor) * slope + 1.5 * math.sin(x / 11 + z / 17) * min(1, max(0, abs(x) - floor) / 15)
        head = (-62 - z) * .7 + 2 * math.sin(x / 13)
        shore = .2 + 2.6 * min(1, max(0, abs(x) - 27) / 5) if z > 0 else 0  # (the river's banks below the dam)
        return max(0, min(max(side, head, shore), 35 + 1.5 * math.sin(x / 19 + 1) * math.cos(z / 15), (146 - abs(x)) * .62, (z + 158) * .62, 1e3 if z < 60 else max(4, 35 - (z - 60) * .6)))
    site(B, -146, 146, [(-146, 0), (146, 0)], 126, water=False, cell=4, z_profile=land, zc=-32, name="valley", about="THE VALLEY: a narrow place between two hillsides, the lake filling it behind the dam")
    a = (abs(H - 1) / slope) + floor + 3; toe = down + 26 * .78
    wall = [(up, -2), (up, H - 1), (down, H - 1), (down, 26), (toe, 0), (toe, -2)]
    B.add("dam", along(wall, (-a, -S), (S, a)), "concrete", "THE DAM: held up by its weight alone, a triangle of concrete as thick at its foot as two thirds of its height")
    n = 12; joints = [s * (S + (a - S) * k / 5) for s in (1, -1) for k in range(1, 5)]
    B.add("joints", bars([[x, 26, down + .03, x, 1, toe - .75] for x in joints], .12), "dark", "the joints between the blocks it was poured in")
    B.add("crest", box(a - S, 7.4, 1.0, [at1(s * (a + S) / 2, H - 1, 0) for s in (1, -1)], walked=True), "road")
    # the spillway: three bays between piers, the water's own curve for its face
    out, g = 9.6, 9.81; drop = lambda y: out * math.sqrt(2 * (ogee - y) / g)
    face = [(drop(y), y) for y in (ogee, 20.8, 20, 18.5, 16.5, 14, 11, 8, 5, 3, 2)]; end = face[-1][0]
    nose = [(up, -2), (up, 19), (up + .5, 20.4), (up + 1.6, 21.2)]
    B.add("spillway", along(nose + face + [(end + 1.5, 1.0), (end + 3.5, .5), (end + 3.5, -2)], (-S, S)), "concrete", "THE SPILLWAY: its face has the curve the falling water takes, so that the water lies on it")
    xs = [-S + pier / 2 + (wide + pier) * k for k in range(bays + 1)]; mid = [(p + q) / 2 for p, q in zip(xs, xs[1:])]
    pr = [(up - 2, 14), (up - 2, H - 1), (9.5, H - 1), (9.5, 26), (14, 12), (14, 8), (up - 2, 8)]
    B.add("spillway piers", along(pr, *[(x - pier / 2, x + pier / 2) for x in xs]), "concrete")
    B.add("training walls", along([(8, 10), (14, 14), (end + 4, 5.5), (50, 5.5), (50, -2), (8, -2)], *[(s * (S - pier / 2) - .8, s * (S - pier / 2) + .8) for s in (1, -1)]), "concrete", "the walls that keep the water to its chute and its pool")
    B.add("spillway bridge", box(2 * S, 6.0, 1.0, [at1(0, H - 1, 0)], walked=True), "road")
    def gate(lift): return [(3.6 - 3.9 * math.cos(t), ogee + 2.6 + lift + 3.9 * math.sin(t)) for t in [-.72 + 1.5 * k / 8 for k in range(9)]]
    for x, lift, nm in zip(mid, (0, 2.4, 0), ("west", "middle", "east")):
        q = gate(lift); B.add(f"gate {nm}", along(q + [(z + .25, y) for z, y in q[::-1]], (x - wide / 2, x + wide / 2)), "gate", "the GATES, curved leaves that turn on an axle behind them: the middle one is raised" if lift else None)
        arm = (3.9, ogee + 2.6 + lift * .35)
        B.add(f"gate arms {nm}", bars([[x + s * 5.2, *q[k][::-1], x + s * 5.7, arm[1], arm[0]] for s in (1, -1) for k in (1, 7)], .35), "gate")
        B.add(f"gate axles {nm}", box(.9, .7, .7, [at1(x + s * 5.8, arm[1] - .35, arm[0]) for s in (1, -1)]), "gate")
    B.add("hoist houses", box(3.0, 2.6, 3.0, [at1(x, H, -1.5) for x in mid]), "house"); B.add("hoist roofs", box(3.5, 3.1, .25, [at1(x, H + 3, -1.5) for x in mid]), "concrete"); B.add("hoist ropes", bars([[x + d, H - .9, -.35, x + d, ogee + 4 + (2.2 if x == mid[1] else 0), -.35] for x in mid for d in (-4, 4)], .1), "cable")
    for nm, z in (("upstream", up - .5), ("downstream", down + .5)): B.add(f"parapet {nm}", box(a - S - .2, .35, 1.1, [at1(s * (a + S) / 2, H - .05, z) for s in (1, -1)]), "concrete")
    railing(B, "bridge rail", -S, S, H, [up + .15, down - .15], h=1.1)
    B.add("lamp posts", bars([[s * x, H - .1, down + .5, s * x, H + 6, down + .5] for s in (1, -1) for x in (S + 8, S + 28, S + 48)], .16), "lamp"); B.add("lamp heads", box(.3, 1.0, .14, [at1(s * x, H + 5.9, down + .2) for s in (1, -1) for x in (S + 8, S + 28, S + 48)]), "lamp")
    B.add("intake tower", box(5, 5, H + 5, [at1(S + 12, 0, up - 2.6)]), "concrete", "the tower the turbines' water is taken in by"); B.add("intake roof", box(5.8, 5.8, .4, [at1(S + 12, H + 5, up - 2.6)]), "concrete"); B.add("intake windows", box(3.4, 5.04, 1.4, [at1(S + 12, H + 2.4, up - 2.6)]), "glass")
    # the stilling pool, its teeth and its sill
    B.add("apron", block(-S + 1, S - 1, -2, .5, end + 3, 52), "concrete", "the STILLING POOL: the falling water spends its force here, on teeth of concrete")
    B.add("teeth", box(1.4, 1.8, 2.2, [at1(-S + 3.4 + 2.8 * k, .5, 36 + 3 * (k % 2)) for k in range(int((2 * S - 5) / 2.8))]), "concrete"); B.add("end sill", box(2 * S - 2, 1.6, 2.0, [at1(0, .5, 49)]), "concrete")
    # the powerhouse, its penstocks and the yard with its transformers
    px, pz, pw, pd, ph = 37.5, 33.0, 21.0, 12.0, 12.0
    B.add("powerhouse", {"type": "enclosure", "plan": {"rect": [pw, pd]}, "thickness": .5, "height": ph, "glass": True, "at": [at1(px, 2.6, pz)],
                         "faces": {"0": [op(x, 2.2, 2.4, 9.4, FLAT) for x in (-8, -4.8, -1.6, 1.6, 4.8, 8)], "1": [op(0, 3.6, 0, 4.5, FLAT, glass=False)]}}, "house", "THE POWERHOUSE, its turbines fed by three pipes through the dam")
    B.add("powerhouse base", box(pw + 1, pd + 1, 4.7, [at1(px, -2, pz)], walked=True), "concrete"); B.add("powerhouse roof", box(pw + 1.2, pd + 1.2, .7, [at1(px, 2.6 + ph, pz)]), "concrete")
    for k, d in enumerate((-6, 0, 6)): B.add(f"penstock {k + 1}", sweep([[px + d, 13.2, down + 9.6], [px + d, 5.6, pz - pd / 2 - 2], [px + d, 5.2, pz - pd / 2 + 1]], round_profile(1.0, 12), step=40), "gate", "the PENSTOCKS" if not k else None)
    B.add("penstock saddles", box(2.6, 1.2, 7.4, [at1(px + d, 0, pz - pd / 2 - 5.5) for d in (-6, 0, 6)]), "concrete")
    B.add("tailrace", box(pw - 2, 8, .8, [at1(px - .5, 1.9, pz + pd / 2 + 4)], walked=True), "concrete")
    # the lake, the water on the chute, the pool and the river
    B.water("lake", [[0, lake, -36.5, 0]], kind="sheet", r=86, h=33.4); B.water("spill", [[mid[1], ogee + .45, 0, 0]], kind="fall", w=wide - .2, h=ogee - 1.9, out=out)
    B.water("pool", [[0, 2.9, 38.5, 0]], kind="sheet", r=S - 1.9, h=10.5, run=[0, 1.2]); B.water("over the sill", [[0, 2.9, 49, 0]], kind="fall", w=2 * S - 4, h=1.9, out=1.2); B.water("river", [[0, river, 72, 0]], kind="sheet", r=29, h=22, run=[0, 1.0])
    B.write(f"A GRAVITY DAM of concrete, as built since about 1900: {H:.0f} m high and {2 * a:.0f} m along its crest (x), the lake at -z. Nothing holds it but its own weight, hence its section, upright toward the water and sloping to a foot 23 m thick. In the middle "
            "the spillway, three bays under curved gates, its face shaped to the fall of the water; the stilling pool below breaks the flood before it goes on as the river. Beside it the powerhouse, fed by pipes through the dam from the intake tower")


# ================================================================ THE GRAVING DOCK
@work
def dry_dock():
    """a stone graving dock pumped dry, a coaster on the blocks"""
    B = Work("dry-dock", "Dry dock", "1800-today", "harbours of Europe and North America",
             {"granite": {"pattern": "stone/granite", "palette": "granite"}, "coping": {"pattern": "stone/ashlar", "palette": "pennant-sandstone"}, "caisson": {"pattern": "materials/paint", "palette": "garabit-red"}, "iron": {"pattern": "materials/paint", "palette": "iron"}}, folder="harbour")
    D, hw, N, tread = 6.0, 5.2, 5, .7; zc, ze = hw + N * tread, 16.0       # the depth, the floor's half width, the altars: their number, each one's width; the coping's edge, the work's
    xh, xe, xs, xo, sea = -26.0, 20.0, 24.5, 42.0, -1.4                    # the dock's head, the entrance, its sea side, the basin's edge, the water outside
    step = [(hw, -D)] + [q for k in range(N) for q in ((hw + k * tread, -D + (k + 1) * (D + .1) / (N + 1)), (hw + (k + 1) * tread, -D + (k + 1) * (D + .1) / (N + 1)))] + [(zc, .1)]
    for m, nm in ((lambda p: p, "south"), (mirrored, "north")):
        B.add(f"side {nm}", along(m(step + [(ze, .1), (ze, -D - 1), (hw, -D - 1)]), (xh, xe)), "granite", "THE DOCK's side, stepped in ALTARS for the shores to stand on and the men to work from" if nm == "south" else None); B.D.parts[f"side {nm}"]["walked"] = True; B.D.parts[f"side {nm}"].pop("flatRoof")
        B.add(f"entrance {nm}", along(m([(6, -D - 1), (6, .1), (ze, .1), (ze, -D - 1)]), (xe, xs)), "granite")
        B.add(f"coping {nm}", along(m([(zc - .05, -.25), (zc - .05, .16), (zc + 1.1, .16), (zc + 1.1, -.25)]), (xh, xe)), "coping"); B.add(f"entrance coping {nm}", along(m([(5.95, -.25), (5.95, .16), (7.1, .16), (7.1, -.25)]), (xe, xs)), "coping")
    B.add("head", block(xh - 4, xh, -D - 1, .1, -ze, ze, walked=True), "granite", "the head of the dock"); B.add("head coping", block(xh - 1.1, xh + .05, -.25, .16, -zc, zc), "coping")
    B.add("floor", block(xh, xo, -D - 1, -D, -hw, hw, walked=True), "granite"); B.add("gutters", box(xe - xh - 1, .35, .05, [at1((xh + xe) / 2, -D - .01, s * (hw - .5)) for s in (1, -1)]), "dark", "the gutters the last of the water runs off in")
    B.add("harbour bed", box(xo - xs, ze - hw, 1, [at1((xs + xo) / 2, -D - 1, s * (ze + hw) / 2) for s in (1, -1)]), "granite")
    # the caisson: a hollow ship of a gate, sunk in its groove across the entrance
    cx = 22.3; hull = [(-6.35, .9), (-6.35, -2.5), (-5.6, -D), (5.6, -D), (6.35, -2.5), (6.35, .9)]
    B.add("caisson", along([(z * (5.98 / 6.35), y) for z, y in hull], (cx - .9, cx + .9)), "caisson", "the CAISSON, a hollow gate that is floated into the entrance and sunk there: the sea outside presses it shut")
    B.add("caisson ribs", box(.14, .2, D + .4, [at1(cx - .95, -D + .1, -4.8 + 1.2 * k) for k in range(9)]), "caisson"); B.add("caisson stringers", box(.16, 11.2, .2, [at1(cx - .96, y, 0) for y in (-4.6, -3.0, -1.4)]), "caisson")
    B.add("caisson walk", box(2.2, 12.4, .12, [at1(cx, .9, 0)], walked=True), "boards"); B.add("caisson ends", box(1.0, .8, .8, [at1(cx, .1, s * 6.5) for s in (1, -1)]), "caisson"); B.add("caisson valves", bars([[cx, 1.0, z, cx, 1.9, z] for z in (-2, 2)], .08), "iron"); B.add("valve wheels", box(.6, .6, .06, [at1(cx, 1.88, z) for z in (-2, 2)]), "iron")
    with B.frame(cx, 0, Q):
        railing(B, "caisson rail", -6.1, 6.1, 1.0, [-1.0, 1.0])
    # the steamer on the blocks: her keel 1.2 m over the floor, shored from both sides
    ky, mx = -D + 1.2, 2.0; row = [mx - 11.5 + 1.15 * k for k in range(20)]
    B.add("keel blocks", box(.45, 1.3, .9, [at1(x, -D, 0) for x in row]), "timber2", "the KEEL BLOCKS, taken away one by one to get at the plates over them"); B.add("keel caps", box(.4, .9, .32, [at1(x, -D + .9, 0) for x in row]), "timber")
    B.add("bilge blocks", box(.6, 1.0, 1.15, [at1(mx + x, -D, s * 1.9) for x in (-6, -3, 0, 3, 6) for s in (1, -1)]), "timber2")
    B.item("steamer", "modern/sea/coastal-steamer", [[mx, ky, 0, 0]], "a small steam coaster, docked to be scraped and painted")
    yh = -D + 3 * (D + .1) / (N + 1)
    B.add("shores", bars([[mx + x, yh + .09, s * (hw + 2.0 * tread + .45), mx + x, yh + .5, s * 3.35] for x in (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5) for s in (1, -1)], .2), "timber", "the SHORES, spars wedged between the altars and her sides to hold her upright")
    nst = 32; B.add("stairs", {"type": "flight", "width": 1.3, "run": .28, "rise": (D + .1) / nst, "base": -D, "top": .1, "landing": 0, "railing": False, "at": [at1(xh + nst * .28, 0, 3.7, math.pi)]}, "granite", "the stairs down to the floor")
    top = .1; bol = [at1(x, top, s * (zc + 2.0)) for x in (-20, -8, 4, 15) for s in (1, -1)]
    B.add("bollards", {"type": "column", "radius": .22, "height": .55, "sides": 14, "at": bol}, "iron"); B.add("bollard heads", {"type": "column", "radius": .32, "height": .16, "sides": 14, "at": [[x, y + .55, z, 0] for x, y, z, _ in bol]}, "iron")
    cap = [at1(18, top, s * (zc + 4.0)) for s in (1, -1)]
    B.add("capstan drums", {"type": "column", "radius": .34, "height": .95, "sides": 14, "at": cap}, "iron", "the capstans the ships are hauled in by"); B.add("capstan feet", {"type": "column", "radius": .6, "height": .2, "sides": 14, "at": cap}, "iron"); B.add("capstan heads", {"type": "column", "radius": .5, "height": .22, "sides": 14, "at": [[x, y + .95, z, 0] for x, y, z, _ in cap]}, "iron")
    chains = [xh + .6 + 3.0 * k for k in range(16)]
    B.add("edge posts", bars([[x, .1, s * (zc + .5), x, 1.1, s * (zc + .5)] for x in chains for s in (1, -1)] + [[xh - .5, .1, z, xh - .5, 1.1, z] for z in (-8, -5.5, -3, -.5, 2)], .07), "iron"); B.add("edge chains", bars([[x, 1.0, s * (zc + .5), x + 1.5, .78, s * (zc + .5)] for x in chains[:-1] for s in (1, -1)] + [[x + 1.5, .78, s * (zc + .5), x + 3, 1.0, s * (zc + .5)] for x in chains[:-1] for s in (1, -1)] + [[xh - .5, 1.0, z, xh - .5, 1.0, z + 2.5] for z in (-8, -5.5, -3, -.5)], .035), "iron", "the chains along the edge")
    B.D.comp("crane", "components/jib-crane", {"jib": 200}, [at1(5, .1, -13.4, 0)], "the yard's crane"); B.mat["crane"] = "iron"
    B.water("harbour", [[(cx + .9 + xo) / 2, sea, 0, 0]], kind="sheet", r=(xo - cx - .9) / 2, h=ze)
    B.water("leaks", [[cx - .85, -3.6, -5.5, -Q], [cx - .85, -4.3, 5.4, -Q]], kind="fall", w=.12, h=[2.35, 1.65], out=.25)
    B.write("A DRY DOCK, or graving dock, of granite, as the naval yards and harbours built them from 1800 on: 46 m long and 6 m deep, its sides stepped in altars, its entrance (+x) shut by a caisson against the harbour. A ship is floated in over the keel blocks, the "
            "caisson is sunk in its groove, and as the pumps draw the water off she settles on the blocks and is shored upright from both sides. On the blocks a coaster of 30 m, her hull dry to the keel", [[xh - 4, -ze, xo, ze]], category="Harbour")


# ================================================================ THE TUNNEL'S PORTAL
def rail_portal(key, title, era, region, about, *, half=2.55, spring=3.7, w=5.2, top=8.6, bores=(0,), tracks=(0,), dates=("MDCCCXL",), stone="sandstone-grey", trim="sandstone", bore_about="the bore, a horseshoe lined with brick and black with a century of smoke"):
    """a railway tunnel's stone portal in its hillside, its lines running in: `bores` side by side (their middles' z), each `half` wide to either side and round over `spring`, with the year over it
    and a line on each of `tracks` (z from its middle); the wall reaches `w` to either side and `top` up"""
    B = Work(key, title, era, region, {"grass": "carcassonne-grass", "stone": {"pattern": "stone/rusticated", "palette": stone}, "voussoir": {"pattern": "stone/ashlar", "palette": trim}, "trim": {"pattern": "stone/ashlar", "palette": trim}, "soot": {"pattern": "stone/brick", "palette": "kwai-black"}})
    back, far = -26.0, w + 18.8                                              # how far the bore is built, the ground's half width
    R = lambda r: [(r * math.cos(t), spring + r * math.sin(t)) for t in [math.pi * k / 20 for k in range(21)]]
    bore = lambda r, foot: [(foot, -.3)] + R(r) + [(-foot, -.3)]             # (a horseshoe: drawn in toward its foot)
    ring = lambda a, fa, b, fb: bore(b, fb) + bore(a, fa)[::-1]
    def each(part): part["at"] = [[a[0], a[1], a[2] - z, *a[3:]] for a in part["at"] for z in bores]; return part
    fall = lambda z: top - max(0, abs(z) - w) * .5
    hill = lambda x, z: max(-.1, min(fall(z) - .25 - .42 * x, 14 + .8 * math.sin(x / 5) + .7 * math.cos(z / 6), (x + 42) * .75, (far - abs(z)) * .62 + .2))
    xs, zs = lines(-42, -.5, 2.6), lines(-far, far, 2.4, -w, w)
    B.add("hill", heightfield(xs, zs, hill), "grass", "THE HILL the line goes through"); B.D.parts["hill"]["_sink"] = "its foot ends .1 m under the ground"
    B.add("portal", along([(-w, -.3), (-w, top)] + [(w, top), (w, -.3)] + [(z + c, y) for c in sorted(bores, reverse=True) for z, y in bore(half + .3, half + .05)], (-1.2, 0)), "stone", "THE PORTAL: a wall of quarry-faced stone that holds the hill back from the line")
    B.add("arch", each(along(ring(half, half - .25, half + .75, half + .55), (-.9, .16))), "voussoir", "its arch of dressed stones, standing out from the wall")
    B.add("keystone", each(box(.5, .7, 1.25, [at1(.12, spring + half - .1, 0)])), "trim"); B.add("impost", each(box(.3, .85, .4, [at1(.15, spring - .4, s * (half + .36)) for s in (1, -1)])), "trim")
    B.add("bore", each(along(ring(half, half - .25, half + .6, half + .4), (back, -.9))), "soot", bore_about); B.add("bore end", each(block(back - .3, back + .05, -.3, spring + half + .4, -half - .4, half + .4)), "dark")
    posts = [s * (w - .3) for s in (1, -1)] + [(a + b) / 2 for a, b in zip(bores, bores[1:])]
    B.add("buttresses", box(1.0, 1.3, top, [at1(.1, 0, z) for z in posts]), "stone"); B.add("plinths", box(1.3, 1.6, .9, [at1(.1, 0, z) for z in posts]), "trim")
    B.add("cornice", box(1.9, 2 * w + 1.2, .45, [at1(-.35, top, 0)]), "trim"); B.add("parapet", box(.7, 2 * w + .6, 1.0, [at1(-.4, top + .45, 0)]), "stone"); B.add("parapet coping", box(.95, 2 * w + .9, .2, [at1(-.4, top + 1.45, 0)]), "trim")
    long = 2.1 if len(dates[0]) < 8 else 3.6                                 # (the year's length on its stone)
    B.add("date stone", each(box(.25, long + .5, .8, [at1(.02, top + .55, 0)])), "trim")
    for k, (z, date) in enumerate(zip(bores, dates)):
        with B.frame(.17, z, Q): B.add("date" if not k else f"date {k + 1}", raised(date, .42, top + .74, 0, long, depth=.05), "dark")
    wing = lambda s: [(s * (w - .2), -.3), (s * (w - .2), fall(w) + .3), (s * (far - 3), fall(far - 3) + .3), (s * (far - 3), -.3)]
    for s, nm in ((1, "south"), (-1, "north")):
        B.add(f"wing wall {nm}", along(wing(s), (-1.0, -.2)), "stone", "the WING WALLS, falling with the slope" if s > 0 else None)
        B.add(f"wing coping {nm}", along([(s * (w - .2), fall(w) + .2), (s * (w - .2), fall(w) + .5), (s * (far - 2.8), fall(far - 2.8) + .5), (s * (far - 2.8), fall(far - 2.8) + .2)], (-1.1, -.05)), "trim")
    B.add("drains", each(box(18, .5, .1, [at1(9, .0, s * (half + .35)) for s in (1, -1)])), "dark"); B.add("drain kerbs", each(box(18, .18, .22, [at1(9, 0, s * d) for s in (1, -1) for d in (half + .03, half + .67)])), "trim", "the gutters that bring the tunnel's water out")
    ways = [c + z for c in bores for z in tracks]
    B.item("track", "modern/infra/track-straight", [[x, 0, z, 0] for z in ways for x in (13, 3, -7, -17)], "one line of railway" if len(ways) == 1 else "the two lines of railway")
    B.write(about)


@work
def tunnel_portal():
    rail_portal("tunnel-portal", "Tunnel portal", "1840-today", "Europe and North America",
                "A RAILWAY TUNNEL'S PORTAL of the first railways (1840 on), for a single line: a wall of quarry-faced stone across the cut hillside, buttressed, with a cornice, a parapet and the year over the arch; the bore a horseshoe 5.1 m wide and 6.25 m high lined "
                "with brick, built 26 m into the hill and closed there in the dark. The line comes out along +x")


# the great tunnels' portals: a double line in one bore, or two single bores side by side. The years and lengths are SOURCED; walls, mouldings and the year's stone are of the kind, ESTIMATED
DOUBLE = {"half": 4.15, "spring": 2.9, "w": 7.4, "tracks": (-1.9, 1.9)}
SIZE = "; the bore 8.3 m wide and 7 m high, built 26 m into the hill. The wall is one of its kind and not measured; NOT BUILT: the overhead line, the station before it"
@work
def gotthard_tunnel_portal():
    rail_portal("gotthard-tunnel-portal", "Gotthard Tunnel portal", "1882-today", "Switzerland", "THE GOTTHARD RAILWAY TUNNEL'S PORTAL, 1872-82: 15 km under the Alps from Goeschenen to Airolo, the longest tunnel in the world when it opened; two lines in one bore behind a granite wall. Some two hundred men died at the work and many more after it" + SIZE, dates=("MDCCCLXXXII",), stone="granite", trim="granite", **DOUBLE)
@work
def loetschberg_tunnel_portal():
    rail_portal("loetschberg-tunnel-portal", "Lötschberg Tunnel portal", "1913-today", "Switzerland", "THE LOETSCHBERG TUNNEL'S PORTAL, 1906-13: 14.6 km from Kandersteg to Goppenstein, for electric trains from the first; its line has a bend in it, round the place where the river Kander broke in and killed twenty-five" + SIZE, dates=("MCMXIII",), stone="sandstone-grey", trim="granite", bore_about="the bore, a horseshoe lined with stone", **DOUBLE)
@work
def arlberg_tunnel_portal():
    rail_portal("arlberg-tunnel-portal", "Arlberg Tunnel portal", "1884-today", "Austria", "THE ARLBERG TUNNEL'S PORTAL, 1880-84: 10.6 km from St. Anton to Langen, which brought Vorarlberg and the Tyrol together by rail; driven in under four years" + SIZE, dates=("MDCCCLXXXIV",), stone="sandstone", trim="sandstone-grey", **DOUBLE)
@work
def apennine_tunnel_portal():
    rail_portal("apennine-tunnel-portal", "Great Apennine Tunnel portal", "1934-today", "Italy", "THE GREAT APENNINE TUNNEL'S PORTAL, 1920-34: 18.5 km on the direct line from Bologna to Florence, the longest double-line tunnel of its day, with a halt in its middle reached by a stair of 1,863 steps" + SIZE, dates=("MCMXXXIV",), stone="travertine", trim="travertine", bore_about="the bore, a horseshoe lined with concrete blocks", **DOUBLE)
@work
def simplon_tunnel_portal():
    rail_portal("simplon-tunnel-portal", "Simplon Tunnel portal", "1906-today", "Switzerland and Italy", "THE SIMPLON TUNNEL'S PORTAL, at Brig: 19.8 km from Brig to Iselle, two single bores 17 m apart, the first of 1898-1906, the second of 1912-21; the longest railway tunnel in the world until 1982. Each bore is 5.1 m wide and 6.25 m high, built 26 m into the hill. One wall stands before both here, of its kind and not measured; "
                "NOT BUILT: the overhead line", bores=(-8.5, 8.5), w=13.6, dates=("MCMVI", "MCMXXI"), stone="granite", trim="granite")

@work
def fehmarnbelt_tunnel_portal():
    """the mouth of an immersed tunnel: one wide concrete box of five cells at the foot of its ramp"""
    B = Work("fehmarnbelt-tunnel-portal", "Fehmarnbelt Tunnel portal", "2020-today", "Denmark and Germany", {"concrete": {"pattern": "stone/plaster", "palette": "concrete-white", "moss": False}, "lining": {"pattern": "stone/plaster", "palette": "bridge-white", "moss": False}, "line": {"color": "#e9e9e4", "pat": "plaster"}})
    wall, H, back, roof, out = .9, 6.2, -30.0, 1.1, 34.0; cells = [("road 1", 11.4), ("gallery", 2.0), ("road 2", 11.4), ("rail 1", 6.2), ("rail 2", 6.2)]
    W = sum(c for _, c in cells) + wall * (len(cells) + 1); z = -W / 2; at, walls = {}, []
    for nm, c in cells: walls.append(z); at[nm] = (z + wall, z + wall + c); z += wall + c
    walls.append(z); top = H + roof; far = W / 2 + 16.0; rim = lambda x: top + .9 - max(0, x) * .19
    hill = lambda x, q: max(-.1, min(rim(x) - .35, (far - abs(q)) * .55 - .1, (x + 46) * .6))
    B.add("cover", heightfield(lines(-46, -.7, 2.6), lines(-far, far, 2.6), hill), "grass", "the land laid back over the tunnel")
    for s, nm in ((1, "south"), (-1, "north")):
        a, b = sorted((s * (W / 2 + .05), s * far)); B.add(f"bank {nm}", heightfield(lines(-.7, out, 2.6), lines(a, b, 2.2), hill), "grass")
        B.add(f"ramp wall {nm}", screen([(0, -.3), (out, -.3), (out, rim(out)), (0, rim(0))], wall, [at1(0, 0, max(s * W / 2, s * (W / 2 - wall)))]), "concrete", "the walls of the ramp, going down with the road" if s > 0 else None)
    B.add("cell walls", box(-back, wall, H + .3, [at1(back / 2, -.3, q + wall / 2) for q in walls]), "lining", "the walls of the five cells"); B.add("roof slab", block(back, 0, H, top, -W / 2, W / 2), "concrete", "the roof of the box: on the seabed each such element is 217 m long and weighs 73,000 tonnes")
    B.add("portal beam", block(-.9, .45, H - .25, top + 1.4, -W / 2 - .3, W / 2 + .3), "concrete", "the PORTAL, one plain beam over all five mouths")
    B.add("tunnel end", block(back - .3, back + .05, -.3, H + .1, -W / 2, W / 2), "dark")
    for nm in ("road 1", "road 2"):
        a, b = at[nm]; B.add(nm, block(back, out, -.25, .02, a, b, walked=True), "road", "a MOTORWAY tube, two lanes and a hard shoulder" if nm == "road 1" else None)
        B.add(f"{nm} edge lines", box(out - back, .15, .03, [at1((out + back) / 2, .01, q) for q in (a + .5, b - 3.1)]), "line"); B.add(f"{nm} lane dashes", box(3.0, .15, .03, [at1(x, .01, (a + .5 + b - 3.1) / 2) for x in range(-27, 33, 9)]), "line")
        B.add(f"{nm} lights", box(1.6, .35, .1, [at1(x, H - .09, (a + b) / 2) for x in range(-27, 0, 5)]), "line", "the lights along the ceiling" if nm == "road 1" else None)
    a, b = at["gallery"]; B.add("gallery wall", block(-.6, -.3, -.3, H + .05, a - .05, b + .05), "lining", "the SERVICE GALLERY between the roads, its door"); B.add("gallery door", block(-.34, -.24, 0, 2.3, a + .4, b - .4), "steel")
    dv = lambda u, v: block(0, out, -.3, .95, u, v)
    B.add("barrier", dv(a - wall, b + wall), "concrete", "the barriers that go on between the ways"); B.add("rail barrier", dv(at["road 2"][1], at["rail 1"][0]), "concrete")
    B.add("rail bed", block(back, out, -.25, .0, at["rail 1"][0], at["rail 1"][1]), "concrete"); B.add("rail bed 2", block(back, out, -.25, .0, at["rail 2"][0], at["rail 2"][1]), "concrete")
    B.item("track", "modern/infra/track-straight", [[x, 0, sum(at[nm]) / 2, 0] for nm in ("rail 1", "rail 2") for x in (29, 19, 9, -1, -11, -21)], "the two RAILWAY tubes, each with its line")
    B.write("THE FEHMARNBELT TUNNEL'S PORTAL, between Puttgarden and Roedby, building since 2020: the longest immersed tunnel in the world, 18 km of concrete boxes laid in a trench on the seabed, a motorway and a railway side by side in one. Five cells: a road, the service gallery, a road, two lines of railway; the box 42 m wide. SOURCED: the length, the "
            "five cells and their order, the elements' size. ESTIMATED: the cells' widths and height, the ramp; NOT BUILT: the portal building, the signs, the overhead line. The ways come out along +x")


# ================================================================ THE METRO'S ENTRANCE
@work
def metro_entrance():
    """the stairs down from the pavement to a metro station, railed round, under its lit sign"""
    B = Work("metro-entrance", "Metro entrance", "1900-today", "the great cities", {"tile": {"pattern": "stone/brick", "palette": "bridge-white"}, "band": {"pattern": "stone/brick", "palette": "glazed-blue"}, "step": {"pattern": "stone/granite", "palette": "granite"}, "green": {"pattern": "materials/paint", "palette": "bridge-green"}, "sign": {"pattern": "materials/paint", "palette": "prussian-blue"}, "light": {"color": "#fff1cf", "accent": "#f4dfae", "pat": "plaster"}, "steel": "steel"})
    top, w, n, run = .1, 1.5, 15, .3; rise = .165; low = top - 2 * n * rise; x1 = n * run; x0 = -1.6; x00 = x0 - n * run    # the pavement, the stair's half width, a flight's steps; the landing and the flights' ends
    hole, end = -3.0, -15.0                                                  # where the stair goes under the pavement, the passage's end
    deep = low - .4
    B.slabs("pavement", tiles(end - .5, -4.6, 8.5, 4.6, [(hole, -w - .3, x1, w + .3)]), .1 - .3, .3, "paving", "the pavement")
    for s, nm in ((1, "south"), (-1, "north")):
        B.add(f"wall {nm}", block(end, x1 + .3, deep, top - .32, *sorted((s * w, s * (w + .3)))), "tile", "walls of glazed tile" if s > 0 else None)
        B.add(f"band {nm}", block(end + .01, x00 - .2, low + 1.5, low + 1.75, *sorted((s * (w - .02), s * (w + .1)))), "band")
        B.add(f"kerb {nm}", block(hole - .3, x1 + .3, top - .32, top + .3, *sorted((s * w, s * (w + .3)))), "step")
    B.add("kerb end", block(hole - .3, hole, top - .6, top + .3, -w, w), "step")
    B.add("upper flight", {"type": "flight", "width": 2 * w, "run": run, "rise": rise, "base": low + n * rise, "top": top, "landing": 0, "railing": False, "ground": deep, "at": [at1(0, 0, w, 0)]}, "step", "two flights of fifteen steps, a landing between them")
    B.add("landing", block(x0, 0, deep, low + n * rise, -w, w, walked=True), "step"); B.add("sill", block(x1, x1 + .5, top - .6, top + .02, -w, w, walked=True), "step")
    B.add("lower flight", {"type": "flight", "width": 2 * w, "run": run, "rise": rise, "base": low, "top": low + n * rise, "landing": 0, "railing": False, "at": [at1(x00, 0, w, 0)]}, "step")
    B.add("passage floor", block(end, x0, deep, low, -w, w, walked=True), "paving"); B.add("passage ceiling", block(end, x00, low + 2.7, -.25, -w - .3, w + .3), "walk", "the passage under the street"); B.add("stair ceiling", block(x00, hole, -.55, -.25, -w - .3, w + .3), "walk")
    B.add("passage end", block(end, end + .3, low, low + 2.7, -w, w), "tile"); B.add("shutter", block(end + .25, end + .36, low, low + 2.3, -1.2, 1.2), "steel", "the shutter to the booking hall, down for the night")
    for i, (x, z) in enumerate(((-9.5, 1), (-12.5, 1), (-9.5, -1), (-12.5, -1))): B.add(f"poster frame {i + 1}", box(1.7, .06, 1.2, [at1(x, low + .9, z * (w - .02))]), "steel2"); B.add(f"poster {i + 1}", box(1.55, .02, 1.05, [at1(x, low + .975, z * (w - .055))]), ("red", "sign", "green", "gold")[i])
    B.add("passage lights", box(1.2, .2, .07, [at1(x, low + 2.64, 0) for x in (-13.5, -11, -8.5)]), "light")
    slope = rise / run; hand = lambda z: [[0, low + n * rise + .95, z, x1, top + .95, z], [x0, low + n * rise + .95, z, 0, low + n * rise + .95, z], [x00, low + .95, z, x0, low + n * rise + .95, z]]
    B.add("handrails", bars([l for z in (w - .09, -w + .09, 0) for l in hand(z)], .05), "steel"); B.add("handrail posts", bars([[x, y, 0, x, y + .95, 0] for x, y in [(x00 + .15, low + rise), (x00 + 2.25, low + 8 * rise - .01), (x0 + .1, low + n * rise), (-.1, low + n * rise), (2.25, low + 23 * rise - .01), (x1 - .15, top - .01)]] + [[x, y, s * (w + .02), x, y, s * (w - .1)] for s in (1, -1) for x, y in [(x00 + .5, low + .95 + .5 * slope), (x0 + .2, low + n * rise + .95), (.5, low + n * rise + .95 + .5 * slope), (x1 - .5, top + .95 - .5 * slope)]], .05), "steel")
    # the railing round three sides of it, cast iron, a shield in every panel
    zr = w + .15; posts = [(hole - .15 + (x1 + .15 - hole) * k / 5, s * zr) for s in (1, -1) for k in range(6)] + [(hole - .15, 0)]
    B.add("railing posts", bars([[x, top + .28, z, x, top + 1.35, z] for x, z in posts], .1), "green", "the railing round the opening"); B.add("railing knobs", {"type": "dome", "radius": .09, "at": [at1(x, top + 1.33, z) for x, z in posts]}, "green")
    lay = lambda y: [[hole - .15, y, s * zr, x1 + .15, y, s * zr] for s in (1, -1)] + [[hole - .15, y, -zr, hole - .15, y, zr]]
    B.add("railing rails", bars(lay(top + 1.25) + lay(top + .42), .06), "green")
    bal = [(x, s * zr) for s in (1, -1) for x in [hole + .05 + .18 * k for k in range(int((x1 - hole) / .18))]] + [(hole - .15, -zr + .2 * k) for k in range(1, 17)]
    B.add("railing bars", bars([[x, top + .42, z, x, top + 1.25, z] for x, z in bal], .025), "green")
    # the sign over the way in, between two lamps on stems that curve like a plant's
    xm = x1 + .15
    for s, nm in ((1, "south"), (-1, "north")):
        stem = [(0, 0), (0, 2.3), (.06, 2.7), (.22, 3.05), (.5, 3.28), (.75, 3.3), (.92, 3.18)]
        B.add(f"lamp stem {nm}", bars([[xm, top + .25 + a[1], s * (zr - a[0] * .55), xm, top + .25 + b[1], s * (zr - b[0] * .55)] for a, b in zip(stem, stem[1:])], .11, caps=True), "green", "the two lamps on their cast stems" if s > 0 else None); B.D.parts[f"lamp stem {nm}"]["caps"] = True
        B.add(f"lamp {nm}", {"type": "dome", "radius": .2, "at": [at1(xm, top + .25 + 3.1, s * (zr - .506))]}, "light"); B.add(f"lamp bowl {nm}", {"type": "column", "radius": .2, "height": .1, "sides": 14, "at": [at1(xm, top + .25 + 3.0, s * (zr - .506))]}, "light")
    B.add("sign", box(.12, 2 * zr + .1, .55, [at1(xm, top + 2.4, 0)]), "sign", "the sign"); B.add("sign frame", bars([[xm, top + y, -zr, xm, top + y, zr] for y in (2.4, 2.95)], .16, .08), "green")
    with B.frame(xm + .07, 0, Q): B.add("name", raised("METRO", .32, top + 2.52, 0, 1.9, depth=.04), "white")
    with B.frame(xm - .07, 0, -Q): B.add("name behind", raised("METRO", .32, top + 2.52, 0, 1.9, depth=.04), "white")
    B.add("map", box(.08, 1.0, 1.3, [at1(hole - .24, top + .5, 0)]), "sign", "the map of the lines"); B.add("map face", box(.02, .86, 1.14, [at1(hole - .285, top + .58, 0)]), "white")
    B.write("A METRO ENTRANCE, as in the cities that dug their first lines about 1900: an opening in the pavement with a cast-iron railing round three sides of it and the lit sign between two curving lamps over the fourth (+x), two flights of granite steps down "
            "between walls of glazed tile to the passage five metres under the street, which ends at the booking hall's shutter", [[hole - .3, -w - .3, x1 + .3, w + .3]])


# ================================================================ THE SALT PANS
@work
def salt_pans():
    """salt pans by the sea: the sea water led from pan to smaller pan between banks of clay until the salt is left"""
    B = Work("salt-pans", "Salt pans", "0-today", "the Mediterranean and Atlantic coasts of Europe", {"clay": {"pattern": "stone/sand", "palette": ["#9b8a70", "#8b7a62", "#aa9a80", "#72634e"]}, "salt": {"pattern": "stone/sand", "palette": ["#f1efe9", "#e4e1d8", "#fbfaf6", "#cfcabd"]}, "crust": {"pattern": "stone/sand", "palette": ["#dfd9cf", "#cfc6b8", "#ece7de", "#b9ac9a"]}, "pink": {"color": "#d3a29b", "accent": "#c48d86", "pat": "plaster"}, "green": {"color": "#6f8262", "accent": "#5f7255", "pat": "plaster"}})
    X, Z, top, mud = 24.0, 16.0, .42, .1                                      # the work's half sizes, the banks' top, the pans' floor
    feeder = [(-X + 1, -Z + .8, X - 1, -Z + 3.2)]
    first = [(-X + 1 + 15.5 * k, -Z + 4.4, -X + 1 + 15.5 * k + 14.5, -4.2) for k in range(3)]
    second = [(-X + 1 + 11.6 * k, -3.4, -X + 1 + 11.6 * k + 10.8, 2.6) for k in range(4)]
    last = [(-X + 1 + 5.8 * k, z, -X + 1 + 5.8 * k + 5.0, z + 4.6) for z in (4.2, 9.6) for k in range(8)]
    B.slabs("banks", tiles(-X, -Z, X, Z, feeder + first + second + last), 0, top, "clay", "THE BANKS of beaten clay between the pans, walked on by the salters")
    B.slabs("pan floors", feeder + first, 0, mud, "green"); B.slabs("brine floors", second, 0, mud, "pink"); harvest = [p for k, p in enumerate(last) if k not in (2, 5, 11)]; dry = [last[k] for k in (2, 5, 11)]
    B.slabs("crystal floors", harvest, 0, mud + .1, "pink", "the last pans, no bigger than a room: the brine reddens as it thickens, and the salt falls out of it"); B.slabs("salt floors", dry, 0, mud + .16, "crust", "three of them ready to be raked")
    flat = lambda rects, y: [[r4((a + c) / 2), y, r4((b + d) / 2), 0] for a, b, c, d in rects]
    for nm, rects, y in (("sea water", feeder, .34), ("first water", first, .3), ("second water", second, .2)): a, b, c, d = rects[0]; B.water(nm, flat(rects, y), kind="sheet", r=r4((c - a) / 2), h=r4((d - b) / 2))
    gates = [((a + c) / 2, -Z + 3.8, 0) for a, _, c, _ in first] + [(a + 1.6, -3.8, 0) for a, _, c, _ in second] + [(a + 2.5, 3.4, 0) for a, b, _, _ in last[:8]]
    B.add("slides", box(.7, .08, .55, [at1(x, .1, z) for x, z, _ in gates]), "timber", "the slides that let the water on from pan to pan"); B.add("slide posts", box(.1, .14, .8, [at1(x + d, .1, z) for x, z, _ in gates for d in (-.38, .38)]), "timber")
    cones = [(-X + 1 + 5.8 * k + 5.4, 9.2) for k in range(7)]
    heap = lambda r, h: {"type": "loft", "axis": "y", "sides": 14, "sections": [{"s": 0, "u": 0, "v": 0, "a": r, "b": r, "n": 2}, {"s": r4(h * .55), "u": 0, "v": 0, "a": r4(r * .5), "b": r4(r * .5), "n": 2}, {"s": h, "u": 0, "v": 0, "a": .05, "b": .05, "n": 2}]}
    B.add("heaps", {**heap(.62, .72), "at": [at1(x, top - .03, z, .4 * k) for k, (x, z) in enumerate(cones)]}, "salt", "the salt raked up on the banks to drain")
    B.add("store floor", block(X, X + 9, 0, .25, -6, 6, walked=True), "clay", "the yard the salt is carried to"); B.add("great heaps", {**heap(2.4, 2.1), "at": [at1(X + 3.6, .22, -2.9), at1(X + 5.4, .22, 1.9)]}, "salt", "the year's salt")
    B.item("rakes", "tools/rake", [[cones[2][0] + .3, top + .02, 9.2, Q], [X + 2.2, .27, -1.6, .7]], "the salter's rakes, stuck in the heaps"); B.item("barrows", "tools/wheelbarrow", [[X + 1.6, .25, .4, .5]])
    B.item("baskets", "tools/basket", [[X + 2.2, .25, -5.0, 0]])
    B.write("SALT PANS on a flat shore, as worked since Roman times round the Mediterranean and on the Atlantic coast: sea water is let in by the channel (-z) at high tide and led on by wooden slides from the great shallow pans to smaller ones, thickening in sun and "
            "wind; in the last, no more than a hand deep, the brine turns pink and the salt settles, is raked to the banks in heaps to drain and carted to the yard (+x)")


# ================================================================ THE QANAT
@work
def qanat():
    """a qanat: the row of shafts with their rings of spoil, the gallery under them, its water coming out into the light"""
    B = Work("qanat", "Qanat", "-800-today", "Iran, and from there to Morocco, Spain and Xinjiang", {"earth": {"pattern": "stone/sand", "palette": ["#b99a72", "#a88a64", "#c9ab83", "#8d7250"]}, "spoil": {"pattern": "stone/sand", "palette": ["#c6a97f", "#b5986e", "#d5ba92", "#9a7f5a"]}, "lining": {"pattern": "stone/brick", "palette": "mudbrick"}, "stone": {"pattern": "stone/rubble", "palette": "fieldstone"}})
    shafts = [-6.0, -24.0, -42.0, -60.0]; hw, floor, head, mouth = .55, -.9, 1.5, 7.0       # the shafts, the gallery's half width, floor and height, where it comes out
    zs_, xl = 15.0, -72.0
    ground = lambda x, z: max(-.1, min(1.7 + (mouth - x) * .07 + .25 * math.sin(x / 7) * math.cos(z / 5), (x - xl) * .5, (zs_ - abs(z)) * .55 - .1, (mouth - .2 - x) * 1.1 + 1.55))
    r = .62; gx = lines(xl, mouth - .3, 3.0, *[c + d for c in shafts for d in (-r, r)]); gz = lines(-zs_, zs_, 2.6, -r, r)
    B.add("hillside", heightfield(gx, gz, ground, holes=lambda x, z: abs(z) < r and any(abs(x - c) < r for c in shafts)), "earth", "THE SLOPE the qanat runs under, rising to the mountains (-x)")
    a, b = xl + 6, mouth
    B.add("gallery", along([(-hw - .35, floor - .3), (-hw - .35, floor + head - .25), (-hw, floor + head - .25), (-hw, floor), (hw, floor), (hw, floor + head - .25), (hw + .35, floor + head - .25), (hw + .35, floor - .3)], (a, b)), "lining", "THE GALLERY, just high enough for the man who digs it, falling a hand's breadth in a hundred metres")
    cuts = [a] + [v for c in shafts[::-1] for v in (c - r, c + r)] + [b]; h = floor + head
    for i, (p, q) in enumerate(zip(cuts[::2], cuts[1::2])): B.add(f"gallery roof {i + 1}", along([(-hw - .35, h - .27), (-hw, h - .27), (-hw * .6, h - .05), (0, h + .08), (hw * .6, h - .05), (hw, h - .27), (hw + .35, h - .27), (hw + .35, h + .3), (-hw - .35, h + .3)], (p, q)), "lining")
    B.add("gallery end", block(a - .3, a, floor - .3, h + .3, -hw - .35, hw + .35), "earth")
    for i, c in enumerate(shafts):
        y1 = min(ground(c + d, e) for d in (-r, r) for e in (-r, r)); y2 = max(ground(c + d, e) for d in (-r, r) for e in (-r, r))
        B.add(f"shaft {i + 1}", {"type": "ring", "count": 12, "rOuter": .95, "rInner": r * .9, "height": r4(y2 + .25 - h + .27), "solid": True, "place": [at1(c, h - .27, 0)]}, "lining", "a SHAFT every eighteen metres, sunk to bring up the spoil and let down air" if not i else None)
        R0, hh = (3.6, 1.15) if i != 2 else (3.9, 1.3); y = y1 - .35
        prof = [(.93, .0), (.93, hh + .1), (1.3, hh + .35), (1.9, hh + .1), (2.8, hh * .55 + .1), (R0, 0)]
        B.add(f"spoil {i + 1}", turned(prof, 20, [at1(c, y, 0)]), "spoil", "the SPOIL thrown up round the shaft's mouth, a ring like a crater: it keeps the floods of the winter rain out" if not i else None)
    wx = shafts[1]; wy = ground(wx, 0) + 1.05
    B.add("windlass sleepers", box(.3, 2.6, .22, [at1(wx + d, wy - .15, 0) for d in (-.95, .95)]), "timber"); B.item("windlass", "furniture/windlass", [[wx, wy + .07, 0, 0]], "the windlass over the shaft being cleaned: one man below fills the bucket, two above wind it up")
    B.add("bucket", {"type": "column", "radius": .2, "height": .34, "sides": 10, "at": [at1(wx + .12, -.12, 0)]}, "dark"); B.add("rope", bars([[wx + .12, wy + 1.1, 0, wx + .12, .1, 0]], .03), "timber")
    # the mouth, the channel and the basin it fills
    B.add("mouth", along([(-2.6, -1.2), (-2.6, 1.9), (2.6, 1.9), (2.6, -1.2), (hw, -1.2), (hw, h - .3), (hw * .6, h - .06), (0, h + .05), (-hw * .6, h - .06), (-hw, h - .3), (-hw, -1.2)], (mouth - .6, mouth)), "stone", "THE MOUTH, where the water comes into the light"); B.add("mouth coping", box(.8, 5.4, .16, [at1(mouth - .3, 1.88, 0)]), "stone")
    x2, x3 = 15.0, 22.0
    B.add("channel", along([(-1.1, -1.2), (-1.1, .1), (-hw, .1), (-hw, floor), (hw, floor), (hw, .1), (1.1, .1), (1.1, -1.2)], (mouth, x2)), "stone", "the open channel to the village")
    B.add("basin floor", block(x2, x3, -1.9, -1.6, -3.5, 3.5), "stone"); B.add("basin sides", box(x3 - x2, .5, 2.05, [at1((x2 + x3) / 2, -1.9, s * 3.25) for s in (1, -1)]), "stone", "THE BASIN: the water is stored by night and shared out to the fields by the hour"); B.add("basin end", box(.5, 6.0, 2.05, [at1(x3 - .25, -1.9, 0)]), "stone")
    B.add("basin head", box(.5, 3.0 - hw, 2.05, [at1(x2 + .25, -1.9, s * (3.0 + hw) / 2) for s in (1, -1)]), "stone"); B.add("basin lip", block(x2, x2 + .5, -1.9, floor, -hw, hw), "stone")
    B.water("gallery water", [[(a + x2) / 2 + .25, floor + .22, 0, 0]], kind="sheet", r=r4((x2 - a) / 2 + .25), h=hw, run=[.5, 0]); B.water("lip", [[x2 + .5, floor + .22, 0, Q]], kind="fall", w=2 * hw - .1, h=.3, out=.5); B.water("basin", [[(x2 + x3) / 2, floor - .08, 0, 0]], kind="sheet", r=3.0, h=3.0)
    B.write("A QANAT (kariz, falaj, khettara), the way water is brought to dry country since the first thousand years before our era: a gallery dug from the plain back into the slope until it reaches the water under the mountain's foot, so that the water runs out "
            "by itself, in the dark and without loss. From above it is a row of craters, a shaft every eighteen metres in its ring of spoil; here the last four of them, one with its windlass, and the mouth (+x), the channel and the basin", [[a - .3, -hw - .35, mouth, hw + .35], [mouth, -1.1, x2, 1.1], [x2, -3.5, x3, 3.5]])


if __name__ == "__main__":
    ensure_setup()
    for k, fn in WORKS.items():
        if not sys.argv[1:] or any(a in k for a in sys.argv[1:]): fn()
