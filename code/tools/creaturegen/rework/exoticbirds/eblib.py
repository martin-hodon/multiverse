# eblib.py -- a copy of rework/bigbirds/bblib.py (the helpers of exotic.py), copied so edits there never move these birds:
#   species by species, and each bill afterwards made the engine's two-mandible `horn`s DRAWN from the species' own
#   numbers (its width and depth along it, its taper, a hooked tip, a coloured tip, a rounded end) instead of traced off
#   the field tubes nb.py lays. Also: paint marks, a crest/tuft of feathers anywhere on the head, a fan of tail feathers
#   in any plane, spots of paint over the body. Copied from (not importing) rework/passerines/ where they overlap, so the
#   other modeller's edits there never move these birds.
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); CG = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [CG + "/birds", CG + "/sharp"]
import nb, nbwing
from nb import pal, _rot
from bg import fea, row, add, nrm, ell, tube, cone, sph, field, sub, lerp
from newbirds import PAD, M_, SMALL, MED, BIG, NOTRACT, crest, both

ROOT = "/home/martin/store/apps/multiverse/"
BILL = {}   # name -> (bill spec, L)
T_ = [0]    # (the current bird's tilt)

def P(*a, **o):
    """a mark that is PAINT (colour only, no lump): nb.py's marks tuple with op paint"""
    o.setdefault("op", "paint"); o.setdefault("k", .004); o.setdefault("kc", .003); return tuple(a) + (o,)

def chainx(*fs):
    """several extra(B, M, R, u[, sh]) as one (each sees the shapes the earlier ones made)"""
    def ex(B, M, R, u, sh):
        out = []
        for f in fs:
            if f is None: continue
            out += f(B, M, R, u, sh + out) if f.__code__.co_argcount == 5 else f(B, M, R, u)
        return out
    return ex

def spots(pre, centre, radii, dirs, r, col, bone="body", asp=1.0):
    """round dabs of paint on the body: from `centre` (body units, tilted with the trunk) along each of `dirs` (the
       body's own frame, scaled by `radii`) out to the skin; mirrored when off the midline"""
    def ex(B, M, R, u, sh):
        out = []
        for i, d in enumerate(dirs):
            dd = [d[0] * radii[0], d[1] * radii[1], d[2] * radii[2]]
            frm = B([centre[0], centre[1], 0]); q = _rot(dd, T_[0]); q = [q[0], q[1], dd[2]]
            rr = (r[i] if isinstance(r, (list, tuple)) else r) * u
            out.append(nbwing.paint(sh, "%s%d" % (pre, i), frm, q, rr * asp, rr, rr * .9, col, bone=bone, k=rr * .2, kc=rr * .25, mirror=abs(d[2]) > .05))
        return out
    return ex

def grid_dirs(n_az, n_el, az=(-80, 80), el=(-60, 60), jit=0.0, seed=1, side_only=True):
    """directions over the body for spots(): a jittered grid in azimuth (round the body from the front, deg) and
       elevation (deg); side_only: only the +z half (spots() mirrors them)"""
    import random
    rg = random.Random(seed); out = []
    for i in range(n_az):
        for j in range(n_el):
            a = math.radians(az[0] + (az[1] - az[0]) * (i + .5 + rg.uniform(-jit, jit)) / n_az)
            e = math.radians(el[0] + (el[1] - el[0]) * (j + .5 + rg.uniform(-jit, jit)) / n_el)
            v = [math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * abs(math.sin(a)) if side_only else math.cos(e) * math.sin(a)]
            out.append(v)
    return out

def plumes(id, roots, dirs, lens, w, col, tip, n=None, bone="head", mirror=True, up=None, curve=0., camber=.04, outline="flight", seed=31, **kw):
    """a tuft of single feathers (an ear tuft, a nape crest, a whisker plume): rows from `roots` (in the head's M frame,
       units) along `dirs` for `lens` (units), `w` wide (units). Returns extra(B, M, R, u)"""
    def ex(B, M, R, u):
        rows = []
        for i, (r0, d, Ln) in enumerate(zip(roots, dirs, lens)):
            dn = nrm(d); to = [r0[0] + dn[0] * Ln, r0[1] + dn[1] * Ln, r0[2] + dn[2] * Ln]
            ww = w[i] if isinstance(w, (list, tuple)) else w
            rows.append(row(M(list(r0)), M(to), round(ww * u, 4), up=up))
        return [fea(id, rows, n or len(rows), col, tip, outline=outline, bone=bone, mirror=mirror, camber=camber, curve=curve, seed=seed, **kw)]
    return ex

def make(name, about, L, c, bill, **kw):
    """nb.bird with the bill to be made horns after (finish)"""
    T_[0] = kw.get("tilt", 20)
    bl = dict(bill); BILL[name] = (bl, L)
    nbbill = {k: v for k, v in bl.items() if k in ("len", "r", "droop", "curve", "depth", "baseX", "baseY", "gape")}
    nbbill.setdefault("depth", 1.0); nbbill.setdefault("curve", 0)
    kw["bill"] = dict(nbbill, hook=0)
    kw.setdefault("coats", [{"name": name.replace("-", " ")}])
    return nb.bird(name, about, L, c, **kw)

def horn_bill(name, b, L):
    """the bill as the engine's two mandibles DRAWN from the species' numbers: the commissure from the bill's root along
       `droop`, curving `curve` more toward the tip; the upper a dome above it, the lower below; widths (wK x r) and depths
       (upK / loK x r x depth) tapering as (1 - f) ** prof to `tipW` of the root's; hook: the upper's end turned down past
       the lower's tip (units of L); rnd: the end rounded (a broad bill's); tip / tipAt: the upper's (and lower's) tip
       colour; the roots sunk into the face"""
    import bills
    from sharp2 import replace
    sp_ = "birds/" + name
    txt, d = bills.load(sp_); sh = d["sculpt"]["shape"]
    old = [s for s in sh if s.get("id") in ("upperBill", "lowerBill")]
    ids = [s["id"] for s in old]; u = L
    U0 = next(s for s in old if s["id"] == "upperBill"); L0 = next(s for s in old if s["id"] == "lowerBill")
    r, dep = b["r"], b.get("depth", 1.0)
    p0 = U0["pts"][0]
    base = [p0[0] + b.get("dx", 0) * u, p0[1] - r * .25 * dep * u + b.get("dy", 0) * u]
    Ln = b["len"] * u; prof = b.get("prof", 1.0); lt = b.get("lowTip", .94); tw = b.get("tipW", .1)
    w0, hu0, hl0 = r * u * b.get("wK", .85), r * u * dep * b.get("upK", .72), r * u * dep * b.get("loK", .5)
    wprof = b.get("wprof", prof)
    def cm(f):
        a = math.radians(-(b["droop"] + b.get("curve", 0) * f * f)); return [base[0] + math.cos(a) * Ln * f, base[1] + math.sin(a) * Ln * f, 0.0]
    def nrm_(f):
        a = math.radians(-(b["droop"] + b.get("curve", 0) * f * f)); return [-math.sin(a), math.cos(a), 0.0]
    def side(fs, h0, sgn, tipf, hump=0.0):
        out = []
        for f in fs:
            g = min(1.0, f / tipf)
            kw_ = max(tw, (1 - g) ** wprof) if g < 1 else 0; kh = max(tw, (1 - g) ** prof) if g < 1 else 0
            kh *= 1 + hump * math.sin(math.pi * min(1, g / .8))
            w = max(w0 * kw_, .0004); h = max(h0 * kh, .0004)
            c = cm(f); n = nrm_(f); c = [c[i] + n[i] * sgn * .0003 for i in range(3)]
            out.append(c + [w, round(max(.25, min(4.0, h / w)), 3)])
        out[-1][3] = 0.0
        return out
    fu = b.get("fu", [0, .12, .3, .5, .7, .86, 1.0]); fl = [f * lt for f in fu]
    up, lo = side(fu, hu0, 1, 1.0, b.get("hump", 0)), side(fl, hl0, -1, lt)
    hk = b.get("hook", 0)
    if hk:   # (the upper's end carried on thick, then turned down over the lower's tip to a point)
        hr_ = b.get("hookR", .3)
        up[-1][3] = max(w0 * hr_ * .7, .0008); e = up[-1]; t = nrm(sub(cm(1.0), cm(.9))); n = nrm_(1.0)
        ah = e[4]
        up += [[e[0] + t[0] * hk * u * .35 - n[0] * hk * u * .35, e[1] + t[1] * hk * u * .35 - n[1] * hk * u * .35, 0.0, max(w0 * hr_ * .5, .0006), ah],
               [e[0] + t[0] * hk * u * .4 - n[0] * hk * u * .8, e[1] + t[1] * hk * u * .4 - n[1] * hk * u * .8, 0.0, max(w0 * hr_ * .28, .0004), ah],
               [e[0] + t[0] * hk * u * .22 - n[0] * hk * u * 1.15, e[1] + t[1] * hk * u * .22 - n[1] * hk * u * 1.15, 0.0, 0.0, ah]]
    if b.get("rnd"):
        up = bills.roundend(up[:-1] + [up[-1]], b["rnd"]); lo = bills.roundend(lo, b["rnd"])
    def make_(o):
        hu, hl = bills.bill_horns(sp_, dict(U0, id="upperBill"), dict(L0, id="lowerBill"), up, lo, ids)
        hu["color"] = b.get("col", "@bill"); hl["color"] = b.get("colLo", "@billLo")
        for h in (hu, hl): h.pop("tip", None); h.pop("tipAt", None)
        if b.get("tip"):
            hu["tip"] = b["tip"]; hu["tipAt"] = b.get("tipAt", .8)
            hl["tip"] = b.get("tipLo", b["tip"]); hl["tipAt"] = b.get("tipAtLo", b.get("tipAt", .8))
        return [hu, hl]
    replace(sp_, ids, make_)

def finish(name):
    if name in BILL:
        b, L = BILL[name]; horn_bill(name, b, L)
