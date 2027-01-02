"""THE RACING CAR (2027-01-01; docs/modern.md): a Formula 1 car of the ground-effect years, in the vehicle frame (kit.py: the ground
under its middle, +x its nose, +z its right)."""
import math
from kit import item, box, rod, lathe, loft, sphere, ring, sweep, plate, use, write, loft_z, cr_at, hole
from vehicles import W, wheels
from street import text3


COVER = {"rim": "carbon", "hub": "carbon"}   # (the discs that close the wheels)


def marked(pair, z):
    """the yellow ring on each tyre's wall, turning with its wheel"""
    for h in pair:
        while h["parts"][0].get("type") == "hinge": h = h["parts"][0]
        (x, y, _), r = h["parts"][0]["at"], h["parts"][0]["params"]["r"]
        h["parts"].append(ring("mark", "mark", r * .82, .006, [x, y, z, 0, 90, 0], sides=5))
    return pair


def formula_car():
    # A FORMULA 1 CAR of 2022-2025: 5.6 m long, 2.0 m wide, 0.97 m high, wheelbase 3.6 m, 18-inch wheels 0.72 m high; the floor does
    # half the work. Rules fix most of this silhouette: nose and front wing in four sweeping planes, the halo over the cockpit, the
    # sidepods, the engine cover rising to the airbox, the rear wing rolled into its end plates.
    r, xf, xr, wf, wr = 0.36, 1.85, -1.75, 0.305, 0.405
    tf, tR = 2.0 - wf, 2.0 - wr
    R = [0.05, 0.07]
    tub = [[-0.1, .3, .09, .66, .24], [0.35, .3, .09, .64, .26], [0.95, .28, .1, .62, .24], [1.6, .2, .15, .58, .17], [2.2, .15, .17, .46, .125], [2.76, .12, .15, .3, .1], [2.92, .07, .16, .24, .06]]
    cover = [[-2.35, .07, .3, .5, .05], [-1.9, .12, .22, .62, .05], [-1.2, .22, .12, .78, .06], [-0.7, .3, .09, .9, .09], [-0.34, .32, .09, .94, .11], [-0.1, .3, .09, .9, .11]]
    zt = lambda x, y: loft_z(tub, R, x, y)
    fin3 = lambda id_, mat, pts, t, z, **k: plate(id_, mat, pts, t, [0, 0, z], **k)
    # (the front wing: four planes, each higher and steeper than the one before it, running back and up toward the wheel)
    plane = lambda k, x0, x1, c, y, lift: loft(f"wing{k}", "paint" if k else "dark", [[z, .006, -x - c / 2, -x + c / 2, .004] for z, x in ((.0, x0), (.55, (x0 + x1) / 2 + .02), (.94, x1))], .004, seg=1, at=[0, y, 0, 0, 90 - lift, 90], mirror="z")
    arm = lambda id_, a, b, t=0.013: rod(id_, "carbon", t, a, b, 6, stretch=[1, 1, 1], mirror="z")
    def corner(k, x, z, inner, y0):
        """one wheel's suspension: two wishbones (two arms each, meeting at the upright), the push rod, the brake duct"""
        return [arm(f"arm{k}{j}", [x + d, y0 + h, inner], [x + d * .12, r + u, z]) for j, (d, h, u) in enumerate(((.38, .0, -.14), (-.3, .0, -.14), (.3, .2, .15), (-.36, .2, .15)))] + \
               [arm(f"pushrod{k}", [x + .04, y0 + .26, inner + .01], [x, r - .1, z - .04], .011), lathe(f"duct{k}", "dark", [[0, -.09], [.19, -.09], [.2, .04], [0, .04]], [x, r, z, 0, 90, 0], sides=18, mirror="z")]
    parts = [
        # (the survival cell with its cockpit cut in the top, the engine cover and the airbox over the driver's head)
        loft("tub", "paint", tub, R, seg=4, corner=5, double=True, holes=[{"x": [-0.08, 0.78], "y": [.5, 9], "side": "both", "all": True, "z": [0, .2]}]),
        loft("cover", "paint", cover, [0.06, 0.05], seg=4, corner=5), loft("airbox", "paint", [[-0.62, .12, .78, .93, .09], [-0.3, .15, .76, .965, .1], [-0.12, .14, .78, .965, .1]], [0.04, 0.06], seg=2), box("airboxMouth", "dark", [0.012, 0.13, 0.19], [-0.118, 0.875, 0]),
        plate("sharkFin", "paint2", [[-0.6, .86], [-0.75, .93], [-1.75, .8], [-1.95, .6], [-1.2, .74]], 0.012, [0, 0, 0]),
        # (the sidepods: the inlet, undercut below, sloping down to the coke-bottle waist behind)
        loft("pod", "paint2", [[-1.55, .1, .1, .3, .08], [-1.1, .2, .11, .45, .17], [-0.4, .27, .16, .56, .25], [0.12, .28, .25, .6, .26], [0.3, .26, .31, .59, .25]], [0.08, 0.06], seg=4, corner=4, at=[0, 0, 0.44], mirror="z"), box("inlet", "dark", [0.012, 0.2, 0.4], [0.3, 0.455, 0.44], mirror="z"),
        *[box(f"gill{k}", "dark", [0.1, 0.008, 0.02], [-0.55 - .11 * k, .55 - .022 * k, .5], along={"n": 3, "from": [0, 0, -.07], "to": [0, 0, .07]}, mirror="z") for k in range(4)],
        # (the floor: one plank-thin sheet out to the wheels' inner faces, its tunnels' inlet before, the fences, the plank, the diffuser rising behind)
        plate("floor", "carbon", [[1.0, .28], [0.95, .62], [0.7, .78], [-1.15, .78], [-1.4, .52], [-2.1, .5], [-2.1, -.5], [-1.4, -.52], [-1.15, -.78], [0.7, -.78], [0.95, -.62], [1.0, -.28]], 0.02, [0, 0.085, 0, 0, 90, 0]), box("plank", "wood", [3.0, 0.03, 0.3], [-0.4, 0.06, 0]), plate("floorEdge", "carbon", [[0.62, .08], [-1.1, .08], [-1.1, .12], [0.3, .17], [0.62, .2]], 0.01, [0, 0, .775], mirror="z"),
        *[plate(f"fence{k}", "carbon", [[1.0 - .05 * k, .09], [.5, .09], [.5, .2], [.9 - .05 * k, .26]], 0.008, [0, 0, .36 + .1 * k], mirror="z") for k in range(3)],
        box("diffuser", "carbon", [0.62, 0.012, 1.0], [-2.32, 0.19, 0, 0, 0, -19]), box("diffuserFin", "carbon", [0.5, 0.16, 0.01], [-2.3, 0.14, 0, 0, 0, -8], along={"n": 5, "from": [0, 0, -.48], "to": [0, 0, .48]}),
        # (the cockpit: the seat, the wheel with its screen, the headrest round the driver, the halo on its pylon, the mirrors, the screen's lip)
        box("seat", "dark", [0.5, 0.03, 0.34], [0.35, 0.26, 0]), box("seatBack", "dark", [0.05, 0.5, 0.36], [0.02, 0.45, 0, 0, 0, 28]), box("headrest", "pad", [0.1, 0.16, 0.36], [-0.08, 0.68, 0], round=0.03), box("headSide", "pad", [0.34, 0.1, 0.05], [0.08, 0.66, 0.2], mirror="z", round=0.02),
        box("wheel", "dark", [0.03, 0.13, 0.19], [0.62, 0.56, 0, 0, 0, -18]), rod("wheelGrip", "dark", 0.014, [0.61, 0.5, .115], [0.63, 0.62, .115], 8, mirror="z"), box("wheelScreen", "screen", [0.006, 0.05, 0.1], [0.602, 0.575, 0, 0, 0, -18]), rod("column", "dark", 0.02, [0.63, 0.555, 0], [0.9, 0.5, 0], 8), box("dashHoop", "carbon", [0.05, 0.1, 0.44], [0.8, 0.59, 0]),
        sweep("halo", "halo", [[-0.2, .7, .26], [0.05, .77, .275], [0.4, .84, .24], [0.66, .865, .13], [0.74, .868, 0], [0.66, .865, -.13], [0.4, .84, -.24], [0.05, .77, -.275], [-0.2, .7, -.26]], 0.026, sides=8, seg=4), sweep("haloPylon", "halo", [[0.74, .865, 0], [0.85, .78, 0], [0.9, .6, 0]], None, section=[0.05, 0.022], up=[0, 0, 1], seg=3),
        box("mirrorShell", "paint2", [0.06, 0.07, 0.2], [0.78, .68, .45], mirror="z", round=0.02), box("mirrorGlass", "glass", [0.006, 0.05, 0.17], [0.748, .68, .45], mirror="z"), rod("mirrorStalk", "carbon", 0.008, [0.78, .655, .4], [0.78, .55, .25], 6, mirror="z"), box("camera", "paint2", [0.12, 0.04, 0.16], [-0.42, 0.99, 0]), box("cameraPost", "carbon", [0.05, 0.04, 0.03], [-0.42, 0.965, 0]), rod("pitot", "dark", 0.004, [1.5, .57, 0], [1.5, .68, 0], 4), rod("pitotTip", "dark", 0.004, [1.5, .68, 0], [1.56, .68, 0], 4),
        # (the front wing on the nose's tip, its end plates turned out; the rear wing: two planes, the end plates, the beam wing, the pylon)
        *[plane(k, *q) for k, q in enumerate(((2.78, 2.68, .24, .095, 3), (2.62, 2.54, .15, .125, 6), (2.5, 2.43, .13, .165, 9), (2.39, 2.33, .11, .2, 12)))],
        plate("frontEnd", "paint2", [[2.82, .06], [2.27, .06], [2.25, .2], [2.27, .37], [2.4, .35], [2.7, .18]], 0.012, [0, 0, .945], mirror="z"), box("wingHanger", "carbon", [0.5, 0.1, 0.015], [2.6, .15, .09, 0, 0, -6], mirror="z"),
        *[box(id_, m, [c, .016, 1.02], [x, y, 0, 0, 0, a]) for id_, m, c, x, y, a in (("rearMain", "paint", .3, -2.35, .87, -10), ("rearFlap", "paint2", .16, -2.56, .935, -34), ("beamWing", "carbon", .2, -2.42, .42, -14), ("beamFlap", "carbon", .12, -2.58, .47, -32))],
        plate("rearEnd", "paint2", [[-2.2, .3], [-2.2, .78], [-2.26, .93], [-2.66, .97], [-2.66, .7], [-2.5, .3]], 0.014, [0, 0, .515], mirror="z"), plate("rearPylon", "carbon", [[-2.15, .48], [-2.28, .5], [-2.38, .87], [-2.48, .87], [-2.42, .5], [-2.3, .36], [-2.15, .36]], 0.02, [0, 0, .05], mirror="z"),
        rod("exhaust", "steel", 0.05, [-2.1, .5, 0], [-2.44, .53, 0], 14), box("crash", "carbon", [0.45, 0.12, 0.1], [-2.43, .33, 0]), box("rainLight", "lamp-red", [0.02, 0.09, 0.08], [-2.66, .33, 0]), box("rainSide", "lamp-red", [0.02, 0.16, 0.012], [-2.668, .84, .515], mirror="z"),
        # (the wheels, their covers and the yellow mark of the tyre, the deflectors over the front pair, the suspension, the driveshafts)
        *corner("F", xf, tf / 2 - .12, .14, .3), *corner("R", xr, tR / 2 - .17, .12, .3), rod("driveshaft", "steel", 0.022, [xr, .34, .1], [xr, r, tR / 2 + wr / 2 - .05], 8, mirror="z"),
        *marked(wheels([xf], tf, r, wf, spokes=0, rim=0.7, mats=COVER, name="front", lock=18), 1.001), *marked(wheels([xr], tR, r, wr, spokes=0, rim=0.7, mats=COVER, name="rear"), 1.001),
        *[p for s, right in ((1, (1, 0, 0)), (-1, (-1, 0, 0))) for p in text3(f"number{s}", "white", "7", 0.16, [-1.25, .78, s * .008], right, (0, 1, 0), (0, 0, s), weight=0.2, depth=0.004)],
    ]
    return item("Formula 1 car", "vehicle", "a Formula 1 car of the ground-effect rules of 2022-2025: 5.6 m long, 2 m wide, under a metre high, 800 kg with its driver, some 1000 hp -- the driver lying in a carbon tub under the halo, the nose low over a front wing of four planes, sidepods cut away beneath, the engine cover running back from the airbox to a narrow waist, a floor of tunnels ending in the diffuser, the rear wing rolled between its end plates; bare wheels on thin wishbones, 18-inch rims under covers, slick tyres",
        {"paint": {"pick": ["#b3161c", "#14203c", "#e8702a", "#0f5a46", "#c9ccd0"]}, "paint2": {"pick": ["#1b1c1f", "paint-white", "#1f6fb2"]}, "carbon": "#1d1e20", "dark": "#121314", "halo": "#1d1e20", "pad": "#3a3c40", "screen": "screen", "glass": "glass", "wood": "#6a5138", "steel": "steel", "mark": "paint-yellow", "white": "paint-white"},
        parts, params={"steer": 0}, markers=[{"role": "seat", "at": [0.35, 0.3, 0], "data": {"face": 0, "driver": 1}}], era="2022-2026")


WHERE = "modern/vehicles/"
MADE = {"formula-car": formula_car}


def write_all():
    for name, make in MADE.items(): write(WHERE + name, make(), "vehicles")

GROUPS = {"vehicles": "vehicles"}
