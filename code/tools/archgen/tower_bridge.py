# TOWER BRIDGE, London -- Horace Jones and John Wolfe Barry, 1886-94: a bascule and suspension bridge over the Thames,
# its steel frame clad in Gothic stone towers.
# SOURCED (Wikipedia, Tower Bridge): 290 m long with its abutments; two towers 65 m high on piers (the Act: 185 ft by
# 70 ft, 56 x 21 m); the central opening 61 m between them, closed by two bascules; the high-level walkways 44 m over
# high water; two suspension side spans of 82 m; Cornish granite and Portland stone over the steel; painted blue and
# white (since 1977's red-white-and-blue jubilee scheme was undone).
# WELL KNOWN, NOT RE-CHECKED: the towers' four octagonal corner turrets and steep pavilion roofs; the side spans hung
# from stiffened chains that sweep down from the main towers to the deck and up to the shore towers; the road
# through each tower under its arch.
# ESTIMATED: the towers' plan (19 x 22 m), the storey heights, the deck at 10 m (the bascules' 29 ft clearance), the
# chains' curve and depth, the shore towers' size, the walkways' 3.4 m lattice girders.
# NOT BUILT: the bascules' counterweight chambers, the approach viaducts, the lamp standards, the walkways' glass
# roofs and floors, the chains' ties across the walkways, the river itself (the ground is the water).
# Frame: x along the bridge (+x north bank), z along the river (+z downstream, east), y up from high water.
#     python3 code/tools/archgen/tower_bridge.py
import os, sys, json, math, fcntl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, ROOT, write_json
from church import M
from stairs import switchback

D = Doc()
A = D.add
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}

PY = 9.5                                        # the piers' top
DY = 10.0                                       # the road
TX = 40.0                                       # the towers' middles (their inner faces at +-30.5)
TW, TD = 19.0, 22.0                             # a tower's plan
RW = 16.0                                       # the roadway between the parapets
WY = 44.0                                       # the walkways' floors
SHX = 130.5                                     # the shore towers' faces to the side spans
SIDES = ((1, "north"), (-1, "south"))

# ---------------------------------------------------------------- THE PIERS AND THE TOWERS
pier = [[-10.5, -23.0], [0.0, -28.0], [10.5, -23.0], [10.5, 23.0], [0.0, 28.0], [-10.5, 23.0]]
for s, nm in SIDES:
    A(f"{nm} pier", {"type": "prism", "plan": {"points": pier}, "height": PY, "walked": True, "batter": {"out": 0.6}, "at": [[r4(s * TX), 0, 0, 0]]},
      about="the PIERS in the river, 56 m long with cutwaters both ends, granite" if s > 0 else None)
WZ = 4.0                                        # the walkways' middles, clear of the corner turrets
WX = (2.63, 4.65, 7.6)                          # the stair's well in a tower: half its length, its two sides (z)


def slab(m, x0, x1, z0, z1, y0, y1, cx):
    """a floor with the stair's well left out"""
    for a, b, c, d in ((x0, x1, z0, WX[1]), (x0, x1, WX[2], z1), (x0, cx - WX[0], WX[1], WX[2]), (cx + WX[0], x1, WX[1], WX[2])):
        if d - c > .01: m.box(a, b, y0, y1, c, d)
    return m


holed = lambda x0, x1, z0, z1, y0, y1, cx: slab(M(), x0, x1, z0, z1, y0, y1, cx).part()


def ring(cx, y, w, l, h, t):
    m = M(); m.box(cx - w / 2, cx + w / 2, y, y + h, -l / 2, -l / 2 + t).box(cx - w / 2, cx + w / 2, y, y + h, l / 2 - t, l / 2)
    for q in (-1, 1): m.box(min(cx + q * w / 2, cx + q * (w / 2 - t)), max(cx + q * w / 2, cx + q * (w / 2 - t)), y, y + h, -l / 2 + t, l / 2 - t)
    return m.box(cx - w / 2 + t, cx + w / 2 - t, y + h - .3, y + h, -l / 2 + t, l / 2 - t).part()


def tower_inside(nm, x0):
    """a tower's inside: the stair from the road to the walkways, 34 m, the floors on their steel frame"""
    A(f"{nm} tower stair", switchback([10] * 19, .18, .27, 1.3, .2, 1.3, [r4(x0 - 1.35), DY, r4(WX[1] + .7), 0.0]), about="the stair from the road up to the high walkways" if x0 > 0 else None)
    w = M(); a, b = x0 - WX[0], x0 + WX[0]                      # its walls beside the road, the door at its foot
    w.box(a - .2, b + .2, DY, 17.8, WX[1] - .25, WX[1] - .02).box(b, b + .2, DY, 17.8, WX[1] - .02, WX[2]).box(a - .2, a, DY + 2.2, 17.8, WX[1] - .02, WX[2]).box(a - .2, a, DY, DY + 2.2, WX[1] + 1.5, WX[2])
    A(f"{nm} tower stair walls", w.part())
    f = M()
    for y in (28.0, 37.0, 44.2): slab(f, x0 - 6.8, x0 + 6.8, -8.3, 8.3, y - .3, y, x0)
    A(f"{nm} tower floors", f.part())
    k = M()
    for y0, y1 in ((19.0, 27.7), (28.0, 36.7), (37.0, 43.9)):
        for i in (-1, 1):
            for z in (-6.2, -1.4, 3.6): k.box(x0 + i * 5.0 - .22, x0 + i * 5.0 + .22, y0, y1, z - .22, z + .22).box(x0 + i * 5.0 - .4, x0 + i * 5.0 + .4, y1 - .5, y1, z - .4, z + .4)
            k.box(x0 + i * 5.0 - .15, x0 + i * 5.0 + .15, y1 - .4, y1, -8.3, 4.4)
        for z in (-6.2, -1.4, 3.6): k.box(x0 - 6.8, x0 + 6.8, y1 - .3, y1, z - .15, z + .15)
    for y in (28.0, 37.0, 44.2):                                # the rails round the well, open at the landings' ends
        k.box(a, b, y + .95, y + 1.02, WX[1] - .06, WX[1])
        for i in range(12): x = a + (b - a) * i / 11; k.box(x - .025, x + .025, y, y + .95, WX[1] - .06, WX[1])
    A(f"{nm} tower frame", k.part(), about="the steel frame the stone is hung on" if x0 > 0 else None)


TUR = [(i * 6.4, j * 8.9) for i in (-1, 1) for j in (-1, 1)]
TH = 50.0
for s, nm in SIDES:
    x0 = s * TX
    A(f"{nm} tower turrets", {"type": "prism", "plan": {"sides": 8, "radius": 3.1}, "height": r4(TH - PY), "at": [[r4(x0 + a), PY, r4(b), 0] for a, b in TUR]},
      about="each tower's four octagonal corner turrets" if s > 0 else None)
    A(f"{nm} tower road", box(16.3, 15.2, r4(DY - PY), [[r4(s * 39.85), PY, 0, 0]], walked=True), about="the road through the tower" if s > 0 else None)
    A(f"{nm} tower road walls", box(12.6, 2.6, r4(19.0 - PY), [[r4(x0), PY, r4(j * 8.9), 0] for j in (-1, 1)]),
      about="the walls either side of the road through the tower" if s > 0 else None)
    win = lambda n, w: [{"at": r4(a), "width": w, "sill": 1.8, "springing": 5.4, "head": {"profile": "pointed", "spread": 1.0}} for a in
                        [(-(n - 1) / 2 + i) * 4.2 for i in range(n)]]
    A(f"{nm} tower body", {"type": "enclosure", "plan": {"rect": [TW - 3.0, TD - 3.0]}, "thickness": 1.2, "height": r4(TH - 2.9 - 19.0), "interior": True,
                           "tiers": [{"openings": []}],
                           "faces": {f: [{"h": 9.0, "openings": win(3, 1.9)}, {"h": 9.0, "openings": win(3, 1.9)},
                                         {"openings": win(3, 1.7)}] for f in ("0", "1", "2", "3")} | {"3" if s > 0 else "1": [{"h": 9.0, "openings": win(3, 1.9)}, {"h": 9.0, "openings": win(3, 1.9)},
                                         {"openings": [win(3, 1.7)[1]] + [{"at": q * WZ, "width": 1.9, "sill": r4(WY + .15 - 37.0), "springing": r4(WY + 2.4 - 37.0), "head": {"profile": "flat"}, "glass": False} for q in (-1, 1)]}]},
                           "courses": True, "at": [[r4(x0), 19.0, 0, 0]]},
      about="the tower's body over the road arch: three storeys of pointed Gothic windows between the turrets" if s > 0 else None)
    A(f"{nm} tower arch", holed(x0 - 8.0, x0 + 8.0, -9.5, 9.5, 17.8, 19.0, x0), about="the vault over the road through the tower" if s > 0 else None)
    tower_inside(nm, x0)
    A(f"{nm} tower parapet", ring(x0, r4(TH - 4.0), TW - 2.0, TD - 2.0, 1.4, .5))
    A(f"{nm} tower roof", {"type": "roof", "form": "hip", "width": r4(TD - 3.0), "length": r4(TW - 3.0), "pitch": 64, "overhang": 0.2,
                           "at": [[r4(x0), r4(TH - 2.6), 0, Q]]}, about="the steep pavilion roof, slate" if s > 0 else None)
    A(f"{nm} tower spirelets", {"type": "pinnacle", "w": 6.2, "h": 0.8, "s": 7.5, "sides": 8, "at": [[r4(x0 + a), TH, r4(b), 0] for a, b in TUR]},
      about="the turrets' spirelets" if s > 0 else None)
    A(f"{nm} tower finial", {"type": "pinnacle", "w": 1.0, "h": 0.4, "s": 3.6, "sides": 8, "at": [[r4(x0), r4(TH - 2.6 + (TW - 3.0) / 2 * math.tan(math.radians(64)) - 0.6), 0, 0]]})
    A(f"{nm} turret finials", {"type": "pinnacle", "w": 0.5, "h": 0.2, "s": 2.4, "sides": 6, "at": [[r4(x0 + a), r4(TH + 8.1), r4(b), 0] for a, b in TUR]})
    A(f"{nm} dormers", {"type": "screen", "outline": [[-1.4, 0], [1.4, 0], [1.4, 2.6], [0, 4.4], [-1.4, 2.6]], "t": 1.4,
                        "at": [[r4(x0), r4(TH - 2.6), r4(j * ((TD - 3.0) / 2 - 1.0)), 0 if j > 0 else r4(math.pi)] for j in (-1, 1)]},
      about="the gabled dormers in the roof's long sides" if s > 0 else None)

# ---------------------------------------------------------------- THE BASCULES AND THE SIDE SPANS' DECKS
for s, nm in SIDES:
    x0, x1 = s * 0.12, s * (TX - TW / 2 + 1.2)
    A(f"{nm} bascule", box(abs(x1 - x0), RW + 2.0, 1.8, [[r4((x0 + x1) / 2), r4(DY - 1.8), 0, 0]], walked=True),
      about="the BASCULES: two leaves of 30 m, lowered (they rise to let ships through)" if s > 0 else None)
    a, b = s * (TX + TW / 2 - 1.5), s * (SHX + 1.5)
    A(f"{nm} side span", box(abs(b - a), RW + 2.0, 1.8, [[r4((a + b) / 2), r4(DY - 1.8), 0, 0]], walked=True),
      about="the side spans' decks, 82 m, hung from the chains" if s > 0 else None)
for s, nm in SIDES:
    for part, a, b in (("bascule", s * 0.12, s * (TX - TW / 2)), ("side span", s * (TX + TW / 2), s * SHX)):
        A(f"{nm} {part} parapets", box(abs(b - a), 0.35, 1.1, [[r4((a + b) / 2), DY, r4(j * (RW / 2 + 0.6)), 0] for j in (-1, 1)]),
          about="the lattice parapets along the road, painted" if (s > 0 and part == "bascule") else None)

# ---------------------------------------------------------------- THE HIGH-LEVEL WALKWAYS
WD, WH = 3.2, 3.4
xa, xb = TX - (TW - 3.0) / 2 + 0.9, -(TX - (TW - 3.0) / 2 + 0.9)   # (their ends in the towers' walls)
n = 20
for j, nm in ((1, "east"), (-1, "west")):
    z = j * WZ
    st = []
    for i in range(n + 1):
        x = xb + (xa - xb) * i / n
        st.append([[r4(x), WY, r4(z - WD / 2)], [r4(x), WY, r4(z + WD / 2)], [r4(x), r4(WY + WH), r4(z + WD / 2)], [r4(x), r4(WY + WH), r4(z - WD / 2)]])
    A(f"{nm} walkway", {"type": "truss", "bracing": "x", "chord": 0.45, "strut": 0.25, "brace": 0.18, "caps": False, "stations": st},
      about="the HIGH-LEVEL WALKWAYS, 44 m over the water: lattice girders spanning the 61 m between the towers, blue and white" if j > 0 else None)
    A(f"{nm} walkway floor", box(abs(xa - xb), WD, 0.35, [[0, r4(WY - 0.2), r4(z), 0]]))
    A(f"{nm} walkway roof", box(abs(xa - xb), WD + 0.4, 0.3, [[0, r4(WY + WH), r4(z), 0]]))
    # the curved brackets under the walkways' ends, from the towers
    for s in (1, -1):
        A(f"{nm} walkway bracket {'n' if s > 0 else 's'}", {"type": "loft", "axis": "x", "sides": 4, "at": [[0, 0, r4(z), 0]],
                                                              "sections": sorted([{"s": r4(s * (TX - (TW - 3.0) / 2 + 0.6)), "v": r4(WY - 3.2), "a": 0.4, "b": 3.0},
                                                                           {"s": r4(s * (TX - TW / 2 - 3.0)), "v": r4(WY - 1.2), "a": 0.4, "b": 1.0},
                                                                           {"s": r4(s * (TX - TW / 2 - 6.0)), "v": r4(WY - 0.4), "a": 0.4, "b": 0.25}], key=lambda q: q["s"])},
          about="the curved brackets carrying the walkways off the towers" if (j > 0 and s > 0) else None)

# ---------------------------------------------------------------- THE SUSPENSION CHAINS OF THE SIDE SPANS
CX0, CY0 = TX + TW / 2 - 1.0, 43.0             # from high on the main tower
CMIN_X, CMIN_Y = 97.0, 12.6                     # down to just over the deck
K = (CY0 - CMIN_Y) / (CMIN_X - CX0) ** 2
cy = lambda x: CMIN_Y + K * (x - CMIN_X) ** 2
CD = 2.6                                        # the chains' depth (stiffened girders)
for s, nm in SIDES:
    for j in (1, -1):
        z = j * (RW / 2 + 1.0)
        xs = [CX0 + (SHX + 1.0 - CX0) * i / 22 for i in range(23)]
        st = [[[r4(s * x), r4(cy(x) + CD / 2), r4(z - 0.35)], [r4(s * x), r4(cy(x) + CD / 2), r4(z + 0.35)],
               [r4(s * x), r4(cy(x) - CD / 2), r4(z + 0.35)], [r4(s * x), r4(cy(x) - CD / 2), r4(z - 0.35)]] for x in xs]
        A(f"{nm} chain {'e' if j > 0 else 'w'}", {"type": "truss", "bracing": "n", "chord": 0.5, "strut": 0.3, "brace": 0.22, "caps": False, "stations": st},
          about="the SUSPENSION CHAINS: stiffened lattice girders sweeping from high on the main tower down to the deck and up to the shore tower" if (s > 0 and j > 0) else None)
    hang = []
    for i in range(1, 15):
        x = CX0 + 3.0 + 5.4 * i
        if x > SHX - 2.0: break
        if cy(x) - CD / 2 - DY < 1.2: continue
        for j in (1, -1):
            z = j * (RW / 2 + 1.0)
            hang.append([r4(s * x), DY, r4(z), r4(s * x), r4(cy(x) - CD / 2 + 0.3), r4(z)])
    A(f"{nm} hangers", {"type": "bars", "w": 0.28, "h": 0.28, "lines": hang, "kind": "iron"}, about="the hangers from the chains to the deck" if s > 0 else None)

# ---------------------------------------------------------------- THE SHORE TOWERS AND THE ABUTMENTS
SW, SD = 8.0, 4.0
for s, nm in SIDES:
    xc = s * (SHX + SW / 2)
    A(f"{nm} abutment", box(30.0, RW + 8.0, DY, [[r4(s * (SHX + 15.0)), 0, 0, 0]], walked=True), about="the abutments on the banks" if s > 0 else None)
    A(f"{nm} shore tower legs", box(SW, SD, r4(27.0 - DY), [[r4(xc), DY, r4(j * (RW / 2 + SD / 2)), 0] for j in (-1, 1)]),
      about="the SHORE TOWERS at the abutments, where the chains come down: their two legs either side of the road" if s > 0 else None)
    A(f"{nm} shore tower arch", box(SW, RW + 2 * SD, 3.0, [[r4(xc), 24.0, 0, 0]]))
    A(f"{nm} shore tower turrets", {"type": "prism", "plan": {"sides": 8, "radius": 1.6}, "height": 4.0,
                                    "at": [[r4(xc + i * (SW / 2 - 1.4)), 27.0, r4(j * (RW / 2 + SD - 1.4)), 0] for i in (-1, 1) for j in (-1, 1)]})
    A(f"{nm} shore tower spirelets", {"type": "pinnacle", "w": 3.2, "h": 0.4, "s": 4.5, "sides": 8,
                                      "at": [[r4(xc + i * (SW / 2 - 1.4)), 31.0, r4(j * (RW / 2 + SD - 1.4)), 0] for i in (-1, 1) for j in (-1, 1)]})
    A(f"{nm} shore tower parapet", box(SW - 2.0, RW + 2 * SD - 3.0, 1.2, [[r4(xc), 27.0, 0, 0]]))

D.first(["north pier", "south pier", "north abutment", "south abutment"])
ABOUT = ("TOWER BRIDGE, London (Horace Jones and John Wolfe Barry, 1886-94; x along it, z down the Thames): the two Gothic TOWERS, 65 m, on their "
         "piers in the river -- four octagonal corner turrets with spirelets, three storeys of pointed windows over the road's arch, the steep slate "
         "pavilion roof; between them the two BASCULES (lowered) and, 44 m over high water, the two HIGH-LEVEL WALKWAYS on their lattice girders; "
         "the SIDE SPANS hung from stiffened lattice CHAINS sweeping down from the towers to the deck and up to the SHORE TOWERS on the abutments. "
         "Cornish granite and Portland stone over the steel; the steel blue and white. (code/tools/archgen/tower_bridge.py)")
D.write("assets/architecture/tower-bridge.json", name="Tower Bridge", about=ABOUT, params={"detail": 4}, era="1894-today", region="England")

IRON = [f"{nm} {w}" for _, nm in SIDES for w in ("chain e", "chain w", "hangers")] + ["east walkway", "west walkway"] + \
       [f"{a} walkway bracket {b}" for a in ("east", "west") for b in ("n", "s")]
WHITE = [f"{nm} {p} parapets" for _, nm in SIDES for p in ("bascule", "side span")] + ["east walkway roof", "west walkway roof", "east walkway floor", "west walkway floor"]
GRANITE = [f"{nm} {p}" for _, nm in SIDES for p in ("pier", "tower road walls", "tower stair walls", "tower stair", "abutment", "tower arch")]
rules = [
    {"parts": IRON, "pattern": "materials/paint", "palette": "tower-blue", "_about": "the steel: the chains, hangers and walkways painted pale blue"},
    {"parts": WHITE, "pattern": "materials/paint", "palette": "iron-white", "_about": "the white of the scheme: parapets, the walkways' decks"},
    {"parts": [f"{nm} {p}" for _, nm in SIDES for p in ("tower finial", "turret finials")], "pattern": "roofs/gold leaf", "palette": "gold", "_about": "the gilded finials"},
    {"surface": "roof", "pattern": "roofs/slate", "palette": "slate"},
    {"parts": [f"{nm} tower frame" for _, nm in SIDES], "pattern": "materials/paint", "palette": "tower-blue", "_about": "INSIDE: the steel frame, painted"},
    {"parts": [f"{nm} tower floors" for _, nm in SIDES], "pattern": "timber/planks", "palette": "oak"},
    {"parts": [f"{nm} tower body" for _, nm in SIDES], "surface": "wall", "side": "in", "pattern": "stone/brick", "palette": "brick", "_about": "the brick lining behind the stone"},
    {"parts": [f"{nm} {p}" for _, nm in SIDES for p in ("tower spirelets", "shore tower spirelets")], "pattern": "roofs/slate", "palette": "slate"},
    {"surface": "floor", "pattern": "floors/flagstones", "palette": "granite", "_about": "the roadway"},
    {"parts": GRANITE, "pattern": "stone/ashlar", "palette": "granite", "_about": "the Cornish granite of the piers and the towers' feet"},
    {"pattern": "stone/ashlar fine", "palette": "limestone", "_about": "the Portland stone cladding the towers"}]
write_json("assets/finishes/tower-bridge.json", {"name": "Tower Bridge", "building": "architecture/tower-bridge",
           "_about": "Tower Bridge (written by code/tools/archgen/tower_bridge.py): grey Cornish granite below, pale Portland stone above, slate roofs, gilded finials; the steel painted pale blue and white.",
           "stone": {"color": "#e2dccb", "accent": "#cfc7b2", "pat": "ashlar"}, "rules": rules})

p = os.path.join(ROOT, "assets", "index.json")
lock = open("/home/martin/store/apps/multiverse/temp/index.lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX)
try:
    idx = json.loads(open(p).read()); changed = False
    cats = {c["name"]: c for c in idx["categories"]}
    for cat, path in (("Architecture", "architecture/tower-bridge"), ("Finishes", "finishes/tower-bridge")):
        if path not in cats[cat]["paths"]: cats[cat]["paths"].append(path); changed = True
    if changed:
        with open(p, "w") as f: json.dump(idx, f, indent=2, ensure_ascii=False); f.write("\n")
finally:
    fcntl.flock(lock, fcntl.LOCK_UN)
print("tower-bridge index", "added" if changed else "unchanged")
