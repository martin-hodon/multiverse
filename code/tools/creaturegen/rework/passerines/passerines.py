# passerines.py [names...] -- the small standing birds that were cheap kin (a sparrow / robin / blackbird / kingfisher
#   re-coloured), each modelled for itself on nb.py's standing body plan (units: the bird's length, bill tip to tail tip),
#   with newbirds.py's helpers (PAD, crest, parrot_bill) as a library: its own build (trunk, breast, neck, head), its own
#   bill, its own tail, its own painted plumage and coats. After nb.bird writes the JSON, the bill is made the engine's
#   two-mandible `horn`s as every other bird's is (sharp/bills.py pair / chain; the budgie's hooked bill review.py's
#   parrot profile). Writes assets/creatures/birds/<name>.json whole: re-running reproduces it.
#     python3 code/tools/creaturegen/rework/passerines/passerines.py [names]      (none: all of them)
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); CG = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [CG + "/birds", CG + "/sharp"]
import nb, nbwing
from nb import pal, _rot
from newbirds import PAD, M_, SMALL, MED, NOTRACT, crest, both, parrot_bill

SP = {}
def sp(f): SP[f.__name__.replace("_", "-")] = f; return f
BILL = {}   # name -> how its bill becomes horns: "pair" (two tubes), "chain" (a blade chain), "parrot"

def base(**kw):
    """a small songbird's defaults (the sparrow's / robin's close-range settings: eyes set in, the head meshed finer)"""
    d = M_(SMALL, dict(eye=.016, sink=.7, socket=1.08, mesh=[5200, 1000], focus={"head": 3},
                       spread=dict(span=1.5, armF=.36, asp=2.0, tipC=.55, hsweep=.15), wing=dict(n=NOTRACT)))
    return M_(d, kw)

def spots(pre, centre, radii, dirs, r, col, bone="body", tilt=None, asp=1.0):
    """paint spots on the body: from inside `centre` (body units, tilted with the trunk) along each of `dirs` (body frame,
       the trunk's tilt applied) out to the skin, a small round dab of `col` there, mirrored"""
    def ex(B, M, R, u, sh):
        out = []
        for i, d in enumerate(dirs):
            t = tilt if tilt is not None else 0
            dd = _rot([d[0] * radii[0], d[1] * radii[1], d[2] * radii[2]], 0)
            frm = B([centre[0], centre[1], 0]); q = _rot(dd, T_[0]); q = [q[0], q[1], dd[2]]
            rr = (r[i] if isinstance(r, (list, tuple)) else r) * u
            d_ = nbwing.paint(sh, "%s%d" % (pre, i), frm, q, rr * asp, rr, rr * .9, col, bone=bone, k=rr * .2, kc=rr * .25, mirror=abs(d[2]) > .05)
            d_["op"] = "paint"   # (colour only: an added dab stood proud as a lump on the breast's outline)
            out.append(d_)
        return out
    return ex
T_ = [0]   # (the current bird's tilt, for spots())

def ring(n, a0, a1, el, sw=0):
    """directions on the breast: n of them from angle a0 to a1 (deg, 0 forward, 90 down) at elevation `el` toward the side"""
    out = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / max(1, n - 1) + (sw * ((i % 2) - .5)))
        out.append([math.cos(a) * math.cos(math.radians(el)), -math.sin(a) * math.cos(math.radians(el)), math.sin(math.radians(el))])
    return out

def cocked(trunk, tail, tilt):
    """post(): a COCKED tail's rows put back on the rump. nb.py settles the fan out of the body along the tail's own up --
       for a tail held near upright that is forward, and it slid the fan's root up over the back to the head. Here each
       row's root is back where the body plan put it (inside the rump; the root pass sinks it) and its tip the tail's
       length out along its own angle"""
    def post(B, M, R, u, sh):
        fe = next(s_ for s_ in sh if s_.get("id") == "tail"); k = len(fe["rows"])
        for i, r_ in enumerate(fe["rows"]):
            s_ = 1 - 2 * i / (k - 1)
            a = B([-trunk[0] * .85, trunk[1] * .2, s_ * tail["w"] * .8])
            d = _rot(_rot([-1, 0, s_ * tail["spread"]], tail["ang"]), tilt); n_ = math.sqrt(sum(x * x for x in d))
            r_["at"] = a; r_["to"] = [round(a[j] + d[j] / n_ * tail["len"] * u, 4) for j in range(3)]
        return []
    return post

def chainx(*fs):
    """several extra(B, M, R, u, sh) as one (each sees the shapes the earlier ones made)"""
    def ex(B, M, R, u, sh):
        out = []
        for f in fs:
            got = f(B, M, R, u, sh + out) if f.__code__.co_argcount == 5 else f(B, M, R, u)
            out += got
        return out
    return ex

def P(*a, **o): o.setdefault("op", "paint"); o.setdefault("k", .004); o.setdefault("kc", .003); return tuple(a) + (o,)

def make(name, about, L, c, how="pair", **kw):
    T_[0] = kw.get("tilt", 20)
    BILL[name] = (how, dict(kw.get("bill", {})), L)
    kw.setdefault("coats", [{"name": name.replace("-", " ")}])
    return nb.bird(name, about, L, c, **kw)

# =====================================================================================================================
# THE FINCHES -- the stout cone of a seed-eater's bill, a round head, a notched tail
# =====================================================================================================================
@sp
def canary():
    # the domestic canary: a small round finch, the stubby pale cone of a bill, a short notched tail; yellow all over in the
    # common form, the wild form green-yellow streaked brown on the back; red-factor and white coats
    c = pal("#e6c42c", "#f4d848", head="#f2d23c", wing="#d8b42a", tail="#c8a426", bill="#e8cfb4", leg="#e2b6a6",
            cheek="#f4da4c", throat="#f6dc50", gcovTip="#f2dc70", primTip="#bc9a24", secTip="#e8cc58", eye="#100a08", rump="#ecd040")
    coats = [{"name": "yellow canary"},
             {"name": "red-factor canary", **{k: "#e8843a" for k in ("back", "rump", "neck", "head", "crown", "cheek")}, **{k: "#f0944a" for k in ("under", "vent", "throat", "thigh")},
              **{k: "#d8743a" for k in ("cov", "covTip", "gcov", "sec", "secTip", "wpad", "tail", "tailTip", "prim")}, "gcovTip": "#f0a060", "primTip": "#c0602e"},
             {"name": "white canary", **{k: "#f4f2ea" for k in ("back", "rump", "neck", "head", "crown", "cheek", "under", "vent", "throat", "thigh")},
              **{k: "#e8e6dc" for k in ("cov", "covTip", "gcov", "gcovTip", "sec", "secTip", "wpad", "tail", "tailTip", "prim", "primTip")}},
             {"name": "wild canary", "back": "#8a9a3a", "rump": "#c8c040", "neck": "#a8b040", "head": "#c0c44a", "crown": "#a8ac40", "cheek": "#d0cc50",
              "under": "#e0d050", "vent": "#e8e0a0", "throat": "#e0d050", "cov": "#6a6a34", "covTip": "#8a8a40", "gcov": "#5a5a30", "gcovTip": "#c8c060",
              "sec": "#4e4a2a", "secTip": "#a8a060", "wpad": "#62622e", "tail": "#4a4628", "tailTip": "#4a4628", "prim": "#3e3a24", "primTip": "#3a3622", "streak": "#4a4428"}]
    make("canary", "a canary: a small round finch -- the domestic bird yellow all over, a little paler beneath and deeper on the wing, the short stubby pinkish-horn cone of a bill, a round head with a dark bead of an eye, a short notched tail; pink legs. Coats: yellow, red-factor orange, white, and the wild form green-yellow streaked brown on the back. (rework/passerines/passerines.py)",
         .125, dict(c, streak=c["back"]), coats=coats, **base(tilt=24, trunk=[.2, .135, .13], breast=[.135, .13, .12], bc=[.09, -.01],
         neck=[[.11, .06, .085], [.16, .1, .078]], head=[.2, .15], hr=[.088, .08, .076],
         bill=dict(len=.068, r=.034, droop=10, depth=1.25),
         tail=dict(len=.34, w=.07, n=5, ang=-10, spread=.3, lens=[1.06, 1.0, .9, 1.0, 1.06]),
         tars=.12, legr=.009,
         fold=dict(pad=PAD(col="@wpad", tipCol="@primTip", patches=[dict(x=.4, y=.55, rx=.05, ry=.45, col="@gcovTip", rot=10, paint=True)])),
         marks=[("b", "streak1", [-.04, .125, .05], [.07, .008, .012], "@streak", {"k": .005, "mirror": True}),
                ("b", "streak2", [-.1, .115, .035], [.06, .007, .012], "@streak", {"k": .005, "mirror": True})]))

@sp
def goldfinch():
    # the European goldfinch: a slim finch with a long, sharply pointed ivory cone of a bill; the bright red face round
    # the bill, the head banded black and white (black crown and a black bar down behind the white cheek), the buff-brown
    # back and breast sides, the black wing crossed by a broad golden bar, the black tail spotted white
    c = pal("#a8805a", "#f0ebe2", head="#f2eee6", wing="#141414", tail="#161616", bill="#ecdcc4", leg="#d8b0a4",
            red="#c81e24", blk="#121212", wht="#f4f2ec", gold="#f2c81e", buff="#b8916a", cheek="#f4f2ec", throat="#f4f0ea",
            cov="#141414", gcovTip="#f2c81e", primTip="#141414", tailTip="#2a2a2a", rump="#e8e2d6", eye="#0e0a08")
    coats = [{"name": "goldfinch"}, {"name": "goldfinch juvenile", "red": "#b89a78", "blk": "#a8906e", "head": "#b8a080", "cheek": "#c8b496", "crown": "#a8906e", "throat": "#d8ccb8"}]
    make("goldfinch", "a European goldfinch: a slim little finch with the long sharp ivory cone of a bill -- the crimson face round it, the head pied black and white (the black crown and a black bar down behind the white cheeks), warm buff-brown back and breast sides, white belly; the black wing crossed by a broad golden-yellow bar, white tips to the black flight feathers and tail. (rework/passerines/passerines.py)",
         .125, c, coats=coats, **base(tilt=22, trunk=[.2, .12, .118], breast=[.125, .118, .11], bc=[.09, -.01],
         neck=[[.11, .06, .08], [.16, .1, .072]], head=[.2, .15], hr=[.084, .074, .07],
         bill=dict(len=.1, r=.03, droop=4, depth=1.15),
         tail=dict(len=.34, w=.07, n=5, ang=-10, spread=.3, lens=[1.07, 1.0, .9, 1.0, 1.07]),
         tars=.12, legr=.009,
         fold=dict(pad=PAD(col="@cov", tipCol="@cov", patches=[dict(x=.5, y=.6, rx=.26, ry=.15, col="@gold", rot=-4, paint=True),
                                                               dict(x=.86, y=.62, rx=.03, ry=.1, col="@wht", paint=True), dict(x=.95, y=.62, rx=.03, ry=.1, col="@wht", paint=True)])),
         marks=[P("h", "face", [.08, -.0, 0], [.05, .06, .08], "@red"),
                P("h", "cap", [-.02, .062, 0], [.07, .035, .06], "@blk", rot=-8),
                P("h", "earBar", [-.055, -.015, .05], [.028, .075, .04], "@blk", mirror=True, rot=-10),
                P("b", "flankBuff", [.0, -.03, .085], [.16, .07, .06], "@buff", mirror=True, k=.03, kc=.02),
                P("b", "breastBand", [.11, -.02, 0], [.05, .06, .13], "@buff", k=.03, kc=.02)]))

@sp
def bullfinch():
    # the Eurasian bullfinch cock: plump and bull-necked, the head big and round on hardly any neck, the bill a short,
    # thick, round-ended black stub; the glossy black cap down to the chin round the bill, rose-red cheeks and breast, the
    # blue-grey back, the black wing with its broad pale-grey bar, the white rump over the black tail
    c = pal("#8c8a90", "#e2564e", head="#e2564e", neck="#8c8a90", wing="#16161a", tail="#141418", bill="#18181a", leg="#5a4a48",
            blk="#121214", crown="#121214", red="#e2564e", cheek="#e2564e", throat="#e2564e", vent="#f0ece6", thigh="#d8d0c8", rump="#f4f2ee",
            cov="#16161a", gcovTip="#c8c6c4", tert="#16161a", primTip="#0e0e10", eye="#0c0808", wht="#f4f2ee")
    coats = [{"name": "bullfinch cock"},
             {"name": "bullfinch hen", "under": "#b0a08e", "red": "#a89480", "cheek": "#a89480", "throat": "#a89480", "head": "#a89480", "back": "#8a7e72", "neck": "#8a7e72"}]
    make("bullfinch", "a Eurasian bullfinch cock: plump and bull-necked, the big round head on almost no neck, the short thick rounded black bill; the glossy black cap from the nape down round the bill to the chin, rose-red cheeks and breast, blue-grey back, black wings with the broad pale-grey bar, the white rump and vent, the black tail. Coats: cock, the hen buff-brown below. (rework/passerines/passerines.py)",
         .16, c, coats=coats, **base(tilt=26, trunk=[.2, .14, .14], breast=[.14, .14, .13], bc=[.085, -.01],
         neck=[[.1, .065, .095], [.14, .1, .09]], head=[.18, .145], hr=[.096, .088, .086],
         bill=dict(len=.058, r=.04, droop=16, curve=14, depth=1.35),
         tail=dict(len=.32, w=.075, n=5, ang=-8, spread=.25),
         tars=.11, legr=.01,
         fold=dict(pad=PAD(col="@cov", tipCol="@primTip", patches=[dict(x=.3, y=.5, rx=.06, ry=.6, col="@gcovTip", rot=10, paint=True)])),
         marks=[P("h", "cap", [-.005, .045, 0], [.115, .075, .105], "@blk", rot=-12),
                P("h", "mask", [.085, -.02, 0], [.04, .055, .065], "@blk"),
                P("h", "nape", [-.09, -.02, 0], [.04, .07, .09], "@back", k=.012, kc=.01),
                P("b", "ventW", [-.13, -.07, 0], [.08, .06, .09], "@vent", k=.02, kc=.008),
                P("b", "rumpW", [-.16, .06, 0], [.05, .05, .06], "@rump", k=.01)]))

@sp
def chaffinch():
    # the chaffinch cock: a slim, long-tailed finch, the bill a neat grey-blue cone; the slate-blue crown and nape, the
    # rusty-pink face and breast, the chestnut back, the green rump; black wings with a big white shoulder patch and a
    # second white bar, the white outer tail feathers
    c = pal("#8a5e44", "#d4927c", head="#c8866e", wing="#1c1c1e", tail="#2a2a2c", bill="#7a8896", leg="#a88a80",
            cheek="#d08a72", throat="#d89480", crown="#5e7290", neck="#7a8a9c", rump="#7a9a50", vent="#ece2da", thigh="#d8c4b8",
            cov="#1c1c1e", wht="#f2f0ea", gcovTip="#f2f0ea", primTip="#141416", tailTip="#3a3a3c", eye="#0e0a08", nape="#6a7c94")
    coats = [{"name": "chaffinch cock"},
             {"name": "chaffinch hen", "back": "#8a8462", "head": "#8a8870", "crown": "#7e7c66", "neck": "#8a8870", "nape": "#8a8870", "cheek": "#a8a088",
              "under": "#c8c0aa", "throat": "#cdc4ae", "rump": "#8a9a5a", "bill": "#9a9488", "billLo": "#9a9488"}]
    make("chaffinch", "a chaffinch cock: a slim finch with a longish tail and a neat blue-grey cone of a bill -- the slate-blue crown and nape, the rusty-pink face and breast, the chestnut back, the green rump; black wings with the big white shoulder patch and the white bar behind it, the white outer tail feathers. Coats: cock, hen (olive-grey). (rework/passerines/passerines.py)",
         .15, c, coats=coats, **base(tilt=20, trunk=[.2, .12, .115], breast=[.125, .115, .108], bc=[.09, -.01],
         neck=[[.11, .06, .078], [.16, .1, .07]], head=[.2, .148], hr=[.08, .072, .068],
         bill=dict(len=.08, r=.03, droop=6, depth=1.15),
         tail=dict(len=.4, w=.07, n=5, ang=-10, spread=.28, lens=[1.05, 1.0, .92, 1.0, 1.05]),
         tars=.12, legr=.009,
         fold=dict(pad=PAD(col="@cov", tipCol="@primTip", patches=[dict(x=.08, y=.3, rx=.12, ry=.32, col="@wht", paint=True),
                                                                 dict(x=.36, y=.58, rx=.04, ry=.55, col="@wht", rot=8, paint=True)])),
         marks=[P("h", "capBlue", [-.02, .045, 0], [.085, .045, .075], "@crown", rot=-10, k=.008, kc=.006),
                P("h", "napeBlue", [-.075, -.01, 0], [.045, .075, .08], "@nape", k=.01, kc=.008),
                P("b", "backC", [-.02, .1, 0], [.14, .05, .08], "@back", k=.02, kc=.01)]))

@sp
def hawfinch():
    # the hawfinch: a bull-headed, short-tailed finch built round the MASSIVE conical bill that cracks cherry stones; the
    # bill steel-blue (horn in winter); orange-brown head, the grey collar on the nape, the black bib and lores round the
    # bill; rich brown back, the blue-black wings with a broad white shoulder bar, the short tail tipped white
    c = pal("#7a4e30", "#c8988a", head="#c27a44", wing="#1a1c2a", tail="#7a5038", bill="#6c7c92", leg="#c49a8a",
            crown="#b87240", cheek="#c88050", throat="#141414", neck="#9a9aa0", nape="#9a9aa0", blk="#141414", wht="#f0ece4", grey="#9a9aa0",
            cov="#1a1c2a", gcovTip="#e8e4dc", primTip="#1a1c2a", tailTip="#8a5a40", rump="#a87a50", eye="#2a1810", vent="#ece4dc", thigh="#c49a8a")
    coats = [{"name": "hawfinch"}, {"name": "hawfinch (winter bill)", "bill": "#d8c0a0", "billLo": "#d8c0a0"},
             {"name": "hawfinch hen", "head": "#a88a68", "crown": "#9a7e5e", "cheek": "#b09272", "under": "#b8a090", "back": "#7a5e44"}]
    make("hawfinch", "a hawfinch: a big-headed, bull-necked, short-tailed finch built round the massive conical steel-blue bill -- orange-brown head, the grey collar round the nape, the black bib and the black round the bill's base, rich brown back, pinkish-buff below; blue-black wings with the broad white shoulder bar, the short tail tipped white; pink legs. Coats: cock, the winter bill horn-coloured, hen. (rework/passerines/passerines.py)",
         .175, c, coats=coats, **base(tilt=18, trunk=[.2, .13, .13], breast=[.13, .125, .12], bc=[.085, -.01],
         neck=[[.1, .065, .1], [.14, .1, .095]], head=[.19, .15], hr=[.105, .095, .092],
         bill=dict(len=.13, r=.058, droop=8, depth=1.35),
         tail=dict(len=.24, w=.075, n=5, ang=-6, spread=.3, band={"f0": .78, "f1": 1.0, "col": "#f0ece4"}),
         tars=.1, legr=.011,
         fold=dict(pad=PAD(col="@cov", tipCol="@primTip", patches=[dict(x=.3, y=.4, rx=.09, ry=.42, col="@wht", rot=12, paint=True),
                                                                 dict(x=.62, y=.6, rx=.18, ry=.36, col="#2e3446", paint=True)])),
         marks=[P("h", "bib", [.06, -.075, 0], [.035, .04, .04], "@blk"),
                P("h", "lore", [.09, -.005, .035], [.02, .03, .02], "@blk", mirror=True),
                P("h", "collar", [-.08, -.01, 0], [.035, .09, .1], "@grey", k=.012, kc=.008)]))

@sp
def bunting():
    # the yellowhammer: a long-tailed bunting, the bill a small grey cone; the cock's head and underparts bright lemon
    # yellow, a few olive streaks on crown and cheek, the breast washed and the flanks streaked chestnut; the back
    # chestnut streaked black, the rump plain rufous; white edges to the dark tail
    c = pal("#a86a3c", "#f0d034", head="#f2d43a", wing="#7a5236", tail="#4a3a2e", bill="#7a7c84", leg="#c8a090",
            crown="#e8c830", cheek="#f0d03a", throat="#f4d83c", rump="#b8643a", streak="#3a2a1e", chest="#b8743e", olive="#8a8a3a",
            cov="#8a5a38", gcovTip="#d8b890", secTip="#c09060", primTip="#3e3226", tailTip="#5a4a3a", eye="#0e0a08")
    coats = [{"name": "yellowhammer cock"},
             {"name": "yellowhammer hen", "head": "#c8b25a", "crown": "#a89a4e", "cheek": "#c0aa5a", "throat": "#dcc65a", "under": "#d8c25a", "chest": "#a8805a", "olive": "#7a704a"}]
    make("bunting", "a yellowhammer, the commonest bunting: a slim long-tailed seed-eater with a small grey cone of a bill -- the cock's head and underparts bright lemon yellow with a few olive streaks over the crown and through the cheek, the breast washed chestnut and the flanks streaked, the back chestnut streaked black, the plain rufous rump, white edges to the long dark tail. Coats: cock, hen. (rework/passerines/passerines.py)",
         .165, c, coats=coats, **base(tilt=18, trunk=[.2, .115, .11], breast=[.12, .11, .104], bc=[.09, -.01],
         neck=[[.11, .06, .074], [.16, .1, .066]], head=[.2, .148], hr=[.076, .068, .064],
         bill=dict(len=.07, r=.028, droop=8, depth=1.2),
         tail=dict(len=.44, w=.065, n=5, ang=-8, spread=.26, lens=[1.04, 1.0, .94, 1.0, 1.04]),
         tars=.12, legr=.0085,
         fold=dict(pad=PAD(col="@cov", tipCol="@primTip", patches=[dict(x=.4, y=.55, rx=.05, ry=.5, col="@gcovTip", rot=10, paint=True),
                                                                 dict(x=.68, y=.58, rx=.25, ry=.4, col="#5a4030", paint=True)])),
         marks=[P("h", "crownS", [-.0, .055, .02], [.05, .012, .012], "@olive", mirror=True, rot=-6),
                P("h", "earS", [-.02, -.012, .055], [.04, .01, .02], "@olive", mirror=True, rot=-12),
                P("h", "mous", [.02, -.045, .05], [.035, .008, .02], "@olive", mirror=True, rot=-20),
                P("b", "chestBand", [.17, .0, 0], [.07, .065, .13], "@chest", k=.02, kc=.015),
                ("b", "streak1", [-.03, .11, .045], [.08, .008, .012], "@streak", {"k": .005, "mirror": True}),
                ("b", "streak2", [-.09, .1, .03], [.06, .007, .012], "@streak", {"k": .005, "mirror": True})],
         extra=spots("flankS", [.0, -.02], [.2, .12, .12], [[.35, -.3, .9], [.1, -.35, .93], [-.15, -.3, .94], [.25, -.6, .76], [0, -.62, .78]],
                     .012, "@chest")))

@sp
def zebra_finch():
    # the zebra finch cock: a tiny Australian grassfinch, the big coral-red cone of a bill; the grey head, the orange cheek
    # patch, the black tear-stripe under the eye with white before it; the throat and upper breast finely barred black and
    # white, the black breast bar, the chestnut flanks spotted white; the tail barred black and white
    c = pal("#8a8682", "#f0ebe2", head="#8a8a8e", wing="#7a726a", tail="#1c1c1c", bill="#e04a2a", leg="#e88a6a",
            cheek="#e8843a", orange="#e8843a", blk="#141414", wht="#f4f2ee", chest="#b8643a", throat="#cfcfcf", grey="#9a9a9e",
            rump="#f2f0ea", gcovTip="#8a8278", primTip="#5a524a", tailTip="#3a3a3a", eye="#5a1a10")
    coats = [{"name": "zebra finch cock"},
             {"name": "zebra finch hen", "orange": "#8a8a8e", "cheek": "#8a8a8e", "chest": "#ece6dc", "throat": "#9a9a9e", "blk": "#9a9a9e", "bill": "#e88a4a", "billLo": "#e88a4a"},
             {"name": "white zebra finch", **{k: "#f4f2ee" for k in ("back", "head", "crown", "cheek", "orange", "throat", "chest", "grey", "neck", "cov", "covTip", "gcov", "gcovTip", "sec", "secTip", "wpad", "prim", "primTip")},
              "blk": "#f4f2ee", "tail": "#f0eeea", "tailTip": "#f0eeea"}]
    make("zebra-finch", "a zebra finch cock: a tiny grassfinch with the big coral-red cone of a bill -- the grey head, the orange cheek patch, the black tear-stripe down from the eye with the white before it, the throat and upper breast finely barred black and white over a black breast bar, the chestnut flanks spotted white, the white belly; the short tail barred black and white; orange legs. Coats: cock, hen (plain grey, no cheek or flanks), the white cage form. (rework/passerines/passerines.py)",
         .1, c, coats=coats, **base(tilt=20, cell=.0012, trunk=[.2, .13, .125], breast=[.13, .125, .118], bc=[.09, -.01],
         neck=[[.11, .06, .085], [.16, .1, .08]], head=[.2, .15], hr=[.09, .082, .078],
         bill=dict(len=.09, r=.04, droop=10, depth=1.3),
         tail=dict(len=.3, w=.07, n=5, ang=-12, spread=.22, bars={"n": 5, "dark": .85}),
         tars=.12, legr=.011,
         fold=dict(pad=PAD(col="@wpad", tipCol="@primTip")),
         marks=[P("h", "cheekO", [.0, -.02, .06], [.035, .03, .03], "@orange", mirror=True),
                P("h", "tear", [.04, -.035, .05], [.007, .03, .025], "@blk", mirror=True, rot=-12),
                P("h", "lore", [.07, -.01, .04], [.012, .025, .025], "@wht", mirror=True),
                P("h", "breastBar", [.0, -.13, 0], [.07, .014, .1], "@blk", k=.003),
                P("b", "backG", [-.03, .09, 0], [.17, .05, .1], "@back", k=.02, kc=.012),
                P("b", "flank", [-.02, -.06, .09], [.12, .045, .06], "@chest", mirror=True, k=.008)] +
               [P("h", "zbar%d" % i, [.02 - .005 * i, -.07 - .014 * i, 0], [.06, .0035, .07], "@blk", k=.0015, kc=.001) for i in range(4)],
         extra=spots("fspot", [-.02, -.02], [.2, .13, .125], [[.15, -.5, .85], [-.05, -.5, .86], [.05, -.65, .75], [-.15, -.62, .77], [.2, -.66, .72]], .011, "@wht")))

# =====================================================================================================================
# THE GROUND BIRDS OF OPEN COUNTRY -- slim, streaked, the thin bill of an insect-eater
# =====================================================================================================================
@sp
def pipit():
    # the meadow pipit: slim and wagtail-like, a thin straight bill, a long tail with white outer feathers; olive-brown
    # above streaked darker, buff-white below, the breast and flanks thickly streaked in dark lines, pink legs with the
    # long hind claw
    c = pal("#8a7c58", "#e2d6bc", head="#8a7c58", wing="#7a6a4a", tail="#4a4232", bill="#5a4a3a", leg="#d8a898",
            cheek="#9a8c6a", throat="#ece2cc", streak="#3a3020", super="#d8ccae", billLo="#c8a888",
            gcovTip="#d8c8a6", secTip="#c0aa82", primTip="#3e3426", tailTip="#4a4232", eye="#0e0a08")
    make("pipit", "a meadow pipit: a slim, long-tailed little ground bird of rough grass, a thin straight bill -- olive-brown above with dark streaks, a pale eyebrow, buff-white beneath with the breast and flanks thickly streaked in dark lines, white outer tail feathers, pink legs with the long hind claw. (rework/passerines/passerines.py)",
         .145, c, **base(tilt=14, trunk=[.2, .105, .1], breast=[.12, .1, .095], bc=[.09, -.01],
         neck=[[.12, .055, .066], [.17, .09, .058]], head=[.21, .13], hr=[.07, .062, .058],
         bill=dict(len=.085, r=.018, droop=4),
         tail=dict(len=.44, w=.06, n=5, ang=-6, spread=.2),
         tars=.15, legr=.0085, toes=.11,
         fold=dict(pad=PAD(col="@wpad", tipCol="@primTip", patches=[dict(x=.38, y=.55, rx=.04, ry=.5, col="@gcovTip", rot=10, paint=True),
                                                                   dict(x=.25, y=.3, rx=.04, ry=.35, col="@gcovTip", rot=10, paint=True)])),
         marks=[P("h", "supercil", [.02, .03, .05], [.045, .01, .025], "@super", mirror=True, rot=-6),
                ("b", "streak1", [-.03, .1, .04], [.08, .007, .01], "@streak", {"k": .005, "mirror": True}),
                ("b", "streak2", [-.09, .09, .025], [.06, .006, .01], "@streak", {"k": .005, "mirror": True}),
                ("h", "crownS", [-.01, .055, .015], [.045, .006, .008], "@streak", {"k": .003, "mirror": True})],
         extra=spots("bst", [.07, -.01], [.14, .11, .1],
                     ring(7, 5, 70, 22, 8) + ring(6, 15, 80, 48, 8) + ring(5, 30, 85, 70, 8), [.009] * 18, "@streak", asp=1.8)))

@sp
def lark():
    # the skylark: a stocky streaked brown ground bird, bigger than a pipit, with a stout bill, a short blunt crest it
    # raises, a pale eyebrow; the breast streaked across a buff band, white below; the white outer tail feathers, the long
    # hind claw
    c = pal("#9a8058", "#e8dcc6", head="#9a8058", wing="#8a7050", tail="#5a4a36", bill="#8a7a62", leg="#c8a088",
            cheek="#a88c64", throat="#efe6d6", streak="#3e3020", super="#dccaa8", chest="#d8c09a",
            gcovTip="#d8c4a0", secTip="#c8b088", primTip="#4a3e2c", tailTip="#5a4a36", crestC="#8a7050", crestTip="#5a4a36", eye="#0e0a08")
    hc, hr = [.205, .135], [.078, .07, .066]
    make("lark", "a skylark: a stocky streaked sandy-brown ground bird, larger than a pipit, with a stoutish bill and the short blunt crest it raises -- a pale eyebrow, the buff breast streaked dark, white below, the folded wing with pale-edged coverts, white outer tail feathers. (rework/passerines/passerines.py)",
         .18, c, **base(tilt=14, trunk=[.2, .118, .115], breast=[.125, .112, .108], bc=[.09, -.015],
         neck=[[.12, .06, .074], [.165, .095, .066]], head=hc, hr=hr,
         bill=dict(len=.08, r=.026, droop=6, depth=1.1),
         tail=dict(len=.38, w=.065, n=5, ang=-6, spread=.25),
         tars=.12, legr=.0095, toes=.11,
         fold=dict(pad=PAD(col="@wpad", tipCol="@primTip", patches=[dict(x=x_, y=.42, rx=.018, ry=.34, col="@gcovTip", rot=12, paint=True) for x_ in (.24, .36)] +
                                                                  [dict(x=.6, y=.55, rx=.2, ry=.3, col="#6a5438", paint=True)])),
         marks=[P("h", "supercil", [.015, .03, .045], [.045, .01, .025], "@super", mirror=True, rot=-6),
                P("b", "chest", [.17, .0, 0], [.07, .07, .13], "@chest", k=.02, kc=.015),
                ("b", "streak1", [-.03, .11, .045], [.08, .008, .012], "@streak", {"k": .005, "mirror": True}),
                ("b", "streak2", [-.09, .1, .03], [.06, .007, .012], "@streak", {"k": .005, "mirror": True}),
                ("h", "crownS", [-.0, .055, .018], [.045, .006, .008], "@streak", {"k": .003, "mirror": True})],
         extra=chainx(crest(hc, hr, [.2, .4, .6, .8], [55, 64, 72, 80], [.07, .085, .085, .07], .02, "@crestC", "@crestTip", curve=.1, outline="round", roll=60),
                      spots("bst", [.08, -.01], [.13, .11, .105], ring(6, 0, 50, 20, 8) + ring(5, 10, 55, 45, 8), .009, "@streak", asp=1.7))))

@sp
def nuthatch():
    # the Eurasian nuthatch: a short-tailed, big-headed, neckless climber built like a wedge, the long straight chisel of a
    # bill; blue-grey above, the black stripe through the eye, white cheeks and throat, orange-buff below deepening to
    # chestnut on the flanks; it stands low and horizontal
    c = pal("#6a7c90", "#e0b088", head="#6a7c90", wing="#5e6e80", tail="#5a6a7a", bill="#3a3a40", leg="#b09078",
            cheek="#f2eee6", throat="#f4f0ea", blk="#141414", chest="#b8643a", billLo="#6a6a70", wht="#f2eee6",
            gcovTip="#6a7c90", primTip="#3a3e44", tailTip="#2a2a2e", eye="#0e0a08", vent="#f0ece4")
    make("nuthatch", "a Eurasian nuthatch: a compact, short-tailed, neckless climber shaped like a wedge, the big head running straight into the long chisel of a bill -- blue-grey above, the bold black stripe through the eye to the nape, white cheeks and throat, orange-buff below deepening to chestnut on the flanks, white spots under the tail; it stands low and horizontal on strong toes. (rework/passerines/passerines.py)",
         .14, c, how="chain", coats=[{"name": "nuthatch"}, {"name": "nuthatch (northern, white-bellied)", "under": "#ece6dc", "vent": "#ece6dc", "thigh": "#e8e0d4"}], **base(tilt=6, trunk=[.2, .12, .12], breast=[.13, .118, .114], bc=[.08, -.005],
         neck=[[.1, .03, .095], [.15, .05, .092]], head=[.205, .07], hr=[.1, .085, .084],
         bill=dict(len=.16, r=.024, droop=1, depth=1.0, comp=.75, blade=True, taper=1.0, tipK=.96, lowK=.8, minR=.0005, wTip=.85),
         tail=dict(len=.2, w=.07, n=5, ang=-2, spread=.3),
         tars=.08, legr=.0105, toes=.12,
         fold=dict(pad=PAD(col="@wpad", tipCol="@primTip")),
         marks=[P("h", "stripe", [-.005, .012, .06], [.13, .019, .045], "@blk", mirror=True, rot=-4),
                P("h", "cheekW", [.03, -.03, .05], [.07, .032, .05], "@wht", mirror=True, k=.006),
                P("b", "flankC", [-.08, -.06, .07], [.11, .05, .06], "@chest", mirror=True, k=.02, kc=.015),
                P("b", "ventW", [-.17, -.05, .05], [.012, .012, .012], "@vent", mirror=True)]))

@sp
def wallcreeper():
    # the wallcreeper: a butterfly of the cliffs -- a grey, short-tailed creeper with the long, thin, down-curved bill;
    # ash-grey, the throat black in summer; its broad rounded wings flashed crimson along the coverts, black beyond with
    # white spots; it sits flattened against the rock, horizontal
    c = pal("#8c9096", "#5c5e62", head="#9a9ea4", wing="#1c1c1e", tail="#1a1a1c", bill="#141414", leg="#1c1c1e",
            throat="#141414", cheek="#9a9ea4", crimson="#d0283e", wht="#f2f0ec", blk="#141414",
            cov="#d0283e", gcovTip="#d0283e", primTip="#141416", tailTip="#2a2a2a", eye="#0c0808", vent="#3a3c40")
    coats = [{"name": "wallcreeper (summer)"}, {"name": "wallcreeper (winter)", "throat": "#e8e6e2"}]
    make("wallcreeper", "a wallcreeper: a grey, short-tailed rock-climber with the long, thin, down-curved bill -- ash-grey above, darker grey below, the throat black in summer (white in winter); the broad rounded wings flashed crimson along their coverts and black beyond, spotted white on the flight feathers, the short black tail tipped white; slender black legs; it sits flattened against the rock. (rework/passerines/passerines.py)",
         .165, c, coats=coats, **base(tilt=8, trunk=[.19, .1, .1], breast=[.12, .1, .095], bc=[.08, -.01],
         neck=[[.11, .045, .07], [.155, .07, .064]], head=[.2, .1], hr=[.074, .066, .062],
         bill=dict(len=.24, r=.016, droop=8, curve=22),
         tail=dict(len=.22, w=.07, n=5, ang=-2, spread=.3),
         tars=.1, legr=.008, toes=.11,
         fold=dict(S=[.1, .06, .11], T=[-.25, .0, .06], H=.12, pad=PAD(col="@cov", tipCol="@primTip",
                   patches=[dict(x=.68, y=.5, rx=.3, ry=.48, col="@blk", paint=True), dict(x=.7, y=.55, rx=.035, ry=.1, col="@wht", paint=True),
                            dict(x=.82, y=.5, rx=.035, ry=.1, col="@wht", paint=True)])),
         marks=[P("h", "throatB", [.03, -.06, 0], [.05, .035, .05], "@throat", k=.006)]))

@sp
def wagtail():
    # the white wagtail: slender, long-legged, the long black tail with white outer feathers forever wagging, held
    # level; a thin black bill; grey back, the black crown, nape and bib, the white forehead and face, white below; the
    # black wings edged white, two thin white bars
    c = pal("#8a8e94", "#f4f2ee", head="#f4f2ee", wing="#2a2a2e", tail="#141414", bill="#141414", leg="#1c1c1e",
            blk="#141414", wht="#f4f2ee", cheek="#f4f2ee", throat="#141414", crown="#f4f2ee", neck="#1c1c1e",
            cov="#3a3a3e", gcovTip="#f2f0ec", secTip="#e8e6e2", primTip="#1a1a1c", tailTip="#141414", eye="#0e0a08")
    coats = [{"name": "white wagtail"},
             {"name": "pied wagtail", "back": "#1c1c1e", "rump": "#1c1c1e", "neck": "#1c1c1e"},
             {"name": "grey wagtail", "back": "#6e7880", "under": "#f0d840", "vent": "#f4dc44", "thigh": "#ecd640", "blk": "#6e7880", "throat": "#f0eee8",
              "wht": "#f0eee8", "cheek": "#6e7880", "head": "#6e7880", "crown": "#6e7880", "rump": "#c8c040", "leg": "#c8a898"}]
    make("wagtail", "a white wagtail: slender and long-legged, the very long black tail with white outer feathers held level and wagging -- the grey back, the black crown, nape and bib, the white forehead and face, white below; black wings with white edges and two thin white bars; the thin black bill, black legs. Coats: white wagtail, pied (black-backed), grey wagtail (grey above, lemon below). (rework/passerines/passerines.py)",
         .19, c, coats=coats, **base(tilt=10, trunk=[.18, .095, .092], breast=[.11, .092, .088], bc=[.08, -.01],
         neck=[[.11, .05, .064], [.155, .085, .056]], head=[.195, .12], hr=[.068, .06, .056],
         bill=dict(len=.07, r=.017, droop=3),
         tail=dict(len=.52, w=.05, n=5, ang=-4, spread=.1, lens=[.96, 1.0, 1.0, 1.0, .96]),
         tars=.15, legr=.0075, toes=.1,
         fold=dict(pad=PAD(col="@cov", tipCol="@primTip", patches=[dict(x=.3, y=.4, rx=.022, ry=.45, col="@gcovTip", rot=14, paint=True),
                                                                 dict(x=.44, y=.55, rx=.02, ry=.45, col="@gcovTip", rot=14, paint=True),
                                                                 dict(x=.68, y=.5, rx=.2, ry=.03, col="@secTip", paint=True)])),
         marks=[P("h", "cap", [-.035, .03, 0], [.07, .05, .07], "@blk", rot=-20),
                P("h", "bib", [.035, -.06, 0], [.05, .04, .05], "@blk"),
                P("b", "bib2", [.18, .02, 0], [.05, .07, .1], "@blk", k=.008),
                P("b", "backG", [-.02, .085, 0], [.16, .04, .09], "@back", k=.01)]))

# =====================================================================================================================
# THE CHATS, WRENS AND TITS -- round small insect-eaters
# =====================================================================================================================
@sp
def wren():
    # the wren: tiny and round as a ball, the short tail cocked bolt upright, a thin, slightly down-curved bill; warm
    # brown all over, finely barred darker on the wings, flanks and tail, a long pale eyebrow, paler buff beneath
    c = pal("#8a5a36", "#c8a880", head="#7e5232", wing="#7a5030", tail="#7a5030", bill="#5a4434", leg="#b08a6a",
            cheek="#a88a6a", throat="#d8c2a2", super="#dcc8a6", bar="#3a2618", billLo="#8a7058",
            primTip="#5a3a24", tailTip="#6a4428", eye="#0c0806", vent="#a88a6a")
    make("wren", "a wren: tiny and round as a ball, the short tail cocked bolt upright, the thin slightly down-curved bill -- warm russet-brown all over, finely barred dark on the wings, flanks and tail, a long pale buff eyebrow, the throat and breast paler buff; sturdy pale legs. (rework/passerines/passerines.py)",
         .095, c, **base(tilt=18, cell=.0012, trunk=[.2, .15, .145], breast=[.14, .145, .135], bc=[.08, -.01], rumpR=[.08, .075, .085],
         neck=[[.1, .07, .1], [.15, .11, .092]], head=[.19, .155], hr=[.095, .085, .082],
         bill=dict(len=.13, r=.02, droop=8, curve=10),
         tail=dict(len=.28, w=.07, n=5, ang=-82, spread=.2, bars={"n": 7, "dark": .5}),
         post=cocked([.2, .15, .145], dict(len=.28, w=.07, ang=-82, spread=.2), 18),
         flight=dict(flyTurn={"tail": 78}), tailBone=True,   # (2026-12-19: the cocked tail laid back level aloft -- it flew bolt upright)
         tars=.15, legr=.012, toes=.12,
         fold=dict(pad=PAD(col="@wpad", tipCol="@primTip", bars=dict(n=7, x0=.6, x1=-.7, w=.006, h=.85, tilt=14, seg=4, col="@bar", paint=True))),
         marks=[P("h", "supercil", [.0, .03, .06], [.07, .012, .03], "@super", mirror=True, rot=-4)] +
               [P("b", "fbar%d" % i, [-.04 - .035 * i, -.055, .11], [.006, .05, .04], "@bar", mirror=True, rot=-10, k=.002, kc=.0015) for i in range(5)]))

@sp
def nightingale():
    # the nightingale: a plain, sleek, robin-shaped chat a little bigger and longer-tailed, the large dark eye ringed
    # pale; warm brown above, the rump and the long rounded tail rufous-chestnut, grey-buff beneath, the throat whitish
    c = pal("#8a6a4a", "#ddd2c0", head="#866648", wing="#7e5e40", tail="#a8583a", bill="#6a5440", leg="#c09a8a",
            cheek="#a89078", throat="#ece6da", rump="#a0603e", ring="#e8e0d0", billLo="#a08878",
            primTip="#5e4630", tailTip="#9a4e32", eye="#0c0806", vent="#e8dfd0")
    make("nightingale", "a common nightingale: a plain, sleek, robin-shaped chat, a little longer and slimmer, with the large dark eye in a pale ring -- warm russet-brown above, the rump and the long rounded tail bright rufous-chestnut, grey-buff beneath with a whitish throat; long pinkish legs, a thin bill. (rework/passerines/passerines.py)",
         .165, c, lid="@ring", **base(tilt=26, eye=.019, trunk=[.2, .12, .11], breast=[.13, .115, .105], bc=[.09, -.01],
         neck=[[.11, .06, .074], [.16, .1, .066]], head=[.2, .15], hr=[.076, .07, .066],
         bill=dict(len=.075, r=.02, droop=5),
         tail=dict(len=.4, w=.075, n=5, ang=-10, spread=.25, lens=[.9, .97, 1.0, .97, .9]),
         tars=.17, legr=.0085,
         fold=dict(pad=PAD(col="@wpad", tipCol="@primTip")),
         marks=[P("b", "rumpR", [-.15, .06, 0], [.06, .05, .08], "@rump", k=.015, kc=.01)]))

@sp
def tit():
    # the great tit: a stocky, big-headed tit with a short stubby bill; the glossy black head and bib, the white cheeks
    # framed in black, the black stripe running down the middle of the yellow belly; olive-green back, blue-grey wings
    # with a white bar, the blue-grey tail with white outer edges
    c = pal("#6a8a4a", "#eed440", head="#121216", wing="#5a6a80", tail="#4e5a6c", bill="#18181a", leg="#6a7484",
            blk="#121216", wht="#f4f2ee", cheek="#f4f2ee", throat="#121216", crown="#121216",
            cov="#5a6a80", gcovTip="#f2f0ec", secTip="#c8d0d8", primTip="#3e4654", tailTip="#4e5a6c", rump="#7a9070", eye="#0c0806", vent="#f2f0ea")
    coats = [{"name": "great tit"},
             {"name": "blue tit", "scale": .82, "head": "#f4f2ee", "crown": "#3a7ac8", "blk": "#1e2a5a", "throat": "#1e2a5a", "back": "#8a9a50", "cov": "#3a7ac8", "wpad": "#3a6ab0",
              "tail": "#3a6ab0", "tailTip": "#3a6ab0", "under": "#f0dc50", "stripe": "#f0dc50"},
             {"name": "coal tit", "scale": .78, "back": "#6a7078", "rump": "#8a8474", "under": "#e4d8c4", "vent": "#ece4d8", "stripe": "#e4d8c4", "cov": "#5a6068", "wpad": "#555a62", "tail": "#4a4e56"}]
    make("tit", "a great tit: a stocky, big-headed tit with a short stubby black bill -- the glossy blue-black head and bib, the white cheeks framed in black, the black stripe running from the bib down the middle of the yellow belly, olive-green back, blue-grey wings with a white bar, the blue-grey tail with white outer edges; grey legs. Coats: great tit, blue tit, coal tit. (rework/passerines/passerines.py)",
         .14, dict(c, stripe="#121216"), coats=coats, **base(tilt=24, trunk=[.2, .13, .125], breast=[.13, .125, .118], bc=[.09, -.01],
         neck=[[.11, .06, .085], [.16, .1, .08]], head=[.2, .155], hr=[.092, .084, .08],
         bill=dict(len=.055, r=.026, droop=8, depth=1.15),
         tail=dict(len=.4, w=.07, n=5, ang=-10, spread=.25),
         tars=.12, legr=.0095,
         fold=dict(pad=PAD(col="@cov", tipCol="@primTip", patches=[dict(x=.34, y=.5, rx=.045, ry=.55, col="@gcovTip", rot=8, paint=True),
                                                                 dict(x=.66, y=.52, rx=.22, ry=.03, col="@secTip", paint=True)])),
         marks=[P("h", "cheekW", [.0, -.026, .065], [.06, .036, .035], "@wht", mirror=True, k=.004, kc=.002),
                P("h", "napeW", [-.075, .03, 0], [.012, .015, .02], "@wht"),
                P("b", "stripe", [.08, -.1, 0], [.19, .05, .022], "@stripe", k=.006, kc=.004),
                P("b", "bib", [.19, .03, 0], [.05, .06, .06], "@throat", k=.006)]))

# =====================================================================================================================
# THE THRUSHES, STARLING AND ORIOLE -- blackbird-sized, the bill longer
# =====================================================================================================================
@sp
def thrush():
    # the song thrush: a neat, upright thrush, smaller than a blackbird; warm olive-brown above, the cream breast and
    # flanks covered in neat dark arrow-head spots, buff wash on the breast, a pale-edged wing bar; a straight dark bill
    c = pal("#7a5e3e", "#f0e6d0", head="#7a5e3e", wing="#74583a", tail="#6a5034", bill="#4a3c2e", leg="#d8a8a0",
            cheek="#b8a080", throat="#f4ecdc", spot="#2e2418", buff="#e8d0a0", billLo="#c8b088",
            gcovTip="#c8a878", primTip="#4e3a26", tailTip="#5e4630", eye="#0c0806")
    make("thrush", "a song thrush: a neat upright thrush, smaller than a blackbird -- warm olive-brown above, the cream breast and flanks covered in neat dark arrow-head spots over a buff wash, the pale-tipped coverts, a straight dark bill and pink legs. (rework/passerines/passerines.py)",
         .22, c, coats=[{"name": "song thrush"}, {"name": "mistle thrush", "scale": 1.2, "back": "#8a8070", "head": "#8a8070", "crown": "#8a8070", "neck": "#8a8070", "wpad": "#7e7464", "buff": "#ece2cc", "cheek": "#c8bca8"}], **base(tilt=28, trunk=[.2, .125, .115], breast=[.135, .122, .112], bc=[.09, -.01],
         neck=[[.11, .06, .078], [.16, .1, .07]], head=[.2, .15], hr=[.074, .068, .064],
         bill=dict(len=.09, r=.024, droop=5),
         tail=dict(len=.38, w=.07, n=5, ang=-12, spread=.24),
         tars=.15, legr=.009,
         fold=dict(pad=PAD(col="@wpad", tipCol="@primTip", patches=[dict(x=x_, y=.42, rx=.018, ry=.035, col="@gcovTip", paint=True) for x_ in (.24, .29, .34, .39, .44)])),
         marks=[P("b", "buffW", [.16, .0, 0], [.08, .09, .13], "@buff", k=.03, kc=.02),
                P("h", "mous", [.02, -.045, .05], [.035, .008, .02], "@spot", mirror=True, rot=-20)],
         extra=spots("tsp", [.06, -.01], [.15, .125, .115],
                     ring(6, -5, 75, 0, 10) + ring(7, -5, 80, 25, 10) + ring(7, 5, 85, 48, 10) + ring(6, 15, 80, 70, 10), .013, "@spot")))

@sp
def starling():
    # the common starling: a short-tailed, sharp-billed, upright-standing bird with a flat crown and pointed wings;
    # black shot with green and purple, spangled all over with pale buff speckles in fresh plumage; the long pointed
    # bill yellow in summer; reddish legs
    c = pal("#1e2a26", "#22262c", head="#2a2038", wing="#1e2228", tail="#1a1c20", bill="#e8c030", leg="#b06a5a",
            neck="#22382e", throat="#2e2240", cheek="#2a2038", crown="#24302a", speck="#e8dcb8", gloss="#2c4a3a", purple="#3a2a4a",
            cov="#1e2a26", gcovTip="#a89070", secTip="#8a7458", primTip="#141618", tailTip="#5a4c3a", eye="#120c08", billLo="#d8b030")
    coats = [{"name": "starling (summer)"},
             {"name": "starling (winter)", "speck": "#f2ece0", "bill": "#2a2a2a", "billLo": "#2a2a2a"},
             {"name": "starling juvenile", "back": "#6a6058", "under": "#8a8278", "head": "#6a6058", "neck": "#6a6058", "throat": "#b8b0a2", "cheek": "#6a6058", "crown": "#5e5650",
              "gloss": "#6a6058", "purple": "#6a6058", "speck": "#8a8278", "cov": "#5a5048", "wpad": "#544b44", "bill": "#3a3430", "billLo": "#3a3430"}]
    make("starling", "a common starling: a short-tailed, upright, sharp-billed bird with a flat crown and long pointed wings -- glossy black shot with green on the back and neck and purple on the head and breast, spangled all over with pale buff speckles, the coverts edged buff; the long pointed bill yellow in summer, reddish legs. Coats: summer, winter (dark bill, white-spotted), the plain grey-brown juvenile. (rework/passerines/passerines.py)",
         .21, c, coats=coats, **base(tilt=18, trunk=[.2, .12, .115], breast=[.13, .118, .11], bc=[.09, -.01],
         neck=[[.11, .06, .078], [.16, .095, .07]], head=[.205, .14], hr=[.074, .062, .062],
         bill=dict(len=.14, r=.024, droop=2),
         tail=dict(len=.26, w=.07, n=5, ang=-6, spread=.28),
         tars=.15, legr=.0095, toes=.11,
         fold=dict(S=[.1, .065, .115], T=[-.33, .005, .06], pad=PAD(col="@wpad", tipCol="@primTip",
                   patches=[dict(x=x_, y=y_, rx=.016, ry=.03, col="@gcovTip", paint=True) for x_, y_ in
                            [(.02 + .065 * i + .03 * (j % 2), .07 + .11 * j) for j in range(7) for i in range(9 - j)]])),
         marks=[P("b", "glossB", [-.03, .09, 0], [.16, .05, .09], "@gloss", k=.03, kc=.02),
                P("h", "glossH", [.0, .02, 0], [.08, .06, .08], "@purple", k=.03, kc=.02)],
         extra=spots("spk", [.04, -.01], [.17, .12, .112],
                     ring(3, 25, 75, 14, 10) + ring(4, 10, 85, 34, 9) + ring(4, 5, 88, 52, 8) + ring(4, 10, 88, 70, 8), .0042, "@speck", asp=1.7)))

@sp
def oriole():
    # the Eurasian golden oriole cock: a slim, thrush-sized bird of the treetops, brilliant golden yellow with black
    # wings and tail, the black lores from bill to eye, the yellow patch at the bend of the wing, yellow corners to the
    # tail; the strong dull-red bill, the red eye
    c = pal("#f2c41c", "#f4cc24", head="#f4c820", wing="#141414", tail="#141414", bill="#b84a4a", leg="#5a5a60",
            blk="#141414", gold="#f2c41c", cov="#141414", gcovTip="#141414", primTip="#0e0e0e", tailTip="#141414", eye="#9a2020")
    coats = [{"name": "golden oriole cock"},
             {"name": "golden oriole hen", "back": "#9aa040", "head": "#a8ac44", "crown": "#9aa040", "neck": "#a8ac44", "cheek": "#a8ac44", "rump": "#b8b440",
              "under": "#e8e4c8", "throat": "#ece8d8", "vent": "#e8e0a0", "thigh": "#e0dcc0", "cov": "#5a5a3a", "wpad": "#555536", "tail": "#4a4a30", "gold": "#c8c040", "blk": "#7a7a50", "streak": "#9a9a7a"}]
    make("oriole", "a Eurasian golden oriole cock: a slim, thrush-sized bird of the treetops -- brilliant golden yellow, the wings and tail black, the black lores from the bill to the eye, a yellow patch at the bend of the folded wing, yellow corners to the tail; the strong dull-red bill, a red eye, grey legs. Coats: cock, the green hen streaked beneath. (rework/passerines/passerines.py)",
         .24, c, coats=coats, **base(tilt=16, trunk=[.2, .115, .11], breast=[.125, .11, .104], bc=[.09, -.01],
         neck=[[.11, .055, .072], [.16, .09, .064]], head=[.2, .135], hr=[.072, .064, .062],
         bill=dict(len=.11, r=.027, droop=6, curve=4),
         tail=dict(len=.36, w=.07, n=5, ang=-6, spread=.25, band={"f0": .8, "f1": 1.0, "col": "@gold"}),
         tars=.1, legr=.009,
         fold=dict(S=[.1, .065, .115], T=[-.31, .005, .06], pad=PAD(col="@cov", tipCol="@primTip", patches=[dict(x=.12, y=.3, rx=.07, ry=.16, col="@gold", paint=True)])),
         marks=[P("h", "lore", [.055, .004, .04], [.035, .014, .035], "@blk", mirror=True, k=.002, kc=.002)]))

# =====================================================================================================================
# THE SMALL CROWS -- a stout blade of a bill
# =====================================================================================================================
CORVBILL = dict(r=.022, droop=5, curve=8, depth=1.1, baseY=.0, comp=.5, blade=True, taper=1.3, tipK=.95, lowK=.78, minR=.0007, wTip=.85)

@sp
def jackdaw():
    # the jackdaw: the smallest crow, compact and round-headed with a SHORT stout bill; black with a sooty-grey body,
    # the silvery-grey nape and ear coverts, the striking pale silver-white eye; a quick upright walk
    c = pal("#1e1e22", "#2a2a30", head="#1c1c20", wing="#17181e", tail="#16171b", bill="#121212", leg="#141414",
            neck="#8a8c92", nape="#8a8c92", cheek="#6e7076", crown="#121214", gcov="#1a1d28", gcovTip="#1e2232", sec="#1c2030",
            prim="#121318", primTip="#0e0f12", eye="#e4e6ec", grey="#8a8c92")
    make("jackdaw", "a jackdaw: the smallest crow, compact and round-headed, with a short stout black bill -- black glossed blue on the crown, wings and tail, the body sooty grey-black, the silvery-grey nape and ear coverts, the striking pale silver-white eye; black legs, a quick upright walk. (rework/passerines/passerines.py)",
         .34, c, how="chain", coats=[{"name": "western jackdaw"}, {"name": "Nordic jackdaw", "grey": "#b8bac0", "neck": "#b8bac0", "nape": "#b8bac0", "cheek": "#9a9ca2"}], **base(tilt=14, eye=.019, mesh=[4600, 1100], focus={"head": 3}, cell=.0022, fold=dict(n=(2, 3, 3, 2)),
         trunk=[.2, .115, .105], breast=[.13, .11, .1], bc=[.09, -.01],
         neck=[[.12, .06, .078], [.17, .095, .068]], head=[.205, .13], hr=[.08, .068, .066],
         bill=dict(len=.08, **CORVBILL),
         tail=dict(len=.34, w=.07, n=6, ang=4, spread=.2),
         tars=.13, legr=.011, toes=.1,
         spread=dict(span=2.0, armF=.44, asp=2.3, tipC=.6, hsweep=.08, fingered=True), wing=dict(armK=1.3, th=(18, 80), hand=.4, n=NOTRACT),
         marks=[P("h", "napeG", [-.06, -.01, 0], [.05, .07, .08], "@grey", k=.02, kc=.02),
                P("h", "earG", [-.015, -.02, .055], [.04, .035, .03], "@cheek", mirror=True, k=.01, kc=.012)]))

@sp
def jay():
    # the Eurasian jay: a colourful crow -- pinkish-brown body, the whitish crown streaked black that it raises in a small
    # crest, the bold black moustache, white throat; the wing's bend a patch of bright blue barred finely black and white,
    # a white patch behind it, black flight feathers; the white rump over the black tail; a stout black bill, pale eye
    c = pal("#b08a78", "#c8a898", head="#c0a08e", wing="#1a1a1c", tail="#141414", bill="#1c1c1e", leg="#c8a898",
            crown="#ece6de", cheek="#c0a08e", throat="#f0ece6", blk="#141414", wht="#f2f0ec", blue="#5c9ce6", blueD="#1a3a8a",
            wpad="#a88272", cov="#a88272", rump="#f4f2ee", vent="#f0ece4", primTip="#121214", eye="#a8c0d8", crestC="#e8e2da", crestTip="#3a3a3a")
    hc, hr = [.205, .135], [.08, .07, .068]
    make("jay", "a Eurasian jay: a colourful crow -- the pinkish-brown body, the whitish crown streaked black and raised in a short crest, the bold black moustache, the white throat; on the bend of the wing a patch of bright blue barred finely with black and white, a white patch behind it, black flight feathers; the white rump over the black tail; the stout black bill, a pale blue eye. (rework/passerines/passerines.py)",
         .34, c, how="chain", **base(tilt=14, eye=.019, mesh=[4600, 1100], focus={"head": 3}, cell=.0022, fold=dict(n=(2, 3, 3, 2), pad=PAD(col="@wpad", tipCol="@primTip",
                   patches=[dict(x=.22, y=.64, rx=.17, ry=.17, col="@blue", paint=True)] +   # (the greater coverts' band: ~3x as long as high)
                           [dict(x=.1 + .065 * i, y=.64, rx=.013, ry=.16, col="@blk", rot=-20, paint=True) for i in range(5)] +
                           [dict(x=.47, y=.55, rx=.08, ry=.18, col="@wht", paint=True), dict(x=.72, y=.55, rx=.26, ry=.45, col="@blk", paint=True)])),
         trunk=[.2, .118, .11], breast=[.13, .112, .104], bc=[.09, -.01],
         neck=[[.12, .06, .08], [.17, .095, .07]], head=hc, hr=hr,
         bill=dict(len=.085, **CORVBILL),
         tail=dict(len=.4, w=.07, n=6, ang=2, spread=.2),
         tars=.13, legr=.011, toes=.1,
         spread=dict(span=1.6, armF=.42, asp=1.9, tipC=.6, hsweep=.1, fingered=True), wing=dict(armK=1.1, th=(18, 72), rounded=True, n=NOTRACT),
         marks=[P("h", "cap", [-.01, .05, 0], [.07, .035, .06], "@crown", rot=-8, k=.01, kc=.008),
                P("h", "mous", [.03, -.045, .05], [.05, .012, .025], "@blk", mirror=True, rot=-25),
                P("h", "throatW", [.04, -.06, 0], [.04, .03, .04], "@throat"),
                P("b", "rumpW", [-.17, .06, 0], [.06, .05, .08], "@rump", k=.012)] +
               [P("h", "cs%d" % i, [.04 - .028 * i, .068 - .004 * i, .016], [.012, .005, .006], "@blk", mirror=True, rot=-20, k=.002, kc=.0015) for i in range(4)],
         extra=crest(hc, hr, [.15, .35, .55, .75], [50, 60, 70, 80], [.06, .075, .08, .07], .022, "@crestC", "@crestTip", curve=.1, roll=60)))

# =====================================================================================================================
# THE CUCKOO, THE BUDGIE, THE HUMMINGBIRD, THE ROLLER AND THE BEE-EATER -- other orders of small birds
# =====================================================================================================================
@sp
def cuckoo():
    # the common cuckoo: a slim, long-tailed, hawk-like bird with pointed wings drooped below the tail's root; slate-grey
    # head, breast and back, white below barred finely dark grey, the long graduated tail spotted and tipped white; the
    # yellow eye and eye-ring, the short slightly down-curved bill yellow at the base; short yellow legs, two toes forward
    # and two back
    c = pal("#6e7680", "#ece8e0", head="#727a84", wing="#5a626c", tail="#3e444e", bill="#2a2a2a", leg="#e8c030",
            neck="#727a84", throat="#8a929a", cheek="#727a84", bar="#4a5058", ring="#e8c030", wht="#f2f0ec",
            primTip="#3a3e46", tailTip="#8a8e94", eye="#e8b020", billLo="#c8a020", vent="#f2eee4")
    coats = [{"name": "cuckoo (grey)"},
             {"name": "cuckoo (hepatic hen)", "back": "#a8643a", "head": "#a8643a", "neck": "#a8643a", "throat": "#c08a5a", "cheek": "#a8643a", "wing": "#8a5232", "cov": "#8a5232",
              "wpad": "#7e4a2e", "tail": "#8a5232", "under": "#e8d8c0", "bar": "#3a2a1e"}]
    make("cuckoo", "a common cuckoo: a slim, long-tailed, hawk-like bird with pointed wings drooped below the tail's root -- slate-grey head, breast and back, white beneath finely barred dark grey, the long graduated tail dark and spotted and tipped white; the yellow eye and eye-ring, the short slightly down-curved dark bill yellow at its base; short yellow legs, two toes forward and two back. Coats: grey, the rufous hepatic hen barred all over. (rework/passerines/passerines.py)",
         .33, c, coats=coats, lid="@ring", **base(tilt=12, eye=.018, mesh=[4600, 1100], focus={"head": 3}, cell=.0022, fold=dict(n=(2, 3, 3, 2), S=[.1, .06, .1], T=[-.3, -.03, .06], H=.1, pad=PAD(col="@wpad", tipCol="@primTip", pitch=-12)),
         trunk=[.19, .1, .098], breast=[.12, .1, .095], bc=[.09, -.01],
         neck=[[.11, .055, .068], [.15, .085, .058]], head=[.185, .12], hr=[.064, .058, .056],
         bill=dict(len=.075, r=.02, droop=10, curve=10),
         tail=dict(len=.54, w=.055, n=6, ang=0, spread=.12, lens=[.75, .9, 1.0, .9, .75], bars={"n": 6, "dark": .25}),
         tars=.05, tib=.02, gap=.008, legr=.008, toes=.06, zygo=True, thighR=[.05, .055, .04],
         spread=dict(span=1.75, armF=.38, asp=2.8, tipC=.25, hsweep=.45, pinch=.7), wing=dict(armK=1.0, th=(22, 76), pointed=True, n=NOTRACT),
         marks=[P("b", "underW", [.03, -.065, 0], [.16, .06, .095], "@under", k=.008, kc=.006)] +
               [P("b", "breastG", [.19, .03, 0], [.06, .05, .09], "@neck", k=.01, kc=.008)] +
               [P("b", "ubar%d" % i, [.06, -.005 - .013 * i, 0], [.17, .0028, .13], "@bar", rot=-8, k=.001, kc=.0008) for i in range(9)]))

@sp
def budgie():
    # the budgerigar: a small slim parakeet, half its length a long graduated tail; the wild bird grass-green below, the
    # yellow face and forehead with a row of black spots across the throat and a violet cheek patch, the crown, nape,
    # back and wings barred black on yellow; the small hooked bill under a blue cere (the cock's); grey zygodactyl feet
    c = pal("#6ec24a", "#6ec24a", head="#f2e03a", wing="#f0dc40", tail="#2a4aa0", bill="#c8b880", billLo="#b8a870", leg="#8a8aa0",
            crown="#f2e03a", cheek="#f2e03a", throat="#f2e03a", neck="#e8d840", bar="#1a1a1a", violet="#5a5ab8", blk="#141414", cere="#3a6ac8",
            cov="#f0dc40", wpad="#e8d43c", primTip="#2a3a2a", tailTip="#1e3a8a", rump="#6ec24a", eye="#141010")
    coats = [{"name": "green budgie"},
             {"name": "blue budgie", "back": "#5aa0d8", "under": "#5aa0d8", "vent": "#5aa0d8", "thigh": "#5aa0d8", "rump": "#5aa0d8",
              **{k: "#f2f0ea" for k in ("head", "crown", "cheek", "throat", "neck", "cov", "wing")}, "wpad": "#e8e6e0"},
             {"name": "lutino budgie", **{k: "#f4e040" for k in ("back", "under", "vent", "thigh", "rump", "head", "crown", "cheek", "throat", "neck", "cov", "wing")},
              "wpad": "#ecd83c", "bar": "#f0dc40", "blk": "#f0dc40", "violet": "#f0eee8", "tail": "#f0eee8", "tailTip": "#f0eee8", "primTip": "#f2ecc8", "eye": "#a8282a"},
             {"name": "hen (brown cere)", "cere": "#a8866a"}]
    hc, hr = [.17, .12], [.055, .05, .047]
    make("budgie", "a budgerigar: a small slim parakeet, half its length a long graduated blue tail -- the wild bird grass-green beneath, the yellow face and forehead with a row of black spots across the throat and a violet patch on each cheek, the crown, nape, back and wings barred black on yellow (scalloped on the wing); the small hooked horn-coloured bill under the blue cere of a cock; grey feet, two toes forward and two back. Coats: green, blue, lutino, the hen's brown cere. (rework/passerines/passerines.py)",
         .18, c, how="parrot", coats=coats, **base(tilt=34, eye=.016, mesh=[4000, 1000], trunk=[.16, .075, .07], breast=[.095, .074, .068], bc=[.06, -.01],
         neck=[[.09, .05, .05], [.13, .08, .042]], head=hc, hr=hr,
         bill=dict(len=.035, r=.018, custom=True),
         tail=dict(len=.52, w=.03, n=7, ang=-2, spread=.05, outline="flight", lens=[.5, .75, 1.0, .75, .5]),
         fold=dict(S=[.08, .04, .07], T=[-.27, .0, .045], H=.09, w=.045, pad=dict(out=.022, th=.028, col="@wpad", tipCol="@primTip",
                   bars=dict(n=7, x0=.75, x1=-.45, w=.006, h=.82, tilt=-18, seg=4, col="@bar", paint=True))),
         tars=.05, tib=.025, legr=.008, toes=.06, zygo=True, thighR=[.045, .05, .035],
         spread=dict(span=1.4, armF=.36, asp=2.8, tipC=.2, hsweep=.5, pinch=.7), wing=dict(armK=1.0, th=(22, 74), pointed=True, n=NOTRACT),
         flags={"print": "bird", "shy": 4, "peck": .9}, flight=dict(speed=1.5),
         marks=[P("h", "cere", [.05, .016, 0], [.01, .01, .016], "@cere", k=.002, kc=.0015),
                P("h", "violet", [.012, -.03, .042], [.01, .013, .012], "@violet", mirror=True, k=.002, kc=.0015),
                P("b", "greenU", [.03, -.04, 0], [.15, .055, .08], "@under", k=.008, kc=.006)] +
               [P("h", "tsp%d" % i, [.03 - .003 * i * i, -.05 + .002 * i * i, .012 * i], [.0045, .0045, .0045], "@blk", mirror=i > 0, k=.001, kc=.001) for i in range(4)] +
               [P("h", "hbar%d" % i, [-.0 - .013 * i, .045 - .006 * i * i * .5, 0], [.003, .02, .05], "@bar", rot=20 + 8 * i, k=.001, kc=.001) for i in range(5)] +
               [P("b", "bbar%d" % i, [.1 - .028 * i, .075 - .002 * i, 0], [.004, .025, .06], "@bar", rot=10, k=.001, kc=.001) for i in range(4)],
         extra=parrot_bill(hc, hr, .03, "@bill", "@billLo", wz=.85)))

@sp
def hummingbird():
    # the ruby-throated hummingbird cock: the tiniest bird, a compact body, the head small, the long straight needle of a
    # bill, the long narrow wings reaching past the short forked tail, the feet tiny; glittering emerald green above,
    # the ruby-red gorget edged by a white collar, greyish-white beneath with green flanks
    c = pal("#2e8a46", "#d8dcd2", head="#2a7a40", wing="#3a4038", tail="#1e3a2a", bill="#141414", leg="#1c1c1c",
            throat="#c41a32", ruby="#c41a32", wht="#f2f2ee", cheek="#1e4a2e", flank="#5a8a5a",
            primTip="#2a2e2a", tailTip="#141414", eye="#0c0806", vent="#e8e8e2")
    coats = [{"name": "ruby-throated cock"}, {"name": "ruby-throated hen", "ruby": "#e8e8e2", "throat": "#e8e8e2", "cheek": "#3a6a48", "tailTip": "#f2f2ee"}]
    make("hummingbird", "a ruby-throated hummingbird cock: the tiniest bird, a compact body and a small head on the long straight needle of a bill, the long narrow wings reaching past the short forked tail, the feet tiny -- glittering emerald green above, the ruby-red gorget edged below by the white collar, greyish-white beneath with green flanks. Coats: cock, hen (white throat, the tail tipped white). (rework/passerines/passerines.py)",
         .085, c, coats=coats, **base(tilt=34, cell=.0008, eye=.022, trunk=[.17, .11, .1], breast=[.11, .108, .1], bc=[.07, -.01],
         neck=[[.09, .055, .072], [.13, .085, .064]], head=[.165, .12], hr=[.068, .062, .06],
         bill=dict(len=.29, r=.014, droop=4, curve=3),
         tail=dict(len=.24, w=.06, n=5, ang=-4, spread=.32, lens=[1.15, 1.0, .82, 1.0, 1.15], outline="flight"),
         fold=dict(S=[.06, .06, .1], T=[-.46, -.04, .05], H=.08, w=.04, pad=PAD(col="@wpad", tipCol="@primTip", len=.6, h=.5)),
         tars=.03, tib=.02, gap=.006, legr=.012, toes=.07, thighR=[.06, .06, .05],
         spread=dict(span=1.4, armF=.25, asp=3.6, tipC=.15, hsweep=.6, pinch=.7), wing=dict(armK=.6, th=(30, 84), pointed=True, n=NOTRACT),
         flight=dict(speed=2.5, beat=80),
         marks=[P("h", "gorget", [.035, -.055, 0], [.05, .04, .062], "@ruby", k=.004),
                P("b", "collar", [.13, -.02, 0], [.025, .05, .1], "@wht", k=.004),
                P("b", "flankG", [-.02, -.04, .08], [.12, .05, .04], "@flank", mirror=True, k=.02, kc=.015),
                P("h", "postEye", [-.012, .002, .06], [.006, .006, .006], "@wht", mirror=True, k=.001, kc=.001)]))

@sp
def roller():
    # the European roller: a stout, crow-sized, big-headed bird with a strong, slightly hooked black bill; the head, neck
    # and underparts turquoise-blue, the back cinnamon-chestnut, the folded wing turquoise at the shoulder with a band of
    # violet-blue at its bend and blackish-blue flight feathers; the square tail blue-green with dark corners
    c = pal("#a8703e", "#4ab8c8", head="#4ab0c4", wing="#2a4aa0", tail="#3a90a8", bill="#141414", leg="#a89070",
            neck="#4ab0c4", throat="#6ac8d4", cheek="#4ab0c4", crown="#4aa8c0", turq="#4ab8c8", violet="#3a3aa8", dark="#1e2a5a",
            cov="#3a3aa8", wpad="#4ab8c8", primTip="#1a2240", tailTip="#1a2a4a", rump="#4a5ab0", eye="#2a1810", lore="#2a2a2a", vent="#6ac8d4")
    make("roller", "a European roller: a stout, crow-sized, big-headed bird with a strong slightly hooked black bill -- the head, neck and underparts bright turquoise-blue, the back cinnamon-chestnut, the folded wing turquoise at the shoulder with the bend violet-blue and the flight feathers blackish blue, the rump violet; the square tail blue-green with dark corners; a dark line through the eye; short dull-yellow legs. (rework/passerines/passerines.py)",
         .31, c, how="chain", **base(tilt=18, eye=.018, mesh=[4600, 1100], focus={"head": 3}, cell=.0022,
         fold=dict(n=(2, 3, 3, 2), S=[.1, .065, .115], T=[-.3, .005, .06], pad=PAD(col="@wpad", tipCol="@primTip",
                   patches=[dict(x=.12, y=.1, rx=.3, ry=.07, col="@violet", paint=True),   # (a thin violet line along the wing's leading edge)
                            dict(x=.72, y=.5, rx=.32, ry=.52, col="@dark", paint=True)])),
         trunk=[.19, .12, .115], breast=[.13, .118, .11], bc=[.085, -.01],
         neck=[[.11, .06, .085], [.155, .095, .078]], head=[.195, .14], hr=[.088, .078, .076],
         bill=dict(len=.11, r=.03, droop=6, curve=12, depth=1.1, baseY=.0, comp=.55, blade=True, taper=1.3, tipK=.95, lowK=.78, minR=.0007, wTip=.85),
         tail=dict(len=.36, w=.07, n=6, ang=-2, spread=.2, band={"f0": .85, "f1": 1.0, "col": "@dark"}),
         tars=.08, legr=.011, toes=.08,
         spread=dict(span=1.8, armF=.4, asp=2.2, tipC=.5, hsweep=.12), wing=dict(armK=1.1, th=(20, 72), rounded=True, n=NOTRACT),
         marks=[P("b", "backC", [-.02, .095, 0], [.17, .045, .1], "@back", k=.012, kc=.008),
                P("h", "lore", [.05, .005, .05], [.04, .008, .025], "@lore", mirror=True, rot=-4)]))

@sp
def bee_eater():
    # the European bee-eater: a slim, brilliantly multicoloured bird with the long, slender, down-curved black bill, the
    # long pointed wings and the two central tail feathers drawn out as short points; the chestnut crown and nape running
    # into the golden-yellow shoulders, the black eye stripe, the bright yellow throat bordered by a thin black line, the
    # turquoise-blue breast and belly, the wings green-blue and chestnut, the tail green
    c = pal("#a85a2a", "#3ab0c0", head="#9a4a24", wing="#3a9a6a", tail="#4a9a5a", bill="#141414", leg="#7a5a4a",
            crown="#9a4a24", neck="#9a4a24", throat="#f2d02a", cheek="#3ab0c0", blk="#141414", gold="#e8c040", chest="#a85a2a", wht="#f4f2ea",
            cov="#a85a2a", wpad="#3a9a6a", primTip="#1e3a3a", tailTip="#2a6a4a", rump="#c8b040", eye="#c02020", vent="#5ac0c8")
    make("bee-eater", "a European bee-eater: a slim, brilliantly multicoloured bird with the long slender down-curved black bill, long pointed wings and the two central tail feathers drawn out in short points -- the chestnut crown, nape and back running into golden-yellow shoulders, the black stripe through the red eye, the bright yellow throat bordered by a thin black line, the turquoise-blue breast and belly, the folded wing green-blue with a chestnut panel, the tail green; short dark legs. (rework/passerines/passerines.py)",
         .28, c, **base(tilt=18, eye=.018, mesh=[4600, 1100], focus={"head": 3}, cell=.002,
         fold=dict(n=(2, 3, 3, 2), S=[.1, .06, .1], T=[-.32, .0, .055], H=.1, pad=PAD(col="@wpad", tipCol="@primTip",
                   patches=[dict(x=.0, y=.3, rx=.34, ry=.5, col="@chest", paint=True)])),   # (pad y runs downward: the chestnut coverts' panel on the wing's front half)
         trunk=[.17, .095, .09], breast=[.11, .093, .088], bc=[.075, -.01],
         neck=[[.1, .05, .065], [.14, .08, .058]], head=[.175, .115], hr=[.066, .058, .056],
         bill=dict(len=.17, r=.019, droop=8, curve=12),
         tail=dict(len=.4, w=.06, n=5, ang=-4, spread=.16, lens=[.8, .85, 1.25, .85, .8], outline="flight"),
         tars=.05, tib=.015, gap=.008, legr=.0085, toes=.07,
         spread=dict(span=1.7, armF=.34, asp=3.0, tipC=.2, hsweep=.5, pinch=.7), wing=dict(armK=1.0, th=(22, 78), pointed=True, n=NOTRACT),
         flight=dict(speed=1.8),
         marks=[P("h", "stripe", [.02, .002, .05], [.07, .012, .03], "@blk", mirror=True, rot=-4),
                P("h", "throatY", [.035, -.04, 0], [.04, .035, .05], "@throat", k=.004),
                P("h", "throatLine", [.0, -.07, 0], [.02, .006, .06], "@blk", rot=20, k=.002, kc=.0015),
                P("b", "backC", [-.0, .075, 0], [.12, .04, .08], "@back", k=.01, kc=.008),
                P("b", "rumpY", [-.12, .06, 0], [.05, .04, .06], "@rump", k=.01, kc=.008)]))

# =====================================================================================================================
def cone_bill(sp_, b, L):
    """the bill as the engine's two mandibles (the shape sharp/bills.py gives every bird) but DRAWN from the species'
       own numbers, not traced off the field tubes: the commissure from the bill's root along `droop`, curving `curve`
       more to the tip; the upper a dome above it, the lower below, each tapering (1 - f) ** prof from the root's width
       and depth to a point -- the lower's at `lowTip` of the length, just behind the upper's; roots sunk into the face"""
    import bills, re
    from sharp2 import replace
    txt, d = bills.load(sp_); sh = d["sculpt"]["shape"]
    old = [s for s in sh if re.fullmatch(r"(upper|lower)Bill\d*", s.get("id", ""))]
    ids = [s["id"] for s in old]; u = L
    U0 = next(s for s in old if s["id"] in ("upperBill", "upperBill0"))
    L0 = next(s for s in old if s["id"] in ("lowerBill", "lowerBill0"))
    r, dep = b["r"], b.get("depth", 1.0)
    p0 = U0["pts"][0] if U0["type"] == "tube" else U0["c"]
    base = [p0[0], p0[1] - r * (.25 if U0["type"] == "tube" else .2) * dep * u]
    Ln = b["len"] * u; prof = b.get("prof", 1.0); lt = b.get("lowTip", .94)
    w0, hu0, hl0 = r * u * b.get("wK", .85), r * u * dep * b.get("upK", .72), r * u * dep * b.get("loK", .5)
    def cm(f):
        a = math.radians(-(b["droop"] + b.get("curve", 0) * f * f)); return [base[0] + math.cos(a) * Ln * f, base[1] + math.sin(a) * Ln * f, 0.0]
    def nrm_(f):
        a = math.radians(-(b["droop"] + b.get("curve", 0) * f * f)); return [-math.sin(a), math.cos(a), 0.0]
    def side(fs, h0, sgn, tipf):
        out = []
        for f in fs:
            g = f / tipf; k = max(0.0, 1 - g) ** prof
            w = max(w0 * k, w0 * .1); h = max(h0 * k, h0 * .1)
            c = cm(f); n = nrm_(f); c = [c[i] + n[i] * sgn * .0003 for i in range(3)]
            out.append(c + [w, round(max(.25, min(4.0, h / w)), 3)])
        out[-1][3] = 0.0
        return out
    fu = [0, .12, .3, .5, .7, .86, 1.0]; fl = [0, .12, .3, .5, .7, .86 * lt, lt]
    up, lo = side(fu, hu0, 1, 1.0), side(fl, hl0, -1, lt)
    def make(o):
        hu, hl = bills.bill_horns(sp_, dict(U0, id="upperBill"), dict(L0, id="lowerBill"), up, lo, ids)
        hu["color"] = "@bill"; hl["color"] = "@billLo"
        for h in (hu, hl): h.pop("tip", None); h.pop("tipAt", None)
        return [hu, hl]
    replace(sp_, ids, make)

def finish(name):
    """the bill made the engine's horns: two mandibles meeting on the commissure, as every bird's"""
    import bills
    sp_ = "birds/" + name; how, b, L = BILL[name]
    if how in ("pair", "chain"): cone_bill(sp_, b, L)
    elif how == "parrot":
        bills.chain(sp_, "upperBill", "lowerBill", every=1, extra_lower=["lowerBill"])
        import review
        k = .03 * .18 / (.027 * .32)   # (the cockatiel's profile, scaled by the size of this bill to the cockatiel's)
        review.parrotbill(sp_, .183 * k, .235 * k, .18 * k, .227 * k, 1.1, 0.9)

if __name__ == "__main__":
    names = sys.argv[1:] or list(SP)
    for n in names:
        SP[n]()
        os.chdir(CG + "/sharp"); finish(n)
