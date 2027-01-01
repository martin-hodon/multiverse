# snakes.py (2026-11-21) -- writes the eight snakes and the slow worm of rework/herps through snakelib.py:
#   python3 code/tools/creaturegen/rework/herps/snakes.py [name ...]      (all of them without names)
# Each species below: its length and girth in metres, its girth profile (the neck, the trunk, the vent, the tail), its rest
# S, its head (one builder, `head`, with each family's proportions), its markings (laid by `pattern` as paints), coats.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from snakelib import *

# ======================================================================================================================
# THE HEAD, in head lengths from the head joint (x ahead to the snout's tip at ~1, y up, z left). The families differ in:
#   w (the jaws' half-width), h (the crown's half-height), tri (the jowls flared out behind the eyes: a viper's
#   triangle), sn (the snout's half-width) and snx (where its middle sits), brow (the supraocular ridge over the eye),
#   plates (the big crown shields of a colubrid or an elapid; a pit viper's and a boid's crown small scales), eye
#   (x, y, r and how high up the side: `top` puts it on the crown, an anaconda's), lip (the upper lip's colour)
# ======================================================================================================================
def head(P, o):
    w, h, tri, sn, snx = o.get("w", .26), o.get("h", .10), o.get("tri", 0), o.get("sn", .15), o.get("snx", .80)
    brow, col, pat = o.get("brow", 1.0), ["@head", "@body"], {"pat": P.sp.get("pat", "scales"), "frame": "body"}
    wet = P.sp.get("wet", .12)
    E = []   # (the field's ells, for the eye's place on the skin)
    def ell(id, c, r, color=col, k=.05, mirror=False, **kw):
        E.append((c, r, mirror))
        q = P.HS(id, "ell", c=c, r=r, k=k, color=color, wet=wet, **kw)
        if mirror: q["mirror"] = True
        return q
    ell("skull", [.47, .02, 0], [.40, h, w * .92], **pat)
    ell("snout", [snx, 0, 0], [.20 * o.get("snl", 1), h * .78, sn], **pat)
    ell("jaw", [.38, -.055, 0], [.43, h * .72, w], **pat)
    ell("chin", [.44, -.095, 0], [.40, .042, w * .6], color=["@chin", "@belly"], k=.03)
    ell("temple", [.30, 0, w * .45], [.24, h * .78, .12 + tri * .5], mirror=True, **pat)
    if tri:
        ell("jowl", [.20, -.025, w * .5 + tri * .45], [.20, h * .8, .09 + tri * .35], mirror=True, k=.06, **pat)
        ell("cheek", [.50, -.02, w * .55], [.25, h * .7, .08 + tri * .3], mirror=True, k=.06, **pat)
    if o.get("canthus"):   # (the sharp edge from the brow forward to the snout's tip: a viper's face planed off below it)
        P.HS("canthus", "tube", pts=[[.62, h * .95, w * .52, .03], [.78, h * .7, sn * .85, .026], [.92, h * .45, sn * .55, .02]], k=.03, color=col, wet=wet, mirror=True)
    ex, ey, er = o.get("eye", (.66, .045, .052))
    def side(x, y): return max(c[2] + r[2] * math.sqrt(max(0, 1 - ((x - c[0]) / r[0]) ** 2 - ((y - c[1]) / r[1]) ** 2)) for c, r, m in E)
    def topy(x, z): return max(c[1] + r[1] * math.sqrt(max(0, 1 - ((x - c[0]) / r[0]) ** 2 - ((abs(z) - c[2]) / r[2]) ** 2)) for c, r, m in E)
    ez = o.get("ez", side(ex, ey) - er * .25)
    if o.get("top"): ez = o["top"]
    if brow: ell("brow", [ex + .01, ey + er * .9, ez * .8], [.11 * brow, .03 * brow, .06 * brow], k=.02, mirror=True, **pat)
    if o.get("plates", True):   # (the crown shields: each a dark rim round a face of the crown's colour, standing on the crown)
        for pid, c, r, m in (("frontal", [.62, 0], [.10, .055], False), ("parietal", [.40, .065], [.12, .065], True), ("supraoc", [.64, ez * .78], [.085, .04], True),
                             ("prefront", [.79, .05], [.055, .045], True), ("internas", [.89, .035], [.035, .033], True)):
            yy = topy(c[0], c[1]) - .006
            q = P.HS(pid + "Rim", "ell", c=[c[0], yy - .004, c[1]], r=[r[0] + .012, .014, r[1] + .012], k=0, color="@plate")
            if m: q["mirror"] = True
            q = P.HS(pid, "ell", c=[c[0], yy, c[1]], r=[r[0], .014, r[1]], k=0, color=col, wet=wet)
            if m: q["mirror"] = True
    # the tongue (rooted in the mouth, out past the snout, its two tines spread)
    P.HS("tongueS", "tube", pts=[[.80, -.06, 0, .018], [.98, -.065, 0, .016], [1.12, -.07, 0, .013]], k=.006, color="@tongue", bone="tongue")
    for sg, nm in ((1, "L"), (-1, "R")):
        a = 18 * D2R
        P.HS("fork" + nm, "tube", pts=[[.84, -.065, 0, .012], [1.1, -.07, 0, .011], [1.1 + .15 * math.cos(a), -.075, sg * .15 * math.sin(a), .004]], k=.004, color="@tongue", bone="tongue")
    P.eye = {"at": P.hp([ex, ey, ez]), "from": P.hp([ex - .06, ey - .01, 0]), "r": er * P.HL, "iris": "@eye", "pupil": o.get("pupil", "round"), "lid": "@body", "sink": o.get("sink", .5)}
    P.ez = ez
    return E

def head_marks(P, o):
    """the mouth line, the nostrils (and a pit viper's or a python's pits): paints on the probed head"""
    h, w, sn = o.get("h", .10), o.get("w", .26), o.get("sn", .15)
    lip = [(.98, .01), (.92, sn * .9), (.80, sn * 1.05), (.62, w * .85), (.45, w * .98), (.28, w * 1.0)]
    P.hstroke([([x, -.03, 0], [0, -.15, 1]) for x, z in lip], .018, "@mouth", kc=.006, id="mouth")
    P.hstroke([([x, -.03, 0], [0, -.15, -1]) for x, z in lip], .018, "@mouth", kc=.006, id="mouthR")
    nx, ny = o.get("nostril", (.93, .03))
    for sg, nm in ((1, "L"), (-1, "R")):
        P.hspot([nx - .05, ny, 0], [.2, .5 if o.get("top") else .15, sg], .022, .018, "@mouth", kc=.006, id="naris" + nm)
        if o.get("pits") == "loreal":
            P.hspot([.80, -.005, 0], [0, -.05, sg], .03, .026, "@mouth", kc=.008, id="pit" + nm)
        if o.get("pits") == "labial":
            for j, x in enumerate((.94, .87, .80, .73)):
                P.hspot([x, -.035, 0], [0, -.1, sg], .016, .02, "@mouth", kc=.005, id=f"lpit{nm}{j}")
    if o.get("lipcol"):   # (the upper lip's pale scales)
        for sg, nm in ((1, "L"), (-1, "R")):
            P.hstroke([([x, -.005, 0], [0, 0, sg]) for x, z in lip[1:]], .07, o["lipcol"], kc=.02, id="lip" + nm)

def belly(P, s0, s1=None, w=1.25, col="@belly"):
    """the ventral scutes: a band along the underside, its width with the girth"""
    s1 = s1 or P.C[-1]["s"] - P.R * .3; s = s0
    while s < s1:
        st = min(P.R * 2.5, s1 - s)
        P.stroke([(s, 180), (s + st * .5, 180), (s + st, 180)], w * P.r_at(s + st / 2) * 1.0, col, kc=.15 * P.r_at(s))
        s += st * .92

def prof(*pts): return list(pts)
SPECIES = {}
def species(f): SPECIES[f.__name__.replace("_", "-")] = f; return f

# ======================================================================================================================
@species
def grass_snake():
    # GRASS SNAKE (Natrix natrix): a slim colubrid a metre long, the tail a fifth of it and whip-thin; a distinct oval head
    # with big crown shields, round pupils; olive-grey with black bars down the flanks and small spots on the back, THE
    # COLLAR: two yellow half-moons behind the head, a black one behind them; white lips barred black, a chequered belly
    sp = dict(name="grass-snake", L=1.0, R=.0135, HL=.032, asp=.9,
              prof=prof((0, .42), (.035, .42), (.06, .52), (.12, .8), (.25, 1), (.6, 1), (.74, .82), (.78, .7), (.86, .45), (.93, .24), (.98, .09), (1, .03)),
              headings=[31, 13, -32, -11, 32, 19, -17], headY=.15, wet=.14, patScale=.6,
              colors={"body": "#6a6e52", "head": "#646a4c", "belly": "#e2dcc4", "chin": "#efe8d0", "mark": "#151610", "collar": "#e8c83a", "lip": "#e8e2c8",
                      "mouth": "#1c1c14", "tongue": "#3a1a22", "plate": "#3a3e2a", "eye": "#b89432", "chq": "#202018"},
              params={"collar": True},
              coats=[{"name": "olive"},
                     {"name": "grey", "body": "#7c7e76", "head": "#74766c", "plate": "#4a4c44", "collar": "#e4d6a4"},
                     {"name": "barred (N. helvetica)", "body": "#8a8c80", "head": "#80827a", "collar": "#e6d278", "belly": "#cfcabc", "plate": "#4e5048"},
                     {"name": "melanistic", "params": {"collar": False}, "body": "#1c1c18", "head": "#1c1c18", "belly": "#2a2a24", "chin": "#3a3a32", "lip": "#3a3a32", "plate": "#121210", "eye": "#3a2a14"}],
              about="SCULPTED (2026-11-21, code/tools/creaturegen/rework/herps/snakes.py): the GRASS SNAKE, Natrix natrix, a metre long and 2.7 cm thick, "
                    "the tail a fifth of it tapering whip-thin; a distinct oval head, flat on top, with the big crown shields (frontal, parietals, "
                    "supraoculars), round pupils in a golden iris; olive-grey above with black bars down each flank and small black spots in two "
                    "rows on the back; the COLLAR -- two yellow half-moons behind the head, black ones behind them; white lips barred black; the "
                    "belly pale chequered black. Coats: olive, grey, barred (N. helvetica), melanistic (no collar). It slithers on its seven segments.")
    o = dict(w=.28, h=.10, sn=.15, eye=(.66, .045, .056), pupil="round", lipcol="@lip")
    def pat(P):
        HL = P.HL; head_marks(P, o)
        belly(P, HL * 1.0)
        rng = random.Random(3)
        # the chequer on the belly's edges
        s = HL * 2; k = 0
        while s < P.L * .76:
            P.spot(s, 180 + (38 if k % 2 else -38), P.R * .35, P.R * .3, "@chq"); s += P.R * 1.1; k += 1
        # the collar: yellow half-moons, then black, high on each side behind the head (meeting short of the spine)
        for sg in (1, -1):
            nm = "L" if sg > 0 else "R"
            P.spot(HL * 1.48, sg * 78, HL * .3, P.r_at(HL * 1.48) * 1.05, "@mark", when="collar", rot=-10 * sg, id="collarB" + nm)
            P.spot(HL * 1.12, sg * 66, HL * .2, P.r_at(HL * 1.12) * .72, "@collar", when="collar", rot=12 * sg, id="collarY" + nm)
            P.spot(HL * .95, sg * 62, HL * .07, P.r_at(HL * .95) * .8, "@mark", id="collarF" + nm)
        # the bars down the flanks, the spots on the back -- irregular, each side its own
        for sg in (1, -1):
            s = HL * 2.0 + rng.uniform(0, .02)
            while s < P.L * .9:
                r = P.r_at(s)
                P.spot(s, sg * rng.uniform(80, 92), r * rng.uniform(.18, .28), r * rng.uniform(.75, 1.0), "@mark", rot=rng.uniform(-10, 10))
                if rng.random() < .7: P.spot(s + rng.uniform(.012, .022), sg * rng.uniform(32, 45), r * .22, r * .2, "@mark")
                s += rng.uniform(.03, .05) * (1 if s < P.L * .75 else .7)
        # the lips' black bars
        for sg in (1, -1):
            for x in (.85, .7, .55, .4):
                P.hspot([x, -.01, 0], [0, -.05, sg], .022, .045, "@mark", along=(0, 1, 0), kc=.006)
    return sp, o, pat, None

# ======================================================================================================================
@species
def viper():
    # ADDER (Vipera berus): short and stout, 60 cm, the tail short and abrupt; a flat head broader than the narrow neck, a
    # little triangular, a raised brow over a red eye with a VERTICAL pupil; the dark ZIGZAG down the back, a row of spots
    # on each flank, a dark V / X on the crown, a dark stripe from the eye to the jaw's angle; the belly dark grey
    sp = dict(name="viper", L=.62, R=.0145, HL=.03, asp=.86,
              prof=prof((0, .5), (.04, .5), (.065, .52), (.12, .8), (.3, 1), (.74, 1), (.84, .84), (.88, .7), (.93, .42), (.97, .2), (1, .04)),
              headings=[25, 8, -28, -12, 22, 15, -8], headY=.13, wet=.1, patScale=.55, segw=[1, 1, 1, 1, .9, .8, .6], wave=11, speed=.6,
              colors={"body": "#9a988c", "head": "#92907f", "belly": "#2e2c2a", "chin": "#d8d0b8", "mark": "#141210", "mouth": "#1a1612",
                      "tongue": "#2a1416", "plate": "#5a5850", "eye": "#b04a24", "lip": "#d8d0b8"},
              coats=[{"name": "male (grey)"},
                     {"name": "female (brown)", "body": "#a27a4c", "head": "#9a7446", "mark": "#3a2412", "plate": "#6a4a2a", "belly": "#3a2e24", "lip": "#d4c09a"},
                     {"name": "copper", "body": "#b4703a", "head": "#a86834", "mark": "#4a2010", "plate": "#6a3a1a", "eye": "#c05a2a"},
                     {"name": "black", "body": "#1e1c1a", "head": "#1e1c1a", "mark": "#0c0b0a", "plate": "#141312", "belly": "#141312", "chin": "#3a3632", "lip": "#3a3632"}],
              about="SCULPTED (2026-11-21, code/tools/creaturegen/rework/herps/snakes.py): the ADDER, Vipera berus, 62 cm and stout (2.9 cm thick), the "
                    "tail short and tapering abruptly behind the vent; a flat head broader than the narrow neck, a little triangular at the jowls, "
                    "the snout blunt, the brow ridge raised over a coppery-red eye with a VERTICAL pupil; the frontal and parietal shields; the dark "
                    "ZIGZAG down the back, a row of dark spots low on each flank, the dark V on the crown and the stripe from the eye back to the "
                    "jaw's angle, pale lips, a dark grey belly. Coats: male (grey and black), female (brown), copper, black.")
    o = dict(w=.30, h=.09, tri=.05, sn=.15, snl=.85, snx=.78, brow=1.35, eye=(.64, .045, .05), pupil="slit", lipcol="@lip", canthus=True)
    def pat(P):
        HL = P.HL; head_marks(P, o)
        belly(P, HL * 1.0)
        # the zigzag: a band swinging from side to side over the spine, its corners sharp
        p = P.R * 3.6; s = HL * 1.35; k = 0; v = []
        while s < P.C[-1]["s"] - P.R * .5:
            amp = 30 * min(1, (P.C[-1]["s"] - s) / (P.L * .12) + .3)
            v.append((s, (1 if k % 2 else -1) * amp)); s += p / 2; k += 1
        for i in range(len(v) - 1):
            P.stroke([v[i], v[i + 1]], P.r_at(v[i][0]) * .55, "@mark", kc=P.R * .05)
        # the flank spots, opposite the zigzag's corners
        for i, (s, ph) in enumerate(v[:-2]):
            if s > P.L * .9: break
            P.spot(s, (1 if ph < 0 else -1) * 88, P.r_at(s) * .3, P.r_at(s) * .32, "@mark")
        # on the head: the V on the crown (its point forward), the stripe behind the eye
        for sg in (1, -1):
            P.hstroke([([.62, .0, sg * .02], [0, 1, 0]), ([.48, 0, sg * .1], [0, 1, .2 * sg]), ([.3, 0, sg * .16], [0, 1, .5 * sg])], .07, "@mark", kc=.02)
            P.hstroke([([.6, .03, 0], [0, .1, sg]), ([.45, .0, 0], [0, -.1, sg]), ([.25, -.02, 0], [0, -.2, sg]), ([.05, -.02, 0], [0, 0, sg])], .065, "@mark", kc=.02)
    return sp, o, pat, None

# ======================================================================================================================
@species
def rattlesnake():
    # WESTERN DIAMONDBACK (Crotalus atrox): heavy, 1.4 m; THE PIT VIPER'S HEAD -- broad and triangular at the jowls on a thin
    # neck, small crown scales, the brow shields jutting over vertical pupils, the heat pit between eye and nostril, pale
    # lines down the face; dark DIAMONDS edged cream down the back; the tail ringed black and white; THE RATTLE: stacked
    # horny segments, each a loose ring over the next
    sp = dict(name="rattlesnake", L=1.4, R=.031, HL=.068, asp=.84,
              prof=prof((0, .42), (.04, .36), (.065, .42), (.12, .78), (.3, 1), (.72, 1), (.86, .78), (.9, .6), (.95, .42), (.985, .34), (1, .32)),
              headings=[38, 12, -38, -62, -28, 22, 48], headY=.13, wet=.08, patScale=.5, end=None, segw=[1, 1, 1, 1, .9, .8, .6], wave=10, speed=.55,
              colors={"body": "#a89a80", "head": "#a09276", "belly": "#e0d6bc", "chin": "#e4dcc4", "mark": "#4e3e2c", "fill": "#7a6650", "edge": "#ece2c4",
                      "ring": "#1a1612", "rattle": "#c8b48a", "mouth": "#2a2018", "tongue": "#2a1416", "eye": "#a88a58", "pale": "#ece4cc"},
              coats=[{"name": "western diamondback"},
                     {"name": "red diamond", "body": "#b88262", "head": "#b07c5c", "mark": "#7a3e26", "fill": "#9a5a3c", "edge": "#ecd8c0", "eye": "#b07a50"},
                     {"name": "Mojave", "body": "#a8a27a", "head": "#9e9872", "mark": "#4a4630", "fill": "#6e6848", "edge": "#ece6c4"}],
              about="SCULPTED (2026-11-21, code/tools/creaturegen/rework/herps/snakes.py): the WESTERN DIAMONDBACK RATTLESNAKE, Crotalus atrox, 1.4 m and "
                    "heavy (6 cm thick); the PIT VIPER'S HEAD: broad and triangular at the jowls on a thin neck, the crown in small scales, the "
                    "brow shields jutting over the eyes (vertical pupils), the canthus edge down to a narrow snout, the HEAT PIT between eye and "
                    "nostril, two pale lines down the face; dark DIAMONDS with paler centres, edged cream, down the back, dark blotches on the "
                    "flanks; the tail ringed black and white; THE RATTLE: eight stacked horny segments, each a lobed ring over the next. Coats: "
                    "western diamondback, red diamond, Mojave.")
    o = dict(w=.29, h=.085, tri=.15, sn=.13, snl=.85, snx=.80, brow=1.7, eye=(.64, .05, .05), pupil="slit", plates=False, canthus=True, pits="loreal", sink=.5)
    def pat(P):
        HL = P.HL; head_marks(P, o)
        tipS = P.C[-1]["s"]; vent = P.L * .88
        belly(P, HL * 1.0, vent)
        # the diamonds: square paints turned 45 deg on the back -- a cream rim, the dark diamond, its paler middle
        s = HL * 1.6; p = P.R * 2.1
        while s < vent - p * .4:
            r = P.r_at(s); a = min(p * .4, r * .72)
            for col, f in (("@edge", 1.0), ("@mark", .84), ("@fill", .45)):
                P.spot(s, 0, a * f, a * f, col, rot=45, kc=r * .04, depth=r * .9, box=True)
            for sg in (1, -1):   # (the flank blotches between the diamonds' points)
                P.spot(s + p / 2, sg * 95, r * .22, r * .3, "@mark", kc=r * .05)
            s += p * 1.02
        # the tail: rings, black and white, to the rattle
        s = vent; k = 0
        while s < tipS - P.R * .2:
            w = P.R * (.75 if k % 2 == 0 else .55)
            P.ring(s, min(tipS, s + w), "@ring" if k % 2 == 0 else "@pale"); s += w; k += 1
        # the face: a pale line from behind the eye down to the mouth's corner, one before the eye down to the lip
        for sg in (1, -1):
            P.hstroke([([.6, .03, 0], [0, .2, sg]), ([.42, -.0, 0], [0, -.1, sg]), ([.22, -.03, 0], [0, -.3, sg])], .045, "@pale", kc=.012)
            P.hstroke([([.56, .015, 0], [0, .05, sg]), ([.38, -.02, 0], [0, -.2, sg]), ([.2, -.05, 0], [0, -.4, sg])], .07, "@mark", kc=.015)
            P.hstroke([([.74, .05, 0], [0, .3, sg]), ([.76, .0, 0], [0, -.2, sg]), ([.78, -.04, 0], [0, -.5, sg])], .04, "@pale", kc=.012)
    def rattle(P):
        c = P.C[-1]; T = mul(c["T"], -1); U = c["U"]; Sd = c["S"]; r0 = c["r"] * 1.05
        at = add(c["p"], T, -r0 * .15)
        for i in range(8):
            f = .97 ** i; L_ = r0 * .62 * f
            ce = add(at, T, L_ * .9)
            P.SH.S(f"rattle{i + 1}", type="ell", bone="seg7", c=ce, r=[L_, r0 * .62 * f, r0 * f], axes=[T, U, Sd], k=r0 * .07, color="@rattle", wet=.25)
            P.SH.S(f"rattleL{i + 1}", type="ell", bone="seg7", c=add(ce, T, L_ * .45), r=[L_ * .45, r0 * .5 * f, r0 * .82 * f], axes=[T, U, Sd], k=r0 * .05, color="@rattle", wet=.25)
            at = add(at, T, L_ * 1.25)
        P.SH.S("rattleEnd", type="ell", bone="seg7", c=add(at, T, r0 * .2), r=[r0 * .35, r0 * .4, r0 * .55], axes=[T, U, Sd], k=r0 * .08, color="@rattle", wet=.25)
    return sp, o, pat, rattle

# ======================================================================================================================
@species
def anaconda():
    # GREEN ANACONDA (Eunectes murinus): the heaviest snake, 5 m and 24 cm thick; a narrow head barely wider than the neck,
    # the EYES AND NOSTRILS ON TOP (it lies awash), vertical pupils; olive with PAIRED BLACK OVAL BLOTCHES down the back,
    # black rings with yellow middles along the flanks, an orange stripe behind the eye between black ones
    sp = dict(name="anaconda", L=5.0, R=.12, HL=.19, asp=.86,
              prof=prof((0, .36), (.035, .38), (.06, .5), (.15, .88), (.3, 1), (.7, 1), (.86, .8), (.9, .66), (.95, .38), (.98, .2), (1, .08)),
              headings=[36, 16, -30, -48, -12, 28, 42], headY=.15, wet=.18, Lb=.13, wave=10, speed=.45, patScale=.4,
              colors={"body": "#566428", "head": "#4e5c24", "belly": "#c8c07a", "chin": "#d2c884", "mark": "#11120a", "ocel": "#c8a83a",
                      "stripe": "#d0842a", "mouth": "#1a1a10", "tongue": "#2a1a1a", "eye": "#8a7a3a"},
              coats=[{"name": "green"},
                     {"name": "yellow anaconda", "scale": .7, "body": "#a89838", "head": "#a09034", "belly": "#d8cc80", "ocel": "#d8c060", "stripe": "#c89a3a"},
                     {"name": "dark", "body": "#3a4220", "head": "#363e1e", "belly": "#a8a06a", "ocel": "#a8903a"}],
              about="SCULPTED (2026-11-21, code/tools/creaturegen/rework/herps/snakes.py): the GREEN ANACONDA, Eunectes murinus, 5 m and 24 cm thick -- "
                    "the heaviest snake, its weight resting on the ground, the tail an eighth of it; a narrow head barely wider than the neck, the "
                    "EYES AND NOSTRILS HIGH ON THE CROWN (it lies awash), vertical pupils; olive green with PAIRED BLACK OVAL BLOTCHES down the "
                    "back, black rings with yellow middles in a row along each flank, an orange stripe from the eye back to the jaw between two "
                    "black ones, a yellowish belly spotted black. Coats: green, yellow anaconda (E. notaeus, .7), dark. A slow heavy crawl.")
    o = dict(w=.33, h=.12, sn=.21, snl=.95, snx=.78, brow=.7, eye=(.68, .09, .042), top=.17, pupil="slit", plates=False, nostril=(.95, .07))
    def pat(P):
        HL = P.HL; head_marks(P, o)
        belly(P, HL * 1.0)
        rng = random.Random(5); tip = P.C[-1]["s"]
        # the paired ovals down the back -- now side by side, now staggered, now one fused across the spine
        s = HL * 1.5
        while s < tip - P.R * .5:
            r = P.r_at(s); kind = rng.random()
            if kind < .15:
                P.spot(s, 0, r * .55, r * .75, "@mark", rot=rng.uniform(-15, 15))
            else:
                off = 0 if kind < .65 else r * .45
                for sg in (1, -1):
                    P.spot(s + (off if sg > 0 else 0), sg * rng.uniform(24, 32), r * rng.uniform(.42, .55), r * rng.uniform(.3, .38), "@mark", rot=rng.uniform(-12, 12))
            s += r * rng.uniform(1.5, 1.9)
        # the flank ocelli: black rings, yellow middles
        for sg in (1, -1):
            s = HL * 1.8 + rng.uniform(0, P.R)
            while s < tip - P.R:
                r = P.r_at(s); a = r * rng.uniform(.28, .36); ph = sg * rng.uniform(78, 96)
                P.spot(s, ph, a, a * 1.05, "@mark"); P.spot(s, ph, a * .55, a * .6, "@ocel")
                if rng.random() < .3: P.spot(s + r * .7, sg * rng.uniform(115, 130), r * .15, r * .15, "@mark")
                s += r * rng.uniform(1.0, 1.4)
        # the belly's black spots, near its edges
        s = HL * 2
        while s < tip - P.R:
            r = P.r_at(s)
            if rng.random() < .6: P.spot(s, rng.choice((-1, 1)) * rng.uniform(140, 165), r * .14, r * .12, "@mark")
            s += r * .8
        # the head: the orange stripe behind the eye between black ones, the crown's dark mid-stripe
        for sg in (1, -1):
            P.hstroke([([.62, .06, 0], [0, .2, sg]), ([.42, .03, 0], [0, .1, sg]), ([.15, .0, 0], [0, .0, sg])], .05, "@stripe", kc=.01)
            P.hstroke([([.64, .1, 0], [0, .7, sg]), ([.42, .08, 0], [0, .6, sg]), ([.1, .06, 0], [0, .5, sg])], .045, "@mark", kc=.01)
            P.hstroke([([.6, .0, 0], [0, -.2, sg]), ([.40, -.02, 0], [0, -.3, sg]), ([.12, -.04, 0], [0, -.3, sg])], .04, "@mark", kc=.01)
        P.hstroke([([.85, .05, 0], [0, 1, 0]), ([.6, .05, 0], [0, 1, 0]), ([.3, .04, 0], [0, 1, 0]), ([.0, .0, 0], [0, 1, 0])], .07, "@mark", kc=.02)
    return sp, o, pat, None

# ======================================================================================================================
@species
def python():
    # BURMESE PYTHON (Python bivittatus): 4 m, 17 cm thick; a long head distinct from the neck, the lips pitted (heat pits),
    # vertical pupils; tan with big DARK-EDGED BROWN BLOTCHES whose tan gaps make a network, the dark SPEARHEAD on the crown
    sp = dict(name="python", L=4.0, R=.085, HL=.14, asp=.84,
              prof=prof((0, .36), (.035, .34), (.06, .48), (.15, .86), (.3, 1), (.72, 1), (.86, .8), (.9, .64), (.95, .38), (.98, .2), (1, .07)),
              headings=[34, 10, -36, -40, 4, 36, 30], headY=.15, wet=.16, Lb=.13, wave=10, speed=.5, patScale=.42,
              colors={"body": "#c2a46e", "head": "#bc9e68", "belly": "#e8e0c8", "chin": "#ece4cc", "mark": "#2a1c10", "fill": "#7a5230", "pale": "#d8c08a",
                      "mouth": "#2a2016", "tongue": "#2a1616", "eye": "#a08454"},
              coats=[{"name": "Burmese"},
                     {"name": "albino", "body": "#f0e6c8", "head": "#ece0c0", "mark": "#e8c050", "fill": "#f0c860", "pale": "#f6eed6", "eye": "#d0503a", "belly": "#f6f0e0"},
                     {"name": "Indian rock python", "body": "#b4a07a", "head": "#ae9a74", "mark": "#3a2a1e", "fill": "#6a5440", "pale": "#ccbc96"}],
              about="SCULPTED (2026-11-21, code/tools/creaturegen/rework/herps/snakes.py): the BURMESE PYTHON, Python bivittatus, 4 m and 17 cm thick, the "
                    "tail an eighth of it; a long head clearly wider than the neck, the snout long and rounded, HEAT PITS along the upper lip, "
                    "vertical pupils; tan with big irregular rich-brown BLOTCHES edged black down the back and a row along each flank, the tan "
                    "between them left as a network; the dark SPEARHEAD on the crown, a dark stripe through the eye, the belly cream. Coats: "
                    "Burmese, albino, Indian rock python.")
    o = dict(w=.31, h=.11, sn=.18, snl=1.0, snx=.78, brow=.8, eye=(.67, .055, .045), pupil="slit", plates=False, pits="labial")
    def pat(P):
        HL = P.HL; head_marks(P, o)
        belly(P, HL * 1.0)
        rng = random.Random(9); tip = P.C[-1]["s"]
        # the dorsal blotches: lobed, irregular, a black rim round a brown middle -- the tan between them a net
        s = HL * 1.5
        while s < tip - P.R * .6:
            r = P.r_at(s); a = r * rng.uniform(.62, .82); b = r * rng.uniform(.75, .95); ph = rng.uniform(-10, 10)
            lobes = [(0, ph, a, b, 0)] + [(rng.uniform(-.35, .35) * a, ph + rng.uniform(-25, 25), a * rng.uniform(.5, .7), b * rng.uniform(.5, .7), rng.uniform(-30, 30)) for _ in range(2)]
            for ds, phh, la, lr, rot in lobes: P.spot(s + ds, phh, la, lr, "@mark", rot=rot, kc=r * .04)
            for ds, phh, la, lr, rot in lobes: P.spot(s + ds, phh, la * .82, lr * .82, "@fill", rot=rot, kc=r * .06)
            # (the flank blotches, between them, some with a pale middle)
            for sg in (1, -1):
                t = s + a * rng.uniform(.9, 1.2); rr = P.r_at(t) * rng.uniform(.32, .42)
                P.spot(t, sg * rng.uniform(88, 102), rr * 1.1, rr, "@mark", kc=r * .04)
                P.spot(t, sg * rng.uniform(88, 102), rr * .8, rr * .72, "@fill", kc=r * .05)
                if rng.random() < .5: P.spot(t, sg * 95, rr * .32, rr * .3, "@pale")
            s += a * 2 + r * rng.uniform(.18, .32)
        # the spearhead on the crown, the stripe through the eye
        P.hspot([.5, .1, 0], [0, 1, 0], .38, .17, "@mark", kc=.015)
        P.hspot([.48, .1, 0], [0, 1, 0], .32, .12, "@fill", kc=.015)
        for sg in (1, -1):
            P.hstroke([([.92, .02, 0], [0, .1, sg]), ([.68, .03, 0], [0, .1, sg]), ([.45, .0, 0], [0, -.1, sg]), ([.2, -.03, 0], [0, -.2, sg])], .06, "@mark", kc=.015)
    return sp, o, pat, None

# ======================================================================================================================
@species
def boa():
    # BOA CONSTRICTOR: 2.5 m, 11 cm thick; a head clearly wider than the slim neck, the snout squared, vertical pupils; a
    # dark stripe down the crown and one through the eye; pale buff with dark SADDLES down the back that turn REDDISH toward
    # the tail, maroon there edged cream; dark lozenges with pale middles along the flanks
    sp = dict(name="boa", L=2.5, R=.055, HL=.085, asp=.86,
              prof=prof((0, .4), (.035, .34), (.06, .42), (.15, .84), (.35, 1), (.74, .98), (.86, .76), (.9, .6), (.95, .36), (.98, .2), (1, .08)),
              headings=[30, 12, -34, -52, -16, 30, 50], headY=.15, wet=.16, Lb=.14, wave=11, speed=.55, patScale=.5,
              colors={"body": "#c8b490", "head": "#c0ac88", "belly": "#e8e0cc", "chin": "#ece6d4", "mark": "#4a3020", "mid": "#6a3424", "red": "#8a2a1c",
                      "edge": "#eee0c0", "pale": "#ddd0b0", "mouth": "#2a2018", "tongue": "#2a1616", "eye": "#9a8060"},
              coats=[{"name": "common boa (red-tailed)"},
                     {"name": "Hog Island", "body": "#d8c8b4", "head": "#d0c0ac", "mark": "#8a6a5a", "mid": "#a05a3a", "red": "#c0602a", "edge": "#f2e6d4"},
                     {"name": "Argentine", "body": "#7a6a5a", "head": "#726454", "mark": "#2a2018", "mid": "#3a2a20", "red": "#4a2a1e", "edge": "#b0a490", "pale": "#9a8a78"}],
              about="SCULPTED (2026-11-21, code/tools/creaturegen/rework/herps/snakes.py): the BOA CONSTRICTOR, 2.5 m and 11 cm thick, the tail a tenth of "
                    "it; a head clearly wider than the slim neck, long, the snout squared off, small eyes with vertical pupils; a dark stripe "
                    "down the middle of the crown, a dark wedge from the snout through the eye to the jaw; pale buff with dark brown SADDLES down "
                    "the back, broad at the spine and waisted, that turn REDDISH toward the tail and maroon edged cream on it; dark lozenges with "
                    "pale middles along the flanks; a cream belly. Coats: common (red-tailed), Hog Island (pale, orange tail), Argentine (dark).")
    o = dict(w=.27, h=.105, sn=.17, snl=1.0, snx=.79, brow=.8, eye=(.66, .05, .044), pupil="slit", plates=False)
    def pat(P):
        HL = P.HL; head_marks(P, o)
        belly(P, HL * 1.0)
        rng = random.Random(4); tip = P.C[-1]["s"]; L = P.L
        s = HL * 1.6; p = P.R * 3.2
        while s < tip - P.R * .5:
            r = P.r_at(s); u = s / L
            col = "@mark" if u < .55 else "@mid" if u < .8 else "@red"
            a = p * (.26 if u < .8 else .3)
            if u >= .8:   # (on the tail: the red saddles ringed cream)
                P.spot(s, 0, a * 1.3, r * 1.35, "@edge", kc=r * .05)
            elif u >= .55:
                P.spot(s, 0, a * 1.15, r * 1.25, "@mark", kc=r * .05)
            # (the saddle waisted at the spine: two lobes either side of it, joined)
            P.spot(s, 0, a * .8, r * .5, col, kc=r * .05)
            for sg in (1, -1): P.spot(s, sg * 40, a * 1.05, r * .55, col, kc=r * .05, rot=sg * rng.uniform(-8, 8))
            # (between the saddles: the flank lozenges, dark round a pale middle)
            if u < .82:
                for sg in (1, -1):
                    t = s + p / 2; rr = P.r_at(t)
                    P.spot(t, sg * 96, rr * .38, rr * .3, "@mark", rot=45, kc=rr * .05)
                    P.spot(t, sg * 96, rr * .16, rr * .12, "@pale", kc=rr * .04)
            s += p * rng.uniform(.95, 1.08)
        # the head: the crown's stripe, the wedge through the eye
        P.hstroke([([.98, .02, 0], [0, 1, .0]), ([.75, .06, 0], [0, 1, 0]), ([.5, .07, 0], [0, 1, 0]), ([.2, .05, 0], [0, 1, 0]), ([-.1, .0, 0], [0, 1, 0])], .06, "@mark", kc=.015)
        for sg in (1, -1):
            P.hstroke([([.85, .03, 0], [0, .1, sg]), ([.66, .02, 0], [0, 0, sg]), ([.45, -.02, 0], [0, -.2, sg]), ([.2, -.05, 0], [0, -.3, sg])], .08, "@mark", kc=.02)
    return sp, o, pat, None

# ======================================================================================================================
@species
def cobra():
    # INDIAN COBRA (Naja naja): 1.5 m; REARED -- the front third of the body raised upright, THE HOOD spread either side of
    # the neck (the long neck ribs), the head held level on top; a rounded head with big crown shields and round pupils;
    # the SPECTACLES on the back of the hood (two pale eyes joined by a curve), the throat pale with dark bands across
    sp = dict(name="cobra", L=1.5, R=.022, HL=.046, asp=.9,
              prof=prof((0, .55), (.035, .62), (.07, .7), (.14, .78), (.24, .92), (.34, 1), (.7, 1), (.8, .85), (.83, .74), (.9, .46), (.96, .2), (1, .04)),
              headings=[-30, -72, -118, -165, -208, -240, -262], headY=.15, wet=.18, patScale=.6, segw=[1, 1, 1, 1, .9, .8, .65], wave=9, speed=.6,
              rear=dict(Lr=.40, r1=.11, r2=.03, h=.27, sway=5), headSway=8,   # (2026-12-19 motion review: r1 .05 -> .11, the rise from the ground a long curve -- at .05 a right-angle kink under an upright rod)
              colors={"body": "#7a5a34", "head": "#74552f", "belly": "#e0d2a8", "chin": "#e8dcb6", "mark": "#1c140c", "spec": "#e8dcb4", "throat": "#e6d8ae",
                      "mouth": "#1e160e", "tongue": "#1e1214", "plate": "#3a2a18", "eye": "#2a1c10"},
              params={"spect": True, "mono": False},
              coats=[{"name": "spectacled (brown)"},
                     {"name": "black", "body": "#231c16", "head": "#211a14", "plate": "#120e0a", "spec": "#a89a7a", "belly": "#c8b890", "throat": "#d8c8a0"},
                     {"name": "wheat", "body": "#b8945a", "head": "#b08c54", "plate": "#6a5030", "mark": "#2a1c10"},
                     {"name": "monocled (N. kaouthia)", "params": {"spect": False, "mono": True}, "body": "#8a7048", "head": "#826842", "plate": "#4a3a22", "spec": "#ecdcb0"}],
              about="SCULPTED (2026-11-21, code/tools/creaturegen/rework/herps/snakes.py): the INDIAN COBRA, Naja naja, 1.5 m, REARED: the front of the body "
                    "raised upright 40 cm (a `hood` bone stood on the body's front, the head level on top of it, swaying), THE HOOD spread wide "
                    "either side of the neck, the rest of the body curled on the ground behind; a rounded head with big crown shields and round "
                    "pupils; brown above, the SPECTACLES on the back of the hood (two pale eyes with dark middles joined by a pale curve), the "
                    "throat pale with dark bands across under the hood and two dark spots, faint dark crossbands on the body. Coats: spectacled "
                    "brown, black, wheat, monocled (N. kaouthia: one pale ring).")
    o = dict(w=.27, h=.105, sn=.16, snl=.9, snx=.79, brow=.8, eye=(.66, .05, .058), pupil="round", plates=True)
    def hood(P):
        # THE HOOD: the long neck ribs spread into a FLAT CAPE -- two sharp sheets (`fin`s) out of the neck's middle, one
        # each side, in its frontal plane, their edges swept a little forward (a cape cupped round the throat): about three
        # head-widths across and two and a half head-lengths tall, from just under the head down the neck. Brown behind, the
        # throat's pale on the face; the SPECTACLES on the back -- pale lenses with dark middles joined by a pale curve
        # (thin shapes on the back of the sheet: a sheet takes no paints)
        Hb = P.hood0; top = P.H[1]; R = P.R; HL = P.HL; x0 = Hb[0]
        hw = o["w"] * HL; Wd = hw * 3.0; yA, yB = top - HL * 3.0, top - HL * .3
        xh = x0 - R * .2
        P.hood_x = lambda z: xh + R * .45 * (z / Wd) ** 2
        P.hc = [xh, top - HL * 1.5, 0]
        root = [[xh, yA + (yB - yA) * i / 8, 0] for i in range(9)]
        for sg, nm in ((1, "L"), (-1, "R")):
            edge = []
            for i in range(13):
                t = -math.pi / 2 + math.pi * i / 12
                y = (yA + yB) / 2 + (yB - yA) / 2 * math.sin(t)
                z = Wd * (max(0.0, math.cos(t)) ** .75) * (1 + .12 * math.sin(t))
                edge.append([P.hood_x(z), y, sg * z, 1.0])
            P.SH.S("hood" + nm, type="fin", bone="hood", root=root, edge=edge, thick=R * .14, slope=.3, face=[1, 0, 0], inner="@throat",
                   color="@body", fair={"r": R * .25}, n=64, across=7, wet=.18)
        # the spectacles: short flat discs (`horn`s, sharp -- not in the field, which would hole the sheet) standing on
        # the sheet's back: a dark rim, the pale lens, its dark middle; a pale curve joining them below
        yc = top - HL * 1.45; zc = R * 1.0
        def back(z): return P.hood_x(z) - R * .05
        def disc(id_, z, y, rz, ry, proud, col):
            xb = back(abs(z))
            P.SH.S(id_, type="horn", bone="hood", pts=[[xb + .0008, y, z, rz, ry / rz], [xb - proud, y, z, rz, ry / rz], [xb - proud - .0006, y, z, rz * .55, ry / rz]],
                   up=[0, 1, 0], sides=16, color=col, when="spect")
        for sg, nm in ((1, "L"), (-1, "R")):
            disc("specRim" + nm, sg * zc, yc, R * .44, HL * .31, .0006, "@mark")
            disc("spec" + nm, sg * zc, yc, R * .35, HL * .25, .0011, "@spec")
            disc("specEye" + nm, sg * zc, yc, R * .15, HL * .11, .0016, "@mark")
        arc = []
        for i in range(9):
            t = -math.pi / 2 + math.pi * i / 8; z = zc * math.sin(t); y = yc - HL * .28 - HL * .22 * math.cos(t)
            arc.append([back(abs(z)) - .0004, y, z, R * .1, .8])
        P.SH.S("specArc", type="horn", bone="hood", pts=arc, up=[-1, 0, 0], sides=8, color="@spec", when="spect")
    def pat(P):
        HL = P.HL; head_marks(P, o); R = P.R
        sB = P.s_of(P.Pb)
        belly(P, HL * 1.0, None, w=1.25)
        # the throat: the front of the neck and hood pale, two dark bands across it, two dark spots at the hood's sides
        x0 = P.hood0[0]; top = P.H[1]
        for j, y in enumerate([top - HL * k for k in (.6, 1.2, 1.9, 2.6, 3.3, 4.0)]):
            P.D.ray([x0 - R * .3, y, 0], [1, 0, 0], HL * .38, R * 1.6, "@throat", along=[0, 1, 0], r=R, kc=R * .1, depth=.3)
        for j, y in enumerate((top - HL * 2.9, top - HL * 3.6)):
            P.D.ray([x0 - R * .3, y, 0], [1, 0, 0], HL * .16, R * 1.3, "@mark", along=[0, 1, 0], r=R, kc=R * .06, depth=.3)
        yc = top - HL * 1.45
        # (the monocled: one pale ring, dark-centred)
        for col, f in (("@mark", 1.3), ("@spec", 1.0), ("@mark", .45)):
            P.D.ray([x0, yc, 0], [-1, 0, 0], HL * .38 * f, R * .6 * f, col, along=[0, 1, 0], r=R, when="mono", kc=R * .05, depth=.22)
        # faint dark crossbands down the body
        s = sB + R * 2; k = 0
        while s < P.C[-1]["s"] - R * 2:
            r = P.r_at(s); P.spot(s, 0, r * .25, r * 1.0, "@mark", kc=r * .2); s += r * 4.5
    return sp, o, pat, hood

# ======================================================================================================================
@species
def slowworm():
    # SLOW WORM (Anguis fragilis): a LEGLESS LIZARD, 42 cm, round and the same thickness from the head to near the tail's
    # end (the tail half of it, ending blunt); a small lizard's head NO WIDER THAN THE BODY, no neck, eyelids, a short
    # notched tongue; SMOOTH GLOSSY scales in rows (it shines like metal), bronze-copper above
    sp = dict(name="slowworm", L=.42, R=.0068, HL=.017, asp=.95, end=None, pat="rowscales", patScale=1.6,
              prof=prof((0, .35), (.02, .6), (.04, .84), (.07, .97), (.1, 1), (.55, 1), (.8, .93), (.93, .78), (.98, .56), (1, .4)),
              headings=[18, 6, -16, -6, 16, 10, -6], headY=.4, wet=.45, Lb=.12, segw=[1, 1, 1, 1, 1, 1, 1], wave=12, speed=.45, neckIn=.4, k=.4,
              colors={"body": "#a8784a", "head": "#a27448", "belly": "#3a2e26", "chin": "#5a4a3a", "mark": "#2a1e16", "side": "#4a3424", "blue": "#3a6ab8",
                      "mouth": "#2a1e16", "tongue": "#4a2a26", "eye": "#b8702e"},
              params={"stripe": True, "flank": True, "blue": False},
              coats=[{"name": "female"},
                     {"name": "male", "params": {"stripe": False, "flank": False}, "body": "#9a8466", "head": "#928062", "belly": "#4a4038", "side": "#8a7458"},
                     {"name": "blue-spotted male", "params": {"stripe": False, "flank": False, "blue": True}, "body": "#8a7a62", "head": "#84745c", "belly": "#4a4038", "side": "#7a6a52"},
                     {"name": "juvenile", "body": "#d8c08a", "head": "#cdb47e", "side": "#1e1612", "belly": "#141010", "mark": "#141010"}],
              about="SCULPTED (2026-11-21, code/tools/creaturegen/rework/herps/snakes.py): the SLOW WORM, Anguis fragilis, a LEGLESS LIZARD 42 cm long and "
                    "1.3 cm thick, round and the same girth from the head nearly to the tail's end (the tail half of it, ending blunt); a small "
                    "lizard's head no wider than the body, no neck, the snout short and rounded, small eyes WITH EYELIDS, a short notched tongue; "
                    "SMOOTH GLOSSY scales in rows (row scales, wet), bronze-copper above; the female with a thin dark line down the spine and dark "
                    "flanks and belly, the male plain grey-bronze, some with blue spots; the young gold above, black below. A slow sinuous crawl.")
    o = dict(w=.37, h=.14, sn=.22, snl=.85, snx=.78, brow=.0, eye=(.62, .06, .05), pupil="round", plates=False, sink=.55, nostril=(.94, .02))
    def lizard_head(P):
        # (the anguid head: a blunt cone running straight on into the body, the crown flat, the jaw line low)
        E = head(P, o)
        P.SH[:] = [q for q in P.SH if q["id"] not in ("temple",)]
        P.eye["lid"] = "@head"; P.eye["socket"] = 1.15
    def pat(P):
        HL = P.HL; head_marks(P, o); R = P.R; tip = P.C[-1]["s"]
        belly(P, HL * .9, tip - R * .5, w=1.5)
        # the dark flanks (the female's): a band low on each side, its upper edge sharp
        s = HL * .9
        while s < tip - R:
            st = R * 3
            for sg in (1, -1): P.stroke([(s, sg * 118), (s + st * .5, sg * 118), (s + st, sg * 118)], R * 1.5, "@side", when="flank", kc=R * .08)
            s += st * .92
        P.stroke([(HL * 1.0 + i * (tip - HL * 1.5) / 60, 0) for i in range(61)], R * .4, "@mark", when="stripe", kc=R * .06)
        rng = random.Random(2)
        s = HL * 2
        while s < P.L * .55:
            P.spot(s, rng.choice((-1, 1)) * rng.uniform(20, 70), R * .22, R * .2, "@blue", when="blue"); s += R * rng.uniform(.8, 1.6)
    return sp, o, pat, lizard_head

# ======================================================================================================================
def build(name):
    sp, o, pat, extra = SPECIES[name]()
    P = Snake(sp)
    def hd(P_):
        if name == "slowworm": extra(P_)
        else: head(P_, o)
    ex = None if name == "slowworm" else extra
    sp["eyes"] = lambda P_: P_.eye
    P.write(hd, pat, ex)

if __name__ == "__main__":
    for n in (sys.argv[1:] or list(SPECIES)): build(n)
