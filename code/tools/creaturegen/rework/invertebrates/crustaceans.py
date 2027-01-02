# crustaceans.py (2027-01-01): more CRUSTACEANS on ../insects/insectlib.py (body 1 long, x forward, y up, z left): king crab and coconut
# crab, the mantis shrimp, krill, the tadpole shrimp and the brine shrimp; the giant isopod, a look of the woodlouse.
#   python3 rework/invertebrates/crustaceans.py [names]
from ivlib import *
from insectlib import *                                                # noqa: E402,F403
TAIL = f" Written by {BY} on insects/insectlib.py."
SWIM = {"fly": {"alt": [.3, 2.0], "speed": [.05, .25], "hz": .8}}


def pincers(b, shoulder, elbow, wrist, tip, r, color, tipcolor, size=1.0, right=1.0, drop=.25, id="claw", spines=None):
    """a pair of claws, each on a bone of its own that stirs: upper arm, forearm, and a hand with a fixed and a moving finger; `right`: the
    right one that much larger"""
    for side, f in (("L", size), ("R", size * right)):
        m = (lambda p: p) if side == "L" else mz; bn = f"{id}{side}"; b.bone(bn, "body", m(shoulder), anim={"axis": "y", "deg": 4, "speed": .4, "phase": 0 if side == "L" else 1.2})
        S, E, W, T = (m(p) for p in (shoulder, elbow, wrist, tip)); d = nrm(sub(T, W)); n = norm(sub(T, W)) * f; up = [0, 1, 0]; inward = nrm(cross(up, d)); inward = inward if inward[2] * (1 if side == "L" else -1) < 0 else mul(inward, -1); rr = r * f
        b.tube(f"{bn}Arm", [S + [r * .7], lerp(S, E, .5) + [r * .9], E + [r * .9]], color, k=r * .3, bone=bn); b.tube(f"{bn}Fore", [E + [r * .8], lerp(E, W, .6) + [r * 1.05], W + [r * .8]], color, k=r * .3, bone=bn)
        C = add(W, d, n * .32); b.ell(f"{bn}Hand", C, [n * .4, rr * 1.5, rr * 1.15], color, rot=[0, math.degrees(math.atan2(-d[2], d[0])), 0], k=r * .3, bone=bn)
        for nm, s, w in (("Fixed", -1, .75), ("Moving", 1, .85)):
            a = add(add(C, d, n * .2), inward, -s * rr * .25); a = add(a, up, s * rr * .45); mid = add(add(C, d, n * .55), up, s * rr * 1.05); end = add(add(C, d, n * .86), up, s * rr * .18)
            q = b.horn(f"{bn}{nm}", [a + [rr * w], lerp(a, mid, .6) + [rr * w * .85], mid + [rr * w * .6], lerp(mid, end, .6) + [rr * w * .34], end + [0]], color, bone=bn, sides=8, wet=.5); q["tip"], q["tipAt"] = tipcolor, .6
            for j in range(3): p = lerp(lerp(a, mid, .7), end, .1 + .28 * j); b.horn(f"{bn}{nm}T{j}", [add(p, up, -s * rr * .15) + [rr * .2], add(p, up, -s * rr * .5) + [0]], tipcolor, bone=bn, sides=5)
        if spines: [b.horn(f"{bn}Spine{j}", [p + [r * .25], add(p, nrm([.3, 1, (.6 if side == "L" else -.6)]), r * 1.1) + [0]], spines, bone=bn, sides=5) for j, p in enumerate([add(lerp(S, E, t), up, r * .6) for t in (.4, .8)] + [add(lerp(E, W, t), up, r * .7) for t in (.3, .7)] + [add(C, up, rr * 1.3), add(add(C, d, n * .2), up, rr * 1.1)])]


@sp("sea/king-crab", "sea/crab", bed=["north", "japan", "northamerica"])
def king_crab():
    b = Bug("king-crab", .2, {"shell": "#a83a2a", "under": "#e0c8a8", "spine": "#7a2018", "leg": "#b0402c", "tip": "#3a1610", "eye": "#15100c", "feeler": "#c86a4a", "pale": "#d8886a"}, f"THE RED KING CRAB {DAY}, Paralithodes camtschaticus, of the Bering Sea, the shell 20 cm and the LEGS A METRE AND A HALF FROM TIP TO TIP, 8 kg: brick red, pear-shaped and SPIKED ALL OVER, legs and all; only THREE PAIRS of walking legs show, for it is a hermit crab that gave up its house, "
            "and its tail is folded crookedly beneath; the right claw is the larger. The young wander over the sea floor in heaps of thousands. Coats: red; the blue king crab." + TAIL, coats=[{"name": "red"}, {"name": "red"}, {"name": "blue", "shell": "#4a5a7a", "leg": "#5a5a72", "spine": "#2e3a54", "pale": "#a87a62"}], legLen=2.2, tris=(13000, 3000), dir="sea", cell=1 / 90)
    y = .62; b.trunk(body=[.0, y], head=[.4, y], r=.2, head_yaw=0); b.head_at, b.head_r = [.5, y, 0], .25
    b.ell("shell", [-.08, y, 0], [.46, .2, .47], "@shell", k=.06); b.ell("front", [.28, y + .02, 0], [.26, .17, .26], "@shell", k=.08); b.ell("belly", [-.06, y - .1, 0], [.44, .14, .42], "@under", k=.05); b.ell("tail", [-.36, y - .14, -.03], [.2, .1, .24], "@shell", k=.04)
    for i, (x, z, w) in enumerate(((.1, .0, .15), (-.2, .0, .2), (-.12, .28, .17))): b.ell(f"boss{i}", [x, y + .15, z], [w, .07, w], "@shell", k=.05, mirror=z > 0)
    b.horn("rostrum", [[.48, y + .07, 0, .05], [.6, y + .11, 0, .035], [.68, y + .17, 0, 0]], "@spine", bone="head"); b.tube("stalk", [[.48, y + .0, .08, .03], [.56, y + .02, .11, .028]], "@shell", bone="head", mirror=True); b.eye([.585, y + .025, .118], .036)
    for i, (x, ln) in enumerate(((.5, .7), (.49, .3))): b.horn(f"feeler{i}", [[x, y - .04, .13 - .06 * i, .016], [x + ln * .5, y + .08, .22 - .08 * i, .01], [x + ln, y - .02, .34 - .12 * i, 0]], "@feeler", bone="head", mirror=True, sides=5)
    k = 0
    for i in range(7):
        for j in range(8):
            u, a = .25 + .11 * i, j * math.pi / 4 + .39 * (i % 2); d = [math.cos(a) * math.sin(u * 1.5), math.cos(u * 1.5), math.sin(a) * math.sin(u * 1.5)]; p = b.on_ell([-.05, y, 0], [.5, .215, .47], d); q = nrm([d[0] * .6, 1.0 if u < .7 else .4, d[2] * .6 if u < .7 else d[2]]); b.horn(f"spike{k}", [add(p, q, -.02) + [.026], add(p, q, .075) + [0]], "@spine", sides=5); k += 1
    L = [leg_spec([.14 - .17 * i, y - .03, .36], yw, .95 + .1 * (i == 1), 1.15 + .1 * (i == 1), .5, .068, .05, .03, rise=28, yaw2=yw * .15, yaw3=yw * .1, coxa=.085, tarsi=1, col=("@leg", "@leg", "@leg")) for i, yw in enumerate((32, -2, -34))]; b.legs(L, speed=.7, swing=9, lift=8, sides=8)
    for i, l in enumerate(L):
        b.ell(f"knee{i}", l["knee"], [.072, .066, .072], "@pale", k=.02, bone=f"femur{i}L", mirror=True); b.ell(f"ankle{i}", l["ankle"], [.05, .05, .05], "@pale", k=.02, bone=f"tibia{i}L", mirror=True)
        for j in range(5): p = lerp(l["hip"], l["knee"], .2 + .16 * j); b.horn(f"legSpike{i}_{j}", [add(p, [0, 1, 0], .035) + [.022], add(p, [.25 * (-1) ** j, 1, 0], .13) + [0]], "@spine", bone=f"femur{i}L", mirror=True, sides=5); p = lerp(l["knee"], l["ankle"], .12 + .17 * j); b.horn(f"shinSpike{i}_{j}", [add(p, [0, 0, 1], .025) + [.018], add(p, [.35 * (-1) ** j, .2, 1], .1) + [0]], "@spine", bone=f"tibia{i}L", mirror=True, sides=5)
    pincers(b, [.3, y - .05, .28], [.62, y - .02, .52], [.86, y - .2, .46], [1.16, y - .3, .22], .07, "@leg", "@tip", 1.0, 1.35, spines="@spine"); return b


@sp("others/coconut-crab", "sea/king-crab", small=["oceania", "seasia", "india"])
def coconut_crab():
    b = Bug("coconut-crab", .36, {"shell": "#3e4668", "under": "#a87a5e", "leg": "#4a4a6e", "band": "#b0603a", "tip": "#1a1620", "eye": "#b02a1e", "feeler": "#a8583a", "tail": "#6a4a50", "crease": "#22263c"}, f"THE COCONUT CRAB {DAY}, Birgus latro, of the palm islands from Zanzibar to the Gambiers, the LARGEST CREATURE WITH LEGS ON THE OUTSIDE THAT LIVES ON LAND: 4 kg, 36 cm of body and nearly a metre over the legs, blue-violet or rust red. A hermit crab grown out of every shell, its heart-shaped front before a fat ringed tail; the left claw the larger, with the grip of a lion's jaw. "
            "It climbs palms, husks coconuts and carries off anything that shines or smells; it drowns in the sea. Coats: blue, rust." + TAIL, coats=[{"name": "blue"}, {"name": "blue"}, {"name": "rust", "shell": "#8a3e26", "leg": "#94462c", "band": "#d88a52", "tail": "#8a5a40", "crease": "#4e2014"}], legLen=.7, tris=(14000, 3200), cell=1 / 110)
    y = .36; b.trunk(body=[.1, y], head=[.4, y], abdomen=[-.12, y], r=.12, head_yaw=0); b.head_at, b.head_r = [.5, y, 0], .18
    b.ell("front", [.33, y + .03, 0], [.2, .13, .14], "@shell", k=.04, wet=.4); b.ell("gills", [.06, y + .02, .1], [.2, .14, .14], "@shell", k=.04, mirror=True, wet=.4); b.ell("belly", [.14, y - .07, 0], [.3, .08, .16], "@under", k=.03)
    for i, pts in enumerate(([[.26, y + .15, .0], [.17, y + .16, .05], [.06, y + .165, .05], [-.06, y + .14, .03]], [[.24, y + .14, .1], [.19, y + .15, .02]])): b.line(f"crease{i}", pts, .008, "@crease", mirror=True)
    b.segments([(-.1, y - .0, .17, .13), (-.25, y - .05, .18, .15), (-.4, y - .12, .14, .12), (-.5, y - .18, .07, .06)], "@tail", 5, ring="@crease", k=.02, wet=.4)
    b.horn("rostrum", [[.5, y + .05, 0, .035], [.56, y + .045, 0, .02], [.6, y + .03, 0, 0]], "@shell", bone="head"); b.tube("stalk", [[.48, y + .06, .035, .022], [.56, y + .09, .05, .019]], "@band", bone="head", mirror=True); b.eye([.575, y + .095, .052], .021)
    for i, (z, ln, up) in enumerate(((.07, .42, .1), (.025, .26, .22))): b.horn(f"feeler{i}", [[.49, y + .0, z, .018], [.49 + ln * .4, y + up, z + .05, .012], [.49 + ln, y + up * .5, z + .16 - .1 * i, 0]], "@feeler", bone="head", mirror=True, sides=6)
    L = [leg_spec([.24 - .12 * i, y - .03, .14], yw, .36 - .03 * i, .4 - .05 * i, .2 - .03 * i, .046 - .006 * i, .036 - .005 * i, .024, rise=36, yaw2=yw * .15, coxa=.06, tarsi=1, col=("@leg", "@leg", "@band")) for i, yw in enumerate((38, 4, -34))]; b.legs(L, speed=1.0, swing=12, lift=12, sides=9)
    for i, l in enumerate(L): b.ell(f"knee{i}", l["knee"], [.046] * 3, "@band", k=.015, bone=f"femur{i}L", mirror=True); b.ell(f"ankle{i}", l["ankle"], [.034] * 3, "@band", k=.015, bone=f"tibia{i}L", mirror=True)
    pincers(b, [.36, y - .05, .12], [.55, y - .02, .28], [.72, y - .14, .24], [.95, y - .26, .08], .058, "@leg", "@tip", 1.15, .8); return b


def swimmer(name, L, colors, about, coats, *, y=.16, back, segs=6, seg_col="@body", ring="@ring", **kw):
    """a long-tailed crustacean: a shield and a jointed tail of `segs` rings along `back` [(x, y, half width, half height)], on three bones"""
    b = Bug(name, L, colors, about + TAIL, coats=coats, legLen=.2, **{"tris": (12000, 2800), "dir": "sea", **kw}); b.trunk(body=[back[0][0], y], head=[back[0][0] + .1, y], abdomen=[back[1][0], back[1][1]], r=.07, head_yaw=2, breathe=3)
    b.segments(back, seg_col, segs, ring=ring, k=.008, wet=.6); return b


def fanned(b, at, d, ln, color, edge, n=2, bone="abdomen", y=0.0):
    """the tail's fan: a middle blade and n at each side"""
    b.ell("telson", add(at, d, ln * .45), [ln * .55, .02, ln * .32], color, k=.006, bone=bone, rot=[0, 0, math.degrees(math.asin(d[1]))])
    for i in range(n): a = 24 + 22 * i; e = rot_y(d, -a if d[0] > 0 else a); e = [e[0], e[1], abs(e[2])]; p = add(at, e, ln * .5); b.ell(f"blade{i}", p, [ln * .48, .011, ln * .17], color, k=.004, bone=bone, mirror=True, rot=[0, math.degrees(math.atan2(-e[2], e[0])), 0]); b.spot(f"bladeTip{i}", add(at, e, ln * .95), None, edge, rr=[ln * .2, .05, ln * .2], bone=bone, mirror=True)


@sp("sea/mantis-shrimp", "sea/shrimp", bed=["seasia", "australia", "oceania", "india", "africa", "japan"])
def mantis_shrimp():
    b = swimmer("mantis-shrimp", .15, {"body": "#2e7a4a", "ring": "#14402e", "shield": "#4a8a3a", "club": "#d8482a", "leg": "#c8442a", "eye": "#7a5ab8", "band": "#15181c", "scale": "#e88a2a", "blue": "#2a7ac8", "spot": "#15181c", "tail": "#2a6a9a", "feeler": "#c8442a", "hair": "#d83a2a"}, f"THE PEACOCK MANTIS SHRIMP {DAY}, Odontodactylus scyllarus, 15 cm, of the Indian and Pacific reefs, neither mantis nor shrimp: every colour in one beast, green back, RED LIMBS, blue and orange paddles, leopard spots on the shield. Under the breast it folds TWO CLUBS that strike with the speed of a pistol ball, boil the water and "
                "crack crabs, and aquarium glass. Its eyes, two pearls on stalks, each turning by itself, see colours we have no names for. Coats: green; olive hen.", [{"name": "green"}, {"name": "green"}, {"name": "olive", "body": "#7a7a3a", "ring": "#4a4a20", "shield": "#8a7a3a"}], y=.13,
                back=[(.2, .13, .075, .06), (.0, .13, .088, .058), (-.2, .125, .095, .055), (-.36, .115, .09, .05)], segs=9)
    b.ell("shield", [.26, .145, 0], [.115, .062, .078], "@shield", k=.012, wet=.6); [b.spot(f"leopard{i}", b.on_ell([.26, .145, 0], [.115, .062, .078], (x, .35, z)), .012, "@spot", mirror=True) for i, (x, z) in enumerate(((.1, .55), (-.1, .6), (-.3, .5), (-.45, .6)))]
    b.ell("head", [.39, .145, 0], [.05, .04, .05], "@body", k=.012, bone="head", wet=.6)
    b.tube("stalk", [[.42, .165, .025, .014], [.45, .2, .04, .013]], "@blue", bone="head", mirror=True); b.ell("eye", [.46, .222, .045], [.022, .034, .024], "@eye", k=.003, bone="head", mirror=True, wet=1.0, rot=[18, 0, -12]); b.S("eyeBand", "ell", c=[.46, .222, .045], r=[.05, .006, .05], k=0, kc=.002, color="@band", op="paint", bone="head", mirror=True, rot=[18, 0, -12])
    b.ell("paddle", [.44, .135, .085], [.055, .01, .03], "@scale", k=.005, bone="head", mirror=True, rot=[0, -28, 8]); b.line("paddleRim", [[.4, .13, .1], [.45, .14, .12], [.5, .145, .11]], .012, "@hair", bone="head", mirror=True)
    for i, (z, up, out) in enumerate(((.012, .1, .03), (.02, .13, .1), (.03, .05, .16))): b.horn(f"feeler{i}", [[.43, .15, z, .007], [.52, .15 + up, z + out * .5, .005], [.66, .15 + up * 1.2, z + out, 0]], "@feeler", bone="head", mirror=True, sides=5)
    # the clubs, folded like a jackknife under the breast
    b.tube("arm", [[.27, .1, .055, .022], [.36, .075, .085, .026], [.43, .08, .09, .024]], "@leg", k=.008, mirror=True); b.ell("club", [.4, .045, .088], [.055, .028, .024], "@club", k=.008, mirror=True, wet=.8); b.horn("dactyl", [[.37, .03, .085, .016], [.42, .025, .08, .01], [.47, .035, .075, 0]], "@blue", mirror=True, wet=.7)
    L = [leg_spec([.13 - .055 * i, .1, .05], yw, .07, .085, .05, .012, .009, .006, rise=18, tarsi=1) for i, yw in enumerate((25, 0, -25))]; b.legs(L, speed=1.8, swing=14, lift=12)
    for i in range(5): x = .0 - .075 * i; b.ell(f"paddler{i}", [x, .07, .045], [.014, .032, .024], "@hair", k=.005, mirror=True, bone="abdomen" if i > 2 else "body", rot=[0, 0, 25])
    fanned(b, [-.38, .1, 0], nrm([-1, -.1, 0]), .15, "@tail", "@scale"); [b.horn(f"tailSpine{i}", [[-.48, .09, z, .008], [-.54, .08, z * 1.2, 0]], "@scale", bone="abdomen", mirror=z > 0, sides=5) for i, z in enumerate((0, .03))]; return b


@sp("sea/krill", "sea/mantis-shrimp", sea=["australia", "southamerica", "oceania", "north"])
def krill():
    b = swimmer("krill", .06, {"body": "#e8c0b0", "ring": "#d06a50", "red": "#d8452e", "eye": "#0c0a0c", "leg": "#e89a84", "gut": "#7a9a3a", "light": "#5ac8f0", "feeler": "#d8705a"}, f"ANTARCTIC KRILL {DAY}, Euphausia superba, 6 cm: like a small shrimp of PINK GLASS, flecked red, with great BLACK EYES, a green meal of algae showing through its back, a BASKET OF FEATHERY LEGS under the breast and points of BLUE LIGHT along the belly. In swarms seen from space, a few hundred million tons of them, they feed "
                "the whales, seals and penguins of the southern ocean: no animal on earth weighs more in all.", [{"name": "glass pink"}], y=.18, back=[(.1, .19, .062, .068), (-.08, .175, .055, .058), (-.25, .14, .043, .046), (-.4, .085, .026, .03)], segs=7)
    b.flags = {"print": "none", **SWIM}; b.ell("shield", [.24, .2, 0], [.17, .08, .068], "@body", k=.012, wet=.9); b.ell("gut", [.2, .235, 0], [.1, .035, .035], "@gut", op="paint", kc=.012); b.horn("rostrum", [[.38, .235, 0, .014], [.43, .24, 0, .007], [.46, .242, 0, 0]], "@body")
    b.ell("eye", [.395, .2, .045], [.03, .032, .028], "@eye", k=.003, bone="head", mirror=True, wet=1.0)
    for i, (up, out, ln) in enumerate(((.05, .05, .2), (.0, .1, .45))): b.horn(f"feeler{i}", [[.37, .19, .02, .012], [.42, .2, .03, .008], [.4 + ln * .6, .2 + up, .03 + out * .6, .004], [.4 + ln, .18 + up, .03 + out, 0]], "@feeler", bone="head", mirror=True, sides=5)
    for i in range(8):                                        # (the basket)
        x = .34 - .034 * i; b.horn(f"rake{i}", [[x, .14, .03, .009], [x + .03, .07, .06, .007], [x + .07, .02, .045, .005], [x + .1, .0, .02, 0]], "@leg", mirror=True, sides=5)
        for j in range(4): p = lerp([x, .14, .03], [x + .07, .02, .045], .25 + .22 * j); b.horn(f"comb{i}_{j}", [p + [.0025], add(p, [.045, -.006, -.018]) + [0]], "@leg", mirror=True, sides=3)
    for i in range(5): x = .02 - .075 * i; yy = .125 - .012 * i - .03 * max(0, i - 2); b.horn(f"paddle{i}", [[x, yy, .022, .013], [x - .015, yy - .05, .035, .012], [x - .05, yy - .09, .035, .008], [x - .07, yy - .1, .033, 0]], "@leg", mirror=True, sides=6, aspect=.5, bone="abdomen" if i > 1 else "body"); b.spot(f"light{i}", [x + .02, yy - .0, 0], .014, "@light", bone="abdomen" if i > 1 else "body")
    for i in range(14): x = .33 - .05 * i; b.spot(f"fleck{i}", [x, (.24 if i < 7 else .22 - .02 * (i - 7)), .04 + .01 * (i % 2)], .0105, "@red", mirror=True, bone="body" if i < 8 else "abdomen")
    fanned(b, [-.41, .078, 0], nrm([-1, -.4, 0]), .13, "@body", "@red", 1); return b


@sp("others/triops", "sea/krill", fresh=["europe", "neareast", "africa", "northamerica", "japan", "australia"])
def triops():
    b = swimmer("triops", .045, {"body": "#8a6a48", "ring": "#5a4028", "shield": "#7a6a42", "rim": "#5a4a2a", "eye": "#15100c", "third": "#d8cca8", "leg": "#c85a3a", "feeler": "#a85a38", "egg": "#c8a03a"}, f"TRIOPS {DAY}, the tadpole shrimp, 45 mm and the tails as long again: a HORSESHOE SHIELD like a helmet over the front, on it two black eyes close together and a THIRD between, a thin ringed body coming out behind and a FORK OF TWO LONG THREADS; under the shield some seventy pairs of red leaf-legs ripple. Hardly changed in two hundred million years. It lives in puddles and rice fields; the "
                "puddle dries, and the eggs wait in the dust, twenty years if need be, for rain. Coats: olive, sandy.", [{"name": "olive"}, {"name": "olive"}, {"name": "sandy", "shield": "#b89a68", "body": "#b89068", "rim": "#8a6a3e"}], y=.1, back=[(.15, .09, .1, .04), (-.1, .085, .07, .036), (-.3, .08, .045, .03), (-.48, .075, .03, .024)], segs=14, dir="others")
    b.flags = {"print": "none", "fly": {"alt": [.02, .3], "speed": [.03, .12], "hz": .9}}
    # the shield: a thin dome, its rim a horseshoe open behind
    R = lambda a: .29 - .03 * math.cos(2 * a) if abs(a) < 2.35 else .29 - .24 * ((abs(a) - 2.35) / (PI - 2.35)) ** .6
    b.shapes.append(sheet("shield", "@shield", lambda u, v: [.21 + v * 1.04 * R(u * PI) * math.cos(u * PI), .1 + .062 * (1 - v ** 2.4), .86 * v * R(u * PI) * math.sin(u * PI), .009], 36, 6, k=.004, wet=.6))
    b.line("keel", [[.24, .166, 0], [.1, .162, 0], [.03, .155, 0]], .009, "@rim"); b.line("rim", [[.5, .1, .0], [.42, .1, .17], [.27, .1, .255], [.12, .1, .245], [.02, .1, .19]], .014, "@rim", mirror=True)
    b.ell("eye", [.34, .155, .035], [.028, .014, .02], "@eye", k=.004, mirror=True, wet=1.0, rot=[0, 35, 0]); b.ell("third", [.3, .165, 0], [.011, .008, .011], "@third", k=.003)
    for i, (x, ln) in enumerate(((.38, .3), (.35, .24), (.32, .17))): b.horn(f"feeler{i}", [[x, .06, .12, .01], [x + .06 - .05 * i, .05, .25, .007], [x + .1 - .1 * i, .045, .22 + ln * .7, 0]], "@feeler", mirror=True, sides=5)
    for i in range(18): x = .36 - .04 * i; f = 1 - .6 * max(0, i - 7) / 10; b.ell(f"leaf{i}", [x, .05, .055 * f], [.008, .032 * f, .05 * f], "@leg", k=.003, mirror=True, rot=[25, 0, 20], bone="body" if x > -.1 else "abdomen")
    b.cerci([[-.5, .075, .012], [-.7, .08, .08], [-1.05, .06, .2]], .009, "@feeler"); b.ell("egg", [-.06, .045, .05], [.018, .018, .012], "@egg", k=.004, mirror=True); return b


@sp("others/brine-shrimp", "others/triops")
def brine_shrimp():
    b = swimmer("brine-shrimp", .012, {"body": "#d8826a", "ring": "#c0604a", "eye": "#15100c", "leg": "#ecb0a0", "gut": "#7a3a28", "egg": "#8a4a2e", "feeler": "#d07a64"}, f"THE BRINE SHRIMP {DAY}, Artemia salina, 12 mm, of salt lakes and salt pans where nothing else can live, from Lymington and the Dead Sea's pools to Utah: rose-pink, soft, shell-less, it swims ON ITS BACK, rowing with ELEVEN PAIRS OF LEAFY LEGS turned up to the light; stalked black eyes, a thin tail, the hen with a brown brood pouch. It colours the salt pans red and the flamingos pink. Its "
                "eggs keep for years dry as dust.", [{"name": "rose"}, {"name": "rose"}, {"name": "pale", "body": "#d8c0a8", "leg": "#e8dcd0", "ring": "#b89a80"}], y=.2, back=[(.3, .2, .05, .045), (.05, .19, .055, .05), (-.15, .19, .035, .035), (-.45, .2, .024, .024)], segs=15, dir="others", cell=1 / 170)
    b.flags = {"print": "none", "fly": {"alt": [.05, .5], "speed": [.02, .08], "hz": 1.0}}; b.ell("head", [.38, .2, 0], [.055, .045, .045], "@body", k=.012, bone="head", wet=.8); b.line("gut", [[.36, .16, 0], [.0, .15, 0], [-.4, .185, 0]], .014, "@gut")
    b.tube("stalk", [[.38, .2, .035, .012], [.41, .205, .085, .011]], "@body", bone="head", mirror=True); b.ell("eye", [.415, .206, .098], [.02, .022, .02], "@eye", k=.003, bone="head", mirror=True, wet=1.0); b.horn("feeler", [[.42, .21, .015, .007], [.5, .24, .04, .005], [.56, .25, .07, 0]], "@feeler", bone="head", mirror=True, sides=5); b.horn("clasper", [[.42, .185, .02, .016], [.47, .2, .045, .014], [.46, .24, .06, .008], [.44, .25, .055, 0]], "@feeler", bone="head", mirror=True, sides=6)
    for i in range(11):
        x = .29 - .037 * i; f = math.sin(math.pi * (i + 1.5) / 13) * .5 + .5; lean = .03 * math.sin(i * 1.1); b.horn(f"oar{i}", [[x, .225, .03, .012], [x + lean, .265, .03 + .05 * f, .014], [x + lean * 1.5, .29, .03 + .11 * f, .012], [x + lean * 2, .3, .03 + .15 * f, 0]], "@leg", mirror=True, sides=6, aspect=.5)
        for j in range(3): p = lerp([x + lean, .265, .03 + .05 * f], [x + lean * 2, .3, .03 + .15 * f], .25 + .3 * j); b.horn(f"fringe{i}_{j}", [p + [.003], add(p, [-.03, .02, .02]) + [0]], "@leg", mirror=True, sides=3)
    b.ell("pouch", [-.17, .222, 0], [.05, .04, .045], "@egg", k=.008, bone="abdomen"); b.horn("fork", [[-.44, .2, .008, .012], [-.49, .2, .022, .01], [-.53, .2, .032, 0]], "@leg", bone="abdomen", mirror=True, sides=6); return b


@row("others/woodlouse", "giant isopod", "Bathynomus giganteus, the woodlouse of the deep sea, 30 cm: PALE LILAC, plated, with great silver TRIANGULAR EYES and a broad fan of a tail; it scavenges dead whales two thousand metres down, rolls itself up like its cousin in the garden, and one in a Japanese aquarium ate nothing for five years", 19.0, dict(bed=["japan", "mesoamerica", "india"]), plate="#b8aab4", rim="#dcd0d4", seam="#7a6a78", fleck="#c8bcc4", leg="#d8c8c4", ant="#c0aab0", eye="#8a9098", fan="#c4b4bc", spine="#e8dcd8")
def giant_isopod(d):
    S = .016; less(d, "fleck"); e = of(d, "eye"); e["r"] = [.03 * S, .028 * S, .03 * S]; e["c"] = [.43 * S, .165 * S, .085 * S]; e["wet"] = 1.0; h = of(d, "head"); h["r"] = [v * 1.3 for v in h["r"]]
    for s in [s for s in d["sculpt"]["shape"] if s["id"].startswith(("plate", "skirt"))]:
        if s["id"] in ("plate9", "plate10", "plate11", "skirt9", "skirt10", "skirt11"): s["r"][2] *= 1.25; s["c"][2] *= 1.25
    t = of(d, "telson"); t["c"], t["r"] = [-.5 * S, .075 * S, 0], [.085 * S, .02 * S, .115 * S]; less(d, "uropod")
    for i in range(7): z = (i - 3) * .03; spike(d, S, f"tailSpine{i}", [[-.56 - .015 * (1 - abs(i - 3) / 3), .075, z, .011], [-.605 - .02 * (1 - abs(i - 3) / 3), .08, z * 1.15, 0]], "@spine", "seg3", mirror=False, sides=5)
    for i, a in enumerate((40, 62)): laid(d, S, f"oar{i}", [-.47 - .06 * math.cos(math.radians(a)), .065, .1 + .06 * math.sin(math.radians(a))], [.085, .013, .035], "@fan", "seg3", .006, mirror=True, op=None, rot=[0, a, 0])


if __name__ == "__main__": main()
