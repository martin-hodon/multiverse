# clib.py (2026-11-21): helpers for the carnivore rework (rework/carn/*.py) on top of dozen/dlib.py. [COPIED 2026-12-19 to rework/mammalsA/alib.py for the Africa/Asia mammals]
# A species script loads a close base, then reshapes it by REGION (the shapes' bones: head, fore leg, hind leg, tail,
# trunk) with point maps that move the rig the same way, so the skeleton and the sculpt stay together:
#   lift(d, dyF, dyH)      longer legs: the trunk raised, the leg shapes stretched from the ground up
#   head_scale(d, f)       the whole head cluster scaled about the neck joint (and headScale with it)
#   region_map(d, reg, P, fv)  any point map on one region (girths, a longer muzzle ...)
#   tail_sweep(d, ...)     a new tail: the rig's arc and ONE sweep along it (radius profile, bands)
import sys, os, math, copy, json, subprocess
CHERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(CHERE, "..", "..", "dozen"))
from dlib import *            # noqa: F401,F403  (load, save, shape, over, add, drop, move, recolor ...)
import dlib

OUT = "/home/martin/store/apps/multiverse/temp/shots/species/mammalsA/"
HEADB = ("head", "earL", "earR", "earLIn", "earRIn", "snout", "nose", "jaw", "brow", "eyeL", "eyeR", "cheeks", "pads", "bridge")

def region(s):
    b = s.get("bone") or (s.get("bones") or [None])[0]
    if b is None: return "body"
    if b in HEADB or b.startswith("ear"): return "head"
    if b.startswith("legF") or b.startswith("footF"): return "fore"
    if b.startswith("legH") or b.startswith("footH"): return "hind"
    if b.startswith("tail"): return "tail"
    if b == "neck": return "neck"
    return "body"

def _isnum(v): return isinstance(v, (int, float)) and not isinstance(v, bool)
def _ispt(v): return isinstance(v, list) and len(v) >= 3 and all(_isnum(x) for x in v[:3])

def map_shape(s, P, f=1.0, fv=None):
    """shape s moved by the point map P ([x,y,z] -> [x,y,z]); its sizes by f (fv: an unrotated ellipsoid's per-axis)"""
    t = s.get("type", "ell")
    for k in ("c", "a", "b"):
        if _ispt(s.get(k)): s[k] = P(s[k][:3]) + s[k][3:]
    if t == "whiskers" and _ispt(s.get("at")): s["at"] = P(s["at"])
    for k in ("pts", "root", "edge"):
        if k in s:
            s[k] = [P(p[:3]) + ([p[3] * f] if len(p) > 3 and _isnum(p[3]) and k == "pts" else p[3:4]) + p[4:] for p in s[k]]
    if isinstance(s.get("seat"), dict) and _ispt(s["seat"].get("from")):
        s["seat"] = dict(s["seat"]); s["seat"]["from"] = P(s["seat"]["from"])
    r = s.get("r")
    if isinstance(r, list) and t in ("ell", "box"):
        g = fv if (fv and not s.get("rot") and not s.get("axes")) else [f, f, f]
        s["r"] = [r[i] * g[i] for i in range(3)]
    elif _isnum(r): s["r"] = r * f
    for k in ("ra", "rb", "k", "kc", "thick", "bury"):
        if _isnum(s.get(k)): s[k] = s[k] * f
    if t == "whiskers":
        for k in ("len", "gap"):
            if isinstance(s.get(k), list): s[k] = [x * f for x in s[k]]
    if _isnum(s.get("fair")): s["fair"] *= f
    elif isinstance(s.get("fair"), dict) and _isnum(s["fair"].get("r")): s["fair"] = {**s["fair"], "r": s["fair"]["r"] * f}
    fr = s.get("frame")
    if isinstance(fr, dict) and _isnum(fr.get("r")): s["frame"] = {**fr, "r": fr["r"] * f}
    return s

def region_map(d, regs, P, f=1.0, fv=None, ids_=None):
    for s in shapes(d):
        if (ids_ is not None and s.get("id") in ids_) or (ids_ is None and region(s) in regs): map_shape(s, P, f, fv)

# ---- the rig, by region ---------------------------------------------------------------------------------------------
def _rig_pts(d, key, P, idx):
    v = d.get(key)
    if not isinstance(v, list): return
    for i in idx:
        p = P([v[i], v[i + 1], v[i + 2]]); v[i], v[i + 1], v[i + 2] = p

def lift(d, dyF, dyH=None, xF=None, xH=None):
    """LONGER LEGS: the hips raised dyH and the shoulders dyF (metres); the trunk, neck, head and tail move up with them
    (interpolated along x between hip and shoulder), the leg shapes stretch from the ground (y' = y + dy*min(1, y/hip))"""
    dyH = dyF if dyH is None else dyH
    L = d["legs"]; hF, hH = L["front"][1], L["hind"][1]
    xF = L["front"][0] if xF is None else xF; xH = L["hind"][0] if xH is None else xH
    def dyx(x):
        t = min(1, max(0, (x - xH) / (xF - xH))); return dyH + t * (dyF - dyH)
    T = lambda p: [p[0], p[1] + dyx(p[0]), p[2]]
    def LG(fore):
        dy, hy = (dyF, hF) if fore else (dyH, hH)
        return lambda p: [p[0], p[1] + dy * min(1.0, max(0.0, p[1]) / hy), p[2]]
    for s in shapes(d):
        reg = region(s)
        if reg in ("fore", "hind"):
            fore = reg == "fore"; k = 1 + (dyF if fore else dyH) / (hF if fore else hH)
            map_shape(s, LG(fore), 1.0, [1, k, 1])
        elif reg == "tail": map_shape(s, lambda p: [p[0], p[1] + dyH, p[2]])
        elif reg == "head": map_shape(s, lambda p: [p[0], p[1] + dyF, p[2]])
        else: map_shape(s, T)
    e = d["sculpt"].get("eyes")
    if e:
        for k in ("at", "from"): e[k] = [e[k][0], e[k][1] + dyF, e[k][2]]
    # the rig
    _rig_pts(d, "rear", T, [0]); _rig_pts(d, "front", T, [0]); _rig_pts(d, "neck", T, [0, 3])
    for k, idx in (("head", [0]), ("muzzle", [0]), ("nose", [0]), ("ears", [0, 3]), ("eyes", [0])):
        if isinstance(d.get(k), list):
            v = d[k]
            if k == "muzzle" and len(v) == 8: idx = [0, 3]
            for i in idx: v[i + 1] += dyF
    for k, dy in (("front", dyF), ("hind", dyH)):
        v = L[k]; h0 = v[1]; v[1] = h0 + dy; v[3] *= (h0 + dy) / h0
    if isinstance(d.get("tail"), dict) and "c" in d["tail"]: d["tail"]["c"][1] += dyH
    return d

def neck_end(d):
    n = d["neck"]; return [n[3], n[4], n[5]]

def head_scale(d, f, fv=None, pivot=None, frame_hs=0.7):
    """the head cluster (every shape on a head bone, the eyes) scaled f about the neck joint, and headScale with it"""
    o = pivot or neck_end(d)
    g = fv or [f, f, f]
    P = lambda p: [o[i] + (p[i] - o[i]) * g[i] for i in range(3)]
    for s in shapes(d):
        if region(s) == "head": map_shape(s, P, f, [r * 1 for r in g])
    e = d["sculpt"].get("eyes")
    if e:
        for k in ("at", "from"): e[k] = P(e[k])
        e["r"] *= f
    if pivot is None:
        d["headScale"] = (d.get("headScale") or (frame_hs if d.get("use") else 1)) * f
    return d

def tail_arc(d, start, R, a0, a1, r1, r2, n=None, sway=None, speed=None):
    """the rig's tail: an arc from `start` (its root) of radius R, angles a0 -> a1 (radians, the circle's centre found)"""
    c = [start[0] - R * math.cos(a0), start[1] - R * math.sin(a0)]
    T = d.setdefault("tail", {}); T.update({"c": c, "R": R, "a0": a0, "a1": a1, "r1": r1, "r2": r2})
    if n: T["n"] = n
    if sway: T["sway"] = sway
    if speed: T["speed"] = speed
    return c

def arc_pts(d, prof, m=14, root_in=0.0):
    """points along the rig's tail arc, radius prof(t) (t 0 root .. 1 tip); root_in: the first point pushed forward into the rump"""
    T = d["tail"]; c, R, a0, a1 = T["c"], T["R"], T["a0"], T["a1"]
    out = []
    for i in range(m):
        t = i / (m - 1); a = a0 + (a1 - a0) * t
        x, y = c[0] + R * math.cos(a), c[1] + R * math.sin(a)
        if i == 0 and root_in:
            x += root_in * math.sin(a0) * (1 if a1 < a0 else -1)
        out.append([round(x, 4), round(y, 4), 0, round(prof(t), 4)])
    return out

def tail_sweep(d, prof, m=14, keep_id="tail", **kw):
    """the tail as one sweep shape along the rig's arc (replacing every tail-bone shape); kw: the sweep's other keys"""
    d["sculpt"]["shape"] = [s for s in shapes(d) if region(s) != "tail"]
    if isinstance(d["sculpt"].get("keep"), list): d["sculpt"]["keep"] = [k for k in d["sculpt"]["keep"] if not k.startswith("tail")]
    s = {"id": keep_id, "type": "sweep", "bones": ["tail"], "pts": arc_pts(d, prof, m), **kw}
    shapes(d).append(s); return s

def nonrot_ell(id, c, r, color, bone=None, **kw):
    s = {"id": id, "type": "ell", "c": c, "r": r, "color": color, **kw}
    if bone: s["bone"] = bone
    return s

def paint(id, c, r, color, kc, bone=None, **kw):
    s = {"id": id, "type": "ell", "op": "paint", "c": c, "r": r, "kc": kc, "color": color, **kw}
    if bone: s["bone"] = bone
    return s

def check(path):
    r = subprocess.run(["node", os.path.join(CHERE, "check.mjs"), path], capture_output=True, text=True)
    print((r.stdout + r.stderr).strip()[-1500:])
    return "ERROR" not in r.stdout

FACE = """(() => { const B = __assets.assetBox(); const c = B.getCenter(B.min.clone());
  const h = %f, at = B.min.clone(), eye = B.min.clone(); at.set(c.x, %f, %f);
  if (%r === 'face') eye.set(at.x + h * 1.5, at.y + h * .3, at.z + h * 1.4); else eye.set(at.x + h * 2.6, at.y + h * .1, at.z - h * .1);
  __assets.nav.lookAt(eye, at); return 1; })()"""
def shot(path, name, views="side,q,head,front", sub="", head=None, hc=(0, 0.5, 0.5)):
    """cshot views, plus 'face' and 'faceside': the head close up (head: its size in metres, else a third of the height)"""
    out = OUT + sub
    os.makedirs(out, exist_ok=True)
    vs = [v for v in views.split(",") if not v.startswith("face")]
    extra = [{"js": FACE % (head or 0.25, hc[1], hc[0], v), "wait": 700, "shot": out + f"{name}_{v}.png"} for v in views.split(",") if v.startswith("face")]
    r = subprocess.run([sys.executable, os.path.join(CHERE, "..", "..", "dozen", "cshot.py"), path, name, out, ",".join(vs), "--extra", json.dumps(extra)], capture_output=True, text=True, timeout=1800)
    for line in (r.stdout + r.stderr).splitlines():
        if "error" in line.lower() or "js ->" in line: print(line[:300])
    return [out + f"{name}_{v}.png" for v in views.split(",")]

def run(path, name, d, views="side,q,front,rear", head=None):
    """save, check in node, and (with --shot) render; --sheet makes a contact sheet of the views"""
    save(path, d)
    ok = check("creatures/" + path)
    if ok and "--shot" in sys.argv:
        e = d["sculpt"]["eyes"]; hc = [(e["from"][0] + e["at"][0]) / 2 + 0.15 * (head or 0.25), e["from"][1]]
        fs = shot("creatures/" + path, name, views + ",face,faceside", head=head, hc=hc)
        fs, faces = fs[:-2], fs[-2:]
        subprocess.run([sys.executable, os.path.join(CHERE, "sheet.py"), OUT + name + "_sheet.png"] + fs)
        subprocess.run([sys.executable, os.path.join(CHERE, "sheet.py"), OUT + name + "_faces.png"] + faces)

def snout(d, f, x0=None, fy=1.0, fz=1.0):
    """the face in front of x0 (default: the eyes) stretched f along x (and fy, fz about the face's own line) -- a longer muzzle"""
    e = d["sculpt"]["eyes"]
    x0 = e["at"][0] if x0 is None else x0
    yc = e["from"][1]
    def P(p):
        if p[0] <= x0: return p
        return [x0 + (p[0] - x0) * f, yc + (p[1] - yc) * (1 + (fy - 1) * min(1, (p[0] - x0) / 0.05)), p[2] * (1 + (fz - 1) * min(1, (p[0] - x0) / 0.05))]
    for s in shapes(d):
        if region(s) == "head": map_shape(s, P)
    for k in ("muzzle", "nose"):
        v = d.get(k)
        if isinstance(v, list): v[0] = x0 + (v[0] - x0) * f if v[0] > x0 else v[0]

def shorten(d, SX):
    """the trunk SX as long along x about the middle of the legs: legs move whole with their hips, the head with the neck's end"""
    mid = (d["legs"]["front"][0] + d["legs"]["hind"][0]) / 2
    ne = d["neck"][3]; dxh = (mid + (ne - mid) * SX) - ne
    short = lambda p: [mid + (p[0] - mid) * SX, p[1], p[2]]
    for s in shapes(d):
        reg = region(s)
        if reg == "head": map_shape(s, lambda p: [p[0] + dxh, p[1], p[2]])
        elif reg in ("fore", "hind"):
            hx = d["legs"]["front" if reg == "fore" else "hind"][0]; dx = (mid + (hx - mid) * SX) - hx
            map_shape(s, lambda p, dx=dx: [p[0] + dx, p[1], p[2]])
        else: map_shape(s, short, 1.0, [SX ** 0.5, 1, 1])
    for k in ("rear", "front"): d[k][0] = mid + (d[k][0] - mid) * SX; d[k][3] *= SX
    n = d["neck"]; n[0] = mid + (n[0] - mid) * SX; n[3] = mid + (n[3] - mid) * SX
    for k in ("head", "muzzle", "nose", "eyes"):
        if isinstance(d.get(k), list):
            d[k][0] += dxh
            if k == "muzzle" and len(d[k]) == 8: d[k][3] += dxh
    d["ears"][0] += dxh; d["ears"][3] += dxh
    for k in ("front", "hind"): d["legs"][k][0] = mid + (d["legs"][k][0] - mid) * SX
    for k in ("at", "from"): d["sculpt"]["eyes"][k][0] += dxh
    if isinstance(d.get("tail"), dict) and "c" in d["tail"]: d["tail"]["c"][0] = mid + (d["tail"]["c"][0] - mid) * SX

def ear_fin(d, fx=1.0, fy=1.0, fz=1.0, dy=0.0, dz=0.0, **kw):
    """the ear fins scaled about their root's middle (fx, fy, fz) and moved; kw written over (colours ...)"""
    for s in shapes(d):
        if s.get("type") == "fin" and s.get("id", "").startswith("ear"):
            c0 = [sum(p[i] for p in s["root"]) / len(s["root"]) for i in range(3)]
            map_shape(s, lambda p: [c0[0] + (p[0] - c0[0]) * fx, c0[1] + (p[1] - c0[1]) * fy + dy, c0[2] + (p[2] - c0[2]) * fz + dz], (fx * fy * fz) ** (1 / 3))
            s.update(kw)

# ---- (2026-12-19, mammalsA) aprim.py's round cupped `fin` ear, here so a carnivore script need not import the primate lib
def round_ear(id, rm, out, up, L, W, color, inner, bone="head", cup=0.45, face=None, tip=0.6, n=17, thick=None, rimW=None, mirror=True):
    """a primate's ear: a rounded `fin` sheet, its root centre rm on the skull, standing out along `out` (unit-ish),
    `up` its root line's direction; L its reach, W its half-width (round when W ~ L); tip<1 rounds the top"""
    def nz(a): l = math.sqrt(sum(x * x for x in a)) or 1; return [x / l for x in a]
    u, v = nz(up), nz(out)
    P = lambda a, b: [round(rm[i] + u[i] * a + v[i] * b, 4) for i in range(3)]
    edge = []
    for k in range(n):
        t = math.pi * k / (n - 1)
        a = W * math.cos(t); b = L * math.sin(t) ** tip
        edge.append(P(a, b))
    root = [P(W * 0.75, 0), P(-W * 0.75, 0)]
    s = {"id": id, "type": "fin", "bone": bone, "root": root, "edge": edge, "thick": thick or max(0.001, L * 0.04), "slope": 0.3,
         "face": face or nz([v[0] * 0.3 + 1, 0, v[2]]), "cup": cup, "color": color, "inner": inner, "innerRim": rimW or W * 0.22,
         "fair": {"r": W * 0.25, "sink": 3}}
    if mirror: s["mirror"] = True
    return s

