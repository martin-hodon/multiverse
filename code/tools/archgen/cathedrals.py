# THE GREAT GOTHIC CATHEDRALS on notre_dame.py's `gothic` (2026-12-26): each its own numbers, front, towers, stone and glass.
#   reims        1211-1345  the kings of France crowned here: gabled portals, the rose, the gallery of kings over it, two open towers of 81 m
#   amiens       1220-88    the tallest complete nave in France, 42.3 m; the kings under the rose; a lead-covered fleche to 112.7 m
#   chartres     1194-1220  the Royal Portal between two towers, a plain stone spire (105 m, c. 1160) and a flamboyant one (113 m, 1513); its blue glass
#   strasbourg   1176-1439  red Vosges sandstone: the front behind its harp strings of stone, one spire, 142 m, the world's tallest building until 1874
#     python3 code/tools/archgen/cathedrals.py [name...]
# Axes as notre_dame.py: +z WEST (the front), -z the liturgical east, -x NORTH, +x south.
# MEASURED (Wikipedia, each article): Reims -- towers 81 m, choir fleche 18 m. Amiens -- vault 42 m, fleche 112.70 m. Chartres -- vault 36 m, seven bays of nave after a
# narthex of two, four of choir, towers 105 and 113 m, west rose 12 m. Strasbourg -- nave 61.5 m long, 16 m wide, 32.6 m high, aisles 10.41 m wide, 19 m high, rose 13.6 m,
# spire 142 m. WELL KNOWN: the bays' and the fronts' order. ESTIMATED: the bays' lengths, wall and pier thicknesses, the fronts' storeys, all openings, the transepts' reach.
# NOT BUILT, at all four: the crypts, the sculpture beyond the figures set out below.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import at, index_add, r4, write_json
import church
from notre_dame import gothic, NOTRE_DAME
from ravenna import rails
from statuary import row, FACE_PZ, capped

PT = lambda s=1.0: {"profile": "pointed", "spread": s}
CIRCLE = {"profile": "semicircular"}
rose = lambda d, y: {"at": 0, "width": d, "sill": y, "springing": y, "head": CIRCLE, "foot": CIRCLE, "tracery": True}
lancets = lambda n, w, gap, sill, spr, **k: {"pattern": str(n), "width": w, "gap": gap, "pier": gap, "sill": sill, "springing": spr, "head": PT(), **k}


class Front:
    """the front's own numbers, as gothic() lays them out: `side` a tower's middle, `half` the front's half width, `z` its face"""
    def __init__(self, P):
        F = P["front"]; body = P["naveW"] + 2 * P["pierT"] + 2 * P["aisleW"] + 2 * P["aisleT"]; self.body = body
        self.side = body / 2 - P["towerW"] / 2 - .5 + F.get("towerOut", 0); self.half = self.side + P["towerW"] / 2; self.inner = self.side - P["towerW"] / 2
        self.L = P["bays"] * P["bayLen"]; self.z = self.L / 2 + 3; self.top = P["frontH"] + P["towerH"]; self.tz = self.z - (P["towerBays"] * P["bayLen"] + 3) / 2


def jambs(add, F, doors, y=1.9, scale=1.35, n=3, step=1.05):
    """the saints standing on either side of each door, on a ledge, a canopy over them; doors [(x, half width)]"""
    pts = [(x + s * (w + .55 + step * k), y, F.z + .42) for x, w in doors for s in (-1, 1) for k in range(n)]
    for k, v in capped(row("jamb saint", pts, kind=["man", "man", "woman"], pose=["stand", "blessing", "prayer", "offering"], style="gothic", stone="limestone", scale=scale, face=FACE_PZ, hold=[{"R": "items/tools/book"}, {}, {"R": "items/tools/staff"}, {}, {"L": "items/tools/scroll"}])).items(): add(k, v)
    B = lambda yy, h, d: {"type": "box", "width": r4(step * n + .1), "length": d, "height": h, "at": [at(x + s * (w + .55 + step * (n - 1) / 2), yy, F.z + d / 2 - .05) for x, w in doors for s in (-1, 1)]}
    add("jamb plinths", {**B(-.02, y + .02, .95), "_about": "the saints at the doors, on their plinth, a canopy to each"}); add("jamb canopies", B(y + 1.95 * scale, .55, 1.0))
    add("jamb canopy gables", {"type": "roof", "form": "pyramid", "width": .8, "length": .8, "pitch": 62, "overhang": 0, "at": [at(px, y + 1.95 * scale + .53, F.z + .42) for px, _, _ in pts]})


def kings(add, F, n, y, x0, x1, name="kings", h=3.2, scale=1.75):
    """a row of n kings under a pointed arcade from x0 to x1, on their ledge"""
    w = (x1 - x0) / n; W, m = x1 - x0, (x0 + x1) / 2
    add(f"{name} ledge", {"type": "box", "width": r4(W), "length": 1.0, "height": .4, "at": [at(m, y - .4, F.z + .45)], "_about": "THE GALLERY OF KINGS"})
    out = [(x0, h + .8), (x1, h + .8), (x1, h - .1)]
    for i in range(n): b = x1 - i * w; out += [(b - w / 2, h + .32), (b - w, h - .1)]
    add(f"{name} arcade", {"type": "screen", "outline": [[r4(a), r4(b)] for a, b in out], "t": 1.05, "at": [at(0, y, F.z + .95)]})
    add(f"{name} colonnettes", {"type": "column", "radius": .11, "height": h - .1, "sides": 6, "at": [at(x0 + i * w, y, F.z + .8) for i in range(n + 1)]})
    for k, v in capped(row(name[:-1] if name.endswith("s") else name, [(x0 + (i + .5) * w, y, F.z + .5) for i in range(n)], kind="man", style="gothic", stone="limestone", scale=scale, face=FACE_PZ)).items(): add(k, v)


def fleche(add, A, H, cap, R=2.6, sink=2.5, z=None, name="fleche", about="the fleche over the crossing, timber under lead"):
    add(name, {"type": "component", "use": "components/domed-tower", "params": {"sides": 8, "R": R, "H": H, "t": .3, "cap": "trigonal", "capRise": cap, "capR": r4(R * 1.12), "drumR": r4(R * .8), "drumH": 2.5, "kok": .3, "finial": 2.5, "glazed": 0},
               "build": ["tower", "drum", "cap", "finial"], "atop": "church", "atopLevel": "ridge", "at": [[0, -sink, A["zCross"] if z is None else z, 0]], "_about": about})


# ================================================================ REIMS
R = {**NOTRE_DAME, "chapels": {"deep": 2.4, "long": {"2": 2.5}}, "aisles": 1, "vaultY": 38.0, "bays": 15, "bayLen": 7.3, "naveW": 13.0, "aisleW": 6.6, "pierT": 1.6, "aisleT": 1.6, "spring": 12.0, "aisleWin": 3.8, "arcadeH": 17.0, "clearH": 27.0, "frontH": 50.0, "towerW": 14.0, "towerH": 31.0,
     "roofPitch": 58, "towerBays": 1, "crossA": 10, "clerSpring": 6.4, "flyerStages": 1, "portalGables": True, "arm": 8.5, "pierR": 1.0,
     "pinnacleKinds": [{"sides": 8, "h": 3.4, "s": 4.8, "gablets": .55, "crockets": 3, "attendants": .28}],
     "front": {"h": [21, 19], "portal": [7.6, 8.6], "sidePortal": [6.0, 7.6], "towerOut": 5.6, "mid": rose(12.0, 9.0),
               "towerMid": lancets(2, 2.7, 1.3, 1.5, 12.0, glass=False), "gallery": [], "towerSide": [], "belfry": {"width": 3.0, "gap": 1.5, "pier": 1.4, "wimperg": {"pitch": 62, "coping": .35, "depth": .3}},
               "buttress": [[0, 21, 2.2], [21, 40, 1.5], [50, 72, .8]], "courses": [21.0, 40.0, 50.0], "doors": {"below": 2.4}}}
def reims(add, P, A):
    F = Front(R); jambs(add, F, [(0, 3.8), (-F.side, 3.0), (F.side, 3.0)], n=3, step=.85)
    # (sixty-three on the real front and towers: twenty-one across the west face here, Clovis baptised in the middle)
    q = R["towerW"] / 2 - 1.9
    kings(add, F, 9, 41.2, -F.inner + .3, F.inner - .3, "gallery kings", 3.9, 2.1)
    kings(add, F, 6, 41.2, -F.side - q, -F.side + q, "north kings", 3.9, 2.1); kings(add, F, 6, 41.2, F.side - q, F.side + q, "south kings", 3.9, 2.1)
    fleche(add, A, 5.0, 11.0, 2.0, 2.2, r4(-F.L / 2 + 1.5), about="the CLOCHER A L'ANGE on the choir's roof, 18 m of timber and lead, a gilt angel once turning on it")
    add("tower corner pinnacles", {"type": "component", "use": "components/pinnacle", "params": {"w": 1.7, "h": 3.4, "s": 4.6}, "at": [at(s * F.side + a * (R["towerW"] / 2 - .9), F.top, F.tz + b * ((R["bayLen"] + 3) / 2 - .9)) for s in (-1, 1) for a in (-1, 1) for b in (-1, 1)], "_about": "the corners of the towers, meant to carry spires"})


# ================================================================ AMIENS
AM = {**NOTRE_DAME, "aisles": 1, "apse": 7, "chapels": {"deep": 2.6, "long": {"3": 7.0}}, "vaultY": 42.3, "bays": 13, "bayLen": 7.6, "naveW": 13.0, "aisleW": 7.0, "pierT": 1.6, "aisleT": 1.6, "spring": 13.8, "aisleWin": 3.8, "arcadeH": 20.0, "clearH": 30.0, "frontH": 48.5, "towerW": 11.6, "towerH": 15.0,
      "roofPitch": 58, "towerBays": 1, "crossA": 7, "clerSpring": 8.5, "flyerStages": 1, "portalGables": True, "arm": 8.0, "pierR": 1.0,
      "pinnacleKinds": [{"h": 3.0, "s": 4.4, "gablets": .5, "crockets": 3}],
      "front": {"h": [28.6, 13.4], "portal": [8.8, 9.6], "sidePortal": [6.2, 7.6], "towerOut": 3.6, "mid": rose(11.0, 6.9), "towerMid": lancets(2, 2.2, 1.0, 1.5, 9.0, glass=False),
                "gallery": lancets(6, 1.3, .7, .9, 3.9), "towerGallery": lancets(3, 1.5, .8, .9, 3.9), "belfry": {"width": 2.3, "gap": 1.1, "pier": 1.1},
                "buttress": [[0, 20, 2.6], [20, 42, 1.6]], "courses": [19.6, 28.6, 42.0, 48.5], "doors": {"below": 2.8}}}
def amiens(add, P, A):
    F = Front(AM); jambs(add, F, [(0, 4.4), (-F.side, 3.1), (F.side, 3.1)], n=2, step=.95)
    q = AM["towerW"] / 2 - 1.5
    kings(add, F, 8, 23.6, -F.inner + .3, F.inner - .3, "gallery kings", 3.7, 1.95); kings(add, F, 5, 23.6, -F.side - q, -F.side + q, "north kings", 3.7, 1.95); kings(add, F, 5, 23.6, F.side - q, F.side + q, "south kings", 3.7, 1.95)
    fleche(add, A, 13.0, 41.0, 3.1, 3.4, about="THE FLECHE over the crossing (1529-33): a ship's work of chestnut under lead, 112.7 m to the cock")
    d = AM["bayLen"] + 3
    add("north tower storey", {"type": "enclosure", "plan": {"rect": [r4(AM["towerW"] - 1.2), r4(d - 1.2)]}, "thickness": 1.0, "height": 5.6, "openings": lancets(3, 1.3, .8, 1.2, 3.2), "glass": False, "at": [at(-F.side, F.top + .02, F.tz)], "_about": "the NORTH TOWER goes a storey higher than the south (1402)"})
    for nm, sx, y, w in (("north", -1, F.top + 5.6, AM["towerW"] - 1.2), ("south", 1, F.top + 1.4, AM["towerW"] + .2)):
        l = d - 1.2 if sx < 0 else d + .2
        add(f"{nm} tower roof", {"type": "roof", "form": "hip", "width": r4(w), "length": r4(l), "pitch": 48, "overhang": .2, "at": [at(sx * F.side, y - .02, F.tz)]})


# ================================================================ CHARTRES
CH = {**NOTRE_DAME, "apse": 7, "chapels": {"deep": 1.2, "long": {"1": 2.2, "3": 2.6, "5": 2.2}}, "aisles": 1, "vaultY": 37.1, "bays": 15, "bayLen": 7.0, "naveW": 14.8, "aisleW": 6.8, "pierT": 1.6, "aisleT": 1.7, "spring": 9.6, "arcadeH": 15.0, "clearH": 25.0, "frontH": 38.0, "towerW": 15.0, "towerH": 16.0,
      "roofPitch": 52, "towerBays": 1, "crossA": 8, "clerSpring": 6.4, "flyerStages": 1, "arm": 12.0, "pierR": 1.15,
      "pinnacleKinds": [{"h": 2.4, "s": 2.4, "gablets": .6, "crockets": 0}],
      "front": {"h": [19.5, 14.5], "sidePortal": [0, 0], "towerFoot": [], "towerOut": 7.6, "mid": rose(12.0, 7.2),
                "wall": [{"h": 9.0, "openings": [{"at": q, "width": w, "sill": 0, "springing": s, "head": PT(.7), "glass": False} for q, w, s in ((-5.0, 3.2, 4.4), (0, 4.0, 4.8), (5.0, 3.2, 4.4))]},
                         {"h": 10.5, "openings": [{"at": q, "width": w, "sill": .9, "springing": s, "head": PT(.7)} for q, w, s in ((-4.7, 2.6, 6.4), (0, 3.4, 7.0), (4.7, 2.6, 6.4))]},
                         {"h": 14.5, "openings": [rose(12.0, 7.2)]}, {"openings": []}],
                "towerMid": lancets(2, 1.6, 1.8, 2.0, 7.0, glass=False), "belfry": {"width": 2.4, "gap": 1.6, "pier": 1.4},
                "buttress": [[0, 19.5, 1.7], [19.5, 34, 1.2]], "courses": [9.0, 19.5, 34.0, 38.0], "gable": 9.0}}
def chartres(add, P, A):
    F = Front(CH); doors = [(-5.0, 1.6), (0, 2.0), (5.0, 1.6)]
    # THE ROYAL PORTAL (c. 1145): kings and queens of Judah tall as the columns they stand before, Christ in majesty over the middle door
    pts = [(x + s * (w + .3), 1.5, F.z + .3) for x, w in doors for s in (-1, 1)] + [(s * 7.5, 1.5, F.z + .3) for s in (-1, 1)]
    for k, v in capped(row("column figure", pts, kind=["man", "woman"], pose="stand", style="gothic", stone="limestone", scale=1.5, face=FACE_PZ, hold=[{"R": "items/tools/book"}, {}, {"L": "items/tools/scroll"}])).items(): add(k, v)
    add("column figure plinths", {"type": "column", "radius": .3, "height": 1.52, "sides": 8, "at": [at(x, -.02, z) for x, y, z in pts], "_about": "THE ROYAL PORTAL: the kings and queens of Judah, tall and still as columns"})
    add("column figure canopies", {"type": "column", "radius": .36, "height": .9, "sides": 8, "at": [at(x, 4.5, z) for x, y, z in pts]})
    def arc(w, spr, n=8): c = .7 * w / 2; r = w / 2 + c; a = math.acos(c / r); return [(-c + r * math.cos(a * k / n), spr + r * math.sin(a * k / n)) for k in range(n + 1)]
    for i, ((x, w), (q, ww, s)) in enumerate(zip(doors, ((-5.0, 3.2, 4.4), (0, 4.0, 4.8), (5.0, 3.2, 4.4)))):
        h = arc(ww - .05, s); t = [(ww / 2 - .02, s - .9)] + h + [(-a, b) for a, b in h[-2::-1]] + [(-ww / 2 + .02, s - .9)]
        add(f"tympanum {i + 1}", {"type": "screen", "outline": [[r4(a), r4(b)] for a, b in t], "t": .4, "at": [at(x, 0, F.z - .9)], "_about": "the tympana: the Ascension, Christ in majesty, the Virgin enthroned" if i == 0 else None} if i == 0 else {"type": "screen", "outline": [[r4(a), r4(b)] for a, b in t], "t": .4, "at": [at(x, 0, F.z - .9)]})
        for k in range(2):
            o, n = arc(ww - .02 + .55 * k, s), arc(ww + .5 + .55 * k, s); ring = n + [(-a, b) for a, b in n[-2::-1]] + [(-a, b) for a, b in o[:-1]] + o[::-1]
            if k == 0: add(f"archivolt {i + 1}", {"type": "screen", "outline": [[r4(a), r4(b)] for a, b in ring], "t": .3, "at": [at(x, 0, F.z + .22)]})
    kings(add, F, 16, 34.3, -F.inner + .2, F.inner - .2, "gallery kings", 2.7, 1.45)
    # THE TWO SPIRES: the old one plain and steep, scaled in stone like a fish; the new one flamboyant (Jehan de Beauce, 1507-13)
    y = F.top
    add("south octagon", {"type": "component", "use": "components/gothic-octagon-stage", "params": {"R": 6.6, "H": 8.0, "t": .9, "low": 1.2, "winW": 2.2, "winSpring": 3.6, "glazed": 0}, "build": ["walls"], "at": [at(F.side, y, F.tz)], "_about": "THE OLD TOWER (c. 1145-65)"})
    add("south spire", {"type": "component", "use": "components/gothic-spire", "params": {"R": 6.5, "rise": 43.5, "topR": .35, "ribW": .5, "ribD": .3, "gW": 3.4, "gR": 5.6, "gPitch": 64, "pinR": 6.9, "pinW": 1.0, "pinH": 3.0, "pinS": 4.0, "finial": 1.6}, "at": [at(F.side, y + 8.0, F.tz)], "_about": "its spire, plain stone, 105 m"})
    add("north octagon", {"type": "component", "use": "components/gothic-octagon-stage", "params": {"R": 6.0, "H": 17.0, "t": .8, "low": 2.0, "winW": 2.6, "winSpring": 10.6, "glazed": 0, "lights": 2}, "build": ["walls", "slab"], "at": [at(-F.side, y, F.tz)], "_about": "THE NEW TOWER, its flamboyant crown by Jehan de Beauce (1507-13)"})
    add("north spire", {"type": "component", "use": "components/gothic-spire", "params": {"R": 4.9, "rise": 41.0, "topR": .3, "ribW": .5, "ribD": .35, "gW": 3.6, "gR": 5.2, "gPitch": 66, "pinR": 6.2, "pinW": 1.1, "pinH": 4.4, "pinS": 6.5, "finial": 1.8}, "at": [at(-F.side, y + 17.0, F.tz)], "_about": "its spire, 113 m"})
    add("north tower pinnacles", {"type": "component", "use": "components/pinnacle", "params": {"w": 1.7, "h": 6.0, "s": 7.5}, "at": [at(-F.side + a * 6.4, y, F.tz + b * 4.0) for a in (-1, 1) for b in (-1, 1)]})


# ================================================================ STRASBOURG
ST = {**NOTRE_DAME, "aisles": 1, "vaultY": 33.2, "bays": 11, "bayLen": 8.6, "naveW": 14.4, "aisleW": 9.4, "pierT": 1.6, "aisleT": 1.6, "spring": 8.2, "arcadeH": 16.0, "clearH": 23.0, "frontH": 46.0, "towerW": 17.0, "towerH": 20.0,
      "roofPitch": 55, "towerBays": 1, "crossA": 8, "clerSpring": 2.0, "flyerStages": 1, "portalGables": True, "arm": 9.0, "pierR": 1.15, "ambulatory": False, "chancelBays": 0, "sideApse": 0, "transeptRose": True,
      "pinnacleKinds": [{"sides": 8, "h": 2.6, "s": 4.2, "gablets": .5, "crockets": 3}],
      "front": {"h": [19.5, 20.5], "portal": [8.0, 8.6], "sidePortal": [6.6, 7.6], "towerOut": 6.4, "mid": rose(13.6, 9.6), "towerMid": lancets(2, 3.0, 2.2, 1.5, 13.0, glass=False), "gallery": [],
                "parapets": False, "belfry": {"width": 3.4, "gap": 2.4, "pier": 2.0}, "buttress": [[0, 19.5, 2.4], [19.5, 46, 1.7], [46, 64, 1.1]], "courses": [19.5, 40.0, 46.0], "doors": {"below": 2.6}}}
def strasbourg(add, P, A):
    F = Front(ST); jambs(add, F, [(0, 4.0), (-F.side, 3.3), (F.side, 3.3)], n=3, step=.9)
    from cathedrals_gothic import zcross
    zc = zcross(ST); eight = lambda R, **k: {"type": "enclosure", "plan": {"sides": 8, "radius": R}, "glass": False, "at": [at(0, 40.0, zc, math.pi / 8)], **k}
    add("Klotz tower", eight(8.6, thickness=1.2, height=17.0, tiers=[{"h": 9.5, "openings": []}, {"h": 7.5, "openings": [{"at": s * 1.6, "width": 1.5, "sill": 1.0, "springing": 4.4, "head": {"profile": "semicircular"}} for s in (-1, 1)]}], courses=[{"y": 9.3, "h": .4, "out": .3, "profile": "band"}, {"y": 16.4, "h": .6, "out": .45, "profile": "band"}], _about="THE KLOTZ TOWER over the crossing (1878-79), neo-Romanesque, eight-sided under a cone of copper"))
    add("Klotz tower roof", {"type": "dome", "sides": 8, "radius": 9.2, "thickness": 0, "cap": False, "head": {"profile": "trigonal", "rise": 10.5}, "at": [at(0, 57.0, zc, math.pi / 8)], "standsOn": ["Klotz tower"]})
    # THE HARP: Erwin's front stands behind a second one of thin shafts and gables, free of the wall
    strings, z = [], F.z + 1.15
    for s in (-1, 1):
        for k in range(12):
            x = s * F.side - 5.9 + 11.8 * k / 11; strings.append([x, 20.0, z, x, 38.4, z])
        for y in (20.0, 26.0, 32.0, 38.4): strings.append([s * F.side - 6.0, y, z, s * F.side + 6.0, y, z])
        for k in range(11): x = s * F.side - 5.9 + 11.8 * k / 11; m = 11.8 / 11; strings += [[x, 38.3, z, x + m / 2, 39.6, z], [x + m, 38.3, z, x + m / 2, 39.6, z]]
    for k in range(24):                                                                     # (and a ring of cusps free before the rose)
        a, b = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24; strings.append([7.4 * math.cos(a), 29.1 + 7.4 * math.sin(a), z, 7.4 * math.cos(b), 29.1 + 7.4 * math.sin(b), z])
        if k % 2 == 0: strings.append([7.4 * math.cos(a), 29.1 + 7.4 * math.sin(a), z, 6.7 * math.cos(a), 29.1 + 6.7 * math.sin(a), z])
    add("harp strings", {**rails(strings, .11), "_about": "THE HARP STRINGS: a second front of slender shafts, standing free before the wall"})
    ties = [[s * F.side - 5.9 + 11.8 * k / 11, y, F.z - .1, s * F.side - 5.9 + 11.8 * k / 11, y, z] for s in (-1, 1) for k in (0, 4, 7, 11) for y in (20.0, 26.0, 32.0, 38.4)] + [[7.3 * math.cos(a), 29.1 + 7.3 * math.sin(a), F.z - .1, 7.3 * math.cos(a), 29.1 + 7.3 * math.sin(a), z] for a in (k * math.pi / 4 for k in range(8))]
    add("harp ties", rails(ties, .08))
    q = 6.4; kings(add, F, 12, 41.0, -F.inner + .3, F.inner - .3, "apostles", 3.6, 1.9)
    # the belfry built between the towers after 1365, so that the front is one great block up to its platform, 66 m
    w = 2 * F.inner + .2
    add("middle belfry", {"type": "wall", "width": r4(w), "height": ST["towerH"], "thickness": 3.0, "openings": [{"at": x, "width": 3.6, "sill": 4.0, "springing": 11.5, "head": PT(), "glass": False} for x in (r4(w / 2 - 3.3), r4(w / 2 + 3.3))], "at": [at(0, ST["frontH"], F.z)],
        "_about": "THE BELFRY between the towers (after 1365), which made the front one block"})
    add("middle belfry back", {"type": "wall", "width": r4(w), "height": ST["towerH"], "thickness": 1.0, "openings": [], "at": [at(0, ST["frontH"], F.tz * 2 - F.z + 1.4)]})
    add("platform", {"type": "box", "width": r4(w + 1.0), "length": r4(ST["bayLen"] + 3 - .4), "height": .5, "walked": True, "at": [at(0, F.top - .5, F.tz)], "_about": "THE PLATFORM, 66 m up, where Goethe cured himself of his fear of heights"})
    zb = F.tz * 2 - F.z; W2, D2 = F.half + .2, F.z - zb
    add("platform parapet", {"type": "box", "width": r4(2 * W2), "length": .4, "height": 1.3, "at": [at(0, F.top - .02, F.z), at(0, F.top - .02, zb)]}); add("platform parapet ends", {"type": "box", "width": .4, "length": r4(D2), "height": 1.3, "at": [at(s * (W2 - .2), F.top - .02, F.tz) for s in (-1, 1)]})
    # the octagon (Ulrich von Ensingen, 1399-1419) with its four stair turrets, and the spire of Johannes Hueltz (1439)
    X = -F.side; y = F.top
    add("octagon", {"type": "component", "use": "components/gothic-octagon-stage", "params": {"R": 6.4, "H": 34.0, "t": .9, "low": 3.0, "winW": 3.0, "winSpring": 23.0, "glazed": 0, "lights": 2}, "build": ["walls", "slab"], "at": [at(X, y, F.tz)], "_about": "THE OCTAGON of Ulrich von Ensingen (1399-1419), a cage of tall windows"})
    tr = [(X + a * 5.6, F.tz + b * 5.2) for a in (-1, 1) for b in (-1, 1)]
    add("stair turrets", {"type": "component", "use": "components/gothic-octagon-stage", "params": {"R": 1.55, "H": 33.0, "t": .28, "low": 2.0, "winW": .7, "winSpring": 28.0, "glazed": 0}, "build": ["walls", "slab"], "at": [at(x, y, z) for x, z in tr], "_about": "the four stair turrets, standing free beside it"})
    add("stair turret spires", {"type": "component", "use": "components/pinnacle", "params": {"w": 2.4, "h": 1.0, "s": 6.0}, "at": [at(x, y + 32.9, z) for x, z in tr]})
    add("spire", {"type": "open-spire", "R": 6.0, "rise": 38.0, "topR": .5, "rows": 9, "rib": .5, "bar": .2, "finial": 3.6, "at": [at(X, y + 33.95, F.tz)], "_about": "THE SPIRE of Johannes Hueltz of Cologne, finished in 1439: 142 m, the tallest building in the world from 1647 to 1874"})
    add("spire steps", {"type": "component", "use": "components/pinnacle", "params": {"w": .9, "h": 2.2, "s": 2.6}, "at": [at(X + (6.0 - .143 * h) * math.cos(a), y + 33.9 + h, F.tz + (6.0 - .143 * h) * math.sin(a)) for h in (0, 7.6, 15.2) for a in (math.pi / 8 + k * math.pi / 4 for k in range(8))], "_about": "the stair turrets that climb the spire's eight ribs"})


def finish(key, name, about, stone, inside, webs, ribs, roof, glass, floor=("floors/flagstones", "limestone"), dome=None, extra=()):
    church.VAULTS[key] = (webs, ribs, floor); sp = {"pattern": "stone/ashlar", "palette": stone}
    rules = [*extra, *([{"parts": ["Klotz tower roof"], "pattern": "roofs/sheet metal", "palette": "copper"}] if key == "strasbourg" else []), {"parts": "kind:glass", "opening": "round", "map": "opening", "pattern": "glass/rose chartres" if key != "strasbourg" else "glass/rose stone 16", "palette": glass}, {"parts": "kind:glass", "opening": "head", "map": "opening", "pattern": "glass/tracery diaper", "palette": glass}]
    tall = ["saint peter", "medallion stack", "saint bishop", "window passion", "saint virgin", "medallion story", "saint king", "window jesse"]
    rules += [{"parts": "kind:glass", "opening": "tall", "nth": [8, i], "map": "opening", "turn": 90, "pattern": f"glass/{g}", "palette": glass} for i, g in enumerate(tall)]
    rules += [{"parts": "kind:glass", "opening": "short", "nth": [2, i], "map": "opening", "pattern": f"glass/{g}", "palette": glass} for i, g in enumerate(("medallion annunciation", "medallion majesty"))]
    rules += [{"parts": "kind:glass", "pattern": "painted/stained glass", "palette": "stained"},
              {"parts": ["jamb canopy gables"], "pattern": "stone/ashlar fine", "palette": stone} if key != "chartres" else None, {"parts": "kind:roof", "surface": "roof", "pattern": roof[0], "palette": roof[1]}, {"parts": ["fleche"], "pattern": "roofs/sheet metal", "palette": "lead"} if key in ("reims", "amiens") else None,
              {"parts": "kind:dome", "surface": "roof", "pattern": "stone/ashlar fine", "palette": stone},
              {"surface": "floor", "side": "in", "pattern": floor[0], "palette": floor[1]}, {"surface": "floor", "pattern": "floors/flagstones", "palette": "granite"},
              {"parts": ["towers", "west front"], **sp}, {"side": "in", "pattern": "stone/ashlar", "palette": inside}, sp]
    write_json(f"assets/finishes/{key}.json", {"name": name, "building": f"architecture/{key}", "_about": about, "stone": {"color": stone[0] if isinstance(stone, list) else "#cfc5ae", "accent": stone[1] if isinstance(stone, list) else "#b5ab94", "pat": "ashlar"}, "rules": [r for r in rules if r]})
    index_add(("Architecture", f"architecture/{key}"), ("Finishes", f"finishes/{key}"))


CREAM = ["#e0d5bc", "#d4c8ad", "#e9dfc9", "#c0b498"]; RIB = ["#c4b897", "#b7ab8a", "#d0c5a6", "#a09474"]
ALL = {
    "reims": ("Reims Cathedral", R, reims, dict(stone=["#d3c5a3", "#c5b693", "#dfd3b6", "#a89a78"], inside=["#d6caac", "#c9bc9c", "#e0d6bb", "#b0a384"], webs=CREAM, ribs=RIB, roof=("roofs/sheet metal", "lead"), glass="chartres"),
              "REIMS CATHEDRAL (Notre-Dame, begun 1211, the towers finished in the 15th century), where the kings of France were crowned. MEASURED (Wikipedia): the towers 81 m, the choir's angel fleche 18 m. WELL KNOWN: ten bays of nave, the vault at 38 m, the gabled portals with the rose over them and the gallery of kings over all. ESTIMATED: bays of 7.3 m, thicknesses, the storeys' heights, the openings. NOT BUILT: most of its 2,300 statues, the stained-glass tympana."),
    "amiens": ("Amiens Cathedral", AM, amiens, dict(stone=["#cfc4ab", "#c0b59b", "#dbd1ba", "#a3987e"], inside=["#dcd2ba", "#d0c5ab", "#e6ddc9", "#b8ad92"], webs=CREAM, ribs=RIB, roof=("roofs/slate", "slate"), glass="paris", floor=("floors/octagon and dot", ["#e2dccb", "#3a3a3c", "#eee9da", "#55555a"])),
               "AMIENS CATHEDRAL (Notre-Dame, 1220-88; the towers 14th century), the tallest complete Gothic nave in France. MEASURED (Wikipedia): the vault 42 m, the fleche 112.70 m. WELL KNOWN: seven bays of nave, three deep porches, the kings under the rose, towers of unequal height. ESTIMATED: bays of 7.6 m, thicknesses, the front's storeys. NOT BUILT: the labyrinth, the quatrefoils of the portals' bases."),
    "chartres": ("Chartres Cathedral", CH, chartres, dict(stone=["#c4bca4", "#b5ac93", "#d2cab4", "#989078"], inside=["#d8cfb8", "#ccc2a9", "#e2dac6", "#b4aa8f"], webs=CREAM, ribs=["#e6dfcd", "#dad2be", "#efe9da", "#c2b9a2"], roof=("roofs/sheet metal", "copper"), glass="chartres"),
                 "CHARTRES CATHEDRAL (Notre-Dame, 1194-1220, its front c. 1145). MEASURED (Wikipedia): the vault 36 m, the towers 105 m (south, Romanesque) and 113 m (north, flamboyant, 1513), the west rose 12 m, seven bays of nave, four of choir. WELL KNOWN: the Royal Portal's three doors under three lancets and the rose, the kings above, the green copper roof on its iron frame (1837). ESTIMATED: bays of 7 m, thicknesses, the towers' storeys. NOT BUILT: the transepts' porches and towers, the choir screen, the labyrinth, the second ambulatory."),
    "strasbourg": ("Strasbourg Cathedral", ST, strasbourg, dict(stone=["#b3796a", "#a56c5e", "#c08a7a", "#86564a"], inside=["#c09684", "#b28876", "#cca593", "#94705f"], webs=["#d9c3b2", "#cdb5a3", "#e3d0c1", "#b89f8d"], ribs=["#b3796a", "#a56c5e", "#c08a7a", "#86564a"], roof=("roofs/sheet metal", "copper"), glass="cologne", floor=("floors/flagstones", ["#b5a08c", "#a8937f", "#c2ae9b", "#8d7a68"])),
                   "STRASBOURG CATHEDRAL (Notre-Dame, 1176-1439; the front begun 1277 by Erwin von Steinbach) in the red sandstone of the Vosges. MEASURED (Wikipedia): the nave 61.5 m long, 16 m wide, 32.6 m high, aisles 10.41 m wide, the rose 13.6 m, the spire 142 m, the world's tallest building from 1647 to 1874. WELL KNOWN: the free-standing harp strings of the front, the belfry between the towers, the platform at 66 m, the octagon with four stair turrets. ESTIMATED: thicknesses, the storeys, the apse (a small one closes the east; the real Romanesque choir stands higher, over its crypt). NOT BUILT: the crypt, the astronomical clock, the pillar of angels."),
}

if __name__ == "__main__":
    for k in sys.argv[1:] or ALL:
        name, P, more, fin, about = ALL[k]
        finish(k, name, f"{name} (code/tools/archgen/cathedrals.py): its stone, its roof, its glass.", **fin)
        gothic(k, name, about, {**P, "front": dict(P["front"]), "pinnacleKinds": list(P["pinnacleKinds"])}, fleche=False, more=more); print(k)
