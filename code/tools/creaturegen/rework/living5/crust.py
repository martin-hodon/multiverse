# crust.py (2027-01-01) [crayfish shrimp] -- the lobster's two smaller kin: the crayfish from its sculpt (rework/sea2/lobster.py), the shrimp,
# thin from side to side and hump-backed, at unit length with the same helpers
import sys, os, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "sea2")]
import sl
from sl import S, F, Rig, tube_part, chain, lerp, math
from l5lib import *


@sp("sea/crayfish", "sea/crab")
def crayfish():
    d = base("sea/lobster"); K = .45
    # two claws alike: the slender one's shapes taken over to the other side, broader
    claw = r"^(merus|carpus|cspine|palm|palmunder|fixed|fixedtip|dactyl|dactyltip|ctooth|tuber)"
    drop(d, claw + r"L")
    for id, fy, fz in (("palmR", 1.2, 1.4), ("palmunderR", 1.2, 1.4), ("carpusR", 1.1, 1.25)): r = shape(d, id)["r"]; r[1] *= fy; r[2] *= fz
    for s in [q for q in shapes(d) if re.match(claw + "R", q["id"])]:
        o = json.loads(json.dumps(s)); flip = lambda p: [p[0], p[1], -p[2], *p[3:]]
        o["id"] = re.sub(claw + "R", r"\1L", s["id"]); o["bone"] = s["bone"][:-1] + "L"
        if "c" in o: o["c"] = flip(o["c"])
        if "pts" in o: o["pts"] = [flip(p) for p in o["pts"]]
        if "rot" in o: o["rot"] = [-o["rot"][0], -o["rot"][1], o["rot"][2]]
        d["sculpt"]["shape"].append(o)
    P = {p["id"]: p for p in d["parts"]}; r = P["dacR"]["pos"]; P["dacL"]["pos"] = [r[0], r[1], -r[2]]
    for s in shapes(d):                                    # (a stouter trunk, feelers no longer than the beast, no frill of teeth)
        if s["id"].startswith("antenna"): s["pts"] = [[s["pts"][0][i] + (p[i] - s["pts"][0][i]) * .78 for i in range(3)] + p[3:] for p in s["pts"]]
        elif re.match(r"^(cara|seg|tergum)\d", s["id"]): s["r"][2] *= 1.1
    recolor(d, body="#4a3a22", back="#33291a", under="#a8583a", leg="#6a5232", legtip="#7a5c36", tip="#8a5a38", tooth="#b08a5e", antenna="#7a4a2a", fan="#4a3a22", fanedge="#6a5232", dark="#17110a")
    d["coats"] = [{"name": "noble crayfish"}, {"name": "noble crayfish"},
                  {"name": "stone crayfish", "scale": .7, "body": "#7a6a4a", "back": "#5e5238", "under": "#d8c8a4", "leg": "#8a7a58", "legtip": "#9a8a66", "fan": "#7a6a4a", "antenna": "#8a7450"},
                  {"name": "signal crayfish", "body": "#5a3a24", "back": "#3e281a", "under": "#c0402a", "tip": "#c85a34", "fan": "#5a3a24"}, {"name": "blue crayfish", "body": "#35506e", "back": "#263c54", "under": "#8a8478", "leg": "#4a6684", "fan": "#35506e", "antenna": "#5a5048"}]
    d["_coats"] = "COATS: the noble crayfish, brown with claws red beneath; the small pale stone crayfish of cold becks; the signal crayfish from America; the blue one that turns up now and then"
    d["flags"] = {**d["flags"], "legLen": d["flags"]["legLen"] * K}
    d["_about"] = ("THE NOBLE CRAYFISH, Astacus astacus (2027-01-01, " + BY + "): the lobster's cousin of clean brooks and lakes, 20 cm to the claws' tips: from the lobster's sculpt at .45, its TWO CLAWS ALIKE and broad, "
                   "rough above and RED BENEATH, the feelers as long as the body, brown as the stones it hides under by day. A fast-day dish of monasteries, taken by torchlight with a split stick or a baited net; the Swedes still hold their feast of it in August.")
    return resized(d, K)


@sp("sea/shrimp", "sea/seahorse")
def shrimp():
    L = .09; Y = .2
    # the body's middle line: the carapace level, the tail's six rings bent down from the hump at the third
    line = [(.33, .0, .05, .034), (.26, .004, .062, .042), (.18, .008, .07, .046), (.1, .012, .073, .047), (.03, .018, .07, .045), (-.045, .024, .068, .043), (-.115, .016, .064, .04), (-.18, -.006, .057, .036), (-.235, -.04, .049, .031), (-.285, -.078, .041, .026), (-.33, -.112, .033, .021)]
    bone = lambda p: "body" if p[0] > 0 else "abd1" if p[0] > -.15 else "abd2" if p[0] > -.26 else "abd3"
    FR = {"o": [0, Y, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": .09}; W = {"wet": .55}
    sh = [{**s, **W} for s in chain([[x, Y + y, 0, ry, rz] for x, y, ry, rz in line[:5]], "@body", "cara", bone=bone, over=1.3, k=.02, pat="mottle", frame=FR)]
    sh += [{**s, **W} for s in chain([[x, Y + y, 0, ry, rz] for x, y, ry, rz in line[5:]], "@body", "ring", bone=bone, over=1.02, k=.006, pat="mottle", frame=FR)]
    for i, (x, y, ry, rz) in enumerate(line[4:]):           # (the rings' hind edges, and the flaps that hang down either side)
        a, b = line[max(0, i + 3)], line[min(len(line) - 1, i + 5)]; t = sl.rot_to([a[0] - b[0], a[1] - b[1], 0])
        sh.append(S("ell", id=f"edge{i}", bone=bone((x,)), c=[x - .034, Y + y - .012, 0], r=[.0035, ry * 1.25, rz * 1.3], rot=t, k=.001, kc=.0025, color="@band", op="paint"))
        if 0 < i < 6: sh.append(S("ell", id=f"flap{i}", bone=bone((x,)), c=[x, Y + y - ry * .74, rz * .6], r=[.036, ry * .42, .009], rot=[-10, 0, t[2]], k=.006, color="@body", mirror=True, **W))
        if 0 < i < 6: sh.append(S("horn", id=f"swimmeret{i}", bone=bone((x,)), pts=[[x, Y + y - ry * .9, .014, .007], [x - .008, Y + y - ry * 1.25, .018, .0065], [x - .024, Y + y - ry * 1.5, .016, 0]], color="@leg", aspect=.5, mirror=True))
    sh += [S("ell", id="saddle", c=[.1, Y + .085, 0], r=[.15, .03, .06], k=.001, kc=.02, color="@back", op="paint"),
           S("horn", id="rostrum", pts=[[.3, Y + .04, 0, .012], [.38, Y + .05, 0, .0095], [.46, Y + .062, 0, .006], [.54, Y + .084, 0, 0]], color="@back", aspect=.45),
           *[S("horn", id=f"rtooth{i}", pts=[[x, Y + .05 + .1 * max(0, x - .38), 0, .005], [x + .012, Y + .064 + .1 * max(0, x - .38), 0, .003], [x + .022, Y + .068 + .1 * max(0, x - .38), 0, 0]], color="@back") for i, x in enumerate((.25, .29, .33, .37, .41, .45))],
           S("tube", id="stalk", pts=[[.335, Y + .026, .018, .0085], [.358, Y + .032, .036, .009]], k=.004, color="@body", mirror=True), S("ell", id="eye", c=[.366, Y + .034, .044], r=[.0165, .0155, .0155], k=.002, color="@eye", mirror=True, wet=.9),
           # the long feelers thrown forward and back over the body, the two forked pairs, the scale beside each root
           S("horn", id="antenna", pts=[[.35, Y - .012, .026, .0065], [.45, Y - .005, .06, .005], [.6, Y + .05, .12, .0042], [.62, Y + .12, .2, .0038], [.45, Y + .19, .28, .0034], [.15, Y + .22, .33, .0028], [-.2, Y + .18, .35, .002], [-.5, Y + .1, .34, 0]], color="@feeler", bone="antL", mirror=True),
           S("ell", id="scale", c=[.4, Y - .008, .036], r=[.055, .005, .017], rot=[0, -8, 4], k=.003, color="@body", mirror=True),
           *[S("horn", id=f"antennule{i}", bone="antL", pts=[[.35, Y + .008, .014, .005], [.45, Y + .03 + e, .03 + f, .0038], [.58, Y + .07 + 2 * e, .05 + 2 * f, 0]], color="@feeler", mirror=True) for i, (e, f) in enumerate(((.0, .0), (.03, .012), (-.02, .025)))],
           S("ell", id="mouth", c=[.31, Y - .046, 0], r=[.045, .018, .022], k=.008, color="@leg")]
    for i, x in enumerate((.25, .2, .15, .1, .055)):        # (five pairs of legs, the first two with little pincers)
        hip, foot = [x, Y - .055, .024], [x + (.11, .07, .03, -.02, -.07)[i], .0, .085]; knee = [x + (.06, .045, .03, .0, -.03)[i], Y - .085 + .01 * i, .085]
        ank = lerp(knee, foot, .68); th = .0085 if i < 2 else .0068; bn = f"legL{i}"
        sh += [S("tube", id=f"femur{i}", bone=bn, pts=[hip + [th], knee + [th * .8]], k=.003, color="@leg", mirror=True), S("tube", id=f"tibia{i}", bone=bn, pts=[knee + [th * .8], ank + [th * .62]], k=.003, color="@leg", mirror=True),
               S("horn", id=f"claw{i}", bone=bn, pts=[ank + [th * .62], lerp(ank, foot, .6) + [th * .45], foot + [0]], color="@legtip", mirror=True)]
        if i < 2: sh.append(S("horn", id=f"pinch{i}", bone=bn, pts=[ank + [th * .55], [ank[0] + .03, ank[1] - .022, ank[2] - .012, th * .4], [ank[0] + .045, ank[1] - .05, ank[2] - .008, 0]], color="@legtip", mirror=True))
    X, Yt = -.335, Y - .116; q = lambda a, b, z=0: [X - a * .83 + b * .55, Yt - a * .55 - b * .83, z]     # (the fan: a along the tail's own slope, z sideways)
    sh += F([q(0, 0, .012), q(.13, 0, .006), q(.145, 0, 0), q(.13, 0, -.006), q(0, 0, -.012)], "@body", "telson", bone="fan", r=.0035, rays=False)
    sh += F([q(0, .004, .012), q(.08, .006, .06), q(.15, .008, .082), q(.165, .008, .055), q(.12, .006, .024), q(.02, .004, .008)], "@fan", "uropod", bone="fan", mirror=True, r=.003)
    R = Rig(); ball = lambda r: {"shape": "sphere", "size": {"r": r}}
    R.add("body", None, [0, Y, 0], shape=tube_part([.33, 0, 0], [0, 0, 0], .06, .05))
    R.add("abd1", "body", [-.01, .018, 0], shape=tube_part([0, 0, 0], [-.14, -.01, 0], .06, .05), anim={"axis": "z", "deg": 2, "speed": .4, "phase": 0})
    R.add("abd2", "abd1", [-.14, -.01, 0], shape=tube_part([0, 0, 0], [-.11, -.06, 0], .05, .035), anim={"axis": "z", "deg": 3, "speed": .4, "phase": -.5})
    R.add("abd3", "abd2", [-.11, -.06, 0], shape=tube_part([0, 0, 0], [-.07, -.05, 0], .035, .02), anim={"axis": "z", "deg": 3, "speed": .4, "phase": -1})
    R.add("fan", "abd3", [-.075, -.064, 0], shape=tube_part([0, 0, 0], [-.1, -.07, 0], .012, .006), anim={"axis": "z", "deg": 5, "speed": .4, "phase": -1.5})
    for nm, s in (("L", 1), ("R", -1)):
        R.add(f"ant{nm}", "body", [.35, -.005, s * .025], shape=ball(.01), anim={"axis": "y", "deg": 8, "speed": .5, "phase": 0 if s > 0 else 1.9})
        for i, x in enumerate((.25, .2, .15, .1, .055)):
            R.add(f"leg{nm}{i}", "body", [x, -.055, s * .024], shape=ball(.01), anim={"axis": "y", "deg": 10, "speed": 1.2, "phase": 0 if (i % 2 == 0) == (s > 0) else math.pi})
    d = {"name": "shrimp", "kind": "parts", "facet": False, "flags": {"print": "none", "legLen": Y * L},
         "colors": {"body": "#c8b49a", "back": "#9a7c5e", "band": "#a0563e", "leg": "#d8c4a6", "legtip": "#c87a4e", "feeler": "#b8643e", "fan": "#b8886a", "eye": "#0c0a08"},
         "coats": [{"name": "common prawn"}, {"name": "common prawn"}, {"name": "brown shrimp", "scale": .7, "body": "#9a8a6c", "back": "#6e6048", "band": "#7e6e52", "leg": "#a89878", "legtip": "#8a7a5a", "feeler": "#8a7654", "fan": "#857456"},
                   {"name": "cleaner shrimp", "scale": .7, "body": "#e8b04a", "back": "#c81e1a", "band": "#e8c890", "leg": "#e8a84a", "legtip": "#e8c070", "feeler": "#f4f0ea", "fan": "#c81e1a"}],
         "_coats": "COATS: the common prawn of rock pools; the brown shrimp of the mud flats, smaller, sand-coloured; the cleaner shrimp of warm reefs, a red back and white feelers",
         "_about": f"THE SHRIMP (2027-01-01, {BY}), here the common prawn, Palaemon serratus, 9 cm from its beak to the tail fan: THIN FROM SIDE TO SIDE where the crab and the lobster are broad, half clear as glass with rust-red bands, a SAW-TOOTHED BEAK curving up between the stalked eyes, feelers half again as long "
                   "as itself, and the HUMP of the tail's third ring from which it bends down to the fan -- clapped under, it shoots the animal backward. The first two of its five pairs of legs end in tiny pincers, paddles under the tail beat when it swims. Taken with push nets at low tide on all the coasts of Europe and boiled on board.",
         "parts": sl.scale_rig(R.parts, L), "sculpt": {"keep": [], "mesh": {"cell": round(.0045 * L, 6), "tris": [7000, 2000]}, "shape": [sl.scale_shape(s, L) for s in sh]}}
    return d


if __name__ == "__main__": main()
