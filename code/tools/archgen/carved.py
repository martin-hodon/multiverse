"""carved.py -- A CARVED MESH SAID BRIEFLY (2026-12-27): walked triangle by triangle, each told from the one beside it.

From a first triangle the walk goes over its edges, the last found first, until the side numbers are used up; at an open edge (u, v) the next triangle is (u, v, w), and w is
    1  a new point: told as its distance from where a parallelogram over the edge would put it
    2  the point the open edge into v comes from      3  the point the open edge out of u leads to
    0  something else: the next of the side numbers says it -- 0 no triangle here, k the k-th last point
`walk(F)` -> the points in the order they are met, the ops, the side numbers; `guess` the parallelogram of each point. code/js/arch/carved.js walks it again."""
ABC = "".join(chr(c) for c in range(35, 127) if chr(c) not in "\\$")   # (solids.py's, which imports this)


def walk(F):
    """-> (order: old number of each new point, ops, side numbers, guess: (a, b, c) new numbers of a + b - c, or (last,))"""
    waiting = {}
    for i, (a, b, c) in enumerate(F):
        for e in ((a, b), (b, c), (c, a)): waiting.setdefault(e, []).append(i)
    done = [False] * len(F); no, order, ops, side, guess = {}, [], [], [], []; into, out, made, stack = {}, {}, set(), []

    def point(v, g): no[v] = len(order); order.append(v); guess.append(g)
    def lay(a, b, c, opened):
        for u, v, w in ((a, b, c), (b, c, a), (c, a, b)):
            made.add((u, v))
            if (v, u) in made:
                if v in into.get(u, ()): into[u].remove(v)
                if u in out.get(v, ()): out[v].remove(u)
            else: into.setdefault(v, []).append(u); out.setdefault(u, []).append(v)
            if (u, v) != opened: stack.append((v, u, w))
    for s in range(len(F)):
        if done[s]: continue
        done[s] = True; t = F[s]
        for v in t:
            if v in no: side.append(len(order) - no[v])
            else: side.append(0); point(v, (len(order) - 1,) if order else ())
        lay(*t, None)
        while stack:
            u, v, w = stack.pop()
            if (u, v) in made: continue
            i = next((i for i in waiting.get((u, v), ()) if not done[i]), None)
            if i is None: ops.append(0); side.append(0); continue
            done[i] = True; t = F[i]; x = t[(t.index(u) + 2) % 3] if t[(t.index(u) + 1) % 3] == v else next(p for k, p in enumerate(t) if (t[(k + 1) % 3], t[(k + 2) % 3]) == (u, v))
            if x not in no: ops.append(1); point(x, (no[u], no[v], no[w]))
            elif into.get(v) and into[v][-1] == x: ops.append(2)
            elif out.get(u) and out[u][-1] == x: ops.append(3)
            else: ops.append(0); side.append(len(order) - no[x])
            lay(u, v, x, (u, v))
    return order, ops, side, guess


def three(ops):
    """the ops as text, three to a letter"""
    q = ops + [0] * (-len(ops) % 3); return "".join(ABC[q[i] * 16 + q[i + 1] * 4 + q[i + 2]] for i in range(0, len(q), 3))


def residues(Q, guess):
    """Q: the points in the walk's order, whole numbers -> each one's distance from its guess"""
    out = []
    for p, g in zip(Q, guess):
        for c in range(3): out.append(p[c] - (0 if not g else Q[g[0]][c] if len(g) == 1 else Q[g[0]][c] + Q[g[1]][c] - Q[g[2]][c]))
    return out


def say(Q, F, pack):
    """points (whole numbers) and triangles -> the solid's text; `pack` solids.py's"""
    order, ops, side, guess = walk(F); return {"walk": three(ops), "side": pack(side), "pts": pack(residues([Q[i] for i in order], guess))}


def walked(ops, side, res):
    """code/js/arch/carved.js's `walked`: the ops, the side numbers and the residues -> the points [(x, y, z)], the triangles"""
    P, T, made, into, out, stack = [], [], set(), {}, {}, []; o = s = 0
    def point(g=None):
        n = len(P); r = res[3 * n:3 * n + 3]
        P.append(tuple(r[c] + (P[g[0]][c] + P[g[1]][c] - P[g[2]][c] if g else P[n - 1][c] if n else 0) for c in range(3))); return n
    def lay(a, b, c, opened):
        T.append((a, b, c))
        for u, v, w, first in ((a, b, c, opened), (b, c, a, False), (c, a, b, False)):
            made.add((u, v))
            if (v, u) in made:
                if v in into.get(u, ()): into[u].remove(v)
                if u in out.get(v, ()): out[v].remove(u)
            else: into.setdefault(v, []).append(u); out.setdefault(u, []).append(v)
            if not first: stack.append((v, u, w))
    while s < len(side):
        t = []
        for _ in range(3):
            k = side[s]; s += 1; t.append(len(P) - k if k else point())
        lay(*t, False)
        while stack:
            u, v, w = stack.pop()
            if (u, v) in made: continue
            op = ops[o]; o += 1
            if op == 1: x = point((u, v, w))
            elif op == 2: x = into[v][-1]
            elif op == 3: x = out[u][-1]
            else:
                k = side[s]; s += 1
                if not k: continue
                x = len(P) - k
            lay(u, v, x, True)
    return P, T


def ops_of(text): return [d for c in text for k in (ABC.index(c),) for d in (k >> 4, k >> 2 & 3, k & 3)]
