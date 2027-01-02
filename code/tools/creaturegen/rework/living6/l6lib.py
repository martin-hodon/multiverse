# l6lib.py (2027-01-01): the sixth group -- the missing mammals, living and extinct, and their forerunners. Everything that reshapes a base comes
# from living5 (l5lib.py the species, looks.py the rows); here only what brings a name into the world: its land in assets/world/fauna.json.
#   python3 rework/living6/<group>.py [names]     writes, folds, registers, build-checks and lists them (none: all of the group)
import sys, os, re, json, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "living5"))
import l5lib, looks                        # noqa: E402
from l5lib import *                        # noqa: F401,F403
from looks import paints, tint             # noqa: F401
import game                                # noqa: E402
SPECIES, LOOKS = l5lib.SPECIES, looks.LOOKS; SPECIES.clear(); LOOKS.clear()
BY = "code/tools/creaturegen/rework/living6/" + os.path.basename(sys.argv[0]); LANDS = {}
FAUNA = REPO + "assets/world/fauna.json"


def sp(path, after, lands):
    """a species of its own file, and the lands it lives in ("deep": of deep time)"""
    LANDS[path.split("/")[1]] = lands; return l5lib.sp(path, after)


def look(path, name, note, lands, scale=1.0, params=None, **colors):
    """a row on a model we have, a species by its own name"""
    LANDS[name] = lands; put = looks.look(path, name, note, scale, params, **colors)

    def made(f):                           # (a row keeps the rig: what snout() would move of it, a frame's formulas among them, is left out)
        def g(d): d.pop("muzzle", None); d.pop("nose", None); f(d)
        put(g); return f
    return made


def settle(name):
    """the name at the end of its lands' lists: `india`: its wild ones, `india.sea`: its water's, `deep`, `deepWater.sea`"""
    for land in LANDS[name].split():
        t = open(FAUNA, encoding="utf-8").read(); top, _, water = land.partition(".")
        at = t.index(f'"{top}": ') if top.startswith("deep") else t.index(f'"{top}": {{', t.index('"regions"'))
        key = water or ("deep" if top == "deep" else "wild"); ind = {"deep": " ", "deepWater": "  "}.get(top) or ("    " if water else "   ")
        m = re.compile(rf'\n{ind}"{key}": \[(.*?)\s*\]', re.S).search(t, at - 3)
        if f'"{name}"' in m.group(1): continue
        t = t[:m.end(1)] + f',\n{ind} "{name}"' + t[m.end(1):]; json.loads(t)
        with open(FAUNA + ".new", "w", encoding="utf-8") as f: f.write(t)
        os.replace(FAUNA + ".new", FAUNA)


def main():
    for name in sys.argv[1:] or [*LOOKS, *SPECIES]:
        if name in LOOKS: looks.write(name)
        else: path, after, f = SPECIES[name]; d = f(); d["name"] = name; l5lib.put(path, d, after)
        settle(name)


def old(path, name, note, scale=1.0, params=None, lands="deep", **colors):
    """a look for a beast of deep time"""
    return look(path, name, "EXTINCT: " + note, lands, scale, params, **colors)


def long_neck(d, f):
    """game.py's short_neck for a rig that may lack a nose or eyes of its own"""
    lack = [k for k in ("nose", "eyes") if k not in d]
    for k in lack: d[k] = [0, 0]
    game.short_neck(d, f)
    for k in lack: del d[k]


def ends(d, id, f0, f1):
    """a tube's or sweep's thickness, f0 as thick at its root and f1 at its tip"""
    P = shape(d, id)["pts"]; n = len(P) - 1
    for i, p in enumerate(P): p[3] *= f0 + (f1 - f0) * i / n


def tip_of(d, id, u):
    """the points of a tail from the share u of its length on, without their thickness"""
    P = shape(d, id)["pts"]; return [p[:3] for p in P[int(len(P) * u):]]


def rings(d, color, shares, r, id="tail", bone="tail", w=1):
    """rings painted round a tail at those shares of its points"""
    P = shape(d, id)["pts"]
    for i, u in enumerate(shares): k = min(len(P) - 1, round(u * (len(P) - 1))); paints(d, f"ringP{i}", "sphere", color, r * .1, bone=bone, c=P[k][:3], r=r * w)


def stripe(d, id, color, pts, kc, bone=None, **kw): return paints(d, id, "tube", color, kc, pts=pts, **({"bone": bone} if bone else {}), **kw)


def circles(d, *ids_):
    """tubes as plain circles [x, y, z, r]: a point's fifth number, its flatness, would be scaled with the row's size"""
    for i in ids_: s = shape(d, i); s["pts"] = [p[:4] for p in s["pts"]]


def without_ears(d): drop(d, "^ear")
