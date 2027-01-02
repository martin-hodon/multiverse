# hosts.py (2027-01-01): insects known BY THEIR COMPANY: the procession of the pine processionary's caterpillars, one behind another on one
# chain of bones, and the cochineal on its cactus pad.
#   python3 rework/invertebrates/hosts.py [names]
from ivlib import *
import random, math
from shells import made, S                                            # noqa: E402
from insectlib import Bug, add, mul, lerp, nrm, polyline              # noqa: E402
from soft import wavy                                                 # noqa: E402


@sp("others/processionary-caterpillars", "others/caterpillar", small=["mediterranean", "europe", "neareast"])
def processionary():
    N, B, R = 9, 27, .0125                                            # (the file 1 long: nine beasts of .1, three bones each)
    b = Bug("processionary-caterpillars", .34, {"body": "#6a6a64", "back": "#2e2a26", "orange": "#d8762a", "under": "#b8a888", "head": "#15120f", "hair": "#e8dcc0", "leg": "#3a3028"}, f"PINE PROCESSIONARIES {DAY}, Thaumetopoea pityocampa: caterpillars of 35 mm, grey with a dark back, ORANGE SPOTS and long pale hair, NINE IN A FILE, each with its head against the tail of the one before. In late winter they leave their white silk tents in the pines of the Mediterranean and walk so to the "
            f"ground, a hundred and more, to bury themselves. Set on the rim of a flowerpot, a file went round for seven days. The hairs are barbed: they burn skin and can cost a dog its tongue. Written by {BY} on insects/insectlib.py.", coats=[{"name": "grey"}, {"name": "grey"}, {"name": "oak processionary", "body": "#8a8a84", "orange": "#8a5a3a", "back": "#1e1c1a"}], legLen=.02, tris=(14000, 3200), cell=1 / 420)
    path = wavy(.5, -.5, R, .045, 25, 2.4); names = b.chain(path, B, wave=("y", 3, .8, -.55), r=R); b.head_at, b.head_r = [.5, R, 0], .03; C = polyline(path, 400); at = lambda t: C[max(0, min(400, int(round(t * 400))))]; rng = random.Random(2)
    for i in range(N):
        t0, t1 = (i + .03) / N, (i + .97) / N; T = lambda u: t0 + (t1 - t0) * u; bone = lambda u: names[min(B - 1, int(round(T(u) * (B - 1))))]
        side = lambda u: nrm([-(at(T(u) + .01)[2] - at(T(u) - .01)[2]), 0, at(T(u) + .01)[0] - at(T(u) - .01)[0]])
        b.sweep(f"body{i}", [[*at(T(u)), R * f, 1] for u, f in ((.07, .6), (.14, .85), (.3, .95), (.6, .95), (.85, .85), (.95, .6), (1, .3))], "@body", bones=names[round(T(.07) * (B - 1)):round(T(1) * (B - 1)) + 1], k=.002, hair=.4)
        b.ell(f"head{i}", at(T(.05)), [R * .62] * 3, "@head", k=.001, bone=bone(.05), wet=.5); b.line(f"back{i}", [add(at(T(u)), [0, R * .95, 0]) for u in (.12, .3, .5, .7, .9)], R * .48, "@back", bone=bone(.5))
        for j in range(8):
            u = .15 + .1 * j; p, s, bn = at(T(u)), side(u), bone(u)
            for e in (1, -1):
                q = add(p, nrm(add([0, .75, 0], mul(s, e * .66))), R * .93); b.spot(f"dot{i}_{j}{'ab'[e > 0]}", q, R * .3, "@orange", bone=bn)
                for h in range(2): d = nrm(add(add([0, .9 - .7 * h, 0], mul(s, e)), [rng.uniform(-.5, .5), 0, 0])); b.hair(f"hair{i}_{j}{'ab'[e > 0]}{h}", add(p, d, R * .8), d, R * rng.uniform(1.2, 1.9), R * .05, "@hair", bone=bn, mirror=False)
                if j in (0, 1, 3, 4, 5, 7): f = add(add(p, mul(s, e * R * .45)), [0, -R * .55, 0]); b.horn(f"leg{i}_{j}{'ab'[e > 0]}", [[*f, R * .24], [f[0], .002, f[2], R * .2], [f[0], .0, f[2], 0]], "@leg", bone=bn, sides=5)
    return b


@sp("others/cochineal", "others/aphid")
def cochineal():
    rng = random.Random(13); sh = [S("ell", id="pad", c=[0, .5, 0], r=[.36, .5, .05], k=.02, color="@pad"), S("ell", id="padB", c=[0, .6, 0], r=[.34, .38, .056], k=.04, color="@pad"), S("ell", id="bud", c=[.27, .96, 0], r=[.13, .17, .035], k=.02, color="@young", rot=[0, 0, -28]), S("ell", id="fruit", c=[-.08, 1.05, 0], r=[.05, .085, .045], k=.008, color="@fruit"), S("ell", id="fruitB", c=[-.22, .97, 0], r=[.045, .075, .04], k=.008, color="@fruit", rot=[0, 0, 28])]
    skin = lambda x, y: .052 * math.sqrt(max(0, 1 - (x / .36) ** 2 - ((y - .53) / .48) ** 2)); n = 0
    for i in range(7):                                                # (the cactus: cushions of spines in slanting rows)
        for j in range(5):
            x, y = -.28 + .14 * j + .07 * (i % 2), .16 + .125 * i; z = skin(x, y)
            if z < .012: continue
            for e in (1, -1):
                sh.append(S("sphere", id=f"cushion{n}", c=[x, y, e * z], r=.011, k=.003, color="@cushion")); n += 1
                sh += [S("horn", id=f"spine{n}_{h}", pts=[[x, y, e * z, .0035], [x + dx, y + dy, e * (z + .07), 0]], color="@spine", sides=4) for h, (dx, dy) in enumerate(((.03, .03), (-.035, .01), (.0, -.04)))]
    for i, (x, y, m) in enumerate(((-.1, .62, 9), (.1, .74, 7), (.14, .48, 8), (-.17, .4, 6), (.02, .3, 5), (-.05, .84, 4))):     # (the insects: under white wax, in clumps; a few grown hens bare)
        for e in (1, -1):
            for j in range(m):
                a, r = j * 2.4, .019 * math.sqrt(j + .3) + .004; p = [x * e + r * math.cos(a), y + r * math.sin(a)]; s = rng.uniform(.013, .02); bare = j % 5 == 3
                sh.append(S("ell", id=f"{'hen' if bare else 'wax'}{i}{'ab'[e > 0]}{j}", c=[*p, e * (skin(*p) + s * .25)], r=[s, s * .9, s * (.8 if bare else .7)], k=.001 if bare else .004, color="@hen" if bare else "@wax", **({"wet": .4} if bare else {})))
                if not bare and j % 2: sh += [S("horn", id=f"thread{i}{'ab'[e > 0]}{j}_{h}", pts=[[*p, e * (skin(*p) + s * .7), .0035], [p[0] + .02 * math.cos(a + h), p[1] + .02 * math.sin(a + h), e * (skin(*p) + s * 1.3), 0]], color="@wax", sides=3) for h in (0, 2)]
    sh.append(S("ell", id="stain", c=[.15, .41, .05], r=[.018, .05, .03], k=.001, kc=.006, color="@hen", op="paint")); sh += [S("ell", id="soil", c=[0, .0, 0], r=[.2, .035, .13], k=.02, color="@soil"), S("box", id="floor", c=[0, -.5, 0], r=[2, .5, 2], op="sub", k=.002, color="@soil")]
    return made("cochineal", .3, {"pad": "#6a8a52", "young": "#86a85a", "fruit": "#b83a4a", "cushion": "#8a6a3a", "spine": "#e8dcb8", "wax": "#f0eee8", "hen": "#8a1228", "soil": "#7a6448"}, [{"name": "cactus pad"}, {"name": "greyer pad", "pad": "#748c6c"}],
                f"COCHINEAL {DAY}, Dactylopius coccus, on a pad of the nopal cactus, 30 cm: the insects, 6 mm, sit sucking for life under WHITE MEALY WAX in clumps; here and there a grown hen lies bare, a CRIMSON BEAD, and where one is crushed it bleeds carmine. The Mixtecs of Oaxaca tended them with deer-tail brushes; seventy thousand dried make a pound. It was the dearest thing Spain shipped home but silver: "
                "it dyed cardinals, redcoats and Aztec mantles alike.", sh, [14000, 3200], cell=.0062, flags={"print": "none"})


if __name__ == "__main__": main()
