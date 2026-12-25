"""THE RUSSIAN REVIVAL'S PIECES (2026-12-22, spilled_blood.py): the masonry church's vocabulary of the 16th-17th c. as the
1880s-1900s revived it -- the Church of the Saviour on Spilled Blood, St Basil's, the Moscow and Yaroslavl churches it
quotes. Every helper takes the generator's own `add(name, part)` first (a Doc's `D.add` will do) and writes instanced
parts: one part a size, every copy of it a placement. (The wooden North's pieces -- the log srub, the bochka, the
shingled onion, the iconostasis -- are wooden.py's; this module adds to them, it does not change them.)

    kokoshnik_outline  the KOKOSHNIK's face: straight jambs and a round or KEELED (pointed, the ogee drawn up) head, w wide, h tall
    offset_outline     an outline grown (d > 0) or shrunk along its normals: a rim round it, a panel inside it
    kokoshniki         KOKOSHNIK GABLES at places: the shield (its curved top a roof), the moulded rim proud of it, the panel
                       sunk in it (a mosaic, a tile) -- a row along a wall, a ring round a drum, a tier on a tent
    ring_places        the faces' middles of a regular polygon (build.js planPoints' corners), turned to face out: where to
                       stand a ring of kokoshniki, of dormers, of pilasters round a drum or an octagon
    cross8             the gilt EIGHT-POINTED cross (post, bar, title board, the slanted foot drawn level) on a ball
    onion              an ONION DOME on its drum: the drum (an octagon with an arched window a face, or a plain round), the
                       arched cornice of little kokoshniki round its head, the cornice ring, the onion -- smooth or
                       FACETED (`facets`: a cloister of that many webs) or RIBBED -- its neck ball and cross8. Its finish
                       says which pattern: spiral, stripes, chevrons, lozenges, gold.
    shatyor            the TENT (shatyor) on an octagon: the tall cone of `sides` webs, ribs on its arrises, the DORMERS
                       (slukhovye okna) in tiers up its faces -- each a little window block under a kokoshnik -- its foot
                       cornice; returns where it has narrowed to a lantern's width
    porch              a KRYLTSO: the entrance porch on four piers with an arch each side, a kokoshnik over each arch, a
                       steep hipped tent and a small onion on it; steps up to the door

The frame: y up, a placement (x, y, z, yaw); yaw turns local +z toward (sin yaw, cos yaw), as build.js does.
"""
import math
from shapes import onion_height, tent_y_at

r4 = lambda v: round(v, 4)


def _pl(px, pz, yaw, lx, lz):
    c, s = math.cos(yaw), math.sin(yaw)
    return px + lx * c + lz * s, pz - lx * s + lz * c


def kokoshnik_outline(w, h, kind="keel", n=10):
    """the kokoshnik's face, (u, v) from its left foot up over the head to its right foot: jambs to the shoulder, then a
    half round (`kind` "round": the zakomara) or a KEELED head ("keel": the half round drawn up into a point, the
    reverse curve at its tip -- the kilevidny kokoshnik). h is the whole height; a head taller than h lowers the keel."""
    a = w / 2.0
    k = .42 if kind == "keel" else 0.0
    s = h - a * (1 + k)
    if s < 0:
        k = max(0.0, h / a - 1.0) if kind == "keel" else 0.0
        s = max(0.0, h - a * (1 + k))
    pts = [(-a, 0.0)]
    for i in range(n + 1):
        t = i / n                                   # 0 at the left shoulder, .5 at the top, 1 at the right
        th = math.pi * (1 - t)
        x, y = a * math.cos(th), a * math.sin(th)
        q = 1 - abs(2 * t - 1)                      # 0 at the shoulders, 1 at the apex
        y += k * a * q ** 3.2                       # the keel: drawn up near the crown, a point at it
        x *= 1 - .35 * k * q ** 6                   # and pinched in at the tip (the ogee's reverse curve)
        pts.append((x, s + y))
    pts.append((a, 0.0))
    return [[r4(x), r4(y)] for x, y in pts]


def offset_outline(pts, d):
    """an open outline (left foot .. right foot) moved d along its outward normals (d < 0: inward), the feet kept on v = their own"""
    out = []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        ax, ay = pts[max(0, i - 1)]; bx, by = pts[min(n - 1, i + 1)]
        tx, ty = bx - ax, by - ay
        L = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / L, tx / L                    # left of the way (left foot -> over -> right foot): outward
        if i == 0 or i == n - 1: ny = 0.0; nx = -1.0 if i == 0 else 1.0
        out.append([r4(x + nx * d), r4(y + ny * d)])
    return out


def kokoshniki(add, name, places, w, h, depth=.6, kind="keel", rim=None, panel=True, roof=True, n=10, about=None):
    """KOKOSHNIK GABLES, w wide and h tall, at each of `places` (x, y, z, yaw): y their foot, (x, z) the middle of their
    FRONT, local +z facing out -- the shield runs `depth` back from there (set it on a wall's head, or into a tent).
    Parts: "<name>" the shield (a `roof` sweep: its curved top takes the roof's sheet, its face the wall's), "<name>
    rims" the moulding round its head (`rim` wide, proud of the face), "<name> panels" the sunk field inside (the mosaic
    or tile panel: give it a picture). Returns the part names."""
    rim = rim if rim is not None else max(.08, w * .06)
    prof = kokoshnik_outline(w, h, kind, n)
    P = lambda p, back: [r4(p[0] - back * math.sin(p[3])), r4(p[1]), r4(p[2] - back * math.cos(p[3])), r4(p[3])]
    d = {"type": "sweep", "profile": prof, "path": [[0, 0, 0], [0, 0, r4(depth)]], "caps": True, "step": r4(depth),
         "at": [P(p, depth) for p in places]}
    if roof: d["kind"] = "roof"
    if about: d["_about"] = about
    add(name, d)
    names = [name]
    if rim > 0:
        outer = offset_outline(prof, rim * .5)
        inner = offset_outline(prof, -rim * .5)
        band = outer + inner[::-1]
        add(name + " rims", {"type": "sweep", "profile": band, "path": [[0, 0, 0], [0, 0, r4(rim * .7)]], "caps": True, "step": r4(rim),
                             "at": [P(p, rim * .2) for p in places]})
        names.append(name + " rims")
    if panel:
        inset = max(rim * 1.4, w * .1)
        pin = offset_outline(prof, -inset)
        pin = [[x, max(y, r4(inset * .8))] for x, y in pin]
        add(name + " panels", {"type": "sweep", "profile": pin, "path": [[0, 0, 0], [0, 0, .06]], "caps": True, "step": .06,
                               "at": [P(p, .02) for p in places]})
        names.append(name + " panels")
    return names


def ring_places(cx, cz, y, R, n, out=0.0, start=0.0, faces=None):
    """the middles of a regular n-gon's faces (R to its corners, as build.js planPoints draws a `sides` plan: corners at
    (k + .5) * 360/n degrees from +z toward +x, so face k faces k * 360/n), each turned to face out, `out` metres past the
    face; `start` turns the whole ring (radians); `faces` only those faces"""
    ap = R * math.cos(math.pi / n) + out
    pl = []
    for k in range(n):
        if faces is not None and k not in faces: continue
        a = start + k * 2 * math.pi / n
        pl.append([r4(cx + ap * math.sin(a)), r4(y), r4(cz + ap * math.cos(a)), r4(a)])
    return pl


def cross8(add, name, places, ch, ball=True, about=None):
    """the gilt EIGHT-POINTED cross `ch` tall at each of `places` (x, y, z, yaw): y its foot, its bars across local x; a
    ball (`<name> balls`) under it. Parts "<name>", "<name> bars", "<name> titles", "<name> feet". Returns the top's height over y."""
    t = ch * .06
    if ball:
        add(name + " balls", {"type": "dome", "radius": r4(ch * .13), "thickness": 0, "sides": 10, "head": {"profile": "semicircular"},
                              "at": [[r4(p[0]), r4(p[1] - ch * .02), r4(p[2]), 0] for p in places]})
        add(name + " ball feet", {"type": "column", "radius": r4(ch * .13), "height": r4(ch * .1), "sides": 10,
                                  "at": [[r4(p[0]), r4(p[1] - ch * .12), r4(p[2]), 0] for p in places]})
    y0 = ch * .1 if ball else 0.0
    d = {"type": "box", "width": r4(t), "length": r4(t), "height": r4(ch), "at": [[r4(p[0]), r4(p[1] + y0), r4(p[2]), r4(p[3])] for p in places]}
    if about: d["_about"] = about
    add(name, d)
    for nm, w_, f, turn in (("bars", .52, .62, 0.0), ("titles", .3, .82, 0.0), ("feet", .34, .24, .3)):
        add(f"{name} {nm}", {"type": "box", "width": r4(ch * w_), "length": r4(t), "height": r4(t),
                             "at": [[r4(p[0]), r4(p[1] + y0 + ch * f), r4(p[2]), r4(p[3] + turn)] for p in places]})
    return y0 + ch


def onion(add, name, places, a, drum_r, drum_h, bulge=1.35, neck=.95, sides=24, facets=None, ribs=0, seg=14,
          windows=True, drum_sides=8, hoods=True, cross=None, base_out=.0, about=None):
    """ONION DOMES on their drums at each of `places` (x, y, z[, yaw]): y the drum's foot.
    - "<name> drum": an octagon (`drum_sides`) R `drum_r` to its corners, `drum_h` tall, an arched window in each face
      (`windows`), or a plain round drum (drum_sides 0)
    - "<name> hoods": the arched cornice -- a little keeled kokoshnik over each window, at the drum's head
    - "<name> cornice": the ring the onion's rim sits on
    - "<name> onion": the dome, half-width a at its springing, swelling to bulge * a; `facets` n: a FACETED onion (a
      cloister of n webs, the jewelled ones); `ribs` n: ribs laid on it ("<name> ribs")
    - "<name> neck": the small ring and ball at its tip, then the gilt cross8 (`cross` its height; 0: none)
    Returns (the onion's tip, the cross's top) over the places' y."""
    yaw = lambda p: (p[3] if len(p) > 3 else 0.0)
    foot = [[r4(p[0]), r4(p[1]), r4(p[2]), 0] for p in places]
    if drum_sides:
        t = max(.3, drum_r * .16)
        ww = 2 * drum_r * math.sin(math.pi / drum_sides) * .34
        d = {"type": "enclosure", "plan": {"sides": drum_sides, "radius": r4(drum_r)}, "thickness": r4(t), "height": r4(drum_h), "interior": False,
             "openings": ([{"at": 0, "width": r4(ww), "sill": r4(drum_h * .22), "springing": r4(drum_h * .62), "head": {"profile": "semicircular"}}] if windows else []),
             "at": foot}
        if windows: d["glass"] = True
        if about: d["_about"] = about
        add(name + " drum", d)
        add(name + " drum lid", {"type": "prism", "plan": {"sides": drum_sides, "radius": r4(drum_r - t * .6)}, "height": .25, "flatRoof": True,
                                 "at": [[f[0], r4(f[1] + drum_h - .25), f[2], 0] for f in foot]})
        if hoods:
            fw = 2 * drum_r * math.sin(math.pi / drum_sides)
            hp = []
            for f in foot:
                hp += ring_places(f[0], f[2], f[1] + drum_h * .84, drum_r, drum_sides, out=.12)
            kokoshniki(add, name + " hoods", hp, r4(fw * .78), r4(fw * .62), depth=r4(t * .9), kind="keel", panel=False, rim=0, n=6)
    else:
        d = {"type": "column", "radius": r4(drum_r), "height": r4(drum_h), "sides": 16, "at": foot}
        if about: d["_about"] = about
        add(name + " drum", d)
    cr = max(a, drum_r) * 1.06 + .08
    ch_ = max(.18, a * .07)
    add(name + " cornice", {"type": "column", "radius": r4(cr), "height": r4(ch_), "sides": 24,
                            "at": [[f[0], r4(f[1] + drum_h - ch_ * .5), f[2], 0] for f in foot]})
    y_on = drum_h + ch_ * .5
    od = {"type": "dome", "radius": r4(a), "thickness": 0, "head": {"profile": "onion", "bulge": bulge, "neck": neck, "seg": seg},
          "at": [[f[0], r4(f[1] + y_on), f[2], 0] for f in foot]}
    od["sides"] = facets if facets else sides
    add(name + " onion", od)
    if ribs:
        add(name + " ribs", {"type": "ribs", "on": name + " onion", "count": ribs, "width": r4(a * .07), "depth": r4(a * .03)})
    H = onion_height(a, bulge, neck)
    tip = y_on + H
    nr = max(.12, a * .1)
    add(name + " neck", {"type": "column", "radius": r4(nr), "height": r4(nr * 2.2), "sides": 10,
                         "at": [[f[0], r4(f[1] + tip - nr * .8), f[2], 0] for f in foot]})
    top = tip + nr * 1.4
    ch = a * 1.25 if cross is None else cross
    if ch:
        top = top + cross8(add, name + " cross", [[f[0], r4(f[1] + tip + nr * 1.4), f[2], r4(yaw(p))] for f, p in zip(foot, places)], ch)
    return tip, top


def shatyor(add, name, place, R, rise, sides=8, dormers=(), rib=.22, foot=True, about=None):
    """the TENT on an octagon at `place` (x, y, z): R to its corners, `rise` tall, `sides` webs.
    - "<name>": the cone (a `dome`, trigonal, a cloister of `sides` webs -- its skin closed underneath: the ceiling)
    - "<name> ribs": a rib on each arris (`rib` wide)
    - "<name> foot": the cornice ring round its foot (`foot`)
    - DORMERS: `dormers` [(t, w, h)] -- at the fraction t of the rise, on every face (or `(t, w, h, faces)`), a window
      block w wide and h tall standing out of the slope, under a keeled kokoshnik: "<name> dormers k",
      "<name> dormer gables k" (+ rims). The real tents have three or four tiers, smaller as they climb.
    Returns the tent's tip y."""
    x, y, z = place[:3]
    d = {"type": "dome", "radius": r4(R), "thickness": 0, "sides": sides, "head": {"profile": "trigonal", "rise": r4(rise)},
         "at": [[r4(x), r4(y), r4(z), 0]]}
    if about: d["_about"] = about
    add(name, d)
    if rib:
        add(name + " ribs", {"type": "ribs", "on": name, "count": sides, "width": r4(rib), "depth": r4(rib * .5)})
    if foot:
        add(name + " foot", {"type": "prism", "plan": {"sides": sides, "radius": r4(R + .25)}, "height": r4(max(.3, R * .06)),
                             "at": [[r4(x), r4(y - max(.3, R * .06) * .5), r4(z), 0]]})
    ap0 = R * math.cos(math.pi / sides)
    for k, dm in enumerate(dormers):
        t, w, h = dm[:3]
        faces = dm[3] if len(dm) > 3 else None
        yt = y + t * rise
        ap = ap0 * (1 - t)                          # the face's distance from the axis at the dormer's foot
        dep = h * ap0 / rise + w * .25              # deep enough that its back is in the slope at its top
        pl = ring_places(x, z, yt, ap / math.cos(math.pi / sides), sides, out=0.0, faces=faces)
        boxes = [[r4(p[0] - (dep / 2 - .05) * math.sin(p[3])), r4(p[1]), r4(p[2] - (dep / 2 - .05) * math.cos(p[3])), p[3]] for p in pl]
        add(f"{name} dormers {k + 1}", {"type": "box", "width": r4(w), "length": r4(dep), "height": r4(h), "at": boxes,
                                        **({"_about": "the DORMERS (slukhovye okna) in tiers up the tent, each under a kokoshnik"} if k == 0 else {})})
        gp = [[r4(p[0] + .05 * math.sin(p[3])), r4(p[1] + h), r4(p[2] + .05 * math.cos(p[3])), p[3]] for p in pl]
        kokoshniki(add, f"{name} dormer gables {k + 1}", gp, r4(w * 1.12), r4(w * .95), depth=r4(dep * .8), kind="keel", panel=False, rim=0, n=6)
    return y + rise


def porch(add, name, places, w, l, h, tent=None, onion_a=None, about=None):
    """KRYLTSO: an entrance porch w wide (local x) and l deep (local z: out from the church, the door behind it at -z),
    h to its cornice, at each of `places` (x, y, z, yaw): (x, z) the middle of its back, on the church's face; y its floor.
    - "<name>": four piers and an arch each side (an enclosure whose four faces are all arches)
    - "<name> kokoshniki": a keeled gable over each open side
    - "<name> tent": a steep hipped tent `tent` tall (default the larger side); "<name> onion ...": a small onion on it
    Returns the tent's tip over y."""
    tent = tent if tent is not None else max(w, l) * 1.05
    mid = lambda p, lz: [r4(_pl(p[0], p[2], p[3], 0, lz)[0]), r4(p[1]), r4(_pl(p[0], p[2], p[3], 0, lz)[1]), r4(p[3])]
    C = [mid(p, l / 2) for p in places]
    t = max(.6, min(w, l) * .14)
    ow = min(w, l) - 2 * t - .4
    d = {"type": "enclosure", "plan": {"rect": [r4(w), r4(l)]}, "thickness": r4(t), "height": r4(h), "interior": False, "glass": False,
         "openings": [{"at": 0, "width": r4(ow), "sill": 0, "springing": r4(h * .58), "head": {"profile": "semicircular"}}],
         "courses": {"plinth": False, "strings": False}, "at": C}
    if about: d["_about"] = about
    add(name, d)
    add(name + " lid", {"type": "box", "width": r4(w - t), "length": r4(l - t), "height": .3, "flatRoof": True,
                        "at": [[c[0], r4(c[1] + h - .3), c[2], c[3]] for c in C]})
    kp = []
    for c in C:
        for side, (lx, lz, turn, span) in enumerate(((0, l / 2, 0.0, w), (w / 2, 0, math.pi / 2, l), (-w / 2, 0, -math.pi / 2, l))):
            px, pz = _pl(c[0], c[2], c[3], lx, lz)
            kp.append(([r4(px), r4(c[1] + h), r4(pz), r4(c[3] + turn)], span))
    for span in sorted({s for _, s in kp}):
        pl = [p for p, s in kp if s == span]
        kokoshniki(add, f"{name} kokoshniki{'' if span == max(s for _, s in kp) else ' sides'}", pl, r4(span * .78), r4(span * .55),
                   depth=r4(t * .9), kind="keel", panel=True, rim=r4(span * .05), n=8)
    pitch = math.degrees(math.atan2(tent, min(w, l) / 2))
    add(name + " tent", {"type": "roof", "form": "hip", "width": r4(w), "length": r4(l), "pitch": r4(min(78, pitch)), "overhang": .25,
                         "at": [[c[0], r4(c[1] + h), c[2], c[3]] for c in C]})
    ridge = (max(w, l) - min(w, l)) / 2
    top = h + min(w, l) / 2 * math.tan(math.radians(min(78, pitch)))
    if onion_a:
        onion(add, name + " onion", [[c[0], r4(c[1] + top - onion_a * .9), c[2], c[3]] for c in C], onion_a, onion_a * .7, onion_a * .9,
              drum_sides=0, hoods=False, cross=onion_a * 1.6, sides=16, seg=10)
    return top


def marble_iconostasis(add, name, place, w, bays=3, door_w=2.8, col_h=4.0, plinth=.45, about=None):
    """a LOW MARBLE ICONOSTASIS of the Russian Revival (Spilled Blood's, 2026-12-22): one main tier of arched bays on
    coloured colonnettes, `bays` each side of the ROYAL DOOR, `w` wide, its front toward local +z at `place` (x, y, z, yaw):
    y the floor. Parts:
    - "<name> plinth", "<name> cornice": the white marble base and the entablature over the colonnettes
    - "<name> colonnettes": a jasper column between every two bays (and at the ends)
    - "<name> icons": an icon panel in each bay (gold ground: give it a mosaic or icon pattern)
    - "<name> arches" (+ rims, panels): a keeled kokoshnik over each bay, its tympanum gold
    - "<name> door", "<name> door arch" (+ rims, panels): the gilt Royal Door, raised over the bays under its own tall
      kokoshnik, a cross8 on it ("<name> cross ...")
    Returns the part names by role: {marble, columns, icons, gold, tympana}."""
    px, py, pz, yaw = place
    pl = lambda lx, lz, y, turn=0.0: [r4(_pl(px, pz, yaw, lx, lz)[0]), r4(y), r4(_pl(px, pz, yaw, lx, lz)[1]), r4(yaw + turn)]
    bw = (w - door_w) / (2 * bays)
    t = .55
    d = {"type": "box", "width": r4(w), "length": r4(t), "height": r4(plinth), "at": [pl(0, 0, py)], "inside": True}
    if about: d["_about"] = about
    add(name + " plinth", d)
    yc = py + plinth
    # the screen's wall behind the icons, between the colonnettes (one box a side: the door bay open)
    side_w = bays * bw
    add(name + " screen", {"type": "box", "width": r4(side_w), "length": .3, "height": r4(col_h), "inside": True,
                           "at": [pl(s * (door_w / 2 + side_w / 2), -.05, yc) for s in (-1, 1)]})
    xs = [s * (door_w / 2 + k * bw) for s in (-1, 1) for k in range(bays + 1)]
    add(name + " colonnettes", {"type": "column", "radius": .16, "height": r4(col_h), "sides": 10, "inside": True,
                                "at": [pl(x, t / 2 - .12, yc) for x in xs]})
    mids = [s * (door_w / 2 + (k + .5) * bw) for s in (-1, 1) for k in range(bays)]
    add(name + " icons", {"type": "box", "width": r4(bw * .66), "length": .06, "height": r4(col_h * .7), "inside": True,
                          "at": [pl(x, .13, yc + col_h * .14) for x in mids]})
    add(name + " cornice", {"type": "box", "width": r4(w + .3), "length": r4(t + .1), "height": .35, "inside": True, "at": [pl(0, 0, yc + col_h)]})
    ya = yc + col_h + .35
    arches = kokoshniki(add, name + " arches", [pl(x, t / 2, ya) for x in mids], r4(bw * .92), r4(bw * .72), depth=.4, kind="keel",
                        rim=r4(bw * .06), n=8)
    # the Royal Door: gilt leaves in the open middle bay, a tall kokoshnik over it standing on the cornice, the cross
    add(name + " door", {"type": "box", "width": r4(door_w * .62), "length": .1, "height": r4(col_h * .82), "inside": True, "at": [pl(0, 0, yc)]})
    dh = door_w * 1.05
    door = kokoshniki(add, name + " door arch", [pl(0, t / 2 + .05, ya)], r4(door_w * 1.08), r4(dh), depth=.5, kind="keel", rim=r4(door_w * .06), n=10)
    cross8(add, name + " cross", [pl(0, 0, ya + dh - .05)], 1.1, ball=False)
    return {"marble": [name + " plinth", name + " screen", name + " cornice", name + " arches", name + " door arch"] + [n for n in arches + door if n.endswith("rims")],
            "columns": [name + " colonnettes"], "icons": [name + " icons"],
            "gold": [name + " door", name + " cross", name + " cross bars", name + " cross titles", name + " cross feet"],
            "tympana": [n for n in arches + door if n.endswith("panels")]}
