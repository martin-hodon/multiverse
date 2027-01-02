"""romanesque.py -- THE ROMANESQUE CATHEDRALS OF THE RHINE AND MOSELLE (2026-12-26): Speyer, Worms, Trier. One builder, `Church`, after
maria_laach.py (its nave is the `basilica` definition, its apse `components/gallery-apse`), told by each cathedral what its ends are:

    C = Church(key, dims); C.nave(); C.crossing(...); C.arms(...); C.choir(...); C.octagon(...); C.square_tower / C.round_tower(...)

The west front faces +z. Dimensions: MEASURED, WELL KNOWN and ESTIMATED are told in each building's _about.
    python3 code/tools/archgen/romanesque.py [speyer-cathedral worms-cathedral trier-cathedral]"""
import math, sys
from kit import at, r4
from meshkit import Mesh
import close
from close import cloister
from monument import Site
from interiors import comp as thing, zone, altar, retable, PAINT, ALTAR, RED, GILT
PI = math.pi; Q = PI / 2; C8 = math.cos(PI / 8)
SEMI = {"profile": "semicircular"}; ROM1 = {"style": "romanesque", "orders": 1}; ROM3 = {"style": "romanesque", "orders": 3}
arch = lambda w, spring, at=0, sill=0, **kw: {"at": r4(at), "width": r4(w), "sill": r4(sill), "springing": r4(spring), "head": SEMI, **kw}
rose = lambda w, y, at=0, **kw: {"at": r4(at), "width": w, "sill": r4(y), "springing": r4(y), "head": SEMI, "foot": SEMI, **kw}      # y: its middle
bays = lambda L, w, gap, sill, spr, **kw: {"pattern": str(max(1, int((L - 1.2 + gap) / (w + gap)))), "pier": .4, "width": w, "gap": gap, "sill": sill, "springing": r4(spr), "head": SEMI, **kw}
comp = lambda use, params, places, **kw: {"type": "component", "use": use, "params": params, "at": places, **kw}


class Church:
    def __init__(self, key, name, **p):
        self.S = Site(key, name); self.add = self.S.D.add; self.__dict__.update(p); s = self
        s.NL = s.BAYS * s.BAY; s.HB = s.NW / 2 + s.PT; s.SQ = 2 * s.HB; s.AWT = s.AW + s.AT; s.BW = s.SQ + 2 * s.AWT
        s.CROWN = s.SPRING + s.OPEN / 2; s.AISLE_TOP = s.CROWN + s.AW / 2 + .6; s.EAVE = s.AISLE_TOP + 1.2; s.ROOF = s.TOP + s.GAL
        s.RIDGE = s.ROOF + (s.HB + .3) * math.tan(math.radians(s.PITCH)); s.LOM = {"arch": s.LA, "bay": s.BAY, "lesene": .6}; s.big = arch(s.NW - .6, s.CLEAR)

    def nave(self, ribs=False, about=None, nm="nave", zc=0, bays=None):
        """the nave; or, given a name, its middle zc and its bays, another such body (a choir with aisles)"""
        s = self; add = s.add; n_, NL = bays or s.BAYS, (bays or s.BAYS) * s.BAY; pre = "" if nm == "nave" else nm + " "; b = s.VB * s.BAY / 2; A = s.NW / 2
        add(nm, comp("basilica", {"bays": n_, "bayLen": s.BAY, "naveW": s.NW, "aisleW": s.AW, "pierT": s.PT, "aisleT": s.AT, "openW": s.OPEN, "spring": s.SPRING, "crown": r4(s.CROWN), "arcadeH": s.ARC,
                                      "clearH": s.CLEAR, "naveTop": s.TOP, "aisleSpring": r4(s.CROWN), "aisleTop": r4(s.AISLE_TOP), "arch": "semicircular", "winW": s.WIN[0], "winSill": s.WIN[1], "clearWinW": s.CWIN[0],
                                      "clearSill": s.CWIN[1], "clearSpring": s.CWIN[2], "lombard": s.__dict__.get("LOMB", 1), "lombardArch": s.LA, **({"aisleAlongArch": "segmental", "aisleAlongRise": r4(s.AW / 2)} if s.BAY > s.AW else {})}, [[0, 0, r4(zc), 0]], build=["arcade", "clerestory", "aisle wall", "aisle vault"]), about)
        sp = lambda a, c: r4((a * a - c * c) / (2 * c * c)) if a > c else 0
        across, along = (SEMI, {"profile": "pointed", "spread": sp(A, b)}) if b < A else (SEMI, {"profile": "segmental", "rise": r4(A)}) if b > A + .05 else (SEMI, SEMI)
        if s.CLEAR + A > s.TOP - .1: raise ValueError("the nave's vault stands over its walls' top")
        add(nm + " vault", {"type": "groin", "width": s.NW, "length": r4(2 * b), "springing": s.CLEAR, "top": s.TOP, "clears": r4(s.CROWN), "across": across, "along": along,
                           "at": [[0, 0, r4(zc - NL / 2 + b), 0]], "repeat": {"count": round(n_ / s.VB), "step": [0, 0, r4(2 * b), 0]}}, "the nave's groin vaults, each over two bays of the arcade" if s.VB == 2 else "the nave's vaults, one to a bay")
        if ribs: add(nm + " ribs", {"type": "ribs", "on": nm + " vault", "width": .5, "depth": .35, "wall": {"width": .7, "depth": .3}}, "the heavy ribs of the nave's vaults")
        else:
            m = Mesh(); n = 20
            for k in range(1, round(n_ / s.VB)):
                z = zc - NL / 2 + 2 * b * k
                m.rings([[(r * math.cos(PI * i / n), s.CLEAR + r * math.sin(PI * i / n), z + e) for r, e in ((A + .02, -.75), (A + .02, .75), (A - .45, .75), (A - .45, -.75))] for i in range(n + 1)])
            add(pre + "transverse arches", m.part(), "the broad arches across the nave between its vaults")
        for i, (sn, rad, ks) in enumerate((("great shafts", s.SH, range(0, n_ + 1, 2)), ("lesser shafts", s.SH * .68, range(1, n_, 2)))):
            at_ = [[r4(q * A), 0, r4(zc - NL / 2 + k * s.BAY), 0] for k in ks for q in (-1, 1) if 0 < k < n_]
            if not at_: continue
            h = s.CLEAR; add(pre + sn, {"type": "column", "radius": r4(rad), "height": h, "sides": 14, "at": at_}, "the shafts up the piers' faces, a strong one under every arch of the vault and a slighter one between" if i == 0 else None)
            c = Mesh(); c.lathe([(rad * 1.02, h - 1.5), (rad * 1.5, h - .5), (rad * 1.6, h - .4), (rad * 1.6, h)], 8); c.lathe([(rad * 1.5, 0), (rad * 1.5, .5), (rad * 1.25, .7), (rad * 1.02, .85)], 14); add(pre + sn + "' capitals", c.part(at=at_))
        add(pre + "aisle roofs", {"type": "roof", "form": "shed", "width": r4(s.AWT), "length": r4(NL), "pitch": s.SHED, "at": [[r4(-(s.BW / 2 + s.HB) / 2), r4(s.EAVE), r4(zc), 0], [r4((s.BW / 2 + s.HB) / 2), r4(s.EAVE), r4(zc), PI]]})
        s.gallery(nm, s.SQ, NL, 0, zc); add(nm + " roof", {"type": "roof", "form": "gable", "width": r4(s.SQ + .6), "length": r4(NL), "pitch": s.PITCH, "at": [[0, r4(s.ROOF), r4(zc), 0]]})

    def gallery(self, nm, w, l, x, z):
        """the DWARF GALLERY under the eaves: an open arcade on the walls' outer edge, the wall behind it"""
        s = self
        if not s.GAL: return
        first = "gallery" not in s.__dict__.setdefault("said", {}); s.said["gallery"] = 1; e = {"type": "enclosure", "height": s.GAL, "at": [at(x, s.TOP, z)]}
        s.add(f"{nm} gallery", {**e, "plan": {"rect": [r4(w), r4(l)]}, "thickness": .42, "glass": False, "openings": [], "faces": {str(i): bays((w, l)[i % 2], .85, .62, .55, s.GAL - .95) for i in range(4)}}, "THE DWARF GALLERY: the open arcade that runs round the whole cathedral under its eaves" if first else None)
        s.add(f"{nm} gallery wall", {**e, "plan": {"rect": [r4(w - 2.4), r4(l - 2.4)]}, "thickness": .5, "openings": []})

    def vault(self, nm, x, z, w, l):
        s = self; a = {"profile": "segmental", "rise": r4(min(w, s.NW) / 2)}; f = lambda d: SEMI if abs(d - s.NW) < .05 else ({"profile": "segmental", "rise": r4(s.NW / 2)} if d > s.NW else {"profile": "pointed", "spread": r4(((s.NW / 2) ** 2 - (d / 2) ** 2) / (2 * (d / 2) ** 2))})
        s.add(nm, {"type": "groin", "width": r4(w), "length": r4(l), "springing": s.CLEAR, "top": s.TOP, "across": f(w), "along": f(l), "at": [at(x, 0, z)]})

    def crossing(self):
        s = self; s.EZ = -s.NL / 2 - s.HB
        s.add("crossing", {"type": "enclosure", "plan": {"rect": [r4(s.SQ), r4(s.SQ)]}, "thickness": s.PT, "height": s.TOP, "openings": [s.big], "interior": True, "at": [at(0, 0, s.EZ)]}, "the crossing: a great arch in each face"); s.vault("crossing vault", 0, s.EZ, s.NW, s.NW)

    def crossing_roof(self, **kw):
        """over the crossing, where no tower stands on it: the nave's gable and the transept's run through each other"""
        s = self
        for k, yaw in ((1, 0), (2, Q)): s.add(f"crossing roof {k}", {"type": "roof", "form": "gable", "width": r4(s.SQ + .6), "length": r4(s.SQ), "pitch": s.PITCH, "at": [at(0, s.ROOF, s.EZ, yaw)], **kw})

    def arms(self, TL, storeys, front, h1):
        """the transept's arms: `storeys` the windows of a plain bay in the tiers over h1, `front` the end walls' foot"""
        s = self; add = s.add; TX = s.HB + TL / 2; a = s.HB + s.AW / 2 - TX; hi = {"openings": storeys, "lombard": s.LOM}
        for q, nm in ((1, "south"), (-1, "north")):
            add(f"{nm} transept", {"type": "enclosure", "plan": {"rect": [r4(TL), r4(s.SQ)]}, "thickness": s.PT, "height": s.TOP, "openings": [], "interior": True, "at": [at(q * TX, 0, s.EZ)], "tiers": [{"h": h1, "openings": []}, hi],
                                   "faces": {("3" if q > 0 else "1"): [s.big], "0": [{"h": h1, "openings": [arch(s.OPEN, s.SPRING, q * a)]}, hi], ("1" if q > 0 else "3"): [{"h": h1, "openings": front[0 if q > 0 else 1]}, hi]}}, "the transept's arms" if q > 0 else None)
            s.vault(f"{nm} transept vault", q * (TX - s.PT / 2), s.EZ, TL - s.PT, s.NW); s.gallery(f"{nm} transept", TL, s.SQ, q * TX, s.EZ)
            add(f"{nm} transept roof", {"type": "roof", "form": "gable", "width": r4(s.SQ + .6), "length": TL, "pitch": s.PITCH, "frieze": {"arch": s.LA, "ends": [1]}, "at": [at(q * TX, s.ROOF, s.EZ, q * Q)]})

    def choir(self, L, spring, gal=3.2, rise=6.0, windows=(), win=(1.6, 5.0, 10.0), about=None, z0=None):
        s = self; z0 = s.EZ - s.HB if z0 is None else z0; z = z0 - L / 2; s.CZ, s.AZ = z, z0 - L; side = [{"h": r4(s.TOP * .5), "openings": []}, {"openings": list(windows), "lombard": s.LOM}]
        s.add("choir", {"type": "enclosure", "plan": {"rect": [r4(s.SQ), r4(L)]}, "thickness": s.PT, "height": s.TOP, "openings": [], "interior": True, "at": [at(0, 0, z)], "faces": {"0": [s.big], "2": [arch(s.NW - .6, spring)], "1": side, "3": side}}, "the choir's bay before the apse")
        s.vault("choir vault", 0, z, s.NW, L - 2 * s.PT); s.gallery("choir", s.SQ, L, 0, z)
        s.add("choir roof", {"type": "roof", "form": "gable", "width": r4(s.SQ + .6), "length": L, "pitch": s.PITCH, "frieze": {"arch": s.LA, "ends": [0]}, "at": [at(0, s.ROOF, z)]})
        s.add("apse", comp("components/gallery-apse", {"R": r4(s.HB), "T": s.PT, "spring": spring, "galH": gal, "roofRise": rise, "winW": win[0], "winSill": win[1], "winSpring": win[2]}, [at(0, 0, s.AZ, PI)], build=["walls", "conch", "gallery", "gallery wall"]), about or "the apse: round-arched windows, the conch, the dwarf gallery under the eaves and the half cone")
        cr, rp = s.NW / 2 + .9, s.HB - .45 - .7; top = spring + math.sqrt(max(0, cr * cr - rp * rp)) + .1 + gal   # (gallery-apse's own sums; its roof has a flat underside, which a conch this tall would stand through)
        for r in (*(q for q in (0, 2, 4, 6) if q < cr - .1), cr - .1):
            if spring + math.sqrt(cr * cr - r * r) > top + rise * (1 - r / (s.HB + .3)) - .1: raise ValueError(f"the conch stands through the apse's roof at {r}")
        s.add("apse roof", {"type": "dome", "sweep": .5, "sides": 16, "radius": r4(s.HB + .3), "thickness": 0, "cap": False, "head": {"profile": "trigonal", "rise": rise}, "at": [at(0, top, s.AZ, PI)], "standsOn": ["apse"]})

    def octagon(self, nm, z, r_in, h, gal, roof, about=None, cross=True, depth=None):
        """a tower of eight sides over a vaulted square, rising out of the roofs that cross round it: `h` its height over their ridge up to its dwarf gallery"""
        s = self; add = s.add; SL = .4; R = r4(r_in / C8); H = r4(s.RIDGE - s.TOP - SL); L = r4(depth or s.SQ)
        if cross:
            for k, yaw in ((1, 0), (2, Q)): add(f"{nm} roof over the square {k}", {"type": "roof", "form": "gable", "width": r4(s.SQ + .6), "length": r4(s.SQ), "pitch": s.PITCH, "at": [at(0, s.ROOF, z, yaw)]})
            if s.GAL: s.gallery(nm, s.SQ, s.SQ, 0, z)
        add(f"{nm} floor", {"type": "box", "width": r4(s.SQ), "length": L, "height": SL, "at": [at(0, s.TOP, z)], "flatRoof": True}); y = s.TOP + SL; k = min(1.0, (2 * R * math.sin(PI / 8) - .05) / 4.6)   # (a small tower: its windows fitted to its sides)
        add(f"{nm} tower", {"type": "enclosure", "plan": {"sides": 8, "radius": R}, "thickness": 1.1, "height": r4(H + h), "glass": False, "at": [at(0, y, z)], "standsOn": [f"{nm} floor"],
                            "tiers": [{"h": H, "openings": []}, {"openings": {"pattern": "2", "width": r4(1.3 * k), "gap": r4(1.1 * k), "pier": r4(.9 * k), "sill": r4(h - 4.6), "springing": r4(h - 2.0), "head": SEMI, "surround": ROM1}, "lombard": {**s.LOM, "arch": .6}}]}, about); y += H + h
        add(f"{nm} dwarf gallery", {"type": "enclosure", "plan": {"sides": 8, "radius": R}, "thickness": .42, "height": gal, "glass": False, "openings": bays(2 * R * math.sin(PI / 8), .8, .55, .5, gal - .9), "at": [at(0, y, z)], "standsOn": [f"{nm} tower"]})
        add(f"{nm} dwarf gallery wall", {"type": "enclosure", "plan": {"sides": 8, "radius": r4(R - 1.15)}, "thickness": .5, "height": gal, "openings": [], "at": [at(0, y, z)], "standsOn": [f"{nm} tower"]}); y += gal
        add(f"{nm} roof", {"type": "dome", "sides": 8, "radius": r4(R + .35), "thickness": 0, "head": roof, "at": [at(0, y, z)], "standsOn": [f"{nm} dwarf gallery"]})
        add(f"{nm} finial", {"type": "column", "radius": .12, "height": 2.4, "sides": 6, "at": [at(0, 0, z)], "atop": f"{nm} roof", "standsOn": [f"{nm} roof"]})

    def square_tower(self, nm, places, w, y, top, n, pitch=60, blind=2, about=None, on=None, helm=True, door=None):
        """(`door`: an opening in its foot's -z side, the way into its lowest room; the foot is then a part of its own)"""
        s = self; H = top - y - (w * math.tan(math.radians(pitch)) if helm else 0); h = H / n; T = []
        for i in range(n):
            wd = r4(w * .125); o = [] if i < blind else {"pattern": "2" if i < n - 2 else "3", "width": wd, "gap": .5, "pier": .7, "sill": r4(h * .3), "springing": r4(h * .8 - wd / 2 - .3), "head": SEMI, "surround": ROM1}
            T.append({**({"h": r4(h)} if i < n - 1 else {}), "openings": o, "lombard": {**s.LOM, "arch": .55, "bay": w * 2}})
        kw = {"standsOn": on} if on else {}
        if door:
            s.add(f"{nm}' feet", {"type": "enclosure", "plan": {"rect": [r4(w), r4(w)]}, "thickness": 1.2, "height": r4(h), "openings": [], "faces": {"2": [door]}, "lombard": T[0]["lombard"], "at": [at(x, y, z) for x, z in places], **kw}); T.pop(0); y += h; H -= h; kw = {"standsOn": [f"{nm}' feet"]}
        s.add(nm, {"type": "enclosure", "plan": {"rect": [r4(w), r4(w)]}, "thickness": 1.2, "height": r4(H), "glass": False, "tiers": T, "at": [at(x, y, z) for x, z in places], **kw}, about)
        if helm:
            s.add(f"{nm} helms", {"type": "helm", "sides": 4, "width": r4(w), "pitch": pitch, "frieze": {"arch": .5}, "at": [at(x, y + H, z) for x, z in places], "standsOn": [nm]}, "their RHENISH HELMS: a gable on every side, a rhombus over every corner")
            s.add(f"{nm} finials", {"type": "column", "radius": .1, "height": 2.0, "sides": 6, "at": [at(x, 0, z) for x, z in places], "atop": f"{nm} helms", "standsOn": [f"{nm} helms"]})
        return y + H

    def spired(self, nm, places, w, y, top, n, rise, blind=2, about=None, on=None, sides=4, door=None):
        """a square tower with a slender spire `rise` high instead of a helm, spirelets at its corners"""
        s = self; y1 = s.square_tower(nm, places, w, y, top - rise, n, blind=blind, about=about, on=on, helm=False, door=door); m = Mesh(); R = w / 2 / math.cos(PI / sides) * .97
        m.box(0, 0, w + .5, w + .5, y1, y1 + .4); m.lathe([(R, y1 + .4), (R * .78, y1 + rise * .16), (.05, y1 + rise), (.0, y1 + rise + .02)], sides)
        if sides != 4: [m.lathe([(w * .13, y1 + .4), (w * .13, y1 + 1.8), (.0, y1 + 1.8 + rise * .2)], 6, p * w * .38, q * w * .38) for p in (-1, 1) for q in (-1, 1)]
        s.add(f"{nm} spires", m.part(at=[at(x, 0, z) for x, z in places], standsOn=[nm])); return y1

    def polygon(self, nm, z, yaw, H, win, about=None, rise=None, spr=None):
        """a choir's end of five sides, a tall window in each: win (width, sill, springing); its wall H high, its roof
        (going on from the ridge of the choir's; with a `rise` of its own: a lower one against a gable)"""
        rise = rise or (self.HB + .3) * math.tan(math.radians(self.PITCH))
        s = self; ro, ri = r4(s.HB / math.cos(PI / 10)), r4(s.NW / 2); ring = {"type": "ring", "count": 10, "at": [8, 9, 0, 1, 2], "rOuter": ro, "rInner": ri, "place": [at(0, 0, z, yaw)]}
        s.add(nm, {**ring, "height": r4(H - .5), "opening": {"width": win[0], "sill": win[1], "springing": win[2], "head": {"profile": "pointed", "spread": .8} if spr else SEMI, "surround": ROM1}, "lombard": {"arch": .5, "lesene": .3, "bay": 9}}, about)
        s.add(f"{nm} ceiling", {**ring, "rInner": .02, "y": r4(H - .5), "height": .5, "solid": True, "standsOn": [nm]}); s.S.D.parts[f"{nm} interior"] = {"type": "interior", "plan": {"sides": 20, "radius": r4((ro + ri) / 2)}, "arc": [-90, 90], "height": r4(H - .5), "at": [at(0, 0, z, yaw)]}
        P = [((ro + .35) * math.sin(PI / 5 * (i - 2.5)), (ro + .35) * math.cos(PI / 5 * (i - 2.5))) for i in range(6)]; e = s.HB + .3; P = [(-e, -.6), *P, (e, -.6)]
        M = Mesh().rings([[(x, 0, w) for x, w in P], [(x * 1e-7, rise, w * 1e-7 - .6) for x, w in P]])   # (closed; its flat back stands inside the choir's roof, in that roof's own section, its top on the ridge)
        s.add(f"{nm} roof", M.part(kind="roof", at=[at(0, H, z, yaw)], standsOn=[f"{nm} ceiling"]))

    def round_tower(self, nm, places, R, storeys, cone, y=0, wall=.9, n=12, about=None, on=None):
        """a round tower: storeys [(height, opening width or 0)], a ring moulding on each, a cone"""
        s = self; M = Mesh()
        for i, (h, w) in enumerate(storeys):
            d = {"type": "ring", "count": n, "rOuter": R, "rInner": r4(R - wall), "height": r4(h), "y": r4(y), "place": [at(x, 0, z) for x, z in places], "glass": False, **({"standsOn": on} if on else {})}
            d.update({"opening": {"width": w, "sill": r4(h * .28), "springing": r4(h * .78 - w / 2), "head": SEMI}} if w else {"solid": True}); s.add(f"{nm} {i + 1}", d, about if i == 0 else None); y += h; on = [f"{nm} {i + 1}"]
            M.lathe([(R - .1, y - .5), (R + .04, y - .45), (R + .2, y - .2), (R + .2, y), (R - .1, y)], 24)
        s.add(f"{nm} cornices", M.part(at=[at(x, 0, z) for x, z in places])); s.add(f"{nm} caps", {"type": "dome", "sides": 16, "radius": r4(R + .35), "thickness": 0, "head": {"profile": "trigonal", "rise": cone}, "at": [at(x, y, z) for x, z in places], "standsOn": on})
        s.add(f"{nm} finials", {"type": "column", "radius": .1, "height": 1.8, "sides": 6, "at": [at(x, 0, z) for x, z in places], "atop": f"{nm} caps", "standsOn": [f"{nm} caps"]}); return y

    def inside(self, steps=6, pews=True, crown=0, z_pews=None, stalls=True):
        """the sanctuary raised on steps, the high altar with its cross and candles, stalls, benches, lamps, the hanging crown"""
        s = self; add = s.add; m = Mesh(); z1 = s.EZ + s.HB - s.PT - .6; z0 = s.AZ - .2; w = s.NW - .7
        for k in range(steps): add("sanctuary" if k == 0 else f"sanctuary step {k + 1}", {"type": "box", "width": r4(w), "length": r4(z1 - k * .42 - z0), "height": .16, "walked": True, "at": [at(0, k * .16, (z1 - k * .42 + z0) / 2)]}, "the sanctuary, raised on its steps" if k == 0 else None)
        Y = steps * .16; Z = s.AZ + 1.6; m.box(0, Z, 3.0, 1.3, Y, Y + 1.0); m.box(0, Z, 3.3, 1.55, Y + 1.0, Y + 1.14); add("high altar", m.part(), "the high altar")
        g, c = Mesh(), Mesh()
        for x in (-1.2, -.85, .85, 1.2): g.lathe([(.12, Y + 1.14), (.03, Y + 1.25), (.03, Y + 1.7), (.09, Y + 1.75), (.0, Y + 1.76)], 8, x, Z); c.lathe([(.035, Y + 1.76), (.035, Y + 2.2), (.0, Y + 2.24)], 6, x, Z)
        g.box(0, Z, .5, .3, Y + 1.14, Y + 1.24); g.box(0, Z, .1, .06, Y + 1.24, Y + 3.0); g.box(0, Z, .95, .06, Y + 2.3, Y + 2.42)
        if crown:
            y, r, zc = s.CROWN + 2.0, crown, s.EZ; prof = [(r, y - .35), (r + .06, y - .35), (r + .06, y + .35), (r, y + .35)]
            g.rings([[(a * math.cos(2 * PI * i / 40), b, zc + a * math.sin(2 * PI * i / 40)) for a, b in prof] for i in range(40)], caps=False, loop=True); h = s.TOP - s.NW * .02 - .35
            for i in range(12):
                t = PI / 6 * i; x, z = (r + .03) * math.cos(t), zc + (r + .03) * math.sin(t); g.box(x, z, .5, .5, y - .5, y + .8); g.lathe([(.36, y + .8), (.0, y + 1.5)], 4, x, z)
                if i % 3 == 0: g.rings([[(x * q + .03 * e, yy, zc + (z - zc) * q + .03 * f) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, yy in ((1, y + .3), (.02, y + r * 1.3))])
                for j in range(3): u = t + PI / 24 * (j + 1); c.lathe([(.05, y + .35), (.05, y + .75), (.0, y + .8)], 6, r * math.cos(u), zc + r * math.sin(u))
            g.box(0, zc, .07, .07, y + r * 1.3 - .1, h)
        add("altar gilt", g.part(), "candlesticks and cross" + (", and the great hanging crown of the crossing" if crown else "")); add("candles", c.part())
        if stalls: add("choir stalls", thing("choir-stall", [[r4(q * (s.NW / 2 - 1.3)), r4(Y), r4(s.EZ + 1.6 - .72 * k), r4(-q * Q)] for q in (-1, 1) for k in range(8)]))
        if pews: L = s.NL * .72; zp = z_pews if z_pews is not None else -s.NL / 2 + 3 + L / 2; add("seating", zone("seating", r4(s.NW - 2 * s.SH - 1.2), r4(L), [0, 0, r4(zp), r4(Q)]))


def finish(stone, inside, vaults, roof, first=(), palette_glass="chartres", dark=None, floor=("floors/flagstones", "sandstone-grey"), trim=None, stalls=True):
    g = lambda **k: {"parts": ["kind:glass"], "map": "opening", "palette": palette_glass, **k}; tall = ["grisaille lattice", "saint peter", "grisaille strap", "saint bishop", "medallion stack", "saint king"]
    return [*first, {"parts": ["altar gilt"], **GILT}, {"parts": ["candles"], "color": "#eee4c9", "accent": "#dccfae"}, {"parts": ["high altar"], "pattern": "stone/marble", "palette": ["#b9a58c", "#a08a70", "#cfbea6", "#7d6a54"]},
            *([{"parts": ["choir stall oak", "choir stall desk"], "color": "#5b3d25", "accent": "#3b2616", "pat": "wood"}] if stalls else []),
            g(opening="round", pattern="glass/rose chartres"), g(opening="head", pattern="glass/tracery white", palette="grisaille"), *[g(opening="tall", nth=[6, i], turn=90, pattern=f"glass/{p}") for i, p in enumerate(tall)],
            *[g(opening="short", nth=[2, i], pattern=f"glass/{p}") for i, p in enumerate(("medallion majesty", "medallion annunciation"))], {"parts": ["kind:glass"], "pattern": "painted/stained glass", "palette": "stained"},
            {"parts": ["kind:roof", "kind:dome"], "surface": "roof", "pattern": roof[0], "palette": roof[1]}, {"parts": ["kind:vault", "kind:groin"], "pattern": "stone/plaster", "palette": vaults},
            {"surface": "floor", "side": "in", "pattern": floor[0], "palette": floor[1]}, {"surface": "floor", "pattern": "floors/flagstones", "palette": "granite"}, {"parts": ["kind:moulding"], "pattern": "stone/ashlar fine", "palette": trim or stone},
            {"side": "in", "pattern": "stone/ashlar", "palette": inside}, {"pattern": "stone/ashlar", "palette": stone}]


BASE = lambda m, h=.5, n=3: dict(base={"height": h, "steps": n, "stepOut": .5, "margin": m}, railing={"type": "stone"})


# ================================================================ SPEYER
def speyer():
    s = Church("speyer-cathedral", "Speyer Cathedral", BAYS=12, BAY=5.9, VB=2, NW=14.0, PT=2.2, AW=7.9, AT=1.7, OPEN=3.5, SPRING=8.2, ARC=18.4, CLEAR=26.0, TOP=33.2, GAL=3.0, PITCH=32, SHED=16, LA=.85, SH=.62, WIN=(2.0, 4.6), CWIN=(2.1, 2.3, 5.0))
    s.nave(about="the nave of 1030-61, the greatest of its time: twelve arches a side on piers with tall shafts, the clerestory over a broad field of wall, groin-vaulted aisles")
    s.crossing(); hi = {"pattern": "2", "width": 2.2, "gap": 3.0, "pier": 2.0, "sill": 4.0, "springing": 10.0, "head": SEMI, "surround": ROM1}
    s.arms(18.3, hi, [[arch(2.2, 9.5, -4.0, 4.5, surround=ROM1), arch(2.2, 9.5, 4.0, 4.5, surround=ROM1)]] * 2, 16.0)
    s.choir(10.4, 17.5, gal=3.4, rise=6.5, win=(1.8, 6.5, 12.0), about="the APSE of about 1090: tall blind arches with windows, the dwarf gallery under the eaves, the half cone")
    s.octagon("crossing", s.EZ, 7.6, 7.2, 3.2, {"profile": "semicircular"}, "the octagon over the crossing with its own dwarf gallery and a domed roof")
    w = 8.4; s.square_tower("east towers", [(q * (s.HB + w / 2), s.EZ - s.HB - w / 2) for q in (-1, 1)], w, 0, 71.2, 8, 58, 3, "the two EAST TOWERS in the angles of transept and choir, 71.2 m")
    # the westwork (Heinrich Huebsch, 1854-58): a block as wide as the church, a gable with the rose, the octagon and two towers behind it
    D = 15.0; WZ = s.NL / 2 + D / 2; HW = 21.0; a = s.HB + s.AWT / 2
    s.add("westwork", {"type": "enclosure", "plan": {"rect": [r4(s.SQ), D]}, "thickness": s.PT, "height": s.TOP, "openings": [], "interior": True, "at": [at(0, 0, WZ)],
                       "faces": {"0": [{"h": 17.0, "openings": [arch(5.2, 7.4, surround=ROM3)]}, {"openings": [rose(7.4, 7.2)], "lombard": s.LOM}], "2": [{"h": 17.0, "openings": [arch(4.6, 7.4, surround=ROM3)]}, {"openings": []}],
                                 "1": [{"h": HW, "openings": [arch(3.0, 5.0)]}, {"openings": []}], "3": [{"h": HW, "openings": [arch(3.0, 5.0)]}, {"openings": []}]}}, "the WESTWORK of 1854-58 in bands of yellow and red stone: the great portal, the rose over it, the hall of the emperors inside")
    s.vault("westwork vault", 0, WZ, s.NW, D - 2 * s.PT); s.gallery("westwork", s.SQ, D, 0, WZ)
    s.add("westwork roof", {"type": "roof", "form": "gable", "width": r4(s.SQ + .6), "length": D, "pitch": s.PITCH, "frieze": {"arch": .85, "ends": [1]}, "at": [at(0, s.ROOF, WZ)]})
    side = {"0": [{"h": 11.5, "openings": [arch(3.4, 5.2, surround=ROM3)]}, {"openings": {"pattern": "2", "width": 1.4, "gap": 1.0, "pier": 1.0, "sill": 2.0, "springing": 5.4, "head": SEMI, "surround": ROM1}, "lombard": s.LOM}]}
    for q, nm in ((1, "south"), (-1, "north")):
        s.add(f"{nm} hall", {"type": "enclosure", "plan": {"rect": [r4(s.AWT), D]}, "thickness": 1.4, "height": HW, "interior": True, "at": [at(q * a, 0, WZ)], "tiers": [{"h": 11.5, "openings": [arch(1.6, 7.0, 0, 4.0)]}, {"openings": [arch(1.4, 5.0, 0, 2.0)], "lombard": s.LOM}],
                             "faces": {**side, "2": [{"h": 11.5, "openings": [arch(3.0, 5.0)]}, {"openings": []}], ("3" if q > 0 else "1"): [{"h": 11.5, "openings": [arch(3.0, 5.0)]}, {"openings": []}]}}, "the halls beside it, a portal in each" if q > 0 else None)
    s.add("halls' tops", {"type": "box", "width": r4(s.AWT), "length": D, "height": .5, "flatRoof": True, "at": [at(q * a, HW, WZ) for q in (-1, 1)]}); tz = s.NL / 2 + 4.6
    s.square_tower("west towers", [(q * a, tz) for q in (-1, 1)], 8.2, HW + .5, 65.6, 5, 56, 1, "the two WEST TOWERS, 65.6 m", on=["halls' tops"])
    s.add("halls' roofs", {"type": "roof", "form": "shed", "width": r4(s.AWT + .3), "length": 6.0, "pitch": 14, "at": [at(-a, HW + .5, s.NL / 2 + D - 2.9, 0), at(a, HW + .5, s.NL / 2 + D - 2.9, PI)], "standsOn": ["halls' tops"]})
    s.octagon("west", s.NL / 2 + 6.9, 6.3, 5.4, 3.0, {"profile": "trigonal", "rise": 7.0}, "the western octagon between the towers, behind the gable", cross=False, depth=13.8)
    f, g = Mesh(), Mesh(); f.box(0, 0, 3.45, .12, 0, 4.2); [g.box(x, .02, w, .2, y0, y1) for x, w, y0, y1 in ((-1.8, .16, -.16, 4.36), (1.8, .16, -.16, 4.36), (0, 3.45, -.16, 0), (0, 3.45, 4.2, 4.36))]
    P = [at(q * (s.NW / 2 - .05), 12.7, -s.NL / 2 + (k + .5) * s.BAY, -q * Q) for q in (-1, 1) for k in range(s.BAYS)]; s.add("paintings' frames", g.part(at=P), "the PAINTINGS between arcade and clerestory (Johann Schraudolph, 1846-53): twenty-four scenes, types here")
    for k in range(3): s.add(f"paintings {k + 1}", f.part(at=P[k::3]))
    s.inside(crown=3.0, steps=7); b = Mesh(); z = s.NL / 2 + D + 17
    b.lathe([(1.5, .0), (1.5, .25), (.8, .4), (.55, .7), (.6, 1.0), (1.2, 1.35), (1.75, 1.75), (1.95, 2.15), (2.0, 2.2), (1.85, 2.2), (1.5, 1.75), (.9, 1.5), (.0, 1.42)], 24, 0, z); s.add("Domnapf", b.part(), "the DOMNAPF (1490), the great stone bowl before the west front, filled with wine when a new bishop came")
    red, yel = ["#b98a74", "#c79c84", "#a87762", "#d5b196"], ["#c9a982", "#b78068", "#d6bb95", "#a86f5a"]
    s.S.write("SPEYER CATHEDRAL (St Mary and St Stephen, begun by Conrad II in 1030, vaulted by Henry IV about 1080-1106), the largest Romanesque church standing, burial place of eight emperors and kings; World Heritage. MEASURED (Wikipedia): 134 m long, 37.62 m across the nave and aisles, the nave 14 m wide and 33 m high to its vaults' crowns, the east towers 71.2 m, the west towers 65.6 m. WELL KNOWN: twelve arches a side with shafts alternately strong and slight, groin vaults over double bays, the dwarf gallery round the whole building, two octagons and four towers, the westwork of 1854-58 in striped stone, Schraudolph's paintings (1846-53) between arcade and clerestory. ESTIMATED: the bays (5.9 m), the storeys, the windows. NOT BUILT: the crypt with its forty-two vaults and the imperial tombs, the open dome over the crossing (a vault closes it here), the chapels of St Afra and St Emmeram, the statues of the portal.",
              finish(red, ["#d3bfa6", "#c6b096", "#dfcfb9", "#b39c82"], ["#e8dfcd", "#dcd2be", "#f0e9da", "#cfc4ae"], ("roofs/sheet metal", "copper"), floor=("floors/flagstones", ["#b98f7c", "#a87e6b", "#c7a08d", "#8f6857"]),
                     first=[{"parts": ["Domnapf"], "pattern": "stone/granite", "palette": ["#a9897a", "#977767", "#b99a8b", "#7d6052"]}, {"parts": ["great shafts", "lesser shafts", "transverse arches"], "pattern": "stone/banded ashlar", "palette": ["#c9a78c", "#b4836c", "#d8bda4", "#a3745e"]},
                            {"parts": ["paintings' frames"], **GILT}, *[{"parts": [f"paintings {k + 1}"], "pattern": "panels/retable saint" + ("" if k == 0 else f" {k + 1}"), "align": "part", "scale": 3, "whole": True} for k in range(3)],
                            *[{"parts": [p], "side": "out", "pattern": "stone/striped courses", "palette": yel, "_about": "the westwork's bands"} for p in ("westwork", "south hall", "north hall", "westwork gallery")]]),
              {"color": red[0], "accent": red[2], "pat": "ashlar"}, "Speyer Cathedral (code/tools/archgen/romanesque.py)", **BASE(5))


# ================================================================ WORMS
def worms():
    s = Church("worms-cathedral", "Worms Cathedral", BAYS=10, BAY=5.4, VB=2, NW=10.8, PT=1.8, AW=6.0, AT=1.3, OPEN=3.2, SPRING=6.4, ARC=14.0, CLEAR=20.6, TOP=26.4, GAL=0, PITCH=45, SHED=17, LA=.75, SH=.5, WIN=(1.8, 3.8), CWIN=(1.8, 2.2, 5.2))
    s.nave(ribs=True, about="the nave (about 1110-81): ten arches a side on piers, the wall between arcade and clerestory cut with blind arches, groin-vaulted aisles")
    s.crossing(); hi = {"pattern": "2", "width": 1.6, "gap": 2.6, "pier": 1.6, "sill": 3.0, "springing": 7.6, "head": SEMI, "surround": ROM1}
    s.arms(10.9, hi, [[arch(2.6, 4.4, surround=ROM3)], [arch(1.8, 8.0, 0, 4.0, surround=ROM1)]], 12.6)
    s.choir(9.0, 13.5, gal=3.0, rise=5.0, win=(1.6, 5.0, 9.6), windows=[arch(1.8, 8.0, 0, 3.0, surround=ROM1)], about="the EAST CHOIR's apse (about 1130) with its dwarf gallery")
    s.octagon("crossing", s.EZ, 5.7, 7.4, 3.0, {"profile": "trigonal", "rise": 7.2}, "the octagon over the crossing with its dwarf gallery")
    R = 3.6; s.round_tower("east stair towers", [(q * (s.HB + R - .5), s.AZ - 1.2) for q in (-1, 1)], R, [(9.5, 0), (9.0, 0), (9.0, 0), (8.0, .8), (8.0, 1.0), (7.0, 1.0)], 8.0, about="the two round EAST TOWERS either side of the apse")
    # the west choir (dedicated 1181): a bay under the western octagon, a choir of five sides with its rose windows, two round towers
    WZ = s.NL / 2 + s.HB; w8 = arch(1.6, 7.4, 0, 3.2, surround=ROM1); up = {"openings": [], "lombard": s.LOM}; e = {"h": 12.6}
    s.add("west bay", {"type": "enclosure", "plan": {"rect": [r4(s.SQ), r4(s.SQ)]}, "thickness": s.PT, "height": s.TOP, "openings": [], "interior": True, "at": [at(0, 0, WZ)], "faces": {"2": [s.big], "0": [arch(s.NW - .6, 14.0)], "1": [{**e, "openings": []}, up], "3": [{**e, "openings": []}, up]}}, "the west choir's bay under the western octagon")
    s.vault("west vault", 0, WZ, s.NW, s.NW); s.octagon("west", WZ, 5.7, 6.4, 3.0, {"profile": "trigonal", "rise": 7.2}, "the octagon over the west choir")
    RO = r4(s.HB / math.cos(PI / 10)); ri = r4(s.NW / 2); Z = WZ + s.HB; ring = {"type": "ring", "count": 10, "at": [8, 9, 0, 1, 2], "rOuter": RO, "rInner": ri, "place": [at(0, 0, Z)]}
    s.add("west choir foot", {**ring, "height": 8.6, "opening": {"width": 1.4, "sill": 3.0, "springing": 6.2, "head": SEMI, "surround": ROM1}, "lombard": {"arch": .5, "lesene": .3, "bay": 9}}, "the WEST CHOIR of five sides: blind arches and windows at its foot")
    s.add("west choir roses", {**ring, "y": 8.6, "height": 8.4, "opening": {"width": 3.0, "sill": 4.2, "springing": 4.2, "head": SEMI, "foot": SEMI, "surround": ROM1}, "standsOn": ["west choir foot"]}, "...over them its ROSE WINDOWS")
    s.add("west choir gallery", {**ring, "count": 30, "at": [23, 24, 25, 26, 27, 28, 29, 0, 1, 2, 3, 4, 5, 6, 7], "y": 17.0, "height": 3.0, "rInner": r4(RO - .5), "glass": False, "outside": True, "opening": {"width": .85, "sill": .5, "springing": 2.0, "head": SEMI}, "standsOn": ["west choir roses"]}, "...and the dwarf gallery")
    s.add("west choir gallery wall", {**ring, "y": 17.0, "height": 3.0, "rOuter": r4(ri + .5), "solid": True, "standsOn": ["west choir roses"]})
    s.add("west choir ceiling", {"type": "ring", "count": 10, "at": [8, 9, 0, 1, 2], "rOuter": r4(ri + .5), "rInner": .02, "y": 19.6, "height": .4, "solid": True, "place": [at(0, 0, Z)]}); s.S.D.parts["west choir interior"] = {"type": "interior", "plan": {"sides": 20, "radius": r4((RO + ri) / 2)}, "arc": [-90, 90], "height": 19.6, "at": [at(0, 0, Z)]}
    s.add("west choir roof", {"type": "dome", "sweep": .5, "sides": 10, "radius": r4(RO + .35), "thickness": 0, "head": {"profile": "trigonal", "rise": 6.0}, "at": [at(0, 20.0, Z)], "standsOn": ["west choir gallery"]})
    s.round_tower("west stair towers", [(q * (s.HB + R - .3), WZ + s.HB - 2.6) for q in (-1, 1)], R, [(9.5, 0), (9.0, 0), (9.0, 0), (7.0, .8), (7.0, 1.0), (7.0, 1.0)], 8.4, about="the two round WEST TOWERS")
    s.add("aisles' west ends", {"type": "wall", "width": r4(s.AWT), "height": r4(s.EAVE), "thickness": s.AT, "openings": [arch(1.6, 6.2, s.AWT / 2, 3.8, surround=ROM1)], "lombard": {**s.LOM, "lesenes": False}, "at": [at(q * (s.HB + s.AWT / 2), 0, s.NL / 2 + s.AT) for q in (-1, 1)]})
    s.inside(crown=2.2, steps=7); altar(lambda n, d: s.add(n, d), "west altar", at(0, 0, Z + ri * .72, PI), 5.0, 8.0)
    red, ins = ["#b5806a", "#a5705b", "#c39280", "#8f5d4a"], ["#cda48e", "#bf947d", "#dab6a2", "#a87e69"]
    s.S.write("WORMS CATHEDRAL (St Peter, about 1110-81), the smallest and most of a piece of the three imperial cathedrals of the Rhine, in red sandstone. WELL KNOWN: two choirs, two octagons, four round stair towers, a dwarf gallery on every one of its high parts, rose windows in the west choir's five sides, ribbed vaults over the nave and groins over the aisles, Balthasar Neumann's high altar (1742), the quarrel of Kriemhild and Brunhild before its doors. MEASURED (from the plan's proportions, to about a metre): 110 m long, the nave 27 m high, the transept 36 m. ESTIMATED: the bays (5.4 m), the storeys, the towers' 58 m. NOT BUILT: the Gothic chapels and south portal, the crypt, Neumann's altar (a plain one stands in the east, a baroque type in the west), the blind arches of the nave's walls.",
              finish(red, ins, ["#e3cfbf", "#d6c0ae", "#ecdccf", "#c3aa97"], ("roofs/slate", "slate"), floor=("floors/flagstones", ["#b48d7b", "#a47d6b", "#c39e8c", "#8d6857"]), first=[*ALTAR("west altar", RED), {"parts": ["nave ribs"], "pattern": "stone/ashlar fine", "palette": red}]),
              {"color": red[0], "accent": red[1], "pat": "ashlar"}, "Worms Cathedral (code/tools/archgen/romanesque.py)", **BASE(5))


# ================================================================ TRIER
def trier():
    s = Church("trier-cathedral", "Trier Cathedral", BAYS=5, BAY=11.6, VB=1, NW=12.6, PT=2.6, AW=9.4, AT=2.2, OPEN=8.4, SPRING=7.4, ARC=19.4, CLEAR=21.4, TOP=28.2, GAL=0, PITCH=42, SHED=14, LA=.9, SH=.6, WIN=(2.4, 5.6), CWIN=(2.4, 1.6, 4.4))
    s.nave(ribs=True, about="the nave: the square Roman hall of about 340 in its three eastern bays, carried west by Archbishop Poppo after 1037, vaulted about 1200")
    z0 = -s.NL / 2; L = 12.0; s.EZ = z0 + s.HB
    cloister(s.add, s.BW / 2 + 1.2 + 15, -6.0, 30.0, 44.0, walk=4.2, h=4.8, bay=4.4, door=[(3, 0)], tracery=3, about="THE CLOISTER (1245-70), between the cathedral and the Church of Our Lady")
    # the east choir (1196) with its two towers, and behind it the round chapel of the Holy Robe
    s.choir(L, 14.0, gal=3.0, rise=5.4, win=(1.8, 5.0, 9.6), windows=[arch(2.0, 8.4, 0, 3.0, surround=ROM1)], z0=z0, about="the EAST CHOIR's apse (1196) with its dwarf gallery")
    s.add("aisles' east ends", {"type": "wall", "width": r4(s.AWT), "height": r4(s.EAVE), "thickness": s.AT, "openings": [arch(2.2, 9.0, s.AWT / 2, 5.0, surround=ROM1)], "lombard": {**s.LOM, "lesenes": False}, "at": [at(q * (s.HB + s.AWT / 2), 0, z0 - s.AT, PI) for q in (-1, 1)]})
    s.square_tower("east towers", [(q * (s.HB + 3.3), s.AZ + 3.3) for q in (-1, 1)], 6.6, 0, 58.0, 6, 62, 3, "the two slender towers beside the east choir")
    # the westwork (Poppo and Eberhard, 1037-66): the apse between two arched bays with a gallery each, two square towers over them, two round stair towers at the corners
    D = 10.4; WZ = s.NL / 2 + D / 2; HW = 24.0; a = s.HB + s.AWT / 2; ap = 13.0
    s.add("westwork", {"type": "enclosure", "plan": {"rect": [r4(s.SQ), D]}, "thickness": s.PT, "height": s.TOP, "openings": [], "interior": True, "at": [at(0, 0, WZ)], "faces": {"2": [s.big], "0": [{"h": 21.4, "openings": [arch(s.NW - .6, ap)]}, {"openings": [], "lombard": s.LOM}], "1": [{"h": HW, "openings": []}, {"openings": []}], "3": [{"h": HW, "openings": []}, {"openings": []}]}}, "the WESTWORK of 1037-66: the west choir between two towers")
    s.vault("westwork vault", 0, WZ, s.NW, D - 2 * s.PT); s.add("westwork roof", {"type": "roof", "form": "gable", "width": r4(s.SQ + .6), "length": D, "pitch": s.PITCH, "frieze": {"arch": .9, "ends": [1]}, "at": [at(0, s.ROOF, WZ)]})
    Z = s.NL / 2 + D; ring = {"type": "ring", "count": 16, "turn": .5, "at": [0, 1, 2, 3, 12, 13, 14, 15], "rOuter": r4(s.HB), "rInner": r4(s.NW / 2), "place": [at(0, 0, Z)]}
    s.add("west apse", {**ring, "height": 11.0, "opening": {"width": 1.5, "sill": 4.4, "springing": 8.0, "head": SEMI, "surround": ROM1}, "lombard": {"arch": .5, "lesene": .3, "bay": 9}}, "the round WEST APSE")
    s.add("west apse, upper", {**ring, "y": 11.0, "height": 10.6, "opening": {"width": 1.3, "sill": 3.0, "springing": 6.0, "head": SEMI, "surround": ROM1}, "lombard": {"arch": .5, "lesene": .3, "bay": 9}, "standsOn": ["west apse"]})
    s.add("west apse conch", {"type": "dome", "sweep": .5, "sides": 16, "radius": r4(s.NW / 2 + .5), "thickness": .5, "head": SEMI, "at": [at(0, ap + 1, Z)]}); s.S.D.parts["west apse interior"] = {"type": "interior", "plan": {"sides": 16, "radius": r4((s.HB + s.NW / 2) / 2)}, "arc": [-90, 90], "height": ap + 1, "at": [at(0, 0, Z)]}
    s.add("west apse roof", {"type": "dome", "sweep": .5, "sides": 16, "radius": r4(s.HB + .35), "thickness": 0, "head": {"profile": "trigonal", "rise": 6.0}, "at": [at(0, 21.6, Z)], "standsOn": ["west apse, upper"]})
    arc = lambda n, w, h: {"pattern": str(n), "width": w, "gap": .8, "pier": 1.2, "sill": .9, "springing": h, "head": SEMI, "surround": ROM1}
    for q, nm in ((1, "south"), (-1, "north")):
        s.add(f"{nm} tower foot", {"type": "enclosure", "plan": {"rect": [r4(s.AWT), D]}, "thickness": 1.8, "height": HW, "interior": True, "at": [at(q * a, 0, WZ)], "tiers": [{"h": 10.6, "openings": []}, {"h": 6.6, "openings": []}, {"openings": []}],
                                   "faces": {"0": [{"h": 10.6, "openings": [arch(4.0, 5.4, surround=ROM3)], "lombard": s.LOM}, {"h": 6.6, "openings": arc(4, 1.3, 3.8)}, {"openings": arc(4, 1.3, 3.8), "lombard": s.LOM}], "2": [{"h": 10.6, "openings": [arch(3.6, 5.4)]}, {"h": 6.6, "openings": []}, {"openings": []}]}}, "a great portal at the foot of each tower, two arcaded galleries over it" if q > 0 else None)
    s.add("tower floors", {"type": "box", "width": r4(s.AWT), "length": D, "height": .5, "flatRoof": True, "at": [at(q * a, HW, WZ) for q in (-1, 1)]})
    s.square_tower("north tower", [(-a, WZ)], 9.6, HW + .5, 56.0, 3, 62, 0, "the north tower", on=["tower floors"]); yt = s.square_tower("south tower", [(a, WZ)], 9.6, HW + .5, 53.0, 4, 60, 0, "the SOUTH TOWER, heightened about 1515 so as to overtop the citizens' tower of St Gangolf: 'you know not at what hour the Lord shall come' is written over its clock", on=["tower floors"], helm=False)
    s.add("south tower spire", {"type": "roof", "form": "pyramid", "width": 10.0, "length": 10.0, "pitch": 68, "at": [at(a, yt, WZ)], "standsOn": ["south tower"]}); g, h = Mesh(), Mesh(); g.lathe([(1.7, 0), (1.7, .14), (0, .14)], 32); ck = at(a, yt - 5.2, WZ + 4.9)
    m = Mesh(); m.V = [(x, z, y) for x, y, z in g.V]; m.F = [f[::-1] for f in g.F]; s.add("clock face", m.part(at=[at(a, yt - 1.9, WZ + 4.75)]), "the clock"); 
    for k in range(12): t = PI / 6 * k; h.box(1.42 * math.sin(t), .17, .12, .06, 1.42 * math.cos(t) - .14, 1.42 * math.cos(t) + .14)
    h.box(0, .19, .1, .05, -.2, 1.2); h.box(.35, .19, .8, .05, -.05, .07); s.add("clock hands", h.part(at=[at(a, yt - 1.9, WZ + 4.75)]))
    s.round_tower("stair towers", [(q * (s.BW / 2 + 1.4), WZ + .8) for q in (-1, 1)], 3.4, [(10.6, 0), (6.6, 0), (6.8, .8), (6.0, .9), (5.0, .9)], 4.6, about="the two round STAIR TOWERS at the westwork's corners")
    # the chapel of the Holy Robe (Johann Wolfgang Froehlicher, 1687-1716)
    RZ = s.AZ - s.HB - 6.4; RR = 6.6
    s.add("robe chapel", {"type": "ring", "count": 8, "turn": .5, "rOuter": RR, "rInner": RR - 1.0, "height": 15.0, "place": [at(0, 0, RZ)], "opening": {"width": 2.0, "sill": 6.0, "springing": 10.6, "head": SEMI}}, "the baroque CHAPEL OF THE HOLY ROBE (1687-1716) behind the choir, where the seamless robe is kept")
    s.S.D.parts["robe chapel interior"] = {"type": "interior", "plan": {"sides": 8, "radius": RR - .5}, "height": 15.0, "at": [at(0, 0, RZ)]}
    s.add("robe chapel dome", {"type": "dome", "sides": 16, "radius": RR + .3, "thickness": .4, "head": SEMI, "at": [at(0, 15.0, RZ)], "standsOn": ["robe chapel"]}); s.add("robe chapel lantern", {"type": "column", "radius": 1.0, "height": 2.6, "sides": 8, "at": [at(0, 0, RZ)], "atop": "robe chapel dome", "standsOn": ["robe chapel dome"]})
    s.EZ = z0 + 6.0; s.inside(steps=6, crown=0, z_pews=4.0, stalls=False); altar(lambda n, d: s.add(n, d), "west altar", at(0, 0, Z + s.NW / 2 * .75, PI), 6.0, 10.0)
    stone, ins = ["#b7a184", "#a68f73", "#c6b297", "#94806a"], ["#cfbda3", "#c0ad92", "#dccdb6", "#a99579"]
    s.S.write("TRIER CATHEDRAL (St Peter), the oldest church in Germany: a square Roman hall of about 340 stands to its eaves inside it; the westwork is of 1037-66, the east choir of 1196, the chapel of the Holy Robe of 1687-1716; World Heritage. MEASURED (Wikipedia): 112.5 by 41 m inside. WELL KNOWN: the round west apse between two portals with arcaded galleries, two square towers and two round ones, the south tower heightened about 1515, the wide low nave of unequal bays, Gothic vaults. ESTIMATED: five equal bays of 11.6 m, the storeys, the towers' heights (53-60 m). NOT BUILT: the Church of Our Lady beside it, the Roman brickwork's traces on the north side, the swallow's-nest organ, the archbishops' tombs, the bays' uneven widths.",
              finish(stone, ins, ["#e6dccb", "#d9cebb", "#efe7d9", "#c8bba5"], ("roofs/slate", "slate"), floor=("floors/flagstones", ["#a39a8c", "#948b7d", "#b3ab9e", "#7d7568"]),
                     first=[*close.rules(s.S.D.parts), *ALTAR("west altar", RED), {"parts": ["clock face"], "color": "#1f2b44", "accent": "#18223a"}, {"parts": ["clock hands"], **GILT}, {"parts": ["nave ribs"], "pattern": "stone/ashlar fine", "palette": ["#b98f78", "#a87e68", "#c8a28c", "#956d58"]}, {"parts": ["robe chapel dome"], "surface": "roof", "pattern": "roofs/slate", "palette": "slate"}]),
              {"color": stone[0], "accent": stone[1], "pat": "ashlar"}, "Trier Cathedral (code/tools/archgen/romanesque.py)", **BASE(5))


ALL = {"speyer-cathedral": speyer, "worms-cathedral": worms, "trier-cathedral": trier}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
