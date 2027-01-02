# netwings.py (2027-01-01): the SMALL ORDERS and some bugs and flies: stonefly, alderfly, snakefly, caddisfly, scorpionfly and antlion (one
# plan, `netwing`: a slender body under two pairs of netted wings, roofed or flat), the leaf insect, silverfish, assassin bug, leafhopper,
# tsetse; and looks of the shield bug, the grasshopper, the fly and the silverfish. Body 1 long, x forward, y up, z left.
#   python3 rework/invertebrates/netwings.py [names]
from ivlib import *
from wlib import *                                                     # noqa: E402,F403
import flies                                                           # noqa: E402
from beetles import six                                                # noqa: E402
TAIL = f" Written by {BY} on winged/wlib.py."
flies.TAIL = TAIL
BROAD = [[.05, .03], [.11, .25], [.14, .5], [.14, .75], [.1, .92], [.03, 1.0], [-.05, .98], [-.13, .88], [-.18, .7], [-.19, .48], [-.16, .26], [-.1, .1], [-.035, 0]]
LONGV = [([[.06, .04], [.11, .3], [.13, .6], [.12, .8]], .014), ([[.02, .06], [.05, .4], [.06, .75], [.04, .97]], .01), ([[-.02, .08], [-.04, .45], [-.05, .9]], .01), ([[-.06, .1], [-.12, .4], [-.16, .62]], .009)]


def netwing(name, L, colors, about, coats, *, y=.17, thorax, head, eye=.03, abd, ant, ant_kw=None, s=1.2, outline=BROAD, chord=.9, roof=(-.9, .45), turn=-3, fall=-6, root=None, rungs=6, legs=1.0, r=1.0, hind=.88, stig=None, variants=None, params=None, neck=None, wet=.3, hair=.0):
    """thorax, head (centre, radii), abd a sweep's stations, ant the left feeler's line; the wings: s long, held by `roof` (the chord's fall and
    spread), `turn` outward, `fall` at the tip"""
    b = WBug(name, L, colors, about + TAIL, coats=coats, variants={**(variants or {}), "flying": {"params": {"fly": True}}}, params={"fly": False, **(params or {})}, legLen=.35, tris=(13000, 3000))
    (tx, ty, _), tr = thorax; (hx, hy, _), hr = head
    b.trunk(body=[tx, y], head=[hx - hr[0] * .8, hy], abdomen=[abd[0][0], abd[0][1]], r=.05); b.head_at, b.head_r = [hx, hy, 0], .12
    b.ell("thorax", *thorax, "@body", k=.02, hair=hair, wet=wet); b.ell("head", *head, "@head", k=.015, bone="head", wet=wet); b.eye([hx + hr[0] * .15, hy + hr[1] * .2, hr[2] * .85], [eye, eye * 1.15, eye * .8])
    if neck: b.sweep("neck", neck, "@head", k=.012, wet=wet)
    b.sweep("abdomen", abd, "@abdomen", bones=["abdomen"], k=.012, hair=hair, wet=wet)
    b.antenna(**{"kind": "thread", "pts": ant, "r": .008, "color": "@ant", "n": 30, "wave": 8, **(ant_kw or {})})
    b.mandible([[hx + hr[0] * .6, hy - hr[1] * .5, hr[2] * .4], [hx + hr[0] * 1.1, hy - hr[1] * .8, hr[2] * .35], [hx + hr[0] * 1.2, hy - hr[1] * .9, .004]], .014, "@head")
    b.legs(six((tx + tr[0] * .5, tx, tx - tr[0] * .5), ty - tr[1] * .7, (tr[2] * .5,) * 3, [tuple(v * legs for v in l) for l in ((.14, .15, .1), (.15, .16, .11), (.17, .19, .12))], [(.016 * r, .011 * r, .008 * r)] * 3, yaws=(45, -5, -40), rise=(35, 36, 36)), speed=1.4, swing=10, lift=10)
    o = root or [tx, ty + tr[1] * .75, tr[2] * .6]; span = rot_axis(rot_y([-1, 0, 0], turn), [0, 0, 1], fall); o2 = add(o, [-.05, -.012, -.006])
    b.wingbones("wing", o, deg=45, speed=7, spread=[0, 75, 0]); b.wingbones("hwing", o2, deg=45, speed=7, phase=.6, spread=[0, 70, 0])
    net = LONGV + [([[.13 * (1 - abs(t - .55)), t], [-.15 * (1 - abs(t - .5)), t + .02]], .006) for t in (.2 + .7 * k / max(1, rungs) for k in range(rungs))]
    b.fore = Plane(o, rot_y([0, *roof], turn), span, s)
    clear_wing(b, "hindWing", Plane(o2, rot_y([0, *roof], turn), rot_y(span, 2), s * hind), outline, "@wing", "hwingL", veins=LONGV, vein_col="@vein", rim=.01, chord=chord * .9)
    clear_wing(b, "foreWing", b.fore, outline, "@wing", "wingL", veins=net, vein_col="@vein", rim=.01, chord=chord, stig=stig)
    return b


def blots(b, spots, color, chord=1.0):
    """dark spots on the forewings: (x, y, rx, ry) in the wing's plane"""
    for i, (x, y, rx, ry) in enumerate(spots): b.sheet(f"blot{i}", b.fore, ellipse([x * chord, y], rx, ry, 12), color, "wingL", lift=.0032)


@sp("others/stonefly", "others/mayfly", small=["europe", "north", "northamerica"])
def stonefly():
    b = netwing("stonefly", .024, {"body": "#4a3a28", "head": "#3a2e20", "eye": "#15110c", "abdomen": "#6a5434", "ant": "#2e251b", "leg": "#5a4630", "wing": "#9a8a6a", "vein": "#4a3c28", "mark": "#d8a840"},
                f"A STONEFLY {DAY}, Perla, 24 mm, of cold clean streams: flat and brown, its four wings FOLDED FLAT one over another along the back, TWO LONG TAILS behind and two long feelers before, a yellow line down the shield. The young one lives three years under the stones and dies if the water fouls; the grown one creeps on the bank, flies badly, and is the angler's best fly.",
                [{"name": "brown"}, {"name": "brown"}, {"name": "yellow Sally", "scale": .5, "body": "#b8a83a", "head": "#a89a34", "abdomen": "#c0b048", "wing": "#d0cc88", "vein": "#9a9440", "leg": "#a89c40", "ant": "#8a8038"}],
                y=.1, thorax=([.2, .1, 0], [.15, .045, .075]), head=([.4, .1, 0], [.06, .035, .08]), eye=.022, abd=[[.08, .09, 0, .065, .6], [-.2, .09, 0, .07, .6], [-.42, .085, 0, .05, .6], [-.5, .085, 0, .02, .6]], ant=[[.45, .11, .04], [.6, .14, .12], [.85, .15, .25], [1.05, .13, .36]], s=.98, chord=.62, roof=(-.14, 1), turn=-1, fall=1, root=[.17, .155, .105], rungs=8, r=1.3, wet=.45)
    b.ell("shield", [.29, .115, 0], [.055, .035, .08], "@body", k=.01, wet=.45); b.line("yellow", [[.43, .137, 0], [.34, .152, 0], [.24, .152, 0]], .012, "@mark"); b.cerci([[-.47, .085, .02], [-.65, .1, .07], [-.9, .11, .16]], .009, "@ant"); return b


@sp("others/alderfly", "others/stonefly", small=["europe", "north", "northamerica"])
def alderfly():
    return netwing("alderfly", .014, {"body": "#211b17", "head": "#1c1714", "eye": "#0e0b0a", "abdomen": "#2a221c", "ant": "#15110f", "leg": "#2e251e", "wing": "#6a5440", "vein": "#241a12"},
                   f"THE ALDERFLY {DAY}, Sialis lutaria, 14 mm: sooty black, with broad SMOKE-BROWN WINGS strongly veined in black, held like a steep tent over the back. In May it sits by hundreds on the alders and rails beside slow water, too lazy to fly, and lays its eggs on the reeds in neat black slabs of hundreds.", [{"name": "sooty"}],
                   thorax=([.2, .17, 0], [.15, .08, .08]), head=([.39, .16, 0], [.065, .05, .085]), eye=.03, abd=[[.08, .16, 0, .07, 1], [-.15, .15, 0, .075, 1], [-.36, .14, 0, .05, 1], [-.44, .14, 0, .015, 1]], ant=[[.44, .19, .03], [.58, .26, .1], [.78, .28, .2], [.92, .25, .28]], ant_kw={"r": .012, "n": 20}, s=1.12, chord=1.15, roof=(-.75, .66), turn=1, fall=-4, root=[.17, .25, .035], rungs=9, r=1.5)


@sp("others/snakefly", "others/alderfly", small=["europe", "mediterranean", "northamerica"])
def snakefly():
    return netwing("snakefly", .016, {"body": "#1e1a17", "head": "#171412", "eye": "#3a2a1a", "abdomen": "#241e1a", "ant": "#5a4630", "leg": "#8a6a3a", "wing": "#ced2cc", "vein": "#4a4034", "stig": "#4a2e1a"},
                   f"A SNAKEFLY {DAY}, Raphidia, 16 mm: the thorax's first ring is drawn out into a LONG NECK, and on it the flat glossy head is LIFTED LIKE A SNAKE'S about to strike; clear netted wings with a dark mark near each tip, roofed over the back. It strikes at aphids just so. A living fossil of the time of the dinosaurs, in oak and pine. The hen trails a long laying tube.",
                   [{"name": "black"}], thorax=([.1, .17, 0], [.13, .075, .065]), neck=[[.16, .18, 0, .045, 1], [.26, .235, 0, .03, 1], [.36, .3, 0, .028, 1], [.4, .315, 0, .025, 1]], head=([.47, .32, 0], [.085, .035, .055]), eye=.024, abd=[[.0, .165, 0, .055, 1], [-.2, .15, 0, .06, 1], [-.4, .14, 0, .035, 1], [-.47, .14, 0, .012, 1]],
                   ant=[[.53, .33, .02], [.62, .37, .07], [.72, .38, .13], [.8, .36, .17]], s=.95, chord=.85, roof=(-.9, .5), root=[.1, .24, .035], rungs=7, stig=([.1, .78], .03, .07, 0, "@stig"), wet=.6)


@sp("others/caddisfly", "others/snakefly", small=["europe", "north", "northamerica", "japan"])
def caddisfly():
    b = netwing("caddisfly", .015, {"body": "#5a4226", "head": "#5a4428", "eye": "#15100b", "abdomen": "#6a5434", "ant": "#4a3824", "leg": "#8a6a40", "wing": "#8a6a40", "vein": "#5e4528", "mark": "#3a2a1a", "pale": "#c8ac78"},
                f"A CADDISFLY {DAY}, Limnephilus, 15 mm, the fisherman's sedge: like a small brown moth, but its wings are HAIRY, not scaled, held as a STEEP NARROW ROOF, and the feelers stretch forward as long as the wings. It dances over the river at dusk. Its young builds itself a case of sand, twigs or snail shells and drags it along the stream bed.", [{"name": "cinnamon"}, {"name": "cinnamon"}, {"name": "grey", "wing": "#7a7264", "body": "#4a4238", "vein": "#544c40", "pale": "#b0a894"}],
                thorax=([.2, .17, 0], [.13, .08, .075]), head=([.37, .16, 0], [.055, .055, .065]), eye=.028, abd=[[.08, .16, 0, .065, 1], [-.15, .15, 0, .065, 1], [-.36, .14, 0, .04, 1], [-.42, .14, 0, .015, 1]], ant=[[.41, .2, .02], [.6, .28, .07], [.95, .33, .16], [1.3, .3, .26]], ant_kw={"n": 44}, s=1.05, chord=1.05, roof=(-.9, .42), root=[.18, .25, .03], rungs=0, legs=1.15, r=1.1, hair=.6)
    for i in range(9): b.hair(f"hair{i}", b.on_ell([.2, .17, 0], [.13, .08, .075], (-.6 + .15 * i, .9, .5)), [-.4, 1, .5], .035, .004, "@pale", mirror=True)
    blots(b, ((.05, .45, .022, .07), (-.06, .62, .025, .05), (.04, .82, .03, .05)), "@mark"); b.sheet("pale", b.fore, ellipse([-.02, .74], .025, .04, 10), "@pale", "wingL", lift=.0036)
    return b


@sp("others/scorpionfly", "others/caddisfly", small=["europe", "north", "northamerica", "japan"])
def scorpionfly():
    b = netwing("scorpionfly", .016, {"body": "#2e241a", "head": "#8a4a26", "eye": "#15100c", "abdomen": "#c8a030", "ant": "#1e1814", "leg": "#c89a50", "wing": "#d2d0c0", "vein": "#6a5e48", "blot": "#3a2e24", "tail": "#b0431e", "ring": "#2e2218"},
                f"THE SCORPIONFLY {DAY}, Panorpa communis, 16 mm: a LONG BEAK of a face pointing straight down, four wings blotched black held out flat, and the cock's abdomen bent up over his back to end in a RED BULB WITH PINCERS, for all the world a scorpion's sting. It is harmless; he holds his lady with it, and brings her a fly stolen out of a spider's web.",
                [{"name": "male"}, {"name": "female", "params": {"male": False}}], params={"male": True}, y=.2, thorax=([.2, .21, 0], [.12, .075, .07]), head=([.35, .2, 0], [.045, .05, .055]), eye=.03,
                abd=[[.1, .2, 0, .055, 1], [-.08, .19, 0, .055, 1], [-.24, .18, 0, .046, 1], [-.36, .2, 0, .034, 1], [-.42, .26, 0, .024, 1], [-.41, .32, 0, .018, 1]], ant=[[.38, .24, .02], [.55, .34, .08], [.8, .4, .18], [1.0, .38, .28]], s=1.0, chord=.72, roof=(-.12, 1), turn=26, fall=3, root=[.18, .275, .05], rungs=5, legs=1.3)
    b.horn("beak", [[.36, .19, 0, .036], [.38, .13, 0, .024], [.395, .07, 0, .018], [.4, .05, 0, 0]], "@head", bone="head", sides=8); q = b.ell("bulb", [-.37, .35, 0], [.05, .032, .035], "@tail", k=.008, bone="abdomen", wet=.6); q["when"] = "male"
    b.horn("pincer", [[-.33, .355, .018, .012], [-.29, .36, .024, .008], [-.265, .36, .008, 0]], "@tail", bone="abdomen", mirror=True, sides=5)["when"] = "male"
    for i, x in enumerate((.02, -.09, -.2)): b.band(f"ring{i}", x + .02, x - .02, .19, .09, .09, "@ring", kc=.006, bone="abdomen")
    blots(b, ((.0, .93, .07, .07), (.0, .66, .09, .028), (-.05, .42, .04, .03), (.06, .5, .025, .03)), "@blot", .85); return b


@sp("others/antlion", "others/scorpionfly", small=["mediterranean", "neareast", "nile", "africa", "northamerica", "india"])
def antlion():
    b = netwing("antlion", .036, {"body": "#4a4036", "head": "#3a322a", "eye": "#7a6a4a", "abdomen": "#5a4e42", "ant": "#1e1a16", "leg": "#8a7250", "wing": "#d6d4c8", "vein": "#6a604e", "blot": "#3e342a", "ring": "#a8946a"},
                f"THE ANTLION {DAY}, Palpares and Myrmeleon, grown, 36 mm, wings to 8 cm across: like a dragonfly that has taken to the night, but soft and fluttering, its thick feelers CLUBBED, the wings long, netted, SPOTTED BROWN and roofed over a thin body. Its young is the lion: a fat grub with sickle jaws that sits at the bottom of a funnel of fine sand and throws grains at the ants that slide in.",
                [{"name": "spotted"}, {"name": "spotted"}, {"name": "plain", "blot": "#c8c4b4"}], y=.13, thorax=([.27, .14, 0], [.11, .06, .055]), head=([.42, .14, 0], [.045, .045, .055]), eye=.032, abd=[[.18, .13, 0, .035, 1], [-.1, .12, 0, .028, 1], [-.4, .11, 0, .026, 1], [-.55, .11, 0, .012, 1]], ant=[[.45, .17, .02], [.5, .23, .06], [.57, .26, .1], [.62, .25, .13]],
                ant_kw={"kind": "club", "r": .01, "n": 12, "club": 4, "cr": .02}, s=1.02, chord=.75, roof=(-.8, .6), root=[.26, .2, .03], rungs=12, legs=.75)
    for i, x in enumerate((.05, -.1, -.25, -.4)): b.band(f"ring{i}", x + .012, x - .012, .12, .06, .06, "@ring", kc=.005, bone="abdomen")
    blots(b, ((.05, .3, .02, .025), (-.03, .4, .025, .022), (.06, .5, .025, .025), (-.05, .6, .03, .025), (.06, .72, .03, .022), (-.03, .8, .03, .022), (.05, .9, .03, .02)), "@blot", .9); return b


LEAF = [[.18, .0], [.14, .1], [.04, .19], [-.1, .235], [-.24, .235], [-.33, .2], [-.37, .15], [-.45, .11], [-.52, .05], [-.55, .0]]   # (the abdomen's outline: x, half width)
@sp("others/leaf-insect", "others/stick-insect", small=["seasia", "india", "oceania"])
def leaf_insect():
    b = WBug("leaf-insect", .08, {"body": "#6aa53a", "abdomen": "#72ae3e", "head": "#68a038", "eye": "#3a2a16", "ant": "#7a9a44", "leg": "#6ca63a", "rib": "#a6cc64", "brown": "#8a6a2c", "vein": "#58902e"}, f"A LEAF INSECT {DAY}, Phyllium, of the forests from Ceylon to the Fijis, 8 cm: a stick insect that has become a LEAF -- the abdomen broad and thin as paper with a MIDRIB and side veins, edges nibbled brown, every thigh and shin "
             "widened to a leaflet. It sways as it walks, as if a breeze were stirring it, and its eggs look like seeds. Coats: green, yellowing, autumn brown." + TAIL, coats=[{"name": "green"}, {"name": "green"}, {"name": "yellowing", "body": "#b8b040", "abdomen": "#c0b848", "head": "#b0a83c", "leg": "#b8b040", "rib": "#dcd88a", "vein": "#98902e"}, {"name": "autumn", "body": "#8a6432", "abdomen": "#946c36", "head": "#84602e", "leg": "#8a6432", "rib": "#b89050", "vein": "#6a4a20"}], legLen=.3, tris=(9000, 2400))
    y = .13; b.trunk(body=[.25, y], head=[.4, y], abdomen=[.16, y], r=.04, head_yaw=3, breathe=2); b.head_at, b.head_r = [.45, y, 0], .07
    b.ell("thorax", [.27, y, 0], [.15, .024, .05], "@body", k=.015); b.ell("collar", [.37, y, 0], [.05, .026, .045], "@body", k=.012); b.ell("head", [.45, y, 0], [.05, .028, .035], "@head", k=.012, bone="head"); b.eye([.465, y + .01, .028], [.011, .012, .01]); b.antenna("beads", [[.49, y + .01, .015], [.52, y + .02, .03], [.545, y + .02, .04]], .006, "@ant", n=6)
    b.sweep("midbody", [[.18, y, 0, .035, .7], [-.1, y, 0, .034, .6], [-.4, y, 0, .022, .5], [-.55, y, 0, .006, .5]], "@abdomen", bones=["abdomen"], k=.01)
    leaf = Plane([0, y, 0], [1, 0, 0], [0, .1, 1], 1.0); rim = smooth_outline(LEAF, 4)
    b.sheet("leaf", leaf, rim, "@abdomen", "abdomen", thick=.006, n=40, across=4); b.line("midrib", [[.2, y + .03, 0], [-.54, y + .012, 0]], .006, "@rib", bone="abdomen")
    for i, (x, z) in enumerate(((.07, .165), (-.03, .21), (-.13, .225), (-.23, .225), (-.32, .19), (-.4, .12))): b.sheet(f"rib{i}", leaf, strip([[x + .07, .02], [x + .04, z * .5], [x, z * .96]], .006, .003), "@vein", "abdomen", lift=.005)
    for i, (x, z) in enumerate(((-.3, .205), (-.36, .15), (.1, .135))): b.sheet(f"nibble{i}", leaf, ellipse([x, z * .97], .025, .014, 10), "@brown", "abdomen", lift=.0055)
    L = [leg_spec([.36, y - .01, .03], 52, .17, .14, .07, .009, .007, .005, rise=12), leg_spec([.27, y - .01, .04], 8, .15, .15, .07, .009, .007, .005, rise=18), leg_spec([.2, y - .01, .04], -38, .19, .18, .08, .009, .007, .005, rise=18)]; b.legs(L, speed=.8, swing=7, lift=7)
    for i, l in enumerate(L):
        for bone, p, q, w in (("femur", l["hip"], l["knee"], .034), ("tibia", l["knee"], l["ankle"], .018)):
            d = nrm(sub(q, p)); n = norm(sub(q, p)); side = nrm(cross(d, [0, 1, 0])); b.sheet(f"{bone}Leaf{i}", Plane(p, side, d, n), [[0, .12], [w / n * 1.1, .3], [w / n * 1.3, .6], [w / n * .5, .95], [0, 1.0], [-w / n * .6, .9], [-w / n, .55], [-w / n * .5, .2]], "@leg", f"{bone}{i}L", thick=.005, n=14)
    return b


# ---- bugs and flies ------------------------------------------------------------------------------------------------------
@sp("others/assassin-bug", "others/shield-bug", small=["mediterranean", "africa", "southamerica", "mesoamerica", "northamerica", "india"])
def assassin_bug():
    b = WBug("assassin-bug", .02, {"body": "#1c1614", "red": "#c8321e", "head": "#171211", "eye": "#3a1a12", "wing": "#2a201c", "membrane": "#4a3c34", "leg": "#1c1614", "ant": "#1a1412", "beak": "#2a1a14"}, f"AN ASSASSIN BUG {DAY}, Rhynocoris, 2 cm: black and RED, a narrow long head on a neck, a stout CURVED BEAK beneath it like a bent needle, long legs, the abdomen spreading out beyond the wings in a red-and-black checkered rim. It stabs bees on the flower and sucks "
             "them out. Coat: the kissing bug of South America, brown with an orange-barred rim, that bites sleepers about the lips in old adobe houses and leaves Chagas' disease." + TAIL, coats=[{"name": "red and black"}, {"name": "red and black"}, {"name": "kissing bug", "red": "#d8863a", "body": "#3a2a1e", "wing": "#4a382a", "head": "#2e2018", "leg": "#3a281c"}], legLen=.45, tris=(12000, 2800))
    y = .2; b.trunk(body=[.15, y], head=[.28, y], r=.08); b.head_at, b.head_r = [.4, y, 0], .12
    b.ell("belly", [-.17, .18, 0], [.32, .05, .15], "@body", k=.02); b.ell("rimPlate", [-.17, .2, 0], [.33, .025, .19], "@red", k=.01, wet=.4)
    for i, t in enumerate((.1, -.03, -.16, -.29, -.42)): b.spot(f"check{i}", [t, .205, .19 * math.sqrt(max(0, 1 - ((t + .17) / .33) ** 2))], None, "@body", rr=[.03, .04, .06], mirror=True, kc=.004)
    b.ell("pronotum", [.12, .235, 0], [.11, .07, .12], "@body", k=.02, wet=.4); b.ell("collar", [.23, .225, 0], [.05, .045, .06], "@red", k=.015, wet=.4); b.ell("scutellum", [-.0, .255, 0], [.06, .03, .05], "@red", k=.012)
    b.ell("wing", [-.16, .232, .035], [.24, .018, .09], "@wing", k=.008, mirror=True, wet=.3); b.ell("membrane", [-.37, .222, .01], [.13, .016, .09], "@membrane", k=.008, mirror=True, wet=.6)
    b.sweep("head", [[.24, .215, 0, .035, 1], [.31, .215, 0, .03, 1], [.38, .22, 0, .042, 1], [.46, .215, 0, .03, 1], [.5, .205, 0, .016, 1]], "@head", bones=["head"], k=.01, wet=.5); b.eye([.385, .23, .038], [.024, .028, .02]); b.rostrum([[.49, .2, 0], [.51, .16, 0], [.47, .115, 0], [.38, .11, 0], [.3, .135, 0]], .02, "@beak")
    b.antenna("thread", [[.46, .235, .02], [.56, .36, .08], [.72, .36, .16], [.9, .28, .25]], .008, "@ant", n=16); b.legs(six((.2, .08, -.02), .17, (.06, .08, .08), [(.19, .2, .09), (.19, .21, .1), (.26, .3, .13)], [(.027, .014, .009), (.02, .013, .009), (.02, .013, .009)], yaws=(50, 0, -42), rise=(38, 38, 40)), speed=1.3, swing=12, lift=12)
    return b


@sp("others/leafhopper", "others/assassin-bug", small=["northamerica", "europe", "mesoamerica", "seasia"])
def leafhopper():
    b = WBug("leafhopper", .0085, {"body": "#e0c83a", "head": "#e0c83a", "eye": "#2a1c14", "wing": "#d83a2c", "stripe": "#2a78b8", "leg": "#e0c44a", "ant": "#8a7a3a", "black": "#15130f"}, f"THE CANDY-STRIPED LEAFHOPPER {DAY}, Graphocephala coccinea, 8.5 mm: a WEDGE of a bug, blunt-pointed in front, the wings folded as a tent, painted in STRIPES OF SCARLET AND BLUE over a yellow body, a black line round the snout. It walks sideways round the stem out of sight, and shoots off "
             "like a cork on its spined hind legs. Coat: the green leafhopper of European meadows." + TAIL, coats=[{"name": "red and blue"}, {"name": "red and blue"}, {"name": "green leafhopper", "wing": "#4aa23e", "stripe": "#4aa23e", "body": "#c8cc4a", "head": "#d0cc4a"}], legLen=.35, tris=(11000, 2600))
    y = .14; b.trunk(body=[.2, y], head=[.34, y], r=.08); b.head_at, b.head_r = [.4, y, 0], .12
    b.ell("belly", [-.05, .12, 0], [.4, .07, .1], "@body", k=.02); b.ell("pronotum", [.24, .17, 0], [.11, .075, .14], "@wing", k=.02, wet=.5); b.ell("head", [.36, .16, 0], [.12, .055, .125], "@head", k=.02, bone="head", wet=.4); b.eye([.33, .17, .118], [.035, .035, .025]); b.line("snout", [[.38, .15, .125], [.45, .145, .08], [.482, .145, 0]], .012, "@black", bone="head", mirror=True)
    b.sweep("tegmen", [[.2, .16, .055, .07, 1.1], [.0, .155, .052, .075, 1.15], [-.25, .145, .042, .06, 1.2], [-.45, .135, .025, .035, 1.2], [-.5, .13, .02, .01, 1.2]], "@wing", k=.008, mirror=True, wet=.5)
    for i, (a, w) in enumerate(((20, .016), (62, .018))):
        pts = [[x, .155 + r * 1.1 * math.cos(math.radians(a)), z + r * math.sin(math.radians(a))] for x, z, r in ((.17, .055, .072), (.0, .052, .075), (-.2, .045, .065), (-.36, .034, .048))]; b.line(f"stripe{i}", pts, w, "@stripe", mirror=True)
    b.line("pronStripe", [[.33, .225, .06], [.24, .235, .065], [.15, .23, .06]], .016, "@stripe", mirror=True); b.antenna("bristle", [[.43, .15, .07], [.52, .18, .11], [.62, .19, .17]], .007, "@ant", n=6)
    b.legs(six((.24, .15, .05), .1, (.06, .07, .07), [(.08, .09, .07), (.09, .1, .07), (.14, .22, .1)], [(.016, .011, .008), (.016, .011, .008), (.022, .012, .008)], yaws=(45, 0, -55), rise=(25, 25, 45), extra=({}, {}, {"spines": 7, "spine_len": .03})), speed=1.5, swing=10, lift=10); return b


@sp("others/tsetse-fly", "others/horsefly", small=["africa"])
def tsetse_fly():
    b = flies.dipteran("tsetse-fly", .012, {"thorax": "#6a5638", "abdomen": "#8a6a3a", "head": "#5a4a34", "eye": "#3a2018", "ant": "#3a2e20", "mouth": "#1e1712", "haltere": "#c8b080", "calypter": "#c8b890", "seta": "#1a1510", "leg": "#b0884a", "wing": "#8e8468", "vein": "#3e3222", "ring": "#33261a", "stripe": "#3a2e20"},
                       f"THE TSETSE FLY {DAY}, Glossina, 12 mm, of Africa between the deserts: grey-brown, at rest its wings FOLDED ONE OVER THE OTHER LIKE SCISSORS and reaching past the tail, and a stiff PROBOSCIS straight out before the head. Both sexes drink blood. It carries sleeping sickness, and nagana, which kills horses and cattle; whole lands stayed without plough and cavalry because of it.",
                       coats=[{"name": "savanna"}, {"name": "riverine, dark", "thorax": "#3e3226", "abdomen": "#3a2c20", "leg": "#7a5a34"}], head=([.4, .24, 0], [.06, .095, .12]), eye=([.395, .255, .085], [.055, .09, .045]), thorax=([.2, .24, 0], [.15, .12, .125]), abdomen=([-.17, .2, 0], [.26, .1, .135]), legs=flies.fly_legs(), ws=.9, wing_out=4, wing_y=.35, wing_lean=5, proboscis=None, hair=.3)
    b.horn("proboscis", [[.43, .17, 0, .022], [.5, .165, 0, .018], [.56, .165, 0, .01], [.66, .17, 0, .008], [.67, .17, 0, 0]], "@mouth", bone="head", sides=7); b.horn("palps", [[.45, .185, .01, .01], [.55, .18, .012, .01], [.64, .182, .012, 0]], "@ant", bone="head", mirror=True, sides=5)
    for i, x in enumerate((-.06, -.17, -.28)): b.spot(f"bar{i}", [x, .28, .07], None, "@ring", rr=[.032, .05, .055], bone="abdomen", mirror=True)
    b.line("thStripe", [[.32, .33, .04], [.2, .358, .045], [.08, .33, .04]], .014, "@stripe", mirror=True); return b


@sp("others/silverfish", "others/earwig", small=["europe", "mediterranean", "neareast", "northamerica"])
def silverfish():
    b = Bug("silverfish", .012, {"body": "#a8b0b4", "ring": "#7e878c", "head": "#a0a8ac", "eye": "#15130f", "ant": "#b8ac94", "leg": "#c0b8a4"}, f"THE SILVERFISH {DAY}, Lepisma saccharina, 12 mm, older than all winged insects: a flat CARROT of a body covered in silver scales, two long feelers before and THREE LONG BRISTLES behind. It runs out of the bath-room crack at night with the wriggle of a fish, eats the glue out of book bindings and lives eight years. "
            "Coats: silver; the brown-mottled firebrat of bakers' ovens." + TAIL, coats=[{"name": "silver"}, {"name": "silver"}, {"name": "firebrat", "body": "#a8956c", "ring": "#4e3e28", "head": "#8a7650"}], legLen=.3, tris=(10000, 2400))
    y = .07; b.trunk(body=[.25, y], head=[.36, y], abdomen=[.1, y], r=.05); b.head_at, b.head_r = [.42, y, 0], .1
    b.ell("head", [.41, .07, 0], [.06, .042, .075], "@head", k=.012, bone="head", wet=.7); b.eye([.42, .085, .062], [.012, .012, .01])
    b.segments([(.34, .075, .105, .05), (.2, .08, .125, .058), (.0, .075, .115, .052), (-.25, .065, .08, .04), (-.44, .055, .04, .025)], "@body", 12, ring="@ring", overlap=.5, k=.006, wet=.85)
    b.antenna("thread", [[.45, .08, .03], [.6, .1, .12], [.8, .09, .26], [.98, .07, .36]], .007, "@ant", n=36, wave=10); b.cerci([[-.44, .055, .02], [-.58, .055, .14], [-.72, .05, .3]], .008, "@ant"); b.horn("tail", [[-.43, .055, 0, .009], [-.65, .055, 0, .006], [-.92, .05, 0, 0]], "@ant", bone="abdomen", sides=5)
    b.legs(six((.34, .25, .16), .05, (.06, .07, .07), [(.08, .08, .06), (.09, .09, .07), (.1, .1, .08)], [(.022, .013, .008)] * 3, yaws=(40, 0, -40), rise=(15, 15, 15)), speed=3.0, swing=14, lift=8); return b


# ---- looks ---------------------------------------------------------------------------------------------------------------
@row("others/silverfish", "bristletail", "Machilis, 15 mm, of mossy rocks and sea cliffs: HUMP-BACKED, mottled brown and gold, great eyes that meet on the brow, and the MIDDLE TAIL far longer than the two beside it; it springs a hand's breadth by slapping the ground with its tail", 1.25, dict(small=["north", "europe", "mediterranean"]), body="#7a6444", ring="#3e3020", head="#6a5638", ant="#5a4630", leg="#a88e5e", eye="#2a2420")
def bristletail(d):
    S = .012; e = of(d, "eye"); e["c"], e["r"] = [.43 * S, .1 * S, .025 * S], [.028 * S, .026 * S, .026 * S]
    for s in d["sculpt"]["shape"]:
        if s["type"] == "ell" and not s.get("op") and s["id"] not in ("head", "eye") and "c" in s and s.get("bone") in ("body", "abdomen", None):
            x = s["c"][0] / S; up = max(0, 1 - ((x - .2) / .28) ** 2); s["c"][1] += .035 * S * up; s["r"][1] *= 1 + .8 * up; s["r"][2] *= .82
        if s["id"].startswith("cerc"):
            for p in s["pts"]: p[2] *= .5; p[0] = (p[0] / S * .8 - .09) * S
        if s["id"] == "tail": s["pts"][1][0] *= 1.25; s["pts"][2][0] *= 1.4


@row("others/shield-bug", "jewel bug", "a metallic shield-backed bug, Chrysocoris, 15 mm, of India to New Guinea: the shield on its back has grown over the WHOLE ABDOMEN, one unbroken dome of GREEN AND GOLD FIRE with blue-black spots; they sit in clusters on a leaf like a dropped brooch", 1.15, dict(small=["india", "seasia", "china", "oceania", "australia"]), body="#17875a", pronotum="#1e9a5e", scut="#1e9c56", membrane="#17875a", head="#1a7f6a", edge="#c8763a", leg="#1a5a6a", ant="#1a2a34", antTip="#1a2a34", under="#c8763a", eye="#2a1610", spot="#16204a")
def jewel_bug(d):
    S = .013; less(d, "scutTip", "membrane"); q = of(d, "scutellum"); q["c"], q["r"], q["wet"] = [-.12 * S, .15 * S, 0], [.35 * S, .1 * S, .235 * S], 1.0; of(d, "pronotum")["wet"] = of(d, "abdomen")["wet"] = of(d, "head")["wet"] = 1.0
    for i, (x, z, r) in enumerate(((.08, .09, .045), (-.08, .0, .045), (-.1, .14, .045), (-.25, .07, .045), (-.27, .17, .035), (-.4, .0, .04))): laid(d, S, f"dot{i}", [x, .23, z], [r, .1, r * .9], "@spot", kc=.006, mirror=z > 0)
    for i, z in enumerate((.06, .16)): laid(d, S, f"pronDot{i}", [.19, .22, z], [.035, .06, .035], "@spot", kc=.006, mirror=True)


@row("others/grasshopper", "groundhopper", "Tetrix, the pygmy grasshopper, 10 mm, of bare damp ground: the SHIELD DRAWN BACK IN A LONG POINT over the whole abdomen like a roof, the wings mere scales, mottled grey and earth, each one different; it eats moss and swims", .42, dict(small=["europe", "north", "northamerica", "seasia"]), body="#6a5a44", pron="#7a684e", head="#6e5e48", abdomen="#4e4232", leg="#6a5a44", femur="#75644a", knee="#2e261c", tegmen="#5a4c3a", vein="#3e3426", keel="#a8946e", eye="#2a2018", ant="#4a3e2e")
def groundhopper(d):
    less(d, "tegmen", "fan"); p = of(d, "pronotum"); S = p["r"][0]; c = p["c"]; k = of(d, "abdomen")["pts"]; end = k[-1]
    d["sculpt"]["shape"].append({"id": "roof", "type": "sweep", "pts": [[c[0], c[1] + p["r"][1] * .35, 0, p["r"][2] * .95, .8], [(c[0] + end[0]) / 2, (c[1] + end[1]) / 2 + p["r"][1] * .75, 0, p["r"][2] * .75, .6], [end[0], end[1] + p["r"][1] * .45, 0, p["r"][2] * .2, .8], [end[0] - S * .3, end[1] + p["r"][1] * .4, 0, p["r"][2] * .05, 1]], "k": p.get("k", .0005), "color": "@pron", "bone": "body"})


@row("others/fly", "botfly", "the human botfly, Dermatobia hominis, 15 mm, of America's warm forests: stout as a bee, a BLUE-BLACK SHINING abdomen, orange face and legs, no mouth at all; it glues its eggs to a mosquito, and they hatch into the skin of whoever the mosquito bites", 2.1, dict(small=["mesoamerica", "southamerica"]), thorax="#4a5660", stripe="#2a343c", abdomen="#1e3a66", side="#1e3a66", midline="#15284a", head="#c8863a", face="#e0a850", eye="#8a2c1c", leg="#d08a3a", ant="#e0a040", mouth="#c8863a", wing="#9a8e78", calypter="#b0a084")
def botfly(d):
    less(d, "proboscis", "labellum", "ring"); a = of(d, "abdomen"); a["r"] = [a["r"][0] * .95, a["r"][1] * 1.3, a["r"][2] * 1.22]; a["wet"] = 1.0; a.pop("hair", None); t = of(d, "thorax"); t["r"] = [v * 1.12 for v in t["r"]]; t["hair"] = .8


if __name__ == "__main__": main()
