"""lettering.py -- INSCRIPTIONS IN RAISED LETTERS (2026-12-26): Roman capitals as strokes, each a thin bar standing on a face -- the
bronze letters of a frieze (the Pantheon's M AGRIPPA L F COS TERTIVM FECIT). One `bars` part a text, so a finish gilds it by name.

    from lettering import raised
    add("inscription", raised("M·AGRIPPA·L·F·COS·TERTIVM·FECIT", h=.7, z=50.0, y=16.0, width=26))
"""
# a letter: its width (in heights) and its strokes, x across and y up from its foot, both in heights
O = [(.38, 0), (.12, .14), (0, .5), (.12, .86), (.38, 1), (.64, .86), (.76, .5), (.64, .14), (.38, 0)]
FONT = {
    "A": (.7, [[(0, 0), (.35, 1), (.7, 0)], [(.13, .36), (.57, .36)]]), "B": (.52, [[(0, 0), (0, 1), (.36, .98), (.46, .78), (.34, .54), (0, .54)], [(.34, .54), (.52, .3), (.38, .02), (0, 0)]]),
    "C": (.66, [[(.66, .86), (.38, 1), (.12, .86), (0, .5), (.12, .14), (.38, 0), (.66, .14)]]), "D": (.68, [[(0, 0), (0, 1), (.36, .98), (.62, .8), (.68, .5), (.62, .2), (.36, .02), (0, 0)]]),
    "E": (.46, [[(.46, 1), (0, 1), (0, 0), (.46, 0)], [(0, .52), (.38, .52)]]), "F": (.46, [[(.46, 1), (0, 1), (0, 0)], [(0, .52), (.38, .52)]]),
    "G": (.7, [[(.66, .86), (.38, 1), (.12, .86), (0, .5), (.12, .14), (.38, 0), (.68, .12), (.68, .44), (.46, .44)]]), "H": (.68, [[(0, 0), (0, 1)], [(.68, 0), (.68, 1)], [(0, .52), (.68, .52)]]),
    "I": (.02, [[(.01, 0), (.01, 1)]]), "L": (.44, [[(0, 1), (0, 0), (.44, 0)]]), "M": (.84, [[(0, 0), (.1, 1), (.42, .14), (.74, 1), (.84, 0)]]), "N": (.7, [[(0, 0), (0, 1), (.7, 0), (.7, 1)]]),
    "O": (.76, [O]), "P": (.5, [[(0, 0), (0, 1), (.36, .98), (.5, .76), (.36, .5), (0, .48)]]), "Q": (.8, [O, [(.42, .22), (.8, -.12)]]), "R": (.58, [[(0, 0), (0, 1), (.36, .98), (.5, .76), (.36, .52), (0, .5)], [(.28, .5), (.58, 0)]]),
    "S": (.48, [[(.46, .84), (.26, 1), (.04, .82), (.08, .62), (.4, .4), (.46, .18), (.24, 0), (0, .14)]]), "T": (.6, [[(0, 1), (.6, 1)], [(.3, 1), (.3, 0)]]), "V": (.68, [[(0, 1), (.34, 0), (.68, 1)]]), "X": (.64, [[(0, 0), (.64, 1)], [(0, 1), (.64, 0)]]),
    "·": (.08, [[(.0, .46), (.08, .54)]]), " ": (.3, []),
    # (the letters Latin does without: for English and French inscriptions)
    "J": (.3, [[(.28, 1), (.28, .16), (.16, 0), (0, .06)]]), "K": (.58, [[(0, 0), (0, 1)], [(.52, 1), (0, .44)], [(.16, .6), (.58, 0)]]), "U": (.66, [[(0, 1), (0, .28), (.12, .04), (.33, 0), (.54, .04), (.66, .28), (.66, 1)]]),
    "W": (1.0, [[(0, 1), (.26, 0), (.5, .8), (.74, 0), (1.0, 1)]]), "Y": (.62, [[(0, 1), (.31, .5), (.62, 1)], [(.31, .5), (.31, 0)]]), "Z": (.6, [[(0, 1), (.6, 1), (0, 0), (.6, 0)]]), "-": (.3, [[(0, .48), (.3, .48)]]),
}


def raised(text, h, y, z, width=None, x=0.0, stroke=None, depth=.05, gap=.24, sx=1, about=None):
    """`text` in letters `h` tall, their feet at `y`, on the face at `z` (looking along +z; `sx` -1: read from -z), centred on `x`;
    spread to `width` by opening the space between them"""
    gl = [FONT[c] for c in text]
    ink = sum(w for w, _ in gl) * h
    g = (width - ink) / (len(gl) - 1) if width else gap * h
    if g < .05 * h: raise ValueError(f"the inscription is too long for {width} m: {ink:.1f} m of letters")
    s, u, lines = stroke or h * .13, -(ink + g * (len(gl) - 1)) / 2, []
    for w, strokes in gl:
        for st in strokes:
            lines += [[round(x + sx * (u + a * h), 3), round(y + b * h, 3), round(z, 3), round(x + sx * (u + c * h), 3), round(y + d * h, 3), round(z, 3)] for (a, b), (c, d) in zip(st, st[1:])]
        u += w * h + g
    return {"type": "bars", "w": round(s, 3), "h": round(depth, 3), "caps": True, "lines": lines, **({"_about": about} if about else {})}
