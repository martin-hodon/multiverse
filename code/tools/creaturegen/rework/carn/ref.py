# reference renders (wolf, fox) at the same cameras as the rework shots
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import *
for n, h in (("wolf", 0.26), ("fox", 0.15)):
    d = load("mammals/" + n); e = d["sculpt"]["eyes"]
    shot("creatures/mammals/" + n, "ref_" + n, "side,q,face,faceside", head=h, hc=[(e["from"][0] + e["at"][0]) / 2 + 0.15 * h, e["from"][1]])
print("REFDONE")
