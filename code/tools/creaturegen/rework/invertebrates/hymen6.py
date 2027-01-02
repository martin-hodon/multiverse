# hymen6.py (2027-01-01): more WASPS, BEES AND ANTS, on ../winged/hymen.py's `aculeate` (body 1 long, x forward, y up, z left): the wasps
# that hunt spiders and caterpillars or drill wood, and the bees and ants that are looks of ours.
#   python3 rework/invertebrates/hymen6.py [names]
from ivlib import *
import wlib, hymen                                                       # noqa: E402
from hymen import aculeate, gaster_bands                                 # noqa: E402
from beetles import six                                                  # noqa: E402
hymen.TAIL = f" Written by {BY} on winged/hymen.py."
HEAD, EYE = ([.4, .24, 0], [.06, .1, .105]), ([.395, .26, .08], [.04, .085, .032])


def legs(sc=1.0, r=1.0, hind=1.0, col=None):
    L = [(.15, .15, .17), (.17, .18, .2), (.2 * hind, .25 * hind, .26 * hind)]
    return six((.27, .2, .12), .15, .05, [tuple(v * sc for v in l) for l in L], [(.022 * r, .017 * r, .01 * r), (.023 * r, .017 * r, .01 * r), (.027 * r, .019 * r, .011 * r)], yaws=(50, -6, -42), rise=(35, 36, 40), extra=({"col": col} if col else {},) * 3)


def whip(n=1.0): return [[.45, .28, .035], [.48, .36, .06], [.48 + .12 * n, .4, .06 + .08 * n], [.48 + .24 * n, .37, .06 + .16 * n], [.48 + .32 * n, .31, .06 + .2 * n]]
def coat(k, **kw): return {"thorax": k, "head": k, "eye": "#1a1412", "mand": k, "waist": k, "gaster": k, "sting": k, "ant": k, "leg": k, "wing": "#a8a8a0", "vein": "#2a2420", **kw}


@sp("others/sawfly", "others/wasp", small=["europe", "north", "northamerica"])
def sawfly():
    b = aculeate("sawfly", .013, coat("#171514", gaster="#171514", yellow="#e0c030", leg="#c8902a", wing="#b8b098"), f"A SAWFLY {DAY}, Tenthredo, 13 mm, the oldest kind of wasp: NO WAIST at all, the body one thick cylinder, black ringed yellow like a wasp but without a sting -- the hen has a little SAW in the tail to slit leaves and lays her eggs in the cut. "
                 "Her young look like caterpillars, with too many legs, and can strip a pine or a gooseberry bush in a week. Coats: black and yellow; the turnip sawfly, orange.", coats=[{"name": "black and yellow"}, {"name": "black and yellow"}, {"name": "turnip sawfly", "scale": .6, "gaster": "#e08a24", "yellow": "#e08a24", "leg": "#e09a34", "waist": "#e08a24"}],
                 head=HEAD, eye=EYE, thorax=([.22, .24, 0], [.15, .115, .12]), waist=([.06, .22, 0], [.06, .1, .11]), gaster=[[.08, .22, 0, .1, .9], [-.05, .21, 0, .115, .85], [-.25, .2, 0, .12, .85], [-.4, .185, 0, .09, .85], [-.5, .175, 0, .03, .8]], legs=legs(), ant=whip(.8), fore=.66, chord=1.15, vscale=1.3, hair=.2)
    gaster_bands(b, (-.06, -.24, -.36, -.45), .2, .16, .2, "@yellow", wid=.05); b.line("collar", [[.34, .25, .09], [.31, .32, .06], [.3, .345, 0]], .014, "@yellow", mirror=True); return b


@sp("others/ichneumon", "others/sawfly", small=["europe", "north", "northamerica", "japan"])
def ichneumon():
    b = aculeate("ichneumon", .03, coat("#16130f", leg="#c8602a", spot="#efe6cc", wing="#b8a880", drill="#1c130e"), f"THE SABRE WASP {DAY}, Rhyssa persuasoria, the greatest ichneumon of Europe, 3 cm and behind it a DRILL AS LONG AGAIN, fine as a horsehair, between two sheaths: on a dead spruce she feels through the bark for the grub of a wood wasp, sinks the drill through an inch of "
                 "solid wood and lays an egg on it. Long, thin, wasp-waisted, black spotted cream, orange-legged, her long feelers never still. She stings nobody. The cock (a variant) has no drill.", coats=[{"name": "female"}], params={"drill": True}, variants={"male": {"scale": .75, "params": {"drill": False}}},
                 head=([.4, .24, 0], [.045, .065, .07]), eye=([.4, .25, .052], [.03, .05, .022]), thorax=([.25, .24, 0], [.13, .08, .07]), waist=([.1, .225, 0], [.04, .022, .022]), gaster=[[.09, .225, 0, .022, 1.0], [-.02, .24, 0, .045, 1.1], [-.2, .25, 0, .055, 1.15], [-.38, .245, 0, .052, 1.1], [-.52, .235, 0, .025, 1.1], [-.55, .233, 0, .01, 1]],
                 legs=legs(1.1, .6, 1.25), ant=whip(1.7), fore=.55, chord=.9, hair=.1)
    for s, z in ((0, 0), (1, .012)):
        pts = [[-.5, .225, z * .5, .009], [-.6, .215, z, .008], [-.85, .19, z * 2.5, .0065], [-1.15, .15, z * 4, .005], [-1.45, .1, z * 5, .004], [-1.47, .096, z * 5, 0]]
        b.horn(f"drill{s}", pts, "@drill", bone="abdomen", sides=5, mirror=bool(s))["when"] = "drill"
    for i, x in enumerate((-.08, -.18, -.28, -.38, -.46)): b.spot(f"side{i}", b.on_sweep("gaster", x, 62), .024, "@spot", bone="abdomen", mirror=True)
    b.spot("face", [.45, .24, .03], .025, "@spot", bone="head", mirror=True); b.spot("shoulder", b.on_ell([.25, .24, 0], [.13, .08, .07], (.06, .8, .05)), .02, "@spot", mirror=True); b.spot("scut", b.on_ell([.25, .24, 0], [.13, .08, .07], (-.07, .8, 0)), .025, "@spot"); return b


@sp("others/cuckoo-wasp", "others/ichneumon", small=["europe", "mediterranean", "neareast", "northamerica"])
def cuckoo_wasp():
    b = aculeate("cuckoo-wasp", .009, coat("#1c8a8a", thorax="#1a7aa0", head="#1a8a7a", gaster="#c8244a", waist="#1a6a8a", leg="#1c7a7a", ant="#1a1a1c", mand="#3a2a1a", gold="#3aa870", ring="#7a1430"), f"THE RUBY-TAILED WASP {DAY}, Chrysis ignita, a cuckoo wasp, 9 mm: a living jewel, head and thorax BLUE-GREEN METAL pitted like hammered work, the abdomen RUBY RED with a gold sheen. It runs restlessly over sunny walls, "
                 "feelers twitching, looking for the holes of mason bees to slip an egg in; caught at it, it rolls up into a ball, and its armour turns any sting.", coats=[{"name": "ruby-tailed"}, {"name": "ruby-tailed"}, {"name": "emerald", "gaster": "#1a9a6a", "ring": "#0e5a48", "thorax": "#1a7ac0"}],
                 head=([.41, .22, 0], [.06, .1, .12]), eye=([.415, .235, .09], [.04, .08, .03]), thorax=([.22, .23, 0], [.16, .12, .13]), waist=([.06, .2, 0], [.04, .05, .07]), gaster=[[.06, .2, 0, .06, 1.0], [-.02, .2, 0, .13, .85], [-.18, .19, 0, .145, .8], [-.34, .165, 0, .12, .75], [-.46, .145, 0, .06, .7], [-.48, .14, 0, .02, .7]],
                 legs=legs(.85), ant=whip(.7), fore=.56, hair=0)
    for s in b.shapes:
        if s["id"] in ("thorax", "head", "gaster", "waist"): s["wet"] = 1.0
    gaster_bands(b, (-.11, -.26), .18, .17, .2, "@ring", wid=.014); b.spot("sheen", [.24, .36, 0], None, "@gold", rr=[.08, .05, .1], kc=.03); return b


@sp("others/mammoth-wasp", "others/cuckoo-wasp", small=["mediterranean", "neareast"])
def mammoth_wasp():
    b = aculeate("mammoth-wasp", .04, coat("#151211", gaster="#1a1514", spot="#ecc02c", head="#151211", face="#dc9a28", wing="#4a342a", vein="#1e1512"), f"THE MAMMOTH WASP {DAY}, Megascolia maculata, a scoliid, 4 cm and more, the LARGEST WASP OF EUROPE: black, thick and shaggy, a yellow crown between the eyes and FOUR BARE YELLOW SPOTS on the abdomen, smoky violet wings. For all its looks it hurts nobody; it digs down to the grub of the rhinoceros beetle, "
                 "stings it still and leaves an egg. The smaller cock has a black head and long feelers.", coats=[{"name": "female"}, {"name": "male", "scale": .8, "face": "#1a1514"}],
                 head=([.4, .23, 0], [.065, .105, .115]), eye=([.405, .25, .09], [.035, .06, .028]), thorax=([.22, .24, 0], [.16, .13, .135]), waist=([.055, .2, 0], [.035, .05, .055]), gaster=[[.05, .2, 0, .06, 1], [-.03, .2, 0, .13, .9], [-.16, .19, 0, .145, .9], [-.3, .175, 0, .13, .88], [-.44, .155, 0, .08, .85], [-.52, .145, 0, .02, .85]],
                 legs=legs(.9, 1.35), ant=whip(.55), fore=.66, hair=.8)
    b.spot("crown", [.42, .32, 0], None, "@face", rr=[.06, .05, .08], bone="head")
    for i, x in enumerate((-.12, -.27)): b.spot(f"yellow{i}", b.on_sweep("gaster", x, 40), None, "@spot", rr=[.045, .05, .05], bone="abdomen", mirror=True, kc=.006)
    for i, x in enumerate((-.05, -.2, -.34, -.44)):
        for j, a in enumerate((70, 95, 120)): p = b.on_sweep("gaster", x, a); b.hair(f"gaHair{i}_{j}", p, [-.6, .1, 1], .045, .005, "@gaster", bone="abdomen")
    return b


@sp("others/spider-wasp", "others/mammoth-wasp", small=["northamerica", "mesoamerica", "southamerica"])
def spider_wasp():
    return aculeate("spider-wasp", .045, coat("#15182a", ant="#15182a", wing="#d2661e", vein="#6a2a10"), f"THE TARANTULA HAWK {DAY}, Pepsis, a spider wasp, 4.5 cm: BLUE-BLACK velvet and steel with FLAME-ORANGE WINGS, long-legged and spiny, its feelers curled. She drives a tarantula from its hole, stings it between the legs, drags it, eight times her weight and alive but limp, to a grave, and lays one egg on it. Her sting on a man is among the worst of all: "
                    "lie down and scream, was one student's advice; it is over in five minutes. Coats: orange wings; black wings.", coats=[{"name": "orange wings"}, {"name": "orange wings"}, {"name": "black wings", "wing": "#1e1c28", "vein": "#0e0c14"}],
                    head=([.4, .25, 0], [.055, .09, .095]), eye=([.405, .265, .074], [.035, .07, .028]), thorax=([.23, .25, 0], [.16, .105, .1]), waist=([.055, .22, 0], [.03, .03, .03]), gaster=[[.045, .22, 0, .025, 1], [-.02, .22, 0, .08, 1], [-.16, .21, 0, .105, 1], [-.32, .19, 0, .085, 1], [-.45, .17, 0, .04, 1], [-.5, .165, 0, .01, 1]],
                    legs=[{**l, "spines": 6, "spine_len": .03} for l in legs(1.25, 1.05, 1.15)], ant=[[.45, .29, .035], [.48, .38, .06], [.58, .45, .1], [.69, .42, .14], [.72, .35, .16], [.68, .31, .16]], fore=.72, chord=1.1, vscale=1.3, hair=.25)


@sp("others/thread-waisted-wasp", "others/spider-wasp", small=["europe", "mediterranean", "northamerica", "africa"])
def thread_waisted_wasp():
    b = aculeate("thread-waisted-wasp", .021, coat("#141312", red="#c8501e", wing="#a8a090", hairs="#d8d4cc"), f"THE SAND WASP {DAY}, Ammophila sabulosa, 2 cm: black, and behind the thorax a waist DRAWN OUT TO A THREAD, two joints long, before the abdomen swells, ORANGE-RED in front and blue-black at the tip. On bare heath paths she digs a shaft, brings a caterpillar longer than herself riding it like a horse, walls the door and -- one of the few "
                 "beasts to use a tool -- tamps it with a pebble held in her jaws. The mud dauber (a coat) is black and yellow.", coats=[{"name": "sand wasp"}, {"name": "sand wasp"}, {"name": "mud dauber", "red": "#1a1614", "waist": "#e8c02c", "leg": "#dcb030"}],
                 head=([.42, .25, 0], [.045, .075, .085]), eye=([.425, .265, .066], [.03, .06, .024]), thorax=([.28, .25, 0], [.13, .078, .075]), waist=([.05, .245, 0], [.125, .013, .013]), gaster=[[-.04, .25, 0, .014, 1], [-.12, .255, 0, .028, 1], [-.22, .255, 0, .058, 1], [-.33, .245, 0, .065, 1], [-.44, .225, 0, .04, 1], [-.51, .21, 0, .008, 1]],
                 legs=legs(1.15, .7, 1.15), ant=whip(.95), fore=.46, chord=1.0, hair=.2)
    b.band("red", -.07, -.31, .25, .1, .1, "@red", kc=.02, bone="abdomen")
    for i, x in enumerate((.2, .24)): b.spot(f"silver{i}", [x, .22, .07], .018, "@hairs", mirror=True)
    return b


# ---- looks of the bumblebee, the bee and the ant ------------------------------------------------------------------------
B, H, A = .017, .013, .008
def sheen(d, *ids, wet=1.0):
    for i in ids: s = of(d, i); s["wet"] = wet; s.pop("hair", None)


@row("others/bumblebee", "carpenter bee", "Xylocopa, the great black one of warm countries, 24 mm: BARE SHINING BLACK abdomen, violet-black wings that flash blue; it bores its nest in beams with its jaws, and the cock hovers in your face and has no sting", 1.42, dict(small=["mediterranean", "neareast", "india", "africa", "northamerica", "seasia"]), yellow="#15141a", tail="#15141a", gaster="#15141a", thorax="#19181e", head="#17161c", leg="#15141a", wing="#3a2e5c", vein="#15101e")
def carpenter_bee(d): less(d, "gaFuzz", "collar", "gBand", "tail"); sheen(d, "gaster", "head")


@row("others/bumblebee", "orchid bee", "Euglossa, 14 mm, of the American rain forest: bare BRILLIANT GREEN METAL, a swollen hind shin, and a tongue as long as itself folded beneath; the cocks gather scent from orchids, as a perfumer would, to woo with", .82, dict(small=["mesoamerica", "southamerica"]), thorax="#1e9a5a", head="#20a070", gaster="#1a9a4e", waist="#1a8a5a", leg="#1e8a5c", yellow="#1e9a5a", tail="#2aa0a0", wing="#8a8478", eye="#2a201a", tongue="#8a5a2a")
def orchid_bee(d):
    less(d, "gaFuzz", "thFuzz", "hdFuzz", "collar", "gBand"); sheen(d, "gaster", "thorax", "head")
    c, r = ([v / B for v in of(d, "pollen")[k]] for k in "cr"); laid(d, B, "basket", [c[0], c[1], c[2] - .02], [r[0] * .9, r[1] * 1.3, r[2] * .7], "@leg", "tibia2L", mirror=True, op=None, wet=.9)
    spike(d, B, "tongue", [[.45, .15, 0, .016], [.38, .1, 0, .013], [.2, .085, 0, .01], [-.1, .08, 0, .008], [-.4, .07, 0, .005], [-.45, .068, 0, 0]], "@tongue", "head", mirror=False)


@row("others/bee", "stingless bee", "Melipona beecheii, xunan kab, the lady bee the Maya keep in hollow logs for honey and balche, 10 mm: round and short, amber with five narrow YELLOW RINGS, wings longer than the body, no sting at all but a bite", .78, dict(small=["mesoamerica", "southamerica"]), gaster="#2e221a", dark="#2e221a", fuzz="#d8a848", thorax="#8a5c2c", head="#3a2c1e", leg="#4a3222", wing="#b8a888", yellow="#e6c23c")
def stingless_bee(d):
    less(d, "sting", "dark"); g = of(d, "gaster")
    for p in g["pts"]: p[3] *= 1.1; p[0] = p[0] * .85 if p[0] < 0 else p[0]
    for s in d["sculpt"]["shape"]:
        if s["id"].startswith("pale"): s["color"] = "@yellow"
        if s["id"].startswith(("foreWing", "hindWing")) and "s" in s: s["s"] *= 1.1


@row("others/bee", "mason bee", "the red mason bee, Osmia bicornis, 11 mm, of Europe's spring: dense FOX-RED FUR, a black head with two little horns, bronze beneath the hair; it walls its cells in reeds, keyholes and nail holes with mud, and lives alone", .88, dict(small=["europe", "north", "mediterranean"]), gaster="#a85a24", dark="#8a4420", fuzz="#d88a3c", thorax="#a8743a", head="#26201c", leg="#2a201a")
def mason_bee(d):
    of(d, "gaster")["hair"] = 1.0; laid(d, H, "tailDark", [-.45, .16, 0], [.12, .14, .16], "@head", "abdomen", .03)
    for p in of(d, "gaster")["pts"]: p[3] *= 1.08
    spike(d, H, "hornlet", [[.45, .17, .05, .014], [.485, .17, .058, .012], [.5, .175, .055, 0]], "@head", "head")


@row("others/ant", "army ant", "Eciton burchellii, the soldier, 12 mm: a pale swollen head and JAWS LIKE ICE TONGS, hooked, as long as the head; half a million march through the American forest in a carpet fifteen metres wide, and everything that can flees before it; surgeons of the forest closed wounds with these jaws", 1.5, dict(small=["mesoamerica", "southamerica"]), head="#dcae6a", crown="#dcae6a", thorax="#7a3a1a", gaster="#8a4a22", ring="#5a2a12", leg="#6a3418", ant="#6a3418", mand="#3a1a0c", eye="#3a2014")
def army_ant(d):
    less(d, "mand", "crown"); h = of(d, "head"); h["r"] = [v * 1.35 for v in h["r"]]; h["c"][1] += .01 * A; e = of(d, "eye"); e["r"] = [v * .4 for v in e["r"]]; e["c"] = [.36 * A, .26 * A, .102 * A]
    g = of(d, "gaster"); g["r"] = [g["r"][0], *(v * .8 for v in g["r"][1:])]
    spike(d, A, "mand", [[.41, .19, .06, .026], [.5, .17, .105, .021], [.6, .15, .115, .017], [.69, .14, .08, .013], [.72, .14, .035, .008], [.7, .14, .01, 0]], "@mand", "head", wet=.7)


@row("others/ant", "harvester ant", "Messor, 9 mm, of the dry Mediterranean and the East, the ant Solomon sent the sluggard to: a great SQUARE RED-BROWN HEAD on a black body; her roads run to the threshing floors, and she carries home corn by the grain, bites out the germ and dries it in the sun", 1.15, dict(small=["mediterranean", "neareast", "africa", "nile", "northamerica"]), head="#8a2c16", crown="#7a2614", thorax="#1e1816", gaster="#141210", ring="#0a0808", leg="#2a1e1a", ant="#3a2018", mand="#3a1810")
def harvester_ant(d):
    h = of(d, "head"); h["r"] = [h["r"][0] * 1.12, h["r"][1] * 1.2, h["r"][2] * 1.42]; e = of(d, "eye"); e["c"][2] = .104 * A; e["c"][1] = .25 * A
    laid(d, A, "cheek", [.35, .2, .06], [.07, .07, .06], "@head", "head", .02, mirror=True, op=None)
    for s in d["sculpt"]["shape"]:
        if s["id"] == "mand":
            for p in s["pts"]: p[3] *= 1.5


if __name__ == "__main__": main()
