"""THE TREVI FOUNTAIN'S FRAME (trevi.py), 2026-12-25: x along the facade as one looks at it from the piazza, z out of it, both from its middle; OpenStreetMap's
outlines turned by the facade's 19.47 degrees. Heights over the piazza's paving, which lies 10 cm over the world's ground."""
import json, math, os, random
from collections import defaultdict
import numpy as np
import segovia_kit; segovia_kit.SHIFT = (0.0, 0.0)
from segovia_kit import Frame, Yard, along, inside, line_dist, poly_dist, seg_dist
from kit import ROOT, r4
from matsumoto_kit import M3
from meshkit import Mesh, Solid, thin

PI = math.pi; SITE = Frame(); G = .1
WALK, WATER, BED, RIM = -1.85, -1.5, -2.25, -1.3         # the lower walk, the basin's water, its floor, its rim
STEP, RUN = .15, .273
ORDER, CAP, ENT, WING, ATTIC, BAL = 5.0, 17.6, 20.5, 22.5, 24.9, 26.3      # foot of the giant order, top of its capitals, of its entablature, of the wings' attic, of the middle's, of the balustrade
PN, F2 = 6.3, 13.9                                        # the floors behind: piano nobile, second floor
RIMP = [(-16.77, 9.0), (-15.68, 9.0), (-15.66, 12.86), (-14.3, 12.96), (-14.26, 15.71), (-13.1, 17.92), (-12.28, 18.86), (-10.27, 20.23), (-7.88, 20.83), (9.69, 20.72), (12.78, 20.02), (14.59, 18.79), (15.93, 17.08), (16.53, 15.29), (16.49, 12.54), (17.83, 12.6), (17.81, 7.66)]


def raw(m, n=3): V, T = m; return {"type": "mesh", "verts": [round(float(c), n) for v in V for c in v], "faces": [int(i) for t in T for i in t]}


def m3(m): o = M3(); o.V = [tuple(map(float, v)) for v in m[0]]; o.F = [tuple(int(i) for i in t) for t in m[1]]; return o


def fitted(name, src, make, n):
    """the same, brought down to about n triangles where they matter least"""
    from trevi_clay import kept
    return kept("fitted " + name, src + str(n), lambda: thin(*kept(name, src, make), n))
