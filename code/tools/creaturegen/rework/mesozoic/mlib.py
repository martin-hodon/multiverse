# mlib.py (2026-12-20) -- helpers for the MESOZOIC group (rework/mesozoic/): Spinosaurus, Brachiosaurus,
# Quetzalcoatlus, Archaeopteryx, Kentrosaurus (assets/creatures/dinosaurs) and Mosasaurus, the ichthyosaur
# (assets/creatures/sea). Each species' script loads its nearest existing asset (dozen/dlib.py load: allosaurus,
# diplodocus, pteranodon, velociraptor, stegosaurus, monitor, dolphin), reshapes it into its own animal and writes the
# file whole (dlib.save): re-running reproduces it. Imported, not copied: dozen/dlib.py (load, scale_def, shape, over,
# drop, add, move, grow, recolor, save), prehistoric/plib.py probe (the body field of a definition given as a file).
#
#   shift(d, dx, dy, keep)       every rig field and shape moved (shapes whose id matches `keep` left: the legs)
#   squash_legs(d, f, ids)       a biped's / quadruped's hind leg shapes made f as tall (y about the ground)
#   back_line(d, xs, ...)        where rays straight down meet the body's top at those x (probe.mjs): a sail's root
#   SAIL: sail_fin(root, heights, ...) a skin sail / dorsal fin / paddle crest as ONE `fin` sheet standing on a root line,
#         its outline the root lifted by a height profile (the Spinosaurus's sail and tail crests, the ichthyosaur's
#         dorsal, the mosasaur's tail lobe; could serve a Dimetrodon-type sail, a basilisk's or a newt's crest, a
#         sailfin lizard)
#   cone_teeth(...)              a row of straight conical teeth (horns) along a jaw line, alternating sizes
#   paddle(...), tail_fin(...)   a flipper / a two-lobed tail fin as one `fin` sheet (mosasaur, ichthyosaur, Anomalocaris)
#   feathers_move(d, dx, dy, dz)   every `feathers` shape's rows moved at once (dlib.scale_def/move handle rows since 2026-12-21)
#   tail_fringe(...)             feathers down both sides of a tail (Archaeopteryx, Gallimimus, Therizinosaurus)
#   tilt(d, C, deg, skip)        pitch a body about C in the side plane, legs left upright (Therizinosaurus' upright torso)
import json, math, os, sys, copy, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
CG = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(CG, "dozen"))
sys.path.insert(0, os.path.join(CG, "prehistoric"))
os.environ.setdefault("PREHIST_TMP", "/home/martin/store/apps/multiverse/temp/shots/species2/mesozoic")
from dlib import load, save, scale_def, stretch, shapes, shape, has, ids, drop, over, add, move, grow, recolor, colours   # noqa
import plib   # noqa
REPO = "/home/martin/store/apps/multiverse/"
SHOTS = "/home/martin/store/apps/multiverse/temp/shots/species2/mesozoic"

def r4(v):
    if isinstance(v, float): return round(v, 4)
    if isinstance(v, list): return [r4(x) for x in v]
    if isinstance(v, dict): return {k: r4(x) for k, x in v.items()}
    return v

# ---- moving things ---------------------------------------------------------------------------------------------------
def _mv(p, dx, dy, n=3):
    q = list(p)
    if n >= 1: q[0] += dx
    if n >= 2: q[1] += dy
    return q

def shift(d, dx=0.0, dy=0.0, keep=None, rig=True):
    """every shape (and, rig=True, the rig's fields: rear, front, neck, head, eyes, tail arc, extras, the sculpt's eyes)
    moved by dx, dy; shapes whose id matches the regex `keep` stay"""
    for s in shapes(d):
        if keep and re.search(keep, s.get("id", "")): continue
        move(d, s["id"], dx, dy, 0)
    e = d["sculpt"].get("eyes")
    if e:
        for k in ("at", "from"): e[k] = _mv(e[k], dx, dy)
    if not rig: return
    for k in ("rear", "front", "head", "eyes"):
        if isinstance(d.get(k), list): d[k] = _mv(d[k], dx, dy)
    if isinstance(d.get("neck"), list):
        n = d["neck"]; d["neck"] = _mv(n[:3], dx, dy) + _mv(n[3:6], dx, dy) + n[6:]
    T = d.get("tail")
    if isinstance(T, dict) and "c" in T: T["c"] = [T["c"][0] + dx, T["c"][1] + dy]
    for x in d.get("extras", []) or []:
        for k in ("from", "to", "at"):
            if k in x: x[k] = _mv(x[k], dx, dy)
        if "ell" in x: x["ell"] = _mv(x["ell"][:3], dx, dy) + x["ell"][3:]
        if isinstance(x.get("arc"), dict) and "c" in x["arc"]: x["arc"]["c"] = [x["arc"]["c"][0] + dx, x["arc"]["c"][1] + dy]

def squash_y(s, f, y0=0.0):
    """one shape made f as tall about height y0 (its points and its vertical radii; cones' and tubes' radii kept)"""
    Y = lambda p: [p[0], y0 + (p[1] - y0) * f] + list(p[2:])
    for k in ("c", "a", "b"):
        if k in s and isinstance(s[k], list) and isinstance(s[k][0], (int, float)): s[k] = Y(s[k])
    if "pts" in s: s["pts"] = [Y(p) for p in s["pts"]]
    for k in ("root", "edge"):
        if k in s: s[k] = [Y(p) for p in s[k]]
    if s.get("type") in ("ell", "box") and isinstance(s.get("r"), list) and not s.get("rot"): s["r"] = [s["r"][0], s["r"][1] * (0.5 + 0.5 * f), s["r"][2]]

def squash_legs(d, f, pat):
    """the leg shapes (ids matching `pat`) f as tall about the ground, and the rig's hind hips with them"""
    for i in ids(d, pat): squash_y(shape(d, i), f)
    L = d["legs"]
    L["hind"] = [L["hind"][0], L["hind"][1] * f, L["hind"][2], L["hind"][3] * f]

def along(d, pat, o, f):
    """shapes matching `pat` stretched f from point o (x and y only: a neck or tail drawn out); radii kept"""
    P = lambda p: [o[0] + (p[0] - o[0]) * f, o[1] + (p[1] - o[1]) * f] + list(p[2:])
    for i in ids(d, pat):
        s = shape(d, i)
        for k in ("c", "a", "b"):
            if k in s and isinstance(s[k], list) and isinstance(s[k][0], (int, float)): s[k] = P(s[k])
        if "pts" in s: s["pts"] = [P(p) for p in s["pts"]]
        for k in ("root", "edge"):
            if k in s: s[k] = [P(p) for p in s[k]]

# ---- the body's skin -------------------------------------------------------------------------------------------------
def probe_rays(d, rays, exclude=()):
    return plib.probe(d, {"rays": rays, "exclude": list(exclude)})["hits"]

def back_line(d, xs, z=0.0, top=12.0, bottom=-2.0, exclude=(), down=True):
    """[x, y, z] where a ray from above (down=True) or below comes into the body at each x"""
    rays = [[[x, top, z], [x, bottom, z]] if down else [[x, bottom, z], [x, top, z]] for x in xs]
    return probe_rays(d, rays, exclude)

# ---- SAIL: a skin sail / crest / dorsal fin as one fin sheet ------------------------------------------------------
def sail_fin(id, root, heights, bone="body", lean=0.0, color="@sail", tip=None, tipAt=0.6, thick=0.05, slope=0.3,
             fair=0.04, pat=None, n=None, across=None, sink=0.0, rim=None, rootBone=None, scallop=0.0, down=False, square=(False, False), **kw):
    """ONE `fin` standing on a ROOT line (points [x, y, z] along the back, front to back) -- its edge each root point
    lifted heights[i] (straight up, or down with down=True: a keel under a tail), leaned `lean` metres back per metre of
    height; `scallop` dips the rim between the points (a sail over spines). The edge runs from the root's first point
    over the top to its last, as sharp.js wants (first and last edge points meet the root's ends)."""
    sg = -1 if down else 1
    edge = []
    m = len(root)
    for i, (p, h) in enumerate(zip(root, heights)):
        if h <= 0 and 0 < i < m - 1: h = 0.01
        edge.append([p[0] - lean * h, p[1] + sg * h, p[2], 1.0])
        if scallop and i < m - 1:
            q, h2 = root[i + 1], heights[i + 1]
            hm = (h + h2) / 2 * (1 - scallop)
            edge.append([(p[0] + q[0]) / 2 - lean * hm, (p[1] + q[1]) / 2 + sg * hm, p[2], 1.0])
    # the ends: the first and last edge points ON the root's ends (lifted a hair)
    # (square=(start, end): that end cut off straight up from the root -- where it meets another sheet on another bone)
    e0 = [root[0][0], root[0][1] + sg * 0.002, root[0][2], 1.0]; e1 = [root[-1][0], root[-1][1] + sg * 0.002, root[-1][2], 1.0]
    if square[0]: edge[0][0] = root[0][0]; edge.insert(0, e0)
    else: edge[0] = e0
    if square[1]: edge[-1][0] = root[-1][0]; edge.append(e1)
    else: edge[-1] = e1
    f = {"id": id, "type": "fin", "bone": bone, "root": [list(p[:3]) for p in root], "edge": edge, "thick": thick, "slope": slope,
         "color": color}
    if fair: f["fair"] = {"r": fair, "rows": 3}
    if tip: f["tip"] = tip; f["tipAt"] = tipAt
    if pat: f["pat"] = pat
    if n: f["n"] = n
    if across: f["across"] = across
    if rim: f["rim"] = rim
    if rootBone: f["rootBone"] = rootBone
    f.update(kw)
    return r4(f)

def cone_teeth(prefix, line, n, length, r, bone="head", down=True, color="#e6dcc0", lean=0.0, big=(), splay=0.0, z=None):
    """n straight conical teeth (horns) along a jaw `line` (a function t -> [x, y, z] of the jaw's edge, t 0 back -> 1
    front), each `length` long (x 1.5 for indices in `big`), pointing down (or up) and leaning `lean` forward, mirrored"""
    out = []
    for i in range(n):
        t = (i + 0.5) / n
        p = line(t); L = length * (1.5 if i in big else 1.0); rr = r * (1.35 if i in big else 1.0)
        sg = -1 if down else 1
        a = [p[0] - 0.15 * L * lean, p[1] - sg * 0.25 * L, p[2]]
        tipp = [p[0] + lean * L, p[1] + sg * L, p[2] + splay * L]
        pts = []
        for k in range(5):
            u = k / 4
            pts.append([a[0] + (tipp[0] - a[0]) * u, a[1] + (tipp[1] - a[1]) * u, a[2] + (tipp[2] - a[2]) * u, rr * (1 - u) ** 0.85 if k < 4 else 0.0])
        out.append(r4({"id": f"{prefix}{i}", "type": "horn", "bone": bone, "pts": pts, "color": color, "mirror": True}))
    return out

def check(names):
    r = subprocess.run(["node", "--import", "../../reg.mjs", "check.mjs"] + names, cwd=HERE, capture_output=True, text=True)
    print(r.stdout[-3000:], r.stderr[-2000:])

def index(path, prefix):
    r = subprocess.run(["flock", "/home/martin/store/apps/multiverse/temp/index.lock", "python3", "-c",
                        "import sys; sys.path.insert(0,'code/tools/creaturegen/prehistoric'); import rept; rept.index_add([%r], %r)" % (path, prefix)],
                       cwd=REPO, capture_output=True, text=True)
    if r.returncode: print(r.stderr)

def shot(path, name, views="side,q,head", head=None, dress=None):
    """cshot.py views, and with head=(x, y, size) (the head's middle in the asset's own frame, metres) two true head
    close-ups of our own -- NAME_headc.png (front three-quarter) and NAME_heads.png (side) -- framed on it"""
    os.makedirs(SHOTS, exist_ok=True)
    args = ["timeout", "600", "python3", "code/tools/creaturegen/dozen/cshot.py", path, name, SHOTS, views]
    if head:
        x, y, L = head; ex = []
        for tag, e in (("headc", (L * 1.5, y + L * 0.35, x + L * 1.6)), ("heads", (L * 2.4, y + L * 0.1, x))):
            js = ("(() => { const B = __assets.assetBox(); const at = B.min.clone().set(0, %f, %f); const eye = B.min.clone().set(%f, %f, %f);"
                  " __assets.nav.lookAt(eye, at); return 1; })()") % (y, x, e[0], e[1], e[2])
            ex.append({"js": js, "wait": 900, "shot": os.path.join(SHOTS, f"{name}_{tag}.png")})
        args += ["--extra", json.dumps(ex)]
    if dress: args += ["--dress", json.dumps(dress)]
    r = subprocess.run(args, cwd=REPO, capture_output=True, text=True)
    print(r.stdout[-3000:], r.stderr[-1500:])

# ---- FLIPPERS AND TAIL FINS (the sea reptiles) -----------------------------------------------------------------------
def _bez(p0, p1, p2, n):
    return [[(1 - t) ** 2 * p0[k] + 2 * (1 - t) * t * p1[k] + t * t * p2[k] for k in range(3)] for t in [i / n for i in range(1, n)]]

def paddle(id, a, b, tip, width, bone, color="@body", tip_color=None, thick=0.03, n=7, fair=None, **kw):
    """a FLIPPER as one `fin` sheet: its root a -> b along the body (a the leading end), its outline a long leaf out to
    `tip` -- the leading edge bowed out `width` ahead of the line, the trailing edge `width` behind it (shares of the
    length are taken care of: the leaf widest a third of the way out). Mirrored. (The mosasaur's and ichthyosaur's
    paddles; could serve a plesiosaur, a sea turtle, a sea lion's fore flipper.)"""
    L = [tip[k] - (a[k] + b[k]) / 2 for k in range(3)]
    ln_ = math.sqrt(sum(v * v for v in L)) or 1
    # 'ahead': square to the flipper's axis in the plane holding the root line
    rl = [a[k] - b[k] for k in range(3)]
    dot_ = sum(rl[k] * L[k] for k in range(3)) / ln_ ** 2
    ah = [rl[k] - dot_ * L[k] for k in range(3)]; al = math.sqrt(sum(v * v for v in ah)) or 1; ah = [v / al for v in ah]
    m = lambda s, w: [(a[k] + b[k]) / 2 + L[k] * s + ah[k] * w for k in range(3)]
    lead = _bez(a, m(0.3, width * 1.15), tip, n)
    trail = _bez(tip, m(0.45, -width * 1.0), b, n)
    edge = [[round(v, 4) for v in p] + [1.6] for p in lead] + [[round(v, 4) for v in tip] + [1.0]] + [[round(v, 4) for v in p] + [1.0] for p in trail]
    f = {"id": id, "type": "fin", "bone": bone, "root": [[round(v, 4) for v in a], [round(v, 4) for v in b]], "edge": edge, "corners": [len(lead)],
         "thick": thick, "slope": 0.25, "grid": "flow", "color": color, "mirror": True}
    if tip_color: f["tip"] = tip_color; f["tipAt"] = 0.55
    if fair: f["fair"] = {"r": fair, "rows": 3}
    f.update(kw)
    return f

def tail_fin(id, top, bot, up_tip, notch, lo_tip, bone, color="@body", tip_color=None, thick=0.03, n=6, fair=None, **kw):
    """a VERTICAL TWO-LOBED TAIL FIN as one `fin`: its root the vertical line top -> bot through the tail stock, the edge
    out from the top along the upper lobe's leading edge to `up_tip`, in along its trailing edge to the `notch`, out to
    the lower lobe's tip `lo_tip` and back along its leading edge to the root's bottom (an ichthyosaur's crescent, a
    mosasaur's hypocercal fin, a shark's; corners at the tips and the notch)"""
    def bow(p, q, out):
        mid = [(p[k] + q[k]) / 2 for k in range(3)]
        d_ = [q[k] - p[k] for k in range(3)]; nn = [-d_[1], d_[0], 0.0]; l_ = math.sqrt(nn[0] ** 2 + nn[1] ** 2) or 1
        return [mid[0] + nn[0] / l_ * out, mid[1] + nn[1] / l_ * out, mid[2]]
    s1 = _bez(top, bow(top, up_tip, -0.12 * math.dist(top, up_tip)), up_tip, n)          # (the upper leading edge, bowed forward-up)
    s2 = _bez(up_tip, bow(up_tip, notch, -0.18 * math.dist(up_tip, notch)), notch, n)     # (its trailing edge, concave: the crescent)
    s3 = _bez(notch, bow(notch, lo_tip, -0.18 * math.dist(notch, lo_tip)), lo_tip, n)
    s4 = _bez(lo_tip, bow(lo_tip, bot, -0.12 * math.dist(lo_tip, bot)), bot, n)
    E = lambda ps, b_: [[round(v, 4) for v in p] + [b_] for p in ps]
    edge = E([top], 1.4)[:0] + E(s1, 1.6) + E([up_tip], 1.0) + E(s2, 1.0) + E([notch], 1.0) + E(s3, 1.0) + E([lo_tip], 1.0) + E(s4, 1.6)
    c1 = len(s1); c2 = c1 + 1 + len(s2); c3 = c2 + 1 + len(s3)
    f = {"id": id, "type": "fin", "bone": bone, "root": [[round(v, 4) for v in top], [round(v, 4) for v in bot]], "edge": edge, "corners": [c1, c2, c3],
         "thick": thick, "slope": 0.25, "grid": "flow", "color": color}
    if tip_color: f["tip"] = tip_color; f["tipAt"] = 0.6
    if fair: f["fair"] = {"r": fair, "rows": 3}
    f.update(kw)
    return f

# ---- FEATHERS at scale --------------------------------------------------------------------------------------------
def feathers_move(d, dx=0.0, dy=0.0, dz=0.0, only=None):
    """every `feathers` shape's rows moved at once (dlib.move moves one shape's, by id). (mlib's feathers_scale is gone:
    dlib.scale_def scales the rows itself since 2026-12-21 -- scaling them again would double it)"""
    for q in shapes(d):
        if q.get("type") != "feathers" or (only and not re.search(only, q["id"])): continue
        for r in q["rows"]:
            for k in ("at", "to"):
                if isinstance(r.get(k), list) and isinstance(r[k][0], (int, float)): r[k] = [r[k][0] + dx, r[k][1] + dy, r[k][2] + dz] + r[k][3:]

def tail_fringe(id, tp, TL, rows, color="@tail", tip=None, n=12, droop=0.25, up=(0.0, 1.0, 0.0), bone=None):
    """FEATHERS DOWN BOTH SIDES OF A TAIL: two `feathers` shapes (one a side -- a mirrored feathers shape turns its blades
    on edge), rows = [(s, length, w)] along the tail (tp(s) -> [x, y] on its axis, s 0..TL), each feather out sideways
    and back, drooping `droop` of its length (Archaeopteryx's frond; a feathered dinosaur's tail; a bird's long tail)"""
    out = []
    for side, sg in (("L", 1), ("R", -1)):
        rr = []
        for s_, L, w in rows:
            p = tp(s_); q = tp(min(TL, s_ + L * 0.7))
            ux, uy = q[0] - p[0], q[1] - p[1]; m = math.hypot(ux, uy) or 1; ux, uy = ux / m, uy / m
            to = [p[0] + ux * L * 0.7, p[1] + uy * L * 0.7 - droop * L * 0.7, sg * L * 0.7]
            r = {"at": [round(p[0], 4), round(p[1], 4), round(0.003 * sg, 4)], "to": [round(v, 4) for v in to], "w": w, "up": list(up)}
            if bone: r["bone"] = bone
            rr.append(r)
        out.append({"id": id + side, "type": "feathers", "rows": rr, "n": n, "outline": "round", "up": list(up), "camber": 0.05, "curve": -0.05,
                    "seed": 11 if sg > 0 else 12, "color": color, "tip": tip or color, "jitter": 0.15, "vary": 0.15})
    return out

def tilt(d, C, deg, skip=None):
    """PITCH a body about C = [x, y] by deg (nose up when positive), in the side plane: every shape's points (c, a, b,
    pts), an ell's/box's rot about z, every `feathers` row's at/to, the sculpt eyes -- except shapes whose id matches the
    regex `skip` (the legs, which stay upright). Bones' part offsets are not touched: re-place those that must follow.
    (Therizinosaurus' upright torso; could raise a bear or a kangaroo, or level a too-upright bird.)"""
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
    def R(p): x, y = p[0] - C[0], p[1] - C[1]; return [round(C[0] + x * ca - y * sa, 5), round(C[1] + x * sa + y * ca, 5)] + list(p[2:])
    for q in shapes(d):
        if skip and re.search(skip, q["id"]): continue
        for k in ("c", "a", "b"):
            if isinstance(q.get(k), list): q[k] = R(q[k])
        if "pts" in q and q["pts"] and isinstance(q["pts"][0], list): q["pts"] = [R(p) for p in q["pts"]]
        if q.get("type") in ("ell", "box") and "c" in q:
            r = list(q.get("rot", [0, 0, 0])); r[2] = r[2] + deg; q["rot"] = r
        if q.get("type") == "feathers":
            for r in q["rows"]:
                for k in ("at", "to"):
                    if isinstance(r.get(k), list) and isinstance(r[k][0], (int, float)): r[k] = R(r[k])
    ey = d["sculpt"].get("eyes")
    if ey:
        for k in ("at", "from"):
            if isinstance(ey.get(k), list) and isinstance(ey[k][0], (int, float)): ey[k] = R(ey[k])
    return R
