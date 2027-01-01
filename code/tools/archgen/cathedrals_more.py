# THREE MORE GOTHIC CATHEDRALS on notre_dame.py's `gothic` and cathedrals.py's helpers (2026-12-26):
#   burgos     1221-1567  white limestone; the open spires Juan de Colonia brought from the Rhine (1442-58), the eight-sided lantern over the crossing
#   leon       1255-1302  the "house of light": more glass than wall; two towers standing free of the nave, the south one with an open spire
#   st-vitus   1344-1929  Prague's, in the castle: Peter Parler's choir and great south tower under its Baroque helm, the west front of the 19th century
#     python3 code/tools/archgen/cathedrals_more.py [name...]
# Axes as notre_dame.py: +z WEST (the front), -z the liturgical east, -x NORTH, +x south.
# MEASURED (Wikipedia): Leon -- 90 m long, 29 wide, 30 high. St Vitus -- 124 by 60 m, the vault 33.2 m, the great tower 102.8, the west towers 82. WELL KNOWN: Burgos' spires 84 m; Leon's towers 65 and 68 m; each front's order.
# ESTIMATED: the bays, thicknesses, the fronts' storeys, the openings, Burgos' vault (26 m) and lantern (54 m). NOT BUILT: the chapels round about (the Constable's at Burgos, St Wenceslas's), the cloisters, the crypts.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import at, r4
from notre_dame import gothic, NOTRE_DAME
import cathedrals as C
from cathedrals import Front, PT, rose, lancets, jambs, kings
from close import cloister

zcross = lambda P: P["bays"] * P["bayLen"] / 2 - (P["crossA"] + 1) * P["bayLen"]           # (the crossing's middle, as gothic() has it)
octagon = lambda add, nm, x, y, z, R, H, about=None, **k: add(nm, {"type": "component", "use": "components/gothic-octagon-stage", "params": {"R": R, "H": H, "t": k.get("t", .7), "low": k.get("low", 1.6), "winW": k.get("w", R * .42), "winSpring": r4(k.get("s", min(H * .62, H - k.get("low", 1.6) - .88 * k.get("w", R * .42) - .4))), "glazed": k.get("g", 0), "lights": 2}, "build": ["walls", "slab"], "at": [at(x, y, z)], **({"_about": about} if about else {})})
pins = lambda add, nm, w, h, s, pts, about=None: add(nm, {"type": "component", "use": "components/pinnacle", "params": {"w": w, "h": h, "s": s}, "at": [at(*p) for p in pts], **({"_about": about} if about else {})})


# ================================================================ BURGOS
BU = {**NOTRE_DAME, "chapels": {"deep": 2.0, "sides": 4}, "aisles": 1, "vaultY": 26.5, "bays": 13, "bayLen": 6.5, "naveW": 11.0, "aisleW": 6.0, "pierT": 1.5, "aisleT": 1.5, "spring": 7.2, "aisleWin": 3.0, "arcadeH": 11.6, "clearH": 16.5, "frontH": 34.0, "towerW": 11.0, "towerH": 21.0,
      "roofPitch": 34, "towerBays": 1, "crossA": 7, "clerSpring": 3.4, "flyerStages": 1, "arm": 13.0, "pierR": 1.05, "pinnacleKinds": [{"h": 2.2, "s": 3.4, "gablets": .5, "crockets": 3}],
      "front": {"h": [13.5, 12.5], "portal": [5.6, 6.2], "sidePortal": [3.6, 5.0], "towerOut": 3.0, "mid": rose(7.4, 7.0), "towerMid": lancets(1, 3.0, 1.0, 2.0, 7.6, glass=False), "gallery": lancets(2, 3.0, .9, .9, 4.0), "towerGallery": lancets(2, 1.7, 1.0, .9, 4.0), "belfry": {"width": 2.0, "gap": 1.3, "pier": 1.3},
                "buttress": [[0, 13.5, 1.8], [13.5, 26, 1.3], [26, 44, .8]], "courses": [13.5, 26.0, 34.0], "doors": {"below": 2.2}}}
def burgos(add, P, A):
    F = Front(BU); cloister(add, F.body / 2 + 10 + 17, zcross(BU) - BU["bayLen"] - 4 - 17, 34.0, 34.0, walk=5.0, h=6.6, bay=4.8, door=[(3, 8)], tracery=4, about="THE CLOISTER (1265-70), of two storeys, the lower for the hillside; kings and bishops stand in its walks"); jambs(add, F, [(0, 2.8), (-F.side, 1.8), (F.side, 1.8)], n=2, step=.85, scale=1.1); kings(add, F, 8, 27.2, -F.inner + .3, F.inner - .3, "gallery kings", 3.0, 1.6); y = F.top
    for s, nm in ((-1, "north"), (1, "south")):
        x = s * F.side; add(f"{nm} spire", {"type": "open-spire", "R": 4.9, "rise": 26.0, "topR": .35, "rows": 8, "rib": .42, "bar": .16, "finial": 2.4, "at": [at(x, y - .05, F.tz)], **({"_about": "THE SPIRES of Juan de Colonia (1442-58), stone lace with the sky in it, 84 m"} if s < 0 else {})})
    pins(add, "tower corner pinnacles", 1.5, 3.2, 5.2, [(s * F.side + a * (BU["towerW"] / 2 - .8), y, F.tz + b * ((BU["bayLen"] + 3) / 2 - .8)) for s in (-1, 1) for a in (-1, 1) for b in (-1, 1)])
    z = zcross(BU); octagon(add, "lantern", 0, 28.0, z, 6.9, 11.0, "THE CIMBORIO over the crossing (Juan de Vallejo, 1539-67), two storeys on eight sides, its star vault of glass", g=1, w=2.6); octagon(add, "lantern crown", 0, 39.0, z, 6.0, 8.0, w=2.2)
    pins(add, "lantern pinnacles", 1.35, 5.0, 5.4, [(7.0 * math.cos(q), 28.0 + 8.0, z + 7.0 * math.sin(q)) for q in (math.pi / 8 + k * math.pi / 4 for k in range(8))], "its forest of pinnacles"); pins(add, "lantern crown pinnacles", 1.0, 2.6, 4.2, [(5.7 * math.cos(q), 46.9, z + 5.7 * math.sin(q)) for q in (math.pi / 8 + k * math.pi / 4 for k in range(8))])


# ================================================================ LEON
LE = {**NOTRE_DAME, "chapels": {"deep": 2.0}, "aisles": 1, "vaultY": 30.0, "bays": 12, "bayLen": 6.2, "naveW": 11.6, "aisleW": 5.7, "pierT": 1.4, "aisleT": 1.4, "spring": 7.6, "aisleWin": 3.6, "arcadeH": 12.0, "clearH": 16.6, "frontH": 32.5, "towerW": 11.0, "towerH": 14.0,
      "roofPitch": 42, "towerBays": 1, "crossA": 6, "clerSpring": 5.9, "flyerStages": 1, "portalGables": True, "arm": 7.0, "pierR": .95, "pinnacleKinds": [{"sides": 8, "h": 2.6, "s": 4.0, "gablets": .5, "crockets": 3}],
      "front": {"h": [14.0, 12.4], "portal": [5.6, 6.4], "sidePortal": [0, 0], "towerFoot": [], "towerOut": 9.4, "mid": rose(8.4, 5.4), "towerMid": lancets(1, 2.0, 1.0, 2.5, 7.0, glass=False), "gallery": [], "belfry": {"width": 2.1, "gap": 1.5, "pier": 1.5},
                "wall": [{"h": 14.0, "openings": [{"at": q, "width": w, "sill": 0, "springing": s, "head": PT(), "glass": False} for q, w, s in ((-7.2, 3.6, 5.2), (0, 4.6, 6.2), (7.2, 3.6, 5.2))]}, {"h": 12.4, "openings": [rose(8.4, 5.4)]}, {"openings": []}],
                "buttress": [[0, 14, 1.5], [14, 28, 1.0]], "courses": [14.0, 26.4, 32.5], "gable": 7.0}}
def leon(add, P, A):
    F = Front(LE); cloister(add, -(F.body / 2 + 3.8 + 16), F.L / 2 - 20, 32.0, 32.0, walk=4.6, h=5.6, bay=4.6, door=[(1, 0)], tracery=4, about="THE CLOISTER (c. 1300, its vaults of the 16th century), north of the nave"); jambs(add, F, [(-7.2, 1.8), (0, 2.3), (7.2, 1.8)], n=2, step=.75, scale=1.1); y = F.top
    octagon(add, "south octagon", F.side, y, F.tz, 4.7, 7.5, "THE CLOCK TOWER (south, Jusquin of Utrecht, 1458-72), its spire open work", w=1.9); add("south spire", {"type": "open-spire", "R": 4.3, "rise": 14.0, "topR": .3, "rows": 5, "rib": .36, "bar": .15, "finial": 2.0, "at": [at(F.side, y + 7.45, F.tz)], "_about": "68 m to its tip"})
    add("north spire", {"type": "component", "use": "components/gothic-spire", "params": {"R": 5.0, "rise": 18.2, "topR": .3, "ribW": .4, "ribD": .25, "gW": 2.4, "gR": 4.4, "gPitch": 62, "pinR": 5.2, "pinW": .9, "pinH": 2.4, "pinS": 3.2, "finial": 1.4}, "at": [at(-F.side, y, F.tz)], "_about": "THE BELL TOWER (north), plain and closed, 65 m"})
    pins(add, "south pinnacles", 1.4, 4.0, 5.0, [(F.side + a * 4.7, y, F.tz + b * 3.8) for a in (-1, 1) for b in (-1, 1)])


# ================================================================ ST VITUS
VI = {**NOTRE_DAME, "chapels": {"deep": 2.4}, "aisles": 1, "vaultY": 33.2, "bays": 15, "bayLen": 6.9, "naveW": 13.2, "aisleW": 6.6, "pierT": 1.6, "aisleT": 1.6, "spring": 8.8, "aisleWin": 3.6, "arcadeH": 13.6, "clearH": 19.0, "frontH": 37.0, "towerW": 11.4, "towerH": 19.0,
      "roofPitch": 54, "towerBays": 1, "crossA": 8, "clerSpring": 6.7, "flyerStages": 1, "portalGables": True, "arm": 9.0, "pierR": 1.0, "transeptRose": False, "pinnacleKinds": [{"h": 3.2, "s": 4.6, "gablets": .5, "crockets": 3}],
      "front": {"h": [15.5, 14.5], "portal": [5.8, 7.0], "sidePortal": [4.2, 6.0], "towerOut": 3.2, "mid": rose(10.4, 7.2), "towerMid": lancets(1, 3.2, 1.0, 2.0, 8.6), "gallery": lancets(5, 1.1, .7, .9, 4.0), "towerGallery": lancets(3, 1.4, .8, .9, 4.0), "belfry": {"width": 2.2, "gap": 1.3, "pier": 1.3},
                "buttress": [[0, 15.5, 2.0], [15.5, 30, 1.5], [30, 50, .9]], "courses": [15.5, 30.0, 37.0], "doors": {"below": 2.4}}}
def vitus(add, P, A):
    F = Front(VI); jambs(add, F, [(0, 2.9), (-F.side, 2.1), (F.side, 2.1)], n=2, step=.85, scale=1.15); y = F.top
    for s, nm in ((-1, "north"), (1, "south")):
        x = s * F.side; add(f"{nm} spire", {"type": "component", "use": "components/gothic-spire", "params": {"R": 4.9, "rise": 24.4, "topR": .25, "ribW": .4, "ribD": .3, "gW": 2.8, "gR": 4.6, "gPitch": 66, "pinR": 5.3, "pinW": 1.0, "pinH": 3.6, "pinS": 5.0, "finial": 1.4}, "at": [at(x, y, F.tz)], **({"_about": "the west towers, 82 m, finished for the saint's thousandth year, 1929"} if s < 0 else {})})
    # THE GREAT SOUTH TOWER, beside the transept: Parler's square storeys, the gallery, the helm of 1770 in green copper
    z = zcross(VI) + VI["bayLen"] * 2.35; w = 13.0; x = F.body / 2 + w / 2 - .1; w2 = w - 1.6
    e = lambda h, ops, yy, ww, t=1.6: {"type": "enclosure", "plan": {"rect": [ww, ww]}, "thickness": t, "height": h, "openings": ops, "glass": False, "at": [at(x, yy, z)]}
    add("great tower", {**e(33.0, [], 0, w, 1.9), "openings": [], "faces": {"1": [{"at": -4.0, "width": 1.3, "sill": 0, "springing": 2.3, "head": PT(), "glass": False}, {"at": 0, "width": 4.6, "sill": 5.0, "springing": 13.0, "head": PT(), "tracery": True}]}, "_about": "THE GREAT TOWER (Peter Parler and his sons, 1392-1419), its gilt grille and two clocks toward the third courtyard"})
    add("great tower storey", e(20.0, lancets(2, 2.0, 1.2, 4.0, 13.0), 33.0, w2, 1.4))
    deck = lambda ww, yy: {"type": "prism", "plan": {"rect": [r4(ww), r4(ww)], "well": {"radius": 2.5, "sides": 16}}, "height": .6, "flatRoof": True, "railing": False, "at": [at(x, yy, z)]}
    add("great tower stair", {"type": "spiral-stair", "radius": 2.35, "newel": .3, "turn": 16, "top": 53.6, "steps": 287, "soffit": .2, "landing": 1.3, "at": [at(x, 0, z)], "_about": "its 287 steps, up past the bells to the gallery"})
    add("great tower string courses", deck(w + .5, 32.7)); add("great tower gallery", deck(w2 + 1.2, 53.0))
    add("great tower balustrade", {"type": "enclosure", "plan": {"rect": [r4(w2 + 1.2), r4(w2 + 1.2)]}, "thickness": .25, "height": 1.3, "openings": lancets(8, .7, .6, .3, .5), "glass": False, "at": [at(x, 53.6, z)]}); pins(add, "great tower pinnacles", 1.5, 8.0, 5.5, [(x + a * (w / 2 - .7), 33.0, z + b * (w / 2 - .7)) for a in (-1, 1) for b in (-1, 1)])
    H = lambda pts: [{"s": r4(q), "u": 0, "v": 0, "a": r4(a), "b": r4(a), "n": 2} for q, a in pts]
    octagon(add, "helm drum", x, 53.6, z, 5.0, 11.0, "the RENAISSANCE GALLERY and the Baroque HELM over it (1562, 1770), green copper, a gilt lion on the tip, 102.8 m", w=2.0)
    add("helm", {"type": "loft", "axis": "y", "sides": 16, "smooth": 3, "sections": H([(0, 5.5), (.6, 5.7), (2.0, 5.3), (4.5, 4.6), (7.5, 3.0), (9.5, 2.3), (10.5, 2.3)]), "at": [at(x, 64.5, z)]}); octagon(add, "helm lantern", x, 74.9, z, 2.1, 6.0, w=.9, t=.3, low=.6)
    add("helm cap", {"type": "loft", "axis": "y", "sides": 14, "smooth": 3, "sections": H([(0, 2.4), (.4, 2.5), (2.2, 2.2), (4.0, 1.2), (5.0, .9), (7.0, 1.0), (8.2, .5), (12.0, .16), (19.4, .05)]), "at": [at(x, 80.8, z)]}); add("helm ball", {"type": "loft", "axis": "y", "sides": 12, "smooth": 2, "sections": H([(0, .05), (.3, .5), (.8, .7), (1.3, .5), (1.6, .05)]), "at": [at(x, 92.4, z)]})


ALL = {
    "burgos": ("Burgos Cathedral", BU, burgos, dict(stone=["#e1dccd", "#d3cdbc", "#ece8dc", "#b3ac9a"], inside=["#e2dccb", "#d6cfbd", "#ece7d9", "#b9b2a0"], webs=C.CREAM, ribs=C.RIB, roof=("roofs/tube tiles", "terracotta"), glass="paris"),
               "BURGOS CATHEDRAL (Santa Maria, begun 1221; the spires 1442-58, the lantern 1539-67), white limestone of Hontoria. WELL KNOWN: the spires 84 m, the front's three storeys, the rose with Solomon's seal, eight kings in the gallery. ESTIMATED: the vault (26 m), bays of 6.5 m, thicknesses, the lantern's sizes. NOT BUILT: the Chapel of the Constable, the transepts' portals."),
    "leon": ("León Cathedral", LE, leon, dict(stone=["#d8c8a2", "#cab991", "#e4d6b6", "#a99871"], inside=["#dccfae", "#cfc19e", "#e6dbc0", "#b3a582"], webs=C.CREAM, ribs=C.RIB, roof=("roofs/tube tiles", "terracotta"), glass="chartres"),
             "LEON CATHEDRAL (Santa Maria de Regla, 1255-1302, the south tower 15th century), after Reims, nearly 1,800 square metres of stained glass in it. MEASURED (Wikipedia): 90 m long, 29 wide, 30 high. WELL KNOWN: the towers, 65 and 68 m, stand clear of the nave. ESTIMATED: bays of 6.2 m, thicknesses, the storeys. NOT BUILT: most of the portals' figures."),
    "st-vitus": ("St. Vitus Cathedral", VI, vitus, dict(stone=["#b3a78f", "#a3977f", "#c2b79f", "#857a64"], inside=["#cfc4ab", "#c1b69c", "#dbd1ba", "#a3987e"], webs=C.CREAM, ribs=C.RIB, roof=("roofs/slate", "slate"), glass="cologne", extra=[{"parts": ["helm", "helm cap", "helm lantern"], "pattern": "roofs/sheet metal", "palette": "copper"}, {"parts": ["helm ball"], "pattern": "roofs/gold leaf", "palette": "gold"}]),
                 "ST VITUS'S CATHEDRAL in Prague Castle (Matthias of Arras and Peter Parler from 1344; finished 1929), where Bohemia's kings were crowned and lie. MEASURED (Wikipedia): 124 by 60 m, the vault 33.2 m, the great tower 102.8, the west towers 82. ESTIMATED: bays of 6.9 m, thicknesses, the storeys. NOT BUILT: St Wenceslas's chapel, the Golden Gate's mosaic, the net vault's own ribs."),
}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL:
        name, P, more, fin, about = ALL[k]; C.finish(k, name, f"{name} (code/tools/archgen/cathedrals_more.py): its stone, its roof, its glass.", **fin)
        gothic(k, name, about, {**P, "front": dict(P["front"]), "pinnacleKinds": list(P["pinnacleKinds"])}, fleche=False, more=more); print(k)
