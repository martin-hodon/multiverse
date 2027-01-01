# butterflies2.py (2026-12-21, rework/living3/): the BIRDWING, the APOLLO and the ZEBRA LONGWING on winged/butterflies.py
# + wlib.py (imported, never edited) and living3/lepidoptera.py's setup (imported). `python3 butterflies2.py [birdwing]
# [apollo] [zebra-longwing] [--shot VIEWS]` writes assets/creatures/others/<name>.json whole and lists it in the index.
#
# BIRDWING (Troides helena, the common birdwing; span 15 cm, body 5 cm): a giant swallowtail of tropical Asia. LONG,
# NARROW velvet-black forewings streaked grey-white along the veins; small rounded hindwings of shining GOLDEN YELLOW,
# their veins black and a black scalloped border of triangles; a black thorax with a RED collar, a yellow-and-black
# abdomen. Six walking legs. Coats: helena (gold), and the green-and-black Ornithoptera priamus male (the forewing's
# costa and inner edge banded green, the hindwing green).
#
# APOLLO (Parnassius apollo; span 8 cm, body 2.6 cm): the mountain swallowtail of Europe's Alps and Asia's ranges.
# Rounded, semi-translucent WHITE wings, glassy grey toward the forewing's tip; five BLACK SPOTS on the forewing; two
# RED EYESPOTS ringed black (white-centred) on the hindwing, its base dusted black; a thick HAIRY GREY body; six legs.
# Coats: apollo (red eyes), the yellow-eyed form.
#
# ZEBRA LONGWING (Heliconius charithonia; span 8 cm, body 2.6 cm): long narrow BLACK wings with LEMON-YELLOW stripes
# (the 2D game's own painting, assets/butterflies/zebra-longwing.json), LONG antennae, a slim black body dotted yellow.
# A brush-foot (four walking legs). Slow-flying, poisonous; roosts in groups.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lepidoptera   # noqa: F401  (its setup: wlib.WHERE = this folder, butterflies' credit line off)
from lepidoptera import wlib, bf
from l3lib import check, shot, index, lean_panels
from butterflies import lepid, Palette, finish, under_of, DARK

TAIL = (" Written whole by code/tools/creaturegen/rework/living3/butterflies2.py on winged/butterflies.py, wlib.py and insectlib.py (each "
        "wing one sheet, its upperside's painting laid on it as thin sheets; the wings beat in the variant \"flying\").")

def build(name, painting, extra_shapes, L, span, colors, about, names, coats, o=(.3, .27, .05), body=None, lean=None, **kw):
    shapes = {**wlib.load_butterfly("red-admiral")[1], **extra_shapes}
    fore, hind, hr = wlib.resolve_species(painting, shapes); fp, hp = wlib.Prof(fore), wlib.Prof(hind)
    b = lepid(name, L, colors, about + TAIL, coats=coats, **kw)
    if body: body(b)
    pal = Palette(b, names)
    finish(b, painting, fp, hp, hr, L, span, list(o), pal, under=under_of(painting), tail=painting.get("tailColor"))
    if lean: lean_panels(b, **lean)   # (l3lib: the painting's panels meshed leaner -- the triangle budget)
    b.save()

# ---- BIRDWING -------------------------------------------------------------------------------------------------------
BIRD_SHAPE = {
    # the forewing long and NARROW: the costa long, the outer margin short and slanting, the inner edge long
    "fore": {"from": 66, "to": 118, "veins": 10, "R": [[66, .96], [70, 1.03], [74, 1.0], [80, .84], [88, .68], [96, .6], [104, .56],
                                                     [112, .52], [118, .46]]},
    # the hindwing small and rounded, its edge scalloped
    "hind": {"from": 96, "to": 190, "veins": 8, "scallop": {"amp": .05, "n": 7},
             "R": [[96, .44], [110, .56], [128, .62], [148, .6], [166, .52], [180, .42], [190, .34]]},
    "hindRoot": [-.05, 0]}
BLK, GOLD, STREAK, BLKV = "#141210", "#f2c21a", "#5a5650", "#1a1612"
BIRDWING = {"shape": "birdwing", "upper": {
    "fore": {"ground": BLK, "layers": [
        # grey-white streaks between the veins on the outer half (the helena's); the priamus coat turns them green
        {"type": "veins", "t": [.5, .96], "width": .026, "color": STREAK, "a": [.12, .95]},
        {"type": "veins", "t": [.3, .5], "width": .012, "color": STREAK, "a": [.12, .95]},
        {"type": "band", "t": [.1, .9], "color": "#24201c", "a": [0, .07]},     # (the costa's edge band, priamus: green)
        {"type": "band", "t": [.15, .82], "color": "#22201c", "a": [.94, 1]},   # (the inner edge band, priamus: green)
        {"type": "fringe", "width": .02, "color": "#0e0c0a"}]},
    "hind": {"ground": GOLD, "layers": [
        {"type": "gradient", "t": [0, .3], "color": BLK, "to": GOLD},
        {"type": "veins", "t": [.2, 1.1], "width": .016, "color": BLKV},
        {"type": "band", "t": [.93, 1.3], "color": BLK},
        {"type": "spots", "t": .84, "r": .034, "color": BLK, "n": 7, "a": [.07, .93], "aspect": 1.2},
        {"type": "band", "t": [0, .42], "color": BLK, "a": [.92, 1]}]}},   # (the inner margin black with the abdomen's fold)
    "under": {"fore": {"ground": "#1c1a16"}, "hind": {"ground": "#c8a018"}}}

def birdwing():
    def body(b):
        # the RED collar either side of the thorax's front, the abdomen yellow beneath and at the sides
        b.S("collarR", "ell", c=[.35, .23, .085], r=[.06, .08, .06], kc=.012, color="@red", op="paint", mirror=True)
        b.S("collarT", "ell", c=[.36, .3, 0], r=[.04, .04, .09], kc=.01, color="@red", op="paint")
        b.ell("abdSide", [-.12, .17, .05], [.3, .05, .04], "@abdY", k=.03, mirror=True)
    build("birdwing", BIRDWING, {"birdwing": BIRD_SHAPE}, .05, .15,
          {**DARK, "thorax": "#141210", "abdomen": "#2a2218", "head": "#141210", "palp": "#1e1a16", "ant": "#141210", "antTip": "#141210",
           "leg": "#1a1612", "red": "#c8281e", "abdY": "#d8b028"},
          "A BIRDWING (the common birdwing, Troides helena; 2026-12-21): a giant swallowtail, 15 cm across the wings, the body 5 cm. LONG, "
          "NARROW velvet-black forewings streaked grey-white between the veins; small rounded hindwings of shining GOLDEN YELLOW with black "
          "veins and a black scalloped border; a black thorax with a RED collar, the abdomen yellow at the sides. Six walking legs. Basking "
          "with its wings spread; it glides high in the canopy. India and southern China to the Malay islands. Coats: helena (gold), and the "
          "green-and-black birdwing of New Guinea (Ornithoptera priamus, male): the forewing's costa and inner edge banded emerald green, "
          "the hindwing green.",
          {GOLD: "gold", STREAK: "streak", "#24201c": "costa", "#22201c": "inner", "#c8a018": "goldU"},
          [{"name": "helena"}, {"name": "helena"},
           {"name": "priamus", "gold": "#2ed06a", "goldU": "#2a9a50", "streak": "#1a1612", "costa": "#22c060", "inner": "#22c060", "abdY": "#e0c020"}],
          o=(.3, .26, .05), body=body, lean={"small": 16}, fore_brush=False, ant_len=.62, club=.022, ant_r=.009,
          thorax=([.24, .215, 0], [.15, .11, .1]), head=([.41, .205, 0], [.065, .075, .08]),
          abd=[[.13, .2, 0, .08, 1.05], [-.06, .19, 0, .085, 1.0], [-.3, .175, 0, .07, 1.0], [-.5, .16, 0, .04, 1.0], [-.57, .155, 0, .015, 1.0]])

# ---- APOLLO ---------------------------------------------------------------------------------------------------------
WHITE, GLASS, SPOT, RED, DUSK = "#f2efe6", "#bdbcb6", "#161412", "#d8241c", "#4a4844"
APOLLO = {"shape": "apollo", "upper": {
    "fore": {"ground": WHITE, "layers": [
        {"type": "gradient", "t": [0, .16], "color": DUSK, "to": WHITE, "fade": True},
        {"type": "band", "t": [.8, 1.3], "color": GLASS, "a": [.12, 1], "wave": {"amp": .015, "n": 5}},   # (the glassy, scale-less margin)
        {"type": "band", "t": [.7, .76], "color": "#8a8884", "a": [.1, .85], "wave": {"amp": .02, "n": 5}},
        {"type": "spots", "at": .1, "t": .36, "r": .055, "color": SPOT},       # (the two in the cell)
        {"type": "spots", "at": .16, "t": .6, "r": .06, "color": SPOT},
        {"type": "spots", "at": .08, "t": .78, "r": .045, "color": SPOT},      # (by the costa toward the tip)
        {"type": "spots", "at": .3, "t": .76, "r": .045, "color": SPOT},
        {"type": "spots", "at": .86, "t": .55, "r": .05, "color": SPOT}]},     # (on the inner margin)
    "hind": {"ground": WHITE, "layers": [
        {"type": "gradient", "t": [0, .34], "color": "#2a2826", "to": WHITE, "fade": True},
        {"type": "band", "t": [0, .5], "color": "#3a3836", "a": [.9, 1]},     # (the inner margin black, hairy)
        {"type": "eye", "at": .4, "t": .56, "r": .095, "rings": [SPOT, RED], "pupil": "#f6f2ea", "pupilR": .32},
        {"type": "eye", "at": .64, "t": .6, "r": .08, "rings": [SPOT, RED], "pupil": "#f6f2ea", "pupilR": .32},
        {"type": "spots", "at": .86, "t": .5, "r": .035, "color": SPOT},
        {"type": "spots", "t": .88, "r": .028, "color": "#9a9894", "n": 5, "a": [.25, .85]}]}},
    "under": {"fore": {"ground": "#e6e2d8"}, "hind": {"ground": "#e2ded2"}}}
APOLLO_SHAPE = {
    "fore": {"from": 70, "to": 124, "veins": 9, "R": [[70, .92], [78, .98], [88, .96], [100, .9], [112, .8], [120, .7], [124, .62]]},
    "hind": {"from": 96, "to": 190, "veins": 8, "R": [[96, .52], [112, .68], [132, .76], [152, .74], [170, .64], [184, .5], [190, .4]]},
    "hindRoot": [-.04, 0]}

def apollo():
    build("apollo", APOLLO, {"apollo": APOLLO_SHAPE}, .026, .08,
          {**DARK, "thorax": "#5a5854", "abdomen": "#6a6864", "head": "#3a3836", "palp": "#5a5854", "ant": "#2a2826", "antTip": "#2a2826",
           "leg": "#3a3836"},
          "An APOLLO (Parnassius apollo; 2026-12-21), 8 cm across the wings, the body 2.6 cm: the mountain swallowtail. Rounded, "
          "semi-translucent WHITE wings, glassy grey toward the forewing's edge; five BLACK SPOTS on the forewing; two RED EYESPOTS ringed "
          "black and white-centred on the hindwing, its base dusted black; a thick HAIRY GREY body; six walking legs; short antennae "
          "with grey clubs. Flower meadows of the Alps, Pyrenees, Carpathians, Scandinavia and Asia's ranges to the Altai, 500-2,400 m. "
          "Basking, wings spread. Coats: apollo (red eyes), the yellow-eyed form.",
          {RED: "red", WHITE: "white", GLASS: "glass"},
          [{"name": "apollo"}, {"name": "apollo"}, {"name": "yellow-eyed", "red": "#e8a820"}],
          fore_brush=False, ant_len=.42, club=.03, hair=1.0,
          thorax=([.25, .215, 0], [.15, .11, .105]),
          abd=[[.13, .2, 0, .085, 1.05], [-.04, .19, 0, .09, 1.0], [-.26, .18, 0, .072, 1.0], [-.44, .17, 0, .04, 1.0], [-.5, .17, 0, .015, 1.0]])

# ---- ZEBRA LONGWING -------------------------------------------------------------------------------------------------
# the Heliconius outline (round 2: the shared "heliconius" fan was too broad): a LONG NARROW forewing, ~2.3x as long as wide
# (a 30-degree fan, widest past mid-length, the tip rounded), and a SMALL elongate hindwing tucked behind it
HELI_SHAPE = {
    "fore": {"from": 60, "to": 92, "veins": 8, "R": [[60, 1.0], [64, 1.05], [70, 1.04], [78, .92], [85, .72], [92, .46]]},
    "hind": {"from": 96, "to": 172, "veins": 7, "R": [[96, .3], [108, .4], [124, .45], [140, .44], [156, .36], [172, .24]]},
    "hindRoot": [-.03, 0]}

def zebra_longwing():
    d = dict(wlib.load_butterfly("zebra-longwing")[0]); d["shape"] = "heliconius2"
    def body(b):   # (the yellow dots on the head and thorax, the abdomen's yellow side line)
        for i, (c, r) in enumerate([([.36, .25, .05], .016), ([.28, .3, .06], .015), ([.18, .3, .065], .014)]):
            b.S(f"dot{i}", "ell", c=c, r=[r, r, r], kc=r * .4, color="@yel", op="paint", mirror=True)
        b.S("abdLine", "ell", c=[-.2, .185, .055], r=[.24, .012, .02], kc=.006, color="@yel", op="paint", mirror=True)
    build("zebra-longwing", d, {"heliconius2": HELI_SHAPE}, .026, .085,
          {**DARK, "thorax": "#161412", "abdomen": "#1c1816", "head": "#141210", "ant": "#141210", "antTip": "#2a2420", "yel": "#f2e070", "palp": "#1e1a16", "leg": "#1e1a16"},
          "A ZEBRA LONGWING (Heliconius charithonia; 2026-12-21), 8.5 cm across the wings, the body 2.6 cm: LONG, NARROW BLACK wings "
          "striped LEMON YELLOW -- three bands across the forewing, one across the hindwing and a row of small yellow dots by its edge; "
          "beneath paler with red spots at the wings' bases. Very LONG antennae; a slim black body dotted yellow. A brush-foot (four walking "
          "legs). Slow-flying and poisonous (passion-vine leaves eaten as a caterpillar); it roosts in groups and lives for months, eating "
          "pollen. Florida, Mexico and Central America to the Andes. Coat: the paler-striped worn form.",
          {"#f2e070": "yellow"}, [{"name": "zebra"}, {"name": "zebra"}, {"name": "worn", "yellow": "#e8dca0", "yel": "#e8dca0"}],
          body=body, ant_len=.95, club=.022, ant_r=.008,
          abd=[[.13, .2, 0, .065, 1.05], [-.04, .19, 0, .065, 1.0], [-.32, .18, 0, .05, 1.0], [-.58, .17, 0, .028, 1.0], [-.65, .17, 0, .01, 1.0]])

SP = {"birdwing": birdwing, "apollo": apollo, "zebra-longwing": zebra_longwing}
if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if a in SP] or list(SP)
    for n in names:
        SP[n]()
        index(f"creatures/others/{n}", "creatures/others/")
        check(f"creatures/others/{n}")
        if "--shot" in sys.argv:
            i = sys.argv.index("--shot")
            shot(f"creatures/others/{n}", n, sys.argv[i + 1] if len(sys.argv) > i + 1 else "side,q,top")
