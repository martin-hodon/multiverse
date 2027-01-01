# bigbirds.py [names...] -- the larger non-passerine birds that were cheap kin (a gull / goose / pigeon / turkey /
#   pheasant / chicken / ostrich / vulture / raptor / tawny owl / pelican re-coloured), each modelled for itself:
#   seabirds and waterbirds, waders, game birds, the emu, vultures, raptors, owls and the shoebill. Most stand on nb.py's
#   body plan (code/tools/creaturegen/birds; units: the bird's length, bill tip to tail tip) with newbirds.py's helpers as a
#   library -- each with its own build and posture, its own bill (made the engine's two-mandible horns after: bblib.py
#   horn_bill), legs, tail, head features and painted plumage, and coats. The two aerial hunters (harrier, osprey) are
#   drawn aloft on raptor.py's soaring plan with perch legs (perch/perchlegs.py) as the buzzard and the falcon are.
#   Writes assets/creatures/birds/<name>.json whole: re-running reproduces it.
#     python3 code/tools/creaturegen/rework/bigbirds/bigbirds.py [names]      (none: all of them)
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bblib import *
from bblib import _rot

SP = {}
def sp(f): SP[f.__name__.replace("_", "-")] = f; return f

# =====================================================================================================================
# SEABIRDS AND WATERBIRDS
# =====================================================================================================================
@sp
def tern():
    # the common tern: a slim, short-legged sea swallow -- pale grey above, white below, the BLACK CAP from the bill to the
    # nape covering the eye, the slender pointed RED BILL with its BLACK TIP, short red legs; the long pointed wings
    # folded past the tail, the deeply FORKED white tail with its outer streamers
    c = pal("#b8c0c8", "#f2f2f0", head="#f4f4f2", wing="#b4bcc4", tail="#f0f0ee", bill="#d42a24", leg="#d0302a",
            cap="#121214", neck="#f2f2f0", prim="#8a929a", primTip="#4a4e54", secTip="#e8eaec", rump="#eef0f0", eye="#0e0a08", web="#c02a26")
    coats = [{"name": "common tern"},
             {"name": "Arctic tern", "scale": .97, "bill": "#c81e1e", "billLo": "#c81e1e", "under": "#dcdee2", "throat": "#e6e8ea", "prim": "#a8b0b8", "primTip": "#6a7078"},
             {"name": "Sandwich tern", "scale": 1.2, "bill": "#141414", "billLo": "#141414", "leg": "#141414", "web": "#141414", "back": "#c8d0d6", "wing": "#c4ccd2", "cov": "#c4ccd2", "wpad": "#bcc4ca"}]
    make("tern", "a common tern standing on the shore: a slim sea swallow, pale grey above and white below, the black cap from the bill back over the eye to the nape; the slender, pointed red bill tipped black; the long narrow pointed wings folded back past the tail, the deeply forked white tail with its long outer streamers; tiny red legs. Coats: common, Arctic (all-red bill, greyer below), Sandwich (bigger, the black bill). (rework/bigbirds/bigbirds.py)",
         .36, c, coats=coats, eye=.016, sink=.75, socket=1.08, lid="@cap", 
         bill=dict(len=.13, r=.017, droop=4, depth=1.15, prof=1.15, tip="#141414", tipAt=.72, lowTip=.93),
         **M_(MED, dict(mesh=[4200, 1100], focus={"head": 3}, tilt=4, trunk=[.18, .095, .095], breast=[.11, .092, .088], bc=[.1, -.012],
         neck=[[.14, .05, .062], [.2, .1, .052]], head=[.235, .125], hr=[.06, .05, .048],
         tail=dict(len=.2, w=.05, n=6, ang=2, spread=.24, lens=[2.0, 1.15, .7, 1.15, 2.0], outline="flight"),
         fold=dict(S=[.08, .07, .09], T=[-.52, .03, .045], H=.085, w=.045,
                   pad=PAD(col="@wpad", tipCol="@prim", tip=True, len=.42, h=.55, dx=-.07, dy=.55, out=.02, th=.024, patches=[dict(x=.8, y=.5, rx=.25, ry=.6, col="@prim", rot=-3, paint=True)])),
         tars=.045, tib=.01, gap=.008, legr=.0075, toes=.075, web="@web", tibia="@leg", tuck="back",
         spread=dict(span=2.3, armF=.4, asp=4.2, tipC=.14, hsweep=.6, pinch=.8, kink=.15), wing=dict(armK=1.0, th=(30, 84), pointed=True, tert=.36, prim=.05, n=NOTRACT),
         flight=dict(speed=1.9),
         flags={"print": "bird", "shy": 7, "peck": .5, "shore": True},
         marks=[P("h", "cap", [-.012, .022, 0], [.072, .042, .068], "@cap", k=.003, kc=.002),
                P("h", "capN", [-.06, .0, 0], [.04, .04, .05], "@cap", k=.003, kc=.002)])))

@sp
def coot():
    # the Eurasian coot: a rotund, sooty-black rail of the water, small-headed and short-tailed, the WHITE BILL and the
    # white FRONTAL SHIELD running up the forehead, the red eye; strong grey-green legs and very long toes with scalloped
    # LOBES (no webs)
    c = pal("#2a2a2e", "#323236", head="#141416", wing="#2a2a2e", tail="#1c1c1e", bill="#f0eee8", leg="#8e9c5a",
            neck="#1a1a1c", throat="#1e1e20", cheek="#161618", crown="#121214", prim="#222224", primTip="#1a1a1c", secTip="#c8c8c4",
            shield="#f6f4ee", lobe="#7a8a4a", eye="#c8201e")
    def lobes(B, M, R, u, sh):
        out = []
        for t in ("toeM", "toeO", "toeI"):
            s = next((q for q in sh if q.get("id") == t), None)
            if not s: continue
            a, b_ = s["a"], s["b"]
            for j, f in enumerate((.25, .55, .82)):   # (three scalloped lobes along each toe, flat, a little wider than it)
                cc = [round(a[k] + (b_[k] - a[k]) * f, 4) for k in range(3)]; cc[1] = round(cc[1] - .002 * u, 4)
                Lt = math.dist(a, b_); ang = math.degrees(math.atan2(b_[2] - a[2], b_[0] - a[0]))
                out.append(ell("%sLobe%d" % (t, j), cc, [round(Lt * .14, 4), round(.0035 * u, 4), round(s["ra"] * (2.3 - .6 * f), 4)], "@lobe", k=.002 * u, kc=.001 * u,
                               bone="footL", mirror=True, rot=[0, round(-ang, 1), 0]))
        return out
    make("coot", "a Eurasian coot on the bank: a rotund, sooty-black waterbird, the head and neck the blackest, small-headed and short-tailed; the white bill and the white frontal shield running up onto the forehead, the red eye; strong grey-green legs and very long toes each with its scalloped lobes for swimming. (rework/bigbirds/bigbirds.py)",
         .38, c, eye=.02, sink=.7, socket=1.08, 
         bill=dict(len=.075, r=.03, droop=10, depth=1.35, prof=1.3, wK=.6, upK=.8, loK=.6),
         **M_(MED, dict(mesh=[4200, 1100], focus={"head": 3}, tilt=6, trunk=[.21, .13, .12], breast=[.13, .12, .11], bc=[.09, -.02], rumpR=[.08, .075, .08],
         neck=[[.14, .07, .07], [.2, .14, .055]], head=[.24, .18], hr=[.062, .056, .052],
         tail=dict(len=.1, w=.06, n=5, ang=18, spread=.3),
         fold=dict(S=[.1, .06, .11], T=[-.2, .04, .07], H=.11, w=.05, pad=PAD(col="@wpad", tipCol="@primTip", len=.6)),
         tars=.11, tib=.03, legr=.012, toes=.14, toeR=.55, tibia="@leg", tuck="back",
         spread=dict(span=1.9, armF=.42, asp=2.4, tipC=.5, hsweep=.15), wing=dict(armK=1.0, th=(20, 70), rounded=True, n=NOTRACT),
         walk=dict(deg=24, speed=1.0, flex=22), flight=dict(speed=1.4),
         flags={"print": "bird", "shy": 5, "peck": .8, "shore": True},
         coats=[{"name": "Eurasian coot"},
                {"name": "American coot", "back": "#3a3c42", "under": "#42444a", "wing": "#3a3c42", "cov": "#3a3c42", "wpad": "#34363c", "shield": "#7a2a24", "eye": "#c83020"}],
         marks=[("h", "shield", [.054, .03, 0], [.03, .032, .014], "@shield", {"k": .003, "kc": .001, "rot": -60}),
                ("h", "shieldB", [.062, .012, 0], [.02, .02, .016], "@shield", {"k": .003, "kc": .001})],
         extra=lobes)))

@sp
def lapwing():
    # the northern lapwing: a pigeon-sized plover -- the dark green back glossed purple at the shoulder, the black crown
    # with its long WISPY CREST curving up from the back of the head, the white face with a black mark below the eye,
    # the black breast band, white belly, the orange-buff under the tail; the short black bill, dull pink legs; broad
    # rounded wings
    c = pal("#2c4a3a", "#f4f2ee", head="#f0eee8", wing="#2a4636", tail="#f2f0ec", bill="#141414", leg="#c88a7c",
            crown="#121414", neck="#2c4a3a", throat="#121414", cheek="#ecebe4", vent="#dc9450", rump="#f2f0ec",
            prim="#16181a", primTip="#101112", blk="#121414", purple="#4a3a5a", crest="#141616", eye="#1a120c", tband="#141414")
    hc, hr = [.205, .14], [.06, .055, .052]
    make("lapwing", "a northern lapwing on the field: a pigeon-sized plover, the dark green back glossed purple at the shoulder, the black crown with its long wispy crest curving up from the back of the head, the white face with a black smudge below the eye, the black throat and breast band, a white belly and the orange-buff under the tail; the short black bill, the dull pink legs; broad rounded black-tipped wings and the white tail with its broad black band. (rework/bigbirds/bigbirds.py)",
         .3, c, eye=.018, sink=.8, socket=1.08,
         bill=dict(len=.07, r=.017, droop=6, depth=1.1),
         **M_(MED, dict(mesh=[4600, 1100], focus={"head": 3}, tilt=10, trunk=[.19, .11, .105], breast=[.12, .105, .1], bc=[.09, -.01],
         neck=[[.13, .06, .07], [.18, .11, .058]], head=hc, hr=hr,
         tail=dict(len=.2, w=.06, n=5, ang=-4, spread=.24, band={"f0": .6, "f1": 1.0, "col": "@tband"}),
         fold=dict(S=[.1, .05, .1], T=[-.3, .02, .055], H=.1, w=.05, pad=PAD(col="@wpad", tipCol="@prim", len=.62,
                   patches=[dict(x=.15, y=.4, rx=.14, ry=.4, col="@purple", rot=-8, paint=True), dict(x=.84, y=.5, rx=.18, ry=.6, col="@prim", paint=True)])),
         tars=.15, tib=.05, legr=.009, toes=.08, tibia="@leg", tuck="back",
         spread=dict(span=2.4, armF=.42, asp=2.0, tipC=.75, hsweep=.05), wing=dict(armK=1.1, th=(18, 70), rounded=True, n=NOTRACT),
         walk=dict(deg=24, speed=1.2, flex=20), flight=dict(speed=1.3),
         flags={"print": "bird", "shy": 7, "peck": 1.0, "shore": True},
         coats=[{"name": "lapwing"}],
         marks=[P("h", "capB", [-.01, .03, 0], [.065, .03, .058], "@crown", k=.003, kc=.002),
                P("h", "eyeBar", [.0, -.016, .035], [.032, .009, .025], "@blk", mirror=True, rot=-12, k=.002, kc=.002),
                P("h", "throatB", [.03, -.05, 0], [.04, .03, .045], "@blk"),
                P("b", "bib", [.2, .02, 0], [.06, .07, .11], "@blk", k=.006, kc=.004),
                P("m", "nape", [.15, .1, 0], [.03, .04, .06], "@back", bone="neck", k=.008, kc=.01)],
         extra=crest(hc, hr, [.7, .82, .94], [64, 70, 76], [.17, .2, .16], .011, "@crest", "@crest", curve=.18, outline="flight", roll=0, id="crest"))))

@sp
def albatross():
    # the wandering albatross: the biggest of the seabirds, a heavy white body on short legs and big pink webbed feet,
    # the thick neck and large head, the massive PINK BILL of horny plates with its hooked yellowish tip and the tube
    # nostrils along its sides; the immensely long, narrow wings (3 m across) folded in a long dark blade over the short
    # white tail, the upper wing black flecked white
    c = pal("#f4f4f0", "#f6f6f2", head="#f6f6f2", wing="#2c2c30", tail="#f2f2ee", bill="#e8b4a0", leg="#e8c4bc",
            cov="#34343a", covTip="#3a3a40", gcov="#2c2c30", sec="#222226", prim="#1a1a1e", primTip="#141416", rump="#f4f4f0",
            nail="#e8d8a8", tube="#d8a090", brow="#f4f4f0", eye="#1a120c", web="#e0b4ac", fleck="#e8e8e4")
    coats = [{"name": "wandering albatross"},
             {"name": "black-browed albatross", "scale": .75, "back": "#2a2c30", "wing": "#26282c", "cov": "#2a2c30", "covTip": "#2a2c30", "wpad": "#24262a", "fleck": "#2a2c30",
              "bill": "#f0b02a", "billLo": "#f0b02a", "nail": "#e8702a", "tube": "#e0a02a", "brow": "#2a2a2e", "tail": "#3a3c40", "tailTip": "#3a3c40"},
             {"name": "Laysan albatross", "scale": .72, "back": "#3a3836", "wing": "#2e2c2a", "cov": "#34322e", "covTip": "#34322e", "wpad": "#2e2c2a", "fleck": "#34322e",
              "bill": "#e8c0a8", "billLo": "#e8c0a8", "nail": "#6a6a70", "brow": "#8a8a8a", "tail": "#2e2c2a", "tailTip": "#2e2c2a"}]
    make("albatross", "a wandering albatross ashore: the largest seabird -- a heavy white body on short legs and big pink webbed feet, the thick neck and big head; the massive pink bill built of horny plates, the tube nostrils along its sides and the hooked yellowish tip; the immensely long, narrow wings (some 3 m across) folded into a long blackish blade, flecked white on the coverts, reaching far past the short white tail. Coats: wandering, black-browed (smaller, the dark mantle and brow, the orange-yellow bill), Laysan (dark-backed, the grey smudge round the eye). (rework/bigbirds/bigbirds.py)",
         1.15, c, coats=coats, eye=.016, sink=.7, socket=1.08,
         bill=dict(len=.15, r=.036, droop=8, depth=1.55, prof=.6, wprof=.8, hump=.12, hook=.016, hookR=.65, tipW=.4, lowTip=.9, tip="@nail", tipAt=.8),
         **M_(BIG, dict(mesh=[5200, 1300], focus={"head": 3}, tilt=4, trunk=[.23, .13, .13], breast=[.14, .125, .12], bc=[.11, -.02], rumpR=[.08, .07, .08],
         neck=[[.16, .07, .085], [.22, .13, .072]], head=[.27, .165], hr=[.08, .068, .064],
         tail=dict(len=.11, w=.07, n=6, ang=0, spread=.26),
         fold=dict(S=[.08, .07, .12], T=[-.6, .04, .06], H=.12, w=.055,
                   pad=PAD(col="@wpad", tipCol="@prim", tip=True, len=.62, h=.7, dx=.02, dy=.35, out=.04, th=.03, patches=[dict(x=.12, y=.5, rx=.05, ry=.1, col="@fleck", paint=True), dict(x=.22, y=.35, rx=.04, ry=.07, col="@fleck", paint=True)])),
         tars=.07, tib=.02, legr=.016, toes=.14, web="@web", tibia="@leg", legx=-.01, tuck="back",
         spread=dict(span=2.7, armF=.55, asp=5.5, tipC=.15, hsweep=.25, pinch=.9, kink=.05), wing=dict(armK=1.5, th=(28, 80), pointed=True, tert=.4, prim=.05, n=NOTRACT),
         walk=dict(deg=20, speed=.6, flex=18), flight=dict(speed=.6, beat=30),
         flags={"print": "bird", "shy": 3, "peck": .4, "shore": True},
         marks=[P("h", "brow", [.02, .03, .045], [.035, .008, .02], "@brow", mirror=True, rot=-8)])))

@sp
def gannet():
    # the northern gannet: a big white plunge-diver, cigar-shaped, the head and neck washed golden-buff, the long,
    # stout DAGGER of a bill blue-grey with fine black lines and the bare black skin round its base and the pale blue
    # eye; long narrow wings with jet-black primaries, the pointed white tail; short black legs, webbed feet
    c = pal("#f4f4f2", "#f6f6f4", head="#ecd496", wing="#f2f2f0", tail="#f2f2f0", bill="#aab8c4", leg="#2a2c2e",
            crown="#e8cc84", neck="#f2ecd8", cheek="#ecd8a0", throat="#f0e2b8", prim="#141414", primTip="#101010", rump="#f4f4f2",
            skin="#1a1a1c", eye="#c8dce8", ring="#3a5a8a", web="#2a2c2e", line="#3a3e44")
    coats = [{"name": "northern gannet"},
             {"name": "gannet juvenile", **{k: "#4a4642" for k in ("back", "rump", "wing", "cov", "covTip", "gcov", "gcovTip", "sec", "secTip", "tail", "tailTip", "head", "crown", "cheek", "neck", "throat")},
              "under": "#5a5650", "vent": "#5a5650", "thigh": "#5a5650", "wpad": "#46423e", "bill": "#4a4e54", "billLo": "#4a4e54", "eye": "#6a6a6a"}]
    make("gannet", "a northern gannet on the cliff ledge: a big white plunge-diver, cigar-shaped, the head and neck washed golden-buff; the long stout dagger of a bill, blue-grey with fine black lines, the bare black skin round its base and the pale blue eye in a blue ring; long narrow wings tipped jet-black folded over the pointed white tail; short black legs and webbed feet. Coats: adult, juvenile (dark grey-brown). (rework/bigbirds/bigbirds.py)",
         .94, c, coats=coats, eye=.016, sink=.72, socket=1.08, lid="@ring",
         bill=dict(len=.14, r=.028, droop=6, depth=1.1, prof=1.15, wK=.7, upK=.66, loK=.46, lowTip=.95, baseY=.05, dx=-.012),
         **M_(BIG, dict(mesh=[5200, 1300], focus={"head": 3}, tilt=10, trunk=[.23, .115, .115], breast=[.14, .112, .108], bc=[.12, -.015],
         neck=[[.16, .06, .075], [.22, .12, .06]], head=[.265, .155], hr=[.07, .058, .055],
         tail=dict(len=.2, w=.06, n=6, ang=-6, spread=.2, lens=[.7, .85, 1.0, .85, .7], outline="flight"),
         fold=dict(S=[.08, .06, .11], T=[-.46, .03, .06], H=.11, w=.05,
                   pad=PAD(col="@wpad", tipCol="@prim", tip=True, len=.6, h=.65, dx=.02, dy=.38, out=.036, th=.028, patches=[dict(x=.85, y=.5, rx=.25, ry=.7, col="@prim", paint=True)])),
         tars=.06, tib=.02, legr=.014, toes=.11, web="@web", tibia="@leg", tuck="back",
         spread=dict(span=1.95, armF=.45, asp=4.2, tipC=.18, hsweep=.45, pinch=.8, kink=.12), wing=dict(armK=1.2, th=(30, 82), pointed=True, tert=.36, prim=.05, n=NOTRACT),
         walk=dict(deg=20, speed=.8, flex=18), flight=dict(speed=1.1),
         flags={"print": "bird", "shy": 4, "peck": .4, "shore": True},
         marks=[P("h", "lore", [.06, -.002, .03], [.03, .01, .02], "@skin", mirror=True, rot=-8),
                P("h", "billRim", [.068, -.004, 0], [.012, .03, .036], "@skin", k=.002, kc=.002),
                P("h", "chinS", [.07, -.04, 0], [.04, .008, .012], "@skin", rot=-10),
                P("h", "faceB", [.04, -.02, 0], [.05, .03, .06], "@cheek")])))

@sp
def cormorant():
    # the great cormorant: a big black diver standing UPRIGHT on a post -- the long neck in an S, the long slim bill
    # hooked at the tip over the bare yellow throat skin, the WHITE CHEEK and chin patch, the emerald eye; the black body
    # glossed blue, the wing coverts bronze-brown each scaled black at its edge; the long stiff tail propped down; short
    # black legs set far back, big all-webbed feet
    c = pal("#1a1e1e", "#1c2020", head="#16181a", wing="#5a4a34", tail="#121414", bill="#3a3632", leg="#141414",
            neck="#16181a", throat="#efece4", cheek="#efece4", cov="#5a4a34", covTip="#141414", gcov="#4e402e", gcovTip="#121212", sec="#3a3226", prim="#1a1816", primTip="#121212",
            gular="#e8b830", eye="#2a8a4a", web="#141414", wht="#efece4", billLo="#c8a860")
    coats = [{"name": "great cormorant"},
             {"name": "European shag", "scale": .8, "back": "#1a2420", "under": "#1c2622", "head": "#162018", "neck": "#162018", "throat": "#162018", "cheek": "#162018", "wht": "#162018",
              "cov": "#22302a", "covTip": "#101812", "gcov": "#1e2a24", "wpad": "#1e2a24", "wing": "#22302a", "gular": "#f0c830", "billLo": "#3a3632"}]
    make("cormorant", "a great cormorant standing upright on a post: a big black diver, the long neck in an S, the long slim bill hooked at the tip over the bare yellow throat skin, the white cheek and chin, the emerald eye; the black body glossed blue-green, the wing coverts bronze-brown each feather scaled black at its edge; the long stiff tail propped down behind; short black legs set far back and big all-webbed feet. Coats: great cormorant, European shag (smaller, glossy green-black all over). (rework/bigbirds/bigbirds.py)",
         .9, c, coats=coats, eye=.017, sink=.72, socket=1.08,
         bill=dict(len=.13, r=.018, droop=4, depth=1.1, prof=1.0, hook=.016, hookR=.6, tipW=.25, lowTip=.9),
         **M_(BIG, dict(mesh=[5200, 1300], focus={"head": 3}, tilt=42, trunk=[.21, .11, .1], breast=[.13, .11, .1], bc=[.1, -.015], rumpR=[.07, .06, .07],
         neck=[[.11, .14, .055], [.17, .2, .045], [.15, .28, .042], [.18, .33, .04]], head=[.215, .35], hr=[.058, .044, .042],
         tail=dict(len=.24, w=.05, n=7, ang=-40, spread=.14, camber=.2),
         fold=dict(S=[.1, .06, .1], T=[-.27, .02, .06], H=.11, w=.05,
                   pad=PAD(col="@wpad", tipCol="@primTip", len=.56, out=.024, th=.03, tip=False, patches=[dict(x=.75, y=.55, rx=.3, ry=.55, col="@sec", paint=True)])),
         tars=.06, tib=.02, legr=.014, toes=.12, web="@web", tibia="@leg", legx=-.05, tuck="back",
         spread=dict(span=1.6, armF=.45, asp=2.8, tipC=.45, hsweep=.12, fingered=True), wing=dict(armK=1.2, th=(18, 76), rounded=True, n=NOTRACT),
         walk=dict(deg=20, speed=.8, flex=18), flight=dict(speed=1.1, flyTurn={"neck": -19, "neck2": -22, "head": 36}),   # (2026-12-19: -40/35 with PITCH -38 drew the neck kinked and the head low; now straight, slightly drooped)
         flags={"print": "bird", "shy": 6, "peck": .4, "shore": True},
         pats={"wing": {"pat": "rowscales", "frame": {"o": "$body", "u": [-1, 0, 0], "v": [0, 1, 0], "r": .06}}},
         marks=[P("h", "cheekW", [.015, -.02, .03], [.03, .025, .03], "@wht", mirror=True),
                P("h", "chinW", [.02, -.04, 0], [.035, .02, .04], "@wht"),
                P("h", "gularY", [.05, -.024, 0], [.02, .012, .022], "@gular", k=.002, kc=.002)])))

# =====================================================================================================================
# RAILS AND WADERS
# =====================================================================================================================
@sp
def rail():
    # the water rail: a secretive marsh bird, its body narrow from side to side (to slip through reeds), the long,
    # slightly down-curved RED BILL; olive-brown streaked black above, the face and breast slate-grey, the flanks barred
    # black and white, the short cocked tail showing buff-white beneath; long pinkish legs and long toes
    c = pal("#7a6040", "#58606c", head="#7a6040", wing="#6a5436", tail="#5a4630", bill="#c8302a", leg="#c49078",
            crown="#6a5034", neck="#58606c", cheek="#5a6270", throat="#7a808a", vent="#f0e8d8", streak="#1e1812", blk="#1a1a1c", wht="#e8e6e0",
            prim="#5a4630", primTip="#4a3a28", eye="#a8201a")
    def flank_bars(B, M, R, u, sh):
        out = []
        for i in range(6):   # (the black-and-white barring of the flanks: white bars on a black ground, from the leg back)
            out.append(nbwing.paint(sh, "fbar%d" % i, B([-.02 - .035 * i, -.04, 0]), [-.05, -.35, 1], .006 * u, .022 * u, .006 * u, "@wht", bone="body", k=.0006 * u, kc=.0008 * u, mirror=True, side=True, spin=80))
        return out
    make("rail", "a water rail in the reeds: a secretive marsh bird, its body narrow from side to side, the long, slightly down-curved red bill; olive-brown streaked black above, the face and breast slate-grey, the flanks barred black and white, the short cocked tail buff-white beneath; long pinkish legs and long toes. (rework/bigbirds/bigbirds.py)",
         .27, c, eye=.016, sink=.72, socket=1.08,
         bill=dict(len=.15, r=.018, droop=10, curve=10, depth=1.2, prof=1.1, wK=.65, tip="#6a2a22", tipAt=.85),
         **M_(MED, dict(mesh=[4600, 1100], focus={"head": 3}, tilt=4, trunk=[.19, .105, .075], breast=[.12, .1, .07], bc=[.09, -.01], rumpR=[.06, .06, .05],
         neck=[[.13, .06, .055], [.18, .1, .046]], head=[.21, .125], hr=[.055, .046, .04],
         tail=dict(len=.12, w=.04, n=5, ang=30, spread=.3),
         fold=dict(S=[.09, .05, .07], T=[-.2, .03, .045], H=.09, w=.045, pad=PAD(col="@wpad", tipCol="@primTip", len=.58, out=.02, th=.024)),
         tars=.17, tib=.05, legr=.009, toes=.13, toeR=.55, tibia="@leg", legz=.035, tuck="trail",
         spread=dict(span=1.4, armF=.4, asp=2.0, tipC=.6, hsweep=.12), wing=dict(armK=.9, th=(18, 66), rounded=True, n=NOTRACT),
         walk=dict(deg=26, speed=1.2, flex=24), flight=dict(speed=1.2),
         flags={"print": "bird", "shy": 9, "peck": 1.0, "shore": True},
         marks=[P("b", "flankB", [-.06, -.05, .05], [.12, .045, .03], "@blk", mirror=True),
                P("b", "streak1", [-.02, .1, .04], [.09, .008, .012], "@streak", mirror=True, k=.003),
                P("b", "streak2", [-.08, .095, .03], [.08, .007, .012], "@streak", mirror=True, k=.003),
                P("b", "streak3", [.02, .095, .015], [.07, .007, .01], "@streak", mirror=True, k=.003),
                P("h", "crownS", [-.005, .035, 0], [.05, .02, .02], "@crown")],
         extra=flank_bars)))

@sp
def plover():
    # the ringed plover: a small, round, big-headed shore plover -- sandy-brown above, white below, the BLACK MASK from
    # the bill through the eye, the white forehead under a black forecrown band, the white collar and the BLACK BREAST
    # BAND; the short stubby orange bill tipped black, the big dark eye, short orange legs
    c = pal("#a48c6c", "#f6f4f0", head="#a48c6c", wing="#9a8464", tail="#8a7458", bill="#e88a2a", leg="#e8902e",
            crown="#9a8262", neck="#f6f4f0", cheek="#141414", throat="#f6f4f0", blk="#141414", wht="#f6f4f0", gcovTip="#ece6da",
            prim="#3a3228", primTip="#2a241c", tailTip="#2a241c", eye="#0e0a08")
    make("plover", "a ringed plover on the beach: a small, round, big-headed plover -- sandy-brown above and white below; the black mask from the bill through the eye, the white forehead under a black band across the forecrown, the white collar and the black breast band; the short stubby orange bill tipped black, the big dark eye, short orange legs; a white wing bar shows in flight. (rework/bigbirds/bigbirds.py)",
         .19, c, eye=.022, sink=.7, socket=1.08,
         bill=dict(len=.08, r=.022, droop=2, depth=1.05, prof=.9, tip="#141414", tipAt=.5),
         **M_(SMALL, dict(mesh=[5200, 1100], focus={"head": 3}, tilt=8, trunk=[.2, .13, .125], breast=[.13, .125, .12], bc=[.09, -.01],
         neck=[[.12, .07, .085], [.17, .12, .075]], head=[.21, .155], hr=[.078, .07, .068],
         tail=dict(len=.2, w=.06, n=5, ang=-6, spread=.26),
         fold=dict(S=[.1, .06, .12], T=[-.3, .02, .065], H=.11, w=.05, pad=PAD(col="@wpad", tipCol="@prim", len=.6, out=.024, th=.028,
                   patches=[dict(x=.7, y=.75, rx=.3, ry=.12, col="@gcovTip", rot=-4, paint=True)])),
         tars=.15, tib=.04, legr=.011, toes=.1, tibia="@leg", tuck="back",
         spread=dict(span=2.1, armF=.4, asp=3.0, tipC=.25, hsweep=.5, pinch=.7, strips=[{"x": .5, "w": .07, "col": "@wht"}]), wing=dict(armK=1.0, th=(25, 80), pointed=True, n=NOTRACT),
         walk=dict(deg=26, speed=1.6, flex=22), flight=dict(speed=1.8),
         flags={"print": "bird", "shy": 7, "peck": 1.1, "shore": True},
         coats=[{"name": "ringed plover"},
                {"name": "little ringed plover", "scale": .85, "bill": "#1a1a1a", "billLo": "#1a1a1a", "leg": "#c8b04a", "back": "#9a8a70", "wing": "#948468"}],
         marks=[P("h", "mask", [.02, -.005, .045], [.065, .02, .03], "@blk", mirror=True, rot=-6),
                P("h", "foreB", [.035, .05, 0], [.022, .016, .05], "@blk", rot=20),
                P("h", "foreW", [.066, .03, 0], [.018, .015, .03], "@wht"),
                P("h", "browW", [.01, .026, .045], [.03, .008, .02], "@wht", mirror=True, rot=-6),
                P("m", "collarW", [.15, .11, 0], [.035, .03, .09], "@wht", bone="neck", rot=-30),
                P("b", "band", [.19, .035, 0], [.05, .04, .13], "@blk", k=.004, kc=.003),
                P("m", "bandN", [.15, .095, 0], [.03, .025, .09], "@blk", bone="neck", rot=-30)])))

@sp
def woodcock():
    # the Eurasian woodcock: a dumpy, short-legged wader of the woodland floor, the LONG STRAIGHT BILL, the big dark eye
    # set high and far back on the steep head (it sees behind it); cryptic russet-brown mottled black and buff, the hind
    # crown crossed by broad black bars; the short tail tipped silver-grey beneath; short pinkish-grey legs
    c = pal("#9a6a40", "#c8a67a", head="#a8805a", wing="#8a5e3a", tail="#5a3e28", bill="#a8866a", leg="#a8948a",
            crown="#9a7450", cheek="#c8aa82", throat="#e0ccaa", cov="#9a6a40", covTip="#c8a070", gcov="#7a5434", gcovTip="#c8a474",
            prim="#6a4a30", primTip="#4a3220", tailTip="#c8c4bc", blk="#24180e", buff="#d8bc8c", eye="#0e0a08", bar="#3a2a1a")
    make("woodcock", "a Eurasian woodcock on the woodland floor: a dumpy, short-legged wader with the long straight bill, the big dark eye set high and far back on its steep head; cryptic russet-brown mottled black and buff like dead leaves, the hind crown crossed by broad black bars, the fine dark bars below; the short tail silver-tipped beneath; short pinkish-grey legs. (rework/bigbirds/bigbirds.py)",
         .36, c, eye=.024, sink=.7, socket=1.08,
         eyeAt=[.005, .018, .044], eyeFrom=[-.03, .012, 0],
         bill=dict(len=.24, r=.017, droop=10, depth=1.15, prof=.8, wprof=.7, tipW=.2, rnd=.6, tip="#3a2a1e", tipAt=.82, baseY=.15),
         **M_(MED, dict(mesh=[5200, 1200], focus={"head": 3}, tilt=2, trunk=[.2, .12, .12], breast=[.13, .115, .11], bc=[.08, -.015], rumpR=[.08, .075, .08],
         neck=[[.11, .05, .085], [.16, .09, .075]], head=[.19, .115], hr=[.065, .062, .058],
         tail=dict(len=.13, w=.06, n=6, ang=0, spread=.3),
         fold=dict(S=[.09, .06, .11], T=[-.24, .03, .065], H=.11, w=.055, pad=PAD(col="@wpad", tipCol="@primTip", len=.6, out=.024, th=.03,
                   bars=dict(n=5, x0=.5, x1=-.4, w=.006, h=.8, tilt=10, seg=4, col="@blk", paint=True))),
         tars=.065, tib=.015, legr=.011, toes=.09, tibia="@leg", tuck="back",
         spread=dict(span=1.7, armF=.4, asp=2.0, tipC=.6, hsweep=.12), wing=dict(armK=1.0, th=(20, 70), rounded=True, n=NOTRACT),
         walk=dict(deg=22, speed=.9, flex=20), flight=dict(speed=1.4),
         flags={"print": "bird", "shy": 9, "peck": 1.2},
         pats={**{k_: {"pat": "stripes", "frame": {"o": "$body", "u": [0, 0, 1], "v": [0, -1, 0], "r": .02}} for k_ in ("breast", "belly", "vent")},
               **{k_: {"pat": "agouti"} for k_ in ("trunk", "back", "rump")}},
         marks=[P("h", "cbar0", [-.012, .052, 0], [.008, .02, .05], "@blk", rot=10),
                P("h", "cbar1", [-.035, .046, 0], [.008, .02, .05], "@blk", rot=20),
                P("h", "cbar2", [-.055, .03, 0], [.008, .022, .05], "@blk", rot=35),
                P("h", "eyeLine", [.03, .0, .045], [.03, .006, .02], "@blk", mirror=True, rot=-20),
                P("h", "cheekBar", [.0, -.03, .045], [.03, .006, .02], "@bar", mirror=True, rot=-10),
                P("b", "mantleS", [.0, .11, .03], [.15, .01, .015], "@buff", mirror=True, k=.003),
                P("b", "mantleS2", [-.05, .1, .05], [.12, .01, .015], "@buff", mirror=True, k=.003)])))

@sp
def bustard():
    # the great bustard: the heaviest flying bird of Europe, a big long-legged ground bird -- the long thick neck held
    # upright, the grey head with the cock's long white WHISKERS sweeping back from the chin, the chestnut band at the foot
    # of the neck, the back cinnamon closely BARRED black, white below; the folded wing a white panel under the barred
    # coverts; the short rufous tail; three short toes on long strong grey legs; the stout short bill
    c = pal("#b8803e", "#f4f2ec", head="#9ea4aa", wing="#b8803e", tail="#b06a34", bill="#8a8274", leg="#8a8478",
            neck="#a4aab0", crown="#8e949a", cheek="#a8aeb4", throat="#b4b8bc", cov="#b8803e", gcov="#ece8e0", gcovTip="#f2f0ea", sec="#f0ece4",
            prim="#3a3028", primTip="#2a221a", tailTip="#f0ece4", chest="#b0602e", whisk="#f4f2ee", bar="#2a1c12", eye="#3a2414")
    hc, hr = [.24, .445], [.058, .05, .048]
    whisk = plumes("whisker", [[hc[0] + .03, hc[1] - .036, .018 + .004 * i] for i in range(5)], [[-.7, -.45 + .08 * i, .3] for i in range(5)],
                   [.13, .15, .16, .14, .12], [.012, .012, .011, .01, .01], "@whisk", "@whisk", n=7, bone="head", up=[0, 1, 0], curve=-.08, camber=.03, seed=41)
    def gate(B, M, R, u, sh):
        for q in sh:
            if q.get("id") in ("whisker", "chestB", "chestN"): q["when"] = "cock"
        return []
    make("bustard", "a great bustard cock on the steppe: a big, heavy, long-legged ground bird -- the long thick neck held upright, the grey head with the long white whiskers sweeping back from the chin, the chestnut band at the foot of the neck; the back cinnamon closely barred black, white below; the folded wing a broad white panel under the barred coverts; the short rufous tail tipped white; three short toes on long strong grey legs, the stout short bill. Variant: hen (a third smaller, no whiskers or chestnut band). (rework/bigbirds/bigbirds.py)",
         1.0, c, eye=.018, sink=.7, socket=1.08,
         bill=dict(len=.07, r=.022, droop=12, curve=6, depth=1.15, prof=1.0),
         **M_(BIG, dict(mesh=[5600, 1300], focus={"head": 3}, tilt=4, trunk=[.22, .14, .13], breast=[.14, .14, .125], bc=[.11, -.02], rumpR=[.09, .08, .09],
         neck=[[.15, .1, .085], [.2, .22, .07], [.215, .33, .058], [.225, .4, .05]], neckK=[.04, .025], head=hc, hr=hr,
         tail=dict(len=.13, w=.07, n=7, ang=6, spread=.3, bars={"n": 4, "dark": .55}),
         fold=dict(S=[.1, .08, .13], T=[-.22, .04, .08], H=.13, w=.06, pad=PAD(col="@wpad", tipCol="@primTip", len=.58, out=.026, th=.034, tip=False,
                   patches=[dict(x=.5, y=.78, rx=.5, ry=.3, col="@sec", rot=-4, paint=True)],
                   bars=dict(n=6, x0=.55, x1=-.45, w=.005, h=.55, tilt=6, seg=4, col="@bar", paint=True))),
         tars=.2, tib=.08, legr=.016, toes=.075, noHallux=True, toeR=.7, thighR=[.08, .09, .06], tibia="@leg", tuck="trail",
         spread=dict(span=2.3, armF=.5, asp=2.4, tipC=.6, hsweep=.1, fingered=True), wing=dict(armK=1.3, th=(15, 76), rounded=True, hand=.4, n=NOTRACT),
         walk=dict(deg=22, speed=.6, flex=20), flight=dict(speed=.7, flyTurn={"neck": -66, "head": 61}),   # (2026-12-19: -50/45 left the neck raised ~30 deg aloft; a bustard flies it stretched forward)
         flags={"print": "bird", "shy": 9, "peck": .9},
         params={"cock": True},
         variants={"hen": {"scale": .78, "params": {"cock": False}, "colors": {"neck": "#a8a8a4", "head": "#a8a8a4"}}},
         coats=[{"name": "great bustard"}],
         pats={k_: {"pat": "stripes", "frame": {"o": "$body", "u": [1, 0, 0], "v": [0, 1, 0], "r": .03}} for k_ in ("back", "rump")},
         marks=[P("b", "chestB", [.2, .07, 0], [.06, .07, .15], "@chest", k=.006, kc=.006),
                P("m", "chestN", [.19, .16, 0], [.04, .05, .1], "@chest", bone="neck", k=.008, kc=.008),
                P("b", "backBar0", [.0, .13, 0], [.16, .02, .11], "@back")],
         extra=chainx(whisk, gate))))

def fan_display(rr_at, n, L, w, col, tip, when, spread=164, back=-.18, bars=None, cov=None, id="fan", lens=None, eye=None):
    """post(): a tail FANNED upright behind the bird (a displaying capercaillie's, a turkey's): n feathers radiating in the
       plane square to the body from the rump point `rr_at` (body units), `spread` degrees round"""
    def post(B, M, R, u, sh):
        rr = B(rr_at); fan = []
        for i in range(n):
            a = math.radians(-spread / 2 + spread * i / (n - 1)); dvf = nrm([back, math.cos(a), math.sin(a)])
            Lf = L * (lens[i] if lens else (1 - .12 * abs(i - (n - 1) / 2) / ((n - 1) / 2)))
            fan.append(row([rr[0], rr[1], round(math.sin(a) * .02 * u, 4)], [round(rr[0] + dvf[0] * Lf * u, 4), round(rr[1] + dvf[1] * Lf * u, 4), round(dvf[2] * Lf * u, 4)], round(w * u, 4), up=[1, 0, 0]))
        out = [{"when": when, **fea(id, fan, n * 2 + 1, col, tip, outline="round", camber=.08, curve=-.03, seed=63, bone="tail", **({"bars": bars} if bars else {}))}]
        if cov:
            out.append({"when": when, **fea(id + "Cov", [dict(r_, to=[round(r_["at"][k] + (r_["to"][k] - r_["at"][k]) * cov[0], 4) for k in range(3)], w=round(w * .8 * u, 4)) for r_ in fan], n * 2 - 1,
                                             cov[1], cov[2], outline="round", camber=.08, curve=-.02, lift=round(.012 * u, 4), seed=64, bone="tail", layer=True)})
        for q in sh:
            if q.get("id") == "tail" and q.get("type") == "feathers": q["when"] = "rest"
        return out
    return post

@sp
def capercaillie():
    # the western capercaillie cock: a turkey-sized grouse of the pine forest -- slate-black, the BREAST a glossy bottle-
    # green shield, the wings warm brown with a white spot at the shoulder; the shaggy BEARD of throat feathers, the
    # strong hooked ivory bill, the bare scarlet EYEBROW; the long rounded black tail spotted white, FANNED upright when
    # he displays (his usual pose here); the legs feathered grey-brown to the toes
    c = pal("#2e3034", "#26282c", head="#2a2c30", wing="#6a4a2c", tail="#1c1c1e", bill="#ece4cc", leg="#6a645c",
            neck="#3a3e44", throat="#1e1e20", cheek="#2a2c30", crown="#2a2c30", cov="#6a4a2c", covTip="#5a3e26", gcov="#5e4228", gcovTip="#4e3620",
            sec="#4e3a26", prim="#3a3026", primTip="#2a221a", tailTip="#141416", green="#1e4a3a", red="#d82a20", wht="#f2f0ea", belly="#1a1a1c", thigh="#3a3a3c", eye="#3a2414")
    hc, hr = [.235, .3], [.045, .04, .038]
    beard = plumes("beard", [[hc[0] + .01 + .006 * i, hc[1] - .03 - .004 * i, .008 + .006 * i] for i in range(5)], [[.25, -1, .2 + .1 * i] for i in range(5)],
                   [.07, .08, .085, .08, .07], .02, "@throat", "@throat", n=8, bone="head", up=[1, 0, 0], curve=.05, camber=.05, seed=43, outline="round")
    def brow(B, M, R, u):   # (the bare scarlet eyebrow: a fleshy comb over the eye, a raised crescent)
        return [ell("browR", M([hc[0] + .008, hc[1] + .022, .03]), R([.024, .011, .012]), "@red", k=.004 * u, kc=.0015 * u, bone="head", rot=[0, 0, -8], mirror=True)]
    variants = {"rest": {"params": {"display": False, "rest": True}},
                "hen": {"scale": .7, "params": {"display": False, "rest": True, "cock": False},
                        "colors": {"back": "#7a5a3a", "under": "#c49a62", "head": "#8a6a44", "neck": "#a07a4a", "throat": "#c8884a", "cheek": "#8a6a44", "crown": "#7a5a3a",
                                   "green": "#c87a3a", "belly": "#c4a070", "tail": "#7a5432", "tailTip": "#5a3e26", "red": "#a06a44", "thigh": "#b08a5a", "rump": "#7a5a3a", "vent": "#c4a070",
                                   "cov": "#7a5a3a", "covTip": "#a07a4a", "gcov": "#7a5a3a", "wpad": "#6e5034"}}}
    make("capercaillie", "a capercaillie cock displaying in the pine forest: a turkey-sized grouse, slate-black, the breast a glossy bottle-green shield, the wings warm brown with a white spot at the shoulder, the belly black flecked white; the shaggy beard of throat feathers raised, the strong hooked ivory bill, the bare scarlet eyebrow; the long rounded black tail spotted white fanned upright behind him; legs feathered grey-brown to the toes. Variants: rest (the tail lowered), hen (smaller, barred brown and buff, the orange breast). (rework/bigbirds/bigbirds.py)",
         .86, c, eye=.018, sink=.7, socket=1.08,
         bill=dict(len=.055, r=.026, droop=18, curve=10, depth=1.25, prof=.9, hook=.012, hookR=.5, tipW=.3, lowTip=.85),
         **M_(BIG, dict(mesh=[5200, 1300], focus={"head": 3}, tilt=24, trunk=[.22, .13, .125], breast=[.15, .135, .12], bc=[.1, -.02], rumpR=[.09, .08, .09],
         neck=[[.14, .12, .065], [.19, .2, .05], [.215, .26, .045]], head=hc, hr=hr,
         tail=dict(len=.3, w=.07, n=9, ang=-10, spread=.13, roof=20, bars={"n": 5, "dark": .3}),
         fold=dict(S=[.1, .06, .12], T=[-.22, .02, .08], H=.12, w=.055, pad=PAD(col="@wpad", tipCol="@primTip", len=.58, out=.026, th=.034,
                   patches=[dict(x=.06, y=.3, rx=.07, ry=.14, col="@wht", paint=True)])),
         tars=.11, tib=.02, legr=.017, toes=.08, toeR=.6, thighR=[.07, .08, .055], tibia="@thigh", tuck="back",
         spread=dict(span=1.45, armF=.4, asp=2.0, tipC=.62, hsweep=.12), wing=dict(armK=.85, th=(12, 60), rounded=True, tert=.5, hand=.3, n=NOTRACT),
         walk=dict(deg=22, speed=.8, flex=22), flight=dict(speed=1.0, flyTurn={"tail": 90}),   # (aloft the display fan laid back level behind him, 2026-12-19: it flew erect)
         flags={"print": "bird", "shy": 6, "peck": 1.0},
         params={"display": True, "rest": False, "cock": True}, variants=variants,
         coats=[{"name": "capercaillie"}],
         pats={"tarsus": {"lumps": {"amp": .002, "size": .006}}},
         marks=[("b", "greenB", [.15, .02, 0], [.09, .1, .12], "@green", {"k": .02, "kc": .012}),
                P("b", "bellyB", [-.02, -.09, 0], [.16, .05, .1], "@belly", k=.01, kc=.008)],
         extra=chainx(beard, brow, spots("bspot", [-.06, -.05], [.16, .09, .12], grid_dirs(3, 2, az=(10, 70), el=(-70, -35), jit=.3, seed=4), .008, "@wht")),
         post=fan_display([-.2, .07], 9, .34, .085, "@tail", "@tailTip", "display", spread=170, back=-.15, cov=(.45, "@tail", "@tail"))
         )))

def lyre(id, root, L, w, col, tip, up, curve, n=4, splay=(10, 22), drop=8, bars=None, when=None, lens=None, outline="round"):
    """extra(): the outer feathers of a LYRE tail, mirrored: from the rump (body units, tilted) back and out, their vanes
       facing `up`, bent `curve` of their length toward it -- so the pair curls apart into a lyre"""
    def ex(B, M, R, u):
        rows = []
        for i in range(n):
            f = i / max(1, n - 1); a = math.radians(splay[0] + (splay[1] - splay[0]) * f); dr = math.radians(drop)
            d = _rot([-math.cos(a), 0, math.sin(a)], -drop); Ln = L * (lens[i] if lens else 1)
            at = B([root[0], root[1], .01 + .012 * i])
            rows.append(row(at, [round(at[0] + d[0] * Ln * u, 4), round(at[1] + d[1] * Ln * u, 4), round(at[2] + d[2] * Ln * u, 4)], round(w * u, 4), up=up))
        q = fea(id, rows, n, col, tip, outline=outline, mirror=True, camber=.05, curve=curve, seed=71, bone="tail", **({"bars": bars} if bars else {}))
        return [{"when": when, **q} if when else q]
    return ex

@sp
def black_grouse():
    # the black grouse cock: glossy blue-black all over, the scarlet WATTLE above the eye, a white bar across the wing
    # and a white spot at its shoulder, the fluffed WHITE UNDERTAIL coverts, and the LYRE-shaped tail -- its outer
    # feathers curling out and down to each side; short feathered legs
    c = pal("#1a1c2a", "#16182a", head="#181a28", wing="#2a2a30", tail="#121216", bill="#2a2a2a", leg="#5a5450",
            neck="#1c2034", throat="#14161e", cheek="#181a28", crown="#181a28", cov="#24242e", gcov="#24242e", gcovTip="#f2f0ec", sec="#f2f0ec",
            prim="#3a3634", primTip="#2a2826", tailTip="#0e0e10", red="#d82a20", wht="#f6f4f0", thigh="#2a2a30", eye="#2a1a10", gloss="#2a3a6a")
    variants = {"greyhen": {"scale": .8, "params": {"cock": False, "hen": True},
                            "colors": {"back": "#8a6a46", "under": "#a88a62", "head": "#8a6a46", "neck": "#9a7a52", "throat": "#b0946a", "cheek": "#9a7a52", "crown": "#7a5a3a",
                                       "tail": "#6a4a2e", "tailTip": "#4a3420", "red": "#8a6a46", "wht": "#b8a080", "thigh": "#9a7a52", "rump": "#8a6a46", "vent": "#c8b49a",
                                       "cov": "#7a5a3a", "gcov": "#7a5a3a", "wpad": "#74563a", "gloss": "#8a6a46", "sec": "#d8ccb4", "gcovTip": "#d8ccb4"}}}
    def undertail(B, M, R, u):   # (the white undertail coverts fluffed out under the tail: a soft white puff)
        return [ell("undertail", B([-.2, -.05, 0]), R([.08, .06, .07]), "@wht", k=.02 * u, kc=.006 * u, rot=[0, 0, T_[0] + 30], lumps={"amp": .004 * u, "size": .015 * u})]
    def brow(B, M, R, u):
        hc_ = [.23, .25]
        return [ell("browR", M([hc_[0] + .006, hc_[1] + .022, .028]), R([.026, .012, .011]), "@red", k=.004 * u, kc=.0015 * u, bone="head", rot=[0, 0, -8], mirror=True)]
    make("black-grouse", "a black grouse cock at the lek: glossy blue-black all over, the scarlet wattle swelling above the eye, a white bar across the wing and a white spot at its shoulder, the fluffed white undertail coverts, and the lyre-shaped tail -- its outer feathers curling out and down to each side; short feathered legs. Variant: greyhen (smaller, barred brown, the tail only notched). (rework/bigbirds/bigbirds.py)",
         .55, c, eye=.018, sink=.7, socket=1.08,
         bill=dict(len=.05, r=.022, droop=18, curve=8, depth=1.2, prof=.9, hook=.008, hookR=.5, tipW=.3, lowTip=.85),
         **M_(MED, dict(mesh=[5200, 1300], focus={"head": 3}, tilt=16, trunk=[.21, .12, .115], breast=[.14, .125, .11], bc=[.1, -.02], rumpR=[.08, .07, .08],
         neck=[[.14, .1, .065], [.19, .18, .05], [.21, .22, .046]], head=[.23, .25], hr=[.048, .043, .04],
         tail=dict(len=.15, w=.05, n=5, ang=2, spread=.1),
         fold=dict(S=[.1, .06, .11], T=[-.22, .02, .07], H=.11, w=.05, pad=PAD(col="@wpad", tipCol="@primTip", len=.58, out=.024, th=.03,
                   patches=[dict(x=.5, y=.82, rx=.5, ry=.12, col="@sec", rot=-4, paint=True), dict(x=.05, y=.3, rx=.06, ry=.12, col="@wht", paint=True)])),
         tars=.1, tib=.02, legr=.014, toes=.075, toeR=.6, thighR=[.06, .07, .05], tibia="@thigh", tuck="back",
         spread=dict(span=1.45, armF=.4, asp=2.0, tipC=.6, hsweep=.12, strips=[{"x": .6, "w": .07, "col": "@wht"}]), wing=dict(armK=.85, th=(12, 60), rounded=True, tert=.5, hand=.3, n=NOTRACT),
         walk=dict(deg=22, speed=.9, flex=22), flight=dict(speed=1.3),
         flags={"print": "bird", "shy": 7, "peck": 1.0},
         params={"cock": True, "hen": False}, variants=variants,
         coats=[{"name": "black grouse"}],
         pats={"tarsus": {"lumps": {"amp": .002, "size": .006}}},
         marks=[P("m", "glossN", [.19, .16, 0], [.04, .05, .06], "@gloss", bone="neck2", k=.012, kc=.012)],
         extra=chainx(undertail, brow,
                      lyre("lyre", [-.19, .04], .3, .04, "@tail", "@tailTip", [0, -.2, 1], 1.3, n=4, splay=(20, 40), drop=12, when="cock", lens=[1.0, .95, .85, .75])))))

@sp
def partridge():
    # the grey partridge: a plump, round little game bird of the fields -- the ORANGE FACE and throat, the fine grey
    # vermiculated neck and breast, the dark chestnut HORSESHOE on the belly, the grey flanks barred chestnut, the back
    # brown streaked buff; the short rufous tail; small grey bill, grey legs
    c = pal("#8a6e50", "#a8aaa8", head="#b4865a", wing="#8a6e50", tail="#b0603a", bill="#7a7674", leg="#9a9088",
            neck="#a0a4a6", crown="#7a6248", cheek="#dc8a4a", throat="#e09050", cov="#8a6e50", covTip="#d8c4a0", gcov="#7a6044", gcovTip="#d0b890",
            prim="#6a5a46", primTip="#5a4a38", tailTip="#a85a34", horse="#5a2a1a", fbar="#a8582e", streak="#e0cca4", neck2="#a0a4a6", eye="#3a2414", ring="#a0a4a6")
    def flank(B, M, R, u, sh):
        return [nbwing.paint(sh, "fbar%d" % i, B([-.02 - .045 * i, -.03, 0]), [-.1, -.1, 1], .012 * u, .03 * u, .007 * u, "@fbar", bone="body", k=.001 * u, kc=.002 * u, mirror=True, side=True, spin=75) for i in range(4)]
    make("partridge", "a grey partridge in the stubble: a plump, round little game bird -- the orange face and throat, the neck and breast finely vermiculated grey, the dark chestnut horseshoe on the belly, the grey flanks barred chestnut, the back brown streaked buff; the short rufous tail; small grey bill, grey legs. Coats: grey partridge, red-legged partridge (the white throat in its black necklace, the red bill and legs, the flanks barred black, white and chestnut). (rework/bigbirds/bigbirds.py)",
         .3, c, eye=.018, sink=.7, socket=1.08, lid="@ring",
         bill=dict(len=.06, r=.024, droop=20, curve=8, depth=1.2, prof=.9, hook=.006, hookR=.45, tipW=.3, lowTip=.85),
         **M_(MED, dict(mesh=[5200, 1200], focus={"head": 3}, tilt=12, trunk=[.21, .13, .125], breast=[.14, .13, .12], bc=[.09, -.015], rumpR=[.08, .075, .08],
         neck=[[.13, .07, .075], [.18, .12, .062]], head=[.205, .16], hr=[.06, .055, .052],
         tail=dict(len=.13, w=.06, n=6, ang=-12, spread=.3),
         fold=dict(S=[.1, .06, .12], T=[-.22, .03, .075], H=.11, w=.055, pad=PAD(col="@wpad", tipCol="@primTip", len=.6, out=.024, th=.03,
                   bars=dict(n=4, x0=.45, x1=-.3, w=.005, h=.5, tilt=-60, seg=4, col="@streak", paint=True))),
         tars=.1, tib=.02, legr=.011, toes=.08, tibia="@leg", tuck="back",
         spread=dict(span=1.6, armF=.4, asp=1.9, tipC=.62, hsweep=.12), wing=dict(armK=.85, th=(12, 60), rounded=True, tert=.5, hand=.3, n=NOTRACT),
         walk=dict(deg=24, speed=1.2, flex=22), flight=dict(speed=1.6),
         flags={"print": "bird", "shy": 7, "peck": 1.2},
         coats=[{"name": "grey partridge"},
                {"name": "red-legged partridge", "scale": 1.1, "cheek": "#f0ece4", "throat": "#f2eee8", "horse": "#c8a878", "fbar": "#2a2220", "neck": "#8a98a8", "neck2": "#141414",
                 "under": "#c8a878", "back": "#9a7a5a", "wing": "#9a7a5a", "cov": "#9a7a5a", "covTip": "#9a7a5a", "wpad": "#8e7052", "streak": "#9a7a5a",
                 "bill": "#d02a24", "billLo": "#d02a24", "leg": "#d84a3a", "ring": "#d02a24", "crown": "#9a8a7a", "head": "#9a8a7a"}],
         pats={k_: {"pat": "agouti"} for k_ in ("breast", "neckA", "neckB")},
         marks=[P("b", "horse", [.02, -.1, 0], [.06, .035, .07], "@horse", k=.006, kc=.006),
                P("h", "faceO", [.03, -.02, 0], [.045, .04, .06], "@cheek"),
                P("m", "neckRing", [.17, .1, 0], [.02, .018, .07], "@neck2", bone="neck", rot=-35),
                P("b", "streakB0", [-.02, .12, .04], [.1, .01, .012], "@streak", mirror=True, k=.003),
                P("b", "streakB1", [-.08, .115, .025], [.08, .009, .01], "@streak", mirror=True, k=.003)],
         extra=flank)))

@sp
def quail():
    # the common quail: tiny, round and almost tailless, crouching in the corn -- sandy-brown streaked with pale buff
    # shaft streaks, the head striped (a pale crown stripe, a pale stripe over the eye, a dark line through it), the
    # cock's dark "anchor" on the white throat, the buff breast streaked pale; the short bill, pinkish legs
    c = pal("#8a6a44", "#d8b888", head="#7a5a3a", wing="#8a6a44", tail="#6a5034", bill="#5a4a3e", leg="#d8a890",
            crown="#4a3624", cheek="#c8a070", throat="#f0e8d6", cov="#8a6a44", covTip="#d8c094", gcov="#7a5a3a", gcovTip="#d8c094",
            prim="#7a5e40", primTip="#6a5038", streak="#ece0c4", dark="#3a2818", eye="#2a1a10")
    make("quail", "a common quail crouching in the corn: tiny, round and almost tailless -- sandy-brown streaked with long pale buff shaft streaks, the head striped (a pale crown stripe, a pale stripe over the eye, a dark line through it), the cock's dark anchor on the white throat, the buff breast streaked pale; the short bill and pinkish legs. (rework/bigbirds/bigbirds.py)",
         .18, c, eye=.018, sink=.7, socket=1.08,
         bill=dict(len=.055, r=.022, droop=18, curve=6, depth=1.15, prof=.95),
         **M_(SMALL, dict(mesh=[5200, 1100], focus={"head": 3}, tilt=4, trunk=[.21, .14, .135], breast=[.14, .135, .13], bc=[.09, -.015], rumpR=[.09, .085, .09],
         neck=[[.13, .06, .085], [.18, .1, .07]], head=[.21, .135], hr=[.065, .06, .056],
         tail=dict(len=.07, w=.05, n=5, ang=-14, spread=.3),
         fold=dict(S=[.1, .07, .13], T=[-.2, .04, .08], H=.12, w=.055, pad=PAD(col="@wpad", tipCol="@primTip", len=.6, out=.024, th=.03,
                   bars=dict(n=4, x0=.45, x1=-.35, w=.005, h=.6, tilt=-60, seg=4, col="@streak", paint=True))),
         tars=.1, tib=.02, legr=.011, toes=.08, tibia="@leg", tuck="back",
         spread=dict(span=1.85, armF=.4, asp=2.4, tipC=.4, hsweep=.25), wing=dict(armK=.9, th=(18, 70), pointed=True, n=NOTRACT),
         walk=dict(deg=26, speed=1.5, flex=22), flight=dict(speed=1.8),
         flags={"print": "bird", "shy": 8, "peck": 1.3},
         coats=[{"name": "common quail"}, {"name": "common quail hen", "throat": "#e8dcc0", "dark": "#c8a878"}],
         marks=[P("h", "crownS", [-.005, .052, 0], [.06, .012, .009], "@streak", k=.002, kc=.002),
                P("h", "brow", [.005, .028, .042], [.06, .008, .02], "@streak", mirror=True, rot=-6, k=.002, kc=.002),
                P("h", "eyeL", [.0, .006, .046], [.045, .006, .02], "@dark", mirror=True, rot=-4, k=.002, kc=.002),
                P("h", "anchor", [.025, -.05, 0], [.012, .03, .014], "@dark", k=.002, kc=.002),
                P("h", "anchorB", [.0, -.065, .03], [.012, .025, .02], "@dark", mirror=True, rot=40, k=.002, kc=.002)] +
               [P("b", "str%d" % i, [-.02 - .05 * (i % 3), .07 + .03 * (i // 3) - .06 * (i % 2), .06 + .02 * (i // 3)], [.08, .007, .012], "@streak", mirror=True, k=.002, kc=.002) for i in range(6)])))

@sp
def guineafowl():
    # the helmeted guineafowl: a round, hunch-backed African game bird with a small bare head on a thin neck -- the bony
    # brown CASQUE on its crown, the bare BLUE FACE and neck, the RED WATTLES hanging at the gape; the slate-grey plumage
    # all DOTTED WHITE; the short drooping tail; the stout pale bill, grey legs
    c = pal("#3e4048", "#3a3c44", head="#6a96d8", wing="#3e4048", tail="#34363e", bill="#d8c08a", leg="#6e6a6a",
            neck="#4a5878", throat="#7aa0d8", cheek="#6a96d8", crown="#5a86c8", cov="#3e4048", gcov="#3e4048", wpad="#383a42",
            prim="#34363e", primTip="#2a2c32", tailTip="#2a2c32", casque="#b88a4a", casqueT="#d8b070", red="#d02a26", eye="#3a2414", neckB="#3a3c44")
    hc, hr = [.235, .265], [.04, .033, .03]
    def head_bits(B, M, R, u):
        # (the casque: a blunt horn of bone rising up and back from the crown, flattened side to side)
        root = M([hc[0] - .005, hc[1] + .005, 0]); pts = []
        for f, (dx, dy, r_) in enumerate([(0, 0, .016), (-.004, .03, .014), (-.012, .055, .011), (-.022, .072, .007), (-.03, .08, .0)]):
            pts.append([round(root[0] + dx * u, 4), round(root[1] + dy * u, 4), 0.0, round(r_ * u, 4), 1.6])
        casq = {"id": "casque", "type": "horn", "bone": "head", "pts": pts, "color": "@casque", "tip": "@casqueT", "tipAt": .6, "up": [1, 0, 0], "flat": 0, "sides": 12}
        # (the wattles: a red lobe hanging at each corner of the gape)
        wt = [ell("wattle", M([hc[0] + .035, hc[1] - .03, .012]), R([.012, .016, .006]), "@red", k=.003 * u, kc=.0012 * u, bone="head", rot=[0, 0, 20], mirror=True)]
        return [casq] + wt
    make("guineafowl", "a helmeted guineafowl: a round, hunch-backed African game bird with a small bare head on a thin neck -- the bony brown casque on the crown, the bare blue face and neck, the red wattles hanging at the gape; the slate-grey plumage dotted all over with white; the short drooping tail; the stout pale bill and grey legs. (rework/bigbirds/bigbirds.py)",
         .55, c, eye=.016, sink=.7, socket=1.08,
         bill=dict(len=.045, r=.017, droop=24, curve=10, depth=1.3, prof=.9, hook=.006, hookR=.4, tipW=.3, lowTip=.85),
         **M_(MED, dict(mesh=[5600, 1300], focus={"head": 3}, tilt=-6, trunk=[.23, .15, .14], breast=[.14, .14, .13], bc=[.09, -.02], rumpR=[.1, .1, .1], ventR=[.08, .07, .08],
         neck=[[.14, .08, .06], [.19, .17, .034], [.215, .225, .03]], neckK=[.04, .02], head=hc, hr=hr,
         tail=dict(len=.13, w=.06, n=6, ang=-40, spread=.3),
         fold=dict(S=[.1, .08, .14], T=[-.22, .03, .1], H=.14, w=.06, pad=PAD(col="@wpad", tipCol="@primTip", len=.6, out=.026, th=.034)),
         tars=.12, tib=.02, legr=.012, toes=.075, tibia="@leg", tuck="back",
         spread=dict(span=1.4, armF=.4, asp=1.9, tipC=.62, hsweep=.1), wing=dict(armK=.85, th=(12, 60), rounded=True, tert=.5, hand=.3, n=NOTRACT),
         walk=dict(deg=24, speed=1.1, flex=22), flight=dict(speed=1.3, flyTurn={"neck": -45, "head": 40}),   # (2026-12-19: the neck stretched forward aloft, not upright)
         flags={"print": "bird", "shy": 5, "peck": 1.2},
         coats=[{"name": "helmeted guineafowl"},
                {"name": "pearl-grey guineafowl", "back": "#8a8c94", "under": "#868890", "wing": "#8a8c94", "cov": "#8a8c94", "gcov": "#8a8c94", "wpad": "#7e8088", "tail": "#7a7c84", "neckB": "#868890"},
                {"name": "white guineafowl", **{k: "#f0eee8" for k in ("back", "under", "wing", "cov", "gcov", "wpad", "tail", "tailTip", "prim", "primTip", "rump", "vent", "thigh", "neckB")}}],
         pats={k_: {"pat": "palespots", "frame": {"o": "$body", "u": [1, 0, 0], "r": .02}} for k_ in ("trunk", "back", "breast", "belly", "rump", "vent", "wing", "thigh")},
         patScale=.12,
         marks=[("b", "hump", [-.02, .07, 0], [.17, .09, .12], "@back", {"k": .04}),
                ("m", "neckFeath", [.165, .12, 0], [.045, .05, .055], "@neckB", {"k": .015, "kc": .006, "bone": "neck"})],
         extra=head_bits)))

@sp
def lyrebird():
    # the superb lyrebird cock: a pheasant-sized ground bird of the forest floor, plain dark brown above and grey-brown
    # below, the throat rufous, long strong grey legs; the TAIL as long as the bird -- the two broad LYRATE outer feathers
    # banded bronze and silver with notches of light, curving out into the frame of a lyre, the sheaf of sixteen lacy
    # silvery FILAMENTARY plumes between them and the two slim medians
    c = pal("#5e4a38", "#8a7a6a", head="#5e4a38", wing="#5a4634", tail="#c8c0b4", bill="#2a2622", leg="#5a5452",
            throat="#a8643a", cheek="#6a5644", crown="#54402e", cov="#5a4634", gcov="#54402e", prim="#4a3a2c", primTip="#3e3024",
            tailTip="#ece8e0", lyre="#9a6a3a", lyreTip="#141210", med="#5a4a3c", eye="#2a1a10")
    def tail_parts(B, M, R, u):
        out = []
        # (the two medians: slim dark feathers along the middle of the sheaf)
        a = B([-.19, .05, 0]); d = _rot([-1, 0, 0], T_[0] - 14)
        out.append(fea("median", [row(a, [round(a[0] + d[0] * .62 * u, 4), round(a[1] + d[1] * .62 * u, 4), .006 * u], round(.012 * u, 4), up=[0, 1, 0])], 2, "@med", "@med",
                       outline="flight", camber=.03, curve=-.06, mirror=True, seed=77, bone="tail"))
        return out
    make("lyrebird", "a superb lyrebird cock on the forest floor: a pheasant-sized ground bird, plain dark brown above and grey-brown below with a rufous throat, long strong grey legs; the tail as long as the bird -- the two broad lyrate outer feathers banded bronze with notches of light, curving out into the frame of a lyre, between them the sheaf of lacy, silvery filamentary plumes and the two slim dark medians. Variant: hen (no lyre, a plain long tail). (rework/bigbirds/bigbirds.py)",
         .95, c, eye=.016, sink=.7, socket=1.08,
         bill=dict(len=.045, r=.016, droop=12, depth=1.1, prof=1.0),
         **M_(MED, dict(mesh=[5200, 1300], focus={"head": 3}, tilt=14, trunk=[.16, .085, .08], breast=[.1, .085, .078], bc=[.08, -.01], rumpR=[.06, .055, .06],
         neck=[[.11, .07, .05], [.15, .12, .04]], head=[.175, .155], hr=[.042, .037, .035],
         tail=dict(len=.58, w=.022, n=16, ang=-8, spread=.3, outline="flight", camber=.02, lens=[.9, .97, 1.0, .97, .9]),
         fold=dict(S=[.08, .05, .085], T=[-.18, .02, .055], H=.08, w=.04, pad=PAD(col="@wpad", tipCol="@primTip", len=.6, out=.02, th=.026)),
         tars=.17, tib=.05, legr=.01, toes=.1, tibia="@leg", tuck="back",
         spread=dict(span=1.0, armF=.4, asp=1.8, tipC=.65, hsweep=.1), wing=dict(armK=.8, th=(12, 58), rounded=True, tert=.5, hand=.3, n=NOTRACT),
         walk=dict(deg=26, speed=.9, flex=24), flight=dict(speed=.9),
         flags={"print": "bird", "shy": 7, "peck": 1.1},
         params={"cock": True}, variants={"hen": {"scale": .85, "params": {"cock": False}}},
         coats=[{"name": "superb lyrebird"}],
         extra=chainx(tail_parts, lyre("lyre", [-.18, .05], .62, .05, "@lyre", "@lyreTip", [0, .25, 1], -.22, n=2, splay=(9, 13), drop=-12, when="cock",
                                       bars={"n": 14, "dark": .45}, lens=[1.0, .96])))))

@sp
def bird_of_paradise():
    # the greater bird-of-paradise cock: a crow-sized bird of the New Guinea forest -- maroon-brown, the crown and nape
    # golden YELLOW, the face and throat iridescent EMERALD-green; from under each wing a cascade of long, filmy GOLDEN
    # PLUMES pouring back far past the tail, shading to white at their ends; the two central tail feathers drawn out as
    # long bare WIRES; the pale blue-grey bill and legs
    c = pal("#5a2a1c", "#4e2418", head="#e8c83a", wing="#5a2a1c", tail="#4e2418", bill="#9ab0c0", leg="#8a98a8",
            crown="#ecd040", neck="#e0c040", cheek="#1a5a3a", throat="#1e6a44", cov="#5a2a1c", gcov="#52261a", prim="#3e1e14", primTip="#341a10",
            plume="#f0b830", plumeTip="#f6ecd0", wire="#2a1a14", eye="#d8c040")
    def plumes_(B, M, R, u):
        rows = []
        for i in range(7):   # (from the flank under the wing, back and down in a cascade, the lowest the shortest)
            at = B([.02 - .02 * i, -.02 - .012 * i, .07]); d = nrm(_rot([-1, -.25 - .07 * i, .2 + .05 * i], T_[0] - 10)); Ln = (.62 - .04 * abs(i - 2)) * u
            rows.append(row(at, [round(at[0] + d[0] * Ln, 4), round(at[1] + d[1] * Ln, 4), round(at[2] + d[2] * Ln, 4)], round(.05 * u, 4)))
        f = fea("plumes", rows, 14, "@plume", "@plumeTip", outline="flight", mirror=True, camber=.06, curve=-.12, vary=.25, jitter=.2, seed=81, when="cock")
        a = B([-.17, .03, 0]); d = _rot([-1, -.1, 0], T_[0] - 10)
        w = fea("wire", [row(a, [round(a[0] + d[0] * .7 * u, 4), round(a[1] + d[1] * .7 * u - .08 * u, 4), .02 * u], round(.006 * u, 4), up=[0, 1, 0])], 1, "@wire", "@wire",
                outline="flight", camber=0, curve=-.25, mirror=True, seed=83, bone="tail", when="cock")
        return [f, w]
    make("bird-of-paradise", "a greater bird-of-paradise cock in the forest canopy: a crow-sized bird, maroon-brown, the crown and nape golden yellow, the face and throat iridescent emerald green; from under each wing a cascade of long, filmy golden plumes pouring back far past the tail and paling to white at their ends; the two central tail feathers drawn out as long bare wires; the pale blue-grey bill and legs. Variant: hen (plain maroon-brown, no plumes). (rework/bigbirds/bigbirds.py)",
         .43, c, eye=.017, sink=.7, socket=1.08,
         bill=dict(len=.1, r=.022, droop=8, curve=6, depth=1.15, prof=1.0),
         **M_(MED, dict(mesh=[5200, 1200], focus={"head": 3}, tilt=20, trunk=[.19, .1, .095], breast=[.12, .1, .094], bc=[.085, -.01],
         neck=[[.12, .06, .07], [.17, .11, .06]], head=[.2, .145], hr=[.065, .056, .054],
         tail=dict(len=.3, w=.06, n=6, ang=-10, spread=.2),
         fold=dict(S=[.1, .05, .095], T=[-.24, .01, .055], H=.1, w=.05, pad=PAD(col="@wpad", tipCol="@primTip", len=.6, out=.022, th=.028)),
         tars=.12, tib=.03, legr=.011, toes=.085, tibia="@leg", tuck="up",
         spread=dict(span=1.5, armF=.4, asp=2.0, tipC=.6, hsweep=.12), wing=dict(armK=.95, th=(18, 66), rounded=True, n=NOTRACT),
         walk=dict(deg=22, speed=1.0, flex=20), flight=dict(speed=1.2),
         flags={"print": "bird", "shy": 6, "peck": .9},
         params={"cock": True}, variants={"hen": {"scale": .9, "params": {"cock": False}, "colors": {"head": "#5a2a1c", "crown": "#5a2a1c", "neck": "#5a2a1c", "cheek": "#4e2418", "throat": "#4e2418"}}},
         coats=[{"name": "greater bird-of-paradise"},
                {"name": "raggiana bird-of-paradise", "plume": "#d8402a", "plumeTip": "#e88a6a", "neck": "#e8c83a", "crown": "#e8c83a"}],
         marks=[P("h", "face", [.04, -.01, 0], [.05, .045, .06], "@cheek", k=.006, kc=.006),
                P("m", "nape", [.15, .1, 0], [.04, .04, .06], "@neck", bone="neck2", k=.01, kc=.01)],
         extra=plumes_)))

@sp
def emu():
    # the emu: the tall flightless bird of the Australian plains -- a great rounded body under a SHAGGY coat of hair-like,
    # drooping grey-brown double feathers parted along the back; the long neck, its upper half sparsely feathered over
    # bare BLUE-GREY skin, the dark-feathered head and short flat bill; the wings mere stubs hidden in the coat; long,
    # thick scaly grey legs, THREE forward toes
    c = pal("#5e4c3a", "#5a4a3a", head="#2a2622", wing="#5e4c3a", tail="#5e4c3a", bill="#2a2622", leg="#55524c",
            neck="#5a6a80", throat="#6a7c94", cheek="#4a5468", crown="#1e1c1a", thigh="#5a4a3a", talon="#2a2826", eye="#8a5a2a", neckF="#4a3e32")
    def nowing(B, M, R, u, sh):
        sh[:] = [q for q in sh if not (q.get("type") == "feathers" and q.get("id") in ("prim", "sec", "tert", "cov", "gcov", "pcov"))]
        return []
    make("emu", "an emu on the plains: the tall flightless bird of Australia -- a great rounded body under a shaggy coat of hair-like, drooping grey-brown feathers; the long neck, its upper half sparsely feathered over bare blue-grey skin, the dark-feathered head with its brown eye and short flat bill; the wings mere stubs hidden in the coat; long, thick scaly grey legs and three forward toes. (rework/bigbirds/bigbirds.py)",
         1.6, c, eye=.034, sink=.55, socket=1.1, lid="#2a2622",
         bill=dict(len=.06, r=.02, droop=8, depth=.75, prof=.6, wK=1.1, rnd=.5),
         **M_(BIG, dict(mesh=[8000, 2400], focus={"head": 6, "tarsL": 3, "tarsR": 3}, tilt=10, trunk=[.3, .17, .16], breast=[.15, .16, .14], bc=[.12, -.03],
         neck=[[.15, .1, .06], [.2, .21, .04], [.225, .34, .03], [.24, .47, .026]], head=[.255, .5], hr=[.045, .036, .034],
         tail=dict(len=.06, w=.03, n=3, ang=-30, spread=.3),
         fold=dict(S=[.12, .07, .13], T=[-.12, -.02, .1], H=.1, w=.05, pad=None, lay=False),
         tars=.25, tib=.13, legr=.035, legz=.09, tibK=1.3, ankK=1.15, heel=.04, footFwd=.015, tibBare=.4, toes=.14, toeR=.55, toeDz=(.6, -.45), toeIK=.85, toePads=True, noHallux=True,
         thighR=[.12, .14, .09], tibia="@thigh", talons=.03, clawK=.5,
         rumpR=[.12, .11, .12], ventR=[.09, .08, .09],
         flightless=True, wing=dict(armK=.5, th=(20, 70), rounded=True, hand=.3),
         walk=dict(deg=26, speed=.8, flex=24),
         flags={"print": "bird", "shy": 4, "peck": .5},
         coat={"gap": .03, "len": .16, "r": .005, "sides": 3, "lean": .95, "vary": .35, "skirt": -.7, "drop": .6, "face": .55, "rise": .25,
               "tip": "#8a7458", "base": "#3a2e22", "dark": .45, "darkTip": "#a08a6a", "hold": .5},
         pats={k_: {"coat": True} for k_ in ("trunk", "back", "rump", "breast", "belly", "vent", "thigh", "ruff")},
         coats=[{"name": "emu"}],
         marks=[("m", "ruff", [.17, .17, 0], [.075, .09, .085], "@neckF", {"k": .03, "kc": .02, "bone": "neck"}),
                ("b", "rumpD", [-.2, -.05, 0], [.17, .13, .14], "@back", {"k": .05}),
                P("m", "neckLo", [.2, .26, 0], [.04, .08, .05], "@neckF", bone="neck2", k=.02, kc=.03),
                P("h", "crownD", [-.01, .01, 0], [.05, .04, .045], "@crown", k=.008, kc=.008)],
         post=nowing)))

# =====================================================================================================================
# VULTURES AND THE CARACARA
# =====================================================================================================================
def vbill_tip(col):
    return dict(tip=col)

@sp
def condor():
    # the Andean condor: the biggest bird of prey, over 3 m across -- black, the fluffy WHITE RUFF round the foot of the
    # neck, the folded wing's great WHITE PANEL (the secondaries and greater coverts); the bare head and neck dusky red-
    # grey, the cock's fleshy dark COMB on the forehead and wattle at the throat; the heavy hooked bill dark at the base
    # and ivory at the tip; strong grey legs
    c = pal("#1c1c1e", "#1a1a1c", head="#7a4e46", wing="#1c1c1e", tail="#141416", bill="#3a3634", leg="#7a7a78",
            neck="#8a5a50", throat="#9a6458", cheek="#7a4e46", crown="#5a3a36", cov="#1c1c1e", gcov="#ece8e0", gcovTip="#f0ece4", sec="#ece8e0", secTip="#e0dcd4",
            prim="#141416", primTip="#101012", ruff="#f4f2ec", comb="#4a2e2c", tipC="#ece4d0", eye="#6a3a1a", lid="#5a3a36")
    hc, hr = [.33, .135], [.045, .036, .034]
    def head_bits(B, M, R, u):
        # (the cock's comb: a fleshy dark blade along the forehead and crown, and the wattle under the throat)
        comb = [ell("comb%d" % i, M([hc[0] + .035 - .022 * i, hc[1] + hr[1] * .85 + .006 - .002 * i, 0]), R([.022, .014 - .002 * i, .005]), "@comb", k=.006 * u, kc=.002 * u, bone="head", rot=[0, 0, -10 - 8 * i]) for i in range(3)]
        wat = [ell("wattleT", M([hc[0] + .01, hc[1] - hr[1] * 1.05, 0]), R([.018, .014, .012]), "@comb", k=.006 * u, kc=.002 * u, bone="head")]
        return [{"when": "cock", **q} for q in comb + wat]
    make("condor", "an Andean condor standing on a crag: the biggest bird of prey, over three metres across -- black, the fluffy white ruff round the foot of the neck, the folded wing's great white panel of secondaries and greater coverts; the bare head and neck dusky red-grey, the cock's fleshy dark comb on the forehead and the wattle at the throat; the heavy hooked bill dark at the base and ivory at the tip; strong grey legs. Variant: hen (no comb, the red eye). (rework/bigbirds/bigbirds.py)",
         1.2, c, eye=.014, sink=.7, socket=1.08, lid="@lid",
         bill=dict(len=.075, r=.024, droop=6, curve=6, depth=1.4, prof=.7, wprof=.85, hook=.016, hookR=.6, tipW=.3, lowTip=.8, tip="@tipC", tipAt=.55),
         **M_(BIG, dict(mesh=[7000, 1500], focus={"head": 3}, cell=.006, tilt=28, trunk=[.25, .13, .13], breast=[.13, .12, .118], bc=[.11, -.015],
         neck=[[.14, .1, .06], [.2, .17, .032], [.26, .185, .026], [.3, .155, .024]], head=hc, hr=hr,
         tail=dict(len=.16, w=.08, n=6, ang=-12, spread=.3),
         fold=dict(S=[.12, .09, .15], T=[-.4, .0, .07], H=.17, w=.075, pad=PAD(col="@wpad", tipCol="@primTip", len=.52, dx=-.04, out=.026, th=.036,
                   patches=[dict(x=.5, y=.62, rx=.5, ry=.2, col="@sec", rot=-4, paint=True), dict(x=.25, y=.4, rx=.22, ry=.14, col="@sec", rot=-4, paint=True)])),
         tars=.11, legr=.02, toes=.09, legz=.065, tuck="back", thighR=[.085, .1, .06],
         spread=dict(span=2.6, armF=.55, asp=2.5, tipC=.72, hsweep=.04, fingered=True, kink=.06), wing=dict(armK=1.4, th=(15, 80), hand=.42, rounded=True, n=NOTRACT),
         walk=dict(deg=20, speed=.5, flex=20), flight=dict(speed=.4, flyTurn={"neck": 15, "head": 5}),   # (2026-12-19: the head raised from its droop aloft)
         flags={"print": "bird", "shy": 9, "peck": .6},
         params={"cock": True}, variants={"hen": {"scale": .9, "params": {"cock": False}, "colors": {"eye": "#a82a20"}}},
         coats=[{"name": "Andean condor"}],
         marks=[("m", "ruff", [.16, .135, 0], [.07, .06, .12], "@ruff", {"k": .014, "kc": .006, "bone": "neck", "lumps": {"amp": .011, "size": .02}}),
                ("m", "ruffB", [.13, .11, 0], [.06, .05, .108], "@ruff", {"k": .012, "kc": .006, "lumps": {"amp": .007, "size": .022}})],
         extra=head_bits)))

@sp
def bearded_vulture():
    # the bearded vulture (lammergeier): a huge, long-winged and LONG-TAILED vulture of the high mountains -- NOT bald:
    # the head feathered creamy white, the BLACK MASK through the eye ending in the bristly black BEARD under the chin,
    # the pale eye ringed scarlet; neck, breast and belly rusty orange (stained with iron-rich mud), the back and wings
    # slate-grey streaked pale, the long wedge-shaped (diamond) tail slate; the legs feathered rusty to the toes
    c = pal("#3e424a", "#d88a4a", head="#ecdcc0", wing="#3a3e46", tail="#3a3e46", bill="#8a8278", leg="#6a6460",
            neck="#e8c290", crown="#f0e4cc", cheek="#ecdcc0", throat="#ecd2a8", neckLo="#dc9656", cov="#3e424a", covTip="#8a8e94", gcov="#3a3e46", gcovTip="#5a5e64",
            prim="#2a2c32", primTip="#222428", tailTip="#2e3238", blk="#141414", streak="#5c6068", thigh="#d08048", eye="#f0e8c0", lid="#d02020")
    hc, hr = [.27, .19], [.052, .044, .041]
    beard = plumes("beard", [[hc[0] + .04 - .006 * i, hc[1] - .028 - .002 * i, .003 + .006 * i] for i in range(5)], [[.55, -1, .08 + .08 * i] for i in range(5)],
                   [.085, .095, .09, .08, .07], .007, "@blk", "@blk", n=7, bone="head", up=[0, 0, 1], curve=-.12, camber=.02, seed=45, vary=.2, jitter=.2)
    make("bearded-vulture", "a bearded vulture (lammergeier) on a mountain ledge: a huge, long-winged and long-tailed vulture -- not bald: the head feathered creamy white, the black mask through the eye ending in the bristly black beard under the chin, the pale eye ringed scarlet; neck, breast and belly rusty orange, the back and wings slate-grey streaked pale, the long wedge-shaped tail slate; the legs feathered rusty to the grey toes. (rework/bigbirds/bigbirds.py)",
         1.1, c, eye=.016, sink=.72, socket=1.08, lid="@lid",
         bill=dict(len=.085, r=.02, droop=4, curve=4, depth=1.25, prof=.85, hook=.01, hookR=.7, tipW=.3, lowTip=.85),
         **M_(BIG, dict(mesh=[7000, 1500], focus={"head": 3}, cell=.006, tilt=30, trunk=[.2, .09, .088], breast=[.11, .092, .088], bc=[.09, -.012],
         rumpR=[.07, .06, .065], ventR=[.06, .05, .06],
         neck=[[.12, .09, .062], [.18, .15, .052], [.24, .18, .048]], head=hc, hr=hr,
         tail=dict(len=.46, w=.06, n=9, ang=-6, spread=.16, lens=[.68, .82, .94, 1.0, .94, .82, .68], outline="flight", camber=.04),
         fold=dict(S=[.09, .07, .1], T=[-.52, .0, .06], H=.12, w=.055, pad=PAD(col="@wpad", tipCol="@primTip", len=.62, h=.5, dx=-.02, dy=.4, out=.03, th=.03,
                   patches=[dict(x=.3, y=.4, rx=.25, ry=.3, col="@cov", paint=True)],
                   bars=dict(n=5, x0=.5, x1=-.35, w=.004, h=.6, tilt=-70, seg=4, col="@streak", paint=True))),
         tars=.1, legr=.018, toes=.08, legz=.06, tuck="back", thighR=[.08, .09, .055], tibia="@thigh", talons=.02, clawK=.5,
         spread=dict(span=2.5, armF=.48, asp=3.2, tipC=.45, hsweep=.25, fingered=True, kink=.06), wing=dict(armK=1.3, th=(18, 80), hand=.42, pointed=True, n=NOTRACT),
         walk=dict(deg=20, speed=.55, flex=20), flight=dict(speed=.5),
         flags={"print": "bird", "shy": 9, "peck": .5},
         coats=[{"name": "bearded vulture"}, {"name": "bearded vulture, pale", "under": "#f0e4d0", "neck": "#f0e6d4", "throat": "#f0e4d0", "thigh": "#ece0cc"}],
         pats={"tarsus": {"lumps": {"amp": .003, "size": .008}}},
         marks=[P("m", "neckBlend", [.13, .08, 0], [.07, .07, .1], "@neckLo", bone="neck", k=.03, kc=.04),
                P("b", "breastBlend", [.14, .0, 0], [.08, .08, .1], "@under", k=.03, kc=.04),
                P("h", "mask", [.02, .008, .04], [.04, .01, .03], "@blk", mirror=True, rot=-12, k=.003, kc=.003),
                P("h", "lore", [.045, -.006, .025], [.02, .012, .02], "@blk", mirror=True, k=.003, kc=.003)],
         extra=beard)))

@sp
def egyptian_vulture():
    # the Egyptian vulture: a small, slim, dirty-white vulture -- the bare YELLOW FACE, the long THIN BILL yellow at the
    # base and black at the hook, the shaggy lanceolate hackles round the nape; the folded wing white over its BLACK
    # flight feathers, the wedge-shaped white tail; pinkish-yellow legs
    c = pal("#ece4d4", "#efe8da", head="#f0c22a", wing="#ece4d4", tail="#ece6da", bill="#f0c22a", leg="#e8c4a0",
            neck="#ece4d4", crown="#e8dcc4", cheek="#f0c22a", throat="#f0c22a", cov="#ece4d4", gcov="#e8e0d0", sec="#1a1a1a", secTip="#141414",
            prim="#141414", primTip="#101010", hackle="#f2ece0", tipB="#1a1a1a", eye="#a8641a", lid="#e8b020")
    hc, hr = [.29, .19], [.045, .036, .034]
    hackles = plumes("hackle", [[hc[0] - .035 + .004 * (i % 3), hc[1] + .015 - .02 * i, .014 + .003 * i] for i in range(6)], [[-.9, -.35 - .08 * i, .2] for i in range(6)],
                     [.055, .062, .066, .064, .058, .05], .014, "@hackle", "@hackle", n=9, bone="head", up=[0, .3, 1], curve=.06, camber=.04, seed=47, vary=.25, jitter=.25)
    make("egyptian-vulture", "an Egyptian vulture: a small, slim, dirty-white vulture -- the bare yellow face, the long thin bill yellow at the base and black at the hook, the shaggy lanceolate hackles round the nape; the folded wing white over its black flight feathers, the wedge-shaped white tail; pinkish-yellow legs. Coat: juvenile (dark brown, the face grey). (rework/bigbirds/bigbirds.py)",
         .62, c, eye=.016, sink=.72, socket=1.08, lid="@lid",
         bill=dict(len=.1, r=.016, droop=4, curve=3, depth=1.25, prof=.8, hook=.014, hookR=.55, tipW=.25, lowTip=.82, tip="@tipB", tipAt=.68),
         **M_(BIG, dict(mesh=[6000, 1400], focus={"head": 3}, tilt=22, trunk=[.21, .11, .11], breast=[.12, .11, .105], bc=[.1, -.015],
         neck=[[.14, .09, .06], [.2, .15, .048], [.26, .18, .042]], head=hc, hr=hr,
         tail=dict(len=.25, w=.07, n=7, ang=-10, spread=.18, lens=[.75, .9, 1.0, .9, .75], outline="flight"),
         fold=dict(S=[.1, .07, .11], T=[-.4, .01, .06], H=.13, w=.06, pad=PAD(col="@wpad", tipCol="@primTip", len=.52, dx=-.04, out=.024, th=.032,
                   patches=[dict(x=.72, y=.6, rx=.38, ry=.5, col="@sec", rot=-6, paint=True)])),
         tars=.1, legr=.014, toes=.08, legz=.055, tuck="back", thighR=[.075, .085, .05],
         spread=dict(span=2.6, armF=.5, asp=3.0, tipC=.55, hsweep=.15, fingered=True, kink=.06), wing=dict(armK=1.3, th=(15, 80), hand=.42, rounded=True, n=NOTRACT),
         walk=dict(deg=20, speed=.7, flex=20), flight=dict(speed=.6),
         flags={"print": "bird", "shy": 8, "peck": .7},
         coats=[{"name": "Egyptian vulture"},
                {"name": "Egyptian vulture juvenile", **{k: "#4a3a2c" for k in ("back", "under", "wing", "tail", "tailTip", "neck", "crown", "cov", "gcov", "rump", "vent", "thigh", "wpad", "hackle")},
                 "head": "#8a8a8a", "cheek": "#8a8a8a", "throat": "#8a8a8a", "bill": "#8a8a8a", "billLo": "#8a8a8a", "lid": "#6a6a6a"}],
         marks=[P("h", "face", [.03, -.006, 0], [.04, .035, .045], "@cheek", k=.004, kc=.004)],
         extra=hackles)))

@sp
def caracara():
    # the crested caracara: a long-legged falcon that walks the ground -- the BLACK CAP raised into a short shaggy crest
    # at the back, the bare ORANGE-RED FACE, the deep hooked bill pale blue-white; the white cheeks, throat and neck, the
    # breast barred black and white, the black belly, back and wings; the white tail with its broad black band; the long
    # YELLOW LEGS
    c = pal("#22201e", "#1e1c1a", head="#f2ece0", wing="#24221e", tail="#f2ece0", bill="#c8d4dc", leg="#f0c030",
            neck="#f2ece0", crown="#141210", cheek="#f2ece0", throat="#f4f0e8", cov="#24221e", gcov="#24221e", prim="#2e2a26", primTip="#1a1816",
            tailTip="#141210", face="#e8582a", breast="#ece4d8", bar="#1a1816", cere="#e8582a", eye="#6a3a1a", talon="#1a1816")
    hc, hr = [.24, .29], [.055, .047, .045]
    crest_ = plumes("crestC", [[hc[0] - .035 + .008 * i, hc[1] + .035, .01 * (i - 2)] for i in range(5)], [[-1, .25, .15 * (i - 2)] for i in range(5)],
                    [.05, .055, .06, .055, .05], .018, "@crown", "@crown", n=7, bone="head", up=[0, 1, 0], curve=.06, camber=.04, seed=49, mirror=False, vary=.2, jitter=.2)
    make("caracara", "a crested caracara striding over the grassland: a long-legged falcon that walks the ground -- the black cap raised into a short shaggy crest at the back, the bare orange-red face, the deep hooked bill pale blue-white; the white cheeks, throat and neck, the breast barred black and white, the black belly, back and wings; the white tail finely barred with its broad black band at the end; the long yellow legs. (rework/bigbirds/bigbirds.py)",
         .56, c, eye=.018, sink=.72, socket=1.08,
         bill=dict(len=.07, r=.03, droop=6, curve=14, depth=1.5, prof=.75, wprof=.85, hook=.02, hookR=.5, tipW=.3, lowTip=.75, baseY=.0),
         **M_(MED, dict(mesh=[5600, 1300], focus={"head": 3}, tilt=28, trunk=[.19, .1, .1], breast=[.12, .105, .1], bc=[.09, -.015],
         neck=[[.12, .13, .07], [.18, .22, .058]], head=hc, hr=hr,
         tail=dict(len=.3, w=.06, n=7, ang=-12, spread=.16, band={"f0": .72, "f1": 1.0, "col": "@tailTip"}, bars={"n": 8, "dark": .8}),
         fold=dict(S=[.1, .06, .1], T=[-.3, .01, .06], H=.12, w=.055, pad=PAD(col="@wpad", tipCol="@primTip", len=.56, out=.022, th=.03)),
         tars=.19, tib=.06, legr=.012, toes=.09, tibia="@leg", talons=.018, clawK=.5, thighR=[.06, .075, .045], tuck="back",
         spread=dict(span=2.1, armF=.45, asp=2.4, tipC=.55, hsweep=.15, fingered=True), wing=dict(armK=1.1, th=(18, 74), rounded=True, n=NOTRACT),
         walk=dict(deg=24, speed=.9, flex=22), flight=dict(speed=1.0),
         flags={"print": "bird", "shy": 6, "peck": .9},
         coats=[{"name": "crested caracara"}],
         pats={"breast": {"pat": "stripes", "frame": {"o": "$body", "u": [0, 1, 0], "v": [1, 0, 0], "r": .02}}},
         marks=[P("h", "cap", [-.01, .03, 0], [.06, .028, .055], "@crown", k=.003, kc=.003),
                P("h", "face", [.035, -.004, .025], [.03, .022, .025], "@face", mirror=True, k=.003, kc=.003),
                ("b", "breastW", [.11, .02, 0], [.08, .09, .1], "@breast", {"k": .02, "kc": .01})],
         extra=crest_)))

# =====================================================================================================================
# OWLS
# =====================================================================================================================
from newbirds import OWLF, owl_face, owl_coverts, owl_streaks, chain as owl_chain
def owlf(s, **over):
    """the tawny owl's face sizes (metres, newbirds.OWLF) scaled by s for a smaller or larger head"""
    def sc(v):
        if isinstance(v, list): return [sc(x) for x in v]
        return v * s
    F = {k: (v if k == "rimA" else sc(v)) for k, v in OWLF.items()}
    F.update(over); return F

@sp
def little_owl():
    # the little owl: small, flat-headed and stocky, standing tall on long legs -- grey-brown with WHITE SPOTS on the
    # crown and back, the pale underparts streaked brown; the frowning white BROWS over the fierce YELLOW EYES, the small
    # yellowish hooked bill; the legs and toes feathered whitish; it bobs when alarmed
    c = pal("#7a6650", "#e0d4bc", head="#7a6650", wing="#74604a", tail="#6e5a44", bill="#c8c08a", leg="#e8e0d0", thigh="#e8e0d0",
            crown="#74604a", cheek="#8a7a64", throat="#f0eadc", cov="#74604a", covTip="#f0ece0", gcov="#74604a", gcovTip="#ece6d8", sec="#6a5640", secTip="#5a4834",
            prim="#6e5a44", primTip="#5a4834", tailTip="#5a4834", disc="#a8987c", rim="#4a3a2a", spot="#f4f0e4", brow="#f6f2e8", strk="#6a5238", talon="#3a3634",
            eye="#f0c820", lid="#4a3a2a")
    hc, hr = [.11, .26], [.12, .1, .125]
    s_ = (.22 * hr[0]) / (.38 * .125)
    make("little-owl", "a little owl on a fence post: small, flat-headed and stocky, standing tall on long legs -- grey-brown with white spots on the crown and back, the pale underparts streaked brown; the frowning white brows over the fierce yellow eyes, the small yellowish hooked bill half buried; the legs and toes feathered whitish. (rework/bigbirds/bigbirds.py)",
         .22, c, eye=.034, sink=.8, socket=1.12, lid="@lid",
         eyeAt=[.1, .018, .045], eyeFrom=[.0, .018, .045],
         bill=dict(len=.06, r=.014, droop=50, curve=40, depth=1.6),
         **M_(MED, dict(mesh=[6000, 1200], cell=.0016, patScale=.1, focus={"head": 4}, tilt=55, trunk=[.2, .16, .175], breast=[.16, .16, .17], bc=[.04, -.02],
         neck=[[.06, .15, .11], [.075, .19, .1]], head=hc, hr=hr,
         tail=dict(len=.13, w=.07, n=6, ang=-8, spread=.25, bars={"n": 4, "dark": .55}),
         fold=dict(S=[.1, .065, .165], T=[-.22, .03, .12], H=.13, w=.065, upright=True, tight=True, fw=1.7),
         tars=.11, tib=.03, legr=.022, toes=.06, zygo=True, tibia="@thigh", talons=.02,
         spread=dict(span=2.4, armF=.45, asp=2.0, tipC=.6, hsweep=.08), wing=dict(armK=1.1, th=(18, 72), rounded=True, pbars={"n": 5, "dark": .55}, sbars={"n": 4, "dark": .6},
                                                                                   n={"prim": 5, "sec": 4, "tert": 0, "gcov": 0, "pcov": 0, "cov": 0}),
         flags={"print": "bird", "shy": 6, "peck": .4}, flight=dict(speed=1.1),
         coats=[{"name": "little owl"}],
         pats={**{k_: {"pat": "palespots", "frame": {"o": "$body", "u": [0, 1, 0], "r": .02}} for k_ in ("trunk", "back", "rump", "wing", "skull", "crown")},
               "tarsus": {"pat": None, "frame": None, "k": .005, "lumps": {"amp": .0015, "size": .005}}},
         extra=owl_face(hc, owlf(s_, ry=.034 * s_ * .9)), post=owl_chain(owl_coverts([.03, .15], [-.05, .05], spots=0), owl_streaks(ys=(.05, .13), n_=16)))))

@sp
def long_eared_owl():
    # the long-eared owl: a slim, upright owl of the woods -- the long dark EAR TUFTS raised from the crown, the round
    # ORANGE FACIAL DISC rimmed black, the white X of the brows between the deep ORANGE EYES; buff-orange heavily streaked
    # dark brown, the back mottled; the small dark bill; the legs feathered buff
    c = pal("#a07a4c", "#d8b480", head="#a07a4c", wing="#94704a", tail="#9a7650", bill="#2a2624", leg="#e0c48c", thigh="#e0c48c",
            crown="#8e6a42", cheek="#a07a4c", throat="#d0a670", cov="#94704a", covTip="#d8c090", gcov="#8a6844", gcovTip="#6a4c2c", sec="#8a6844", secTip="#6a4c2c",
            prim="#9a7650", primTip="#6a4c2c", tailTip="#6a4c2c", disc="#d88a3a", rim="#1e140c", spot="#f0e2c0", brow="#f4ead6", strk="#3a2614", talon="#2a2624",
            tuft="#2e2012", tuftE="#c89a5a", eye="#f07818", lid="#2a1e14")
    hc, hr = [.11, .31], [.11, .1, .105]
    s_ = (.36 * hr[0]) / (.38 * .125)
    tufts = plumes("tuft", [[hc[0] + .035 - .012 * i, hc[1] + .075 + .004 * i, .035 + .006 * i] for i in range(4)], [[-.12 - .08 * i, 1, .18 + .05 * i] for i in range(4)],
                   [.13, .14, .12, .1], [.026, .024, .022, .02], "@tuft", "@tuftE", n=7, bone="head", up=[1, 0, -.3], curve=-.04, camber=.04, seed=51, vary=.25, jitter=.25)
    make("long-eared-owl", "a long-eared owl on a pine branch: a slim, upright owl of the woods -- the long dark ear tufts raised from the crown, the round orange facial disc rimmed black, the white X of the brows between the deep orange eyes; buff-orange heavily streaked dark brown, the back mottled; the small dark bill; the legs feathered buff. (rework/bigbirds/bigbirds.py)",
         .36, c, eye=.03, sink=.8, socket=1.12, lid="@lid",
         eyeAt=[.098, .02, .044], eyeFrom=[.0, .02, .044],
         bill=dict(len=.06, r=.013, droop=50, curve=40, depth=1.6),
         **M_(MED, dict(mesh=[6000, 1200], cell=0.00264, patScale=.15, focus={"head": 4}, tilt=66, trunk=[.2, .14, .155], breast=[.16, .14, .15], bc=[.04, -.02],
         neck=[[.06, .17, .1], [.075, .22, .09]], head=hc, hr=hr,
         tail=dict(len=.13, w=.07, n=6, ang=-8, spread=.25, bars={"n": 5, "dark": .55}),
         fold=dict(S=[.1, .065, .15], T=[-.24, .03, .11], H=.13, w=.065, upright=True, tight=True, fw=1.7),
         tars=.06, legr=.022, toes=.055, zygo=True, tibia="@thigh", talons=.02,
         spread=dict(span=2.6, armF=.45, asp=2.2, tipC=.55, hsweep=.08), wing=dict(armK=1.15, th=(18, 72), rounded=True, pbars={"n": 5, "dark": .55}, sbars={"n": 4, "dark": .6},
                                                                                   n={"prim": 5, "sec": 4, "tert": 0, "gcov": 0, "pcov": 0, "cov": 0}),
         flags={"print": "bird", "shy": 7, "peck": .3}, flight=dict(speed=.9),
         coats=[{"name": "long-eared owl"}],
         pats={**{k_: {"pat": "stripes", "frame": {"o": "$body", "u": [0, 0, 1], "v": [0, -1, 0], "r": .02}} for k_ in ("back", "rump")},
               "wing": {"pat": "palespots", "frame": {"o": "$body", "u": [0, 1, 0], "r": .026}},
               **{k_: {"pat": "agouti"} for k_ in ("skull", "crown", "neckA")},
               "tarsus": {"pat": None, "frame": None, "k": .005, "lumps": {"amp": .0015, "size": .005}}},
         extra=chainx(owl_face(hc, owlf(s_)), tufts), post=owl_chain(owl_coverts([.03, .15], [-.05, .05], spots=0), owl_streaks(ys=(.05, .17), n_=26)))))

# =====================================================================================================================
# THE SHOEBILL
# =====================================================================================================================
@sp
def shoebill():
    # the shoebill: a tall, slate blue-grey stork-like bird of the papyrus swamps, standing stock-still -- the ENORMOUS
    # CLOG of a bill, broad and deep, horn-coloured blotched grey, its keel ending in a sharp HOOKED NAIL; the big head
    # with the small tuft at the back, the pale staring eye; long dark legs, big toes
    c = pal("#7a8592", "#8a949e", head="#7e8894", wing="#6e7a86", tail="#5e6a76", bill="#c4b088", billLo="#b4a07a", leg="#3a3a3a",
            neck="#808a96", crown="#76808c", cheek="#848e98", throat="#8a949e", cov="#7a8592", covTip="#8e98a2", gcov="#6e7a86", gcovTip="#8a949e",
            sec="#5e6a76", prim="#4e5864", primTip="#46505a", tailTip="#56606c", nail="#5a5448", blot="#8a8678", eye="#e8ecd8", tuft="#7a8490")
    hc, hr = [.225, .385], [.088, .078, .078]
    tuft = plumes("tuftS", [[hc[0] - .055 + .008 * i, hc[1] + .04 - .006 * i, .006 * (i - 1)] for i in range(3)], [[-1, .5, .1 * (i - 1)] for i in range(3)],
                  [.045, .055, .04], .014, "@tuft", "@tuft", n=5, bone="head", up=[0, 1, 0], curve=-.1, camber=.03, seed=53, mirror=False)
    make("shoebill", "a shoebill standing stock-still in the papyrus swamp: a tall, slate blue-grey stork-like bird -- the enormous clog of a bill, broad and deep, horn-coloured blotched grey, its keel ending in a sharp hooked nail, held down against the breast; the big head with a small tuft at the back, the pale staring eye; long dark legs and big toes. (rework/bigbirds/bigbirds.py)",
         1.2, c, eye=.014, sink=.72, socket=1.08, lid="#5a6470",
         bill=dict(len=.19, r=.062, droop=46, curve=-6, depth=1.0, prof=.35, wprof=.55, wK=.75, upK=.95, loK=.55, tipW=.45, hook=.03, hookR=.4, lowTip=.9, tip="@nail", tipAt=.88, baseY=.2),
         **M_(BIG, dict(mesh=[6000, 1500], focus={"head": 4}, tilt=34, trunk=[.21, .145, .135], breast=[.14, .15, .135], bc=[.09, -.01], rumpR=[.1, .09, .1],
         neck=[[.13, .1, .12], [.17, .2, .1], [.2, .29, .09]], head=hc, hr=hr,
         tail=dict(len=.13, w=.06, n=6, ang=-20, spread=.3),
         fold=dict(S=[.1, .06, .1], T=[-.27, -.01, .06], H=.11, w=.05, pad=PAD(col="@wpad", tipCol="@primTip", len=.58, out=.024, th=.032)),
         tars=.25, tib=.15, legr=.019, toes=.13, thighR=[.08, .1, .06], tibia="@leg", tuck="trail",
         spread=dict(span=2.1, armF=.5, asp=2.6, tipC=.62, hsweep=.08, fingered=True, kink=.08), wing=dict(armK=1.45, th=(15, 80), hand=.42, rounded=True, n=NOTRACT),
         walk=dict(deg=18, speed=.4, flex=24), flight=dict(speed=.55, flyTurn={"neck": -40, "head": 35}),
         flags={"print": "bird", "shy": 6, "peck": .3, "shore": True},
         coats=[{"name": "shoebill"}],
         extra=tuft)))

# =====================================================================================================================
# THE HARRIER AND THE OSPREY: fliers on the eagle's soaring plan (birds/raptor.py, as the buzzard and the falcon), their
# perch legs from perch/perchlegs.py (a SPEC entry for each, scaled from the buzzard's), coats set here
# =====================================================================================================================
def flier(name, s, about, cols, W, T, head, extra, fly, coats, legs, tris=(3600, 1000)):
    sys.path.insert(0, CG + "/perch"); import raptor, perchlegs, bg as bg_
    def save_(n, d, root=True):
        d = perchlegs.apply(d, n); d["coats"] = coats
        bg_.save(n, d, root)
    k = s / .6; b = perchlegs.SPEC["buzzard"]
    sp_ = dict(b, hip=[round(v * k, 4) for v in b["hip"]], gap=b["gap"] * k, dx=b["dx"] * k, tarsR=b["tarsR"] * k, thighR=b["thighR"] * k, toeR=b["toeR"] * k,
               claw=b["claw"] * k, r0=b["r0"] * k, tars=b["tars"] * k, toes=[(t[0] * k, t[1], t[2]) for t in b["toes"]])
    sp_.update(legs); perchlegs.SPEC[name] = sp_
    raptor.save = save_
    raptor.raptor(name, s, about, cols, W, T, head, extra, fly, tris)

def nape_crest(id, n, col, tip, at=(.255, .5), L=.06, w=.018):
    rows = [row([at[0] + .01 * i, at[1] - .006 * i, .012 * (i - (n - 1) / 2)], [at[0] - L + .01 * i, at[1] + .012 - .01 * i, .02 * (i - (n - 1) / 2)], w, up=[0, 1, 0]) for i in range(n)]
    return fea(id, rows, n * 2, col, tip, outline="flight", camber=.04, curve=.08, seed=57, bone="head", mirror=False, vary=.25, jitter=.25)

@sp
def harrier():
    # the hen harrier (the grey male): a slim, long-winged, LONG-TAILED hawk quartering low over moor and marsh, the
    # wings held up in a shallow V -- pale ash-grey above and on the hood, the belly and the wing linings WHITE, the
    # outer primaries BLACK as if dipped in ink, the dark trailing edge, the WHITE RUMP; the owl-like ruff round the
    # face, the yellow eye; long thin yellow legs
    c = {"back": "#9aa2aa", "chest": "#c8ccd0", "belly": "#f4f4f2", "head": "#a2aab2", "nape": "#9aa2aa", "crown": "#949ca4", "face": "#b4bac0",
         "beak": "#2a2a2c", "cere": "#e8c84a", "thigh": "#f0f0ee", "foot": "#ecc43a", "talon": "#151210", "eye": "#f0d030",
         "remex": "#c4cad0", "remTip": "#5a6068", "pTip": "#141416", "cov": "#9aa2aa", "covTip": "#a8b0b8", "carpal": "#e8eaec",
         "lining": "#f6f6f4", "tail": "#a8b0b8", "tailTip": "#8a929a", "streak": "#8a929a", "edge": "#9aa2aa", "rump": "#f6f6f4", "ruff": "#8a929a"}
    W = dict(zW=.54, zT=.92, dih=.16, chord=.19, deg=24, hand=16, speed=.55, hsweep=.12, htaper=.6, kink=.08,
             ucov=[{"id": "ulesser", "s": .34, "len": .08, "w": .036, "n": 6, "color": "@lining", "tip": "@lining"},
                   {"id": "ugreater", "s": .16, "len": .12, "w": .04, "n": 8, "color": "@lining", "tip": "@lining"}],
             sec={"n": 10, "len": .22, "lens": [.2, .22, .23, .22, .2], "w": .044, "outline": "round", "color": "@remex", "tip": "@remTip"},
             prim={"n": 6, "a": (8, 34), "lens": [.28, .33, .36, .36, .33], "w": .046, "color": "@remex", "tip": "@pTip", "curve": .04},
             covs=[{"id": "lesser", "s": .4, "len": .09, "w": .038, "n": 3, "h": .7, "color": "@cov", "tip": "@covTip"},
                   {"id": "greater", "s": .18, "len": .13, "w": .04, "n": 5, "color": "@cov", "tip": "@covTip"}],
             pcov={"s": .16, "len": .12, "w": .04, "n": 2, "color": "@cov", "tip": "@covTip"},
             under=[{"s": .2, "w": .3, "color": "@lining"}])
    T = dict(n=7, len=.38, spread=12, w=.042, lens=[.37, .38, .39, .38, .37], bars={"n": 6, "dark": .85})
    extra = [ell("rumpW", [-.22, .43, 0], [.07, .03, .06], "@rump", k=.02),   # (the white rump above the tail)
             ell("hood", [.2, .44, 0], [.1, .06, .085], "@chest", k=.03),       # (the grey hood down over the breast)
             ell("ruffR", [.31, .46, .034], [.022, .04, .012], "@ruff", k=.006, kc=.004, bone="head", rot=[0, 0, 10], mirror=True)]   # (the facial ruff's rim)
    coats = [{"name": "hen harrier"},
             {"name": "hen harrier, ringtail", "back": "#6a5038", "head": "#7a5c40", "nape": "#6a5038", "crown": "#6a5038", "face": "#c8a878", "chest": "#c8a878", "belly": "#d8bc90",
              "thigh": "#d8bc90", "remex": "#8a7058", "remTip": "#4a3828", "pTip": "#3a2a1c", "cov": "#6a5038", "covTip": "#a08058", "lining": "#c8a878", "carpal": "#c8a878",
              "tail": "#a08060", "tailTip": "#4a3828", "streak": "#6a4a2c", "ruff": "#e8dcc4", "eye": "#c8a030"},
             {"name": "marsh harrier", "back": "#5a3e28", "head": "#d8c8a0", "nape": "#c8b088", "crown": "#d8c8a0", "face": "#d0bc94", "chest": "#7a5232", "belly": "#6a4428",
              "thigh": "#7a4a2a", "remex": "#a8b0b8", "remTip": "#4a4e54", "cov": "#7a5a3a", "covTip": "#c8b088", "lining": "#c8b8a0", "tail": "#a8b0b8", "tailTip": "#8a929a",
              "rump": "#7a5a3a", "ruff": "#c8b088"}]
    flier("harrier", .55, "a hen harrier quartering low over the moor: a slim, long-winged, long-tailed hawk, the wings held up in a shallow V -- the grey male: pale ash-grey above and on the hood, the belly and wing linings white, the outer primaries black as if dipped in ink, the white rump; the owl-like ruff round the face, the yellow eye, the small hooked black bill on its yellow cere; long thin yellow legs. Coats: ringtail (the brown female with the banded tail), marsh harrier. (rework/bigbirds/bigbirds.py)",
          c, W, T, {"bill": .72, "shelf": .8, "dome": 1.05, "eye": 1.05}, extra, {"alt": [3, 30], "speed": [3, 6], "hz": .55}, coats,
          dict(tars=.07 * .55 / .6 * 1.3, tarsR=.0075 * .55 / .6 / 1.1))

@sp
def osprey():
    # the osprey: the fish hawk -- long, narrow wings ANGLED at the wrist like a gull's, dark brown above and WHITE
    # below, the dark CARPAL patches under the wing and the barred flight feathers; the white head with the DARK EYE
    # STRIPE running back down the side of the neck, the short ragged crest, the brown band across the breast; the
    # black hooked bill on its blue-grey cere, the yellow eye; the strong pale blue-grey feet with their spiny soles
    c = {"back": "#4a3a2c", "chest": "#f2eee6", "belly": "#f6f4ee", "head": "#f2eee6", "nape": "#4a3a2c", "crown": "#ece6da", "face": "#f2eee6",
         "beak": "#1a1a1a", "cere": "#7a8a9a", "thigh": "#f0ece4", "foot": "#a8b4bc", "talon": "#151210", "eye": "#f0d030",
         "remex": "#c8c0b4", "remTip": "#3a2e24", "pTip": "#2a221a", "cov": "#4a3a2c", "covTip": "#5a4834", "carpal": "#2a2018",
         "lining": "#f2eee6", "tail": "#8a7a68", "tailTip": "#4a3a2c", "streak": "#7a5a3e", "edge": "#4a3a2c", "stripe": "#2e2218", "crest": "#5a4634"}
    W = dict(zW=.62, zT=1.02, dih=.04, chord=.19, deg=28, hand=20, speed=.6, hsweep=.3, htaper=.55, kink=.16,
             ucov=[{"id": "ulesser", "s": .34, "len": .08, "w": .036, "n": 6, "color": "@lining", "tip": "@lining"},
                   {"id": "ugreater", "s": .16, "len": .12, "w": .04, "n": 8, "color": "@lining", "tip": "@remex"}],
             sec={"n": 10, "len": .21, "lens": [.19, .21, .22, .21, .19], "w": .042, "outline": "round", "color": "@remex", "tip": "@remTip", "bars": {"n": 6, "dark": .6}},
             prim={"n": 6, "a": (6, 30), "lens": [.36, .43, .48, .48, .43], "w": .05, "color": "@remex", "tip": "@pTip", "curve": .05, "bars": {"n": 6, "dark": .6}},
             covs=[{"id": "lesser", "s": .4, "len": .09, "w": .038, "n": 3, "h": .7, "color": "@cov", "tip": "@covTip"},
                   {"id": "greater", "s": .18, "len": .13, "w": .04, "n": 5, "color": "@cov", "tip": "@covTip"}],
             pcov={"s": .16, "len": .12, "w": .04, "n": 2, "color": "@cov", "tip": "@covTip"},
             under=[{"s": .2, "w": .3, "color": "@lining"}, {"s": .55, "w": .22, "color": "@carpal"}])
    T = dict(n=7, len=.26, spread=16, w=.046, lens=[.25, .26, .27, .26, .25], bars={"n": 7, "dark": .6})
    extra = [ell("stripe", [.3, .472, .038], [.05, .011, .012], "@stripe", k=.004, kc=.003, bone="head", rot=[0, 0, -14], mirror=True),   # (the eye stripe, back from the eye)
             ell("stripeN", [.235, .445, .048], [.05, .013, .014], "@stripe", k=.006, kc=.004, bone="head", rot=[0, 0, -32], mirror=True),   # (and on down the neck)
             ell("band", [.17, .4, 0], [.06, .05, .1], "@streak", k=.03),                                                                     # (the brown breast band)
             nape_crest("crest", 5, "@crest", "@stripe")]
    coats = [{"name": "osprey"}, {"name": "osprey, banded", "streak": "#5a3e26", "crown": "#d8ccb8"}]
    flier("osprey", .66, "an osprey hunting over the water: long, narrow wings angled at the wrist like a gull's, dark brown above and white below, the dark carpal patches under the wing and the barred flight feathers; the white head with the dark eye stripe running back down the side of the neck, the short ragged crest, the brown band across the breast; the black hooked bill on its blue-grey cere, the yellow eye; the strong pale blue-grey feet. (rework/bigbirds/bigbirds.py)",
          c, W, T, {"bill": .85, "shelf": .6, "dome": 1.0, "eye": 1.0}, extra, {"alt": [10, 60], "speed": [5, 9], "hz": .6}, coats,
          dict(claw=.018 * .66 / .6 * 1.3))

if __name__ == "__main__":
    names = sys.argv[1:] or list(SP)
    for n in names:
        SP[n]()
        os.chdir(CG + "/sharp"); finish(n)
        if n in ("harrier", "osprey"):
            import bills; bills.pair("birds/" + n, "upper", "lower")
