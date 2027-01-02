"""creaturefold.py -- A CREATURE'S DEFINITION FOLDED (2026-12-29): what repeats in it said once. creaturefold.js unfolds it when it is
read; its head says the format (tables `each`/`rows`, `both` sides, a spread wing's bones `opens`, packed numbers).

    read(path)            a definition's file, unfolded: what every generator works on
    write(path, doc)      folded, a line to a thing; what is written reads back exactly as it was given
    python3 creaturefold.py [--dry] [FILE...]     fold the files (all of assets/creatures without a name); --dry only counts
    python3 creaturefold.py --open FILE...        spelled out again, a line to a shape: to edit by hand, or for a script that edits lines

A file spelled out is as good as a folded one to every reader: fold it when done.
Nothing is rounded and no order is changed."""
import copy, glob, json, os, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(HERE, "..", "archgen"))
from folded import rows as packed_rows, number   # noqa: E402  (code/tools/archgen/folded.py)
from solids import pack, unpack, quiet, loud, packed, rows_of   # noqa: E402
CREATURES = os.path.join(HERE, "../..", "..", "assets", "creatures")
said = lambda v: json.dumps(v, separators=(",", ":"), ensure_ascii=False)
size = lambda v: len(said(v))
WINDOW = 400   # (the longest table)

# ---- the right-hand twin of a left-hand part (creaturefold.js twin) ----------------------------------------------------
other = lambda name: name[:-1] + "R" if name.endswith("L") else name
flip = lambda v: [v[0], v[1], -v[2]]
turn = lambda v: [-v[0], -v[1], v[2]]


def twin(p):
    q = copy.deepcopy(p); q["id"] = other(p["id"])
    if p.get("parent"): q["parent"] = other(p["parent"])
    if p.get("pos"): q["pos"] = flip(p["pos"])
    for k in ("rot", "fold", "flyRot"):
        if p.get(k): q[k] = turn(p[k])
    if isinstance(p.get("size"), dict):
        for k in "abc":
            if p["size"].get(k): q["size"][k] = flip(p["size"][k])
    if isinstance(p.get("anim"), dict) and p["anim"].get("deg") and p["anim"].get("axis") != "z": q["anim"]["deg"] = -p["anim"]["deg"]
    return q


def but(p, q):
    """what q has otherwise than p's twin; None if it is no such thing"""
    try: t = twin(p)
    except (TypeError, IndexError, KeyError): return None      # (an expression in it, a turn of its own kind)
    return {k: v for k, v in q.items() if k not in t or t[k] != v} if t["id"] == q.get("id") != p["id"] and set(t) <= set(q) else None


def sides(L):
    """[(left parts, {index: what its twin has otherwise})] and single things, in the list's order"""
    out, i, at = [], 0, {p["id"]: k for k, p in enumerate(L) if isinstance(p.get("id"), str)}
    while i < len(L):
        name = L[i].get("id"); n = at.get(other(name), i) - i if isinstance(name, str) else 0; odd = None
        if n > 0 and i + 2 * n <= len(L):
            odd = [but(L[i + k], L[i + n + k]) for k in range(n)]
            if None in odd or sum(map(size, filter(None, odd))) + 20 > size(L[i + n:i + 2 * n]): odd = None
        if odd is None: out.append(L[i]); i += 1
        else: out.append((L[i:i + n], {str(k): o for k, o in enumerate(odd) if o})); i += 2 * n
    return out


# ---- a spread wing's bones --------------------------------------------------------------------------------------------
def bones(name, on, by):
    s = on[-1]; own = lambda: {"shape": "sphere", "size": {"r": .004}, "color": "@cov"}; qx, qy, qz, out, cx, cy, cz = by
    return [{"id": f"ws{name}y{s}", "parent": on, **own(), "pos": [qx, qy, qz], "flyRot": [0, out, 0], "fold": [0, 0, 0]},
            {"id": f"ws{name}x{s}", "parent": f"ws{name}y{s}", **own(), "pos": [cx, cy, cz], "flyRot": [90, 0, 0], "fold": [0, 0, 0]}]


def opening(L, i):
    """the bones from i on that a wing's feathers turn on: how many things they are, and the entry"""
    names, by, on, j = [], [], None, i
    while j + 1 < len(L):
        y, x = L[j], L[j + 1]; name = y.get("id", "")
        if not (isinstance(name, str) and name.startswith("ws") and on in (None, y.get("parent")) and y.get("flyRot") and len(y.get("pos", ())) == len(x.get("pos", ())) == 3): break
        row = [*y["pos"], y["flyRot"][1], *x["pos"]]
        if [y, x] != bones(name[2:-2], y["parent"], row): break
        names.append(name[2:-2]); by.append(row); on = y["parent"]; j += 2
    return (j - i, {"opens": names, "on": on, "by": by}) if len(names) > 1 else (0, None)


# ---- tables -----------------------------------------------------------------------------------------------------------
def grid(v):
    """how many numbers to a row, if v is a list of rows of numbers"""
    n = {len(r) if isinstance(r, list) else 0 for r in v} if isinstance(v, list) and len(v) > 1 else set()
    return n.pop() if len(n) == 1 and 0 not in n and all(map(number, (x for r in v for x in r))) else 0


def per_of(v): return next((p for p in (1000, 10000, 100000, 1000000, 10000000) if all(round(x * p) / p == x for r in v for x in r)), 0)


def text(v, per, back):
    """the rows as code/js/arch/solids.js rowsOf reads them"""
    n = len(v[0]); D = [round(x * per) for r in v for x in r]
    D = [a - (D[i - n] if i >= n else 0) for i, a in enumerate(D)]
    return pack(quiet([a - (D[i - back * n] if back and i >= back * n else 0) for i, a in enumerate(D)]))


def rows_from(t, n, per, back):  return rows_of({"packed": t, "row": n, "per": per, "back": back})


def column(k, cells):
    """a column's name in `each` and its cells, as text where they are lists of points"""
    G = Counter(g for g in map(grid, filter(None, cells)) if g)
    if not G: return k, cells
    n = G.most_common(1)[0][0]; best = (k, cells)
    mine = [c is not None and grid(c) == n and per_of(c) for c in cells]
    for per in sorted({p for p in mine if p}):
        for back in (0, 1):
            new = [text(c, per, back) if p and p <= per else c for c, p in zip(cells, mine)]
            if size(new) + 10 < size(best[1]): best = (f"{k}|{n}|{per}|{back}", new)
    return best


def numbers(cells):
    """a column's numbers, or its vectors of the commonest length, packed in one text: (the pack, the cells left: 0 where a row
    takes the next of them), where that is shorter"""
    kind = lambda c: 1 if number(c) else (len(c), 0) if isinstance(c, list) and c and all(map(number, c)) else None
    kinds = Counter(k for k in map(kind, cells) if k)
    if not kinds: return None
    mine = kinds.most_common(1)[0][0]; R = [[c] if mine == 1 else c for c in cells if kind(c) == mine]; per = per_of(R)
    if not per: return None
    q = {**packed(R, per), **({"flat": 1} if mine == 1 else {})}; left = [0 if kind(c) == mine else c for c in cells]
    if any(number(c) for c in cells if kind(c) != mine): return None      # (a number that is no part of the pack: 0 would mean it)
    if not any(left) and 0 not in (c for c in left if c is None) and None not in left: left = None     # (every row has one: no cells at all)
    return (q, left) if size(q) + 8 + (size(left) if left else 0) < size(cells) else None


def next_of(name):
    """the name with its number one up: horn9, horn10"""
    head = name.rstrip("0123456789"); n = name[len(head):]; return f"{head}{int(n) + 1}" if n and str(int(n)) == n else None


def names(cells):
    """a column's words: "" as the row above, "+" the row above's with its number one up"""
    if not all(c is None or isinstance(c, str) for c in cells) or {"", "+"} & set(cells): return cells
    return [c if c is None or not i or cells[i - 1] is None else "" if c == cells[i - 1] else "+" if c == next_of(cells[i - 1]) else c for i, c in enumerate(cells)]


def table(things):
    first = things[0]; keys = list(dict.fromkeys(k for t in things for k in t)); lack = object()
    same = {k for k in first if all(t.get(k, lack) == first[k] and type(t[k]) is type(first[k]) for t in things)}
    keys = sorted((k for k in keys if k not in same), key=lambda k: sum(k not in t for t in things))
    whole, cols = {}, []
    for k in keys:
        cells = [t.get(k) for t in things]; q = numbers(cells)
        if q: whole[k] = q[0]
        if not q: k, cells = column(k, cells); cols.append((k, names(cells)))
        elif q[1]: cols.append((k + "=", q[1]))
    R = [[c[i] for _, c in cols] for i in range(len(things))]
    for r in R:
        while r and r[-1] is None: r.pop()
    return {**{k: first[k] for k in first if k in same}, "each": " ".join(n for n, _ in cols), **({"columns": whole} if whole else {}), "rows": R}


def tables(L):
    """the things of a list as tables where that is shorter: the best cuts of the list, by their estimated lengths"""
    n = len(L); J = [{k: said(v) for k, v in t.items()} for t in L]; able = [all(v is not None for v in t.values()) and not {"each", "rows", "columns"} & set(t) and not any(set(" |=") & set(k) for k in t) for t in L]
    def cell(v, s):
        g = grid(v); p = g and per_of(v); return min(len(s), len(text(v, p, 1)) + 2) if p else 3 * len(v) if isinstance(v, list) and v and all(map(number, v)) else len(s)
    C = [{k: cell(t[k], j[k]) + 1 for k in t} if ok else {} for t, j, ok in zip(L, J, able)]
    best, cut = [0] + [float("inf")] * n, [0] * (n + 1)
    for i in range(n):
        one = best[i] + sum(len(k) + len(s) + 4 for k, s in J[i].items()) + 3
        if one < best[i + 1]: best[i + 1], cut[i + 1] = one, i
        if not able[i]: continue
        same = dict(J[i]); held = sum(len(k) + len(s) + 4 for k, s in same.items()); total = dict(C[i]); cells = 0; names = 0; cols = set()
        for j in range(i + 1, min(n, i + WINDOW)):
            if not able[j]: break
            for k in [k for k, s in same.items() if J[j].get(k) != s]:
                held -= len(k) + len(same.pop(k)) + 4; cols.add(k); names += len(k) + 1; cells += total.get(k, 0)
            for k, c in C[j].items():
                if k in cols: cells += c
                elif k not in same: cols.add(k); names += len(k) + 1; cells += c
            # (`total`: a column's cells so far, for a key that stops being shared)
            for k in same: total[k] = total.get(k, 0) + C[j][k]
            here = best[i] + held + names + cells + 3 * (j - i + 1) + 24
            if here < best[j + 1]: best[j + 1], cut[j + 1] = here, i
    out, j = [], n
    while j: out.append(L[cut[j]:j]); j = cut[j]
    new = []
    for run in reversed(out):
        t = table(run) if len(run) > 1 else None
        new += [t] if t and size(t) < size(run) - 2 else run
    return new


# ---- a whole definition ------------------------------------------------------------------------------------------------
def fold_list(L):
    out, plain = [], []
    def flush(): out.extend(tables([{k: fold(v, k) for k, v in t.items()} for t in plain])); plain.clear()
    for s in sides(L):
        if isinstance(s, tuple): flush(); out.append({"both": fold_wing(s[0]), **({"but": s[1]} if s[1] else {})})
        else: plain.append(s)
    flush(); return out


def fold_wing(L):
    out, i, plain = [], 0, []
    while i < len(L):
        n, entry = opening(L, i)
        if n: out += tables(plain) + [{**entry, "by": packed_rows(entry["by"], packed)}]; plain = []; i += n
        else: plain.append(L[i]); i += 1
    return out + tables(plain)


def fold(v, key=None):
    if isinstance(v, dict): return {k: fold(x, k) for k, x in v.items()}
    if not isinstance(v, list) or not v: return v
    if all(isinstance(x, dict) for x in v): return fold_list(v)
    if grid(v) or all(map(number, v)): return v if key in TABLED and len(v) < 60 else packed_rows(v, packed)
    return [fold(x) for x in v]


TABLED = ("pts", "root", "edge")   # (what a table packs shorter, all its cells alike)


def unfold(v):
    if isinstance(v, dict):
        if "packed" in v and "back" in v: R = rows_of(v); return [x for r in R for x in r] if "flat" in v else R
        return {k: unfold(x) for k, x in v.items()}
    if not isinstance(v, list): return v
    return [t for x in v for t in entry_of(x)]


def untable(x):
    """a table's things (creaturefold.js tableOf)"""
    cols = [c.split("|") for c in x["each"].split(" ") if c]; shared = {k: v for k, v in x.items() if k not in ("each", "rows", "columns")}
    whole = {k: iter(unfold(q)) for k, q in x.get("columns", {}).items()}; every = [k for k in whole if [k + "="] not in cols]; above, out = {}, []
    for cells in x["rows"]:
        t = {**copy.deepcopy(shared), **{k: next(whole[k]) for k in every}}
        for (name, *how), v in zip(cols, [*cells, *[None] * (len(cols) - len(cells))]):
            key = name.rstrip("=")
            if v == "": v = above[key]
            elif v == "+": v = next_of(above[key])
            above[key] = v
            if v is None: continue
            t[key] = next(whole[key]) if key != name and number(v) else rows_from(v, *map(int, how)) if how and isinstance(v, str) else v
        out.append(unfold(t))
    return out


def entry_of(x):
    if not isinstance(x, dict): return [unfold(x)]
    if isinstance(x.get("each"), str) and "rows" in x: return untable(x)
    if isinstance(x.get("both"), list): L = unfold(x["both"]); return L + [{**twin(p), **x.get("but", {}).get(str(i), {})} for i, p in enumerate(L)]
    if "opens" in x: return [b for n, row in zip(x["opens"], unfold(x["by"])) for b in bones(n, x["on"], row)]
    return [unfold(x)]


# ---- files ------------------------------------------------------------------------------------------------------------
WIDE = 150   # (what is shorter stays on one line)


def lines(v, ind=0):
    """JSON, a line to a thing or a table's row: short, and still found with grep"""
    s = said(v)
    if len(s) <= WIDE or not isinstance(v, (dict, list)) or isinstance(v, list) and not any(isinstance(x, (dict, list)) for x in v): return s
    if isinstance(v, list) and grid(v): return s
    a, b = "[]" if isinstance(v, list) else "{}"
    if isinstance(v, dict) and "id" in v: return s
    pad = " " if ind == 0 else ""     # (the definition's own keys stand in by one; below them only the line counts)
    body = [lines(x, ind + 1) if isinstance(x, dict) else said(x) for x in v] if a == "[" else [f"{said(k)}:{lines(x, ind + 1)}" for k, x in v.items()]
    return a + "\n" + ",\n".join(pad + x for x in body) + "\n" + b


def read(path):
    with open(path, encoding="utf-8") as f: return unfold(json.load(f))


def folded_text(doc):
    new = fold(doc); t = lines(new) + "\n"
    if unfold(json.loads(t)) != doc: raise ValueError("a definition that does not read back as it was")
    return t


def write(path, doc):
    _put(path, folded_text(doc))


def _put(path, t):   # (a file beside it, then in its place: whoever reads meanwhile gets the old one whole)
    with open(path + ".new", "w", encoding="utf-8") as f: f.write(t)
    os.replace(path + ".new", path)


def _one(job):
    path, dry, opened = job; before = os.path.getsize(path); t = lines(read(path)) + "\n" if opened else folded_text(read(path))
    if not dry:
        _put(path, t)
    return path, before, len(t.encode())


if __name__ == "__main__":
    from multiprocessing import Pool
    dry, opened = "--dry" in sys.argv, "--open" in sys.argv; F = [a for a in sys.argv[1:] if not a.startswith("--")]
    if opened and not F: sys.exit("--open: which files?")
    F = F or sorted(glob.glob(os.path.join(CREATURES, "**", "*.json"), recursive=True))
    with Pool(8) as p: R = p.map(_one, [(f, dry, opened) for f in F], 4)
    for path, a, b in sorted(R, key=lambda r: -r[2])[:20]: print(f"{b // 1000:5} kB  was {a // 1000:4}  {os.path.relpath(path, CREATURES)}")
    print(f"{len(R)} files: {sum(r[1] for r in R) // 1000} kB -> {sum(r[2] for r in R) // 1000} kB")
