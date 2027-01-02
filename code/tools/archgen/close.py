"""close.py -- WHAT STANDS BESIDE A CATHEDRAL and belongs to it (2026-12-30), shared by every generator of one: its CLOISTER and
its CHAPTER HOUSE. `add(name, part)` is the generator's own; metres, the church's frame (-x north, +x south, +z west).

    cloister(add, x, z, W, D, about=..., doors=[...])      four vaultless walks under a roof falling in to the garth, traceried bays to it
    chapter_house(add, x, z, R, sides, about=..., door=..) a polygon nearly all window under a steep roof, its seats round the wall

`rules(parts)`: the rules a church's finish takes in front of its own (church.py)."""
import math
from kit import at, r4
PI = math.pi
POINTED = {"profile": "pointed", "spread": .8}


def cloister(add, x, z, W, D, *, walk=4.2, h=4.4, bay=3.8, door=(), about=None, name="cloister", wall=.8, head=POINTED, tracery=2, upper=None):
    """`upper`: the height of a second storey over the walks, its windows to the garth and outward. `W` by `D` over its outer walls, its middle at (x, z); `door`: [(face, along)] ways in through the outer wall (faces as an
    enclosure's: 0 +z, 1 +x, 2 -z, 3 -x)"""
    gw, gd = W - 2 * (wall + walk), D - 2 * (wall + walk); pitch = 24; rise = (walk + wall) * math.tan(math.radians(pitch))
    way = lambda a: {"at": r4(a), "width": 2.0, "sill": 0, "springing": 2.3, "head": POINTED, "glass": False}
    add(f"{name} wall", {"type": "enclosure", "plan": {"rect": [r4(W), r4(D)]}, "thickness": wall, "height": r4(h if upper else h + rise - .05), "openings": [], "glass": False,
                         "faces": {str(f): [way(a) for g, a in door if g == f] for f in {f for f, _ in door}}, "at": [at(x, 0, z)], "_about": about or "THE CLOISTER"})
    faces = {}
    for f in range(4):   # the garth's arcade: a traceried opening a bay, the middle one down to the ground, a way out on the grass
        L = (gw, gd)[f % 2] + 1.2; n = max(3, int(L / bay) // 2 * 2 + 1); step = (L - 1.6) / n; w = step - 1.0
        faces[str(f)] = [{"at": r4((k - (n - 1) / 2) * step), "width": r4(w), "sill": 0 if k == n // 2 else .8, "springing": r4(h - .5 - w * .8), "head": head, "glass": False, **({"tracery": tracery} if k != n // 2 and tracery else {})} for k in range(n)]
    add(f"{name} arcade", {"type": "enclosure", "plan": {"rect": [r4(gw + 1.2), r4(gd + 1.2)]}, "thickness": .6, "height": h, "openings": [], "faces": faces, "glass": False, "at": [at(x, 0, z)]})
    pts = []
    for f in range(4):   # a buttress between each two bays, out on the garth
        L = (gw, gd)[f % 2] + 1.2; n = len(faces[str(f)]); step = (L - 1.6) / n; off = (gd, gw)[f % 2] / 2 - .3; s = 1 if f < 2 else -1
        for k in range(1, n): a = (k - n / 2) * step; pts.append((a, s * off) if f % 2 == 0 else (s * off, a))
    add(f"{name} buttresses", {"type": "box", "width": .55, "length": .55, "height": r4((h - .7) if not upper else h + upper - .9), "at": [at(x + a, 0, z + b) for a, b in pts]})
    if upper:   # the rooms over the walks: a ring of two walls on the lower ones, mullioned windows between flat buttresses
        row = lambda L, n, w, s, e: [{"at": r4((k - (n - 1) / 2) * (L - 1.6) / n), "width": w, "sill": s, "springing": e, "head": {"profile": "segmental", "rise": .25}, "tracery": 2, "glass": True} for k in range(n)]
        for nm, a, b, t in (("outer", W, D, wall), ("garth", gw + 1.2, gd + 1.2, .6)):
            y = r4(h + .02 if nm == "garth" else h); add(f"{name} {nm} upper wall", {"type": "enclosure", "plan": {"rect": [r4(a), r4(b)]}, "thickness": t, "height": r4(upper + (rise - .05 if nm == "outer" else 0)), "openings": [], "glass": True, "faces": {str(f): row((a, b)[f % 2], max(3, int((a, b)[f % 2] / bay) // 2 * 2 + 1), 1.7, 1.15, r4(upper - 1.15)) for f in range(4)}, "at": [at(x, y, z)], **({"_about": "the upper storey, libraries and schoolrooms over the walks"} if nm == "garth" else {})})
        add(f"{name} ledge", {"type": "enclosure", "plan": {"rect": [r4(gw + .9), r4(gd + .9)]}, "thickness": .45, "height": .25, "openings": [], "at": [at(x, r4(h + .35), z)]})
        add(f"{name} upper ceiling", {"type": "enclosure", "plan": {"rect": [r4(W - 1.2), r4(D - 1.2)]}, "thickness": r4(walk + .7), "height": .22, "openings": [], "at": [at(x, r4(h + upper - .24), z)]})
    add(f"{name} ceiling", {"type": "enclosure", "plan": {"rect": [r4(W - 1.2), r4(D - 1.2)]}, "thickness": r4(walk + .7), "height": .22, "openings": [], "at": [at(x, r4(h - .24), z)]})
    add(f"{name} roof", {"type": "roof", "form": "compluvium", "width": r4(W + .5), "length": r4(D + .5), "top": [r4(gw - .5), r4(gd - .5)], "pitch": pitch, "at": [at(x, r4(h + (upper or 0) + rise + .25), z)]})   # (its height is its outer edge's)
    add(f"{name} garth", {"type": "box", "width": r4(gw - 3.0), "length": r4(gd - 3.0), "height": .1, "at": [at(x, 0, z)], "_about": "the garth, grass"})
    add(f"{name} well", {"type": "prism", "plan": {"sides": 8, "radius": 1.0, "well": {"radius": .7, "sides": 8}}, "height": .95, "at": [at(x, .08, z)], "railing": False})


def chapter_house(add, x, z, R, sides=8, *, h=11.0, rise=14.0, door=0, about=None, name="chapter house", pillar=True, turn=None):
    """a polygon of `sides`, `R` to its corners, its middle at (x, z); `door`: the side that is the way in, counted from the one that looks to `turn` (the plan's own first face is the one after it); `rise` the roof's; `pillar`: a shaft in the middle"""
    side = 2 * R * math.sin(PI / sides); ap = R * math.cos(PI / sides); w = r4(side - 2.2); t = PI / sides if turn is None else turn
    win = {"at": 0, "width": w, "sill": 3.4, "springing": r4(h - .9 - w * .8), "head": POINTED, "tracery": 4 if w > 3.6 else 2, "glass": True}
    way = {"at": 0, "width": 2.4, "sill": 0, "springing": 2.6, "head": POINTED, "glass": False}
    add(name, {"type": "enclosure", "plan": {"sides": sides, "radius": R}, "thickness": 1.0, "height": h, "glass": True, "interior": True, "openings": [win], "faces": {str((door - 1) % sides): [way]}, "at": [at(x, 0, z, t)], "_about": about or "THE CHAPTER HOUSE"})
    corner = [(x + r * math.sin(t + (2 * k + 1) * PI / sides), z + r * math.cos(t + (2 * k + 1) * PI / sides), t + (2 * k + 1) * PI / sides) for r in (R + .5,) for k in range(sides)]
    add(f"{name} buttresses", {"type": "box", "width": 1.2, "length": 2.2, "height": r4(h - 1.6), "at": [at(a, 0, b, c) for a, b, c in corner]})
    add(f"{name} pinnacles", {"type": "component", "use": "components/pinnacle", "params": {"w": 1.0, "h": 1.8, "s": 3.0}, "at": [at(x + (a - x) * 1.03, r4(h - 1.62), z + (b - z) * 1.03, c) for a, b, c in corner]})
    add(f"{name} vault", {"type": "dome", "sides": sides, "radius": r4(R - .9), "thickness": .3, "head": {"profile": "segmental", "rise": r4(min(2.6, R * .28))}, "at": [at(x, h - .1, z, t)]})
    add(f"{name} roof", {"type": "dome", "sides": sides, "radius": r4(R + .4), "thickness": 0, "cap": False, "head": {"profile": "trigonal", "rise": rise}, "at": [at(x, h, z, t)], "standsOn": [name], "_about": "its roof"})
    if pillar: add(f"{name} pillar", {"type": "column", "radius": .42, "height": r4(h + min(2.6, R * .28) - .35), "sides": 12, "at": [at(x, 0, z)], "_about": "the one pillar its vault springs from, like a palm"})
    add(f"{name} seats", {"type": "box", "width": r4(side - 1.6), "length": .6, "height": .5, "at": [at(x + (ap - 1.3) * math.sin(t + 2 * PI * k / sides), 0, z + (ap - 1.3) * math.cos(t + 2 * PI * k / sides), t + 2 * PI * k / sides) for k in range(sides) if k != door], "_about": "the canons' seats round the wall"})


def rules(parts):
    """the finish rules for the cloisters and chapter houses among `parts`"""
    has = lambda end: [p for p in parts if p.endswith(end)]; garths = has(" garth"); houses = has("chapter house roof")
    up = has("upper ceiling"); return [*([{"parts": up, "color": "#6b4a2f", "accent": "#4a3220", "pat": "wood"}] if up else []), *([{"parts": garths, "color": "#5d7a38", "accent": "#4a6529", "pat": "plain", "_about": "WHAT STANDS BESIDE THE CHURCH (code/tools/archgen/close.py): the garth's grass"},
               {"parts": [g[:-5] + "ceiling" for g in garths], "color": "#6b4a2f", "accent": "#4a3220", "pat": "wood", "_about": "the walks' oak ceiling"}] if garths else []),
            *([{"parts": houses, "pattern": "roofs/sheet metal", "palette": "lead"}] if houses else [])]
