"""The sites of a town's outskirts (assets/architecture/village/<name>.json, with their finishes): places where the
catalogue's vehicles, machines and household things stand as they would -- the airfield, the railway, the coach yard, the
sledges in the snow-shed's yard, the flea market, the greengrocer's tables. Each is mostly items (assets/items) set out on
a plain ground; town.js lays a period's `outskirts` (assets/world/periods.json `town`) in the open land outside its wall.

    python3 code/tools/archgen/outskirts.py              # all of them, and their entries in assets/index.json
    python3 code/tools/archgen/outskirts.py airfield     # one
"""
import json, os, sys

from kit import Doc, Q, ROOT, at, op, FLAT, write_json

PI = 2 * Q
RAIL = 0.642          # the rails' top over the ground (items/modern/infra/track-*)
TABLE = 0.74          # a trestle table's top


def life_of(path):
    """`markers` for an item with doors of its own: all it has but those -- a parked coach's door is no house door"""
    with open(os.path.join(ROOT, "assets", "items", path + ".json")) as f: roles = {m["role"] for m in json.load(f).get("markers", [])}
    return {"markers": sorted(roles - {"door"})} if "door" in roles else {}


class Site(Doc):
    """a plot of ground and the things on it"""

    def __init__(self):
        super().__init__()
        self.n = {}

    def put(self, path, x, z, yaw=0.0, y=0.0, seed=None, **k):
        """the item `path` (under items/) at x, z -- named by its last word and a number"""
        stem = path.split("/")[-1].replace("-", " ")
        self.n[stem] = i = self.n.get(stem, 0) + 1
        return self.add(f"{stem} {i}", {"type": "item", "item": "items/" + path, "at": [at(x, y, z, yaw)], "seed": seed or i, **life_of(path), **k})

    def line(self, paths, x, z, dx=0.0, dz=0.0, yaw=0.0, y=0.0):
        """things in a row from x, z on, one step (dx, dz) apart"""
        for i, p in enumerate(paths): self.put(p, x + i * dx, z + i * dz, yaw, y)

    def slab(self, name, x0, z0, x1, z1, h=0.03):
        return self.add(name, {"type": "box", "width": round(x1 - x0, 3), "length": round(z1 - z0, 3), "height": h, "at": [at((x0 + x1) / 2, 0, (z0 + z1) / 2)]})

    def fenced(self, hx, hz, gate=3.0, style="rails", h=1.15):
        """a fence round the plot, 2 hx by 2 hz, its gap in the middle of the front (+z)"""
        run = lambda name, L, x, z, yaw=0.0: self.comp(name, "components/fence", {"L": L, "style": style, "h": h}, [at(x, 0, z, yaw)])
        run("fence back", 2 * hx, -hx, -hz)
        run("fence west", 2 * hz, -hx, hz, Q)
        run("fence east", 2 * hz, hx, hz, Q)
        run("fence front west", hx - gate / 2, -hx, hz)
        run("fence front east", hx - gate / 2, gate / 2, hz)

    def lifted(self):
        """every part stood on `lift`, the height of the land it is laid on (the game's sites all have their origin at 0)"""
        for part in self.parts.values(): part["at"] = [[x, f"lift + {y}" if y else "lift", *r] for x, y, *r in part["at"]]
        return self

    def table(self, x, z, things, yaw=0.0):
        """a trestle table along x and what lies on it: (path, along, across) or (path, along, across, turn)"""
        self.put("furniture/trestle-table", x, z, yaw, params={"L": 1.84})
        for path, a, b, *t in things: self.put(path, x + a, z + b, t[0] if t else 0.0, TABLE, solid=False)


PAVED = {"parts": ["apron", "road gap"], "color": "#3a3a3c", "accent": "#323234"}
GRAVEL = {"parts": ["yard"], "pattern": "stone/sand", "palette": "earth"}
WOOD = {"pattern": "timber/boards", "palette": "oak-grey"}


# ---- the modern world -------------------------------------------------------------------------------------------------
def airfield():
    s = Site()
    # the runway along x, its threshold in the west; the taxiway to the apron, the hangar beside it
    s.put("modern/infra/runway-end", -25, 0)
    s.put("modern/infra/runway", 75, 0)
    s.put("modern/infra/taxiway", -62, 45, Q)
    s.slab("apron", -98, 64, -26, 100, 0.02)
    s.put("modern/infra/hangar", 12, 66, Q)
    s.put("modern/infra/control-tower", 72, 45)
    s.put("modern/air/airliner", -45, 0)                             # (lined up on the runway to go)
    s.put("modern/air/light-plane", -82, 82, -0.4)
    s.put("modern/air/helicopter", -45, 84, 0.7)
    return s, [PAVED], "Airfield", "1950-2030", "an airfield: the runway and its taxiway, the hangar, the control tower, an airliner lined up to go, a light aeroplane and a helicopter on the apron"


def air_terminal():
    s = Site()
    s.put("modern/infra/terminal", 0, 0)
    return s, [], "Air terminal", "1950-2030", "the airport's terminal with its jet bridges"


def railway():
    s = Site()
    track = lambda x, z, yaw=0.0: s.put("modern/infra/track-straight", x, z, yaw)
    stop = lambda x, z, yaw=0.0: s.put("modern/infra/buffer-stop", x, z, yaw)
    s.put("modern/infra/railway-station", 0, 0)
    T1, T2, T3 = -10.35, 0.95, 5.45                     # (the station's tracks: infra/railway-station)
    # east: the first track over the road, the second to its stop, the third round the bend
    track(65, T1); track(75, T1); s.put("modern/infra/level-crossing", 90, T1); stop(105, T1)
    stop(65, T2)
    s.put("modern/infra/track-curve", 60, T3); stop(60 + 38.82 + 4.83, T3 + 5.11 + 1.29, -PI / 12)
    # west: two stops, and the third's points with their siding
    stop(-65, T1, PI); stop(-65, T2, PI)
    s.put("modern/infra/points", -75, T3); stop(-95, T3, PI)
    # the trains: an electric express at the first platform, a goods train on the third
    train = lambda path, x, z: s.put("modern/rail/" + path, x, z, y=RAIL)
    for path, x in (("electric-locomotive", 44), ("carriage", 19.5), ("carriage", -8.5)): train(path, x, T1)
    for path, x in (("diesel-locomotive", 40), ("box-wagon", 21), ("flat-wagon", 1.6), ("box-wagon", -17.8)): train(path, x, T3)
    return s, [], "Railway station", "1950-2030", "the railway: a through station with its glazed shed, an express at the platform and a goods train on the through line, a level crossing, a bend, a set of points and the buffer stops"


def bus_station():
    s = Site()
    s.put("modern/infra/bus-station", 0, 0)
    for path, x, z in (("coach", -14, 7.5), ("bus", 4, -7.5)): s.put("modern/vehicles/" + path, x, z, 0 if z > 0 else PI)
    s.put("modern/vehicles/lorry", -30, 15)
    s.put("modern/vehicles/motorcycle", 30, 15, Q); s.put("modern/vehicles/bicycle", 32, 15, Q); s.put("modern/furniture/wheelchair", 27.5, 15, Q)
    # the tram's own track along the front, its platform beside it
    for x in range(-25, 26, 10): s.put("modern/infra/track-straight", x, 24)
    s.put("modern/rail/tram", 0, 24, y=RAIL)
    for x in (-5, 5): s.put("modern/infra/platform", x, 24 + 4.65, params={"canopy": 0, "board": 0})
    for x, yaw in ((-35, PI), (35, 0)): s.put("modern/infra/buffer-stop", x, 24, yaw)
    return s, [], "Bus station", "1950-2030", "the bus station: the bays under their canopy, the waiting hall, a coach and a bus at the kerb, the tram at its stop along the front"


def driving_ground():
    s = Site()
    R = "modern/infra/"
    # a loop of real roads: the roundabout, the zebra crossing, the crossroads, down to the T and round the bend back
    s.put(R + "roundabout", 0, 0); s.put(R + "zebra-crossing", 30, 0); s.put(R + "road-crossroads", 43.5, 0); s.put(R + "road-straight", 57, 0)
    for z in (13.5, 23.5, 33.5): s.put(R + "road-straight", 43.5, z, Q)
    s.put(R + "road-t-junction", 43.5, 47, PI)
    s.put(R + "road-straight", 57, 47)
    for x in (30, 20): s.put(R + "road-straight", x, 47)
    s.put(R + "road-curve", 15, 47, PI)
    s.slab("road gap", -3.5, 25, 3.5, 32, 0.02)
    S = "modern/street/"
    s.line([S + p for p in ("sign-speed-30", "sign-speed-50", "sign-crossing")], 22, -6.2, dx=7)
    s.put(S + "traffic-light", 34.2, 6.2, PI); s.put(S + "traffic-light", 52.8, -6.2)
    s.put(S + "pedestrian-light", 37, 6.2, Q)
    s.put(S + "sign-stop", 37.2, 36, Q); s.put(S + "sign-give-way", 6.2, 27, Q); s.put(S + "sign-no-entry", 62.5, 6.2)
    s.put(S + "road-sign", 62.5, -6.2); s.put(S + "direction-sign", 49.8, 38.5)
    s.line([S + "guard-rail"] * 5, 20, 53, dx=2.06, yaw=Q)
    s.line([S + "crash-barrier"] * 3, 62.6, 43.2, dz=4)
    s.line([S + "bollard"] * 5, 30, 41, dx=1.5)
    s.put(S + "hydrant", 25, 41); s.put(S + "phone-box", 15, 34); s.put(S + "post-box", 17, 34)
    return s, [PAVED], "Driving ground", "1960-2030", "the learners' driving ground: a loop of real roads -- a roundabout, a zebra crossing, a crossroads with its lights, a T-junction, a bend -- with the signs, the barriers and the street's furniture"


def building_site():
    s = Site()
    M = "modern/machines/"
    s.fenced(24, 18, 7, "picket", 1.6)
    s.slab("yard", -23.5, -17.5, 23.5, 17.5, 0.02)
    s.slab("foundation", -16, -13, 4, -3, 0.5)
    for i, (x, z) in enumerate((x, z) for x in (-15, -8.5, -2, 3) for z in (-12, -4)):
        s.add(f"column {i + 1}", {"type": "box", "width": 0.4, "length": 0.4, "height": 3.2, "at": [at(x, 0.5, z)]})
    s.put(M + "tower-crane", -8, 3)
    s.put(M + "excavator", 12, -9, 0.6); s.put(M + "bulldozer", 15, 3, PI); s.put(M + "mixer-truck", 4, 9)
    s.put("modern/sea/container-20", -17, 12); s.put("modern/cargo/pallet-sacks", -9, 13); s.put("modern/cargo/pallet-sacks", -7, 13)
    return s, [{"parts": ["yard"], "pattern": "stone/sand", "palette": "earth"}, {"parts": ["foundation", "column"], "pattern": "stone/plaster", "palette": "granite"}, WOOD], \
        "Building site", "1950-2030", "a building site: the first storey's columns on their foundation, the tower crane, an excavator, a bulldozer and a mixer truck, the site hut's container"


def power_farm():
    s = Site()
    for r in range(3):
        for c in range(4): s.put("modern/energy/solar-array", -13.5 + 9 * c, -9 + 8 * r, Q, seed=1)
    s.line(["modern/energy/power-pylon"] * 2, -26, 3, dx=52)
    s.line(["modern/energy/utility-pole"] * 3, -20, 16, dx=20)
    s.put("modern/machines/tractor", 14, 15.5)
    s.put("modern/garden/charging-post", -14, 14)
    return s, [], "Solar field", "1990-2030", "a field of solar arrays between two pylons, the farm's tractor by it"


def garden_park():
    s = Site()
    G = "modern/garden/"
    s.fenced(13, 10, 3, "picket", 1.0)
    s.slab("path", -0.8, -9, 0.8, 10)
    for path, x, z, yaw in (("trampoline", -9, -6, 0), ("garden-table", 8.5, -6, 0), ("picnic-table", -5, 5, 0), ("picnic-table", -9, 5, 0), ("kettle-barbecue", -7, 7.3, 0),
                            ("sandpit", -4, -2, 0), ("sun-lounger", 4, -2.2, 0), ("sun-lounger", 4, -3.6, 0), ("bird-table", 4, 3, 0), ("rotary-airer", 9.5, 2, 0),
                            ("compost-bin", 11.8, -8.8, 0), ("water-butt", 10.6, -8.9, 0), ("lawnmower", 5, 6, 0.6), ("wheelbarrow", 8, 6.5, 2.2),
                            ("hose-reel", 9, -9.2, 0), ("recycling-bins", 10.5, 9.2, PI), ("letterbox", 2.1, 9.5, 0), ("kick-scooter", -2, 7, 0.4)):
        s.put(G + path, x, z, yaw)
    return s, [{"parts": ["path"], "pattern": "floors/flagstones", "palette": "granite"}, {"pattern": "timber/boards", "palette": "pine"}], \
        "Garden", "1960-2030", "the allotment garden: the picnic tables and the barbecue, the children's sandpit and trampoline, the washing, the mower, the compost and the bins"


def home_store():
    s = Site()
    W, D, H, y = 18.0, 11.0, 3.4, 0.12
    s.slab("floor", -W / 2, -D / 2, W / 2, D / 2, y)
    glass = lambda a, w: op(a, w, 0.35, 2.9, FLAT, glass=True)
    front = [glass(-6, 4), glass(6, 4), op(0, 1.8, 0, 2.3, FLAT, glass=False)]
    s.add("walls", {"type": "enclosure", "plan": {"rect": [W, D], "chamfer": 0.05}, "thickness": 0.3, "height": H, "openings": [], "at": [at(0, y, 0)], "faces": {"2": front}})
    s.add("roof slab", {"type": "box", "width": W + 0.6, "length": D + 0.6, "height": 0.3, "at": [at(0, y + H, 0)]})
    HH, EL = "modern/household/", "modern/electronics/"
    zb, zf = -D / 2 + 0.75, D / 2 - 1.4
    # along the back wall the big appliances, down the middle the counters with the small ones, the rooms at the sides
    for i, p in enumerate((EL + "fridge-freezer", EL + "washing-machine", HH + "dishwasher", EL + "cooker", HH + "shower", HH + "pedestal-basin", HH + "bathtub", HH + "radiator")):
        s.put(p, -8 + 1.35 * i + (0.7 if i > 5 else 0) + (0.7 if i > 6 else 0), zb, y=y)
    s.put(HH + "clothes-airer", 6.2, zb + 0.2, y=y); s.put(HH + "ironing-board", 7.6, zb + 1.6, Q, y=y)
    for i, z in enumerate((-1.6, 0.6)):
        s.add(f"counter {i + 1}", {"type": "box", "width": 6.0, "length": 0.8, "height": 0.8, "at": [at(-1.5, y, z)]})
    for i, p in enumerate(("coffee-machine", "electric-kettle", "toaster", "sewing-machine")): s.put(HH + p, -4 + 1.6 * i, -1.6, y=y + 0.8, solid=False)
    for i, p in enumerate(("microwave", "printer", "radio", "desk-phone", "laptop", "smartphone")): s.put(EL + p, -4.1 + 1.0 * i, 0.6, Q, y=y + 0.8, solid=False)
    s.put(HH + "bunk-bed", -7.4, zf - 0.2, y=y); s.put(HH + "cot", -7.6, 1.8, y=y); s.put(HH + "chest-of-drawers", -7.8, 0.2, Q, y=y); s.put(HH + "high-chair", -5.4, 2.2, y=y)
    s.put(HH + "cheval-mirror", 7.8, zf, -Q, y=y); s.put(HH + "coat-stand", 6.6, zf, y=y); s.put(HH + "shoe-rack", 5.4, zf, y=y)
    s.put(HH + "laundry-basket", 8, 0.6, y=y); s.put(HH + "pedal-bin", 8.1, 1.4, y=y); s.put(HH + "vacuum-cleaner", 5.2, 1.4, y=y)
    s.put(HH + "standing-fan", 4.2, 2.6, y=y); s.put(HH + "stepladder", 6.6, 1.9, y=y); s.put(EL + "loudspeaker", 3.2, -1.6, y=y)
    s.put(HH + "ceiling-fan", 0, 1.8, y=y + H, solid=False)
    s.put(EL + "desktop-computer", 5.0, -1.4, Q, y=y + 0.8, solid=False)
    s.add("desk", {"type": "box", "width": 1.4, "length": 0.9, "height": 0.8, "at": [at(5.0, y, -1.4)]})
    s.add("door", {"type": "marker", "role": "door", "at": [at(0, y, D / 2 - 0.15)], "data": {"w": 1.8, "h": 2.3, "panel": 0}})
    return s, [{"parts": ["floor"], "pattern": "floors/flagstones", "palette": "stone"}, {"parts": ["counter", "desk"], "pattern": "timber/planks", "palette": "pine"},
               {"parts": ["roof slab"], "color": "#5c6166", "accent": "#474b50"}, {"pattern": "stone/plaster", "palette": "plaster-white"}], \
        "Household store", "1995-2030", "the household store: everything for the kitchen, the bathroom, the laundry and the children's room on show behind its shop windows"


def arms_museum():
    s = Site()
    # a submarine of the war laid up ashore as a museum, the small arms in their glass-topped cases by its bow
    s.slab("yard", -38, -7, 38, 9)
    for i, x in enumerate((-24, -12, 0, 12, 24)): s.add(f"cradle {i + 1}", {"type": "box", "width": 1.0, "length": 5.0, "height": 0.9, "at": [at(x, 0, 0)]})
    s.put("modern/sea/submarine-1940", 0, 0, y=0.6)
    for i, (path, lie) in enumerate((("bolt-rifle", 0.14), ("assault-rifle", 0.24), ("lmg", 0.32), ("smg", 0.22), ("shotgun", 0.19), ("pistol", 0.14), ("revolver", 0.12))):
        x = -9 + 3 * i
        s.add(f"case {i + 1}", {"type": "box", "width": 1.6, "length": 0.6, "height": 0.9, "at": [at(x, 0, 6.8)]})
        s.put("modern/arms/" + path, x, 6.8, y=0.9 + lie, solid=False)
    return s, [{"parts": ["yard"], "pattern": "floors/flagstones", "palette": "granite"}, {"parts": ["cradle"], "pattern": "stone/plaster", "palette": "granite"},
               {"parts": ["case"], "color": "#3d4247", "accent": "#2c3034"}], \
        "Naval museum", "1950-2030", "the naval museum: a submarine of 1940 laid up ashore on its cradles, and the small arms of a century on their plinths"


# ---- before the motor car ---------------------------------------------------------------------------------------------
def coach_yard():
    s = Site()
    s.fenced(14, 9, 5)
    s.slab("yard", -13.5, -8.5, 13.5, 8.5, 0.02)
    for path, x in (("omnibus", -11), ("stagecoach", -6.4), ("brougham", -1.8), ("hansom", 2.8), ("gig", 7.4)):
        s.put("modern/carriages/" + path, x, -2.5, Q)
    s.put("furniture/trough-fountain", 10, 5)
    for i, x in enumerate((-10.5, -9.4)): s.put("tools/straw-bale", x, 6.5)
    return s, [GRAVEL, WOOD], "Coach yard", "1838-1910", "the livery's coach yard: the omnibus and the stagecoach, a brougham, a hansom cab and a gig, their shafts to the gate"


def railway_halt():
    s = Site()
    for x in range(-45, 46, 10): s.put("modern/infra/track-straight", x, 0)
    for x, yaw in ((-55, PI), (55, 0)): s.put("modern/infra/buffer-stop", x, 0, yaw)
    for path, x in (("steam-locomotive", 24), ("carriage", 0.6), ("carriage", -27.4)): s.put("modern/rail/" + path, x, 0, y=RAIL)
    s.slab("platform", -30, 1.65, 20, 6.5, 1.3)
    s.add("platform steps", {"type": "box", "width": 1.2, "length": 2.4, "height": 0.65, "at": [at(20.6, 0, 4)]})
    for x in (-18, 4): s.put("modern/street/bench", x, 5.8, Q, y=1.3)
    for i, (x, z) in enumerate(((-15.5, 5.4), (-15.4, 6.0), (6.5, 5.7))): s.put("tools/suitcase", x, z, 0.3 * i, y=1.3)
    return s, [{"parts": ["platform", "platform steps"], "pattern": "stone/ashlar", "palette": "granite"}], \
        "Railway halt", "1850-1914", "the branch line's halt: the steam locomotive and its two carriages at the stone platform, the travellers' cases by the benches"


def waggon_yard():
    s = Site()
    s.fenced(13, 8, 5, "wattle")
    C = "carriages/"
    for path, x in (("tumbrel", -10), ("hung-waggon", -5.5), ("queens-waggon", -1), ("farm-sledge", 3.5)): s.put(C + path, x, -2.5, Q)
    s.put(C + "horse-litter", 8.5, -3, Q, y=-0.16)                   # (its poles on two sawhorses, off its horses)
    for z in (-5.2, -0.8): s.put("furniture/sawhorse", 8.5, z)
    s.put(C + "hand-sledge", 7, 4.5, 0.4); s.put("tools/wheelbarrow", -9, 4, 0.5)
    s.put("furniture/woodpile", -5, 5); s.put("tools/hatchet", -3.0, 5.6)
    return s, [WOOD], "Waggon yard", "1200-1550", "the waggon yard: the farm's tumbrel, the hung waggon and the lady's painted one, a horse litter on its trestles, the sledges kept for the winter"


def sleigh_yard():
    s = Site()
    s.fenced(9, 6.5, 4)
    for path, x in (("travelling-sleigh", -6), ("court-sleigh", -2), ("farm-sledge", 2.2)): s.put("carriages/" + path, x, -1.5, Q)
    s.put("carriages/hand-sledge", 6.5, -1, 0.3); s.put("furniture/woodpile", 5, 3.2)
    return s, [WOOD], "Sleigh yard", "1450-1700", "the sleigh yard: the covered travelling sleigh, the court's gilded one, the farm sledge and the children's"


def norse_yard():
    s = Site()
    s.fenced(8, 6, 4, "wattle")
    for path, x in (("viking-sleigh", -4.5), ("farm-sledge", 0)): s.put("carriages/" + path, x, -1.2, Q)
    s.put("carriages/hand-sledge", 4, -1.5, 0.3); s.put("furniture/woodpile", 4, 3); s.put("tools/hatchet", 6.2, 3.4)
    return s, [WOOD], "Sledge yard", "800-1050", "the sledge yard: the carved sleigh, the farm sledge and the hand sledge, the winter's wood"


def engine_park():
    s = Site()
    for x in (-8, -4.5, -1): s.put("siege/ballista", x, 0, Q)
    s.put("siege/onager", 4, 0, Q)
    return s, [], "Engine park", "-200-400", "the legion's artillery: three ballistae and an onager"


def greengrocer():
    s = Site()
    F = "food/"
    heap = lambda path, a, n=5: [(F + path, a + 0.085 * (i % 3) - 0.085, -0.12 + 0.16 * (i // 3), 0.7 * i) for i in range(n)]
    s.table(-2.2, 0, heap("peach", -0.65) + heap("orange", -0.22) + heap("lemon", 0.22) + heap("melon", 0.65, 4))
    s.table(0, 0, heap("tomato", -0.65) + heap("potatoes", -0.2, 4) + heap("mushroom", 0.25) + heap("marrow", 0.65, 2))
    s.table(2.2, 0, heap("apple", -0.65) + heap("pear", -0.22) + heap("cabbage-head", 0.3, 3))
    for i, x in enumerate((-3.6, 3.6)): s.put("tools/basket", x, 0.2)
    s.put("tools/wheelbarrow", -4.8, -0.6, 0.6); s.put("tools/watering-can", 4.4, -0.6); s.put("tools/crate", 4.6, 0.6)
    return s, [], "Greengrocer", "1600-1900", "the greengrocer's tables by the road: peaches, oranges, lemons and melons, tomatoes, potatoes, mushrooms and marrows"


def flea_market():
    s = Site()
    T, W = "tools/", "tableware/"
    s.table(-3.2, 2, [(T + "globe", -0.65, 0), (T + "trumpet", -0.15, 0.05), (T + "hunting-horn", 0.35, -0.05), (T + "caduceus", 0.7, 0)])
    s.table(0, 2, [(W + "goblet", -0.75, 0.1), (W + "goblet", -0.62, -0.1), (W + "frying-pan", -0.3, 0), (T + "ladle", 0.1, 0), (T + "wooden-spoon", 0.3, 0), (T + "kitchen-knife", 0.5, 0), (W + "jug", 0.75, 0)])
    R = "furniture/"
    for path, x, z in (("armoire", -4, -2), ("cassone", -1.6, -2), ("gothic-chair", 0.2, -2), ("strongbox", 1.6, -2), ("washstand", 3, -2), ("bathtub", 4.9, -1.9)): s.put(R + path, x, z)
    s.put(R + "joint-stool", 2.0, 1.6); s.put(R + "ladder-back-chair", 3.0, 1.7, 0.4); s.put(T + "suitcase", 4.0, 1.8, 0.3); s.put(T + "suitcase", 4.1, 2.4, -0.2)
    s.put(T + "crutch", -4.95, -1.75)
    return s, [], "Flea market", "1550-2030", "the flea market: old furniture on the grass, a globe, a trumpet and a hunting horn, kitchen things and cases on the tables"


def ploughland():
    s = Site()
    s.slab("ploughed", -9, -6, 9, 6, 0.04)
    s.put("tools/plough", 0, 0.6, 0, y=0.04); s.put("tools/sack-standing", -8, 5.4); s.put("tools/wheelbarrow", 7.4, 5, 0.4)
    return s, [{"parts": ["ploughed"], "pattern": "stone/sand", "palette": "earth"}], "Ploughland", "-500-1900", "a strip of ploughed earth, the plough left standing in the furrow"


def climbers_garden():
    s = Site()
    s.fenced(8, 6, 2.4, "picket", 1.0)
    s.slab("path", -0.7, -5, 0.7, 6)
    grow = lambda kind, x, z, yaw=0.0: s.add(kind.replace("-", " "), {"type": "marker", "role": "plant", "at": [at(x, 0, z, yaw)], "data": {"kind": "tree", "species": kind}})
    for kind, x, z in (("wisteria", -4, -3.4), ("grapevine", 4, -3.4), ("climbing-rose", -5.5, 2), ("clematis", -2.8, 2), ("vineyard", 3, 1), ("hop", 6, 1.6), ("ivy", 0, -5.4)):
        grow(kind, x, z)
    s.put("furniture/bench", 0, -4.4)
    return s, [{"parts": ["path"], "pattern": "floors/flagstones", "palette": "granite"}, {"pattern": "timber/boards", "palette": "oak-grey"}], \
        "Climbers' garden", "1000-1800", "the climbers' garden: a wisteria and a grapevine over their pergolas, a rose and a clematis on lattices, a row of vines on wires, hops up their poles, ivy on a piece of old wall"


INDOORS = {"home-store"}   # (furnished rooms, given room by code/js/arch/room.js; the open plots stand as set out: `fit` false)
SITES = {"airfield": airfield, "air-terminal": air_terminal, "railway": railway, "bus-station": bus_station, "driving-ground": driving_ground, "building-site": building_site, "power-farm": power_farm,
         "garden-park": garden_park, "home-store": home_store, "arms-museum": arms_museum, "coach-yard": coach_yard, "railway-halt": railway_halt, "waggon-yard": waggon_yard,
         "sleigh-yard": sleigh_yard, "norse-yard": norse_yard, "engine-park": engine_park, "greengrocer": greengrocer, "flea-market": flea_market, "ploughland": ploughland, "climbers-garden": climbers_garden}


def index(keys):
    """the sites named in the catalogue, once each"""
    path = os.path.join(ROOT, "assets", "index.json")
    doc = json.load(open(path))
    cats = {c["name"]: c["paths"] for c in doc["categories"]}
    for cat, stem in (("Village", "architecture/village/"), ("Finishes", "finishes/")):
        cats[cat] += [stem + k for k in keys if stem + k not in cats[cat]]
    with open(path, "w") as f: json.dump(doc, f, indent=2, ensure_ascii=False)


def main(keys):
    keys = keys or list(SITES)
    for key in keys:
        s, rules, name, era, about = SITES[key]()
        s.lifted().write(f"assets/architecture/village/{key}.json", name, about[0].upper() + about[1:], params={"lift": 0, "_lift": "the height of the land it lies on"}, era=era, region="any", site={"origin": True}, **({} if key in INDOORS else {"fit": False}))
        write_json(f"assets/finishes/{key}.json", {"name": name, "building": "architecture/village/" + key, "_about": about, "rules": rules or [{"pattern": "stone/plaster", "palette": "granite"}]})
    index(keys)


if __name__ == "__main__":
    main(sys.argv[1:])
