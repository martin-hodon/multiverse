# ilib.py -- COPIED 2026-12-20 from rework/mammalsB/slib.py for rework/icemam (the ice-age and extinct mammals: woolly rhinoceros, giant elk, glyptodon, megatherium, mastodon, deinotherium, thylacine); ice-age helpers added at the end.
# (the mammalsB header:) slib.py -- COPIED 2026-12-19 from rework/small/slib.py for rework/mammalsB (wombat, devil, numbat, quokka, glider,
# pika ...): its OUT, `reg` (lists a new species in assets/index.json under the shared lock) and `render` added.
# (the original header:) slib.py (2026-11-21, code/tools/creaturegen/rework/small/): THE SMALL-MAMMAL BUILDER for the rework of the cheap "kin"
# (hamster, gerbil, vole, shrew, dormouse, ground squirrel, marmot, guinea pig, mole, muskrat, hyrax, platypus ...).
# Each species is a script that writes a RIG (the rat's kind: rear/front/neck/head/muzzle/nose/ears/eyes/legs/tail, all
# metres, from the species' own numbers) and then its SCULPT laid on that rig's joints (read back from node: t_joints),
# in the manner of sc/carn/gen/small.py (the rat, squirrel, beaver, hare) but with the later passes' finish built in:
# cupped `fin` ears with a faired root, `whiskers` strands, a `sweep` tail (one smooth tube with bands), toes, set-in
# eyes, countershading. Nothing here is shared with other families: the generators it borrows from are only imported.
#
#   from slib import *
#   R = rig(...); S, eyes = [], {...}; S += trunk(...) ...; finish("vole", R, cols, S, eyes, about, coats)
import sys, os, math, copy, json
HERE = os.path.dirname(os.path.abspath(__file__))
CG = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(CG, "dozen"))
import dlib                                   # noqa: E402  (save: one shape a line; render: cshot.py)
import re, subprocess

def joints(name):
    """the rig's joints by name (node t_joints.mjs reads the species as saved)"""
    out = subprocess.run(["node", "--import", "../../reg.mjs", os.path.join(HERE, "t_joints.mjs"), name], capture_output=True, text=True, cwd=HERE)
    if out.returncode: raise SystemExit(out.stderr[-2000:])
    J = {}
    for line in out.stdout.splitlines():
        m = re.match(r"(\S+)\s+\[(.*)\]", line)
        if m: J[m.group(1)] = [float(x) for x in m.group(2).split(",")]
    return J
OUT = "/home/martin/store/apps/multiverse/temp/shots/species2/icemam/"

def add(a, d): return [a[i] + (d[i] if i < len(d) else 0) for i in range(3)]
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def lerp(a, b, t): return [a[i] + (b[i] - a[i]) * t for i in range(3)]
def nrm(v): l = math.sqrt(sum(x * x for x in v)) or 1; return [x / l for x in v]
def mul(a, f): return [x * f for x in a]
def r4(v):
    if isinstance(v, float): return round(v, 5)
    if isinstance(v, list): return [r4(x) for x in v]
    if isinstance(v, dict): return {k: r4(x) for k, x in v.items()}
    return v

# ---- shape makers ------------------------------------------------------------------------------------------------
def ell(id, c, r, color, k=None, bone=None, rot=None, mirror=False, **kw):
    s = {"id": id, "type": "ell"}
    if bone: s["bone"] = bone
    s.update(c=c, r=r, k=k if k is not None else min(r) * 0.4, color=color)
    if rot: s["rot"] = rot
    if mirror: s["mirror"] = True
    s.update(kw); return s
def sph(id, c, r, color, k=None, bone=None, mirror=False, **kw):
    s = {"id": id, "type": "sphere"}
    if bone: s["bone"] = bone
    s.update(c=c, r=r, k=k if k is not None else r * 0.4, color=color)
    if mirror: s["mirror"] = True
    s.update(kw); return s
def cone(id, a, b, ra, rb, color, k=None, bone=None, mirror=False, **kw):
    s = {"id": id, "type": "cone"}
    if bone: s["bone"] = bone
    s.update(a=a, b=b, ra=ra, rb=rb, k=k if k is not None else min(ra, rb) * 0.5, color=color)
    if mirror: s["mirror"] = True
    s.update(kw); return s
def paint(id, c, r, color, kc, bone=None, rot=None, mirror=False, **kw):
    s = {"id": id, "type": "ell", "op": "paint"}
    if bone: s["bone"] = bone
    s.update(c=c, r=r, kc=kc, color=color)
    if rot: s["rot"] = rot
    if mirror: s["mirror"] = True
    s.update(kw); return s
def horn(id, pts, color, bone, mirror=True, **kw):
    s = {"id": id, "type": "horn", "bone": bone, "pts": pts, "color": color}
    if mirror: s["mirror"] = True
    s.update(kw); return s

# ---- the rig -------------------------------------------------------------------------------------------------------
def tail_arc(start, phi, turn, length):
    """a rig tail arc from `start` [x, y] leaving at direction phi (degrees: 180 straight back, 200 back and down),
    turning `turn` degrees over its `length` (+ curls DOWN, - curls UP): {c, R, a0, a1}"""
    t = math.radians(abs(turn) if abs(turn) > 0.5 else 0.5)
    R = length / t
    p = math.radians(phi)
    if turn >= 0:   # counter-clockwise: the centre on the tangent's left
        c = [start[0] + R * math.cos(p + math.pi / 2), start[1] + R * math.sin(p + math.pi / 2)]
        a0 = p - math.pi / 2; a1 = a0 + t
    else:
        c = [start[0] + R * math.cos(p - math.pi / 2), start[1] + R * math.sin(p - math.pi / 2)]
        a0 = p + math.pi / 2; a1 = a0 - t
    return {"c": c, "R": R, "a0": a0, "a1": a1}

def tail_bones(T):
    nS = max(1, math.ceil(abs(T["a1"] - T["a0"]) / 1.2))
    return ["tail"] + [f"tail{i}" for i in range(1, nS)]

def tail_pts(T, n, rad, z=0.0, lead=0.0):
    """n+1 points down the rig's arc, rad(t) the radius at t (0 root .. 1 tip); lead: metres added before the root,
    along the arc's tangent backwards (into the rump)"""
    cx, cy = T["c"]; R = T["R"]; a0, a1 = T["a0"], T["a1"]
    out = []
    if lead:
        s = 1 if a1 > a0 else -1
        tg = [-math.sin(a0) * s, math.cos(a0) * s]
        P = [cx + R * math.cos(a0), cy + R * math.sin(a0)]
        out.append([P[0] - tg[0] * lead, P[1] - tg[1] * lead, z, rad(0)])
    for i in range(n + 1):
        t = i / n; a = a0 + (a1 - a0) * t
        out.append([cx + R * math.cos(a), cy + R * math.sin(a), z, rad(t)])
    return out

def sweep_tail(T, n, rad, color, bands=None, k=0.004, kc=0.001, end="point", id="tail", lead=0.0, **kw):
    s = {"id": id, "type": "sweep", "bones": tail_bones(T), "pts": tail_pts(T, n, rad, lead=lead), "k": k, "kc": kc, "color": color}
    if bands: s["bands"] = bands
    if end: s["end"] = end
    s.update(kw); return s

# ---- the ears: a cupped round sheet (sharp.js fin) ---------------------------------------------------------------
def ear_fin(id, root_c, up, along, L, W, face, color, inner, thick, bone="earL", cup=0.6, tipness=1.0, root_half=0.85, n=15,
            fair=None, innerRim=None, corners=None, **kw):
    """an ear: its root centred at root_c (sunk a little in the skull), the blade reaching L along `up` (unit-ish),
    W its half width along `along`; the hollow looking to `face`"""
    b = dlib.fin_blade(root_c, along, up, L, W, n=n, tipness=tipness, root_half=root_half)
    s = {"id": id, "type": "fin", "bone": bone, "root": b["root"], "edge": b["edge"], "thick": thick, "slope": 0.3, "face": nrm(face),
         "cup": cup, "color": color, "inner": inner, "innerRim": innerRim if innerRim is not None else thick * 1.1, "mirror": True,
         "fair": fair if fair is not None else {"r": thick * 3.5, "sink": 3}}
    if corners: s["corners"] = corners
    s.update(kw); return s

# ---- the whiskers -------------------------------------------------------------------------------------------------
def whiskers(at, lens, color, rows=4, per=4, gap=None, r=0.0004, normal=(-0.1, -0.05, 1), id="whiskers", **kw):
    g = gap or [lens[0] * 0.09, lens[0] * 0.07]
    s = {"id": id, "type": "whiskers", "bone": "head", "at": at, "dir": [-0.2, -0.05, 1], "rows": rows, "per": per, "gap": g,
         "fan": [16, -18], "sweep": [-8, 30], "len": list(lens), "rowLen": [1, 0.75], "droop": 0.1, "curl": 0.04, "r": r,
         "color": color, "seed": 7, "normal": nrm(list(normal))}
    s.update(kw); return s

# ---- toes: thin cones fanned off a foot's front ------------------------------------------------------------------
def toes(pre, bone, P, base, n, L, r0, spread, color, y=None, claw=None, clawL=None, mirror=True):
    out = []
    for i in range(n):
        u = (i - (n - 1) / 2) / max(1, (n - 1) / 2)
        a = [P[0] + base, (y if y is not None else r0 * 2.2), P[2] + u * spread * 0.55]
        Lu = L * (1 - 0.2 * abs(u))
        b = [a[0] + Lu, a[1] - r0 * 0.6, P[2] + u * spread]
        out.append(cone(f"{pre}{i}", a, b, r0, r0 * 0.75, color, k=r0 * 0.5, kc=r0 * 0.2, bone=bone, mirror=mirror))
        if claw:
            cl = clawL or r0 * 2.5
            d = nrm(sub(b, a))
            out.append(horn(f"{pre}{i}c", [add(b, mul(d, -r0 * 0.6)) + [r0 * 0.7], add(b, mul(d, cl * 0.5)) + [r0 * 0.45],
                                          add(add(b, mul(d, cl)), [0, -r0 * 0.9, 0]) + [0.0]], claw, bone, mirror=mirror))
    return out

# ---- the build ----------------------------------------------------------------------------------------------------
def save_rig(name, R, cols):
    d = {"name": name, "_about": "(rig, being rebuilt by code/tools/creaturegen/rework/small)", **copy.deepcopy(R), "c": cols}
    dlib.save("mammals/" + name, d)

def finish(name, R, cols, S, eyes, about, coats=None, mesh=None, shade=None, keep=None, extra=None, path=None, scx=None):
    ids = [s["id"] for s in S]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup: raise SystemExit("duplicate ids " + str(dup))
    sc = {"keep": keep or [], "mesh": mesh or {"tris": [5200, 1400], "focus": {"head": 6, "footFL": 2, "footHL": 2}}, "shape": r4(S)}
    if eyes: sc["eyes"] = r4(eyes)
    if shade: sc["shade"] = shade
    if scx: sc.update(scx)
    d = {"name": name, "_about": about, **copy.deepcopy(R), **(extra or {})}
    if coats: d["coats"] = coats
    d["c"] = cols; d["sculpt"] = sc
    dlib.save(path or ("mammals/" + name), r4(d))

def shot(name, views="side,q,head,front", out=None, dirn="mammals", dress=None):
    import subprocess
    args = [sys.executable, os.path.join(CG, "dozen", "cshot.py"), f"creatures/{dirn}/{name}", name, out or OUT, views]
    if dress: args += ["--dress", json.dumps(dress)]
    r = subprocess.run(args, capture_output=True, text=True, timeout=900)
    print(r.stdout[-1500:]); print(r.stderr[-1500:])

def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]

# ======================================================================================================================
# THE QUADRUPED TEMPLATE: a species given as numbers (metres) --
#   rear, front: [x, y, rx, ry, rz] the trunk's two masses (rig + shapes); hind, fore: [x, y, z, upper length] the hips
#   and shoulders; radii [hip, knee, ankle]; foot [half length, half height, half width]; H [x, y] the head's pivot,
#   N [x, y] the nose tip; skull, cheek, snout radii; eye [x, y, z, r]; ear {...}; tail {phi, turn, len, r: [root, tip]}
# The trunk can be given whole as `trunk` (shapes), else made from rear/front. `set` {id: fields} and `drop` retouch.
def quad(P, J=None):
    rr, ff = P["rear"], P["front"]
    hr = P["skull"][0]
    H, N = P["H"], P["N"]
    nr = P.get("nr", hr * 0.15)
    R = {"kind": "mammal", "headForm": P.get("headForm", "rodent"), "shy": P.get("shy", 4), "print": "paw", "headTurn": P.get("headTurn", 30),
         "rear": [rr[0], rr[1], 0, rr[2], rr[3], rr[4]], "front": [ff[0], ff[1], 0, ff[2], ff[3], ff[4]]}
    nk = P.get("neck") or [ff[0] + ff[2] * 0.6, ff[1] + ff[3] * 0.1, 0, H[0] - hr * 0.6, H[1] - hr * 0.2, 0, min(ff[3], ff[4]) * 0.75, hr * 0.8]
    R["neck"] = nk
    R["head"] = [H[0], H[1], 0, hr]
    mz = P.get("muzzleRig") or [lerp(H + [0], N + [0], 0.62)[0], lerp(H + [0], N + [0], 0.62)[1], 0, P["snout"][0], P["snout"][0] * 0.9, P["snout"][0] * 0.9]
    R["muzzle"] = mz
    R["nose"] = [N[0], N[1], 0, nr]
    ea = P["ear"]
    R["ears"] = ea["rig"]
    e = P["eye"]
    R["eyes"] = [e[0], e[1], e[2], e[3]]
    R["legs"] = {"front": P["fore"], "hind": P["hind"], "radii": P["radii"], "foot": P["foot"], "ankle": P.get("ankle", P["foot"][1] * 1.4)}
    if P.get("legsX"): R["legs"].update(P["legsX"])
    if P.get("tail"):
        T = P["tail"]
        start = T.get("start") or [rr[0] - rr[2] * 0.95, rr[1] + rr[3] * T.get("up", 0.0)]
        A = tail_arc(start, T["phi"], T["turn"], T["len"])
        R["tail"] = {**A, "r1": T["r"][0], "r2": T["r"][1], "n": T.get("n", 6), "sway": T.get("sway", 20), "speed": T.get("speed", 0.8)}
    R.update(P.get("rigX", {}))
    if J is None: return R, None, None
    # ---------------------------------------------------------------- the shapes
    S = []
    hair = P.get("hair", 0)
    kb = min(rr[3], ff[3]) * P.get("kb", 0.5)
    if P.get("trunk"): S += P["trunk"]
    else:
        S += [ell("rump", [rr[0], rr[1], 0], [rr[2], rr[3], rr[4]], "@body", k=kb, hair=hair),
              ell("loin", lerp([rr[0], rr[1], 0], [ff[0], ff[1], 0], 0.5), [(ff[0] - rr[0]) * 0.6, (rr[3] + ff[3]) * 0.47, (rr[4] + ff[4]) * 0.48], "@body", k=kb, hair=hair),
              ell("chest", [ff[0], ff[1], 0], [ff[2], ff[3], ff[4]], "@front", k=kb, hair=hair),
              ell("belly", [(rr[0] + ff[0]) / 2, min(rr[1], ff[1]) - min(rr[3], ff[3]) * 0.45, 0], [(ff[0] - rr[0]) * 0.75, min(rr[3], ff[3]) * 0.45, min(rr[4], ff[4]) * 0.72],
                  "@belly", k=kb * 0.6, kc=kb * 0.3)]
    # ---- forelegs
    rH, rK, rA = P["radii"]; ft = P["foot"]; fl = P.get("fleg", 1.0)
    F, E, Pw = J["legFLu"], J["legFLl"], J["footFL"]
    S += [cone("arm", add(F, [0.3 * rH, 0.6 * rH]), E, rH * 1.1 * fl, rK * fl, "@front", k=rK * 0.8, bone="legFLu", mirror=True, hair=hair),
          cone("forearm", E, add(Pw, [0, ft[1] * 1.6]), rK * fl, rA * 0.9 * fl, "@leg", k=rA * 0.5, bone="legFLl", mirror=True),
          ell("paw", [Pw[0] + ft[0] * 0.3 * P.get("fpaw", 1), ft[1] * 1.05, Pw[2]], [ft[0] * 0.7 * P.get("fpaw", 1), ft[1], ft[2] * 0.8], "@foot", k=rA * 0.4, bone="footFL", mirror=True)]
    fT = P.get("ftoes", {})
    if fT.get("n", 4):
        S += toes("toeF", "footFL", Pw, ft[0] * 0.55 * P.get("fpaw", 1), fT.get("n", 4), fT.get("L", ft[0] * 0.55), fT.get("r", ft[1] * 0.28), fT.get("spread", ft[2] * 0.75),
                  fT.get("color", "@hand"), y=ft[1] * 0.65, claw=fT.get("claw"), clawL=fT.get("clawL"))
    # ---- hind legs
    Hh, K, Q = J["legHLu"], J["legHLl"], J["footHL"]
    up = Hh[1] - K[1]; th = P.get("thigh", 1.0)
    S += [ell("thigh", add(Hh, [0.05 * up, -0.25 * up]), [up * 0.75 * th, up * 0.9 * th, rH * 1.05 * th], "@body", k=kb * 0.8, rot=[0, 0, 20], bone="legHLu", mirror=True, hair=hair),
          cone("shin", add(K, [0.01 * up, 0.05 * up]), add(Q, [-0.3 * ft[0], ft[1] * 1.4]), rK * 1.1, rA, "@leg", k=rA * 0.5, bone="legHLl", mirror=True)]
    hl = P.get("hfoot", 2.0) * ft[0]
    S += [ell("hfoot", [Q[0] + hl * 0.55 - ft[0] * 0.5, ft[1] * 1.0, Q[2]], [hl, ft[1] * 1.05, ft[2] * P.get("hfootW", 0.8)], "@foot", k=rA * 0.4, bone="footHL", mirror=True)]
    hT = P.get("htoes", {})
    if hT.get("n", 5):
        S += toes("toeH", "footHL", Q, hl * 1.05 - ft[0] * 0.5, hT.get("n", 5), hT.get("L", ft[0] * 0.6), hT.get("r", ft[1] * 0.32), hT.get("spread", ft[2] * P.get("hfootW", 0.8) * 1.05),
                  hT.get("color", "@foot"), y=ft[1] * 0.7, claw=hT.get("claw"), clawL=hT.get("clawL"))
    # ---- the neck
    Nk, Hd = J["neck"], J["head"]
    S += [ell("neck", lerp(Nk, Hd, 0.4), [hr * 1.05, hr * 0.92, hr * 0.92 * P.get("neckZ", 1)], "@body", k=hr * 0.4, bone="neck", hair=hair),
          ell("throat", add(lerp(Nk, Hd, 0.55), [0, -hr * 0.45]), [hr * 0.8, hr * 0.5, hr * 0.7], "@belly", k=hr * 0.3, kc=hr * 0.15, bone="neck")]
    # ---- the head
    sk = P["skull"]; Hc = [H[0], H[1], 0]; Nc = [N[0], N[1], 0]
    sra, srb = P["snout"]
    a = add(Hc, P.get("snA", [sk[0] * 0.3, -sk[1] * 0.1])); b = add(Nc, [-nr * 1.1, -nr * 0.1])
    ln = math.dist(a, b); ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    ck = P.get("cheek", [sk[0] * 0.6, sk[1] * 0.6, sk[2] * 0.48])
    S += [ell("skull", add(Hc, P.get("skc", [-0.05 * hr, 0.08 * hr])), list(sk), "@head", k=hr * 0.3, bone="head", hair=hair),
          ell("cheek", add(Hc, P.get("ckc", [0.3 * hr, -0.3 * hr, 0.45 * sk[2]])), ck, "@cheek", k=hr * 0.25, bone="head", mirror=True),
          cone("snout", a, b, sra, srb, "@muzzle", k=srb * 0.7, kc=srb * 0.25, bone="head"),
          ell("bridge", add(lerp(a, b, 0.45), [0, sra * 0.38]), [ln * 0.5, sra * 0.5, sra * 0.62], "@head", k=srb * 0.5, kc=srb * 0.2, rot=[0, 0, ang], bone="head"),
          ell("whiskerPad", add(Nc, [-nr * 2.0 - srb * 0.6, -srb * 0.35, srb * 0.7]), [srb * 1.35, srb * 1.0, srb * 0.95], "@pad", k=srb * 0.3, kc=srb * 0.12, bone="head", mirror=True),
          ell("noseTip", Nc, [nr * 0.75, nr * 0.68, nr * 0.85], "@nose", k=nr * 0.35, kc=nr * 0.15, bone="head", wet=P.get("wet", 0.25)),
          ell("lip", add(Nc, [-nr * 1.9, -srb * 0.95, 0]), [srb * 0.95, srb * 0.55, srb * 1.05], "@pad", k=srb * 0.17, kc=srb * 0.08, bone="head"),
          ell("jaw", add(lerp(a, b, 0.48), [0, -sra * 0.62, 0]), [ln * 0.42, sra * 0.38, sra * 0.55], "@chin", k=srb * 0.4, kc=srb * 0.15, rot=[0, 0, ang * 0.5], bone="head")]
    tw = P.get("tw", srb * 0.7); tl = P.get("tl", srb * 0.6)
    if tl > 0:
        S += [ell("tooth", add(Nc, [-nr * 1.55, -srb * 1.05 - tl * 0.45, tw * 0.29]), [max(tw * 0.22, 0.0004), tl * 0.5, tw * 0.2], "@tooth", k=0.0003, kc=0.0001, rot=[0, 0, -10], bone="head", mirror=True)]
    wk = P.get("whisk")
    if wk:
        pc = add(Nc, [-nr * 2.0 - srb * 0.6, -srb * 0.35, srb * 0.7])
        S += [whiskers(add(pc, [0, 0, srb * 0.85]), wk["len"], "@whisker", rows=wk.get("rows", 4), per=wk.get("per", 4), r=wk.get("r", max(0.00025, srb * 0.06)))]
    # ---- the ears
    if ea.get("L"):
        E0 = J["earL"]; upv = nrm(ea.get("up") or sub(ea["rig"][3:6], ea["rig"][0:3])); face = nrm(ea.get("face", [0.85, 0.05, 0.52]))
        along = nrm(cross(upv, face))
        rc = add(E0, ea.get("off", [0, -ea["L"] * 0.12, -ea["W"] * 0.25]))
        S += [ear_fin("ear", rc, upv, along, ea["L"], ea["W"], face, "@ear", "@earIn", ea.get("thick", ea["W"] * 0.08), cup=ea.get("cup", 0.6),
                      tipness=ea.get("tipness", 1.0), root_half=ea.get("rootHalf", 0.85), corners=ea.get("corners"))]
    # ---- the tail
    if P.get("tail"):
        T = P["tail"]; TA = R["tail"]
        r0, r1 = T["r"]; pw = T.get("pow", 1.0)
        rad = T.get("rad") or (lambda t: r1 + (r0 - r1) * (1 - t) ** pw)
        S += [sweep_tail(TA, T.get("pts", 16), rad, "@tail", bands=T.get("bands"), k=T.get("k", r0 * 0.4), kc=T.get("kc", r0 * 0.1),
                         end=T.get("end", "point"), lead=T.get("lead", r0 * 1.2), **T.get("x", {}))]
    # ---- the eyes
    eyes = {"at": [e[0], e[1], e[2]], "from": add(Hc, [0.1 * hr, 0.05 * hr, 0]), "r": e[3], "iris": "@eye", "pupil": "round", "lid": "@lid",
            "sink": P.get("sink", 0.55), "socket": P.get("socket", 1.12), "color": P.get("eyeBall", "#0a0706")}
    # ---- retouches
    S = [q for q in S if q["id"] not in P.get("drop", ())]
    for q in S:
        if q["id"] in P.get("set", {}): q.update(P["set"][q["id"]])
    return R, S, eyes

def build_quad(name, P, cols, extra_fn=None, about="", coats=None, mesh=None, shade=None, extra=None, scx=None):
    R, _, _ = quad(P)
    save_rig(name, R, cols)
    reg(name)
    J = joints(name)
    R, S, eyes = quad(P, J)
    if extra_fn: S += extra_fn(J, R, eyes)
    finish(name, R, cols, S, eyes, about, coats=coats, mesh=mesh, shade=shade if shade is not None else {"back": 0.9, "belly": 1.12, "on": "@body"}, extra=extra, scx=scx)
    return J, R, S

def bushy_tail(T, rad, color, fleece=None, n=8, k=None, kc=None, id="tail", **kw):
    """a BUSHY tail: one tube a tail bone down the rig's arc (overlapping a point at each joint), lumped by `fleece`
    ({amp, size}: sculpt.js lumps -- a fringe of hair tips, as the skunk's) -- a sweep is too smooth for fur"""
    bones = tail_bones(T); nb = len(bones); pts = tail_pts(T, n * nb, rad)
    out = []
    for i, b in enumerate(bones):
        seg = pts[max(0, i * n - 1): (i + 1) * n + 1]
        s = {"id": id if i == 0 else f"{id}{i}", "type": "tube", "bone": b, "pts": seg, "k": k if k is not None else rad(0.5) * 0.5,
             "kc": kc if kc is not None else rad(0.5) * 0.08, "color": color}
        if fleece: s["fleece"] = fleece
        s.update(kw); out.append(s)
    return out

def reg(name, dirn="mammals"):
    """list creatures/<dirn>/<name> in assets/index.json (once its file exists), under the agents' shared lock"""
    p = f"creatures/{dirn}/{name}"
    if f'"{p}"' in open(os.path.join(CG, "../..", "..", "assets", "index.json")).read(): return
    subprocess.run(["flock", "/home/martin/store/apps/multiverse/temp/index.lock", sys.executable, "-c",
                    "import sys; sys.path.insert(0,'code/tools/creaturegen/prehistoric'); import rept; rept.index_add(['%s'], 'creatures/%s/')" % (p, dirn)],
                   cwd=os.path.normpath(os.path.join(CG, "../..", "..")), check=True)

def check(name):
    r = subprocess.run(["node", "--import", "../../reg.mjs", "check.mjs", name, "--mesh"], capture_output=True, text=True, cwd=HERE)
    print((r.stdout + r.stderr).strip()[-1500:])

def render(name, views="side,q,head", dirn="mammals"):
    """cshot (foreground, flocked) into OUT"""
    r = subprocess.run([sys.executable, "code/tools/creaturegen/dozen/cshot.py", f"creatures/{dirn}/{name}", name, OUT, views],
                       capture_output=True, text=True, timeout=1800, cwd=os.path.normpath(os.path.join(CG, "../..", "..")))
    out = r.stdout + r.stderr
    msgs = [l for l in out.splitlines() if l.startswith("  [") and "deprecated" not in l]   # (the page's console: warnings, errors)
    print(f"{name}: {len(msgs)} console messages" + "".join("\n" + m[:300] for m in msgs))

# ======================================================================================================================
# ICE-AGE HELPERS (2026-12-20, rework/icemam)
def wool(length, gap, r, base, tip, lean=0.92, skirt=-0.7, drop=0.6, face=0.5, rise=0.2, vary=0.35, dark=0.35, darkTip=None, hold=0.5, sparse=None):
    """ICE-AGE WOOL: a sculpt `coat` (bodyspec.js: quills grown on every shape marked `coat: N`, N times `length` there) of
    long coarse hair for a shaggy megafauna -- strands `length` metres long, `gap` apart, radius `r`, lying back and down
    (lean ~.9, drop ~.6: hanging off the flanks like a skirt), base colour at the skin, `tip` at the ends. The emu's
    numbers scaled up (gap .03 / len .16 there). Mark the hump, neck, flanks and belly shapes with `coat: 1` (a fringe
    under the belly `coat: 1.6` hangs longest). Put it in d["sculpt"]["coat"]."""
    c = {"gap": gap, "len": length, "r": r, "sides": 3, "lean": lean, "vary": vary, "skirt": skirt, "drop": drop, "face": face, "rise": rise,
         "base": base, "tip": tip, "dark": dark, "hold": hold}
    if darkTip: c["darkTip"] = darkTip
    if sparse is not None: c["sparse"] = sparse
    return c

def mark_coat(d, amounts):
    """{shape id: coat amount} written onto the shapes (dlib's d)"""
    for s in d["sculpt"]["shape"]:
        if s.get("id") in amounts: s["coat"] = amounts[s["id"]]

HEADBONES = ("head", "earL", "earR", "trunk", "jaw")
def part_of(s):
    """which part of the body a shape rides: head (head, ears, trunk), fore, hind, tail, neck or body"""
    b = s.get("bone") or (s.get("bones") or [None])[0]
    if b is None: return "body"
    if b in HEADBONES or b.startswith("ear") or b.startswith("trunk") or b.startswith("tusk"): return "head"
    if b.startswith("legF") or b.startswith("footF"): return "fore"
    if b.startswith("legH") or b.startswith("footH"): return "hind"
    if b.startswith("tail"): return "tail"
    if b == "neck": return "neck"
    return "body"

def transform(d, maps, radius=None):
    """every shape and the rig moved by a point map per part ({"body": P, "head": P, "fore": P, "hind": P, "tail": P,
    "neck": P}; a missing part stays): shapes' centres, ends, points, fin lines; the sculpt's eyes and the rig's points
    with their part (rear/front/neck start: body; head/muzzle/nose/eyes/ears/neck end/extras on the head: head; the legs'
    hips: fore/hind; the tail's path or arc centre: tail). radius {part: f} scales that part's radii too (dlib-style).
    Works on files whose `neck`/`ears` are null (the elephant's)."""
    sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
    from clib import map_shape
    I = lambda p: list(p)
    M = {k: maps.get(k, I) for k in ("body", "head", "fore", "hind", "tail", "neck")}
    for s in d["sculpt"]["shape"]:
        part = part_of(s)
        if part in maps or (radius and part in radius):
            map_shape(s, lambda p, P=M[part]: P(p[:3]), (radius or {}).get(part, 1.0))
    e = d["sculpt"].get("eyes")
    if e:
        for k in ("at", "from"): e[k] = M["head"](e[k])
    def pt(key, i, P):
        v = d.get(key)
        if isinstance(v, list) and len(v) >= i + 3:
            q = P(v[i:i + 3]); v[i:i + 3] = [round(x, 5) for x in q]
    pt("rear", 0, M["body"]); pt("front", 0, M["body"])
    pt("neck", 0, M["body"]); pt("neck", 3, M["head"])
    for k in ("head", "nose", "eyes"): pt(k, 0, M["head"])
    pt("muzzle", 0, M["head"])
    if isinstance(d.get("muzzle"), list) and len(d["muzzle"]) == 8: pt("muzzle", 3, M["head"])
    pt("ears", 0, M["head"]); pt("ears", 3, M["head"])
    L = d.get("legs") or {}
    for k, part in (("front", "fore"), ("hind", "hind")):
        if isinstance(L.get(k), list): L[k][0:3] = [round(x, 5) for x in M[part](L[k][0:3])]
    T = d.get("tail")
    if isinstance(T, dict):
        if "path" in T: T["path"] = [[round(x, 5) for x in M["tail"]([p[0], p[1], 0])[:2]] for p in T["path"]]
        if "c" in T: T["c"] = [round(x, 5) for x in M["tail"]([T["c"][0], T["c"][1], 0])[:2]]
    for x in d.get("extras", []):
        if x.get("parent") in HEADBONES:
            for k in ("from", "to"):
                if k in x: x[k] = [round(v, 5) for v in M["head"](x[k])]
            if "arc" in x: x["arc"]["c"] = [round(v, 5) for v in M["head"]([x["arc"]["c"][0], x["arc"]["c"][1], 0])[:2]]

def longer(d, SX, mid=None):
    """the TRUNK SX times as long about `mid` (default halfway between the hips): the body's shapes stretched along x,
    the legs, head and tail carried with their roots"""
    L = d["legs"]; mid = (L["front"][0] + L["hind"][0]) / 2 if mid is None else mid
    sx = lambda x: mid + (x - mid) * SX
    dxF, dxH = sx(L["front"][0]) - L["front"][0], sx(L["hind"][0]) - L["hind"][0]
    hx = (d["head"][0]); dxh = sx(L["front"][0]) - L["front"][0]   # (the head carried as the shoulders are)
    tx = mid - 10
    transform(d, {"body": lambda p: [sx(p[0]), p[1], p[2]], "neck": lambda p: [p[0] + dxh, p[1], p[2]],
                  "head": lambda p: [p[0] + dxh, p[1], p[2]], "fore": lambda p: [p[0] + dxF, p[1], p[2]],
                  "hind": lambda p: [p[0] + dxH, p[1], p[2]], "tail": lambda p: [p[0] + dxH, p[1], p[2]]})
    for k in ("rear", "front"):
        if isinstance(d.get(k), list): d[k][3] *= SX

def shorter_legs(d, dy):
    """the legs dy metres shorter: everything above them moved down dy, the leg shapes squeezed between the ground and
    their hips (feet below 2 foot-heights kept), the hips lowered"""
    L = d["legs"]; hF, hH = L["front"][1], L["hind"][1]
    def sq(h):
        def P(p):
            y = p[1]
            return [p[0], y if y <= 0.0 else y * (h - dy) / h if y < h else y - dy, p[2]]
        return P
    down = lambda p: [p[0], p[1] - dy, p[2]]
    transform(d, {"body": down, "neck": down, "head": down, "tail": down, "fore": sq(hF), "hind": sq(hH)})
    for k, h0 in (("front", hF), ("hind", hH)):     # (the hips: set outright -- transform moved them by their legs' maps)
        L[k][1] = round(h0 - dy, 5)
        if len(L[k]) > 3: L[k][3] = round(L[k][3] * (h0 - dy) / h0, 5)

def reach(d, dx, dy, x0, x1):
    """the NECK drawn out: the head (and the rig's neck end) moved (dx, dy); body shapes in front of x0 carried part of
    the way (t = (x - x0) / (x1 - x0), clamped) -- a long neck between the withers (x0) and the head's root (x1)"""
    def tb(p):
        t = min(1.0, max(0.0, (p[0] - x0) / (x1 - x0)))
        return [p[0] + dx * t, p[1] + dy * t, p[2]]
    hd = lambda p: [p[0] + dx, p[1] + dy, p[2]]
    transform(d, {"body": tb, "neck": tb, "head": hd})

def tilt_head(d, deg, piv=None):
    """the head cluster turned deg (counter-clockwise, nose up for +) about piv (default the rig's neck end) in the x-y plane"""
    n = d.get("neck"); piv = piv or ([n[3], n[4]] if isinstance(n, list) else d["head"][:2])
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
    def R(p):
        x, y = p[0] - piv[0], p[1] - piv[1]
        return [piv[0] + x * ca - y * sa, piv[1] + x * sa + y * ca, p[2]]
    transform(d, {"head": R})
    for s in d["sculpt"]["shape"]:
        if part_of(s) == "head" and isinstance(s.get("rot"), list): s["rot"] = [s["rot"][0], s["rot"][1], round(s["rot"][2] + deg, 2)]

def warp_parts(d, P, f=1.0, fy=None):
    """a PARTS-rigged creature (sea/, dinosaurs/: d["parts"], each pos relative to its parent) moved through the point map
    P: every part's rest position (world, the parent chain summed) and its size points mapped, radii times f; every
    sculpt shape mapped with clib.map_shape (radii f), the sculpt's eyes and mesh cell too"""
    sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
    from clib import map_shape
    parts = d["parts"]; byid = {p["id"]: p for p in parts}
    W = {}
    def world(p):
        if p["id"] in W: return W[p["id"]]
        par = byid.get(p.get("parent")); base = world(par) if par else [0, 0, 0]
        W[p["id"]] = [base[i] + p.get("pos", [0, 0, 0])[i] for i in range(3)]; return W[p["id"]]
    for p in parts: world(p)
    NW = {k: P(v) for k, v in W.items()}
    for p in parts:
        par = p.get("parent"); base = NW[par] if par else [0, 0, 0]
        p["pos"] = [round(NW[p["id"]][i] - base[i], 5) for i in range(3)]
        sz = p.get("size") or {}
        for k in ("a", "b", "c"):
            if isinstance(sz.get(k), list):
                q = P([W[p["id"]][i] + sz[k][i] for i in range(3)]); sz[k] = [round(q[i] - NW[p["id"]][i], 5) for i in range(3)]
        for k in ("r", "r1", "r2"):
            if isinstance(sz.get(k), (int, float)): sz[k] = round(sz[k] * f, 5)
    for s in d["sculpt"]["shape"]: map_shape(s, lambda p: P(p[:3]), f)
    e = d["sculpt"].get("eyes")
    if e:
        for k in ("at", "from"): e[k] = [round(v, 5) for v in P(e[k])]
        e["r"] = round(e["r"] * f, 5)
    m = d["sculpt"].get("mesh") or {}
    if isinstance(m.get("cell"), (int, float)): m["cell"] = round(m["cell"] * f, 5)
