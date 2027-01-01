"""HELLENISTIC MONUMENT PIECES shared by the generators (2026-12-22, written for mausoleum.py -- the Mausoleum at
Halicarnassus; for its kin: the Nereid Monument, the Belevi tomb, the Lion Tomb of Knidos, a heroon, a Hellenistic
altar's podium, a built tomb of Caria or Lycia):

  stepped_roof(w, l, y, steps, rise, inset, at)    a STEPPED PYRAMID ROOF -- `steps` steps of `rise`, each `inset` in
                                                   all round from the one below, its foot `w` by `l` at y: one stepped
                                                   solid (the engine's `crepidoma`, the temple platform turned to a roof);
                                                   returns (part, (top w, top l, top y))
  frieze_band(D, name, x0, x1, z0, z1, y, h, ...)  a FRIEZE round a rectangular block: one slab a face, standing `proud`
                                                   of it, with a fillet over and under; parts "<name> north|south|east|west"
                                                   (a finish paints each face's slabs -- greekgen.py's relief friezes)
  marble_figure(D, name, places, H, pose, seed)    a FREE-STANDING FIGURE as lofts (a statue group's warrior, Amazon,
                                                   fallen man, hunter, rider, draped figure), cheap enough to stand by the
                                                   dozen on a podium's ledges where `statue` markers would cost too much;
                                                   copied (instanced) to every place
  lion_standing(D, name, places, L)                a STANDING LION (the Mausoleum's, the British Museum's twenty), lofts
  boar(D, name, places, L)                         a BOAR at bay (a hunt's quarry)
Places are [[x, y, z, yaw], ...]: the feet's middle; the figure faces local +z turned by yaw (code/js/arch/assemble.js composeAt:
local (x, z) -> (x cos + z sin, -x sin + z cos)), so yaw 0 looks along +z, pi/2 along +x.
"""
import math, random
from kit import r4
from figure import Figure
from nabataean import place


def stepped_roof(w, l, y, steps, rise, inset, at=(0.0, 0.0), about=None):
    """the stepped pyramid roof: its FOOT w x l at height y; returns (crepidoma part, (top w, top l, top y))"""
    tw, tl = w - 2 * (steps - 1) * inset, l - 2 * (steps - 1) * inset
    d = {"type": "crepidoma", "width": r4(tw), "length": r4(tl), "steps": steps, "stepH": r4(rise), "stepOut": r4(inset),
         "at": [[r4(at[0]), r4(y), r4(at[1]), 0]]}
    if about: d["_about"] = about
    return d, (tw, tl, y + steps * rise)


def frieze_band(D, name, x0, x1, z0, z1, y, h, proud=.06, fillet=.1, fillet_out=.05, about=None):
    """a frieze round the block x0..x1 by z0..z1: a slab `h` high (foot at y) on every face, `proud` out of it and set
    .1 into it; a fillet `fillet` high over and under it, `fillet_out` further out. Parts "<name> north" (the -z face),
    "south" (+z), "east" (+x), "west" (-x), "<name> fillets" (one part, its pieces as boxes). Returns the four names"""
    W, L, cx, cz = x1 - x0, z1 - z0, (x0 + x1) / 2, (z0 + z1) / 2
    t = proud + .1
    sides = {"north": (W + 2 * proud, t, cx, z0 + .1 - t / 2), "south": (W + 2 * proud, t, cx, z1 - .1 + t / 2),
             "east": (t, L, x1 - .1 + t / 2, cz), "west": (t, L, x0 + .1 - t / 2, cz)}
    names = []
    for k, (sw, sl, sx, sz) in sides.items():
        nm = f"{name} {k}"
        D.add(nm, {"type": "box", "width": r4(sw), "length": r4(sl), "height": r4(h), "at": [[r4(sx), r4(y), r4(sz), 0]]},
              about=about if k == "north" else None)
        names.append(nm)
    # the fillets: slabs on the faces too (a ring box through the block would leave faces inside it)
    o = proud + fillet_out; t2 = o + .1
    for j, fy in enumerate((y - fillet, y + h)):
        D.add(f"{name} fillets{' 2' if j else ''}", {"type": "box", "width": r4(W + 2 * o), "length": r4(t2), "height": r4(fillet),
                                                     "at": [[r4(cx), r4(fy), r4(z0 + .1 - t2 / 2), 0], [r4(cx), r4(fy), r4(z1 - .1 + t2 / 2), 0]]})
        D.add(f"{name} fillets{' 2' if j else ''} ends", {"type": "box", "width": r4(t2), "length": r4(L), "height": r4(fillet),
                                                          "at": [[r4(x0 + .1 - t2 / 2), r4(fy), r4(cz), 0], [r4(x1 - .1 + t2 / 2), r4(fy), r4(cz), 0]]})
    return names


def _copy(D, F, places):
    for n in F.names:                                           # (built at the origin: now copied to every place)
        d = D.parts[n]
        d["at"] = [place(pl, a) for pl in places for a in d["at"]]
    return list(F.names)


POSES = ("warrior", "amazon", "fallen", "hunter", "rider", "draped", "archer", "triton")


def marble_figure(D, name, places, H, pose="draped", seed=1, about=None):
    """a carved figure `H` metres tall (standing), in lofts, at every one of `places` (its feet; for "rider" its SEAT,
    the horse's back). Poses: "warrior" (a Greek striding in, spear thrust over his round shield, crested helmet),
    "amazon" (striding, short tunic, the double axe swung up in both hands), "fallen" (down on one knee, shield raised
    over him), "hunter" (striding, the spear levelled low at the quarry), "rider" (astride, spear raised overhand,
    from the seat up), "draped" (standing in a mantle to the feet, one arm across), "archer" (drawing a bow),
    "triton" (a man to the hips on a coiled fish's tail, blowing a conch held in both hands: the Pharos's corner figures).
    Parts '<name> ...'. Returns their names"""
    F = Figure(D.add, (0.0, 0.0, 0.0), H / 1.8, prefix=name + " ")
    R = random.Random(seed)
    jw = lambda v: v * (1 + R.uniform(-.05, .05))
    lo = dict(sides=6, smooth=1)
    head = lambda y, z=0.0, crest=False: (F.blob("head", [(0, y, z)], .1, .125, .11, sides=6, about=None),
                                          crest and F.blob("crest", [(0, y + .1, z - .03)], .025, .07, .13, sides=4))
    torso = lambda dy=0.0, dz=0.0, lean=0.0: F.body("body", [(.86 + dy, 0, dz, jw(.17), .11), (1.05 + dy, 0, dz + lean * .2, .15, .1),
                                                            (1.3 + dy, 0, dz + lean * .45, jw(.21), .12), (1.44 + dy, 0, dz + lean * .55, .2, .11),
                                                            (1.52 + dy, 0, dz + lean * .6, .07, .06)], **lo, about=about)
    skirt = lambda dy=0.0, dz=0.0: F.body("tunic", [(.68 + dy, 0, dz, .2, .15), (.8 + dy, 0, dz, .19, .13), (.96 + dy, 0, dz, .17, .11)], **lo)
    stride = lambda: (F.tube("leg front", [(-.1, .9, 0, .075), (-.12, .5, .24, .06), (-.12, -.01, .42, .045)], **lo),
                      F.tube("leg back", [(.1, .9, 0, .075), (.12, .5, -.22, .06), (.13, -.01, -.5, .045)], **lo))
    if pose in ("warrior", "amazon", "hunter", "archer"):
        stride(); skirt(); torso(lean=.25); head(1.66, .16, crest=pose == "warrior")
        if pose == "warrior":
            F.tube("arm spear", [(.15, 1.42, .12, .05), (.3, 1.48, .34, .045), (.26, 1.56, .55, .04)], **lo)
            F.tube("spear", [(.26, 1.45, -.5, .02), (.26, 1.68, 1.5, .018)], sides=5, smooth=1)
            F.tube("arm shield", [(-.15, 1.42, .12, .05), (-.3, 1.28, .4, .045)], **lo)
            F.blob("shield", [(-.3, 1.25, .42)], .38, .38, .05, sides=10)
        elif pose == "amazon":
            F.tube("arm right", [(.15, 1.42, .12, .05), (.22, 1.72, .12, .045), (.05, 1.98, .06, .04)], **lo)
            F.tube("arm left", [(-.15, 1.42, .12, .05), (-.2, 1.72, .12, .045), (-.03, 1.96, .06, .04)], **lo)
            F.tube("axe haft", [(.01, 1.9, .07, .025), (0, 2.36, -.08, .022)], sides=5, smooth=1)
            F.blob("axe blades", [(0, 2.36, -.01), (0, 2.33, -.15)], .025, .1, .07, sides=4)
        elif pose == "hunter":
            F.tube("arm right", [(.15, 1.42, .12, .05), (.28, 1.15, .3, .045), (.22, 1.0, .5, .04)], **lo)
            F.tube("arm left", [(-.15, 1.42, .12, .05), (-.16, 1.2, .45, .045), (-.04, 1.1, .7, .04)], **lo)
            F.tube("spear", [(.2, 1.15, -.4, .02), (-.1, .55, 1.6, .018)], sides=5, smooth=1)
            F.body("cloak", [(1.1, 0, -.12, .17, .05), (1.45, 0, -.05, .2, .06)], sides=6, smooth=1)
        else:
            F.tube("arm bow", [(-.15, 1.42, .12, .05), (-.18, 1.48, .5, .045), (-.16, 1.52, .8, .04)], **lo)
            F.tube("arm draw", [(.15, 1.42, .12, .05), (.08, 1.5, .3, .045), (.0, 1.54, .12, .04)], **lo)
            F.tube("bow", [(-.16, 1.05, .76, .02), (-.16, 1.52, .84, .022), (-.16, 2.0, .76, .02)], sides=5, smooth=1)
    elif pose == "fallen":
        F.tube("leg kneel", [(.1, .58, 0, .075), (.12, .08, .28, .06), (.12, -.01, -.25, .045)], **lo)
        F.tube("leg up", [(-.1, .58, 0, .075), (-.12, .55, .42, .06), (-.12, -.01, .48, .045)], **lo)
        F.body("tunic", [(.42, 0, 0, .19, .14), (.6, 0, -.02, .18, .12)], **lo)
        F.body("body", [(.55, 0, -.03, .17, .11), (.78, 0, -.08, .16, .1), (1.0, 0, -.12, .2, .12), (1.12, 0, -.13, .19, .11), (1.2, 0, -.13, .07, .06)], **lo, about=about)
        F.blob("head", [(0, 1.32, -.1)], .1, .125, .11, sides=6)
        F.tube("arm shield", [(-.15, 1.1, -.12, .05), (-.25, 1.38, .12, .045)], **lo)
        F.blob("shield", [(-.24, 1.42, .14)], .36, .36, .05, sides=10)
        F.tube("arm down", [(.15, 1.1, -.12, .05), (.3, .8, .0, .045), (.3, .5, .1, .04)], **lo)
    elif pose == "rider":
        F.body("body", [(0, 0, 0, .17, .12), (.2, 0, .01, .15, .1), (.45, 0, .02, .21, .12), (.59, 0, .02, .2, .11), (.66, 0, .02, .07, .06)], **lo, about=about)
        F.blob("head", [(0, .79, .03)], .1, .125, .11, sides=6)
        for sg, k in ((1, "right"), (-1, "left")):
            F.tube(f"leg {k}", [(sg * .14, .02, .05, .07), (sg * .27, -.3, .3, .06), (sg * .26, -.75, .15, .045)], **lo)
        F.tube("arm spear", [(.15, .56, 0, .05), (.32, .8, -.04, .045), (.3, 1.0, .05, .04)], **lo)
        F.tube("spear", [(.3, 1.08, -.6, .02), (.3, .75, 1.3, .018)], sides=5, smooth=1)
        F.tube("arm rein", [(-.15, .56, 0, .05), (-.22, .32, .2, .045), (-.12, .22, .4, .04)], **lo)
        F.body("cloak", [(.25, 0, -.12, .2, .06), (.58, 0, -.08, .21, .06)], sides=6, smooth=1)
    elif pose == "triton":   # (2026-12-22, the Pharos's corner figures) man to the hips on a thick fish's tail that coils out to
        # his right, round and up behind into its flukes; the conch held out on a diagonal, its bell up and forward, and blown
        F.tube("tail coil", [(0, .1, 0, .17, .14), (.32, .07, .16, .14, .12), (.62, .14, .02, .12, .1)], **lo)
        F.tube("tail rise", [(.62, .12, .04, .12, .1), (.6, .26, -.22, .1, .085), (.42, .5, -.4, .08, .065), (.24, .76, -.46, .055, .045)], **lo)
        F.tube("tail", [(0, .8, -.02, .2, .15), (0, .45, .05, .19, .145), (0, .08, 0, .17, .14)], **lo)
        F.body("waist", [(.72, 0, -.02, .19, .14), (.92, 0, 0, .18, .12)], **lo)
        torso()
        F.blob("head", [(0, 1.63, .01)], .105, .13, .12, sides=10)
        F.blob("beard", [(0, 1.55, .08)], .075, .065, .05, sides=8)
        F.blob("hair", [(0, 1.69, -.02)], .115, .08, .12, sides=8)
        F.blob("flukes", [(.12, .8, -.48), (.36, .8, -.48)], .17, .045, .09, sides=8)
        F.blob("fins", [(-.17, .62, .02), (.17, .62, .02)], .06, .1, .03, sides=5)
        F.tube("arm right", [(.13, 1.44, 0, .055), (.33, 1.36, .14, .048), (.32, 1.78, .42, .04)], **lo)
        F.tube("arm left", [(-.13, 1.44, 0, .055), (-.12, 1.38, .22, .048), (.05, 1.6, .2, .04)], **lo)
        F.tube("conch", [(.03, 1.6, .12, .03), (.16, 1.69, .28, .075), (.3, 1.81, .43, .11), (.42, 1.92, .54, .045)], sides=8, smooth=1)
    else:   # draped
        F.body("body", [(0.0, 0, 0, .25, .17), (.45, 0, 0, jw(.22), .15), (.9, 0, 0, jw(.2), .13), (1.08, 0, 0, .18, .12), (1.3, 0, .01, .2, .12),
                        (1.44, 0, .01, .21, .12), (1.52, 0, 0, .08, .07)], **lo, about=about)
        F.blob("head", [(0, 1.66, .01)], .1, .125, .11, sides=6)
        F.tube("arm across", [(.16, 1.42, 0, .055), (.24, 1.16, .1, .05), (.02, 1.08, .17, .045)], **lo)
        F.tube("arm down", [(-.17, 1.42, 0, .055), (-.25, 1.14, .03, .05), (-.24, .9, .05, .045)], **lo)
        F.body("mantle fold", [(.4, -.1, .13, .1, .04), (1.05, -.05, .14, .13, .04)], sides=6, smooth=1)
    return _copy(D, F, places)


def lion_standing(D, name, places, L, sides=7, about=None):
    """A STANDING LION, `L` metres from the muzzle to the rump (the Mausoleum's: ~1.5 m long, standing four-square on
    straight legs, the head raised and turned a little out, the mane a heavy ruff), facing local +z, its paws on y 0.
    Parts '<name> ...' (legs first: the body bears on them)"""
    F = Figure(D.add, (0.0, 0.0, 0.0), L, prefix=name + " ")
    lo = dict(sides=sides, smooth=1)
    for sg, k in ((1, "right"), (-1, "left")):
        F.tube(f"foreleg {k}", [(sg * .085, .5, .24, .06), (sg * .085, .25, .26, .045), (sg * .085, -.01, .27, .04)], sides=6, smooth=1)
        F.tube(f"hindleg {k}", [(sg * .085, .5, -.33, .075), (sg * .09, .26, -.4, .05), (sg * .085, -.01, -.34, .04)], sides=6, smooth=1)
    F.tube("body", [(0, .5, -.42, .1, .12), (0, .52, -.3, .13, .14), (0, .53, -.05, .12, .14), (0, .58, .18, .14, .18), (0, .6, .28, .13, .15)], **lo, about=about)
    F.blob("mane", [(0, .7, .3)], .17, .21, .15, sides=6)
    F.blob("head", [(.02, .8, .4)], .09, .095, .095, sides=6)
    F.tube("muzzle", [(.03, .77, .44, .06, .055), (.04, .75, .53, .045, .04)], sides=6, smooth=1)
    F.tube("tail", [(0, .52, -.42, .022), (.03, .36, -.5, .02), (.05, .14, -.49, .026)], sides=5, smooth=1)
    return _copy(D, F, places)


def boar(D, name, places, L, about=None):
    """A BOAR at bay, `L` metres long, facing local +z, its trotters on y 0. Parts '<name> ...'"""
    F = Figure(D.add, (0.0, 0.0, 0.0), L, prefix=name + " ")
    for sg, k in ((1, "right"), (-1, "left")):
        F.tube(f"foreleg {k}", [(sg * .08, .25, .2, .04), (sg * .08, -.01, .24, .025)], sides=5, smooth=1)
        F.tube(f"hindleg {k}", [(sg * .08, .25, -.3, .045), (sg * .08, -.01, -.33, .025)], sides=5, smooth=1)
    F.tube("body", [(0, .3, -.42, .1, .12), (0, .34, -.2, .16, .2), (0, .38, .12, .17, .23), (0, .34, .3, .12, .16)], sides=8, smooth=1, about=about)
    F.tube("snout", [(0, .33, .24, .09, .1), (0, .24, .52, .04, .04)], sides=6, smooth=1)
    return _copy(D, F, places)
