"""paintkit.py -- a building's own patterns written into the library (assets/patterns/<family>.json), one a line, those of the same
name replaced: add_patterns("panels", {"pantheon wall": {...}}). The rest of the file is left byte for byte."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def add_patterns(family, pats):
    path = os.path.join(ROOT, f"assets/patterns/{family}.json")
    text = open(path).read(); have = json.loads(text)["patterns"]
    for k in pats:
        if k in have:
            text, n = re.subn(r',?\n    %s: \{"size".*' % re.escape(json.dumps(k)), lambda m: "," if m.group().endswith(",") and m.group()[0] == "," else "", text)
            if n != 1: raise ValueError(f"{family}/{k} is in the library in another form: not replaced")
    end = re.search(r"\s*\}\s*\}\s*$", text)
    body = text[:end.start()].rstrip(",")
    text = body + "".join(f",\n    {json.dumps(k)}: {json.dumps(d)}" for k, d in pats.items()) + text[end.start():]
    got = json.loads(text)["patterns"]
    if set(got) != set(have) | set(pats) or any(got[k] != have[k] for k in have if k not in pats): raise ValueError("the library would change beyond the patterns given")
    open(path + ".new", "w").write(text); os.replace(path + ".new", path)   # (several scripts write here)


R = lambda w, h, x, y, fill, **kw: {"shape": "rect", "w": w, "h": h, "at": [x, y], "fill": fill, **kw}
veins = lambda a, b, freq=1.0, amount=.8, **kw: {"field": "veins", "colors": [a, b], "freq": freq, "turns": 2, "amount": amount, **kw}


def slab(w, h, x, y, a, b, freq=1.0, amount=.8, edge=None, t=.05):
    """one slab of veined marble in its frame: `a` its ground, `b` its veins"""
    return [*([R(w + 2 * t, h + 2 * t, x, y, edge)] if edge is not None else []), R(w, h, x, y, a), veins(a, b, freq, amount, clip={"shape": "rect", "w": w, "h": h, "at": [x, y]})]


def disc(r, x, y, fill, edge, t=.05): return [{"shape": "circle", "r": r + t, "at": [x, y], "fill": edge}, {"shape": "circle", "r": r, "at": [x, y], "fill": fill}]
