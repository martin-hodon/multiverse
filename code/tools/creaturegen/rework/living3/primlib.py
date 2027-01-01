# primlib.py (2026-12-21, code/tools/creaturegen/rework/living3/): primate helpers for the colobus and the spider monkey,
# on top of mammalsA/aprim.py (imported there, not copied).
import math

def fringe(id, root, drop, color, out=0.012, n=9, wave=0.25, back=0.0, thick=0.004, bone="body", mirror=True, fair=None, **kw):
    """a HANGING FRINGE of long hair (a colobus's mantle, a yak's skirt, a beard, a horse's feathering): a `fin` sheet
    whose ROOT is the polyline `root` (on the skin, standing pose) and whose free edge hangs `drop` metres below it
    (a number, or a function of the share 0..1 along the root), `out` metres out from the body at the bottom (it falls
    clear of the flank), the lower edge `wave`-scalloped into n locks, `back` metres trailing backward (-x) at the
    bottom. The coat's strands (bodymesh COAT) always lean back along the body -- they cannot hang down; this does."""
    dr = drop if callable(drop) else (lambda g: drop)
    m = len(root) - 1
    def at(g):
        i = min(m - 1, int(g * m)); t = g * m - i
        return [root[i][k] + (root[i + 1][k] - root[i][k]) * t for k in range(3)]
    sgn = 1 if root[0][2] >= 0 else -1
    edge = []
    K = n * 4
    # down the back end, along the scalloped bottom from back to front... the edge runs root[0] -> root[-1]
    for j in range(K + 1):
        g = j / K
        p = at(g); h = dr(g)
        lock = 1 - wave * abs(math.sin(math.pi * g * n))   # locks: longest at their middles
        ends = min(1.0, g / 0.08, (1 - g) / 0.08)          # the sheet eased back into the root at both ends
        hh = h * lock * ends ** 0.6
        edge.append([round(p[0] - back * hh / max(h, 1e-6), 4), round(p[1] - hh, 4), round(p[2] + sgn * out * ends * hh / max(h, 1e-6), 4)])
    s = {"id": id, "type": "fin", "bone": bone, "root": [[round(v, 4) for v in p] for p in root], "edge": edge, "thick": thick, "slope": 0.4,
         "face": [0, -0.2, sgn], "color": color, "fair": fair or {"r": thick * 2, "sink": 3}}
    if mirror: s["mirror"] = True
    s.update(kw)
    return s

def lock(id, path, r0, r1=0.0008, color="@body", bone="body", mirror=True, pw=0.8, up=None, aspect=0.55, sides=6, **kw):
    """ONE LOCK of long hair: a SHARP `horn` (never in the field: thin tubes there ruin the body's mesh) down the polyline
    `path` (standing pose, metres; its first point buried in the skin), r0 thick at its root tapering ((1-g)^pw by arc
    length) to a soft point; flattened to `aspect` across `up` (the outward direction: a ribbon lying on the coat)."""
    L = [0.0]
    for a, b in zip(path, path[1:]): L.append(L[-1] + math.dist(a, b))
    T = L[-1] or 1
    pts = [[round(p[0], 4), round(p[1], 4), round(p[2], 4), round(r1 + (r0 - r1) * (1 - l / T) ** pw, 5)] for p, l in zip(path, L)]
    s = {"id": id, "type": "horn", "bone": bone, "pts": pts, "color": color, "sides": sides, "aspect": aspect}
    if up: s["up"] = [round(v, 3) for v in up]
    if mirror: s["mirror"] = True
    s.update(kw)
    return s

def hanging_locks(pre, roots, rng, color="@body", bone="body", r0=0.007, out=0.03, back=0.02, vary=0.25, sag=0.45, mirror=True, sink=0.012, **kw):
    """A CAPE OF HANGING LOCKS (a colobus's mantle, a yak's skirt, a goat's beard): one `lock` a root. roots: a list of
    (point on the skin, outward unit direction (horizontal), length, clearance) -- each lock leaves its root a little
    sunk, swings `clear` metres out along the outward direction, then falls (y down) its length, its lower part drifting
    `back` (-x) and a random wobble; lengths varied +-vary (uneven soft ends). Returns the shapes."""
    S = []
    for i, (p, o, L, clear) in enumerate(roots):
        L = L * (1 + vary * (2 * rng.random() - 1))
        w = [(rng.random() - 0.5) * 0.25 * clear, (rng.random() - 0.5) * 0.25 * clear]
        cl = clear * (0.8 + 0.45 * rng.random()); bk = back * (0.4 + 1.2 * rng.random()); clear = cl; back_i = bk
        q0 = [p[0] - o[0] * sink, p[1] + sink * 0.3, p[2] - o[2] * sink]
        q1 = [p[0] + o[0] * clear * 0.7, p[1] - 0.012, p[2] + o[2] * clear * 0.7]
        q2 = [p[0] + o[0] * clear - back_i * 0.3, p[1] - L * sag, p[2] + o[2] * clear]
        q3 = [p[0] + o[0] * (clear + w[0]) - back_i * 0.7 + w[1], p[1] - L * 0.8, p[2] + o[2] * (clear + w[0])]
        q4 = [p[0] + o[0] * (clear + 1.5 * w[0]) - back_i + 1.6 * w[1], p[1] - L, p[2] + o[2] * (clear + 1.5 * w[0])]
        S.append(lock(f"{pre}{i}", [q0, q1, q2, q3, q4], r0 * (0.8 + 0.4 * rng.random()), color=color, bone=bone, mirror=mirror, up=o, **kw))
    return S

def strands(S, n=6, sides=4, far_every=3, skin=None):
    """LOCKS MADE STRANDS (2026-12-21, the triangle budget): each `lock` horn in S turned into a sharp.js STRAND (`strand:
    true` -- n even segments past the skin, `sides` round, no flattening, no fair) in place: a lock horn's rings follow its
    curve (a 180-degree lock ~40 rings x 6 sides: ~500 triangles), a strand's are n (n x sides x 2 + sides: ~60), and a
    strand is on the NEAR mesh only -- every `far_every`-th one (0: none) keeps `far: true`, so the mid mesh still has
    a thinner coat. Its first span (pts[0] -> pts[1]) is one straight segment under the skin: `skin` (a share) puts a new
    second point that far from the root toward the old one (a hanging lock's root swings OUT to pts[1] and bends there --
    without it the bend is one hard corner). Returns S."""
    for k, s in enumerate(S):
        for key in ("aspect", "up", "fair", "flat", "hair"): s.pop(key, None)
        if skin is not None:
            a, b = s["pts"][0], s["pts"][1]
            s["pts"].insert(1, [round(a[i] + (b[i] - a[i]) * skin, 5 if i == 3 else 4) for i in range(4)])
        s.update({"strand": True, "n": n, "sides": sides})
        if far_every and k % far_every == 0: s["far"] = True
    return S
