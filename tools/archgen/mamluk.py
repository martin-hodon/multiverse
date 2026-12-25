"""MAMLUK PIECES shared by the generators (2026-12-22, written for sultan_hasan.py; for Cairo's Mamluk mosques, madrasas
and tombs -- Qalawun, Barquq, Qaytbay, al-Muayyad, the Citadel's an-Nasir Muhammad, the Bahri and Burji minarets).
All of it is the engine's own parts (`box`, `prism`, `column`, `ring`, `dome`, `sweep`), set out ALONG A FACE: a run
is (a, b) on the face's line in plan, walked so the face looks to its LEFT -- out along (-dz, dx), the side a `wall`
placed by geom.wall_line faces (local +z).

  ALONG A FACE
    run_frame(a, b)                     (L, middle, yaw, out-normal) of a run: a box at the middle with that yaw lies along it
    on_run(a, b, u, v, y)               the placement [x, y, z, yaw] u along the run from its middle, v out from the face
    stalactite_cornice(add, name, runs, y, ...)   the deep MUQARNAS CORNICE: tiers of corbel strips each standing further
                                        out, rows of hanging cells under every tier's lip, the cells of one tier half a
                                        cell off the next's (the honeycomb) -> part names
    fleur_cresting(add, name, runs, y, ...)       the FLEUR-DE-LIS CRESTING (the Mamluk merlon: a three-lobed leaf on a
                                        block), one flat sweep per merlon, instanced -> part name
    panel_hoods(add, name, spots, w, ...)         the stalactite HEAD of a tall recessed panel: tiers of cells corbelled out
                                        between its piers, narrowing as they climb
  DOORS
    ablaq_door(add, name, spots, w, h, ...)       a doorway's ABLAQ frame: jambs in courses of light and dark stone, a
                                        joggled lintel of alternate voussoirs, a striped relieving band over it -> {light, dark}
  MINARETS
    minaret(add, name, x, z, y0, stages, ...)     a MAMLUK MINARET: a square shaft, a stalactite collar turning it to the
                                        octagon, octagonal and round stages each ending in a BALCONY on muqarnas corbels
                                        with its parapet, the top a PAVILION of slender columns under a bulb (the
                                        `mabkhara`/qulla) and a crescent finial -> {shaft, muq, balcony, cols, bulb, finial}
"""
import math
from kit import r4


def _cw(pts):
    sa = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if sa < 0 else pts[::-1]


# ---- along a face ----------------------------------------------------------------------------------------------------
def run_frame(a, b):
    """a run a -> b in plan: its length, middle, the yaw laying a part's local x along it, and the face's OUT normal
    (local +z of that yaw: (-dz, dx))"""
    L = math.dist(a, b); dx, dz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    return L, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), math.atan2(-dz, dx), (-dz, dx)


def on_run(a, b, u, v, y, dyaw=0.0):
    """the placement u along the run from its middle, v out from the face line, at height y"""
    L, (mx, mz), yaw, (nx, nz) = run_frame(a, b)
    ex, ez = nz, -nx                                  # (along: a -> b)
    return [r4(mx + ex * u + nx * v), r4(y), r4(mz + ez * u + nz * v), r4(yaw + dyaw)]


def stalactite_cornice(add, name, runs, y, h=2.4, out=1.5, tiers=3, cell=.9, embed=.4, ends=0.0, about=None):
    """the MUQARNAS CORNICE along `runs` [(a, b), ...] (each face to the run's left): `tiers` corbel strips from y to
    y + h, tier k standing out (k + 1) / tiers of `out` past the face (`embed` back into the wall), and under every
    tier's lip a row of hanging cells (each `cell` across, a cell's gap between) -- one row half a cell off the next,
    so the band reads as honeycomb, not as steps. `ends` lengthens every strip past its run's ends (to close a corner).
    Returns [the strips' names..., the cells' names...]"""
    th = h / tiers; step = out / tiers
    strips, cells = [[] for _ in range(tiers)], [[] for _ in range(tiers)]
    sizes = {}
    for a, b in runs:
        L, _, _, _ = run_frame(a, b)
        for k in range(tiers):
            d = embed + step * (k + 1)
            sizes.setdefault((k, r4(L + 2 * ends)), []).append(on_run(a, b, 0.0, d / 2 - embed, y + th * k))
            n = int((L - cell) // (2 * cell))
            off = cell * (.5 if k % 2 else 0.0)
            for i in range(n):
                u = -L / 2 + cell + 2 * cell * i + off
                if u + cell / 2 > L / 2 - .1: continue
                cells[k].append(on_run(a, b, u + cell / 2, step * k + step * .5, y + th * k - th * .7))
    names, seen = [], {}
    for (k, Lk), places in sorted(sizes.items()):
        d = embed + step * (k + 1)
        j = seen[k] = seen.get(k, 0) + 1                # (one part a length: a run's strips; numbered from the shortest)
        nm = f"{name} tier {k + 1}" + (f".{j}" if j > 1 else "")
        names.append(add(nm, {"type": "box", "width": Lk, "length": r4(d), "height": r4(th), "at": places,
                              **({"cantilever": r4(step * (k + 1) + .2)} if step * (k + 1) > .8 else {})},
                         about if not names else None))
    for k in range(tiers):
        if not cells[k]: continue
        names.append(add(f"{name} cells {k + 1}", {"type": "box", "width": r4(cell), "length": r4(step * .96), "height": r4(th * .7),
                                                   "at": cells[k]},
                         "the stalactite cells hanging under each tier's lip" if k == 0 else None))
    return names


def fleur_outline(w, h):
    """the FLEUR-DE-LIS merlon's outline [u, v]: a block w wide to .45 h, a pointed middle leaf to h and two curled side
    leaves (the cresting of the Mamluk walls)"""
    pts = [(-.5, 0), (-.5, .55), (-.36, .72), (-.22, .58), (-.13, .8), (0, 1.0), (.13, .8), (.22, .58), (.36, .72), (.5, .55), (.5, 0)]
    return [[r4(u * w), r4(v * h)] for u, v in _cw(pts)]


def fleur_cresting(add, name, runs, y, h=1.7, w=1.05, t=.4, step=1.3, end=.4, inset=None, about=None):
    """FLEUR-DE-LIS CRESTING along `runs` (faces to the left), standing on y: a merlon every `step`, `w` wide and `h`
    tall, `t` thick, its middle `inset` back from the face line (default t / 2: flush with it), clear of each run's
    ends by `end` -> the part's name"""
    inset = t / 2 if inset is None else inset
    places = []
    for a, b in runs:
        L, _, _, _ = run_frame(a, b)
        n = max(1, int((L - 2 * end - w) // step) + 1)
        span = (n - 1) * step
        for i in range(n):
            places.append(on_run(a, b, -span / 2 + i * step, -inset, y))
    return add(name, {"type": "sweep", "profile": fleur_outline(w, h), "path": [[0, 0, r4(-t / 2)], [0, 0, r4(t / 2)]], "at": places},
               about or "the fleur-de-lis cresting: three-leaved merlons along the top of the walls")


def panel_hoods(add, name, spots, w, tiers=3, cell=.8, th=.75, out=.45, about=None):
    """the stalactite HEAD of a tall recessed panel `w` wide: `tiers` rows of cells under the panel's top, each row
    standing `out` / tiers further from the panel's back and one cell narrower each side than the row over it; `spots`:
    placements [x, y, z, yaw] of the head's TOP middle on the panel's back face (local +z out of it)"""
    cells = []
    for x, y, z, yaw in spots:
        c, s = math.cos(yaw), math.sin(yaw)
        for k in range(tiers):                       # (k 0: the top row, standing furthest out)
            n = max(1, int((w - 2 * cell * k * .5) // cell))
            for i in range(n):
                u = (i - (n - 1) / 2) * cell
                v = out * (tiers - k) / tiers - out / tiers / 2
                yy = y - th * (k + 1)
                cells.append([r4(x + u * c + v * s), r4(yy), r4(z - u * s + v * c), r4(yaw)])
    return add(name, {"type": "box", "width": r4(cell * .86), "length": r4(out / tiers * 1.6), "height": r4(th), "at": cells},
               about or "the stalactite heads of the tall recessed panels")


# ---- doors -----------------------------------------------------------------------------------------------------------
def ablaq_door(add, name, spots, w, h, jamb=.55, course=.42, lintel=.75, vous=7, band=3, proud=.12, about=None):
    """the ABLAQ frame of a doorway `w` wide and `h` high (its sill at the spot's y): jambs `jamb` wide in courses
    `course` tall alternating light and dark, a joggled LINTEL `lintel` deep of `vous` voussoirs alternating, and `band`
    striped courses over it; `spots` [x, y, z, yaw]: the doorway's foot middle on the face (local +z out of it).
    Returns {"light": [names], "dark": [names]}"""
    G = {(c, k): [] for c in ("light", "dark") for k in ("jamb", "vous", "band")}
    def put(col, kind, x, y, z, yaw, u, v):
        c, s = math.cos(yaw), math.sin(yaw)
        G[(col, kind)].append([r4(x + u * c + v * s), r4(y), r4(z - u * s + v * c), r4(yaw)])
    nc = max(1, int(h // course))
    for x, y, z, yaw in spots:
        for k in range(nc):
            for sx in (-1, 1):
                put("light" if k % 2 == 0 else "dark", "jamb", x, y + k * course, z, yaw, sx * (w / 2 + jamb / 2), proud / 2)
        for k in range(vous):
            put("light" if k % 2 == 0 else "dark", "vous", x, y + nc * course, z, yaw, -w / 2 - jamb + (w + 2 * jamb) * (k + .5) / vous, proud / 2 + .01)
        for k in range(band):
            put("dark" if k % 2 == 0 else "light", "band", x, y + nc * course + lintel + k * course, z, yaw, 0.0, proud / 2)
    W = w + 2 * jamb
    dims = {"jamb": (jamb, proud, course), "vous": (W / vous, proud + .02, lintel), "band": (W, proud, course)}
    out = {"light": [], "dark": []}
    for (col, kind), places in G.items():
        if not places: continue
        bw, bl, bh = dims[kind]
        nm = f"{name} {col}" + ("" if kind == "jamb" else f" {'voussoirs' if kind == 'vous' else 'band'}")
        out[col].append(add(nm, {"type": "box", "width": r4(bw), "length": r4(bl), "height": r4(bh), "at": places},
                            about if (col, kind) == ("light", "jamb") else None))
    return out


# ---- minarets --------------------------------------------------------------------------------------------------------
def minaret(add, name, x, z, y0, stages, top, about=None):
    """a MAMLUK MINARET at (x, z) from y0. `stages`: [{sides, r, h, balcony?: out}] bottom up -- sides 4 a square shaft
    (r its half side), 8 the octagon, 16 round; a stage with `balcony` ends in a gallery that far out on three tiers of
    muqarnas cells (corbel rings stepping out, a row of cells under each), its floor and a parapet. A square stage
    followed by a narrower one ends in a stalactite collar (the cells turning the square to the octagon). `top`: {r, h,
    cols, bulb, finial} -- the PAVILION of `cols` columns `h` tall on a circle r, the ring over them, the bulb (an onion
    `bulb` high) and the crescent finial. Returns {"shaft", "muq", "balcony", "cols", "bulb", "finial"}: part names, and
    "tip": the finial's top"""
    out = {k: [] for k in ("shaft", "muq", "balcony", "cols", "bulb", "finial")}
    y = y0
    def P(px, py, pz, yaw=0.0): return [r4(px), r4(py), r4(pz), r4(yaw)]
    for k, S in enumerate(stages):
        sides, r, h = S["sides"], S["r"], S["h"]
        rr = r * math.sqrt(2) if sides == 4 else r        # (a square shaft: r is its half side, the prism's radius its corner)
        out["shaft"].append(add(f"{name} stage {k + 1}", {"type": "prism", "plan": {"sides": sides, "radius": r4(rr)}, "height": r4(h),
                                                           "at": [P(x, y, z)]},
                                about if k == 0 else None))
        y += h
        if S.get("balcony"):
            bo = S["balcony"]; ring = []
            for j in range(3):                            # three corbel rings stepping out, cells under each lip
                rj = r + bo * (j + 1) / 3
                out["muq"].append(add(f"{name} corbel {k + 1}.{j + 1}", {"type": "prism", "plan": {"sides": max(8, sides), "radius": r4(rj / math.cos(math.pi / max(8, sides)))},
                                                                          "height": .55, "at": [P(x, y + .55 * j, z)]}))
                m = max(8, sides) * (2 if j else 1) * (2 if rj > 3 else 1)
                for i in range(m):
                    a = 2 * math.pi * (i + .5 * (j % 2)) / m; rc = r + bo * (j + .5) / 3
                    ring.append(P(x + rc * math.sin(a), y + .55 * j - .38, z + rc * math.cos(a), a))
            out["muq"].append(add(f"{name} cells {k + 1}", {"type": "box", "width": r4(min(.7, 2 * math.pi * r / max(8, sides) / 2.2)), "length": r4(bo / 3 * .9),
                                                            "height": .4, "at": ring},
                                  "the stalactite cells under the balcony" if k == 0 else None))
            y += 1.65
            R = r + bo
            # (flatRoof: a balcony the muezzin reached by the shaft's own stair, not drawn -- not a floor the walk must reach)
            out["balcony"].append(add(f"{name} balcony {k + 1}", {"type": "prism", "plan": {"sides": max(8, sides), "radius": r4(R / math.cos(math.pi / max(8, sides)))},
                                                                  "height": .25, "flatRoof": True, "at": [P(x, y, z)]}))
            out["balcony"].append(add(f"{name} parapet {k + 1}", {"type": "ring", "count": max(8, sides), "rOuter": r4(R), "rInner": r4(R - .18), "height": 1.0,
                                                                  "solid": True, "place": [P(x, y + .25, z)]}))
            y += .25
        elif sides == 4 and k + 1 < len(stages):          # the square turned to the octagon by a stalactite collar
            cells = []
            for i in range(4):
                a = math.pi / 4 + i * math.pi / 2
                for j in range(3):
                    rc = rr * (.92 - .07 * j)
                    for q in (-1, 0, 1)[: 3 - j]:
                        aa = a + q * .12
                        cells.append(P(x + rc * math.sin(aa), y + .6 * j, z + rc * math.cos(aa), aa))
            # (a battered octagon from the square's width at its foot to the next stage's at its top: no ledge left round it)
            nr = stages[k + 1]["r"]
            out["muq"].append(add(f"{name} collar {k + 1}", {"type": "prism", "plan": {"sides": 8, "radius": r4(nr / math.cos(math.pi / 8))},
                                                              "height": 1.8, "batter": {"out": r4((r - nr) / math.cos(math.pi / 8))}, "at": [P(x, y, z)]}))
            out["muq"].append(add(f"{name} collar cells {k + 1}", {"type": "box", "width": .6, "length": .5, "height": .6, "at": cells}))
            y += 1.8
    T = top
    n = T.get("cols", 8)
    out["cols"].append(add(f"{name} pavilion columns", {"type": "column", "radius": r4(T.get("cr", .2)), "height": r4(T["h"]), "sides": 6,
                                                         "at": [P(x + T["r"] * math.sin(2 * math.pi * i / n), y, z + T["r"] * math.cos(2 * math.pi * i / n)) for i in range(n)]},
                           "the open PAVILION of slender columns that crowns a Mamluk minaret"))
    out["cols"].append(add(f"{name} pavilion core", {"type": "column", "radius": r4(T["r"] * .45), "height": r4(T["h"]), "sides": 8, "at": [P(x, y, z)]}))
    y += T["h"]
    out["cols"].append(add(f"{name} pavilion ring", {"type": "column", "radius": r4(T["r"] + .35), "height": .6, "sides": 16, "at": [P(x, y, z)]}))
    y += .6
    a = T["r"] + .1
    out["bulb"].append(add(f"{name} bulb", {"type": "dome", "radius": r4(a), "thickness": 0, "sides": 16,
                                           "head": {"profile": "onion", "bulge": T.get("bulge", 1.18), "neck": .3}, "at": [P(x, y, z)]},
                           "the bulb (qulla) over the pavilion"))
    from shapes import onion_height
    yt = y + onion_height(a, T.get("bulge", 1.18), .3) - .15
    fh = T.get("finial", 2.2)
    out["finial"].append(add(f"{name} finial", {"type": "column", "radius": .09, "height": r4(fh), "sides": 6, "at": [P(x, yt, z)]}))
    out["finial"].append(add(f"{name} finial balls", {"type": "column", "radius": .22, "height": .35, "sides": 8, "taper": .6,
                                                      "at": [P(x, yt + fh * .3, z), P(x, yt + fh * .55, z)]}))
    out["tip"] = yt + fh
    return out
