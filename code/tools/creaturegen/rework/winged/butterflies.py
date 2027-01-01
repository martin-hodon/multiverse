# butterflies.py (2026-11-21): the BUTTERFLIES AND MOTHS on insectlib.py + wlib.py. `python3 butterflies.py [names]`
# (none: all) writes assets/creatures/others/<name>.json whole (NOT indexed: NEW.txt lists them). Body lengths as ever
# (x forward, y up, z left, the body -- head to abdomen tip -- 1 long; Bug(L) the metres).
#
# THE PLAN OF A BUTTERFLY: a small round head that is mostly its two compound eyes, two hairy LABIAL PALPS jutting
# forward under it, the PROBOSCIS coiled like a watch spring between them, two long thin ANTENNAE ending in CLUBS; a
# furry thorax carrying four great wings and the legs (the brush-foots -- admirals, peacocks, tortoiseshells,
# emperors, fritillaries -- walk on FOUR, their forelegs shrunk to hairy brushes held up against the chest; swallowtails
# and whites on six); a slender abdomen. AT REST HERE: basking, the wings spread open flat (a slight V), the forewing
# drawn forward over the hindwing's front edge, so the upperside's pattern shows. Each wing is ONE fin sheet (its
# underside's ground below, the upperside's above: `inner` on the face looking up), and its painting -- the very
# painting the game's 2D butterflies wear (assets/butterflies/<species>.json, butterflies.js; ported in wlib.paint) --
# laid over it layer by layer as thin sheets: bands, veins, spots, eyespots ring by ring, the fringe. The wings ride a
# bone each side that beats (about the body's axis) in the variant "flying" (param fly).
#
# MOTHS rest otherwise: the noctuid with its forewings folded back ROOF-LIKE over the body (the hindwings hidden under
# them), the hawkmoth with its long narrow forewings swept back flat into a delta over its spindle body.
import sys, math, json
sys.path.insert(0, __import__("os").path.dirname(__file__))
from wlib import *

SPECIES = {}
def species(f): SPECIES[f.__name__.replace("_", "-")] = f; return f
TAIL = (" Written whole by code/tools/creaturegen/rework/winged/butterflies.py on insectlib.py + wlib.py (each wing one sheet, its "
        "upperside's painting laid on it as thin sheets in layers -- the 2D butterflies' own paintings, assets/butterflies/; the "
        "wings beat in the variant \"flying\").")

class Palette:
    """colours -> keys of the species' colour table (so a coat can recolour a painted spot by its name)"""
    def __init__(self, b, names=None):
        self.b, self.names, self.map = b, {k.lower(): v for k, v in (names or {}).items()}, {}
    def __call__(self, hexc):
        hexc = hexc.lower()
        if hexc not in self.map:
            k = self.names.get(hexc) or f"w{len(self.map)}"
            self.map[hexc] = k; self.b.colors.setdefault(k, hexc)
        return "@" + self.map[hexc]

# ---- the shapes the 2D butterflies have not got (moths) ----------------------------------------------------------------
MOTH_SHAPES = {
    "noctuid": {"fore": {"from": 72, "to": 118, "veins": 9, "R": [[72, .98], [80, 1.0], [92, .9], [104, .74], [112, .62], [118, .5]]},
                "hind": {"from": 96, "to": 188, "veins": 8, "R": [[96, .5], [112, .64], [132, .7], [152, .66], [170, .56], [182, .46], [188, .38]]},
                "hindRoot": [-.04, 0]},
    "sphingid": {"fore": {"from": 76, "to": 116, "veins": 9, "R": [[76, 1.0], [80, 1.04], [86, .98], [96, .76], [106, .52], [112, .42], [116, .34]]},
                 "hind": {"from": 100, "to": 180, "veins": 8, "R": [[100, .4], [114, .5], [130, .52], [148, .48], [164, .38], [174, .3], [180, .24]]},
                 "hindRoot": [-.03, 0]},
}

def proboscis(b, c, r0, turns=2.2, col="@palp", y_up=True):
    """the coiled tongue: a flat spiral in the body's middle plane under the head"""
    pts = []; n = int(turns * 14)
    for i in range(n + 1):
        t = i / n; a = -math.pi / 2 + turns * 2 * math.pi * t
        r = r0 * (1 - .78 * t)
        pts.append([c[0] + r * math.cos(a), c[1] + r * math.sin(a), 0, r0 * .16 * (1 - .5 * t)])
    pts[-1][3] = 0
    pts.insert(0, [c[0] - .03, c[1] + r0 * 1.2, 0, r0 * .17])
    b.horn("proboscis", pts, col, bone="head", mirror=False, sides=5)

def lepid(name, L, colors, about, coats=None, variants=None, *, y=.2, thorax=None, abd=None, head=None, eye=None,
          ant_len=.75, club=.028, ant_r=.009, fore_brush=True, legs=None, hair=.9, palps=True, tris=(16000, 3600)):
    """the body of a butterfly or a moth (no wings): head, eyes, palps, tongue, antennae, thorax, abdomen, legs"""
    b = WBug(name, L, colors, about + TAIL, coats=coats, variants={**(variants or {}), "flying": {"params": {"fly": True}}},
             params={"fly": False}, legLen=.3, tris=tris)
    TH = thorax or ([.25, y + .015, 0], [.15, .105, .1])
    HD = head or ([.43, y + .01, 0], [.06, .075, .075])
    b.trunk(body=[TH[0][0], TH[0][1]], head=[HD[0][0] - .04, HD[0][1]], abdomen=[TH[0][0] - TH[1][0] * .85, y], r=.08)
    b.head_at, b.head_r = HD[0], .12
    b.ell("thorax", *TH, "@thorax", k=.03, hair=hair)
    b.ell("collar", [TH[0][0] + TH[1][0] * .8, TH[0][1] + .01, 0], [.05, .075, .075], "@thorax", k=.02, hair=hair)
    A = abd or [[TH[0][0] - TH[1][0] * .6, y, 0, .075, 1.05], [-.02, y - .01, 0, .08, 1.0], [-.26, y - .02, 0, .065, 1.0], [-.44, y - .03, 0, .038, 1.0], [-.5, y - .03, 0, .015, 1.0]]
    b.sweep("abdomen", A, "@abdomen", bones=["abdomen"], k=.02, hair=hair * .7)
    b.ell("head", *HD, "@head", k=.02, bone="head", hair=hair)
    E = eye or ([HD[0][0] + .01, HD[0][1] + .015, HD[1][2] * .62], [.05, .06, .05])
    b.eye(*E)
    hx, hy = HD[0][0], HD[0][1]
    if palps:   # (the labial palps: two hairy blades jutting forward and up under the face)
        b.horn("palp", [[hx + .01, hy - .05, .018, .022], [hx + .07, hy - .045, .024, .026], [hx + .12, hy - .015, .022, .02], [hx + .145, hy + .03, .016, 0]],
               "@palp", bone="head", mirror=True, sides=6, aspect=1.6)
        proboscis(b, [hx + .04, hy - .085, 0], .032)
    # antennae: from the crown, forward, up and apart, each ending in a club
    s = [hx + .005, hy + .07, .03]
    d = nrm([.62, .62, .34])
    b.antenna("club", [s, add(s, d, ant_len * .35), add(add(s, d, ant_len * .7), [0, -.02, .02]), add(add(s, d, ant_len), [0, -.05, .04])],
              ant_r, "@ant", n=24, club=4, cr=club, wave=6, speed=.5, tip="@antTip")
    # legs: hips under the thorax; brush-foots carry their forelegs folded up under the chest
    hipy = TH[0][1] - TH[1][1] * .55
    if legs is None:
        legs = six((.3, .24, .17), hipy, (.035, .045, .045), [(.14, .16, .14), (.17, .2, .16), (.18, .22, .17)], [(.018, .014, .009)] * 3,
                   yaws=(45, -2, -38), rise=(30, 32, 30))
    if fore_brush:   # (the shrunken foreleg: a hairy brush held against the chest, off the ground)
        H = [.33, hipy, .03]; K = add(H, [.05, -.04, .035]); A2 = add(K, [.07, .01, .0]); F = add(A2, [.02, .015, -.005])
        legs[0] = dict(hip=H, knee=K, ankle=A2, foot=F, rf=.02, rt=.017, rta=.012, tarsi=1, claw=.001, col="@thorax", swing=3, lift=2)
    b.legs(legs, speed=1.2, swing=10, lift=10)
    return b

def lay_wing(b, pal, which, prof, plane, side, bone, lift0, step, tail=None, under="#555555", n=48, rim=None):
    """a wing (fin sheet) and its upperside painting as stacked thin sheets; returns the top lift used"""
    ground, polys = paint(side, prof, tail_colour=tail)
    outline = prof.outline(64)
    rootp = [prof.xy(prof.frm, .05), prof.xy(prof.to, .05)]
    q = b.membrane(f"{which}Wing", plane, outline, pal(under), bone, root=rootp, thick=.003, n=n, across=6, face=plane.n, inner=pal(ground))
    if rim: q["rim"] = rim[0]; q["rimColor"] = pal(rim[1])
    lift = lift0
    for i, (poly, col) in enumerate(polys):
        lift += step
        b.sheet(f"{which}P{i}", plane, poly, pal(col), bone, lift=lift)
    return lift

def butterfly_wings(b, sp_side_upper, fore, hind, hindRoot, o, s, pal, dihedral=8, under=("#444444", "#444444"), tail=None,
                    flap=55, speed=4.0, rims=(None, None), sweep=0.0):
    """basking: both wings of a side in one plane (a slight V), the forewing over the hindwing's front edge"""
    out = rot_axis([0, 0, 1], [1, 0, 0], -dihedral)
    fwd = rot_y([1, 0, 0], sweep); out = rot_y(out, sweep)
    b.wingbones("wing", o, deg=flap, speed=speed)
    step, base = .0007, .0024
    hp = Plane(add(o, [hindRoot[0] * s, -.004, 0]), fwd, out, s)
    top = lay_wing(b, pal, "hind", hind, hp, sp_side_upper["hind"], "wingL", base, step, tail=tail, under=under[1], rim=rims[1])
    fp = Plane(add(o, [0, top + .004, 0]), fwd, out, s)
    lay_wing(b, pal, "fore", fore, fp, sp_side_upper["fore"], "wingL", base, step, under=under[0], rim=rims[0])
    return fp, hp

def from_2d(name, src, L, colors, about, coats=None, override=None, keys=None, **kw):
    """a butterfly whose painting is the 2D one's (assets/butterflies/<src>.json), with any layers overridden"""
    d, shapes = load_butterfly(src)
    if override: d = override(json.loads(json.dumps(d)))
    fore, hind, hr = resolve_species(d, shapes)
    return d, Prof(fore), Prof(hind), hr

def finish(b, d, fp, hp, hr, L, span, o, pal, under, tail=None, **kw):
    # the wing length (fore-lengths) from the span: the forewing's outermost reach + the root's offset
    reach = max(p[1] for p in fp.outline(64))
    s = (span / 2 / L - o[2]) / reach
    butterfly_wings(b, d["upper"], fp, hp, hr, o, s, pal, under=under, tail=tail, **kw)
    return s

# ---------------------------------------------------------------------------------------------------------------------
# BUTTERFLY (the generic one: the RED ADMIRAL, Vanessa atalanta, span 6 cm, body 2 cm): velvet black-brown, an oblique
# scarlet band across each forewing, white spots at its apex, a scarlet border round the hindwing with black dots and a
# blue spot at its corner; a brush-foot (four walking legs); the body dark, hairy; antennae with pale-tipped clubs.
@species
def butterfly():
    d, fp, hp, hr = from_2d("butterfly", "red-admiral", 0, {}, "")
    b = lepid("butterfly", .02, {"thorax": "#2a2420", "abdomen": "#2a2420", "head": "#262020", "eye": "#3a3024", "palp": "#5a4a3a",
                                 "ant": "#1c1816", "antTip": "#d8cfa8", "leg": "#3a3028"},
              "A butterfly -- the red admiral (Vanessa atalanta), 6 cm across the wings, the body 2 cm: velvet black-brown wings, an oblique "
              "scarlet band across each forewing and white spots at its tip, a scarlet border round the hindwing dotted black with a blue spot "
              "at its corner; the underside of the hindwing a marbled bark. Basking with its wings spread flat. A brush-foot: it stands on four "
              "legs, the first pair shrunk to hairy brushes held against its chest.",
              coats=[{"name": "red admiral"}])
    pal = Palette(b, {"#d84a24": "red", "#1d1a1c": "ground", "#f4f1e8": "white"})
    finish(b, d, fp, hp, hr, .02, .06, [.3, .27, .05], pal, under=("#2a2428", "#6a5040"))
    b.save()

def under_of(d):
    u = d.get("under") or {}
    return ((u.get("fore") or {}).get("ground", "#444444"), (u.get("hind") or {}).get("ground", "#444444"))

def rows(**counts):
    """an override: spot layers (by wing and index) given n spots across the wing, or moved (a dict of keys)"""
    def f(d):
        for key, v in counts.items():
            w, i = key.split("_"); l = d["upper"][w]["layers"][int(i)]
            if isinstance(v, dict): l.update(v); [l.pop(k) for k in [k for k, x in v.items() if x is None]]
            else: l.pop("cells", None); l["n"] = v; l.setdefault("a", [.06, .94])
        return d
    return f

def basker(name, src, L, span, colors, about, names=None, coats=None, override=None, tail=None, o=(.3, .27, .05), painting=None, **kw):
    """a butterfly basking, wings spread, on the 2D species' painting (or a painting of its own)"""
    if painting:
        d, shapes = painting, load_butterfly("red-admiral")[1]
        fore, hind, hr = resolve_species(d, shapes); fp, hp = Prof(fore), Prof(hind)
    else:
        d, fp, hp, hr = from_2d(name, src, 0, {}, "", override=override)
    b = lepid(name, L, colors, about, coats=coats, **kw)
    pal = Palette(b, names)
    finish(b, d, fp, hp, hr, L, span, list(o), pal, under=under_of(d), tail=tail)
    b.save()

DARK = {"thorax": "#2a2420", "abdomen": "#2a2420", "head": "#262020", "eye": "#3a3024", "palp": "#5a4a3a", "ant": "#1c1816", "antTip": "#d8cfa8", "leg": "#3a3028"}

# PEACOCK (Aglais io, span 6 cm): maroon-red with a great peacock's EYE on each wing -- lilac, yellow and black on the
# forewing, blue ringed black and white on the hindwing; the wings' undersides almost black like charred bark.
@species
def peacock_butterfly():
    basker("peacock-butterfly", "peacock", .02, .06, DARK,
           "A peacock butterfly (Aglais io), 6 cm across the wings: maroon-red, with a great peacock's eye on each wing -- lilac, yellow and "
           "black on the forewing, blue ringed black on the hindwing; the forewing's costa barred black and cream; beneath almost black, like "
           "charred bark. A brush-foot: four walking legs, the first pair shrunk to brushes. Basking with its wings spread flat.",
           names={"#a12a22": "red", "#8b2420": "red2"}, coats=[{"name": "peacock"}])

# TORTOISESHELL (the small tortoiseshell, Aglais urticae, span 5 cm): bright orange-red, the costa barred black and
# yellow, a white spot near the tip, the hindwing's base dark, a row of blue lunules in the dark border of both wings.
@species
def tortoiseshell():
    basker("tortoiseshell", "small-tortoiseshell", .017, .05, {**DARK, "thorax": "#3a2a20", "abdomen": "#3a2a20"},
           "A tortoiseshell -- the small tortoiseshell (Aglais urticae), 5 cm across the wings: bright orange-red, the costa barred black and "
           "yellow, a white spot near the tip, the hindwing's base dark and hairy, a row of blue lunules in the dark border of both wings; "
           "beneath two-toned bark. A brush-foot (four walking legs). Basking, wings spread.",
           names={"#e0592a": "orange", "#4a7ad0": "blue"}, coats=[{"name": "small tortoiseshell"}], override=rows(fore_9=7, hind_2=6))

# SWALLOWTAIL (Papilio machaon, span 8 cm): yellow with black veins and bands, the forewing's base dusted black; a row
# of blue lunules on the hindwing, a red eye at its inner corner, a black TAIL; six walking legs.
@species
def swallowtail():
    basker("swallowtail", "swallowtail", .026, .08, {**DARK, "thorax": "#1c1816", "abdomen": "#2a2418", "antTip": "#2a2420"},
           "A swallowtail (Papilio machaon), 8 cm across the wings: yellow with black veins and bands, the forewing's base dusted black; a "
           "row of blue lunules across the hindwing's black border, a red eye at its inner corner and a black tail; the body black above "
           "with a yellow stripe along each side. Six walking legs. Basking, wings spread.",
           names={"#f0d448": "yellow", "#4f78c4": "blue", "#d8382a": "red"}, coats=[{"name": "swallowtail"}], tail="#1c1816", fore_brush=False,
           override=rows(fore_6=7, hind_4=6, hind_5={"cell": None, "at": .86, "t": .8, "r": .045}))

# BRIMSTONE (Gonepteryx rhamni, a male, span 6 cm): sulphur yellow, a small orange spot on each wing, the forewing's
# tip hooked like a leaf's; beneath leaf-green, veined. Six legs. Coat: the female (greenish white).
@species
def brimstone():
    basker("brimstone", "brimstone", .02, .06, {**DARK, "thorax": "#8a8a50", "abdomen": "#7a7a48", "head": "#8a7a50", "antTip": "#c8a060", "ant": "#8a5a3a", "leg": "#c8b060"},
           "A brimstone (Gonepteryx rhamni), a male 6 cm across the wings: sulphur yellow, a small orange spot in the middle of each wing, "
           "the forewing's tip hooked like a leaf's, the hindwing's edge pointed too; beneath leaf-green, veined like a leaf. Six walking "
           "legs. Basking, wings spread. Coat: the female (pale greenish white).",
           names={"#f0dc3a": "yellow", "#f2df4a": "yellow", "#e8d43a": "yellow"},
           coats=[{"name": "male"}, {"name": "female", "yellow": "#e4ecc8"}], fore_brush=False)

# CABBAGE-WHITE (the large white, Pieris brassicae, span 6 cm): white, the forewing's tip black; (the female with two
# black spots and a dash); beneath the hindwing pale yellow, dusted grey. Six legs.
@species
def cabbage_white():
    basker("cabbage-white", "cabbage-white", .02, .06, {**DARK, "thorax": "#3a3a3a", "abdomen": "#5a5a5a", "antTip": "#e8e4d8"},
           "A cabbage white -- the large white (Pieris brassicae), 6 cm across the wings: white, the forewing's tip black (the female with "
           "two black spots too); beneath the hindwing pale yellow, dusted grey; the body black, grey-haired. Six walking legs. Basking, "
           "wings spread.", coats=[{"name": "large white"}], fore_brush=False)

# PURPLE EMPEROR (Apatura iris, a male, span 7 cm): dark brown wings that flash PURPLE-BLUE in the light; a broken white
# band across both wings, white spots near the forewing's tip, a small orange-ringed eye at the hindwing's corner.
EMPEROR = {"shape": "nymphalid", "span": .07, "body": "#2a2220",
           "upper": {"fore": {"ground": "#2e2622", "layers": [
                                 {"type": "gradient", "t": [0, .7], "color": "#4a3c8a", "to": "#2e2622"},
                                 {"type": "spots", "t": .52, "r": .035, "color": "#f2eee4", "cells": [3, 4, 5, 6]},
                                 {"type": "spots", "t": .72, "r": .03, "color": "#f2eee4", "cells": [0, 1, 2]},
                                 {"type": "eye", "t": .78, "r": .045, "rings": ["#d8882a"], "pupil": "#141210", "cell": 7},
                                 {"type": "band", "t": [.93, 1.3], "color": "#241e1a"},
                                 {"type": "fringe", "color": "#e8e0d0", "alt": "#241e1a"}]},
                     "hind": {"ground": "#2e2622", "layers": [
                                 {"type": "gradient", "t": [0, .65], "color": "#4a3c8a", "to": "#2e2622"},
                                 {"type": "band", "t": [.56, .7], "color": "#f2eee4", "a": [.0, .72]},
                                 {"type": "eye", "t": .78, "r": .055, "rings": ["#d8882a", "#1c1612"], "pupil": "#141210", "at": .84},
                                 {"type": "spots", "t": .86, "r": .02, "color": "#c88a3a", "cells": [7, 8]},
                                 {"type": "band", "t": [.93, 1.3], "color": "#241e1a"},
                                 {"type": "fringe", "color": "#e8e0d0", "alt": "#241e1a"}]}},
           "under": {"fore": {"ground": "#a8784a"}, "hind": {"ground": "#a88a6a"}}}
@species
def purple_emperor():
    basker("purple-emperor", None, .025, .07, {**DARK, "antTip": "#c88a3a"},
           "A purple emperor (Apatura iris), a male 7 cm across the wings: dark brown wings that flash purple-blue in the light from their "
           "bases; a broken white band across both wings, white spots near the forewing's tip, a small orange-ringed black eye at the "
           "forewing's inner corner and another at the hindwing's; beneath warm brown and grey. A brush-foot (four walking legs). Basking, "
           "wings spread. Coat: the female (no purple, brown).",
           names={"#4a3c8a": "purple", "#2e2622": "ground"},
           coats=[{"name": "male"}, {"name": "female", "purple": "#3e3228"}], painting=EMPEROR)

# FRITILLARY (the dark green fritillary, Argynnis aglaja, span 5.5 cm): tawny ORANGE chequered with black -- rows of
# black spots and bars, chevrons round the margin, the bases dusky; beneath the hindwing green with SILVER spots.
FRIT = {"shape": "nymphalid", "span": .055, "body": "#3a2a1a",
        "upper": {"fore": {"ground": "#e08a30", "layers": [
                              {"type": "gradient", "t": [0, .3], "color": "#6a4a2a", "to": "#e08a30"},
                              {"type": "band", "t": [.24, .28], "color": "#1c1612", "a": [.0, .45]},
                              {"type": "band", "t": [.36, .4], "color": "#1c1612", "a": [.0, .6]},
                              {"type": "spots", "t": .52, "r": .03, "color": "#1c1612", "n": 6, "a": [.05, .95]},
                              {"type": "spots", "t": .7, "r": .026, "color": "#1c1612", "n": 7, "a": [.05, .95]},
                              {"type": "spots", "t": .86, "r": .028, "color": "#1c1612", "shape": "chevron", "n": 8, "a": [.04, .96]},
                              {"type": "band", "t": [.95, 1.3], "color": "#1c1612"},
                              {"type": "fringe", "color": "#f0e4c8", "alt": "#1c1612"}]},
                  "hind": {"ground": "#e08a30", "layers": [
                              {"type": "gradient", "t": [0, .42], "color": "#4a3624", "to": "#e08a30"},
                              {"type": "spots", "t": .52, "r": .03, "color": "#1c1612", "n": 5, "a": [.1, .9]},
                              {"type": "spots", "t": .7, "r": .026, "color": "#1c1612", "n": 7, "a": [.05, .95]},
                              {"type": "spots", "t": .87, "r": .028, "color": "#1c1612", "shape": "chevron", "n": 8, "a": [.04, .96]},
                              {"type": "band", "t": [.95, 1.3], "color": "#1c1612"},
                              {"type": "fringe", "color": "#f0e4c8", "alt": "#1c1612"}]}},
        "under": {"fore": {"ground": "#e0a860"}, "hind": {"ground": "#8a9a5a"}}}
@species
def fritillary():
    basker("fritillary", None, .019, .055, {**DARK, "thorax": "#4a3624", "abdomen": "#4a3624", "antTip": "#c88a3a"},
           "A fritillary -- the dark green fritillary (Argynnis aglaja), 5.5 cm across the wings: tawny orange chequered with black, rows "
           "of black spots and bars, black chevrons round the margin, the bases dusky green-brown; beneath the hindwing green with silver "
           "spots. A brush-foot (four walking legs). Basking, wings spread.",
           names={"#e08a30": "orange", "#1c1612": "black"}, coats=[{"name": "dark green fritillary"}], painting=FRIT)

# ---- moths: at rest the forewings fold back over the body -------------------------------------------------------------
def moth_wings(b, d, L, span, o, pal, sweep, roof, hind_sweep=None, hind_roof=None, drop=.012, flap=50, speed=12.0, hind_fold=.45):
    """the forewing laid back over the body, its middle ray at `sweep` degrees (from straight forward round to the side:
    180 is straight back), rolled about that ray so its outer half slopes down by `roof` degrees (a roof); the hindwing
    tucked below it on its own ray (hind_sweep)"""
    fore, hind, hr = resolve_species(d, {**load_butterfly("red-admiral")[1], **MOTH_SHAPES})
    # the hindwing at rest is FOLDED (pleated like a fan) under the forewing: its angular span squeezed about its middle
    hind = json.loads(json.dumps(hind)); m = (hind["from"] + hind["to"]) / 2
    sq = lambda a: m + (a - m) * hind_fold
    hind["from"], hind["to"] = sq(hind["from"]), sq(hind["to"])
    hind["R"] = [[sq(a), r] for a, r in hind["R"]]
    fp, hp = Prof(fore), Prof(hind)
    reach = max(p[1] for p in fp.outline(64))
    s = (span / 2 / L - o[2]) / reach
    def mid(prof): return (prof.frm + prof.to) / 2
    def frame(ang, rf, oo, prof):
        """the wing's middle ray at world angle `ang` (degrees from straight forward, toward the left side: 180 is straight
        back), the wing then rolled about that ray, its outer half down by rf (a roof)"""
        r = math.radians(ang - mid(prof))
        f0 = [math.cos(r), 0, math.sin(r)]; u0 = [-math.sin(r), 0, math.cos(r)]
        m = math.radians(ang); d = [math.cos(m), 0, math.sin(m)]
        best = None
        for sg in (1, -1):
            F, U = rot_axis(f0, d, sg * rf), rot_axis(u0, d, sg * rf)
            p = rot_axis(nrm(cross([0, 1, 0], d)) if cross([0, 1, 0], d)[2] > 0 else mul(nrm(cross([0, 1, 0], d)), -1), d, sg * rf)
            if best is None or p[1] < best[0]: best = (p[1], F, U)
        return Plane(oo, best[1], best[2], s)
    b.wingbones("wing", o, deg=flap, speed=speed)
    hpl = frame(hind_sweep if hind_sweep is not None else sweep + 2, hind_roof if hind_roof is not None else roof, add(o, [hr[0] * s, -drop, -.01]), hp)
    lay_wing(b, pal, "hind", hp, hpl, d["upper"]["hind"], "wingL", .0024, .0007, under=under_of(d)[1])
    fpl = frame(sweep, roof, o, fp)
    lay_wing(b, pal, "fore", fp, fpl, d["upper"]["fore"], "wingL", .0024, .0007, under=under_of(d)[0])
    return fpl

# MOTH (the generic brown noctuid: the large yellow underwing, Noctua pronuba, 2.5 cm, span 5.5 cm): the forewings
# folded back flat and ROOF-LIKE over the body, brown mottled, with the two pale-ringed stigmata (round and kidney), a
# black dash near the tip, fine wavy cross-lines; the hindwings -- tucked away beneath -- golden yellow bordered black,
# a flash when it flies. A furry crested thorax, thread antennae, six legs.
NOCTUA = {"shape": "noctuid", "upper": {
    "fore": {"ground": "#7a5c3c", "layers": [
        {"type": "gradient", "t": [0, .4], "color": "#5a4430", "to": "#7a5c3c"},
        {"type": "band", "t": [.28, .31], "color": "#3e2e20"},
        {"type": "band", "t": [.74, .77], "color": "#3e2e20"},
        {"type": "eye", "t": .45, "r": .05, "rings": ["#b89a72"], "pupil": "#6a4e34", "cell": 4},
        {"type": "eye", "t": .63, "r": .065, "rings": ["#b89a72"], "pupil": "#3e2e20", "cell": 4, "aspect": 1.5},
        {"type": "spots", "t": .86, "r": .03, "color": "#1c1410", "cells": [0, 1]},
        {"type": "band", "t": [.92, 1.3], "color": "#6a4e34"},
        {"type": "fringe", "color": "#8a6a4a"}]},
    "hind": {"ground": "#e8aa2a", "layers": [{"type": "band", "t": [.78, .9], "color": "#1c1612"}, {"type": "fringe", "color": "#e0b060"}]}},
    "under": {"fore": {"ground": "#a07a52"}, "hind": {"ground": "#d8b468"}}}
@species
def moth():
    b = lepid("moth", .024, {"thorax": "#6a5038", "abdomen": "#8a7050", "head": "#6a5038", "eye": "#2a2018", "palp": "#5a4430", "ant": "#5a4430",
                             "antTip": "#5a4430", "leg": "#6a5038"},
              "A moth -- the generic brown noctuid, the large yellow underwing (Noctua pronuba), 2.5 cm long and 5.5 cm across the wings: "
              "at rest the forewings fold back flat and roof-like over the body, brown mottled, with two pale-ringed marks (the round and "
              "the kidney stigma), a black dash near the tip and fine wavy cross-lines; the hindwings tucked away beneath are golden yellow "
              "bordered black -- a flash when it flies. A furry crested thorax, thread antennae, six legs. Coat: grey (the setaceous form).",
              coats=[{"name": "brown"}, {"name": "grey", "thorax": "#6a6258", "w0": "#7a726a", "w1": "#5a524a", "w2": "#5a524a"}],
              fore_brush=False, ant_len=.55, club=.0, hair=1.0, palps=True)
    b.ell("crest", [.3, .31, 0], [.07, .04, .05], "@thorax", k=.02, hair=1.0)
    pal = Palette(b, {"#7a5c3c": "ground", "#e8aa2a": "yellow"})
    moth_wings(b, NOCTUA, .024, .055, [.22, .3, .04], pal, sweep=166, roof=32)
    b.save()

# HAWKMOTH (the elephant hawk-moth, Deilephila elpenor, 4 cm, span 6.5 cm): a fat SPINDLE body, olive green striped
# pink; long narrow olive forewings swept back flat into a DELTA, banded and edged rosy pink; the hindwings pink with a
# black base peeping out behind; a thick head with big eyes, thread antennae hooked at the tip.
ELPENOR = {"shape": "sphingid", "upper": {
    "fore": {"ground": "#7a7a3a", "layers": [
        {"type": "band", "t": [.1, 1.3], "color": "#d26a8c", "a": [0, .1]},
        {"type": "band", "t": [.5, .62], "color": "#d26a8c", "a": [.35, 1]},
        {"type": "band", "t": [.75, .85], "color": "#d26a8c", "a": [.2, 1]},
        {"type": "band", "t": [.92, 1.3], "color": "#d26a8c"},
        {"type": "spots", "t": .35, "r": .02, "color": "#f2eee4", "cells": [3]},
        {"type": "fringe", "color": "#f0d8e0"}]},
    "hind": {"ground": "#d6688a", "layers": [{"type": "band", "t": [0, .45], "color": "#2a1e1a"}, {"type": "fringe", "color": "#f4e8ec"}]}},
    "under": {"fore": {"ground": "#c87890"}, "hind": {"ground": "#c87890"}}}
@species
def hawkmoth():
    b = lepid("hawkmoth", .04, {"thorax": "#7a7a3a", "abdomen": "#7a7a3a", "head": "#7a7a3a", "eye": "#2a2a1a", "palp": "#d26a8c", "ant": "#e8e0d0",
                                "antTip": "#e8e0d0", "leg": "#d8b8c0", "pink": "#d26a8c"},
              "A hawkmoth -- the elephant hawk-moth (Deilephila elpenor), 4 cm long and 6.5 cm across the wings: a fat spindle body, olive "
              "green striped rosy pink; long narrow olive forewings swept back flat into a delta, banded and edged pink; the hindwings pink "
              "with a black base peeping out behind them; a thick head with big eyes, pale thread antennae thickening toward a hooked tip. "
              "Coat: the small elephant hawk-moth (D. porcellus, more pink).",
              coats=[{"name": "elephant hawk-moth"}, {"name": "small elephant hawk-moth", "thorax": "#a8805a", "abdomen": "#c07080", "w0": "#b07a5a"}],
              fore_brush=False, ant_len=.45, club=.014, hair=.8,
              thorax=([.24, .22, 0], [.17, .12, .12]), head=([.44, .21, 0], [.07, .085, .09]),
              abd=[[.12, .22, 0, .11, 1.05], [-.05, .21, 0, .12, 1.0], [-.25, .19, 0, .09, 1.0], [-.42, .17, 0, .05, 1.0], [-.52, .16, 0, .012, 1.0]])
    b.line("pinkMid", [[.38, .33, 0], [.24, .345, 0], [.1, .33, 0]], .02, "@pink")
    for i, x in enumerate((-.05, -.2, -.33)):
        b.band(f"pinkRing{i}", x + .02, x - .02, .19, .12, .12, "@pink", kc=.006, bone="abdomen") if False else None
    b.line("pinkSide", [[.1, .25, .1], [-.1, .25, .115], [-.3, .22, .085], [-.45, .19, .04]], .018, "@pink", mirror=True)
    pal = Palette(b, {"#7a7a3a": "olive", "#d26a8c": "rose"})
    moth_wings(b, ELPENOR, .04, .065, [.24, .31, .06], pal, sweep=140, roof=8, hind_sweep=142, drop=.008, speed=30, hind_fold=.5)
    b.save()

if __name__ == "__main__":
    for n in (sys.argv[1:] or list(SPECIES)): SPECIES[n]()
