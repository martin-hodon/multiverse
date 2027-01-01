# l3lib.py (2026-12-20, code/tools/creaturegen/rework/living3/): helpers for the third "living" group of NEW species (jaguar,
# rabbit, house mouse, sea lion, tarsier, monarch, Atlas moth). The group libs it builds on are IMPORTED, not copied:
# small/slib.py (the small-mammal quadruped template), carn/clib.py (reshaping a carnivore by region) and
# winged/wlib.py (the winged insects). This file only holds what those do not:
#   shot(path, name, views)    cshot.py into this group's render folder (one browser at a time; foreground)
#   check(path)                the node build check (check.mjs: shape count, box)
#   index(path, dirn)          the species listed in assets/index.json (rept.index_add, under the shared lock)
import sys, os, subprocess, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
CG = os.path.normpath(os.path.join(HERE, "..", ".."))
REPO = os.path.normpath(os.path.join(CG, "../..", ".."))
OUT = "/home/martin/store/apps/multiverse/temp/shots/species2/living3/"

def check(path):
    r = subprocess.run(["node", "--import", os.path.join(CG, "reg.mjs"), os.path.join(HERE, "check.mjs"), path], capture_output=True, text=True, cwd=REPO)
    out = (r.stdout + r.stderr).strip(); print(out[-1500:])
    return "ERROR" not in out

def index(path, dirn):
    cmd = ("import sys; sys.path.insert(0,'code/tools/creaturegen/prehistoric'); import rept; "
           f"rept.index_add([{path!r}], {dirn!r})")
    subprocess.run(["flock", "/home/martin/store/apps/multiverse/temp/index.lock", "python3", "-c", cmd], cwd=REPO, check=True)

def shot(path, name, views="side,q,head", dress=None, out=OUT):
    os.makedirs(out, exist_ok=True)
    args = ["timeout", "600", "python3", os.path.join(CG, "dozen", "cshot.py"), path, name, out, views]
    if dress: args += ["--dress", json.dumps(dress)]
    r = subprocess.run(args, capture_output=True, text=True, cwd=REPO)
    print(r.stdout[-2500:]); print(r.stderr[-1500:])

# ---- the small-mammal template (small/slib.py), listed in the index BEFORE its joints are read (t_joints.mjs finds a
# species through assets/index.json: a new one must be listed once its rig file exists)
sys.path.insert(0, os.path.join(HERE, "..", "small"))
import slib   # noqa: E402

def build_quad(name, P, cols, extra_fn=None, about="", coats=None, mesh=None, shade=None, extra=None, scx=None, dirn="mammals"):
    R, _, _ = slib.quad(P)
    slib.save_rig(name, R, cols) if dirn == "mammals" else None
    index(f"creatures/{dirn}/{name}", f"creatures/{dirn}/")
    J = slib.joints(name)
    R, S, eyes = slib.quad(P, J)
    if extra_fn: S += extra_fn(J, R, eyes)
    slib.finish(name, R, cols, S, eyes, about, coats=coats, mesh=mesh, shade=shade if shade is not None else {"back": 0.9, "belly": 1.12, "on": "@body"},
                extra=extra, scx=scx, path=f"{dirn}/{name}")
    return J, R, S

FACE = """(() => { const B = __assets.assetBox(); const at = B.min.clone(), eye = B.min.clone(); const h = %f;
  at.set(%f, %f, %f); eye.set(at.x + h * %f, at.y + h * %f, at.z + h * %f); __assets.nav.lookAt(eye, at); return 1; })()"""
def face(path, name, hx, hy, h, views="", look=(1.3, 0.3, 1.6), side=(2.4, 0.15, 0.7), dress=None, out=OUT):
    """HEAD CLOSE-UPS: `name`_face (front three-quarter) and `name`_faceside, the camera h metres-ish off the head at
    model (hx, hy) (the viewer: model x is its z, the animal's left its +x); plus any cshot views"""
    os.makedirs(out, exist_ok=True)
    extra = [{"js": FACE % (h, 0.0, hy, hx, *look), "wait": 700, "shot": out + f"{name}_face.png"},
             {"js": FACE % (h, 0.0, hy, hx, *side), "wait": 700, "shot": out + f"{name}_faceside.png"}]
    args = ["timeout", "600", "python3", os.path.join(CG, "dozen", "cshot.py"), path, name, out, views or "side", "--extra", json.dumps(extra)]
    if dress: args += ["--dress", json.dumps(dress)]
    r = subprocess.run(args, capture_output=True, text=True, cwd=REPO)
    print("\n".join(l for l in r.stdout.splitlines() if "error" in l.lower() or "exception" in l.lower())[-2000:])

# ---- a big cat's ROSETTES as dabs (herps/dabs.py), on a trunk's straight axis ------------------------------------------
def rosette_dabs(M, rng, x_lo, x_hi, R0, u_rng=(0.05, 0.42), gap=0.092, size=0.036, inner=(1, 1, 2, 2, 3), skip=None,
                 ring="@black", fill="@rosin", dot="@black", tries=4000):
    """ROSETTES laid by a Dabs M (axis_fn: a straight trunk axis along x), mirrored side for side: centres dart-thrown on
    (x, u) -- u metres round the skin from the spine, R0 the girth radius turning u into phi -- at least `gap` apart; each a
    `fill` patch, a broken ring of 4-6 `ring` blotches laid along it, and `inner` (a choice of counts) `dot` spots inside
    (a jaguar's; inner=(0,) for a leopard's empty ones). skip(x, u) -> True leaves a place bare (where a ray grazes a leg).
    Smaller toward the axis's ends and low on the flank. Returns the centres."""
    cs = []
    for _ in range(tries):
        x = rng.uniform(x_lo, x_hi); u = rng.uniform(*u_rng)
        if skip and skip(x, u): continue
        if all(math.hypot(x - a, u - b) > gap for a, b in cs): cs.append((x, u))
    SP = math.degrees(1 / R0)
    def mark(x, u, la, lr, rot, col): M.spot(x, u * SP, la, lr, col, rot=rot, mirror=True)
    for x, u in cs:
        f = 1.0 - 0.25 * max(0.0, (u - 0.3) / 0.12) - 0.2 * max(0.0, (x_lo + 0.15 - x) / 0.15) - 0.25 * max(0.0, (x - x_hi + 0.2) / 0.2)
        rr = size * f * rng.uniform(0.85, 1.15)
        mark(x, u, rr * 0.95, rr * 0.85, rng.uniform(0, 180), fill)
        n = rng.choice((4, 5, 5, 6)); a0 = rng.uniform(0, 2 * math.pi)
        for j in range(n):
            a = a0 + 2 * math.pi * j / n + rng.uniform(-0.25, 0.25)
            # (rot: the skin's sense is phi's, the other way round from (x, u)'s)
            mark(x + rr * math.cos(a), u + rr * math.sin(a), rr * rng.uniform(0.45, 0.62), rr * rng.uniform(0.3, 0.4), -(math.degrees(a) + 90), ring)
        for j in range(rng.choice(inner)):
            b = rng.uniform(0, 2 * math.pi); q = rng.uniform(0, 0.35) * rr; sr = rr * rng.uniform(0.17, 0.26)
            mark(x + q * math.cos(b), u + q * math.sin(b), sr, sr * 0.85, rng.uniform(0, 180), dot)
    return cs

def lean_panels(b, big=20, small=8):
    """WING PAINTING PANELS MESHED LEANER (2026-12-21, the triangle budget): a butterfly's upperside painting is laid on its
    wing as thin `fin` sheets (the foreP / hindP brushes, winged/wlib.py sheet: n 20 rim samples x 3 rows each, ~270
    triangles a panel; a monarch's 142 were 38k of its 71k near). Flat on a flat wing the rows draw nothing: 2 of them;
    and the small panels -- the dots and the vein slivers, 8 rim points or fewer -- `small` rim samples (8: sharp.js's
    least). The big cells keep `big` rim samples. On builder b's fin shapes foreP0.. / hindP0.. before its save bundles them."""
    import re
    for s in b.shapes:
        if s.get("type") == "fin" and re.match(r"^(fore|hind)P\d+$", s.get("id", "")):
            s.update({"n": small, "across": 2} if len(s["edge"]) <= 8 else {"n": big, "across": 2})
