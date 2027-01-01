"""THE MINOAN KIT (2026-12-22, knossos.py): the pieces a Bronze Age Cretan palace is made of -- Knossos, and Phaistos,
Malia, Zakros, Akrotiri's houses would be calls.

    columns(D, name, pts, H, r=.3)      MINOAN COLUMNS: the shaft narrowing DOWNWARD (the cypress trunk set root up),
                                        a low stone disc for a base, the fat black cushion capital (torus between two
                                        collars) and its square abacus; H from the base's foot to the abacus top.
                                        Returns {"shafts": [...], "caps": [...], "bases": [...]} (finish by group)
    horns(D, name, places, S)           HORNS OF CONSECRATION: a block rising into two horns curving out, S tall
    pithoi(D, name, pts, H=1.75, ...)   PITHOI: the great storage jars, ovoid, the shoulders broad, a flat rim, rope
                                        bands in relief round the belly; returns the part names

Frame: the engine's (y up); places are [x, y, z, yaw] lists or (x, y, z) tuples as each function says.
"""
import json, os, random, sys
from kit import r4, horn_loft, write_json

box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
P_ = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]


def columns(D, name, pts, H, r=.3, about=None, base=True):
    """MINOAN COLUMNS at pts [(x, y, z)] (y the floor they stand on), H from the floor to the abacus top: the shaft
    narrowing to the foot (top 1.3 r) -- red in the finish --, the black cushion capital (a torus 2.1 r wide between
    collars) and the square abacus 2.4 r across; a low gypsum disc under the shaft (Evans's restorations stand on the
    original bases). Returns the names by group."""
    at = [P_(x, y, z) for x, y, z in pts]
    bh = .12 if base else 0.0
    ab, cap = .32 * r / .3, .42 * r / .3                     # (the abacus's and the capital's heights)
    out = {"shafts": [], "caps": [], "bases": []}
    if base:
        out["bases"].append(D.add(f"{name} bases", {"type": "column", "radius": r4(r * 1.45), "height": bh, "sides": 12, "at": at}))
    sh = H - bh - ab - cap
    out["shafts"].append(D.add(f"{name} shafts", {"type": "loft", "axis": "y", "sides": 12, "at": [P_(p[0], p[1] + bh, p[2]) for p in at],
                                                    "sections": [{"s": 0, "a": r4(r), "b": r4(r)}, {"s": r4(sh), "a": r4(r * 1.3), "b": r4(r * 1.3)}]}, about))
    out["caps"].append(D.add(f"{name} capitals", {"type": "loft", "axis": "y", "sides": 12, "at": [P_(p[0], p[1] + bh + sh, p[2]) for p in at],
                                                   "sections": [{"s": 0, "a": r4(r * 1.3), "b": r4(r * 1.3)}, {"s": r4(cap * .25), "a": r4(r * 1.65), "b": r4(r * 1.65)},
                                                                {"s": r4(cap * .55), "a": r4(r * 2.1), "b": r4(r * 2.1)},
                                                                {"s": r4(cap * .82), "a": r4(r * 1.85), "b": r4(r * 1.85)}, {"s": r4(cap), "a": r4(r * 1.45), "b": r4(r * 1.45)}]}))
    out["caps"].append(D.add(f"{name} abaci", box(r * 2.45, r * 2.45, ab, [P_(p[0], p[1] + H - ab, p[2]) for p in at])))
    return out


def horns(D, name, places, S, about=None):
    """HORNS OF CONSECRATION at places ([x, y, z, yaw]: the block's foot), S tall: a low block 1.5 S long rising into two
    horns that lean out and turn up; returns the part names"""
    out = [D.add(f"{name} blocks", box(S * 1.5, S * .45, S * .3, places), about)]
    for s in (-1, 1):
        out.append(D.add(f"{name} horn {'left' if s < 0 else 'right'}",
                         {**horn_loft([(s * S * .5, S * .2, 0), (s * S * .62, S * .62, 0), (s * S * .55, S * 1.0, 0)], S * .2, S * .07, axis="y", sides=8), "at": places}))
    return out


def pithoi(D, name, pts, H=1.75, R=.6, bands=2, about=None, sides=10):
    """PITHOI at pts [x, y, z, yaw]: the jar H tall, R at its widest (two thirds up), the foot narrow, the shoulder
    rounding into a short neck under a flat rolled rim; `bands` rope mouldings round the belly (the relief the potter
    pressed on for the ropes that lifted it). Returns the part names."""
    k = H / 1.75
    secs = [(0, .45), (.25, .72), (.75, .96), (1.2, 1.0), (1.5, .78), (1.62, .55), (1.68, .6), (1.75, .62)]
    out = [D.add(name, {"type": "loft", "axis": "y", "sides": sides, "smooth": 1, "at": pts,
                        "sections": [{"s": r4(s * k), "a": r4(f * R), "b": r4(f * R)} for s, f in secs]}, about)]
    if bands:
        def rad(y):                                          # (the jar's radius at y, as the loft draws it between sections)
            for (s0, f0), (s1, f1) in zip(secs, secs[1:]):
                if s0 <= y <= s1: return (f0 + (f1 - f0) * (y - s0) / (s1 - s0)) * R
            return secs[-1][1] * R
        for i, y in enumerate([.95, .62, 1.28][:bands]):
            rb = r4(rad(y + .035) + .03)
            out.append(D.add(f"{name} band {i + 1}", {"type": "loft", "axis": "y", "sides": sides, "at": [P_(p[0], p[1] + y * k, p[2], p[3] if len(p) > 3 else 0) for p in pts],
                                                     "sections": [{"s": 0, "a": rb, "b": rb}, {"s": r4(.07 * k), "a": rb, "b": rb}]}))
    return out


# ---------------------------------------------------------------- THE FRESCOES as pattern panels (painted/minoan *)
# Drawn in the pattern language (docs/patterns.md): metres from the panel's middle, y up; colours as "#rrggbb" (the
# Minoan painter's few: red, ochre, white, blue, black, yellow). A finish rule paints one on a part made to its W x H
# (`params`, `align: part`). `python3 code/tools/archgen/minoan.py patterns` writes them into assets/patterns/painted.json.
RED, OCHRE, CREAM, BLUE, DARK, YEL, SKIN, SKY = "#b2392c", "#d9a85a", "#efe4c8", "#2f5f8f", "#2a2220", "#e0b040", "#9a4a30", "#a9c6d2"
def _sp(pts, fill=None, stroke=None, line=.015, closed=True, **kw):
    d = {"shape": "spline", "points": [[round(p[0], 3), round(p[1], 3), *p[2:]] for p in pts], **kw}
    if not closed: d["closed"] = False
    if fill: d["fill"] = fill
    if stroke: d["stroke"] = stroke; d["line"] = line
    return d
def _border(W, H, cols=((DARK, .05), (CREAM, .04), (RED, .06))):
    out, y = [], H / 2
    for c, h in cols:
        out.append({"shape": "rect", "w": W + .02, "h": h, "fill": c, "at": [[0, round(y - h / 2, 3)], [0, round(-y + h / 2, 3)]]}); y -= h
    return out
def _lily(x, y0, h, lean=0.0):
    return [_sp([(x, y0), (x + lean * .5, y0 + h * .5), (x + lean, y0 + h)], stroke="#3f6a3a", line=.02, closed=False),
            {"shape": "petals", "n": 3, "r": .09, "inner": .02, "w": .05, "fill": CREAM, "stroke": DARK, "line": .008, "at": [round(x + lean, 3), round(y0 + h + .05, 3)]},
            {"shape": "lens", "r": .07, "w": .03, "fill": RED, "at": [round(x + lean, 3), round(y0 + h + .1, 3)], "rot": 90}]
def _griffin():
    """a wingless griffin couched (facing +x): a lion's body lying with the forelegs stretched out, a short neck, an eagle's
    head with a hooked beak, a peacock-plume crest streaming back, rosettes and spirals on the flank"""
    o = DARK
    out = [_sp([(-.9, -.4), (-1.08, -.2), (-1.04, .06), (-.9, .1), (-.94, .0)], stroke=o, line=.03, closed=False),            # the tail, curled up
           _sp([(.25, -.47), (.95, -.5), (1.03, -.56), (.95, -.6), (.25, -.6)], fill=CREAM, stroke=o),                    # the far foreleg
           _sp([(-.92, -.6), (-1.0, -.42), (-.9, -.24), (-.6, -.14), (-.1, -.13), (.2, -.04), (.36, -.2), (.4, -.42), (.3, -.6), (-.2, -.62)], fill=CREAM, stroke=o),  # body
           _sp([(.22, -.54), (1.0, -.57), (1.08, -.62), (1.0, -.66), (.2, -.66)], fill=CREAM, stroke=o),                   # the near foreleg
           _sp([(-.78, -.3), (-.55, -.36), (-.46, -.56), (-.2, -.6)], stroke=o, line=.02, closed=False),                  # the haunch and hind paw
           _sp([(.14, -.06), (.27, .16), (.44, .3), (.6, .32), (.66, .22), (.58, .06), (.46, -.08), (.36, -.22)], fill=CREAM, stroke=o),  # the neck
           _sp([(.5, .28), (.54, .44), (.66, .5), (.78, .47), (.82, .38), (.74, .28), (.6, .24)], fill=CREAM, stroke=o),     # the head
           {"shape": "points", "points": [[.79, .46], [.95, .41], [.93, .31], [.86, .35], [.8, .35]], "fill": "#c98a2c", "stroke": o, "line": .01},
           {"shape": "circle", "r": .028, "fill": o, "at": [.7, .41]}]
    for (x0, y0), mid, tip, c in (((.6, .48), (.48, .7), (.3, .8), BLUE), ((.56, .46), (.4, .6), (.22, .62), RED), ((.64, .5), (.6, .74), (.48, .88), BLUE)):
        out.append(_sp([(x0, y0), mid, tip], stroke=c, line=.025, closed=False))
        out.append({"shape": "ring", "r": .045, "w": .02, "fill": c, "at": [tip[0], tip[1]]})
        out.append({"shape": "circle", "r": .02, "fill": YEL, "at": [tip[0], tip[1]]})
    out += [{"shape": "ring", "r": .075, "w": .022, "fill": BLUE, "at": [[-.62, -.36], [-.2, -.36], [.18, -.28]]},     # rosettes: ring, dot
            {"shape": "circle", "r": .025, "fill": RED, "at": [[-.62, -.36], [-.2, -.36], [.18, -.28]]},
            _sp([(.32, .0), (.4, .1), (.48, .06), (.44, -.01), (.4, .03)], stroke=BLUE, line=.015, closed=False),       # a spiral on the shoulder
            {"shape": "circle", "r": .022, "fill": RED, "at": [[-.42, -.24], [.0, -.24], [-.8, -.48], [-.05, -.5]]}]
    return out
def _papyrus(x, y0, h, lean=0.0):
    tx, ty = x + lean, y0 + h
    return [_sp([(x, y0), (x + lean * .5, y0 + h * .5), (tx, ty)], stroke="#3f6a3a", line=.02, closed=False),
            {"shape": "points", "points": [[r, q] for r, q in ((round(tx, 3), round(ty, 3)), (round(tx - .14, 3), round(ty + .2, 3)), (round(tx + .14, 3), round(ty + .2, 3)))],
             "fill": "#5f8a4a", "stroke": DARK, "line": .008},
            _sp([(tx - .14, ty + .2), (tx, ty + .25), (tx + .14, ty + .2)], stroke=DARK, line=.012, closed=False)]
def _dolphin():
    return [_sp([(-.45, 0, 1), (-.66, .16, 1), (-.58, 0, 1), (-.66, -.15, 1)], fill=BLUE),
            {"shape": "points", "points": [[-.05, .13], [.08, .3], [.16, .12]], "fill": BLUE},
            _sp([(-.5, 0), (-.3, .12), (.1, .16), (.42, .09), (.6, .02), (.66, 0, 1), (.56, -.04), (.3, -.1), (0, -.12), (-.35, -.06)], fill=BLUE),
            _sp([(-.38, -.05), (0, -.08), (.35, -.06), (.52, -.025), (.3, -.035), (0, -.045)], fill=YEL),
            _sp([(.05, -.1), (.2, -.24), (.24, -.1)], fill=BLUE),
            {"shape": "circle", "r": .022, "fill": CREAM, "at": [.47, .04]}, {"shape": "circle", "r": .011, "fill": DARK, "at": [.475, .04]}]
def _youth(vessel=True):
    s = SKIN
    out = [_sp([(-.06, -.2), (-.2, -.55), (-.24, -.9, 1), (-.12, -.9, 1), (-.08, -.55), (.02, -.25)], fill=s),
           _sp([(.02, -.2), (.12, -.55), (.18, -.9, 1), (.3, -.9, 1), (.22, -.55), (.14, -.22)], fill=s),
           {"shape": "points", "points": [[-.17, 0], [.17, 0], [.24, -.36], [-.2, -.4]], "fill": CREAM, "stroke": DARK, "line": .01},
           {"shape": "rect", "w": .36, "h": .05, "fill": BLUE, "at": [0, -.33]},
           {"shape": "rect", "w": .3, "h": .04, "fill": RED, "at": [0, -.03]},
           _sp([(-.15, 0), (-.18, .3), (-.13, .45), (.12, .47), (.16, .3), (.11, 0)], fill=s),
           _sp([(.02, .47), (.03, .55), (.12, .65), (.1, .74), (-.02, .78), (-.1, .7), (-.08, .55)], fill=s),
           _sp([(-.02, .79), (-.14, .72), (-.18, .5), (-.24, .3), (-.16, .32), (-.09, .58)], fill=DARK),
           {"shape": "circle", "r": .013, "fill": DARK, "at": [.06, .68]},
           _sp([(.1, .42), (.28, .32), (.34, .45)], stroke=s, line=.06, closed=False)]
    if vessel:
        out.append({"shape": "points", "points": [[.24, .42], [.46, .42], [.38, .78], [.3, .78]], "fill": "#c0c4c8", "stroke": DARK, "line": .01, "rot": -8})
    return out
def frescoes():
    P = {}
    W, H = 6.6, 1.8
    lay = [{"shape": "rect", "w": "W", "h": "H", "fill": RED},
           _sp([(-W / 2 - .1, -H / 2, 1), (-W / 2 - .1, -.5), (-2.4, -.62), (-1.3, -.42), (0, -.58), (1.3, -.42), (2.4, -.62), (W / 2 + .1, -.5), (W / 2 + .1, -H / 2, 1)], fill=OCHRE),
           _sp([(-W / 2 - .1, -.62), (-2.4, -.74), (-1.3, -.54), (0, -.7), (1.3, -.54), (2.4, -.74), (W / 2 + .1, -.62)], stroke=CREAM, line=.03, closed=False)]
    for x, h, l in ((-.5, 1.0, -.05), (.5, 1.0, .05), (-2.95, .55, .1), (2.95, .55, -.1)):
        lay += _lily(x, -.6, h, l)
    for x, h, l in ((-3.1, 1.05, .06), (3.1, 1.05, -.06)):
        lay += _papyrus(x, -.6, h, l)
    lay.append({"layers": _griffin(), "at": [-1.75, 0], "mirror": "x"})
    P["minoan griffins"] = {"size": ["W", "H"], "params": {"W": W, "H": H}, "repeat": False, "res": 2048, "palette": "knossos-ochre",
                            "_about": "the THRONE ROOM's griffins (Knossos): two wingless griffins couched facing the throne among lilies and papyrus, lion-bodied, eagle-headed, peacock-crested, spotted with rosettes, on a red ground over a wavy landscape",
                            "layers": lay + _border(W, H)}
    W, H = 8.6, 2.2
    lay = [{"shape": "rect", "w": "W", "h": "H", "fill": SKY},
           _sp([(-W / 2 - .1, -H / 2, 1), (-W / 2 - .1, -.75), (-2.0, -.62), (0, -.8), (2.0, -.64), (W / 2 + .1, -.76), (W / 2 + .1, -H / 2, 1)], fill=OCHRE),
           _sp([(2.3, -.7, 1), (2.45, -.2), (2.35, .2), (2.55, .55), (2.75, .6), (2.62, .2), (2.7, -.2), (2.7, -.72, 1)], fill="#6a4a32")]
    R0 = random.Random(5)
    leaves = [[round(2.55 + R0.uniform(-1.0, 1.0), 3), round(.55 + R0.uniform(-.35, .45), 3)] for _ in range(70)]
    lay.append({"shape": "lens", "r": .09, "w": .035, "fill": "#5f7a4a", "at": leaves, "rot": 35})
    lay.append({"shape": "lens", "r": .08, "w": .03, "fill": "#8aa070", "at": [[round(x + .05, 3), round(y - .04, 3)] for x, y in leaves[::2]], "rot": -30})
    P["minoan bull"] = {"size": ["W", "H"], "params": {"W": W, "H": H}, "repeat": False, "res": 2048, "palette": "knossos-ochre",
                        "_about": "the ground of the CHARGING BULL relief (Knossos, North Entrance): pale blue, an olive tree, the rocky ground, the banded border",
                        "layers": lay + _border(W, H)}
    W, H = 8.0, 1.5
    lay = [{"shape": "rect", "w": "W", "h": "H", "fill": "#dfe9e6"}]
    for sgn in (1, -1):
        pts = [(-W / 2 - .1, sgn * H / 2, 1)] + [(-W / 2 + i * .4, sgn * (.58 - .06 * ((i * 7) % 3))) for i in range(21)] + [(W / 2 + .1, sgn * H / 2, 1)]
        lay.append(_sp(pts, fill="#b59a6a"))
        lay.append(_sp([(x, y - sgn * .05) for x, y, *_ in pts[1:-1]], stroke="#7a6a4a", line=.02, closed=False))
    for x, y, r, f in ((-2.9, .05, -4, 1), (-1.3, -.12, 6, 1), (.4, .1, -3, -1), (2.0, -.08, 5, -1), (3.2, .15, -6, 1)):
        lay.append({"layers": _dolphin(), "at": [x, y], "rot": r, "scale": [f, 1]})
    R0 = random.Random(8)
    fish = [[round(R0.uniform(-3.8, 3.8), 3), round(R0.uniform(-.4, .4), 3)] for _ in range(22)]
    lay.append({"shape": "lens", "r": .07, "w": .03, "fill": YEL, "stroke": DARK, "line": .006, "at": fish, "rot": 90})
    lay.append({"shape": "star", "n": 10, "r": .06, "inner": .5, "fill": "#7a2a24", "at": [[-3.6, -.45], [-.4, .48], [1.1, -.48], [3.7, .45], [-2.0, .46]]})
    P["minoan dolphins"] = {"size": ["W", "H"], "params": {"W": W, "H": H}, "repeat": False, "res": 2048, "palette": "knossos-ochre",
                            "_about": "the DOLPHIN FRESCO (Knossos, the Queen's Megaron): blue dolphins with yellow flanks, small fish and sea-urchins between rocky borders",
                            "layers": lay}
    W, H = 8.0, 2.0
    lay = [{"shape": "rect", "w": "W", "h": "H", "fill": OCHRE},
           _sp([(-W / 2 - .1, -H / 2, 1), (-W / 2 - .1, -.1), (-2, .1), (0, -.15), (2, .12), (W / 2 + .1, -.05), (W / 2 + .1, -H / 2, 1)], fill="#5f8fb4"),
           _sp([(-W / 2 - .1, -H / 2, 1), (-W / 2 - .1, -.62), (-1, -.55), (1, -.68), (W / 2 + .1, -.58), (W / 2 + .1, -H / 2, 1)], fill=CREAM)]
    for i in range(6):
        lay.append({"layers": _youth(i % 2 == 0), "at": [round(-3.2 + 1.28 * i, 3), .1], "scale": [1.05, 1.05]})
    P["minoan procession"] = {"size": ["W", "H"], "params": {"W": W, "H": H}, "repeat": False, "res": 2048, "palette": "knossos-ochre",
                              "_about": "the PROCESSION fresco (Knossos: the Corridor of the Procession, the Cup-bearer): youths in kilts walking in profile, carrying vessels, over wavy bands",
                              "layers": lay + _border(W, H)}
    P["minoan spirals"] = {"size": [.9, .45], "palette": "knossos-ochre", "_about": "a Minoan running-spiral frieze: linked spirals between bands",
                           "layers": [{"shape": "rect", "w": 1.0, "h": .5, "fill": CREAM},
                                      {"shape": "rect", "w": 1.0, "h": .05, "fill": RED, "at": [[0, .2], [0, -.2]]},
                                      _sp([(-.45, -.08), (-.3, -.1), (-.15, 0), (0, .1), (.15, 0), (.3, -.1), (.45, -.08)], stroke=BLUE, line=.025, closed=False),
                                      {"shape": "ring", "r": .1, "w": .025, "fill": BLUE, "at": [[-.225, 0], [.225, 0]]},
                                      {"shape": "ring", "r": .055, "w": .02, "fill": RED, "at": [[-.225, 0], [.225, 0]]},
                                      {"shape": "circle", "r": .018, "fill": DARK, "at": [[-.225, 0], [.225, 0]]}]}
    return P


if __name__ == "__main__" and sys.argv[1:] == ["patterns"]:
    # (by text, one line a pattern, the rest of the file as it was: its hand-kept formatting is not json.dump's)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..", "..", "assets", "patterns", "painted.json")
    lines = [l for l in open(path).read().split("\n") if not l.startswith('    "minoan ')]
    txt = "\n".join(lines).rstrip()
    assert txt.endswith("\n  }\n}"), "painted.json does not end as expected"
    body = txt[:-len("\n  }\n}")].rstrip().rstrip(",")
    new = ",\n".join(f"    {json.dumps(k)}: {json.dumps(v)}" for k, v in frescoes().items())
    open(path, "w").write(body + ",\n" + new + "\n  }\n}\n")
    print(path, len(json.load(open(path))["patterns"]), "patterns")
