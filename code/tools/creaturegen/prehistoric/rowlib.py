"""ROWS OF A MODEL (2027-01-01): prehistoric species that stand in a near one's plan, each a variant of it with `"own": true` -- its size,
its proportions (`build`: code/js/creatures/proportions.js), its colours, and the crests, horns, plates and teeth of its own, written here
in the base's metres, where they shall be after the build. rows_*.py hold the species; `python3 rows_horned.py [names]` lays them into the
bases' files (everything else in those stays).
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import creaturefold as cf   # noqa: E402

ASSETS = cf.CREATURES
add = lambda a, b, s=1.0: [a[i] + b[i] * s for i in range(3)]
mix = lambda a, b, t: [a[i] + (b[i] - a[i]) * t for i in range(3)]
ROWS, _read = [], {}


def base(path):   # the base as it stands, its shapes by id
    if path not in _read: _read[path] = {s["id"]: s for s in cf.read(f"{ASSETS}/{path}.json")["sculpt"]["shape"] if "id" in s}
    return _read[path]


def row(path, name, about, scale=1, build=(), colors=None, shapes=(), drop="", params=None, **sculpt):
    """a species on the base `path`; `drop`: regular expressions over the ids of the base's shapes that go, one a word"""
    import re
    gone = [i for i in base(path) if any(re.fullmatch(d, i) for d in drop.split())] if drop else []
    own = [s for g in shapes for s in (g if isinstance(g, list) else [g])]; own = [s for s in own if "type" in s or s["id"] in base(path)]   # (a retouch of a shape this base has not: none)
    v = {"own": True, "_about": about, "scale": scale}
    if build: v["build"] = list(build)
    if params: v["params"] = params
    v["colors"] = colors or {}
    shape = [{"id": i, "drop": True} for i in gone if i not in {s["id"] for s in own}] + own
    if shape or sculpt: v["sculpt"] = {**sculpt, "shape": shape}
    ROWS.append((path, name, _round(v)))


def _round(v):
    return {k: _round(x) for k, x in v.items()} if isinstance(v, dict) else [_round(x) for x in v] if isinstance(v, (list, tuple)) else round(v, 4) if isinstance(v, float) else v


def save():
    want = sys.argv[1:]
    for path in dict.fromkeys(p for p, _, _ in ROWS):
        rows = [(n, v) for p, n, v in ROWS if p == path and (not want or n in want)]
        if not rows: continue
        f = f"{ASSETS}/{path}.json"; d = cf.read(f); old = d.get("variants", {})
        d["variants"] = {**old, **dict(rows)}
        cf.write(f, d); print(path, ":", ", ".join(n for n, _ in rows))


# ---- the pieces: bone "head" where none is said ----------------------------------------------------------------
def bezier(p0, p1, p2, t): return mix(mix(p0, p1, t), mix(p1, p2, t), t)


def horn(id, p0, p1, p2, r, color="@horn", bone="head", mirror=True, n=6, blunt=0.0, aspect=1, **o):
    """a horn from p0 (sunk in the body) bent by p1 to its tip p2, r thick at the root; `blunt`: the share of it kept to just before the tip"""
    P = [[*bezier(p0, p1, p2, i / n), r * max(blunt, (1 - i / n) ** .8) if i < n else 0] for i in range(n + 1)]
    return {"id": id, "type": "horn", "bone": bone, "color": color, "pts": P, **({"mirror": True} if mirror else {}), **({"aspect": aspect} if aspect != 1 else {}), **o}


def ell(id, c, r, color="@head", k=.04, rot=None, bone="head", mirror=False, **o):
    return {"id": id, "type": "ell", "bone": bone, **({"color": color} if color else {}), "c": c, "r": r, "k": k, **({"rot": rot if isinstance(rot, list) else [0, 0, rot]} if rot else {}), **({"mirror": True} if mirror else {}), **o}


def tube(id, pts, color="@head", k=.04, bone="head", mirror=False, **o):
    return {"id": id, "type": "tube", "bone": bone, "color": color, "pts": pts, "k": k, **({"mirror": True} if mirror else {}), **o}


def paint(id, c, r, color, rot=None, bone="head", mirror=False, kc=.02): return ell(id, c, r, color, 0, rot, bone, mirror, op="paint", kc=kc)


def sail(id, line, height, color, bone="body", thick=.03, sink=.08, lean=0.0, **o):
    """a fin standing on the back along `line` ([x, y] points), `height` a list of its heights at them; its root sunk in the body"""
    root = [[x, y - sink, 0] for x, y in line]; edge = [[x - lean * h, y + h, 0] for (x, y), h in zip(line, height)]
    return {"id": id, "type": "fin", "bone": bone, "color": color, "root": root, "edge": edge, "thick": thick, "rim": .5, "slope": .15, **o}


# ---- a back's top line, [x, y] from the tail to the head, as the drawn bodies have it
TOPS = {
    "allosaurus": [[-4.85, 2.11], [-3.83, 2.26], [-2.81, 2.4], [-1.79, 2.54], [-.77, 2.635], [-.09, 2.65], [.59, 2.59], [1.27, 2.59], [1.61, 2.7], [1.95, 2.78], [2.29, 2.98], [2.63, 3.11]],
    "giganotosaurus": [[-7.28, 3.17], [-5.73, 3.39], [-4.19, 3.6], [-2.64, 3.83], [-1.61, 3.96], [-.58, 3.99], [.45, 3.95], [1.49, 4.02], [2, 4.06], [2.52, 4.16], [3.03, 4.37], [3.55, 4.63]],
    "baryonyx": [[-4.96, 1.74], [-3.85, 1.9], [-2.38, 2.1], [-1.28, 2.24], [-.17, 2.29], [.57, 2.225], [1.3, 2.24], [1.67, 2.39], [2.04, 2.43], [2.41, 2.58], [2.78, 2.66]],
    "ankylosaurus": [[-4.7, .97], [-3.78, 1.03], [-2.85, 1.21], [-1.92, 1.44], [-1.3, 1.5], [-.9, 1.6], [0, 1.63], [.56, 1.56], [1.18, 1.45], [1.49, 1.44], [1.8, 1.35]],
    "stegosaurus": [[-4.39, 1.51], [-3.52, 1.88], [-2.66, 2.23], [-2.08, 2.43], [-1.51, 2.58], [-1.2, 2.56], [-.93, 2.47], [-.36, 2.465], [.22, 2.37], [.8, 2.3], [1.08, 2.23], [1.37, 1.95], [1.66, 1.73], [1.95, 1.52], [2.1, 1.45]],
    "kentrosaurus": [[-2.75, .99], [-2.03, 1.3], [-1.48, 1.5], [-1.12, 1.61], [-.84, 1.65], [-.57, 1.57], [-.2, 1.57], [.16, 1.48], [.52, 1.38], [.71, 1.31], [.89, 1.23], [1.07, 1.1], [1.25, .965], [1.36, .91]],
    "edmontosaurus": [[-6.7, 2.62], [-4.93, 3.09], [-3.6, 3.5], [-1.87, 3.6], [-1, 3.55], [-.12, 3.38], [.31, 3.2], [.75, 3.05], [1.18, 2.95], [1.62, 3.15], [2.06, 3.62], [2.5, 4.0]],
    "coelophysis": [[-1.73, .66], [-.99, .75], [-.38, .81], [-.01, .825], [.35, .813], [.6, .89], [.84, 1.02], [.96, 1.08]],
}


def top(path, x):
    L = TOPS[path]; i = next((i for i in range(1, len(L)) if x <= L[i][0]), len(L) - 1); (a, A), (b, B) = L[i - 1], L[i]
    return A + (x - a) / (b - a) * (B - A)


def ridge(path, id, spans, high, color="@back", tip=None, **o):
    """a sail or a ridge along the back: a fin a bone, `spans` [(bone, x from, x to)] from the head to the tail, high(x) its height"""
    out = []
    for bone, x0, x1 in spans:
        n = max(5, round(abs(x0 - x1) / abs(spans[0][1] - spans[-1][2]) * 26)); X = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
        out.append(sail(f"{id}{len(out) or ''}", [[x, top(path, x)] for x in X], [high(x) for x in X], color, bone, **({"tip": tip, "tipAt": .6} if tip else {}), **o))
    return out


def knobs(path, id, xs, size, color="@back", bone="body", z=0.0, **o):
    """a row of low points along the back"""
    return [horn(f"{id}{i}", [x, top(path, x) - size, z], [x, top(path, x) + size * .6, z], [x - size * .7, top(path, x) + size, z], size * .75, color, bone(x) if callable(bone) else bone, mirror=bool(z), n=3, **o) for i, x in enumerate(xs)]


# ---- the proportions most asked for (a step or two of `build`)
HEAD = "^(head|snout|jaw|brow|upper|lower|beak)/"
def head(at, by): return {"on": HEAD, "at": at, "by": by}
def arms(at, by): return {"on": "^(arm|fore|hand)", "at": at, "by": by}
def legs(hip, by): return {"y": [[0, 0], [hip, hip * by]]}
def neck(at, by, end, grow=1):
    """a long neck drawn out (or in) from its root `at` by [along, up, out], the head at its `end` borne along, grown by `grow`"""
    d = [(end[i] - at[i]) * (by[i] - 1) for i in range(2)]; to = [end[0] + d[0], end[1] + d[1], 0]
    return [{"on": "^neck/", "at": at, "by": by}, {"on": "^neckTuft/", "x": [[0, d[0]]], "y": [[0, d[1]]]}, *([{"on": "^neckTuft/", "at": to, "by": grow}] if grow != 1 else [])]
def wide(by): return {"at": [0, 0, 0], "by": [1, 1, by]}


def coat(pal, *dark):
    """a hunter's colours: body, back, belly and a mark (crest, horn, ridge)"""
    body, back, belly, mark = pal
    return {**{k: body for k in ("body", "front", "neck", "head", "muzzle", "tail", "leg", "flank")}, "back": back, "brow": back, "belly": belly, "lip": body, "horn": mark, "ridge": mark, "crest": mark}


def through(build, name, p):
    """where the base's point p on the shape `name` ("bone/id") comes to (proportions.js mapOf)"""
    import re
    def along(L, v):
        if v <= L[0][0]: return v + L[0][1] - L[0][0]
        if v >= L[-1][0]: return v + L[-1][1] - L[-1][0]
        i = next(i for i, k in enumerate(L) if v < k[0]); (a, A), (b, B) = L[i - 1], L[i]
        return A + (v - a) / (b - a) * (B - A)
    for s in build:
        if "on" in s and not re.search(s["on"], name): continue
        if "by" in s: p = [o + (v - o) * k for v, o, k in zip(p, [*s["at"][:2], math.copysign(s["at"][2], p[2])], s["by"] if isinstance(s["by"], (list, tuple)) else [s["by"]] * 3)]
        else: p = [along(s["x"], p[0]) if "x" in s else p[0], along(s["y"], p[1]) if "y" in s else p[1], math.copysign(along(s["z"], abs(p[2])), p[2]) if "z" in s else p[2]]
    return p


def moved(build, shape):   # a shape of points written on the base, set where the build takes it (its thickness stays)
    n = f"{shape.get('bone', 'body')}/{shape['id']}"; g = lambda P: [[*through(build, n, q[:3]), *q[3:]] for q in P]
    return {**shape, **{k: g(shape[k]) for k in ("pts", "root", "edge") if k in shape}, **({"c": through(build, n, shape["c"])} if "c" in shape else {})}
