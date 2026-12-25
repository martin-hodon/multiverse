# BLACKBUCK SOFTER EDGES (2026-12-19, motion review): assets/creatures/mammals/cervicapra.json is cervid.py's output
# finished downstream (sharp/ horns, ears2.py fins, the tail dock), so cervid.py does not reproduce it: this patches the
# JSON's lines in place, once (it checks for the new mesh line). The white underparts and inner-leg fields came out with
# saw-tooth triangle edges and the body shaded in flat facets: a hard-edged shade (k .012) and paints (kc .006-.008) on
# a coarse mesh. As the okapi's: the edges softer (shade k .06, paints kc .024 / .018) and more triangles
# (tris 6800 -> 13000 near, focus on the legs' upper bones). cervid.py notes it (its values are shared with the oryx, left as they are).
import re, sys
P = "/home/martin/store/apps/multiverse/assets/creatures/mammals/cervicapra.json"
t = open(P).read()
if '"tris": [13000, 2600]' in t: sys.exit("already done")
rep = [('"mesh": {"tris": [6800, 2200]}', '"mesh": {"tris": [13000, 2600], "focus": {"legFLu": 1.5, "legFRu": 1.5, "legHLu": 1.5, "legHRu": 1.5}}'),
       ('"op": "paint", "kc": 0.008,', '"op": "paint", "kc": 0.024,'),
       ('"op": "paint", "kc": 0.006,', '"op": "paint", "kc": 0.018,'),
       ('"mode": "mix", "tol": 0.04, "k": 0.012,', '"mode": "mix", "tol": 0.04, "k": 0.06,')]
for a, b in rep:
    n = t.count(a)
    if not n: sys.exit("not found: " + a)
    t = t.replace(a, b)
open(P, "w").write(t)
print("patched")
