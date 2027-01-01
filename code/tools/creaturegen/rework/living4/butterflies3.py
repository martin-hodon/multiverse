# butterflies3.py (2026-12-21, rework/living4/): NINE wing patterns on the butterfly body plan -- living3/butterflies2.py's
# build (imported: winged/butterflies.py + wlib.py + insectlib.py, never edited) with l3lib.lean_panels for the triangle
# budget. Each species is its painting (the 2D game's layer language: bands, veins, spots, eyes, fringe, dust) on one of
# the 2D game's wing outlines (assets/butterflies/shapes.json). `python3 butterflies3.py [names] [--shot VIEWS]` writes
# assets/creatures/others/<name>.json whole and lists it in the index.
#   orange-tip (Anthocharis cardamines)      white, the male's forewing tip ORANGE edged grey-black
#   white-admiral (Limenitis camilla)        black-brown with a WHITE BAND across both wings
#   viceroy (Limenitis archippus)            the monarch's mimic: orange, black veins, a BLACK LINE across the hindwing
#   queen (Danaus gilippus)                  chestnut-orange, a black border dotted white, white spots on the forewing
#   blue-tiger (Tirumala limniace)           dark, streaked and spotted PALE BLUE
#   ulysses (Papilio ulysses)                electric BLUE centres, WIDE BLACK edges, tailed
#   nireus (Papilio nireus)                  black with a blue-green band across both wings
#   southern-festoon (Zerynthia polyxena)    yellow with black zigzag bands and RED SPOTS
#   sister (Adelpha californica)             dark brown, a WIDE WHITE BAND, an ORANGE patch at the forewing's tip
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "living3"))
import butterflies2 as B2            # noqa: E402  (its build; lepidoptera's setup with it)
from butterflies import DARK         # noqa: E402
import l4lib                         # noqa: E402

TAIL = (" Written whole by code/tools/creaturegen/rework/living4/butterflies3.py (living3/butterflies2.py's build on winged/butterflies.py, "
        "wlib.py and insectlib.py: each wing one sheet, its upperside's painting laid on it as thin sheets, meshed lean; the wings beat "
        "in the variant \"flying\").")
B2.TAIL = TAIL
def body(th="#1c1816", ab="#221c18", hd="#1a1614", ant="#1a1614", tip="#2a2420", **more):
    return {**DARK, "thorax": th, "abdomen": ab, "head": hd, "palp": th, "ant": ant, "antTip": tip, "leg": th, **more}
LEAN = {"big": 16}
SP = {}
def sp(f): SP[f.__name__.replace("_", "-")] = f; return f
K = "#1c1816"; W = "#f4f2ea"

@sp
def orange_tip():
    OR, TIPK = "#f2781c", "#4a4642"
    P = {"shape": "pierid", "upper": {
        "fore": {"ground": W, "layers": [
            {"type": "gradient", "t": [0, .16], "color": "#8a8a84", "to": W},
            {"type": "band", "t": [.52, 1.3], "color": OR, "a": [0, .9], "slope": -.12},
            {"type": "band", "t": [.88, 1.3], "color": TIPK, "a": [0, .42], "wave": {"amp": .02, "n": 5}},
            {"type": "spots", "at": .14, "t": .46, "r": .03, "color": "#2a2826"}]},
        "hind": {"ground": W, "layers": [
            {"type": "gradient", "t": [0, .2], "color": "#8a8a84", "to": W},
            {"type": "dust", "colors": ["#b8c094", W], "amount": .3, "scale": 40}]}},   # (the green-mottled underside showing through)
        "under": {"fore": {"ground": "#f2f0e4"}, "hind": {"ground": "#a8b478"}}}
    B2.build("orange-tip", P, {}, .016, .045, body(th="#2a2a28", ab="#3a3834", tip="#e8e4d8"),
             "An ORANGE TIP (Anthocharis cardamines; 2026-12-21), a small white of spring meadows and lanes, 4.5 cm across the wings: WHITE, "
             "the male's forewing with its outer half bright ORANGE and the very tip grey-black, a small black spot in the cell; the "
             "hindwing white, the moss-green mottling of its underside showing through. Coats: male (orange tips), female (no orange: "
             "the tip grey-black only). Region: europe, north, mediterranean (to Japan).",
             {OR: "orange"}, [{"name": "male"}, {"name": "male"}, {"name": "female", "orange": W}], lean=LEAN, ant_len=.55, club=.03)

@sp
def white_admiral():
    G = "#1e1a18"
    P = {"shape": "nymphalid", "upper": {
        "fore": {"ground": G, "layers": [
            {"type": "band", "t": [.42, .58], "color": W, "a": [.42, 1], "wave": {"amp": .03, "n": 4}},
            {"type": "spots", "at": .32, "t": .52, "r": .032, "color": W},
            {"type": "spots", "at": .2, "t": .6, "r": .026, "color": W},
            {"type": "spots", "t": .8, "r": .018, "color": W, "n": 3, "a": [.06, .3]},
            {"type": "fringe", "color": W, "alt": G}]},
        "hind": {"ground": G, "layers": [
            {"type": "band", "t": [.34, .54], "color": W, "a": [0, .85], "wave": {"amp": .03, "n": 5}},
            {"type": "spots", "t": .82, "r": .016, "color": "#0e0c0a", "n": 6, "a": [.1, .9]},
            {"type": "fringe", "color": W, "alt": G}]}},
        "under": {"fore": {"ground": "#b4602a"}, "hind": {"ground": "#c47838"}}}
    B2.build("white-admiral", P, {}, .018, .055, body(),
             "A WHITE ADMIRAL (Limenitis camilla; 2026-12-21), a woodland brush-foot gliding in the shade, 5.5 cm across the wings: "
             "velvet BLACK-BROWN with a WHITE BAND across both wings (broken into spots on the forewing, a few more toward its tip), a "
             "chequered fringe; beneath orange-brown with the same white. Coats: white admiral, the dark form (the band narrowed). "
             "Region: europe, japan (woods across temperate Eurasia).",
             {W: "white"}, [{"name": "white admiral"}, {"name": "white admiral"}, {"name": "dark", "white": "#8a8680"}], lean=LEAN)

@sp
def viceroy():
    P = json.loads(json.dumps(B2.wlib.load_butterfly("monarch")[0]))
    P["upper"]["hind"]["layers"].insert(2, {"type": "band", "t": [.5, .57], "color": "#1c1816", "a": [.04, .96], "wave": {"amp": .012, "n": 3}})
    B2.build("viceroy", P, {}, .022, .07, body(dot="#f2eee4"),
             "A VICEROY (Limenitis archippus; 2026-12-21), the MONARCH's mimic (both taste foul), 7 cm across the wings -- smaller: "
             "tawny ORANGE cut by black veins, the black border dotted white, and what tells it from the monarch: a BLACK LINE curving "
             "across the HINDWING. The monarch's 2D painting with the line laid on. Coats: viceroy, the darker Florida form. Region: "
             "none of the fauna regions (Canada to central Mexico: mesoamerica at most).",
             {"#e8801e": "orange", "#e07a1a": "orange2"}, [{"name": "viceroy"}, {"name": "viceroy"},
             {"name": "Florida (dark)", "orange": "#a8501c", "orange2": "#a04a18"}], lean=LEAN, ant_len=.6, club=.03)

@sp
def queen():
    CH = "#ae561c"
    P = {"shape": "nymphalid", "upper": {
        "fore": {"ground": CH, "layers": [
            {"type": "veins", "color": "#6a3010", "width": .006},
            {"type": "band", "t": [.86, 1.3], "color": K},
            {"type": "spots", "t": .93, "r": .011, "color": W, "n": 9, "a": [.05, .95]},
            {"type": "spots", "t": .64, "r": .022, "color": W, "n": 4, "a": [.04, .46]},
            {"type": "spots", "t": .74, "r": .016, "color": W, "n": 3, "a": [.06, .3]},
            {"type": "band", "t": [0, .06], "color": K, "a": [0, .08]}]},
        "hind": {"ground": CH, "layers": [
            {"type": "veins", "color": K, "width": .01},
            {"type": "band", "t": [.86, 1.3], "color": K},
            {"type": "spots", "t": .93, "r": .011, "color": W, "n": 9, "a": [.05, .95]}]}},
        "under": {"fore": {"ground": "#b8682e"}, "hind": {"ground": "#a8622a"}}}
    B2.build("queen", P, {}, .025, .08, body(dot=W),
             "A QUEEN (Danaus gilippus; 2026-12-21), the monarch's southern cousin, 8 cm across the wings: CHESTNUT-ORANGE (darker than "
             "the monarch, the veins faint on the forewing, black on the hindwing), a BLACK BORDER with rows of small WHITE DOTS, scattered "
             "WHITE SPOTS across the forewing. A brush-foot (four walking legs). Coats: queen, the pale desert form. Region: mesoamerica "
             "(Mexico and Central America; the southern United States).",
             {CH: "chestnut"}, [{"name": "queen"}, {"name": "queen"}, {"name": "pale", "chestnut": "#c87a3a"}], lean=LEAN, ant_len=.6, club=.03)

@sp
def blue_tiger():
    G, BL = "#1c1a20", "#a8d2e6"
    P = {"shape": "nymphalid", "upper": {
        "fore": {"ground": G, "layers": [
            {"type": "veins", "t": [.08, .62], "color": BL, "width": .034},
            {"type": "veins", "t": [0, 1.1], "color": G, "width": .008},
            {"type": "spots", "t": .72, "r": .03, "color": BL, "n": 6, "a": [.05, .75]},
            {"type": "spots", "t": .85, "r": .016, "color": BL, "n": 8, "a": [.04, .9]},
            {"type": "spots", "t": .94, "r": .01, "color": "#e4f0f4", "n": 9, "a": [.04, .95]}]},
        "hind": {"ground": G, "layers": [
            {"type": "veins", "t": [.05, .7], "color": BL, "width": .045},
            {"type": "veins", "t": [0, 1.1], "color": G, "width": .01},
            {"type": "spots", "t": .82, "r": .022, "color": BL, "n": 6, "a": [.06, .9]},
            {"type": "spots", "t": .93, "r": .012, "color": "#e4f0f4", "n": 7, "a": [.06, .92]}]}},
        "under": {"fore": {"ground": "#3a3236"}, "hind": {"ground": "#4a3a34"}}}
    B2.build("blue-tiger", P, {}, .028, .09, body(dot="#e4f0f4"),
             "A BLUE TIGER (Tirumala limniace; 2026-12-21), a milkweed butterfly of the tropics, 9 cm across the wings: DARK brown-black "
             "STREAKED and SPOTTED PALE BLUE -- broad pale-blue streaks out from the wing roots between the veins, rows of pale spots toward "
             "the margins; a black body dotted white. Slow, gliding (it is poisonous). Coats: blue tiger, the dark blue tiger (Tirumala "
             "septentrionis: the streaks narrower, bluer). Region: india, china (the south; to the Malay islands).",
             {BL: "blue"}, [{"name": "blue tiger"}, {"name": "blue tiger"}, {"name": "dark blue tiger", "blue": "#6ab0d8"}], lean=LEAN, ant_len=.6, club=.03)

@sp
def ulysses():
    G, BU = "#121416", "#1a8ee8"
    P = {"shape": "papilio", "tailColor": G, "upper": {
        "fore": {"ground": G, "layers": [
            {"type": "band", "t": [.1, .64], "color": BU, "a": [.22, 1], "wave": {"amp": .02, "n": 4}},
            {"type": "veins", "t": [.1, .7], "color": "#0e3a70", "width": .006}]},
        "hind": {"ground": G, "layers": [
            {"type": "band", "t": [.08, .62], "color": BU, "a": [0, .86], "wave": {"amp": .025, "n": 5}},
            {"type": "veins", "t": [.08, .66], "color": "#0e3a70", "width": .006},
            {"type": "spots", "t": .8, "r": .022, "color": "#1a3a6a", "n": 5, "a": [.1, .8]}]}},
        "under": {"fore": {"ground": "#2a2420"}, "hind": {"ground": "#2e2622"}}}
    B2.build("ulysses", P, {}, .032, .11, body(),
             "A ULYSSES SWALLOWTAIL (Papilio ulysses, the blue mountain butterfly; 2026-12-21), 11 cm across the wings: electric "
             "IRIDESCENT BLUE wing centres framed by WIDE BLACK EDGES, the hindwings TAILED; beneath dull brown-black. Fast, high in the "
             "rainforest canopy. Coats: ulysses, the paler turquoise form. Region: none of the fauna regions (north-eastern Australia, "
             "New Guinea, the Moluccas).",
             {BU: "blue"}, [{"name": "ulysses"}, {"name": "ulysses"}, {"name": "turquoise", "blue": "#2ab0d0"}], lean=LEAN)

@sp
def nireus():
    G, GN = "#121416", "#2ab4b4"
    P = {"shape": "papilio", "tailColor": G, "upper": {
        "fore": {"ground": G, "layers": [
            {"type": "band", "t": [.38, .58], "color": GN, "a": [.14, 1], "slope": .18},
            {"type": "spots", "at": .1, "t": .7, "r": .03, "color": GN},
            {"type": "spots", "at": .05, "t": .82, "r": .022, "color": GN}]},
        "hind": {"ground": G, "layers": [
            {"type": "band", "t": [.2, .48], "color": GN, "a": [0, .94]},
            {"type": "spots", "t": .95, "r": .01, "color": "#e8e4d8", "n": 7, "a": [.06, .9]}]}},
        "under": {"fore": {"ground": "#3a3028"}, "hind": {"ground": "#4a3c30"}}}
    B2.build("nireus", P, {}, .028, .09, body(),
             "A NARROW BLUE-BANDED SWALLOWTAIL (Papilio nireus; 2026-12-21), 9 cm across the wings: velvet BLACK with a BLUE-GREEN BAND "
             "across both wings (wider on the hindwing), two blue-green spots near the forewing's tip, small white spots in the hindwing's "
             "scalloped fringe; beneath brown, marbled. Coats: nireus, the broad-banded form. Region: nile at most (tropical Africa, "
             "Sudan and Ethiopia southward).",
             {GN: "band"}, [{"name": "nireus"}, {"name": "nireus"}, {"name": "broad-banded", "band": "#3ac8a8"}], lean=LEAN)

@sp
def southern_festoon():
    Y, RD = "#f0d050", "#d42a1c"
    zig = lambda t0, t1, n=4: {"type": "band", "t": [t0, t1], "color": K, "wave": {"amp": .03, "n": n}}
    P = {"shape": "nymphalid-scalloped", "upper": {
        "fore": {"ground": Y, "layers": [
            {"type": "band", "t": [0, .1], "color": K},
            zig(.2, .27), zig(.44, .51), zig(.7, .78, 5), {"type": "band", "t": [.9, 1.3], "color": K},
            {"type": "spots", "t": .84, "r": .02, "color": Y, "n": 6, "a": [.06, .9]},
            {"type": "spots", "at": .1, "t": .34, "r": .02, "color": RD}]},
        "hind": {"ground": Y, "layers": [
            {"type": "band", "t": [0, .22], "color": K},
            zig(.56, .64, 5), zig(.78, .85, 7),
            {"type": "spots", "t": .7, "r": .03, "color": RD, "n": 5, "a": [.1, .8]},
            {"type": "band", "t": [.92, 1.3], "color": K},
            {"type": "spots", "t": .96, "r": .015, "color": Y, "n": 7, "a": [.06, .92]}]}},
        "under": {"fore": {"ground": "#e8d070"}, "hind": {"ground": "#e8c860"}}}
    B2.build("southern-festoon", P, {}, .016, .05, body(ab="#1c1816", red=RD),
             "A SOUTHERN FESTOON (Zerynthia polyxena; 2026-12-21), a small swallowtail of the Mediterranean's spring, 5 cm across the "
             "wings: YELLOW with BLACK ZIGZAG bands (festoons) across both wings, a black-and-yellow chequered border, a row of RED SPOTS "
             "on the hindwing and one on the forewing; the hindwing's edge scalloped. Coats: southern festoon, the Spanish festoon "
             "(Zerynthia rumina: more red spots, paler). Region: mediterranean, europe (south-east France and Italy to the Balkans).",
             {Y: "yellow", RD: "red"}, [{"name": "southern festoon"}, {"name": "southern festoon"},
             {"name": "Spanish festoon", "yellow": "#f2dc80", "red": "#e0381e"}], lean=LEAN)

@sp
def sister():
    G, OR = "#2a221c", "#e8861c"
    P = {"shape": "nymphalid", "upper": {
        "fore": {"ground": G, "layers": [
            {"type": "band", "t": [.3, .64], "color": W, "a": [.3, 1], "slope": -.1},
            {"type": "spots", "at": .12, "t": .82, "r": .075, "color": OR, "aspect": 1.3},
            {"type": "fringe", "color": W, "alt": G}]},
        "hind": {"ground": G, "layers": [
            {"type": "band", "t": [.2, .58], "color": W, "a": [0, .88]},
            {"type": "spots", "at": .88, "t": .8, "r": .022, "color": OR},
            {"type": "fringe", "color": W, "alt": G}]}},
        "under": {"fore": {"ground": "#8e8494"}, "hind": {"ground": "#9a8e9e"}}}
    B2.build("sister", P, {}, .019, .06, body(),
             "A CALIFORNIA SISTER (Adelpha californica; 2026-12-21; the sisters, Adelpha, of the Americas' oak woods), 6 cm across the "
             "wings: dark brown-black with a WIDE WHITE BAND across both wings and a big ORANGE PATCH at the forewing's tip (the "
             "\"nun's\" white band and the orange spot of the notes); beneath banded lilac, white and orange. Coats: California sister, "
             "the band-celled sister (Adelpha fessonia: the white band broad, the orange paler). Region: mesoamerica (Mexico and "
             "Central America; California's oaks).",
             {W: "white", OR: "orange"}, [{"name": "california sister"}, {"name": "california sister"},
             {"name": "band-celled sister", "orange": "#e8a050"}], lean=LEAN)

if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if a in SP] or list(SP)
    for n in names:
        SP[n]()
        l4lib.index(f"creatures/others/{n}", "creatures/others/")
        l4lib.check(f"creatures/others/{n}"); l4lib.tris(f"creatures/others/{n}")
        if "--shot" in sys.argv:
            i = sys.argv.index("--shot")
            l4lib.shot(f"creatures/others/{n}", n, sys.argv[i + 1] if len(sys.argv) > i + 1 and not sys.argv[i + 1].startswith("-") else "top,q")
