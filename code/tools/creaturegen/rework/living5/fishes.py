# fishes.py (2027-01-01) [names...] -- fishes whose shape no other has: each a lofted profile at unit length (rework/fish/flib.py), its fins told
# by a few points over the back or under the belly, so that a whole fish is a dozen lines
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "fish")]
from flib import *
from l5lib import put, REPO, BY, creaturefold
SP = {}


def sp(after):
    def keep(f): SP[f.__name__.replace("_", "-")] = (after, f); return f
    return keep


class Fish:
    """a profile [(x, top, bottom, half width)...] of a fish L metres long, the joints of its swimming spine, and the shapes added to it"""

    def __init__(s, L, st, n=14, joints=(-.06, -.2, -.32), pat=None, fr=.09, color="@body"):
        s.L, s.st, s.joints, s.bone = L, st, joints, bone_by_x(*joints); s.frame = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": fr} if pat else None
        x, a, b, w = st[-1]; s.sh = loft([*st, (x - .035, a * .5, b * .5, w * .3)], n,   # (the stalk runs out thin under the tail fin)
                    s.bone, color, ids="trunk", pat=pat, frame=s.frame)

    def top(s, x): return smooth_profile(s.st, x)[0]
    def bot(s, x): return smooth_profile(s.st, x)[1]
    def hw(s, x): return smooth_profile(s.st, x)[2]

    def ell(s, id, c, r, color="@body", k=.01, **kw): s.sh.append(S("ell", id=id, c=list(c), r=list(r), k=k, color=color, **({"mirror": True} if c[2] else {}), **kw)); return s
    def paint(s, id, c, r, color, kc=.006, **kw): s.sh.append(S("ell", id=id, c=list(c), r=list(r), k=.001, kc=kc, color=color, op="paint", bone=kw.pop("bone", s.bone(c[0])), **({"mirror": True} if c[2] else {}), **kw)); return s
    def horn(s, id, pts, color, mirror=False, **kw): s.sh.append(S("horn", id=id, pts=[list(p) for p in pts], color=color, **({"mirror": True} if mirror else {}), **kw)); return s
    def line(s, id, pts, color, r=.004, kc=.003): s.sh.append(S("tube", id=id, pts=[[*p, r] for p in pts], k=.001, kc=kc, color=color, op="paint", mirror=True)); return s

    def up(s, id, x0, x1, rise, color="@fin", **kw):
        """a fin of the back from x0 to x1: [(x, height over the skin)...]; down(): under the belly"""
        s.sh += F([[x0, s.top(x0) - .005, 0], *([x, s.top(max(x, s.st[-1][0])) + h, 0] for x, h in rise), [x1, s.top(x1) - .005, 0]], color, id, bone=s.bone, **kw); return s

    def down(s, id, x0, x1, drop, color="@fin", **kw):
        s.sh += F([[x0, s.bot(x0) + .005, 0], *([x, s.bot(max(x, s.st[-1][0])) - h, 0] for x, h in drop), [x1, s.bot(x1) + .005, 0]], color, id, bone=s.bone, **kw); return s

    def side(s, id, x, y, pts, color="@fin", w=.03, **kw):
        """a paired fin rooted at x, y on the flank, w long at its root: its edge [(back, down, out)...] from the root's front"""
        z = lambda q: s.hw(q) * math.sqrt(max(.05, 1 - min(1, abs(y - (s.top(q) + s.bot(q)) / 2) / max(1e-4, (s.top(q) - s.bot(q)) / 2)) ** 2)) * .92
        s.sh += F([[x, y, z(x)], *([x - b, y - dn, z(x) + o] for b, dn, o in pts), [x - w, y - .004, z(x - w)]], color, id, mirror=True, **kw); return s

    def tail(s, edge, color="@tail", x=None, **kw):
        """the tail fin: its upper edge [(x, y)...] from the stalk to the middle, mirrored below; or whole, closed, if its last y is negative"""
        x = x or s.st[-1][0] + .03; h = s.top(x) * .9; E_ = [[x, h, 0], *([a, b, 0] for a, b in edge)]
        s.sh += F(E_ + ([] if edge[-1][1] < 0 else [[a, -b, 0] for a, b, _ in reversed(E_) if b > 1e-6]), color, "caudal", bone="tail", **kw); return s

    def mouth(s, xy, r=.005, **kw): s.sh.append(gape(s.st, xy, r, **kw)); return s
    def gill(s, x, h=.06, y=0, color="@gill"): s.sh.append(S("tube", id="gill", pts=[[x + .02, y + h, s.hw(x) * .75, .003], [x - .004, y + h * .3, s.hw(x) * .98, .0035], [x - .008, y - h * .45, s.hw(x) * .96, .0035], [x + .004, y - h, s.hw(x) * .75, .003]], k=.001, kc=.005, color=color, op="paint", mirror=True)); return s
    def slits(s, x, n, dx, h, y=0, color="@dark"):
        for i in range(n): q = x - i * dx; z = s.hw(q); s.sh.append(S("tube", id=f"slit{i}", pts=[[q, y + h, z * .9, .003], [q - .004, y, z * 1.0, .003], [q - .002, y - h, z * .9, .003]], k=.001, kc=.003, color=color, op="paint", mirror=True))
        return s

    def done(s, name, about, colors, eye, iris="#b0a070", hz=1.2, degs=(3, 9, 15), cell=.0068, tris=(3600, 1200), speed=(.3, 1.0), alt=(.4, 1.8), coats=None, back=.04, at=.01, pale="@pale", pupil="round", lid="@body", sink=.35, **kw):
        x, y, r = eye[:3]; z = eye[3] if len(eye) > 3 else surf_z(s.st, x, y, -.3 * r)
        eyes = {"at": [x, y, z], "from": [x - .01, y - .002, 0], "r": r, "color": "#0a0a08", "iris": iris, "pupil": pupil, "lid": lid, "sink": sink, "bone": "body"}
        d = {"kind": "parts", "facet": False, "flags": {"fly": {"alt": list(alt), "speed": list(speed), "hz": hz}}, "colors": colors, **({"coats": [coats[0], *coats]} if coats else {}), **kw,
             "_about": about.replace("(*)", f"(2027-01-01, {BY})"), "parts": swimmer_rig(s.L, *s.joints, hz, max(.02, abs(s.top(0))), degs=degs).parts}
        write(name, s.L, d, s.sh, eyes, cell=cell, tris=tris, shade={"back": "@back", "belly": pale, "k": back, "at": at, "mode": "mix", "tol": .3})


# ---- of sharks' and rays' kin -----------------------------------------------------------------------------------------
@sp("sea/ray")
def sawfish():
    f = Fish(4.5, [(.3, .004, -.008, .035), (.27, .018, -.016, .062), (.2, .032, -.022, .08), (.1, .044, -.026, .082), (0, .045, -.026, .07), (-.12, .038, -.024, .048), (-.25, .026, -.02, .03), (-.36, .018, -.014, .016), (-.42, .012, -.01, .01)], 15, joints=(-.05, -.2, -.33))
    f.sh.append(S("box", id="saw", c=[.395, -.003, 0], r=[.108, .0045, .0165], k=.003, color="@saw"))
    for i in range(20): x = .3 + .2 * (i + .3) / 20; f.horn(f"tooth{i}", [[x, -.003, .014, .0035], [x + .001, -.003, .0245, .0026], [x + .002, -.003, .034, 0]], "@tooth", mirror=True, sides=5)
    f.sh += F([[.2, -.006, .07], [.12, -.012, .17], [.075, -.013, .175], [.05, -.01, .12], [.05, -.006, .065]], "@fin", "pectoral", mirror=True) + F([[.0, -.01, .05], [-.06, -.014, .105], [-.095, -.014, .09], [-.09, -.01, .04]], "@fin", "pelvic", mirror=True)
    f.up("dorsal", -.0, -.1, [(-.05, .065), (-.085, .1), (-.11, .09), (-.095, .04)]).up("dorsal2", -.24, -.325, [(-.28, .055), (-.315, .085), (-.335, .075), (-.322, .035)])
    f.tail([(-.44, .05), (-.49, .1), (-.5, .09), (-.47, .02), (-.455, -.02), (-.46, -.05), (-.44, -.045), (-.39, -.012)], "@fin")
    f.ell("spiracle", (.2, .03, .045), (.009, .004, .006), "@dark", k=.002, op="sub").slits(.17, 0, .01, .01)
    f.done("sawfish", "THE SAWFISH, Pristis (*): no shark but a RAY grown long, 4.5 m here and up to 7, of warm shallow seas and river mouths from Florida and West Africa to northern Australia. Flat in front, shark-like behind, with broad level fins, two equal tall dorsals, and a SAW as long as a man's arm, "
           "twenty teeth down either edge: it feels the faint current of buried fish with the blade and strikes sideways through a shoal. The teeth catch in every net, and it has vanished from most of its coasts; the saws hung in temples and fishermen's houses, and the Aztecs buried them under their great temple.",
           {"body": "#8a8062", "back": "#6e664c", "pale": "#e8e2cc", "fin": "#7e7456", "saw": "#9a8f70", "tooth": "#e6dec4", "gill": "#3a3424", "dark": "#1c1810"}, (.235, .022, .0075, .047), iris="#c8b060", hz=.6, alt=(.15, .8), speed=(.4, 1.1), cell=.0052, tris=(6000, 1800), back=.02, at=.0)


@sp("sea/ray")
def electric_ray():
    f = Fish(.5, [(.5, .006, -.008, .14), (.47, .022, -.016, .22), (.4, .04, -.022, .285), (.28, .052, -.026, .32), (.14, .05, -.026, .305), (.03, .046, -.024, .22), (-.05, .042, -.024, .11), (-.15, .036, -.022, .06), (-.28, .025, -.018, .035), (-.38, .016, -.014, .02)], 15, joints=(-.06, -.18, -.3))
    f.sh += F([[.03, -.004, .16], [-.07, -.008, .2], [-.13, -.008, .15], [-.14, -.004, .05]], "@fin", "pelvic", mirror=True)
    f.up("dorsal", -.15, -.215, [(-.18, .055), (-.21, .07), (-.235, .055)]).up("dorsal2", -.26, -.31, [(-.285, .04), (-.31, .05), (-.33, .04)]).tail([(-.42, .085), (-.49, .1), (-.5, .05), (-.495, 0)])
    for i, (x, z) in enumerate(((.36, .0), (.27, .15), (.1, .12))): f.paint(f"ringP{i}", (x, .05, z), (.036, .04, .036), "@ring", kc=.004).paint(f"spotP{i}", (x, .05, z), (.022, .04, .022), "@spot", kc=.003)
    for i, z in enumerate((.055,)): f.ell("spiracle", (.385, .036, z), (.011, .012, .008), "@dark", k=.002, op="sub")
    f.done("electric-ray", "THE ELECTRIC RAY, Torpedo torpedo (*): a soft round pancake half a metre across with a stout short tail that swims, lying in the sand of the Mediterranean and the warm Atlantic with only the small eyes out. Two KIDNEY-SHAPED BATTERIES in the disc give a blow of up to two hundred volts that stuns its prey and the hand that treads on it. "
           "Brown with blue EYE-SPOTS ringed in black. The Romans laid it living on gout and headache; Plato has Socrates compared to it, for he numbs whoever speaks with him, and torpor gave the torpedo its name.",
           {"body": "#a87a4e", "back": "#946a42", "pale": "#efe4d0", "fin": "#9c7048", "tail": "#9a6e46", "ring": "#2c2018", "spot": "#4a78c8", "dark": "#1a120c", "gill": "#3a2a1c"}, (.415, .042, .0085, .045), hz=.8, alt=(.05, .4), speed=(.1, .4), cell=.0066, back=.02, at=.0,
           coats=[{"name": "eyed"}, {"name": "marbled, dark", "body": "#6a5240", "back": "#584434", "fin": "#62503e", "tail": "#62503e", "ring": "#584434", "spot": "#4a3a2c"}])


@sp("sea/electric-ray")
def chimaera():
    f = Fish(1.0, [(.5, .0, -.03, .03), (.485, .032, -.05, .05), (.44, .07, -.066, .062), (.36, .092, -.08, .066), (.26, .096, -.088, .06), (.14, .078, -.08, .048), (0, .054, -.058, .034), (-.14, .034, -.038, .021), (-.28, .018, -.022, .011), (-.38, .01, -.012, .006), (-.46, .005, -.006, .003)], 19, joints=(-.02, -.18, -.32))
    f.up("dorsal", .235, .15, [(.235, .13), (.215, .16), (.19, .08), (.16, .02)]).horn("spine", [[.245, .09, 0, .006], [.25, .17, 0, .0045], [.235, .265, 0, 0]], "@spine").up("dorsal2", .13, -.27, [(.11, .022), (.0, .026), (-.12, .03), (-.24, .024)]).up("tailTop", -.28, -.45, [(-.31, .022), (-.4, .02)], "@tail").down("tailLow", -.24, -.45, [(-.28, .02), (-.4, .016)], "@tail")
    f.side("pectoral", .24, -.045, [(.03, .03, .07), (.12, .07, .19), (.17, .06, .17), (.16, .04, .1), (.1, .02, .03)], w=.06).side("pelvic", .03, -.05, [(.03, .03, .03), (.07, .045, .05), (.07, .02, .02)], w=.03)
    f.mouth([(.5, -.034), (.475, -.05), (.455, -.056)], .006).line("sense", [(.45, .04, .06), (.38, .01, .07), (.3, .03, .068), (.1, .02, .05), (-.1, .006, .03), (-.3, 0, .012)], "@line", .003).line("sense2", [(.47, -.01, .05), (.42, -.035, .064), (.36, -.03, .069), (.31, .0, .068)], "@line", .003).paint("gill", (.275, -.03, .06), (.006, .04, .03), "@dark", kc=.004)
    f.done("chimaera", "THE CHIMAERA, rabbit fish or ghost shark, Chimaera monstrosa (*): cousin of the sharks, 1 m long, of the dark water from 300 m down off Europe. A blunt rabbit's HEAD with plates for teeth, huge GREEN EYES that shine in the lamp, a skin without scales, silver-brown with seams like stitches; broad WINGS of fins on which it rows itself along, a tall venomous SPINE before the back fin, "
           "and the body running out to a THREAD like a rat's tail. Its line parted from the sharks' nearly four hundred million years ago.",
           {"body": "#a89a88", "back": "#6e5a48", "pale": "#e2dcd0", "fin": "#5c4c40", "tail": "#4e4238", "spine": "#d8ccb4", "line": "#54463a", "gill": "#3a3028", "dark": "#2a221c"}, (.4, .035, .024), iris="#3ad0a0", hz=.8, speed=(.2, .6), cell=.0062, back=.04, at=.03)


# ---- old lines of rivers and lakes -----------------------------------------------------------------------------------
@sp("sea/sturgeon")
def paddlefish():
    f = Fish(1.5, [(.3, .012, -.02, .03), (.27, .034, -.046, .042), (.2, .05, -.066, .05), (.1, .062, -.07, .052), (-.02, .062, -.062, .046), (-.14, .05, -.05, .034), (-.26, .032, -.032, .021), (-.35, .022, -.02, .012), (-.39, .014, -.014, .008)], 15, pat="mottle")
    f.sh.append(S("ell", id="paddle", c=[.395, .0, 0], r=[.115, .008, .034], k=.012, color="@paddle")); f.ell("paddleRoot", (.3, .0, 0), (.05, .016, .026), "@body", k=.02)
    f.ell("jaw", (.24, -.05, 0), (.06, .018, .036), "@pale", k=.01).mouth([(.29, -.028), (.25, -.034), (.2, -.036), (.17, -.03)], .005); f.ell("flap", (.11, -.012, .05), (.085, .026, .012), "@body", k=.006, rot=[0, 0, -4])
    f.up("dorsal", -.12, -.21, [(-.15, .05), (-.18, .07), (-.205, .03)]).down("anal", -.16, -.25, [(-.19, .05), (-.225, .065), (-.245, .02)]).side("pectoral", .13, -.05, [(.03, .035, .02), (.075, .05, .03), (.06, .02, .015)]).side("pelvic", -.05, -.045, [(.03, .035, .02), (.06, .04, .02)], w=.03)
    f.tail([(-.42, .07), (-.49, .13), (-.5, .12), (-.455, .03), (-.44, -.01), (-.47, -.075), (-.46, -.085), (-.4, -.04)])
    f.done("paddlefish", "THE AMERICAN PADDLEFISH, Polyodon spathula (*): a sturgeon's cousin of the Mississippi, 1.5 m here and up to 2, smooth and scaleless as a shark, with a flat PADDLE OF A SNOUT a third as long as itself, set with tens of thousands of pores that feel the electricity of water fleas; it swims with its great mouth hung open and strains them. "
           "Tiny eyes, gill covers drawn out behind into long points, an uneven shark's tail. Its kin swam beside the dinosaurs; the Chinese one, seven metres long, was lost in our own day.",
           {"body": "#6c7478", "back": "#454d52", "pale": "#dcdcd4", "paddle": "#7a8082", "fin": "#525a5e", "tail": "#4c5458", "gill": "#33393c", "dark": "#14181a"}, (.285, .004, .0055), hz=1, speed=(.3, .9), back=.04)


@sp("sea/pike")
def gar():
    f = Fish(1.0, [(.5, .004, -.006, .009), (.45, .008, -.01, .0105), (.38, .012, -.014, .014), (.32, .024, -.026, .026), (.26, .038, -.04, .036), (.12, .046, -.048, .041), (-.05, .046, -.048, .04), (-.2, .04, -.042, .033), (-.31, .028, -.03, .02), (-.38, .022, -.024, .013)], 24, pat="scales", fr=.03)
    f.mouth([(.505, -.001), (.45, -.002), (.38, -.004), (.33, -.01)], .0035); [f.horn(f"tooth{i}", [[.49 - .012 * i, .002, .0095 + .0002 * i, .0012], [.49 - .012 * i, -.008, .0105 + .0002 * i, 0]], "@tooth", mirror=True, sides=4) for i in range(11)]
    f.gill(.26, .034).up("dorsal", -.22, -.31, [(-.25, .05), (-.28, .062), (-.305, .03)]).down("anal", -.2, -.29, [(-.23, .045), (-.26, .058), (-.285, .025)]).side("pectoral", .24, -.02, [(.03, .025, .02), (.06, .03, .03), (.045, .008, .015)]).side("pelvic", .03, -.04, [(.025, .025, .012), (.05, .025, .014)], w=.02)
    f.tail([(-.43, .05), (-.48, .05), (-.5, .02), (-.495, -.015), (-.46, -.04), (-.4, -.03)], "@fin")
    for i, (x, y) in enumerate(((.24, .01), (.13, -.004), (.02, .006), (-.08, -.006), (-.17, .004), (-.25, -.004), (-.33, .002))): f.paint(f"spot{i}", (x, y, .04), (.014, .011, .03), "@spot", kc=.004)
    for i, (x, y) in enumerate(((-.26, .05), (-.285, .06), (-.24, -.065), (-.44, .025), (-.47, -.005), (-.43, -.018))): f.paint(f"fspot{i}", (x, y, 0), (.008, .007, .02), "@spot", kc=.002)
    f.done("gar", "THE LONGNOSE GAR, Lepisosteus osseus (*): a living spear of the rivers of eastern North America, 1 m long, in armour of hard shining DIAMOND SCALES that turned arrows and that were themselves made into arrowheads and ploughshare plates. A thin BEAK twice as long as the head, full of needles, the single back fin far behind over the anal, a round tail. "
           "It hangs still at the surface like a log and gulps air; its eggs are poison. Its kind has hardly changed in a hundred and fifty million years. Coats: the longnose; the alligator gar, a broad-beaked giant of the lower Mississippi, darker.",
           {"body": "#8c8858", "back": "#585a3a", "pale": "#eae4c8", "fin": "#a08048", "spot": "#2c2c1c", "tooth": "#ece6d2", "gill": "#3e3c26", "dark": "#1a1a10"}, (.325, .006, .0095), hz=1, cell=.0056, tris=(4800, 1500), back=.03, coats=[{"name": "longnose gar"}, {"name": "dark river", "body": "#6a6a48", "back": "#3e4230", "fin": "#7a6a42"}])


@sp("sea/gar")
def bowfin():
    f = Fish(.6, [(.5, .0, -.022, .02), (.47, .028, -.045, .046), (.4, .055, -.066, .062), (.3, .072, -.078, .066), (.15, .08, -.084, .064), (-.02, .078, -.08, .056), (-.18, .068, -.068, .042), (-.3, .052, -.05, .026), (-.38, .04, -.038, .015)], 17, pat="mottle")
    f.mouth([(.5, -.018), (.46, -.028), (.41, -.034), (.37, -.034)], .007).gill(.27, .06); [f.horn(f"nostril{z}", [[.492, .012, .014 * z, .004], [.508, .02, .018 * z, .003], [.515, .028, .02 * z, 0]], "@fin") for z in (-1, 1)]
    f.up("dorsal", .17, -.34, [(.14, .05), (.05, .062), (-.1, .062), (-.25, .06), (-.33, .035)]).down("anal", -.12, -.22, [(-.15, .05), (-.19, .06), (-.215, .03)]).side("pectoral", .24, -.045, [(.03, .03, .03), (.08, .035, .05), (.06, .005, .025)], "@fin2").side("pelvic", .03, -.07, [(.03, .03, .02), (.06, .03, .025)], "@fin2", w=.02)
    f.tail([(-.43, .075), (-.48, .07), (-.5, .03), (-.5, 0)]).paint("ocellusRim", (-.385, .03, .008), (.03, .024, .03), "@rim", kc=.003, bone="tail").paint("ocellus", (-.385, .03, .008), (.018, .016, .03), "@dark", kc=.003, bone="tail").line("cheek", [(.47, .0, .05), (.4, -.004, .068), (.31, -.01, .072)], "@dark", .004).line("cheek2", [(.46, -.04, .05), (.4, -.045, .062), (.31, -.045, .066)], "@dark", .003)
    f.done("bowfin", "THE BOWFIN, Amia calva (*): the last of a family that lived with the dinosaurs, 60 cm, of the weedy backwaters of eastern North America: a thick olive cylinder with a bony head, two little tubes for nostrils, and ONE LONG BACK FIN running half its length, which it ripples to glide forward or back without moving its body. "
           "The male has an orange-ringed BLACK EYE-SPOT at the root of the tail, and guards his ball of young; in foul water it breathes air.",
           {"body": "#6e6e40", "back": "#44482c", "pale": "#d8d0a4", "fin": "#56603a", "fin2": "#6a9a5a", "tail": "#5a5e38", "rim": "#e08a2a", "gill": "#33341e", "dark": "#14140c"}, (.42, .016, .0095), iris="#c88a30", hz=1, speed=(.2, .8), back=.05)


@sp("sea/eel")
def lungfish():
    f = Fish(.9, [(.5, .004, -.024, .02), (.46, .03, -.042, .04), (.38, .05, -.056, .05), (.26, .062, -.066, .052), (.1, .066, -.068, .05), (-.06, .06, -.06, .042), (-.2, .046, -.046, .028), (-.34, .026, -.026, .014), (-.44, .01, -.01, .006)], 18, joints=(.02, -.15, -.3), pat="mottle")
    f.up("dorsal", .08, -.43, [(.02, .02), (-.12, .04), (-.3, .05), (-.42, .034), (-.48, .01)], "@fin").down("anal", -.14, -.43, [(-.2, .022), (-.32, .04), (-.42, .03), (-.48, .008)], "@fin").mouth([(.5, -.016), (.47, -.026), (.43, -.03)], .005).paint("gill", (.27, -.02, .05), (.005, .03, .02), "@dark", kc=.004)
    f.horn("pectoral", [[.25, -.045, .04, .0095], [.19, -.085, .075, .0075], [.1, -.115, .1, .0055], [.0, -.135, .1, .003], [-.05, -.14, .09, 0]], "@fin", mirror=True).horn("pelvic", [[-.07, -.05, .03, .009], [-.13, -.085, .055, .007], [-.2, -.11, .07, .004], [-.26, -.12, .07, 0]], "@fin", mirror=True)
    f.done("lungfish", "THE AFRICAN LUNGFISH, Protopterus (*): 90 cm, of swamps that dry out. A long soft body whose one fin runs round the tail like an eel's, and four limp THREADS for limbs with which it walks on the bottom; it has true lungs, drowns if it is kept from the air, and when the water goes it burrows into the mud, wraps itself in a cocoon of its own slime "
           "and sleeps, for years if it must; people dig it up like a potato. Of all living fishes its line lies nearest to ours and every beast's that walks.",
           {"body": "#6e6450", "back": "#4a4436", "pale": "#c4b694", "fin": "#5e5444", "gill": "#2e281e", "dark": "#1a1610"}, (.44, .012, .006), iris="#8a7a4a", hz=.7, degs=(5, 12, 18), speed=(.1, .4), alt=(.1, .8), back=.05)


@sp("sea/dunkleosteus")
def coelacanth():
    f = Fish(1.7, [(.5, .004, -.03, .024), (.465, .04, -.058, .046), (.39, .072, -.08, .062), (.28, .092, -.096, .07), (.12, .1, -.102, .07), (-.04, .094, -.092, .06), (-.18, .076, -.076, .045), (-.3, .058, -.058, .03), (-.38, .04, -.04, .018), (-.455, .012, -.012, .007)], 17, pat="scales", fr=.06)
    f.mouth([(.502, -.022), (.47, -.036), (.43, -.044), (.4, -.042)], .007).gill(.265, .07).ell("jaw", (.435, -.055, 0), (.06, .02, .038), "@body", k=.012)
    def lobe(id, x, y, z, v, n, L, mirror=True, bone=None):      # (a fin on a fleshy stalk: the stalk a taper of two ells, the fan at its end)
        b = bone or f.bone(x); m = math.hypot(*v); v = [q / m for q in v]; at = lambda t, s=0: [x + v[0] * t + n[0] * s, y + v[1] * t + n[1] * s, z + v[2] * t + n[2] * s]
        f.sh.append(S("tube", id=id + "Lobe", bone=b, pts=[at(-.01) + [L * .2], at(L * .3) + [L * .2], at(L * .6) + [L * .13]], k=.012, color="@body", **({"mirror": True} if mirror else {})))
        f.sh.extend(F([at(L * .25, L * .16), at(L * .6, L * .32), at(L * .92, L * .22), at(L, 0), at(L * .9, -L * .24), at(L * .55, -L * .32), at(L * .22, -L * .16)], "@fin", id, bone=b, mirror=mirror))
    f.up("dorsal", .15, .05, [(.14, .11), (.105, .14), (.07, .12), (.045, .06)]); lobe("dorsal2", -.1, .08, 0, [-.6, .8, 0], [.8, .6, 0], .14, False); lobe("anal", -.14, -.078, 0, [-.6, -.8, 0], [.8, -.6, 0], .14, False)
    lobe("pectoral", .22, -.04, .058, [-.55, -.45, .7], [.75, -.5, .0], .18); lobe("pelvic", .0, -.082, .04, [-.5, -.7, .5], [.8, -.5, 0], .15)
    f.up("caudU", -.27, -.44, [(-.29, .075), (-.36, .1), (-.43, .085), (-.455, .03)], "@tail").down("caudL", -.27, -.44, [(-.29, .075), (-.36, .1), (-.43, .085), (-.455, .03)], "@tail"); f.sh += F([[-.45, .012, 0], [-.475, .034, 0], [-.5, .022, 0], [-.5, -.022, 0], [-.475, -.034, 0], [-.45, -.012, 0]], "@tail", "caudal", bone="tail")
    rng = __import__("random").Random(3)
    for i in range(26): x = rng.uniform(-.34, .4); y = rng.uniform(-.75, .8) * f.top(x); f.paint(f"fleck{i}", (x, y, surf_z(f.st, x, y, -.004)), (rng.uniform(.01, .022), rng.uniform(.007, .014), .014), "@fleck", kc=.003)
    f.done("coelacanth", "THE COELACANTH, Latimeria chalumnae (*): a fish known from stones 400 million years old and thought dead with the dinosaurs, until a trawler off South Africa brought one up three days before Christmas 1938. 1.7 m long, steel blue flecked with white, in hard rough scales; its paired fins stand on FLESHY STALKS and move crosswise like the legs of a walking beast, "
           "a THREE-LOBED TAIL with a little tuft in the middle, a hinge within the skull. By day it hangs in lava caves of the Comoros 200 m down, by night it drifts head down over the bottom; it bears living young after five years. Coats: the blue one; the brown one of Sulawesi; a fossil sea's.",
           {"body": "#46597a", "back": "#34445f", "pale": "#5e6e8a", "fin": "#3a4a66", "tail": "#3a4a66", "fleck": "#d4d8dc", "gill": "#1e2838", "dark": "#10161f"}, (.43, .02, .0135), iris="#d8d8b0", hz=.6, speed=(.15, .6), alt=(.5, 3), cell=.006, tris=(6000, 1800), back=.05,
           coats=[{"name": "blue"}, {"name": "Sulawesi, brown", "body": "#6e5a46", "back": "#544232", "pale": "#857260", "fin": "#5c4a3a", "tail": "#5c4a3a", "fleck": "#d8c8a4"}])


# ---- of reef, river mouth and table ----------------------------------------------------------------------------------
@sp("sea/seahorse")
def pipefish():
    f = Fish(.3, [(.5, .0045, -.0045, .004), (.41, .0052, -.0055, .0045), (.385, .012, -.011, .0085), (.34, .0135, -.0125, .01), (.28, .0125, -.0135, .0115), (.05, .0125, -.014, .0115), (-.05, .0095, -.0095, .0085), (-.25, .0068, -.0068, .006), (-.42, .0045, -.0045, .004)], 40, joints=(.05, -.13, -.3))
    for i in range(30): x = .3 - .024 * i; f.sh.append(S("ell", id=f"ring{i}", bone=f.bone(x), c=[x, (f.top(x) + f.bot(x)) / 2, 0], r=[.0028, (f.top(x) - f.bot(x)) / 2 + .0012, f.hw(x) + .0012], k=.002, kc=.002, color="@ring"))
    f.up("dorsal", .08, -.03, [(.07, .02), (.03, .026), (-.02, .022)]).side("pectoral", .315, .0, [(.006, -.006, .012), (.022, .0, .018), (.022, .008, .012)], w=.01).tail([(-.45, .012), (-.49, .018), (-.5, .008), (-.5, 0)], x=-.415).mouth([(.5, .001), (.495, -.002)], .002)
    f.done("pipefish", "THE GREATER PIPEFISH, Syngnathus acus (*): a SEAHORSE PULLED STRAIGHT, 30 cm long and thin as a pencil, armoured in bony rings, with a tube of a snout that sucks in shrimps one at a time and a tail like a tiny fan. It stands upright among the eelgrass of Europe's coasts and sways with it, and is grass. The male carries the eggs in a pouch along his belly, as the seahorse's does.",
           {"body": "#8a7a4c", "back": "#6a6038", "pale": "#cabc88", "ring": "#6e6238", "fin": "#b8aa78", "tail": "#7a6c42", "dark": "#1c180c"}, (.372, .003, .0052), hz=.5, degs=(2, 4, 6), speed=(.03, .15), alt=(.1, .6), cell=.0031, tris=(5000, 1500), back=.01, at=.004, coats=[{"name": "brown"}, {"name": "eelgrass green", "body": "#6a8040", "back": "#4c6230", "ring": "#54682e", "pale": "#b4c080"}])


@sp("sea/perch")
def archerfish():
    f = Fish(.2, [(.5, .004, -.006, .012), (.46, .03, -.035, .034), (.38, .062, -.09, .06), (.26, .095, -.14, .075), (.1, .125, -.165, .078), (-.04, .135, -.15, .068), (-.18, .105, -.105, .046), (-.28, .062, -.06, .026), (-.34, .045, -.043, .016)], 15)
    f.mouth([(.5, -.002), (.45, -.022), (.41, -.036)], .005).gill(.27, .08, -.02).up("dorsal", .0, -.25, [(-.02, .05), (-.05, .1), (-.09, .1), (-.15, .09), (-.22, .08), (-.255, .03)]).down("anal", -.03, -.25, [(-.06, .06), (-.1, .1), (-.16, .11), (-.22, .08), (-.255, .03)], "@finD").side("pectoral", .24, -.045, [(.04, -.01, .05), (.13, .01, .08), (.1, .03, .04)]).side("pelvic", .17, -.15, [(.03, .05, .01), (.08, .05, .02)], "@finD", w=.03)
    f.tail([(-.41, .1), (-.49, .125), (-.5, .1), (-.475, 0)])
    for i, (x, w, y) in enumerate(((.37, .018, .02), (.22, .03, .07), (.04, .034, .1), (-.13, .032, .09), (-.27, .022, .05))): f.paint(f"bar{i}", (x, y, 0), (w, .075, .2), "@bar", kc=.006)
    f.done("archerfish", "THE BANDED ARCHERFISH, Toxotes jaculatrix (*): the marksman of the mangroves from India to the Solomons, 20 cm: silver with five BLACK SADDLES, the back running STRAIGHT from the fin far behind to a pointed snout laid just under the surface. Its tongue and a groove in the palate make a gun barrel: it SHOOTS insects off the leaves with a jet of water over two metres, "
           "allowing for the light's bending and the drop, and is at the spot before its prey falls in.",
           {"body": "#d4d6cc", "back": "#9a9a76", "pale": "#f0f0ea", "bar": "#1e1e18", "fin": "#c8c070", "finD": "#3c3a2a", "tail": "#d0c058", "gill": "#6a6a58", "dark": "#16160f"}, (.395, .012, .024), iris="#d8c860", hz=2, speed=(.2, .7), back=.04, at=.05)


@sp("sea/sunfish")
def moonfish():
    f = Fish(1.3, [(.5, .0, -.02, .016), (.47, .06, -.065, .046), (.38, .155, -.15, .085), (.24, .235, -.235, .11), (.08, .265, -.275, .115), (-.08, .235, -.245, .098), (-.2, .155, -.165, .065), (-.29, .075, -.08, .034), (-.345, .045, -.046, .018)], 15)
    f.mouth([(.5, -.012), (.465, -.022), (.44, -.024)], .006).gill(.28, .12).up("dorsal", .2, -.29, [(.16, .13), (.12, .22), (.07, .1), (-.02, .045), (-.15, .05), (-.26, .07), (-.3, .05)]).down("anal", -.06, -.29, [(-.1, .035), (-.2, .05), (-.27, .075), (-.3, .05)])
    f.side("pectoral", .24, -.01, [(.04, -.05, .03), (.15, -.1, .07), (.24, -.1, .09), (.13, -.0, .05)], w=.05).side("pelvic", .1, -.255, [(.04, .05, .02), (.13, .15, .03), (.2, .19, .03), (.12, .04, .01)], w=.05).tail([(-.4, .11), (-.47, .2), (-.5, .215), (-.475, .11), (-.45, 0)])
    rng = __import__("random").Random(8)
    for i in range(46): x = rng.uniform(-.27, .38); y = rng.uniform(-.82, .82) * f.top(x); f.paint(f"dot{i}", (x, y, surf_z(f.st, x, y, -.006)), (.0095, .0095, .016), "@dot", kc=.003)
    f.done("moonfish", "THE OPAH or moonfish, Lampris guttatus (*): a great coin of the open ocean, 1.3 m across and weighing as much as a man: silvery blue passing to ROSE, strewn with white spots, every fin VERMILION, a gold-ringed eye. It flies through the water on its breast fins like a bird; and it is the one fish known that is WARM-BLOODED through and through, its gills returning the heat of the blood, "
           "so that in the cold at 300 m it sees and swims faster than what it hunts.",
           {"body": "#a87a86", "back": "#3e5480", "pale": "#d89a92", "dot": "#eef0f0", "fin": "#d8301e", "tail": "#d8301e", "gill": "#6a4450", "dark": "#2a141a"}, (.38, .035, .03), iris="#e0b83a", hz=.9, degs=(1, 4, 9), speed=(.5, 1.6), alt=(1, 5), cell=.0062, tris=(5000, 1500), back=.16, at=.08)


@sp("sea/marlin")
def roosterfish():
    f = Fish(1.1, [(.5, .0, -.018, .014), (.465, .036, -.045, .034), (.38, .08, -.084, .055), (.26, .108, -.112, .068), (.1, .116, -.12, .07), (-.05, .1, -.102, .06), (-.18, .068, -.07, .04), (-.28, .036, -.038, .02), (-.34, .022, -.022, .011)], 16)
    f.mouth([(.502, -.008), (.46, -.026), (.42, -.034)], .006).gill(.27, .08)
    for i, (L, b) in enumerate(((.13, .05), (.25, .09), (.31, .13), (.29, .15), (.24, .15), (.17, .12), (.09, .07))): x = .2 - .018 * i; y = f.top(x); f.horn(f"comb{i}", [[x, y - .01, 0, .0055], [x - b * .2, y + L * .45, 0, .0045], [x - b * .65, y + L * .8, 0, .003], [x - b * 1.25, y + L, 0, 0]], ("@comb", "@combD")[i % 2])
    f.up("dorsal", .07, -.26, [(.05, .06), (.01, .04), (-.1, .022), (-.25, .02)]).down("anal", -.02, -.26, [(-.05, .06), (-.09, .04), (-.18, .02), (-.25, .018)]).side("pectoral", .24, -.03, [(.05, .02, .03), (.17, .06, .07), (.1, .035, .025)]).side("pelvic", .18, -.11, [(.04, .05, .015), (.09, .07, .02)], w=.03).tail([(-.39, .07), (-.47, .155), (-.5, .17), (-.47, .08), (-.43, 0)])
    for i, P in enumerate(([(.3, .1, .03), (.2, .05, .072), (.1, -.02, .078), (-.05, -.04, .065), (-.2, -.02, .04), (-.33, -.0, .014)], [(.12, .11, .03), (.05, .07, .06), (-.05, .04, .062), (-.2, .03, .04), (-.33, .015, .012)], [(.4, .07, .03), (.36, .05, .05), (.32, .03, .062)])): f.line(f"stripe{i}", P, "@combD", .011, .006)
    f.done("roosterfish", "THE ROOSTERFISH, Nematistius pectoralis (*): the pez gallo of the Pacific shore from Mexico to Peru, 1.1 m: a silver racer with two dark bands curving down the flank, whose first back fin is SEVEN LONG PLUMES, banded blue-black and white, raised like a cock's comb when it charges a shoal of sardines through the surf.",
           {"body": "#c0c8c8", "back": "#53646e", "pale": "#eef0ec", "comb": "#d8dcd8", "combD": "#26303e", "fin": "#5c6668", "tail": "#4a545a", "gill": "#5a6468", "dark": "#14181c"}, (.41, .018, .015), iris="#c8b860", hz=1.8, speed=(.6, 1.9), back=.05, at=.04)


@sp("sea/perch")
def john_dory():
    f = Fish(.45, [(.5, .005, -.01, .012), (.465, .045, -.055, .028), (.38, .11, -.135, .044), (.25, .17, -.19, .05), (.08, .2, -.205, .048), (-.08, .18, -.18, .04), (-.2, .12, -.12, .028), (-.28, .055, -.055, .016), (-.34, .034, -.034, .01)], 16)
    f.mouth([(.5, .0), (.47, -.03), (.44, -.06)], .008).ell("jaw", (.455, -.06, 0), (.045, .026, .022), "@body", k=.012, rot=[0, 0, 40]).gill(.24, .12)
    for i in range(9): x = .2 - .034 * i; y = f.top(x); L = (.19, .25, .27, .26, .23, .2, .16, .12, .08)[i]; f.horn(f"spine{i}", [[x, y - .01, 0, .005], [x - .03, y + L * .5, 0, .004], [x - .1 - .03 * (i % 2), y + L, 0, 0]], "@spine")
    f.up("dorsal", .22, -.1, [(.2, .1), (.13, .15), (.03, .12), (-.06, .07)], "@web").up("dorsal2", -.1, -.28, [(-.12, .05), (-.18, .08), (-.25, .07), (-.285, .03)]).down("anal", -.08, -.28, [(-.1, .05), (-.17, .075), (-.25, .065), (-.285, .03)]).side("pectoral", .22, -.03, [(.03, -.02, .03), (.09, .0, .05), (.06, .03, .02)]).side("pelvic", .2, -.17, [(.05, .09, .015), (.16, .16, .02), (.09, .04, .01)], "@web", w=.04)
    for i in range(12): x = .2 - .038 * i; f.horn(f"thornU{i}", [[x, f.top(x) - .006, .012, .006], [x - .018, f.top(x) + .016, .02, 0]], "@spine", mirror=True, sides=5).horn(f"thornL{i}", [[x, f.bot(x) + .006, .012, .006], [x - .018, f.bot(x) - .016, .02, 0]], "@spine", mirror=True, sides=5)
    f.tail([(-.4, .06), (-.48, .08), (-.5, .05), (-.5, 0)]).paint("halo", (.08, .01, .045), (.062, .062, .03), "@halo", kc=.005).paint("thumb", (.08, .01, .045), (.046, .046, .03), "@thumb", kc=.005)
    for i in range(5): f.line(f"wave{i}", [(.3 - .02 * i, .1 - .05 * i, .05), (.12, .09 - .05 * i, .06), (-.05, .1 - .05 * i, .052), (-.22, .05 - .025 * i, .03)], "@wave", .005, .006)
    f.done("john-dory", "THE JOHN DORY, Zeus faber (*): a plate set on edge, 45 cm, so thin from the front that its prey does not see it come: olive-gold with wavy lines, a comb of LONG SPINES trailing threads, thorns along back and belly, a sad face whose mouth shoots out like a drawer, and on either flank a BLACK THUMB-MARK with a pale rim -- Saint Peter's, they say, "
           "who held it while he took the coin from its mouth; so it is saint-pierre, San Pietro and Petersfisch on every menu from Cornwall to Naples.",
           {"body": "#a89a5c", "back": "#7c7040", "pale": "#d8d0a8", "spine": "#8a7e4c", "web": "#7a7044", "fin": "#b0a470", "tail": "#9a8e58", "wave": "#877a44", "halo": "#dcd49a", "thumb": "#1c1c18", "gill": "#5a5230", "dark": "#201c10"}, (.36, .055, .026), iris="#d8c050", hz=.9, degs=(1, 4, 9), speed=(.1, .5), cell=.0066, tris=(5000, 1500), back=.1, at=.06)


@sp("sea/shark")
def remora():
    f = Fish(.6, [(.5, .0, -.02, .03), (.47, .016, -.03, .052), (.4, .03, -.04, .062), (.28, .038, -.048, .056), (.1, .04, -.05, .046), (-.08, .036, -.044, .036), (-.22, .028, -.032, .024), (-.34, .018, -.018, .011)], 19)
    f.sh.append(S("ell", id="disc", c=[.36, .034, 0], r=[.115, .009, .046], k=.003, color="@disc"))
    for i in range(14): x = .455 - .0145 * i; w = .038 * math.sqrt(max(.1, 1 - ((x - .36) / .112) ** 2)); f.sh.append(S("box", id=f"lath{i}", c=[x, .0425, w * .52], r=[.0026, .003, w * .46], rot=[0, 14, 0], k=.001, color="@lath", mirror=True))
    f.mouth([(.508, -.008), (.48, -.014), (.45, -.018)], .006).gill(.25, .04).up("dorsal", -.05, -.3, [(-.08, .045), (-.14, .04), (-.28, .018)]).down("anal", -.05, -.3, [(-.08, .045), (-.14, .04), (-.28, .018)]).side("pectoral", .23, .0, [(.03, -.02, .03), (.11, -.02, .05), (.07, .01, .02)]).side("pelvic", .2, -.045, [(.04, .02, .02), (.08, .02, .02)], w=.02).tail([(-.4, .05), (-.48, .07), (-.5, .05), (-.48, 0)])
    f.line("bandW", [(.42, -.012, .07), (.2, .004, .062), (0, .01, .046), (-.3, .01, .016)], "@white", .006, .004).line("bandD", [(.49, -.006, .05), (.4, -.002, .068), (.2, -.014, .062), (0, -.008, .046), (-.33, -.0, .014)], "@dark", .011, .004)
    f.done("remora", "THE SHARKSUCKER, Echeneis naucrates (*): 60 cm, the passenger of the warm seas: its first back fin has become an oval SUCKING DISC of slats on top of the flat head, with which it hangs beneath sharks, turtles, rays and ships, and is carried to dinner. Grey with a dark band from jaw to tail between two white ones. "
           "The ancients believed that one could hold back a warship, and blamed it for Actium; fishermen from Cuba to Zanzibar let it out on a line to catch turtles.",
           {"body": "#6e757a", "back": "#50575c", "pale": "#8a9094", "disc": "#8e9496", "lath": "#3a4044", "white": "#e4e6e4", "fin": "#2e3438", "tail": "#2e3438", "gill": "#33393d", "dark": "#1c2124"}, (.42, -.002, .009), hz=1.3, speed=(.5, 1.5), cell=.0056, tris=(4500, 1400), back=.03)


@sp("sea/lionfish")
def stonefish():
    f = Fish(.32, [(.5, .03, -.05, .05), (.46, .07, -.08, .1), (.37, .1, -.095, .15), (.25, .125, -.1, .155), (.1, .12, -.098, .125), (-.05, .1, -.086, .09), (-.18, .075, -.068, .06), (-.3, .05, -.048, .034), (-.37, .04, -.038, .024)], 12, pat="mottle", fr=.05)
    f.ell("jaw", (.48, .01, 0), (.05, .05, .075), "@body", k=.03, rot=[0, 0, 35]).ell("brow", (.385, .1, .07), (.045, .028, .032), "@wart", k=.03).ell("hollow", (.45, .085, .04), (.03, .02, .03), "@back", k=.02, op="sub"); f.sh.append(S("tube", id="mouth", pts=[[.52, .055, 0, .006], [.505, .05, .05, .006], [.47, .02, .09, .006]], k=.004, color="@dark", op="sub", mirror=True))
    rng = __import__("random").Random(5)
    for i in range(44): x = rng.uniform(-.32, .44); a = math.radians(rng.uniform(-20, 88)); y0 = (f.top(x) + f.bot(x)) / 2; h = (f.top(x) - f.bot(x)) / 2; r = rng.uniform(.008, .02); f.ell(f"wart{i}", (x, y0 + h * math.sin(a), f.hw(x) * math.cos(a)), (r, r * .8, r), ("@wart", "@back", "@weed", "@wart")[i % 4], k=.008, kc=.006, bone=f.bone(x))
    for i in range(12): x = .27 - .042 * i; y = f.top(x); f.sh.append(S("tube", id=f"spine{i}", bone=f.bone(x), pts=[[x, y - .02, 0, .016], [x - .02, y + .05, 0, .011], [x - .03, y + .075 + .01 * (i % 3), 0, .004]], k=.012, color="@wart"))
    f.up("dorsal", .25, -.27, [(.2, .035), (.0, .04), (-.2, .05), (-.26, .03)]).down("anal", -.12, -.28, [(-.16, .05), (-.24, .055), (-.29, .02)]).side("pectoral", .27, -.05, [(.0, .03, .06), (.05, .05, .14), (.15, .05, .16), (.19, .04, .1), (.16, .03, .03)], "@fin", w=.14).tail([(-.42, .07), (-.49, .075), (-.5, .03), (-.5, 0)])
    f.done("stonefish", "THE REEF STONEFISH, Synanceia verrucosa (*): the most venomous of all fishes, 32 cm of warty lump among the coral rubble of the Indian Ocean and the western Pacific, overgrown with weed until no eye can tell it from stone; the mouth opens UPWARD, and what swims over it is gone in a fiftieth of a second. Thirteen stout SPINES in the back stand on sacs of poison: "
           "whoever treads on one remembers it, if he lives. The Aboriginal dances of the north show the child how it lies and what it does.",
           {"body": "#6e5a48", "back": "#4e4036", "pale": "#8a7662", "wart": "#8a6a52", "weed": "#7a7a4a", "fin": "#8c5c44", "tail": "#6a5040", "dark": "#1a120e"}, (.395, .118, .0085, .092), iris="#b0623a", hz=.5, degs=(2, 5, 8), speed=(.01, .06), alt=(.03, .12), cell=.0085, tris=(7000, 2000), back=.06, lid="@wart")


@sp("sea/perch")
def cichlid():
    f = Fish(.11, [(.5, .0, -.02, .02), (.47, .04, -.05, .045), (.4, .088, -.085, .066), (.28, .125, -.118, .078), (.12, .132, -.13, .076), (-.04, .115, -.115, .064), (-.18, .082, -.082, .042), (-.27, .06, -.06, .025), (-.33, .054, -.054, .017)], 14)
    f.mouth([(.5, -.014), (.475, -.028), (.45, -.034)], .007).gill(.26, .08).up("dorsal", .24, -.27, [(.2, .06), (.05, .075), (-.1, .08), (-.22, .11), (-.3, .1), (-.28, .04)]).down("anal", -.05, -.25, [(-.08, .06), (-.16, .09), (-.28, .1), (-.27, .03)]).side("pectoral", .24, -.03, [(.04, -.02, .05), (.13, .0, .08), (.09, .03, .03)], "@fin2").side("pelvic", .17, -.12, [(.04, .05, .02), (.15, .11, .03), (.08, .03, .01)], "@edge", w=.03).tail([(-.39, .085), (-.48, .1), (-.5, .05), (-.495, 0)])
    f.sh += [{**q, "when": "bars"} for q in bars([.34, .21, .1, 0, -.1, -.19, -.28], .01, .13, .017, taper=[.8, 1, 1, .95, .8, .6, .5])]; f.sh.append(S("tube", id="edgeD", pts=[[.2, f.top(.2) + .055, 0, .012], [.05, f.top(.05) + .07, 0, .012], [-.1, f.top(-.1) + .075, 0, .012], [-.2, f.top(-.2) + .09, 0, .012]], k=.001, kc=.003, color="@edge", op="paint"))
    f.done("cichlid", "A CICHLID of Lake Malawi, a mbuna (*): 11 cm, blunt and deep, grazing the weed from the sunlit rocks. From one or two ancestors the great lakes of Africa have bred MORE THAN A THOUSAND KINDS within a few hundred thousand years, each with its own teeth, table and colours, the quickest making of species known; most mothers carry the eggs and then the young in their MOUTH. "
           "Coats: the yellow lab, lemon with a black edge to the fins; the zebra mbuna, sky blue with dark bars (`bars`); the red zebra hen, orange; the auratus cock, dark.",
           {"body": "#f0c41e", "back": "#e8b81a", "pale": "#f6dc6a", "fin": "#f0c83a", "fin2": "#f2dc90", "edge": "#16161a", "tail": "#f0c83a", "bar": "#24304a", "gill": "#a07a10", "dark": "#1a160a"}, (.41, .022, .024), iris="#c89a30", hz=2.2, speed=(.15, .5), alt=(.2, 1), cell=.0078, tris=(3200, 1100), back=.05, at=.05, params={"bars": False},
           coats=[{"name": "yellow lab"}, {"name": "zebra mbuna", "params": {"bars": True}, "body": "#8ab4e0", "back": "#6a98d0", "pale": "#b8d0e8", "fin": "#a8c8ec", "fin2": "#c8d8e8", "tail": "#a0c0e4", "gill": "#3a5478", "edge": "#9abce4"}, {"name": "red zebra", "body": "#e87a30", "back": "#dc6a24", "pale": "#f0a468", "fin": "#ec8a44", "fin2": "#f0b088", "tail": "#ec8a44", "gill": "#a04a18", "edge": "#f0a060"},
                  {"name": "dark cock", "body": "#3a3a4a", "back": "#2c2c3a", "pale": "#4c4c60", "fin": "#8aa0d0", "fin2": "#6a7090", "tail": "#6a80b8", "gill": "#1c1c28", "edge": "#14141c"}])


# ---- of the deep -----------------------------------------------------------------------------------------------------
@sp("sea/monkfish")
def tripod_fish():
    f = Fish(.3, [(.5, .0, -.016, .02), (.47, .018, -.028, .034), (.4, .034, -.036, .04), (.25, .04, -.04, .038), (.05, .036, -.036, .032), (-.15, .026, -.026, .022), (-.29, .018, -.018, .012), (-.36, .015, -.015, .008)], 17)
    f.mouth([(.505, -.006), (.46, -.016), (.41, -.02), (.37, -.018)], .005).gill(.3, .03).up("dorsal", .08, -.02, [(.06, .08), (.03, .1), (-.01, .05)]).down("anal", -.06, -.14, [(-.08, .05), (-.12, .055), (-.135, .025)])
    f.horn("stilt", [[.1, -.03, .024, .006], [.07, -.16, .11, .0052], [.02, -.34, .24, .0042], [-.03, -.5, .36, .003]], "@ray", mirror=True).horn("stiltTail", [[-.37, -.012, 0, .0055], [-.44, -.14, 0, .0048], [-.54, -.33, 0, .004], [-.63, -.5, 0, .003]], "@ray", bone="tail").tail([(-.41, .06), (-.48, .1), (-.5, .085), (-.46, .01), (-.45, -.02), (-.46, -.06), (-.43, -.06), (-.38, -.014)])
    for i in range(7): a = -.5 + .28 * i; f.horn(f"feeler{i}", [[.27, .012, .036, .0032], [.24 + .03 * math.cos(a), .07 + .06 * (1 - math.cos(a)), .1 + .05 * math.cos(a), .0026], [.2 + .03 * i - .05, .19 + .012 * i, .17 - .012 * i, 0]], "@ray", mirror=True, sides=5)
    f.sh += F([[.14, -.032, .02], [.1, -.06, .05], [.08, -.15, .1], [.1, -.13, .1], [.13, -.06, .05]], "@fin", "pelvic", mirror=True)
    f.done("tripod-fish", "THE TRIPOD FISH, Bathypterois grallator (*): 30 cm of fish on STILTS a metre high. On the plains of the sea floor, four kilometres down, it stands facing the current on three stiff threads, two of the belly fins' and one of the tail's, and holds up its breast fins like the fingers of two hands to feel the shrimps that drift against them; its eyes are almost nothing. "
           "When it swims the stilts go soft and trail. Each is male and female at once, for it may never meet another.",
           {"body": "#57504c", "back": "#3a3532", "pale": "#6e6660", "fin": "#8a7f78", "tail": "#6a605a", "ray": "#a0958c", "gill": "#1e1a18", "dark": "#14110f"}, (.455, .008, .0045), iris="#3a3a3a", hz=.3, degs=(1, 2, 3), speed=(.01, .05), alt=(.16, .17), cell=.006, back=.03)


@sp("sea/barracuda")
def lizardfish():
    f = Fish(.3, [(.5, .004, -.012, .014), (.47, .018, -.026, .028), (.4, .036, -.036, .04), (.3, .046, -.044, .046), (.14, .046, -.046, .044), (-.05, .04, -.04, .036), (-.2, .03, -.03, .025), (-.3, .02, -.02, .014), (-.36, .016, -.016, .01)], 18, pat="mottle", fr=.05)
    f.mouth([(.508, -.002), (.46, -.007), (.41, -.012), (.36, -.016)], .007).gill(.28, .036); [f.horn(f"tooth{i}", [[.49 - .014 * i, .001 - .001 * i, .018 + .0026 * i, .0017], [.49 - .014 * i, -.011 - .001 * i, .019 + .0027 * i, 0]], "@tooth", mirror=True, sides=4) for i in range(9)]
    f.up("dorsal", .1, -.0, [(.08, .09), (.05, .1), (.01, .04)]).up("adipose", -.22, -.25, [(-.235, .022), (-.25, .02)]).down("anal", -.16, -.25, [(-.18, .04), (-.22, .035), (-.245, .016)]).side("pectoral", .26, .0, [(.02, -.01, .03), (.07, .01, .05), (.05, .015, .02)]).side("pelvic", .2, -.04, [(.03, .035, .05), (.1, .05, .09), (.13, .045, .08), (.07, .01, .03)], w=.025).tail([(-.41, .07), (-.49, .1), (-.5, .085), (-.45, 0)])
    for i in range(8): x = .28 - .078 * i; f.paint(f"saddle{i}", (x, f.top(x), 0), (.018, .03, .06), "@bar", kc=.01).paint(f"blot{i}", (x + .03, .0, f.hw(x)), (.016, .009, .02), "@bar", kc=.006)
    f.done("lizardfish", "THE LIZARDFISH, Synodus (*): 30 cm of patience on sand and rubble in every warm sea: a round body like a cigar, a LIZARD'S HEAD with a wide grin full of needles, even on the tongue, propped up on its spread belly fins with the head raised. Blotched in sand and rust, it digs itself in to the eyes and shoots up at whatever passes.",
           {"body": "#b09a7c", "back": "#8a7256", "pale": "#ece4d4", "bar": "#7c4a34", "fin": "#c8b498", "tail": "#b49c7c", "tooth": "#f0ece2", "gill": "#54422e", "dark": "#2a1e14"}, (.425, .03, .0125), iris="#c8a050", hz=1, speed=(.1, .7), alt=(.06, .3), cell=.0062, back=.03)


@sp("sea/barracuda")
def lancetfish():
    f = Fish(1.5, [(.5, .003, -.008, .008), (.45, .014, -.02, .014), (.38, .024, -.028, .02), (.28, .03, -.032, .022), (.1, .03, -.03, .021), (-.1, .026, -.026, .018), (-.27, .018, -.018, .012), (-.37, .012, -.012, .008)], 26, joints=(.0, -.18, -.31))
    f.mouth([(.505, .0), (.45, -.006), (.39, -.011), (.36, -.012)], .0042).gill(.315, .022); [f.horn(f"fang{i}", [[x, y, z, .0022], [x - .002, y + s * L, z, 0]], "@tooth", mirror=True, sides=5) for i, (x, y, z, L, s) in enumerate(((.485, .0, .006, .01, -1), (.46, -.003, .01, .02, -1), (.445, -.004, .011, .018, -1), (.425, -.006, .014, .008, -1), (.478, -.01, .007, .012, 1), (.43, -.012, .013, .008, 1)))]
    f.up("dorsal", .31, -.19, [(.3, .05), (.25, .1), (.16, .13), (.05, .135), (-.06, .12), (-.15, .09), (-.185, .04)], "@sail").up("adipose", -.285, -.31, [(-.3, .016), (-.315, .014)]).down("anal", -.24, -.32, [(-.26, .03), (-.28, .02), (-.315, .01)]).side("pectoral", .3, -.022, [(.03, .025, .015), (.1, .055, .03), (.05, .015, .01)]).side("pelvic", .04, -.028, [(.02, .02, .01), (.04, .02, .01)], w=.015).tail([(-.42, .05), (-.49, .095), (-.5, .09), (-.45, .02), (-.44, 0)])
    f.done("lancetfish", "THE LANCETFISH, Alepisaurus ferox (*): a thin silver ghost of the open ocean from the twilight down to 1800 m, 1.5 m long and weighing less than a cat: a SAIL like a sailfish's folding into the back, no scales, watery flesh, and in the long jaws two DAGGERS. It eats whatever it meets, its own young too, and hardly digests it, so that the bellies of those washed up are searched by scholars for beasts nobody had seen before. "
           "Its kin were long called after the dinosaurs: the name means scaleless lizard.",
           {"body": "#a8b0b4", "back": "#3e464e", "pale": "#c8ced0", "sail": "#2a3038", "fin": "#3a4248", "tail": "#343c42", "tooth": "#ecebe2", "gill": "#3c444a", "dark": "#14181b"}, (.405, .008, .0105), iris="#9ab0a8", hz=.9, speed=(.3, 1.2), alt=(1, 5), cell=.0044, tris=(5200, 1500), back=.02)


@sp("sea/lancetfish")
def sabertooth_fish():
    f = Fish(.16, [(.5, .002, -.018, .02), (.465, .045, -.045, .04), (.4, .075, -.066, .052), (.3, .088, -.08, .056), (.14, .084, -.082, .052), (-.04, .068, -.068, .04), (-.2, .046, -.046, .025), (-.31, .03, -.03, .014), (-.36, .025, -.025, .01)], 15, pat="mottle")
    f.mouth([(.502, -.012), (.46, -.02), (.4, -.03), (.35, -.036)], .008).gill(.27, .06); [f.horn(f"fang{i}", [[x, y, z, .0042], [x - .004, y - L * .6, z * 1.02, .003], [x - .012, y - L, z, 0]], "@tooth", mirror=True, sides=6) for i, (x, y, z, L) in enumerate(((.47, -.012, .03, .05), (.44, -.018, .042, .036), (.41, -.022, .05, .022), (.385, -.026, .054, .014)))]
    f.ell("tubeEye", (.415, .066, .028), (.034, .03, .02), "@back", k=.01).up("dorsal", .12, .02, [(.1, .08), (.07, .1), (.03, .04)]).up("adipose", -.17, -.2, [(-.185, .03), (-.205, .026)]).down("anal", -.02, -.28, [(-.05, .075), (-.1, .06), (-.2, .035), (-.27, .02)]).side("pectoral", .24, -.04, [(.03, .03, .03), (.11, .05, .05), (.08, .01, .02)]).side("pelvic", .06, -.075, [(.02, .04, .015), (.06, .04, .02)], w=.02).tail([(-.41, .065), (-.49, .1), (-.5, .085), (-.45, 0)])
    f.done("sabertooth-fish", "THE SABERTOOTH FISH, Evermannella (*): a hand-long hunter of the twilight water between 400 and 1000 m: brown-black and scaleless, the FANGS of the palate curved and so long that they stand out of the closed mouth, and eyes that are TUBES looking straight up, to find the shadow of its prey against the last light. Its stomach stretches over a meal larger than itself.",
           {"body": "#4a3e3c", "back": "#2e2628", "pale": "#5c4e4c", "fin": "#6e5e5a", "tail": "#54464a", "tooth": "#f0ece0", "gill": "#1a1416", "dark": "#120d0e"}, (.42, .068, .03, .022), iris="#5a9a8a", hz=1, speed=(.1, .5), alt=(.6, 3), cell=.0076, back=.05)


@sp("sea/monkfish")
def deep_sea_anglerfish():
    f = Fish(.18, [(.46, .03, -.1, .07), (.43, .1, -.16, .13), (.33, .18, -.205, .18), (.18, .215, -.22, .195), (.02, .2, -.205, .175), (-.1, .15, -.155, .125), (-.2, .09, -.095, .07), (-.28, .055, -.058, .038), (-.33, .045, -.045, .026)], 12, pat="mottle", fr=.06)
    f.ell("jaw", (.42, -.1, 0), (.08, .1, .12), "@body", k=.03, rot=[0, 0, 30]); f.sh.append(S("ell", id="maw", c=[.49, -.02, 0], r=[.1, .052, .13], rot=[0, 0, 38], k=.01, color="@dark", op="sub"))
    for i, a in enumerate((8, 26, 44, 62)):
        t = math.radians(a); c, q = math.cos(t), math.sin(t); f.horn(f"fangU{i}", [[.4 + .055 * c, .055 - .012 * i, .125 * q, .0055], [.418 + .058 * c, .005, .128 * q, .0042], [.415 + .055 * c, -.045 + .016 * (i % 2), .125 * q, 0]], "@tooth", mirror=True, sides=6); f.horn(f"fangL{i}", [[.43 + .058 * c, -.08 + .014 * i, .11 * q, .0055], [.445 + .062 * c, -.03 + .01 * i, .116 * q, .0042], [.43 + .06 * c, .035 - .012 * (i % 2), .114 * q, 0]], "@tooth", mirror=True, sides=6)
    f.horn("rod", [[.34, .175, 0, .012], [.38, .28, 0, .008], [.47, .35, 0, .006], [.57, .33, 0, .005], [.6, .28, 0, .004]], "@rod"); f.sh += [S("ell", id="lure", c=[.603, .258, 0], r=[.026, .03, .026], k=.004, color="@lure"), S("ell", id="lureTip", c=[.612, .236, 0], r=[.012, .016, .012], k=.004, color="@lureT")]
    for i, z in enumerate((-.03, 0, .03)): f.horn(f"lash{i}", [[.61, .24, z * .4, .004], [.62, .205, z, .0025], [.615, .17, z * 1.5, 0]], "@lureT", sides=5)
    f.up("dorsal", -.17, -.28, [(-.2, .08), (-.25, .1), (-.29, .05)]).down("anal", -.18, -.28, [(-.21, .07), (-.25, .09), (-.29, .04)]).side("pectoral", .02, -.03, [(.03, -.03, .05), (.09, .0, .08), (.07, .03, .03)], w=.05).tail([(-.38, .1), (-.48, .14), (-.5, .07), (-.5, 0)])
    rng = __import__("random").Random(2)
    for i in range(18): x = rng.uniform(-.2, .32); a = math.radians(rng.uniform(-40, 80)); r = rng.uniform(.008, .014); f.ell(f"wart{i}", (x, (f.top(x) + f.bot(x)) / 2 + (f.top(x) - f.bot(x)) / 2 * math.sin(a), f.hw(x) * math.cos(a)), (r, r, r), "@back", k=.006, bone=f.bone(x))
    f.done("deep-sea-anglerfish", "THE HUMPBACK ANGLERFISH, the black seadevil, Melanocetus johnsonii (*): the hen, a black ball of 18 cm that is mostly MOUTH, of the lightless water below 1000 m. From her brow grows a ROD with a LURE in which bacteria make a cold blue light; what comes to look passes the glass-clear fangs, which fold inward only. The cock is three centimetres long, finds her by scent, and holds on with his teeth; "
           "in some of her kin he grows fast to her, shares her blood and never leaves again.",
           {"body": "#2c2628", "back": "#1e1a1c", "pale": "#352e30", "fin": "#4a3e40", "tail": "#4a3e40", "rod": "#4e4446", "lure": "#a8f0f4", "lureT": "#dcfcff", "tooth": "#dce4e0", "gill": "#120e10", "dark": "#0c090a"}, (.37, .13, .0085), iris="#6a8a90", hz=.7, degs=(2, 7, 12), speed=(.02, .15), alt=(.8, 4), cell=.0092, tris=(6000, 1800), back=.08)


@sp("sea/eel")
def lancelet():
    f = Fish(.05, [(.5, .006, -.008, .003), (.46, .022, -.024, .0095), (.35, .042, -.04, .018), (.18, .054, -.05, .0225), (0, .055, -.05, .022), (-.2, .046, -.04, .017), (-.36, .026, -.024, .0095), (-.46, .008, -.008, .003)], 24, joints=(.1, -.12, -.3))
    for i in range(24): x = .36 - .032 * i; h = f.top(x) * .8; f.line(f"muscle{i}", [(x - .014, h, f.hw(x) * .62), (x + .006, .006, f.hw(x) * 1.02), (x - .014, -h * .7, f.hw(x) * .75)], "@line", .0025, .002)
    for i in range(7): a = -.9 + .3 * i; f.horn(f"cirrus{i}", [[.45 - .006 * i, -.022, .005, .0026], [.47 - .01 * i, -.045, .012, .002], [.475 - .016 * i, -.062, .009, 0]], "@body", mirror=True, sides=4)
    for i in range(12): x = .24 - .034 * i; f.paint(f"gonad{i}", (x, -.03, f.hw(x)), (.013, .012, .014), "@gonad", kc=.003)
    f.up("dorsal", .46, -.4, [(.4, .01), (.1, .012), (-.3, .012), (-.38, .03)]).down("anal", -.14, -.4, [(-.2, .01), (-.3, .012), (-.38, .03)]).tail([(-.46, .03), (-.5, .0)], x=-.4)
    f.done("lancelet", "THE LANCELET, Branchiostoma lanceolatum (*): a glassy sliver of 5 cm, pointed at either end, that lives upright in clean coarse sand with only the FRINGE OF ITS MOUTH showing. It has no head, no brain to speak of, no eyes, no heart, but a STIFF ROD down the back, a nerve above it, gill slits, and its muscles in chevrons: the plan on which every fish, bird and man is built, before there were bones. "
           "In China's Xiamen it was fished by the ton and eaten with eggs.",
           {"body": "#dcc8b4", "back": "#d0b8a2", "pale": "#ead8c6", "line": "#b8967e", "gonad": "#e8c88a", "fin": "#e6dace", "tail": "#e6dace", "dark": "#4a3a30"}, (.485, .002, .0022, .002), hz=3, degs=(6, 12, 18), speed=(.05, .25), alt=(.02, .2), cell=.0052, back=.03)


if __name__ == "__main__":
    for n in sys.argv[1:] or SP:
        after, f = SP[n]; f(); d = creaturefold.read(REPO + f"assets/creatures/sea/{n}.json"); d["name"] = n; put("sea/" + n, d, after)
