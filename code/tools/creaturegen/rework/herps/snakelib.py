# snakelib.py (2026-11-21) -- THE SNAKES of rework/herps: one builder for anaconda, python, boa, cobra, grass snake,
# viper (adder), rattlesnake and slow worm (snakes.py holds the table, one entry a species). Built new from the snake's
# rig (sc/others/gen/snake.py: body -> head -> tongue, body -> seg1..seg7, each segment swinging on the gait a beat behind
# the one before -- the slither the game plays is kept as it was), but every length is the species' own, in metres:
#   * the TRUNK one `sweep` (docs/engines.md "Sweeps") along body, seg1..seg7 laid on the rest pose's S, its radius from the
#     species' girth profile (a neck, the trunk, the vent, the tail -- short and abrupt in a viper, long and whip-thin in a
#     colubrid, blunt in a slow worm), its section a little wider than deep, the belly resting on the ground;
#   * the HEAD one of the families' (colubrid, elapid, viper, pit viper, boid, anguid lizard), written in head lengths;
#   * the MARKINGS `dabs` shapes (herps/dabs.py: one shape a run of marks, the engine lays each on the skin -- sculpt.js
#     layDabs): spots at (s along the body from the snout, phi round it from the spine), rings right round, strokes along
#     the skin, the head's marks by rays of their own;
#   * a COBRA's front raised (rear=...): a `hood` bone stood upright on the body's front (the head on it, level again),
#     the neck one sweep up it, the hood spread either side.
# The script writes each species twice: the body bare (the head's own probes), then whole with the marks.
import sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "herps"))
from hlib import *
from dabs import Dabs
MYDIR = os.path.dirname(os.path.abspath(__file__))          # (rept's vectors, dump, fd; rays_hits, normals)
VIEWS = os.path.join("/home/martin/store/apps/multiverse/temp/views", os.path.basename(MYDIR)); os.makedirs(VIEWS, exist_ok=True)   # (each one's framing, for hshot.py)

D2R = math.pi / 180

def chaikin(P, n=3):
    for _ in range(n):
        Q = [P[0]]
        for a, b in zip(P, P[1:]):
            Q += [lerp(a, b, .25), lerp(a, b, .75)]
        Q.append(P[-1]); P = Q
    return P

def resample(P, ds):
    """a polyline at even spacing ds (its ends kept): [(point, arc)]"""
    cum = [0.0]
    for a, b in zip(P, P[1:]): cum.append(cum[-1] + ln(sub(b, a)))
    L = cum[-1]; n = max(2, int(round(L / ds))); out = []; j = 0
    for i in range(n + 1):
        s = L * i / n
        while j < len(P) - 2 and cum[j + 1] < s: j += 1
        t = (s - cum[j]) / ((cum[j + 1] - cum[j]) or 1)
        out.append((lerp(P[j], P[j + 1], min(1, max(0, t))), s))
    return out

class Snake:
    def __init__(self, sp):
        self.sp = sp; self.name = sp["name"]; self.path = "others/" + sp["name"]
        self.L, self.R, self.HL = sp["L"], sp["R"], sp["HL"]
        self.asp = sp.get("asp", .88)
        self.SH = Shapes()
        self.build_chain()
        self.D = Dabs(axis=self.dab_axis(), aspect=self.asp, reach=self.R * 3 + self.HL)

    # ---- the rest pose: joints, the centreline from the snout to the tail's tip, its frames ------------------------
    def r_at(self, s):
        return self.R * interp(self.sp["prof"], s / self.L)

    def build_chain(self):
        sp, L, R, HL = self.sp, self.L, self.R, self.HL
        Lb = sp.get("Lb", .15) * L
        rear = sp.get("rear")
        W = sp.get("segw", [1, 1, 1, 1, .9, .75, .65])
        Y = R * self.asp * .97
        self.Y = Y
        Pb = [.28 * L, Y, 0]
        # the trunk behind the body joint: seven segments on headings (degrees; + toward +z)
        lead = (Lb if not rear else rear["Lr"] * L) + HL
        rest = L - lead
        segl = [rest * w / sum(W) for w in W]
        hd = sp["headings"]
        J = [Pb]; at = Pb
        for l, h in zip(segl, hd):
            at = [at[0] - l * math.cos(h * D2R), Y, at[2] + l * math.sin(h * D2R)]; J.append(at)
        self.segl, self.J, self.Pb = segl, J, Pb
        self.rot = [hd[0]] + [hd[i] - hd[i - 1] for i in range(1, len(hd))]
        # the front: straight ahead to the head joint, or (a cobra) up a raised neck
        if not rear:
            H = [Pb[0] + Lb, Y, 0]
            front = [H, Pb]
        else:
            # ground d0 ahead, a bend up of radius r1, the neck straight up, a bend forward of radius r2 to the head joint
            r1, r2, h = rear["r1"] * L, rear["r2"] * L, rear["h"] * L
            v = h - Y - r1 - r2
            d0 = rear["Lr"] * L - r1 * math.pi / 2 - v - r2 * math.pi / 2
            assert v > 0 and d0 > 0, (v, d0)
            pts = [Pb, [Pb[0] + d0, Y, 0]]
            for i in range(1, 9):
                a = math.pi / 2 * i / 8; pts.append([Pb[0] + d0 + r1 * math.sin(a), Y + r1 * (1 - math.cos(a)), 0])
            hood0 = pts[-1]
            pts.append([hood0[0], hood0[1] + v, 0])
            top = pts[-1]
            for i in range(1, 9):
                a = math.pi / 2 * i / 8; pts.append([top[0] + r2 * (1 - math.cos(a)), top[1] + r2 * math.sin(a), 0])
            H = pts[-1]
            self.hood0 = hood0
            front = list(reversed(pts))
        self.H = H
        # the pieces of the joint polygon, each with its bone (a point's bone: its nearest piece)
        if not rear: self.pieces = [(H, Pb, "body")]
        else:
            fr = list(reversed(front))   # (Pb .. H)
            k = fr.index(self.hood0)
            self.pieces = [(a, b, "body") for a, b in zip(fr[:k], fr[1:k + 1])] + [(a, b, "hood") for a, b in zip(fr[k:], fr[k + 1:])]
        self.pieces += [(J[i], J[i + 1], f"seg{i + 1}") for i in range(len(J) - 1)]
        # the centreline polyline, snout first; Chaikin-rounded through the trunk's joints
        trunk = chaikin([Pb] + J[1:], 3)
        if not rear:
            poly = [add(H, [HL, 0, 0])] + chaikin([H, Pb] + J[1:], 3)
        else:
            poly = [add(H, [HL, 0, 0])] + front + trunk[1:]
        self.ds = L / 500
        smp = resample(poly, self.ds)
        self.Ltrue = smp[-1][1]
        hy = sp.get("headY", .17) * HL
        self.C = []
        for p, s in smp:
            c = {"p": p, "s": s, "r": self.r_at(s)}
            c["bone"] = "head" if s < HL * .999 else self.bone_of(p)
            raised = rear and p[1] > Y + 1e-5
            if not raised:
                lo = c["r"] * self.asp * .97
                t = 0 if s < HL * .6 else 1 if s > HL * 1.8 else (s - HL * .6) / (HL * 1.2)
                t = t * t * (3 - 2 * t)
                y = (hy if not rear else p[1]) * (1 - t) + lo * t if s < HL * 1.8 else lo
                if rear and s < HL * 1.8: y = p[1]
                c["p"] = [p[0], y, p[2]]
            self.C.append(c)
        if not rear: self.H = [H[0], hy, 0]
        # frames: T toward the head, U carried from the tail's end without twisting, S its left
        n = len(self.C)
        for i, c in enumerate(self.C):
            a = self.C[max(0, i - 1)]["p"]; b = self.C[min(n - 1, i + 1)]["p"]
            c["T"] = nrm(sub(a, b))
        U = [0, 1, 0]
        for c in reversed(self.C):
            U = nrm(sub(U, mul(c["T"], dot(U, c["T"])))); c["U"] = U; c["S"] = crs(c["T"], U)

    def s_of(self, p):
        best = None
        for c in self.C:
            d = ln(sub(c["p"], p))
            if best is None or d < best[0]: best = (d, c["s"])
        return best[1]

    def bone_of(self, p):
        best = None
        for a, b, bone in self.pieces:
            ab = sub(b, a); t = max(0, min(1, dot(sub(p, a), ab) / (dot(ab, ab) or 1e-12)))
            d = ln(sub(p, add(a, ab, t)))
            if best is None or d < best[0] - 1e-9: best = (d, bone)
        return best[1]

    def at(self, s):
        """the centreline at s (metres from the snout): its point, frame, radius, bone"""
        i = max(0, min(len(self.C) - 1, int(round(s / self.ds))))
        return self.C[i]

    def N(self, s, phi):
        c = self.at(s); a = phi * D2R
        return nrm(add(mul(c["U"], math.cos(a) * self.asp), c["S"], math.sin(a)))

    # ---- the rig ---------------------------------------------------------------------------------------------------
    def parts(self):
        sp, L, R, HL, Y = self.sp, self.L, self.R, self.HL, self.Y
        rear = sp.get("rear"); Pb, H = self.Pb, self.H
        hs = sp.get("headSway", 12)
        P = [{"id": "body", "parent": None, "shape": "tube", "size": tube([0, 0, 0], [max(.05 * L, H[0] - Pb[0]) if not rear else .1 * L, 0, 0], R, R * .8), "pos": Pb, "color": "@body"}]
        if not rear:
            P.append({"id": "head", "parent": "body", "shape": "sphere", "size": {"r": HL * .25}, "scale": [1.6, .7, 1.1], "pos": sub(H, Pb), "color": "@body",
                      "anim": {"axis": "y", "deg": hs, "speed": .8, "phase": 0}})
        else:
            hp = sub(self.hood0, Pb); up = sub(H, self.hood0)
            P.append({"id": "hood", "parent": "body", "shape": "tube", "size": tube([0, 0, 0], [up[1], 0, 0], R * .7, R * .7), "pos": hp, "rot": [0, 0, 90], "color": "@body",
                      "anim": {"axis": "y", "deg": rear.get("sway", 5), "speed": .45, "phase": .7}})
            # (in the hood's frame x is up, y is back: the head's joint up the neck and forward of it, turned level again)
            P.append({"id": "head", "parent": "hood", "shape": "sphere", "size": {"r": HL * .25}, "scale": [1.6, .7, 1.1], "pos": [up[1], -up[0], 0], "rot": [0, 0, -90], "color": "@body",
                      "anim": {"axis": "y", "deg": hs, "speed": .6, "phase": 0}})
        tg = self.hp([.86, -.08, 0])
        P.append({"id": "tongue", "parent": "head", "shape": "cone", "size": {"r": HL * .025, "h": HL * .25}, "pos": sub(tg, H), "rot": [0, 0, -90], "color": "@tongue",
                  "anim": {"axis": "y", "deg": 15, "speed": 2.5, "phase": 0}})
        for i, (l, ro) in enumerate(zip(self.segl, self.rot)):
            P.append({"id": f"seg{i + 1}", "parent": "body" if i == 0 else f"seg{i}", "shape": "tube",
                      "size": {"a": [0, 0, 0], "c": [-l / 2, 0, 0], "b": [-l, 0, 0], "r1": R * .9, "r2": R * .85},
                      "pos": [0, 0, 0] if i == 0 else [-self.segl[i - 1], 0, 0], "rot": [0, ro, 0], "color": "@body",
                      "anim": {"axis": "y", "deg": sp.get("wave", 13), "speed": sp.get("speed", .8), "phase": round(1.4 + .9 * i, 3)}})
        return P

    # ---- the head's frame: lengths in head lengths, from the head joint, x ahead, y up, z left ----------------------
    def hp(self, v): return [self.H[0] + v[0] * self.HL, self.H[1] + v[1] * self.HL, self.H[2] + v[2] * self.HL]
    def hr(self, r): return [x * self.HL for x in r] if isinstance(r, list) else r * self.HL
    def HS(self, id, type="ell", c=None, r=None, pts=None, k=.05, kc=None, bone="head", **kw):
        q = dict(type=type, bone=bone, k=k * self.HL, **kw)
        if kc is not None: q["kc"] = kc * self.HL
        if c is not None: q["c"] = self.hp(c)
        if r is not None: q["r"] = self.hr(r)
        if pts is not None: q["pts"] = [self.hp(p[:3]) + [p[3] * self.HL] for p in pts]
        return self.SH.S(id, **q)

    # ---- the body's shapes ------------------------------------------------------------------------------------------
    def body(self):
        sp, R = self.sp, self.R
        scl = {"pat": sp.get("pat", "scales"), "frame": "body"}
        k = sp.get("k", .25) * R
        rear = sp.get("rear")
        s0 = self.HL * sp.get("neckIn", .55)
        tip = self.C[-1]["s"]
        step = max(R * .7, self.L / 70)
        def pts(sa, sb):
            n = max(3, int((sb - sa) / step)); out = []
            for i in range(n + 1):
                s = sa + (sb - sa) * i / n; c = self.at(s)
                out.append([*c["p"], c["r"]])
            return out
        sB = self.s_of(self.Pb)
        bones = ["body"] + [f"seg{i + 1}" for i in range(len(self.segl))]
        end = sp.get("end", "point")
        if not rear:
            tr = pts(s0, tip - sp.get("tipCut", 0))
            q = dict(type="sweep", bones=bones, pts=tr[::-1] if False else tr, k=k, color="@body", aspect=self.asp, **scl)
            # (the sweep's chain runs root first: body, seg1..; its points from the neck back to the tip)
            if end: q["end"] = end
            self.SH.S("trunk", **q)
        else:
            nk = pts(s0, sB + R * 1.5)[::-1]   # (the raised neck: from its foot up to the head)
            self.SH.S("neck", type="sweep", bones=["body", "hood"], pts=nk, k=k, color="@body", aspect=1.0, **scl)
            tr = pts(sB - R * .5, tip - sp.get("tipCut", 0))
            q = dict(type="sweep", bones=bones, pts=tr, k=k, color="@body", aspect=self.asp, **scl)
            if end: q["end"] = end
            self.SH.S("trunk", **q)
        return scl

    # ---- the markings: ONE `dabs` shape a run of them (herps/dabs.py; laid on the skin by the engine, sculpt.js layDabs):
    #  spots at (s along the centreline from the snout, phi round it from the spine), rings right round, strokes along the
    #  skin, and the head's marks by rays of their own (head lengths) -----------------------------------------------------
    def dab_axis(self):
        """the centreline the marks are measured on: every 5th point (the engine's spline through them), with its radius"""
        C = self.C; idx = list(range(0, len(C), 5))
        if idx[-1] != len(C) - 1: idx.append(len(C) - 1)
        return [[round(v, 5) for v in C[i]["p"]] + [round(C[i]["r"], 5)] for i in idx]

    def s_axis(self, s):
        """s as the engine measures it: along the written centreline (its points' own length), to the sample at() takes"""
        if not hasattr(self, "sC"):
            self.sC = [0.0]
            for a, b in zip(self.C, self.C[1:]): self.sC.append(self.sC[-1] + ln(sub(b["p"], a["p"])))
        return self.sC[max(0, min(len(self.C) - 1, int(round(s / self.ds))))]

    def spot(self, s, phi, la, lr, col, when=None, rot=0.0, kc=None, depth=None, id=None, box=False):
        c = self.at(s)
        self.D.spot(self.s_axis(s), phi, la, lr, col, rot=rot, when=when, kc=kc, depth=None if depth is None else depth / c["r"], box=box,
                    bone="head" if c["bone"] == "head" else None)

    def ring(self, s0, s1, col, when=None, kc=None, id=None):
        m, h = self.s_axis((s0 + s1) / 2), (s1 - s0) / 2
        self.D.ring(m - h, m + h, col, when=when, kc=kc)

    def stroke(self, pts, w, col, when=None, kc=None, id=None):
        """a band painted along the skin through (s, phi) points"""
        P = [(self.s_axis(s), phi) for s, phi in pts]
        if P == getattr(self, "_last_stroke", None): return   # (the belly's last few, all on the tail's last sample: the one is enough)
        self._last_stroke = P
        self.D.stroke(P, w, col, when=when, kc=kc)

    def hspot(self, o, d, la, lr, col, along=(1, 0, 0), when=None, kc=None, depth=None, id=None, bone="head"):
        """a mark on the head: a ray from o (head lengths) along d"""
        r = self.HL * .25
        self.D.ray(self.hp(o), nrm(d), la * self.HL, lr * self.HL, col, along=list(along), r=r, when=when,
                   kc=None if kc is None else kc * self.HL, depth=None if depth is None else depth * self.HL / r, bone=bone)

    def hstroke(self, rays, w, col, when=None, kc=None, id=None):
        """a band along the head's skin: rays [(o, d)] in head lengths"""
        self.D.rays([(self.hp(o), nrm(d)) for o, d in rays], w * self.HL, col, when=when, kc=None if kc is None else kc * self.HL, bone="head")

    def lay(self):
        return self.D.shapes()

    # ---- the whole file -----------------------------------------------------------------------------------------------
    def write(self, head_fn, pattern_fn, extra_fn=None):
        sp = self.sp
        self.body()
        head_fn(self)
        if extra_fn: extra_fn(self)
        eyes = sp["eyes"](self)
        tris = sp.get("tris", [9000, 2400])
        d = {"name": self.name, "_about": sp["about"], "kind": "parts", "flags": sp.get("flags", {"print": "none"}),
             "params": sp.get("params", {}), "colors": sp["colors"], "coats": sp["coats"], "variants": sp.get("variants"),
             "parts": self.parts(),
             "sculpt": {"keep": [], "paint": .3, "patScale": sp.get("patScale", 1) * .075 * self.R / .0215,
                        "mesh": {"cell": sp.get("cell", self.R / 5.5), "tris": tris, "focus": {"head": sp.get("focus", 3)}},
                        "shape": self.SH, "eyes": eyes}}
        if not d["params"]: del d["params"]
        dump(self.path + ".json", d)                      # (pass 1: bare, to be probed)
        pattern_fn(self)
        marks = self.lay()
        self.SH += marks
        dump(self.path + ".json", d)
        # (the views' framing for hshot.py: the box and the head)
        xs = [c["p"] for c in self.C]
        lo = [min(p[i] for p in xs) - self.R for i in range(3)]; hi = [max(p[i] for p in xs) + self.R for i in range(3)]
        hi[0] += self.HL * .3; lo[1] = 0
        if sp.get("rear"): hi[1] = self.H[1] + self.HL * .3
        json.dump({"box": [lo, hi], "head": self.hp([.45, 0, 0]), "headR": self.HL * .6}, open(os.path.join(VIEWS, self.name + ".json"), "w"))
        print(self.name, len(self.SH), "shapes,", len(marks), "paints; length", round(self.Ltrue, 3), "m")
        return d
