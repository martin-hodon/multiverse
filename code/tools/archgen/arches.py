# ROMAN ARCHES, AND THE ONE NAPOLEON BUILT AFTER THEM (2026-12-26), out of triumphal.py's pieces:
#   arch-of-titus              Rome, after AD 81   -- one passage
#   arch-of-septimius-severus  Rome, AD 203        -- three
#   arc-du-carrousel           Paris, 1806-1808    -- three, and one crossing them
#   arc-de-triomphe            Paris, 1806-1836    -- one, and one as wide as a street crossing it
#     python3 code/tools/archgen/arches.py [name...]
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, op, at, ROUND, FLAT
from lettering import FONT, raised
from monument import Site, box, add_patterns, R, FR
from quadriga import quadriga
from statuary import statue, FACE_PZ, FACE_NZ
from meshkit import Mesh
from triumphal import ring_rects, triumphal_arch

MARBLE = ["#dcd4c4", "#c9bfac", "#a99e8b", "#ebe5d8"]


def drop(D, *names):
    for n in names: D.parts.pop(n); D.build.remove(n)


def text(S, name, lines, y, h, pitch, z, width, about=None, x=0.0, stroke=None):
    """`lines` of raised letters down a face (z its front, its sign the way it looks), `h` tall or as much less as the longest needs to fit `width`"""
    s = 1 if z > 0 else -1; lines = [t.replace(" ", "·") for t in lines]
    ink = max(sum(FONT[c][0] for c in t) + .17 * (len(t) - 1) for t in lines); h = min(h, width / ink)
    for i, t in enumerate(lines):
        S.D.add(f"{name} {i + 1}", raised(t, h=r4(h), y=r4(y - pitch * i), z=z, x=x, gap=.17, sx=s, stroke=stroke or h * .12, depth=.04), about=about if i == 0 else None)
    return [f"{name} {i + 1}" for i in range(len(lines))]


def ground(S, w, l, about, *steps):
    S.D.add("pavement", box(w, l, .1, [at(0, 0, 0)], walked=True), about=about)
    for n, d, a in steps: S.D.add(n, d, about=a)
    S.D.first(["pavement"] + [n for n, _, _ in steps])


def reliefs():
    """the two reliefs in Titus's passage, their figures as a frieze of heads, cloaks and legs, drawn in the stone's own shades"""
    def men(n, w, y, seed):
        """a crowd in low relief: the farther row darker and higher, the nearer in the light, each a head, a wreath, a cloak and its folds"""
        L = []
        for row, (up, c) in enumerate(((.13, 1), (0, 3))):
            for k in range(n):
                x = (k + (.5 if row else 0)) * w / n - w / 2; d = ((k * 3 + seed + row) % 4) * .02 + up; lean_ = (k * 5 + seed) % 7 - 3
                L += [{"shape": "points", "points": [[-.1, .42], [.1, .42], [.17, .2], [.15, -.42], [-.13, -.42], [-.18, .1]], "at": [r4(x), r4(y + .05 + d)], "rot": lean_, "fill": c},
                      R(.055, .5, x - .07, y - .56 + d, c), R(.055, .5, x + .08 + (k % 2) * .05, y - .56 + d, c), {"shape": "circle", "r": .085, "at": [r4(x + .01), r4(y + .57 + d)], "fill": c}]
                if row: L += [{**R(.014, .62, x + q, y + .02 + d, 1), "rot": lean_ + 14} for q in (-.07, 0, .07)] + [R(.15, .02, x + .01, y + .6 + d, 1)]
        return L
    W, H = 3.8, 2.3
    menorah = [R(.05, .78, -.75, .72, 3), R(.34, .07, -.75, .31, 3), R(.24, .07, -.75, .38, 3)]
    for r in (.14, .28, .42):
        for k in range(9):
            a = math.pi * (k + .5) / 9
            menorah.append({**R(math.pi * r / 9 * 1.25, .045, -.75 - r * math.cos(a), 1.06 - r * math.sin(a), 3), "rot": r4(90 - math.degrees(a)) * -1 + 0})
    menorah += [R(.05, .05, -.75 + d * .14, 1.09, 3) for d in range(-3, 4)]
    horses = []
    for k in range(4):
        x = .55 + k * .3; y = -.1 + k * .05
        horses += [{"shape": "ellipse", "rx": .52, "ry": .25, "at": [r4(x - .25), r4(y)], "fill": (3, 1)[k % 2]}, {"shape": "ellipse", "rx": .13, "ry": .36, "at": [r4(x + .28), r4(y + .32)], "rot": -28, "fill": (3, 1)[k % 2]},
                   {"shape": "ellipse", "rx": .19, "ry": .09, "at": [r4(x + .48), r4(y + .55)], "rot": -40, "fill": (3, 1)[k % 2]}] + [R(.07, .62, x + d, y - .5, (3, 1)[k % 2]) for d in (-.6, -.45, .02, .16)]
    base = [{"field": "cloud", "colors": [0, 1], "freq": 1.4, "amount": .8}]
    pal = [MARBLE[2], "#b9ad99", "#83796a", MARBLE[0]]
    add_patterns("panels", {
        "titus menorah": {"size": [W, H], "res": 1536, "palette": pal, "ground": 0, "_about": "the Arch of Titus's south relief: the spoils of the Temple carried in the triumph of 71 -- the seven-branched candlestick, the table of shewbread, the trumpets, under tablets on poles, toward an arch",
            "layers": base + [R(.6, 1.9, 1.55, -.1, 2), R(.42, 1.6, 1.6, -.25, 1)] + men(9, 3.3, -.42, 1) + [R(1.5, .06, -.75, .24, 3)] + menorah + [R(.95, .32, .62, .48, 3), R(.8, .2, .62, .48, 1), {**R(.75, .05, .55, .66, 3), "rot": 32}, {**R(.75, .05, .72, .66, 3), "rot": -32}]
                      + [q for x, y in ((-1.5, .82), (.1, .9), (1.2, .92)) for q in (R(.04, .8, x, y - .45, 3), R(.36, .22, x, y, 3), R(.28, .14, x, y, 1))]},
        "titus triumph": {"size": [W, H], "res": 1536, "palette": pal, "ground": 0, "_about": "its north relief: Titus in the four-horse chariot, Victory crowning him, Roma leading the team, the lictors' rods behind",
            "layers": base + [{**R(.035, 1.5, -.2 + k * .22, .55, (3, 1)[k % 2]), "rot": -4 + k * 2} for k in range(9)] + men(5, 1.9, -.42, 2) + horses + [R(.75, .62, -.95, -.38, 3), R(.62, .48, -.95, -.38, 1), {"shape": "circle", "r": .3, "at": [-.9, -.78], "fill": 3}, {"shape": "circle", "r": .22, "at": [-.9, -.78], "fill": 1},
                      {"shape": "ellipse", "rx": .22, "ry": .52, "at": [-.98, .35], "fill": 3}, {"shape": "circle", "r": .12, "at": [-.98, .94], "fill": 3}, {"shape": "ellipse", "rx": .2, "ry": .5, "at": [-1.4, .42], "fill": 3}, {"shape": "circle", "r": .1, "at": [-1.4, .98], "fill": 3}, {"shape": "ellipse", "rx": .1, "ry": .5, "at": [-1.65, .6], "rot": 20, "fill": 3}]}})


# ---- THE ARCH OF TITUS -----------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia): 15.4 m high, 13.5 wide, 4.75 deep, the passage 8.3 by 5.36 m; engaged composite columns (the outer ones and the
# travertine parts Valadier's, 1821, plain where the old are fluted); the coffered vault with Titus carried up by an eagle at its crown.
# +z the east side, toward the Colosseum, with the old inscription; -z the west, with Pius VII's of 1821. ESTIMATED: the division of the
# height (pedestals 2.2 m, columns 6.75, entablature 1.75, attic 4.6 with its cornice).
def titus():
    S = Site("arch-of-titus", "Arch of Titus"); D, A = S.D, S.D.add
    reliefs()
    W, T, Y0 = 13.5, 4.75, .1; YE = Y0 + 9.0; X1, X2 = 3.42, 6.12
    info = triumphal_arch(D, W, T, Y0, [(0, 5.36, 8.3)], YE, lining=.22, coffers={5.36: (9, 5, 2)}, archivolt=(.62, .12), keystone=(.62, 1.0, .42),
                          columns={"xs": [X1, X2], "r": .33, "h": 6.8, "order": "corinthian", "out": .06, "ped": (2.2, 1.0), "sides": 20},
                          entab=1.3, cornice=.45, cornice_out=.35, attic={"h": 3.95, "inset": .25, "wall": 0, "top": .6, "plinth": (.3, .8)}, inscription=(5.9, 2.7))
    drop(D, "statue plinths")
    ground(S, 24, 18, "the Via Sacra's basalt paving, on the saddle of the Velia")
    YA, zf = info["YA"], info["attic_face"] + .2
    yt = YA + 3.95 / 2 + 1.35 - .62
    L1 = text(S, "inscription", ["SENATVS", "POPVLVSQVE ROMANVS", "DIVO TITO DIVI VESPASIANI F", "VESPASIANO AVGVSTO"], yt, .46, .63, zf, 5.3, about="THE SENATE AND PEOPLE OF ROME TO THE DIVINE TITUS, SON OF THE DIVINE VESPASIAN, VESPASIAN AUGUSTUS: the letters' sockets, once bronze")
    L2 = text(S, "inscription west", ["INSIGNE RELIGIONIS ATQVE ARTIS MONVMENTVM", "VETVSTATE FATISCENS", "PIVS SEPTIMVS PONTIFEX MAX", "NOVIS OPERIBVS PRISCVM EXEMPLAR IMITANTIBVS", "FVLCIRI SERVARIQVE IVSSIT", "ANNO SACRI PRINCIPATVS EIVS XXIIII"],
              yt + .1, .27, .41, -zf, 5.4, about="Pius VII's inscription of the repair of 1821")
    A("relief menorah", box(.06, 3.85, 2.3, [at(-2.68 + .03, Y0 + 2.6, 0)]), about="THE SPOILS OF JERUSALEM: the candlestick of seven branches carried in the triumph, on the passage's south wall")
    A("relief triumph", box(.06, 3.85, 2.3, [at(2.68 - .03, Y0 + 2.6, 0)]), about="TITUS IN HIS CHARIOT crowned by Victory, on the north wall")
    A("relief frames", box(.1, 4.15, .14, [at(s * (2.68 - .05), Y0 + y, 0) for s in (-1, 1) for y in (2.46, 4.9)]))
    A("imposts", box(.22, 4.95, .4, [at(s * (2.68 - .05), Y0 + 5.2, 0) for s in (-1, 1)]), about="the impost mouldings the vault springs from")
    A("frieze", box(5.6, .05, .62, [at(0, YE + .5, T / 2 + .02)]), about="the little frieze of the triumph's procession over the passage")
    # the spandrels' Victories, as thin slabs
    r, spr = 2.68 + .66, Y0 + 8.3 - 2.68
    arc = [(-r * math.cos(a), spr + r * math.sin(a)) for a in [k * 1.2 / 8 for k in range(9)]]
    o = [(-r, spr)] + arc[1:] + [(arc[-1][0], YE - .1), (-r + .0, YE - .1)]
    for s in (-1, 1): A(f"victories {'east' if s > 0 else 'west'}", {"type": "screen", "t": .07, "outline": [[r4(a), r4(b)] for a, b in o], "at": [at(0, 0, s * (T / 2 + .05), 0 if s > 0 else math.pi)]}, about="the winged VICTORIES in the spandrels" if s > 0 else None)
    for s in (-1, 1): A(f"victories right {'east' if s > 0 else 'west'}", {"type": "screen", "t": .07, "outline": [[r4(-a), r4(b)] for a, b in o[::-1]], "at": [at(0, 0, s * (T / 2 + .05), 0 if s > 0 else math.pi)]})
    A("apotheosis", {"type": "box", "width": 1.0, "length": 1.0, "height": .08, "at": [at(0, Y0 + 8.3 - .13, 0)]}, about="Titus carried to heaven by an eagle, at the vault's crown")
    trav = ["#d8cbb0", "#c5b594", "#a89a7e", "#e6dcc6"]
    S.write("THE ARCH OF TITUS, Rome (after AD 81; x along the faces, +z the east, toward the Colosseum): one PASSAGE 8.30 by 5.36 m through a block 13.5 m wide, 15.4 high and 4.75 deep, its vault COFFERED, with Titus "
            "carried up by an eagle at its crown; on its walls THE TRIUMPH OF 71 -- the spoils of Jerusalem with the seven-branched CANDLESTICK on the south, Titus in his chariot on the north. Half-columns with the first "
            "COMPOSITE capitals of Rome's public buildings; Victories in the spandrels; the dedication on the ATTIC. Built into the Frangipani's fortress in the Middle Ages, it was freed by Stern and Valadier in 1821, who "
            "made the lost outer parts new in travertine, and plain, so that no one should take them for old. (code/tools/archgen/arches.py)",
            [{"parts": ["pavement"], "pattern": "floors/flagstones", "palette": "basalt", "scale": 1.3},
             {"parts": L1 + L2, "color": "#5b5143", "accent": "#463e33", "pat": "marble"},
             {"parts": ["relief menorah"], "pattern": "panels/titus menorah", "map": "face", "align": "part"},
             {"parts": ["relief triumph"], "pattern": "panels/titus triumph", "map": "face", "align": "part"},
             {"parts": ["apotheosis"], "pattern": "ornament/rosette 8", "palette": MARBLE, "map": "face", "whole": True, "align": "part", "scale": .7},
             {"parts": [n for n in D.parts if n.startswith("victories")] + ["frieze", "keystones"], "pattern": "stone/candi reliefs", "palette": MARBLE, "scale": .7},
             {"parts": ["columns 1 shafts"], "count": 20, "pattern": "stone/fluted", "palette": MARBLE, "_about": "the old columns, fluted"},
             {"parts": ["columns 2 shafts"], "pattern": "stone/travertine", "palette": trav, "_about": "Valadier's, plain"},
             {"parts": ["body", "pedestal dies", "pedestal bases", "pedestal caps"], "surface": "wall", "within": [-8, -4, -4.6, 4], "pattern": "stone/ashlar", "palette": trav, "_about": "the travertine of 1821"},
             {"parts": ["body", "pedestal dies", "pedestal bases", "pedestal caps"], "surface": "wall", "within": [4.6, -4, 8, 4], "pattern": "stone/ashlar", "palette": trav},
             {"parts": ["attic", "attic cornice", "entablature", "cornice"], "pattern": "stone/ashlar", "palette": trav},
             {"parts": ["vault"], "pattern": "stone/marble", "palette": MARBLE},
             {"pattern": "stone/ashlar", "palette": MARBLE, "_about": "Pentelic marble, weathered"}],
            {"color": MARBLE[0], "accent": MARBLE[2], "pat": "ashlar"}, era="81-today", region="Italy")


# ---- THE ARCH OF SEPTIMIUS SEVERUS -------------------------------------------------------------------------------------------
# MEASURED (Platner & Ashby; Brilliant 1967): 20.88 m high, 23.27 wide, 11.20 deep; the middle passage 12.30 by 7.00 m, the side ones 7.80
# by 3.00 m; the columns 8.78 m, .90 thick at the foot; the reliefs over the side passages 3.92 by 4.72 m. A stair in one pier climbs to
# the attic's four rooms (one here). +z the Forum's side, -z the Capitol's. ESTIMATED: pedestals 3.7, entablature 2.3, attic 6.0 with its cornice.
# NOT BUILT: the low cross passages between the three, the bronze six-horse car once on top.
def severus():
    S = Site("arch-of-septimius-severus", "Arch of Septimius Severus"); D, A = S.D, S.D.add
    W, T, Y0 = 23.27, 11.2, .55; YE = Y0 + 12.55; XI, XO, XS = 4.7, 10.25, 7.45
    CR = .45
    info = triumphal_arch(D, W, T, Y0, [(0, 7.0, 12.3), (-XS, 3.0, 7.8), (XS, 3.0, 7.8)], YE, lining=.2, coffers={7.0: (11, 11, 2), 3.0: (5, 11, 1)}, archivolt=(.6, .16), keystone=(.7, .95, .4),
                          columns={"xs": [XI, XO], "r": CR, "h": 8.85, "order": "corinthian", "out": 1.35, "ped": (3.7, 1.55), "sides": 20},
                          entab=1.6, cornice=.7, cornice_out=.5, attic={"h": 5.0, "inset": .2, "wall": .3, "top": .63, "plinth": (.3, .8)},
                          stair={"end": -1, "w": 2.44, "t": .2, "R": 1.0, "door": (.9, 2.1), "turn": 26, "yaw": -math.pi / 2})
    drop(D, "statue plinths", "attic ressauts")
    ground(S, 36, 26, "the Forum's travertine paving before the Rostra",
           ("footing", box(W + 4.6, T + 5.4, Y0 - .32, [at(0, .1, 0)], walked=True), "the travertine footing and the steps up to it: no carriage ever drove through"),
           ("footing step", box(W + 4.0, T + 4.8, .22, [at(0, Y0 - .22, 0)], walked=True), None))
    YA, zf = info["YA"], info["attic_face"]
    A("attic pilasters", box(.9, .14, 5.0, [at(s * 10.9, YA, z * (zf + .07)) for s in (-1, 1) for z in (-1, 1)]))
    LINES = ["IMP CAES LVCIO SEPTIMIO M FIL SEVERO PIO PERTINACI AVG PATRI PATRIAE PARTHICO ARABICO ET", "PARTHICO ADIABENICO PONTIFIC MAXIMO TRIBVNIC POTEST XI IMP XI COS III PROCOS ET",
             "IMP CAES M AVRELIO L FIL ANTONINO AVG PIO FELICI TRIBVNIC POTEST VI COS PROCOS P P", "OPTIMIS FORTISSIMISQVE PRINCIPIBVS",
             "OB REM PVBLICAM RESTITVTAM IMPERIVMQVE POPVLI ROMANI PROPAGATVM", "INSIGNIBVS VIRTVTIBVS EORVM DOMI FORISQVE S P Q R"]
    N = []
    for s, nm in ((1, "inscription"), (-1, "inscription west")):
        N += text(S, nm, LINES, YA + 4.1, .4, .74, s * (zf + .01), 19.8, stroke=.05, about="to the emperor Septimius Severus and his son Antoninus (Caracalla) -- the fourth line, OPTIMIS FORTISSIMISQVE PRINCIPIBVS, cut over the erased name of the other son, Geta" if s > 0 else None)
    yp = Y0 + 7.8 + .78
    for s in (-1, 1):
        A(f"war reliefs {'east' if s > 0 else 'west'}", box(3.9, .1, YE - .12 - yp - .75, [at(x, yp + .72, s * (T / 2 + .05)) for x in (-XS, XS)]), about="THE PARTHIAN WARS, 195-198: Nisibis relieved, Edessa taken, Seleucia and Ctesiphon stormed, told like Trajan's column in bands" if s > 0 else None)
    A("triumph friezes", box(3.9, .12, .56, [at(x, yp + .06, s * (T / 2 + .06)) for x in (-XS, XS) for s in (-1, 1)]), about="a small frieze under each: the triumph's procession")
    r, spr = 3.5 + .66, Y0 + 12.3 - 3.5
    x0 = -XI + .5
    arc = [(-r * math.cos(a), spr + r * math.sin(a)) for a in [k * min(1.15, math.asin((YE - .2 - spr) / r)) / 8 for k in range(9)]]
    o = [(-r, spr)] + arc[1:] + [(arc[-1][0], YE - .12), (-r, YE - .12)]
    for side in (-1, 1):
        for s in (-1, 1):
            q = [[r4(-side * a), r4(b)] for a, b in o]
            A(f"victories {side} {s}", {"type": "screen", "t": .08, "outline": q if side < 0 else q[::-1], "at": [at(0, 0, s * (T / 2 + .07), 0 if s > 0 else math.pi)]}, about="VICTORIES with trophies in the spandrels" if side < 0 and s > 0 else None)
    A("attic room", {"type": "interior", "plan": {"rect": [r4(W - 1.0), r4(T - 1.0)]}, "height": 5.0, "at": [at(0, YA, 0)]})
    rel = [n for n in D.parts if n.startswith(("war reliefs", "victories", "pedestal dies", "keystones", "triumph", "central keystones", "side keystones"))]
    pro = ["#cdc3b0", "#b8ad98", "#948873", "#ded6c6"]
    S.write("THE ARCH OF SEPTIMIUS SEVERUS, Rome (AD 203; x along the faces, +z the Forum): 23.27 m wide, 20.88 high and 11.20 deep, three PASSAGES under COFFERED vaults, the middle one 12.30 by 7.00 m; on each face "
            "four free-standing fluted COLUMNS on high pedestals carved with Parthian captives, and over the side arches the great RELIEFS of the emperor's Parthian wars. The INSCRIPTION fills the attic on both sides: "
            "in its fourth line the name of Geta was cut away in 212, when his brother Caracalla had him killed. A STAIR in the south pier climbs to the attic. (code/tools/archgen/arches.py)",
            [{"parts": ["pavement", "footing", "footing step"], "pattern": "floors/flagstones", "palette": "travertine", "scale": 1.2},
             {"parts": N, "color": "#574c3e", "accent": "#443b30", "pat": "marble"},
             {"parts": rel, "pattern": "stone/candi reliefs", "palette": pro},
             {"parts": ["columns 1 shafts", "columns 2 shafts"], "count": 24, "pattern": "stone/fluted", "palette": pro},
             {"parts": ["central vault", "side vault"], "pattern": "stone/marble", "palette": pro},
             {"parts": ["stair", "stair shaft"], "side": "in", "pattern": "stone/travertine", "palette": "travertine"},
             {"parts": ["attic"], "surface": "wall", "within": [-11.2, -5.2, 11.2, 5.2], "pattern": "stone/brick", "palette": "roman-brick"},
             {"pattern": "stone/ashlar", "palette": pro, "scale": 1.2, "_about": "Proconnesian marble, grey and gold with weather"}],
            {"color": pro[0], "accent": pro[2], "pat": "ashlar"}, era="203-today", region="Italy")


# ---- THE ARC DE TRIOMPHE DU CARROUSEL ----------------------------------------------------------------------------------------
# MEASURED (French Wikipedia; Monuments historiques): 14.6 m high, 19.5 wide, 6.7 deep; the middle arch near 9 m high and 4.45 wide, the side
# ones 5.30 by 2.70; all three crossed by a transverse passage; eight columns of red Languedoc marble with bronze
# bases and capitals; over them eight soldiers of the Grande Armee; the quadriga of Peace by Bosio (1828), Victories either side, gilt lead.
# +z the Tuileries. ESTIMATED: the heights of pedestal, column, entablature, attic. NOT BUILT: the cross passage.
def carrousel():
    S = Site("arc-du-carrousel", "Arc de Triomphe du Carrousel"); D, A = S.D, S.D.add
    W, T, Y0 = 18.6, 4.9, .25; YE = Y0 + 9.3; XI, XO, XS = 3.2, 8.1, 5.65
    info = triumphal_arch(D, W, T, Y0, [(0, 4.45, 8.9), (-XS, 2.7, 5.3), (XS, 2.7, 5.3)], YE, lining=.18, coffers={4.45: (7, 5, 2), 2.7: (5, 5, 1)}, archivolt=(.42, .1), keystone=(.45, .75, .3),
                          columns={"xs": [XI, XO], "r": .38, "h": 7.4, "order": "corinthian", "out": .85, "ped": (1.9, 1.1), "sides": 20},
                          entab=.95, cornice=.4, cornice_out=.32, attic={"h": 3.1, "inset": .2, "wall": 0, "top": .45, "plinth": (.9, 1.0)}, inscription=(4.6, 2.2), panels={"xs": [5.65], "w": 3.1, "h": 1.9})
    ground(S, 30, 22, "the Place du Carrousel's paving round it", ("footing", box(W + 3.0, T + 3.6, Y0 - .1, [at(0, .1, 0)], walked=True), None))
    zf = info["attic_face"] + .2; YA = info["YA"]
    N = text(S, "inscription", ["L ARMEE FRANCAISE", "EMBARQVEE A BOVLOGNE", "MENACAIT L ANGLETERRE", "VNE TROISIEME COALITION", "ECLATE SVR LE CONTINENT"], YA + 3.1 / 2 + .72, .21, .38, zf, 4.0, about="THE FRENCH ARMY EMBARKED AT BOULOGNE THREATENED ENGLAND; A THIRD COALITION BREAKS OUT ON THE CONTINENT: the campaign of 1805, on each side a sentence of it")
    N += text(S, "inscription back", ["MAITRE DES ETATS DE SON ENNEMI", "L EMPEREVR LES LVI REND", "IL SIGNE LA PAIX", "LE XXVII DECEMBRE MDCCCV"], YA + 3.1 / 2 + .6, .21, .42, -zf, 4.2)
    r_ = 4.9 + .5
    A("bas-reliefs", box(3.0, .1, 1.75, [at(x, Y0 + 6.5, s * (T / 2 + .05)) for x in (-XS, XS) for s in (-1, 1)]), about="the campaign of 1805: Ulm surrenders, Austerlitz, the entry into Vienna and into Munich, the Peace of Pressburg, the meeting at Tilsit")
    for i, (x, y, z) in enumerate(info["statues"]):
        A(f"soldier {i + 1}", statue((r4(x), r4(y), r4(z)), kind="man", pose="guard", style="industrial", stone="marble", scale=1.25, seed=31 + i, hold={"R": "items/weapons/musket"} if i in (2, 3, 4, 5) else {}, outfit={"bare": True, "hair": "short", "beard": "full" if i == 7 else "none"}, wear=["clothes/boots", "clothes/breeches", "clothes/shirt", "clothes/waistcoat", "clothes/frock-coat"] + ([["clothes/crested-helmet"], ["clothes/crested-helmet"], ["clothes/fur-hat"], ["clothes/fur-hat"]][i % 4]), face=FACE_PZ if z > 0 else FACE_NZ),
          about="THE GRANDE ARMEE's soldiers over the columns: cuirassier, dragoon, horse chasseur, horse grenadier, grenadier, carabinier, gunner, sapper" if i == 0 else None)
    A("quadriga base", box(5.4, 4.3, .5, [at(0, info["top"], 0)]), about="the QUADRIGA's base: PEACE drives it, Bosio's of 1828, in the place of the horses of St Mark's, which Napoleon had set here and Venice took back in 1815")
    Q = quadriga(D, "quadriga ", 0, info["top"] + .5, .75, S=1.15, material="gold", figure={"kind": "woman", "style": "roman", "stone": "gold", "scale": 1.35, "seed": 7}, head="draught", wheel=.62, axle=-1.45, fine=True, about=False)
    for s in (-1, 1): A(f"victory {'right' if s > 0 else 'left'}", statue((s * 3.4, info["top"], .9), kind="woman", pose="victor", style="greek", stone="gold", scale=1.35, seed=5 + s, face=FACE_PZ, wings="raised"), about="gilt VICTORIES lead the team" if s < 0 else None)
    st = ["#dccfb6", "#cbbb9d", "#ab9b7e", "#eae0cc"]
    rel = ["bas-reliefs", "attic panels"] + [n for n in D.parts if "keystones" in n] + ["pedestal dies"]
    S.write("THE ARC DE TRIOMPHE DU CARROUSEL, Paris (1806-1808, Percier and Fontaine; +z the Tuileries): Napoleon's gate to the Tuileries palace, after the arches of Severus and of Constantine -- three PASSAGES, eight COLUMNS "
            "of rose Languedoc marble with bronze bases and capitals, over each a SOLDIER of the Grande Armee, reliefs of the campaign of 1805, and on top a gilt QUADRIGA driven by PEACE: until 1815 its horses were those "
            "of St Mark's in Venice. The palace burned in 1871; the arch now stands at the head of the axis to the Etoile. (code/tools/archgen/arches.py)",
            [{"parts": ["pavement"], "pattern": "floors/sampietrini", "palette": "granite"},
             {"parts": N, "color": "#7a6534", "accent": "#5f4e27", "pat": "marble", "_about": "gilt letters, dulled"},
             {"parts": ["columns 1 shafts", "columns 2 shafts"], "pattern": "stone/marble", "palette": ["#b5705c", "#9a5546", "#d9b3a2", "#8a4639"], "_about": "the red marble of Languedoc"},
             {"parts": [f"columns {k} {p}" for k in (1, 2) for p in ("bases", "capitals", "abaci")], "color": "#5f5b3e", "accent": "#4a4730", "pat": "marble", "_about": "bronze"},
             {"parts": [n for n in D.parts if n.startswith("quadriga ") and n != "quadriga base"], "color": "#c9a13f", "accent": "#a37f2b", "pat": "marble", "_about": "gilt lead and bronze"},
             {"parts": rel, "pattern": "stone/candi reliefs", "palette": st, "scale": .8},
             {"parts": ["pilasters", "ressauts"], "pattern": "stone/marble", "palette": ["#c58f7b", "#ad7463", "#dcc0b0", "#9a6152"], "_about": "the frieze and pilasters of rose Italian marble"},
             {"pattern": "stone/ashlar", "palette": st, "_about": "the pale limestone"}],
            {"color": st[0], "accent": st[2], "pat": "ashlar"}, era="1808-today", region="France")


# ---- THE ARC DE TRIOMPHE DE L'ETOILE ---------------------------------------------------------------------------------------
# MEASURED (Wikipedia): 49.54 m high, 44.82 wide, 22.21 deep; the great vault 29.19 by 14.62 m, the one across it 18.68 by 8.44; the
# frieze's figures 2.12 m; thirty shields round the attic. +z the Champs-Elysees. ESTIMATED: the heights of the mouldings, the attic hall,
# the stairs (one up a pier to the hall, one on to the terrace). NOT BUILT: the names of battles and generals, the museum's cases, the subway.
Q = math.pi / 2


def spandrel(half, radius, top, n=20):
    """what stands over a round opening `half` wide each way, up to `top` over its springing: an outline"""
    a0 = math.acos(min(1, half / radius)); arc = [(r4(radius * math.cos(a)), r4(radius * math.sin(a))) for a in [a0 + (math.pi - 2 * a0) * i / n for i in range(n + 1)]]
    return [[half, r4(top)]] + [list(p) for p in arc] + [[-half, r4(top)]]


def newel(R, post, top, about_turn, first, last, rise=.185, landing=1.2):
    """a newel stair whose foot stands at the angle `first` and whose landing is centred on `last` (degrees, round to the left): its step and its turn follow"""
    n = round(top / rise); end = last - first - math.degrees(landing / ((R + post) / 2)) / 2; k = round((n * about_turn - end) / 360)
    return {"type": "spiral-stair", "radius": R, "newel": post, "turn": r4((360 * k + end) / n), "top": r4(top), "steps": n, "soffit": .2, "landing": landing, "hand": "right"}


def etoile():
    S = Site("arc-de-triomphe", "Arc de Triomphe"); D, A = S.D, S.D.add
    W, T, Y0 = 44.82, 22.21, .3; X2, Z2 = W / 2, T / 2; R1, R2 = 7.31, 4.22; S1, S2 = Y0 + 29.19 - R1, Y0 + 18.68 - R2      # (the two vaults: half width, springing)
    YE, YF, YC, YA, YT, TOP = 32.6, 33.7, 35.9, 37.9, 48.4, 49.54                                                       # (entablature, frieze, cornice, the hall's floor, the terrace, the parapet's top)
    BX, BZ = X2 - R1, Z2 - R2; px, pz = (R1 + X2) / 2, (R2 + Z2) / 2; four = [(a, b) for a in (-1, 1) for b in (-1, 1)]
    ground_ = {"type": "column", "radius": 42, "height": .1, "sides": 72, "walked": True, "at": [at(0, 0, 0)]}
    A("pavement", ground_, about="the round island in the Place de l'Etoile, where twelve avenues meet"); A("footing", box(W + 2.4, T + 2.4, Y0 - .1, [at(0, .1, 0)], walked=True))
    # the four PIERS; in one of them a stair goes up
    R, t = 2.1, .6; sw = 2 * R + .1 + 2 * t; cx, cz = -R1 - sw / 2 - .8, -R2 - sw / 2; hole = (cx - sw / 2 + t, cz - sw / 2 + t, cx + sw / 2 - t, cz + sw / 2 - t)
    A("piers", box(BX, BZ, YE - Y0, [at(a * px, Y0, b * pz) for a, b in four if (a, b) != (-1, -1)]), about="THE PIERS, 15 m by 7, of limestone from Chateau-Landon")
    A("stair shaft", {"type": "enclosure", "plan": {"rect": [r4(sw), r4(sw)]}, "thickness": t, "height": r4(YE - Y0), "glass": False, "faces": {"0": [op(0, 1.1, 0, 2.3, FLAT, glass=False)]}, "at": [at(cx, Y0, cz)]}, about="the pier with the stair: its door in the crossing passage")
    D.slabs("stair pier", ring_rects(-X2, -Z2, -R1, -R2, (cx - sw / 2, cz - sw / 2, cx + sw / 2, -R2)), Y0, YE - Y0)
    over = lambda half, spr: spandrel(half, half + .15, YE - spr)
    A("over the great vault", {"type": "screen", "outline": over(R1, S1), "t": T, "at": [at(0, S1, Z2)]}, about="the masonry over the great vault")
    A("over the cross vault", {"type": "screen", "outline": over(R2, S2), "t": r4(BX), "at": [at(X2, S2, 0, Q), at(-R1, S2, 0, Q)]})
    vault = lambda r, l, nu, nv, st, places: {"type": "coffered-barrel", "radius": r, "thickness": .3, "length": r4(l), "nu": nu, "nv": nv, "ku": 2, "depth": .22, "frame": .14, "steps": st, "step": .08, "at": places}
    A("great vault", vault(R1, T, 11, 9, 2, [at(0, S1, 0)]), about="THE GREAT VAULT, coffered, a rose in each"); A("cross vaults", vault(R2, BX, 7, 9, 2, [at(a * px, S2, 0, Q) for a in (-1, 1)]), about="the vault across it")
    band = lambda r, d, out, places: {"type": "arch", "width": r4(2 * r), "depth": d, "thickness": out + .06, "head": ROUND, "at": places}
    A("great archivolts", band(R1, 1.35, .3, [at(0, S1, b * (Z2 + .12)) for b in (-1, 1)]), about="the moulded ARCHIVOLTS"); A("cross archivolts", band(R2, .95, .25, [at(a * (X2 + .095), S2, 0, Q) for a in (-1, 1)]))
    A("keystones", box(1.6, .75, 2.6, [at(0, S1 + R1 - .1, b * (Z2 + .345)) for b in (-1, 1)])); A("cross keystones", box(.7, 1.2, 1.9, [at(a * (X2 + .32), S2 + R2 - .1, 0) for a in (-1, 1)]))
    # the mouldings round the piers, broken at the stair's door
    def moulding(name, y, profile, about=None):
        up = lambda P: [[r4(x), y, r4(z)] for x, z in P[::-1]]; run = {"type": "sweep", "sharp": True, "step": 60, "profile": profile, "at": [at(0, 0, 0)]}
        for i, (a, b) in enumerate(four[1:]): A(f"{name} {i + 1}", {**run, "closed": True, "path": up([(a * px - BX / 2, b * pz + BZ / 2), (a * px - BX / 2, b * pz - BZ / 2), (a * px + BX / 2, b * pz - BZ / 2), (a * px + BX / 2, b * pz + BZ / 2)])}, about=about if i == 0 else None)
        door = .75 if y < 3 else 0; A(name + " by the stair", {**run, "path": up([(cx - door, -R2), (-X2, -R2), (-X2, -Z2), (-R1, -Z2), (-R1, -R2), (cx + door, -R2)])})
    moulding("plinth", Y0, [[-.05, 0], [.35, 0], [.35, 1.0], [.18, 1.15], [.18, 1.6], [-.05, 1.7]]); moulding("cross impost", S2 - 1.0, [[-.05, 0], [.12, 0], [.32, .4], [.32, .7], [-.05, .8]])
    for a, nm in ((1, "right"), (-1, "left")): A(f"great impost {nm}", {"type": "sweep", "sharp": True, "closed": True, "step": 60, "profile": [[-.05, 0], [.12, 0], [.34, .5], [.34, .8], [-.05, .9]], "at": [at(a * px, S1 - 1.1, 0)], "path": [[x * BX / 2, 0, z * Z2] for x, z in ((1, 1), (1, -1), (-1, -1), (-1, 1))]})
    # the entablature with its frieze of 172 m, the cornice on its brackets
    floor = lambda x, z, h, wx, wz, wr, top, **kw: {"type": "prism", "plan": {"points": [[-x, -z], [x, -z], [x, z], [-x, z]], "well": {"at": [r4(wx), r4(wz)], "radius": r4(wr + .06), "sides": 24}}, "height": h, **kw, "at": [at(0, top - h, 0)]}
    slab = lambda n, y, y1, out, about=None, h=hole: D.slabs(n, ring_rects(-X2 - out, -Z2 - out, X2 + out, Z2 + out, h), y, y1 - y, about=about)
    slab("architrave", YE, YF, .12); slab("frieze", YF, YC, .02, "THE FRIEZE: the armies of the Revolution and the Empire leave for war and come home, hundreds of figures 2.12 m high, right round"); slab("cornice", YC, YA - .7, .5); A("cornice head", floor(X2 + 1.15, Z2 + 1.15, .7, cx, cz, R, YA, kind="floor"), about="the great cornice, the hall's floor on it")
    edge = lambda x, z, step: [at(-x + 2 * x * (i + .5) / n, 0, b * z) for n in [round(2 * x / step)] for i in range(n) for b in (-1, 1)] + [at(a * x, 0, -z + 2 * z * (i + .5) / n, Q) for n in [round(2 * z / step)] for i in range(n) for a in (-1, 1)]
    lift = lambda P, y: [[p[0], r4(y), p[2], p[3]] for p in P]
    A("brackets", box(.55, .7, .6, lift(edge(X2 + .75, Z2 + .75, 1.45), YA - 1.29)), about="lions' heads and brackets under it")
    # the ATTIC: a hall within, thirty shields without
    AX, AZ = X2 - .5, Z2 - .5
    A("attic", {"type": "enclosure", "plan": {"rect": [r4(2 * AX), r4(2 * AZ)]}, "thickness": 1.6, "height": r4(YT - .6 - YA), "glass": False, "at": [at(0, YA, 0)]}, about="THE ATTIC: a hall as long as the arch, the museum")
    A("attic base", {"type": "sweep", "path": [[a * AX, YA, b * AZ] for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1))], "sharp": True, "closed": True, "step": 60, "profile": [[-.05, 0], [.35, 0], [.35, .9], [.1, 1.2], [-.05, 1.2]], "at": [at(0, 0, 0)]})
    n = 24; disc = lambda r, z: [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n)]; ys = YA + 4.7
    A("shields", Mesh().rings([disc(1.55, -.05), disc(1.55, .22), disc(1.25, .3), disc(1.2, .16), disc(.5, .34), disc(.02, .4)]).part(at=[at(-AX + 2 * AX * (i + .5) / 10, ys, b * AZ, 0 if b > 0 else 2 * Q) for i in range(10) for b in (-1, 1)] + [at(a * AX, ys, -AZ + 2 * AZ * (i + .5) / 5, a * Q) for i in range(5) for a in (-1, 1)]),
      about="THIRTY SHIELDS, a victory on each")
    A("attic pilasters", box(.9, .5, YT - 1.6 - YA - 1.2, lift([at(-AX + 2 * AX * i / 10, 0, b * (AZ + .1)) for i in range(11) for b in (-1, 1)] + [at(a * (AX + .1), 0, -AZ + 2 * AZ * i / 5, Q) for i in range(1, 5) for a in (-1, 1)], YA + 1.2)))
    R3 = 1.5; hx = 15.0; A("terrace", floor(X2 + .1, Z2 + .1, .6, hx, 0, R3, YT, flatRoof=True, walked=True), about="THE TERRACE, over the twelve avenues")
    A("terrace moulding", {"type": "sweep", "path": [[a * AX, YT - 1.6, b * AZ] for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1))], "sharp": True, "closed": True, "step": 60, "profile": [[-.05, 0], [.3, .3], [.75, .6], [.75, 1.02], [-.05, 1.02]], "at": [at(0, 0, 0)]})
    A("parapet", {"type": "enclosure", "plan": {"rect": [r4(W - .3), r4(T - .3)]}, "thickness": .45, "height": r4(TOP - YT), "openings": [], "at": [at(0, YT, 0)]}, about="its parapet")
    A("stair", {**newel(R, .16, YA - Y0, 20, 20, 0), "at": [at(cx, Y0, cz, math.radians(20))]}, about="THE STAIR, 200 steps to the hall")
    A("terrace stair", {**newel(R3, .14, YT - YA, 24, 20, 0), "at": [at(hx, YA, 0, math.radians(20))]}, about="and on to the terrace")
    # the sculpture: a group before each pier, a panel over it, Fames over the arch
    base = 5.0; zg = Z2 + 1.3
    A("group pedestals", box(6.6, 2.6, base - Y0, [at(a * px, Y0, b * zg) for a, b in four]), about="the pedestals of the four groups"); A("group pedestal caps", box(7.1, 2.9, .4, [at(a * px, base - .4, b * (zg + .15)) for a, b in four]))
    A("group rocks", box(4.4, 1.3, 4.6, [at(a * px, base, b * (Z2 + .65)) for a, b in four]), about="the mass the upper figure strides over")
    names = {(1, 1): "THE DEPARTURE OF THE VOLUNTEERS OF 1792, the Marseillaise, by Rude", (-1, 1): "THE TRIUMPH OF 1810, by Cortot", (1, -1): "RESISTANCE, 1814, by Etex", (-1, -1): "PEACE, 1815, by Etex"}
    for i, (a, b) in enumerate(four):
        f = FACE_PZ if b > 0 else FACE_NZ; fig = lambda k, x, y, z, **d: A(f"group {i + 1} figure {k}", statue((r4(a * px + x), r4(y), r4(b * z)), stone="limestone", face=f, seed=11 * i + k, **d), about=names[a, b] if k == 1 else None)
        fig(1, 0, base + 4.6, Z2 + .75, kind="woman", pose="victor", style="greek", wings="raised" if (a, b) != (-1, -1) else "folded", scale=2.6)
        for k, x in enumerate((-2.1, 0, 2.1)): fig(k + 2, x, base, zg + .55, kind="woman" if (k + i) % 4 == 3 else "man", pose="guard" if k != 1 else "stand", style="greek", scale=2.5)
    A("reliefs", box(11.4, .16, 4.3, [at(a * px, S1 + 1.4, b * (Z2 + .08)) for a, b in four] ), about="six reliefs: Aboukir, Arcole, Alexandria, the funeral of Marceau; Austerlitz and Jemappes on the narrow sides")
    A("side reliefs", box(.16, 11.4, 4.3, [at(a * (X2 + .08), S1 + 1.4, 0) for a in (-1, 1)])); A("relief frames", box(11.9, .1, 4.8, [at(a * px, S1 + 1.15, b * (Z2 + .05)) for a, b in four])); A("side relief frames", box(.1, 11.9, 4.8, [at(a * (X2 + .05), S1 + 1.15, 0) for a in (-1, 1)]))
    c = [(r4((R1 + 1.45) * math.cos(q)), r4((R1 + 1.45) * math.sin(q))) for q in [math.radians(14 + 62 * k / 8) for k in range(9)]]; tri = [list(p) for p in c] + [[c[-1][0], r4(R1 + 2.9)], [c[0][0], r4(R1 + 2.9)]]
    for sx, nm in ((1, "right"), (-1, "left")): A(f"fames {nm}", {"type": "screen", "outline": [[r4(sx * x), y] for x, y in tri], "t": .2, "at": [at(0, S1, Z2 + .14), at(0, S1, -Z2 - .14, 2 * Q)]}, about="FAMES with their trumpets, by Pradier" if sx > 0 else None)
    # under the vault
    A("unknown soldier", box(1.3, 2.3, .16, [at(0, Y0, 6.2)]), about="THE TOMB OF THE UNKNOWN SOLDIER of 1914-1918, buried here on 28 January 1921"); A("eternal flame", {"type": "column", "radius": .55, "height": .1, "sides": 24, "at": [at(0, Y0, 8.3)]}, about="the flame, lit again every evening since 1923")
    posts = [at(38 * math.sin(2 * math.pi * i / 64), .1, 38 * math.cos(2 * math.pi * i / 64), 2 * math.pi * i / 64) for i in range(64)]; A("bollards", {"type": "column", "radius": .28, "height": 1.1, "sides": 10, "at": posts}, about="the ring of stone posts")
    st = ["#d6c8ab", "#c4b492", "#a3946f", "#e6dcc4"]; rel = ["reliefs", "side reliefs", "frieze", "fames right", "fames left", "keystones", "cross keystones", "shields"]
    S.write("THE ARC DE TRIOMPHE, Paris (1806-1836, Jean Chalgrin and those after him; +z the Champs-Elysees): Napoleon's arch for the Grande Armee, 49.54 m high, one great vault and one across it, without a column. On the piers four groups -- the Marseillaise the best "
            "known --, over them six reliefs, a frieze right round, thirty shields; under it since 1921 the Unknown Soldier and the flame. A stair in one pier goes up to the hall in the attic, another on to the terrace over twelve avenues. (code/tools/archgen/arches.py)",
            [{"parts": ["pavement"], "pattern": "floors/sampietrini", "palette": "granite"}, {"parts": ["unknown soldier"], "color": "#4c4a48", "accent": "#b08a3a", "pat": "marble"}, {"parts": ["eternal flame"], "color": "#6d5a34", "accent": "#4a3d24", "pat": "marble", "_about": "bronze"},
             {"parts": rel, "pattern": "stone/candi reliefs", "palette": st, "scale": 1.3}, {"pattern": "stone/ashlar", "palette": st, "_about": "the warm limestone of Chateau-Landon"}],
            {"color": st[0], "accent": st[2], "pat": "ashlar"}, era="1836-today", region="France", facts={"height": {"value": TOP, "src": "Wikipedia"}, "width": {"value": W, "src": "Wikipedia"}, "great vault": {"value": 29.19, "src": "Wikipedia"}})


ALL = {"arch-of-titus": titus, "arch-of-septimius-severus": severus, "arc-du-carrousel": carrousel, "arc-de-triomphe": etoile}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
