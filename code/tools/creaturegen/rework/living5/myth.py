# myth.py (2027-01-01) [qilin chimera naga kitsune sleipnir] -- beasts of the tales, each put together from the living ones it was
# dreamt of (l5lib.py): a deer, a lion with a goat and a snake, a cobra seven times, a fox with nine tails, a horse on eight legs
import copy
from l5lib import *
from deer import stag
SPECIES.clear()                            # (deer.py's own species are its own to write)


def add(d, *S): d["sculpt"]["shape"] += S


def turned(p, o, deg, f=1.0, to=None):
    """p about the point o: f as far from it, turned deg in the plane of x and y, o set down at `to`"""
    c, s = math.cos(math.radians(deg)) * f, math.sin(math.radians(deg)) * f; x, y = p[0] - o[0], p[1] - o[1]; t = to or o
    return [t[0] + x * c - y * s, t[1] + x * s + y * c, p[2] * f + (t[2] if len(t) > 2 else 0)]


def leaned(s, deg):
    if s.get("type", "ell") in ("ell", "box"): r = s.get("rot", [0, 0, 0]); s["rot"] = [r[0], r[1], r[2] + deg]
    if s.get("face"): s["face"] = turned(s["face"], [0, 0], deg)


def flame(id, x, y, z, L, deg, color="@flame", bone="body", lick=.35, r=.16, **kw):
    """a tongue of flame L long that streams `deg` up from straight back and curls at its point"""
    q = lambda u, v: [x - math.cos(math.radians(deg)) * u * L - math.sin(math.radians(deg)) * v * L, y + math.sin(math.radians(deg)) * u * L - math.cos(math.radians(deg)) * v * L]
    P = [[*q(0, 0), z, r * L], [*q(.3, lick * .45), z * 1.06, r * L * .85], [*q(.65, lick * .3), z * 1.12, r * L * .5], [*q(1, -lick * .35), z * 1.1, 0]]
    return horned(id, curve(P, 8), color, bone, bool(z), sides=7, **{"up": [0, 0, 1], **kw})


def plain(d):
    """the coat's patterns off: a smooth hide"""
    for s in shapes(d): s.pop("pat", None)


@sp("monsters/qilin", "monsters/pegasus")
def qilin():
    d = stag(); drop(d, "^fspot", "gland", "rumpPatch", "^dock$", "^tail$"); plain(d); d["monster"] = True; d["shy"] = 0; d["params"]["fallow"] = False; d["call"] = "deer"
    lift(d, -.08, -.08); grow(d, "chest", 1, 1.1, 1.15); grow(d, "barrel", 1, 1.08, 1.1); grow(d, "neck", 1, 1.25, 1.3); grow(d, "neckBase", 1, 1.1, 1.2); slimmer(d, ("fore", "hind"), 1.1, 1, 1.25); ear_fin(d, .8, .75, .7); carry(d, [.5, 1.02], 14, -8)
    for s in shapes(d):                    # (mail of scales over trunk, neck and thighs; the belly in gold plates)
        if s["color"] in ("@body", "@back", "@throat", "@upleg"): s["pat"] = "scales"
    d["sculpt"]["patScale"] = .06
    # the DRAGON'S HEAD: a broad square muzzle with a bulbed nose, knobbed brows, an open beard, two long feelers
    grow(d, "face", 1, 1.25, 1.35); grow(d, "muzzle", 1.15, 1.3, 1.7); grow(d, "jaw", 1.1, 1.25, 1.6); grow(d, "chin", 1.3, 1.5, 1.6); grow(d, "cranium", 1.05, 1.1, 1.2)
    c, m = shape(d, "cranium")["c"], shape(d, "muzzle")["c"]; n = shape(d, "nose"); n["r"] = [v * k for v, k in zip(n["r"], (1.5, 1.1, 1.5))]; move(d, "nose", .004, .022, 0); e = d["sculpt"]["eyes"]; e["r"] *= 1.35; E = e["at"]
    a = math.atan2(c[1] - m[1], m[0] - c[0]); at = lambda u, v, z: [c[0] + math.cos(a) * u + math.sin(a) * v, c[1] - math.sin(a) * u + math.cos(a) * v, z]; L = math.dist(c[:2], m[:2])
    add(d, {"id": "brow", "type": "ell", "bone": "head", "c": [E[0] - .002, E[1] + .032, E[2] * .92], "r": [.05, .018, .026], "rot": [0, 0, -12], "k": .012, "color": "@gold", "mirror": True}, {"id": "nostrils", "type": "sphere", "bone": "head", "c": at(L + .012, .04, .034), "r": .024, "k": .012, "color": "@head", "mirror": True})
    w = at(L - .03, -.005, .05); add(d, horned("feeler", curve([w + [.008], [w[0] + .06, w[1] + .05, .13, .007], [w[0] + .02, w[1] + .02, .22, .006], [w[0] - .1, w[1] - .1, .25, .004], [w[0] - .15, w[1] - .07, .28, 0]], 14), "@gold", sides=6))
    for i, (u, L1) in enumerate(((L * .2, .16), (L * .5, .15), (L * .78, .12))): p = at(u, -.085, .02); add(d, horned(f"beard{i}", curve([p + [.018], [p[0] - .01, p[1] - L1 * .5, .025, .013], [p[0] - .05, p[1] - L1, .02, 0]], 6), "@flame"))
    b = at(-.03, .075, .034); add(d, horned("horn", curve([b + [.022], [b[0] - .09, b[1] + .1, .05, .018], [b[0] - .2, b[1] + .16, .075, .012], [b[0] - .29, b[1] + .25, .08, 0]], 10), "@gold", pat="ridges"))
    # THE MANE and the FLAMES: tongues down the nape and spine, streaming from shoulder, elbow, haunch and hock; an ox's tail that ends in fire
    N = shape(d, "neck"); t = math.radians(N["rot"][2]); u, v = [math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]
    for i in range(7): s = .34 - .11 * i; x, y = N["c"][0] + u[0] * s + v[0] * .1, N["c"][1] + u[1] * s + v[1] * .1; add(d, flame(f"mane{i}", x, y, 0, .2 + .015 * (i % 2), 28 + 4 * i, bone="neck")); add(d, flame(f"maneS{i}", x - v[0] * .02, y - v[1] * .03, .045, .17, 12 + 4 * i, "@flame2", "neck"))
    for i in range(8): x = .28 - .155 * i; add(d, flame(f"ridge{i}", x, 1.14 - .02 * i + (.045 if i < 2 else 0), 0, .1, 32, "@gold"))
    for i, (x, y, z, L1, g, bone) in enumerate(((.3, 1.0, .2, .3, 38, "body"), (.3, .92, .2, .26, 14, "body"), (-.74, 1.02, .165, .32, 42, "body"), (-.78, .92, .17, .26, 16, "body"), (.3, .42, .15, .16, 40, "legFLl"), (-.74, .46, .16, .18, 40, "legHLl"))): add(d, flame(f"fire{i}", x, y, z, L1, g, "@flame2" if i % 2 else "@flame", bone, r=.12))
    T = [[-.98, 1.08, 0, .045], [-1.12, 1.12, 0, .036], [-1.2, 1.26, 0, .032], [-1.19, 1.42, 0, .03]]; d["tail"] = {"path": [p[:2] for p in T + [[-1.24, 1.6]]], "r1": .04, "r2": .03, "sway": 10, "speed": .6}
    add(d, {"id": "tail", "type": "sweep", "bones": ["tail", "tail1", "tail2"], "pts": curve(T, 12), "k": .03, "color": "@body", "pat": "scales"})
    for i, (g, L1) in enumerate(((60, .34), (86, .42), (112, .36), (35, .24), (140, .26))): add(d, flame(f"tailF{i}", -1.19, 1.4, 0, L1, g, "@flame2" if i % 2 else "@flame", "tail2", r=.13))
    recolor(d, body="#2f7a66", back="#25655a", upleg="#2f7a66", head="#3a8a72", ear="#2f7a66", throat="#c89a3c", belly="#d8ac4a", leg="#3a8a72", muzzle="#4a987c", chin="#d8ac4a", foot="#3a2a1c", nose="#8a3a2a", earIn="#d08a5a", eye="#f0c030", patch="#d8ac4a", gold="#d8a838", flame="#c8341e", flame2="#e88a24", tailc="#2f7a66", antler="#d8a838", tine="#d8a838")
    d["coats"] = [{"name": "jade"}, {"name": "jade"}, {"name": "golden", "body": "#c8922e", "back": "#b07a24", "upleg": "#c8922e", "head": "#d0a040", "leg": "#d0a040", "ear": "#c8922e", "muzzle": "#d8b058", "flame": "#a82818"}, {"name": "white", "body": "#dcdcd2", "back": "#c4ccc8", "upleg": "#dcdcd2", "head": "#e4e4da", "leg": "#e0e0d6", "ear": "#dcdcd2", "muzzle": "#ece8dc", "flame": "#3a6a9a", "flame2": "#7ab0d0"}]
    d["_coats"] = "COATS: jade, golden, white with blue fire (the five colours of the directions have one each)"
    d["_about"] = ("THE QILIN (kirin in Japan; 2027-01-01, " + BY + "): the gentlest of the four holy beasts of China, seen only when a wise ruler lives or a great teacher is born -- one came to the mother of Confucius; from the red deer's sculpt at 1.05 -- a DEER'S BODY in a mail of dragon's SCALES, a horse's round hooves, an OX'S TAIL, a DRAGON'S HEAD "
                   "with knobbed brows, feelers and swept horns, a mane like fire, and FLAMES streaming from its shoulders and haunches. It walks so lightly that it bends no blade of grass and treads on nothing alive. When a giraffe reached the Ming court in 1414 it was greeted as one. On robes, roofs and tombs from Han times on.")
    return resized(d, 1.05)


@sp("monsters/chimera", "monsters/manticore")
def chimera():
    d = load("mammals/lion"); [d.pop(k, None) for k in ("variants", "coats", "_coats", "_variants", "mount", "_about")]; d["sculpt"].pop("_about", None); d["monster"] = True; d["call"] = "lion"
    # THE SNAKE for a tail: reared in an S over the back, a viper's head at its end, looking about
    T = [[-.8, .95], [-1.02, .86], [-1.24, .98], [-1.28, 1.24], [-1.1, 1.42], [-1.06, 1.62], [-1.22, 1.74], [-1.42, 1.72]]; d["tail"] = {"path": T, "r1": .07, "r2": .045, "tuft": 0, "sway": 9, "speed": .5}; d["sculpt"]["keep"] = []
    S = curve([[*p, 0, r] for p, r in zip(T, (.085, .08, .078, .074, .068, .06, .052, .046))], 30); B = [f"tail{i or ''}" for i in range(6)]
    add(d, {"id": "serpent", "type": "sweep", "bones": B, "pts": S, "k": .03, "color": "@scale", "pat": "scales", "bands": [[(i + .35) / 11, (i + .75) / 11, "@scaleD"] for i in range(1, 11)]})
    x, y = T[-1]; hb = B[-1]; ell = lambda id, dx, dy, r, col, z=0, rot=14, **kw: {"id": id, "type": "ell", "bone": hb, "c": [x + dx, y + dy, z], "r": r, "rot": [0, 0, rot], "k": .03, "color": col, **kw}
    add(d, ell("sCran", -.05, .005, [.11, .056, .085], "@sHead", pat="scales"), ell("sSnout", -.15, -.022, [.075, .038, .055], "@sHead", pat="scales"), ell("sJaw", -.09, -.045, [.1, .02, .058], "@scaleB", k=.01), ell("sBrow", -.1, .032, [.045, .014, .02], "@scaleD", .05, mirror=True, k=.012),
        horned("sFang", [[x - .185, y - .045, .024, .007], [x - .188, y - .075, .024, .004], [x - .175, y - .1, .024, 0]], "@fang", hb), horned("sTongue", [[x - .2, y - .055, 0, .006], [x - .27, y - .07, .006, .004], [x - .32, y - .06, .024, 0]], "@sTongue", hb, sides=5))
    # THE GOAT, grown out of the back behind the mane: its own neck and head, turning on bones of their own
    g = load("mammals/goat"); J, H = [.4, .7], [.62, .87]; to = [-.12, 1.02]; f, deg = 1.6, 42; P = lambda p: turned(p, J, deg, f, to); h = P([*H, 0]); Q = lambda p: turned(p, H, -4, f * .95, h); hue = {"@body": "@goat", "@head": "@goat", "@throat": "@goatB", "@muzzle": "@goatB", "@chin": "@goatB", "@ear": "@goat", "@earIn": "@goatB", "@nose": "@black", "@beard": "@goatB", "@hornc": "@hornc"}
    for s in shapes(g):
        reg = region(s)
        if reg not in ("neck", "head") or s.get("when") in ("nanny", "kid"): continue
        s = map_shape(copy.deepcopy(s), Q if reg == "head" else P, f); leaned(s, -4 if reg == "head" else deg); s.pop("when", None); s.pop("pat", None)
        s["id"] = "g_" + s["id"]; s["bone"] = "goatHead" if reg == "head" else "goatNeck" if reg == "neck" else "body"; s["color"] = hue.get(s["color"] if isinstance(s["color"], str) else "", s["color"]); add(d, s)
    for i, k in (("g_neck", (1.15, .62, .68)), ("g_throat", (1, .6, .7))): grow(d, i, *k)
    drop(d, "g_hornB"); c = shape(d, "g_cranium")["c"]; b = [c[0] + .02, c[1] + .07, .035]
    add(d, {"id": "g_root", "type": "ell", "bone": "goatNeck", "c": [to[0], to[1] + .03, 0], "r": [.17, .1, .11], "k": .08, "color": "@goat"}, horned("g_horn", curve([b + [.032], [b[0] - .07, b[1] + .13, .055, .028], [b[0] - .2, b[1] + .2, .085, .02], [b[0] - .33, b[1] + .16, .11, 0]], 12), "@hornc", "goatHead", pat="ridges"))
    raw = lambda id, par, p, ax, dg, sp_, ph: {**({"at": p} if par == "body" else {}), "raw": {"id": id, "parent": par, "shape": "sphere", "size": {"r": .05}, "pos": p, "color": "@goat", "anim": {"axis": ax, "deg": dg, "speed": sp_, "phase": ph}}}
    d["extras"] = [raw("goatNeck", "body", to + [0], "z", 6, .15, 1.1), raw("goatHead", "goatNeck", [h[i] - to[i] for i in (0, 1)] + [0], "y", 18, .22, 2.3)]
    E = d["sculpt"]["eyes"]; q = g["sculpt"]["eyes"]; d["sculpt"]["eyes"] = [E, {**q, "at": Q(q["at"]), "from": Q(q["from"]), "r": q["r"] * f, "iris": "@gEye", "lid": "@black", "bone": "goatHead"}, {"at": [x - .115, y + .012, .052], "from": [x - .06, y, 0], "r": .014, "iris": "@sEye", "pupil": "slit", "lid": "@black", "sink": .45, "bone": hb}]
    d["sculpt"]["mesh"] = {"tris": [18000, 4800], "cell": .0231, "focus": {"head": 1.6, "goatHead": 2, hb: 2}}
    recolor(d, body="#b8843e", leg="#b07c3a", head="#bc8a44", maneF="#8a4a1c", mane="#5e2e14", maneD="#36190e", maneM="#6e3818", goat="#6e665c", goatB="#a89c88", hornc="#3a3028", gEye="#d8a028", scale="#4a6a3a", scaleB="#b8b070", scaleD="#26381e", sHead="#54743e", sEye="#e0a818", fang="#ece4d0", sTongue="#8a1a14", black="#14100e")
    d["_about"] = ("THE CHIMERA (2027-01-01, " + BY + "): the fire-breather of Lycia in Asia Minor, child of Typhon and Echidna, sister of Cerberus and the hydra: 'a LION before, a SERPENT behind, a GOAT in the middle' (Homer) -- from the lion's sculpt at his own size, a horned SHE-GOAT'S neck and head grown out of the back behind his mane and a living SNAKE reared up for a tail, "
                   "each of the three heads looking about for itself. Bellerophon killed it from the back of Pegasus with a lump of lead on his spear, which its own breath melted. The Etruscan bronze of Arezzo (about 400 BC) has it so; on Corinthian pots from 650 BC. On the mountain itself gas still burns from the rock.")
    return d


@sp("monsters/naga", "monsters/hydra")
def naga():
    d = load("others/cobra"); [d.pop(k, None) for k in ("variants", "coats", "_coats", "_variants", "_about")]; d["sculpt"].pop("_about", None); d["monster"] = True; d["params"].update(spect=True, mono=False)
    drop(d, "^tongueS$", "^fork[LR]$"); O = [.676, .165]; crown = [s for s in shapes(d) if s["id"] not in ("neck", "trunk") and s.get("type") != "dabs"]; eye = d["sculpt"]["eyes"]; d["sculpt"]["eyes"] = [eye]
    both = lambda s: [s] if not s.get("mirror") else [{k: v for k, v in s.items() if k != "mirror"}, {**map_shape(copy.deepcopy({k: v for k, v in s.items() if k != "mirror"}), lambda p: [p[0], p[1], -p[2]]), "id": s["id"] + "R"}]
    add(d, {"id": "gem", "type": "ell", "bone": "head", "c": [.752, .4125, 0], "r": [.0035, .0022, .0028], "k": 0, "color": "@gem"}); crown.append(shape(d, "gem"))
    # SIX MORE HEADS, three to a side, fanned about the throat: each smaller, lower and a little behind the last, so the hoods lap like scales
    for i, (deg, f) in enumerate(((24, .9), (47, .8), (69, .7))):
        for w in (1, -1):
            a = math.radians(deg * w); ca, sa = math.cos(a), math.sin(a); back = .011 * (i + 1) + (.0035 if w < 0 else 0)
            P = lambda p: [O[0] + (p[0] - O[0]) * f - back, O[1] + (p[1] - O[1]) * f * ca - p[2] * f * sa, (p[1] - O[1]) * f * sa + p[2] * f * ca]; V = lambda v: [v[0], v[1] * ca - v[2] * sa, v[1] * sa + v[2] * ca]
            for s0 in crown:
                for s in both(copy.deepcopy(s0)):
                    map_shape(s, P, f); s["id"] = f"h{i}{'LR'[w < 0]}_{s['id']}"; s["bone"] = "hood"
                    if s.get("type", "ell") == "ell": s["rot"] = [deg * w, *s.get("rot", [0, 0, 0])[1:]]
                    for k in ("face", "up"):
                        if s.get(k): s[k] = V(s[k])
                    add(d, s)
            add(d, {"id": f"h{i}{'LR'[w < 0]}_neck", "type": "sweep", "bones": ["hood"], "pts": [P([.677, .165 + .03 * j, 0]) + [.0165 * f] for j in range(0, 5)] + [P([.68, .33, 0]) + [.0155 * f], P([.69, .37, 0]) + [.0145 * f], P([.705, .393, 0]) + [.013 * f], P([.738, .405, 0]) + [.012 * f]], "k": .006, "color": "@body", "pat": "scales"})
            for z in (1, -1): d["sculpt"]["eyes"].append({**eye, "at": P([*eye["at"][:2], eye["at"][2] * z]), "from": P(eye["from"]), "r": eye["r"] * f, "bone": "hood", "mirror": False})
    for s in [x for x in shapes(d) if x["id"] == "neck" or x["id"].endswith("_neck")]:      # (the broad gold scales down the front of every throat)
        q = [p for p in s["pts"] if p[1] > .05]; add(d, {"id": s["id"] + "Front", "type": "tube", "op": "paint", "bones": s["bones"], "kc": .002, "color": "@belly", "pts": [[*(u[j] + (1, 0, 0)[j] * u[3] * .9 for j in range(3)), u[3] * .8] for u in q if u[0] < .7 or s["id"] != "neck"]})
    d["sculpt"]["mesh"] = {"cell": .004, "tris": [22000, 5000], "focus": {"head": 2}}
    recolor(d, body="#2f6a52", head="#35745a", belly="#d8b45a", chin="#e0c070", mark="#123226", spec="#d8a838", throat="#d8b45a", plate="#1c4434", eye="#d83a1e", gem="#c81e2e", tongue="#8a1a14")
    d["coats"] = [{"name": "emerald"}, {"name": "emerald"}, {"name": "golden", "body": "#b8862e", "head": "#c8963a", "mark": "#4a2a10", "spec": "#f0d890", "plate": "#7a5418", "belly": "#e8d090", "gem": "#1e6ac8"}, {"name": "stone blue", "body": "#4a6a84", "head": "#54748e", "mark": "#1a2c3c", "plate": "#2c4458", "belly": "#c8c8b0"}]
    d["_coats"] = "COATS: emerald, golden, stone blue"
    d["_about"] = ("THE NAGA (2027-01-01, " + BY + "): the serpent lord of waters and treasure in India and all Southeast Asia, guard of springs, rain and temple stairs; from the cobra's sculpt at 5.5 -- SEVEN hooded HEADS fanned from one throat, the middle one highest, each with a jewel on its brow (1, 3, 5, 7 or 9 in carvings: always odd), reared two metres over its "
                   "own coils. Mucalinda spread such a hood over the Buddha for seven days of storm; Vishnu sleeps on Shesha, who bears the worlds; at Angkor nagas as long as the causeway are its railings, pulled by gods and demons. Nagas also marry kings as women, and the Khmer count themselves their children.")
    return resized(d, 5.5)


@sp("monsters/kitsune", "monsters/phoenix")
def kitsune():
    d = base("mammals/fox"); drop(d, "^tail"); d["monster"] = True; d["shy"] = 4; slimmer(d, ("fore", "hind"), 1, 1, .92); ear_fin(d, 1, 1.12, 1)
    # THE NINE TAILS: a fan of plumes from one root, the middle ones standing highest
    R = [-.205, .315]; d["tail"] = {"path": [[-.2, .315], [-.3, .36], [-.38, .46], [-.42, .58], [-.43, .7]], "r1": .04, "r2": .03, "sway": 12, "speed": .5}
    for i in range(9):
        w = (i - 4) / 4; az, el = math.radians(62 * w), 68 - 46 * abs(w) + (5 if i % 2 else 0); P = []
        for j, (u, r) in enumerate(((0, .016), (.14, .03), (.32, .046), (.52, .053), (.72, .046), (.88, .028), (1, .005))):
            e = math.radians(el - 42 + 62 * u); P.append((u, r, e))
        x = y = 0; pts = []; L = .6 - .04 * abs(w)
        for j, (u, r, e) in enumerate(P):
            if j: du = (u - P[j - 1][0]) * L; x += math.cos(e) * du; y += math.sin(e) * du
            pts.append([R[0] - x * math.cos(az), R[1] + y, x * math.sin(az) + .012 * w, r])
        add(d, {"id": f"tail{i}", "type": "sweep", "bones": ["tail", "tail1", "tail2"], "pts": curve(pts, 14), "k": .012, "color": "@tail", "hair": .8, "bands": [[.72, 1, "@tip"]]})
    e = d["sculpt"]["eyes"]["at"]; add(d, {"id": "browMark", "type": "tube", "op": "paint", "bone": "head", "pts": [[e[0] + .006, e[1] + .012, .03, .004], [e[0] - .016, e[1] + .022, .032, .003]], "kc": .002, "color": "@rouge", "mirror": True}); add(d, paint("eyeMark", [e[0] + .008, e[1] - .002, e[2]], [.018, .006, .012], "@rouge", .002, "head", rot=[0, 0, -28], mirror=True))
    d["sculpt"]["mesh"] = {"tris": [13000, 3400], "focus": {"head": 2.5}}
    recolor(d, body="#eeeae0", saddle="#e6e0d2", head="#f2eee6", mask="#f2eee6", muzzleC="#ece6da", belly="#f6f3ec", chestc="#f8f5ee", throat="#f8f5ee", lip="#f8f5ee", ear="#e8e0d0", earIn="#e8b8a0", leg="#e8e2d6", foot="#dcd4c6", tail="#eeeae0", tip="#d8a040", nose="#2a1a18", lid="#8a1e18", muzzle="#f2eee6", eye="#d89a20", rouge="#c0281e")
    d["coats"] = [{"name": "white (of Inari)"}, {"name": "white (of Inari)"}, {"name": "golden red", "body": "#c8642a", "saddle": "#b05222", "head": "#cc6c30", "mask": "#d07a40", "muzzleC": "#d08048", "ear": "#3a2018", "leg": "#3a2218", "foot": "#2a1812", "tail": "#c8642a", "tip": "#f4eee2"}, {"name": "black", "body": "#2a2628", "saddle": "#1e1b1e", "head": "#302b2e", "mask": "#383236", "muzzleC": "#3a3438", "belly": "#4a4246", "chestc": "#4a4246", "throat": "#4a4246", "lip": "#5a5054", "ear": "#1a1718", "leg": "#1e1b1e", "foot": "#141214", "tail": "#2a2628", "tip": "#d8d0c8"}]
    d["_coats"] = "COATS: white, the messengers of Inari; golden red; black"
    d["_about"] = ("THE KITSUNE, the fox of Japanese tales with its NINE TAILS (2027-01-01, " + BY + "): a fox grows a new tail for every hundred years of wisdom, and with the ninth turns white or gold and hears and sees all that happens in the world; from the red fox's sculpt at 1.35 -- slender, big-eared, rouge about the eyes as the stone ones at the shrines of INARI wear it, its tails a fan of plumes. "
                   "It takes the shape of a beautiful woman, marries, and runs when a dog barks; Tamamo-no-Mae bewitched an emperor so. China had the nine-tailed fox first (huli jing, in Han tombs beside the Queen Mother of the West), Korea has the gumiho.")
    return resized(d, 1.35)


@sp("monsters/sleipnir", "monsters/pegasus")
def sleipnir():
    d = base("mammals/horse"); d["monster"] = True; d["call"] = "horse"; [d.pop(k, None) for k in ("young", "draft")]; d["mount"] = {"h": 2.45, "speed": 3}
    # the SECOND PAIRS of legs, inside the first: the fore ones behind the elbows, the hind ones before the stifles -- bones of their own,
    # walked by the rig like the others, half a step after them
    F, H = -.3, .33; R = [-.42, 1.24]; leg = lambda n, x, y, z, r, up, lo, i, side, foot, ph: [
        {"raw": {"id": f"leg{n}u2", "parent": "body", "shape": "capsule", "size": {"r": r, "r2": .068, "len": up}, "pos": [x, y, z], "pivot": [0, -up / 2, 0], "color": "@leg", "ik": {"leg": i, "upper": up, "lower": lo, "side": side, "foot": -1.155, "phase": ph}}},
        {"raw": {"id": f"leg{n}l2", "parent": f"leg{n}u2", "shape": "capsule", "size": {"r": .068, "r2": .042, "len": lo}, "pos": [0, -up, 0], "pivot": [0, -lo / 2, 0], "color": "@leg", "ik": {"leg": i, "follow": True}}},
        {"raw": {"id": f"foot{n}2", "parent": f"leg{n}l2", "shape": "capsule", "size": {"r": .044, "r2": .08, "len": .114}, "pos": [0, .042 - lo, 0], "pivot": [0, -.057, 0], "level": True, "color": "@foot"}}]
    d["extras"] = [x for w, s in ((1, "L"), (-1, "R")) for x in leg("F" + s, 1.04 + F, -.19, .2172 * w, .15, .502, .46686, 0 if w > 0 else 1, 1, -1.155, math.pi * .5) + leg("H" + s, -.2 + H, -.16, .1764 * w, .18, .56375, .456125, 2 if w > 0 else 3, -1, -1.155, math.pi * .5)]
    for s in [copy.deepcopy(s) for s in shapes(d)]:
        reg = region(s)
        if reg not in ("fore", "hind"): continue
        dx = F if reg == "fore" else H; map_shape(s, lambda p: [p[0] + dx, p[1], p[2] * .97]); s["id"] += "2"; s["bone"] += "2"; add(d, s)
    for id, x in (("scapula2", .25), ("haunch2", -.27)): add(d, {"id": id, "type": "ell", "c": [x, 1.14, .17], "r": [.14, .22, .1], "k": .09, "color": "@body", "mirror": True, "pat": "agouti"})
    d["params"].update(dapple=True); d["sculpt"]["mesh"] = {**d["sculpt"]["mesh"], "tris": [10500, 3000]}
    recolor(d, body="#8c9096", back="#74787e", flank="#a4a6aa", leg="#4a4c50", muzzle="#54565a", ear="#7c8086", nose="#2a2a2c", mane="#dcdcd8", tail="#dcdcd8", sock="#3a3c40", foot="#26241f", eye="#3a5a7a", earIn="#4a4a4c")
    d["_about"] = ("SLEIPNIR, 'the SLIPPER' (2027-01-01, " + BY + "): Odin's horse, the best of all horses, grey and EIGHT-LEGGED, who runs over sea and air and down the road to Hel and back; from the horse's sculpt at his own size, a second pair of fore and hind legs inside the first, each walked half a step after its neighbour. Loki bore him, as a mare, to the giant builder's stallion Svadilfari. "
                   "The picture stones of Gotland (Tjangvide, Ardre, 8th century) show him arriving at Valhall with a rider, eight legs in a row; the canyon of Asbyrgi in Iceland is the print of one hoof. Mane and tail pale, runes on his teeth.")
    return d


if __name__ == "__main__": main()
