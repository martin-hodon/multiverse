"""star_gates.py -- THE GATE FRONT EACH STAR FORT HAS (2027-01-01), after photographs, put together from portals.py: f(K, c, n, y, foot, h, name): c the arch's middle on the
wall's face, n the way out, y the threshold, `foot` metres down to the ditch's floor, `h` the wall's height over the threshold. GATES: a fort's fronts in its gates' order. (a library)"""
from kit import ROUND
from massing import row
from portals import CASTLE, CROSS, DISC, EAGLE, LION, OVAL, SHIELD, TWO_HEADED, WALKING, Portal

CREAM, WHITE, GOLD, ROSE = ["#d8c8a2", "#c8b790", "#e5d8b6", "#ad9c76"], ["#d6d0c2", "#c6bfb0", "#e3decf", "#a9a293"], ["#d9b878", "#c9a765", "#e6c98d", "#a98a50"], ["#b9796a", "#a86959", "#c88c7c", "#8b5346"]
QUINAS = [(SHIELD, .0, .42, .17), (SHIELD, -.2, .42, .17), (SHIELD, .2, .42, .17), (SHIELD, .0, .64, .17), (SHIELD, .0, .2, .17), *[(CASTLE, u, v, .11) for u, v in ((-.3, .84), (0, .85), (.3, .84), (-.33, .6), (.33, .6))]]      # Portugal's five shields and castles
SPAIN = [(CASTLE, -.2, .58, .28), (LION, .2, .58, .28), (LION, -.17, .2, .28), (CASTLE, .17, .2, .28)]


def plain(K, c, n, y, foot, h, name):
    Portal(K, name, c, n, y, foot=foot).arch(.5, .12, 13, .1).done("the gate's front: an arch of dressed stone and nothing more, for no picture of the old one is known")


def elmo(K, c, n, y, foot, h, name):
    g = Portal(K, name, c, n, y, foot=foot, stone=CREAM, arms=CREAM).arch(.62, .1, 15, .0).block(0, .34, 3.95, 4.95, .34, tw=1.15).block(0, .62, 4.95, 5.1, .5); g.relief([(-.5, 0), (.5, 0), (.34, .5), (-.34, .5)], 0, 5.1, .5, .05, .3)
    for d, a, b in ((1.0, .0, .1), (.6, .1, .18), (.26, .18, .25)): g.relief([(u * (1.5 if d > .3 else 1), .5 + (v - .5) * (.9 if d > .3 else 1)) for u, v in DISC], 0, 6.35 - d / 2, d, a, b)
    g.strip([(-.95, 6.5), (-.5, 6.92), (0, 7.05), (.5, 6.92), (.95, 6.5)], [(-.95, 6.62), (-.5, 7.06), (0, 7.2), (.5, 7.06), (.95, 6.62)], 0, .2)
    for x, q in ((-1.15, [(CROSS, 0, .3, .4)]), (0, [(CROSS, -.17, .55, .26), (LION, .17, .55, .26), (LION, -.15, .2, .26), (CROSS, .15, .2, .26)]), (1.15, [(CROSS, 0, .3, .4)])): g.arms(x, 7.85, .95, 0, q)
    g.block(-2.7, .8, 3.0, 3.35, .05).done("the PORTA DEL SOCCORSO: a bare low arch in the old star's wall, its key a crowned console, over it an EYE cut in the stone, the gate that watches, and the arms of the Order and two of its men")


def jesus(K, c, n, y, foot, h, name):
    g = Portal(K, name, c, n, y, foot=foot, stone=WHITE, tablet=GOLD, edge=GOLD).pier(1.92, .62, 0, 2.5, .4, course=.5).arch(.16, .08, 1, 0, jambs=False)
    g.block(0, 3.0, 4.75, 5.0, .34, role="edge").sides(1.25, .34, 5.0, 7.5, .26, role="edge").block(0, 2.9, 7.5, 7.72, .34, role="edge").gable(-1.5, 1.5, 7.72, .62, .3, field="tablet", role="edge").tablet(0, 6.45, 1.9, .95, .05, rows=3, edge="edge", frame=.08).tablet(0, 5.1, 1.9, 1.15, .05, rows=6, edge="edge", frame=.08)
    g.block(0, 5.2, 8.75, 8.95, .42).done("the inner gate: two short piers of coral stone, a bare arch, and over it in a frame of yellow stone the two slabs that tell the fort's founding on 11 April 1593 (the lines are drawn as strokes)")


def manoel(K, c, n, y, foot, h, name):
    g = Portal(K, name, c, n, y, foot=foot, stone=CREAM, tablet=WHITE, arms=CREAM)
    g.arch(.5, .16, 9, 0).pier(4.35, 1.15, 0, 4.9, .5, course=.55).column(3.0, 0, 7.0, .46, .62, bands=6, ped=.7).courses(2.15, 2.5, 0, 6.9, .3, .55).arch(1.1, .34, 11, .18, top=7.0, wide=2.15, jambs=False, y=2.3, w=3.3, h=4.1)
    g.relief(OVAL, 0, 4.72, 1.45, .0, .26, "tablet", wide=1.25).sides(.75, .3, 4.35, 4.75, .34); [g.block(0, .78 - .04 * abs(k - 3), 4.98 + .14 * k, 5.02 + .14 * k, .28, role="ink") for k in range(7)]
    g.mask(0, 6.25, .7, .4).entablature(-2.5, 2.5, 7.0, 1.5, .5, breaks=((3.0, 1.35),)); [g.relief(DISC, i * 1.15, 7.45, .58, .4, .52).relief(CROSS, i * 1.15, 7.53, .42, .5, .6) for i in (-1, 1)]
    g.gable(-3.6, 3.6, 8.5, 1.35, .7, arc=True, gap=3.1, t=.3); [g.scroll(i * 1.2, 8.98, .48, .1, .55, -i).scroll(i * 4.35, 5.1, .3, .05, .3, i) for i in (-1, 1)]; g.sides(4.35, 1.1, 4.9, 5.05, .6)
    g.done("the GATE OF 1726 by Mondion: banded columns, a great arch of radiating stones with the oval slab of the founding in it, a lion's mask for a key, a cornice broken over the columns and an open pediment that rolls up in two scrolls")


def montjuic(K, c, n, y, foot, h, name):
    g = Portal(K, name, c, n, y, foot=foot, stone=ROSE, field=["#c58a74", "#b57a64", "#d29c87", "#98604c"], arms=["#c9a08b", "#b98f7a", "#d8b3a0", "#9b7562"])
    g.courses(3.35, 4.3, 0, 8.0, .6, .62).column(2.6, 0, 8.0, .5, .75, ped=.9).arch(.5, .26, 11, .12).block(0, 4.1, 4.75, 4.95, .4).sides(1.95, .22, 4.95, 7.9, .22).block(0, 3.7, 4.95, 7.9, .08, role="field")
    g.arms(0, 5.3, 1.5, .1, SPAIN + [(DISC, 0, .44, .14)], shape=OVAL).entablature(-4.3, 4.3, 8.0, 1.45, .75, triglyphs=9).gable(-4.55, 4.55, 9.45, 1.75, .8, field="field", t=.3).block(0, .8, 11.4, 12.0, .7).block(0, 1.0, 12.0, 12.2, .8)
    g.sides(1.35, .16, 4.05, 5.0, .05, .28, role="shadow").done("the front of 1762-65 in red stone of the hill: blocks at the sides, two Tuscan columns, a Doric frieze, a pediment, and between them the arms of Charles III")


def petersberg(K, c, n, y, foot, h, name):
    S = ["#c9a983", "#ba9a74", "#d8ba96", "#9c7f5c"]; g = Portal(K, name, c, n, y, foot=foot, stone=S, arms=["#dcc4a2", "#ccb491", "#e8d3b4", "#b09874"], letters=dict(color="#4d5557", accent="#3f4648", pat="plain"))
    g.pier(2.35, .85, 0, 5.3, .62, course=.5).pier(5.2, .95, 0, 5.3, .5, course=.5).courses(2.9, 4.6, 0, 5.3, .22, .5).niche(3.78, 2.3, .95, 1.9, .22).arch(.9, .34, 11, .1, top=5.3, wide=1.85).entablature(-5.75, 5.75, 5.3, 1.0, .5, breaks=((2.35, 1.0), (5.2, 1.1)))
    g.mask(0, 4.25, .95, .4); [g.mask(i * x, v, .5, z) for i in (-1, 1) for x, v, z in ((2.35, 5.35, .68), (5.2, 5.35, .55), (3.78, 4.3, .24), (3.78, 1.35, .24))]
    g.gable(-6.0, 6.0, 6.3, 1.75, .55, gap=5.2).pier(2.35, .7, 6.3, 9.6, .45, course=.45).block(0, 4.2, 6.3, 9.6, .22).courses(.15, 2.0, 8.3, 9.6, .28, .4, down=False)
    for i in (-1, 1): g.strip([(i * (2.7 + 1.5 * (k / 8) ** 2.2), 9.3 - 2.4 * k / 8) for k in range(9)], [(i * 2.6, 9.3 - 2.4 * k / 8) for k in range(9)], 0, .3).top("ball", i * 5.55, 6.75, .95, .3).top("ball", i * 2.95, 9.95, .6, .2)
    g.arms(0, 6.55, 1.45, .22, [(DISC, -.17, .6, .26), (LION, .17, .58, .3), (LION, -.15, .2, .28), (DISC, .15, .22, .26)], beasts=(LION, 1.1), crown=False); [g.top("flame", .34 * k, 8.02, .42, .35, "arms") for k in (-2, -1, 0, 1, 2)]
    g.letters("CITADELLE", .27, 8.75, .3, 1.55, -1.12).letters("PETERSBERG", .25, 8.75, .3, 1.55, 1.12).mask(0, 8.5, .62, .3).entablature(-2.8, 2.8, 9.6, .5, .45).gable(-2.95, 2.95, 10.1, .95, .5, arc=True).mask(0, 10.1, .55, .35)
    g.done("the PETER'S GATE of 1666-68 by Antonio Petrini: piers in blocks, lions' masks in every key, a pediment broken open for the upper storey with the arms of Johann Philipp von Schoenborn held by two lions, CITADELLE PETERSBERG over them, a round gable on top")


def rosenberg(K, c, n, y, foot, h, name):
    S = ["#c8ae8c", "#b89e7c", "#d8c09f", "#9a8263"]; g = Portal(K, name, c, n, y, foot=foot, stone=S, arms=["#cdb597", "#bda587", "#dcc6a9", "#9f886b"])
    g.pier(2.4, .9, 0, 5.1, .6, course=.52).courses(2.85, 3.6, 0, 5.1, .4, .52).arch(.9, .36, 11, .12, top=5.1, wide=1.9).entablature(-3.5, 3.5, 5.1, 1.5, .5, breaks=((2.9, 1.2),)).mask(0, 4.35, .8, .45)
    g.letters("PHIL VALENT", .3, 5.62, .48, x=-1.35, width=1.9).letters("EPISC BAMB", .3, 5.62, .48, x=1.35, width=1.9).block(0, 7.2, 6.6, 7.1, .5); [g.scroll(i * 3.1, 6.95, .36, .3, .42, i) for i in (-1, 1)]
    g.gable(-3.9, 3.9, 7.1, 2.05, .6, t=.3).arms(0, 6.75, 1.5, .34, [(LION, -.17, .55, .3), (CROSS, .17, .58, .26), (WALKING, -.13, .24, .22), (CROSS, .15, .22, .24)], beasts=(WALKING, .9), apart=1.2)
    [g.relief(WALKING, i * 2.75, 8.0, 1.15, .1, .62, flip=i > 0).top("obelisk", i * 3.0, 10.3, 1.75, .35) for i in (-1, 1)]; g.block(0, 6.8, 8.6, 10.1, .12).block(0, 7.1, 10.1, 10.3, .6).block(0, 1.3, 10.3, 11.2, .6).top("flame", 0, 11.2, 1.1, .35)
    a = Portal(K, f"{name} footway", (c[0] - 5.3 * n[1], c[1] + 5.3 * n[0]), n, y, 1.3, 2.7, foot, stone=S, leaf=dict(pattern="timber/boards", palette="oak")); a.arch(.42, .3, 7, .14).block(0, 1.3, 0, 2.05, .06, role="leaf").relief([(.65 * 2 * u, v) for u, v in DISC], 0, 1.4, 1.3, 0, .06, "leaf").mask(0, 2.75, .55, .3).block(0, 1.5, 3.4, 3.6, .5).top("ball", 0, 3.6, .9, .3); [a.scroll(i * .85, 3.85, .28, .1, .2, i) for i in (-1, 1)]; a.done("the gate for those on foot beside it, shut")
    b = Portal(K, f"{name} eye", (c[0] + 5.4 * n[1], c[1] - 5.4 * n[0]), n, y, foot=0, stone=S); b.relief(DISC, 0, 1.7, .8, 0, .05, "shadow").strip([(.4 * u, 2.1 + .4 * v) for u, v in RING], [(.72 * u, 2.1 + .72 * v) for u, v in RING], 0, .3).sides(.95, .5, 1.95, 2.25, .36).block(0, .3, 1.15, 1.5, .36).block(0, .3, 2.7, 3.05, .36).mask(0, 3.0, .5, .25); [b.scroll(i * .6, 3.3, .28, .1, .2, i) for i in (-1, 1)]; b.done("the eye beside the gate, a gun port in a ring of stone")
    g.done("the GATE OF 1662 by Antonio Petrini: piers and arch in rough and smooth blocks, the name of the bishop Philipp Valentin Voit von Rieneck on the frieze, his arms between two lions in the gable, lions lying on its slopes, obelisks on top")


def komarno(K, c, n, y, foot, h, name):
    g = Portal(K, name, c, n, y, foot=foot, stone=WHITE, tablet=["#cfa091", "#bf9081", "#dcb2a4", "#a5786a"], door=dict(color="#4a3530", accent="#3d2b27", pat="plain"), roof=dict(pattern="roofs/sheet metal", palette="lead"))
    g.pier(2.3, .95, 0, 5.9, .55, course=.62).column(5.1, 0, 5.9, .55, .35, bands=5).courses(2.8, 4.45, 0, 5.9, .2, .62).arch(.85, .3, 11, .06, top=4.75, wide=1.82).tablet(0, 4.85, 3.5, .95, .1, rows=4).entablature(-5.75, 5.75, 5.9, .6, .4, breaks=((2.3, 1.1), (5.1, 1.3)))
    g.block(0, 11.5, 6.5, 7.7, .35).sides(2.3, 1.1, 6.5, 7.7, .65).sides(5.1, 1.3, 6.5, 7.7, .8).block(0, 12.0, 7.7, 7.95, .6).sides(2.3, 1.4, 7.7, 7.97, .9).sides(5.1, 1.6, 7.7, 7.97, 1.05); [g.top("obelisk", i * 2.3, 7.95, .95, .45).top("ball", i * 5.1, 7.95, 1.15, .5) for i in (-1, 1)]
    for i in (-1, 1): g.block(i * .6, .32, 6.55, 7.0, .55).block(i * .6, .32, 7.0, 7.45, .95)
    M = g.of("stone"); M.lathe([(1.1, 7.45), (1.35, 7.75), (1.35, 7.95), (1.2, 8.0), (1.2, 10.3), (1.45, 10.35), (1.45, 10.55)], 6, 0, .35); g.of("roof").lathe([(1.5, 10.55), (.5, 11.0), (.14, 11.7), (.06, 12.6)], 6, 0, .35); [g.block(u, .42, 9.1, 9.55, .03, z, role="shadow") for u, z in ((0, 1.38),)]; g.relief(TWO_HEADED, 0, 12.5, 1.0, .3, .4, "roof")
    g.block(3.65, .95, 0, 2.1, .25, role="door").sides(3.65, 1.3, 2.1, 2.32, .32).block(-3.65, .95, .3, 2.1, .23).done("the LEOPOLD GATE of 1673, the New Fortress's: half columns and piers of white stone in blocks, the slab that tells its building in reddish marble (its lines drawn as strokes), a watch box on corbels over the arch with the double eagle on its roof, obelisks and balls")


def pamplona(K, c, n, y, foot, h, name):
    B = ["#a98468", "#99755a", "#ba967a", "#7d5d45"]; g = Portal(K, name, c, n, y, foot=foot, stone=B, arms=["#b9a68a", "#a9967a", "#c8b79c", "#8c7b62"], tablet=WHITE, edge=WHITE)
    g.pier(2.35, .6, 0, 5.0, .32, base=.4, cap=.25).arch(.42, .14, 13, .05).sides(1.95, .3, 3.9, 4.7, .5).entablature(-2.9, 2.9, 5.0, .75, .38)
    g.tablet(0, 6.0, 2.1, 1.0, .05, rows=5, edge="edge", frame=.16).relief([(-.5, 0), (.5, 0), (.36, .22), (.2, .26), (.12, .42), (-.12, .42), (-.2, .26), (-.36, .22)], 0, 7.16, 2.3, .05, .22, "edge").block(0, 9.0, 7.95 if h > 8.5 else 7.75, 8.15 if h > 8.5 else 7.95, .22)
    [g.block(x, .8, 8.3, 9.25, .06).relief(SHIELD, x, 8.4, .75, .06, .18, "arms").relief(P, x, 8.6, .4, .18, .24, "arms") for x, P in ((-2.3, CROSS), (0, CASTLE), (2.3, LION))]
    g.done("the MAIN GATE of 1571 to the town: a plain frame of brown stone, the slots of the bridge's beams, a white slab with Vespasiano Gonzaga's inscription (drawn as strokes), three small coats of arms; over it the guard's arcaded lantern")
    q = lambda u, d: (c[0] + n[1] * u - n[0] * d, c[1] - n[0] * u - n[1] * d); K.block("gate lantern", [q(-4.2, .6), q(4.2, .6), q(4.2, 7.2), q(-4.2, 7.2)], 4.0, "blank", 24, y=y + 5.1 + max(1.5, h - 4.24), foot=.4, role="stone", over=.6, win=[row(.9, 1.45, 2.2, ROUND, every=1.95, end=.5, glass=False)], fit=dict(doors=False, stacks=0))


def socorro(K, c, n, y, foot, h, name):
    g = Portal(K, name, c, n, y, foot=foot, stone=["#c2b08a", "#b2a07b", "#d1c09b", "#968562"], tablet=["#e4dfd3", "#d5cfc2", "#eeeadf", "#bab4a5"], arms=["#e4dfd3", "#d5cfc2", "#eeeadf", "#bab4a5"])
    g.pier(2.3, .75, 0, 5.7, .5, course=.72, cap=.3).arch(.35, .16, 13, 0).tablet(0, 4.45, 3.2, .85, .06, rows=3).entablature(-2.75, 2.75, 5.7, .8, .5, breaks=((2.3, .95),)).sides(2.3, .8, 6.5, 7.0, .6)
    g.relief([(-.8, 0), (.8, 0), (.62, .18), (.5, .5), (.56, .78), (.34, .86), (0, 1), (-.34, .86), (-.56, .78), (-.5, .5), (-.62, .18)], 0, 6.5, 2.1, .05, .2, "arms").arms(0, 6.75, 1.05, .2, SPAIN).done("the PUERTA DEL SOCORRO to the open country: piers, a white slab with an inscription (drawn as strokes) and the king's arms in a scrolled gable of white stone")


def lippe(K, c, n, y, foot, h, name):
    g = Portal(K, name, c, n, y, foot=foot, stone=["#d3c49c", "#c3b38b", "#e1d4b0", "#a79870"], tablet=["#a9abab", "#9b9d9d", "#b8baba", "#828484"], arms=["#a89a7c", "#988a6d", "#b7aa8d", "#7b6f56"])
    g.pier(2.2, .7, 0, 5.3, .5, course=.55).pier(3.2, .75, 0, 5.3, .7, course=.55).arch(.5, .2, 13, .06).arms(0, 4.1, .8, .2, [], shape=OVAL); [g.strip([(i * .5, 4.75), (i * .9, 4.35), (i * 1.35, 4.5), (i * 1.7, 4.15)], [(i * .5, 4.95), (i * .95, 4.6), (i * 1.4, 4.75), (i * 1.8, 4.35)], .1, .35, "arms") for i in (-1, 1)]
    g.entablature(-3.55, 3.55, 5.3, .8, .55, breaks=((2.7, 1.8),)).tablet(0, 6.3, 3.0, 1.15, .1, rows=5).pier(2.7, 1.25, 6.1, 8.0, .5, cap=.35).block(0, 4.4, 7.65, 7.9, .4); g.gable(-2.1, 2.1, 7.9, .7, .35, arc=True)
    g.arms(0, 8.5, 1.35, .2, QUINAS, shape=OVAL); [g.relief(EAGLE, i * .95, 8.3, 1.5, .1, .3, "arms", flip=i > 0).top("urn", i * 2.7, 8.0, 1.5, .3, "arms").relief(DISC, i * 2.7 + i * .45, 8.25, .9, .15, .3, "arms") for i in (-1, 1)]
    g.done("the SECOND GATE, over the ditch: paired piers in blocks, a grey slab with King Joseph's long inscription (its lines drawn as strokes), the arms of Portugal in a trophy of flags and plumes, two suits of arms with their shields on the piers")


def almeida(K, c, n, y, foot, h, name):
    G = ["#b7ab90", "#a79b80", "#c6bba1", "#8c8068"]; g = Portal(K, name, c, n, y, foot=foot, stone=G, arms=["#c3bba6", "#b3ab96", "#d1cab7", "#989079"])
    g.column(2.7, 0, 7.1, .42, .6, bands=4, ped=1.9).column(4.75, 0, 7.1, .42, .6, bands=4, ped=1.9).courses(3.1, 4.3, 0, 7.1, .28, .45).arch(.6, .2, 9, .05).sides(1.75, .3, 4.1, 7.0, .2)
    g.arms(0, 4.85, 1.45, .05, QUINAS, shape=OVAL).entablature(-5.3, 5.3, 7.1, .95, .6, breaks=((2.7, 1.2), (4.75, 1.2))).gable(-5.5, 5.5, 8.05, 1.35, .75, arc=True, gap=1.6, t=.35)
    g.of("stone").lathe([(1.0, 8.0), (1.0, 8.9), (.7, 9.6), (.7, 11.2), (.85, 11.25), (.85, 11.4), (.72, 11.5), (.5, 11.85), (.1, 12.05), (.14, 12.25), (.02, 12.4)], 12, 0, .1); g.block(0, .2, 10.2, 10.8, .05, .76, role="shadow")
    g.done("the GATE OF SAO FRANCISCO: coupled Tuscan columns banded with rough stones on tall pedestals, the royal arms in an oval over the arch, a round gable and the sentry box that stands in its middle")


def kannur(K, c, n, y, foot, h, name):
    W = dict(pattern="timber/boards", palette=["#8a5136", "#7a452d", "#9a6044", "#5f3422"]); g = Portal(K, name, c, n, y, foot=foot, stone=["#8a5f4c", "#7a5241", "#9a6f5b", "#5f3f31"], wood=W, paint=["#8f8a9c", "#827d8f", "#9d98aa", "#6b6678"], letters=dict(color="#cfc3a6", accent="#b8ac90", pat="plain"))
    g.sides(1.75, .34, 0, 3.45, .34, role="wood").block(0, 4.5, 3.45, 3.95, .42, role="wood").sides(2.08, .3, 0, 3.45, .1, role="paint").block(0, 5.2, 3.95, 4.1, .12, role="paint").letters("FORT SAINT ANGELO", .26, 3.58, .43)
    [g.relief([(-.42 + k * .018, 0), (.42 + k * .018, 0), (.45 + k * .035, 1.9), (-.45 + k * .035, 1.9)], k * .345, 4.1, .36, 0, .14) for k in range(-7, 8)]
    g.done("the gate: no portal, a frame of painted timber with the fort's name on its beam under a flat arch of laterite")


def mazagao(K, c, n, y, foot, h, name):
    S = ["#b9a07c", "#a9906d", "#c8b08d", "#8d7657"]; Portal(K, name, c, n, y, foot=foot, stone=S).arch(.45, .1, 17, 0).done("the land gate, a double arch: the way in and a walled one beside it, of rough dressed stone without arms; the old front was blown up in 1769 and how it looked is not known")
    g = Portal(K, f"{name} twin", (c[0] + 4.7 * n[1], c[1] - 4.7 * n[0]), n, y, foot=foot, stone=S); g.arch(.45, .1, 17, 0).block(0, 3.1, 0, 2.45, .03, role="fill").relief(DISC, 0, .9, 3.1, 0, .03, "fill"); g.stuff["fill"] = dict(pattern="stone/castle rubble", palette=["#a98a66", "#99795a", "#b99a76", "#7d6145"]); g.done()


def spandau(K, c, n, y, foot, h, name):
    R, S = ["#a4523d", "#934632", "#b4614b", "#783527"], ["#cbb58b", "#bba57b", "#dac69f", "#9f8a62"]; L = lambda k: dict(color=k, accent=k, pat="plain")
    g = Portal(K, name, c, n, y, foot=foot, stone=S, brick=dict(pattern="stone/brick", palette=R), arms=L("#3d4a44"), gold=L("#b9933f"), field=L("#a8432f"), leafgreen=L("#4f7f63"), glass=L("#8fa3ad"), frames=L("#e6e3da"))
    [g.courses(1.9 if v < 2.2 else 6.75, 7.1, v, v + .55, .2, .55, down=v == 0) for v in (0, .6, 1.2, 1.8)]; g.arch(1.0, .3, 15, .1); g.sides(4.5, 5.0, 2.4, 7.0, .1, role="brick").block(0, 4.2, 5.0, 7.0, .1, role="brick")
    g.relief(EAGLE, 0, 4.15, .8, .3, .4, "arms"); [g.sides(4.3, 1.1 - .2 * k, 3.5 + .1 * k, 4.3 - .1 * k, .16 - .05 * k + .05, role="stone" if not k else "shadow") for k in (0, 1)]
    [g.block(-6.9 + .46 * k, .24, 7.0, 7.45, .32) for k in range(31)]; g.block(0, 14.3, 7.45, 7.65, .42).block(0, 14.2, 7.65, 10.9, .12, role="brick").block(0, 14.5, 10.9, 11.25, .4)
    for x in (-5.4, -2.7, 0, 2.7, 5.4):
        b = 7.75 if not x else 8.35; g.block(x, 1.3, b, 10.3, .03, .12, role="glass").block(x, 1.5, 10.3, 10.42, .12, .1).block(x, 1.5, b - .1, b, .2, .1); [g.block(x + u, .09, b, 10.3, .06, .12, role="frames") for u in (-.6, 0, .6)]; [g.block(x, 1.25, v, v + .06, .06, .12, role="frames") for v in (b + .65, b + 1.3)]
    g.block(0, 2.2, 7.5, 7.68, 1.0); [g.block(-1.05 + .15 * k, .035, 7.68, 8.6, .035, .95, role="ink") for k in range(15)]; g.block(0, 2.2, 8.6, 8.66, .07, .93, role="ink"); g.sides(1.07, .05, 8.6, 8.66, 1.0, role="ink").sides(.7, .2, 7.1, 7.5, .7)
    g.gable(-3.9, 3.9, 11.25, 2.0, .6, arc=True, field="field", t=.4).arms(0, 11.35, 1.0, .36, [(EAGLE, 0, .2, .6)], wreath=False, beasts=(EAGLE, 1.2), apart=1.15)
    [g.relief(LEAF, i * (1.9 + .45 * k), 11.35, .95 - .22 * k, .34, .44, "leafgreen", flip=i > 0) for i in (-1, 1) for k in range(3)]; g.stuff["arms charges"] = L("#c8b27a"); g.done("the GATEHOUSE FRONT of 1839 in dark red brick: a fan of brick and yellow stone round the arch with the eagle in it, gun slits, a corbelled cornice, five windows and a balcony; the round gable with the arms of Brandenburg and its trophies is older")


def naarden(K, c, n, y, foot, h, name):
    B, S = dict(pattern="stone/brick", palette=["#8a6654", "#7b5948", "#9a7563", "#62463a"]), ["#c2b694", "#b2a684", "#d0c5a5", "#968a69"]; g = Portal(K, name, c, n, y, foot=foot, stone=S, brick=B)
    g.arch(.55, .25, 15, .1).sides(4.3, 2.8, -foot, 3.4, 1.1, role="brick").sides(4.3, 3.0, 3.4, 3.6, 1.2).sides(4.9, 1.6, 3.6, 4.7, .9, role="brick").sides(4.9, 1.8, 4.7, 4.9, 1.0).block(0, 5.8, 4.7, 7.5, .1, role="brick"); [g.block(-2.1 + .6 * k, .34, 5.2, 6.4, .14, .08, role="brick") for k in range(8)]
    g.block(0, 6.2, 6.6, 6.8, .3).block(0, 6.0, 7.5, 7.7, .25); [g.block(-2.7 + .9 * k, .5, 7.7, 8.2, .3, role="brick").block(-2.7 + .9 * k, .6, 8.2, 8.3, .36) for k in range(7)]; g.done("the UTRECHT GATE of 1877 from the field: a low battlemented front of brick between stepped piers")
    d = 13.84; a = Portal(K, f"{name} to the town", (c[0] - n[0] * d, c[1] - n[1] * d), (-n[0], -n[1]), y, stone=S, brick=B, arms=["#c8b280", "#b8a270", "#d6c292", "#9c8858"], shut=dict(color="#2c3136", accent="#23272b", pat="plain"))
    a.arch(.75, .45, 13, .1).sides(4.4, 3.4, 0, 1.3, .8).sides(4.4, 3.2, 1.3, 8.2, .6, role="brick").sides(4.4, 3.5, 1.3, 1.5, .85).sides(4.4, 1.1, 3.0, 5.2, .08, .6, role="shut").sides(4.4, 1.5, 5.2, 5.45, .2, .55).block(0, 5.6, 4.9, 8.6, .2, role="brick"); [a.relief(DISC, i * 4.4, 6.0, .8, .6, .72) for i in (-1, 1)]
    a.strip([(-2.6, 2.4), (-2.3, 3.9), (-1.3, 5.0), (0, 5.55), (1.3, 5.0), (2.3, 3.9), (2.6, 2.4)], [(-2.9, 2.4), (-2.6, 4.1), (-1.45, 5.3), (0, 5.9), (1.45, 5.3), (2.6, 4.1), (2.9, 2.4)], .1, .6)
    a.relief(LION, 0, 6.0, 1.5, .2, .5, "arms").strip(*[[(-q, 6.0), (-q, 7.3), (-q * .7, 7.3 + q * .7), (0, 7.3 + q), (q * .7, 7.3 + q * .7), (q, 7.3), (q, 6.0)] for q in (.75, .92)], .2, .4).block(0, 2.4, 8.6, 9.0, .5, role="brick").block(0, 2.7, 9.0, 9.2, .6); [a.block(i * 1.9, .05, 6.3, 7.5, .05, .2, role="ink").block(i * 1.5, .3, 7.3, 7.36, .05, .2, role="ink") for i in (-1, 1)]
    for i in (-1, 1):
        for x in (2.95, 5.85): a.of("stone").lathe([(.1, 5.9), (.5, 6.5), (.56, 6.7)], 10, i * x, .55); a.of("brick").lathe([(.5, 6.7), (.5, 9.2)], 10, i * x, .55); a.of("stone").lathe([(.5, 9.2), (.66, 9.3), (.66, 9.5), (.3, 9.8), (.1, 10.0), (.1, 10.15), (.26, 10.3), (.3, 10.45), (.2, 10.62), (.02, 10.7)], 10, i * x, .55)
        [a.block(i * (3.75 + .65 * k), .42, 8.2, 8.9, .6, role="brick").block(i * (3.75 + .65 * k), .5, 8.9, 9.0, .66) for k in range(3)]
    a.done("the gate's rich side to the town: four small turrets, a hood of pale stone, the Dutch lion with his sword in a niche over the arch")


def colmar(K, c, n, y, foot, h, name):
    g = Portal(K, name, c, n, y, foot=foot, stone=ROSE, field=GOLD, tablet=WHITE).courses(2.1, 3.0, 0, 8.6, .35, .55).courses(4.9, 6.6, 0, 8.6, .35, .55).arch(.55, .25, 11, .1).sides(3.95, 1.9, 0, 8.6, .2)
    g.sides(3.95, 1.15, 2.1, 7.2, .1, .18, role="field"); [g.relief(DISC, i * 3.95, v, 1.15, .18, .28, "field") for i in (-1, 1) for v in (1.55, 6.6)]; g.sides(3.95, 1.5, 1.1, 1.35, .45)
    g.block(0, 3.6, 4.9, 8.4, .12).tablet(0, 5.5, 2.5, 2.4, .12).entablature(-6.6, 6.6, 8.6, 1.3, .45, triglyphs=7).gable(-3.6, 3.6, 9.9, 1.5, .5, t=.3).sides(5.3, 2.4, 9.9, 10.6, .4)
    g.done("the COLMAR GATE of 1700 in pink sandstone: broad piers in courses, two tall rounded panels, an empty white slab, a Doric frieze and a pediment")


def belfort(K, c, n, y, foot, h, name):
    g = Portal(K, name, c, n, y, foot=foot, stone=ROSE, field=GOLD, arms=GOLD).courses(5.2, 6.6, 0, 8.8, .4, .5).column(2.95, 0, 8.6, .42, .62, bands=7, ped=2.0).column(4.45, 0, 8.6, .42, .62, bands=7, ped=2.0).courses(2.05, 2.45, 0, 8.6, .25, .5).block(0, 4.1, 4.05, 8.6, .1)
    g.arch(.5, .25, 11, .14, y=4.0, h=4.2, jambs=False).relief([(u, .5 + abs(v - .5)) for u, v in DISC[:5] + DISC[12:]], 0, 5.1, 3.1, .1, .16, "field").arch(.4, .2, 9, .05).arms(0, 6.75, .8, .16, [(DISC, 0, .3, .5)], shape=OVAL)
    g.entablature(-6.6, 6.6, 8.8, 1.1, .6, breaks=((3.7, 2.7),)).gable(-5.1, 5.1, 9.9, 1.75, .75, field="field", t=.32).block(0, 10.6, 9.9, 11.6, .12); g.done("the BELFORT GATE of 1700 in pink sandstone: coupled columns in bands on a battered foot, a high blind arch with the king's arms, a pediment of yellow stone")


def paired(K, c, n, y, foot, h, name):
    Portal(K, name, c, n, y, foot=foot, stone=ROSE).courses(2.1, 3.4, 0, 6.6, .3, .55).arch(.55, .25, 11, .1).entablature(-3.5, 3.5, 6.6, 1.1, .4).done()


RING = [(DISC[k % 16][0] * 2, DISC[k % 16][1] * 2 - 1) for k in range(17)]
LEAF = [(-.1, 0), (.1, 0), (.34, .3), (.3, .6), (.16, .8), (0, 1), (-.16, .8), (-.3, .6), (-.34, .3)]
GATES = {"st-elmo": [elmo], "fort-jesus": [jesus], "fort-manoel": [manoel], "montjuic-castle": [montjuic], "petersberg": [petersberg], "rosenberg": [rosenberg], "komarno": [komarno], "pamplona-citadel": [pamplona, socorro], "fort-la-lippe": [lippe], "almeida": [almeida],
         "fort-st-angelo-kannur": [kannur], "mazagao": [mazagao], "spandau-citadel": [spandau], "naarden": [naarden, plain], "neuf-brisach": [colmar, belfort, paired, paired]}
