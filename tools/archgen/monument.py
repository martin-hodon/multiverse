"""monument.py -- WHAT A SINGLE MONUMENT'S SCRIPT NEEDS BESIDES THE KIT (2026-12-26): the ground it stands on (a level apron, or a
hillside with a mound on it and a way cut into it), lettering on a leaning face, a pattern of its own, and the writing of the
definition, its finish and their places in the catalogue in one call.

    from monument import Site, heightfield, lean, add_patterns
    S = Site("tomb-of-cyrus", "Tomb of Cyrus"); A = S.D.add
    S.write(ABOUT, rules, stone, era="...", region="...")
Used by antiquity.py, arches.py, greek_west.py, passage_tombs.py, washington.py."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, ROOT, at, index_add, r4, write_json
from meshkit import Mesh
from paintkit import add_patterns   # (for the scripts that import it from here)


class Site:
    def __init__(self, key, name):
        self.key, self.name, self.D = key, name, Doc()

    def write(self, about, rules, stone, finish_about="", **extra):
        D = self.D
        D.write(f"assets/architecture/{self.key}.json", name=self.name, about=about, params={"detail": 4}, **extra)
        known = set(D.parts)
        for r in rules:   # (a rule for a part that is not there is a slip of the pen)
            for p in r.get("parts", []):
                if not (p in known or p.startswith("kind:") or any(p.startswith(k) for k in known)): print(f"  {self.key}: no part {p!r}")
        write_json(f"assets/finishes/{self.key}.json", {"name": self.name, "building": f"architecture/{self.key}",
                   "_about": finish_about or f"{self.name} (tools/archgen).", "stone": stone, "rules": rules})
        index_add(("Architecture", f"architecture/{self.key}"), ("Finishes", f"finishes/{self.key}"))


def box(w, l, h, places, **kw):
    """a block w (x) by l (z) by h, each placement its foot's middle"""
    return {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": places, **kw}


def heightfield(xs, zs, f, holes=None, **kw):
    """the ground as a skin over the lines xs by zs, its height f(x, z); `holes(x, z)` true: a cell left out (its middle)"""
    V, F, n = [], [], len(zs)
    for x in xs:
        for z in zs: V += [r4(x), r4(f(x, z)), r4(z)]
    for i in range(len(xs) - 1):
        for j in range(n - 1):
            if holes and holes((xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2): continue
            a, b, c, d = i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1
            F += [a, d, c, a, c, b]
    return {"type": "mesh", "verts": V, "faces": F, "walked": True, **kw}


def lines(a, b, step, *more):
    """the stations a..b about `step` apart, those in `more` among them"""
    n = max(1, round((b - a) / step)); out = {r4(a + (b - a) * k / n) for k in range(n + 1)} | {r4(m) for m in more if a <= m <= b}
    xs = sorted(out); keep = {r4(m) for m in more} | {r4(a), r4(b)}
    return [x for i, x in enumerate(xs) if x in keep or all(abs(x - y) > step * .3 for y in keep)]


def lean(bars, f):
    """an inscription (lettering.raised) laid on another face: each stroke's ends through f(x, y, z)"""
    return {**bars, "lines": [[r4(v) for p in (l[:3], l[3:]) for v in f(*p)] for l in bars["lines"]]}


R = lambda w, h, x, y, f, **k: {"shape": "rect", "w": r4(w), "h": r4(h), "at": [r4(x), r4(y)], "fill": f, **k}
FR = lambda w, h, t, x, y, f: {"shape": "frame", "w": r4(w), "h": r4(h), "t": r4(t), "at": [r4(x), r4(y)], "fill": f}
