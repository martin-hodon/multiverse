"""folded.py -- A DEFINITION FOLDED (2026-12-27): what repeats in it said once. code/js/arch/folded.js unfolds it when it is read.

    "at": [[x, y, z, a], {"x": 12, "at": [x, y, z, a], "by": [dx, dy, dz, da]}, ...]      twelve places, evenly on
    ... {"x": [12, 5], "at": [...], "by": [[...], [...]]}                                  a grid: five such rows (three levels at most)
    "at": {"packed": "...", "row": 4, "per": 1000, "back": 2}                              places without an order (solids.py `packed`)
    "points": {"packed": "...", "row": 2, "per": 1000, "back": 0}                          any other list of rows of numbers, where that is shorter ("flat": 1: the
                                                                                           numbers of one list, `row` by `row`)
    "build": 57                                                                            the first 57 parts are built, in the order they stand in
    {"$": 3}                                                                               the fourth value of the definition's `shared`
Every number comes back exactly as it was. `fold(doc)`, `unfold(doc)`; `read(path)` a definition's file, unfolded."""
import json, math
from collections import Counter
size = lambda v: len(json.dumps(v, separators=(",", ":"), ensure_ascii=False))
number = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
WORTH = 40   # (the shortest text shared)


def on(a, d, k):
    v = math.floor((a + d * k) * 1e4 + .5) / 1e4; return int(v) if v == int(v) else v
def step(a, b, n): v = round((b - a) / n, 7); return int(v) if v == int(v) else v
def trim(d):
    while len(d) > 1 and d[-1] == 0: d = d[:-1]
    return d


def run(rows, i):
    """how many rows from i on go evenly, and their step"""
    a = rows[i]; n, by = 1, None; j = i + 1
    while j < len(rows) and len(rows[j]) == len(a):
        k = j - i; d = [step(p, q, k) for p, q in zip(a, rows[j])]
        if k > 1 and any(abs(p - q) > 1e-4 for p, q in zip(d, by)): break
        if not all(on(p, s, m) == q for m in range(1, k + 1) for p, s, q in zip(a, d, rows[i + m])): break
        n, by = k + 1, d; j += 1
        if n > 400: break
    return n, by


def runs(rows):
    """[(counts, first row, steps)]: evenly spaced rows, then evenly spaced runs of the same kind"""
    out, i = [], 0
    while i < len(rows):
        n, by = run(rows, i)
        if n >= 3: out.append(([n], rows[i], [by])); i += n
        else: out.append(([], rows[i], [])); i += 1
    for _ in range(2):
        new, i = [], 0
        while i < len(out):
            x, a, by = out[i]; j = i + 1
            while x and j < len(out) and out[j][0] == x and out[j][2] == by: j += 1
            n, d = run([o[1] for o in out[i:j]], 0) if j - i > 1 else (1, None)
            if n > 1: new.append((x + [n], a, by + [d])); i += n
            else: new.append(out[i]); i += 1
        out = new
    return out


def places(rows, packed):
    """the shortest way to say these places"""
    if len(rows) < 3 or not all(isinstance(r, list) and r and all(map(number, r)) for r in rows): return rows
    said = [a if not x else {"x": x[0], "at": a, "by": trim(by[0])} if len(x) == 1 else {"x": x, "at": a, "by": [trim(d) for d in by]} for x, a, by in runs(rows)]
    best = [rows, said]
    if len({len(r) for r in rows}) == 1:
        per = next((p for p in (1000, 10000) if all(round(v * p) / p == v for r in rows for v in r)), None)
        if per: best.append(packed(rows, per, 3))
    return min(best, key=size)


def rows(v, packed):
    """a list of rows of numbers, or of numbers, packed where that is shorter"""
    n = {len(r) if isinstance(r, list) else 0 for r in v}
    if len(v) < 4 or len(n) > 1: return v
    n = n.pop(); flat = next((k for k in (5, 3, 2, 4) if len(v) % k == 0), 1) if not n else 0; R = [v[i:i + flat] for i in range(0, len(v), flat)] if flat else v
    if not all(map(number, (x for r in R for x in r))): return v
    per = next((p for p in (1000, 10000, 100000) if all(round(x * p) / p == x for r in R for x in r)), None)
    if not per: return v
    q = {**packed(R, per), **({"flat": 1} if flat else {})}; return q if size(q) < size(v) else v


def in_order(doc):
    """a definition whose parts stand in the order they are built in: `build` then says only how many of them are"""
    b, parts = doc.get("build"), doc.get("parts")
    if not isinstance(b, list) or not isinstance(parts, dict) or not all(isinstance(n, str) and n in parts and not n.isdigit() for n in b) or len(set(b)) < len(b): return doc
    return {**doc, "build": len(b), "parts": {n: parts[n] for n in (*b, *(n for n in parts if n not in set(b)))}}


def spread(q):
    """the rows of one entry of an `at`"""
    if not isinstance(q, dict): return [q]
    n, by = (q["x"], q["by"]) if isinstance(q["x"], list) else ([q["x"]], [q["by"]]); out = [q["at"]]
    for k, d in reversed(list(zip(n, by))): d = d + [0] * (len(q["at"]) - len(d)); out = [[on(a, s, i) for a, s in zip(r, d)] for r in out for i in range(k)]
    return out


def fold(doc, packed):
    doc = in_order(doc)
    parts = {k: {**p, "at": places(p["at"], packed)} if isinstance(p, dict) and isinstance(p.get("at"), list) else p for k, p in doc.get("parts", {}).items()}
    said, table = Counter(), []; J = lambda v: json.dumps(v, separators=(",", ":"), ensure_ascii=False)
    def count(v):
        if not isinstance(v, (dict, list)): return
        s = J(v)
        if len(s) < WORTH: return
        said[s] += 1
        if said[s] == 1:   # (what is in it: once, however often it comes back)
            for x in v.values() if isinstance(v, dict) else v: count(x)
    for p in parts.values(): count(p)
    at = {}
    def put(v, top=False):
        if not isinstance(v, (dict, list)): return v
        s = J(v) if not top else ""
        if not top and len(s) < WORTH: return v
        if not top and said[s] > 1:
            if s not in at: at[s] = len(table); table.append(None); table[at[s]] = inside(v)
            return {"$": at[s]}
        return inside(v)
    def inside(v):
        if isinstance(v, dict): return {k: put(x) for k, x in v.items()}
        q = rows(v, packed); return [put(x) for x in v] if q is v else q
    parts = {k: put(p, True) for k, p in parts.items()}
    out = {}
    for k, v in doc.items():
        if k == "parts" and (table or '"packed":' in J(parts)): out["shared"] = table      # (even empty: the sign that something is folded)
        out[k] = parts if k == "parts" else v
    return out


def unfold(doc):
    from solids import rows_of
    table = doc.get("shared")
    if not isinstance(doc.get("parts"), dict): return doc
    def back(v):
        if isinstance(v, list): return [back(x) for x in v]
        if not isinstance(v, dict): return v
        if len(v) == 1 and "$" in v: return back(table[v["$"]])
        if "packed" in v and "back" in v: R = rows_of(v); return [x for r in R for x in r] if "flat" in v else R
        return {k: back(x) for k, x in v.items()}
    parts = {k: back(p) for k, p in doc["parts"].items()}
    for k, p in parts.items():
        a = p.get("at") if isinstance(p, dict) else None
        if isinstance(a, list) and any(isinstance(q, dict) for q in a): parts[k] = {**p, "at": [r for q in a for r in spread(q)]}
    built = {"build": list(parts)[:doc["build"]]} if isinstance(doc.get("build"), int) else {}
    return {k: parts if k == "parts" else v for k, v in {**doc, **built}.items() if k != "shared"}


def read(path): return unfold(json.load(open(path, encoding="utf-8")))
