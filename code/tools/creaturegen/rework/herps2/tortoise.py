# tortoise.py (2026-12-19) -- writes assets/creatures/others/giant-tortoise.json: the GALAPAGOS GIANT TORTOISE, Chelonoidis
# niger (the domed form, Santa Cruz), its carapace 1.2 m long (coats: the saddleback of Espanola, the Aldabra giant tortoise
# Aldabrachelys gigantea). Run: python3 code/tools/creaturegen/rework/herps2/tortoise.py (one pass: the carapace is an exact
# ellipsoid, so its scute seams and growth rings are computed on it, not probed).
# A parts rig of its own: body (the root, the shell), neck -> head, a short tail, four legs of two bones each (rept.py
# limb_parts: the upper bone out from under the shell, the lower a column down to the foot).
# What makes it a giant tortoise (not the slider): the HUGE HIGH-DOMED CARAPACE (or the saddleback's: lower, narrower,
# its front edge ARCHED HIGH over a long neck raised to browse), of big raised scutes -- five down the middle, four a side,
# a rim of marginals -- each ringed with growth lines, dark grey-brown, the rim flaring at the back; ELEPHANTINE LEGS,
# columns on round stumpy feet with short blunt nails, the forelegs armoured with big scales; a LONG wrinkled NECK out of
# the arch; a small blunt scaly head with a horny beak, dark eyes; dull grey leathery skin.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h2lib import *

SP = "others/giant-tortoise"; OUT = SP + ".json"
BODY = [0, .40, 0]
NECK0 = [.44, .40, 0]; NECK1 = [.78, .52, 0]; HEAD = [.86, .55, 0]
FS, FE, FW = [.36, .40, .26], [.43, .25, .42], [.45, .02, .42]
HH, HK, HA = [-.36, .40, .26], [-.42, .24, .40], [-.44, .02, .40]
def cap(a, b, r):
    return {"a": [0, 0, 0], "c": lerp([0, 0, 0], sub(b, a), .5), "b": sub(b, a), "r1": r, "r2": r * .9}
parts = [
    {"id": "body", "parent": None, "shape": "sphere", "size": {"r": .45}, "scale": [1.35, .9, 1.05], "pos": BODY, "color": "@shell"},
    {"id": "neck", "parent": "body", "shape": "tube", "size": cap(NECK0, NECK1, .11), "pos": sub(NECK0, BODY), "color": "@skin",
     "anim": {"axis": "y", "deg": 7, "speed": .2, "phase": 1}},
    {"id": "head", "parent": "neck", "shape": "sphere", "size": {"r": .08}, "scale": [1.3, .9, .9], "pos": sub(HEAD, NECK0), "color": "@skin",
     "anim": {"axis": "y", "deg": 12, "speed": .25, "phase": 0}},
    {"id": "tail", "parent": "body", "shape": "tube", "size": cap([-.52, .30, 0], [-.66, .22, 0], .05), "pos": sub([-.52, .30, 0], BODY), "color": "@skin",
     "anim": {"axis": "y", "deg": 8, "speed": .3, "phase": 0}},
]
for S_, sz in (("L", 1), ("R", -1)):
    parts += limb_parts(S_, sz, "body", "body", FS, FE, FW, HH, HK, HA, BODY, BODY, (.10, .095, .09), (.11, .10, .10), swing=12, lift=8, speed=.3)
SH = Shapes(); S = SH.S
SK = {"pat": "scales", "frame": frame([.9, .55, 0], .08)}
LF = {"pat": "scales", "frame": frame([.44, .2, .42], .10, (0, -1, 0), (1, 0, 0))}

# ---- the CARAPACE: a SHELL -- a `sheet` (a skin of faces, thick) on an exact ellipsoid from its rim up to the top, so no
# cut is needed (a sub carves every shape, legs and all); the rim at the equator, rising at the front into the ARCH over the
# neck; a lip round it; then the scute seams and growth rings carved as grooves into it, computed on the ellipsoid
def shell(tag, when, C, R, arch, rim_r):
    cx, y0, _ = C; rx, ry, rz = R
    A, Apow = arch
    def P(t, w, out=0.0):
        """the ellipsoid's surface at t (-1 tail .. 1 head along x) and w (degrees round from the top, + left), pushed out"""
        s = math.sqrt(max(0, 1 - t * t)); a = math.radians(w)
        p = [cx + rx * t, y0 + ry * s * math.cos(a), rz * s * math.sin(a)]
        n = nrm([(p[0] - cx) / rx ** 2, (p[1] - y0) / ry ** 2, p[2] / rz ** 2])
        return add(p, n, out)
    def rimphi(th):   # (the rim's elevation, degrees, at azimuth th: 0 at the sides and the back, rising to A at the front)
        return A * max(0, math.cos(th)) ** Apow
    def Q(th, phi):
        e = math.radians(phi); sc = math.cos(e)
        return [cx + rx * sc * math.cos(th), y0 + ry * math.sin(e), rz * sc * math.sin(th)]
    def in_arch(p, m=4):
        th = math.atan2((p[2]) / rz, (p[0] - cx) / rx)
        phi = math.degrees(math.asin(max(-1, min(1, (p[1] - y0) / ry))))
        return phi < rimphi(th) + m
    g = {"when": when}
    NT, NU, TH = 40, 9, .032
    pts, tris = [], []
    for i in range(NT):
        th = 2 * math.pi * i / NT; f0 = rimphi(th)
        for j in range(NU):
            phi = f0 + (90 - f0) * (1 - (1 - j / NU) ** 1.15)
            q = Q(th, phi); n = nrm([(q[0] - cx) / rx ** 2, (q[1] - y0) / ry ** 2, q[2] / rz ** 2])
            pts.append([round(v, 5) for v in add(q, n, -TH)] + [TH])   # (the sheet thickened TH both ways: its outer face on the ellipsoid)
    pts.append([cx, y0 + ry - TH, 0, TH]); top = len(pts) - 1
    for i in range(NT):
        i2 = (i + 1) % NT
        for j in range(NU - 1):
            a_, b_, c_, d_ = i * NU + j, i2 * NU + j, i2 * NU + j + 1, i * NU + j + 1
            tris += [a_, b_, c_, a_, c_, d_]
        tris += [i * NU + NU - 1, i2 * NU + NU - 1, top]
    S(f"cara{tag}", type="sheet", pts=pts, tris=tris, k=.015, color="@shell", **g)
    # the lip round the rim, flaring a little at the back (over the tail)
    rim = []
    for i in range(49):
        th = 2 * math.pi * i / 48; fl = 1 + .06 * max(0, -math.cos(th)) ** 2
        q = Q(th, rimphi(th)); rim.append([cx + (q[0] - cx) * fl + .004 * math.cos(th), q[1] - .006, q[2] * fl, rim_r])
    S(f"rim{tag}", type="tube", pts=rim, k=.025, color="@shell", **g)
    # the body inside the shell (seen through the arch): one ell filling its upper part
    S(f"inner{tag}", type="ell", c=[cx, y0 + ry * .48, 0], r=[rx * .80, ry * .48, rz * .80], k=.02, color="@inner", **g)
    # the scutes, in (t, w): vertebrals down the middle, costals either side, marginals round the rim
    VT = [-.93, -.58, -.22, .14, .50, .86]
    CT = [-.86, -.42, .02, .44, .80]
    W1, W2, W3 = 24, 64, 86
    grooves, rings = [], []
    def run(pts, r, name, mirror):
        """a groove along surface points, split where it would cross the arch"""
        seg = []
        for p in pts + [None]:
            if p is None or in_arch(p):
                if len(seg) > 1: grooves.append((name + str(len(grooves)), seg, r, mirror))
                seg = []
            else: seg.append(p)
    lin = lambda a, b, n: [a + (b - a) * i / n for i in range(n + 1)]
    # the long seams: between the vertebrals and the costals (w = W1), the costals and the marginals (w = W2)
    run([P(t, W1, -.004) for t in lin(VT[0] + .02, VT[-1] - .02, 40)], .011, f"sl{tag}", True)
    run([P(t, W2, -.004) for t in lin(-.97, .97, 48)], .011, f"sm{tag}", True)
    # the cross seams: vertebrals' (-W1..W1), costals' (W1..W2), the marginals' (W2..the rim)
    for i, t in enumerate(VT[1:-1]): run([P(t, w, -.004) for w in lin(-W1, W1, 8)], .011, f"vx{tag}{i}", False)
    for i, t in enumerate(CT[1:-1]): run([P(t + (w - W1) / (W2 - W1) * .06 * t, w, -.004) for w in lin(W1, W2, 8)], .011, f"cx{tag}{i}", True)
    for i, t in enumerate(lin(-.96, .96, 11)):
        run([P(t * (1 + .02 * (w - W2) / 26), w, -.004) for w in lin(W2, 92, 5)], .009, f"mx{tag}{i}", True)
    # growth rings: each vertebral and costal scute's outline shrunk toward its middle, twice
    def scute(t0, t1, w0, w1, name, mirror, sym):
        tc, wc = (t0 + t1) / 2, (w0 + w1) / 2
        if in_arch(P(tc, wc), 10): return   # (a scute the arch took)
        for k, f in enumerate((.68, .38)):
            loop = []
            for (ta, wa), (tb, wb) in (((t0, w0), (t1, w0)), ((t1, w0), (t1, w1)), ((t1, w1), (t0, w1)), ((t0, w1), (t0, w0))):
                for u in lin(0, 1, 5)[:-1]:
                    t = tc + (ta + (tb - ta) * u - tc) * f; w = wc + (wa + (wb - wa) * u - wc) * f
                    loop.append(P(t, w, -.002))
            loop.append(loop[0])
            rings.append((f"{name}r{k}", loop, .010, mirror))   # (painted, not carved: a carving costs the mesher far more)
        # the scute's raised boss: a low swelling in its middle (the field, before the grooves)
        S(f"{name}b", type="ell", c=P(tc, wc, -.05), r=[(t1 - t0) * rx * .36, .11 if sym else .10, .056], axes=[nrm(sub(P(tc + .05, wc), P(tc - .05, wc))), nrm(crs(nrm(sub(P(tc + .05, wc), P(tc - .05, wc))), nrm(sub(P(tc, wc, .1), P(tc, wc))))), nrm(sub(P(tc, wc, .1), P(tc, wc)))],
          k=.04, color="@shell", **({"mirror": True} if mirror else {}), **g)
    for i in range(5): scute(VT[i], VT[i + 1], -W1, W1, f"v{tag}{i}", False, True)
    for i in range(4): scute(CT[i], CT[i + 1], W1, W2, f"c{tag}{i}", True, False)
    for name, pts, r, mirror in rings:
        q = S(name, type="tube", op="paint", pts=[p + [r] for p in pts], kc=.004, color="@ring", **g)
        if mirror: q["mirror"] = True
    for name, pts, r, mirror in grooves:
        q = S(name, type="tube", op="sub", pts=[p + [r] for p in pts], k=r * .4, color="@seam", **g)
        if mirror: q["mirror"] = True
    return P

PD = shell("D", "dome", [0, .30, 0], [.62, .50, .47], (24, 3), .032)
PS = shell("S", "saddle", [-.05, .33, 0], [.60, .42, .45], (58, 4.0), .032)

# ---- under the shell: the soft skin and the plastron
S("under", type="ell", c=[0, .32, 0], r=[.56, .09, .43], k=.03, color="@skin")
S("plastron", type="ell", c=[-.02, .245, 0], r=[.54, .050, .38], k=.02, color="@plastron")
# ---- the NECK: long, thick, wrinkled, out of the arch rising to the head
S("neck", type="sweep", bones=["body", "neck"], pts=[[.30, .38, 0, .15], [.48, .41, 0, .125], [.62, .46, 0, .105], [.74, .51, 0, .090], [.84, .545, 0, .082]],
  k=.03, color="@skin", **SK)
for i, x in enumerate([.695, .735, .775]):
    y = interp([(.48, .41), (.62, .46), (.74, .51), (.84, .545)], x)
    S(f"wrinkle{i}", type="ell", bone="neck", op="paint", c=[x, y - .01, 0], r=[.006, .13, .13], rot=[0, 0, 22], kc=.006, color="@wrinkle")
S("dewlap", type="ell", bone="neck", c=[.62, .40, 0], r=[.12, .05, .07], rot=[0, 0, 20], k=.04, color="@skin", **SK)
# ---- the head: small, blunt, scaly; a horny beak; the nostrils high on the snout
S("headM", type="ell", bone="head", c=[.90, .565, 0], r=[.085, .062, .062], k=.025, color="@skin", **SK)
S("snout", type="ell", bone="head", c=[.965, .555, 0], r=[.045, .048, .050], k=.02, color="@skin", **SK)
S("crown", type="ell", bone="head", c=[.90, .605, 0], r=[.065, .020, .045], k=.015, color="@head", **SK)
S("beak", type="ell", bone="head", c=[.988, .532, 0], r=[.034, .036, .046], rot=[0, 0, -15], k=.010, color="@beak")
S("jaw", type="ell", bone="head", c=[.935, .512, 0], r=[.068, .030, .054], k=.016, color="@beak")
S("cheek", type="ell", bone="head", c=[.885, .545, .040], r=[.045, .040, .025], k=.015, color="@skin", mirror=True, **SK)
S("mouth", type="tube", bone="head", pts=[[1.012, .532, 0, .0045], [.995, .530, .030, .0045], [.965, .532, .045, .0042], [.935, .538, .052, .004], [.900, .545, .053, .0035]],
  k=.003, kc=.003, op="paint", color="@mouthLine", mirror=True)
S("naris", type="sphere", bone="head", op="sub", c=[1.005, .575, .012], r=.006, k=.002, color="@mouthLine", mirror=True)
# ---- the legs: elephantine columns; the forelegs' fronts armoured with big scales; round stumpy feet, blunt nails
def leg(nm, u, l, s0, e, w, r0, r1, r2, foot_r):
    S(nm + "U", type="tube", bone=u, pts=[s0 + [r0], lerp(s0, e, .5) + [r0 * .98], e + [r1]], k=.04, color="@skin", mirror=True, **LF)
    S(nm + "L", type="tube", bone=l, pts=[e + [r1], lerp(e, w, .5) + [r2 * .97], add(w, [0, .05, 0]) + [r2 * 1.02]], k=.04, color="@skin", mirror=True, **LF)
    S(nm + "Foot", type="ell", bone=l, c=add(w, [.01, .036, 0]), r=[foot_r, .055, foot_r * .95], k=.03, color="@skin", mirror=True, **LF)
leg("fore", "legFLu", "legFLl", FS, FE, FW, .105, .100, .092, .115)
leg("hind", "legHLu", "legHLl", HH, HK, HA, .120, .110, .100, .120)
for i, (dx, dz) in enumerate([(.0, -.10), (.04, -.05), (.06, 0), (.04, .05), (.0, .10)]):   # (big scales down the foreleg's front)
    for j, t in enumerate((.25, .55, .8)):
        p = lerp(FE, FW, t)
        if i in (0, 4) and j == 0: continue
        S(f"fscale{i}{j}", type="ell", bone="legFLl", c=add(p, [.080 + dx * .3, 0, dz * .7]), r=[.016, .026, .026], rot=[0, -15 * (dz / .1), 0], k=.010, color="@scale", mirror=True, **LF)
NAILS = []
for nm, bone, w, n, ang0 in (("nF", "legFLl", FW, 5, 0), ("nH", "legHLl", HA, 4, -15)):
    for i in range(n):
        a = math.radians(ang0 - 60 + 120 * i / (n - 1))
        dd = [math.cos(a), 0, math.sin(a)]
        base = add(add(w, [.01, .03, 0]), dd, .095)
        tip = add(base, [dd[0], -.6, dd[2]], .035)
        NAILS.append({"id": f"{nm}{i}", "type": "horn", "bone": bone, "pts": [add(base, dd, -.03) + [.024], base + [.022], lerp(base, tip, .6) + [.016], tip + [0.0]],
                      "aspect": .7, "flat": .4, "sides": 8, "color": "@nail", "fair": {"r": .01}, "mirror": True})
SH += NAILS
# ---- the tail: short, thick, scaly, tipped with a horny nail
S("tail", type="cone", bone="tail", a=[-.50, .31, 0], b=[-.67, .23, 0], ra=.055, rb=.018, k=.03, color="@skin", **SK)

EYE = {"at": [.935, .585, .048], "from": [.92, .58, 0], "r": .016, "color": "@eyeDark", "iris": "@eye", "pupil": "round", "lid": "@skin", "sink": .5, "socket": 1.2}
COLORS = {"shell": "#3c3832", "seam": "#1a1814", "ring": "#1e1c18", "inner": "#24221e", "plastron": "#5a5040", "skin": "#5e5c54", "head": "#575550", "scale": "#625f56", "beak": "#3a3834",
          "nail": "#2a2824", "wrinkle": "#46443e", "mouthLine": "#1c1a16", "eye": "#2a2418", "eyeDark": "#0a0806"}
SADDLE = {"shell": "#34322e", "ring": "#262420", "skin": "#5a5852", "head": "#504e4a", "scale": "#66635a"}
ALDABRA = {"shell": "#4a3e32", "seam": "#221a12", "ring": "#3a3026", "plastron": "#5e4e3a", "skin": "#6a645a", "head": "#625c52", "scale": "#777064", "beak": "#463e34"}
d = {"name": "giant-tortoise",
     "_about": "SCULPTED (2026-12-19, code/tools/creaturegen/rework/herps2/tortoise.py): the GALAPAGOS GIANT TORTOISE, Chelonoidis "
               "niger, the domed form of Santa Cruz, its carapace 1.2 m long, 0.8 m high. The HUGE HIGH-DOMED CARAPACE (a `sheet` -- a thick skin of "
               "faces -- on an exact ellipsoid, a flared lip round its rim, the front ARCHED over the neck) of big raised scutes -- five "
               "down the middle, four a side, a rim of marginals -- their seams and two growth rings each carved as grooves, "
               "computed on the ellipsoid; ELEPHANTINE LEGS, columns on round stumpy feet with short blunt nails (`horn`s), the "
               "forelegs armoured with big scales; a LONG wrinkled NECK out of the arch, a dewlap under it; a small blunt scaly "
               "head with a horny beak, dark eyes; dull grey leathery skin. Its own rig: body (the shell), neck, head, tail, "
               "two-bone legs (rept.py limb_parts). Coats: domed (Santa Cruz), saddleback (Espanola: the carapace lower and "
               "narrower, its front arched HIGH over the neck -- `when: saddle`, x0.8), Aldabra giant tortoise (Aldabrachelys "
               "gigantea: domed, the shell brown, x0.95).",
     "kind": "parts",
     "flags": {"shy": .5, "print": "paw", "legLen": .30},
     "colors": COLORS,
     "params": {"dome": True, "saddle": False},
     "coats": [{"name": "domed"}, {"name": "domed"}, {"name": "saddleback", "scale": .8, "colors": SADDLE, "params": {"dome": False, "saddle": True}},
               {"name": "Aldabra", "scale": .95, "colors": ALDABRA}],
     "variants": {"domed": {}, "saddleback": {"scale": .8, "colors": SADDLE, "params": {"dome": False, "saddle": True}}, "Aldabra": {"scale": .95, "colors": ALDABRA},
                  "young": {"scale": .18, "colors": {"shell": "#4a4436"}}},
     "parts": parts,
     "sculpt": {"keep": [], "paint": .25, "patScale": 1.4,
                "mesh": {"cell": .015, "tris": [16000, 3600], "anchor": 0, "symmetric": True, "focus": {"head": 2.5, "neck": 1.5}},
                "shape": SH, "eyes": EYE}}

if __name__ == "__main__":
    dump(OUT, d)
    listed(SP)
    views("giant-tortoise", [-.7, 0, -.6], [1.05, .82, .6], [.93, .55, 0], .12)
    print(len(SH), "shapes")
