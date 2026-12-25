"""THE SUDANO-SAHELIAN KIT (2026-12-22, djenne.py): the soft mud forms of the Niger bend's mosques and houses -- Djenne,
Mopti, Timbuktu's Djinguereber and Sankore, San, Agadez, Bobo-Dioulasso -- as lofts, so nothing reads as a sharp box.

    pinnacle(r, h)                  a SUGARLOAF: the rounded cone of mud on a buttress or a tower's crown
    pilaster(w, out, h, ...)        an ENGAGED PILASTER (buttress) of rounded section, battered, rising through the
                                    parapet and running on into its pinnacle -- one loft, standing on the wall's face
    mud_block(w, d, h, ...)         a BATTERED BLOCK with rounded corners and edges (a tower, a gate block, a corner
                                    buttress): its back face upright (set into the wall), its front and sides drawn in
    face_out(out, top, h, y0)       how far a pilaster's front stands out of the face at height y (for its torons)
    egg(r)                          the OSTRICH EGG on a tower's spire

The torons -- rows of palm sticks out of the walls -- are kit.torons / kit.toron_part (one instanced box part).
Lofts are skinned up y; a loft's section is a superellipse (n 2 an ellipse, 3-4 a soft rounded box).
"""
import math

r4 = lambda v: round(v, 4)


def pinnacle(r, h, sides=12, smooth=2):
    """a Sahel PINNACLE: a rounded cone of mud, r at its foot, h high, its tip blunt (a sugarloaf)"""
    return {"type": "loft", "axis": "y", "sides": sides, "smooth": smooth,
            "sections": [{"s": 0.0, "a": r4(r), "b": r4(r)}, {"s": r4(h * .3), "a": r4(r * .93), "b": r4(r * .93)},
                         {"s": r4(h * .6), "a": r4(r * .72), "b": r4(r * .72)}, {"s": r4(h * .85), "a": r4(r * .4), "b": r4(r * .4)},
                         {"s": r4(h), "a": r4(r * .1), "b": r4(r * .1)}]}


def face_out(out, top, h, y0=0.0):
    """the front of a pilaster(out, top, h) standing at y0: how far it stands out of the wall's face at height y"""
    return lambda y: out + (top - out) * min(1.0, max(0.0, (y - y0) / h))


def pilaster(w, out, h, top=None, back=.3, cone=1.6, n=3.0, sides=12, smooth=2, lean=0.0):
    """AN ENGAGED PILASTER of the Sudano-Sahelian wall, as ONE loft up y from its foot: w wide along the wall (local x),
    standing `out` out of the face (local +z) at its foot and `top` at h (its batter: default 60 % of out), `back` of it
    sunk into the wall behind the face (keep it under the wall's thickness); its section a rounded box (`n`). Over h --
    the parapet's top, or a little over -- it runs on as a PINNACLE `cone` tall, centred over the pilaster's own middle
    (0: it stops level). `lean`: how far the face it stands on draws back by h (a battered tower's front): the whole
    section moves back with it. Place it on the wall's outer face at its foot, its local +z out of the wall."""
    top = out * .6 if top is None else top
    def sec(s, a, f, k=n):        # (a section whose front is f out of the face, its back `back` in)
        return {"s": r4(s), "u": 0, "v": r4((f - back) / 2 - lean * s / h), "a": r4(a), "b": r4((f + back) / 2), "n": k}
    secs = [sec(0.0, w / 2, out), sec(h * .5, w / 2 * .96, (out + top) / 2), sec(h, w / 2 * .9, top)]
    if cone > 0:
        r = min(w / 2 * .9, (top + back) / 2)
        c = (top - back) / 2 - lean
        for f, g, k in ((.3, .9, 2.6), (.62, .66, 2.2), (.86, .36, 2.0), (1.0, .08, 2.0)):
            secs.append({"s": r4(h + cone * f), "u": 0, "v": r4(c), "a": r4(r * g), "b": r4(r * g), "n": k})
    return {"type": "loft", "axis": "y", "sides": sides, "smooth": smooth, "sections": secs}


def mud_block(w, d, h, bw=.5, bd=.5, n=4.0, round_top=.25, sides=16):
    """A BATTERED MUD BLOCK as a loft up y: w wide (local x) and d deep (local z) at its foot, drawn in by `bw` each side
    and `bd` at the front (+z) by its top h, its BACK face (local z = -d/2) kept upright -- set it into a wall; corners
    rounded (`n`), the top's edge eased by `round_top` (m) -- a tower of the qibla wall, a gate block, a corner buttress.
    Placed at its foot's middle."""
    def sec(s, ww, dd):
        return {"s": r4(s), "u": 0, "v": r4(-d / 2 + dd / 2), "a": r4(ww / 2), "b": r4(dd / 2), "n": n}
    wt, dt = w - 2 * bw, d - bd
    secs = [sec(0.0, w, d), sec(h * .5, (w + wt) / 2, (d + dt) / 2), sec(h - round_top, wt + 2 * bw * round_top / h, dt + bd * round_top / h)]
    secs.append(sec(h, wt - 2 * round_top * .6, dt - round_top * .6))
    return {"type": "loft", "axis": "y", "sides": sides, "smooth": 1, "sections": secs}


def egg(r=.13, sides=10):
    """an OSTRICH EGG (white, on a spire's tip): r its half-width, standing on its point"""
    return {"type": "loft", "axis": "y", "sides": sides, "smooth": 2,
            "sections": [{"s": 0.0, "a": r4(r * .3), "b": r4(r * .3)}, {"s": r4(r * .5), "a": r4(r * .85), "b": r4(r * .85)},
                         {"s": r4(r * 1.2), "a": r4(r), "b": r4(r)}, {"s": r4(r * 2.0), "a": r4(r * .75), "b": r4(r * .75)},
                         {"s": r4(r * 2.45), "a": r4(r * .15), "b": r4(r * .15)}]}
