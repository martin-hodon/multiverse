"""ACHAEMENID PERSIAN PIECES shared by the generators (2026-12-22, written for persepolis.py; for Pasargadae, Susa's
Apadana, Naqsh-e Rustam's tombs, a Persian palace anywhere):

  COLUMNS (geometry: part dicts without `at`, or parts added to a Doc)
    bell_base(r)                     the BELL BASE: an upturned bell of lotus petals under a torus (porticoes)
    square_base(r)                   the hall columns' SQUARE BASE: two stepped plinths and a torus -> [(suffix, dict)]
    BASE_H["bell"|"square"](r)       their heights
    column(D, name, pts, y, r, H, base, stand, ...)  shafts on their bases: whole ones and broken stumps -> [(x, top, z)]
    capital(D, name, tops, r, ...)   the COMPOSITE CAPITAL from the shaft's head up: the bell of drooping palm leaves, the
                                     calyx of upright ones, the upright block of DOUBLE VOLUTES (`upto` stops it short:
                                     a broken capital), and the PROTOME (kind bull, lion or griffin) on top
    protome(D, name, pts, k, kind, yaw)   the DOUBLE PROTOME: two beasts' foreparts back to back, kneeling, the roof beam's
                                     saddle between their necks -- bull (Apadana), lion, griffin (the homa of the Gate)
  GUARDIANS
    guardian(D, name, place, jx, human, ruin)  a colossal BULL or human-headed winged bull (LAMASSU) in high relief on a
                                     door jamb, its forepart in the round (the Gate of All Nations); `ruin`: only the legs
                                     and the body's lower half (the Hall of a Hundred Columns' portico, the Unfinished Gate)
  DOORS
    frame(D, name, frames, y, ...)   STONE DOOR AND WINDOW FRAMES: jambs, lintel, the cavetto (Egyptian gorge) cornice
  RELIEFS as patterns (panels family: assets/patterns/panels.json, one line each, a rerun replaces it in place; grey
  limestone in the palette's four tones: 0 the stone, 1 the shadowed ground, 2 the deep cuts, 3 the lit relief)
    "persepolis guards[ left]"       Persian guards (the Immortals): fluted crowns, robes, spears upright, quivers
    "persepolis nobles[ left]"       Persian and Median nobles walking, one turned to the man behind
    "persepolis tribute[ left]"      a tribute delegation: an usher, bearers with vessels, a ram; a cypress between
    "persepolis tribute bull[ left]" the same with a bull led on a rope
    "persepolis rosettes"            a band of twelve-petalled rosettes between fillets
    "persepolis stair centre"        a stair's central panel: four guards a side facing the inscription tablet, the
                                     winged disc over it between two seated sphinxes
    "persepolis king[ left]"         a door jamb's relief: the king striding, a servant holding the parasol over him
    "persepolis tomb relief"         a royal tomb's upper register: the king on his stepped base before the fire altar,
                                     the winged figure over them, the throne platform carried by two rows of subjects
    "persepolis lion bull[ left]"    the LION ATTACKING THE BULL, one plaque (its own silhouette: lion_bull_part)
  relief_band(D, name, side, face, t0, t1, y, h, proud)   a register's band standing out of a wall face
  lion_bull_part(places, flip)       the lion-and-bull plaque as a `screen` cut to its silhouette (mesopotamia.silhouette)
  relief_stair(D, name, ...)         AN APADANA STAIRWAY: a facade of relief wings with a central projection -- two flights
                                     climbing toward each other's heads round the landing whose front is the central panel,
                                     the lion and bull on the flights' faces -- and an outer flight at each end
  Merlons: mesopotamia.Merlons (the Persians crowned their parapets with the same stepped merlons)
  install()                          the patterns into panels.json; ensure_palette(name, colours)

Figures face +x (to the viewer's right) unless flipped; a pattern's u runs to the viewer's right on every face.
"""
import os, re, json, math, fcntl
from kit import blob_loft, horn_loft, r4
import mesopotamia as M
from egypt import cornice

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
PANELS = os.path.join(ROOT, "assets/patterns/panels.json")
PALETTE = "persepolis-limestone"
PALETTES = {"persepolis-limestone": ["#b6b0a5", "#9d968b", "#6f6a62", "#cdc8bd"],     # the Kuh-e Rahmat's grey limestone
            "persepolis-polished": ["#706b63", "#5f5a53", "#47433e", "#837e75"],     # the Tachara's dark polished stone
            "persepolis-terrace": ["#aba59a", "#a39d92", "#b1aba0", "#8e897f"],      # the terrace's fitted blocks, close tones
            "persepolis-rock": ["#8b857b", "#79736a", "#5d5850", "#9f988d"],         # the mountain's weathered grey-brown rock
            "persepolis-mudbrick": ["#a08a6c", "#927d60", "#76644d", "#b09a7c"]}     # straw-mud plaster on mud brick
S, G, D_, L = 0, 1, 2, 3                    # the palette's slots: stone, ground (shadowed), deep cut, lit relief


def ensure_palette(name, colours):
    """a palette added to palettes.json once, under the index lock (as mausoleum.py's)"""
    with open("/home/martin/store/apps/multiverse/temp/index.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            pp = os.path.join(ROOT, "assets", "patterns", "palettes.json")
            txt = open(pp).read()
            if name in json.loads(txt)["palettes"]: return
            end = txt.rstrip().rfind("}", 0, len(txt.rstrip()) - 1)
            txt = txt[:end].rstrip() + f',\n  "{name}": [{", ".join(json.dumps(c) for c in colours)}]' + "\n " + txt[end:]
            json.loads(txt)
            open(pp, "w").write(txt)
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


# ================================================================ COLUMNS
def bell_base(r, sides=12):
    """the BELL BASE (a loft, foot at 0): an upturned bell of lotus petals, a fillet, the torus under the shaft"""
    sec = lambda s, a: {"s": r4(r * s), "a": r4(r * a), "b": r4(r * a)}
    return {"type": "loft", "axis": "y", "sides": sides, "smooth": 1,
            "sections": [sec(0, 1.95), sec(.12, 1.95), sec(.4, 1.8), sec(.8, 1.45), sec(1.08, 1.2), sec(1.15, 1.3), sec(1.38, 1.36), sec(1.6, 1.22), sec(1.7, 1.02)]}


def square_base(r):
    """the SQUARE BASE of the halls' columns: two stepped plinths and a torus -> [(suffix, part dict)], foot at 0"""
    return [("plinth", {"type": "box", "width": r4(r * 2.9), "length": r4(r * 2.9), "height": r4(r * .5)}),
            ("plinth top", {"type": "box", "width": r4(r * 2.3), "length": r4(r * 2.3), "height": r4(r * .45), "y": r4(r * .5)}),
            ("torus", {"type": "loft", "axis": "y", "sides": 10, "smooth": 0, "y": r4(r * .95),
                       "sections": [{"s": 0, "a": r4(r * 1.2), "b": r4(r * 1.2)}, {"s": r4(r * .22), "a": r4(r * 1.36), "b": r4(r * 1.36)},
                                    {"s": r4(r * .44), "a": r4(r * 1.22), "b": r4(r * 1.22)}, {"s": r4(r * .5), "a": r4(r * 1.02), "b": r4(r * 1.02)}]})]


BASE_H = {"bell": lambda r: r * 1.7, "square": lambda r: r * 1.45}


def column(D, name, pts, y, r, H, base="bell", stand=None, stumps=(0.6, 1.0, 1.4, 2.2, 0.0, 0.0), rng=None, sides=16, about=None):
    """COLUMNS of radius r at the points (x, z), their feet at y: every one on its base (`bell` or `square`); those whose
    index is in `stand` (all if None) whole, H high from the base's top, fluted (the finish's), tapering; the rest broken
    stumps of a drum or two, their heights drawn from `stumps` by `rng` (0: the base alone). Returns the standing
    shafts' heads [(x, y, z)]."""
    bh = BASE_H[base](r)
    place = lambda P, dy=0.0: [[r4(x), r4(y + dy), r4(z), 0] for x, z in P]
    if base == "bell":
        D.add(f"{name} bases", {**bell_base(r), "at": place(pts)}, about)
    else:
        for k, (sfx, d) in enumerate(square_base(r)):
            dy = d.pop("y", 0.0)
            D.add(f"{name} base {sfx}", {**d, "at": place(pts, dy)}, about if k == 0 else None)
    up = [p for k, p in enumerate(pts) if stand is None or k in stand]
    if up: D.add(f"{name} shafts", {"type": "column", "radius": r4(r), "height": r4(H), "sides": sides, "taper": 0.92, "at": place(up, bh - 0.05)})
    groups = {}
    for k, p in enumerate(pts):
        if stand is None or k in stand: continue
        h = rng.choice(stumps) if rng else stumps[k % len(stumps)]
        if h: groups.setdefault(h, []).append(p)
    for h, P in sorted(groups.items()):
        D.add(f"{name} stumps {int(h * 10)}", {"type": "column", "radius": r4(r), "height": r4(h), "sides": sides, "at": place(P, bh - 0.05)})
    return [(x, y + bh - 0.05 + H, z) for x, z in up]


CAP_H = {"bell": 1.25, "calyx": 1.7, "volutes": 4.2}     # (in shaft radii: the capital's stages, bottom up)


def capital(D, name, tops, r, upto="protome", kind="bull", yaw=0.0, about=None):
    """THE COMPOSITE CAPITAL on the shafts' heads `tops` [(x, y, z)], its stages bottom up -- the BELL of drooping palm
    leaves, the CALYX of upright ones flaring to the top, the upright block of DOUBLE VOLUTES (two pairs of scrolls on each
    broad face, at its head and its foot), the PROTOME of two beasts back to back -- stopped after `upto` (bell, calyx,
    volutes, protome: what is left of a broken capital). The volute block's broad faces look along z (yaw 0). Returns the
    height of its top over the shaft's head."""
    stages = ["bell", "calyx", "volutes", "protome"][: ["bell", "calyx", "volutes", "protome"].index(upto) + 1]
    at = lambda dy: [[r4(x), r4(y + dy), r4(z), r4(yaw)] for x, y, z in tops]
    sec = lambda s, a, n=2.0: {"s": r4(r * s), "a": r4(r * a), "b": r4(r * a), "n": n}
    h = 0.0
    if "bell" in stages:   # (the drooping leaves: a dome, widest at its foot, the leaves' tips hanging over the shaft's head)
        D.add(f"{name} bell", {"type": "loft", "axis": "y", "sides": 16, "smooth": 1, "at": at(-0.05),
                               "sections": [sec(0, 1.0), sec(.12, 1.55), sec(.3, 1.6), sec(.75, 1.35), sec(1.1, .95), sec(1.25, .8)]},
              about or "the COMPOSITE CAPITALS: the bell of drooping palm leaves...")
        h = CAP_H["bell"] * r
    if "calyx" in stages:  # (the upright leaves flaring to a wide lip)
        D.add(f"{name} calyx", {"type": "loft", "axis": "y", "sides": 16, "smooth": 1, "at": at(h - 0.05),
                                "sections": [sec(0, .8), sec(.5, 1.0), sec(1.2, 1.45), sec(1.55, 1.7), sec(1.7, 1.6)]},
              "...the calyx of upright leaves flaring over it...")
        h += CAP_H["calyx"] * r
    if "volutes" in stages:
        bw, bd, bh = 2.3 * r, 1.4 * r, CAP_H["volutes"] * r
        D.add(f"{name} volute block", {"type": "box", "width": r4(bw), "length": r4(bd), "height": r4(bh), "at": at(h - 0.05)},
              "...the upright block of double volutes...")
        c, s = math.cos(yaw), math.sin(yaw); vr = 0.62 * r
        pts = []
        for x, y, z in tops:
            for lx in (-1, 1):
                for ly in (vr + 0.05, bh - vr - 0.05):
                    for lz in (-1, 1):
                        X, Z = lx * (bw / 2 - vr), lz * (bd / 2 + 0.04)
                        pts.append([r4(x + X * c + Z * s), r4(y + h + ly), r4(z - X * s + Z * c), r4(yaw)])
        # (each scroll a flat disc on the block's broad face, its eye a boss)
        D.add(f"{name} volutes", {"type": "loft", "axis": "z", "sides": 12, "smooth": 1, "at": pts,
                                  "sections": [{"s": r4(-0.1 * r), "a": r4(vr), "b": r4(vr)}, {"s": r4(0.1 * r), "a": r4(vr), "b": r4(vr)}, {"s": r4(0.16 * r), "a": r4(vr * .45), "b": r4(vr * .45)}]},
              "...the scrolls, two pairs on each broad face, at its head and its foot")
        h += bh
    if "protome" in stages:
        protome(D, f"{name} {kind}s", [(x, y + h - 0.1, z) for x, y, z in tops], r * 1.2, kind=kind, yaw=yaw + math.pi / 2)
        h += 2.9 * r * 1.2
    return h


def protome(D, name, pts, k, kind="bull", yaw=0.0, sides=12, smooth=2):
    """THE DOUBLE PROTOME: two beasts' foreparts back to back along local x, kneeling, the saddle for the roof beam
    between their necks; k a scale (a 0.8 m shaft: 1.0), pts (x, y, z) the foot. kind: "bull" (round horns, the broad
    muzzle: the Apadana's), "lion" (the mane in a ruff, the jaws open) or "griffin" (the homa: an eagle's beak, a crest,
    long ears and horns -- the Gate of All Nations')"""
    at = [[r4(x), r4(y), r4(z), r4(yaw)] for x, y, z in pts]
    c, sn = math.cos(yaw), math.sin(yaw)
    def where(pts_, turn=0.0):
        return [[r4(x + lx * k * c + lz * k * sn), r4(y + ly * k), r4(z - lx * k * sn + lz * k * c), r4(yaw + turn)] for x, y, z in pts for lx, ly, lz in pts_]
    D.add(f"{name} bodies", {"type": "loft", "axis": "x", "sides": sides, "smooth": smooth, "at": at,
                             "sections": [{"s": r4(-3.2 * k), "v": r4(1.5 * k), "a": r4(0.5 * k), "b": r4(0.55 * k)}, {"s": r4(-2.2 * k), "v": r4(1.3 * k), "a": r4(0.9 * k), "b": r4(1.0 * k)},
                                          {"s": 0.0, "v": r4(1.1 * k), "a": r4(1.0 * k), "b": r4(1.1 * k)}, {"s": r4(2.2 * k), "v": r4(1.3 * k), "a": r4(0.9 * k), "b": r4(1.0 * k)},
                                          {"s": r4(3.2 * k), "v": r4(1.5 * k), "a": r4(0.5 * k), "b": r4(0.55 * k)}]},
          {"bull": "the DOUBLE-BULL capital: two kneeling bulls' foreparts back to back, the roof beam's saddle between their necks",
           "lion": "the DOUBLE-LION capital: two lions' foreparts back to back",
           "griffin": "the DOUBLE-GRIFFIN (homa) capital: two griffins' foreparts back to back"}[kind])
    HEAD = {"bull": ((2.5, 2.25, .62, .7), (2.85, 2.42, .64, .66), (3.2, 2.3, .58, .55), (3.5, 2.1, .5, .46), (3.75, 1.95, .44, .38), (3.9, 1.9, .36, .3), (3.97, 1.89, .2, .16)),
            "lion": ((2.45, 2.3, .66, .72), (2.8, 2.45, .66, .7), (3.15, 2.38, .58, .6), (3.45, 2.25, .48, .48), (3.65, 2.18, .38, .36), (3.75, 2.16, .24, .22)),
            "griffin": ((2.5, 2.35, .5, .58), (2.8, 2.55, .5, .55), (3.1, 2.5, .42, .45), (3.3, 2.42, .3, .32), (3.4, 2.4, .16, .18))}[kind]
    for sx, nm in ((-1, "west"), (1, "east")):
        first = sx < 0
        D.add(f"{name} head {nm}", {"type": "loft", "axis": "x", "sides": sides, "smooth": smooth, "at": at,
                                    "sections": sorted(({"s": r4(sx * a * k), "v": r4(v * k), "a": r4(w * k), "b": r4(h * k), "n": 3.0} for a, v, w, h in HEAD), key=lambda q: q["s"])},
              "the heads turned out over the column's two sides" if first else None)
        if kind == "bull":
            for d_, side in ((-1, "north"), (1, "south")):
                D.add(f"{name} horn {nm} {side}", {**horn_loft([(sx * f_ * k, v_ * k, d_ * l_ * k) for l_, v_, f_ in
                                                                 ((0.45, 2.82, 2.7), (0.66, 2.92, 2.9), (0.8, 3.04, 3.1), (0.8, 3.18, 3.3), (0.7, 3.28, 3.45))],
                                                                r4(0.16 * k), r4(0.04 * k), axis="x", sides=6, smooth=1, even=True), "at": at, "cantilever": True},
                      "the horns, round and tapering: out from the poll, forward and up" if first and d_ < 0 else None)
            D.add(f"{name} ears {nm}", {**blob_loft(0.2 * k, 0.06 * k, 0.1 * k, sides=6), "at": where([(sx * 2.77, 2.49, d_ * 0.68) for d_ in (-1, 1)], math.pi / 2)})
            D.add(f"{name} muzzle {nm}", {**blob_loft(0.15 * k, 0.22 * k, 0.28 * k, sides=6), "at": where([(sx * 3.82, 1.9, 0.0)])})
        elif kind == "lion":
            # (the mane: a ruff of locks round the neck, wider than the head; the jaws open, the lower one dropped)
            D.add(f"{name} mane {nm}", {"type": "loft", "axis": "x", "sides": 12, "smooth": 1, "at": at,
                                        "sections": sorted(({"s": r4(sx * a * k), "v": r4(v * k), "a": r4(w * k), "b": r4(h * k), "n": 2.0} for a, v, w, h in
                                                            ((2.0, 1.9, .95, 1.05), (2.45, 2.2, 1.0, 1.1), (2.75, 2.35, .8, .9), (2.9, 2.4, .5, .55))), key=lambda q: q["s"])},
                  "the manes, a ruff of locks round the necks" if first else None)
            D.add(f"{name} jaw {nm}", {**blob_loft(0.3 * k, 0.09 * k, 0.24 * k, sides=6), "at": where([(sx * 3.5, 1.95, 0.0)])}, "the lower jaws dropped: the mouths open" if first else None)
            D.add(f"{name} ears {nm}", {**blob_loft(0.08 * k, 0.12 * k, 0.1 * k, sides=6), "at": where([(sx * 2.8, 2.82, d_ * 0.4) for d_ in (-1, 1)])})
        else:
            # (the homa: the eagle's beak hooked down, a crest of feathers up the back of the head, long ears, the horns)
            D.add(f"{name} beak {nm}", {**horn_loft([(sx * a * k, v * k, 0.0) for a, v in ((3.3, 2.45), (3.6, 2.4), (3.82, 2.26), (3.9, 2.08))],
                                                    r4(0.2 * k), r4(0.03 * k), axis="x", sides=6, smooth=1, even=True), "at": at},
                  "the eagles' beaks, hooked" if first else None)
            D.add(f"{name} crest {nm}", {**horn_loft([(sx * a * k, v * k, 0.0) for a, v in ((2.35, 2.6), (2.6, 2.95), (2.75, 3.2), (2.82, 3.4))],
                                                     r4(0.2 * k), r4(0.05 * k), axis="x", sides=6, smooth=1, even=True), "at": at},
                  "the crests of feathers up the backs of the heads" if first else None)
            for d_, side in ((-1, "north"), (1, "south")):
                D.add(f"{name} ear {nm} {side}", {**horn_loft([(sx * a * k, v * k, d_ * w * k) for a, v, w in ((2.85, 2.8, .3), (2.95, 3.15, .38), (3.0, 3.45, .42))],
                                                               r4(0.1 * k), r4(0.03 * k), axis="x", sides=5, smooth=1, even=True), "at": at},
                      "the long ears pricked up" if first and d_ < 0 else None)
        D.add(f"{name} eyes {nm}", {**blob_loft(0.1 * k, 0.07 * k, 0.05 * k, sides=6), "at": where([(sx * 3.05, 2.42, d_ * 0.5) for d_ in (-1, 1)])})
        D.add(f"{name} legs {nm}", {"type": "loft", "axis": "y", "sides": 8, "smooth": 1, "at": where([(sx * 2.35, 0.0, d_ * 0.5) for d_ in (-1, 1)]),
                                    "sections": [{"s": r4(s_ * k), "a": r4(a_ * k), "b": r4(b_ * k), "n": 2.4} for s_, a_, b_ in ((0.0, 0.24, 0.24), (0.45, 0.22, 0.2), (1.2, 0.3, 0.28))]},
              "the forelegs folded under the chest as the beast kneels" if first else None)
        D.add(f"{name} forearms {nm}", {"type": "loft", "axis": "x", "sides": 8, "smooth": 1, "at": where([(0.0, 0.0, d_ * 0.5) for d_ in (-1, 1)]),
                                        "sections": sorted(({"s": r4(sx * s_ * k), "v": r4(v_ * k), "a": r4(a_ * k), "b": r4(b_ * k), "n": 2.4} for s_, v_, a_, b_ in
                                                            ((2.2, 0.2, 0.22, 0.2), (2.6, 0.18, 0.19, 0.18), (3.05, 0.13, 0.11, 0.11))), key=lambda q: q["s"])})


# ================================================================ GUARDIANS on the gates' jambs
def guardian(D, name, place, jx, human, ruin=False, eyes=True, wings=False):
    """a colossal BULL (human=False) or human-headed winged bull, LAMASSU (human=True), carved in HIGH RELIEF on a door
    jamb: its flank a deep relief out of the jamb's passage face, the back of the body merged into the jamb block; past the
    jamb's end the forepart in the round, its chest on the jamb's own axis; legs relief slabs on the flank (the lamassu's
    fifth leg: two seen from the front, four from the side); the lamassu's wing a stack of feather bands along the flank,
    rising over the back. place (x, y, z, yaw): the floor at the jamb's passage face under the beast's middle, local +z out
    of the portal; jx the side (local x) the jamb lies on (+1 or -1). `eyes` False: the faces as they are now, defaced, no
    eyes carved (2026-12-22, critic: the almond eyes read as a cartoon's); `wings` (lamassu): the GREAT WING as well -- a
    plate in relief on the jamb's passage face from the shoulder curving up and sweeping back along the jamb's top (the
    Gate of All Nations'), returned as part name. `ruin`: the legs and the lower half of the body only
    (what stands of the Hall of a Hundred Columns' portico bulls). (Persepolis's own, 2026-12-21, four passes; shared
    2026-12-22.)"""
    A = D.add
    x, y, z, yaw = place
    c, sn = math.cos(yaw), math.sin(yaw)
    def at(pts):
        return [[r4(x + lx * c + lz * sn), r4(y + ly), r4(z - lx * sn + lz * c), yaw] for lx, ly, lz in pts]
    J = 1.1
    sq = lambda s_, u, v, a, b: {"s": s_, "u": r4(jx * u), "v": v, "a": a, "b": b, "n": 3.0}
    secs = [sq(-2.7, -0.1, 3.1, 0.45, 0.95), sq(-2.3, -0.12, 3.1, 0.52, 1.15), sq(0.6, -0.12, 3.15, 0.52, 1.15), sq(1.2, -0.1, 3.12, 0.55, 1.2),
            sq(1.7, 0.15, 3.07, 0.68, 1.3), sq(2.1, 0.6, 3.03, 0.76, 1.4), sq(2.5, J, 3.0, 0.8, 1.42), sq(2.85, J, 3.05, 0.72, 1.3)]
    if ruin:   # (broken off above the belly: the section's top cut down to 2.6 m)
        secs = [{**q, "v": r4(2.15 + (min(q["v"] + q["b"], 2.65) - 2.15) / 2), "b": r4((min(q["v"] + q["b"], 2.65) - 2.15) / 2 + 0.3)} for q in secs]
    rear = [(-jx * 0.18, 0.0, -2.2)] + ([(-jx * 0.18, 0.0, 1.0)] if human else [])
    front = [(jx * (J - 0.42), 0.0, 2.15), (jx * (J + 0.42), 0.0, 2.15)]
    A(f"{name} hooves", {"type": "box", "width": 0.9, "length": 0.8, "height": 0.35, "at": at(rear)})
    A(f"{name} fore hooves", {"type": "box", "width": 0.7, "length": 0.8, "height": 0.75, "at": at([(a_, -0.4, c_) for a_, b_, c_ in front])})
    A(f"{name} legs", {"type": "box", "width": 0.8, "length": 0.62, "height": 2.15, "at": at(rear)}, "the hind legs, relief slabs on the flank" if jx > 0 else None)
    A(f"{name} forelegs", {"type": "box", "width": 0.62, "length": 0.62, "height": 2.15, "at": at(front)}, "the forelegs in the round under the chest" if jx > 0 else None)
    A(f"{name} body", {"type": "loft", "axis": "z", "sides": 14, "smooth": 2, "at": [list(place)], "sections": secs},
      (("the LAMASSU: winged bulls with crowned, bearded men's heads -- in high relief on the jambs' passage faces, their "
        "foreparts standing out of the portal") if human else
       ("the colossal BULLS, broken above the belly: the legs and the lower body standing on their jambs" if ruin else
        "the colossal BULLS: high relief on the jambs, the foreparts in the round")) if jx > 0 else None)
    if ruin: return
    U = jx * J
    if human:
        lf = lambda secs_, n_=3.0: {"type": "loft", "axis": "y", "sides": 12, "smooth": 2, "at": [list(place)],
                                     "sections": [{"s": s_, "u": r4(U), "v": v_, "a": a_, "b": b_, "n": n_} for s_, v_, a_, b_ in secs_]}
        A(f"{name} face", lf([(4.05, 2.45, 0.46, 0.48), (4.5, 2.5, 0.52, 0.55), (5.0, 2.45, 0.5, 0.53), (5.5, 2.35, 0.46, 0.48)]),
          "the man's face over the breast (its features broken: the brow, the nose's ridge)" if jx > 0 else None)
        A(f"{name} beard", lf([(2.75, 2.75, 0.42, 0.28), (3.4, 2.85, 0.52, 0.32), (4.0, 2.85, 0.55, 0.3), (4.45, 2.8, 0.5, 0.25)], 6.0),
          "the long square-cut beard" if jx > 0 else None)
        A(f"{name} beard curls", {"type": "box", "width": 0.8, "length": 0.1, "height": 0.12, "at": at([(U, y_, 3.1) for y_ in (3.1, 3.45, 3.8, 4.15)])},
          "its rows of curls" if jx > 0 else None)
        A(f"{name} nose", {"type": "loft", "axis": "y", "sides": 8, "smooth": 2, "at": [list(place)],
                           "sections": [{"s": s_, "u": r4(U), "v": v_, "a": a_, "b": b_, "n": 2.4} for s_, v_, a_, b_ in
                                        ((4.42, 3.1, 0.1, 0.09), (4.6, 3.07, 0.075, 0.08), (4.9, 3.0, 0.05, 0.05))]})
        A(f"{name} brow", {**horn_loft([(U - 0.38, 4.87, 2.9), (U - 0.2, 4.95, 3.0), (U, 4.93, 3.04), (U + 0.2, 4.95, 3.0), (U + 0.38, 4.87, 2.9)], 0.06, 0.06, axis="x", sides=6),
                           "at": [list(place)]})
        if eyes:
            A(f"{name} eyes", {**blob_loft(0.12, 0.06, 0.06), "at": at([(U + d_ * 0.19, 4.76, 3.01) for d_ in (-1, 1)])}, "the large almond eyes" if jx > 0 else None)
            A(f"{name} eye sockets", {**blob_loft(0.16, 0.09, 0.035, sides=6), "at": at([(U + d_ * 0.19, 4.76, 3.0) for d_ in (-1, 1)])})
            A(f"{name} pupils", {**blob_loft(0.035, 0.035, 0.02, sides=6), "at": at([(U + d_ * 0.19, 4.76, 3.065) for d_ in (-1, 1)])})
        A(f"{name} cheeks", {**blob_loft(0.12, 0.15, 0.06), "at": at([(U + d_ * 0.29, 4.47, 2.99) for d_ in (-1, 1)])})
        A(f"{name} moustache", {**horn_loft([(U - 0.32, 4.27, 3.0), (U - 0.16, 4.35, 3.08), (U, 4.37, 3.1), (U + 0.16, 4.35, 3.08), (U + 0.32, 4.27, 3.0)], 0.055, 0.055, axis="x", sides=6),
                                "at": [list(place)]}, "the moustache curling down over the lips" if jx > 0 else None)
        A(f"{name} mouth", {**blob_loft(0.13, 0.014, 0.02, sides=6), "at": at([(U, 4.293, 3.12)])})
        A(f"{name} ears", {**blob_loft(0.1, 0.24, 0.16), "at": at([(U + d_ * 0.55, 4.93, 2.35) for d_ in (-1, 1)])}, "the bull's ears at the man's temples" if jx > 0 else None)
        A(f"{name} hair", {**blob_loft(0.51, 0.36, 0.26, n=3.0), "at": at([(U, 4.4, 2.0)])}, "the hair bunched in curls behind" if jx > 0 else None)
        A(f"{name} crown", {"type": "column", "radius": 0.6, "height": 1.3, "sides": 16, "taper": 1.08, "at": at([(U, 5.45, 2.3)])}, "the tall cylindrical tiara" if jx > 0 else None)
        A(f"{name} crown bands", {"type": "column", "radius": 0.68, "height": 0.16, "sides": 16, "at": at([(U, 5.45, 2.3), (U, 6.62, 2.3)])})
        for d_, side in ((-1, "left"), (1, "right")):
            pts = []
            for k_ in range(6):
                th = math.radians(125 - 19 * k_); rr = 0.635 + 0.01 * k_
                pts.append((U + d_ * rr * math.sin(th), 5.78 + 0.025 * k_ + (0.05 if k_ == 5 else 0.0), 2.3 + rr * math.cos(th)))
            A(f"{name} crown horns {side}", {**horn_loft(pts, 0.1, 0.03, axis="z", sides=6, smooth=1, even=True), "at": [[p_[0], r4(p_[1] + dy), p_[2], p_[3]] for p_ in [list(place)] for dy in (0.0, 0.27, 0.54)]},
              "the HORNS on the tiara, the mark of a god: three pairs stacked up it" if jx > 0 and d_ > 0 else None)
        BANDS = [(3.5, -0.62, -2.3, 0.6), (3.8, -0.6, -2.35, 0.2), (4.1, -0.5, -2.4, -0.25), (4.4, -0.08, -2.5, -0.7),
                 (4.7, -0.08, -2.6, -1.15), (5.0, -0.08, -2.6, -1.6), (5.3, -0.08, -2.55, -2.0)]
        for k, (v, u, s0, s1) in enumerate(BANDS):
            A(f"{name} wing {k + 1}", {**horn_loft([(jx * u, v, s0), (jx * u, v + 0.02, (s0 + s1) / 2), (jx * u, v, s1)], 0.13, 0.09, axis="z", sides=6, smooth=1), "at": [list(place)]},
              "the WING: feather bands stacked up the flank and rising over the back on the jamb's face" if jx > 0 and k == 0 else None)
        if wings:
            # (a plate 0.2 m proud of the jamb's passage face, its face toward the passage; its outline's u along the
            # beast's own length, + toward its chest, from the shoulder up and back over the jamb)
            WING = [(1.7, 3.5), (1.35, 4.5), (0.7, 5.5), (-0.3, 6.3), (-1.6, 6.85), (-2.7, 7.05), (-3.05, 6.8), (-2.7, 6.3), (-2.4, 5.5),
                    (-1.7, 4.6), (-0.8, 4.0), (0.4, 3.6)]
            nx_, nz_ = -jx * c, jx * sn                      # (the passage face's normal in the world)
            wyaw = math.atan2(nx_, nz_)
            f = 1 if math.cos(wyaw) * sn - math.sin(wyaw) * c > 0 else -1
            A(f"{name} great wing", {"type": "screen", "outline": [[r4(f * u), r4(v)] for u, v in WING], "t": 0.22,
                                     "at": [[r4(x + 0.2 * nx_), r4(y), r4(z + 0.2 * nz_), r4(wyaw)]]},
              "the GREAT WINGS, curving up from the shoulders and sweeping back along the jambs" if jx > 0 else None)
            # its FEATHER BANDS: low horizontal ribs across the plate, each spanning the wing's width at its height
            for k, v in enumerate((4.3, 4.9, 5.5, 6.1, 6.6)):
                xs = sorted(u0 + (v - v0) * (u1 - u0) / (v1 - v0) for (u0, v0), (u1, v1) in zip(WING, WING[1:] + WING[:1]) if (v0 - v) * (v1 - v) < 0)
                if len(xs) < 2 or xs[-1] - xs[0] < 0.6: continue
                a_, b_ = xs[0] + 0.15, xs[-1] - 0.15
                A(f"{name} great wing band {k + 1}", {"type": "screen", "outline": [[r4(f * a_), v], [r4(f * b_), v], [r4(f * b_), r4(v + 0.14)], [r4(f * a_), r4(v + 0.14)]], "t": 0.07,
                                                     "at": [[r4(x + 0.26 * nx_), r4(y), r4(z + 0.26 * nz_), r4(wyaw)]]})
    else:
        A(f"{name} head", {"type": "loft", "axis": "z", "sides": 12, "smooth": 2, "at": [list(place)],
                           "sections": [{"s": s_, "u": r4(U), "v": v_, "a": a_, "b": b_, "n": 3.0} for s_, v_, a_, b_ in
                                        ((2.45, 3.75, 0.55, 0.75), (2.88, 4.05, 0.53, 0.6), (3.2, 3.88, 0.45, 0.5), (3.5, 3.62, 0.38, 0.38), (3.72, 3.52, 0.34, 0.3), (3.82, 3.5, 0.22, 0.2))]},
          "the bull's head: the broad poll, the face narrowing to the muzzle" if jx > 0 else None)
        for d_, side in ((-1, "left"), (1, "right")):
            A(f"{name} horn {side}", {**horn_loft([(U + d_ * a_, y_, z_) for a_, y_, z_ in ((0.4, 4.42, 2.7), (0.64, 4.52, 2.95), (0.8, 4.66, 3.22), (0.8, 4.85, 3.48), (0.68, 5.0, 3.68))],
                                                  0.13, 0.025, axis="z", sides=6, smooth=2), "at": [list(place)], "cantilever": True},
              "the horns, round and tapering: out from the poll, forward and up" if jx > 0 and d_ > 0 else None)
        A(f"{name} ears", {**blob_loft(0.2, 0.06, 0.1), "at": at([(U + d_ * 0.68, 4.12, 2.8) for d_ in (-1, 1)])})
        if eyes:
            A(f"{name} eyes", {**blob_loft(0.05, 0.07, 0.11), "at": at([(U + d_ * 0.53, 4.08, 2.95) for d_ in (-1, 1)])})
            A(f"{name} pupils", {**blob_loft(0.02, 0.035, 0.05, sides=6), "at": at([(U + d_ * 0.575, 4.08, 2.96) for d_ in (-1, 1)])})
        A(f"{name} brows", {**blob_loft(0.07, 0.06, 0.17), "at": at([(U + d_ * 0.5, 4.24, 2.98) for d_ in (-1, 1)])})
        A(f"{name} muzzle", {**blob_loft(0.3, 0.24, 0.15), "at": at([(U, 3.45, 3.76)])}, "the broad muzzle" if jx > 0 else None)
        if eyes:   # (defaced: no deep-cut nostrils either -- from the front they read as a second pair of eyes)
            A(f"{name} nostrils", {**blob_loft(0.06, 0.04, 0.025, sides=6), "at": at([(U + d_ * 0.12, 3.52, 3.895) for d_ in (-1, 1)])})
        A(f"{name} mouth", {**blob_loft(0.2, 0.014, 0.025, sides=6), "at": at([(U, 3.28, 3.865)])})


# ================================================================ STONE DOOR AND WINDOW FRAMES
def frame(D, name, frames, y, t=0.75, d=1.6, lintel=0.9, gorge=0.75, sills=True, crown=True, about=None):
    """STONE DOOR (sill 0) AND WINDOW FRAMES standing alone where their mud-brick walls are gone: two jambs, the lintel
    on them, and over it the CAVETTO CORNICE (the Egyptian gorge, the Achaemenid frame's crown) round its front and ends.
    frames [(cx, cz, along_x, w, h, sill)]: the opening's middle on the plan, its wall along x (True) or z, its width and
    height over the floor y, its sill. Jambs are grouped by size into instanced parts (they come before the lintels).
    Returns {"jambs": [...], "lintels": [...], "cornices": [...], "sills": [...]} part names."""
    out = {"jambs": [], "lintels": [], "cornices": [], "sills": []}
    J = {}
    for cx, cz, ax, w, h, sill in frames:
        for s in (-1, 1):
            p = [r4(cx + s * (w / 2 + t / 2)), r4(y), r4(cz), 0] if ax else [r4(cx), r4(y), r4(cz + s * (w / 2 + t / 2)), 0]
            J.setdefault((ax, r4(h)), []).append(p)
    for k, ((ax, h), P) in enumerate(sorted(J.items())):
        out["jambs"].append(D.add(f"{name} jambs {'x' if ax else 'z'} {int(h * 10)}", {"type": "box", "width": t if ax else d, "length": d if ax else t, "height": h, "at": P},
                                  about if k == 0 else None))
    L = {}
    for cx, cz, ax, w, h, sill in (frames if crown else []):   # (crown False: the jambs alone, their lintels fallen)
        L.setdefault((ax, r4(w), r4(h)), []).append([r4(cx), r4(y + h), r4(cz), 0])
    for k, ((ax, w, h), P) in enumerate(sorted(L.items())):
        W = w + 2 * t
        out["lintels"].append(D.add(f"{name} lintels {k + 1}", {"type": "box", "width": r4(W if ax else d), "length": r4(d if ax else W), "height": lintel, "at": P},
                                    "the lintels on the jambs" if k == 0 else None))
    for k, (cx, cz, ax, w, h, sill) in enumerate(frames if crown else []):
        W = w + 2 * t
        # (the gorge round the lintel's two faces and its ends: a U of the sweep on each face, set back into the stone)
        for sd, sfx in ((1, "a"), (-1, "b")):
            if ax: path = [[cx - sd * W / 2, cz + sd * d / 2], [cx + sd * W / 2, cz + sd * d / 2]]
            else: path = [[cx + sd * d / 2, cz + sd * W / 2], [cx + sd * d / 2, cz - sd * W / 2]]
            out["cornices"].append(D.add(f"{name} cornice {k + 1}{sfx}", cornice(path, h=gorge, out=.35, back=d / 2 - .02, y=y + h + lintel),
                                         "the CAVETTO CORNICES crowning them, the Egyptian gorge the Persians took" if k == 0 and sd > 0 else None))
    for k, (cx, cz, ax, w, h, sill) in enumerate(frames):
        if sill and sills:
            nm = f"{name} sill {k + 1}"
            D.add(nm, {"type": "box", "width": r4(w if ax else d), "length": r4(d if ax else w), "height": r4(sill), "at": [[r4(cx), r4(y), r4(cz), 0]]})
            out["sills"].append(nm)
    return out


# ================================================================ RELIEF FIGURES (patterns), in metres, foot at y 0, facing +x
def _tr(L, cx, cy, s, flip, r4=lambda v: round(v, 3)):
    """a layer moved to (cx, cy), scaled by s, mirrored about x"""
    f = -1 if flip else 1
    L = dict(L)
    if "points" in L: L["points"] = [[r4(cx + f * q[0] * s), r4(cy + q[1] * s), *q[2:]] for q in L["points"]]
    if "at" in L:
        a = L["at"]
        L["at"] = [[r4(cx + f * q[0] * s), r4(cy + q[1] * s)] for q in a] if isinstance(a[0], list) else [r4(cx + f * a[0] * s), r4(cy + a[1] * s)]
    for k in ("w", "h", "r", "rx", "ry", "line", "inner"):
        if k in L and isinstance(L[k], (int, float)): L[k] = r4(L[k] * s)
    if "from" in L: L["from"] = [r4(cx + f * L["from"][0] * s), r4(cy + L["from"][1] * s)]
    if "to" in L: L["to"] = [r4(cx + f * L["to"][0] * s), r4(cy + L["to"][1] * s)]
    if flip and "rot" in L: L["rot"] = -L["rot"]
    return L


def sp(points, fill=L): return {"shape": "spline", "points": [list(q) for q in points], "fill": fill}
def ln(points, w=0.008, c=D_): return {"shape": "spline", "points": [list(q) for q in points], "closed": False, "stroke": c, "line": w}
def ci(at, r, fill=L): return {"shape": "circle", "r": r, "fill": fill, "at": list(at) if not isinstance(at[0], (list, tuple)) else [list(q) for q in at]}
def re_(at, w, h, fill=L): return {"shape": "rect", "w": w, "h": h, "fill": fill, "at": list(at)}


def _head(crown="fluted", beard=True):
    """a head in profile looking +x: the face, nose, eye, the beard in rows, the hair bunched at the nape, and its hat --
    `fluted` (a Persian's fluted crown), `cap` (a Mede's rounded felt cap with its flap), `king` (the crenellated crown),
    `bare` (a bearer's fillet)"""
    out = [ci((-0.045, 0.665), 0.036), re_((0.0, 0.645), 0.05, 0.05), ci((0.01, 0.70), 0.052), sp([(0.055, 0.718), (0.083, 0.692, 1), (0.055, 0.68)])]
    if beard: out.append(sp([(-0.012, 0.685), (0.06, 0.672), (0.058, 0.625), (0.035, 0.598, 1), (-0.018, 0.612)]))
    if crown == "fluted":
        out.append(sp([(-0.042, 0.735), (0.058, 0.735, 1), (0.066, 0.835, 1), (-0.05, 0.835, 1)]))
    elif crown == "king":
        out.append(sp([(-0.046, 0.735), (0.062, 0.735, 1), (0.07, 0.85, 1), (0.05, 0.85, 1), (0.05, 0.875, 1), (0.025, 0.875, 1), (0.025, 0.85, 1), (0.0, 0.85, 1),
                       (0.0, 0.875, 1), (-0.025, 0.875, 1), (-0.025, 0.85, 1), (-0.054, 0.85, 1)]))
    elif crown == "cap":
        out += [sp([(-0.05, 0.735), (0.065, 0.735, 1), (0.056, 0.79), (0.01, 0.815, 1), (-0.04, 0.795)]),
                sp([(-0.062, 0.745), (-0.025, 0.745), (-0.03, 0.655), (-0.066, 0.665)])]
    else:
        out.append(re_((0.005, 0.735), 0.1, 0.012, D_))
    return out


def _head_lines(crown="fluted"):
    out = [ci((0.038, 0.712), 0.008, D_), ln([(-0.004, 0.66), (0.054, 0.652)], 0.005), ln([(-0.008, 0.636), (0.05, 0.63)], 0.005)]
    if crown in ("fluted", "king"): out += [ln([(x, 0.742), (x, 0.828)], 0.006) for x in (-0.025, 0.0, 0.025, 0.048)]
    return out


def persian(arms="spear", crown="fluted", quiver=True):
    """a PERSIAN (an Immortal, a noble, the king): the long court robe with its sleeves and the pleats falling from the
    belt, the crown, and -- `arms` -- a SPEAR upright in both hands (a pomegranate at its butt), a STAFF, a FLOWER held
    up, or a PARASOL's pole (an attendant); a quiver on the back"""
    F = [sp([(-0.085, 0.62), (0.06, 0.62), (0.095, 0.53), (0.165, 0.47), (0.175, 0.43, 1), (0.11, 0.42), (0.10, 0.30), (0.125, 0.06), (0.135, 0.025, 1),
             (-0.12, 0.025, 1), (-0.105, 0.25), (-0.10, 0.45)]),
         sp([(0.04, 0.0), (0.17, 0.0, 1), (0.17, 0.03), (0.13, 0.042), (0.04, 0.045)])] + _head(crown)
    if quiver: F.append(sp([(-0.13, 0.66), (-0.088, 0.68), (-0.068, 0.36), (-0.11, 0.34)]))
    if arms == "spear": F += [re_((0.185, 0.43), 0.014, 0.82), sp([(0.176, 0.84), (0.194, 0.84), (0.185, 0.875, 1)]), ci((0.185, 0.03), 0.022)]
    elif arms == "staff": F += [re_((0.19, 0.36), 0.016, 0.66)]
    elif arms == "flower": F += [ln([(0.17, 0.45), (0.2, 0.56), (0.21, 0.62)], 0.01, L), sp([(0.21, 0.62), (0.235, 0.66), (0.21, 0.675, 1), (0.185, 0.66)])]
    elif arms == "parasol": F += [re_((0.17, 0.62), 0.014, 0.5)]
    det = [ln([(0.03, 0.40), (0.105, 0.07)]), ln([(0.005, 0.40), (0.055, 0.06)]), ln([(-0.02, 0.40), (0.005, 0.06)]), ln([(0.04, 0.585), (0.13, 0.455)]),
           ln([(-0.1, 0.45), (0.1, 0.45)], 0.01)] + _head_lines(crown)
    return F, det


def mede(arms="forward", load=None):
    """a MEDE: the belted tunic to the knees, trousers, laced shoes, the rounded felt cap with its neck flap, the short
    sword (akinakes) at the right hip, the bow case at the left; `arms`: forward (an usher's hand out), up (a bearer of the
    throne, both hands over his head), carry (a vessel on the shoulder: `load` "jar", or a bowl held out: "bowl")"""
    F = [sp([(-0.085, 0.62), (0.06, 0.62), (0.09, 0.52), (0.095, 0.32), (0.11, 0.29, 1), (-0.11, 0.29, 1), (-0.095, 0.45)]),
         sp([(0.0, 0.30), (0.07, 0.30), (0.115, 0.035), (0.06, 0.035)]), sp([(-0.08, 0.30), (-0.01, 0.30), (-0.06, 0.035), (-0.115, 0.035)]),
         sp([(0.05, 0.0), (0.165, 0.0, 1), (0.16, 0.035), (0.05, 0.042)]), sp([(-0.125, 0.0), (-0.02, 0.0, 1), (-0.03, 0.035), (-0.125, 0.042)]),
         sp([(0.06, 0.47), (0.085, 0.47), (0.10, 0.33), (0.088, 0.325, 1)]), sp([(-0.10, 0.47), (-0.06, 0.47), (-0.10, 0.27), (-0.16, 0.30)])] + _head("cap")
    if arms == "forward": F.append(sp([(0.03, 0.60), (0.075, 0.60), (0.16, 0.50), (0.165, 0.47, 1), (0.13, 0.465)]))
    elif arms == "up": F += [sp([(0.02, 0.60), (0.07, 0.61), (0.11, 0.70), (0.12, 0.80, 1), (0.085, 0.80), (0.07, 0.70)]),
                             sp([(-0.07, 0.60), (-0.03, 0.61), (-0.03, 0.70), (-0.02, 0.80, 1), (-0.055, 0.80), (-0.07, 0.70)])]
    elif load == "jar": F += [sp([(0.03, 0.60), (0.07, 0.61), (0.12, 0.66), (0.10, 0.69, 1), (0.05, 0.64)]),
                              sp([(0.08, 0.66), (0.15, 0.66), (0.175, 0.72), (0.155, 0.79), (0.145, 0.82, 1), (0.095, 0.82, 1), (0.085, 0.79), (0.065, 0.72)])]
    else: F += [sp([(0.03, 0.60), (0.075, 0.60), (0.15, 0.50), (0.15, 0.47, 1), (0.12, 0.47)]),
                sp([(0.12, 0.51), (0.24, 0.51, 1), (0.225, 0.47), (0.18, 0.455), (0.135, 0.47)])]
    det = [ln([(-0.095, 0.45), (0.09, 0.45)], 0.01), ln([(-0.09, 0.34), (0.09, 0.34)], 0.006), ln([(0.01, 0.55), (0.04, 0.46)])] + _head_lines("cap")
    return F, det


def beast(kind="ram"):
    """a led animal of the tribute: a RAM (the curled horn) or a BULL (the hump, the short horns), facing +x"""
    if kind == "ram":
        F = [{"shape": "ellipse", "rx": 0.17, "ry": 0.085, "fill": L, "at": [0.0, 0.30]}, sp([(0.12, 0.34), (0.19, 0.42), (0.25, 0.44), (0.285, 0.40), (0.26, 0.37), (0.17, 0.29)]),
             sp([(-0.165, 0.33), (-0.2, 0.26), (-0.185, 0.25), (-0.155, 0.3)])] + [re_((x, 0.115), 0.028, 0.23) for x in (0.12, 0.075, -0.12, -0.075)]
        det = [{"shape": "ring", "r": 0.04, "w": 0.014, "fill": D_, "at": [0.2, 0.42]}, ci((0.24, 0.425), 0.007, D_), ln([(-0.12, 0.34), (0.1, 0.36)], 0.006), ln([(-0.12, 0.30), (0.1, 0.31)], 0.006)]
    else:
        F = [{"shape": "ellipse", "rx": 0.21, "ry": 0.1, "fill": L, "at": [0.0, 0.37]}, sp([(0.12, 0.42), (0.17, 0.47), (0.25, 0.46), (0.3, 0.39), (0.29, 0.355, 1), (0.24, 0.36), (0.17, 0.34)]),
             sp([(-0.2, 0.42), (-0.24, 0.3), (-0.235, 0.2), (-0.22, 0.2), (-0.215, 0.3)]), sp([(0.06, 0.45), (0.1, 0.5), (0.13, 0.46)])] + \
            [re_((x, 0.14), 0.035, 0.28) for x in (0.15, 0.1, -0.15, -0.1)]
        det = [ln([(0.2, 0.46), (0.19, 0.52), (0.215, 0.54)], 0.012), ci((0.25, 0.43), 0.008, D_), ln([(0.29, 0.38), (0.36, 0.42), (0.42, 0.46)], 0.006)]
    return F, det


def cypress():
    F = [sp([(0.0, 0.86, 1), (0.045, 0.62), (0.05, 0.3), (0.025, 0.06, 1), (-0.025, 0.06, 1), (-0.05, 0.3), (-0.045, 0.62)]), re_((0.0, 0.03), 0.022, 0.06)]
    det = [ln([(-0.03, y - 0.03), (0.0, y), (0.03, y - 0.03)], 0.005) for y in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7)]
    return F, det


def place(fig, cx, cy, s=1.0, flip=False, shadow=0.012):
    """a figure as ONE GROUP layer at (cx, cy) (its foot; or at several: cx a list of x, cy their common y), scaled,
    mirrored: its SHADOW (the relief's edge: the fills in the deep cut's tone, down and to the right), the lit fills,
    its carved lines"""
    F, det = fig
    f = -1 if flip else 1
    dx, dy = shadow / s * f, -shadow / s
    sh = [{**_tr(q, dx, dy, 1.0, False), "fill": D_} for q in F if "fill" in q and "stroke" not in q]
    xs = cx if isinstance(cx, (list, tuple)) else [cx]
    return [{"layers": sh + F + det, "at": [[round(x, 3), round(cy, 3)] for x in xs], "scale": [round(f * s, 4), round(s, 4)]}]


def winged_disc(cx, cy, s=1.0):
    """the WINGED DISC (the faravahar's ring): a ring, the wings spread level in three rows of feathers, the tail below"""
    out = []
    for k in (-1, 1):
        for j, (w, h, y) in enumerate(((0.95, 0.07, 0.06), (0.8, 0.07, 0.0), (0.62, 0.07, -0.06))):
            out.append(sp([(k * 0.1, y + h / 2), (k * w, y + h / 2 + 0.04 * (2 - j), 1), (k * w, y - h / 2 + 0.04 * (2 - j), 1), (k * 0.1, y - h / 2)]))
    out += [sp([(-0.12, -0.08), (0.12, -0.08), (0.2, -0.28, 1), (-0.2, -0.28, 1)]), {"shape": "ring", "r": 0.13, "w": 0.045, "fill": L, "at": [0, 0]}]
    return [_tr(q, cx, cy, s, False) for q in out] + [_tr(ln([(k * x, 0.1), (k * x, 0.02)], 0.006), cx, cy, s, False) for k in (-1, 1) for x in (0.3, 0.45, 0.6, 0.75)]


def sphinx():
    """a seated SPHINX facing +x: a lion's body sitting, a man's crowned head, a wing curled up from the shoulder"""
    F = [sp([(-0.3, 0.0), (-0.32, 0.2), (-0.2, 0.32), (0.05, 0.33), (0.12, 0.5), (0.16, 0.58), (0.2, 0.5), (0.2, 0.3), (0.24, 0.05), (0.27, 0.0, 1)]),
         sp([(0.02, 0.38), (-0.12, 0.55), (-0.32, 0.72), (-0.36, 0.7), (-0.2, 0.5), (-0.05, 0.34)])] + [_tr(q, 0.17, 0.1, 0.85, False) for q in _head("king")]
    det = [ln([(-0.1, 0.45), (-0.25, 0.62)], 0.006), ln([(-0.05, 0.43), (-0.2, 0.6)], 0.006), ln([(-0.25, 0.05), (-0.15, 0.25)], 0.006)]
    return F, det


# ---- the lion attacking the bull (a plaque of its own outline), facing +x: the bull rearing, its head turned back
# toward the lion, which has leapt on its hindquarters from behind (the right), its forepaws on the bull's back
LB_BULL = [(1.05, 0.0), (0.88, 0.0, 1), (0.86, 0.30), (0.78, 0.55), (0.40, 0.72), (0.0, 0.85), (-0.40, 0.98), (-0.55, 0.80), (-0.70, 0.60), (-0.82, 0.62, 1),
           (-0.80, 0.70), (-0.66, 0.88), (-0.82, 1.02), (-0.98, 1.02, 1), (-0.98, 1.10), (-0.86, 1.22), (-0.80, 1.42), (-0.66, 1.62), (-0.48, 1.74), (-0.42, 1.70, 1),
           (-0.50, 1.55), (-0.52, 1.40), (-0.30, 1.32), (0.10, 1.26), (0.55, 1.22), (0.95, 1.06), (1.06, 0.80), (1.02, 0.50)]
LB_HORN = [(-0.66, 1.62), (-0.74, 1.80), (-0.70, 1.95, 1), (-0.62, 1.78), (-0.58, 1.66)]
LB_BTAIL = [(1.0, 0.98), (1.18, 0.82), (1.22, 0.55), (1.17, 0.52), (1.13, 0.8), (0.97, 0.92)]
LB_LION = [(1.50, 0.0), (1.78, 0.0, 1), (1.82, 0.40), (1.80, 0.85), (1.70, 1.12), (1.40, 1.30), (1.05, 1.45), (0.80, 1.62), (0.62, 1.30),
           (0.40, 1.22), (0.12, 1.22, 1), (0.12, 1.10), (0.42, 1.06), (0.55, 1.02), (0.44, 0.80), (0.36, 0.64, 1), (0.50, 0.64), (0.64, 0.90),
           (0.95, 0.92), (1.25, 0.72), (1.42, 0.45)]
LB_HEAD = [(0.55 + 0.15 * math.cos(a * math.pi / 6), 1.55 + 0.15 * math.sin(a * math.pi / 6)) for a in range(12)]
LB_MUZZLE = [(0.48, 1.50), (0.30, 1.40), (0.30, 1.30, 1), (0.42, 1.34), (0.52, 1.42)]
LB_MANE = [(0.58 + 0.3 * math.cos(a * math.pi / 8), 1.58 + 0.3 * math.sin(a * math.pi / 8)) for a in range(16)]
LB_LTAIL = [(1.75, 1.10), (2.00, 1.20), (2.10, 1.42), (2.05, 1.55, 1), (2.00, 1.40), (1.90, 1.26), (1.73, 1.18)]


def lion_bull():
    """the group: the bull lit, the lion a tone darker over it and outlined, its mane a sunburst of locks round the head"""
    F = [sp(LB_BTAIL), sp(LB_BULL), sp(LB_HORN), sp(LB_LTAIL, S), sp(LB_LION, S),
         {"shape": "petals", "n": 16, "r": 0.31, "inner": 0.12, "w": 0.07, "fill": S, "at": [0.58, 1.58]}, ci((0.56, 1.56), 0.17, L), sp(LB_MUZZLE, L)]
    det = [{"shape": "spline", "points": [list(q) for q in LB_LION], "stroke": D_, "line": 0.03},
           {"shape": "petals", "n": 16, "r": 0.31, "inner": 0.12, "w": 0.07, "stroke": D_, "line": 0.012, "at": [0.58, 1.58]},
           ci((-0.56, 1.52), 0.022, D_), ci((0.5, 1.6), 0.022, D_), ln([(0.32, 1.35), (0.44, 1.40)], 0.014),
           ln([(-0.3, 1.0), (-0.2, 1.2)], 0.012), ln([(1.4, 0.45), (1.6, 0.95)], 0.014), ln([(0.95, 1.05), (1.2, 1.2)], 0.012)]
    return F, det


LB_SHAPES = lambda: [LB_BULL, LB_HORN, LB_BTAIL, LB_LION, LB_LTAIL, LB_MANE, LB_MUZZLE]
_LB = {}


def lion_bull_outline(eps=0.03):
    """(outline, (w, h), (dx, dy)) of the lion-and-bull plaque: its silhouette (foot at 0, centred), and the drawn
    figure's offset in that frame -- as mesopotamia.figure"""
    if eps not in _LB:
        fine = M.silhouette([[(q[0], q[1]) for q in p] for p in LB_SHAPES()], cell=0.02, grow=0.03, eps=eps)
        xs = [p[0] for p in fine]; ys = [p[1] for p in fine]
        cx, fy = (min(xs) + max(xs)) / 2, min(ys)
        _LB[eps] = ([[r4(x - cx), r4(max(0.0, y - fy))] for x, y in fine], (r4(max(xs) - min(xs)), r4(max(ys) - min(ys))), (-cx, -fy))
    return _LB[eps]


LB_SIZES = (1.0, 0.8, 0.6, 0.45)                 # (the plaque's scales, each its pattern: "persepolis lion bull[ 80|60|45][ left]")


def lion_bull_part(places, flip=False, t=0.08, about=None, k=1.0):
    """the plaque as a `screen` cut to the group's outline, its back ON the face (places [x, y, z, yaw]: the foot's
    middle), scaled by k (one of LB_SIZES: a low stair's smaller triangle)"""
    out = [[r4(x * k), r4(y * k)] for x, y in lion_bull_outline()[0]]
    if flip: out = [[-x, y] for x, y in reversed(out)]
    d = {"type": "screen", "outline": out, "t": t, "at": [[r4(p[0] + t * math.sin(p[3])), r4(p[1]), r4(p[2] + t * math.cos(p[3])), r4(p[3])] for p in places]}
    if about: d["_about"] = about
    return d


# ---- the patterns ----------------------------------------------------------------------------------------------------
def _register(W, H, figs, about):
    """a REGISTER W x H: the ground, a fillet over and under, the figures (place() layers) between"""
    lay = [{"shape": "rect", "w": W, "h": H, "fill": G, "vary": 0.03}, {"shape": "rect", "w": W, "h": 0.045, "fill": S, "at": [0, r4(H / 2 - 0.0225)]},
           {"shape": "rect", "w": W, "h": 0.035, "fill": S, "at": [0, r4(-H / 2 + 0.0175)]}]
    return {"size": [W, H], "res": 1024, "ground": G, "palette": PALETTE, "palettes": ["persepolis-polished", "limestone"],
            "_about": about + " (persian.py; grey limestone, the figures lit, the ground and the cuts in shadow)", "layers": lay + figs + [{"field": "cloud", "colors": [D_, S], "freq": 3, "amount": 1.0, "alpha": 0.12}]}


def patterns():
    P = {}
    H = 0.95; foot = -H / 2 + 0.04
    for flip in (False,):
        sfx = " left" if flip else ""
        f = -1 if flip else 1
        P["persepolis guards" + sfx] = _register(1.8, H, place(persian("spear"), [f * x for x in (-0.65, -0.05, 0.55)], foot, flip=flip),
                                                 "PERSIAN GUARDS, the Immortals, in file: the fluted crowns, the long robes, the spears held upright before them, the quivers")
        P["persepolis nobles" + sfx] = _register(2.4, H, place(persian("flower", quiver=False), f * -0.9, foot, flip=flip) + place(mede("forward"), f * -0.3, foot, flip=not flip)
                                                 + place(persian("staff", quiver=False), f * 0.3, foot, flip=flip) + place(mede("forward"), f * 0.9, foot, flip=flip),
                                                 "PERSIAN AND MEDIAN NOBLES walking to the audience, one turning back to the man behind, a flower held up")
        P["persepolis tribute" + sfx] = _register(3.6, H, place(cypress(), f * -1.65, foot, flip=flip) + place(mede("forward"), f * -1.25, foot, flip=flip)
                                                  + place(mede("carry", "jar"), f * -0.75, foot, flip=flip) + place(mede("carry", "bowl"), f * -0.3, foot, flip=flip)
                                                  + place(beast("ram"), f * 0.35, foot, flip=flip) + place(mede("carry", "jar"), f * 0.95, foot, flip=flip)
                                                  + place(mede("carry", "bowl"), f * 1.4, foot, flip=flip),
                                                  "A TRIBUTE DELEGATION led in by a Median usher holding the first bearer's hand: vessels on the shoulders, bowls held out, a ram -- a cypress between this nation and the next")
        P["persepolis tribute bull" + sfx] = _register(3.6, H, place(cypress(), f * -1.65, foot, flip=flip) + place(mede("forward"), f * -1.25, foot, flip=flip)
                                                       + place(beast("bull"), f * -0.6, foot, flip=flip) + place(mede("carry", "bowl"), f * 0.15, foot, flip=flip)
                                                       + place(mede("carry", "jar"), f * 0.65, foot, flip=flip) + place(mede("carry", "bowl"), f * 1.2, foot, flip=flip),
                                                       "A TRIBUTE DELEGATION with a humped bull led on a rope, bearers with bowls and vessels behind")
        P["persepolis king" + sfx] = {"size": [1.6, 5.6], "res": 1024, "ground": S, "palette": PALETTE, "palettes": ["persepolis-polished"],
                                      "_about": "a DOOR JAMB's relief (the Tachara, the Hall of a Hundred Columns; persian.py): the KING striding out, staff in hand, under the parasol a servant holds over him",
                                      "layers": [{"shape": "rect", "w": 1.6, "h": 5.6, "fill": S, "vary": 0.03}, {"shape": "rect", "w": 1.36, "h": 2.9, "fill": G, "at": [0, 0.15]}]
                                                + place(persian("parasol", "bare", quiver=False), f * -0.52, -1.25, 1.6, flip)
                                                + place(persian("staff", "king", quiver=False), f * 0.1, -1.25, 2.6, flip)
                                                + [_tr(sp([(-0.42, 1.4), (0.5, 1.4), (0.42, 1.52), (0.0, 1.6, 1), (-0.36, 1.52)]), f * 0, 0, 1.0, flip)]
                                                + [{"field": "cloud", "colors": [D_, S], "freq": 3, "amount": 1.0, "alpha": 0.12}]}
    for k in [k for k in P if k.endswith(("guards", "nobles", "tribute", "tribute bull", "king"))]:   # (the same, mirrored: the tile drawn through a flip)
        P[k + " left"] = {**{q: v for q, v in P[k].items() if q not in ("layers", "_about")}, "_about": P[k]["_about"].replace(" (persian.py", ", walking left (persian.py"),
                          "layers": [{"use": "panels/" + k, "scale": [-1, 1]}]}
    # the stair's central panel
    lay = [{"shape": "rect", "w": 7.2, "h": 2.6, "fill": G, "vary": 0.03}, {"shape": "frame", "w": 1.7, "h": 1.5, "t": 0.08, "fill": S, "at": [0, -0.42]},
           {"shape": "rect", "w": 1.54, "h": 1.34, "fill": S, "vary": 0.05, "at": [0, -0.42]}, {"shape": "rect", "w": 7.2, "h": 0.08, "fill": S, "at": [0, 1.26]},
           {"shape": "rect", "w": 7.2, "h": 0.06, "fill": S, "at": [0, -1.27]}]
    xs = (1.25, 1.85, 2.45, 3.05)
    lay += place(persian("spear"), [-x for x in xs], -1.22, 1.55, False) + place(persian("spear"), list(xs), -1.22, 1.55, True)
    lay += winged_disc(0, 0.75, 1.0) + place(sphinx(), -1.75, 0.37, 1.1, False) + place(sphinx(), 1.75, 0.37, 1.1, True)
    lay += [{"shape": "petals", "n": 12, "r": 0.09, "inner": 0.025, "w": 0.035, "fill": L, "at": [[r4(-3.4 + 0.4 * k), 1.08] for k in range(18)]}]
    P["persepolis stair centre"] = {"size": [7.2, 2.6], "res": 2048, "ground": G, "palette": PALETTE, "palettes": ["persepolis-polished"],
                                    "_about": "a STAIRWAY's CENTRAL PANEL (the Apadana's; persian.py): four Persian guards a side facing the uninscribed tablet, the winged disc over it between two seated sphinxes, a row of rosettes along the top",
                                    "layers": lay + [{"field": "cloud", "colors": [D_, S], "freq": 3, "amount": 1.0, "alpha": 0.12}]}
    P["persepolis rosettes"] = {"size": [0.9, 0.3], "res": 256, "ground": G, "palette": PALETTE, "palettes": ["persepolis-polished"],
                                "_about": "a band of TWELVE-PETALLED ROSETTES between fillets (the frames of the Persepolis reliefs; persian.py)",
                                "layers": [{"shape": "rect", "w": 0.9, "h": 0.3, "fill": G}, {"shape": "rect", "w": 0.9, "h": 0.03, "fill": S, "at": [[0, 0.135], [0, -0.135]]},
                                           {"shape": "petals", "n": 12, "r": 0.1, "inner": 0.03, "w": 0.04, "fill": L, "at": [[-0.3, 0], [0, 0], [0.3, 0]]},
                                           {"shape": "circle", "r": 0.032, "fill": S, "at": [[-0.3, 0], [0, 0], [0.3, 0]]}]}
    # the tomb's upper register
    lay = [{"shape": "rect", "w": 12.0, "h": 7.5, "fill": G, "vary": 0.03}, {"shape": "rect", "w": 9.6, "h": 0.3, "fill": L, "at": [0, -0.35]},
           {"shape": "rect", "w": 9.6, "h": 0.14, "fill": S, "at": [[0, -1.9], [0, -3.55]]}]
    for row, y in ((0, -1.82), (1, -3.47)):
        for fl in (False, True):
            lay += place(mede("up"), [-4.35 + 0.67 * k for k in range(14) if k % 2 == fl], y, 1.7, fl)
    lay += [re_((x, -2.65), 0.16, 2.7, L) for x in (-4.85, 4.85)]                                 # (the throne's legs)
    lay += [re_((-2.4, 0.05 + 0.25 * k), 1.4 - 0.3 * k, 0.25, L) for k in range(3)]               # the king's stepped base
    lay += place(persian("staff", "king", quiver=False), -2.5, 0.8, 2.3, False)
    lay += [re_((1.2, 0.55), 0.4, 1.0, L), re_((1.2, 1.12), 0.7, 0.18, L), sp([(1.0, 1.22), (1.4, 1.22), (1.3, 1.6), (1.2, 1.8, 1), (1.1, 1.6)], S)]   # the fire altar
    lay += winged_disc(-0.4, 2.7, 1.5) + place(persian("flower", "king", quiver=False), -0.45, 2.1, 0.9, False)
    lay += [{"shape": "circle", "r": 0.32, "fill": L, "at": [3.4, 2.6]}, {"shape": "circle", "r": 0.25, "fill": G, "at": [3.5, 2.65]}]
    P["persepolis tomb relief"] = {"size": [12.0, 7.5], "res": 2048, "ground": G, "palette": PALETTE,
                                   "_about": "a ROYAL TOMB's upper register (Persepolis, Naqsh-e Rustam; persian.py): the king on his stepped base before the fire altar, the winged disc over them with its figure, the moon; under them the throne platform carried by two rows of the subject nations, arms raised",
                                   "layers": lay + [{"field": "cloud", "colors": [D_, S], "freq": 2, "amount": 1.0, "alpha": 0.14}]}
    out, (w, h), (dx, dy) = lion_bull_outline()
    for flip in (False, True):
        ox = -dx if flip else dx
        P["persepolis lion bull" + (" left" if flip else "")] = {
            "size": [w, h], "res": 1024, "ground": G, "palette": PALETTE, "palettes": ["persepolis-polished"],
            "_about": "the LION ATTACKING THE BULL (the stairways of the Apadana and the Tripylon; persian.py): the bull rearing, its head turned back, the lion leapt on its hindquarters biting into its back -- one plaque, laid `whole` + `align: part` on lion_bull_part",
            "layers": [{"shape": "rect", "w": w, "h": h, "fill": G}] + place(lion_bull(), ox, dy - h / 2, 1.0, flip, shadow=0.02)}
        for k in LB_SIZES[1:]:
            nm = "persepolis lion bull" + (" left" if flip else "")
            P[f"persepolis lion bull {int(k * 100)}" + (" left" if flip else "")] = {
                "size": [r4(w * k), r4(h * k)], "res": 512, "ground": G, "palette": PALETTE, "palettes": ["persepolis-polished"],
                "_about": f"the lion attacking the bull at {k:g} of its size (a low stair's triangle)", "layers": [{"use": "panels/" + nm, "useScale": k}]}
    return P


def install(PAT=None):
    """the patterns into panels.json (one line each, replaced in place: mesopotamia.install's way) under the patterns lock"""
    PAT = PAT or patterns()
    lock = open("/home/martin/store/apps/multiverse/temp/patterns.lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX)
    try:
        s = open(PANELS).read()
        for k, v in PAT.items():
            line = f'    {json.dumps(k)}: {json.dumps(v, separators=(", ", ": "))}'
            m = re.search(r'^    ' + re.escape(json.dumps(k)) + r': .*?(,?)$', s, re.M)
            if m: s = s[:m.start()] + line + m.group(1) + s[m.end():]
            else:
                end = s.rstrip(); i = end.rfind("\n  }\n}")
                s = end[:i] + ",\n" + line + end[i:] + "\n"
        json.loads(s)
        open(PANELS, "w").write(s)
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN)
    for k, v in PALETTES.items(): ensure_palette(k, v)
    print("persian patterns:", len(PAT))


# ================================================================ RELIEF BANDS AND STAIRWAYS
def relief_band(D, name, side, face, t0, t1, y, h, proud=0.05, about=None):
    """a register's BAND standing `proud` out of a wall face: side its outward way ("+z", "-z", "+x", "-x"), face the
    plane's coordinate, t0..t1 along it, y its foot, h its height"""
    a, b = sorted((t0, t1)); e = 0.03                       # (set `e` into the wall: it is carried by it)
    n = face + ((proud - e) / 2 if side[0] == "+" else -(proud - e) / 2)
    if side[1] == "z": d = {"type": "box", "width": r4(b - a), "length": r4(proud + e), "height": r4(h), "at": [[r4((a + b) / 2), r4(y), r4(n), 0]]}
    else: d = {"type": "box", "width": r4(proud + e), "length": r4(b - a), "height": r4(h), "at": [[r4(n), r4(y), r4((a + b) / 2), 0]]}
    return D.add(name, d, about)


def relief_stair(D, name, side, face, tc, y0, y1, wings=(16.5, 16.5), panel=7.2, w=6.4, run=0.4, rise=0.12, outer=True,
                 registers=(("nobles", "guards", "nobles"), ("tribute", "tribute bull", "tribute")), flight=None, merl=None):
    """AN APADANA STAIRWAY on a platform's face: `side` the face's outward way ("+z", "-z", "+x", "-x"), `face` its plane's
    coordinate, `tc` the stair's middle along it, y0 the ground, y1 the platform's top. In the middle the CENTRAL
    PROJECTION: two flights `w` wide climbing toward each other along the face to the landing between their heads, whose
    front is the CENTRAL PANEL (`panel` wide); on each flight's outer face, at its high end, the LION ATTACKING THE BULL;
    then the WINGS (lengths `wings`: the low t side, the high one), three REGISTERS of reliefs on the platform's face
    (`registers`: the low wing's and the high wing's, bottom up) under a band of rosettes; at each end (`outer`) another
    flight climbing outward to an end landing. The platform's edge gets a parapet over the wings, crowned with stepped
    merlons (into `merl`, a mesopotamia.Merlons, group "stone"), open where the landings meet it. `flight` is
    historicism.flight. Returns {"bands": {pattern: [parts]}, "panel": part, "plaques": (part, part), "flights": [...],
    "landings": [...], "parapets": [...], "rosettes": [...], "flips": {plaque: (flipped, scale)}, "ends": (t0, t1) its extent}."""
    H = y1 - y0
    n_up = 1 if side[0] == "+" else -1                       # (outward, along the face's normal)
    alongx = side[1] == "z"
    def P(t, o):                                             # (along the face t, out from it o) -> (x, z)
        return (t, face + n_up * o) if alongx else (face + n_up * o, t)
    def box(t0, t1, o0, o1, ya, yb, **kw):
        (xa, za), (xb, zb) = P(t0, o0), P(t1, o1)
        return {"type": "box", "width": r4(abs(xb - xa)), "length": r4(abs(zb - za)), "height": r4(yb - ya), "at": [[r4((xa + xb) / 2), r4(ya), r4((za + zb) / 2), 0]], **kw}
    nsteps = int(H / rise + 1e-9); L = nsteps * run
    out = {"bands": {}, "flights": [], "landings": [], "parapets": [], "rosettes": []}
    # the central landing and its panel
    hp = panel / 2
    out["landings"].append(D.add(f"{name} landing", box(tc - hp, tc + hp, 0, w, y0, y1, walked=True),
                                 "the CENTRAL PROJECTION's landing, where its two flights arrive: its front the central panel"))
    out["panel"] = relief_band(D, f"{name} central panel", side, face + n_up * w, tc - hp, tc + hp, y0, H + 0.9, 0.06,
                               "the CENTRAL PANEL: guards facing the tablet, the winged disc between sphinxes")
    out["panel parapet"] = D.add(f"{name} landing parapet", box(tc - hp, tc + hp, w - 0.6, w, y1, y1 + 0.9))
    yaw_out = math.atan2(*((0.0, n_up) if alongx else (n_up, 0.0)))
    plaques = []
    for s in (-1, 1):                                        # the two flights, each climbing toward the middle
        foot_t = tc + s * (hp + L)
        d = (-s, 0.0) if alongx else (0.0, -s)
        ft = P(foot_t, w / 2)
        out["flights"].append(D.add(f"{name} flight {'a' if s < 0 else 'b'}", flight(ft, d, w, y0, y1, run=run, rise=r4(H / nsteps)),
                                    "the two flights of shallow steps, climbing toward each other's heads" if s < 0 else None))
        # the lion and the bull on its outer face near the high end (under the slope: the triangle's field), as large as fits
        lw, lh = lion_bull_outline()[1]
        k = next((k for k in LB_SIZES if lh * k + 0.05 <= H * (1 - (0.1 + lw * k) / L) - 0.05), LB_SIZES[-1])
        tt = tc + s * (hp + 0.1 + lw * k / 2)
        pl = [P(tt, w)[0], y0 + 0.05, P(tt, w)[1], yaw_out]
        flip = not M.walks_right(side, -s)
        out.setdefault("flips", {})[f"{name} lion bull {'a' if s < 0 else 'b'}"] = (flip, k)
        plaques.append(D.add(f"{name} lion bull {'a' if s < 0 else 'b'}", lion_bull_part([pl], flip=flip, k=k),
                             "the LION ATTACKING THE BULL on the flights' outer faces, the old emblem of the year's turn" if s < 0 else None))
    out["plaques"] = tuple(plaques)
    # the wings: registers on the face, the rosettes over them, the parapet
    t_lo, t_hi = tc - hp - L, tc + hp + L                    # (the projection's ends)
    spans = [(t_lo - wings[0], t_lo, registers[0], -1), (t_hi, t_hi + wings[1], registers[1], 1)]
    rh = min(0.95, (H + 0.9 - 0.6) / 3.3)
    for k, (a, b, regs, s) in enumerate(spans):
        toward = -s                                          # (the figures walk toward the middle)
        out["parapets"].append(D.add(f"{name} wing {k + 1} parapet", box(a, b, -0.6, 0.0, y1, y1 + 0.9), "the parapet along the platform's edge" if k == 0 else None))
        for j, kind in enumerate(regs):
            nm = relief_band(D, f"{name} wing {k + 1} register {j + 1}", side, face, a, b, y0 + 0.25 + j * (rh + 0.06), rh, 0.05,
                             "the WINGS: three registers of reliefs -- the court and the guards on one, the tribute of the nations on the other" if k == 0 and j == 0 else None)
            pat = f"persepolis {kind}" + ("" if M.walks_right(side, toward) else " left")
            out["bands"].setdefault(pat, []).append(nm)
        out["rosettes"].append(relief_band(D, f"{name} wing {k + 1} rosettes", side, face, a, b, y0 + 0.25 + 3 * (rh + 0.06), 0.3, 0.05,
                                           "a band of rosettes over them" if k == 0 else None))
        if merl: merl.run("stone", P(a, -0.3), P(b, -0.3), y1 + 0.9)
    if outer:                                                # past each wing a flight climbing outward to an end landing
        for s, foot_t in ((-1, spans[0][0]), (1, spans[1][1])):
            ft = P(foot_t, w / 2)
            d = (s, 0.0) if alongx else (0.0, s)
            sfx = 'a' if s < 0 else 'b'
            out["flights"].append(D.add(f"{name} end flight {sfx}", flight(ft, d, w, y0, y1, run=run, rise=r4(H / nsteps)),
                                        "at each end another flight climbing outward to a landing" if s < 0 else None))
            out["landings"].append(D.add(f"{name} end landing {sfx}", box(*sorted((foot_t + s * L, foot_t + s * (L + w))), 0, w, y0, y1, walked=True)))
            tt = foot_t + s * (L - 0.1 - lw * k / 2)
            pl = [P(tt, w)[0], y0 + 0.05, P(tt, w)[1], yaw_out]
            out["flips"][f"{name} end lion bull {sfx}"] = (not M.walks_right(side, s), k)
            out["plaques"] += (D.add(f"{name} end lion bull {sfx}", lion_bull_part([pl], flip=not M.walks_right(side, s), k=k)),)
    out["ends"] = (spans[0][0] - (L + w if outer else 0), spans[1][1] + (L + w if outer else 0))
    return out


# ================================================================ A ROYAL TOMB cut in the rock
def tomb_facade(D, name, foot, yaw, W=18.0, H=24.0, depth=8.0, about=None):
    """A ROYAL ROCK TOMB's FACADE (Persepolis's two, Naqsh-e Rustam's four): a block of the mountain dressed flat, `W`
    wide, `H` high, `depth` deep, its face at the placement looking out along local +z (yaw); on it, bottom up -- a plain
    socle; the PALACE FRONT: four engaged columns with double-bull capitals under an architrave of three fasciae, a row
    of dentils and a cornice, the doorway to the chamber in the middle under its cavetto cornice; and the UPPER REGISTER,
    the relief of the king before the fire altar on the throne the nations carry ("panels/persepolis tomb relief").
    foot (x, y, z): the face's middle at its foot. Returns {"rock", "relief", "door", "columns": [...], "dark"}."""
    x0, y0, z0 = foot
    c, s = math.cos(yaw), math.sin(yaw)
    def P(u, v, w):                                         # (along the face u to the right, up v, out w)
        return [r4(x0 + u * c + w * s), r4(y0 + v), r4(z0 - u * s + w * c), r4(yaw)]
    out = {"columns": []}
    out["rock"] = D.add(f"{name} rock", {"type": "box", "width": r4(W + 4), "length": depth, "height": H + 2, "at": [P(0, 0, -depth / 2)]},
                        about or "a ROYAL TOMB cut into the mountain: the rock dressed flat into its facade")
    cw = W - 4.0                                            # the palace front's width
    out["front"] = D.add(f"{name} palace front", {"type": "box", "width": r4(cw), "length": 0.4, "height": 9.4, "at": [P(0, 4.0, 0.2)]},
                         "the PALACE FRONT carved on it (as the palace's own portico): a recessed field...")
    us = [-cw * 3 / 8, -cw / 8, cw / 8, cw * 3 / 8]
    out["columns"].append(D.add(f"{name} column bases", {**bell_base(0.42, sides=8), "at": [P(u, 4.0, 0.45) for u in us]}, "...four engaged columns on bell bases..."))
    out["columns"].append(D.add(f"{name} column shafts", {"type": "column", "radius": 0.42, "height": 5.6, "sides": 12, "taper": 0.92, "at": [P(u, 4.0 + 0.7, 0.45) for u in us]}))
    protome(D, f"{name} capitals", [tuple(P(u, 10.3, 0.45)[:3]) for u in us], 0.42, "bull", yaw=yaw, sides=6, smooth=1)
    for k, (h0, h1, o) in enumerate(((11.55, 11.95, 0.55), (11.95, 12.35, 0.7), (12.35, 12.75, 0.85))):
        D.add(f"{name} architrave {k + 1}", {"type": "box", "width": r4(cw + 0.4), "length": r4(o), "height": r4(h1 - h0), "at": [P(0, h0, o / 2)]},
              "...under an architrave of three fasciae, a row of dentils, the cornice" if k == 0 else None)
    nd = int(cw / 0.5)
    D.add(f"{name} dentils", {"type": "box", "width": 0.26, "length": 0.3, "height": 0.32, "at": [P(-cw / 2 + (i + 0.5) * cw / nd, 12.75, 0.95) for i in range(nd)]})
    D.add(f"{name} cornice", {"type": "box", "width": r4(cw + 1.0), "length": 1.3, "height": 0.45, "at": [P(0, 13.07, 0.65)]})
    # the doorway: a dark recess in a frame under its gorge
    out["dark"] = D.add(f"{name} doorway", {"type": "box", "width": 2.0, "length": 0.1, "height": 3.6, "at": [P(0, 4.3, 0.42)]}, "...the doorway to the burial chamber")
    for su in (-1, 1):
        D.add(f"{name} door jamb {'l' if su < 0 else 'r'}", {"type": "box", "width": 0.45, "length": 0.35, "height": 3.9, "at": [P(su * 1.225, 4.0, 0.57)]})
    D.add(f"{name} door lintel", {"type": "box", "width": 2.9, "length": 0.45, "height": 0.5, "at": [P(0, 7.9, 0.62)]})
    gp = [[r4(x0 + u * c + 0.84 * s), r4(z0 - u * s + 0.84 * c)] for u in (-1.6, 1.6)]
    D.add(f"{name} door gorge", cornice(gp, h=0.55, out=0.3, back=0.4, y=y0 + 8.4))
    out["relief"] = D.add(f"{name} upper relief", {"type": "box", "width": r4(W - 6.0), "length": 0.25, "height": 7.5, "at": [P(0, 14.2, 0.125)]},
                          "the UPPER REGISTER: the king before the fire altar on the throne the nations carry")
    return out
