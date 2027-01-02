"""MORE OF THE AIR (2027-01-01; docs/modern.md): the Wright Flyer, a fighter with a propeller, a fighter with a jet, the great
airship and the wide-bodied airliner -- in the vehicle frame (kit.py: the ground under its middle, +x its nose, +z its right wing),
the lifting surfaces by air.surface."""
import math
from kit import item, box, rod, lathe, loft, sphere, sweep, plate, use, write, hinge, slide, loft_z
from rail import on_loft
from air import W, surface, nacelle, leg

rad = math.radians


def chord(secs, s):
    """a surface's leading and trailing edge and half-thickness at `s` along its span"""
    for a, b in zip(secs, secs[1:]):
        if a[0] <= s <= b[0]: t = (s - a[0]) / (b[0] - a[0]); return [p + (q - p) * t for p, q in zip(a[1:], b[1:])]
    return secs[-1][1:]


def on_wing(secs, y, dihedral, s, x, side=1):
    """the point on a wing's upper side at `s` along the span (+ right) and x, and the way up from it"""
    le, tr, ht = chord(secs, s)
    f, d = (le - x) / (le - tr), rad(dihedral)
    h, a = ht * (1 - f) + 0.015 * f, math.atan2(ht - 0.015, le - tr)
    up = [-math.sin(a), math.cos(a) * math.cos(d), -math.sin(d) * side]
    return [x, y + s * math.sin(d) + h * math.cos(d), side * (s * math.cos(d) - h * math.sin(d))], up


def roundel(id_, p, up, radii, mats):
    """a painted cockade: thin discs one on the other on a surface at `p`"""
    return [rod(f"{id_}{k}", m, r, [round(v - 0.06 * n, 4) for v, n in zip(p, up)], [round(v + (0.006 + 0.004 * k) * n, 4) for v, n in zip(p, up)], 24) for k, (r, m) in enumerate(zip(radii, mats))]


# ---- THE FIGHTER WITH A PROPELLER -----------------------------------------------------------------------------------
def propeller_fighter():
    # A FIGHTER OF THE SPITFIRE TYPE (1938-1948): 9.1 m long, 11.2 m span, one in-line engine of 1000-1500 hp. Written in level
    # flight with the wheels' foot at the origin, then set down on its tail wheel by a group turned 13 degrees.
    tilt, shift = 13.0, 2.0
    th = 1.71                                               # (the thrust line)
    R, top = [0.4, 0.26], 0.02
    rear = [[-6.35, 0.05, 1.74, 2.02], [-5.3, 0.17, 1.6, 2.12, 0.12], [-3.6, 0.34, 1.38, 2.3, 0.22], [-2.4, 0.42, 1.24, 2.46, 0.26], [-1.85, 0.44, 1.19, 2.54, 0.27]]
    tub = [[-1.87, 0.44, 1.19, 2.16, 0.43], [-0.62, 0.46, 1.14, 2.16, 0.44]]
    nose = [[-0.64, 0.46, 1.14, 2.3, 0.36], [0.4, 0.45, 1.14, 2.25, 0.36], [1.3, 0.42, 1.2, 2.15, 0.34], [2.06, 0.35, 1.34, 2.07, 0.33]]
    wing = [(s, round(-0.28 + 0.3 * c, 3), round(-0.28 - 0.7 * c, 3), round(max(0.02, 0.066 * c), 3)) for s in (0, 0.5, 1.5, 2.5, 3.3, 4.0, 4.6, 5.0, 5.3, 5.5, 5.58) for c in [2.54 * math.sqrt(1 - (s / 5.62) ** 2)]]
    wy, dih = 1.27, 6.0
    wp = lambda s, x, side=1: on_wing(wing, wy, dih, s, x, side)
    zn = lambda x, y: loft_z(nose, R, x, y)
    plane = [
        loft("rear", "paint", rear, R, seg=3, corner=5), loft("tub", "paint", tub, [R[0], top], seg=1, corner=5, double=True, bare=["top"]), loft("nose", "paint", nose, R, seg=3, corner=5),
        # (the spinner and three broad blades, six exhaust stubs a side, the seams of the cowling, the air intake under it)
        lathe("spinner", "spinner", [[0.35, 0], [0.345, 0.12], [0.28, 0.36], [0.14, 0.57], [0, 0.63]], [2.06, th, 0, 0, 0, -90], sides=22), use("prop", W + "rotor", [2.2, th, 0, 0, 0, -90], {"n": 3, "R": 1.58, "c": 0.24, "t": 0.05, "pitch": 32, "hubR": 0.16, "hubH": 0.2}, {"blade": "prop", "hub": "prop"}),
        *[rod(f"exhaust{k}", "dark", 0.045, [0.62 + 0.2 * k, 1.97, zn(0.62 + 0.2 * k, 1.97) - 0.04], [0.5 + 0.2 * k, 1.95, zn(0.62 + 0.2 * k, 1.97) + 0.09], 8, mirror="z") for k in range(6)],
        loft("intake", "paint", [[-0.1, 0.1, 1.06, 1.2], [0.75, 0.12, 1.0, 1.24]], 0.05, seg=1), box("intakeMouth", "dark", [0.012, 0.14, 0.17], [0.752, 1.09, 0]),
        # (the cockpit: seat, stick, panel, gun sight; the armoured windscreen and the blown hood that slides back)
        use("seat", W + "seat", [-1.42, 1.3, 0], {"w": 0.44, "h": 0.3, "back": 0.66, "d": 0.4}), box("cockpitFloor", "dark", [1.2, 0.03, 0.6], [-1.25, 1.3, 0]), box("panel", "dark", [0.05, 0.42, 0.74], [-0.67, 2.02, 0]), lathe("dial", "plastic-white", [[0.045, 0], [0.045, 0.006], [0, 0.007]], [[-0.697, y, z, 0, 0, 90] for y in (2.04, 2.16) for z in (-0.22, -0.11, 0, 0.11, 0.22)], sides=12), rod("stick", "dark", 0.016, [-0.95, 1.3, 0], [-1.0, 1.8, 0], 8), lathe("stickRing", "dark", [[0.06, -.012], [0.08, -.012], [0.08, .012], [0.06, .012], [0.06, -.012]], [-1.0, 1.87, 0, 0, 0, 90], caps=False, sides=14), box("sight", "dark", [0.1, 0.1, 0.08], [-0.72, 2.34, 0]),
        loft("windscreen", "pane", [[-0.92, 0.33, 2.14, 2.72, 0.19], [-0.68, 0.34, 2.14, 2.6, 0.18], [-0.34, 0.32, 2.14, 2.29, 0.2]], [0.02, 0.14], seg=1, caps=False, double=True), loft("screenArch", "paint", [[-0.95, 0.345, 2.12, 2.735, 0.205], [-0.9, 0.345, 2.12, 2.735, 0.205]], [0.02, 0.14], seg=1, caps=False, double=True), rod("screenBar", "paint", 0.014, [-0.92, 2.7, 0.15], [-0.42, 2.29, 0.17], 6, mirror="z"),
        slide("hood", [-0.72, 0.03, 0], [loft("hoodGlass", "pane", [[-1.9, 0.3, 2.14, 2.6, 0.2], [-1.45, 0.35, 2.14, 2.76, 0.21], [-0.95, 0.335, 2.14, 2.725, 0.195]], [0.02, 0.15], seg=3, caps=False, double=True), *[loft(f"hoodFrame{k}", "paint", [[x, hw, 2.12, t, tw], [x + 0.035, hw, 2.12, t + d, tw]], [0.02, 0.15], seg=1, caps=False, double=True) for k, (x, hw, t, tw, d) in enumerate(((-1.92, 0.312, 2.605, 0.212, 0.01), (-0.99, 0.345, 2.74, 0.205, -0.004)))], box("hoodRail", "paint", [0.96, 0.03, 0.02], [-1.43, 2.15, 0.345], mirror="z")]), sweep("mirror", "dark", [[-0.9, 2.72, 0], [-0.88, 2.84, 0]], 0.012, sides=6), sphere("mirrorHead", "dark", 0.06, [-0.88, 2.86, 0], stretch=[0.5, 0.8, 1.3], sides=10),
        # (the wings on their ellipse, the root's fillet, ailerons' and flaps' lines, the cannon, radiators under them)
        surface("wing", "paint", wing, wy, dih, mirror="z"), loft("fillet", "paint", [[-2.6, 0.36, 1.25, 1.5], [-1.9, 0.56, 1.16, 1.46], [-0.4, 0.56, 1.14, 1.46], [0.5, 0.42, 1.18, 1.4]], [0.08, 0.14], seg=3),
        rod("cannon", "dark", 0.035, [0.2, wy + 0.2, 2.02], [0.95, wy + 0.2, 2.02], 10, mirror="z"), rod("cannonSleeve", "paint", 0.06, [0.2, wy + 0.2, 2.02], [0.56, wy + 0.2, 2.02], 10, mirror="z"), box("gunPort", "red", [0.02, 0.07, 0.07], [[round(chord(wing, s)[0] + 0.004, 3), round(wy + s * math.sin(rad(dih)), 3), s] for s in (2.75, 3.05)], mirror="z"),
        box("radiator", "paint", [0.95, 0.24, 0.6], [-1.35, 1.25, 1.45, 0, -6, 0], mirror="z"), box("radiatorMouth", "dark", [0.012, 0.18, 0.54], [-0.873, 1.24, 1.45, 0, -6, 0], mirror="z"),
        box("aileron", "seam", [0.016, 0.03, 1.1], [-1.42, wp(4.3, -1.42)[0][1] - 0.008, 4.3, 0, -dih, 0], mirror="z"),
        *roundel("roundR", *wp(3.75, -0.55), (0.56, 0.24), ("blue", "red")), *roundel("roundL", *wp(3.75, -0.55, -1), (0.56, 0.24), ("blue", "red")),
        *[p for s in (1, -1) for p in roundel("sideR" if s > 0 else "sideL", [-3.3, 1.84, s * loft_z(rear, R, -3.3, 1.84)], [-0.09, 0, s * 0.996], (0.33, 0.29, 0.21, 0.1), ("yellow", "blue", "white", "red"))],
        # (the tail: fin and rudder in one round, the flash on it, the tailplane on its own ellipse)
        surface("fin", "paint", [(0, -5.0, -6.3, 0.07), (0.35, -5.45, -6.75, 0.06), (0.9, -5.72, -6.8, 0.05), (1.15, -5.95, -6.72, 0.035), (1.25, -6.15, -6.58, 0.02)], 2.02, vertical=True), box("rudder", "seam", [0.014, 1.0, 0.085], [-6.22, 2.55, 0, 0, 0, 3]), surface("stab", "paint", [(s, round(-5.72 + 0.5 * c, 3), round(-5.72 - 0.62 * c, 3), 0.045) for s in (0, 0.6, 1.1, 1.4, 1.56, 1.6) for c in [1.12 * math.sqrt(1 - (s / 1.62) ** 2)]], 2.0, 0.0, mirror="z"),
        # (the gear: two thin legs close together, folding outward, their covers; the tail wheel; aerial and lamps)
        rod("leg", "gear", 0.045, [-0.22, 1.32, 0.72], [0, 0.32, 0.86], 10, mirror="z"), rod("axle", "gear", 0.03, [0, 0.3, 0.8], [0, 0.3, 1.0], 8, mirror="z"), use("mainWheel", W + "wheel", [0, 0.3, 0.96], {"r": 0.3, "w": 0.15, "spokes": 0, "rim": 0.5}, mirror="z"), plate("legCover", "paint", [[-0.36, 1.25], [-0.02, 1.25], [0.14, 0.5], [0.2, 0.3], [-0.2, 0.3], [-0.2, 0.5]], 0.02, [0, 0, 1.055], mirror="z"), box("coverArm", "gear", [0.04, 0.03, 0.26], [[-0.14, 0.95, 0.93], [-0.04, 0.5, 0.95]], mirror="z"),
        rod("tailLeg", "gear", 0.03, [-5.45, 1.75, 0], [-5.7, 1.46, 0.0], 8), rod("tailFork", "gear", 0.014, [-5.7, 1.455, -0.08], [-5.7, 1.455, 0.08], 6), use("tailWheel", W + "wheel", [-5.7, 1.452, 0], {"r": 0.13, "w": 0.08, "spokes": 0, "rim": 0.5}), rod("aerial", "dark", 0.018, [-2.3, 2.42, 0], [-2.36, 3.05, 0], 6), rod("aerialWire", "dark", 0.005, [-2.36, 3.04, 0], [-6.3, 3.23, 0], 4),
        use("nav", W + "lamp", [-0.25, wy + 5.58 * math.sin(rad(dih)), 5.54, -90, 0, 0], {"shape": "round", "r": 0.03}, {"lens": "lamp-green"}), use("navL", W + "lamp", [-0.25, wy + 5.58 * math.sin(rad(dih)), -5.54, 90, 0, 0], {"shape": "round", "r": 0.03}, {"lens": "lamp-red"}),
    ]
    c, s = math.cos(rad(tilt)), math.sin(rad(tilt))
    set_down = hinge("plane", [0, 0, 0], plane, max_=0, by="sit", at=[shift, 0.008, 0, 0, 0, tilt])
    eye = [-1.42, 1.62]
    return item("Propeller fighter", "vehicle", "a single-seat fighter of the Spitfire type, 1938-1948: 9.1 m long, 11.2 m span, sitting on its tail wheel -- the thin elliptical wings, the long cowling of an in-line engine with six exhaust stubs a side, three broad blades on a pointed spinner, two cannon, radiators under the wings, the narrow undercarriage, the armoured windscreen and the blown hood (open: slid back) over the seat; cockades on wings and sides",
        {"paint": {"pick": ["#4b5a40", "#5a6470", "#6a6348"]}, "pane": "window-glass", "dark": "#1d1e1e", "prop": "#1d1e1e", "spinner": {"pick": ["#b9c4b4", "#1d1e1e", "paint-red"]}, "gear": "aluminium", "seam": "#33382d", "yellow": "paint-yellow", "blue": "#22335f", "white": "paint-white", "red": "#a02c26", "cover": "leather-dark", "frame": "#4a5a48"},
        [set_down], params={"open": 0, "sit": 0}, markers=[{"role": "seat", "at": [round(shift + eye[0] * c - eye[1] * s, 3), round(eye[0] * s + eye[1] * c, 3), 0], "data": {"face": 0, "driver": 1}}], era="1938-1950")


# ---- THE FIGHTER WITH A JET -----------------------------------------------------------------------------------------
def jet_fighter():
    # A LIGHT JET FIGHTER OF THE F-16 TYPE (1978-): 15 m long, 9.5 m span (10 with its missiles), 4.9 m high; the intake under the
    # cockpit, the wing running forward along the body in strakes, one tail fin, the all-moving tailplane, the blown canopy
    R = [0.3, 0.34]
    rear = [[-5.7, 0.58, 1.5, 2.62, 0.5], [-4.2, 0.7, 1.45, 2.72, 0.55], [-1.5, 0.78, 1.4, 2.84, 0.55], [1.0, 0.72, 1.44, 2.92, 0.48], [2.55, 0.58, 1.5, 2.95, 0.36]]
    tub = [[2.53, 0.58, 1.5, 2.56, 0.5], [4.75, 0.47, 1.52, 2.46, 0.4]]
    nose = [[4.73, 0.47, 1.52, 2.5, 0.36], [5.6, 0.38, 1.58, 2.36, 0.3], [6.5, 0.25, 1.7, 2.16, 0.2], [7.15, 0.12, 1.82, 2.03, 0.1], [7.5, 0.03, 1.9, 1.96, 0.03]]
    wing = [(0.0, 4.7, -3.1, 0.05), (0.5, 4.2, -3.1, 0.05), (0.8, 2.9, -3.1, 0.09), (1.0, 1.7, -3.1, 0.1), (4.66, -1.42, -2.75, 0.035)]
    wy = 2.08
    wp = lambda s, x, side=1: on_wing(wing, wy, 0, s, x, side)
    fin3 = lambda id_, mat, x, y, z, c, h: box(id_, mat, [c, 2 * h, 0.012], [[x, y, z, 0, a, 0] for a in (45, 135)], mirror="z")
    store = lambda id_, mat, x0, L, r, y, z: lathe(id_, mat, [[0, 0], [r * 0.45, L * 0.05], [r * 0.9, L * 0.2], [r, L * 0.35], [r, L * 0.65], [r * 0.85, L * 0.82], [r * 0.4, L * 0.95], [0, L]], [x0, y, z, 0, 0, -90], sides=16, mirror="z")
    parts = [
        loft("rear", "paint", rear, R, seg=3, corner=5), loft("tub", "paint", tub, [R[0], 0.02], seg=1, corner=5, double=True, bare=["top"]), loft("nose", "paint", nose[:2], R, seg=2, corner=5), loft("radome", "radome", nose[1:], R, seg=3, corner=5), rod("pitot", "steel", 0.012, [7.45, 1.93, 0], [8.0, 1.93, 0], 6),
        # (the intake: the duct slung under the body, standing off it by the splitter; its mouth dark)
        loft("intake", "paint", [[-2.6, 0.62, 1.34, 1.6], [-1.0, 0.68, 1.1, 1.6], [1.2, 0.64, 0.92, 1.6], [3.35, 0.56, 0.9, 1.44]], [0.28, 0.1], seg=3, corner=5, double=True, caps=[True, False]), loft("duct", "dark", [[2.48, 0.575, 0.925, 1.47], [2.52, 0.575, 0.925, 1.47]], [0.27, 0.09], seg=1, corner=5), box("splitter", "paint", [1.1, 0.12, 0.16], [3.0, 1.47, 0]),
        # (the cockpit: the seat laid back 30 degrees, the panel with its screens, the head-up glass, the side stick; the canopy)
        hinge("couch", [3.25, 1.75, 0], [box("couchBack", "cover", [0.16, 1.0, 0.46], [3.12, 2.35, 0]), box("couchPan", "cover", [0.46, 0.14, 0.46], [3.42, 1.88, 0]), box("couchHead", "cover", [0.14, 0.24, 0.26], [3.16, 2.94, 0]), box("couchRail", "dark", [0.08, 1.15, 0.3], [3.0, 2.35, 0])], axis=(0, 0, 1), max_=0, by="lean", at=[1.0, -0.75, 0, 0, 0, 15]),
        box("panel", "dark", [0.25, 0.5, 0.74], [4.5, 2.2, 0]), use("display", W + "screen", [[4.366, 2.24, z, 180, 0, 0] for z in (-0.2, 0.2)], {"w": 0.2, "h": 0.2}), box("coaming", "dark", [0.36, 0.05, 0.62], [4.55, 2.47, 0]), box("headUp", "pane", [0.012, 0.24, 0.2], [4.44, 2.6, 0, 0, 0, 25]), rod("sideStick", "dark", 0.02, [3.95, 2.2, 0.34], [3.97, 2.42, 0.34], 8), box("console", "dark", [1.1, 0.3, 0.1], [3.55, 2.08, 0.34], mirror="z"), box("tubFloor", "dark", [2.1, 0.04, 0.8], [3.6, 1.72, 0]),
        hinge("canopy", [2.3, 2.9, 0], [loft("canopyGlass", "pane", [[2.5, 0.44, 2.54, 3.02, 0.3], [3.0, 0.46, 2.53, 3.28, 0.3], [3.6, 0.45, 2.52, 3.36, 0.28], [4.3, 0.42, 2.5, 3.16, 0.26], [4.95, 0.34, 2.46, 2.82, 0.22], [5.5, 0.16, 2.38, 2.5, 0.12]], [0.03, 0.24], seg=4, corner=5, caps=False, double=True), loft("canopyArch", "paint", [[2.48, 0.452, 2.52, 3.03, 0.312], [2.6, 0.457, 2.52, 3.09, 0.312]], [0.03, 0.25], seg=1, corner=5, caps=False, double=True),
            sweep("canopySill", "paint", [[2.5, 2.54, 0.45], [3.6, 2.52, 0.455], [4.3, 2.5, 0.425], [4.95, 2.46, 0.345], [5.45, 2.39, 0.18]], None, section=[0.03, 0.05], up=[0, 1, 0], seg=3, mirror="z")], axis=(0, 0, 1), max_=28), loft("spine", "paint", [[0.9, 0.3, 2.7, 2.96], [2.0, 0.34, 2.7, 3.02], [2.47, 0.42, 2.5, 3.02, 0.3]], [0.02, 0.24], seg=2, corner=5),
        # (the wing with its strakes in one surface; rails and missiles at the tips, tanks and missiles on pylons under it)
        surface("wing", "paint", wing, wy, 0, mirror="z"), box("flap", "seam", [0.02, 0.012, 2.5], [-2.35, round(wp(2.3, -2.35)[0][1] - 0.003, 4), 2.3], mirror="z"),
        box("tipRail", "paint", [2.2, 0.09, 0.08], [-1.75, wy, 4.69], mirror="z"), rod("tipMissile", "missile", 0.065, [-2.95, wy, 4.79], [-0.35, wy, 4.79], 12, mirror="z"), sphere("seeker", "dark", 0.064, [-0.35, wy, 4.79], stretch=[1.6, 1, 1], sides=12, mirror="z"), fin3("tipFin", "missile", -2.75, wy, 4.79, 0.36, 0.27), fin3("tipCanard", "missile", -0.75, wy, 4.79, 0.16, 0.18),
        box("pylon", "paint", [1.9, 0.34, 0.09], [-0.9, 1.9, 1.95], mirror="z"), store("tank", "paint", -3.3, 5.4, 0.33, 1.45, 1.95), box("tankFin", "paint", [0.5, 0.02, 0.8], [-2.85, 1.45, 1.95], mirror="z"), box("pylonOut", "paint", [1.3, 0.2, 0.07], [-1.6, 1.95, 3.25], mirror="z"), rod("missile", "missile", 0.089, [-3.0, 1.77, 3.25], [0.3, 1.77, 3.25], 12, mirror="z"), lathe("missileNose", "missile", [[0.089, 0], [0.06, 0.2], [0, 0.4]], [0.3, 1.77, 3.25, 0, 0, -90], sides=12, mirror="z"), fin3("missileFin", "missile", -2.8, 1.77, 3.25, 0.36, 0.24), fin3("missileWing", "missile", -1.5, 1.77, 3.25, 0.34, 0.26),
        # (the tail: fin with its root fairing and rudder line, the tailplane drooped, two ventral fins, the nozzle's petals)
        surface("fin", "paint", [(0.0, -1.6, -6.2, 0.14), (0.45, -3.4, -6.2, 0.12), (2.3, -5.35, -6.75, 0.04)], 2.62, vertical=True), box("rudder", "seam", [0.016, 1.45, 0.13], [-5.9, 3.85, 0, 0, 0, 12]), box("tailCap", "paint", [1.5, 0.12, 0.1], [-6.1, 4.94, 0]), loft("fairing", "paint", [[-6.35, 0.1, 2.62, 2.86], [-5.6, 0.16, 2.5, 2.9], [-1.5, 0.1, 2.7, 2.9]], [0.02, 0.09], seg=1),
        loft("shelf", "paint", [[-6.6, 0.1, 1.98, 2.1], [-5.6, 0.16, 1.9, 2.2], [-3.1, 0.16, 1.94, 2.18]], 0.03, at=[0, 0, 0.72], seg=1, mirror="z"), surface("stab", "paint", [(0.0, -4.55, -6.75, 0.06), (0.25, -4.7, -6.8, 0.06), (2.05, -6.35, -7.05, 0.025)], 2.03, -10.0, z=0.8, mirror="z"), surface("ventral", "paint", [(0.0, -3.5, -4.9, 0.025), (0.78, -4.0, -4.9, 0.015)], 1.6, -72.0, z=0.5, mirror="z"),
        lathe("nozzle", "nozzle", [[0.57, 0], [0.56, 0.45], [0.47, 1.05], [0.44, 1.05], [0.48, 0.6], [0.5, 0.05]], [-5.68, 2.06, 0, 0, 0, 90], sides=24, caps=False, double=True), lathe("burner", "dark", [[0.5, 0.2], [0, 0.2]], [-5.68, 2.06, 0, 0, 0, 90], sides=24),
        *roundel("roundR", *wp(3.1, -0.9), (0.4, 0.2), ("grey", "paint")), *roundel("roundL", *wp(3.1, -0.9, -1), (0.4, 0.2), ("grey", "paint")), *[p for s in (1, -1) for p in roundel("sideR" if s > 0 else "sideL", [1.9, 2.42, s * loft_z(rear, R, 1.9, 2.42)], [0.09, 0, s * 0.996], (0.18, 0.09), ("grey", "paint"))],
        # (the gear: the nose leg behind the intake's mouth, the main legs splayed from the body; the bays' doors; lamps)
        rod("noseLeg", "gear", 0.055, [2.15, 1.05, 0], [2.35, 0.24, 0.0], 10), rod("noseBrace", "gear", 0.03, [1.5, 1.0, 0], [2.3, 0.62, 0], 8), rod("noseAxle", "gear", 0.03, [2.35, 0.23, -0.1], [2.35, 0.23, 0.1], 8), use("noseWheel", W + "wheel", [2.35, 0.23, 0], {"r": 0.23, "w": 0.15, "spokes": 0, "rim": 0.5}), box("noseDoor", "paint", [1.0, 0.42, 0.02], [1.8, 0.78, 0.26, 0, 8, 0]), use("taxiLamp", W + "lamp", [2.36, 0.72, 0], {"shape": "round", "r": 0.07}),
        rod("mainLeg", "gear", 0.07, [-0.9, 1.3, 0.5], [-1.15, 0.36, 1.06], 10, mirror="z"), rod("mainBrace", "gear", 0.035, [-0.1, 1.15, 0.5], [-1.05, 0.5, 0.96], 8, mirror="z"), rod("mainAxle", "gear", 0.05, [-1.15, 0.33, 1.0], [-1.15, 0.33, 1.3], 8, mirror="z"), use("mainWheel", W + "wheel", [-1.15, 0.33, 1.18], {"r": 0.33, "w": 0.2, "spokes": 0, "rim": 0.55}, mirror="z"), box("mainDoor", "paint", [1.5, 0.5, 0.02], [-0.9, 1.08, 0.78, 0, -14, 0], mirror="z"),
        use("nav", W + "lamp", [1.9, 1.16, 0.655, -90, 0, 0], {"shape": "round", "r": 0.04}, {"lens": "lamp-green"}), use("navL", W + "lamp", [1.9, 1.16, -0.655, 90, 0, 0], {"shape": "round", "r": 0.04}, {"lens": "lamp-red"}),
    ]
    return item("Jet fighter", "vehicle", "a light single-seat jet fighter of the F-16 type, since 1978: 15 m long, 10 m across its wing-tip missiles, 5 m high -- the cropped delta wing running forward in strakes, the intake slung under the cockpit, a blown canopy without a frame (open: raised) over the laid-back seat, one fin, the drooped all-moving tailplane, two ventral fins, the jet's nozzle; on pylons two tanks and two missiles; three short wheels",
        {"paint": {"pick": ["#8b939a", "#8b939a", "#79838c", "#a39a82"]}, "radome": "#5f666c", "grey": "#565d63", "seam": "#6a7178", "pane": "window-glass", "dark": "#1c1d1f", "nozzle": "#4b4a48", "missile": "#d4d6d4", "gear": "plastic-white", "steel": "steel", "cover": "#3c4238"},
        parts, params={"open": 0, "lean": 0}, markers=[{"role": "seat", "at": [3.5, 2.1, 0], "data": {"face": 0, "driver": 1}}], era="1978-2030")


# ---- THE AIRSHIP ----------------------------------------------------------------------------------------------------
def airship():
    # A RIGID AIRSHIP OF THE GRAF ZEPPELIN TYPE (LZ 127, 1928-1937): 236.6 m long, 30.5 m through, 105,000 m3 of gas in cells under a
    # doped cotton skin on rings and 28 girders; the gondola far forward; five engines of 550 hp in cars hung outside. At its mooring, the
    # gondola's bumper on the ground.
    Lz, R, ay, x1 = 236.6, 15.25, 18.3, 118.3
    def r(x):
        t = (x1 - x) / Lz
        return R * (math.sqrt(1 - (1 - t / 0.34) ** 2.3) if t < 0.34 else 1 if t < 0.5 else 1 - ((t - 0.5) / 0.5) ** 2.35)
    xs = [-x1 + Lz * k / 40 for k in range(41)]; xs = xs[:-1] + [x1 - 3.2, x1 - 1.0, x1 - 0.15]
    prof = [[round(max(0.02, r(x)), 3), round(x + x1, 3)] for x in xs]
    hull = lambda a, x: [x, ay + r(x) * math.sin(rad(a)), r(x) * math.cos(rad(a))]
    gon = [[59.0, 1.6, 2.9, 6.6], [62.0, 2.6, 1.3, 6.6], [66.0, 3.0, 0.75, 6.6], [66.5, 3.0, 0.75, 6.6], [83.5, 3.0, 0.7, 6.9], [84.0, 3.0, 0.7, 6.9], [88.0, 2.6, 0.85, 7.4], [90.6, 1.7, 1.5, 8.2], [91.6, 0.8, 2.6, 8.6]]
    GR = [0.9, 0.3]
    wins = [65.0 + 1.45 * k for k in range(14)]
    def car(id_, x, y, z):
        """an engine's car: the egg with its radiator, the pushing propeller behind, the struts and the ladder to the hull"""
        m = {"mirror": "z"} if z else {}
        ends = [[x + 1.6, y, z], [x - 1.4, y, z]]
        to = (lambda p, a: [p[0], ay + (r(p[0]) - .1) * math.sin(rad(a)), (r(p[0]) - .1) * math.cos(rad(a))])
        ang = math.degrees(math.atan2(y - ay, z)) if z else -90
        struts = [rod(f"{id_}Strut{k}{j}", "dark", 0.06, e, to(e, ang + d), 6, **m) for k, e in enumerate(ends) for j, d in enumerate((9, -9))]
        return [lathe(id_, "silver", [[0, -3.0], [0.45, -2.7], [0.9, -1.6], [1.05, 0], [0.98, 1.4], [0.7, 2.3], [0.62, 2.45]], [x, y, z, 0, 0, -90], sides=18, **m), lathe(id_ + "Radiator", "dark", [[0.62, 2.45], [0.5, 2.5], [0, 2.5]], [x, y, z, 0, 0, -90], sides=18, **m), use(id_ + "Prop", W + "rotor", [x - 3.1, y, z, 0, 0, 90], {"n": 2, "R": 1.65, "c": 0.3, "t": 0.08, "pitch": 28, "hubR": 0.2, "hubH": 0.4}, {"blade": "wood", "hub": "dark"}, **m), box(id_ + "Win", "glass", [0.5, 0.34, 2.02], [x + 0.7, y + 0.28, z], **m), rod(id_ + "Ladder", "dark", 0.04, [x + 0.3, y + 0.7, z], to([x + 0.3], ang), 6, **m), *struts]
    fin = [(0.0, -72.0, -112.5, 0.9), (4.0, -76.0, -112.0, 0.75), (9.5, -86.0, -110.0, 0.5), (12.2, -95.0, -108.0, 0.28)]
    r0 = 3.2
    fins = [surface("finUp", "skin", fin, ay + r0, vertical=True, te=0.1), surface("finDown", "skin", [(-s, *q) for s, *q in reversed(fin)], ay - r0, vertical=True, te=0.1), surface("finSide", "skin", fin, ay, 0, z=r0, te=0.1, mirror="z")]
    parts = [
        lathe("hull", "skin", prof, [-x1, ay, 0, 0, 0, -90], sides=56),
        *[sweep(f"girder{k}", "girder", [[round(v, 2) for v in hull(a, x)] for x in xs[2:-2]], 0.07, sides=4, seg=1, mirror="z") for k, a in enumerate([-90 + 360 / 28 * (j + .5) for j in range(14)])], *[lathe(f"ring{k}", "girder", [[r(x) + 0.03, -0.09], [r(x) + 0.05, 0], [r(x) + 0.03, 0.09]], [x, ay, 0, 0, 0, -90], caps=False, sides=56) for k, x in enumerate(range(-90, 106, 15))],
        lathe("noseCap", "dark", [[1.9, 0], [1.3, 0.55], [0.5, 0.95], [0.3, 1.0], [0.3, 1.7], [0.45, 1.8], [0.4, 2.1], [0, 2.2]], [x1 - 1.35, ay, 0, 0, 0, -90], sides=20),
        # (the gondola: the bridge's slanting windows in front, the saloon and the cabins behind; the bumper under it, the door with its steps)
        loft("gondola", "silver", gon, GR, seg=3, corner=4), *[box("window", "glass", [1.0, 0.95, 0.04], [0, 2.75, 3.0], along={"n": len(wins), "from": [wins[0], 0, 0], "to": [wins[-1], 0, 0]}, mirror="z")], box("windowSill", "dark", [20.2, 0.08, 0.05], [74.4, 2.2, 3.0], mirror="z"),
        *[box(f"bridge{k}", "glass", [0.04, 1.3, w], on_loft(gon, GR, x, y=3.0, off=0.02), mirror="z") for k, (x, w) in enumerate(((86.0, 1.5), (87.9, 1.4), (89.5, 1.3), (90.75, 0.7)))], box("bridgeFront", "glass", [0.05, 1.2, 1.3], [91.63, 3.4, 0]),
        lathe("bumper", "leather", [[0, -1.4], [0.5, -1.2], [0.62, 0], [0.5, 1.2], [0, 1.4]], [80.0, 0.5, 0, 0, 0, 90], sides=14), rod("handrail", "dark", 0.04, [62.5, 1.35, 2.95], [85.0, 1.15, 3.2], 6, mirror="z"), box("handrailArm", "dark", [0.05, 0.05, 0.4], [0, 1.25, 2.98], along={"n": 6, "from": [66.0, 0.06, 0], "to": [84.0, -0.08, 0]}, mirror="z"),
        box("stairs", "dark", [1.0, 0.06, 0.28], [[72.0, 0.2 + 0.24 * k, 3.72 - 0.26 * k] for k in range(3)]), box("stairSide", "dark", [0.05, 0.9, 1.1], [[72.0 + d, 0.45, 3.42, 0, 0, 0] for d in (-.52, .52)]),
        # (the five engines' cars, the fins with their rudders and elevators' seams, the lamps)
        *car("carFore", 22.0, 8.4, 15.6), *car("carAft", -14.0, 3.6, 10.4), *car("carTail", -52.0, 2.6, 0),
        *fins, *[box(f"rudder{k}", "girder", d, p) for k, (d, p) in enumerate((([0.16, 8.5, 1.16], [-101.5, ay + 8.4, 0]), ([0.16, 8.5, 1.16], [-101.5, ay - 8.4, 0])))], box("elevator", "girder", [0.16, 1.16, 8.5], [-101.5, ay, 8.4], mirror="z"),
        *[sphere(id_, m, 0.25, p, sides=10) for id_, m, p in (("lampR", "lamp-green", hull(0, 30)), ("lampL", "lamp-red", [30, ay, -r(30)]), ("lampT", "lamp", [-x1, ay, 0]))],
    ]
    return item("Airship", "vehicle", "a great rigid airship of the Graf Zeppelin type (1928-1937), 236.6 m long, 30.5 m through, 33.6 m high as it stands at its mooring: the doped silver skin over rings and lengthwise girders, drawn out behind to a point with four fins; the gondola far forward with the bridge's windows, the saloon and the sleeping cabins for twenty passengers; five engine cars hung outside on struts, each pushing with a wooden propeller; the mooring cone on the nose, the bumper bag under the gondola",
        {"skin": "#b7babb", "girder": "#9fa3a5", "silver": "paint-silver", "dark": "#33363a", "glass": "glass", "wood": "walnut", "leather": "leather-dark"}, parts, markers=[{"role": "door", "at": [72.0, 0, 4.2]}], era="1919-1940")


# ---- THE WRIGHT FLYER -----------------------------------------------------------------------------------------------
def wright_flyer():
    # THE FIRST AEROPLANE THAT FLEW (17 December 1903, Kitty Hawk): 12.3 m span, 6.4 m long, 2.8 m high, 274 kg; spruce and ash under
    # unbleached muslin. +x is its front: the double elevator goes first, the two rudders last; the pilot lies on the lower wing left of
    # the middle, the 12-hp engine right of it, chains to two propellers that push.
    lo, hi, half = 0.62, 2.5, 6.15
    le, te = 0.66, -1.32
    fx, rx = 0.55, -0.85
    zs = (0.78, 2.35, 3.95, 5.6)
    wing = [(0, le, te, 0.035), (5.2, le, te, 0.035), (5.8, le - .05, te + .12, 0.03), (6.05, le - .2, te + .35, 0.022), (half, le - .5, te + .7, 0.012)]
    wire = lambda id_, a, b: rod(id_, "wire", 0.005, a, b, 4, mirror="z")
    bays = list(zip(zs, zs[1:]))
    px, pz, py = -1.62, 1.55, 1.62                          # (the propellers' middle)
    parts = [
        *[surface(id_, "muslin", wing, y, 0, te=0.008, mirror="z") for id_, y in (("lower", lo), ("upper", hi))], *[box(id_, "wood", [1.9, 0.014, 0.022], [(le + te) / 2 - .01, y + .026, 0, 0, 0, 0.8], along={"n": 31, "from": [0, 0, -5.4], "to": [0, 0, 5.4]}) for id_, y in (("ribLower", lo), ("ribUpper", hi))],
        rod("strut", "wood", 0.019, [0, lo, 0], [0, hi, 0], 8, at=[[x, 0, z] for x in (fx, rx) for z in zs], mirror="z"), *[wire(f"wireF{k}{j}", [x, lo + .03, a if j < 2 else b], [x, hi - .03, b if j < 2 else a]) for k, (a, b) in enumerate(bays) for j, x in enumerate((fx, rx, fx, rx))], *[wire(f"wireS{k}{j}", [fx, (lo, hi)[j], z], [rx, (hi, lo)[j], z]) for k, z in enumerate(zs[:2]) for j in (0, 1)],
        # (the skids, running forward and up to carry the elevator; its two planes; the outriggers to the rudders)
        sweep("skid", "wood", [[-1.15, 0.03, 0.78], [1.2, 0.03, 0.78], [2.1, 0.14, 0.72], [2.85, 0.48, 0.6], [3.35, 1.0, 0.5]], 0.028, sides=8, mirror="z"), rod("skidPost", "wood", 0.018, [0, 0.03, 0.78], [0, lo, 0.78], 8, at=[[fx, 0, 0], [rx, 0, 0]], mirror="z"), rod("skidBrace", "wood", 0.016, [fx, hi, 0.78], [3.05, 0.68, 0.56], 8, mirror="z"), rod("skidBar", "wood", 0.018, [2.1, 0.14, -.72], [2.1, 0.14, .72], 8),
        *[surface(id_, "muslin", [(0, 3.5, 2.74, 0.02), (1.55, 3.5, 2.74, 0.02), (1.83, 3.36, 2.86, 0.01)], y, 0, te=0.006, mirror="z") for id_, y in (("elevatorLo", 0.72), ("elevatorHi", 1.5))], rod("elevatorStrut", "wood", 0.014, [0, 0.72, 0], [0, 1.5, 0], 6, at=[[x, 0, z] for x in (3.42, 2.95) for z in (0.5, 1.45)], mirror="z"), rod("elevatorRod", "wood", 0.012, [1.0, 0.85, -0.5], [2.95, 1.1, -0.5], 6), rod("elevatorLever", "wood", 0.014, [0.6, lo, -0.5], [1.02, 0.86, -0.5], 6),
        *[surface(id_, "muslin", [(0, -3.0, -3.5, 0.014), (1.9, -3.0, -3.5, 0.014)], 0.78, vertical=True, z=z, te=0.006) for id_, z in (("rudderR", 0.27), ("rudderL", -0.27))], rod("rudderPost", "wood", 0.014, [-3.05, 0.7, 0.27], [-3.05, 2.76, 0.27], 6, mirror="z"), rod("rudderBar", "wood", 0.012, [-3.05, 0, -.27], [-3.05, 0, .27], 6, at=[[0, y, 0] for y in (0.74, 1.73, 2.72)]), rod("boomLo", "wood", 0.016, [rx, lo, 0.78], [-3.05, 0.74, 0.27], 6, mirror="z"), rod("boomHi", "wood", 0.016, [rx, hi, 0.78], [-3.05, 2.72, 0.27], 6, mirror="z"), wire("boomWire", [rx, lo, 0.78], [-3.05, 2.72, 0.27]), wire("boomWire2", [rx, hi, 0.78], [-3.05, 0.74, 0.27]),
        # (the engine: four cylinders lying on their side in an iron block, the flywheel behind, the tall radiator at a strut, the tank up under the wing)
        box("crankcase", "iron", [0.72, 0.28, 0.3], [-0.32, lo + .24, 0.42]), rod("cylinder", "iron", 0.062, [0, lo + .28, 0.5], [0, lo + .28, 0.84], 10, at=[[x, 0, 0] for x in (-0.58, -0.41, -0.24, -0.07)]), box("engineBearer", "wood", [1.3, 0.07, 0.05], [[-0.25, lo + .07, 0.34], [-0.25, lo + .07, 0.52]]), lathe("flywheel", "iron", [[0, -.03], [0.2, -.03], [0.2, .03], [0, .03]], [-0.76, lo + .26, 0.38, 0, 0, 90], sides=22), rod("crankshaft", "iron", 0.02, [-0.98, lo + .26, 0.38], [-0.6, lo + .26, 0.38], 8), lathe("sprockets", "iron", [[0, -.05], [0.07, -.05], [0.07, .05], [0, .05]], [-0.92, lo + .26, 0.38, 0, 0, 90], sides=14),
        box("radiator", "tin", [0.04, 1.35, 0.13], [fx - .05, lo + .95, 0.66]), lathe("tank", "tin", [[0, 0], [0.075, 0], [0.075, 0.42], [0, 0.42]], [fx - .06, hi - .56, 0.78], sides=12), rod("fuelPipe", "copper", 0.008, [fx - .06, hi - .55, 0.78], [-0.1, lo + .36, 0.45], 5),
        # (the chains in their tubes, the left crossed; the propellers on their shafts, held by struts to both wings)
        *[rod(f"chain{s}{j}", "iron", 0.012, [-0.92, lo + .26 + d, 0.38], [-0.92, py + d, s * pz], 5) for s in (1, -1) for j, d in enumerate((-0.065, 0.065))], rod("propShaft", "steel", 0.018, [-0.85, py, pz], [px, py, pz], 8, mirror="z"), lathe("propSprocket", "iron", [[0, -.012], [0.15, -.012], [0.15, .012], [0, .012]], [-0.92, py, pz, 0, 0, 90], sides=20, mirror="z"), *[rod(f"propStay{k}", "wood", 0.016, [x, y, z], [-1.35, py, pz], 6, mirror="z") for k, (x, y, z) in enumerate(((te + .1, lo, pz - .3), (te + .1, hi, pz - .3), (te + .1, lo, pz + .3), (te + .1, hi, pz + .3)))], rod("shaftStay", "wood", 0.016, [rx, lo, pz], [-0.88, py, pz], 6, mirror="z"), rod("shaftStayHi", "wood", 0.016, [rx, hi, pz], [-0.88, py, pz], 6, mirror="z"),
        use("prop", W + "rotor", [px, py, pz, 0, 0, 90], {"n": 2, "R": 1.24, "c": 0.19, "t": 0.03, "pitch": 24, "hubR": 0.05, "hubH": 0.12}, {"blade": "wood", "hub": "wood"}, mirror="z"),
        # (the pilot's place: the hip cradle that warps the wings, the foot bar)
        box("cradle", "wood", [0.3, 0.04, 0.46], [-0.1, lo + .05, -0.36]), box("cradleSide", "wood", [0.24, 0.16, 0.025], [[-0.1, lo + .13, -0.36 + d] for d in (-.22, .22)]), rod("footBar", "wood", 0.016, [te + .25, lo + .1, -0.66], [te + .25, lo + .1, -0.06], 6), box("footChock", "wood", [0.04, 0.1, 0.03], [[te + .25, lo + .06, z] for z in (-.62, -.1)]),
    ]
    return item("Wright Flyer", "vehicle", "the first aeroplane to fly under power with a person in control, near Kitty Hawk on 17 December 1903 (12 seconds, 37 metres): a biplane of spruce, ash and muslin, 12.3 m span, 6.4 m long, 2.8 m high, on skids -- the double elevator going before, twin rudders behind, struts and crossed wires between the wings, the four-cylinder engine lying right of the middle, chains to two wooden propellers that push, the cradle where the pilot lay and warped the wings with the hips",
        {"muslin": "#e3dac0", "wood": "ash", "wire": "#55565a", "iron": "#3a3b3d", "steel": "steel", "tin": "#9a9c9c", "copper": "#b0683c"}, parts, era="1903-1910", region="North America")


# ---- THE WIDE-BODIED AIRLINER ---------------------------------------------------------------------------------------
def wide_body_airliner():
    # THE JUMBO (the 747-400 type, 1989-; the first of the line 1969): 70.7 m long, 64.4 m span, 19.4 m high; 6.5 m wide, the upper deck
    # in the hump behind the cockpit; seen from outside (its windows opaque), standing on eighteen wheels.
    HB, R = 3.25, [2.9, 3.1]
    fus = [[-35.3, 0.22, 7.2, 7.8], [-33.0, 0.85, 6.4, 8.15], [-27.5, 1.95, 4.5, 8.4], [-20.5, 2.95, 2.75, 8.5], [-13.0, HB, 2.05, 8.5], [26.0, HB, 2.05, 8.5], [30.0, 2.9, 2.25, 8.3], [32.6, 2.15, 2.8, 7.6], [34.3, 1.15, 3.6, 6.5], [35.0, 0.5, 4.3, 5.7], [35.25, 0.1, 4.85, 5.15]]
    hump = [[1.0, 0.7, 6.0, 8.3], [4.5, 1.5, 6.0, 8.95], [8.5, 2.2, 6.0, 9.75], [12.0, 2.42, 6.0, 10.1], [26.5, 2.42, 6.0, 10.1], [29.3, 2.2, 6.0, 9.85], [31.4, 1.75, 6.0, 9.1], [33.0, 1.1, 6.0, 7.9], [33.9, 0.5, 6.0, 6.9]]
    HR = [0.05, 2.0]
    wing, wy, dih = [(0.0, 13.5, -4.0, 0.85), (3.0, 11.2, -4.0, 0.8), (11.9, 3.2, -5.0, 0.45), (31.6, -14.1, -18.2, 0.13)], 3.2, 6.5
    at = lambda s: wy + s * math.sin(rad(dih))
    doors = (30.0, 20.5, 8.0, -7.0, -21.5)
    zf = lambda x, y: loft_z(fus, R, x, y)
    rows = [(29.0, 21.6), (19.4, 9.1), (6.9, -5.9), (-8.1, -20.4)]
    def bogie(id_, x, y, z, **k):
        """a main leg with its four wheels"""
        return [rod(id_, "gear", 0.17, [x, y, z], [x, 0.66, z], 12, **k), rod(id_ + "Brace", "gear", 0.09, [x + 1.6, y, z], [x, 1.7, z], 8, **k), box(id_ + "Beam", "gear", [1.7, 0.2, 0.2], [x, 0.62, z], **k), *[rod(f"{id_}Axle{j}", "gear", 0.08, [x + d, 0.62, z - .75], [x + d, 0.62, z + .75], 8, **k) for j, d in enumerate((-.73, .73))], use(id_ + "Wo", W + "wheel", [[x + d, 0.62, z + .56] for d in (-.73, .73)], {"r": 0.62, "w": 0.46, "spokes": 0, "rim": 0.5}, **k), use(id_ + "Wi", W + "wheel", [[x + d, 0.62, z - .56, 180, 0, 0] for d in (-.73, .73)], {"r": 0.62, "w": 0.46, "spokes": 0, "rim": 0.5}, **k)]
    def engine(id_, x, s):
        """a turbofan on its pylon at `s` along the wing, its back end at x"""
        y, z = at(s), s * math.cos(rad(dih)); e = y - 2.35
        return [*nacelle(id_, x, e, z, 5.6, 1.38, mirror="z"), plate(id_ + "Pylon", "paint", [[x + 4.6, e + 1.25], [x + 2.4, y - 0.1], [x - 1.5, y + 0.05], [x - 2.6, y - 0.3], [x - 0.3, e + 0.55], [x + 1.0, e + 1.1]], 0.45, [0, 0, z], mirror="z")]
    parts = [
        loft("fuselage", "paint", fus, R, seg=3, corner=7), loft("upperDeck", "paint", hump, HR, seg=3, corner=7), loft("bellyFairing", "belly", [[-9.5, 1.6, 2.0, 3.2], [-6.0, 3.1, 1.72, 3.6], [9.5, 3.3, 1.7, 3.8], [14.5, 1.8, 2.0, 3.2]], [0.9, 0.3], seg=3, corner=4),
        # (the windows in their row, ten doors, the upper deck's, the cockpit's six panes)
        *[box(f"windows{k}", "glass", [0.27, 0.4, 0.03], [0, 5.95, zf(0, 5.95), 0, 0, 0], along={"n": round((a - b) / 0.51) + 1, "from": [a, 0, 0], "to": [b, 0, 0]}, mirror="z") for k, (a, b) in enumerate(rows[:3])], *[box("windowAft", "glass", [0.27, 0.4, 0.03], [[round(x, 3), 5.95, round(zf(x, 5.95), 3), round(math.degrees(math.atan2(zf(x + .3, 5.95) - zf(x - .3, 5.95), .6)) * -1, 2), 0, 0] for x in [-8.1 - .51 * j for j in range(25)]], mirror="z")],
        *[box(f"door{k}", "seam", [1.15, 2.0, 0.03], on_d, mirror="z") for k, x in enumerate(doors) for on_d in [[x, 5.75, round(zf(x, 5.75) - .006, 3), round(-math.degrees(math.atan2(zf(x + .4, 5.75) - zf(x - .4, 5.75), .8)), 2), 0, 0]]], *[box(f"doorLeaf{k}", "paint", [1.07, 1.92, 0.03], d, mirror="z") for k, x in enumerate(doors) for d in [[x, 5.75, round(zf(x, 5.75), 3) + .002, round(-math.degrees(math.atan2(zf(x + .4, 5.75) - zf(x - .4, 5.75), .8)), 2), 0, 0]]],
        box("windowUp", "glass", [0.03, 0.36, 0.27], on_loft(hump, HR, 20.0, y=8.85, off=0.0), along={"n": 27, "from": [-7.3, 0, 0], "to": [6.0, 0, 0]}, mirror="z"),
        box("screen", "glass", [0.03, 0.72, 0.92], on_loft(hump, HR, 31.15, z=0.52, off=0.02), mirror="z"), box("screenSide", "glass", [0.03, 0.62, 0.8], on_loft(hump, HR, 30.55, y=8.95, off=0.01), mirror="z"), box("screenAft", "glass", [0.03, 0.5, 0.6], on_loft(hump, HR, 29.6, y=9.0, off=0.01), mirror="z"),
        sweep("cheat", "stripe", [[x, 4.75, zf(x, 4.75) + .002] for x in (-27.0, -20.5, -13.0, 26.0, 28.5, 30.5)], None, section=[0.02, 0.5], up=[0, 1, 0], seg=2, mirror="z"),
        # (the wings with their winglets, the flap tracks' fairings, four engines, the tail)
        surface("wing", "wingc", wing, wy, dih, mirror="z"), surface("winglet", "stripe", [(0, -14.3, -18.2, 0.1), (1.85, -16.9, -18.9, 0.05)], at(31.6) - .05, 61, z=31.6 * math.cos(rad(dih)) - .05, mirror="z"),
        *[lathe(f"track{k}", "wingc", [[0, -2.4], [0.28, -1.2], [0.34, 0.4], [0.2, 2.2], [0, 3.0]], [chord(wing, s)[1] + 0.9, at(s) - .28, s, 0, 0, 90], sides=10, mirror="z") for k, s in enumerate((6.0, 9.6, 14.5, 18.0))], *engine("engineIn", 3.1, 11.8), *engine("engineOut", -5.2, 21.0),
        surface("fin", "tail", [(0, -20.5, -32.8, 0.6), (1.0, -23.0, -32.9, 0.55), (11.0, -32.6, -36.4, 0.16)], 8.1, vertical=True), surface("stab", "paint", [(0, -25.0, -33.2, 0.42), (1.5, -26.4, -33.4, 0.4), (11.0, -34.0, -36.5, 0.12)], 7.1, 7.0, mirror="z"),
        # (the gear: the nose leg, two wing legs, two body legs)
        *leg("noseLeg", 27.3, 2.5, 0.0, 0.62, 2, 0.9, 0.4, 0.15), box("noseDoor", "paint", [2.2, 0.7, 0.05], [26.4, 1.85, 0.7], mirror="z"), *bogie("wingLeg", 1.2, 3.6, 5.5, mirror="z"), *bogie("bodyLeg", -2.0, 2.2, 1.9, mirror="z"), box("gearDoor", "belly", [3.0, 1.0, 0.06], [-2.0, 1.5, 3.05, 0, 8, 0], mirror="z"),
        lathe("beacon", "lamp-red", [[0.14, 0], [0.1, 0.14], [0, 0.18]], [14.0, 10.07, 0], sides=10), use("nav", W + "lamp", [-15.0, at(31.6), 31.4, -60, 0, 0], {"shape": "round", "r": 0.1}, {"lens": "lamp-green"}), use("navL", W + "lamp", [-15.0, at(31.6), -31.4, 60, 0, 0], {"shape": "round", "r": 0.1}, {"lens": "lamp-red"}),
    ]
    return item("Wide-body airliner", "vehicle", "the jumbo, a wide-bodied long-haul airliner of the 747 type (first flown 1969, this form 1989-): 70.7 m long, 64.4 m span, 19.4 m high -- the 6.5 m wide body with the upper deck's hump behind the cockpit, its windows and ten doors, the swept wings with their winglets on four turbofans, the tall fin, eighteen wheels on five legs; seen from outside, its cabin not shown",
        {"paint": "paint-white", "belly": "paint-silver", "wingc": "paint-silver", "tail": {"pick": ["paint-navy", "paint-red", "#1f6fb2", "#0f6b5a"]}, "stripe": "tail", "glass": "glass", "seam": "#8a8f96", "nacelle": "paint-silver", "fan": "gunmetal", "nozzle": "#5a5d62", "gear": "plastic-grey"}, parts, era="1970-2030")


# ---- WRITTEN --------------------------------------------------------------------------------------------------------
MADE = {"propeller-fighter": propeller_fighter, "jet-fighter": jet_fighter, "airship": airship, "wright-flyer": wright_flyer, "wide-body-airliner": wide_body_airliner}


def write_all():
    for name, make in MADE.items(): write("modern/air/" + name, make(), "air")

GROUPS = {"air": "aircraft"}
