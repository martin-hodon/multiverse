# THE DORIC FRIEZE as a kit (2026-12-22, written for the Brandenburg Gate): the colonnade's own `triglyphs` put one over
# every column and one over every gap; a real Doric front often has more -- the Brandenburg Gate four bays over its middle
# passage and three over the others, the Propylaea two over its wider middle intercolumniation. Here the triglyphs go
# where the caller counts them, and each is drawn as it is carved:
#   - the TRIGLYPH: a back plate, the three vertical bands (glyphs) standing proud of it with the two grooves and the
#     two half-grooves between and beside them, and the cap band across their top;
#   - under each, on the architrave, the REGULA with its six GUTTAE hanging below the TAENIA (the fillet along the
#     architrave's top);
#   - over each triglyph and each metope, under the cornice's soffit, a MUTULE (a thin plate; its guttae not drawn);
#   - the METOPES are the frieze's own face between them: a finish paints them (code/tools/greekgen.py `brandenburg-metopes`
#     is a tile of eight relief metopes, the Parthenon's `metopes-*` of eight painted ones), the tile's bays aligned with
#     the triglyphs when the tile's width is eight bays and a bay boundary falls on the frieze's u = 0.
# A RUN is one face of the frieze: {"ts": [positions along it], "axis": "x" (the face runs along x, faces +z or -z) or
# "z", "face": the face plane's coordinate (z for an x run), "out": +1 / -1 (which way it faces)}.
# All helpers add parts to a kit.Doc and return the part names.
import math
from kit import r4, at

Q = math.pi / 2


def triglyph_axes(cols, per_bay):
    """the triglyphs' centres along a row of column axes `cols` (sorted): `per_bay` triglyph spacings in each bay (an int
    for every bay, or one per bay) -- a triglyph over every column, (per_bay - 1) evenly between"""
    out = [cols[0]]
    for k in range(len(cols) - 1):
        n = per_bay[k] if isinstance(per_bay, (list, tuple)) else per_bay
        for i in range(1, n + 1): out.append(cols[k] + (cols[k + 1] - cols[k]) * i / n)
    return [r4(v) for v in out]


def _place(run, t, off, y):
    """a placement at `t` along a run, `off` out from its face (positive: before it), y up; the part's local x along
    the face, its local z out of it"""
    if run["axis"] == "x": return at(t, y, run["face"] + run["out"] * off, 0)
    return at(run["face"] + run["out"] * off, y, t, Q)


def doric_frieze(D, prefix, runs, yf, fh, *, tw, td=.12, ya=None, regula=True, guttae=True, mutules=None, glyphs=True, about=True):
    """the triglyphs on every run at the frieze (foot `yf`, height `fh`), `tw` wide, standing `td` proud of the frieze face;
    `ya` the architrave's top (default yf): the taenia under them, a regula and guttae under each (on the architrave
    face, which is taken as the frieze's); `mutules` {"y": the cornice soffit, "out": how far it stands out, "every":
    "both"/"triglyphs"} -- plates under the soffit over every triglyph (and every metope, "both"); `glyphs` False: each
    triglyph one block (a small or distant order: its grooves left to the finish, the `grooves` pat)"""
    ya = yf if ya is None else ya
    p = prefix
    A = D.add
    cap = min(.12, fh * .1)                                   # the cap band
    gw = tw / 6                                               # a glyph's width (the triglyph in twelfths: half-groove, glyph 2, groove 2...)
    back = td * .45 if glyphs else td
    places, bands, caps = [], [], []
    for run in runs:
        for t in run["ts"]:
            places.append(_place(run, t, back / 2 - .02, yf))
            caps.append(_place(run, t, td / 2 - .02, yf + fh - cap))
            for k in (-1, 0, 1):
                bands.append(_place(run, t + (k * tw / 3 if run["axis"] == "x" else -k * tw / 3 * run["out"]), td / 2 - .02, yf))
    names = []
    names.append(A(p + "triglyphs", {"type": "box", "width": r4(tw), "length": r4(back + .02), "height": r4(fh), "at": places},
                   about="the TRIGLYPHS, one over each column and the rest evenly between, the metopes between them" if about else None))
    if not glyphs: return names + _rest(D, p, runs, yf, fh, tw, ya, regula, guttae, mutules, about)
    names.append(A(p + "triglyph glyphs", {"type": "box", "width": r4(gw), "length": r4(td + .02), "height": r4(fh - cap), "at": bands},
                   about="the three glyphs of each, the grooves between them" if about else None))
    names.append(A(p + "triglyph caps", {"type": "box", "width": r4(tw), "length": r4(td + .02), "height": r4(cap), "at": caps}))
    return names + _rest(D, p, runs, yf, fh, tw, ya, regula, guttae, mutules, about)


def _rest(D, p, runs, yf, fh, tw, ya, regula, guttae, mutules, about):
    """the taenia, regulae, guttae and mutules of doric_frieze"""
    A = D.add
    names = []
    # the TAENIA along each run, and the REGULAE with their GUTTAE under the triglyphs
    th = .1
    for k, run in enumerate(runs):
        L = max(run["ts"]) - min(run["ts"]) + tw + .2
        mid = (max(run["ts"]) + min(run["ts"])) / 2
        pl = _place(run, mid, .03, ya - th)
        names.append(A(p + f"taenia {k + 1}", {"type": "box", "width": r4(L), "length": .08, "height": th, "at": [pl]},
                       about="the TAENIA, the fillet along the architrave's top" if about and k == 0 else None))
    if regula:
        rh = .07
        regs = [_place(run, t, .03, ya - th - rh) for run in runs for t in run["ts"]]
        names.append(A(p + "regulae", {"type": "box", "width": r4(tw), "length": .06, "height": rh, "at": regs},
                       about="the REGULA under each triglyph" if about else None))
        if guttae:
            gd = tw / 9
            gts = []
            for run in runs:
                for t in run["ts"]:
                    for i in range(6):
                        u = (i - 2.5) * tw / 6.4
                        gts.append(_place(run, t + (u if run["axis"] == "x" else -u * run["out"]), .03, ya - th - rh - .09))
            names.append(A(p + "guttae", {"type": "box", "width": r4(gd), "length": r4(gd), "height": .09, "at": gts},
                           about="the six GUTTAE hanging from each regula" if about else None))
    if mutules:
        ys, out = mutules["y"], mutules["out"]
        both = mutules.get("every", "both") == "both"
        ms = []
        for run in runs:
            ts = sorted(run["ts"])
            spots = ts + ([(a + b) / 2 for a, b in zip(ts, ts[1:])] if both else [])
            for t in spots: ms.append(_place(run, t, out / 2, ys - .06))
        names.append(A(p + "mutules", {"type": "box", "width": r4(tw), "length": r4(out - .05), "height": .06, "at": ms},
                       about="the MUTULES under the cornice's soffit" if about else None))
    return names


def doric_entablature(D, prefix, x0, x1, z0, z1, y, *, ah, fh, ch, cout, per_x, per_z=None, tw=None, td=.12, faces="all",
                      mutules=True, guttae=True, glyphs=True, cornice_top=None, about=True):
    """a rectangular Doric ENTABLATURE (x0..x1, z0..z1 the architrave's and frieze's faces) on foot y: the architrave
    `ah`, the frieze `fh` with its triglyphs at `per_x` (positions along the x faces) and `per_z` (along the z faces),
    the cornice `ch` standing `cout` proud (a corona and, `cornice_top` (h, in) over it, a cyma set back). `faces`:
    "all" or a set of "+z", "-z", "+x", "-x" -- the faces that carry triglyphs. Returns (top, part names)."""
    p = prefix
    A = D.add
    W, L, cx, cz = x1 - x0, z1 - z0, (x0 + x1) / 2, (z0 + z1) / 2
    names = [A(p + "architrave", {"type": "box", "width": r4(W), "length": r4(L), "height": r4(ah), "at": [at(cx, y, cz)]},
               about="the ARCHITRAVE" if about else None),
             A(p + "frieze", {"type": "box", "width": r4(W), "length": r4(L), "height": r4(fh), "at": [at(cx, y + ah, cz)]},
               about="the FRIEZE, its metopes between the triglyphs" if about else None)]
    yc = y + ah + fh
    kh, kin = cornice_top or (0, 0)
    names.append(A(p + "cornice", {"type": "box", "width": r4(W + 2 * cout), "length": r4(L + 2 * cout), "height": r4(ch - kh), "at": [at(cx, yc, cz)]},
                   about="the CORNICE (the geison)" if about else None))
    if kh:
        names.append(A(p + "cornice cyma", {"type": "box", "width": r4(W + 2 * cout - 2 * kin), "length": r4(L + 2 * cout - 2 * kin), "height": r4(kh),
                                            "at": [at(cx, yc + ch - kh, cz)]}))
    fs = {"+z", "-z", "+x", "-x"} if faces == "all" else set(faces)
    runs = []
    if per_x:
        for s, f in ((1, "+z"), (-1, "-z")):
            if f in fs: runs.append({"ts": per_x, "axis": "x", "face": z1 if s > 0 else z0, "out": s})
    if per_z:
        for s, f in ((1, "+x"), (-1, "-x")):
            if f in fs: runs.append({"ts": per_z, "axis": "z", "face": x1 if s > 0 else x0, "out": s})
    tw = tw or fh * .62
    names += doric_frieze(D, p, runs, y + ah, fh, tw=tw, td=td, ya=y + ah, guttae=guttae, glyphs=glyphs,
                          mutules={"y": yc, "out": cout} if mutules else None, about=about)
    return yc + ch, names
