# THE ROMAN TRIUMPHAL ARCH as a kit (2026-12-22, written for the Arch of Constantine; the Arch of Titus -- one passage --,
# Septimius Severus's and the Arc de Triomphe -- three, or one with cross passages -- are made of the same pieces):
#   - the BODY: one `wall` the arch's depth thick, its passages cut ROUND through it, each passage LINED: a `coffered-barrel`
#     (code/js/arch/assemble.js, the coffered vault, its feet the impost ledge) on two jamb linings, so the clear width is the
#     passage's own and the vault is coffered;
#   - the ARCHIVOLTS round each head on both faces (`arch` bands) and a KEYSTONE at each crown;
#   - the ORDER on both main faces: columns DETACHED on tall PEDESTALS (base, die, cap) before pilasters on the wall
#     (`out` > 0), or engaged half-columns (`out` 0); the ENTABLATURE with its cornice, broken forward over every column;
#   - the ATTIC: solid, or HOLLOW (an `enclosure` with a chamber in it) when a STAIR climbs to it -- a newel stair in a
#     shaft inside an end pier, a door into it from the end face, the shaft's top covered round the stair's hatch; its
#     ressaut strips over the columns with the PLINTHS for statues before them, and the attic cornice;
#   - optionally the INSCRIPTION panel in the attic's middle and relief PANELS either side.
# Frame: x along the faces, z through the passages (the arch is symmetric about z 0), y up; `Y0` the arch's foot.
# Returns a dict of the heights and lines a generator decorates by (the frieze band, roundels, statues are its own).
import math
from kit import r4, op, ROUND, wall_at, at

Q = math.pi / 2


def box(w, l, h, places, **kw):
    """a `box` w (x) by l (z) by h, each placement its foot's middle"""
    return {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": places, **kw}


def ring_rects(x0, z0, x1, z1, hole=None):
    """the rectangle (x0, z0, x1, z1) as rectangles round a rectangular HOLE (hx0, hz0, hx1, hz1) inside it -- a slab or
    an entablature over a stair shaft: up to four pieces (the full-width strips at -z and +z, the two between)"""
    if not hole: return [(x0, z0, x1, z1)]
    hx0, hz0, hx1, hz1 = hole
    out = [(x0, z0, x1, hz0), (x0, hz1, x1, z1), (x0, hz0, hx0, hz1), (hx1, hz0, x1, hz1)]
    return [r for r in out if r[2] - r[0] > 1e-6 and r[3] - r[1] > 1e-6]


def rect_boxes(D, name, rects, y, h, about=None, **kw):
    """box parts over rectangles (x0, z0, x1, z1) at foot height y: one part per size (instanced), named name, name 2..."""
    return D.slabs(name, rects, y, h, about=about, **kw)


def triumphal_arch(D, W, T, Y0, passages, YE, *, lining=.2, coffers=None, archivolt=(.5, .14), keystone=(.55, .9, .3),
                   columns=None, entab=1.4, cornice=.6, cornice_out=.3, attic=None, stair=None, inscription=None, panels=None,
                   prefix=""):
    """the arch on its foot Y0: W wide (x), T deep (z), the wall's top (the entablature's foot) at YE.
    passages: [(x, width, crown)] -- the crown's height over Y0. coffers: {width: (nu, nv)} by the passage's width, or
    None for plain vaults (nu round, nv along). archivolt (depth, projection); keystone (width, height, projection).
    (a coffers entry may be (nu, nv, steps): the coffers stepped in that many rings)
    columns: {"xs": [x...] (mirrored: the axes on the +x half), "r", "h" (base to abacus), "order", "out" (the axis's
    distance before the face; 0 engaged), "ped": (h, w) the pedestals}. attic: {"h", "inset", "wall" (hollow: its walls'
    thickness; 0 solid), "top" (its cornice's height), "plinth": (h, w) statue plinths over the columns}. stair: {"end": -1 / 1
    (the pier it climbs in), "w" (the shaft's width along x), "t" (its walls), "R" (the newel stair's radius), "door": (w, h)}.
    inscription: (w, h) in the attic's middle; panels: {"xs": [...] mirrored, "w", "h"} in the attic."""
    p = prefix
    A = D.add
    T2 = T / 2
    info = {"YE": YE, "passages": passages}
    # --- the STAIR SHAFT (in an end pier): the body wall stops at its inner side
    xl, xr = -W / 2, W / 2
    hole = None
    if stair:
        e, sw, st = stair["end"], stair["w"], stair["t"]
        xs0 = e * W / 2                       # the end face
        xs1 = xs0 - e * sw                    # the shaft's inner side (where the body wall begins)
        if e < 0: xl = xs1
        else: xr = xs1
        cx = (xs0 + xs1) / 2
        R = stair.get("R", (sw - 2 * st) / 2 - .02)
        sl = 2 * R + .1 + 2 * st                 # the shaft's length along z: a square well round the newel stair
        zs0, zs1 = -T2, -T2 + sl                 # against the -z face; the rest of the pier is solid
        hole = (min(xs0, xs1) + st, zs0 + st, max(xs0, xs1) - st, zs1 - st)
        dw, dh = stair.get("door", (.95, 2.3))
        A(p + "stair shaft", {"type": "enclosure", "plan": {"rect": [r4(sw), r4(sl)]}, "thickness": r4(st), "height": r4(YE - Y0), "glass": False,
                              "faces": {(3 if e < 0 else 1): [op(0, dw, 0, dh - dw / 2, ROUND, glass=False)]},
                              "at": [at(cx, Y0, (zs0 + zs1) / 2)]},
          about="the STAIR SHAFT inside the end pier, its door low in the end face")
        A(p + "pier", box(sw, T2 - zs1, YE - Y0, [at(cx, Y0, (zs1 + T2) / 2)]), about="the rest of the end pier, solid")
        info["shaft"] = (cx, hole, R)
    # --- the BODY and its passages
    Lb = xr - xl
    ops = [op(x - xl, w + 2 * lining, 0, crown - w / 2, ROUND, glass=False) for x, w, crown in passages]
    A(p + "body", {"type": "wall", "width": r4(Lb), "height": r4(YE - Y0), "thickness": r4(T), "at": [wall_at((xl + xr) / 2, Y0, 0, 0, T)],
                   "openings": ops},
      about="the BODY: brick and concrete faced with marble, the PASSAGES through it")
    sizes = {}
    for x, w, crown in passages: sizes.setdefault((w, crown), []).append(x)
    for k, ((w, crown), xs) in enumerate(sorted(sizes.items(), key=lambda s: -s[0][0])):
        nm = "central" if k == 0 and len(sizes) > 1 else ("side" if len(sizes) > 1 else "")
        nm = (nm + " " if nm else "")
        spr = Y0 + crown - w / 2
        nu, nv, cs = (tuple((coffers or {}).get(w, (0, 0))) + (1,))[:3]
        if nu:
            A(p + nm + "vault", {"type": "coffered-barrel", "radius": r4(w / 2), "thickness": r4(lining), "length": r4(T), "nu": nu, "nv": nv,
                                 "ku": 2, "depth": r4(lining * .75), "frame": .14, "steps": cs, "step": .08, "at": [at(x, spr, 0) for x in xs]},
              about=f"the {nm}passage's COFFERED VAULT, its feet the imposts" if k == 0 else None)
        else:
            A(p + nm + "vault", {"type": "coffered-barrel", "radius": r4(w / 2), "thickness": r4(lining), "length": r4(T), "nu": 0,
                                 "ku": 12, "at": [at(x, spr, 0) for x in xs]})
        A(p + nm + "jambs", box(lining, T, spr - Y0, [at(x + s * (w / 2 + lining / 2), Y0, 0) for x in xs for s in (-1, 1)]),
          about="the passage's jamb linings, up to the impost" if k == 0 else None)
        # the ARCHIVOLT on both faces and the KEYSTONE at the crown (each set 3 cm into the face it stands on: a back flush
        #  with the face would be two faces in one place, flickering)
        ad, ap = archivolt
        A(p + nm + "archivolts", {"type": "arch", "width": r4(w), "depth": r4(ad), "thickness": r4(ap + .06), "head": ROUND,
                                  "at": [at(x, spr, s * (T2 + ap / 2 - .03)) for x in xs for s in (-1, 1)]},
          about="the moulded ARCHIVOLTS round the heads" if k == 0 else None)
        kw, kh, kp = keystone
        kw, kh = kw * (1 if k == 0 else .8), kh * (1 if k == 0 else .8)
        A(p + nm + "keystones", box(kw, kp + .03, kh, [at(x, Y0 + crown - .05, s * (T2 + kp / 2 + .015)) for x in xs for s in (-1, 1)]),
          about="the KEYSTONES, a figure carved on each" if k == 0 else None)
        info.setdefault("spr", {})[w] = spr
    # --- the ORDER
    cols = []
    if columns:
        r, ch, out = columns["r"], columns["h"], columns.get("out", 0)
        ph, pw = columns.get("ped", (0, 0))
        xs = sorted({s * x for x in columns["xs"] for s in (-1, 1)})
        zc = T2 + out                                    # the columns' axes before each face
        cols = [(x, s * zc) for x in xs for s in (-1, 1)]
        info.update(cols=cols, zc=zc)
        if ph:
            fr = zc + pw / 2                             # the pedestal's front
            dd = fr - T2
            pl = lambda dz, y: [at(x, y, s * (T2 + (dd + dz) / 2)) for x in xs for s in (-1, 1)]
            A(p + "pedestal bases", box(pw + .3, dd + .15, .45, pl(.15, Y0)), about="the PEDESTALS: base, carved die, cap")
            A(p + "pedestal dies", box(pw, dd, ph - .9, pl(0, Y0 + .45)))
            A(p + "pedestal caps", box(pw + .3, dd + .15, .45, pl(.15, Y0 + ph - .45)))
            info["ped_die"] = (Y0 + .45, Y0 + ph - .45, pw, dd)
        yc = Y0 + ph
        for k, x in enumerate([x for x in xs if x > 0]):
            A(p + f"columns {k + 1}", {"type": "colonnade", "order": columns.get("order", "corinthian"), "count": 2, "spacing": r4(2 * x),
                                       "columnR": r, "height": r4(ch), "sides": columns.get("sides", 20), "base": {"h": .4, "r": r4(r * 1.35)},
                                       "at": [at(0, yc, s * zc) for s in (-1, 1)]},
              about="the free-standing COLUMNS on their pedestals" if k == 0 else None)
        if out > 0:
            A(p + "pilasters", box(1.0, .16, YE - yc, [at(x, yc, s * (T2 + .08)) for x in xs for s in (-1, 1)]),
              about="the pilasters on the wall behind the columns")
    # --- the ENTABLATURE, broken forward over the columns
    YC = YE + entab
    rect_boxes(D, p + "entablature", ring_rects(-W / 2, -T2, W / 2, T2, hole), YE, entab, about="the ENTABLATURE: architrave, frieze")
    rect_boxes(D, p + "cornice", ring_rects(-W / 2 - cornice_out, -T2 - cornice_out, W / 2 + cornice_out, T2 + cornice_out, hole), YC, cornice,
               about="its CORNICE")
    YA = YC + cornice
    info["YA"] = YA
    if cols:
        zc = info["zc"]
        dd = zc + .8 - T2
        A(p + "ressauts", box(1.6, dd, entab, [at(x, YE, (1 if z > 0 else -1) * (T2 + dd / 2)) for x, z in cols]),
          about="the entablature broken forward over each column")
        dd2 = dd + cornice_out
        A(p + "ressaut cornices", box(1.6 + 2 * cornice_out, dd2, cornice, [at(x, YC, (1 if z > 0 else -1) * (T2 + dd2 / 2)) for x, z in cols]))
    # --- the ATTIC
    if attic:
        ah, ai, aw, top = attic["h"], attic.get("inset", .2), attic.get("wall", 0), attic.get("top", .7)
        AW, AT = W - 2 * ai, T - 2 * ai
        if aw:
            A(p + "attic", {"type": "enclosure", "plan": {"rect": [r4(AW), r4(AT)]}, "thickness": r4(aw), "height": r4(ah), "glass": False,
                            "at": [at(0, YA, 0)]}, about="the ATTIC, hollow: a chamber inside it the stair climbs to")
        else:
            A(p + "attic", box(AW, AT, ah, [at(0, YA, 0)]), about="the ATTIC")
        A(p + "attic cornice", box(AW + .5, AT + .5, top, [at(0, YA + ah, 0)]), about="the attic's cornice, its roof")
        info.update(attic_top=YA + ah, top=YA + ah + top, attic_face=AT / 2, attic_x=AW / 2)
        if cols:
            zc = info["zc"]
            A(p + "attic ressauts", box(1.5, .35, ah, [at(x, YA, (1 if z > 0 else -1) * (AT / 2 + .175)) for x, z in cols]),
              about="the attic's strips over the columns")
            plh, plw = attic.get("plinth", (1.2, 1.4))
            fr = zc + .55
            d3 = fr - AT / 2 - .35
            A(p + "statue plinths", box(plw, d3, plh, [at(x, YA, (1 if z > 0 else -1) * (AT / 2 + .35 + d3 / 2)) for x, z in cols]),
              about="the PLINTHS over the columns, a statue on each")
            info["statues"] = [(x, YA + plh, (1 if z > 0 else -1) * (AT / 2 + .35 + d3 / 2)) for x, z in cols]
        yi = YA + ah / 2
        if inscription:
            iw, ih = inscription
            A(p + "inscription frames", box(iw + .5, .1, ih + .5, [at(0, yi - ih / 2 - .25, s * (AT / 2 + .05)) for s in (-1, 1)]),
              about="the INSCRIPTION's moulded frame")
            A(p + "inscriptions", box(iw, .1, ih, [at(0, yi - ih / 2, s * (AT / 2 + .15)) for s in (-1, 1)]), about="the INSCRIPTION")
        if panels:
            pw2, ph2 = panels["w"], panels["h"]
            pxs = [s * x for x in panels["xs"] for s in (-1, 1)]
            A(p + "attic panel frames", box(pw2 + .3, .08, ph2 + .3, [at(x, yi - ph2 / 2 - .15, s * (AT / 2 + .04)) for x in pxs for s in (-1, 1)]))
            A(p + "attic panels", box(pw2, .1, ph2, [at(x, yi - ph2 / 2, s * (AT / 2 + .13)) for x in pxs for s in (-1, 1)]),
              about="the RELIEF PANELS in the attic")
    # --- the STAIR in its shaft, up to the attic's floor: it fills the well, the hatch it arrives through
    if stair:
        cx, (hx0, hz0, hx1, hz1), R = info["shaft"]
        A(p + "stair", {"type": "spiral-stair", "radius": r4(R), "newel": .14, "turn": stair.get("turn", 27), "top": r4(YA - Y0), "rise": .19,
                        "soffit": .2, "hand": stair.get("hand", "right"), "at": [at(cx, Y0, (hz0 + hz1) / 2, stair.get("yaw", 0))]},
          about="the NEWEL STAIR up the shaft to the attic")
        info["stair"] = (cx, (hz0 + hz1) / 2, R)
    return info
