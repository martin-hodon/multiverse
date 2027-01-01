# shots.py [NAMES...] [--views side,q,head]: renders each species (dozen/cshot.py, one after another, flocked) into slib.OUT
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import render
ALL = ["wombat", "tasmanian-devil", "numbat", "quokka", "sugar-glider", "maned-wolf", "sea-otter", "pika"]
v = sys.argv[sys.argv.index("--views") + 1] if "--views" in sys.argv else "side,q,head"
names = [a for a in sys.argv[1:] if not a.startswith("--") and a != v] or ALL
for n in names: print("==", n); render(n, v)
