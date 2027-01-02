# birdkin.py (2027-01-01) -- birds near enough to one we have to be a row of its `variants` (looks.py): told in shares of the base's own
# head and trunk, so a mark sits where it should on any of them.
#   python3 rework/living5/birdkin.py [names]      writes the rows named (none: all) into their assets and build-checks them
import random, re
import looks
from looks import *
sys.path[:0] = [CG + "/birds"]
from nb import pal
looks.LOOKS.clear()

FLY = ("cov", "covTip", "gcov", "gcovTip", "sec", "secTip", "prim", "primTip", "tert", "tertTip", "wpad")
def plumage(back, under, **kw):
    """the whole colour table from a few (nb.py pal), the inner wing's too"""
    c = pal(back, under, **kw); c.setdefault("tert", c["sec"]); c.setdefault("tertTip", c["secTip"]); return c


def bird(path, name, note, scale, back, under, **kw): return look("birds/" + path, name, note, scale, kw.pop("params", None), **plumage(back, under, **kw))


def put_on(s, at, r):
    """a place and radii told in shares of shape s -> metres, in the shape's own turn"""
    a = math.radians((s.get("rot") or [0, 0, 0])[2]); R = s["r"]; q = [at[i] * R[i] for i in range(3)]
    return [s["c"][0] + q[0] * math.cos(a) - q[1] * math.sin(a), s["c"][1] + q[0] * math.sin(a) + q[1] * math.cos(a), s["c"][2] + q[2]], [r[i] * R[i] for i in range(3)], math.degrees(a)


def dab(d, id, color, at, r, on="skull", turn=0, kc=.08, **kw):
    """paint told in shares of the head (on="skull"), the trunk or the folded wing; off the middle line: both sides"""
    s = shape(d, on); c, q, a = put_on(s, at, r); bone = {"skull": "head", "wing": "wpadL"}.get(on)
    return paints(d, id, "ell", color, kc * min(s["r"]), c=c, r=q, **({"bone": bone} if bone else {}), **({"rot": [0, 0, a + turn]} if a + turn else {}), **({"mirror": True} if at[2] or on == "wing" else {}), **kw)


def lump(d, id, color, at, r, turn=0, k=.25, **kw):
    """a knob, wattle or casque of the head's own stuff"""
    s = shape(d, "skull"); c, q, a = put_on(s, at, r)
    return add(d, {"id": id, "type": "ell", "bone": "head", "c": c, "r": q, "k": k * min(q), "kc": .1 * min(q), "color": color, **({"rot": [0, 0, turn]} if turn else {}), **({"mirror": True} if at[2] else {}), **kw})


def bill(d, L=1.0, H=1.0, W=1.0, droop=0, curve=0, hook=0, low=1.0):
    """the two mandibles L as long, H as deep, W as wide, drooping and curving more (degrees), the upper's end hooked (share of its length)"""
    o = shape(d, "upperBill")["pts"][0][:2]; far = math.dist(o, shape(d, "upperBill")["pts"][-1][:2])
    for id in ("upperBill", "lowerBill"):
        s = shape(d, id); P = []
        for p in s["pts"]:
            x, y = p[0] - o[0], p[1] - o[1]; f = min(1, math.hypot(x, y) / far); a = -math.radians(droop + curve * f * f)
            P.append([o[0] + (x * math.cos(a) - y * math.sin(a)) * L, o[1] + (x * math.sin(a) + y * math.cos(a)) * L, p[2], p[3] * W, *([p[4] * H / W * (low if id == "lowerBill" else 1)] if len(p) > 4 else p[4:])])
        if hook and id == "upperBill":
            e, b = P[-1], P[-2]; n = math.dist(e[:2], b[:2]) or 1; u = [(e[0] - b[0]) / n, (e[1] - b[1]) / n]; h = hook * far * L; w = max(b[3] * .6, far * .03)
            P = P[:-1] + [[e[0], e[1], 0, w, 1.2], [e[0] + u[0] * h * .5, e[1] + u[1] * h * .5 - h * .5, 0, w * .6, 1.2], [e[0] + u[0] * h * .35, e[1] + u[1] * h * .35 - h * 1.15, 0, 0, 1]]
        s["pts"] = P
        if str(s.get("tip", "")).startswith("#"): s.pop("tip"); s.pop("tipAt", None)   # (the base's own tip colour)


def newbill(d, L, H, W, droop=0, curve=0, hook=0, low=.7):
    """both mandibles drawn anew from their root: L long, H and W the upper's half depth and half width there (metres), tapering evenly"""
    o = shape(d, "upperBill")["pts"][0][:2]
    for id, l, h in (("upperBill", L, H), ("lowerBill", L * .93, H * low)):
        s = shape(d, id); P, x, y = [], *o; n = 7
        for i in range(n + 1):
            t = i / n; f = (1 - t) ** .8; a = math.radians(droop + curve * t); P.append([x, y - (.0 if id == "upperBill" else .12 * H * f), 0, W * f if i < n else 0, h / W]); x += math.cos(a) * l / n; y -= math.sin(a) * l / n
        if hook and id == "upperBill": e = P.pop(); P += [[e[0], e[1] - H * .25, 0, W * .22, 1.2], [e[0] + L * .03, e[1] - hook * L * .6, 0, W * .15, 1.2], [e[0] + L * .01, e[1] - hook * L, 0, 0, 1]]
        s["pts"] = P; s.pop("tip", None); s.pop("tipAt", None); s.pop("keel", None)


def tail(d, k=1.0, w=1.0, lens=None, turn=0):
    """the tail k as long, w as broad; lens: each row's own share (the rows run from one side to the other), turned by degrees"""
    T = shape(d, "tail")["rows"]; a = math.radians(turn); root = [list(r["at"]) for r in T]
    for s in shapes(d):
        if s.get("type") != "feathers" or not re.match(r"^tail[BUC]?$", s["id"]): continue
        for i, r in enumerate(s["rows"]):
            o = root[min(i, len(root) - 1)]; f = k * (lens[i] if lens else 1)
            for key in ("at", "to"):
                v = [(r[key][j] - o[j]) * f for j in range(3)]; r[key] = [o[0] + v[0] * math.cos(a) - v[1] * math.sin(a), o[1] + v[0] * math.sin(a) + v[1] * math.cos(a), o[2] + v[2]]
            r["w"] *= w


def crest(d, n, L, lean, color, at=(30, 120), w=.16, id="crest", bow=0, tip=None):
    """n thin plumes along the crown from at[0] to at[1] degrees (0 forward, 90 up), L heads long, leaning back lean[0]..lean[1] degrees from
    upright and bowed `bow` more toward the tip"""
    s = shape(d, "skull"); R = s["r"]; c = s["c"]
    for i in range(n):
        u = i / max(1, n - 1); a = math.radians(at[0] + (at[1] - at[0]) * u); l = (L[0] + (L[1] - L[0]) * u if isinstance(L, (list, tuple)) else L) * R[0] * (1 - .07 * (i % 2)); b = lean[0] + (lean[1] - lean[0]) * u; z = R[2] * .16 * ((i % 3) - 1)
        p = [c[0] + .86 * R[0] * math.cos(a), c[1] + .86 * R[1] * math.sin(a), z]; P = [[*p, R[0] * w]]
        for j in range(1, 5): q = math.radians(b + bow * (j / 4) ** 2); p = [p[0] - math.sin(q) * l / 4, p[1] + math.cos(q) * l / 4, z * (1 + .25 * j)]; P.append([*p, R[0] * w * (1 - (j / 4) ** 1.6) if j < 4 else 0])
        add(d, {**horned(f"{id}{i}", P, color, mirror=False, sides=5), **({"tip": tip, "tipAt": .6} if tip else {})})


def speckled(d, id, color, n, on="trunk", size=.05, seed=1, span=(-70, 70), rise=(-35, 75), asp=1.0):
    """n little dabs strewn over the trunk or the folded wing"""
    g = random.Random(seed); s = shape(d, on)
    for i in range(n):
        a, e = math.radians(g.uniform(*span) + 90), math.radians(g.uniform(*rise)); v = [math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)]; m = size * g.uniform(.75, 1.25) * min(s["r"]) * (3 if on == "wing" else 1)
        dab(d, f"{id}{i}", color, v, [m * asp / s["r"][0], m / s["r"][1], m * 1.2 / s["r"][2]], on=on, kc=.02)


def bands(d, id, color, n, x0, x1, w=.03, on="trunk", y=0, h=1.05):
    """n bars across the trunk or the folded wing, from x0 to x1 (shares of its length)"""
    for i in range(n): dab(d, f"{id}{i}", color, [x0 + (x1 - x0) * i / max(1, n - 1), y, 1e-5 if on == "wing" else 0], [w, h, 1.15 if on != "wing" else 1.6], on=on, kc=.02)


PLAIN = ("^spk", "^wingP", "^wingBar", "^gloss", "^streak", "^fbar", "^tsp", "^hbar", "^bbar", "^ubar")


def upright(d, L, lo, hi, w):
    """the tail folded on edge like a brush turkey's or a hen's: its plumes L long fan from lo to hi degrees above the level, in the bird's own plane"""
    s = shape(d, "tail"); T = s["rows"]; n = len(T); o = [sum(r["at"][j] for r in T) / n for j in range(3)]; s.pop("up", None); s["rows"] = []
    for i, r in enumerate(T):
        a = math.radians(lo + (hi - lo) * i / (n - 1)); z = (i % 2 - .5) * w * .2; s["rows"].append({"w": w, "at": [o[0] + .1 * L, o[1] - .08 * L + .1 * L * i / n, z], "to": [o[0] - L * math.cos(a), o[1] + L * math.sin(a), z * 2], "up": [0, 0, 1]})
    drop(d, "^tail[BUC]$")


def leaner(d, k=.55):
    """the turkey's drumsticks of legs made a forest hen's"""
    for i in ("tibia", "tarsus"): s = shape(d, i); s["ra"] *= k + .1; s["rb"] *= k
    shape(d, "ankle")["r"] *= k


def plain(d):
    """the guineafowl's pearls left off"""
    for s in shapes(d):
        if s.get("pat") == "palespots" or isinstance(s.get("pat"), dict): s.pop("pat"); s.pop("frame", None); s.pop("patFrame", None)


# ---- ground birds of the south ---------------------------------------------------------------------------------------
@bird("partridge", "tinamou", "the great tinamou of the American rain forest, a hen's shape with NO TAIL to speak of: olive brown barred with black, a slim neck, a small head and a slender bill; it walks where the jaguar walks, whistles at dusk, and its eggs shine like glazed china, turquoise; the cock sits on them", 1.45,
      "#6a5a3c", "#a8987a", head="#7a5a3a", crown="#6a3a24", cheek="#94805e", throat="#dcd0b4", neck="#8a7654", bill="#4a4440", leg="#7a7a78", rump="#62543a", vent="#b09a70", dark="#2a2218", wing="#665638", ring="#7a6448")
def tinamou(d):
    drop(d, "horse", "neckRing", "faceO", "^streakB", "^fbar", "^wingBar", "tail"); grow(d, "neckA", .8, 1.06, .72); grow(d, "skull", .9, .86, .86); grow(d, "rump", 1.02, 1.15, 1.1); grow(d, "vent", 1, 1.1, 1.1); newbill(d, .025, .0036, .0036, droop=6, curve=14)
    bands(d, "bar", "@dark", 7, .75, -.85, w=.012); bands(d, "wbar", "@dark", 5, .6, -.7, w=.014, on="wing")


@bird("turkey", "Australian brush turkey", "the mound builder of the eastern Australian woods and, lately, of suburban gardens, 70 cm: black, the head and neck BARE AND RED with a BRIGHT YELLOW COLLAR of loose skin, the tail folded UPRIGHT like a sail; the cock rakes leaves into a heap a metre and a half high, and the warmth of their rotting hatches the eggs", .84,
      "#26241f", "#33302a", params={"tom": False}, head="#c43a2a", neck="#c43a2a", crown="#a8302a", throat="#c43a2a", bill="#2a2622", leg="#6a5a44", rump="#24221e", vent="#3a3630", tail="#1e1c1a", tailTip="#2a2826", red="#c43a2a", wat="#f0c41e")
def brush_turkey(d):
    drop(d, "^wattle", "snood", "^beard", "spur", "^wingBar", "^wingP", "throatR", "^car"); upright(d, .3, 22, 66, .085); leaner(d); add(d, {"id": "collar", "type": "ell", "bone": "neck", "c": [.205, .612, 0], "r": [.05, .024, .056], "rot": [0, 0, -18], "k": .012, "kc": .004, "color": "@wat"})
    add(d, {"id": "collarLow", "type": "ell", "bone": "neck", "c": [.25, .575, 0], "r": [.024, .052, .03], "k": .014, "kc": .004, "color": "@wat"}); speckled(d, "scal", "@cov", 30, size=.05, span=(-60, 80), rise=(-60, 10), seed=4); newbill(d, .05, .0125, .0125, curve=24, hook=.1)


@bird("guineafowl", "maleo", "the maleo of Sulawesi, 55 cm: black above, the breast a BLUSH OF ROSE, a bare yellowish face and a dark KNOB standing on the back of the crown; it buries one huge egg in sand warmed by the sun or by volcanoes, and the chick that digs itself out can fly the same day", 1.02,
      "#1e1e20", "#eab8a4", head="#c8a06a", crown="#3a3634", cheek="#d8a25a", throat="#cda068", neck="#26262a", neckB="#1e1e20", bill="#b8b0a0", leg="#5a6068", rump="#1e1e20", vent="#26262a", thigh="#1e1e20", tail="#1a1a1c", tailTip="#1a1a1c", casque="#3c3836", red="#c8703a")
def maleo(d):
    plain(d); drop(d, "casque", "wattle", "hump"); tint(d, back="^neckFeath$"); lump(d, "knob", "@casque", (-.4, 1.05, 0), (.72, .72, .62), turn=35); upright(d, .17, 18, 60, .045); dab(d, "chest", "@under", (.72, -.1, 0), (.42, .85, .9), on="trunk"); grow(d, "neckB", .85, 1, .85)


@bird("turkey", "great curassow", "the great black forest hen of the Maya lowlands, 90 cm, the cock: glossy black, white beneath the tail, a CREST OF FORWARD-CURLED PLUMES like shavings of horn and a BRIGHT YELLOW KNOB on the bill; it booms from the trees at dawn and was hunted for every feast", .9,
      "#17181c", "#1a1b20", params={"tom": False}, head="#17181c", neck="#17181c", crown="#101114", throat="#17181c", bill="#4a4438", leg="#8a8478", rump="#17181c", vent="#f0eee6", tail="#141518", tailTip="#1c1d22", red="#17181c", wat="#f2c81e", thigh="#1a1b20")
def curassow(d):
    drop(d, "^wattle", "snood", "^beard", "spur", "^wingBar", "^wingP", "throatR", "^car"); leaner(d); s = shape(d, "neck"); s["pts"] = [[*p[:3], p[3] * (1 if i == 0 else 1.18)] for i, p in enumerate(s["pts"])]; grow(d, "skull", 1.12, 1.12, 1.1); newbill(d, .05, .016, .0125, curve=30, hook=.1)
    lump(d, "knob", "@wat", (1.1, .35, 0), (.36, .48, .46)); dab(d, "ventW", "@vent", (-.95, -.45, 0), (.35, .55, .7), on="trunk"); c = shape(d, "skull")["c"]
    for i in range(9):
        t = i / 8; x, y = c[0] + .03 - .07 * t, c[1] + .028 + .012 * math.sin(math.pi * t) - .014 * t
        for z in (.005, .016): add(d, horned(f"curl{i}{int(z * 1000)}", [[x, y, z, .0055], [x - .012, y + .028, z * 1.3, .005], [x - .004, y + .046, z * 1.5, .0045], [x + .012, y + .046, z * 1.6, .0035], [x + .016, y + .034, z * 1.6, 0]], "@crown", sides=5))


@bird("guineafowl", "horned screamer", "the anhuma of the Amazon's marshes, a heavy goose-sized bird of 90 cm with a hen's small head: a thin HORN OF GRISTLE as long as a finger curves forward from the brow, two spurs on each wing, big toes for walking on floating plants; greenish black, white-bellied, the neck flecked with white. Its bray carries for miles, and people keep it as a watchman over their hens", 1.62,
      "#26302c", "#eceae0", head="#34403a", crown="#c8ccc0", cheek="#3a443e", throat="#2a322e", neck="#343e3a", neckB="#26302c", bill="#4a443c", leg="#7a766c", rump="#26302c", vent="#eceae0", thigh="#eceae0", tail="#1c2422", tailTip="#1c2422", casque="#ece6d0", red="#34403a", wht="#e4e6dc")
def screamer(d):
    plain(d); drop(d, "casque", "wattle", "hump"); tint(d, back="^neckFeath$"); grow(d, "skull", .84, .86, .84); dab(d, "chest", "@back", (.72, .3, 0), (.5, .72, 1.1), on="trunk"); speckled(d, "nk", "@wht", 20, size=.05, span=(20, 88), rise=(-10, 60), seed=6); c = shape(d, "skull")["c"]
    add(d, horned("quill", [[c[0] + .008, c[1] + .012, 0, .0012], [c[0] + .012, c[1] + .032, 0, .0011], [c[0] + .024, c[1] + .047, 0, .0009], [c[0] + .04, c[1] + .05, 0, 0]], "@casque", mirror=False)); w = shape(d, "wing"); q, _, _ = put_on(w, (.98, .1, .5), (1, 1, 1))
    for i in range(2): add(d, horned(f"wspur{i}", [[q[0] - .018 * i, q[1] - .006 * i, q[2], .0032], [q[0] + .012 - .018 * i, q[1] - .004 - .006 * i, q[2] + .006, .002], [q[0] + .02 - .018 * i, q[1] + .001 - .006 * i, q[2] + .008, 0]], "@casque", bone="wpadL"))
    for i in ("toeM", "toeO", "toeI", "hallux"): s = shape(d, i); s["b"] = [s["a"][j] + (s["b"][j] - s["a"][j]) * (1.5 if j != 1 else 1) for j in range(3)]
    for i in ("tarsus", "tibia"): s = shape(d, i); s["ra"] *= 1.35; s["rb"] *= 1.35


# ---- on the ground ------------------------------------------------------------------------------------------------------
@bird("goose", "magpie goose", "Anseranas of the floodplains of northern Australia, a third kind beside ducks and geese, apart since the dinosaurs: black and white, a KNOB on the crown, a long hooked pinkish bill, long orange legs with hardly a web; it perches in trees", 1.05,
      "#f2f0ea", "#f2f0ea", head="#161618", wing="#1a1a1c", tail="#161618", bill="#d8a090", leg="#e89a34", rump="#f2f0ea", vent="#f2f0ea", chin="#161618", belly="#f2f0ea", web="#e89a34", bare="#d89a86", eye="#3a2416")
def magpie_goose(d):
    bill(d, 1.15, 1.05, .9, hook=.1); lump(d, "knob", "@head", (-.1, 1.05, 0), (.5, .55, .6)); grow(d, "web", .55); grow(d, "tarsus", 1.1); dab(d, "bare", "@bare", (.75, .05, .0), (.5, .62, 1.1)); dab(d, "collar", "@neck", (1.0, .5, 0), (.34, .75, 1.1), on="trunk"); tail(d, 1.15)


@bird("roadrunner", "crested coua", "a ground cuckoo of Madagascar's dry woods, 42 cm: grey-green above, the breast rufous fading to white, a grey crest, round the eye a patch of BARE SKIN, blue edged with violet", .78,
      "#8fa39a", "#b8704a", head="#8a9c96", wing="#7f968e", tail="#4a6a86", tailTip="#3e5c78", bill="#1a1a1c", leg="#1c1c1e", vent="#f4f0e8", thigh="#ece4da", throat="#8fa39a", neck="#93a59d", primTip="#5f766f", eye="#8a2a1c", crest="#8fa39a", crestT="#7d918a", post="#2f62c8", postO="#8a7ad0", covTip="#7f968e", tipW="#f4f2ec", streak="#8fa39a", buff="#b8704a")
def crested_coua(d):
    drop(d, "^bk", "^fl\\d", "^br\\d", "^nk", "^wingP", "crownD"); bill(d, .62, 1.0, 1.0, droop=4, curve=12); grow(d, "post", 1.9, 2.0, 1.2); move(d, "post", .006, 0, .002); grow(d, "postO", 1.3, 1.4, 1.2)
    for r in shape(d, "crest")["rows"]: r["to"] = [r["at"][0] + (r["to"][0] - r["at"][0]) * 1.25 - .01, r["at"][1] + (r["to"][1] - r["at"][1]) * 1.05, r["to"][2]]


@bird("cuckoo", "green-billed malkoha", "the long-tailed cuckoo of the thickets from India to Java, 55 cm and two thirds of it TAIL, graduated, each feather tipped white: oily grey-green, a pale GREEN BILL, a patch of crimson skin round the eye; it builds its own nest", 1.1,
      "#5a6a66", "#98a09a", head="#76827e", wing="#42605a", tail="#37524e", tailTip="#f2f2ee", bill="#8cb85a", leg="#5a6a5a", eye="#8a2a1a", bar="#98a09a", ring="#c2262a", wht="#f2f2ee", vent="#6a746e")
def malkoha(d):
    drop(d, "^ubar", "underW"); bill(d, 1.2, 1.55, 1.3, curve=14); tail(d, 2.0, 1.15, [.62, .82, 1, .82, .62], turn=8); dab(d, "bareEye", "@ring", (.42, .22, .72), (.62, .42, .5))


@bird("thrush", "white-breasted mesite", "one of Madagascar's three mesites, an order of their own: a thrush-like bird of the forest floor, 31 cm, which hardly flies; rufous above, a BROAD LONG TAIL, white breast spotted with black crescents, a cream brow and cheek", 1.3,
      "#8a5030", "#f2ead8", head="#7a4a2e", wing="#86502f", tail="#7c4628", bill="#3a3230", leg="#7a6a60", cheek="#f0e6cc", throat="#f6f2e6", vent="#a8764e", thigh="#9a6a48", neck="#8a7a6e", spot="#1e1814", buff="#f2ead8", brow="#f2e8c8")
def mesite(d): bill(d, 1.15, .9, .9, curve=6); tail(d, 1.5, 1.35, [.86, .95, 1, .95, .86], turn=6); drop(d, "^wingP"); dab(d, "brow", "@brow", (.2, .48, .7), (.95, .14, .5), turn=-6); dab(d, "ear", "@crown", (-.2, .0, .85), (.6, .16, .4), turn=-10); grow(d, "rump", 1.1, 1.15, 1.2)


@bird("pigeon", "pin-tailed sandgrouse", "the bird of steppe and desert from Spain to India, 36 cm with its PINS: sand and olive scaled with yellow, a chestnut breast band between two black lines, a black eye stripe; the cock soaks his belly feathers at a pool and flies the water forty kilometres to the chicks", .95,
      "#a89860", "#f2ece0", head="#c0a468", wing="#a8985c", tail="#9a8a58", tailTip="#e8e2d0", bill="#8a949a", leg="#c8b898", rump="#9a8c5c", vent="#f4f0e6", thigh="#f2ece0", neck="#a8a268", throat="#1a1614", cheek="#d8a04a", eye="#2a1a10", cere="#8a949a", purple="#a8a268", gcovTip="#8a3c20", covTip="#e0d088", prim="#8a8a84", primTip="#3a3834", secTip="#e8e0cc", blk="#171412", chest="#a8562c")
def sandgrouse(d):
    drop(d, "cere", "neckSheen", "^wingP"); bill(d, .62, .95, 1); grow(d, "skull", .92, .9, .92); dab(d, "chest", "@chest", (.86, .1, 0), (.24, .95, 1.1), on="trunk", turn=12); dab(d, "lineU", "@blk", (1.0, .55, 0), (.05, .9, 1.1), on="trunk", turn=28); dab(d, "lineL", "@blk", (.66, -.3, 0), (.045, .95, 1.1), on="trunk", turn=6)
    dab(d, "eyeS", "@blk", (-.15, .1, .8), (.75, .09, .5), turn=-4); speckled(d, "scale", "@covTip", 34, size=.075, span=(10, 88), rise=(15, 80), seed=4, asp=.7); dab(d, "chestnut", "@gcovTip", (-.1, .15, 1e-5), (.55, .16, 1.6), on="wing")
    t = shape(d, "tail"); m = t["rows"][2]; u = [m["to"][j] - m["at"][j] for j in range(3)]
    for z in (.004, -.004): add(d, horned(f"pin{'L' if z > 0 else 'R'}", [[m["at"][0] + u[0] * f, m["at"][1] + u[1] * f, z * (1 - .3 * f), r] for f, r in ((.5, .0045), (1, .0034), (1.45, .002), (1.85, 0))], "@blk", bone="body", mirror=False, sides=5))


@bird("ibis", "limpkin", "the crying bird of the swamps from Florida to Argentina, 66 cm, alone in its family between rail and crane: brown, neck and back STREAKED WHITE, a long bill nearly straight, its tip bent a little to the right to draw the apple snail out of its shell", 1.18,
      "#4a382a", "#57432f", head="#6a5440", wing="#46352a", tail="#3c2c22", bill="#a88a50", leg="#4e5248", neck="#665040", cheek="#8a7560", throat="#b8a890", eye="#5a3a1c", wht="#f0ece0", vent="#3c2c22")
def limpkin(d):
    newbill(d, .125, .0095, .007, droop=12, curve=22); speckled(d, "fl", "@wht", 46, size=.06, span=(-88, 88), rise=(0, 80), seed=7, asp=2.2); speckled(d, "fw", "@wht", 26, on="wing", size=.055, seed=3, asp=2.0)
    P = shape(d, "neck")["pts"]
    for i in range(18):
        f = .25 + .72 * i / 17; j = min(int(f * (len(P) - 1)), len(P) - 2); t = f * (len(P) - 1) - j; a = [P[j][k] + (P[j + 1][k] - P[j][k]) * t for k in range(4)]; z = a[3] * (.9 if i % 2 else .55)
        paints(d, f"nk{i}", "ell", "@wht", .0006, bone="neck" if f < .5 else "neck2", c=[a[0] + a[3] * (.75 if i % 3 else -.4), a[1], z], r=[.004, .0075, .005], mirror=True)


# ---- of the night -------------------------------------------------------------------------------------------------------
@bird("potoo", "tawny frogmouth", "the frogmouth of Australia's gum trees, 42 cm, a broken branch by day: silver grey streaked black, a HUGE BROAD BILL hooked like a beak and wide as the head, a tuft of bristles over it, orange eyes; it pounces on mice and beetles by night", 1.15,
      "#8e8a84", "#a09c94", head="#908c86", wing="#837e77", tail="#8a857d", bill="#6a655c", leg="#7a7266", crown="#7c7770", cheek="#9a958c", throat="#a8a49b", covTip="#c8c2b6", gcovTip="#b8a890", secTip="#b0a898", prim="#5e5a54", primTip="#4a4640", eye="#f0922a", dark="#2a2826", lid="#7c7770", talon="#3a3530", tuft="#5a5650", rust="#8a5a38")
def frogmouth(d):
    newbill(d, .04, .015, .0235, droop=-4, curve=40, hook=.1); grow(d, "skull", 1.12, 1.08, 1.12); tail(d, .8); dab(d, "rust", "@rust", (-.1, .5, 1e-5), (.55, .12, 1.6), on="wing")
    s = shape(d, "skull"); c, r = s["c"], s["r"]
    for i in range(7): z = (i - 3) * r[2] * .17; add(d, horned(f"tuft{i}", [[c[0] + r[0] * .72, c[1] + r[1] * .38, z, r[0] * .085], [c[0] + r[0] * 1.15, c[1] + r[1] * (.95 + .12 * (i % 2)), z * 1.25, r[0] * .05], [c[0] + r[0] * 1.38, c[1] + r[1] * (1.45 + .25 * (i % 2)), z * 1.5, 0]], "@tuft", mirror=False, sides=4))


@bird("potoo", "owlet-nightjar", "the smallest of the night birds of Australia and New Guinea, 22 cm, looking like a tiny owl that borrowed a possum's face: big dark eyes that do not shine, two black bands over the crown, long BRISTLES round a small bill; it sits by day in a tree hole", .6,
      "#8c8880", "#cfc9bd", head="#a39c90", wing="#837d74", tail="#8f887d", bill="#2c2824", leg="#d8b0a0", crown="#8c857a", cheek="#d8c8ae", throat="#ded8cc", neck="#c0b8aa", covTip="#a8a296", gcovTip="#a8a296", secTip="#a8a296", prim="#6a645c", primTip="#5a544c", eye="#1a100a", dark="#2a2622", lid="#a39c90", talon="#3a3430")
def owlet_nightjar(d):
    drop(d, "^streak", "brow", "mal"); bill(d, .75, .8, .6); tail(d, .95, .9); grow(d, "skull", 1.18, 1.18, 1.08); dab(d, "bandF", "@dark", (.25, .82, 0), (.16, .3, .85)); dab(d, "bandN", "@dark", (-.72, .3, 0), (.14, .7, .9)); dab(d, "earD", "@dark", (-.1, -.15, .9), (.1, .55, .3), turn=12); bands(d, "ub", "@covTip", 9, .75, -.5, w=.014)
    s = shape(d, "skull"); c, r = s["c"], s["r"]
    for i in range(6): a = -.9 + .42 * i; add(d, horned(f"whisk{i}", [[c[0] + r[0] * .8, c[1] + r[1] * (.0 - .07 * i), r[2] * .4, r[0] * .022], [c[0] + r[0] * 1.35, c[1] + r[1] * (.15 + .55 * math.sin(a)), r[2] * .9, r[0] * .014], [c[0] + r[0] * 1.7, c[1] + r[1] * (.3 + .95 * math.sin(a)), r[2] * 1.35, 0]], "@dark", sides=3))


@bird("nightjar", "oilbird", "guacharo, the cave bird of the northern Andes and Trinidad, 45 cm, the only night bird that eats fruit: foxy brown strewn with WHITE SPOTS edged black, a strong HOOKED BILL; thousands find their way through the dark by clicking, and the fat chicks gave lamp oil", 1.65,
      "#8a5430", "#9a683e", head="#8c5632", wing="#84502e", tail="#80502f", bill="#d0bca0", billLo="#c8b294", leg="#d8a898", crown="#7e4a2a", neck="#8c5834", throat="#a0704a", vent="#a47446", prim="#5e3a24", primTip="#3c2618", eye="#1c0e08", dark="#4a2c1a", buff="#8a5430", wht="#f4f0e6", covTip="#8a5430", gcovTip="#8a5430", secTip="#84502e", lid="#6a3e24", talon="#5a4434")
def oilbird(d):
    drop(d, "^scap", "^st\\d", "^wingP", "^wingBar", "moust", "bar", "crownD"); newbill(d, .019, .007, .0075, curve=34, hook=.28); speckled(d, "sp", "@wht", 34, size=.07, span=(-80, 85), rise=(-20, 60), seed=5); speckled(d, "sw", "@wht", 16, on="wing", size=.055, seed=8); tail(d, 1.1)


@bird("swift", "edible-nest swiftlet", "the small brown swift of the sea caves of Borneo, Java and Siam, 12 cm, which builds its nest of nothing but its own hardened SPITTLE: the white cups taken down from bamboo ladders for the soup of the Chinese table. It clicks its way through the dark", .7,
      "#3e342c", "#7a6c5e", head="#3a3029", wing="#332a24", tail="#332a24", bill="#1a1614", leg="#2a2420", rump="#8a7c6c", throat="#847666", vent="#7a6c5e", fore="#5a4c40", lid="#2a221c")
def swiftlet(d): tail(d, .85, 1, [.94, .97, .95, .97, .94])


# ---- of water, and the great ones ---------------------------------------------------------------------------------------
@bird("stork", "openbill", "the Asian openbill of the paddy fields from India to Siam, 70 cm, the smallest stork: grey-white with black wings, and a bill whose halves MEET ONLY AT THE TIP, a gap between them that holds the snail while the lower one cuts it out", .74,
      "#dcdcd8", "#e6e6e2", head="#e0e0dc", wing="#d8d8d4", tail="#1a1a1c", bill="#a89a84", leg="#c89a88", sec="#161618", secTip="#121214", prim="#151517", primTip="#101012", tert="#161618", tertTip="#121214", eye="#8a8a84", blk="#1a1a1a", pcov="#161618", pcovTip="#101012", wpad="#cacac6")
def openbill(d):
    bill(d, .78, 1.25, 1.1); over(d, "web", color="@leg")
    for id, up in (("upperBill", 1), ("lowerBill", -1)):
        P = shape(d, id)["pts"]; o = P[0]; n = math.dist(o[:2], P[-1][:2]); N = []
        for i in range(8):
            f = i / 7; x = min(int(f * (len(P) - 1)), len(P) - 2); t = f * (len(P) - 1) - x; p = [P[x][j] + (P[x + 1][j] - P[x][j]) * t for j in range(5)]; p[1] += up * n * (.035 if up > 0 else .075) * math.sin(math.pi * f) ** 1.2; p[3] = max(p[3], o[3] * .42 * (1 - f)) if i < 7 else 0; N.append(p)
        shape(d, id)["pts"] = N


@bird("heron", "black heron", "the umbrella bird of Africa's shallows, 50 cm: slate black with YELLOW FEET and a shaggy nape; fishing it throws both wings over its head into a dark tent, and the fish swim into the shade", .58,
      "#22252a", "#25282d", grey="#23262b", dark="#1b1d21", white="#24272c", pale="#2a2d33", black="#17191c", bill="#141416", leg="#1c1c1e", eye="#f0c83a", foot="#f0c03a")
def black_heron(d):
    drop(d, "^dash"); tint(d, foot="^toe|^hallux")
    for i in range(7): a = i / 6; add(d, horned(f"shag{i}", [[.285 - .018 * a, .892 - .03 * a, .004 * (i % 3 - 1), .0045], [.235 - .03 * a, .87 - .05 * a, .009 * (i % 3 - 1), .0034], [.2 - .035 * a, .825 - .06 * a, .012 * (i % 3 - 1), 0]], "@black", mirror=False, sides=4))


@bird("secretary-bird", "red-legged seriema", "the runner of the Brazilian savanna and the pampas' edge, 80 cm tall, the last living kin of the terror birds: grey-brown finely waved, a BRUSH OF STIFF FEATHERS standing over a red bill, long red legs, blue skin round the eye; it beats a snake to death on a stone and sings at dawn for a kilometre", .66,
      "#a5937c", "#e0d6c6", head="#b0a08a", wing="#93826c", tail="#8a7c6a", tailTip="#f0ece2", bill="#d8402a", leg="#d85a44", rump="#a5937c", vent="#f0e8da", thigh="#e0d6c6", neck="#b8a892", throat="#d0c2ae", eye="#e0c040", blk="#2c2622", face="#7a9ab8", quill="#8a7a66", quillT="#6a5c4c", tband="#2a2420", lid="#7a9ab8", talon="#3a2a24", sec="#4a4036", secTip="#c8bca8", prim="#3a322a", primTip="#2e2822", covTip="#b8a890", gcovTip="#d0c4b0")
def seriema(d):
    drop(d, "ventB", "rumpB", "^wingP", "quills", "faceL"); bill(d, .85, .9, .9); grow(d, "face", .7, .6, .9); tail(d, .95, .8, [.8, .9, 1, 1, .9, .8]); bands(d, "nw", "@gcovTip", 7, .5, -.6, w=.012, on="wing"); crest(d, 11, (.95, .5), (-62, -12), "@quill", at=(22, 70), w=.05, bow=-22)


@bird("condor", "Argentavis", "the giant teratorn of Argentina six million years ago, among the largest birds that ever flew: five to six metres from wing tip to wing tip, seventy kilos, a long hooked bill; it rode the winds of the pampas and swallowed hares whole", 1.95,
      "#3a322c", "#6a5c4e", head="#a87a5c", wing="#332c27", tail="#2a2420", bill="#8a7a62", leg="#8a8274", neck="#8a7460", crown="#7a5a46", cheek="#b0825f", throat="#b88a68", vent="#6a5c4e", thigh="#5a4c40", gcovTip="#8a7c6c", covTip="#54493f", secTip="#4a4038", ruff="#6a5c4e", comb="#a87a5c", tipC="#5a4c3c", lid="#7a5a46", eye="#c88a2a", params={"cock": False})
def argentavis(d): drop(d, "^comb", "wattleT", "^wingP"); newbill(d, .125, .046, .027, droop=6, curve=12, hook=.2); grow(d, "ruff", .85, .8, .78); grow(d, "ruffB", 1, .9, .85)


@bird("tern", "Ichthyornis", "the toothed seabird of the chalk sea of Kansas, ninety million years ago, 25 cm: a tern in shape and ways, but the long jaws SET WITH TEETH behind a horny tip; the bird that showed Darwin's friends where birds came from", .85,
      "#8a929a", "#f0efea", head="#f0efea", wing="#7e868e", tail="#c8ccd0", bill="#4a4640", leg="#8a7a6a", crown="#4a5058", cap="#4a5058", prim="#3a3e44", primTip="#24272b", secTip="#c8ccd0", web="#8a7a6a", tooth="#f4f0e2")
def ichthyornis(d):
    bill(d, 1.1, 1.15, 1); tail(d, .55, 1, [.9, .95, 1, .95, .9]); teeth(d, 9)


def teeth(d, n, f0=.18, f1=.86, size=.5):
    """small pointed teeth along both jaws"""
    U, L = shape(d, "upperBill")["pts"], shape(d, "lowerBill")["pts"]; a, b = U[0], U[-1]; far = math.dist(a[:2], b[:2]); r = a[3]
    for i in range(n):
        f = f0 + (f1 - f0) * i / (n - 1)
        for id, P, s in (("toothU", U, -1), ("toothL", L, 1)):
            g = min(.98, f + (.03 if s > 0 else 0)); k = g * (len(P) - 1); j = min(int(k), len(P) - 2); q = [P[j][m] + (P[j + 1][m] - P[j][m]) * (k - j) for m in range(4)]; h = r * size * (1 - .4 * f)
            add(d, horned(f"{id}{i}", [[q[0], q[1], q[3] * .72, h * .3], [q[0] - h * .1, q[1] + s * h, q[3] * .74, 0]], "@tooth", sides=4))


@bird("kingfisher", "Longipteryx", "one of the Enantiornithes, the `opposite birds` that ruled the air until the great dying, from the lakes of Liaoning, 120 million years ago: a kingfisher's size and stance, a LONG SNOUT with hooked teeth only at its tip, claws on the wing; it had no fan of a tail", .98,
      "#4a5a6a", "#d8c8a8", head="#3c4a58", wing="#3e4c5a", tail="#34404c", bill="#5a5248", leg="#8a7a64", rump="#4a5a6a", vent="#e4d8c0", cheek="#54626e", throat="#ece2cc", neck="#465462", covTip="#7a8a96", gcovTip="#8a98a2", primTip="#20282f", cyan="#4a5a6a", wht="#ece2cc", ear="#c87a3a", spot="#8a98a2", tooth="#f4f0e2", claw="#2a2420")
def longipteryx(d):
    newbill(d, .05, .0052, .0044, droop=1, curve=3); teeth(d, 3, .78, .95, .8); drop(d, "rumpStripe", "neckW"); tail(d, .75, .8); w = shape(d, "wing")["c"]
    for i in range(2): add(d, horned(f"wclaw{i}", [[w[0] + .018 - .004 * i, w[1] + .008, w[2] + .002, .0008], [w[0] + .022 - .004 * i, w[1] + .006, w[2] + .004, .0006], [w[0] + .0225 - .004 * i, w[1] + .002, w[2] + .004, 0]], "@claw", bone="wpadL", sides=4))


# ---- in the trees -------------------------------------------------------------------------------------------------------
@bird("roller", "cuckoo-roller", "the courol of Madagascar and the Comoros, 45 cm, the last of its order: the cock velvet grey with a dark back GLOSSED GREEN AND PURPLE, a big head with a tuft before the eye, a stout bill; its whistle falls over the forest all day, and folk will not harm the bird of lovers", 1.5,
      "#2e4a46", "#b6bcbe", head="#a8aeb2", wing="#34403f", tail="#26302f", bill="#2a2a2c", leg="#c88a6a", neck="#a8aeb2", crown="#8a9296", rump="#34504a", vent="#c8ccce", covTip="#4a7a68", gcovTip="#6a4a78", primTip="#161a1a", turq="#34403f", violet="#3e6a5c", dark="#1a2222", lore="#3a4042", eye="#3a1a12")
def cuckoo_roller(d): drop(d, "tailB", "tailU"); grow(d, "skull", 1.18, 1.14, 1.18); grow(d, "crown", 1.15); bill(d, .95, 1.1, 1.05, hook=.06); tail(d, 1.05, 1.1); crest(d, 5, .5, (-58, -20), "@crown", at=(30, 60), w=.1)


@bird("roller", "dollarbird", "the broad-billed roller from India to Australia, 30 cm: dusky blue-green with a violet throat, a short broad RED BILL and red feet, on each wing a silver-blue disc the size of a dollar that flashes as it tumbles after beetles at dusk", 1.0,
      "#3e6460", "#4a8a8c", head="#3a3a34", wing="#3c6a68", tail="#2a4a7a", bill="#e0402a", leg="#e04a34", neck="#46504a", crown="#34342e", cheek="#3e3e38", throat="#4a48b0", rump="#3e6a66", vent="#58a0a4", covTip="#4a7e7a", gcov="#34609a", gcovTip="#2a4a8a", sec="#2c4a9a", secTip="#20306a", prim="#24305a", primTip="#14182c", turq="#58a0a4", violet="#4a7e7a", dark="#14182c", lore="#2a2a26", coin="#b8d8e4", lid="#e0402a", eye="#2a1410")
def dollarbird(d): drop(d, "backC", "^wingP"); bill(d, .8, 1.15, 1.55, hook=.05); tail(d, .85); dab(d, "coin", "@coin", (-.72, .02, 1e-5), (.11, .3, 1.5), on="wing")


@bird("quetzal", "collared trogon", "the quetzal's small cousin of the forest from Mexico to Bolivia, 25 cm: green head, back and breast, a WHITE BAND and a red belly under it, a yellow bill, the tail square-ended and finely BARRED BLACK AND WHITE beneath; it sits bolt upright and hoots", .74,
      "#2a8a50", "#2a8a50", head="#2a8a50", wing="#8a9294", tail="#2a7a5a", tailTip="#16181a", bill="#e8c83a", leg="#8a7a6e", vent="#d4262c", thigh="#d4262c", crown="#24804a", cheek="#1a1c1c", throat="#1a1c1c", covTip="#9aa2a4", prim="#2a2c2e", primTip="#1c1e20", wpad="#868e90", blk="#1a1c1c", red="#d4262c", streamer="#2a7a5a", streamerT="#2a7a5a", chest="#2a8a50", lid="#e0602a", wht="#f4f2ee", eye="#1a1210", params={"male": True})
def trogon(d):
    drop(d, "streamers", "crestM", "crestF"); dab(d, "collar", "@wht", (.28, -.1, 0), (.09, 1.1, 1.15), on="trunk"); t = shape(d, "tail"); tail(d, 1.0, 1.25, [1, 1, 1, 1, 1]); t["bars"] = {"n": 12, "w": .45, "col": "@wht"}; t["color"] = "@blk"


@bird("cardinal", "speckled mousebird", "the mousebird of Africa's gardens and thorn hedges, 33 cm of which 20 are a STIFF THIN TAIL: mouse brown, a soft crest, red feet whose four toes all turn forward; it creeps through the twigs like a mouse, hangs by its feet to sun its belly and sleeps in clusters", .7,
      "#8a7a68", "#c0a888", head="#93826e", wing="#7e6e5c", tail="#7a6a5a", tailTip="#6a5c4e", bill="#2e2a28", billLo="#d8cbb8", leg="#c8503c", throat="#8a7c6c", cheek="#c8bca8", neck="#8c7c6a", vent="#c8ae88", thigh="#b89e7e", crest="#9a8a74", crestT="#8a7a66", blk="#2e2824", covTip="#8a7a66", primTip="#5a4e42", lid="#5a5048", talon="#3a302a")
def mousebird(d): drop(d, "chin", "maskE"); grow(d, "mask", .7, .8, .9); bill(d, .8, .8, .8); tail(d, 3.0, .55, [.45, .75, 1, .75, .45], turn=6); bands(d, "ub", "@covTip", 8, .8, -.3, w=.014)


@bird("sparrow", "greater honeyguide", "the African bird that leads men to wild bees, 20 cm: it chatters, flies ahead, waits, and when the nest is smoked out and opened it eats the wax; grey-brown, a WHITE CHEEK beside a black throat, a pink bill, white in the tail; its chick hatches in another's nest with a hook to kill by", 1.35,
      "#7c7062", "#e2dcd0", head="#7a6e62", wing="#6a5e50", tail="#4a4038", tailTip="#3a322c", bill="#e0a09a", leg="#6a625a", cheek="#f2f0e8", throat="#1e1a18", neck="#8a7e70", rump="#9a8e7e", gcovTip="#a89a86", covTip="#8a7e6c", bib="#1e1a18", streak="#5a4e42", nape="#7a6e62", gold="#e0c040", wht="#f2f0e8")
def honeyguide(d): drop(d, "^wingP"); newbill(d, .0115, .0036, .004, curve=14); tail(d, 1.15); dab(d, "cheekW", "@wht", (-.15, -.2, .8), (.55, .4, .5)); dab(d, "gold", "@gold", (.62, .4, 1e-5), (.12, .2, 1.5), on="wing"); dab(d, "tailW", "@wht", (-1.15, -.1, .35), (.5, .12, .16), on="trunk")


@bird("kingfisher", "pied kingfisher", "the black-and-white kingfisher of the Nile, painted in the papyrus thickets of the tombs, 25 cm: a shaggy crest, a long black bill, the cock two bands across the breast; it HOVERS over open water and drops on the fish", 1.5,
      "#232326", "#f4f2ec", head="#1e1e20", wing="#2a2a2c", tail="#f0eee8", tailTip="#1e1e20", bill="#141416", leg="#2a2628", crown="#1e1e20", cheek="#1e1e20", throat="#f6f4ee", neck="#f4f2ec", covTip="#f0eee8", gcovTip="#f4f2ec", secTip="#f0eee8", primTip="#f0eee8", cyan="#232326", wht="#f6f4ee", ear="#1e1e20", spot="#f4f2ec", eye="#1a1210", blk="#1a1a1c")
def pied_kingfisher(d):
    drop(d, "rumpStripe", "moustache"); newbill(d, .05, .0056, .0046); tail(d, 1.25); grow(d, "ear", 1, 1.2, 1); dab(d, "browW", "@wht", (.1, .42, .8), (1.0, .17, .4), turn=-6); dab(d, "band1", "@blk", (.72, .25, 0), (.09, .95, 1.1), on="trunk", turn=12); dab(d, "band2", "@blk", (.48, .2, 0), (.03, .95, 1.1), on="trunk", turn=8)
    crest(d, 9, .75, (35, 88), "@crown", at=(60, 150), w=.13); speckled(d, "bk", "@wht", 22, size=.07, span=(15, 88), rise=(25, 80), seed=3, asp=.6); speckled(d, "wk", "@wht", 16, on="wing", size=.06, seed=6)


# ---- parrots ------------------------------------------------------------------------------------------------------------
@bird("grey-parrot", "amazon parrot", "the yellow-headed amazon, loro, of the Maya forest, 36 cm: thickset and short-tailed, grass green, the HEAD YELLOW, red at the bend of the wing and in the secondaries; the best talker of the Americas, kept in the houses of the Maya", 1.08,
      "#3e9a3e", "#58ac4c", head="#f0cc3a", wing="#3a923a", tail="#4a9a3c", tailTip="#a8c840", bill="#e0d0b4", leg="#9a948c", rump="#4aa444", vent="#8ac04a", crown="#f2d040", cheek="#f0cc3a", throat="#e4cc44", neck="#8ab83e", covTip="#2e7c34", gcovTip="#2e7c34", sec="#3a923a", secTip="#24408a", prim="#2a4a8a", primTip="#1a2a4e", face="#f0e8d8", scal="#4aa444", lid="#f0ece0", talon="#4a443e", red="#d0302a", eye="#e07a2a")
def amazon(d): drop(d, "rumpP"); grow(d, "face", .55, .6, .8); dab(d, "bend", "@red", (.86, .1, 1e-5), (.12, .5, 1.5), on="wing"); dab(d, "spec", "@red", (-.5, .05, 1e-5), (.12, .3, 1.5), on="wing"); tail(d, 1.12, 1.15)


@bird("budgie", "sun conure", "the sun parakeet of the savannas of Guyana and northern Brazil, 30 cm: blazing YELLOW AND ORANGE, green in the wing, a deep black bill and a long wedge of a tail; loud flocks", 1.62,
      "#f2c024", "#f0862a", head="#f29a28", wing="#f0c42e", tail="#6a8a34", tailTip="#2a5a8a", bill="#1e1c1c", leg="#7a7672", rump="#f0b428", vent="#f2b02c", thigh="#f0902a", crown="#f4b428", cheek="#ec6a24", throat="#f2982a", neck="#f4b428", gcov="#5aa03c", gcovTip="#3a8a48", covTip="#f4cc3c", sec="#3a8a48", secTip="#2a5a8a", prim="#2a5a8a", primTip="#1a2a4a", bar="#f2c024", violet="#ec6a24", blk="#1e1c1c", cere="#e8e4dc", lid="#f0ece4")
def sun_conure(d): drop(d, "^tsp", "^hbar", "^bbar", "^wingBar", "violet", "greenU", "cere"); bill(d, 1.3, 1.3, 1.35); grow(d, "skull", 1.12); dab(d, "ring", "@lid", (.38, .1, .78), (.34, .36, .4)); tail(d, 1.0, 1.5); grow(d, "breast", 1, 1.1, 1.15)


@bird("kea", "Dracula parrot", "Pesquet's parrot of the cloud forests of New Guinea, 46 cm: black above with a scaled grey breast, BLOOD RED below and in the wing, the face BARE AND BLACK with a long slim hooked bill like a vulture's, so that it feeds deep in sticky figs without soiling itself", .95,
      "#1c1b1d", "#c01f22", head="#1a1a1c", wing="#1c1b1d", tail="#19181a", bill="#141416", leg="#2c2a2c", rump="#b81e22", vent="#c01f22", throat="#1a1a1c", neck="#1e1d1f", gcov="#c42226", gcovTip="#a81c20", covTip="#1c1b1d", sec="#c42226", secTip="#1c1b1d", prim="#1a191b", primTip="#121113", edge="#121113", lid="#26262a", talon="#1a1a1c", eye="#5a2418", chest="#4a4a4e")
def dracula_parrot(d): bill(d, 1.05, .78, .8); dab(d, "chest", "@chest", (.72, .15, 0), (.34, 1.0, 1.1), on="trunk", kc=.2); grow(d, "skull", .92, .9, .88); bands(d, "sc", "@back", 4, .9, .5, w=.02); dab(d, "redW", "@gcov", (-.1, .1, 1e-5), (.35, .5, 1.5), on="wing"); dab(d, "eyeRed", "@under", (-.45, .25, .85), (.1, .12, .3))


# ---- small songbirds ----------------------------------------------------------------------------------------------------
@bird("robin", "pied flycatcher", "the little black-and-white flycatcher of Europe's oak woods, 13 cm: the cock coal black above, white below, a WHITE SPOT over the bill and a broad white patch in the wing; it darts from a twig after a fly and back; winters in West Africa", .93,
      "#1c1a1c", "#f6f4ee", head="#1c1a1c", wing="#221f20", tail="#1a181a", bill="#161416", leg="#1a181a", cheek="#1c1a1c", throat="#f6f4ee", vent="#f6f4ee", thigh="#f0eee8", belly="#f6f4ee", red="#f6f4ee", grey="#1c1a1c", wht="#f6f4ee", gcovTip="#f6f4ee", eye="#0c0806")
def pied_flycatcher(d): drop(d, "face", "greyEdge"); newbill(d, .0125, .0022, .0029, curve=8); grow(d, "trunk", 1, .95, .95); dab(d, "foreW", "@wht", (.86, .36, 0), (.2, .2, .42)); dab(d, "patch", "@wht", (-.25, .1, 1e-5), (.2, .6, 1.5), on="wing"); tail(d, 1.05); dab(d, "cheekB", "@head", (.1, -.1, .75), (.85, .42, .5))


@bird("zebra-finch", "common waxbill", "the tiny finch of Africa's tall grass, 11 cm, in flocks like mice: soft brown finely BARRED all over, a bill of sealing-wax red and a RED STREAK THROUGH THE EYE, a red wash on the belly", 1.08,
      "#8c7864", "#cdb8a2", head="#8a7866", wing="#85715e", tail="#6e5c4c", bill="#e0302a", leg="#5a4a40", cheek="#e8dccc", throat="#f0e6da", neck="#8f7c69", vent="#2a2220", thigh="#bca48c", rump="#8c7864", orange="#e8dccc", blk="#d8302a", wht="#e8dccc", chest="#d85a4a", grey="#8a7866", bar="#6a5848", covTip="#7a6654", gcovTip="#7a6654")
def waxbill(d):
    drop(d, "tear", "lore", "breastBar", "^zbar", "^fspot", "flank"); dab(d, "eyeRed", "@blk", (.25, .12, .7), (.85, .17, .6), turn=-4); dab(d, "bellyRed", "@chest", (.1, -.85, 0), (.5, .35, .5), on="trunk", kc=.3); bands(d, "ub", "@bar", 11, .85, -.8, w=.014); bands(d, "wb", "@bar", 7, .5, -.6, w=.014, on="wing"); tail(d, 1.2, .9, [.8, .92, 1, .92, .8]); bill(d, .92, .9, .9)


@bird("bullfinch", "pine grosbeak", "the big tame finch of the northern taiga, 22 cm, feeding on rowans in the towns in hard winters: the cock RASPBERRY RED over grey, a stubby hooked black bill, two white bars in a dark wing, a long notched tail", 1.42,
      "#b8485a", "#c2566a", head="#c44c5e", wing="#35343a", tail="#323138", bill="#2c2a2c", leg="#3a3434", crown="#c24a5c", cheek="#c8586a", throat="#c65266", rump="#c05266", vent="#9a969a", thigh="#a09a9e", neck="#bc4a5c", covTip="#f0eae8", gcovTip="#f0eae8", secTip="#c8c0c0", blk="#3a2e32", red="#c44c5e", wht="#f0eae8", tert="#2e2d32", tertTip="#e8e0de", dark="#6a3a46")
def pine_grosbeak(d): drop(d, "cap", "nape", "ventW"); grow(d, "mask", .55, .7, .7); bill(d, .95, .9, .9, hook=.14); tail(d, 1.4, 1, [1.05, 1, .92, 1, 1.05]); speckled(d, "bk", "@dark", 16, size=.08, span=(20, 85), rise=(30, 80), seed=4); dab(d, "bar2", "@gcovTip", (.55, .1, 1e-5), (.045, .75, 1.5), on="wing"); dab(d, "greyF", "@vent", (-.2, -.5, .6), (.6, .4, .5), on="trunk", kc=.25)


@bird("canary", "paradise tanager", "the sevenfold bird, sete-cores, of the crowns of the Amazon forest, 14 cm: a mask of APPLE-GREEN SCALES, a violet throat, turquoise below, a velvet black back and a rump red as a coal", 1.12,
      "#141416", "#34b4dc", head="#8ad23a", wing="#17171a", tail="#141416", bill="#1a1a1c", leg="#1e1e20", neck="#141416", crown="#90d83e", cheek="#8ad23a", throat="#5a3ab8", rump="#e8402a", vent="#141416", thigh="#2aa0cc", covTip="#2a7ad0", gcovTip="#2a4ab8", streak="#141416", blk="#141416", vio="#5a3ab8", eye="#2a1410")
def paradise_tanager(d): drop(d, "^streak", "^wingP"); bill(d, .95, .78, .85); dab(d, "nape", "@blk", (-.7, .05, 0), (.42, 1.0, 1.1)); dab(d, "bib", "@vio", (1.0, .35, 0), (.3, .6, .8), on="trunk"); dab(d, "mid", "@blk", (-.1, -.9, 0), (.8, .25, .35), on="trunk"); dab(d, "should", "@covTip", (.6, .3, 1e-5), (.25, .4, 1.5), on="wing"); dab(d, "rumpR", "@rump", (-.8, .6, 0), (.4, .5, .9), on="trunk"); dab(d, "ring", "@blk", (.5, .1, .75), (.25, .22, .35))


@bird("tit", "masked flowerpiercer", "a small thief of the high Andes' cloud forest, 14 cm: deep blue with a BLACK MASK and a red eye; its bill is turned UP with a hook, to hold a long flower and prick a hole in its base for the nectar, paying the flower nothing", 1.0,
      "#2a4ab0", "#2c50b8", head="#2a4ab0", wing="#25409a", tail="#1e2c5a", bill="#141416", leg="#2a2426", cheek="#141416", throat="#141416", crown="#3458c0", neck="#2a4ab0", rump="#2c50b8", vent="#2c4aa8", thigh="#26409c", gcovTip="#2e52b8", secTip="#2e52b8", covTip="#2e52b8", primTip="#16203e", blk="#141416", wht="#141416", stripe="#2c50b8", eye="#d8301e")
def flowerpiercer(d): drop(d, "napeW", "stripe", "bib", "^wingP", "cheekW"); dab(d, "mask", "@blk", (.5, -.1, .4), (.75, .62, .75)); bill(d, 1.3, .8, .8, droop=-14, curve=-16, hook=.2); tail(d, 1.0)


@bird("tit", "red-capped manakin", "the dancer of the forest from Mexico to Panama, 10 cm: velvet black, the HEAD FLAMING RED, pale eyes, YELLOW THIGHS, hardly a tail; the cock slides backward along his bough as if on wheels and snaps his wings like a whip before the hens", .74,
      "#161618", "#19191b", head="#e0281e", wing="#151517", tail="#151517", bill="#c8a888", leg="#6a4a3c", cheek="#e0281e", throat="#1a1a1c", crown="#e42e22", neck="#d8261e", vent="#19191b", thigh="#f2cc2a", gcovTip="#151517", secTip="#151517", primTip="#0e0e10", blk="#161618", wht="#e0281e", stripe="#19191b", eye="#f0ead8")
def manakin(d): drop(d, "napeW", "stripe", "bib", "^wingP", "cheekW"); tail(d, .42, .9); bill(d, .9, .95, 1.15); grow(d, "thigh", 1.1, 1.1, 1.2); grow(d, "breast", 1.05, 1.08, 1.12)


@bird("bullfinch", "green broadbill", "the leaf-green bird of the forests of Malaya, Sumatra and Borneo, 17 cm: round and big-headed, a tuft that all but HIDES THE BROAD BILL, three black bars in the wing and a spot behind the ear; still as a leaf, it eats figs", 1.05,
      "#22b04a", "#2aba54", head="#26b64e", wing="#22b04a", tail="#1e9a42", bill="#2a2c2a", leg="#6a8a5a", crown="#26b64e", cheek="#2cc058", throat="#28b850", rump="#22b04a", vent="#2aba54", thigh="#24aa4a", neck="#22b04a", gcovTip="#22b04a", secTip="#1e9a42", prim="#1a1c1a", primTip="#141614", blk="#121412", red="#26b64e", wht="#26b64e", tert="#22b04a", tertTip="#1e9a42", eye="#140e0a")
def green_broadbill(d): drop(d, "cap", "mask", "nape", "ventW", "rumpW", "^wingP"); bill(d, .8, .8, 1.5); tail(d, .55); lump(d, "tuft", "@crown", (.95, .42, 0), (.42, .4, .5), k=.6); dab(d, "ear", "@blk", (-.5, .0, .85), (.24, .24, .3)); bands(d, "bar", "@blk", 3, .5, -.35, w=.05, on="wing", h=.8); grow(d, "skull", 1.06)


@bird("starling", "red-winged blackbird", "the blackbird of every cattail marsh of North America, 22 cm: the cock glossy black with SCARLET EPAULETTES edged yellow that he spreads from a reed as he sings; winter flocks of a million darken the sky", 1.08,
      "#151517", "#17171a", head="#151517", wing="#151517", tail="#131315", bill="#1e1c1e", leg="#1e1c1e", eye="#1a120e", red="#d8281e", gold="#f0cc4a", patch="#151517")
def red_winged(d): drop(d, "^spk", "^wingP", "^gloss"); bill(d, .8, 1.1, 1.05); tail(d, 1.55, 1.05, [.94, .98, 1, .98, .94]); dab(d, "epaul", "@red", (.62, .4, 1e-5), (.28, .5, 1.5), on="wing"); dab(d, "epaulY", "@gold", (.52, -.22, 1e-5), (.3, .14, 1.5), on="wing")


@bird("shrike", "great kiskadee", "bem-te-vi, kis-ka-dee: the big loud tyrant flycatcher from Texas to Argentina, 24 cm: YELLOW below, a head striped BLACK AND WHITE with a hidden golden crown, rufous wings, a stout black bill; on every wire and roof, after flies, fish and other birds' eggs", 1.42,
      "#8a6e48", "#f4d828", head="#161616", wing="#8a5c38", tail="#86552f", bill="#161616", leg="#1e1c1c", cheek="#161616", throat="#f6f4ee", neck="#8a6e48", rump="#8e6a42", vent="#f4d828", thigh="#f0d42a", crown="#161616", blk="#161616", wht="#f6f4ee", gold="#f0c020", covTip="#b07a4c", gcovTip="#b88050", secTip="#b88050", lid="#161616", talon="#1a1818")
def kiskadee(d): drop(d, "^wingP", "tailSide", "nape", "maskF", "mask"); newbill(d, .023, .0044, .0048, curve=10, hook=.12); tail(d, .85); dab(d, "browW", "@wht", (.05, .45, .7), (1.08, .2, .55), turn=-4); dab(d, "napeW", "@wht", (-.88, .35, 0), (.22, .2, .8)); dab(d, "goldC", "@gold", (-.05, 1.0, 0), (.4, .25, .2)); grow(d, "throatW", 1.25, 1.3, 1.25)


@bird("starling", "satin bowerbird", "the builder of Australia's eastern forests, 32 cm: the cock glossy BLUE-BLACK with a violet eye and a pale bill; of sticks he makes an avenue on the forest floor, paints it with chewed berries and lays out before it everything BLUE he can find: feathers, flowers, pegs, bottle tops", 1.5,
      "#1c2450", "#1a2048", head="#1e2858", wing="#161a34", tail="#161c3c", bill="#b8c0b0", leg="#b0a878", eye="#7a4ae0", primTip="#10121e")
def satin_bowerbird(d): drop(d, "^spk", "^wingP", "^gloss"); bill(d, .72, 1.4, 1.35, curve=10); grow(d, "breast", 1, 1.08, 1.1); tail(d, 1.15, 1.15, [1, 1, 1, 1, 1]); grow(d, "skull", 1.05, 1.08, 1.08)


if __name__ == "__main__":
    for n in sys.argv[1:] or looks.LOOKS: looks.write(n)
