"""EGYPTIAN PIECES shared by the generators (2026-12-22, written for djoser.py; for karnak, hatshepsut, pharos, dendera...).

All in plain numbers, axis-aligned where a wall runs along x or z, so the parts are instanced `box`es grouped by size:

  side_box(side, face, t0, t1, n0, n1, y0, y1)   a box in a wall SIDE's own frame -- t along the side, n out of its face
  boxes(add, name, bxs, ...)                    world boxes (x0, z0, x1, z1, y0, y1) as instanced box parts, one per size
  palace_facade(side, face, t0, t1, H, ...)     the NICHED "PALACE FACADE" (serekh panelling) of a mud-brick palace done in
                                                stone: bastions every `pitch`, tall narrow niches on bastions and curtains,
                                                closed by a crown band and a plinth, larger bastions as FALSE DOORS (two
                                                leaves carved shut) or the one TRUE gate with its narrow passage
  reed_plan(r, n, depth)                        a reeded / fluted shaft's plan (n convex reeds), for a `prism`
  papyrus_plan(r)                               a papyrus stem's rounded triangle, for a `prism`
  umbel(r, h, ...), bud(r, h, ...)              open papyrus (umbel) / closed lotus-bud capitals as `loft`s on axis y
  uraeus(scale)                                 a rearing cobra (the uraeus of a frieze) as a `loft` on axis y
  curved_top(w, h, rise, n)                     a shrine front's outline rising in a segmental curve (per-wer, per-nu,
                                                the Houses at Saqqara) for a `screen`

2026-12-22 (hatshepsut.py): cornice(path, h, out, back, profile)  the CAVETTO (gorge) cornice or the TORUS roll as a `sweep`
along any line; osiride(H)  an OSIRIDE figure (mummy, crossed arms, crook and flail, beard, double crown); hathor_capital(r)
the HATHOR (sistrum) capital, two-faced; sphinx_lofts(L)  a cheap avenue sphinx (ram=True: Karnak's criosphinx); horus_falcon(H)  a seated Horus falcon in the double crown; place(parts, prefix, pts, add)  sets such
a figure's parts at many [x, y, z, yaw] as instanced parts (offsets in the figure's frame, '_both' for two-faced pieces).

The torus roll and the cavetto (gorge) cornice are also engine profiles: `courses: [{y, h, out, profile: "torus" | "gorge"}]`
on a `wall` or `enclosure` (dendera.py crown(), docs/arch.md "The Egyptian temple").
"""
import math

r4 = lambda v: round(v, 4)
r2 = lambda v: round(v, 2)


def side_box(side, face, t0, t1, n0, n1, y0, y1):
    """a box given in a wall side's frame -- t0..t1 along it, n0..n1 out of its outer face (n 0 the face), y0..y1 -- as a
    world box (x0, z0, x1, z1, y0, y1). `side` the way the face looks: "e" (+x), "w" (-x), "s" (+z), "n" (-z); `face` the
    face's world coordinate (x for e/w, z for n/s, signed); t runs along z for e/w, along x for n/s."""
    if side == "e": return (face + n0, t0, face + n1, t1, y0, y1)
    if side == "w": return (face - n1, t0, face - n0, t1, y0, y1)
    if side == "s": return (t0, face + n0, t1, face + n1, y0, y1)
    if side == "n": return (t0, face - n1, t1, face - n0, y0, y1)
    raise ValueError(side)


def boxes(add, name, bxs, about=None, q=r2, **kw):
    """world boxes (x0, z0, x1, z1, y0, y1) as instanced `box` parts, one part per size (`name`, `name 2`, ...; sizes
    rounded by `q`, centimetres by default, so near-equal niches share a part); returns the part names"""
    groups = {}
    for x0, z0, x1, z1, y0, y1 in bxs:
        if x1 - x0 < .01 or z1 - z0 < .01 or y1 - y0 < .01: continue
        groups.setdefault((q(x1 - x0), q(z1 - z0), q(y1 - y0)), []).append([r4((x0 + x1) / 2), r4(y0), r4((z0 + z1) / 2), 0])
    names = []
    for k, ((w, l, h), places) in enumerate(sorted(groups.items(), key=lambda g: -len(g[1]))):
        nm = name if k == 0 else f"{name} {k + 1}"
        add(nm, {"type": "box", "width": w, "length": l, "height": h, "at": places, **kw}, about if k == 0 else None)
        names.append(nm)
    return names


def _niches(a, b, nw, rw, edge):
    """niches nw wide in the span a..b and the ribs between them (rw the ribs' target width); `edge`: ribs at both ends
    too (a bastion's face), else the niches run to the ends (a curtain between two bastions' sides). Returns the ribs'
    spans [(t0, t1), ...] -- the niches are what lies between."""
    L = b - a
    if L < nw + (2 * rw if edge else 0) - 1e-6: return [] if not edge else [(a, b)]
    if edge:
        n = max(1, round((L - rw) / (nw + rw)))
        w = (L - n * nw) / (n + 1)
        return [(a + i * (nw + w), a + i * (nw + w) + w) for i in range(n + 1)]
    n = max(1, round((L + rw) / (nw + rw)))
    if n == 1: return []
    w = (L - n * nw) / (n - 1)
    return [(a + nw + i * (nw + w), a + nw + i * (nw + w) + w) for i in range(n - 1)]


def palace_facade(side, face, t0, t1, H, pitch=6.4, bw=2.8, proj=1.6, nw=.6, rw=.55, depth=.45, crown=1.0, plinth=.6,
                  gates=(), gate_w=10.4, gate_p=4.0, door_w=2.4, door_h=5.2, pass_w=1.05, pass_h=3.6, bastions=True, ext=0.0, margin=1.2):
    """THE PALACE FACADE along one side of a wall, outside its face (n >= 0; the wall's core is the caller's): returns
    {"body": [...] (the niches' backs), "band": [...], "rib": [...], "leaf": [...], "frame": [...] (a door's lintel, jambs)} lists of world boxes (side_box's).
    - bastions `bw` wide standing `proj` out, every `pitch` (fitted to the side's length), each face with niches between
      edge ribs; the curtains between with niches running to the bastions' sides; every niche `nw` wide and `depth` deep,
      from the plinth to the crown band (the bands run along curtains and bastion fronts alike);
    - `gates`: [(t, "false" | "true"), ...] the larger bastions `gate_w` wide standing `gate_p` out: a FALSE door is a
      pair of leaves carved shut under a lintel; the TRUE one a narrow passage `pass_w` by `pass_h` straight through it
      (cut the core behind it yourself);
    - `ext`: run the curtain's bands on past both ends (to close a corner's square)."""
    out = {"body": [], "band": [], "rib": [], "leaf": [], "frame": []}
    B = lambda *a: side_box(side, face, *a)
    yb, yc = plinth, H - crown                          # the niches' foot and head
    L = t1 - t0
    feats = []                                          # (a, b, kind, t)
    for (tc, kind) in gates:
        feats.append((tc - gate_w / 2, tc + gate_w / 2, kind, tc))
    if bastions:
        n = max(1, round(L / pitch)); p = L / n
        for k in range(n):
            c = t0 + p * (k + .5)
            a, b = c - bw / 2, c + bw / 2
            if a < t0 + margin or b > t1 - margin: continue
            if any(a < g[1] + 1.0 and b > g[0] - 1.0 for g in feats if g[2] != "b"): continue
            feats.append((a, b, "b", c))
    feats.sort()
    # the curtains: niches between the features, bands along the whole side (split only at a true passage)
    prev = t0 + margin
    for f in feats + [None]:
        a = f[0] if f else t1 - margin
        for r0, r1 in _niches(prev, a, nw, rw, edge=False):
            out["rib"].append(B(r0, r1, 0, depth, yb, yc))
        if f: prev = f[1]
    for r0, r1 in ((t0 - ext, t0 + margin), (t1 - margin, t1 + ext)):  # the corners' plain arrises
        out["rib"].append(B(r0, r1, 0, depth, yb, yc))
    trues = [f for f in feats if f[2] == "true"]
    spans = [(t0 - ext, t1 + ext)]
    for f in trues:
        spans = [s for sp in spans for s in ((sp[0], f[3] - pass_w / 2), (f[3] + pass_w / 2, sp[1]))]
    for s0, s1 in spans:
        out["band"].append(B(s0, s1, 0, depth, 0, yb))
    out["band"].append(B(t0 - ext, t1 + ext, 0, depth, yc, H))
    # the bastions and gates
    for a, b, kind, c in feats:
        P = proj if kind == "b" else gate_p
        if kind == "true":
            for s0, s1 in ((a, c - pass_w / 2), (c + pass_w / 2, b)):
                out["body"].append(B(s0, s1, 0, P - depth, 0, H))
                out["band"].append(B(s0, s1, P - depth, P, 0, yb))
            out["body"].append(B(c - pass_w / 2, c + pass_w / 2, 0, P - depth, pass_h, H))
        else:
            out["body"].append(B(a, b, 0, P - depth, 0, H))
            out["band"].append(B(a, b, P - depth, P, 0, yb))
        out["band"].append(B(a, b, P - depth, P, yc, H))
        if kind == "b":
            for r0, r1 in _niches(a, b, nw, rw, edge=True): out["rib"].append(B(r0, r1, P - depth, P, yb, yc))
            continue
        d0, d1 = c - door_w / 2, c + door_w / 2
        for s0, s1 in ((a, d0), (d1, b)):
            for r0, r1 in _niches(s0, s1, nw, rw, edge=True): out["rib"].append(B(r0, r1, P - depth, P, yb, yc))
        if kind == "false":                             # two leaves carved shut, a hair proud of the recess, under the lintel
            g = .04
            for s0, s1 in ((d0, c - g), (c + g, d1)):
                out["leaf"].append(B(s0, s1, P - depth, P - depth + .1, yb, door_h))
            out["frame"].append(B(d0, d1, P - depth, P - .08, door_h, yc))
        else:                                           # the passage's jambs and the panel over it
            for s0, s1 in ((d0, c - pass_w / 2), (c + pass_w / 2, d1)):
                out["frame"].append(B(s0, s1, P - depth, P - .08, yb, yc))
            out["frame"].append(B(c - pass_w / 2, c + pass_w / 2, P - depth, P - .08, pass_h, yc))
    return out


# ---- columns ---------------------------------------------------------------------------------------------------------
def reed_plan(r, n=16, depth=.1, rot=0.0):
    """a REEDED shaft's plan: n convex reeds bound together (Djoser's colonnade; `depth` the grooves between them) --
    three points a reed, [[x, z], ...] for a prism's `plan.points`. A FLUTED one (concave) reads the same at this size."""
    pts = []
    for k in range(n):
        a0 = rot + 2 * math.pi * k / n
        for f, rr in ((0.0, r - depth), (.3, r), (.7, r)):
            a = a0 + 2 * math.pi * f / n
            pts.append([r4(rr * math.sin(a)), r4(rr * math.cos(a))])
    return pts


def papyrus_plan(r, n=5):
    """a PAPYRUS stem's section, a triangle with rounded corners (the House of the North's columns): [[x, z], ...], one
    corner toward +z"""
    pts = []
    for k in range(3):
        c = 2 * math.pi * k / 3
        for j in range(n):
            a = c + (j / (n - 1) - .5) * 2 * math.pi / 3 * .8
            rr = r * (1.0 - .18 * abs(j / (n - 1) - .5) * 2)
            pts.append([r4(rr * math.sin(a)), r4(rr * math.cos(a))])
    return pts


def umbel(r, h, flare=2.0, sides=12, bell=False):
    """an OPEN PAPYRUS capital (umbel): from the shaft's radius r flaring to r*flare at its top, h tall -- a `loft` dict
    (axis y) without `at`. bell (2026-12-22, karnak.py): the New Kingdom's great CONVEX BELL (the Karnak nave's), swelling
    fast from the neck and levelling out to r*flare, a lip turned out at the rim, its top falling in to the abacus"""
    if bell:
        prof = ((0, .95), (.15, 1.24), (.34, 1.58), (.52, 1.84), (.66, 1.97), (.72, 2.04), (.77, 2.0), (1.0, .72))   # (the top falls in to the abacus: no ledge)
        k = flare / 2.0
        return {"type": "loft", "axis": "y", "sides": sides,
                "sections": [{"s": r4(h * t), "a": r4(r * f * (k if t > 0 else 1)), "b": r4(r * f * (k if t > 0 else 1))} for t, f in prof]}
    return {"type": "loft", "axis": "y", "sides": sides,
            "sections": [{"s": 0, "a": r4(r * .92), "b": r4(r * .92)}, {"s": r4(h * .25), "a": r4(r * .85), "b": r4(r * .85)},
                         {"s": r4(h * .75), "a": r4(r * flare * .82), "b": r4(r * flare * .82)}, {"s": r4(h), "a": r4(r * flare), "b": r4(r * flare)}]}


def bud(r, h, swell=1.35, sides=12):
    """a CLOSED (lotus or papyrus) BUD capital: swelling to r*swell and closing to a blunt top -- a `loft` (axis y)"""
    return {"type": "loft", "axis": "y", "sides": sides,
            "sections": [{"s": 0, "a": r4(r * .92), "b": r4(r * .92)}, {"s": r4(h * .35), "a": r4(r * swell), "b": r4(r * swell)},
                         {"s": r4(h * .8), "a": r4(r * swell * .8), "b": r4(r * swell * .8)}, {"s": r4(h), "a": r4(r * .55), "b": r4(r * .55)}]}


def uraeus(sc=1.0, sides=8):
    """a REARING COBRA (uraeus), the frieze's unit: the body upright from its coil, the spread hood (wide along x,
    thin), the small head bowed forward (+z) -- a `loft` (axis y), sc 1 ~1.1 m tall"""
    S = lambda s, a, b, v=0.0: {"s": r4(s * sc), "a": r4(a * sc), "b": r4(b * sc), "v": r4(v * sc)}
    return {"type": "loft", "axis": "y", "sides": sides,
            "sections": [S(0, .13, .15), S(.28, .11, .1), S(.36, .19, .06, .01), S(.58, .27, .05, .02), S(.84, .25, .05, .03),
                         S(.95, .12, .06, .05), S(1.02, .07, .09, .09), S(1.08, .045, .08, .14)]}


def curved_top(w, h, rise, n=8):
    """a shrine front's outline, w wide, its sides h tall, the top rising in a segmental curve `rise` higher at the middle
    -- [[u, v], ...] for a `screen` (its face at local z 0, `t` behind)"""
    a = w / 2
    R = (a * a + rise * rise) / (2 * rise); yc = h + rise - R          # the arc's centre
    th = math.asin(a / R)
    pts = [[-a, 0.0], [a, 0.0], [a, h]]
    pts += [[R * math.sin(th - 2 * th * k / n), yc + R * math.cos(th - 2 * th * k / n)] for k in range(1, n)]
    pts += [[-a, h]]
    return [[r4(u), r4(v)] for u, v in pts]


# ---- mouldings (2026-12-22, for hatshepsut.py) -----------------------------------------------------------------------
# (the same profiles as code/js/arch/courses.js "gorge" and "torus", for a SWEEP along any line -- a colonnade's architrave, a
#  free-standing portal -- where no `wall` with `courses` stands)
GORGE = [[r4(1 - math.sqrt(1 - (k / 7) ** 2)), r4(k / 7 * .82)] for k in range(8)] + [[1, .82], [1, 1], [0, 1]]
TORUS = [[r4(math.sin(k * math.pi / 8)), r4(.5 - .5 * math.cos(k * math.pi / 8))] for k in range(9)]


def cornice(path, h=1.0, out=.7, back=.4, profile="gorge", y=0.0):
    """the CAVETTO (gorge) CORNICE -- or with profile "torus" the TORUS roll -- along `path` [[x, z], ...] at height y: a
    `sweep` dict (no `at`), the moulding standing out `out` to the RIGHT of the way the path runs (a path along +x faces
    +z), `back` metres of it set into the wall behind so it is carried, `h` tall (a torus: its h is its diameter)"""
    prof = GORGE if profile == "gorge" else TORUS
    pts = [[r4(u * out), r4(v * h)] for u, v in prof] + [[r4(-back), r4(h)], [r4(-back), 0.0]]
    return {"type": "sweep", "profile": pts, "path": [[r4(x), r4(y), r4(z)] for x, z in path], "step": 50.0, "caps": True}


# ---- figures, in their own frame: the foot at the origin, facing +z; place them by `at` [x, y, z, yaw] --------------
def osiride(H=5.2, sides=8):
    """an OSIRIDE FIGURE (the king as Osiris -- Hatshepsut's portico, the Ramesseum): the body wrapped as a mummy from
    the feet to the neck, the forearms crossed on the breast with the crook and the flail, the plaited divine beard, the
    DOUBLE CROWN (the red deshret round the white hedjet). H the whole height to the crown's knob. Returns
    {suffix: part dict without `at`} -- 'body', 'head', 'crown red', 'crown white', 'beard', 'arm r', 'arm l', 'crook',
    'flail', 'crown plate' (the red crown's tall back), 'eyes' (one box over both: a dark band) -- every part instanced the same way, so 26 figures are 10 parts."""
    k = H
    Y = lambda s, a, b, v=0.0, u=0.0, n=2.0: {"s": r4(s * k), "a": r4(a * k), "b": r4(b * k), "v": r4(v * k), "u": r4(u * k), "n": n}
    X = lambda s, v, u, a, b: {"s": r4(s * k), "v": r4(v * k), "u": r4(u * k), "a": r4(a * k), "b": r4(b * k)}
    out = {
        "body": {"type": "loft", "axis": "y", "sides": sides, "smooth": 1, "sections": [
            Y(0, .072, .066, .006, n=2.4), Y(.05, .074, .072, .014, n=2.4), Y(.26, .086, .066, 0), Y(.46, .108, .072, 0),
            Y(.6, .128, .08, .004), Y(.69, .136, .076, 0, n=2.6), Y(.715, .1, .064, -.004), Y(.74, .042, .042, -.004)]},
        "head": {"type": "loft", "axis": "y", "sides": 8, "smooth": 1, "sections": [
            Y(.73, .04, .044, -.002), Y(.765, .05, .056, .004), Y(.8, .052, .058, .004), Y(.835, .05, .054, 0), Y(.855, .04, .044, -.004)]},
        # the red crown: a flat-topped cap, its back rising in a tall plate (here a low collar -- the white crown fills it)
        "crown red": {"type": "loft", "axis": "y", "sides": 8, "sections": [
            Y(.8, .057, .06, -.004, n=2.6), Y(.86, .058, .06, -.006, n=2.6), Y(.9, .056, .058, -.008, n=2.6), Y(.905, .045, .047, -.008)]},
        "crown white": {"type": "loft", "axis": "y", "sides": 8, "smooth": 1, "sections": [
            Y(.89, .04, .042, -.006), Y(.94, .036, .038, -.008), Y(.975, .026, .028, -.01), Y(.99, .016, .018, -.01), Y(1.0, .006, .006, -.01)]},
        "beard": {"type": "loft", "axis": "y", "sides": 4, "sections": [Y(.69, .012, .011, .07), Y(.745, .014, .012, .052)]},
        # the forearms crossed on the breast, the right over the left, the fists at the shoulders
        "arm r": {"type": "loft", "axis": "x", "sides": 6, "sections": [X(-.135, .6, .045, .03, .03), X(-.03, .635, .088, .032, .03), X(.075, .675, .085, .03, .03)]},
        "arm l": {"type": "loft", "axis": "x", "sides": 6, "sections": [X(-.075, .675, .08, .03, .03), X(.03, .64, .082, .032, .03), X(.135, .6, .042, .03, .03)]},
        # (the crook in the right fist, the flail in the left, both through the fists and up past the shoulders)
        "crook": {"type": "loft", "axis": "y", "sides": 4, "sections": [Y(.62, .008, .008, .1, .045), Y(.76, .008, .008, .1, .075), Y(.775, .024, .008, .1, .06)]},
        "flail": {"type": "loft", "axis": "y", "sides": 4, "sections": [Y(.62, .008, .008, .093, -.045), Y(.75, .01, .008, .093, -.07), Y(.775, .026, .012, .09, -.09)]},
        "crown plate": {"type": "box", "width": r4(.07 * k), "length": r4(.014 * k), "height": r4(.075 * k), "_dz": r4(-.056 * k), "_dy": r4(.88 * k)},
        "eyes": {"type": "box", "width": r4(.058 * k), "length": r4(.006 * k), "height": r4(.006 * k), "_dz": r4(.057 * k), "_dy": r4(.807 * k)},
    }
    return out


def hathor_capital(r=.45, faces=2, H=None):
    """a HATHOR CAPITAL (the sistrum column: Deir el-Bahari, Dendera, Philae) on a shaft of radius r, its foot at the
    origin: the goddess's broad woman's face -- as wide as the shaft and more, about 1 m tall -- with COW'S EARS on
    `faces` sides (2: front and back, +z and -z), framed by the heavy wig whose two lappets fall beside it and curl
    outward at their ends, the NAOS (the sistrum's little shrine) on her head under its cavetto, the abacus over it.
    H its whole height (default 4.4 r). Returns ({suffix: part without `at`}, height); parts marked "_both" are drawn for
    both faces (place them twice, the second turned half round)."""
    Hc = H or 4.4 * r
    W = max(r, Hc / 4.0)                         # (the face's half-width: never narrower than the shaft)
    Y = lambda s, a, b, v=0.0, n=2.0: {"s": r4(s), "a": r4(a), "b": r4(b), "v": r4(v), "n": n}
    Z = lambda s, a, b, v, n=2.0: {"s": r4(s), "a": r4(a), "b": r4(b), "v": r4(v), "n": n}
    yf = Hc * .34                                # the face's middle
    parts = {
        # the wig: a block behind and round the face, from the curls to the crown of the head
        "wig": {"type": "loft", "axis": "y", "sides": 8, "sections": [
            Y(0, W * 1.2, W * .8, 0, 3.0), Y(Hc * .1, W * 1.32, W * .86, 0, 3.0), Y(Hc * .5, W * 1.25, W * .86, 0, 3.0),
            Y(Hc * .6, W * 1.08, W * .78, 0, 3.0), Y(Hc * .64, W * .8, W * .6, 0, 3.0)]},
        "face": {"type": "loft", "axis": "z", "sides": 10, "_both": True, "sections": [
            Z(W * .7, W * .98, Hc * .25, yf, 3.0), Z(W * .94, W * .96, Hc * .245, yf, 3.0),
            Z(W * 1.0, W * .9, Hc * .23, yf - Hc * .01, 2.8), Z(W * 1.03, W * .55, Hc * .14, yf - Hc * .02, 2.4)]},
        # the two lappets, standing proud of the face's sides down to the outward curls
        "lappet r": {"type": "box", "width": r4(W * .34), "length": r4(W * .3), "height": r4(Hc * .5), "_dx": r4(-W * 1.1), "_dz": r4(W * .8), "_dy": r4(Hc * .1), "_both": True},
        "lappet l": {"type": "box", "width": r4(W * .34), "length": r4(W * .3), "height": r4(Hc * .5), "_dx": r4(W * 1.1), "_dz": r4(W * .8), "_dy": r4(Hc * .1), "_both": True},
        "curls": {"type": "loft", "axis": "z", "sides": 8, "sections": [
            {"s": r4(-W * .98), "u": 0, "v": r4(Hc * .08), "a": r4(W * 1.5), "b": r4(Hc * .07), "n": 3.0},
            {"s": r4(W * .98), "u": 0, "v": r4(Hc * .08), "a": r4(W * 1.5), "b": r4(Hc * .07), "n": 3.0}]},
        # the cow's ears, flat and wide, out from the wig's top corners
        "ears": {"type": "loft", "axis": "x", "sides": 4, "_both": True, "sections": [
            {"s": r4(-W * 1.75), "u": r4(W * .78), "v": r4(Hc * .5), "a": r4(W * .04), "b": r4(Hc * .03)},
            {"s": r4(-W * 1.45), "u": r4(W * .78), "v": r4(Hc * .52), "a": r4(W * .07), "b": r4(Hc * .08)},
            {"s": r4(-W * 1.15), "u": r4(W * .74), "v": r4(Hc * .53), "a": r4(W * .05), "b": r4(Hc * .05)},
            {"s": r4(-W * .7), "u": r4(W * .6), "v": r4(Hc * .53), "a": r4(W * .01), "b": r4(W * .01)},
            {"s": r4(W * .7), "u": r4(W * .6), "v": r4(Hc * .53), "a": r4(W * .01), "b": r4(W * .01)},
            {"s": r4(W * 1.15), "u": r4(W * .74), "v": r4(Hc * .53), "a": r4(W * .05), "b": r4(Hc * .05)},
            {"s": r4(W * 1.45), "u": r4(W * .78), "v": r4(Hc * .52), "a": r4(W * .07), "b": r4(Hc * .08)},
            {"s": r4(W * 1.75), "u": r4(W * .78), "v": r4(Hc * .5), "a": r4(W * .04), "b": r4(Hc * .03)}]},
        # (the features carved and painted, standing a little proud of the flat face so they read from 10-20 m: the
        #  almond eyes, the brows over them, the nose, the mouth)
        "eye r": {"type": "box", "width": r4(W * .3), "length": r4(W * .1), "height": r4(Hc * .055), "_dx": r4(-1 * W * .34), "_dz": r4(W * 1.0), "_dy": r4(yf + Hc * .035), "_both": True},
        "brow r": {"type": "box", "width": r4(W * .38), "length": r4(W * .1), "height": r4(Hc * .025), "_dx": r4(-1 * W * .34), "_dz": r4(W * 1.0), "_dy": r4(yf + Hc * .115), "_both": True},
        "eye l": {"type": "box", "width": r4(W * .3), "length": r4(W * .1), "height": r4(Hc * .055), "_dx": r4(1 * W * .34), "_dz": r4(W * 1.0), "_dy": r4(yf + Hc * .035), "_both": True},
        "brow l": {"type": "box", "width": r4(W * .38), "length": r4(W * .1), "height": r4(Hc * .025), "_dx": r4(1 * W * .34), "_dz": r4(W * 1.0), "_dy": r4(yf + Hc * .115), "_both": True},
        "nose": {"type": "box", "width": r4(W * .22), "length": r4(W * .2), "height": r4(Hc * .13), "_dz": r4(W * 1.04), "_dy": r4(yf - Hc * .085), "_both": True},
        "mouth": {"type": "box", "width": r4(W * .46), "length": r4(W * .1), "height": r4(Hc * .04), "_dz": r4(W * 1.0), "_dy": r4(yf - Hc * .155), "_both": True},
        "naos": {"type": "box", "width": r4(W * 1.6), "length": r4(W * 1.1), "height": r4(Hc * .22), "_dy": r4(Hc * .62)},
        "naos cornice": {"type": "box", "width": r4(W * 1.85), "length": r4(W * 1.3), "height": r4(Hc * .07), "_dy": r4(Hc * .84)},
        "abacus": {"type": "box", "width": r4(W * 2.0), "length": r4(W * 2.0), "height": r4(Hc * .09), "_dy": r4(Hc * .91)},
    }
    if faces < 2:
        for p in parts.values(): p.pop("_both", None)
    return parts, r4(Hc)


def horus_falcon(H=3.4, sides=10):
    """a HORUS FALCON, seated upright (Edfu, Hatshepsut's ramp): the slim body, the wings folded along its sides and
    back, the tail down to the plinth behind, the round head with its hooked beak and the dark eye mark, the DOUBLE
    CROWN. Its foot at the origin, facing +z, H to the crown's top -- {suffix: part without `at`}: 'body', 'wings',
    'tail', 'head', 'beak', 'eyes', 'tear', 'crown red', 'crown plate', 'crown white'."""
    k = H / 3.45
    Y = lambda s, a, b, v=0.0, n=2.0: {"s": r4(s * k), "a": r4(a * k), "b": r4(b * k), "v": r4(v * k), "n": n}
    Z = lambda s, a, b, v: {"s": r4(s * k), "a": r4(a * k), "b": r4(b * k), "v": r4(v * k)}
    # (leaning a little forward: the sections' middles move to +z as they rise; the wings folded over the BACK, narrower
    #  than the body so they do not stand out as flippers; the tail a long plate from the wings' tips to the plinth)
    return {
        "body": {"type": "loft", "axis": "y", "sides": sides, "smooth": 1, "sections": [
            Y(0, .27, .32, .0), Y(.45, .33, .4, .05), Y(1.1, .35, .41, .12), Y(1.65, .3, .35, .18), Y(2.0, .22, .26, .2), Y(2.2, .17, .19, .2)]},
        "wings": {"type": "loft", "axis": "y", "sides": sides, "smooth": 1, "sections": [
            Y(.35, .22, .14, -.36), Y(.9, .32, .24, -.24), Y(1.5, .33, .26, -.08), Y(1.9, .26, .2, .02), Y(2.05, .16, .12, .06)]},
        "tail": {"type": "loft", "axis": "z", "sides": 4, "sections": [Z(-.82, .17, .05, .04), Z(-.62, .2, .07, .3), Z(-.42, .21, .09, .6)]},
        "head": {"type": "loft", "axis": "y", "sides": 8, "smooth": 1, "sections": [
            Y(2.12, .16, .19, .2), Y(2.36, .21, .25, .23), Y(2.6, .2, .24, .22), Y(2.78, .13, .15, .19)]},
        "beak": {"type": "loft", "axis": "z", "sides": 6, "sections": [
            Z(.35, .12, .12, 2.46), Z(.5, .1, .1, 2.43), Z(.6, .065, .08, 2.36), Z(.65, .035, .05, 2.26), Z(.66, .015, .02, 2.2)]},
        "eyes": {"type": "box", "width": r4(.43 * k), "length": r4(.08 * k), "height": r4(.08 * k), "_dz": r4(.35 * k), "_dy": r4(2.5 * k)},
        # (the dark 'tear' under the eye, the falcon's malar stripe, down the cheeks)
        "tear": {"type": "box", "width": r4(.44 * k), "length": r4(.1 * k), "height": r4(.2 * k), "_dz": r4(.27 * k), "_dy": r4(2.3 * k)},
        "crown red": {"type": "loft", "axis": "y", "sides": 8, "sections": [Y(2.7, .17, .19, .18, 2.6), Y(2.94, .17, .19, .17, 2.6), Y(2.96, .13, .14, .17)]},
        "crown plate": {"type": "box", "width": r4(.2 * k), "length": r4(.05 * k), "height": r4(.3 * k), "_dz": r4(.02 * k), "_dy": r4(2.86 * k)},
        "crown white": {"type": "loft", "axis": "y", "sides": 8, "smooth": 1, "sections": [
            Y(2.9, .12, .13, .18), Y(3.11, .1, .11, .17), Y(3.29, .06, .065, .16), Y(3.41, .02, .02, .16)]},
    }


def sphinx_lofts(L=3.0, lion=False, sides=6, ram=False):
    """a SPHINX of an avenue, couchant, lion's body and the king's head in the striped NEMES with the beard, facing +z,
    L long (rump to paws), its belly on the origin's level -- {suffix: part without `at`}: 'body', 'paws', 'head',
    'nemes' (the headcloth, its lappets on the breast). Cheap (a few hundred triangles) for avenues of a hundred.
    lion: a recumbent LION instead (the ramp's balustrade): 'mane' for the nemes, a muzzle for the face.
    ram (2026-12-22, karnak.py): a CRIOSPHINX, Amun's ram-headed lion (Karnak's avenues): 'wig' (the striped wig
    behind the head, its lappets on the breast) for the nemes, the ram's long head with its arched nose, the HORNS
    curled flat beside the head ('horn r', 'horn l': discs), and the little KING standing on the paws under the chin
    ('king', 'king head')."""
    k = L / 3.0
    Z = lambda s, a, b, v, n=2.0: {"s": r4(s * k), "a": r4(a * k), "b": r4(b * k), "v": r4(v * k), "n": n}
    out = {
        "body": {"type": "loft", "axis": "z", "sides": sides, "smooth": 1, "sections": [
            Z(-1.5, .2, .25, .23), Z(-1.25, .42, .45, .43), Z(-.6, .38, .4, .38), Z(.1, .4, .46, .44), Z(.55, .34, .52, .5), Z(.72, .2, .3, .6)]},
        "paws": {"type": "box", "width": r4(.62 * k), "length": r4(1.1 * k), "height": r4(.22 * k), "_dz": r4(.95 * k)},
        "nemes": {"type": "loft", "axis": "y", "sides": sides, "smooth": 1, "sections": [
            Z(.9, .36, .2, .62), Z(1.2, .3, .22, .62), Z(1.5, .28, .24, .64), Z(1.68, .18, .2, .66)]},
        "head": {"type": "loft", "axis": "z", "sides": sides, "sections": [
            Z(.72, .16, .2, 1.32), Z(.86, .17, .2, 1.3), Z(.92, .12, .14, 1.28), Z(.95, .05, .08, 1.25)]},
    }
    if lion:
        out["mane"] = out.pop("nemes")
        out["mane"]["sections"] = [Z(.75, .4, .34, .55), Z(1.1, .44, .38, .6), Z(1.45, .34, .32, .58), Z(1.62, .16, .16, .56)]
        out["head"]["sections"] = [Z(.8, .2, .22, 1.25), Z(.98, .17, .18, 1.2), Z(1.08, .1, .1, 1.12)]
        out["tail"] = {"type": "loft", "axis": "z", "sides": 4, "sections": [Z(-1.75, .05, .05, .06), Z(-1.45, .06, .06, .12)]}
        out = {k: out[k] for k in ("body", "paws", "mane", "head", "tail")}
    elif ram:
        out["wig"] = out.pop("nemes")
        out["wig"]["sections"] = [Z(.82, .34, .22, .6), Z(1.12, .3, .25, .62), Z(1.36, .2, .2, .62)]
        out["head"]["sections"] = [Z(.6, .15, .19, 1.32), Z(.78, .16, .2, 1.36), Z(.95, .13, .17, 1.3), Z(1.1, .1, .13, 1.18),
                                   Z(1.22, .075, .1, 1.06), Z(1.27, .04, .06, 1.0)]
        for j, nm in ((1, "r"), (-1, "l")):              # (each horn a flat coil against the side of the head, behind the eye)
            out[f"horn {nm}"] = {"type": "loft", "axis": "x", "sides": sides + 2, "sections": [
                {"s": r4(j * .12 * k), "u": r4(.8 * k), "v": r4(1.25 * k), "a": r4(.07 * k), "b": r4(.07 * k)},
                {"s": r4(j * .15 * k), "u": r4(.8 * k), "v": r4(1.25 * k), "a": r4(.21 * k), "b": r4(.2 * k)},
                {"s": r4(j * .23 * k), "u": r4(.8 * k), "v": r4(1.25 * k), "a": r4(.2 * k), "b": r4(.19 * k)},
                {"s": r4(j * .27 * k), "u": r4(.8 * k), "v": r4(1.25 * k), "a": r4(.08 * k), "b": r4(.08 * k)}]}
            if j < 0: out[f"horn {nm}"]["sections"].reverse()
        out["king"] = {"type": "box", "width": r4(.2 * k), "length": r4(.16 * k), "height": r4(.5 * k), "_dz": r4(1.22 * k), "_dy": r4(.22 * k)}
        out["king head"] = {"type": "box", "width": r4(.13 * k), "length": r4(.13 * k), "height": r4(.13 * k), "_dz": r4(1.22 * k), "_dy": r4(.72 * k)}
        out = {k: out[k] for k in ("body", "paws", "wig", "head", "horn r", "horn l", "king", "king head")}
    return out


def place(parts, prefix, pts, add, about=None, both_yaw=math.pi):
    """put the parts of a figure / capital ({suffix: part}, from osiride, hathor_capital, sphinx_lofts) at every [x, y, z,
    yaw] of pts, as instanced parts '<prefix> <suffix>'; a part's '_dx/_dy/_dz' is its offset in the figure's own frame,
    '_both' draws it a second time turned `both_yaw` (a two-faced capital). Returns the part names."""
    names = []
    for i, (suf, p) in enumerate(parts.items()):
        q = {k: v for k, v in p.items() if not k.startswith("_")}
        dx, dy, dz = p.get("_dx", 0.0), p.get("_dy", 0.0), p.get("_dz", 0.0)
        at_ = []
        for x, y, z, yaw in pts:
            for yw in ((yaw, yaw + both_yaw) if p.get("_both") else (yaw,)):
                c, s = math.cos(yw), math.sin(yw)
                at_.append([r4(x + dx * c + dz * s), r4(y + dy), r4(z - dx * s + dz * c), r4(yw)])
        q["at"] = at_
        nm = f"{prefix} {suf}"
        add(nm, q, about if i == 0 else None)
        names.append(nm)
    return names
