# cervicapra_horns.py (2026-12-21, code/tools/creaturegen/rework/living3/): THE BLACKBUCK'S HORNS, swapped in place. The
# blackbuck (assets/creatures/mammals/cervicapra.json) carries hand tuning its generator chain (sc/ung/cervid.py, then
# cervicapra_soft.py) no longer reproduces, so it is NOT regenerated: this loads the JSON as TEXT, takes out its horn rows
# (`horn`/`hornR`, and the old corkscrew `hornRidge` wound round a straight cone) and puts the new pair where the first
# was, every other byte left as it was. Repeatable: run it again and it writes the same file.
#   The horn: hornlib.spiral_horn -- a TIGHT CORKSCREW, ~4 turns of a small helix (the centreline ~1-1.5 cm off its
#   line) round a line raked up, a little back and out (the pair a V); ~0.5 m along the horn; near black, the tip a touch
#   greyer; ringed (`pat: ridges`) on a pattern frame of its own, laid along the horn's line with a small r so the rings
#   come close (~1 cm), as a blackbuck's do. Two rows, not one `mirror`ed: bodyspec.js twin() mirrors a placed patFrame
#   but not an authored `frame`, so the right horn (`hornR`: every z negated -- the twist turns the other way, as a real
#   pair's does) carries its own. `when: horns`: the doe (`horns: false`) stays hornless. Rooted on the skull top just
#   before the ears, its base faired in.
import json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hornlib import spiral_horn, nrm   # noqa: E402
PATH = os.path.normpath(os.path.join(HERE, "../..", "..", "..", "..", "assets", "creatures", "mammals", "cervicapra.json"))
HORN_IDS = ("horn", "hornR", "hornRidge")
BASE = [0.706, 1.176, 0.017]
AXIS = [-0.42, 0.85, 0.36]
LENGTH, TURNS, R0, RING = 0.45, 4.0, 0.021, 0.0065
# (60-odd points and 12 sides: the pair costs ~3.7k triangles over the old straight horns near, ~0.4k far. Rings in the
#  GIRTH as well -- r swelling every 1.2 cm -- read best of all but cost 25-50k more near: the rings are paint only)
N, SIDES = 64, 12

def rho(t):
    return 0.003 + 0.011 * math.sin(math.pi * min(1.0, t * 1.1) * 0.85)

def horn_rows():
    pts = spiral_horn(BASE, AXIS, LENGTH, TURNS, rho, R0, n=N)
    u = [round(v, 4) for v in nrm(AXIS)]
    z = lambda v: [v[0], v[1], round(-v[2], 4)] + list(v[3:])
    rows = []
    for rid, P, U in (("horn", pts, u), ("hornR", [z(p) for p in pts], z(u))):
        rows.append({"id": rid, "type": "horn", "bone": "head", "pts": P, "color": "#221c18", "sides": SIDES,
                     "pat": "ridges", "frame": {"o": P[0][:3], "u": U, "v": [1, 0, 0], "r": RING},
                     "bands": [[0.86, 1.0, "#463c34"]], "fair": 0.006, "when": "horns", "wet": 0.25})
    return rows

def main():
    text = open(PATH, encoding="utf-8").read()
    out = []; put = False
    for ln in text.split("\n"):
        m = re.match(r'^(\s*)\{"id": "([^"]+)"', ln)
        if m and m.group(2) in HORN_IDS:
            if not put:
                out += [m.group(1) + json.dumps(r, ensure_ascii=False) + "," for r in horn_rows()]; put = True
            continue
        out.append(ln)
    assert put, "no horn row found"
    # (the old last row, hornRidge, had no comma: the row now last before the `]` must not keep one)
    for i in range(len(out) - 1):
        if out[i + 1].strip().startswith("]") and out[i].rstrip().endswith(","): out[i] = out[i].rstrip()[:-1]
    new = "\n".join(out)
    json.loads(new)
    open(PATH, "w", encoding="utf-8").write(new)
    print("horn rows swapped:", PATH)

if __name__ == "__main__":
    main()
