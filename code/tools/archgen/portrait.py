# PORTRAIT HEADS AT MONUMENT SCALE (2026-12-22, Mount Rushmore): a real person's head carved large -- drawn in lofts as
# figure.py draws a statue, in HEAD UNITS (y 0 the chin's foot, 1 the crown; z forward from the skull's middle; x the
# sitter's own left), set at its true size by one scale and turned by one yaw; tipped back or forward by a `lean` baked
# into every part (a raised chin, a bowed head). What is built is only what reads from a viewing terrace hundreds of
# metres off: the mass of the skull and face, the BROW RIDGE over set-back eyes (carved as hollows round a peg of stone
# that catches the light: the eyes' "pupils"), the nose standing out from the face, the line of the mouth between two
# lips, the chin, the jaw, the cheekbones, the ears; then the man's own: his hair (a wig rolled over the ears, hair swept
# back in waves, short hair, a thick shock), a beard along the jaw, a moustache, spectacles' rims, a coat's collar and
# lapels, a neck. Every proportion has a default and a PORTRAIT dict overrides it (see SITTERS for four).
#     from portrait import portrait_head, SITTERS
#     names = portrait_head(D.add, (x, y, z), 18.0, yaw, SITTERS["lincoln"], prefix="lincoln ", lean_deg=3)
# Returns the parts' names; `.eyes` (the socket parts, to be shaded darker) on the returned list.
import math
from figure import Figure
from kit import r4

# the proportions (head units) and the features of a sitter; every key optional
DEFAULT = {"fw": 1.0, "jw": 1.0, "cw": 1.0, "depth": 1.0,   # face, jaw, cheek widths; the face's depth
           "brow": .045, "brow_y": .6, "eye_y": .5, "eye_set": .0,     # brow ridge's thickness and level; eyes set deeper
           "nose": (.31, .46, .06, .05),                    # tip's y, tip's z, tip's half width, wing half height
           "bridge": .43, "nose_hook": 0.0,                 # the bridge's z under the brow; a bump on the bridge
           "mouth_y": .23, "mouth_w": .1, "lips": .03,      # the mouth's level, half width, the lips' thickness
           "chin": (.08, .36, .11, .08),                    # y, z, half width, half depth
           "cheekbone": .03,                                # cheekbones' standing out (hollow cheeks: a narrow cw)
           "ear": (.47, .12), "hair": "short", "beard": None, "moustache": None, "glasses": False, "collar": None,
           "neck": (.22, .28), "hair_dx": 0.0}              # neck's half width and depth; the hair's mass shifted (to the sitter's left: +)

SITTERS = {
    # GEORGE WASHINGTON (after Houdon's bust and Stuart's portraits): the broad, square face, a heavy straight nose, the
    # firm set mouth with a long upper lip, the strong round chin; the hair of the 1780s swept up and back from a high
    # forehead and ROLLED over the ears; the coat's collar and lapels and the cravat roughed out below the chin
    "washington": {"fw": 1.04, "jw": 1.14, "cw": 1.04, "brow": .05, "nose": (.31, .475, .062, .05), "bridge": .44, "mouth_y": .225,
                   "mouth_w": .095, "lips": .026, "chin": (.075, .36, .12, .07), "hair": "wig", "collar": "coat", "neck": (.24, .3)},
    # THOMAS JEFFERSON (after Houdon's bust): a long, smooth face, the chin raised, a long straight nose, full lips,
    # a pointed chin; the hair full and swept back in waves, curled at the temples; the long neck in a stock
    "jefferson": {"fw": .95, "jw": .86, "cw": .95, "brow": .04, "nose": (.315, .47, .055, .045), "bridge": .435, "mouth_y": .23,
                  "lips": .034, "chin": (.08, .355, .08, .065), "hair": "swept", "neck": (.21, .26)},
    # THEODORE ROOSEVELT: a broad, round, fleshy face, the eyes deep under a heavy brow, the PINCE-NEZ's rims (carved as
    # the rims' line on the cheeks and the bridge over the nose), the thick walrus MOUSTACHE over the mouth; short hair
    "roosevelt": {"fw": 1.05, "jw": 1.04, "cw": 1.08, "depth": .97, "brow": .055, "eye_set": .012, "nose": (.315, .455, .065, .05),
                  "mouth_y": .215, "chin": (.08, .355, .115, .08), "cheekbone": .035, "hair": "short", "moustache": "walrus", "glasses": True,
                  "neck": (.25, .3)},
    # ABRAHAM LINCOLN: the long, gaunt face, high cheekbones over HOLLOW cheeks, a heavy brow over deep-set eyes, a large
    # nose, a wide mouth with the lower lip standing out, large ears; the BEARD along the jaw and over the chin with the
    # upper lip shaved; the hair thick and unruly
    "lincoln": {"fw": .84, "jw": .9, "cw": .8, "brow": .066, "brow_y": .61, "eye_set": .035, "nose": (.31, .47, .06, .05), "bridge": .44,
                "nose_hook": .01, "mouth_y": .225, "mouth_w": .115, "lips": .033, "chin": (.08, .345, .1, .07), "cheekbone": .07,
                "ear": (.47, .14), "hair": "shock", "hair_dx": -.035, "beard": "chin curtain", "neck": (.21, .26)},
}


def portrait_head(add, chin, H, yaw, spec, prefix="", lean_deg=0.0, sides=22, about=None, core=False):
    """the head of `spec` (a SITTERS entry or a dict like DEFAULT), its chin's foot at `chin` (x, y, z) in the building,
    H from chin to crown, its face toward the building's (sin yaw, cos yaw); `lean_deg` > 0 tips it back (the chin raised)
    about the chin, < 0 bows it. add: Doc.add. Returns the names, with `.eyes` the sockets' names
    (2026-12-22, the Statue of Liberty) `core=True`: the skull's and the neck's lofts are NOT drawn -- the caller skins
    them into a body of its own (a hollow statue walked up inside, its head one skin with its neck and its robe); the
    rows the features are set on come back as `.rows` [(y, v, a, b front, b back)] and `.nn` (y -> n), head units. A
    spec's `rows` replaces the skull's rows (a jaw that runs into the neck); its `ear` None leaves the ears out (under
    hair)"""
    S = {**DEFAULT, **spec}
    fwd = (math.sin(yaw), math.cos(yaw))
    lean = {"deg": r4(abs(lean_deg)), "toward": [r4(-fwd[0] if lean_deg > 0 else fwd[0]), r4(-fwd[1] if lean_deg > 0 else fwd[1])],
            "at": [r4(c) for c in chin]} if abs(lean_deg) > 1e-6 else None
    def add_(n, d, about=None):
        # (every feature is one rock with the head: what stands out of it -- a jaw, a nose, a brow -- is no overhang)
        # (and no ledge of it -- a shoulder under the hair, a collar under the chin -- is a floor: `flatRoof`)
        d = {**d, "flatRoof": True, **({"lean": lean} if lean else {}), **({} if n.endswith((" head", " neck", " shoulders")) else {"cantilever": True})}
        return add(n, d, about)
    F = Figure(add_, chin, H, yaw=yaw, prefix=prefix)
    fw, jw, cw, dp = S["fw"], S["jw"], S["cw"], S["depth"]
    nw, nd = S["neck"]
    eyes, shade = [], []   # (the sockets; lines to be shaded dark)
    # THE SKULL AND THE FACE: rows (y, v, a, bfront, bback) -- the front a flat-ish mask, the back a round skull
    rows = [(0.0, .27, .11 * jw, .08, .08), (.07, .18, .21 * jw, .2, .2), (.15, .1, .27 * jw, .3, .3), (.26, .04, .3 * cw, .36 * dp, .36),
            (.38, .02, .315 * cw, .372 * dp, .38), (.5, 0, .33 * fw, .385 * dp, .4), (.62, -.01, .335 * fw, .41 * dp, .42), (.75, -.03, .32 * fw, .4 * dp, .42),
            (.87, -.05, .27 * fw, .35, .37), (.95, -.06, .18 * fw, .25, .26), (1.0, -.065, .05, .07, .07)]
    if S.get("rows"): rows = [tuple(r) for r in S["rows"]]
    NN = lambda y: 2.6 if y < .8 else 2.1        # (the face's front flatter than the skull)
    # THE NECK, down into the rock
    if not core:
        F.body("neck", [(-.6, 0, -.1, nw * 1.6, nd * 1.3), (-.35, 0, -.08, nw * 1.05, nd), (-.05, 0, -.06, nw, nd * .95), (.15, 0, -.04, nw * .95, nd * .9)], sides=12)
        # (the neck first, on the rock; the skull and the face on it; every feature then on the face)
        F.body("head", [(y, 0, v, a, bf, NN(y), a, bb) for y, v, a, bf, bb in rows], sides=sides,
               about=about or "the HEAD: the skull and the face's mask")
    def front(y, x=0.0):
        """the mask's front (z) at height y, x across: its superellipse there"""
        for r0, r1 in zip(rows, rows[1:]):
            if r0[0] <= y <= r1[0]:
                t = (y - r0[0]) / (r1[0] - r0[0])
                v, a, b = (r0[k] * (1 - t) + r1[k] * t for k in (1, 2, 3)); n = NN(y)
                q = min(1.0, abs(x) / a) ** n
                return v + b * (1 - q) ** (1 / n)
        return rows[-1][1]
    ey, by_ = S["eye_y"], S["brow_y"]
    # THE BROW RIDGE over the eyes: a ridge across the forehead, mostly sunk in it, heaviest over the eyes' outer halves
    bt = S["brow"]; fz = lambda x: front(by_, x)
    F.tube("brow", [(-.29, by_ - .035, fz(.29) - bt * .5, bt * .4), (-.2, by_ - .005, fz(.2) - bt * .6, bt * 1.2, bt), (-.08, by_, fz(.08) - bt * .55, bt * 1.1, bt * .9),
                    (0, by_ - .02, fz(0) - bt * .7, bt * .9, bt * .75),
                    (.08, by_, fz(.08) - bt * .55, bt * 1.1, bt * .9), (.2, by_ - .005, fz(.2) - bt * .6, bt * 1.2, bt), (.29, by_ - .035, fz(.29) - bt * .5, bt * .4)], sides=10, n=2.0,
           about="the BROW RIDGE, heavy over the set-back eyes")
    # THE EYES: hollows in shadow under the brow, the PUPIL a peg of granite left standing in each (it catches the light)
    ez = front(ey, .125) - .03 - S["eye_set"]
    eyes.append(F.blob("eyes", [(-.125, ey, ez), (.125, ey, ez)], .07, .034, .03, sides=10,
                       about="the eyes, carved as hollows under the brow"))
    pz = ez + .032 + S["eye_set"] * .7        # (in a deep socket the shaft stands the further out)
    F.blob("pupils", [(-.12, ey, pz), (.12, ey, pz)], .018, .018, .028 + S["eye_set"] * .3, sides=6,
           about="the PUPILS: a peg of stone left in each eye, catching the light (Borglum's trick)")
    # CHEEKBONES, sunk in the face but for a gaunt man's
    cb_ = S["cheekbone"]
    F.blob("cheekbones", [(-.2, ey - .085, front(ey - .085, .2) - .07 + cb_ * .5), (.2, ey - .085, front(ey - .085, .2) - .07 + cb_ * .5)], .1, .06, .06, sides=10)
    # THE MUZZLE: the mouth's ground standing forward of the cheeks, round over the teeth
    F.blob("muzzle", [(0, S["mouth_y"] + .01, front(S["mouth_y"]) - .075)], .15, .11, .09, sides=12)
    # THE NOSE: from the bridge between the eyes out and down to its tip, the wings either side
    ty, tz, tw, wh = S["nose"]; br = S["bridge"]; hk = S["nose_hook"]
    # (each section deep enough that its back is in the face: the nose one with it from the brow to the tip)
    F.body("nose", [(ty - .03, 0, tz - .06, tw * .7, .045, 2.0), (ty, 0, tz - .025, tw, .06, 2.0), (ty + .06, 0, tz - .035 + hk * .3, tw * .75, .065, 2.0),
                    ((ty + by_) / 2, 0, (tz + br) / 2 - .045 + hk, .045, .065, 2.0), (by_ - .04, 0, br - .045, .043, .065, 2.0), (by_, 0, br - .075, .05, .06, 2.0)],
           sides=12, smooth=2, about="the NOSE standing out from the face")
    F.blob("nostrils", [(-.05, ty + .01, max(tz - .065, front(ty, .05) - .005)), (.05, ty + .01, max(tz - .065, front(ty, .05) - .005))], .04, wh * .65, .035, sides=8)
    # THE MOUTH: two lips, the line between them in shadow
    my, mw, lp = S["mouth_y"], S["mouth_w"], S["lips"]
    mz = front(my) + .012
    F.blob("upper lip", [(0, my + lp * .7, mz - lp * .9 - .004)], mw, lp * .75, lp * .9, sides=12)
    F.blob("lower lip", [(0, my - lp * .85, mz - lp * .85)], mw * .85, lp * .9, lp, sides=12, about="the line of the mouth between the lips")
    # THE CHIN and the jaw running back to the ear
    cy, cz, ca, cb = S["chin"]
    F.blob("chin", [(0, cy + .015, cz - .035)], ca, cy + .015, cb, sides=12)
    for s in (-1, 1):
        F.tube(f"jaw {'rl'[s > 0]}", [(s * .07, .06, cz - .02, .055), (s * .2 * jw, .15, .2, .045), (s * .27 * jw, .3, .03, .032)], sides=6)
    er, eh = S["ear"] or (0.0, 0.0)
    # THE HAIR, by the man
    hair = S["hair"]
    def hair_body(H_, about):
        F.body("hair", [(y, S["hair_dx"], v, a, bf, 2.1, a, bb) for y, v, a, bf, bb in H_], sides=sides, about=about)
    if hair == "wig":
        hair_body([(.42, -.13, .345 * fw, .16, .43), (.58, -.09, .36 * fw, .3, .45), (.74, -.06, .35 * fw, .37, .45), (.87, -.06, .3 * fw, .36, .41),
                   (.96, -.065, .2 * fw, .27, .31), (1.03, -.07, .06, .08, .08)],
                  "the HAIR of the 1780s: swept up and back from the high forehead, tied behind")
        F.blob("rolls", [(-.335 * fw, .5, -.03), (.335 * fw, .5, -.03)], .075, .12, .17, sides=10,
               about="the ROLLED CURLS over the ears, one rounded mass a side")
    elif hair == "swept":
        hair_body([(.38, -.14, .35 * fw, .14, .45), (.55, -.1, .375 * fw, .29, .48), (.72, -.06, .365 * fw, .375, .48), (.86, -.05, .31 * fw, .37, .43),
                   (.96, -.06, .21 * fw, .28, .33), (1.04, -.065, .07, .09, .09)], "the HAIR full and swept back in waves")
        F.tube("hair wave", [(-.3 * fw, .74, .13, .05), (-.15, .85, .3, .065), (.02, .89, .335, .07), (.18, .85, .29, .065), (.31 * fw, .74, .11, .05)],
               sides=8, n=2.0, about="the single wave of hair swept back off the forehead")
    elif hair == "short":
        hair_body([(.55, -.08, .345 * fw, .25, .43), (.72, -.05, .34 * fw, .375, .435), (.86, -.05, .29 * fw, .365, .39), (.95, -.06, .195 * fw, .27, .29),
                   (1.02, -.065, .06, .08, .08)], "the short hair")
    elif hair == "shock":
        hair_body([(.45, -.12, .35 * fw, .18, .44), (.62, -.08, .37 * fw, .31, .47), (.78, -.05, .365 * fw, .385, .47), (.9, -.05, .32 * fw, .38, .43),
                   (.99, -.06, .23 * fw, .3, .34), (1.06, -.065, .08, .1, .1)], "the HAIR thick and unruly")
    # THE BEARD along the jaw and over the chin, the upper lip shaved
    if S["beard"] == "chin curtain":
        F.body("beard", [(-.1, 0, .22, .1, .08, 2.0, .1, .1), (-.02, 0, .19, .2, .25, 2.2, .2, .24), (.08, 0, .1, .28, .345, 2.3, .28, .3),
                         (.17, 0, .05, .32, .345, 2.3, .32, .34), (.27, 0, .01, .34, .31, 2.3, .34, .38), (.38, 0, -.02, .345, .18, 2.2, .345, .38),
                         (.46, 0, -.04, .34, .1, 2.1, .34, .38)], sides=sides, about="LINCOLN's BEARD along the jaw and over the chin, the lip shaved")
    # THE MOUSTACHE over the mouth
    if S["moustache"] == "walrus":
        my2 = my + .045; mf = lambda x: front(my2, x)
        F.tube("moustache", [(-.16, my - .02, mf(.16) - .012, .035), (-.085, my2, mf(.085) + .016, .058, .045), (0, my2 + .01, mf(0) + .026, .058, .045),
                             (.085, my2, mf(.085) + .016, .058, .045), (.16, my - .02, mf(.16) - .012, .035)], sides=8, about="the thick, bushy WALRUS MOUSTACHE")
    # THE SPECTACLES' RIMS, a ring round each eye, and their bridge
    if S["glasses"]:
        rz = front(ey) + .01
        for s in (-1, 1):
            ring = []
            for k in range(14):
                c, sn = math.cos(2 * math.pi * k / 14), math.sin(2 * math.pi * k / 14)
                x = s * .13 + .075 * c
                ring.append(F.world(x, ey + .075 * sn, front(ey, s * .13) + .012))      # (a flat round rim: the pince-nez's lens)
            t = .016 * H
            add_(f"{prefix}spectacles {'rl'[s > 0]}", {"type": "sweep", "closed": True, "step": r4(.4 * H / 18), "pitch": True,
                                                       "profile": [[-t, -t], [t, -t], [t, t], [-t, t]], "path": [[r4(c) for c in p] for p in ring]},
                 "the PINCE-NEZ's rims, carved as a ring round each eye" if s < 0 else None)
            F.names.append(f"{prefix}spectacles {'rl'[s > 0]}")
        F.tube("spectacles bridge", [(-.056, ey + .01, front(ey, .13) + .012, .016), (0, ey + .025, rz + .012, .016), (.056, ey + .01, front(ey, .13) + .012, .016)], sides=6)
    # THE COLLAR: a coat's collar and lapels with the cravat (Washington), or a stock round the neck (Jefferson)
    if S["collar"] == "coat":
        # (roughed out as Borglum left it: solid masses fused into the rock, no loose loops -- the shoulders' slope down
        #  to the sitter's right into the shelf, the collar's band round the neck, a lapel, the cravat's knot)
        F.body("shoulders", [(-1.0, -.18, -.08, .7, .42), (-.7, -.14, -.07, .6, .4), (-.45, -.1, -.06, .46, .37), (-.27, -.05, -.06, .32, .33)], sides=14,
               about="the shoulders and the coat roughed out under the head, sloping away into the rock")
        F.body("collar", [(-.34, 0, -.03, .33, .36, 2.4), (-.2, 0, -.03, .31, .35, 2.4), (-.06, 0, -.05, .27, .31, 2.4)], sides=14,
               about="the coat's COLLAR, a band round the neck")
        F.body("lapel", [(-.72, -.16, .2, .1, .15, 1.4), (-.48, -.13, .24, .11, .13, 1.4), (-.3, -.1, .24, .08, .1, 1.4)], sides=8,
               about="the coat's LAPEL, its edge a sharp ridge")
        shade.append(F.body("collar shadow", [(-.31, 0, -.03, .345, .378, 2.4), (-.27, 0, -.03, .345, .378, 2.4)], sides=14,
                            about="the shadow line under the collar's band"))
        F.blob("cravat", [(0, -.22, .25)], .11, .1, .08, sides=10, about="the cravat's knot under the chin")
    elif S["collar"] == "stock":
        F.tube("stock", [(-.2, -.16, -.04, .04), (-.12, -.19, .14, .05), (0, -.2, .19, .05), (.12, -.19, .14, .05), (.2, -.16, -.04, .04)], sides=8,
               about="the high collar and stock round the neck")
    if S["ear"]:
        F.blob("ears", [(-.318 * fw, er, -.04), (.318 * fw, er, -.04)], .045, eh, .075, sides=8)     # (half sunk in the skull)
    out = Names(F.names, [prefix + "eyes"], shade)
    if core: out.rows, out.nn = rows, NN
    return out


class Names(list):
    """the head's parts' names; `.eyes` its sockets; `.shade` the parts carved as dark lines (to be shaded darker)"""
    def __init__(self, names, eyes, shade=()):
        super().__init__(names); self.eyes = eyes; self.shade = list(shade)
