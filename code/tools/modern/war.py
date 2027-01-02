#!/usr/bin/env python3
"""WAR MACHINES OF THE MUSEUMS AND THE NEWSREELS (2027-01-01), in the vehicle frame of kit.py (the ground under the middle, +x the
front, +z the right): three German tanks of 1942-1945 from one running gear (`tank`), the four-engined bomber, the flying bomb
and the rocket, the stealth bomber, the small quadcopter, the shoulder-fired missile, the landing craft -- and the
racing bicycle with its carbon frame, which is the town bicycle stripped.

    python3 code/tools/modern/war.py [name ...]        # -> assets/items/modern/**, registered
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import item, box, rod, lathe, loft, sphere, ring, sweep, plate, use, hinge, loft_z, cr_at, tube
from air import W, surface, leg
from planes import on_wing, roundel
from arms import longgun_hold
from instrumentgen import publish, ROOT

rad = math.radians
arc = lambda x, y, r, a, b, n=7: [[x + r * math.cos(rad(a + (b - a) * i / n)), y + r * math.sin(rad(a + (b - a) * i / n))] for i in range(n + 1)]


# ---- THREE TANKS ----------------------------------------------------------------------------------------------------
def running_gear(axles, r, layers, front, back, zt, tw, rollers=()):
    """both tracks: a closed belt with its shoes round the driving sprocket (`front` x, y, r), the idler (`back`) and the
    road wheels: `axles` their x, r their radius, `layers` for odd and even axles the wheels' z off the track's middle"""
    top = [[x, y + 0.03] for x, y in rollers[::-1]] if rollers else [[x, 2 * r + 0.075] for x in axles]
    top = sorted(top, reverse=True)
    loop = [[x, 0.035] for x in sorted(axles)] + arc(*front, -55, 95) + top + arc(*back, 85, 235)
    shoes, step, carry = [], 0.15, 0.0
    for (x0, y0), (x1, y1) in zip(loop, loop[1:] + loop[:1]):
        L, a = math.hypot(x1 - x0, y1 - y0), math.degrees(math.atan2(y1 - y0, x1 - x0))
        while carry < L:
            shoes.append([round(x0 + (x1 - x0) * carry / L, 3), round(y0 + (y1 - y0) * carry / L, 3), zt, 0, 0, round(a, 1)]); carry += step
        carry -= L
    def wheel(id_, places, rad_, w, mat="paint", tyre=True):
        rim = rad_ * 0.86 if tyre else rad_
        return [tyre and lathe(id_ + "Tyre", "rubber", [[rim - 0.01, -w / 2], [rad_, -w / 2], [rad_, w / 2], [rim - 0.01, w / 2]], places, sides=22, mirror="z"),
                lathe(id_, mat, [[0, -w * 0.3], [rim * 0.86, -w * 0.3], [rim, -w * 0.46], [rim, w * 0.46], [rim * 0.86, w * 0.3], [rim * 0.4, w * 0.3], [rim * 0.3, w * 0.8], [0, w * 0.8]], places, sides=22, mirror="z")]
    return [sweep("belt", "track", [[round(x, 3), round(y, 3), zt] for x, y in loop], None, section=[0.03, tw], up=[0, 0, 1], closed=True, seg=1, mirror="z"),
            box("shoe", "track", [0.085, 0.056, tw + 0.02], shoes, mirror="z"),
            *[p for k, dz in enumerate(layers) for p in wheel(f"road{k}", [[x, r + 0.055, zt + z, 0, 90, 0] for x in axles[k::len(layers)] for z in dz], r, 0.085)],
            rod("axle", "dark", 0.05, [0, r + 0.055, zt - tw / 2 - 0.12], [0, r + 0.055, zt + max(z for l in layers for z in l)], 8, at=[[x, 0, 0] for x in axles], mirror="z"),
            *wheel("sprocket", [[front[0], front[1], zt + z, 0, 90, 0] for z in (-tw * 0.3, tw * 0.3)], front[2] - 0.03, 0.05, tyre=False), *wheel("idler", [[back[0], back[1], zt + z, 0, 90, 0] for z in (-tw * 0.2, tw * 0.2)], back[2] - 0.03, 0.05, tyre=False),
            *[rod(f"hub{i}", "paint", 0.12, [q[0], q[1], zt - tw / 2 - 0.12], [q[0], q[1], zt + tw * 0.36], 12, mirror="z") for i, q in enumerate((front, back))],
            box("tooth", "track", [0.07, 0.06, 0.05], [[front[0] + (front[2] - 0.02) * math.cos(a), front[1] + (front[2] - 0.02) * math.sin(a), zt + z, 0, 0, round(math.degrees(a), 1)] for a in [k * math.pi / 8 for k in range(16)] for z in (-tw * 0.3, tw * 0.3)], mirror="z"),
            rollers and rod("roller", "rubber", 0.1, [0, 0, zt - tw * 0.35], [0, 0, zt + tw * 0.3], 12, at=[[x, y - 0.1, 0] for x, y in rollers], mirror="z"),
            rollers and rod("rollerArm", "paint", 0.035, [0, 0, zt - tw / 2 - 0.12], [0, 0, zt - tw * 0.3], 8, at=[[x, y - 0.1, 0] for x, y in rollers], mirror="z")]


def cannon(x0, x1, y, r, brake=True):
    """the long gun from the mantlet to its double-baffled muzzle brake"""
    return [tube("barrel", "paint", [[r * 1.55, 0], [r * 1.5, (x1 - x0) * 0.3], [r * 1.2, (x1 - x0) * 0.32], [r, x1 - x0 - 0.1], [0, x1 - x0 - 0.1]], x0, y, sides=16),
            tube("brake", "paint", [[r * 0.9, 0], [r * 1.5, 0.03], [r * 1.5, 0.13], [r * 1.05, 0.15], [r * 1.05, 0.24], [r * 1.6, 0.26], [r * 1.6, 0.4], [r * 1.25, 0.44], [r * 0.75, 0.44], [r * 0.75, 0.3], [0, 0.3]], x1 - 0.44, y, sides=16)]


def balkenkreuz(x, y, z, tilt=0, k=1.0):
    """the plain black cross edged in white on both flanks"""
    at = lambda dz: [x, y, round(z + dz, 4), 0, tilt, 0]
    return [box("crossWideH", "white", [0.36 * k, 0.14 * k, 0.014], at(0), mirror="z"), box("crossWideV", "white", [0.14 * k, 0.36 * k, 0.0144], at(0), mirror="z"),
            box("crossH", "black", [0.362 * k, 0.085 * k, 0.018], at(0), mirror="z"), box("crossV", "black", [0.085 * k, 0.362 * k, 0.0184], at(0), mirror="z")]


def cupola(x, y, z, r=0.36, h=0.24):
    return [lathe("cupola", "paint", [[r, -0.03], [r, h * 0.75], [r * 0.85, h], [0, h + 0.02]], [x, y, z], sides=22),
            box("slit", "dark", [0.02, 0.05, 0.17], [[round(x + r * math.cos(a), 3), round(y + h * 0.45, 3), round(z - r * math.sin(a), 3), round(math.degrees(a), 1), 0, 0] for a in [math.pi * k / 3.5 for k in range(7)]])]


PANZER = {"paint": {"pick": ["#a8935e", "#5c6064", "#8f7f52", "#6a6d4c"]}, "track": "#3a3632", "rubber": "rubber", "dark": "#1e1f1e", "black": "#161616", "white": "#e6e2d6", "wood": "ash"}


def tank(name, about, era, gear, lower, upper, turret, gun, extra, top):
    """a tank of `gear` (running_gear's arguments), the tub between its tracks, the upper hull over them, the turret
    (turning by `turret`) with the gun in it (up and down by `gun`)"""
    gx, x1, gy, r, mantlet = gun
    ty = min(s[2] for s in turret)
    head = [loft("turretBody", "paint", turret, 0.03, seg=1, corner=2), lathe("turretRing", "dark", [[0.9, 0], [0.9, 0.1]], [0, ty - 0.07, 0], caps=False, sides=28), *top, hinge("gun", [gx, gy, 0], [*mantlet, *cannon(gx, x1, gy, r)], axis=(0, 0, 1), max_=15, by="gun")]
    return item(name, "vehicle", about, PANZER,
                [loft("tub", "paint", lower, 0.02, seg=1, corner=2), loft("hull", "paint", upper, 0.02, seg=1, corner=2), *running_gear(**gear), *extra, hinge("turret", [0, ty, 0], head, max_=180, by="turret")],
                params={"turret": 0, "gun": 0}, era=era, region="Germany, Europe, North Africa")


def tools_on(x0, x1, y, z):
    """the spade, the axe and the tow cable lashed along the sponson's top"""
    return [rod("shaft", "wood", 0.018, [x0, y + 0.03, z], [x0 + 1.0, y + 0.03, z], 6), box("spade", "dark", [0.26, 0.02, 0.2], [x0 + 1.1, y + 0.022, z]), rod("axe", "wood", 0.018, [x0, y + 0.03, -z], [x0 + 0.8, y + 0.03, -z], 6), box("axeHead", "dark", [0.07, 0.03, 0.2], [x0 + 0.76, y + 0.03, -z]),
            sweep("cable", "dark", [[x0 - 0.2, y + 0.018, z - 0.12], [(x0 + x1) / 2, y + 0.018, z - 0.16], [x1, y + 0.018, z - 0.1]], 0.02, sides=6, mirror="z")]


def panzer_iv():
    axles = [1.65 - 0.47 * k for k in range(8)]
    return tank("Panzer IV", "the PANZER IV in its long-gunned form (Ausf. H, 1943-1945), the German army's workhorse: hull 5.9 m, 7 m with the gun, 2.9 m wide, 2.7 m high, 25 t -- eight small road wheels a side in pairs, four return rollers, the sprocket in front; a stepped box of a hull with the driver's visor and the bow machine gun, a many-sided turret with its stowage bin behind, the 7.5 cm gun with its muzzle brake (`turret` turns, `gun` lifts)", "1943-1945",
        dict(axles=axles, r=0.235, layers=[(-0.1, 0.1)], front=(2.42, 0.68, 0.36), back=(-2.45, 0.6, 0.3), zt=1.22, tw=0.4, rollers=[(1.45, 1.04), (0.45, 1.05), (-0.6, 1.05), (-1.6, 1.03)]),
        [[-2.72, 0.9, 0.75, 1.2], [-2.5, 0.9, 0.4, 1.25], [2.3, 0.9, 0.4, 1.25], [2.82, 0.9, 0.82, 1.1]],
        [[-2.75, 1.38, 1.14, 1.6], [-0.95, 1.38, 1.14, 1.72], [1.42, 1.38, 1.14, 1.72], [1.52, 1.38, 1.14, 1.68]],
        [[-1.05, 0.72, 1.74, 2.28, 0.6], [-0.5, 1.0, 1.74, 2.32, 0.84], [0.62, 1.0, 1.74, 2.32, 0.84], [0.95, 0.78, 1.74, 2.24, 0.66]],
        (1.0, 4.06, 2.02, 0.055, [box("mantlet", "paint", [0.24, 0.4, 0.72], [1.06, 2.02, 0]), tube("sleeve", "paint", [[0.17, 0], [0.13, 0.42], [0, 0.42]], 1.12, 2.02)]),
        [box("fender", "paint", [5.5, 0.025, 0.44], [0, 1.14, 1.22], mirror="z"), box("visor", "dark", [0.03, 0.07, 0.3], [1.525, 1.5, -0.5]), box("visorLid", "paint", [0.06, 0.06, 0.38], [1.545, 1.57, -0.5]), sphere("ball", "paint", 0.14, [1.5, 1.45, 0.5]), rod("bowGun", "dark", 0.016, [1.5, 1.45, 0.5], [1.95, 1.45, 0.5], 8),
         lathe("headlamp", "dark", [[0, 0], [0.08, 0.02], [0.08, 0.1], [0, 0.11]], [2.35, 1.2, -1.2, 0, 0, -90], sides=12), box("spareTrack", "track", [0.05, 0.16, 0.36], [[2.835, 0.95, z] for z in (-0.4, 0, 0.4)]), rod("muffler", "dark", 0.17, [-2.86, 0.98, -0.75], [-2.86, 0.98, 0.45], 14),
         box("grille", "dark", [0.9, 0.03, 0.5], [-1.9, 1.655, 0.7, 0, 0, -3.8], mirror="z"), *tools_on(-0.2, 1.3, 1.72, 1.24), *balkenkreuz(0.3, 1.45, 1.382, k=0.9)],
        [*cupola(-0.5, 2.3, 0, 0.35, 0.3), box("bin", "paint", [0.42, 0.42, 1.25], [-1.24, 2.02, 0]), box("sideHatch", "paint", [0.5, 0.36, 0.04], [0.2, 2.0, 0.93, 0, -15.4, 0], mirror="z"), rod("lifting", "dark", 0.025, [0.5, 2.3, 0.4], [0.5, 2.38, 0.4], 6, mirror="z")])


def panther():
    axles = [2.0 - 0.56 * k for k in range(8)]
    return tank("Panther", "the PANTHER (Ausf. G, 1944-1945): hull 6.9 m, 8.7 m with the gun, 3.3 m wide, 3 m high, 45 t -- the steep sloped glacis and sloped sides learned from the T-34, large overlapping road wheels, broad tracks, a narrow-fronted turret with a round mantlet and the long 7.5 cm gun (`turret` turns, `gun` lifts)", "1943-1945",
        dict(axles=axles, r=0.43, layers=[(-0.24, 0.24), (-0.08, 0.08)], front=(2.85, 0.84, 0.36), back=(-2.85, 0.72, 0.32), zt=1.3, tw=0.66),
        [[-3.2, 0.9, 0.9, 1.3], [-2.95, 0.9, 0.56, 1.3], [2.75, 0.9, 0.56, 1.3], [3.4, 0.9, 1.16, 1.28]],
        [[-3.42, 1.55, 1.24, 1.86, 1.16], [2.1, 1.55, 1.24, 1.9, 1.16], [3.4, 1.3, 1.2, 1.26, 1.24]],
        [[-1.15, 0.78, 1.93, 2.6, 0.56], [0.1, 1.05, 1.93, 2.68, 0.72], [1.15, 0.9, 1.93, 2.58, 0.66]],
        (1.15, 5.23, 2.26, 0.055, [rod("mantlet", "paint", 0.3, [1.18, 2.26, -0.78], [1.18, 2.26, 0.78], 20), tube("sleeve", "paint", [[0.2, 0], [0.15, 0.5], [0, 0.5]], 1.4, 2.26)]),
        [box("fender", "paint", [1.0, 0.025, 0.62], [3.0, 1.24, 1.34], mirror="z"), sphere("ball", "paint", 0.17, [2.55, 1.66, 0.55]), rod("bowGun", "dark", 0.016, [2.6, 1.68, 0.55], [3.1, 1.68, 0.55], 8), box("driverScope", "dark", [0.16, 0.12, 0.26], [1.85, 1.94, -0.55]),
         lathe("headlamp", "dark", [[0, 0], [0.08, 0.02], [0.08, 0.1], [0, 0.11]], [2.9, 1.5, -1.05, 0, 0, -90], sides=12), rod("lampFoot", "dark", 0.02, [2.95, 1.35, -1.05], [2.95, 1.46, -1.05], 6), box("skirt", "paint", [5.2, 0.34, 0.012], [-0.2, 1.1, 1.645], mirror="z"), box("skirtRail", "paint", [5.2, 0.03, 0.12], [-0.2, 1.255, 1.59], mirror="z"),
         rod("exhaust", "dark", 0.07, [-3.5, 1.1, 0.3], [-3.5, 1.85, 0.3], 10, mirror="z"), box("exhaustFoot", "dark", [0.2, 0.16, 0.16], [-3.42, 1.3, 0.3], mirror="z"), box("bin", "paint", [0.2, 0.4, 0.5], [-3.5, 1.5, 0.95], mirror="z"),
         lathe("fan", "dark", [[0.36, 0], [0.36, 0.03], [0.3, 0.04], [0, 0.03]], [-2.3, 1.865, 0.6], sides=20, mirror="z"), box("grille", "dark", [0.34, 0.025, 0.5], [[-2.95, 1.865, 0.6], [-1.6, 1.875, 0.6]], mirror="z"), *tools_on(-0.9, 0.9, 1.88, 1.0)],
        [*cupola(-0.45, 2.63, -0.3, 0.34, 0.26), lathe("rearHatch", "paint", [[0.24, 0], [0.24, 0.05], [0, 0.06]], [-1.13, 2.28, 0.05, 0, 0, 90], sides=18), *balkenkreuz(0.1, 2.32, 0.885, -23.8, 0.9)])


def tiger():
    axles = [2.05 - 0.52 * k for k in range(8)]
    return tank("Tiger", "the TIGER I (1942-1945): hull 6.3 m, 8.5 m with the gun, 3.7 m wide, 3 m high, 57 t -- a slab-sided box with an upright front plate, interleaved road wheels in four rows on the widest of tracks, the horseshoe turret with its full-width mantlet and the long 8.8 cm gun (`turret` turns, `gun` lifts)", "1942-1945",
        dict(axles=axles, r=0.4, layers=[(-0.27, 0.27), (-0.09, 0.09)], front=(2.78, 0.86, 0.4), back=(-2.72, 0.7, 0.32), zt=1.42, tw=0.72),
        [[-3.1, 0.96, 0.9, 1.3], [-2.9, 0.96, 0.47, 1.3], [2.65, 0.96, 0.47, 1.3], [3.16, 0.96, 0.92, 1.18]],
        [[-3.12, 1.56, 1.24, 1.8], [2.02, 1.56, 1.24, 1.8]],
        [[-1.34, 0.42, 1.83, 2.62], [-1.2, 0.72, 1.83, 2.62], [-0.85, 0.96, 1.83, 2.62], [-0.3, 1.06, 1.83, 2.62], [0.9, 0.98, 1.83, 2.62], [1.12, 0.94, 1.83, 2.58]],
        (1.2, 5.29, 2.2, 0.068, [box("mantlet", "paint", [0.26, 0.64, 1.72], [1.22, 2.2, 0]), tube("sleeve", "paint", [[0.25, 0], [0.24, 0.16], [0.17, 0.46], [0, 0.46]], 1.34, 2.2)]),
        [box("fender", "paint", [5.3, 0.025, 0.6], [-0.3, 1.25, 1.5], mirror="z"), box("mudguard", "paint", [0.9, 0.025, 0.72], [2.8, 1.33, 1.42, 0, 0, -6], mirror="z"), box("glacisSide", "paint", [1.0, 0.22, 0.1], [2.5, 1.28, 1.0], mirror="z"),
         box("visor", "dark", [0.03, 0.06, 0.34], [2.03, 1.55, -0.62]), box("visorFrame", "paint", [0.07, 0.06, 0.46], [[2.04, 1.62, -0.62], [2.04, 1.48, -0.62]]), sphere("ball", "paint", 0.17, [2.0, 1.52, 0.62]), rod("bowGun", "dark", 0.016, [2.0, 1.52, 0.62], [2.5, 1.52, 0.62], 8),
         lathe("headlamp", "dark", [[0, 0], [0.09, 0.02], [0.09, 0.1], [0, 0.11]], [1.7, 1.91, -1.1, 0, 0, -90], sides=12), rod("lampFoot", "dark", 0.02, [1.75, 1.78, -1.1], [1.75, 1.86, -1.1], 6, ), box("spareTrack", "track", [0.05, 0.18, 0.62], [3.05, 0.78, 0, 0, 0, -41]),
         lathe("exhaust", "dark", [[0.14, 0], [0.14, 0.5], [0, 0.5]], [-3.28, 1.3, 0.5], sides=14, mirror="z"), box("exhaustFoot", "dark", [0.2, 0.1, 0.24], [-3.18, 1.3, 0.5], mirror="z"),
         box("grille", "dark", [1.5, 0.03, 0.5], [-2.2, 1.805, 1.0], mirror="z"), lathe("engineHatch", "paint", [[0.34, 0], [0.34, 0.04], [0, 0.05]], [-2.2, 1.795, 0], sides=20), *tools_on(-1.0, 1.4, 1.8, 1.4), *balkenkreuz(-0.1, 1.53, 1.562)],
        [*cupola(-0.35, 2.62, -0.52, 0.38, 0.26), lathe("loaderHatch", "paint", [[0.28, 0], [0.28, 0.06], [0, 0.07]], [0.1, 2.61, 0.5], sides=18), box("bin", "paint", [0.4, 0.46, 1.1], [-1.5, 2.22, 0]), box("smoke", "dark", [0.1, 0.14, 0.34], [0.75, 2.5, 1.04], mirror="z")])


# ---- THE FLYING BOMB AND THE ROCKET ---------------------------------------------------------------------------------
def v1():
    # (on its launching trolley: 8.3 m long, 5.4 m span; the body's axis at 1.45 m)
    y, prof = 1.45, [[0.05, 0], [0.2, 0.5], [0.33, 1.4], [0.42, 2.8], [0.42, 5.4], [0.36, 6.3], [0.2, 7.1], [0.05, 7.5], [0, 7.52]]
    X = -3.9
    return item("V-1 flying bomb", "vehicle", "the V-1 (1944-1945), the first cruise missile, as the museums show it on its handling trolley: 8.3 m long, 5.4 m across its plank-straight wings, a steel cigar with a small log propeller on the nose and the pulse-jet's long stovepipe carried over the tail on the fin and a front pylon", {"paint": {"pick": ["#5b6a50", "#6c7a80", "#4e5a46"]}, "under": "#8fa0aa", "dark": "#232422", "steel": "iron", "rubber": "rubber"}, [
        tube("body", "paint", prof, X, y, sides=22), lathe("log", "dark", [[0.05, 0], [0.04, 0.1], [0, 0.14]], [X + 7.5, y, 0, 0, 0, -90], sides=12), box("logBlade", "dark", [0.02, 0.3, 0.04], [[X + 7.56, y, 0], [X + 7.56, y, 0, 0, 90, 0]]),
        *[ring(f"seam{k}", "dark", r + 0.002, 0.006, [X + x, y, 0, 0, 0, 90], sides=4) for k, (x, r) in enumerate(((1.9, 0.364), (3.0, 0.42), (5.3, 0.42)))],
        surface("wing", "paint", [(0, 0.6, -0.5, 0.075), (2.66, 0.55, -0.45, 0.07), (2.7, 0.5, -0.4, 0.05)], y - 0.02, mirror="z"), surface("stab", "paint", [(0, -3.0, -3.65, 0.045), (1.0, -3.0, -3.6, 0.035), (1.03, -3.05, -3.55, 0.02)], y, mirror="z"),
        surface("fin", "paint", [(0, -2.7, -3.7, 0.05), (0.62, -2.85, -3.7, 0.045)], y + 0.15, vertical=True),
        tube("jet", "paint", [[0.17, 0], [0.18, 1.7], [0.28, 2.3], [0.3, 2.9], [0.28, 3.35], [0.25, 3.4], [0.25, 3.25], [0, 3.25]], -4.5, y + 0.95, sides=20), tube("pipe", "dark", [[0.0, 0.004], [0.145, 0.004], [0.145, -0.01], [0.168, -0.01]], -4.5, y + 0.95, sides=20), box("grid", "steel", [0.03, 0.46, 0.02], [[-1.24, y + 0.95, z] for z in (-0.1, 0, 0.1)]),
        loft("pylon", "paint", [[-1.75, 0.05, y + 0.3, y + 0.75], [-1.3, 0.06, y + 0.3, y + 0.75]], 0.02),
        # (the trolley: two saddles on a frame of tubes, four wheels)
        box("saddle", "steel", [0.12, 0.14, 0.7], [[x, y - 0.44, 0] for x in (-1.4, 1.2)]), rod("post", "steel", 0.04, [0, 0.5, 0.3], [0, y - 0.42, 0.3], 8, at=[[x, 0, 0] for x in (-1.4, 1.2)], mirror="z"), rod("beam", "steel", 0.045, [-1.7, 0.5, 0.3], [1.6, 0.5, 0.3], 8, mirror="z"), rod("axle", "steel", 0.035, [0, 0.3, -0.62], [0, 0.3, 0.62], 8, at=[[x, 0, 0] for x in (-1.4, 1.2)]), box("axleFoot", "steel", [0.1, 0.24, 0.1], [[x, 0.41, 0.3] for x in (-1.4, 1.2)], mirror="z"),
        use("wheels", W + "wheel", [[x, 0.3, 0.62] for x in (-1.4, 1.2)], {"r": 0.3, "w": 0.12, "spokes": 0}, mirror="z"), rod("drawbar", "steel", 0.03, [1.5, 0.5, 0], [2.9, 0.2, 0], 8), box("cross", "steel", [0.08, 0.08, 0.66], [1.5, 0.5, 0])
    ], era="1944-1945", region="Germany, France, England")


def v2():
    # (upright on its firing table: 14 m, 1.65 m through, 3.55 m over the fins; four quarters painted black and white as the trials' were)
    b = 1.0
    prof = [[0.62, 0], [0.66, 0.5], [0.78, 2.2], [0.825, 4.2], [0.82, 7.2], [0.72, 9.4], [0.52, 11.3], [0.27, 12.9], [0.06, 13.9], [0, 14.0]]
    r_at = lambda y: next(r0 + (r1 - r0) * (y - y0) / (y1 - y0) for (r0, y0), (r1, y1) in zip(prof, prof[1:]) if y0 <= y <= y1)
    fin = [[0.55, 0.1], [1.4, 0.0], [1.77, 0.15], [1.77, 1.3], [1.3, 2.6], [0.8, 3.95], [0.6, 3.95]]
    return item("V-2 rocket", "vehicle", "the V-2 / A-4 (1942-1945), the first rocket to reach space and the ancestor of the moon rockets, upright on its firing table: 14 m tall, 1.65 m through, four broad fins with the graphite vanes in the jet under them; grey-green, or in the black and white of the trials at Peenemünde, by which the cameras saw it roll", {"paint": {"pick": ["#e8e4d8", "#5f6a52"]}, "black": "#1c1d1c", "steel": "iron", "nozzle": "#4a4a48", "graphite": "#262626"}, [
        lathe("body", "paint", prof, [0, b, 0], sides=28),
        *[lathe(f"quarter{k}", "black", [[r_at(y) + 0.02, y] for y in ys], [0, b, 0, a, 0, 0], sides=8, arc=[0, 90], caps=False, double=True) for k, (ys, a) in enumerate((((4.0, 5.6, 7.2), 0), ((4.0, 5.6, 7.2), 180), ((7.2, 8.4, 9.4, 10.6), 90), ((7.2, 8.4, 9.4, 10.6), 270)))],
        *[plate(f"fin{k}", m, fin, 0.09, [0, b, 0, a, 0, 0]) for k, (m, a) in enumerate((("black", 0), ("paint", 90), ("black", 180), ("paint", 270)))],
        lathe("nozzle", "nozzle", [[0.3, 0.4], [0.52, -0.12], [0.49, -0.12], [0.27, 0.4]], [0, b, 0], sides=22, caps=False, double=True), box("vane", "graphite", [0.2, 0.3, 0.03], [[round(0.42 * math.cos(rad(a)), 3), b - 0.2, round(-0.42 * math.sin(rad(a)), 3), a, 0, 0] for a in (0, 90, 180, 270)]), rod("vaneArm", "steel", 0.03, [0.48, b - 0.1, 0], [0.72, b + 0.1, 0], 6, at=[[0, 0, 0, a, 0, 0] for a in (0, 90, 180, 270)]),
        ring("table", "steel", 1.25, 0.09, [0, 0.9, 0], sides=8), rod("foot", "steel", 0.07, [1.25, 0.9, 0], [1.5, 0.0, 0], 8, at=[[0, 0, 0, a, 0, 0] for a in (45, 135, 225, 315)]), rod("pad", "steel", 0.2, [1.5, 0, 0], [1.5, 0.05, 0], 12, at=[[0, 0, 0, a, 0, 0] for a in (45, 135, 225, 315)]), box("bearer", "steel", [0.34, 0.06, 0.2], [[round(1.28 * math.cos(rad(a)), 3), 0.985, round(-1.28 * math.sin(rad(a)), 3), a, 0, 0] for a in (0, 90, 180, 270)]),
        lathe("deflector", "steel", [[0.9, 0], [0.5, 0.18], [0.12, 0.5], [0, 0.56]], [0, 0, 0], sides=4), rod("stay", "steel", 0.03, [0.5, 0.03, 0], [1.5, 0.03, 0], 6, at=[[0, 0, 0, a, 0, 0] for a in (45, 135, 225, 315)]),
    ], era="1942-1950", region="Germany, England, the Netherlands, America")


# ---- THE BOMBERS ----------------------------------------------------------------------------------------------------
def heavy_bomber():
    # A FOUR-ENGINED BOMBER OF THE B-17 TYPE: 22.8 m long, 31.6 m span, 5.8 m high; written level, set down on its tail wheel
    tilt, R = 5.0, 1.1
    body = [[-17.3, 0.3, 3.0, 3.7], [-15.5, 0.5, 2.7, 3.95], [-12.0, 0.8, 2.25, 4.02], [-7.5, 1.08, 1.85, 4.08], [-3.0, 1.15, 1.72, 4.15], [1.2, 1.15, 1.72, 4.15]]
    front = [[1.18, 1.15, 1.72, 4.15], [2.6, 1.12, 1.74, 3.7], [4.4, 0.85, 1.95, 3.5]]
    wing, wy, dih = [(0, 1.9, -3.9, 0.48), (1.1, 1.75, -3.9, 0.45), (14.6, -0.7, -2.9, 0.16), (15.5, -1.0, -2.75, 0.09), (15.8, -1.5, -2.5, 0.03)], 2.2, 4.5
    wp = lambda s, x, side=1: on_wing(wing, wy, dih, s, x, side)
    eng = [(z, round(wy + z * math.tan(rad(dih)) + 0.1, 3)) for z in (3.4, 7.1)]
    z_at = lambda x, y: loft_z(body, R, x, y)
    gun = lambda id_, a, b, **k: rod(id_, "dark", 0.028, a, b, 6, **k)
    star = [[round(r * math.cos(rad(90 + 36 * k)), 3), round(r * math.sin(rad(90 + 36 * k)), 3)] for k in range(10) for r in [0.47 if k % 2 == 0 else 0.18]]
    plane = [
        loft("body", "paint", body, R, seg=3, corner=6), loft("front", "paint", front, R, seg=3, corner=6), lathe("noseGlass", "pane", [[0.8, 0], [0.74, 0.35], [0.45, 0.7], [0, 0.82]], [4.38, 2.72, 0, 0, 0, -90], sides=20), *[ring(f"noseFrame{k}", "paint", r, 0.02, [4.38 + x, 2.72, 0, 0, 0, 90], sides=5) for k, (x, r) in enumerate(((0.05, 0.8), (0.4, 0.71)))],
        loft("cockpit", "pane", [[0.6, 0.72, 3.9, 4.62, 0.55], [1.5, 0.72, 3.8, 4.62, 0.55], [2.35, 0.66, 3.5, 3.85, 0.55]], [0.05, 0.16], seg=1), loft("cockpitRoof", "paint", [[-0.6, 0.7, 3.9, 4.2, 0.5], [0.55, 0.74, 3.9, 4.68, 0.56], [1.45, 0.72, 4.5, 4.68, 0.56]], [0.05, 0.16], seg=1),
        surface("wing", "paint", wing, wy, dih, mirror="z"), box("aileron", "seam", [0.03, 0.02, 4.6], [-2.45, wp(11, -2.45)[0][1] - 0.002, 10.9, 0, -dih, 0], mirror="z"),
        surface("fin", "paint", [(0, -8.6, -17.1, 0.14), (0.5, -11.6, -17.3, 0.13), (1.2, -13.6, -17.4, 0.12), (2.6, -14.9, -17.2, 0.09), (3.05, -15.5, -16.8, 0.04)], 3.75, vertical=True), box("rudder", "seam", [0.03, 2.5, 0.2], [-16.1, 5.2, 0, 0, 0, 3]), surface("stab", "paint", [(0, -12.6, -16.1, 0.16), (5.6, -14.0, -15.9, 0.07), (6.4, -14.6, -15.6, 0.03)], 3.45, mirror="z"),
        *[p for k, (z, y) in enumerate(eng) for p in (tube(f"nacelle{k}", "paint", [[0.1, 0], [0.42, 0.8], [0.62, 1.8], [0.7, 2.9], [0.68, 3.5], [0.58, 3.62], [0.5, 3.5], [0, 3.5]], -1.0, y, z, sides=20, mirror="z"), lathe(f"radial{k}", "dark", [[0.3, 0], [0.3, 0.14], [0.14, 0.2], [0.12, 0.32], [0, 0.34]], [2.5, y, z, 0, 0, -90], sides=14, mirror="z"),
            use(f"prop{k}", W + "rotor", [2.78, y, z, 0, 0, -90], {"n": 3, "R": 1.76, "c": 0.27, "t": 0.05, "pitch": 30, "hubR": 0.13, "hubH": 0.24}, {"blade": "dark", "hub": "steel"}, mirror="z"))],
        # (the turrets: on the back, the ball under the belly, the tail, the cheeks and the waist)
        lathe("topTurret", "pane", [[0.56, 0], [0.56, 0.22], [0.42, 0.46], [0, 0.56]], [-1.3, 4.1, 0], sides=18), gun("topGun", [-1.1, 4.38, 0.2], [0.2, 4.55, 0.2], mirror="z"), sphere("ball", "paint", 0.56, [-7.2, 1.62, 0]), rod("ballPane", "pane", 0.24, [-6.9, 1.5, 0], [-6.62, 1.38, 0], 14), gun("ballGun", [-6.8, 1.45, 0.32], [-5.8, 1.35, 0.32], mirror="z"),
        loft("tailTurret", "pane", [[-17.75, 0.2, 3.2, 3.8, 0.14], [-17.25, 0.3, 3.1, 4.0, 0.2]], 0.06, seg=1), gun("tailGun", [-17.6, 3.3, 0.1], [-18.3, 3.3, 0.1], mirror="z"), box("waist", "dark", [1.0, 0.56, 0.16], [-9.4, 3.1, round(z_at(-9.4, 3.1), 3), 3.5, 0, 0], mirror="z"), gun("waistGun", [-9.4, 3.05, 0.9], [-9.1, 3.0, 1.8], mirror="z"), gun("noseGun", [4.9, 2.5, 0.0], [5.9, 2.4, 0.0]),
        box("bay", "seam", [3.0, 0.02, 0.03], [[-1.6, 1.722, z] for z in (-0.6, 0, 0.6)]),
        rod("rondelSide", "blue", 0.52, [-11.0, 3.1, round(z_at(-11, 3.1) - 0.1, 3)], [-11.0, 3.1, round(z_at(-11, 3.1) + 0.03, 3)], 24, mirror="z"), plate("star", "white", star, 0.02, [-11.0, 3.1, round(z_at(-11, 3.1) + 0.035, 3)], mirror="z"),
        *roundel("roundL", *wp(11.0, -1.4, -1), (0.8, 0.42), ("blue", "white")), *roundel("roundR", *wp(11.0, -1.4, 1), (0.8, 0.42), ("blue", "white")),
        rod("leg", "steel", 0.1, [0.2, eng[0][1] - 0.3, 3.4], [0.0, 0.72, 3.4], 12, mirror="z"), rod("strut", "steel", 0.05, [-0.7, eng[0][1] - 0.3, 3.4], [0.05, 1.0, 3.4], 8, mirror="z"), rod("axle", "steel", 0.06, [0, 0.72, 3.25], [0, 0.72, 3.8], 8, mirror="z"), use("mainWheel", W + "wheel", [0, 0.72, 3.75], {"r": 0.72, "w": 0.42, "spokes": 0, "rim": 0.5}, mirror="z"),
        rod("tailLeg", "steel", 0.07, [-13.0, 2.6, 0], [-13.3, 1.5, 0], 10), rod("tailFork", "steel", 0.04, [-13.3, 1.5, -0.14], [-13.3, 1.5, 0.14], 8), use("tailWheel", W + "wheel", [-13.3, round(13.3 * math.tan(rad(tilt)) + 0.33, 3), 0], {"r": 0.33, "w": 0.2, "spokes": 0, "rim": 0.5}),
    ]
    return item("Heavy bomber", "vehicle", "a four-engined heavy bomber of the B-17 type, 1936-1950: 22.8 m long, 31.6 m span, sitting on its tail wheel -- a round fuselage with a glazed nose, the great dorsal fin, four radial engines with three-bladed propellers on a low tapering wing, and gun turrets on the back, under the belly, in the tail and the waist", {"paint": {"pick": ["#5a5f42", "#5a5f42", "#b4b8ba"]}, "pane": "window-glass", "dark": "#1d1e1e", "steel": "aluminium", "seam": "#33382d", "blue": "#22335f", "white": "paint-white"},
        [hinge("plane", [0, 0, 0], plane, max_=0, by="sit", at=[5.5, 0.0, 0, 0, 0, tilt])], params={"sit": 0}, era="1936-1950", region="America, England, Europe")


def stealth_bomber():
    # A FLYING WING OF THE B-2 TYPE: 21 m long, 52.4 m span, 5.2 m high. Each half a front and a rear wedge, thick where they meet
    sh, y = 10.5, 2.75                                     # (the nose at sh; the wing's plane)
    le = lambda s: sh - 0.65 * s
    edge = [(0, -21.0, 0.95), (3.0, -19.05, 0.9), (5.2, -17.6, 0.75), (10.4, -21.0, 0.55), (17.8, -16.2, 0.26), (25.2, -21.0, 0.13), (26.2, -20.35, 0.05)]
    mid = lambda s, te: le(s) + 0.45 * (te + sh - le(s))
    at = [0, y, 0, 0, 90, 90]
    half = [loft("front", "paint", [[s, 0.012, -le(s), round(-mid(s, te) + 0.02, 3), h] for s, te, h in edge], 0.008, at=at, seg=1, corner=1, mirror="z"), loft("rear", "paint", [[s, h, round(-mid(s, te), 3), -(te + sh), 0.012] for s, te, h in edge], 0.008, at=at, seg=1, corner=1, mirror="z")]
    return item("Stealth bomber", "vehicle", "a flying wing of the B-2 type (since 1989): 21 m long, 52.4 m from tip to tip, 5.2 m high, no fuselage and no tail -- a black boomerang with a saw-toothed trailing edge, the cockpit's hump with its wrap-round windscreen in the middle and a flat intake on either side of it, standing on three legs", {"paint": "#454a50", "pane": "#171c22", "dark": "#121314", "gear": "aluminium", "rubber": "rubber"}, [
        *half, loft("hump", "paint", [[-5.5, 0.4, y + 0.2, y + 0.75], [-2.0, 1.5, y + 0.2, y + 1.55, 0.8], [3.5, 1.75, y + 0.1, y + 2.15, 0.95], [6.2, 1.5, y, y + 1.9, 0.75], [8.6, 0.7, y - 0.1, y + 0.75, 0.3], [9.7, 0.15, y - 0.1, y + 0.15, 0.08]], [0.1, 0.5], seg=3, corner=5),
        loft("windscreen", "pane", [[5.1, 1.5, y + 1.3, y + 1.97, 0.9], [6.3, 1.43, y + 1.1, y + 1.9, 0.78], [7.2, 1.16, y + 0.98, y + 1.5, 0.66]], [0.05, 0.4], seg=2, corner=5),
        *[loft(f"engine{k}", m, st, [0.05, 0.3], seg=2, corner=4, at=[0, 0, 3.9], mirror="z") for k, (m, st) in enumerate((("paint", [[-5.0, 0.7, y + 0.1, y + 0.55, 0.5], [-1.5, 1.35, y + 0.1, y + 1.25, 0.95], [2.0, 1.45, y + 0.1, y + 1.35, 1.1], [3.4, 1.4, y + 0.1, y + 1.2, 1.05]]), ("dark", [[3.3, 1.25, y + 0.35, y + 1.1, 0.95], [3.43, 1.25, y + 0.35, y + 1.1, 0.95]])))],
        box("exhaust", "dark", [2.0, 0.03, 1.5], [-5.6, y + 0.62, 3.9, 0, 0, 6], mirror="z"), *leg("nose", 5.2, y - 0.2, 0, 0.4, 2, 0.5, 0.25), *leg("main", -2.2, y - 0.2, 5.6, 0.5, 4, 0.7, 0.35, mirror="z"), box("noseDoor", "paint", [1.6, 1.0, 0.05], [5.2, y - 0.9, 0.62], mirror="z"), box("mainDoor", "paint", [2.4, 1.1, 0.06], [-2.2, y - 0.9, 6.9], mirror="z"),
    ], era="1989-2030", region="America")


# ---- THE SMALL THINGS ------------------------------------------------------------------------------------------------
def drone():
    arms = [(x, z) for x in (-1, 1) for z in (-1, 1)]
    return item("Drone", "vehicle", "a quadcopter with a camera, the commonest drone of the 2020s, used by film-makers, surveyors, farmers and soldiers alike: 35 cm from rotor to rotor, four folding arms with a motor and a two-bladed propeller each, the battery in its back, the camera on a gimbal under the nose, two lamps to tell its front from its back", {"body": {"pick": ["#9a9da0", "#33363a", "#e4e4e0"]}, "dark": "#1c1d1e", "lens": "#10151c", "metal": "steel", "red": "lamp-red", "green": "lamp-green"}, [
        loft("hull", "body", [[-0.1, 0.03, 0.07, 0.115, 0.025], [-0.05, 0.045, 0.06, 0.125, 0.035], [0.06, 0.045, 0.06, 0.122, 0.035], [0.11, 0.028, 0.07, 0.108, 0.02]], 0.012, seg=3), box("battery", "dark", [0.095, 0.02, 0.05], [-0.045, 0.12, 0], round=0.004),
        *[rod(f"arm{i}", "body", 0.009, [x * 0.05, 0.09, z * 0.03], [x * 0.125, 0.1, z * 0.125], 8) for i, (x, z) in enumerate(arms)], rod("motor", "metal", 0.014, [0, 0.088, 0], [0, 0.122, 0], 14, at=[[x * 0.125, 0, z * 0.125] for x, z in arms]),
        *[use(f"rotor{i}", W + "rotor", [x * 0.125, 0.122, z * 0.125, 35 + 50 * i, 0, 0], {"n": 2, "R": 0.11, "c": 0.018, "t": 0.002, "pitch": 9, "hubR": 0.009, "hubH": 0.008}, {"blade": "dark", "hub": "dark"}) for i, (x, z) in enumerate(arms)],
        rod("leg", "dark", 0.006, [0, 0.0, 0], [0, 0.095, 0], 6, at=[[x * 0.125, 0, z * 0.125] for x, z in arms]), box("gimbal", "dark", [0.03, 0.022, 0.05], [0.085, 0.055, 0], round=0.004), box("camera", "body", [0.032, 0.03, 0.034], [0.092, 0.035, 0], round=0.005), rod("lens", "lens", 0.011, [0.1, 0.035, 0], [0.113, 0.035, 0], 14),
        sphere("eye", "lens", 0.006, [0.108, 0.095, 0.014], mirror="z"), *[sphere(f"lamp{i}", "green" if x > 0 else "red", 0.006, [x * 0.136, 0.098, z * 0.136]) for i, (x, z) in enumerate(arms)],
    ], era="2010-2030")


def stinger():
    return item("Shoulder-fired missile launcher", "weapon", "the man-portable anti-aircraft missile of the Stinger type (since 1981): a 1.52 m launching tube of glass fibre with its sealed ends, the gripstock with its trigger under it and the round battery coolant unit before the grip, the folding sight on the left and the slatted aerial box that asks friend or foe", {"tube": {"pick": ["#4d5638", "#4d5638", "#8a7a52"]}, "dark": "#202220", "band": "paint-yellow", "pad": "rubber", "glass": "glass"}, [
        tube("tube", "tube", [[0.043, 0], [0.046, 0.01], [0.046, 0.05], [0.038, 0.06], [0.038, 1.42], [0.046, 1.43], [0.046, 1.5], [0, 1.5]], -0.72, 0.1, sides=20), tube("cap", "dark", [[0.034, 0], [0.034, 0.012], [0, 0.012]], 0.776, 0.1), tube("band", "band", [[0.0385, 0], [0.0385, 0.03]], 0.55, 0.1, sides=20, caps=False),
        box("gripstock", "dark", [0.34, 0.055, 0.046], [0.05, 0.048, 0], round=0.008), sweep("grip", "dark", [[-0.01, 0.03, 0], [-0.03, -0.03, 0], [-0.045, -0.085, 0]], section=[0.036, 0.03], up=[0, 0, 1], seg=2), ring("guard", "dark", 0.024, 0.003, [0.03, 0.006, 0, 0, 90, 0]), rod("trigger", "dark", 0.003, [0.022, 0.02, 0], [0.026, -0.008, 0], 6), rod("coolant", "tube", 0.027, [0.13, -0.045, 0], [0.13, 0.03, 0], 16), box("foregrip", "dark", [0.05, 0.05, 0.044], [0.2, 0.0, 0], round=0.008), box("foregripNeck", "dark", [0.05, 0.03, 0.036], [0.2, 0.026, 0]),
        box("aerial", "dark", [0.15, 0.12, 0.016], [0.33, 0.11, 0.05], round=0.003), box("aerialSlat", "tube", [0.14, 0.006, 0.02], [[0.33, 0.065 + 0.018 * k, 0.05] for k in range(6)]), box("sightRail", "dark", [0.26, 0.02, 0.016], [0.1, 0.135, -0.036]), box("sightArm", "dark", [0.016, 0.085, 0.01], [[-0.02, 0.175, -0.04], [0.22, 0.175, -0.04]]), box("sightFrame", "dark", [0.012, 0.045, 0.05], [0.22, 0.225, -0.04]), box("sightGlass", "glass", [0.014, 0.034, 0.038], [0.22, 0.225, -0.04]), ring("peep", "dark", 0.009, 0.003, [-0.02, 0.224, -0.04, 0, 0, 90]),
        box("shoulderPad", "pad", [0.16, 0.018, 0.06], [-0.24, 0.058, 0], round=0.006), sweep("sling", "dark", [[-0.6, 0.064, 0], [-0.3, -0.04, 0.01], [0.1, -0.08, 0.02], [0.42, 0.064, 0]], section=[0.003, 0.03], up=[0, 0, 1], seg=4),
    ], hold=longgun_hold([-0.03, -0.03, 0], [0.2, 0.0, 0]), era="1981-2030", region="everywhere")


# ---- THE LANDING CRAFT ----------------------------------------------------------------------------------------------
def landing_craft():
    # THE HIGGINS BOAT (LCVP): 11 m long, 3.3 m beam, a plywood box with a steel ramp for a bow; it draws 0.9 m aft
    y0, side, n = 0.95, 2.35, 7
    deck = 0.72
    rows = [-1.9 + 0.95 * k for k in range(n)]
    parts = [
        loft("hull", "paint", [[-5.5, 1.5, 0.35, side, 1.62], [-3.0, 1.55, 0.05, side, 1.65], [1.5, 1.55, 0.05, side, 1.65], [3.8, 1.5, 0.42, side, 1.62], [5.0, 1.4, 1.0, side, 1.55]], 0.04, seg=2, corner=2, double=True, bare=["top"]),
        box("keel", "paint", [7.5, 0.1, 0.16], [-0.9, 0.05, 0]), box("floor", "wood", [8.2, 0.05, 2.9], [0.45, deck, 0]), box("wellSide", "wood", [7.2, side - deck, 0.05], [0.9, (side + deck) / 2, 1.2], mirror="z"), box("sideDeck", "paint", [10.4, 0.05, 0.46], [-0.25, side - 0.02, 1.42], mirror="z"), box("coaming", "paint", [7.2, 0.14, 0.05], [0.9, side + 0.06, 1.2], mirror="z"),
        box("rib", "wood", [0.06, side - deck - 0.04, 0.07], [[x, (side + deck) / 2, 1.15] for x in rows], mirror="z"),
        box("bulkhead", "paint", [0.06, side - 0.3, 2.95], [-2.72, side / 2 + 0.15, 0]), box("afterDeck", "paint", [2.75, 0.06, 2.9], [-4.1, side - 0.03, 0]), box("transom", "paint", [0.06, side - 0.45, 3.0], [-5.47, side / 2 + 0.2, 0]), box("engineBox", "paint", [1.3, 0.45, 1.0], [-3.6, side + 0.2, 0], round=0.03), box("engineSlat", "dark", [0.9, 0.03, 0.05], [[-3.6, side + 0.43, z] for z in (-0.3, -0.15, 0, 0.15, 0.3)]),
        *[p for s in (1, -1) for p in (lathe(f"gunRing{s}", "paint", [[0.46, 0], [0.46, 0.3], [0.4, 0.3], [0.4, 0]], [-4.85, side - 0.02, s * 0.85], sides=18, caps=False, double=True), rod(f"gunPost{s}", "dark", 0.03, [-4.85, side, s * 0.85], [-4.85, side + 0.62, s * 0.85], 8), box(f"gunBody{s}", "dark", [0.42, 0.13, 0.09], [-4.8, side + 0.67, s * 0.85]), rod(f"gunBarrel{s}", "dark", 0.022, [-4.6, side + 0.68, s * 0.85], [-3.75, side + 0.7, s * 0.85], 8))],
        # (the coxswain's stand on the port side behind the well, its wheel and its plate)
        box("shield", "paint", [0.04, 0.7, 0.8], [-2.7, side + 0.35, -1.0]), rod("wheelPost", "dark", 0.025, [-2.72, side + 0.45, -1.0], [-2.95, side + 0.5, -1.0], 8), ring("wheel", "dark", 0.2, 0.014, [-2.95, side + 0.5, -1.0, 0, 0, 90]), rod("wheelSpoke", "dark", 0.008, [-2.95, side + 0.3, -1.0], [-2.95, side + 0.7, -1.0], 6, ),
        # (the ramp: armoured, hinged at the bow's foot; open it falls to the beach)
        hinge("ramp", [5.02, 1.0, 0], [box("rampPlate", "steel", [0.07, 2.0, 2.7], [5.06, 2.0, 0]), box("cleat", "dark", [0.05, 0.05, 2.3], [[5.01, 1.25 + 0.26 * k, 0] for k in range(6)]), box("rampRib", "steel", [0.06, 1.9, 0.08], [[5.11, 2.0, z] for z in (-1.1, 0, 1.1)]), box("slot", "dark", [0.08, 0.06, 0.5], [[5.063, 2.75, z] for z in (-0.6, 0.6)])], axis=(0, 0, 1), max_=-118), rod("rampPin", "dark", 0.05, [5.02, 1.0, -1.38], [5.02, 1.0, 1.38], 10),
        box("fender", "rope", [0.1, 0.34, 0.12], [[x, 2.0, 1.66] for x in (-3.6, -0.6, 2.4)], mirror="z"), box("number", "white", [0.1, 0.34, 0.012], [[3.0 + 0.3 * k, 1.9, 1.602, 0, 0, 0] for k in range(3)], mirror="z"),
        lathe("screw", "bronze", [[0.06, 0], [0.06, 0.16], [0, 0.22]], [-5.5, 0.5, 0, 0, 0, 90], sides=12), use("blades", W + "rotor", [-5.58, 0.5, 0, 0, 0, 90], {"shape": "screw", "n": 3, "R": 0.3, "c": 0.16, "t": 0.02, "pitch": 30, "hubR": 0.07, "hubH": 0.1}, {"blade": "bronze", "hub": "bronze"}), box("rudder", "steel", [0.34, 0.75, 0.04], [-5.95, 0.55, 0]), rod("rudderStock", "steel", 0.03, [-5.8, 0.2, 0], [-5.8, 1.5, 0], 8), box("rudderArm", "steel", [0.42, 0.06, 0.06], [-5.62, 1.45, 0]),
    ]
    return item("Landing craft", "ship", "the HIGGINS BOAT (LCVP, 1942-1950s) of Normandy and the Pacific beaches: 11 m long, 3.3 m wide, a plywood box that draws less than a metre and runs its steel ramp (`open`) onto the sand to let thirty-six soldiers or a jeep out of the well; the engine and two machine guns aft, the coxswain at his wheel behind a plate", {"paint": {"pick": ["#7d8a8c", "#5d6b66"]}, "wood": "planks-grey", "steel": "#737d7e", "dark": "#242626", "rope": "hemp", "white": "paint-white", "bronze": "bronze"}, parts,
        params={"open": 0}, markers=[{"role": "waterline", "at": [0, y0, 0], "data": {"draught": y0}}], era="1941-1960", region="America, England, France, the Pacific")


# ---- THE RACING BICYCLE ---------------------------------------------------------------------------------------------
def road_bicycle():
    town = json.load(open(os.path.join(ROOT, "assets/items/modern/vehicles/bicycle.json"), encoding="utf-8"))
    return item("Carbon road bicycle", "vehicle", "the racing bicycle with a CARBON-FIBRE frame (since the 1990s), seven kilos light: no mudguards, no rack, no lamp -- the diamond frame in bare black weave, a hard black saddle and dropped bars in bright tape", {"carbon": "#1e2023", "bright": {"pick": ["paint-red", "#2f6ec0", "#d8e04a", "paint-white"]}, "black": "plastic-black"},
                [use("bicycle", "modern/vehicles/bicycle", [0, 0, 0], {"fenders": 0, "bars": "drop"}, {"frame": "carbon", "paint": "bright", "saddle": "black", "grip": "bright", "trim": "black"})], markers=town.get("markers"), era="1990-2030")


VEHICLES = {"panzer-iv": panzer_iv, "panther": panther, "tiger": tiger, "road-bicycle": road_bicycle}
AIR = {"v1": v1, "v2": v2, "heavy-bomber": heavy_bomber, "stealth-bomber": stealth_bomber, "drone": drone}
if __name__ == "__main__":
    for where, group, after in (("vehicles", VEHICLES, "battle-tank"), ("air", AIR, "jet-fighter"), ("arms", {"stinger": stinger}, "lmg"), ("sea", {"landing-craft": landing_craft}, "destroyer")):
        publish({f"modern/{where}/{k}": f for k, f in group.items()}, sys.argv[1:], f"modern/{where}/{after}")
