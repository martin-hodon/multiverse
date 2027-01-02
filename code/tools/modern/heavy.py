"""HEAVY INDUSTRY (2027-01-01; docs/modern.md): the pumpjack and the oil tanks, the blast furnace, the quay's container crane,
the mine's haul truck, the oil platform, the pipeline, the moon rocket's launch pad -- and the radio telescope, built by the same hands. Origin on the ground under the middle, +x the front: the pumpjack's
well, the crane's water side, the furnace's cast house, the way the telescope's dish tips."""
import math
from kit import item, box, rod, lathe, loft, ring, sphere, sweep, plate, use, hinge, across, runs, handrail, write

GROUPS = {"energy": "energy", "infra": "infrastructure", "machines": "machines"}
rad, TAU = math.radians, 2 * math.pi


# ---- SHARED ------------------------------------------------------------------------------------------------------------
def turn(r, y, deg, cx=0.0, cz=0.0):
    """a point r out from the upright through (cx, cz), `deg` round from +x toward +z"""
    return [cx + r * math.cos(rad(deg)), y, cz + r * math.sin(rad(deg))]


def frame_bracing(id_, mat, r, levels, half, faces="xz", **k):
    """the crossing braces of an upright frame: panel by panel between `levels`, half(y) its half widths (x, z)"""
    out = []
    for i, (y0, y1) in enumerate(zip(levels, levels[1:])):
        (x0, z0), (x1, z1) = half(y0), half(y1)
        for s in (1, -1):
            if "z" in faces: out.append(rod(f"{id_}Z{i}{s}", mat, r, [-s * x0, y0, z0], [s * x1, y1, z1], 5, mirror="z", **k))
            if "x" in faces: out.append(rod(f"{id_}X{i}{s}", mat, r, [x0, y0, -s * z0], [x1, y1, s * z1], 5, mirror="x", **k))
    return out


def deck_rail(id_, mat, hx, hz, y, h=1.1, r=0.03):
    """the handrail round a deck 2 hx by 2 hz, its floor at y"""
    return [rod(id_ + "X", mat, r, [-hx, 0, hz], [hx, 0, hz], 5, at=[[0, y + h, 0], [0, y + h / 2, 0]], mirror="z"), rod(id_ + "Z", mat, r, [hx, 0, -hz], [hx, 0, hz], 5, at=[[0, y + h, 0], [0, y + h / 2, 0]], mirror="x"),
            rod(id_ + "PostX", mat, r, [0, y, hz], [0, y + h, hz], 5, along={"n": max(2, round(hx) + 1), "from": [-hx, 0, 0], "to": [hx, 0, 0]}, mirror="z"),
            rod(id_ + "PostZ", mat, r, [hx, y, 0], [hx, y + h, 0], 5, along={"n": max(2, round(hz) + 1), "from": [0, 0, -hz], "to": [0, 0, hz]}, mirror="x")]


# ---- OIL ---------------------------------------------------------------------------------------------------------------
def pumpjack():
    # A PUMPJACK (a beam pump), 8 m high: the walking beam rocks on the samson post; cranks turned by the gearbox drive its tail
    # through the two pitman arms; the bridle's cables roll off the horsehead's curve, so the polished rod goes straight
    # up and down into the well. Caught a little past the middle of its upstroke.
    P, lean, back, head = 6.2, 9.0, 3.2, 3.5      # (the pivot's height, the beam's lean, its length to the tail bearing and to the horsehead's face)
    gear, crank, phase = [-3.4, 2.15], 1.05, 62.0
    c, s = math.cos(rad(lean)), math.sin(rad(lean))
    on = lambda x, y=0.0: [x * c - y * s, P + x * s + y * c]          # (a point of the beam's own frame)
    tail, pin = on(-back, -.35), [gear[0] + crank * math.cos(rad(phase)), gear[1] + crank * math.sin(rad(phase))]
    face = [[head * math.cos(rad(a)), head * math.sin(rad(a))] for a in range(-32, 29, 6)]
    off, yb = .8, 2.5
    parts = [box("pad", "concrete", [10.2, .25, 3.2], [-1.6, .125, 0]), box("skid", "frame", [9.6, .3, .22], [[-1.6, .4, z] for z in (-.75, .75)]),
             box("skidCross", "frame", [.2, .22, 1.7], [[x, .4, 0] for x in (-6.2, -4.6, -2.2, .2, 2.0, 3.1)]),
             # (the samson post: two legs forward, two raking back, the ladder on the front)
             rod("postFront", "frame", .11, [1.25, .5, .72], [.1, P - .28, .28], 8, mirror="z"), rod("postBack", "frame", .1, [-1.35, .5, .72], [-.1, P - .28, .28], 8, mirror="z"),
             *[box(f"postTie{i}", "frame", [.1, .1, 2 * (.72 - .44 * t)], [1.25 - 1.15 * t, .5 + (P - .78) * t, 0]) for i, t in enumerate((.25, .55, .8))], rod("postBrace", "frame", .05, [.8, 2.6, .55], [-.85, 2.6, .55], 6, mirror="z"),
             rod("ladder", "safety", .025, [1.45, .5, .2], [.3, P - .3, .2], 5, mirror="z"), *runs("rungs", [rod("", "safety", .018, [1.45 - 1.15 * t, .5 + (P - .8) * t, -.2], [1.45 - 1.15 * t, .5 + (P - .8) * t, .2], 4) for t in [(i + .5) / 17 for i in range(17)]]),
             box("saddle", "frame", [.6, .18, .8], [0, P - .22, 0]), rod("pivot", "steel", .11, [0, P, -.42], [0, P, .42], 12), box("pivotBlock", "frame", [.3, .3, .14], [0, P - .02, .32], mirror="z"),
             # (the walking beam, an I-beam, and the horsehead at its front)
             box("beamWeb", "beam", [back + head - .9, .62, .05], [*on((head - .9 - back) / 2, .32), 0, 0, 0, lean]), box("beamFlange", "beam", [back + head - .9, .05, .34], [[*on((head - .9 - back) / 2, y), 0, 0, 0, lean] for y in (.02, .62)]),
             plate("horsehead", "head", [[head - 1.25, -.25], [head - .7, -1.75], *face, [head - .75, 1.45], [head - 1.25, .85]], .42, [0, P, 0, 0, 0, lean]),
             # (the cranks with their weights, the pitman arms up to the equaliser on the beam's tail)
             box("gearbox", "frame", [1.25, 1.25, .8], [gear[0], gear[1], 0]), box("gearStand", "frame", [1.5, 1.0, .9], [gear[0], 1.05, 0]), rod("crankShaft", "steel", .12, [*gear, -.72], [*gear, .72], 12),
             box("crank", "crank", [2.7, .34, .14], [gear[0] - .08 * math.cos(rad(phase)), gear[1] - .08 * math.sin(rad(phase)), .6, 0, 0, phase], mirror="z"),
             plate("counterweight", "weight", [[-1.55, -.62], [-.95, -.78], [-.25, -.62], [-.25, .62], [-.95, .78], [-1.55, .62]], .3, [*gear, .8, 0, 0, phase], mirror="z"),
             rod("crankPin", "steel", .07, [*pin, .55], [*pin, 1.05], 10, mirror="z"), rod("pitman", "frame", .065, [*pin, 1.0], [*tail, 1.0], 8, mirror="z"),
             rod("equaliser", "frame", .1, [*tail, -1.08], [*tail, 1.08], 10), box("tailBearing", "frame", [.4, .7, .4], [*on(-back, -.18), 0, 0, 0, lean]),
             # (the motor, its belts in their guard)
             rod("motor", "motor", .3, [-5.5, 1.05, -.5], [-5.5, 1.05, .25], 14), box("motorFoot", "frame", [.9, .32, .9], [-5.5, .68, -.1]), rod("sheave", "steel", .08, [-5.5, 1.05, .2], [-5.5, 1.05, .5], 8),
             plate("beltGuard", "safety", [[-5.85, .95], [-5.75, .72], [-5.3, .7], [-3.1, 1.3], [-2.6, 2.1], [-3.1, 2.95], [-3.7, 2.95]], .22, [0, 0, .48]),
             # (the bridle and the carrier bar, the polished rod, the wellhead with its flow line)
             sweep("bridle", "cable", [[*[q for q in on(head * math.cos(rad(a)) + .015, head * math.sin(rad(a)))], .13] for a in (28, 20, 12, 4, -4, -lean)] + [[head + .015, yb, .13]], .02, sides=5, seg=2, mirror="z"),
             box("bridlePin", "steel", [.1, .1, .5], [*on(head * math.cos(rad(28)) - .03, head * math.sin(rad(28)) - .02), 0]),
             box("carrier", "steel", [.16, .1, .42], [head + .015, yb, 0]), rod("polishedRod", "chrome", .022, [head + .015, 1.3, 0], [head + .015, yb + .28, 0], 8), box("rodClamp", "steel", [.12, .12, .12], [head + .015, yb + .12, 0]),
             lathe("wellhead", "steel", [[0, 0], [.26, 0], [.26, .5], [.34, .5], [.34, .62], [.16, .62], [.16, .85], [.24, .85], [.24, .95], [.11, .95], [.11, 1.25], [.15, 1.25], [.15, 1.42], [0, 1.42]], [head + .015, 0, 0], sides=14),
             rod("flowline", "steel", .06, [head, 1.05, 0], [head, 1.05, 1.3], 8), rod("flowlineDown", "steel", .06, [head, 1.05, 1.3], [head, 0, 1.3], 8), rod("valve", "safety", .15, [head, 1.05, .7], [head, 1.05, .76], 12), rod("valveStem", "steel", .03, [head, 1.05, .73], [head + .28, 1.05, .73], 6), ring("valveWheel", "safety", .11, .015, [head + .28, 1.05, .73, 0, 0, 90], sides=5),
             # (the guard rail round the cranks)
             *[rod(f"guard{y}", "safety", .03, [-5.0, y, 1.5], [-1.7, y, 1.5], 6, mirror="z") for y in (.75, 1.3)], rod("guardPost", "safety", .03, [0, .2, 1.5], [0, 1.3, 1.5], 6, along={"n": 4, "from": [-5.0, 0, 0], "to": [-1.7, 0, 0]}, mirror="z")]
    return item("Pumpjack", "machine",
        "a pumpjack, the nodding beam pump of the oilfields: the walking beam rocking on its samson post 6 m up, the horsehead at its front with the cable bridle running off the curved face, so that the polished rod hangs always straight over the wellhead (+x); behind, the electric motor and its belts in their guard, the gearbox, the two cranks with their counterweights and the pitman arms up to the beam's tail. About 11 m long and 8 m high; caught on its upstroke",
        {"frame": {"pick": ["#3f4a50", "#2f5d4a", "#4a4a4a"]}, "beam": {"pick": ["#c8502c", "#d09a26", "#3f6f8f"]}, "head": {"pick": ["#c8502c", "#d09a26", "#2b2f33"]}, "crank": "#3a3d40", "weight": {"pick": ["#d09a26", "#8f2f24"]}, "safety": "paint-yellow", "motor": "#5f7f93",
         "steel": "steel", "chrome": "chrome", "cable": "#2a2c2e", "concrete": "concrete"}, parts, era="1925-2030")


def oil_tank():
    # A STORAGE TANK, `D` across and `H` high, of welded plates in courses: `roof` 0 a shallow cone, 1 a floating roof riding on
    # the oil at `level` of its height, its ladder rolling down to it; the stair winding up the shell
    step, A = .2, "(H - 0.1) / 0.2 * 0.24 / (D / 2 + 0.5)"      # (a stair's rise; the angle it winds through, a tread 24 cm)
    helix = lambda r, dy, n=14: [[f"(D / 2 + {r}) * cos(A * {k / n:.4f})", f"0.1 + (H - 0.1) * {k / n:.4f} + {dy}", f"(D / 2 + {r}) * sin(A * {k / n:.4f})"] for k in range(n + 1)]
    R0, R1 = {"roof": 0}, {"roof": 1}
    parts = [lathe("ringwall", "concrete", [[0, 0], ["D / 2 + 0.9", 0], ["D / 2 + 0.9", .3], [0, .3]], [0, 0, 0], sides=48, when=R0), lathe("ringwallOpen", "concrete", [["D / 2 - 1", 0], ["D / 2 + 0.9", 0], ["D / 2 + 0.9", .3], ["D / 2 - 1", .3]], [0, 0, 0], sides=48, caps=False, when=R1),
             lathe("shell", "shell", [["D / 2", .1], ["D / 2", "H"], ["D / 2 - 0.03", "H"], ["D / 2 - 0.03", .1]], [0, 0, 0], sides=56, caps=False),
             {**lathe("seam", "shell", [["D / 2 - 0.01", -.03], ["D / 2 + 0.03", -.03], ["D / 2 + 0.03", .03], ["D / 2 - 0.01", .03]], [0, "0.1 + (H - 0.1) * (i + 1) / 6", 0], sides=56, caps=False), "each": 5},
             lathe("windGirder", "trim", [["D / 2 - 0.01", 0], ["D / 2 + 0.75", 0], ["D / 2 + 0.75", .25], ["D / 2 + 0.7", .25], ["D / 2 + 0.7", .06], ["D / 2 - 0.01", .06]], [0, "H - 0.9", 0], sides=56, caps=False, when=R1),
             lathe("cone", "roofS", [["D / 2 + 0.12", "H - 0.12"], ["D / 2 + 0.12", "H"], [.5, "H + D * 0.06"], [0, "H + D * 0.06"], [0, "H - 0.12"]], [0, 0, 0], sides=56, when=R0),
             lathe("vent", "trim", [[0, 0], [.3, 0], [.3, .5], [.55, .55], [.5, .8], [0, .95]], [[0, "H + D * 0.06 - 0.05", 0]], sides=12, when=R0), lathe("hatch", "trim", [[0, 0], [.35, 0], [.35, .35], [0, .4]], ["D / 2 - 1.8", "H + D * 0.006", 1.2], sides=12, when=R0),
             lathe("floating", "roofS", [[0, "H * level"], ["D / 2 - 2.2", "H * level"], ["D / 2 - 2.2", "H * level + 0.7"], ["D / 2 - 0.2", "H * level + 0.7"], ["D / 2 - 0.2", "H * level - 0.3"], [0, "H * level - 0.3"]], [0, 0, 0], sides=56, when=R1),
             lathe("seal", "dark", [["D / 2 - 0.25", "H * level + 0.5"], ["D / 2 - 0.01", "H * level + 0.5"], ["D / 2 - 0.01", "H * level + 0.62"], ["D / 2 - 0.25", "H * level + 0.62"]], [0, 0, 0], sides=56, caps=False, when=R1),
             rod("rollLadder", "trim", .06, ["(D / 2 - 0.4) * cos(A)", "H + 0.1", "(D / 2 - 0.4) * sin(A)"], ["-0.5 * cos(A)", "H * level + 0.1", "-0.5 * sin(A)"], 6, at=[["-0.35 * sin(A)", 0, "0.35 * cos(A)"], ["0.35 * sin(A)", 0, "-0.35 * cos(A)"]], when=R1),
             {**box("rollTread", "trim", [.2, .03, .7], ["cos(A) * (D / 2 - 0.4 - (D / 2 + 0.1) * i_t)", "H + 0.1 - (H * (1 - level)) * i_t", "sin(A) * (D / 2 - 0.4 - (D / 2 + 0.1) * i_t)", "-A * 57.29578", 0, 0], when=R1), "each": "floor(D * 1.2)"},
             # (the stair: its treads let into the shell, the string and the two rails)
             {**box("tread", "trim", [.86, .04, .25], ["(D / 2 + 0.42) * cos(A * i_t)", "0.1 + (H - 0.1) * (i + 1) / floor((H - 0.1) / 0.2)", "(D / 2 + 0.42) * sin(A * i_t)", "-A * i_t * 57.29578", 0, 0]), "each": "floor((H - 0.1) / 0.2)"},
             sweep("string", "trim", helix(.84, .1), section=[.05, .25], seg=2), sweep("rail", "trim", helix(.84, 1.15), .03, sides=5, seg=2), sweep("midRail", "trim", helix(.84, .65), .02, sides=4, seg=2),
             {**rod("baluster", "trim", .02, ["(D / 2 + 0.84) * cos(A * i_t)", "0.1 + (H - 0.1) * i_t", "(D / 2 + 0.84) * sin(A * i_t)"], ["(D / 2 + 0.84) * cos(A * i_t)", "1.25 + (H - 0.1) * i_t", "(D / 2 + 0.84) * sin(A * i_t)"], 4), "each": "floor(H)"},
             # (at the foot: the manhole, the nozzles with their valves)
             rod("manhole", "trim", .45, [0, 1.0, "D / 2 - 0.05"], [0, 1.0, "D / 2 + 0.3"], 16, at=[0, 0, 0, 150, 0, 0]), rod("manholeCover", "trim", .58, [0, 1.0, "D / 2 + 0.3"], [0, 1.0, "D / 2 + 0.36"], 16, at=[0, 0, 0, 150, 0, 0]),
             rod("nozzle", "pipe", .25, [0, .85, "D / 2 - 0.05"], [0, .85, "D / 2 + 2.2"], 12, at=[[0, 0, 0, -160, 0, 0], [0, 0, 0, -168, 0, 0]])]
    parts += [
        *[box(f"valveBody{i}", "valve", [.6, .75, .45], [f"(D / 2 + 1.2) * sin({rad(a):.4f})", .85, f"(D / 2 + 1.2) * cos({rad(a):.4f})", a, 0, 0]) for i, a in enumerate((-160, -168))],
        *[rod(f"valveStem{i}", "valve", .05, [f"(D / 2 + 1.2) * sin({rad(a):.4f})", 1.2, f"(D / 2 + 1.2) * cos({rad(a):.4f})"], [f"(D / 2 + 1.2) * sin({rad(a):.4f})", 1.75, f"(D / 2 + 1.2) * cos({rad(a):.4f})"], 6) for i, a in enumerate((-160, -168))],
        *[ring(f"valveWheel{i}", "valve", .22, .025, [f"(D / 2 + 1.2) * sin({rad(a):.4f})", 1.75, f"(D / 2 + 1.2) * cos({rad(a):.4f})"], sides=5, stations=12) for i, a in enumerate((-160, -168))]]
    return item("Oil storage tank", "infrastructure",
        "an upright cylindrical tank for crude oil or its products, 30 m across and 14.6 m high (`D`, `H`): plates welded in six courses on a concrete ring, the stair winding up the shell with its handrail, the manhole, two nozzles with their valves; `roof` 0 a shallow cone with its vent and gauge hatch, 1 a floating roof that rides on the oil at `level` of the height -- the pontoon round its edge, the seal against the shell, the ladder rolling down to it, the wind girder that keeps the open rim round",
        {"shell": {"pick": ["#dcdcd6", "#cfd2d0", "#e4e0d2"]}, "roofS": {"pick": ["#c9ccc9", "#d8d5c9"]}, "trim": "#9aa1a5", "dark": "#2e3133", "pipe": "#8f979b", "valve": "#b23a2c", "concrete": "concrete"}, parts,
        params={"D": 30, "H": 14.6, "roof": {"pick": [0, 1]}, "level": .55, "A": A}, era="1900-2030")


def tank_farm():
    # A TANK FARM: four tanks, each in its own bund that would hold all it holds, the pipe track between, the pumps
    X, Z, B = 62.0, 50.0, 1.8          # (half the farm, the bund's height)
    parts = [box("ground", "gravel", [2 * X, .06, 2 * Z], [0, .03, 0]), box("road", "asphalt", [2 * X + 8, .08, 7], [0, .04, Z + 4.5]),
             box("bundX", "concrete", [2 * X, B, .35], [[0, B / 2, z] for z in (-Z, -4.5, 4.5, Z)]), box("bundZ", "concrete", [.35, B, Z - 4.85], [[x, B / 2, s * (Z + 4.5) / 2] for x in (-X + .18, 0, X - .18) for s in (-1, 1)]),
             *[use(f"tank{i}", "modern/energy/oil-tank", [x * X / 2, .06, z * (Z + 4.5) / 2, 0 if z > 0 else 180, 0, 0], {"roof": r, "level": l}) for i, (x, z, r, l) in enumerate(((-1, -1, 1, .7), (1, -1, 0, .5), (-1, 1, 0, .5), (1, 1, 1, .35)))],
             # the steps over the bund, one to each
             *[box(f"stepsOver{k}", "trim", [1.0, .06, .3], [[x, .3 * (k + 1), s * (4.5 + d * (.35 + .3 * (5 - k)))] for x in (-8, 8) for s in (-1, 1) for d in (-1, 1)]) for k in range(5)], box("stepsTop", "trim", [1.0, .06, 1.0], [[x, B + .05, s * 4.5] for x in (-8, 8) for s in (-1, 1)]),
             *[plate(f"stepString{d}", "trim", [[.3 * d, B], [2.05 * d, .06], [1.85 * d, .06], [.1 * d, B - .1]], .05, [[x + e, 0, s * 4.5, -90, 0, 0] for x in (-8, 8) for e in (-.52, .52) for s in (-1, 1)]) for d in (-1, 1)],
             # the pipe track: eight pipes on sleepers, the branches over the bunds to the tanks' nozzles
             rod("pipe", "pipe", .2, [-X, .75, 0], [X, .75, 0], 10, at=[[0, 0, z] for z in (-2.6, -1.9, -1.2, -.5, .5, 1.2, 1.9, 2.6)]), box("sleeper", "concrete", [.4, .55, 6.4], [0, .275, 0], along={"n": 20, "from": [-X + 3, 0, 0], "to": [X - 3, 0, 0]}),
             # the pump house at the end, the foam main, lamps
             box("pumpFloor", "concrete", [8, .3, 12], [-X - 5, .15, 0]), *[lathe(f"pump{i}", "valve", [[0, 0], [.35, 0], [.35, .5], [.2, .6], [.2, .7], [.3, .7], [.3, 1.7], [0, 1.7]], [-X - 2.4, .95, z, 0, 0, 90], sides=14) for i, z in enumerate((-4, -1.3, 1.3, 4))], box("pumpFoot", "trim", [2.0, .36, .7], [[-X - 3.3, .46, z] for z in (-4, -1.3, 1.3, 4)]),
             rod("pumpPipe", "pipe", .18, [-X - 2.2, .95, 0], [-X + .5, .75, 0], 10, at=[[0, 0, z] for z in (-1.3, 1.3)]), rod("pumpPipeOut", "pipe", .18, [-X - 2.4, .95, -4], [-X - 1.2, .75, -2.6], 10, mirror="z"), rod("pumpPipeIn", "pipe", .18, [-X - 1.2, .75, -2.6], [-X + .5, .75, -2.6], 10, mirror="z"),
             rod("roofPost", "trim", .1, [0, .3, 0], [0, 4.0, 0], 8, at=[[x, 0, z] for x in (-X - 8.5, -X - 1.5) for z in (-5.5, 0, 5.5)]), box("pumpRoof", "roofS", [8.4, .2, 12.6], [-X - 5, 4.08, 0]),
             rod("lampPost", "trim", .14, [0, 0, 0], [0, 15, 0], 8, at=[[x, 0, z] for x in (-X - 9, X + 3) for z in (-Z, Z)]), box("lampHead", "trim", [1.6, .5, .5], [[x, 15, z] for x in (-X - 9, X + 3) for z in (-Z, Z)])]
    for s in (-1, 1):   # (from a tank's nozzle down its compound, over the bund, to the track)
        for i, x in enumerate((-X / 2, X / 2)):
            a, zt = rad(-164), s * (Z + 4.5) / 2
            n = [x + s * (17.1 * math.sin(a)), zt + s * 17.1 * math.cos(a)]
            parts.append(sweep(f"branch{s}{i}", "pipe", [[n[0], .91, n[1]], [n[0], .91, s * 7.2], [n[0], 2.3, s * 6.2], [n[0], 2.3, s * 3.6], [n[0], .95, s * (1.9 if i else 2.6)]], .2, sides=10, seg=1))
    return item("Tank farm", "infrastructure",
        "a tank farm, 124 x 100 m: four oil tanks of 30 m (items/modern/energy/oil-tank), two under cone roofs and two with floating ones, each in a compound whose concrete bund would hold its whole contents should it burst; the pipes on their sleepers down the middle with a branch over the bund to each tank, steps over the walls, the pumps under their roof at the end, lamp masts at the corners",
        {"gravel": "#a39d90", "asphalt": "asphalt", "concrete": "concrete", "trim": "#9aa1a5", "pipe": "#8f979b", "valve": "#3f6f8f", "roofS": "#c9ccc9"}, parts, era="1910-2030")


# ---- THE BLAST FURNACE -------------------------------------------------------------------------------------------------
def blast_furnace():
    # A BLAST FURNACE of the 20th century: the furnace at the origin in its square frame, the cast house round its foot (+x), the
    # skip bridge up from the stock house (-x); from the throat four uptakes join over the top and the downcomer brings the
    # gas to the dust catcher (+z); the three stoves that heat the blast and their chimney (-z)
    F, W = 6.0, 9.0                     # (the cast floor; half the frame's width)
    levels, top = (15.5, 22.0, 28.5, 35.0), 41.5
    parts = [box("footing", "concrete", [20, F, 20], [0, F / 2, 0]),
             lathe("furnace", "shell", [[0, F], [6.3, F], [6.3, 11.0], [7.5, 15.0], [7.5, 17.5], [4.9, 34.0], [4.9, 37.0], [3.4, 39.5], [2.2, 41.0], [0, 41.0]], [0, 0, 0], sides=32),
             *[lathe(f"cooling{i}", "rust", [[r + .1, y], [r + .22, y + .1], [r + .22, y + .35], [r + .1, y + .45]], [0, 0, 0], sides=32, caps=False) for i, (y, r) in enumerate([(7.0, 6.2), (8.6, 6.2), (10.2, 6.2)] + [(18.5 + 2.5 * k, 7.5 - 2.6 * (1.15 + 2.5 * k) / 16.5) for k in range(7)])],
             # (the bustle pipe and its tuyeres, the hot-blast main coming to it from the stoves)
             ring("bustle", "pipe", 10.0, .95, [0, 13.0, 0], sides=12, stations=32, smooth=False), *[sweep(f"tuyere{k}", "pipe", [turn(9.3, 12.5, a), turn(8.3, 11.4, a), turn(7.5, 9.6, a), turn(6.2, 9.0, a)], .22, sides=7, seg=1) for k, a in enumerate(range(9, 369, 18))],
             rod("hotBlast", "pipe", 1.0, [-4, 13.0, -9.2], [-4, 13.0, -27.5], 16), rod("hotMain", "pipe", 1.0, [-24, 13.0, -27.5], [8, 13.0, -27.5], 16), rod("hotMainLeg", "frame", .35, [0, 0, -27.5], [0, 12.2, -27.5], 8, at=[[-24, 0, 0], [-4, 0, 0], [8, 0, 0]]),
             # (the frame: four columns, girders at each deck, braces on the sides clear of the pipes)
             box("column", "frame", [1.1, top - F, 1.1], [[x * W, (top + F) / 2, z * W] for x in (-1, 1) for z in (-1, 1)]), box("girderX", "frame", [2 * W - 1.1, .9, .6], [[0, y - .5, s * W] for y in (*levels, top) for s in (-1, 1)]), box("girderZ", "frame", [.6, .9, 2 * W - 1.1], [[s * W, y - .5, 0] for y in (*levels, top) for s in (-1, 1)]),
             *frame_bracing("brace", "frame", .18, (levels[0], levels[1], levels[2], levels[3], top - 1), lambda y: (W, W))]
    for i, (y, r) in enumerate(zip((*levels, top), (7.6, 7.0, 6.0, 4.95, 0))):   # (a deck at each level: four slabs round the shaft)
        w = W - r
        parts += ([box(f"deckX{i}", "deck", [2 * W + 1.6, .12, w + .8], [0, y, r + (w + .8) / 2], mirror="z"), box(f"deckZ{i}", "deck", [w + .8, .12, 2 * r], [r + (w + .8) / 2, y, 0], mirror="x")] if r else [box(f"deckX{i}", "deck", [2 * W + 1.6, .12, 2 * W + 1.6], [0, y, 0])]) + deck_rail(f"rail{i}", "safety", W + .75, W + .75, y)
    flights = [(a, b) for a, b in zip((F, *levels), (*levels, top))]
    for i, (a, b) in enumerate(flights):   # (the stair up the +z side, back and forth)
        s = 1 if i % 2 else -1
        L, x0 = 8.0, -4.0 * s
        parts += [box(f"stair{i}", "deck", [.3, .05, 1.0], [0, 0, W + 1.35], along={"n": round((b - a) / .24), "from": [x0, a + .24, 0], "to": [x0 + s * L, b, 0]}),
                  *[sweep(f"stairString{i}{k}", "frame", [[x0, a, W + 1.35 + k * .52], [x0 + s * L, b, W + 1.35 + k * .52]], section=[.06, .3], seg=1) for k in (-1, 1)], rod(f"stairRail{i}", "safety", .03, [x0, a + 1.1, W + 1.85], [x0 + s * L, b + 1.1, W + 1.85], 5),
                  box(f"landing{i}", "deck", [1.6, .1, 1.4], [x0 + s * (L + .75), b, W + 1.35])] + [rod(f"stairPost{i}", "safety", .03, [0, 0, W + 1.85], [0, 1.1, W + 1.85], 5, along={"n": 6, "from": [x0, a, 0], "to": [x0 + s * L, b, 0]})]
    # the top: the double bell's hopper, the uptakes to the gas cross, its bleeders, the downcomer to the dust catcher
    Yg, dc = 57.0, [0, 27.0]
    parts += [lathe("throat", "rust", [[0, 41.0], [2.4, 41.0], [2.4, 43.5], [1.5, 44.5], [1.5, 45.2], [3.0, 47.6], [3.0, 49.0], [0, 49.0]], [0, 0, 0], sides=24),
              *[sweep(f"uptake{k}", "pipe", [turn(3.6, 38.0, a), turn(4.6, 40.5, a), turn(4.6, 50.0, a), turn(3.4, 53.5, a), turn(.6, Yg, a)], .75, sides=12, seg=2) for k, a in enumerate((45, 135, 225, 315))],
              sphere("gasCross", "pipe", 1.5, [0, Yg, 0], sides=14), *[rod(f"bleeder{k}", "pipe", .5, [s * .6, Yg, 0], [s * 1.6, Yg + 6.0, 0], 12) for k, s in enumerate((-1, 1))], *[lathe(f"bleederCap{k}", "rust", [[0, 0], [.85, 0], [.85, .3], [0, .8]], [s * 1.6, Yg + 6.0, 0], sides=12) for k, s in enumerate((-1, 1))],
              sweep("downcomer", "pipe", [[0, Yg, 0], [0, Yg - 2.0, 4.5], [0, 33.5, 23.5], [0, 30.0, dc[1]]], 1.15, sides=14, seg=3),
              lathe("dustCatcher", "pipe", [[0, 6.5], [.7, 6.5], [1.0, 8.0], [5.2, 14.0], [5.2, 23.0], [1.2, 28.5], [1.2, 30.5], [0, 30.5]], [*dc[:1], 0, dc[1]], sides=28), *[rod(f"dustLeg{k}", "frame", .32, turn(5.0, 0, a, 0, dc[1]), turn(5.0, 15.0, a, 0, dc[1]), 8) for k, a in enumerate(range(0, 360, 60))],
              lathe("dustRing", "rust", [[5.1, 13.6], [5.5, 13.6], [5.5, 14.4], [5.1, 14.4]], [0, 0, dc[1]], sides=28, caps=False), box("dustWagon", "rust", [6, 2.2, 2.8], [0, 1.9, dc[1]]), rod("dustWheel", "frame", .45, [0, .45, dc[1] - .9], [0, .45, dc[1] + .9], 12, at=[[-2, 0, 0], [2, 0, 0]]), rod("dustSpout", "pipe", .35, [0, 3.0, dc[1]], [0, 6.6, dc[1]], 10),
              rod("cleanGas", "pipe", .9, [1.0, 27.0, dc[1] + .0], [18, 27.0, dc[1]], 14), rod("cleanGasDown", "pipe", .9, [18, 27.6, dc[1]], [18, 0, dc[1]], 14)]
    # the skip bridge: two rails on a trussed incline from the stock house's pit to over the hopper, a skip near the top
    a, b = [-44.0, 2.0], [-2.0, 51.0]
    L, sl = math.dist(a, b), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    at_ = lambda t, up=0.0: [a[0] + (b[0] - a[0]) * t - up * math.sin(rad(sl)), a[1] + (b[1] - a[1]) * t + up * math.cos(rad(sl))]
    n = 14
    parts += [*[rod(f"skipChord{k}", "frame", .2, [*at_(0, u), 1.9], [*at_(1, u), 1.9], 6, mirror="z") for k, u in enumerate((0, 3.2))], *[rod(f"skipWeb{k}", "frame", .1, [*at_(k / n, 0 if k % 2 else 3.2), 1.9], [*at_((k + 1) / n, 3.2 if k % 2 else 0), 1.9], 5, mirror="z") for k in range(n)],
              *[rod(f"skipTie{k}", "frame", .1, [*at_(k / n, 0), -1.9], [*at_(k / n, 0), 1.9], 5) for k in range(1, n + 1)], *[rod(f"skipRail{k}", "steel", .07, [*at_(0, .25), z], [*at_(1, .25), z], 4, mirror="z") for k, z in enumerate((.3, 1.5))],
              *[box(f"skip{k}", "rust", [3.2, 1.7, 1.4], [*at_(t, 1.3), z, 0, 0, sl]) for k, (t, z) in enumerate(((.86, .9), (.1, -.9)))], rod("sheave", "rust", 1.0, [-1.4, 53.4, -1.6], [-1.4, 53.4, 1.6], 18), *[rod(f"sheaveLeg{k}", "frame", .18, [x, 49.0 if k else 50.6, 1.7], [-1.4, 53.4, 1.7], 6, mirror="z") for k, x in enumerate((-3.0, 1.0))],
              box("hopperDeck", "deck", [6.4, .15, 6.4], [0, 49.05, 0]), *frame_bracing("hopperFrame", "frame", .12, (top, 45.2, 49.0), lambda y: (3.1, 3.1)), rod("hopperPost", "frame", .2, [3.1, top, 3.1], [3.1, 49.0, 3.1], 6, at=[[0, 0, 0], [-6.2, 0, 0], [0, 0, -6.2], [-6.2, 0, -6.2]]), *deck_rail("hopperRail", "safety", 3.15, 3.15, 49.1),
              rod("skipLeg", "frame", .35, [*at_(.38), 1.9], [at_(.38)[0], 0, 4.0], 8, mirror="z"), rod("skipLegB", "frame", .35, [*at_(.68), 1.9], [at_(.68)[0], 0, 4.6], 8, mirror="z"),
              box("stockHouse", "clad", [14, 9, 46], [-50, 4.5, 0]), {**loft("stockRoof", "roof", [[-23.6, 7.8, 8.9, 12.2, .3], [23.6, 7.8, 8.9, 12.2, .3]], .02, seg=1), "at": [-50, 0, 0, 90, 0, 0]}, box("winchHouse", "brick", [7, 5, 7], [-30, 2.5, -9.5]), rod("winchRope", "steel", .05, [-28, 4.9, -7.0], [-2.2, 53.9, -.9], 4)]
    # the stoves: three domed cylinders in a row, the cold blast and gas mains along their feet, the chimney
    Zs = -36.0
    parts += [lathe("stove", "shell", [[0, 0], [4.6, 0], [4.6, .8], [4.1, .8], [4.1, 31.0], *[[4.1 * math.cos(rad(t)), 31.0 + 4.1 * math.sin(rad(t))] for t in (20, 40, 60, 78)], [0, 35.1]], [[x, 0, Zs] for x in (-20, -8, 4)], sides=28),
              *[lathe(f"stoveRing{k}", "rust", [[4.05, y], [4.25, y], [4.25, y + .3], [4.05, y + .3]], [[x, 0, Zs] for x in (-20, -8, 4)], sides=28, caps=False) for k, y in enumerate((8, 16, 24, 30.7))], rod("stoveOut", "pipe", .8, [0, 13.0, Zs + 3.9], [0, 13.0, -27.5], 12, at=[[x, 0, 0] for x in (-20, -8, 4)]),
              rod("coldMain", "pipe", .8, [-27, 3.0, Zs - 7.5], [12, 3.0, Zs - 7.5], 14), rod("coldBranch", "pipe", .6, [0, 3.0, Zs - 7.5], [0, 3.0, Zs - 3.9], 12, at=[[x, 0, 0] for x in (-20, -8, 4)]), box("coldFoot", "concrete", [.8, 2.3, 1.4], [[x, 1.15, Zs - 7.5] for x in (-26, -14, -2, 10)]),
              box("stoveDeck", "deck", [34, .15, 3.0], [-8, 31.2, Zs + 4.9]), rod("stoveRail", "safety", .04, [-25, 32.3, Zs + 6.35], [9, 32.3, Zs + 6.35], 5), rod("stovePost", "safety", .04, [0, 31.2, Zs + 6.35], [0, 32.3, Zs + 6.35], 5, along={"n": 12, "from": [-25, 0, 0], "to": [9, 0, 0]}), rod("stoveDeckLeg", "frame", .25, [0, 0, Zs + 6.1], [0, 31.2, Zs + 6.1], 6, at=[[x, 0, 0] for x in (-24.5, -14, -2, 8.5)]),
              lathe("chimney", "brickC", [[0, 0], [3.2, 0], [1.9, 58], [2.2, 59], [2.2, 60], [1.5, 60], [0, 60]], [20, 0, Zs - 2], sides=24), rod("flue", "pipe", 1.1, [8, 1.3, Zs], [18, 1.3, Zs - 2], 12)]
    # the cast house: open sides over the cast floor, the iron runner in the sand, the roof with its louvred ridge, the torpedo ladle below
    x0, x1, hz = 9.6, 41.0, 13.0
    parts += [box("castFloor", "concrete", [x1 - x0 + .4, .8, 2 * hz], [(x0 + x1) / 2 + .2, F - .4, 0]), box("castPier", "concrete", [1.2, F - .7, 1.2], [[x, (F - .7) / 2, s * z] for x in (20, 30, 40) for z in (5, 12) for s in (-1, 1)]), box("sand", "sand", [22, .1, 9], [21, F + .04, 0]),
              box("runner", "iron", [22, .14, 1.0], [17.5, F + .1, 0]), box("runnerSide", "iron", [12, .14, .8], [18, F + .12, 3.2, 25, 0, 0]),
              box("castPost", "frame", [.6, 11, .6], [0, F + 5.5, hz - .3], along={"n": 5, "from": [x0 + 1, 0, 0], "to": [x1 - .4, 0, 0]}, mirror="z"), box("castEave", "frame", [x1 - x0, .8, .5], [(x0 + x1) / 2, F + 10.9, hz - .3], mirror="z"),
              loft("castRoof", "roof", [[x0 - .2, hz + 1, F + 11.2, F + 17.0, 1.6], [x1 + .8, hz + 1, F + 11.2, F + 17.0, 1.6]], .02, seg=1), loft("castRidge", "clad", [[x0 + 2, 2.4, F + 16.0, F + 19.5, 2.0], [x1 - 2, 2.4, F + 16.0, F + 19.5, 2.0]], .02, seg=1),
              box("castWall", "clad", [x1 - x0 - 1, 5.5, .2], [(x0 + x1) / 2, F + 8.2, hz - .2], mirror="z"), box("castRail", "safety", [x1 - x0 - 1, .08, .08], [[(x0 + x1) / 2, F + h, s * (hz - .1)] for h in (.6, 1.1) for s in (-1, 1)]), box("castEndRail", "safety", [.08, .08, 2 * hz - .6], [[x1 + .2, F + h, 0] for h in (.6, 1.1)]), box("castEndPost", "safety", [.08, 1.1, .08], [[x1 + .2, F + .55, z] for z in (-12.6, -6.3, 0, 6.3, 12.6)]),
              lathe("torpedo", "rust", [[0, -7], [.7, -7], [1.0, -5.5], [1.75, -3], [1.75, 3], [1.0, 5.5], [.7, 7], [0, 7]], [27, 2.9, 0, 0, 90, 0], sides=18), box("torpedoBogie", "frame", [1.9, 1.1, 2.6], [[27, 1.35, z] for z in (-7.4, 7.4)]), rod("torpedoWheel", "frame", .45, [26.1, .45, 0], [27.9, .45, 0], 12, at=[[0, 0, z] for z in (-8.2, -6.6, 6.6, 8.2)]), rod("torpedoNeck", "frame", .75, [27, 2.9, -7.6], [27, 2.9, -6.8], 10, mirror="z"), box("torpedoFrame", "frame", [1.7, 1.7, .6], [27, 2.4, 7.5], mirror="z"), box("torpedoRail", "steel", [.08, .1, 26], [[x, .05, 0] for x in (26.28, 27.72)])]
    return item("Blast furnace", "infrastructure",
        "a blast furnace of the coal and steel age, 64 m to the top of its bleeder pipes: the furnace's banded shaft in its square frame of decks and stairs; the skip bridge climbing from the stock house (-x) to the hopper on top; the bustle pipe and its tuyeres round the hearth; the four uptakes joining over the throat and the great downcomer to the dust catcher (+z); the three domed stoves that heat the blast, with their mains and chimney (-z); the cast house (+x), open under its roof, the iron's runner in the sand floor and the torpedo ladle waiting below",
        {"shell": {"pick": ["#6f4436", "#5f4a42", "#74503c"]}, "rust": "#7f3f28", "pipe": {"pick": ["#7a5142", "#6a5a52", "#80584a"]}, "frame": "#463c38", "deck": "#5d5854", "safety": "#c79a2a", "steel": "steel", "clad": "#8a6a58", "roof": "#57504b", "brick": "#8f4a36", "brickC": "#9a5a42", "concrete": "concrete", "sand": "#b89a6a", "iron": "#ff8a2a"},
        parts, era="1900-2030")


# ---- THE QUAY'S CRANE --------------------------------------------------------------------------------------------------
def container_crane():
    # A SHIP-TO-SHORE CONTAINER CRANE: it straddles the quay on rails 30 m apart (x -15, 15; the rails along z), its boom 52 m
    # out over the ship (+x); the trolley runs under the twin girder with the cab, the spreader hanging with a 40 ft box
    X, Zl, Yg = 15.0, 9.2, 42.0         # (the legs, the girder's underside)
    tip, hinge_, rear, apex = 67.0, 19.5, -34.0, 72.0
    M = "paint"
    parts = [  # (the bogies on their rails, the sill beams, the legs, the portal beam)
             rod("wheel", "steel", .42, [-.1, .42, 0], [.1, .42, 0], 14, at=[[s * X, 0, t * (Zl - .2) + d] for s in (-1, 1) for t in (-1, 1) for d in (-3.4, -2.3, -1.1, 0, 1.1, 2.3, 3.4)[::2]]),
             box("truck", "dark", [.7, .7, 3.4], [[s * X, .95, t * (Zl - .2) + d] for s in (-1, 1) for t in (-1, 1) for d in (-2.3, 2.3)]), box("equaliser", M, [.9, .8, 5.6], [[s * X, 1.65, t * (Zl - .2)] for s in (-1, 1) for t in (-1, 1)]),
             box("sill", M, [1.3, 1.9, 2 * Zl + 1.4], [[s * X, 2.95, 0] for s in (-1, 1)]), box("legSea", M, [1.9, Yg + 1.0, 1.5], [[X, 3.9 + (Yg + 1.0) / 2 - .05, t * Zl] for t in (-1, 1)]), box("legLand", M, [1.5, Yg + 1.0, 1.4], [[-X, 3.9 + (Yg + 1.0) / 2 - .05, t * Zl] for t in (-1, 1)]),
             box("portal", M, [2 * X - 1.6, 2.0, 1.3], [[0, 17.0, t * Zl] for t in (-1, 1)]), rod("portalBrace", M, .45, [-X + .5, 18.0, Zl], [X - .7, Yg - 1.0, Zl], 12, mirror="z"),
             box("headSea", M, [1.9, 2.2, 2 * Zl + 1.5], [X, Yg + 4.9, 0]), box("headLand", M, [1.5, 2.2, 2 * Zl + 1.4], [-X, Yg + 4.9, 0]), box("hanger", M, [1.0, 2.2, .7], [[s * X, Yg + 2.9, t * 3.2] for s in (-1, 1) for t in (-1, 1)]),
             # (the twin girder and the boom, the trolley's rails on them)
             box("girder", M, [hinge_ - rear, 2.2, .9], [(hinge_ + rear) / 2, Yg + 1.1, 3.2], mirror="z"), box("boom", M, [tip - hinge_ - .3, 2.0, .9], [(tip + hinge_) / 2 + .15, Yg + 1.0, 3.2], mirror="z"), rod("hinge", "dark", .7, [hinge_, Yg + 1.5, 2.6], [hinge_, Yg + 1.5, 3.8], 14, mirror="z"),
             box("crossTie", M, [.7, 1.1, 5.6], [[x, Yg + 1.3, 0] for x in (rear + .4, -24, 30, 43, 55, tip - .4)]), box("trolleyRail", "steel", [tip - rear - 1.2, .15, .15], [(tip + rear) / 2, Yg + .15, 2.68], mirror="z"),
             box("walk", "deck", [tip - rear - 2, .08, 1.0], [(tip + rear) / 2, Yg + .9, 4.2], mirror="z"), *handrail("walkRail", "safety", rear + 1, tip - 1, Yg + 2.0, 4.65, posts=34, post_h=1.1, r=.03, mirror="z"),
             # (the A-frame over the water-side legs, the forestays to the boom, the backstays)
             box("apexBeam", M, [1.4, 1.2, 7.2], [X - .5, apex, 0]), rod("aFront", M, .5, [X + .2, Yg + 5.8, Zl - 1.2], [X - .5, apex, 3.0], 12, mirror="z"), rod("aBack", M, .42, [-X, Yg + 5.8, Zl - 1.2], [X - .9, apex, 2.6], 12, mirror="z"), box("aTie", M, [.6, .8, 11.2], [X - .12, 58.5, 0]),
             *[rod(f"forestay{k}", M, .2, [X, apex, 2.9], [x, Yg + 1.9, 3.2], 8, mirror="z") for k, x in enumerate((41.0, 62.0))], rod("backstay", M, .2, [X - 1, apex, 2.3], [rear + 3, Yg + 2.1, 3.2], 8, mirror="z"), rod("light", "lamp-red", .25, [X - .5, apex + .6, 0], [X - .5, apex + 1.1, 0], 8),
             # (the machinery house, the trolley with the cab, the ropes, the spreader and its box)
             box("house", "house", [13, 4.6, 7.6], [-24, Yg + 4.55, 0]), box("houseRoof", "deck", [13.4, .2, 8.0], [-24, Yg + 6.95, 0]), box("houseDoor", "dark", [.06, 2, .9], [-17.47, Yg + 3.4, 2.4]), box("houseVent", "dark", [1.6, 1.0, .06], [[x, Yg + 5.2, s * 3.82] for x in (-28, -24, -20) for s in (-1, 1)]),
             box("trolley", "dark", [7.0, .7, 5.4], [40.6, Yg - .2, 0]), box("cabArm", "dark", [.5, 1.8, .5], [[43.6, Yg - 1.25, z] for z in (-.9, .9)]), box("cabSill", "house", [2.6, .9, 2.2], [43.9, Yg - 4.0, 0]), box("cabGlass", "glass", [2.4, 1.3, 2.0], [43.9, Yg - 2.95, 0]), box("cabRoof", "house", [2.7, .25, 2.3], [43.9, Yg - 2.15, 0]),
             rod("fall", "dark", .035, [0, 24.1, 0], [0, Yg - .5, 0], 4, at=[[40 + a * .9, 0, b * 2.4] for a in (-1, 1) for b in (-1, 1)]), box("headblock", "safety", [1.8, .7, 5.4], [40, 23.9, 0]), box("spreader", "safety", [1.0, .5, 12.0], [40, 23.35, 0]), box("spreaderEnd", "safety", [2.44, .4, .35], [[40, 23.35, s * 5.92] for s in (-1, 1)]), rod("twistlock", "steel", .09, [0, 22.95, 0], [0, 23.2, 0], 6, at=[[40 + a * 1.1, 0, b * 5.95] for a in (-1, 1) for b in (-1, 1)]),
             use("box", "modern/sea/container", [40, 22.98 - 2.591, 0, 90, 0, 0], {"load": 0}),
             # (the stair up the land-side leg, the cable reel, the rails under it all)
             *[box(f"flight{i}", "deck", [.9, .05, .3], [-X - 1.3, 0, Zl - 3.5], along={"n": 16, "from": [0, 4.2 + 4.2 * i, (-2.2 if i % 2 else 2.2)], "to": [0, 4.2 + 4.2 * (i + 1), (2.2 if i % 2 else -2.2)]}) for i in range(9)],
             *[sweep(f"flightString{i}{k}", M, [[-X - 1.3 + k * .47, 4.1 + 4.2 * i, Zl - 3.5 + (-2.2 if i % 2 else 2.2)], [-X - 1.3 + k * .47, 4.1 + 4.2 * (i + 1), Zl - 3.5 + (2.2 if i % 2 else -2.2)]], section=[.05, .25], seg=1) for i in range(9) for k in (-1, 1)],
             *[box(f"flightLanding{i}", "deck", [1.9, .08, 1.1], [-X - 1.3, 4.15 + 4.2 * i, Zl - 3.5 + (2.7 if i % 2 == 0 else -2.7)]) for i in range(10)], *[box(f"flightArm{i}", M, [.25, .25, 7.0], [-X - .5, 4.0 + 4.2 * i, Zl - 3.5]) for i in range(10)],
             lathe("reel", "safety", [[0, -.25], [1.7, -.25], [1.7, -.15], [.5, -.15], [.5, .15], [1.7, .15], [1.7, .25], [0, .25]], [-X + 1.15, 5.2, -4, 0, 0, 90], sides=22), box("reelFoot", M, [.8, 1.4, .8], [-X + .95, 4.4, -4]),
             box("quayRail", "steel", [.12, .12, 34], [[s * X, .0, 0] for s in (-1, 1)])]
    return item("Container crane", "machine",
        "a ship-to-shore container crane, 73 m to its apex: a steel portal straddling the quay on rails 30 m apart (along z), its trolley running under a twin box girder that reaches 52 m over the water (+x) and 19 m back over the stacking lanes; the boom hung on forestays from the A-frame, so that it can be raised about its hinge to let a ship berth; the machinery house on the girder's tail, the driver's glazed cab travelling with the trolley, the spreader with a 40 ft container on its four corners (items/modern/sea/container); the stair up the land-side leg, the power cable's reel",
        {"paint": {"pick": ["#2f6f9f", "#c9442f", "#d8d9d4", "#2f8f86"]}, "dark": "#34383b", "steel": "steel", "deck": "#8f979b", "safety": "paint-yellow", "house": "plastic-white", "glass": "glass", "lamp-red": "lamp-red"}, parts,
        markers=[{"role": "seat", "at": [43.9, Yg - 3.9, 0], "data": {"face": 0}}], era="1959-2030")


# ---- THE RADIO TELESCOPE -----------------------------------------------------------------------------------------------
def radio_telescope():
    # A RADIO TELESCOPE, its dish 32 m across: the alidade, two A-frames joined at the foot, turns on a ring of rail; between its
    # heads the dish tips from the zenith (tilt 0) to the horizon (1) about the elevation axis, the toothed arc and the
    # counterweight behind; the receiver cabin stands behind the middle, the sub-reflector on four legs before it
    R, f, Ye, Zb, Rt = 16.0, 12.4, 21.0, 8.6, 9.5      # (the dish, its focus, the axis's height and half its length, the rail's radius)
    y0 = Ye + 3.2                                        # (the dish's own pole over the axis, looking up)
    dish = lambda r: y0 + r * r / (4 * f)
    rs = [0, 2, 4, 6, 8, 10, 12, 14, R]
    under = lambda r: y0 - 2.0 + 3.6 * (r / R) ** 2 * (R / 16)     # (the back structure's lower chord, meeting the rim)
    ribs = [360 * i / 16 for i in range(16)]
    tipping = [lathe("dish", "white", [[max(r, .01), dish(r)] for r in rs] + [[r, dish(r) - .09] for r in rs[::-1]], [0, 0, 0], sides=48, caps=False, double=True),
               lathe("rim", "white", [[R - .05, dish(R) - .15], [R + .15, dish(R) - .1], [R + .15, dish(R) + .06], [R - .05, dish(R) + .02]], [0, 0, 0], sides=48, caps=False),
               *[rod(f"rib{i}{k}", "frame", .07, turn(a, under(a), t), turn(b, under(b), t), 5) for i, t in enumerate(ribs) for k, (a, b) in enumerate(((2.2, 7), (7, 11.5), (11.5, 15.6)))],
               *[rod(f"ribWeb{i}{k}", "frame", .05, turn(a, under(a), t), turn(b, dish(b) - .05, t), 4) for i, t in enumerate(ribs) for k, (a, b) in enumerate(((2.2, 4.6), (7, 4.6), (7, 9.2), (11.5, 9.2), (11.5, 13.6), (15.6, 13.6)))],
               *[ring(f"girth{k}", "frame", r, .06, [0, under(r), 0], sides=5, stations=32, smooth=False) for k, r in enumerate((7, 11.5, 15.6))],
               lathe("hub", "white", [[0, y0 - 2.6], [2.4, y0 - 2.6], [2.4, y0 + .05], [0, y0 + .05]], [0, 0, 0], sides=24), lathe("feed", "white", [[0, y0], [1.1, y0], [.8, y0 + 2.6], [.35, y0 + 3.4], [0, y0 + 3.4]], [0, 0, 0], sides=16),
               *[rod(f"quad{i}", "white", .13, turn(10.5, dish(10.5) - .05, t), turn(1.3, y0 + f - .5, t), 8) for i, t in enumerate((45, 135, 225, 315))], lathe("subreflector", "white", [[0, y0 + f - 1.1], [.8, y0 + f - 1.0], [1.5, y0 + f - .6], [1.5, y0 + f - .1], [.8, y0 + f + .7], [0, y0 + f + .7]], [0, 0, 0], sides=20),
               # (the axle and the cradle it carries the dish by, the toothed arc under it, the counterweights)
               rod("axle", "frame", .55, [0, Ye, -Zb - .5], [0, Ye, Zb + .5], 16), *[rod(f"cradle{i}{s}", "frame", .22, [0, Ye, s * z], turn(6.9, under(7), t), 8) for s in (-1, 1) for i, (z, t) in enumerate(((6.8, s * 45), (6.8, s * 135), (2.0, s * 22.5), (2.0, s * 157.5)))],
               rod("cradlePost", "frame", .3, [0, Ye, 0], [0, y0 - 2.4, 0], 10, at=[[1.4, 0, 1.4], [1.4, 0, -1.4], [-1.4, 0, 1.4], [-1.4, 0, -1.4]]), box("cradleBeam", "frame", [3.6, .5, 3.6], [0, Ye, 0]),
               plate("gear", "gear", [[7.2 * math.cos(rad(a)), 7.2 * math.sin(rad(a))] for a in range(-180, 1, 10)] + [[6.5 * math.cos(rad(a)), 6.5 * math.sin(rad(a))] for a in range(0, -181, -10)], .35, [0, Ye, 0]), *[rod(f"gearSpoke{a}", "frame", .14, [0, Ye, 0], [6.8 * math.cos(rad(a)), Ye + 6.8 * math.sin(rad(a)), 0], 6) for a in (0, -45, -90, -135, -180)],
               rod("gearStay", "frame", .16, [6.8, Ye, 0], [*turn(7, under(7), 0)[:2], 0], 6, mirror="x"), box("counterweight", "frame", [3.0, 1.1, 1.3], [0, Ye - 6.0, 1.0], mirror="z")]
    parts = [lathe("foundation", "concrete", [[Rt - 1.3, 0], [Rt + 1.3, 0], [Rt + 1.3, .7], [Rt - 1.3, .7]], [0, 0, 0], sides=48, caps=False), lathe("rail", "steel", [[Rt - .1, .7], [Rt + .1, .7], [Rt + .1, .86], [Rt - .1, .86]], [0, 0, 0], sides=64, caps=False),
             lathe("pintle", "concrete", [[0, 0], [1.8, 0], [1.8, 1.5], [0, 1.5]], [0, 0, 0], sides=20), lathe("bearing", "steel", [[0, 1.5], [1.2, 1.5], [1.2, 2.1], [0, 2.1]], [0, 0, 0], sides=20)]
    k = Rt * math.sqrt(.5)                               # (the four corners, over the rail)
    parts += [box("bogie", "dark", [2.6, .7, .9], [[x * k, 1.65, z * k, -math.degrees(math.atan2(z * k, x * k)) + 90, 0, 0] for x in (-1, 1) for z in (-1, 1)]), *[rod(f"wheel{i}", "steel", .5, [(Rt - .16) * math.cos(rad(a)), 1.36, (Rt - .16) * math.sin(rad(a))], [(Rt + .16) * math.cos(rad(a)), 1.36, (Rt + .16) * math.sin(rad(a))], 14) for i, a in enumerate(q + d for q in (45, 135, 225, 315) for d in (-5, 5))],
              box("baseX", "white", [2 * k + 1.2, 1.1, .9], [0, 2.5, k], mirror="z"), box("baseZ", "white", [.9, 1.1, 2 * k - .9], [k, 2.5, 0], mirror="x"), rod("baseDiagonal", "white", .3, [k, 2.4, k], [-k, 2.4, -k], 8, mirror="x"),
              rod("leg", "white", .5, [k, 2.8, k], [.7, Ye - .8, Zb], 12, at=[0, 0, 0], mirror="x"), rod("legN", "white", .5, [k, 2.8, -k], [.7, Ye - .8, -Zb], 12, mirror="x"), *[rod(f"legTie{i}", "white", .2, [-(k - (k - .7) * t), 2.8 + (Ye - 3.6) * t, k + (Zb - k) * t], [k - (k - .7) * t, 2.8 + (Ye - 3.6) * t, k + (Zb - k) * t], 8, mirror="z") for i, t in enumerate((.35, .68))],
              *[rod(f"legBrace{i}{s}", "white", .14, [s * (k - (k - .7) * a), 2.8 + (Ye - 3.6) * a, k + (Zb - k) * a], [-s * (k - (k - .7) * b), 2.8 + (Ye - 3.6) * b, k + (Zb - k) * b], 6, mirror="z") for i, (a, b) in enumerate(((0, .35), (.35, .68))) for s in (-1, 1)],
              box("head", "white", [2.6, 1.9, 1.5], [0, Ye, Zb], mirror="z"), box("driveHouse", "white", [3.2, 2.6, 4.2], [0, 4.3, 0]), box("driveFoot", "white", [3.6, .3, 2 * k - .8], [0, 2.9, 0]), box("driveDoor", "dark", [.06, 1.9, .9], [1.62, 4.1, 1.0]), rod("pinion", "gear", .5, [0, Ye - 7.7, -.35], [0, Ye - 7.7, .35], 12), rod("pinionStand", "white", .3, [0, 5.5, .6], [0, Ye - 7.7, .45], 8, mirror="z"),
              rod("accessLadder", "safety", .05, [k + .1, 2.9, k + .55], [.9, Ye - 1.0, Zb + .65], 6, at=[[0, 0, 0], [.45, 0, 0]]), *runs("accessRung", [rod("", "safety", .025, [k + .1 + (.8 - k) * t, 2.9 + (Ye - 3.9) * t, k + .55 + (Zb + .1 - k) * t], [k + .55 + (.8 - k) * t, 2.9 + (Ye - 3.9) * t, k + .55 + (Zb + .1 - k) * t], 4) for t in [(i + .5) / 50 for i in range(50)]]),
              hinge("tip", [0, Ye, 0], tipping, axis=(0, 0, 1), max_=-88, by="tilt")]
    return item("Radio telescope", "infrastructure",
        "a fully steerable radio telescope, its white dish 32 m across: the alidade of two A-frames turns on a ring of rail on four bogies, the dish tips between their heads about the elevation axis, driven by the toothed arc beneath it; behind the reflector its web of ribs and the receiver cabin, before it the feed cone and the sub-reflector on four legs at the focus. `tilt` 0 the zenith, 1 the horizon at +x. Some 40 m high when it looks straight up",
        {"white": "paint-white", "frame": "#c9cdd0", "gear": "#6f777b", "steel": "steel", "dark": "#3a3f43", "concrete": "concrete", "deck": "#8f979b", "safety": "paint-yellow"}, parts, params={"tilt": .5}, era="1957-2030")


# ---- THE HAUL TRUCK ----------------------------------------------------------------------------------------------------
def haul_truck():
    # A MINE'S HAUL TRUCK of the 100-ton class, 10.6 x 5.8 m, 5.5 high: six wheels as tall as its bonnet, the cab on the left over the front
    # wheel, the tray running out over the cab; it goes toward +x
    R, xf, xr = 1.35, 2.95, -2.35
    tyre = lambda w: [[.72, -w / 2], [R - .12, -w / 2], [R, -w / 2 + .12], [R, w / 2 - .12], [R - .12, w / 2], [.72, w / 2], [.72, -w / 2]]
    wheel = lambda id_, x, z, w: [lathe(id_, "tyre", tyre(w), [x, R, z, 0, 90, 0], sides=28, caps=False, mirror="z"), lathe(id_ + "Rim", "yellow", [[0, -w / 2 + .1], [.75, -w / 2 + .1], [.75, w / 2 - .1], [.34, w / 2 - .16], [.3, w / 2 + .02], [0, w / 2 + .02]], [x, R, z, 0, 90, 0], sides=18, mirror="z")]
    tray = [[2.0, 3.0], [-4.3, 2.35], [-5.3, 3.35], [-5.3, 3.55], [-4.35, 2.6], [1.95, 3.2], [2.15, 5.22], [5.2, 5.4], [5.2, 5.25], [2.3, 5.05]]   # (floor, headboard and the canopy over the cab, seen from the side)
    side = [[2.0, 3.0], [-4.3, 2.35], [-5.3, 3.35], [-5.3, 3.75], [-4.9, 4.35], [2.25, 5.05]]
    parts = [*wheel("front", xf, 2.3, .95), *wheel("rearOut", xr, 2.45, .85), *wheel("rearIn", xr, 1.5, .85), rod("rearAxle", "frame", .42, [xr, R, -1.1], [xr, R, 1.1], 14), rod("frontAxle", "frame", .2, [xf, R, -1.9], [xf, R, 1.9], 12),
             box("chassis", "frame", [8.6, .6, .35], [-.2, 1.95, .75], mirror="z"), box("chassisTie", "frame", [.4, .5, 1.3], [[x, 1.9, 0] for x in (-3.6, -.6, 1.2)]), box("axleHanger", "frame", [.6, .9, .4], [xr, 1.6, .75], mirror="z"), rod("strut", "steel", .16, [xf, R, 1.25], [xf, 2.95, 1.1], 10, mirror="z"),
             box("engine", "yellow", [2.3, 1.5, 2.0], [3.5, 2.35, 0]), box("grille", "trim", [.08, 1.25, 1.7], [4.67, 2.4, 0]), box("bumper", "yellow", [.45, .5, 5.0], [4.95, 1.45, 0]), box("bumperArm", "frame", [.9, .35, .3], [4.35, 1.6, .8], mirror="z"),
             box("deck", "yellow", [2.5, .12, 5.7], [3.6, 3.15, 0]), box("deckLeg", "yellow", [.2, 1.6, .2], [4.7, 2.35, 2.55], mirror="z"), box("mudguard", "yellow", [.12, .9, 1.3], [2.3, 2.75, 2.1], mirror="z"),
             box("cab", "yellow", [1.7, .75, 1.7], [3.5, 3.55, -1.75]), box("cabGlass", "glass", [1.66, .8, 1.66], [3.5, 4.3, -1.75]), box("cabPost", "yellow", [.1, .84, .1], [[3.5 + a * .81, 4.3, -1.75 + b * .81] for a in (-1, 1) for b in (-1, 1)]), box("cabRoof", "yellow", [1.9, .14, 1.9], [3.5, 4.76, -1.75]),
             box("airBox", "trim", [1.0, .8, .9], [3.4, 3.58, 1.5]), sphere("headlamp", "lamp", .13, [5.17, 1.5, 1.9], sides=8, mirror="z"), rod("rail", "steel", .025, [4.8, 0, -1.8], [4.8, 0, 2.8], 5, at=[[0, 4.2, 0], [0, 3.7, 0]]), rod("railPost", "steel", .025, [4.8, 3.2, 0], [4.8, 4.2, 0], 5, at=[[0, 0, z] for z in (-1.8, -.3, 1.2, 2.8)]), rod("ladder", "steel", .035, [5.05, .55, -2.2], [4.9, 3.2, -2.2], 6, at=[[0, 0, 0], [0, 0, .55]]), box("rung", "steel", [.05, .05, .55], [0, 0, -1.925], along={"n": 9, "from": [5.04, .75, 0], "to": [4.91, 3.0, 0]}),
             plate("tray", "yellow", tray, 5.5, [0, 0, 0]), plate("traySide", "yellow", side, .14, [0, 0, 2.68], mirror="z"), *[sweep(f"trayRib{k}", "yellow", [[x, y0 + .05, 2.79], [x + .1, y1 - .08, 2.79]], section=[.18, .16], seg=1, mirror="z") for k, (x, y0, y1) in enumerate(((-3.2, 2.5, 4.52), (-1.2, 2.72, 4.7), (.8, 2.92, 4.9)))],
             rod("hoist", "steel", .17, [.6, 1.95, 1.1], [-.9, 2.75, 1.1], 10, mirror="z"), rod("trayHinge", "steel", .14, [-3.75, 2.35, -1.2], [-3.75, 2.35, 1.2], 10), box("hingeLug", "frame", [.4, .5, .3], [-3.75, 2.25, .75], mirror="z"),
             loft("load", "ore", [[-4.5, 1.6, 2.7, 3.1, .5], [-3.4, 2.55, 2.55, 4.3, .9], [-.8, 2.58, 2.8, 5.5, .7], [1.2, 2.58, 3.0, 4.9, .8], [2.05, 2.5, 3.1, 4.2, 1.2]], .1, seg=2, when="load")]
    return item("Mine haul truck", "vehicle",
        "a haul truck of an open-pit mine, of the 100-ton class, 10.6 m long, 5.8 m wide and 5.5 high: six wheels of 2.7 m, the rear ones in pairs, the cab on the left over its wheel with the ladder up to it, the tray of thick ribbed plate whose lip reaches out over the cab, the two hoists that tip it; `load` 1 heaped with ore. It goes toward +x",
        {"yellow": "#d9a21f", "frame": "#3a3c3f", "trim": "#26282a", "tyre": "#1e1f20", "steel": "steel", "glass": "window-glass", "lamp": "lamp", "ore": {"pattern": "stone/rubble", "palette": ["#5f7468", "#4e6257", "#739081", "#3a4b43"]}},
        parts, params={"load": 1}, markers=[{"role": "seat", "at": [3.3, 3.75, -1.9], "data": {"face": 0}}], era="1965-2030")


# ---- THE OIL PLATFORM --------------------------------------------------------------------------------------------------
def oil_platform():
    # A FIXED OIL PLATFORM: the steel jacket piled to the seabed, the water SEA up it; on it the cellar deck and the main deck, the
    # derrick over the wells (+x), the flare boom beyond, the living quarters with the helideck as far from both as can be (-x)
    SEA, top = 45.0, 62.0; C, M = top + 1.2, top + 9.2; X, Z = 32.0, 18.0
    lx, lz = (-24.0, -8.0, 8.0, 24.0), 13.0; grow = lambda y: 1 + .42 * (top - y) / top
    leg = lambda i, s, y: [lx[i] * grow(y), y, s * lz * (1 + .55 * (top - y) / top)]
    L = (1.5, 17.0, 33.0, 49.0, top)
    parts = [*[rod(f"leg{i}", "jacket", .95, leg(i, 1, 0), leg(i, 1, SEA + 4), 14, mirror="z") for i in range(4)], *[rod(f"legTop{i}", "yellow", .95, leg(i, 1, SEA + 4), leg(i, 1, top + .2), 14, mirror="z") for i in range(4)], *[lathe(f"pile{i}", "jacket", [[0, 0], [1.9, 0], [1.9, 7], [0, 7]], leg(i, 1, 0), sides=12, mirror="z") for i in (0, 3)]]
    for k, y in enumerate(L[:-1]):
        m = "yellow" if y > SEA else "jacket"; b = L[k + 1]
        parts += [rod(f"ring{k}", m, .42, leg(0, 1, y), leg(3, 1, y), 10, mirror="z"), *[rod(f"cross{k}{i}", m, .42, leg(i, -1, y), leg(i, 1, y), 10) for i in range(4)],
                  *[rod(f"brace{k}{i}", m, .4, leg(i + (k + i) % 2, 1, y), leg(i + 1 - (k + i) % 2, 1, b), 10, mirror="z") for i in range(3)], *[rod(f"endBrace{k}{i}", m, .4, leg(i, 1 if k % 2 else -1, y), leg(i, -1 if k % 2 else 1, b), 10) for i in (0, 3)]]
    parts += [rod("conductor", "jacket", .38, [0, 0, 0], [0, C, 0], 10, at=[[x, 0, z] for x in (11, 13.5, 16, 18.5) for z in (-2.5, 0, 2.5)]), *[box(f"guide{k}", "jacket", [9.5, .5, 7], [14.75, y, 0]) for k, y in enumerate(L[1:4])], rod("guideArm", "jacket", .35, [0, 0, -14.5], [0, 0, 14.5], 8, at=[[x, y, 0] for x in (11, 18.5) for y in L[2:4]]), rod("riser", "yellow", .3, [-4, 0, lz * 1.5 - .5], [-4, C, lz - .2], 10, at=[[0, 0, 0], [1.5, 0, 0]]),
              # (the boat landing and the stairs down to it)
              box("landing", "grating", [12, .25, 3.5], [0, SEA + 2.5, 19.0]), rod("landingArm", "yellow", .25, [0, SEA + 2.3, 14.5], [0, SEA + 2.3, 20.5], 8, at=[[x, 0, 0] for x in (-5.5, 5.5)]), rod("fender", "yellow", .35, [0, SEA - 3, 20.9], [0, SEA + 4, 20.9], 10, at=[[x, 0, 0] for x in (-5, -2.5, 0, 2.5, 5)])]
    a, b = [4.5, SEA + 2.6], [-22.0, C]; n = 62
    parts += [box("landingStep", "grating", [.44, .05, 1.1], [0, 0, 19.2], along={"n": n, "from": [a[0], a[1] + .27, 0], "to": [b[0], b[1], 0]}), *[sweep(f"landingString{k}", "yellow", [[*a, 19.2 + s * .6], [*b, 19.2 + s * .6]], section=[.08, .35], seg=1) for k, s in enumerate((-1, 1))], *[rod(f"landingRail{k}", "yellow", .035, [a[0], a[1] + 1.1, 19.2 + s * .6], [b[0], b[1] + 1.1, 19.2 + s * .6], 5) for k, s in enumerate((-1, 1))], box("landingHead", "grating", [2.6, .2, 2.6], [-23.2, C - .1, 18.9])]
    # the decks and what fills the storey between them
    parts += [box("cellarDeck", "deck", [2 * X, .5, 2 * Z], [0, C - .25, 0]), box("cellarBeam", "yellow", [2 * X, 1.0, .6], [0, C - .9, lz], mirror="z"), box("mainDeck", "deck", [2 * X, .5, 2 * Z], [0, M - .25, 0]), box("mainBeam", "yellow", [2 * X, .9, .5], [[0, M - .95, z] for z in (-Z + .4, 0, Z - .4)]), box("deckPost", "yellow", [.7, M - C, .7], [[x, (M + C) / 2 - .25, s * (Z - .5)] for x in (-31, -18.5, -6, 6, 18.5, 31) for s in (-1, 1)]), *[rod(f"deckBrace{i}{k}", "yellow", .22, [x + (0 if k else 12.5), C, Z - .5], [x + (12.5 if k else 0), M - 1, Z - .5], 8, mirror="z") for i, x in enumerate((-31, 18.5)) for k in (0, 1)],
              *deck_rail("cellarRail", "yellow", X, Z, C), *deck_rail("mainRail", "yellow", X, Z, M), box("module", "clad", [11, 6.2, 22], [[-22, C + 3.1, 0], [-9, C + 3.1, 0]]), box("moduleDoor", "red", [.08, 2.2, 1.2], [[-16.46, C + 1.1, 4], [-3.46, C + 1.1, 4]]),
              *[lathe(f"separator{k}", "silver", [[0, -5], [1.0, -4.8], [1.5, -4.2], [1.5, 4.2], [1.0, 4.8], [0, 5]], [26, C + 2.4, z, 0, 90, 0], sides=18) for k, z in enumerate((-9, 6))], box("separatorFoot", "yellow", [2.4, 1.3, .5], [[26, C + .65, z + d] for z in (-9, 6) for d in (-3, 3)]), rod("header", "silver", .3, [-2, C + 5.6, 0], [30, C + 5.6, 0], 10, at=[[0, 0, z] for z in (-13, -11.8, 11.8, 13)]), box("headerHanger", "yellow", [.2, 2.6, 3.0], [[x, C + 6.5, s * 12.4] for x in (4, 14, 24) for s in (-1, 1)]), lathe("tree", "red", [[0, 0], [.35, 0], [.35, 1.0], [.5, 1.1], [.5, 1.5], [.2, 1.6], [.2, 2.4], [0, 2.4]], [[x, C, z] for x in (11, 13.5, 16, 18.5) for z in (-2.5, 0, 2.5)], sides=8)]
    # the derrick over the wells
    dx, D0, D1 = 14.75, M + 8.0, M + 56.0; half = lambda y: (5.6 - 4.2 * (y - D0) / (D1 - D0),) * 2; lev = [D0 + (D1 - D0) * t for t in (0, .16, .31, .45, .58, .7, .81, .91, 1)]
    for i, (y0, y1) in enumerate(zip(lev, lev[1:])):
        h0, h1 = half(y0)[0], half(y1)[0]; q0, q1 = [[a * h0, b * h0] for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))], [[a * h1, b * h1] for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        for k in range(4):
            j = (k + 1) % 4; P = lambda q, y: [dx + q[0], y, q[1]]
            parts += [rod(f"dLeg{i}{k}", "derrick", .2, P(q0[k], y0), P(q1[k], y1), 6), rod(f"dRing{i}{k}", "derrick", .11, P(q1[k], y1), P(q1[j], y1), 5), rod(f"dXa{i}{k}", "derrick", .09, P(q0[k], y0), P(q1[j], y1), 5), rod(f"dXb{i}{k}", "derrick", .09, P(q0[j], y0), P(q1[k], y1), 5)]
    parts += [box("substructure", "yellow", [.9, 7.5, .9], [[dx + a * 5.6, M + 3.75, b * 5.6] for a in (-1, 1) for b in (-1, 1)]), box("drillFloor", "deck", [14, .5, 14], [dx, D0 - .25, 0]), rod("floorRail", "yellow", .04, [dx - 6.9, D0 + 1.1, 6.9], [dx + 6.9, D0 + 1.1, 6.9], 5, mirror="z"), rod("floorPost", "yellow", .04, [0, D0, 6.9], [0, D0 + 1.1, 6.9], 5, along={"n": 8, "from": [dx - 6.9, 0, 0], "to": [dx + 6.9, 0, 0]}, mirror="z"), box("crown", "derrick", [3.4, 1.4, 3.4], [dx, D1 + .6, 0]),
              box("doghouse", "clad", [3.0, 3.0, 5.0], [dx - 5.2, D0 + 1.5, 0]), rod("drillString", "steel", .12, [dx, C + 2, 0], [dx, D1, 0], 8), box("block", "red", [1.0, 2.4, 1.0], [dx, D0 + 24, 0]), rod("pipeRack", "steel", .12, [0, M + .6, 0], [11, M + .6, 0], 6, at=[[-4, 0, -6 + .32 * k] for k in range(12)]), box("pipeRackFoot", "yellow", [.4, .5, 4.4], [[-3, M + .25, -4.2], [6, M + .25, -4.2]]), box("container", "orange", [6, 2.6, 2.4], [[24.5, M + 1.3, -12], [24.5, M + 1.3, -9]]), box("mudHouse", "clad", [9, 5, 7], [26.5, M + 2.5, 12])]
    # the living quarters, the helideck over them, the lifeboats under their davits
    hx, H = -34.0, M + 17.5
    parts += [box("quarters", "white", [14, 15.5, 26], [-23, M + 7.75, 0]), *[box(f"cabinWindow{k}", "glass", [.06, 1.0, 1.1], [[-30.0, M + 2.0 + 3.05 * k, z] for z in range(-11, 12, 2)] + [[-16.0, M + 2.0 + 3.05 * k, z] for z in range(-11, 12, 2)]) for k in range(5)], box("quartersBand", "red", [14.1, .35, 26.1], [[-23, M + 3.4 + 6.1 * k, 0] for k in (0, 1)]), box("quartersDoor", "red", [.08, 2.2, 1.2], [-15.97, M + 1.1, 0]),
              lathe("helideck", "heli", [[0, H - .5], [11.5, H - .5], [11.5, H], [0, H]], [hx + 4, 0, 0, 22.5, 0, 0], sides=8, faceted=True), lathe("heliNet", "silver", [[11.5, H - .45], [13.2, H - .1], [13.2, H - .18], [11.5, H - .53]], [hx + 4, 0, 0, 22.5, 0, 0], sides=8, caps=False), lathe("heliRing", "yellow", [[6.0, H], [6.0, H + .02], [5.2, H + .02], [5.2, H]], [hx + 4, 0, 0], sides=36, caps=False), box("heliH", "white", [3.4, .02, .5], [hx + 4, H + .01, 1.1], mirror="z"), box("heliHBar", "white", [.5, .02, 1.7], [hx + 4, H + .01, 0]), rod("heliLeg", "yellow", .25, [0, M + 15.4, 8], [0, H - .4, 8], 8, at=[[x, 0, 0] for x in (-28, -20)], mirror="z"), rod("heliStay", "yellow", .22, [-29.9, M + 9, 6], [-37.5, H - .5, 6], 8, mirror="z"), box("heliStair", "grating", [.34, .25, 1.2], [0, 0, 0], along={"n": 8, "from": [-17.3, M + 15.6, 0], "to": [-19.6, H - .25, 0]})]
    for k, s in enumerate((-1, 1)):
        for j, x in enumerate((-27, -18)): parts += [loft(f"lifeboat{k}{j}", "orange", [[x - 3.9, .3, M - 4.6, M - 2.9, .25], [x - 2.8, 1.2, M - 5.3, M - 2.3, .8], [x + 2.4, 1.25, M - 5.3, M - 2.2, .85], [x + 3.9, .3, M - 4.4, M - 2.9, .25]], .5, at=[0, 0, s * 20.0]), sweep(f"davit{k}{j}", "yellow", [[x - 2.2, M - .3, s * 17.5], [x - 2.2, M + .9, s * 18.6], [x - 2.2, M + .6, s * 20]], .16, sides=6, seg=3, at=[[0, 0, 0], [4.4, 0, 0]]), rod(f"fall{k}{j}", "steel", .04, [x - 2.2, M + .6, s * 20], [x - 2.2, M - 2.5, s * 20], 4, at=[[0, 0, 0], [4.4, 0, 0]])]
    # two pedestal cranes with lattice jibs
    for k, (x, s, yaw) in enumerate(((1, 1, 20), (3, -1, 160))):
        z = s * 15.5; jib = 34.0; t = rad(38); P = lambda d, u=0.0, w=0.0: [1.2 + d * math.cos(t) - u * math.sin(t), M + 12.5 + d * math.sin(t) + u * math.cos(t), w]; at = [x, 0, z, yaw, 0, 0]; w = lambda d: .9 * (1 - .75 * d / jib); m = 12
        parts += [lathe(f"pedestal{k}", "yellow", [[0, M], [1.5, M], [1.5, M + 10], [2.0, M + 10.4], [2.0, M + 11], [0, M + 11]], at, sides=18), box(f"craneHouse{k}", "yellow", [5.6, 3.2, 3.4], [x - .8 * math.cos(rad(yaw)), M + 12.6, z + .8 * math.sin(rad(yaw)), yaw, 0, 0]), *[rod(f"jib{k}{i}", "yellow", .11, P(0, u, v * .9), P(jib, u * .3, v * .22), 6, at=at) for i, (u, v) in enumerate(((-.7, -1), (-.7, 1), (.7, -1), (.7, 1)))],
                  *[rod(f"jibWeb{k}{i}{v}", "yellow", .06, P(jib * i / m, (-.7 if i % 2 else .7) * (1 - .7 * i / m), v * w(jib * i / m)), P(jib * (i + 1) / m, (.7 if i % 2 else -.7) * (1 - .7 * (i + 1) / m), v * w(jib * (i + 1) / m)), 4, at=at) for i in range(m) for v in (-1, 1)], rod(f"aFrame{k}", "yellow", .16, [-2.4, M + 14, 1.1], [-1.4, M + 20, .5], 6, at=[at], ) , rod(f"aFrameB{k}", "yellow", .16, [-2.4, M + 14, -1.1], [-1.4, M + 20, -.5], 6, at=[at]), rod(f"aFrameC{k}", "yellow", .16, [-1.4, M + 20, -.6], [-1.4, M + 20, .6], 6, at=[at]), rod(f"pendant{k}", "steel", .05, [-1.4, M + 20, 0], P(jib, .2), 4, at=[at]), rod(f"hoist{k}", "steel", .04, P(jib), [P(jib)[0], M + 14, 0], 4, at=[at]), box(f"hook{k}", "red", [.5, .9, .5], [x + P(jib)[0] * math.cos(rad(yaw)), M + 13.6, z - P(jib)[0] * math.sin(rad(yaw))])]
    # the flare boom, a lattice of three chords, and its flame
    F = lambda d, v, w: [X - .5 + d * math.cos(rad(40)) - v * math.sin(rad(40)), M - .8 + d * math.sin(rad(40)) + v * math.cos(rad(40)), w]; L_, m = 46.0, 11; s_ = lambda d: 1 - .6 * d / L_
    parts += [rod("boomLow", "yellow", .2, F(0, 0, 1.7), F(L_, 0, .7), 8, mirror="z"), rod("boomTop", "yellow", .2, F(0, 2.6, 0), F(L_, 1.0, 0), 8), rod("boomFoot", "yellow", .2, F(0, 2.6, 0), [X - 6, M, 0], 8), *[rod(f"boomWeb{i}", "yellow", .1, F(L_ * i / m, 0, 1.7 * s_(L_ * i / m)), F(L_ * (i + .5) / m, 2.6 * s_(L_ * (i + .5) / m), 0), 5, mirror="z") for i in range(m)], *[rod(f"boomWebB{i}", "yellow", .1, F(L_ * (i + .5) / m, 2.6 * s_(L_ * (i + .5) / m), 0), F(L_ * (i + 1) / m, 0, 1.7 * s_(L_ * (i + 1) / m)), 5, mirror="z") for i in range(m)], *[rod(f"boomTie{i}", "yellow", .1, F(L_ * i / m, 0, -1.7 * s_(L_ * i / m)), F(L_ * i / m, 0, 1.7 * s_(L_ * i / m)), 5) for i in range(m + 1)],
              rod("flarePipe", "silver", .28, F(-1.0, .35, 0), F(L_ + 1.5, .35, 0), 10), rod("flareTip", "jacket", .5, F(L_ + 1, .35, 0), F(L_ + 3.5, .35, 0), 12)]
    f = F(L_ + 3.3, .35, 0); parts += [lathe("flame", "flame", [[0, 0], [.6, .2], [1.3, 2.0], [1.1, 4.0], [.5, 6.5], [0, 8.5]], [*f, 0, 0, -28], sides=12, when="flare")]
    return item("Oil platform", "infrastructure",
        f"a fixed oil platform of the kind set in the North Sea since the 1970s, its foot on the seabed and the water {SEA:.0f} m up it: the steel jacket, eight legs braced and piled into the bed, yellow where the waves reach; the cellar deck with the wellheads in three rows, the separators and the modules, the main deck 26 m over the sea; the derrick 48 m high on its floor over the wells, the pipe rack, two lattice cranes; at the other end, as far as can be from wells and flare, the white living quarters with the helideck on their roof and four orange lifeboats in their davits; the flare boom reaching 35 m out (+x), `flare` 1 burning; the stair to the boat landing",
        {"jacket": "#5b5147", "yellow": "#dba524", "deck": "#6f7a74", "grating": "#8f979b", "clad": "#8f9da3", "silver": "#b9bfc2", "red": "#b23a2c", "orange": "#e0641c", "derrick": "#c9ccc9", "steel": "steel", "white": "paint-white", "glass": "window-glass", "heli": "#3f6b4c", "flame": "lamp-amber"},
        parts, params={"flare": 1}, markers=[{"role": "waterline", "at": [0, SEA, 0], "data": {"draught": SEA}}], era="1970-2030", region="the North Sea and other shallow seas")


# ---- THE PIPELINE ------------------------------------------------------------------------------------------------------
def pipeline():
    # A PIPELINE ABOVE GROUND, one stretch of TWO supports: the insulated pipe rests in shoes that slide on the crossbeams
    T, r, y, zp = 36.0, .61, 2.75, 1.75
    beam = y - r - .32; xs = [-T / 4, T / 4]
    parts = [rod("pipe", "jacket", r, [-T / 2, y, 0], [T / 2, y, 0], 24), lathe("band", "band", [[r - .01, -.05], [r + .025, -.05], [r + .025, .05], [r - .01, .05]], [[-T / 2 + 3 + 6 * k, y, 0, 0, 0, -90] for k in range(6)], sides=24, caps=False),
             rod("pile", "steel", .23, [0, 0, 0], [0, beam + .25, 0], 14, at=[[x, 0, s * zp] for x in xs for s in (-1, 1)]), lathe("collar", "earth", [[0, 0], [.75, 0], [.5, .12], [0, .14]], [[x, 0, s * zp] for x in xs for s in (-1, 1)], sides=12),
             box("beam", "steel", [.36, .36, 2 * zp], [[x, beam - .18, 0] for x in xs]), box("beamPlate", "steel", [.9, .04, 2 * zp - .5], [[x, beam + .02, 0] for x in xs]), box("slide", "dark", [1.3, .06, .5], [[x, beam + .07, 0] for x in xs]), box("shoe", "steel", [1.1, .32, .42], [[x, beam + .24, 0] for x in xs]), lathe("clamp", "steel", [[r - .01, -.16], [r + .05, -.16], [r + .05, .16], [r - .01, .16]], [[x + d, y, 0, 0, 0, -90] for x in xs for d in (-.38, .38)], sides=24, caps=False), box("bumper", "dark", [.5, .45, .14], [[x, beam + .22, s * 1.2] for x in xs for s in (-1, 1)]),
             # (the heat pipes that keep the frozen ground frozen: two out of every post, finned at the top)
             rod("heatPipe", "steel", .04, [0, beam + .2, 0], [0, beam + 2.1, 0], 6, at=[[x, 0, s * zp + d] for x in xs for s in (-1, 1) for d in (-.11, .11)]), lathe("fins", "silver", [q for k in range(9) for q in ([.045, .13 * k], [.1, .13 * k + .02], [.1, .13 * k + .06], [.045, .13 * k + .08])], [[x, beam + .95, s * zp + d] for x in xs for s in (-1, 1) for d in (-.11, .11)], sides=8),
             # a shut-off valve in the run: flanges, body, bonnet, motor, the platform one works it from
             lathe("valveBody", "green", [[0, -1.3], [.95, -1.3], [.95, -1.12], [.68, -1.12], [.78, -.55], [.95, 0], [.78, .55], [.68, 1.12], [.95, 1.12], [.95, 1.3], [0, 1.3]], [0, y, 0, 0, 0, -90], sides=24, when="valve"), lathe("bonnet", "green", [[0, .5], [.5, .5], [.5, 1.3], [.7, 1.3], [.7, 1.45], [.32, 1.5], [.32, 2.5], [0, 2.5]], [0, y, 0], sides=18, when="valve"), box("motor", "silver", [.6, .6, .9], [0, y + 2.7, 0], when="valve"), rod("stem", "steel", .07, [0, y + 2.9, 0], [0, y + 4.1, 0], 8, when="valve"),
             box("valveFoot", "concrete", [1.5, y - .88, 1.0], [0, (y - .88) / 2, 0], when="valve"), box("valveDeck", "steel", [2.4, .08, 1.3], [0, y + .3, 1.75], when="valve"), rod("valveLeg", "steel", .06, [0, 0, 0], [0, y + 1.35, 0], 6, at=[[a * 1.15, 0, z] for a in (-1, 1) for z in (1.16, 2.34)], when="valve"), rod("valveRail", "steel", .03, [-1.15, y + 1.35, 2.34], [1.15, y + 1.35, 2.34], 5, at=[[0, 0, 0], [0, -.5, 0]], when="valve"), box("valveStep", "steel", [.3, .05, .8], [0, 0, 1.75], along={"n": 13, "from": [-4.6, .23, 0], "to": [-1.35, y + .3, 0]}, when="valve"), *[sweep(f"valveString{k}", "steel", [[-4.75, 0, 1.75 + s * .42], [-1.2, y + .25, 1.75 + s * .42]], section=[.05, .22], seg=1, when="valve") for k, s in enumerate((-1, 1))]]
    return item("Pipeline", "infrastructure",
        "a stretch of oil pipeline carried over the ground, 36 m (TILE 36 m: ports at x +-18, the pipe along x, its middle 2.75 m up), as laid across the frozen ground of Alaska in 1975-77: the pipe of 1.2 m in its jacket of bright metal over the insulation, every 18 m a support of two posts and a crossbeam, on which the pipe's shoe may slide as it grows and shrinks with the heat; the finned heat pipes on the posts, which draw the warmth out of the ground so that it stays frozen; `valve` 1 a shut-off valve with its working platform",
        {"jacket": "#b4babd", "band": "#8e9699", "steel": "#7b746a", "silver": "#c6cbcd", "dark": "#2b2d2f", "earth": "#7d6c55", "green": "#3f7a58", "concrete": "concrete"}, parts, params={"valve": 0}, era="1975-2030")


# ---- THE LAUNCH PAD ----------------------------------------------------------------------------------------------------
def launch_pad():
    # A PAD FOR A MOON ROCKET (that of 1967-72 in Florida): the hardstand H over the ground with the flame trench through it along x, the
    # mobile launcher on six pedestals over the trench, its tower at +x, the crawler's ramp at -x. The rocket stands on x 0, z 0 at Y
    H, X, tz, Zt, slope = 13.0, 59.5, 8.85, 49.5, 20.0; ped, plat = 6.8, 7.6; Y = H + ped + plat
    top = lambda s: [[-s * tz, 0], [-s * tz, H], [-s * Zt, H], [-s * (Zt + slope), 0]]
    run = 130.0
    parts = [*[plate(f"hardstand{k}", "concrete", top(s), 2 * X, [0, 0, 0, 90, 0, 0]) for k, s in enumerate((-1, 1))], box("trenchFloor", "firebrick", [137, .3, 2 * tz], [0, .15, 0]), box("trenchLining", "firebrick", [2 * X - .4, H - .3, .2], [0, H / 2, tz - .09], mirror="z"),
             *[plate(f"ramp{k}", "concrete", [[-X + .01, 0], [-X + .01, H], [-X - run, .02], [-X - run, 0]], 13.0, [0, 0, s * (tz + 6.5)]) for k, s in enumerate((-1, 1))], *[sweep(f"crawlerway{k}", "gravel", [[-X + 20, H + .05, s * 15.35], [-X, H + .05, s * 15.35], [-X - run, .07, s * 15.35]], section=[9.0, .1], seg=1) for k, s in enumerate((-1, 1))],
             plate("deflector", "iron", [[-11.5, .3], [0, H - 1.0], [11.5, .3]], 2 * tz - 2.2), box("deflectorRail", "steel", [24, .25, .3], [0, .4, 7.2], mirror="z"),
             *[box(f"edgeRail{k}", "yellow", [2 * X, .07, .07], [0, H + h, Zt - .3], mirror="z") for k, h in enumerate((.55, 1.1))], box("edgePost", "yellow", [.07, 1.1, .07], [0, H + .55, Zt - .3], along={"n": 41, "from": [-X + .2, 0, 0], "to": [X - .2, 0, 0]}, mirror="z"),
             *[box(f"trenchRail{k}", "yellow", [X - 33, .07, .07], [[s * (X + 33) / 2, H + h, tz + .4] for s in (-1, 1)], mirror="z") for k, h in enumerate((.55, 1.1))], box("trenchPost", "yellow", [.07, 1.1, .07], [[s * (34 + 5 * i), H + .55, tz + .4] for s in (-1, 1) for i in range(6)], mirror="z")]
    # the launcher's platform: two storeys of steel, the square hole for the flame right under the rocket
    a, b, w, hole = -17.5, 31.5, 20.5, 6.9; y0 = H + ped
    parts += [lathe("pedestal", "grey", [[0, H], [1.9, H], [1.9, H + .6], [1.0, H + 1.0], [1.0, y0 - .6], [1.6, y0 - .1], [1.6, y0 + .05], [0, y0 + .05]], [[x, 0, s * 15.3] for x in (-13, 7, 27) for s in (-1, 1)], sides=16),
              box("platformEnds", "grey", [-hole - a, plat, 2 * w], [(a - hole) / 2, y0 + plat / 2, 0]), box("platformEnd2", "grey", [b - hole, plat, 2 * w], [(b + hole) / 2, y0 + plat / 2, 0]), box("platformSide", "grey", [2 * hole, plat, w - hole], [0, y0 + plat / 2, (w + hole) / 2], mirror="z"), box("platformBand", "red", [b - a + .1, .5, .1], [(a + b) / 2, y0 + plat / 2, w + .02], mirror="z"),
              box("platformRib", "grey", [.3, plat - .3, .25], [0, y0 + plat / 2, w + .1], along={"n": 17, "from": [a + .5, 0, 0], "to": [b - .5, 0, 0]}, mirror="z"),
              box("deckRailX", "yellow", [b - a, .06, .06], [[(a + b) / 2, Y + h, s * (w - .15)] for h in (.55, 1.1) for s in (-1, 1)]), box("deckRailZ", "yellow", [.06, .06, 2 * w - .3], [[x, Y + h, 0] for h in (.55, 1.1) for x in (a + .15, b - .15)]), box("deckPostX", "yellow", [.06, 1.1, .06], [0, Y + .55, w - .15], along={"n": 21, "from": [a + .15, 0, 0], "to": [b - .15, 0, 0]}, mirror="z"), box("deckPostZ", "yellow", [.06, 1.1, .06], [[x, Y + .55, -18 + 4 * k] for x in (a + .15, b - .15) for k in range(10)]),
              # (the four arms that hold the rocket till its engines give their whole thrust, between its fins, which stand at 45 degrees)
              box("holdFoot", "grey", [3.0, .7, 2.0], [[9.05 * math.cos(rad(d)), Y + .35, -9.05 * math.sin(rad(d)), d, 0, 0] for d in (0, 90, 180, 270)]), plate("holdArm", "red", [[-1.3, .6], [1.3, .6], [.9, 2.2], [-.8, 3.9], [-3.55, 3.9], [-3.55, 3.3], [-1.3, 2.7]], .9, [[9.05 * math.cos(rad(d)), Y, -9.05 * math.sin(rad(d)), d, 0, 0] for d in (0, 90, 180, 270)])]
    # the umbilical tower: 18 floors of 6.1 m round the lifts, drawn in over the first two; nine swing arms, the crane on the top
    tx, fl, N = 21.5, 6.1, 18; half = lambda k: 9.0 - 3.0 * min(k, 2) / 2; hy = lambda k: Y + fl * k; sq = ((1, 1), (-1, 1), (-1, -1), (1, -1))
    for k in range(N):
        h0, h1 = half(k), half(k + 1); P = lambda q, h, y: [tx + q[0] * h, y, q[1] * h]
        for i in range(4):
            p, q = sq[i], sq[(i + 1) % 4]
            parts += [rod(f"towerLeg{k}_{i}", "red", .32, P(p, h0, hy(k)), P(p, h1, hy(k + 1)), 8), rod(f"towerBeam{k}_{i}", "red", .22, P(p, h1, hy(k + 1)), P(q, h1, hy(k + 1)), 6), rod(f"towerBrace{k}_{i}", "red", .16, P(p if k % 2 else q, h0, hy(k)), P(q if k % 2 else p, h1, hy(k + 1)), 6)]
    parts += [box("towerFloor", "grating", [12.0, .14, 12.0], [tx, 0, 0], along={"n": N - 1, "from": [0, hy(2), 0], "to": [0, hy(N), 0]}), box("towerFloor1", "grating", [15.0, .14, 15.0], [tx, hy(1), 0]), box("towerRail", "yellow", [12.0, .06, .06], [tx, 1.1, 5.95], along={"n": N - 1, "from": [0, hy(2), 0], "to": [0, hy(N), 0]}, mirror="z"), box("liftShaft", "grey", [3.0, fl * N + 3, 5.0], [tx + 1.0, Y + (fl * N + 3) / 2, 0]), rod("towerPipe", "silver", .2, [tx + 4.6, Y, 0], [tx + 4.6, hy(N), 0], 8, at=[[0, 0, z] for z in (-3.6, -2.9, -2.2, 2.2, 2.9, 3.6)])]
    skin = lambda h: 5.45 if h < 65 else 4.05 if h < 75 else 3.45 if h < 84 else 2.25                 # (the rocket's half width at a height over the deck)
    for k, h in enumerate((33, 42, 47, 54, 64, 69, 81, 91, 98)):
        r = skin(h) + .12; x0, x1 = tx - 6.0, r; L = x0 - x1; z = {0: 2.2, 1: -2.2}.get(k, 0); m = max(4, round(L / 2.2))
        nose = x1 if abs(z) < .1 else math.sqrt(max(.1, r * r - z * z)); L = x0 - nose
        parts += [box(f"armFloor{k}", "grating", [L - .3, .12, 1.7], [(x0 + nose + .3) / 2, Y + h, z]), *[rod(f"armChord{k}{i}", "grey", .1, [x0 + .1, Y + h + u, z + v], [nose + .5, Y + h + u, z + v], 6) for i, (u, v) in enumerate(((0, -.9), (0, .9), (2.5, -.9), (2.5, .9)))],
                  *[p for i in range(m) for s in (-1, 1) for p in (rod(f"armWeb{k}{i}{s}", "grey", .06, [x0 - (L - .5) * i / m, Y + h + (2.5 if i % 2 else 0), z + s * .9], [x0 - (L - .5) * (i + 1) / m, Y + h + (0 if i % 2 else 2.5), z + s * .9], 5),)], box(f"armHead{k}", "silver", [.5, 1.3, 1.5], [nose + .28, Y + h + .7, z]), rod(f"armHinge{k}", "red", .22, [x0 + .1, Y + h - .6, z + 1.1], [x0 + .1, Y + h + 3.1, z + 1.1], 8), rod(f"armPipe{k}", "silver", .12, [x0, Y + h + .35, z + .6], [nose + .4, Y + h + .35, z + .6], 6)]
        if k == 8: parts += [box("whiteRoom", "white", [2.4, 2.6, 2.6], [nose + 1.3, Y + h + 1.36, 0])]
    c = hy(N)
    parts += [box("craneMast", "red", [3.2, 6.0, 3.2], [tx - 3.5, c + 3.0, 0]), box("craneHouse", "red", [5.0, 3.0, 4.0], [tx - 3.5, c + 7.0, 0]), *[rod(f"craneChord{i}", "red", .16, [tx + 11, c + y, z], [-6.5, c + y, z], 6) for i, (y, z) in enumerate(((6.4, -1.2), (6.4, 1.2), (8.9, 0)))], *[rod(f"craneWeb{i}", "red", .09, [tx + 11 - 2.25 * i, c + 6.4, 1.2], [tx + 11 - 2.25 * (i + .5), c + 8.9, 0], 5, mirror="z") for i in range(17)], *[rod(f"craneWebB{i}", "red", .09, [tx + 11 - 2.25 * (i + .5), c + 8.9, 0], [tx + 11 - 2.25 * (i + 1), c + 6.4, 1.2], 5, mirror="z") for i in range(17)], box("craneWeight", "grey", [3.0, 2.6, 2.8], [tx + 9.4, c + 6.2, 0]), box("craneTrolley", "yellow", [1.6, .5, 2.6], [tx - 15, c + 6.1, 0]), rod("craneRope", "steel", .05, [tx - 15, c + 6, 0], [tx - 15, c + 2.4, 0], 4), box("craneHook", "yellow", [.7, 1.0, .5], [tx - 15, c + 2, 0]),
              rod("lightningMast", "silver", .16, [tx - 3.5, c + 8.4, 0], [tx - 3.5, c + 20, 0], 8), sphere("beacon", "lamp-red", .35, [tx - 3.5, c + 20.1, 0], sides=8)]
    # on the ground beside the pad: the two balls of liquid oxygen and hydrogen with their pipes, the masts with the floodlights
    for k, (s, mname) in enumerate(((-1, "oxygen"), (1, "hydrogen"))):
        z = s * 92.0; R = 9.5
        parts += [sphere(f"{mname}Ball", "white", R, [38, 12.5, z], sides=28), rod(f"{mname}Leg", "silver", .35, [R * .96, 0, 0], [R * .93, 11.0, 0], 8, at=[[38, 0, z, a, 0, 0] for a in range(0, 360, 45)]), box(f"{mname}Pad", "concrete", [24, .3, 24], [38, .15, z]), sweep(f"{mname}Pipe", "silver", [[38, 3.3, z], [38, 1.2, z - s * 4], [38, 1.2, s * (Zt + slope + 1)], [38, H + .7, s * (Zt + .6)], [38, H + .7, s * 22], [29.5, H + .7, s * 18], [29.5, Y - 3.0, s * 20.9]], .28, sides=8, seg=1), box(f"{mname}PipeFoot", "concrete", [.9, 1.0, .5], [[38, .5, s * q] for q in (74, 80)] + [[38, H + .25, s * q] for q in (26, 34, 42)])]
    parts += [*[rod(f"floodLeg{i}", "silver", .14, [x_ + a * 1.6, H, z_ + b * 1.6], [x_ + a * .5, H + 26, z_ + b * .5], 6, mirror="z") for i, (x_, z_, a, b) in enumerate((x_, 43.0, a, b) for x_ in (-52, 52) for a, b in ((1, 0), (-.5, .87), (-.5, -.87)))], box("floodHead", "silver", [4.5, 2.2, 1.4], [[x_, H + 26.8, s * 43] for x_ in (-52, 52) for s in (-1, 1)]), *[box(f"floodLamp{s}", "lamp", [.8, .8, .1], [[x_ + d, H + 26.8 + e, s * 42.27] for x_ in (-52, 52) for d in (-1.5, -.5, .5, 1.5) for e in (-.5, .5)]) for s in (-1, 1)]]
    return item("Moon rocket's launch pad", "infrastructure",
        f"the launch pad of the moon rockets, Florida 1967-1972: the hardstand of concrete, 119 x 99 m on its top and {H:.0f} m over the ground with sloping sides, cut through by the flame trench 17.7 m wide, in it the iron wedge that throws the fire to both sides; over the trench on six pedestals the mobile launcher, a platform of steel 49 x 41 m with a square hole for the flames, four arms that hold the rocket down, and the red tower of eighteen floors with its crane, {fl * N + 9:.0f} m over the platform; nine swing arms reach in to the rocket's stages with fuel, air and current, the topmost for the crew with its white room. The crawler brought the launcher up the ramp (-x, here 130 m and steeper than the real one's 1 in 20). The place is empty: a rocket up to 111 m high and 10 m thick stands at the `stand` marker, x 0, z 0, {Y:.1f} m up. Balls of liquid oxygen and hydrogen at either side, floodlight masts",
        {"concrete": "concrete", "firebrick": {"pattern": "stone/brick", "palette": "concrete-white"}, "gravel": "#a39d90", "iron": "#6b5c50", "grey": "#9aa1a5", "red": "#b9402e", "yellow": "#d9a520", "grating": "#7d8488", "silver": "#c3c8cb", "steel": "steel", "white": "paint-white", "lamp": "lamp", "lamp-red": "lamp-red"},
        parts, markers=[{"role": "stand", "at": [0, Y, 0], "data": {"height": 111, "radius": 5.03}}], era="1967-1975", region="Florida")


def write_all():
    for path, f in (("energy/pumpjack", pumpjack), ("energy/oil-tank", oil_tank), ("energy/tank-farm", tank_farm), ("infra/blast-furnace", blast_furnace), ("machines/container-crane", container_crane), ("infra/radio-telescope", radio_telescope),
                    ("machines/haul-truck", haul_truck), ("energy/oil-platform", oil_platform), ("energy/pipeline", pipeline), ("infra/launch-pad", launch_pad)):
        write("modern/" + path, f(), path.split("/")[0])
