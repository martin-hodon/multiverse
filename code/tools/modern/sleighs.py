"""THE MIDDLE AGES' SLEIGHS AND CARRIAGES (2026-12-29; docs/modern.md): what carried people and goods between the ox cart
(components/cart-*) and the coach (carriages.py), ~800-1500, on wheels and on runners. The frame is the vehicles' (kit.py: the ground
under its middle, +x its front); the beast is NOT part of it, but its shafts or pole are. Written to assets/items/carriages.

    python3 code/tools/modern/sleighs.py

Most is known from pictures and finds: the Luttrell Psalter's royal waggon (~1335), the hung waggons of the chronicles, the four
sleighs of the Oseberg burial (834), the bent runners dug up at Novgorod. The sizes are ESTIMATED from the people and horses in them."""
import json, math, os
import kit
from kit import item, box, rod, lathe, loft, sphere, ring, sweep, plate, use, write

REGION = "Europe"
WOOD = {"pick": ["#7a5a36", "#6f5433", "#846040"]}
IRON = "#3e3a38"


# ---- WHAT THEY ARE MADE OF --------------------------------------------------------------------------------------------
def wheels(id_, x, r, track, n=12):
    """a pair of spoked wheels and the wooden axle through them"""
    return [use(id_, "components/cart-wheel", [x, r, track / 2], {"r": r, "n": n}, {"spoke": "gear", "dark": "gear"}, mirror="z"),
            rod(id_ + "Axle", "gear", .055, [x, r, -track / 2 - .12], [x, r, track / 2 + .12], 8), box(id_ + "Bed", "gear", [.16, .16, track - .3], [x, r + .06, 0])]


def shafts(x0, y0, z0, x1, y1, z1):
    """two shafts for one horse, a bow (duga) or a back strap to hang on"""
    return [sweep("shaft", "gear", [[x0, y0, z0], [(x0 + x1) / 2, (y0 + y1) / 2 + .04, (z0 + z1) / 2 + .03], [x1, y1, z1]], None, radii=[.04, .038, .028], seg=4, mirror="z")]


def pole(x0, y0, x1, y1):
    """a pole between two horses, its yoke bar and the swingletree"""
    return [rod("pole", "gear", .045, [x0, y0, 0], [x1, y1, 0], 8, r1=.032), box("yoke", "gear", [.07, .07, 1.0], [x1 - .15, y1 + .02, 0]), box("swingletree", "gear", [.07, .07, 1.3], [x0 + .5, y0 + .06, 0])]


def runner(id_, path, z, w=.07, h=.09, mat="gear", shoe="iron"):
    """a pair of runners, each bent out of one timber, and the iron under them where they slide"""
    flat = [p for p in path if p[1] <= path[0][1] + .02]
    return [sweep(id_, mat, [[x, y + h / 2, z] for x, y in path], None, section=[h, w], up=[0, 0, 1], seg=4, mirror="z")] + \
           ([box(id_ + "Shoe", shoe, [flat[-1][0] - flat[0][0], .014, w * .8], [(flat[0][0] + flat[-1][0]) / 2, flat[0][1] + .006, z], mirror="z")] if shoe else [])


def knees(id_, xs, y0, y1, z0, z1, mat="gear"):
    """the posts from the runners up to the crossbars, and the crossbars"""
    return [rod(id_, mat, .035, [0, y0, z0], [0, y1, z1], 6, at=[[x, 0, 0] for x in xs], mirror="z"), box(id_ + "Bar", mat, [.08, .07, 2 * z1 + .16], [[x, y1, 0] for x in xs])]


def tilt(x0, x1, y0, half, high, hoops=6, strips=11, mat="cloth", trim="trim"):
    """a cloth over bent hoops from board to board: the cloth in strips along it, a border at each end, the hoops under it"""
    P = [(-half * math.cos(math.pi * k / strips), y0 + high * math.sin(math.pi * k / strips) ** .8) for k in range(strips + 1)]
    L, c = x1 - x0, (x0 + x1) / 2
    laid = lambda grow, x: [[x, (a[1] + b[1]) / 2 + grow, (a[0] + b[0]) / 2, 0, round(math.degrees(math.atan2(a[1] - b[1], b[0] - a[0])), 2), 0] for a, b in zip(P, P[1:])]
    out = []
    for k in range(strips):
        a, b = P[k], P[k + 1]; d = math.dist(a, b)
        out.append(box(f"cloth{k}", mat, [L, .014, d + .012], laid(0, c)[k])); out.append(box(f"border{k}", trim, [.16, .012, d + .02], [laid(.008, x)[k] for x in (x0 + .1, x1 - .1)]))
    inner = [[0, y0 + (y - y0) * .96, z * .955] for z, y in P]
    return out + [sweep("hoop", "gear", [[x, y - .025, z] for x, y, z in inner], .02, seg=1, at=[[x0 + .06 + (L - .12) * i / (hoops - 1), 0, 0] for i in range(hoops)])]


def beast(id_, x, y, z, s=1.0, yaw=0, mat="gilt", **k):
    """a carved head on a post's end, jaws open, its crest behind"""
    c, n = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); at = lambda u, v, w=0: [x + s * (u * c + w * n), y + s * v, z + s * (w * c - u * n)]
    return [sweep(id_ + "Neck", mat, [at(-.05, -.22), at(0, -.02), at(.02, .12), at(.12, .2)], None, radii=[.075 * s, .07 * s, .065 * s, .07 * s], seg=3, **k),
            sweep(id_ + "Jaw", mat, [at(.08, .2), at(.22, .21), at(.36, .25)], None, radii=[.068 * s, .05 * s, .024 * s], seg=2, **k), sweep(id_ + "Chin", mat, [at(.08, .15), at(.2, .12), at(.3, .12)], None, radii=[.045 * s, .032 * s, .016 * s], seg=2, **k),
            sphere(id_ + "Eye", "dark", .02 * s, [at(.13, .245, .052), at(.13, .245, -.052)], sides=6, **k), sweep(id_ + "Crest", mat, [at(.1, .26), at(-.02, .3), at(-.1, .22)], None, radii=[.03 * s, .024 * s, .008 * s], seg=2, **k)]


def panels(id_, x0, x1, y, h, z, n, mat="paint", trim="trim"):
    """a boarded side with a rail over and under and posts between its painted panels"""
    L = x1 - x0; step = L / n
    return [box(id_, mat, [L, h, .03], [(x0 + x1) / 2, y + h / 2, z], mirror="z"), box(id_ + "Rail", trim, [L + .06, .05, .055], [[(x0 + x1) / 2, y + v, z] for v in (0, h)], mirror="z"),
            box(id_ + "Post", trim, [.05, h, .05], [[x0 + step * k, y + h / 2, z] for k in range(n + 1)], mirror="z")]


def seat(id_, x, y, w, d=.42, h=.4):
    return [box(id_, "gear", [d, h - .07, w], [x, y + (h - .07) / 2, 0]), box(id_ + "Cushion", "cushion", [d, .08, w], [x, y + h - .03, 0])]


def sits(*places): return [{"role": "seat", "at": list(p[:3]), "data": {"face": p[3] if len(p) > 3 else 0}} for p in places]


def thing(name, about, parts, markers=None, era="1200-1500", region=REGION, **mats):
    return item(name, "carriage", about, {"gear": WOOD, "iron": IRON, "dark": "#1d1814", **mats}, parts, markers=markers, era=era, region=region)


CLOTH = {"cloth": {"pick": ["#7c1f22", "#23406b", "#2f5a3a"]}, "trim": "gilt", "cushion": {"pick": ["velvet-red", "velvet-green", "velvet-blue"]}}


# ---- ON WHEELS --------------------------------------------------------------------------------------------------------
def queens_waggon():
    r, tr, f = .62, 1.6, .92; a, b = -1.9, 1.9
    parts = [*wheels("fore", 1.25, r, tr), *wheels("hind", -1.25, r, tr), box("perch", "gear", [2.6, .1, .14], [0, r + .12, 0]), box("floor", "gear", [b - a, .06, 1.3], [0, f - .03, 0]), box("sill", "gear", [b - a, .16, .1], [0, f - .1, .56], mirror="z"),
             *panels("side", a, b, f, .5, .65, 8), *tilt(a, b, f + .5, .68, .95), *beast("head", b + .02, f + .72, .65, .8, mirror="z"), *beast("tail", a - .02, f + .72, .65, .8, 180, mirror="z"),
             *seat("fore seat", .75, f, 1.2), *seat("hind seat", -1.1, f, 1.2), rod("ladder", "gear", .022, [a - .55, .12, .22], [a, f, .22], 6, mirror="z"), rod("rung", "gear", .018, [0, 0, -.22], [0, 0, .22], 6, at=[[a - .55 + .55 * t, .12 + (f - .12) * t, 0] for t in (.15, .4, .65, .9)]),
             *pole(1.35, r + .1, 4.3, 1.05)]
    return thing("Queen's waggon", "a royal lady's travelling waggon (~1335, after the Luttrell Psalter): a long body on four spoked wheels under a cloth of dyed wool on hoops, bordered with gold, its painted sides in panels, carved and gilded beasts at the corners, cushioned benches within, a ladder hung behind; the pole for a team in file",
                 parts, sits((.75, f + .42, 0, 180), (-1.1, f + .42, 0)), paint={"pick": ["#2f5a3a", "#7c1f22", "#23406b"]}, gilt="gilt", **CLOTH)


def hung_waggon():
    r, tr, f = .6, 1.55, 1.0; a, b, px = -1.05, 1.05, 1.5
    strap = lambda s: sweep("strap" + ("F" if s > 0 else "H"), "leather", [[s * px, 1.52, .62], [s * 1.2, 1.12, .6], [s * .8, f - .06, .56]], None, section=[.012, .1], up=[0, 0, 1], seg=4, mirror="z")
    parts = [*wheels("fore", px, r * .85, tr, 10), *wheels("hind", -px, r, tr), box("perch", "gear", [2 * px, .1, .12], [0, r + .02, 0]), rod("standard", "trim", .05, [0, r, .62], [0, 1.56, .62], 8, at=[[px, 0, 0], [-px, 0, 0]], mirror="z"),
             sphere("knob", "gilt", .075, [[px, 1.6, .62], [-px, 1.6, .62]], sides=8, mirror="z"), box("standardBar", "trim", [.07, .07, 1.3], [[px, .95, 0], [-px, .95, 0]]), strap(1), strap(-1),
             box("floor", "gear", [b - a, .06, 1.1], [0, f - .03, 0]), *panels("side", a, b, f, .55, .55, 4), box("end", "paint", [.03, .55, 1.1], [[a, f + .275, 0], [b, f + .275, 0]]), box("endRail", "trim", [.055, .05, 1.15], [[a, f + .55, 0], [b, f + .55, 0]]),
             rod("roofPost", "gilt", .025, [0, f + .5, .55], [0, f + 1.35, .55], 6, at=[[x, 0, 0] for x in (a, b)], mirror="z"), *tilt(a - .1, b + .1, f + 1.35, .62, .35, 4, 9), box("valance", "trim", [b - a + .2, .14, .02], [0, f + 1.31, .62], mirror="z"),
             *seat("fore seat", .75, f, 1.0, .4), *seat("hind seat", -.75, f, 1.0, .4), *pole(px + .1, r, px + 3.0, 1.05)]
    return thing("Hung waggon", "a hung or 'rocking' waggon (~1400-1500, the coach's forefather): the body for four swings on leather straps from four tall posts over the axles, its sides painted panels, a dyed roof on gilded posts with a border, two cushioned benches face to face; the pole for a pair",
                 parts, sits((.75, f + .42, 0, 180), (-.75, f + .42, 0)), era="1380-1550", paint={"pick": ["#6b2030", "#28446e", "#3a5a34"]}, gilt="gilt", leather="leather-dark", **CLOTH)


def horse_litter():
    f, a, b = .95, -1.0, 1.0
    parts = [sweep("shaft", "gear", [[-3.3, 1.12, .36], [-1.6, .98, .44], [1.6, .98, .44], [3.3, 1.12, .36]], .042, seg=3, mirror="z"), box("crossbar", "gear", [.08, .07, .95], [[x, .95, 0] for x in (a, 0, b)]),
             box("floor", "gear", [b - a, .04, .9], [0, f + .05, 0]), *panels("side", a, b, f + .06, .34, .46, 4), box("end", "paint", [.03, .5, .9], [[a, f + .3, 0], [b, f + .3, 0]]), box("mattress", "cushion", [b - a - .08, .12, .82], [0, f + .13, 0]),
             box("pillow", "linen", [.35, .14, .6], [a + .28, f + .24, 0, 0, 0, -14]), *tilt(a, b, f + .4, .48, .78, 5, 9), rod("back strap", "leather", .018, [0, 1.1, -.38], [0, 1.1, .38], 4, at=[[2.4, 0, 0], [-2.4, 0, 0]]),
             sphere("knob", "gilt", .05, [[a, f + .6, .46], [b, f + .6, .46]], sides=8, mirror="z")]
    return thing("Horse litter", "a horse litter (~1100-1600): a bed under a hooped cloth on two long shafts, carried between two horses, one before and one behind -- how the sick, the old, brides and bodies travelled where no waggon could go",
                 parts, sits((-.45, f + .2, 0)), era="1100-1600", paint={"pick": ["#7c1f22", "#23406b"]}, gilt="gilt", linen="linen", leather="leather-dark", **CLOTH)


def tumbrel():
    r, tr, f = .72, 1.5, .88
    parts = [*wheels("wheel", 0, r, tr), box("floor", "gear", [1.7, .05, 1.1], [0, f, 0]), box("floorBeam", "gear", [1.7, .09, .08], [0, f - .06, .4], mirror="z"),
             *[box(f"wattle{k}", "wicker", [1.66, .075, .02], [0, f + .08 + k * .085, .54 + .012 * (k % 2)], mirror="z") for k in range(6)], rod("stake", "gear", .024, [0, f - .02, .55], [0, f + .62, .57], 6, at=[[-.8 + k * .32, 0, 0] for k in range(6)], mirror="z"),
             box("headboard", "gear", [.035, .5, 1.1], [.84, f + .26, 0]), box("tailboard", "gear", [.035, .45, 1.08], [-.84, f + .24, 0]), rod("tailPin", "iron", .014, [-.87, f + .3, -.6], [-.87, f + .3, .6], 5),
             *[loft(f"dung{k}", "load", [[-.7 + k * .05, .02, f + .02, f + .05], [-.4, .42 - k * .1, f + .02, f + .42 + k * .1], [.2, .46 - k * .1, f + .02, f + .5 + k * .1], [.72, .1, f + .02, f + .2]], .12) for k in range(2)], *shafts(.8, f - .06, .42, 3.1, 1.05, .33)]
    return thing("Tumbrel", "a tumbrel (~1000-1800): the two-wheeled farm cart that tips its load out behind -- wattle sides woven on stakes, a tailboard on a pin, shafts for one horse; dung for the fields in it",
                 parts, era="1000-1800", wicker={"pick": ["#8a6b3f", "#7d6038"]}, load="#4a3826")


# ---- ON RUNNERS -------------------------------------------------------------------------------------------------------
def farm_sledge():
    path = [(-1.25, 0), (.8, 0), (1.15, .06), (1.42, .22), (1.55, .42)]; xs = (-.95, -.1, .75)
    logs = [(-.33, 0), (0, 0), (.33, 0), (-.165, .28), (.165, .28)]
    parts = [*runner("runner", path, .42), *knees("knee", xs, .06, .34, .42, .4), box("nose", "gear", [.07, .07, .95], [1.53, .44, 0]), box("rave", "gear", [2.1, .06, .07], [-.1, .4, .46], mirror="z"), rod("stake", "gear", .025, [0, .32, .5], [0, 1.0, .56], 6, at=[[x, 0, 0] for x in (-.95, .75)], mirror="z"),
             *[rod(f"log{k}", "bark", .15, [-1.35 + .1 * (k % 2), .52 + y, z], [1.2 - .08 * (k % 3), .52 + y, z], 9, r1=.13) for k, (z, y) in enumerate(logs)],
             *[rod(f"logEnd{k}", "cut", .135, [-1.36 + .1 * (k % 2), .52 + y, z], [-1.34 + .1 * (k % 2), .52 + y, z], 9) for k, (z, y) in enumerate(logs)],
             sweep("rope", "rope", [[0, .38, -.5], [0, .75, -.46], [0, .97, 0], [0, .75, .46], [0, .38, .5]], .014, seg=3, at=[[-.5, 0, 0], [.35, 0, 0]]), *shafts(1.45, .42, .42, 3.7, 1.0, .33)]
    return thing("Farm sledge", "a farm sledge (~800-1900): two runners bent up in front, posts and crossbars mortised into them, stakes to hold the load -- timber out of the winter woods here; shafts for one horse. In summer the same sledge went over grass and mud where no wheel would",
                 parts, era="800-1900", bark="#5d4a36", cut="#b9935f", rope="hemp")


def hand_sledge():
    path = [(-.5, 0), (.35, 0), (.52, .05), (.62, .17)]
    parts = [*runner("runner", path, .2, .04, .06, shoe=None), *knees("knee", (-.35, .0, .32), .04, .2, .2, .19), box("slat", "gear", [.95, .02, .09], [[0, .245, z] for z in (-.18, -.06, .06, .18)]), rod("nose", "gear", .016, [.6, .19, -.22], [.6, .19, .22], 6),
             sweep("cord", "rope", [[.6, .19, .18], [.95, .1, .1], [1.25, .06, 0], [.95, .1, -.1], [.6, .19, -.18]], .008, seg=4)]
    return thing("Hand sledge", "a hand sledge (~900-today): two short runners, three crossbars, four slats and a cord -- for firewood, for water from the well, and for children on the hill", parts, sits((-.1, .27, 0)), era="900-today", rope="hemp")


def viking_sleigh():
    path = [(-1.1, 0), (.75, 0), (1.05, .05), (1.28, .2), (1.36, .42)]; f = .46; a, b = -.8, .72
    side = lambda s: plate("side" + ("R" if s > 0 else "L"), "carved", [[a, 0], [b, 0], [b + .12, .42], [b - .3, .34], [a + .3, .34], [a - .12, .42]], .035, [0, f, s * .4])
    knots = [sweep("knot" + str(k), "trim", [[x + .13 * math.cos(math.radians(q)), f + .18 + .1 * math.sin(math.radians(2 * q)), .425] for q in range(0, 361, 30)], .013, seg=2, mirror="z") for k, x in enumerate((-.45, -.05, .35))]
    parts = [*runner("runner", path, .36, .08, .1), *knees("knee", (-.8, 0, .7), .08, .41, .36, .36), box("runnerRail", "carved", [1.75, .09, .05], [-.05, .34, .38], mirror="z"), sweep("curl", "gear", [[1.36, .46, .36], [1.33, .62, .36], [1.2, .68, .36], [1.14, .58, .36]], None, radii=[.045, .038, .03, .018], seg=4, mirror="z"),
             box("floor", "gear", [b - a, .04, .78], [(a + b) / 2, f, 0]), side(1), side(-1), box("endboard", "carved", [.035, .34, .78], [[a, f + .17, 0], [b, f + .17, 0]]), *knots,
             *beast("fore", b + .08, f + .55, .4, .8, 25, "carved", mirror="z"), *beast("aft", a - .08, f + .55, .4, .8, 155, "carved", mirror="z"), loft("furs", "fur", [[a + .06, .3, f + .02, f + .1], [a + .3, .35, f + .02, f + .24], [b - .3, .35, f + .02, f + .2], [b - .06, .3, f + .02, f + .1]], .08), *pole(1.3, .42, 3.6, .95),
             rod("nose", "gear", .035, [1.36, .44, -.38], [1.36, .44, .38], 6)]   # (from runner to runner, the pole on it)
    return thing("Viking sleigh", "a Norse chieftain's sleigh (~830, after the sleighs of the Oseberg ship burial): a small open body carved all over with knots of gripping beasts, a snarling head on each corner post, on curled runners shod with iron; furs to sit in, the pole for a pair of horses",
                 parts, sits((-.35, f + .24, 0)), era="800-1050", region="Scandinavia", carved={"pick": ["#5a3a22", "#6b4426"]}, trim="#c0492b", fur="fur")


def travel_sleigh():
    path = [(-1.45, 0), (.85, 0), (1.25, .05), (1.62, .22), (1.86, .52), (1.9, .86)]; f = .34; a, b = -1.25, 1.1
    bow = [[2.75, .95, -.36], [2.75, 1.7, -.36], [2.75, 2.15, -.2], [2.75, 2.28, 0], [2.75, 2.15, .2], [2.75, 1.7, .36], [2.75, .95, .36]]
    parts = [*runner("runner", path, .4), *knees("knee", (-1.1, -.35, .4, 1.0), .06, .27, .4, .38), box("nose", "gear", [.07, .07, .95], [1.89, .9, 0]), box("floor", "gear", [b - a, .04, .86], [(a + b) / 2, f, 0]),
             loft("hull", "bast", [[a, .44, f, f + .72], [a + .5, .46, f, f + .6], [.3, .45, f, f + .42], [b, .4, f, f + .4]], .04, caps=False, bare=["top"], double=True), box("back", "paint", [.04, .8, .9], [a - .04, f + .42, 0, 0, 0, 8]), box("backRail", "trim", [.06, .06, .96], [a - .1, f + .83, 0]),
             sweep("dash", "paint", [[b, f + .1, 0], [1.42, .52, 0], [1.66, .74, 0], [1.76, 1.0, 0]], None, section=[.025, .8], up=[0, 0, 1], seg=3), sweep("sideRail", "trim", [[a - .02, f + .74, .47], [a + .5, f + .62, .48], [.3, f + .44, .47], [b, f + .42, .42], [1.6, .76, .41]], .022, seg=3, mirror="z"),
             box("straw", "straw", [1.6, .14, .82], [-.35, f + .1, 0]), loft("bearskin", "fur", [[a + .1, .38, f + .15, f + .4], [a + .55, .42, f + .15, f + .42], [-.1, .43, f + .15, f + .36], [.5, .36, f + .12, f + .24]], .09),
             *shafts(1.5, .45, .44, 3.0, .98, .36), sweep("bow", "trim", bow, .028, seg=3), sphere("bell", "brass", .05, [2.75, 2.18, 0], sides=8)]
    return thing("Travelling sleigh", "a Rus' travelling sleigh (~1000-1700, on bent runners as those dug up at Novgorod): long and low, a hull of bast on a frame, the high back painted, the dash curled up against the flying snow, straw and a bearskin to lie in; one horse under a bow with its bell. Princes went by sleigh all year on great days",
                 parts, sits((-.8, f + .42, 0)), era="1000-1700", region="Eastern Europe", bast="#a07c4a", paint={"pick": ["#8a2f24", "#2f5f55"]}, trim={"pick": ["#c99a3a", "#5a3a22"]}, straw="straw", fur="fur", brass="brass")


def court_sleigh():
    path = [(-1.0, 0), (.75, 0), (1.1, .05), (1.38, .22), (1.5, .5)]; f = .42; hull = [[-1.0, .3, f + .22, f + .95], [-.7, .4, f + .06, f + .78], [-.1, .43, f, f + .52], [.55, .38, f + .02, f + .5], [1.0, .2, f + .18, f + .7], [1.18, .06, f + .42, f + .86]]
    swan = [[1.12, f + .72, 0], [1.34, f + .84, 0], [1.42, f + 1.06, 0], [1.28, f + 1.26, 0], [1.26, f + 1.44, 0], [1.4, f + 1.52, 0]]
    parts = [*runner("runner", path, .36, .06, .08, "trim"), *knees("knee", (-.75, .0, .65), .06, .36, .36, .3, "trim"), sweep("curl", "trim", [[1.5, .55, .36], [1.46, .72, .36], [1.32, .74, .36], [1.3, .62, .36]], None, radii=[.036, .032, .026, .014], seg=4, mirror="z"),
             loft("hull", "paint", hull, .13, caps=False, bare=["top"], double=True), box("floor", "gear", [1.5, .03, .7], [-.1, f + .1, 0]), sweep("rim", "gilt", [[-1.0, f + .95, .3], [-.7, f + .78, .4], [-.1, f + .52, .43], [.55, f + .5, .38], [1.0, f + .7, .2], [1.18, f + .86, .06]], .022, seg=3, mirror="z"),
             sweep("scroll", "gilt", [[-.75, f + .4, .415], [-.45, f + .28, .44], [-.1, f + .3, .45], [.25, f + .22, .43], [.6, f + .28, .39], [.85, f + .42, .29]], .014, seg=3, mirror="z"), box("backboard", "paint", [.04, .72, .62], [-1.0, f + .62, 0, 0, 0, 8]), *seat("seat", -.55, f + .1, .74, .45, .3),
             sweep("neck", "swan", swan, None, radii=[.12, .1, .08, .062, .056, .06], seg=4), sweep("bill", "gilt", [[1.4, f + 1.52, 0], [1.52, f + 1.49, 0], [1.6, f + 1.45, 0]], None, radii=[.045, .03, .012], seg=2), sphere("eye", "dark", .012, [1.42, f + 1.55, .056], sides=6, mirror="z"), ring("crown", "gilt", .055, .014, [1.27, f + 1.4, 0], sides=6),
             loft("rug", "fur", [[-.5, .33, f + .36, f + .5], [-.1, .37, f + .2, f + .5], [.4, .32, f + .12, f + .36]], .07), *shafts(1.35, .5, .36, 3.3, 1.0, .33)]
    return thing("Court sleigh", "a court sleigh (~1450-1600, for a town's winter rides and Shrovetide races): a shell for one lady, painted and gilded, a crowned swan's neck rising from its bow, scrolled runners, a cushioned seat under a fur; her gentleman stood behind on the runners and drove the one horse",
                 parts, sits((-.55, f + .42, 0)), era="1450-1650", region="Central Europe", paint={"pick": ["#7c1f22", "#23406b", "#2f5a3a"]}, trim="#8a2a22", gilt="gilt", swan="#ece6d8", fur="fur", cushion="velvet-red")


MADE = {"queens-waggon": queens_waggon, "hung-waggon": hung_waggon, "horse-litter": horse_litter, "tumbrel": tumbrel, "farm-sledge": farm_sledge,
        "hand-sledge": hand_sledge, "viking-sleigh": viking_sleigh, "travelling-sleigh": travel_sleigh, "court-sleigh": court_sleigh}


def write_all():
    for name, make in MADE.items(): write("carriages/" + name, make(), "medieval carriages")


if __name__ == "__main__":
    write_all(); kit.catalogue({"medieval carriages": "carriages and sleighs"}, prefix="Items: ")
