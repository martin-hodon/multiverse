# STONEHENGE (Wiltshire) AS IT STANDS TODAY -- the ruin, not the reconstructed monument of c. 2500 BC.
#
# THE FRAME: x EAST, z SOUTH (north is -z), metres from the centre of the henge (and of the sarsen circle); y up from the
# turf. The monument's axis (the solstice line: midsummer sunrise over the Heel Stone, midwinter sunset through the Great
# Trilithon) runs at a bearing of ~50 degrees, north-east; the stones are set out along it: u along the axis toward the
# north-east, v across it toward the south-east (the side the numbers run on: Petrie's numbering is clockwise seen from
# above, stone 1 just east of the axis, the trilithons 51-60 from the east arm round to the north arm).
#
# SOURCES. OpenStreetMap (c) OpenStreetMap contributors, ODbL 1.0 (code/tools/archgen/osm/stonehenge.json, fetched 2026-12-22):
#   the HENGE DITCH's arcs (centre line r 52.8 -- the frame's origin is their fitted centre, which is also the middle of
#   the Station Stone rectangle), the NE and S entrance gaps, the outline of the earthwork (r ~61.7), the Aubrey Holes
#   (r ~43), the HEEL STONE, the SLAUGHTER STONE, STATION STONES 91 and 93 and the markers of 92 and 94 on the North and
#   South "barrows" (their ring ditches), the Heel Stone's ditch, the marker of Stone Hole 97, the AVENUE's ditches, and
#   the VISITOR PATHS (the paved walk from the north that runs inside the bank past the stones on the west, the mown grass
#   path round the outside of the bank south and east, and the old A344 line by the Heel Stone).
#   The stones themselves are mapped in OSM only as merged blobs; they are set from the published plan (Petrie's numbers;
#   English Heritage's guide plan; Cleal, Walker & Montague 1995; Historic England's laser-scan report 2012;
#   stonesofstonehenge.org.uk for which lintels survive): OSM only cross-checked the trilithons' places (pair centres
#   ~7 m out, the arms reaching out toward the entrance, nearly parallel).
#  THE SARSEN CIRCLE: 30 uprights once, ~4.1 m over the ground, ~2.1 m wide, 1.1 m thick, on a ring 29.6 m across inside
#    (here its middle line at r 15.35), and 30 lintels 3.2 x 1.0 x 0.8 m dressed to the ring's curve, their tops 4.9 m
#    up. Standing today: 17 uprights -- 1-7, 10, 11 (the narrow half-height one), 16, 21-23, 27-30; six lintels in place --
#    130, 101 (over the entrance, 30-1) and 102: the run on the NE; 105 and 107 on the E; 122 (re-set 1958) on the W;
#    two fallen lintels (120, 127) in the grass; only 12 and 14 lie complete, 8, 9, 15, 19, 25 and 26 are broken
#    fragments (EH Research Report 32-2012); 13, 17, 18, 20 gone. Uprights whose lintels are gone show their two tenons.
#  THE TRILITHON HORSESHOE, open to the north-east: 51-52 and 53-54 standing with their lintels 152, 154; the GREAT
#    TRILITHON 55-56 at the apex -- 56 alone (6.7 m over the ground with its tenon, straightened 1901), 55 fallen and
#    broken in two across the Altar Stone, its lintel 156 lying on its edge across the Altar Stone's west end, its two mortises in its east face; 57-58 fell in 1797, re-erected
#    with 158 in 1958; 59 fallen and broken, 60 standing without its lintel 160 (down). Uprights rise toward the apex:
#    5.1 m (the arms), 5.6 m, 6.7 m; lintels ~0.95 m tall -- 6.0 and 6.5 m overall, the Great Trilithon once 7.3 m.
#  THE BLUESTONES: a circle (r ~11.6) of ~60 once and an oval/horseshoe of 19 inside the trilithons, its tallest at the
#    apex (~2.4 m); 43 traceable today -- pillars, slabs, stumps, a few leaning and fallen. Dolerite, blue-grey.
#  THE ALTAR STONE (4.9 x 1.0 x 0.5 m, Welsh sandstone) flat under the fallen 55; the SLAUGHTER STONE (a fallen portal
#    sarsen, ~4.9 m) in the entrance causeway; the HEEL STONE (an unshaped sarsen 4.7 m over the ground, leaning toward the
#    circle) 78 m out, just east of the axis, in its ring ditch.
#  THE HENGE: the ditch (silted to a shallow dip, here a band of rougher grass) with its BANK inside (a gentle rise ~0.5
#    m) and a faint counterscarp outside; the wide NE entrance and the small S one; the AVENUE's two low banks running NE
#    from the entrance, ditches outside them (~22 m between the ditches).
# ESTIMATED: the exact azimuth and lie of each fallen stone, which circle stones show tenons, the bluestones' individual
#   sizes and which of them stand (only the count and the kinds are kept), each upright's tilt, the banks' heights.
# NOT BUILT: the rope line round the stones, the barrows of the wider landscape, the A303, the stones' carvings.
#
# Shared pieces: code/tools/archgen/megalith.py (dressed_upright, curved_lintel, fallen_block + mortises, tenons,
# earthwork_ring, ring_band, strip_plan).
# Writes assets/architecture/stonehenge.json and assets/finishes/stonehenge.json, and adds both to assets/index.json.
#     python3 code/tools/archgen/stonehenge.py
import os, math, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, rough_stone, lying_stone, yaw_along, write_json, index_add
from megalith import (bearing_pt, dressed_upright, tenon_places, tenon_part, curved_lintel, fallen_block, mortise_places,
                      mortise_part, earthwork_ring, ring_band, strip_plan, boulder_stone, disc_on_face)
from osmplan import Site, ATTRIBUTION
from geom import min_rect

D = Doc(); add = D.add
AX = math.radians(50.0)                                    # the axis' bearing (degrees east of north)
A = (math.sin(AX), -math.cos(AX))                          # u: toward the north-east
B = (math.cos(AX), math.sin(AX))                           # v: toward the south-east (clockwise of u)
def W(u, v): return (u * A[0] + v * B[0], u * A[1] + v * B[1])
def yaw_uv(du, dv):
    """the yaw laying local x along the (u, v) direction"""
    dx, dz = W(du, dv); return yaw_along(dx, dz)
def P(x, z, y=0.0, yaw=0.0): return [r4(x), r4(y), r4(z), r4(yaw)]

# ---------------------------------------------------------------- the survey
OSM = Site("stonehenge", origin=(51.178844, -1.826189))
C0 = (0.46, 0.38)                                          # the ditch's fitted centre in the extract's frame
def osm_pt(p): return (p[0] - C0[0], p[1] - C0[1])
def feat(i): return next(f for f in OSM.features if f.id == i)
def osm_line(i): return [osm_pt(p) for p in feat(i).outer]
R_TURF = 110.0

SARSEN = []; BLUE = []; DARK = []; CHALK = []
R_S = 15.35                                                # the sarsen circle's middle line
H_S = 4.1                                                  # its uprights over the ground
LIN_T = 0.8                                                # the lintels' height

# ---------------------------------------------------------------- the sarsen circle
def sarsen_at(k):
    """stone k's bearing: the entrance's middle on the axis, stone 1 the first east of it, 12 degrees each, clockwise"""
    return 50.0 + (k - 0.5) * 12.0
STANDING = [1, 2, 3, 4, 5, 6, 7, 10, 11, 16, 21, 22, 23, 27, 28, 29, 30]
LINTELS = {101: (30, 1), 102: (1, 2), 105: (4, 5), 107: (6, 7), 122: (21, 22), 130: (29, 30)}
carried = {k for a, b in LINTELS.values() for k in (a, b)}
TIP = {16: (3.5, -1), 23: (1.6, 1), 11: (2.5, -1)}    # (degrees, +1 out / -1 in)
ten = []
for k in STANDING:
    b = sarsen_at(k); x, z = bearing_pt(b, R_S); Rk = random.Random(k)
    if k == 11: w, h = 1.25, 2.6
    else: w, h = 2.1 + Rk.uniform(-.18, .2), (H_S if k in carried else H_S + Rk.uniform(-.25, .1))
    d = dressed_upright(w, 1.08 + Rk.uniform(-.08, .1), h, seed=k, n=4.0 if k != 11 else 3.0, taper=.88, rough=.07,
                        at=[P(x, z, 0, -math.radians(b))])
    if k in TIP:
        deg, out = TIP[k]
        d["lean"] = {"deg": deg, "toward": [r4(out * x / R_S), r4(out * z / R_S)], "at": [0, 0, 0], "each": True}
    add(f"sarsen {k}", d, about=f"sarsen {k} of the outer circle, standing" + (" (the narrow, short one, broken off)" if k == 11 else ""))
    SARSEN.append(f"sarsen {k}")
    if k not in carried and k not in TIP and k != 11: ten += tenon_places(x, z, -math.radians(b), h, w)
# the TENONS on the heads of the uprights whose lintels are gone (3, 10, 27, 28; 16 and 23 lean -- theirs left off)
if ten:
    add("sarsen tenons", {**tenon_part(.2, .22), "at": ten}, about="the tenons on a circle upright's head that its lintels' sockets fitted over")
    SARSEN.append("sarsen tenons")
# the lintels in place: each over two neighbours, dressed to the ring's curve (Petrie: 100 + the later of the two)
for num, (a_, b_) in LINTELS.items():
    b = (sarsen_at(a_) + sarsen_at(b_ if b_ > a_ else b_ + 30)) / 2
    x, z = bearing_pt(b, R_S)
    add(f"lintel {num}", curved_lintel(R_S, 3.18, 1.02, LIN_T, seed=num, at=[P(x, z, H_S, -math.radians(b))]),
        about=f"lintel {num} on sarsens {a_} and {b_}" + (": the run of three over the entrance" if num in (101, 102, 130) else "") +
              (" (re-set 1958)" if num == 122 else "") + " -- dressed to the curve of the ring, its ends jointed to the next")
    SARSEN.append(f"lintel {num}")
# the fallen uprights of the circle as they lie: only 12 and 14 complete (EH Research Report 32-2012); 8, 9, 15, 19, 25
# and 26 broken fragments (their above-ground weights 1.6, 0.3, 3.1, 4.0, 7.1 and ~1 t, against ~24 t for an upright)
FALLEN = [  # (stone, out (+1) / in (-1), length, width, thickness, broken, sink, what)
    (8, 1.0, 1.4, 1.0, .5, True, .15, "a broken fragment"), (9, 1.0, .8, .6, .3, True, .2, "a small fragment, nearly sunk in the turf"),
    (12, -1.0, 5.3, 2.0, .9, False, .15, "lying complete -- the heaviest fallen stone of the circle"),
    (14, 1.0, 4.5, 2.0, .85, False, .15, "lying complete, fallen outward"),
    (15, -1.0, 2.0, 1.2, .6, True, .15, "broken fragments"), (19, 1.0, 2.2, 1.2, .6, True, .15, "a broken fragment"),
    (25, -1.0, 2.6, 1.6, .7, True, .15, "a broken fragment"), (26, 0.0, 1.3, .9, .5, True, .12, "a fragment of about a tonne by its socket")]
for k, side, L, wd, t, broken, sk, what in FALLEN:
    b = sarsen_at(k); rx, rz = bearing_pt(b, 1.0)
    mid = R_S + side * (L / 2 + .2)                            # lying out of (+1) or into (-1) the circle from its socket
    x, z = bearing_pt(b + (2.0 if k % 2 else -2.0), mid)
    d, _ = fallen_block(L, wd, t, seed=k, broken=broken, sink=sk, rough=.1 if broken else .07, n=3.4 if broken else 4.0,
                        at=[P(x, z, 0, yaw_along(rx, rz) + (.14 if k % 2 else -.11) + (.6 if side == 0 else 0))])
    add(f"sarsen {k} fallen", d, about=f"sarsen {k}: {what}")
    SARSEN.append(f"sarsen {k} fallen")
# the two fallen lintels of the circle, lying inside it, their mortises up
for num, k, off, turn in ((120, 20, -3.4, .45), (127, 27, -3.0, -.35)):
    b = sarsen_at(k) - 6; x, z = bearing_pt(b, R_S + off); yaw = -math.radians(b) + turn
    d, top = fallen_block(3.2, 1.0, .8, seed=num, at=[P(x, z, 0, yaw)])
    add(f"lintel {num} fallen", d, about=f"lintel {num} of the circle lying in the grass where it fell, its two mortises up")
    SARSEN.append(f"lintel {num} fallen")
    DARK.append((f"lintel {num} mortises", mortise_places(x, z, yaw, top, (-1.0, 1.0)), .2))

# ---------------------------------------------------------------- the trilithon horseshoe
# (pair, centre (u, v), direction along the pair (u, v) from its first stone to its second, upright h, width, thickness,
#  which stand, lintel) -- the arms reach out toward the entrance nearly parallel, the apex across the axis
TRI = [((51, 52), (3.8, 6.0), (-math.cos(.17), -math.sin(.17)), 5.1, 2.1, 1.05, (True, True), True),
       ((53, 54), (-3.2, 5.4), (-math.cos(.61), -math.sin(.61)), 5.6, 2.2, 1.1, (True, True), True),
       ((55, 56), (-6.8, 0.0), (0.0, -1.0), 6.4, 2.4, 1.2, (False, True), False),
       ((57, 58), (-3.2, -5.4), (math.cos(.61), -math.sin(.61)), 5.6, 2.2, 1.1, (True, True), True),
       ((59, 60), (3.8, -6.0), (math.cos(.17), -math.sin(.17)), 5.1, 2.1, 1.05, (False, True), False)]
GAP = .32
for (s1, s2), (u, v), (du, dv), h, w, t, stands, lintel in TRI:
    yaw = yaw_uv(du, dv)
    for s, sgn, up in ((s1, -1, stands[0]), (s2, 1, stands[1])):
        cu, cv = u + du * sgn * (w + GAP) / 2, v + dv * sgn * (w + GAP) / 2
        x, z = W(cu, cv)
        if not up: continue
        hh = h if lintel else h + .1
        d = dressed_upright(w, t, hh, seed=s, n=4.4, taper=.84, rough=.045, sink=.8, swell=.05,
                            tenon=None if lintel else (.32, .3), at=[P(x, z, 0, yaw)])
        if s == 56: d["lean"] = {"deg": 2.0, "toward": [r4(-A[0]), r4(-A[1])], "at": [0, 0, 0], "each": True}
        if s == 60: d["lean"] = {"deg": 1.5, "toward": [r4(A[0]), r4(A[1])], "at": [0, 0, 0], "each": True}
        add(f"trilithon {s}", d, about=f"trilithon upright {s}" + (" -- the Great Trilithon's survivor, 6.7 m over the ground, its tenon bare on its head" if s == 56 else
                                                                     " -- standing alone, its tenon bare" if s == 60 else ""))
        SARSEN.append(f"trilithon {s}")
    if lintel:
        x, z = W(u, v)
        Ll = 2 * w + GAP - .15
        d, _ = fallen_block(Ll, 1.1, .95, seed=s2 + 100, sink=0.0, rough=.04, at=[P(x, z, h, yaw)])
        add(f"trilithon lintel {s2 + 100}", d, about=f"lintel {s2 + 100} on trilithon {s1}-{s2}" + (" (re-erected 1958)" if s2 == 58 else ""))
        SARSEN.append(f"trilithon lintel {s2 + 100}")

# the ALTAR STONE flat across the axis under the broken 55; 55 in two pieces across it; lintel 156 behind 56, mortises up
au, av = -3.0, -0.4
add("altar stone", lying_stone(4.9, 1.0, .5, seed=80, n=4.5, sink=.18, rough=.05, at=[P(*W(au, av), 0, yaw_uv(.06, 1))]),
    about="the ALTAR STONE (80): a slab of Welsh sandstone 4.9 m long, flat across the axis under the fallen 55 (greenish-grey)")
for nm, cu, cv, L, ang, y0 in (("trilithon 55a fallen", -3.6, 1.9, 4.3, .12, .22), ("trilithon 55b fallen", -1.9, -.4, 3.6, -.12, .25)):
    d, _ = fallen_block(L, 2.3, 1.1, seed=55 + int(L * 10), broken=True, sink=.2, rough=.07, at=[P(*W(cu, cv), y0, yaw_uv(1, ang))])
    add(nm, d, about="trilithon 55, fallen (before any record) and broken in two across the Altar Stone")
    SARSEN.append(nm)
# lintel 156 lies ON ITS EDGE across the Altar Stone's western (north-west) end beside 55b, its two deep mortises (centres
# ~3.25 m apart) in its EAST face (stonesofstonehenge.org.uk, Stone 156): 4.9 long, 1.2 tall on edge, 1.0 thick, 8.9 t
gu, gv = -2.9, av - 2.45; gx, gz = W(gu, gv); gyaw = yaw_uv(1, .08)
d, _ = fallen_block(4.9, 1.0, 1.2, seed=156, sink=.15, rough=.01, n=4.4, at=[P(gx, gz, 0, gyaw)])
add("trilithon lintel 156 fallen", d, about="lintel 156 of the Great Trilithon, lying on its long edge across the Altar Stone's west end beside 55b, its two mortises in its east face")
SARSEN.append("trilithon lintel 156 fallen")
nl = math.hypot(*W(-.08, 1)); nx, nz = W(-.08, 1)[0] / nl, W(-.08, 1)[1] / nl
add("lintel 156 mortises", {**disc_on_face(.3, (nx, nz)), "at": [P(*W(gu + du_, gv + .08 * du_ + .47), .45, gyaw) for du_ in (-1.62, 1.62)]},
    about="the two deep mortises in lintel 156's east face, 3.25 m apart, that took the tenons of 55 and 56")
add("lintel 156 mortise depths", {**disc_on_face(.2, (nx, nz)), "at": [P(*W(gu + du_, gv + .08 * du_ + .485), .45, gyaw) for du_ in (-1.62, 1.62)]},
    about="the mortises' deeper, darker middles: a ring of shadowed rim round a dark hollow, so each reads as sunk into the face")
DARK_NAMES = ["lintel 156 mortises"]
u59, v59 = 4.6, -8.3
d, _ = fallen_block(4.0, 2.1, 1.05, seed=59, broken=True, sink=.2, at=[P(*W(u59, v59), 0, yaw_uv(.75, -1))])
add("trilithon 59 fallen", d, about="trilithon 59, fallen outward and broken")
d, _ = fallen_block(2.4, 2.0, 1.0, seed=591, broken=True, sink=.2, at=[P(*W(u59 + 1.7, v59 - 3.0), 0, yaw_uv(.9, -1))])
add("trilithon 59 piece", d, about="the broken-off end of 59")
d, top160 = fallen_block(4.6, 1.15, .95, seed=160, sink=.15, at=[P(*W(6.4, -4.0), 0, yaw_uv(1, .3))])
add("trilithon lintel 160 fallen", d, about="lintel 160, down beside 60, inside the horseshoe's mouth")
SARSEN += ["trilithon 59 fallen", "trilithon 59 piece", "trilithon lintel 160 fallen"]

# ---------------------------------------------------------------- the bluestones
Rb = random.Random(1995)
RHYO = []                                                      # (the rhyolites and tuffs among them: a warmer grey)
fallen_blue = []
def blue_stone(nm, d, about, rhyo=False):
    add(nm, d, about=about); (RHYO if rhyo else BLUE).append(nm)
n_c = 0
for j in range(60):                                            # the circle: 60 places, 6 degrees apart, the entrance kept open
    b = 50.0 + (j + 0.5) * 6.0
    if j in (59, 0): continue
    r = Rb.random()
    if r < .3: continue                                       # gone (or buried stumps)
    x, z = bearing_pt(b + Rb.uniform(-1.2, 1.2), 11.6 + Rb.uniform(-.3, .3)); yaw = -math.radians(b) + Rb.uniform(-.3, .3)
    if r > .9: fallen_blue.append(P(x, z, 0, -math.radians(b) + Rb.uniform(-.6, .6))); continue
    n_c += 1
    stump = r > .72
    h = Rb.uniform(.3, .7) if stump else Rb.uniform(.9, 2.0)
    w_, t_ = Rb.uniform(.75, 1.3), Rb.uniform(.5, .8)
    if stump or Rb.random() < .4:
        d = boulder_stone(w_, t_, round(h, 2), seed=500 + j, n=Rb.uniform(2.4, 3.2), sink=.3, rough=.08, sides=8 if stump else 10,
                          at=[P(x, z, 0, yaw)])                     # (rounded, unshaped)
    else:
        d = dressed_upright(w_, t_, round(h, 2), seed=500 + j, sink=.35, taper=Rb.uniform(.72, .9), n=Rb.uniform(2.6, 3.6), rough=.08,
                            sides=10, swell=.05, inner_flat=False, at=[P(x, z, 0, yaw)])   # (blocky, flat-headed)
    if not stump and Rb.random() < .2: d["lean"] = {"deg": round(Rb.uniform(6, 16), 1), "toward": [r4(math.sin(math.radians(b))), r4(-math.cos(math.radians(b)))], "at": [0, 0, 0], "each": True}
    blue_stone(f"bluestone c{j}", d, "a bluestone of the circle" + (": a stump" if stump else ", rough and blocky, unshaped"), rhyo=Rb.random() < .35)
for j in range(19):                                            # the inner horseshoe of 19: slender dressed pillars rising toward the apex
    phi = -100 + j * 200 / 18
    f = math.radians(phi); u, v = 0.4 - 5.0 * math.cos(f), 4.0 * math.sin(f)
    r = Rb.random()
    if r < .3 or abs(phi) < 6: continue                       # (the Altar Stone's place, and those gone)
    x, z = W(u, v); yaw = yaw_uv(5.0 * math.sin(f), 4.0 * math.cos(f))
    if r > .85:
        d = rough_stone(.6, .45, round(Rb.uniform(.3, .6), 2), seed=600 + j, n=3.0, sink=.2, flat_top=False, sides=8, rough=.12, at=[P(x, z, 0, yaw)])
        blue_stone(f"bluestone h{j}", d, "a bluestone of the horseshoe, broken to a stump"); continue
    h = 2.4 - 1.1 * (abs(phi) / 100) ** 1.3 + Rb.uniform(-.15, .15)
    d = dressed_upright(Rb.uniform(.5, .62), Rb.uniform(.4, .5), round(h, 2), seed=600 + j, n=Rb.uniform(3.2, 4.2), taper=Rb.uniform(.6, .74),
                        sink=.45, rough=.05, sides=10, swell=.03, inner_flat=False, at=[P(x, z, 0, yaw)])
    blue_stone(f"bluestone h{j}", d, "a bluestone of the inner horseshoe: a slender dressed pillar, taller toward the apex (dolerite)")
add("bluestones fallen", {**lying_stone(2.0, .75, .45, seed=399, sides=10), "at": fallen_blue}, about="fallen bluestones")
BLUE.append("bluestones fallen")

# ---------------------------------------------------------------- the outliers (OSM places)
def placed(i):
    cx, cz, w, l, yaw = min_rect([osm_pt(p) for p in feat(i).outer]); return cx, cz, w, l, yaw
sx, sz, sw, sl, syaw = placed(133262443)                       # the Slaughter Stone
if sl > sw: sw, sl, syaw = sl, sw, syaw + math.pi / 2
d, stop = fallen_block(4.9, 2.1, .75, seed=95, sink=.35, rough=.1, n=3.4, at=[P(sx, sz, 0, syaw)])
add("slaughter stone", d, about="the SLAUGHTER STONE (95), a fallen portal sarsen in the entrance causeway, its hollows holding rain, rust-stained (OSM place)")
SARSEN.append("slaughter stone")
DARK.append(("slaughter stone hollows", mortise_places(sx, sz, syaw, stop, (-1.2, .4, 1.6)), .26))
hx, hz = osm_pt(feat(133262440).centre)                        # the Heel Stone
add("heel stone", {**boulder_stone(2.5, 2.1, 5.0, seed=96, n=2.5, sink=.9, rough=.1, sides=16),
                   "at": [P(hx, hz)], "lean": {"deg": 27, "toward": [r4(-hx / math.hypot(hx, hz)), r4(-hz / math.hypot(hx, hz))], "at": [0, 0, 0], "each": True}},
    about="the HEEL STONE (96): an unshaped sarsen boulder 4.7 m over the ground, leaning ~27 degrees toward the circle; the midsummer sun rises beside it (OSM place)")
SARSEN.append("heel stone")
add("heel stone ditch", {"type": "prism", "plan": {"points": ring_band(4.6, 5.8, n=36, cx=hx, cz=hz)[0]}, "height": .025, "walked": True, "at": [P(0, 0, .0)]},
    about="the little ring ditch round the Heel Stone, a darker ring in the grass")
# (ring_band without gaps gives sectors of 80 degrees at most: the rest)
for k, pl in enumerate(ring_band(4.6, 5.8, n=36, cx=hx, cz=hz)[1:]):
    add(f"heel stone ditch {k + 2}", {"type": "prism", "plan": {"points": pl}, "height": .025, "walked": True, "at": [P(0, 0, 0)]})
x97, z97 = osm_pt(feat(4755267123).outer[0])
CHALK.append(("stone hole 97", [P(x97, z97, 0)], .45))
x91, z91, w91, l91, y91 = placed(377365047)
add("station stone 91", lying_stone(2.7, 1.2, .6, seed=91, at=[P(x91, z91, 0, y91 if w91 >= l91 else y91 + math.pi / 2)]),
    about="station stone 91, fallen (the east corner of the station rectangle; OSM place)")
x93, z93 = osm_pt(feat(377367000).centre)
add("station stone 93", rough_stone(1.2, .8, 1.25, seed=93, n=2.8, flat_top=False, rough=.1, at=[P(x93, z93, 0, yaw_uv(1, .2))]),
    about="station stone 93, standing, low (the west corner of the station rectangle; OSM place)")
SARSEN += ["station stone 91", "station stone 93"]
# the North and South "barrows" (ring ditches with a faint mound), the markers of station stones 92 and 94 on them
for nm, mid, ring_id in (("north barrow", 4755267122, 377362114), ("south barrow", 4755267121, 377362104)):
    mx, mz = osm_pt(feat(mid).outer[0])
    ring = earthwork_ring(5.6, 2.6, .28, n=12, cx=mx, cz=mz, sides=4)
    add(nm, {**ring, "walked": True}, about=f"the {nm.split()[0]} 'barrow': the low ring bank round a station stone's place (OSM ring ditch)")
    CHALK.append((f"station {92 if 'north' in nm else 94} marker", [P(mx, mz, 0)], .4))

# ---------------------------------------------------------------- the henge: bank, ditch, the Aubrey holes, the avenue
DITCH_GAPS = [(36.0, 57.0), (167.0, 176.0)]                      # (OSM: the NE entrance's causeway, the small S one)
BANK_GAPS = [(30.0, 64.0), (165.0, 178.0)]
add("bank", {**earthwork_ring(47.0, 7.0, .55, BANK_GAPS, n=60, sides=6), "walked": True},
    about="the HENGE BANK inside the ditch, ~95 m across at its crest: worn down to a gentle rise half a metre high")
for k, pl in enumerate(ring_band(50.2, 55.4, DITCH_GAPS, n=180)):
    add(f"ditch {k + 1}", {"type": "prism", "plan": {"points": pl}, "height": .03, "walked": True, "at": [P(0, 0, 0)]},
        about="the DITCH round it (OSM centre line, r 52.8), silted to a shallow dip: a band of rougher, darker grass" if k == 0 else None)
DITCH = [f"ditch {k + 1}" for k in range(len(ring_band(50.2, 55.4, DITCH_GAPS, n=180)))]
add("counterscarp", {**earthwork_ring(58.4, 4.0, .18, DITCH_GAPS, n=48, sides=4), "walked": True},
    about="the faint counterscarp bank outside the ditch")
aub = []
for k in range(56):                                            # the Aubrey holes: those dug in the 1920s (1-32, from the entrance clockwise) marked
    b = 55.0 + k * 360 / 56
    if k < 32: aub.append(P(*bearing_pt(b, 43.3)))
CHALK.append(("aubrey holes", aub, .55))
# the AVENUE: two low banks 12 m apart from the entrance north-east, a ditch outside each (OSM: ~22 m between the ditches)
for s in (-1, 1):
    side = "south" if s > 0 else "north"
    for nm, off, wd, ht in ((f"avenue bank {side}", 7.2, 3.6, .35), (f"avenue ditch {side}", 10.6, 2.4, 0)):
        u0, u1 = 57.0, 107.0
        x, z = W((u0 + u1) / 2, s * off)
        if ht:
            add(nm, {"type": "loft", "axis": "x", "half": True, "hill": True, "sides": 6, "walked": True,
                     "sections": [{"s": r4(-(u1 - u0) / 2), "a": wd / 2, "b": ht * .6}, {"s": r4(-(u1 - u0) / 2 + 4), "a": wd / 2, "b": ht},
                                  {"s": r4((u1 - u0) / 2), "a": wd / 2, "b": ht}], "at": [P(x, z, 0, yaw_uv(1, 0))]},
                about="the AVENUE's low banks, 12 m apart, running north-east from the entrance past the Heel Stone toward the Avon" if s < 0 else None)
        else:
            add(nm, {"type": "box", "width": r4(u1 - u0), "length": wd, "height": .03, "walked": True, "at": [P(x, z, 0, yaw_uv(1, 0))]},
                about="the Avenue's ditches outside its banks, silted: darker bands" if s < 0 else None)
            DITCH.append(nm)

# ---------------------------------------------------------------- the visitor paths (OSM)
def clip_r(pts, R):
    out = []
    for a, b in zip(pts, pts[1:]):
        ra, rb = math.hypot(*a), math.hypot(*b)
        if ra > R and rb > R: continue
        if ra > R: t = (ra - R) / (ra - rb); a = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        if rb > R: t = (R - ra) / (rb - ra); b = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        if not out: out.append(a)
        out.append(b)
    return out
PATHS = [(372234185, 3.0, "paved", "the PAVED VISITOR PATH: in from the north over the bank and round the stones on the west, inside the henge"),
         (23721310, 3.0, "paved", "the path along the line of the old A344, north of the henge, to the Heel Stone"),
         (372234190, 3.0, "paved", None),
         (406482592, 3.6, "grass", "the MOWN GRASS PATH round the outside of the bank, south and east, back to the Heel Stone")]
PAVED, GRASSP = [], []
for i, wdt, kind, about in PATHS:
    pts = clip_r(osm_line(i), R_TURF - 3)
    if len(pts) < 2: continue
    nm = f"path {kind} {len(PAVED if kind == 'paved' else GRASSP) + 1}"
    add(nm, {"type": "prism", "plan": {"points": strip_plan(pts, wdt)}, "height": .04, "walked": True, "at": [P(0, 0, 0)]}, about=about)
    (PAVED if kind == "paved" else GRASSP).append(nm)

# chalk discs and dark hollows
for nm, at_, r in CHALK:
    add(nm, {"type": "prism", "plan": {"sides": 8, "radius": r}, "height": .035, "flatRoof": True, "walked": True, "at": at_},
        about={"aubrey holes": "the AUBREY HOLES: 56 pits round the inside of the bank, the 32 dug in the 1920s marked with white discs (OSM ring, r 43)"}.get(nm, "a white marker disc in the turf: " + nm))
for nm, at_, r in DARK:
    add(nm, {**mortise_part(r), "at": at_}, about="the hollows in the stone's upper face: " + ("the mortises the uprights' tenons fitted into" if "mortise" in nm else "weathered basins, rain-filled, iron-stained"))
# the turf the whole henge lies in
add("turf", {"type": "prism", "plan": {"sides": 72, "radius": R_TURF}, "height": .02, "flatRoof": True, "at": [P(0, 0, -.01)], "walked": True},
    about="the chalk downland's turf inside and round the henge")
D.first(["turf"])

ABOUT = ("STONEHENGE (Salisbury Plain, Wiltshire) AS IT STANDS TODAY, the ruin of the sarsen monument of c. 2500 BC in its henge of c. 3000 BC "
         "(x east, z south; the axis to the midsummer sunrise at 50 degrees): the SARSEN CIRCLE (30 m across) -- 17 of its 30 uprights standing, "
         "six lintels dressed to its curve still on them (the run 130-101-102 over the entrance, 105 and 107, 122), tenons bare on the heads that "
         "lost theirs, the rest fallen, stumps or gone, two fallen lintels with their mortises up; the HORSESHOE of five TRILITHONS inside it, open "
         "to the north-east, rising to the Great Trilithon's lone upright 56 at the apex (6.7 m, its tenon bare), its partner 55 broken in two "
         "across the Altar Stone, its lintel 156 on its edge across the Altar Stone's west end, 59 and 160 down; the BLUESTONE circle and horseshoe of smaller blue-grey "
         "pillars, slabs, stumps and leaners; the Slaughter Stone in the entrance, the leaning HEEL STONE 78 m out on the Avenue in its ring "
         "ditch, Station Stones 91 and 93 and the markers of 92 and 94 on their ring 'barrows'; the low bank, silted ditch and counterscarp of "
         "the henge (110 m), the Aubrey holes' white discs, the Avenue's banks and ditches; the visitor paths (paved inside on the west, mown "
         "grass round the outside). Henge, outliers and paths on OpenStreetMap " + ATTRIBUTION + "; the stones from the published plan "
         "(Petrie's numbers). (code/tools/archgen/stonehenge.py, megalith.py)")
D.write("assets/architecture/stonehenge.json", name="Stonehenge", about=ABOUT, params={"detail": 4}, era="-3000--1600", region="Britain")

LICHEN_YG = [n for i, n in enumerate(SARSEN) if i % 4 == 1]          # (a quarter of the sarsens: yellow-green lichen, at low weight)
BANKS = ["turf", "bank", "counterscarp", "north barrow", "south barrow"] + [n for n in D.parts if n.startswith("avenue bank")]
rules = [
    {"parts": BANKS, "pattern": "materials/grass", "palette": "lawn", "_about": "the downland turf"},
    {"parts": DITCH + [n for n in D.parts if n.startswith("heel stone ditch")], "pattern": "materials/grass", "palette": "cloud-forest", "scale": .7,
     "_about": "the ditches' rougher, tussocky grass"},
    {"parts": GRASSP, "pattern": "materials/grass", "palette": "carcassonne-grass", "scale": 1.4, "_about": "the mown grass path, worn paler"},
    {"parts": PAVED, "color": "#aaa391", "accent": "#958f7f", "pat": "plaster", "_about": "the visitor path's buff resin-bound gravel"},
    {"parts": [n for n, _, _ in CHALK], "color": "#ebe8de", "accent": "#d6d2c4", "pat": "plaster", "_about": "the white marker discs (Aubrey holes, station stones 92 and 94, stone hole 97)"},
    {"parts": [n for n, _, _ in DARK] + DARK_NAMES, "color": "#4f4a40", "accent": "#3e3a32", "pat": "plaster", "_about": "the mortise hollows and weathered basins, shadowed and damp"},
    {"parts": BLUE, "pattern": "stone/sarsen", "palette": ["#7f898c", "#646d6f", "#a3abab", "#4c5456"], "scale": 0.6, "_about": "the bluestones: spotted dolerite, a weathered blue-grey"},
    {"parts": RHYO, "pattern": "stone/sarsen", "palette": ["#8c8983", "#706d68", "#aaa69d", "#55534f"], "scale": 0.6, "_about": "the rhyolites and tuffs among the bluestones: a warmer grey"},
    {"parts": ["altar stone"], "pattern": "stone/sarsen", "palette": "bluestone", "scale": 0.8, "_about": "the Altar Stone: a greenish-grey Welsh sandstone"},
    {"parts": ["lintel 156 mortise depths"], "color": "#2f2b25", "accent": "#26231e", "pat": "plaster", "_about": "the mortises' depths, in shadow"},
    {"parts": LICHEN_YG, "pattern": "stone/sarsen", "palette": ["#aba595", "#7c766a", "#b8b48a", "#5c574d"], "_about": "sarsen with yellow-green lichen (a few stones): the pale crusts' tone moved to yellow-green"},
    {"parts": [n for n in SARSEN if n not in LICHEN_YG], "pattern": "stone/sarsen", "palette": ["#aba595", "#7c766a", "#d2d1b6", "#5c574d"], "_about": "sarsen: a grey silcrete, weathered pale, lichen-flecked (white crusts)"}]
fin = {"name": "Stonehenge", "building": "architecture/stonehenge",
       "_about": "Stonehenge today (written by code/tools/archgen/stonehenge.py): grey weathered sarsens, blue-grey bluestones, in the downland turf; white discs over the Aubrey holes; the visitor paths.",
       "stone": {"color": "#a29c8e", "accent": "#8a8478", "pat": "ashlar"}, "rules": rules}
write_json("assets/finishes/stonehenge.json", fin)
changed = index_add(("Architecture", "architecture/stonehenge"), ("Finishes", "finishes/stonehenge"))
print("stonehenge: parts", len(D.parts), "index", "added" if changed else "unchanged")
