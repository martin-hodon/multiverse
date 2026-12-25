# rC.py NAME... : renders fork C's species (side, q, face close-up), one after another
import sys
from bigC_lib import *
CL = {"wildebeest": ("mammals", (1.0, 0.98), 0.9, 40), "muskox": ("mammals", (0.95, 0.75), 1.0, 40), "pronghorn": ("mammals", (0.72, 1.0), 0.55, 40),
      "pony": ("mammals", (1.2, 1.45), 0.9, 45)}
for n in sys.argv[1:]:
    dd, at, dist, ang = CL[n]
    shot(f"creatures/{dd}/{n}", n, views=("side", "q"), close=[("face", at, dist, ang), ("rear", (at[0] - 1.0, at[1] * .8), 2.6, 150)])
