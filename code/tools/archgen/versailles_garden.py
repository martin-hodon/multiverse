"""versailles_garden.py -- THE GARDENS of Versailles nearest the palace (2026-12-31), for versailles.py: what Le Notre laid out before the garden front from 1661.
`gardens(P, box-side)` adds parts to the dict P in the palace's frame (-z the garden, west; the corps's front at z = -33). WELL KNOWN: the two water parterres
with bronze rivers lying on their rims, the North and South parterres before the wings, the broad steps down to Latona's round tiered fountain between two lawns, the
Tapis Vert beyond, clipped yews along all of it. SIMPLIFIED: the ground is level here (Latona truly lies 10 m lower), and the garden ends where the Green Carpet
begins; the Grand Canal, 1.6 km long, is left out. ESTIMATED: the beds' sizes."""
import math
from statuary import statue
R = lambda v: round(v, 3)
Z0, Z1 = -34.0, -250.0             # the garden's near and far edge
LATONA = -172.0
EDGE = [(-48, -68), (48, -68)]     # the water parterres' middles; 78 by 50 m
PW, PL = 78.0, 50.0


def slab(w, l, h, at, y=0, **kw): return {"type": "box", "width": R(w), "length": R(l), "height": h, "at": [[R(x), y, R(z), 0] for x, z in at], **kw}
def lathe(sec, at, sides=12): return {"type": "loft", "axis": "y", "sides": sides, "smooth": 2, "sections": [{"s": s, "u": 0, "v": 0, "a": a, "b": a, "n": 2} for s, a in sec], "at": at}
def rim(w, l, t, h, at): return {"type": "enclosure", "plan": {"rect": [w, l]}, "thickness": t, "height": h, "openings": [], "at": [[x, 0, z, 0] for x, z in at]}


def gardens(P):
    P["garden gravel"] = {**slab(500, Z0 - Z1, .06, [(0, (Z0 + Z1) / 2)], y=-.05), "walked": True, "_about": "THE GARDENS (versailles_garden.py): pale gravel walks between the beds"}
    P["water rims"] = {**rim(PW + 1.8, PL + 1.8, .9, .45, EDGE), "_about": "the marble rims of the two water parterres"}
    # the bronze rivers of France, lying on the rims at the corners
    for i, (x, z) in enumerate((x + sx * 30, z + sz * (PL / 2 + .45)) for x, z in EDGE for sx in (-1, 1) for sz in (-1, 1)):
        P[f"river {i + 1}"] = statue((R(x), .45, R(z)), kind="woman" if i % 2 else "man", pose="reclining", style="greek", stone="bronze", scale=1.4, seed=70 + i, face=-math.pi / 2 if (i // 1) % 2 else math.pi / 2)
    # the NORTH and SOUTH PARTERRES before the long wings: four beds each round a basin, box hedges round every bed
    beds = [(s * (165 + sx * 38), -66 + sz * 25) for s in (-1, 1) for sx in (-1, 1) for sz in (-1, 1)]; BW, BL = 70.0, 40.0
    P["parterre lawn"] = slab(BW, BL, .12, beds); P["parterre hedge"] = {**rim(BW + 1.2, BL + 1.2, .6, .5, beds), "_about": "clipped box round every bed"}
    for k, (w, l) in enumerate(((50, 24), (34, 12))): P[f"parterre scroll {k + 1}"] = rim(w, l, .45, .4, beds)
    P["parterre flowers"] = slab(48.6, 22.6, .2, beds)
    P["parterre basins"] = {"type": "enclosure", "plan": {"sides": 24, "radius": 6.0}, "thickness": .5, "height": .5, "openings": [], "at": [[s * 165, 0, -66, 0] for s in (-1, 1)]}
    P["garden water"] = {"type": "prism", "plan": {"sides": 24, "radius": 5.6}, "height": .3, "flatRoof": True, "railing": False, "at": [[s * 165, 0, -66, 0] for s in (-1, 1)]}
    # LATONA'S FOUNTAIN: an oval pool, four round steps of marble, frogs that were peasants on every one, the goddess on top facing the canal
    z = LATONA; P["latona rim"] = {"type": "enclosure", "plan": {"sides": 40, "radius": 19.0}, "thickness": .8, "height": .55, "openings": [], "at": [[0, 0, z, 0]]}
    P["latona water"] = {"type": "prism", "plan": {"sides": 40, "radius": 18.4}, "height": .35, "flatRoof": True, "railing": False, "at": [[0, 0, z, 0]]}
    y = .3
    for k, (r, h) in enumerate(((9.0, 1.0), (7.0, 1.1), (5.0, 1.1), (3.0, 1.3))):
        P[f"latona tier {k + 1}"] = {"type": "prism", "plan": {"sides": 32, "radius": r}, "height": h, "flatRoof": True, "railing": False, "at": [[0, R(y), z, 0]], **({"_about": "LATONA'S FOUNTAIN, four tiers of marble like a cake"} if not k else {})}
        y += h
        if k < 3: n = (20, 16, 10)[k]; q = r - .55; P[f"latona frogs {k + 1}"] = lathe([(0, .3), (.18, .34), (.36, .2), (.46, .04)], [[R(q * math.sin(2 * math.pi * i / n)), R(y - .01), R(z + q * math.cos(2 * math.pi * i / n)), 0] for i in range(n)], 8)
    P["Latona"] = statue((0, R(y), z), kind="woman", pose="aloft", style="greek", stone="marble", scale=1.5, seed=81, face=math.pi / 2)
    for i, s in enumerate((-1, 1)): P[f"Latona's child {i + 1}"] = statue((s * 1.5, R(y), z + .5), kind="woman" if i else "man", pose="kneeling", style="greek", stone="marble", scale=.8, seed=82 + i, face=math.pi / 2)
    # the lawns either side of her, and the Green Carpet's head beyond
    lawns = [(s * 47, LATONA) for s in (-1, 1)]; P["latona lawn"] = slab(44, 60, .12, lawns); P["latona hedge"] = rim(45.2, 61.2, .6, .5, lawns)
    P["tapis vert"] = {**slab(40, 36, .12, [(0, Z1 + 20)]), "_about": "the head of the Tapis Vert, the Green Carpet, which runs on toward Apollo's basin and the canal"}
    # yews clipped to cones, vases of marble between them
    yews = [(s * x, zz) for s in (-1, 1) for x in (22.5, 72) for zz in range(-205, -135, 10)] + [(s * 24, zz) for s in (-1, 1) for zz in range(int(Z1) + 4, -212, 8)] + [(s * x, zz) for s in (-1, 1) for x in range(112, 236, 12) for zz in (-38, -114)]
    P["yews"] = {**lathe([(0, .85), (.12, .95), (1.2, .7), (2.6, .32), (3.3, .05)], [[x, 0, zz, 0] for x, zz in yews], 10), "_about": "yews clipped to cones"}
    vs = [(s * 26.5, zz) for s in (-1, 1) for zz in range(-200, -135, 20)]; P["garden vase plinths"] = slab(1.0, 1.0, 1.2, vs)
    P["garden vases"] = lathe([(0, .3), (.14, .14), (.4, .3), (.8, .5), (1.05, .4), (1.3, .6), (1.36, .56)], [[x, 1.2, zz, 0] for x, zz in vs])


RULES = [{"parts": ["parterre lawn", "latona lawn", "tapis vert"], "color": "#5d7a38", "accent": "#4a6529", "pat": "plain", "_about": "THE GARDENS: grass"},
         {"parts": ["parterre hedge", "parterre scroll 1", "parterre scroll 2", "latona hedge", "yews"], "color": "#33502a", "accent": "#263f20", "pat": "plain", "_about": "box and yew"},
         {"parts": ["parterre flowers"], "color": "#b5605f", "accent": "#d9b45a", "pat": "plain"},
         {"parts": ["garden water", "latona water"], "color": "#50707f", "accent": "#42616e"},
         {"parts": ["latona frogs 1", "latona frogs 2", "latona frogs 3"], "pattern": "stone/plaster", "palette": "gold", "_about": "gilded lead"},
         {"parts": ["garden gravel"], "color": "#cdbf9f", "accent": "#b9aa89", "pat": "plain"},
         {"parts": ["latona rim", "latona tier 1", "latona tier 2", "latona tier 3", "latona tier 4", "water rims", "parterre basins", "garden vases", "garden vase plinths"], "pattern": "stone/marble", "palette": "carrara"}]
