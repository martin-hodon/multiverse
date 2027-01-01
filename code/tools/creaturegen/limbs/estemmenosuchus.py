#!/usr/bin/env python3
"""estemmenosuchus.py -- ITS HORNS (2026-12-31), over what rework/icemam/estemmenosuchus.py left: a reindeer's antlers, tall, thin and
tined. The skull's (E. mirabilis) are bosses of bone: a stout pair over the eyes no higher than the brow is deep, up and out,
ending in two blunt lobes; a thick knob out from each cheek; a low pair on the snout. Skin-covered and rounded, they are shapes of
the body's own surface, grown out of the head, not pointed horns stuck into it. Safe to run again."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(HERE, ".."))
from creaturefold import read, write, CREATURES   # noqa: E402

F = os.path.join(CREATURES, "dinosaurs", "estemmenosuchus.json"); d = read(F); S = d["sculpt"]["shape"]
S[:] = [s for s in S if not s["id"].startswith("horn")]
def boss(i, pts, k): return {"id": i, "type": "tube", "bone": "head", "color": "@horn", "k": k, "kc": .02, "mirror": True, "pts": pts}
S += [boss("hornUp", [[1.16, .915, .08, .062], [1.153, .965, .112, .056], [1.145, 1.005, .138, .051]], .034),
      boss("hornUpFore", [[1.148, .995, .133, .045], [1.182, 1.035, .152, .039]], .016),
      boss("hornUpBack", [[1.143, 1.0, .138, .043], [1.108, 1.038, .168, .037]], .016),
      boss("hornCheek", [[1.12, .7, .11, .058], [1.112, .69, .185, .048], [1.102, .676, .232, .038]], .03)]
write(F, d); print("estemmenosuchus horns made")
