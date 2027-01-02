# OTTOMAN MOSQUES (2026-12-26) on blue_mosque.py's components and one builder of halls, `Mosque`:
#   suleymaniye       Istanbul, 1550-57, Sinan: two half domes on the axis, windowed walls under the side arches, five domes along each aisle, four minarets round the court
#   selimiye          Edirne, 1568-75, Sinan's masterpiece: a dome of 31.28 m on eight piers, four minarets of 70.89 m at the hall's corners
#   sehzade           Istanbul, 1543-48: a dome between four half domes (`dome-cascade`)      fatih-mosque  Istanbul, 1767-71: the same plan, larger
#   bayezid-mosque    Istanbul, 1501-06: two half domes, four domes an aisle, two minarets far apart on its wings
#   mihrimah-edirnekapi  Istanbul, 1563-70: one dome on four arches filled with windows        nuruosmaniye  Istanbul, 1748-55, Ottoman baroque: one dome, an apse, a round court left out
#     python3 code/tools/archgen/ottoman_mosques.py [name...]
# THE FRAME: +z the qibla, the court -z; x across. Floors at 0.
# MEASURED (Wikipedia): Suleymaniye 58.5 by 57.5 m inside, the dome 26.5 m across, 53 high, the court 47 by 57, minarets 76 m; Selimiye 60 by 44 m, the dome 31.28 across, about 42 high, minarets 70.89, the court as large as the hall; Sehzade's dome
# 19 m, 37 high, court five bays a side; Fatih's dome 26 m; Bayezid's 17 m, the hall 40 m square; Mihrimah's 20 m, 37 high; Nuruosmaniye's 25.4 m, 43.5 high.
# ESTIMATED: piers, springings, wall thicknesses, roofs, windows, the lesser minarets. The founders' tombs stand in their garden (`tomb`, sizes ESTIMATED). NOT BUILT: the galleries, the schools, kitchens and baths of their foundations, the carved muqarnas.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, at
from monument import box
from precinct import Grounds
from ravenna import rails

Q = math.pi / 2; PT = {"profile": "pointed", "spread": .4}; RD = {"profile": "semicircular"}
cp = lambda use, params, pl, **k: {"type": "component", "use": "components/" + use, "params": params, "at": [[r4(v) for v in p] for p in pl], **k}
win = lambda q, w, s, p, **k: {"at": r4(q), "width": w, "sill": s, "springing": p, "head": PT, **k}
lead = {"parts": ["kind:dome", "kind:vault"], "surface": "roof", "pattern": "roofs/sheet metal", "palette": "lead"}


class Mosque:
    def __init__(m, key, name): m.S = Grounds(key, name); m.A = m.S.D.add; m.gold = ["alem", "minarets/finial"]; m.D = m.S.D

    def interior(m, name, plan, h, pl, **k): m.A(name, {"type": "interior", "plan": plan, "height": r4(h), "at": pl, **k})

    def dome(m, R, y, H, n, wW, about, t=.8, x=0, z=0):
        m.A("dome", cp("drum-dome", {"R": R, "dt": t, "H": H, "n": n, "every": 1, "winW": wW, "winSill": .5, "winH": r4(H - 1.0 - wW / 2), "profile": "semicircular", "domeT": t}, [[x, y, z, 0]], build=["drum", "dome"]), about=about)
        m.A("alem", {"type": "column", "radius": .3, "height": 4.2, "sides": 8, "taper": .2, "at": [at(x, r4(y + H + R + t - .06), z)]}, about="the gilt crescent's staff")

    def hall(m, R, P, W, L, SPR, ROOF, T, dH, n, s, nb, half=(0, 2), arcade=None, dome_about=""):
        """four piers, a dome R on them; `half`: the sides with a half dome (0 +z, 2 -z), the others walls of windows; aisles of nb domed bays s wide along +-x; walls T round W by L (half sizes inside)"""
        A = m.A; RING = SPR + R; z0 = R + P; dk = .6; xa = W - s; t1 = 1.2; m.__dict__.update(R=R, W=W, L=L, T=T, ROOF=ROOF, RING=RING, z0=z0, xa=xa); px = max(P, xa - R if xa - R < P + 4 else P + 2.8)
        A("piers", box(px, P, r4(RING), [at(sx * (R + px / 2), 0, sz * (R + P / 2)) for sx in (-1, 1) for sz in (-1, 1)]), about="the four great PIERS, buttressed out toward the aisles")
        A("great arches", {"type": "barrel", "width": 2 * R, "length": P, "springing": SPR, "top": r4(RING + 1), "head": RD, "at": [at(0, 0, -R), at(0, 0, R + P), at(-R, 0, 0, Q), at(R + P, 0, 0, Q)]}, about="the four great arches")
        A("pendentives", {"type": "pendentives", "span": 2 * R, "springing": SPR, "sides": n, "deck": {"thickness": 1.0, "out": P}, "at": [at(0, 0, 0)]}, about="the pendentives"); m.dome(R, r4(RING + 1), dH, n, 1.05, dome_about)
        tr = r4(P * .42); tp = [(sx * (R + P / 2), sz * (R + P / 2)) for sx in (-1, 1) for sz in (-1, 1)]; A("turrets", {"type": "prism", "plan": {"sides": 8, "radius": tr}, "height": r4(dH + 1.2), "flatRoof": True, "at": [at(x, r4(RING + 1), z) for x, z in tp]}, about="weight turrets on the piers"); A("turret caps", {"type": "dome", "radius": r4(tr * 1.06), "thickness": 0, "head": RD, "sides": 8, "turn": .5, "at": [at(x, r4(RING + 2.2 + dH), z) for x, z in tp]})
        HB = [0, 1, 2, 3, 4, 14, 15, 16, 17]; EX = [2, 16]; pl = [at(0, 0, z0 if k == 0 else -z0, 0 if k == 0 else math.pi) for k in half]; rt = 1.0; aw = r4(.225 * R + .1)
        if half:
            up = [[p[0], r4(p[1] + ROOF), p[2], p[3]] for p in pl]; ring = {"type": "ring", "count": 18, "rOuter": R, "rInner": R - rt}
            A("half rings", {**ring, "height": ROOF, "at": HB, "place": pl, "opening": {"width": aw, "sill": 0, "springing": r4(ROOF * .55), "head": PT}, "glass": False}, about="the arcades under the half domes")
            A("half ring windows", {**ring, "height": r4(SPR - ROOF), "y": ROOF, "at": [b for b in HB if b not in EX], "place": pl, "opening": {"width": 1.5, "sill": .7, "springing": r4(SPR - ROOF - 1.7), "head": PT}}); A("half ring blind", {**ring, "height": r4(SPR - ROOF), "y": ROOF, "at": EX, "place": pl, "solid": True})
            A("semidomes", {"type": "dome", "sweep": .5, "sides": 18, "radius": R, "thickness": rt, "head": RD, "at": [[p[0], SPR, p[2], p[3]] for p in pl]}, about="THE HALF DOMES, leaning on the great arches")
            er, et, ce = r4(.28 * R), .6, R - rt; ex = []
            for p in pl:
                for sd in (-1, 1): a = p[3] + sd * math.radians(40); ex.append([ce * math.sin(a), 0, p[2] + ce * math.cos(a), a])
            A("exedrae", cp("apse", {"R": er, "T": et, "H": r4(SPR - 1.4), "n": 12, "winW": .9, "winSill": r4(ROOF + .4), "winH": r4(min(2.2, SPR - ROOF - 2.6)), "domeT": et}, ex), about="two lesser half domes in the foot of each")
            def far(a):                                                              # the outline of the half ring and its exedrae, seen from the half ring's middle (a from its axis)
                r = R - .05
                for sd in (-1, 1):
                    b = a - sd * math.radians(40); q = ce * math.cos(b); disc = (er + et - .05) ** 2 - (ce * math.sin(b)) ** 2
                    if disc > 0 and q > 0: r = max(r, q + math.sqrt(disc))
                return r
            arc = [(far(a) * math.sin(a), z0 + far(a) * math.cos(a)) for a in [Q - math.pi * i / 72 for i in range(73)]]; X = max(xa, R + .05)
            for sd, nm in ((1, "right"), (-1, "left")):                              # (two pieces, meeting on the axis)
                half_arc = [q for q in (arc if sd > 0 else arc[::-1]) if q[0] * sd >= -1e-6]; ptsz = [(sd * X, z0), (sd * X, L + .3), (0, L + .3)] + half_arc[::-1]
                ar = sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(ptsz, ptsz[1:] + ptsz[:1])); ptsz = ptsz if ar < 0 else ptsz[::-1]
                A(f"roofs {nm}", {"type": "prism", "plan": {"points": [[r4(a), r4(b)] for a, b in ptsz]}, "height": dk, "flatRoof": True, "at": [[p[0], r4(ROOF - dk), 0, p[3]] for p in pl]})
            m.interior("semidome bays", {"sides": 18, "radius": R - rt / 2}, SPR - ROOF, up, of=["half rings"], arc=[-90, 90])
        m.tympana(R, P, SPR, ROOF, [("right", 1), ("left", -1)] if half else [("right", 1), ("left", -1), ("qibla", 2), ("front", 3)])
        # the aisles: walls on arches along and across, a dome to a bay
        b = 2 * L / nb; sz = r4(b - t1); zc = [-L + b * (i + .5) for i in range(nb)]; ax = [at(sd * (W - s / 2), 0, z) for sd in (-1, 1) for z in zc]
        cr = r4(min(s, sz) / 2); SA = r4(ROOF - dk - cr); o = r4(min(s, sz) - 1.6); ocr = {"sill": 0, "springing": r4(SA - .3), "head": RD, "glass": False}
        A("aisle arcades", {"type": "wall", "width": r4(2 * L), "height": r4(ROOF - dk), "thickness": t1, "openings": [{"at": r4(b * (i + .5)), "width": r4(min(o, sz - 1.4)), **ocr} for i in range(nb)], "at": [at(sd * (xa - t1 / 2) + t1 / 2 * 1, 0, 0, Q) for sd in (-1, 1)]}, about="the arcades along the aisles"); 
        A("aisle arches", {"type": "wall", "width": s, "height": r4(ROOF - dk), "thickness": t1, "openings": [{"at": r4(s / 2), "width": r4(s - 1.6), **ocr}], "at": [at(sd * (W - s / 2), 0, -L + b * i + t1 / 2) for sd in (-1, 1) for i in range(1, nb)]})
        A("aisle pendentives", {"type": "pendentives", "span": r4(2 * cr), "springing": SA, "sides": 16, "deck": {"thickness": dk, "out": .05}, "at": ax})
        if s - 2 * cr > .15 or sz - 2 * cr > .15:                                    # (a bay longer one way: flat strips beside the pendentives)
            if sz > s: A("aisle strips", box(s, r4((b - 2 * cr) / 2), dk, [at(p[0], r4(ROOF - dk), p[2] + d * (cr + (b - 2 * cr) / 4)) for p in ax for d in (-1, 1)]))
            else: A("aisle strips", box(r4((s - 2 * cr) / 2 + .02), b, dk, [at(p[0] + d * (cr + (s - 2 * cr) / 4), r4(ROOF - dk), p[2]) for p in ax for d in (-1, 1)]))
        A("aisle roof ribs", box(s, t1, dk, [at(sd * (W - s / 2), r4(ROOF - dk), -L + b * i) for sd in (-1, 1) for i in range(1, nb)]))
        x1 = R + .1; A("side roofs", box(r4(xa - x1), r4(2 * z0), dk, [at(sd * (x1 + xa) / 2, r4(ROOF - dk), 0) for sd in (-1, 1)]))
        A("aisle drums", {"type": "ring", "count": 16, "rOuter": r4(cr + .45), "rInner": cr, "height": 1.5, "turn": .5, "y": ROOF, "opening": {"width": .7, "sill": .3, "springing": .85, "head": RD}, "place": ax}); A("aisle domes", {"type": "dome", "sides": 16, "turn": -.5, "radius": r4(cr + .45), "thickness": .45, "head": RD, "at": [[p[0], r4(ROOF + 1.5), p[2], 0] for p in ax]}, about=f"the {'two four five'.split()[{2: 0, 4: 1, 5: 2}.get(nb, 1)] if nb in (2, 4, 5) else 'three'} domes over each aisle")
        A("aisle finials", {"type": "column", "radius": .12, "height": 1.7, "sides": 6, "taper": .25, "at": [[p[0], r4(ROOF + 1.9 + cr), p[2], 0] for p in ax]}); m.gold.append("aisle finials")
        m.interior("aisle drum spaces", {"sides": 16, "radius": r4(cr + .2)}, 1.5, [[p[0], ROOF, p[2], 0] for p in ax], of=["aisle drums"])
        u = r4(R + (z0 - R if half else P / 2)); m.interior("crossing", {"points": [[R, R], [R, u], [-R, u], [-R, R], [-(R + P / 2), R], [-(R + P / 2), -R], [-R, -R], [-R, -u], [R, -u], [R, -R], [R + P / 2, -R], [R + P / 2, R]]}, RING + 1 - ROOF, [at(0, ROOF, 0)], of=["piers"])
        # the walls
        th = r4(max(ROOF * .42, 5.6)); h0 = r4(max(ROOF * .48, th + .5)); lo, hi = (1.2, r4(max(2.6, ROOF * .26))), (h0, r4(min(h0 + 2.6, ROOF - .9))); low = lambda P_: [win(q, 1.5, *lo) for q in P_]; hh = lambda P_: [win(q, 1.35, r4(hi[0] - th), r4(hi[1] - th)) for q in P_]
        sx = [sg * (z + d) for sg in (1,) for z in zc for d in (-sz * .27, sz * .27)]; nx = []
        q = 3.4
        while q < xa - 2.2: nx.append(q); q += 3.4
        nx += [W - s / 2 - s * .24, W - s / 2 + s * .24]; fx = [d * v for v in nx for d in (-1, 1)]; dr = {"at": 0, "width": 2.6, "sill": 0, "springing": 3.6, "head": PT, "glass": False}
        A("walls", {"type": "enclosure", "plan": {"rect": [2 * (W + T), 2 * (L + T)]}, "thickness": T, "height": r4(ROOF + .9), "interior": ROOF, "tiers": [{"h": th, "openings": []}, {"openings": []}],
                    "faces": {"0": [{"h": th, "openings": low([v for v in fx if abs(v) > 4])}, {"openings": hh(fx + [0])}], "2": [{"h": th, "openings": low([v for v in fx if abs(v) > 3]) + [dr]}, {"openings": hh(fx + [0])}], "1": [{"h": th, "openings": low(sx)}, {"openings": hh(sx)}], "3": [{"h": th, "openings": low(sx)}, {"openings": hh(sx)}]}, "at": [at(0, 0, 0)]}, about="the WALLS, two rows of windows")
        A("buttresses", box(1.5, 1.7, r4(ROOF + .2), [at(sd * (W + T + .7), 0, -L + b * i) for sd in (-1, 1) for i in range(1, nb)])); A("cornice", {"type": "enclosure", "plan": {"rect": [2 * (W + T) + .7, 2 * (L + T) + .7]}, "thickness": .5, "height": .4, "openings": [], "at": [at(0, r4(ROOF + .86), 0)]})

    def tympana(m, R, P, SPR, ROOF, sides):
        """a wall of windows under a great arch, over the aisles' roofs"""
        rows = []; y = 0.0
        while ROOF + y + 3.0 < SPR + R - 1.2:
            top = max(0, ROOF + y + 3.0 - SPR); hw = math.sqrt(max(0, (R - .7) ** 2 - top ** 2)); k = int((hw - .9) / 2.5); rows.append({"h": 3.3, "openings": [win(2.5 * i, 1.5, .5, 2.0) for i in range(-k, k + 1)] if hw > 1.2 else []}); y += 3.3
        if ROOF + y < SPR + R - .3: rows.append({"openings": []})
        d = R + P / 2 - .45
        for nm, sd in sides:
            pl = at(sd * (d + .45), ROOF, 0, Q if sd > 0 else -Q) if sd in (1, -1) else at(0, ROOF, (d + .45) * (1 if sd == 2 else -1), 0 if sd == 2 else math.pi)
            m.A(f"tympanum {nm}", {"type": "wall", "width": 2 * R, "height": r4(R + SPR - ROOF), "thickness": .9, "tiers": rows, "at": [pl]}, about="THE WALLS OF WINDOWS under the side arches" if nm == "right" else None)

    def court(m, nx, nz, B, p=1.2, gate=13.0, SP=None):
        A = m.A; HO = m.L + m.T; hz = nz * B / 2; ZC = -HO - (hz + B - p / 2); far = ZC - hz - B - p / 2; q = {"B": B, "p": p, "SP": SP or r4(B * .62), "ow": r4(B * .56), "os": r4(B * .58), "cw": r4(B * .47), "cs": r4(B * .52)}
        A("riwaq", cp("riwaq", {"nx": nx, "nz": nz, "bB": 0, **q}, [[0, 0, ZC, 0]]), about=f"THE COURT, {nx} bays by {nz} inside its portico of {2 * (nx + 2) + 2 * nz} little domes")
        A("gateway", {"type": "wall", "width": 11.0, "height": gate, "thickness": 2.8, "at": [[0, 0, r4(far), 0]], "glass": False, "openings": [{"at": 5.5, "width": 4.2, "sill": 0, "springing": r4(gate * .5), "head": PT}]}, about="the court's great gate"); A("gateway crest", {**box(11.6, 3.4, .8, [at(0, gate, far - 1.4)]), "flatRoof": True})
        A("fountain basin", {"type": "prism", "plan": {"sides": 8, "radius": 1.9}, "height": .9, "flatRoof": True, "at": [at(0, 0, ZC)]}, about="the fountain in its middle"); A("fountain columns", {"type": "colonnade", "plan": "round", "order": "tuscan", "count": 8, "radius": 2.9, "columnR": .2, "height": 3.4, "sides": 8, "at": [at(0, 0, ZC)]}); A("fountain eave", {"type": "prism", "plan": {"sides": 8, "radius": 3.9}, "height": .35, "flatRoof": True, "at": [at(0, 3.4, ZC)]}); A("fountain dome", {"type": "dome", "radius": 2.9, "thickness": 0, "sides": 16, "head": RD, "at": [at(0, 3.75, ZC)]})
        m.ZC, m.far, m.cx = ZC, far, (nx + 2) * B / 2 + p / 2; return ZC, far
    def portico(m, n, B, p=1.2):
        A = m.A; HO = m.L + m.T; A("portico", cp("domed-arcade", {"n": n, "B": B, "p": p, "back": 0, "ends": 1, "SP": r4(B * .68), "ow": r4(B * .56), "os": r4(B * .64), "cw": r4(B * .47), "cs": r4(B * .56)}, [[0, 0, r4(-HO - B + p / 2), math.pi]]), about=f"THE PORTICO, {n} domed bays before the door"); m.far = -HO - B - p / 2

    def minarets(m, nm, pts, total, r, balconies, foot, about=None):
        cap = r4(4.2 * r + 1.3 * r); h = r4(total - foot - 1.2 - cap); m.A(nm, cp("ottoman-minaret", {"h": h, "r": r, "foot": foot, "balconies": balconies, "tier": r4(h / (balconies + .75)), "capRise": r4(4.2 * r)}, [[x, 0, z, 0] for x, z in pts]), about=about)

    def tomb(m, x, z, R, h, name="tomb", graves=((0, 1.0),), ring=False, yaw=math.pi, about=None):
        """a TURBE in the garden behind the qibla wall: eight sides, `R` to its corners, two rows of windows, a dome on a drum, a porch of four
        columns on its door's side (`yaw`); `graves` [(across, scale)] the cenotaphs under turbans; `ring`: a colonnade and its roof all round"""
        A = m.A; c8 = math.cos(math.pi / 8); ap = R * c8; side = 2 * R * math.sin(math.pi / 8); sn, cs = math.sin(yaw), math.cos(yaw); H = r4(h * .46)
        fro = lambda a, b, y=0, t=0: at(x + a * cs + b * sn, r4(y), z - a * sn + b * cs, yaw + t)                                     # (a across, b out toward the door)
        w = [win(d * side * .22, r4(side * .2), .9, r4(H * .62)) for d in (-1, 1)]; up = {"openings": [win(d * side * .22, r4(side * .18), .5, r4((h - H) * .55)) for d in (-1, 1)]}
        A(name, {"type": "enclosure", "plan": {"sides": 8, "radius": R}, "thickness": .9, "height": h, "openings": [], "interior": True, "tiers": [{"h": H, "openings": w}, up],
                 "faces": {"0": [{"h": H, "openings": [{"at": 0, "width": 1.6, "sill": 0, "springing": r4(min(2.3, H - 1.4)), "head": PT, "glass": False}]}, up]}, "at": [at(x, 0, z, yaw + math.pi / 8)]}, about=about)
        A(f"{name} cornice", {"type": "prism", "plan": {"sides": 8, "radius": r4(R + .3), "well": {"radius": r4(ap - 1.0), "sides": 24}}, "height": .4, "flatRoof": True, "railing": False, "at": [at(x, h, z, yaw + math.pi / 8)]})
        rd = r4(ap - 1.0); A(f"{name} dome", cp("drum-dome", {"R": rd, "dt": .5, "H": 1.9, "n": 16, "every": 1, "winW": .7, "winSill": .4, "winH": .8, "profile": "semicircular", "domeT": .5}, [[x, h + .4, z, 0]], build=["drum", "dome"]))
        A(f"{name} finial", {"type": "column", "radius": .13, "height": 2.0, "sides": 6, "taper": .25, "at": [at(x, r4(h + 2.3 + rd + .44), z)]}); m.gold.append(f"{name} finial")
        d = 3.0 if not ring else 0
        if d:
            A(f"{name} porch columns", {"type": "colonnade", "count": 1, "spacing": 1, "order": "tuscan", "columnR": .2, "height": 3.6, "sides": 12, "at": [fro(a, ap + d - .3) for a in (-side / 2, -side / 6, side / 6, side / 2)]}); A(f"{name} porch roof", {**box(r4(side + 1.0), d + .2, .45, [fro(0, ap + d / 2, 3.6)]), "flatRoof": True})
        else:
            n = 24; RC = R + 2.4; A(f"{name} colonnade", {"type": "colonnade", "plan": "round", "order": "tuscan", "count": n, "radius": RC, "columnR": .2, "height": 4.0, "sides": 10, "at": [at(x, 0, z)]}); A(f"{name} colonnade roof", {"type": "prism", "plan": {"sides": n, "radius": r4(RC + .6), "well": {"radius": r4(R - .1), "sides": 8}}, "height": .5, "flatRoof": True, "railing": False, "at": [at(x, 4.0, z, yaw + math.pi / 8)]})
        A(f"{name} cenotaphs", {"type": "roof", "form": "gable", "width": 1.1, "length": 2.6, "pitch": 48, "at": [fro(a, -.6, .5) for a, k in graves]}, about="the cenotaphs, each with a turban at its head"); A(f"{name} cenotaph feet", box(1.3, 2.8, .5, [fro(a, -.6) for a, k in graves]))
        m.back = max(getattr(m, "back", 0), z + R + (4 if ring else 1)); m.tombs = [*getattr(m, "tombs", []), name]

    def garden(m, w):
        """the walled GARDEN the tombs stand in, from the qibla wall back"""
        z0 = m.L + m.T; z1 = m.back + 3; bars = [win(q, 1.4, 1.1, 1.9, glass=False) for q in [4.0 * i for i in range(-int((w - 4) / 8), int((w - 4) / 8) + 1)]]
        m.A("garden wall", {"type": "enclosure", "plan": {"rect": [w, r4(z1 - z0)]}, "thickness": .6, "height": 3.6, "openings": [], "glass": False, "faces": {"0": bars, "1": [{"at": 0, "width": 2.0, "sill": 0, "springing": 1.9, "head": PT, "glass": False}], "3": [{"at": 0, "width": 2.0, "sill": 0, "springing": 1.9, "head": PT, "glass": False}]}, "at": [at(0, 0, (z0 + z1) / 2)]}, about="the walled garden of the tombs"); m.back = z1
        for sd, nm in ((-1, "left"), (1, "right")): m.A(f"garden grass {nm}", {**box(r4(w / 2 - 3.0), r4(z1 - z0 - 3.4), .07, [at(sd * (w / 4 + .3), 0, (z0 + z1) / 2)]), "walked": True})

    def horseshoe(m, B, R, h, n=9):
        """a HORSESHOE COURT before the portico: a half round of `n` domed bays, `B` deep, R to its outside, its gate on the axis"""
        A = m.A; z = m.far; ring = {"type": "ring", "count": 2 * n, "place": [at(0, 0, z, math.pi)]}; half = [*range(n // 2 + 1), *range(2 * n - n // 2, 2 * n)]; ri = R - B
        A("horseshoe wall", {**ring, "rOuter": R, "rInner": R - .9, "height": h, "at": half[1:], "opening": {"width": 1.5, "sill": 1.6, "springing": 3.6, "head": RD}, "glass": False}, about="THE HORSESHOE COURT, the only one in the empire"); A("horseshoe gate", {**ring, "rOuter": r4(R + .3), "rInner": r4(R - 1.2), "height": r4(h + 1.6), "at": [0], "opening": {"width": 2.8, "sill": 0, "springing": 4.0, "head": RD}, "glass": False})
        A("horseshoe arcade", {**ring, "rOuter": r4(ri + .8), "rInner": ri, "height": h, "at": half, "opening": {"width": r4(2 * ri * math.sin(math.pi / 2 / n) - 1.1), "sill": 0, "springing": r4(h - 2.4), "head": RD}, "glass": False}, about="its arcade")
        arc = lambda r: [(r * math.sin(a), z - r * math.cos(a)) for a in [-Q + math.pi * i / (4 * n) for i in range(4 * n + 1)]]; P = arc(R + .3) + arc(ri - .2)[::-1]
        if sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(P, P[1:] + P[:1])) > 0: P = P[::-1]
        A("horseshoe roof", {"type": "prism", "plan": {"points": [[r4(a), r4(b)] for a, b in P]}, "height": .5, "flatRoof": True, "railing": False, "at": [at(0, h, 0)]}); rm = (R + ri) / 2; t = [math.pi * (i + .5) / n - Q for i in range(n)]; rd = r4(min(B, math.pi * rm / n) / 2 - .35)
        A("horseshoe domes", {"type": "dome", "sides": 16, "radius": rd, "thickness": 0, "head": {"profile": "segmental", "rise": r4(rd * .8)}, "at": [at(rm * math.sin(a), h + .48, z - rm * math.cos(a)) for a in t]}); m.far = z - R - 1

    def furnish(m, zq, lampR, yc, minbar=4.2):
        """the mihrab in the qibla wall (its face at zq), the minbar to its right, the ring of oil lamps under the dome (yc: the height of the dome's shell over a radius), carpets"""
        A = m.A; f = .06; A("carpet", {**box(2 * m.W, 2 * m.L, f, [at(0, 0, 0)]), "walked": True}, about="the carpets, a row to pray in"); z = zq
        A("mihrab frame", box(1.0, .8, 6.2, [at(d * 1.75, 0, z - .4) for d in (-1, 1)]), about="THE MIHRAB, marble, toward Mecca"); A("mihrab head", box(4.5, .8, 2.0, [at(0, 6.2, z - .4)])); A("mihrab crest", {"type": "screen", "outline": [[-2.25, 0], [2.25, 0], [1.2, 1.0], [0, 2.2], [-1.2, 1.0]], "t": .3, "at": [at(0, 8.18, z - .4)]})
        A("mihrab niche", box(2.5, .1, 6.25, [at(0, 0, z - .05)])); A("mihrab hood", {"type": "loft", "axis": "y", "sides": 10, "smooth": 0, "sections": [{"s": q, "u": 0, "v": 0, "a": a, "b": b, "n": 1.2} for q, a, b in ((0, .05, .05), (.5, .5, .25), (1.0, .9, .45), (1.5, 1.24, .68))], "at": [at(0, 4.72, z - .1)]}, about="its hood of stalactites"); A("candlesticks", {"type": "column", "radius": .22, "height": 2.3, "sides": 10, "taper": .7, "at": [at(d * 2.9, 0, z - 1.3) for d in (-1, 1)]}, about="brass candlesticks as tall as a man")
        n = round(minbar / .27); x = 4.6; ln = n * .3; z1 = z - 1.7; A("minbar", {"type": "flight", "width": 1.1, "run": .3, "rise": r4(minbar / n), "steep": True, "base": 0, "top": minbar, "landing": 1.3, "railing": False, "at": [at(x, 0, z1 - ln, -Q)]}, about="THE MINBAR, a marble stair up to the preacher's place")
        A("minbar sides", {"type": "screen", "outline": [[0, 0], [ln + 1.3, 0], [ln + 1.3, minbar + .8], [ln, minbar + .8], [0, .8]], "t": .1, "at": [at(x + q, 0, z1 - ln, -Q) for q in (-.05, 1.15)]}); A("minbar gate", box(.18, .22, 3.0, [at(x + q, 0, z1 - ln - .15) for q in (.0, 1.1)])); A("minbar gate head", box(1.5, .3, .6, [at(x + .55, 3.0, z1 - ln - .15)])); A("minbar posts", box(.12, .12, 2.3, [at(x + q, minbar, z1 + w) for q in (.08, 1.02) for w in (.1, 1.2)])); A("minbar hood", {"type": "dome", "radius": .95, "thickness": 0, "sides": 8, "turn": .5, "head": {"profile": "trigonal", "rise": 3.0}, "at": [at(x + .55, minbar + 2.28, z1 + .65)]})
        y = 4.6; L = []; k = 40; C = lambda r, i, yy: [r4(r * math.cos(2 * math.pi * i / k)), yy, r4(r * math.sin(2 * math.pi * i / k))]
        for r in (lampR, lampR * .62): L += [C(r, i, y) + C(r, i + 1, y) for i in range(k)]
        L += [C(lampR, i, y) + C(lampR * .62, i, y) for i in range(0, k, 5)]; A("lamp chains", rails([C(lampR, i, y) + C(lampR, i, r4(yc(lampR) + .1)) for i in range(0, k, 10)], .035)); A("lamp rings", rails(L, .07), about="THE LAMPS, great iron rings hung low over the carpet")
        A("lamps", {"type": "loft", "axis": "y", "sides": 7, "smooth": 1, "sections": [{"s": q, "u": 0, "v": 0, "a": a, "b": a, "n": 2} for q, a in ((-.34, .04), (-.28, .08), (-.1, .13), (.02, .11))], "at": [at(p[0], y, p[2]) for r in (lampR, lampR * .62) for p in (C(r, i + .5, y) for i in range(0, k, 2 if r == lampR else 3))]})

    def write(m, about, era, facts, extra=(), stone="limestone", city="Istanbul", paint="iznik", region="Turkey"):
        A = m.A; W, x1, z0, z1 = m.W + m.T, max(m.W + m.T, getattr(m, "cx", 0)) + 7, getattr(m, "far", -m.L - m.T) - 9, max(m.L + m.T, getattr(m, "back", 0)) + 7; A("ground", {**box(r4(2 * x1), r4(z1 - z0), .3, [at(0, -.3, (z0 + z1) / 2)]), "walked": True}); m.D.first(["ground"])
        RW = ["#a8564c", "#e3dac8", "#b4665a", "#d6cdb9"]; white = {"color": "#ece5d6", "accent": "#d9cfba", "pat": "plaster"}
        rules = [*extra, {"parts": m.gold, "pattern": "roofs/gold leaf"}, {"parts": ["lamp rings", "lamp chains"], "color": "#5d5344", "accent": "#443c31", "pat": "metal"}, {"parts": ["lamps"], "color": "#f2e6bf", "accent": "#e3cf94", "pat": "plain"}, {"parts": ["carpet"], "pattern": "carpets/prayer rows", "palette": "carpet-red"},
                 {"parts": ["garden grass left", "garden grass right"], "color": "#5d7a38", "accent": "#4a6529", "pat": "plain"},
                 *([{"parts": m.tombs, "surface": "wall", "side": "in", "below": 4.2, "pattern": "tiles/iznik carnation", "palette": "iznik"}, {"parts": [f"{t} cenotaphs" for t in m.tombs], "color": "#2f5a45", "accent": "#b58a3a", "pat": "plain"}] if getattr(m, "tombs", 0) else []),
                 {"parts": ["mihrab niche"], "pattern": "tiles/iznik rumi", "palette": "iznik"}, {"parts": ["mihrab frame", "mihrab head", "mihrab crest", "mihrab hood", "minbar", "minbar sides", "minbar gate", "minbar gate head", "minbar posts"], "pattern": "stone/marble", "palette": "carrara"}, {"parts": ["minbar hood"], "pattern": "roofs/gold leaf"}, {"parts": ["candlesticks"], "color": "#b08d3f", "accent": "#8a6c2c", "pat": "metal"},
                 lead, {"parts": ["semidomes", "exedrae/half dome"], "side": "out", "pattern": "roofs/sheet metal", "palette": "lead"}, {"parts": ["great arches"], "side": "in", "pattern": "stone/striped courses", "palette": RW}, {"parts": ["dome", "semidomes", "exedrae", "aisle domes", "pendentives", "aisle pendentives"], "side": "in", "pattern": "painted/kalemisi", "palette": paint},
                 {"parts": ["walls"], "surface": "wall", "side": "in", "below": 2.6, "pattern": "tiles/iznik carnation", "palette": "iznik"}, {"parts": ["fountain basin", "fountain columns"], "pattern": "stone/marble", "palette": "carrara"}, {"surface": "floor", "side": "in", "pattern": "floors/flagstones", "palette": "marble-grey"}, {"surface": "roof", "pattern": "roofs/sheet metal", "palette": "lead"}, {"parts": ["roofs right", "roofs left", "side roofs", "aisle strips", "aisle roof ribs"], "surface": "floor", "pattern": "roofs/sheet metal", "palette": "lead"}, {"surface": "floor", "pattern": "floors/flagstones", "palette": "marble-grey"},
                 {"side": "in", **white}, {"pattern": "stone/ashlar", "palette": stone}]
        have = lambda n: any(p == n or p.startswith(n + " ") for p in m.D.parts) or "/" in n
        rules = [({**r, "parts": [p for p in r["parts"] if p.startswith("kind:") or have(p)]} if isinstance(r.get("parts"), list) else r) for r in rules]; rules = [r for r in rules if r.get("parts", True)]
        m.S.write(about + " (code/tools/archgen/ottoman_mosques.py)", rules, {"color": "#c9c1ae", "accent": "#a89f8a", "pat": "ashlar"}, era=era, region=region, facts={k: {"value": v, "src": "Wikipedia"} for k, v in facts.items()})


def shell(R, y): return lambda r: y + math.sqrt(R * R - r * r)
def suleymaniye():
    m = Mosque("suleymaniye", "Süleymaniye Mosque"); R = 13.25; m.hall(R, 2.6, 29.25, 29.2, 21.6, 16.0, 2.4, 3.9, 32, 10.4, 5, dome_about="THE DOME, 26.5 m across and 53 m high, as wide as half its height"); m.court(7, 5, 6.3, gate=15.0); y = 21.6 + R + 1 + 3.9
    q = m.cx + 1.2; m.minarets("minarets", [(d * q, -31.6 - 3.0) for d in (-1, 1)], 76.0, 2.1, 3, 13.0, "FOUR MINARETS at the court's corners with ten balconies in all: Suleiman was the tenth sultan"); m.minarets("court minarets", [(d * q, m.far + 1.0) for d in (-1, 1)], 56.0, 1.8, 2, 9.0)
    m.A("porphyry columns", {"type": "colonnade", "count": 1, "spacing": 1, "order": "tuscan", "columnR": .6, "height": 9.0, "sides": 20, "at": [at(d * (R + 1.3), 0, e * R / 3) for d in (-1, 1) for e in (-1, 1)]}, about="four great columns of red granite between the piers: one came from Baalbek, one from Alexandria, two from the city")
    m.A("side arcades", {"type": "wall", "width": 2 * R, "height": r4(16.0 - .6 - 9.0), "thickness": 1.3, "openings": [{"at": r4(R / 3 * (2 * i + 1)), "width": 7.2, "sill": 0, "springing": .7, "head": PT, "glass": False} for i in range(3)], "at": [at(d * (R + 1.3) + .65, 9.0, 0, Q) for d in (-1, 1)]}); m.gold.append("court minarets/finial"); m.furnish(29.2, 8.6, shell(R, y))
    m.tomb(6.0, 31.6 + 17.0, 7.0, 9.0, graves=((0, 1), (-2.2, 1), (2.2, 1)), ring=True, about="THE TOMB OF SULEIMAN (1566), eight-sided within a colonnade, his daughter Mihrimah and two later sultans beside him"); m.tomb(-13.0, 31.6 + 15.0, 4.8, 7.4, name="Hurrem's tomb", about="THE TOMB OF HURREM (Roxelana, 1558), smaller, its tiles a garden in flower"); m.garden(50.0)
    m.write("THE SULEYMANIYE, Istanbul (Mimar Sinan, 1550-57), Suleiman the Magnificent's, on the third hill. +z the qibla. MEASURED (Wikipedia): inside 58.5 by 57.5 m, the dome 26.5 m across and 53 m high, the court 47 by 57, the taller minarets 76 m. WELL KNOWN: two half domes on the axis, windowed walls under the side arches, five domes an aisle, ten balconies. ESTIMATED: piers, springings, thicknesses, the shorter minarets (56 m). CHANGED: the aisles' domes are all one size. NOT BUILT: the galleries, the schools and kitchens.", "1557-today", {"dome": 26.5, "height": 53, "minarets": 76},
            [{"parts": ["porphyry columns shafts"], "color": "#a4685c", "accent": "#7d4a41", "pat": "granite"}, {"parts": ["side arcades"], "pattern": "stone/striped courses", "palette": ["#a8564c", "#e3dac8", "#b4665a", "#d6cdb9"]}])
def bayezid():
    m = Mosque("bayezid-mosque", "Bayezid II Mosque"); R = 8.5; m.hall(R, 2.0, 20.0, 19.4, 13.4, 10.6, 1.9, 2.8, 20, 8.5, 4, dome_about="the dome, 17 m across on twenty windows"); m.court(5, 5, 5.7, gate=11.0); y = 13.4 + R + 1 + 2.8
    m.A("wings", {"type": "enclosure", "plan": {"rect": [17.0, 9.0]}, "thickness": 1.2, "height": 7.4, "openings": [], "faces": {f: [win(q, 1.3, 1.2, 3.4) if q or f == "0" else win(0, 1.5, 0, 2.6, glass=False) for q in (-5, 0, 5)] for f in "02"}, "at": [at(d * (21.9 + 8.4), 0, -16.8) for d in (-1, 1)]}, about="THE WINGS, guest rooms for wandering dervishes, a minaret at the end of each: 79 m lie between them"); m.A("wing roofs", box(17.6, 9.6, .5, [at(d * (21.9 + 8.4), 7.4, -16.8) for d in (-1, 1)])); m.A("wing domes", {"type": "dome", "radius": 3.4, "thickness": 0, "sides": 16, "head": RD, "at": [at(d * (21.9 + 8.4 + e * 4.2), 7.9, -16.8) for d in (-1, 1) for e in (-1, 1)]})
    m.minarets("minarets", [(d * 41.0, -16.8) for d in (-1, 1)], 48.0, 1.7, 1, 8.6, "its two minarets, inlaid with red stone"); m.furnish(19.4, 5.4, shell(R, y), 3.2); m.cx = 44
    m.tomb(0, 21.3 + 12.0, 5.6, 8.0, about="THE TOMB OF BAYEZID II, built by his son Selim"); m.garden(34.0)
    m.write("THE BAYEZID II MOSQUE, Istanbul (1501-06), the oldest great mosque in the city to stand as it was built. +z the qibla. MEASURED (Wikipedia): the hall about 40 m a side, the dome about 17 m, two half domes on the axis, four domes an aisle, twenty windows round the dome, 24 domes round the court. ESTIMATED: heights, thicknesses, the wings, the minarets (48 m). NOT BUILT: the sultan's loge, the lesser tombs, the school.", "1506-today", {"dome": 17, "side": 40}, [{"parts": ["wing roofs"], "pattern": "roofs/sheet metal", "palette": "lead"}])
def mihrimah():
    m = Mosque("mihrimah-edirnekapi", "Mihrimah Sultan Mosque, Edirnekapı"); R = 10.0; m.hall(R, 2.4, 19.6, 12.4, 13.2, 9.4, 1.8, 2.8, 24, 6.8, 3, half=(), dome_about="THE DOME, 20 m across and 37 m high, on four arches that are nothing but windows"); m.portico(7, 5.4); y = 13.2 + R + 1 + 2.8
    m.minarets("minarets", [(21.4 + 1.6, -12.9)], 50.0, 1.35, 1, 10.0, "a single slender minaret, fallen in the earthquake of 1894 and set up again"); m.furnish(12.4, 6.4, shell(R, y), 3.4)
    m.write("THE MIHRIMAH SULTAN MOSQUE at Edirnekapi, Istanbul (Mimar Sinan, 1563-70), for Suleiman's daughter, on the city's highest hill. +z the qibla. MEASURED (Wikipedia): one dome 20 m across, 37 m high, over a tower at each corner; three domed bays an aisle; a portico of seven domes. ESTIMATED: heights, thicknesses, the minaret (50 m). NOT BUILT: the galleries, the court with its school, the baths.", "1570-today", {"dome": 20, "height": 37})
def nuruosmaniye():
    m = Mosque("nuruosmaniye", "Nuruosmaniye Mosque"); R = 12.7; m.hall(R, 2.8, 21.0, 15.6, 14.0, 10.2, 1.9, 3.1, 28, 4.6, 5, half=(), dome_about="THE DOME, 25.4 m across, 43.5 high, over four arches of windows"); m.portico(5, 6.8); m.horseshoe(6.0, 18.6, 6.8); y = 14.0 + R + 1 + 3.1
    m.minarets("minarets", [(d * (22.9 + 2.0), -17.0) for d in (-1, 1)], 62.0, 1.8, 2, 11.0, "two minarets, their caps of stone, the first so in the empire"); m.furnish(15.6, 8.4, shell(R, y), 3.8)
    m.write("THE NURUOSMANIYE, Istanbul (Simeon Kalfa, 1748-55), 'the light of Osman', the first great mosque of the Ottoman baroque, at the Grand Bazaar's gate. +z the qibla. MEASURED (Wikipedia): one dome 25.4 m across, 43.5 m high, on four great arches full of windows; two minarets of two balconies. ESTIMATED: heights, thicknesses, the side galleries, the minarets (62 m). NOT BUILT: the mihrab's apse, the sultan's ramp, the cistern under it.", "1755-today", {"dome": 25.4, "height": 43.5}, stone="marble-grey")


def cascade(key, name, R, P, G, T, SPR, ROOF, dH, n, court, about, era, facts, mins, more=None, tier=4.2, paint="iznik"):
    m = Mosque(key, name); W = 2 * R + P + G; m.W = m.L = W; m.T = T; k = R / 11.75
    m.A("hall", cp("dome-cascade", {"R": R, "P": P, "G": G, "T": T, "SPR": SPR, "ROOFt": ROOF, "dH": dH, "n": n, "exR": r4(3.3 * k), "aW": r4(2.6 * k), "aS": r4(7.0 * ROOF / 12), "wH": r4(SPR - ROOF - 1.9), "exWinH": 1.0, "tR": r4(P * .36), "tierH": 6.1, "oW": 1.3, "oGap": r4(2.2 * k), "oPier": r4(6.4 * k), "doorX": r4(W * .8)}, [[0, 0, 0, 0]]), about="THE HALL (`dome-cascade`): a dome between four half domes, two lesser ones in the foot of each, a small dome in every corner")
    m.court(*court); mins(m); more and more(m); y = SPR + R + 1 + dH; m.furnish(W, r4(R * .64), shell(R, y), 3.6); m.gold += ["hall/alem", "hall/turret finials", "hall/corner finials"]
    m.write(about, era, facts, [{"parts": ["hall/semidomes", "hall/exedrae/half dome"], "side": "out", "pattern": "roofs/sheet metal", "palette": "lead"}, {"parts": ["hall"], "surface": "wall", "side": "in", "below": 2.6, "pattern": "tiles/iznik carnation", "palette": "iznik"}, {"parts": ["hall/great arches"], "side": "in", "pattern": "stone/striped courses", "palette": ["#a8564c", "#e3dac8", "#b4665a", "#d6cdb9"]}, {"parts": ["hall/dome", "hall/semidomes", "hall/exedrae", "hall/pendentives", "hall/corner domes", "hall/corner pendentives"], "side": "in", "pattern": "painted/kalemisi", "palette": paint}])
def sehzade():
    cascade("sehzade", "Şehzade Mosque", 9.5, 3.0, 1.0, 2.0, 13.8, 10.4, 3.0, 24, (5, 5, 6.1), "THE SEHZADE MOSQUE, Istanbul (Mimar Sinan, 1543-48), for Suleiman's son Mehmed, dead at twenty-one: Sinan called it his apprentice work. +z the qibla. MEASURED (Wikipedia): the dome 19 m across and 37 m high between four half domes, small domes in the corners, a court of five bays a side, two minarets of two balconies. ESTIMATED: heights, thicknesses, the minarets (55 m). CHANGED: the hall is some 5 m wider than the real one (the arches stand between dome and half domes). NOT BUILT: the schools.", "1548-today", {"dome": 19, "height": 37},
            lambda m: m.minarets("minarets", [(d * (m.W + m.T + 1.9), -(m.L + m.T) - 1.0) for d in (-1, 1)], 55.0, 1.6, 2, 10.0, "two minarets, carved with knots in low relief"),
            lambda m: (m.tomb(7.0, m.L + m.T + 11.0, 5.4, 8.6, graves=((0, 1), (-1.8, 1), (1.8, 1)), about="THE TOMB OF PRINCE MEHMED (1544), a fluted dome over tiles of apple green and yellow"), m.garden(40.0)))
def fatih():
    cascade("fatih-mosque", "Fatih Mosque", 13.0, 4.4, 1.6, 2.4, 14.6, 11.0, 3.4, 32, (5, 5, 7.6), "THE FATIH MOSQUE, Istanbul (Mehmed Tahir Agha, 1767-71), on the place of Mehmed the Conqueror's of 1463-70, which fell in 1766, and of the Church of the Holy Apostles before it. +z the qibla. MEASURED (Wikipedia): the dome 26 m across between four half domes, two minarets of two balconies. ESTIMATED: heights (the dome 45 m), thicknesses, the court of 1470, the minarets (60 m). NOT BUILT: the eight colleges.", "1771-today", {"dome": 26},
            lambda m: m.minarets("minarets", [(d * (m.W + m.T + 2.2), -(m.L + m.T) - 1.4) for d in (-1, 1)], 60.0, 1.9, 2, 11.0, "two minarets"),
            lambda m: (m.tomb(0, m.L + m.T + 14.0, 6.6, 9.2, about="THE TOMB OF MEHMED THE CONQUEROR, rebuilt after the earthquake of 1766"), m.tomb(-16.0, m.L + m.T + 12.0, 4.4, 7.0, name="Gulbahar's tomb", about="the tomb of Gulbahar, mother of Bayezid II"), m.garden(50.0)))


def selimiye():
    m = Mosque("selimiye", "Selimiye Mosque"); A = m.A; R, W, L, T, ROOF = 15.64, 27.8, 19.8, 2.2, 13.2; m.W, m.L, m.T = W, L, T; SPR, TOP = 15.7, 22.4; t8 = math.tan(math.pi / 8); side = 2 * R * t8; tw = 1.5; RV = (R + tw / 2) / math.cos(math.pi / 8); dH = 3.06
    V = [(RV * math.sin(a), RV * math.cos(a)) for a in [math.radians(22.5 + 45 * k) for k in range(8)]]; pr = lambda rad, sd=12: {"type": "prism", "plan": {"sides": sd, "radius": rad}, "flatRoof": True}
    A("piers", {**pr(1.95), "height": TOP, "at": [at(x, 0, z) for x, z in V]}, about="EIGHT PIERS, so slender for what they bear that the hall is one space"); fc = [(math.radians(45 * k), k) for k in range(8)]; w = r4(side + .6); mid = lambda a, rr: (rr * math.sin(a), rr * math.cos(a))
    arch = lambda sp, wd: [{"at": r4(w / 2), "width": wd, "sill": 0, "springing": sp, "head": RD, "glass": False}]
    A("diagonal arches", {"type": "wall", "width": w, "height": r4(TOP - ROOF), "thickness": tw, "openings": arch(r4(SPR - ROOF), 10.4), "at": [at(*(lambda q: (q[0], ROOF, q[1]))(mid(a, R + tw)), a) for a, k in fc if k % 2]}, about="the arches of the octagon")
    A("axis walls", {"type": "wall", "width": w, "height": r4(TOP - ROOF), "thickness": tw, "tiers": [{"h": 3.4, "openings": [win(2.3 * i, 1.4, .6, 2.1) for i in range(-2, 3)]}, {"h": 3.2, "openings": [win(2.3 * i, 1.4, .4, 1.9) for i in range(-1, 2)]}, {"openings": []}], "at": [at(*(lambda q: (q[0], ROOF, q[1]))(mid(a, R + tw)), a) for a, k in fc if k % 2 == 0]}, about="walls of windows on the four sides")
    A("low arches", {"type": "wall", "width": w, "height": ROOF, "thickness": tw, "openings": arch(6.6, 9.4), "at": [at(*(lambda q: (q[0], 0, q[1]))(mid(a, R + tw)), a) for a, k in fc if k % 2 == 0]}, about="wide arches under them, out to the aisles")
    er, et = 5.5, .8; ex = [(mid(a, R + tw - .3), a) for a, k in fc if k % 2]; pl = [at(q[0], 0, q[1], a) for q, a in ex]; HB = [0, 1, 2, 3, 9, 10, 11]; ring = {"type": "ring", "count": 12, "rOuter": er + et, "rInner": er, "place": pl, "at": HB}
    A("half rings", {**ring, "height": ROOF, "opening": {"width": 2.0, "sill": 0, "springing": 8.2, "head": PT}, "glass": False}, about="the exedrae in the corners, on arches"); A("half ring windows", {**ring, "height": r4(SPR - ROOF), "y": ROOF, "opening": {"width": 1.0, "sill": .45, "springing": 1.4, "head": PT}}); A("semidomes", {"type": "dome", "sweep": .5, "sides": 12, "radius": er + et, "thickness": et, "head": RD, "at": [[p[0], SPR, p[2], p[3]] for p in pl]}, about="four half domes on the diagonals")
    pts = lambda rr: [[r4(rr / math.cos(math.pi / 8) * math.sin(-a)), r4(rr / math.cos(math.pi / 8) * math.cos(a))] for a in [math.radians(22.5 + 45 * k) for k in range(8)]]
    A("drum deck", {"type": "prism", "plan": {"points": pts(R + tw + .3), "well": {"radius": R, "sides": 32}}, "height": r4(42 - R - dH - TOP), "flatRoof": True, "railing": False, "at": [at(0, TOP, 0)]}); m.dome(R, r4(42 - R - dH), dH, 32, 1.3, "THE DOME, 31.28 m across and 42 m high: 'six cubits higher and four wider than Hagia Sophia's', Sinan is made to say", t=.9)
    A("turrets", {**pr(1.5, 8), "height": 5.2, "at": [at(x, TOP - .02, z) for x, z in V]}, about="eight turrets that weigh the piers down"); A("turret caps", {"type": "dome", "radius": 1.6, "thickness": 0, "head": {"profile": "trigonal", "rise": 2.6}, "sides": 8, "turn": .5, "at": [at(x, TOP + 5.16, z) for x, z in V]})
    def far(a):
        k = round(a / (math.pi / 4)); r = (R + tw - .06) / math.cos(a - k * math.pi / 4)
        for q, b in ex:
            c = math.hypot(*q); u = math.cos(a - b) * c; d = (er + et - .06) ** 2 - (math.sin(a - b) * c) ** 2
            if d > 0 and u > 0: r = max(r, u + math.sqrt(d))
        return r
    for sd, nm in ((1, "right"), (-1, "left")):
        arc = [(sd * far(a) * math.sin(a), far(a) * math.cos(a)) for a in [math.pi * i / 144 for i in range(145)]]; P = [(0, L + .3), (sd * (W + .3), L + .3), (sd * (W + .3), -L - .3), (0, -L - .3)] + arc[::-1]
        if sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(P, P[1:] + P[:1])) > 0: P = P[::-1]
        A(f"roofs {nm}", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in P]}, "height": .6, "flatRoof": True, "at": [at(0, r4(ROOF - .6), 0)]})
    m.interior("octagon", {"points": pts(R + tw / 2)}, TOP - ROOF, [at(0, ROOF, 0)], of=["axis walls"]); m.interior("exedra spaces", {"sides": 12, "radius": er + et / 2}, SPR - ROOF, [[p[0], ROOF, p[2], p[3]] for p in pl], of=["half rings"], arc=[-90, 90])
    fx = [d * v for v in (7.2, 10.6, 15.6, 19.0, 23.6) for d in (-1, 1)]; sx = [d * v for v in (2.2, 6.0, 11.0, 15.4) for d in (-1, 1)]; dr = lambda q, w: {"at": q, "width": w, "sill": 0, "springing": 3.4, "head": PT, "glass": False}; th = 6.4; lo = lambda P: [win(q, 1.5, 1.2, 3.2) for q in P]; hi = lambda P: [win(q, 1.4, 1.1, 3.6) for q in P]
    A("walls", {"type": "enclosure", "plan": {"rect": [2 * (W + T), 2 * (L + T)]}, "thickness": T, "height": ROOF + .9, "interior": ROOF, "openings": [], "faces": {"0": [{"at": 0, "width": 9.4, "sill": 0, "springing": 7.4, "head": RD, "glass": False}] + [win(q, 1.5, s0, s1) for q in fx if abs(q) > 9 for s0, s1 in ((1.2, 3.4),)], "2": [{"h": th, "openings": [dr(0, 2.8)] + lo(fx)}, {"openings": hi(fx + [0])}], "1": [{"h": th, "openings": lo(sx)}, {"openings": hi(sx)}], "3": [{"h": th, "openings": lo(sx)}, {"openings": hi(sx)}]}, "at": [at(0, 0, 0)]}, about="the walls, 60 by 44 m outside")
    A("cornice", {"type": "enclosure", "plan": {"rect": [2 * (W + T) + .7, 2 * (L + T) + .7]}, "thickness": .5, "height": .4, "openings": [], "at": [at(0, ROOF + .86, 0)]}); A("mihrab apse", cp("apse", {"R": 5.4, "T": 1.2, "H": 7.3, "n": 16, "winW": 1.1, "winSill": 4.2, "winH": 2.0, "domeT": 1.2}, [[0, 0, L + T - .15, 0]]), about="THE APSE behind the qibla wall, lit from three sides, its Iznik tiles the finest there are"); A("apse carpet", {"type": "column", "radius": 5.5, "height": .05, "sides": 32, "walked": True, "at": [at(0, 0, L + T - .1)]})
    # the side galleries, a stair up to each
    gx = 20.8; A("galleries", box(W - gx, 2 * L, .5, [at(d * (W + gx) / 2, 6.0, 0) for d in (-1, 1)], walked=True), about="the side GALLERIES"); n = 7; b = 2 * L / n
    A("gallery arcades", {"type": "wall", "width": 2 * L, "height": 2.7, "thickness": .7, "openings": [{"at": r4(b * (i + .5)), "width": r4(b - .9), "sill": 0, "springing": .3, "head": {"profile": "segmental", "rise": 1.3}, "glass": False} for i in range(n)], "at": [at(d * (gx + .35) + .35, 3.35, 0, Q) for d in (-1, 1)]}); A("gallery columns", {"type": "colonnade", "count": 1, "spacing": 1, "order": "tuscan", "columnR": .3, "height": 3.4, "sides": 14, "at": [at(d * (gx + .35), 0, -L + b * i) for d in (-1, 1) for i in range(1, n)]})
    rail = [q for d in (-1, 1) for q in ([d * (gx + .1), 7.45, -L, d * (gx + .1), 7.45, 4.9], [d * (gx + .1), 7.45, 6.7, d * (gx + .1), 7.45, L])]; post = [[d * (gx + .1), 6.4, z, d * (gx + .1), 7.45, z] for d in (-1, 1) for z in [-L + .1 + .9 * i for i in range(44)] if not 4.9 < z < 6.7]; A("gallery rails", rails(rail + post, .08))
    A("gallery stairs", {"type": "flight", "width": 1.4, "run": .3, "rise": r4(6.5 / 34), "base": 0, "top": 6.5, "landing": 1.6, "railing": False, "at": [at(gx - 1.42, 0, 5.0 - 10.2, -Q), at(-gx + .02, 0, 5.0 - 10.2, -Q)]})
    # the muezzins' platform under the dome's middle
    A("tribune", box(6.6, 6.6, .4, [at(0, 2.2, 0)], walked=True), about="THE MUEZZINS' PLATFORM under the middle of the dome, on twelve marble columns; a little fountain plays beneath, and one column bears the tulip upside down"); A("tribune columns", {"type": "column", "radius": .16, "height": 2.22, "sides": 10, "at": [at(x, 0, z) for x in (-3, -1, 1, 3) for z in (-3, -1, 1, 3) if max(abs(x), abs(z)) == 3]}); A("tribune fountain", {"type": "prism", "plan": {"sides": 8, "radius": .8}, "height": .6, "flatRoof": True, "at": [at(0, 0, 0)]})
    A("tribune rails", rails([[a, 3.5, c, e, 3.5, g] for a, c, e, g in ((-3.2, -3.2, 3.2, -3.2), (3.2, -3.2, 3.2, 3.2), (3.2, 3.2, -3.2, 3.2), (-3.2, 3.2, -3.2, -1.0))] + [[x, 2.55, z, x, 3.5, z] for i in range(9) for x, z in ((-3.2 + .8 * i, -3.2), (-3.2 + .8 * i, 3.2), (3.2, -3.2 + .8 * i))] + [[-3.2, 2.55, z, -3.2, 3.5, z] for z in (-1.0, .4, 1.8)], .07)); A("tribune stair", {"type": "flight", "width": 1.0, "run": .26, "rise": .26, "steep": True, "base": 0, "top": 2.6, "landing": 0, "railing": False, "at": [at(-3.3 - 10 * .26, 0, -1.4, 0)]})
    m.D.first(["tribune columns", "tribune stair"])
    m.court(7, 5, 6.5, gate=14.0); m.minarets("minarets", [(d * (W + T + 1.6), e * (L + T + 1.6)) for d in (-1, 1) for e in (-1, 1)], 70.89, 1.9, 3, 14.0, "FOUR MINARETS alike at the hall's corners, 70.89 m: in two of them three stairs wind round each other and never meet"); m.furnish(L + T + 5.0, 10.6, shell(R, 42 - R), 4.6)
    for nm in list(m.D.parts):                                                       # (the minbar stands before the wall, not in the apse)
        if nm.startswith("minbar"): m.D.parts[nm]["at"] = [[r4(p[0] + 2.6), p[1], r4(p[2] - 7.4), p[3]] for p in m.D.parts[nm]["at"]]
    m.write("THE SELIMIYE, Edirne (Mimar Sinan, 1568-75), for Selim II, which Sinan, past eighty, called his masterpiece. +z the qibla. MEASURED (Wikipedia): hall and court about 60 by 44 m each, the dome 31.28 m across and some 42 m high on eight piers in a rectangle of walls, four minarets of 70.89 m. ESTIMATED: piers, springings, thicknesses, the galleries, the apse. CHANGED: the corner half domes come down on arches to the floor (they spring from the piers), one stair to each gallery. NOT BUILT: the two colleges and the bazaar beside it, the muqarnas.", "1575-today", {"dome": 31.28, "height": 42, "minarets": 70.89}, [{"parts": ["mihrab apse"], "surface": "wall", "side": "in", "below": 5.2, "pattern": "tiles/iznik carnation", "palette": "iznik"}, {"parts": ["apse carpet"], "pattern": "carpets/prayer rows", "palette": "carpet-red"}, {"parts": ["low arches"], "side": "in", "color": "#ece5d6", "accent": "#d9cfba", "pat": "plaster"},
        {"parts": ["tribune", "tribune columns", "tribune rails", "tribune fountain", "tribune stair", "gallery columns", "gallery rails"], "pattern": "stone/marble", "palette": "carrara"}, {"parts": ["drum deck"], "surface": "floor", "pattern": "roofs/sheet metal", "palette": "lead"}])


ALL = {"selimiye": selimiye, "suleymaniye": suleymaniye, "bayezid-mosque": bayezid, "mihrimah-edirnekapi": mihrimah, "nuruosmaniye": nuruosmaniye, "sehzade": sehzade, "fatih-mosque": fatih}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
