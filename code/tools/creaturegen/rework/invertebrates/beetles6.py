# beetles6.py (2027-01-01): more BEETLES, on ../insects/insectlib.py -- one plan, `beetle`, from a few numbers of each (body 1 long, x forward,
# y up, z left), and the chafers that are looks of the rose chafer.
#   python3 rework/invertebrates/beetles6.py [names]
from ivlib import *
from insectlib import Bug, hull, leg_spec                          # noqa: E402
import beetles as old                                              # noqa: E402
from beetles import six                                            # noqa: E402
TAIL = f" Written by {BY} on insects/insectlib.py."
old.TAIL = TAIL


def beetle(name, L, colors, about, coats, *, y=.15, W=.2, H=.1, ely=(.15, -.48), shape=None, pron=(.24, .09, .07, .15), box=False, head=(.36, .07, .055, .085), eye=.026, ant="thread", ant_len=.35, ant_r=.011, ant_kw=None, jaw=(.07, .018),
           striae=None, legs=1.0, r=.028, spines=2, wet=.5, hair=0, belly="@under", suture=True, params=None, abdomen=None, tris=(12000, 2800), yaws=(42, -8, -42)):
    """wing cases between ely's ends, W and H half their width and height; pron, head: (x, half length, half height, half width)"""
    b = Bug(name, L, colors, about + TAIL, coats=coats, params=params, legLen=.5, tris=tris); kw = {"wet": wet, **({"hair": hair} if hair else {})}
    px, pl, ph, pw = pron; hx, hl, hh, hw = head
    b.trunk(body=[.16, y], head=[px + pl * .8, y], **({"abdomen": [ely[1], y]} if abdomen else {}), r=.1); b.head_at, b.head_r = [hx, y, 0], .1
    b.ell("belly", [(ely[0] + ely[1]) / 2, y - H * .55, 0], [(ely[0] - ely[1]) / 2 * .96, H * .55, W * .88], belly, k=.02)
    b.elytra(hull(*ely, W, H, y, **{"shoulder": .9, "peak": .4, "tip": .5, "hshoulder": .85, "htip": .55, **(shape or {})}), "@elytra", k=.01, suture="@suture" if suture else None, suture_r=.006, striae=striae, **kw)
    if box: b.S("pronotum", "box", c=[px, y, 0], r=[pl, ph, pw], round=min(pl, ph) * .8, k=.012, color="@pronotum", **kw)
    else: b.ell("pronotum", [px, y, 0], [pl, ph, pw], "@pronotum", k=.012, **kw)
    b.ell("head", [hx, y - .01, 0], [hl, hh, hw], "@head", k=.01, bone="head", **kw); b.eye([hx + hl * .25, y + .005, hw * .88], [eye, eye * 1.2, eye * .8])
    if jaw: m = hx + hl * .8; b.mandible([[m - .02, y - .025, hw * .45], [m + jaw[0] * .5, y - .025, hw * .55], [m + jaw[0], y - .028, hw * .2], [m + jaw[0] * 1.1, y - .03, .003]], jaw[1], "@mand", flat=.6)
    b.palp([[hx + hl * .7, y - .045, hw * .35], [hx + hl + .03, y - .06, hw * .6], [hx + hl + .05, y - .07, hw * .6]], .009, "@ant")
    a = [hx + hl * .55, y + .005, hw * .78]; n = ant_len
    b.antenna(ant, [a, [a[0] + n * .3, a[1] + n * .12, a[2] + n * .32], [a[0] + n * .48, a[1] + n * .1, a[2] + n * .66], [a[0] + n * .55, a[1], a[2] + n]], ant_r, "@ant", **{"n": 11, "wave": 8, **(ant_kw or {})})
    b.legs(six((px - .02, .08, -.06), y - H * .5, (pw * .5, W * .42, W * .42), [(.17 * legs, .17 * legs, .15 * legs), (.18 * legs, .19 * legs, .17 * legs), (.21 * legs, .24 * legs, .2 * legs)], [(r, r * .72, r * .42)] * 3, yaws=yaws, extra=({"spines": spines},) * 3), speed=1.8, swing=13, lift=12)
    return b


FAN = dict(n=6, leaves=3, leaf={"len": .05, "w": .016, "spread": 28, "aspect": .35})
def colours(k, **kw): return {"elytra": k, "pronotum": k, "head": k, "leg": k, "ant": k, "mand": "#120e0c", "eye": "#0c0a0a", "suture": "#0c0a0a", "under": k, **kw}


@sp("others/rhinoceros-beetle", "others/hercules-beetle", small=["japan", "china", "seasia"])
def rhinoceros_beetle():
    b = beetle("rhinoceros-beetle", .05, colours("#4a2416", pronotum="#2a150e", head="#1c100c", leg="#22120c", horn="#1e100b", under="#3a2218", hair="#a8703a"),
               f"THE JAPANESE RHINOCEROS BEETLE {DAY}, Allomyrina dichotoma, kabutomushi, 5 cm and the horn a third as much again: a cock's long HEAD HORN rises forward and FORKS, AND FORKS AGAIN, like the crest of a samurai's helmet, which gave it its name; a short forked horn on the shield answers it from above. Lacquer red-brown, heavy "
               "as a plum. On summer nights the cocks fight for the sap of oaks, each trying to get his horn beneath the other and throw him; Japanese children keep them and stage the bouts. Coats: red-brown, near black. The hen (a variant) has no horns.",
               [{"name": "red-brown"}, {"name": "red-brown"}, {"name": "near black", "elytra": "#221410", "pronotum": "#18100d"}], y=.22, W=.25, H=.17, ely=(.13, -.52), pron=(.2, .13, .135, .2), head=(.35, .065, .05, .075), eye=.024, ant="fan", ant_len=.12, ant_r=.01, ant_kw=FAN, jaw=None, legs=1.35, r=.036, spines=4, wet=.75, params={"male": True})
    b.variants = {"female": {"scale": .85, "params": {"male": False}, "colors": {"elytra": "#3a2218", "pronotum": "#2c1a12"}}}
    M = lambda q: q.__setitem__("when", "male")
    M(b.horn("horn", [[.37, .2, 0, .034], [.46, .235, 0, .027], [.58, .3, 0, .024], [.69, .385, 0, .024], [.76, .46, 0, .02], [.775, .48, 0, 0]], "@horn", bone="head", sides=10, wet=.8))
    M(b.horn("fork", [[.7, .395, 0, .022], [.75, .45, .035, .02], [.785, .5, .08, .016], [.8, .53, .1, 0]], "@horn", bone="head", sides=8, mirror=True, wet=.8))
    M(b.horn("tineA", [[.775, .485, .07, .015], [.8, .525, .075, .01], [.815, .56, .065, 0]], "@horn", bone="head", sides=6, mirror=True, wet=.8)); M(b.horn("tineB", [[.77, .48, .065, .015], [.8, .495, .115, .01], [.81, .505, .15, 0]], "@horn", bone="head", sides=6, mirror=True, wet=.8))
    M(b.horn("shield", [[.27, .31, 0, .038], [.33, .37, 0, .022], [.38, .405, 0, .016], [.4, .415, 0, 0]], "@horn", sides=8, wet=.8)); M(b.horn("shieldFork", [[.365, .395, 0, .013], [.4, .405, .025, .01], [.43, .395, .045, 0]], "@horn", sides=6, mirror=True, wet=.8))
    b.ell("fringe", [.3, .13, 0], [.04, .03, .12], "@hair", k=.01, hair=.9); return b


@sp("others/click-beetle", "others/ground-beetle", small=["northamerica", "mesoamerica"])
def click_beetle():
    b = beetle("click-beetle", .035, colours("#2e2c2a", white="#dcd8c8", black="#0c0a0a", fleck="#9a968a"),
               f"THE EYED CLICK BEETLE {DAY}, Alaus oculatus, 3.5 cm, of rotting wood in eastern North America: long and narrow, drawn to a point behind, the shield's hind corners two spikes, and on it TWO GREAT FALSE EYES, black velvet ringed white; the rest pepper-and-salt. Laid on its back a click beetle snaps a peg under the breast into its groove and is "
               "thrown A HAND HIGH, with a click, until it lands on its feet. Coats: eyed; the plain brown click beetle of Europe's meadows.",
               [{"name": "eyed"}, {"name": "eyed"}, {"name": "brown click beetle", "scale": .42, "params": {"eyed": False}, "elytra": "#6a4226", "pronotum": "#4a2e1e", "head": "#4a2e1e", "under": "#3a2418", "leg": "#7a4a2a", "ant": "#7a4a2a"}],
               y=.12, W=.135, H=.08, ely=(.16, -.5), shape={"shoulder": .95, "peak": .25, "tip": .25, "htip": .35}, pron=(.28, .13, .07, .135), box=True, head=(.43, .05, .042, .075), ant="comb", ant_len=.2, ant_kw={"comb": {"len": .025, "normal": [0, 1, 0]}}, jaw=None, striae=(4, "@suture", .005, .95), legs=.72, r=.022, spines=0, wet=.35, params={"eyed": True})
    b.horn("corner", [[.2, .13, .105, .03], [.15, .13, .13, .02], [.105, .125, .15, 0]], "@pronotum", mirror=True, sides=6, aspect=.6)
    for i, (rr, c) in enumerate((([.066, .05, .046], "@white"), ([.052, .05, .034], "@black"))): b.spot(f"eye{i}Spot", [.31, .185, .066], None, c, rr=rr, mirror=True, kc=.004)["when"] = "eyed"
    for i in range(26): b.spot(f"fleck{i}", b.on_sweep("elytra", .12 - .6 * ((i * 7) % 26) / 26, 12 + 24 * (i % 3) + 5 * (i % 2)), .011, "@fleck", mirror=True)["when"] = "eyed"
    return b


@sp("others/rove-beetle", "others/click-beetle", small=["europe", "north", "mediterranean"])
def rove_beetle():
    b = beetle("rove-beetle", .028, colours("#1a1918", leg="#161514", ring="#0a0909", ant="#2a2220"),
               f"THE DEVIL'S COACH HORSE {DAY}, Ocypus olens, the great rove beetle, 2.8 cm: all dull black, its WING CASES SHORT AS A WAISTCOAT and the long ringed abdomen bare behind them, so that it bends; surprised, it CURLS ITS TAIL UP over the back like a scorpion and opens its jaws. Here it has just begun. It has whole wings folded small under "
               "those flaps. It hunts slugs and woodlice by night in gardens and cellars; the old belief was that it ate sinners.", [{"name": "black"}], y=.12, W=.085, H=.055, ely=(.16, -.02), shape={"shoulder": .98, "peak": .3, "tip": .95, "htip": .9}, pron=(.235, .075, .05, .08), box=True, head=(.37, .065, .045, .085), ant="beads", ant_len=.18, ant_r=.011, jaw=(.1, .02), legs=.9, r=.022, wet=.2, abdomen=True)
    b.at["abdomen"] = [.0, .12, 0]; next(p for p in b.parts if p["id"] == "abdomen").update(pos=[-.16, 0, 0], anim={"axis": "z", "deg": -7, "speed": .4, "phase": 0})
    b.segments([(.02, .115, .078, .045), (-.15, .12, .092, .052), (-.3, .145, .088, .05), (-.42, .2, .065, .042), (-.5, .26, .035, .028)], "@under", 7, ring="@ring", overlap=.5, k=.01, wet=.2)
    b.cerci([[-.48, .25, .015], [-.52, .3, .025], [-.54, .33, .03]], .01, "@under"); return b


@sp("others/soldier-beetle", "others/rove-beetle", small=["europe", "north", "northamerica"])
def soldier_beetle():
    return soft("soldier-beetle", .011, colours("#c8702a", pronotum="#d8803a", head="#d07a34", leg="#c8702a", ant="#2a1c16", suture="#8a4a1e", tip="#1c1614"),
                f"THE RED SOLDIER BEETLE {DAY}, Rhagonycha fulva, 11 mm: a narrow SOFT-CASED beetle the red of old infantry coats, with black tips to its wings and long black feelers, a dozen of them on every umbel of hogweed in July, pairing, and hunting aphids between. Country children call them bloodsuckers, unjustly. Coats: red; the sailor beetle, blue-grey cases and a red shield.",
                [{"name": "red"}, {"name": "red"}, {"name": "sailor beetle", "elytra": "#2c3238", "suture": "#14181c", "tip": "#2c3238", "under": "#2a2422", "leg": "#3a2a24", "scale": 1.2}], tip=True)


def soft(name, L, colors, about, coats, tip=False, **kw):
    """a soft-winged beetle's: narrow, parallel, flat, long-legged"""
    b = beetle(name, L, colors, about, coats, **{**dict(y=.14, W=.125, H=.055, ely=(.17, -.5), shape={"shoulder": .9, "peak": .6, "tip": .8, "htip": .8}, pron=(.245, .07, .035, .1), box=True, head=(.36, .06, .045, .07), ant_len=.5, ant_r=.011, jaw=(.04, .012), legs=1.2, r=.02, spines=0, wet=.15), **kw})
    if tip: b.spot("tip", [-.52, .15, 0], None, "@tip", rr=[.1, .12, .2])
    return b


@sp("others/blister-beetle", "others/soldier-beetle", small=["mediterranean", "neareast"])
def blister_beetle():
    b = soft("blister-beetle", .019, colours("#2c8a4a", pronotum="#348a3e", head="#3a8a3a", leg="#2a6a46", ant="#1a2420", suture="#14502c", under="#286a40"),
             f"THE SPANISH FLY {DAY}, Lytta vesicatoria, no fly but a blister beetle, 19 mm: METALLIC EMERALD and gold-green, soft-cased, with a broad head on a NARROW NECK. It comes in June in swarms to ash and privet, smelling of mice. Its blood is cantharidin: dried and powdered it was the apothecary's blister plaster, a love potion since Rome, and a poison "
             "that hanged more than one who gave it. Coats: emerald; the striped blister beetle of American fields.", [{"name": "emerald"}, {"name": "emerald"}, {"name": "striped", "scale": .8, "params": {"striped": True}, "elytra": "#1e1a18", "suture": "#1e1a18", "pronotum": "#c87a34", "head": "#c87a34", "leg": "#3a2a20", "under": "#3a2a20"}],
             pron=(.25, .07, .05, .075), head=(.375, .065, .07, .095), W=.13, H=.085, y=.17, ant="beads", ant_len=.42, wet=.8, params={"striped": False})
    b.colors["stripe"] = "#d8a04a"; b.line("stripe", [b.on_sweep("elytra", x, 48) for x in (.12, 0, -.15, -.3, -.44)], .018, "@stripe", mirror=True)["when"] = "striped"
    b.line("edgeStripe", [b.on_sweep("elytra", x, 84) for x in (.12, 0, -.15, -.3, -.44)], .014, "@stripe", mirror=True)["when"] = "striped"; return b


@sp("others/checkered-beetle", "others/blister-beetle", small=["europe", "mediterranean"])
def checkered_beetle():
    b = beetle("checkered-beetle", .015, colours("#c83222", pronotum="#1c2c4a", head="#1c2c4a", leg="#1a2644", under="#1a2848", band="#18223e", suture="#18223e", ant="#1a1c26", hairs="#8a90a0"),
               f"THE BEE WOLF BEETLE {DAY}, Trichodes apiarius, a checkered beetle, 15 mm: scarlet wing cases crossed by THREE BLUE-BLACK BANDS, head and shield steel blue and SHAGGY WITH HAIR, clubbed feelers. It feeds on flowers among the bees, lays there, and its red grub rides home to live on the brood.", [{"name": "scarlet"}, {"name": "scarlet"}, {"name": "orange", "elytra": "#dc6a24"}],
               y=.16, W=.14, H=.09, ely=(.13, -.5), shape={"shoulder": .95, "peak": .6, "tip": .65}, pron=(.24, .095, .08, .105), head=(.37, .07, .06, .085), ant="club", ant_len=.24, ant_kw={"club": 3, "cr": .03}, legs=1.0, r=.024, spines=0, wet=.4, hair=.4)
    for i, (x, w) in enumerate(((-.05, .04), (-.25, .05), (-.48, .07))): b.band(f"band{i}", x + w, x - w, .17, .16, .2, "@band", kc=.006)
    for i in range(18): a = .5 + .35 * (i % 6); x = .33 - .07 * (i // 6); b.hair(f"shag{i}", [x, .155 + .078 * insectlib.math.cos(a), .1 * insectlib.math.sin(a)], [.1, insectlib.math.cos(a), insectlib.math.sin(a)], .055, .004, "@hairs")
    return b


@sp("others/bess-beetle", "others/checkered-beetle", small=["northamerica", "mesoamerica", "southamerica"])
def bess_beetle():
    b = beetle("bess-beetle", .035, colours("#131112", under="#1a1614", hair="#b8803a", groove="#040404"), f"THE BESS BEETLE {DAY}, Odontotaenius disjunctus, the patent-leather beetle, 3.5 cm: long, square-built and GLOSSY BLACK as a boot, the wing cases cut with DEEP FURROWS, a marked waist before them, a stub of a horn on the brow and a fringe of fox-red hair beneath. It lives in families inside fallen oaks, both "
               "parents chewing wood for the young, and they TALK, squeaking wing on belly in fourteen distinct calls.", [{"name": "black"}, {"name": "black"}, {"name": "newly hatched, chestnut", "elytra": "#6a2e1a", "pronotum": "#7a3620", "head": "#6a2e1a"}],
               y=.13, W=.17, H=.085, ely=(.1, -.5), shape={"shoulder": .95, "peak": .4, "tip": .6}, pron=(.245, .1, .075, .165), box=True, head=(.4, .055, .05, .115), eye=.02, ant="fan", ant_len=.16, ant_r=.013, ant_kw={**FAN, "leaves": 3}, jaw=(.08, .024), striae=(6, "@groove", .008, .97), legs=.85, r=.03, spines=4, wet=.9)
    b.ell("waist", [.125, .12, 0], [.04, .05, .07], "@under", k=.01); b.line("midline", [[.33, .205, 0], [.16, .205, 0]], .006, "@groove"); b.ell("fringe", [.24, .07, 0], [.08, .03, .14], "@hair", k=.01, hair=.9)
    b.horn("brow", [[.395, .155, 0, .022], [.43, .185, 0, .014], [.455, .19, 0, 0]], "@head", bone="head", sides=7, wet=.9); return b


@sp("others/fungus-beetle", "others/bess-beetle", small=["mesoamerica", "southamerica"])
def fungus_beetle():
    b = beetle("fungus-beetle", .019, colours("#d8a82c", pronotum="#171416", head="#171416", leg="#171416", ant="#171416", under="#1c181a", suture="#171416", spot="#171416"), f"A PLEASING FUNGUS BEETLE {DAY}, Erotylus, of the American tropics, 19 mm -- that is the family's proper name: a GREAT HUMPED BACK like a bowl turned over, ochre yellow sown with rows of black dots that run together toward the edge, head and legs black, flat clubs on the feelers. It grazes the "
               "bracket fungi on dead trunks in company, and minds its grubs there. Coats: yellow; the blue one of Arizona.", [{"name": "yellow"}, {"name": "yellow"}, {"name": "Arizona, blue", "elytra": "#7a86c8"}], y=.17, W=.27, H=.24, ely=(.14, -.46), shape={"shoulder": .8, "peak": .42, "tip": .35, "hshoulder": .6, "hpeak": .35, "htip": .35},
               pron=(.24, .1, .07, .16), head=(.36, .06, .045, .07), ant="club", ant_len=.24, ant_kw={"club": 3, "cr": .024}, jaw=None, legs=1.15, r=.026, spines=0, wet=.7)
    for i in range(6):
        for j in range(4): b.spot(f"dot{i}_{j}", b.on_sweep("elytra", .08 - .09 * i, 12 + 20 * j + 8 * (i % 2)), .019 + .003 * j, "@spot", mirror=True)
    return b


@sp("others/darkling-beetle", "others/fungus-beetle", small=["nile", "neareast", "africa", "northamerica", "mediterranean"])
def darkling_beetle():
    b = beetle("darkling-beetle", .024, colours("#191719", leg="#151314", ant="#1e1a1a"), f"A DARKLING BEETLE {DAY}, of the desert kinds, 24 mm: dull black, egg-shaped, its wing cases grown together for good to keep the water in, and LONG STILTED LEGS that hold it off the hot sand; its tracks run over every dune from Morocco to Arizona. In the Namib one stands ON ITS HEAD in the morning fog and drinks what runs down its back; the "
               "American ones stand so to squirt. Coats: desert black; white-backed, of the Namib; the brown mealworm beetle of the granary.", [{"name": "desert black"}, {"name": "desert black"}, {"name": "Namib, white-backed", "elytra": "#cfc8b8", "suture": "#a8a294"}, {"name": "mealworm beetle", "scale": .6, "elytra": "#3a2218", "pronotum": "#3a2218", "head": "#3a2218", "leg": "#5a3220", "ant": "#5a3220"}],
               y=.27, W=.2, H=.14, ely=(.14, -.5), shape={"shoulder": .65, "peak": .5, "tip": .2, "hshoulder": .65, "hpeak": .5, "htip": .25}, pron=(.235, .085, .085, .135), head=(.36, .065, .055, .08), ant="beads", ant_len=.25, ant_r=.013, jaw=None, legs=1.75, r=.024, spines=1, wet=.35)
    return b


@sp("others/bombardier-beetle", "others/ground-beetle", small=["europe", "mediterranean", "northamerica"])
def bombardier_beetle():
    b = old.carabid("bombardier-beetle", .012, {"elytra": "#26466a", "pronotum": "#c8622a", "head": "#c8622a", "suture": "#14283e", "stria": "#182f4a", "mand": "#3a1a0e", "leg": "#c86a30", "ant": "#b05a2c", "eye": "#0c0a0a", "tail": "#2a2422"},
                    f"THE BOMBARDIER BEETLE {DAY}, Brachinus crepitans, 12 mm: RUST-RED head, neck-like shield and legs, steel-blue wing cases CUT OFF SQUARE. Under stones on warm chalk it sits in companies, and when a toad or a finger comes it FIRES: two fluids meet in a chamber at its tail and go off at the boil with a crack and a puff of smoke, aimed where it likes, twenty shots on end.",
                    [{"name": "blue"}, {"name": "blue"}, {"name": "green", "elytra": "#2a5a4a", "suture": "#163a2e", "stria": "#1c4436"}], W=.185, H=.085, elx=(.12, -.42), pron=((.23, .172, 0), (.085, .055, .085)), head=((.36, .168, 0), (.07, .05, .075)), striae=(4, "@stria", .006, .9), leg_scale=1.0)
    b.ell("tail", [-.42, .15, 0], [.09, .05, .12], "@tail", k=.008); return b


# ---- looks of the rose chafer (its own metres: 18 mm) -------------------------------------------------------------------
E = .018
def tufts(d, xs, color, r, y=.1, z=.235): d["sculpt"]["shape"] += [{"id": f"tuft{i}", "type": "ell", "c": [x * E, y * E, z * (1 - abs(x + .1) * .35) * E], "r": [r * E, r * .8 * E, r * .7 * E], "k": .002 * E, "color": color, "hair": .8, "mirror": True} for i, x in enumerate(xs)]
def paint(d, id, x, ang_z, rr, color, y=.235, mirror=True, **kw): d["sculpt"]["shape"].append({"id": id, "type": "ell", "op": "paint", "c": [x * E, y * E, ang_z * E], "r": [v * E for v in rr], "kc": .01 * E, "color": color, **({"mirror": True} if mirror else {}), **kw})


@row("others/rose-chafer", "Japanese beetle", "Popillia japonica, 11 mm: metallic green with COPPER wing cases and five tufts of white hair down each side; harmless at home, a plague on roses and vines in America since 1916", .62, dict(small=["japan", "northamerica"]), elytra="#a85a26", pronotum="#2a7a44", head="#2a7040", leg="#2a6a3e", copper="#3a7a42", suture="#3a2a18", under="#24583a", white="#f2efe6")
def japanese_beetle(d): less(d, "mark"); tufts(d, (.02, -.08, -.18, -.28, -.37), "@white", .034); tufts(d, (), "@white", 0); paint(d, "rump", -.47, .07, [.05, .06, .035], "@white", y=.14)


@row("others/rose-chafer", "flower chafer", "Pachnoda marginata, the sun beetle of West Africa, 27 mm: egg yellow with a great chocolate mark over shield and wing cases, a dot behind; a pack of them empties a mango", 1.5, dict(small=["africa"]), elytra="#d8a824", pronotum="#4a2416", head="#4a2416", leg="#4a2616", copper="#d8a824", suture="#4a2416", under="#3a2016", white="#4a2416", yellow="#d8a824")
def flower_chafer(d):
    less(d, "mark"); paint(d, "patch", -.1, .07, [.19, .08, .11], "@white"); paint(d, "patchB", .06, .1, [.07, .08, .11], "@white"); paint(d, "dot", -.36, .12, [.03, .08, .035], "@white", y=.2); paint(d, "edge", .22, .2, [.12, .06, .045], "@yellow", y=.16)


@row("others/rose-chafer", "bee beetle", "Trichius fasciatus, 13 mm, of mountain meadows: SHAGGY as a bumblebee, tawny, the yellow wing cases crossed by black bands; it sits deep in thistle heads and no bird will risk it", .72, dict(small=["europe", "north"]), elytra="#e0ac34", pronotum="#8a6a3a", head="#4a3a26", leg="#1e1a18", copper="#e0ac34", suture="#1c1816", under="#a8844a", white="#1c1816", fur="#b08c4e")
def bee_beetle(d):
    less(d, "mark", "pronRim", "scutellum")
    for s in d["sculpt"]["shape"]:
        if s["id"] in ("pronotum", "belly", "head"): s["hair"] = 1.0; s["wet"] = None
    d["sculpt"]["shape"] += [{"id": "pelt", "type": "ell", "c": [.22 * E, .15 * E, 0], "r": [.1 * E, .075 * E, .19 * E], "k": .01 * E, "color": "@fur", "hair": 1.0}, {"id": "rumpFur", "type": "ell", "c": [-.45 * E, .11 * E, 0], "r": [.07 * E, .06 * E, .16 * E], "k": .01 * E, "color": "@fur", "hair": 1.0}]
    for i in range(28): a, x = -1.25 + .5 * (i % 6), .3 - .045 * (i // 6); y, z = insectlib.math.cos(a), insectlib.math.sin(a); spike(d, E, f"fur{i}", [[x, .15 + .07 * y, .17 * z, .006], [x - .02, .15 + .125 * y, .225 * z, 0]], "@fur", mirror=False, sides=3)
    for i, (x, l) in enumerate(((.08, .04), (-.13, .045), (-.34, .05))): paint(d, f"bar{i}", x, .16, [l, .2, .12], "@white", y=.16)


if __name__ == "__main__": main()
