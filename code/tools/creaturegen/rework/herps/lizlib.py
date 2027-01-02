# lizlib.py (2026-11-21) -- helpers for the lizards of rework/herps (skink.py, gecko.py, monitor.py, chameleon.py): the
# herps' own (herps/hlib.py: the wall lizard's rig, sweep tails, limbs, toes, claws, the probe) plus MARKS -- paints laid
# on the probed skin from rays: spots (an ellipse in the skin's tangent plane, or a box: a diamond), and STROKES (a band
# along the skin through ray hits: a stripe, a lip line).
import sys, os, math, json, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "herps"))
from hlib import *
from dabs import Dabs
MYDIR = os.path.dirname(os.path.abspath(__file__))
VIEWS = os.path.join("/home/martin/store/apps/multiverse/temp/views", os.path.basename(MYDIR)); os.makedirs(VIEWS, exist_ok=True)   # (each one's framing, for hshot.py)

class Marks:
    def __init__(self, sp, SH, axis=None):
        """axis (the body's axis, x -> [x, y, z]): the marks written as `dabs` shapes (herps/dabs.py), laid by the engine --
        rays from it square to x as rows; without it each mark is probed here and written as a paint of its own"""
        self.sp, self.SH, self.req = sp, SH, []
        self.D = Dabs(axis_fn=axis, depth=[.6, 0, .7 / 3]) if axis else None   # (this painter's depth: r 3 times the bigger half-size)
    def spot(self, id, o, d, la, lr, col, bone, along=(1, 0, 0), when=None, kc=None, depth=None, box=False, mirror=False, r=None):
        if self.D:
            assert depth is None, "a dabs mark's depth is the engine's"
            big, small = max(la, lr), min(la, lr); rr = r or 3 * big
            dep = min(1.2 * rr, max(.6 * small, big * big / (2 * rr) * 1.4)); rule = max(.6 * small, .7 / 3 * big)
            return self.D.ray(list(o), nrm(d), la, lr, col, along=list(along), when=when, mirror=mirror, kc=kc, box=box, bone=bone,
                              dep=None if abs(dep / rule - 1) < .02 else dep)
        self.req.append(dict(kind="spot", id=id, o=list(o), d=nrm(d), la=la, lr=lr, col=col, bone=bone, along=list(along), when=when, kc=kc,
                             depth=depth, box=box, mirror=mirror, r=r or 3 * max(la, lr)))
    def stroke(self, id, rays, w, col, bone, when=None, kc=None, mirror=False):
        """rays: [(o, d)] -- the band runs through where each leaves the skin"""
        if self.D: return self.D.rays([(list(o), nrm(d)) for o, d in rays], w, col, when=when, kc=kc, bone=bone, mirror=mirror)
        self.req.append(dict(kind="stroke", id=id, rays=[(list(o), nrm(d)) for o, d in rays], w=w, col=col, bone=bone, when=when, kc=kc, mirror=mirror))
    def lay(self, reach=.1):
        if self.D: self.D.reach = reach; return self.D.shapes()
        rays, idx = [], []
        for i, m in enumerate(self.req):
            if m["kind"] == "spot": rays.append([m["o"], add(m["o"], m["d"], reach)]); idx.append((i, None))
            else:
                for j, (o, d) in enumerate(m["rays"]): rays.append([o, add(o, d, reach)]); idx.append((i, j))
        hits = rays_hits(self.sp, self.SH, rays)
        okp = [h for h in hits if h]
        ns = normals(self.sp, self.SH, okp)
        got = {}; k = 0
        for key, h in zip(idx, hits):
            if h: got[key] = (h, ns[k]); k += 1
        out = []
        for i, m in enumerate(self.req):
            if m["kind"] == "spot":
                if (i, None) not in got: print("   (missed", m["id"], ")"); continue
                h, n = got[(i, None)]
                al = nrm(sub(m["along"], mul(n, dot(m["along"], n)))); ar = nrm(crs(n, al))
                big = max(m["la"], m["lr"]); r = m["r"]
                dep = m["depth"] if m["depth"] is not None else min(1.2 * r, max(.6 * min(m["la"], m["lr"]), big * big / (2 * r) * 1.4))
                q = {"id": m["id"], "type": "box" if m["box"] else "ell", "op": "paint", "bone": m["bone"], "c": h, "r": [m["la"], m["lr"], dep],
                     "axes": [al, ar, n], "kc": m["kc"] if m["kc"] is not None else .18 * min(m["la"], m["lr"]), "color": m["col"]}
            else:
                P = [got[(i, j)][0] for j in range(len(m["rays"])) if (i, j) in got]
                if len(P) < 2: print("   (missed", m["id"], ")"); continue
                q = {"id": m["id"], "type": "tube", "op": "paint", "bone": m["bone"], "pts": [p + [m["w"] / 2] for p in P],
                     "kc": m["kc"] if m["kc"] is not None else .2 * m["w"], "color": m["col"]}
            if m["mirror"]: q["mirror"] = True
            if m["when"]: q = {"when": m["when"], **q}
            out.append(q)
        return out

def views(name, lo, hi, head, headR):
    json.dump({"box": [lo, hi], "head": head, "headR": headR}, open(os.path.join(VIEWS, name + ".json"), "w"))
