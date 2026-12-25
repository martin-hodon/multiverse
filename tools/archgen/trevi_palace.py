"""THE PALAZZO POLI BEHIND THE FOUNTAIN (trevi.py): its masses, cut for doors, windows and rooms, its stair, and the rooms of the Istituto Centrale per la Grafica.
Known: the outline and the court (OpenStreetMap), the entrance in the Via Poli, the Sala Dante, two storeys high, at the corner of the Via della Stamperia, its windows on
the fountain, and what the institute shows and keeps: prints, drawings, copper plates, a press. ESTIMATED: where the walls between stand, the stair, the other rooms."""
from trevi_kit import *
from trevi_front import BAYS, NW, ZC, along, balustrade, frame_, sash, sweep
from trevi_clay import A, cloth
from meshkit import band, rect_contour
from segovia_kit import flat
from segovia_town import hip, steps

def small_lustre():
    m = M3().lathe([(.02, 0), (.02, -.7), (.09, -.8), (.04, -.92), (.13, -1.1), (.05, -1.25), (.02, -1.38)], 8)
    for i in range(10):
        c, s = math.cos(PI * i / 5), math.sin(PI * i / 5); P = [(.05, -1.05), (.28, -1.2), (.47, -1.14), (.5, -1.03)]
        for (a, y), (b, z) in zip(P, P[1:]): m.beam((a * c, y, a * s), (b * c, z, b * s), .025, .025)
        m.lathe([(.05, -1.03), (.05, -1.0), (.018, -1.0), (.018, -.86)], 5, .5 * c, .5 * s)
    return m


ITEMS, DOORS, ROOMS = defaultdict(list), [], {}
def item(kind, fr, x, y, z, yaw=0, lib="furniture", **params): ITEMS[(f"items/{lib}/{kind}", tuple(sorted(params.items())))].append(fr.place(x, y, z, yaw))
mod = lambda kind, fr, x, y, z, yaw=0, lib="furniture", **k: item(kind, fr, x, y, z, yaw, "modern/" + lib, **k)
def door(fr, x, y, z, yaw, w, h, look): DOORS.append((fr.place(x, y, z, yaw), w, h - .05, look))


class Room:
    """a room's air: its walls' inner faces, floor and ceiling; at(side, u, y, out): a place on a wall, looking into the room, u along it from its left end"""
    def __init__(self, name, x0, x1, z0, z1, y0, y1, fr=SITE, h=None): self.n, self.r, self.y0, self.y1, self.fr = name, (x0, x1, z0, z1), y0, y1, fr; ROOMS[name] = self

    def at(self, s, u, y=0, d=0):
        x0, x1, z0, z1 = self.r; X, Z, t = {"N": (x0 + u, z0 + d, 0), "S": (x1 - u, z1 - d, PI), "W": (x0 + d, z1 - u, PI / 2), "E": (x1 - d, z0 + u, -PI / 2)}[s]; return self.fr.place(X, self.y0 + y, Z, t)

    def cornice(self, Y, h=.3, e=.28, role="stucco"):
        x0, x1, z0, z1 = self.r; Y.put(role, "room cornices", band(rect_contour(x0, x1, z0, z1), [(.02, self.y1 - .056), (.02, self.y1 - h), (-e * .25, self.y1 - h), (-e * .3, self.y1 - h * .7), (-e * .8, self.y1 - h * .3), (-e, self.y1 - h * .2), (-e, self.y1 - .056)]), [self.fr.place()], cantilever=True)


def picture(Y, R, s, u, y, w, h, role, frame="frame black"):
    at = R.at(s, u, y, .005); a, b, lo, hi = at[0], at[2], at[1] - h / 2, at[1] + h / 2; W = [(c, lo_, hi_) for c, lo_, hi_, *_ in CUTS] + [((WEST - 1, WEST + 1, z - .75, z + .75), PN, PN + 2.9) for z in (-14.5, -18.0, -21.5, *WINW)] + [((EAST - 1, EAST + 1, z - .75, z + .75), PN, PN + 2.9) for z in WINE]
    ex, ez = (w / 2 + .12) * abs(math.cos(at[3])), (w / 2 + .12) * abs(math.sin(at[3]))
    if any(a + ex > c[0] and a - ex < c[1] and b + ez > c[2] and b - ez < c[3] and hi > p and lo < q for c, p, q in W): print('no room for a picture:', R.n, s, u, y); return
    Y.share(frame, "picture frames" if frame == "frame black" else "gilt frames", (w, h), lambda: M3().rings([[(sx * (w / 2 + a), sy * (h / 2 + a), d) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, d in ((.05, 0), (.05, .035), (0, .02))]), at)
    def leaf(w, h, d): m = M3(); m.V = [(-w / 2, -h / 2, d), (w / 2, -h / 2, d), (w / 2, h / 2, d), (-w / 2, h / 2, d)]; m.F = [(0, 1, 2), (0, 2, 3)]; return m
    if role.startswith("print"):      # (a print keeps its own proportion on its mount)
        q = .7 / .95 if role != "print 5" else 1.1 / 1.6; Y.share("mount", "print mounts", (w, h), lambda: leaf(w, h, .026), at); pw = min(w * .94, h * .92 / q); Y.share(f"{role} {pw * 100:.0f}", f"{role} {pw * 100:.0f} framed", 1, lambda: leaf(pw, pw * q, .031), at)
    else: Y.share(role, f"{role} sheets", (w, h), lambda: leaf(w, h, .027), at)


def hang(Y, R, s, us, y=1.65, kinds=("print 1", "print 2", "print 3", "print 4"), w=.95, h=.7, k0=0, two=False):
    """prints in a row along a wall"""
    for i, u in enumerate(us):
        picture(Y, R, s, u, y, w, h, kinds[(i + k0) % len(kinds)])
        if two: picture(Y, R, s, u, y + h + .32, w, h, kinds[(i + k0 + 2) % len(kinds)])


def vitrine(Y, fr, x, y, z, yaw=0, L=1.7, plates=3, what="copper plate"):
    """a showcase on legs: copper plates (or other things) on linen under glass"""
    at = fr.place(x, y, z, yaw); m = lambda: M3().block(-L / 2, L / 2, -.36, .36, .78, .88).block(-L / 2 + .02, -L / 2 + .07, -.33, -.28, 0, .78).block(L / 2 - .07, L / 2 - .02, -.33, -.28, 0, .78).block(-L / 2 + .02, -L / 2 + .07, .28, .33, 0, .78).block(L / 2 - .07, L / 2 - .02, .28, .33, 0, .78)
    Y.share("walnut", "showcases", L, m, at); Y.share("linen", "showcase cloths", L, lambda: M3().block(-L / 2 + .04, L / 2 - .04, -.32, .32, .88, .9), at); Y.share("glass", "showcase glass", L, lambda: M3().block(-L / 2 + .01, L / 2 - .01, -.35, .35, .88, 1.16), at)
    for i in range(plates): Y.share(what, "copper plates" if what == "copper plate" else "things on show", 1, lambda: M3().block(-.2, .2, -.15, .15, 0, .012), fr.place(x + (-L / 2 + L * (i + .5) / plates) * math.cos(yaw), y + .9, z - (-L / 2 + L * (i + .5) / plates) * math.sin(yaw), yaw + .05 * (-1) ** i))


def press(Y, fr, x, y, z, yaw=0):
    """an etching press: two cheeks, the rollers, the bed on its runners, the star wheel; a sheet and its felt on the bed"""
    a = fr.place(x, y, z, yaw); m = M3()
    for s in (-1, 1): m.strip([(-.42, .0), (-.3, .55), (-.2, 1.1), (-.14, 1.55), (.14, 1.55), (.2, 1.1), (.3, .55), (.42, 0)][:4] + [(.14, 1.55)], [(-.3, 0), (-.1, 0), (.0, 0), (.1, 0), (.42, 0)], s * .58 - .05, s * .58 + .05); m.lathe([(.05, 1.5), (.05, 1.75), (.09, 1.76), (.09, 1.82)], 8, 0, s * .58)
    Y.share("iron green", "etching press", 1, lambda: m, a); r = M3()
    for yy, rr in ((.62, .15), (1.0, .17)): r.rings([[(rr * math.cos(j * PI / 7), yy + rr * math.sin(j * PI / 7), zz) for j in range(14)] for zz in (-.53, .53)])
    r.rings([[(.04 * math.cos(j * PI / 3), 1.0 + .04 * math.sin(j * PI / 3), zz) for j in range(6)] for zz in (.53, .86)]); [r.beam((.08 * math.cos(b), 1.0 + .08 * math.sin(b), .82), (.75 * math.cos(b), 1.0 + .75 * math.sin(b), .82), .045, .03) for b in [k * PI / 4 for k in range(8)]]; r.rings([[((.52 + q) * math.cos(j * PI / 8), 1.0 + (.52 + q) * math.sin(j * PI / 8), .82 + e) for j in range(16)] for q, e in ((-.02, -.015), (.02, -.015), (.02, .015), (-.02, .015))], loop=True)
    Y.share("steel", "press rollers and star wheel", 1, lambda: r, a); Y.share("walnut", "press beds", 1, lambda: M3().block(-1.0, 1.0, -.48, .48, .77, .82).block(-.95, -.85, -.45, .45, 0, .77).block(.85, .95, -.45, .45, 0, .77), a); Y.share("linen", "press felts", 1, lambda: M3().block(-.95, -.25, -.4, .4, .82, .84), a); Y.share("print 1", "print 1 sheets", "press", lambda: M3().block(.28, .9, -.32, .32, .82, .824), a)


def rail(Y, pts, h=.95, role="iron", name="stair rails", step=.3, top="walnut"):
    """a handrail on iron bars along points (x, y, z)"""
    m, t = M3(), M3()
    for a, b in zip(pts, pts[1:]):
        t.beam((a[0], a[1] + h, a[2]), (b[0], b[1] + h, b[2]), .06, .05); L = math.dist(a, b); n = max(1, round(L / step)); m.beam((a[0], a[1] + .12, a[2]), (b[0], b[1] + .12, b[2]), .03, .02)
        for i in range(n + 1): p = [a[k] + (b[k] - a[k]) * i / n for k in range(3)]; m.rings([[(p[0] + .013 * math.cos(2.1 * j), yy, p[2] + .013 * math.sin(2.1 * j)) for j in range(3)] for yy in (p[1] - .02, p[1] + h)], caps=False)
    Y.put(role, name, m); Y.put(top, f"{name}, hand", t)


def rack(Y, R, s, u, n=5):
    """drawers for prints: a plan chest against a wall"""
    at = R.at(s, u, 0, .42); Y.share("walnut", "plan chests", n, lambda: M3().block(-.65, .65, -.4, .4, .08, .16 * n + .12).block(-.68, .68, -.42, .42, .16 * n + .12, .16 * n + .16), at); Y.share("oak", "plan chest drawers", n, lambda: [m for m in [M3()] if [m.block(-.61, .61, .4, .42, .1 + .16 * i, .24 + .16 * i) for i in range(n)]][0], at); Y.share("brass", "drawer pulls", n, lambda: [m for m in [M3()] if [m.block(x - .05, x + .05, .42, .44, .16 + .16 * i, .18 + .16 * i) for i in range(n) for x in (-.35, .35)]][0], at)


def spots(Y, R, x, z0, z1):
    """a lighting track under the ceiling"""
    m = M3(); y = R.y1 - .75; L = z1 - z0; m.block(-.02, .02, 0, L, y, y + .04); [m.block(-.01, .01, t - .01, t + .01, y, R.y1 + .02) for t in (.1, L / 2, L - .1)]; [m.lathe([(.05, y - .2), (.055, y - .02), (.02, y)], 6, 0, L * (i + .5) / 5) for i in range(5)]; Y.put("iron", "lighting tracks", m, [R.fr.place(x, 0, z0, 0)], cantilever=True)


# ---- the plan ---------------------------------------------------------------------------------------------------------
V = Room("vestibule", -24.2, -11.9, -11.0, -4.6, .15, 5.6); BK = Room("bookshop", -24.2, -11.9, -4.0, -.9, .15, 5.6); ST = Room("stair hall", -11.3, -6.2, -11.0, -.9, .15, 12.4); WS = Room("print workshop", -24.2, -6.4, -24.2, -11.7, .15, 5.6)
EA = Room("exhibition room over the fountain", -24.2, -11.9, -11.0, -.9, PN, 12.4); EB = Room("room of the copper plates", -24.2, -6.4, -24.2, -11.7, PN, 12.4); GL = Room("gallery behind the niche", -5.6, 7.4, -10.9, -4.9, PN, 12.4); SD = Room("Sala Dante", 8.0, 24.1, -11.0, -.9, PN, 18.8); ER = Room("print study room", 2.5, 24.1, -24.2, -11.7, PN, 12.4)
WEST, EAST, SOUTH = -24.87, 24.88, 0
CUTS = [      # the doors: x0, x1, z0, z1, floor, head, look, leaf's middle and turn
    ((-25, -24.1, -8.9, -6.9), .15, 3.75, "portal", (-24.6, -7.9, PI / 2)), ((-19.0, -17.4, -4.7, -3.9), .15, 2.85, "panel", (-18.2, -4.3, 0)), ((-12.0, -11.2, -10.85, -9.45), .15, 2.85, "panel", (-11.6, -10.15, PI / 2)), ((-21.0, -19.4, -11.8, -10.9), .15, 2.85, "panel", (-20.2, -11.35, 0)), ((-6.5, -5.5, -18.9, -17.3), .15, 2.95, "panel", (-6.0, -18.1, PI / 2)),
    ((-12.0, -11.2, -10.85, -9.45), PN, PN + 2.9, "panel", (-11.6, -10.15, PI / 2)), ((-6.3, -5.5, -10.75, -9.35), PN, PN + 2.9, "panel", (-5.9, -10.05, PI / 2)), ((-19.0, -17.2, -11.8, -10.9), PN, PN + 2.9, "panel", (-18.1, -11.35, 0)), ((7.3, 8.1, -8.9, -7.1), PN, PN + 3.1, "panel", (7.7, -8.0, PI / 2)), ((15.1, 16.9, -11.8, -10.9), PN, PN + 3.1, "panel", (16.0, -11.35, 0))]
WINE = [-2.6, -6.0, -9.4]; WINW = [-3.2, -8.0]; WINC = [(-13.9, 1), (-20.6, 1)]


def masses(Y):
    S = Solid(); S.add(WEST, EAST, -25, 0, 0, WING - .02); S.add(-11.55, 11.55, -1, ZC, 0, ENT); S.cut(-5.6, 1.7, -24.0, -11.4, .12, WING + 1); S.cut(-NW, NW, -3.45, ZC + 1, ORDER, 17.62)
    for s in (-1, 1):
        S.cut(s * 7.68 - 1.25, s * 7.68 + 1.25, ZC - .02 - 1.32, ZC + 1, 6.05, 11.75); S.cut(s * 7.68 - 1.25, s * 7.68 + 1.25, ZC - .22, ZC + 1, 13.95, 16.95)
        for x in BAYS: S.cut(s * x - .475, s * x + .475, -.2, 1, 21.05, 22.0); S.cut(s * x - .625, s * x + .625, -.35 if s < 0 else -1, 1, 14.0, 16.3); S.cut(s * x - .65, s * x + .65, -1, 1, 6.42, 9.37)
    for R in ROOMS.values(): S.cut(*R.r, R.y0, R.y1)
    for (x0, x1, z0, z1), a, b, *_ in CUTS: S.cut(x0, x1, z0, z1, a, b)
    for z in WINE: S.cut(24, 26, z - .6, z + .6, PN + .15, PN + 2.75)
    S.cut(24, 26, -7.9, -4.1, 13.4, 15.3)                                                # (the great half-round window of the hall)
    for z in WINW: S.cut(-26, -24, z - .6, z + .6, PN + .15, PN + 2.75)
    for z in (-14.5, -18.0, -21.5): S.cut(-26, -24, z - .6, z + .6, PN + .15, PN + 2.75); S.cut(-26, -24, z - .5, z + .5, 2.2, 4.3)
    for x in (-3.4, -.5): S.cut(x - .6, x + .6, -11.5, -10.8, PN + .9, PN + 3.3)
    for z in (-14.5, -21.5): S.cut(-6.5, -5.5, z - .6, z + .6, PN + .9, PN + 3.3); S.cut(-6.5, -5.5, z - .6, z + .6, 1.2, 3.6); S.cut(1.6, 2.6, z - .6, z + .6, PN + .9, PN + 3.3)
    Y.put("palace", "palace walls", S, about="the palace's masses, cut for rooms, doors and windows")
    # what fills the openings: sashes, panes, shutters; the frames on the sides
    def win(x, y, z, yaw, w, h, clear=True, trim=True, d=.3):
        f = Frame(x, z, yaw); Y.share("sash", "window sashes", (w, h), lambda: sash(w, h, 4 if h > 2 else 3), f.place(0, y, -d)); Y.share("clear glass" if clear else "dark glass", "window panes" if clear else "blind panes", (w, h), lambda: M3().block(-w / 2 + .03, w / 2 - .03, .018, .028, .03, h - .03), f.place(0, y, -d))
        if trim: Y.share("travertine", "side window frames", (w, h), lambda: frame_(M3(), w, 0, h, .17, .08, sill=True).block(-w / 2 - .25, w / 2 + .25, 0, .22, h + .3, h + .42), f.place(0, y, 0))
    for x in BAYS:
        for s in (-1, 1): win(s * x, 6.42, 0, 0, 1.3, 2.95, trim=False); win(s * x, 14.0, 0, 0, 1.25, 2.3, s > 0, trim=False, d=.28)
    for z in WINE: win(EAST, PN + .15, z, PI / 2, 1.2, 2.6)
    for z in WINW: win(WEST, PN + .15, z, -PI / 2, 1.2, 2.6)
    for z in (-14.5, -18.0, -21.5): win(WEST, PN + .15, z, -PI / 2, 1.2, 2.6); win(WEST, 2.2, z, -PI / 2, 1.0, 2.1); Y.share("iron", "ground floor grilles", 1, lambda: [m for m in [M3()] if [m.block(a - .014, a + .014, -.014, .014, 0, 2.1) for a in (-.4, -.2, 0, .2, .4)] + [m.block(-.5, .5, -.02, .02, b, b + .035) for b in (.3, 1.0, 1.7)]][0], Frame(WEST, z, -PI / 2).place(0, 2.2, -.08))
    for x in (-3.4, -.5): win(x, PN + .9, -11.4, PI, 1.2, 2.4)
    for z in (-14.5, -21.5): win(-5.6, PN + .9, z, PI / 2, 1.2, 2.4); win(-5.6, 1.2, z, PI / 2, 1.2, 2.4); win(1.7, PN + .9, z, -PI / 2, 1.2, 2.4)
    for z in (-14.5, -18.0, -21.5):      # (blind windows of the floors not shown)
        for x, t in ((WEST, -PI / 2), (EAST, PI / 2), (-5.6, PI / 2), (1.7, -PI / 2)):
            for y in (14.2, 18.4) + ((PN + .6,) if x == EAST else ()): blind(Y, Frame(x, z, t), 0, y)
    for z in (-3.2, -8.0): [blind(Y, Frame(WEST, z, -PI / 2), 0, y) for y in (14.2, 18.4)]
    for x in (-3.4, -.5): [blind(Y, Frame(x, -11.4, PI), 0, y) for y in (14.2, 18.4)]
    # the half-round window
    f = Frame(EAST, -6.0, PI / 2); m = M3(); a = [(-1.9 * math.cos(PI * k / 16), 1.9 * math.sin(PI * k / 16)) for k in range(17)]; m.strip([(-1.92, 1.92), *[(max(-1.92, min(1.92, x * 1.5)), 1.92) for x, y in a[1:-1]], (1.92, 1.92)], a, -.78, .0); Y.put("palace", "half-round window's corners", m, [f.place(0, 13.4, 0)]); b = M3(); b.strip([(x * 1.13, y * 1.13) for x, y in a], a, 0, .08); Y.put("travertine", "half-round window's frame", b, [f.place(0, 13.4, 0)])
    g = M3(); [g.block(x - .03, x + .03, -.36, -.3, 0, math.sqrt(max(.01, 1.9 ** 2 - x * x))) for x in (-1.4, -.95, -.48, 0, .48, .95, 1.4)]; g.block(-1.9, 1.9, -.36, -.3, 0, .07).block(-1.62, 1.62, -.36, -.3, .95, 1.0); Y.put("sash", "half-round window's bars", g, [f.place(0, 13.4, 0)]); Y.put("clear glass", "half-round window's glass", M3().block(-1.9, 1.9, -.34, -.33, 0, 1.9), [f.place(0, 13.4, 0)])
    # portal of the Via Poli and the doors of the Via della Stamperia, its terrace
    p = Frame(WEST, -7.9, -PI / 2); m = frame_(M3(), 2.0, 0, 3.6, .34, .2); m.block(-1.55, 1.55, 0, .5, 4.2, 4.38).block(-1.35, 1.35, 0, .12, 3.94, 4.2); [m.block(s * 1.3 - .16, s * 1.3 + .16, 0, .32, 3.5, 4.2) for s in (-1, 1)]; Y.put("travertine", "portal of the Via Poli", m, [p.place(0, .15, 0)]); Y.put("travertine", "portal step", M3().block(-1.3, 1.3, 0, .32, .0, .15), [p.place()], walked=True)
    Y.put("brass", "institute's plate", M3().block(-.3, .3, 0, .03, 0, .4), [p.place(1.95, 1.7, 0)])
    q = Frame(EAST, 0, PI / 2)
    for x, w, h in ((13.4, 1.3, 2.7), (17.4, 2.6, 3.0), (21.6, 1.3, 2.7)): Y.put("travertine", "side door frames", frame_(M3(), w, 0, h, .2, .1), [q.place(x, .1, 0)]); Y.put("closed door", "closed side doors", [m for m in [M3().block(-w / 2, w / 2, 0, .04, 0, h)] if [m.block(-w / 2 + .1 + (w - .1) * i / 4, -w / 2 + (w - .1) * (i + 1) / 4, .04, .07, a, b) for i in range(4) for a, b in ((.15, h * .42), (h * .47, h - .15))]][0], [q.place(x, .1, 0)])
    Y.put("travertine", "terrace of the Via della Stamperia", M3().block(11.0, 24.5, 0, .9, 4.3, 4.6).block(11.0, 24.5, 0, .7, 4.1, 4.3), [q.place()], cantilever=True); balustrade(Y, Frame(EAST + .72, 0, PI / 2), 11.1, 24.4, 4.6, .95, "terrace", piers=(11.4, 15.6, 19.8, 24.1), pitch=.34)
    for (x, z, t, L) in ((WEST, 0, -PI / 2, (-25, 0)), (EAST, 0, PI / 2, (0, 25))): fr = Frame(x, z, t); Y.put("travertine", "side string courses", M3().block(L[0], L[1], 0, .12, 5.75, 6.0).block(L[0], L[1], 0, .1, 13.0, 13.25), [fr.place()]); Y.put("travertine", "side eaves", sweep(M3(), [(L[0], 0), (L[1], 0)], [(-.2, 0), (.05, 0), (.1, .15), (.35, .25), (.42, .5), (-.3, .52)]), [fr.place(0, WING - .5, 0)]); Y.put("travertine", "side foot", M3().block(L[0], L[1] - 9.2 if x < 0 else L[1], 0, .1, 0, .9), [fr.place()]) if x > 0 else Y.put("travertine", "side foot", M3().block(-25, -0, 0, .1, 0, .15), [fr.place()])
    for P in ([(-24.87, -25), (-5.6, -25), (-5.6, -.6), (-24.87, -.6)], [(1.7, -25), (24.88, -25), (24.88, -.6), (1.7, -.6)], [(-5.9, -11.4), (2.0, -11.4), (2.0, -3.0), (-5.9, -3.0)]): r, l = hip(P[::-1], WING, .26, .12); Y.put("roof tiles", "palace roofs", r); Y.put("ridge tiles", "palace ridges", l)
    # the neighbours grown into it at the back
    Y.put("palace", "wing of the Stamperia", M3().block(8.2, 24.6, -36, -25.02, 0, 15.5)); r, l = hip([(8.2, -36), (24.6, -36), (24.6, -25.02), (8.2, -25.02)][::-1], 15.5, .3, .4); Y.put("roof tiles", "palace roofs", r); Y.put("ridge tiles", "palace ridges", l)
    for i in range(3): [blind(Y, Frame(24.6, -27 - 3.4 * i, PI / 2), 0, y) for y in (2.0, 6.6, 11.0)]
    # the court: its string courses, eaves and corner strips
    for x, z, t, L in ((-5.6, -17.7, PI / 2, 6.3), (1.7, -17.7, -PI / 2, 6.3), (-1.95, -11.4, PI, 3.65), (-1.95, -24.0, 0, 3.65)): Y.put("travertine", "court mouldings", M3().block(-L, L, 0, .09, 5.75, 5.98).block(-L, L, 0, .09, 13.0, 13.22).block(-L, L, 0, .28, WING - .45, WING - .1).block(-L, -L + .5, 0, .06, .14, 5.75).block(L - .5, L, 0, .06, .14, 5.75), [[x, 0, z, t]], cantilever=True)
    Y.put("sampietrini", "court paving", flat([(-5.6, -24.0), (-5.6, -11.4), (1.7, -11.4), (1.7, -24.0)][::1], .0, .14), walked=True)
    for x, z in ((-4.7, -12.3), (.8, -12.3), (.8, -23.0), (-4.7, -23.0)): Y.share("terracotta", "lemon tubs", 1, lambda: M3().lathe([(.24, 0), (.3, .05), (.36, .5), (.42, .52), (.42, .6), (.36, .6), (.34, .52), (0, .52)], 12), [x, .14, z, 0]); Y.share("bark", "lemon stems", 1, lambda: M3().beam((0, .5, 0), (.03, 1.3, 0), .06, .06), [x, .14, z, 0]); Y.share("foliage", "lemon crowns", 1, crown, [x, 1.75, z, 0]); Y.share("lemon", "lemons", 1, lambda: [m for m in [M3()] if [m.lathe([(.0, -.05), (.04, -.02), (.04, .03), (0, .06)], 5, .5 * math.cos(i * 2.4), .5 * math.sin(i * 2.4)) for i in range(7)]][0], [x, 1.6, z, 0])
    Y.put("travertine", "well of the court", M3().lathe([(.75, 0), (.75, .12), (.6, .14), (.55, .7), (.66, .78), (.66, .9), (.5, .9), (.5, .2), (0, .2)], 16), [[-1.9, .14, -17.7, 0]])


def crown():
    m = M3(); q = random.Random(2)
    for i in range(46):
        a, e = i * 2.4, math.asin(max(-1, min(1, (i + .5) / 23 - 1))); d = A(math.cos(a) * math.cos(e), math.sin(e) * .85, math.sin(a) * math.cos(e)); p = d * .5; s = np.cross(d, (0, 1, .1)); s = s / np.linalg.norm(s) * .2; u = np.cross(s, d); o = len(m.V); m.V += [tuple(p - s), tuple(p + u + d * .1), tuple(p + s), tuple(p - u * .8 + d * .06)]; m.F += [(o, o + 1, o + 2), (o, o + 2, o + 3), (o, o + 2, o + 1), (o, o + 3, o + 2)]
    m.lathe([(.0, -.36), (.34, -.2), (.42, .05), (.3, .32), (0, .42)], 8); return m


def blind(Y, f, x, y, w=1.1, h=1.9, shut=True):
    """a window of a floor that is not shown: its frame, a dark pane, its shutters open against the wall"""
    Y.share("travertine", "side window frames", ("b", w, h), lambda: frame_(M3(), w, 0, h, .15, .07, sill=True), f.place(x, y, 0)); Y.share("dark glass", "blind panes", ("b", w, h), lambda: M3().block(-w / 2, w / 2, 0, .015, 0, h), f.place(x, y, 0)); Y.share("sash", "window sashes", ("b", w, h), lambda: M3().block(-.03, .03, .01, .04, 0, h).block(-w / 2, w / 2, .01, .035, h * .6, h * .6 + .04), f.place(x, y, 0))
    if shut: [Y.share("shutter", "shutters", (w, h), lambda: M3().block(-w / 4 + .01, w / 4 - .01, 0, .045, 0, h), f.place(x + s * (w * .75 + .13), y, .015)) for s in (-1, 1)]


# ---- the rooms --------------------------------------------------------------------------------------------------------
def rooms(Y):
    for (x0, x1, z0, z1), a, b, look, (x, z, t) in CUTS: door(SITE, x, a, z, t, (z1 - z0) if t else (x1 - x0), b - a, look)
    for (x0, x1, z0, z1), a, b, look, (x, z, t) in CUTS:      # (their cases on both faces)
        if look == "portal": continue
        w = (z1 - z0) if t else (x1 - x0); th = (x1 - x0 if t else z1 - z0) - .2; f = Frame(x, z, t)
        for s in (0, PI): Y.share("travertine" if a < 1 else "door case", "door cases" if a > 1 else "stone door cases", (w, b - a), lambda: frame_(M3(), w, 0, b - a, .16, .05).block(-w / 2 - .22, w / 2 + .22, 0, .12, b - a + .16, b - a + .26), Frame(*f.pt(0, 0), t + s).place(0, a, th / 2))
    for n in ("vestibule", "bookshop", "print workshop", "exhibition room over the fountain", "room of the copper plates", "gallery behind the niche", "print study room"): ROOMS[n].cornice(Y)
    ST.cornice(Y); SD.cornice(Y, .7, .6)
    # stair
    fr = SITE; r = 6.15 / 38; Y0 = .15; m1 = Y0 + 19 * r
    steps(Y, "travertine step", "stair of the palace", fr, -10.2, -9.4, -PI / 2, 2.2, Y0, 19, r, .3, foot=0); steps(Y, "travertine step", "stair of the palace", fr, -7.3, -3.7, PI / 2, 2.2, m1, 19, r, .3, soffit=.24)
    Y.put("travertine step", "stair landings", M3().block(-11.4, -6.1, -3.7, -.8, m1 - .24, m1), walked=True); Y.put("travertine step", "stair landings", M3().block(-11.4, -6.1, -11.1, -9.4, PN - .25, PN), walked=True)
    rail(Y, [(-9.03, Y0 + .05, -9.35), (-9.03, m1, -3.75), (-8.47, m1, -3.75), (-8.47, PN, -9.35), (-9.1, PN, -9.35), (-11.28, PN, -9.35)])
    for s, u, k in (("W", 3.4, 0), ("W", 6.0, 1), ("W", 8.6, 2), ("E", 4.0, 3), ("E", 7.4, 0)): picture(Y, ST, s, u, 8.1, 1.5, 1.1, f"print {k + 1}")
    picture(Y, ST, "S", 2.55, 5.6, 2.2, 1.6, "print 5", "frame gilt"); Y.put("iron", "stair lantern", M3().block(-.02, .02, -.02, .02, 0, 3.3).lathe([(.05, -.9), (.24, -.75), (.3, -.1), (.05, .05)], 6), [[-8.75, 9.1, -6.0, 0]], cantilever=True); Y.put("lamp glass", "stair lantern's glass", M3().lathe([(.2, -.7), (.25, -.12)], 6), [[-8.75, 9.1, -6.0, 0]])
    for u in (3.4, 6.0, 8.6): picture(Y, ST, "W", u, 11.0, 1.2, .9, "print 2")
    item("bench", SITE, -7.0, .15, -9.9, 0)
    # vestibule: reception, benches, a bust, the plan of the house
    Y.put("walnut", "reception desk", M3().block(-1.3, 1.3, -.35, .35, 0, 1.02).block(-1.4, 1.4, -.45, .42, 1.02, 1.08).block(-1.15, 1.15, .35, .38, .15, .9), [[-15.4, .15, -5.7, PI]])
    for x in (-21.6, -14.6): item("bench", SITE, x, .15, -10.55, 0)
    for s in (0, 1): Y.share("travertine", "vestibule pilasters", 1, lambda: M3().block(-.3, .3, 0, .12, 0, 4.8).block(-.38, .38, 0, .2, 4.8, 5.1).block(-.36, .36, 0, .18, 0, .3), V.at("N", 5.9, 0) if s else V.at("S", 3.4, 0)); Y.share("travertine", "vestibule pilasters", 1, lambda: 0, V.at("N", 1.6, 0) if s else V.at("S", 9.4, 0)); Y.share("travertine", "vestibule pilasters", 1, lambda: 0, V.at("N", 10.6, 0) if s else V.at("S", 11.6, 0))
    hang(Y, V, "N", (7.4, 8.9), 2.0, w=1.1, h=1.5, kinds=("print 5", "print 3")); hang(Y, V, "S", (1.6, 2.4), 2.2, w=.6, h=.8); hang(Y, V, "E", (4.4,), 2.1, w=1.6, h=1.1, kinds=("print 5",)); hang(Y, V, "W", (1.1, 5.4), 2.1, w=1.0, h=1.3)
    for x in (-21.0, -15.0): Y.share("iron", "hanging lamps", 1, lambda: M3().block(-.012, .012, -.012, .012, .0, 1.6).lathe([(.05, 0), (.3, -.12), (.32, -.16)], 10), [x, 4.0, -7.8, 0], ) ; Y.share("lamp glass", "hanging lamps' globes", 1, lambda: M3().lathe([(.05, -.4), (.2, -.33), (.24, -.22), (.18, -.12)], 10), [x, 4.0, -7.8, 0])
    # bookshop
    for x in (-23.0, -21.4, -14.9, -13.2): mod("shop-shelves", SITE, x, .15, -1.2, PI)
    mod("shop-counter", SITE, -13.6, .15, -3.0, PI / 2); [vitrine(Y, SITE, x, .15, -2.2, 0, 1.3, 3) for x in (-19.4, -17.0)]; hang(Y, BK, "S", (4.6, 5.8, 7.0), 2.0, w=.8, h=1.1); hang(Y, BK, "W", (.9, 2.2), 2.1, w=.8, h=1.0); hang(Y, BK, "N", (1.4, 3.0, 9.0, 10.6), 2.0, w=1.0, h=.75, two=True)
    # the workshop: two presses, inking tables, trays, sheets on the line
    press(Y, SITE, -14.6, .15, -17.6, 0); press(Y, SITE, -10.6, .15, -21.2, PI / 2)
    for x, z in ((-21.5, -15.2), (-21.5, -20.4), (-15.0, -21.6)): item("workbench", SITE, x, .15, z, PI / 2 if x < -20 else 0)
    for x in (-12.6, -10.9, -9.2): rack(Y, WS, "S", -6.4 - x, 6)
    Y.put("rope", "drying lines", M3().block(-6.0, 6.0, -.008, .008, 0, .016), [[-14.6, 3.1, -13.6, 0], [-14.6, 3.1, -14.4, 0]], cantilever=True); Y.put("iron", "drying line posts", M3().block(-.03, .03, -.03, .03, 0, 3.0), [[x, .15, z, 0] for x in (-20.6, -8.6) for z in (-13.6, -14.4)])
    for i in range(18): Y.share(f"print {i % 4 + 1}", f"print {i % 4 + 1} sheets", "line", lambda: M3().block(-.27, .27, -.004, .004, -.75, 0), [r4(-20.0 + .62 * (i % 9) * 2), 3.1, -13.6 if i < 9 else -14.4, 0])
    hang(Y, WS, "W", (1.6, 4.6, 8.0, 11.4), 1.8, w=.9, h=1.2); hang(Y, WS, "N", (2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0), 2.2, w=1.1, h=.8, two=True); hang(Y, WS, "E", (4.4, 8.3), 2.1, w=.9, h=1.1); hang(Y, WS, "S", (8.2, 9.8, 15.6), 2.1, w=1.0, h=1.3)
    for z in (-14.0, -19.0): mod("shop-shelves", SITE, -23.7, .15, z - 2.3, PI / 2)
    # the exhibition room over the fountain
    hang(Y, EA, "N", (1.5, 3.0, 9.0, 10.6), 1.75, w=1.1, h=.8, two=True); hang(Y, EA, "E", (3.2, 4.9, 6.6, 8.3), 1.75, w=1.1, h=.8, two=True); hang(Y, EA, "S", (2.6, 3.0 + 3.0, 10.6), 1.8, w=.8, h=1.1); hang(Y, EA, "W", (5.0, 9.6), 1.8, w=.8, h=1.1)
    for x in (-21.0, -17.8, -14.8): vitrine(Y, SITE, x, PN, -6.2, 0, 1.9, 4)
    item("bench", SITE, -18.6, PN, -3.4, 0); item("bench", SITE, -14.6, PN, -3.4, 0); spots(Y, EA, -21.0, -10, -2); spots(Y, EA, -15.0, -10, -2)
    # the room of the copper plates
    for i in range(3): vitrine(Y, SITE, -20.6 + 5.2 * i, PN, -18.0, PI / 2, 1.9, 4); vitrine(Y, SITE, -18.0 + 5.2 * i, PN, -21.0, 0, 1.9, 4)
    for s, U in (("N", [1.6 + 1.62 * i for i in range(10)]), ("S", (2.0, 3.6, 5.2, 6.8, 8.4, 14.6, 16.2))):
        for i, u in enumerate(U):
            for j in range(3): picture(Y, EB, s, u, 1.25 + .72 * j, .8, .5, "copper wall" if (i + j) % 3 else f"print {(i + j) % 4 + 1}")
    hang(Y, EB, "E", (6.2, 8.0), 1.8, w=1.0, h=1.3); hang(Y, EB, "W", (4.4, 8.0, 11.6), 1.8, w=.9, h=1.2); [spots(Y, EB, x, -23, -13) for x in (-21.5, -15.3, -9.2)]; item("bench", SITE, -12.8, PN, -14.4, 0); item("bench", SITE, -21.0, PN, -14.4, 0)
    # the gallery behind the niche
    hang(Y, GL, "S", (1.3, 2.9, 4.5, 6.5, 8.5, 10.1, 11.7), 1.75, w=1.2, h=.85, two=True); hang(Y, GL, "N", (5.9, 7.5, 9.1, 10.7), 1.75, w=1.2, h=.85, two=True); hang(Y, GL, "W", (1.2, 2.8), 1.75, w=1.0, h=1.3); hang(Y, GL, "E", (4.9,), 1.75, w=1.0, h=1.3); item("bench", SITE, .9, PN, -7.6, 0); item("bench", SITE, 3.6, PN, -7.6, 0)
    for x in (-2.6, 1.0, 4.6): Y.share("iron", "hanging lamps", 1, lambda: 0, [x, 10.8, -7.9, 0]); Y.share("lamp glass", "hanging lamps' globes", 1, lambda: 0, [x, 10.8, -7.9, 0])
    # the study room
    for x in (6.0, 10.5, 19.0): item("refectory-table", SITE, x, PN, -18.0, PI / 2); [item("plain-chair", SITE, x + s * .85, PN, -18.0 + d, -s * PI / 2) for s in (-1, 1) for d in (-.6, .6)]
    for u in (1.2, 2.7, 4.2, 5.7, 12.0, 13.5, 15.0, 16.5, 18.0, 19.5): rack(Y, ER, "N", u, 6)
    for x in (3.5, 5.1, 6.7, 8.3, 9.9, 20.0, 21.6, 23.2): item("bookcase", SITE, x, PN, -12.0, PI)
    hang(Y, ER, "N", (1.9, 4.9, 8.6, 10.2, 13.0, 16.0, 19.0), 2.2, w=1.2, h=.9, two=True); hang(Y, ER, "E", (1.6, 3.4, 5.2, 7.0, 8.8, 10.6), 1.7, w=1.1, h=.8, two=True); hang(Y, ER, "W", (6.2,), 1.8, w=1.2, h=.9, two=True); hang(Y, ER, "S", (1.7, 4.1, 14.2, 16.8, 19.4), 3.3, w=1.3, h=1.0); hang(Y, ER, "S", (6.0, 10.6, 12.2), 1.8, w=.9, h=1.2)
    for x in (6.0, 10.5, 19.0): Y.share("iron", "hanging lamps", 1, lambda: 0, [x, 10.0, -18.0, 0]); Y.share("iron", "lamp rods", 1, lambda: M3().block(-.012, .012, -.012, .012, 0, .85), [x, 11.58, -18.0, 0]); Y.share("lamp glass", "hanging lamps' globes", 1, lambda: 0, [x, 10.0, -18.0, 0])
    sala(Y)


def sala(Y):
    """the Sala Dante: the duke's library of the 1720s, two storeys high, Dante's gallery from 1865, since 2013 hung with Roberto Mannino's paper reliefs 'Streams'; chairs for a lecture"""
    x0, x1, z0, z1 = SD.r; W, D = x1 - x0, z1 - z0; pil = lambda: M3().block(-.34, .34, 0, .16, 0, .45).block(-.27, .27, 0, .11, .45, 10.6).block(-.33, .33, 0, .16, 10.6, 10.75).block(-.38, .38, 0, .22, 10.75, 11.1)
    P = {"N": (.4, 4.0, 6.0, 10.6, 12.9, 15.7), "S": (.4, 4.8, 9.1, 13.4), "E": (.4, 2.9, 7.2, 9.7), "W": (.4, 6.3, 9.7)}      # (the pilasters between its windows, doors and panels)
    for s, U in P.items(): [Y.share("stucco", "hall pilasters", 1, pil, SD.at(s, u)) for u in U]
    Y.put("stucco", "hall frieze", band(rect_contour(x0, x1, z0, z1), [(.02, PN + 11.1), (.02, PN + 11.9), (-.3, PN + 11.9), (-.34, PN + 11.8), (-.26, PN + 11.65), (-.12, PN + 11.6), (-.1, PN + 11.1)]), cantilever=True)
    Y.put("stucco", "hall string", M3().block(6.3, 10.3, 0, .1, 7.15, 7.35).block(.7, 3.7, 0, .1, 7.15, 7.35), [SD.at("N", 0)])
    def stream(w, h, seed): return m3(cloth([[(w * (i / 6 - .5), 0, .06), (w * (i / 6 - .5) + .12 * math.sin(i * 1.7 + seed), -h * .33, .13 + .05 * math.sin(i * 2.1)), (w * (i / 6 - .5) + .16 * math.sin(i * 2.3 + seed), -h * .66, .1 + .05 * math.cos(i * 1.3)), (w * (i / 6 - .5), -h, .07)] for i in range(7)], 7, .055, (0, 0, 1), 11, 5, seed, (.7, 1.1), .6, .02))
    for s, u, w, y, h, k in (("N", 2.2, 2.6, 6.6, 5.0, 1), ("N", 5.0, 1.3, 6.6, 5.4, 2), ("N", 11.75, 1.6, 6.6, 5.4, 3), ("N", 14.3, 2.1, 6.6, 5.0, 4), ("N", 2.2, 2.6, 10.6, 2.9, 5), ("N", 8.3, 3.6, 10.6, 5.6, 6), ("N", 14.3, 2.1, 10.6, 2.9, 7), ("W", 3.4, 4.6, 6.6, 5.2, 8), ("W", 3.4, 4.6, 10.6, 3.1, 9), ("W", 8.0, 2.6, 10.6, 5.8, 10)): Y.put("paper", "streams of paper", stream(w, h, k), [SD.at(s, u, y, .02)], None, cantilever=True)
    for s, u, w, y, h in (("S", 7.0, 1.7, 5.2, 1.6), ("S", 11.2, 1.7, 5.2, 1.6), ("S", 2.6, 1.7, 5.2, 1.6), ("E", 1.65, 1.6, 5.4, 1.6), ("E", 8.4, 1.6, 5.4, 1.6)): picture(Y, SD, s, u, y, w, h, "print 5", "frame gilt")
    b = M3(); [b.block(x0 - .02, x1 + .02, z - .16, z + .16, 18.35, 18.74) for z in (z0 + D * .25, z0 + D * .5, z0 + D * .75)]; [b.block(x - .16, x + .16, z0 - .02, z1 + .02, 18.45, 18.74) for x in [x0 + W * i / 6 for i in range(1, 6)]]; Y.put("stucco", "coffered ceiling of the hall", b, cantilever=True)
    for i in range(6):
        for j in range(4): Y.share("gilt", "ceiling flowers", 1, lambda: M3().lathe([(.02, -.16), (.12, -.13), (.2, -.05), (.34, -.02), (.34, 0)], 10), [r4(x0 + W * (i + .5) / 6), 18.8, r4(z0 + D * (j + .5) / 4), 0])
    for x in (12.0, 20.0): Y.share("gilt", "chandeliers", 1, lustre, [x, 13.6, -6, 0]); Y.share("iron", "chandelier chains", 1, lambda: M3().block(-.015, .015, -.015, .015, 0, 4.9), [x, 13.55, -6, 0])
    for r in range(4):
        for k in range(6):
            if k != 3: item("plain-chair", SITE, 11.6 + 1.05 * r, PN, -9.4 + 1.0 * k + (.25 if k > 3 else 0), -PI / 2)
    item("lectern", SITE, 20.6, PN, -4.4, -PI / 2); item("refectory-table", SITE, 21.4, PN, -7.0, PI / 2); [item("fauteuil", SITE, 22.4, PN, z, -PI / 2) for z in (-7.6, -6.4)]


def lustre():
    m = small_lustre(); m.V = [tuple(c * 1.9 for c in v) for v in m.V]; return m


def interiors():
    out = []
    for n, R in ROOMS.items(): x0, x1, z0, z1 = R.r; P = [R.fr.pt(*p) for p in ((x0 - .02, z0 - .02), (x1 + .02, z0 - .02), (x1 + .02, z1 + .02), (x0 - .02, z1 + .02))]; out.append((f"inside {n}", {"type": "interior", "plan": {"points": [[r4(a), r4(b)] for a, b in P]}, "height": r4(R.y1 - R.y0 + .05), "at": [[0, r4(R.y0 - .02), 0, 0]]}))
    return out
