# birds.py (2027-01-01) [names...] -- the raptor, the waders, the nightjar, the weaver and the phoenix, on the standing plan (birds/nb.py) and
# the hawks' (birds/raptor.py) as rework/bigbirds, passerines and showbirds drive them: their `make`, marks and plumes are imported, and the
# bill is made the engine's two horns by each one's own `finish`. What is written is folded and listed here.
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE] + [os.path.join(HERE, "..", d) for d in ("bigbirds", "passerines", "showbirds", "exoticbirds")]
import bigbirds as B, passerines as S, showbirds as W
from l5lib import put, register, REPO, CG, BY, creaturefold
from exotic import streaks
sys.path.insert(0, os.path.join(HERE, "..", "waterbirds")); from wblib import dabs_at

NOTE = f" ({BY})"
MOTTLE = {"pat": "mottle", "frame": {"o": "$body", "u": [0, 1, 0], "r": .02}}
SP = {}


def sp(after, mod):
    def keep(f): SP[f.__name__.replace("_", "-")] = (after, mod, f); return f
    return keep


@sp("falcon", B)
def goshawk():
    c = {"back": "#56616c", "chest": "#e9ebea", "belly": "#eef0ee", "head": "#3c464f", "nape": "#4a555f", "crown": "#2f383f", "face": "#8c969c", "beak": "#2a2c30", "cere": "#dfc24a", "thigh": "#eceeec", "foot": "#ecc43a",
         "talon": "#131110", "eye": "#e0661e", "remex": "#87919a", "remTip": "#48525b", "pTip": "#3a434b", "cov": "#56616c", "covTip": "#65717c", "lining": "#e6e8e7", "tail": "#77828c", "tailTip": "#dfe3e4", "edge": "#56616c",
         "streak": "#98a1a6", "brow": "#f2f4f2", "bar": "#a6adb1"}
    wing = dict(zW=.46, zT=.74, dih=.04, chord=.25, deg=30, hand=16, speed=.7, hsweep=.06, htaper=.72, kink=.07,
                ucov=[{"id": "ulesser", "s": .34, "len": .09, "w": .036, "n": 6, "color": "@lining", "tip": "@lining", "bars": {"n": 3, "dark": .8}}, {"id": "ugreater", "s": .16, "len": .13, "w": .04, "n": 8, "color": "@lining", "tip": "@lining", "bars": {"n": 4, "dark": .8}}],
                sec={"n": 10, "len": .28, "lens": [.25, .28, .3, .29, .26], "w": .048, "outline": "round", "color": "@remex", "tip": "@remTip", "bars": {"n": 5, "dark": .65}},
                prim={"n": 6, "a": (8, 38), "lens": [.27, .32, .34, .33, .3], "w": .05, "color": "@remex", "tip": "@pTip", "curve": .04, "bars": {"n": 5, "dark": .62}},
                covs=[{"id": "lesser", "s": .4, "len": .1, "w": .041, "n": 3, "h": .7, "color": "@cov", "tip": "@covTip"}, {"id": "greater", "s": .18, "len": .15, "w": .043, "n": 5, "color": "@cov", "tip": "@covTip"}],
                pcov={"s": .16, "len": .13, "w": .042, "n": 2, "color": "@cov", "tip": "@covTip"}, under=[{"s": .2, "w": .3, "color": "@lining"}])
    tail = dict(n=7, len=.38, spread=14, w=.05, lens=[.36, .38, .39, .38, .36], bars={"n": 4, "dark": .5})
    extra = [B.ell("browW", [.312, .492, .038], [.05, .009, .012], "@brow", k=.004, kc=.002, bone="head", rot=[0, 0, -6], mirror=True), B.ell("cheek", [.3, .458, .034], [.04, .026, .016], "@head", k=.008, kc=.006, bone="head", mirror=True),
             B.ell("throat", [.27, .425, 0], [.06, .03, .045], "@chest", k=.02, kc=.01, bone="head"), B.ell("vent", [-.2, .375, 0], [.08, .04, .055], "@brow", k=.03, kc=.01)]
    brown = {"back": "#6b5138", "head": "#7a5c3e", "nape": "#7a5c3e", "crown": "#654a32", "face": "#c4a47c", "chest": "#dcc09a", "belly": "#e2caa6", "thigh": "#dcc09a", "bar": "#5c4128", "cov": "#6b5138", "covTip": "#9a7a56", "remex": "#9a8468",
             "remTip": "#5a442e", "pTip": "#463420", "tail": "#94795a", "eye": "#e6c83a", "lining": "#dcc8a8", "brow": "#e8d6b8"}
    about = ("a goshawk, the hawk of the deep forest and the falconer's provider of meat: a buzzard's size and built to chase between the trees -- SHORT BROAD ROUNDED wings and a LONG TAIL crossed by four dark bands; slate grey above, white below with "
             "fine grey BARS over breast, belly and thighs, a dark cap and cheek with the WHITE BROW between, the eye a burning orange; stout yellow legs. Coat: young (brown, buff below, a yellow eye). Variants: `tiercel`, the male, a sixth smaller; "
             "`sparrowhawk` (Accipiter nisus), the same hawk at half the size, blue-grey and barred rusty below, the terror of the garden's small birds, and `sparrowhawk hen`, brown-grey and larger")
    B.flier("goshawk", .66, about + NOTE, c, wing, tail, {"bill": .82, "shelf": 1.1, "dome": 1.0, "eye": 1.05}, extra, {"alt": [8, 60], "speed": [5, 9], "hz": .6}, [{"name": "goshawk"}, {"name": "goshawk"}, {"name": "goshawk, young", **brown}],
            dict(tarsR=.0125, claw=.026))

    def after(d):
        for s in d["sculpt"]["shape"]:      # (the bars: straight across the breast, close together)
            if s["id"] in ("chest", "belly", "thigh", "throat"): s.update(pat="stripes", frame={"o": "$body", "u": [1, .35, 0], "v": [0, -1, 0], "r": .016 if s["id"] != "thigh" else .013})
        d["variants"] = {"tiercel": {"scale": .86},
                         "sparrowhawk": {"scale": .5, "colors": {"back": "#5e7186", "head": "#56697e", "nape": "#56697e", "crown": "#4c5e72", "cov": "#5e7186", "chest": "#f0e2d2", "belly": "#f4ebe0", "thigh": "#f0dcc8", "face": "#d08a58", "eye": "#f0a02a", "brow": "#e8d8c8"}},
                         "sparrowhawk hen": {"scale": .6, "colors": {"back": "#6e6a64", "head": "#67635d", "nape": "#67635d", "crown": "#5a5650", "cov": "#6e6a64", "face": "#a8a094", "eye": "#f0c83a"}}}
        d["_variants"] = "VARIANTS: tiercel (the male goshawk); sparrowhawk (the small blue-grey cock, rusty below) and sparrowhawk hen"
    return after


@sp("avocet", B)
def curlew():
    c = B.pal("#8a7355", "#e9e0cc", head="#9a8364", wing="#7e684c", tail="#a8947a", bill="#3a2e28", leg="#8a948e", crown="#8a7355", neck="#b7a384", cheek="#b7a384", throat="#ece4d2", rump="#f4f1ea", vent="#f2ede2", thigh="#e9dfca",
              cov="#8a7355", covTip="#cdb994", gcov="#75604a", gcovTip="#c4b08c", sec="#6a5844", secTip="#b8a482", prim="#41352a", primTip="#332920", wpad="#84704f", tert="#7a664c", tertTip="#c8b48e", dark="#45372a", base="#c08a72", eye="#1a120c")
    dirs = B.grid_dirs(9, 5, az=(-78, 88), el=(-35, 45), jit=.3, seed=8)
    B.make("curlew", "a Eurasian curlew on the mud: the largest of Europe's waders, a hen's size on long blue-grey legs, known at once by the very LONG BILL bowed DOWN like a sickle, a third of the bird, with which it feels for worms and ragworms deep in the ooze; "
           "buff-brown, every feather dark down its middle, streaked on neck and breast, the rump white. Its bubbling, rising cry is the voice of moor and estuary. Coats: curlew, whimbrel (smaller, two dark stripes along the crown)" + NOTE,
           .58, c, eye=.0125, sink=.74, socket=1.06,
           bill=dict(len=.27, r=.0135, droop=12, curve=17, depth=1.1, prof=.7, wprof=.65, wK=.8, upK=.75, loK=.6, tipW=.3, lowTip=.97, colLo="@base"),
           **B.M_(B.MED, dict(mesh=[6400, 1300], focus={"head": 3}, tilt=8, trunk=[.18, .086, .082], breast=[.115, .084, .078], bc=[.07, -.01], rumpR=[.065, .055, .056],
           neck=[[.115, .06, .056], [.155, .13, .038], [.175, .18, .032]], head=[.196, .204], hr=[.042, .036, .032],
           tail=dict(len=.14, w=.042, n=6, ang=-4, spread=.2, bars={"n": 6, "dark": .55}),
           fold=dict(S=[.09, .045, .09], T=[-.3, .02, .05], H=.1, w=.048, pad=B.PAD(col="@wpad", tipCol="@prim", tip=True, len=.56, dx=-.03, out=.02, th=.026, bars=dict(n=7, x0=.5, x1=-.5, w=.004, h=.75, tilt=14, seg=4, col="@dark", paint=True))),
           tars=.155, tib=.095, tibBare=.55, legr=.0085, toes=.075, tibia="@leg", tuck="trail",
           spread=dict(span=1.75, armF=.42, asp=2.7, tipC=.36, hsweep=.3, pinch=.7), wing=dict(armK=1.05, th=(22, 76), pointed=True, n=B.NOTRACT),
           walk=dict(deg=24, speed=.9, flex=24), flight=dict(speed=1.2), flags={"print": "bird", "shy": 11, "peck": 1.0, "shore": True},
           coats=[{"name": "curlew"}, {"name": "curlew"}, {"name": "whimbrel", "scale": .76, "crown": "#46382a", "back": "#6e5b45", "head": "#a08a6c"}],
           pats={k: MOTTLE for k in ("trunk", "back")}, patScale=.05,
           marks=[B.P("h", "crownS", [-.006, .03, .012], [.036, .01, .008], "@crown", mirror=True, k=.002, kc=.002)],
           extra=B.chainx(streaks("st", [.02, 0], [.19, .1, .095], dirs, [.018] * len(dirs), [.0032] * len(dirs), "@dark", seed=5),
                          dabs_at("ns", [.15, .125], B.grid_dirs(6, 3, az=(0, 170), el=(-40, 50), jit=.3, seed=6), .0036, "@dark", bone="neck", asp=3),
                          dabs_at("nt", [.176, .175], B.grid_dirs(6, 2, az=(0, 170), el=(-40, 30), jit=.3, seed=7), .0032, "@dark", bone="neck2", asp=3)))))


@sp("curlew", B)
def sandpiper():
    c = B.pal("#857763", "#f7f6f2", head="#8a7c68", wing="#7a6c58", tail="#857763", bill="#6a6254", leg="#a8a47e", crown="#7e705c", neck="#8a7c68", cheek="#9c8f7c", throat="#f2f0ea", rump="#7e705c", vent="#faf9f6", thigh="#f7f6f2",
              cov="#857763", covTip="#a89a82", gcov="#75684f", gcovTip="#f0ece2", prim="#4a4136", primTip="#3a3228", tailTip="#f4f2ec", wpad="#7f715d", dark="#4c4234", side="#978a77", wht="#f7f6f2", eye="#15100c", ring="#f2f0ea")
    B.make("sandpiper", "a common sandpiper on a stream's gravel: a starling-sized wader that never stands still, its rear BOBBING up and down with every step; olive-brown above, clean white below with a brown patch on either side of the breast and a WHITE WEDGE running up "
           "between it and the folded wing; the tail reaches well past the wing tips, a straight bill as long as the head, a white ring round the eye and short greenish legs. It skims off low over the water on stiff, flickering wings. Coats: common, green sandpiper "
           "(blackish above, the rump white), sanderling in winter (pale grey, black legs, running before the waves)" + NOTE,
           .2, c, eye=.019, sink=.72, socket=1.08, lid="@ring", bill=dict(len=.12, r=.0155, droop=4, curve=4, depth=1.05, prof=.8, tipW=.2, lowTip=.97),
           **B.M_(B.SMALL, dict(mesh=[5200, 1100], focus={"head": 3}, tilt=4, trunk=[.19, .105, .1], breast=[.12, .1, .095], bc=[.08, -.01], neck=[[.12, .06, .066], [.165, .1, .054]], head=[.2, .135], hr=[.06, .052, .048],
           tail=dict(len=.25, w=.05, n=6, ang=-3, spread=.14, bars={"n": 6, "dark": .8}),
           fold=dict(S=[.09, .05, .1], T=[-.25, .02, .05], H=.1, w=.048, pad=B.PAD(col="@wpad", tipCol="@prim", len=.58, out=.02, th=.026, bars=dict(n=4, x0=.28, x1=-.4, w=.005, h=.7, tilt=12, seg=3, col="@dark", paint=True))),
           tars=.115, tib=.05, legr=.0085, toes=.1, tibia="@leg", tuck="back", spread=dict(span=1.6, armF=.4, asp=2.7, tipC=.34, hsweep=.3, pinch=.75), wing=dict(armK=1.0, th=(22, 74), pointed=True, n=B.NOTRACT),
           walk=dict(deg=30, speed=1.7, flex=24), flight=dict(speed=2.0), flags={"print": "bird", "shy": 6, "peck": 1.2, "shore": True},
           coats=[{"name": "common sandpiper"}, {"name": "common sandpiper"},
                  {"name": "green sandpiper", "scale": 1.12, "back": "#46443c", "head": "#57554c", "crown": "#46443c", "wing": "#403e36", "cov": "#46443c", "wpad": "#434138", "side": "#6a675c", "rump": "#f6f5f0", "leg": "#6a7058", "neck": "#57554c"},
                  {"name": "sanderling, winter", "back": "#b8bab8", "head": "#c8cac8", "crown": "#b8bab8", "wing": "#a8aaa8", "cov": "#b8bab8", "wpad": "#b0b2b0", "side": "#dcdedc", "neck": "#dcdedc", "cheek": "#e8e9e6", "leg": "#1c1a18", "bill": "#1c1a18", "billLo": "#1c1a18"}],
           marks=[B.P("b", "sideP", [.13, .01, .085], [.05, .075, .05], "@side", mirror=True, k=.006, kc=.005), B.P("b", "wedge", [.108, .0, .1], [.013, .07, .035], "@wht", mirror=True, rot=-14, k=.004, kc=.003),
                  B.P("h", "eyeLine", [.03, .004, .03], [.045, .006, .03], "@dark", mirror=True, k=.002, kc=.002), B.P("h", "brow", [.02, .022, .03], [.045, .007, .02], "@wht", mirror=True, k=.002, kc=.002)])))


@sp("potoo", W)
def nightjar():
    c = W.pal("#7c6d5a", "#8c7c66", head="#857663", wing="#6e5f4c", tail="#786956", bill="#2c241c", billLo="#2c241c", leg="#7a6654", crown="#7a6b58", cheek="#7e6a52", throat="#96866e", neck="#82735f", rump="#7c6d5a", vent="#a08c70", thigh="#8c7c66",
              cov="#7c6d5a", covTip="#b8a482", gcov="#6e5f4c", gcovTip="#c0a884", sec="#5e4e3c", secTip="#8a7456", prim="#4a3c2e", primTip="#3a2e22", wpad="#77684f", tailTip="#5e503e", dark="#2b221a", buff="#cdb68e", wht="#f2eee4", eye="#0c0907", lid="#5e503e", talon="#2c241c")
    W.make("nightjar", "a European nightjar resting on the heath by day, lying along the ground or a bough like a flake of BARK: a blackbird-sized bird with long wings and tail, a broad FLAT head without a neck, a large dark eye closed to a slit and a tiny bill that opens into a "
           "mouth as wide as the head, fringed with bristles, for moths taken on the wing at dusk. Grey, buff and black in the finest mottling, a buff stripe along the shoulder, a pale bar at the throat; the cock with white spots near the wing's tip and the tail's corners. Its churring "
           "runs on for minutes in the dark; country people held it to milk goats at night, whence `goatsucker`. Coats: European, red-necked (greyer and redder, of Iberia and the Maghreb)" + NOTE,
           .27, c, lid="@lid", eye=.021, sink=.62, socket=1.06, bill=dict(len=.03, r=.032, droop=6, curve=18, depth=.55, prof=1.1, wK=1.25, upK=.6, loK=.4, tipW=.1, lowTip=.95, hook=.006, hookR=.3),
           **W.M_(W.SMALL, dict(mesh=[5600, 1300], focus={"head": 4}, tilt=2, trunk=[.22, .088, .105], breast=[.14, .085, .1], bc=[.08, -.01], neck=[[.14, .03, .088], [.19, .04, .08]], head=[.25, .045], hr=[.088, .054, .072],
           tail=dict(len=.42, w=.07, n=8, ang=0, spread=.16, lens=[.92, .97, 1, .97, .92], bars=dict(n=7, w=.25, col="@dark")),
           fold=dict(S=[.12, .03, .1], T=[-.42, .02, .05], H=.08, w=.05, pad=W.PAD(col="@wpad", tipCol="@primTip", len=.6, out=.02, th=.026, patches=[dict(x=.5, y=.2, rx=.6, ry=.1, col="@buff", rot=-4, paint=True)], bars=dict(n=6, x0=.5, x1=-.5, w=.004, h=.7, tilt=14, seg=4, col="@dark", paint=True))),
           tars=.01, legr=.008, toes=.05, gap=.0, thighR=[.035, .035, .03], talons=.005, clawK=.5, tuck="back",
           spread=dict(span=1.95, armF=.38, asp=3.0, tipC=.32, hsweep=.3), wing=dict(armK=1.0, th=(24, 76), pointed=True, n=W.NOTRACT, pbars=dict(n=6, w=.2, col="@buff"), sbars=dict(n=6, w=.2, col="@buff")),
           walk=dict(deg=10, speed=.8, flex=8), flight=dict(speed=1.3), flags={"print": "bird", "shy": 2, "peck": .2},
           coats=[{"name": "European nightjar"}, {"name": "European nightjar"}, {"name": "red-necked nightjar", "scale": 1.1, "neck": "#a8764c", "cheek": "#9a6e48", "throat": "#b08258", "back": "#8a7c6c", "head": "#8c7f70"}],
           pats={k: MOTTLE for k in ("trunk", "back", "breast", "belly", "rump", "wing", "head", "neck", "thigh")}, patScale=.06,
           marks=[W.P("h", "crownD", [-.01, .05, 0], [.08, .03, .012], "@dark", k=.002, kc=.003), W.P("h", "moust", [.04, -.022, .05], [.05, .008, .03], "@wht", mirror=True, rot=-6, k=.002, kc=.002), W.P("m", "bar", [.25, -.01, 0], [.03, .02, .05], "@wht", bone="neck", k=.002, kc=.003),
                  *[W.P("b", f"scap{i}", [.06 - .075 * i, .085, .035], [.032, .02, .007], "@dark", mirror=True, rot=-4, k=.002, kc=.002) for i in range(4)]],
           extra=streaks("st", [.0, 0], [.22, .09, .105], W.grid_dirs(15, 6, az=(-85, 60), el=(-5, 78), jit=.4, seed=3), [.024] * 90, [.0042] * 90, "@dark", seed=9))))


@sp("hawfinch", S)
def weaver():
    c = S.pal("#c7a92a", "#f4cf22", head="#171412", wing="#3c3626", tail="#7e7434", bill="#1a1816", billLo="#1a1816", leg="#a07a68", crown="#171412", cheek="#171412", throat="#171412", neck="#dfae20", rump="#e8c328", vent="#f4d640", thigh="#f0cc2a",
              cov="#3c3626", covTip="#e8d24a", gcov="#332e22", gcovTip="#e8d24a", sec="#332e22", secTip="#d8c244", prim="#332e22", primTip="#2a261c", tert="#332e22", tertTip="#e0ca46", wpad="#3c3626", tailTip="#6a622c", nape="#a8501e", blk="#1a1712", eye="#c0281a")
    hen = {k: "#8c8456" for k in ("head", "crown", "neck", "nape")}
    S.make("weaver", "a village weaver cock at the colony: a sparrow-sized finch of Africa, brilliant YELLOW with a BLACK HOOD down to the breast, a chestnut wash behind it, a back checkered black and yellow, a RED EYE and a strong conical black bill. With that bill alone he knots and weaves "
           "strips of palm leaf into a hanging ball of a nest, its door beneath, and hangs upside down from it flapping his wings until a hen approves; hundreds of nests hang in one tree over a village street. Coats: village weaver, hen (olive and buff, no hood), masked weaver "
           "(the crown yellow, the face black), baya weaver of India (brown above, a yellow crown over a dark face)" + NOTE,
           .165, c, **S.base(tilt=22, trunk=[.19, .125, .12], breast=[.13, .125, .115], bc=[.085, -.01], neck=[[.1, .07, .088], [.145, .11, .08]], head=[.185, .155], hr=[.086, .078, .072], bill=dict(len=.095, r=.034, droop=12, curve=6, depth=1.25),
           tail=dict(len=.3, w=.06, n=6, ang=-8, spread=.18), tars=.115, legr=.0105,
           fold=dict(pad=S.PAD(col="@cov", tipCol="@primTip", patches=[dict(x=.22, y=.5, rx=.05, ry=.7, col="@covTip", rot=12, paint=True), dict(x=.42, y=.5, rx=.04, ry=.7, col="@gcovTip", rot=12, paint=True), dict(x=.72, y=.8, rx=.26, ry=.07, col="@secTip", rot=-4, paint=True)])),
           coats=[{"name": "village weaver"}, {"name": "village weaver"}, {"name": "hen", "under": "#e4d88c", "back": "#8c8456", "rump": "#948c5c", "cheek": "#b0a666", "throat": "#e8da86", "vent": "#f0eac8", "thigh": "#e0d498", "blk": "#5a543a", "bill": "#a8907a", "billLo": "#b89c84", "eye": "#7a3a22", **hen},
                  {"name": "masked weaver", "crown": "#f0c824", "nape": "#d8b428", "neck": "#e0bc28", "head": "#f0c824"}, {"name": "baya weaver", "crown": "#f2d028", "nape": "#d8b838", "head": "#4a3626", "cheek": "#4a3626", "throat": "#54402e", "back": "#8a6e48", "under": "#ecd070", "blk": "#4a3826", "rump": "#a88a5c", "bill": "#3a3028"}],
           marks=[S.P("h", "hoodF", [.02, -.005, 0], [.1, .088, .085], "@cheek", k=.003, kc=.004), S.P("h", "cap", [-.02, .05, 0], [.085, .045, .075], "@crown", k=.003, kc=.004), S.P("h", "napeC", [-.085, -.02, 0], [.03, .06, .09], "@nape", k=.01, kc=.012),
                  ("b", "bib", [.15, .03, 0], [.045, .07, .06], "@throat", {"k": .01, "kc": .006}), *[S.P("b", f"check{i}", [.05 - .05 * i, .125, .022 + .026 * (i % 2)], [.019, .05, .014], "@blk", mirror=True, k=.002, kc=.002) for i in range(5)]]))


@sp("vulturine-guineafowl", W)
def phoenix():
    c = W.pal("#a3201c", "#e06a1e", head="#e8b02e", wing="#8a1a20", tail="#c8281e", bill="#d8a83a", billLo="#c8962e", leg="#c89a3a", crown="#f0be3a", cheek="#e88a26", throat="#eda030", neck="#f2b632", rump="#d8741e", vent="#c83a1c", thigh="#b8321c",
              cov="#a3201c", covTip="#f0a42a", gcov="#7a1624", gcovTip="#f2b23a", sec="#5e1430", secTip="#e88a26", prim="#4a1030", primTip="#f0a42a", tert="#8a1a20", tertTip="#f0b63a", wpad="#98201e", tailTip="#f6c640", crest="#f4c43c", crestT="#fff0b0", eye="#e8481a", lid="#8a1a20", talon="#4a2a1a")
    hc, hr = [.158, .232], [.033, .028, .025]
    rays = W.fan_crest("crest", hc, hr, [(.02, .02), (.01, .025), (0, .027), (-.01, .026), (-.02, .022)], [50, 72, 94, 116, 138], [.075, .1, .115, .105, .085], .0075, "@crest", "@crestT", outline="flight", curve=.02, seed=23, roll=35, zo=.004, n=9, vary=.06)
    W.make("phoenix", "the PHOENIX, the one bird of its kind that burns and rises again: as Herodotus heard it at Heliopolis and the bestiaries and Persian painters went on telling it, an eagle's size and bearing, purple-red and gold -- a golden neck, a CREST of rays like the "
           "sun's on its head, wings from crimson to gold at the tips, and a long train of a tail, red running into flame yellow. Every five hundred years it builds a pyre of cinnamon and myrrh, lights it by the sun and comes out of the ashes young. Coats: phoenix; in ashes (grey, embers at the "
           "feathers' tips, on the eve of its fire); the white-gold of the newly risen" + NOTE,
           1.7, c, eye=.0095, sink=.7, socket=1.08, lid="@lid", bill=dict(len=.036, r=.0135, droop=10, curve=12, depth=1.35, prof=.7, hook=.006, hookR=.5, tipW=.35, lowTip=.8),
           **W.M_(W.MED, dict(mesh=[9000, 2000], focus={"head": 4}, tilt=26, trunk=[.125, .066, .062], breast=[.085, .07, .064], bc=[.06, -.004], rumpR=[.06, .05, .052], neck=[[.085, .08, .042], [.112, .15, .029], [.13, .2, .025]], head=hc, hr=hr, neckK=[.03, .025],
           tail=dict(len=.72, w=.05, n=14, ang=-20, spread=.34, lens=[.38, .62, .84, 1, .84, .62, .38]), fold=dict(S=[.06, .035, .062], T=[-.2, .0, .035], H=.07, w=.034, pad=W.PAD(col="@wpad", tipCol="@primTip", tip=True, len=.56, out=.014, th=.018)),
           tars=.085, legr=.0075, toes=.055, thighR=[.04, .052, .032], talons=.012, clawK=.6, tuck="trail", spread=dict(span=1.35, armF=.44, asp=2.3, tipC=.6, hsweep=.12, fingered=True), wing=dict(armK=1.1, th=(16, 72), rounded=True, n=W.NOTRACT),
           walk=dict(deg=20, speed=.7, flex=20), flight=dict(speed=.7, flyTurn={"neck": -40, "head": 32}), tailBone=True, flags={"print": "bird", "shy": 3, "peck": .3},
           marks=[W.P("m", "collar", [.088, .085, 0], [.05, .03, .07], "@neck", bone="neck", k=.01, kc=.016), W.P("b", "breastF", [.085, -.03, 0], [.05, .05, .06], "@cheek", k=.01, kc=.03)],
           coats=[{"name": "phoenix"}, {"name": "phoenix"}, {"name": "phoenix, in ashes", "back": "#4a4442", "under": "#6a5a50", "head": "#7a6a5c", "neck": "#6e6058", "crown": "#8a7664", "cheek": "#6e6058", "throat": "#786a5e", "rump": "#5a4c46", "vent": "#54443e", "thigh": "#4e4440", "cov": "#4a4442",
                   "covTip": "#d8501e", "gcov": "#3c3634", "gcovTip": "#e0641e", "sec": "#322c2c", "secTip": "#d8501e", "prim": "#2c2628", "primTip": "#e87a22", "wpad": "#464040", "tail": "#3e3634", "tailTip": "#e85a1a", "crest": "#8a7664", "crestT": "#f08a2a"},
                  {"name": "phoenix, newly risen", "back": "#f0c860", "under": "#f8e2a0", "head": "#fbeec4", "neck": "#f8e0a0", "crown": "#fdf4d8", "cheek": "#f6d890", "throat": "#f8e0a0", "rump": "#f0b848", "vent": "#f4cc70", "thigh": "#f0c05a", "cov": "#f0c860", "covTip": "#fff6dc", "gcov": "#e8b048",
                   "gcovTip": "#fff2cc", "sec": "#e89a34", "secTip": "#fff0c4", "prim": "#e07a24", "primTip": "#ffe8a8", "wpad": "#eec25a", "tail": "#f0a83a", "tailTip": "#fff4d0", "crest": "#fff0c0", "crestT": "#ffffff"}],
           extra=rays)))


def unlisted(path):
    """the work name taken out of the catalogue again (the phoenix is no bird of the field: it goes with the unicorn)"""
    P = REPO + "assets/index.json"; L = open(P, encoding="utf-8").read().split("\n")
    open(P, "w", encoding="utf-8").write("\n".join(l for l in L if f'"creatures/{path}"' not in l)); os.remove(REPO + f"assets/creatures/{path}.json")


@sp("cormorant", B)
def darter():
    c = B.pal("#1a1c1e", "#1a1a1a", head="#6a3a20", wing="#2a2624", tail="#1c1a18", bill="#b8a070", leg="#8a7a60", neck="#7a4426", throat="#8a5030", cheek="#6a3a20", crown="#3a2418", cov="#2a2826", covTip="#d8d4c4", gcov="#242220", gcovTip="#c8c4b4",
              sec="#1e1c1a", prim="#161412", primTip="#101010", eye="#d8a030", web="#8a7a60", wht="#efece0", billLo="#c8b078", plume="#e4e0d0")
    B.make("darter", "an African darter on a snag over the water: the SNAKE-BIRD, which swims with its body sunk and only the neck out, like a snake -- a NECK as long as its body and hardly thicker than a finger, with a KINK in the middle that lets go like a spring, a tiny head drawn out into a straight DAGGER of a bill with no hook, with which it runs fish through; a white stripe down the rufous neck, black body, "
           "long silver plumes on the back, a long stiff tail; it dries its wings spread, for they let the water in. On the Nile and Africa's lakes, from India to Australia, and as the anhinga from Florida's swamps to the Amazon. Coats: African, Indian, American (the anhinga, black-necked), its female." + NOTE,
           .88, c, eye=.0135, sink=.72, socket=1.06, bill=dict(len=.135, r=.0125, droop=2, depth=1.05, prof=1.1, tipW=.12, lowTip=1.0),
           **B.M_(B.BIG, dict(mesh=[5600, 1400], focus={"head": 3}, tilt=42, trunk=[.2, .095, .088], breast=[.12, .09, .085], bc=[.09, -.01], rumpR=[.07, .055, .065],
           neck=[[.11, .13, .04], [.185, .19, .026], [.215, .27, .021], [.165, .35, .019], [.16, .43, .018], [.185, .49, .02]], head=[.205, .5], hr=[.048, .026, .025],
           tail=dict(len=.3, w=.05, n=7, ang=-60, spread=.2, camber=.1),
           fold=dict(S=[.1, .06, .088], T=[-.27, .02, .055], H=.1, w=.045, pad=B.PAD(col="@wpad", tipCol="@primTip", len=.56, out=.022, th=.028, tip=False, patches=[dict(x=.1 + .16 * i, y=.35 + .1 * (i % 2), rx=.09, ry=.05, col="@plume", paint=True) for i in range(5)])),
           tars=.055, tib=.02, legr=.0125, toes=.11, web="@web", tibia="@leg", legx=-.05, tuck="back",
           spread=dict(span=1.25, armF=.45, asp=2.7, tipC=.45, hsweep=.12, fingered=True), wing=dict(armK=1.15, th=(18, 76), rounded=True, n=B.NOTRACT),
           walk=dict(deg=20, speed=.7, flex=18), flight=dict(speed=1.0), flags={"print": "bird", "shy": 7, "peck": .4, "shore": True},
           coats=[{"name": "African darter"}, {"name": "African darter"}, {"name": "Indian darter", "neck": "#5a4a3c", "throat": "#8a7a68", "head": "#4a3c30", "cheek": "#5a4a3c"},
                  {"name": "anhinga, male", "neck": "#141414", "throat": "#141414", "head": "#141414", "cheek": "#141414", "crown": "#101010", "wht": "#1c1c1c"}, {"name": "anhinga, female", "neck": "#a88a64", "throat": "#b89a74", "head": "#a08260", "cheek": "#b09068", "crown": "#8a6e50", "wht": "#c8ac84"}],
           marks=[B.P("h", "cheekW", [-.012, -.006, .018], [.03, .005, .014], "@wht", mirror=True, k=.002, kc=.002)])))


@sp("gull", B)
def shearwater():
    c = B.pal("#4a3e36", "#f4f2ee", head="#54483e", wing="#40362e", tail="#2e2620", bill="#3a3632", leg="#d8b0a4", crown="#463a32", neck="#54483e", cheek="#6a5c50", throat="#f2f0ea", rump="#463a32", vent="#f4f2ee", thigh="#f4f2ee",
              cov="#463a32", covTip="#5a4c42", gcov="#3a302a", prim="#1e1a16", primTip="#161210", wpad="#40362e", eye="#120e0c", web="#d8b0a4", tube="#2c2826", nail="#242020")
    B.make("shearwater", "a Manx shearwater ashore: a slim seabird the size of a small crow, dark above and white below, whose long STIFF narrow wings shear the wave tops, tilting now black, now white; a thin bill hooked at its end with the two TUBE NOSTRILS on top, through which it smells its food and sneezes out the sea's salt; weak webbed legs far back, so that it shuffles on its belly to its "
           "burrow and comes only by night, wailing like a lost soul. It flies from Wales to Argentina each autumn and may live fifty years; the fat chicks were salted in barrels as mutton-birds. Coats: Manx, sooty, Cory's (larger, pale bill), storm petrel (tiny, white rump)." + NOTE,
           .36, c, eye=.02, sink=.7, socket=1.08, bill=dict(len=.092, r=.024, droop=6, depth=1.15, prof=.8, hump=.06, hook=.016, hookR=.65, tipW=.3, lowTip=.9, tip="@nail", tipAt=.78),
           **B.M_(B.BIG, dict(mesh=[4600, 1200], focus={"head": 3}, tilt=6, trunk=[.24, .115, .12], breast=[.14, .11, .11], bc=[.11, -.015], rumpR=[.08, .06, .07], neck=[[.17, .05, .08], [.22, .085, .07]], head=[.27, .11], hr=[.078, .06, .058],
           tail=dict(len=.17, w=.06, n=6, ang=0, spread=.24), fold=dict(S=[.09, .055, .1], T=[-.58, .035, .05], H=.11, w=.05, pad=B.PAD(col="@wpad", tipCol="@prim", tip=True, len=.62, h=.68, dx=.02, dy=.35, out=.034, th=.028)),
           tars=.06, tib=.015, legr=.013, toes=.12, web="@web", tibia="@leg", legx=-.07, tuck="back", spread=dict(span=2.25, armF=.5, asp=4.9, tipC=.16, hsweep=.3, pinch=.85, kink=.08), wing=dict(armK=1.3, th=(28, 80), pointed=True, tert=.38, prim=.05, n=B.NOTRACT),
           walk=dict(deg=18, speed=.8, flex=18), flight=dict(speed=1.1, beat=30), flags={"print": "bird", "shy": 6, "peck": .3, "shore": True},
           coats=[{"name": "Manx shearwater"}, {"name": "Manx shearwater"}, {"name": "sooty shearwater", "scale": 1.2, "under": "#5a4c42", "vent": "#5a4c42", "thigh": "#54483e", "throat": "#5a4c42"},
                  {"name": "Cory's shearwater", "scale": 1.35, "back": "#8a7a6a", "head": "#9a8c7c", "neck": "#9a8c7c", "crown": "#8a7c6e", "cheek": "#a89a8a", "wing": "#6a5c4e", "wpad": "#6a5c4e", "cov": "#7a6a5c", "covTip": "#9a8a7a", "gcov": "#64564a", "bill": "#e0c468", "billLo": "#e0c468", "tube": "#d0b050", "nail": "#4a443c"},
                  {"name": "storm petrel", "scale": .48, **{k: "#332c28" for k in ("under", "vent", "thigh", "throat", "cheek", "back", "head", "neck", "cov")}, "crown": "#2a2420", "wing": "#2a2420", "wpad": "#2a2420", "covTip": "#4a423a", "rump": "#f4f2ee", "leg": "#1c1816", "web": "#1c1816"}],
           marks=[B.P("h", "tubeN", [.082, .02, 0], [.022, .011, .011], "@tube", k=.003, kc=.002), B.P("m", "nape", [.12, .08, 0], [.17, .085, .17], "@back", k=.006, kc=.012)])))


if __name__ == "__main__":
    for n in sys.argv[1:] or SP:
        after, mod, f = SP[n]; fix = f(); path, sibling = "birds/" + n, "birds/" + after
        register(path, sibling); os.chdir(CG + "/sharp"); mod.finish(n)       # (the bill is laid on the field of a listed asset)
        if n == "goshawk": import bills; bills.pair(path, "upper", "lower")
        os.chdir(REPO); d = creaturefold.read(REPO + f"assets/creatures/{path}.json")
        if fix: fix(d)
        if n == "phoenix": unlisted(path); path, sibling = "monsters/phoenix", "monsters/pegasus"
        put(path, d, sibling)
