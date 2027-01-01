# NINE MORE GOTHIC CATHEDRALS on notre_dame.py's `gothic` and cathedrals.py's helpers (2026-12-26):
#   bourges      1195-1255  five portals, no transept, double aisles running straight round the choir
#   laon         1155-1235  early Gothic: a tower over the crossing, two open west towers with oxen looking out of them, a flat east end
#   rouen        1145-1506  Monet's: the Tour Saint-Romain and the Tour de Beurre, unlike and standing wide, the iron spire of 151 m
#   salisbury    1220-1320  all of one piece; the tallest spire in Britain, 123 m; the screen front
#   lincoln      1192-1311  the great screen front with its Norman recesses, two west towers and a crossing tower that once bore the tallest spire on earth
#   york-minster 1220-1472  the widest of England's Gothic naves, the Great West Window, the central tower of 72 m
#   votivkirche  1856-79    Vienna, Heinrich von Ferstel: two openwork spires of 99 m
#   st-patricks  1858-88    New York, James Renwick: white marble between the skyscrapers, spires of 100 m
#   zagreb       13th c.-1906  Zagreb's, its two spires by Hermann Bolle after the earthquake of 1880
#     python3 code/tools/archgen/cathedrals_gothic.py [name...]
# Axes as notre_dame.py: +z WEST (the front), -z the liturgical east, -x NORTH, +x south.
# MEASURED (Wikipedia, each article): Bourges -- 118 m long inside, 41 wide, the vault 37.15. Laon -- twelve bays of nave, ten of choir, five towers. Rouen -- 151 m.
# Salisbury -- the spire 123 m, the front 33 by 33. Lincoln -- the crossing tower 83 m. York -- the central tower 72 m. Votivkirche -- 99 m. St Patrick's -- 101 by 53 m, the front
# 32 m, spires 100.4 m, 9.8 m wide at the foot. Zagreb -- 108 m. ESTIMATED: the bays' lengths, thicknesses, the fronts' storeys, all openings.
# (cloisters and chapter houses: close.py; the rings of chapels: `chapels`, code/js/arch/gothic.js.) NOT BUILT, at all: the crypts, the sculpture beyond the figures set out below.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import at, r4
from notre_dame import gothic, NOTRE_DAME
import cathedrals as C
from cathedrals import Front, PT, rose, lancets, jambs, kings, fleche
from cathedrals_more import zcross, octagon, pins
from close import cloister, chapter_house

win = lambda w, sill, spr, x=0, **k: {"at": x, "width": w, "sill": sill, "springing": spr, "head": PT(), **k}
ring = lambda x, z, a, b: [(x + s * a, z + t * b) for s in (-1, 1) for t in (-1, 1)]
def enc(w, l, h, x, y, z, ops=(), t=1.2, **k): return {"type": "enclosure", "plan": {"rect": [r4(w), r4(l)]}, "thickness": t, "height": r4(h), "openings": list(ops) if isinstance(ops, tuple) else ops, "glass": False, "at": [at(x, y, z)], **k}
def flat(w, l, x, y, z, h=.5): return {"type": "box", "width": r4(w), "length": r4(l), "height": h, "flatRoof": True, "at": [at(x, y, z)]}
def spire(R, rise, y, pts, about=None, top=.3, pin=(1.0, 3.0, 4.4)):
    return {"type": "component", "use": "components/gothic-spire", "params": {"R": R, "rise": rise, "topR": top, "ribW": .42, "ribD": .3, "gW": r4(R * .58), "gR": r4(R * .93), "gPitch": 64, "pinR": r4(R * 1.07), "pinW": pin[0], "pinH": pin[1], "pinS": pin[2], "finial": 1.5},
            "at": [at(x, y, z) for x, z in pts], **({"_about": about} if about else {})}

def crossing_tower(add, P, y0, stages, w=None, t=1.4, pin=(1.8, 3.2, 5.0), name="crossing tower", about=None, z=None):
    """a square tower standing on the crossing's four walls from y0 (inside the roofs): `stages` [(height, openings)], a string course at each, a parapet and corner pinnacles; returns its top"""
    z = zcross(P) if z is None else z; w = w or P["naveW"] + 2 * P["pierT"]; y = y0
    for k, (h, ops) in enumerate(stages):
        add(f"{name}{'' if not k else f' {k + 1}'}", {**enc(w, w, h, 0, y, z, ops, t), **({"_about": about} if about and not k else {})}); y += h
        add(f"{name} course {k + 1}", enc(w + .7, w + .7, .5, 0, y - .5, z, [], .8))
    add(f"{name} roof", flat(w - .4, w - .4, 0, y - .5, z))
    add(f"{name} parapet", enc(w + .3, w + .3, 1.5, 0, y - .02, z, [], .5)); pins(add, f"{name} pinnacles", *pin, [(a, y, b) for a, b in ring(0, z, w / 2 - .5, w / 2 - .5)])
    return y

def east_end(add, P, eave, ridge, w, sill, spr):
    """the flat east end closed: the wall under the great window, the aisles' ends with a window each up to the lean-to's rake (`eave`, `ridge`: its underside at the
    outer and the inner wall), buttresses between"""
    L = P["bays"] * P["bayLen"] / 2; t = P["pierT"]; xi, xo = P["naveW"] / 2 + t, P["naveW"] / 2 + t + P["aisleW"] + P["aisleT"]; aw = xo - xi
    add("east wall", {"type": "wall", "width": r4(2 * xi), "height": r4(P["spring"] + .02), "thickness": t, "openings": [], "at": [at(0, 0, -L - t / 2, math.pi)], "_about": "the flat EAST END, as the English and Laon liked it"})
    add("east aisle walls", {"type": "wall", "width": r4(aw), "height": r4(eave), "thickness": t, "openings": [win(w, sill, spr, r4(aw / 2 - P["aisleT"] / 4))], "at": [at(s * (xi + xo) / 2, 0, -L - t / 2, math.pi) for s in (-1, 1)]})
    add("east aisle rakes", {"type": "screen", "outline": [[r4(-xo), r4(eave - .02)], [r4(-xi), r4(eave - .02)], [r4(-xi), r4(ridge)]], "t": t, "at": [at(0, 0, -L + t / 2)]})
    add("east aisle rakes south", {"type": "screen", "outline": [[r4(xi), r4(eave - .02)], [r4(xo), r4(eave - .02)], [r4(xi), r4(ridge)]], "t": t, "at": [at(0, 0, -L + t / 2)]})
    top = ridge + 5.0; pts = [(s * (xi - t / 2), -L - t / 2 - .9) for s in (-1, 1)]
    add("east buttresses", {"type": "box", "width": 1.5, "length": 1.9, "height": r4(top), "at": [at(x, 0, z) for x, z in pts]}); pins(add, "east pinnacles", 1.4, 2.4, 3.6, [(x, top - .02, z) for x, z in pts])


# ================================================================ BOURGES
BO = {**NOTRE_DAME, "chapels": {"deep": .4, "sides": 5}, "aisles": 2, "noTransept": True, "vaultY": 38.1, "bays": 13, "bayLen": 6.9, "naveW": 13.4, "aisleW": 12.0, "pierT": 1.5, "aisleT": 1.5, "spring": 11.0, "aisleWin": 3.0, "arcadeH": 18.0, "clearH": 27.0, "frontH": 40.0, "towerW": 13.6, "towerH": 13.0,
      "roofPitch": 54, "towerBays": 1, "crossA": 6, "clerSpring": 6.0, "flyerStages": 2, "portalGables": True, "arm": 0.0, "pierR": 1.05, "pinnacleKinds": [{"h": 2.6, "s": 3.8, "gablets": .5, "crockets": 2}],
      "front": {"h": [17.0, 17.0], "sidePortal": [5.4, 6.4], "towerOut": 4.6, "towerMid": lancets(2, 1.9, 1.3, 2.0, 10.5, glass=False),
                "wall": [{"h": 17.0, "openings": [win(4.2, 0, 6.2, -7.9, glass=False), win(6.6, 0, 7.6, 0, glass=False), win(4.2, 0, 6.2, 7.9, glass=False)]}, {"h": 17.0, "openings": [win(9.6, 1.6, 7.6, tracery=True)]}, {"openings": []}],
                "belfry": {"width": 2.2, "gap": 1.3, "pier": 1.3}, "buttress": [[0, 17, 2.4], [17, 34, 1.6]], "courses": [17.0, 34.0, 40.0], "gable": 9.0}}
def bourges(add, P, A):
    F = Front(BO); doors = [(0, 3.4), (-7.9, 2.2), (7.9, 2.2), (-F.side, 2.7), (F.side, 2.7)]; jambs(add, F, doors, n=1, step=.8, scale=1.2)
    y = F.top
    add("north tower storey", {**enc(12.2, BO["bayLen"] + 1.6, 11.0, -F.side, y, F.tz, lancets(2, 2.0, 1.4, 2.0, 6.6), 1.2), "_about": "THE TOUR DE BEURRE (north, rebuilt 1508-42), a storey higher than the other, 65 m; the south one, the tour sourde, never had a bell"})
    add("north tower storey roof", flat(12.8, BO["bayLen"] + 2.2, -F.side, y + 11.0, F.tz)); pins(add, "north tower pinnacles", 1.5, 2.4, 3.6, [(a, y + 11.45, b) for a, b in ring(-F.side, F.tz, 5.6, 4.0)])
    add("pillar buttress", {**enc(7.0, 6.0, 30.0, F.side + 11.0, 0, F.z - 4.0, [], 1.4), "_about": "THE PILIER BUTANT, the great pier and its arch that hold up the south tower"}); add("pillar buttress roof", {"type": "roof", "form": "hip", "width": 7.0, "length": 6.0, "pitch": 40, "overhang": .2, "at": [at(F.side + 11.0, 30.0, F.z - 4.0)]})


# ================================================================ LAON
LA = {**NOTRE_DAME, "aisles": 1, "vaultY": 23.8, "bays": 18, "bayLen": 5.6, "naveW": 10.4, "aisleW": 5.2, "pierT": 1.4, "aisleT": 1.4, "spring": 5.6, "aisleWin": 2.2, "arcadeH": 10.0, "clearH": 15.0, "frontH": 29.0, "towerW": 11.0, "towerH": 14.5,
      "roofPitch": 50, "towerBays": 1, "crossA": 9, "clerSpring": 2.6, "flyerStages": 1, "portalGables": True, "arm": 14.0, "pierR": .95, "apse": 0, "eastWindow": [{"to": 12.9, "openings": [win(1.9, 6.4, 10.6, x) for x in (-3.2, 0, 3.2)]}, {"openings": [rose(7.6, 17.6)]}], "pinnacleKinds": [{"h": 1.8, "s": 2.6, "gablets": .5, "crockets": 0}],
      "front": {"h": [13.4, 11.2], "portal": [5.6, 6.0], "sidePortal": [4.4, 5.4], "towerOut": 3.6, "mid": rose(8.8, 5.6), "towerMid": lancets(1, 3.0, 1.0, 2.4, 6.6, glass=False), "gallery": lancets(6, .9, .5, .7, 2.5), "towerGallery": lancets(5, .9, .55, .7, 2.5),
                "belfry": {"width": 2.4, "gap": 1.4, "pier": 1.3}, "buttress": [[0, 13.4, 3.4], [13.4, 24.6, 1.6]], "courses": [13.4, 24.6, 29.0], "doors": {"below": 2.2}}}
def laon(add, P, A):
    from meshkit import Mesh
    F = Front(LA); jambs(add, F, [(0, 2.8), (-F.side, 2.2), (F.side, 2.2)], n=2, step=.8, scale=1.1); y = F.top; tw = [(s * F.side, F.tz) for s in (-1, 1)]
    east_end(add, LA, 10.4, 12.3, 2.0, 3.0, 6.0)
    cloister(add, F.body / 2 + 3.6 + 11, 28.0, 22.0, 34.0, walk=3.6, h=4.4, door=[(3, 8)], about="THE CLOISTER (13th century), narrow and long, against the nave's south side")
    octa = lambda nm, pts, yy, R, H, **k: add(nm, {"type": "component", "use": "components/gothic-octagon-stage", "params": {"R": R, "H": H, "t": .6, "low": 1.0, "winW": r4(R * .42), "winSpring": r4(H - 3.4), "glazed": 0}, "build": ["walls", "slab"], "at": [at(x, yy, z) for x, z in pts], **k})
    octa("west tower octagons", tw, y, 4.6, 11.0, _about="THE WEST TOWERS, open to the wind, the ones Villard de Honnecourt drew: 'I have been in many lands, but nowhere have I seen a tower like that of Laon'")
    corner = [(x + a * 4.3, z + b * 3.2) for x, z in tw for a in (-1, 1) for b in (-1, 1)]
    octa("west tower tabernacles", corner, y, 1.5, 9.0)
    # the oxen that hauled the stone up the hill, looking out between the shafts
    def ox(m, x, yy, z, a):
        c, s = math.cos(a), math.sin(a); R = lambda pts: [(x + u * c + w * s, yy + v, z - u * s + w * c) for u, v, w in pts]
        el = lambda w, y0, r, h: R([(r * math.cos(2 * math.pi * k / 10), y0 + h * math.sin(2 * math.pi * k / 10), w) for k in range(10)])
        m.rings([el(-1.5, 1.35, .2, .3), el(-1.2, 1.3, .5, .55), el(-.2, 1.25, .55, .6), el(.7, 1.35, .5, .6), el(1.2, 1.55, .32, .42), el(1.5, 1.7, .3, .34), el(1.95, 1.5, .2, .22), el(2.15, 1.4, .13, .13)])
        for u, w in ((-.33, -1.0), (.33, -1.0), (-.33, .6), (.33, .6)): m.rings([R([(u + d * p, v, w + d * q) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for v, d in ((0, .13), (.5, .11), (1.1, .17))])
        for sg in (-1, 1): m.rings([R([(sg * (.24 + .3 * f) + d * p, 1.95 + .28 * f * f, 1.42 + d * q) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for f, d in ((0, .07), (.6, .055), (1, .02))])
    m = Mesh()
    for x, z in corner:
        s = 1 if x > 0 else -1; ox(m, x, y + 8.95, z, math.atan2(x - s * F.side, z - F.tz))
    add("oxen", {**m.part(), "_about": "THE OXEN, sixteen on the real towers, carved in thanks to the beasts that dragged the stones up the hill"})
    add("tower balustrades", {"type": "component", "use": "components/pinnacle", "params": {"w": .8, "h": 1.0, "s": 1.8}, "at": [at(x + 4.3 * math.cos(q), y + 10.95, z + 4.3 * math.sin(q)) for x, z in tw for q in (math.pi / 8 + k * math.pi / 4 for k in range(8))]})
    # the lantern over the crossing, and the towers on the transept's ends
    ty = crossing_tower(add, LA, 25.0, [(17.0, lancets(2, 2.0, 1.6, 8.4, 13.0))], pin=(1.5, 1.6, 2.6), about="THE LANTERN TOWER over the crossing, light falling from it to the floor")
    add("lantern cap", {"type": "roof", "form": "pyramid", "width": 12.0, "length": 12.0, "pitch": 32, "overhang": 0, "at": [at(0, ty, zcross(LA))]})
    zt = zcross(LA) + LA["bayLen"] * .5; X = F.body / 2 + LA["arm"] - 3.0
    for s, nm, h in ((-1, "north", 13.0), (1, "south", 26.0)):
        w = 9.0; z0 = zcross(LA) + LA["bayLen"] + w / 2 - .8
        add(f"{nm} transept tower", {**enc(w, w, 34.0, s * X, 0, z0, [], 1.4), "_about": f"the {nm} transept tower" + (", the Clock Tower, 60 m" if s > 0 else ", Saint Paul's, unfinished")})
        add(f"{nm} transept belfry", enc(w - .6, w - .6, h, s * X, 34.0, z0, lancets(2, 1.8, 1.2, 2.0, h - 4.5), 1.1)); add(f"{nm} transept tower course", enc(w + .5, w + .5, .5, s * X, 33.5, z0, [], .8))
        add(f"{nm} transept tower roof", flat(w, w, s * X, 34.0 + h, z0)); pins(add, f"{nm} transept pinnacles", 1.3, 1.6, 2.6, [(a, 34.45 + h, b) for a, b in ring(s * X, z0, 3.8, 3.8)])


# ================================================================ ROUEN
RO = {**NOTRE_DAME, "chapels": {"deep": 2.4, "skip": [1, 3], "long": {"2": 16.0}}, "aisles": 1, "vaultY": 28.7, "bays": 15, "bayLen": 6.9, "naveW": 11.3, "aisleW": 6.4, "pierT": 1.6, "aisleT": 1.6, "spring": 7.4, "aisleWin": 3.2, "arcadeH": 12.0, "clearH": 18.0, "frontH": 34.0, "towerW": 12.0, "towerH": 22.0,
      "roofPitch": 58, "towerBays": 1, "crossA": 10, "clerSpring": 3.6, "flyerStages": 1, "portalGables": True, "arm": 9.0, "pierR": 1.05, "pinnacleKinds": [{"h": 3.0, "s": 4.4, "gablets": .5, "crockets": 3}],
      "front": {"h": [16.0, 13.5], "sidePortal": [0, 0], "towerFoot": [], "towerOut": 12.0, "towerMid": lancets(2, 1.8, 1.4, 1.5, 8.5, glass=False), "gallery": [], "belfry": {"width": 2.2, "gap": 1.4, "pier": 1.4},
                "wall": [{"h": 16.0, "openings": [win(4.0, 0, 5.8, -12.2, glass=False), win(6.0, 0, 7.4, 0, glass=False), win(4.0, 0, 5.8, 12.2, glass=False)]}, {"h": 13.5, "openings": [win(2.6, 2.0, 7.4, -12.2), rose(9.2, 6.6), win(2.6, 2.0, 7.4, 12.2)]}, {"openings": []}],
                "buttress": [[0, 16, 1.9], [16, 34, 1.3]], "courses": [16.0, 29.5, 34.0], "gable": 0}}
def rouen(add, P, A):
    F = Front(RO); jambs(add, F, [(0, 3.1), (-12.2, 2.1), (12.2, 2.1)], n=3, step=.8, scale=1.2); y = F.top; q = F.inner
    kings(add, F, 7, 29.8, -q + .4, -5.6, "north kings", 3.2, 1.7); kings(add, F, 7, 29.8, 5.6, q - .4, "south kings", 3.2, 1.7)
    m = C.church.M()
    for x in (-19.0, -15.6, -8.6, -5.4, 5.4, 8.6, 15.6, 19.0): m.pinnacle(x, 34.0, F.z - .9, 1.2, 9.0 if abs(x) < 6 else 6.0)
    for x, w, h in ((0, 9.6, 13.0), (-12.2, 5.6, 8.0), (12.2, 5.6, 8.0)): m.gable(x, 34.0, F.z - .9, w, h, .5, .7)
    add("front lace", {**m.part(), "_about": "THE FRONT'S LACE, open gables and pinnacles over the wall, what Monet painted thirty times over in every light (1892-94)"})
    # (north) the Tour Saint-Romain, Gothic from the ground, under its steep axe-shaped roof; (south) the Tour de Beurre with its octagon crown
    add("saint-romain roof", {"type": "roof", "form": "hip", "width": 12.2, "length": r4(RO["bayLen"] + 3.2), "pitch": 68, "overhang": .3, "at": [at(-F.side, y + .02, F.tz)], "_about": "THE TOUR SAINT-ROMAIN (north, c. 1145, its top 1478), under a hipped roof, 82 m"})
    octagon(add, "beurre crown", F.side, y, F.tz, 4.7, 14.0, "THE TOUR DE BEURRE (south, 1485-1506), paid for, they said, by leave to eat butter in Lent; its eight-sided crown, 75 m", w=2.0)
    pins(add, "beurre pinnacles", 1.6, 5.0, 6.5, [(a, y, b) for a, b in ring(F.side, F.tz, 5.0, 4.0)]); pins(add, "beurre crown pinnacles", 1.0, 1.6, 2.8, [(F.side + 4.5 * math.cos(a), y + 13.9, F.tz + 4.5 * math.sin(a)) for a in (math.pi / 8 + k * math.pi / 4 for k in range(8))])
    # the crossing tower of stone and Alavoine's cast-iron spire on it
    ty = crossing_tower(add, RO, 29.4, [(26.0, lancets(3, 1.8, 1.0, 12.0, 21.0))], pin=(2.0, 5.0, 7.5), about="THE LANTERN TOWER, stone, 13th to 16th century"); z = zcross(RO)
    add("iron spire", {"type": "open-spire", "R": 6.6, "rise": 84.0, "topR": .7, "rows": 16, "rib": .5, "bar": .2, "finial": 6.0, "at": [at(0, ty, z)], "_about": "THE SPIRE of Jean-Antoine Alavoine (1823-76), 740 tonnes of cast iron, 151 m: the tallest building in the world until Cologne's, and still the tallest church in France"})
    octagon(add, "spire turret bases", 0, 0, 0, 1.6, 9.2); add("spire turrets", spire(1.7, 15.0, ty + 9.0, ring(0, z, 6.0, 6.0), "its four turrets of iron and copper", .12, (.5, 1.2, 1.8)))
    # (octagon() places one: the four stand on the tower's corners)
    return {"spire turret bases": [at(a, ty - .1, b) for a, b in ring(0, z, 6.0, 6.0)]}


# ================================================================ SALISBURY
SA = {**NOTRE_DAME, "aisles": 1, "westTowers": False, "vaultY": 25.6, "bays": 19, "bayLen": 6.0, "naveW": 10.4, "aisleW": 5.6, "pierT": 1.4, "aisleT": 1.4, "spring": 6.6, "aisleWin": 2.8, "arcadeH": 11.0, "clearH": 17.0, "frontH": 27.0, "towerW": 1.0, "towerH": 0.0,
      "roofPitch": 56, "towerBays": 0, "crossA": 10, "clerSpring": 3.0, "flyerStages": 1, "arm": 15.0, "pierR": .95, "apse": 0, "eastWindow": [{"openings": [win(1.9, 8.4, 15.6, -2.9), win(2.4, 8.4, 18.6, 0), win(1.9, 8.4, 15.6, 2.9)]}], "transeptRose": False, "pinnacleKinds": [{"h": 1.6, "s": 2.4, "gablets": .5, "crockets": 0}],
      "front": {"h": [11.0, 13.0], "sidePortal": [0, 0], "towerOut": 5.4,
                "wall": [{"h": 11.0, "openings": [win(3.0, 0, 3.6, -7.4, glass=False), win(5.0, 0, 5.4, 0, glass=False), win(3.0, 0, 3.6, 7.4, glass=False)]}, {"h": 13.0, "openings": [win(2.4, 1.2, 7.4, -3.1), win(3.0, 1.2, 9.0, 0), win(2.4, 1.2, 7.4, 3.1)]}, {"openings": []}], "courses": [11.0, 24.0]}}
def salisbury(add, P, A):
    from statuary import row, FACE_PZ, capped
    F = Front(SA); H = F.half; z = F.z
    east_end(add, SA, 11.7, 13.8, 2.4, 3.0, 7.0)
    # the screen: a gable over the middle, stair turrets at the ends with their spirelets, saints in rows across it
    add("west gable", {"type": "screen", "outline": [[-6.4, 26.9], [6.4, 26.9], [0, 38.5]], "t": 1.4, "at": [at(0, 0, z - .6)], "_about": "the gable over the west window"})
    add("front turrets", {"type": "enclosure", "plan": {"rect": [5.0, 5.0]}, "thickness": 1.0, "height": 29.0, "openings": [], "at": [at(s * (H + 1.9), 0, z - 1.8) for s in (-1, 1)], "_about": "the turrets that end the screen, stairs inside"})
    add("front turret spires", spire(2.4, 9.0, 29.0, [(s * (H + 1.9), z - 1.8) for s in (-1, 1)], None, .1, (.7, 1.4, 2.4))); add("front turret caps", {"type": "box", "width": 5.4, "length": 5.4, "height": .4, "at": [at(s * (H + 1.9), 28.7, z - 1.8) for s in (-1, 1)]})
    pins(add, "middle turrets", 1.7, 9.0, 6.5, [(s * 6.9, 24.0, z - .6) for s in (-1, 1)])
    add("front buttresses", {"type": "box", "width": 1.5, "length": 1.7, "height": 24.0, "at": [at(s * x, 0, z + .8) for s in (-1, 1) for x in (4.7, 10.2)]})
    for i, (y, sc, xs) in enumerate(((6.9, 1.15, (12.0, 13.6, 15.2)), (11.9, 1.25, (6.2, 7.5, 8.8, 11.8, 13.4, 15.0)), (18.0, 1.25, (6.2, 7.5, 8.8, 11.8, 13.4, 15.0)))):
        pts = [(s * x, y, z + .42) for x in xs for s in (-1, 1) if x < H - .4]
        add(f"saints ledge {i + 1}", {"type": "box", "width": 1.0, "length": 1.4, "height": .35, "at": [at(a, y - .33, z + .15) for a, _, _ in pts], **({"_about": "SAINTS, prophets and martyrs in tiers across the screen, as at Wells; most of today's were carved from 1867"} if not i else {})})
        add(f"saints canopies {i + 1}", {"type": "roof", "form": "pyramid", "width": 1.1, "length": 1.0, "pitch": 62, "overhang": 0, "at": [at(a, y + 2.1 * sc, z + .4) for a, _, _ in pts]})
        for k, v in capped(row(f"saint {i + 1}", pts, kind=["man", "man", "woman"], pose=["stand", "blessing", "offering"], style="gothic", stone="limestone", scale=sc, face=FACE_PZ, hold=[{"R": "items/tools/book"}, {}, {"R": "items/tools/staff"}])).items(): add(k, v)
    # the tower and THE SPIRE
    y = crossing_tower(add, SA, 26.8, [(17.5, lancets(3, 1.6, .9, 9.0, 13.6)), (15.5, lancets(3, 1.6, .9, 3.0, 11.0))], w=13.0, pin=(2.0, 5.5, 7.0), about="THE TOWER over the crossing (c. 1310-20), 6,500 tonnes that bent the piers beneath it")
    zc = zcross(SA); add("great spire", spire(5.9, 57.0, y, [(0, zc)], "THE SPIRE, 123 m, the tallest in Britain; its stone shell is 20 cm thick at the top and the scaffold it was built from still stands inside", .3, (1.1, 3.4, 5.0)))
    # beside it, on the south: the cloister and the chapter house
    cw = 55.0; cx = F.body / 2 + 3.6 + cw / 2; cz = zc + SA["bayLen"] + 2.6 + cw / 2
    cloister(add, cx, cz, cw, cw, walk=5.5, h=5.2, bay=4.6, door=[(3, cw / 2 - 9), (2, -4)], tracery=4, about="THE CLOISTER (c. 1270), 55 m a side, the largest in Britain -- built for the look of it: no monks ever lived here")
    chapter_house(add, cx + 4, cz - cw / 2 - 9.9, 9.6, 8, h=12.6, rise=9.0, door=0, about="THE CHAPTER HOUSE (1263-84), eight-sided, 17.7 m across, its vault on one pillar; the best kept of the four copies of MAGNA CARTA is shown in it")
    # the lesser, eastern transept
    ze = -F.L / 2 + 4.5 * SA["bayLen"]; ew = 7.6
    for s, nm in ((-1, "north"), (1, "south")):
        add(f"{nm} choir transept", {"type": "enclosure", "plan": {"rect": [11.0, r4(ew + 2)]}, "thickness": 1.3, "height": 19.0, "openings": [], "faces": {"1" if s > 0 else "3": [{"at": x, "width": 1.6, "sill": 3.0, "springing": 13.0, "head": PT()} for x in (-2.4, 0, 2.4)]}, "at": [at(s * (F.body / 2 + 5.4), 0, ze)], **({"_about": "THE CHOIR TRANSEPTS, the second, smaller pair"} if s < 0 else {})})
        add(f"{nm} choir transept roof", {"type": "roof", "form": "gable", "width": r4(ew + 2), "length": 11.0, "pitch": 54, "overhang": .2, "at": [at(s * (F.body / 2 + 5.4), 19.0, ze, math.pi / 2)]})


# ================================================================ LINCOLN
LI = {**NOTRE_DAME, "aisles": 1, "westTowers": False, "vaultY": 27.3, "bays": 17, "bayLen": 7.4, "naveW": 11.6, "aisleW": 6.0, "pierT": 1.5, "aisleT": 1.5, "spring": 6.6, "aisleWin": 3.0, "arcadeH": 11.0, "clearH": 16.0, "frontH": 27.0, "towerW": 1.0, "towerH": 0.0,
      "roofPitch": 54, "towerBays": 0, "crossA": 8, "clerSpring": 2.4, "flyerStages": 1, "arm": 15.0, "pierR": 1.0, "apse": 0, "eastWindow": [{"openings": [{**win(8.2, 7.6, 16.4), "tracery": 4}]}], "transeptRose": True, "pinnacleKinds": [{"h": 2.0, "s": 3.0, "gablets": .5, "crockets": 0}],
      "front": {"h": [20.0, 7.0], "sidePortal": [0, 0], "towerOut": 13.2,
                "wall": [{"h": 10.6, "openings": [{"at": x, "width": w, "sill": 0, "springing": sp, "head": {"profile": "semicircular"}, "glass": False} for x, w, sp in ((-11.0, 3.4, 5.0), (0, 5.0, 6.0), (11.0, 3.4, 5.0))]}, {"h": 9.4, "openings": [win(5.6, .8, 3.4)]}, {"openings": []}], "courses": [20.0]}}
def lincoln(add, P, A):
    F = Front(LI); z = F.z; H = F.half
    east_end(add, LI, 12.8, 15.1, 2.6, 3.0, 7.6)
    cx, cz = -(F.body / 2 + 10.9 + 1 + 16), zcross(LI) - LI["bayLen"] - 3 - 15
    cloister(add, cx, cz, 32.0, 30.0, door=[(1, 10), (2, 0)], walk=4.0, h=4.8, about="THE CLOISTER (c. 1295), north of the choir's own transept; the north walk fell and Wren built the library there (1674)")
    chapter_house(add, cx, cz - 15 - 10.2, 9.8, 10, h=13.5, rise=13.0, door=0, about="THE CHAPTER HOUSE (1220-35), the first of the many-sided ones, ten sides round one pillar; Edward I held his parliament in it in 1301")
    # THE NORMAN RECESSES: three tall arched niches the first church's front was made of, kept in the middle of the Gothic screen
    def arch(w, spr, t0=1.0, n=12): return [(w / 2 * math.cos(math.pi * k / n), spr + w / 2 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    out = [(-15.6, 0), (-15.6, 23.0), (15.6, 23.0), (15.6, 0)]
    for x, w, spr in ((11.0, 5.6, 14.0), (0, 8.6, 17.0), (-11.0, 5.6, 14.0)): out += [(x + w / 2, 0)] + [(x + a, b) for a, b in arch(w, spr)] + [(x - w / 2, 0)]
    add("norman front", {"type": "screen", "outline": [[r4(a), r4(b)] for a, b in out[::-1]], "t": 2.6, "at": [at(0, 0, z + 1.28)], "_about": "THE NORMAN RECESSES of Remigius's church (1072-92): three deep round-headed niches round the doors, the oldest part of the front"})
    add("norman frieze", {"type": "box", "width": 1.6, "length": .3, "height": .9, "at": [at(x, 8.2, z + 1.38) for x in (-14.7, -6.8, 6.8, 14.7)], "_about": "the frieze of c. 1145, tales of the Bible"})
    for i, (y, xs) in enumerate(((2.0, (17.6, 20.0, 22.4)), (8.6, (17.6, 20.0, 22.4)), (15.0, (17.6, 20.0, 22.4)))):
        fr = []
        for x in xs: fr += [[x - 1.0, y, z + .12, x - 1.0, y + 3.2, z + .12], [x - 1.0, y + 3.2, z + .12, x, y + 4.8, z + .12], [x, y + 4.8, z + .12, x + 1.0, y + 3.2, z + .12]]
        fr += [[xs[-1] + 1, y, z + .12, xs[-1] + 1, y + 3.2, z + .12]]; fr += [[-a, b, c, -d, e, f] for a, b, c, d, e, f in fr]
        add(f"blind arcade {i + 1}", {**C.rails(fr, .16), **({"_about": "the BLIND ARCADES of the screen (c. 1230-50), row on row"} if not i else {})})
    kings(add, F, 11, 23.4, -15.0, 15.0, "gallery kings", 2.5, 1.35)
    add("west gable", {"type": "screen", "outline": [[-6.6, 26.9], [6.6, 26.9], [0, 38.0]], "t": 1.2, "at": [at(0, 0, z - .8)]})
    add("front turrets", {"type": "column", "radius": 2.7, "height": 31.0, "sides": 8, "at": [at(s * (H + 1.2), 0, z - 1.6, math.pi / 8) for s in (-1, 1)], "_about": "the stair turrets at the ends, a bishop on the one and the Swineherd of Stow, who gave his silver, on the other"})
    add("front turret spires", spire(2.5, 11.0, 31.0, [(s * (H + 1.2), z - 1.6) for s in (-1, 1)], None, .1, (.7, 1.4, 2.4)))
    # the west towers, behind the screen, over the nave's first aisle bays
    x = F.body / 2 - 4.6; zt = z - 9.6; w = 10.4; tw = [(s * (x + .8), zt) for s in (-1, 1)]
    # (their feet stand in the aisles' first bays, open to the aisle before and behind and to the nave; the wall towards the nave stands on the nave's own)
    fw = r4(w - 1.2); aisle = {"at": 0, "width": 5.0, "sill": 0, "springing": 6.6, "glass": False, "head": {"profile": "pointed", "spread": .8}}; nave = {"at": 0, "width": 7.0, "sill": 0, "springing": 13.0, "glass": False, "head": {"profile": "pointed", "spread": .8}}
    for s, nm in ((-1, "north"), (1, "south")):
        fx = x + .8 + .6; way = LI["naveW"] / 2 + LI["pierT"] + LI["aisleW"] / 2 - fx
        add(f"{nm} west tower foot", {**enc(fw, w, 24.0, s * fx, 0, zt, [], 1.4), "glass": True, "interior": True, "faces": {"0": [{**aisle, "at": r4(s * way)}], "2": [{**aisle, "at": r4(-s * way)}], "3" if s > 0 else "1": [nave], "1" if s > 0 else "3": lancets(1, 1.8, 0, 5.0, 12.0)}, **({"_about": "THE NORMAN FEET of the west towers, down to the ground"} if s < 0 else {})})
    add("west towers", {**enc(w, w, 63.0, 0, 0, 0, [], 1.4), "at": [at(a, 24.0, b) for a, b in tw], "height": 14.0, "openings": lancets(4, 1.0, .7, 6.0, 10.4), "_about": "THE WEST TOWERS (c. 1370-1400 on Norman feet), 63 m"})
    add("west tower belfries", {**enc(w - .5, w - .5, 21.0, 0, 0, 0, lancets(2, 2.0, 1.4, 2.0, 15.4), 1.2), "at": [at(a, 38.0, b) for a, b in tw]})
    add("west tower roofs", {**flat(w, w, 0, 0, 0), "at": [at(a, 59.0, b) for a, b in tw]}); pins(add, "west tower pinnacles", 1.6, 2.4, 3.0, [(p, 59.45, q) for a, b in tw for p, q in ring(a, b, 4.5, 4.5)])
    crossing_tower(add, LI, 26.4, [(18.0, lancets(4, 1.3, .7, 11.0, 15.0)), (33.0, lancets(2, 2.8, 1.6, 4.0, 24.0))], w=15.0, pin=(2.2, 3.4, 4.6), about="THE CROSSING TOWER, 83 m (1307-11); until its spire of lead blew down in 1548 it stood about 160 m, taller than the Great Pyramid")
    ze = -F.L / 2 + 4.2 * LI["bayLen"]
    for s, nm in ((-1, "north"), (1, "south")):
        add(f"{nm} choir transept", {"type": "enclosure", "plan": {"rect": [11.0, 11.0]}, "thickness": 1.3, "height": 18.5, "openings": [], "faces": {"1" if s > 0 else "3": lancets(3, 1.5, 1.0, 3.0, 12.6)}, "at": [at(s * (F.body / 2 + 5.4), 0, ze)], **({"_about": "THE CHOIR TRANSEPTS of St Hugh's church (1192)"} if s < 0 else {})})
        add(f"{nm} choir transept roof", {"type": "roof", "form": "gable", "width": 11.0, "length": 11.0, "pitch": 54, "overhang": .2, "at": [at(s * (F.body / 2 + 5.4), 18.5, ze, math.pi / 2)]})


# ================================================================ YORK
YO = {**NOTRE_DAME, "aisles": 1, "vaultY": 31.5, "bays": 17, "bayLen": 8.2, "naveW": 14.6, "aisleW": 7.0, "pierT": 1.7, "aisleT": 1.7, "spring": 6.8, "aisleWin": 3.6, "arcadeH": 14.0, "clearH": 20.0, "frontH": 34.0, "towerW": 12.0, "towerH": 22.0,
      "roofPitch": 40, "towerBays": 1, "crossA": 8, "clerSpring": 3.2, "flyerStages": 1, "portalGables": True, "arm": 13.0, "pierR": 1.1, "apse": 0, "eastWindow": [{"openings": [{**win(9.6, 7.8, 19.4), "tracery": 4}]}], "transeptRose": False, "pinnacleKinds": [{"h": 2.8, "s": 4.0, "gablets": .5, "crockets": 2}],
      "front": {"h": [11.0, 21.5], "portal": [5.4, 5.0], "sidePortal": [3.4, 4.6], "towerOut": 1.6, "mid": {**win(8.4, .8, 13.0), "tracery": 4}, "towerMid": lancets(1, 4.0, 1.0, 2.5, 14.0), "gallery": [], "belfry": {"width": 2.6, "gap": 1.2, "pier": 1.2},
                "buttress": [[0, 11, 2.2], [11, 34, 1.6], [34, 52, .9]], "courses": [11.0, 32.5], "gable": 6.0, "doors": {"below": 1.8}}}
def york(add, P, A):
    F = Front(YO); jambs(add, F, [(0, 2.7), (-F.side, 1.7), (F.side, 1.7)], n=2, step=.75, scale=1.0); y = F.top
    east_end(add, YO, 13.5, 16.2, 3.4, 3.0, 8.0)
    chapter_house(add, -(F.body / 2 + 15), zcross(YO) - YO["bayLen"] - 13.2, 9.8, 8, h=16.0, rise=18.0, door=0, pillar=False, about="THE CHAPTER HOUSE (1260s-1296), eight-sided, its vault of oak needing no pillar: 'as the rose is the flower of flowers, so is this the house of houses'")
    pins(add, "tower corner pinnacles", 1.6, 4.4, 5.0, [(p, y, q) for s in (-1, 1) for p, q in ring(s * F.side, F.tz, 5.1, 4.7)], "the pinnacles of the two west towers (1432-74), 60 m")
    crossing_tower(add, YO, 31.4, [(20.0, lancets(3, 1.6, 1.0, 13.0, 17.0)), (20.6, lancets(2, 3.6, 1.8, 2.4, 14.6))], w=19.0, pin=(1.8, .9, 1.4), about="THE CENTRAL TOWER (1420-72), 72 m, the largest lantern tower in Britain")


# ================================================================ VOTIVKIRCHE
VO = {**NOTRE_DAME, "chapels": {"deep": 2.0}, "aisles": 1, "vaultY": 28.7, "bays": 9, "bayLen": 6.4, "naveW": 11.0, "aisleW": 5.6, "pierT": 1.3, "aisleT": 1.3, "spring": 7.6, "aisleWin": 3.0, "arcadeH": 12.0, "clearH": 18.0, "frontH": 32.0, "towerW": 10.4, "towerH": 16.0,
      "roofPitch": 58, "towerBays": 1, "crossA": 5, "clerSpring": 4.2, "flyerStages": 1, "portalGables": True, "arm": 9.0, "pierR": .9, "pinnacleKinds": [{"sides": 8, "h": 2.8, "s": 4.2, "gablets": .5, "crockets": 3}],
      "front": {"h": [14.6, 13.0], "portal": [5.2, 6.6], "sidePortal": [3.8, 5.4], "towerOut": 2.4, "mid": rose(8.0, 6.6), "towerMid": lancets(1, 3.0, 1.0, 2.0, 8.2), "gallery": lancets(5, .9, .5, .7, 2.6), "towerGallery": lancets(3, 1.2, .7, .7, 2.6), "belfry": {"width": 2.0, "gap": 1.1, "pier": 1.1, "wimperg": {"pitch": 62, "coping": .3, "depth": .3}},
                "buttress": [[0, 14.6, 1.9], [14.6, 32, 1.4], [32, 44, .8]], "courses": [14.6, 27.6, 32.0], "gable": 9.0, "doors": {"below": 2.2}}}
def votiv(add, P, A):
    F = Front(VO); jambs(add, F, [(0, 2.6), (-F.side, 1.9), (F.side, 1.9)], n=2, step=.8, scale=1.1); y = F.top
    for s, nm in ((-1, "north"), (1, "south")):
        x = s * F.side; octagon(add, f"{nm} octagon", x, y, F.tz, 4.5, 17.0, "THE TOWERS' OCTAGONS, open work" if s < 0 else None, w=1.9)
        add(f"{nm} spire", {"type": "open-spire", "R": 4.3, "rise": 34.0, "topR": .25, "rows": 9, "rib": .36, "bar": .14, "finial": 2.6, "at": [at(x, y + 16.95, F.tz)], **({"_about": "THE SPIRES, 99 m, stone lace after Cologne's and Freiburg's; the church a thanks for the emperor Franz Joseph's escape from a knife in 1853"} if s < 0 else {})})
        add(f"{nm} spire gables", {**spire(4.4, 34.0, y + 16.9, [(x, F.tz)], None, .2, (.8, 2.4, 3.6)), "build": ["gables", "pinnacles"]})
    pins(add, "tower pinnacles", 1.5, 6.0, 7.0, [(p, y, q) for s in (-1, 1) for p, q in ring(s * F.side, F.tz, 4.3, 3.8)])
    fleche(add, A, 7.0, 20.0, 1.9, 3.8)


# ================================================================ ST PATRICK'S
SP = {**NOTRE_DAME, "chapels": {"deep": 1.0, "skip": [0, 1, 3, 4], "long": {"2": 9.0}}, "aisles": 1, "vaultY": 34.7, "bays": 13, "bayLen": 6.6, "naveW": 14.6, "aisleW": 7.2, "pierT": 1.3, "aisleT": 1.3, "spring": 9.0, "aisleWin": 3.4, "arcadeH": 14.0, "clearH": 21.0, "frontH": 36.0, "towerW": 10.4, "towerH": 18.0,
      "roofPitch": 52, "towerBays": 1, "crossA": 7, "clerSpring": 5.4, "flyerStages": 1, "portalGables": True, "arm": 7.0, "pierR": .95, "transeptRose": False, "pinnacleKinds": [{"h": 2.6, "s": 3.8, "gablets": .5, "crockets": 2}],
      "front": {"h": [15.6, 14.0], "portal": [6.0, 6.6], "sidePortal": [4.0, 5.8], "towerOut": .3, "mid": rose(8.0, 7.0), "towerMid": lancets(1, 3.6, 1.0, 2.0, 9.0), "gallery": lancets(6, .9, .45, 1.0, 3.8), "towerGallery": lancets(3, 1.2, .7, 1.0, 3.6), "belfry": {"width": 1.9, "gap": 1.1, "pier": 1.2, "wimperg": {"pitch": 62, "coping": .3, "depth": .3}},
                "buttress": [[0, 15.6, 1.8], [15.6, 36, 1.2], [36, 50, .7]], "courses": [15.6, 29.6, 36.0], "gable": 11.0, "doors": {"below": 2.2}}}
def patrick(add, P, A):
    F = Front(SP); y = F.top
    for s, nm in ((-1, "north"), (1, "south")):
        x = s * F.side; octagon(add, f"{nm} octagon", x, y, F.tz, 4.4, 13.0, "THE OCTAGONS of the towers" if s < 0 else None, w=1.9, g=0)
        add(f"{nm} spire", spire(4.3, 32.0, y + 13.0, [(x, F.tz)], "THE SPIRES (1888), 100.4 m: until about 1930 nothing round them stood higher" if s < 0 else None, .2, (.9, 2.6, 4.0)))
    pins(add, "tower pinnacles", 1.5, 5.6, 6.4, [(p, y, q) for s in (-1, 1) for p, q in ring(s * F.side, F.tz, 4.2, 3.9)])


# ================================================================ ZAGREB
ZA = {**NOTRE_DAME, "aisles": 1, "vaultY": 25.7, "bays": 9, "bayLen": 6.8, "naveW": 11.4, "aisleW": 7.0, "pierT": 1.5, "aisleT": 1.5, "spring": 6.4, "aisleWin": 2.8, "arcadeH": 13.0, "clearH": 18.0, "frontH": 32.0, "towerW": 13.0, "towerH": 22.0,
      "roofPitch": 58, "towerBays": 1, "crossA": 5, "clerSpring": 1.4, "flyerStages": 1, "portalGables": True, "arm": 0.0, "noTransept": True, "pierR": 1.05, "ambulatory": False, "chancelBays": 2, "sideApse": 3, "pinnacleKinds": [{"h": 1.8, "s": 2.8, "gablets": .5, "crockets": 0}],
      "front": {"h": [15.0, 12.0], "portal": [6.2, 7.0], "sidePortal": [0, 0], "towerFoot": [win(2.8, 3.4, 9.4)], "towerOut": 3.6, "mid": rose(6.6, 5.0), "towerMid": lancets(1, 3.4, 1.0, 2.0, 7.4), "gallery": [], "belfry": {"width": 2.4, "gap": 1.4, "pier": 1.4, "wimperg": {"pitch": 62, "coping": .3, "depth": .3}},
                "buttress": [[0, 15, 2.2], [15, 32, 1.6], [32, 48, 1.0]], "courses": [15.0, 27.0, 32.0], "gable": 12.0, "doors": {"below": 2.4}}}
def zagreb(add, P, A):
    F = Front(ZA); jambs(add, F, [(0, 3.1)], n=3, step=.85, scale=1.2); y = F.top
    for s, nm in ((-1, "north"), (1, "south")):
        x = s * F.side; octagon(add, f"{nm} octagon", x, y, F.tz, 5.2, 12.0, "the towers' octagons" if s < 0 else None, w=2.0)
        add(f"{nm} spire", {"type": "open-spire", "R": 4.9, "rise": 39.0, "topR": .3, "rows": 10, "rib": .42, "bar": .16, "finial": 2.6, "at": [at(x, y + 11.95, F.tz)], **({"_about": "THE SPIRES of Hermann Bolle (1880-1906), 108 m, the tallest buildings in Croatia (taken down in part after the earthquake of 2020)"} if s < 0 else {})})
        add(f"{nm} spire gables", {**spire(5.0, 39.0, y + 11.9, [(x, F.tz)], None, .2, (.9, 2.6, 4.0)), "build": ["gables", "pinnacles"]})
    pins(add, "tower pinnacles", 1.7, 5.0, 6.6, [(p, y, q) for s in (-1, 1) for p, q in ring(s * F.side, F.tz, 5.4, 4.0)])
    # THE BISHOP'S WALLS against the Ottomans (1512-21), round three sides: the fourth, before the front, was pulled down in 1906
    X, Z0, Z1, H = 44.0, F.z - 14.0, F.z - 116.0, 9.0; Q = math.pi / 2; slit = lambda w, n: [{"at": w * (k + .5) / n, "width": .5, "sill": 5.6, "springing": 6.6, "head": {"profile": "semicircular"}, "glass": False} for k in range(n)]
    for nm, w, p in (("north", Z0 - Z1, at(-X, 0, (Z0 + Z1) / 2, -Q)), ("south", Z0 - Z1, at(X, 0, (Z0 + Z1) / 2, Q)), ("east", 2 * X, at(0, 0, Z1, 2 * Q))):
        add(f"{nm} bishop's wall", {"type": "wall", "width": w, "height": H, "thickness": 1.8, "openings": slit(w, 12), "at": [p], **({"_about": "THE BISHOP'S WALLS (1512-21), Renaissance, raised round the cathedral against the Ottomans"} if nm == "north" else {})})
    pts = [(s * X, z) for s in (-1, 1) for z in (Z0, (Z0 + Z1) / 2, Z1)]
    add("wall towers", {"type": "enclosure", "plan": {"sides": 20, "radius": 6.4}, "thickness": 1.4, "height": 12.5, "glass": False, "openings": [], "faces": {str(k): [{"at": 0, "width": .7, "sill": 8.4, "springing": 9.6, "head": {"profile": "semicircular"}}] for k in range(0, 20, 4)}, "courses": [{"y": 7.0, "h": .4, "out": .2, "profile": "band"}, {"y": 11.9, "h": .6, "out": .4, "profile": "band"}], "at": [at(a, 0, b) for a, b in pts], "_about": "their round towers under cones of tile"})
    add("wall tower roofs", {"type": "dome", "sides": 20, "radius": 7.1, "thickness": 0, "cap": False, "head": {"profile": "trigonal", "rise": 7.0}, "at": [at(a, 12.5, b) for a, b in pts], "standsOn": ["wall towers"]})


W = lambda *c: list(c)
WHITE = W("#e6e3da", "#d9d5ca", "#efece4", "#bdb8ab"); OOLITE = W("#cdbf9f", "#bfb08f", "#dacdb0", "#a29474"); GREYST = W("#c3bda9", "#b4ae99", "#d1cbb8", "#979079")
ALL = {
    "bourges": ("Bourges Cathedral", BO, bourges, dict(stone=W("#d2c6aa", "#c4b799", "#dfd4bb", "#a69a7c"), inside=W("#ddd3bb", "#d0c5ab", "#e7dfca", "#b7ac91"), webs=C.CREAM, ribs=C.RIB, roof=("roofs/slate", "slate"), glass="chartres"),
        "BOURGES CATHEDRAL (Saint-Etienne, 1195-c. 1255), without a transept: nave, choir and double aisles in one sweep. MEASURED (Wikipedia): 118 m long inside, 41 m wide, the vault 37.15 m, the inner aisles 21.3 and the outer 8.6 m high, five portals on the front. WELL KNOWN: the Last Judgement over the middle door, two unlike towers, the flyers in long steep flights, the pilier butant at the south tower. ESTIMATED: bays of 6.9 m, the storeys. NOT BUILT: the inner aisles standing higher than the outer (the two are of one height here), the portals' reliefs, the crypt, the astronomical clock."),
    "laon": ("Laon Cathedral", LA, laon, dict(stone=W("#cfc7b2", "#c1b8a1", "#dcd5c3", "#a39a83"), inside=W("#d9d1bc", "#cbc3ad", "#e4ddcb", "#b1a88f"), webs=C.CREAM, ribs=C.RIB, roof=("roofs/slate", "slate"), glass="chartres"),
        "LAON CATHEDRAL (Notre-Dame, c. 1155-1235), early Gothic on its hill, five towers of the seven meant. MEASURED (Wikipedia): twelve bays of nave, ten of choir (18 longer ones here), a square east end, the lantern tower over the crossing. WELL KNOWN: the west front's deep porches and rose, the open west towers with their oxen, the vault at 24 m. ESTIMATED: bays of 5.6 m, the towers' heights (56 m west). NOT BUILT: the gallery over the aisles, the transept chapels."),
    "rouen": ("Rouen Cathedral", RO, rouen, dict(stone=W("#cbc4b2", "#bbb39f", "#d8d2c3", "#9a927e"), inside=W("#d6cfbd", "#c8c0ac", "#e1dbcb", "#aea690"), webs=C.CREAM, ribs=C.RIB, roof=("roofs/sheet metal", "lead"), glass="paris", extra=[{"parts": ["iron spire", "spire turrets", "spire turret bases"], "pattern": "materials/paint", "palette": W("#5d6a66", "#53605c", "#687571", "#454f4c")}]),
        "ROUEN CATHEDRAL (Notre-Dame, 1145-1506), the one Monet painted. MEASURED (Wikipedia): the spire 151 m, the tallest building in the world 1876-80; the Tour Saint-Romain 82 m, the Tour de Beurre 75 m. WELL KNOWN: the wide front with unlike towers standing outside the nave, the lace of open gables over it, the iron spire by Alavoine. ESTIMATED: bays of 6.9 m, the vault (28 m), the storeys. NOT BUILT: the false galleries over the arcade, the booksellers' court, the Lady chapel's tombs."),
    "salisbury": ("Salisbury Cathedral", SA, salisbury, dict(stone=GREYST, inside=W("#d2cab4", "#c4bba4", "#ded7c4", "#a9a088"), webs=C.CREAM, ribs=C.RIB, roof=("roofs/sheet metal", "lead"), glass="paris", extra=[{"parts": [f"saints canopies {i}" for i in (1, 2, 3)], "pattern": "stone/ashlar fine", "palette": GREYST}]),
        "SALISBURY CATHEDRAL (St Mary, 1220-58, the tower and spire c. 1310-30), Early English, built in one campaign. MEASURED (Wikipedia): the spire 123 m, the tallest in Britain, the front 33 m high and wide. WELL KNOWN: the screen front with rows of saints, two pairs of transepts, a flat east end, ten bays of nave. ESTIMATED: bays of 6 m, the vault (25.6 m), the storeys. NOT BUILT: the low Trinity Chapel, the scaffold in the spire, the clock of 1386."),
    "lincoln": ("Lincoln Cathedral", LI, lincoln, dict(stone=OOLITE, inside=W("#d6caac", "#c8bb9b", "#e2d8be", "#ad9f7f"), webs=C.CREAM, ribs=C.RIB, roof=("roofs/sheet metal", "lead"), glass="cologne"),
        "LINCOLN CATHEDRAL (St Mary, begun 1072, rebuilt from 1192), which with its spire was for two centuries the tallest building in the world. MEASURED (Wikipedia): the crossing tower 83 m. WELL KNOWN: the screen front round three Norman recesses, two west towers of 63 m behind it, two pairs of transepts, the roses called the Dean's and the Bishop's Eye. ESTIMATED: bays of 7.4 m, the vault (25 m), the screen (53 m wide). NOT BUILT: the crazy vaults of St Hugh's choir, the Angel Choir's angels and the Imp, Wren's library."),
    "york-minster": ("York Minster", YO, york, dict(stone=W("#dbd3bc", "#cdc5ac", "#e6dfcc", "#b1a88d"), inside=W("#ded7c3", "#d1c9b4", "#e8e2d2", "#b8b099"), webs=C.CREAM, ribs=C.RIB, roof=("roofs/sheet metal", "lead"), glass="cologne"),
        "YORK MINSTER (St Peter, the present church c. 1220-1472), magnesian limestone, half of England's medieval stained glass in it. MEASURED (Wikipedia): the central tower 72 m. WELL KNOWN: the Great West Window with its heart, two west towers of 60 m, the widest Gothic nave in England, a flat east end. ESTIMATED: bays of 8.2 m, the vault (30 m, of timber in the real one), the storeys. NOT BUILT: the chapter house's vestibule, the choir screen with its kings, the transepts' towers, the undercroft; the Five Sisters are one window here, the Great East Window (23.7 by 9.4 m in truth) 20 m high."),
    "votivkirche": ("Votivkirche", VO, votiv, dict(stone=W("#d5cbb3", "#c7bca2", "#e1d9c5", "#a99e84"), inside=W("#d8ceb6", "#cabfa5", "#e4dcc8", "#ada287"), webs=W("#3f5f8f", "#385683", "#4a6c9d", "#2f4970"), ribs=C.RIB, roof=("roofs/slate", "slate"), glass="cologne"),
        "VOTIVKIRCHE, Vienna (Heinrich von Ferstel, 1856-79), after the cathedrals of France, on the Ringstrasse. MEASURED (Wikipedia): the towers 99 m. WELL KNOWN: two openwork spires, the gabled portals under the rose, a ring of chapels, the painted vaults. ESTIMATED: bays of 6.4 m, the vault (28 m), the storeys. NOT BUILT: the patterned roof tiles, the tomb of Niklas Salm."),
    "st-patricks": ("St. Patrick's Cathedral, New York", SP, patrick, dict(stone=WHITE, inside=W("#e2ddcf", "#d5cfc0", "#ebe7dc", "#bdb6a5"), webs=C.CREAM, ribs=C.RIB, roof=("roofs/slate", "slate"), glass="paris"),
        "ST PATRICK'S CATHEDRAL, New York (James Renwick Jr., 1858-79, the spires 1888), white marble on Fifth Avenue. MEASURED (Wikipedia): 101 m long, 53 m across the transepts, the front 32 m, the towers 9.8 m wide at the foot, 100.4 m to the spires' tips. WELL KNOWN: the rose of 7.9 m, the bronze doors under gables. ESTIMATED: bays of 6.6 m, the storeys, the vault (34 m, of plaster in the real one). NOT BUILT: the towers round it."),
    "zagreb": ("Zagreb Cathedral", ZA, zagreb, dict(stone=W("#cfc6b0", "#c0b79f", "#dcd4c1", "#a0977f"), inside=W("#d8d0bb", "#cac1ab", "#e3dcca", "#afa58d"), webs=C.CREAM, ribs=C.RIB, roof=("roofs/sheet metal", "copper"), glass="cologne"),
        "ZAGREB CATHEDRAL (the Assumption and Sts Stephen and Ladislaus, begun after the Mongols in 1242; remade by Hermann Bolle after the earthquake of 1880). MEASURED (Wikipedia): the towers 108 m. WELL KNOWN: a hall-like nave between aisles near its height, three apses, two spires of open work. ESTIMATED: bays of 6.8 m, the vault, the storeys. ESTIMATED: the bishop's walls' course and heights. NOT BUILT: the damage of 2020."),
}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL:
        name, P, more, fin, about = ALL[k]; C.finish(k, name, f"{name} (code/tools/archgen/cathedrals_gothic.py): its stone, its roof, its glass.", **fin)
        def add_(add, P_, A, more=more):
            keep = {}; r = more(lambda n, d: (keep.__setitem__(n, d), add(n, d)), P_, A) or {}
            for n, places in r.items(): keep[n]["at"] = places
        gothic(k, name, about, {**P, "front": dict(P["front"]), "pinnacleKinds": list(P["pinnacleKinds"])}, fleche=False, more=add_); print(k)
