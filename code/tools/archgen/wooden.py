"""THE RUSSIAN NORTH'S WOODEN CHURCHES: the pieces Kizhi's (and Kondopoga's, Vytegra's, Malye Korely's ...) are made of
(2026-12-20, kizhi.py). Every helper takes the generator's own `add(name, part)` first (a Doc's `D.add` will do) and
writes instanced parts: one part a size, every copy of it a placement, so a church of twenty-two domes costs a few
dozen draws.

    log_frame     a SRUB: a log mass on a plan (octagon, rectangle, points), solid or an enclosure, the log ends
                  standing out at its corners ("v oblo") as a column of stacked butts
    bochka        the BOCHKA roof: a keel-shaped barrel (the onion's S drawn across, not round) swept along its length,
                  its end a pointed gable -- the roof every arm and every octagon face of Kizhi carries
    bochka_profile   that section, (u, v) for a `sweep`
    shingle_onion   the domes: a drum (sheyka) with its skirt ring, the onion clad in aspen shingles (lemekh), and the
                  eight-pointed cross -- one size, many places
    log_fence     the pogost's ograda: horizontal logs on a boulder footing under a little plank roof, along a path
    tent          a tented roof (shatyor) on an octagon, with the flared skirt (politsa) at its foot
    iconostasis   the screen of icons before the altar: a gilt frame in tiers, the icons in rows, the royal and deacons' doors
                  (2026-12-22, kizhi.py's two churches)

The frame: y up, a placement (x, y, z, yaw); yaw turns local +z toward (sin yaw, cos yaw), as build.js does.
"""
import math
from shapes import onion_height

r4 = lambda v: round(v, 4)


def plan_corners(plan):
    """the corners of a plan dict as build.js planPoints draws them (before its winding is settled)"""
    if "points" in plan: return [tuple(p) for p in plan["points"]]
    if "sides" in plan:
        n, R = plan["sides"], plan["radius"]
        return [(R * math.sin((k + .5) * 2 * math.pi / n), R * math.cos((k + .5) * 2 * math.pi / n)) for k in range(n)]
    w, l = plan["rect"]
    return [(-w / 2, -l / 2), (w / 2, -l / 2), (w / 2, l / 2), (-w / 2, l / 2)]


def _place(px, pz, yaw, lx, lz):
    c, s = math.cos(yaw), math.sin(yaw)
    return px + lx * c + lz * s, pz - lx * s + lz * c


def log_frame(add, name, plan, H, places, solid=True, t=0.3, ends=0.32, butt=0.34, skip=(), about=None, **kw):
    """a SRUB of round logs on `plan`, H tall, at each of `places` (x, y, z, yaw): a `prism` (solid: the mass seen from
    outside) or an `enclosure` t thick (kw: its openings/faces), and at each corner the log ends standing out `ends`
    past the walls -- a box `butt` square on the corner's bisector, which the `timber/logs` pattern draws as the stacked
    butts of the crossing logs. `skip`: the corners (indices into plan_corners) left without ends (against a neighbour).
    Returns (the frame's part, the ends' part)."""
    d = ({"type": "prism", "plan": plan, "height": r4(H), "flatRoof": True} if solid else
         {"type": "enclosure", "plan": plan, "thickness": t, "height": r4(H), **({"openings": []} if "openings" not in kw and "faces" not in kw else {})})
    d.update(kw)
    d["at"] = [[r4(p[0]), r4(p[1]), r4(p[2]), r4(p[3] if len(p) > 3 else 0)] for p in places]
    if about: d["_about"] = about
    add(name, d)
    pts = plan_corners(plan)
    cx, cz = sum(x for x, _ in pts) / len(pts), sum(z for _, z in pts) / len(pts)
    out = []
    for p in places:
        yaw = p[3] if len(p) > 3 else 0
        for k, (x, z) in enumerate(pts):
            if k in skip: continue
            L = math.hypot(x - cx, z - cz) or 1
            lx, lz = x + (x - cx) / L * (ends - butt / 2) * .7, z + (z - cz) / L * (ends - butt / 2) * .7
            wx, wz = _place(p[0], p[2], yaw, lx, lz)
            out.append([r4(wx), r4(p[1]), r4(wz), r4(yaw + math.atan2(x - cx, z - cz))])
    if out:
        add(name + " log ends", {"type": "box", "width": r4(butt), "length": r4(butt), "height": r4(H), "at": out})
    return name, (name + " log ends") if out else None


def bochka_profile(a, rise, bulge=1.08, neck=1.1, flare=.18, n=7):
    """the BOCHKA's section across its ridge, half-width a at the eaves, `rise` to the ridge: the onion's S (a bulb
    swelling out past the eaves, then drawn in concave to a keel) scaled to that rise, the eaves kicked out `flare`
    and down a little (the boards' curl). (u, v) points, left eave to right eave over the ridge."""
    R1, R2 = a * bulge, a * neck
    yc = math.sqrt(max(0, R1 * R1 - a * a)); Hn = onion_height(a, bulge, neck)
    d = R1 + R2; ux, uy = R2 / d, (Hn - yc) / d
    aS, aT = math.atan2(-yc, a), math.atan2(uy, ux)
    bT = math.atan2(-uy, -ux); bT = bT + 2 * math.pi if bT < 0 else bT
    right = [(R1 * math.cos(aS + (aT - aS) * i / n), yc + R1 * math.sin(aS + (aT - aS) * i / n)) for i in range(n + 1)]
    right += [(R2 + R2 * math.cos(bT + (math.pi - bT) * i / n), Hn + R2 * math.sin(bT + (math.pi - bT) * i / n)) for i in range(1, n + 1)]
    right[-1] = (0.0, Hn)
    s = rise / Hn
    right = [(a + flare, -flare * .4)] + [(x, y * s) for x, y in right]
    right.append((0.0, rise)) if right[-1] != (0.0, rise) else None
    return [[r4(-x), r4(y)] for x, y in right] + [[r4(x), r4(y)] for x, y in reversed(right[:-1])]


def bochka(add, name, places, a, length, rise, about=None, ridge=None, **prof):
    """BOCHKA roofs, half-width `a` at the eaves, `length` along local +z from each placement (x, y, z, yaw) -- y the
    eaves' level; the ridge stands `rise` over it. `ridge` (metres, the board's width): a ridge board along the keel,
    part "<name> ridges" (2026-12-22). Returns the ridge's local (z0, z1, height) for setting domes on it."""
    d = {"type": "sweep", "kind": "roof", "profile": bochka_profile(a, rise, **prof), "path": [[0, 0, 0], [0, 0, r4(length)]],
         "at": [[r4(p[0]), r4(p[1]), r4(p[2]), r4(p[3])] for p in places]}
    if about: d["_about"] = about
    add(name, d)
    if ridge:
        add(name + " ridges", {"type": "box", "width": r4(ridge), "length": r4(length + .1), "height": r4(ridge * .8),
                               "at": [[r4(p[0] + math.sin(p[3]) * length / 2), r4(p[1] + rise - ridge * .3), r4(p[2] + math.cos(p[3]) * length / 2), r4(p[3])] for p in places]})
    return 0.0, length, rise


def shingle_onion(add, name, places, a, drum_h, bulge=1.45, neck=1.15, drum_r=None, collar=True, cross=True, cross_h=None, sides=20, seg=14, about=None):
    """ONION DOMES clad in aspen shingles, each on its drum (sheyka): at each of `places` (x, y, z) the drum's foot.
    The drum `drum_r` (.85 a by default) round, `drum_h` tall, a skirt ring (podzor) at its head, the onion springing there
    with half-width a (its bulb swells to bulge * a), and on its tip the eight-pointed cross `cross_h` tall, its bars
    across local x (turn the places' yaw to face them). Parts: "<name> drums", "<name> collars", "<name> onions",
    "<name> crosses", "<name> cross bars". Returns the tips' heights over the places' y (onion tip, cross top)."""
    dr = drum_r or a * .85
    yaw = lambda p: r4(p[3] if len(p) > 3 else 0)
    add(name + " drums", {"type": "column", "radius": r4(dr), "height": r4(drum_h), "sides": sides or 16,
                          "at": [[r4(p[0]), r4(p[1]), r4(p[2]), 0] for p in places], **({"_about": about} if about else {})})
    if collar:
        add(name + " collars", {"type": "column", "radius": r4(dr * 1.1 + .04), "height": r4(max(.12, a * .12)), "sides": sides or 16,
                                "at": [[r4(p[0]), r4(p[1] + drum_h - max(.12, a * .12)), r4(p[2]), 0] for p in places]})
    add(name + " onions", {"type": "dome", "radius": r4(a), "thickness": 0, **({"sides": sides} if sides else {}), "head": {"profile": "onion", "bulge": bulge, "neck": neck, "seg": seg},
                           "at": [[r4(p[0]), r4(p[1] + drum_h), r4(p[2]), 0] for p in places]})
    H = onion_height(a, bulge, neck)
    tip = drum_h + H
    if not cross: return tip, tip
    ch = cross_h or max(.9, a * 1.5)
    y0 = tip - ch * .06
    add(name + " crosses", {"type": "box", "width": r4(ch * .05), "length": r4(ch * .05), "height": r4(ch),
                            "at": [[r4(p[0]), r4(p[1] + y0), r4(p[2]), yaw(p)] for p in places]})
    bars = []
    for p in places:
        for (w, f, turn) in ((.5, .66, 0.0), (.28, .86, 0.0), (.34, .28, .0)):
            bars.append([r4(p[0]), r4(p[1] + y0 + ch * f), r4(p[2]), r4(yaw(p) + turn)])
    # the three bars: the long one, the title board over it, the foot rest (drawn level: a box has no roll)
    add(name + " cross bars", {"type": "box", "width": r4(ch * .5), "length": r4(ch * .045), "height": r4(ch * .045), "at": bars[0::3]})
    add(name + " cross titles", {"type": "box", "width": r4(ch * .28), "length": r4(ch * .045), "height": r4(ch * .045), "at": bars[1::3]})
    add(name + " cross feet", {"type": "box", "width": r4(ch * .34), "length": r4(ch * .045), "height": r4(ch * .045),
                               "at": [[b[0], b[1], b[2], r4(b[3] + .35)] for b in bars[2::3]]})
    return tip, y0 + ch


def log_fence(add, name, path, h=1.9, base_h=.7, base_w=1.1, t=.32, closed=True, cap_out=.28, cap_rise=.32, about=None):
    """the OGRADA: a fence of horizontal logs `h` tall, t thick, on a footing of boulders `base_h` high and `base_w` wide,
    under a little plank roof (its gable `cap_out` past the logs each side, `cap_rise` high), along `path` [(x, y, z)]. Parts: "<name> footing", "<name> logs", "<name> roof"."""
    pts = [[r4(x), r4(y), r4(z)] for x, y, z in path]
    add(name + " footing", {"type": "sweep", "closed": closed, "step": 2.0, "path": pts,
                            "profile": [[-base_w / 2, -.3], [base_w / 2, -.3], [r4(base_w / 2 - .12), base_h], [r4(-base_w / 2 + .12), base_h]],
                            **({"_about": about} if about else {})})
    add(name + " logs", {"type": "sweep", "closed": closed, "step": 2.0, "path": pts,
                         "profile": [[-t / 2, base_h], [t / 2, base_h], [t / 2, r4(base_h + h)], [-t / 2, r4(base_h + h)]]})
    e = t / 2 + cap_out
    add(name + " roof", {"type": "sweep", "kind": "roof", "closed": closed, "step": 2.0, "path": pts,
                         "profile": [[r4(-e), r4(base_h + h - .02)], [r4(e), r4(base_h + h - .02)], [0, r4(base_h + h + cap_rise)]]})
    return [name + " footing", name + " logs", name + " roof"]


def tent(add, name, place, R, rise, skirt=0.9, skirt_rise=0.7, sides=8, about=None):
    """a SHATYOR: the octagonal tent `rise` tall over radius R (to its corners) at place (x, y, z), its foot flared out
    by the politsa -- a lower, wider tent `skirt` further out and `skirt_rise` tall, under it. Returns the tent's tip y."""
    x, y, z = place[:3]
    add(name + " skirt", {"type": "dome", "radius": r4(R + skirt), "thickness": 0, "sides": sides, "head": {"profile": "trigonal", "rise": r4(skirt_rise * (R + skirt) / skirt)},
                          "at": [[r4(x), r4(y - skirt_rise), r4(z), 0]]})
    add(name, {"type": "dome", "radius": r4(R), "thickness": 0, "sides": sides, "head": {"profile": "trigonal", "rise": r4(rise)},
               "at": [[r4(x), r4(y), r4(z), 0]], **({"_about": about} if about else {})})
    return y + rise


def iconostasis(add, name, place, w, h, tiers=4, t=.3, about=None):
    """an ICONOSTASIS: the screen of icons between the nave and the altar, `w` wide and `h` tall, its front (the nave's side)
    toward the placement's local +z, at (x, y, z, yaw) -- y the floor. A gilt frame (`<name>`), a cornice over each tier
    (`<name> cornices`), the icons in rows (`<name> icons`: the lowest tier the large ones either side of the doors, the
    upper ones smaller and closer, `<name> small icons`), on each a figure block in red, green or blue, the royal doors
    under their arched head and the deacons' doors. Returns the part names by role: {frame, icons, figures: {red, green,
    blue}, doors} -- frame and doors to gild, icons a gold-ochre ground."""
    px, py, pz, yaw = place
    pl = lambda lx, lz, y, turn=0.0: [r4(_place(px, pz, yaw, lx, lz)[0]), r4(y), r4(_place(px, pz, yaw, lx, lz)[1]), r4(yaw + turn)]
    add(name, {"type": "box", "width": r4(w), "length": r4(t), "height": r4(h), "at": [pl(0, 0, py)], "inside": True,
               **({"_about": about} if about else {})})
    th = [h * .34] + [h * .66 / (tiers - 1)] * (tiers - 1) if tiers > 1 else [h]
    fz = t / 2 + .03
    icons, cornices, y = [], [], py
    for k, hk in enumerate(th):
        if k == 0:
            # the local (sovereign) tier: two large icons each side of the royal doors, the deacons' doors beyond them
            for sx in (-1, 1):
                for x in (1.2, 2.95):
                    if x + .4 <= w / 2: icons.append(pl(sx * x, fz, y + .5))
        else:
            n = max(3, int((w - .3) / .62)) | 1
            for i in range(n):
                icons.append(pl((i - (n - 1) / 2) * (w - .3) / n, fz, y + .12))
        y += hk
        cornices.append(pl(0, .06, y - .12))
    # the icons of the upper tiers are smaller: two parts, two sizes; each icon a gold-ochre ground with its figure, a
    # coloured block, in front -- red, green and blue in turn
    lower = [c for c in icons if c[1] < py + th[0]]
    upper = [c for c in icons if c[1] >= py + th[0]]
    sw = r4((w - .3) / max(3, int((w - .3) / .62)) - .12); sh = r4(max(.5, th[-1] - .4)) if tiers > 1 else .6
    add(name + " icons", {"type": "box", "width": .8, "length": .06, "height": 1.5, "at": lower, "inside": True})
    add(name + " small icons", {"type": "box", "width": sw, "length": .06, "height": sh, "at": upper, "inside": True})
    figs = {"red": [], "green": [], "blue": []}
    cols = list(figs)
    for k, c in enumerate(lower):
        f = _place(px, pz, yaw, 0, .035); figs[cols[k % 3]].append(("big", [r4(c[0] + f[0] - px), r4(c[1] + .25), r4(c[2] + f[1] - pz), c[3]]))
    for k, c in enumerate(upper):
        f = _place(px, pz, yaw, 0, .035); figs[cols[(k + 1) % 3]].append(("small", [r4(c[0] + f[0] - px), r4(c[1] + sh * .15), r4(c[2] + f[1] - pz), c[3]]))
    names = {"frame": [name, name + " cornices"], "icons": [name + " icons", name + " small icons"], "figures": {}, "doors": []}
    for col, lst in figs.items():
        for size, (fw, fh) in (("big", (.42, .95)), ("small", (r4(sw * .5), r4(sh * .62)))):
            at_ = [q for s_, q in lst if s_ == size]
            if at_:
                nm = f"{name} {col} {size} figures"; add(nm, {"type": "box", "width": fw, "length": .04, "height": fh, "at": at_, "inside": True})
                names["figures"].setdefault(col, []).append(nm)
    add(name + " cornices", {"type": "box", "width": r4(w + .2), "length": r4(t + .24), "height": .12, "at": cornices, "inside": True})
    # the royal doors, gilded, under an arched head (a half disc), the deacons' doors either side
    add(name + " doors", {"type": "box", "width": 1.3, "length": .08, "height": 2.2, "at": [pl(0, fz, py)], "inside": True})
    n = 10; arc = [[r4(-.65 * math.cos(math.pi * i / n)), r4(.65 * math.sin(math.pi * i / n))] for i in range(n + 1)]
    add(name + " door arch", {"type": "sweep", "profile": arc, "path": [[0, 0, 0], [0, 0, .08]], "caps": True, "inside": True,
                              "at": [pl(0, fz - .04, py + 2.2)]})
    add(name + " side doors", {"type": "box", "width": .7, "length": .08, "height": 2.0, "at": [pl(s * 2.1, fz, py) for s in (-1, 1)], "inside": True})
    names["doors"] = [name + " doors", name + " door arch", name + " side doors"]
    return names
