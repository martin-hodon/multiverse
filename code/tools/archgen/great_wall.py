# THE GREAT WALL AT BADALING (Yanqing, north of Beijing): the Ming wall as it was rebuilt in brick and granite from 1505
# (the pass fortress) and after 1569 (Qi Jiguang's watchtowers), on its SURVEYED line -- the stretch the visitors walk:
# from the south section's second tower down to the BADALING PASS FORTRESS (Badaling guancheng), whose west gate
# ("Beimen Suoyao", the North Gate's Lock) stands in the wall itself and whose east gate ("Juyong Waizhen", Juyongguan's
# Outer Garrison) faces Beijing; then the NORTH SECTION up the ridge, North Towers 1 to 8 to the summit (Haohanpo), and
# the north loop down again past North Towers 9 to 12.
#   THE LINE: OpenStreetMap's ways of the wall (barrier=city_wall) and the guancheng's (code/tools/archgen/osm/great-wall.json,
#   (c) OpenStreetMap contributors, ODbL 1.0) -- 2.6 km of it. North Towers 10, 11 and 12 stand where OSM has their
#   points; the others (OSM has no more) on the line's crests and corners, spaced as on the site (~120-250 m).
#   THE GROUND: the AWS/Mapzen Terrain Tiles (SRTM, 30 m; zoom 14) sampled every 10 m (code/tools/archgen/osm/great-wall-dem.json),
#   the crest under the wall graded to its line (the DEM's 30 m smooths the ridge's top: the summit here 864 m, 888 m on
#   site). The model's y 0 is the frame's lowest edge point, 580.0 m above the sea.
#   THE WALL: 7.8 m from its foot to the walk, 6.5 m wide at the foot and 5.8 m at the top (the usual Badaling figures);
#   the walk paved in square grey bricks, ramped where the ridge is gentle and in STEPS where it climbs steeper than
#   about 1:6 (up to 45 degrees below North Tower 8); on the outer side (north and west, and east on the loop) the
#   crenellated parapet (duokou): a breastwork 1.0 m with merlons to 1.75 m, the crenels between them half a metre, a
#   shot hole in each merlon; on the inner side the low parapet (yuqiang), 1.0 m; stone drainage spouts out of the inner
#   face every ~20 m.
#   THE WATCHTOWERS (dilou): hollow brick towers astride the wall, 11 m square: solid to the walk, the storey at the
#   walk's level vaulted within (here one barrel beside the stair's walled bay), arched windows three a side and arched doors where the walk passes
#   through; a straight stair up the inner wall to the roof platform behind its battlements; on two of them (North 4 and
#   North 8) a small guard house under a grey-tiled hip roof.
#   THE PASS FORTRESS: its walls on OSM's outline, the two gates as arched passages through them, the walk on over them;
#   stairs up from its court to the wall walks. A BEACON TOWER (fenghuotai) on the hill 300 m north-west.
# Writes assets/architecture/great-wall.json and assets/finishes/great-wall.json (both in assets/index.json).
#     python3 code/tools/archgen/great_wall.py
#     python3 code/tools/archgen/great_wall.py dem TILEDIR    # (re)make the DEM extract from terrarium z14 tiles t_X_Y.png
import os, json, math, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, ROOT, yaw_along
from osmplan import Site, ATTRIBUTION
from curtain import Works, Curtain, Line, opening, inside_poly, simplify, despike

NAME = "great-wall"
HERE = os.path.dirname(os.path.abspath(__file__))
ORIGIN = (40.35453, 116.01170)            # the frame's 0: the pass fortress's west gate, a little east of it
Y0 = 0.0                                  # (metres above the sea at the model's y 0: set below, the frame's lowest edge point)
DEMF = os.path.join(HERE, "osm", "great-wall-dem.json")
GX0, GX1, GZ0, GZ1 = -640.0, 688.0, -864.0, 448.0      # the site's frame (the line's box and ~150 m round it)


def make_dem(tiledir):
    """the DEM extract: terrarium tiles (z14) sampled bilinearly every 10 m over the frame"""
    from PIL import Image
    Z, T = 14, {}
    def px(gx, gy):
        x, y = int(gx // 256), int(gy // 256)
        if (x, y) not in T: T[(x, y)] = Image.open(os.path.join(tiledir, f"t_{x}_{y}.png")).convert("RGB").load()
        p = T[(x, y)][int(gx % 256), int(gy % 256)]
        return p[0] * 256 + p[1] + p[2] / 256 - 32768
    def elev(lat, lon):
        n = 2 ** Z * 256; gx = (lon + 180) / 360 * n - .5; gy = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n - .5
        i, j = math.floor(gx), math.floor(gy); u, v = gx - i, gy - j
        return px(i, j) * (1 - u) * (1 - v) + px(i + 1, j) * u * (1 - v) + px(i, j + 1) * (1 - u) * v + px(i + 1, j + 1) * u * v
    lat0, lon0 = ORIGIN; kx = 111320 * math.cos(math.radians(lat0)); kz = 110540
    C = 10.0; nx, nz = int((GX1 - GX0) / C) + 1, int((GZ1 - GZ0) / C) + 1
    rows = [" ".join(str(round(elev(lat0 - (GZ0 + j * C) / kz, lon0 + (GX0 + i * C) / kx) * 10)) for i in range(nx)) for j in range(nz)]
    json.dump({"_about": "Badaling's ground, metres above the sea x10, every 10 m from origin [x, z] in great_wall.py's frame (x east, z south); "
               "from the AWS Terrain Tiles (terrarium, zoom 14: SRTM and others, Mapzen)", "origin": [GX0, GZ0], "cell": C, "rows": rows},
              open(DEMF, "w"), separators=(",", ":"))
    print("wrote", DEMF, nx, "x", nz)


if len(sys.argv) > 2 and sys.argv[1] == "dem":
    make_dem(sys.argv[2]); sys.exit()

D = Doc(); add = D.add
rnd = random.Random(7)

# ---- the DEM ------------------------------------------------------------------------------------------------------------
_dem = json.load(open(DEMF)); DC = _dem["cell"]
DEM = [[int(v) / 10 for v in r.split()] for r in _dem["rows"]]
DX0, DZ0 = _dem["origin"]
def dem(x, z):
    fi, fj = (x - DX0) / DC, (z - DZ0) / DC
    i, j = max(0, min(len(DEM[0]) - 2, int(fi))), max(0, min(len(DEM) - 2, int(fj))); u, v = min(1, max(0, fi - i)), min(1, max(0, fj - j))
    return (DEM[j][i] * (1 - u) * (1 - v) + DEM[j][i + 1] * u * (1 - v) + DEM[j + 1][i] * (1 - u) * v + DEM[j + 1][i + 1] * u * v) - Y0

# ---- the line: OSM's ways joined, south to north and round the loop -------------------------------------------------------
S = Site(NAME, origin=ORIGIN)
way = lambda i: [tuple(p) for p in next(f for f in S.features if f.id == i).outer]
P = [p for p in way(52440889) if p[1] <= 300]                  # the south section, from its second tower to the fortress
for i in (89351141, 89351170, 1250479561, 84335809, 52440890):  # the north section up to the summit, the loop down
    w = way(i); P += w[1:] if math.dist(P[-1], w[0]) < 1 else w
# (the summit's jog where the two ways meet: the point that turns back dropped, as the curtain drops it -- the same line)
LINE = FULL = Line(despike(simplify(P, .4, False), False, 155.0), False)
# (GW_CHECK="s0,s1": the stretch from s0 to s1 only, on its own frame, a stair up to it at its start -- for the reach
#  check, which on the whole 1.3 km site at a half-metre cell does not fit in memory; written in the asset's place)
CHECK = [float(v) for v in os.environ["GW_CHECK"].split(",")] if os.environ.get("GW_CHECK") else None
FORT = not CHECK or CHECK[0] < 250
if CHECK:
    P = LINE.piece(CHECK[0], min(LINE.L, CHECK[1]), 2.0); LINE = Line(P, False)
    GX0, GX1 = min(p[0] for p in P) - 40, max(p[0] for p in P) + 40; GZ0, GZ1 = min(p[1] for p in P) - 40, max(p[1] for p in P) + 40
GUAN = way(1248733426)                                          # the pass fortress's outline
GUANL = Line(GUAN, True)
GWALL = way(185535001)                                          # its walls (north, east, south), from the wall round to the wall

# (y 0 the lowest point of the frame's edge -- the valley running out south-east, 580.0 m -- so the ground is walked in
#  from there, as the reach check and the game walk it; the frame's other edges stand as cliffs)
_nx, _nz = int((GX1 - GX0) / 18.0) + 1, int((GZ1 - GZ0) / 18.0) + 1      # (at the ground grid's nodes: CELL below)
Y0 = min([dem(GX0 + i * 18.0, GZ0 + j * 18.0) for i in range(_nx) for j in (0, _nz - 1)] +
         [dem(GX0 + i * 18.0, GZ0 + j * 18.0) for j in range(_nz) for i in (0, _nx - 1)]) - .1

# ---- the crest the wall stands on: the DEM along the line, smoothed; the fortress's court level --------------------------
H, TOP, BAT, SINK = 7.8, 5.8, .09, 6.0          # (the outer face battered: 5.8 m at the walk, 6.5 at the foot)
YARD = dem(-420, 30) - .3
NS = int(LINE.L) + 1
raw = [dem(*LINE.at(s)) for s in range(NS)]
def crest_s(s):
    s = max(0.0, min(NS - 1.0, s)); i = min(NS - 2, int(s)); f = s - i
    return CR[i] * (1 - f) + CR[i + 1] * f
CR = []
for s in range(NS):
    a, b = max(0, s - 12), min(NS, s + 13); CR.append(sum(raw[a:b]) / (b - a))
G0, G1 = LINE.project((-467, 65))[0], LINE.project((-411, -28))[0]          # (the stretch the fortress's walls meet)
for s in range(NS if FORT else 0):
    if G0 - 25 <= s <= G1 + 25:
        f = 1.0 if G0 - 5 <= s <= G1 + 5 else (1 - min(abs(s - (G0 - 5)), abs(s - (G1 + 5))) / 20)
        f = f * f * (3 - 2 * f); CR[s] = CR[s] * (1 - f) + YARD * f
def crest(x, z):
    """the wall's ground (the walk less H) at the point of the line nearest (x, z) -- the fortress's court inside it"""
    s, d = LINE.project((x, z))
    if abs(d) > 2.0: return terrain_y(x, z)      # (off the line -- a flight's foot -- the ground as drawn)
    return crest_s(s)

# ---- the ground: the DEM, graded to the crest under and beside the wall, flat in the fortress's court --------------------
CELL = 18.0
def ground(x, z):
    s, d = LINE.project((x, z)); d = d0 = abs(d)
    base = dem(x, z)
    near = crest_s(s) - .3 - .2 * max(0.0, d - 4.0)
    if s <= .5 or s >= LINE.L - .5: d = max(d, 30.0)
    w = min(1.0, max(0.0, (d - 10.0) / 40.0)); w = w * w * (3 - 2 * w)
    g = near * (1 - w) + base * w
    gd = 0.0 if inside_poly((x, z), GUAN) else abs(GUANL.project((x, z))[1])
    if gd < 60: k = min(1.0, max(0.0, gd - 20) / 40); k = k * k * (3 - 2 * k); g = (YARD - .1) * (1 - k) + g * k
    if d0 < 14.0: g = max(g, near)      # (the court's levelling stops at the wall's graded flanks: it climbs away from the court)
    return max(0.0, g)
NX, NZ = int((GX1 - GX0) / CELL) + 1, int((GZ1 - GZ0) / CELL) + 1
GH = [[ground(GX0 + i * CELL, GZ0 + j * CELL) for i in range(NX)] for j in range(NZ)]
def terrain_y(x, z):
    """the ground as the engine draws it: each cell split along its shorter diagonal"""
    fi, fj = (x - GX0) / CELL, (z - GZ0) / CELL
    i, j = max(0, min(NX - 2, int(fi))), max(0, min(NZ - 2, int(fj))); u, v = fi - i, fj - j
    h00, h10, h01, h11 = GH[j][i], GH[j][i + 1], GH[j + 1][i], GH[j + 1][i + 1]
    if abs(h00 - h11) <= abs(h10 - h01):
        return h00 + (h10 - h00) * u + (h11 - h10) * v if u >= v else h00 + (h11 - h01) * u + (h01 - h00) * v
    return h00 + (h10 - h00) * u + (h01 - h00) * v if u + v <= 1 else h11 + (h01 - h11) * (1 - u) + (h10 - h11) * (1 - v)
STEEP = .62
def cell_steep(i, j):
    hs = [GH[j][i], GH[j][i + 1], GH[j + 1][i], GH[j + 1][i + 1]]
    return (max(hs) - min(hs)) / CELL > STEEP * (1 + .25 * math.sin(i * 1.7 + j * 2.3))
ROCKY = {(i, j) for j in range(NZ - 1) for i in range(NX - 1) if cell_steep(i, j)}
def grid_for(cells):
    keep = {(i + a, j + b) for i, j in cells for a in (0, 1) for b in (0, 1)}
    return [" ".join(str(round(GH[j][i] * 10)) if (i, j) in keep else "-" for i in range(NX)) for j in range(NZ)]
SCRUB = {(i, j) for j in range(NZ - 1) for i in range(NX - 1)} - ROCKY
add("ridge", {"type": "terrain", "origin": [GX0, GZ0], "cell": CELL, "scale": 0.1, "base": -0.3, "bottom": False, "walked": True,
              "heights": grid_for(SCRUB)},
    about="the Jundu mountains round Badaling from the DEM (SRTM, AWS Terrain Tiles), the crest graded under the wall and the pass fortress's court levelled; scrub over rock")
add("ridge crags", {"type": "terrain", "origin": [GX0, GZ0], "cell": CELL, "scale": 0.1, "base": -0.3, "bottom": False, "walked": True,
                    "heights": grid_for(ROCKY)},
    about="its steepest slopes: bare grey rock")
bushes = []
while len(bushes) < 120:
    x, z = rnd.uniform(GX0 + 30, GX1 - 30), rnd.uniform(GZ0 + 30, GZ1 - 30)
    i, j = int((x - GX0) / CELL), int((z - GZ0) / CELL)
    if (i, j) in ROCKY or abs(LINE.project((x, z))[1]) < 12.0 or inside_poly((x, z), GUAN): continue
    bushes.append([r4(x), r4(terrain_y(x, z) - .45), r4(z), r4(rnd.uniform(0, 6.28))])
add("bushes", {"type": "dome", "radius": 2.6, "thickness": 0, "sides": 5, "head": {"profile": "segmental", "rise": 2.1}, "at": bushes},
    about="clumps of scrub -- hazel, smoke tree, wild apricot -- on the slopes")
# the low scrub: patches of small clumps (five-sided, tapering: a few triangles each) and of low mounds (a pyramid's four
# faces), thickest on the wall's flanks
SCRUBS = [("scrub large", 1.8, 1.5), ("scrub", 1.15, 1.05), ("scrub small", .7, .7)]
MOUNDS = [("scrub mounds", 2.8, 1.1), ("scrub mounds small", 1.8, .8)]
clumps = {k: [] for k, _, _ in SCRUBS + MOUNDS}
def scrub_ok(x, z):
    if not (GX0 + 10 < x < GX1 - 10 and GZ0 + 10 < z < GZ1 - 10): return False
    if (int((x - GX0) / CELL), int((z - GZ0) / CELL)) in ROCKY or abs(LINE.project((x, z))[1]) < 9.0: return False
    return math.dist((x, z), (-380, -380)) >= 12 and not inside_poly((x, z), GUAN) and abs(GUANL.project((x, z))[1]) >= 25
def patches(n, near, far, kinds, pick, foot):
    m = 0
    while m < n:
        cx, cz = rnd.uniform(GX0 + 20, GX1 - 20), rnd.uniform(GZ0 + 20, GZ1 - 20)
        if rnd.random() > (1.0 if abs(LINE.project((cx, cz))[1]) < near else far): continue
        for _ in range(rnd.randint(2, 7)):
            x, z = cx + rnd.gauss(0, 6.0), cz + rnd.gauss(0, 6.0)
            if not scrub_ok(x, z): continue
            k, r, h = kinds[pick()]
            y = min(terrain_y(x + r * dx, z + r * dz) for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))) - foot
            clumps[k].append([r4(x), r4(y), r4(z), r4(rnd.uniform(0, 6.28))]); m += 1
patches(int(os.environ.get("GW_SCRUB", "260")), 40, .15, SCRUBS, lambda: min(2, int(rnd.random() ** 1.3 * 3)), .25)
patches(int(os.environ.get("GW_MOUNDS", "1700")), 60, .4, MOUNDS, lambda: int(rnd.random() < .55), .2)
for k, r, h in SCRUBS:
    add(k, {"type": "prism", "plan": {"sides": 5, "radius": r}, "height": h + .25, "batter": {"out": r4(r * .55), "power": 1.0},
            "flatRoof": True, "at": clumps[k]},
        about="the low scrub in patches -- thorn, hazel, wild apricot -- thickest on the wall's flanks" if k == "scrub" else None)
for k, b, h in MOUNDS:
    add(k, {"type": "pyramid", "base": b, "height": h + .2, "at": clumps[k]},
        about="low mounds of scrub and grass tussocks on the slopes" if k == "scrub mounds" else None)

# ---- the wall on the curtain --------------------------------------------------------------------------------------------
W = Works(D)
C = Curtain(W, "wall", P, closed=False, ref="centre", T=TOP, H=H, ground=crest, sink=SINK, breast=1.0, merlon=.75, tp=.55,
            step=2.25, crenel=.5, simplify_tol=.4, sweep_step=3.0, batter=BAT, inner=(1.0, .45), treads={"grade": .16, "rise": .2},
            merlon_slope=True, holes=(.2, .3),
            about="the wall: grey brick, battered from 6.5 m at its foot to 5.8 m at the walk, 7.8 m high, riding the crest; its walk paved in square bricks")
TW, TWW, OVER, RT = 11.0, 1.2, 4.8, .45                 # (the tower's side, its walls, its storey, its roof slab)
B_OUT = TW / 2 - TOP / 2
SPINE, SPRING = .7, 3.0                                  # (the stair bay's spine wall; the room vault's springing)

def dilou(cur, tw):
    """a watchtower: solid to the walk, the hollow storey with its arched windows and the walk's doors, a straight stair
    up the inner wall to the roof platform, the battlements round it (and a guard house on some)"""
    nm = tw["name"]; p, t, o = tw["frame"]; c, e = tw["c"], tw["e"]; to_w = tw["to_w"]
    Yw = cur.Y(p); HT = Yw + OVER; a = TW; vb, vf = tw["vb"], tw["vf"]
    low = min(terrain_y(*q) for q in tw["world"]) - 1.5
    yaw = yaw_along(*t)
    rel = [[r4(x - c[0]), r4(z - c[1])] for x, z in tw["world"]]
    W.add("tower", nm + " base", {"type": "prism", "plan": {"points": rel}, "height": r4(Yw - low), "walked": True,
                                  "at": [[r4(c[0]), r4(low), r4(c[1]), 0]]},
          about="the watchtowers (dilou), 11 m square astride the wall: solid brick on a granite base up to the walk" if nm == "North Tower 1" else None)
    F = cur._faces(tw); walk = cur._doors(tw, F)
    if any(wd > 2.6 for _, wd in walk.values()): print(f"great_wall: {nm}: the walk comes in aslant -- doorways {[round(w, 2) for _, w in walk.values()]} m", file=sys.stderr)
    # (the stair's bay: the stair against one long wall, a spine wall beside it carrying the vault's springing)
    swd = 1.3; front = nm in STAIR_FRONT; vS = vf - TWW - swd if front else vb + TWW
    bay = (vS - SPINE, vS + swd) if front else (vS, vS + swd + SPINE)
    faces = {}
    for i, f in enumerate(F):
        ops = []
        if i in walk: along, wd = walk[i]; ops.append(opening(wd, 0, 2.3, at=along))
        for x in (-3.2, 0.0, 3.2):
            if i in walk and abs(x - walk[i][0]) < walk[i][1] / 2 + .9: continue
            vx = f["m"][1] + f["e"][1] * x
            if abs(f["n"][0]) > .7 and bay[0] - .6 < vx < bay[1] + .6: continue      # (an end wall's window the bay would block)
            ops.append(opening(.95, 1.05, 2.45, at=x))
        faces[str(i)] = ops
    W.add("tower", nm, {"type": "enclosure", "plan": {"points": rel}, "thickness": TWW, "height": r4(HT - Yw), "glass": False, "interior": True,
                        "faces": faces, "at": [[r4(c[0]), r4(Yw), r4(c[1]), 0]]},
          about="its hollow storey at the walk's level: arched windows three a side, the walk passing through by arched doors" if nm == "North Tower 1" else None)
    # the stair: up the inner wall, climbing the way the line runs, its landing in a well through the roof
    rise_n = round((OVER + RT) / .215); run = .25; land = 1.0; wd = swd          # (up to the roof's top)
    u0 = -(a / 2 - TWW) + wd                                                  # (its approach as deep as it is wide)
    # (against the inner wall; the outer where the walk comes in by the back)
    foot = to_w(u0, vS)
    W.add("stair", nm + " stair", {"type": "flight", "use": "stair", "steps": rise_n, "run": run, "top": r4(OVER + RT), "width": wd, "landing": land, "railing": False,
                                   "at": [[r4(foot[0]), r4(Yw), r4(foot[1]), r4(yaw)]]}, role="floor",
          about="the stair up the tower's inner wall to its roof" if nm == "North Tower 1" else None)
    # the room's vault: one brick barrel along the line, from the far wall to a spine wall walling the stair's bay off
    uI = a / 2 - TWW; ty_ = math.atan2(t[0], t[1])
    sv = (bay[0] + SPINE / 2) if front else (bay[1] - SPINE / 2)
    sp = to_w((u0 + uI) / 2, sv)
    W.add("tower", nm + " spine", {"type": "box", "width": SPINE, "length": r4(uI - u0), "height": SPRING,
                                   "at": [[r4(sp[0]), r4(Yw), r4(sp[1]), r4(ty_)]]},
          about="the wall between the room and its stair's bay, carrying the vault" if nm == "North Tower 1" else None)
    v0, v1 = (vb + TWW, bay[0]) if front else (bay[1], vf - TWW)
    vc = to_w(uI, (v0 + v1) / 2)
    W.add("tower", nm + " vault", {"type": "barrel", "width": r4(v1 - v0), "length": r4(2 * uI), "springing": SPRING, "top": OVER,
                                   "head": {"profile": "segmental", "rise": r4(OVER - SPRING - .3)}, "at": [[r4(vc[0]), r4(Yw), r4(vc[1]), r4(ty_)]]},
          about="the room's brick barrel vault" if nm == "North Tower 1" else None)
    k0 = int((OVER - 2.0) / ((OVER + RT) / rise_n))                                 # (the first tread with 2 m under the slab)
    uw0, uw1 = u0 + k0 * run, u0 + rise_n * run + land + .05
    # (the roof in the tower's own frame: x along the line, z inward)
    W.add("floor", nm + " roof", {"type": "prism", "plan": {"rect": [r4(a + .3), r4(vf - vb + .3)],
                                                          "well": {"rect": [r4(uw1 - uw0), r4(wd + .1)], "at": [r4((uw0 + uw1) / 2), r4(-(vS + wd / 2 - e))]}},
                                  "height": RT, "walked": True, "at": [[r4(c[0]), r4(HT), r4(c[1]), r4(yaw)]]},
          role="floor", about="its roof platform, paved" if nm == "North Tower 1" else None)
    # battlements round the roof: a crenellated parapet, its crenels every 1.75 m
    cr = lambda L: [opening(.45, 1.0, 1.75, {"profile": "flat"}, at=r4(-L / 2 + 1.75 * (k + .5) + (L - 1.75 * int(L / 1.75)) / 2)) for k in range(int(L / 1.75))]
    W.add("parapet", nm + " battlements", {"type": "enclosure", "plan": {"rect": [r4(a + .3), r4(vf - vb + .3)]}, "thickness": .55, "height": 1.75, "glass": False,
                                           "faces": {str(k): cr(a + .3) for k in range(4)}, "at": [[r4(c[0]), r4(HT + RT), r4(c[1]), r4(yaw)]]},
          about="the battlements round it" if nm == "North Tower 1" else None)
    if nm in HUTS:
        hc = to_w(-1.6, e + (-2.0 if front else 2.0))
        W.add("parapet", nm + " guard house", {"type": "enclosure", "plan": {"rect": [4.4, 3.4]}, "thickness": .4, "height": 2.5, "interior": True, "glass": False,
                                             "faces": {"2": [opening(.95, 0, 1.75)], "0": [opening(.7, .95, 1.7)]},
                                             "at": [[r4(hc[0]), r4(HT + RT), r4(hc[1]), r4(yaw)]]},
              about="the little guard house on the roof of some towers" if nm == HUTS[0] else None)
        W.add("roof", nm + " guard house roof", {"type": "roof", "form": "hip", "width": 3.4, "length": 4.4, "pitch": 30, "overhang": .4,
                                                 "at": [[r4(hc[0]), r4(HT + RT + 2.5), r4(hc[1]), r4(yaw + math.pi / 2)]]}, role="tile",
              about="its hip roof of grey tube tiles" if nm == HUTS[0] else None)

HUTS = ["North Tower 4", "North Tower 8"]
STAIR_FRONT = {"North Tower 8"}     # (at the summit the wall turns back on itself: the walk comes in by the tower's back)
TOWERS = [("South Tower 2", 54), ("South Tower 1", 223), ("North Tower 1", 415), ("North Tower 2", 540), ("North Tower 3", 668),
          ("North Tower 4", 851), ("North Tower 5", 1005), ("North Tower 6", 1150), ("North Tower 7", 1306), ("North Tower 8", 1570),
          ("North Tower 9", 1800), ("North Tower 10", (523, -332)), ("North Tower 11", (463, -149)), ("North Tower 12", (313, 113))]
TS = {}
# (North Tower 10 and 11: their OSM points are the line's corners -- a tower astride a sharp corner takes the walk in through a corner of its
#  room -- set 8 m back and 5 m on along the line, the corner just past each, the walk in and out through its faces)
SHIFT = {"North Tower 10": -8.0, "North Tower 11": 5.0, **{k: float(v) for k, v in (x.split("=") for x in os.environ.get("GW_SHIFT", "").split(",") if x)}}
for nm, s in TOWERS:
    at = FULL.at(s) if not isinstance(s, tuple) else s
    if nm in SHIFT: at = FULL.at(FULL.project(at)[0] + SHIFT[nm])
    if CHECK and not CHECK[0] + 8 < FULL.project(at)[0] < CHECK[1] - 8: continue
    tw = C.tower(nm, at=at, kind="square", size=(TW, B_OUT), back=B_OUT, w=TWW, roof=None, build=dilou)
    TS[nm] = tw["s"]
if CHECK and not FORT:      # (on the flattest 20 m of the stretch's first 150, clear of its towers)
    _ok = [s for s in range(20, 150) if all(abs(s - C.s_of(tw["c"])) > 25 for tw in C.towers)]
    _s = min(_ok, key=lambda s: abs(crest_s(s + 10) - crest_s(s - 10)))
    C.flight(at=LINE.at(_s), way=1, width=1.6, name="check stair", railing=False)
if FORT:
    WG = LINE.project((-444, 25))[0]
    C.gate("West Gate", at=LINE.at(WG), width=4.2, height=5.4, length=13.0,
           about="the pass fortress's WEST GATE in the wall itself, 'Beimen Suoyao' (the North Gate's Lock, 1582): the arched passage toward the steppe")
    C.flight(at=LINE.at(WG + 26), way=1, width=1.6, name="wall stair north")
    C.flight(at=LINE.at(WG - 22), way=-1, width=1.6, name="wall stair south")
    # the pass fortress's other three walls: from the wall round by the north, east and south back to the wall
    GL = list(GWALL)
    s_a = LINE.project(GL[0]); s_b = LINE.project(GL[-1])
    def pull(pt, nxt, d):
        L = math.dist(pt, nxt); return (pt[0] + (nxt[0] - pt[0]) * d / L, pt[1] + (nxt[1] - pt[1]) * d / L)
    GL[0] = pull(GL[0], GL[1], TOP / 2 + .2); GL[-1] = pull(GL[-1], GL[-2], TOP / 2 + .2)
    GLL = Line(GL, False)
    C2 = Curtain(W, "fortress", GL, closed=False, ref="centre", inside="right", T=5.0, H=H,
                 ground=lambda x, z: YARD if abs(GLL.project((x, z))[1]) < 2.0 else terrain_y(x, z), sink=SINK, breast=1.0, merlon=.75, tp=.55,
                 step=2.25, crenel=.5, simplify_tol=.4, batter=BAT, inner=(1.0, .45), holes=(.2, .3), merlon_slope=True,
                 about="the pass fortress's walls (Badaling guancheng, 1505): the court between the two gates")
    EG = Line(C2.line.P, False).project((-358, 33))[0]
    C2.gate("East Gate", at=C2.line.at(EG), width=4.2, height=5.4, length=13.0,
            about="its EAST GATE, 'Juyong Waizhen' (Juyongguan's Outer Garrison, 1505), toward Beijing")
    C2.flight(at=C2.line.at(EG + 30), way=1, width=1.6, name="fortress stair")
W.flush()

# ---- drainage spouts out of the inner face, every ~20 m of the runs -----------------------------------------------------
spouts = []
for s0, s1, yf in C.run_y:
    s = s0 + 8.0
    while s < s1 - 6.0:
        p, t, o = C.frame(s); y = yf(s) - .55; u = TOP / 2 + .25
        q = (p[0] - o[0] * u, p[1] - o[1] * u)
        if terrain_y(*q) < y - 1.0:
            spouts.append([r4(q[0]), r4(y), r4(q[1]), r4(math.atan2(o[0], o[1]))])
        s += 20.0
add("spouts", {"type": "box", "width": .35, "length": 1.0, "height": .25, "cantilever": .8, "at": spouts},
    about="the stone drainage spouts that carry the walk's rain off through the inner face")

# ---- the beacon tower on the hill to the north-west ---------------------------------------------------------------------
if not CHECK:
    BX, BZ = -380.0, -380.0; BR = .4
    BY = min(terrain_y(BX + dx, BZ + dz) for dx in (-5, 5) for dz in (-5, 5))
    add("beacon tower", {"type": "prism", "plan": {"rect": [8.0, 8.0]}, "height": r4(10.0 + 1.5), "batter": {"out": 1.0, "power": 1.0}, "walked": True, "flatRoof": True,
                         "at": [[BX, r4(BY - 1.5), BZ, BR]]},
        about="the BEACON TOWER (fenghuotai) on the hill north-west of the pass: solid brick, smoke by day and fire by night along the line")
    c_, s_ = math.cos(BR), math.sin(BR); E_ = 3.0 - .25
    add("beacon battlements", {"type": "component", "use": "components/crenellation",
                               "params": {"L": 6.0, "t": .45, "h": .9, "step": 1.5, "mw": .9, "mh": .7, "merlon": "square"},
                               "at": [[r4(BX + ex), r4(BY + 10.0), r4(BZ + ez), r4(ya)] for ex, ez, ya in
                                      [(E_ * s_, E_ * c_, BR), (-E_ * s_, -E_ * c_, BR + math.pi), (E_ * c_, -E_ * s_, BR + math.pi / 2), (-E_ * c_, E_ * s_, BR - math.pi / 2)]]})
    add("beacon", {"type": "prism", "plan": {"sides": 8, "radius": 1.1}, "height": 1.6, "flatRoof": True, "at": [[BX, r4(BY + 10.0), BZ, 0]]},
        about="the fire pot on its top")

D.first(["ridge", "ridge crags"])
D.write(f"assets/architecture/{NAME}.json", "Great Wall (Badaling)",
        "THE GREAT WALL AT BADALING, the Ming wall in grey brick on granite on its surveyed line: 2.6 km from the south section "
        "down to the PASS FORTRESS (guancheng, 1505) -- its west gate in the wall, its east gate toward Beijing, stairs up from "
        "its court -- and up the NORTH SECTION over the ridge to North Tower 8 at the summit, then round the north loop down past "
        "North Tower 12. The wall 7.8 m high, 6.5 m wide at its foot and 5.8 m at the walk; the walk ramped where gentle and "
        "stepped where steep; the crenellated parapet on the outer side with a shot hole in every merlon, the low yuqiang inside, "
        "drainage spouts; fourteen two-storey watchtowers astride it (arched windows three a side, a stair to the battlemented "
        "roof, guard houses on two); a beacon tower on the hill to the north-west. Line and fortress from OpenStreetMap "
        f"({ATTRIBUTION}); ground from the SRTM DEM (AWS Terrain Tiles), y 0 at 580.0 m. Simplified: the towers' vaulted "
        "interiors drawn as one room under one brick barrel, the stair walled off beside it; the granite courses at the wall's foot not told apart; the towers' "
        "positions other than North 10-12 set on the line's crests, not surveyed. (code/tools/archgen/great_wall.py)",
        params={"detail": 3}, era="1505-1644", region="China")

R = W.roles
rules = [
    {"parts": ["ridge crags"], "pattern": "stone/rock face", "palette": "andes-slope", "scale": 7.0, "_about": "the crags: grey granite"},
    {"parts": ["bushes", "scrub large", "scrub", "scrub small"], "pattern": "materials/grass", "palette": "cloud-forest", "scale": 2.0, "_about": "the scrub's dark clumps"},
    {"parts": ["scrub mounds core", "scrub mounds small core"], "pattern": "materials/grass", "palette": "cloud-forest", "scale": 2.0, "_about": "the low mounds: dark scrub"},
    {"parts": ["ridge"], "pattern": "materials/grass", "palette": "yanshan-scrub", "scale": 10.0, "_about": "the mountainsides: scrub and thin woods over rock"},
    {"parts": R.get("holes", []) + ["beacon"], "color": "#26241f", "accent": "#1b1a17", "pat": "plaster", "_about": "the shot holes' dark; the fire pot's soot"},
    {"parts": R.get("tile", []), "pattern": "roofs/tube tiles", "palette": "tile-grey", "_about": "the guard houses' grey tube tiles"},
    {"parts": R.get("treads", []), "pattern": "stone/ashlar", "palette": "basalt", "_about": "the steps: worn granite, darker than the walk's brick, so a stepped stretch reads from above"},
    {"parts": ["spouts"], "pattern": "stone/ashlar", "palette": "granite", "_about": "the spouts: granite"},
    {"parts": [n for n in D.build if n.endswith(" base")], "pattern": "stone/brick", "palette": "qing-brick", "_about": "the towers' solid bases"},
    {"surface": "floor", "pattern": "floors/flagstones", "palette": "qing-brick", "_about": "the walk and the towers' floors: square grey bricks"},
    {"pattern": "stone/brick", "palette": "qing-brick", "_about": "every wall: the Ming grey brick"}]
fin = {"name": "Great Wall (Badaling)", "building": f"architecture/{NAME}",
       "_about": "The Great Wall at Badaling (written by code/tools/archgen/great_wall.py): Ming grey brick, granite steps and spouts, the walk in square grey bricks, the guard houses' grey tiles; the mountainsides in scrub.",
       "stone": {"color": "#8b8a85", "accent": "#6f6e69", "pat": "brick"}, "rules": rules}
write_json(f"assets/finishes/{NAME}.json", fin)
if os.environ.get("GW_DUMP"):          # (where things are, for the renders' eyes)
    json.dump({"towers": {tw["name"]: [*tw["c"], C.Y(tw["frame"][0]), *tw["frame"][1]] for tw in C.towers},
               "line": [[*LINE.at(s), C.ys(LINE.project(LINE.at(s))[0])] for s in range(0, int(LINE.L), 10)], "yard": YARD,
               "beacon": [-380, terrain_y(-380, -380), -380]}, open(os.environ["GW_DUMP"], "w"))
print(f"{NAME}: parts", len(D.parts), "towers", len(TOWERS), "line", round(LINE.L), "m; yard", round(YARD, 1), "; summit walk", round(max(CR) + H, 1))
