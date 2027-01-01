"""SEGOVIA'S AQUEDUCT (segovia_aqueduct.py): THE CAPITOLINE WOLF, the bronze that Rome gave in 1974, after the one in the Musei Capitolini. She stands along x, tense on
straight legs, ribs and teats showing, a mane of short locks down to her shoulders, her head turned to the side (z) towards whoever stands before her; under her sit Romulus
and Remus, chubby, reaching up. tube() carries an oval section along a path."""
import math
from segovia_kit import M3

PI = math.pi


def tube(m, P, n=8, flat=(0, 1, 0), caps=True):
    """P [(x, y, z, a, b), ...]: an oval across the path, `a` its half width to the side and `b` its half height"""
    R = []
    for i, p in enumerate(P):
        q0, q1 = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; d = [q1[k] - q0[k] for k in range(3)]; L = math.sqrt(sum(c * c for c in d)); d = [c / L for c in d]
        s = (d[1] * flat[2] - d[2] * flat[1], d[2] * flat[0] - d[0] * flat[2], d[0] * flat[1] - d[1] * flat[0]); l = math.sqrt(sum(c * c for c in s)); s = [c / l for c in s]
        u = (s[1] * d[2] - s[2] * d[1], s[2] * d[0] - s[0] * d[2], s[0] * d[1] - s[1] * d[0]); a, b = p[3], p[4] if len(p) > 4 else p[3]
        R.append([tuple(p[k] + s[k] * a * math.cos(2 * PI * j / n) + u[k] * b * math.sin(2 * PI * j / n) for k in range(3)) for j in range(n)])
    return m.rings(R, caps=caps)


def ball(m, x, y, z, r, n=7, ry=None):
    ry = ry or r; return m.rings([[(x + r * c * math.cos(2 * PI * j / n), y + ry * s, z + r * c * math.sin(2 * PI * j / n)) for j in range(n)] for c, s in ((.02, -1), (.75, -.66), (1, 0), (.75, .66), (.02, 1))], caps=False)


BODY = [(-.63, .83, .03, .04), (-.6, .815, .105, .115), (-.5, .79, .15, .165), (-.36, .775, .145, .155), (-.2, .765, .118, .13), (-.04, .755, .125, .145), (.12, .745, .15, .18), (.28, .745, .165, .2), (.42, .775, .155, .195), (.52, .82, .125, .16), (.59, .86, .06, .08)]      # x, middle, half width, half height


def section(x):
    for a, b in zip(BODY, BODY[1:]):
        if a[0] <= x <= b[0]: t = (x - a[0]) / (b[0] - a[0]); return [a[i] + (b[i] - a[i]) * t for i in range(4)]


def boy(m, x, z, turn, reach):
    """a sitting child, his face up to the teats; turn: which way he looks"""
    c, s = math.cos(turn), math.sin(turn); at = lambda u, y, v, *r: (x + u * c - v * s, y, z + u * s + v * c, *r)
    tube(m, [at(-.03, .035, 0, .06, .05), at(-.02, .1, 0, .085, .075), at(0, .19, 0, .075, .062), at(.01, .26, 0, .07, .05), at(.015, .295, 0, .03, .03)], 8, flat=(c, 0, s))
    hx, hy, hz = at(.02, .365, 0); ball(m, hx, hy, hz, .066, 8, .074); fx, fy, fz = at(.082, .372, 0); ball(m, fx, fy, fz, .013, 4)
    for k in range(6): a = 2 * PI * k / 6; ball(m, *at(-.012 + .045 * math.cos(a), .415 + .012 * math.cos(a), .045 * math.sin(a)), .026, 5)      # (curls)
    for v in (-1, 1):
        tube(m, [at(-.01, .05, .05 * v, .048), at(.13, .1, .085 * v, .043), at(.155, .085, .09 * v, .036), at(.19, .02, .08 * v, .024)], 6); tube(m, [at(.17, .018, .08 * v, .022, .016), at(.25, .02, .085 * v, .018, .014)], 5)
        up = reach if v > 0 else reach - .07; tube(m, [at(.01, .255, .07 * v, .03), at(.075, .285, .1 * v, .026), at(.1, up, .065 * v, .017)], 6); ball(m, *at(.103, up + .012, .062 * v), .022, 5)


def wolf():
    m = M3(); N = 14; ring = lambda x, y, a, b: [(x, y + b * math.sin(2 * PI * i / N), a * math.cos(2 * PI * i / N) * (1 if math.sin(2 * PI * i / N) > -.3 else .86)) for i in range(N)]
    m.block(-.8, .72, -.31, .31, 0, .045); m.rings([ring(*t) for t in BODY]); G = .045      # (she stands on her own bronze plate)
    for s in (-1, 1):      # the ribs, in relief on both flanks
        for k in range(6):
            x = -.12 + .072 * k; _, y, a, b = section(x); m.rings([[(x + .02 * j + dx - .05 * math.sin(t), y + (b + e) * math.sin(t), s * (a + e) * math.cos(t)) for dx, e in ((-.011, -.012), (0, .013), (.011, -.012))] for j, t in enumerate((-.85, -.35, .1, .5))])
    for i in range(4):      # the teats, four pairs
        x = -.3 + .125 * i; _, y, a, b = section(x)
        for s in (-1, 1): m.rings([[(x + r * math.cos(PI * j / 3), y - b + .03 - h, s * .055 + r * math.sin(PI * j / 3)) for j in range(6)] for r, h in ((.045, 0), (.036, .05), (.016, .09), (.012, .115))])
    # legs: x of the top, step of the foot, side
    for x, d, s in ((.44, .05, 1), (.42, -.05, -1)): tube(m, [(x - .02, .8, s * .09, .06, .1), (x - .015, .64, s * .115, .055, .075), (x - .01, .5, s * .115, .043, .05), (x + d * .3, .38, s * .112, .037, .04), (x + d * .4, .34, s * .112, .041, .046), (x + d * .7, .18, s * .11, .029, .032), (x + d, .08, s * .11, .036, .038)], 8, flat=(1, 0, 0)); paw(m, x + d, s * .11, G)
    for x, d, s in ((-.47, -.06, 1), (-.47, .06, -1)): tube(m, [(x, .82, s * .07, .07, .13), (x + .01, .66, s * .11, .066, .115), (x + .035, .53, s * .115, .05, .075), (x + d * .4 - .02, .42, s * .115, .036, .05), (x + d - .06, .33, s * .113, .031, .043), (x + d - .035, .2, s * .11, .027, .031), (x + d, .08, s * .11, .035, .038)], 8, flat=(1, 0, 0)); paw(m, x + d, s * .11, G)
    tube(m, [(-.59, .88, 0, .035), (-.67, .84, .01, .038), (-.72, .7, .02, .036), (-.73, .52, .03, .042), (-.71, .36, .035, .045), (-.69, .25, .035, .012)], 7, flat=(0, 0, 1))
    # the neck rises forward and turns to the side; short locks lie on it in rows
    NECK = [(.4, .85, 0, .125, .16), (.5, .96, .005, .118, .145), (.57, 1.06, .03, .108, .122), (.605, 1.13, .085, .098, .105), (.615, 1.155, .15, .092, .096)]; tube(m, NECK, 10, flat=(-.6, .8, 0))
    for r, (cx, cy, cz, a, b) in enumerate(NECK[:4]):
        n = NECK[r + 1]; d = [n[k] - (cx, cy, cz)[k] for k in range(3)]; L = math.sqrt(sum(c * c for c in d)); d = [c / L for c in d]; u = (-d[1], d[0], 0); l = math.hypot(*u[:2]); u = (u[0] / l, u[1] / l, 0); s = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
        for j in range(11):
            t = 2 * PI * (j + .5 * (r % 2)) / 11; o = [s[k] * a * 1.0 * math.cos(t) + u[k] * b * 1.0 * math.sin(t) for k in range(3)]; w = [-s[k] * math.sin(t) + u[k] * math.cos(t) for k in range(3)]; c = (cx + d[0] * .06, cy + d[1] * .06, cz + d[2] * .06); lo = math.hypot(*o) or 1
            P = lambda f, g, h: tuple(c[k] + o[k] * (1 + h / lo) + d[k] * f + w[k] * g for k in range(3)); m.rings([[P(.035, -.026, -.02), P(.035, .026, -.02), P(.03, 0, .022)], [P(-.055, -.02, -.012), P(-.055, .02, -.012), P(-.05, 0, .026)], [P(-.085, -.002, 0), P(-.085, .002, 0), P(-.085, 0, .003)]])
    # the head, looking along z, a little down
    X = .617; hd = lambda z, y, a, b, n=10: [(X + a * math.cos(2 * PI * i / n), y + b * math.sin(2 * PI * i / n), z) for i in range(n)]
    m.rings([hd(*t) for t in ((.11, 1.165, .07, .08), (.17, 1.18, .103, .106), (.235, 1.183, .102, .098), (.285, 1.17, .078, .074), (.32, 1.152, .056, .05), (.385, 1.143, .046, .04), (.44, 1.138, .041, .036), (.465, 1.135, .024, .022))])
    m.rings([hd(z, y, a, b, 7) for z, y, a, b in ((.23, 1.105, .058, .03), (.31, 1.082, .042, .02), (.4, 1.068, .033, .016), (.425, 1.07, .015, .01))])      # (the jaw, the mouth a little open)
    ball(m, X, 1.158, .462, .02, 6)
    for s in (-1, 1):
        ball(m, X + s * .05, 1.193, .288, .019, 6); tube(m, [(X + s * .018, 1.208, .3, .012), (X + s * .05, 1.224, .298, .014), (X + s * .085, 1.212, .27, .009)], 5)      # (eye and brow)
        m.rings([[(X + s * (.066 + .044 * math.cos(t) * k + .02 * (1 - k)), 1.245 + h, .165 + .026 * math.sin(t) * k + .02 * (1 - k)) for t in (PI * j / 3 for j in range(6))] for k, h in ((1, 0), (.85, .045), (.45, .08), (.05, .102))])      # (ears, upright)
    boy(m, .13, .02, 1.25, .5); boy(m, -.2, .03, 2.0, .49)
    k = 1.22; m.V = [(x * k, y * k, z * k) for x, y, z in m.V]; return m


def paw(m, x, z, g):
    m.rings([[(x + u, g + y, z + v) for u, v in ((-.045, -.034), (.05, -.042), (.095, -.024), (.095, .024), (.05, .042), (-.045, .034))] if y < .02 else [(x + u, g + y, z + v) for u, v in ((-.035, -.028), (.035, -.032), (.07, -.018), (.07, .018), (.035, .032), (-.035, .028))] for y in (-.005, .045)])
    for v in (-.024, 0, .024): m.box(x + .088, z + v, .03, .018, g - .003, g + .024, .7)
