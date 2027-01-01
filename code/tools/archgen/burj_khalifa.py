# THE BURJ KHALIFA, Dubai (Adrian Smith for SOM, 2004-10): the tallest building in the world, 828 m to the tip of its
# spire. Its plan is a Y -- three wings round a hexagonal core, the "buttressed core" that lets it stand so tall -- after
# the desert flower Hymenocallis; the wings SET BACK one after another as it rises, 26 times in a spiral counter-clockwise
# (seen from above), each taking a bay off one wing's end, till a slender three-lobed crown rises out of them, glazed,
# and narrows into the steel spire. Its skin is a curtain wall of reflective glass with stainless steel fins running up
# it; seven double-height mechanical floors (about every 30 storeys) read as darker louvred bands. At its foot the three
# entrance pavilions between the wings (hotel, residences, offices), the podium south of it and the Burj Lake.
#
# NUMBERS (sources: Wikipedia "Burj Khalifa", burjkhalifa.ae "Structures", SOM): 828 m to the tip; 163 floors, the
# highest occupied floor ~585 m (level 154), the top floor 621 m; the spire ~200 m of steel over the glazed crown;
# "At the Top" on levels 124 (452 m) and 125 (456 m), "At the Top Sky" on level 148 (555.7 m); seven double-storey
# mechanical floors (here at levels ~17, 40, 73, 109, 136, 155 and in the crown: placed by the "every 30 storeys" rule,
# not from a section). PLAN and ORIENTATION from OpenStreetMap (way 446646206, (c) OpenStreetMap contributors, ODbL 1.0):
# the footprint's three wing tips 92 m from the centre on bearings 96, -24, -144 degrees (atan2(z, x), +z south: a wing
# to the south toward the lake, one ENE, one WNW), the wings ~32 m wide at the core, the entrance pavilions' arcs ~34 m
# out in the crotches; the Burj Lake, the reflecting pools, the podium and the east pavilion from the same extract.
# ESTIMATED: the setbacks' heights (26, closer as they climb, the three lowest wing tips low beside the pavilions) and
# each wing's length after each (88 m at the foot, 66 m over the first tier, then ~6 m a step to ~21 m), from the
# elevations as photographs show them.
# INSIDE (only where the game walks): the ground lobby round the lift (the whole ground storey under the tower, glazed,
# doors in the three pavilions), and the two observation decks -- levels 124 (a double-height hall to 460.5 m, for
# 124/125) and 148 -- reached by ONE lift (an `elevator` marker as the Atomium's, elevators.js) in a well through the
# solid storeys; everything else is solid, its floors not walked. (The real "At the Top" is entered from the Dubai
# Mall's lower ground with double-deck lifts; here the lift starts in the tower's lobby.)
#     python3 code/tools/archgen/burj_khalifa.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add
from geom import clip, area2
from tower import lobed_plan, spiral_setbacks, tier_plans, stack, fins_on, curtain_lights
from osmplan import Site, ATTRIBUTION

D = Doc(); add = D.add
NAME = "burj-khalifa"
G = .3

# ---- the site from OSM: origin the tower's centre -------------------------------------------------------------------
S = Site("burj-khalifa", origin=(25.19567, 55.27505), yaw=0)
TC = (-89.9, -168.3)                                    # the footprint's centre in the extract's frame
def rel(poly): return [[r4(x - TC[0]), r4(z - TC[1])] for x, z in poly]
def simplify(pts, tol):                                 # Douglas-Peucker on a closed ring
    def dp(a):
        if len(a) < 3: return a
        (x0, z0), (x1, z1) = a[0], a[-1]; L = math.hypot(x1 - x0, z1 - z0) or 1e-9
        d = [abs((x1 - x0) * (z0 - p[1]) - (x0 - p[0]) * (z1 - z0)) / L for p in a[1:-1]]
        k = max(range(len(d)), key=d.__getitem__)
        return dp(a[:k + 2])[:-1] + dp(a[k + 1:]) if d[k] > tol else [a[0], a[-1]]
    if pts[0] == pts[-1]: pts = pts[:-1]
    m = max(range(len(pts)), key=lambda i: math.hypot(pts[i][0] - pts[0][0], pts[i][1] - pts[0][1]))   # (split at the far point)
    return dp(pts[:m + 1])[:-1] + dp(pts[m:] + [pts[0]])[:-1]
def ccw(p): return p if area2(p) > 0 else p[::-1]

X0, X1, Z0, Z1 = -200.0, 250.0, -200.0, 250.0           # the site: the plaza round the tower and the lake's near arm
def in_site(p, x1=X1, z1=Z1):
    for f in (lambda q: q[0] - X0, lambda q: x1 - q[0], lambda q: q[1] - Z0, lambda q: z1 - q[1]): p = clip(p, f)
    return p
lake = max((f for f in S.find(natural="water") if "بحيرة" in (f.name or "")), key=lambda f: abs(area2(f.rings[0])))   # Burj Khalifa Lake
LAKE = ccw(in_site(simplify(rel(lake.rings[0]), .8), x1=215.0))   # (short of the Souk Al Bahar's island: the outline has no holes here)
POOLS = [ccw(simplify(rel(f.rings[0]), .4)) for f in S.find(water="reflecting_pool")]
POOLS = [p for p in POOLS if len(p) >= 3 and all(X0 < x < X1 and Z0 < z < Z1 for x, z in p)]
def bld(pred):
    for f in S.find():
        o = rel(f.rings[0]); cx = sum(p[0] for p in o) / len(o); cz = sum(p[1] for p in o) / len(o)
        if f.tags.get("building") and pred(cx, cz, f): return ccw(simplify(o, .5))
PODIUM = bld(lambda cx, cz, f: -20 < cx < 0 and 100 < cz < 115 and f.tags.get("building:levels") == "5")
PAVILION = bld(lambda cx, cz, f: 85 < cx < 105 and 0 < cz < 25 and f.tags.get("height") == "5")

add("plaza", {"type": "box", "width": X1 - X0, "length": Z1 - Z0, "height": G, "walked": True, "at": [[r4((X0 + X1) / 2), 0, r4((Z0 + Z1) / 2), 0]]},
    about="the plaza and the park round its foot (the Burj Park)")
add("burj lake", {"type": "prism", "plan": {"points": LAKE}, "height": .05, "flatRoof": True, "at": [[0, r4(G), 0, 0]]},
    about="the Burj Lake (OSM's outline, its near half): the Dubai Fountain plays in it, south-east of the tower")
for i, p in enumerate(POOLS):
    add(f"pool {i + 1}", {"type": "prism", "plan": {"points": p}, "height": .05, "flatRoof": True, "at": [[0, r4(G), 0, 0]]},
        about="the reflecting pools and fountains of the park east of the tower (OSM)" if i == 0 else None)
if PODIUM:
    add("podium", {"type": "prism", "plan": {"points": PODIUM}, "height": 18.0, "flatRoof": True, "at": [[0, r4(G), 0, 0]]},
        about="the five-storey podium off the south wing's foot, toward the lake (OSM's outline)")
if PAVILION:
    add("east pavilion", {"type": "prism", "plan": {"points": PAVILION}, "height": 5.0, "flatRoof": True, "at": [[0, r4(G), 0, 0]]},
        about="the low pavilion in the park east of the tower (OSM: one storey, 5 m)")

# ---- the levels -------------------------------------------------------------------------------------------------------
LV = [(0, 0.0), (124, 452.0), (148, 555.7), (154, 584.5), (163, 621.3)]
def level_y(n):
    for (a, ya), (b, yb) in zip(LV, LV[1:]):
        if n <= b: return ya + (yb - ya) * (n - a) / (b - a)
    return LV[-1][1]

# ---- the plan and the setbacks ----------------------------------------------------------------------------------------
DIRS = [96.4, -23.6, -143.6]                            # the wings: south (toward the lake), ENE, WNW (OSM)
YW = 588.0                                              # the last setback: the wings end, the crown goes on
SETS = [(14.0, 0), (20.0, 1), (26.0, 2)] + spiral_setbacks(23, 3, 52.0, YW, power=.82, first=0)   # S, ENE, WNW...: counter-clockwise from above
STEPS = [[88, 66, 60, 54, 48, 42, 36, 30, 25, 21] for _ in DIRS]
def hw_at(y): return 16.0 - 3.5 * min(y, YW) / YW
def plan_at(L, y, **kw):
    hw = hw_at(y)
    return lobed_plan(DIRS, L, hw, hw_end=[12.5 if l >= 80 else hw * .93 for l in L], nose=[24.0 if l >= 80 else None for l in L], **kw)
TIERS = tier_plans(SETS, STEPS, plan_at)
LOBBY_H = 9.0
TIERS[0] = (LOBBY_H + .6, TIERS[0][1], TIERS[0][2], TIERS[0][3])   # (the first tier starts over the lobby's roof)

BANDS = [(level_y(n), level_y(n + 2)) for n in (17, 40, 73, 109, 136)]
D124 = (level_y(124), level_y(124) + 8.5)               # the At the Top hall (124 and 125 as one double-height hall)
D148 = (level_y(148), level_y(148) + 4.8)
SHAFT_R, SHAFT_T = 1.72, .14
WELL = {"radius": SHAFT_R, "sides": 12, "top": D148[1]}   # (the shaft's own outline: no ring of air round it at the decks)

# the ground lobby: the whole ground storey, glazed, doors in the three pavilions between the wings
LOBBY = plan_at([88, 88, 88], 0, crotch_arc=(34.0, 4))[::-1]   # (wound as the engine walks an enclosure: its face i from point i to i+1)
def faces_of(plan, door_faces=()):
    out = {}
    for i in range(len(plan)):
        a, b = plan[i], plan[(i + 1) % len(plan)]; L = math.hypot(b[0] - a[0], b[1] - a[1])
        ops = curtain_lights(L, .45, r4(LOBBY_H - 1.2))
        if i in door_faces: ops = [{"at": 0, "width": 3.2, "sill": 0, "springing": 3.4, "head": {"profile": "flat"}, "glass": False}]
        out[str(i)] = ops
    return out
arcs = [i for i in range(len(LOBBY)) if abs(math.hypot(*LOBBY[i]) - 34.0) < .5 and abs(math.hypot(*LOBBY[(i + 1) % len(LOBBY)]) - 34.0) < .5]
DOORS = arcs[1::3]                                      # the middle face of each pavilion's arc
add("lobby", {"type": "enclosure", "plan": {"points": LOBBY}, "thickness": .35, "height": LOBBY_H, "interior": True,
              "openings": [], "faces": faces_of(LOBBY, DOORS), "at": [[0, r4(G), 0, 0]]},
    about="the ground storey under the tower: the lobby, glazed all round, its doors in the three entrance pavilions "
          "between the wings (OSM's arcs, 34 m out): the Armani Hotel's, the residences', the offices'")
add("lobby roof", {"type": "prism", "plan": {"points": LOBBY, "well": {"radius": SHAFT_R, "sides": 12}}, "height": .6, "railing": False,
                   "at": [[0, r4(G + LOBBY_H), 0, 0]]},
    about="the lobby's ceiling and the pavilions' roofs")
add("lobby core", {"type": "enclosure", "plan": {"sides": 6, "radius": 9.0}, "thickness": .6, "height": LOBBY_H,
                   "openings": [{"at": 0, "width": 3.0, "sill": 0, "springing": 3.4, "head": {"profile": "flat"}, "glass": False}],
                   "at": [[0, r4(G), 0, 0]]},
    about="the hexagonal core the three wings buttress, its walls in the lobby, a doorway on every face to the lift")

T = stack(add, "tower", TIERS, y0=G, bands=BANDS, hollows=[(*D124, "deck 124"), (*D148, "deck 148")], well=WELL, band_in=.25,
          about="the tower: a Y of three wings round the core, set back in turn 26 times in a spiral counter-clockwise up it")
for n in T["solid"]:                                    # (the storey under a deck is its floor: walked, not a roof)
    y1 = D.parts[n]["at"][0][1] + D.parts[n]["height"] - G
    if any(abs(y1 - d[0]) < .01 for d in (D124, D148)): D.parts[n].pop("flatRoof"); D.parts[n]["walked"] = True
for (y0, y1, plan), nm in zip(T["plans"], ("deck 124", "deck 148")):
    plan = plan[::-1]
    def dfaces(plan, h):
        out = {}
        for i in range(len(plan)):
            a, b = plan[i], plan[(i + 1) % len(plan)]; L = math.hypot(b[0] - a[0], b[1] - a[1])
            out[str(i)] = curtain_lights(L, .3, r4(h - .5), pier=.15, end=.4)
        return out
    add(nm, {"type": "enclosure", "plan": {"points": plan}, "thickness": .3, "height": r4(y1 - y0), "interior": True, "openings": [],
             "faces": dfaces(plan, y1 - y0), "at": [[0, r4(G + y0), 0, 0]]},
        about={"deck 124": "At the Top, level 124 (452 m): the observation deck, glazed floor to ceiling round the whole Y, "
                           "a double-height hall standing for 124 and 125",
               "deck 148": "At the Top Sky, level 148 (555.7 m): the higher deck, glazed all round"}[nm])

# ---- the lift: one shaft from the lobby to both decks ---------------------------------------------------------------
YL, Y1, Y2 = G, G + D124[0], G + D148[0]
door = lambda sill, spr: {"5": [{"at": 0, "width": .8, "sill": sill, "springing": spr, "head": {"profile": "flat"}, "glass": False}]}
for nm, ya, yb, f in (("shaft", YL, YL + LOBBY_H, door(0, 2.15)), ("shaft 2", YL + LOBBY_H, Y1, {}),
                      ("shaft 3", Y1, Y1 + 8.5, door(0, 2.15)), ("shaft 4", Y1 + 8.5, Y2, {}), ("shaft 5", Y2, Y2 + 4.8, door(0, 2.15))):
    add(nm, {"type": "enclosure", "plan": {"sides": 12, "radius": SHAFT_R}, "thickness": SHAFT_T, "height": r4(yb - ya), "openings": [],
             "faces": f, "at": [[0, r4(ya), 0, 0]]},
        about="the lift's shaft in the core, in a well through every solid storey: from the lobby to level 124 and on to 148 "
              "(the real ones are double-deck cars at 10 m/s)" if nm == "shaft" else None)
add("elevator", {"type": "marker", "role": "elevator", "at": [[0, YL, 0, math.pi / 2]],
                 "data": {"ys": [r4(YL), r4(Y1), r4(Y2)], "door": r4(SHAFT_R * math.cos(math.pi / 12)), "wall": SHAFT_T, "shaft": [-1.2, 1.2, -.8, .8], "speed": 10}},
    about="the lift: its car on the ground floor, its doors north into the lobby core; it stops there, at level 124 and "
          "at 148, at 10 m/s as the real ones (`speed`) -- the game's (elevators.js)")

# ---- the fins: stainless steel, up every tier's face -----------------------------------------------------------------
FIN_W, FIN_D = .35, .8
fins = {}
for y0, y1, L, plan in TIERS:
    h = r4(y1 - y0)
    for x, z, yaw, nx, nz in fins_on(plan, every=4.6):
        fins.setdefault(h, []).append([r4(x + nx * (FIN_D / 2 - .1)), r4(G + y0), r4(z + nz * (FIN_D / 2 - .1)), r4(yaw)])
for k, (h, places) in enumerate(sorted(fins.items(), reverse=True)):
    add(f"fins {k + 1}", {"type": "box", "width": FIN_W, "length": FIN_D, "height": h, "cantilever": 1.0, "at": places},   # (fixed to the glass face, standing out of it)
        about="the vertical stainless steel fins of the curtain wall, every 4.6 m round each tier (the real ones are "
              "on every mullion)" if k == 0 else None)

# ---- the crown and the spire ----------------------------------------------------------------------------------------
LT = TIERS[-1][2]
CROWN = []; y = YW
for i, (L, hw, out, h) in enumerate(((14.0, 8.0, 6.0, 24.0), (6.2, 4.2, 3.6, 18.0))):
    pl = lobed_plan(DIRS, [L] * 3, hw, hw_end=hw * .93)
    CROWN.append(add(f"crown {i + 1}", {"type": "prism", "plan": {"points": pl}, "height": h, "batter": {"out": out, "power": 1.0},
                                        "at": [[0, r4(G + y), 0, 0]]},
                     about="the crown: the three wings' last lengths drawn in round the spire's foot, battered to it (levels 155-163)" if i == 0 else None))
    y += h
YC = y                                                  # ~630 m
YG = 700.0                                              # the glazed sheath's top: the bare steel above
add("spire sheath", {"type": "column", "radius": 5.3, "height": r4(YG - YC), "sides": 12, "taper": .56, "at": [[0, r4(G + YC), 0, 0]]},
    about="the spire's lower part, sheathed in the curtain wall and its fins (the maintenance levels up to ~L200)")
add("spire", {"type": "column", "radius": 2.6, "height": r4(828.0 - YG), "sides": 12, "taper": .12, "at": [[0, r4(G + YG), 0, 0]]},
    about="the steel spire, bare, to 828 m")
for i, yy in enumerate((735.0, 775.0)):
    rr = 2.6 * (1 - .88 * (yy - YG) / (828 - YG))
    add(f"spire ring {i + 1}", {"type": "column", "radius": r4(rr + .45), "height": 1.0, "sides": 12, "at": [[0, r4(G + yy), 0, 0]]},
        about="rings round the spire: its maintenance platforms" if i == 0 else None)
add("beacon", {"type": "column", "radius": .3, "height": 1.6, "sides": 8, "taper": .3, "at": [[0, r4(G + 828.0), 0, 0]]},
    about="the aircraft beacon at the tip (to 829.8 m)")

D.build.sort(key=lambda n: min(p[1] for p in D.parts[n]["at"]))
D.first(["plaza", "burj lake"])
TOP = G + 828.0
D.write(f"assets/architecture/{NAME}.json", "Burj Khalifa",
        "THE BURJ KHALIFA, Dubai (Adrian Smith for SOM, 2004-10): a Y of three wings round a hexagonal core (after the "
        "Hymenocallis flower), the wings set back in turn twenty-six times in a spiral counter-clockwise till a three-lobed "
        "crown rises out of them, glazed, into the steel spire -- %.0f m to the tip, the tallest building in the world; "
        "reflective glass with stainless steel fins, mechanical floors as darker bands; the observation decks of levels "
        "124 and 148 reached by a lift from the lobby; the entrance pavilions, the podium and the Burj Lake at its foot. "
        "Plan, orientation, lake, pools and podium from OpenStreetMap, %s. (code/tools/archgen/burj_khalifa.py)" % (TOP, ATTRIBUTION),
        era="2004-2010", region="United Arab Emirates")
GLASS = T["solid"] + CROWN + ["spire sheath", "lobby roof"]
write_json(f"assets/finishes/{NAME}.json", {
    "name": "Burj Khalifa", "building": f"architecture/{NAME}",
    "_about": "The Burj Khalifa (code/tools/archgen/burj_khalifa.py): silver-blue reflective glass with bright mullions and spandrels, "
              "stainless steel fins and spire, the mechanical floors' dark louvres, pale floors inside, the lake's water and the plaza's paving.",
    "stone": {"color": "#7d93a6", "accent": "#5d6f80", "pat": "plaster"},
    "rules": [
        {"parts": ["burj lake"] + [f"pool {i + 1}" for i in range(len(POOLS))], "color": "#3f8fa6", "accent": "#347c91", "pat": "plaster", "_about": "the water"},
        {"parts": ["plaza"], "surface": "floor", "pattern": "floors/flagstones", "palette": "travertine", "_about": "the plaza's pale stone"},
        {"parts": ["podium", "east pavilion"], "pattern": "materials/curtain wall", "palette": "dubai-glass", "moss": False, "_about": "the podium's glass"},
        {"parts": ["spire", "beacon"] + [n for n in D.parts if n.startswith("fins") or n.startswith("spire ring")], "pattern": "materials/metal",
         "palette": "chrysler-steel", "moss": False, "_about": "the stainless steel"},
        {"parts": T["band"], "pattern": "materials/metal", "palette": "bridge-grey", "moss": False, "_about": "the mechanical floors' louvres: mid-grey metal"},
        {"parts": T["solid"] + ["lobby", "deck 124", "deck 148"], "surface": "floor", "side": "in", "pattern": "floors/flagstones", "palette": "travertine", "_about": "the lobby's and the decks' floors"},
        {"parts": ["lobby", "lobby core", "lobby roof", "deck 124", "deck 148"] + [n for n in D.parts if n.startswith("shaft")] + T["solid"], "side": "in",
         "color": "#d8d6d0", "accent": "#c4c1ba", "pat": "plaster", "_about": "inside: pale walls and ceilings, the lift's core"},
        {"parts": GLASS + T["band"] + ["podium", "east pavilion"], "surface": "floor", "pattern": "materials/metal", "palette": "chrysler-steel", "moss": False, "_about": "the setbacks' roofs (and the bands' recess ledges): pale metal"},
        {"parts": GLASS + ["lobby", "deck 124", "deck 148"], "pattern": "materials/curtain wall", "palette": "dubai-glass", "moss": False, "_about": "the curtain wall"},
        {"pattern": "materials/metal", "palette": "chrysler-steel", "moss": False}]})
print(NAME, "top %.1f" % TOP, "parts", len(D.parts), "tiers", len(TIERS), "fins", sum(len(v) for v in fins.values()),
      "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
