"""TIMURID AND SHAYBANID PIECES shared by the generators (2026-12-22, written for registan.py; for the Bukhara and
Samarkand madrasas -- Mir-i-Arab, Kukeldash, Bibi-Khanym, Gur-e-Amir's portal, Shah-i-Zinda's pishtaqs -- or any
Central Asian court building). All of it is made of the engine's own parts and components (`portal`, `iwan`,
`range`, `enclosure`, `dome` + `ribs`), placed in a FRAME of the building's own:

    Frame(X, Z, yaw)                 a building's frame: its FACADE on local z = 0 looking +z, the building behind (-z),
                                     x across it; .w(lx, lz) world (x, z); .at(lx, y, lz, dyaw) a placement
  OUTLINES (sweep profiles, [u, v] with v up)
    pointed_outline(a, s, spread)    a pointed (two-centred) opening's outline, half-width a, springing s
    pointed_band(a, b, s, spread)    the BAND b wide framing such an arch down to its feet (the epigraphic band)
    panel(add, name, F, pts, cx, cy, z, t, flip)   a flat figure stood proud of a face (mosaic beasts, suns, mihrabs)
  THE PISHTAQ
    pishtaq(add, name, F, lx, front, W, H, w, s, D, ...)   the great rectangular frame round a pointed IWAN: the
                                     `portal` frame, the iwan's half cylinder and semidome (a door through its back, or
                                     blind), the stalactite cells under the hood, the ALFIZ (the inscription band round
                                     the frame), the band round the arch, the slim corner shafts, a wall closing the
                                     arch's tunnel behind the iwan -> dict of part names by role (for the finish)
  DOMES AND MINARETS
    melon_dome(add, name, places, R, Hd, ...)   the RIBBED MELON DOME on its tall drum, the kufic girdle round the drum's head
                                     (kit.ribbed_dome under it)
    bannai_minaret(add, name, x, z, h, r, ...)  the banna'i MINARET: plinth, tapering shaft girdled by inscription bands,
                                     two tiers of muqarnas corbelling under a gallery, the lantern and its cap -- every part
                                     tipped by `lean` degrees (Samarkand's minarets lean)
    guldasta(...)                    the short corner turret (guldasta): bannai_minaret with a small ribbed dome on top
  THE MADRASA
    madrasa(add, key, F, M)          a madrasa round its court: the pishtaq and the vestibule behind it, the facade wings
                                     (lecture halls behind them), two storeys of HUJRA cells round the court as `range`s
                                     broken by the IWANS on the axes, a hall behind any iwan (mosque), the court's paving,
                                     the corner minarets -> dict of part names by role
  band_polygon(path, widths)         a range's band (the outline range.js mitres) -- for a roof over a range left unwalked
"""
import math
from kit import r4, POINTED, muqarnas, muqarnas_box, ribbed_dome, side_away, tiles, onion_h, split


class Frame:
    """a building's own frame: its facade on local z = 0 facing +z, the building behind it (-z)"""
    def __init__(self, X, Z, yaw, facing=None):
        self.X, self.Z, self.yaw, self.facing = X, Z, yaw, facing
        self.c, self.s = math.cos(yaw), math.sin(yaw)
    def w(self, lx, lz): return (r4(self.X + lx * self.c + lz * self.s), r4(self.Z - lx * self.s + lz * self.c))
    def at(self, lx, y, lz, dyaw=0.0): x, z = self.w(lx, lz); return [x, r4(y), z, r4(self.yaw + dyaw)]
    def dir(self, dx, dz): return [r4(dx * self.c + dz * self.s), r4(-dx * self.s + dz * self.c)]


# ---- outlines ------------------------------------------------------------------------------------------------------
def _arc(a, s, spread, n, R_add=0.0):
    """the right half of a two-centred pointed arch over half-width a (centres `spread` * a off the axis), radius grown by
    R_add: points from the springing on the right up to the crown, [u, v]"""
    d = spread * a; R = a + d + R_add
    th_c = math.acos(min(1.0, d / R))
    return [(R * math.cos(th_c * k / n) - d, s + R * math.sin(th_c * k / n)) for k in range(n + 1)]


def _cw(pts):
    """clockwise in (u, v) -- the winding the sweeps here are written in (the shoelace sum negative)"""
    sa = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if sa < 0 else pts[::-1]


def pointed_outline(a, s, spread=.5, n=8):
    """a pointed opening's outline, half-width a, from its foot (v 0) to the springing s and the crown"""
    r = _arc(a, s, spread, n)
    right = [(a, 0.0)] + r[:-1]
    left = [(-u, v) for u, v in reversed(r[:-1])] + [(-a, 0.0)]
    return [[r4(u), r4(v)] for u, v in _cw(right + [(0.0, r[-1][1])] + left)]


def pointed_band(a, b, s, spread=.5, n=8):
    """the band b wide round a pointed arch of half-width a, carried down to its feet: a U-shaped outline"""
    o, i = _arc(a, s, spread, n, b), _arc(a, s, spread, n)
    outer = [(o[0][0], 0.0)] + o + [(-u, v) for u, v in reversed(o[:-1])] + [(-o[0][0], 0.0)]
    inner = [(-a, 0.0)] + [(-u, v) for u, v in i] + list(reversed(i[:-1])) + [(a, 0.0)]
    return [[r4(u), r4(v)] for u, v in _cw(outer + inner)]


def niche_frame(a, s, b=.45, top=.7, spread=.5, n=6):
    """the FRAME of a pointed niche (half-width a, springing s over its foot) as one flat outline: a rectangle b wider than
    it each side, up to `top` over the band round the crown, with the niche's outline cut out of it from the foot"""
    r = _arc(a, s, spread, n)
    Ht = r[-1][1] + b + top
    inner = [(a, 0.0)] + r[:-1] + [(0.0, r[-1][1])] + [(-u, v) for u, v in reversed(r[:-1])] + [(-a, 0.0)]
    return [[r4(u), r4(v)] for u, v in _cw([(-(a + b), 0.0), (-(a + b), Ht), (a + b, Ht), (a + b, 0.0)] + inner)]


def panel(add, name, F, pts, cx, cy, z, t=.14, flip=False, about=None):
    """a flat figure stood proud of a face of frame F: the outline `pts` ([u, v], v up) at (cx, cy) on the face at local
    depth z, `t` thick, mirrored if `flip`"""
    # (a sweep carries the outline as its profile along a short path out of the face: u is to the RIGHT of the way it
    # runs -- running out of the face (+z local) that is local -x -- so an outline facing +u faces local -x)
    prof = [[r4(-u if flip else u), r4(v)] for u, v in _cw(list(pts))]
    if flip: prof = prof[::-1]
    a, b = F.w(cx, z - .02), F.w(cx, z + t)
    d = {"type": "sweep", "path": [[a[0], r4(cy), a[1]], [b[0], r4(cy), b[1]]], "step": 1.0, "profile": prof}
    return add(name, {**d, "_about": about} if about else d)


# ---- the pishtaq ---------------------------------------------------------------------------------------------------
def iwan_door(w, it):
    """the width of the door the `portal` component cuts through its iwan's back (its own default)"""
    return min(3.2, (w / 2 + it) * .5 - .25)


def pishtaq(add, name, F, lx, front, W, H, w, s, D, it=.7, spread=.5, dyaw=0.0, door=True, closer=True, shaft=.55,
            alfiz=1.0, alfiz_in=1.6, arch_band=.55, proud=.14, tiers=None, cell=.075, door_w=None, door_frame=False, about=None):
    """the PISHTAQ: the rectangular frame `W` wide, `H` tall, `D` deep, its face at local depth `front` of frame F (turned
    `dyaw` from F's facing: pi/2 faces +lx), its middle at `lx`; the pointed iwan `w` wide springing at `s` with the
    half dome and its muqarnas; the alfiz band `alfiz` wide `alfiz_in` in from the frame's sides and its top, the band
    round the arch, slim corner shafts (0: none); the iwan's back with a door (`door`) or blind, and a wall closing the
    arch's tunnel behind it (`closer`). Returns {"frame": [...], "iwan": [...], "muq": [...], "bands": [...], "back": [...]}"""
    sn, c = math.sin(dyaw), math.cos(dyaw)
    fx, fz = lx, front                               # the face's middle, in F
    nx, nz = sn, c                                   # the pishtaq's facing in F's local frame
    ux, uz = c, -sn                                  # across it (its own +x)
    bx, bz = fx - nx * D, fz - nz * D                # its back plane's middle
    def loc(u, v): return bx + ux * u + nx * v, bz + uz * u + nz * v
    def at(u, y, v, extra=0.0): x, z = loc(u, v); return F.at(x, y, z, dyaw + extra)
    out = {"frame": [], "iwan": [], "muq": [], "bands": [], "back": []}
    build = ["frame", "iwan"] if door else ["frame"]
    params = {"W": W, "Hh": H, "D": D, "w": w, "s": s, "spread": spread, "it": it}
    dw = door_w or iwan_door(w, it)                 # (the door through the iwan's back: the component's own width unless given)
    if door_w: params["door"] = door_w
    if shaft:
        build += ["shafts", "shaft caps"]; params.update({"sr": shaft, "sh": r4(H + .5)})
    add(name, {"type": "component", "use": "components/portal", "params": params, "build": build, "at": [at(0, 0, 0)]},
        about=about)
    out["frame"].append(name)
    if not door:                                     # (the iwan's back blind: the half cylinder and hood, no door)
        add(f"{name} iwan", {"type": "component", "use": "components/iwan", "params": {"w": w, "s": s, "spread": spread, "t": it},
                             "build": ["back", "back blind", "hood"], "at": [at(0, 0, w / 2 + it)]})
        out["iwan"].append(f"{name} iwan")
    X, Z = F.w(*loc(0, 0))
    # (the cells `cell` * w across -- small, so the hood reads as stepping back into the half dome, not as a ledge)
    add(f"{name} muqarnas", muqarnas_box(w * cell / .1, muqarnas(X, Z, F.yaw + dyaw, w, s, it, tiers)))
    out["muq"].append(f"{name} muqarnas")
    if closer:                                       # (the arch's tunnel runs right through the frame: shut behind the iwan)
        crown = s + w / 2 * math.sqrt(1 + 2 * spread)
        t = r4(min(.6, it * .85))                    # (as thick as fits behind the half cylinder's middle)
        d = {"type": "wall", "width": r4(w + .1), "height": r4(crown + .1), "thickness": t, "glass": False, "at": [at(0, 0, t)]}
        if door:
            d["openings"] = [{"at": r4((w + .1) / 2), "width": r4(dw), "sill": 0, "springing": r4(s * .45),
                              "head": {"profile": "pointed", "spread": spread}}]
        add(f"{name} back", d)
        out["back"].append(f"{name} back")
    if door and door_frame:                          # the door's tiled frame on the iwan's back, so it reads as the way in
        n_ = 4 * max(3, min(4, math.floor(math.pi * (w / 2 + it) / (2 * (dw + .2)))))
        v0 = (w / 2 + it) - (w / 2) * math.cos(math.pi / n_) + .01
        G = Frame(*F.w(bx, bz), F.yaw + dyaw)
        panel(add, f"{name} door frame", G, niche_frame(dw / 2, s * .45, b=.55, top=.8), 0.0, 0.0, v0, t=.08,
              about="the door's frame on the iwan's back")
        out["bands"].append(f"{name} door frame")
    if alfiz:                                        # the ALFIZ: the inscription band framing the arch on the face
        zf = D + proud / 2
        add(f"{name} alfiz", {"type": "box", "width": alfiz, "length": proud, "height": r4(H - alfiz_in),
                              "at": [at(-(W / 2 - alfiz_in - alfiz / 2), 0, zf), at(W / 2 - alfiz_in - alfiz / 2, 0, zf)]},
            about="the inscription band framing the arch")
        add(f"{name} alfiz lintel", {"type": "box", "width": r4(W - 2 * alfiz_in), "length": proud, "height": alfiz,
                                     "at": [at(0, H - alfiz_in - alfiz, zf)]})
        out["bands"] += [f"{name} alfiz", f"{name} alfiz lintel"]
    if arch_band:                                    # the band round the arch itself, down to its feet
        pts = pointed_band(w / 2, arch_band, s, spread)
        a_, b_ = loc(0, D - .02), loc(0, D + proud)
        A, B = F.w(*a_), F.w(*b_)
        add(f"{name} arch band", {"type": "sweep", "path": [[A[0], 0, A[1]], [B[0], 0, B[1]]], "step": 1.0, "profile": pts})
        out["bands"].append(f"{name} arch band")
    return out


# ---- domes and minarets ----------------------------------------------------------------------------------------------
def melon_dome(add, name, places, R, Hd, band=1.6, band_out=.12, about=None, **kw):
    """the RIBBED MELON DOME on its tall drum (kit.ribbed_dome), and the girdle of kufic script round the drum's head --
    `band` tall, standing `band_out` proud. Returns (drum parts, dome parts, the tip over the places' y)"""
    drum, dome, top = ribbed_dome(add, name, places, R, Hd, about=about, **kw)
    rd = R + kw.get("drum_out", .35)
    add(f"{name} girdle", {"type": "prism", "plan": {"sides": 24, "radius": r4(rd + band_out)}, "height": band, "flatRoof": True,
                           "at": [[r4(p[0]), r4(p[1] + Hd - band - .5), r4(p[2]), 0] for p in places]})
    return [drum, f"{name} girdle"], dome, top


def bannai_minaret(add, name, x, z, h, r, top_r=None, base=1.2, lean=0.0, toward=(0.0, 1.0), bands=(.3, .55, .8),
                   gallery=True, cap="lantern", sides=16, about=None):
    """a banna'i MINARET at (x, z): an octagonal plinth `base` tall, the shaft `h` tall tapering from r to `top_r`,
    girdled by inscription bands at the fractions `bands` of its height; under its top two tiers of muqarnas cells
    corbelling out to a gallery with its parapet; over it a short lantern and a cap ("lantern": a flat cap; "dome": a small
    ribbed dome -- a guldasta). `lean` degrees toward `toward` (dx, dz), about its foot. Returns
    {"shaft": [...], "bands": [...], "muq": [...], "cap": [...], "dome": [...]}"""
    tr = top_r if top_r is not None else r * .82
    L = {"lean": {"deg": r4(lean), "toward": [r4(toward[0]), r4(toward[1])], "at": [r4(x), 0, r4(z)]}} if lean else {}
    out = {"shaft": [], "bands": [], "muq": [], "cap": [], "dome": []}
    def put(nm, d, role, ab=None):
        add(nm, {**d, **L, **({"_about": ab} if ab else {})}); out[role].append(nm)
    put(f"{name} plinth", {"type": "prism", "plan": {"sides": 8, "radius": r4(r * 1.22)}, "height": base, "flatRoof": True,
                           "at": [[r4(x), 0, r4(z), 0]]}, "shaft", about)
    put(f"{name} shaft", {"type": "column", "radius": r4(r), "height": r4(h), "taper": r4(tr / r), "sides": sides,
                          "at": [[r4(x), r4(base), r4(z), 0]]}, "shaft")
    rad = lambda y: r + (tr - r) * y / h               # (the shaft's radius at height y over its foot)
    for k, f in enumerate(bands):
        y = h * f
        # (a ring reaching well into the shaft: a leaning band's underside then lies partly inside it, and bears)
        put(f"{name} band {k + 1}", {"type": "ring", "count": sides, "rOuter": r4(rad(y) + .06), "rInner": r4(rad(y) * .7), "height": .9,
                                     "solid": True, "place": [[r4(x), r4(base + y), r4(z), 0]]}, "bands")
    yb = base + h
    if gallery:
        bw = max(.55, tr * .4)
        cells = []
        for k, (f, dy, n) in enumerate(((.38, -1.05, 12), (.72, -.55, 16))):
            for i in range(n):
                a = 2 * math.pi * (i + .5 * k) / n; rr = tr + bw * f
                cells.append([r4(x + rr * math.sin(a)), r4(yb + dy), r4(z + rr * math.cos(a)), r4(a)])
        put(f"{name} corbel", {"type": "column", "radius": r4(tr), "height": 1.1, "taper": r4((tr + bw) / tr), "sides": sides,
                               "at": [[r4(x), r4(yb - 1.1), r4(z), 0]]}, "muq")
        put(f"{name} muqarnas", {"type": "box", "width": r4(.5 * tr / 1.9), "length": .42, "height": .5, "at": cells}, "muq",
            "the muqarnas cells corbelling out under the gallery")
        put(f"{name} gallery", {"type": "column", "radius": r4(tr + bw), "height": .3, "sides": sides,
                                "at": [[r4(x), r4(yb), r4(z), 0]]}, "cap")
        put(f"{name} parapet", {"type": "ring", "count": sides, "rOuter": r4(tr + bw), "rInner": r4(tr + bw - .15), "height": .9,
                                "solid": True, "place": [[r4(x), r4(yb + .3), r4(z), 0]]}, "cap")
    lr = tr * .7
    lh = 2.6 if cap == "lantern" else 1.6
    put(f"{name} lantern", {"type": "column", "radius": r4(lr), "height": lh, "sides": sides, "at": [[r4(x), r4(yb + .3), r4(z), 0]]}, "shaft")
    if cap == "lantern":
        put(f"{name} cap", {"type": "column", "radius": r4(lr * 1.12), "height": .3, "sides": sides,
                            "at": [[r4(x), r4(yb + .3 + lh), r4(z), 0]]}, "cap")
    else:
        put(f"{name} dome", {"type": "dome", "radius": r4(lr * 1.05), "thickness": 0, "sides": 12,
                             "head": {"profile": "onion", "bulge": 1.1, "neck": .5}, "at": [[r4(x), r4(yb + .3 + lh), r4(z), 0]]}, "dome")
    return out


def guldasta(add, name, x, z, h, r, **kw):
    """a GULDASTA: the short corner turret of a facade, a small ribbed dome on its lantern"""
    return bannai_minaret(add, name, x, z, h, r, top_r=r * .9, bands=(.5,), cap="dome", **kw)


# ---- the range's band ------------------------------------------------------------------------------------------------
def band_polygon(path, widths):
    """the outline of a band along `path` ([x, z] points), widths[i] across segment i, mitred at the folds (as range.js
    draws a range's walls): the left side out, then the right side back"""
    n = len(path)
    def offs(sign):
        lines = []
        for i in range(n - 1):
            (x0, z0), (x1, z1) = path[i], path[i + 1]
            L = math.hypot(x1 - x0, z1 - z0); ex, ez = (x1 - x0) / L, (z1 - z0) / L
            nx, nz = -ez * sign, ex * sign; h = widths[i] / 2
            lines.append(((x0 + nx * h, z0 + nz * h), (ex, ez)))
        pts = [lines[0][0]]
        for i in range(1, n - 1):
            (p, e), (q, f) = lines[i - 1], lines[i]
            den = e[0] * f[1] - e[1] * f[0]
            t = ((q[0] - p[0]) * f[1] - (q[1] - p[1]) * f[0]) / den
            pts.append((p[0] + e[0] * t, p[1] + e[1] * t))
        (p, e) = lines[-1]; (x1, z1) = path[-1]; h = widths[-1] / 2
        pts.append((x1 + (-e[1] * sign) * h, z1 + (e[0] * sign) * h))
        return pts
    return [[r4(x), r4(z)] for x, z in offs(1) + offs(-1)[::-1]]


# ---- the madrasa -----------------------------------------------------------------------------------------------------
NICHE = lambda sill, spr, every=4.2, w=2.4: {"every": every, "width": w, "end": 1.2, "sill": sill, "springing": spr, "head": POINTED}


def madrasa(add, key, F, M):
    """A MADRASA round its court, in frame F (its facade on local z = 0, x across, the court behind). M:
      W, Dp            the outer width and depth; `H` the facade wings' height, `Hc` the court ranges'
      court            (x0, x1, z0, z1): the court's edges in F (z0 the front edge, nearer the facade, z1 the back)
      outer            (x0, x1, zb): where the cell ranges' outer walls stand (default the outline's); `facade`
                       (x0, x1): where the facade's wings end (default outer's)
      portal           {W, H, w, s, out, D}: the square's pishtaq, `out` proud of the facade, `D` deep in all
      entrance         {w, s, H, D}: the iwan on the court's front side, as wide as the portal, its door to the vestibule
      iwans            {"left"|"right"|"back": {W, H, w, s, D, proj, door}}: the court's iwans on the axes; `D` deep
                       (the band's depth, by default: blind, its back the outer wall), `proj` proud of the court's face
      halls            [{name, rect: (x0, z0, x1, z1), H, door: (face, at), dome?}]: halls behind an iwan (a mosque)
      wings            {"face": openings tiers for the facade, "dome": (R, Hd) -- a melon dome over each wing hall}
      vestibule_h      the vestibule's height; `cell_face` the court's two tiers; `out_face` the ranges' outer faces
      minarets         [(lx, lz, h, r, kind, lean, toward(lx, lz))]: kind "minaret" | "guldasta"
    Returns {role: [part names]}: frame, iwan, muq, bands, back, tiles (faces in banna'i), brick, roofs, domes, drums,
    minarets, minaret_bands, minaret_muq, minaret_caps, floors"""
    R = {k: [] for k in ("frame", "iwan", "muq", "bands", "back", "tiles", "brick", "roofs", "domes", "drums", "minarets",
                         "minaret_bands", "minaret_muq", "minaret_caps", "floors", "halls", "faces", "plinths", "wing_frames")}
    def merge(d, pre=""):
        for k, v in d.items(): R[pre + k].extend(v)
    W, Dp, H, Hc = M["W"], M["Dp"], M["H"], M["Hc"]
    cx0, cx1, cz0, cz1 = M["court"]
    ox0, ox1, ozb = M.get("outer", (-W / 2, W / 2, -Dp))
    P, E = M["portal"], M["entrance"]
    PW = P["W"]
    # ---- the pishtaq on the square, and the vestibule behind it
    pt = pishtaq(add, f"{key} portal", F, 0.0, P["out"], PW, P["H"], P["w"], P["s"], P["D"], it=P.get("it", .7), shaft=P.get("shaft", .55),
                 door_w=P.get("door"), door_frame=P.get("door_frame", False),
                 about=P.get("about"))
    merge(pt); R["faces"].append(f"{key} portal")
    back0 = P["out"] - P["D"]
    et = pishtaq(add, f"{key} entrance iwan", F, 0.0, cz0, PW, E["H"], E["w"], E["s"], E["D"], dyaw=math.pi, shaft=0, alfiz_in=1.0,
                 about="the iwan on the court's front side: the way in from the vestibule")
    merge(et)
    back1 = cz0 + E["D"]                             # (its back plane: it faces -z, into the court)
    vd, vh = back0 - back1, M.get("vestibule_h", 10.0)
    pd, ed = P.get("door") or iwan_door(P["w"], P.get("it", .7)), iwan_door(E["w"], .7)
    side_door = {"at": 0, "width": 2.2, "sill": 0, "springing": 3.0, "head": POINTED}
    add(f"{key} vestibule", {"type": "enclosure", "plan": {"rect": [r4(PW), r4(vd)]}, "thickness": .8, "height": vh, "interior": True, "glass": False,
                             "faces": {"0": [{"at": 0, "width": r4(pd), "sill": 0, "springing": r4(P["s"] * .45), "head": POINTED}],
                                       "2": [{"at": 0, "width": r4(ed), "sill": 0, "springing": r4(E["s"] * .45), "head": POINTED}],
                                       "1": [side_door], "3": [side_door]},
                             "at": [F.at(0, 0, (back0 + back1) / 2)]},
        about="the vestibule between the pishtaq's iwan and the court, doors either side into the lecture halls")
    add(f"{key} vestibule roof", {"type": "box", "width": r4(PW), "length": r4(vd), "height": .5, "flatRoof": True,
                                  "at": [F.at(0, vh, (back0 + back1) / 2)]})
    R["brick"].append(f"{key} vestibule"); R["roofs"].append(f"{key} vestibule roof")
    # ---- the facade wings: a lecture hall (darskhana) behind each, from the facade back to the court's front edge
    WG = M.get("wings", {})
    for j, sx in enumerate((-1, 1)):
        fx0, fx1 = M.get("facade", (ox0, ox1))
        x0, x1 = (fx0, -PW / 2) if sx < 0 else (PW / 2, fx1)
        ww, wd, wc = x1 - x0, -cz0, (x0 + x1) / 2
        vz = (back0 + back1) / 2 - cz0 / 2            # the vestibule's door, from the wing's middle (z)
        inner = "1" if sx < 0 else "3"
        nm = f"{key} wing {j + 1}"
        add(nm, {"type": "enclosure", "plan": {"rect": [r4(ww), r4(wd)]}, "thickness": 1.0, "height": H, "interior": True, "glass": False,
                 "faces": {"0": WG.get("face", []), inner: [{**side_door, "at": r4(-vz if sx < 0 else vz)}],
                           "3" if sx < 0 else "1": M.get("side_face", [])},
                 "at": [F.at(wc, 0, cz0 / 2)]},
            about="the facade's wings: two storeys of arched niches, a lecture hall (darskhana) behind each" if j == 0 else None)
        add(f"{nm} roof", {"type": "box", "width": r4(ww), "length": r4(wd), "height": .5, "flatRoof": True, "at": [F.at(wc, H, cz0 / 2)]})
        R["tiles"].append(nm); R["roofs"].append(f"{nm} roof"); R["faces"].append(nm)
        if WG.get("frames", True) and WG.get("face"):
            # each niche of the facade in its tiled FRAME: the band round its arch and the spandrels up to a square head
            y0, places = 0.0, {}
            for tier in WG["face"]:
                o = tier["openings"]; L = ww - 2 * o.get("end", 1.2) - o["width"]
                n = int(L // o["every"] + 1e-9) + 1 if L >= 0 else 0
                key_ = (o["width"], o["springing"] - o["sill"])
                for i in range(n):
                    places.setdefault(key_, []).append(F.at(wc + (i - (n - 1) / 2) * o["every"], y0 + o["sill"], 0.0))
                y0 += tier.get("h", 0.0)
            for k, ((w_, s_), pl) in enumerate(sorted(places.items())):
                fn = f"{key} wing frames {j + 1}" + (f" {k + 1}" if k else "")
                add(fn, {"type": "sweep", "profile": niche_frame(w_ / 2, s_), "path": [[0, 0, -.02], [0, 0, .12]], "at": pl},
                    about="the niches' frames: the band round each arch, the spandrels in mosaic, under a square head" if j == 0 and k == 0 else None)
                R["wing_frames"].append(fn)
        if WG.get("dome"):
            DR, DH = WG["dome"]
            drums, dome, _ = melon_dome(add, f"{key} dome {j + 1}", [F.at(wc, H + .5, cz0 / 2)], DR, DH, band=WG.get("dome_band", 1.6),
                                        about="the lecture halls' ribbed melon domes on their tall drums" if j == 0 else None)
            R["drums"].extend(drums); R["domes"].extend(dome)
    # ---- the court's iwans on the axes, and the cell ranges between them
    I = M["iwans"]; zc = (cz0 + cz1) / 2
    xl, xr = (ox0 + cx0) / 2, (ox1 + cx1) / 2; bl, br = cx0 - ox0, ox1 - cx1
    zb, bb = (cz1 + ozb) / 2, cz1 - ozb
    for side, (lx, lz, dy, band) in {"left": (cx0, zc, math.pi / 2, bl), "right": (cx1, zc, -math.pi / 2, br), "back": (0.0, cz1, 0.0, bb)}.items():
        S = I[side]; proj = S.get("proj", 0.0); D = S.get("D", band + proj)
        nx, nz = math.sin(dy), math.cos(dy)
        o = pishtaq(add, f"{key} {side} iwan", F, lx + nx * proj, lz + nz * proj, S["W"], S["H"], S["w"], S["s"], D, dyaw=dy,
                    door=S.get("door", False), shaft=S.get("shaft", .4), alfiz_in=1.0, about=S.get("about"))
        merge(o)
    WL, WR, WB = I["left"]["W"], I["right"]["W"], I["back"]["W"]
    cf = M.get("cell_face", [{"h": r4(Hc * .5), "openings": NICHE(0, r4(Hc * .5 - 2.6), 3.6, 2.0)}, {"openings": NICHE(.6, r4(Hc * .5 - 2.8), 3.6, 2.0)}])
    of = M.get("out_face", {"every": 6.0, "width": 1.0, "end": 3.0, "sill": 5.0, "springing": 6.4, "head": POINTED})
    runs = [("left front", [[xl, cz0], [xl, zc + WL / 2]], [bl]),
            ("left back", [[xl, zc - WL / 2], [xl, zb], [-WB / 2, zb]], [bl, bb]),
            ("right back", [[WB / 2, zb], [xr, zb], [xr, zc - WR / 2]], [bb, br]),
            ("right front", [[xr, zc + WR / 2], [xr, cz0]], [br])]
    cc = (0.0, zc)
    PL = M.get("plinth", .45)
    for nm, path, widths in runs:
        wpath = [list(F.w(x, z)) for x, z in path]
        band = band_polygon(wpath, widths)
        # (on a PLINTH `PL` over the court's paving: the loggias' floors a step up from the court)
        add(f"{key} cells {nm} plinth", {"type": "prism", "plan": {"points": band}, "height": PL, "walked": True, "at": [[0, 0, 0, 0]]},
            about="the plinth the cells stand on, a step up from the court" if nm == "left front" else None)
        add(f"{key} cells {nm}", {"type": "range", "path": wpath, "width": widths if len(widths) > 1 else widths[0], "height": Hc, "thickness": .9,
                                  "side": side_away(wpath, F.w(*cc)), "faces": {"in": cf, "out": of}, "walk": False, "at": [[0, PL, 0, 0]]},
            about="two storeys of students' cells (hujras) round the court, each behind its arched loggia" if nm == "left front" else None)
        add(f"{key} cells {nm} roof", {"type": "prism", "plan": {"points": band}, "height": .5, "flatRoof": True,
                                       "at": [[0, Hc + PL, 0, 0]]})
        R["tiles"].append(f"{key} cells {nm}"); R["roofs"].append(f"{key} cells {nm} roof"); R["plinths"].append(f"{key} cells {nm} plinth")
    # ---- halls behind the iwans (a mosque), with their doors
    for hl in M.get("halls", []):
        x0, z0, x1, z1 = hl["rect"]; hw, hd = abs(x1 - x0), abs(z1 - z0); hc = ((x0 + x1) / 2, (z0 + z1) / 2)
        nm = f"{key} {hl['name']}"
        add(nm, {"type": "enclosure", "plan": {"rect": [r4(hw), r4(hd)]}, "thickness": hl.get("t", 1.0), "height": hl["H"], "interior": True,
                 "glass": False, "faces": hl.get("faces", {}), "at": [F.at(hc[0], 0, hc[1])]}, about=hl.get("about"))
        R["halls"].append(nm)
        holes = [hl["hole"]] if hl.get("hole") else []
        rects = [(a - hc[0], b - hc[1], c_ - hc[0], d - hc[1]) for a, b, c_, d in
                 tiles(min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1), holes)] if holes else [(-hw / 2, -hd / 2, hw / 2, hd / 2)]
        for k, (a, b, c_, d) in enumerate(rects):
            add(f"{nm} roof {k + 1}", {"type": "box", "width": r4(c_ - a), "length": r4(d - b), "height": .6, "flatRoof": True,
                                       "at": [F.at(hc[0] + (a + c_) / 2, hl["H"], hc[1] + (b + d) / 2)]})
            R["roofs"].append(f"{nm} roof {k + 1}")
    # ---- the paving under it all: the court, the iwans, the vestibule, the halls (the walls stand on it)
    xs = [-W / 2, W / 2, ox0, ox1, *M.get("facade", ())] + [v for hl in M.get("halls", []) for v in (hl["rect"][0], hl["rect"][2])]
    zs = [0.0, -Dp, ozb] + [v for hl in M.get("halls", []) for v in (hl["rect"][1], hl["rect"][3])]
    groups = {}
    for a, b, c_, d in split([(min(xs), min(zs), max(xs), max(zs))], 18.0):
        groups.setdefault((r4(c_ - a), r4(d - b)), []).append(F.at((a + c_) / 2, 0, (b + d) / 2))
    for k, ((gw, gl), places) in enumerate(sorted(groups.items())):
        nm = f"{key} paving" + (f" {k + 1}" if k else "")
        add(nm, {"type": "box", "width": gw, "length": gl, "height": .15, "walked": True, "at": places},
            about="the paving under the whole madrasa: the court, the iwans, the vestibule, the halls" if k == 0 else None)
        R["floors"].append(nm)
    # ---- the minarets
    for j, (lx, lz, h, r, kind, lean, tw) in enumerate(M.get("minarets", [])):
        x, z = F.w(lx, lz); d = F.dir(*tw)
        fn = bannai_minaret if kind == "minaret" else guldasta
        o = fn(add, f"{key} {kind} {j + 1}", x, z, h, r, lean=lean, toward=d,
               about=("its minarets in banna'i, inscription bands round them" if kind == "minaret" else "the corner turrets (guldastas)") if j == 0 else None)
        R["minarets"] += o["shaft"]; R["minaret_bands"] += o["bands"]; R["minaret_muq"] += o["muq"]; R["minaret_caps"] += o["cap"]; R["domes"] += o["dome"]
    return R
