#!/usr/bin/env python3
"""THE MONUMENTS' WATER MADE TO RUN (2026-12-31). Their pools were painted slabs and their jets solid cones: this lays the
game's living water (`flow` markers: code/js/water/fountains.js) over the slabs and in place of the cones.

    python3 code/tools/archgen/waters.py [monument ...]      (all of them; safe to run again: it replaces its own parts)

SURFACES: the parts that are still water -- each gets "<part> surface", its own outline just over its top.
JETS: water thrown from the tops of a part's every copy ("<part> water"). GONE: the solid cones. MORE: parts laid out by hand."""
import copy, math, os, sys
import folded
from kit import ROOT, r4, write_json

SURFACES = {
    "taj-mahal": ["water 1", "water 2", "water 3"], "itimad-ud-daulah": ["water"], "bibi-ka-maqbara": ["water 1", "water 2"], "humayun-tomb": ["water 1", "water 2", "water 3", "water 4"],
    "zwinger": ["basin water", "long basin water", "rampart shell water", "nymphenbad fountain water", "nymphenbad cascade pool"], "burj-al-arab": ["fountain water"], "versailles": ["water parterres", "garden water", "latona water"],
    "alhambra": ["machuca pool water", "cuarto dorado basin water", "myrtles pool water", "fountain water"], "hawa-mahal": ["fountain water"], "lateran-obelisk": ["water"],
    "pantheon-obelisk": ["water"], "flaminio-obelisk": ["water"], "drachenburg": ["fountain water"], "el-escorial": ["garden basin water", "pool water"], "cordoba": ["basin water"],
    "mazar-e-quaid": [f"pool water {k}" for k in range(1, 6)], "palais-garnier": ["basin water"], "badshahi-mosque": ["pool water"], "golden-temple": ["pool water"], "gateway-arch": ["pool water"],
    "hatshepsut": ["basin water"], "wild-goose-pagoda": ["basin 1 water", "basin 2 water"], "meenakshi": ["tank water"], "karnak": ["sacred lake water"]
}
JETS = {
    "taj-mahal": {"fountains": dict(h=2.2, r=.05, n=4, spread=.4)}, "itimad-ud-daulah": {"path fountains": dict(h=.9, r=.035, n=3, spread=.18)}, "bibi-ka-maqbara": {"fountains": dict(h=1.5, r=.05, n=4, spread=.3)},
    "burj-al-arab": {"fountain water": dict(h=9, r=.16, n=9, spread=1.6)}, "versailles": {"water parterres": dict(h=8, r=.14, n=8, spread=1.3), "garden water": dict(h=6, r=.12, n=7, spread=1.0)},
    "zwinger": {"basin jet bowls": dict(h=5.5, r=.11, n=7, spread=.9)}, "hawa-mahal": {"fountain spout": dict(h=1.3, r=.05, n=5, spread=.45)}, "hassan-ii-mosque": {"fountain flowers": dict(h=1.3, r=.05, n=5, spread=.7)},
    "alhambra": {"fountain bowl": dict(h=.35, r=.03, n=4, spread=.12), "lindaraja fountain": dict(h=.5, r=.03, n=4, spread=.2)}, "el-escorial": {"garden basin water": dict(h=.8, r=.035, n=3, spread=.15)},
    "mazar-e-quaid": {f"pool water {k}": dict(h=2.4, r=.06, n=5, spread=.5) for k in range(1, 6)},
}
GONE = {"burj-al-arab": ["fountain jet"], "zwinger": ["basin jets", "nymphenbad jets"], "petronas-towers": ["forecourt jets", "lake jets", "lake jet", "lake arches"]}

flow = lambda at, **data: {"type": "marker", "role": "flow", "at": [[r4(v) for v in q] for q in at], "data": data}
WALL = [-15.76, -21.08, -26.4, -31.72, -37.04, 15.76, 21.08, 26.4, 31.72, 37.04]
NYMPHS = [(-96.4, 1.7), (-97.8, 3.4), (-99.2, 5.1), (-100.6, 6.8)]   # (each step's front edge)
MORE = {
    "alhambra": {"lions' water": flow([[21.25, 27.72, -41.45, 0]], kind="ring", count=12, r=1.72, out=-.34, drop=.55, h=.02, wide=.022, n=2, spread=.03)},        # (out of each lion's mouth)
    "versailles": {"latona frogs' water": flow([[0, .6, -172, 0]], kind="ring", count=28, r=16.6, out=9.5, h=4.2, wide=.07, n=3, spread=.5)},                      # (the frogs spit at Latona, all of them)
    "drachenburg": {"fountain spouts": flow([[40.2192, 6.9, -7.3026, 0]], kind="ring", count=8, r=.42, out=-1.3, drop=2.8, h=.08, wide=.04, n=3, spread=.12)},
    # the Nymphenbad's cascade: four great steps down to its basin, the water a sheet over each
    "zwinger": {"nymphenbad falls": flow([[x, y + .03, -44.3, math.pi / 2] for x, y in NYMPHS], kind="fall", w=5.6, h=[1.16, 1.7, 1.7, 1.7], out=.7),
                "nymphenbad steps' water": flow([[x - .7, y + .03, -44.3, 0] for x, y in NYMPHS], kind="sheet", r=.7, h=2.8, run=[.7, 0]),
                "nymphenbad sprays": flow([[-74.8 + x, .5, -44.5 + z, 0] for x, z in ((0, 0), (-3.5, -3.5), (-3.5, 3.5), (3.5, -3.5), (3.5, 3.5))], kind="spray", h=[4.2, 2.8, 2.8, 2.8, 2.8], r=.08, n=6, spread=.6),
                "wall fountains' water": flow([[x, 1.9, 59.46, math.pi] for x in WALL], kind="spray", h=.05, out=.75, drop=1.4, r=.06, n=3, spread=.1)},
    # St Peter's two: the water spills off the little bowl's rim onto the great one, and all round that into the basin
    "st-peters": {f"{who} fountain spill": flow([[x, 5.62, 0, 0], [x, 3.92, 0, 0]], kind="rim", r=[1.5, 2.9], h=[1.7, 2.95], out=.25) for who, x in (("Maderno", 59.8), ("Bernini", -59.8))}
        | {f"{who} fountain bowls' water": flow([[x, 5.6, 0, 0], [x, 3.9, 0, 0]], kind="pool", r=[1.46, 2.86], seg=20) for who, x in (("Maderno", 59.8), ("Bernini", -59.8))},
    "aurea": {"cascade sheets": flow([[0, 6.56 - 1.0286 * i, 65.84 + 2.8286 * i, 0] for i in range(6)], kind="fall", w=8.2, h=1.0286, out=.6),
              "cascade runs": flow([[0, 6.56 - 1.0286 * i, 64.67 + 2.8286 * i, 0] for i in range(6)], kind="sheet", r=4.1, h=1.17, run=[0, .8])},
    "petronas-towers": {"forecourt sprays": flow([[x, .3, 100 + 5 * i, 0] for x in (-2, 7.3) for i in range(10)], kind="spray", h=3.2, r=.06, n=5, spread=.5),
                        "lake symphony": flow([[-14, .1, -196, 0], [-40, .1, -222, 0]], kind="ring", count=12, r=5.5, out=1.2, h=9, wide=.1, n=4, spread=.7, play=[1, 2, 0]),
                        "lake symphony arcs": flow([[-14, .1, -196, 0]], kind="ring", count=20, r=6, out=-8, h=5, wide=.07, n=2, spread=.2),   # (the lake's own evening show)
                        "lake symphony hearts": flow([[-14, .1, -196, 0], [-40, .1, -222, 0]], kind="spray", h=22, r=.24, n=10, spread=2.4, play=[1, 0, 0])},
}


def top(p):
    """how high a part stands over its placement"""
    return p["sections"][-1]["s"] if "sections" in p else p["height"]


def surface(p):
    """a still water's own outline as a pool, a finger over its top"""
    at = [[x, y + top(p) + .012, z, *a] for x, y, z, *a in p["at"]]
    plan = p.get("plan", {})
    if p["type"] == "box" or "rect" in plan:
        w, l = plan["rect"] if plan else (p["width"], p["length"])
        return flow(at, kind="sheet", r=r4(w / 2), h=r4(l / 2))
    if "points" in plan: return flow(at, kind="basin", pts=[r4(v) for q in plan["points"] for v in q])
    n, r = plan.get("sides", p.get("sides", 24)), plan.get("radius", p.get("radius"))
    return flow(at, kind="pool", r=r4(r * math.cos(math.pi / n)), seg=max(24, n))


def water(name):
    path = os.path.join(ROOT, f"assets/architecture/{name}.json"); d = folded.read(path); P = d["parts"]; before = len(P)
    new = {f"{k} surface": surface(P[k]) for k in SURFACES.get(name, [])}
    for k, jet in JETS.get(name, {}).items(): new[f"{k} water"] = flow([[x, y + top(P[k]), z, 0] for x, y, z, *_ in P[k]["at"]], kind="spray", **jet)
    new.update(copy.deepcopy(MORE.get(name, {})))
    for k in GONE.get(name, []): P.pop(k, None)
    for k in new: P.pop(k, None)
    P.update(new); gone = set(GONE.get(name, [])) | set(new)
    if isinstance(d.get("build"), list): d["build"] = [k for k in d["build"] if k not in gone] + list(new)
    write_json(path, d); print(f"{name}: {before} -> {len(P)} parts")


if __name__ == "__main__":
    for name in sys.argv[1:] or sorted({*SURFACES, *JETS, *MORE, *GONE}): water(name)
