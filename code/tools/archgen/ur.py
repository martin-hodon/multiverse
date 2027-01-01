# THE GREAT ZIGGURAT OF UR (Tell el-Muqayyar, Dhi Qar, Iraq) AS IT STANDS TODAY -- Ur-Nammu's and Shulgi's ziggurat of
# the moon god Nanna (c. 2100 BC), excavated by Woolley (1922-34), its first stage's facade and the triple stair restored
# in baked brick in the late 1970s and 80s; the second stage a lower eroded remnant, the top stage gone to rubble; round
# it the excavated temenos as low walls on the bare plain of the tell.
#
# THE FRAME: the stair front (the north-east face) is +z; x along it (+x north-west); y up from the plain. Metres. The
#   corners point to the cardinal directions (the frame is OSM's turned 123.5 deg: north is toward +z +x).
# SOURCED: (c) OpenStreetMap contributors, ODbL 1.0 (code/tools/archgen/osm/ur.json) -- the ziggurat's traced outline (way
#   1060285722: 57.6 x 39.2 m over its buttresses, taken as the restored stage's HEAD line -- with Woolley's batter it
#   gives his 62.5 x 43 m at the foot), the BUTTRESSES' places and widths from its notches, the THREE STAIRS from the
#   mapped treads (the middle 5.3 m wide, its foot 30 m out; the side ones 4 m wide from the corners to the landing),
#   the Giparu (Egipar), the E-nun-mah, the Royal Cemetery and the other mapped ruins' outlines; Woolley, "Ur
#   Excavations V: The Ziggurat" (1939) and Wikipedia: the first stage ~11 m high, a mud-brick core in a 2.5 m skin of
#   baked brick in bitumen, battered walls slightly convex in plan and elevation (entasis), the weeper holes, a hundred
#   steps to each stair, the gatehouse where they meet, the second stage set back toward the south-west.
# ESTIMATED: the batter 2.2 m (1 in 5), the entasis (0.3 m in plan, power 0.85 in elevation), the weeper rows (2.6,
#   5.2, 7.8 m) and pitch, the second stage (34 x 22 m at its head, 4.2 m of walls now under its mound, the mound to ~8.5 m over the first stage), the rubble of the third stage, the
#   gatehouse's stubs; the temenos courts not in OSM -- the ziggurat terrace (Etemenniguru) with its ring of rooms, the
#   Nanna court before it, the Ehursag -- from Woolley's plans, as low walls.
#
# Writes assets/architecture/ur.json and assets/finishes/ur.json, adds both to assets/index.json under the lock.
#     python3 code/tools/archgen/ur.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add
from historicism import flight
from osmplan import Site, ATTRIBUTION
import mesopotamia as M

D = Doc()
# ---- the survey: the outline turned into the frame, centred on its box ---------------------------------------------
S = Site("ur", origin=(30.962813497732444, 46.10314923212439), yaw=123.5)
ZIG = S.find(name="زقورة أور")[0].outer
_xs, _zs = [p[0] for p in ZIG], [p[1] for p in ZIG]
CX, CZ = (min(_xs) + max(_xs)) / 2, (min(_zs) + max(_zs)) / 2
loc = lambda ring: [(r4(x - CX), r4(z - CZ)) for x, z in ring]
P = loc(ZIG)


def osm_spans(side, tol=0.4):
    """the buttresses of one face from the traced outline: its edges along the face lying out on its extreme line,
    merged into runs; and the recess line (the length-weighted middle of the edges set back behind them)"""
    nx, nz = M.SIDES[side]; segs = []
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]
        k = 1 if nz else 0
        if abs(q[k] - p[k]) > 0.25: continue
        off = (nz or nx) * (p[k] + q[k]) / 2; u = sorted((p[1 - k], q[1 - k]))
        if u[1] - u[0] > 0.2: segs.append((off, u))
    e = max(s[0] for s in segs)
    runs = []
    for off, (a, b) in sorted((s for s in segs if s[0] > e - tol), key=lambda s: s[1][0]):
        if runs and a - runs[-1][1] < 0.5: runs[-1][1] = max(runs[-1][1], b)
        else: runs.append([a, b])
    rec = [(off, u[1] - u[0]) for off, u in segs if e - 2.0 < off <= e - tol]
    recess = sum(o * L for o, L in rec) / sum(L for _, L in rec)
    return [(r4(a), r4(b)) for a, b in runs if b - a > 1.2], e, recess


SP = {s: osm_spans(s) for s in M.SIDES}
H1, BAT = 11.0, 2.2
HX = (SP["+x"][2] + SP["-x"][2]) / 2; HZ = (SP["+z"][2] + SP["-z"][2]) / 2     # the core's head: the recess lines
ST1 = M.Stage(r4(2 * HX), r4(2 * HZ), H1, BAT, bow=0.3, power=0.85)
PROJ = {s: r4(min(1.3, max(0.6, SP[s][1] - SP[s][2]))) for s in M.SIDES}

ST1.part(D, "stage 1", courses=[{"y": r4(H1 - .45), "h": .45, "out": .12, "profile": "band"}],
         about=f"THE FIRST STAGE as restored: its head {2 * HX:.1f} x {2 * HZ:.1f} m on the traced outline, its foot {2 * (HX + BAT):.1f} x "
               f"{2 * (HZ + BAT):.1f} m (62.5 x 43 m over the buttresses), 11 m high; the battered walls of baked brick in bitumen over the "
               "mud-brick core, bowed out a little in plan and swelling in elevation (the entasis Woolley measured)")
# the side stairs stand clear of the buttresses' feet; their surface hides the face's foot below it
SW, SIDE_X0, SIDE_X1 = 4.0, 28.9, 5.5
SIDE_Z = r4(HZ + BAT + PROJ["+z"] + 0.05 + SW / 2)       # (clear of the corner piers' feet: headroom on the lowest steps)
def stair_h(side, u0, u1):
    if side != "+z": return 0.0
    a = min(abs(u0), abs(u1)) if u0 * u1 > 0 else 0.0     # (the stair is highest at the span's inner end)
    return 0.0 if a >= SIDE_X0 else H1 if a < SIDE_X1 else H1 * (SIDE_X0 - a) / (SIDE_X0 - SIDE_X1)
spans = {s: SP[s][0] for s in M.SIDES}
for side in M.SIDES:
    ST1.buttresses(D, "buttresses", {side: spans[side]}, proj=PROJ[side], back=0.6,
                   about="the BUTTRESSES (shallow pilasters) up every face, leaning with the batter: their places and widths from the "
                         "traced outline's notches; the broad ones wrap the corners" if side == "+z" else None)
ST1.weepers(D, "weeper holes", spans, rows=(2.6, 5.2, 7.8), y0=stair_h, w=0.15, h=0.35, upright=True, depth=0.24,
            about="the WEEPER HOLES: slots through the baked-brick skin in rows across every recess, to drain the mud-brick core")

# ---- THE TRIPLE STAIR on the north-east face, a hundred steps each, meeting on the landing ------------------------------
MID_W, MID_FOOT = 5.3, 49.3
LZ1 = M.triple_stair(D, "stair", r4(HZ), H1, MID_W, MID_FOOT, SW, SIDE_Z, SIDE_X0, SIDE_X1, steps=100,
                     landing="the LANDING where the three stairs meet at the first stage's head, carried to the ground in brick",
                     about="THE TRIPLE STAIR, a hundred steps each: the MIDDLE flight straight out from the face (its foot 30 m out), the "
                           "two SIDE flights climbing along the face from its corners, all three meeting on the landing")
# ---- THE GATEHOUSE: only the stubs of its piers on the first stage, either side of the way on ------------------------
GZ0, GZ1 = r4(HZ - 5.6), r4(HZ - 0.4)
D.add("gatehouse stubs", {"type": "box", "width": 3.0, "length": r4(GZ1 - GZ0), "height": 1.7, "at": [[r4(s * 4.1), H1, r4((GZ0 + GZ1) / 2), 0] for s in (-1, 1)]},
      about="the GATEHOUSE where the stairs met: only the worn stubs of its two piers stand, the way on between them")

# ---- THE SECOND STAGE: its lower walls, set back toward the south-west; the third stage a mound of rubble --------------
H2, BAT2 = 4.2, 0.9
F2 = 6.5                                           # (its head's front line)
ST2 = M.Stage(34.0, 22.0, H2, BAT2, bow=0.15, power=0.9, segs=6, cz=r4(F2 - 11.0), y=H1)
ST2.part(D, "stage 2", about="THE SECOND STAGE: its lower walls of baked brick, eroded, set back toward the south-west on the first")
sp2 = {s: [(r4(u - 1.1), r4(u + 1.1)) for u in [ -ST2.length(s) / 2 + 2.6 + k * 5.8 for k in range(int((ST2.length(s) - 5.2) // 5.8) + 1)]] for s in M.SIDES}
ST2.buttresses(D, "buttresses 2", sp2, proj=0.5, back=0.4, top=0.6, about="its shallow buttresses, worn below its broken head")
n2 = round(H2 / .17); run2 = .3
D.add("upper stair", flight((0.0, r4(F2 + 0.1 + n2 * run2)), (0, -1), 5.0, H1, H1 + H2, run=run2, rise=.17,
                            _about="the flight on from the gatehouse up to the second stage"))
D.add("rubble", {"type": "loft", "axis": "x", "half": True, "hill": True, "sides": 12, "smooth": 2,
                 "sections": [{"s": -16.0, "a": 7.12, "b": 0.42}, {"s": -13.0, "u": .5, "a": 8.36, "a2": 8.2, "b": 1.96}, {"s": -8.0, "u": -.5, "a": 8.93, "a2": 9.0, "b": 3.36},
                              {"s": -3.0, "u": .4, "a": 8.55, "a2": 9.5, "b": 4.34}, {"s": 2.0, "u": -.3, "a": 9.03, "a2": 8.8, "b": 3.78},
                              {"s": 7.0, "u": .6, "a": 8.17, "a2": 9.3, "b": 4.06}, {"s": 12.0, "a": 8.46, "a2": 8.0, "b": 2.24}, {"s": 16.0, "a": 6.65, "b": 0.42}],
                 "at": [[0.0, r4(H1 + H2 - .05), r4(ST2.cz - .6), 0]], "walked": True},
      about="the eroded head of the second stage and the THIRD STAGE and its shrine, gone to a low mound of rubble and mud brick over it")

# ---- THE TEMENOS: low excavated walls on the plain ----------------------------------------------------------------------
def gapped(ring, w=3.0):
    """a closed outline as an open path with a gateway w wide in the middle of its longest edge"""
    n = len(ring); k = max(range(n), key=lambda i: math.dist(ring[i], ring[(i + 1) % n]))
    p, q = ring[k], ring[(k + 1) % n]; L = math.dist(p, q); t0, t1 = .5 - w / 2 / L, .5 + w / 2 / L
    lerp = lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    return [lerp(t1)] + [ring[(k + 1 + j) % n] for j in range(n)] + [lerp(t0)]
named = {}
for nm, key in (("gipar", "Egipar"), ("enunmah", "بناية إي – نون – ماخ"), ("cemetery", "المقبرة الملكية")):
    named[nm] = loc(S.find(name=key)[0].outer)
# the Giparu (OSM): its ring of rooms, the two halves (Ningal's temple; the high priestess's house) with a wall between
gp = named["gipar"]
G = M.rooms_ring(gp, 7.0, 6.0, gates=[(2, .3, 3.0), (0, .3, 3.0)], jitter=.7, seed=3)
lerp = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
d0, d1 = lerp(gp[0], gp[1], .5), lerp(gp[3], gp[2], .5)        # (the wall between the halves, a doorway through it)
G += [[d0, lerp(d0, d1, .44)], [lerp(d0, d1, .56), d1]]
# the E-nun-mah (OSM outline) and its mapped inner walls; the smaller mapped ruins; the Royal Cemetery's excavation
def doorway(line, w=1.2):
    """an open wall line split by a doorway w wide in the middle of its longest stretch"""
    k = max(range(len(line) - 1), key=lambda i: math.dist(line[i], line[i + 1])); p, q = line[k], line[k + 1]; L = math.dist(p, q)
    if L < w + 1.5: return [line]
    at = lambda t: (r4(p[0] + (q[0] - p[0]) * t), r4(p[1] + (q[1] - p[1]) * t))
    return [line[:k + 1] + [at(.5 - w / 2 / L)], [at(.5 + w / 2 / L)] + line[k + 1:]]
EN = [gapped(named["enunmah"])] + [seg for f in S.find(barrier="wall") if math.dist(f.centre, (-62, 105)) < 25 for seg in doorway(loc(f.outer))]
OTHER = []
for f in S.find(historic="ruins"):
    if f.id in (553036117, 553034300, 881928490): continue
    c = (f.centre[0] - CX, f.centre[1] - CZ)
    if math.hypot(*c) < 370 and f.area < 3000: OTHER.append(gapped(loc(f.outer)))
cm = named["cemetery"]
CEM = [gapped(cm, 5.0)]
# the ziggurat terrace (Etemenniguru): its wall with a ring of rooms on three sides, the gate before the stair (ESTIMATED)
TX0, TX1, TZ0, TZ1 = -46.0, 46.0, -48.0, 60.0
ET = M.rooms_ring([(TX0, TZ0), (TX1, TZ0), (TX1, TZ1), (TX0, TZ1)], 6.0, 6.5, gates=[(2, .5, 12.0), (3, .45, 3.0)], jitter=.6, seed=1)
ET = [p for p in ET if not (min(q[1] for q in p) > TZ1 - 6.5 and max(q[1] for q in p) > TZ1 - 6.5 and len(p) == 2)]   # (no rooms along the stair front)
# the great court of Nanna before it to the north-east (ESTIMATED), its gate on the stair's axis
NX0, NX1, NZ0, NZ1 = -34.0, 46.0, TZ1 + 1.8, 125.0     # (its own wall against the terrace's: the two read as one thick wall)
NA = M.rooms_ring([(NX0, NZ0), (NX1, NZ0), (NX1, NZ1), (NX0, NZ1)], 7.0, 6.5, gates=[(0, -NX0 / (NX1 - NX0), 12.0), (2, .5, 6.0), (1, .5, 3.0)], jitter=.7, seed=2)
# the Ehursag, Shulgi's palace, a square of rooms round a court south-east of the E-nun-mah (ESTIMATED)
EH = M.rooms_ring([(-166.0, 128.0), (-109.0, 128.0), (-109.0, 185.0), (-166.0, 185.0)], 8.0, 6.0, gates=[(1, .5, 4.0), (2, .5, 4.0)], jitter=.7, seed=4)
M.low_walls(D, "terrace walls", ET + NA, t=1.8, h=1.3, about="the ZIGGURAT TERRACE's wall and ring of rooms, and the great COURT OF NANNA before the stair, its rooms round it: excavated walls of mud brick")
M.low_walls(D, "gipar walls", G, t=1.6, h=1.5, about="the GIPARU (outline from OSM): the high priestess's house and Ningal's temple, rooms round two courts")
M.low_walls(D, "enunmah walls", EN, t=2.0, h=1.6, about="the E-NUN-MAH (OSM), the shrine of Nanna and Ningal by the terrace")
M.low_walls(D, "ehursag walls", EH, t=1.5, h=1.2, about="the EHURSAG, Shulgi's palace: rooms round a court, worn to the footings")
M.low_walls(D, "ruins walls", OTHER, t=1.2, h=0.9, about="the other excavated ruins mapped round the temenos (OSM)")
M.low_walls(D, "cemetery walls", CEM, t=1.6, h=1.4, about="the ROYAL CEMETERY's excavation (OSM outline) and the Ur III kings' mausolea by it, as low walls")
# the mausolea of Shulgi and Amar-Sin inside it: three brick blocks of vaulted tomb chambers, their vaults gone (ESTIMATED)
ccx, ccz = sum(p[0] for p in cm) / len(cm), sum(p[1] for p in cm) / len(cm)
D.add("mausolea", {"type": "box", "width": 14.0, "length": 9.0, "height": 2.4, "at": [[r4(ccx + dx), 0, r4(ccz + dz), 0.31] for dx, dz in ((-14, -4), (4, -8), (-2, 10))]},
      about="the Ur III MAUSOLEA (Shulgi's, Amar-Sin's): their brick bases, the vaulted chambers under them, the vaults gone")

# Woolley's SPOIL HEAPS: long low dumps of excavated earth on the plain round the digs (ESTIMATED places)
HEAPS = ((78.0, -20.0, 60.0, 14.0, 3.2, 0.4), (-215.0, -55.0, 70.0, 16.0, 3.6, -0.2), (40.0, 165.0, 50.0, 13.0, 2.6, 0.9))
for k, (x, z, L, A, B, yaw) in enumerate(HEAPS):
    secs = [{"s": r4(L * t), "a": r4(A * w), "a2": r4(A * w * (1.1 if j % 2 else .9)), "b": r4(B * h), "u": r4(1.5 * math.sin(3 * j + k))}
            for j, (t, w, h) in enumerate(((-.5, .5, .08), (-.32, .85, .6), (-.1, 1.0, .95), (.12, .95, 1.0), (.32, .8, .7), (.5, .45, .08)))]
    D.add(f"spoil heap {k + 1}", {"type": "loft", "axis": "x", "half": True, "hill": True, "sides": 10, "smooth": 2, "sections": secs,
                                  "at": [[x, 0, z, yaw]], "walked": True},
          about="Woolley's SPOIL HEAPS, long low dumps of the excavated earth on the plain" if k == 0 else None)
xs = [p[0] for g in (G, EN, OTHER, CEM, EH) for path in g for p in path] + [h[0] + e * h[2] / 2 for h in HEAPS for e in (-1, 1)]
zs = [p[1] for g in (G, EN, OTHER, CEM, EH) for path in g for p in path] + [h[1] + e * h[2] / 2 for h in HEAPS for e in (-1, 1)]
GX0, GX1, GZ0_, GZ1_ = min(xs) - 25, max(xs) + 25, min(zs) - 25, max(zs) + 25
D.add("ground", {"type": "prism", "plan": {"rect": [r4(GX1 - GX0), r4(GZ1_ - GZ0_)]}, "height": .02, "walked": True,
                 "at": [[r4((GX0 + GX1) / 2), -.01, r4((GZ0_ + GZ1_) / 2), 0]]},
      about="the bare plain of the tell, dust and potsherds")
D.first(["ground"])

ABOUT = ("THE GREAT ZIGGURAT OF UR (Iraq), Ur-Nammu's temple tower of Nanna (c. 2100 BC), AS IT STANDS TODAY: the first stage as restored "
         "(62.5 x 43 m at the foot over its buttresses, 11 m high, its corners to the cardinal points), its battered walls of baked brick "
         "in bitumen bowed gently out (entasis), ribbed with shallow buttresses and pierced by rows of weeper holes; on the north-east front "
         "the THREE STAIRS of a hundred steps -- one straight out from the middle, two climbing along the face from its corners -- meeting on "
         "the landing where the gatehouse stood (its stubs), a flight on to the eroded second stage, the third a mound of rubble. Round it on "
         "the plain the excavated temenos as low walls: the ziggurat terrace's ring of rooms, the court of Nanna, the E-nun-mah, the Giparu, "
         "the Ehursag, and the Royal Cemetery with the Ur III mausolea to the south-east. Plan: " + ATTRIBUTION + " (OpenStreetMap "
         "contributors); Woolley, Ur Excavations V. (code/tools/archgen/ur.py, mesopotamia.py)")
D.write("assets/architecture/ur.json", name="Ziggurat of Ur", about=ABOUT, params={"detail": 4}, era="-2100--2030", region="Mesopotamia",
        railing={"type": "stone", "height": 1.0}, _railing="the stairs' solid brick parapets, falling with them")

WALLS = ["terrace walls", "gipar walls", "enunmah walls", "ehursag walls", "ruins walls", "cemetery walls", "mausolea"]
rules = [
    {"parts": ["ground"], "pattern": "stone/sand", "palette": "dust", "_about": "the dusty plain of the tell"},
    {"parts": [n for n in D.parts if n.startswith("weeper holes")], "color": "#2a211a", "accent": "#1f1813", "_about": "the weeper holes' dark slots"},
    {"parts": ["rubble", "stage 2", "gatehouse stubs"] + [n for n in D.parts if n.startswith("buttresses 2")], "pattern": "stone/rubble", "palette": "ur-mudbrick", "scale": .8,
     "_about": "the unrestored upper stages and the gatehouse: darker, rougher crude mud brick in uneven courses"},
    {"parts": [n for n in D.parts if n.startswith("spoil heap")], "pattern": "stone/rock face", "palette": "mudbrick", "_about": "the spoil heaps' dumped earth"},
    {"parts": WALLS, "pattern": "stone/brick", "palette": "mudbrick", "scale": 1.3, "_about": "the excavated walls' worn mud brick"},
    {"surface": "floor", "pattern": "stone/brick", "palette": "ur-ochre", "scale": .8, "_about": "the terraces' and stairs' paving of Ur III bricks (~30 cm)"},
    {"parts": ["stage 1"], "pattern": "stone/brick", "palette": "ur-ochre-shade", "_about": "the recessed panels between the buttresses, a shade darker (in shadow from the buttresses)"},
    {"pattern": "stone/brick", "palette": "ur-ochre", "scale": 1.0, "_about": "the restored baked-brick casing, warm ochre; Ur-Nammu's bricks were near 30 cm"}]
fin = {"name": "Ziggurat of Ur", "building": "architecture/ur",
       "_about": "The Ziggurat of Ur today (written by code/tools/archgen/ur.py): warm ochre baked brick of the restored casing, its recesses a shade darker, dark weeper holes, the darker rough mud brick of the upper stages and the excavated walls, the dusty plain.",
       "stone": {"color": "#c69a5e", "accent": "#b2864c", "pat": "ashlar"}, "rules": rules}
write_json("assets/finishes/ur.json", fin)
changed = index_add(("Architecture", "architecture/ur"), ("Finishes", "finishes/ur"))
print("ur: parts", len(D.parts), "index", "added" if changed else "unchanged", "| spans", {s: len(v) for s, v in spans.items()}, "proj", PROJ, "head", round(2 * HX, 2), round(2 * HZ, 2))
