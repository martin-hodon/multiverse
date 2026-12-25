"""THE MOROCCAN (MAGHREBI) KIT (2026-12-22, hassan_ii.py): the pieces Moroccan building is dressed with, from the
Almohads' minarets (the Koutoubia, the Hassan Tower) to the Hassan II Mosque -- reusable by any Moroccan or Maghrebi
landmark (the Koutoubia, the Kasbah gates, a Fes medersa, the Hassan Tower would be calls).

  brise(...)              the head of the POINTED HORSESHOE (arc brise outrepasse): profiles.js `pointed` with `over` --
                          two centres apart by `spread` half-widths and raised `over` half-widths over the springing
  brise_crown(w, ...)     how high that head stands over its springing
  brise_outline(w, h)     the outline of a pointed-horseshoe niche or door leaf, foot at the origin, for a flat `sweep`
  Face(cx, cz, yaw)       a face's frame: local (u along it, v up, n out of it) to the building's (x, y, z, yaw)
  portal(D, ...)          a Moroccan doorway's DRESSING on a face: the alfiz (the rectangular frame round the arch),
                          the arch's voussoir band, the spandrels (zellige), and a little green-tiled canopy on a
                          carved beam over it -- one part per element, instanced over all the faces given
  sebka(D, ...)           the SEBKA: the lozenge net of the Almohad minarets, as raised lozenges in a panel
  tiled_eave(D, ...)      a green-tiled eave along a wall's head (a shed roof strip with its beam), the Moroccan
                          cornice
  sebka_net(D, ...)       the SEBKA as an interlaced net: raised chevron strands on a staggered lattice
  stepped_merlons(D, ...) the Maghreb's merlons along a line: three tiers narrowing upward under a pointed cap
  lotus_fountain(D, ...)  a fountain shaped like a lotus: a stem out of a star basin, a flower of open petals
  riwaq(D, ...)           a GALLERY along a court: the arcade of pointed horseshoe arches on the court side, the back
                          wall (doors at fractions of its length), the cedar ceiling, and the green-tiled roof over it
  colonnade(D, ...)       a covered walk open both sides (piers and arches each side, a flat cedar ceiling, a low tiled
                          hip): the esplanade's arcades along a polyline
All take the Doc (kit.Doc) first; names are prefixed by the caller. Coordinates are the building's: +x east, +z south,
yaw as the engine turns (local +x -> (cos, -sin), local +z -> (sin, cos)).
"""
import math
from kit import r4

Q = math.pi / 2


# ---- the pointed horseshoe ----------------------------------------------------------------------------------------
def brise(spread=.55, over=.45):
    """the head: `pointed` (two centres `spread` half-widths apart) raised `over` half-widths -- the Almohad and
    Marinid arch, and the Hassan II Mosque's (profiles.js pointed takes `over` since 2026-12-22)"""
    return {"profile": "pointed", "spread": spread, "over": over}


def brise_crown(w, spread=.55, over=.45):
    """the crown's height over the springing of a pointed horseshoe w wide"""
    a = w / 2; c, cy = a * spread, a * over
    r = math.hypot(a + c, cy)
    return cy + math.sqrt(r * r - c * c)


def brise_outline(w, h, spread=.55, over=.45, n=5):
    """the outline [[u, v], ...] of a pointed-horseshoe niche or leaf w wide and h to its crown, its foot's middle at
    the origin (a flat `sweep` panel's profile). The bulge below the springing is drawn."""
    left = _brise_left(w / 2, spread, over, n)
    spr = max(.0, h - left[-1][1])
    left = [[u, v + spr] for u, v in left]
    right = [[-u, v] for u, v in left]
    return _clean([[-w / 2, 0.0], [w / 2, 0.0]] + right + list(reversed(left[:-1])))


def brise_band(w, band, spr, spread=.55, over=.45, n=5):
    """the outline of the VOUSSOIR BAND round a pointed-horseshoe opening w wide springing at spr: `band` deep, the
    outer curve then the inner back (an inverted U, a simple polygon)"""
    o = [[u, v + spr] for u, v in _brise_left(w / 2 + band, spread, over, n)]
    i = [[u, v + spr] for u, v in _brise_left(w / 2, spread, over, n)]
    return _clean(o + [[-u, v] for u, v in reversed(o[:-1])] + [[-u, v] for u, v in i] + list(reversed(i[:-1])))


def _brise_left(a, spread, over, n):
    """the left half of the head, springing (-a, 0) to the crown (0, top)"""
    c, cy = a * spread, a * over
    r = math.hypot(a + c, cy); apex = math.sqrt(r * r - c * c)
    dl, half = math.atan2(cy, a + c), math.atan2(apex, c)
    n1 = max(1, round(n * dl / (dl + half))); n2 = max(1, n - n1)      # (split at the centres' level: the bulge's widest point a vertex)
    ang = [math.pi + dl - dl * k / n1 for k in range(n1)] + [math.pi - half * k / n2 for k in range(n2 + 1)]
    pts = [[c + r * math.cos(t), cy + r * math.sin(t)] for t in ang]
    pts[0] = [-a, 0.0]; pts[-1] = [0.0, cy + apex]
    return pts


def _clean(pts):
    out = []
    for u, v in pts:
        if not out or abs(out[-1][0] - u) > 1e-6 or abs(out[-1][1] - v) > 1e-6: out.append([r4(u), r4(v)])
    if abs(out[0][0] - out[-1][0]) < 1e-6 and abs(out[0][1] - out[-1][1]) < 1e-6: out.pop()
    return out


# ---- a face's frame ---------------------------------------------------------------------------------------------------
class Face:
    """a wall face: its middle (cx, cz) at the foot, turned `yaw` (its outward normal (sin, cos)); `at(u, v, n)` places
    something u along it, v up and n out of it; `y0` the foot's height"""

    def __init__(self, cx, cz, yaw, y0=0.0, L=None):
        self.cx, self.cz, self.yaw, self.y0, self.L = cx, cz, yaw, y0, L
        self.c, self.s = math.cos(yaw), math.sin(yaw)

    def xz(self, u, n=0.0):
        return self.cx + u * self.c + n * self.s, self.cz - u * self.s + n * self.c

    def at(self, u, v, n=0.0, dyaw=0.0):
        x, z = self.xz(u, n)
        return [r4(x), r4(self.y0 + v), r4(z), r4(self.yaw + dyaw)]


def face_on(a, b, y0=0.0, toward=None):
    """the Face along the segment a -> b whose outward normal looks AWAY from the point `toward` (the inside)"""
    dx, dz = b[0] - a[0], b[1] - a[1]
    yaw = math.atan2(-dz, dx)
    nx, nz = math.sin(yaw), math.cos(yaw)
    mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    if toward is not None and (toward[0] - mx) * nx + (toward[1] - mz) * nz > 0: yaw += math.pi
    return Face(mx, mz, yaw, y0, math.hypot(dx, dz))


# ---- dressing ---------------------------------------------------------------------------------------------------------
def portal(D, name, spots, w, spr, frame=.7, proud=.25, canopy=2.0, band=.45, about=None, spread=.55, over=.45,
           leaf=False, canopy_pitch=28):
    """A MOROCCAN DOORWAY's dressing on its wall, at each spot (Face, u) -- the arch `w` wide springing at `spr` (the
    opening itself is the wall's): the ALFIZ round it (two jambs and a head bar `frame` wide, `proud` out of the face),
    the VOUSSOIR band on the arch (a pointed-horseshoe ring `band` deep), the SPANDRELS between arch and alfiz (zellige),
    and over the alfiz a CANOPY: a carved cedar beam and a green-tiled lean-to `canopy` deep. `leaf` True closes it with
    a bronze leaf on the face instead (a blind door: no opening behind). Returns the part names."""
    A = w / 2 + band
    crown = spr + brise_crown(2 * A, spread, over)
    top = crown + .8; half = w / 2 + band + .6 + frame / 2; hw = half - frame / 2
    jambs, head, face, beam, roof = [], [], [], [], []
    for f, u in spots:
        jambs += [f.at(u - half, 0, proud / 2), f.at(u + half, 0, proud / 2)]
        head.append(f.at(u, top, proud / 2))
        face.append(f.at(u, 0, 0))
        beam.append(f.at(u, top + frame, canopy / 2 - .1))
        roof.append(f.at(u, top + frame + .35, canopy / 2 - .1, Q))
    outer = [[u, v + spr] for u, v in _brise_left(A, spread, over, 5)]
    curve = [[-u, v] for u, v in outer] + list(reversed(outer[:-1]))          # right springing, over the crown, to the left
    names = [D.add(f"{name} alfiz", {"type": "box", "width": frame, "length": proud, "height": r4(top + frame), "at": jambs},
                   about or "the ALFIZ: the carved frame round each doorway's arch"),
             D.add(f"{name} alfiz head", {"type": "box", "width": r4(2 * half + frame), "length": proud, "height": frame, "at": head}),
             D.add(f"{name} spandrels", {"type": "sweep", "profile": _clean([[-hw, spr], [-hw, top], [hw, top], [hw, spr]] + curve),
                                         "path": [[0, 0, -.02], [0, 0, .08]], "step": 1.0, "at": face}, "the spandrels in zellige"),
             D.add(f"{name} voussoirs", {"type": "sweep", "profile": brise_band(w, band, spr, spread, over), "path": [[0, 0, -.02], [0, 0, .16]],
                                         "step": 1.0, "at": face}, "the voussoirs: a band of carved stone round the pointed horseshoe"),
             D.add(f"{name} beam", {"type": "box", "width": r4(2 * half + frame + .6), "length": r4(canopy), "height": .35, "cantilever": r4(canopy + .2),
                                    "at": beam}, "the carved cedar beam over the alfiz, carrying the canopy"),
             D.add(f"{name} canopy", {"type": "roof", "form": "shed", "width": r4(canopy), "length": r4(2 * half + frame + .6), "pitch": canopy_pitch,
                                      "overhang": .1, "at": roof}, "the little lean-to of green glazed tiles over the door")]
    if leaf:
        names.append(D.add(f"{name} leaves", {"type": "sweep", "profile": brise_outline(w, spr + brise_crown(w, spread, over), spread, over),
                                              "path": [[0, 0, -.05], [0, 0, .14]], "step": 1.0, "at": face},
                           "the doors: titanium-bronze leaves cast with interlace"))
    return names


def sebka(D, name, spots, w, h, cell=2.0, about=None, n0=0.0):
    """the SEBKA panel: a net of lozenges -- the Almohad minarets' carved trellis -- as raised lozenges cell wide (and
    1.6 cell tall), filling w x h from each spot (Face, u, v) up, standing .14 out of the face (or of a panel n0 proud of it)"""
    lz = [[0, -cell * .8], [cell * .5, 0], [0, cell * .8], [-cell * .5, 0]]
    lz = [[r4(u), r4(v + cell * .8)] for u, v in [[0, -cell * .8 * .82], [cell * .5 * .82, 0], [0, cell * .8 * .82], [-cell * .5 * .82, 0]]]
    pl = []
    nu, nv = max(1, int(w // cell)), max(1, int(h // (cell * .8)))
    for f, u0, v0 in spots:
        for i in range(nu):
            for j in range(nv):
                if (i + j) % 2: continue
                pl.append(f.at(u0 - w / 2 + cell * (i + .5), v0 + cell * .8 * j - cell * .8 * .2, n0))
    return D.add(name, {"type": "sweep", "profile": lz, "path": [[0, 0, -.05], [0, 0, .14]], "step": 1.0, "at": pl},
                 about or "the SEBKA: the carved lozenge net of the Almohad minarets")


def tiled_eave(D, name, runs, depth=2.2, pitch=27, beam=.4, about=None):
    """a green-tiled EAVE along wall heads: each run (Face, L, v) -- a cedar beam `beam` tall standing out `depth`, and on
    it a shed roof of glazed tiles falling outward. One part per length (instanced)."""
    names, by = [], {}
    for f, L, v in runs:
        by.setdefault(r4(L), []).append((f, v))
    for k, (L, fs) in enumerate(sorted(by.items())):
        nm = f"{name} {k + 1}" if len(by) > 1 else name
        names.append(D.add(nm + " beam", {"type": "box", "width": L, "length": r4(depth), "height": beam, "cantilever": r4(depth + .2),
                                          "at": [f.at(0, v, depth / 2 - .05) for f, v in fs]},
                           (about or "the green-tiled eave on its cedar beam along the wall's head") if k == 0 else None))
        names.append(D.add(nm, {"type": "roof", "form": "shed", "width": r4(depth), "length": L, "pitch": pitch, "overhang": .15,
                                "at": [f.at(0, v + beam, depth / 2 - .05, Q) for f, v in fs]}))
    return names


def stepped_merlons(D, name, runs, t=.5, h=.9, step=1.4, mh=1.1, mw=None, about=None):
    """the MAGHREB's merlons along lines: each run (Face, L, v, n) -- a parapet L long, t thick, h tall standing `n` out
    of the face's plane (n < 0: inside its wall's head), and on it a merlon every `step`: three tiers narrowing upward
    (mw wide, then .7 and .45 of it; together mh tall) under a pointed pyramid cap. Returns the part names."""
    mw = mw or step * .55
    par, tiers, caps = [], [[], [], []], []
    hs = (mh * .45, mh * .3, mh * .25)
    for f, L, v, n in runs:
        par.append(f.at(0, v, n))
        m = max(1, int(L // step)); u0 = -(m - 1) * step / 2
        for i in range(m):
            y = v + h
            for k in range(3):
                tiers[k].append(f.at(u0 + i * step, y, n)); y += hs[k]
            caps.append(f.at(u0 + i * step, y, n))
    names = [D.add(f"{name} parapet", {"type": "box", "width": r4(runs[0][1]), "length": t, "height": h, "at": par},
                   about or "the stepped merlons of the Maghreb: three tiers and a pointed cap") if len({r4(r[1]) for r in runs}) == 1 else None]
    if names[0] is None:
        names = [D.add(f"{name} parapet {k + 1}", {"type": "box", "width": r4(r[1]), "length": t, "height": h, "at": [par[k]]},
                       (about or "the stepped merlons of the Maghreb: three tiers and a pointed cap") if k == 0 else None) for k, r in enumerate(runs)]
    for k, frac in enumerate((1.0, .7, .45)):
        names.append(D.add(f"{name} tier {k + 1}", {"type": "box", "width": r4(mw * frac), "length": r4(t * (1.0 if k == 0 else .85)), "height": r4(hs[k]), "at": tiers[k]}))
    names.append(D.add(f"{name} caps", {"type": "roof", "form": "pyramid", "width": r4(mw * .45), "length": r4(t * .85), "pitch": 62, "overhang": 0, "at": caps}))
    return names


def sebka_net(D, name, spots, w, h, a=2.0, b=None, t=.22, n0=0.0, about=None):
    """the SEBKA as the minarets carve it: an INTERLACED NET of lozenges a wide and b tall (b = 1.6 a), raised strands
    t thick, filling w x h from each spot (Face, u, v) up, standing .14 out of the face (or of a panel n0 proud of it).
    Drawn as chevrons -- each lozenge's two upper edges -- on the staggered lattice: their feet meet, and the row below
    closes every lozenge. One instanced part; 20 triangles a chevron."""
    b = b or a * 1.6
    chev = [[-a / 2, -t / 2], [0, b / 2 - t / 2], [a / 2, -t / 2], [a / 2, t / 2], [0, b / 2 + t / 2], [-a / 2, t / 2]]
    pl = []
    rows = int((h - b / 2) // (b / 2)) + 1
    for f, u0, v0 in spots:
        for j in range(rows):
            off = (j % 2) * a / 2
            m = int((w - off) // a)
            us = [-w / 2 + off + a / 2 + a * i for i in range(m)]
            for u in us:
                if u + a / 2 > w / 2 + 1e-6: continue
                pl.append(f.at(u0 + u, v0 + j * b / 2, n0))
    return D.add(name, {"type": "sweep", "profile": [[r4(u), r4(v)] for u, v in chev], "path": [[0, 0, -.05], [0, 0, .14]], "step": 1.0, "at": pl},
                 about or "the SEBKA: the interlaced lozenge net of the Almohad minarets, raised strands of carved stone")


def lotus_fountain(D, name, places, r=1.1, h=1.2, basin=None, about=None, sides=12, petals=8):
    """a LOTUS FOUNTAIN at each place [x, y, z, yaw]: a fluted stem rising from a star-shaped basin (`basin` its radius;
    None: no basin), opening into a flower of petals -- the ablution hall's fountains. Returns the part names."""
    names = []
    if basin:
        from kit import star_plan
        names.append(D.add(f"{name} basins", {"type": "prism", "plan": {"points": star_plan(8, basin, basin * .82)}, "height": .45, "flatRoof": True,
                                              "at": places}, about and "their star-shaped basins"))
    y0 = .45 if basin else 0
    st = [[p[0], r4(p[1] + y0), p[2], p[3]] for p in places]
    names.append(D.add(f"{name} stems", {"type": "column", "radius": r4(r * .18), "height": r4(h * .55), "sides": 8, "at": st},
                       about or "the lotus fountains: a stem and an open flower of stone"))
    secs, n = [], 4
    for k in range(n + 1):
        t = k / n
        rad = r * (.18 + .82 * math.sin(t * math.pi / 2) ** 1.4)
        secs.append({"s": r4(h * .45 * t), "a": r4(rad), "b": r4(rad), "n": 2.0})
    names.append(D.add(f"{name} flowers", {"type": "loft", "axis": "y", "sides": sides, "sections": secs,
                                           "at": [[p[0], r4(p[1] + h * .55), p[2], p[3]] for p in st]}))
    # the petals: eight lobes round the flower's lip
    pet = []
    for p in st:
        for j in range(petals):
            a = p[3] + 2 * math.pi * j / petals
            pet.append([r4(p[0] + r * .82 * math.sin(a)), r4(p[1] + h * .55 + h * .3), r4(p[2] + r * .82 * math.cos(a)), r4(a)])
    names.append(D.add(f"{name} petals", {"type": "sweep", "profile": [[-r * .22, 0], [r * .22, 0], [r * .16, r * .3], [0, r * .42], [-r * .16, r * .3]],
                                          "path": [[0, 0, -.04], [0, 0, .04]], "step": 1.0, "at": pet}))
    return names


def _wall(D, name, f, L, h, t, openings, about=None, **kw):
    """a `wall` L long CENTRED on a Face's line (its outside the face's normal), t thick"""
    yaw = f.yaw
    x, z = f.xz(0, t / 2)
    return D.add(name, {"type": "wall", "width": r4(L), "height": r4(h), "thickness": r4(t), "glass": False, "openings": openings,
                        "at": [[r4(x), r4(f.y0), r4(z), r4(yaw)]], **kw}, about)


def arcade_ops(L, bay, w, spr, spread=.55, over=.45, end=None, skip=()):
    """the openings of an arcade L long: arches w wide every `bay`, centred, springing at spr (`skip`: their indices to
    leave out)"""
    n = max(1, int((L - (end or 0) * 2 + (bay - w)) // bay))
    u0 = L / 2 - (n - 1) * bay / 2
    return [{"at": r4(u0 + bay * i), "width": r4(w), "sill": 0, "springing": r4(spr), "head": brise(spread, over)}
            for i in range(n) if i not in skip], n


def riwaq(D, name, a, b, inside, depth, h, y0=0.0, bay=5.0, w=3.6, spr=7.0, t=.9, doors=(), door_w=3.0, door_s=4.5,
          roof_pitch=24, ceiling=None, about=None, ends=0.0, blind=True):
    """A GALLERY (riwaq) along a court: its court face on the line a -> b (x, z), the court toward the point `inside`;
    `depth` deep to the back wall, `h` to the roof deck. The arcade of pointed horseshoe arches on the court side, a back
    wall with doors at `doors` (distances along a -> b), the cedar ceiling (a slab, its top the roof's foot) and a
    green-tiled hip roof over it. `ends` shortens it at both ends (where pavilions stand). Returns (names, back face)."""
    f = face_on(a, b, y0, toward=None)
    # the court face looks INTO the court: its outward normal toward `inside`
    nx, nz = f.s, f.c
    mx, mz = f.cx, f.cz
    if (inside[0] - mx) * nx + (inside[1] - mz) * nz < 0:
        f = Face(f.cx, f.cz, f.yaw + math.pi, y0, f.L)
    L = f.L - 2 * ends
    ops, n = arcade_ops(L, bay, w, spr)
    names = [_wall(D, f"{name} arcade", f, L, h, t, ops, about or "the gallery's arcade of pointed horseshoe arches toward the court")]
    # the back wall: the court face's line moved `depth` back, looking out
    bx, bz = f.xz(0, -depth)
    fb = Face(bx, bz, f.yaw + math.pi, y0, L)
    dops = [{"at": r4(L * d), "width": door_w, "sill": 0, "springing": door_s, "head": brise()} for d in doors]   # (doors: fractions of its length)
    names.append(_wall(D, f"{name} back", fb, L, h, t, dops))
    if blind:   # the back wall's outside answers the arcade: blind arches, where no door is
        bl = [fb.at(o["at"] - L / 2, 0, t / 2) for o in ops if all(abs((o["at"] - L / 2) - (L * d - L / 2)) > bay * .6 for d in doors)]
        if bl:
            names.append(D.add(f"{name} blind arches", {"type": "sweep", "profile": brise_outline(w, spr + brise_crown(w)), "path": [[0, 0, -.1], [0, 0, .12]],
                                                        "step": 1.0, "at": bl}))
    # ceiling deck between the walls' inner faces, then the roof
    cx, cz = f.xz(0, -depth / 2)
    names.append(D.add(f"{name} deck", {"type": "box", "width": r4(L), "length": r4(depth - t), "height": .5, "at": [[r4(cx), r4(y0 + h - .5), r4(cz), r4(f.yaw)]]},
                       None))
    names.append(D.add(f"{name} roof", {"type": "roof", "form": "hip", "width": r4(L + .6), "length": r4(depth + t + .6), "pitch": roof_pitch, "overhang": 0,
                                        "at": [[r4(cx), r4(y0 + h), r4(cz), r4(f.yaw)]]}, None))
    return names, fb


def colonnade(D, name, path, width, h, y0=0.0, bay=4.2, w=3.2, spr=4.6, t=.7, pitch=18, about=None):
    """A COVERED WALK along a polyline `path` [(x, z), ...]: on each segment two arcades `width` apart (pointed
    horseshoe arches `w` wide every `bay`, springing at `spr`), a deck over them `h` up, a low green-tiled hip roof;
    each segment its own parts. Returns the names."""
    names = []
    for k in range(len(path) - 1):
        a, b = path[k], path[k + 1]
        f = face_on(a, b, y0)
        L = f.L
        ops, _ = arcade_ops(L, bay, w, spr)
        for sgn, side in ((1, "a"), (-1, "b")):
            mx, mz = f.xz(0, sgn * width / 2)
            fs = Face(mx, mz, f.yaw if sgn > 0 else f.yaw + math.pi, y0, L)
            names.append(_wall(D, f"{name} {k + 1}{side}", fs, L, h, t, ops,
                               (about or "the esplanade's arcades: covered walks of pointed horseshoe arches") if k == 0 and side == "a" else None))
        names.append(D.add(f"{name} {k + 1} deck", {"type": "box", "width": r4(L), "length": r4(width + t), "height": .45,
                                                     "at": [[r4(f.cx), r4(y0 + h), r4(f.cz), r4(f.yaw)]]}))
        names.append(D.add(f"{name} {k + 1} roof", {"type": "roof", "form": "hip", "width": r4(L + 1.0), "length": r4(width + t + 1.0), "pitch": pitch,
                                                     "overhang": 0, "at": [[r4(f.cx), r4(y0 + h + .45), r4(f.cz), r4(f.yaw)]]}))
    return names
