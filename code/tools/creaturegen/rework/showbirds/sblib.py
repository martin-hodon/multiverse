# sblib.py -- the helpers of rework/showbirds/showbirds.py (the show-offs: crests, capes, painted bills and bare heads,
#   2026-12-20). It IMPORTS rework/ratites/ratlib.py (and through it rework/bigbirds/bblib.py: make / finish / horn_bill,
#   P, chainx, spots, plumes; ratlib's bplumes, nowing, hair, hair_pats, flat_crown) rather than copying them, and adds:
#     fan_crest  -- a fan of single feathers standing in the head's midline, each its own angle and length, optionally
#                   the peacock's `train` outline (a bare shaft opening into a broad tip): the crowned pigeon's lace fan,
#                   the cardinal's and the palm cockatoo's crests, the golden pheasant's silky crest laid back
#     disc       -- a laterally flattened ellipsoid of the head's own (field) stuff: the cock-of-the-rock's disc crest
#     cape       -- a ruff of feathers rooted round the neck, hanging back over the nape and shoulders: the golden
#                   pheasant's barred tippet (any ruffed bird's: a ruff's, a lady Amherst's, a bustard's display)
#     lumps      -- fleshy knobs (field ellipsoids) on the head: a king vulture's caruncle, the stork's yellow wattles
#     bill_band  -- after the bill is made horns: a SLEEVE of another colour over part of each mandible (the engine's
#                   horn has one colour fading to a tip colour, so a band across a bill is a short horn just proud of it):
#                   the saddle-billed stork's black band (a toucan's, a puffin's, a hornbill's bands)
#     parrot_finish -- the parrot's bill finished as rework/ratites/ratites.py does the kakapo's (bills.chain, then
#                   review.parrotbill's profile scaled by the bill's size)
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "ratites"))
from ratlib import *                 # (make, finish, P, chainx, spots, plumes, bplumes, nowing, hair, hair_pats, flat_crown, nb, pal, fea, row, ell ...)
from ratlib import _rot, T_, CG
from newbirds import parrot_bill


def fan_crest(id, hc, hr, roots, angs, lens, w, col, tip, curve=0., outline="flight", seed=31, roll=0., zo=0., n=None, lift=0., tips=None, **kw):
    """a fan of single feathers in the head's midline (rows in the head's untilted M frame, bone head): each from
       roots[i] = (x, y) RELATIVE to the head's centre (units of the bird) at angs[i] degrees back from straight up
       (negative: leaning forward), lens[i] long, w wide (units, or a list). roll (deg): each blade turned from facing
       the side toward facing forward, the fan doubled a hair apart (zo) -- a fan that is thin from the front reads as one
       blade, a rolled one as a crest of feathers. tips: (f0, colour, width) -- each feather's end from f0 of its length
       laid over in a broad round blade of that colour (a crowned pigeon's white spatulas: a fade from root to tip would
       whiten the whole fan). Returns extra(B, M, R, u)"""
    def ex(B, M, R, u):
        rows = []; tr = []; ph = math.radians(roll)
        for i, (r0, a, Ln) in enumerate(zip(roots, angs, lens)):
            d = [-math.sin(math.radians(a)), math.cos(math.radians(a))]
            p0 = [hc[0] + r0[0], hc[1] + r0[1], zo]
            upv = [round(math.sin(ph) * d[1], 4), round(-math.sin(ph) * d[0], 4), round(math.cos(ph), 4)]
            ww = w[i] if isinstance(w, (list, tuple)) else w
            rows.append(row(M(p0), M([p0[0] + d[0] * Ln, p0[1] + d[1] * Ln, zo]), round(ww * u, 4), up=upv))
            if tips:
                f0 = tips[0]; tr.append(row(M([p0[0] + d[0] * Ln * f0, p0[1] + d[1] * Ln * f0, zo]), M([p0[0] + d[0] * Ln * 1.02, p0[1] + d[1] * Ln * 1.02, zo]), round(tips[2] * u, 4), up=upv))
        kw_ = dict(kw); cam = kw_.pop("camber", 0)
        out = [fea(id, rows, n or len(rows), col, tip, outline=outline, bone="head", camber=cam, curve=curve, seed=seed,
                   mirror=bool(roll or zo), **({"lift": round(lift * u, 5)} if lift else {}), **kw_)]
        if tips:   # (same seed and count: each tip on its own feather)
            out.append(fea(id + "T", tr, n or len(tr), tips[1], tips[1], outline="round", bone="head", camber=0, curve=0, seed=seed, mirror=bool(roll or zo),
                           lift=round(.0006 * u, 5), layer=True))
        return out
    return ex


def disc(id, hc, at, r, col, k=.01, kc=.004, rot=0, when=None):
    """a disc of the head's own stuff (a field ellipsoid, bone head) at `at` from the head's centre, radii r (units),
       pitched rot degrees: the cock-of-the-rock's compressed fan of a crest"""
    def ex(B, M, R, u):
        q = ell(id, M([hc[0] + at[0], hc[1] + at[1], 0]), R(r), col, k=k * u, kc=kc * u, bone="head", rot=[0, 0, rot] if rot else None)
        return [dict(q, when=when) if when else q]
    return ex


def cape(id, c0, R0, n_side, ang, lens, w, col, tip, down=(-.55, -1.), out=.35, bone="neck2", seed=61, curve=.12, **kw):
    """a ruff of feathers round the neck (rows in the untilted M frame): roots on a half ring of radius R0 (units) about
       c0 (x, y) -- from the nape's midline (0 deg) round to `ang` degrees on each side (mirrored) -- each hanging along
       `down` (x, y) and `out` sideways by how far round it sits, lens[i] long, w wide, its face turned out from the
       neck (so it lies on it); curve bends the tips in onto the shoulders. Returns extra(B, M, R, u)"""
    def ex(B, M, R, u):
        rows = []
        for i in range(n_side):
            a = math.radians(ang * i / max(1, n_side - 1))
            p0 = [c0[0] - R0 * math.cos(a), c0[1], R0 * math.sin(a)]
            dd = nrm([down[0] * math.cos(a) * .9 + .1 * down[0], down[1], out * math.sin(a)])
            Ln = lens[i] if isinstance(lens, (list, tuple)) else lens
            to = [p0[0] + dd[0] * Ln, p0[1] + dd[1] * Ln, p0[2] + dd[2] * Ln]
            upv = nrm([-math.cos(a) * .9, .25, math.sin(a)])
            rows.append(row(M(p0), M(to), round(w * u, 4), up=[round(v, 4) for v in upv]))
        return [fea(id, rows, kw.pop("n", n_side * 2), col, tip, outline=kw.pop("outline", "round"), bone=bone, mirror=True, camber=kw.pop("camber", .08), curve=curve, seed=seed, **kw)]
    return ex


def lumps(pre, hc, pts, col, k=.004, kc=.002, when=None, bone="head", mirror=False):
    """fleshy knobs on the head (field ellipsoids, bone head): pts = [(dx, dy, dz, rx, ry, rz[, rot]), ...] from the head's
       centre (units): a caruncle, a wattle"""
    def ex(B, M, R, u):
        out = []
        for i, p in enumerate(pts):
            q = ell("%s%d" % (pre, i), M([hc[0] + p[0], hc[1] + p[1], p[2]]), R(list(p[3:6])), col, k=k * u, kc=kc * u, bone=bone,
                    rot=[0, 0, p[6]] if len(p) > 6 else None, mirror=mirror and abs(p[2]) > 1e-6)
            out.append(dict(q, when=when) if when else q)
        return out
    return ex


def bill_band(name, f0, f1, col, grow=1.06, ids=("upperBill", "lowerBill")):
    """after finish(): a SLEEVE of `col` over each mandible from f0 to f1 of its length (arc share), `grow` times its
       width and depth, its far end closing to a point within the mandible just past f1 -- a band across the bill. The
       sleeves are written after their mandibles (ids + 'Band'); a second run rebuilds them"""
    sys.path.insert(0, CG + "/sharp")
    from shp import load, save
    sp_ = "birds/" + name; txt, d = load(sp_); sh = [s for s in d["sculpt"]["shape"] if not s.get("id", "").endswith("Band")]
    out = []
    for s in sh:
        out.append(s)
        if s.get("type") != "horn" or s.get("id") not in ids: continue
        P_ = s["pts"]; S = [0.]
        for a, b in zip(P_, P_[1:]): S.append(S[-1] + math.dist(a[:3], b[:3]))
        Lt = S[-1]
        def at(f):
            s_ = f * Lt; i = max(0, min(len(P_) - 2, next((j for j in range(len(S) - 1) if S[j + 1] >= s_), len(S) - 2)))
            t = (s_ - S[i]) / ((S[i + 1] - S[i]) or 1e-9); a, b = P_[i], P_[i + 1]
            return [a[k] + (b[k] - a[k]) * t for k in range(5)]
        pts = []
        for f in [f0 + (f1 - f0) * j / 4 for j in range(5)]:
            p = at(f); pts.append([round(p[0], 5), round(p[1], 5), round(p[2], 5), round(p[3] * grow, 5), p[4]])
        e1 = at(min(.999, f1 + .03)); e2 = at(min(.999, f1 + .06))
        pts += [[round(e1[0], 5), round(e1[1], 5), round(e1[2], 5), round(e1[3] * .8, 5), e1[4]], [round(e2[0], 5), round(e2[1], 5), round(e2[2], 5), 0.0, e2[4]]]
        b = {k: v for k, v in s.items() if k not in ("pts", "tip", "tipAt", "fair")}
        b.update(id=s["id"] + "Band", pts=pts, color=col)
        out.append(b)
    save(sp_, out, txt)


def parrot_finish(name, Rm):
    """the parrot's bill made horns as ratites.py does the kakapo's: its ellipsoid chain made two horns (bills.chain),
       then review.parrotbill's cockatiel profile scaled to this bill (Rm: the bill circle's radius, metres)"""
    cwd = os.getcwd(); os.chdir(CG + "/sharp")
    import bills, review
    bills.chain("birds/" + name, "upperBill", "lowerBill", every=1, extra_lower=["lowerBill"])
    k = Rm / (.027 * .32); review.parrotbill("birds/" + name, .183 * k, .235 * k, .18 * k, .227 * k, 1.1, 0.9)
    os.chdir(cwd)


def cross_tips(name, f0=.45, side=.5, lift=.35):
    """after the bill is made horns: the CROSSED TIPS of a crossbill -- from f0 of each mandible's length on, the upper's
       points carried to one side and down past the lower, the lower's to the other side and up past the upper (side /
       lift: fractions of the mandible's root radius at its tip, growing as ((f - f0) / (1 - f0)) ** 2). Run once on the
       freshly made bill (showbirds.py rebuilds the asset whole first)"""
    sys.path.insert(0, CG + "/sharp")
    from shp import load, save
    sp_ = "birds/" + name; txt, d = load(sp_); sh = d["sculpt"]["shape"]
    U = next(s for s in sh if s.get("id") == "upperBill"); Lw = next(s for s in sh if s.get("id") == "lowerBill")
    R0 = max(U["pts"][0][3], Lw["pts"][0][3])
    for s, sz, sy in ((U, 1, -1), (Lw, -1, 1)):
        P0 = s["pts"]; S = [0.]
        for a, b in zip(P0, P0[1:]): S.append(S[-1] + math.dist(a[:3], b[:3]))
        out = []
        for p, s_ in zip(P0, S):
            f = s_ / S[-1]; g = max(0., (f - f0) / (1 - f0)) ** 2
            out.append([round(p[0], 5), round(p[1] + sy * lift * R0 * g, 5), round(p[2] + sz * side * R0 * g, 5)] + p[3:])
        s["pts"] = out
    save(sp_, sh, txt)


def streamers(Ln, w, col, tip, gap=.006, n=2, outline="flight", drop=0., seed=71):
    """post(): the long central tail STREAMERS of a tropicbird (a paradise flycatcher's, a long-tailed widow's): n narrow
       feathers rooted where the tail fan's middle rows are, running on along the fan's middle line to Ln (units) from
       the root, w wide, a hair apart (gap, units) and dropping `drop` (units) by their tips; on the tail's bone, so they
       swing with it"""
    def post(B, M, R, u, sh):
        tf = next(q for q in sh if q.get("type") == "feathers" and q.get("id") == "tail")
        rs = tf["rows"]; m = rs[len(rs) // 2]; a, t = m["at"], m["to"]
        d = nrm([t[i] - a[i] for i in range(3)])
        rows = []
        for s in (-1, 1):
            a_ = [a[0], a[1], a[2] + s * gap * u * .5]
            rows.append(row([round(v, 4) for v in a_], [round(a_[0] + d[0] * Ln * u, 4), round(a_[1] + d[1] * Ln * u - drop * u, 4), round(a_[2] + s * gap * u, 4)], round(w * u, 4), up=tf.get("up")))
        q = fea("streamer", rows, n, col, tip, outline=outline, camber=.05, curve=.02, seed=seed, layer=True)
        if tf.get("bone"): q["bone"] = tf["bone"]
        return [q]
    return post


def tail_lowered(f=.7, drop=.4, close=.3, base="cock", when="hen"):
    """post(): a displaying cock's raised fan gated `base`, and the hen's tail -- the same rows laid back and down (each from
       its root along (-1, -drop, its spread x close), f as long) gated `when`: a grouse's, a turkey's display tail"""
    def post(B, M, R, u, sh):
        out = []
        for q in sh:
            if q.get("type") == "feathers" and q.get("id") in ("tail", "tailB", "tailU"):
                q["when"] = base
                if q["id"] != "tail": continue
                t = json.loads(json.dumps(q)); t["id"] = "tailH"; t["when"] = when
                for r_ in t["rows"]:
                    a, b = r_["at"], r_["to"]; Ln = math.dist(a, b); dz = (b[2] - a[2]) / (Ln or 1)
                    d = nrm([-1, -drop, dz * close]); r_["to"] = [round(a[i] + d[i] * Ln * f, 4) for i in range(3)]
                    r_["up"] = [0, 1, 0]
                t["up"] = [0, 1, 0]
                out.append(t)
        return out
    return post


def display_fan(id, root, n_rows, span, Ln, w, col, tip, lean=-.3, n=None, outline="flight", seed=73, **kw):
    """extra(): a DISPLAY FAN raised behind the rump -- n_rows guide feathers from `root` (units, the tilted body frame B)
       in the vertical plane across the bird, from straight up through +-span/2 degrees to each side, each leaning `lean`
       back (x per unit), Ln long (a number or a list, centre to sides), w wide, the blades facing back: a sage-grouse's
       spiky fan, a turkey's, a peacock's train raised (nb.py's tail fans out flat, along the trunk)"""
    def ex(B, M, R, u):
        r0 = B(root); rows = []
        for i in range(n_rows):
            th = math.radians(-span / 2 + span * i / max(1, n_rows - 1))
            d = nrm([lean, math.cos(th), math.sin(th)])
            L_ = Ln[i] if isinstance(Ln, (list, tuple)) else Ln
            rows.append(row(r0, [round(r0[k] + d[k] * L_ * u, 4) for k in range(3)], round(w * u, 4), up=[1, 0, 0]))
        return [fea(id, rows, n or n_rows * 2, col, tip, outline=outline, seed=seed, **kw)]
    return ex
