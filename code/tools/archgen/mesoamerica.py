"""MESOAMERICA (2026-12-22, teotihuacan.py): the pieces of Teotihuacan's builders, shared --

  frame(X, Z, yaw)          a placement's local plan frame -> world (x, z): local +z is the FRONT (yaw_facing turns it)
  yaw_facing(fx, fz)        the yaw that turns a piece's front (local +z) toward the direction (fx, fz)
  tt_stack(...)             a TALUD-TABLERO platform: `tiers` stages, each a leaning talud under an upright tablero, as one
                            stepped solid (a `crepidoma` with its `tablero` share) and the tableros' FRAMES -- a projecting rim
                            under and over each panel, so the panel reads recessed between them. Returns the numbers a stair
                            or a pyramid on top needs (Stack)
  stair(...)                a steep stair up a platform's front with its ALFARDAS (the sloping balustrades either side) and
                            their dados at the head, from the foot to the top edge whatever the stack under it
  talud_bodies(...)         a STEPPED PYRAMID OF TALUD BODIES (the Sun's, the Moon's): battered prisms with terraces between,
                            each body its own height; the terraces walked
  serpent_head(...)         the FEATHERED SERPENT's head as Teotihuacan carved it on the Temple of Quetzalcoatl: a head with
                            gaping jaws and fangs coming out of a round collar of feathers, tenoned into the tablero
  war_headdress(...)        the other head of that frieze -- the CIPACTLI / war-serpent HEADDRESS: a squared mosaic block
                            with the two rings over its brow, a row of teeth below

Every piece takes `add` (kit.Doc.add) and makes parts, instanced over its places [x, y, z, yaw]; numbers in metres.
"""
import math
from kit import r4


def frame(X, Z, yaw):
    """local (lx, lz) of a part placed at (X, Z, yaw) -> world (x, z) -- the engine's placement turn"""
    c, s = math.cos(yaw), math.sin(yaw)
    return lambda lx, lz: (X + lx * c + lz * s, Z - lx * s + lz * c)


def yaw_facing(fx, fz):
    """the yaw that turns local +z (a piece's front) toward (fx, fz)"""
    return math.atan2(fx, fz)


class Stack:
    """what tt_stack built: the foot's w, d; the top's tw, td and height H (over the foot); `dh` how far the top's edge
    stands in from the foot's (horizontally); per tier its tablero's rect and heights"""
    def __init__(self, **k): self.__dict__.update(k)


def tt_stack(add, name, places, w, d, H, tiers, tablero=.6, batter=None, terrace=.7, rim=None, out=.22, walked=True,
             frames=True, about=None, **kw):
    """A TALUD-TABLERO PLATFORM w by d at its foot (local x by z), H high in `tiers` stages: each stage's lower
    (1 - tablero) a talud leaning in by `batter` (by default 0.55 of its height: ~60 degrees), its upper share an upright
    tablero; the next stage set back by the talud and a `terrace`. The tableros' FRAMES: a rim `rim` high projecting
    `out` along the panel's foot and a deeper one along its head, all round (one box part a stage and rim, instanced).
    The top and the terraces are walked."""
    h = H / tiers
    th = h * (1 - tablero)
    b = th * .55 if batter is None else batter
    o = b + terrace
    tw, td = w - 2 * b - 2 * o * (tiers - 1), d - 2 * b - 2 * o * (tiers - 1)
    if tw <= 1 or td <= 1: raise ValueError(f"{name}: {tiers} stages do not fit in {w} x {d}")
    names = [add(name, {"type": "crepidoma", "width": r4(tw), "length": r4(td), "steps": tiers, "stepH": r4(h), "stepOut": r4(o),
                        "batter": r4(b), "tablero": tablero, **({"walked": True} if walked else {}), "at": places, **kw}, about)]
    rim = rim if rim is not None else min(.35, h * tablero * .2)
    rows = []
    for i in range(tiers):
        e = o * (tiers - 1 - i)
        rw, rd = tw + 2 * e, td + 2 * e
        y0, y1 = (i + 1 - tablero) * h, (i + 1) * h
        rows.append((rw, rd, y0, y1))
        if not frames: continue
        for k, (dy, hh) in enumerate(((y0, rim), (y1 - rim * 1.4 - .1, rim * 1.4))):   # (the head a hand under the top: a stair's last tread comes up level with it)
            names.append(add(f"{name} frame {i + 1}{'' if k == 0 else ' head'}",
                             {"type": "box", "width": r4(rw + 2 * out), "length": r4(rd + 2 * out), "height": r4(hh), "flatRoof": True,
                              "at": [[p[0], r4(p[1] + dy), p[2], p[3]] for p in places]}))
    return Stack(w=w, d=d, H=H, tw=tw, td=td, dh=b + o * (tiers - 1), h=h, b=b, o=o, rows=rows, names=names)


def stair(add, name, X, Y, Z, yaw, H, edge, w, rise=.24, run=.30, alfarda=None, dado=True, about=None, steep=True, rail=.55, lip=0.0):
    """A STAIR up a platform's FRONT (local +z of the frame X, Z, yaw): from the ground at Y to the top at Y + H, its
    head on the top's edge at local z = `edge` (+ `lip`: a tt_stack's top frame projects its `out` past the edge, level
    with the top, and is the stair's last step), its foot as far out as its steps take it; `w` wide between the ALFARDAS
    (balustrades `alfarda` wide either side, their tops `rail` over the nosings) and the DADO, the upright block that heads
    each alfarda. Returns (the parts' names, the foot's local z)"""
    edge += lip
    n = max(1, math.ceil(H / rise - .05)); L = n * run
    F = frame(X, Z, yaw)
    fx, fz = F(w / 2, edge + L)
    names = [add(name, {"type": "flight", "steep": steep, "width": r4(w), "run": run, "rise": r4(H / n), "base": 0, "top": r4(H), "landing": 0,
                        "at": [[r4(fx), r4(Y), r4(fz), round(yaw + math.pi / 2, 6)]]}, about)]
    a = alfarda if alfarda is not None else max(.8, min(2.4, w * .12))
    if a > 0:
        pl = [[r4(p[0]), r4(Y), r4(p[1]), round(yaw, 6)] for p in (F(s * (w / 2 + a / 2), edge + L / 2) for s in (-1, 1))]
        names.append(add(f"{name} alfardas", {"type": "prism", "plan": {"rect": [r4(a), r4(L)]}, "height": r4(H / 2 + rail), "slope": [0, r4(-H / L)],
                                              "flatRoof": True, "at": pl}))
        if dado:
            dl = min(1.6, L * .3)
            pd = [[r4(p[0]), r4(Y + H - .05), r4(p[1]), round(yaw, 6)] for p in (F(s * (w / 2 + a / 2), edge + dl / 2 - .2) for s in (-1, 1))]
            names.append(add(f"{name} dados", {"type": "box", "width": r4(a), "length": r4(dl), "height": r4(rail + .45), "flatRoof": True, "at": pd}))
    return names, edge + L


def talud_bodies(add, name, X, Y, Z, yaw, w, d, bodies, about=None, walked=True, **kw):
    """A STEPPED PYRAMID OF TALUD BODIES: `bodies` [(height, run, terrace), ...] from the foot up -- each a battered prism
    `run` in from its foot to its top, the next body set back a `terrace` more; w by d the foot. Returns
    [(y top over Y, top w, top d, the top edge's inset from the foot)] per body"""
    out, inset, y = [], 0.0, 0.0
    for k, (h, run, ter) in enumerate(bodies):
        fw, fd = w - 2 * inset, d - 2 * inset
        tw, td = fw - 2 * run, fd - 2 * run
        add(f"{name} {k + 1}", {"type": "prism", "plan": {"rect": [r4(tw), r4(td)]}, "height": r4(h), "batter": {"out": r4(run)}, "flatRoof": False,
                                **({"walked": True} if walked else {}), "at": [[r4(X), r4(Y + y), r4(Z), round(yaw, 6)]], **kw},
            about if k == 0 else None)
        y += h; inset += run
        out.append((y, tw, td, inset))
        inset += ter
    return out


# ---------------------------------------------------------------- the frieze of the Temple of the Feathered Serpent
def _star(n, r_out, r_in, y0=0.0):
    pts = []
    for k in range(2 * n):
        a = math.pi * k / n + math.pi / 2
        r = r_out if k % 2 == 0 else r_in
        pts.append([r4(r * math.cos(a)), r4(y0 + r * math.sin(a))])
    return pts


def _circle(r, n=10, cy=0.0):
    return [[r4(r * math.cos(2 * math.pi * k / n)), r4(cy + r * math.sin(2 * math.pi * k / n))] for k in range(n)]


def serpent_head(add, name, places, s=1.0, about=None, cantilever=True, proud=0.0):
    """THE FEATHERED SERPENT'S HEAD of the Temple of Quetzalcoatl (c. 200 AD), facing local +z out of the wall it is
    tenoned into (its back at z 0, its middle at the place's height): the COLLAR of feathers, a round ruff of 14 petals
    1.25 s across the radius; out of it the HEAD -- the upper jaw and snout carried forward and raised, the brows over its
    eyes, the curl on its nose -- and the LOWER JAW dropped open under it, the two FANGS hanging at the front of the
    mouth. Standing 1.9 s out from the wall: it cantilevers (it does, on its tenon)."""
    cv = {"cantilever": True} if cantilever else {}
    names = []
    S = lambda v: r4(v * s)
    if proud: places = _offset(places, [(0, 0, proud)])     # (`proud`: the head set out in front of the panel's frames, the collar reaching back to the panel)
    names.append(add(f"{name} collar", {"type": "sweep", "profile": [[S(u), S(v)] for u, v in _star(14, 1.25, .98)],
                                        "path": [[0, 0, r4(-proud)], [0, 0, S(.32)]],
                                        "step": 1.0, **cv, "at": places}, about))
    names.append(add(f"{name} ruff", {"type": "sweep", "profile": [[S(u), S(v)] for u, v in _star(14, .86, .7)], "path": [[0, 0, S(.3)], [0, 0, S(.5)]],
                                      "step": 1.0, **cv, "at": places}))
    names.append(add(f"{name} head", {"type": "loft", "axis": "z", "sides": 10, "smooth": 1, **cv, "at": places,
                                      "sections": [{"s": S(.45), "u": 0, "v": S(.12), "a": S(.62), "b": S(.52), "n": 2.6},
                                                   {"s": S(1.05), "u": 0, "v": S(.18), "a": S(.6), "b": S(.46), "n": 2.6},
                                                   {"s": S(1.65), "u": 0, "v": S(.2), "a": S(.46), "b": S(.32), "n": 2.4},
                                                   {"s": S(1.95), "u": 0, "v": S(.24), "a": S(.34), "b": S(.2), "n": 2.2}]}))
    names.append(add(f"{name} jaw", {"type": "loft", "axis": "z", "sides": 8, "smooth": 1, **cv, "at": places,
                                     "sections": [{"s": S(.5), "u": 0, "v": S(-.42), "a": S(.5), "b": S(.2), "n": 2.4},
                                                  {"s": S(1.25), "u": 0, "v": S(-.55), "a": S(.42), "b": S(.15), "n": 2.4},
                                                  {"s": S(1.7), "u": 0, "v": S(-.6), "a": S(.3), "b": S(.1), "n": 2.2}]}))
    names.append(add(f"{name} brows", {"type": "loft", "axis": "x", "sides": 6, **cv,
                                       "at": [[p[0], p[1], p[2], p[3]] for p in places],
                                       "sections": [{"s": S(-.62), "u": S(.95), "v": S(.62), "a": S(.28), "b": S(.12)},
                                                    {"s": S(0), "u": S(1.05), "v": S(.56), "a": S(.2), "b": S(.08)},
                                                    {"s": S(.62), "u": S(.95), "v": S(.62), "a": S(.28), "b": S(.12)}]}))
    names.append(add(f"{name} fangs", {"type": "column", "radius": S(.08), "height": S(.42), "sides": 5, **cv,
                                       "at": _offset(places, [(S(sx * .26), S(-.38), S(1.75)) for sx in (-1, 1)])}))
    names.append(add(f"{name} nose curl", {"type": "loft", "axis": "x", "sides": 6, **cv,
                                           "at": _offset(places, [(0, S(.5), S(1.7))]),
                                           "sections": [{"s": S(-.2), "u": 0, "v": 0, "a": S(.1), "b": S(.08)},
                                                        {"s": 0, "u": 0, "v": 0, "a": S(.18), "b": S(.16)},
                                                        {"s": S(.2), "u": 0, "v": 0, "a": S(.1), "b": S(.08)}]}))
    return names


def war_headdress(add, name, places, s=1.0, about=None):
    """THE OTHER HEAD of the frieze, between the serpents: the HEADDRESS of the war serpent (Cipactli, the
    primordial crocodile, in older readings Tlaloc), a squared block of mosaic plates 1.5 s wide set flat on the tablero,
    the two RINGS (goggle eyes) on its brow, the knot over them and the row of teeth along its foot"""
    S = lambda v: r4(v * s)
    names = [add(f"{name} block", {"type": "box", "width": S(1.5), "length": S(.7), "height": S(1.1), "flatRoof": True,
                                   "at": _offset(places, [(0, S(-.55), S(.35))])}, about)]
    names.append(add(f"{name} rings", {"type": "sweep", "profile": _circle(S(.26), 10), "path": [[0, 0, 0], [0, 0, S(.16)]], "step": 1.0,
                                       "at": _offset(places, [(S(sx * .38), S(.18), S(.7)) for sx in (-1, 1)])}))
    names.append(add(f"{name} knot", {"type": "box", "width": S(.5), "length": S(.3), "height": S(.3), "flatRoof": True,
                                      "at": _offset(places, [(0, S(.55), S(.35))])}))
    names.append(add(f"{name} teeth", {"type": "box", "width": S(.16), "length": S(.2), "height": S(.26), "flatRoof": True,
                                       "at": _offset(places, [(S(x), S(-.62), S(.76)) for x in (-.55, -.33, -.11, .11, .33, .55)])}))
    return names


def _offset(places, offs):
    """every place's copies of local offsets (ox, oy, oz) (local +z out of the wall), turned with the place"""
    out = []
    for X, Y, Z, yaw in places:
        F = frame(X, Z, yaw)
        for ox, oy, oz in offs:
            x, z = F(ox, oz)
            out.append([r4(x), r4(Y + oy), r4(z), yaw])
    return out
