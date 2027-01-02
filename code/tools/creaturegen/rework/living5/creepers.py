# creepers.py (2027-01-01) [woodlouse millipede silk-moth meganeura] -- four of the small and many-legged on rework/insects/insectlib.py and
# rework/winged (its wings): body lengths, x forward, y up, z left, the body 1 long
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "insects"), os.path.join(HERE, "..", "winged")]
from insectlib import *
import butterflies as M, others as O
from l5lib import sp, main, BY
M.TAIL = O.TAIL = ""
NOTE = f" (2027-01-01, {BY})"


@sp("others/woodlouse", "others/harvestman")
def woodlouse():
    b = Bug("woodlouse", .016, {"plate": "#5c6068", "rim": "#8e9298", "seam": "#33363c", "fleck": "#a8a698", "leg": "#b8b4a4", "ant": "#4a4c52", "eye": "#0c0c0e"},
            "A woodlouse" + NOTE + ", Porcellio scaber, 16 mm: no insect but a CRAB that came ashore, and still breathes with gills, so it keeps to the damp under bark, stones and cellar steps. A flat oval back of overlapping SLATE-GREY PLATES, seven over the trunk and five short ones behind, each drawn out at "
            "the sides; SEVEN PAIRS of pale legs, a pair of elbowed feelers, two little spikes at the tail. It eats dead leaves and makes soil of them. Coats: slate, mottled, the rust-red form, the pill bug (rounder and glossy black).",
            coats=[{"name": "slate"}, {"name": "slate"}, {"name": "mottled", "plate": "#77705e", "rim": "#a89e84", "seam": "#3e382c"}, {"name": "rust-red", "plate": "#a05a34", "rim": "#c88a5c", "seam": "#5a2e18"}, {"name": "pill bug", "plate": "#34363c", "rim": "#5a5c62", "seam": "#1a1b1e"}], legLen=.12, tris=(9000, 2200))
    names = b.chain([[.33, .15, 0], [-.42, .13, 0]], 4, wave=("y", 2, .8, .5), r=.09); seg = lambda x: names[min(3, max(0, int((.33 - x) / .19)))]
    b.head_at, b.head_r = [.42, .13, 0], .09
    b.bone("head", "body", [.37, .14, 0], {"shape": "sphere", "size": {"r": .05}}, anim={"axis": "y", "deg": 5, "speed": .5, "phase": 0})
    b.ell("head", [.41, .135, 0], [.055, .055, .11], "@plate", k=.012, bone="head", wet=.3); b.eye([.42, .155, .088], [.018, .016, .014])
    # the trunk's plates from the neck back: (x, half width, height of the back), each lying over the next
    P = [(.33, .165, .2), (.235, .2, .225), (.14, .225, .24), (.045, .24, .245), (-.05, .24, .24), (-.145, .225, .228), (-.235, .2, .212), (-.305, .145, .185), (-.345, .135, .172), (-.385, .12, .158), (-.42, .1, .142), (-.45, .075, .125)]
    for i, (x, w, h) in enumerate(P):
        big = i < 7; l = .062 if big else .032; n = seg(x)
        b.ell(f"plate{i}", [x, .1, 0], [l, h - .1, w], "@plate", k=.003, bone=n, wet=.3)
        b.ell(f"skirt{i}", [x - l * .35, .098, w * .9], [l * .85, .018, w * .2], "@plate", k=.006, bone=n, rot=[18, 0, 0], mirror=True, wet=.3)
        b.S(f"rim{i}", "ell", c=[x - l * .35, .088, w * 1.08], r=[l * 1.1, .035, w * .09], k=0, kc=.01, color="@rim", op="paint", bone=n, mirror=True)
        b.S(f"seam{i}", "ell", c=[x - l * .96, .1, 0], r=[.006, h, w * 1.25], k=0, kc=.004, color="@seam", op="paint", bone=n)
        if big:
            for j, z in enumerate((.3, .62)): b.spot(f"fleck{i}_{j}", [x + .008, .1 + (h - .1) * math.sqrt(1 - z * z), w * z], None, "@fleck", rr=[l * .34, .02, w * .09], bone=n, mirror=True)
    b.ell("telson", [-.475, .1, 0], [.035, .018, .03], "@plate", k=.006, bone=names[3]); b.horn("uropod", [[-.455, .095, .045, .014], [-.49, .088, .062, .012], [-.535, .08, .075, 0]], "@rim", bone=names[3], mirror=True, sides=5)
    b.S("sole", "box", c=[0, -.43, 0], r=[.8, .5, .5], round=.005, op="sub", k=.004, color="@leg")
    b.antenna("thread", [[.45, .13, .05], [.52, .165, .1], [.59, .11, .17], [.67, .05, .2]], .009, "@ant", n=7, wave=12, speed=1.1)
    for i, x in enumerate((.31, .225, .13, .035, -.06, -.155, -.24)):
        w = P[i][1]; spec = leg_spec([x, .085, w * .45], 38 - 14 * i, w * .36, w * .42, .05, .012, .0095, .006, rise=8, yaw3=-4 * i, ground=.02); spec["coxa"] = 0; spec["tarsi"] = 2
        b.leg(i, spec, parent=seg(x), phase=-i * .9, speed=3.2, swing=12, lift=8, sides=4)
    return b.build()


@sp("others/millipede", "others/centipede")
def millipede():
    b = Bug("millipede", .045, {"ring": "#2c2420", "band": "#57463a", "head": "#332822", "leg": "#c8a88a", "ant": "#8a6a52", "eye": "#0a0808"},
            "A millipede" + NOTE + ", the white-legged snake millipede, Tachypodoiulus niger, 45 mm: a hard black CYLINDER of some forty rings, TWO PAIRS of short pale legs to a ring where the centipede has one, blunt head down, feelers tapping the way; a WAVE runs along the legs as it glides forward, slow and strong as a "
            "little train. Harmless, an eater of dead leaves; touched, it coils flat like a watch spring and sweats a stinking brown juice. Coats: white-legged, banded (a pale edge to every ring), the giant African millipede (Archispirostreptus gigas, 22 cm and thick as a finger).",
            coats=[{"name": "white-legged"}, {"name": "white-legged"}, {"name": "banded", "ring": "#5a3e2a", "band": "#c89a58", "head": "#6a4a32"}, {"name": "giant African", "scale": 4.9, "ring": "#1c1614", "band": "#3c2c24", "leg": "#5a342a", "ant": "#4a2c24"}], legLen=.045, tris=(13000, 3000), cell=1 / 260)
    n = 20; R = .037; y = .068; path = [[.46, y, .0], [.3, y, .035], [.1, y, .02], [-.12, y, -.03], [-.34, y, -.02], [-.48, y - .01, .03]]
    names = b.chain(path, n, wave=("y", 3, .5, .45), r=R); b.head_at, b.head_r = [.49, y - .01, 0], .06
    b.bone("head", "body", [.455, y, 0], {"shape": "sphere", "size": {"r": .03}}, anim={"axis": "y", "deg": 8, "speed": .5, "phase": 0})
    rings = 42; bands = [[(i + .68) / rings, (i + .98) / rings, "@band"] for i in range(rings)]
    b.soft("body", [(0, R * .95, 1), (.03, R * 1.04, 1), (.07, R * .93, 1), (.2, R, 1), (.8, R, 1), (.93, R * .8, 1), (.985, R * .45, 1), (1, R * .15, 1)], "@ring", bands=bands, k=.005, wet=.65)
    b.ell("head", [.485, y - .012, -.006], [.03, .034, .033], "@head", k=.008, bone="head", wet=.5); b.eye([.495, y + .006, .022], [.008, .008, .007])
    b.antenna("beads", [[.505, y, .018], [.53, y + .012, .04], [.55, y - .01, .055], [.566, y - .035, .06]], .0055, "@ant", n=7, wave=14, speed=1.4)
    for i in range(1, n):                                  # (four legs a side on one bone for each length of the chain, in step one after the other)
        t = i / (n - 1); c = b.chain_pts[i]; ph = round(-i * 1.05, 3)
        if t > .97: continue
        b.pair(f"legs{i}L", names[i], [c[0], y - R * .7, c[2] + R * .4], None, {"axis": "y", "deg": 13, "speed": 3.4, "phase": ph}, {"axis": "y", "deg": -13, "speed": 3.4, "phase": ph})
        for j in range(4):
            p = b.chain_pt(min(.985, t + (j - 1.5) * .0125)); x = p[0]; q = math.sin(i * 1.05 + j * .5) * .008
            for s, sd in ((1, "L"), (-1, "R")):
                z = p[2]; b.horn(f"leg{i}_{j}{sd}", [[x, y - R * .72, z + s * R * .35, .0052], [x + .004, y - R * .78, z + s * R * 1.05, .0046], [x + .006 + q, y - R * 1.35, z + s * R * 1.5, .0036], [x + .008 + q * 1.6, .001, z + s * R * 1.62, 0]], "@leg", bone=f"legs{i}{sd}", sides=4)
    return b.build()


CREAM, LINE, EDGE = "#f2ecdc", "#cdbb9a", "#e4d8bc"
MORI = {"shape": "mori", "upper": {
    "fore": {"ground": CREAM, "layers": [{"type": "band", "t": [.42, .455], "color": LINE}, {"type": "band", "t": [.68, .72], "color": LINE, "wave": {"amp": .012, "n": 3}}, {"type": "veins", "t": [.1, .97], "color": EDGE, "width": .012}]},
    "hind": {"ground": CREAM, "layers": [{"type": "band", "t": [.55, .59], "color": LINE}, {"type": "veins", "t": [.1, .97], "color": EDGE, "width": .012}]}}, "under": {"fore": {"ground": CREAM}, "hind": {"ground": CREAM}}}
MORI_SHAPE = {"fore": {"from": 62, "to": 128, "veins": 9, "R": [[62, .95], [67, 1.0], [72, .96], [80, .84], [92, .78], [106, .76], [118, .68], [128, .5]]},        # (the tip drawn out in a blunt hook)
              "hind": {"from": 96, "to": 186, "veins": 8, "R": [[96, .5], [112, .64], [132, .7], [152, .68], [170, .58], [186, .42]]}, "hindRoot": [-.06, 0]}


@sp("others/silk-moth", "others/luna-moth")
def silk_moth():
    import wlib, sys as _s; _s.path.insert(0, os.path.join(HERE, "..", "living3"))
    from moths import feather_antennae
    L = .022; shapes = {**M.load_butterfly("red-admiral")[1], "mori": MORI_SHAPE}; fore, hind, hr = wlib.resolve_species(MORI, shapes)
    b = M.lepid("silk-moth", L, {"thorax": "#f4efe2", "abdomen": "#f0e8d6", "head": "#f4efe2", "eye": "#0e0c0a", "palp": "#e8dcc4", "ant": "#8a7a62", "antTip": "#8a7a62", "leg": "#e8dcc4", "fold": "#d8c8a8"},
                "A silk moth" + NOTE + ", Bombyx mori, 22 mm and 45 mm across: the one insect that is wholly a DOMESTIC animal, bred in China for five thousand years and unable to live without people. A FAT, FURRY, cream-white body far too heavy for its short wings -- it cannot fly, only flutter; the forewing's tip drawn out in a blunt hook, faint brown "
                "lines across, and broad dark FEATHERS for antennae, with which the male scents a female. It has no mouth, lives a week, and lays the eggs of the next brood of worms, whose cocoons, a kilometre of thread in each, are silk.",
                coats=[{"name": "white"}, {"name": "white"}, {"name": "buff", "thorax": "#dccaa8", "abdomen": "#d4c09c", "head": "#dccaa8", "cream": "#e4d4b4"}], fore_brush=False, palps=False, ant_len=.3, club=0.0, ant_r=.014, hair=1.0,
                thorax=([.24, .2, 0], [.18, .15, .15]), head=([.43, .18, 0], [.065, .075, .085]), abd=[[.12, .2, 0, .15, 1.0], [-.06, .19, 0, .175, 1.0], [-.26, .175, 0, .16, 1.0], [-.42, .15, 0, .1, 1.0], [-.5, .14, 0, .03, 1.0]])
    feather_antennae(b, .43, .18, length=.3, teeth=.1)
    for i, x in enumerate((.02, -.1, -.22, -.33)): b.band(f"ring{i}", x + .008, x - .008, .18, .2, .2, "@fold", kc=.01, bone="abdomen")
    M.finish(b, MORI, wlib.Prof(fore), wlib.Prof(hind), hr, L, .045, [.26, .27, .08], M.Palette(b, {CREAM: "cream", LINE: "line", EDGE: "edge"}), under=M.under_of(MORI), flap=30, speed=9)
    return b.build()


@sp("others/meganeura", "others/dragonfly")
def meganeura():
    b = O.base("meganeura", .42, {"body": "#6a4a2a", "plate": "#4a3018", "band": "#c08a3a", "head": "#553a20", "eye": "#3a4a2a", "ant": "#2a1c10", "leg": "#3a2614", "mand": "#1c1008", "wing": "#cfc4a8", "vein": "#4a3620"},
               "MEGANEURA MONYI" + NOTE + " -- EXTINCT: the griffinfly of the coal forests, Late Carboniferous, some 300 million years ago, known from the mines of Commentry in France; 42 cm long and 68 CM ACROSS THE WINGS, as broad as a crow, among the largest insects there have ever been, in an air richer in oxygen than ours. A kin of the "
               "dragonflies, not one of them: four long wings of nearly one size, held out flat and laced with fine veins but WITHOUT the dark mark at the tip; a broad toothed head, a high slanted thorax, stout SPINY LEGS thrown forward like a basket to seize its prey, a long ringed abdomen with two claspers. Colours are guesses. Coats: brown and ochre, green, rust.",
               coats=[{"name": "brown and ochre"}, {"name": "green", "body": "#4a5a2a", "plate": "#2e3a1a", "band": "#a8b04a", "head": "#3e4a24", "eye": "#6a3a1a"}, {"name": "rust", "body": "#8a3e1e", "plate": "#5a2410", "band": "#d89a4a", "head": "#6a2e16"}], legLen=.2, tris=(26000, 5000))
    b.params["fly"] = False; y = .17
    b.trunk(body=[.3, y], head=[.4, y + .01], abdomen=[.2, y], r=.05); b.head_at, b.head_r = [.44, .18, 0], .1
    b.ell("thorax", [.3, .185, 0], [.1, .075, .055], "@body", k=.015, rot=[0, 0, 18], wet=.35); b.ell("pronotum", [.385, .18, 0], [.03, .035, .035], "@plate", k=.01); b.ell("wingbed", [.27, .235, 0], [.09, .028, .035], "@plate", k=.012, wet=.3)
    for i, x in enumerate((.35, .29, .235)): b.line(f"side{i}", [[x + .025, .225, .035], [x, .18, .056], [x - .015, .13, .04]], .007, "@band", mirror=True)
    b.ell("head", [.435, .18, 0], [.036, .04, .058], "@head", k=.01, bone="head", wet=.3); b.ell("face", [.465, .163, 0], [.02, .028, .034], "@band", k=.01, bone="head")
    b.eye([.432, .195, .046], [.03, .036, .026]); b.mandible([[.47, .145, .022], [.492, .13, .02], [.498, .122, .002]], .01, "@mand", up=[0, 0, 1])
    b.antenna("bristle", [[.468, .2, .014], [.5, .215, .03], [.525, .212, .04]], .004, "@ant", n=5, wave=6)
    b.sweep("abdomen", [[.22, .17, 0, .042, 1.05], [.14, .168, 0, .034, 1.05], [.0, .165, 0, .029, 1.0], [-.2, .158, 0, .027, 1.0], [-.38, .15, 0, .026, .95], [-.47, .146, 0, .02, .9], [-.49, .145, 0, .008, .9]], "@body", bones=["abdomen"], k=.01, wet=.35,
            bands=[q for i in range(9) for q in ([.1 + .1 * i, .118 + .1 * i, "@plate"], [.118 + .1 * i, .14 + .1 * i, "@band"])])
    b.horn("clasper", [[-.475, .148, .01, .007], [-.51, .15, .022, .0065], [-.545, .145, .016, 0]], "@plate", bone="abdomen", mirror=True, sides=5)
    b.legs(O.six((.37, .33, .28), .125, .035, [(.13, .14, .07), (.14, .16, .08), (.17, .2, .1)], [(.013, .01, .006), (.013, .01, .006), (.014, .011, .007)], yaws=(50, 14, -28), rise=(28, 26, 26), extra=({"spines": 6, "spine_len": .026},) * 3), speed=.8, swing=5, lift=5)
    # the wings: the forewing narrow, the hindwing broader at its root; the long veins fanning to the rim, cross veins between
    FORE = [[.035, .0], [.045, .15], [.05, .4], [.045, .7], [.025, .92], [-.005, 1.0], [-.05, .97], [-.1, .84], [-.135, .62], [-.14, .4], [-.11, .2], [-.06, .06], [-.035, 0]]
    HIND = [[.035, .0], [.045, .15], [.045, .4], [.035, .7], [.01, .92], [-.02, .98], [-.07, .95], [-.14, .8], [-.19, .58], [-.215, .36], [-.19, .17], [-.11, .05], [-.035, 0]]
    for nm, x, yy, s, O2, bone in (("foreWing", .315, .25, .76, FORE, "wing"), ("hindWing", .225, .244, .74, HIND, "hwing")):
        lo = [p for p in O2 if p[0] < 0]; V = [([[.03, .03], [.034, .4], [.022, .88]], .007)]
        for j in range(7):                                 # (each long vein from the root to its own point on the hind rim)
            u = j / 6; k = .05 + u * .9 * (len(lo) - 1); i0 = min(len(lo) - 2, int(k)); e = [lo[i0][m] + (lo[i0 + 1][m] - lo[i0][m]) * (k - i0) for m in (0, 1)]; r = [.022 - .045 * u, .03]
            V.append(([r, [r[0] + (e[0] - r[0]) * .3 + .012 * (1 - u), e[1] * .5], [e[0] * .93, e[1] * .985]], .0055))
        for j in range(15):
            t = .1 + .056 * j; w = [p for p in O2[6:]]; back = min((abs(p[1] - t), p[0]) for p in w)[1]; V.append(([[.036 - .02 * t, t], [back * .5, t + .012], [back * .82, t - .004]], .0026))
        o = [x, yy, .03]; b.wingbones(bone, o, deg=32, speed=7, phase=0 if bone == "wing" else .7)
        O.clear_wing(b, nm, O.Plane(o, [1, 0, -.1 if bone == "wing" else .24], [0, .09, 1], s), O2, "@wing", bone + "L", veins=V, vein_col="@vein", rim=.006, thick=.0022, n=48)
    return b.build()


if __name__ == "__main__": main()
