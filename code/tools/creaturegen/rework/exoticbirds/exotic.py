# exotic.py [names...] -- the exotic birds of the world's far corners, each modelled for itself on nb.py's standing body
#   plan (code/tools/creaturegen/birds; units: the bird's length, bill tip to tail tip) with newbirds.py's helpers as a
#   library and eblib.py (a copy of rework/bigbirds/bblib.py): the secretary-bird, the kiwi, the laughing kookaburra,
#   the greater roadrunner, the hoatzin, the scarlet macaw (perched -- parrot.json is the macaw aloft), the resplendent
#   quetzal and the hammerkop. Each its own build and posture, its own bill (made the engine's two-mandible horns after:
#   eblib.horn_bill, or the parrot profile of sharp/review.py), legs, tail, head features, painted plumage and coats.
#   Writes assets/creatures/birds/<name>.json whole: re-running reproduces it.
#     python3 code/tools/creaturegen/rework/exoticbirds/exotic.py [names]      (none: all of them)
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eblib import *
from eblib import _rot
from newbirds import parrot_bill


def streaks(pre, centre, radii, dirs, Ls, Ws, col, side=True, spin=0, bone="body", seed=1, jit=.25):
    """streaks of paint on the body: from `centre` (body units, tilted with the trunk) along each of `dirs` (the body's
       frame scaled by `radii`) to the skin, a dab Ls long (along the body) and Ws across (units); side: laid flat on a
       flank (x and y), else on a back or a breast (along the profile); mirrored off the midline"""
    import random
    rg = random.Random(seed)
    def ex(B, M, R, u, sh):
        out = []
        for i, d in enumerate(dirs):
            dd = [d[0] * radii[0], d[1] * radii[1], d[2] * radii[2]]
            frm = B([centre[0], centre[1], 0]); q = _rot(dd, T_[0]); q = [q[0], q[1], dd[2]]
            L_ = (Ls[i] if isinstance(Ls, (list, tuple)) else Ls) * u * (1 + rg.uniform(-jit, jit)); W_ = (Ws[i] if isinstance(Ws, (list, tuple)) else Ws) * u
            e = nbwing.paint(sh, "%s%d" % (pre, i), frm, q, L_, W_, max(W_, .002 * u), col, bone=bone, k=W_ * .2, kc=W_ * .3, side=side,
                             spin=round(spin + (T_[0] if side else 0) + rg.uniform(-8, 8), 1), mirror=abs(d[2]) > .05)
            e["op"] = "paint"; out.append(e)
        return out
    return ex

def cocked(trunk, tail, tilt):
    """post(): a COCKED tail's rows put back on the rump (rework/passerines/passerines.py's, with graduated `lens`): nb.py
       settles the fan out of the body along the tail's own up -- for a raised tail that is forward, and it slid the
       fan's root up the back. Each row's root back inside the rump, its tip the tail's length out along its angle"""
    def post(B, M, R, u, sh):
        fe = next(s_ for s_ in sh if s_.get("id") == "tail"); k = len(fe["rows"])
        for i, r_ in enumerate(fe["rows"]):
            s_ = 1 - 2 * i / (k - 1)
            a = B([-trunk[0] * .85, trunk[1] * .2, s_ * tail["w"] * .8])
            d = _rot(_rot([-1, 0, s_ * tail["spread"]], tail["ang"]), tilt); n_ = math.sqrt(sum(x * x for x in d))
            Ln = tail["len"] * (tail["lens"][i] if tail.get("lens") else 1)
            r_["at"] = a; r_["to"] = [round(a[j] + d[j] / n_ * Ln * u, 4) for j in range(3)]
        bd = tail.get("band")
        for sb in (s_ for s_ in sh if s_.get("id") in ("tailB", "tailU") and bd):   # (the band laid back over the moved fan)
            for r_, t_ in zip(sb["rows"], fe["rows"]):
                r_["at"] = [round(v, 4) for v in lerp(t_["at"], t_["to"], bd["f0"])]; r_["to"] = [round(v, 4) for v in lerp(t_["at"], t_["to"], bd["f1"])]
        return []
    return post

SP = {}
def sp(f): SP[f.__name__.replace("_", "-")] = f; return f

# =====================================================================================================================
# THE LAUGHING KOOKABURRA
# =====================================================================================================================
@sp
def kookaburra():
    # the laughing kookaburra: the giant kingfisher of the Australian bush -- stocky, BIG-HEADED, the HUGE heavy bill
    # (dark above, pale horn below) as long as the head; off-white head and underparts, the DARK BROWN EYE-STRIPE from
    # the bill back through the eye to the nape, the crown streaked brown; brown back and wings, the shoulder spangled
    # pale blue; the square RUFOUS TAIL barred black and tipped white; short legs
    c = pal("#5e4630", "#eee8da", head="#ece4d2", wing="#5a4230", tail="#b8642e", bill="#2a2622", billLo="#d8c8a4", leg="#8a8070",
            crown="#d8ccb6", cheek="#ece4d2", throat="#f2eee4", neck="#e6dcc8", stripe="#3e2c1e", streak="#8a6e52", rump="#7a6a58",
            spang="#6aa0c0", cov="#5a4230", wpad="#54402e", primTip="#2e2218", tailTip="#ece4d4", bar="#e8e0d0", eye="#2a1a10", vent="#f0ebe0")
    make("kookaburra", "a laughing kookaburra on a gum branch: the giant kingfisher of the Australian bush -- stocky and big-headed, the huge heavy bill as long as the head, blackish above and pale horn below; off-white head and underparts, the dark brown eye-stripe from the bill back through the eye to the nape, the crown streaked brown; the brown back and wings, the shoulder spangled pale blue; the square rufous tail barred black and tipped white; short dull legs, the toes joined at the base. (rework/exoticbirds/exotic.py)",
         .43, c, eye=.02, sink=.75, socket=1.08,
         bill=dict(len=.2, r=.042, droop=4, curve=3, depth=1.5, prof=.75, wprof=.85, wK=.75, upK=.8, loK=.8, tipW=.1, hook=.003, hookR=.3, lowTip=.95, baseY=.08),
         **M_(MED, dict(mesh=[5200, 1200], focus={"head": 4}, cell=.0026, tilt=34, trunk=[.2, .12, .12], breast=[.13, .12, .115], bc=[.08, -.01],
         neck=[[.11, .07, .09], [.15, .11, .085]], head=[.19, .165], hr=[.095, .082, .082],
         tail=dict(len=.32, w=.07, n=6, ang=-12, spread=.16, bars={"n": 8, "dark": .7}),
         fold=dict(S=[.1, .07, .115], T=[-.28, .0, .06], H=.11, w=.05, pad=PAD(col="@wpad", tipCol="@primTip", len=.6,
                   patches=[dict(x=x_, y=y_, rx=.07, ry=.08, col="@spang", paint=True) for x_, y_ in ((.08, .22), (.2, .18), (.14, .4), (.3, .34))])),
         tars=.05, tib=.02, gap=.008, legr=.012, toes=.07,
         spread=dict(span=1.7, armF=.4, asp=2.0, tipC=.6, hsweep=.1), wing=dict(armK=1.1, th=(20, 70), rounded=True, n=NOTRACT),
         flags={"print": "bird", "shy": 4, "peck": .4}, flight=dict(speed=1.2),
         coats=[{"name": "laughing kookaburra"},
                {"name": "blue-winged kookaburra", "spang": "#4a88c8", "cov": "#3a6aa8", "wpad": "#3a6aa8", "head": "#e8e0d0", "crown": "#c8bca8", "tail": "#2a4a8a", "tailTip": "#c8d0e0", "stripe": "#c0b4a0", "eye": "#e8e0c8"}],
         marks=[P("h", "stripe", [-.01, .0, .06], [.1, .018, .04], "@stripe", mirror=True, rot=-6, k=.003, kc=.002),
                P("h", "stripeN", [-.09, -.012, .045], [.04, .022, .04], "@stripe", mirror=True, rot=-30, k=.004, kc=.003),
                P("h", "crownS", [-.015, .062, 0], [.07, .03, .035], "@streak", k=.006, kc=.006),
                P("h", "napeD", [-.075, .03, 0], [.03, .035, .045], "@stripe", k=.006, kc=.006),
                P("b", "backD", [-.01, .095, 0], [.2, .06, .11], "@back", k=.01, kc=.008),
                P("m", "mantleD", [.09, .14, 0], [.05, .035, .07], "@back", k=.01, kc=.01),
                P("b", "underW", [.05, -.06, 0], [.16, .06, .1], "@under", k=.008, kc=.006)])))

# =====================================================================================================================
# THE SECRETARY-BIRD
# =====================================================================================================================
@sp
def secretary_bird():
    # the secretary-bird: the striding eagle of the African grasslands, a metre and more tall -- an eagle's HOOKED HEAD
    # on a crane's body: the VERY LONG LEGS, bare and pinkish-grey below, feathered BLACK to the heel above (the
    # "trousers"); pale grey body and coverts, the flight feathers black; the bare ORANGE FACE round the dark eye; the
    # CREST of long black-tipped quills drooping behind the head (raised in display); the long graduated tail, its two
    # CENTRAL FEATHERS drawn out far past the rest, grey banded black and tipped white
    c = pal("#a8aeb2", "#c4c8ca", head="#b4b8bc", wing="#a2a8ac", tail="#9ca2a6", bill="#3a3634", billLo="#4a4644", leg="#c8a898",
            neck="#b8bcc0", crown="#a4a8ac", cheek="#b8bcc0", throat="#d0d4d6", thigh="#1c1c1e", vent="#2a2a2c", rump="#2e2e30",
            cov="#a8aeb2", gcov="#9ea4a8", sec="#1e1e20", secTip="#262628", prim="#161618", primTip="#121214", wpad="#a0a6aa", blk="#1a1a1c",
            face="#e8742a", quill="#3a3c40", quillT="#101012", tailTip="#c8cccf", tband="#18181a", talon="#2a2624", eye="#4a2a18", lid="#e8742a")
    hc, hr = [.27, .375], [.054, .044, .042]
    # (the crest: long quills rooted along the nape behind the eye, drooping back and a little out, black-tipped)
    quills = plumes("quills", [[hc[0] - .018 - .008 * i, hc[1] + .026 - .008 * i, .01 + .004 * i] for i in range(7)],
                    [[-1, .5 - .14 * i, .12 + .04 * i] for i in range(7)], [.1, .12, .13, .13, .12, .1, .085], .016, "@quill", "@quillT",
                    n=7, bone="head", up=[0, .3, 1], curve=-.12, camber=.03, seed=61, vary=.2, jitter=.15)
    def brow(B, M, R, u):
        # (the eagle's brow: a shelf over the eye, so the face frowns as a raptor's does)
        return [ell("brow", M([hc[0] + .014, hc[1] + .018, .026]), R([.026, .01, .012]), "@crown", k=.006 * u, kc=.004 * u, bone="head", mirror=True, rot=[0, 0, -8])]
    make("secretary-bird", "a secretary-bird striding through the grass: the eagle of the African savanna that hunts on foot, over a metre tall -- an eagle's hooked head on a crane's frame: the very long legs bare and pinkish below and feathered black above the heel (its trousers), the pale grey body and coverts, the black flight feathers and vent; the bare orange face round the dark eye, the crest of long black-tipped quills drooping behind the head like pens behind a clerk's ear; the long graduated grey tail banded black and tipped white, its two central feathers drawn out far past the rest. Coats: adult, juvenile (the yellow face, browner). (rework/exoticbirds/exotic.py)",
         1.3, c, eye=.022, sink=.72, socket=1.1, lid="@lid",
         bill=dict(len=.056, r=.02, droop=10, curve=10, depth=1.35, prof=.8, wprof=.9, hook=.012, hookR=.6, tipW=.3, lowTip=.8, tip="#1e1c1a", tipAt=.5),
         **M_(BIG, dict(mesh=[7000, 1600], focus={"head": 4}, cell=.0055, tilt=16, trunk=[.19, .095, .09], breast=[.11, .09, .085], bc=[.09, -.01],
         rumpR=[.07, .06, .065], ventR=[.06, .05, .06],
         neck=[[.14, .07, .055], [.2, .2, .04], [.245, .32, .036]], head=hc, hr=hr,
         tail=dict(len=.34, w=.06, n=8, ang=-24, spread=.12, rows=6, lens=[.6, .72, 1.6, 1.6, .72, .6], outline="flight", camber=.05,
                   band={"f0": .5, "f1": .66, "col": "@tband"}),
         fold=dict(S=[.1, .06, .095], T=[-.4, -.01, .06], H=.11, w=.05, pad=PAD(col="@wpad", tipCol="@primTip", len=.6, dx=-.02, out=.026, th=.03,
                   patches=[dict(x=.72, y=.5, rx=.36, ry=.6, col="@prim", paint=True), dict(x=.4, y=.78, rx=.3, ry=.22, col="@sec", paint=True)])),
         tars=.21, tib=.2, legr=.0075, legz=.045, tibK=3.0, thighR=[.075, .09, .05], tibia="@thigh", toes=.07, toeR=.75, talons=.012, clawK=.6, tuck="trail",   # (trail: its long legs straight back past the tail aloft, 2026-12-19 -- 'up' left them hanging)
         spread=dict(span=1.65, armF=.5, asp=2.4, tipC=.6, hsweep=.08, fingered=True, kink=.06), wing=dict(armK=1.3, th=(15, 78), hand=.42, rounded=True, n=NOTRACT),
         walk=dict(deg=30, speed=.7, flex=26), flight=dict(speed=.8, flyTurn={"neck": -60, "head": 55}),   # (2026-12-19: the neck stretched forward aloft -- it rose 46 deg)
         flags={"print": "bird", "shy": 6, "peck": .6},
         coats=[{"name": "secretary-bird"},
                {"name": "secretary-bird, juvenile", "face": "#e8c43a", "lid": "#e8c43a", "back": "#9a948c", "wing": "#948e86", "cov": "#9a948c", "wpad": "#928c84", "head": "#a49e96", "neck": "#a8a29a", "eye": "#7a6a4a"}],
         marks=[P("h", "face", [.016, .004, .03], [.03, .02, .016], "@face", mirror=True, rot=-6, k=.003, kc=.002),
                P("h", "faceL", [.034, -.004, .018], [.016, .014, .014], "@face", mirror=True, k=.003, kc=.002),
                P("b", "ventB", [-.12, -.06, 0], [.1, .05, .08], "@vent", k=.01, kc=.008),
                P("b", "rumpB", [-.16, .04, 0], [.06, .05, .07], "@rump", k=.01, kc=.008)],
         extra=chainx(quills, brow))))

# =====================================================================================================================
# THE KIWI
# =====================================================================================================================
def nowing(B, M, R, u, sh):
    """post(): no wing or tail to see -- the folded wing's feather tracts and its pad taken away (a kiwi's wing is a 3 cm
       stub in its coat), and the tail fan (it has none)"""
    sh[:] = [q for q in sh if not (q.get("type") == "feathers" and q.get("id") in ("prim", "sec", "tert", "cov", "gcov", "pcov", "tail")) and q.get("id") != "wing"]
    return []

@sp
def kiwi():
    # the North Island brown kiwi: a hen-sized, round, FLIGHTLESS night bird of the New Zealand forest floor -- a
    # pear-shaped body with NO visible wings or tail under a coat of shaggy, HAIR-LIKE brown feathers streaked darker;
    # the small head on a short thick neck, tiny eyes, long whiskers at the gape; the VERY LONG, THIN, slightly
    # down-curved ivory BILL with the nostrils at its very tip; short, STOUT, strong legs and big clawed toes
    c = pal("#6a4e34", "#7a5c40", head="#5e4630", wing="#6a4e34", tail="#6a4e34", bill="#d8ccac", billLo="#cabe9e", leg="#8a7e6c",
            neck="#644a32", crown="#5a422c", cheek="#5e4630", throat="#6e5438", thigh="#6e5236", talon="#d6cdb6", whisk="#1e1610", eye="#0c0806", lid="#4a3826")
    hc, hr = [.3, .075], [.056, .05, .05]
    whisk = plumes("whisk", [[hc[0] + .046, hc[1] - .022 + .004 * i, .014 + .002 * i] for i in range(4)], [[1, -.05 + .06 * i, .5 + .12 * i] for i in range(4)],
                   [.06, .07, .065, .05], .0028, "@whisk", "@whisk", n=4, bone="head", up=[0, 1, 0], curve=.04, camber=0, seed=71)
    make("kiwi", "a North Island brown kiwi probing the forest floor: a hen-sized, round, flightless night bird of New Zealand -- the pear-shaped body with no wings or tail to be seen under a shaggy coat of hair-like brown feathers streaked darker; the small head on a short thick neck, the tiny eyes, long whiskers at the gape; the very long, thin, slightly down-curved ivory bill with its nostrils at the very tip; short stout legs and big strong-clawed toes. Coats: brown kiwi, great spotted kiwi (grey, mottled), little spotted kiwi (the smallest, pale grey), tokoeka. (rework/exoticbirds/exotic.py)",
         .5, c, eye=.012, sink=.75, socket=1.05, lid="@lid",
         bill=dict(len=.27, r=.016, droop=17, curve=4, depth=1.0, prof=.55, wprof=.6, wK=.9, upK=.7, loK=.55, tipW=.32, lowTip=.97, tip="#b4a688", tipAt=.88, baseY=.2),
         **M_(BIG, dict(mesh=[6000, 1500], focus={"head": 4}, cell=.0026, tilt=-8, trunk=[.24, .17, .165], breast=[.14, .145, .135], bc=[.09, -.03],
         rumpR=[.15, .15, .15], ventR=[.11, .1, .11],
         neck=[[.17, .05, .1], [.25, .07, .07]], head=hc, hr=hr, neckK=[.04, .03],
         tail=dict(len=.015, w=.02, n=3, ang=-70, spread=.3),
         fold=dict(S=[.06, .04, .12], T=[-.02, .0, .12], H=.05, w=.03, pad=None, lay=False),
         tars=.085, tib=.05, gap=.01, legr=.022, legx=-.01, legz=.075, tibK=1.4, ankK=1.1, toes=.11, toeR=.55, toeDz=(.55, -.5), toeIK=.9, toePads=True,
         thighR=[.1, .11, .075], tibia="@thigh", talons=.03, clawK=.55,
         flightless=True, wing=dict(armK=.3, th=(20, 70), rounded=True, hand=.3),
         walk=dict(deg=24, speed=1.0, flex=26),
         flags={"print": "bird", "shy": 6, "peck": 1.2},
         coat={"gap": .007, "len": .024, "r": .001, "sides": 3, "lean": .96, "vary": .4, "skirt": -.6, "drop": .5, "face": .55, "rise": .2,
               "tip": "#8a6c4a", "base": "#3a2a1a", "dark": .5, "darkTip": "#a8885e", "hold": .5},
         pats={k_: {"coat": True} for k_ in ("trunk", "back", "rump", "breast", "belly", "vent", "thigh", "wing")},
         coats=[{"name": "North Island brown kiwi"},
                {"name": "great spotted kiwi", "scale": 1.1, "back": "#6e6a62", "under": "#7a756c", "head": "#64605a", "neck": "#66625a", "crown": "#5e5a54", "cheek": "#64605a", "throat": "#706b62", "thigh": "#6e6a62", "rump": "#6e6a62", "vent": "#7a756c"},
                {"name": "little spotted kiwi", "scale": .8, "back": "#8e8676", "under": "#9a9282", "head": "#847c6e", "neck": "#887f70", "crown": "#7e766a", "cheek": "#847c6e", "throat": "#948b7c", "thigh": "#8e8676", "rump": "#8e8676", "vent": "#9a9282", "bill": "#e4dcc8", "billLo": "#d8d0bc"},
                {"name": "tokoeka", "scale": 1.05, "back": "#7a5a3c", "under": "#86664a", "head": "#6e5236", "thigh": "#7a5a3c", "rump": "#7a5a3c"}],
         marks=[P("b", "backD", [-.04, .09, 0], [.22, .09, .13], "@back", k=.02, kc=.02)],
         extra=whisk, post=nowing)))

# =====================================================================================================================
# THE GREATER ROADRUNNER
# =====================================================================================================================
@sp
def roadrunner():
    # the greater roadrunner: the running cuckoo of the American deserts -- slim and long-legged, the LONG TAIL often
    # cocked up, streaked brown-black and buff above, the breast buff streaked dark, the belly whitish; the SHAGGY CREST
    # of blue-black feathers flecked buff, the bare patch behind the eye blue fading to red-orange; the long, stout,
    # slightly hooked dark bill; long blue-grey legs and zygodactyl feet (two toes forward, two back -- X-shaped tracks)
    c = pal("#5a4a36", "#e8dcc4", head="#4a3e30", wing="#4e4030", tail="#2e3428", bill="#3a3430", billLo="#6a625a", leg="#7a8aa0",
            crown="#1e2230", neck="#c8b490", throat="#e8dcc4", cheek="#b8a688", cov="#5a4a36", covTip="#d8c8a4", wpad="#54442f",
            primTip="#2a241c", tailTip="#3a4232", tipW="#eceae0", rump="#4a3e30", crest="#1c2030", crestT="#3a3c4a", streak="#2a2018", buff="#d8c49c",
            post="#5a8ac8", postO="#e8602a", eye="#c8a060", vent="#f0ebe0")
    hc, hr = [.21, .135], [.06, .05, .046]
    make("roadrunner", "a greater roadrunner paused on the desert track: the running cuckoo of the American south-west -- slim and long-legged, the long dark tail cocked up and tipped white; streaked brown-black and buff above, the neck and breast buff streaked dark, the belly whitish; the shaggy crest of blue-black feathers flecked buff, the bare patch behind the eye blue fading to orange-red; the long, stout, slightly hooked dark bill; long blue-grey legs and zygodactyl feet, two toes forward and two back. Coats: greater, lesser roadrunner (smaller, less streaked below). (rework/exoticbirds/exotic.py)",
         .56, c, eye=.018, sink=.75, socket=1.08,
         bill=dict(len=.11, r=.021, droop=4, curve=5, depth=1.2, prof=.85, wprof=.95, hook=.003, hookR=.4, tipW=.15, lowTip=.92),
         **M_(MED, dict(mesh=[5200, 1200], focus={"head": 4}, cell=.0028, tilt=10, trunk=[.165, .085, .08], breast=[.1, .085, .08], bc=[.09, -.008],
         rumpR=[.06, .05, .055], ventR=[.05, .045, .05],
         neck=[[.12, .045, .055], [.17, .1, .046]], head=hc, hr=hr,
         tail=dict(len=.47, w=.042, n=8, ang=-34, spread=.09, lens=[.72, .88, 1.0, .88, .72], outline="flight", camber=.06, band={"f0": .9, "f1": 1.0, "col": "@tipW"}),
         fold=dict(S=[.09, .05, .085], T=[-.26, .02, .05], H=.09, w=.045, pad=PAD(col="@wpad", tipCol="@primTip", len=.6,
                   patches=[dict(x=x_, y=y_, rx=.06, ry=.035, col="@covTip", rot=-10, paint=True) for x_, y_ in ((.1, .25), (.22, .3), (.34, .28), (.16, .5), (.3, .52), (.45, .48), (.24, .72), (.4, .7))])),
         tars=.15, tib=.07, gap=.008, legr=.0085, legz=.04, toes=.07, zygo=True, thighR=[.05, .06, .04],
         spread=dict(span=1.2, armF=.38, asp=1.8, tipC=.7, hsweep=.05), wing=dict(armK=1.0, th=(20, 70), rounded=True, n=NOTRACT),
         walk=dict(deg=34, speed=2.4, flex=28), flight=dict(speed=1.0, flyTurn={"tail": 42}), tailBone=True,   # (2026-12-19: the cocked tail trailed straight back aloft, not 40 deg up)
         post=cocked([.165, .085, .08], dict(len=.47, w=.042, ang=-34, spread=.09, lens=[.72, .88, 1.0, .88, .72], band={"f0": .9, "f1": 1.0}), 10),
         flags={"print": "bird", "shy": 5, "peck": .8},
         coats=[{"name": "greater roadrunner"},
                {"name": "lesser roadrunner", "scale": .82, "neck": "#d0c0a0", "under": "#ece4d0", "throat": "#ece4d0"}],
         marks=[P("h", "post", [-.03, .0, .038], [.022, .012, .012], "@post", mirror=True, rot=-8, k=.002, kc=.0015),
                P("h", "postO", [-.052, -.004, .034], [.014, .01, .012], "@postO", mirror=True, rot=-8, k=.002, kc=.0015),
                P("h", "crownD", [-.01, .035, 0], [.05, .02, .04], "@crown", k=.004, kc=.003),
                P("b", "bellyW", [.0, -.07, 0], [.13, .04, .07], "@vent", k=.01, kc=.008)],
         extra=chainx(crest(hc, hr, [.05, .2, .35, .5, .65, .8, .95], [40, 48, 56, 64, 72, 80, 90], [.07, .085, .095, .1, .095, .085, .07], .018, "@crest", "@crestT",
                            curve=-.1, outline="flight", roll=26, id="crest"),
                      streaks("bk", [-.02, .0], [.15, .085, .08], grid_dirs(6, 3, az=(-160, -20), el=(25, 75), jit=.3, seed=3), .028, .006, "@streak", side=False, seed=3),
                      streaks("fl", [-.02, .0], [.15, .085, .08], grid_dirs(5, 2, az=(-150, -40), el=(-5, 20), jit=.3, seed=4), .03, .006, "@streak", seed=4),
                      streaks("br", [.08, .0], [.1, .085, .08], grid_dirs(5, 3, az=(15, 80), el=(-30, 25), jit=.3, seed=5), .007, .02, "@streak", seed=5),
                      streaks("nk", [.13, .07], [.05, .05, .05], grid_dirs(3, 3, az=(20, 110), el=(-20, 40), jit=.3, seed=6), .006, .016, "@streak", seed=6)))))

# =====================================================================================================================
# THE HOATZIN
# =====================================================================================================================
@sp
def hoatzin():
    # the hoatzin: the "stinkbird" of the Amazon's riverside thickets, pheasant-sized and clumsy -- a SMALL HEAD on a
    # long thin neck over a bulky body, the SPIKY RUFOUS CREST of loose stiff feathers standing up, the bare BRIGHT BLUE
    # FACE round the RED EYE with its long lashes; dark bronze-brown above streaked buff, the buff throat and breast, the
    # belly and vent chestnut; the folded wing showing a broad CHESTNUT PANEL (the primaries); the long broad dark tail
    # tipped buff, drooped; the short stout grey bill, short dark legs
    c = pal("#4a3e2c", "#dcc28a", head="#d8c08a", wing="#3e3426", tail="#2e2820", bill="#4a4440", billLo="#5a544e", leg="#3a3836",
            neck="#d0b884", crown="#b06030", throat="#e0cc98", cheek="#d8c08a", vent="#9a4a22", thigh="#9a4a22", rump="#3e3426",
            cov="#4a3e2c", covTip="#d8c290", wpad="#463a2a", chest="#9a4a22", panel="#a84a22", primTip="#2a221a", tailTip="#2a241c", tipB="#d8c290",
            face="#3a7ad8", crest="#b0602e", crestT="#2e2016", streak="#d8c290", eye="#c01e18", lid="#3a7ad8")
    hc, hr = [.235, .3], [.046, .04, .038]
    make("hoatzin", "a hoatzin clambering in the riverside thicket: the Amazon's pheasant-sized leaf-eating \"stinkbird\" -- a small head on a long thin neck over a bulky body; the spiky rufous crest of loose stiff feathers standing up, the bare bright blue face round the red eye; dark bronze-brown above streaked buff, the buff throat and breast, the belly, thighs and vent chestnut; the folded wing with its broad chestnut panel; the long broad dark tail tipped buff, drooped; the short stout grey bill, short dark legs. (rework/exoticbirds/exotic.py)",
         .65, c, eye=.016, sink=.72, socket=1.1, lid="@lid",
         bill=dict(len=.055, r=.022, droop=12, curve=12, depth=1.35, prof=.8, wprof=.9, tipW=.2, lowTip=.88),
         **M_(BIG, dict(mesh=[6000, 1400], focus={"head": 4}, cell=0.0036, tilt=26, trunk=[.2, .12, .115], breast=[.13, .12, .11], bc=[.08, -.015],
         rumpR=[.08, .07, .08],
         neck=[[.13, .08, .055], [.18, .17, .038], [.21, .25, .034]], head=hc, hr=hr, neckK=[.035, .025],
         tail=dict(len=.4, w=.07, n=8, ang=-22, spread=.22, lens=[.85, .95, 1.0, .95, .85], band={"f0": .8, "f1": 1.0, "col": "@tipB"}),
         fold=dict(S=[.1, .07, .11], T=[-.3, .0, .065], H=.13, w=.055, pad=PAD(col="@wpad", tipCol="@primTip", len=.6, h=.62,
                   patches=[dict(x=.56, y=.6, rx=.3, ry=.4, col="@panel", rot=-4, paint=True)] +
                           [dict(x=x_, y=y_, rx=.05, ry=.018, col="@covTip", rot=-6, paint=True) for x_, y_ in ((.06, .18), (.16, .22), (.27, .2), (.1, .36), (.21, .4), (.32, .36), (.4, .26))])),
         tars=.07, tib=.03, legr=.012, toes=.085, legz=.05, thighR=[.07, .08, .055],
         spread=dict(span=1.4, armF=.42, asp=1.8, tipC=.75, hsweep=.05), wing=dict(armK=1.2, th=(18, 70), rounded=True, n=NOTRACT),
         walk=dict(deg=20, speed=.6, flex=20), flight=dict(speed=.8, flyTurn={"neck": -25, "head": 20}),   # (2026-12-19: the neck forward aloft, not raised 42 deg)
         flags={"print": "bird", "shy": 4, "peck": .5},
         coats=[{"name": "hoatzin"}],
         marks=[P("h", "face", [.014, .002, .028], [.03, .021, .018], "@face", mirror=True, k=.002, kc=.0015),
                P("b", "backD", [-.03, .085, 0], [.19, .05, .1], "@back", k=.012, kc=.01),
                P("m", "mantle", [.1, .16, 0], [.05, .04, .06], "@back", k=.012, kc=.012),
                P("b", "bellyC", [-.03, -.095, 0], [.17, .07, .12], "@chest", k=.012, kc=.012),
                P("b", "ventC", [-.14, -.05, 0], [.07, .05, .07], "@vent", k=.01, kc=.008)] +
               [P("b", "bstr%d" % i, [.0 - .05 * (i % 4), .1 - .004 * i, .04 * (1 if i < 4 else -1)], [.04, .004, .02], "@streak", mirror=True, rot=-4, k=.002, kc=.002) for i in range(4)],
         extra=crest(hc, hr, [.05, .2, .35, .5, .65, .8, .95], [4, 14, 24, 34, 46, 58, 70], [.06, .075, .085, .09, .085, .075, .06], .009, "@crest", "@crestT",
                     curve=.05, outline="flight", roll=34, id="crest"))))

# =====================================================================================================================
# THE SCARLET MACAW (perched; parrot.json is the scarlet macaw aloft, from birds/parrot.py)
# =====================================================================================================================
PARROT = {}
@sp
def macaw():
    # the scarlet macaw sitting upright on a branch: a big long-tailed parrot -- SCARLET head, body and shoulders, the
    # folded wing a band of YELLOW coverts tipped GREEN over the deep BLUE flight feathers, the blue rump; the BARE WHITE
    # FACE PATCH round the pale yellow eye; the massive HOOKED bill pale horn above, black below; the very long,
    # pointed, graduated tail red tipped blue hanging below the perch; dark grey zygodactyl feet
    c = pal("#d8201a", "#d4221a", head="#dc2a1e", wing="#2a58c0", tail="#c41e1a", bill="#ece4d4", billLo="#1e1c1c", leg="#4a4a4e",
            crown="#e0301e", cheek="#dc2a1e", throat="#c41e18", neck="#d8261a", cov="#d8201a", wpad="#2a58c0", yel="#f2c41a", grn="#3a9a3a",
            primTip="#1e3a8a", tailTip="#c41e1a", tailB="#2a5ac8", rump="#3a7ad0", vent="#3a7ad0", face="#f4f2ee", eye="#ece8b0", lid="#f4f2ee", talon="#2a2a2c")
    hc, hr = [.135, .19], [.075, .068, .062]
    PARROT["macaw"] = .062 * .85   # (the bill circle's radius in metres)
    nb.bird("macaw", "a scarlet macaw sitting upright on a branch: a big, long-tailed parrot of the rainforest canopy -- the scarlet head, body and shoulders; the folded wing a broad band of yellow coverts tipped green over the deep blue flight feathers, the blue rump; the bare white face patch round the pale yellow eye; the massive hooked bill pale horn above and black below; the very long, pointed, graduated tail red tipped blue, hanging below the perch; dark grey feet, two toes forward and two back. Coats: scarlet, blue-and-yellow, green-winged, military macaw. (rework/exoticbirds/exotic.py)",
         .85, c, eye=.017, sink=.72, socket=1.08, lid="@lid",
         bill=dict(len=.06, r=.03, custom=True),
         **M_(MED, dict(mesh=[6000, 1400], focus={"head": 4}, cell=.0034, tilt=40, trunk=[.13, .075, .075], breast=[.085, .074, .072], bc=[.05, -.01],
         rumpR=[.05, .045, .05], ventR=[.045, .04, .045],
         neck=[[.08, .06, .06], [.11, .12, .058]], head=hc, hr=hr,
         tail=dict(len=.6, w=.04, n=8, ang=-31, spread=.05, outline="flight", lens=[.55, .78, 1.0, .78, .55], camber=.05, band={"f0": .72, "f1": 1.0, "col": "@tailB"}),
         fold=dict(S=[.065, .04, .07], T=[-.25, .0, .05], H=.08, w=.04, pad=dict(out=.02, th=.026, col="@cov", tipCol="@primTip",
                   patches=[dict(x=.8, y=.5, rx=.42, ry=1.0, col="@wpad", paint=True), dict(x=.3, y=.42, rx=.13, ry=.62, col="@yel", rot=-14, paint=True),
                            dict(x=.45, y=.44, rx=.06, ry=.6, col="@grn", rot=-14, paint=True)])),
         tars=.035, tib=.02, gap=.008, legr=.009, toes=.05, zygo=True, thighR=[.04, .045, .032], talons=.01,
         spread=dict(span=1.3, armF=.36, asp=3.0, tipC=.25, hsweep=.45, pinch=.7), wing=dict(armK=1.0, th=(22, 74), pointed=True, n=NOTRACT),
         flags={"print": "bird", "shy": 4, "peck": .6}, flight=dict(speed=1.3), tailBone=True,   # (2026-12-19: the long tail trailing straight back aloft, not tipped up with PITCH)
         coats=[{"name": "scarlet macaw"},
                {"name": "blue-and-yellow macaw", **{k: "#2a6ac8" for k in ("back", "head", "crown", "neck", "cov", "rump", "tail")}, "under": "#f2b82a", "throat": "#141414", "cheek": "#2a8a6a",
                 "crown": "#3aa060", "vent": "#f2b82a", "yel": "#2a6ac8", "grn": "#2a6ac8", "tailTip": "#2a6ac8", "tailB": "#2a5ab0", "wpad": "#2a5ac0"},
                {"name": "green-winged macaw", "back": "#b41a1a", "head": "#c01c1a", "crown": "#c41e1a", "under": "#b41a18", "yel": "#3a9a4a", "grn": "#2a7a4a", "cov": "#b41a1a", "tail": "#a8181a"},
                {"name": "military macaw", **{k: "#5a9a3a" for k in ("back", "head", "crown", "neck", "cov", "under", "cheek", "throat")}, "yel": "#5a9a3a", "grn": "#4a8a3a",
                 "tail": "#a8402a", "tailTip": "#a8402a", "tailB": "#2a6ac8", "rump": "#5aa0d0", "vent": "#5aa0d0", "crownR": "#d82a2a", "bill": "#2a2a2a"}],
         marks=[P("h", "face", [.03, -.006, .04], [.034, .028, .03], "@face", mirror=True, k=.003, kc=.002),
                P("h", "faceL", [.052, -.02, .03], [.02, .022, .022], "@face", mirror=True, k=.003, kc=.002),
                P("b", "blueR", [-.1, .02, 0], [.05, .05, .06], "@rump", k=.012, kc=.01)],
         extra=parrot_bill(hc, hr, .062, "@bill", "@billLo", wz=.8))))

# =====================================================================================================================
# THE RESPLENDENT QUETZAL
# =====================================================================================================================
@sp
def quetzal():
    # the resplendent quetzal, the cock: the sacred bird of the Maya and Aztecs, a trogon of the cloud forest -- shining
    # IRIDESCENT GREEN head, breast, back and wings, the CRIMSON belly and vent; the rounded bristly GREEN CREST over
    # the forehead, the small yellow bill half hidden in it; the long silky green wing coverts draped over the black
    # flight feathers; the tail white below, and over it the ENORMOUS TAIL STREAMERS -- two green upper tail coverts
    # twice the bird's length, hanging and swaying below the perch. The hen (variant): no crest, no streamers, the head
    # and breast grey-brown, the red only on the lower belly, the tail barred black and white
    c = pal("#1e9a4a", "#1e9a4a", head="#22a050", wing="#1a8a44", tail="#1a2a22", bill="#e8c02a", billLo="#d8b02a", leg="#5a5048",
            crown="#26a854", cheek="#1e9a4a", throat="#1e9a4a", neck="#1e9a4a", cov="#1e9a4a", wpad="#1a8a44", blk="#141414",
            primTip="#141414", tailTip="#f2f2ec", rump="#1e9a4a", vent="#d0182a", red="#d0182a", thigh="#1a1a1a", streamer="#1a9248", streamerT="#2ab05a",
            chest="#1e9a4a", eye="#1a1210", lid="#1a1a1a")
    hc, hr = [.11, .2], [.07, .066, .06]
    def plumes_(B, M, R, u):
        out = []
        # (the crest: a rounded bristly comb of short green feathers from the bill's root over the crown -- a ridge, laterally pressed)
        out.append({"when": "male", **ell("crestM", M([hc[0] + .005, hc[1] + hr[1] * .92, 0]), R([.075, .05, .024]), "@crown", k=.01 * u, kc=.006 * u, bone="head",
                                          rot=[0, 0, -12], lumps={"amp": .002, "size": .006})})
        out.append({"when": "male", **ell("crestF", M([hc[0] + .055, hc[1] + hr[1] * .5, 0]), R([.045, .035, .022]), "@crown", k=.01 * u, kc=.006 * u, bone="head", rot=[0, 0, -40])})
        # (the streamers: two long green upper tail coverts from the rump, past the tail and on down, bowed back -- the cock's)
        #  (on the TAIL bone, 2026-12-19: on the body they rose ~40 deg aloft when the flight pitch levelled the tilted body)
        rows = []
        #  (laid back and down from the rump so their tips just reach the ground behind him, bowed: a perched cock's hang
        #   straight down below the branch, but this one stands where the game puts him)
        for j, (z, Ln, ang) in enumerate(((.014, 1.6, -176), (-.014, 1.8, -177))):
            a = B([-.12, .09, z]); d = [math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0]
            rows.append(row(a, [round(a[0] + d[0] * Ln * u, 4), round(a[1] + d[1] * Ln * u, 4), round(a[2] * 1.6, 4)], round(.075 * u, 4)))
        out.append({"when": "male", **fea("streamers", rows, 2, "@streamer", "@streamerT", bone="tail", outline="flight", up=[-.2, 1, 0], camber=.08, curve=-.04, seed=81, vary=.1)})
        return out
    make("quetzal", "a resplendent quetzal cock on a cloud-forest branch: the sacred bird of the Maya and the Aztecs -- shining iridescent green head, breast, back and wings, the crimson belly and vent; the rounded bristly green crest over the forehead and the small yellow bill half hidden in it; the long silky green coverts draped over the black flight feathers; the tail white below, and over it the enormous tail streamers, two green plumes twice the bird's length hanging below the perch. Variant: hen (no crest or streamers, the head and breast grey-brown, the red on the lower belly only, the tail barred black and white). (rework/exoticbirds/exotic.py)",
         .38, c, eye=.019, sink=.75, socket=1.08, lid="@lid",
         bill=dict(len=.055, r=.024, droop=14, curve=10, depth=1.2, prof=.8, wprof=.9, tipW=.2, lowTip=.9, baseY=.05),
         **M_(MED, dict(mesh=[5600, 1300], focus={"head": 4}, cell=.0022, tilt=44, trunk=[.18, .12, .11], breast=[.12, .115, .105], bc=[.06, -.015],
         rumpR=[.07, .06, .07],
         neck=[[.07, .09, .08], [.095, .145, .075]], head=hc, hr=hr,
         tail=dict(len=.42, w=.05, n=6, ang=-28, spread=.1, lens=[.85, .95, 1.0, .95, .85]),
         fold=dict(S=[.08, .06, .1], T=[-.27, .05, .06], H=.11, w=.05, pad=PAD(col="@wpad", tipCol="@primTip", len=.58,
                   patches=[dict(x=.66, y=.62, rx=.3, ry=.38, col="@blk", rot=-6, paint=True)])),
         tars=.04, tib=.02, gap=.008, legr=.01, toes=.05, zygo=True, thighR=[.045, .05, .035],
         spread=dict(span=1.6, armF=.4, asp=2.0, tipC=.6, hsweep=.12), wing=dict(armK=1.0, th=(20, 72), rounded=True, n=NOTRACT),
         flags={"print": "bird", "shy": 6, "peck": .4}, flight=dict(speed=1.1, flyTurn={"tail": 14}),   # (2026-12-19: the tail and the streamers on the
         post=lambda B, M, R, u, sh: [q.update(bone="tail") for q in sh if q.get("id") == "tail" and q.get("type") == "feathers"] and [],   #  TAIL bone, laid level aloft; on the body they rose with the flight pitch)
         params={"male": True},
         variants={"hen": {"params": {"male": False}, "colors": {"head": "#6e6a5a", "crown": "#5e7a4a", "cheek": "#6e6a5a", "throat": "#7a7464", "neck": "#6a6a52", "chest": "#7a7464",
                                                                 "back": "#3a8a4a", "wing": "#3a7a44", "cov": "#3a8a4a", "wpad": "#367a42", "bill": "#3a3a3a", "billLo": "#4a4a4a",
                                                                 "under": "#8a8272", "red": "#8a8272", "tail": "#2a2a2a", "tailTip": "#ecece4"}}},
         coats=[{"name": "resplendent quetzal"}],
         marks=[P("b", "chestG", [.12, .0, 0], [.08, .09, .11], "@chest", k=.012, kc=.01),
                P("b", "bellyR", [-.04, -.085, 0], [.15, .07, .11], "@red", k=.008, kc=.006)],
         extra=plumes_)))

# =====================================================================================================================
# THE HAMMERKOP
# =====================================================================================================================
@sp
def hammerkop():
    # the hammerkop: the small brown wading bird of African waters, alone in its family -- dull UMBER BROWN all over,
    # its HEAD a HAMMER: the long, flat-sided, slightly hooked black bill in front and the thick shaggy CREST of the
    # nape held straight back behind, the two in one line; medium-long black legs, a short faintly barred tail
    c = pal("#6a5240", "#6e5644", head="#6a5040", wing="#644c3a", tail="#5e4838", bill="#1e1c1a", billLo="#2a2624", leg="#2a2826",
            crown="#644a3a", crest="#5e4636", crestT="#4e3a2c", cov="#6a5240", wpad="#624a38", primTip="#3e2e22", tailTip="#4e3a2c", eye="#2a1a10")
    hc, hr = [.235, .245], [.052, .046, .042]
    def hammer(B, M, R, u):
        # (the crest: a thick, laterally pressed wedge from the crown straight back, its top in line with the culmen,
        #  then a fringe of long ragged feathers at its end)
        out = [ell("hammer", M([hc[0] - .085, hc[1] + .022, 0]), R([.085, .036, .026]), "@crest", k=.014 * u, kc=.008 * u, bone="head", rot=[0, 0, 4],
                   lumps={"amp": .003, "size": .01}),
               ell("hammerB", M([hc[0] - .04, hc[1] + .008, 0]), R([.05, .042, .034]), "@crest", k=.016 * u, kc=.008 * u, bone="head")]
        fr = plumes("crestF", [[hc[0] - .15 + .008 * i, hc[1] + .032 - .012 * i, .006] for i in range(4)], [[-1, -.05 - .1 * i, .1] for i in range(4)],
                    [.05, .06, .055, .045], .02, "@crest", "@crestT", n=4, bone="head", up=[0, 0, 1], curve=-.05, camber=.03, seed=91, vary=.25, jitter=.2)
        return out + fr(B, M, R, u)
    make("hammerkop", "a hammerkop standing in the shallows: the small brown wading bird of African waters, alone in its family -- dull umber brown all over; the head a hammer, the long flat-sided slightly hooked black bill in front and the thick shaggy crest of the nape held straight back behind it, the two in one line; medium-long black legs, a short faintly barred tail. (rework/exoticbirds/exotic.py)",
         .56, c, eye=.016, sink=.72, socket=1.08,
         bill=dict(len=.15, r=.028, droop=8, curve=2, depth=1.55, prof=.7, wprof=.75, wK=.45, upK=.75, loK=.6, tipW=.15, hook=.004, hookR=.3, lowTip=.92, baseY=.05),
         **M_(MED, dict(mesh=[5600, 1300], focus={"head": 4}, cell=.0028, tilt=22, trunk=[.19, .11, .1], breast=[.12, .105, .1], bc=[.09, -.01],
         neck=[[.13, .08, .06], [.18, .16, .046], [.21, .22, .042]], head=hc, hr=hr,
         tail=dict(len=.18, w=.06, n=6, ang=-18, spread=.24, bars={"n": 5, "dark": .25}),
         fold=dict(S=[.1, .06, .1], T=[-.3, -.01, .06], H=.11, w=.05, pad=PAD(col="@wpad", tipCol="@primTip", len=.6)),
         tars=.15, tib=.06, legr=.0095, toes=.09, legz=.045, thighR=[.06, .07, .045], tibia="@leg",
         spread=dict(span=1.8, armF=.42, asp=2.0, tipC=.65, hsweep=.08, fingered=True), wing=dict(armK=1.2, th=(18, 72), rounded=True, n=NOTRACT),
         walk=dict(deg=22, speed=.7, flex=22), flight=dict(speed=.9), tuck="trail",   # (2026-12-19: legs trailing back aloft, not folded under the belly)
         flags={"print": "bird", "shy": 5, "peck": .7, "shore": True},
         coats=[{"name": "hammerkop"}],
         extra=hammer)))

def finish_(n):
    if n in PARROT:
        import bills, review
        sp_ = "birds/" + n
        bills.chain(sp_, "upperBill", "lowerBill", every=1, extra_lower=["lowerBill"])
        k = PARROT[n] / (.027 * .32)   # (the cockatiel's profile, scaled by this bill against the cockatiel's: passerines.py's budgie)
        review.parrotbill(sp_, .183 * k, .235 * k, .18 * k, .227 * k, 1.1, 0.9)
    else: finish(n)

if __name__ == "__main__":
    names = sys.argv[1:] or list(SP)
    for n in names:
        SP[n]()
        sys.path.insert(0, CG + "/prehistoric"); import rept
        import fcntl
        with open("/home/martin/store/apps/multiverse/temp/index.lock", "a") as lk:
            fcntl.flock(lk, fcntl.LOCK_EX); rept.index_add(["creatures/birds/" + n], "creatures/birds/")
        os.chdir(CG + "/sharp"); finish_(n)
