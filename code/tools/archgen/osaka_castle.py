"""OSAKA CASTLE (osaka-castle): the tower of 1931 on the Tokugawa stone base of the 1620s, its forecourt, the inner ward's
north end on its two stone walls, and the inner moat round it with the Gokurakubashi.

Lines after OpenStreetMap (osm/osaka-castle.json), the tower's middle the origin, +x east, +z south. The city gives the base 13.3 m
and the building 39.4 m over it; the storeys' sizes are taken from photographs, the forecourt's height is an estimate. The plateau
runs on south in truth: it is cut here at z 62. 0 is the lower court's ground and the far bank's; HT the inner ward's."""
import json, math, os
import japanese as J
from eastern_domes import cw
from kit import ROOT, at, index_add, r4, write_json
from matsumoto_kit import shachi
from meshkit import Mesh
from monument import Site, box
from stairs import flight_foot

S = Site("osaka-castle", "Osaka Castle"); A = S.D.add
HT, HF, HB = 10.0, 8.2, 13.3                        # the inner ward over the court; the forecourt, the tower's base over the ward
Y1, Y2 = HT + HF, HT + HB                           # the entrance floor in the base, the base's top
PI = math.pi
rect = lambda x0, x1, z0, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def stone(name, pts, y0, h, out, power=1.3, about=None, **kw):
    """a stone-walled mass: its top `pts`, its faces carried out toward the foot"""
    A(name, {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in cw(pts)]}, "height": r4(h), "batter": {"out": out, "power": power, "steps": 8}, "at": [at(0, y0, 0)], **kw}, about=about)


def stair(name, x, z, d, y0, y1, w, about=None):
    """two flights with a landing between, climbing along d to the edge at (x, z), on their own masonry"""
    rise, run, land = .19, .32, 2.0; n = round((y1 - y0) / rise); a = n // 2; ym = y0 + (y1 - y0) * a / n
    for nm, foot, lo, hi, k in (("lower", (n * run + land), y0, ym, a), ("upper", (n - a) * run, ym, y1, n - a)):
        fx, fz, yaw = flight_foot((x - d[0] * foot, z - d[1] * foot), d, w)
        A(f"{name} {nm}", {"type": "flight", "width": w, "run": run, "base": r4(lo - y0), "top": r4(hi - y0), "steps": k, "ground": 0, "landing": 0, "at": [at(fx, y0, fz, yaw)]}, about=about if nm == "lower" else None)
    m = (n - a) * run + land / 2
    A(f"{name} landing", box(land if d[0] else w, w if d[0] else land, ym - y0, [at(x - d[0] * m, y0, z - d[1] * m)], walked=True))


# ------------------------------------------------------------------ the moat, the two levels of the inner ward, the bridge
INNER = [(-95, 62), (-84, 60), (-68, 47), (-67, 23), (-66, 1), (-85, -2), (-79, -42), (-73, -80), (-56, -78), (-54, -92), (-29, -89), (-28, -131), (30, -154), (32, -160), (56, -152),
         (95, -140), (145, -109), (139, -64), (148, -63), (144, -13), (149, -13), (134, 62)]
OUTER = [(177, 62), (191, -35), (189, -70), (185, -119), (84, -193), (62, -209), (-25, -211), (-41, -196), (-107, -129), (-117, -57), (-125, -4), (-130, 24), (-111, 26), (-106, 62)]
WARD = [(-55, 62), (-55, -15), (-60, -16), (-57, -34), (-47, -34), (-47, -50), (-28, -48), (-27, -56), (17, -60), (38, -60), (93, -58), (128, -55), (134, -54), (128, -7), (134, -6), (122, 62)]
WATER, DEEP = -7.0, 9.0


def grounds():
    stone("lower court", INNER, -DEEP, DEEP + .1, 2.5, about="the court below the inner ward on the moat's wall of great granite blocks", walked=True, railing=False)
    out = OUTER; bank = []
    for i, (x, z) in enumerate(out):                 # (the far bank: a strip of it behind its wall)
        a, b = out[max(0, i - 1)], out[min(len(out) - 1, i + 1)]; l = math.dist(a, b); bank.append((x + (a[1] - b[1]) / l * 7, z + (b[0] - a[0]) / l * 7))
    stone("far bank", out + bank[::-1], -DEEP, DEEP + .1, .8, 1, about="the moat's outer wall", walked=True, railing=False)
    stone("inner ward", WARD, 0, HT, 2.0, about="the inner ward (Honmaru): the plateau the tower stands on, cut off here to the south", walked=True)
    stair("court stair", 28, -60, (0, 1), .1, HT, 6.0, about="from the lower court (Yamazato) up to the tower")
    stair("south stair", 0, 62, (0, -1), 0, HT, 8.0, about="(the plateau runs on here in truth; a way up to it)")
    xs, zs = [p[0] for p in OUTER], [p[1] for p in OUTER]; x0, x1, z0, z1 = min(xs) - 2, max(xs) + 2, min(zs) - 2, 64; mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
    shore = OUTER + INNER[::-1]
    return {"pool": True, "hw": (x1 - x0) / 2, "hd": (z1 - z0) / 2, "w": 0, "depth": DEEP, "surface": WATER, "x": mx, "z": mz, "shore": [[r4(x - mx), r4(z - mz)] for x, z in shore]}


def bridge():
    (ax, az), (bx, bz) = (66.0, -145.0), (77.0, -201.0); L = math.dist((ax, az), (bx, bz)); ux, uz = (bx - ax) / L, (bz - az) / L; yaw = math.atan2(ux, uz); w = 5.4
    P = lambda s, t: (ax + ux * s + uz * t, az + uz * s - ux * t)     # (s along it, t across)
    st = [L * k / 6 for k in range(1, 6)]
    A("bridge piers", box(.9, .9, -WATER + DEEP + WATER - .9, [at(P(s, t)[0], -DEEP, P(s, t)[1], yaw) for s in st for t in (-2, 0, 2)]), about="GOKURAKUBASHI, the bridge of paradise, over the north moat (rebuilt 1965)")
    A("bridge beams", box(w + .6, 1.1, .6, [at(*(P(s, 0)[0], -.9, P(s, 0)[1]), yaw) for s in st])); A("bridge deck", box(w, L, .46, [at(*(P(L / 2, 0)[0], -.3, P(L / 2, 0)[1]), yaw)], walked=True))
    n = 24; posts = [(s, t) for t in (-w / 2 + .2, w / 2 - .2) for s in (L * k / n for k in range(n + 1))]
    A("bridge posts", box(.2, .2, 1.2, [at(P(s, t)[0], .16, P(s, t)[1], yaw) for s, t in posts]))
    A("bridge rails", {"type": "bars", "w": .12, "h": .12, "caps": False, "kind": "moulding", "lines": [[r4(v) for v in (*(P(0, t)[0], y, P(0, t)[1]), *(P(L, t)[0], y, P(L, t)[1]))] for t in (-w / 2 + .2, w / 2 - .2) for y in (.55, .85, 1.16)]})
    A("giboshi", {"type": "component", "use": "components/hoju", "params": {"s": .36}, "at": [at(P(s, t)[0], 1.36, P(s, t)[1]) for s, t in posts[::4]]}, about="the onion caps on its posts")


# ------------------------------------------------------------------ the tower's base and its forecourt
def base():
    b = [(-18, -18.5), (18, -18.5), (18, 18.5), (14.6, 18.5), (14.6, 43), (-16, 43), (-16, 18.5), (-18, 18.5)]
    stone("tower base", b, HT, HF, 2.5, 1.15, about="the stone base of the Tokugawa tower (1626), the forecourt before it where a small tower was meant to stand", walked=True)
    stone("tower base, upper", [(-17, -17.5), (17, -17.5), (17, 17.5), (3.2, 17.5), (3.2, 9), (9, 9), (9, -9), (-9, -9), (-9, 9), (-3.2, 9), (-3.2, 17.5), (-17, 17.5)], Y1, HB - HF, 1.0, about="its upper part round the entrance floor", flatRoof=True, railing=False)
    A("entrance", {"type": "wall", "width": 6.6, "height": HB - HF, "thickness": .9, "openings": [{"at": 3.3, "width": 2.6, "sill": 0, "springing": 3.2, "head": {"profile": "flat"}}], "at": [at(0, Y1, 16.0)]}, about="the way in, through the stone base")
    run, n = .29, 27; L = run * n
    A("floor 1", {"type": "prism", "plan": {"rect": [30.6, 32.2], "well": {"rect": [1.9, r4(L + .05)], "at": [-4, 0]}}, "height": .3, "walked": True, "at": [at(0, Y2 - .26, 0)]})
    fx, fz, yaw = flight_foot((-4, L / 2), (0, -1), 1.8); A("entrance stair", {"type": "flight", "width": 1.8, "run": run, "base": 0, "top": r4(HB - HF + .04), "steps": n, "landing": 0, "at": [at(fx, Y1, fz, yaw)]})
    stair("great stair", 14.6, 28, (-1, 0), HT, Y1, 6.0, about="the stair up to the forecourt")
    J.rail_path(A, "forecourt rail", [(-15.8, 19.5), (-15.8, 42.8), (14.4, 42.8), (14.4, 31.2)], Y1, 1.1, w=.09); J.rail_path(A, "forecourt rail 2", [(14.4, 24.8), (14.4, 19.5)], Y1, 1.1, w=.09)
    wx, wz = -.5, 35.4                               # KIMMEISUI, the well of golden water
    A("well curb", {"type": "enclosure", "plan": {"rect": [2.0, 2.0]}, "thickness": .25, "height": .9, "openings": [], "glass": False, "interior": False, "at": [at(wx, Y1, wz)]}, about="KIMMEISUI, the well of golden water, under its roof of 1626")
    A("well water", box(1.6, 1.6, .4, [at(wx, Y1, wz)]))
    A("well posts", box(.3, .3, 3.0, [at(wx + a * 2.3, Y1, wz + c * 2.3) for a in (-1, 1) for c in (-1, 1)])); A("well beams", {"type": "enclosure", "plan": {"rect": [4.9, 4.9]}, "thickness": .3, "height": .4, "openings": [], "glass": False, "interior": False, "at": [at(wx, Y1 + 3.0, wz)]})
    A("well roof", {"type": "roof", "form": "gablet", "width": 4.9, "length": 4.9, "pitch": 32, "overhang": 1.0, "hipH": .5, "lo": .45, "hi": 1.1, "upturn": .25, "flare": .15, "rest": True, "at": [at(wx, Y1 + 3.4, wz)]})


# ------------------------------------------------------------------ the tower
PITCH, OVER = 28, 1.8
TOWER = [(31.4, 33.0, 4.3), (30.8, 32.4, 4.5), (26.4, 28.4, 4.4), (26.4, 28.4, 4.2), (21.4, 23.4, 4.8), (16.4, 18.4, 4.8), (12.6, 14.4, 3.0), (12.6, 14.4, 4.2)]
GABLES = {1: ("ns", 25.0, 36), 3: ("ew", 9.0, 42), 4: ("ns", 16.5, 36)}      # on that storey's roof: its sides, width, pitch
FOOT = [sum(s[2] for s in TOWER[:k]) for k in range(len(TOWER) + 1)]
TAN = math.tan(math.radians(PITCH))


def tower():
    win = {"every": 2.2, "width": 1.1, "end": 1.4, "sill": 1.1, "springing": 2.5, "head": {"profile": "flat"}}
    st = [{"w": w, "l": l, "h": h} for w, l, h in TOWER]
    for k in (0, 2, 6): st[k]["roof"] = False
    st[6]["windows"] = False
    for k, (sides, w, p) in GABLES.items(): st[k]["gables"] = [{"side": s, "kind": "irimoya", "width": w, "pitch": p} for s in sides]
    o = lambda u, w, sill, top: {"at": u, "width": w, "sill": sill, "springing": top, "head": {"profile": "flat"}}
    st[7]["faces"] = {str(f): [o(0, 1.8, 0, 2.5), *(o(s * u, 1.3, .9, 2.5) for s in (-1, 1) for u in ((2.4, 4.6) if f % 2 == 0 else (2.5, 5.3)))] for f in range(4)}
    A("tower", {"type": "tiered", "storeys": st, "wall": {"t": .45}, "windows": win, "roof": {"pitch": PITCH, "overhang": OVER, "lo": .45, "hi": 1.1, "upturn": .45, "flare": .3},
                "top": {"pitch": 37, "hipH": .6, "ridgeEnds": {"use": "components/shachi", "inset": .5}}, "at": [at(0, Y2, 0)]},
      about="THE TOWER (1931, steel and concrete): five roofs of green copper outside, eight floors within; great gables one over the other to north and south, the top storey black and gold")
    y, (w, l, _) = Y2 + FOOT[7], TOWER[7]
    J.deck(A, "gallery", w / 2 + 1.35, l / 2 + 1.35, w / 2 - .05, l / 2 - .05, y, .2, walked=True, railing=False, _about="the gallery round the top, 45 m over the ward")
    J.rail(A, "gallery rail", w / 2 + 1.25, l / 2 + 1.25, y, 1.1, posts=1.2, w=.1)
    gilt(y)


TIGER = [(-1.15, .1), (-.75, 0), (-.7, .3), (-.2, .28), (.2, .02), (.5, 0), (.45, .35), (.75, .42), (.95, .15), (1.25, .12), (1.1, .5), (1.3, .6), (1.32, .9), (1.05, 1.1), (.85, 1.02), (.6, .9), (-.1, .8), (-.65, .95), (-.95, .8), (-1.2, 1.15), (-1.5, 1.2), (-1.52, 1.08), (-1.25, .98), (-1.1, .6)]
CRANE = [(-.9, .05), (-.4, .2), (-.75, .75), (-.2, .5), (0, .55), (.25, .95), (.3, .5), (.55, .55), (.95, .75), (1.0, .68), (.6, .38), (.3, .2), (-.2, .1)]


def gilt(y):
    """the gold: tigers under the gallery, cranes over it, the pendants and mounts of the great gables"""
    def faces(pts, d, v, offs):
        w, l, _ = TOWER[7]; return [at(*p) for u in offs for s in (-1, 1) for p in ((u, v, s * (l / 2 + d), 0 if s > 0 else PI), (s * (w / 2 + d), v, u, s * PI / 2))]
    relief = lambda pts: Mesh().plate(pts, -.03, .07).part()
    A("tigers", {**relief(TIGER), "at": faces(TIGER, 0, y - 1.55, (-4.1, 4.1))}, about="the gilt crouching tigers (fukko) under the gallery")
    A("cranes", {**relief(CRANE), "at": faces(CRANE, 0, y + 2.75, (-3.5, 0, 3.5))}, about="gilt cranes over the gallery")
    for k, (sides, gw, p) in GABLES.items():
        for nm, half, sd in (("ns", TOWER[k][1] / 2, 1), ("ew", TOWER[k][0] / 2, 0)):
            if nm != sides: continue
            up = TOWER[k + 1][1 - (not sd)] / 2; y0 = Y2 + FOOT[k + 1]; eave = y0 - OVER * TAN; d = half + OVER
            front = d + (up - d) * .12 + .3; yb = eave + (y0 + (half - up) * TAN - eave) * .12 - .25; apex = yb + gw / 2 * math.tan(math.radians(p)); k1 = gw / 25
            drop = [(0, 0), (.9, -.75), (1.5, -1.7), (.75, -1.45), (.45, -2.1), (0, -2.9), (-.45, -2.1), (-.75, -1.45), (-1.5, -1.7), (-.9, -.75)]
            m = Mesh().plate([(u * k1 ** .6, v * k1 ** .6) for u, v in drop], -.12, .1)
            spot = lambda u, v, out: [at(*((u, v, q * (front + out), 0) if sd else (q * (front + out), v, u, PI / 2))) for q in (-1, 1)]; n = 5 if gw > 20 else 3
            A(f"gable beams {k}", box(gw * .8, .3, .5, spot(0, yb + .9, 0))); A(f"gable windows {k}", box(.95, .2, 1.2, [p for j in range(n) for p in spot((j - (n - 1) / 2) * 1.3, yb + 2.1, 0)]))
            A(f"gable mounts {k}", box(1.5, .4, .36, [p for u in (-.33, 0, .33) for p in spot(u * gw, yb + .97, 0)]))
            A(f"gable pendants {k}", {**m.part(), "at": [at(*((0, apex - .15, s * front, 0 if s > 0 else PI) if sd else (s * front, apex - .15, 0, s * PI / 2))) for s in (-1, 1)]}, about="the gilt pendants (gegyo) under the gables' points")


def trees():
    A("pines", {"type": "marker", "role": "plant", "at": [at(x, HT, z) for x, z in ((-44, 30), (-46, 8), (-42, -22), (50, 20), (60, -20), (78, 34), (96, -30), (108, 12), (44, -46), (-20, -44))], "data": {"kind": "tree", "species": "maple", "height": 8}}, about="the ward's trees")


if __name__ == "__main__":
    write_json("assets/architecture/components/shachi.json", {"name": "Shachihoko", "_about": "THE SHACHIHOKO, the tiger-headed fish on the ends of a Japanese castle's ridge, its head down and its tail up against fire: 2.1 m tall, facing into the ridge (-z). Written by code/tools/archgen/osaka_castle.py.",
               "params": {"detail": 4}, "build": ["shachi"], "parts": {"shachi": {**shachi(1.2, .14).part(), "at": [[0, 0, 0, 0]]}}})
    moat = grounds(); bridge(); base(); tower(); trees()
    gold = [n for n in S.D.parts if n.startswith(("gable pendants", "gable mounts"))] + ["tigers", "cranes", "tower/ridge ends/shachi"]
    steps = [f"{n} {k}" for n in ("great stair", "court stair", "south stair") for k in ("upper", "lower", "landing")]
    wall = ["lower court", "far bank", "inner ward", "tower base", "tower base, upper"] + steps
    S.write("OSAKA CASTLE, Osaka-jo: begun by Toyotomi Hideyoshi in 1583, its walls and moats built anew by the Tokugawa in 1620-29 of granite blocks up to 130 tons. The tower, burnt by lightning in 1665, was raised again in 1931 after a painted screen of the siege of 1615: white walls, green roofs, two great gables one over the other, gilt tigers on the black top storey. Here with its stone base and forecourt, the north half of the inner ward and the moat round it, and the Gokurakubashi. Written by code/tools/archgen/osaka_castle.py.",
            [{"parts": gold, "pattern": "roofs/gold leaf", "palette": "gold"}, {"parts": ["tower/storey 7", "tower/storey 8"], "surface": "wall", "pattern": "stone/plaster", "palette": "lacquer-black", "_about": "the top storey black"},
             {"parts": ["gallery", "gallery rail"] + [n for n in S.D.parts if n.startswith(("gable beams", "gable windows"))], "pattern": "timber/planks", "palette": "lacquer-black"},
             {"parts": ["well posts", "well beams", "forecourt rail", "forecourt rail 2"], "pattern": "timber/planks", "palette": "walnut"}, {"parts": ["well water"], "color": "#3f5a5c", "accent": "#31484a", "pat": "plain"},
             {"parts": ["bridge deck", "bridge beams", "bridge rails", "bridge posts", "giboshi"], "pattern": "timber/planks", "palette": "walnut"}, {"parts": ["bridge piers", "well curb"], "pattern": "stone/ashlar fine", "palette": "granite"},
             {"parts": ["kind:roof"], "surface": "roof", "pattern": "roofs/tube tiles", "palette": "copper", "_about": "copper laid as tiles, gone green"}, {"parts": ["kind:roof"], "color": "#efebe2", "accent": "#d9d3c6"},
             {"parts": wall, "surface": "wall", "pattern": "stone/rubble", "palette": ["#a79d8c", "#8f8677", "#bab1a0", "#5f584c"], "scale": 2.2, "_about": "great blocks of granite, warm and grey"}, {"parts": steps, "pattern": "floors/flagstones", "palette": "granite"}, {"parts": wall, "pattern": "stone/sand", "palette": "gravel"},
             {"parts": ["entrance stair", "floor 1", "tower"], "surface": "floor", "pattern": "timber/planks", "palette": "pine"}, {"parts": ["entrance stair"], "pattern": "timber/planks", "palette": "pine"}, {"pattern": "stone/plaster", "palette": "plaster-white"}],
            {"color": "#a79d8c", "accent": "#7f776a", "pat": "ashlar"}, era="Edo, Showa", region="Japan, Osaka", site={"moat": moat})
    write_json("assets/doors/osaka-castle.json", {"name": "Osaka Castle: doors", "building": "osaka-castle", "doors": [
        {"_about": "the way in through the stone base", "part": ["entrance"], "style": "japanese-castle", "open": 1.5}, {"_about": "the top storey's doors onto the gallery", "part": ["tower/storey 8"], "style": "japanese-castle"}]})
    index_add(("Doors", "doors/osaka-castle")); index_add(("Architecture", "architecture/components/shachi"))
    print(len(S.D.parts), "parts")
