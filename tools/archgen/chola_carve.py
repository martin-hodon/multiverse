# CHOLA FIGURES as meshes (2026-12-24, for the Brihadisvara at Thanjavur): the gods of the niches, the door guardians, the dancer of the karanas, Nandi.
# Each is a field of rounded limbs melted together (sanssouci_carve.skin). Types after the originals' stance and dress, not copies of single works.
# A figure's frame: its feet's middle at the origin, +z out of the wall, y up, 1 high to the crown; Nandi looks along +x and is 1 long.
import math, random
import numpy as np
from sanssouci_carve import skin, ball


def person(legs, arms, sway=0.0, hip=.47, crown="tall", female=False, stout=1.0, cell=.03, lean=0.0, sash=True, extra=()):
    """legs, arms: lists of joints [(x, y, z), ...] from the hip (the shoulder) on; `sway` the hip's shift, `lean` the chest's"""
    q = stout; h, c = (sway, hip, 0), (lean, hip + .22, .012)
    s = lambda d: (c[0] + d * .105 * q, c[1] + .055, 0)
    top = c[1] + .055
    L = [(h, .078 * q, (sway * .5 + lean * .5, hip + .1, .005), .056 * q, .04), ((sway * .5 + lean * .5, hip + .1, .005), .054 * q, c, .076 * q, .04), (s(-1), .038 * q, s(1), .038 * q, .03),
         ((c[0], top + .01, 0), .03 * q, (c[0], top + .07, .005), .027 * q, .02), ((c[0], top + .115, .014), .046 * q, (c[0], top + .142, .004), .045 * q, .02), ball((c[0], top + .115, .062 * q), .012, .012)]
    y = top + .165
    if crown == "tall": L += [((c[0], y, 0), .05 * q, (c[0], y + .075, 0), .036 * q, .012), ((c[0], y + .08, 0), .026 * q, (c[0], y + .13, 0), .012, .012)]
    elif crown == "flame": L += [((c[0] + .1 * math.sin(a), y - .02 + .1 * math.cos(a), -.02), .02, (c[0] + .03 * math.sin(a), y - .02, 0), .03, .02) for a in np.linspace(-1.9, 1.9, 7)]
    else: L += [((c[0], y - .005, 0), .042 * q, (c[0], y + .05, -.01), .022, .015)]
    for k, J in enumerate(legs):
        J = [(h[0] + (-.045 if k == 0 else .045) * q, hip - .02, .005), *J]
        for i, (a, b) in enumerate(zip(J, J[1:])): L.append((a, (.056, .038, .028)[min(i, 2)] * q, b, (.038, .026, .022)[min(i, 2)] * q, .02))
        f = J[-1]; L.append((f, .024 * q, (f[0] + (-.02 if k == 0 else .02), f[1] - .012, f[2] + .045), .018 * q, .015))
    for J in arms:
        d = 1 if J[0][0] > c[0] else -1
        J = [s(d), *J]
        for i, (a, b) in enumerate(zip(J, J[1:])): L.append((a, (.032, .025)[min(i, 1)] * q, b, (.025, .019)[min(i, 1)] * q, .014))
        L.append(ball(J[-1], .025 * q, .012))
    # necklace, girdle and its falling sash, the ear rings
    L += [ball((c[0] + .055 * math.sin(a) * q, top - .012 - .03 * math.cos(a), .058 * q), .012, .01) for a in np.linspace(-1.2, 1.2, 5)] + [ball((h[0] + .078 * math.sin(a) * q, hip + .03, .062 * math.cos(a) * q), .016, .012) for a in np.linspace(-1.4, 1.4, 6)]
    if sash: L.append(((h[0], hip + .0, .07 * q), .018, (h[0] - .01, hip - .17, .055), .01, .015))
    L += [ball((c[0] + d * .055 * q, top + .095, .0), .016, .01) for d in (-1, 1)]
    if female: L += [ball((c[0] + d * .042, c[1] + .01, .055), .036, .02) for d in (-1, 1)]
    g = max(0, cell - .018) * .5                          # (a coarse net loses what is thinner than itself: the limbs a little fuller)
    return skin([(a, ra + g, b, rb + g, k) for a, ra, b, rb, k in L + list(extra)], cell)


def god(kind, cell=.032):
    """a god of the niches: 0 with axe and deer, 1 leaning on his bull's side (one arm wide), 2 the archer, 3 half woman, 4 hands joined on a sword"""
    st = [(-.05, .25, .02), (-.06, .025, .01)], [(.06, .25, .02), (.07, .025, .01)]
    up = lambda d, x=.2, y=.86: [(d * .2, .67, .02), (d * x, y, .04)]
    low = {0: ([(-.17, .6, .02), (-.13, .69, .1)], [(.18, .6, .02), (.15, .52, .09)]), 1: ([(-.19, .62, .02), (-.27, .56, .06)], [(.17, .6, .02), (.1, .5, .08)]), 2: ([(-.2, .65, .02), (-.12, .72, .1)], [(.22, .68, .04), (.29, .74, .08)]),
           3: ([(-.17, .6, .02), (-.13, .69, .1)], [(.17, .58, .02), (.18, .42, .05)]), 4: ([(-.16, .6, .03), (-.04, .55, .1)], [(.16, .6, .03), (.04, .53, .1)])}[kind]
    arms = [*low] + ([up(-1), up(1)] if kind != 4 else [])
    bow = [((.3, .5, .08), .012, (.33, .75, .09), .014, .01), ((.33, .75, .09), .014, (.28, .97, .08), .01, .01)] if kind == 2 else [((-.0, .5, .12), .016, (0, .05, .1), .014, .01)] if kind == 4 else []
    return person(st, arms, sway=(.012, .035, -.02, .04, 0)[kind], female=kind == 3, cell=cell, extra=bow)


def guardian(cell=.022):
    """a dvarapala: four arms, tusked and stout, one foot set on the club he leans on, a hand raised in warning"""
    club = [((.17, .02, .1), .055, (.15, .2, .1), .045, .02), ((.15, .2, .1), .034, (.13, .5, .1), .024, .02)]
    legs = [(-.09, .25, .03), (-.1, .03, .01)], [(.2, .36, .13), (.1, .19, .17)]
    arms = [(-.2, .62, .04), (-.24, .78, .1)], [(.2, .6, .05), (.13, .5, .12)], [(-.24, .72, .0), (-.29, .9, .03)], [(.24, .72, .0), (.3, .88, .03)]
    snake = [((-.12 + .05 * math.sin(9 * t), .4 - .3 * t, .09), .018, (-.12 + .05 * math.sin(9 * t + 1.8), .4 - .3 * t - .06, .09), .016, .01) for t in np.linspace(0, .8, 5)]
    return person(legs, arms, sway=-.02, lean=-.015, stout=1.2, sash=False, cell=cell, extra=club + snake)


def dancer(k, cell=.045):
    """one of the karanas: the knees bent out, a leg crossed or lifted, two arms at the chest and two flung"""
    R = random.Random(100 + k); u = R.uniform
    d = 1 if k % 2 else -1; lift = k % 3
    stand = [(-d * .16, .28, .06), (-d * .07, .03, .02)]
    other = [[(d * .17, .28, .06), (d * u(.1, .2), .03, .02)], [(d * .15, .42, .12), (-d * u(0, .12), .33, .15)], [(d * .2, .4, .05), (d * u(.24, .32), u(.2, .5), .06)]][lift]
    legs = (stand, other) if d > 0 else (other, stand)
    arm = lambda s: [(s * u(.17, .23), u(.58, .78), .03), (s * u(.2, .36), u(.55, .95), .05)]
    arms = [arm(-1), arm(1), [(-.17, .6, .05), (-.05, .66, .11)], [(.17, .6, .05), (u(.02, .15), u(.5, .66), .11)]]
    return person(legs, arms, sway=d * u(.0, .03), hip=.4, lean=-d * u(0, .03), crown="flame" if lift == 2 else "low", sash=False, cell=cell)


def nandi(cell=.022):
    """the bull lying with his head raised, 1 long and .6 high: hump, dewlap, the bells round his neck, his legs folded, on a thin plinth"""
    L = [((-.3, .1, 0), .105, (.14, .1, 0), .105, .05), ((-.33, .215, 0), .155, (.06, .235, 0), .165, .08), ((-.02, .2, 0), .16, (.18, .3, 0), .14, .08), ((.02, .41, 0), .066, (.09, .45, 0), .068, .035), ((.17, .3, 0), .13, (.27, .455, 0), .085, .06), ((.24, .24, 0), .07, (.31, .38, 0), .05, .06),
         ((.29, .5, 0), .078, (.37, .475, 0), .064, .03), ((.37, .475, 0), .062, (.445, .43, 0), .046, .03), ball((.462, .425, 0), .044, .03)]
    for s in (-1, 1):
        L += [((.27, .52, s * .07), .022, (.23, .525, s * .15), .026, .015), ((.29, .56, s * .045), .022, (.285, .61, s * .055), .012, .01), ball((.35, .515, s * .058), .016, .008), ball((.475, .435, s * .025), .013, .008),
              ((.19, .13, s * .13), .062, (.36, .075, s * .12), .045, .03), ((.36, .075, s * .12), .042, (.22, .05, s * .16), .034, .02), ((.22, .05, s * .16), .03, (.17, .04, s * .16), .036, .02),
              ((-.32, .14, s * .13), .1, (-.13, .09, s * .17), .055, .04), ((-.13, .09, s * .17), .05, (-.3, .045, s * .2), .032, .02), ((-.3, .045, s * .2), .03, (-.36, .04, s * .19), .034, .02)]
        for a in np.linspace(.2, 2.7, 8): L.append(ball((.225 + .035 * math.cos(a), .355 + .115 * math.cos(a), s * .12 * math.sin(a)), .017, .008)); L.append(ball((.16 + .06 * math.cos(a), .32 + .135 * math.cos(a), s * .158 * math.sin(a)), .015, .008))
    L += [((-.48, .24, .02), .018, (-.47, .1, .08), .014, .02), ((-.47, .1, .08), .014, (-.38, .06, .22), .02, .02)]
    return skin(L, cell)
