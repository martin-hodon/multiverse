# soft.py (2026-11-21): the SOFT BODIES on insectlib.py's soft plan -- caterpillar, grub, earthworm, slug, snail,
# leech: one smooth sweep along a chain of bones that carries a wave down the body. `python3 soft.py [names]` (none: all)
# writes assets/creatures/others/<name>.json whole and lists it in assets/index.json (Others). Body lengths as ever
# (x forward, y up, z left, the body 1 long).
import sys, math
sys.path.insert(0, __import__("os").path.dirname(__file__))
from insectlib import *

SPECIES = {}
def species(f): SPECIES[f.__name__.replace("_", "-")] = f; return f
TAIL = " Written whole by code/tools/creaturegen/rework/insects/soft.py on insectlib.py (one smooth body on a chain of bones that ripples as it crawls)."

def wavy(x0, x1, y, amp, n=9, k=1.0, zf=None):
    """a gently S-bent path along x (head x0 first) at height y"""
    return [[x0 + (x1 - x0) * i / (n - 1), y, amp * math.sin(k * math.pi * i / (n - 1)) if zf is None else zf(i / (n - 1))] for i in range(n)]

# ---------------------------------------------------------------------------------------------------------------------
# CATERPILLAR (the monarch caterpillar, Danaus plexippus, 4.5 cm): a plump smooth tube ringed BLACK, YELLOW and WHITE on
# every segment; a small striped head; three pairs of short black true legs behind it, four pairs of stubby prolegs mid-
# body and a pair at the tail; two black filaments at the front and two at the back. Coats: the cabbage white's (grey-
# green, a yellow line, no filaments) and the swallowtail's (green, black bands spotted orange).
@species
def caterpillar():
    b = Bug("caterpillar", .045, {"body": "#f2f0e6", "b1": "#141414", "b2": "#f0c61a", "head": "#f0f0e6", "leg": "#141414", "pro": "#2a2a2a",
                                  "fil": "#121212"},
            "A monarch caterpillar (Danaus plexippus), 4.5 cm long: a plump smooth tube ringed black, yellow and white on every segment; a "
            "small round head striped the same; three pairs of short black true legs behind it, four pairs of stubby prolegs mid-body and a "
            "pair at the tail end; two long black filaments at the front and a shorter two at the back. It crawls by a wave running forward "
            "along its prolegs. Coats: the large white's caterpillar (grey-green speckled, a yellow line along its back and sides) and the "
            "swallowtail's (green, each segment banded black spotted orange)." + TAIL,
            coats=[{"name": "monarch"},
                   {"name": "large white", "params": {"filaments": False}, "body": "#8a9a5a", "b1": "#2a2a1a", "b2": "#e0c840", "head": "#5a6a3a", "pro": "#6a7a4a"},
                   {"name": "swallowtail", "params": {"filaments": False}, "body": "#7ac24a", "b1": "#141414", "b2": "#e8741a", "head": "#6ab040", "pro": "#6ab040"}],
            params={"filaments": True}, legLen=.08, tris=(12000, 3000))
    R = .06
    # (2026-12-19 motion review: the wave 5 -> 2.5 degrees a segment -- chained down twelve segments the heave lifted
    #  the middle prolegs clear of the ground)
    names = b.chain(wavy(.42, -.46, R, .03, 9), 12, wave=("z", 2.5, 1.2, -.6), r=R)
    b.bone("head", "body", [.42, R, 0], {"shape": "sphere", "size": {"r": .05}}, anim={"axis": "y", "deg": 10, "speed": .4, "phase": 0})
    b.head_at, b.head_r = [.47, .055, 0], .07
    bands = []
    for s in range(11):   # each segment: a black ring, a yellow, a black, the white between
        a = .04 + s * .085
        bands += [[a, a + .014, "@b1"], [a + .024, a + .046, "@b2"], [a + .056, a + .07, "@b1"]]
    b.soft("body", [(0, R * .7, 1), (.06, R * .95, 1), (.15, R, 1), (.8, R, 1), (.95, R * .8, 1), (1, R * .4, 1)], "@body", bands=bands, k=.01, wet=.35)
    b.ell("head", [.47, .055, 0], [.04, .045, .042], "@b1", k=.01, bone="head", wet=.4)
    for i, (x, col) in enumerate(((.455, "@b2"), (.485, "@body"))):   # the face: black, ringed white and yellow (the hood's arcs)
        b.S(f"headRing{i}", "ell", c=[x, .055, 0], r=[.008, .05, .046], k=0, kc=.003, color=col, op="paint", bone="head")
    for i in range(3):   # true legs: short, black, pointed
        p = b.chain_pt(.11 + .045 * i, 120)
        q = b.horn(f"trueLeg{i}", [p + [.012], add(p, [0, -1, .3], .03) + [.009], add(p, [.15, -1, .25], .045) + [0]], "@leg", bone=names[1 + i // 2], mirror=True, sides=5)
    for i, t in enumerate((.38, .46, .54, .62, .96)):   # prolegs: stubs, the last pair at the tail
        p = b.chain_pt(t, 125)
        seg = names[min(len(names) - 1, int(t * (len(names) - 1) + .5))]
        b.ell(f"proleg{i}", add(p, [0, -1, 0], .015), [.018, .025, .016], "@pro", k=.01, bone=seg, mirror=True)
    for nm, t, ln, bn in (("filF", .2, .2, names[2]), ("filB", .82, .1, names[9])):
        p = b.chain_pt(t, 60)
        q = b.horn(nm, [add(p, [0, -1, 0], .01) + [.008], p + [.007], add(p, [.4 if nm == "filF" else -.3, 1, .5], ln * .5) + [.005],
                        add(p, [.9 if nm == "filF" else -.8, .6, .7], ln) + [0]], "@fil", bone=bn, mirror=True, sides=5)
        q["when"] = "filaments"
    b.save()

# GRUB (the cockchafer grub, Melolontha melolontha, 4.5 cm): a fat soft C -- curled on its side, wrinkled cream-white,
# the swollen hind end grey-blue where the gut shows through; a hard ORANGE-BROWN head with dark jaws; three pairs of
# long hairy brown legs behind it; dark spiracle spots along its sides.
@species
def grub():
    b = Bug("grub", .045, {"body": "#eee6d2", "fold": "#d4c8ae", "gut": "#8a8c96", "head": "#c8782a", "mand": "#2a140a", "leg": "#b0702e", "spir": "#7a4a22"},
            "The cockchafer grub (Melolontha melolontha), 4.5 cm long: a fat soft C, curled on its side, wrinkled cream-white, the swollen "
            "hind end grey-blue where the gut shows through; a hard orange-brown head with dark jaws; three pairs of long, hairy, brownish legs "
            "behind it; a row of dark spiracle spots along each side. It lives three or four years underground eating roots. Coat: the stag "
            "beetle's grub (bigger, the end not blue)." + TAIL,
            coats=[{"name": "cockchafer grub"}, {"name": "stag beetle grub", "gut": "#d8ccb2", "head": "#d08a3a"}], legLen=.1, tris=(11000, 2800))
    R = .095
    # the C: an arc in the ground plane, head at one tip, lying with its back out
    arc = [[.32 * math.cos(math.radians(a)) - .02, R, .32 * math.sin(math.radians(a))] for a in [-75 + 290 * i / 10 for i in range(11)]]
    arc = [[p[2], p[1], -p[0]] for p in arc]   # (rotated: the head end forward)
    names = b.chain(arc, 10, wave=("y", 3, .5, .5), r=R)
    b.bone("head", "body", arc[0], {"shape": "sphere", "size": {"r": .06}}, anim={"axis": "y", "deg": 6, "speed": .3, "phase": 0})
    H = add(arc[0], nrm(sub(arc[0], arc[1])), .06)
    b.head_at, b.head_r = H, .1
    bands = [[.08 + .085 * s, .08 + .085 * s + .012, "@fold"] for s in range(10)] + [[.8, 1, "@gut"]]
    b.soft("body", [(0, R * .7, 1), (.12, R * .9, 1), (.6, R * 1.05, 1), (.85, R * 1.2, 1), (1, R * .9, 1)], "@body", bands=bands, k=.015, wet=.35, hair=.2)
    b.ell("head", H, [.06, .06, .07], "@head", k=.01, bone="head", wet=.5)
    d = nrm(sub(arc[0], arc[1]))
    side = nrm(cross(d, [0, 1, 0])); side = mul(side, -1) if side[2] < 0 else side
    for sg in (1,):
        b.horn("mandG", [add(add(H, d, .05), side, .025) + [.015], add(add(H, d, .08), side, .015) + [.012], add(add(H, d, .1), side, -.005) + [0]],
               "@mand", bone="head", mirror=False, sides=5)
        b.horn("mandG2", [add(add(H, d, .05), side, -.025) + [.015], add(add(H, d, .08), side, -.015) + [.012], add(add(H, d, .1), side, .005) + [0]],
               "@mand", bone="head", mirror=False, sides=5)
    for i in range(3):
        t = .1 + .06 * i
        for sg in (1, -1):
            p = b.chain_pt(t, 150 * sg)
            pts = [p + [.014], add(p, [0, -.6, 0], .06) + [.012], add(add(p, [0, -.6, 0], .06), d, .05) + [.009], add(add(p, [0, -1, 0], .08), d, .09) + [0]]
            b.horn(f"leg{i}{'LR'[sg < 0]}", pts, "@leg", bone=names[1], sides=5)
    for i in range(9):
        for sg in (1, -1):
            b.spot(f"spir{i}{'LR'[sg < 0]}", b.chain_pt(.13 + .085 * i, 80 * sg), .012, "@spir", bone=names[min(9, 1 + i)])
    b.save()

# EARTHWORM (Lumbricus terrestris, 15 cm): a long smooth ringed tube, pinkish brown, darker and redder at the front, the
# tail end flattened; the CLITELLUM -- a thick orange-pink saddle -- a third of the way back; a blunt pointed head
# end. It creeps by waves of contraction running back down the body.
@species
def earthworm():
    b = Bug("earthworm", .15, {"body": "#b87a6a", "front": "#8a4a46", "ring": "#9a6458", "clit": "#e0866a"},
            "The common earthworm (Lumbricus terrestris), 15 cm long and 7 mm thick: a long smooth ringed tube, pinkish brown, darker and "
            "redder at the front, the tail end flattened; the clitellum -- a thick orange-pink saddle over segments 32 to 37 -- a third of "
            "the way back; a blunt pointed head end. It creeps by waves of contraction running back down the body." + TAIL,
            coats=[{"name": "common earthworm"}, {"name": "brandling (striped)", "body": "#9a3a2a", "ring": "#e0a060", "front": "#7a2a1e", "clit": "#c86a4a"}],
            legLen=.03, tris=(9000, 2400), cell=1 / 400)
    R = .024
    path = wavy(.48, -.48, R, .08, 11, k=2.0)
    names = b.chain(path, 16, wave=("y", 7, 1.2, -.7), r=R)
    b.head_at, b.head_r = path[0], .05
    bands = [[0, .22, "@front"], [.27, .34, "@clit"]] + [[.02 + .024 * s, .02 + .024 * s + .005, "@ring"] for s in range(40) if not (.26 < .02 + .024 * s < .35)]
    b.soft("body", [(0, R * .5, 1), (.03, R * .85, 1), (.1, R, 1), (.27, R * 1.1, 1), (.34, R * 1.1, 1), (.38, R * .95, 1), (.85, R * .85, .8), (1, R * .55, .6)],
           "@body", bands=bands, k=.006, wet=.75)
    b.save()

# SLUG (the large red slug, Arion rufus, 12 cm): a long soft body on a flat SOLE fringed paler, the back finely
# wrinkled; a saddle-like MANTLE over the front third with the breathing pore on its right side; two long eye
# TENTACLES with black eyes at their tips and two short ones below; the tail rounded. Coats: the black slug, the leopard
# slug (grey, black-spotted mantle and back, param spots).
@species
def slug():
    b = Bug("slug", .12, {"body": "#c84a1e", "mantle": "#c0461c", "sole": "#e6b07a", "ridge": "#a83a16", "tent": "#a83a16", "eye": "#141010",
                          "pore": "#3a1408", "spot": "#1a1614"},
            "A large red slug (Arion rufus), 12 cm long: a long soft body gliding on a flat sole fringed paler, its back finely wrinkled in "
            "long ridges; a saddle-like mantle over the front third with the breathing pore on its right side; two long eye tentacles with "
            "black eyes at their tips and two short feelers below them; the tail rounded. Coats: the black slug (Arion ater), the leopard "
            "slug (Limax maximus: grey, black-spotted, a keel down the tail)." + TAIL,
            coats=[{"name": "red"}, {"name": "black", "body": "#1e1a18", "mantle": "#1e1a18", "ridge": "#0e0c0a", "tent": "#1e1a18", "sole": "#8a7a6a"},
                   {"name": "leopard slug", "params": {"spots": True}, "body": "#9a948a", "mantle": "#8e887e", "ridge": "#7a746a", "tent": "#6a645a", "sole": "#d8d0c4"}],
            params={"spots": False}, legLen=.04, tris=(11000, 2800), cell=1 / 300)
    R = .072
    path = wavy(.46, -.5, R * .8, .03, 9)
    names = b.chain(path, 12, wave=("y", 4, .5, -.5), r=R)
    b.bone("head", "body", path[0], {"shape": "sphere", "size": {"r": .04}}, anim={"axis": "y", "deg": 8, "speed": .3, "phase": 0})
    b.head_at, b.head_r = [.5, .06, 0], .1
    b.soft("body", [(0, R * .8, .9), (.08, R, .95), (.4, R * 1.05, 1.0), (.8, R * .85, .95), (.95, R * .55, .9), (1, R * .25, .9)], "@body", k=.01, wet=.8,
           bands=[[0, .05, "@tent"]])
    b.S("sole", "box", c=[0, -.5 + .012, 0], r=[.7, .5, .3], round=.01, op="sub", k=.01, color="@sole")
    mx = .22
    b.ell("mantle", [mx, R * .85, 0], [.16, .045, R * 1.08], "@mantle", k=.012, bone=names[2], wet=.8)
    b.spot("pore", [mx - .04, R * .9, -R * 1.05], .012, "@pore", bone=names[2])
    for j, f in enumerate((.25, .55, .8)):   # the ridges along the back behind the mantle
        L = [b.chain_pt(t, math.degrees(math.asin(f))) for t in [.42 + .5 * i / 8 for i in range(9)]]
        b.line(f"ridge{j}", L, .006, "@ridge", mirror=True, bone=names[6])
        b.line(f"ridgeR{j}", [[p[0], p[1], -p[2]] for p in L], .006, "@ridge", bone=names[6])
    for i, (t, a) in enumerate(((.5, 20), (.58, -35), (.66, 50), (.74, -10), (.6, 70), (.7, -65), (.82, 30), (.9, -40), (.45, -60))):
        q = b.spot(f"lspot{i}", b.chain_pt(t, a), .025, "@spot", bone=names[min(11, int(t * 11))]); q["when"] = "spots"
    for i, d in enumerate(((.3, .8, .4), (-.4, .7, .5), (.1, .9, -.6), (-.2, .8, -.3))):
        q = b.spot(f"mspot{i}", b.on_ell([mx, R * .85, 0], [.16, .045, R * 1.08], d), .02, "@spot", bone=names[2]); q["when"] = "spots"
    # tentacles: the upper two long, eyes at their tips; the lower two short
    for nm, base, tip, r, ln in (("eyeTent", [.47, .06, .02], [.6, .17, .06], .011, 1), ("feeler", [.49, .03, .025], [.55, .025, .05], .008, 0)):
        q = b.horn(nm, [base + [r * 1.3], lerp(base, tip, .5) + [r], tip + [r * .8], add(tip, nrm(sub(tip, base)), r * 1.2) + [0]], "@tent", bone="head", mirror=True, sides=6)
        if ln: b.sphere("eyeTip", add(tip, nrm(sub(tip, base)), r * .3), r * 1.1, "@eye", k=.002, bone="head", mirror=True)
    b.save()

# SNAIL (the garden snail, Cornu aspersum, shell 3.5 cm): a coiled SHELL of four and a half whorls, glossy, brown with
# darker spiral bands broken into flecks, carried on the back; the grey-brown wrinkled body gliding out in front of it
# on its sole, two long eye tentacles and two short feelers. Coats: the grove snail (Cepaea: yellow with five dark
# bands, pink, unbanded yellow).
@species
def snail():
    b = Bug("snail", .06, {"body": "#7a6e62", "sole": "#a89a88", "tent": "#6a5e52", "eye": "#141010", "shell": "#9a7244", "band": "#4a3018",
                           "lip": "#e8dcc6", "ridge": "#5e544a"},
            "The garden snail (Cornu aspersum), 6 cm long creeping, its shell 3.5 cm across: a coiled shell of four and a half whorls, "
            "glossy, brown with darker spiral bands broken into flecks, a pale lip, carried on its back; the grey-brown wrinkled body gliding "
            "out in front of it on its sole, two long eye tentacles and two short feelers. Coats: the grove snail (Cepaea nemoralis): yellow "
            "with five dark bands, pink, and plain yellow unbanded." + TAIL,
            coats=[{"name": "garden snail"},
                   {"name": "grove snail (yellow banded)", "shell": "#e8c84a", "band": "#3a2214", "lip": "#3a2214"},
                   {"name": "grove snail (pink)", "params": {"bands": False}, "shell": "#d89a86", "lip": "#3a2214"},
                   {"name": "grove snail (yellow)", "params": {"bands": False}, "shell": "#ecd060", "lip": "#3a2214"}],
            params={"bands": True}, legLen=.04, tris=(12000, 3000), cell=1 / 300)
    R = .07
    path = wavy(.46, -.5, R * .8, .0, 7)
    names = b.chain(path, 10, wave=("y", 2, .4, -.5), r=R)
    b.bone("head", "body", path[0], {"shape": "sphere", "size": {"r": .04}}, anim={"axis": "y", "deg": 8, "speed": .3, "phase": 0})
    b.head_at, b.head_r = [.5, .08, 0], .12
    b.soft("body", [(0, R * .75, .9), (.1, R, .95), (.5, R * 1.05, .9), (.85, R * .7, .8), (1, R * .25, .7)], "@body", k=.012, wet=.8)
    b.S("sole", "box", c=[0, -.5 + .014, 0], r=[.7, .5, .3], round=.01, op="sub", k=.01, color="@sole")
    for j, f in enumerate((.3, .7)):
        L = [b.chain_pt(t, math.degrees(math.asin(f))) for t in [.05 + .9 * i / 8 for i in range(9)]]
        b.line(f"ridge{j}", L, .006, "@ridge", mirror=True)
        b.line(f"ridgeR{j}", [[p[0], p[1], -p[2]] for p in L], .006, "@ridge")
    for nm, base, tip, r, ln in (("eyeTent", [.47, .08, .025], [.62, .25, .07], .012, 1), ("feeler", [.5, .045, .03], [.58, .035, .06], .009, 0)):
        b.horn(nm, [base + [r * 1.3], lerp(base, tip, .5) + [r], tip + [r * .8], add(tip, nrm(sub(tip, base)), r * 1.2) + [0]], "@tent", bone="head", mirror=True, sides=6)
        if ln: b.sphere("eyeTip", add(tip, nrm(sub(tip, base)), r * .3), r * 1.1, "@eye", k=.002, bone="head", mirror=True)
    # the shell: a helico-spiral tube, apex to aperture, its coil axis tilted back and to the right; the whorls blend
    SC = [-.1, .36, -.02]
    b.bone("shell", names[3], SC, {"shape": "sphere", "size": {"r": .2}}, anim={"axis": "x", "deg": 2, "speed": .4, "phase": 0})
    ax = nrm([-.3, .25, -.9]); u = nrm(cross(ax, [1, 0, 0])); v = cross(ax, u)
    turns, n = 4.5, 46
    TH = turns * 2 * PI
    def coil(th, out=0.0, lat=0.0):
        g = math.exp(.15 * (th - TH))
        Rc = .17 * g; rho = .13 * g; h = -.16 * g
        ph = th - TH + .5   # (the aperture's turn: down and a little forward, onto the body)
        dirp = add(mul(u, math.cos(ph)), v, math.sin(ph))
        c = add(add(SC, ax, h + .08), dirp, Rc)
        if out or lat:
            nrmv = nrm(add(mul(dirp, math.cos(lat)), ax, math.sin(lat)))
            c = add(c, nrmv, rho + out)
        return c, rho
    pts = []
    for i in range(n + 1):
        th = turns * 2 * PI * i / n
        c, rho = coil(th)
        pts.append(c + [max(rho, .006)])
    b.tube("shell", pts, "@shell", k=.01, bone="shell", wet=.7)
    b.spot("lip", add(pts[-1][:3], nrm(sub(pts[-1][:3], pts[-2][:3])), pts[-1][3] * .55), pts[-1][3] * .85, "@lip", bone="shell")
    for j, lat in enumerate((-.9, -.35, .15, .6, 1.1)):
        L = []
        for i in range(int(n * .35), n + 1):
            th = turns * 2 * PI * i / n
            c, rho = coil(th, out=-.002, lat=lat)
            L.append(c + [.012 * (.4 + .6 * i / n)])
        q = b.tube(f"band{j}", L, "@band", k=0, kc=.006, op="paint", bone="shell"); q["when"] = "bands"
    b.save()

# LEECH (the medicinal leech, Hirudo medicinalis, 10 cm): long, flattened and muscular, tapering to the front; dark
# olive-green above with six ORANGE stripes down it flecked with black, a yellow-green belly spotted black; a small
# sucker at the head and a big round one at the tail. It swims by vertical waves and loops on land.
@species
def leech():
    b = Bug("leech", .1, {"body": "#3a4a26", "stripe": "#d0802a", "fleck": "#141410", "belly": "#8a9a3a", "sucker": "#2e3a1e"},
            "The medicinal leech (Hirudo medicinalis), 10 cm long stretched: long, flattened and muscular, tapering to the front; dark "
            "olive-green above with six orange stripes down it flecked with black, a yellow-green belly spotted black at the edges; a small "
            "sucker round the mouth and a big round one at the tail. It swims by vertical waves and loops along on land." + TAIL,
            coats=[{"name": "medicinal leech"}, {"name": "horse leech (plain)", "body": "#2a2a20", "stripe": "#2a2a20", "belly": "#5a5a3a"}], legLen=.03, tris=(10000, 2600), cell=1 / 300)
    R = .055
    path = wavy(.48, -.46, R * .5, .05, 9, k=1.6)
    names = b.chain(path, 14, wave=("z", 5, 1.0, -.7), r=R)
    b.head_at, b.head_r = path[0], .08
    b.soft("body", [(0, R * .35, .6), (.08, R * .6, .5), (.3, R * .9, .45), (.75, R, .45), (.93, R * .8, .5), (1, R * .5, .6)], "@body", k=.01, wet=.8)
    for j, a in enumerate((18, 45, 72)):
        L = [b.chain_pt(t, a) for t in [.04 + .9 * i / 14 for i in range(15)]]
        b.line(f"stripe{j}", L, .0045, "@stripe", mirror=True)
        b.line(f"stripeR{j}", [[p[0], p[1], -p[2]] for p in L], .0045, "@stripe")
        for i in range(2, 14, 3):
            b.spot(f"fleck{j}_{i}", b.chain_pt(.04 + .9 * i / 14, a), .006, "@fleck", mirror=True)
    b.S("belly", "ell", c=[-.02, R * .5 - .04, 0], r=[.6, .04, .2], k=0, kc=.01, color="@belly", op="paint")
    T = b.chain_pt(1, 0); T[1] = .012
    b.ell("sucker", add(T, [-1, 0, 0], .015), [.04, .012, .045], "@sucker", k=.012, bone=names[-1])
    b.save()


if __name__ == "__main__":
    names = sys.argv[1:] or list(SPECIES)
    for n in names: SPECIES[n]()
