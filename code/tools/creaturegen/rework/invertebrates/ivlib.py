# ivlib.py (2027-01-01): the helpers of this folder -- the insects, spiders and sea invertebrates made in the third round. The animals are
# built with ../insects/insectlib.py (Bug), ../winged/wlib.py (WBug, wings) and ../living5/shells.py (`made`: a fixed creature at unit
# size); here only how they are kept:
#   @sp(path, after, **lands)   a species' function: it returns a Bug or a whole definition; lands: fauna.json's lists it joins
#   @row(path, name, note, scale, **colours)   a look of a base that is a species of its own (living5/looks.py `look`)
#   python3 rework/invertebrates/<group>.py [names]     writes, folds, registers, builds and casts them (none: all of the group)
import sys, os, re, json, copy, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); RW = os.path.join(HERE, "..")
sys.path[:0] = [os.path.join(RW, d) for d in ("insects", "winged", "living3", "living5", "sea2")] + [os.path.join(HERE, "../../sharp")]
import l5lib, looks, runs2brush, insectlib   # noqa: E402
sys.path.insert(0, os.path.join(RW, "insects"))           # (its beetles.py before living3's)
REPO, creaturefold = l5lib.REPO, l5lib.creaturefold
BY = "code/tools/creaturegen/rework/invertebrates/" + os.path.basename(sys.argv[0]); DAY = f"(2027-01-01, {BY})"
SPECIES, LANDS = {}, {}
FINE = re.compile(r"(hair|fuzz|fur|shag|bristle|gill|comb|fringe|tent|forkarm|prong.*arm|saw.*arm|leg\d+_|legHair|shinHair|palpHair|thread|spike|shinSpike|legSpike)")      # (drawn as strands: few faces, gone far off)
WARM = "mediterranean nile neareast india china japan mesoamerica africa seasia australia southamerica oceania".split()
REEF = "neareast india mesoamerica africa seasia australia oceania".split()
ALL = ["europe", "north", "northamerica", *WARM]


def cast(name, kind, lands):
    """the name added to those lists of fauna.json, its text otherwise kept: kind small, or a water's fresh / sea / bed / giants; the land
    `deep`: the seas of old"""
    f = REPO + "assets/world/fauna.json"; t = open(f).read(); d = json.loads(t); new = t
    for r in lands:
        at = d["deepWater"] if r == "deep" else d["regions"][r] if kind == "small" else d["regions"][r]["water"]
        if name in at[kind]: continue
        i = new.index('"deepWater": {') if r == "deep" else new.index(f'"{r}": {{', new.index('"regions": {')); i = new.index(f'"{kind}": [', i); e = new.index("]", i)
        k = len(new[:e].rstrip()); new = new[:k] + f', "{name}"' + new[k:]; at[kind].append(name)
    if new == t: return
    assert json.loads(new) == d, name
    with open(f + ".new", "w") as o: o.write(new)
    os.replace(f + ".new", f)


def sp(path, after, **lands):
    def keep(f): n = path.split("/")[1]; SPECIES[n] = (path, after, f); LANDS[n] = lands; return f
    return keep


def row(path, name, note, scale=1.0, lands=None, params=None, **colours):
    def keep(f): looks.look(path, name, note, scale, params, **colours)(f); SPECIES[name] = None; LANDS[name] = lands or {}; return f
    return keep


def put(path, d, after):
    """the definition written folded (a run of like panels as one brush), listed after its sibling, built once in node"""
    if isinstance(d, insectlib.Bug): d = d.build()
    d["sculpt"]["shape"] = runs2brush.convert(d["sculpt"]["shape"], 10, insectlib.BUNDLE)[0]
    for s in d["sculpt"]["shape"]:
        if s["type"] == "horn" and FINE.match(s["id"]): s.update({"strand": True, "n": 3})
    creaturefold.write(REPO + f"assets/creatures/{path}.json", l5lib.tidy(d, 8)); l5lib.register(path, after)
    r = subprocess.run(["node", "--import", "../../reg.mjs", "check.mjs", path], capture_output=True, text=True, cwd=os.path.join(RW, "insects")); print((r.stdout + r.stderr).strip()[-400:])


def main():
    for n in sys.argv[1:] or SPECIES:
        if SPECIES[n]: path, after, f = SPECIES[n]; put(path, f(), after)
        else: looks.write(n)
        for kind, lands in LANDS[n].items(): cast(n, kind, lands)


# ---- reshaping a look, in the base's own body lengths `L` ------------------------------------------------------------
def less(d, *pre): d["sculpt"]["shape"] = [s for s in d["sculpt"]["shape"] if not s["id"].startswith(pre)]
def of(d, id): return next(s for s in d["sculpt"]["shape"] if s["id"] == id)


def laid(d, L, id, c, r, color, bone="body", kc=.01, mirror=False, **kw):
    """a patch of colour: an ellipsoid of paint (a solid one with op=None)"""
    d["sculpt"]["shape"].append({"id": id, "type": "ell", "op": "paint", "c": [v * L for v in c], "r": [v * L for v in r], "kc": kc * L, "color": color, "bone": bone, **({"mirror": True} if mirror else {}), **kw})
    if kw.get("op", 1) is None: q = d["sculpt"]["shape"][-1]; del q["op"]; q["k"] = q.pop("kc")
    return d["sculpt"]["shape"][-1]


def spike(d, L, id, pts, color, bone="body", mirror=True, sides=7, **kw):
    """a horn: [[x, y, z, radius], ...]"""
    d["sculpt"]["shape"].append({"id": id, "type": "horn", "pts": [[v * L for v in p] for p in pts], "color": color, "bone": bone, "sides": sides, **({"mirror": True} if mirror else {}), **kw})


def sheet(id, color, at, nu, nv, **kw):
    """a curved surface at(u -1..1, v 0..1) -> [x, y, z, its half thickness], as a grid of faces"""
    n = lambda i, j: i * (nv + 1) + j
    return {"id": id, "type": "sheet", "pts": [at(-1 + 2 * i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)], "tris": [q for i in range(nu) for j in range(nv) for q in (n(i, j), n(i + 1, j), n(i + 1, j + 1), n(i, j), n(i + 1, j + 1), n(i, j + 1))], "k": .006, "color": color, **kw}
