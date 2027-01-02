#!/usr/bin/env python3
"""PLACES OUT OF THE TALES, AND A GATE'S GUARDIAN (2027-01-01):

  hut-on-chicken-legs   Baba Yaga's hut of the Russian tales: a log hut on two hen's legs, its steps let down to the door
  labyrinth             the labyrinth of Knossos as its coins draw it: one way only, seven times round and in to the middle,
                        between walls of stone
  hedge-maze            the garden's maze of clipped hedges, with its false turnings and its seat in the middle
  lamassu               (a component) the Assyrian gate guardian standing free in its block, the winged bull with a man's
                        head: persian.py's `guardian`, which the Gate of All Nations has on its jambs

    python3 code/tools/archgen/legends.py [name ...]  ->  assets/architecture/{village,components}/*.json, assets/finishes/*.json

The places' entrances are on +z, the ground at 0."""
import json, math, os, random, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, Q, FLAT, ROOT, at, op, r4, write_json
from modern import House
from persian import guardian


# ---- THE HUT ON CHICKEN LEGS ----------------------------------------------------------------------------------------
def sec(s, u, v, a, b=None, n=2.0): return {"s": r4(s), "u": u, "v": v, "a": a, "b": b or a, "n": n}


def loft(axis, secs, places, sides=10, smooth=2): return {"type": "loft", "axis": axis, "sides": sides, "smooth": smooth, "sections": secs, "at": places}


def hut():
    W, D, T, H, F = 3.9, 4.6, 0.22, 2.25, 2.6                 # (F: the floor's top)
    xi, zi, front = W / 2 - T, D / 2 - T, D / 2
    h = House(items="items/")
    # -- the legs: a feathered thigh, the hock bent back, the scaled shank, three toes forward and one behind
    legs = [at(x, 0, 0) for x in (-1.0, 1.0)]
    toe, claw = [sec(0, 0, .09, .1, .09), sec(.3, 0, .1, .085, .09), sec(.55, 0, .075, .075, .075), sec(.72, 0, .07, .05, .05)], [sec(.7, 0, .075, .05), sec(.82, 0, .07, .035), sec(.95, 0, .02, .008)]
    feet = [at(x, 0, .16, a) for x in (-1.0, 1.0) for a in (-.5, 0, .5)]
    h.add("toes", loft("z", toe, feet, sides=8)); h.add("claws", loft("z", claw, feet, sides=6))
    spurs = [at(x, 0, .1, math.pi) for x in (-1.0, 1.0)]
    h.add("hind toes", loft("z", [{**q, "s": r4(q["s"] * .6)} for q in toe], spurs, sides=8)); h.add("hind claws", loft("z", [{**q, "s": r4(q["s"] * .6)} for q in claw], spurs, sides=6))
    h.add("shanks", loft("y", [sec(.06, 0, .16, .13, .15), sec(.2, 0, .1, .1, .1), sec(.7, 0, -.16, .085, .09), sec(1.12, 0, -.4, .11, .12), sec(1.3, 0, -.42, .1, .11)], legs, sides=10), about="the scaled shanks, the hock bent back")
    h.add("thighs", loft("y", [sec(1.18, 0, -.42, .12), sec(1.35, 0, -.36, .2, .24), sec(1.7, 0, -.16, .33, .4), sec(2.05, 0, 0, .42, .54), sec(F - .2, 0, .05, .42, .58)], legs, sides=14), about="two hen's legs: the feathered thighs")
    # -- the hut: two sleepers across the legs, the floor, the log walls, one window a side, the gable to the front
    for s, n in ((-1, "sleeper left"), (1, "sleeper right")): h.box(n, s * 1.0 - .14, -D / 2 - .15, s * 1.0 + .14, front + 1.0, F - .42, .24)
    h.box("floor", -W / 2, -D / 2, W / 2, D / 2, F - .18, .18)
    face = lambda a, w, lo, hi: op(a, w, lo, hi, FLAT, glass=False)
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": T, "height": H, "openings": [], "at": [at(0, F, 0)], "glass": False,
                    "faces": {"0": [face(-.75, .85, 0, 1.85), face(.95, .5, .9, 1.5)], "1": [face(-.6, .5, .9, 1.5)], "3": [face(.6, .5, .9, 1.5)]}}, about="round logs notched at the corners, a crooked small window to three sides")
    h.add("log ends", {"type": "column", "radius": .12, "height": H, "sides": 8, "at": [at(sx * (W / 2 + .1), F, sz * (D / 2 + .1)) for sx in (-1, 1) for sz in (-1, 1)]})
    frames = [(.95, front + .03, 0), (W / 2 + .03, .6, Q), (-W / 2 - .03, .6, -Q)]
    h.add("frames", {"type": "box", "width": .09, "length": .06, "height": .78, "at": [at(x + d * math.cos(y), F + .82, z - d * math.sin(y), y) for x, z, y in frames for d in (-.295, .295)]})
    h.add("frame heads", {"type": "box", "width": .86, "length": .09, "height": .24, "at": [at(x, F + 1.5, z, y) for x, z, y in frames]})
    rise = W / 2 * math.tan(math.radians(50))
    h.add("roof", {"type": "roof", "form": "gable", "width": W, "length": D, "pitch": 50, "overhang": .5, "at": [at(0, F + H, 0)], "shell": .14}, about="a steep roof of mossy boards, pulled down like a hat")
    h.box("ridge log", -.12, -D / 2 - .45, .12, front + .8, F + H + rise - .04, .24)
    h.add("ridge bird", loft("z", [sec(front + .55, 0, F + H + rise + .2, .1), sec(front + .8, 0, F + H + rise + .35, .12, .17), sec(front + 1.0, 0, F + H + rise + .62, .09, .11), sec(front + 1.2, 0, F + H + rise + .6, .05, .05), sec(front + 1.36, 0, F + H + rise + .52, .01)], [at(0, 0, 0)], sides=8), about="the ridge log's end carved as a bird's head")
    # -- the porch on the sleepers' ends and the steep steps down to the ground
    h.box("porch", -1.45, front, 1.25, front + 1.0, F - .18, .14)
    n = 12
    h.add("steps", {"type": "staircase", "rise": r4((F - .04) / n), "run": .25, "soffit": .1, "flight": n, "width": .95, "landing": {"depth": .06, "width": .95}, "at": [at(-.75, 0, front + 1.0 + n * .25, Q)]}, about="the steps, let down when the hut has been told to turn its back to the wood")
    h.add("porch posts", {"type": "box", "width": .08, "length": .08, "height": .95, "at": [at(x, F - .04, front + .94) for x in (-1.39, -.2, 1.19)] + [at(x, F - .04, front + .06) for x in (1.19,)]})
    h.box("porch rail", -.2, front + .9, 1.23, front + .98, F + .86, .07); h.box("porch side rail", 1.15, front, 1.23, front + .9, F + .86, .07)
    h.box("door leaf", -.3, front + .01, .5, front + .06, F, 1.82, _about="the door, folded back against the wall")
    # -- inside: the stove that fills a corner, the sleeping place on it; the mortar and pestle she rides in, the broom that sweeps her track; table, bench, herbs, a chest
    h.box("stove", -xi, -zi, -xi + 1.35, -zi + 1.7, F, 1.25); h.box("stove ledge", -xi + 1.35, -zi + .35, -xi + 1.65, -zi + 1.35, F, .6); h.box("stove mouth", -xi + 1.35, -zi + .55, -xi + 1.375, -zi + 1.15, F + .6, .45)
    h.add("stove fire", {"type": "marker", "role": "fire", "at": [at(-xi + 1.5, F + .6, -zi + .85)], "data": {"r": .12, "h": .2}})
    h.box("chimney", -xi + .1, -zi + .1, -xi + .55, -zi + .55, F + 1.25, H + rise + .35 - 1.25)
    h.item("furniture/pallet", -xi + .7, F + 1.25, -zi + .88, Q, 1, params={"l": 1.6, "w": .75}); h.item("tableware/cooking-pot", -xi + 1.5, F + .6, -zi + 1.15, 0, 1, solid=False)
    h.item("tools/mortar", 1.2, F, -1.5, .4, 1); h.item("tools/broom", xi - .12, F, -.9, 0, 1)
    h.item("furniture/stool", .8, F, .5, 0, 1); h.box("bench", xi - .36, -.3, xi, 1.9, F, .42); h.item("tools/candlestick", xi - .2, F + .42, 1.6, 0, 1, solid=False); h.item("tableware/jug", xi - .2, F + .42, .1, 0, 2, solid=False); h.item("furniture/plank-chest", .2, F, -zi + .32, 0, 1)
    # -- the fence of stakes before it, a skull on every other one
    ring = [(5.0 * math.sin(a), .9 + 5.0 * math.cos(a)) for a in (math.radians(22 + 17 * k) for k in range(5))]
    posts = [(s * x, z) for x, z in ring for s in (-1, 1)]
    h.add("stakes", {"type": "column", "radius": .06, "height": 1.55, "sides": 7, "at": [at(x, 0, z) for x, z in posts]}, about="the fence of stakes, a skull on every second one")
    for (x0, z0), (x1, z1), s in [(p, q, s) for p, q in zip(ring, ring[1:]) for s in (-1, 1)]:
        L, yaw = math.hypot(x1 - x0, z1 - z0), math.atan2(-(z1 - z0), s * (x1 - x0))
        h.add(h.num("fence rails"), {"type": "box", "width": r4(L), "length": .05, "height": .07, "at": [at(s * (x0 + x1) / 2, y, (z0 + z1) / 2, yaw) for y in (.45, 1.05)]})
    skulls = [at(x, 1.5, z, math.atan2(x, z - .9)) for x, z in posts[::4] + posts[1::4]]
    h.add("skulls", loft("z", [sec(-.13, 0, .17, .02, .03), sec(-.09, 0, .17, .085, .09), sec(0, 0, .17, .105, .11), sec(.07, 0, .15, .09, .11), sec(.11, 0, .11, .06, .085), sec(.125, 0, .08, .045, .05)], skulls, sides=12))
    h.add("skull eyes", loft("z", [sec(.06, 0, .15, .03), sec(.118, 0, .15, .026), sec(.124, 0, .15, .012)], [at(p[0] + s * .04 * math.cos(p[3]), p[1], p[2] - s * .04 * math.sin(p[3]), p[3]) for p in skulls for s in (-1, 1)], sides=8))
    h.add("door", {"type": "marker", "role": "door", "at": [at(-.75, F, front - T / 2)], "data": {"w": .85, "h": 1.85}})
    rules = [
        {"parts": "roof", "pattern": "timber/planks", "palette": "oak-grey", "surface": "roof"}, {"parts": "roof", "pattern": "timber/weatherboard", "palette": "oak-grey"},
        {"parts": ["walls", "log ends"], "pattern": "timber/logs", "palette": "oak-grey"}, {"parts": ["floor", "porch", "steps", "bench", "door leaf"], "pattern": "timber/boards", "palette": "oak-grey"},
        {"parts": ["sleeper left", "sleeper right", "ridge log", "ridge bird", "porch posts", "porch rail", "porch side rail", "stakes", *[k for k in h.parts if k.startswith("fence rails")], "steps railing", "steps landing railing"], "pattern": "timber/wood", "palette": "oak-grey"},
        {"parts": "frames", "pattern": "materials/paint", "palette": "onion-blue"}, {"parts": "frame heads", "pattern": "painted/russian floral", "palette": "russian"},
        {"parts": ["stove", "stove ledge"], "pattern": "stone/plaster", "palette": "plaster-white"}, {"parts": "stove mouth", "pattern": "stone/plaster", "palette": "ash"}, {"parts": "chimney", "pattern": "stone/brick", "palette": "brick"},
        {"parts": "thighs", "pattern": "roofs/fish scale", "palette": ["#7a4a2a", "#5f3820", "#94613a", "#3d2415"], "scale": .35}, {"parts": ["shanks", "toes", "hind toes"], "pattern": "roofs/fish scale", "palette": ["#c9a040", "#a8812c", "#d9b65c", "#6e5220"], "scale": .18},
        {"parts": ["claws", "hind claws"], "color": "#3a3128", "accent": "#2a231c"}, {"parts": "skulls", "color": "#d9d0b8", "accent": "#b9ae92"}, {"parts": "skull eyes", "color": "#2a1510", "accent": "#1a0d0a"}]
    place(h, "hut-on-chicken-legs", "Hut on chicken legs", "THE HUT ON CHICKEN LEGS, where Baba Yaga lives in the Russian tales: at the edge of the deep wood, a log hut under a steep roof that stands on two hen's legs and turns about by itself; told \"stand with your back to the wood and your front to me\", it kneels and lets its steps down. Inside, the stove she sleeps on, the mortar she flies in and the broom that wipes out her track; round it a fence of stakes with skulls. (The stores of the northern hunters, log boxes on root stumps, may be its model)", rules, 11, 13, era="1700-2030", region="Russia")


def place(D, key, name, about, rules, w, d, **extra):
    """a place of its own on a village's ground, and its finish"""
    D.write(f"assets/architecture/village/{key}.json", name, about, params={"detail": 4, "footW": w, "footD": d}, site={"origin": True}, **extra)
    write_json(f"assets/finishes/{key}.json", {"name": name, "building": f"architecture/village/{key}", "_about": f"{name}: its finish", "stone": {"color": "#c8bfa8", "accent": "#a89d84", "pat": "ashlar"}, "rules": rules})


# ---- THE LABYRINTHS: cells of a square grid, and a wall wherever two cells are not joined -----------------------------
def classical():
    """the one way of the Cretan labyrinth in square form: seven rings round a middle cell, walked 3 2 1 4 7 6 5 and in.
    Cells (x, z) from -7 to 7, the gate at the middle of the front (+z); -> the cells in the order they are walked"""
    def ring(d, x0, x1, turn):   # (round the ring d cells out, from the front's x0 to its x1; `turn` -1: by the left)
        loop = [(x, d) for x in range(0, -d, -1)] + [(-d, z) for z in range(d, -d, -1)] + [(x, -d) for x in range(-d, d)] + [(d, z) for z in range(-d, d)] + [(x, d) for x in range(d, 0, -1)]
        if turn > 0: loop = loop[:1] + loop[:0:-1]
        i = loop.index((x0, d)); loop = loop[i:] + loop[:1]
        return loop[:loop.index((x1, d), 1) + 1]
    return [(0, 7), (0, 6), *ring(5, 0, 2, -1), *ring(6, 2, -1, 1), *ring(7, -1, 1, -1), (1, 6), (1, 5), *ring(4, 1, -1, 1), (-1, 3), (-1, 2), *ring(1, -1, 1, -1), *ring(2, 1, -2, 1), *ring(3, -2, 0, -1), (0, 2), (0, 1), (0, 0)]


def maze(n, seed):
    """a maze of 2n+1 cells a side, every cell reached, a room of nine in the middle: -> the pairs of cells joined"""
    rnd, room = random.Random(seed), {(x, z) for x in (-1, 0, 1) for z in (-1, 0, 1)}
    joined = {frozenset((a, b)) for a in room for b in room if abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1}
    seen, trail = {(0, n)} | room, [(0, n)]
    while trail:
        x, z = trail[-1]
        ways = [q for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)) if max(abs(q[0]), abs(q[1])) <= n and q not in seen]
        if not ways: trail.pop(); continue
        q = rnd.choice(ways); joined.add(frozenset(((x, z), q))); seen.add(q); trail.append(q)
    return joined | {frozenset(((0, -1), (0, -2)))}            # (the room's one way in, at its back)


def runs(joined, n, pitch, t):
    """the walls of the cells -n..n as boxes (x0, z0, x1, z1), straight runs in one piece, those along z cut where one along x passes; the gate open at the front's middle"""
    along_x, along_z = {}, {}
    for a in range(-n, n + 1):
        for k in range(-n, n + 2):                            # (the line between cells k-1 and k)
            if frozenset(((a, k - 1), (a, k))) not in joined and (a, k) != (0, n + 1): along_x.setdefault(k, []).append(a)
            if frozenset(((k - 1, a), (k, a))) not in joined: along_z.setdefault(k, []).append(a)
    def merged(cells):
        out = []
        for a in sorted(cells):
            if out and out[-1][1] == a - 1: out[-1][1] = a
            else: out.append([a, a])
        return out
    line = lambda k: (k - .5) * pitch
    X = [(line(a) - t / 2, line(k) - t / 2, line(b + 1) + t / 2, line(k) + t / 2) for k, c in along_x.items() for a, b in merged(c)]
    held = lambda k, j: any(x0 < line(k) < x1 and z0 < line(j) < z1 for x0, z0, x1, z1 in X)   # (a wall along x at the end, or across)
    Z = []
    for k, c in along_z.items():
        for a, b in merged(c):
            cuts = [a] + [j for j in range(a + 1, b + 1) if held(k, j)] + [b + 1]
            Z += [(line(k) - t / 2, line(p) + (t / 2 if held(k, p) else -t / 2), line(k) + t / 2, line(q) - (t / 2 if held(k, q) else -t / 2)) for p, q in zip(cuts, cuts[1:])]
    return X, Z


def labyrinth():
    walk, pitch, t, H, n = classical(), 1.95, .5, 2.5, 7
    X, Z = runs({frozenset(p) for p in zip(walk, walk[1:])}, n, pitch, t); D = Doc(); S = (2 * n + 1) * pitch + t
    D.slabs("paving", [(-S / 2, -S / 2, S / 2, S / 2)], 0, h=.08); D.slabs("walls", X, .08, h=H, about="the walls of dressed stone: one way, seven times round"); D.slabs("walls across", Z, .08, h=H)
    D.slabs("coping", [(a - .05, b - .05, c + .05, d + .05) for a, b, c, d in X], H + .08, h=.12); D.slabs("coping across", [(a - .05, b + .05, c + .05, d - .05) for a, b, c, d in Z], H + .08, h=.12)
    for s in (-1, 1): D.add(f"gate pier {'left' if s < 0 else 'right'}", {"type": "box", "width": .7, "length": .8, "height": H + .5, "at": [at(s * (pitch / 2 + .1), .08, S / 2 - t / 2)]})
    D.add("gate lintel", {"type": "box", "width": pitch + 1.1, "length": .8, "height": .45, "at": [at(0, H + .58, S / 2 - t / 2)]})
    D.add("gate horns", loft("x", [sec(-.9, 0, H + 1.75, .01), sec(-.8, 0, H + 1.5, .08), sec(-.55, 0, H + 1.18, .15, .12), sec(0, 0, H + 1.1, .16, .12), sec(.55, 0, H + 1.18, .15, .12), sec(.8, 0, H + 1.5, .08), sec(.9, 0, H + 1.75, .01)], [at(0, 0, S / 2 - t / 2)], sides=10), about="the bull's horns over the gate")
    D.add("altar", {"type": "box", "width": .7, "length": .55, "height": .8, "at": [at(0, .08, -.3)]}, about="the altar in the middle, where the Minotaur waited")
    place(D, "labyrinth", "Labyrinth", "THE LABYRINTH that Daedalus built for King Minos of Crete to hold the Minotaur, as the coins of Knossos drew it from about 300 BC and children's games and church floors after them: not a maze -- there is one way only and no wrong turning, but it swings out and back seven times round the middle before it lets one in (and Theseus out, by Ariadne's thread). Here in stone walls a good deal over a man's height, 30 m square, the horned gate to the front", [
        {"parts": [k for k in D.parts if k.startswith("paving")], "pattern": "stone/sand", "palette": "loire-gravel"}, {"parts": [k for k in D.parts if k.startswith("walls")], "pattern": "stone/ashlar fine", "palette": "limestone"},
        {"parts": [k for k in D.parts if k.startswith(("coping", "gate", "altar"))], "pattern": "stone/plaster", "palette": "limestone"}], r4(S + 1), r4(S + 1), era="-1700-2030", region="Crete and Europe")


def hedge_maze():
    n, pitch, t, H = 5, 2.3, .8, 2.1
    X, Z = runs(maze(n, 20), n, pitch, t); D = Doc(); S = (2 * n + 1) * pitch + t
    D.slabs("paths", [(-S / 2, -S / 2, S / 2, S / 2)], 0, h=.05); D.slabs("hedges", X, .05, h=H, about="clipped yew, higher than one can see over"); D.slabs("hedges across", Z, .05, h=H)
    D.add("gate yews", {"type": "column", "radius": .45, "height": 3.1, "sides": 10, "taper": .35, "at": [at(s * (pitch / 2 + .45), 0, S / 2 + .5) for s in (-1, 1)]}, about="a clipped yew either side of the way in")
    D.add("sundial", {"type": "item", "item": "items/furniture/sundial", "at": [at(0, .05, 0)], "seed": 1}); D.add("seat", {"type": "item", "item": "items/furniture/bench", "at": [at(0, .05, 2.2)], "seed": 2})
    place(D, "hedge-maze", "Hedge maze", "THE HEDGE MAZE of a great garden, as at Hampton Court (planted about 1690, the oldest still walked): gravel paths between clipped yew hedges higher than one can see over, with false turnings and dead ends; whoever keeps a hand on one hedge comes to the middle in the end, where a bench and a sundial wait. 26 m square, the way in at the front between two clipped yews", [
        {"parts": [k for k in D.parts if k.startswith("paths")], "pattern": "stone/sand", "palette": "loire-gravel"}, {"parts": [k for k in D.parts if k.startswith(("hedges", "gate yews"))], "pattern": "materials/grass", "palette": ["#3a5a2c", "#2f4b24", "#486a36", "#25391b"]}], r4(S + 2), r4(S + 2), era="1550-2030", region="Europe")


# ---- THE LAMASSU, free of its gate ------------------------------------------------------------------------------------
def lamassu():
    D = Doc()
    D.add("plinth", {"type": "box", "width": 3.1, "length": 6.2, "height": .3, "at": [at(-.2, 0, 0)]})
    D.add("block", {"type": "box", "width": 2.2, "length": 4.7, "height": 5.6, "at": [at(0, .3, -.45)]}, about="the block it was carved from and stands in, the gate's jamb behind it")
    guardian(D, "lamassu", (-1.1, .3, 0, 0), 1, True, wings=False)
    rel = "assets/architecture/components/lamassu.json"
    D.write(rel, "Lamassu", "THE LAMASSU, the guardian of an Assyrian palace gate: a bull with an eagle's wings and a bearded man's head under the horned crown of a god, standing in the block it was carved from as the pairs from Nimrud and Khorsabad (-880 to -700) stand in the museums -- its breast and head in the round to the front, its flank in high relief along the side that the passage ran by, so that it stands still for whoever comes toward it and strides beside whoever goes past. 7 m to the crown's top; it faces +z, the passage at -x", params={"detail": 4}, era="-880--330", region="Mesopotamia and Persia")


MADE = {"hut-on-chicken-legs": hut, "labyrinth": labyrinth, "hedge-maze": hedge_maze, "lamassu": lamassu}

if __name__ == "__main__":
    for k in sys.argv[1:] or MADE: MADE[k]()
