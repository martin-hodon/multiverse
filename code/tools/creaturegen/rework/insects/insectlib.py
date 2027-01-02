# insectlib.py (2026-11-21): THE INSECT BODY PLAN, and the soft and the many-legged ones -- a shared generator for the
# small invertebrates in assets/creatures/others (ladybird, beetles, bugs, ants, mites, the worms, slugs and snails ...)
# and, later, for the winged insects (butterflies, bees and wasps, flies).
#
# WHAT IT WRITES: a `"kind": "parts"` creature, as the spider and the scorpion are (sc/others/gen): a rig of parts that
# are its BONES (body, head, abdomen, the legs' hip -> femur -> tibia, the antennae, mandibles, wings, a chain of segments)
# and a sculpt overlay (bodyspec.js; docs/engines.md "the sculpt overlay") that says what is drawn on them: field shapes
# (ell, sphere, tube, sweep: blended into one skinned surface) for the bulk -- head capsule, compound eyes, pronotum,
# elytra, abdomen, a worm's body -- and SHARP parts (horn, fin: explicit meshes, never blended) for everything thin or
# pointed: the legs, antennae, mandibles, palps, claws, spines, cerci, hairs and the wings. A leg or an antenna of an
# insect is a fraction of a millimetre thick: the field's grid would draw it as beads, a horn draws it exactly.
#
# UNITS. Everything is authored in BODY LENGTHS (`u`): a species is written as if it were 1 long (head front to tail tip,
# x forward, y up from the ground, z to the LEFT -- the left side is written, `mirror` makes the right), and Bug(L=...)
# multiplies every length by L metres when it writes the file. A ladybird is L .007, a stag beetle .05, an earthworm .15.
# Keep any FIELD detail above ~.4 mm across (sculpt.js takes the surface's normal over +-.2 mm): smaller ones are horns.
#
# THE API (from bugs.py: `from insectlib import *`):
#   b = Bug(name, L, colors, about, coats=[...], variants={...}, params={...}, cell=1/150, tris=(6000, 1800))
#     colors: {"body": "#..", ...} -- every shape colour is "@key" into it, so a coat recolours by key
#   b.trunk(body=[x, y], head=[x, y], abdomen=[x, y] | None, r=.12)   the rig's spine: bones body (the thorax: root),
#       head (on body, idle yaw), abdomen (on body, breathing): their JOINTS -- where each turns -- at those (x, y)
#   b.S(id, type, **shape)       any sculpt shape in units (c, r, pts, a, b, root, edge ... scaled on save), bone default
#       "body"; mirror=True for a left one copied to the right (its bone's twin: antL -> antR, femur1L -> femur1R)
#   b.ell(id, c, r, color, rot=None, **kw) / b.sphere(...) / b.tube(id, pts, color) / b.horn(id, pts, color, **kw)
#   b.sweep(id, pts, color, bones=None, **kw)   one smooth tube: pts [[x, y, z, halfwidth, aspect(height/width)]]
#   HEAD:   b.eye(c, r, color="@eye")            a compound eye (field ell, glossy), mirrored; b.ocelli(pts, r)
#           b.antenna(kind, pts, r, color, n=11, club=3, cr=None, leaves=0, leaf=None, tip=None, wave=8)
#               kind: "thread" (filiform), "beads" (moniliform), "club" (clavate / capitate: the last `club` segments
#               swell to `cr`), "elbow" (geniculate: pts[0] -> pts[1] the long scape, then the funicle -- with `club`),
#               "fan" (lamellate: a stalk then `leaves` flat plates fanned -- a chafer's), "comb" (pectinate: a tooth
#               off every segment past the third), "plume" (plumose: whorls of fine hairs -- a male mosquito's),
#               "bristle" (setaceous: a short thick base and a fine bristle -- a dragonfly's, a cicada's). pts: the
#               left antenna's centreline (absolute units) from its socket on the head out; it rides bone antL (a
#               slow wave, `wave` degrees), mirrored.
#           b.mandible(pts, r, color, teeth=[(t, len, r)], up=..., flat=.5, bone="head")   a jaw (horn), mirrored
#           b.palp(pts, r, color)  a mouthpart feeler (horn, beaded), mirrored;  b.rostrum(pts, r, color)  a bug's beak
#   THORAX AND ABDOMEN:  b.elytra(prof, color, suture=, striae=, flat=, smooth=.55)   the wing cases: a HULL OF
#           ELLIPSOIDS, one per station, prof [(x, y_axis, halfwidth, halfheight(, x-reach))] front to back, blended by
#           k = smooth x the station gap (a sweep would round its front cap over the pronotum); hull(x0, x1, W, H, y,
#           shoulder=, peak=, tip=, ...) makes the stations from an outline; one station alone = one dome ellipsoid
#           (the ladybird's). `suture` a dark line down the middle, `striae` (n, colour, r, reach): n paint lines a side;
#           `flat` (y): the belly carved flat at that height. on_sweep("elytra", x, ang) finds points on it for marks.
#           b.segments(prof, color, n, ring=colour)   an exposed abdomen as overlapping tergites (each a flat ell)
#   LEGS:   leg_spec(hip, yaw, lf, lt, lta, rf, rt, rta, rise=25, yaw2=0, yaw3=0, ground=None, **extra) -> a spec from
#           the hip, a heading (degrees, + forward) and segment lengths: femur rising `rise` to the knee, tibia down to the
#           ground, tarsus along it (beetles.six() makes three at once, bugs.eight() four)
#           b.legs([spec0, spec1, spec2(, spec3)], speed=1.6, swing=14, lift=12)  six (or eight) jointed legs with the
#           spider's gait: each a hip bone (it swings, about y) -> femur (it lifts, about x, on the forward stroke)
#           -> tibia; tripods (L0 R1 L2 against R0 L1 R2) -- or, eight legs, L0 L2 R1 R3 against the rest. A spec (left
#           leg, absolute units): hip, knee, ankle, foot (the tarsus' tip on the ground), rf, rt, rta (femur, tibia,
#           tarsus radii), and optional col (a colour or (femur, tibia, tarsus)), tarsi (segments, 5), spines (n),
#           flat (tibia+tarsus flattened: a paddle; aspect), fringe (hairs on a paddle), coxa (its radius), claws
#           b.leg(i, spec, parent, phase, sides=6)  one pair, for the many-legged plan
#   GATES:  any shape's ["when"] = "param" draws it only while that param is true (no negation: use two params, as the
#           stag beetle's male/female or the tick's unfed/fed do); coats and variants set params
#   WINGS:  b.wing(id, root, outline, color, bone=None, flap=None, thick=, rim=, inner=)   a membranous wing or a
#           tegmen: a FIN sheet. root [[x, y, z], [x, y, z]] buried in the thorax; outline: the free rim from root[0]
#           round to root[1] (absolute units, the left one), mirrored. bone: a wing bone of its own made on the
#           thorax (b.wingbone(id, at, flap=(deg, speed, phase))), so a winged modeller can beat it.
#           b.spread(outline_pts, about, deg) / b.fold(...) turn an outline (helpers)
#   APPENDAGES: b.cerci(pts, r, color) (mirrored horns); b.horn(...) for a rhinoceros beetle's horn, a stag's antler
#   MARKINGS (paint: colour only, laid on whatever surface is there): b.spot(at, r, color, mirror=), b.line(pts, r,
#           color), b.on_sweep(id, x, ang) / b.on_ell(c, r, dir) -- a point ON a shape (ang 0 the top, 90 the left
#           side), for placing spots, stripes and bands; b.band(id, x0, x1, color) rings a sweep
#   SOFT BODY (worms, larvae, slugs, snails, leeches, caterpillars):
#           b.chain(path, n, wave=(axis, deg, speed, lag))   bones body, seg1..seg{n-1} along the path (units, head
#               first), each swinging `deg` a beat `lag` (radians) behind the one before: a wave running back
#           b.soft(id, prof, color, bands=..., end=...)  the body: one sweep along the chain, prof [(t, r, aspect)]
#               (t 0 at the head, 1 at the tail end) -- b.chain_pt(t, ang, lift) a point on it
#   MANY LEGS (the centipede): b.chain(...) then b.leg(i, spec, parent=seg) per segment, phase stepping down the body
#   OUT:    b.save()  -> assets/creatures/others/<name>.json (and views/<name>.json: the box and the head, for mshot.py)
#           b.probe(rays) -> surface hits (units) of the shapes so far, by node (probe.mjs)
import json, math, os, subprocess, copy

REPO = "/home/martin/store/apps/multiverse/"
HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.environ.get("INSECT_TMP", "/home/martin/store/apps/multiverse/temp/shots/rework/insects/tmp")
PI = math.pi

def add(a, b, t=1.0): return [a[i] + b[i] * t for i in range(3)]
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def mul(a, t): return [x * t for x in a]
def lerp(a, b, t): return [a[i] + (b[i] - a[i]) * t for i in range(3)]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def norm(a): return math.sqrt(dot(a, a))
def nrm(a):
    l = norm(a) or 1.0
    return [x / l for x in a]
def mz(p): return [p[0], p[1], -p[2]] + list(p[3:])
def rot_y(v, deg):   # about the vertical axis (positive: +x toward -z ... as three.js: x' = x cos + z sin)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c]
def rot_axis(v, axis, deg):   # Rodrigues
    k = nrm(axis); c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    kv = cross(k, v); kd = dot(k, v)
    return [v[i] * c + kv[i] * s + k[i] * kd * (1 - c) for i in range(3)]

def polyline(pts, n):
    """n+1 points evenly by arc length along the polyline pts"""
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + norm(sub(b, a)))
    out = []
    for j in range(n + 1):
        s = L[-1] * j / n; i = 0
        while i + 2 < len(L) and L[i + 1] < s: i += 1
        t = (s - L[i]) / ((L[i + 1] - L[i]) or 1)
        out.append(lerp(pts[i], pts[i + 1], t))
    return out

def dedup(pts, eps=1e-6):
    out = []
    for p in pts:
        if out and norm(sub(p[:3], out[-1][:3])) < eps: continue
        out.append(p)
    return out

# ---------------------------------------------------------------------------------------------------------------------
LEN_KEYS = {"c", "a", "b", "ra", "rb", "k", "kc", "thick", "rim", "innerRim", "bandEdge", "round"}
def _scale_shape(s, L):
    o = {}
    for k, v in s.items():
        if k in ("pts",): o[k] = [[x * L if i < 4 else x for i, x in enumerate(p)] for p in v]
        elif k == "root": o[k] = [[x * L for x in p[:3]] for p in v]
        elif k == "edge": o[k] = [[x * L if i < 3 else x for i, x in enumerate(p)] for p in v]
        elif k == "r": o[k] = [x * L for x in v] if isinstance(v, (list, tuple)) else v * L
        elif k == "fair": o[k] = v * L if isinstance(v, (int, float)) else {kk: (vv * L if kk in ("r", "reach") else vv) for kk, vv in v.items()}
        elif k in LEN_KEYS and isinstance(v, (int, float)) and not isinstance(v, bool): o[k] = v * L
        elif k in LEN_KEYS and isinstance(v, (list, tuple)): o[k] = [x * L for x in v]
        else: o[k] = v
    return o
def _scale_part(p, L):
    o = copy.deepcopy(p)
    o["pos"] = [x * L for x in p["pos"]]
    if "pivot" in o: o["pivot"] = [x * L for x in o["pivot"]]
    sz = o.get("size", {})
    for k, v in list(sz.items()):
        sz[k] = [x * L for x in v] if isinstance(v, list) else v * L
    return o
def rnd(v, nd=7):
    if isinstance(v, float): return round(v, nd) if abs(v) > 1e-12 else 0.0
    if isinstance(v, list): return [rnd(x, nd) for x in v]
    if isinstance(v, dict): return {k: rnd(x, nd) for k, x in v.items()}
    return v

# (2026-11-22) runs of like hairs written as ONE `brush` bundle each (bodyspec.js brushStrands: made back into the
# same horns, ids and keys -- sharp/runs2brush.py; a butterfly's pattern panels, fins, too): the shapes whose ids match
# this, in runs of 10 or more
BUNDLE = r"^(antM?Hair\d+_\d+|thFuzz\d+|gaFuzz\d+|(fore|hind)P\d+)$"
def dump(path, d):
    """one shape / part per line (as the spider's)"""
    if BUNDLE and isinstance(d.get("sculpt"), dict) and d["sculpt"].get("shape"):
        import sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sharp"))
        import runs2brush
        d = {**d, "sculpt": {**d["sculpt"], "shape": runs2brush.convert(d["sculpt"]["shape"], 10, BUNDLE)[0]}}
    def line(x): return json.dumps(rnd(x), separators=(", ", ": "), ensure_ascii=False)
    out = ["{"]; keys = list(d.keys())
    for i, k in enumerate(keys):
        v = d[k]; comma = "," if i < len(keys) - 1 else ""
        if k == "parts":
            out.append('  "parts": [\n' + ",\n".join("    " + line(p) for p in v) + f"\n  ]{comma}")
        elif k == "sculpt":
            sk = list(v.keys()); inner = []
            for j, kk in enumerate(sk):
                vv = v[kk]; c2 = "," if j < len(sk) - 1 else ""
                if kk == "shape": inner.append('    "shape": [\n' + ",\n".join("      " + line(p) for p in vv) + f"\n    ]{c2}")
                else: inner.append(f'    "{kk}": {line(vv)}{c2}')
            out.append('  "sculpt": {\n' + "\n".join(inner) + f"\n  }}{comma}")
        elif k in ("coats",):
            out.append(f'  "{k}": [\n' + ",\n".join("    " + line(c) for c in v) + f"\n  ]{comma}")
        else:
            out.append(f'  "{k}": {line(v)}{comma}')
    out.append("}")
    with open(path, "w") as f: f.write("\n".join(out) + "\n")

def twin(bone):
    if bone.endswith("L"): return bone[:-1] + "R"
    return bone


# ---- body plan helpers (pure geometry: return points and specs) -------------------------------------------------------
def leg_spec(hip, yaw, lf, lt, lta, rf, rt, rta, rise=25, yaw2=0, yaw3=0, ground=None, **kw):
    """a left leg's spec from its hip and its segment lengths: yaw (degrees from straight out sideways toward the
    front: + forward, - back) the femur's heading, rising `rise` degrees to the knee; the tibia on down to just above the
    ground (`ground`: the ankle's height, default the tarsus' radius x 2), heading yaw + yaw2; the tarsus along the ground,
    heading yaw + yaw2 + yaw3, its claw on it"""
    def d(a): return [math.sin(math.radians(a)), 0, math.cos(math.radians(a))]
    e = math.radians(rise)
    K = add(add(hip, d(yaw), lf * math.cos(e)), [0, 1, 0], lf * math.sin(e))
    ga = ground if ground is not None else rta * 2.0
    drop = K[1] - ga
    hz = math.sqrt(max(lt * lt - drop * drop, (lt * .15) ** 2)) if drop < lt else lt * .15
    A = add([K[0], ga if drop < lt else K[1] - lt, K[2]], d(yaw + yaw2), hz)
    hz3 = math.sqrt(max(lta * lta - ga * ga, (lta * .5) ** 2))
    F = add([A[0], rta * .3, A[2]], d(yaw + yaw2 + yaw3), hz3)
    sp = dict(hip=hip, knee=K, ankle=A, foot=F, rf=rf, rt=rt, rta=rta); sp.update(kw)
    return sp

def hull(x0, x1, W, H, y, shoulder=.85, peak=.4, tip=.25, n=6, hpeak=None, hshoulder=.8, htip=.35, ydrop=0.0):
    """stations for elytra() (or any hull of ellipsoids): from the front x0 back to the tip x1, half-width W at `peak`
    (a share of the length), `shoulder` of it at the front, `tip` near the end; half-height H likewise (hpeak,
    hshoulder, htip); the axis at y, falling by ydrop to the tip. The ends' ellipsoids reach x0 and x1."""
    hpeak = peak if hpeak is None else hpeak
    def prof(t, a0, pk, a1):
        if t <= pk: u = t / pk; return a0 + (1 - a0) * math.sin(u * math.pi / 2)
        u = (t - pk) / (1 - pk); return 1 - (1 - a1) * u ** 1.8
    gap = (x0 - x1) / n
    out = []
    for i in range(n + 1):
        t = i / n
        x = x0 - gap * (i + (.55 if i == 0 else 0) - (.55 if i == n else 0))
        tt = min(1, max(0, (x0 - x) / (x0 - x1)))
        w = W * prof(tt, shoulder, peak, tip); h = H * prof(tt, hshoulder, hpeak, htip)
        st = [x, y - ydrop * tt, w, h]
        if i in (0, n): st.append(gap * .6)
        out.append(st)
    return out

# ---------------------------------------------------------------------------------------------------------------------
class Bug:
    def __init__(self, name, L, colors, about, coats=None, variants=None, params=None, cell=1 / 150, tris=(6000, 1800), legLen=None, dir="others"):
        self.name, self.L, self.colors, self.about = name, L, dict(colors), about
        self.coats = coats or [{"name": name}]
        self.variants, self.params = variants, params
        self.cell, self.tris, self.legLen, self.dir = cell, tris, legLen, dir
        self.parts, self.shapes, self.at = [], [], {}
        self.sweeps = {}
        self.head_at, self.head_r = None, None
        self.flags = {"print": "none"}

    # ---- the rig --------------------------------------------------------------------------------------------------
    def bone(self, id, parent, at, shape=None, anim=None, color="@body", **kw):
        p = {"id": id, "parent": parent}
        if shape is None: p.update({"shape": "sphere", "size": {"r": .01}, "bone": True})
        else: p.update(shape)
        p["pos"] = list(at) if parent is None else sub(at, self.at[parent])
        p["color"] = color
        if anim: p["anim"] = anim
        p.update(kw)
        self.parts.append(p); self.at[id] = list(at)
        return p
    @staticmethod
    def seg(a, b, r):
        return {"shape": "tube", "size": {"a": [0, 0, 0], "c": mul(sub(b, a), .5), "b": sub(b, a), "r1": r, "r2": r * .85}}
    def trunk(self, body, head, abdomen=None, r=.1, head_yaw=5, breathe=1.5, head_r=None):
        B = [body[0], body[1], 0]
        self.bone("body", None, B, {"shape": "capsule", "size": {"r": r, "len": r}, "geomRot": [0, 0, 90]})
        self.bone("head", "body", [head[0], head[1], 0], {"shape": "sphere", "size": {"r": head_r or r * .8}},
                  anim={"axis": "y", "deg": head_yaw, "speed": .3, "phase": 0} if head_yaw else None)
        if abdomen:
            self.bone("abdomen", "body", [abdomen[0], abdomen[1], 0], {"shape": "sphere", "size": {"r": r * 1.2}},
                      anim={"axis": "z", "deg": breathe, "speed": .5, "phase": 0} if breathe else None)

    def pair(self, idL, parent, atL, shape=None, animL=None, animR=None, color="@body"):
        """a left bone and its right twin (z mirrored; the parent's twin)"""
        self.bone(idL, parent, atL, shape, animL, color)
        shR = None
        if shape is not None:
            shR = copy.deepcopy(shape)
            if shR.get("shape") == "tube":
                for k in ("a", "b", "c"): shR["size"][k] = mz(shR["size"][k])
        self.bone(twin(idL), twin(parent), mz(atL), shR, animR, color)

    # ---- shapes ---------------------------------------------------------------------------------------------------
    def S(self, id, type, **kw):
        d = {"id": id, "type": type}; d.update({k_: (list(v) if isinstance(v, tuple) else v) for k_, v in kw.items()}); self.shapes.append(d); return d
    def ell(self, id, c, r, color, rot=None, k=.006, **kw):
        if rot: kw["rot"] = rot
        return self.S(id, "ell", c=c, r=r, k=k, color=color, **kw)
    def sphere(self, id, c, r, color, k=.004, **kw): return self.S(id, "sphere", c=c, r=r, k=k, color=color, **kw)
    def tube(self, id, pts, color, k=.004, **kw): return self.S(id, "tube", pts=pts, k=k, color=color, **kw)
    def horn(self, id, pts, color, sides=8, **kw):
        return self.S(id, "horn", pts=dedup(pts), color=color, sides=sides, **kw)
    def sweep(self, id, pts, color, bones=None, k=.006, **kw):
        q = self.S(id, "sweep", pts=pts, color=color, k=k, **kw)
        if bones: q["bones"] = bones
        self.sweeps[id] = pts
        return q

    # ---- surface points (analytic: the shapes as written, before the blends) ---------------------------------------
    @staticmethod
    def on_ell(c, r, d):
        d = nrm(d); t = 1 / math.sqrt(sum((d[i] / r[i]) ** 2 for i in range(3)))
        return add(c, d, t)
    def sweep_at(self, id, x):
        """the profile (y, halfwidth, aspect, z) of a straight sweep along x, at x"""
        P = sorted(self.sweeps[id], key=lambda p: p[0])
        if x <= P[0][0]: p = P[0]; return p[1], p[3], (p[4] if len(p) > 4 else 1), p[2]
        for a, b in zip(P, P[1:]):
            if a[0] <= x <= b[0]:
                t = (x - a[0]) / ((b[0] - a[0]) or 1)
                f = lambda i, dflt=1: (a[i] if len(a) > i else dflt) * (1 - t) + (b[i] if len(b) > i else dflt) * t
                return f(1), f(3), f(4), f(2)
        p = P[-1]; return p[1], p[3], (p[4] if len(p) > 4 else 1), p[2]
    def on_sweep(self, id, x, ang, out=0.0):
        """the point on a straight sweep at x, `ang` degrees round from the top toward the left side"""
        y, w, a, z = self.sweep_at(id, x)
        th = math.radians(ang)
        return [x, y + (w * a + out) * math.cos(th), z + (w + out) * math.sin(th)]

    # ---- the head ---------------------------------------------------------------------------------------------------
    def eye(self, c, r, color="@eye", wet=.55, bone="head", k=.002, **kw):
        if isinstance(r, (int, float)): r = [r, r, r]
        return self.ell("eye", c, r, color, k=k, kc=k * .3, wet=wet, bone=bone, mirror=True, **kw)
    def ocelli(self, pts, r, color="@eye"):
        for i, p in enumerate(pts):
            self.sphere(f"ocellus{i}", p, r, color, k=r * .3, kc=r * .1, wet=.8, bone="head", mirror=p[2] > 1e-6)

    def antenna(self, kind, pts, r, color, n=11, club=3, cr=None, leaves=0, leaf=None, tip=None, wave=8, speed=.6,
                cl=None, ids="ant", bone=None, sides=6, fan_axis=None, comb=None, hairs=None, scape=None, bead=0.0, every=1):
        """an antenna (left; mirrored) as horns on its own bone, socket at pts[0]"""
        base = pts[0]
        if bone is None:
            bone = ids + "L"
            if bone not in self.at:
                self.pair(bone, "head", base, None,
                          {"axis": "z", "deg": wave, "speed": speed, "phase": 0}, {"axis": "z", "deg": wave, "speed": speed, "phase": 1.3})
        cr = cr or r * 1.8
        if kind == "elbow":   # the scape alone, then the rest from its end
            sc = scape or r * 1.25
            self.horn(ids + "Scape", [add(pts[0], sub(pts[0], pts[1]), .08) + [sc * .9], pts[0] + [sc], lerp(pts[0], pts[1], .5) + [sc * 1.05],
                                     pts[1] + [sc * .95], add(pts[1], sub(pts[1], pts[0]), .06) + [sc * .5], add(pts[1], sub(pts[1], pts[0]), .08) + [0]],
                      color, bone=bone, mirror=True, sides=sides)
            pts = pts[1:]; n = n - 1
        C = polyline(pts, n * 2)   # (two samples a segment: its middle and its joint -- beads only when asked: each costs rings)
        if kind not in ("beads",) and not bead and kind != "comb" and kind != "plume":   # (smooth: fewer points, the same line)
            keep = sorted(set([0, 2 * n] + list(range(0, 2 * n, 4)) + ([j for j in range(2 * (n - club) - 1, 2 * n + 1)] if kind in ("club", "elbow") and club else [])))
            C = [C[j] for j in keep]; idx = keep
        else: idx = list(range(len(C)))
        out = []
        for jj, p in enumerate(C):
            j = idx[jj]; t = j / (2 * n)
            seg = min(n - 1, j // 2)
            if kind == "beads": rr = r * (1 - .3 * t) * (1.0 if j % 2 else .62)
            elif kind == "bristle": rr = (r if t < .15 else r * .35 * (1 - .6 * t))
            else: rr = r * (1 - .35 * t) * (1.0 if j % 2 or not bead else 1 - bead)
            if kind in ("club", "elbow") and club and seg >= n - club:
                f = (seg - (n - club) + 1) / club
                rr = (r + (cr - r) * min(1, .55 + .6 * f)) * (1.0 if j % 2 or not bead else 1 - bead * 2)
            out.append(p + [rr])
        if kind in ("club", "elbow") and club:   # (a blunt end: the last two points close together)
            d = nrm(sub(C[-1], C[-2]))
            out[-1] = C[-1] + [cr * .8]; out.append(add(C[-1], d, cr * .7) + [0])
        elif kind in ("thread", "beads", "comb", "plume", "bristle", "fan"):
            d = nrm(sub(C[-1], C[-2])); out.append(add(C[-1], d, out[-1][3] * .8) + [0])
        h = self.horn(ids, out, color, bone=bone, mirror=True, sides=sides)
        if tip: h["tip"] = tip; h["tipAt"] = .75
        if cl: h["tip"] = cl[0]; h["tipAt"] = cl[1]
        if kind == "fan":   # the lamellae: flat plates out of the stalk's end, fanned about fan_axis
            lf = leaf or {}
            ll, lw = lf.get("len", 4 * r), lf.get("w", 1.6 * r)
            spread, ax = lf.get("spread", 50), fan_axis or [0, 1, 0]
            d0 = nrm(sub(C[-1], C[-2])); end = C[-1]
            for i in range(leaves):
                a = -spread / 2 + spread * i / max(1, leaves - 1)
                d = rot_axis(d0, ax, a)
                up = nrm(cross(d, cross(ax, d))) if norm(cross(ax, d)) > 1e-6 else [0, 1, 0]
                q = self.horn(f"{ids}Leaf{i}", [add(end, d, -lw * .3) + [lw * .5], end + [lw * .9], add(end, d, ll * .5) + [lw], add(end, d, ll * .92) + [lw * .8], add(end, d, ll) + [0]],
                              lf.get("color", color), bone=bone, mirror=True, sides=8, aspect=lf.get("aspect", .3), up=nrm(ax))
        if kind == "comb":
            cb = comb or {}
            for j in range(3, n):
                p = C[2 * j + 1]; d = nrm(sub(C[2 * j + 2], C[2 * j]))
                side = nrm(cross(d, cb.get("normal", [0, 1, 0])))
                L = cb.get("len", 3 * r) * (1 - .4 * j / n)
                self.horn(f"{ids}Tooth{j}", [p + [r * .5], add(p, side, L * .5) + [r * .35], add(p, side, L) + [0]], color, bone=bone, mirror=True, sides=5)
        if kind == "plume" or hairs:
            hh = hairs or {}
            for j in range(1, n, hh.get("every", 1)):
                p = C[2 * j]; d = nrm(sub(C[2 * j + 1], C[2 * j - 1]))
                for a in range(hh.get("whorl", 4)):
                    side = rot_axis(nrm(cross(d, [0, 1, 0])), d, a * 360 / hh.get("whorl", 4) + j * 25)
                    L = hh.get("len", 4 * r) * (1 - .5 * j / n)
                    self.horn(f"{ids}Hair{j}_{a}", [p + [r * .25], add(add(p, side, L), d, L * .4) + [0]], hh.get("color", color), bone=bone, mirror=True, sides=3)
        return out

    def mandible(self, pts, r, color, teeth=(), up=None, flat=.55, bone="head", id="mand", tip=None, aspect=.6, sides=8):
        """a jaw: a curved horn from inside the head to its point; teeth: (t along it, length, radius) on its inner side"""
        P = []
        for j, p in enumerate(pts):
            rr = p[3] if len(p) > 3 else r * (1 - .7 * (j / (len(pts) - 1)) ** 1.5)
            P.append(p[:3] + [rr])
        P[-1][3] = 0
        q = self.horn(id, P, color, bone=bone, mirror=True, up=up or [0, 1, 0], aspect=aspect, flat=flat, sides=sides)
        if tip: q["tip"] = tip; q["tipAt"] = .6
        C = polyline([p[:3] for p in P], 40)
        for i, (t, L, tr) in enumerate(teeth):
            j = int(t * 40); p = C[j]; d = nrm(sub(C[min(40, j + 1)], C[max(0, j - 1)]))
            inner = nrm(cross([0, 1, 0], d))      # (toward -z for a left jaw pointing forward: the inside)
            if inner[2] > 0: inner = mul(inner, -1)
            self.horn(f"{id}Tooth{i}", [p + [tr], add(p, inner, L * .5) + [tr * .6], add(add(p, inner, L), d, L * .2) + [0]], color, bone=bone, mirror=True, sides=6)
        return q

    def palp(self, pts, r, color, id="palp", bone="head", n=4):
        C = polyline(pts, n * 2)
        P = [C[0] + [r * .9], C[n] + [r], C[-1] + [r * .85]]
        d = nrm(sub(C[-1], C[-2])); P.append(add(C[-1], d, r * 1.5) + [0])
        return self.horn(id, P, color, bone=bone, mirror=True, sides=6)

    def rostrum(self, pts, r, color, id="rostrum", bone="head"):
        P = [p + [r * (1 - .4 * j / (len(pts) - 1))] for j, p in enumerate(pts)]
        P[-1][3] = 0
        return self.horn(id, P, color, bone=bone, sides=7)

    # ---- thorax and abdomen ---------------------------------------------------------------------------------------
    def elytra(self, prof, color, k=.01, suture="@suture", suture_r=.012, striae=None, flat=None, flat_color=None, bone="body",
               wet=.35, id="elytra", reach=1.25, smooth=.55, **kw):
        # ONE HULL OF ELLIPSOIDS, one at each station (x, y, halfwidth, halfheight), each reaching to its neighbours,
        # blended smooth (k): a sweep would round its front by its whole radius and swallow the pronotum; the stations'
        # union keeps the shoulders square. on_sweep() reads the stations (interpolated) for marks laid on it.
        P = sorted(prof, key=lambda p: -p[0])
        for i, st in enumerate(P):
            x, y, w, h = st[:4]
            g = st[4] if len(st) > 4 else max(abs(x - P[max(0, i - 1)][0]), abs(x - P[min(len(P) - 1, i + 1)][0])) * reach
            gap = g / reach if len(st) <= 4 else g / .6
            q = self.ell(f"{id}{i}", [x, y, 0], [g, h, w], color, k=max(k, gap * smooth), wet=wet, bone=bone, **kw)
        self.sweeps[id] = [[st[0], st[1], 0, st[2], st[3] / st[2]] for st in P]
        if len(P) == 1:   # (one ellipsoid: its own outline for the marks)
            x, y, w, h, g = P[0][:5]
            self.sweeps[id] = [[x + g * c, y, 0, w * math.sqrt(max(0, 1 - c * c)) + 1e-4, h / w] for c in [.98, .9, .7, .4, 0, -.4, -.7, -.9, -.98]]
        xs = [p[0] for p in self.sweeps[id]]; x0, x1 = max(xs), min(xs)
        if suture:
            L = [self.on_sweep(id, x0 + (x1 - x0) * t, 0, -suture_r * .1) for t in [i / 10 for i in range(11)]]
            self.tube(id + "Suture", [p + [suture_r] for p in L], suture, k=0, kc=suture_r * .4, op="paint")
        if striae:
            n, col, sr = striae[:3]
            reach = striae[3] if len(striae) > 3 else .85
            for j in range(n):
                f = (j + 1) / (n + 1) * reach
                ang = math.degrees(math.asin(min(.98, f)))
                L = [self.on_sweep(id, x0 + (x1 - x0) * t, ang) for t in [.04 + .88 * i / 10 for i in range(11)]]
                self.tube(f"{id}Stria{j}", [p + [sr] for p in L], col, k=0, kc=sr * .4, op="paint", mirror=True)
        if flat is not None:   # (the belly carved flat: a dome's underside)
            ws = max(p[2] for p in prof) * 1.3
            x0, x1 = max(p[0] + (p[4] if len(p) > 4 else 0) for p in prof) + .05, min(p[0] - (p[4] if len(p) > 4 else 0) for p in prof) - .05
            self.S(id + "Belly", "box", c=[(x0 + x1) / 2, flat - .5, 0], r=[(x0 - x1) / 2 + .05, .5, ws], round=.01, op="sub", k=.008,
                   color=flat_color or color)

    def segments(self, prof, color, n, id="tergite", bone="abdomen", ring=None, overlap=.35, k=.004, wet=.3, ring_r=None, **kw):
        """an exposed abdomen: n tergites, each a flattened ell overlapping the next (scorpion-like shingles); prof:
        [(x, y, halfwidth, halfheight)] front to back (interpolated)"""
        P = sorted(prof, key=lambda p: -p[0])
        def at(x):
            for a, b in zip(P, P[1:]):
                if b[0] <= x <= a[0]:
                    t = (a[0] - x) / ((a[0] - b[0]) or 1); return [a[i] * (1 - t) + b[i] * t for i in range(4)]
            return P[0] if x > P[0][0] else P[-1]
        x0, x1 = P[0][0], P[-1][0]; step = (x0 - x1) / n
        for i in range(n):
            xc = x0 - step * (i + .5)
            _, y, w, h = at(xc)
            self.ell(f"{id}{i}", [xc, y, 0], [step * (.5 + overlap), h, w], color, k=k, wet=wet, bone=bone, **kw)
            if ring:
                xr = xc - step * .5
                _, y2, w2, h2 = at(xr)
                self.S(f"{id}Ring{i}", "ell", c=[xr, y2, 0], r=[ring_r or step * .1, h2 * 1.2, w2 * 1.2], k=0, kc=(ring_r or step * .1) * .5, color=ring, op="paint", bone=bone)

    # ---- legs -----------------------------------------------------------------------------------------------------
    def leg(self, i, spec, parent="body", phase=0.0, speed=1.6, swing=14, lift=12, id="", sides=6):
        """one pair of jointed legs (the left written; spec as legs() says) on bones hip{i}L -> femur{i}L -> tibia{i}L"""
        H, K, A, F = spec["hip"], spec["knee"], spec["ankle"], spec["foot"]
        rf, rt, rta = spec["rf"], spec["rt"], spec["rta"]
        col = spec.get("col", "@leg")
        cf, ct, cta = (col, col, col) if isinstance(col, str) else col
        nm = lambda s: f"{s}{id}{i}L"
        # the rig: the hip swings about y (forward and back), the femur lifts about x on the forward stroke
        sw, lf = spec.get("swing", swing), spec.get("lift", lift)
        self.pair(nm("hip"), parent, H, None,
                  {"axis": "y", "deg": sw, "speed": speed, "phase": round(phase, 4)},
                  {"axis": "y", "deg": -sw, "speed": speed, "phase": round(phase + PI, 4)})
        self.pair(nm("femur"), nm("hip"), H, self.seg(H, K, rf),
                  {"axis": "x", "deg": -lf, "speed": speed, "phase": round(phase + PI / 2, 4), "flick": 1},
                  {"axis": "x", "deg": lf, "speed": speed, "phase": round(phase + PI + PI / 2, 4), "flick": 1}, color=cf)
        self.pair(nm("tibia"), nm("femur"), K, self.seg(K, A, rt), color=ct)
        fb, tb = nm("femur"), nm("tibia")
        # coxa: a field knob at the body; the femur club-shaped, the tibia widening to its end, the tarsus beaded to its claw
        cx = spec.get("coxa", rf * 1.25)
        if cx:
            cc = lerp(H, K, .06)
            self.ell(nm("coxa"), cc, [cx * 1.1, cx * .9, cx], spec.get("coxacol", cf), k=cx * .4, bone=parent, mirror=True)
        dK = nrm(sub(A, K)); dH = nrm(sub(K, H))
        fem = [lerp(H, K, -.02) + [rf * .7], lerp(H, K, .3) + [rf * .92], lerp(H, K, .7) + [rf], K + [rf * .8], add(K, dH, rf * 1.4) + [0]]
        self.horn(nm("femurS"), fem, cf, bone=fb, mirror=True, sides=sides)
        fl = spec.get("flat")
        tib = [add(K, dK, -rt * .9) + [rt * .7], K + [rt * .85], lerp(K, A, .5) + [rt * .95], A + [rt * 1.02], add(A, dK, rt * 1.6) + [0]]
        kw = {}
        if fl:   # (a paddle: flattened, its broad face square to the stroke -- thin across, level)
            kw = {"aspect": 1 / fl, "up": spec.get("flat_up") or [0, 1, 0]}
        self.horn(nm("tibiaS"), tib, ct, bone=tb, mirror=True, sides=sides, **kw)
        n = spec.get("tarsi", 5)
        C = polyline([A, lerp(A, F, .5), F] if "mid" not in spec else [A, spec["mid"], F], n * 2)
        dA = nrm(sub(C[1], C[0]))
        tar = [add(A, dA, -rta * .8) + [rta * .9], C[0] + [rta * 1.05], C[n] + [rta * .9], C[2 * n - 1] + [rta * .8]]
        if spec.get("pads"): tar[2:3] = [C[j] + [rta * (1.25 if j % 2 else .85)] for j in range(1, 2 * n - 1)]
        dF = nrm(sub(C[-1], C[-2]))
        clw = spec.get("claw", rta * 2.2)
        tar.append(C[-1] + [rta * .55]); tar.append(add(add(C[-1], dF, clw * .7), [0, -1, 0], clw * .35) + [0])
        self.horn(nm("tarsus"), tar, cta, bone=tb, mirror=True, sides=5, **(kw if fl else {}))
        for j in range(spec.get("spines", 0)):   # tibial spines: short points out and down along its outer edge
            t = .25 + .7 * j / max(1, spec.get("spines", 1) - 1)
            p = lerp(K, A, t); out = nrm(add(nrm([0, -1, 0]), nrm(cross(dK, [0, 1, 0])), -.8))
            ln = spec.get("spine_len", rt * 2.2)
            self.horn(f"{nm('spine')}_{j}", [p + [rt * .35], add(p, nrm(add(out, dK, .7)), ln) + [0]], spec.get("spinecol", ct), bone=tb, mirror=True, sides=5)
        fr = spec.get("fringe")
        if fr:   # swimming hairs off a paddle's two edges, swept back along it
            n2, ln, fc = fr
            up = spec.get("flat_up") or [0, 1, 0]
            for j in range(n2):
                t = (j + .5) / n2
                p = lerp(A, F, t * .9) if j % 2 else lerp(K, A, .35 + .65 * t)
                hw = (rta if j % 2 else rt) / fl * .8
                for sg in (1, -1):
                    root = add(p, up, sg * hw)
                    self.horn(f"{nm('fringe')}{j}{'ab'[sg > 0]}", [add(root, up, -sg * hw * .5) + [rta * .25], root + [rta * .2], add(add(root, up, sg * ln), nrm(sub(F, K)), ln * .6) + [0]],
                              fc, bone=tb, mirror=True, sides=3)

    def legs(self, specs, speed=1.6, swing=14, lift=12, parent="body", sides=6):
        for i, sp in enumerate(specs):
            self.leg(i, sp, sp.get("parent", parent), 0.0 if i % 2 == 0 else PI, speed, swing, lift, sides=sides)

    # ---- wings, cerci, hairs --------------------------------------------------------------------------------------
    def wingbone(self, id, at, flap=None, parent="body"):
        a = None; ar = None
        if flap:
            deg, sp, ph = flap
            a = {"axis": "x", "deg": deg, "speed": sp, "phase": ph}; ar = {"axis": "x", "deg": -deg, "speed": sp, "phase": ph}
        self.pair(id, parent, at, None, a, ar)
    def wing(self, id, root, outline, color, bone="body", thick=.004, slope=.6, rim=None, rimColor=None, inner=None, fair=None, corners=None,
             face=None, n=40, **kw):
        q = self.S(id, "fin", root=root, edge=outline, color=color, bone=bone, thick=thick, slope=slope, mirror=True, n=n, **kw)
        if rim: q["rim"] = rim; q["rimColor"] = rimColor or color
        if inner: q["inner"] = inner
        if fair: q["fair"] = fair
        if corners: q["corners"] = corners
        if face: q["face"] = face
        return q
    def cerci(self, pts, r, color, id="cercus", bone="abdomen", n=6):
        C = polyline(pts, n)
        P = [p + [r * (1 - .8 * j / n)] for j, p in enumerate(C)]; P[-1][3] = 0
        return self.horn(id, P, color, bone=bone, mirror=True, sides=6)
    def hair(self, id, root, d, ln, r, color, bone="body", mirror=True, bend=None):
        p1 = add(root, d, ln * .5); p2 = add(root, d, ln)
        if bend: p1 = add(p1, bend, ln * .1); p2 = add(p2, bend, ln * .3)
        return self.horn(id, [add(root, d, -r) + [r], root + [r], p1 + [r * .6], p2 + [0]], color, bone=bone, mirror=mirror, sides=3)

    # ---- markings ---------------------------------------------------------------------------------------------------
    def spot(self, id, at, r, color, kc=None, bone="body", mirror=False, rr=None):
        if rr: return self.S(id, "ell", c=at, r=rr, k=0, kc=kc if kc is not None else min(rr) * .25, color=color, op="paint", bone=bone, mirror=mirror)
        return self.S(id, "sphere", c=at, r=r, k=0, kc=kc if kc is not None else r * .2, color=color, op="paint", bone=bone, mirror=mirror)
    def line(self, id, pts, r, color, kc=None, bone="body", mirror=False):
        return self.S(id, "tube", pts=[p[:3] + [p[3] if len(p) > 3 else r] for p in pts], k=0, kc=kc if kc is not None else r * .3, color=color, op="paint", bone=bone, mirror=mirror)
    def band(self, id, x0, x1, ymid, h, w, color, kc=None, bone="body"):
        return self.S(id, "ell", c=[(x0 + x1) / 2, ymid, 0], r=[abs(x0 - x1) / 2, h, w], k=0, kc=kc if kc is not None else abs(x0 - x1) * .1, color=color, op="paint", bone=bone)

    # ---- the soft plan: a chain of segments -------------------------------------------------------------------------
    def chain(self, path, n, wave=("y", 8, .5, .7), r=.05, names=None, rootanim=None):
        """bones body (at path[0]: the head end), seg1 .. seg{n-1} evenly along the path, each on the one before"""
        P = polyline(path, n - 1) if n > 1 else [path[0]]
        self.chain_path = path; self.chain_pts = P
        names = names or (["body"] + [f"seg{i}" for i in range(1, n)])
        ax, deg, sp, lag = wave
        for i, (nm, p) in enumerate(zip(names, P)):
            nxt = P[i + 1] if i + 1 < len(P) else add(p, sub(p, P[i - 1]))
            shape = self.seg(p, nxt, r)
            anim = {"axis": ax, "deg": deg, "speed": sp, "phase": round(i * lag, 4)} if (deg and i > 0) else rootanim
            self.bone(nm, None if i == 0 else names[i - 1], p, shape, anim)
        self.chain_names = names
        return names
    def chain_pt(self, t, ang=0.0, out=0.0, prof=None):
        """a point ON the soft body: t 0 the head end .. 1 the tail end, ang degrees round from the top to the left"""
        prof = prof or self.soft_prof
        C = self.soft_curve
        n = len(C) - 1; f = t * n; i = min(n - 1, int(f)); u = f - i
        p = lerp(C[i], C[i + 1], u)
        d = nrm(sub(C[i + 1], C[i])); side = nrm(cross(d, [0, 1, 0])); side = mul(side, -1) if side[2] < 0 else side
        up = nrm(cross(side, d)); up = mul(up, -1) if up[1] < 0 else up
        r, a = self.prof_at(t)
        th = math.radians(ang)
        return add(add(p, up, (r * a + out) * math.cos(th)), side, (r + out) * math.sin(th))
    def prof_at(self, t):
        P = self.soft_prof
        for (t0, r0, a0), (t1, r1, a1) in zip(P, P[1:]):
            if t0 <= t <= t1:
                u = (t - t0) / ((t1 - t0) or 1); return r0 + (r1 - r0) * u, a0 + (a1 - a0) * u
        return (P[0][1], P[0][2]) if t < P[0][0] else (P[-1][1], P[-1][2])
    def soft(self, id, prof, color, bands=None, end=None, k=.01, n=40, lift=None, **kw):
        """the soft body: one sweep along the chain's path, prof [(t, r, aspect)]; lift(t): the axis raised (a flat sole)"""
        self.soft_prof = prof
        C = polyline(self.chain_path, n); self.soft_curve = C
        pts = []
        for j, p in enumerate(C):
            t = j / n; r, a = self.prof_at(t)
            q = list(p)
            if lift: q[1] += lift(t)
            pts.append(q + [r, a])
        self.soft_curve = [p[:3] for p in pts]
        q = self.sweep(id, pts, color, bones=self.chain_names, k=k, **kw)
        if bands: q["bands"] = bands
        if end: q["end"] = end
        return q

    # ---- out ------------------------------------------------------------------------------------------------------
    def build(self):
        L = self.L
        d = {"name": self.name, "_about": self.about, "kind": "parts"}
        fl = dict(self.flags)
        fl["legLen"] = round((self.legLen or .5) * L, 6)
        d["flags"] = fl
        if self.params: d["params"] = self.params
        d["colors"] = self.colors
        d["coats"] = self.coats
        if self.variants: d["variants"] = self.variants
        d["parts"] = [_scale_part(p, L) for p in self.parts]
        d["sculpt"] = {"keep": [], "mesh": {"cell": self.cell * L, "tris": list(self.tris)}, "shape": [_scale_shape(s, L) for s in self.shapes]}
        return d
    def box(self):
        lo, hi = [1e9] * 3, [-1e9] * 3
        def grow(p, r=0):
            for i in range(3): lo[i] = min(lo[i], p[i] - r); hi[i] = max(hi[i], p[i] + r)
        for s in self.shapes:
            if s.get("op") in ("paint", "sub"): continue
            m = s.get("mirror")
            pts = []
            if "c" in s:
                r = s["r"] if isinstance(s["r"], list) else [s["r"]] * 3
                pts = [[s["c"][0] + sx * r[0], s["c"][1] + sy * r[1], s["c"][2] + sz * r[2]] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
            elif "pts" in s: pts = [p[:3] for p in s["pts"]]
            elif "edge" in s: pts = [p[:3] for p in s["edge"]] + [p[:3] for p in s["root"]]
            for p in pts:
                grow(p); (m and grow(mz(p)))
        return [[x * self.L for x in lo], [x * self.L for x in hi]]
    def save(self, index=True):
        d = self.build()
        path = REPO + f"assets/creatures/{self.dir}/{self.name}.json"
        dump(path, d)
        os.makedirs(os.path.join("/home/martin/store/apps/multiverse/temp/views", os.path.basename(HERE)), exist_ok=True)
        hc = self.head_at or self.at.get("head", [0, 0, 0])
        json.dump({"box": rnd(self.box()), "head": rnd([x * self.L for x in hc]), "headR": (self.head_r or .15) * self.L},
                  open(os.path.join("/home/martin/store/apps/multiverse/temp/views", os.path.basename(HERE), self.name + ".json"), "w"))
        if index: index_add(f"creatures/{self.dir}/{self.name}", "Others")
        print("wrote", path, len(self.shapes), "shapes,", len(self.parts), "bones")
        return path
    def probe(self, rays, without=None, far=3.0):
        """surface hits of the shapes so far (units): rays [[x, y, z, dx, dy, dz]] -> [[x, y, z, nx, ny, nz] | None]"""
        os.makedirs(TMP, exist_ok=True)
        f = os.path.join(TMP, self.name + "_probe.json")
        dump(f, self.build())
        q = {"rays": [[v * self.L for v in r[:3]] + list(r[3:6]) + [far * self.L] for r in rays]}
        if without: q["without"] = without
        out = subprocess.run(["node", "--import", os.path.join(HERE, "..", "..", "reg.mjs"), os.path.join(HERE, "probe.mjs"), f],
                             input=json.dumps(q), capture_output=True, text=True, cwd=HERE)
        if out.returncode: raise RuntimeError(out.stderr[-2000:])
        res = json.loads(out.stdout.strip().splitlines()[-1])
        return [None if h is None else [v / self.L for v in h[:3]] + h[3:] for h in res]

def index_add(path, category):
    """listed in assets/index.json under `category` (dozen/dlib.py's way: sorted in, the file's text kept)"""
    f = REPO + "assets/index.json"; txt = open(f).read()
    if '"%s"' % path in txt: return False
    d = json.loads(txt)
    cat = next(c for c in d["categories"] if c["name"] == category)
    names = sorted(cat["paths"] + [path])
    i = names.index(path)
    if i + 1 < len(names):
        a = '"%s"' % names[i + 1]
        assert txt.count(a) == 1, a
        txt = txt.replace(a, '"%s", %s' % (path, a) if "\n" not in txt[txt.index(a) - 12:txt.index(a)] else '"%s",\n        %s' % (path, a), 1)
    else:
        last = '"%s"' % cat["paths"][-1]
        assert txt.count(last) == 1, last
        txt = txt.replace(last, '%s, "%s"' % (last, path) if "\n" not in txt[txt.index(last) - 12:txt.index(last)] else '%s,\n        "%s"' % (last, path), 1)
    json.loads(txt)
    open(f, "w").write(txt)
    print("indexed", path, "under", category)
    return True
