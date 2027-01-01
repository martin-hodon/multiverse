# DRAVIDA PARTS (2026-12-22, written for the Kailasa at Ellora; for any Dravidian temple -- Meenakshi's vimana and
# gopurams, the Shore Temple, Brihadishvara, Pattadakal's Virupaksha): the pieces such a temple is made of, each a set of
# INSTANCED parts placed by a list of placements [x, y, z, yaw] (y the foot; at yaw 0 local +z is "out", the way the
# piece faces), so a ring of forty aedicules costs one definition each. Every function takes `add` (Doc.add) and a part
# NAME; the parts it makes are that name and that name + a suffix (listed), so a finish can rule on them.
#   kudu(add, name, places, w, h)      the KUDU (gavaksha, nasi): the horseshoe dormer with its finial point, standing on
#                                      a face; "<name>" the frame, "<name> hollow" the dark recess in it
#   kuta(add, name, places, s, h)      a KUTA: the square aedicule with its kapota (cornice), neck and domed roof (square,
#                                      octagonal or round), the finial pot on top: " cornice", " neck", " roof", " finial"
#   shala(add, name, places, L, d, h)  a SHALA: the oblong aedicule under a barrel roof, a kudu at each gable end, pots
#                                      along the ridge: " cornice", " roof", " gables", " gables hollow", " pots"
#   hara(add, name, cx, y, cz, W, L, s)  a HARA: the parapet round a storey's edge -- kutas on the corners, shalas along
#                                      the sides, the low connecting wall between (names: name + " kutas"/" shalas"/" wall")
#   pilasters(add, name, rect, y, h)   PILASTERS round a block's faces, with their capitals (" capitals")
#   pillar(add, name, places, h, w)    a Deccan / Dravidian PILLAR: square base and shaft with a band, the round cushion
#                                      capital (kumbha), abacus and the cross bracket (potika): " base", " band",
#                                      " cushion", " abacus", " bracket"
#   adhishthana(add, name, cx, y, cz, W, L, h)  the moulded BASE: upana, jagati, the round kumuda, the pattika
#   vimana(add, name, x, y, z, W, talas, ...)   the pyramidal SUPERSTRUCTURE over a shrine's walls: diminishing storeys
#                                      (talas) each ringed by a hara, the griva (neck) with its four nasis, the shikhara
#                                      (octagonal, square or round dome) and the stupi (finial); returns its top and names
#   elephant(add, name, places, S, half=False) / lion(add, name, places, S)   the temple's carved BEASTS: an elephant
#                                      facing local +x, S its shoulder height (`half`: its forequarters only, standing
#                                      out of a wall -- the plinth friezes); a lion seated upright facing +x
# Frame (the engine's yaw, code/js/arch/assemble.js composeAt): local (x, z) -> world (x cos + z sin, -x sin + z cos).
import math
from kit import r4, onion_h

Q = math.pi / 2


def off(p, dx, dy, dz, dyaw=0.0):
    """placement p moved by (dx, dy, dz) in its own frame, turned dyaw more"""
    c, s = math.cos(p[3]), math.sin(p[3])
    return [r4(p[0] + dx * c + dz * s), r4(p[1] + dy), r4(p[2] - dx * s + dz * c), r4(p[3] + dyaw)]


def _put(add, name, d, about=None):
    if about: d["_about"] = about
    add(name, d)
    return name


def kudu_outline(w, h, n=9):
    """the horseshoe's outline, w wide (the circle), h to the tip of its finial point, its foot's middle at the origin:
    [u, v] points for a `sweep` profile"""
    a = w / 2; c = max(a * .85, h - a * 1.45)                       # the circle's centre over the foot
    ang0, ang1 = -math.radians(35), math.pi + math.radians(35)
    pts = [[-a * .72, 0.0], [a * .72, 0.0]]
    for k in range(n + 1):
        t = ang0 + (ang1 - ang0) * k / n
        if abs(t - Q) < (ang1 - ang0) / n * .6:                     # (the finial: the arc's crown drawn up to a point)
            pts.append([0.0, h]); continue
        pts.append([a * math.cos(t), c + a * math.sin(t)])
    return [[r4(u), r4(v)] for u, v in pts]


def kudu(add, name, places, w, h, t=.25, hollow=True, about=None):
    """KUDUS at `places` (their foot's middle on a face, local +z out of it): the horseshoe frame t thick standing out
    of the face, and (hollow) its dark recess -- a smaller horseshoe a hair proud of it, for the finish to shade"""
    _put(add, name, {"type": "sweep", "profile": kudu_outline(w, h), "path": [[0, 0, -.05], [0, 0, r4(t)]], "step": 1.0, "at": places}, about)
    if hollow:
        add(name + " hollow", {"type": "sweep", "profile": kudu_outline(w * .62, h * .6), "path": [[0, 0, r4(t)], [0, 0, r4(t + .03)]], "step": 1.0,
                               "at": [off(p, 0, h * .16, 0) for p in places]})
    return [name] + ([name + " hollow"] if hollow else [])


def kuta(add, name, places, s, h, roof="square", finial=True, about=None):
    """KUTAS at `places` (the foot's middle): a body s square and h tall, its kapota, the neck and the domed roof --
    `roof` "square" | "octagon" | "round" -- and the pot on top. Returns (top over the foot, names)"""
    _put(add, name, {"type": "box", "width": r4(s), "length": r4(s), "height": r4(h), "at": places}, about)
    kc = .14 * s
    add(name + " cornice", {"type": "box", "width": r4(s * 1.22), "length": r4(s * 1.22), "height": r4(kc), "at": [off(p, 0, h, 0) for p in places]})
    nh = .16 * s
    add(name + " neck", {"type": "box", "width": r4(s * .82), "length": r4(s * .82), "height": r4(nh), "at": [off(p, 0, h + kc, 0) for p in places]})
    y = h + kc + nh
    sides, turn = {"square": (4, Q / 2), "octagon": (8, math.pi / 8), "round": (12, 0.0)}[roof]
    R = s * .55 / math.cos(math.pi / sides)                            # (faces .55 s out: the dome overhangs the neck)
    rise = .78
    add(name + " roof", {"type": "dome", "radius": r4(R), "thickness": 0, "sides": sides, "head": {"profile": "semicircular"}, "stretch": [1, rise, 1],
                         "at": [off(p, 0, y, 0, turn) for p in places]})
    y += R * rise
    names = [name, name + " cornice", name + " neck", name + " roof"]
    if finial:
        fh = .32 * s
        add(name + " finial", {"type": "column", "radius": r4(.09 * s), "height": r4(fh), "sides": 8, "taper": .25,
                               "at": [off(p, 0, y - .06 * s, 0) for p in places]})
        names.append(name + " finial"); y += fh - .06 * s
    return y, names


def shala(add, name, places, L, d, h, pots=3, hollow=True, about=None):
    """SHALAS at `places` (the foot's middle; their length along local x, local +z out): a body L by d, h tall, the
    kapota, the barrel roof (a half loft) with a kudu on each gable end and `pots` finials on its ridge. Returns (top, names)"""
    _put(add, name, {"type": "box", "width": r4(L), "length": r4(d), "height": r4(h), "at": places}, about)
    kc = .14 * d
    add(name + " cornice", {"type": "box", "width": r4(L + .2 * d), "length": r4(d * 1.2), "height": r4(kc), "at": [off(p, 0, h, 0) for p in places]})
    y = h + kc
    rr, rh = d * .52, d * .62
    add(name + " roof", {"type": "loft", "axis": "x", "sides": 10, "half": True, "at": [off(p, 0, y, 0) for p in places],
                         "sections": [{"s": r4(-L / 2), "u": 0, "v": 0, "a": r4(rr), "b": r4(rh)}, {"s": r4(L / 2), "u": 0, "v": 0, "a": r4(rr), "b": r4(rh)}]})
    names = [name, name + " cornice", name + " roof"]
    names += kudu(add, name + " gables", [off(p, sx * (L / 2 - .05), y - .1 * d, 0, sx * Q) for p in places for sx in (-1, 1)], d * 1.05, rh + .32 * d, t=.12 * d, hollow=hollow)
    if pots:
        ph = .3 * d
        add(name + " pots", {"type": "column", "radius": r4(.1 * d), "height": r4(ph), "sides": 8, "taper": .3,
                             "at": [off(p, -L / 2 + L * (i + .5) / pots, y + rh - .05 * d, 0) for p in places for i in range(pots)]})
        names.append(name + " pots")
    return y + rh + (.25 * d if pots else 0), names


def ring_places(cx, cz, W, L, inset, yaw=0.0):
    """the corners and the four sides' frames of a W x L rectangle round (cx, cz), `inset` in from its edges: (corners,
    sides) -- sides as (middle placement facing out, the side's length)"""
    c, s = math.cos(yaw), math.sin(yaw)
    pl = lambda lx, lz, dy: [r4(cx + lx * c + lz * s), 0, r4(cz - lx * s + lz * c), r4(yaw + dy)]
    a, b = W / 2 - inset, L / 2 - inset
    corners = [pl(sx * a, sz * b, 0) for sx in (-1, 1) for sz in (-1, 1)]
    sides = [(pl(0, b, 0), 2 * a), (pl(0, -b, math.pi), 2 * a), (pl(a, 0, Q), 2 * b), (pl(-a, 0, -Q), 2 * b)]
    return corners, sides


def hara(add, name, cx, y, cz, W, L, s, h=None, yaw=0.0, kuta_roof="square", wall=True, pots=1, hollow=False, about=None):
    """a HARA round the edge of a W x L storey top at height y: a kuta s square on each corner, shalas (1.9 s long) along
    each side -- as many as fit, a gap of at least s between -- and the low wall (.45 h) that links them; the aedicules'
    bodies h tall (default .8 s). Returns (top over y, names)"""
    h = h or .8 * s
    corners, sides = ring_places(cx, cz, W, L, s / 2, yaw)
    lift = lambda p: [p[0], r4(p[1] + y), p[2], p[3]]
    top, names = kuta(add, name + " kutas", [lift(p) for p in corners], s, h, roof=kuta_roof, about=about)
    sl, sd = 1.9 * s, s * .8
    sp = []
    for mid, length in sides:
        free = length - 2 * s
        n = max(0, int((free + s) // (sl + s)))
        for i in range(n):
            u = -((n - 1) * (sl + s)) / 2 + i * (sl + s)
            sp.append(lift(off(mid, u, 0, -(s - sd) / 2)))
    if sp:
        _, sn = shala(add, name + " shalas", sp, sl, sd, h * .92, pots=pots, hollow=hollow)
        names += sn
    if wall:
        wp = []
        for mid, length in sides:
            wp.append((lift(off(mid, 0, 0, -s * .2)), length))
        by = {}
        for p, length in wp: by.setdefault(r4(length), []).append(p)
        for i, (length, ps) in enumerate(sorted(by.items())):
            nm = name + " wall" + ("" if i == 0 else f" {i + 1}")
            add(nm, {"type": "box", "width": length, "length": r4(s * .5), "height": r4(h * .45), "at": ps}); names.append(nm)
    return top, names


def pilasters(add, name, cx, cz, W, L, y, h, every=2.4, pw=.55, out=.16, yaw=0.0, skip=None, about=None):
    """PILASTERS round a W x L block (its middle cx, cz) from y, h tall, about `every` apart along each face (one at
    each corner's either side), and their capitals; skip(side, u) True leaves one out (a doorway). Returns names."""
    corners, sides = ring_places(cx, cz, W, L, 0.0, yaw)
    ps = []
    for k, (mid, length) in enumerate(sides):
        n = max(2, int(round(length / every)) + 1)
        for i in range(n):
            u = -length / 2 + pw / 2 + (length - pw) * i / (n - 1)
            if skip and skip(k, u): continue
            ps.append(off([mid[0], r4(y), mid[2], mid[3]], u, 0, out / 2 - .02))
    _put(add, name, {"type": "box", "width": r4(pw), "length": r4(out + .04), "height": r4(h), "at": ps}, about)
    add(name + " capitals", {"type": "box", "width": r4(pw * 1.35), "length": r4(out + .14), "height": r4(min(.35, h * .08)),
                             "at": [off(p, 0, h - min(.35, h * .08), .05) for p in ps]})
    return [name, name + " capitals"]


def pillar(add, name, places, h, w=1.0, lite=False, octagonal=False, about=None):
    """PILLARS at `places` (the foot's middle), h to the bracket's top, w square: the square base, the square shaft with a band
    at two fifths, the round cushion capital (kumbha) under its square abacus, the cross bracket (potika); `octagonal`: the
    shaft square to the band, octagonal above it, the bracket doubled crosswise (a mandapa's). Returns names."""
    lift = lambda dy: [off(p, 0, dy, 0) for p in places]
    bh, ch, ah, kh = .16 * h, .11 * h, .05 * h, .07 * h
    sh = h - bh - ch - ah - kh
    _put(add, name + " base", {"type": "box", "width": r4(w * 1.12), "length": r4(w * 1.12), "height": r4(bh), "at": places}, about)
    add(name, {"type": "box", "width": r4(w * .94), "length": r4(w * .94), "height": r4(sh * (.58 if octagonal else 1)), "at": lift(bh)})
    extra = []
    if octagonal:
        add(name + " octagon", {"type": "prism", "plan": {"sides": 8, "radius": r4(w * .47 / math.cos(math.pi / 8))}, "height": r4(sh * .42),
                                "at": [off(p, 0, bh + sh * .58, 0, math.pi / 8) for p in places]})
        extra = [name + " octagon", name + " cross bracket"]
    if lite:                                   # (`lite`: a square cushion, no band -- a long cloister of them)
        add(name + " cushion", {"type": "box", "width": r4(w * 1.2), "length": r4(w * 1.2), "height": r4(ch), "at": lift(bh + sh)})
        add(name + " abacus", {"type": "box", "width": r4(w * 1.08), "length": r4(w * 1.08), "height": r4(ah), "at": lift(bh + sh + ch)})
        add(name + " bracket", {"type": "box", "width": r4(w * 1.9), "length": r4(w * .9), "height": r4(kh), "at": lift(h - kh)})
        return [name + " base", name, name + " cushion", name + " abacus", name + " bracket"]
    add(name + " band", {"type": "box", "width": r4(w * 1.04), "length": r4(w * 1.04), "height": r4(sh * .22), "at": lift(bh + sh * .36)})
    add(name + " cushion", {"type": "loft", "axis": "y", "sides": 6, "at": lift(bh + sh),
                            "sections": [{"s": 0, "a": r4(w * .4), "b": r4(w * .4)}, {"s": r4(ch * .45), "a": r4(w * .66), "b": r4(w * .66)},
                                         {"s": r4(ch), "a": r4(w * .42), "b": r4(w * .42)}]})
    add(name + " abacus", {"type": "box", "width": r4(w * 1.08), "length": r4(w * 1.08), "height": r4(ah), "at": lift(bh + sh + ch)})
    add(name + " bracket", {"type": "box", "width": r4(w * 1.9), "length": r4(w * .9), "height": r4(kh), "at": lift(h - kh)})
    if octagonal:
        add(name + " cross bracket", {"type": "box", "width": r4(w * .9), "length": r4(w * 1.9), "height": r4(kh), "at": lift(h - kh)})
    return [name + " base", name, name + " band", name + " cushion", name + " abacus", name + " bracket"] + extra


def adhishthana(add, name, cx, y, cz, W, L, h, yaw=0.0, about=None):
    """the moulded BASE of a W x L block from y, h tall: the upana (plinth course), the jagati (a deep band), the round
    kumuda (a torus, as a rounded box), the kantha (a recessed neck) and the pattika (the top band). Returns names."""
    at = [[r4(cx), r4(y), r4(cz), r4(yaw)]]
    parts = [("upana", .14, .5), ("jagati", .26, .3), ("kumuda", .22, .38), ("kantha", .18, 0.0), ("pattika", .2, .25)]
    names, yy = [], 0.0
    for k, (nm, f, o) in enumerate(parts):
        hh = f * h
        if nm == "kumuda":
            add(f"{name} {nm}", {"type": "loft", "axis": "x", "sides": 12, "at": [off(at[0], 0, yy + hh / 2, 0)],
                                  "sections": [{"s": r4(-(W + o) / 2), "a": r4((L + o) / 2), "b": r4(hh / 2), "n": 6},
                                               {"s": r4((W + o) / 2), "a": r4((L + o) / 2), "b": r4(hh / 2), "n": 6}]})
        else:
            d = {"type": "box", "width": r4(W + o), "length": r4(L + o), "height": r4(hh), "at": [off(at[0], 0, yy, 0)]}
            if k == 0 and about: d["_about"] = about
            add(f"{name} {nm}", d)
        names.append(f"{name} {nm}"); yy += hh
    return names


def vimana(add, name, x, y, z, W, talas, griva=None, shikhara="octagon", crown=None, stupi=2.6, kuta_s=None, hara_h=None, hollow=1, about=None):
    """the VIMANA's superstructure from y (the shrine walls' top) over a W square: `talas` a list of (w, h) -- each
    storey's wall w square and h tall, set back inside a HARA standing on the edge of the storey below (its kutas
    kuta_s, default the setback); the GRIVA (neck: (w, h), an octagonal or square drum) with a NASI (big kudu) on each
    cardinal face; the SHIKHARA (`shikhara` "octagon" | "square" | "round": its dome `crown` (R, rise) -- R its faces'
    distance out, default a cap about as wide as the griva, its nasis standing out as gables); the flat lotus and the
    STUPI (the finial pot) `stupi` tall; the lowest `hollow` haras' kudus get their dark hollows. Returns (top, {"walls", "haras", "crown"}: the names)."""
    out = {"walls": [], "haras": [], "crown": []}
    yy, below = y, W
    for k, (w, h) in enumerate(talas):
        s = kuta_s or max(.9, (below - w) / 2 * .95)
        top, hn = hara(add, f"{name} hara {k + 1}", x, yy, z, below, below, s, h=hara_h and hara_h[k], hollow=k < hollow, about=about if k == 0 else None)
        out["haras"] += hn
        add(f"{name} tala {k + 1}", {"type": "box", "width": r4(w), "length": r4(w), "height": r4(h), "at": [[r4(x), r4(yy), r4(z), 0]]})
        add(f"{name} tala {k + 1} kapota", {"type": "box", "width": r4(w + .6), "length": r4(w + .6), "height": r4(min(.5, h * .14)),
                                             "at": [[r4(x), r4(yy + h), r4(z), 0]]})
        out["walls"] += [f"{name} tala {k + 1}", f"{name} tala {k + 1} kapota"]
        yy += h + min(.5, h * .14); below = w + .6
    gw, gh = griva or (below * .62, below * .2)
    sides = 8 if shikhara == "octagon" else 4 if shikhara == "square" else 16
    turn = math.pi / 8 if sides == 8 else Q / 2 if sides == 4 else 0.0
    # the platform the griva stands on: the top storey's roof, with a small hara of kutas only (the corners)
    add(f"{name} griva", {"type": "prism", "plan": {"sides": sides, "radius": r4(gw / 2 / math.cos(math.pi / sides))}, "height": r4(gh),
                          "at": [[r4(x), r4(yy), r4(z), r4(turn)]]})
    out["crown"].append(f"{name} griva")
    R, rise = crown or (gw * .56, 1.1)                      # (about as wide as the griva: a cap, not a bulb overhanging it)
    Rv = R / math.cos(math.pi / sides)
    yd = yy + gh
    add(f"{name} shikhara", {"type": "dome", "radius": r4(Rv), "thickness": 0, "sides": sides, "head": {"profile": "semicircular"},
                             "stretch": [1, r4(rise), 1], "at": [[r4(x), r4(yd), r4(z), r4(turn)]]},
        about="the SHIKHARA, the domed crown of the Dravidian vimana")
    add(f"{name} shikhara rim", {"type": "prism", "plan": {"sides": sides, "radius": r4((R + .15) / math.cos(math.pi / sides))}, "height": .35,
                                 "at": [[r4(x), r4(yd - .2), r4(z), r4(turn)]]})
    out["crown"] += [f"{name} shikhara", f"{name} shikhara rim"]
    # the four NASIS: big kudus standing out of the shikhara's cardinal faces as gables, their feet on the rim
    nw, nh = R * .85, Rv * rise * .8
    out["crown"] += kudu(add, f"{name} nasis", [[r4(x + R * .8 * math.sin(a)), r4(yd - .1), r4(z + R * .8 * math.cos(a)), r4(a)] for a in (0, Q, math.pi, -Q)],
                         nw, nh, t=.65)
    yt = yd + Rv * rise
    # the flat LOTUS (padma) the stupi stands on, then the STUPI: a pot, its neck, its point
    add(f"{name} padma", {"type": "column", "radius": r4(R * .4), "height": .32, "sides": 12, "at": [[r4(x), r4(yt - .12), r4(z), 0]]})
    yt += .2
    add(f"{name} stupi", {"type": "loft", "axis": "y", "sides": 12, "at": [[r4(x), r4(yt), r4(z), 0]],
                          "sections": [{"s": 0, "a": r4(R * .18), "b": r4(R * .18)}, {"s": r4(stupi * .22), "a": r4(R * .27), "b": r4(R * .27)},
                                       {"s": r4(stupi * .45), "a": r4(R * .13), "b": r4(R * .13)}, {"s": r4(stupi * .58), "a": r4(R * .17), "b": r4(R * .17)},
                                       {"s": r4(stupi), "a": .03, "b": .03}]})
    out["crown"] += [f"{name} padma", f"{name} stupi"]
    return yt + stupi, out


def elephant(add, name, places, S, half=False, tusks=True, lite=False, about=None):
    """ELEPHANTS at `places` (between the feet, facing local +x), S the shoulder's height: legs, the body (`half`: its
    forequarters only, from .35 S behind the shoulder -- set the placement at the wall's face; carved out of the wall,
    its body marked `cantilever`), the head with its domed
    brow, the ears spread, the trunk hanging to the ground and curling forward, the tusks; `lite`: fewer sides (a frieze
    of forty). Returns names."""
    k = S / 2.0
    sd, sm = (8, 1) if lite else (12, 2)
    sec = lambda s, v, a, b, n=2.0: {"s": r4(s * k), "v": r4(v * k), "a": r4(a * k), "b": r4(b * k), "n": n}
    names = []
    def put(nm, d, ab=None):
        _put(add, f"{name} {nm}", d, ab); names.append(f"{name} {nm}")
    legs = [off(p, lx * k, 0, lz * k) for p in places for lx, lz in ((.55, .33), (.55, -.33)) + (() if half else ((-.85, .34), (-.85, -.34)))]
    put("legs", {"type": "column", "radius": r4(.2 * k), "height": r4(1.12 * k), "sides": 6 if lite else 8, "taper": 1.0 if half else 1.08, "at": legs}, about)
    if half:                                   # (the rock left between the legs and back to the wall: a relief, not posts)
        put("webs", {"type": "box", "width": r4(.6 * k), "length": r4(.46 * k), "height": r4(1.05 * k), "at": [off(p, .05 * k, 0, 0) for p in places]})
    if not lite: put("feet", {"type": "column", "radius": r4(.24 * k), "height": r4(.14 * k), "sides": 8, "at": legs})
    body = ([sec(-.4, 1.5, .6, .6)] if half else [sec(-1.25, 1.45, .3, .42), sec(-1.02, 1.5, .6, .62), sec(-.3, 1.53, .66, .64)]) + \
        [sec(.35, 1.55, .63, .62), sec(.7, 1.56, .5, .54)]
    put("bodies", {"type": "loft", "axis": "x", "sides": sd, "smooth": sm, "at": places, "sections": body, **({"cantilever": 1.2} if half else {})})
    tr = [(0, 1.56, .09), (.12, 1.46, .09), (.6, 1.37, .13), (1.1, 1.33, .19), (1.5, 1.26, .25)]
    if lite: tr = [(0, 1.5, .12), (.14, 1.42, .12), (.7, 1.38, .16), (1.5, 1.28, .27)]   # (a frieze's: thicker, upright, read from the court)
    put("trunks", {"type": "loft", "axis": "y", "sides": 6 if lite else 8, "smooth": sm, "at": places,
                   "sections": [{"s": r4(y_ * k), "u": r4(u * k), "v": 0, "a": r4(a * k), "b": r4(a * k)} for y_, u, a in tr]})
    put("heads", {"type": "loft", "axis": "x", "sides": 6 if lite else sd, "smooth": sm, "at": places,
                  "sections": [sec(.6, 1.75, .42, .5), sec(.95, 1.86, .45, .52), sec(1.18, 1.72, .38, .46), sec(1.33, 1.5, .25, .32)]})
    # the ears: flat flaps hung from the head's sides -- spread flat to the front in a frieze (`half`), swept back on a beast in the round
    r = .25 if half else .75
    ears = [off(p, .7 * k, 1.05 * k, sz * .36 * k, -r if sz > 0 else math.pi + r) for p in places for sz in (-1, 1)]
    es = [(0, .14), (.45, .36), (.85, .34), (1.1, .12)] if not lite else [(0, .3), (1.0, .3)]
    put("ears", {"type": "loft", "axis": "y", "sides": 4 if lite else 8, "at": ears,
                 "sections": [{"s": r4(y_ * k), "u": 0, "v": r4(w * k), "a": r4(.05 * k), "b": r4(w * k), **({"n": 3} if lite else {})} for y_, w in es]})
    if tusks and not lite:
        put("tusks", {"type": "loft", "axis": "x", "sides": 6, "at": [off(p, 1.22 * k, 1.42 * k, sz * .17 * k) for p in places for sz in (-1, 1)],
                      "sections": [{"s": 0, "v": 0, "a": r4(.065 * k), "b": r4(.065 * k)}, {"s": r4(.3 * k), "v": r4(-.06 * k), "a": r4(.05 * k), "b": r4(.05 * k)},
                                   {"s": r4(.5 * k), "v": r4(.04 * k), "a": .02, "b": .02}]})
    return names


def lion(add, name, places, S, lite=False, about=None):
    """LIONS (vyalas) seated upright at `places`, facing local +x, S tall to the crown of the head: haunches, chest,
    forelegs, the maned head, the open muzzle (`lite`: fewer sides, for a frieze). Returns names."""
    k = S / 2.0
    sd, sm = (6, 1) if lite else (10, 2)
    names = []
    def put(nm, d, ab=None):
        _put(add, f"{name} {nm}", d, ab); names.append(f"{name} {nm}")
    put("haunches", {"type": "loft", "axis": "x", "sides": sd, "at": places,
                     "sections": ([] if lite else [{"s": r4(-.55 * k), "v": r4(.35 * k), "a": r4(.2 * k), "b": r4(.25 * k)}]) + [{"s": r4(-.3 * k), "v": r4(.45 * k), "a": r4(.42 * k), "b": r4(.45 * k)},
                                  {"s": r4(.1 * k), "v": r4(.45 * k), "a": r4(.36 * k), "b": r4(.42 * k)}]}, about)
    if not lite: put("chests", {"type": "loft", "axis": "y", "sides": sd, "smooth": sm, "at": places,
                   "sections": [{"s": r4(.5 * k), "u": r4(.05 * k), "a": r4(.32 * k), "b": r4(.3 * k)}, {"s": r4(1.0 * k), "u": r4(.16 * k), "a": r4(.34 * k), "b": r4(.3 * k)},
                                {"s": r4(1.38 * k), "u": r4(.2 * k), "a": r4(.3 * k), "b": r4(.28 * k)}]})
    put("forelegs", {"type": "column", "radius": r4(.1 * k), "height": r4(1.0 * k), "sides": 4 if lite else 6, "at": [off(p, .42 * k, 0, sz * .2 * k) for p in places for sz in (-1, 1)]})
    put("manes", {"type": "loft", "axis": "x", "sides": sd, "smooth": sm, "at": places,
                  "sections": [{"s": r4(-.05 * k), "v": r4(1.55 * k), "a": r4(.36 * k), "b": r4(.4 * k)}, {"s": r4(.3 * k), "v": r4(1.6 * k), "a": r4(.42 * k), "b": r4(.42 * k)},
                               {"s": r4(.5 * k), "v": r4(1.6 * k), "a": r4(.3 * k), "b": r4(.32 * k)}]})
    if not lite: put("muzzles", {"type": "loft", "axis": "x", "sides": sd, "at": places,
                    "sections": [{"s": r4(.45 * k), "v": r4(1.5 * k), "a": r4(.2 * k), "b": r4(.2 * k)}, {"s": r4(.75 * k), "v": r4(1.45 * k), "a": r4(.15 * k), "b": r4(.14 * k)}]})
    return names


def nandi(add, name, places, L=2.4, about=None):
    """NANDI, Shiva's bull, recumbent at `places` facing local +x, L long: the body lying on folded legs, the hump, the
    head held up with its horns, the dewlap. Returns names."""
    k = L / 2.4
    names = []
    def put(nm, d, ab=None):
        _put(add, f"{name} {nm}", d, ab); names.append(f"{name} {nm}")
    put("body", {"type": "loft", "axis": "x", "sides": 12, "smooth": 2, "at": places,
                 "sections": [{"s": r4(-1.15 * k), "v": r4(.42 * k), "a": r4(.3 * k), "b": r4(.3 * k)}, {"s": r4(-.85 * k), "v": r4(.5 * k), "a": r4(.55 * k), "b": r4(.5 * k)},
                              {"s": r4(.2 * k), "v": r4(.52 * k), "a": r4(.58 * k), "b": r4(.52 * k)}, {"s": r4(.75 * k), "v": r4(.55 * k), "a": r4(.45 * k), "b": r4(.5 * k)},
                              {"s": r4(1.0 * k), "v": r4(.85 * k), "a": r4(.24 * k), "b": r4(.3 * k)}]}, about)
    put("hump", {"type": "loft", "axis": "x", "sides": 10, "at": places,
                 "sections": [{"s": r4(.25 * k), "v": r4(.9 * k), "a": r4(.18 * k), "b": r4(.12 * k)}, {"s": r4(.55 * k), "v": r4(1.05 * k), "a": r4(.24 * k), "b": r4(.2 * k)},
                              {"s": r4(.8 * k), "v": r4(.95 * k), "a": r4(.18 * k), "b": r4(.12 * k)}]})
    put("head", {"type": "loft", "axis": "x", "sides": 10, "smooth": 2, "at": places,
                 "sections": [{"s": r4(.8 * k), "v": r4(1.0 * k), "a": r4(.2 * k), "b": r4(.26 * k)}, {"s": r4(1.15 * k), "v": r4(1.0 * k), "a": r4(.2 * k), "b": r4(.22 * k)},
                              {"s": r4(1.4 * k), "v": r4(.82 * k), "a": r4(.14 * k), "b": r4(.14 * k)}]})
    put("horns", {"type": "column", "radius": r4(.04 * k), "height": r4(.3 * k), "sides": 6, "taper": .5,
                  "at": [off(p, 1.0 * k, 1.12 * k, sz * .12 * k) for p in places for sz in (-1, 1)]})
    put("legs", {"type": "box", "width": r4(.6 * k), "length": r4(.22 * k), "height": r4(.22 * k),
                 "at": [off(p, .95 * k, 0, sz * .25 * k) for p in places for sz in (-1, 1)]})
    return names


# ---- THE GOPURAM (2026-12-22, written for Meenakshi; for any South Indian gateway tower -- Srirangam, Thanjavur's,
# Chidambaram's, Annamalaiyar's). A gopuram is many small things repeated at a few sizes over a dozen towers, so it
# does not add its hara aedicules and stucco figures itself: it puts their SLOTS into a GopuramKit, which the caller
# shares between all its towers and emits once (one instanced part per size and paint), after them.
#   GopuramKit(step)                        collects slots; .emit(add, name) adds the parts: "<name> kutas <s>" (+ " cornice",
#                                           " roof"), "<name> shalas <s>" (+ " roof"), "<name> <kind> <h> <c>"
#                                           (the figures, kind "deity" | "beast", c their paint 1..colours); returns names by group
#   figure_outline(kind, h)                 a figure's SILHOUETTE (a `sweep` profile, its feet's middle at the origin, h tall):
#                                           "deity" -- crowned, arms out; "beast" -- a seated lion/yali in profile
#   gopuram(add, name, F, L0, D0, H, n, kit, ...)   the tower at F = (x, z, yaw): the GRANITE BASE (plinth, two storeys of
#                                           pilastered wall, the string course, the cornice) either side of the GATEWAY PASSAGE
#                                           under its lintel; the brick-and-stucco TOWER of n diminishing storeys (talas), each
#                                           a wall with its central projecting bay (bhadra) and the dark window in it, the
#                                           kapota over it, and on the ledge so left the HARA -- kutas on the corners, shalas
#                                           along the faces -- with the stucco FIGURES standing in every gap; the CROWN: the
#                                           barrel-vaulted shala, its horseshoe gables, the row of KALASHAS on its ridge.
#                                           Local x along its long side (L0), local z through the gateway (D0 deep).
def _mirror(half):
    """a symmetric outline from its right half (bottom to the top, the last point on the axis)"""
    right = [list(p) for p in half]
    left = [[-u, v] for u, v in reversed(half) if abs(u) > 1e-9]
    return right + left


FIGURES = {
    "deity": _mirror([(.17, 0), (.13, .44), (.3, .54), (.16, .72), (.11, .9), (0, 1.0)]),
    "beast": [[-.34, 0], [.36, 0], [.36, .12], [.24, .16], [.26, .52], [.42, .66], [.36, .84], [.16, .92], [-.06, .78], [-.3, .5]],
}


def figure_outline(kind, h):
    return [[r4(u * h), r4(v * h)] for u, v in FIGURES[kind]]


class GopuramKit:
    """the slots of the hara aedicules and the stucco figures of a set of gopurams, by size; emit() adds them as one
    instanced part per size (and paint)"""

    def __init__(self, step=.15, colours=6):
        self.step, self.colours = step, colours
        self.kutas, self.shalas, self.figs = {}, {}, {}
        self.n = 0

    def q(self, v, lo, hi):
        return r4(min(hi, max(lo, round(v / self.step) * self.step)))

    def kuta(self, p, s): self.kutas.setdefault(s, []).append(p)

    def shala(self, p, s): self.shalas.setdefault(s, []).append(p)

    def figure(self, p, h, kind="deity", paint=None):
        c = (self.n * 5 + 2) % self.colours if paint is None else paint % self.colours
        self.n += 1
        self.figs.setdefault((kind, h, c), []).append(p)

    def emit(self, add, name, t=.24, about=None):
        out = {"kutas": [], "kuta roofs": [], "shalas": [], "shala roofs": [], "cornices": [], "figures": [[] for _ in range(self.colours)]}
        first = [about]
        def ab():
            a = first[0]; first[0] = None; return a
        for s, ps in sorted(self.kutas.items()):
            nm = f"{name} kutas {s:g}"
            _put(add, nm, {"type": "box", "width": s, "length": s, "height": r4(.9 * s), "flatRoof": True, "at": ps}, ab())
            add(nm + " cornice", {"type": "box", "width": r4(1.2 * s), "length": r4(1.2 * s), "height": r4(.14 * s), "flatRoof": True, "at": [off(p, 0, .9 * s, 0) for p in ps]})
            add(nm + " roof", {"type": "column", "radius": r4(.62 * s * math.sqrt(2)), "height": r4(.72 * s), "sides": 4, "taper": .12,
                               "at": [off(p, 0, 1.04 * s, 0, Q / 2) for p in ps]})
            out["kutas"].append(nm); out["cornices"].append(nm + " cornice"); out["kuta roofs"].append(nm + " roof")
        for s, ps in sorted(self.shalas.items()):
            nm, L, d = f"{name} shalas {s:g}", r4(2 * s), r4(.8 * s)
            _put(add, nm, {"type": "box", "width": L, "length": d, "height": r4(.94 * s), "flatRoof": True, "at": ps})
            add(nm + " roof", {"type": "loft", "axis": "x", "sides": 6, "half": True, "at": [off(p, 0, .94 * s, 0) for p in ps],
                               "sections": [{"s": r4(-L / 2), "u": 0, "v": 0, "a": r4(d * .5), "b": r4(.55 * s)}, {"s": r4(L / 2), "u": 0, "v": 0, "a": r4(d * .5), "b": r4(.55 * s)}]})
            out["shalas"].append(nm); out["shala roofs"].append(nm + " roof")
        for (kind, h, c), ps in sorted(self.figs.items()):
            nm = f"{name} {kind} {h:g} {c + 1}"
            tt = r4(min(t, .2 * h))
            _put(add, nm, {"type": "sweep", "profile": figure_outline(kind, h), "path": [[0, 0, r4(-tt / 2)], [0, 0, r4(tt / 2)]], "step": 1.0, "at": ps},
                 ab() if not out["kutas"] else None)
            out["figures"][c].append(nm)
        return out


def gopuram(add, name, F, L0, D0, H, n, kit, HB=None, pw=None, kalashas=None, top=(.44, .36), crown=.17, about=None):
    """a GOPURAM (see above) at F = (x, z, yaw), L0 x D0 at its foot, H tall to its kalashas' points, n storeys over the
    granite base (HB tall: default a fifth of H); pw the passage's width; `top`: the top storey's size as fractions of
    L0, D0; `crown`: the crown's share of the tower's height. Returns (top, names by group)."""
    X, Z, yaw = F
    add0 = add                                  # (every block of it a roof to the walk, not a floor: nobody climbs a gopuram)
    add = lambda nm, d, about=None: add0(nm, {**d, "flatRoof": True} if d.get("type") == "box" else d, about)
    O = [r4(X), 0, r4(Z), r4(yaw)]
    P = lambda lx, y, lz, dyaw=0.0: off(O, lx, y, lz, dyaw)
    HB = HB or max(4.0, .2 * H)
    pw = pw or max(2.4, .115 * L0)
    ph = min(HB * .8, pw * 2.5)                 # (the gateway tall and narrow, about 1 : 2.2)
    g = {k: [] for k in ("granite", "pilasters", "walls", "bhadras", "cornices", "windows", "crown", "gables", "hollows", "kalashas", "passage",
                         "koshtas", "koshta figures", "doors")}
    # ---- the granite base, either side of the gateway passage
    bw = (L0 - pw) / 2
    sides = (-1, 1)
    g["granite"].append(_put(add, f"{name} plinth", {"type": "box", "width": r4(bw + .3), "length": r4(D0 + .6), "height": .8,
                                                       "at": [P(sx * (pw / 2 + (bw + .3) / 2), 0, 0) for sx in sides]},
                             about or f"the {name} gopuram: its granite base, the gateway passage through it"))
    g["granite"].append(_put(add, f"{name} base", {"type": "box", "width": r4(bw), "length": r4(D0), "height": r4(HB), "at": [P(sx * (pw / 2 + bw / 2), 0, 0) for sx in sides]}))
    g["granite"].append(_put(add, f"{name} string course", {"type": "box", "width": r4(bw + .2), "length": r4(D0 + .4), "height": .45,
                                                             "at": [P(sx * (pw / 2 + (bw + .2) / 2), HB * .46, 0) for sx in sides]}))
    g["granite"].append(_put(add, f"{name} lintel", {"type": "box", "width": r4(pw), "length": r4(D0), "height": r4(HB - ph), "at": [P(0, ph, 0)]}))
    # the gateway's moulded jambs: two steps standing out of each face either side of the opening, a band over it
    g["passage"].append(_put(add, f"{name} jambs", {"type": "box", "width": .5, "length": .6, "height": r4(ph), "at": [P(sx * (pw / 2 + .25), 0, sz * D0 / 2) for sx in sides for sz in sides]}))
    g["passage"].append(_put(add, f"{name} outer jambs", {"type": "box", "width": .45, "length": .32, "height": r4(ph + .7), "at": [P(sx * (pw / 2 + .72), 0, sz * D0 / 2) for sx in sides for sz in sides]}))
    lw = min(pw / 2 * .95, 2.6)                 # (the wooden doors, two leaves at each end, pinned back against the passage's walls)
    g["doors"].append(_put(add, f"{name} doors", {"type": "box", "width": .14, "length": r4(lw), "height": r4(ph - .15),
                                                 "at": [P(sx * (pw / 2 - .08), 0, sz * (D0 / 2 - .9 - lw / 2)) for sx in sides for sz in sides]}))
    g["passage"].append(_put(add, f"{name} door band", {"type": "box", "width": r4(pw + 1.9), "length": .7, "height": .55, "at": [P(0, ph, sz * D0 / 2) for sz in sides]}))
    g["granite"].append(_put(add, f"{name} base cornice", {"type": "box", "width": r4(L0 + .8), "length": r4(D0 + .8), "height": .7, "at": [P(0, HB, 0)]}))
    g["pilasters"] += pilasters(add, f"{name} pilasters", X, Z, L0, D0, .8, HB - .8, every=2.8, pw=.6, yaw=yaw,
                                skip=lambda k, u: k < 2 and abs(u) < pw / 2 + 1.3)
    # the koshtas: niches between the pilasters of the long faces, in both granite storeys, every other bay
    m = max(2, int(round(L0 / 2.8)) + 1)
    us = [-L0 / 2 + .3 + (L0 - .6) * (i + .5) / (m - 1) for i in range(m - 1)]
    us = [u for i, u in enumerate(us) if i % 2 == 0 and abs(u) > pw / 2 + 1.6]
    nh = min(2.2, HB * .26); nw = min(1.1, nh * .5)
    # (each a shallow recess: a darker back panel between two jambs standing .3 out of the face, a sill, a god of plain
    #  stone standing in it, a small horseshoe pediment over it -- yaw so local +z is out of the face)
    feet = [P(u, yy, sz * D0 / 2, 0 if sz > 0 else math.pi) for u in us for yy in ((HB * .12 + .8, HB * .55 + .3) if HB >= 8 else (HB * .2 + .8,)) for sz in sides]
    if feet:
        g["koshtas"].append(_put(add, f"{name} koshtas", {"type": "box", "width": r4(nw + .1), "length": .12, "height": r4(nh), "at": [off(p, 0, 0, .06) for p in feet]}))
        g["granite"].append(_put(add, f"{name} koshta jambs", {"type": "box", "width": .22, "length": .3, "height": r4(nh), "at": [off(p, sx * (nw / 2 + .16), 0, .15) for p in feet for sx in sides]}))
        g["granite"].append(_put(add, f"{name} koshta sills", {"type": "box", "width": r4(nw + .76), "length": .34, "height": .14, "at": [off(p, 0, -.14, .17) for p in feet]}))
        g["koshta figures"].append(_put(add, f"{name} koshta figures", {"type": "sweep", "profile": figure_outline("deity", r4(nh * .86)), "path": [[0, 0, .12], [0, 0, .26]],
                                                                        "step": 1.0, "at": feet}))
        g["granite"].append(_put(add, f"{name} koshta pediments", {"type": "sweep", "profile": kudu_outline(nw + .5, nh * .42, 5), "path": [[0, 0, 0], [0, 0, .3]],
                                                                    "step": 1.0, "at": [off(p, 0, nh, 0) for p in feet]}))
    # ---- the tower: n storeys diminishing, each wall + bhadra + window + kapota, the hara and figures on the ledge
    y = HB + .7
    Lt, Dt = L0 * top[0], D0 * top[1]
    crownH = (H - y) * crown
    w = [1.05 - .1 * k / max(1, n - 1) for k in range(n)]
    Ht = H - y - crownH
    hs = [Ht * v / sum(w) for v in w]
    dims = []
    for k in range(n):
        f = (k / max(1, n - 1)) ** .62                      # (a concave profile: drawing in fastest at the foot, the top storeys steeper)
        dims.append((L0 * .9 + (Lt - L0 * .9) * f, D0 * .84 + (Dt - D0 * .84) * f))
    ledge = [(L0 + .8, D0 + .8, HB + .7)]                    # (the ledge each storey stands in: the outer edge it leaves, its height)
    for k in range(n):
        Lk, Dk = dims[k]; hk = hs[k]; hw = hk * .84
        bwk = Lk * .26
        add(f"{name} tala {k + 1}", {"type": "box", "width": r4(Lk), "length": r4(Dk), "height": r4(hw), "at": [P(0, y, 0)]},
            about="its storeys (talas), diminishing as they rise: walls of painted stucco, figures in their niches" if k == 0 else None)
        add(f"{name} bhadra {k + 1}", {"type": "box", "width": r4(bwk), "length": r4(Dk + .9), "height": r4(hw), "at": [P(0, y, 0)]})
        g["walls"].append(f"{name} tala {k + 1}"); g["bhadras"].append(f"{name} bhadra {k + 1}")
        ww = min(1.8, bwk * .35)
        add(f"{name} window {k + 1}", {"type": "box", "width": r4(ww), "length": .1, "height": r4(hw * .52), "at": [P(0, y + hw * .2, sz * (Dk / 2 + .45 + .04)) for sz in sides]})
        g["windows"].append(f"{name} window {k + 1}")
        add(f"{name} kapota {k + 1}", {"type": "box", "width": r4(Lk + .9), "length": r4(Dk + 1.2), "height": r4(hk - hw), "at": [P(0, y + hw, 0)]})
        g["cornices"].append(f"{name} kapota {k + 1}")
        # the hara round the ledge at this storey's foot (on the storey below's kapota -- or the base's cornice)
        LL, DL, yl = ledge[-1]
        _hara(kit, P, LL, DL, yl, Lk, Dk, bwk, hk)
        ledge.append((Lk + .9, Dk + 1.2, y + hk))
        y += hk
    # ---- the crown: a body on the top kapota, the barrel vault, the horseshoe gables, the kalashas
    LL, DL, yl = ledge[-1]
    _hara(kit, P, LL, DL, yl, Lt * .98, Dt * .98, 0, hs[-1] * .9, corners_only=True)
    bh = crownH * .2
    add(f"{name} crown body", {"type": "box", "width": r4(Lt), "length": r4(Dt), "height": r4(bh), "at": [P(0, y, 0)]},
        about="the crown: the barrel-vaulted shala over the top storey, its horseshoe gables, the kalashas on its ridge")
    rr, rh = Dt * .55, crownH * .5
    add(f"{name} crown", {"type": "loft", "axis": "x", "sides": 12, "half": True, "at": [P(0, y + bh, 0)],
                          "sections": [{"s": r4(-Lt / 2), "u": 0, "v": 0, "a": r4(rr), "b": r4(rh)}, {"s": r4(Lt / 2), "u": 0, "v": 0, "a": r4(rr), "b": r4(rh)}]})
    g["crown"] += [f"{name} crown body", f"{name} crown"]
    gn = kudu(add, f"{name} gables", [P(sx * (Lt / 2 - .1), y + bh - .2, 0, sx * Q) for sx in sides], Dt * 1.25, rh * 1.6, t=max(.45, Dt * .1))
    g["gables"].append(gn[0]); g["hollows"] += gn[1:]
    kal = kalashas or (11 if n >= 9 else 9 if n >= 7 else 7 if n >= 5 else 5)
    ks = r4(max(.45, min(1.7, Dt / 4.2, .98 * Lt / kal / 1.13)))     # (as big as the ridge holds them side by side)
    yk = y + bh + rh - .08 * ks
    pts = [P(-Lt / 2 + Lt * (i + .5) / kal, yk, 0) for i in range(kal)]
    add(f"{name} kalasha feet", {"type": "column", "radius": r4(.3 * ks), "height": r4(.4 * ks), "sides": 4, "at": [off(p, 0, 0, 0, Q / 2) for p in pts]})
    add(f"{name} kalashas", {"type": "dome", "radius": r4(.42 * ks), "thickness": 0, "sides": 6, "head": {"profile": "onion", "bulge": 1.35, "neck": .5},
                             "at": [off(p, 0, .4 * ks, 0) for p in pts]}, about="the gilded kalashas along the ridge")
    kh = onion_h(.42 * ks, 1.35, .5)
    add(f"{name} kalasha spikes", {"type": "column", "radius": r4(.05 * ks), "height": r4(.7 * ks), "sides": 4, "at": [off(p, .0, .4 * ks + kh - .1 * ks, 0) for p in pts]})
    g["kalashas"] += [f"{name} kalasha feet", f"{name} kalashas", f"{name} kalasha spikes"]
    return yk + .4 * ks + kh + .6 * ks, g


def _hara(kit, P, LL, DL, yl, Lk, Dk, bwk, hk, corners_only=False):
    """the hara on the ledge (LL x DL outer, at yl) round a storey Lk x Dk (its bhadra bwk wide, out .45 on the long
    faces): corner kutas, shalas along the faces, a figure in every gap (kit slots)"""
    s = kit.q(hk * .3, .6, 1.35)
    fh = kit.q(min(hk * .62, s * 1.75), .9, 2.4)
    dep = min(s, (DL - Dk - (.9 if bwk > 0 else 0)) / 2 - .02, (LL - Lk) / 2 - .02)   # (the ledge's depth in front of the bhadra / the short faces)
    if dep < .3: return
    s = min(s, kit.q(dep + .1, .45, 1.35)) if dep < s else s
    for sx in (-1, 1):
        for sz in (-1, 1):
            kit.kuta(P(sx * (LL / 2 - s / 2), yl, sz * (DL / 2 - s / 2), 0), s)
    if corners_only: return
    sl, gap = 2 * s, s * 1.05
    beast = lambda u, end: "beast" if end else "deity"
    for sz in (-1, 1):                           # the long faces (local +-z): a run from each corner to the bhadra
        zz = sz * (DL / 2 - .4 * s)
        yaw = 0.0 if sz > 0 else math.pi
        a, b = LL / 2 - s, max(bwk / 2 + gap * .6, s)  # (|u| from a down to b)
        cnt = max(0, int((a - b - gap) // (sl + gap)))
        for sx in (-1, 1):
            u = a
            for i in range(cnt):
                kit.figure(P(sx * (u - gap / 2), yl, zz, yaw), fh, "beast" if i == 0 else "deity")
                u -= gap
                kit.shala(P(sx * (u - sl / 2), yl, zz, yaw), s)
                u -= sl
            kit.figure(P(sx * max(b, (u + b) / 2), yl, zz, yaw), fh)
        # the bhadra's own shala, bigger, on the ledge before it (if the ledge there is deep enough)
        if bwk > 0:
            kit.shala(P(0, yl, sz * (DL / 2 - .4 * s), yaw), s)
    for sx in (-1, 1):                           # the short faces (local +-x): a shala in the middle, a figure either side
        xx = sx * (LL / 2 - .4 * s)
        yaw = sx * Q
        if DL - 2 * s > sl + 2 * gap:
            kit.shala(P(xx, yl, 0, yaw), s)
            m = max(1, int((DL / 2 - s - sl / 2) // (gap * 1.6)))
            for i in range(m):
                v = sl / 2 + (DL / 2 - s - sl / 2) * (i + .5) / m
                for sz in (-1, 1): kit.figure(P(xx, yl, sz * v, yaw), fh, "beast" if i == m - 1 else "deity")
        else:
            kit.figure(P(xx, yl, 0, yaw), fh)
