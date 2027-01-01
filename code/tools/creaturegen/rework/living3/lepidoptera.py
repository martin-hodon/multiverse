# lepidoptera.py (2026-12-20, rework/living3/): the MONARCH and the ATLAS MOTH on winged/butterflies.py + wlib.py
# (imported, never edited). `python3 lepidoptera.py [monarch] [atlas-moth] [--shot VIEWS]` writes
# assets/creatures/others/<name>.json whole and lists it in assets/index.json.
#
# MONARCH (Danaus plexippus, span 9.5 cm, body 3 cm): the migrant. Tawny ORANGE cut by thick BLACK VEINS, the forewing's
# tip black, a broad BLACK BORDER round both wings with two rows of small WHITE DOTS, a few pale orange spots across the
# black apex; a black body dotted white on the head and thorax; a brush-foot (four walking legs). The painting is the
# game's own 2D monarch's (assets/butterflies/monarch.json), the dot rows given their counts. Coats: male (a black scent
# spot on a hindwing vein, the veins thinner), female (the veins thicker, no spot).
#
# ATLAS MOTH (Attacus atlas, span 25 cm, body 6 cm): one of the largest moths. A saturniid -- it rests with its wings
# spread flat. Rich RUST RED-BROWN wings, each with a big TRIANGULAR translucent WINDOW (scale-less, pale, ringed
# black); a white and black wavy line across both wings; a broad buff-yellow margin with a dark wavy line and black
# dots; the forewing's tip HOOKED and curved out like a SNAKE'S HEAD in profile -- tan-pink with a black "eye" and
# a yellow ring. A thick furry red-brown body with a white collar, small head, broad FEATHERY (bipectinate) antennae; no
# working mouth. Its own wing outline and painting (the 2D butterflies have no saturniid).
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
WING = os.path.normpath(os.path.join(HERE, "..", "winged"))
sys.path.insert(0, HERE); sys.path.insert(0, WING)
from l3lib import check, shot, index, lean_panels
import wlib
wlib.WHERE = HERE   # (WBug.save keeps its framing file in <WHERE>/views: this group's folder, not winged's)
import butterflies as bf
bf.TAIL = ""   # (lepid appends the module's own credit line: this file names itself)
from butterflies import basker, lepid, Palette, finish, rows, under_of, DARK

TAIL = (" Written whole by code/tools/creaturegen/rework/living3/lepidoptera.py on winged/butterflies.py, wlib.py and insectlib.py (each "
        "wing one sheet, its upperside's painting laid on it as thin sheets; the wings beat in the variant \"flying\").")

def monarch():
    d, fp, hp, hr = bf.from_2d("monarch", "monarch", 0, {}, "", override=rows(fore_6=9, fore_7=11, hind_3=9, hind_4=11))
    b = lepid("monarch", .03,
              {**DARK, "thorax": "#1a1614", "abdomen": "#1e1a16", "head": "#161210", "palp": "#2a2420", "ant": "#141210", "antTip": "#141210",
               "leg": "#1e1a16", "dot": "#f2eee4"},
              "A MONARCH (Danaus plexippus; 2026-12-20), 9.5 cm across the wings, the body 3 cm: tawny ORANGE wings cut by thick BLACK "
              "VEINS, the forewing's tip black with pale orange spots, a broad black BORDER round both wings set with two rows of small "
              "WHITE DOTS; beneath paler, the hindwing buff. A black body dotted white on head and thorax. A brush-foot: four walking legs. "
              "Basking with its wings spread. The migrant: Canada to the Mexican highlands' fir forests each autumn; also Iberia and the "
              "Canaries. Coats: orange, and the paler worn late-season form." + TAIL,
              coats=[{"name": "orange"}, {"name": "faded", "orange": "#e8944a", "orange2": "#e49048"}], ant_len=.62, club=.03)
    # the white DOTS on the head and thorax
    for i, (c, r) in enumerate([([.36, .25, .055], .018), ([.3, .3, .065], .016), ([.2, .31, .07], .015), ([.12, .27, .07], .013),
                                 ([.44, .24, .05], .013), ([.28, .335, .03], .013), ([.17, .335, .03], .012)]):
        b.S(f"dot{i}", "ell", c=c, r=[r, r, r], kc=r * .4, color="@dot", op="paint", mirror=True, **({"bone": "head"} if c[0] > .4 else {}))
    pal = Palette(b, {"#e8801e": "orange", "#e07a1a": "orange2", "#1c1816": "black", "#f4f1e8": "white"})
    finish(b, d, fp, hp, hr, .03, .095, [.3, .27, .05], pal, under=under_of(d))
    lean_panels(b, big=16)   # (the triangle budget: 71k -> ~45k near)
    b.save()

ATLAS_SHAPE = {
    # the forewing: the costa nearly straight to a HOOKED, forward-curved tip (the snake's head), the outer margin
    # hollowed below it, then full and rounded down to the inner angle
    "fore": {"from": 62, "to": 126, "veins": 10, "R": [[62, .9], [66, 1.02], [70, 1.04], [74, .94], [80, .84], [88, .84], [98, .86], [108, .84],
                                                     [116, .78], [122, .68], [126, .56]]},
    # the hindwing: broad and rounded
    "hind": {"from": 94, "to": 192, "veins": 8, "R": [[94, .52], [106, .7], [122, .82], [140, .84], [158, .78], [174, .66], [186, .54], [192, .44]]},
    "hindRoot": [-.06, 0]}
RUST, DARKB, CREAM, BUFF, PINK, BLACK = "#8e3a1c", "#4a1c10", "#f2e6cc", "#d4a860", "#d89a86", "#1c1210"
ATLAS = {"shape": "atlas", "upper": {
    "fore": {"ground": RUST, "layers": [
        {"type": "gradient", "t": [0, .36], "color": DARKB, "to": RUST},
        {"type": "band", "t": [.34, .37], "color": CREAM, "wave": {"amp": .015, "n": 3}},
        {"type": "band", "t": [.37, .39], "color": BLACK, "wave": {"amp": .015, "n": 3}},
        {"type": "band", "t": [.68, .71], "color": CREAM, "wave": {"amp": .02, "n": 5}, "a": [.22, 1]},
        {"type": "band", "t": [.71, .73], "color": BLACK, "wave": {"amp": .02, "n": 5}, "a": [.22, 1]},
        {"type": "band", "t": [.84, 1.3], "color": BUFF, "a": [.24, 1]},
        {"type": "band", "t": [.88, .9], "color": DARKB, "wave": {"amp": .012, "n": 7}, "a": [.24, 1]},
        {"type": "spots", "t": .94, "r": .014, "color": BLACK, "n": 7, "a": [.3, .98]},
        # the SNAKE'S HEAD at the hooked tip: pink-tan, a yellow-ringed black eye, a dark line for its mouth
        {"type": "band", "t": [.6, 1.3], "color": PINK, "a": [0, .2]},
        {"type": "band", "t": [.74, .78], "color": DARKB, "a": [.06, .2]},
        {"type": "eye", "at": .07, "t": .86, "r": .045, "rings": ["#e8c050"], "pupil": BLACK, "pupilR": .6}]},
    "hind": {"ground": RUST, "layers": [
        {"type": "gradient", "t": [0, .4], "color": DARKB, "to": RUST},
        {"type": "band", "t": [.6, .63], "color": CREAM, "wave": {"amp": .02, "n": 4}},
        {"type": "band", "t": [.63, .65], "color": BLACK, "wave": {"amp": .02, "n": 4}},
        {"type": "band", "t": [.8, 1.3], "color": BUFF},
        {"type": "band", "t": [.85, .87], "color": DARKB, "wave": {"amp": .015, "n": 8}},
        {"type": "spots", "t": .93, "r": .02, "color": BLACK, "n": 8, "a": [.04, .96]}]}},
    "under": {"fore": {"ground": "#a8684a"}, "hind": {"ground": "#a8684a"}}}

def atlas_moth():
    shapes = wlib.load_butterfly("red-admiral")[1]
    shapes = {**shapes, "atlas": ATLAS_SHAPE}
    fore, hind, hr = wlib.resolve_species(ATLAS, shapes); fp, hp = wlib.Prof(fore), wlib.Prof(hind)
    L = .06
    b = lepid("atlas-moth", L, {"thorax": "#7a3a22", "abdomen": "#8a4228", "head": "#6a3020", "eye": "#2a1a12", "palp": "#6a3020",
                                "ant": "#b8884a", "antTip": "#b8884a", "leg": "#6a3020", "collar": "#efe6d6"},
              "An ATLAS MOTH (Attacus atlas; 2026-12-20), one of the largest moths: 25 cm across the wings, the body 6 cm. A saturniid: it "
              "rests with its wings spread flat. Rich rust red-brown, each wing with a big TRIANGULAR translucent WINDOW ringed black; a "
              "white-and-black wavy line across both wings; a broad buff margin with a dark wavy line and black dots; the forewing's tip "
              "HOOKED and curved out like a SNAKE'S HEAD -- pink-tan with a black, yellow-ringed eye. A thick furry red-brown body with a "
              "white collar, a small head, broad FEATHERY antennae (the male's broader); no working mouth (the adult never feeds). Tropical "
              "Asia: India to China and the Malay islands. Coats: female, male (the smaller, broader-antennaed)." + TAIL,
              coats=[{"name": "female"}, {"name": "male", "scale": .85}],
              fore_brush=False, palps=False, ant_len=.34, club=0.0, ant_r=.012, hair=1.0,
              thorax=([.24, .22, 0], [.17, .13, .13]), head=([.42, .2, 0], [.06, .07, .075]),
              abd=[[.12, .22, 0, .12, 1.05], [-.05, .21, 0, .13, 1.0], [-.24, .195, 0, .11, 1.0], [-.4, .18, 0, .07, 1.0], [-.48, .17, 0, .02, 1.0]])
    # the antennae: broad FEATHERS (bipectinate) -- the club stalk replaced by a comb with teeth on both sides
    b.shapes = [s for s in b.shapes if not (s.get("id", "").startswith("ant") and s.get("type") == "horn")]
    hx, hy = .42, .2
    s0 = [hx + .01, hy + .055, .03]; d0 = wlib.nrm([.55, .6, .58])
    A = [s0, wlib.add(s0, d0, .12), wlib.add(wlib.add(s0, d0, .24), [0, -.005, .01]), wlib.add(wlib.add(s0, d0, .34), [0, -.02, .02])]
    for k, nrmv in enumerate(([0, 1, 0], [0, -1, 0])):
        b.antenna("comb", A, .011, "@ant", n=12, ids="antC" if k == 0 else "antD", bone="antL",
                  comb={"len": .095, "normal": wlib.nrm([nrmv[0] + .3 * (1 if k else -1), nrmv[1], .4])})
    # the white COLLAR at the front of the thorax, a pale band across the thorax's back
    b.ell("collarW", [.37, .23, 0], [.045, .1, .11], "@collar", k=.02, hair=1.0)
    b.ell("tufts", [.16, .3, 0], [.08, .05, .08], "@abdomen", k=.02, hair=1.0)
    pal = Palette(b, {RUST: "rust", BUFF: "buff", CREAM: "cream", BLACK: "black", PINK: "pink", "#e8dcc0": "window"})
    o = [.26, .27, .07]
    sc = finish(b, ATLAS, fp, hp, hr, L, .25, o, pal, under=under_of(ATLAS), flap=35, speed=2.5)
    # the WINDOWS: a TRIANGLE on each wing (the 2D painting has only round spots), a black rim under a pale pane, laid
    # over the painting -- the wings' planes as butterflies.butterfly_wings makes them (dihedral 8, no sweep)
    out = wlib.rot_axis([0, 0, 1], [1, 0, 0], -8); step, base = .0007, .0024
    nh = len(wlib.paint(ATLAS["upper"]["hind"], hp)[1]); nf = len(wlib.paint(ATLAS["upper"]["fore"], fp)[1])
    hpl = wlib.Plane(wlib.add(o, [hr[0] * sc, -.004, 0]), [1, 0, 0], out, sc)
    fpl = wlib.Plane(wlib.add(o, [0, base + step * nh + .004, 0]), [1, 0, 0], out, sc)
    def tri(prof, A):
        P = [prof.at(a, t) for a, t in A]; c = [sum(p[0] for p in P) / 3, sum(p[1] for p in P) / 3]
        grow = lambda f: [[c[0] + (p[0] - c[0]) * f, c[1] + (p[1] - c[1]) * f] for p in P]
        def soft(Q):   # (the corners a little rounded: each edge's thirds)
            R = []
            for i in range(3):
                a, b2 = Q[i], Q[(i + 1) % 3]; R += [[a[0] + (b2[0] - a[0]) * k / 6, a[1] + (b2[1] - a[1]) * k / 6] for k in (1, 3, 5)]
            return R
        return soft(grow(1.32)), soft(P)
    for which, prof, pl, n, A in (("fore", fp, fpl, nf, [(.46, .38), (.78, .45), (.6, .64)]), ("hind", hp, hpl, nh, [(.18, .34), (.44, .37), (.28, .56)])):
        rim, pane = tri(prof, A)
        b.sheet(f"{which}Win0", pl, rim, pal(BLACK), "wingL", lift=base + step * (n + 1))
        b.sheet(f"{which}Win1", pl, pane, pal("#e8dcc0"), "wingL", lift=base + step * (n + 2))
    lean_panels(b)   # (the triangle budget: 54k -> ~44k near)
    b.save()

SP = {"monarch": monarch, "atlas-moth": atlas_moth}
if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if a in SP] or list(SP)
    for n in names:
        SP[n]()
        index(f"creatures/others/{n}", "creatures/others/")
        check(f"creatures/others/{n}")
        if "--shot" in sys.argv:
            shot(f"creatures/others/{n}", n, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,top")
