"""gen_asian_elephant.py -- THE ASIAN ELEPHANT (2026-12-30), made of the African one as it stands (assets/creatures/mammals/
elephant.json): the same animal but for what tells the two apart. Written folded.
    python3 code/tools/creaturegen/giants/gen_asian_elephant.py"""
import copy, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
from creaturefold import read, write, CREATURES   # noqa: E402

SIZE = .9        # (a bull 2.75 m at the shoulder; the African one 3.05)
EAR = .6         # (the ear's outline drawn in toward its root)
d = read(os.path.join(CREATURES, "mammals/elephant.json"))
S = {s["id"]: s for s in d["sculpt"]["shape"]}
order = [s["id"] for s in d["sculpt"]["shape"]]


def put(id, after, **kw):
    """a shape changed, or a new one after another"""
    if id not in S: S[id] = {"id": id}; order.insert(order.index(after) + 1, id)
    S[id].update(kw)


# ---- the BACK arched, highest in its middle, the rump falling away steeply; the belly level
put("withers", None, c=[.7, 2.44, 0], r=[.66, .42, .56])
put("neck", None, c=[1.42, 2.38, 0], r=[.46, .56, .54])
put("back", None, c=[-.08, 2.5, 0], r=[1.0, .56, .7], k=.26)
put("rump", None, c=[-.88, 2.12, 0], r=[.74, .56, .7], rot=[0, 0, 32])
put("belly", None, c=[-.1, 1.88, 0], r=[1.08, .62, .84])
# ---- the HEAD the highest point: two domes with a furrow between them, the brow under them hollow
put("skull", None, c=[1.95, 2.46, 0], r=[.58, .6, .5])
put("forehead", None, c=[2.2, 2.52, 0], r=[.3, .42, .4], rot=[0, 0, -10])
put("temple", None, c=[1.97, 2.87, .2], r=[.38, .32, .25], k=.1)
put("furrow", "temple", type="ell", color="@skin", k=.08, bone="head", c=[1.95, 2.82, 0], r=[.34, .24, .2])
put("cheek", None, r=[.37, .32, .24])
# ---- the EARS small, no higher than the head, their top edge folded forward, the lower corner pointed; pink at the rim
ear = S["ear"]; low, high = ear["root"]; mid = [(a + b) / 2 for a, b in zip(low, high)]
ear["edge"] = [[mid[0] + (p[0] - mid[0]) * EAR, mid[1] - .05 + (p[1] - mid[1]) * (EAR if p[1] > mid[1] else .74), mid[2] + (p[2] - mid[2]) * EAR, *p[3:]] for p in ear["edge"]]
ear["root"] = [[mid[k] + (p[k] - mid[k]) * .72 - (.03 if k == 1 else 0) for k in range(3)] for p in ear["root"]]
ear["curl"] = -.2
# ---- the TUSKS slimmer and shorter; the TRUNK smoother, one finger at its tip
tusk = S["tusk"]; a = tusk["pts"][0]
tusk["pts"] = [[a[k] + (p[k] - a[k]) * .8 for k in range(3)] + [p[3] * .7] for p in tusk["pts"]]
put("sheath", None, r=[.14, .13, .11])
S["trunk"].pop("pat", None)
put("trunkTip", None, c=[2.76, .4, 0], r=[.055, .035, .03])
# ---- five nails to a fore foot, four to a hind one
def nails(stem, n, spread, c, r):
    like = {k: v for k, v in S[stem + "0"].items() if k != "id"}
    for i in range(n):
        t = math.radians(-spread + 2 * spread * i / (n - 1))
        put(f"{stem}{i}", f"{stem}{i - 1}", **{**copy.deepcopy(like), "c": [c[0] + r[0] * math.cos(t), like["c"][1], c[1] + r[1] * math.sin(t)], "rot": [0, -math.degrees(t), 0]})
nails("nail", 5, 60, (1.17, .48), (.25, .235))
nails("hnail", 4, 50, (-.97, .43), (.255, .205))
d["sculpt"]["shape"] = [S[i] for i in order]
d["sculpt"]["eyes"].update({"at": [2.2, 2.42, .4], "from": [2.0, 2.42, 0]})
d["c"].update({"body": "#74706c", "muzzle": "#74706c", "skin": "#716c68", "back": "#625c58", "belly": "#7d7570", "leg": "#625d59", "dust": "#7b716a",
               "ear": "#7a6a63", "earIn": "#a3857b", "trunk": "#776a64", "dark": "#8a7068", "tusk": "#ddd0b0"})


# ---- all of it smaller
def scaled(v): return [scaled(x) for x in v] if isinstance(v, list) else v * SIZE if isinstance(v, (int, float)) and not isinstance(v, bool) else v
def shrink(o, keys):
    for k in keys:
        if k in o: o[k] = scaled(o[k])
shrink(d, ("rear", "front", "head", "muzzle", "eyes"))
shrink(d["legs"], ("front", "hind", "radii", "foot", "kneeH")); shrink(d["tail"], ("path", "r1", "r2")); shrink(d["mount"], ("h",))
for x in d["extras"]:
    if "arc" in x: shrink(x["arc"], ("c", "R", "r1", "r2"))
    shrink(x, ("from", "to", "r1", "r2"))
    for s in [x["raw"]["size"]] if "raw" in x else []: shrink(s, ("a", "b", "c", "r"))
for s in d["sculpt"]["shape"]:
    if s["type"] == "fin": s["edge"] = [scaled(p[:3]) + p[3:] for p in s["edge"]]; shrink(s, ("root", "thick", "innerRim")); s["fair"]["r"] *= SIZE; continue
    shrink(s, ("c", "r", "k", "kc", "a", "b", "ra", "rb", "pts", "fair"))
d["sculpt"]["mesh"]["cell"] *= SIZE; shrink(d["sculpt"]["eyes"], ("at", "from", "r"))


def rounded(v): return round(v, 4) if isinstance(v, float) else [rounded(x) for x in v] if isinstance(v, list) else {k: rounded(x) for k, x in v.items()} if isinstance(v, dict) else v
d["name"] = "asian-elephant"
d["_about"] = ("ASIAN ELEPHANT, a bull 2.75 m at the shoulder: the back arched, highest in its middle, the rump falling away; the head the highest point, "
               "with two domes and a furrow between them; small ears that reach no higher than the head, their upper edge folded over; slim tusks; one finger at the "
               "trunk's tip; five nails to a fore foot and four to a hind one; the trunk, the face and the ears' rims paling to pink. The rest is the African "
               "elephant's (elephant.json). (code/tools/creaturegen/giants/gen_asian_elephant.py)")
write(os.path.join(CREATURES, "mammals/asian-elephant.json"), rounded(d))
print(len(order), "shapes")
