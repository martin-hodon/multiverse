# l4lib.py (2026-12-21, code/tools/creaturegen/rework/living4/): the fourth "living" group of NEW species (Indian rhino,
# clouded leopard, hermit crab, sea urchin, horseshoe crab, spectacled bear, common swift, capuchin; a butterfly batch).
# Everything is IMPORTED from living3 (l3lib, primlib, hornlib, coatlib) and the libs those build on; this file only
# points the renders at this group's folder and adds:
#   tris(path)            near/mid/far triangles (the scratchpad tri.mjs)
import sys, os, subprocess, math
HERE = os.path.dirname(os.path.abspath(__file__))
L3 = os.path.normpath(os.path.join(HERE, "..", "living3"))
sys.path.insert(0, L3)
import l3lib                       # noqa: E402
from l3lib import check, index, REPO, CG   # noqa: E402,F401
OUT = "/home/martin/store/apps/multiverse/temp/shots/living4/"

def shot(path, name, views="side,q,head", dress=None):
    l3lib.shot(path, name, views, dress=dress, out=OUT)

def face(path, name, hx, hy, h, views="", **kw):
    l3lib.face(path, name, hx, hy, h, views=views, out=OUT, **kw)

def tris(path):
    r = subprocess.run(["node", "--import", "../../reg.mjs", "check.mjs", path.removeprefix("creatures/")], capture_output=True, text=True, cwd=os.path.join(HERE, "..", "insects"))   # (its check counts them)
    print((r.stdout + r.stderr).strip()[-600:])

def finish(path, dirn, views=None, head=None):
    """index, check, triangles; with --shot the views (cshot) and, given head=(hx, hy, h), the face close-ups"""
    index(path, dirn); check(path); tris(path)
    if "--shot" in sys.argv:
        name = path.split("/")[-1]
        if "--views" in sys.argv: views = sys.argv[sys.argv.index("--views") + 1]
        if head: face(path, name, *head, views=views or "side,q")
        else: shot(path, name, views or "side,q,head")

# ---- a clouded leopard's (an ocelot's) CLOUDS as dabs (herps/dabs.py), on a trunk's straight axis ------------------------
def cloud_dabs(M, rng, x_lo, x_hi, R0, rows, gap=0.03, fill="@cloud", edge="@black", skip=None):
    """CLOUDS laid by a Dabs M (axis_fn: a straight trunk axis along x), mirrored side for side: rows of big irregular
    blotches -- rows: [(u, length, height, slant degrees)], u metres round the skin from the spine (R0 the girth radius
    turning u into phi). Along a row the clouds are laid end to end `gap` apart (the pale net between them); each a
    `fill` body of 3-4 overlapping ellipses along its slanted long axis and a broken `edge` of black blotches round it,
    the rear and lower edge the heaviest (a clouded leopard's). skip(x, u) -> True leaves a place bare. Returns the
    clouds' (x, u, length) list."""
    SP = math.degrees(1 / R0); out = []
    def mark(x, u, la, lr, rot, col): M.spot(x, u * SP, la, lr, col, rot=rot, mirror=True)
    for ri, (u0, L0, H0, sl) in enumerate(rows):
        x = x_hi - rng.uniform(0, L0 * 0.6) * (ri % 2)
        while x > x_lo:
            L = L0 * rng.uniform(0.75, 1.2); H = H0 * rng.uniform(0.8, 1.15); cx = x - L / 2
            u = u0 + rng.uniform(-0.012, 0.012)
            x -= L + gap * rng.uniform(0.8, 1.3)
            if skip and skip(cx, u): continue
            a = math.radians(sl + rng.uniform(-10, 10)); ca, sa = math.cos(a), math.sin(a)
            P = lambda s, t: (cx + s * ca - t * sa, u + s * sa + t * ca)     # (s along the cloud, t across it)
            out.append((cx, u, L))
            n = rng.choice((3, 4))
            for j in range(n):          # the body: overlapping ellipses along the long axis, uneven
                s = (j / (n - 1) - 0.5) * L * 0.6; px, pu = P(s, rng.uniform(-0.15, 0.15) * H)
                mark(px, pu, L / (n + 0.4) * rng.uniform(0.95, 1.2), H * rng.uniform(0.38, 0.5), -math.degrees(a), fill)
            m = rng.choice((7, 8, 9))
            for j in range(m):          # the edge: blotches round the rim, heaviest behind and below (s < 0, t < 0)
                th = 2 * math.pi * j / m + rng.uniform(-0.2, 0.2)
                if rng.random() < 0.18: continue            # (broken)
                s, t = 0.5 * L * math.cos(th), 0.5 * H * math.sin(th)
                w = 1.0 + 0.6 * max(0.0, -math.cos(th)) + 0.3 * max(0.0, -math.sin(th))
                px, pu = P(s, t); tang = math.degrees(math.atan2(H * math.cos(th), -L * math.sin(th)) + a)
                mark(px, pu, L * 0.16 * rng.uniform(0.8, 1.2), 0.011 * w * rng.uniform(0.8, 1.2), -tang, edge)
    return out
