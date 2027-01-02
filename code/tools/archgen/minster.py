"""minster.py -- WHAT THE TABLES OF GOTHIC CHURCHES SHARE (2027-01-01): english_cathedrals.py, french_cathedrals.py. Over notre_dame.py's `gothic`, a church told by
the heights one reads in a book (the vault, the arcade) instead of by springings; and the ends such churches have.

    P = fit(vault=17.5, arcade=9.0, bays=20, ...)      the springings found from the heights asked for; any key of gothic()'s
    levels(P)                                         the heights that come of it (code/js/arch/gothic.js basilicaLevels)
    run(ALL, script)                                  a table {key: (name, P, more, finish, about)} written out; finish may hold `rules` of its own"""
import json, math, os, sys
from kit import ROOT, at, r4
from notre_dame import gothic, NOTRE_DAME
import cathedrals as C
from cathedrals import Front, PT, rose, lancets, jambs, kings
from cathedrals_more import zcross, octagon, pins
from cathedrals_gothic import win, ring, enc, flat, spire, crossing_tower, east_end
from close import cloister, chapter_house
from meshkit import Mesh
from arches import newel
from greatchurch import onto
from grounds import Ground, STONES, measure, ribbon
import church
Q = math.pi / 2; SEMI = {"profile": "semicircular"}


def levels(P):
    """the building's heights: gothic.js basilicaLevels, with the part's own defaults (assemble.js basilicaOf)"""
    t, tA, nA = P["pierT"], P["aisleT"], P.get("aisles", 2); rs = P["shaft"]; rc = max(P["pierR"], t / 2 + .05); ha = rc + rs * .9; a = (P["naveW"] + t) / 2; w = (P["aisleW"] + (t + tA) / 2) / nA; tan = lambda d: math.tan(math.radians(d))
    span = P["bayLen"] - 2 * ha; half = a - t / 2; rise = P.get("vaultRise", half * math.sqrt(3) * .9)
    if P.get("hall"): crown = P["spring"] + rise; wall = crown + .8 + P.get("eaveRise", 0); return dict(arcade=P["spring"], eave=wall, ridgeA=wall, sill=wall, crown=crown, wall=wall, ridge=wall + (a + nA * w + tA / 2 + .5) * tan(P["roofPitch"]))
    arcade = P["spring"] + P.get("arcadeRise", span / 2 * math.sqrt(3)); eave = arcade + 1.15; ra = eave + (nA * w + tA / 2 + .5 - t / 2) * tan(P.get("aislePitch", 18)); sill = ra + .5; crown = sill + P["clerSpring"] + rise; wall = crown + .8
    return dict(arcade=arcade, eave=eave, ridgeA=ra, sill=sill, crown=crown, wall=wall, ridge=wall + (a + t / 2 + .5) * tan(P["roofPitch"]))


def fit(vault, arcade=None, **k):
    """a church's numbers for gothic(): `vault` its keystones' height, `arcade` its arches' crowns'"""
    P = {**NOTRE_DAME, "aisles": 1, "flyerStages": 1, "pierR": .85, "towerBays": 1, "pinnacleKinds": [{"h": 1.8, "s": 2.6, "gablets": .5, "crockets": 2}], **k}
    P["vaultY"] = r4(vault + .1); ha = max(P["pierR"], P["pierT"] / 2 + .05) + P["shaft"] * .9
    if P.get("hall"): P["spring"] = r4(vault - P.get("vaultRise", P["naveW"] / 2 * math.sqrt(3) * .9))
    else:
        P["spring"] = r4(arcade - P.get("arcadeRise", (P["bayLen"] - 2 * ha) / 2 * math.sqrt(3))); P["clerSpring"] = 0; c = vault - levels(P)["crown"]
        if c < 1.0: P["vaultRise"] = r4(P.get("vaultRise", P["naveW"] / 2 * math.sqrt(3) * .9) - (1.0 - c)); c = 1.0
        P["clerSpring"] = r4(c)
    L = levels(P); P.setdefault("arcadeH", r4(L["arcade"])); P["arcadeH"] = r4(min(P["arcadeH"], L["arcade"])) if k.get("arcadeH") is None else k["arcadeH"]; P["clearH"] = r4(L["crown"] - 4); return P


def flatfront(P, door, window, low=None):
    """the front of a church without west towers: the nave's own end, a door and a great window over it (heights from the ground); `low` where the storeys part"""
    V = levels(P); body = P["naveW"] + 2 * P["pierT"] + 2 * P["aisleW"] + 2 * P["aisleT"]; w = P["naveW"] + 2 * P["pierT"]; low = low or r4((door["springing"] + door["width"] * .87 + window["sill"]) / 2)
    P.update(westTowers=False, towerBays=0, towerW=1.0, towerH=0.0, frontH=r4(V["wall"])); up = {**window, "sill": r4(window["sill"] - low), "springing": r4(window["springing"] - low)}
    P["front"] = {"h": [low, r4(V["wall"] - low)], "sidePortal": [0, 0], "towerOut": r4((w + 3 - body) / 2), "wall": [{"h": low, "openings": [door]}, {"openings": [up]}]}; return P


def end_wall(add, P, s, aisle=(), buttress=True, about=None, gable=None, nm=None, door=None):
    """a flat end of the church, its aisles' ends with it: s 1 the west (beside a flatfront: the nave's end is the front itself), -1 the east, where the nave's high windows are the
    vaulted skeleton's own (`eastWindow`) and there is only the wall under them, `door` in it; `aisle` the openings of the aisles' ends; `gable` the height of the nave's"""
    V = levels(P); L = P["bays"] * P["bayLen"] / 2; t = P["pierT"] if s < 0 else 2.0; xi = P["naveW"] / 2 + P["pierT"]; xo = xi + P["aisleW"] + P["aisleT"]; aw = xo - xi; nm = nm or ("west" if s > 0 else "east"); yaw = 0 if s > 0 else math.pi; z = L + 2.0 if s > 0 else -L - t / 2
    zb = z if s > 0 else z + t                                                # (a wall stands back from its placement; a screen behind it, whichever way it looks)
    if s < 0: add(f"{nm} wall", {"type": "wall", "width": r4(2 * xi), "height": r4(P["spring"] + .02), "thickness": t, "openings": [{**door, "at": r4(xi)}] if door else [], "at": [at(0, 0, z, yaw)], **({"_about": about} if about else {})})
    add(f"{nm} aisle walls", {"type": "wall", "width": r4(aw), "height": r4(V["eave"] - .02), "thickness": t, "openings": [{**o, "at": r4(aw / 2 + o["at"] - P["aisleT"] / 4)} for o in aisle], "at": [at(q * (xi + xo) / 2, 0, z, yaw) for q in (-1, 1)], **({"_about": about} if about and s > 0 else {})})
    if not P.get("hall"):
        for q, n in ((-1, "north"), (1, "south")): add(f"{nm} {n} aisle rake", {"type": "screen", "outline": [[r4(-xo), r4(V["eave"] - .04)], [r4(-xi), r4(V["eave"] - .04)], [r4(-xi), r4(V["ridgeA"] + .2)]] if q < 0 else [[r4(xi), r4(V["eave"] - .04)], [r4(xo), r4(V["eave"] - .04)], [r4(xi), r4(V["ridgeA"] + .2)]], "t": t, "at": [at(0, 0, zb)]})
    if s > 0: add(f"{nm} gable", {"type": "screen", "outline": [[r4(-xi), r4(V["wall"] - .05)], [r4(xi), r4(V["wall"] - .05)], [0, r4(gable or V["ridge"] + .6)]], "t": 1.4, "at": [at(0, 0, L + 2.95)]})
    if buttress:
        zn = L + 3.0 if s > 0 else z; h = V["sill"] + 3.0; pts = [(q * (xi - .75), zn + s * .9) for q in (-1, 1)]; add(f"{nm} buttresses", {"type": "box", "width": 1.5, "length": 1.9, "height": r4(h), "at": [at(x, 0, b) for x, b in pts]}); pins(add, f"{nm} pinnacles", 1.4, 2.4, 3.6, [(x, h - .02, b) for x, b in pts])
        pts = [(q * (xo - .75), z + s * .7) for q in (-1, 1)]; add(f"{nm} corner buttresses", {"type": "box", "width": 1.4, "length": 1.5, "height": r4(V["eave"] + 1.2), "at": [at(x, 0, b) for x, b in pts]}); pins(add, f"{nm} corner pinnacles", 1.3, 1.6, 2.6, [(x, V["eave"] + 1.18, b) for x, b in pts])


def fleche(add, A, H, cap, R=2.6, sink=2.5, about="the fleche over the crossing, timber under lead"):
    """cathedrals.fleche on a foot of its own"""
    add("fleche foot", {"type": "box", "width": r4(2.2 * R), "length": r4(2.2 * R), "height": .8, "atop": "church", "atopLevel": "ridge", "at": [[0, r4(-sink - .78), A["zCross"], 0]]}); C.fleche(add, A, H, cap, R, sink, about=about)


def sq_tower(add, nm, pts, w, y0, stages, *, t=1.3, pin=(1.5, 2.4, 3.6), about=None, door=None, courses=True, parapet=True, d=None, fill=None):
    """square towers from y0 up, `stages` [(height, openings)], a string course on each, parapet and pinnacles; `door` {face: [openings]} in the lowest; `fill` behind the openings: "louvres" of a bell storey or the "panels" of blind windows; returns their top"""
    y = y0; d = d or w; L_ = Mesh()
    for k, (h, ops) in enumerate(stages):
        add(f"{nm}{'' if not k else f' {k + 1}'}", {**enc(w, d, h, 0, y, 0, ops, t), "at": [at(x, r4(y), z) for x, z in pts], **({"faces": door, "interior": True} if door and not k else {}), **({"_about": about} if about and not k else {})}); y += h
        if courses: add(f"{nm} course {k + 1}", {**enc(w + .6, d + .6, .45, 0, 0, 0, [], .8), "at": [at(x, r4(y - .45), z) for x, z in pts]})
        if isinstance(ops, dict): c = int(ops["pattern"]); ops = [{**ops, "at": (i - (c - 1) / 2) * (ops["width"] + ops["gap"])} for i in range(c)]
        for o in ops if fill and not (door and not k) else ():
            a, b = y - h + o["sill"] - .1, y - h + o["springing"] + o["width"] * .9
            for x, z in pts:
                for q in range(4):
                    m = Mesh(); f = (w if q % 2 else d) / 2 - t * .6; n = round((b - a) / .62) if fill == "louvres" else 1; [m.box(o["at"], f, o["width"] + .3, .4, a + (b - a) * i / n, a + (b - a) * (i + (.5 if n > 1 else 1)) / n) for i in range(n)]; onto(L_, m, x, z, q * math.pi / 2)
    if L_.V: add(f"{nm} {fill}", L_.part())
    add(f"{nm} top", {**flat(w - .5, d - .5, 0, 0, 0), "at": [at(x, r4(y - .5), z) for x, z in pts]})
    if parapet: add(f"{nm} parapet", {**enc(w + .3, d + .3, 1.4, 0, 0, 0, [], .45), "at": [at(x, r4(y - .02), z) for x, z in pts]})
    if pin: pins(add, f"{nm} pinnacles", *pin, [(x + a * (w / 2 - .45), y, z + b * (d / 2 - .45)) for x, z in pts for a in (-1, 1) for b in (-1, 1)])
    return y


def arms2(add, P, z, h, w, reach, ops, about=None, nm="choir transept", pitch=50):
    """a lesser pair of transepts at z, `h` high, `w` broad, `reach` out from the aisles' walls"""
    b = P["naveW"] / 2 + P["pierT"] + P["aisleW"] + P["aisleT"]; x = b + reach / 2 - .25
    for s, n in ((-1, "north"), (1, "south")):
        add(f"{n} {nm}", {"type": "enclosure", "plan": {"rect": [r4(reach + .5), r4(w)]}, "thickness": 1.2, "height": r4(h), "openings": [], "faces": {"1" if s > 0 else "3": ops}, "at": [at(s * x, 0, z)], **({"_about": about} if s < 0 and about else {})})
        add(f"{n} {nm} roof", {"type": "roof", "form": "gable", "width": r4(w), "length": r4(reach + .5), "pitch": pitch, "overhang": .2, "at": [at(s * x, r4(h), z, Q)]})


def turrets(add, nm, pts, R, h, rise, about=None, y=0):
    """eight-sided stair turrets and their spirelets"""
    add(nm, {"type": "column", "radius": R, "height": r4(h), "sides": 8, "at": [at(x, y, z, math.pi / 8) for x, z in pts], **({"_about": about} if about else {})})
    m = Mesh(); m.lathe([(R + .22, h - .5), (R + .22, h), (.0, h + rise)], 8); add(f"{nm} caps", m.part(kind="roof", at=[at(x, y, z, math.pi / 8) for x, z in pts]))


def chapel(add, P, w, l, h, door=(2.2, 2.4), side=(), end=(), pitch=40, nm="Lady chapel", about=None, sides=None):
    """a lower chapel beyond the flat east end, entered from it; give the east wall the same door"""
    z = -P["bays"] * P["bayLen"] / 2 - P["pierT"] / 2 + .05; add(nm, {"type": "enclosure", "plan": {"rect": [r4(w), r4(l)]}, "thickness": 1.1, "height": r4(h), "openings": [], "interior": True, "faces": {"0": [win(door[0], 0, door[1], glass=False)], "1": list(side), "3": list(side), "2": list(end)}, "at": [at(0, 0, z - l / 2)], **({"_about": about} if about else {})})
    add(f"{nm} roof", {"type": "roof", "form": "gable", "width": r4(w), "length": r4(l), "pitch": pitch, "overhang": .2, "at": [at(0, r4(h), z - l / 2)]}); add(f"{nm} altar", {"type": "box", "width": 2.2, "length": .9, "height": 1.05, "at": [at(0, 0, z - l + 2.6)]})
    add(f"{nm} buttresses", {"type": "box", "width": 1.3, "length": 1.0, "height": r4(h - 1.0), "at": [at(q * (w / 2 + .6), 0, z - .6 - (l - 1.2) * k / max(1, round(l / 5))) for q in (-1, 1) for k in range(1, max(1, round(l / 5)) + 1)]})


W = lambda *c: list(c)
def fin(stone, inside=None, roof=("roofs/sheet metal", "lead"), glass="paris", webs=C.CREAM, ribs=C.RIB, **k): return dict(stone=stone, inside=inside or stone, webs=webs, ribs=ribs, roof=roof, glass=glass, **k)


mix = lambda c, k, to=255: "#" + "".join(f"{round(int(c[i:i + 2], 16) * (1 - k) + to * k):02x}" for i in (1, 3, 5))
DRESSED = ("course", "pinnacle", "parapet", "ledge", "rake", "lintel", "archivolt", "tympanum", "gablet", "canop", "plinth", "octagon", "buttress", "lace", "merlon", "ribs"); LEDGES = ("course", "parapet", "ledge", "rake", "rail", "plinth", "coping", "gable lace")


def loft_stair(add, P, A):
    """a winding wooden stair from the nave up to the organ's gallery over the west bay, where its parapet is left open"""
    R, gal = 1.5, P["arcadeH"] * .45; z = P["bays"] * P["bayLen"] / 2 - P["bayLen"] + .4; x = P["naveW"] / 2 - R - .35; w = 1.3; W = P["naveW"]; seats, rail = A["parts"]["seating"], A["parts"]["gallery parapet"]
    add("gallery stair", {**newel(R, .15, gal, 20, 270, 0), "at": [at(x, 0, z - R - .02, math.radians(270))], "_about": "the winding stair up to the organ"}); add("gallery stair's sill", {"type": "box", "width": 1.2, "length": .7, "height": .12, "walked": True, "at": [at(x, r4(gal - .09), z - .1)]})
    A["parts"]["organ"]["w"] = "min(naveW - 2, 6.6)"; a, b = x - w / 2, x + w / 2; rail.update(width=r4(a + W / 2), at=[[r4((a - W / 2) / 2), *rail["at"][0][1:]]]); add("gallery parapet's end", {**rail, "width": r4(W / 2 - b), "at": [[r4((b + W / 2) / 2), *rail["at"][0][1:]]]}); seats.update(d=f"{seats['d']} - 1.6", at=[[0, 0, f"{seats['at'][0][2]} - 0.8", *seats["at"][0][3:]]])
    st = A["parts"].get("choir stalls")
    if st: zs = sorted({a[2] for a in st["at"]}); st["at"] = [a for a in st["at"] if a[2] != zs[len(zs) // 2]]                       # (a gangway through the middle of each row)


def run(ALL, script):
    """every church of the table. f["ground"](S, P): what lies round it (grounds.py: the building is made once without, measured, and made again on its ground, its doors hung), f["spires"]: what covers them
    (pattern, palette) if not the walls' stone, f["dress"]: the palette of the dressed stone, a shade lighter than the walls unless given, f["foot"]: that of the walls' lowest courses, damp and
    worn, f["ledge"]: that of the string courses and copings, where the soot and the rain lie, f["carve"]: what is carved over its doors"""
    for k in sys.argv[1:] or ALL:
        name, P, more, f, about = ALL[k]; f = dict(f); own = f.pop("rules", ()); lay, spires, dress, foot, ledge, carve = (f.pop(q, None) for q in ("ground", "spires", "dress", "foot", "ledge", "carve")); path = os.path.join(ROOT, f"assets/architecture/{k}.json"); S = None
        if not os.path.exists(path): open(path, "w").write('{"name": "", "params": {}, "build": [], "parts": {}}')     # (church.finish reads the building that is there)
        make = lambda fn, g=None: gothic(k, name, f"{about} (code/tools/archgen/{script})", {**P, "front": dict(P["front"]), "pinnacleKinds": list(P["pinnacleKinds"])}, fleche=False, more=fn, ground=g)
        church.VAULTS[k] = (f["webs"], f["ribs"], f.get("floor", ("floors/flagstones", "limestone")))
        if lay:
            def built(add, P_, A):
                if more: more(add, P_, A)
                loft_stair(add, P, A)
            make(built); data = measure(k)
            def whole(add, P_, A):
                nonlocal S
                built(add, P_, A)
                S = Ground(k, name, add, data); S.gutter = True; n = len(A["build"]); lay(S, P_); b = A["build"]; i = next((i for i in range(n, len(b)) if "turf" in json.dumps(b[i])), n); b.insert(n, b.pop(i))      # (the grass before what stands on it)
            make(whole, lambda: S.base)
        for _ in range(1 if lay else 2):                                                           # (twice: its finish is told by the parts that are there)
            parts = json.load(open(path))["parts"]; tw = [n for n, d in parts.items() if "tower" in n and isinstance(d, dict) and d.get("type") == "enclosure"]   # (a tower out of the roof reads as indoors at its foot)
            caps = [n for n, d in parts.items() if isinstance(d, dict) and d.get("type") == "dome" and n.split()[-1] in ("cap", "roof", "roofs", "cupola", "dome")]; more_ = []
            if lay:
                own_ = {n for r in (*own, *S.looks) for n in r.get("parts", ())} | set(S.parts) | set(caps); dr = dress or [mix(c, .22) for c in f["stone"]]; sp = [n for n in parts if n.split()[-1].rstrip("s0123456789") in ("spire", "spirelet", "fleche") and n not in own_]
                fine = [n for n in parts if any(w in n for w in DRESSED) and n not in own_ and n not in sp and "floor" not in n] + [f"church/{n}" for n in ("buttresses", "pinnacles", "flyers", "tracery", "transept pinnacles", "transept buttresses")]
                wet = [n for n in parts if n not in own_ and n not in sp and not any(w in n for w in ("glass", "floor", "door", "altar", "bench", "seats", "ceiling", "vault", "garth", "lights", "roof"))] + [f"church/{n}" for n in ("aisle wall", "choir wall", "transept walls", "transept ends", "chapel walls", "buttresses", "transept buttresses")]; led = [n for n in fine if any(w in n for w in LEDGES)]
                lou = [n for n in parts if n.endswith("louvres")]; more_ = [*([{"parts": lou, "pattern": "timber/boards", "palette": "oak"}] if lou else []), *S.looks, S.ground, *([{"parts": wet, "side": "out", "surface": "wall", "below": 1.5, "pattern": "stone/ashlar", "palette": foot}] if foot else []), *([{"parts": led, "side": "out", "pattern": "stone/ashlar fine", "palette": ledge}] if ledge else []), *([{"parts": sp, "pattern": spires[0], "palette": spires[1]}] if spires and sp else []), {"parts": fine + ([] if spires else sp), "pattern": "stone/ashlar fine", "palette": dr, "side": "out"}]
            C.finish(k, name, f"{name} (code/tools/archgen/{script}): its stone, its roof, its glass.", **{**f, "extra": [*own, *more_, *([{"parts": tw, "surface": "wall", "pattern": "stone/ashlar", "palette": f["stone"]}] if tw else []), *([{"parts": caps, "surface": "roof", "pattern": f["roof"][0], "palette": f["roof"][1]}] if caps else []), *f.get("extra", ())]})
            if lay: S.doors or S.doorways(mix(f["stone"][0], .22), carve=carve); S.write_doors(); church.finish(k)
            else: make(more)
        print(k)


# ---- THE GROUNDS OF THREE COUNTRIES, each from a few words; a church's own things are added by its own function
def span(a, b, d, m=0): n = max(1, round((b - a - 2 * m) / d)); return [a + m + (b - a - 2 * m) * i / n for i in range(n + 1)]
def close_(S, P, *, w=34, e=26, n=24, s=24, stone=None, yews=(), graves=40, wall=True, west=9.0, kind="linden", walk="sand", own=None, gate=True, lay=True, trees=None, yard=None):
    """AN ENGLISH CLOSE: open lawns, flagged walks to the doors and round the church, old graves on the south side (or on the rectangles `yard`(S)), a precinct wall with its railed front; `trees`(S) [(name, species, height, [(x, z)...])...]:
    the close's own old trees, single or in groups, never all round it: a cathedral is seen from its lawn"""
    st = stone or STONES["sand"]; S.site(w, e, n, s, stone="grey"); z1, x0, x1 = S.z1, S.sx0, S.sx1; m = 4.2; S.pave("west court", [(-west, z1 - 3), (-west, z1 + 12), (west, z1 + 12), (west, z1 - 3)], "sand", about="the flagged court before the west door"); S.cut([(-west, z1 - 5), (-west, z1), (west, z1), (west, z1 - 5)])
    S.way("west walk", [(0, z1 + 11), (0, S.sz1 - .5)], 4.2, "sand", "floors/flagstones", about="the walk to the great door"); S.way("close walk", [(x0 + m, S.sz0 + m), (x1 - m, S.sz0 + m), (x1 - m, S.sz1 - 8.5), (x0 + m, S.sz1 - 8.5)], 2.6, walk, closed=True, about="the gravel walk round the close")
    if own: own(S)
    for d in (S.d["doors"] if lay else ()):                                                         # a walk from every side door
        q = lambda t: (d["x"] + d["dx"] * t * sg, d["z"] + d["dz"] * t * sg); sg = 1 if S.off(d["x"] + d["dx"] * 3, d["z"] + d["dz"] * 3) > S.off(d["x"] - d["dx"] * 3, d["z"] - d["dz"] * 3) else -1
        if S.off(*q(3)) > .6 and d["w"] > 1.2 and abs(d["dx"]) > .7: a = q(.5); S.way(f"door walk {len(S.cuts)}", [a, ((x1 - m) if d["dx"] * sg > 0 else x0 + m, a[1])], 2.0, walk)
    for nm, sp, h, L in trees(S) if trees else [("limes", kind, 13, [(x0 + 7, S.sz1 - 14), (x0 + 15, S.sz1 - 17), (x1 - 9, S.sz0 + 12)])]: S.trees(nm, sp, h, [p for p in L if S.free(*p, .3)])
    S.trees("yews", "yew", 7, list(yews))
    if graves: S.graves("graves", yard(S) if yard else [(S.x1 * .55, S.z0 + 4, x1 - m - 2, S.z1 + 6)], graves, about="old graves on the south side")
    if wall: S.wall("close wall", [[(-5.4 if gate else 0, S.sz1 - .5), (x0 + .5, S.sz1 - .5), (x0 + .5, S.sz0 + .5), (x1 - .5, S.sz0 + .5), (x1 - .5, S.sz1 - .5), (5.4 if gate else 0, S.sz1 - .5)]] if wall != "rails" else [[(x0 + .5, S.sz1 - .5), (x0 + .5, S.sz0 + .5), (x1 - .5, S.sz0 + .5), (x1 - .5, S.sz1 - .5)]], 2.2, .5, st, about="the wall of the close")
    if wall == "rails": S.railing("close railings", [[(-3.0, S.sz1 - .6), (x0 + .8, S.sz1 - .6)], [(3.0, S.sz1 - .6), (x1 - .8, S.sz1 - .6)]], about="the railings to the street")
    if gate and wall: M = Mesh(); [M.box(a, 0, 1.0, 1.0, -.02, 3.0).box(a, 0, 1.3, 1.3, 2.98, 3.25).lathe([(.1, 3.2), (.42, 3.55), (.34, 3.95), (.02, 4.2)], 12, a, 0) for a in ((-5.0, 5.0) if wall != "rails" else (-2.6, 2.6))]; S.put("gate piers", M.part(at=[at(0, 0, S.sz1 - .55)]), "the piers of the close's gate, standing open"); S.look(["gate piers"], pattern="stone/ashlar fine", palette=st)
    S.lamps([(a * 3.0, z, 0) for z in (S.z1 + 13, S.sz1 - 9 if w > 30 else S.sz1 - 4) for a in (-1, 1)]); S.benches([(a * (west + .9), S.z1 + 6, -a * Q) for a in (-1, 1)] + [(x1 - m - 2.0, z, -Q) for z in span(S.z0, S.z1, 24, 12)])
    S.turf()


def parvis(S, P, *, w=42, e=18, n=16, s=16, stone="sand", pat="floors/flagstones", trees="plane", green=True, fountain=None, rows=True, own=None, railing=True, chestnuts=True):
    """A FRENCH PARVIS: the paved square before the three doors, bands of another stone in it, two rows of planes, lamps and benches under them; gardens along the sides and round the choir behind railings"""
    S.site(w, e, n, s, stone="grey"); x0, x1, z1 = S.sx0, S.sx1, S.z1; S.pave("parvis", [(x0, z1 + .6), (x0, S.sz1), (x1, S.sz1), (x1, z1 + .6)], stone, pat, about="THE PARVIS, the paved square before the doors"); S.cut([(S.x0, z1 - 4), (S.x0, z1 + 1), (S.x1, z1 + 1), (S.x1, z1 - 4)]); hw = min(x1, -x0) - 7
    if own: own(S)
    setting_bands(S, "parvis bands", [[(x0 + .6, z), (x1 - .6, z)] for z in span(z1 + 1.2, S.sz1 - 1.0, 8)] + [[(x, z1 + 1.3), (x, S.sz1 - 1.2)] for x in (-hw + 5, hw - 5)])
    if rows: L = S.trees("planes", trees, 11, [(a * hw, z) for a in (-1, 1) for z in span(z1 + 8, S.sz1, 8, 2.5)], pits=1.7, about="two rows of planes along the square"); S.benches([(a * (hw - 1.8), z + 4, -a * Q) for a in (-1, 1) for z in span(z1 + 8, S.sz1 - 8, 16, 2.5)]); S.lamps([(a * (hw - 4), z, 0) for a in (-1, 1) for z in (z1 + 7, S.sz1 - 6)])
    if fountain: S.fountain("fountain", *fountain[:2], **fountain[2])
    if green:
        zb = z1 - 3
        S.way("garden walk", [(x0 + 3.4, zb + 3.4), (x0 + 3.4, S.sz0 + 3.6), (x1 - 3.4, S.sz0 + 3.6), (x1 - 3.4, zb + 3.4)], 2.4, "sand", about="the walk through the gardens round the choir")
        if railing: S.railing("garden railings", [[(x0 + .6, zb + 3.0), (x0 + .6, S.sz0 + .6), (x1 - .6, S.sz0 + .6), (x1 - .6, zb + 3.0)]], about="the railings of the bishop's garden")
        if chestnuts: S.trees("chestnuts", "chestnut", 10, [p for p in [(c, z) for c in (x0 + 7.2, x1 - 7.2) for z in span(S.sz0, zb, 12, 6)] + [(x, S.sz0 + 7.2) for x in span(x0, x1, 12, 10)] if S.free(*p, .5)], clear=3.0)
        S.turf()


def platz(S, P, *, w=34, e=16, n=18, s=18, stone="grey", pat="floors/sampietrini", trees="linden", fountain=None, green=(), own=None, rows=True):
    """A GERMAN DOMPLATZ: setts all round the church, bands of larger stone, lindens in rows at its sides, a fountain with its figure; `green` plots of grass [(x0, z0, x1, z1)...]"""
    S.site(w, e, n, s, stone=stone, pat=pat); x0, x1, z1 = S.sx0, S.sx1, S.z1; S.ground = {**S.ground, "scale": 1.0}
    if own: own(S)
    setting_bands(S, "square's bands", [[(x0 + .6, z), (x1 - .6, z)] for z in span(z1 + 2, S.sz1 - 1, 9)] + [[(a * 4.2, z1 + 2), (a * 4.2, S.sz1 - 1)] for a in (-1, 1)])
    if rows: S.trees("lindens", trees, 11, [(c, z) for c in (x0 + 4, x1 - 4) for z in span(S.sz0, S.sz1, 10, 5)], pits=1.7, about="lindens along the square"); S.benches([(c, z + 5, d) for c, d in ((x0 + 4, Q), (x1 - 4, -Q)) for z in span(S.sz0, S.sz1 - 10, 20, 5)])
    S.lamps([(a * 7.5, z, 0) for a in (-1, 1) for z in (z1 + 6, S.sz1 - 6)] + [(c, z, 0) for c in (x0 + 7.5, x1 - 7.5) for z in span(S.z0, S.z1, 26, 10)])
    if fountain: S.fountain("fountain", *fountain[:2], **fountain[2])
    for k, r in enumerate(green): x, z, X, Z = r; G_ = [(x, z), (x, Z), (X, Z), (X, z)]; M = Mesh(); M.rings([[(a, y, b) for a, b in G_] for y in (-.03, .1)]); S.put(f"green {k + 1}", M.part(at=[at(0, 0, 0)], walked=True)); S.look([f"green {k + 1}"], pattern="materials/grass", palette="lawn"); S.put(f"green kerb {k + 1}", ribbon([G_], .3, -.02, .16, closed=True).part(at=[at(0, 0, 0)])); S.look([f"green kerb {k + 1}"], pattern="stone/granite", palette=STONES["grey"])


def setting_bands(S, nm, ways, w=.45, stone="dark", y=.05):
    """lines of larger stone let into the paving"""
    S.put(nm, ribbon(ways, w, -.02, y).part(at=[at(0, 0, 0)], walked=True)); S.look([nm], surface="floor", pattern="stone/granite", palette=STONES[stone], moss=False)
