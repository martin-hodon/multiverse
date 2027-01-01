# bigB_lib.py (2026-11-21, rework/bigmam, the primates: chimpanzee, gibbon, macaque, guenon): the primate builder of [COPIED 2026-12-19 to rework/mammalsA/aprim.py for the mandrill, proboscis monkey, aye-aye]
# sc/prim/gen (common.py build + sk.py Frames) taken with its RIG as an argument instead of rigs.py's table, so a new
# species writes its own skeleton numbers. Shapes are written in the STANDING pose and carried back to each bone's rest
# frame (sk.py Frames.to_rest; here also a `fin` ear's root/edge/face). Plus: a round cupped `fin` ear, a `sweep` tail
# down a rig path, a knuckle-walker's hand and a monkey's flat palm.
import sys, os, json, copy, math, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
CG = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(CG, "sc", "prim", "gen"))
sys.path.insert(0, os.path.join(CG, "sc", "carn", "gen"))
from lib import dumps, MAM                                    # noqa: E402
from sk import Frames, ell, sph, cone, tube, tri, lerp, add, sub, nrm, r4, ap   # noqa: E402,F401
OUT = "/home/martin/store/apps/multiverse/temp/shots/species/mammalsA/"
PI = math.pi
DIAG = [3 * PI / 2, PI / 2, 0, PI]

def rest(F, s):
    """sk.Frames.to_rest, plus a fin's root/edge points and its face direction"""
    t = s.get("type")
    if t == "sweep":
        s = F.to_rest(s); s = dict(s); s.pop("bone", None); return s
    if t != "fin": return F.to_rest(s)
    b = s.get("bone", "body"); M = F.M[b]; s = dict(s)
    s["root"] = [[round(v, 4) for v in ap(M, p[:3])] for p in s["root"]]
    s["edge"] = [[round(v, 4) for v in ap(M, p[:3])] for p in s["edge"]]
    if "face" in s:
        R3 = [r[:3] for r in M[:3]]; f = s["face"]
        s["face"] = [round(sum(R3[i][k] * f[k] for k in range(3)), 4) for i in range(3)]
    return s

def build(name, rig, about, cols, shapes, eyes=None, mesh=None, extra=None, keep=None, shade=None, coat=None):
    """write assets/creatures/mammals/NAME.json: first the rig alone (its frames read back by node), then whole"""
    path = MAM + name + ".json"
    open(path, "w").write(dumps({"name": name, "_about": "(rig)", **copy.deepcopy(rig), "c": {"body": "#806040"}}))
    F = Frames(name)
    ids = [s["id"] for s in shapes]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup: raise SystemExit("duplicate ids " + str(dup))
    sc = {"keep": keep or [], "mesh": mesh or {"tris": [7000, 2300]}, "shape": [r4(rest(F, s)) for s in shapes]}
    if eyes: sc["eyes"] = r4(eyes)
    if shade: sc["shade"] = shade
    if coat: sc["coat"] = coat
    d = {"name": name, "_about": about, **copy.deepcopy(rig), **(extra or {}), "c": cols, "sculpt": sc}
    open(path, "w").write(dumps(d))
    print("wrote", path, len(shapes), "shapes")
    return F

def frames(name, rig):
    """the rig's standing frames, before the shapes are drawn (writes the rig-only file)"""
    open(MAM + name + ".json", "w").write(dumps({"name": name, "_about": "(rig)", **copy.deepcopy(rig), "c": {"body": "#806040"}}))
    return Frames(name)

def ear(id, rm, out, up, L, W, color, inner, bone="head", cup=0.45, face=None, tip=0.6, n=17, thick=None, rimW=None, mirror=True):
    """a primate's ear: a rounded `fin` sheet, its root centre rm on the skull, standing out along `out` (unit-ish),
    `up` its root line's direction; L its reach, W its half-width (round when W ~ L); tip<1 rounds the top"""
    def nz(a): l = math.sqrt(sum(x * x for x in a)) or 1; return [x / l for x in a]
    u, v = nz(up), nz(out)
    P = lambda a, b: [round(rm[i] + u[i] * a + v[i] * b, 4) for i in range(3)]
    edge = []
    for k in range(n):
        t = PI * k / (n - 1)
        a = W * math.cos(t); b = L * math.sin(t) ** tip
        edge.append(P(a, b))
    root = [P(W * 0.75, 0), P(-W * 0.75, 0)]
    s = {"id": id, "type": "fin", "bone": bone, "root": root, "edge": edge, "thick": thick or max(0.001, L * 0.04), "slope": 0.3,
         "face": face or nz([v[0] * 0.3 + 1, 0, v[2]]), "cup": cup, "color": color, "inner": inner, "innerRim": rimW or W * 0.22,
         "fair": {"r": W * 0.25, "sink": 3}}
    if mirror: s["mirror"] = True
    return s

def bspline(P, g):
    """the point at g (0..1) on mammals.js pathChain's quadratic B-spline through P's mid points"""
    m = len(P) - 2
    M = [[(P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2] for i in range(len(P) - 1)]
    i = min(m - 1, int(g * m)); t = g * m - i
    A = P[0] if i == 0 else M[i]; B = P[-1] if i == m - 1 else M[i + 1]; C = P[i + 1]
    return [(1 - t) ** 2 * A[j] + 2 * t * (1 - t) * C[j] + t * t * B[j] for j in range(2)]

def sweep_tail(P, rad, color, n=24, z=0.0, **kw):
    """the tail as ONE sweep along the rig's path bones (tail, tail1, ...)"""
    m = len(P) - 2
    bones = ["tail"] + [f"tail{i}" for i in range(1, m)]
    pts = []
    for j in range(n + 1):
        g = j / n; q = bspline(P, g); pts.append([round(q[0], 4), round(q[1], 4), z, round(rad(g), 4)])
    s = {"id": "tail", "type": "sweep", "bone": "tail", "bones": bones, "pts": pts, "k": rad(0) * 0.4, "kc": rad(1) * 0.2, "color": color}
    s.update(kw)
    return s

def render(name, views="side,q,head,front", tag=None, looks=None):
    """looks: {view: (eye, at)} extra close-ups in the viewer's frame (the animal faces +z, its left on +x)"""
    extra = []
    for v, (e, a) in (looks or {}).items():
        js = "(() => { const B = __assets.assetBox(); __assets.nav.lookAt(B.min.clone().set(%g, %g, %g), B.min.clone().set(%g, %g, %g)); return 1; })()" % (*e, *a)
        extra.append({"js": js, "wait": 700, "shot": os.path.join(OUT, f"{tag or name}_{v}.png")})
    args = ["--extra", json.dumps(extra)] if extra else []
    r = subprocess.run([sys.executable, os.path.join(CG, "dozen", "cshot.py"), "creatures/mammals/" + name, tag or name, OUT, views] + args,
                       capture_output=True, text=True, timeout=3000)
    print(r.stdout[-1500:]); print(r.stderr[-1500:])

def monkey_limbs(F, s, H="@body", HAND="@hand", fur=None, thick=1.0, fingers=1.0):
    """an Old World monkey's limbs (sc/prim/gen/baboon.py's, at s of the olive baboon's size): standing on its PALMS and
    soles, the fingers and toes flat and forward; `thick` the limbs' girth, `fingers` the digits' length"""
    import math
    ag = fur or {"pat": "agouti"}
    t = thick
    S = []
    sh, el, wr = F.J("legFLu"), F.J("legFLl"), F.end("legFLl")
    S += [tube("arm", [add(sh, [0, 0.02 * s, -0.005 * s]) + [0.052 * s * t], lerp(sh, el, 0.5) + [0.043 * s * t], el + [0.036 * s * t]], H, k=0.03 * s, bone="legFLu", mirror=True, **ag),
          cone("forearm", el, add(wr, [0.005 * s, 0.01 * s, 0]), 0.035 * s * t, 0.023 * s * t, H, k=0.02 * s, bone="legFLl", mirror=True, **ag),
          ell("delt", add(sh, [0.0, 0.0, 0.01 * s]), [0.066 * s * t, 0.08 * s * t, 0.052 * s * t], H, k=0.03 * s, mirror=True, **ag)]
    x0, z0 = wr[0], wr[2]
    S += [ell("palm", [x0 + 0.025 * s, 0.018 * s, z0], [0.04 * s, 0.018 * s, 0.031 * s], HAND, k=0.01 * s, kc=0.006 * s, bone="footFL", mirror=True),
          cone("wrist", add(wr, [0, 0.03 * s, 0]), [x0 + 0.015 * s, 0.02 * s, z0], 0.024 * s * t, 0.02 * s * t, H, k=0.01 * s, kc=0.008 * s, bone="footFL", mirror=True, **ag)]
    fl = fingers
    for j in range(4):
        z = z0 + (j - 1.5) * 0.0175 * s
        S += [cone(f"fing{j}", [x0 + 0.042 * s, 0.0095 * s, z], [x0 + (0.042 + (0.038 - abs(j - 1.5) * 0.006) * fl) * s, 0.0075 * s, z + (j - 1.5) * 0.003 * s],
                   0.0072 * s, 0.0066 * s, HAND, k=0.003 * s, kc=0.002 * s, bone="footFL", mirror=True)]
    S += [cone("thumb", [x0 + 0.025 * s, 0.013 * s, z0 - 0.028 * s], [x0 + 0.048 * s, 0.008 * s, z0 - 0.043 * s], 0.0072 * s, 0.0066 * s, HAND, k=0.003 * s, kc=0.002 * s, bone="footFL", mirror=True)]
    hp, kn, an = F.J("legHLu"), F.J("legHLl"), F.end("legHLl")
    d = [kn[0] - hp[0], kn[1] - hp[1]]; th = math.degrees(math.atan2(d[0], -d[1]))
    S += [ell("thigh", lerp(hp, kn, 0.45), [0.068 * s * t, 0.13 * s, 0.063 * s * t], H, k=0.035 * s, rot=[0, 0, th], bone="legHLu", mirror=True, **ag),
          cone("shank", kn, add(an, [0.005 * s, 0.01 * s, 0]), 0.039 * s * t, 0.025 * s * t, H, k=0.02 * s, bone="legHLl", mirror=True, **ag)]
    fx, fz = an[0], an[2]
    S += [ell("sole", [fx + 0.04 * s, 0.017 * s, fz + 0.004 * s], [0.065 * s, 0.017 * s, 0.03 * s], HAND, k=0.01 * s, kc=0.006 * s, bone="footHL", mirror=True),
          ell("heel", [fx - 0.005 * s, 0.03 * s, fz], [0.03 * s, 0.03 * s, 0.026 * s], H, k=0.012 * s, kc=0.01 * s, bone="footHL", mirror=True),
          cone("ankle", add(an, [0, 0.03 * s, 0]), [fx + 0.01 * s, 0.022 * s, fz], 0.025 * s * t, 0.022 * s * t, H, k=0.01 * s, kc=0.008 * s, bone="footHL", mirror=True, **ag)]
    for j in range(4):
        z = fz - 0.009 * s + j * 0.0165 * s
        S += [cone(f"toe{j}", [fx + 0.082 * s, 0.0095 * s, z], [fx + (0.082 + (0.033 - j * 0.004) * fl) * s, 0.0075 * s, z + 0.002 * s], 0.0072 * s, 0.0066 * s, HAND, k=0.003 * s, kc=0.002 * s, bone="footHL", mirror=True)]
    S += [cone("hallux", [fx + 0.055 * s, 0.011 * s, fz - 0.028 * s], [fx + 0.08 * s, 0.008 * s, fz - 0.045 * s], 0.0072 * s, 0.0066 * s, HAND, k=0.003 * s, kc=0.002 * s, bone="footHL", mirror=True)]
    return S
