"""The horned dinosaurs kept as rows (rowlib.py): a frill of each one's own measures, what stands on its rim, its horns or bosses."""
from rowlib import *

T, C, P = ("dinosaurs/" + n for n in ("triceratops", "centrosaurus", "protoceratops"))


class Frill:
    """the base's frill, `long` and `wide` times its size, its root where it was; .at(deg, out): a place on its rim, from the top (0)
    round to the side (90), pushed out"""
    def __init__(f, path, long=1.0, wide=1.0, tilt=0):
        b = base(path); s = b["frill"]; a = math.radians(s["rot"][2]); R = s["r"]
        foot = add(s["c"], [-math.sin(a), math.cos(a), 0], -R[1]); a += math.radians(tilt)
        f.up = [-math.sin(a), math.cos(a), 0]; f.ry, f.rz = R[1] * long, R[2] * wide; f.c = add(foot, f.up, f.ry); f.face = [f.up[1], -f.up[0], 0]
        ends = b["frillRim"]["pts"]; f.n = len(ends); f.r = ends[0][3]; f.thin = R[0]; f.deg = math.degrees(a)
        f.span = 180 - 52
        f.bar = b["parietalBar"]["pts"][0][3]

    def at(f, deg, out=0.0, lift=0.0):
        t = math.radians(deg); u = [f.up[0] * math.cos(t), f.up[1] * math.cos(t), math.sin(t)]
        p = add(add(f.c, f.up, f.ry * math.cos(t)), [0, 0, 1], f.rz * math.sin(t))
        return add(add(p, u, out), f.face, lift)

    def shapes(f, rim="@frill", holes=None):
        out = [{"id": "frill", "c": f.c, "r": [f.thin, f.ry, f.rz], "rot": [0, 0, f.deg]},
               {"id": "frillRim", "color": rim, "pts": [[*f.at(-f.span + 2 * f.span * i / 20), f.r] for i in range(21)]},
               {"id": "parietalBar", "pts": [[*add(f.c, f.up, f.ry * v), f.bar] for v in (-.75, -.2, .35, .92)]}]
        if holes:   # (long, wide, up, side: shares of the frill)
            l, w, u, s = holes; c = add(add(f.c, f.up, f.ry * u), [0, 0, 1], f.rz * s)
            out += [paint("windowRim", c, [f.thin * 3, f.ry * l * 1.2, f.rz * w * 1.25], "@frillIn", f.deg, mirror=True), paint("window", c, [f.thin * 3, f.ry * l, f.rz * w], "@frillWin", f.deg, mirror=True)]
        return out

    def scallops(f, degs, size, color="@rim", long=1.0):
        return [{"id": f"scallop{i}", "type": "tri", "bone": "head", "color": color, "r": size * .3, "k": size * .2, "mirror": True,
                 "a": f.at(d - math.degrees(size / f.rz) * .8), "b": f.at(d + math.degrees(size / f.rz) * .8), "c": f.at(d, size * long)} for i, d in enumerate(degs)]

    def spike(f, id, deg, long, r, bend=0.0, lift=0.0, side=0.0, color="@horn", sink=.06, **o):
        """a horn on the rim, straight out; `lift`: its tip off the frill's face, forward and up; `side`: toward the flank; `bend`: where between it turns"""
        tip = add(f.at(deg, long, lift), [0, 0, 1], side); root = f.at(deg, -sink)
        return horn(id, root, add(mix(root, tip, .5), f.face, -bend), tip, r, color, **o)


OLD = r"epo\d+ "                                   # (the rim's own triangles)
RIM = r"hookP\d spikeP\d spikeBoss\d epo\d fenestra "   # (the centrosaur's spikes)
BEAK = {"beak": "#3a3228"}


def skin(body, back, belly, frill, inn, **o):
    return {"body": body, "front": body, "neck": body, "head": body, "leg": back, "tail": body, "back": back, "belly": belly, "frill": frill, "frillIn": inn, **o}


f = Frill(T, 1.55, 1.02)
row(T, "torosaurus", "Torosaurus latus, Late Cretaceous (68-66 Ma) of western North America: 8 m, one of the longest skulls of any land animal, 2.7 m -- the frill long, nearly flat, its rim smooth with many low points, and two great round windows in its bone (here as darker fields in the skin); long brow horns, a low nose horn.", 1.0,
    colors=skin("#7d6a50", "#55483a", "#b8a684", "#8c5634", "#c08a50", frillWin="#5e2c1e"),
    shapes=[f.shapes(holes=(.36, .3, .12, .45)), f.scallops(range(8, 110, 13), .09), horn("noseHorn", [3.62, 1.68, 0], [3.68, 1.9, 0], [3.76, 1.98, 0], .14, mirror=False)], drop=OLD)

f = Frill(T, 1.7, .82, -6)
row(T, "pentaceratops", "Pentaceratops sternbergii, Late Cretaceous (76-73 Ma) of New Mexico: 6 m; long brow horns rising and curving forward, a nose horn, and the two cheek points so long that they gave it the name five-horned face; a tall narrow frill with big windows, large triangles along its rim and two in the middle bent forward.", .74,
    build=[{"on": "^(body|front|tail)", "at": [0, 1.6, 0], "by": [1, .94, .94]}],
    colors=skin("#6f6e50", "#4b4c38", "#b6aa84", "#7e3f2c", "#c9a052", frillWin="#4a2230", horn="#8a7c62"),
    shapes=[f.shapes(holes=(.4, .34, .05, .46)), f.scallops(range(22, 112, 17), .17, long=1.15), f.spike("midHook", 7, .1, .07, lift=.3, color="@rim"),
            horn("browHorn", [2.9, 2.1, .26], [3.3, 3.0, .42], [4.1, 3.3, .36], .16, n=8), horn("cheekHorn", [2.97, 1.42, .44], [2.9, 1.2, .72], [2.72, .98, .82], .11), horn("noseHorn", [3.62, 1.68, 0], [3.72, 2.0, 0], [3.76, 2.28, 0], .13, mirror=False)], drop=OLD + "epijugal kTipEpijugal")

f = Frill(T, .72, .98, -4)
row(T, "kosmoceratops", "Kosmoceratops richardsoni, Late Cretaceous (76 Ma) of Utah: 4.5 m, the most ornate skull of all dinosaurs, fifteen horns -- the brow horns reach out sideways and bend down, a blade of a nose horn, long cheek points, and along the back of a short wide frill ten hooks, eight of them folded forward over it like a fringe.", .57,
    colors=skin("#5f6a5c", "#40493e", "#c2b892", "#a85230", "#e0a050", rim="#d8b060", horn="#c8b890"),
    shapes=[f.shapes(rim="@rim"), [horn(f"fringe{i}", f.at(d, -.08), f.at(d, .34, .2), f.at(d, -.24, .36), .15, "@rim", aspect=.5, n=8) for i, d in enumerate((8, 23, 38, 54))], f.spike("fringeSide", 74, .34, .14, color="@rim"), f.scallops((94, 108), .1),
            horn("browHorn", [2.96, 2.16, .22], [3.05, 2.42, .8], [3.12, 2.02, 1.22], .15, n=8), horn("cheekHorn", [2.97, 1.42, .44], [2.93, 1.24, .66], [2.85, 1.06, .78], .1), horn("noseHorn", [3.5, 1.72, 0], [3.56, 2.02, 0], [3.62, 2.06, 0], .2, mirror=False, aspect=.4)], drop=OLD + "epijugal kTipEpijugal")

f = Frill(T, .92, .96)
row(T, "utahceratops", "Utahceratops gettyi, Late Cretaceous (76 Ma) of Utah: 6.5 m, a big head with short blunt brow horns that point out to the sides, a nose horn set far back on the snout, and a frill notched in the middle with low points all round.", .8,
    colors=skin("#84704e", "#5c4d38", "#c0b08a", "#3f6a5c", "#8cb08a", horn="#5e5240"),
    shapes=[f.shapes(holes=(.36, .28, .05, .42)), f.scallops(range(16, 112, 12), .11), horn("browHorn", [2.95, 2.14, .24], [3.0, 2.34, .5], [3.06, 2.3, .74], .17, blunt=.5), horn("noseHorn", [3.42, 1.76, 0], [3.48, 2.1, 0], [3.5, 2.26, 0], .15, mirror=False)], drop=OLD)

f = Frill(T, .85, .76)
row(T, "zuniceratops", "Zuniceratops christopheri, Late Cretaceous (90 Ma) of New Mexico: the oldest known with brow horns, 3.3 m and light, the size of a calf -- two long horns over the eyes, none on the nose, a thin frill with a plain rim.", .41,
    build=[{"z": [[0, 0], [1, .84]]}, {"on": "^(body|front)", "at": [0, 1.9, 0], "by": [1, .88, .95]}, {"y": [[0, 0], [1.2, 1.38]]}],
    colors=skin("#927c56", "#5f4e36", "#d0c09a", "#a4603a", "#c88a50", horn="#5a4c3a"),
    shapes=[f.shapes(holes=(.4, .32, .05, .44)), horn("browHorn", [2.92, 2.3, .22], [3.4, 2.75, .34], [3.8, 3.05, .3], .13, n=7)], drop=OLD + "noseHorn epijugal")

NOSE = [ell("noseBoss", [2.28, 1.24, 0], [.3, .15, .15], "@hornBase", .03, -24, pat="rhino"), ell("noseBossTop", [2.3, 1.33, 0], [.2, .09, .12], "@horn", .03, -24), ell("browBoss", [1.97, 1.46, .16], [.13, .09, .1], "@horn", .03, mirror=True)]
f = Frill(C, .95, 1.0)
row(C, "pachyrhinosaurus", "Pachyrhinosaurus lakustai and its kin, Late Cretaceous (74-69 Ma) of Alberta and Alaska: 7 m, 3 tonnes; no nose horn but a huge flat rough boss over the snout and two over the eyes, to shove with; two spikes curving out from the frill's corners, and a small unicorn horn in the middle of it. Great herds of it crossed the north.", 1.36,
    colors=skin("#5d5a4e", "#403f38", "#aaa084", "#8a3a2c", "#c86a3c", horn="#8a8070", hornBase="#4e463a"),
    shapes=[f.shapes(), NOSE, f.spike("spikeP3", 30, .5, .1, side=.28, bend=-.08), f.spike("hookP1", 5, .1, .05, lift=.2), horn("unicorn", [1.5, 1.56, 0], [1.55, 1.75, 0], [1.66, 1.86, 0], .06, mirror=False), f.scallops(range(52, 112, 14), .07)], drop=RIM + "hornRoot noseHorn noseRoot")

f = Frill(C, .95, .98)
row(C, "einiosaurus", "Einiosaurus procurvicornis, Late Cretaceous (74 Ma) of Montana: 4.5 m; its nose horn bends strongly forward and down like a can opener, the brow carries only low bumps, and two long straight spikes stand up from the back of the frill.", .87,
    colors=skin("#85714f", "#5b4b36", "#cdbd98", "#b8672e", "#dca050", horn="#d0c098"),
    shapes=[f.shapes(holes=(.38, .28, .05, .44)), horn("noseHorn", [2.24, 1.14, 0], [2.3, 1.98, 0], [2.86, 1.5, 0], .14, mirror=False, n=10, aspect=1.5), f.spike("spikeP3", 14, .72, .075, side=.08), f.scallops(range(34, 112, 13), .065)], drop=RIM)

f = Frill(C, .95, .98)
row(C, "achelousaurus", "Achelousaurus horneri, Late Cretaceous (74 Ma) of Montana: 6 m; rough bosses where others have horns, over the nose and the eyes, and two frill spikes that sweep back and bend outward -- named for the river god whose horn Heracles broke off.", 1.14,
    colors=skin("#6a7058", "#474c3c", "#bcb490", "#4e7a86", "#9cb8a4", horn="#8c806a", hornBase="#56493a"),
    shapes=[f.shapes(holes=(.36, .27, .05, .44)), NOSE, f.spike("spikeP3", 17, .55, .09, side=.42, bend=-.03), f.scallops(range(38, 112, 13), .07)], drop=RIM + "hornRoot noseHorn noseRoot")

f = Frill(C, .9, 1.0)
row(C, "nasutoceratops", "Nasutoceratops titusi, Late Cretaceous (75 Ma) of Utah: 4.5 m; the nose unusually big, high and round, a low blade instead of a nose horn, and brow horns as long as the head that curve out and forward like a Texas bull's; a plain round frill edged with low half-moons.", .87,
    build=[{"on": "^head/(snout|noseRoot)", "at": [2.1, 1.0, 0], "by": [.95, 1.28, 1.3]}],
    colors=skin("#86664a", "#584030", "#d6bc92", "#7c3a26", "#c87a3c", horn="#c4b48e"),
    shapes=[f.shapes(holes=(.36, .27, .05, .44)), horn("browHorn", [1.95, 1.4, .17], [2.15, 1.72, .74], [2.78, 1.66, .5], .1, n=9), f.scallops(range(8, 112, 15), .075, long=.7)], drop=RIM + "hornRoot browBoss noseHorn")

f = Frill(C, .95, 1.0)
row(C, "albertaceratops", "Albertaceratops nesmoi, Late Cretaceous (77.5 Ma) of Alberta: 5.8 m; a short-frilled horned dinosaur that kept the long brow horns; a bony ridge over the nose, and from the back of the frill two great flat hooks that bend outward.", 1.1,
    colors=skin("#6c6a4a", "#484a34", "#c2b88e", "#a08a3c", "#d8c46c", horn="#a89674"),
    shapes=[f.shapes(holes=(.36, .27, 0, .44)), horn("browHorn", [1.95, 1.4, .17], [2.2, 1.78, .36], [2.62, 1.84, .5], .095, n=8), f.spike("hookP1", 20, .22, .15, side=.5, bend=-.1, aspect=.5), f.scallops(range(46, 112, 14), .07)], drop=RIM + "hornRoot browBoss noseHorn")

f = Frill(C, 1.0, 1.0)
row(C, "medusaceratops", "Medusaceratops lokii, Late Cretaceous (77.5 Ma) of Montana: 6 m; long upright brow horns, a low nose, and the frill's edge fringed with curling hooks -- three on each side that bend out and down like Medusa's snakes.", 1.15,
    colors=skin("#585f52", "#3a4038", "#b0ac90", "#54793e", "#a0ba5c", horn="#70654e", rim="#8aa048"),
    shapes=[f.shapes(holes=(.36, .27, 0, .44)), horn("browHorn", [1.95, 1.4, .17], [2.05, 1.86, .28], [2.36, 2.1, .34], .095, n=8), f.spike("hookP1", 14, .2, .13, lift=-.16, side=.2, bend=-.14, color="@rim"), f.spike("hookP2", 33, .24, .12, lift=-.16, side=.16, bend=-.14, color="@rim"), f.spike("hookP3", 52, .2, .1, lift=-.12, side=.06, bend=-.1, color="@rim"), f.scallops((70, 84, 98), .075)], drop=RIM + "hornRoot browBoss noseHorn")

f = Frill(P, .42, .62)
row(P, "leptoceratops", "Leptoceratops gracilis, Late Cretaceous (68-66 Ma) of Alberta and Wyoming: 2 m, sheep-sized, without horns and with hardly a frill, living beside the giant Triceratops; a deep head, a strong beak, short fore legs, so that it may have trotted on its hind ones.", 1.2,
    build=[{"on": "^(head|eye|snout|jaw)", "at": [.5, .36, 0], "by": [1.04, 1.16, 1.06]}],
    colors={"body": "#7e6e48", "front": "#7e6e48", "neck": "#7e6e48", "head": "#86754c", "cheek": "#8a5a3a", "frill": "#8a7a50", "back": "#5c5238", "belly": "#d4c49a", "tail": "#7e6e48", "leg": "#665838"},
    shapes=[f.shapes(), ell("frillBase", [.49, .44, 0], [.045, .085, .1], None, .06, 66), ell("frillRoot", [.47, .45, 0], [.025, .07, .08], None, .05, 52)], drop="")

if __name__ == "__main__": save()
