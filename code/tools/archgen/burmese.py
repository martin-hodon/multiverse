"""BURMESE (Myanmar) temple architecture, shared (2026-12-22, first for shwedagon.py): the parts a pagoda's precinct is
made of, as functions that add parts to a generator's `add(name, part, about)` and file each part's name under a
material in `mat` (a dict: "gold", "red", "white", "marble", ...) for the finish's rules.

    zedi(add, name, W, H, places, mat)            a gilded ZEDI (bell stupa) on its square plinth: the terraces, the
                                                  octagonal base, the bell, the bands, the inverted alms bowl, the
                                                  lotus petals, the banana bud and its hti -- `W` across the plinth,
                                                  `H` to the tip (the satellite stupas of a platform)
    ZEDI_BODY, body_sections(...)                 the bell-to-bud profile in shares, for a great stupa drawn to its
                                                  own numbers (shwedagon.py) or a small one
    petal_ring(add, name, y, r, h, n, down, ...)  a ring of lotus petals standing on a stupa's surface (kya-hmauk, kya-lan)
    hti(add, name, y, r0, H, tiers, ...)          the HTI: the iron umbrella of diminishing rings on its mast, hung with bells
    pyatthat(add, name, w, H, tiers, places, mat) the PYATTHAT: the tiered spire of square roofs telescoping up over
                                                  ever smaller necks, a gilt gable on every face of every tier, the bell
                                                  (thaya), the spike and its small hti -- over a shrine, a hall, a gate
    tazaung(add, name, frame, rects, y, mat, ...) a TAZAUNG (shrine hall, pavilion) over rectangles in a frame (an L,
                                                  T or cross plan as its arms -- geom.rect_cover of an OSM outline): a
                                                  marble plinth, red posts round it, a ceiling, the TIERED ROOF (a skirt
                                                  round a clerestory and the roof over it) and, if wanted, a pyatthat
                                                  rising through it; a seated Buddha inside
    zaungdan(add, name, a, b, ya, yb, w, mat, ...) a ZAUNGDAN, the covered stairway up a pagoda's hill: straight
                                                  flights with landings from a (low) to b (high), red posts down both
                                                  sides, the side walls (the stalls' backs), a ceiling and a stepped
                                                  run of tiered roofs, a segment a landing; returns the tread height
                                                  along it (so the ground is cut to it)

Frames: x east, z south, y up; a placement [x, y, z, yaw] turns local +x to (cos yaw, -sin yaw) and local +z to
(sin yaw, cos yaw), as the engine does. A box's `at` is its foot's middle; a roof's is its walls' head.
"""
import math

r4 = lambda v: round(v, 4)
Q = math.pi / 2


def to_world(frame, u, v):
    """local (u, v) of a frame (cx, cz, yaw) -> world (x, z)"""
    cx, cz, yaw = frame[0], frame[1], frame[-1]
    c, s = math.cos(yaw), math.sin(yaw)
    return cx + u * c + v * s, cz - u * s + v * c


def _file(mat, key, name):
    if mat is not None: mat.setdefault(key, []).append(name)
    return name


# ---- the zedi ------------------------------------------------------------------------------------------------------
# the body from the bell's foot to the bud's tip, (height share, radius share of the bell's foot): the three rings at
# the bell's foot (baung-yit), the bell (khaung-laung-bon), the band, the inverted alms bowl (thabeik), the moulding,
# the lotus petals turned down (kya-hmauk) and up (kya-lan), the banana bud (hnget-pyaw-bu). Drawn from the usual
# section of a Burmese zedi (the Shwedagon's as photographs show it).
ZEDI_BODY = [(0, 1.0), (.008, 1.0), (.01, .955), (.018, .955), (.02, .91), (.027, .91), (.029, .9),     # the three rings
             (.036, .868), (.05, .858), (.08, .86), (.12, .85), (.17, .82), (.22, .77), (.27, .7), (.31, .62),  # the bell: a flare out of
             (.325, .588), (.337, .566), (.345, .552), (.35, .546),                                             # the rings, a convex shoulder easing
             (.352, .53), (.365, .53),                                                                          # into the band (.368, .49), (.38, .5), (.398, .5), (.401, .47), (.412, .475), (.428, .475),  # the turban band: rings
             (.431, .45), (.442, .455), (.458, .455), (.461, .435), (.473, .44), (.488, .44), (.491, .425),       # narrowing concavely
             (.503, .43), (.518, .43), (.521, .42), (.533, .42),                                                 # (.53 -> .42 R)
             (.536, .44), (.56, .49), (.585, .5), (.605, .47), (.62, .43), (.623, .41),                          # the inverted alms bowl
             (.625, .43), (.64, .405), (.66, .39), (.688, .38), (.69, .40), (.701, .40), (.703, .365), (.715, .335), (.73, .333), (.75, .352), (.764, .38), (.768, .345),  # the petals: down, flaring at the foot; up, flaring at the top
             (.772, .34), (.79, .25), (.81, .18), (.84, .13), (.88, .095), (.93, .07), (.97, .055), (1.0, .045)]  # the bud, concave
# a SMALL zedi's whole body to its tip in few sections (the hti's rings drawn into it): what a ring of sixty-four costs
ZEDI_LITE = [(0, 1.0), (.07, .86), (.2, .82), (.32, .7), (.42, .48), (.5, .52), (.56, .4), (.6, .34), (.75, .24),
             (.84, .12), (.86, .2), (.9, .07), (1.0, .01)]
# where the petal rings stand on it: (height share of the foot, radius share, height share), down then up
ZEDI_PETALS = ((.625, .38, .063), (.703, .323, .063))


def body_sections(H, R, n=2.0, profile=ZEDI_BODY):
    """loft sections for a zedi body `H` from the bell's foot to the bud's tip, `R` the bell's foot radius"""
    return [{"s": r4(s * H), "a": r4(r * R), "b": r4(r * R), "n": n} for s, r in profile]


def petal_ring(add, name, y, r, h, n, down, places, mat=None, sides=64, about=None):
    """`n` lotus petals round a stupa's surface at height y (their foot: the bottom for petals turned up, the top for
    petals turned down), radius `r`, each `h` tall, a pointed leaf standing a little out from the surface; `places`:
    the stupas' centres [x, y, z, yaw] (y added)"""
    w = 2 * math.pi * r / n * 1.02
    if down:
        out = [[-w / 2, 0], [w / 2, 0], [w * .42, -h * .45], [w * .16, -h * .85], [0, -h], [-w * .16, -h * .85], [-w * .42, -h * .45]]
    else:
        out = [[-w / 2, 0], [-w * .42, h * .45], [-w * .16, h * .85], [0, h], [w * .16, h * .85], [w * .42, h * .45], [w / 2, 0]]
    at = []
    for x, y0, z, _ in places:
        for k in range(n):
            a = 2 * math.pi * (k + .5) / n
            # (the screen's plane faces +z: turned to face out along the bearing a)
            rr = r * math.cos(math.pi / sides) + max(.04, h * .06) / 2 - .01     # (on the loft's facets' middles)
            at.append([r4(x + rr * math.sin(a)), r4(y0 + y), r4(z + rr * math.cos(a)), r4(a)])
    add(name, {"type": "screen", "outline": [[r4(p[0]), r4(p[1])] for p in out], "t": r4(max(.04, h * .06)), "at": at},
        about or ("the lotus petals turned down round the stupa (kya-hmauk)" if down else "the lotus petals turned up (kya-lan)"))
    return _file(mat, "gold", name)


def hti(add, name, y, r0, H, places, tiers=7, mat=None, bells=True, about=None):
    """the HTI: a mast `H` tall from y with `tiers` rings diminishing up it (the lowest r0 across), each hung with
    little bells round its rim; `places` the stupas' centres [x, y, z, yaw] (y added). Parts: name + " mast", " rings",
    " bells". Returns the mast's top"""
    names = []
    at0 = lambda dy: [[r4(x), r4(y0 + y + dy), r4(z), 0] for x, y0, z, _ in places]
    add(name + " mast", {"type": "column", "radius": r4(r0 * .22), "height": r4(H), "sides": 12, "taper": .3, "at": at0(0)},
        about or "the HTI: its mast and its rings of gilt iron, diminishing upward, each hung with bells")
    names.append(name + " mast")
    step = H * .72 / tiers
    for i in range(tiers):
        f = 1 - i / tiers
        rr = r0 * (.35 + .65 * f)
        nm = f"{name} ring {i + 1}"
        add(nm, {"type": "loft", "axis": "y", "sides": 16, "at": at0(H * .06 + i * step),
                 "sections": [{"s": 0, "a": r4(rr * .45), "b": r4(rr * .45)}, {"s": r4(step * .55), "a": r4(rr), "b": r4(rr)},
                              {"s": r4(step * .7), "a": r4(rr * .98), "b": r4(rr * .98)}, {"s": r4(step * .78), "a": r4(rr * .3), "b": r4(rr * .3)}]})
        names.append(nm)
        if bells and rr > .9:
            nb = max(8, int(2 * math.pi * rr / .8))
            bat = []
            for x, y0, z, _ in places:
                for k in range(nb):
                    a = 2 * math.pi * (k + .5) / nb
                    # (hung from the ring's underside: at .93 of its radius that is .48 of the way up its flare)
                    bat.append([r4(x + rr * .93 * math.sin(a)), r4(y0 + y + H * .06 + i * step + step * .48 - .2), r4(z + rr * .93 * math.cos(a)), 0])
            add(nm + " bells", {"type": "loft", "axis": "y", "sides": 5, "at": bat,
                                "sections": [{"s": 0, "a": .09, "b": .09}, {"s": .14, "a": .07, "b": .07}, {"s": .2, "a": .02, "b": .02}, {"s": .24, "a": .02, "b": .02}]})
            names.append(nm + " bells")
    for n_ in names: _file(mat, "gold", n_)
    return y + H


def zedi(add, name, W, H, places, mat=None, sides=12, steps=3, petals=False, lite=False, about=None):
    """a gilded ZEDI on its own square plinth: `steps` square terraces (the lowest W across, together a sixth of H), an
    octagonal base, the body (ZEDI_BODY) and a small hti; `places` [x, y, z, yaw] its foot's middle. Parts: name +
    " plinth N", " base", "", " hti" ...; all gold but the plinth's lowest step (white)."""
    hp = H * .16 / steps
    y = 0.0
    for k in range(steps):
        w = W * (1 - .1 * k)
        nm = f"{name} plinth {k + 1}"
        add(nm, {"type": "box", "width": r4(w), "length": r4(w), "height": r4(hp + (.02 if k < steps - 1 else 0)), "flatRoof": True,
                 "at": [[r4(x), r4(y0 + y), r4(z), r4(ya)] for x, y0, z, ya in places]},
            about or "a gilded ZEDI (stupa) on its square terraces" if k == 0 else None)
        _file(mat, "white" if k == 0 and steps > 1 else "gold", nm)
        y += hp
    R = W * .29
    hb = H * .06
    add(name + " base", {"type": "prism", "plan": {"sides": 8, "radius": r4(R * 1.12 / math.cos(math.pi / 8))}, "height": r4(hb + .02), "flatRoof": True,
                         "at": [[r4(x), r4(y0 + y), r4(z), r4(ya + math.pi / 8)] for x, y0, z, ya in places]})
    _file(mat, "gold", name + " base")
    y += hb
    if lite:                                        # (body and hti in one loft, to the tip)
        add(name, {"type": "loft", "axis": "y", "sides": sides, "sections": body_sections(H - y, R, profile=ZEDI_LITE),
                   "at": [[r4(x), r4(y0 + y), r4(z), 0] for x, y0, z, _ in places]})
        _file(mat, "gold", name)
        return H
    Hb = H * .68
    add(name, {"type": "loft", "axis": "y", "sides": sides, "sections": body_sections(Hb, R),
               "at": [[r4(x), r4(y0 + y), r4(z), 0] for x, y0, z, _ in places]})
    _file(mat, "gold", name)
    if petals:
        for k, ((s, rr, hh), dn) in enumerate(zip(ZEDI_PETALS, (True, False))):
            petal_ring(add, f"{name} petals {k + 1}", y + s * Hb + (hh * Hb if dn else 0), rr * R, hh * Hb, 16, dn,
                       [[x, y0, z, 0] for x, y0, z, _ in places], mat, sides=sides)
    yt = y + Hb * .97
    hh = H - yt
    hti(add, name + " hti", yt, R * .1 + .15, hh, [[x, y0, z, 0] for x, y0, z, _ in places], tiers=3 if H < 12 else 5, mat=mat, bells=H > 14)
    return H


# ---- the pyatthat --------------------------------------------------------------------------------------------------
def pyatthat(add, name, w, H, tiers, places, mat=None, pitch=48, gables=True, lite=False, flames=False, about=None):
    """THE PYATTHAT, the tiered spire: `tiers` square roofs (3, 5, 7, 9) telescoping up, each over a neck narrower
    than the one under it (the lowest `w` across), each tier's eaves swept up at the corners and a gilt gable on every
    face; then the bell (thaya), the spike and its hti -- `H` from its foot to the tip. `places` [x, y, z, yaw] its
    foot's middle (the necks stand from there: set it on what carries it, a clerestory or a wall head). Parts: name +
    " neck N", " roof N", " gables N", " spike". Returns its top over the foot."""
    T = H * .64                                       # the tiers' share; the spire the rest
    later = []
    ns = [w * (1 - .62 * i / max(1, tiers - 1)) for i in range(tiers)] + [w * .3]
    ts = [T * n / sum(ns[:tiers]) for n in ns[:tiers]]
    y = 0.0
    tan = math.tan(math.radians(pitch))
    P = lambda dy: [[r4(x), r4(y0 + dy), r4(z), r4(ya)] for x, y0, z, ya in places]
    for i in range(tiers):
        n0, n1 = ns[i], ns[i + 1]
        rise = (n0 - n1) / 2 * tan
        v = max(ts[i] - rise, ts[i] * .3, (n0 / 2 * tan - rise) * 1.04 + .05 if i else 0)   # (tall enough to hide the roof's apex under it)
        nk = f"{name} neck {i + 1}"
        add(nk, {"type": "box", "width": r4(n0), "length": r4(n0), "height": r4(y + v), "at": P(0)},
            about or "the PYATTHAT: its necks, each narrower than the one under it, ..." if i == 0 else None)
        _file(mat, "red" if i == 0 else "gold", nk)
        ov = n0 * .24
        rf = f"{name} roof {i + 1}"
        # (a plain pyramid, its top hidden in the next neck: a curved pent costs a hundred times as much)
        roof = {"type": "roof", "form": "pyramid", "width": r4(n0), "length": r4(n0), "pitch": pitch, "overhang": r4(ov), "at": P(y + v)}
        add(rf, roof, "... its square roofs, one a tier, the eaves swept up at the corners ..." if i == 0 else None)
        _file(mat, "gold", rf)
        if gables and i < 3:                           # (on the lower three tiers: higher up they are too small to read)
            # (a gilt gable on each face, standing on the roof half way out over the eave, its foot let into the roof)
            gw, gh = n0 * .42, n0 * .42 * .9
            d = n0 / 2 + ov * .35
            yg = y + v - ov * .35 * tan * .8 - .12 * n0 / 3
            pts = [[-gw / 2, 0], [gw / 2, 0], [gw * .1, gh * .8], [0, gh], [-gw * .1, gh * .8]]
            gat = []
            for x, y0, z, ya in places:
                for k in range(4):
                    a = ya + k * Q
                    gat.append([r4(x + d * math.sin(a)), r4(y0 + yg), r4(z + d * math.cos(a)), r4(a)])
            gn = f"{name} gables {i + 1}"
            add(gn, {"type": "screen", "outline": [[r4(p[0]), r4(p[1])] for p in pts], "t": r4(max(.06, n0 * .025)), "at": gat},
                "... a gilt gable (its flame-like crest) on every face of every tier ..." if i == 0 else None)
            _file(mat, "gold", gn)
        if flames and i < tiers - 1:
            # (a crest along each hip from the next neck's corner down to the eave's corner, curling up there in a flame:
            #  its foot let into the roof, its inner end into the neck it starts from)
            k2 = math.sqrt(2)
            r_in, r_w, r_out = n1 / 2 * k2 - .12, n0 / 2 * k2, (n0 / 2 + ov) * k2
            sl = tan / k2                                  # (the hip's fall per metre along the diagonal)
            hy = lambda r: (r_w - r) * sl                  # (over the wall head)
            cr, fh = max(.12, n0 * .05), n0 * .3
            pts = [[r_in, hy(r_in) - .1], [r_out, hy(r_out) - .12], [r_out + cr * .6, hy(r_out) + fh * .4], [r_out - cr * .2, hy(r_out) + fh * .75],
                   [r_out + cr, hy(r_out) + fh], [r_out - cr * 1.4, hy(r_out) + fh * .6], [r_out - cr * 1.2, hy(r_out - cr * 1.2) + cr],
                   [r_in, hy(r_in) + cr]]
            fat = [[r4(x), r4(y0 + y + v), r4(z), r4(ya + math.pi / 4 + k * Q - Q)] for x, y0, z, ya in places for k in range(4)]
            fn = f"{name} flames {i + 1}"
            # (sheet metal fixed down the hip: held at its neck, lying on the roof -- `cantilever`; added once the neck
            #  over it stands)
            later.append((fn, {"type": "screen", "outline": [[r4(p[0]), r4(p[1])] for p in pts], "t": r4(max(.06, n0 * .02)), "cantilever": True,
                               "at": fat}, "... a crest down every hip, curling up at the eave's corner in a flame ..." if i == 0 else None))
        y += v + rise
    for fn, part, ab in later:
        add(fn, part, ab); _file(mat, "gold", fn)
    # the bell, the spike, its hti and the bud: one loft from the last roof's top
    Hs = H - y
    rb = ns[tiers] * .55
    prof = [(0, 1.0), (.06, 1.16), (.15, .85), (.19, .62), (.23, .5), (.29, .38), (.5, .22),
            (.62, .14), (.63, .55), (.66, .5), (.68, .1), (.8, .07), (.86, .16), (.9, .12), (.97, .03), (1.0, .01)]
    sp = f"{name} spike"
    if lite: prof = [(0, 1.0), (.1, 1.15), (.25, .45), (.6, .14), (.64, .45), (.7, .08), (1.0, .01)]
    add(sp, {"type": "loft", "axis": "y", "sides": 6, "at": [[r4(x), r4(y0 + y - .05), r4(z), 0] for x, y0, z, _ in places],
             "sections": [{"s": r4(s * (Hs + .05)), "a": r4(r * rb), "b": r4(r * rb)} for s, r in prof]},
        "... and over them the bell (thaya), the spike with its little hti and the bud")
    _file(mat, "gold", sp)
    return H


# ---- the tazaung ---------------------------------------------------------------------------------------------------
def tazaung(add, name, frame, rects, y, mat=None, post_h=4.2, plinth=.3, spire=None, buddha=True, every=3.4, pitch=30,
            about=None, posts_part=None, curved=False, flames=False):
    """A TAZAUNG over `rects` [(u0, v0, u1, v1)] in `frame` (cx, cz, ..., yaw) at floor level y (its plinth's foot):
    a marble plinth `plinth` high under each rectangle, red posts round its edge every ~`every` m `post_h` high, a
    ceiling on them, a clerestory over the middle and the TIERED ROOF -- a skirt from the eaves up to the clerestory
    and a hipped roof over it (gabled along the longer side when the rectangle is long); `spire` (w, H, tiers): a
    pyatthat on the largest rectangle, its necks standing on the clerestory and rising through the roof; `buddha`: a
    seated Buddha on a dais at the back of the largest (its back to the local -v side). Returns the floor's top."""
    cx, cz, yaw = frame[0], frame[1], frame[-1]
    yf = y + plinth
    big = max(rects, key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
    posts = {}
    tags = [f"{name}" if len(rects) == 1 else f"{name} {k + 1}" for k in range(len(rects))]
    for k, (u0, v0, u1, v1) in enumerate(rects):              # (first the plinths and the posts: what the rest stands on)
        rw, rl = u1 - u0, v1 - v0
        X, Z = to_world(frame, (u0 + u1) / 2, (v0 + v1) / 2)
        add(tags[k] + " plinth", {"type": "box", "width": r4(rw + .6), "length": r4(rl + .6), "height": r4(plinth), "walked": True,
                                  "at": [[r4(X), r4(y), r4(Z), r4(yaw)]]},
            about if (k == 0 and about) else None)
        _file(mat, "marble", tags[k] + " plinth")
        nu, nv = max(1, round(rw / every)), max(1, round(rl / every))
        for i in range(nu + 1):
            for j in range(nv + 1):
                if 0 < i < nu and 0 < j < nv: continue
                px, pz = to_world(frame, u0 + .25 + (rw - .5) * i / nu, v0 + .25 + (rl - .5) * j / nv)
                posts.setdefault(r4(post_h), []).append([r4(px), r4(yf), r4(pz), r4(yaw)])
    for k, (h, at) in enumerate(sorted(posts.items())):
        nm = (posts_part or f"{name} posts") + ("" if k == 0 else f" {k + 1}")
        add(nm, {"type": "box", "width": .42, "length": .42, "height": r4(h + .02), "at": at})
        _file(mat, "posts", nm)
    for k, (u0, v0, u1, v1) in enumerate(rects):
        rw, rl = u1 - u0, v1 - v0
        uc, vc = (u0 + u1) / 2, (v0 + v1) / 2
        X, Z = to_world(frame, uc, vc)
        tag = tags[k]
        yc = yf + post_h
        add(tag + " ceiling", {"type": "box", "width": r4(rw), "length": r4(rl), "height": .3, "at": [[r4(X), r4(yc), r4(Z), r4(yaw)]]})
        _file(mat, "red", tag + " ceiling")
        long_u = rw >= rl
        mn = min(rw, rl)
        cw, cl = (max(rw * .5, rw - mn + 1.0), rl * .5) if long_u else (rw * .5, max(rl * .5, rl - mn + 1.0))
        ov = min(1.4, .12 * mn + .5)
        ch = mn / 2 * math.tan(math.radians(pitch)) + .7          # (the skirt's hidden ridge under the clerestory's top, .7 m of it showing)
        add(tag + " clerestory", {"type": "box", "width": r4(cw), "length": r4(cl), "height": r4(ch + .3), "at": [[r4(X), r4(yc + .29), r4(Z), r4(yaw)]]})
        _file(mat, "red", tag + " clerestory")
        add(tag + " skirt", {"type": "roof", "form": "hip", "width": r4(rw), "length": r4(rl), "pitch": pitch, "overhang": r4(ov),
                             "at": [[r4(X), r4(yc + .3), r4(Z), r4(yaw)]]})
        _file(mat, "roof", tag + " skirt")
        ratio = max(rw, rl) / max(.1, min(rw, rl))
        top = {"type": "roof", "form": "gablet" if ratio > 1.5 else "hip", "pitch": pitch + 8, "overhang": r4(ov * .7)}
        if curved: top.update(lo=.6, hi=1.3, upturn=r4(ov * .4), flare=r4(ov * .15))
        if long_u: top.update(width=r4(cl), length=r4(cw), at=[[r4(X), r4(yc + .3 + ch), r4(Z), r4(yaw + Q)]])
        else: top.update(width=r4(cw), length=r4(cl), at=[[r4(X), r4(yc + .3 + ch), r4(Z), r4(yaw)]])
        if ratio > 1.5: top["hipH"] = .5
        add(tag + " roof", top)
        _file(mat, "gold", tag + " roof")
        if spire and (u0, v0, u1, v1) == big:
            sw, sH, st = spire
            sw = min(sw, cw * .9, cl * .9)
            pyatthat(add, tag + " pyatthat", sw, sH, st, [[r4(X), r4(yc + .3 + ch - .05), r4(Z), r4(yaw)]], mat, flames=flames)
        if buddha and (u0, v0, u1, v1) == big and rw >= 4 and rl >= 4:
            s = min(2.6, .32 * min(rw, rl), post_h * .55)
            dx, dz = to_world(frame, uc, v0 + 1.0 + s * .35)
            add(tag + " dais", {"type": "box", "width": r4(min(rw - 1, s * 1.4)), "length": r4(s * .9), "height": .6, "at": [[r4(dx), r4(yf), r4(dz), r4(yaw)]]})
            _file(mat, "gold", tag + " dais")
            add(tag + " buddha", {"type": "component", "use": "components/seated-buddha", "params": {"S": r4(s)},
                                  "at": [[r4(dx), r4(yf + .6), r4(dz), r4(yaw)]]})
            _file(mat, "buddha", tag + " buddha")
    return yf


# ---- the covered stairway ------------------------------------------------------------------------------------------
def zaungdan(add, name, a, b, ya, yb, w, mat=None, seg=12.0, rise=.16, run=.36, head=3.3, side=.3, about=None):
    """A ZAUNGDAN: the covered stairway from a (its foot, at ya) straight up to b (its head, at yb), `w` wide between its
    walls: `seg`-long segments, each a flight and its landing (the drop shared evenly), red posts down both sides on
    the treads' edges, the side walls behind them, a ceiling `head` m over each segment's landing, a clerestory and
    the tiered roof over it -- a skirt and a gabled roof along the stair -- each segment's a step lower than the one
    above. Returns stair_y(x, z) -> the treads' height there (None off the stair) and the segments' list."""
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    N = max(1, round(L / seg)); sl = L / N
    ntot = max(N, round((yb - ya) / rise)); r_ = (yb - ya) / ntot
    ns = [ntot // N + (1 if k < ntot % N else 0) for k in range(N)]
    if max(ns) * run > sl - 1.0: raise ValueError(f"{name}: {max(ns)} steps of {run} m in a {sl:.1f} m segment")
    yaw_s = math.atan2(d[0], d[1])                    # (local +z along the stair, up it)
    nx, nz = d[1], -d[0]                              # (the stair's left, looking up it)
    fl, segs = {}, []
    y = ya
    for k, n in enumerate(ns):
        s0 = k * sl
        foot = (a[0] + d[0] * s0, a[1] + d[1] * s0)
        # (the flight in the segment's middle: a landing below it and above it)
        lo = (sl - n * run) / 2
        f0 = (foot[0] + d[0] * lo, foot[1] + d[1] * lo)
        fx = f0[0] + w / 2 * math.sin(math.atan2(-d[1], d[0])); fz = f0[1] + w / 2 * math.cos(math.atan2(-d[1], d[0]))
        fl.setdefault(n, []).append([r4(fx), r4(y), r4(fz), r4(math.atan2(-d[1], d[0]))])
        segs.append((s0, y, lo, n, y + n * r_))
        y += n * r_
    for k, (n, at) in enumerate(sorted(fl.items())):
        nm = f"{name} flight" + ("" if k == 0 else f" {k + 1}")
        add(nm, {"type": "flight", "steps": n, "run": run, "top": r4(n * r_), "width": r4(w), "landing": 0, "railing": False, "at": at},
            about or "the ZAUNGDAN, the covered stairway: its flights, each between landings" if k == 0 else None)
        _file(mat, "marble", nm)
    # the landings: a slab under each segment's lower and upper landing (y the treads)
    lands = {}
    for k, (s0, y0, lo, n, y1) in enumerate(segs):
        for (sa, sb, yy) in ((s0, s0 + lo, y0), (s0 + lo + n * run, s0 + sl, y1)):
            if sb - sa < .05: continue
            m = (sa + sb) / 2
            lands.setdefault(r4(sb - sa + .02), []).append([r4(a[0] + d[0] * m), r4(yy - .4), r4(a[1] + d[1] * m), r4(yaw_s)])
    for k, (ln, at) in enumerate(sorted(lands.items())):
        nm = f"{name} landing" + ("" if k == 0 else f" {k + 1}")
        add(nm, {"type": "box", "width": r4(w), "length": ln, "height": .4, "walked": True, "at": at})
        _file(mat, "marble", nm)
    # posts, walls, ceiling, roofs: a segment's posts from its lower landing to its ceiling
    hmax = max(n for n in ns) * r_
    ph = hmax + head
    posts, walls, ceil, cler, skirt, roof = [], [], [], [], [], []
    np_ = max(2, round(sl / 3.6))
    W2 = w + 2 * side
    cw = w * .6; ov = 1.0; sp = 24
    ch = W2 / 2 * math.tan(math.radians(sp)) + .8           # (the skirt's ridge hidden in the clerestory, .8 m of it showing)
    for k, (s0, y0, lo, n, y1) in enumerate(segs):
        yc = y1 + head
        for i in range(np_):
            s = s0 + (i + .5) * sl / np_
            for sd in (-1, 1):
                q = w / 2 - .3
                posts.append([r4(a[0] + d[0] * s + sd * nx * q), r4(yc - ph - .3), r4(a[1] + d[1] * s + sd * nz * q), r4(yaw_s)])
        m = s0 + sl / 2
        X, Z = a[0] + d[0] * m, a[1] + d[1] * m
        for sd in (-1, 1):
            q = w / 2 + side / 2
            walls.append([r4(X + sd * nx * q), r4(yc - ph - .3), r4(Z + sd * nz * q), r4(yaw_s)])
        X, Z = X + nx * .07, Z + nz * .07                 # (the roofs' middle a hair off the stair's: no ridge or diagonal over its axis)
        ceil.append([r4(X), r4(yc), r4(Z), r4(yaw_s)])
        cler.append([r4(X), r4(yc + .29), r4(Z), r4(yaw_s)])
        skirt.append([r4(X), r4(yc + .3), r4(Z), r4(yaw_s)])
        roof.append([r4(X), r4(yc + .3 + ch), r4(Z), r4(yaw_s)])
    add(name + " posts", {"type": "box", "width": .45, "length": .45, "height": r4(ph + .3), "at": posts}, "its red posts, gilt at the head, down both sides")
    _file(mat, "posts", name + " posts")
    add(name + " walls", {"type": "box", "width": side, "length": r4(sl + .02), "height": r4(ph - 1.0), "at": walls}, "the side walls: the stalls' backs")
    _file(mat, "white", name + " walls")
    add(name + " ceiling", {"type": "box", "width": r4(W2), "length": r4(sl + .02), "height": .3, "at": ceil}, "the ceiling over each landing's segment, a step lower than the one above")
    _file(mat, "red", name + " ceiling")
    add(name + " clerestory", {"type": "box", "width": r4(cw), "length": r4(sl + .02), "height": r4(ch + .3), "at": cler})
    _file(mat, "red", name + " clerestory")
    add(name + " skirt", {"type": "roof", "form": "gable", "width": r4(W2), "length": r4(sl), "pitch": sp, "overhang": ov,
                          "at": skirt}, "the tiered roof: the skirt from its eaves up to the clerestory ...")
    _file(mat, "roof", name + " skirt")
    add(name + " roof", {"type": "roof", "form": "gable", "width": r4(cw), "length": r4(sl), "pitch": 38, "overhang": .6, "at": roof},
        "... and the gabled roof over that, gilt")
    _file(mat, "gold", name + " roof")

    def stair_y(x, z):
        s = (x - a[0]) * d[0] + (z - a[1]) * d[1]
        if s < 0 or s > L: return None
        k = min(N - 1, int(s // sl)); s0, y0, lo, n, y1 = segs[k]
        t = s - s0
        if t <= lo: return y0
        if t >= lo + n * run: return y1
        return y0 + math.ceil((t - lo) / run - 1e-9) * r_
    return stair_y, segs, d, (nx, nz), yaw_s, L


def flames(w, h, t, teeth=9):
    """(2027-01-01, htilominlo.py, angkor_gate.py) the FLAMING GABLE as a meshkit.Mesh: the gable over an arch w wide, its feet at the origin's height, its tip h up: an arched band, tongues of fire along its back, its back at z 0"""
    from meshkit import Mesh
    M = Mesh(); n = 2 * teeth; IN = lambda a: (w / 2 * math.cos(a), w * .55 * math.sin(a) ** .9)
    R = []
    for i in range(n + 1):
        a = math.pi * i / n; x, y = IN(a); f = math.sin(a); o = .28 + (.55 if i % 2 else .18) * (.5 + .5 * f) + (h - w * .55 - .9) * max(0, 1 - abs(a - math.pi / 2) / .18)
        R.append([(x, y, -.1), (x + o * math.cos(a) * .8, y + o * (.35 + .65 * f), -.1), (x + o * math.cos(a) * .8, y + o * (.35 + .65 * f), t), (x, y, t)])
    M.rings(R)
    band_ = [[(x * k, y * k, z) for k, z in ((.9, -.1), (1.06, -.1), (1.06, t + .12), (.9, t + .12))] for x, y in (IN(math.pi * i / n) for i in range(n + 1))]
    return M.rings(band_)
