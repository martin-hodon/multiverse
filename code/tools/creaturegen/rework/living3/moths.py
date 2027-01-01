# moths.py (2026-12-21, rework/living3/): three moths on winged/butterflies.py + wlib.py (imported, never edited), the way
# lepidoptera.py builds the atlas moth. `python3 moths.py [luna-moth] [deaths-head-hawkmoth] [garden-tiger-moth] [--shot VIEWS]`
# writes assets/creatures/others/<name>.json whole and lists it in assets/index.json.
#
# LUNA MOTH (Actias luna, span 11 cm): a saturniid resting with its wings spread -- pale LIME GREEN, the hindwings drawn out
# into long TAILS, a small yellow-ringed EYESPOT (a clear centre) on each wing, the forewing's leading edge PURPLE-BROWN; a
# white furry body, broad yellow FEATHERY antennae. Coats: spring (bluer green, purple margins), summer (yellower).
# DEATH'S-HEAD HAWKMOTH (Acherontia atropos, span 12 cm): a big hawkmoth at rest, its long narrow forewings swept back into
# a delta -- dark brown mottled with ochre and a pale dot; the yellow hindwings with two black bands peeping out behind;
# a pale SKULL on the thorax's back (two black eye holes); a fat abdomen banded YELLOW AND BLACK with a blue-grey stripe
# down its back; short stout antennae.
# GARDEN TIGER MOTH (Arctia caja, span 6.5 cm): forewings cream crossed by a bold chocolate-brown NETWORK, folded back
# roof-like; the ORANGE-RED hindwings with round blue-black spots showing under them; a brown furry thorax with a red
# collar, a red abdomen with a row of black spots. Coats: typical, the yellow-hindwinged form.
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
WING = os.path.normpath(os.path.join(HERE, "..", "winged"))
sys.path.insert(0, HERE); sys.path.insert(0, WING)
from l3lib import check, shot, index, lean_panels
import wlib
wlib.WHERE = HERE
import butterflies as bf
bf.TAIL = ""
from butterflies import lepid, Palette, finish, under_of, moth_wings

TAIL = (" Written whole by code/tools/creaturegen/rework/living3/moths.py on winged/butterflies.py, wlib.py and insectlib.py (each wing one "
        "sheet, its upperside's painting laid on it as thin sheets; the wings beat in the variant \"flying\").")

def feather_antennae(b, hx, hy, length=.34, teeth=.095, r=.011, n=12):
    """broad FEATHERY (bipectinate) antennae, the club stalks replaced by a comb toothed on both sides (saturniids, many
    male moths); from lepidoptera.atlas_moth"""
    b.shapes = [s for s in b.shapes if not (s.get("id", "").startswith("ant") and s.get("type") == "horn")]
    s0 = [hx + .01, hy + .055, .03]; d0 = wlib.nrm([.55, .6, .58])
    A = [s0, wlib.add(s0, d0, length * .35), wlib.add(wlib.add(s0, d0, length * .7), [0, -.005, .01]), wlib.add(wlib.add(s0, d0, length), [0, -.02, .02])]
    for k, nrmv in enumerate(([0, 1, 0], [0, -1, 0])):
        b.antenna("comb", A, r, "@ant", n=n, ids="antC" if k == 0 else "antD", bone="antL",
                  comb={"len": teeth, "normal": wlib.nrm([nrmv[0] + .3 * (1 if k else -1), nrmv[1], .4])})

# ---------------------------------------------------------------------------------------------------------------------
LUNA_SHAPE = {
    "fore": {"from": 60, "to": 124, "veins": 9, "R": [[60, .92], [64, 1.0], [68, 1.0], [74, .92], [84, .84], [96, .82], [108, .78], [118, .7], [124, .58]]},
    # the hindwing: rounded, drawn out behind into a long TAIL (a slim strap from its back corner)
    "hind": {"from": 96, "to": 190, "veins": 8, "R": [[96, .62], [108, .82], [122, .92], [138, .94], [152, .9], [164, .8], [176, .64], [184, .5], [190, .4]],
             "tail": {"at": 170, "length": .95, "width": 3.2, "round": 1.6}},
    "hindRoot": [-.06, 0]}
GREEN, GREEN2, PURP, YEL, CLEAR = "#bfe39a", "#a9d684", "#7a4058", "#e8d050", "#d8eccc"
LUNA = {"shape": "luna", "upper": {
    "fore": {"ground": GREEN, "layers": [
        {"type": "gradient", "t": [0, .3], "color": "#e8f2d8", "to": GREEN},
        {"type": "band", "t": [-1, 1.3], "color": PURP, "a": [0, .045]},
        {"type": "veins", "t": [.15, .95], "color": GREEN2, "width": .01},
        {"type": "eye", "at": .3, "t": .5, "r": .07, "rings": [PURP, YEL, "#2a1a20"], "pupil": CLEAR, "pupilR": .4},
        {"type": "band", "t": [.955, 1.3], "color": "#d4e48a"}]},
    "hind": {"ground": GREEN, "layers": [
        {"type": "gradient", "t": [0, .3], "color": "#e8f2d8", "to": GREEN},
        {"type": "veins", "t": [.15, .95], "color": GREEN2, "width": .01},
        {"type": "eye", "at": .42, "t": .56, "r": .08, "rings": [PURP, YEL, "#2a1a20"], "pupil": CLEAR, "pupilR": .4},
        {"type": "band", "t": [.955, 1.3], "color": "#d4e48a"}]}},
    "under": {"fore": {"ground": "#c8e4a8"}, "hind": {"ground": "#c8e4a8"}}}

def luna_moth():
    shapes = {**wlib.load_butterfly("red-admiral")[1], "luna": LUNA_SHAPE}
    fore, hind, hr = wlib.resolve_species(LUNA, shapes); fp, hp = wlib.Prof(fore), wlib.Prof(hind)
    L = .035
    b = lepid("luna-moth", L, {"thorax": "#f2efe6", "abdomen": "#eeeadc", "head": "#e8e2d0", "eye": "#3a2a1a", "palp": "#e8e2d0",
                               "ant": "#d8b850", "antTip": "#d8b850", "leg": "#9a5a6a", "collar": "#7a4058"},
              "A LUNA MOTH (Actias luna; 2026-12-21), 11 cm across the wings, the body 3.5 cm. A saturniid: it rests with its wings spread. "
              "Pale LIME-GREEN wings, the hindwings drawn out into long trailing TAILS; a small EYESPOT on each wing (a clear centre ringed "
              "yellow, black and purple); the forewing's leading edge PURPLE-BROWN, the margins edged yellow. A white furry body, pink-purple "
              "legs, broad yellow FEATHERY antennae; no working mouth (the adult lives a week). Eastern North America. Coats: spring "
              "(bluer green, purple-edged), summer (yellower)." + TAIL,
              coats=[{"name": "spring"}, {"name": "spring"}, {"name": "summer", "green": "#cde58a", "veinG": "#b8d470", "purp": "#8a6a40"}],
              fore_brush=False, palps=False, ant_len=.34, club=0.0, ant_r=.012, hair=1.0,
              thorax=([.24, .22, 0], [.16, .12, .12]), head=([.41, .2, 0], [.06, .07, .075]),
              abd=[[.12, .22, 0, .1, 1.05], [-.05, .21, 0, .11, 1.0], [-.24, .195, 0, .09, 1.0], [-.4, .18, 0, .055, 1.0], [-.47, .17, 0, .02, 1.0]])
    feather_antennae(b, .41, .2, length=.36, teeth=.1)
    b.ell("collarP", [.36, .25, 0], [.035, .09, .1], "@collar", k=.015, hair=1.0)   # (the purple band across the thorax's front)
    pal = Palette(b, {GREEN: "green", GREEN2: "veinG", PURP: "purp", YEL: "yellow"})
    finish(b, LUNA, fp, hp, hr, L, .11, [.26, .27, .07], pal, under=under_of(LUNA), tail=GREEN, flap=35, speed=2.5)
    lean_panels(b)   # (the triangle budget: 51k -> ~41k near)
    b.save()

# ---------------------------------------------------------------------------------------------------------------------
BRN, BRN2, OCH, BLK, YELH = "#3a2a20", "#5a4430", "#a08050", "#141010", "#e8b830"
ATROPOS = {"shape": "sphingid", "upper": {
    "fore": {"ground": BRN, "layers": [
        {"type": "dust", "colors": [BRN, OCH, "#1a1410"], "t": [0, 1.2], "amount": .35, "scale": 60},
        {"type": "band", "t": [.26, .32], "color": "#1a1410", "wave": {"amp": .02, "n": 4}},
        {"type": "band", "t": [.32, .36], "color": OCH, "wave": {"amp": .02, "n": 4}, "a": [0, .7]},
        {"type": "band", "t": [.62, .67], "color": "#1a1410", "wave": {"amp": .025, "n": 5}},
        {"type": "band", "t": [.67, .72], "color": BRN2, "wave": {"amp": .025, "n": 5}},
        {"type": "band", "t": [.82, .9], "color": OCH, "a": [.1, .8], "wave": {"amp": .02, "n": 6}},
        {"type": "spots", "t": .48, "r": .03, "color": "#e8d8a8", "at": .5},
        {"type": "fringe", "color": "#5a4430"}]},
    "hind": {"ground": YELH, "layers": [
        {"type": "band", "t": [.45, .55], "color": BLK},
        {"type": "band", "t": [.8, .94], "color": BLK},
        {"type": "fringe", "color": "#c89a40"}]}},
    "under": {"fore": {"ground": "#a08038"}, "hind": {"ground": "#b89040"}}}

def deaths_head():
    L = .055
    b = lepid("deaths-head-hawkmoth", L, {"thorax": "#3a2c22", "abdomen": "#d8a828", "head": "#3a2c22", "eye": "#1a1410", "palp": "#5a4430",
                                          "ant": "#2a2018", "antTip": "#e8e0d0", "leg": "#3a2c22", "black": BLK, "skull": "#e0c890",
                                          "stripe": "#5a6a80"},
              "A DEATH'S-HEAD HAWKMOTH (Acherontia atropos; 2026-12-21), 5.5 cm long and 12 cm across the wings, Europe's biggest moth: "
              "at rest the long narrow forewings sweep back into a delta, dark brown mottled ochre and black with a pale dot; the "
              "YELLOW hindwings, banded black twice, peep out behind; on the thorax's back the pale SKULL (two black eye holes); a fat "
              "abdomen ringed YELLOW AND BLACK with a blue-grey stripe down its back; short stout antennae, a short stout tongue (it "
              "steals honey from hives and SQUEAKS). Africa and the Mediterranean, a migrant north across Europe each summer. Coat: "
              "dark (less ochre)." + TAIL,
              coats=[{"name": "death's-head"}, {"name": "death's-head"}, {"name": "dark", "skull": "#c8a870", "abdomen": "#c89420"}],
              fore_brush=False, ant_len=.3, club=.016, ant_r=.012, hair=.8,
              thorax=([.24, .22, 0], [.17, .125, .125]), head=([.44, .21, 0], [.065, .08, .085]),
              abd=[[.12, .22, 0, .12, 1.05], [-.05, .21, 0, .13, 1.0], [-.25, .19, 0, .105, 1.0], [-.42, .17, 0, .06, 1.0], [-.52, .16, 0, .014, 1.0]])
    # the abdomen's BLACK RINGS and the blue-grey stripe down its back
    for i, x in enumerate((.06, -.06, -.17, -.28, -.38)):
        b.band(f"ring{i}", x + .022, x - .022, .2, .16, .16, "@black", kc=.008, bone="abdomen")
    b.line("stripe", [[.1, .345, 0], [-.05, .34, 0], [-.25, .3, 0], [-.42, .23, 0]], .018, "@stripe", kc=.008)
    # the SKULL on the thorax's back: a pale dome over two black eye holes and a dark nose
    b.S("skull", "ell", c=[.24, .345, 0], r=[.085, .04, .075], kc=.012, color="@skull", op="paint")
    b.S("skullJaw", "ell", c=[.15, .345, 0], r=[.04, .035, .045], kc=.01, color="@skull", op="paint")
    b.S("skullEye", "ell", c=[.235, .36, .03], r=[.024, .03, .02], kc=.006, color="@black", op="paint", mirror=True)
    b.S("skullNose", "ell", c=[.185, .355, 0], r=[.012, .03, .009], kc=.004, color="@black", op="paint")
    pal = Palette(b, {BRN: "brown", OCH: "ochre", YELH: "yellowH", BLK: "black"})
    moth_wings(b, ATROPOS, L, .12, [.24, .31, .06], pal, sweep=146, roof=10, hind_sweep=150, drop=.008, speed=28, hind_fold=.5)
    b.save()

# ---------------------------------------------------------------------------------------------------------------------
CREAM, CHOC, RED, NAVY = "#f0e6cc", "#4a2c1a", "#e0482a", "#1a1a30"
CAJA = {"shape": "noctuid", "upper": {
    "fore": {"ground": CREAM, "layers": [
        {"type": "band", "t": [0, .2], "color": CHOC, "wave": {"amp": .03, "n": 3}},
        {"type": "band", "t": [.26, .48], "color": CHOC, "a": [0, .42], "wave": {"amp": .04, "n": 3}},
        {"type": "band", "t": [.3, .52], "color": CHOC, "a": [.55, 1], "wave": {"amp": .04, "n": 3}},
        {"type": "band", "t": [.56, .74], "color": CHOC, "a": [.05, .5], "wave": {"amp": .05, "n": 3}},
        {"type": "band", "t": [.6, .8], "color": CHOC, "a": [.62, .98], "wave": {"amp": .05, "n": 3}},
        {"type": "band", "t": [.84, 1.0], "color": CHOC, "a": [0, .35], "wave": {"amp": .03, "n": 3}},
        {"type": "band", "t": [.86, 1.0], "color": CHOC, "a": [.48, .8], "wave": {"amp": .03, "n": 3}},
        {"type": "fringe", "color": "#e8dcc0", "width": .03}]},
    "hind": {"ground": RED, "layers": [
        {"type": "eye", "n": 2, "a": [.25, .85], "t": .7, "r": .065, "rings": [NAVY], "pupil": "#2a3a78", "pupilR": .55},
        {"type": "eye", "at": .5, "t": .4, "r": .06, "rings": [NAVY], "pupil": "#2a3a78", "pupilR": .55},
        {"type": "fringe", "color": "#c83a22"}]}},
    "under": {"fore": {"ground": "#c89a70"}, "hind": {"ground": "#d86040"}}}

def garden_tiger():
    L = .028
    b = lepid("garden-tiger-moth", L, {"thorax": "#4a2c1a", "abdomen": "#d8442a", "head": "#4a2c1a", "eye": "#1a1410", "palp": "#4a2c1a",
                                       "ant": "#f0e6cc", "antTip": "#f0e6cc", "leg": "#4a2c1a", "red": "#d8442a", "black": "#141018"},
              "A GARDEN TIGER MOTH (Arctia caja; 2026-12-21), 2.8 cm long and 6.5 cm across the wings: the forewings, folded back roof-like, "
              "CREAM crossed by a bold chocolate-brown NETWORK; the hindwings ORANGE-RED with big round BLUE-BLACK spots, flashed when it "
              "is disturbed (it tastes foul); a brown furry thorax with a red collar, a red abdomen with a row of black spots down its "
              "back; pale thread antennae. The caterpillar is the hairy 'woolly bear'. Europe, temperate Asia to Japan, North America. "
              "Coats: typical, the yellow-hindwinged form (f. lutescens)." + TAIL,
              coats=[{"name": "typical"}, {"name": "typical"}, {"name": "yellow form", "red2": "#e8b030", "abdomen": "#e0a030"}],
              fore_brush=False, ant_len=.5, club=0.0, hair=1.0, palps=True)
    b.ell("crest", [.3, .31, 0], [.07, .04, .05], "@thorax", k=.02, hair=1.0)
    b.S("collarR", "ell", c=[.37, .3, 0], r=[.03, .08, .1], kc=.01, color="@red", op="paint")
    for i, x in enumerate((-.02, -.13, -.24, -.34)):
        b.S(f"abdSpot{i}", "ell", c=[x, .28 - .02 * i, 0], r=[.03, .03, .025], kc=.008, color="@black", op="paint", bone="abdomen")
    pal = Palette(b, {CREAM: "cream", CHOC: "choc", RED: "red2", NAVY: "navy"})
    moth_wings(b, CAJA, L, .065, [.22, .3, .04], pal, sweep=156, roof=30, hind_sweep=163, hind_roof=40, drop=.035)
    b.save()

SP = {"luna-moth": luna_moth, "deaths-head-hawkmoth": deaths_head, "garden-tiger-moth": garden_tiger}
if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if a in SP] or list(SP)
    for n in names:
        SP[n]()
        index(f"creatures/others/{n}", "creatures/others/")
        check(f"creatures/others/{n}")
        if "--shot" in sys.argv:
            shot(f"creatures/others/{n}", n, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,top")
