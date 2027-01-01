# MUSKOX WALK UNDER THE CURTAIN (2026-12-19, motion review): assets/creatures/mammals/muskox.json is muskox.py's output
# post-processed (the curtain's hanging locks merged into one `brush`), so muskox.py does not reproduce it: this patches
# the JSON in place, once (it marks the file `_legsClear`). Walking, the lifted foreleg's lower part came out drawn flat
# along the ground: the curtain's body-weighted locks hang straight through the legs (fore at x .48, hind at x -.57,
# z .24) and held the legs' skin back as they swung; the side bib locks (bib20, bib21, bib30, bib31) hung just ahead
# of the forelegs. The locks beside a leg now ride that leg's upper bone (they swing a little with the step, as hair
# does), the four side bibs are out (muskox.py's bib loop now makes only the front two) and the steps are shorter --
# a musk ox walks short under its skirt: stride .14, lift .05 (the default for these legs: .21, .08). (Pushing the
# locks out clear of the legs was tried first: it left a boxy flared rim.)
import json, os, sys
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bigB_lib import dumps   # (the file's own layout: one shape a line)
P = "/home/martin/store/apps/multiverse/assets/creatures/mammals/muskox.json"
d = read(P)
if d.get("_legsClear"): sys.exit("already done")
n = len(d["sculpt"]["shape"])
d["sculpt"]["shape"] = [s for s in d["sculpt"]["shape"] if s["id"] not in ("bib20", "bib21", "bib30", "bib31")]
# the curtain's locks that hang beside a leg (top within .17 m of it in x) ride that leg's upper bone: a body-weighted
# lock through a leg held the leg's skin back as it swung
sh = d["sculpt"]["shape"]; i = next(k for k, q in enumerate(sh) if q["id"] == "hang")
hang = sh[i]; groups = {None: [], "legFLu": [], "legHLu": []}
for st in hang["strands"]:
    x = st[1][0]
    groups["legFLu" if abs(x - 0.48) < 0.17 else "legHLu" if abs(x + 0.57) < 0.17 else None].append(st)
new = [dict(hang, strands=groups[None])]
for b, tag in (("legFLu", "F"), ("legHLu", "H")):
    if groups[b]: new.append(dict(hang, id="hang" + tag, bone=b, strands=groups[b]))
sh[i:i + 1] = new
d["gaits"] = {"walk": {"stride": 0.14, "lift": 0.05}}
d["_legsClear"] = "muskox_legs.py (2026-12-19): side bib locks out, the walk's steps shortened"
open(P, "w").write(dumps(d))
print("bib locks out, strands", {k: len(v) for k, v in groups.items()})
