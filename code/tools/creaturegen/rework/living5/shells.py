# shells.py (2027-01-01) [mussel oyster scallop] -- the three shellfish of the shore and the table, each at unit size with the sea helpers
# (rework/sea2/sl.py): a mussel its line of ellipsoids, an oyster its leaves of shell, a scallop a dome with the ribs laid over it
import sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "sea2")]
import sl
from sl import S, Rig, chain, add, mul, norm, math
from l5lib import sp, main, BY


def made(name, L, colors, coats, about, sh, tris, cell=.006, rig=None, **kw):
    R = Rig(); R.add("body", None, [0, 0, 0], shape={"shape": "sphere", "size": {"r": .3}})
    for p in rig or []: R.add(*p[:3], shape={"shape": "sphere", "size": {"r": .1}}, anim=p[3])
    return {"name": name, "kind": "parts", "facet": False, "flags": {"print": "none"}, "colors": colors, "coats": [coats[0], *coats], "parts": sl.scale_rig(R.parts, L), "_about": about, **kw,
            "sculpt": {"keep": [], "mesh": {"cell": round(cell * L, 6), "tris": tris}, "shape": [sl.scale_shape(s, L) for s in sh]}}


@sp("sea/mussel", "sea/lobster")
def mussel():
    rng = random.Random(4); sh = []
    # (a shell along its own line from the beak u = 0 to the round end: half height, half thickness)
    ST = [(.0, .03, .03), (.1, .075, .085), (.22, .115, .13), (.36, .15, .16), (.5, .17, .168), (.63, .178, .158), (.75, .17, .13), (.85, .145, .095), (.92, .105, .06)]
    CL = [(-.02, .1, .02, 20, 46, .5), (.1, .09, .09, 70, 36, .46), (.1, .09, -.1, -60, 32, .47), (-.13, .1, .09, 130, 40, .45), (-.12, .1, -.1, -125, 34, .44), (.17, .07, .0, 5, 30, .43), (-.18, .08, .0, 176, 36, .42),
          (.02, .07, .16, 95, 30, .41), (.0, .07, -.16, -88, 32, .42), (.05, .12, -.04, -30, 64, .42), (.17, .05, .14, 42, 24, .34), (-.16, .05, -.16, -140, 24, .35)]
    for i, (x, y, z, yaw, rise, ln) in enumerate(CL):
        a, e = math.radians(yaw), math.radians(rise); t = [math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)]; up = [-math.sin(e) * math.cos(a), math.cos(e), -math.sin(e) * math.sin(a)]
        at = lambda u, v=0: add(add([x, y, z], mul(t, u * ln)), mul(up, v * ln)); rot = sl.rot_to(t)
        sh += chain([at(u, .05 * math.sin(u * 3.1)) + [h * ln, w * ln] for u, h, w in ST], "@shell", f"m{i}_", over=1.25, k=.006)
        for j, (r, col) in enumerate(((.8, "@zoneA"), (.62, "@shell"), (.42, "@zoneB"), (.2, "@beak"))):   # (the years' growth, ring within ring about the beak)
            sh.append(S("ell", id=f"zone{i}_{j}", c=at(0), r=[r * ln, r * ln * .8, ln * .16], rot=rot, k=.001, kc=.006, color=col, op="paint"))
        sh.append(S("ell", id=f"seam{i}", c=at(.55, -.02), r=[ln * .56, ln * .22, .0035], rot=rot, k=.001, kc=.0015, color="@seam", op="paint"))
        sh.append(S("ell", id=f"lip{i}", c=at(.96, .04), r=[ln * .05, ln * .09, .0085], rot=rot, k=.003, color="@mantle"))
        for j in range(3): sh.append(S("horn", id=f"beard{i}_{j}", pts=[at(.16, -.1) + [.005], add(at(.1, -.25), [rng.uniform(-.02, .02), -.02, rng.uniform(-.02, .02)]) + [.004], [x + rng.uniform(-.07, .07), .05, z + rng.uniform(-.07, .07), 0]], color="@beard"))
    sh += [S("ell", id="rock", c=[0, .03, 0], r=[.47, .12, .4], k=.008, kc=.003, color="@rock"), S("ell", id="rockB", c=[-.2, .04, .12], r=[.27, .1, .26], k=.008, kc=.003, color="@rock"), S("box", id="sole", c=[0, -.2, 0], r=[.8, .2, .8], op="sub", k=.004, color="@rock")]
    for i in range(9):                                      # (barnacles on the stone)
        a = rng.uniform(0, 6.28); p = [.43 * math.cos(a), .07, .36 * math.sin(a)]; n = norm([p[0], .09, p[2]])
        sh.append(S("tube", id=f"barnacle{i}", pts=[add(p, mul(n, -.01)) + [.024], add(p, mul(n, .026)) + [.011]], k=.004, color="@barnacle"))
    sh.append(S("ell", id="rockSkin", c=[0, -.1, 0], r=[.7, .205, .7], k=.001, kc=.01, color="@rock", op="paint"))     # (the shells' growth rings reach into the stone: it takes its own colour back, its barnacles theirs)
    sh += [S("sphere", id=f"barnacleSkin{i}", c=q["pts"][1][:3], r=.03, k=.001, kc=.004, color="@barnacle", op="paint") for i, q in enumerate([q for q in sh if q["id"].startswith("barnacle")])]
    return made("mussel", .17, {"shell": "#1b2130", "zoneA": "#262e42", "zoneB": "#33343f", "beak": "#5e5a66", "seam": "#0c0e14", "mantle": "#d08a4a", "beard": "#5a4426", "rock": "#6e6a60", "barnacle": "#cfc8b6"},
                [{"name": "blue mussel"}, {"name": "brown mussel", "shell": "#4a3220", "zoneA": "#5e4228", "zoneB": "#6a4a30", "beak": "#a08058"}, {"name": "green-lipped mussel", "shell": "#2a3a2a", "zoneA": "#3a6a40", "zoneB": "#4a4630", "beak": "#8a7a50", "mantle": "#e0a070"}],
                f"MUSSELS (2027-01-01, {BY}), Mytilus edulis: a clump of a dozen, 5 to 7 cm each, on a stone of the tide line as they truly live -- each shell a long TEARDROP from the pointed beak to the round end, blue-black and zoned with its years' growth, its two halves open a crack to show the orange mantle, "
                "moored by a BEARD of brown threads it spins itself; barnacles between. Poor folk's meat of every northern coast, grown since the Middle Ages on ropes and posts in the bay of Aiguillon.", sh, [14000, 3000], cell=.0055)


@sp("sea/oyster", "sea/mussel")
def oyster():
    rng = random.Random(9); sh = []
    rim = lambda a: .44 + .045 * math.sin(2 * a + 1.1) + .03 * math.sin(3 * a + .4) - .06 * math.cos(a)        # (an outline no two share: a blunt point at the hinge, x back)

    def leaf(id, y, f, th, col, n=17, off=0, **kw):
        """one leaf of shell: a thin plate with a wavy, lifted edge"""
        out = [S("ell", id=id, c=[off, y, 0], r=[.43 * f, th, .37 * f], k=.02, color=col, **kw)]
        for i in range(n):
            a = 2 * math.pi * (i + rng.uniform(-.25, .25)) / n; r = rim(a) * f * rng.uniform(.93, 1.04)
            out.append(S("ell", id=f"{id}e{i}", c=[off + .82 * r * math.cos(a), y - .004 + rng.uniform(-.008, .012), .72 * r * math.sin(a)], r=[.105 * f, th * .62, .085 * f], rot=[rng.uniform(-10, 10), rng.uniform(-40, 40), rng.uniform(-8, 8)], k=.01, color=col, **kw))
        return out
    sh += [S("ell", id="cup", c=[0, .075, 0], r=[.37, .085, .31], k=.03, color="@under"), S("ell", id="hinge", c=[-.36, .1, .02], r=[.1, .055, .085], k=.03, color="@under")]
    sh += leaf("low", .06, .82, .024, "@under") + leaf("lowB", .095, .97, .022, "@shellB")
    for i, (y, f, off) in enumerate(((.132, .93, -.01), (.164, .78, -.04), (.19, .61, -.08), (.212, .44, -.125), (.23, .26, -.175))):
        sh += leaf(f"top{i}", y, f, .02, ("@shell", "@shellB")[i % 2], n=(17, 14, 12, 9, 6)[i], off=off, when="shut")
    o = {"when": "open"}                                   # (opened for the table: the hollow valve with the animal in it)
    sh += [S("ell", id="bowl", c=[.01, .135, 0], r=[.35, .05, .29], k=.01, color="@nacre", op="sub", **o), S("ell", id="pearly", c=[.01, .12, 0], r=[.37, .045, .31], k=.001, kc=.02, color="@nacre", op="paint", wet=.5, **o),
           S("ell", id="flesh", c=[.0, .1, 0], r=[.24, .038, .19], k=.012, color="@flesh", wet=.9, **o), S("ell", id="liver", c=[-.1, .115, .01], r=[.12, .034, .1], k=.02, color="@liver", wet=.9, **o), S("ell", id="muscle", c=[.06, .122, .05], r=[.055, .024, .05], k=.012, color="@muscle", wet=.8, **o)]
    for i in range(20):                                    # (the dark frill of the gills round its edge)
        a = 2 * math.pi * i / 20; sh.append(S("ell", id=f"frill{i}", c=[.25 * math.cos(a), .108 + .008 * (i % 2), .2 * math.sin(a)], r=[.045, .012, .02], rot=[0, -math.degrees(a) + 90, 0], k=.006, color="@gill", wet=.9, **o))
    sh.append(S("ell", id="pearl", c=[.17, .145, -.06], r=[.032, .032, .032], k=.001, color="@pearl", wet=1.0, when="pearl"))
    sh.append(S("box", id="sole", c=[0, -.1, 0], r=[.8, .1, .8], op="sub", k=.004, color="@under"))
    sh.append(S("ell", id="foot", c=[0, .03, 0], r=[.2, .035, .17], k=.03, color="@under"))
    return made("oyster", .1, {"shell": "#8a8578", "shellB": "#a59c88", "under": "#beb5a2", "nacre": "#e6e4e0", "flesh": "#cfc6ae", "liver": "#8a8462", "muscle": "#e4dac4", "gill": "#4a4a46", "pearl": "#f6f0e6"},
                [{"name": "flat oyster"}, {"name": "flat oyster, greenish", "shell": "#76806c", "shellB": "#98a088"}, {"name": "flat oyster, reddish", "shell": "#8e7264", "shellB": "#b0988a"}],
                f"THE FLAT OYSTER, Ostrea edulis (2027-01-01, {BY}), 10 cm: a round, rough shell of LEAF UPON LEAF, grey and buff, no two alike; the lower valve hollow and grown fast to the ground, the upper a flat lid. Variant `open`: shucked, as the table has it -- the smooth white mother-of-pearl, "
                "the grey-green meat with its dark frill and the pale muscle that held the lid; `with a pearl`: as divers hope for. Roman villas kept them in ponds, London apprentices lived on them.", sh, [12000, 2600], cell=.006, params={"shut": True, "open": False, "pearl": False},
                variants={"open": {"params": {"shut": False, "open": True}}, "with a pearl": {"params": {"shut": False, "open": True, "pearl": True}}})


@sp("sea/scallop", "sea/oyster")
def scallop():
    sh = []; N = 15; H = [-.4, 0]                           # (the hinge, where the ribs run together)
    # the outline seen from above, from the hinge: a fan of 104 degrees with a round front
    R0 = .46; edge = lambda a: [.02 + R0 * math.cos(a), R0 * 1.06 * math.sin(a)]
    for nm, sg, y, dome, bone in (("low", -1, .125, .075, "body"), ("top", 1, .195, .07, "lid")):        # (two lenses, one in the other: their rims stand apart, the gape between)
        sh += [S("ell", id=nm, bone=bone, c=[.02, y, 0], r=[R0, dome, R0 * 1.06], k=.008, color="@" + nm), S("ell", id=nm + "Umbo", bone=bone, c=[-.3, y + sg * .01, 0], r=[.15, dome * .7, .16], k=.04, color="@" + nm)]
        for j in range(N):
            a = math.radians(-148 + 296 * j / (N - 1)); e = edge(a); pts = []
            for q in range(8):                              # (a rib over the dome, half sunk in it, a little past the rim)
                t = .1 + .92 * q / 7; x, z = H[0] + (e[0] - H[0]) * t, e[1] * t; h = 1 - ((x - .02) / R0) ** 2 - (z / (R0 * 1.06)) ** 2
                pts.append([x, y + sg * (dome * math.sqrt(max(0, h)) if h > .004 else .002) - sg * .006 * t, z, .006 + .028 * t * (.55 + .45 * math.cos(a / 2))])
            sh.append(S("tube", id=f"{nm}Rib{j}", bone=bone, pts=pts, k=.007, color="@" + nm))
        for j, (r, col) in enumerate(((.78, "B"), (.7, ""), (.5, "B"), (.43, ""), (.22, "B"))):
            sh.append(S("ell", id=f"{nm}Ring{j}", bone=bone, c=[H[0], y + sg * .15, 0], r=[r, .165, r * 1.15], k=.001, kc=.012, color="@" + nm + col, op="paint"))
    sh += [S("ell", id="bowl", c=[.0, .095, 0], r=[R0 * .78, .08, R0 * .82], k=.03, color="@low"), S("ell", id="ear", bone="lid", c=[-.375, .19, .15], r=[.075, .016, .14], rot=[0, 8, 0], k=.006, color="@ear", mirror=True), S("box", id="back", c=[-.56, .18, 0], r=[.12, .3, .5], op="sub", k=.004, color="@ear")]
    sh += [S("ell", id="mantle", c=[.02, .16, 0], r=[R0 * .95, .022, R0 * 1.0], k=.004, color="@mantle", wet=.6)]
    for j in range(31):                                    # (the row of blue eyes and the fringe of feelers in the gape)
        a = math.radians(-125 + 250 * j / 30); e = edge(a); q = lambda f, y: [.02 + (e[0] - .02) * f, y, e[1] * f]
        sh.append(S("ell", id=f"eye{j}", c=q(.965, .163), r=[.0095, .0095, .0095], k=.001, color="@eye", wet=1.0))
        for m in (0, 1): sh.append(S("horn", id=f"feeler{j}_{m}", pts=[q(.93, .153 + .016 * m) + [.0045], q(1.01, .151 + .02 * m) + [.0035], q(1.08 + .03 * ((j * 7) % 3), .15 + .05 * m) + [0]], color="@feeler"))
    sh.append(S("ell", id="foot", c=[0, .02, 0], r=[.12, .022, .12], k=.01, color="@low"))
    return made("scallop", .12, {"top": "#b0583a", "topB": "#d89a78", "low": "#ecdcc8", "lowB": "#d8a888", "ear": "#a8604a", "inner": "#f0e4d8", "mantle": "#c89a80", "eye": "#3a78d0", "feeler": "#e8d4c0"},
                [{"name": "great scallop"}, {"name": "scallop, purple", "top": "#7a3a58", "topB": "#b88aa0", "ear": "#8a4a66"}, {"name": "scallop, orange", "top": "#d87a2a", "topB": "#f0b878", "ear": "#c8742e"}],
                f"THE GREAT SCALLOP, Pecten maximus (2027-01-01, {BY}), 12 cm, open and alert on the sea floor: a fan of FIFTEEN RIBS from the hinge, two square EARS beside it, the upper valve flat and red-brown, the lower deeply domed and pale; in the gape a fringe of feelers and a row of tiny BLUE EYES. It swims, clapping its "
                "halves together, as no other shellfish does. Its empty shell is the badge of the pilgrims to Santiago, and Venus came ashore on one.", sh, [13000, 2800], cell=.0055, rig=[("lid", "body", [-.4, .18, 0], {"axis": "z", "deg": 2.5, "speed": .5, "phase": 0})])


if __name__ == "__main__": main()
