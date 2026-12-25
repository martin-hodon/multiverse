"""PENA PALACE (pena_palace.py): the way up -- road, arch, forecourt, the gate of pointed stones, the ramp in its tunnel --, the terrace and the wall walk with their
battlements, the small oval building of the telegraph, and the hill: granite, boulders and wood."""
from pena_old import *

R = random.Random(7); GREY = "grey wall"; F_ = -7.0
CUT = [(3.0, 12.6), (9.6, 11.4), (11.8, 9.3), (12.0, 6.4), (11.1, 4.0)]; CL, CR = offset(CUT, -1.45, False), offset(CUT, 1.45, False)
# ---- the terrace and the wall walk, one floor round the palace
WO = [(-38.6, 1.3), (-30.7, 2.3), (-19.0, 4.7), (-17.9, 6.9), (-8.1, 6.9), (-8.1, 16.9), (11.8, 15.9), (17.4, 11.6), (20.0, 14.8), (20.2, 17.6), (22.4, 20.7), (25.6, 21.5), (28.4, 20.7), (29.2, 21.7), (36.0, 18.6), (43.2, 17.3), (43.9, 17.9), (49.3, 14.4), (52.3, 8.2),
      (58.9, 4.7), (61.6, 4.7), (62.2, 1.6), (59.9, -1.2), (60.5, -4.5), (60.6, -7.9), (66.0, -10.0), (67.6, -12.2), (66.4, -13.9), (60.3, -12.7), (42.8, -28.4), (41.4, -29.8), (36.0, -31.2), (33.0, -30.2), (28.6, -31.2), (28.3, -33.0), (24.5, -35.2), (20.6, -32.4), (19.4, -29.6), (15.8, -28.8), (14.3, -26.2)]
OV = [*[polar((-4.75, 6.75), 3.4, a) for a in (96, 110, 138, 166, 194, 222, 250, 266)], (7.2, 4.35), *arc(((6.75, 6.1), 1.75), -70, 70, 6)][::-1]
BACK = [(19.7, -23.85), C.pt(0, 0), C.pt(16.5, 0), C.pt(16.5, .9), C.pt(23.2, .9), *mp([(30.8, -25.7), (30.8, 0), (25.2, 0), (25.2, -2.7), (6, -2.7), (6, 0), (0, 0), (0, -4.2)]), *arc(B2, 22, 222, 11), (24.3, 13.75), (17.95, 7.55), *arc(B1, 58, 215, 9), (15.15, 4.5), (20.7, 1.8), (16.5, -6.4), *NPX[17:33],
        (-26.9, -2.5), *[polar(TW, 7.62, a) for a in range(54, 135, 9)]]
PLAT = WO + BACK; flat("cobbles", "terrace and wall walk", PLAT, G - .02, holes=[CL + CR[::-1], offset(OV, -.3)])
WR = WO[::-1]; W.ring(WR, -10.0, G, GREY, closed=False, bands=[(-8.6, "rock foot")], skip=(len(WO) - 6,)); k0 = len(WO) - 6
seg = lambda P, **kw: parapet(P, G, GREY, h=.55, t=.42, closed=False, name="wall walk parapets", **{"crest_": ("step", .8, 1.15), "corbel": .85, **kw})
seg(WR[:35]); seg([(-8.1, 16.9), (-8.1, 6.9)]); seg([(-8.1, 6.9), (-14.0, 6.9)]); seg([(-16.0, 6.9), (-17.9, 6.9), (-19.0, 4.7), (-30.7, 2.3), (-34.4, 1.83)]); seg([(-37.2, 1.48), (-38.6, 1.3)], corbel=False)
def pepperpot(x, z, y, r=.75, h=2.3, foot=1.6, role=GREY, melon=True):
    """a look-out turret on a corbelled foot, its cap ribbed like a melon"""
    Y.put("stone trim", "look-out turret feet", lathe([(.06, y - foot), (r * .5, y - foot * .7), (r * .8, y - foot * .35), (r * 1.12, y - .1), (r * 1.12, y + .08)], 12, x=x, z=z)); Y.put(role, "look-out turrets", lathe([(r, y), (r, y + h)], 12, x=x, z=z))
    m = M3(); m.lathe([(r * 1.15, y + h), (r * 1.15, y + h + .16)], 12, x=x, z=z); n = 24; prof = [(1.02, 0), (1.0, .35), (.82, .68), (.5, .92), (.12, 1.05)] if melon else [(1.0, 0), (.5, 1.0), (.05, 2.0)]
    m.rings([[(x + r * a * (1 + .06 * (-1) ** j) * math.cos(2 * PI * j / n), y + h + .16 + r * v, z + r * a * (1 + .06 * (-1) ** j) * math.sin(2 * PI * j / n)) for j in range(n)] for a, v in prof]); m.lathe([(.1, y + h + .1 + r * prof[-1][1]), (.16, y + h + .3 + r * prof[-1][1]), (.03, y + h + .75 + r * prof[-1][1])], 8, x=x, z=z); Y.put("stone trim", "look-out turret caps", m)
    for a in (0, 90, 180, 270): blind(x + r * math.cos(math.radians(a + 45)), z + r * math.sin(math.radians(a + 45)), (math.cos(math.radians(a + 45)), math.sin(math.radians(a + 45))), .28, y + .9, .8, "flat", surround("plain", w=.08, d=.03)) if False else None
for i in (13, 16, 30): pepperpot(*WO[i], G, melon=i != 13)
for x, z in ((-1.9, 17.2), (4.8, 16.9), (11.9, 16.5)):      # (the round buttresses under the terrace, a turret on each)
    Y.put(GREY, "terrace buttresses", lathe([(1.75, -9.5), (1.3, -1.0), (1.3, -.7)], 14, x=x, z=z)); Y.put("stone trim", "buttress rings", lathe([(1.3, -.75), (1.6, -.35), (1.6, -.05), (1.3, -.05)], 14, x=x, z=z)); Y.put(YEL, "buttress turrets", lathe([(1.1, -.1), (1.1, 2.0)], 14, x=x, z=z)); crest(Y, "stone trim", "corbel tables", circle(x, z, 1.1, 10), 1.9, .66, lambda w: corbels(w, .4, .12)); Y.put("stone trim", "buttress turret tops", lathe([(1.3, 1.95), (1.3, 2.25)], 14, x=x, z=z)); crest(Y, "stone trim", "merlons step", circle(x, z, 1.2, 8), 2.2, .9, lambda w: merlon(w, .6, .26))
for (x0, z0), (x1, z1) in (((-1.9, 16.63), (4.8, 16.29)), ((4.8, 16.29), (11.8, 15.94))):      # (blind arches between them)
    mx, mz = (x0 + x1) / 2, (z0 + z1) / 2; Y.share("stone trim", "terrace blind arches", 1, lambda: outline_band(M3(), arch(4.2, 0, 3.4, "point"), .35, .12), SITE.place(mx, -7.2, mz + .04, math.atan2(.05, .9987)))
for x, z, yaw in ((-24.8, 3.52, -.2),): Y.share("stone trim", "terrace blind arches", 1, lambda: 0, SITE.place(x, -7.0, z, yaw))
# the oval building: red, its door carved
OV = [p for p in OV]
W.ring(OV, G - .05, 3.1, "red wall", bands=[(.35, "stone foot")]); OI = gon((-4.75, 6.75), 2.8, 10, 236); room("telegraph room", OI, G + .1, 2.8, "plaster cream", "marble floor", dado=("passage tile", 1.55), cornice=False); slab("telegraph roof", OV, 2.95, 3.1, "roof walk"); slab("telegraph bed", OI, -.05, .08)
moulding(Y, "stone trim", "telegraph coping", OV, [(-.35, 0), (.1, 0), (.16, .1), (.1, .2), (-.35, .2)], 3.08); ray((-4.75, 6.75), 3.0, 236, 1.35, .1, 1.55, "semi", (.6, .8), floor=.1, dress=[surround("hood beads", "carved stone", .3, .14), casing(both=False)])
# ---- the ramp
def strip(role, name, P, w, y=lambda i: 0, edge=None):
    """a way along points (x, z, y), w wide"""
    L, Q = offset([p[:2] for p in P], -w / 2, False), offset([p[:2] for p in P], w / 2, False); b = Buf()
    for i in range(len(P) - 1): b.poly([(L[i][0], P[i][2], L[i][1]), (Q[i][0], P[i][2], Q[i][1]), (Q[i + 1][0], P[i + 1][2], Q[i + 1][1])], (0, 1, 0)); b.poly([(L[i][0], P[i][2], L[i][1]), (Q[i + 1][0], P[i + 1][2], Q[i + 1][1]), (L[i + 1][0], P[i + 1][2], L[i + 1][1])], (0, 1, 0))
    Y.put(role, name, b, walked=True); return L, Q
RAMP = [(-18.0, 15.6, F_), (-16.6, 15.5, F_), (-8.1, 14.1, -6.05), (3.0, 12.6, -3.5), (9.6, 11.4, -1.95), (11.8, 9.3, -1.2), (12.0, 6.4, -.55), (11.1, 4.0, -.02)]; RL, RQ = strip("cobbles", "ramp to the terrace", RAMP, 3.0); b = Buf()
for S, o in ((RL, 1), (RQ, -1)): [b.poly([(S[i][0], -15.02, S[i][1]), (S[i + 1][0], -15.02, S[i + 1][1]), (S[i + 1][0], RAMP[i + 1][2], S[i + 1][1]), (S[i][0], RAMP[i][2], S[i][1])], ((RL[i][0] - RQ[i][0]) * o, 0, (RL[i][1] - RQ[i][1]) * o)) for i in range(1, len(RAMP) - 1)]
Y.put("grey wall", "ramp bed", b, kind="wall")
b = Buf()      # (the strip of turf between the gate's rock and the terrace's foot)
for P in ([(-17.3, -8.6, 6.8), (-10.0, -8.75, 6.8), (-10.0, -8.75, 8.8), (-17.3, -8.6, 8.8)], [(-10.0, -8.75, 6.8), (-7.6, -7.95, 6.8), (-7.6, -7.65, 10.4), (-10.0, -7.95, 10.4), (-10.0, -8.75, 8.8)]): b.poly(P, (0, 1, 0))
Y.put("hill", "turf under the terrace", b)
b = M3(); [b.block(-20.9 + .3 * i + .01, -20.6 + .3 * i - .01, 14.05, 16.95, F_ - .1, F_ + .05) for i in range(12)]; Y.put("dark wood", "drawbridge", b)      # (the bridge that cannot be drawn, its chains let into the gate's face)
c = M3()
for z in (13.98, 17.02): [c.beam((-20.7 + 3.62 * i / 14, F_ + .06 + 4.0 * i / 14, z), (-20.7 + 3.62 * (i + .9) / 14, F_ + .06 + 4.0 * (i + .9) / 14, z), .1 if i % 2 else .035, .035 if i % 2 else .1) for i in range(14)]
Y.put("iron", "drawbridge chains", c)
tn = RAMP[2:4]; PT = [(-7.75, 14.05, -6.05), *[(-7.75 + 10.75 * k / 6, 14.05 - 1.45 * k / 6, -6.05 + 2.55 * k / 6) for k in range(1, 7)]]; TL, TQ = offset([p[:2] for p in PT], -1.45, False), offset([p[:2] for p in PT], 1.45, False); b, v = Buf(), Buf()
for i in range(6):
    for S, sg in ((TL, 1), (TQ, -1)): b.poly([(S[i][0], PT[i][2] - .1, S[i][1]), (S[i + 1][0], PT[i + 1][2] - .1, S[i + 1][1]), (S[i + 1][0], PT[i + 1][2] + 1.7, S[i + 1][1]), (S[i][0], PT[i][2] + 1.7, S[i][1])], ((TQ[i][0] - TL[i][0]) * sg, 0, (TQ[i][1] - TL[i][1]) * sg))
    X = lambda i, a: (lambda t: (TL[i][0] + (TQ[i][0] - TL[i][0]) * t, PT[i][2] + 1.68 + 1.35 * math.sin(a), TL[i][1] + (TQ[i][1] - TL[i][1]) * t))((1 - math.cos(a)) / 2)
    for j in range(8): a0, a1 = PI * j / 8, PI * (j + 1) / 8; v.poly([X(i, a0), X(i, a1), X(i + 1, a1), X(i + 1, a0)], (math.cos(a0) * 0, -1, 0))
Y.put("tunnel wall", "tunnel walls", b); Y.put("tunnel vault", "tunnel vault", v)
b = Buf(); hs = [p[2] for p in RAMP[3:]]
for S, o in ((CL, 1), (CR, -1)):      # (the open cutting: red walls on both sides, a breast wall over the terrace)
    E_ = offset(CUT, (-1.75 if o > 0 else 1.75), False)
    for i in range(4):
        n = ((CR[i][0] - CL[i][0]) * o, 0, (CR[i][1] - CL[i][1]) * o); q = lambda P, y0, y1: [(P[i][0], y0[0], P[i][1]), (P[i + 1][0], y0[1], P[i + 1][1]), (P[i + 1][0], y1, P[i + 1][1]), (P[i][0], y1, P[i][1])]
        b.poly(q(S, (hs[i] - .1, hs[i + 1] - .1), 1.0), n); b.poly(q(E_, (-.05, -.05), 1.0), tuple(-c for c in n)); b.poly([(S[i][0], 1.0, S[i][1]), (S[i + 1][0], 1.0, S[i + 1][1]), (E_[i + 1][0], 1.0, E_[i + 1][1]), (E_[i][0], 1.0, E_[i][1])], (0, 1, 0))
    b.poly([(S[-1][0], 0, S[-1][1]), (E_[-1][0], 0, E_[-1][1]), (E_[-1][0], 1, E_[-1][1]), (S[-1][0], 1, S[-1][1])], (CUT[-1][0] - CUT[-2][0], 0, CUT[-1][1] - CUT[-2][1]))
e0, e1 = offset(CUT, -1.75, False)[0], offset(CUT, 1.75, False)[0]; dx = (-1, 0, .13)
b.poly([(e0[0], -.05, e0[1]), (e1[0], -.05, e1[1]), (e1[0], 1.0, e1[1]), (e0[0], 1.0, e0[1])], dx); b.poly([(CL[0][0], -.75, CL[0][1]), (CR[0][0], -.75, CR[0][1]), (CR[0][0], 1.0, CR[0][1]), (CL[0][0], 1.0, CL[0][1])], tuple(-c for c in dx)); b.poly([(e0[0], 1.0, e0[1]), (e1[0], 1.0, e1[1]), (CR[0][0], 1.0, CR[0][1]), (CL[0][0], 1.0, CL[0][1])], (0, 1, 0))
Y.put("red wall", "ramp walls", b)
# ---- the gatehouse
GX = rect(N, -17.0, -8.1, 11.2, 20.0); GT = -1.6
W.ring(GX, -9.5, GT, "yellow wall", skip=(1,), roles={3: "gate field"}, bands=[(-8.4, "rock foot")]); W.ring(rect(N, -16.0, -8.8, 12.4, 17.5), F_ - .1, GT - .5, "gate yellow", out=False, bands=[(F_ + .9, "stone foot")]); flat("ceiling plain", "gate passage ceiling", rect(N, -16.0, -8.8, 12.4, 17.5), GT - .5, up=False)
W.op((-16.5, 15.5), (-1, 0), 3.1, F_, -4.75, "shoe", (.8, .8), role="gate stone", floor=F_, walk=False); W.op((-8.3, 14.1), (1, 0), 2.7, -6.1, -4.2, "semi", (.8, 1.0), role="gate stone", floor=-6.1, walk=False); W.ring([(-7.75, 12.55), (-7.75, 15.6)], -6.3, -2.7, "tunnel wall", closed=False); W.ring([(-8.1, 16.9), (-8.1, 6.9)], GT, G, GREY, closed=False); W.ring([(-8.1, 11.3), (-8.1, 6.9)], -10.0, GT, GREY, closed=False, bands=[(-8.6, "rock foot")])
slab("gate roof", GX, GT - .3, GT, "roof walk", holes=[offset([(-12.7, 13.2), (-9.4, 13.2), (-8.6, 15.2), (-9.4, 17.3), (-12.7, 17.3)], -.3)]); Y.parts[-1][1].update(kind="prism", walked=True)
def diamonds(w, h, s=.36):
    """a unit of the wall of pointed stones: rows of low pyramids"""
    m = Buf(); n, k = round(w / s), round(h / s); a, b_ = w / n, h / k
    return n, k, a, b_
b = Buf(); o = arch(3.1 + 1.5, F_, -4.75, "shoe", 14); sx = -17.02; n, k = 24, 15; a, c = 8.8 / n, 5.0 / k
for i in range(n):
    for j in range(k):
        z, y = 11.2 + a * i, -7.0 + c * j; mz, my = z + a / 2, y + c / 2
        if any(inside((zz - 15.5, yy), o) for zz in (z + .02, z + a - .02, mz) for yy in (y, y + c)): continue
        P = [(sx, y, z), (sx, y, z + a), (sx, y + c, z + a), (sx, y + c, z)]; t = (sx - .13, my, mz)
        for u, v_ in zip(P, P[1:] + P[:1]): b.poly([u, v_, t], (-1, 0, 0))
Y.put("gate stone", "pointed stones", b); m = M3(); P = rel(Op((0, 0), (0, 1), 3.1, F_, -4.75, "shoe")); outline_band(m, P, .72, .18)
for r in (.16, .4, .62):
    L = offset(P, -r, False); ac, nx_ = 0, .1
    for p, q in zip(L, L[1:]):
        s = math.dist(p, q)
        while nx_ <= ac + s: t = (nx_ - ac) / s; knob(m, (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, .17), .115); nx_ += .27
        ac += s
Y.put("gate stone", "gate arch", m, [SITE.place(-17.0, F_, 15.5, -PI / 2)]); m = M3()
m.block(-4.7, 4.7, -.1, .3, -.55, -.2); tube(m, [(-4.6 + .4 * i, -.2, .22) for i in range(24)], .13, 6, twist=2.4, lobes=2, depth=.25)
for i in range(20): knob(m, (-4.5 + .47 * i, -.38, .3), .14)
for i, x in enumerate((-3.0, -1.6, 0, 1.6, 3.0)):
    O = [(-.42, .75), (-.36, .28), (0, -.1), (.36, .28), (.42, .75), (0, .9)]; m.rings([[(x + u * k_, .2 + v * k_, z) for u, v in O] for z, k_ in ((-.08, 1), (.12, 1), (.2, .8))])
    m.block(x - .05, x + .05, .18, .26, .28, .85); m.block(x - .22, x + .22, .18, .26, .58, .68) if i != 2 else [knob(m, (x + u, .2 + v, .2), .1) for u, v in ((0, .5), (-.2, .3), (.2, .3), (0, .15))]
Y.put("gate stone", "gate cornice with the shields", m, [SITE.place(-17.0, GT, 15.6, -PI / 2)])
parapet([GX[0], (-9.6, 11.2)][::-1], GT, "yellow wall", h=.5, t=.35, closed=False) if False else None
parapet([(-13.9, 11.2), (-8.1, 11.2)], GT, "yellow wall", h=.45, t=.35, closed=False); parapet([(-17.0, 11.2), (-16.1, 11.2)], GT, "yellow wall", h=.45, t=.35, closed=False, crest_=None, corbel=False); parapet([(-17.0, 20.0), (-17.0, 11.2)], GT, "gate stone", h=.6, t=.3, closed=False, crest_=None, corbel=False); parapet([(-10.6, 20.0), (-17.0, 20.0)], GT, "yellow wall", h=.45, t=.35, closed=False)
for z in (11.2, 20.0):      # (the corner turrets, scaled with points)
    m = M3(); x, r, y0 = -17.0, .74, GT - .6; m.lathe([(.08, y0 - 1.7), (.3, y0 - 1.3), (.62, y0 - .6), (.9, y0 - .1), (.9, y0 + .1)], 12); m.lathe([(r, y0 + .05), (r, y0 + 2.6)], 16)
    for j in range(9):
        for i in range(16):
            if 3 <= j <= 7 and i % 4 == (2 if z < 15 else 2): continue
            t0, t1 = (2 * PI * (i + q) / 16 for q in (0, 1)); ya, yb = y0 + .12 + .27 * j, y0 + .12 + .27 * (j + 1); f = lambda rr, t, yy: (rr * math.cos(t), yy, rr * math.sin(t)); v0 = len(m.V); m.V += [f(r + .01, t0, ya), f(r + .01, t1, ya), f(r + .01, t1, yb), f(r + .01, t0, yb), f(r + .12, (t0 + t1) / 2, (ya + yb) / 2)]; m.F += [(v0 + 4, v0 + (q + 1) % 4, v0 + q) for q in range(4)]
    m.lathe([(.95, y0 + 2.55), (.95, y0 + 2.75), (.8, y0 + 2.8)], 12); m.rings([[(.84 * a * (1 + .07 * (-1) ** j) * math.cos(PI * j / 12), y0 + 2.78 + v, .84 * a * (1 + .07 * (-1) ** j) * math.sin(PI * j / 12)) for j in range(24)] for a, v in ((1, 0), (1, .3), (.8, .65), (.42, .92), (.1, 1.0))]); m.lathe([(.12, y0 + 3.7), (.17, y0 + 3.95), (.03, y0 + 4.4)], 8)
    Y.put("gate stone", "gate turrets", m, [SITE.place(x, 0, z)])
HX = [(-12.7, 13.2), (-9.4, 13.2), (-8.6, 15.2), (-9.4, 17.3), (-12.7, 17.3)]; W.ring(HX, GT, 4.3, "yellow wall"); slab("gate tower roof", HX, 4.1, 4.3, "roof flat"); parapet(HX, 4.3, h=.7, t=.4, corbel=.75, crest_=("step", .8, 1.1), name="gate tower parapet")
for x, z in ((-11.4, 12.0), (-9.3, 16.4)): Y.put("yellow wall", "gate round towers", lathe([(1.2, GT - .02), (1.2, 2.3)], 14, x=x, z=z)); crest(Y, "stone trim", "corbel tables", circle(x, z, 1.2, 10), 2.3, .74, lambda w: corbels(w, .42, .14)); Y.put("stone trim", "gate round tower tops", lathe([(1.42, 2.35), (1.42, 2.75)], 14, x=x, z=z)); crest(Y, "stone trim", "merlons step", circle(x, z, 1.28, 8), 2.7, .98, lambda w: merlon(w, .75, .3))
def arms():
    """the arms of Portugal and Saxony over the gate, crowned, a knight's helm and branches beside"""
    m = M3(); O = [(-.6, 1.5), (-.6, .55), (-.35, .12), (0, -.1), (.35, .12), (.6, .55), (.6, 1.5)]; m.rings([[(u * k, .7 + (v - .7) * k, z) for u, v in O] for z, k in ((-.05, 1), (.14, 1), (.2, .9))])
    for u, v in ((0, .75), (0, 1.05), (0, .45), (-.2, .75), (.2, .75)): m.rings([[(u + a * .08, v + b * .1, z) for a, b in ((-1, 1), (1, 1), (1, -.3), (0, -1), (-1, -.3))] for z in (.18, .25)])
    for i in range(7): a = PI * i / 6; m.block(-.42 * math.cos(a) - .06, -.42 * math.cos(a) + .06, .0, .2, 1.5, 1.75 + .28 * math.sin(a)); knob(m, (-.42 * math.cos(a), 1.82 + .28 * math.sin(a), .1), .09)
    m.block(-.55, .55, 0, .24, 1.5, 1.62)
    for s in (-1, 1): tube(m, [(s * .1, -.35, .05), (s * .55, -.15, .06), (s * .85, .4, .06), (s * .88, 1.0, .06), (s * .72, 1.45, .05)], [.05, .07, .07, .06, .03], 5); [ellipsoid(m, (s * (.62 + .3 * math.sin(PI * i / 6)), -.05 + .27 * i, .1), (.1, .15, .05), 5, 3) for i in range(6)]
    return m
Y.put("carved stone", "arms over the gate", arms(), [SITE.place(-12.68, 1.0, 15.25, -PI / 2)]); blind(-11.4, 13.2, (0, -1), .8, 1.4, .9); blind(-11.0, 17.3, (0, 1), .8, 1.4, .9)
Y.put("iron", "gate flag staff", lathe([(.05, GT), (.05, 7.4), (.1, 7.45), (.02, 7.6)], 6, x=-13.6, z=17.9)); f = M3().sheet([[(-13.6 + .02, 7.2 - j * 1.1, 17.95 + 1.7 * i / 6) for i in range(7)] for j in (0, 1)], .01); f.V = [(x + .12 * math.sin((z - 17.95) * 3.4), y, z) for x, y, z in f.V]; Y.put("flag white", "flag, white", f); f = M3().sheet([[(-13.58, 7.2 - j * 1.1, 17.95 + .85 * i / 3) for i in range(4)] for j in (0, 1)], .022); f.V = [(x + .12 * math.sin((z - 17.95) * 3.4), y, z) for x, y, z in f.V]; Y.put("flag blue", "flag, blue", f)
for P in ([(-16, 17.0), (-8.8, 15.7), (-8.8, 17.5), (-16, 17.5)], [(-16, 12.4), (-8.8, 12.4), (-8.8, 12.75), (-16, 14.05)]): slab("kerbs of the gate passage", P, -9, -5.9, "stone foot")
stair("stair stone", "stair to the gate roof", (-15.0, 11.15), (-15.0, 6.95), 1.6, GT, G - .01, ground=-9.5)
for x in (-15.95, -14.05): rampwall("grey wall", "gate stair parapet", (x, 11.1), (x, 7.0), GT, G, .28, .9, -9.0)
# ---- the arch over the road, a walk upon it from the gate's roof
BR = rect(N, -10.6, -7.0, 20.0, 33.0); W.ring(BR, -9.5, GT, "yellow wall", skip=(0,)); slab("arch walk bed", BR, GT - .3, GT - .02, "roof walk"); flat("terracotta", "walk over the arch", BR, GT)
parapet([BR[1], BR[2], BR[3], BR[0]], GT, "yellow wall", h=.5, t=.4, closed=False, corbel=.8)
W.op((-8.8, 25.6), (-1, 0), 3.6, -7.35, -5.3, "shoe", (2, 2), role="gate stone", floor=-7.3, walk=False)
def tympanum():
    """blue and white tiles between the great arch and the lower one"""
    I, O = arch(3.9, 0, 1.75, "shoe", 14), arch(6.2, 0, 1.75, "semi", 14); b = Buf(); us = [-3.09 + 6.18 * i / 26 for i in range(27)]
    def top(P, u): ys = [a[1] + (c[1] - a[1]) * (u - a[0]) / (c[0] - a[0]) for a, c in zip(P, P[1:]) if (a[0] - u) * (c[0] - u) <= 0 and a[0] != c[0]]; return max(ys) if ys else 0
    for a, c in zip(us, us[1:]): b.poly([(a, top(I, a), .03), (c, top(I, c), .03), (c, top(O, c), .03), (a, top(O, a), .03)], (0, 0, 1))
    return b
def voussoirs():
    m = M3(); 
    for i in range(23):
        a0, a1 = PI * i / 23 + .015, PI * (i + 1) / 23 - .015; r0, r1 = 3.1, 3.65 + .12 * (i % 2); m.rings([[(-r * math.cos(a), 1.75 + r * math.sin(a), z) for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))] for z in (-.05, .12 + .04 * (i % 2))])
    outline_band(m, arch(3.6, 0, 2.05, "shoe", 14), .3, .1); return m
for s in (-1, 1): at = SITE.place(-8.8 + 1.8 * s, -7.05, 25.6, s * PI / 2); Y.share("tile panel", "arch tiles", 1, tympanum, at); Y.share("gate stone", "arch stones", 1, voussoirs, at)
# ---- the forecourt and the road
FC_ = [(-34.3, 5.9), (-34.4, 1.9), (-30.7, 2.4), (-19.0, 4.8), (-17.9, 7.0), (-17.05, 7.0), (-17.05, 20.05), (-10.6, 20.05), (-10.6, 31.5), (-21.8, 32.0), (-25.0, 37.8), (-31.0, 39.6), (-36.4, 34.2), (-35.3, 25.7)]; flat("cobbles", "forecourt", FC_, F_ + .005)
ROAD = [(-10.8, 25.6, F_), (-7.0, 25.6, F_ - .1), (2.0, 24.4, -7.9), (8.0, 25.2, -8.6), (11.6, 28.6, -9.2), (11.8, 33.0, -9.8), (8.0, 37.0, -10.5), (1.0, 39.2, -11.2), (-12.0, 43.0, -12.5), (-26.0, 48.5, -13.9), (-36.0, 54.0, -14.97)]
fine = [ROAD[0]]
for a, b_ in zip(ROAD, ROAD[1:]): k = max(1, round(math.dist(a, b_) / 2.2)); fine += [tuple(a[i] + (b_[i] - a[i]) * t / k for i in range(3)) for t in range(1, k + 1)]
strip("cobbles", "road", ROAD[1:], 4.6); strip("cobbles", "road", ROAD[:2], 3.4); OUT = [(-10.6, 32.95), (-21.8, 32.0), (-25.0, 37.8), (-31.0, 39.6), (-36.4, 34.2), (-35.4, 25.7)][::-1]
def fence(P, y, role="yellow wall", foot=-14.5, h=1.0):
    W.ring(P, foot, y, role, closed=False); parapet(P, y, role, h=h * .5, t=.4, closed=False, crest_=("step", .6, 1.0), corbel=False, name="garden walls")
fence(OUT, F_)
rl = offset([p[:2] for p in ROAD], 2.55, False); ry = [p[2] for p in ROAD]
for i in range(1, 8): rampwall("yellow wall", "road parapets", rl[i], rl[i + 1], ry[i], ry[i + 1], .35, .75, ry[i] - 1.5)
# ---- the kitchen's terrace
KT0 = -2.4; KTP = [(-38.6, 6.1), (-34.2, 6.1), (-35.2, 25.6), (-57.2, 23.4), (-56.4, 15.3), (-47.4, 15.3), (-47.4, 8.0), (-38.6, 8.0)]; flat("yard stone", "kitchen terrace", KTP, KT0)
kt = [(-34.35, 1.8), (-34.2, 6.1), (-35.2, 25.6), (-57.2, 23.4), (-56.4, 15.3), (-55.2, 15.3)][::-1]; W.ring(kt, -10.5, KT0, GREY, closed=False, bands=[(-8.6, "rock foot")]); parapet(kt[:5], KT0, YEL, h=.5, t=.4, closed=False, crest_=("horn", .8, 1.05), corbel=.85); pepperpot(-35.2, 25.6, KT0, role=YEL)
stair("stair stone", "stair to the kitchen terrace", (-35.8, 6.15), (-35.8, 1.72), 2.6, KT0, G - .01, ground=-9.0); rampwall(GREY, "kitchen stair parapet", (-34.35, 6.1), (-34.35, 1.9), KT0, G, .28, .9, -9.5); rampwall(GREY, "kitchen stair parapet", (-37.25, 6.1), (-37.25, 1.6), KT0, G, .28, .9, -9.5)
stair("stair stone", "kitchen steps", (-43.0, 10.2), (-43.0, 8.05), 1.9, KT0, KF)

# ==== THE HILL =======================================================================================================
COVER = [(PLAT, -.7), (FC_, F_ - .5), (KTP, KT0 - .7), (YP, -.6), (NPX, -.7), (KX, KF - .8), (GX, F_ - .5), (BR, F_ - .5), (gon(TW, 10.0, 20, 0), -1.7), (gon(TT, 3, 12, 0), -.8), (MP, -.7), (QX, -.7), (CX, -.7), (KT(), -.7), ([*CT, *CTP[3:]], -.7), (SXP, -.7), ([(-27, -11), (-27, -23), (-6.9, -27), (-6.9, -20)], -.7)]
CTRL = [(-6, 19, -6.8), (6, 18.5, -7.2), (15, 17, -6.8), (20, 21, -6.2), (30, 23, -5.6), (44, 22, -5.2), (55, 13, -5.2), (66, 3, -5), (71, -12, -5.2), (55, -22, -4.6), (42, -33, -4.6), (27, -39, -5), (17, -31, -4.6), (4, -32.5, -4.8), (-12, -30, -5.4), (-30, -27, -6.0), (-42, -18, -7.4), (-59, -6, -8.6), (-59.5, 12, -9), (-60, 25, -9.5), (-46, 28, -9.6), (-40, 36, -10.4),
        (-31, 43, -10.8), (-18, 35, -10.2), (-2, 31, -9.2), (5, 31, -9.6), (17, 28, -8.8), (18, 38, -10.4), (30, 34, -9.4), (50, 28, -8.8), (0, 47, -12.4), (20, 50, -12.8), (-50, 44, -12.8)]
X0, X1, Z0, Z1 = -84, 92, -62, 68; CTRL += [(x, z, -15.3) for x in range(X0, X1 + 1, 22) for z in (Z0, Z1)] + [(x, z, -15.3) for z in range(Z0, Z1 + 1, 21) for x in (X0, X1)] + [(p[0], p[1], p[2] - .25) for p in fine[2:]]
deep = [(offset(P, -1.1) if len(P) < 30 else P, y) for P, y in COVER]
for p, q in zip(RAMP[1:], RAMP[2:-1]): L_, Q_ = offset([p[:2], q[:2]], -4.2, False), offset([p[:2], q[:2]], 4.2, False); deep.append((L_ + Q_[::-1], min(p[2], q[2]) - .8))      # (dug out for the tunnel)
def noise(x, z): return .9 * math.sin(x * .31 + 1.3 * math.sin(z * .17)) * math.sin(z * .27 + 1.1 * math.sin(x * .13)) + .45 * math.sin(x * .73 + z * .41) * math.sin(z * .66 - x * .22)
def ground(x, z):
    """the hill's height: under the floors, along the road, between the points given"""
    lv = [y for P, y in deep if inside((x, z), P)]
    if lv: return min(lv)
    if min(x - X0, X1 - x, z - Z0, Z1 - z) < 1: return -15.02
    s = t = 0
    for a, b_, h in CTRL: w = 1 / ((x - a) ** 2 + (z - b_) ** 2 + .3) ** 1.7; s += w; t += w * h
    rd = min((math.hypot(x - p[0], z - p[1]), p[2]) for p in fine); k = min(1, max(0, (rd[0] - 3.2) / 4)); h = t / s
    h = (rd[1] - .16) * (1 - k) + (h + noise(x, z) * k) * k; edge = min(1, min(x - X0, X1 - x, z - Z0, Z1 - z) / 14); return max(-15.02, -15.02 + (h + 15.02) * edge)
gx = [X0 + 2.0 * i for i in range((X1 - X0) // 2 + 1)]; gz = [Z0 + 2.0 * i for i in range((Z1 - Z0) // 2 + 1)]; H = [[ground(x, z) for z in gz] for x in gx]; grass, rock = Buf(), Buf(); SL = {(i, j): max(H[i + a][j + c] for a in (0, 1) for c in (0, 1)) - min(H[i + a][j + c] for a in (0, 1) for c in (0, 1)) > 1.9 for i in range(len(gx) - 1) for j in range(len(gz) - 1)}; craggy = lambda i, j: SL[i, j] and sum(SL.get((i + a, j + c), 0) for a in (-1, 0, 1) for c in (-1, 0, 1)) > 4
for i in range(len(gx) - 1):
    for j in range(len(gz) - 1):
        q = [(gx[i + a], H[i + a][j + c], gz[j + c]) for a, c in ((0, 0), (1, 0), (1, 1), (0, 1))]; sl = max(p[1] for p in q) - min(p[1] for p in q); deepcell = all(any(inside((p[0], p[2]), P) for P, _ in COVER) for p in q)
        if deepcell: continue
        d = abs(q[0][1] - q[2][1]) < abs(q[1][1] - q[3][1])
        for t in (((0, 1, 2), (0, 2, 3)) if d else ((0, 1, 3), (1, 2, 3))): (rock if craggy(i, j) else grass).poly([q[c] for c in t], (0, 1, 0))
Y.put("hill", "hill", grass, walked=True); Y.put("crag", "crags", rock)
def boulder(seed, r):
    """a block of weathered granite, rounded and split"""
    Q = random.Random(seed); f = [(Q.uniform(1, 2.2), Q.uniform(0, 6), Q.uniform(.05, .11)) for _ in range(5)]; m = M3(); n = 11
    def g(p):
        l = math.sqrt(sum(c * c for c in p)); u = [c / l for c in p]; k = 1 + sum(a * math.sin(q * (u[i % 3] * 2.1 + u[(i + 1) % 3]) * 1.7 + ph) for i, (q, ph, a) in enumerate(f)); s = (abs(u[0]) ** 3 + abs(u[1]) ** 3 + abs(u[2]) ** 3) ** (-1 / 3); return (u[0] * r * k * s * 1.15, u[1] * r * k * s * .85, u[2] * r * k * s)
    return ellipsoid(m, (0, 0, 0), (1, 1, 1), n, 7, g)
PL = []      # (what stands on the hill already: x, z, r)
def put_boulder(x, z, r, y=None, seed=None):
    y = ground(x, z) if y is None else y; s = seed if seed is not None else R.randrange(3); Y.share("granite", "boulders", (s, r), lambda: boulder(s * 7 + int(r * 10), r), SITE.place(x, y + r * .25, z, R.uniform(0, 6.28))); PL.append((x, z, r))
for x, z, r in ((44.5, -21.5, 2.6), (47.5, -17.5, 3.4), (50.5, -13.0, 2.6), (46.5, -23.0, 1.8), (53.5, -10.5, 1.8), (55.5, -4.5, 2.6), (57.0, -8.0, 1.8), (50.5, -17.5, 1.8), (40.5, -25.6, 1.8), (35.0, -27.6, 1.8), (52.5, -7.5, 1.2), (57.2, -1.0, 1.2)):      # (inside the walk, which is left free along the parapet)
    P_, best = WO[8:], None
    for a, b_ in zip(P_, P_[1:]): t = max(0, min(1, ((x - a[0]) * (b_[0] - a[0]) + (z - a[1]) * (b_[1] - a[1])) / math.dist(a, b_) ** 2)); q = (a[0] + (b_[0] - a[0]) * t, a[1] + (b_[1] - a[1]) * t); d = math.dist(q, (x, z)); best = (d, q) if best is None or d < best[0] else best
    k = max(0, 1.4 * r + 2.1 - best[0]) / best[0]; put_boulder(r4(x + (x - best[1][0]) * k), r4(z + (z - best[1][1]) * k), r, -.3)
for x, z, r in ((-20.5, 7.2, 2.6), (-19.4, 9.6, 1.8), (-22.8, 6.2, 1.8), (-19.0, 23.0, 1.2), (-28.5, 5.0, 1.8)): put_boulder(x, z, r, F_ - .2)
for x, z, r in ((-57.5, -9.0, 3.4), (-53.0, -10.5, 2.6), (-46.5, -16.5, 3.4), (-39, -23, 2.6), (-33, -26.5, 3.4), (-24, -27.5, 2.6), (-14, -31, 3.4), (-3, -33.5, 2.6), (9, -32, 3.4), (16.5, -31.5, 2.6), (32, -36, 3.4), (45, -33, 2.6), (54, -24, 3.4), (65, -18.5, 2.6), (71, -6, 3.4), (66, 7.5, 2.6), (56, 13, 3.4), (45, 23, 2.6), (33, 23.5, 3.4), (22, 24, 2.6), (13.5, 19, 1.8), (1.5, 19, 1.8), (-4.5, 20.4, 1.2), (-60, 8, 2.6), (-61, 28, 3.4), (-44, 31, 2.6)): put_boulder(x, z, r)
# trees: each kind one mesh or two, set about the hill
def crown(seed, blobs, n=7, k=5):
    Q = random.Random(seed); m = M3()
    for c, r in blobs: p = [Q.uniform(0, 6) for _ in range(3)]; ellipsoid(m, (0, 0, 0), (1, 1, 1), n, k, lambda q, c=c, r=r, p=p: (lambda f: (c[0] + q[0] * r[0] * f, c[1] + q[1] * r[1] * f, c[2] + q[2] * r[2] * f))(1 + .13 * math.sin(4 * q[0] + p[0]) * math.sin(5 * q[1] + p[1]) + .1 * math.sin(5 * q[2] + p[2])))
    return m
def oak(s): Q = random.Random(s); H_ = Q.uniform(4.2, 5.4); B_ = [((Q.uniform(-1.7, 1.7), H_ + Q.uniform(-.6, 1.6), Q.uniform(-1.7, 1.7)), (Q.uniform(1.5, 2.1), Q.uniform(1.1, 1.5), Q.uniform(1.5, 2.1))) for _ in range(4)]; B_[0] = ((.15, H_ + .35, .1), (1.9, 1.35, 1.8)); t = M3(); tube(t, [(0, -1, 0), (.1, 1.5, .05), (0, H_, 0)], [.36, .26, .16], 6); [tube(t, [(.05, H_ * .55, 0), (c[0] * .6, H_ * .85, c[2] * .6), c], [.14, .1, .05], 4) for c, _ in B_[:2]]; return t, crown(s, B_, 7, 4)
def cypress(s): t = M3(); tube(t, [(0, -1, 0), (0, 1.2, 0)], .17, 6); m = M3(); Q = random.Random(s); m.rings([[(r * (1 + .16 * (-1) ** j) * math.cos(2 * PI * j / 12 + .2 * i), y, r * (1 + .16 * (-1) ** j) * math.sin(2 * PI * j / 12 + .2 * i)) for j in range(12)] for i, (r, y) in enumerate(((.25, .5), (.85, 1.3), (1.0, 2.8), (.85, 4.8), (.55, 6.8), (.2, 8.4), (.03, 9.2)))]); return t, m
def camellia(s): Q = random.Random(s); t = M3(); [tube(t, [(0, -.5, 0), (.25 * math.cos(a), .7, .25 * math.sin(a))], .06, 4) for a in (0, 2, 4)]; B_ = [((Q.uniform(-.5, .5), 1.25 + Q.uniform(-.35, .5), Q.uniform(-.5, .5)), (.8, .7, .8)) for _ in range(4)]; return t, crown(s, B_, 6, 4)
def blooms(s):
    m = M3(); Q = random.Random(s)
    for _ in range(18): a, e = Q.uniform(0, 6.28), Q.uniform(-.1, 1.1); knob(m, (1.13 * math.cos(a) * math.cos(e), 1.3 + 1.05 * math.sin(e), 1.13 * math.sin(a) * math.cos(e)), .11, 1)
    return m
def treefern(s, H_=2.4):
    t = M3(); tube(t, [(0, -.5, 0), (.05, H_ * .5, 0), (0, H_, 0)], [.2, .15, .17], 7); b = Buf()
    for i in range(11):
        a = 2 * PI * i / 11 + .2 * (i % 2); L = 1.75 + .25 * (i % 3); P = [(L * k * (1 - .12 * k), H_ + .1 + .62 * math.sin(k * 2.3) - .5 * k ** 3 * 1.5, .27 * math.sin(PI * min(1, .12 + k * .9))) for k in (0, .2, .42, .64, .84, 1)]; f = lambda r, y, w: (r * math.cos(a) - w * math.sin(a), y, r * math.sin(a) + w * math.cos(a))
        for (r0, y0, w0), (r1, y1, w1) in zip(P, P[1:]):
            for s_ in (-1, 1): q = [f(r0, y0, 0), f(r1, y1, 0), f(r1, y1 - .1, s_ * w1), f(r0, y0 - .1, s_ * w0)]; b.poly(q, (0, 1, 0)); b.poly([(x, y - .015, z) for x, y, z in q], (0, -1, 0))
    return t, b
def spikes(s):      # (dracaenas and agaves by the walls)
    b = Buf(); Q = random.Random(s)
    for i in range(26): a, e = 2.4 * i, .2 + 1.2 * (i / 26); L = 1.0; w = .055; c, n = math.cos(a), math.sin(a); r = math.cos(e) * L; y = math.sin(e) * L; P = [(-w * n, .1, w * c), (w * n, .1, -w * c), (r * c, .1 + y, r * n)]; b.poly(P, (0, 1, 0)); b.poly([(p[0], p[1] - .01, p[2]) for p in P], (0, -1, 0))
    return M3(), b
KINDS = {"oak": (oak, 3, "foliage dark"), "cypress": (cypress, 1, "foliage cypress"), "camellia": (camellia, 2, "foliage gloss"), "tree fern": (treefern, 1, "fern"), "agave": (spikes, 1, "agave")}
def plant(kind, x, z, y=None, s=None):
    f, n, role = KINDS[kind]; s = R.randrange(n) if s is None else s; at = SITE.place(x, min(ground(x + a, z + c) for a, c in ((0, 0), (.4, 0), (-.4, 0), (0, .4), (0, -.4))) - (.2 if kind == 'agave' else .06) if y is None else y - (.14 if kind == 'agave' else 0), z, R.uniform(0, 6.28)); T = {}
    def make(i, s=s): return f(s + 3)[i]
    if kind != "agave": Y.share("bark", f"{kind} stems", (kind, s), lambda: make(0), at)
    Y.share(role, f"{kind} leaves", (kind, s), lambda: make(1), at)
    if kind == "camellia": Y.share("camellia bloom", "camellia flowers", s, lambda: blooms(s), at)
free = lambda x, z, r: not any(inside((x, z), P) for P, _ in COVER) and all(math.hypot(x - p[0], z - p[1]) > 3.4 + r * .5 for p in fine) and all(math.hypot(x - a, z - c) > r + q * .8 for a, c, q in PL) and min(math.dist((x, z), q) for P, _ in COVER for q in P) > r * .9
tries = 0
for kind, n, r, rng in (("tree fern", 13, 1.5, ((-34, 40), (10, 34))), ("camellia", 17, 1.2, ((-50, 45), (16, 42))), ("cypress", 14, 1.4, ((X0 + 8, X1 - 8), (Z0 + 8, Z1 - 8))), ("agave", 14, .8, ((-40, 50), (17, 34))), ("oak", 74, 2.7, ((X0 + 9, X1 - 9), (Z0 + 9, Z1 - 9)))):
    k = 0
    while k < n and tries < 9000:
        tries += 1; x, z = R.uniform(*rng[0]), R.uniform(*rng[1])
        if free(x, z, r): plant(kind, r4(x), r4(z)); PL.append((x, z, r)); k += 1
for kind, x, z, y in (("camellia", -24.5, 27.0, F_), ("tree fern", -27.5, 7.0, F_), ("tree fern", -31.5, 5.2, F_), ("agave", -29.0, 8.2, F_), ("agave", -22.0, 9.0, F_), ("camellia", -32.5, 10.5, F_), ("cypress", -33.0, 35.5, F_), ("tree fern", 46.0, -14.5, 0), ("agave", 54.5, -13.0, 0), ("agave", 49.0, -20.5, 0), ("tree fern", 52.0, -15.0, 0), ("camellia", 58.0, -9.3, 0)): plant(kind, x, z, y)
# beds of the forecourt: a kerbed round with the crossed serpent stone, and lamps
for x, z, r in ((-24.5, 27.0, 2.2), (-31.0, 6.6, 0)): 
    if r: Y.put("stone trim", "forecourt bed kerb", M3().rings([[(x + q * math.cos(2 * PI * i / 18), y, z + q * math.sin(2 * PI * i / 18)) for q, y in ((r, F_), (r, F_ + .4), (r - .25, F_ + .4), (r - .25, F_ + .2))] for i in range(18)], loop=True)); flat("soil", "forecourt bed", circle(x, z, r - .2, 18), F_ + .22)
