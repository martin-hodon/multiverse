# THE PALACE OF WESTMINSTER with the ELIZABETH TOWER ("Big Ben"), London -- Charles Barry and A. W. N. Pugin, 1840-70,
# Perpendicular Gothic Revival; WESTMINSTER HALL (1097, roof 1393-1401) kept from the medieval palace. Rebuilt 2026-12-23
# on its OpenStreetMap plan (code/tools/archgen/osm/westminster.json, (c) OpenStreetMap contributors, ODbL 1.0) from the
# Gothic Revival library (neogothic.py: facade_block, turret, great_gable), the Perpendicular one (perpgothic.py:
# hammerbeam, clock_face, rooms, benches, flight_to) and the clock dial (clocks.py: components/clock-dial).
#
# FRAME: the OSM plan turned 7.13 degrees (the river front's line) -- x NORTH along the Thames (the Elizabeth Tower at +x,
# the Victoria Tower at -x), z EAST to the river (the river front's face at z 49, the terrace to z 59.7), y up; the origin
# the middle of the Central Lobby (OSM "Central Hall").
# FROM OSM (outlines, rounded): the palace's outline and its ten courts (the multipolygon's inner rings); the river
# front's line (z 49) and the projecting end pavilions (to z 59.7) at x -132..-103 and 105..134; the Terrace (x -103..105);
# WESTMINSTER HALL x 7.5..91.6 (its inside 73.2 x 20.7 m, OSM's room 73.6 long); St Stephen's Porch and Hall; the Central
# Lobby (OSM's room 21 m across its walls); the chain of rooms on the axis (z 1.2) -- the Lords' chamber (x -70.6..-41.4),
# the Peers' Lobby, the Commons' (Members') Lobby (28.9..43.3), the Commons' chamber (49.4..71.2) and the division lobbies
# beside it; the VICTORIA TOWER (x -133..-109, z -40..-16, tagged 96 m) and the ELIZABETH TOWER (139.3..153.3, -13.5..0.5);
# New Palace Yard and Old Palace Yard.
# SOURCED (Wikipedia, Palace of Westminster / Big Ben / Victoria Tower): the Elizabeth Tower 96 m, its dials 7 m across
# centred 54.9 m up, Anston limestone, the spire of cast-iron plates; the Victoria Tower 98.5 m, its pyramidal cast-iron
# roof, the flagstaff 22 m, the Sovereign's Entrance arch 15 m high; the Central Tower 91 m, octagonal; the Central Lobby
# 18 m across and 23 m to its vault's boss; the Commons' chamber 14 x 20.7 m, the Lords' 13.7 x 24.4 m, the Peers' Lobby
# 12 m square and 10 m high, the Members' Lobby a cube of 13.7 m; the chambers on the principal (first) floor; Westminster
# Hall 73 x 20.7 m under the hammerbeam roof, thirteen trusses.
# ESTIMATED: the principal floor 4.8 m up; the ranges' heights (the river front 22 m to its parapet, the pavilions 26.5);
# the bays (3.65 m); the roofs' pitches; Westminster Hall's walls (12 m) and roof (to 26.7); the steps from the Hall up
# to St Stephen's Porch (2.4 m) and on to St Stephen's Hall; the towers' storey heights; the ranges between the courts as
# rectangles fitted to OSM's outline (within ~2 m).
# NOT BUILT: the rooms off the axis (libraries, committee rooms, the Royal Gallery, the Robing Room, the Speaker's House
# inside), the stairs up to the chambers' galleries (built, not walked), the statues and heraldry but for the Sovereign's
# Entrance's niches (the panelling is the wall's finish), the railings of New Palace Yard, the river wall below the terrace.
#     python3 code/tools/archgen/westminster.py
import os, sys, json, math, fcntl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from neogothic import Rect, facade_block, turret, great_gable, POINTED, r4, Q
from perpgothic import PERP_HEAD, perp, hammerbeam, clock_face, rooms, benches, flight_to
from kit import Doc, ROOT, write_json, comp

D = Doc()
add = lambda n, d: D.add(n, d)
PF = 4.8                     # the principal floor
AX = 1.2                     # the axis of the chambers (z)

# ---------------------------------------------------------------- the storeys of the fronts
H = 22.0
ST = ({"kind": "window", "h": 4.8, "w": 1.5, "sill": 1.0, "clear": 0.8, "head": PERP_HEAD},
      {"kind": "window", "h": 6.6, "w": 2.1, "sill": 1.1, "clear": 0.8, "head": PERP_HEAD, "tracery": perp(3)},
      {"kind": "window", "h": 5.4, "w": 1.6, "sill": 1.0, "clear": 0.8, "head": PERP_HEAD},
      {"kind": "window", "w": 1.3, "sill": 1.0, "clear": 0.9, "head": PERP_HEAD})
PIERS = {"w": 0.5, "d": 0.4, "up": 1.6}
PIN = {"w": 0.5, "h": 1.0, "s": 2.0, "crockets": 1}
CREST = {"h": 0.9, "panel": 1.0}
CREST2 = {"h": 0.9, "panel": 1.8}            # (the cresting on the fronts seen less: coarser panels)
ROOF = {"form": "hip", "pitch": 42, "overhang": 0.15}
PLAIN = ({"kind": "window", "h": 4.8, "w": 1.3, "sill": 1.2, "clear": 0.8, "head": PERP_HEAD},
         {"kind": "window", "h": 6.6, "w": 1.6, "sill": 1.2, "clear": 1.0, "head": PERP_HEAD},
         {"kind": "window", "w": 1.4, "sill": 1.2, "clear": 1.0, "head": PERP_HEAD})

def rng(nm, rect, h, about=None, **kw):
    """a plain range between the courts: lancets every 7.3 m on the faces it shows, a hip roof"""
    kw.setdefault("fronts", ()); kw.setdefault("storeys", PLAIN); kw.setdefault("bay", 3.65); kw.setdefault("plain_bay", 7.3)
    kw.setdefault("roof", ROOF)
    return facade_block(add, nm, rect, h, about=about, **kw)


def pierce(nm, rect, face, w_at, w, h, y=PF, about=None, head=None):
    """a DOOR through a range's wall on the principal floor (y over the ground): the door `w` wide, `h` high at the world
    x (faces pz/nz) or z (px/nx) w_at in face `face` of the facade_block `nm`; the window it would cut is dropped"""
    from neogothic import FACE_NO
    enc = D.parts[f"{nm} walls"]; faces = enc.setdefault("faces", {})
    a = r4(rect.along(face, w_at)); k = FACE_NO[face]
    head = head or PERP_HEAD
    door = {"at": a, "width": w, "sill": 0, "springing": r4(h - w / 2 * math.sqrt(1 + 2 * head.get("spread", 1.0))), "head": head, "glass": False}
    tl = faces.get(k) or []
    if not tl: faces[k] = [{"h": y, "openings": []}, {"openings": [door]}]; return
    acc = 0.0
    for t in tl:
        if abs(acc - y) < 1e-6:
            t["openings"] = [o for o in t["openings"] if abs(o["at"] - a) > (o["width"] + w) / 2 + 0.3] + [door]; return
        acc += t.get("h", 0.0)
    raise ValueError(f"{nm}: no tier starts at {y}")

# ---------------------------------------------------------------- THE RIVER FRONT (OSM: its face at z 49)
RIV = [("river front south", -103.0, -38.0), ("river front middle", -30.0, 31.0), ("river front north", 39.0, 105.0)]
for nm, x0, x1 in RIV:
    facade_block(add, nm, Rect(x0, x1, 33.5, 49.0), H, fronts=("pz",), plain=("nz",), storeys=ST, bay=3.65, plain_bay=7.3, piers=PIERS, pinnacle=PIN,
                 cresting=CREST, roof=ROOF,
                 about="the RIVER FRONT along the Thames: Perpendicular panelling in narrow bays between buttress shafts, a pinnacle on every one over the openwork parapet, the principal floor's windows of three lights" if "middle" in nm else None)
for nm, x0, x1 in (("river break south", -38.0, -30.0), ("river break north", 31.0, 39.0)):
    facade_block(add, nm, Rect(x0, x1, 33.5, 49.7), H + 2.5, fronts=("pz",), plain=(), storeys=ST, bay=4.0, piers=PIERS, pinnacle=PIN, cresting=CREST,
                 corner_up=0.0, roof={"form": "hip", "pitch": 55, "overhang": 0.15},
                 about="the river front's two breaks, a little forward and higher, under steep roofs (OSM: the face at 49.6)" if "south" in nm else None)
    turret(add, f"{nm} turrets", [[r4(x), 0, 48.6] for x in (x0 + 1.0, x1 - 1.0)], W=2.2, H=r4(H + 6.0), sides=8, t=0.35, win=0.5, every=14.0, blind=14.0,
           spire={"kind": "pinnacle", "w": 2.3, "collar": 0.4, "rise": 4.5, "sides": 8, "crockets": 2})
# the END PAVILIONS standing forward to the river (OSM: to z 59.7): the Lords' end (south) and the Speaker's House (north)
for nm, x0, x1, fr in (("south pavilion", -132.0, -103.0, ("pz", "nx", "px")), ("north pavilion", 105.0, 134.0, ("pz", "px", "nx"))):
    R_ = Rect(x0, x1, 33.5, 59.7)
    facade_block(add, nm, R_, 26.5, fronts=fr, plain=("nz",), storeys=ST, bay=3.65, piers=dict(PIERS, up=2.4), pinnacle={"w": 0.6, "h": 1.2, "s": 2.4, "crockets": 2},
                 cresting=CREST, roof={"form": "hip", "pitch": 58, "overhang": 0.2},
                 about="the END PAVILIONS standing forward to the river, higher, under steep roofs, octagonal turrets on their river corners" if "south" in nm else None)
    turret(add, f"{nm} turrets", [[r4(x), 0, 58.4] for x in (x0 + 1.4, x1 - 1.4)], W=3.2, H=31.5, sides=8, t=0.4, win=0.6, every=11.5, blind=20.0,
           spire={"kind": "pinnacle", "w": 3.3, "collar": 0.5, "rise": 7.0, "sides": 8, "crockets": 3},
           about="the octagonal turrets on the pavilions' river corners" if "south" in nm else None)

# ---------------------------------------------------------------- THE RANGES ROUND THE COURTS (OSM's inner rings)
rng("committee range", Rect(-86.0, 90.5, 25.6, 33.5), 20.0, plain=("nz",), about="the range of the committee rooms behind the river front, on the courts")
SPS = Rect(-123.0, -42.8, -6.5, 10.5)
rng("spine south", SPS, H, plain=("pz", "nz"), about="the SPINE on the axis: the Royal Gallery, the Prince's Chamber, the Lords' chamber")
SPN = Rect(-42.8, 90.5, -12.0, 12.3)
rng("spine north", SPN, H, plain=("pz", "nz"), about="the spine north of it: the Peers' Lobby, the Central Lobby, the Members' Lobby, the Commons' chamber")
for k, (x0, x1, z1) in enumerate(((-86.0, -75.6, 33.5), (-41.9, -26.7, 25.6), (-10.1, 11.4, 25.6), (28.6, 43.5, 25.6), (80.1, 90.5, 25.6))):
    rng(f"cross range {k + 1}", Rect(x0, x1, 10.5 if x1 < -42 else 12.3, z1), 20.0, plain=("px", "nx"), about="the cross ranges between the courts" if k == 0 else None)
# the doors on the principal floor through the spine's walls: from St Stephen's Hall (west), to the Lower Waiting Hall (east)
pierce("spine north", SPN, "nz", 1.5, 4.0, 6.2)
# (the spine's roof stops either side of the Central Lobby, where the Central Tower rises out of it: x -10.4..11.6)
_r = D.parts["spine north roof"]
_r["length"], _r["at"] = 32.4, [[-26.6, _r["at"][0][1], _r["at"][0][2], _r["at"][0][3]]]
add("spine north roof 2", {**_r, "length": 78.7, "at": [[51.15, _r["at"][0][1], _r["at"][0][2], _r["at"][0][3]]]})
pierce("spine north", SPN, "nx", AX, 2.6, 4.4)
pierce("spine south", SPS, "px", AX, 2.6, 4.4)
pierce("spine north", SPN, "pz", 0.6, 4.2, 6.2)
pierce("cross range 3", Rect(-10.1, 11.4, 12.3, 25.6), "nz", 0.6, 4.2, 6.2)
facade_block(add, "south front", Rect(-132.0, -123.0, -16.0, 33.5), H, fronts=("nx",), plain=("px",), storeys=ST, bay=3.65, plain_bay=7.3, piers=PIERS,
             pinnacle=PIN, cresting=CREST2, roof=ROOF, about="the SOUTH FRONT on Victoria Tower Gardens, from the tower to the river pavilion")
facade_block(add, "north front", Rect(124.3, 134.0, -12.0, 33.5), H, fronts=("px",), plain=("nx",), storeys=ST, bay=3.65, plain_bay=7.3, piers=PIERS,
             pinnacle=PIN, cresting=CREST2, roof=ROOF, about="the NORTH FRONT on Bridge Street, from the clock tower to the Speaker's House")
rng("commons north range", Rect(90.5, 124.3, -12.0, 3.1), 20.0, plain=("pz",), about="the range north of the Commons, on Speaker's Court")
facade_block(add, "yard range", Rect(91.6, 140.3, -20.0, -12.0), 18.0, fronts=("nz",), plain=(), bay=3.65,
             storeys=({"kind": "window", "h": 5.0, "w": 2.4, "sill": 0.0, "clear": 0.8, "head": PERP_HEAD, "glass": False},
                      {"kind": "window", "h": 6.6, "w": 1.9, "sill": 1.1, "clear": 0.8, "head": PERP_HEAD, "tracery": perp(3)},
                      {"kind": "window", "w": 1.4, "sill": 1.0, "clear": 0.9, "head": PERP_HEAD}),
             piers=PIERS, pinnacle=PIN, cresting=CREST2, roof=ROOF, about="the range on NEW PALACE YARD, its ground storey an open arcade")
rng("tower link", Rect(134.0, 140.3, -12.0, 0.0), 18.0, plain=("pz",), about="the link to the clock tower")
facade_block(add, "land front", Rect(-109.0, -6.5, -38.0, -21.5), H, fronts=("nz",), plain=("pz",), storeys=ST, bay=3.65, plain_bay=7.3, piers=PIERS,
             pinnacle=PIN, cresting=CREST2, roof=ROOF, about="the LAND FRONT on Old Palace Yard (the House of Lords' side)")
facade_block(add, "peers entrance", Rect(-63.0, -54.0, -42.5, -37.0), 15.0, fronts=("nz",), plain=(), bay=4.5, piers=dict(PIERS, up=2.0),
             storeys=({"kind": "window", "h": 7.0, "w": 2.6, "sill": 1.0, "clear": 1.0, "head": PERP_HEAD}, {"kind": "window", "w": 1.8, "sill": 1.0, "clear": 1.0, "head": PERP_HEAD, "tracery": perp(3)}),
             doors=[("nz", -58.5, 3.0, 5.0)], pinnacle={"w": 0.6, "h": 1.2, "s": 2.6, "crockets": 2}, cresting=CREST, corner_up=3.0,
             roof={"form": "hip", "pitch": 50, "overhang": 0.15}, about="the Peers' Entrance, a porch on Old Palace Yard (OSM)")
for k, R_ in enumerate((Rect(-109.0, -103.8, -21.5, -6.5), Rect(-123.0, -109.0, -16.0, -6.5), Rect(-85.8, -69.2, -21.5, -6.5), Rect(-42.8, -6.5, -21.5, -12.0))):
    rng(f"land wing {k + 1}", R_, 20.0, plain=("px", "nx") if k != 3 else ("px", "nx", "nz"), about="the wings between the land front's courts" if k == 0 else None)
rng("commons link", Rect(33.0, 41.0, -36.85, -12.0), 16.0, plain=("px", "nx"), about="the range from the Commons' side to Westminster Hall (the Commons' entrance corridor)")

# ---------------------------------------------------------------- WESTMINSTER HALL (1097; the hammerbeam roof 1393-1401)
WX0, WX1, WZ0, WZ1, WT = 9.5, 82.7, -60.75, -40.05, 2.0        # its inside (73.2 x 20.7), walls 2 m
WCX, WCZ, WW, WL = (WX0 + WX1) / 2, (WZ0 + WZ1) / 2, WZ1 - WZ0 + 2 * WT, WX1 - WX0 + 2 * WT
WH = 12.0; WPITCH = 50.0
WRISE = WW / 2 * math.tan(math.radians(WPITCH))
GW = 10.2; GTOP = r4(WRISE * (1 - GW / WW) - 0.1)
HIW = {"at": 0, "width": 2.4, "sill": 7.2, "springing": 9.6, "head": POINTED, "tracery": perp(2)}
long_ops = [dict(HIW, at=r4(a)) for a in [-31.5 + 6.3 * k for k in range(11)]]
add("westminster hall walls", {"type": "enclosure", "plan": {"rect": [r4(WL), r4(WW)]}, "thickness": WT, "height": WH, "courses": True,
    "faces": {"0": [{"openings": long_ops}], "2": [{"openings": long_ops}],
              # the north end (px): the great door from New Palace Yard, the lower lights of the great window over it
              "1": [{"h": 7.4, "openings": [{"at": 0, "width": 4.4, "sill": 0, "springing": 4.4, "head": PERP_HEAD, "glass": False}]},
                    {"openings": [{"at": 0, "width": GW, "sill": 0, "springing": r4(WH - 7.4), "head": {"profile": "flat"}, "glass": False}]}],
              # the south end (nx): up the steps, the door into St Stephen's Porch at 2.4 m, the great south window's foot over it
              "3": [{"h": 2.4, "openings": []}, {"h": 6.4, "openings": [{"at": 0, "width": 4.6, "sill": 0, "springing": 3.4, "head": PERP_HEAD, "glass": False}]},
                    {"openings": [{"at": 0, "width": GW, "sill": 0, "springing": r4(WH - 8.8), "head": {"profile": "flat"}, "glass": False}]}]},
    "tiers": [{"openings": []}], "at": [[r4(WCX), 0, r4(WCZ), 0]],
    "_about": "WESTMINSTER HALL (1097, remodelled 1393-1401): 73.2 x 20.7 m inside (OSM), walls 2 m, high windows along its sides, the north door on New Palace Yard"})
add("westminster hall air", {"type": "interior", "plan": {"rect": [r4(WX1 - WX0), r4(WZ1 - WZ0)]}, "height": WH, "at": [[r4(WCX), 0, r4(WCZ), 0]]})
add("westminster hall roof", {"type": "roof", "form": "gable", "width": r4(WW), "length": r4(WL), "pitch": WPITCH, "overhang": 0.3, "shell": 0.5, "open": "ends",
                              "at": [[r4(WCX), WH, r4(WCZ), Q]], "_about": "its steep lead roof"})
# the GABLES with the great windows: a notch in each where a wall carries the window's upper lights (neogothic.great_gable's rose, squared)
for nm, x, yaw, y0 in (("north", WX1 + WT, Q, 7.4), ("south", WX0 - WT, -Q, 8.8)):
    hw = GW / 2; wh = r4(GTOP + WH - y0)
    ys = r4(WRISE * (1 - GW / WW))                           # (the slope over the notch's sides)
    for k, ol in enumerate(([[r4(-WW / 2), 0], [-hw, 0], [-hw, ys]], [[hw, 0], [r4(WW / 2), 0], [hw, ys]],
                            [[-hw, GTOP], [hw, GTOP], [hw, ys], [0, r4(WRISE)], [-hw, ys]])):
        add(f"westminster hall {nm} gable" + ("" if k == 0 else f" {k + 1}"), {"type": "screen", "outline": ol, "t": WT, "at": [[r4(x), WH, r4(WCZ), yaw]]})
    add(f"westminster hall {nm} window", {"type": "wall", "width": GW, "height": wh, "thickness": WT, "glass": True,
        "tiers": [{"openings": [{"at": 0, "width": 9.0, "sill": 0.7, "springing": r4(wh - 0.6 - 4.5 * math.sqrt(1.7)), "head": PERP_HEAD, "tracery": perp(7)}]}],
        "at": [[r4(x), y0, r4(WCZ), yaw]],
        **({"_about": "THE GREAT NORTH WINDOW over the door, its Perpendicular panels of seven lights; the south one looks into St Stephen's Porch"} if nm == "north" else {})})
# the hammerbeam roof inside: thirteen trusses
trusses = [[r4(WX0 + (WX1 - WX0) * (k + 1) / 14), 0, r4(WCZ), -Q] for k in range(13)]
hammerbeam(add, "hammerbeam", trusses, S=r4(WZ1 - WZ0), Hw=WH, Hr=r4(WH + (WZ1 - WZ0) / 2 * math.tan(math.radians(WPITCH)) - 0.4),
           about="THE HAMMERBEAM ROOF (Hugh Herland, 1393-1401), thirteen trusses: the wall posts on their corbels, the hammer beams out from the wall head on their arch braces, the hammer posts up to the collar, the GREAT ARCH ribs springing low on the walls")
add("westminster hall buttresses", {"type": "box", "width": 1.8, "length": 2.6, "height": 11.0, "at": [[x, 0, r4(WZ0 - WT - 1.3), 0] for x, _, _, _ in trusses],
                                    "_about": "the buttresses on its west side"})
add("westminster hall louvre", {"type": "prism", "plan": {"sides": 6, "radius": 1.6}, "height": 2.4, "at": [[r4(WCX), r4(WH + WRISE - 0.6), r4(WCZ), 0]],
                                "_about": "the louvre on the ridge"})
add("westminster hall louvre spire", {"type": "pinnacle", "w": 3.3, "h": 0.3, "s": 3.4, "sides": 6, "at": [[r4(WCX), r4(WH + WRISE + 1.8), r4(WCZ), 0]]})
# the north front's twin towers either side of the great window (on New Palace Yard)
turret(add, "westminster hall towers", [[r4(WX1 + WT + 1.6), 0, r4(z)] for z in (WZ0 - WT + 2.8, WZ1 + WT - 2.8)], W=5.6, H=27.0, sides=4, t=0.6, win=0.8, every=7.0,
       corners={"w": 0.9, "h": 1.4, "s": 2.8}, spire={"kind": "pinnacle", "w": 5.0, "collar": 0.6, "rise": 5.5, "sides": 4, "crockets": 3},
       about="the TWIN TOWERS of the Hall's north front, either side of the great window")
add("westminster hall floor", {"type": "box", "width": r4(WX1 - WX0), "length": r4(WZ1 - WZ0), "height": 0.1, "walked": True, "at": [[r4(WCX), 0, r4(WCZ), 0]],
                               "_about": "its stone floor"})
# the steps at its south end, up to St Stephen's Porch
add("hall south steps", flight_to(r4(WX0 + 0.2 + 4.2), r4(WCZ), "-x", 11.0, 0.1, 2.4, _about="the broad steps at the Hall's south end, up to St Stephen's Porch"))
add("hall south landing", {"type": "box", "width": r4(WX0 + 0.2 - 5.8), "length": 6.0, "height": 2.4, "walked": True, "at": [[r4((WX0 + 0.2 + 5.8) / 2), 0, r4(WCZ), 0]]})

# ---------------------------------------------------------------- ST STEPHEN'S PORCH AND ST STEPHEN'S HALL
P_ = Rect(-6.5, 7.5, -74.0, -40.5)
PT = 1.0
pdoor = lambda w, h, a=0.0: {"at": r4(a), "width": w, "sill": 0, "springing": r4(h - w / 2 * math.sqrt(1.7)), "head": PERP_HEAD, "glass": False}
add("st stephens porch walls", {"type": "enclosure", "plan": {"rect": [r4(P_.W), r4(P_.D)]}, "thickness": PT, "height": 25.0, "courses": True,
    "faces": {"2": [{"h": 9.0, "openings": [pdoor(4.2, 8.0)]}, {"openings": [{"at": 0, "width": 7.6, "sill": 1.2, "springing": 9.0, "head": PERP_HEAD, "tracery": perp(6)}]}],
              "0": [{"h": 9.0, "openings": [pdoor(4.2, 7.8, r4(P_.cx - 1.5))]}, {"openings": []}],
              "1": [{"h": 9.0, "openings": [pdoor(4.6, 8.0, r4(P_.cz - WCZ))]},
                    {"openings": [{"at": r4(P_.cz - (-68.0)), "width": 2.0, "sill": 2.0, "springing": 9.0, "head": PERP_HEAD, "tracery": perp(2)}]}],
              "3": [{"h": 9.0, "openings": []}, {"openings": [{"at": r4(a), "width": 2.0, "sill": 2.0, "springing": 9.0, "head": PERP_HEAD, "tracery": perp(2)} for a in (-10.0, 0.0, 10.0)]}]},
    "tiers": [{"openings": []}], "at": [[r4(P_.cx), 0, r4(P_.cz), 0]],
    "_about": "ST STEPHEN'S PORCH at the Hall's south end: its great arched entrance from Old Palace Yard, the window over it"})
add("st stephens porch air", {"type": "interior", "plan": {"rect": [r4(P_.W - 2 * PT), r4(P_.D - 2 * PT)]}, "height": 24.0, "at": [[r4(P_.cx), 0, r4(P_.cz), 0]]})
add("st stephens porch roof", {"type": "roof", "form": "gable", "width": r4(P_.W), "length": r4(P_.D), "pitch": 52, "overhang": 0.2, "at": [[r4(P_.cx), 25.0, r4(P_.cz), 0]]})
great_gable(add, "st stephens porch gable", [P_.place("nz", 0, 0.05, 25.0)], w=r4(P_.W), h=r4(P_.W / 2 * math.tan(math.radians(52))), t=0.8,
            pinnacle={"w": 1.0, "h": 1.6, "s": 3.4, "crockets": 2})
turret(add, "st stephens porch turrets", [[r4(x), 0, -73.0] for x in (P_.x0 + 1.0, P_.x1 - 1.0)], W=2.6, H=30.0, sides=8, t=0.4, win=0.6, every=12.0, blind=18.0,
       spire={"kind": "pinnacle", "w": 2.7, "collar": 0.5, "rise": 5.0, "sides": 8, "crockets": 2}, about="the turrets flanking the porch's front")
# inside: up from Old Palace Yard to the porch's floor (2.4), the Hall's steps arriving on it, and on up to St Stephen's Hall
add("porch floor", {"type": "box", "width": r4(P_.W - 2 * PT), "length": 22.6, "height": 2.4, "walked": True, "at": [[r4(P_.cx), 0, -57.2, 0]],
                    "_about": "the porch's floor at the head of the Hall's steps"})
add("porch west steps", flight_to(r4(P_.cx - 1.5), -72.95, "+z", 4.0, 0.0, 2.4))
add("porch east steps", flight_to(r4(P_.cx), -45.95, "+z", 6.0, 2.4, PF, _about="the steps up into St Stephen's Hall"))
add("porch upper landing", {"type": "box", "width": 6.0, "length": 2.6, "height": PF, "walked": True, "at": [[r4(P_.cx), 0, -40.5, 0]]})
SH = Rect(-5.5, 8.5, -40.5, -12.0); SHT = 1.2
add("st stephens hall walls", {"type": "enclosure", "plan": {"rect": [r4(SH.W), r4(SH.D)]}, "thickness": SHT, "height": 21.0, "courses": True,
    "faces": {"2": [{"h": PF, "openings": []}, {"openings": [pdoor(4.0, 6.5, r4(SH.cx - P_.cx))]}],
              "0": [{"h": PF, "openings": []}, {"openings": [pdoor(4.0, 6.5)]}],
              **{f: [{"h": 10.0, "openings": []}, {"openings": [{"at": r4(a), "width": 2.6, "sill": 0.8, "springing": 7.6, "head": PERP_HEAD, "tracery": perp(3)} for a in (-10.5, -3.5, 3.5, 10.5)]}]
                 for f in ("1", "3")}},
    "tiers": [{"openings": []}], "at": [[r4(SH.cx), 0, r4(SH.cz), 0]],
    "_about": "ST STEPHEN'S HALL, on the site of the Commons' old chapel: from the porch to the Central Lobby on the principal floor, its tall windows high over the courts"})
add("st stephens hall roof", {"type": "roof", "form": "gable", "width": r4(SH.W), "length": r4(SH.D), "pitch": 50, "overhang": 0.2, "at": [[r4(SH.cx), 21.0, r4(SH.cz), 0]]})
add("st stephens hall floor", {"type": "box", "width": r4(SH.W - 2 * SHT + 0.1), "length": r4(SH.D - 2 * SHT + 5.5), "height": 0.5, "walked": True,
                               "at": [[r4(SH.cx), r4(PF - 0.5), r4(SH.cz + 1.5), 0]]})
add("st stephens hall ceiling", {"type": "coffered-ceiling", "width": r4(SH.W - 2 * SHT), "length": r4(SH.D - 2 * SHT), "thickness": 0.6, "nx": 3, "nz": 10, "depth": 0.25,
                                 "at": [[r4(SH.cx), 19.0, r4(SH.cz), 0]]})
add("st stephens hall air", {"type": "interior", "plan": {"rect": [r4(SH.W - 2 * SHT), r4(SH.D - 2 * SHT)]}, "height": r4(19.0 - PF), "at": [[r4(SH.cx), PF, r4(SH.cz), 0]]})

# ---------------------------------------------------------------- THE PRINCIPAL FLOOR OF THE SPINE, THE CENTRAL LOBBY, THE CHAMBERS
add("spine floor south", {"type": "box", "width": 79.2, "length": 15.0, "height": 0.5, "flatRoof": True, "at": [[-82.4, r4(PF - 0.5), 2.0, 0]]})
add("spine floor north", {"type": "box", "width": 132.3, "length": 22.3, "height": 0.5, "flatRoof": True, "at": [[r4((-42.8 + 89.5) / 2), r4(PF - 0.5), 0.15, 0]],
                          "_about": "the principal floor's structure along the spine (the rooms on it have their own floors)"})
add("lower waiting hall floor", {"type": "box", "width": 19.3, "length": 14.0, "height": 0.5, "walked": True, "at": [[0.65, r4(PF - 0.5), 18.0, 0]]})
LX, LZ, LR, LT = 0.6, AX, 11.04, 1.2                          # the Central Lobby: 18 m across inside (apothem 9 + 1.2)
arch8 = lambda w, h: {"at": 0, "width": w, "sill": 0, "springing": r4(h - w / 2 * math.sqrt(1.7)), "head": PERP_HEAD, "glass": False}
LWIN = {"at": 0, "width": 3.6, "sill": 0.6, "springing": 2.2, "head": PERP_HEAD, "tracery": perp(3)}
add("central lobby walls", {"type": "enclosure", "plan": {"sides": 8, "radius": LR}, "thickness": LT, "height": 24.2,
    "faces": {**{str(k): [{"h": 9.0, "openings": [arch8(4.2, 7.6)]}, {"h": 4.6, "openings": [LWIN]}, {"openings": []}] for k in (1, 3, 5, 7)},
              **{str(k): [{"h": 9.0, "openings": []}, {"h": 4.6, "openings": [LWIN]}, {"openings": []}] for k in (0, 2, 4, 6)}},
    "tiers": [{"openings": []}], "at": [[LX, PF, LZ, 0]],
    "_about": "THE CENTRAL LOBBY, octagonal, 18 m across: an arch on each of its four axes -- St Stephen's Hall (west), the Lords (south), the Commons (north), the Lower Waiting Hall (east) -- the windows over them; its walls carry the Central Tower"})
add("central lobby vault", {"type": "dome", "sides": 8, "radius": r4(LR - LT - 0.05), "thickness": 0.6, "head": {"profile": "pointed", "spread": 0.05},
                            "at": [[LX, r4(PF + 13.6), LZ, 0]], "standsOn": ["central lobby walls"], "_about": "its stone rib vault, the boss 23.9 m over the floor"})
# its RIBS on the inside (a dome's own `ribs` stand on its back): sixteen sweeps up the intrados, from every angle of the
# octagon and every face's middle (the tiercerons) to the boss -- the intrados measured off the dome: 9.19 m to its corners
LRI, LRK = 9.19, math.sqrt(1.1)
rib_paths = []
for k in range(16):
    phi = math.radians(22.5 * k + 22.5); sc = 1.0 if k % 2 == 0 else math.cos(math.pi / 8)
    rib_paths.append([[r4(LRI * sc * math.cos(t) * math.sin(phi)), r4(LRI * LRK * math.sin(t) * 0.97), r4(LRI * sc * math.cos(t) * math.cos(phi))]
                      for t in [math.radians(a) for a in (0, 12, 24, 36, 48, 60, 70, 80, 88)]])
add("central lobby ribs", {"type": "sweep", "paths": rib_paths, "profile": [[-0.17, -0.22], [0.17, -0.22], [0.17, 0.22], [-0.17, 0.22]], "pitch": True, "step": 1.6,
                           "cantilever": True, "at": [[LX, r4(PF + 13.6), LZ, 0]],
                           "_about": "its ribs: one from every angle of the octagon and one from every face's middle (the tiercerons), meeting at the boss"})
LVC = PF + 13.6 + (LR - LT - 0.05) * math.sqrt(1.1)                 # (the vault's crown)
add("central lobby boss", {"type": "prism", "plan": {"sides": 8, "radius": 1.1}, "height": 0.7, "cantilever": True, "at": [[LX, r4(LVC - 0.95), LZ, 0]],
                           "_about": "the carved boss where the ribs meet"})
add("central lobby chandelier chain", {"type": "column", "radius": 0.06, "height": r4(LVC - 0.9 - (PF + 10.6)), "sides": 6, "cantilever": True,
                                       "at": [[LX, r4(PF + 10.6), LZ, 0]]})
add("central lobby chandelier crown", {"type": "pinnacle", "w": 1.1, "h": 0.8, "s": 1.2, "sides": 8, "crockets": 1, "cantilever": True, "at": [[LX, r4(PF + 9.45), LZ, 0]]})
add("central lobby chandelier", {"type": "prism", "plan": {"sides": 8, "radius": 1.4}, "height": 0.45, "cantilever": True, "at": [[LX, r4(PF + 9.0), LZ, 0]],
                                 "_about": "the great brass chandelier (Pugin and Hardman) hanging from the boss"})
add("central lobby chandelier drop", {"type": "prism", "plan": {"sides": 8, "radius": 0.55}, "height": 0.5, "cantilever": True, "at": [[LX, r4(PF + 8.5), LZ, 0]],
                                      "_about": "its pendant below"})
add("central lobby floor", {"type": "prism", "plan": {"sides": 8, "radius": LR}, "height": 0.04, "walked": True, "at": [[LX, PF, LZ, 0]]})
add("central lobby air", {"type": "interior", "plan": {"sides": 8, "radius": r4(LR - LT)}, "height": 13.4, "at": [[LX, PF, LZ, 0]]})
# THE CENTRAL TOWER over it (91 m): a floor on the lobby's walls, the octagonal lantern, the crocketed spire with its lucarnes and pinnacles
CTY = PF + 24.2
add("central tower floor", {"type": "prism", "plan": {"sides": 8, "radius": LR}, "height": 0.5, "flatRoof": True, "at": [[LX, r4(CTY), LZ, 0]]})
CQ = 39.5                                                   # the lower stage: up through the roofs, on the octagon below
add("central tower base", {"type": "enclosure", "plan": {"sides": 8, "radius": LR}, "thickness": 1.0, "height": r4(CQ - CTY - 0.5), "courses": True, "interior": False,
                           "tiers": [{"openings": [{"at": r4(a), "width": 1.5, "sill": 3.4, "springing": 6.6, "head": PERP_HEAD} for a in (-2.5, 0.0, 2.5)]}],
                           "at": [[LX, r4(CTY + 0.5), LZ, 0]],
                           "_about": "the Central Tower's lower stage, the lobby's octagon carried up clear of the roofs round it"})
add("central tower base top", {"type": "prism", "plan": {"sides": 8, "radius": LR}, "height": 0.5, "flatRoof": True, "at": [[LX, r4(CQ - 0.5), LZ, 0]]})
add("central tower base pinnacles", {"type": "pinnacle", "w": 1.5, "h": 1.4, "s": 4.6, "crockets": 2,
                                     "at": [[r4(LX + (LR - 1.05) * math.sin((k + .5) * math.pi / 4)), CQ, r4(LZ + (LR - 1.05) * math.cos((k + .5) * math.pi / 4)), r4((k + .5) * math.pi / 4)] for k in range(8)]})
turret(add, "central tower", [[LX, CQ, LZ]], W=15.0, H=r4(64.0 - CQ), sides=8, t=0.8, win=1.6, every=8.8, blind=3.0,
       spire={"kind": "gothic", "w": 14.6, "rise": 24.0, "sides": 8, "build": ["spire", "ribs", "gables", "pinnacles", "finial"]}, comp=comp,
       about="the CENTRAL TOWER, octagonal, standing on the lobby's walls: its tall lantern windows, the crocketed spire with its lucarnes and pinnacles to 91 m")
# the rooms on the axis: the Lords' side (south) and the Commons' (north), from the lobby's faces
OUTER = LR * math.cos(math.pi / 8)
LCZ = AX + 0.5                       # (the Lords' chamber stands half a metre north of the axis, clear of the spine's west wall)
SIDE_WIN = lambda ats, w, sill, spr: [{"at": r4(a), "width": w, "sill": sill, "springing": spr, "head": PERP_HEAD, "glass": True} for a in ats]
rooms(add, "lords", [
    {"name": "chamber", "x0": -71.0, "x1": -41.4, "z0": r4(LCZ - 6.6), "z1": r4(LCZ + 6.6), "h": 13.7, "ceil": False, "door": (2.6, 4.4),
     "side_openings": SIDE_WIN([-12.5 + 5.0 * k for k in range(6)], 2.3, 6.8, 10.8),
     "about": "THE HOUSE OF LORDS' CHAMBER (Pugin), 13.7 m wide: oak panelling to the galleries, six tall windows of stained glass a side over it, the throne at its south end"},
    {"name": "peers lobby", "x0": -41.4, "x1": -28.8, "z0": r4(AX - 6.0), "z1": r4(AX + 6.0), "h": 10.0, "door": (2.6, 4.4)},
    {"name": "peers corridor", "x0": -28.8, "x1": r4(LX - OUTER), "z0": r4(AX - 2.4), "z1": r4(AX + 2.4), "h": 6.5, "door": (3.0, 5.0)}],
      y=PF, axis=AX, ends=(True, False), floor=0.05)
rooms(add, "commons", [
    {"name": "corridor", "x0": r4(LX + OUTER), "x1": 28.9, "z0": r4(AX - 2.4), "z1": r4(AX + 2.4), "h": 6.5, "door": (3.0, 5.0)},
    {"name": "members lobby", "x0": 28.9, "x1": 43.3, "z0": r4(AX - 6.85), "z1": r4(AX + 6.85), "h": 13.7, "door": (3.2, 5.4),
     "about": "the MEMBERS' LOBBY, a cube of 13.7 m, the Churchill Arch into the chamber"},
    {"name": "churchill arch", "x0": 43.3, "x1": 49.4, "z0": r4(AX - 2.2), "z1": r4(AX + 2.2), "h": 7.0, "door": (3.2, 5.4)},
    {"name": "chamber", "x0": 49.4, "x1": 71.2, "z0": r4(AX - 7.0), "z1": r4(AX + 7.0), "h": 14.0, "door": (2.4, 3.6),
     "side_openings": SIDE_WIN([-7.5, -3.5, 4.0, 8.0], 2.0, 6.6, 11.0) + [
         {"at": -9.4, "width": 1.1, "sill": 0, "springing": r4(2.4 - 0.55 * math.sqrt(1.7)), "head": PERP_HEAD, "glass": False},
         {"at": 0.8, "width": 1.1, "sill": 4.85, "springing": r4(7.05 - 0.55 * math.sqrt(1.7)), "head": PERP_HEAD, "glass": False}],
     "about": "THE HOUSE OF COMMONS' CHAMBER (rebuilt by Giles Gilbert Scott, 1950), 14 x 21 m and 14 m high: dark oak panelling to the galleries round all four sides, tall windows over them"}],
      y=PF, axis=AX, ends=(False, True), floor=0.05)
GY = PF + 4.5                                                       # the galleries' floors
def galleries(nm, boxes, rails, about=None, walked=False):
    """a chamber's GALLERIES: slabs [(x0, x1, z0, z1)] at GY (cantilevered from the walls; `walked` where stairs reach them,
    else a flat roof) and their oak fronts [(x0, x1, z0, z1)] a metre high"""
    for k, (a, b, c, d) in enumerate(boxes):
        add(f"{nm} galleries" + (f" {k + 1}" if k else ""), {"type": "box", "width": r4(b - a), "length": r4(d - c), "height": 0.35,
            **({"walked": True} if walked else {"flatRoof": True}),
            "cantilever": True, "at": [[r4((a + b) / 2), r4(GY), r4((c + d) / 2), 0]], **({"_about": about} if about and not k else {})})
    for k, (a, b, c, d) in enumerate(rails):
        add(f"{nm} gallery fronts" + (f" {k + 1}" if k else ""), {"type": "box", "width": r4(b - a), "length": r4(d - c), "height": 1.0, "flatRoof": True,
                                                                     "at": [[r4((a + b) / 2), r4(GY + 0.35), r4((c + d) / 2), 0]]})
# the Lords: the red benches either side, the Woolsack, the gallery over the bar, the throne at the south end
for s, z in ((1, LCZ + 2.7), (-1, LCZ - 2.7)):
    benches(add, f"lords benches {'east' if s > 0 else 'west'}", x0=-63.5, x1=-44.6, z=r4(z), side=s, y=PF, rows=4, depth=0.95,
            about="the RED BENCHES of the Lords, four rows a side" if s > 0 else None)
add("woolsack", {"type": "box", "width": 2.4, "length": 1.4, "height": 0.6, "at": [[-61.0, PF, LCZ, 0]], "_about": "the Woolsack"})
LZ0, LZ1 = r4(LCZ - 6.6), r4(LCZ + 6.6)
galleries("lords", [(-44.5, -41.7, LZ0, LZ1)], [(-44.65, -44.5, LZ0, LZ1)], about="the gallery over the bar at the chamber's north end")
add("throne dais", {"type": "box", "width": 3.2, "length": 6.0, "height": 0.45, "at": [[-68.6, PF, LCZ, 0]]})
add("throne", {"type": "box", "width": 1.0, "length": 1.0, "height": 2.3, "at": [[-69.4, r4(PF + 0.45), r4(LCZ + s * 0.8), 0] for s in (-1, 1)],
               "_about": "the Sovereign's throne and the consort's chair beside it"})
add("throne panel", {"type": "screen", "outline": [[-2.4, 0], [2.4, 0], [2.4, 7.2], [-2.4, 7.2]], "t": 0.1, "at": [[-70.6, PF, LCZ, Q]],
                     "_about": "the panel recessed behind the throne"})
for nm, ol in (("l", [[2.4, 0], [6.8, 0], [6.8, 6.0], [5.9, 6.0], [5.9, 6.8], [4.6, 6.8], [4.6, 7.4], [2.4, 8.0]]),
               ("r", [[-6.8, 0], [-2.4, 0], [-2.4, 8.0], [-4.6, 7.4], [-4.6, 6.8], [-5.9, 6.8], [-5.9, 6.0], [-6.8, 6.0]]),
               ("top", [[-2.4, 7.2], [2.4, 7.2], [2.4, 8.0], [0, 9.4], [-2.4, 8.0]])):
    add(f"throne screen {nm}", {"type": "screen", "outline": ol, "t": 0.4, "at": [[-70.2, PF, LCZ, Q]],
                                **({"_about": "the GILDED SCREEN across the chamber's south end, its niches and cresting stepping up to the middle"} if nm == "l" else {})})
TD = PF + 0.45
add("throne cloth border", {"type": "screen", "outline": [[-1.7, 0], [1.7, 0], [1.7, 3.6], [-1.7, 3.6]], "t": 0.05, "at": [[-70.55, r4(PF + 0.45), LCZ, Q]],
                            "_about": "the CLOTH OF ESTATE behind the two chairs: red in a gold border"})
add("throne cloth", {"type": "screen", "outline": [[-1.45, 0.2], [1.45, 0.2], [1.45, 3.35], [-1.45, 3.35]], "t": 0.05, "at": [[-70.5, r4(PF + 0.45), LCZ, Q]]})
add("throne canopy posts", {"type": "column", "radius": 0.13, "height": 3.6, "sides": 8, "at": [[-67.5, r4(TD), r4(LCZ + s * 1.75), 0] for s in (-1, 1)]})
add("throne canopy", {"type": "box", "width": 3.0, "length": 3.8, "height": 0.5, "flatRoof": True, "at": [[-68.7, r4(TD + 3.6), LCZ, 0]],
                      "_about": "the CANOPY OF ESTATE over the two chairs, on its posts, gilded"})
add("throne canopy gable", {"type": "screen", "outline": [[-1.9, 0], [1.9, 0], [1.9, 0.4], [0, 2.8], [-1.9, 0.4]], "t": 0.3, "at": [[-67.2, r4(TD + 4.1), LCZ, Q]],
                            "_about": "its pointed crocketed front"})
add("throne canopy pinnacles", {"type": "pinnacle", "w": 0.5, "h": 0.6, "s": 1.7, "crockets": 1,
                                "at": [[-67.35, r4(TD + 4.1), r4(LCZ + s * 1.85), 0] for s in (-1, 1)] + [[-70.0, r4(TD + 4.1), r4(LCZ + s * 1.85), 0] for s in (-1, 1)]})
add("throne canopy finial", {"type": "pinnacle", "w": 0.55, "h": 0.3, "s": 1.6, "crockets": 1, "at": [[-67.35, r4(TD + 6.6), LCZ, 0]]})
add("lords ceiling", {"type": "coffered-ceiling", "width": 29.0, "length": 13.2, "thickness": 0.6, "nx": 12, "nz": 5, "depth": 0.25,
                      "at": [[-56.2, r4(PF + 13.3), LCZ, 0]], "_about": "its gilded coffered ceiling"})
# the Commons: the green benches, the Table with its two dispatch boxes, the Speaker's chair at the north end, the galleries all round
for s, z in ((1, AX + 1.98), (-1, AX - 1.98)):
    benches(add, f"commons benches {'east' if s > 0 else 'west'}", x0=52.6, x1=67.4, z=r4(z), side=s, y=PF, rows=5, depth=0.95,
            about="the GREEN BENCHES of the Commons, five rows a side, two swords' lengths apart" if s > 0 else None)
add("sword lines", {"type": "box", "width": 14.8, "length": 0.08, "height": 0.01, "at": [[60.0, r4(PF + 0.05), r4(AX + s * 1.75), 0] for s in (-1, 1)],
                    "_about": "the red lines in the carpet before each front bench"})
CZ0, CZ1 = r4(AX - 7.0), r4(AX + 7.0)
galleries("commons", [(49.7, 52.5, CZ0, CZ1), (52.5, 68.7, CZ0, r4(CZ0 + 2.4)), (52.5, 68.7, r4(CZ1 - 2.4), CZ1),
                      (68.7, 70.9, CZ0, r4(AX - 1.4)), (68.7, 70.9, r4(AX + 1.4), CZ1)],
          [(52.5, 52.65, r4(CZ0 + 2.4), r4(CZ1 - 2.4)), (52.5, 68.7, r4(CZ0 + 2.4), r4(CZ0 + 2.55)), (52.5, 68.7, r4(CZ1 - 2.55), r4(CZ1 - 2.4)),
           (68.55, 68.7, r4(CZ0 + 2.4), r4(AX - 1.4)), (68.55, 68.7, r4(AX + 1.4), r4(CZ1 - 2.4))],
          about="THE GALLERIES on all four sides at 4.5 m: the Strangers' over the bar, the members' along the sides, the Press Gallery over the Speaker", walked=True)
# THE GALLERY STAIRS, one a side, in the division lobbies beside the chamber: a door at the bar end of each side wall, a
# flight up along the wall, a door back in at the gallery's level (the side walls' two instances mirror each other: the
# west side's stair runs the other way)
for nm, z, fx, d, door_x, top_x in (("east", 9.45, 51.8, "+x", 50.9, 61.1), ("west", -7.05, 68.8, "-x", 69.7, 59.5)):
    zw = r4(AX + 7.3) if z > 0 else r4(AX - 7.3)          # (the side wall's middle)
    add(f"commons gallery stair {nm} foot", {"type": "box", "width": 2.0, "length": 1.9, "height": 0.05, "walked": True,
                                             "at": [[r4(door_x), PF, r4((zw + z + 0.65 * (1 if z > 0 else -1)) / 2), 0]]})
    add(f"commons gallery stair {nm}", flight_to(fx, z, d, 1.2, PF, r4(GY + 0.35), landing=1.4,
                                                 **({"_about": "the stairs up to the galleries, one each side, in the division lobbies"} if nm == "east" else {})))
    add(f"commons gallery stair {nm} sill", {"type": "box", "width": 1.2, "length": 0.8, "height": 0.35, "walked": True, "at": [[r4(top_x), r4(GY), zw, 0]]})
add("table of the house", {"type": "box", "width": 4.2, "length": 1.8, "height": 0.95, "at": [[59.0, PF, AX, 0]], "_about": "the Table of the House"})
add("dispatch boxes", {"type": "box", "width": 0.5, "length": 0.32, "height": 0.28, "at": [[57.6, r4(PF + 0.95), r4(AX + s * 0.62), 0] for s in (-1, 1)],
                       "_about": "the two DISPATCH BOXES on the Table, the government's and the opposition's"})
SD = PF + 0.4
add("speakers dais", {"type": "box", "width": 2.2, "length": 3.6, "height": 0.4, "at": [[69.7, PF, AX, 0]]})
add("speakers chair", {"type": "box", "width": 1.1, "length": 1.1, "height": 1.9, "at": [[70.0, r4(SD), AX, 0]], "_about": "the Speaker's chair"})
add("speakers canopy", {"type": "screen", "outline": [[-1.3, 0], [1.3, 0], [1.3, 4.8], [0, 6.0], [-1.3, 4.8]], "t": 0.4,
                        "at": [[r4(71.2 - 0.3 - 0.4), r4(SD), AX, -Q]], "_about": "the chair's tall carved back, rising to the Press Gallery"})
add("speakers canopy posts", {"type": "column", "radius": 0.1, "height": 2.7, "sides": 6, "at": [[69.0, r4(SD), r4(AX + s * 1.05), 0] for s in (-1, 1)]})
add("speakers canopy hood", {"type": "box", "width": 1.6, "length": 2.4, "height": 0.45, "flatRoof": True, "at": [[69.7, r4(SD + 2.7), AX, 0]],
                             "_about": "the CANOPY over the chair on its posts"})
add("speakers canopy gable", {"type": "screen", "outline": [[-1.2, 0], [1.2, 0], [1.2, 0.3], [0, 1.9], [-1.2, 0.3]], "t": 0.25,
                              "at": [[r4(68.9 + 0.25), r4(SD + 3.15), AX, -Q]]})
add("speakers canopy pinnacles", {"type": "pinnacle", "w": 0.36, "h": 0.4, "s": 1.2, "crockets": 1,
                                  "at": [[69.05, r4(SD + 3.15), r4(AX + s * 1.1), 0] for s in (-1, 1)] + [[70.35, r4(SD + 6.0), AX, 0]]})

# ---------------------------------------------------------------- THE VICTORIA TOWER (98.5 m; OSM x -133..-109, z -40..-16)
VT = Rect(-132.6, -109.4, -39.6, -16.4)
VH = 86.0
VST = ({"kind": "blind", "h": 18.0},) + tuple({"kind": "pair", "h": 11.0, "w": 1.5, "gap": 0.7, "sill": 2.5, "clear": 1.4, "head": PERP_HEAD} for _ in range(5)) + \
      ({"kind": "window", "w": 2.0, "sill": 2.0, "clear": 1.6, "head": PERP_HEAD},)
facade_block(add, "victoria tower", VT, VH, fronts=("pz", "px", "nz", "nx"), plain=(), storeys=VST, bay=5.8, piers={"w": 0.7, "d": 0.5, "up": 2.6},
             skip=[("nz", VT.cx - 0.5, VT.cx + 0.5), ("pz", VT.cx - 0.5, VT.cx + 0.5), ("nx", VT.cz - 0.5, VT.cz + 0.5), ("px", VT.cz - 0.5, VT.cz + 0.5)],
             pinnacle={"w": 0.7, "h": 1.4, "s": 3.0, "crockets": 2}, cresting={"h": 1.4, "panel": 1.4}, corner_up=0.0,
             about="the VICTORIA TOWER, 98.5 m, 23 m square: the SOVEREIGN'S ENTRANCE, an arch 15 m high, through its foot, its faces panelled to the top in four wide bays")
D.parts["victoria tower walls"]["interior"] = False
# THE SOVEREIGN'S ENTRANCE (west face, on Old Palace Yard): the pointed arch in its moulded orders, the vaulted carriage way behind, the niches over it
SOV = {"profile": "pointed", "spread": 0.8, "seg": 14}
SK = math.sqrt(1 + 2 * SOV["spread"]); SPR = 7.9                       # (all the orders spring at 7.9 m; the inner one's crown at 15 m)
pierce("victoria tower", VT, "nz", VT.cx, 10.8, r4(SPR + 5.4 * SK), y=0.0, head=SOV)
pierce("victoria tower", VT, "nx", VT.cz, 8.8, 15.0, y=0.0, head=SOV)
for f in ("0", "2", "1", "3"):                                     # (over the arches the middle bays are niches, not windows)
    tl = D.parts["victoria tower walls"]["faces"][f]
    if f in ("2", "3"): tl[1]["openings"] = [o for o in tl[1]["openings"] if abs(o["at"]) > 5.8]
VF = VT.z0                                                          # the west face
for k, (span, d0, t) in enumerate(((9.8, 0.3, 0.35), (8.8, 0.65, 0.35))):
    add(f"sovereigns entrance order {k + 1}", {"type": "arch", "width": span, "depth": 0.5, "thickness": t, "head": SOV,
                                               "at": [[r4(VT.cx), SPR, r4(VF + d0 + t / 2), 0]],
                                               **({"_about": "THE SOVEREIGN'S ENTRANCE, 15 m high and 9 wide: the arch in two moulded orders stepping in from the face"} if not k else {})})
    add(f"sovereigns entrance jambs {k + 1}", {"type": "box", "width": 0.5, "length": t, "height": SPR,
                                               "at": [[r4(VT.cx + s * (span / 2 + 0.25)), 0, r4(VF + d0 + t / 2), 0] for s in (-1, 1)]})
add("sovereigns entrance shafts", {"type": "column", "radius": 0.17, "height": SPR, "sides": 8,
                                   "at": [[r4(VT.cx + s * w), 0, r4(VF + d), 0] for s in (-1, 1) for w, d in ((5.3, 0.3), (4.8, 0.65))]})
PL = 12.0
add("sovereigns entrance vault", {"type": "arch", "width": 8.8, "depth": 0.8, "thickness": PL, "head": SOV, "at": [[r4(VT.cx), SPR, r4(VF + 1.0 + PL / 2), 0]],
                                  "_about": "the vaulted carriage way through the tower's foot"})
add("sovereigns entrance passage walls", {"type": "box", "width": 0.8, "length": PL, "height": SPR,
                                          "at": [[r4(VT.cx + s * 4.8), 0, r4(VF + 1.0 + PL / 2), 0] for s in (-1, 1)]})
NY = 17.0
add("sovereigns entrance niches", {"type": "screen", "outline": [[-0.6, 0], [0.6, 0], [0.6, 3.2], [0, 4.1], [-0.6, 3.2]], "t": 0.15,
                                   "at": [[r4(VT.cx + 1.5 * k), NY, r4(VF - 0.08), 0] for k in range(-3, 4)],
                                   "_about": "the band of niches over the arch, a statue in each"})
add("sovereigns entrance statues", {"type": "box", "width": 0.5, "length": 0.35, "height": 1.8, "at": [[r4(VT.cx + 1.5 * k), r4(NY + 0.3), r4(VF - 0.45), 0] for k in range(-3, 4)]})
add("sovereigns entrance canopies", {"type": "pinnacle", "w": 0.6, "h": 0.4, "s": 1.3, "crockets": 1, "cantilever": True,
                                     "at": [[r4(VT.cx + 1.5 * k), r4(NY + 3.5), r4(VF - 0.4), 0] for k in range(-3, 4)]})
# its CORNER TURRETS: octagons 3.5 m across clasping each corner, 1.5 m proud of both faces, full height and on over the parapet
VTR = 3.5 / 2 * math.cos(math.pi / 8) - 1.5                             # (how far in from each face their middles stand)
vtc = [[r4(x), 0, r4(z)] for x in (VT.x0 + VTR, VT.x1 - VTR) for z in (VT.z0 + VTR, VT.z1 - VTR)]
turret(add, "victoria tower turrets", vtc, W=3.5, H=91.0, sides=8, t=0.45, win=0.8, every=5.0, blind=86.0,
       about="its four OCTAGONAL CORNER TURRETS, 3.5 m across, clasping the corners full height and rising over the parapet into open stages under great pinnacles")
add("victoria tower turret bands", {"type": "prism", "plan": {"sides": 8, "radius": 1.95}, "height": 0.45, "at": [[x, y, z, 0] for x, _, z in vtc for y in (18.0, 40.0, 62.0, 85.6)]})
add("victoria tower turret pinnacles", {"type": "pinnacle", "w": 3.6, "h": 0.4, "s": 6.6, "sides": 8, "crockets": 3, "gablets": 1.2, "attendants": 0.45,
                                        "at": [[x, 91.0, z, 0] for x, _, z in vtc], "_about": "the great pinnacles crowning them, to 98.5 m"})
add("victoria tower mid pinnacles", {"type": "pinnacle", "w": 1.3, "h": 1.6, "s": 5.0, "crockets": 2,
                                     "at": [VT.place(f, 0, -0.65, VH) for f in ("pz", "px", "nz", "nx")], "_about": "the smaller pinnacles in the middle of each face"})
add("victoria tower floor", {"type": "box", "width": 21.3, "length": 21.3, "height": 0.12, "walked": True, "at": [[r4(VT.cx), 0, r4(VT.cz), 0]],
                             "_about": "the paving under the tower, where the Sovereign's carriage draws up"})
add("victoria tower vault", {"type": "box", "width": 21.3, "length": 21.3, "height": 1.0, "flatRoof": True, "at": [[r4(VT.cx), 16.0, r4(VT.cz), 0]],
                             "_about": "the vault over the Sovereign's Entrance"})
add("victoria tower roof", {"type": "roof", "form": "hip", "width": 21.0, "length": 21.0, "pitch": 22, "overhang": 0.0, "at": [[r4(VT.cx), VH, r4(VT.cz), 0]],
                            "_about": "the low pyramidal roof of cast iron behind the parapet"})
add("victoria tower flagstaff", {"type": "column", "radius": 0.3, "height": 22.0, "taper": 0.5, "sides": 10, "at": [[r4(VT.cx), r4(VH + 4.0), r4(VT.cz), 0]],
                                 "_about": "the iron flagstaff, 22 m, on its roof"})

# ---------------------------------------------------------------- THE ELIZABETH TOWER, "Big Ben" (96 m; OSM x 139.3..153.3, z -13.5..0.5)
EX, EZ = 146.3, -6.5
ER = Rect(EX - 6.0, EX + 6.0, EZ - 6.0, EZ + 6.0)
SH_ = 50.0
EST = tuple({"kind": "window", "h": 10.0, "w": 0.8, "sill": 2.0, "clear": 1.2, "head": POINTED} for _ in range(4)) + \
      ({"kind": "window", "w": 0.8, "sill": 2.0, "clear": 1.2, "head": POINTED},)
facade_block(add, "elizabeth tower", ER, SH_, fronts=("pz", "px", "nz", "nx"), plain=(), storeys=EST, bay=2.4, piers={"w": 0.4, "d": 0.3, "up": 0.0},
             pinnacle=None, cresting=None, roof=None, corner_up=0.0,
             about="the ELIZABETH TOWER (\"Big Ben\"), 96 m, 12 m square: its shaft panelled in narrow bays of slender lancets")
D.parts["elizabeth tower walls"]["interior"] = False
CS0, CS1 = SH_, 61.0
add("clock stage", {"type": "box", "width": 13.0, "length": 13.0, "height": r4(CS1 - CS0), "flatRoof": True, "at": [[EX, CS0, EZ, 0]],
                    "_about": "the CLOCK STAGE, standing out over the shaft"})
CY = 54.9
FACES = [[EX, CY, r4(EZ + 6.5), 0.0], [r4(EX + 6.5), CY, EZ, Q], [EX, CY, r4(EZ - 6.5), math.pi], [r4(EX - 6.5), CY, EZ, -Q]]
clock_face(add, comp, "clock", FACES, R=3.5, side=9.2, t=0.3, bezel=0.35, n=32, dial={"hour": 10, "minute": 9},
           about="THE FOUR DIALS, 7 m across, centred 54.9 m up, each in its square gilded surround -- the spandrels' tracery -- and a moulded ring")
add("clock inscription", {"type": "box", "width": 13.3, "length": 13.3, "height": 1.0, "at": [[EX, r4(CS1 - 2.0), EZ, 0]],
                          "_about": "the band over the dials with its gilded inscription (DOMINE SALVAM FAC REGINAM NOSTRAM VICTORIAM PRIMAM)"})
add("clock stage pinnacles", {"type": "pinnacle", "w": 1.3, "h": 1.6, "s": 4.8, "crockets": 2,
                              "at": [[r4(EX + i * 5.9), CS1, r4(EZ + j * 5.9), 0] for i in (-1, 1) for j in (-1, 1)]})
BY = CS1
add("belfry", {"type": "enclosure", "plan": {"rect": [10.6, 10.6]}, "thickness": 0.9, "height": 9.0, "interior": False, "glass": False,
               "tiers": [{"openings": [{"at": 0, "width": 6.6, "sill": 0.9, "springing": 3.9, "head": {"profile": "pointed", "spread": 0.6}, "glass": False, "tracery": perp(3)}]}],
               "at": [[EX, BY, EZ, 0]], "_about": "the BELFRY: one tall pointed opening a face, open to the bells (Big Ben and the quarters), its tracery of three lights"})
add("belfry gallery", {"type": "box", "width": 11.6, "length": 11.6, "height": 0.6, "flatRoof": True, "at": [[EX, r4(BY + 9.0), EZ, 0]], "_about": "the gallery round the spire's foot"})
SY = BY + 9.6
add("spire", {"type": "roof", "form": "hip", "width": 10.8, "length": 10.8, "pitch": 72, "overhang": 0.0, "at": [[EX, r4(SY), EZ, 0]],
              "_about": "the SPIRE, steep, in cast-iron plates"})
lucarne = lambda w, h: [[-w / 2, 0], [w / 2, 0], [w / 2, h * 0.55], [0, h], [-w / 2, h * 0.55]]
add("spire lucarnes", {"type": "screen", "outline": lucarne(3.2, 6.0), "t": 0.3, "kind": "roof",
                       "at": [[r4(EX + 5.0 * math.sin(yw)), r4(SY), r4(EZ + 5.0 * math.cos(yw)), r4(yw)] for *_, yw in FACES],
                       "_about": "the tall gabled lucarnes on the spire's faces"})
add("spire upper lucarnes", {"type": "screen", "outline": lucarne(1.8, 3.6), "t": 0.25, "kind": "roof",
                             "at": [[r4(EX + 3.2 * math.sin(yw)), r4(SY + 7.2), r4(EZ + 3.2 * math.cos(yw)), r4(yw)] for *_, yw in FACES],
                             "_about": "the second tier of lucarnes"})
add("spire corner pinnacles", {"type": "pinnacle", "w": 1.0, "h": 1.2, "s": 4.5, "crockets": 2,
                               "at": [[r4(EX + i * 5.1), r4(SY), r4(EZ + j * 5.1), 0] for i in (-1, 1) for j in (-1, 1)]})
TOPY = SY + 5.4 * math.tan(math.radians(72))
add("lantern", {"type": "prism", "plan": {"sides": 8, "radius": 1.3}, "height": 3.4, "at": [[EX, r4(TOPY - 1.6), EZ, 0]], "_about": "the Ayrton Light's lantern"})
add("spirelet", {"type": "pinnacle", "w": 2.6, "h": 0.4, "s": r4(96.0 - (TOPY + 1.8) - 0.4), "sides": 8, "at": [[EX, r4(TOPY + 1.8), EZ, 0]],
                 "_about": "the spirelet and the cross-finial, to 96 m"})

# ---------------------------------------------------------------- THE YARDS AND THE TERRACE
add("new palace yard", {"type": "box", "width": 58.0, "length": 84.0, "height": 0.12, "walked": True, "at": [[121.0, 0, -62.0, 0]],
                        "_about": "NEW PALACE YARD before the Hall's north front (OSM)"})
add("old palace yard", {"type": "box", "width": 126.0, "length": 33.5, "height": 0.12, "walked": True, "at": [[-69.0, 0, -59.0, 0]],
                        "_about": "OLD PALACE YARD before the land front and St Stephen's Porch (OSM)"})
add("terrace", {"type": "box", "width": 208.0, "length": 10.7, "height": 0.3, "walked": True, "at": [[1.0, 0, 54.35, 0]],
                "_about": "THE TERRACE along the river (OSM), between the pavilions"})
add("terrace parapet", {"type": "wall", "width": 208.0, "height": 1.4, "thickness": 0.6, "courses": True,
                        "tiers": [{"openings": [{"at": 0.0, "width": 3.2, "sill": 0, "springing": 1.4, "head": {"profile": "flat"}, "glass": False}]}],
                        "at": [[1.0, 0, 59.7, 0]], "_about": "its parapet on the river wall, the gate to the Members' landing in the middle"})

ABOUT = ("THE PALACE OF WESTMINSTER, London (Charles Barry and A. W. N. Pugin, 1840-70, Perpendicular Gothic Revival; x north along the Thames, "
         "z east to it), on its OpenStreetMap plan ((c) OpenStreetMap contributors, ODbL 1.0): the RIVER FRONT, 265 m, panelled in narrow bays "
         "between buttress shafts, a pinnacle on each over the openwork parapet, its two breaks and the END PAVILIONS standing forward to the river "
         "with their octagonal turrets; the TERRACE along the river; the ranges round the courts; the land front on Old Palace Yard; WESTMINSTER HALL "
         "(1097) with its hammerbeam roof of thirteen trusses, the great north window between the twin towers on New Palace Yard, the steps at its "
         "south end up to ST STEPHEN'S PORCH and on into ST STEPHEN'S HALL; the octagonal CENTRAL LOBBY and over it the CENTRAL TOWER (91 m); on the "
         "axis the Lords' side (the Peers' Lobby, the red chamber with the throne) and the Commons' (the Members' Lobby, the Churchill Arch, the "
         "green chamber, the Speaker's chair), walkable on the principal floor; the VICTORIA TOWER (98.5 m) with its corner turrets over the "
         "Sovereign's Entrance and its flagstaff; and at the north end the ELIZABETH TOWER, 96 m -- the panelled shaft, the clock stage with its "
         "four dials (7 m, centred 54.9 m up) in gilded surrounds, the belfry of Big Ben, the cast-iron spire with its lucarnes and the lantern. "
         "Anston limestone, the roofs in dark cast-iron plates. (code/tools/archgen/westminster.py)")
D.first(["new palace yard", "old palace yard", "terrace", "victoria tower floor"])
D.write("assets/architecture/westminster.json", name="Palace of Westminster", about=ABOUT, params={"detail": 4}, era="1870-today", region="England")

GILT = ["clock spandrels", "clock spandrels 2", "clock spandrels 3", "clock spandrels 4", "clock bezels", "clock bezels 2", "clock inscription",
        "clock stage pinnacles", "lantern", "spirelet", "spire corner pinnacles", "victoria tower flagstaff", "throne", "throne cloth border", "throne screen l", "throne screen r", "throne screen top", "throne canopy", "throne canopy posts",
        "throne canopy gable", "throne canopy pinnacles", "throne canopy finial", "lords ceiling", "central lobby boss", "central lobby chandelier",
        "central lobby chandelier crown", "central lobby chandelier drop", "central lobby chandelier chain"]
TIMBER = [n for n in D.parts if n.startswith("hammerbeam")] + ["table of the house", "dispatch boxes", "speakers chair", "speakers dais", "throne dais"] + \
         [n for n in D.parts if n.startswith(("speakers canopy", "commons galleries", "commons gallery fronts", "lords galleries", "lords gallery fronts"))]
rules = [
    {"parts": "kind:glass", "within": [-71.5, -7.0, -41.0, 9.4], "pattern": "glass/panel any", "palette": "stained", "_about": "the Lords' stained glass"},
    {"parts": "kind:glass", "pattern": "glass/quarries"},
    {"parts": ["clock dials/dial", "clock dials/ring"], "color": "#efe9d6", "_about": "the opal glass of the dials"},
    {"parts": ["clock dials/marks", "clock dials/hands", "clock dials/hub"], "pattern": "materials/paint", "palette": "prussian-blue",
     "_about": "the chapter rings, numerals and hands Prussian blue (as restored 2017-22)"},
    {"parts": GILT, "pattern": "roofs/gold leaf", "palette": "gold", "_about": "the gilding: the clock faces' surrounds, the throne and its canopy, the Lords' ceiling"},
    {"parts": ["central tower spires"], "pattern": "stone/ashlar fine", "palette": "anston", "_about": "the Central Tower's spire in stone"},
    {"parts": ["westminster hall floor", "hall south steps", "hall south landing", "porch floor", "porch west steps", "porch east steps", "porch upper landing"],
     "pattern": "floors/flagstones", "palette": "granite", "_about": "the Hall's stone floor and steps"},
    {"parts": ["spire", "spire lucarnes", "spire upper lucarnes"], "pattern": "roofs/diamond slate", "palette": "iron", "_about": "the spire's cast-iron plates"},
    {"parts": ["throne panel"], "color": "#7a1e24", "_about": "the red panel recessed behind the throne"},
    {"parts": ["sovereigns entrance vault", "sovereigns entrance passage walls", "sovereigns entrance niches"], "color": "#7d6d50", "_about": "the carriage way's vault and the niches' backs in shadow"},
    {"parts": ["lords chamber floor"], "color": "#7c2026", "_about": "the Lords' red carpet"},
    {"parts": ["commons chamber floor"], "color": "#355c44", "_about": "the Commons' green carpet"},
    {"parts": ["sword lines"], "color": "#b02a2a"},
    {"parts": ["speakers chair", "speakers dais"] + [n for n in D.parts if n.startswith("speakers canopy")], "pattern": "timber/wood", "palette": "cherry",
     "_about": "the Speaker's chair and canopy in a warmer, darker wood than the panelling"},
    {"parts": ["throne cloth"], "color": "#9a1f24", "_about": "the cloth of estate behind the chairs"},
    {"parts": TIMBER, "pattern": "timber/wood", "palette": "oak", "_about": "the oak of the hammerbeam roof, the Table and the Speaker's chair"},
    {"parts": [f"{c} {r} {w}" for c, r in (("lords", "chamber"), ("commons", "chamber"), ("commons", "members lobby"), ("lords", "peers lobby"))
               for w in ("side walls", "cross wall", "end wall") if f"{c} {r} {w}" in D.parts], "side": "in", "below": r4(GY + 1.4), "pattern": "timber/panelling", "palette": "oak",
     "_about": "the chambers and lobbies panelled in oak up to the galleries"},
    {"parts": ["lords chamber side walls", "lords chamber end wall", "lords chamber cross wall"], "side": "in", "pattern": "stone/ashlar fine", "palette": "anston",
     "_about": "the Lords' walls over the panelling, between the windows (the frescoes not painted)"},
    {"parts": [f"{c} {r} {w}" for c, r in (("commons", "chamber"), ("commons", "members lobby"), ("lords", "peers lobby"))
               for w in ("side walls", "cross wall", "end wall") if f"{c} {r} {w}" in D.parts], "side": "in", "pattern": "timber/wood", "palette": "oak"},
    {"parts": ["lords benches east", "lords benches west", "woolsack"], "color": "#8e2228", "_about": "the Lords' red leather"},
    {"parts": ["commons benches east", "commons benches west"], "color": "#2f8050", "_about": "the Commons' green leather"},
    {"surface": "roof", "pattern": "roofs/diamond slate", "palette": "iron", "_about": "the roofs in cast-iron plates"},
    {"parts": ["new palace yard", "old palace yard", "terrace", "victoria tower floor"], "pattern": "floors/flagstones", "palette": "granite"},
    {"surface": "floor", "side": "in", "pattern": "floors/octagon and dot", "palette": "nasrid-tile", "_about": "Minton's encaustic tiles"},
    {"surface": "floor", "pattern": "floors/flagstones", "palette": "granite"},
    {"surface": "wall", "side": "out", "pattern": "stone/perpendicular panels", "palette": "anston",
     "_about": "the fronts' Perpendicular blind panelling in sand-coloured Anston limestone"},
    {"pattern": "stone/ashlar fine", "palette": "anston", "_about": "the sand-coloured Anston limestone"}]
write_json("assets/finishes/westminster.json", {"name": "Palace of Westminster", "building": "architecture/westminster",
           "_about": "The Palace of Westminster (written by code/tools/archgen/westminster.py): sand-coloured Anston limestone panelled in Perpendicular tracery, roofs and spire in dark cast-iron plates, the clock faces gilded, the dials opal with Prussian blue hands; inside oak, Minton tiles, the Lords' red and the Commons' green.",
           "stone": {"color": "#d2bd8e", "accent": "#c0a97a", "pat": "ashlar"}, "rules": rules})

p = os.path.join(ROOT, "assets", "index.json")
lock = open("/home/martin/store/apps/multiverse/temp/index.lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX)
try:
    idx = json.loads(open(p).read()); changed = False
    cats = {c["name"]: c for c in idx["categories"]}
    for cat, path in (("Architecture", "architecture/westminster"), ("Finishes", "finishes/westminster")):
        if path not in cats[cat]["paths"]: cats[cat]["paths"].append(path); changed = True
    if changed:
        with open(p, "w") as f: json.dump(idx, f, indent=2, ensure_ascii=False); f.write("\n")
finally:
    fcntl.flock(lock, fcntl.LOCK_UN)
print("westminster index", "added" if changed else "unchanged")
