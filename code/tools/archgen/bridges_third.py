# FOUR BRIDGES WITH SOMETHING ON THEM OR UNDER THEM (2027-01-01): the two Safavid bridges of Isfahan with their arcaded walls, the
# Oberbaum Bridge in Berlin with its railway over the footway and its two towers, the Golden Bridge in its two stone hands.
#     python3 code/tools/archgen/bridges_third.py            # all four
#     python3 code/tools/archgen/bridges_third.py khaju      # those whose name holds a word
# On bridges.py (its frame, its types, its materials).
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import ROUND, op, r4, tiles
from bridges import Bridge, arch_curve, at1, banks, bars, box, interp, lamps, masonry, prism, railing, screen, site

PI = math.pi
Q = PI / 2
BRIDGES = {}
BY = "bridges_third.py"
SAFAVID = {"profile": "pointed", "spread": .35}
def crown(w): return w / 2 * math.sqrt(1 + 2 * SAFAVID["spread"])       # (how high its point stands over the springing)
def bridge(fn): BRIDGES[fn.__name__.replace("_", "-")] = fn; return fn


# ================================================================ ISFAHAN
ISFAHAN = {"brick": {"pattern": "stone/brick", "palette": "persian-buff"}, "voussoir": {"pattern": "stone/brick", "palette": "persian-buff"}, "stone": {"pattern": "stone/ashlar", "palette": "limestone"},
           "paving": {"pattern": "floors/flagstones", "palette": "limestone"}, "ground": {"pattern": "materials/grass", "palette": "yanshan-scrub"}, "water": {"color": "#4f7f86", "accent": "#447278", "pat": "plaster"},
           "tile": {"pattern": "ornament/star12 arabesque", "palette": "isfahan-girih"}, "band": {"pattern": "tiles/iznik frieze", "palette": "isfahan"}}


def arcade(B, name, w, xs, y, h, z, outer, inner, t=.6, cap=.45, sides=(1, -1), about=None):
    """the walls along a Safavid bridge's road, a bay `w` wide at each of `xs`, `h` high: on each side an outer wall at z[1] and an inner one at
    z[0], the covered walk between them; `outer`, `inner` a bay's openings (kit.op, from its left end)"""
    zi, zo = z
    wall = lambda ops, places: {"type": "wall", "width": r4(w), "height": r4(h - cap + .05), "thickness": t, "glass": False, "openings": ops, "at": places}
    B.add(name + " outer walls", wall(outer, [at1(x, y - .05, s * zo, 0 if s > 0 else PI) for x in xs for s in sides]), "brick", about)
    B.add(name + " inner walls", wall(inner, [at1(x, y - .05, s * zi, PI if s > 0 else 0) for x in xs for s in sides]), "brick")


def roofs(B, name, x0, x1, y, z, cap=.45, sides=(1, -1)):
    """the flat roof over the covered walks, its edge a course proud, and the coping on it"""
    zi, zo = z; m, d = (x0 + x1) / 2, zo - zi
    B.add(name + " roof", box(x1 - x0, d + .16, cap, [at1(m, y - cap, s * (zi + zo) / 2) for s in sides]), "brick")
    B.add(name + " coping", box(x1 - x0 + .1, .5, .22, [at1(m, y - .02, s * e) for s in sides for e in (zi + .2, zo - .2)]), "stone")


@bridge
def si_o_se_pol():
    """the Bridge of the Thirty-three Arches"""
    B = Bridge("bridges/si-o-se-pol", "Si-o-se-pol", "1602-today", "Iran", "", mats=ISFAHAN, stone_color="#c9ad80",
               facts={"length": {"value": 297.76, "src": "Wikipedia"}, "width": {"value": 14.75, "src": "Wikipedia"}, "arches": {"value": 33, "src": "Wikipedia"}, "span": {"value": 5.57, "src": "Press TV"}, "pier": {"value": 3.5, "src": "Press TV"}})
    n, span, pier, W, DY, H = 33, 5.57, 3.5, 14.75, 6.8, 4.5
    pitch = span + pier; L = n * pitch - pier; end = (297.76 - L) / 2; X0 = -L / 2 - end; z = (4.6, W / 2)
    g = site(B, X0 - 55, -X0 + 55, banks(X0, -X0, DY - .2, slope=.9, margin=55, inset=1.0, fall=True), 34.0, cell=1.5, wobble=0.0, about="the Zayandeh Rud, broad and shallow, between its gardens")
    _, pm, x1, _ = masonry(B, "bridge", X0, [span] * n, pier, 2.3, "pointed", 3.3, W, DY, found=-2.5, ends=end, g=g, ring=.5, parapet=0, n=10, mat="brick",
                           about="THE BRIDGE: thirty-three pointed arches of brick on piers of stone, which also held the river back as a weir")
    plan = [(-pier / 2 - .2, -W / 2 - .2), (0, -W / 2 - 3.2), (pier / 2 + .2, -W / 2 - .2), (pier / 2 + .2, W / 2 + .9), (-pier / 2 - .2, W / 2 + .9)][::-1]
    B.add("pier feet", prism(plan, 4.3, [at1(x, -2.5, 0) for x in pm]), "stone", "the piers' feet of dressed stone, pointed against the stream")
    # the walls: three arches to a bay -- a pair over each arch of the river, one over each pier, where the door from the road is
    side = lambda x: op(x, 1.75, .5, 2.15, SAFAVID)
    arcade(B, "arcade", pitch, pm, DY, H, z, [side(1.25), op(pitch / 2, 1.9, .05, 2.1, SAFAVID), side(pitch - 1.25)], [op(pitch / 2, 1.7, .05, 2.1, SAFAVID)],
           about="THE WALLS that hide the road from the river: ninety-odd arches a side open on a covered walk, two over each arch of the bridge and one over each pier")
    B.add("arcade pilasters", box(.55, .3, H - .7, [at1(x + d, DY - .2, s * (W / 2 - .02)) for x in pm for d in (-1.72, 1.72) for s in (1, -1)]), "brick", "shallow strips of brick that part the arches into pairs and single ones")
    e = (-X0) - (pm[-1] + pitch / 2)
    for k, s in enumerate((-1, 1)):
        x = s * (-X0 - e / 2); near = lambda out: e - 1.25 if (s < 0) == out else 1.25
        for nm, zz, yaw, out in (("south", 1, 0, True), ("north", -1, PI, False)):
            B.add(f"arcade end {nm} {k + 1}", {"type": "wall", "width": r4(e), "height": r4(H - .4), "thickness": .6, "glass": False, "openings": [side(near(out))], "at": [at1(x, DY - .05, zz * z[1], yaw)]}, "brick")
            B.add(f"arcade end {nm} inner {k + 1}", box(e, .6, H - .4, [at1(x, DY - .05, zz * (z[0] + .3))]), "brick")
    roofs(B, "arcade", X0, -X0, DY + H, z)
    B.add("string course", box(-2 * X0, .3, .35, [at1(0, DY - .5, s * (W / 2 + .05)) for s in (1, -1)]), "stone")
    corner = [at1(s * (-X0 + .3), -1, t * (W / 2 - 1.2)) for s in (1, -1) for t in (1, -1)]
    B.add("end towers", {"type": "column", "radius": 2.0, "height": DY + H + 1.5, "sides": 20, "at": corner}, "brick", "a round tower at each corner"); B.add("end tower caps", {"type": "column", "radius": 2.15, "height": .3, "sides": 20, "at": [[x, DY + H + .45, zz, 0] for x, _, zz, _ in corner]}, "stone")
    B.about = ("SI-O-SE-POL, the Bridge of the Thirty-three Arches, or Allahverdi Khan Bridge, Isfahan (1599-1602, under Shah Abbas I; x along it, -z upstream): SOURCED (Wikipedia) -- 297.76 m long, 14.75 m wide, thirty-three arches of 5.57 m on piers 3.5 m thick. "
               "WELL KNOWN: the pointed arches of buff brick on stone, the road shut in between high walls, and in the walls the covered walks that open on the river. ESTIMATED: the heights, the arcade's rhythm (two openings over an arch, one over a pier), the towers. "
               "NOT BUILT: the stairs and chambers inside some of the piers, the teahouse under the southern end (code/tools/archgen/bridges_third.py).")
    B.view(c=[0, 5, 0], L=300, deck=[X0 - 3, DY + 1.7, 0], deck_to=[0, DY + 2, 0], side=[[30, 8, 60], [0, 5, 0]]); B.write(by=BY)


@bridge
def khaju_bridge():
    """a bridge, a weir and a place to sit by the water"""
    B = Bridge("bridges/khaju-bridge", "Khaju Bridge", "1650-today", "Iran", "", mats=ISFAHAN, stone_color="#c9ad80",
               facts={"length": {"value": 133, "src": "Wikipedia"}, "width": {"value": 12, "src": "Wikipedia"}, "arches": {"value": 23, "src": "Wikipedia"}})
    n, span, pier, W, DY, H, top = 23, 3.5, 2.15, 12.0, 7.4, 4.3, 1.9          # (`top`: the stone platform's, over the water)
    pitch = span + pier; L = n * pitch - pier; X = 66.5; end = X - L / 2; mid = [pitch * (k - (n - 1) / 2) for k in range(n)]; z = (3.75, W / 2); cut = 1.3
    site(B, -X - 45, X + 45, banks(-X, X, DY - .2, slope=.9, margin=45, inset=1.0, fall=True), 40.0, cell=1.0, wobble=0.0, about="the Zayandeh Rud between its banks")
    # the platform: a block under each pier, the sluices between them, its lower side steps down into the water
    N, tread = 5, .75; rise = top / N
    edge = 10.5; step = [(-edge, -2.5), (-edge, top), (edge, top)] + [q for k in range(1, N) for q in ((edge + tread * (k - 1), top - rise * k), (edge + tread * k, top - rise * k))] + [(edge + tread * (N - 1), -2.5)]
    blocks = lambda w, xs: screen([(-a, y) for a, y in step], w, [at1(x + w / 2, 0, 0, Q) for x in xs], walked=True)
    B.add("platform", blocks(pitch - cut, [(a + b) / 2 for a, b in zip(mid, mid[1:])]), "stone", "THE PLATFORM the bridge stands on, a weir cut by narrow sluices that were shut with planks to make a lake upstream; downstream it falls to the water in steps, where the town sits in the evening")
    e = end + (span - cut) / 2; B.add("platform ends", blocks(e, [s * (X - e / 2) for s in (1, -1)]), "stone")
    B.add("sluice stones", box(cut + .6, 2.0, .3, [at1(x, top - .12, 0) for x in mid], walked=True), "stone", "stones across the sluices: one walks the length of the bridge below as well")
    B.add("cutwaters", prism([(-1.5, 0), (1.5, 0), (0, -2.6)][::-1], top + 2.4, [at1((a + b) / 2, -2.5, .05 - edge) for a, b in zip(mid, mid[1:])]), "stone")
    # the arches: two rows of piers, upstream and down, the lower walk running between them
    sp, ys = crown(span), 3.9 - top; half = 1.5
    face = [(-X, top)] + [q for c in mid for q in [(c - span / 2, top)] + [(c + u, top + ys + v) for u, v in arch_curve("pointed", span, sp, 12)] + [(c + span / 2, top)]] + [(X, top), (X, DY - .25), (-X, DY - .25)]
    d = W / 2 - half; B.add("arches", screen(face, d, [at1(0, 0, W / 2), at1(0, 0, -half)]), "brick", "THE ARCHES, twenty-three of them, each cut through by the walk that runs the length of the bridge below")
    crest = top + ys + sp; B.add("lower walk ceiling", box(2 * X, 2 * half + .1, DY - .25 - crest - .05, [at1(0, crest + .05, 0)]), "brick")
    B.add("lower walk ends", box(end - .2, 2 * half + .1, crest - top + .1, [at1(s * (X - (end - .2) / 2), top, 0) for s in (1, -1)]), "brick")
    B.add("road", box(2 * X, W, .28, [at1(0, DY - .28, 0)], walked=True), "paving")
    # the wings' walls on either side of the pavilion in the middle
    PW = 3 * pitch / 2; wings = [x for x in mid if abs(x) > PW + .1]
    door, seat = op(pitch / 2, 1.6, .05, 2.0, SAFAVID), op(pitch / 2, 2.9, .45, 1.8, SAFAVID)
    arcade(B, "arcade", pitch, wings, DY, H, z, [seat], [door], about="the walls along the road, an arch over every arch below, a covered walk within")
    xe = mid[-1] + pitch / 2; B.add("arcade ends", box(X - xe, .6, H - .4, [at1(s * (X + xe) / 2, DY - .05, t * q) for s in (1, -1) for t in (1, -1) for q in (z[1] - .3, z[0] + .3)]), "brick")
    for k, s in enumerate((1, -1)): roofs(B, f"wing {k + 1}", *sorted((s * PW, s * X)), DY + H, z)
    spandrel = lambda w, h, sill, spring, head: screen([(-w / 2, sill), (-head / 2, sill), (-head / 2, spring)] + [(u, spring + v) for u, v in arch_curve("pointed", head, crown(head), 10)][1:-1] + [(head / 2, spring), (head / 2, sill), (w / 2, sill), (w / 2, h), (-w / 2, h)], .05, [])
    turn = lambda xs, zz, y=0: [at1(x, y, zz + .05) for x in xs] + [at1(x, y, -zz - .05, PI) for x in xs]
    B.add("arcade tiles", {**spandrel(pitch - .7, DY + 3.8, DY + 2.0, DY + 1.75, 2.95), "at": turn(wings, W / 2)}, "tile", "tiles in the spandrels of every arch, blue, turquoise and yellow")
    B.add("arch rings", screen([(u, top + ys + v) for u, v in arch_curve("pointed", span, sp, 12)] + [(u * 1.2, top + ys + v * 1.2) for u, v in arch_curve("pointed", span, sp, 12)[::-1]], .1, turn([x for x in mid[1:-1] if abs(x) > PW], W / 2 + .03)), "voussoir")
    # the pavilion: on each side of the road half an octagon standing out over the water, two storeys high
    zo, zc = 9.9, W / 2 + .2; P = [(PW, z[0]), (-PW, z[0]), (-PW, zc), (-PW + 3.9, zo), (PW - 3.9, zo), (PW, zc)]; foot = [(-PW, W / 2 - .05), *P[3:5], (PW, W / 2 - .05)]
    S = [math.dist(a, b) for a, b in zip(P, P[1:] + P[:1])]
    mids = lambda i, n_: [(k - (n_ - 1) / 2) * S[i] / n_ for k in range(n_)]
    def faces(wf, sill, spring, road, slant):
        """a storey's openings by face: 0 the road's, 3 the river's, 2 and 4 the slanting ones; the short ends are shut"""
        o = lambda x, w: op(x, w, sill, spring, SAFAVID)
        return {"0": [o(x, road) for x in mids(0, 3)], "3": [o(x, wf) for x in mids(3, 3)], "2": [o(0, slant)], "4": [o(0, slant)]}
    H1, H2 = 4.5, 3.6
    for nm, c in (("downstream", 1), ("upstream", -1)):
        pts, low = ([(c * x, c * q) for x, q in o] for o in (P, foot))
        enc = lambda h, f, y: {"type": "enclosure", "plan": {"points": [[r4(a), r4(b)] for a, b in pts]}, "thickness": .6, "height": r4(h), "glass": False, "openings": [], "faces": f, "at": [at1(0, y, 0)]}
        out = [(a * 1.012, c * (abs(b) + (.12 if abs(b) > W / 2 else 0))) for a, b in pts]
        below = {"0": [op(0, 2.6, 0, 2.0, SAFAVID)], "2": [op(0, 2.6, 0, 2.0, SAFAVID)], "1": [op(x, 2.3, 0, 2.1, SAFAVID) for x in mids(3, 3)], "3": [op(x, span, 0, ys, SAFAVID) for x in (-pitch, 0, pitch)]}
        B.add(f"pavilion foot {nm}", {**enc(DY - .25 - top, below, top), "plan": {"points": [[r4(a), r4(b)] for a, b in low]}}, "brick", "the pavilion's foot, open to the steps" if c > 0 else None)
        B.add(f"pavilion floor {nm}", prism(low, .28, [at1(0, DY - .28, 0)], walked=True), "paving")
        B.add(f"pavilion {nm}", enc(H1, faces(2.3, .02, 2.2, 2.6, 2.6), DY - .02), "brick", "THE PAVILION in the middle, where the shah sat to watch the water: half an octagon on either side of the road, two storeys high, its painted rooms open to the river" if c > 0 else None)
        B.add(f"pavilion upper floor {nm}", prism(out, .3, [at1(0, DY + H1 - .05, 0)]), "stone")
        B.add(f"pavilion upper {nm}", enc(H2, faces(1.5, .9, 1.9, 1.5, 1.7), DY + H1 + .2), "brick"); B.add(f"pavilion roof {nm}", prism(out, .45, [at1(0, DY + H1 + H2 + .15, 0)]), "stone")
        front = [at1(c * x, 0, c * (zo + .05), 0 if c > 0 else PI) for x in mids(3, 3)]
        B.add(f"pavilion tiles {nm}", {**spandrel(S[3] / 3 - .5, DY + 4.3, DY + 2.5, DY + 2.15, 2.35), "at": front}, "tile"); B.add(f"pavilion upper tiles {nm}", {**spandrel(S[3] / 3 - .5, DY + H1 + 3.5, DY + H1 + 2.3, DY + H1 + 2.05, 1.55), "at": front}, "tile")
        nx, nz = (zo - zc) / S[2], 3.9 / S[2]; cx, cz = PW - 1.95, (zc + zo) / 2
        slants = [at1(s * c * (cx + nx * .05), 0, c * (cz + nz * .05), math.atan2(s * c * nx, c * nz)) for s in (1, -1)]
        B.add(f"pavilion slant tiles {nm}", {**spandrel(S[2] - .7, DY + 4.3, DY + 2.5, DY + 2.15, 2.65), "at": slants}, "tile"); B.add(f"pavilion slant upper tiles {nm}", {**spandrel(S[2] - .7, DY + H1 + 3.5, DY + H1 + 2.3, DY + H1 + 2.05, 1.75), "at": slants}, "tile")
    B.D.add("sluice falls", {"type": "marker", "role": "flow", "at": [at1(x, .35, edge + tread * (N - 1)) for x in mid], "data": {"kind": "fall", "w": cut - .1, "h": .35, "out": .5}})
    B.about = ("THE KHAJU BRIDGE, Isfahan (about 1650, under Shah Abbas II; x along it, +z downstream): SOURCED (Wikipedia) -- 133 m long, 12 m wide, twenty-three arches, a bridge that is also a weir, with a pavilion in the middle. WELL KNOWN: the stone platform cut by sluices and "
               "falling to the water in steps, the walk below through all the arches, the road between arcaded walls above, the two half octagons of the pavilion, the tiles in the spandrels. ESTIMATED: the heights, the spans (3.5 m) and piers, the pavilion's plan, the number of steps. "
               "NOT BUILT: the smaller pavilions at the ends, the paintings in the rooms, the two stone lions, the stairs inside the piers (code/tools/archgen/bridges_third.py).")
    B.view(c=[0, 5, 0], L=133, deck=[-X - 3, DY + 1.7, 0], deck_to=[0, DY + 2, 0], side=[[20, 8, 50], [0, 5, 0]]); B.write(by=BY)


# ================================================================ BERLIN
@bridge
def oberbaum_bridge():
    """a road bridge that carries a railway on its back"""
    B = Bridge("bridges/oberbaum-bridge", "Oberbaum Bridge", "1896-today", "Germany", "",
               mats={"stone": {"pattern": "stone/ashlar", "palette": "granite"}, "brick": {"pattern": "stone/brick", "palette": "hanse-brick"}, "voussoir": {"pattern": "stone/brick", "palette": "malbork-brick"}, "glazed": {"pattern": "stone/brick", "palette": "malbork-brick"},
                     "white": {"pattern": "stone/plaster", "palette": "plaster-white"}, "steel": {"pattern": "materials/paint", "palette": "bridge-grey"}, "water": {"color": "#4b6262", "accent": "#425858", "pat": "plaster"}, "ground": {"pattern": "floors/flagstones", "palette": "granite"}},
               stone_color="#8a4a36", facts={"length": {"value": 150, "src": "Structurae"}, "width": {"value": 27.9, "src": "Structurae"}, "main span": {"value": 22, "src": "Structurae"}, "towers": {"value": 34, "src": "Structurae"}})
    spans, piers, W, DY, X = [7.5, 16, 19, 22, 19, 16, 7.5], 4.0, 27.9, 6.8, 75.0
    end = (2 * X - sum(spans) - 6 * piers) / 2; rises = [2.4, 3.3, 3.5, 3.7, 3.5, 3.3, 2.4]
    g = site(B, -X - 50, X + 50, banks(-X, X, DY - .2, slope=2.0, margin=50, inset=end - 1, fall=True), 40.0, cell=1.0, wobble=0.0, about="the Spree between its quays")
    _, pm, _, _ = masonry(B, "bridge", -X, spans, piers, 1.5, "segmental", rises, W, DY, found=-2.5, ends=end, g=g, ring=.8, parapet=0, mat="brick", road_mat="road", cutwaters=dict(w=3.6, nose=2.2, h=1.4, back="round", cap_mat="stone"), n=14,
                          about="THE BRIDGE: seven flat arches faced with brick, the middle one 22 m wide for the ships")
    B.add("pier skirts", box(piers + .3, W + .3, 3.9, [at1(x, -2.5, 0) for x in pm]), "stone", "the piers' feet in granite")
    # the road and its footway on the one side, the railway's arcade on the other
    zi, zo, t = 5.6, W / 2 - .15, .8; gap = 11.0 + piers + .1                # the arcade's two faces and its walls; how far the middle stands open
    zm, rail = (zi + zo) / 2, DY + 6.4; n = 11; w = (X - gap) / n
    B.add("footway", box(2 * X, 2.9, .2, [at1(0, DY - .05, -W / 2 + 2.0)], walked=True), "walk"); B.add("arcade footway", box(2 * X, zo - zi + .6, .2, [at1(0, DY - .05, zm - .3)], walked=True), "paving", "the covered footway, paved")
    B.add("parapet", box(2 * X, .5, 1.05, [at1(0, DY - .05, -W / 2 + .3)]), "glazed"); B.add("parapet coping", box(2 * X + .05, .64, .14, [at1(0, DY + .98, -W / 2 + .3)]), "stone")
    B.add("parapet piers", box(1.0, .8, 1.6, [at1(s * x, DY - .05, -W / 2 + .3) for s in (1, -1) for x in (13, 36, 55.5, 74.4)]), "brick")
    lamps(B, "lamps", -X + 6, X - 6, DY + .14, [-W / 2 + 1.0], every=23.0, h=5.2, style="lantern")
    xs = [s * (gap + w * (k + .5)) for s in (1, -1) for k in range(n)]
    bay = {"type": "wall", "width": r4(w), "height": 4.95, "thickness": t, "glass": False, "openings": [op(w / 2, w - 1.1, 0, 2.3, {"profile": "segmental", "rise": .36})]}
    far = {**bay, "openings": [op(w / 2, w - 1.5, 1.05, 2.5, {"profile": "pointed", "spread": .2})]}
    B.add("arcade road side", {**bay, "at": [at1(x, DY + .1, zi, PI) for x in xs]}, "brick", "THE ARCADE that carries the railway: a cloister of brick, its arches open on the road")
    B.add("arcade river side", {**far, "at": [at1(x, DY + .1, zo) for x in xs]}, "brick", "and looking over the parapet on the river")
    B.add("arcade piers", {"type": "column", "radius": .42, "height": 4.6, "sides": 12, "at": [at1(s * (gap + w * k), DY + .1, zi - .1) for s in (1, -1) for k in range(1, n)]}, "glazed"); B.add("arcade pier caps", box(1.0, .7, .3, [at1(s * (gap + w * k), DY + 4.5, zi - .2) for s in (1, -1) for k in range(1, n)]), "stone")
    half = X - gap
    B.add("vault", box(half, zo - zi, .9, [at1(s * (gap + half / 2), DY + 5.0, zm) for s in (1, -1)]), "brick"); B.add("vault ribs", box(.5, zo - zi - 2 * t, .35, [at1(s * (gap + w * k), DY + 4.7, zm) for s in (1, -1) for k in range(1, n)]), "glazed", "the ribs of its vault")
    for nm, z, c in (("road", zi - .12, 1), ("river", zo + .12, -1)):
        B.add(f"cornice {nm}", box(half, .5, .3, [at1(s * (gap + half / 2), DY + 5.5, z) for s in (1, -1)]), "stone")
        B.add(f"viaduct parapet {nm}", box(half, .45, .9, [at1(s * (gap + half / 2), DY + 5.8, z + c * .1) for s in (1, -1)]), "glazed")
        m = int(half / 1.5); B.add(f"merlons {nm}", box(.8, .45, .6, [at1(s * (gap + half * (k + .5) / m), DY + 6.68, z + c * .1) for s in (1, -1) for k in range(m)]), "brick", "battlements, in memory of the customs gate the bridge replaced" if c > 0 else None)
    # the middle: a light steel bridge of 1995 where the war had broken the old one
    B.add("steel deck", box(2 * gap + .1, zo - zi - .2, .5, [at1(0, DY + 5.4, zm)]), "steel", "THE MIDDLE, new in steel in 1995: a thin deck on slanting struts"); B.add("steel girders", box(2 * gap + .1, .4, .9, [at1(0, DY + 5.0, zm + s * 3.5) for s in (1, -1)]), "steel")
    B.add("steel struts", bars([[x, DY + .05, zm + s * 3.2, x + d, DY + 5.1, zm + s * 3.5] for x in (-9.6, 9.6) for d in (-3.4, 3.4) for s in (1, -1)], .34, .34), "steel"); B.add("steel feet", box(.9, 7.6, .35, [at1(x, DY + .1, zm) for x in (-9.6, 9.6)]), "steel")
    railing(B, "steel rail", -gap, gap, DY + 5.85, [zm - 3.5, zm + 3.5], h=1.2); railing(B, "river rail", -gap, gap, DY + .1, [zo - .1], h=1.15)
    tz = (zm - 1.66, zm + 1.66)
    B.add("track beds", box(2 * X, 2.3, .22, [at1(0, rail - .5, z) for z in tz]), "rubble"); B.add("rails", box(2 * X, .07, .3, [at1(0, rail - .3, z + s * .7175) for z in tz for s in (1, -1)]), "rail")
    B.D.add("train", {"type": "item", "item": "items/modern/rail/metro-car", "solid": False, "materials": {"paint": "#e3b21c", "band": "#e3b21c"}, "at": [at1(x, rail, tz[0]) for x in (-46, -27.7)]}, "a train of the underground, which runs above ground here")
    # the two towers, one on either pier of the middle arch
    zt, a = zo + 2.3, 5.0; tx = 13.0; at2 = lambda y, d=0.0, e=0.0: [at1(s * tx + d, y, zt + e) for s in (1, -1)]
    B.add("tower piers", prism([(-3.0, -5), (3.0, -5), (3.0, 1.6), (1.6, 3.1), (-1.6, 3.1), (-3.0, 1.6)][::-1], DY + 2.5, at2(-2.5)), "stone")
    B.add("tower shafts", box(a, a, 13.0, at2(DY)), "brick", "THE TOWERS, 34 m high, after the gate tower of Prenzlau: a square shaft with blind windows, a round storey within battlements, a brick spire")
    B.add("tower plinths", box(a + .5, a + .5, 1.2, at2(DY - .02)), "stone")
    lancet = [(-.42, 0), (.42, 0), (.42, 3.2), (.24, 3.75), (0, 4.1), (-.24, 3.75), (-.42, 3.2)]
    for i, y in enumerate((2.6, 7.9)):
        B.add(f"tower niches {i + 1}", screen(lancet, .06, [at1(s * tx + math.cos(k * Q) * d + math.sin(k * Q) * (a / 2 + .04), DY + y, zt - math.sin(k * Q) * d + math.cos(k * Q) * (a / 2 + .04), k * Q) for s in (1, -1) for k in range(4) for d in (-1.35, 0, 1.35)]), "white", "blind windows, plastered white in the brick" if not i else None)
    top = DY + 13
    B.add("tower string", box(a + .3, a + .3, .3, at2(DY + 7.1)), "glazed"); B.add("tower gallery", box(a + .9, a + .9, .9, at2(top - .05)), "glazed")
    ring = [(d, e) for d in (-2.6, -1.3, 0, 1.3, 2.6) for e in (-2.7, 2.7)] + [(e, d) for d in (-1.3, 0, 1.3) for e in (-2.7, 2.7)]
    B.add("tower merlons", box(.75, .5, 1.1, [q for d, e in ring if abs(e) == 2.7 for q in at2(top + .8, d, e)]), "brick"); B.add("tower merlons 2", box(.5, .75, 1.1, [q for d, e in ring if abs(d) == 2.7 for q in at2(top + .8, d, e)]), "brick")
    drum = lambda r, h, y: {"type": "column", "radius": r, "height": h, "sides": 20, "at": at2(y)}
    B.add("tower drums", drum(1.95, 6.6, top + .8), "brick"); B.add("drum cornices", drum(2.25, .6, top + 7.3), "glazed")
    B.add("drum windows", screen(lancet, .1, [[r4(s * tx + math.sin(u) * 1.93), r4(top + 2.3), r4(zt + math.cos(u) * 1.93), r4(u)] for s in (1, -1) for u in [k * PI / 4 for k in range(8)]]), "white")
    B.add("drum merlons", box(.6, .35, .8, [[r4(s * tx + math.sin(u) * 2.05), r4(top + 7.85), r4(zt + math.cos(u) * 2.05), r4(u)] for s in (1, -1) for u in [k * PI / 5 for k in range(10)]]), "brick")
    B.add("spires", {"type": "column", "radius": 1.75, "height": 8.0, "sides": 16, "taper": .06, "at": at2(top + 7.85)}, "glazed", "the spires, of brick as well"); B.add("finials", {"type": "column", "radius": .07, "height": 1.9, "sides": 8, "at": at2(top + 15.7)}, "gold"); B.add("finial balls", {"type": "dome", "radius": .28, "at": at2(top + 16.3)}, "gold")
    # the turrets at the four corners of the viaduct
    corner = [at1(s * (X - .4), DY - .05, z) for s in (1, -1) for z in (zi - .3, zo + .3)]
    B.add("turrets", {"type": "prism", "plan": {"sides": 8, "radius": 1.15}, "height": 9.6, "at": corner}, "brick"); B.add("turret caps", {"type": "pinnacle", "w": 2.5, "h": .3, "s": 3.0, "sides": 8, "at": [[x, r4(DY + 9.5), z, 0] for x, _, z, _ in corner]}, "slate")
    B.about = ("THE OBERBAUM BRIDGE, Berlin (Otto Stahn, 1894-96; the railway since 1902; rebuilt 1992-95; x along it, +z upstream): SOURCED (Structurae) -- 150 m long, 27.9 m wide, the main arch 22 m, two towers of 34 m. WELL KNOWN: seven brick arches over the Spree, the road on one side and on the other "
               "the vaulted footway with the underground railway running over it, battlements and blind windows after the brick Gothic of the Mark, the light steel middle by Santiago Calatrava. ESTIMATED: the smaller arches (19, 16, 7.5 m), the heights, the arcade's bays, the struts' shape. "
               "NOT BUILT: the towns' arms in mosaic, the bear and the eagle on the spires, the viaduct beyond the bridge (code/tools/archgen/bridges_third.py).")
    B.view(c=[0, 12, 0], L=150, deck=[-X - 3, DY + 1.7, -4], deck_to=[0, DY + 3, 0], side=[[30, 10, 80], [0, 12, 0]]); B.write(by=BY)


# ================================================================ DA NANG
def stone_hand(s):
    """a hand that holds the deck from below, its palm up, as a mesh: x along the bridge, y from the deck's top, z out to the valley; `s` which side its thumb is on"""
    import numpy as np
    from trevi_clay import Clay
    c = Clay()
    c.chain([(-s * 2.6, -25, -8.5), (-s * 1.6, -17, -7.2), (-s * .5, -10.6, -4.6), (0, -7.4, -2.6)], [2.9, 2.5, 1.85, 2.1], 1.0, n=9).ell((0, -4.9, .2), (4.6, 1.55, 3.9), k=1.3).ell((s * 2.9, -4.7, -2.3), (1.9, 1.5, 2.3), k=1.0)
    for i, (long, lean) in enumerate(((.86, -.35), (1.0, -.05), (.94, .2), (.72, .6))):          # (from the thumb's side: index, middle, ring, little finger)
        x = s * (3.55 - 2.35 * i); tip = x - s * lean; q = lambda t: x + (tip - x) * t; k1, k2 = -2.0, -2.0 + 3.9 * long
        c.chain([(x * .92, -4.9, 2.0), (x, -4.5, 4.6), (q(.3), k1, 5.75), (q(.6), k2, 5.7), (tip, k2 + 2.6 * long, 4.7)], [1.05, 1.02, .93, .8, .56], .16, n=17)
        for t, y, z, r in ((.3, k1 - .15, 5.85, 1.0), (.6, k2, 5.75, .86)):                      # (the knuckles and the creases over them)
            c.ell((q(t), y, z), (r, r * .8, r), k=.35)
            for d in (-.22, .12): c.chain([(q(t) - .75 * r, y + d, z + .72 * r), (q(t), y + d + .05, z + 1.02 * r), (q(t) + .75 * r, y + d, z + .72 * r)], .07, .1, n=5, cut=True)
        c.ell((tip, k2 + 2.35 * long, 4.82 + .58), (.42, .7, .16), k=.08)                        # (its nail)
    c.chain([(s * 2.8, -5.0, -2.6), (s * 4.5, -3.6, -5.0), (s * 4.7, -1.0, -5.7), (s * 4.2, 2.3, -4.9)], [1.6, 1.25, 1.05, .68], .5, n=12).ell((s * 4.7, -1.1, -5.75), (1.1, .85, 1.08), k=.35).ell((s * 4.25, 1.9, -5.6), (.5, .8, .18), k=.08)
    worn = lambda P: .05 * np.sin(P[:, 0] * 2.3 + 1.7 * np.sin(P[:, 1] * .9)) * np.sin(P[:, 1] * 1.9 + P[:, 2] * 1.3) + .03 * np.sin(P[:, 1] * 5.1 + 2 * np.sin(P[:, 0] * 1.7))
    V, T = c.warp(worn).skin(.3, 1)
    return [(float(x), float(y), float(z)) for x, y, z in V], [tuple(int(i) for i in t) for t in T]


@bridge
def golden_bridge():
    """a footbridge held up by two hands of stone"""
    from kit import plant
    B = Bridge("bridges/golden-bridge", "Golden Bridge", "2018-today", "Vietnam", "",
               mats={"ground": {"pattern": "materials/grass", "palette": "cloud-forest"}, "gilt": {"pattern": "materials/paint", "palette": "gold"}, "hand": {"pattern": "stone/rock face", "palette": ["#8f8c80", "#75746a", "#565a48", "#a8a598"]}, "boards": {"pattern": "timber/planks", "palette": "larch"},
                     "flowers": {"pattern": "materials/grass", "palette": ["#7a4f9a", "#64408a", "#4c7038", "#9a74b8"]}, "trunk": {"pattern": "timber/wood", "palette": "larch"}, "leaves": {"pattern": "materials/grass", "palette": "cloud-forest"}},
               stone_color="#8f8c80", facts={"length": {"value": 150, "src": "Wikipedia"}, "width": {"value": 5, "src": "Housing.com"}, "spans": {"value": 8, "src": "Wikipedia"}})
    R, L, DY = 62.0, 150.0, 26.0; A = L / R / 2
    on = lambda a, r=0.0, y=0.0: [(R + r) * math.sin(a), DY + y, (R + r) * math.cos(a) - R]   # (a point over the arc: its angle, how far out, how high over the deck)
    ends = on(A)
    def land(x, z, _):
        slope = DY - .15 - .42 * max(0, z + 36) - .004 * max(0, z + 36) ** 1.2
        wave = (.9 * math.sin(x / 9 + z / 13) + .6 * math.sin(x / 5.3 - z / 8)) * min(1, max(0, z + 32) / 14)
        rim = min(108 - abs(x), z + 104, 62 - z)
        return max(0, min(slope + wave, .3 + .8 * rim))
    site(B, -108, 108, [(-108, 0), (108, 0)], 83.0, water=False, cell=2.0, z_profile=land, zc=-21.0, name="hill", about="THE HILLSIDE high over the plain, forest below the bridge and gardens above it")
    g = lambda x, z: land(x, z, 0)
    arc = lambda r, y, n=60: [on(-A + 2 * A * k / n, r, y) for k in range(n + 1)]
    strip = lambda r, y, w, h, **kw: {"type": "sweep", "path": [[r4(v) for v in p] for p in arc(r, y)], "profile": [[-w / 2, 0], [w / 2, 0], [w / 2, h], [-w / 2, h]], "step": 4.0, **kw}
    B.add("deck", strip(0, -.25, 5.2, .25, walked=True), "boards", "THE DECK, a ribbon of timber 150 m long curving out over the valley and back"); B.add("girder", {**strip(0, -1.15, 3.4, .9), "profile": [[-1.1, 0], [1.1, 0], [2.4, .9], [-2.4, .9]]}, "gilt", "the steel under it, painted gold")
    for nm, s in (("valley", 1), ("hill", -1)):
        B.add(f"edge {nm}", strip(s * 2.66, -.55, .22, .75), "gilt"); B.add(f"flower bed {nm}", strip(s * 2.3, -.02, .5, .26), "gilt"); B.add(f"flowers {nm}", strip(s * 2.3, .2, .4, .3), "flowers", "violet flowers along both sides" if s > 0 else None)
        n = 76; P = [-A + 2 * A * k / (n - 1) for k in range(n)]
        B.add(f"railing posts {nm}", bars([[*on(a, s * 2.66, .15), *on(a, s * 2.78, 1.25)] for a in P], .07), "gilt")
        B.add(f"railing {nm}", bars([[*on(a, s * (2.68 + .1 * h), h), *on(b, s * (2.68 + .1 * h), h)] for h in (.45, .7, .95) for a, b in zip(P, P[1:])], .035), "gilt", "the railing of gilded steel" if s > 0 else None); B.add(f"handrail {nm}", bars([[*on(a, s * 2.78, 1.25), *on(b, s * 2.78, 1.25)] for a, b in zip(P, P[1:])], .1, .07), "gilt")
    # eight spans: on the two hands, and on five slender forks between and beside them
    at_ = [-A + 2 * A * k / 8 for k in range(1, 8)]; hands = (at_[2], at_[4])
    def pier(a):
        x, _, z = on(a); f = min(g(x + d, z + e) for d in (-1, 1) for e in (-1, 1)) - 1.0; y = DY - 5.2
        k = lambda r: on(a, r, -1.05)
        return ([[x, f, z, x, y + .2, z]], [[x, y, z, *k(s * 1.5)] for s in (1, -1)])
    forks = [pier(a) for a in at_ if a not in hands]
    B.add("posts", bars([l for p, _ in forks for l in p], .7), "gilt", "the steel posts that do the carrying"); B.add("forks", bars([l for _, f in forks for l in f], .42), "gilt")
    feet = [on(a) for a in at_ if a not in hands]; B.add("post feet", box(2.2, 2.2, 3.0, [at1(x, g(x, z) - 2.5, z) for x, _, z in feet]), "stone")
    for nm, a, s in (("west", hands[0], 1), ("east", hands[1], -1)):
        V, F = stone_hand(s); x, _, z = on(a)
        B.add(f"{nm} hand", {"type": "mesh", "verts": [r4(round(v, 3)) for q in V for v in q], "faces": [i for t in F for i in t], "at": [at1(x, DY - .1, z, a)]}, "hand", "THE HANDS, of wire and glass fibre over steel, made to look like old mossy stone: they come up out of the hill and hold the bridge between thumb and fingers" if s > 0 else None)
        B.add(f"{nm} hand bearing", box(2.2, 3.0, 2.0, [at1(x, DY - 3.0, z, a)]), "hand")
    B.add("abutments", box(3.0, 6.4, 3.0, [[r4(s * (ends[0] + 1.3 * math.cos(A))), DY - 3.15, r4(ends[2] - 1.3 * math.sin(A)), r4(s * A)] for s in (1, -1)], walked=True), "stone", "the landings on the hill at both ends")
    spots = []
    for k in range(900):
        x, z = -100 + 200 * ((k * .7548776662) % 1), -18 + 74 * ((k * .5698402910) % 1)
        if abs(math.hypot(x, z + R) - R) < 11 or (math.hypot(x, z + R) < R and z < -22) or g(x, z) < 1.5 or any(math.hypot(x - u, z - v) < 7.5 for u, _, v in spots): continue
        if min(math.hypot(x - on(a, -6)[0], z - on(a, -6)[2]) for a in hands) < 13: continue
        spots.append((x, g(x, z) - .3, z))
    plant(B.D, "broadleaf", spots[:70], "forest", "the forest on the slope"); B.mat["forest trunks"], B.mat["forest crowns"] = "trunk", "leaves"
    B.about = ("THE GOLDEN BRIDGE (Cau Vang) in the Ba Na hills above Da Nang (2018; x along it, +z out over the valley): SOURCED (Wikipedia, Housing.com) -- a footbridge 150 m long in eight spans, about 5 m wide, more than 1400 m above the sea. WELL KNOWN: the gilded ribbon that curves out from the hill and nearly back on itself, the two giant "
               "hands that seem to hold it, weathered and mossy though they are only years old, the violet flowers along its edges. ESTIMATED: the curve (62 m), the height over the slope, the hands' size (a finger about 9 m long) and where they stand, the posts. "
               "NOT BUILT: the gardens and the cable car above (code/tools/archgen/bridges_third.py).")
    B.view(c=[0, 24, -15], L=150, deck=[-ends[0], DY + 1.7, ends[2]], deck_to=[0, DY + 2, 0], side=[[10, 40, 70], [0, 24, -10]]); B.write(by=BY)


if __name__ == "__main__":
    for k, fn in BRIDGES.items():
        if not sys.argv[1:] or any(a in k for a in sys.argv[1:]): fn()
