# ROMAN ARCHES, AND THE ONE NAPOLEON BUILT AFTER THEM (2026-12-26), out of triumphal.py's pieces:
#   arch-of-titus              Rome, after AD 81   -- one passage
#   arch-of-septimius-severus  Rome, AD 203        -- three
#   arc-du-carrousel           Paris, 1806-1808    -- three, and one crossing them
#     python3 tools/archgen/arches.py [name...]
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, op, at, ROUND, FLAT
from lettering import FONT, raised
from monument import Site, box, add_patterns, R, FR
from quadriga import quadriga
from statuary import statue, FACE_PZ, FACE_NZ
from triumphal import triumphal_arch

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
            "made the lost outer parts new in travertine, and plain, so that no one should take them for old. (tools/archgen/arches.py)",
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
    arc = [(-r * math.cos(a), spr + r * math.sin(a)) for a in [.0 + k * 1.15 / 8 for k in range(9)]]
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
            "in its fourth line the name of Geta was cut away in 212, when his brother Caracalla had him killed. A STAIR in the south pier climbs to the attic. (tools/archgen/arches.py)",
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
            "of St Mark's in Venice. The palace burned in 1871; the arch now stands at the head of the axis to the Etoile. (tools/archgen/arches.py)",
            [{"parts": ["pavement"], "pattern": "floors/sampietrini", "palette": "granite"},
             {"parts": N, "color": "#7a6534", "accent": "#5f4e27", "pat": "marble", "_about": "gilt letters, dulled"},
             {"parts": ["columns 1 shafts", "columns 2 shafts"], "pattern": "stone/marble", "palette": ["#b5705c", "#9a5546", "#d9b3a2", "#8a4639"], "_about": "the red marble of Languedoc"},
             {"parts": [f"columns {k} {p}" for k in (1, 2) for p in ("bases", "capitals", "abaci")], "color": "#5f5b3e", "accent": "#4a4730", "pat": "marble", "_about": "bronze"},
             {"parts": [n for n in D.parts if n.startswith("quadriga ") and n != "quadriga base"], "color": "#c9a13f", "accent": "#a37f2b", "pat": "marble", "_about": "gilt lead and bronze"},
             {"parts": rel, "pattern": "stone/candi reliefs", "palette": st, "scale": .8},
             {"parts": ["pilasters", "ressauts"], "pattern": "stone/marble", "palette": ["#c58f7b", "#ad7463", "#dcc0b0", "#9a6152"], "_about": "the frieze and pilasters of rose Italian marble"},
             {"pattern": "stone/ashlar", "palette": st, "_about": "the pale limestone"}],
            {"color": st[0], "accent": st[2], "pat": "ashlar"}, era="1808-today", region="France")


ALL = {"arch-of-titus": titus, "arch-of-septimius-severus": severus, "arc-du-carrousel": carrousel}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
