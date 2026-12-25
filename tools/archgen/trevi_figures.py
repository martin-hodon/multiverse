"""THE FIGURES OF THE TREVI FOUNTAIN (trevi.py): people, tritons and winged sea horses, carved in trevi_clay's limbs at life size and handed over in the size
of the statue. After photographs of the statues as they stand since the cleaning of 2014-15; their schemes, not scans of them.

A figure faces +z, its left hand on +x (the viewer's right), y up, a man 1.80 m tall with his soles at y = 0."""
from matsumoto_kit import M3
from meshkit import thin
from trevi_clay import *

S2 = (-1, 1)


def slim(m, n): return m if len(m[1]) <= n or os.environ.get("TREVI_FAST") else thin(*m, n)


# ---- heads ------------------------------------------------------------------------------------------------------------
def head(male=True, beard=0., curls=1, hair="short", seed=1, mouth=0., wreath=None, blow=0., cell=.005, crown=False):
    """a head about its middle, looking along +z; `beard` its length, `mouth` how far it stands open"""
    c = Clay(); q = np.random.default_rng(seed); j = 1. if male else .92
    c.ell((0, .032, -.014), (.074, .082, .094), k=.03).ell((0, -.03, .018), (.058 * j, .085 * j, .066 * j), k=.03).ell((0, (-.104 if male else -.096) - mouth * .5, .052 if male else .048), (.024 * j, .019 * j, .02 * j), k=.026 if male else .018)
    for s in S2:
        c.cone((s * .053 * j, -.05, -.004), .02 if male else .014, (s * .014, (-.102 if male else -.094) - mouth * .4, .048), .016 if male else .012, .03 if male else .022).ell((s * .04, -.026, .056), (.021, .015, .017), k=.018)
        c.cone((s * .047, .019, .062), .0095, (s * .014, .0145, .081), .0105 if male else .008, .012).ell((s * .031, -.004, .092), (.0185, .013, .0165), k=.007, cut=True).ball((s * .0305, -.005, .0665), .0152, .002)
        c.chain([(s * .013, -.007, .079), (s * .022, .0055, .0835), (s * .034, .0065, .082), (s * .049, -.006, .070)], .0042, .003).chain([(s * .015, -.011, .078), (s * .031, -.0185, .079), (s * .047, -.010, .070)], .0036, .003).ball((s * .031, -.0045, .0855), .0066, .002, cut=True)
        c.ball((s * .011, -.0385, .0945), .0085, .007).ell((s * .079, -.012, -.004), (.008, .029, .018), k=.006).ell((s * .087, -.008, -.001), (.006, .014, .008), k=.004, cut=True)
        if blow: c.ell((s * .04, -.058, .05), (.026, .025, .026), k=.012)
    c.cone((0, .012, .079), .0085, (0, -.034, .104), .0105, .008).ell((0, .05, .055), (.05, .035, .026), k=.03)
    L = lambda y, z, w, r: c.chain([(-w, y - .003, z - .012), (-w * .45, y + .001, z - .001), (0, y - .001, z), (w * .45, y + .001, z - .001), (w, y - .003, z - .012)], [r * .5, r, r * .9, r, r * .5], .004)
    L(-.064, .087, .023 if not blow else .014, .0058); L(-.0755 - mouth, .084 - mouth * .25, .02 if not blow else .013, .0066); c.chain([(-.02, -.0705 - mouth * .5, .083), (0, -.0695 - mouth * .5, .092), (.02, -.0705 - mouth * .5, .083)], .0016 + mouth * .45, .003, cut=True)
    if beard:
        c.cone((0, -.07 - mouth, .03), .045, (0, -.07 - beard * .55, .045), .022, .03)
        for lay, n in ((0, 8), (1, 6)):      # (the beard: long waves side by side off the cheeks and the chin, parted in the middle)
            for i in range(n):
                t = (i + .5) / n * 2 - 1; a = t * (1.5 - .45 * lay); m = max(0, math.cos(a)); x, z = .069 * math.sin(a), .0 + .068 * m ** .7 + .016 * lay; y = -.028 - (.058 - .012 * lay) * m - mouth * m; L_ = beard * (.34 + .66 * m) * (1 - .38 * lay) * q.uniform(.9, 1.1)
                c.hair((x, y, z), (x * (.82 + .1 * lay) + math.copysign(.006, t), y - L_, z * .72 + .034 + .012 * lay), .0135, .002, .55 + beard * 4, .0085, (1, 0, .3), 10, ph=1.2 * math.copysign(1, t) + t + lay)
        for s in S2:
            for i in range(3): c.hair((s * .005, -.055 - .004 * i, .096 - .003 * i), (s * (.047 + .005 * i), -.084 - .017 * i, .066), .0078, .0025, .6, .006, (0, 1, 0), 7, ph=.6)
    if hair == "short":      # (locks in rows from the crown, thrown back off the brow, curls round the face)
        for e0, e1, n, r, lift in ((1.5, .75, 9, .015, .0), (.95, .25, 15, .0145, .006), (.4, -.35, 17, .014, .01), (-.1, -.75, 12, .013, .012)):
            for i in range(n):
                a = (i + .5) / n * 6.283 + e0; D = lambda e: A(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))
                if D(e1)[2] > (.42 if e1 > .2 else .02) and e1 < .7: continue
                p = lambda e, o: A(0, .03, -.014) + D(e) * (A(.074, .082, .094) + o); c.hair(p(e0, .002), p(e1, .008 + lift) + q.uniform(-.005, .005, 3), r, .0025, .8 + .2 * curls, .011, np.cross(D(e1), (0, 1, 0)), 8, bend=p((e0 + e1) / 2, .009), ph=a * 2)
        for i in range(11):
            a = (i / 10 * 2 - 1) * 1.45; u = A(math.sin(a), 0, math.cos(a)); p = A(0, .07 - .045 * abs(math.sin(a)) ** 2 + (.012 if i % 2 else 0), -.014) + u * A(.076, 0, .088); h = np.cross((0, 1, 0), u) * (1 if i % 2 else -1)
            c.chain([p + (h * math.cos(w) + A(0, math.sin(w), 0)) * (.0165 - .0022 * w / 1.2) + u * .0045 * w / 3 for w in np.linspace(-.6, 5.2, 8)], [.0085] * 7 + [.006], .002)
    else:      # (parted in the middle, drawn back in waves to a knot; `long`: some of it down the neck)
        for s in S2:
            for i in range(9): t = i / 8; c.hair((s * .006, .112 - .055 * t ** 3, .062 - .16 * t), (s * .035, .0 - .01 * t, -.112), .0135, .004, 1.6, .007, (0, 1, 0), 9, bend=(s * (.079 - .02 * t), .035 + .02 * t, .03 - .115 * t), ph=i)
        for i in range(12): a = i * .9; c.ball((.022 * math.cos(a), .012 + .024 * math.sin(a), -.123 - .012 * math.sin(i * 2.1)), .021, .004)
        if hair == "long":
            for i in range(9): x = -.05 + .0125 * i; c.hair((x * .8, -.02, -.1), (x * 1.5 + .01, -.17 - q.uniform(0, .05), -.055), .013, .003, 1.7, .012, n=9, ph=i)
    if wreath:
        for i in range(30): a = i / 30 * 6.283; d = A(math.sin(a), 0, math.cos(a)); p = A(0, .062 + .01 * math.cos(a), -.014) + d * A(.084, 0, .1); u = unit(np.cross((0, 1, 0), d) + (0, .7 if i % 2 else -.5, 0) + d * .35); c.cone(p, .011, p + u * .034, .006, .003, (np.cross(u, d) if wreath == "ears" else d, 1.5))
    if crown:
        for i in range(9): a = i / 9 * 6.283; d = A(math.sin(a), 0, math.cos(a)); p = A(0, .085, -.014) + d * A(.062, 0, .078); c.cone(p, .012, p + d * .018 + A(0, .055, 0), .004, .004, (d, 1.6))
    return c


# ---- hands and feet ---------------------------------------------------------------------------------------------------
def hand(left, curl=.5, spread=.12, thumb=.5):
    """a hand from its wrist at 0 along -y, the palm towards -x of a right hand hanging at the side (thumb to +z)"""
    c = Clay(); s = 1 if left else -1; c.cone((0, .02, 0), .026, (0, -.03, .0), .028, .02, ((1, 0, 0), 1.35)).cone((0, -.03, -.018), .02, (0, -.082, -.026), .0165, .02, ((1, 0, 0), 1.25)).cone((0, -.03, .012), .022, (0, -.088, .022), .0165, .02, ((1, 0, 0), 1.25))
    for i, (z, L) in enumerate(((.03, .078), (.0105, .086), (-.009, .08), (-.0275, .063))):
        p = A(0, -.088 + .004 * abs(i - 1.2), z); a = 0; f = [.42, .33, .25]; r = [.0098, .0088, .0078, .0068]
        for k in range(3): a += curl * (.55 + .25 * k) * (1 + .08 * i); d = A(-s * math.sin(a), -math.cos(a), spread * (1.2 - i) * .55); n = p + d * L * f[k]; c.cone(p, r[k], n, r[k + 1], .005); p = n
    t = [A(0, -.018, .02), A(-s * .012, -.045, .046), A(-s * (.02 + .02 * thumb), -.074, .054 - .012 * thumb), A(-s * (.026 + .036 * thumb), -.096, .05 - .026 * thumb)]; c.chain(t, [.015, .0135, .0105, .008], .008); return c


def foot(left):
    """a foot from its ankle at 0, the toes along +z, the sole 8 cm down"""
    c = Clay(); s = 1 if left else -1; c.cone((0, .03, -.004), .036, (0, -.01, -.006), .037, .03).ell((0, -.045, -.038), (.031, .034, .036), k=.03).cone((0, -.012, .012), .035, (s * .006, -.048, .1), .025, .03, ((0, 1, 0), 1.1)).cone((-s * .012, -.058, .115), .021, (s * .03, -.062, .095), .017, .02).ell((-s * .034, -.004, -.004), (.011, .014, .013), k=.012).ell((s * .033, -.012, -.012), (.011, .013, .012), k=.012)
    for i, (x, L, r) in enumerate(((-.026, .064, .0145), (-.004, .066, .0108), (.013, .06, .0102), (.028, .052, .0096), (.041, .042, .0092))): c.chain([(s * x * .8, -.056, .122 - .008 * i), (s * x, -.056, .122 - .008 * i + L * .5), (s * x, -.068, .122 - .008 * i + L)], [r, r * 1.02, r * .9], .006)
    return c


# ---- the body ---------------------------------------------------------------------------------------------------------
class Bones(dict):
    """the joints of a standing man, any of them moved: P pelvis, C chest, N neck, H head, and with l or r: s shoulder, e elbow, w wrist, h hip, k knee, a ankle"""
    def __init__(self, **k):
        super().__init__(P=(0, .96, 0), C=(0, 1.27, .0), N=(0, 1.5, -.015), H=(0, 1.665, .012)); self.update({s + n: (x * p[0], p[1], p[2]) for s, x in (("l", 1), ("r", -1)) for n, p in dict(s=(.195, 1.445, -.015), e=(.235, 1.15, -.03), w=(.25, .9, .04), h=(.095, .9, 0), k=(.11, .49, .025), a=(.12, .08, -.01)).items()}); self.update(k); self.update({a: A(*b) for a, b in self.items()})
        self.pelvis = frame(self["C"] - self["P"], self["lh"] - self["rh"]); self.chest = frame(self["N"] - self["C"], self["ls"] - self["rs"])


def bent(a, c, la, lb, pole):
    """the middle joint of a limb between its ends: the lengths kept as far as they reach, bending towards `pole`"""
    a, c = A(*a), A(*c); d = c - a; L = min(np.linalg.norm(d), (la + lb) * .999); u = unit(d); x = (la * la - lb * lb + L * L) / (2 * L); h = math.sqrt(max(0, la * la - x * x)); p = A(*pole); p = unit(p - u * (p @ u)); return a + u * x + p * h


def torso(c, B, male=True, m=1.):
    P, C = B["P"], B["C"]; Fp, Fc = B.pelvis, B.chest; p = lambda x, y, z: P + A(x, y, z) @ Fp; h = lambda x, y, z: C + A(x, y, z) @ Fc
    if male:
        c.ell(h(0, .02, -.005), (.158, .185, .108), Fc, .05).ell(h(0, .12, -.012), (.186, .075, .09), Fc, .05).cone(h(0, -.1, .0), .112, p(0, .06, 0), .108, .06).ell(p(0, 0, 0), (.152, .105, .108), Fp, .05)
        for s in S2:
            c.ell(h(s * .083, .085, .056), (.092, .066, .046), Fc, .02 * m).ell(h(s * .125, -.03, -.035), (.055, .15, .075), Fc, .03).ell(h(s * .085, .03, -.085), (.068, .115, .035), Fc, .025)
            c.cone(B["N"] + A(s * .02, .03, -.02) @ Fc, .044, h(s * .15, .175, -.03), .038, .035).cone(h(s * .018, .19, .062), .011, h(s * .15, .185, .02), .012, .014)
            for i, (y, w, hh) in enumerate(((-.075, .036, .03), (-.137, .036, .029), (-.198, .035, .029))): f = lerp(0, 1, i / 2.6); g = Fc * (1 - f) + Fp * f; q = C * (1 - f) + (P + Fp[1] * .31) * f; c.ell(q + A(s * .036, y, .1 - .004 * i) @ g, (w, hh, .021), g, .009)
            c.ell(p(s * .032, .075, .094), (.034, .062, .022), Fp, .016).ell(p(s * .118, .11, .01), (.042, .062, .078), Fp, .022).chain([p(s * .135, .055, .055), p(s * .095, .015, .098), p(s * .035, -.055, .108)], .012, .02).ell(p(s * .072, -.06, -.07), (.082, .09, .078), Fp, .03)
            for i in range(4): c.ell(h(s * (.105 + .008 * i), -.045 - .038 * i, .072 - .016 * i), (.036, .013, .014), Fc, .03)
            c.ball(h(s * .096, .06, .098), .0085, .006)
        c.ball(p(0, .1, .117), .008, .006, cut=True).chain([h(0, .15, .108), h(0, .03, .118)], .008, .014, cut=True)
    else:
        c.ell(h(0, .02, -.005), (.132, .175, .095), Fc, .05).ell(h(0, .13, -.01), (.15, .06, .075), Fc, .05).cone(h(0, -.1, 0), .095, p(0, .08, 0), .1, .06).ell(p(0, -.01, 0), (.158, .11, .112), Fp, .05)
        for s in S2: c.ell(h(s * .067, .03, .085), (.06, .058, .056), Fc, .02).ell(p(s * .075, -.06, -.065), (.085, .092, .08), Fp, .03).cone(B["N"] + A(s * .02, .03, -.02) @ Fc, .036, h(s * .13, .175, -.03), .032, .035)
    c.cone(B["N"] - Fc[1] * .03, .062 if male else .05, B["H"] - A(0, .06, .02), .056 if male else .046, .03)
    for s in S2: c.chain([B["H"] + A(s * .06, -.055, -.02), lerp(B["H"] + A(s * .06, -.055, -.02), h(s * .02, .195, .055), .55) + A(0, 0, .008), h(s * .02, .195, .055)], .014 if male else .008, .016)


def arm(c, B, s, male=True, g=1.):
    a, b, w = B[s + "s"], B[s + "e"], B[s + "w"]; k = (1.12 if male else .82) * g; u = unit(b - a); out = unit(a - B["C"]); fr = unit(np.cross(np.cross(u, w - b), u)) if np.linalg.norm(np.cross(u, unit(w - b))) > .12 else B.chest[2]      # (`fr`: the side on which the arm bends, the biceps')
    c.cone(a, .052 * k, b, .036 * k, .025).ell(a + u * .02 + out * .012, (.056 * k, .078 * k, .058 * k), frame(-u, out if abs(out @ u) < .95 else B.chest[2]), .022).ell(lerp(a, b, .56) + fr * .017, (.034 * k, .078, .036 * k), frame(u, np.cross(u, fr)), .014).ell(lerp(a, b, .5) - fr * .02, (.036 * k, .092, .034 * k), frame(u, np.cross(u, fr)), .016)
    v = unit(w - b); c.cone(b, .036 * k, lerp(b, w, .28), .042 * k, .02).cone(lerp(b, w, .28), .042 * k, w, .0245 * k, .02).ell(lerp(b, w, .22) + np.cross(v, fr) * .013, (.029 * k, .07, .03 * k), frame(v, np.cross(v, fr)), .014).ball(b - fr * .024, .02 * k, .016)


def leg(c, B, s, male=True):
    a, b, w = B[s + "h"], B[s + "k"], B[s + "a"]; k = 1.04 if male else .93; u = unit(b - a); v = unit(w - b); x = 1 if s == "l" else -1; f = unit(np.cross(np.cross(u, w - b), u)) * -1 if np.linalg.norm(np.cross(u, v)) > .1 else B.pelvis[2]; F = frame(-u, B.pelvis[0]); G = frame(-v, B.pelvis[0]); fr, si = F[2], F[0] * x
    c.cone(a, .088 * k, lerp(a, b, .5), .073 * k, .03).cone(lerp(a, b, .5), .073 * k, b, .05 * k, .03).ell(lerp(a, b, .45) + fr * .03, (.046, .165, .04), F, .02).ell(lerp(a, b, .55) + fr * .012 + si * .034, (.038, .15, .045), F, .02).ell(lerp(a, b, .82) + fr * .022 - si * .03, (.028, .055, .03), F, .014).ell(lerp(a, b, .55) - fr * .03, (.05, .16, .036), F, .022)
    c.ell(b + unit(fr + G[2]) * .036, (.027, .033, .02), F, .01).cone(b, .047 * k, lerp(b, w, .3), .045 * k, .025).cone(lerp(b, w, .3), .045 * k, w, .031 * k, .025).cone(b + G[2] * .03, .017, lerp(b, w, .92) + G[2] * .016, .014, .016)
    for t, o in ((.3, .02), (.27, -.022)): c.ell(lerp(b, w, t) - G[2] * .026 + G[0] * x * o, (.031 * k, .092, .032 * k), G, .014)


def set_on(c, at, axes, size=1.): return c.map(np.asarray(axes).T * size, A(*at))


def hand_on(B, s, palm, **k):
    """a hand at its wrist in the forearm's line, its palm looking towards `palm`"""
    w = B[s + "w"]; d = -unit(w - B[s + "e"]) if k.get("line") is None else -unit(A(*k["line"])); k.pop("line", None); x = A(*palm); x = unit(x - d * (x @ d)); x = -x if s == "l" else x; return set_on(hand(s == "l", **k), w, np.array([x, d, np.cross(x, d)]))


def foot_on(B, s, toe=None, flat=True):
    a = B[s + "a"]; t = A(*(toe if toe is not None else ((.35 if s == "l" else -.35), 0, 1))); y = A(0, 1, 0) if flat is True else unit(A(*flat)); z = unit(t - y * (t @ y)); return set_on(foot(s == "l"), a, np.array([np.cross(y, z), y, z]))


def look(yaw=0, pitch=0, roll=0): return (rot((0, 1, 0), yaw) @ rot((1, 0, 0), pitch) @ rot((0, 0, 1), roll)).T


# ---- OCEANUS ----------------------------------------------------------------------------------------------------------
def oceanus():
    """he steps out of his shell: the weight on the right leg, the left foot forward on the shell's lip; the right hand holds the stump of his sceptre, the left
    gathers the cloak on his hip; it blows out behind his right shoulder and falls between his legs"""
    B = Bones(P=(-.02, .97, .0), C=(-.045, 1.28, -.01), N=(-.035, 1.505, -.02), H=(-.02, 1.67, .015), rs=(-.24, 1.43, -.02), ls=(.158, 1.455, -.03), rh=(-.112, .915, .0), lh=(.072, .915, .012), rk=(-.075, .5, .075), ra=(-.03, .085, .0), lk=(.2, .565, .2), la=(.37, .19, .165), re=(-.36, 1.18, .03), rw=(-.41, .945, .12), le=(.285, 1.17, -.09), lw=(.235, .94, .06))
    c = Clay(); torso(c, B); [arm(c, B, s) for s in "lr"]; [leg(c, B, s) for s in "lr"]
    c.cone((0, .85, -.06), .08, (.02, .12, -.09), .07, .03); W = []; F, K = (0, 0, 1), (0, 0, -1)
    # the cloak: hung over the left thigh, a thick roll round the hips, down behind the legs to the shell
    W.append(cloth([[(-.2, 1.0, .1), (-.18, .93, .13), (-.15, .87, .135)], [(-.09, 1.0, .15), (-.07, .9, .185), (-.05, .8, .17)], [(.03, .99, .16), (.07, .85, .21), (.1, .7, .215)], [(.14, .99, .14), (.19, .83, .225), (.22, .63, .275)], [(.21, .98, .1), (.27, .83, .19), (.31, .64, .235)], [(.24, .97, .0), (.32, .82, .08), (.36, .66, .13)]], 5, .022, F, 12, 8, 2, (.4, 1), back=False))
    W.append(cloth([[(-.24, 1.045, .0), (-.2, 1.04, .08), (-.09, 1.01, .16), (.04, .98, .18), (.16, 1.0, .135), (.235, 1.05, .03)], [(-.25, 1.0, .02), (-.2, .975, .115), (-.09, .935, .195), (.05, .9, .215), (.18, .92, .18), (.265, .98, .06)], [(-.24, .95, .02), (-.19, .905, .12), (-.09, .86, .18), (.06, .82, .22), (.21, .83, .22), (.29, .9, .1)]], 3.5, .02, F, 22, 8, 3, (.7, 1), back=False))
    W.append(cloth([[(-.17, .92, .15), (-.06, .87, .2), (.1, .82, .235), (.25, .83, .23), (.34, .88, .12)], [(-.12, .85, .15), (-.02, .78, .19), (.13, .73, .25), (.28, .75, .235), (.36, .8, .13)]], 2.5, .02, F, 18, 8, 13, (.7, 1), back=False))
    W.append(cloth([[(-.2, 1.0, .06), (-.25, .85, .06), (-.27, .6, .02), (-.31, .3, .03), (-.42, .02, .09)], [(-.19, .98, -.04), (-.23, .8, -.05), (-.25, .5, -.08), (-.29, .25, -.09), (-.36, .02, -.05)], [(-.12, .97, -.12), (-.16, .75, -.14), (-.18, .4, -.17), (-.2, .02, -.18)], [(.0, .97, -.13), (.02, .7, -.15), (.03, .35, -.18), (.0, .02, -.22)], [(.12, .97, -.11), (.17, .75, -.12), (.19, .4, -.14), (.24, .02, -.16)], [(.2, .97, -.04), (.23, .75, -.04), (.23, .4, -.06), (.3, .02, -.05)]], 11, .035, K, 18, 7, 5, (.3, 1), hem=.01))
    W.append(cloth([[(-.03, .82, .03), (.0, .55, .0), (.02, .3, .0), (-.02, .03, .13)], [(.05, .8, .06), (.08, .55, .03), (.09, .3, .04), (.1, .03, .18)], [(.13, .78, .06), (.16, .55, .03), (.19, .3, .03), (.26, .03, .11)], [(.17, .76, .0), (.22, .5, -.02), (.25, .3, -.03), (.34, .03, .0)]], 6, .035, F, 16, 7, 6, (.4, 1), back=False))
    W.append(cloth([[(.17, 1.12, -.13), (.25, 1.08, -.13), (.33, .95, -.07), (.37, .75, -.04), (.42, .52, -.05)], [(.2, 1.09, -.06), (.27, 1.05, -.03), (.34, .9, .04), (.39, .7, .05), (.43, .46, .03)], [(.2, 1.05, .04), (.25, .99, .08), (.31, .85, .14), (.36, .68, .15), (.39, .48, .11)], [(.18, 1.02, .1), (.21, .95, .14), (.26, .82, .19), (.31, .7, .22), (.32, .56, .2)]], 5, .022, (1, 0, .6), 15, 8, 8))      # (over the left arm and down)
    # and behind the right shoulder, filled with wind
    W.append(cloth([[(.1, 1.49, -.08), (-.06, 1.535, -.09), (-.22, 1.55, -.07), (-.38, 1.47, -.04), (-.49, 1.3, -.02), (-.51, 1.12, -.0), (-.43, .99, .03), (-.22, 1.02, .07)], [(.1, 1.44, -.12), (-.08, 1.48, -.16), (-.25, 1.49, -.17), (-.4, 1.39, -.17), (-.48, 1.23, -.16), (-.47, 1.07, -.12), (-.38, .97, -.06), (-.22, .98, .0)], [(.09, 1.32, -.14), (-.08, 1.34, -.2), (-.23, 1.33, -.23), (-.35, 1.25, -.24), (-.41, 1.12, -.22), (-.38, 1.0, -.17), (-.3, .94, -.1), (-.2, .95, -.03)], [(.07, 1.1, -.13), (-.06, 1.12, -.17), (-.17, 1.1, -.2), (-.27, 1.05, -.2), (-.32, .97, -.18), (-.29, .92, -.14), (-.23, .9, -.09), (-.18, .93, -.04)]], 6, .03, (-.6, 0, -1), 24, 8, 4, (.6, .8)))
    body = slim(c.skin(.0125), 12000); H = head(beard=.27, seed=4, curls=1, crown=False); H = set_on(H, B["H"], look(-14, 8)).skin(.005); H = slim(H, 11000)
    sc = Clay().cone(B["rw"] + (-.03, -.06, -.05), .017, B["rw"] + (.02, -.115, .11), .017, .004)
    return merge([body, H, *W, hand_on(B, "r", (.4, .2, .9), curl=1.25, thumb=.9).add(sc).skin(.0078), hand_on(B, "l", (-1, 0, -.2), curl=.9).skin(.0085), foot_on(B, "r", (.1, 0, 1)).skin(.0092), foot_on(B, "l", (.75, -.12, .75), (.1, 1, .05)).skin(.0092)])


# ---- winged sea horses ------------------------------------------------------------------------------------------------
def wing(root, elbow, wrist, tip, back, up, web=.0):
    """a wing: its arm, and three rows of feathers off it towards `back`; `web` 0 .. 1: how far they grow together to a sail with a scalloped edge"""
    root, elbow, wrist, tip, back = (A(*p) for p in (root, elbow, wrist, tip, back)); up = unit(up); c = Clay().chain([root, elbow, wrist, tip], [.1, .07, .055, .02], .03, n=9, flat=(up, 1.5)); out = [c.skin(.03)]; q = np.random.default_rng(3)
    for row, (n, L, w, o) in enumerate(((13, 1., .15, -.012), (12, .62, .125, .02), (11, .34, .1, .045))):
        for i in range(n):
            t = i / (n - 1); a = curve([root, elbow, wrist, tip], 33)[round(t * 32)]; fan = lerp(back, unit(tip - wrist) * np.linalg.norm(back), .12 + .72 * t ** 1.6); l = L * (.82 + .3 * math.sin(t * 3) + (.12 if web and i % 2 else 0)) * q.uniform(.95, 1.05); b = a + fan * l; m = lerp(a, b, .5) + up * .06 * l - unit(tip - root) * .05 * l
            out.append(leaf([a + up * o, m + up * o, b + up * (o - .03)], [w * .6, w * (.95 + .5 * web), w * (1.05 + .6 * web), w * (1. + .6 * web), w * (.8 + .4 * web), w * .3], up, .012, .7, 7))
    return out


def fluke(at, d, up, L=.55, n=7):
    """the tail's fin: long lobes in a fan, curling at their ends"""
    at, d, up = A(*at), unit(d), unit(up); s = np.cross(d, up); out = []
    for i in range(n): a = (i / (n - 1) * 2 - 1) * 1.15; e = d * math.cos(a) + s * math.sin(a); l = L * (1 - .25 * math.cos(a * 1.4)); out.append(leaf([at - d * .06, at + e * l * .45 + up * .05 * L, at + e * l * .85 + up * .02 * L, at + e * l - up * .16 * L + s * math.sin(a) * .1 * L], [.05, .17 * L / .55, .15 * L / .55, .02], up, .02, 1., 7))
    return out


def horse(neck, head_d, head_n, legs, tail, mane=1, mouth=0., wings=(), tail_r=(.33, .3, .24, .17, .11, .06), fin=None):
    """a sea horse from its chest at 0, looking along +z at life size: `neck` its line up to the poll, the head from there along `head_d` with its brow towards
    `head_n`; `legs` {side: (elbow, knee, fetlock, hoof)}; `tail` the body's line into the coils; the mane falls to the side `mane`"""
    c = Clay(); c.ell((0, 0, 0), (.27, .37, .33), k=.08); N = curve([(0, .1, -.05), *neck], 9)
    for s in S2:
        c.ell((s * .125, -.03, .2), (.14, .22, .125), k=.03).ell((s * .23, .05, -.02), (.09, .3, .19), rot((1, 0, 0), 18).T, .05).ell((s * .1, -.27, .12), (.12, .14, .15), k=.05).chain([(s * .2, .26, .08), (s * .16, .05, .24), (s * .06, -.12, .315)], [.03, .045, .02], .035)
    c.chain(N, np.interp(np.linspace(0, 1, 9), (0, .3, .7, 1), (.27, .205, .145, .108)), .06, flat=((1, 0, 0), 1.18)); P = N[-1]; d = unit(head_d); n = A(*head_n); n = unit(n - d * (n @ d)); si = np.cross(n, d); si *= np.sign(si[0]) or 1; F = np.array([si, d, n]); h = lambda s, a, b: P + (si * s * 1.12 + d * a * 1.06 + n * b * 1.14)
    for s in S2: c.chain([N[1] + si * s * .1 + A(0, 0, .16), N[4] + si * s * .07 + unit(np.cross(N[5] - N[3], si)) * -.06, h(s * .06, .1, -.09)], [.05, .045, .04], .05)
    # the head, finer
    g = Clay(); g.cone(h(0, -.02, -.01), .1, h(0, .16, .01), .092, .04, (si, 1.12)).cone(h(0, .16, .01), .09, h(0, .42, -.002), .064, .04, (si, 1.12)).ell(h(0, .49, -.002), (.062, .075, .064), F, .035).ell(h(0, .548, -.03), (.046, .034, .034), F, .02).ell(h(0, .1, .045), (.066, .11, .05), F, .03).chain([h(0, .12, .078), h(0, .3, .055), h(0, .46, .038)], [.034, .03, .026], .02)
    jaw = mouth * .055
    for s in S2:
        g.ell(h(s * .05, .13, -.072), (.036, .12, .092), F, .025).ell(h(s * .06, .195, .04), (.026, .046, .03), F, .022).ell(h(s * .078, .2, .03), (.018, .034, .021), F, .01, cut=True).ball(h(s * .063, .2, .032), .0225, .002).chain([h(s * .07, .162, .034), h(s * .083, .183, .054), h(s * .084, .21, .056), h(s * .073, .24, .042)], .0085, .004).chain([h(s * .069, .166, .024), h(s * .081, .196, .009), h(s * .072, .236, .022)], .0065, .004).ball(h(s * .0885, .2, .034), .0095, .002, cut=True)
        g.ell(h(s * .036, .52, .008), (.036, .05, .046), F, .02).chain([h(s * .066, .21, -.014), h(s * .06, .3, -.014), h(s * .05, .38, -.01)], .0095, .014).chain([h(s * .03, .5, .05), h(s * .05, .52, .046), h(s * .06, .548, .024), h(s * .054, .566, -.002), h(s * .036, .562, .0)], [.012, .014, .014, .012, .01], .01).ell(h(s * .05, .54, .016), (.017, .026, .016), F, .004, cut=True)
        g.cone(h(s * .052, -.01, .075), .03, h(s * .07, -.075 - .02 * mouth, .17), .025, .014, (d, 1.3)).cone(h(s * .07, -.075 - .02 * mouth, .17), .025, h(s * .062, -.1 - .03 * mouth, .245), .006, .01, (d, 1.3)).cone(h(s * .07, -.045, .11), .013, h(s * .076, -.06, .19), .008, .008, cut=True)
        g.chain([h(s * .038, .15, -.13), h(s * .032, .32, -.085 - jaw * .5), h(s * .022, .46, -.072 - jaw)], [.04, .036, .031], .02)
    g.ell(h(0, .485, -.072 - jaw), (.045, .055, .034), F, .02); g.chain([h(s_, .55 - .3 * abs(s_), -.05 - jaw * .5) for s_ in (-.05, 0, .05)], .005 + .25 * jaw, .005, cut=True); [g.chain([h(s * .055, .5, -.052 - jaw * .5), h(s * .06, .4, -.052 - jaw * .28)], [.005 + .28 * jaw, .004], .006, cut=True) for s in S2]
    if mouth: g.chain([h(0, .3, -.07 - jaw * .3), h(0, .47, -.055 - jaw * .72)], [.026, .02], .008, flat=(n, 1.8)); [g.ball(h(s, .515 - 4 * s * s, -.036), .009, .003) for s in (-.027, -.009, .009, .027)]; [g.ball(h(s, .505 - 4 * s * s, -.058 - jaw), .009, .003) for s in (-.024, -.008, .008, .024)]
    # the mane: locks side by side in long waves, and the forelock
    crest = [N[i] + unit(np.cross(si, N[min(8, i + 1)] - N[i - 1])) * .0 for i in range(9)]; bk = [unit(np.cross(N[min(8, i + 1)] - N[max(0, i - 1)], si)) for i in range(9)]; bk = [b if b @ (A(0, 0, -1) + n * .0) > 0 or True else -b for b in bk]
    sg = 1 if sum(b[2] for b in bk) < 0 else -1; bk = [b * sg for b in bk]; rr = np.interp(np.linspace(0, 1, 9), (0, .3, .7, 1), (.24, .18, .13, .1)); M = Clay()
    for i in range(15):
        t = i / 14 * 7.5 + .5; j = int(min(7, t)); u = t - j; p = lerp(N[j], N[j + 1], u) + lerp(bk[j], bk[j + 1], u) * (rr[j] * (1 - u) + rr[j + 1] * u) * .96; o = unit(lerp(bk[j], bk[j + 1], u)); w = .36 + .16 * math.sin(i * 1.7) ** 2
        for m_, f in ((mane, 1.), (-mane, .7)): M.hair(p - si * m_ * .02 - o * .02, p + si * m_ * (.2 + .04 * math.sin(i * 2.3)) + o * (.12 + .05 * math.sin(i * 1.3)) - A(0, w * f, 0), .036, .004, 1.1, .045, o, 11, bend=p + si * m_ * .13 + o * .12 + A(0, .03, 0), ph=i * .2 + (m_ == mane))
    for i in range(5): M.hair(h((i - 2) * .022, -.02, .085), h((i - 2) * .034 + .03 * mane, .17 + .03 * (i % 2), .115), .021, .004, .8, .018, si, 7, bend=h((i - 2) * .03, .06, .125), ph=i * .4)
    # forelegs with fins and webbed hooves
    out = []
    for s, (e, k, f, t) in legs.items():
        e, k, f, t = (A(*p) for p in (e, k, f, t)); u = unit(k - e); v = unit(f - k); ax = np.cross(u, v); ax = unit(ax) if np.linalg.norm(ax) > .05 else A(1, 0, 0); fr = unit(np.cross(ax, u)); fr = -fr if fr @ v > 0 else fr
        c.cone((s * .17, .0, .16), .15, e, .13, .06).cone(e, .125, lerp(e, k, .7), .07, .05).cone(lerp(e, k, .7), .07, k, .062, .03).ell(lerp(e, k, .35) + fr * .03, (.075, .16, .075), frame(u, ax), .04).ell(k + fr * .012, (.06, .07, .064), frame(u, ax), .02).cone(k, .054, lerp(k, f, .85), .038, .03).ball(f, .05, .025).cone(f, .042, lerp(f, t, .5), .045, .025)
        y = unit(t - f); z = unit(np.cross(ax, y)); hoof = Clay().cone(f, .043, lerp(f, t, .6), .05, .02)
        for i in range(4): a = (i - 1.5) * .3; g_ = y * math.cos(a) + ax * math.sin(a); hoof.cone(lerp(f, t, .45), .038, f + g_ * np.linalg.norm(t - f) * (1.06 - .03 * abs(i - 1.5)), .034, .008, (z, 1.25))
        out.append(hoof.skin(.019)); bw = -unit(np.cross(ax, v)); bw = bw if bw @ fr < 0 else -bw
        for i in range(5): p = lerp(k, f, .12 + .2 * i) + bw * .03; out.append(leaf([p, p + bw * .055 + v * .05, p + bw * .06 + v * .13], [.05, .065, .012], ax, .013, .8, 5))
    # the body: scales give way to coils, a fin at the end
    T = curve([(0, -.12, -.05), *tail], 14); c.chain(T, np.interp(np.linspace(0, 1, 14), np.linspace(0, 1, len(tail_r)), tail_r), .05); out += [slim(c.skin(.029), 8000), slim(g.skin(.0088), 7500), slim(M.skin(.0145), 5500)]
    if fin is not None: out += fluke(T[-1], T[-1] - T[-2], fin, .55)
    for w in wings: out += wing(**w)
    q = np.random.default_rng(5)
    for r in range(3):      # (the fringe where the horse becomes a fish)
        for i in range(15): a = i / 15 * 6.283 + r * .2; e = A(math.sin(a), 0, math.cos(a)); p = A(0, -.27 - .1 * r, .0) + e * A(.245 - .008 * r, 0, .28 - .015 * r); out.append(leaf([p, p + A(0, -.13, 0) + e * .035, p + A(0, -.27, 0) + e * q.uniform(.0, .05)], [.07, .1, .09, .045, .012], e, .016, 1.1, 7))
    return merge(out)


def wild():
    return horse([(0, .4, -.1), (.02, .72, -.12), (.03, .98, .0)], (.02, .5, .86), (.0, .85, -.5), {1: ((.2, -.02, .46), (.24, .13, .82), (.27, -.2, .98), (.28, -.42, 1.03)), -1: ((-.2, .02, .44), (-.25, .24, .78), (-.3, .0, 1.0), (-.31, -.2, 1.1))}, [(0, -.45, -.15), (.0, -.78, -.4), (-.05, -.85, -.85), (-.1, -.7, -1.2)], mane=1, mouth=.62,
        wings=[dict(root=(s * .22, .08, -.18), elbow=(s * .42, .32, -.42), wrist=(s * .55, .38, -.72), tip=(s * .5, .22, -1.15), back=(s * .06, -.62, -.3), up=(s, .25, .1)) for s in S2])


def calm():
    return horse([(0, .42, -.02), (.0, .72, .06), (.03, .98, .2)], (.12, -.86, .5), (.05, .5, .86), {1: ((.2, -.12, .46), (.26, .0, .85), (.25, -.42, .98), (.25, -.62, 1.05)), -1: ((-.2, -.16, .46), (-.2, -.16, .9), (-.12, -.5, 1.12), (-.1, -.68, 1.22))}, [(0, -.45, -.2), (-.15, -.62, -.6), (-.45, -.45, -.95), (-.75, -.15, -1.1), (-.95, .1, -1.05)], mane=-1, fin=(.2, .2, 1),
        wings=[dict(root=(s * .22, .08, -.18), elbow=(s * .5, .42, -.32), wrist=(s * .82, .5, -.5), tip=(s * 1.25, .36, -.72), back=(s * .16, -.72, -.16), up=(s * .25, .3, 1 if s < 0 else .2), web=1.) for s in S2])


# ---- tritons ----------------------------------------------------------------------------------------------------------
def fishtail(c, B, T, R, out, fin, seed=2, L=.34):
    """the hips' fringe of fins, the tail along T and its fluke"""
    q = np.random.default_rng(seed); P, F = B["P"], B.pelvis; T = curve([P - F[1] * .04, *T], 13); c.chain(T, np.interp(np.linspace(0, 1, 13), np.linspace(0, 1, len(R)), R), .05); out += fluke(T[-1], T[-1] - T[-2], fin, L)
    for r in range(3):
        for i in range(13): a = (i + r * .5) / 13 * 6.283; e = F[0] * math.sin(a) + F[2] * math.cos(a); d = unit(T[4] - T[0]); p = P - F[1] * (.06 + .05 * r) + F[0] * math.sin(a) * (.15 - .004 * r) + F[2] * math.cos(a) * (.115 - .004 * r); out.append(leaf([p, p + d * .075 + e * .022, p + d * .16 + e * q.uniform(.005, .035)], [.04, .058, .05, .025, .008], e, .011, 1.1, 7))


def triton(B, T, R, fin, H, hands, conch=None, cell=.0135):
    c = Clay(); out = []; torso(c, B); [arm(c, B, s, g=1.06) for s in "lr"]; fishtail(c, B, T, R, out, fin); out += [slim(c.skin(cell), 11000), slim(H.skin(.0052), 7500)] + [hand_on(B, s, *a, **k).skin(.0082) for s, (a, k) in hands.items()]
    if conch:      # (a triton's horn: a tapering shell, one ridge winding up it, its lip flared round an open mouth)
        a, b = A(*conch[0]), A(*conch[1]); d = (b - a) * 1.12; F = frame(d, (0, 0, 1)); G = M3(); R_ = []; m = 22
        for i in range(34):
            t = i / 33; r = .013 + .085 * t ** 1.25 + .05 * max(0, t - .82) / .18
            R_.append([a + d * t + (F[0] * math.cos(w) + F[2] * math.sin(w)) * r * (1 + (.3 * ((w / 6.283 - 5.5 * t) % 1) - .1) * (t < .9)) for w in np.linspace(0, 6.283, m, endpoint=False)])
        for t, r in ((.985, .125), (.88, .07), (.7, .03)): R_.append([a + d * t + (F[0] * math.cos(w) + F[2] * math.sin(w)) * r for w in np.linspace(0, 6.283, m, endpoint=False)])
        G.rings([[tuple(p) for p in r] for r in R_]); out.append((np.array(G.V), np.array(G.F)))
    return merge(out)


# ---- people in clothes ------------------------------------------------------------------------------------------------
ring = lambda y, rx, rz, a, cx=0, cz=0: (cx + rx * math.sin(a), y, cz + rz * math.cos(a))


def gown(B, knee=None, hem=.02, r=(.25, .22), folds=8, seed=1, amp=.03, waist=1.04, per=6, m=12, girdle=True):
    """a long dress: its bodice in fine folds over the breast, the skirt from the girdle to the ground, a bent knee pressing through (`knee` l or r)"""
    P, C = B["P"], B["C"]; ox, oz = P[0], P[2]; out = []; w0 = P[1] + waist - .96
    for h, a0 in ((0, 0), (1, math.pi)):
        G = []
        for i in range(9):
            a = a0 + (i / 8 * 2 - 1) * 1.66; g = [ring(w0, .118, .1, a, ox, oz), ring(P[1] - .02, .17, .135, a, ox, oz)]
            for y, f in ((.62, .45), (.3, .75), (hem, 1.)): g.append(ring(y, .165 + (r[0] - .165) * f, .13 + (r[1] - .13) * f, a, ox * (1 - f), oz * (1 - f)))
            if knee:
                k = B[knee + "k"]; t = B[knee + "a"]
                for j, q in ((2, lerp(B[knee + "h"], k, .75)), (3, lerp(k, t, .45))): d = A(*g[j]) - q; e = math.exp(-((d[0] / .1) ** 2)) * max(0, math.cos(a)); g[j] = (g[j][0], g[j][1], max(g[j][2], g[j][2] * (1 - e) + (q[2] + (.1 if j == 2 else .075)) * e))
            G.append(g)
        out.append(cloth(G, folds, amp, (0, 0, 1 if h == 0 else -1), m, per, seed + h, (.25, 1), hem=.008, back=False))
    F = B.chest; c = lambda x, y, z: C + A(x, y, z) @ F
    out.append(cloth([[c(x * .9, .19, .035), c(x * 1.05, .1, .1 + .02 * (abs(x) < .1)), c(x, .03, .155 - .03 * (abs(x) < .02) - .06 * (abs(x) > .12)), c(x * .85, -.1, .115 - .05 * (abs(x) > .12)), A(ox + x * .8, w0 - .03, oz + .12 - .05 * (abs(x) > .12))] for x in (-.165, -.08, 0, .08, .165)], folds * .9, amp * .32, F[2], 11, per - 1, seed + 5, (.9, .9), back=False))
    out.append(cloth([[c(x * .9, .19, -.075), c(x, .05, -.115), A(ox + x * .8, w0 - .03, oz - .115)] for x in (-.17, 0, .17)], folds * .7, amp * .35, -F[2], 7, per - 2, seed + 6, (.9, .9), back=False))
    if girdle: g = Clay(); g.chain([ring(w0 + .0, .128, .115, a, ox, oz) for a in np.linspace(0, 6.283, 17)], .015, .004); out.append(g.skin(.0125))
    return out


def mantle(B, s=1, amp=.028, folds=5, seed=3, low=.45, per=6):
    """a cloak from one shoulder (`s` 1 the left) down the back, drawn across the hips and gathered over the forearm of the same side"""
    C, P, F = B["C"], B["P"], B.chest; c = lambda x, y, z: C + A(x * s, y, z) @ F; p = lambda x, y, z: P + A(x * s, y, z); w = B["le" if s > 0 else "re"]; e = lambda x, y, z: w + A(x * s, y, z)
    return [cloth([[p(-.2, .09, -.05), p(-.19, .06, .09), p(-.08, .05, .16), p(.06, .07, .175), p(.17, .12, .13), e(-.02, .02, .06)], [p(-.2, .0, -.07), p(-.21, -.04, .1), p(-.08, -.08, .19), p(.08, -.06, .205), p(.2, .02, .16), e(.0, -.03, .09)], [p(-.21, -.18, -.08), p(-.225, -.24, .1), p(-.08, -.3, .215), p(.1, -.26, .225), p(.24, -.12, .16), e(.02, -.09, .06)]], folds * .8, amp, F[2], 18, per, seed, (.7, 1), back=False),
            cloth([[e(-.05, .02, .05), e(-.03, -.12, .08), e(-.03, -.38, .09), e(-.03, -low - .1, .09)], [e(.03, .035, .04), e(.05, -.12, .05), e(.05, -.4, .06), e(.06, -low - .02, .06)], [e(.03, .03, -.05), e(.055, -.12, -.05), e(.05, -.4, -.05), e(.06, -low - .16, -.04)], [e(-.05, .0, -.07), e(-.03, -.12, -.09), e(-.03, -.4, -.08), e(-.02, -low - .1, -.07)]], folds, amp * .9, (s, 0, .2), 11, per, seed + 1, (.4, 1)),
            cloth([[c(-.02, .215, -.07), c(-.05, .05, -.13), p(-.14, .05, -.15), p(-.2, -.2, -.13)], [c(.1, .215, -.075), c(.08, .05, -.145), p(.0, .02, -.17), p(-.02, -.2, -.2)], [c(.2, .19, -.05), c(.2, .03, -.12), p(.18, .02, -.15), p(.2, -.16, -.14)]], folds, amp * .8, -F[2], 10, per, seed + 2, (.5, 1), back=False),
            cloth([[c(.05, .2, .06), c(.06, .23, -.01), c(.05, .2, -.08)], [c(.2, .16, .07), c(.225, .2, -.01), c(.21, .15, -.08)]], 2.5, amp * .6, (0, 1, 0), 7, per, seed + 3, (.8, .8), back=False)]


def fruit(c, p, r, seed, n=12, s=.034):
    q = np.random.default_rng(seed)
    for i in range(n): d = unit(q.normal(size=3) + (0, .35, 0)); c.ball(A(*p) + d * r * q.uniform(.55, 1), s * q.uniform(.75, 1.25), .004)


def horn(P, r, seed, k=1.):
    """a horn of plenty along P, r wide at its mouth, fruit pouring out"""
    c = Clay(); P = curve(P, 12); c.chain(P, np.linspace(.012, r, 12), .01)
    for i in range(2, 12, 2): t = np.linspace(.012, r, 12)[i]; F = frame(P[i] - P[i - 1], (1, 0, .1)); c.chain([P[i] + (F[0] * math.cos(w) + F[2] * math.sin(w)) * t for w in np.linspace(0, 6.283, 11)], .0095, .006)
    fruit(c, P[-1] + unit(P[-1] - P[-2]) * r * .45, r * 1.05, seed, 16, .036 * k); return c


def dressed(B, H, hands, extra, bare=(), knee="l", q=1., feet=True, n=(3000, 5000), mant=1, hc=.0058, folds=8, **k):
    """a clothed figure: only what shows of the body is carved"""
    c = Clay(); C = B["C"]; F = B.chest; c.ell(C + A(0, .1, -.01) @ F, (.15, .09, .08), F, .05).cone(B["N"] - F[1] * .03, .05, B["H"] - A(0, .06, .02), .046, .03).cone(C, .1, B["P"], .1, .05); [c.cone(B["N"] + A(s * .02, .03, -.02) @ F, .036, C + A(s * .14, .175, -.03) @ F, .032, .035) for s in S2]; [arm(c, B, s, male=False, g=1.05) for s in "lr"]; c.cone(B["P"], .11, (B["P"][0] * .4, .13, B["P"][2] * .4), .1, .05)
    out = [slim(c.skin(.017 * q), n[0]), slim(H.skin(hc), n[1])] + [hand_on(B, s, *a, **kw).skin(.0085 * q ** .5) for s, (a, kw) in hands.items()] + gown(B, knee, folds=folds, per=6 if q < 1.2 else 5, m=12 if q < 1.2 else 9, **k)
    if mant: out += mantle(B, mant, per=6 if q < 1.2 else 5)
    if feet: out += [set_on(foot(s > 0), (s * .09, .085, .15 + (.05 if (s > 0) == (knee == "l") else 0)), look(s * 14)).skin(.0115) for s in S2]
    return out + [e.skin(.0105 * q ** .7) if isinstance(e, Clay) else e for e in extra]


def abundance():
    """Filippo della Valle's Abundance: she looks down on the fruit in her horn, held on her left hip; at her feet a vase turned over, its water running out"""
    B = Bones(P=(.02, .97, 0), H=(.03, 1.665, .03), lk=(.13, .5, .1), la=(.14, .09, .06), rs=(-.17, 1.44, -.01), ls=(.17, 1.425, -.01), re=(-.215, 1.16, .07), rw=(.0, 1.115, .2), le=(.27, 1.17, -.03), lw=(.2, 1.03, .19))
    v = Clay().chain([(-.2, .12, .12), (-.33, .15, .16), (-.42, .16, .19)], [.1, .115, .05], .02).chain([(-.42, .16, .19), (-.47, .165, .205)], [.05, .075], .008).ell((-.485, .167, .21), (.03, .05, .05), k=.006, cut=True); w = [cloth([[(-.48, .16, .18), (-.52, .08, .2), (-.53, .0, .22)], [(-.48, .15, .26), (-.5, .08, .29), (-.5, .0, .33)]], 3, .008, (-1, .2, .5), 6, 5, 1)]
    return merge(dressed(B, set_on(head(False, hair="long", seed=2, wreath="ears"), B["H"], look(12, 16, -4)), {"r": (((.3, -1, -.1),), dict(curl=.4)), "l": (((-.3, 1, 0),), dict(curl=.5))}, [horn([(.36, .78, .1), (.33, .92, .16), (.22, 1.05, .22), (.08, 1.1, .25)], .1, 3), v, *w]))


def salubrity():
    """his Salubrity, crowned with laurel: the spear in her left hand, in her right the cup a snake drinks from"""
    B = Bones(P=(-.02, .97, 0), H=(-.02, 1.665, .02), rk=(-.13, .5, .1), ra=(-.14, .09, .06), rs=(-.17, 1.43, -.01), ls=(.17, 1.44, -.01), re=(-.25, 1.18, .02), rw=(-.2, 1.07, .22), le=(.33, 1.25, .0), lw=(.41, 1.43, .12)); cup = Clay().cone((-.19, 1.05, .32), .02, (-.19, 1.1, .32), .014, .01).chain([(-.19, 1.1, .32), (-.19, 1.135, .32), (-.19, 1.165, .32)], [.025, .055, .066], .006).ell((-.19, 1.19, .32), (.05, .035, .05), k=.005, cut=True)
    T = curve([(-.33, .1, .22), (-.42, .35, .16), (-.28, .6, .26), (-.4, .85, .22), (-.37, 1.1, .28), (-.33, 1.26, .31), (-.25, 1.235, .32)], 26); cup.chain(T, np.concatenate([np.linspace(.01, .022, 13), np.linspace(.022, .017, 13)]), .006).ell(T[-1], (.034, .015, .02), k=.008)
    sp = Clay().cone((.44, .02, .16), .014, (.43, 1.95, .13), .013, .004).cone((.43, 1.95, .13), .03, (.43, 2.09, .125), .004, .004, ((0, 0, 1), 2.))
    return merge(dressed(B, set_on(head(False, seed=3, wreath="laurel"), B["H"], look(-14, 6, 3)), {"r": (((.2, 1, .1),), dict(curl=.7)), "l": (((-.6, 0, .8),), dict(curl=1.2, thumb=.9, line=(-.15, -.2, 1)))}, [cup, sp], knee="r", mant=1, seed=11))


def season(k):
    """one of the four on the attic: fruit (0), the fields' corn (1), autumn's cup and grapes (2), the garden's flowers (3)"""
    m = -1 if k % 2 else 1; B = Bones(P=(.03 * m, .97, 0), H=(.0, 1.665, .02), **{("l" if m > 0 else "r") + "k": (m * .13, .5, .1), ("l" if m > 0 else "r") + "a": (m * .14, .09, .06)}, rs=(-.17, 1.44, -.01), ls=(.17, 1.44, -.01), **[dict(re=(-.27, 1.2, .02), rw=(-.2, 1.02, .16), le=(.27, 1.18, .03), lw=(.14, 1.1, .2)), dict(re=(-.27, 1.2, .02), rw=(-.12, 1.12, .2), le=(.28, 1.17, -.03), lw=(.32, .94, .08)), dict(re=(-.33, 1.24, .03), rw=(-.36, 1.45, .16), le=(.27, 1.18, .03), lw=(.18, 1.03, .18)), dict(re=(-.27, 1.18, .02), rw=(-.18, 1.06, .2), le=(.27, 1.18, .02), lw=(.18, 1.06, .2))][k])
    e = Clay()
    if k == 0: e = horn([(.34, .8, .1), (.3, .95, .17), (.18, 1.1, .23), (.08, 1.25, .25)], .09, 5)
    if k == 1:
        for i in range(9): a = (i - 4) * .11; p = A(-.12 + .1 * math.sin(a), 1.42 - .05 * abs(a), .22 + .02 * (i % 3)); e.cone((-.1, 1.0, .23), .008, p, .007, .006); [e.ball(p + A(.5 * math.sin(a), 1, 0) * .024 * j + A(.009 * (-1) ** j, 0, 0), .0145, .004) for j in range(5)]
    if k == 2: e.cone((-.37, 1.47, .2), .012, (-.37, 1.53, .2), .014, .008).cone((-.37, 1.53, .2), .025, (-.37, 1.6, .2), .058, .006); [e.ball((.17 + .03 * math.sin(i * 2.4) * (1 - i / 22), .99 - .013 * i, .24 + .03 * math.cos(i * 2.4) * (1 - i / 22)), .0215, .003) for i in range(18)]
    if k == 3: fruit(e, (0, 1.12, .26), .13, 9, 20, .03); e.ell((0, 1.07, .22), (.17, .05, .09), k=.02)
    return merge(dressed(B, set_on(head(False, hair="long" if k % 2 else "knot", seed=k, wreath=("laurel", "ears")[k % 2]), B["H"], look(18 * m, 12)), {"r": (((.6, .3, -.4) if k != 2 else (.6, 0, .5),), dict(curl=.8)), "l": (((-.6, .3, -.4),), dict(curl=.8))}, [e], knee="l" if m > 0 else "r", mant=-m, q=1.35, n=(2200, 2600), hc=.0068, seed=20 + k, folds=7))


def fame():
    """a winged Fame beside the arms, half kneeling on the scroll, one hand on the shield (towards +x), the trumpet at her lips"""
    B = Bones(P=(-.05, .8, .02), C=(-.12, 1.1, .05), N=(-.13, 1.33, .04), H=(-.16, 1.49, .07), lk=(.12, .55, .32), la=(.1, .1, .2), rk=(-.2, .42, .1), ra=(-.42, .16, -.18), ls=(.05, 1.29, .03), rs=(-.29, 1.25, .04), le=(.25, 1.13, .08), lw=(.42, 1.3, .1), re=(-.5, 1.18, .16), rw=(-.47, 1.42, .24)); t = Clay().chain([(-.22, 1.44, .19), (-.4, 1.5, .27), (-.66, 1.6, .39), (-.76, 1.64, .43)], [.011, .013, .022, .075], .006).ell((-.785, 1.65, .44), (.03, .05, .05), k=.006, cut=True)
    out = dressed(B, set_on(head(False, hair="knot", seed=5, blow=.6), B["H"], look(-38, -2)), {"r": (((.2, .2, -1),), dict(curl=1.1)), "l": (((.8, 0, -.4),), dict(curl=.3))}, [t], knee="l", q=1.3, n=(2600, 2400), hc=.0068, mant=0, feet=False, seed=31, folds=8, hem=.12, r=(.3, .26))
    for s in S2: out += wing((-.12 + s * .07, 1.2, -.08), (-.12 + s * .3, 1.46, -.2), (-.12 + s * .52, 1.55, -.26), (-.12 + s * .85, 1.38, -.3), (s * .08, -.56, -.05), (0, .1, 1))
    return merge(out)


# ---- the two reliefs --------------------------------------------------------------------------------------------------
def soldier(B, H, hands, extra=(), q=1.9, cloak=True):
    """a Roman in his cuirass, a kilt of straps, a cloak"""
    c = Clay(); torso(c, B, m=1.4); [arm(c, B, s) for s in "lr"]; [leg(c, B, s) for s in "lr"]; P = B["P"]; out = [slim(c.skin(.021), 2600), slim(H.skin(.0078), 1500)] + [hand_on(B, s, *a, **k).skin(.013) for s, (a, k) in hands.items()] + [foot_on(B, s).skin(.015) for s in "lr"]
    for i in range(12): a = i / 12 * 6.283; e = A(math.sin(a), 0, math.cos(a)); p = P + A(0, .04, 0) + e * A(.165, 0, .14); out.append(leaf([p, p + e * .03 - A(0, .14, 0), p + e * .045 - A(0, .29, 0)], [.07, .08, .07], e, .012, .4))
    if cloak: C, F = B["C"], B.chest; out.append(cloth([[C + A(x, .2, -.05 - .02 * (x == 0)) @ F, C + A(x * 1.2, 0, -.16) @ F, P + A(x * 1.4, -.25, -.16), P + A(x * 1.6, -.6, -.14)] for x in (-.2, 0, .2)], 5, .025, (0, 0, -1), 8, 5, 3))
    return out + [e.skin(.014) if isinstance(e, Clay) else e for e in extra]


def helmet(c): c.ell((0, .045, -.012), (.092, .092, .112), k=.01).chain([(0, .06, .1), (0, .15, .06), (0, .175, -.02), (0, .13, -.12), (0, .02, -.17)], [.012, .024, .026, .024, .014], .008).cone((-.05, .035, .095), .01, (.05, .035, .095), .01, .006); return c


def scene(k):
    """0: Agrippa, standing, approves the plan of the aqueduct that the kneeling builder holds up to him, two officers behind; 1: the girl shows the soldiers the
    spring that runs at her feet, one bends to it with his helmet"""
    out = []; at = lambda F, x, z, yaw, s=1.: out.extend(turned(m, *placed((x, 0, z), yaw, s)) for m in F)
    std = dict(re=(-.27, 1.18, .03), rw=(-.16, 1.02, .2), le=(.27, 1.18, .0), lw=(.3, .95, .12)); kneel = lambda **j: Bones(P=(0, .55, 0), C=(.0, .85, .06), N=(.0, 1.08, .09), H=(.0, 1.24, .14), ls=(.19, 1.02, .08), rs=(-.19, 1.02, .08), lh=(.09, .5, 0), rh=(-.09, .5, 0), lk=(.13, .52, .44), la=(.12, .08, .4), rk=(-.13, .06, .12), ra=(-.13, .08, -.32), **j)
    if k == 0:
        B = Bones(H=(.0, 1.67, .02), **{**std, "re": (-.3, 1.27, .12), "rw": (-.38, 1.25, .38)}); at(soldier(B, set_on(head(seed=3), B["H"], look(-20, 8)), {"r": (((0, -1, 0),), dict(curl=.15)), "l": (((-1, 0, 0),), dict(curl=1.1))}), .42, .3, -32)
        pl = Clay().cone((-.17, 1.02, .55), .022, (.17, 1.02, .55), .022, .004).cone((-.15, .74, .5), .02, (.15, .74, .5), .02, .004); sh = cloth([[(-.15, 1.02, .55), (-.15, .74, .51)], [(.15, 1.02, .55), (.15, .74, .51)]], 1, .004, (0, 0, 1), 3, 6, 1)
        B = kneel(le=(.24, .8, .24), lw=(.16, 1.0, .46), re=(-.24, .8, .24), rw=(-.16, 1.0, .46)); at(soldier(B, set_on(head(beard=.06, seed=5), B["H"], look(6, -22)), {"r": (((.5, .5, .6),), dict(curl=.9)), "l": (((-.5, .5, .6),), dict(curl=.9))}, [pl, sh], cloak=False), -.45, .28, 48)
        for x, y, s in ((-.3, 25, 1.0), (.92, -30, .97)): B = Bones(**std); at(soldier(B, set_on(helmet(head(hair="", seed=6)), B["H"], look(10 if x < 0 else -10, 6)), {"r": (((.5, 0, 0),), dict(curl=1.)), "l": (((-1, 0, 0),), dict(curl=1.))}, [Clay().cone((-.15, .2, .24), .014, (-.17, 2.0, .16), .012, .004)]), x, -.02, y, s)
    else:
        B = Bones(P=(0, .97, 0), re=(-.31, 1.24, .1), rw=(-.36, 1.02, .28), le=(.26, 1.17, .02), lw=(.12, 1.08, .19), rs=(-.17, 1.44, 0), ls=(.17, 1.44, 0)); at(dressed(B, set_on(head(False, hair="long", seed=2), B["H"], look(-24, 14)), {"r": (((0, 0, -1),), dict(curl=.2)), "l": (((-.3, 0, -1),), dict(curl=.5))}, [], q=1.6, n=(1700, 1700), hc=.0085, seed=4, mant=1, folds=6), .42, .26, -14)
        hv = Clay().ell((0, .2, .72), (.11, .08, .12), k=.01).ell((0, .27, .72), (.09, .08, .1), k=.008, cut=True)
        B = kneel(le=(.24, .72, .3), lw=(.12, .38, .6), re=(-.24, .72, .3), rw=(-.12, .38, .6)); B["C"] = A(0, .82, .14); B["H"] = A(0, 1.16, .27); at(soldier(B, set_on(head(seed=9), B["H"], look(0, 28)), {"r": (((.6, 0, .3),), dict(curl=.8)), "l": (((-.6, 0, .3),), dict(curl=.8))}, [hv], cloak=False), -.72, .1, 58)
        for x, y, s in ((-.42, 22, 1.), (.98, -28, .97)): B = Bones(**{**std, "re": (-.3, 1.22, .08), "rw": (-.22, 1.3, .32)}); at(soldier(B, set_on(helmet(head(hair="", beard=.05 if x > 0 else 0, seed=6)), B["H"], look(12 if x < 0 else -12, 12)), {"r": (((0, 0, -1),), dict(curl=.3)), "l": (((-1, 0, 0),), dict(curl=1.))}, [Clay().cone((.32, .2, .2), .014, (.3, 2.0, .12), .012, .004)]), x, -.04, y, s)
        out.append(cloth([[(-.75, .16, .66), (-.5, .1, .72), (-.1, .03, .75)], [(-.72, .06, .82), (-.45, .03, .9), (0, .0, .92)]], 4, .02, (0, 1, .4), 8, 5, 2))
    V, T = merge(out); V = V * (1, 1, .55); k = V[T][:, :, 2].max(1) > -.03; return V, T[k]      # (flattened, and what lies in the wall left away)


# ---- the group: both horses and their tritons, in the site's metres ---------------------------------------------------
def placed(at, yaw, size, pitch=0, roll=0): return rot((0, 1, 0), yaw) @ rot((1, 0, 0), pitch) @ rot((0, 0, 1), roll) * size, A(*at)


WILD, CALM = placed((-6.55, 3.15, 4.7), -48, 2.35), placed((4.35, 3.0, 4.75), 12, 2.35)
def into(M, p): return np.linalg.solve(M[0], A(*p) - M[1])
def out_of(M, p): return M[0] @ A(*p) + M[1]


def group():
    """wild horse, its triton, calm horse, its triton: [(V, T)] in the site's metres"""
    TL, TR = placed((-4.35, 2.1, 4.8), -118, 2.95, 0, 0), placed((6.6, 2.35, 4.5), 14, 2.95)
    # the triton of the wild horse: from behind, leaning back against its pull, the left hand at the muzzle, the right on its shoulder; young, beardless
    lw = into(TL, out_of(WILD, (.12, 1.1, .3))); rw = into(TL, out_of(WILD, (.36, .1, .12))); B = dict(P=(0, .15, 0), C=(-.03, .45, -.05), N=(-.01, .68, -.06), H=(.03, .845, -.02), ls=(.175, .66, .0), rs=(-.2, .6, -.08), lh=(.09, .1, 0), rh=(-.09, .1, 0)); reach = lambda s, w, L=.535: A(*s) + unit(A(*w) - A(*s)) * min(L, np.linalg.norm(A(*w) - A(*s)))
    B["lw"] = reach(B["ls"], lw); B["le"] = bent(B["ls"], B["lw"], .3, .265, (.3, -1, .2)); B["rw"] = reach(B["rs"], rw); B["re"] = bent(B["rs"], B["rw"], .3, .265, (-.5, -1, -.2)); B = Bones(**B)
    H = set_on(head(seed=8, curls=1, mouth=.004), B["H"], look(6, -26, -6)); a = triton(B, [(0, -.25, -.06), (.08, -.42, -.22), (.12, -.38, -.48), (.02, -.12, -.62), (-.1, .1, -.6)], (.16, .16, .13, .1, .06, .035), (.4, .1, -1), H, {"l": ((B["le"] * 0 + (-.2, -.2, 1),), dict(curl=.8)), "r": (((.2, -.6, .6),), dict(curl=.35))})
    # and the one of the calm horse: bearded, his right hand in its mane, the left at the conch he blows
    rw = into(TR, out_of(CALM, (.18, .98, .05))); B = dict(P=(0, .15, 0), C=(.03, .45, .01), N=(.055, .675, .0), H=(.1, .825, .045), rs=(-.15, .645, .0), ls=(.235, .6, .02), lh=(.09, .1, 0), rh=(-.09, .1, 0)); B["rw"] = reach(B["rs"], rw); B["re"] = bent(B["rs"], B["rw"], .3, .265, (-.1, -1, .3)); mouth = A(*B["H"]) + look(42, 12).T @ A(0, -.071, .1); B["lw"] = mouth + A(.13, -.09, .02); B["le"] = bent(B["ls"], B["lw"], .3, .265, (.7, -1, .1)); B = Bones(**B)
    H = set_on(head(beard=.1, seed=6, blow=1.), B["H"], look(42, 12)); b = triton(B, [(0, -.25, -.04), (.02, -.45, -.18), (-.05, -.42, -.45), (-.18, -.15, -.55), (-.22, .08, -.5)], (.165, .165, .13, .1, .06, .035), (0, .2, 1), H, {"r": (((-.1, -.4, 1),), dict(curl=.9)), "l": (((-.6, .6, .2),), dict(curl=.75, line=(-.1, .75, .35)))}, (mouth, mouth + A(.15, -.12, .13)))
    return [turned(wild(), *WILD), turned(a, *TL), turned(calm(), *CALM), turned(b, *TR)]


if __name__ == "__main__":
    import sys, time
    out = sys.argv[1]
    if sys.argv[2] == "group":
        G = group(); print([len(g[1]) for g in G])
        for i, (e, a, f) in enumerate((((-2, 2.5, 22), (0, 3.2, 4), 42), ((-6.5, 2.6, 14), (-5.4, 3.6, 4.6), 36), ((6.5, 2.6, 14), (5.6, 3.6, 4.6), 36), ((6.6, 5.2, 8.6), (4.9, 4.9, 5.2), 30), ((-11, 5.4, 9), (-7.6, 5.6, 5.8), 26), ((9.5, 4.4, 8), (7.2, 4.3, 4.6), 36))): show(G, f"{out}/g{i}.png", e, a, f, (800, 700))
        os.system(f"cd {out}; magick montage g0.png g1.png g2.png g3.png g4.png g5.png -tile 3x2 -geometry +2+2 group.png"); sys.exit()
    for n in sys.argv[2:]:
        t = time.time(); m = scene(int(n[-1])) if n[:5] == "scene" else season(int(n[-1])) if n[:6] == "season" else globals()[n](); print(n, len(m[0]), len(m[1]), round(time.time() - t, 1), m[0].min(0).round(2), m[0].max(0).round(2)); lo, hi = m[0].min(0), m[0].max(0); c = (lo + hi) / 2; R = (hi - lo).max() * 1.95
        show([m], f"{out}/{n}_f.png", c + A(.05, .05, 1) * R, c); show([m], f"{out}/{n}_l.png", c + A(-.75, .1, .7) * R, c); show([m], f"{out}/{n}_r.png", c + A(.8, .1, .6) * R, c)
        os.system(f"magick {out}/{n}_f.png {out}/{n}_l.png {out}/{n}_r.png +append {out}/{n}.png; rm {out}/{n}_?.png")
