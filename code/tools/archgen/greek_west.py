# THE GREEK TEMPLES OF SICILY AND ITALY, AS THEY STAND (2026-12-26): not restored -- roofless, the stone bare of its stucco:
#   temple-of-concordia  Agrigento, c. 440-430 BC -- the best kept, a church from 597 on, its cella walls cut into arches
#   temple-of-segesta    Segesta, c. 420 BC -- never finished: no cella, no flutes, the lifting bosses still on its steps
#   temple-of-hera-ii    Paestum, c. 460-450 BC ("Neptune") -- two storeys of columns in its cella still standing
#   temple-of-poseidon   Sounion, 444-440 BC -- the marble columns left on the cape
#     python3 code/tools/archgen/greek_west.py [name...]
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, op, at, ROUND, FLAT, wall_at
from monument import Site, box, heightfield, lines

Q = math.pi / 2


def apron(S, W, L, about, m=9.0, drop=.55, seed=1):
    """the ground the temple stands on: a low rise falling away to the edges, uneven"""
    R = random.Random(seed); ph = [(R.uniform(.12, .3), R.uniform(.12, .3), R.uniform(0, 6)) for _ in range(5)]
    X, Z = W / 2 + m, L / 2 + m; i0, j0 = W / 2 + 1.2, L / 2 + 1.2
    def f(x, z):
        o = max(abs(x) - i0, abs(z) - j0, 0) / (m - 1.2)
        n = sum(math.sin(a * x + b * z + p) for a, b, p in ph) / 5
        return (1.0 - o * o * (3 - 2 * o)) * drop + n * .25 * min(1, o * 2) + (0 if o < .999 else 0)
    S.D.add("ground", heightfield(lines(-X, X, 2.4, -i0, i0), lines(-Z, Z, 2.6, -j0, j0), lambda x, z: max(.0, f(x, z))), about=about)
    S.D.first(["ground"]); return drop


def peripteral(S, W, L, front, side, D, colH, entH, cornH, steps, stepH, stepOut, y0, *, inset=None, cornOut=.45, sides=20, pitch=13.0, gables=True, entDepth=1.12):
    """the ring: crepidoma on `y0`, columns, entablature with triglyphs, and the two gable walls left of the roof"""
    A = S.D.add; inset = inset or D * .56; base = y0 + steps * stepH
    A("crepidoma", {"type": "crepidoma", "width": W, "length": L, "steps": steps, "stepH": stepH, "stepOut": stepOut, "at": [at(0, y0, 0)]}, about=f"the {('three', 'four')[steps - 3] if steps in (3, 4) else steps}-stepped platform, its top step the floor")
    A("peristyle", {"type": "colonnade", "plan": "peristyle", "order": "doric", "front": front, "side": side, "width": r4(W - 2 * inset), "length": r4(L - 2 * inset), "columnR": r4(D / 2), "height": colH, "sides": sides,
                    "entablature": {"h": entH, "depth": r4(D * entDepth), "cornice": {"h": cornH, "out": cornOut}, "triglyphs": {"w": r4(D * .46), "d": .12}}, "at": [at(0, base, 0)]}, about=f"the {2 * (front + side) - 4} COLUMNS, {front} by {side}, their architrave, triglyph frieze and cornice")
    top = base + colH + entH + cornH; w = W - 2 * inset + D * entDepth + 2 * cornOut
    if gables:
        t = D * .72; z = L / 2 - inset - (D * entDepth / 2 - t / 2)
        A("gables", {"type": "roof", "form": "gable", "width": r4(w), "length": r4(t), "pitch": pitch, "rake": {"h": r4(cornH), "out": r4(cornOut)}, "at": [at(0, top, s * (L / 2 - inset + D * entDepth / 2 - t / 2 - .12)) for s in (-1, 1)]}, about="the two PEDIMENTS, all that is left of the roof")
    return base, top


def write(S, about, rules, pal, **kw):
    S.write(about, [{"parts": ["ground"], "pattern": "materials/grass", "palette": "epidaurus-scrub", "scale": 1.3, "_about": "dry grass"}] + rules, {"color": pal[0], "accent": pal[2], "pat": "ashlar"}, **kw)


GIRGENTI = ["#cda56c", "#b98f58", "#97713f", "#e0bf8a"]      # Agrigento's shelly yellow calcarenite
SEGESTA = ["#cbb489", "#b79f74", "#94805b", "#ddc9a1"]
PAESTUM = ["#cfb58a", "#bba074", "#97805a", "#e2cda6"]       # Paestum's travertine
AGRILEZA = ["#e8e3d8", "#d6d0c3", "#b5ae9f", "#f4f0e8"]      # Sounion's white marble, which has no iron to gild it


# MEASURED (Wikipedia; Mertens 1984): 39.42 by 16.92 m on a crepidoma of four steps, six by thirteen columns 6.7 m high (6 m the shafts), 8.93 m
# from the floor to the cornice; the cella 28.36 by 9.40 m between two porches of two columns in antis, a stair to the roof either side of
# its door; twelve arches cut in its walls when Bishop Gregory made it a church in 597, taken down again as a church in 1748.
# ESTIMATED: the column's 1.42 m, the pitch (13 deg), the cella walls' height (6.9 m), the graves' places in the floor.
def concordia():
    S = Site("temple-of-concordia", "Temple of Concordia"); A = S.D.add
    W, L, D = 16.92, 39.42, 1.42
    g = apron(S, W + 5, L + 5, "the rock ridge of the southern walls")
    base, top = peripteral(S, W, L, 6, 13, D, 6.70, 1.72, .51, 4, .47, .5, g - .2, inset=.86)
    cw, cl, t, h = 9.40, 28.36, .95, 6.9
    naos = 17.6; ops = [op(naos / 2 + (k - 2.5) * 2.75, 1.75, .0, 3.0, ROUND, glass=False) for k in range(6)]
    A("cella sides", {"type": "wall", "width": naos, "height": h, "thickness": t, "openings": ops, "at": [wall_at(s * (cw / 2 - t / 2), base, 0, Q, t) for s in (-1, 1)]},
      about="the CELLA's long walls, six arches cut through each in 597, when it became the church of Saints Peter and Paul")
    A("antae", box(t, (cl - naos) / 2, h, [at(sx * (cw / 2 - t / 2), base, sz * (naos / 2 + (cl - naos) / 4)) for sx in (-1, 1) for sz in (-1, 1)]), about="the walls run on past it as the porches' sides")
    A("cella front", {"type": "wall", "width": r4(cw - 2 * t), "height": h, "thickness": 1.6, "openings": [op((cw - 2 * t) / 2, 2.6, 0, 5.2, FLAT, glass=False)], "beam": 4.0, "at": [wall_at(0, base, naos / 2 - .8, 0, 1.6)]}, about="the door wall; in its two piers stairs climbed to the roof")
    A("cella back", {"type": "wall", "width": r4(cw - 2 * t), "height": h, "thickness": 1.0, "openings": [op((cw - 2 * t) / 2, 2.4, 0, 3.4, ROUND, glass=False)], "at": [wall_at(0, base, -naos / 2 + .5, 0, 1.0)]}, about="the back wall, broken through when the church was turned round")
    A("porch columns", {"type": "colonnade", "order": "doric", "count": 2, "spacing": 2.75, "columnR": .62, "height": 5.7, "sides": 20, "entablature": {"h": 1.15, "depth": .95}, "at": [at(0, base, s * (cl / 2 - .7)) for s in (-1, 1)]}, about="two columns between the walls' ends, before and behind")
    A("porch architraves", box(1.96, .95, 1.15, [at(sx * 2.8, base + 5.7, sz * (cl / 2 - .7)) for sx in (-1, 1) for sz in (-1, 1)]))
    A("graves", box(.62, 1.75, .05, [at(x, base, z) for x, z in ((-1.8, -4.5), (-.7, -4.4), (.6, -4.6), (1.7, -4.5), (-1.2, -1.4), (.4, -1.6))]), about="the graves cut in the floor under the church")
    write(S, "THE TEMPLE OF CONCORDIA, Agrigento (c. 440-430 BC; +z the east): the best preserved temple of the Greek West, six by thirteen DORIC columns on a platform of four steps, 39.42 by 16.92 m, "
             "with both its PEDIMENTS -- because Bishop Gregory made it the church of Saints Peter and Paul in 597, walling up the colonnade and cutting six round ARCHES through each long wall of the cella; "
             "the walling was taken down in 1748, the arches stayed. Yellow shelly sandstone, once under white stucco and paint. The name was given it from a Latin inscription found near by: whose temple it was nobody knows. (code/tools/archgen/greek_west.py)",
          [{"parts": ["graves"], "color": "#7e6238", "accent": "#5f4a2a", "pat": "marble"},
           {"parts": ["peristyle shafts", "porch columns shafts"], "count": 20, "pattern": "stone/fluted", "palette": GIRGENTI},
           {"parts": ["cella sides", "cella front", "cella back", "antae"], "pattern": "stone/ashlar", "palette": GIRGENTI, "scale": 1.1},
           {"pattern": "stone/ashlar", "palette": GIRGENTI, "scale": 1.4, "_about": "the Agrigento calcarenite, bare of its stucco"}], GIRGENTI, era="-435-today", region="Italy")


# MEASURED (Wikipedia; Mertens 1984): six by fourteen columns 9.36 m high and 1.95 thick on a stylobate 23.12 by 58.04 m, three steps;
# the entablature 3.58 m with its cornice. The shafts were never fluted, the bosses the blocks were lifted by never cut off, no cella built.
def segesta():
    S = Site("temple-of-segesta", "Temple of Segesta"); A = S.D.add
    W, L, D, sh, so = 23.12, 58.04, 1.95, .44, .46
    g = apron(S, W + 5, L + 5, "the hill outside the city, over the ravine", seed=4)
    base, top = peripteral(S, W, L, 6, 14, D, 9.36, 2.85, .73, 3, sh, so, g - .15, inset=1.1, sides=24, cornOut=.55)
    # the bosses on the steps' faces: two a block
    P = []
    for k in range(3):
        y = base - (k + 1) * sh + .1; hw, hl = W / 2 + k * so, L / 2 + k * so
        nx, nz = int(2 * hw / 1.45), int(2 * hl / 1.45)
        P += [at((i + .5) * 2 * hw / nx - hw, y, s * (hl + .06)) for i in range(nx) for s in (-1, 1)]
        P += [at(s * (hw + .06), y, (i + .5) * 2 * hl / nz - hl, Q) for i in range(nz) for s in (-1, 1)]
    A("bosses", box(.26, .14, .2, P), about="the LIFTING BOSSES the ropes went round, still on every block: they were cut off last, and here never")
    A("inside", box(W - 6.2, L - 6.6, .06, [at(0, base - .02, 0)], walked=True), about="bare earth where the cella would have stood")
    write(S, "THE TEMPLE OF SEGESTA (c. 420 BC; +z the east): six by fourteen DORIC columns 9.36 m high, 23.12 by 58.04 m, alone on its hill -- built by the Elymians, who were no Greeks, "
             "and never finished: the shafts were not FLUTED, the BOSSES the blocks were lifted by were never dressed off the steps, and inside the ring nothing was built at all. Work stopped when Carthage and Selinus fell on the city in 416-409. "
             "Entablature and pediments stand complete; there was never a roof. (code/tools/archgen/greek_west.py)",
          [{"parts": ["inside"], "pattern": "materials/grass", "palette": "epidaurus-scrub", "scale": 1.1},
           {"parts": ["peristyle shafts"], "pattern": "stone/travertine drums", "palette": SEGESTA, "_about": "the unfluted shafts, drum on drum"},
           {"pattern": "stone/ashlar", "palette": SEGESTA, "scale": 1.6}], SEGESTA, era="-420-today", region="Italy")


# MEASURED (Wikipedia; Mertens 2006): 24.26 (24.46) by 59.98 m, six by fourteen columns 8.88 m high, near 2.1 m thick at the foot and 1.5 at the
# head, 24 flutes; entablature 3.8 m with its cornice; a cella with two rows of seven columns in two storeys, two of its columns in antis at each end;
# three steps of 0.45 m. ESTIMATED: cella 13.4 by 45 m, its walls standing 2.0 m (their courses are robbed), the inner columns' sizes (6.0 and 3.4 m).
def hera():
    S = Site("temple-of-hera-ii", "Temple of Hera II, Paestum"); A = S.D.add
    W, L, D = 24.26, 59.98, 2.07
    g = apron(S, W + 5, L + 5, "the plain of the Sele, inside Poseidonia's walls", seed=7, drop=.3)
    base, top = peripteral(S, W, L, 6, 14, D, 8.88, 3.0, .85, 3, .45, .45, g - .22, inset=1.2, sides=24, cornOut=.55)
    cw, cl, t = 13.4, 45.0, 1.05; naos = 28.5; zc = 0.0
    A("cella step", box(cw + .5, cl - .4, .42, [at(0, base, zc)], walked=True)); f = base + .42
    A("cella walls", box(t, cl - 1.6, 1.9, [at(s * (cw / 2 - t / 2), f, zc) for s in (-1, 1)]), about="the CELLA's walls, robbed down to a few courses")
    A("cross walls", box(4.1, t, 1.9, [at(sx * 3.6, f, sz * naos / 2) for sx in (-1, 1) for sz in (-1, 1)]))
    A("anta piers", box(t + .25, 1.6, 7.2, [at(sx * (cw / 2 - t / 2), f, sz * (cl / 2 - .8)) for sx in (-1, 1) for sz in (-1, 1)]))
    A("porch columns", {"type": "colonnade", "order": "doric", "count": 2, "spacing": 4.3, "columnR": .92, "height": 7.2, "sides": 24, "entablature": {"h": 1.3, "depth": 1.5}, "at": [at(0, f, s * (cl / 2 - .8)) for s in (-1, 1)]}, about="two columns between the walls' ends, before and behind")
    A("porch architraves", box(3.5, 1.5, 1.3, [at(sx * 5.0, f + 7.2, sz * (cl / 2 - .8)) for sx in (-1, 1) for sz in (-1, 1)]))
    n, sp, x = 7, 3.55, 2.9
    A("inner colonnade", {"type": "colonnade", "order": "doric", "count": n, "spacing": sp, "columnR": .72, "height": 6.0, "sides": 16, "entablature": {"h": .85, "depth": 1.25}, "at": [at(s * x, f, zc, Q) for s in (-1, 1)]}, about="THE TWO STOREYS of columns that carried the cella's roof, the lower with 16 flutes")
    A("inner colonnade upper", {"type": "colonnade", "order": "doric", "count": 5, "spacing": sp, "columnR": .5, "height": 3.1, "sides": 16, "entablature": {"h": .55, "depth": .95}, "at": [at(x, f + 6.85, zc + .0, Q), at(-x, f + 6.85, zc, Q)]}, about="the upper storey, standing on the lower's architrave")
    A("altar", box(8.5, 3.2, 1.1, [at(0, g - .05, L / 2 + 5.3)]), about="the altar's foundation before the east front")
    write(S, "THE SECOND TEMPLE OF HERA AT PAESTUM (c. 460-450 BC; +z the east), long called NEPTUNE's: 24.26 by 59.98 m, six by fourteen thickset DORIC columns 8.88 m high with twenty-four flutes, "
             "under a heavy entablature and both PEDIMENTS, in a travertine gone the colour of honey. Inside, two rows of columns in TWO STOREYS, the only ones left standing in any Greek temple but Aegina's, show how a wide cella was roofed. "
             "An altar lies before its east front. (code/tools/archgen/greek_west.py)",
          [{"parts": ["peristyle shafts", "porch columns shafts"], "count": 24, "pattern": "stone/fluted", "palette": PAESTUM},
           {"parts": ["inner colonnade shafts", "inner colonnade upper shafts"], "count": 16, "pattern": "stone/fluted", "palette": PAESTUM},
           {"pattern": "stone/ashlar", "palette": PAESTUM, "scale": 1.6}], PAESTUM, era="-455-today", region="Italy")


# MEASURED (Wikipedia; Plommer; Dinsmoor): the stylobate 13.47 by 31.12 m (Wikipedia: 13.06 by 30.20 between the axes' lines), six by thirteen columns 6.10 m
# high, 1.04 m thick with only sixteen flutes; fifteen stand today: nine on the south side, some of the north, and an anta pier with two
# columns' architrave of the pronaos. ESTIMATED: which stand, the height of the anta. The older poros temple's platform is under it.
def sounion():
    S = Site("temple-of-poseidon", "Temple of Poseidon, Sounion"); A = S.D.add
    W, L, D, cH = 13.47, 31.12, 1.04, 6.10
    g = apron(S, W + 6, L + 6, "the crown of the cape, sixty metres over the sea", seed=9, drop=.9)
    y0 = g - .15; A("poros platform", box(W + 5.0, L + 4.0, .35, [at(.6, y0 - .1, 0)], walked=True), about="the platform of the older temple the Persians burned in 480"); y0 += .25
    A("crepidoma", {"type": "crepidoma", "width": W, "length": L, "steps": 3, "stepH": .33, "stepOut": .33, "at": [at(0, y0, 0)]}, about="three steps of marble"); base = y0 + .99
    ins = .62; X = W / 2 - ins; dz = (L - 2 * ins) / 12; Z = lambda i: L / 2 - ins - i * dz
    south = list(range(2, 11)); north = [2, 3, 4, 5]
    def row(nm, x, ks, about=None):
        A(nm, {"type": "colonnade", "order": "doric", "count": len(ks), "spacing": r4(dz), "columnR": r4(D / 2), "height": cH, "sides": 16, "entablature": {"h": .84, "depth": .98}, "at": [at(x, base, (Z(ks[0]) + Z(ks[-1])) / 2, Q)]}, about=about)
    row("south columns", X, south, "THE NINE COLUMNS of the south side, over the sea, with their architrave"); row("north columns", -X, north, "four of the north side")
    A("lone columns", {"type": "colonnade", "order": "doric", "count": 2, "spacing": r4(dz * 5), "columnR": r4(D / 2), "height": cH, "sides": 16, "at": [at(-X, base, (Z(7) + Z(12)) / 2, Q)]})
    A("anta", box(.95, 1.5, 5.9, [at(3.05, base, L / 2 - 7.4)]), about="the south ANTA of the porch before the cella; on it hundreds of names are cut, one of them BYRON's")
    A("pronaos column", {"type": "colonnade", "order": "doric", "count": 2, "spacing": 2.7, "columnR": .47, "height": 5.9, "sides": 16, "entablature": {"h": .8, "depth": .9}, "at": [at(.0, base, L / 2 - 6.95)]})
    A("anta architrave", box(2.3, .9, .8, [at(2.6, base + 5.9, L / 2 - 6.95)]))
    A("cella foundations", box(.85, 17.5, .32, [at(s * 3.95, base, -1.2) for s in (-1, 1)]), about="the cella's walls, a course of them")
    A("cella foundation ends", box(7.1, .85, .32, [at(0, base, -1.2 - 8.4)]))
    R_ = random.Random(3)
    A("drums", {"type": "column", "radius": .5, "height": .72, "sides": 16, "taper": .97, "at": [at(x, g - .2, z) for x, z in ((-8.6, 13.2), (-9.2, 10.4), (-8.9, -9.8), (8.9, 17.2), (-9.7, -13.6))]}, about="drums fallen from the columns")
    A("byron", box(.34, .015, .1, [at(3.05, base + 1.72, L / 2 - 7.4 + .756)]), about="the name cut there in 1810 or 1811")
    write(S, "THE TEMPLE OF POSEIDON ON CAPE SOUNION (444-440 BC; +z the east), the first of Athens a ship saw coming home: six by thirteen slender DORIC columns of Agrileza marble, 6.10 m high with only sixteen flutes, on a stylobate 13.47 by 31.12 m, "
             "over the platform of an older temple the Persians burned. What stands is fifteen columns -- NINE of the south side in one row over the sea -- and the ANTA where Lord BYRON cut his name. The marble has no iron in it and has stayed white. (code/tools/archgen/greek_west.py)",
          [{"parts": ["byron"], "color": "#8b8577", "accent": "#6f6a5e", "pat": "marble"},
           {"parts": ["poros platform"], "pattern": "stone/ashlar", "palette": ["#b9a27a", "#a48d66", "#87734f", "#cdb891"]},
           {"parts": ["south columns shafts", "north columns shafts", "lone columns shafts", "pronaos column shafts", "drums"], "count": 16, "pattern": "stone/fluted", "palette": AGRILEZA},
           {"pattern": "stone/ashlar", "palette": AGRILEZA, "scale": 1.3}], AGRILEZA, era="-440-today", region="Greece")


ALL = {"temple-of-concordia": concordia, "temple-of-segesta": segesta, "temple-of-hera-ii": hera, "temple-of-poseidon": sounion}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
