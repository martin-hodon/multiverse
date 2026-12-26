"""solids.py -- A MESH SAID BRIEFLY (2026-12-26): its triangles found again as what they were made of.

A `mesh` part given as `verts` and `faces` is taken apart into its separate solids, each written as the shortest of
    {"round": [r, y, r, y ...], "sides": n, "turn": t}       rings round an upright axis (Mesh.lathe)
    {"loft": [u, w, ...], "on": [y, x, z, kx, kz ...]}       an outline, at each height moved and scaled (Mesh.box, a tapering post)
    {"rings": n, "pts": "..."}                               any other rings of n points skinned one to the next (Mesh.rings)
    {"pts": "...", "tris": "..."}                            anything else: sculpture
each with "at": [x, y, z, x, y, z ...], the places it stands at (one solid that comes back is said once). `caps`: 0 none (else both
ends closed), `flip`: 1 wound the other way. "pts"/"tris" are whole numbers (millimetres; corners) packed as text: pack(), arch/solids.js.
Nothing moves by more than TOL, a repeated solid by no more than SAME. `slim(doc)` does it to a whole definition; kit.write_json calls it for assets/architecture.
"""
import json, math, os, re, sys
TOL, PER = .0011, 1000   # (small pieces: a tenth of it, `per` 10000 in the solid)
SAME = .004   # (how far a repeated solid may be from the first of its kind: 4 mm, a hundredth of its size at most)
ABC = "".join(chr(c) for c in range(35, 127) if chr(c) not in "\\$"); B = 45


def pack(L):
    """whole numbers, signed, as text: 45 to the digit, a digit with more to come from the alphabet's second half"""
    out = []
    for v in L:
        v = v * 2 if v >= 0 else -v * 2 - 1
        while v >= B: out.append(ABC[B + v % B]); v //= B
        out.append(ABC[v])
    return "".join(out)


def skin(P, n, caps, flip):
    """the triangles Mesh.rings makes of these points, rings of n (their caps' middles are the points left over)"""
    m = len(P) // n; m = min(m, (len(P)) // n); T = []
    for i in range(m - 1):
        a, b = i * n, i * n + n
        for j in range(n): k = (j + 1) % n; T += [(a + j, a + k, b + k), (a + j, b + k, b + j)]
    return T, m


def ends(P, n, m):
    """the caps: of rings of four two triangles, of others a fan from a middle; a ring all in one point has none"""
    T, extra = [], []
    for r, s in ((0, 1), (m - 1, -1)):
        o = r * n
        if max(math.dist(p, P[o]) for p in P[o:o + n]) < 5e-4: continue
        if n == 4: q = [o + j for j in range(4)][::-s]; T += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]; continue
        extra.append(tuple(sum(p[c] for p in P[o:o + n]) / n for c in range(3))); k = m * n + len(extra) - 1
        T += [(k, o + (j + 1) % n, o + j)[::s] for j in range(n)]
    return T, extra


def canon(t): i = t.index(min(t)); return t[i:] + t[:i]
def alive(P, t): return len({tuple(round(c, 3) for c in P[i]) for i in t}) == 3


def as_rings(P, F):
    """(n, caps, flip, m) if these triangles are rings skinned, else None"""
    want = {canon(t) for t in F}
    # the ring's size: the first side's triangle (0, 1, n + 1) or (0, n + 1, n), wound either way
    cand = set()
    for t in F:
        if 0 in t: cand |= {max(t) - 1, max(t)}
    for t in F[:4]: cand |= {max(t) - min(t) - 1, max(t) - min(t)}
    for n in sorted(c for c in cand if c >= 3):
        for left in (0, 1, 2):
            if (len(P) - left) % n or (len(P) - left) // n < 2: continue
            m = (len(P) - left) // n; Q = P[:m * n]; side, _ = skin(Q, n, 1, 0); et, extra = ends(Q, n, m)
            if len(extra) == left and all(math.dist(a, b) <= TOL for a, b in zip(extra, P[m * n:])): T, caps = side + et, 1
            elif left == 0: T, caps = side, 0
            else: continue
            for cp, TT in ((caps, T), (0, side)) if left == 0 else ((caps, T),):
                live = [t for t in TT if alive(P, t)]
                if len(live) != len(F): continue
                for flip in (0, 1):
                    if {canon(t[::-1] if flip else t) for t in live} == want: return n, cp, flip, m
    return None


def num(v, k=None): k = k or (3 if PER == 1000 else 4); v = round(v, k); return int(v) if v == int(v) else v
def flat(P): return [num(c) for p in P for c in p]


def as_round(P, n, m):
    out = []; turn = None; cx = cz = None
    for i in range(m):
        R = P[i * n:i * n + n]; y = R[0][1]
        if max(abs(p[1] - y) for p in R) > TOL / 2: return None
        x, z = sum(p[0] for p in R) / n, sum(p[2] for p in R) / n; r = sum(math.hypot(p[0] - x, p[2] - z) for p in R) / n
        if i == 0: cx, cz, best = x, z, 0
        if r > best and r > .01: best = r; cx, cz = x, z; turn = math.atan2(R[0][2] - z, R[0][0] - x)
        out += [r, y]
    if turn is None: return None
    s = 1 if math.sin(math.atan2(P[(m - 1) * n + 1][2] - cz, P[(m - 1) * n + 1][0] - cx) - turn) >= 0 else -1
    i = max(range(m), key=lambda i: out[2 * i]); s = 1 if math.sin(math.atan2(P[i * n + 1][2] - cz, P[i * n + 1][0] - cx) - turn) >= 0 else -1
    half = math.pi / n; k = round(turn / half); turn = k * half if abs(turn - k * half) * best < TOL / 2 else turn; tn = num(turn / math.pi * 180, 4)
    cx, cz = num(cx), num(cz); out = [num(v) for v in out]; w = tn * math.pi / 180
    for i in range(m):
        for j in range(n):
            a = w + s * 2 * math.pi * j / n; p = P[i * n + j]
            if abs(cx + out[2 * i] * math.cos(a) - p[0]) > TOL or abs(cz + out[2 * i] * math.sin(a) - p[2]) > TOL or abs(out[2 * i + 1] - p[1]) > TOL: return None
    return {"round": out, "sides": s * n, **({"turn": tn} if tn else {})}, (cx, 0, cz)


def as_loft(P, n, m):
    """an outline, at each height moved and scaled -- lying (axis y); or standing up, looked at along z or x"""
    for ax, (u, v, w) in (("", (0, 1, 2)), ("z", (0, 2, 1)), ("x", (2, 0, 1))):
        if any(abs(P[i * n + j][v] - P[i * n][v]) > TOL / 2 for i in range(m) for j in range(n)): continue
        C = [(sum(p[u] for p in P[i * n:i * n + n]) / n, sum(p[w] for p in P[i * n:i * n + n]) / n) for i in range(m)]
        S = [[max(abs(p[c] - C[i][e]) for p in P[i * n:i * n + n]) for e, c in ((0, u), (1, w))] for i in range(m)]; b = [max(range(m), key=lambda i: S[i][e]) for e in (0, 1)]
        O = [(num(P[b[0] * n + j][u] - C[b[0]][0]), num(P[b[1] * n + j][w] - C[b[1]][1])) for j in range(n)]; on = []; x0, z0 = num(C[0][0]), num(C[0][1]); same = True
        for i in range(m):
            k = [num(S[i][e] / S[b[e]][e], 5) if S[b[e]][e] > 1e-9 else 1 for e in (0, 1)]; on.append([num(P[i * n][v]), num(C[i][0] - x0), num(C[i][1] - z0), *k])
        ok = all(abs(x0 + q[1] + O[j][0] * q[3] - P[i * n + j][u]) <= TOL and abs(z0 + q[2] + O[j][1] * q[4] - P[i * n + j][w]) <= TOL for i, q in enumerate(on) for j in range(n))
        if not ok: continue
        at = [0, 0, 0]; at[u], at[w] = x0, z0
        if all(q[1:] == [0, 0, 1, 1] for q in on): on = [q[:1] for q in on]; key = {"step": 1}
        else: key = {}
        return {"loft": [c for p in O for c in p], "on": [c for q in on for c in q], **key, **({"axis": ax} if ax else {})}, tuple(at)
    return None


def deltas(P, back):
    q = [[round(c * PER) for c in p] for p in P]; out = []
    for i, p in enumerate(q): o = q[i - back] if i >= back else (q[i - 1] if i else (0, 0, 0)); out += [p[c] - o[c] for c in range(3)]
    return pack(out)


def weld(V, F):
    """loose triangles (each with corners of its own) joined where their corners are one point"""
    no, W, to = {}, [], []
    for v in V:
        k = tuple(round(c, 4) for c in v)
        if k not in no: no[k] = len(W); W.append(v)
        to.append(no[k])
    T = [tuple(to[i] for i in F[k:k + 3]) for k in range(0, len(F) - 2, 3)]; return W, [i for t in T if len(set(t)) == 3 for i in t]


def solids(verts, faces, per=1000, joined=False):
    global TOL, PER; TOL, PER = (.0011, 1000) if per == 1000 else (.00011, 10000); K = 3 if per == 1000 else 4
    n = len(verts) // 3; V = [tuple(round(c, K) for c in verts[3 * i:3 * i + 3]) for i in range(n)]
    if joined: V, faces = weld(V, faces); n = len(V)
    par = list(range(n))
    def find(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for i in range(0, len(faces) - 2, 3):
        a = find(faces[i])
        for j in (1, 2): par[find(faces[i + j])] = a
    pts, tri = {}, {}
    for i in range(0, len(faces) - 2, 3): tri.setdefault(find(faces[i]), []).append(tuple(faces[i:i + 3]))
    for i in range(n):
        r = find(i)
        if r in tri: pts.setdefault(r, []).append(i)
    # two solids made by one call may share no corner: each on its own. A point no triangle uses is dropped
    if not joined and sum(len(p) <= 4 for p in pts.values()) > len(pts) / 2: return solids(verts, faces, per, True)
    known, out = {}, []
    for r, ix in pts.items():
        no = {v: k for k, v in enumerate(ix)}; F = [tuple(no[v] for v in t) for t in tri[r]]; P = [V[i] for i in ix]; o = P[0]; topo = tuple(F); hit = None
        key = (len(P), topo, tuple(round(P[-1][c] - o[c], 1) for c in range(3)))
        bucket = known.setdefault((len(P), topo), [])
        # (the same solid again: one that differs by a few millimetres does so by rounding, not by intention -- the user, 2026-12-26)
        near = max(TOL, min(SAME, .01 * max(max(p[c] for p in P) - min(p[c] for p in P) for c in range(3))))
        for sh in bucket[-40:]:
            Q = sh["_P"]; q = Q[0]; d = [o[c] - q[c] for c in range(3)]
            if all(abs(a[0] - b[0] - d[0]) <= near and abs(a[1] - b[1] - d[1]) <= near and abs(a[2] - b[2] - d[2]) <= near for a, b in zip(P, Q)): hit = sh; break
        if hit: hit["_at"] += [tuple(d)]; continue
        sh = None; g = as_rings(P, F)
        if g:
            k, caps, flip, m = g; e = {**({} if caps else {"caps": 0}), **({"flip": 1} if flip else {})}; f = as_round(P, k, m) or as_loft(P, k, m)
            if f: sh = {**f[0], **e, "_o": f[1]}
            else: Q = [tuple(p[c] - o[c] for c in range(3)) for p in P[:m * k]]; sh = {"rings": k, "pts": deltas(Q, k), **e, "_o": o}
        if sh is None:
            Q = [tuple(p[c] - o[c] for c in range(3)) for p in P]; T = []; a0 = 0
            for a, b, c in F: T += [a - a0, b - a, c - b]; a0 = a
            sh = {"pts": deltas(Q, 1), "tris": pack(T), "_o": o}
        sh["_P"] = P; sh["_at"] = [(0, 0, 0)]; bucket.append(sh); out.append(sh)
    done = []
    for sh in out:
        o = sh.pop("_o"); at = sh.pop("_at"); del sh["_P"]; A = [num(o[c] + d[c]) for d in at for c in range(3)]
        done.append({**sh, **({"per": PER} if PER != 1000 and "pts" in sh else {}), **({"at": A} if any(A) else {})})
    return done


def packed(rows, per):
    """rows of numbers of one length, each said from the one before: {"packed": text, "row": how many, "per": parts of one}"""
    q = [[round(v * per) for v in r] for r in rows]; n = len(q[0]); o = [0] * n; out = []
    for r in q: out += [a - b for a, b in zip(r, o)]; o = r
    return {"packed": pack(out), "row": n, "per": per}


SMALL = 3.0
def slim(doc):
    """the definition, every mesh of it said as solids where that is shorter; long lists of bars and the heights of ground packed"""
    P = {}; size = lambda v: len(json.dumps(v, separators=(",", ":"))); number = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    for k, p in doc.get("parts", {}).items():
        if isinstance(p, dict) and p.get("type") == "mesh" and isinstance(p.get("verts"), list) and p["verts"] and all(map(number, p["verts"])) and not {"colors", "normals"} & set(p):
            v = p["verts"]; ext = max(max(v[c::3]) - min(v[c::3]) for c in range(3)); s = solids(v, p["faces"], 10000 if ext < SMALL else 1000)
            q = {a: b for a, b in p.items() if a not in ("verts", "faces")}; q["solids"] = s
            if size(s) < size(v) + size(p["faces"]): p = q
        elif isinstance(p, dict) and p.get("type") == "bars" and isinstance(p.get("lines"), list) and len(p["lines"]) > 40 and all(isinstance(l, list) and len(l) == 6 and all(map(number, l)) for l in p["lines"]):
            p = {**p, "lines": packed(p["lines"], 1000 if max(abs(c) for l in p["lines"] for c in l) > SMALL else 10000)}
        elif isinstance(p, dict) and p.get("type") == "terrain" and isinstance(p.get("heights"), list):
            H = [r.split() if isinstance(r, str) else r for r in p["heights"]]; n = max(map(len, H)); f = lambda v: None if v in (None, "-") else float(v)
            H = [[f(v) for v in r] + [None] * (n - len(r)) for r in H]; per = next((q for q in (1, 10, 100, 1000) if all(v is None or abs(v * q - round(v * q)) < 1e-6 for r in H for v in r)), 1000); L = []; o = 0
            # (row by row, each from the one before it; a stretch of points left out: 0, then how many; a height: its step, zero and up said one higher)
            for r in H:
                i = 0
                while i < n:
                    if r[i] is None:
                        j = i
                        while j < n and r[j] is None: j += 1
                        L += [0, j - i]; i = j
                    else: d = round(r[i] * per) - o; o += d; L.append(d + 1 if d >= 0 else d); i += 1
            q = {"packed": pack(L), "row": n, "per": per}
            if size(q) < size(p["heights"]): p = {**p, "heights": q}
        P[k] = p
    return {**doc, "parts": P} if P else doc


def lines(doc):
    """a definition as JSON, a line to a part: short, and still found with grep"""
    J = lambda v: json.dumps(v, separators=(",", ":"), ensure_ascii=False); out = []
    for k, v in doc.items():
        if k == "parts" and isinstance(v, dict) and v: out.append('"parts": {\n' + ",\n".join(f"{J(a)}: {J(b)}" for a, b in v.items()) + "}")
        else: out.append(f"{J(k)}: {J(v)}")
    return "{" + ",\n".join(out) + "}\n"


def brief(path):
    """is this file kept in the short form? The buildings and bridges are; the village's, the dwellings', the components' are edited by hand"""
    return bool(re.search(r"assets/architecture/(bridges/)?[^/]+\.json$", path.replace(os.sep, "/"))) and not path.endswith("/furnishing.json")


def write(path, doc):
    with open(path, "w", encoding="utf-8") as f: f.write(lines(slim(doc)))


def shorten(path):
    raw = open(path, encoding="utf-8").read(); doc = json.loads(raw)
    if isinstance(doc, dict) and isinstance(doc.get("parts"), dict):
        new = lines(slim(doc))
        if new != raw: open(path, "w", encoding="utf-8").write(new)
        return path, len(raw), len(new)
    return path, len(raw), len(raw)


if __name__ == "__main__":   # python3 tools/archgen/solids.py [words]: the buildings whose path holds one of them (all) put into the short form
    import glob
    from multiprocessing import Pool
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "architecture")
    F = [f for f in glob.glob(root + "/*.json") + glob.glob(root + "/bridges/*.json") if brief(f) and (len(sys.argv) < 2 or any(w in f for w in sys.argv[1:]))]; F.sort(key=os.path.getsize, reverse=True)
    with Pool(min(8, os.cpu_count() or 1)) as p: R = p.map(shorten, F, chunksize=1)
    print(f"{len(R)} files, {sum(r[1] for r in R) / 1e6:.1f} -> {sum(r[2] for r in R) / 1e6:.1f} MB")
