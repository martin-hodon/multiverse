# THREE ROMAN AMPHITHEATRES STILL IN USE (2026-12-26), one builder, `arena`, on the oval of pula.py:
#   verona-arena  c. AD 30, pink and white limestone; of its outer ring four bays are left, the "Ala"
#   nimes-arena   c. AD 100, 133 by 101 m, two storeys of sixty arches under an attic with the masts' brackets
#   arles-arena   c. AD 90, 136 by 109 m, sixty arches on two storeys; three of the four towers of its years as a fortress
#     python3 code/tools/archgen/amphitheatres.py [name...]
# MEASURED (Wikipedia): Verona 152.43 by 123.23 m with the outer ring, 138.77 by 109.52 without, the field 75.68 by 44.43, 72 arches; Nimes 133 by 101 m, 21 high, field 68 by 38, 34 rows, 60 arches a storey; Arles 136 by 109 m, 60 arches a storey.
# WELL KNOWN: Verona's 44 rows, the Ala 30.75 m high in three storeys. ESTIMATED: the storeys' heights, wall thickness (1.9 m), Arles' field (69 by 40 m) and rows, one ring gallery on each storey, where the ways through the seats are.
# CHANGED: a way to the seats at eight bays, one to the upper gallery at four (the real ones have many, with stairs in the walls). NOT BUILT: the inner radial vaults (the seats are solid), the drains, today's stages.
# THE FRAME: the long axis is x. `s` is the distance in from the outer face.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, at
from monument import Site, box
RD = {"profile": "semicircular"}


class Oval:
    """an oval of N bays all alike, struck from four centres (pula.py): NE to an end, NS to a side"""
    def __init__(o, AO, BO, NE, NS):
        o.NE, o.NS, o.N = NE, NS, 2 * (NE + NS); lay = lambda al: (lambda c: (c, c * math.tan(al), AO - c))((AO - BO) / (1 + math.tan(al) - 1 / math.cos(al)))
        def mis(al): c, d, r = lay(al); K = math.hypot(c, d); return r * 2 * al / NE - (r + K) * (math.pi - 2 * al) / NS
        lo, hi = math.radians(28), math.radians(64)
        for _ in range(60): m = (lo + hi) / 2; lo, hi = (lo, m) if mis(m) > 0 else (m, hi)
        o.c, o.d, o.R = (round(v, 3) for v in lay((lo + hi) / 2)); o.K = math.hypot(o.c, o.d); al = math.atan2(o.d, o.c); be = math.pi / 2 - al; o.spec = {"c": o.c, "d": o.d, "ends": NE, "sides": NS}
        o.arcs = [(NE, 2 * al / NE, math.pi / 2 - al, (o.c, 0), 0), (NS, 2 * be / NS, math.pi / 2 + al, (0, o.d), 1), (NE, 2 * al / NE, 3 * math.pi / 2 - al, (-o.c, 0), 0), (NS, 2 * be / NS, 3 * math.pi / 2 + al, (0, -o.d), 1)]
    def pt(o, k, s, f=0.0):
        g = (k + (o.NE - 1) // 2) % o.N
        for n, a, y0, C, side in o.arcs:
            if g < n: break
            g -= n
        R = o.R - s + (o.K if side else 0); y = y0 + (g + .5 + f) * a; return C[0] + R * math.sin(y), C[1] + R * math.cos(y), y


def arena(name, title, AO, BO, CAV, NE, NS, rows, run, rise, first, Y1, YW, YT, *, arch, pal, about, facts, era, region, attic=True, more=None, sand="sandstone", W=1.9):
    """rows of seats from the field out; Y1 about where the upper gallery lies, YW the second storey's head, YT the wall's"""
    S = Site(name, title); A = S.D.add; O = Oval(AO, BO, NE, NS); N = O.N; ALL = list(range(N)); q = N // 4; GATES = [0, q, 2 * q, 3 * q]
    def ring(nm, typ, s_in, s_out, about=None, **kw): A(nm, {"type": typ, "oval": O.spec, "rInner": r4(O.R - s_in), "rOuter": r4(O.R - s_out), **({"polygon": True, "glass": False} if typ == "ring" else {}), **kw}, about=about)
    h = lambda k: first + k * rise; s0 = CAV - 1.5; sk = lambda k: s0 - k * run; se = sk(rows); k2 = round((Y1 - first) / rise); YF = h(k2); Yt = h(rows - 1); o1, o2 = q // 4, q - q // 4; V1 = [g + o for g in GATES for o in (o1, o2)]; V2 = [g + q // 2 for g in GATES]
    def seats(nm, k0, k1, bays, soffit=None, about=None): ring(nm, "steps", sk(k0), sk(k1), about, run=run, rising="out", base=0, first=r4(h(k0)), top=r4(h(k1 - 1)), steps=k1 - k0, solid=True, at=bays, **({"soffit": [r4(v) for v in soffit]} if soffit else {}))
    ring("ground", "ring", CAV + .02, 0, "the ground, inside and out", height=.3, y=-.3, solid=True, walked=True); ring("outer apron", "ring", .05, -9.0 if not more else -16.0, height=.3, y=-.3, solid=True, walked=True)
    # the outer wall, its orders
    (w1, p1), (w2, p2) = arch; ring("first storey", "ring", W, 0, f"THE FIRST STOREY, {N} arches", height=r4(YF), y=0, opening={"width": w1, "springing": p1, "head": RD, "glass": False}, at=ALL)
    ring("second storey", "ring", W, .12, f"THE SECOND, {N} more", height=r4(YW - YF), y=r4(YF), opening={"width": w2, "sill": .95, "springing": p2, "head": RD, "glass": False}, at=ALL); ring("attic", "ring", W - .5, .2, "the attic", height=r4(YT - YW), y=r4(YW), solid=True, at=ALL)
    for i, (y, hh, o) in enumerate(((YF - .7, .72, .5), (YF + .72, .24, .2), (YW - .6, .62, .45), (YT - .02, .4, .35), (-.02, .55, .2))): ring(f"cornice {i + 1}", "ring", .3, -o, "the cornices between the storeys" if not i else None, height=hh, y=r4(y), solid=True, at=ALL if i < 4 else [k for k in ALL if k not in GATES])
    P = lambda s, y: [at(x, y, z, a) for x, z, a in (O.pt(k, s, .5) for k in ALL)]
    A("pilasters", box(1.0, .6, YF - 1.7, P(-.1, .5)), about="flat pilasters below"); A("pilaster capitals", box(1.3, .8, .5, P(-.1, r4(YF - 1.2)))); A("half columns", {"type": "colonnade", "count": 1, "spacing": 1, "order": "doric", "columnR": .46, "height": r4(YW - YF - 1.56), "sides": 14, "at": P(.0, r4(YF + .96))}, about="half columns above")
    imp = [at(x, r4(p1 - .3), z, a) for k in ALL if k not in GATES for f in (-(w1 / 2 + .45) / 6.2, (w1 / 2 + .45) / 6.2) for x, z, a in (O.pt(k, W / 2, f),)]; A("impost stones", box(.9, W + .24, .3, imp))
    if attic: A("mast brackets", box(.55, .8, .7, [at(x, r4(YT - 1.5), z, a) for k in ALL for f in (-.25, .25) for x, z, a in (O.pt(k, .12, f),)]), about="the brackets, pierced for the masts that spread an awning over the crowd")
    # the two ring galleries behind it, the walk on top
    ring("upper gallery floor", "ring", se + .1, W - .1, "THE RING GALLERY behind the arches, one on each storey, the crowd's way round", height=.6, y=r4(YF - .6), solid=True, walked=True, at=ALL); ring("top walk", "ring", se + .1, W - .6, height=.5, y=r4(Yt - .5), solid=True, walked=True, at=ALL)
    A("gallery lintels", box(.8, r4(se - W + .4), .6, [at(x, y, z, a) for y in (r4(YF - 1.18), r4(Yt - 1.08)) for x, z, a in (O.pt(k, (se + W) / 2, .5) for k in ALL)]), about="the great lintels, a stone's length across the gallery")
    # the seats, and the ways through them
    plain = [k for k in ALL if k not in GATES + V1 + V2]; seats("seats", 0, rows, plain, about=f"THE SEATS, {rows} rows")
    m = max(k for k in range(2, rows) if sk(k) - round(h(k - 1) / .2) * .3 >= se + .4); ym = h(m - 1); n = round(ym / .2); ku = next(k for k in range(m, rows) if h(k) >= ym + 2.75); seats("seats below the mouths", 0, m, V1); seats("seats over the mouths", ku, rows, V1, (ym + 2.3, 3.6))
    ring("vomitory stairs", "steps", sk(m), r4(sk(m) - n * .3), "THE VOMITORIES, stairs from the gallery up through the seats", run=.3, rising="in", base=0, top=r4(ym), steps=n, solid=True, at=V1)
    ku2 = next(k for k in range(k2, rows) if h(k) >= YF + 2.85); seats("seats below the passages", 0, k2 + 1, V2); seats("seats over the passages", ku2, rows, V2, (YF + 2.4, YF + 2.4)); ring("upper passages", "ring", sk(k2 + 1) + .01, se, height=r4(YF), y=0, solid=True, walked=True, at=V2)
    kg = next(k for k in range(rows) if h(k) >= 5.2); seats("seats over the gates", kg, rows, GATES, (4.7, 4.7), about="over the gates on the axes"); ng = [k for k in ALL if k not in GATES]
    for nm, s, H, bays, y in (("vomitory arches", se + .9, 3.7, V1, 0), ("gate arches", se + .9, 4.75, GATES, 0), ("passage arches", se + .9, 2.5, V2, YF)): ring(nm, "ring", s, se - .02, height=H, y=r4(y), opening={"width": 2.6 if bays is GATES else 1.7, "springing": 3.2 if bays is GATES else 1.45 if y else 2.4, "head": RD, "glass": False}, at=bays)
    ring("podium", "ring", CAV, CAV - .5, "the wall round the field", height=r4(first + .75), y=0, solid=True, at=ng); ring("podium walk", "ring", CAV - .45, s0 - .02, height=r4(first), y=0, solid=True, walked=True, at=ng)
    st = [k for k in plain if k % 5 == 2]; pts = [at(x, r4(h(k) - .02), z, a) for b in st for k in range(1, rows) for x, z, a in (O.pt(b, sk(k) + .17),)]; A("aisle steps", box(1.0, .36, r4(rise / 2 + .02), [at(p[0], r4(p[1] - rise), p[2], p[3]) for p in pts]), about="the aisles, two steps to a row")
    E = [O.pt(k, CAV - .02, -.5 + j / 3)[:2] for k in ALL for j in range(3)]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(E, E[1:] + E[:1])) > 0: E = E[::-1]
    A("field", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in E]}, "height": .3, "flatRoof": True, "walked": True, "at": [at(0, -.3, 0)]}, about="THE FIELD, and its sand: arena is Latin for that")
    extra = more(S, A, O, ring, dict(YF=YF, Yt=Yt, se=se, GATES=GATES, W=W)) if more else []
    S.write(about, [{"parts": ["field"], "pattern": "stone/sand", "palette": sand}, {"parts": ["ground", "outer apron", "upper gallery floor", "top walk"], "surface": "floor", "pattern": "floors/flagstones", "palette": pal}, *(extra or []), {"pattern": "stone/ashlar", "palette": pal, "scale": 1.25}], {"color": pal[0], "accent": pal[3], "pat": "ashlar"}, era=era, region=region, facts=facts)
    print(name, "rows to", round(Yt, 2), "gallery", round(YF, 2), "se", round(se, 2))


W_ = lambda v: {"value": v, "src": "Wikipedia"}
def verona():
    def ala(S, A, O, ring, G):                                                     # the four bays of the outer ring, three storeys, standing by themselves
        B = [k % O.N for k in range(20, 24)]; T = 2.1; Y = [0, 10.4, 21.2, 30.75]
        for i, (w, s0, sp) in enumerate(((3.9, 0, 6.6), (3.7, .9, 6.7), (2.6, 2.2, 5.6))): ring(f"ala storey {i + 1}", "ring", -6.83 + T - .1 * i, -6.83 + .1 * i, "THE ALA, four bays of the outer ring: the earthquake of 1117 took the rest" if not i else None, height=r4(Y[i + 1] - Y[i]), y=Y[i], opening={"width": w, "sill": s0, "springing": sp, "head": RD, "glass": False}, at=B)
        for i, y in enumerate((9.8, 20.6, 30.7)): ring(f"ala cornice {i + 1}", "ring", -6.6, -7.3, height=.6, y=y, solid=True, at=B)
        A("ala pilasters", box(1.0, .6, 9.3, [at(x, y, z, a) for x, z, a in (O.pt(k, -6.9, f) for k, f in [(b, -.44 if b == 20 else -.5) for b in B] + [(23, .44)]) for y in (.0, 10.9)]))
        ring("ala bridge", "ring", .2, -4.85, "the vault that still ties it to the inner ring", height=.8, y=r4(G["YF"] - .8), solid=True, at=B)
    arena("verona-arena", "Verona Arena", 69.385, 54.76, 31.5, 13, 23, 44, .56, .4, 1.5, 9.0, 18.0, 19.6, arch=((3.6, 5.4), (3.5, 5.2)), attic=False, more=ala, pal=["#d9bfa8", "#cdb09a", "#e6d3bf", "#a98f7c"], era="30-today", region="Italy", facts={"length": W_(152.43), "width": W_(123.23), "arches": W_(72)},
          about="THE VERONA ARENA (c. AD 30), where opera is sung every summer since 1913. +x the long axis. MEASURED (Wikipedia): 138.77 by 109.52 m without the lost outer ring (152.43 by 123.23 with it), the field 75.68 by 44.43, two storeys of 72 arches. WELL KNOWN: 44 rows; the Ala, four bays of the outer ring, 30.75 m high. ESTIMATED: the storeys, thicknesses, the ways through the seats, which bays the Ala stands before. NOT BUILT: the vaults under the seats, the stage.")
def nimes():
    arena("nimes-arena", "Arena of Nîmes", 66.5, 50.5, 32.0, 11, 19, 34, .74, .44, 1.7, 9.7, 18.4, 21.0, arch=((3.8, 5.3), (3.7, 5.0)), pal=["#c9bda2", "#b9ac90", "#d8ceb6", "#8f8570"], era="100-today", region="France", facts={"length": W_(133), "width": W_(101), "height": W_(21), "arches": W_(120)},
          about="THE ARENA OF NIMES (c. AD 100), after the Colosseum. +x the long axis. MEASURED (Wikipedia): 133 by 101 m, 21 m high, the field 68 by 38, two storeys of sixty arches, 34 rows for 24,000. ESTIMATED: the storeys, thicknesses, the ways through the seats. NOT BUILT: the inner gallery and the vaults under the seats, the bulls of the main gate, today's bullring.")
def arles():
    def towers(S, A, O, ring, G):
        P = [O.pt(k, 3.1) for k in (0, 15, 30)]; o = lambda q, w, s, p: {"at": q, "width": w, "sill": s, "springing": p, "head": RD, "glass": False}
        A("towers", {"type": "enclosure", "plan": {"rect": [6.4, 5.6]}, "thickness": .9, "height": 11.5, "tiers": [{"h": 5.0, "openings": []}, {"openings": []}], "faces": {"0": [{"h": 5.0, "openings": []}, {"openings": [o(0, .9, 1.5, 3.2)]}], "2": [{"h": 5.0, "openings": [o(0, 1.1, 0, 2.0)]}, {"openings": [o(0, .9, 1.5, 3.2)]}], "1": [{"h": 5.0, "openings": [o(0, 1.1, 0, 2.0)]}, {"openings": []}], "3": [{"h": 5.0, "openings": [o(0, 1.1, 0, 2.0)]}, {"openings": []}]}, "at": [at(x, r4(G["Yt"]), z, a) for x, z, a in P]}, about="THREE TOWERS of the years when the arena was a walled town of two hundred houses")
        A("tower floors", box(4.8, 4.0, .4, [at(x, r4(G["Yt"] + 11.0), z, a) for x, z, a in P])); return []
    arena("arles-arena", "Arles Amphitheatre", 68.0, 54.5, 33.5, 11, 19, 34, .78, .42, 1.8, 9.4, 17.6, 18.0, arch=((3.9, 5.2), (3.8, 4.7)), attic=False, more=towers, pal=["#cfc3a8", "#bfb296", "#ddd3bc", "#968b73"], era="90-today", region="France", facts={"length": W_(136), "width": W_(109), "arches": W_(120)},
          about="THE AMPHITHEATRE OF ARLES (c. AD 90). +x the long axis. MEASURED (Wikipedia): 136 by 109 m, two storeys of sixty arches, for over 20,000. ESTIMATED: the field (69 by 42 m), 34 rows, the storeys, the towers' sizes. NOT BUILT: the vaults under the seats, the attic (lost), the bullring's boards.")


ALL = {"verona-arena": verona, "nimes-arena": nimes, "arles-arena": arles}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
