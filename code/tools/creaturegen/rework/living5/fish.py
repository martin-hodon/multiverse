# fish.py (2027-01-01) [salmon tuna] -- the two great food fishes, authored at unit length on rework/fish/flib.py as its salmonids and the
# mackerel are: one lofted body, each fin one sheet
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "fish")]
from flib import *
from l5lib import put, REPO, BY, creaturefold
SP = {}


def sp(after):
    def keep(f): SP[f.__name__] = (after, f); return f
    return keep


def profile(st): return (lambda x: smooth_profile(st, x)[0]), (lambda x: smooth_profile(st, x)[1]), (lambda x: smooth_profile(st, x)[2])
def gill(hw, x=.3, h=.055): return S("tube", id="gill", pts=[[x + .025, h, hw(x) * .75, .0035], [x - .004, h * .3, hw(x) * .98, .004], [x - .01, -h * .45, hw(x) * .98, .004], [x + .002, -h, hw(x) * .8, .0035]], k=.003, color="@gill", op="sub", mirror=True)


@sp("sea/huchen")
def salmon():
    L = .9; XM, XS, XT = -.06, -.21, -.315; bone = bone_by_x(XM, XS, XT)
    st = [(.5, .0, -.016, .009), (.47, .018, -.032, .021), (.42, .04, -.05, .034), (.34, .066, -.072, .046), (.24, .086, -.088, .052), (.1, .096, -.098, .054), (-.04, .088, -.088, .049), (-.15, .066, -.066, .038), (-.24, .043, -.043, .024), (-.3, .031, -.031, .015), (-.335, .024, -.024, .01), (-.36, .012, -.012, .005)]
    top, bot, hw = profile(st); SPOT = {"o": [0, -.16, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": .1}
    sh = loft(st, 16, bone, "@body", ids="trunk", pat="trout", frame=SPOT)
    sh += [S("ell", id="cheek", c=[.365, -.014, 0], r=[.08, .052, .043], k=.01, color="@body"), S("ell", id="crown", c=[.43, .014, 0], r=[.07, .018, .026], k=.01, color="@back"),
           S("ell", id="jaw", c=[.44, -.034, 0], r=[.06, .011, .024], k=.008, kc=.004, color="@lip"), gape(st, [(.505, -.01), (.48, -.015), (.44, -.021), (.4, -.027)], .005), gill(hw, .3, .062),
           # (the old cock's: the lower jaw grown up into a hook, and the red and orange over the flank)
           {**S("horn", id="kype", pts=[[.47, -.036, 0, .012], [.495, -.03, 0, .01], [.508, -.012, 0, .006], [.507, .006, 0, 0]], color="@lip"), "when": "kype"},
           S("ell", id="flank", c=[.02, -.012, 0], r=[.36, .05, .2], k=.001, kc=.03, color="@flank", op="paint"),
           S("ell", id="adipose", bone="mid", c=[-.2, top(-.2) + .006, 0], r=[.018, .011, .0038], rot=[0, 0, -20], k=.003, color="@back")]
    sh += F([[.08, top(.08) - .004, 0], [.06, top(.06) + .07, 0], [.035, top(.035) + .072, 0], [-.02, top(-.02) + .03, 0], [-.04, top(-.04) - .004, 0]], "@fin", "dorsal", bone=bone)
    sh += F([[-.13, bot(-.13) + .004, 0], [-.145, bot(-.145) - .058, 0], [-.17, bot(-.17) - .052, 0], [-.21, bot(-.21) - .016, 0], [-.22, bot(-.22) + .003, 0]], "@fin2", "anal", bone=bone)
    sh += F([[.0, bot(0) + .004, hw(0) * .4], [-.02, bot(-.02) + .002, hw(-.02) * .45], [-.075, bot(-.075) - .035, hw(-.075) * .9], [-.05, bot(-.05) - .045, hw(-.05) * .8]], "@fin2", "pelvic", mirror=True)
    sh += F([[.28, -.055, hw(.28) * .9], [.275, -.07, hw(.275) * .85], [.18, -.1, hw(.18) * 1.35], [.18, -.084, hw(.18) * 1.42], [.22, -.06, hw(.22) * 1.2]], "@fin", "pectoral", mirror=True)
    sh += F([[-.31, .026, 0], [-.38, .07, 0], [-.475, .125, 0], [-.5, .12, 0], [-.462, .05, 0], [-.445, 0, 0], [-.462, -.05, 0], [-.5, -.12, 0], [-.475, -.125, 0], [-.38, -.07, 0], [-.31, -.026, 0]], "@tail", "caudal", bone="tail")
    eyes = {"at": [.418, .014, hw(.418) * .93], "from": [.4, .012, 0], "r": .0115, "color": "#0a0806", "iris": "#c0b078", "pupil": "round", "lid": "@body", "sink": .35, "bone": "body"}
    d = {"kind": "parts", "facet": False, "flags": {"fly": {"alt": [.4, 1.8], "speed": [.6, 1.8], "hz": 1.6}}, "params": {"kype": False},
         "colors": {"body": "#bcc6ca", "flank": "#d2dadb", "back": "#36505c", "pale": "#f2f4f2", "fin": "#56646a", "fin2": "#c6ccca", "tail": "#4a5a62", "gill": "#5a686c", "dark": "#0c1012", "lip": "#c6ccca"},
         "coats": [{"name": "fresh from the sea"}, {"name": "fresh from the sea"},
                   {"name": "spawning cock", "params": {"kype": True}, "body": "#9a6a4c", "flank": "#b8492e", "back": "#4a4634", "pale": "#b89a7c", "fin": "#6a4a3a", "fin2": "#9a6a50", "tail": "#5a4434", "lip": "#a8704c"},
                   {"name": "spawning hen", "body": "#7c786e", "flank": "#8a7c6c", "back": "#3c403e", "pale": "#b4aa9a", "fin": "#565650", "fin2": "#8a8478", "tail": "#4a4a46"}],
         "_coats": "COATS: a fish fresh from the sea, silver under a steel-blue back; the cock in his spawning dress, copper and red with the hooked jaw (`kype`); the dark hen",
         "_about": f"THE ATLANTIC SALMON, Salmo salar (2027-01-01, {BY}): born in the gravel of a river's upper reaches, fattened in the sea off Greenland, and come home after years to the same stream, LEAPING the weirs -- a fish of 90 cm, deep in the middle and slender at the tail's wrist, "
                   "a small head with the jaw reaching just behind the eye, silver with few black X-shaped spots above the middle line, the salmonids' little adipose fin, a shallow-forked tail. So many once ran the Rhine and the Thames that they were poor men's food; smoked, salted and potted it went everywhere.",
         "parts": swimmer_rig(L, XM, XS, XT, 1.6, .09, degs=(3, 9, 15)).parts}
    write("salmon", L, d, sh, eyes, cell=.0056, tris=(4200, 1300), shade={"back": "@back", "belly": "@pale", "k": .035, "at": .012, "mode": "mix", "tol": .3})


@sp("sea/trout")
def tuna():
    L = 2.3; XM, XS, XT = -.1, -.25, -.36; bone = bone_by_x(XM, XS, XT)
    st = [(.5, .0, -.012, .008), (.47, .026, -.034, .024), (.42, .056, -.06, .046), (.34, .088, -.088, .07), (.24, .11, -.11, .086), (.12, .12, -.12, .092), (0, .11, -.108, .083), (-.12, .08, -.078, .06), (-.22, .045, -.043, .034), (-.3, .02, -.02, .016), (-.35, .014, -.014, .011), (-.375, .012, -.012, .009)]
    top, bot, hw = profile(st)
    sh = loft(st, 26, bone, "@body", ids="trunk")
    sh += [S("ell", id="cheek", c=[.36, -.012, 0], r=[.085, .07, .066], k=.014, color="@body"), S("ell", id="snout", c=[.45, .01, 0], r=[.05, .022, .03], k=.01, color="@back"), S("ell", id="jaw", c=[.452, -.028, 0], r=[.05, .012, .028], k=.008, kc=.004, color="@pale"),
           gape(st, [(.505, -.008), (.485, -.012), (.455, -.018), (.425, -.025)], .0045), gill(hw, .29, .085),
           # (the stalk's keels, flat blades to either side: what the tail is rowed with)
           S("ell", id="keel", bone="stock", c=[-.345, 0, .014], r=[.045, .005, .016], k=.005, color="@keel", mirror=True)]
    sh += F([[.19, top(.19) - .006, 0], [.172, top(.172) + .078, 0], [.15, top(.15) + .068, 0], [.1, top(.1) + .038, 0], [.04, top(.04) + .016, 0], [-.01, top(-.01) - .004, 0]], "@fin", "dorsal", bone=bone, smooth=0)
    sh += F([[-.03, top(-.03) - .005, 0], [-.06, top(-.06) + .06, 0], [-.11, top(-.11) + .128, 0], [-.122, top(-.122) + .124, 0], [-.1, top(-.1) + .03, 0], [-.105, top(-.105) - .005, 0]], "@fin2", "dorsal2", bone=bone)
    sh += F([[-.06, bot(-.06) + .005, 0], [-.09, bot(-.09) - .06, 0], [-.14, bot(-.14) - .126, 0], [-.152, bot(-.152) - .122, 0], [-.13, bot(-.13) - .03, 0], [-.135, bot(-.135) + .005, 0]], "@fin2", "anal", bone=bone)

    def finlets(sign, x0, n, dx):
        y = lambda x: smooth_profile(st, x)[0 if sign > 0 else 1]; P = []
        for j in range(n): x = x0 - j * dx; P += [[x + .004, y(x) - sign * .003, 0], [x - .012, y(x - .012) + sign * .024, 0], [x - .017, y(x - .017) + sign * .002, 0]]
        x = x0 - n * dx + .006
        return P + [[x, y(x) - sign * .006, 0], [x0, y(x0) - sign * .008, 0]]
    sh += F(finlets(1, -.128, 9, .023), "@finlet", "finletsU", bone=bone, smooth=0, rays=False) + F(finlets(-1, -.158, 8, .022), "@finlet", "finletsL", bone=bone, smooth=0, rays=False)
    sh += F([[.19, bot(.19) + .004, .02], [.165, bot(.165) + .002, .026], [.12, bot(.12) - .05, .045], [.135, bot(.135) - .055, .04]], "@fin", "pelvic", mirror=True)
    sh += F([[.26, .012, hw(.26) * .97], [.255, -.016, hw(.255) * .97], [.15, -.03, hw(.15) * 1.18], [.085, -.022, hw(.085) * 1.24], [.16, .002, hw(.16) * 1.16]], "@fin", "pectoral", mirror=True)
    sh += F([[-.36, .009, 0], [-.395, .045, 0], [-.45, .125, 0], [-.497, .175, 0], [-.5, .17, 0], [-.455, .085, 0], [-.425, .03, 0], [-.418, 0, 0], [-.425, -.03, 0], [-.455, -.085, 0], [-.5, -.17, 0], [-.497, -.175, 0], [-.45, -.125, 0], [-.395, -.045, 0], [-.36, -.009, 0]],
            "@tail", "caudal", bone="tail", smooth=0, r=FIN_R * 2.2)
    eyes = {"at": [.418, .012, hw(.418) * .95], "from": [.4, .01, 0], "r": .0125, "color": "#0a0c0e", "iris": "#a8b0ac", "pupil": "round", "lid": "@body", "sink": .35, "bone": "body"}
    d = {"kind": "parts", "facet": False, "flags": {"fly": {"alt": [1, 4], "speed": [1.5, 4], "hz": 2.2}},
         "colors": {"body": "#aab6be", "back": "#1c2f4a", "pale": "#eceff0", "fin": "#2e3c4c", "fin2": "#7a5c44", "finlet": "#d8b43a", "tail": "#22304a", "keel": "#22282e", "gill": "#46545e", "dark": "#0a0c10"},
         "coats": [{"name": "bluefin"}, {"name": "bluefin"}, {"name": "yellowfin", "scale": .7, "fin2": "#e2bc34", "fin": "#3a3e42", "body": "#b8b898"}],
         "_coats": "COATS: the bluefin; the yellowfin of the warm seas, smaller, its second dorsal and anal bright yellow",
         "_about": f"THE BLUEFIN TUNA, Thunnus thynnus (2027-01-01, {BY}): the racer of the open sea, 2.3 m and a quarter of a ton here (they come half as long again) -- a body like a SPINDLE, hard and thick in the middle, warm-blooded as a mammal, running down to a wrist no thicker than an arm with a flat KEEL on "
                   "either side, and a stiff CRESCENT of a tail that alone drives it, a hundred beats a minute; the first dorsal folds into a groove, the second and the anal stand like sickles, and behind them run rows of little yellow FINLETS. Steel blue above, silver below. Since the Phoenicians whole coasts "
                   "have lived from its run through the strait of Gibraltar: the almadraba and the tonnara, corridors of nets that end in a chamber; the Romans made garum of it.",
         "parts": swimmer_rig(L, XM, XS, XT, 2.2, .12, degs=(1.5, 5, 14)).parts}
    write("tuna", L, d, sh, eyes, cell=.0056, tris=(6000, 1800), shade={"back": "@back", "belly": "@pale", "k": .05, "at": .03, "mode": "mix", "tol": .3})


for n in sys.argv[1:] or SP:
    after, f = SP[n]; f(); d = creaturefold.read(REPO + f"assets/creatures/sea/{n}.json"); d["name"] = n; put("sea/" + n, d, after)
