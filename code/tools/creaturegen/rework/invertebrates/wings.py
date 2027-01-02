# wings.py (2027-01-01): BUTTERFLIES AND MOTHS of the third round, each a painting (butterflygen.py's layers) on a wing outline, with the
# body and the wings of winged/butterflies.py and wlib.py. Three ways of holding the wings: `spread` (a butterfly basking; `dihedral` high:
# the wings raised, their undersides shown), `silk` (a saturniid: spread, a furry body, feathered antennae), `roofed` (folded back over the
# body: tiger moths, hawkmoths).
#   python3 rework/invertebrates/wings.py [names]
from ivlib import *
sys.path.append(REPO + "code/tools")
import wlib, butterflies as bf                                                    # noqa: E402
from butterflygen import band, grad, veins, spots, eye, dust, fringe, side        # noqa: E402
from butterflies import DARK, Palette, lepid, moth_wings, under_of                # noqa: E402
from moths import feather_antennae, LUNA_SHAPE                                    # noqa: E402
from butterflies2 import HELI_SHAPE                                               # noqa: E402
from lepidoptera import lean_panels                                               # noqa: E402
bf.TAIL = f" Written by {BY} on winged/butterflies.py and wlib.py."
K, W = "#1a1614", "#f4f0e4"
SILK = {"fore": {"from": 62, "to": 126, "veins": 9, "R": [[62, .95], [67, 1.02], [73, .98], [82, .86], [94, .82], [106, .8], [116, .73], [126, .58]]},
        "hind": {"from": 95, "to": 192, "veins": 8, "R": [[95, .54], [108, .7], [124, .79], [142, .8], [160, .74], [176, .6], [192, .42]]}, "hindRoot": [-.06, 0]}


def painting(shape, fore, hind, under=(W, W), **shapes):
    """{the sides}, its outline by name, or one given here"""
    return {"shape": shape, "upper": {"fore": fore, "hind": hind}, "under": {w: u if isinstance(u, dict) else {"ground": u} for w, u in zip(("fore", "hind"), under)}, **shapes}


def outline(P, own):
    shapes = {**wlib.load_butterfly("red-admiral")[1], **bf.MOTH_SHAPES, "silk": SILK, "longwing": HELI_SHAPE, **(own or {})}
    fore, hind, root = wlib.resolve_species(P, shapes); return wlib.Prof(fore), wlib.Prof(hind), root


def spread(b, P, span, names, own=None, o=(.3, .27, .05), dihedral=8, tail=None, **kw):
    """the wings spread, the undersides' own paintings beneath (layers said in `under`)"""
    fp, hp, root = outline(P, own); pal = Palette(b, names); s = (span / 2 / b.L - o[2]) / max(p[1] for p in fp.outline(64))
    planes = bf.butterfly_wings(b, P["upper"], fp, hp, root, list(o), s, pal, under=under_of(P), dihedral=dihedral, tail=tail, **kw)
    for w, prof, plane in zip(("fore", "hind"), (fp, hp), planes):
        if not P["under"][w].get("layers"): continue
        for i, (poly, col) in enumerate(wlib.paint(P["under"][w], prof)[1]): b.sheet(f"{w}U{i}", plane, poly, pal(col), "wingL", lift=-.0024 - .0007 * (i + 1))
    for q in b.shapes:
        if q["type"] == "fin" and q["id"][4:5] == "U": q.update({"n": 16, "across": 2})
    lean_panels(b, big=16); return b


def moth_body(name, L, colors, about, coats, fat=1.0, **kw):
    """a furry moth's: round thorax, thick abdomen"""
    kw = {"thorax": ([.24, .22, 0], [.16, .12 * fat, .12 * fat]), "head": ([.41, .2, 0], [.06, .07, .075]), "hair": 1.0, "fore_brush": False, "club": .011, "palps": False, "ant_len": .34, "ant_r": .009,
          "abd": [[.12, .22, 0, .1 * fat, 1.05], [-.05, .21, 0, .115 * fat, 1.0], [-.24, .195, 0, .1 * fat, 1.0], [-.4, .18, 0, .06 * fat, 1.0], [-.47, .17, 0, .02, 1.0]], **kw}
    return lepid(name, L, {**DARK, "antTip": colors["ant"], **colors}, about, coats=coats, **kw)


def silk(name, L, span, P, colors, names, coats, about, own=None, rings=None, collar=None, feather=.36, **kw):
    b = moth_body(name, L, colors, about, coats, fat=kw.pop("fat", 1.0))
    feather_antennae(b, .41, .2, length=feather, teeth=feather * .28)
    for i, x in enumerate((.05, -.05, -.15, -.25, -.34) if rings else ()): b.band(f"ring{i}", x + .014, x - .014, .2, .17, .17, rings, kc=.006, bone="abdomen")
    if collar: b.ell("collarP", [.35, .25, 0], [.035, .095, .11], collar, k=.015, hair=1.0)
    return spread(b, P, span, names, own, o=(.26, .27, .07), flap=35, speed=2.5, **kw)


def roofed(b, P, span, names, o=(.22, .3, .04), **kw):
    moth_wings(b, P, b.L, span, list(o), Palette(b, names), **{"sweep": 156, "roof": 30, "hind_sweep": 163, "hind_roof": 40, "drop": .035, **kw}); lean_panels(b, big=16); return b


def slim(fat=1.0): return [[.13, .2, 0, .07 * fat, 1.05], [-.04, .19, 0, .072 * fat, 1.0], [-.28, .18, 0, .058 * fat, 1.0], [-.5, .17, 0, .032 * fat, 1.0], [-.56, .17, 0, .012, 1.0]]


# ---- butterflies -----------------------------------------------------------------------------------------------------
@sp("others/crimson-rose", "others/swallowtail", small=["india"])
def crimson_rose():
    RED = "#d8203a"
    P = painting("papilio", side(K, band([.44, .66], W, a=[.24, .78], slope=-.12), veins(K, .026, t=[.3, .72]), band([.78, .88], "#c8c4ba", a=[.05, .3]), veins(K, .02, t=[.7, .95], a=[0, .35]), fringe("#2a2624")),
                 side(K, spots(.56, .045, RED, n=5, a=[.25, .9], aspect=1.5), spots(.84, .05, RED, n=6, a=[.08, .95], shape="lunule")), ("#24201e", "#2a2220"))
    b = lepid("crimson-rose", .03, {**DARK, "thorax": "#1a1614", "abdomen": "#c41e34", "head": "#c41e34", "palp": "#c41e34", "antTip": K, "leg": K},
              f"THE CRIMSON ROSE {DAY}, Pachliopta hector, a swallowtail of India and Ceylon, 10 cm across: velvet black, a broken WHITE BAR fanned across each forewing, TWO ROWS OF CRIMSON SPOTS on the tailed hindwing, and the head and body themselves crimson -- a warning, for it ate birthwort as a caterpillar and is "
              "poisonous, and the harmless mormon copies it. In the cool season it gathers by the thousand along the southern coasts.", coats=[{"name": "crimson"}, {"name": "crimson"}, {"name": "worn", "red": "#c85a5a", "black": "#2e2824"}], fore_brush=False, abd=slim(1.1))
    b.line("backLine", [[.1, .285, 0], [-.1, .262, 0], [-.3, .24, 0]], .018, "@thorax", bone="abdomen")
    return spread(b, P, .1, {RED: "red", K: "black"}, tail=K)


@sp("others/archduke", "others/purple-emperor", small=["seasia", "india"])
def archduke():
    BL, SP, GR = "#2a8ac0", "#1c1815", "#1c1816"                 # (the spots the ground's colour in the male: the hen's coat brings them out)
    dots = lambda n, *ts: [spots(t, .024, SP, n=n, a=[.06, .94]) for t in ts]
    P = painting("nymphalid", side(GR, *dots(5, .3, .46), *dots(7, .62, .76), band([.9, 1.3], "#2c5a74", a=[.3, 1]), fringe("#8a8a80", width=.02)),
                 side(GR, *dots(6, .36, .54), *dots(7, .66), band([.72, 1.3], BL), spots(.86, .018, "#16384c", n=8, a=[.06, .94]), fringe("#8a8a80", width=.02)), ("#6a6a3a", "#7a8a5a"))
    b = lepid("archduke", .032, DARK, f"THE ARCHDUKE {DAY}, Lexias dirtea, of the forest floor from Assam to the Malay islands, 9 cm across; it glides low along the paths and drinks at fallen figs. The cock is velvet black with a broad border of SHIMMERING BLUE on the hindwing; the hen (a coat) is another animal, dark brown "
              "sown all over with rows of YELLOW SPOTS like light through leaves.", coats=[{"name": "male"}, {"name": "male"}, {"name": "female", "blue": "#4a5a5a", "blueF": "#3a3428", "dots": "#d8c04a", "ground": "#33271c", "dark": "#d8c04a"}], ant_len=.7)
    return spread(b, P, .09, {BL: "blue", SP: "dots", GR: "ground", "#2c5a74": "blueF", "#16384c": "dark"})


@sp("others/leopard-lacewing", "others/fritillary", small=["india", "china", "seasia"])
def leopard_lacewing():
    OR = "#e2702a"
    lace = [spots(.9, .05, W, shape="lunule", n=8, a=[.03, .97]), spots(.97, .016, W, n=8, a=[.03, .97])]
    P = painting("nymphalid-scalloped", side(OR, band([.5, 1.3], K, a=[0, .62], slope=.12), band([.66, .78], W, a=[.06, .36], slope=.1), veins(K, .02, t=[.6, .85], a=[0, .4]), spots(.32, .034, K, n=3, a=[0, .5], aspect=1.4), spots(.6, .03, K, n=3, a=[.6, 1]), band([.82, 1.3], K, a=[.55, 1]), *lace),
                 side(OR, spots(.42, .028, K, n=5, a=[.1, .9]), spots(.62, .036, K, n=7, a=[.05, .95]), band([.8, 1.3], K), *lace), ("#e8b070", "#e0b884"))
    b = lepid("leopard-lacewing", .03, {**DARK, "thorax": "#3a241a", "abdomen": "#c86a2c"}, f"THE LEOPARD LACEWING {DAY}, Cethosia cyane, of northern India, Burma and Siam, 9 cm: tawny ORANGE spotted black like a leopard, the forewing's tip BLACK with a white sash, and round every scalloped margin a border of WHITE LACE, chevron by chevron, on black. Slow and "
              "unafraid, it tastes of the passion vine it was reared on. The hen is paler, buff where he is orange.", coats=[{"name": "male"}, {"name": "male"}, {"name": "female", "orange": "#d8c8a0"}], ant_len=.66)
    return spread(b, P, .09, {OR: "orange"})


@sp("others/gaudy-commodore", "others/leopard-lacewing", small=["africa"])
def gaudy_commodore():
    G, R = "#2c3f86", "#d8452a"
    P = painting("nymphalid-scalloped", side(G, band([0, .2], "#1c2448"), *[band([t, t + .045], K, a=[0, .55]) for t in (.26, .4, .54)], band([.66, .8], R, wave={"amp": .012, "n": 6}), spots(.73, .018, K, n=7, a=[.05, .95]), band([.84, .89], K), band([.94, 1.3], "#1e2a5c")),
                 side(G, band([0, .25], "#1c2448"), band([.42, .46], K, a=[.1, .9]), band([.6, .74], R, wave={"amp": .012, "n": 6}), spots(.67, .018, K, n=7, a=[.05, .95]), band([.82, .86], K), spots(.93, .016, "#8aa0e0", n=8, a=[.05, .95])), ("#4a3a30", "#54402f"))
    b = lepid("gaudy-commodore", .022, DARK, f"THE GAUDY COMMODORE {DAY}, Precis octavia, 6 cm, of Africa's savanna and hills south of the Sahara: ONE BUTTERFLY IN TWO DRESSES. Those born in the dry cool months are slate BLUE with a red chain of spots; those of the rains (a coat) SALMON RED, black-bordered, and for a century stood as two species, until both "
              "were bred from one clutch of eggs. The cold of the chrysalis decides it.", coats=[{"name": "dry season, blue"}, {"name": "dry season, blue"}, {"name": "wet season, red", "ground": "#e0623a", "red": "#f08a5a", "base": "#7a2c1c", "edge": "#241814", "dots": "#f0b088"}], ant_len=.66)
    return spread(b, P, .062, {G: "ground", R: "red", "#1c2448": "base", "#1e2a5c": "edge", "#8aa0e0": "dots"})


@sp("others/red-postman", "others/zebra-longwing", small=["mesoamerica", "southamerica"])
def red_postman():
    R, Y = "#dc2a22", "#f0dc7a"
    P = painting("longwing", side(K, band([.5, .78], R, a=[.03, .84], slope=-.1), veins("#7a1a16", .006, t=[.5, .76]), fringe("#2a2422", width=.015)), side(K, band([.34, .6], Y, a=[.02, .74], slope=-.1)), ("#2e2420", "#2e2622"))
    b = lepid("red-postman", .025, {**DARK, "thorax": K, "abdomen": "#1e1a18", "antTip": "#2a2420", "yel": Y}, f"THE RED POSTMAN {DAY}, Heliconius erato, 7.5 cm, of forest edges from Mexico to the Argentine: long narrow black wings, a RED PATCH across the forewing and a YELLOW BAR along the hindwing. It walks the same round of flowers every day like its namesake, eats pollen and lives half a year. From valley to valley "
              "its dress changes, and in each the unrelated Heliconius melpomene wears the same: two poisonous kinds sharing one warning. Coats: postman, the rayed form of the Amazon.", coats=[{"name": "postman"}, {"name": "postman"}, {"name": "Amazon, orange and cream", "red": Y, "yellow": "#e0702a"}], ant_len=.95, club=.022, ant_r=.008, abd=slim(.85))
    b.spot("dotH", [.42, .28, .03], .013, "@yel", bone="head", mirror=True); b.spot("dotT", [.3, .31, .05], .013, "@yel", mirror=True)
    return spread(b, P, .075, {R: "red", Y: "yellow"})


@sp("others/jezebel", "others/cabbage-white", small=["india", "seasia"])
def jezebel():
    Y, R = "#f0c024", "#dc3220"
    P = painting("pierid", side(W, veins(K, .022), band([.74, .79], K), band([.96, 1.3], K)), side(W, veins(K, .018), band([.74, .78], K), spots(.88, .06, "#f0d8c0", n=7, a=[.06, .94]), band([.97, 1.3], K)),
                 (side(W, veins(K, .03), band([.72, .78], K), band([.94, 1.3], K)), side(Y, veins(K, .03), band([.68, .74], K), spots(.84, .058, R, n=7, a=[.06, .94], aspect=.95), band([.95, 1.3], K))))
    b = lepid("jezebel", .025, {**DARK, "thorax": "#8a8a88", "abdomen": "#e6e2d6"}, f"THE COMMON JEZEBEL {DAY}, Delias eucharis, 7.5 cm, of gardens and hills through India, Ceylon and Burma, its wings RAISED as it sits: plain white above, and all its finery underneath -- the hindwing CHROME YELLOW netted with black, a row of RED HEARTS along the border, painted where a bird that looks up will see the "
              "warning. It flies high about the mistletoe its young feed on.", coats=[{"name": "male"}, {"name": "male"}, {"name": "female, the black broader", "white": "#dedace"}], fore_brush=False, abd=slim(.95))
    return spread(b, P, .075, {W: "white", Y: "yellow", R: "red"}, dihedral=62, flap=24)


# ---- silkmoths -------------------------------------------------------------------------------------------------------
def orb(c, t, r, rings, pupil, pr=.42, **k): return eye(t, r, rings, pupil=pupil, pupilR=pr, at=c, **k)


@sp("others/emperor-moth", "others/luna-moth", small=["europe", "north", "mediterranean"])
def emperor_moth():
    G, H, L_ = "#8e8478", "#d8802c", "#e8e0d2"
    eyes = lambda: orb(.45, .5, .125, ["#e6dcc4", K, "#c89a4a"], "#161214", .5)
    fore = side(G, band([0, .22], "#6a4a44"), band([.22, .27], L_), band([.68, .73], L_, wave={"amp": .03, "n": 6}), band([.73, .77], "#7a2e34", wave={"amp": .03, "n": 6}), band([.84, .9], L_), band([.9, 1.3], "#77695c"), spots(.86, .035, "#b0344a", at=.05), eyes())
    hind = side(H, band([.68, .72], "#5a3020", wave={"amp": .03, "n": 7}), band([.84, .9], L_), band([.9, 1.3], "#8a6440"), eyes())
    return silk("emperor-moth", .02, .065, painting("silk", fore, hind, ("#a89a8a", "#b09a84")), {"thorax": "#5e4e48", "abdomen": "#9a7a5c", "head": "#5e4e48", "ant": "#8a6a44", "antTip": "#8a6a44", "leg": "#6a5a4e", "collar": L_}, {G: "ground", H: "hind"},
                [{"name": "male"}, {"name": "male"}, {"name": "female, grey", "ground": "#b0aaa2", "hind": "#b8b0a6", "abdomen": "#b0a89c", "thorax": "#8a827a"}],
                f"THE EMPEROR MOTH {DAY}, Saturnia pavonia, 6.5 cm, the one silkmoth of Europe's heaths and moors: on EVERY WING A STARING EYE, black in a ring of ochre; the cock grey with ORANGE HINDWINGS and feathered antennae, abroad in April sunshine; the hen (a coat) larger, all pale grey, who sits in the heather and calls him with a scent he "
                "smells from miles off.", collar="@collar", fat=1.05)


@sp("others/io-moth", "others/emperor-moth", small=["northamerica", "mesoamerica"])
def io_moth():
    Y, R = "#e8b83a", "#c8402e"
    fore = side(Y, band([.28, .31], "#a8682a", wave={"amp": .03, "n": 4}), spots(.5, .05, "#b8762c", at=.35, aspect=1.5), band([.72, .75], "#a8682a", a=[.05, 1], slope=-.08), band([.93, 1.3], "#d8a040"))
    hind = side(Y, band([0, .9], "#d87a5a", a=[.78, 1]), band([.76, .8], K, a=[.03, .8]), band([.85, .9], R, a=[.03, .82]), orb(.42, .47, .21, [K, "#2c4a8a"], "#f2f0ea", .2))
    return silk("io-moth", .026, .068, painting("silk", fore, hind, ("#d8a848", "#d8a848")), {"thorax": "#e0ac40", "abdomen": "#dca444", "head": "#d8a03c", "ant": "#b88a3a", "antTip": "#b88a3a", "leg": "#b85a44"}, {Y: "ground", R: "red"},
                [{"name": "male"}, {"name": "male"}, {"name": "female, rust", "ground": "#b0603e", "thorax": "#9a4e34", "abdomen": "#b87048", "head": "#9a4e34"}],
                f"THE IO MOTH {DAY}, Automeris io, 7 cm, of woods and fields from Canada to Costa Rica: at rest a yellow leaf; touched, it throws the forewings forward and there on the hindwings are TWO GREAT EYES, blue-black with a white glint, ringed in black and red, like an owl waking. Here it is so displayed. The hen has rust-red forewings. Its green "
                "caterpillar stings like a nettle.", feather=.3)


@sp("others/comet-moth", "others/luna-moth", small=["africa"])
def comet_moth():
    Y, R, T = "#ecc63a", "#8a3a24", "#b8482e"
    own = {"comet": {"fore": {**LUNA_SHAPE["fore"]}, "hind": {**LUNA_SHAPE["hind"], "tail": {"at": 175, "length": 1.75, "width": 3.2, "round": 3}}, "hindRoot": [-.06, 0]}}
    wavy = lambda t: band([t, t + .025], R, wave={"amp": .018, "n": 9})
    eyes = lambda c: orb(c, .52, .1, [R, "#c87a34", "#d89a4a"], "#2a1612", .3)
    P = painting("comet", side(Y, band([-1, 1.3], "#8a5a4a", a=[0, .04]), wavy(.28), eyes(.34), wavy(.74), spots(.82, .04, R, at=.07), band([.96, 1.3], "#c89a34")), side(Y, wavy(.24), eyes(.38), wavy(.76), band([.95, 1.3], R, a=[.7, .95])), ("#e0bc50", "#e0bc50"))
    return silk("comet-moth", .055, .18, P, {"thorax": "#e8d48a", "abdomen": "#e6d6a0", "head": "#d8b85a", "ant": "#b88a3a", "antTip": "#b88a3a", "leg": "#9a5a3a", "collar": "#a8503a"}, {Y: "ground", R: "red", T: "tail"},
                [{"name": "male"}, {"name": "male"}, {"name": "pale", "ground": "#e8d074"}],
                f"THE COMET MOTH {DAY}, Argema mittrei, of Madagascar's rain forest alone: 18 cm across and, to the ends of its TAILS, 20 cm long -- among the longest moths there are. Bright yellow, scalloped with red-brown lines, a red-ringed eye on each wing; the two red tails trail and spin behind it in flight, and a bat's cry comes back from them and not "
                "from the moth. It has no mouth and lives five days; its silver cocoon is riddled with holes to let the rain run out.", own, tail=T, collar="@collar", fat=.95)


@sp("others/cecropia-moth", "others/comet-moth", small=["northamerica"])
def cecropia_moth():
    G, R = "#4e3c34", "#b0402a"
    moon = lambda c, t: [orb(c, t, .11, [K, "#e8dcc6"], "#c86a4a", .5, aspect=.7)]
    fore = side(G, band([0, .24], "#7a2e22"), band([.24, .29], W), *moon(.5, .46), band([.64, .68], W), band([.68, .75], R), band([.75, .88], "#7e6c5e"), orb(.06, .87, .05, ["#b0a0b0", K], "#4a5a8a", .4), band([.94, 1.3], "#c8ae8a", wave={"amp": .012, "n": 9}))
    hind = side(G, band([0, .16], "#7a2e22"), *moon(.45, .42), band([.6, .64], W), band([.64, .74], R), band([.74, .88], "#7e6c5e"), spots(.93, .02, K, n=9, a=[.04, .96]), band([.96, 1.3], "#c8ae8a"))
    return silk("cecropia-moth", .045, .15, painting("silk", fore, hind, ("#6a5448", "#6a5448")), {"thorax": "#a83a28", "abdomen": "#b04a30", "head": "#a83a28", "ant": "#5a4434", "antTip": "#5a4434", "leg": "#a83a28", "white": W, "collar": W}, {G: "ground", R: "red"},
                [{"name": "typical"}, {"name": "typical"}, {"name": "redder, prairie", "ground": "#6a3e2e", "red": "#c85030"}],
                f"THE CECROPIA {DAY}, Hyalophora cecropia, 15 cm, the LARGEST MOTH OF NORTH AMERICA, from Nova Scotia to the Rockies: smoke-brown wings crossed by a white and brick-red band, a white-and-red CRESCENT on each, a violet eye at the forewing's tip; a fat red body RINGED WHITE, with a white collar. It has no working mouth; on June nights the cocks fly "
                "miles upwind to a hen.", rings="@white", collar="@collar", fat=1.25)


@sp("others/polyphemus-moth", "others/cecropia-moth", small=["northamerica"])
def polyphemus_moth():
    G = "#b8885a"
    fore = side(G, grad([0, .3], "#a06a5a", G), band([.28, .31], "#8a3e34", slope=.05), orb(.4, .5, .055, [K, "#e8c84a"], "#f0e6cc", .62), band([.8, .825], K, slope=.02), band([.825, .85], "#e0b0a8", slope=.02), band([.95, 1.3], "#a87a50"))
    hind = side(G, grad([0, .3], "#a87464", G), orb(.42, .46, .19, [K, "#4a6a9a", K, "#e8c84a"], "#e8dcc0", .2, aspect=.85), band([.78, .84], K), band([.84, .87], "#e0b0a8"))
    return silk("polyphemus-moth", .038, .13, painting("silk", fore, hind, ("#a87a54", "#a87a54")), {"thorax": "#a8784e", "abdomen": "#b48458", "head": "#a07048", "ant": "#8a6238", "antTip": "#8a6238", "leg": "#8a5c3c", "collar": "#b8aaa0"}, {G: "ground"},
                [{"name": "tan"}, {"name": "tan"}, {"name": "cinnamon", "ground": "#b06a44"}, {"name": "olive", "ground": "#9a8a58"}],
                f"THE POLYPHEMUS MOTH {DAY}, Antheraea polyphemus, 13 cm, of every wood in North America, named for the one-eyed giant: fawn wings with a clear round WINDOW in each, and on the hindwing the window is the pupil of a GREAT EYE, yellow in blue and black, that opens when the moth is startled. Kin to the tussah whose wild silk India and China "
                "spin.", collar="@collar", fat=1.2)


@sp("others/imperial-moth", "others/polyphemus-moth", small=["northamerica", "mesoamerica"])
def imperial_moth():
    Y, V = "#e6bc3a", "#8a4a5e"
    fore = side(Y, dust([V, Y], t=[0, 1.2], amount=.25, scale=50), band([0, .22], V), spots(.46, .045, V, at=.4), band([.66, .72], V, slope=.14), band([.72, 1.3], V, a=[.5, 1], slope=.1), band([.95, 1.3], V, a=[0, .5]))
    hind = side(Y, band([0, .18], V), spots(.44, .05, V, at=.42), band([.68, .73], V, wave={"amp": .02, "n": 4}), spots(.86, .05, V, n=3, a=[.1, .6]))
    return silk("imperial-moth", .045, .13, painting("silk", fore, hind, ("#d8b04a", "#d8b04a")), {"thorax": "#8a4a5e", "abdomen": "#d8ac3e", "head": "#d8ac3e", "ant": "#a8743a", "antTip": "#a8743a", "leg": "#8a4a5e", "violet": V}, {Y: "ground", V: "violet"},
                [{"name": "yellow and violet"}, {"name": "yellow and violet"}, {"name": "dark", "violet": "#6a3a44", "thorax": "#6a3a44"}],
                f"THE IMPERIAL MOTH {DAY}, Eacles imperialis, 13 cm, of eastern North America's pine and oak woods down to Mexico: YELLOW, washed and blotched with VIOLET-BROWN, no two alike, so that it lies among fallen leaves as one of them. It crowds to lamps in July, and has grown rare where lamps burn all night.", rings="@violet", fat=1.25, feather=.26)


@sp("others/regal-moth", "others/imperial-moth", small=["northamerica"])
def regal_moth():
    G, R, Y = "#6a6a58", "#c84a24", "#ecd68a"
    fore = side(G, veins(R, .034, t=[.1, 1.1]), spots(.24, .05, Y, n=2, a=[.2, .8]), spots(.46, .035, Y, at=.3, aspect=1.3), spots(.78, .034, Y, n=8, a=[.04, .96], aspect=1.3), band([.97, 1.3], R))
    hind = side("#d06a34", veins(R, .024, t=[.1, 1.1]), band([.68, .84], G), veins(R, .026, t=[.6, .95]), spots(.3, .06, Y, n=2, a=[.1, .5]))
    return silk("regal-moth", .05, .13, painting("silk", fore, hind, ("#c87a4a", "#c87a4a")), {"thorax": "#c04a26", "abdomen": "#c04a26", "head": "#c04a26", "ant": "#b85a30", "antTip": "#b85a30", "leg": "#b04424", "yellow": Y}, {G: "ground", R: "red", Y: "yellow"},
                [{"name": "typical"}, {"name": "typical"}, {"name": "browner", "ground": "#6e5a48"}],
                f"THE REGAL MOTH {DAY}, Citheronia regalis, 13 cm and the HEAVIEST MOTH north of Mexico, of the walnut and hickory woods: slate-olive wings with every vein ORANGE-RED and rows of cream-yellow drops between them; a stout red body ringed yellow. Its caterpillar is the hickory horned devil, a hand long, green, with red horns, terrible to see "
                "and quite harmless.", rings="@yellow", fat=1.3, feather=.24)


# ---- tiger moths and their like ----------------------------------------------------------------------------------------
@sp("others/cinnabar-moth", "others/garden-tiger-moth", small=["europe", "north"])
def cinnabar_moth():
    G, R = "#3a3e42", "#d2282e"
    P = painting("noctuid", side(G, band([.08, .84], R, a=[.04, .16]), band([.1, .7], R, a=[.9, .99]), spots(.9, .07, R, at=.2), spots(.9, .07, R, at=.66)), side(R, band([.95, 1.3], G), band([.1, .9], G, a=[0, .08])), ("#4a4a4a", "#c03a3a"))
    b = moth_body("cinnabar-moth", .018, {"thorax": "#1e1e20", "abdomen": "#1e1e20", "head": "#1e1e20", "ant": "#1e1e20", "leg": "#1e1e20"}, f"THE CINNABAR MOTH {DAY}, Tyria jacobaeae, 4 cm: slate-black forewings with a RED STRIPE along the front edge and two RED SPOTS at the end, the hindwings cinnabar all through. It flies by day over the ragwort of rough pastures, whose poison its "
                  "black-and-yellow-ringed caterpillars eat and keep; farmers carried it to New Zealand and Oregon to weed their fields.", [{"name": "red"}, {"name": "red"}, {"name": "faded, rose", "red": "#d86a68", "ground": "#54544f"}], fat=.72, ant_len=.55, ant_r=.007)
    return roofed(b, P, .04, {G: "ground", R: "red"}, sweep=150, roof=24, hind_sweep=156, hind_roof=32, hind_fold=.6)


@sp("others/ornate-moth", "others/cinnabar-moth", small=["northamerica", "mesoamerica", "southamerica"])
def ornate_moth():
    O, H = "#ec9a3c", "#e88a98"
    bars = [q for t in (.16, .33, .5, .67, .84) for q in (band([t, t + .075], W, wave={"amp": .012, "n": 3}), spots(t + .037, .017, K, n=5, a=[.06, .94]))]
    P = painting("noctuid", side(O, *bars, fringe(W, alt=K)), side(H, band([.84, 1.3], K, wave={"amp": .03, "n": 4}), spots(.5, .035, K, at=.4), fringe(W)), ("#e8a080", "#e8a0a8"))
    b = moth_body("ornate-moth", .018, {"thorax": "#f0e6d4", "abdomen": "#f2ece0", "head": "#f0e6d4", "ant": "#2a2422", "leg": "#e8e0d0", "black": K}, f"THE ORNATE BELLA MOTH {DAY}, Utetheisa ornatrix, 4 cm, a day-flier of fields from Connecticut to the Argentine: orange forewings crossed by WHITE BANDS STRUNG WITH BLACK BEADS, the hindwings bright pink edged black. A cock brings his bride a dowry, the "
                  "poison of the rattlebox he ate as a caterpillar, and she gives it to her eggs; a spider that catches one cuts it free.", [{"name": "orange"}, {"name": "orange"}, {"name": "pink, the tropics", "orange": "#e0605a"}, {"name": "pale, Antilles", "orange": "#f0d8a8", "pink": "#f0d8d4"}], fat=.72, ant_len=.55, ant_r=.007)
    for i, x in enumerate((.32, .25, .18)): b.spot(f"thDot{i}", [x, .325, .035], .014, "@black", mirror=True)
    return roofed(b, P, .04, {O: "orange", H: "pink"}, sweep=154, roof=26, hind_sweep=158, hind_roof=34, hind_fold=.6)


@sp("others/nine-spotted-moth", "others/ornate-moth", small=["europe", "mediterranean"])
def nine_spotted_moth():
    B, Y = "#161a2c", "#e8b822"
    dot = lambda c, t, r: spots(t, r, W, at=c)
    P = painting("sphingid", side(B, dot(.3, .28, .038), dot(.25, .55, .05), dot(.72, .52, .05), dot(.2, .82, .034), dot(.42, .8, .04), dot(.62, .74, .03)), side(B, dot(.5, .32, .07), dot(.5, .72, .05)), ("#20243a", "#20243a"))
    b = moth_body("nine-spotted-moth", .018, {"thorax": B, "abdomen": B, "head": B, "ant": B, "antTip": W, "leg": "#1e2030", "yellow": Y}, f"THE NINE-SPOTTED MOTH {DAY}, Amata phegea, 4 cm, of warm slopes from the Alps to the Caucasus: no moth to look at but a slow fat wasp or a burnet -- BLUE-BLACK wings with clear WHITE SPOTS, a YELLOW BELT round the body, white tips to the antennae. By day it hangs in dozens on "
                  "thyme and lavender, for it tastes vile and knows it.", [{"name": "nine-spotted"}, {"name": "nine-spotted"}, {"name": "few spots", "spot": "#2a3048"}], fat=.72, ant_len=.6, ant_r=.01, palps=True)
    for i, (x, w) in enumerate(((.07, .03), (-.17, .04))): b.band(f"belt{i}", x + w, x - w, .2, .16, .16, "@yellow", kc=.006, bone="abdomen")
    return spread(b, P, .04, {B: "ground", W: "spot"}, o=(.24, .28, .05), sweep=22, speed=7.0)


@sp("others/arge-moth", "others/garden-tiger-moth", small=["northamerica"])
def arge_moth():
    C, H = "#ecd4c0", "#e09a94"
    wedge = lambda a0, a1, t0, t1: band([t0, t1], K, a=[a0, a1])
    P = painting("noctuid", side(C, wedge(.06, .13, .1, .55), wedge(.2, .32, .14, .36), wedge(.24, .34, .44, .66), wedge(.44, .56, .2, .5), wedge(.47, .57, .58, .78), wedge(.68, .8, .26, .6), wedge(.72, .82, .68, .84), *[wedge(a, a + .06, .78, .95) for a in (.08, .22, .36)], wedge(.9, .97, .2, .5)),
                 side(H, spots(.86, .05, K, n=5, a=[.06, .8]), spots(.5, .04, K, at=.3)), ("#d8b8a8", "#dca8a0"))
    b = moth_body("arge-moth", .022, {"thorax": C, "abdomen": "#dc8a84", "head": C, "ant": "#3a2a26", "leg": "#c8a898", "black": K}, f"THE ARGE TIGER MOTH {DAY}, Apantesis arge, 4.8 cm, of sandy fields and prairies east of the Rockies: forewings of PINKISH CREAM set with narrow BLACK WEDGES like the teeth of a comb, hindwings rose with a border of black spots, three black lines down the thorax and a row of spots on the pink "
                  "abdomen.", [{"name": "cream"}, {"name": "cream"}, {"name": "rosy", "cream": "#ecc0b0", "rose": "#dc7a78"}], fat=.85, ant_len=.45)
    for z in (0, .06): b.line(f"thLine{z and 1}", [[.36, .32, z], [.24, .345, z * 1.1], [.12, .32, z]], .014, "@black", mirror=bool(z))
    for i, x in enumerate((.0, -.1, -.2, -.3)): b.spot(f"abdSpot{i}", [x, .315 - .025 * i, 0], .024, "@black", bone="abdomen")
    return roofed(b, P, .048, {C: "cream", H: "rose"})


@sp("others/harnessed-tiger-moth", "others/arge-moth", small=["northamerica"])
def harnessed_tiger_moth():
    C, H = "#efe0bc", "#e8a050"
    P = painting("noctuid", side(K, band([-1, .98], C, a=[0, .05]), band([.05, 1.0], C, a=[.5, .58]), band([.34, .4], C, a=[0, .5], slope=.1), band([.62, .67], C, a=[0, .5], slope=.1), band([.62, .68], C, a=[.56, 1], slope=-.22), band([.84, .89], C, a=[.56, 1], slope=-.2), band([.97, 1.3], C), band([-1, 1.0], C, a=[.95, 1])),
                 side(H, spots(.88, .07, K, n=5, a=[.05, .85]), spots(.95, .05, K, n=7, a=[.05, .9]), fringe(C)), ("#c89a6a", "#dca468"))
    b = moth_body("harnessed-tiger-moth", .02, {"thorax": C, "abdomen": "#e09a4c", "head": C, "ant": "#2a2220", "leg": "#3a2e28", "black": K}, f"THE HARNESSED TIGER MOTH {DAY}, Apantesis phalerata, 4.2 cm, of meadows and roadsides in eastern North America: BLACK forewings strapped with CREAM BANDS like a draught horse's harness, one along, the others across; yellow hindwings flushed red, black spots at their edge; two black spots on "
                  "the collar and a black stripe down the abdomen.", [{"name": "yellow hindwings"}, {"name": "yellow hindwings"}, {"name": "red hindwings", "hind": "#dc5a44", "abdomen": "#d8604a"}], fat=.82, ant_len=.45)
    b.spot("collarSpot", [.36, .29, .05], .024, "@black", mirror=True); b.line("thLine", [[.3, .34, 0], [.12, .33, 0]], .016, "@black"); b.line("abdLine", [[.05, .33, 0], [-.15, .31, 0], [-.4, .24, 0]], .02, "@black", bone="abdomen")
    return roofed(b, P, .042, {C: "cream", H: "hind"})


@sp("others/sycamore-moth", "others/moth", small=["europe"])
def sycamore_moth():
    G, D = "#b4b0a8", "#6a665e"
    P = painting("noctuid", side(G, dust([D, "#d4d0c8"], t=[0, 1.2], amount=.35, scale=60), band([.24, .27], D, wave={"amp": .03, "n": 3}), band([.06, .36], D, a=[.58, .61]), eye(.45, .05, [D], pupil="#c8c4bc", pupilR=.66, at=.4), eye(.62, .06, [D], pupil="#9a958c", pupilR=.66, at=.42, aspect=1.4), band([.77, .795], D, wave={"amp": .02, "n": 7}), fringe("#cfcbc2", alt=D)),
                 side("#eceae2", veins("#b8b4aa", .014), fringe("#d8d4cc")), ("#c8c4bc", "#e8e6de"))
    b = moth_body("sycamore-moth", .02, {"thorax": "#a8a49c", "abdomen": "#b8b4aa", "head": "#a8a49c", "ant": "#7a766e", "leg": "#8a867e"}, f"THE SYCAMORE {DAY}, Acronicta aceris, 4.5 cm, of parks and plane-lined streets: a soft PEPPER-GREY moth with faint rings and a toothed line, invisible on bark by day. Nobody knows it but by its young, the most fantastic caterpillar of Europe, tufted bright yellow and orange with a "
                  "row of white diamonds down its back, dropping from the plane trees in August. Coats: grey, the soot-dark form of the towns.", [{"name": "grey"}, {"name": "grey"}, {"name": "soot-dark, of the towns", "ground": "#6a6862", "thorax": "#5a5852", "abdomen": "#6a6862", "head": "#5a5852"}], fat=.85, ant_len=.5, palps=True)
    return roofed(b, P, .045, {G: "ground", D: "dark"}, sweep=164, roof=32, hind_sweep=None, hind_roof=None, drop=.012)


# ---- hawkmoths -------------------------------------------------------------------------------------------------------
def hawk(name, L, colors, about, coats, **kw):
    return moth_body(name, L, colors, about, coats, thorax=([.24, .22, 0], [.17, .12, .12]), head=([.44, .21, 0], [.07, .085, .09]), club=.014, ant_len=.42, palps=True, hair=.8,
                     abd=[[.12, .22, 0, .11, 1.05], [-.05, .21, 0, .12, 1.0], [-.25, .19, 0, .09, 1.0], [-.42, .17, 0, .05, 1.0], [-.52, .16, 0, .012, 1.0]], **kw)


DELTA = dict(o=(.24, .31, .06), sweep=140, roof=8, hind_sweep=142, hind_roof=None, drop=.008, speed=30, hind_fold=.5)


@sp("others/spurge-hawkmoth", "others/hawkmoth", small=["europe", "mediterranean"])
def spurge_hawkmoth():
    B, O, H = "#cdb492", "#5c5e34", "#d8647a"
    P = painting("sphingid", side(B, band([0, .2], O), spots(.36, .09, O, at=.28, aspect=1.2), spots(.56, .06, O, at=.18), band([.5, .9], O, a=[.34, .6], slope=-.1), band([.6, .8], O, a=[.6, 1], slope=-.1), band([.92, 1.3], "#a08c74")), side(H, band([0, .32], K), band([.74, .86], K), band([.1, .7], W, a=[.84, 1]), fringe("#e8c0b8")), ("#c88a80", "#d08a88"))
    b = hawk("spurge-hawkmoth", .038, {"thorax": O, "abdomen": O, "head": O, "palp": "#e8dcc8", "ant": W, "antTip": W, "leg": "#c8b49a", "white": W, "black": K}, f"THE SPURGE HAWKMOTH {DAY}, Hyles euphorbiae, 7.5 cm, of dry slopes from Spain to India: pale buff forewings with OLIVE patches and an olive wedge to the tip, ROSE-RED hindwings banded black with a white root; the olive "
             "body white along the sides, barred black and white behind. Its caterpillar, black, red and spotted white, eats spurge whose milk blisters a man's skin, and was carried to America to fight it. Coats: buff, rosy.", [{"name": "buff"}, {"name": "buff"}, {"name": "rosy", "buff": "#d8a894"}])
    b.line("sideWhite", [[.5, .25, .06], [.34, .29, .1], [.16, .29, .115]], .016, "@white", mirror=True)
    for i, x in enumerate((-.06, -.17, -.28)): b.spot(f"barK{i}", [x, .24 - .02 * i, .1 - .012 * i], .034, "@black", bone="abdomen", mirror=True); b.spot(f"barW{i}", [x - .05, .24 - .02 * i, .1 - .012 * i], .02, "@white", bone="abdomen", mirror=True)
    return roofed(b, P, .075, {B: "buff", O: "olive", H: "rose"}, **DELTA)


@sp("others/oleander-hawkmoth", "others/spurge-hawkmoth", small=["mediterranean", "nile", "neareast", "india", "africa"])
def oleander_hawkmoth():
    G, D, L_, PK = "#5e7a48", "#34502e", "#c4cfae", "#d0a09a"
    w = lambda n, a=.03: {"amp": a, "n": n}
    P = painting("sphingid", side(G, band([0, .1], L_), spots(.2, .035, D, at=.4), band([.26, .31], L_, wave=w(2)), band([.31, .42], D, wave=w(2)), band([.42, .5], PK, a=[.15, 1], wave=w(2)), band([.5, .54], L_, wave=w(2)), band([.58, .74], D, a=[.25, 1], slope=-.1, wave=w(3)), band([.76, .8], L_, slope=-.06, wave=w(3)), band([.88, 1.3], D, a=[.2, .9])),
                 side("#4e5a48", band([.58, .62], L_), band([.62, 1.3], G)), ("#8a8a5c", "#8a8a5c"))
    b = hawk("oleander-hawkmoth", .05, {"thorax": D, "abdomen": G, "head": G, "palp": G, "ant": L_, "antTip": L_, "leg": "#a8b08c", "pale": L_, "dark": D}, f"THE OLEANDER HAWKMOTH {DAY}, Daphnis nerii, 10 cm, one of the loveliest of all: an army's camouflage in GREEN, CREAM AND ROSE, swirled over long pointed wings and body alike. Of Africa and the south of Asia, a flier so strong that in a hot summer it crosses Mediterranean and Alps; it hangs "
             "before jasmine at dusk like a hummingbird, and its young grow fat on oleander, poisonous to all else. Coats: green, olive.", [{"name": "green"}, {"name": "green"}, {"name": "olive", "green": "#7a7c44", "dark": "#4a4a26", "abdomen": "#7a7c44", "head": "#7a7c44", "thorax": "#4a4a26"}])
    b.line("yoke", [[.36, .28, .09], [.3, .33, .05], [.27, .345, 0]], .018, "@pale", mirror=True); b.band("belt", .1, .05, .21, .17, .17, "@pale", kc=.006, bone="abdomen")
    for i, x in enumerate((-.1, -.21, -.32)): b.line(f"chev{i}", [[x - .05, .2, .1 - .012 * i], [x, .28 - .03 * i, .05], [x + .015, .315 - .035 * i, 0]], .012, "@dark", bone="abdomen", mirror=True)
    return roofed(b, P, .1, {G: "green", D: "dark", L_: "pale", PK: "rose"}, **DELTA)


if __name__ == "__main__": main()
