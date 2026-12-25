# ratlib.py -- the helpers of rework/ratites/ratites.py (the flightless giants and two eagles, 2026-12-20). It IMPORTS
#   rework/bigbirds/bblib.py (nb.py's standing body plan driven species by species, the bill made two `horn` mandibles
#   after: make / finish / horn_bill, paint marks P, chainx, spots, plumes) rather than copying it, and adds what these
#   birds share:
#     bplumes  -- a bunch of single feathers rooted on the BODY (its tilted frame): a dodo's curly tail tuft, a rhea's
#                 drooping wing plumes, a moa's rump shag
#     nowing   -- post(): every trace of a wing and the tail fan taken away (the moa: no wing bones at all)
#     hair     -- the hair-like "double feather" coat of the ratites as nb.py's `coat` quills (emu, moa, kiwi style)
#     hair_pats-- the body shapes that grow it
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "bigbirds"))
from bblib import *          # (make, finish, P, chainx, spots, grid_dirs, plumes, nb, nbwing, pal, fea, row, ell, ...)
from bblib import _rot, T_, CG


def bplumes(id, roots, dirs, lens, w, col, tip, n=None, mirror=True, up=None, curve=0., camber=.04, outline="flight", seed=31, bone="body", **kw):
    """single feathers rooted on the BODY: `roots` in the trunk's own frame (units, tilted with it as nb.py's B does),
       each along its `dirs` (the trunk's frame too, so a tuft keeps its set when the tilt changes) for `lens` units,
       `w` wide (units, or a list). up: the blades' face normal (world, default: the side). Returns extra(B, M, R, u)"""
    def ex(B, M, R, u):
        rows = []
        for i, (r0, d, Ln) in enumerate(zip(roots, dirs, lens)):
            a = B(list(r0)); dn = nrm(d); q = _rot(dn, T_[0]); q = [q[0], q[1], dn[2]]
            to = [round(a[k] + q[k] * Ln * u, 4) for k in range(3)]
            ww = w[i] if isinstance(w, (list, tuple)) else w
            rows.append(row(a, to, round(ww * u, 4), up=up))
        return [fea(id, rows, n or len(rows), col, tip, outline=outline, bone=bone, mirror=mirror, camber=camber, curve=curve, seed=seed, **kw)]
    return ex


def nowing(keep_tail=False):
    """post(): no wing at all -- the folded wing's feather tracts, its pad and tip taken away (the moa had no wing bones;
       nb.py's flightless plan still lays a fold), and the tail fan unless keep_tail"""
    gone = {"prim", "sec", "tert", "cov", "gcov", "pcov"} | (set() if keep_tail else {"tail", "tailB", "tailU"})
    def post(B, M, R, u, sh):
        sh[:] = [q for q in sh if not (q.get("type") == "feathers" and q.get("id") in gone) and q.get("id") not in ("wing", "wingTip", "wingRim")]
        return []
    return post


def hair(tip, base, darkTip, length=.16, gap=.03, r=.005, drop=.6, vary=.35, dark=.45):
    """the ratites' hair-like coat (each feather's two loose shafts): nb.py's `coat` quills, long, drooping, parted on the
       back -- emu.json's numbers by default; length/gap/r in metres"""
    return {"gap": gap, "len": length, "r": r, "sides": 3, "lean": .95, "vary": vary, "skirt": -.7, "drop": drop, "face": .55, "rise": .25,
            "tip": tip, "base": base, "dark": dark, "darkTip": darkTip, "hold": .5}


def hair_pats(*extra):
    """the body shapes that grow the hair coat (nb.py's shape ids), and any more"""
    return {k_: {"coat": True} for k_ in ("trunk", "back", "rump", "breast", "belly", "vent", "thigh") + tuple(extra)}


def flat_crown(ky=.5, dy=-.2):
    """post(): the crown's swelling over the skull flattened (its height x ky, lowered dy of it): a long, flat-topped
       head whose culmen runs on from the forehead -- a terror bird's, not a vulture's dome"""
    def post(B, M, R, u, sh):
        for q in sh:
            if q.get("id") == "crown" and q.get("type") == "ell":
                q["c"][1] = round(q["c"][1] + q["r"][1] * dy, 4); q["r"][1] = round(q["r"][1] * ky, 4)
        return []
    return post


from newbirds import parrot_bill, owl_face, OWLF
def owlf_(s, **over):
    """the tawny owl's face sizes (newbirds.OWLF, metres) scaled by s (bigbirds.py's owlf, which is not importable
       without running that script's module): a kakapo's owl-like disc"""
    def sc(v): return [sc(x) for x in v] if isinstance(v, list) else v * s
    F = {k: (v if k == "rimA" else sc(v)) for k, v in OWLF.items()}
    F.update(over); return F
