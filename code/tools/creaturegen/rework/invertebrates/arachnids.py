# arachnids.py (2027-01-01): SPIDERS and their kin on ../insects/insectlib.py: `spider`, one plan (a shield with eight eyes, fangs and
# feelers, a stalk, the abdomen; eight legs) from a few numbers of each; the camel spider, the sea spider, and the pseudoscorpion, a look of
# the scorpion. Body 1 long (feelers and legs not counted), x forward, y up, z left.
#   python3 rework/invertebrates/arachnids.py [names]
from ivlib import *
from insectlib import *                                                # noqa: E402,F403
from bugs import eight                                                 # noqa: E402
TAIL = f" Written by {BY} on insects/insectlib.py."


def spider(name, L, colors, about, coats, *, y=.25, shield=(.18, .09, .16), abdomen=(-.24, .0, .3, .22, .22), eyes=((.025, .035, .05), (.02, .09, .05)), fang=.1, legs, yaws=(58, 18, -22, -55), rise=(45, 45, 42, 42), r=.03, yaw2=(8, 4, -4, -8), yaw3=(5, 0, 0, -5), col=None, spines=0, hair=.0, wet=.2, variants=None, params=None, palp=.16, tris=(13000, 3000), legLen=.6):
    """shield (half length, height, width) about x .28; abdomen (x, y over the shield's middle, half length, height, width); eyes [(r, z, up)]:
    the front row; legs: each one's (thigh, shin, foot)"""
    b = Bug(name, L, colors, about + TAIL, coats=coats, variants=variants, params=params, legLen=legLen, tris=tris); sl, sh, sw = shield; ax, ay, al, ah, aw = abdomen; kw = {"wet": wet, **({"hair": hair} if hair else {})}; X = .28
    b.trunk(body=[X, y], head=[X + sl * .6, y], abdomen=[X - sl * .9, y], r=.08, head_yaw=0); b.head_at, b.head_r = [X + sl, y, 0], .14
    b.ell("carapace", [X, y, 0], [sl, sh, sw], "@carapace", k=.02, **kw); b.ell("brow", [X + sl * .6, y + sh * .25, 0], [sl * .45, sh * .85, sw * .68], "@carapace", k=.02, **kw); b.ell("sternum", [X, y - sh * .6, 0], [sl * .75, sh * .5, sw * .6], "@under", k=.02)
    b.ell("stalk", [X - sl, y, 0], [.05, .03, .03], "@under", k=.01); b.ell("abdomen", [ax, y + ay, 0], [al, ah, aw], "@abdomen", k=.015, bone="abdomen", **kw); b.ell("spinneret", [ax - al * .97, y + ay - ah * .25, .018], [.035, .018, .016], "@abdomen", k=.008, bone="abdomen", mirror=True)
    for i, (er, ez, up) in enumerate(eyes): b.ell(f"eye{i}", [X + sl * (1.0 - 1.2 * ez), y + sh * .25 + up, ez], [er] * 3, "@eye", k=.002, bone="head", mirror=True, wet=1.0)
    for i, (x, z) in enumerate(((.62, .07), (.42, .09))): b.ell(f"eyeB{i}", b.on_ell([X + sl * .6, y + sh * .25, 0], [sl * .45, sh * .85, sw * .68], (x - .3, .9, z * 6)), [.014] * 3, "@eye", k=.002, bone="head", mirror=True, wet=1.0)
    f = X + sl * .95; b.ell("jaw", [f, y - sh * .55, .035], [fang * .45, fang * .75, .035], "@jaw", k=.01, bone="head", mirror=True, wet=.5); b.horn("fang", [[f + .01, y - sh * .55 - fang * .6, .04, .014], [f + .03, y - sh * .55 - fang * 1.0, .03, .01], [f + .01, y - sh * .55 - fang * 1.3, .012, 0]], "@fang", bone="head", mirror=True, sides=6, wet=.9)
    b.horn("palp", [[f - .03, y - .02, sw * .5, .022], [f + palp * .6, y + palp * .35, sw * .7, .02], [f + palp, y - palp * .2, sw * .7, .022], [f + palp * 1.15, y - palp * .7, sw * .6, .016], [f + palp * 1.2, y - palp * .8, sw * .58, 0]], "@leg", bone="head", mirror=True, sides=7)
    S = eight([(X + sl * k, y - sh * .25, sw * w) for k, w in ((.5, .7), (.12, .85), (-.25, .85), (-.6, .7))], legs, [(r, r * .75, r * .45)] * 4, yaws=yaws, rise=rise, yaw2=yaw2, yaw3=yaw3, extra=({"coxa": r * 1.5, "tarsi": 2, "claw": r * .6, **({"col": col} if col else {}), **({"spines": spines, "spine_len": r * 1.6} if spines else {})},) * 4)
    b.legs(S, speed=1.6, swing=10, lift=10); b.S_legs = S; return b


def knees(b, color, t=.14):
    """a ring of another colour at each knee and ankle: short sleeves on the legs"""
    for i, l in enumerate(b.S_legs):
        for j, (bone, p, q, r) in enumerate((("femur", l["knee"], l["hip"], l["rf"]), ("tibia", l["ankle"], l["knee"], l["rt"]))):
            a, c = lerp(p, q, .02), lerp(p, q, t); b.horn(f"knee{i}_{j}", [a + [r * .8], lerp(a, c, .2) + [r * 1.15], c + [r * 1.15], lerp(p, q, t + .03) + [0]], color, bone=f"{bone}{i}L", mirror=True, sides=6)


@sp("others/black-widow", "others/spider", small=["northamerica", "mesoamerica", "mediterranean", "neareast", "australia"])
def black_widow():
    b = spider("black-widow", .012, {"carapace": "#15110f", "abdomen": "#100d0c", "under": "#15110f", "eye": "#050404", "jaw": "#15110f", "fang": "#1e120c", "leg": "#171210", "red": "#d81e18"}, f"THE BLACK WIDOW {DAY}, Latrodectus mactans, 12 mm and the legs 4 cm: GLOSSY BLACK, the abdomen ROUND AS A BEAD, on its underside a RED HOURGLASS and a red spot above the spinnerets; long thin legs, the third pair short. "
               "She hangs belly up in a tangle of web under privies and stones, so the mark shows. Her venom cramps a grown man for days; few die. Coats: the American; the malmignatte of the Mediterranean with thirteen red spots; the Australian redback, a red stripe down its back.",
               [{"name": "black widow"}, {"name": "black widow"}, {"name": "malmignatte", "params": {"widow": False, "spots": True}}, {"name": "redback", "params": {"widow": False, "stripe": True}}], params={"widow": True, "spots": False, "stripe": False},
               y=.5, shield=(.16, .08, .14), abdomen=(-.2, .06, .3, .29, .28), fang=.07, legs=[(.75, .8, .75), (.5, .6, .5), (.35, .42, .35), (.7, .75, .65)], r=.026, wet=.95, rise=(50, 50, 48, 50), legLen=1.1)
    for i, x in enumerate((-.27, -.13)): b.spot(f"hourglass{i}", [x, .29, 0], None, "@red", rr=[.085, .1, .07], bone="abdomen", kc=.006)
    b.spot("tailSpot", [-.48, .6, 0], None, "@red", rr=[.05, .06, .05], bone="abdomen", kc=.006)["when"] = "widow"; b.line("back", [[.0, .8, 0], [-.2, .86, 0], [-.4, .78, 0], [-.5, .62, 0]], .05, "@red", bone="abdomen")["when"] = "stripe"
    for i, (x, z) in enumerate(((.02, .1), (-.1, .0), (-.12, .19), (-.24, .09), (-.33, .2), (-.36, .0), (-.45, .1))): b.spot(f"dot{i}", b.on_ell([-.2, .56, 0], [.3, .29, .28], (x + .2, .28, z)), .04, "@red", bone="abdomen", mirror=z > 0)["when"] = "spots"
    return b


@sp("others/jumping-spider", "others/black-widow", small=["northamerica", "europe", "mediterranean", "india", "seasia", "japan", "australia", "africa"])
def jumping_spider():
    b = spider("jumping-spider", .014, {"carapace": "#191716", "abdomen": "#1b1918", "under": "#242120", "eye": "#08090a", "jaw": "#1f9a72", "fang": "#15100c", "leg": "#242120", "white": "#ece8de", "glint": "#dfe8ea", "hairs": "#8e8880"}, f"A JUMPING SPIDER {DAY}, Phidippus audax, 14 mm: a short SQUARE box of a body, furry, with TWO GREAT HEADLAMP EYES in front between two lesser, turning to look at you; jaws of METALLIC GREEN, white spots on black, stout short legs. It spins no snare: it stalks like a cat and leaps twenty times its length on a safety thread. "
               "Coats: bold, black and white; the zebra jumper of sunny walls, striped.", [{"name": "bold"}, {"name": "bold"}, {"name": "zebra", "scale": .5, "abdomen": "#3a3632", "carapace": "#3a3632", "leg": "#8a8478", "jaw": "#4a4038"}],
               y=.24, shield=(.23, .15, .19), abdomen=(-.24, -.0, .27, .17, .18), eyes=((.066, .068, .0), (.036, .145, .02)), fang=.1, legs=[(.3, .26, .18), (.24, .22, .15), (.24, .22, .15), (.28, .28, .18)], r=.045, rise=(35, 35, 35, 38), hair=.9, wet=.1, palp=.14, legLen=.35)
    for i, (x, z, r) in enumerate(((-.2, .0, .06), (-.32, .085, .035), (-.4, .05, .03))): b.spot(f"white{i}", b.on_ell([-.24, .24, 0], [.27, .17, .18], (x + .24, .17, z)), r, "@white", bone="abdomen", mirror=z > 0)
    b.line("collar", [[.0, .27, .12], [.015, .34, .09], [.02, .38, 0]], .022, "@white", bone="abdomen", mirror=True); b.ell("glint", [.555, .305, .075], [.012, .014, .012], "@glint", k=.001, bone="head", mirror=True, wet=1.0); knees(b, "@white", .1)
    for i in range(22): a = -1.2 + 2.4 * ((i * 5) % 11) / 10; x = -.42 + .4 * i / 22; p = b.on_ell([-.24, .24, 0], [.27, .17, .18], (x + .24, .2 * math.cos(a), .2 * math.sin(a))); b.hair(f"fuzz{i}", p, [-.5, math.cos(a), math.sin(a)], .05, .005, "@hairs", bone="abdomen", mirror=False)
    return b


@sp("others/crab-spider", "others/jumping-spider", small=["europe", "north", "northamerica", "japan"])
def crab_spider():
    b = spider("crab-spider", .009, {"carapace": "#e6e4cc", "abdomen": "#f2f0e2", "under": "#e2dcc4", "eye": "#201510", "jaw": "#e0dcc4", "fang": "#6a4a30", "leg": "#e6e4cc", "stripe": "#c84a50"}, f"THE FLOWER CRAB SPIDER {DAY}, Misumena vatia, 9 mm: white as porcelain or YELLOW, for it takes the colour of the flower it sits on within a few days; a broad pear of an abdomen, and the TWO FRONT PAIRS OF LEGS LONG and held wide open to the sides like a crab's pincers. "
               "It spins no web: it waits in the blossom, motionless, and seizes bees by the neck. Coats: white, yellow, greenish.", [{"name": "white"}, {"name": "white"}, {"name": "yellow", "carapace": "#dcc83a", "abdomen": "#ecd432", "leg": "#dcc83a", "jaw": "#dcc83a"}, {"name": "greenish", "carapace": "#a8c07a", "abdomen": "#e0e4c0", "leg": "#b4c88a"}],
               y=.2, shield=(.17, .1, .17), abdomen=(-.18, .04, .3, .19, .27), eyes=((.016, .03, .03), (.016, .08, .03)), fang=.06, legs=[(.55, .45, .3), (.55, .45, .3), (.26, .24, .16), (.28, .26, .17)], yaws=(38, 8, -25, -50), yaw2=(38, 28, -5, -8), yaw3=(18, 12, 0, -5), rise=(18, 20, 35, 35), r=.034, wet=.25, palp=.1)
    b.line("stripe", [[.04, .24, .25], [-.12, .26, .285], [-.28, .25, .24]], .026, "@stripe", bone="abdomen", mirror=True); return b


@sp("others/huntsman-spider", "others/crab-spider", small=["australia", "seasia", "india", "china", "africa", "oceania"])
def huntsman_spider():
    b = spider("huntsman-spider", .03, {"carapace": "#7e664a", "abdomen": "#86704f", "under": "#3e3226", "eye": "#0c0a08", "jaw": "#3e2a1c", "fang": "#15100c", "leg": "#806849", "dark": "#3e3022", "hairs": "#a8946e"}, f"THE HUNTSMAN {DAY}, Heteropoda and its kin, the body 3 cm and the legs spanning a dinner plate, 13 to 16 cm: FLAT, grey-brown, with all eight legs TWISTED FORWARD AND SIDEWAYS like a crab's, so that it slips under bark, behind pictures and sun visors. It hunts cockroaches over the ceiling at a run, "
               "and for that is left in peace in many a house. It bites little. Coats: brown, grey.", [{"name": "brown"}, {"name": "brown"}, {"name": "grey", "carapace": "#77726a", "abdomen": "#807b72", "leg": "#7a756c"}],
               y=.2, shield=(.2, .085, .2), abdomen=(-.23, -.0, .28, .12, .18), eyes=((.022, .035, .03), (.022, .09, .025)), fang=.1, legs=[(.75, .7, .45), (.85, .8, .5), (.7, .65, .4), (.7, .65, .42)], yaws=(50, 22, 0, -28), yaw2=(18, 22, 20, 8), yaw3=(10, 12, 12, 5), rise=(20, 20, 20, 22), r=.036, spines=2, hair=.5, legLen=.5)
    knees(b, "@dark", .1); b.line("heart", [[.0, .31, 0], [-.18, .33, 0]], .03, "@dark", bone="abdomen")
    for i, x in enumerate((-.26, -.34, -.42)): b.line(f"chev{i}", [[x - .04, .29 - .03 * i, .1], [x, .32 - .02 * i, 0]], .016, "@dark", bone="abdomen", mirror=True)
    b.line("moustache", [[.455, .215, 0], [.44, .215, .1]], .016, "@hairs", bone="head", mirror=True); return b


@sp("others/cellar-spider", "others/huntsman-spider", small=["europe", "mediterranean", "northamerica", "neareast", "china", "japan"])
def cellar_spider():
    b = spider("cellar-spider", .009, {"carapace": "#c8b898", "abdomen": "#b8a88a", "under": "#a89878", "eye": "#15100c", "jaw": "#a88a64", "fang": "#5a4028", "leg": "#b8a484", "knee": "#5a4a36"}, f"THE CELLAR SPIDER {DAY}, Pholcus phalangioides, the body 9 mm, pale and slender as a grain of rice, the LEGS SIX TIMES AS LONG, fine as hairs, dark at the knees. It hangs in the corner of the ceiling in a loose web, and touched it WHIRLS so fast that it blurs. It eats house spiders twice its weight. Unlike the harvestman "
                  "it has a waist.", [{"name": "pale"}], y=1.5, shield=(.14, .09, .14), abdomen=(-.2, .0, .32, .12, .12), eyes=((.014, .03, .03), (.016, .07, .03)), fang=.06, legs=[(2.0, 2.4, 2.6), (1.6, 2.0, 2.0), (1.3, 1.7, 1.6), (1.6, 2.0, 1.9)], rise=(48, 44, 40, 44), r=.022, legLen=3.0)
    knees(b, "@knee", .05); return b


@sp("others/camel-spider", "others/cellar-spider", small=["neareast", "nile", "africa", "india", "northamerica"])
def camel_spider():
    b = Bug("camel-spider", .055, {"body": "#b88a50", "head": "#c8985a", "jaw": "#8a5228", "tip": "#2a130a", "abdomen": "#8a6c48", "ring": "#5e4630", "leg": "#c09458", "eye": "#0a0806", "hairs": "#e0c48e"}, f"THE CAMEL SPIDER {DAY}, Galeodes, no spider but a solifuge, 5.5 cm and its legs 12: a hairy sand-yellow racer of the deserts with THE GREATEST JAWS FOR ITS SIZE OF ANY BEAST, two pairs of upright pincers as long as the head is wide, working like saws. Its feelers are as long as legs, so it "
            "seems to have TEN; a soft ringed abdomen behind. It has no venom, runs half a metre a second and chases shade -- men's shadows too, whence the soldiers' tales." + TAIL, coats=[{"name": "sand"}, {"name": "sand"}, {"name": "dark-backed", "abdomen": "#4a3828", "ring": "#2e2218"}], legLen=.5, tris=(14000, 3200))
    y = .17; b.trunk(body=[.14, y], head=[.22, y], abdomen=[.0, y], r=.08, head_yaw=3); b.head_at, b.head_r = [.32, y, 0], .16
    b.ell("thorax", [.1, y, 0], [.13, .07, .09], "@body", k=.02, hair=.5); b.ell("head", [.26, y + .035, 0], [.095, .085, .13], "@head", k=.02, bone="head", hair=.4); b.eye([.335, .285, .016], [.014] * 3)
    b.segments([(.0, .17, .07, .06), (-.18, .175, .115, .1), (-.36, .165, .1, .085), (-.5, .15, .045, .045)], "@abdomen", 9, ring="@ring", k=.012)
    # the jaws: a swollen base, an upper fixed and a lower moving blade, toothed
    b.ell("jaw", [.365, .2, .055], [.1, .078, .052], "@jaw", k=.012, bone="head", mirror=True, wet=.4)
    b.horn("blade", [[.43, .225, .05, .034], [.5, .235, .045, .022], [.555, .215, .035, .012], [.57, .195, .03, 0]], "@tip", bone="head", mirror=True, wet=.8); b.horn("bladeLow", [[.42, .165, .05, .03], [.49, .15, .045, .02], [.54, .165, .035, .011], [.555, .185, .03, 0]], "@tip", bone="head", mirror=True, wet=.8)
    for i in range(3): b.horn(f"toothU{i}", [[.455 + .03 * i, .225, .047, .009], [.46 + .03 * i, .2, .045, 0]], "@tip", bone="head", mirror=True, sides=5); b.horn(f"toothL{i}", [[.445 + .03 * i, .158, .047, .009], [.45 + .03 * i, .18, .045, 0]], "@tip", bone="head", mirror=True, sides=5)
    b.horn("palp", [[.27, .17, .1, .03], [.38, .25, .2, .027], [.55, .25, .27, .024], [.7, .17, .3, .022], [.78, .1, .31, .02], [.79, .09, .31, 0]], "@leg", bone="head", mirror=True, sides=7)
    L = eight([(.19, .15, .08), (.12, .14, .085), (.06, .14, .085), (-.01, .14, .08)], [(.24, .24, .14), (.3, .32, .2), (.36, .4, .24), (.48, .55, .32)], [(.016, .012, .008), (.024, .018, .011), (.027, .02, .012), (.032, .022, .013)], yaws=(48, 15, -18, -48), rise=(38, 40, 40, 40), extra=({"coxa": .035, "spines": 3, "spine_len": .035},) * 4); b.legs(L, speed=2.8, swing=14, lift=10)
    for i, l in enumerate(L[1:], 1):
        for j in range(4): d = [0, 1, .3]; b.hair(f"legHair{i}_{j}", lerp(l["hip"], l["knee"], .25 + .2 * j), d, .09, .005, "@hairs", bone=f"femur{i}L"); b.hair(f"shinHair{i}_{j}", lerp(l["knee"], l["ankle"], .15 + .2 * j), d, .08, .004, "@hairs", bone=f"tibia{i}L")
    for i in range(6): b.hair(f"palpHair{i}", lerp([.38, .25, .2], [.7, .17, .3], i / 5), [0, 1, .4], .08, .004, "@hairs", bone="head")
    return b


@sp("sea/sea-spider", "sea/shrimp", bed=["north", "southamerica", "australia"])
def sea_spider():
    b = Bug("sea-spider", .045, {"body": "#d8742e", "joint": "#b0551e", "leg": "#d8742e", "proboscis": "#e08a44", "eye": "#15100c"}, f"THE GIANT SEA SPIDER {DAY}, Colossendeis, of the cold sea floor round both poles, 45 mm of body and the legs 30 cm across: no spider, but ALL LEGS -- the trunk a mere stick to hold them, so narrow that the stomach reaches down into the thighs -- and in front a SUCKING TRUNK thicker than the body, with which it drinks sea anemones. "
            "It breathes through its legs and walks on tiptoe as if on stilts. Coats: orange, straw." + TAIL, coats=[{"name": "orange"}, {"name": "orange"}, {"name": "straw", "body": "#c8a870", "leg": "#c8a870", "joint": "#9a7c48", "proboscis": "#d8ba84"}], legLen=2.0, tris=(10000, 2400), dir="sea")
    y = 1.0; b.trunk(body=[.0, y], head=[.3, y], r=.07, head_yaw=4); b.head_at, b.head_r = [.5, y, 0], .16
    b.sweep("trunk", [[.3, y, 0, .07, 1], [.0, y, 0, .065, 1], [-.28, y, 0, .055, 1], [-.36, y, 0, .03, 1]], "@body", k=.02, wet=.4); b.sweep("proboscis", [[.28, y, 0, .05, 1], [.45, y - .02, 0, .09, 1], [.66, y - .05, 0, .1, 1], [.82, y - .075, 0, .06, 1]], "@proboscis", bones=["head"], k=.02, wet=.4)
    b.ell("turret", [.27, y + .08, 0], [.03, .05, .03], "@body", k=.02); b.eye([.275, y + .11, .02], [.014] * 3, bone="body"); b.horn("tail", [[-.34, y, 0, .025], [-.44, y + .05, 0, .018], [-.48, y + .08, 0, 0]], "@body", mirror=False, sides=6)
    b.horn("feeler", [[.3, y - .04, .05, .016], [.5, y - .1, .2, .014], [.72, y - .24, .24, .012], [.8, y - .36, .22, 0]], "@leg", bone="head", mirror=True, sides=6)
    H = [(.22, y, .06), (.07, y, .06), (-.08, y, .06), (-.23, y, .055)]
    for i, h in enumerate(H): b.tube(f"stub{i}", [[h[0], y, .0, .045], add(h, rot_y([0, 0, 1], (-35, -12, 12, 35)[i] * -1), .1) + [.04]], "@body", k=.02, mirror=True)
    L = eight(H, [(1.15, 1.55, .5)] * 4, [(.034, .024, .014)] * 4, yaws=(48, 16, -16, -48), rise=(32, 34, 34, 32), yaw2=(0,) * 4, yaw3=(0,) * 4, extra=({"coxa": .05, "tarsi": 2, "claw": .03},) * 4); b.legs(L, speed=.5, swing=8, lift=8)
    for i, l in enumerate(L):
        for bone, p, r in ((f"femur{i}L", l["knee"], .042), (f"tibia{i}L", l["ankle"], .024)): b.ell(f"{bone}Joint", p, [r] * 3, "@joint", k=.01, bone=bone, mirror=True)
    return b


@row("others/scorpion", "pseudoscorpion", "the book scorpion, Chelifer cancroides, 4 mm, drawn here as all the small ones are in the glass: a scorpion's long PINCERS before a flat round body with NO TAIL at all; it hunts mites and lice behind old books and travels by holding on to a fly's leg", .085, params=None, body="#6a3a22", body2="#8a5a3a", under="#a87a54", claw="#7a3a20", leg="#b08058", pale="#a87a54", sting="#6a3a22", tip="#3a1c10")
def pseudoscorpion(d):
    less(d, "meta", "vesicle", "aculeus", "pectines", "tubercle")
    for s in d["sculpt"]["shape"]:
        if s["id"].startswith(("tergite", "mesosoma", "belly")): s["r"] = [s["r"][0], s["r"][1] * 1.1, s["r"][2] * 1.3]
        if s["id"] in ("hand",): s["r"] = [v * 1.25 for v in s["r"]]


if __name__ == "__main__": main()
