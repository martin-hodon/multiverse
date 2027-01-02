# THE BRIDGES (2026-12-22): famous bridges of every type at their true sizes, and a generic one of each type showing
# what its parameters do -- all built on code/tools/archgen/bridges.py. Writes assets/architecture/bridges/<name>.json and
# assets/finishes/<name>.json, registered under "Bridges" in assets/index.json.
#     python3 code/tools/archgen/bridge_assets.py                 # every bridge
#     python3 code/tools/archgen/bridge_assets.py charles stari    # those whose name holds one of these words
# Numbers marked SOURCED are from Wikipedia's article on the bridge (and the sources it cites) as remembered, WELL KNOWN
# from photographs and drawings, ESTIMATED where no number was to hand; each asset's _about says which is which.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, Q, op, FLAT
from bridges import *
from statuary import statue, FACE_PZ, FACE_NZ
from stairs import top_flight
from historicism import flight

BRIDGES = {}
def bridge(fn): BRIDGES[fn.__name__.replace("_", "-")] = fn; return fn


# ================================================================ MASONRY ARCH
@bridge
def charles_bridge():
    """CHARLES BRIDGE, Prague (Peter Parler's workshop, 1357-1402): 16 arches on 15 piers, 516 m long, 9.5 m wide, the
    Old Town Bridge Tower on its first pier at the east end, the two Lesser Town towers at the west, 30 Baroque statues
    on the parapets over the piers."""
    B = Bridge("bridges/charles-bridge", "Charles Bridge", "1402-today", "Bohemia", "", mats={"stone": "charles-stone", "voussoir": "charles-stone", "paving": {"pattern": "floors/sampietrini", "palette": "granite"}},
               stone_color="#8f8370", facts={"length": {"value": 516, "src": "Wikipedia"}, "width": {"value": 9.5, "src": "Wikipedia"}, "arches": {"value": 16}})
    spans = [16.6, 19.0, 21.2, 23.4, 22.8, 22.4, 21.6, 20.8, 20.8, 21.6, 22.4, 22.8, 23.4, 21.2, 19.0, 16.6]
    piers = 9.6; W = 9.5; DY = 13.0
    sp, pm, x1 = layout(0, spans, piers, 20.0)
    X0 = -(x1) / 2
    deck_y = lambda x: DY + 1.0 * math.cos(math.pi * x / (x1 + 40))         # (a gentle rise to the middle)
    g = site(B, X0 - 90, -X0 + 90, banks(X0, -X0, DY - .2, slope=.5, margin=90), 70.0,
             wobble=2.0, about="the Vltava between its quays: the Old Town to the east, the Lesser Town to the west, the deck reached from the streets at both ends")
    springs = [3.2] * 16
    sp, pm, x1, crowns = masonry(B, "bridge", X0, spans, piers, springs, "segmental", [s * .36 for s in spans], W, deck_y, ends=20.0, g=g,
                                 cutwaters={"w": 9.6, "nose": 7.0, "h": 1.6, "back": "pointed"}, ring=.9,
                                 about="sixteen segmental arches of 16.6 to 23.4 m on fifteen piers, sandstone ashlar, 516 m long")
    # the statues over the piers, a pedestal on each parapet
    peds, st = [], {}
    names = ["St John of Nepomuk", "Madonna", "St Francis Xavier", "St Luitgarde", "St Cyril and Methodius", "St Vitus", "Calvary", "St Anne"]
    for i, x in enumerate(pm):
        for s in (-1, 1):
            z = s * (W / 2 - .25)
            peds.append(at1(x, deck_y(x) - .1, z))
    B.add("statue pedestals", box(2.2, 1.4, 3.2, peds), "stone", "the thirty Baroque groups' pedestals on the parapets over the piers (1683-1714; most now copies)")
    for k, p in enumerate(peds):
        B.add(f"statue {k + 1}", statue((p[0], p[1] + 3.2, p[2]), kind="man" if k % 3 else "woman", style="gothic", stone="bronze", scale=1.5, seed=k * 5 + 3,
                                         face=FACE_PZ if p[2] < 0 else FACE_NZ), "stone")
    # lamps along the parapets
    B.add("lanterns", {"type": "column", "radius": .09, "height": 3.6, "sides": 6, "at": [at1(x, deck_y(x) + 1.2, s * (W / 2 - .25)) for x in
                                                                                           [X0 + 30 + 28 * i for i in range(17)] for s in (-1, 1)]}, "lamp",
          "the cast-iron lamp standards along the parapets")
    # THE OLD TOWN BRIDGE TOWER on the first pier from the east, and THE LESSER TOWN TOWERS at the west end
    xe = x1 - 10.0
    gate_tower(B, "old town tower", xe, deck_y(xe), 13.0, 11.0, 31.0, 14.0, gate_w = 6.0, gate_h=10.5, turrets=1.6, windows=3,
               about="the OLD TOWN BRIDGE TOWER (Parler, c. 1380): Gothic, over the road at the bridge's east end, a steep slate roof with four corner turrets, 47 m")
    B.add("old town tower base", prism([(-8, -8), (8, -8), (8, 8), (-8, 8)], deck_y(xe) - .1 - (-1.5), [at1(xe, -1.5, 0)]), "stone")
    xw = X0 + 10.0
    gate_tower(B, "lesser town tower", xw - 4.0, deck_y(xw), 12.5, 10.5, 28.0, 15.0, gate_w=6.0, gate_h=9.5, turrets=1.4, windows=3,
               about="the LESSER TOWN BRIDGE TOWER (1464), the taller of the pair at the west end, modelled on the Old Town tower")
    B.add("lesser town tower foot", box(11.1, 13.1, 5.0, [at1(xw - 4.0, deck_y(xw) - 5.0, 0)]), "stone")
    B.add("judith tower", box(9.0, 9.0, 21.0, [at1(xw - 4.0, deck_y(xw), W / 2 + 10.0)]), "stone",
          "the lower JUDITH TOWER, the Romanesque bridge's (12th century), beside it to the north")
    B.add("judith tower roof", {"type": "roof", "form": "hip", "width": 9.6, "length": 9.6, "pitch": 50, "overhang": .3, "at": [at1(xw - 4.0, deck_y(xw) + 21.0, W / 2 + 10.0)]}, "slate")
    B.add("lesser town gate wall", box(4.0, 6.0, 11.0, [at1(xw - 4.0, deck_y(xw), W / 2 + 3.0)]), "stone", "the gateway wall between the two towers")
    B.add("lesser town gate merlons", box(.8, .8, 1.0, [at1(xw - 4.0 + s * 1.4, deck_y(xw) + 11.0, W / 2 + 0.6 + k * 1.6) for s in (-1, 1) for k in range(4)]), "stone")
    B.about = ("CHARLES BRIDGE, Prague (begun 1357 for Charles IV, Peter Parler's workshop; finished early 15th century; x along it, +x east to "
               "the Old Town, +z downstream, north): SOURCED -- 516 m long, about 9.5 m wide between the parapets, sixteen arches on fifteen piers "
               "with cutwaters upstream, Bohemian sandstone; thirty Baroque statues and groups on the parapets (1683-1714); the Old Town Bridge "
               "Tower at the east end (Gothic, c. 1380, 47 m with its roof); the Lesser Town towers at the west (the taller 1464, the lower Judith "
               "Tower of the older bridge). ESTIMATED: the spans' order (16.6-23.4 m), the piers' width, the springing and deck heights over the "
               "Vltava (13 m), the towers' plans; the statues are generic Baroque figures, not the saints. NOT BUILT: the bridge's slight bends on "
               "plan, the stair down to Kampa island, the icebreakers, the towers' carved east front.")
    B.view(c=[0, 12, 0], L=560, deck=[X0 + 120, deck_y(X0 + 120) + 1.7, 0], deck_to=[X0 + 300, deck_y(0) + 2, 0])
    B.write()


@bridge
def generic_masonry():
    """a generic stone arch bridge: five semicircular arches, cutwaters, parapets"""
    B = Bridge("bridges/generic-masonry", "Stone arch bridge (generic)", "Roman-1900", "Europe", "")
    spans = [14, 16, 18, 16, 14]; piers = 4.0; W = 7.0; DY = 13.0
    sp, pm, x1 = layout(0, spans, piers, 10.0); X0 = -x1 / 2
    g = site(B, X0 - 50, -X0 + 50, banks(X0, -X0, DY - .2, slope=.45, margin=50), 45.0)
    masonry(B, "bridge", X0, spans, piers, [4.0, 3.0, 2.0, 3.0, 4.0], "semicircular", None, W, DY, ends=10.0, g=g,
            cutwaters={"w": 4.0, "nose": 3.2, "h": 1.5, "back": "round"})
    B.about = ("A STONE ARCH BRIDGE, generic (code/tools/archgen/bridges.py masonry): five semicircular arches of 14-18 m springing at their own heights "
               "so the crowns rise to the middle, piers 4 m with cutwaters upstream and round afterbodies, voussoir rings, parapets with coping, "
               "the paving walked from the banks. Parameters: spans, piers, springing heights, arch kind (semicircular, segmental, pointed, "
               "elliptical, basket, parabolic) and rise per arch, width, the deck's line (flat or a function: a hump), cutwaters, ring depth, "
               "parapet or railing kind.")
    B.view(c=[0, 8, 0], L=x1 + 20, deck=[X0 + 5, DY + 1.7, 0], deck_to=[0, DY + 1.5, 0])
    B.write()

# ================================================================ SUSPENSION
@bridge
def generic_suspension():
    """a generic suspension bridge: 400 m main span, steel portal towers, truss-stiffened deck"""
    B = Bridge("bridges/generic-suspension", "Suspension bridge (generic)", "1900-today", "Anywhere", "", mats={"steel": "bridge-green", "cable": "bridge-green"})
    MAIN, SIDE, TOP, DY, SAG = 400.0, 130.0, 110.0, 50.0, 46.0
    AX = MAIN / 2 + SIDE
    g = site(B, -AX - 70, AX + 70, banks(-AX, AX, DY - .3, slope=.45, margin=70), 90.0)
    suspension_bridge(B, "bridge", MAIN, SIDE, TOP, SAG, DY, g, cz=11.0, hanger=12.0, stiffen="truss", truss_depth=6.9, clearance=30.0)
    B.about = ("A SUSPENSION BRIDGE, generic (code/tools/archgen/bridges.py suspension_bridge): a 400 m main span hung from two main cables sagging 46 m "
               "between steel portal towers 110 m over the water, side spans of 130 m down to concrete anchorages, hangers every 12 m into 7 m "
               "Warren stiffening trusses under the deck. Parameters: main and side spans, tower top, sag (checked: the cable stays over the "
               "deck), deck level, cable planes, hanger spacing, stiffening (truss or box), chains, Brooklyn's stays, water clearance.")
    B.view(c=[0, 50, 0], L=760, deck=[-300, DY + 1.8, 4], deck_to=[0, DY + 20, 0])
    B.write()

@bridge
def brooklyn_bridge():
    """BROOKLYN BRIDGE, New York (John A. and Washington Roebling, 1869-83)"""
    B = Bridge("bridges/brooklyn-bridge", "Brooklyn Bridge", "1883-today", "United States", "",
               mats={"stone": "brooklyn-stone", "steel": "brooklyn-tan", "cable": "brooklyn-tan", "boards": {"pattern": "timber/planks", "palette": "oak"}},
               stone_color="#a99f8c", facts={"main span": {"value": 486.3, "src": "Wikipedia"}, "towers": {"value": 84.3, "src": "Wikipedia"}})
    TX, TOP, DY, AX = 243.15, 84.3, 41.0, 243.15 + 283.5   # (41 m: the clearance over mean high water)
    CZ = [-13.0, -3.0, 3.0, 13.0]
    PY = DY + 5.2                                     # the promenade's underside, on the inner trusses' top chords
    g = site(B, -AX - 120, AX + 120, banks(-AX - 20, AX + 20, DY - .3, slope=.45, margin=100), 120.0, cell=8.0,
             about="the East River between Manhattan (-x) and Brooklyn (+x); the approaches, long masonry viaducts in fact, are banks here")
    for s in (-1, 1):
        nm = "brooklyn" if s > 0 else "manhattan"
        x = s * TX
        B.add(f"{nm} caisson", box(31.0, 52.0, 8.0, [at1(x, -3.0, 0)]), "stone2", "the towers' caissons and footings, granite" if s > 0 else None)
        masonry_tower(B, f"{nm} tower", x, 5.0, TOP - 4.0, 42.0, 18.0, [(-9.4, 10.2, DY, 71.0), (9.4, 10.2, DY, 71.0)], head="pointed", spread=1.0,
                      cornice=(4.0, .8), plinth=[(4.0, 1.5), (3.0, .8)],
                      about="the TOWERS, 84.3 m over high water, limestone and granite: two lancet arches the roadways pass through, a cornice under the "
                            "saddles' housings" if s > 0 else None)
        B.add(f"{nm} tower top", box(16.0, 40.0, 4.05, [at1(x, TOP - 4.05, 0)]), "stone")
        B.add(f"{nm} overlook ends", box(4.6, 14.0, .3, [at1(x + j * 11.7, PY, 0) for j in (-1, 1)], walked=True), "boards")
        B.add(f"{nm} overlook", box(28.0, 2.7, .3, [at1(x, PY, j * 5.65) for j in (-1, 1)], walked=True), "boards",
              "the overlooks round the towers' middle piers, where the promenade passes them" if s > 0 else None)
        B.add(f"{nm} overlook rail", box(28.0, .1, 1.1, [at1(x, PY + .3, j * 6.95) for j in (-1, 1)]), "rail")
        anchorage(B, f"{nm} anchorage", s * AX, s, DY - 1.0, 40.0, 36.0, g=g, mat="stone2", batter=1.0,
                  housings=([-14.2, -3.4, 3.4, 14.2], 9.0, 1.6, 30.0),
                  about="the ANCHORAGES, granite blocks 39 x 36 m the cables run into" if s > 0 else None)
    cy = suspension(B, "cable", (-TX, TX), TOP - 1.0, 39.5, DY, CZ, anchors=[(-AX - 6, DY + 4.0), (AX + 6, DY + 4.0)], side_sag=18.0, hanger=4.6,
                    cable_r=.2, hanger_w=.06, hang_to=DY - .3, saddle=(8.0, 2.5, 2.5),
                    stays={"n": 24, "every": 5.6, "w": .08}, stays_to=DY - .3,
                    about="the four MAIN CABLES, 40 cm thick, of galvanised steel wire (the first so made), over the saddles and down the side spans of "
                          "283.5 m into the anchorages")
    T = Lines()
    for z in CZ:
        for xa, xb in ((-AX - 2, -TX - 9.5), (-TX + 9.5, TX - 9.5), (TX + 9.5, AX + 2)):
            n = int((xb - xa) / 4.6)
            bot = [[xa + (xb - xa) * i / n, DY - 5.6, z] for i in range(n + 1)]
            top = [[xa + (xb - xa) * i / n, (PY + .2) if abs(z) < 6 else DY - .1, z] for i in range(n + 1)]
            truss_face(T, bot, top, "x")
    T.flush(B, "stiffening truss", {"chords": .5, "web": .12}, "steel", "the STIFFENING TRUSSES, six in the bridge (four drawn), their tops the walls of the promenade")
    # (the floor system between the towers' faces, the masonry carrying it through them; the roadways inside the arches' width)
    FL = [(-AX - 2, -TX - 9.0), (-TX + 9.0, TX - 9.0), (TX + 9.0, AX + 2)]
    for k, (a, b) in enumerate(FL):
        B.add(f"floor beams {k + 1}", box(b - a, 27.0, .6, [at1((a + b) / 2, DY - 5.6, 0)]), "steel", "the floor system under the roadways" if k == 0 else None)
    for s in (-1, 1):
        B.add(f"roadway {'north' if s > 0 else 'south'}", box(2 * AX + 64, 9.2, .8, [at1(0, DY - .8, s * 9.1)], walked=True), "road",
              "the roadways, two lanes each way, through the towers' arches (the trains and trolleys of the first years are gone)" if s > 0 else None)
    B.add("promenade", box(AX - TX - 3.0, 6.4, .3, [at1(s * (AX + TX + 15.0) / 2, PY, 0) for s in (-1, 1)], walked=True), "boards",
          "the elevated PROMENADE down the middle, timber boards, over the roadways")
    B.add("promenade 2", box(2 * TX - 18.0, 6.4, .3, [at1(0, PY, 0)], walked=True), "boards")
    for s in (-1, 1):
        fl, L = top_flight(s * (AX + 6.0), 0.0, "-x" if s > 0 else "+x", DY - 1.0, PY + .3, 4.0, run=.32, rise=.15)
        B.add(f"promenade stair {'east' if s > 0 else 'west'}", fl, "boards", "the stairs down from the promenade at its ends" if s > 0 else None)
    for k, (a, b) in enumerate(((-AX - 6, -TX - 13.0), (-TX + 13.0, TX - 13.0), (TX + 13.0, AX + 6))):
        railing(B, f"promenade railing {k + 1}", a, b, PY + .3, [3.1, -3.1], "iron", 1.1)
    railing(B, "roadway railing", -AX - 30, AX + 30, DY, [13.0, -13.0], "lattice", 1.2)
    lamps(B, "promenade lamps", -AX + 30, AX - 30, PY + .3, [2.8, -2.8], every=30.0, h=4.0, style="lantern", skip=[(-TX - 15, -TX + 15), (TX - 15, TX + 15)])
    B.last([f"{nm} {p}" for nm in ("manhattan", "brooklyn") for p in ("overlook ends", "overlook", "overlook rail")])
    B.about = ("BROOKLYN BRIDGE, New York (John A. Roebling's design, built 1869-83 under Washington and Emily Warren Roebling; x along it, +x east to "
               "Brooklyn): SOURCED -- main span 486.3 m (1,595.5 ft), side spans 283.5 m (930 ft); the two neo-Gothic towers of limestone, granite and "
               "Rosendale cement 84.3 m (276.5 ft) over high water, each pierced by two pointed arches; four main cables 40 cm thick; the web of "
               "diagonal STAYS from the towers that, with the vertical hangers, gives it its look; the elevated promenade over the roadways; 41 m "
               "clearance; deck 26 m wide. ESTIMATED: the towers' plan (42 x 18 m at the deck), the arches' crowns (71 m), the cables' places across, "
               "the stays' count and reach, the trusses' depth, the anchorages' height. NOT BUILT: the masonry approach viaducts (banks here), the "
               "towers' stepped caissons below water, the six trusses (four drawn), the roadway traffic barriers.")
    B.view(c=[0, 45, 0], L=1100, deck=[-AX + 40, PY + 2.0, 0], deck_to=[-TX, DY + 25, 0], tower=[[-TX + 70, DY + 25, 60], [-TX, 60, 0]], face=[[-TX + 45, DY + 8, 14], [-TX, DY + 10, 0]])
    B.write()


@bridge
def akashi_kaikyo():
    """AKASHI KAIKYO BRIDGE, Kobe-Awaji (1988-98): the longest central span of any suspension bridge until 2022"""
    B = Bridge("bridges/akashi-kaikyo", "Akashi Kaikyo Bridge", "1998-today", "Japan", "",
               mats={"steel": "akashi-grey", "cable": "akashi-grey", "water": {"color": "#2a5a78", "accent": "#255070", "pat": "plaster"}},
               facts={"main span": {"value": 1991, "src": "Wikipedia"}, "towers": {"value": 298.3, "src": "Wikipedia"}})
    TX, TOP, DY, AX, CZ = 995.5, 298.3, 81.0, 995.5 + 960.0, 17.75
    g = site(B, -AX - 260, AX + 260, banks(-AX - 40, AX + 40, DY - .3, slope=.42, margin=200), 160.0, cell=25.0,
             about="the Akashi Strait between Kobe (+x) and Awaji Island (-x); the land rises to the deck at both ends (the real approaches are viaducts)")
    for s in (-1, 1):
        nm = "kobe" if s > 0 else "awaji"
        x = s * TX
        B.add(f"{nm} caisson", {"type": "column", "radius": 40.0, "height": 9.0, "sides": 40, "at": [at1(x, -3.0, 0)]}, "concrete",
              "the tower foundations: steel caissons 80 m across, sunk 60 m to the seabed and filled with concrete" if s > 0 else None)
        portal_tower(B, f"{nm} tower", x, 5.9, TOP - 3.0, [-CZ, CZ], leg=(14.8, 10.0), top_leg=(10.0, 6.8),
                     struts=[(DY - 18.0, DY - 14.5), (TOP - 10.0, TOP - 3.0)], mat="steel",
                     xbrace=[(10.0, DY - 19.0), (DY + 4.0, DY + 58.0), (DY + 60.0, DY + 108.0), (DY + 110.0, DY + 152.0), (DY + 154.0, TOP - 11.0)],
                     about="the TOWERS, 298 m over the sea, steel: two legs of cruciform section stiffened by X-bracing the whole height" if s > 0 else None)
        anchorage(B, f"{nm} anchorage", s * AX, s, DY - 1.2, 80.0, 80.0, g=g, batter=4.0, housings=([-CZ, CZ], 22.0, 10.0, 46.0),
                  about="the ANCHORAGES, concrete blocks the size of a city block" if s > 0 else None)
    suspension(B, "cable", (-TX, TX), TOP - 1.6, 199.0, DY, [-CZ, CZ], anchors=[(-AX - 10, DY + 14.0), (AX + 10, DY + 14.0)], side_sag=42.0, hanger=28.4,
               cable_r=.56, hanger_w=.3, hang_to=DY - 1.2, saddle=(14.0, 4.0, 4.0),
               about="the two MAIN CABLES, 1.12 m thick, each of 36,830 wires, sagging 199 m (a tenth of the span)")
    T = Lines()
    for xa, xb in ((-AX - 2, -TX - 8.0), (-TX + 8.0, TX - 8.0), (TX + 8.0, AX + 2)):
        truss_span(T, xa, xb, int(round((xb - xa) / 14.2)), DY - 14.5, 13.3, CZ, "warren-v", inclined=False)
    T.flush(B, "stiffening truss", {"chords": 1.0, "web": .6, "floor beams": .6, "bracing": .4}, "steel",
            "the STIFFENING TRUSS, 14 m deep and 35.5 m wide, Warren with verticals, the road on its top")
    deck(B, "deck", -AX - 60, AX + 60, DY, 2 * CZ - 1.0, depth=1.2, walks=0, rail="mesh", rail_h=1.4, lamp=60.0)
    B.about = ("AKASHI KAIKYO BRIDGE, between Kobe and Awaji Island (1988-98; x along it, +x north-east to Kobe): SOURCED -- central span 1,991 m, side "
               "spans 960 m, 3,911 m in all; towers 298.3 m over the sea (282.8 m of steel); two main cables 1.12 m thick; the stiffening truss 14 m "
               "deep, 35.5 m wide; clearance 65.7 m; the towers on caissons 80 m across. The whole suspended length is built. ESTIMATED: the towers' "
               "leg sections and bracing stages, the anchorages' size, the hangers' spacing (every second truss panel), the deck's level. NOT "
               "BUILT: the approach viaducts and interchanges (land rises to the deck instead), the six lanes' barriers, the maintenance gantries.")
    B.view(c=[0, 120, 0], L=4100, deck=[-AX + 80, DY + 1.8, 6], deck_to=[-TX, DY + 80, 0], tower=[[-TX + 400, 150, 500], [-TX, 150, 0]])
    B.write()


@bridge
def szechenyi_chain_bridge():
    """SZECHENYI CHAIN BRIDGE, Budapest (William Tierney Clark, Adam Clark, 1839-49)"""
    B = Bridge("bridges/szechenyi-chain-bridge", "Szechenyi Chain Bridge", "1849-today", "Hungary", "",
               mats={"stone": "limestone", "steel": "chain-grey", "cable": "chain-grey"}, stone_color="#d9d2c0",
               facts={"main span": {"value": 202, "src": "Wikipedia"}, "length": {"value": 375, "src": "Wikipedia"}})
    TX, DY, AX = 101.0, 13.5, 101.0 + 86.5
    TOP = 47.0; CZ = 7.6
    g = site(B, -AX - 70, AX + 70, banks(-AX - 2, AX + 2, DY - .3, slope=.5, margin=60), 80.0, cell=4.0,
             about="the Danube between Buda (-x, the Clark Adam square under the castle hill) and Pest (+x)")
    for s in (-1, 1):
        nm = "pest" if s > 0 else "buda"
        x = s * TX
        pier_masonry(B, f"{nm} pier", [x], 6.0, 14.0, 26.0, g=g, nose=6.0, back="pointed", mat="stone")
        masonry_tower(B, f"{nm} tower", x, 6.0, TOP - 3.0, 22.0, 10.0, [(0.0, 7.6, DY, DY + 17.0)], head="semicircular", cornice=(2.4, .9), plinth=[(2.0, .6)],
                      about="the TOWERS, triumphal arches in Classical dress, the road through each under its round arch" if s > 0 else None)
        B.add(f"{nm} pilasters", box(10.8, 1.6, TOP - 3.0 - DY - 2.0, [at1(x, DY, k * 9.3) for k in (-1, 1)]), "stone")
        B.add(f"{nm} attic", box(9.0, 20.0, 3.1, [at1(x, TOP - 3.05, 0)]), "stone")
        B.add(f"{nm} arms", box(.4, 4.0, 4.5, [at1(x + j * 5.1, DY + 19.5, 0) for j in (-1, 1)]), "stone", "the coats of arms over the arches" if s > 0 else None)
        # the abutment and the chain chambers under it, the lions on their plinths
        B.add(f"{nm} abutment", box(30.0, 22.0, DY - .9 + 3.0, [at1(s * (AX - 8.0), -3.0, 0)]), "stone", "the abutments; the chains run down into the chambers under them" if s > 0 else None)
        B.add(f"{nm} lion plinths", box(6.0, 2.6, 4.1, [at1(s * (AX - 22.0), DY - .95, k * (CZ + 2.6)) for k in (-1, 1)]), "stone")
        for k in (-1, 1):
            # (a lion couchant in blocks: the body lying along the bridge, the head raised toward the river)
            lx, lz = s * (AX - 22.0), k * (CZ + 2.6)
            B.add(f"{nm} lion {'n' if k > 0 else 's'}", box(4.2, 1.4, 1.2, [at1(lx, DY + 3.15, lz)]), "stone",
                  "the four stone LIONS (Janos Marschalko, 1852) on the abutments" if (s > 0 and k > 0) else None)
            B.add(f"{nm} lion {'n' if k > 0 else 's'} head", box(1.3, 1.3, 1.5, [at1(lx - s * 1.5, DY + 4.3, lz)]), "stone")
    cy = suspension(B, "chain", (-TX, TX), TOP - 6.5, 25.0, DY, [-CZ, CZ], min_hanger=.2, anchors=[(-AX + 4, DY - 2.0), (AX - 4, DY - 2.0)], side_sag=4.0, hanger=3.6,
                    cable_r=.5, chain=True, chains=2, chain_gap=1.7, hanger_w=.1, hang_to=DY - .4, saddle=(4.0, 2.4, 6.0), saddle_mat="stone",
                    about="the CHAINS: two a side, one over the other, of wrought-iron eyebars, sagging between the towers and down into the abutments")
    # (the deck and footways stop at the towers' faces: through each tower only the road, under its arch; the footways'
    #  walkers cross to it there)
    RUNS = [(-AX + 2, -TX - 5.0), (-TX + 5.0, TX - 5.0), (TX + 5.0, AX - 2)]
    for k, (a, b) in enumerate(RUNS): deck(B, f"deck {k + 1}", a, b, DY, 2 * CZ - 1.0, depth=1.6, rail=None, lamp=None)
    B.add("deck through the towers", box(10.0, 7.4, .3, [at1(s * TX, DY - .3, 0) for s in (-1, 1)], walked=True), "road")
    for s in (-1, 1):
        for k, (a, b) in enumerate(RUNS):
            B.add(f"footway {'north' if s > 0 else 'south'} {k + 1}", box(b - a, 2.6, .3, [at1((a + b) / 2, DY - .3, s * (CZ + 1.6))], walked=True), "walk",
                  "the footways, carried outside the chains on brackets" if (s > 0 and k == 0) else None)
        B.add(f"footway brackets {'north' if s > 0 else 'south'}", box(.3, 3.2, .8, [at1(x, DY - 1.1, s * (CZ + 1.3)) for x in [-AX + 4 + 3.6 * i for i in range(int((2 * AX - 8) / 3.6) + 1)]]), "steel")
    for k, (a, b) in enumerate(RUNS): railing(B, f"footway railing {k + 1}", a, b, DY, [CZ + 2.9, -CZ - 2.9], "lattice", 1.1, mat="steel")
    lamps(B, "lamps", -AX + 10, AX - 10, DY, [CZ + 2.6, -CZ - 2.6], every=18.0, h=4.2, style="lantern", skip=[(-TX - 8, -TX + 8), (TX - 8, TX + 8)])
    B.about = ("SZECHENYI CHAIN BRIDGE, Budapest (William Tierney Clark's design, built 1839-49 by Adam Clark; blown up 1945, rebuilt 1949; x along it, "
               "+x east to Pest): SOURCED -- main span 202 m, 375 m long; the two stone towers in the form of triumphal arches; the chains of "
               "wrought-iron eyebars, two a side one over the other, anchored in chambers under the abutments; the four lions. ESTIMATED: the towers' "
               "size (22 x 10 m, 47 m over the water), the deck at 13.5 m, the chains' sag, the side spans, the footways on brackets outside the chains. "
               "The lions are blocks (no lion sculpture in the kit). NOT BUILT: the tunnel under the castle hill at the Buda end, the Clark Adam square.")
    B.view(c=[0, 20, 0], L=420, deck=[-AX + 15, DY + 1.8, -3], deck_to=[-TX, DY + 12, 0], tower=[[-TX + 40, DY + 10, 40], [-TX, DY + 15, 0]])
    B.write()


# ================================================================ CABLE-STAYED
@bridge
def generic_cable_stayed():
    """a generic cable-stayed bridge: H pylons, two planes of harp stays"""
    B = Bridge("bridges/generic-cable-stayed", "Cable-stayed bridge (generic)", "1955-today", "Anywhere", "", mats={"steel": "bridge-white", "cable": "bridge-white"})
    MAIN, SIDE, DY, TOP = 300.0, 150.0, 40.0, 130.0
    AX = MAIN / 2 + SIDE
    g = site(B, -AX - 60, AX + 60, banks(-AX, AX, DY - .3, slope=.45, margin=60), 80.0)
    cable_stayed(B, "bridge", MAIN, SIDE, DY, TOP, g, pylon_kind="H", zl=13.0, planes=2, arrangement="harp", n=15, spacing=9.0, clearance=30.0)
    B.about = ("A CABLE-STAYED BRIDGE, generic (code/tools/archgen/bridges.py cable_stayed): a 300 m main span between two H pylons 130 m over the water, "
               "the deck held by 15 stays a side in two planes laid out as a harp, side spans on twin-column piers. Parameters: pylon kind (H, A, "
               "inverted Y, diamond, single, bent), the stays' arrangement (harp, fan, semi-fan), count and spacing (checked: every one lands on "
               "the deck), one plane or two, the deck box's depth, water clearance.")
    B.view(c=[0, 50, 0], L=700, deck=[-AX + 20, DY + 1.8, 4], deck_to=[-MAIN / 2, DY + 30, 0])
    B.write()

@bridge
def millau_viaduct():
    """MILLAU VIADUCT, over the Tarn (Michel Virlogeux, Norman Foster; 2001-04)"""
    B = Bridge("bridges/millau-viaduct", "Millau Viaduct", "2004-today", "France", "",
               mats={"steel": "bridge-white", "cable": {"pattern": "materials/paint", "palette": "steel"}, "concrete": {"pattern": "stone/plaster", "palette": "concrete-white", "moss": False},
                     "ground": {"pattern": "materials/grass", "palette": "epidaurus-scrub"}},
               facts={"length": {"value": 2460, "src": "Wikipedia"}, "pier P2": {"value": 244.96, "src": "Wikipedia"}, "masts over deck": {"value": 87, "src": "Wikipedia"}})
    spans = [204.0] + [342.0] * 6 + [204.0]
    xs = [-1230.0]
    for sp in spans: xs.append(xs[-1] + sp)
    HP = [94.5, 244.96, 221.05, 144.21, 136.42, 111.94, 77.56]    # the piers P1..P7 (north to south)
    D0, SL, DD = 255.0, .03025, 4.2
    dy = lambda x: D0 - SL * x                                   # (the deck falls 3 % to the south, +x)
    prof = [(-1300.0, dy(-1230) - .3), (-1232.0, dy(-1230) - .3)] + [(xs[i + 1], dy(xs[i + 1]) - DD - HP[i]) for i in range(7)] + [(1232.0, dy(1230) - .3), (1300.0, dy(1230) - .3)]
    prof.insert(3, (-500.0, -1.5))                               # (the Tarn, between P2 and P3)
    prof.sort()
    g = site(B, -1300, 1300, gentle(prof, .45, 10.0), 160.0, cell=20.0, wobble=10.0,
             about="the Tarn valley between the Causse Rouge (north, -x) and the Causse du Larzac (south): the deck reached from both plateaus")
    for i in range(7):
        x = xs[i + 1]; top = dy(x) - DD; y0 = foot(g, x, 12.0); split = top - 90.0
        B.add(f"pier P{i + 1}", leg_loft([(y0, x, 0, 13.0, 9.0), (max(y0 + 1, split), x, 0, 8.5, 6.0)]), "concrete",
              "the seven PIERS, concrete, P2 245 m to the deck -- the tallest in the world -- each parting into two thinner columns for its top 90 m" if i == 0 else None)
        for sgn in (-1, 1):
            B.add(f"pier P{i + 1} column {'n' if sgn < 0 else 's'}", leg_loft([(max(y0 + 1, split) - .1, x + sgn * 4.4, 0, 4.0, 5.8), (top + .05, x + sgn * 4.4, 0, 2.6, 4.4)]), "concrete")
    for s in (-1, 1):
        abutment(B, f"abutment {'south' if s > 0 else 'north'}", s * 1230.0, s, dy(s * 1230.0) - DD, 34.0, g=g, mat="concrete")
    stayed_deck(B, "deck", -1236.0, 1236.0, dy, 32.05, DD, bottom_w=14.0, walls=3.0,
                about="the DECK, an orthotropic steel box 32 m wide and 4.2 m deep, falling 3 % to the south")
    for i in range(7):
        x = xs[i + 1]
        # the mast: an inverted Y over the pier, its two legs on the pier's two columns
        base = dy(x) - .2; apex = base + 36.0; tip = dy(x) + 87.0
        for sgn in (-1, 1):
            B.add(f"mast {i + 1} leg {'n' if sgn < 0 else 's'}", leg_loft([(base, x + sgn * 9.0, 0, 1.6, 1.9), (apex, x + sgn * .9, 0, 1.0, 1.6)]), "steel",
                  "the MASTS, steel, 87 m over the deck: an inverted Y over each pier" if (i == 0 and sgn < 0) else None)
        B.add(f"mast {i + 1}", leg_loft([(apex - 1.0, x, 0, 1.9, 1.7), (tip, x, 0, .9, 1.0)]), "steel")
        anc = lambda t, s, x=x, apex=apex, tip=tip: (x, apex + 6.0 + (tip - apex - 10.0) * t, s * .9)
        dxs = [sgn * (22.0 + 12.4 * k) for sgn in (-1, 1) for k in range(11)]
        L = []
        for d in dxs:
            t = .1 + .9 * (abs(d) - 22.0) / (12.4 * 10)
            ax_, ay, az = anc(t, 1)
            for s in (-1, 1): L.append([ax_, ay, s * .9, x + d, dy(x + d) - .3, s * .9])
        B.add(f"stays {i + 1}", bars(L, .16), "cable", "the STAYS: eleven pairs each way from each mast, in one plane down the deck's middle, a semi-fan" if i == 0 else None)
    B.add("deck median", sweep([[-1236.0, dy(-1236.0), 0], [1236.0, dy(1236.0), 0]], [[-1.2, 0], [1.2, 0], [1.2, .9], [-1.2, .9]], step=100.0), "white")
    B.about = ("MILLAU VIADUCT, over the Tarn valley (Michel Virlogeux engineer, Norman Foster architect; 2001-04; x along it, +x south): SOURCED -- 2,460 m "
               "long, eight spans (204, six of 342, 204 m), seven concrete piers P1-P7 of 94.5, 245.0, 221.1, 144.2, 136.4, 111.9 and 77.6 m, each "
               "parting into two columns for its top 90 m; seven steel masts 87 m over the deck, each with eleven pairs of stays in one central plane "
               "(154 in all); the deck a steel box 32.05 m wide, 4.2 m deep, falling 3.025 %; the deck up to 270 m over the Tarn, the mast tops 343 "
               "m. ESTIMATED: the piers' sections, the masts' legs, the stays' anchorages, the valley's shape between the piers (a few piers stand a "
               "little buried where the ground was eased for the walk). NOT BUILT: the deck's 20 km curve on plan, the toll plaza.")
    B.view(c=[0, 150, 0], L=2600, deck=[-1150, dy(-1150) + 1.8, 6], deck_to=[-700, dy(-700) + 40, 0], mast=[[-450, 360, 220], [-684, 300, 0]])
    B.write()


@bridge
def russky_bridge():
    """RUSSKY BRIDGE, Vladivostok (2008-12): the longest cable-stayed span in the world when built"""
    B = Bridge("bridges/russky-bridge", "Russky Bridge", "2012-today", "Russia", "",
               mats={"steel": "bridge-white", "cable": {"pattern": "materials/paint", "palette": "bridge-white"}, "concrete": {"pattern": "stone/plaster", "palette": "concrete-white", "moss": False}},
               facts={"main span": {"value": 1104, "src": "Wikipedia"}, "pylons": {"value": 320.9, "src": "Wikipedia"}})
    PX, DY, TOP, ZL = 552.0, 76.0, 320.9, 13.5
    side = [84.0, 168.0, 252.0, 324.0]; AX = PX + 390.0
    g = site(B, -AX - 220, AX + 220, banks(-AX - 10, AX + 10, DY - .3, slope=.42, margin=180), 170.0, cell=20.0,
             about="the Eastern Bosphorus strait between the Nazimov peninsula (-x) and Russky Island")
    for s in (-1, 1):
        x = s * PX
        B.add(f"pylon footing {s + 2}", box(40.0, 70.0, 9.0, [at1(x, -3.0, 0)]), "concrete")
        anc = pylon(B, f"pylon {'island' if s > 0 else 'mainland'}", x, 5.9, DY, TOP, "A", zl=30.0, leg=(12.0, 9.0), top_leg=(9.0, 12.0),
                    about="the A-shaped PYLONS, concrete, 320.9 m: the legs meeting over the deck at the top" if s > 0 else None)
        xs = [x + s * d for d in [-(16.0 + 13.3 * k) for k in range(21)] + [16.0 + 24.6 * k for k in range(21)]]
        stays(B, f"stays {s + 2}", anc, x, xs, DY, [-ZL, ZL], "fan", w=.22, about="the STAYS, fans in two planes, 168 in all" if s > 0 else None)
        for k, d in enumerate(side):
            xp = s * (PX + d)
            pier_column(B, f"side pier {s + 2} {k + 1}", xp, foot(g, xp, 4.0), DY - 3.6, "twin", w=5.0, d=5.0, gap=18.0, taper=.8, cap=(3.0, 6.0, 30.0))
        abutment(B, f"abutment {s + 2}", s * AX, s, DY - 3.6, 2 * ZL + 4, g=g, mat="concrete")
    stayed_deck(B, "deck", -AX - 40, AX + 40, lambda x: DY, 29.5, 3.3, bottom_w=12.0, about="the DECK, a streamlined steel box 29.5 m wide, 70 m over the strait")
    railing(B, "deck railing", -AX - 40, AX + 40, DY, [14.4, -14.4], "mesh", 1.3)
    B.about = ("RUSSKY BRIDGE, Vladivostok, across the Eastern Bosphorus to Russky Island (2008-12; x along it, +x to the island): SOURCED -- main span "
               "1,104 m (the longest cable-stayed span when built), 1,885.5 m long, two A-shaped pylons 320.9 m, 168 stays in two planes, the deck "
               "29.5 m wide with 70 m clearance. ESTIMATED: the side spans' piers (84 m apart), the pylons' sections and the deck's level, the stays' "
               "spacing on the deck. NOT BUILT: the interchanges at both ends (the land rises to the deck instead).")
    B.view(c=[0, 150, 0], L=2000, deck=[-AX + 30, DY + 1.8, 5], deck_to=[-PX, DY + 100, 0], pylon=[[-PX + 260, 160, 260], [-PX, 190, 0]])
    B.write()


@bridge
def erasmusbrug():
    """ERASMUSBRUG, Rotterdam (UNStudio / Ben van Berkel, 1996): 'the Swan'"""
    B = Bridge("bridges/erasmusbrug", "Erasmusbrug", "1996-today", "Netherlands", "",
               mats={"steel": "erasmus-blue", "cable": "erasmus-blue", "concrete": {"pattern": "stone/plaster", "palette": "concrete-white", "moss": False}},
               facts={"pylon": {"value": 139, "src": "Wikipedia"}, "length": {"value": 802, "src": "Wikipedia"}, "main span": {"value": 284, "src": "Wikipedia"}})
    DY, W, ZS = 14.0, 33.8, 10.2           # the deck, its width, the stays' planes: over the two box girders, the paths hang outside them
    NP, PX = -142.0, 142.0                 # the main span: the pier by the city and the pylon's foot
    HX = PX + 86.0; TX = HX + 60.0         # the bascule's hinge, on the pier behind the pylon, and its tip
    EX = TX + 45.0; NX = EX - 802.0
    g = site(B, NX - 60, EX + 60, banks(NX, EX, DY - .3, slope=.45, margin=60), 120.0, cell=6.0,
             about="the Nieuwe Maas between the city centre (north, -x) and the Kop van Zuid")
    B.add("pylon pier", box(24.0, 52.0, 6.0, [at1(PX, -3.0, 0)]), "concrete")
    B.add("bascule pier", box(20.0, 46.0, DY + 1.0, [at1(HX - 10.0, -3.0, 0)]), "concrete", "the bascule's pier: it holds the pylon's base and the backstays down, the counterweight's cellar in it")
    for name, x in (("north pier", NP), ("south pier", TX + 5.5)): B.add(name, box(10.0, 40.0, DY + 1.0, [at1(x, -3.0, 0)]), "concrete")
    # THE PYLON: (height, how far back, off the middle, half its depth along the bridge, half its breadth), a leg each side
    LEG = [(2.9, 0, 21.3, 7.5, 1.8), (DY, 3.4, 18.9, 6.8, 1.7), (80.0, 23.0, 4.25, 4.5, 2.25), (95.0, 24.0, 2.65, 4.2, 2.65), (114.0, 25.5, 1.9, 3.7, 1.9), (139.0, 26.0, 1.0, .8, 1.0)]
    def leg(y): return [interp([(s[0], s[k]) for s in LEG], y) for k in range(1, 5)]
    for s, n in ((-1, "a"), (1, "b")):
        B.add(f"pylon leg {n}", leg_loft([(y, PX + x, s * z, a, b) for y, x, z, a, b in LEG]), "steel",
              "the PYLON, 139 m, steel, 'the Swan': two legs astride the whole deck, leaning back from the river to a knee at 80 m and closing into one mast over it" if s < 0 else None)
        B.add(f"pylon base {n}", girder_loft([(PX, 6.5, s * 20.4, 4.0, 1.6), (HX - 14.0, 8.5, s * 19.6, 2.4, 1.4)]), "steel",
              "the pylon's long level base, beside the deck, back to the bascule's pier: it takes the backstays' pull" if s < 0 else None)
    for k in range(5): pier_column(B, f"approach pier {k + 1}", NP - 54.0 * (k + 1), foot(g, NP - 54.0 * (k + 1), 2.0), DY - 2.0, "single", w=4.0, d=10.0, cap=(1.2, 4.0, 24.0))
    stayed_deck(B, "deck", NX, HX - .05, lambda x: DY, W, 2.25, bottom_w=2 * ZS + 1.2, about="the deck, 33.8 m wide: roadway and tram tracks between the stays, cycle paths and footways outside them")
    stayed_deck(B, "south deck", TX + .5, EX, lambda x: DY, W, 2.0, bottom_w=26.0)
    def front(t, s):
        """a stay's hold in the pylon's front edge, t from the knee (0) to under the top (1)"""
        y = 77.0 + 48.0 * t; x, z, a, b = leg(y); return PX + x - a + .4, y, s * z
    stays(B, "forestays", front, PX, [PX - 24.0 - 15.8 * k for k in range(16)], DY, [-ZS, ZS], "harp", w=.2, deck=(NP, PX), about="sixteen pairs of FORESTAYS to the main span's girders, up the pylon's front edge from its knee")
    B.add("backstays", bars([[PX + 28.5, 114.0 + u, s * (1.3 + v), HX - 14.0 + 1.2 * u, DY - 3.6, s * (19.6 + v)] for s in (-1, 1) for u in (-.4, .4) for v in (-.35, .35)], .4), "cable",
          "two sets of four BACKSTAYS, from the pylon's back to the ends of its base, clear of the deck")
    bascule_leaf(B, "bascule", HX, TX + .4, DY, W, 2.6, open_deg=0.0, tail=0.0,
                 about="the BASCULE, a single leaf over the ships' passage, hinged at the pier behind the pylon (lowered: raised, it shows the Kop van Zuid its underside)")
    railing(B, "deck railing", NX, HX, DY, [16.5, -16.5], "iron", 1.2, mat="steel")
    railing(B, "south railing", TX + .5, EX, DY, [16.5, -16.5], "iron", 1.2, mat="steel")
    B.add("tram rails", box(EX - NX, .1, .1, [at1((NX + EX) / 2, DY, z) for z in (-1.9, -.5, .5, 1.9)]), "rail")
    B.about = ("ERASMUSBRUG, Rotterdam (UNStudio / Ben van Berkel, 1996; x along it, +x south to the Kop van Zuid): SOURCED -- 802 m long, the stayed main span "
               "284 m from a single steel pylon 139 m high ('the Swan'), light blue; 16 pairs of forestays, 2 sets of backstays; two box girders with the road and tram "
               "tracks between them, the foot and cycle paths 6.7 m out on either side, 33.8 m in all; the 89 m bascule at the south end, between the pylon and the Kop van "
               "Zuid (here 60 m of leaf and its tail in the pier). FROM PHOTOGRAPHS: the pylon's two legs astride the whole deck, the knee, its base back to the "
               "bascule's pier, where the stays hold, the hinge on the pylon's side. ESTIMATED: the measures of these, the approach spans, the deck's height (level here: "
               "the real one rises a little to the middle). NOT BUILT: the counterweight's cellar, the stairs down to the quays, the trams' wires and lamps.")
    B.view(c=[0, 40, 0], L=880, deck=[NX + 40, DY + 1.8, 6], deck_to=[PX, DY + 50, 0], pylon=[[PX - 140, 70, 160], [PX, 70, 0]])
    B.write()


# ================================================================ TRUSS
@bridge
def generic_truss():
    """a generic railway truss bridge: three Pratt through-truss spans on stone piers"""
    B = Bridge("bridges/generic-truss", "Truss bridge (generic)", "1850-today", "Anywhere", "", mats={"steel": "bridge-grey", "stone": "granite"})
    DY = 14.0; XE = [-100.0, -35.0, 35.0, 100.0]
    g = site(B, -160, 160, banks(-100, 100, DY - .3, slope=.45, margin=60), 60.0)
    truss_bridge(B, "truss", XE, DY - .45, 9.0, 3.6, "pratt", panel=6.5, through=True, deck=True, deck_w=6.4, deck_mat="timber", tracks=1,
                 g=g, pier={"kind": "masonry", "w": 4.0, "d": 9.0, "nose": 3.0},
                 about="three PRATT THROUGH TRUSSES: verticals, the diagonals falling toward each span's middle, portal bracing over the track")
    B.about = ("A TRUSS BRIDGE, generic (code/tools/archgen/bridges.py truss_bridge): three Pratt through trusses of 65-70 m on granite piers with "
               "cutwaters, a single railway track. Parameters: the stations, depth (or a function: Parker, camelback, bowstring top chords), "
               "panel length, the web pattern (pratt, howe, warren, warren-v, x, k, lattice, n), through (headroom checked: 6.5 m over a track, "
               "5 over a road) or deck, the piers (masonry, column, trestle), the deck.")
    B.view(c=[0, 12, 0], L=240, deck=[-120, DY + 1.8, 0], deck_to=[0, DY + 3, 0])
    B.write()

@bridge
def hohenzollern_bridge():
    """HOHENZOLLERNBRUCKE, Cologne (1907-11, rebuilt 1946-59): three tied arch trusses side by side, three spans"""
    B = Bridge("bridges/hohenzollern-bridge", "Hohenzollern Bridge", "1911-today", "Germany", "",
               mats={"steel": "bridge-green", "stone": "sandstone", "water": {"color": "#3d5a5c", "accent": "#344f50", "pat": "plaster"}},
               facts={"length": {"value": 409.19, "src": "Wikipedia"}})
    DY = 16.0
    spans = [118.6, 167.75, 118.6]; PW = 9.0
    x0 = -(sum(spans) + 2 * PW) / 2
    XE = [x0]
    for sp in spans: XE.append(XE[-1] + sp + (PW if len(XE) < 3 else 0))
    springs = [(XE[0], XE[0] + spans[0]), (XE[0] + spans[0] + PW, XE[0] + spans[0] + PW + spans[1]), (XE[3] - spans[2], XE[3])]
    g = site(B, x0 - 90, -x0 + 90, banks(x0, -x0, DY - .3, slope=.45, margin=80), 90.0, cell=6.0,
             about="the Rhine between the cathedral side (-x, the Altstadt) and Deutz")
    ZS = [-17.0, 0.0, 17.0]     # the three bridges' middles
    for k, zc in enumerate(ZS):
        with B.frame(0.0, zc, 0.0):
            for i, (xa, xb) in enumerate(springs):
                rise, n = (26.0, 22) if i == 1 else (19.5, 16)
                yb, yt = arch_ribs(B, f"arch {k + 1} {i + 1}", xa + .5, xb - .5, DY + .55, rise, 5.2, 1.2, 4.6, kind="truss", n=n,
                                   pattern="x", mat="steel", sizes={"chords": .9, "web": .35, "bracing": .3}, way=(DY - 1.0, DY + 6.5),
                                   about="the TIED ARCH TRUSSES, three bridges side by side, each three arches (1911, rebuilt after 1945), springing "
                                         "from the deck's ties" if (k == 0 and i == 0) else None)
                hl = []
                for j in range(1, n):
                    x = xa + .5 + (xb - xa - 1) * j / n
                    if yb(x) - DY > 1.0:
                        for sz in (-1, 1): hl.append([x, DY - .4, sz * 4.6, x, yb(x) + .2, sz * 4.6])
                B.add(f"arch {k + 1} {i + 1} hangers", bars(hl, .35), "steel")
    pier_masonry(B, "pier", [XE[0] + spans[0] + PW / 2, XE[3] - spans[2] - PW / 2], DY - 2.0, PW, 56.0, g=g, nose=6.0, mat="stone",
                 about="the river piers, stone with cutwaters")
    for s in (-1, 1): abutment(B, f"abutment {s + 2}", s * (-x0), s, DY - 2.0, 56.0, g=g, mat="stone", depth=14.0)
    deck(B, "deck", x0 - 12, -x0 + 12, DY, 54.0, depth=2.0, rail="mesh", rail_h=2.0, track_z=[z + s * 2.1 for z in ZS for s in (-1, 1)], mat="rubble",
         about="the deck: six tracks into Cologne's main station, two between the arches of each bridge, a footway either side")
    # the equestrian statues at the bridgeheads
    for s in (-1, 1):
        B.add(f"statue plinths {s + 2}", box(5.0, 3.0, 4.6, [at1(s * (-x0 + 8), DY - .65, z) for z in (-31.0, 31.0)]), "stone")
        for j, z in enumerate((-31.0, 31.0)):
            B.add(f"statue {s + 2} {j + 1}", {"type": "component", "use": "components/equestrian",
                                              "params": {"S": 1.9, "kind": "man", "seed": 7 + 3 * j + s, "pose": "enthroned", "stone": "bronze"},
                                              "at": [at1(s * (-x0 + 8), DY + 3.95, z, -Q if s > 0 else Q)]}, "steel",
                  "the four equestrian statues of the Prussian kings and emperors at the bridgeheads" if (s > 0 and j == 0) else None)
    B.last([n for n in list(B.D.build) if n.startswith("arch ")])
    B.about = ("HOHENZOLLERN BRIDGE, Cologne (1907-11; blown up 1945, rebuilt 1946-59 and widened; x along it, +x east to Deutz): SOURCED -- 409 m long, "
               "three spans of steel tied arches (118.6, 167.8 and 118.6 m), the railway into Cologne Hauptbahnhof, the equestrian statues at its ends, "
               "the love-locks on the footway fence. ESTIMATED: the arches' rise and depth, the three bridges' spacing (17 m), the deck's level, the piers. "
               "NOT BUILT: the station's approach, the 1980s fourth track bridge's details, the locks.")
    B.view(c=[0, 15, 0], L=470, deck=[x0 - 8, DY + 1.8, 25.0], deck_to=[0, DY + 10, 20])
    B.write()


@bridge
def river_kwai_bridge():
    """THE BRIDGE ON THE RIVER KWAI, Kanchanaburi (1943): curved-chord truss spans, two angular spans rebuilt after 1945"""
    B = Bridge("bridges/river-kwai-bridge", "Bridge on the River Kwai", "1943-today", "Thailand", "",
               mats={"steel": "kwai-black", "concrete": {"pattern": "stone/plaster", "palette": "gg-concrete", "moss": True},
                     "water": {"color": "#6a5d47", "accent": "#5c503d", "pat": "plaster"}})
    DY = 10.5; SP = 22.0
    kinds = ["round"] * 4 + ["angular"] * 2 + ["round"] * 5
    L = SP * len(kinds); x0 = -L / 2
    XE = [x0 + SP * i for i in range(len(kinds) + 1)]
    g = site(B, x0 - 60, -x0 + 60, banks(x0, -x0, DY - .3, slope=.45, margin=50), 60.0, cell=4.0)
    T = Lines()
    for i, k in enumerate(kinds):
        a, b = XE[i] + .5, XE[i + 1] - .5
        h = (lambda t: 2.4 + 3.4 * math.sin(math.pi * t)) if k == "round" else (lambda t: 5.2 if .2 <= t <= .8 else 5.2 * min(t, 1 - t) / .2)
        truss_span(T, a, b, 8, DY - .5, h, 2.6, "warren-v" if k == "round" else "warren", inclined=(k == "angular"), clear=4.95)   # (braced across only where the train passes under)
    T.flush(B, "trusses", {"chords": .45, "web": .22, "floor beams": .3, "bracing": .15}, "steel",
            "the TRUSS SPANS: the curved-chord ones brought from Java in 1943, the two angular ones in the middle put in by Japan after the bombing of 1945")
    bearings(B, "bearings", [(x, DY - 1.3, DY - .5, s * 2.6) for x in XE for s in (-1, 1)], w=.8, d=.8)
    for i, x in enumerate(XE[1:-1]):
        y0 = foot(g, x, 1.0)
        B.add(f"pier {i + 1}", box(2.2, 7.0, DY - 1.3 - y0 + .05, [at1(x, y0, 0)]), "concrete", "the concrete piers" if i == 0 else None)
    for s in (-1, 1): abutment(B, f"abutment {s + 2}", s * (-x0), s, DY - 1.3, 6.0, g=g, mat="concrete")
    deck(B, "deck", x0 - 6, -x0 + 6, DY, 4.6, depth=.5, rail=None, tracks=1, mat="timber", about="the track and the walkway beside it (tourists walk it between trains)")
    railing(B, "railing", x0 - 6, -x0 + 6, DY, [2.3, -2.3], "iron", 1.0)
    B.about = ("THE BRIDGE ON THE RIVER KWAI, Kanchanaburi, Thailand (the Death Railway, 1942-43, built by Allied prisoners of war and Asian labourers; "
               "x along it): WELL KNOWN -- the curved-top steel truss spans brought from Java, the two straight-sided trapezoidal spans in the middle "
               "that replaced those bombed in 1945, on concrete piers, a single metre-gauge track with a walkway. ESTIMATED: the count of spans (11), "
               "their length (22 m), the trusses' depth, the deck's height. NOT BUILT: the timber approach trestle of the first bridge.")
    B.view(c=[0, 8, 0], L=300, deck=[x0 - 4, DY + 1.8, 0], deck_to=[0, DY + 3, 0])
    B.write()


# ================================================================ CANTILEVER
@bridge
def quebec_bridge():
    """QUEBEC BRIDGE (1907-17): the longest cantilever span in the world"""
    B = Bridge("bridges/quebec-bridge", "Quebec Bridge", "1917-today", "Canada", "", mats={"steel": "bridge-grey", "stone": "granite"},
               facts={"main span": {"value": 549, "src": "Wikipedia"}, "length": {"value": 987, "src": "Wikipedia"}})
    MAIN, ARM, SUSP, ANCH, HALF = 548.6, 176.8, 195.1, 156.9, 10.0
    DY = 50.0; YB = DY - 1.5; TOP = 104.0; TIP = YB + 22.0
    XC = MAIN / 2 + HALF                         # the towers' middles
    g = site(B, -XC - ANCH - 120, XC + ANCH + 120, banks(-XC - ANCH - HALF, XC + ANCH + HALF, DY - .3, slope=.42, margin=100), 100.0, cell=12.0,
             about="the St Lawrence above Quebec City: steep banks both sides")
    T = Lines()
    for s in (-1, 1):
        cantilever_unit(T, s * XC, HALF, -s, ARM, ANCH, YB, TOP, TIP, 13.4, 6.5)   # (the arm toward the river, the anchor arm ashore)
    # the suspended span
    xa, xb = -SUSP / 2, SUSP / 2
    truss_span(T, xa - 1.0, xb + 1.0, 18, YB, lambda t: 21.0 + 12.0 * math.sin(math.pi * t), 13.4, "k", inclined=False)
    T.flush(B, "truss", {"chords": 1.5, "web": .7, "posts": 1.8, "floor beams": .8, "bracing": .5}, "steel",
            "the CANTILEVERS: K-trusses, the anchor arms ashore and the cantilever arms reaching out over the river; between them the SUSPENDED SPAN, "
            "195 m, hoisted into place in 1917 (the first fell into the river in 1916)")
    for s in (-1, 1):
        B.add(f"pier {s + 2}", prism(cutwater_plan(30.0, 36.0, 10.0, "round"), YB - 1.0 + 3.0, [at1(s * XC, -3.0, 0)]), "stone",
              "the main piers, granite, in the river" if s > 0 else None)
        abutment(B, f"anchor pier {s + 2}", s * (XC + HALF + ANCH), s, YB - 1.0, 30.0, g=g, mat="stone", depth=14.0)
    bearings(B, "bearings", [(s * XC + d, YB - 1.0, YB, z) for s in (-1, 1) for d in (-HALF, HALF) for z in (-13.4, 13.4)] +
             [(s * (XC + HALF + ANCH), YB - 1.0, YB, z) for s in (-1, 1) for z in (-13.4, 13.4)], w=3.0, d=3.0)
    deck(B, "deck", -XC - ANCH - HALF - 30, XC + ANCH + HALF + 30, DY, 26.0, depth=1.5, walks=2.0, rail="iron", tracks=1,
         about="the deck: a railway track and the road lanes")
    B.last([n for n in list(B.D.build) if n.startswith("truss ")])
    B.about = ("QUEBEC BRIDGE, over the St Lawrence above Quebec City (Phoenix Bridge Co. then St Lawrence Bridge Co., 1907-17; x along it): SOURCED -- the "
               "longest cantilever span in the world, 549 m; 987 m long; cantilever arms 177 m, the suspended span 195 m, anchor arms 157 m; two "
               "collapses in building (1907, 1916). ESTIMATED: the towers' height (104 m), the K-trusses' panels and planes, the deck's level, the "
               "piers. NOT BUILT: the approach spans, the railway's later rebuilding of the deck.")
    B.view(c=[0, 60, 0], L=1050, deck=[-XC - 150, DY + 1.8, 4], deck_to=[-XC, DY + 30, 0], tower=[[-XC + 160, 90, 140], [-XC, 70, 0]])
    B.write()


@bridge
def forth_bridge():
    """THE FORTH BRIDGE (Fowler and Baker, 1882-90)"""
    B = Bridge("bridges/forth-bridge", "Forth Bridge", "1890-today", "Scotland", "", mats={"steel": "forth-red", "stone": "granite",
               "water": {"color": "#2e5266", "accent": "#284a5c", "pat": "plaster"}},
               facts={"main spans": {"value": 521.3, "src": "Wikipedia"}, "towers": {"value": 110, "src": "Wikipedia"}, "rail": {"value": 46, "src": "Wikipedia"}})
    MAIN, ARM, SUSP = 521.2, 207.3, 106.7
    H_OUT, H_IN = 22.1, 41.15                  # the towers' half lengths at their feet (Fife, Queensferry; Inchgarvie)
    RAIL = 47.8; TOP = 110.0
    XI = 0.0; XF = H_IN + MAIN + H_OUT; XQ = -XF
    # approach viaducts: 5 spans north (Fife, +x), 10 south (Queensferry)
    XN = XF + H_OUT + ARM; XS = XQ - H_OUT - ARM
    APN, APS = XN + 5 * 51.2, XS - 10 * 51.2
    g = site(B, APS - 120, APN + 120, banks(APS, APN, RAIL - .3, slope=.42, margin=100, mid=[(XI - 80, -1.5), (XI - 55, 4.0), (XI + 55, 4.0), (XI + 80, -1.5)]), 140.0, cell=20.0,
             about="the Firth of Forth: Inchgarvie in the middle, Fife to the north (+x), South Queensferry to the south")
    T = Lines()
    for xc, h in ((XQ, H_OUT), (XI, H_IN), (XF, H_OUT)):
        forth_unit(T, xc, h, ARM, RAIL, TOP, 18.9, 5.0)
    for xa in (XQ + H_OUT + ARM, XI + H_IN + ARM):
        truss_span(T, xa - 1.0, xa + SUSP + 1.0, 8, RAIL - 2.0, lambda t: 8.5 + 6.5 * math.sin(math.pi * t), 6.0, "warren-v", inclined=False)
    T.flush(B, "cantilevers", {"tubes": 3.6, "ties": 1.2, "chords": .9, "web": .5, "floor beams": .5, "bracing": .4}, "steel",
            "the three DOUBLE CANTILEVERS, Siemens-Martin steel: the bottom members tubes 3.66 m across sweeping up from the piers to the arms' ends, the "
            "top members and ties lattice girders; the SUSPENDED SPANS of 107 m between the arms")
    # the piers: four granite caissons under each tower
    pp = [at1(xc + sx * h, -3.0, zs * 18.9) for xc, h in ((XQ, H_OUT), (XI, H_IN), (XF, H_OUT)) for sx in (-1, 1) for zs in (-1, 1)]
    B.add("piers", {"type": "column", "radius": 11.0, "height": 9.05, "sides": 20, "at": pp}, "stone", "the twelve circular granite piers, four under each tower")
    # the rail viaduct running through, and the approach viaducts on their granite piers
    B.add("internal viaduct", box(APN - APS + 40, 9.0, 4.0, [at1((APN + APS) / 2, RAIL - 5.4, 0)]), "steel", "the internal viaduct carrying the two tracks through the cantilevers")
    deck(B, "deck", APS - 20, APN + 20, RAIL, 9.0, depth=1.5, rail="iron", tracks=2, mat="rubble")
    xs = [XN + 51.2 * i for i in range(1, 5)] + [XS - 51.2 * i for i in range(1, 10)] + [XN, XS]
    for i, x in enumerate(xs):
        y0 = foot(g, x, 6.0)
        B.add(f"approach pier {i + 1}", prism([(-5, -6), (5, -6), (5, 6), (-5, 6)], RAIL - 5.4 - y0 + .05, [at1(x, y0, 0)], batter={"out": 2.0}), "stone",
              "the approach viaducts' granite piers" if i == 0 else None)
    # the arm ends rest on the end piers (Fife, Queensferry): the tip bearings
    B.last([f"cantilevers {g}" for g in ("tubes", "ties", "web", "bracing", "floor beams", "chords")])
    B.last([n for n in list(B.D.build) if n.startswith("deck")])
    B.about = ("THE FORTH BRIDGE, over the Firth of Forth (Sir John Fowler and Sir Benjamin Baker, built by William Arrol 1882-90; x along it, +x north to "
               "Fife): SOURCED -- 2,528.7 m long; two main spans of 521.3 m (1,710 ft); three double cantilevers on Fife, Inchgarvie and Queensferry, "
               "their towers 110 m (361 ft) over high water; cantilever arms of 207.3 m (680 ft) and suspended spans of 106.7 m (350 ft); the "
               "compression tubes 3.66 m (12 ft) across; the rails 47.8 m (157 ft) over high water; painted 'Forth Bridge red'. WELL KNOWN: the "
               "towers' columns leaning in from 37.8 m apart at the piers, the curved bottom tubes, the straight lattice ties; approach viaducts of "
               "granite piers. ESTIMATED: the tubes' curve, the web's layout (simplified), the approach spans (5 north, 10 south, 51.2 m). NOT "
               "BUILT: the masonry arches at the viaducts' ends, the lattice detail inside the ties.")
    B.view(c=[0, 50, 0], L=2300, deck=[XS - 300, RAIL + 1.8, 2], deck_to=[XQ, RAIL + 30, 0], tower=[[XQ + 260, 80, 230], [XQ, 60, 0]])
    B.write()


@bridge
def generic_cantilever():
    """a generic cantilever truss bridge: two balanced cantilevers and a suspended span"""
    B = Bridge("bridges/generic-cantilever", "Cantilever bridge (generic)", "1880-today", "Anywhere", "", mats={"steel": "bridge-grey", "stone": "granite"})
    MAIN, ARM, SUSP, ANCH, HALF, DY = 300.0, 100.0, 100.0, 90.0, 6.0, 30.0
    END = MAIN / 2 + 2 * HALF + ANCH
    g = site(B, -END - 80, END + 80, banks(-END, END, DY - .3, slope=.45, margin=60), 70.0, cell=8.0)
    cantilever(B, "bridge", MAIN, ARM, ANCH, SUSP, DY, 70.0, g, half=HALF, clearance=20.0)
    B.about = ("A CANTILEVER BRIDGE, generic (code/tools/archgen/bridges.py cantilever): two balanced cantilevers on river piers, their anchor arms "
               "held down ashore, 100 m arms carrying a 100 m suspended span between them (2 x arm + suspended span = the 300 m main span: "
               "checked). Parameters: main span, arm, anchor arm and suspended span lengths, tower height and block, the arms' tip depth "
               "(headroom checked), the truss planes' lean, the web patterns, the piers.")
    B.view(c=[0, 35, 0], L=700, deck=[-END + 20, DY + 1.8, 3], deck_to=[0, DY + 15, 0])
    B.write()

# ================================================================ ARCHES (steel, iron, concrete)
@bridge
def sydney_harbour_bridge():
    """SYDNEY HARBOUR BRIDGE (Dorman Long, 1924-32): a two-hinged steel through arch of 503 m"""
    B = Bridge("bridges/sydney-harbour-bridge", "Sydney Harbour Bridge", "1932-today", "Australia", "",
               mats={"steel": "sydney-grey", "stone": "granite", "water": {"color": "#2d5470", "accent": "#284c66", "pat": "plaster"}},
               facts={"span": {"value": 503, "src": "Wikipedia"}, "top": {"value": 134, "src": "Wikipedia"}, "deck width": {"value": 48.8, "src": "Wikipedia"},
                      "pylons": {"value": 89, "src": "Wikipedia"}, "length": {"value": 1149, "src": "Wikipedia"}})
    XA = 251.5; DY = 49.0; W = 48.8; ZT = 15.0; END = 574.5
    g = site(B, -END - 110, END + 110, [(-END - 110, DY - .3), (-END, DY - .3), (-300, 6.0), (-262, 4.0), (-246, -1.5), (246, -1.5), (262, 4.0),
                                         (300, 6.0), (END, DY - .3), (END + 110, DY - .3)], 260.0, cell=10.0,
             about="Sydney Harbour: Dawes Point to the south (-x), Milsons Point to the north")
    yb, yt = arch_ribs(B, "arch", -XA, XA, 34.5, 90.5, 18.0, 57.0, ZT, kind="truss", n=28, pattern="warren-v", mat="steel",
                       sizes={"chords": 2.2, "web": 1.0, "bracing": .6},
                       about="the ARCH: two steel trusses 30 m apart, the bottom chord springing from the bearing pins 503 m apart, the top chord "
                             "134 m over the water at the crown; the truss 18 m deep there and 57 m at the ends")
    H = []
    for i in range(1, 28):
        x = -XA + 2 * XA * i / 28
        a, b = sorted((yb(x), DY - .4 if yb(x) > DY else DY - 1.15))
        if b - a > 1.0:
            for s in (-1, 1): H.append([x, a, s * ZT, x, b + (.2 if yb(x) > DY else 0), s * ZT])
    B.add("hangers", bars(H, .7), "steel", "the hangers from the bottom chord to the deck's cross girders (and, near the ends, the posts up to it)")
    for s in (-1, 1):
        x0 = s * (XA - 1.0); x1 = s * (XA + 30.0)
        B.add(f"abutment tower {s + 2}", box(abs(x1 - x0), 2 * (W / 2 + 17.0), DY - 1.15 - foot(g, (x0 + x1) / 2, 15.0),
                                             [at1((x0 + x1) / 2, foot(g, (x0 + x1) / 2, 15.0), 0)]), "stone",
              "the abutment towers, granite-faced, the bearing pins on their faces and the deck on their tops" if s > 0 else None)
        xp = s * (XA + 15.0)
        for zs in (-1, 1):
            zp = zs * (W / 2 + 9.0)
            B.add(f"pylon {s + 2} {zs + 2}", leg_loft([(DY - 1.2, xp, zp, 12.5, 8.5), (82.0, xp, zp, 11.0, 7.4)]), "stone",
                  "the four PYLONS, granite on concrete, 89 m over the water: ornament more than structure" if (s > 0 and zs > 0) else None)
        B.add(f"pylon cornices {s + 2}", box(23.4, 16.2, 2.2, [at1(xp, 81.9, zs * (W / 2 + 9.0)) for zs in (-1, 1)]), "stone")
        B.add(f"pylon tops {s + 2}", box(19.0, 12.6, 5.0, [at1(xp, 84.0, zs * (W / 2 + 9.0)) for zs in (-1, 1)]), "stone")
        B.add(f"pylon windows {s + 2}", screen([(-4.0, 0), (4.0, 0), (4.0, 14.0)] + [(4.0 * math.cos(math.pi * k / 8), 14.0 + 4.0 * math.sin(math.pi * k / 8)) for k in range(1, 8)] + [(-4.0, 14.0)],
                                              .12, [at1(xp, 58.0, zs * (W / 2 + 9.0 + 7.6) + (.1 if zs > 0 else 0), 0) for zs in (-1, 1)]), "dark")
        # the approach spans: deck trusses on granite piers
        xs = sorted([x1] + [s * (XA + 30.0 + (END - XA - 30.0) * k / 5) for k in range(1, 6)])
        dy, top = truss_bridge(B, f"approach {s + 2}", xs, DY - 8.15, 7.0, 12.0, "pratt", through=False, panel=9.0, inclined=False,
                               sizes={"chords": 1.0, "web": .5, "floor beams": .6, "bracing": .3},
                               about="the approach spans, steel deck trusses on granite piers, five each side" if s > 0 else None)
        inner = [x for x in xs if abs(x) > XA + 31 and abs(x) < END - 1]
        pier_masonry(B, f"approach pier {s + 2}", inner, top, 6.0, 27.0, g=g, nose=.01, back=None, mat="stone")
        abutment(B, f"abutment {s + 2}", s * END, s, top, 27.0, g=g, mat="stone")
    deck(B, "deck", -END - 12, END + 12, DY, W, depth=1.2, walks=3.0, rail="iron", lamp=40.0,
         about="the DECK: 48.8 m wide, the widest long-span bridge -- eight road lanes and two rail tracks once, a footway and a cycleway")
    B.last([n for n in list(B.D.build) if n.startswith("arch") or n == "hangers"])
    B.about = ("SYDNEY HARBOUR BRIDGE (Dr J. J. C. Bradfield, Dorman Long and Co., 1924-32; x along it, +x north): SOURCED -- the arch's span 503 m "
               "between the bearing pins, its top 134 m over the water, the deck 48.8 m wide about 49 m up, the four granite pylons 89 m tall, "
               "1,149 m long with the approaches. WELL KNOWN: the two-hinged arch truss deepest at the ends, the hangers, the pylons over the "
               "abutment towers, the approach spans on granite piers. ESTIMATED: the bearing pins' height, the truss's panels (28), the pylons' "
               "plan and windows, the approach spans (5 each side). NOT BUILT: the rail tracks, the pylon lookout, the stairs.")
    B.view(c=[0, 50, 0], L=1250, deck=[-XA - 60, DY + 1.8, 18], deck_to=[0, DY + 30, 0], tower=[[-XA - 60, 70, 160], [-XA, 60, 0]])
    B.write()


@bridge
def garabit_viaduct():
    """GARABIT VIADUCT (Eiffel et Cie, 1880-84): a wrought-iron crescent arch carrying a lattice girder 122 m over the Truyère"""
    B = Bridge("bridges/garabit-viaduct", "Garabit Viaduct", "1884-today", "France", "",
               mats={"steel": "garabit-red", "stone": "granite", "water": {"color": "#3e5a52", "accent": "#36504a", "pat": "plaster"}},
               facts={"span": {"value": 165, "src": "Wikipedia"}, "rise": {"value": 52, "src": "Wikipedia"}, "height": {"value": 122, "src": "Wikipedia"},
                      "length": {"value": 565, "src": "Wikipedia"}})
    DY = 122.0; XA = 82.5; GH = 5.2; GZ = 2.5
    GB = DY - .45 - GH                     # the girder's bottom chord
    prof = gentle([(-420, DY - .3), (-290, DY - .3), (-200, 100.0), (-XA, 54.0), (-20, -1.5), (20, -1.5), (XA, 54.0), (200, 100.0), (290, DY - .3), (420, DY - .3)], .95)
    g = site(B, -420, 420, prof, 130.0, cell=8.0, about="the gorge of the Truyère (now the Grandval reservoir), granite slopes")
    T = Lines()
    truss_span(T, -284.0, 284.0, 104, GB, GH, GZ, "warren", through=False, inclined=False)
    T.flush(B, "girder", {"chords": .5, "web": .25, "floor beams": .3, "bracing": .2}, "steel",
            "the DECK GIRDER, a lattice box 5 m deep carrying the single track, continuous over the arch and the pylons")
    ys = GB - 52.0 - 5.0 + .05
    yb, yt = arch_ribs(B, "arch", -XA, XA, ys, 52.0, 10.0, 1.0, 3.14, kind="truss", n=20, pattern="lattice", mat="steel", z_spread=6.86,
                       sizes={"chords": .9, "web": .35, "bracing": .3},
                       about="the ARCH: a two-hinged crescent of wrought iron, 165 m span and 52 m rise, 10 m deep at the crown and pinned at the "
                             "springings, its two ribs splayed from 6.3 m apart at the crown to 20 m at the feet against the wind")
    P = Lines()
    for s in (-1, 1):
        B.add(f"springing {s + 2}", box(8.0, 26.0, ys + .4 - foot(g, s * (XA + 2.0), 4.0), [at1(s * (XA + 2.0), foot(g, s * (XA + 2.0), 4.0), 0)]), "stone",
              "the granite blocks the arch is pinned to" if s > 0 else None)
        lattice_pier(P, s * (XA + 2.0), ys + .3, GB, 7.0, 16.0, 4.0, 2 * GZ + .4)
        for x in (s * (XA + 52.0), s * (XA + 104.0), s * (XA + 156.0)):
            y0 = g(x) + 2.5
            lattice_pier(P, x, y0, GB, 4.5 + (GB - y0) * .03, 5.0 + (GB - y0) * .14, 3.5, 2 * GZ + .4)
            B.add(f"pylon plinth {abs(x):.0f} {s + 2}", box(7.0 + (GB - y0) * .03, 8.0 + (GB - y0) * .14, y0 + .05 - foot(g, x, 4.0), [at1(x, foot(g, x, 4.0), 0)]), "stone")
        x = s * XA * .5
        lattice_pier(P, x, yt(x) - .4, GB, 3.0, 2 * (3.14 + 6.86 * .25) + .6, 3.0, 2 * GZ + .4)
    P.flush(B, "pylons", {"legs": .7, "lattice": .22}, "steel", "the iron PYLONS, lattice, battered across against the wind, on granite plinths; two stand on the arch")
    for s in (-1, 1): abutment(B, f"abutment {s + 2}", s * 283.0, s, DY - .45, 6.0, g=g, mat="stone", depth=10.0)
    deck(B, "deck", -292.0, 292.0, DY, 5.0, depth=.5, rail="iron", tracks=1, mat="timber", about="the single track, 122 m over the river")
    B.last([n for n in list(B.D.build) if n.startswith("arch")] + [n for n in list(B.D.build) if n.startswith("pylons")]
           + [n for n in list(B.D.build) if n.startswith("girder")] + [n for n in list(B.D.build) if n.startswith("deck")])
    B.about = ("GARABIT VIADUCT, over the Truyère near Ruynes-en-Margeride, Cantal (Gustave Eiffel's firm, engineer Léon Boyer, 1880-84; x along it): "
               "SOURCED -- 565 m long, the rail 122 m over the river (then the highest bridge in the world), the arch's span 165 m and rise 52 m, "
               "wrought iron, painted red. WELL KNOWN: the crescent arch pinned at its feet, its ribs splayed apart toward them, the lattice deck "
               "girder, the battered lattice pylons on granite plinths, the arch carrying the girder at its crown. ESTIMATED: the ribs' depth and "
               "splay, the pylons' spacing (52 m) and number, the valley's profile. NOT BUILT: the masonry approach arches, the Grandval lake.")
    B.view(c=[0, 70, 0], L=640, deck=[-260.0, DY + 1.8, 1.0], deck_to=[0, DY + 3, 0], arch=[[-40, 60, 160], [0, 80, 0]])
    B.write()


@bridge
def generic_arch():
    """a generic concrete deck arch: two box ribs over a gorge, spandrel columns carrying the deck girder"""
    B = Bridge("bridges/generic-arch", "Arch bridge (generic)", "1900-today", "Anywhere", "", mats={"concrete": "gg-concrete"})
    DY = 50.0; SPAN = 140.0
    prof = [(-230, DY - .3), (-150, DY - .3), (-SPAN / 2, 10.0), (-25, -1.5), (25, -1.5), (SPAN / 2, 10.0), (150, DY - .3), (230, DY - .3)]
    g = site(B, -230, 230, prof, 90.0, cell=4.0)
    arch_bridge(B, "bridge", SPAN, 35.0, DY, g, kind="deck", rib="box", depth_c=2.0, depth_s=3.0, zh=4.0, ends=(-150.0, 150.0), width=12.0)
    B.about = ("AN ARCH BRIDGE, generic (code/tools/archgen/bridges.py arch_bridge): a concrete deck arch over a gorge -- two box ribs of 140 m span "
               "and 35 m rise, spandrel columns every 10 m carrying the deck girder, approach columns on the slopes. Parameters: span, rise, kind "
               "(deck, or through: a tied arch the deck hangs from, its headroom checked), ribs (box or truss), their depth at crown and feet, "
               "splay, shape (parabolic, circular), column spacing, water clearance.")
    B.view(c=[0, 30, 0], L=360, deck=[-150, DY + 1.8, 3], deck_to=[0, DY + 3, 0])
    B.write()


@bridge
def generic_through_arch():
    """a generic steel through arch (a tied arch) over a river"""
    B = Bridge("bridges/generic-through-arch", "Through arch bridge (generic)", "1880-today", "Anywhere", "", mats={"steel": "bridge-green"})
    DY = 9.0; SPAN = 110.0
    g = site(B, -140, 140, banks(-SPAN / 2 - 20, SPAN / 2 + 20, DY - .3, slope=.45, margin=50, fall=True), 50.0, cell=2.0)
    arch_bridge(B, "bridge", SPAN, 18.0, DY, g, kind="through", rib="truss", depth_c=2.6, depth_s=1.2, zh=5.0, n=18, width=9.0, mat="steel",
                rib_sizes={"chords": .7, "web": .3, "bracing": .25}, pattern="x")
    B.about = ("A THROUGH ARCH, generic (code/tools/archgen/bridges.py arch_bridge kind='through'): a 110 m steel tied arch, lattice ribs 18 m high "
               "springing from the deck's ties, hangers every panel, on two river piers.")
    B.view(c=[0, 10, 0], L=200, deck=[-80, DY + 1.8, 0], deck_to=[0, DY + 3, 0])
    B.write()

# ================================================================ VIADUCTS AND GIRDERS
@bridge
def glenfinnan_viaduct():
    """GLENFINNAN VIADUCT (Robert McAlpine, 1897-1901): 21 mass-concrete arches on a curve"""
    B = Bridge("bridges/glenfinnan-viaduct", "Glenfinnan Viaduct", "1901-today", "Scotland", "",
               mats={"stone": {"pattern": "stone/plaster", "palette": "gg-concrete", "moss": True}, "voussoir": {"pattern": "stone/plaster", "palette": "gg-concrete"}},
               facts={"arches": {"value": 21, "src": "Wikipedia"}, "span": {"value": 15.24, "src": "Wikipedia"}, "length": {"value": 380, "src": "Wikipedia"},
                      "height": {"value": 30, "src": "Wikipedia"}})
    R = 241.0; SPAN = 15.24; PIER = 2.9; DY = 30.0; W = 5.6
    S = 21 * (SPAN + PIER)
    # (the glen runs across the chord between the viaduct's ends: the ground a function of the distance along that chord)
    ex, ez = arc_point(R, S / R); mx, mz = ex / 2, ez / 2; ln = math.hypot(ex, ez); ux, uz = ex / ln, ez / ln
    prof = [(-400, DY - .3), (-ln / 2 - 1.0, DY - .3), (-ln / 2 + 30, 22.0), (-80, 8.0), (-10, .0), (40, 2.0), (110, 14.0), (ln / 2 + 1.0, DY - .3), (400, DY - .3)]
    G = lambda x, z: interp(prof, (x - mx) * ux + (z - mz) * uz)
    site(B, -90, 330, [(-90, 0), (330, 0)], 200.0, water=False, cell=4.0, zc=110.0, z_profile=lambda x, z, y: G(x, z),
         about="Glen Finnan at the head of Loch Shiel: the valley the line crosses on its curve")
    piers, joints = curved_masonry(B, "viaduct", R, [3] * 7, SPAN, PIER, DY - 7.62 - 1.0 - 1.4, DY, W, found=-2.5, kind="semicircular", G=G,
                                   mat="stone", ring=.7, paving="rubble",
                                   about="the VIADUCT in mass concrete (unreinforced: 'Concrete Bob' McAlpine), 21 semicircular arches of 15.2 m on a "
                                         "curve of 241 m radius, built in straight runs of three meeting over a pier")
    a1 = S / R
    for s, (xs_, zs_), yaw in ((-1, arc_point(R, 0.0), 0.0), (1, arc_point(R, a1), -a1)):
        B.add(f"embankment {s + 2}", box(14.0, W + 4.0, DY - .3 - 18.0, [at1(xs_ + s * 7.0 * math.cos(yaw), 18.0, zs_ - s * 7.0 * math.sin(yaw), yaw)], walked=True), "ground")
    B.about = ("GLENFINNAN VIADUCT, West Highland Line (Robert McAlpine and Sons, 1897-1901; the arc starts at the origin heading +x and bends toward "
               "+z): SOURCED -- 21 semicircular arches of 15.24 m (50 ft), 380 m long, 30 m high, mass concrete, on a curve (radius 241 m, 12 "
               "chains). WELL KNOWN: the single track, the plain parapets, the slender piers. ESTIMATED: the piers' thickness (2.9 m), the valley's "
               "profile (the deepest at the middle), the deck's width. NOT BUILT: the Glenfinnan Monument, the loch, the Jacobite train.")
    xm, zm = arc_point(R, a1 / 2)
    B.view(c=[xm, 18, zm], L=420, deck=[0.0, DY + 1.8, .0], deck_to=[*arc_point(R, .25)[:1], DY + 1.0, arc_point(R, .25)[1]],
           outside=[[xm + 260 * math.sin(a1 / 2), 40, zm - 260 * math.cos(a1 / 2)], [xm, 15, zm]])
    B.write()


@bridge
def landwasser_viaduct():
    """LANDWASSER VIADUCT (Rhaetian Railway, 1901-02): six limestone arches on a curve, straight into a tunnel in the cliff"""
    B = Bridge("bridges/landwasser-viaduct", "Landwasser Viaduct", "1902-today", "Switzerland", "",
               mats={"stone": {"pattern": "stone/ashlar", "palette": "landwasser-lime"}, "voussoir": {"pattern": "stone/ashlar", "palette": "landwasser-lime"},
                     "rock": {"pattern": "stone/rock face", "palette": "landwasser-rock"}}, stone_color="#7f7d78",
               facts={"height": {"value": 65, "src": "Wikipedia"}, "length": {"value": 136, "src": "Wikipedia"}, "span": {"value": 20, "src": "Wikipedia"}})
    R = 100.0; SPAN = 20.0; PIER = 3.0; DY = 65.0; W = 4.8
    S = 6 * (SPAN + PIER)
    # (the gorge runs across the chord between the ends; behind the start, the cliff the tunnel enters)
    ex, ez = arc_point(R, S / R); mx, mz = ex / 2, ez / 2; ln = math.hypot(ex, ez); ux, uz = ex / ln, ez / ln
    prof = [(-300, 40.0), (-ln / 2, 40.0), (-ln / 2 + 28, 8.0), (-22, -1.6), (-6, -1.6), (ln / 2 + 1.0, DY - .3), (300, DY - .3)]
    G = lambda x, z: 92.0 if x < -2.0 else interp(prof, (x - mx) * ux + (z - mz) * uz)
    site(B, -60, 200, [(-60, 0), (200, 0)], 140.0, water=True, cell=2.0, zc=60.0, z_profile=lambda x, z, y: G(x, z), name="cliff", rock=.6,
         about="the Landwasser's gorge: the bare limestone cliff (the tunnel's mouth) at the start, the river in the gorge, the slope toward Filisur")
    curved_masonry(B, "viaduct", R, [2, 2, 2], SPAN, PIER, DY - 10.0 - .8 - 1.2, DY, W, found=-2.5, kind="semicircular", G=G, mat="stone", ring=.8,
                   paving="rubble", about="the VIADUCT, six semicircular limestone arches of 20 m on piers up to 65 m tall, on a curve of 100 m radius")
    B.add("tunnel portal", box(3.0, W + 6.0, 14.0, [at1(-1.5, DY - 1.0, 0)]), "stone", "the portal of the Landwasser Tunnel, in the cliff face")
    B.add("tunnel mouth", screen([(-2.3, 0), (2.3, 0), (2.3, 4.6)] + [(2.3 * math.cos(math.pi * k / 8), 4.6 + 2.3 * math.sin(math.pi * k / 8)) for k in range(1, 8)] + [(-2.3, 4.6)],
                                 .1, [at1(.05, DY, 0, Q)]), "dark")
    B.about = ("LANDWASSER VIADUCT, Albula line of the Rhaetian Railway near Filisur, Graubünden (Müller & Zeerleder, 1901-02; the arc starts at the "
               "tunnel and bends toward +z): SOURCED -- six arches of 20 m, 136 m long, 65 m high, limestone, on a curve of 100 m radius, running "
               "straight into the Landwasser Tunnel in the cliff; metre gauge. ESTIMATED: the piers' thickness (3 m, built straight here, not "
               "battered), the gorge's shape. NOT BUILT: the piers' batter, the track, the scaffold-less steel towers it was built with.")
    xm, zm = arc_point(R, S / R / 2)
    B.view(c=[xm, 30, zm], L=200, deck=[S * .9, DY + 1.8, 50.0], deck_to=[0, DY + 3, 0],
           outside=[[xm + 150 * math.sin(S / R / 2), 40, zm - 150 * math.cos(S / R / 2)], [xm, 35, zm]],
           q=[[xm + 140 * math.sin(S / R / 2) - 14 * ux, 28, zm - 140 * math.cos(S / R / 2) - 14 * uz], [xm, 38, zm]])    # (from down the gorge, outside the curve)
    B.write()


@bridge
def europabruecke():
    """EUROPABRÜCKE (1959-63): a steel box girder on concrete piers up to 146.5 m tall over the Wipptal"""
    B = Bridge("bridges/europabruecke", "Europabrücke", "1963-today", "Austria", "", mats={"steel": "bridge-grey", "concrete": "gg-concrete"},
               facts={"main span": {"value": 198, "src": "Wikipedia"}, "height": {"value": 190, "src": "Wikipedia"}, "pier": {"value": 146.5, "src": "Wikipedia"}})
    DY = 190.0; GD = 7.7
    XE = [-388.5, -307.5, -199.5, -1.5, 106.5, 214.5, 322.5, 388.5]
    prof = gentle([(-520, DY - .3), (-392, DY - .3), (-199.5, 34.0), (-120, -1.5), (-80, -1.5), (-1.5, 34.0), (392, DY - .3), (520, DY - .3)], .95)
    g = site(B, -520, 520, prof, 150.0, cell=8.0, about="the Wipptal south of Innsbruck, the Sill at the bottom")
    GT = DY - .25
    box_girder(B, "girder", [(XE[0] - 6, GT, GD), (XE[-1] + 6, GT, GD)], 10.0, about="the GIRDER, a steel box 7.7 m deep, continuous over the six piers")
    for i, x in enumerate(XE[1:-1]):
        y0 = foot(g, x, 6.0); H = GT - GD - y0
        B.add(f"pier {i + 1}", leg_loft([(y0, x, 0, 4.5 + H * .012, 7.0 + H * .02), (GT - GD + .05, x, 0, 4.5, 7.0)]), "concrete",
              "the PIERS, hollow reinforced concrete, the tallest 146.5 m" if i == 0 else None)
    for s in (-1, 1): abutment(B, f"abutment {s + 2}", s * (388.5 - 4.0), s, GT - GD, 26.0, g=g, mat="concrete", depth=14.0)
    deck(B, "deck", XE[0] - 14, XE[-1] + 14, DY, 24.0, depth=.3, walks=1.4, rail="iron", lamp=60.0, about="the Brenner motorway, four lanes and footways")
    B.last([n for n in list(B.D.build) if n.startswith("deck")])
    B.about = ("EUROPABRÜCKE, Brenner Autobahn A13 south of Innsbruck, Tyrol (1959-63; x along it): SOURCED -- the main span 198 m, the deck 190 m over "
               "the Sill, the tallest pier 146.5 m (the tallest in Europe when built). ESTIMATED: the other spans (81 + 108 + 198 + 4 x 108 + 66, "
               "about 777 m), the girder's depth (7.7 m) and width, the piers' plan and taper, the valley's profile. NOT BUILT: the chapel by the "
               "north end, the 2020s rebuilding.")
    B.view(c=[0, 90, 0], L=900, deck=[-380, DY + 1.8, 6], deck_to=[0, DY + 3, 0])
    B.write()


@bridge
def generic_girder():
    """a generic girder viaduct: a concrete box girder over five spans on twin columns"""
    B = Bridge("bridges/generic-girder", "Girder bridge (generic)", "1950-today", "Anywhere", "", mats={"concrete": "gg-concrete"})
    DY = 12.0; XE = [-100.0, -60.0, -20.0, 20.0, 60.0, 100.0]
    g = site(B, -170, 170, banks(-100, 100, DY - .3, slope=.45, margin=70), 60.0, cell=4.0)
    girder_viaduct(B, "bridge", XE, DY, g, width=12.0, girder="box", depth=2.4, haunch=1.35, pier="twin", clearance=6.0)
    B.about = ("A GIRDER BRIDGE, generic (code/tools/archgen/bridges.py girder_viaduct): a continuous concrete box girder of five 40 m spans, "
               "haunched over twin-column piers. Parameters: the stations, the girder (box, haunched, or steel plate girders), its depth and "
               "the haunch, the deck's width; the piers' kind (single, twin, wall, hollow, split); water clearance (checked).")
    B.view(c=[0, 6, 0], L=240, deck=[-104, DY + 1.8, 3], deck_to=[0, DY + 3, 0])
    B.write()


@bridge
def generic_viaduct():
    """a generic tall viaduct: a curved masonry viaduct of nine arches over a valley, and a hollow-pier girder beside it in the docs"""
    B = Bridge("bridges/generic-viaduct", "Masonry viaduct (generic)", "1840-1930", "Europe", "", mats={"stone": "sandstone", "voussoir": "sandstone"})
    R = 160.0; SPAN = 14.0; PIER = 3.0; DY = 32.0; W = 5.5; N = 9
    S = N * (SPAN + PIER)
    ex, ez = arc_point(R, S / R); mx, mz = ex / 2, ez / 2; ln = math.hypot(ex, ez); ux, uz = ex / ln, ez / ln
    prof = [(-300, DY - .3), (-ln / 2 - 1.0, DY - .3), (-30, 4.0), (0, .0), (30, 4.0), (ln / 2 + 1.0, DY - .3), (300, DY - .3)]
    G = lambda x, z: interp(prof, (x - mx) * ux + (z - mz) * uz)
    site(B, -60, ex + 60, [(-60, 0), (ex + 60, 0)], (ez + 120) / 2, water=False, cell=3.0, zc=ez / 2, z_profile=lambda x, z, y: G(x, z))
    viaduct_arches(B, "viaduct", N, SPAN, PIER, DY, W, radius=R, per_run=3, G=G, paving="rubble",
                   about="the VIADUCT, nine semicircular arches on a curve of 160 m radius, built in straight runs of three")
    B.about = ("A MASONRY VIADUCT, generic (code/tools/archgen/bridges.py viaduct_arches): nine semicircular arches of 14 m on 3 m piers, 32 m over a "
               "valley, CURVED on plan (radius 160 m) in straight runs of three meeting over a pier. Parameters: the count, span, piers, the arch "
               "kind and rise, the deck's level and width, straight or a radius, arches a run.")
    xm, zm = arc_point(R, S / R / 2)
    B.view(c=[xm, 16, zm], L=200, deck=[0.0, DY + 1.8, .0], deck_to=[40.0, DY + 1.0, 5.0],
           q=[[xm + 110 * math.sin(S / R / 2) + 40, 28, zm - 110 * math.cos(S / R / 2)], [xm, 16, zm]])
    B.write()

# ================================================================ MOVABLE
@bridge
def magere_brug():
    """MAGERE BRUG, Amsterdam (1934, after the bridge of 1871): a white timber double bascule over the Amstel"""
    B = Bridge("bridges/magere-brug", "Magere Brug", "1934-today", "Netherlands", "",
               mats={"timber": "magere-white", "timber2": "magere-white", "rail": "magere-white", "boards": "magere-white",
                     "water": {"color": "#3c5350", "accent": "#344a48", "pat": "plaster"}})
    DY = 4.0; W = 5.6; HX = 6.0; PX = 8.0; TOP = DY + 7.5
    g = site(B, -80, 80, banks(-46, 46, DY - .3, slope=1.5, margin=34, inset=1.0, fall=True), 40.0, cell=1.0, wobble=0.0,
             about="the Amstel, between brick quays")
    for s in (-1, 1):
        bascule_leaf(B, f"leaf {s + 2}", s * HX, 0.0, DY, W, .6, tail=2.0, mat="timber", deck_mat="boards", cantilever=False, rail_mat="timber",
                     about="the two LEAVES of the double bascule, timber, hung at their tips from the balance beams" if s > 0 else None)
        B.add(f"bascule pier {s + 2}", box(4.0, W + 2.0, DY - .55 + 2.5, [at1(s * PX, -2.5, 0)]), "stone", "the bascule piers, brick and stone" if s > 0 else None)
        # the gantry over each pier and the balance beams on it
        L = []
        for z in (-(W / 2 + .3), W / 2 + .3):
            L += [[s * (PX - 1.6), DY - .6, z, s * PX, TOP, z], [s * (PX + 1.6), DY - .6, z, s * PX, TOP, z]]
        L.append([s * PX, TOP, -(W / 2 + .5), s * PX, TOP, W / 2 + .5])
        B.add(f"gantry {s + 2}", bars(L, .32, kind="beam"), "timber", "the GANTRIES over the piers, the beams' pivots on their heads" if s > 0 else None)
        bz = W / 2 - .25
        beams = [[s * .6, TOP + .3, z, s * 14.5, TOP + .3, z] for z in (-bz, bz)]
        beams += [[s * .6, TOP + .3, -bz, s * .6, TOP + .3, bz], [s * 14.5, TOP + .3, -bz, s * 14.5, TOP + .3, bz],
                  [s * .6, TOP + .3, -bz, s * 7.0, TOP + .3, bz], [s * .6, TOP + .3, bz, s * 7.0, TOP + .3, -bz]]
        B.add(f"balance beams {s + 2}", bars(beams, .36, kind="beam"), "timber", "the BALANCE BEAMS (wippen), whose back ends weigh the leaves up" if s > 0 else None)
        B.add(f"rods {s + 2}", bars([[s * .9, DY - .2, z, s * .9, TOP + .4, z] for z in (-bz, bz)], .1), "steel2")
        # the fixed spans: timber arches between brick piers
        xs = [PX + 2.0, 20.0, 30.0, 46.0]
        for k in (1, 2):
            B.add(f"pier {s + 2} {k}", box(1.4, W + .6, DY - .45 + 2.5, [at1(s * xs[k], -2.5, 0)]), "stone")
        bands = []
        for a, b in zip(xs, xs[1:]):
            a2, b2 = a + (.7 if a > PX + 2.5 else 0), b - (.7 if b < 45 else 0)
            c = (a2 + b2) / 2; hs = (b2 - a2) / 2
            ys = DY - 2.7
            intr = [(c + hs * math.cos(math.pi * t / 12), ys + 1.8 * math.sin(math.pi * t / 12)) for t in range(13)]
            band = [(x * s, y) for x, y in intr] + [(s * a2, DY - .45), (s * b2, DY - .45)]
            bands.append(band)
        for k, band in enumerate(bands):
            B.add(f"arches {s + 2} {k + 1}", screen(band if s < 0 else [(x, y) for x, y in band], .3, [at1(0, 0, W / 2), at1(0, 0, -W / 2 + .3)]), "timber",
                  "the low timber ARCHES of the fixed spans, under the deck's edges" if (s > 0 and k == 0) else None)
        B.add(f"deck {s + 2}", box(46.0 + 4.0 - PX, W, .5, [at1(s * (PX + 46.0 + 4.0) / 2, DY - .5, 0)], walked=True), "boards")
        railing(B, f"railing {s + 2}", min(s * PX, s * 50.0), max(s * PX, s * 50.0), DY, [W / 2 - .1, -W / 2 + .1], "timber", 1.0, mat="timber")
    B.last([n for n in list(B.D.build) if n.startswith("leaf")] + [n for n in list(B.D.build) if n.startswith("rods")])
    B.about = ("MAGERE BRUG, Amsterdam, over the Amstel between Kerkstraat and Nieuwe Kerkstraat (1934, replacing the timber bridge of 1871; x along "
               "it): WELL KNOWN -- a timber double-leaf bascule painted white, the leaves raised by balance beams over two gantries, low timber "
               "arches on the fixed spans, outlined in light bulbs at night. ESTIMATED: every dimension (the opening 12 m, the bridge about 100 m "
               "with its fixed spans, the deck 5.6 m wide), the gantries' form. NOT BUILT: the bulbs, the operator's hut, the hand gear.")
    B.view(c=[0, 4, 0], L=110, deck=[-36, DY + 1.8, 1], deck_to=[0, DY + 4, 0], gantry=[[-22, 9, 22], [0, 7, 0]])
    B.write()


@bridge
def aerial_lift_bridge():
    """AERIAL LIFT BRIDGE, Duluth (1905, a lift bridge since 1929-30): the span lifts between two steel towers"""
    B = Bridge("bridges/aerial-lift-bridge", "Aerial Lift Bridge", "1930-today", "United States", "", mats={"steel": "bridge-grey"},
               facts={"span": {"value": 118, "src": "Wikipedia"}, "towers": {"value": 69, "src": "Wikipedia"}, "lift": {"value": 41, "src": "Wikipedia"}})
    DY = 5.0; XT = 62.5; TOP = 69.2; ZT = 7.0
    g = site(B, -170, 170, [(-170, .3), (-150, DY - .3), (-57, DY - .3), (-56, -1.5), (56, -1.5), (57, DY - .3), (150, DY - .3), (170, .3)], 70.0, cell=2.0, wobble=0.0,
             about="the Duluth Ship Canal between its concrete walls, Lake Superior to one side")
    T = Lines()
    truss_span(T, -XT + 3.0, XT - 3.0, 14, DY - .45, lambda t: 9.0 + 3.0 * math.sin(math.pi * t), 6.2, "warren-v", inclined=True)
    T.flush(B, "lift span", {"chords": .8, "web": .45, "floor beams": .5, "bracing": .3}, "steel",
            "the LIFT SPAN, a through truss of 118 m between the towers: here down, the road on it; it rises 41 m on its cables to let ships by")
    P = Lines()
    for s in (-1, 1):
        B.add(f"canal pier {s + 2}", box(12.0, 22.0, DY - 1.6 + 6.0, [at1(s * XT, -6.0, 0)]), "concrete", "the piers in the canal walls" if s > 0 else None)
        lattice_pier(P, s * XT, DY - 1.65, TOP, 6.0, 2 * ZT + 1.0, 6.0, 2 * ZT, step=6.0, portal=DY + HEADROOM["road"] + .5)
    truss_span(P, -XT + 3.0, XT - 3.0, 16, TOP - 9.2, 9.2, ZT, "warren-v", through=False, inclined=False)
    P.flush(B, "towers", {"legs": .9, "lattice": .3, "chords": .8, "web": .45, "floor beams": .4, "bracing": .3}, "steel",
            "the two TOWERS, 69 m, steel lattice, joined by the top truss of the old aerial ferry (1905)")
    bearings(B, "bearings", [(s * (XT - 3.0), DY - 1.6, DY - .45, z) for s in (-1, 1) for z in (-6.2, 6.2)], w=1.6, d=1.6)
    B.add("sheaves", box(3.0, 2 * ZT + 1.0, 2.2, [at1(s * XT, TOP - .05, 0) for s in (-1, 1)]), "steel2", "the sheave houses on the towers' tops")
    cab = []
    for s in (-1, 1):
        for z in (-6.2, 6.2):
            cab.append([s * (XT - 3.0), DY - .45 + 9.0 - .3, z, s * (XT - 1.5), TOP + 1.0, z])
    B.add("cables", bars(cab, .25), "cable", "the lifting cables over the sheaves, the span on one side and the counterweights on the other")
    B.add("counterweight ropes", box(.3, .3, TOP + .3 - 47.0, [at1(s * XT, 47.0, z * .55) for s in (-1, 1) for z in (-6.2, 6.2)]), "cable")
    B.add("counterweights", box(3.0, 3.0, 9.0, [at1(s * XT, 38.2, z * .55) for s in (-1, 1) for z in (-6.2, 6.2)]), "concrete",
          "the concrete counterweights hanging in the towers")
    deck(B, "deck", -XT + 2.5, XT - 2.5, DY, 11.0, depth=.45, walks=1.6, rail="iron")
    for s in (-1, 1): deck(B, f"approach {s + 2}", min(s * (XT - 2.5), s * 148.0), max(s * (XT - 2.5), s * 148.0), DY, 11.0, depth=.5, walks=1.6, rail="iron")
    B.last(["counterweight ropes", "counterweights"])
    B.about = ("AERIAL LIFT BRIDGE, Duluth, Minnesota, over the ship canal to Minnesota Point (1905 as an aerial transfer bridge; rebuilt as a lift "
               "bridge 1929-30; x along it): SOURCED -- the lift span 118 m (386 ft), the towers 69 m (227 ft), the span lifting 41 m (135 ft) in "
               "about a minute. WELL KNOWN: the two steel lattice towers joined at the top, the through-truss lift span between them, the counterweights. "
               "ESTIMATED: the towers' plan, the trusses' panels, the counterweights' size. Built LOWERED: the span is not raised (the engine has "
               "no moving architecture).")
    B.view(c=[0, 30, 0], L=260, deck=[-110, DY + 1.8, 3], deck_to=[0, DY + 10, 0], tower=[[-20, 30, 60], [-XT, 40, 0]])
    B.write()


@bridge
def generic_pontoon():
    """a generic pontoon bridge: a plank road on a row of anchored boats"""
    B = Bridge("bridges/generic-pontoon", "Pontoon bridge (generic)", "-500-today", "Anywhere", "", mats={"timber": "oak-grey"})
    DY, end, W, n, gap = 1.2, 40.0, 3.6, 13, 6.0
    g = site(B, -80, 80, banks(-end, end, DY - .06, slope=.45, margin=40, fall=True), 40.0, cell=2.0, wobble=0.0)
    xs = [gap * (k - (n - 1) / 2) for k in range(n)]; half, t = .95, .07                     # (the boats, half a beam, a plank)
    keel = [(-4.9, .72), (-3.5, -.4), (3.5, -.4), (4.9, .72)]; inner = [(-4.75, .72), (-3.45, -.4 + t), (3.45, -.4 + t), (4.75, .72)]
    span = lambda prof, a, b: screen([(-z, y) for z, y in prof], b - a, [at1(x + b, 0, 0, PI / 2) for x in xs])
    B.add("boat bottoms", span(keel + inner[::-1], -half, half), "timber2", "THE BOATS, flat-bottomed, open, six metres apart and lying with the stream")
    for s, nm in ((-1, "left"), (1, "right")): B.add(f"boat sides {nm}", span(keel, *sorted((s * half, s * (half - t)))), "timber2")
    B.add("boat floors", box(2 * half - .1, 7.2, .05, [at1(x, .04, 0) for x in xs]), "boards"); B.add("boat frames", box(2 * half - .1, .1, .62, [at1(x, .09, z) for x in xs for z in (-3.2, -1.1, 1.1, 3.2)]), "timber")
    B.add("gunwales", box(.14, 9.7, .09, [at1(x + s * half, .69, 0) for x in xs for s in (-1, 1)]), "timber")
    B.add("saddles", box(.22, W + .5, .2, [at1(x + d, .76, 0) for x in xs for d in (-half, half)]), "timber", "the beams across each boat that the road lies on")
    B.add("sills", box(.5, W + .8, .5, [at1(s * (end - .6), .45, 0) for s in (-1, 1)]), "timber")
    trestle = [s * (end - 2.0) for s in (-1, 1)]; B.add("landing trestles", box(.24, W + .5, .24, [at1(x, .72, 0) for x in trestle]), "timber", "the trestles of the landing bays"); B.add("trestle legs", box(.2, .2, 2.3, [at1(x, -1.55, z) for x in trestle for z in (-1.5, 1.5)]), "timber")
    zs = [-1.5, -.75, 0, .75, 1.5]
    B.add("balks", box(2 * end, .16, .18, [at1(0, .95, z) for z in zs]), "timber", "the BALKS from boat to boat")
    B.add("road", box(2 * end + 1, W, .07, [at1(0, DY - .07, 0)], walked=True), "boards", "the CHESSES, loose planks laid across them"); B.add("ribands", box(2 * end, .12, .12, [at1(0, DY, s * (W / 2 - .1)) for s in (-1, 1)]), "timber", "the beams lashed down along both edges, which hold the planks")
    railing(B, "rail", -end, end, DY, [-W / 2 + .1, W / 2 - .1], kind="iron", h=1.0, post=3.0)
    B.add("anchor cables", bars([[x, .72, s * 4.8, x, -.6, s * (4.8 + 7)] for k, x in enumerate(xs) for s in ((-1, 1) if k % 2 == 0 else (-1,))], .06), "cable", "every boat rides to an anchor upstream (-z), every second one to another downstream")
    B.add("bollards", {"type": "column", "radius": .07, "height": .3, "sides": 8, "at": [at1(x, .68, s * 4.72) for x in xs for s in (-1, 1)]}, "timber")
    B.add("shore posts", box(.24, .24, 1.9, [at1(s * (end + 1.5), DY - .8, z) for s in (-1, 1) for z in (-2.6, 2.6)]), "timber"); B.add("shore cables", bars([[s * (end + 1.5), DY + .7, z, s * (xs[-1] + half), .74, z * 1.3] for s in (-1, 1) for z in (-2.6, 2.6)], .05), "cable")
    B.about = ("A PONTOON BRIDGE, generic (code/tools/archgen/bridge_assets.py): a road of planks 3.6 m wide laid on beams over thirteen open boats, 80 m from bank to bank, each boat anchored with its stem to the stream, a trestle bay at either shore. Armies have crossed "
               "rivers this way since the Persians at the Hellespont, and until the railways many a town on the Rhine had no other bridge; to let a ship through, a few boats were floated out of the row.")
    B.view(c=[0, 1, 0], L=100, deck=[-44, DY + 1.7, 0], deck_to=[0, DY + 1, 0])
    B.write()


@bridge
def generic_bascule():
    """a generic single-leaf trunnion bascule, built raised"""
    B = Bridge("bridges/generic-bascule", "Bascule bridge (generic)", "1890-today", "Anywhere", "", mats={"steel": "bridge-green"})
    DY = 6.0; W = 12.0
    g = site(B, -110, 110, [(-110, .3), (-92, DY - .3), (-21, DY - .3), (-20, -1.5), (20, -1.5), (21, DY - .3), (92, DY - .3), (110, .3)], 50.0, cell=2.0, wobble=0.0)
    x0, x1 = movable(B, "bridge", "bascule", 30.0, DY, width=W, open_deg=72.0, leaves=1)
    B.add("house pad", box(5.0, 5.0, .3, [at1(-22.0, DY - .3, W / 2 + 4.0)]), "concrete")
    B.add("operator's house", box(4.0, 4.0, 3.2, [at1(-22.0, DY - .05, W / 2 + 4.0)]), "plaster", "the operator's house")
    B.add("operator's roof", {"type": "roof", "form": "hip", "width": 4.6, "length": 4.6, "pitch": 30, "overhang": .0, "at": [at1(-22.0, DY + 3.15, W / 2 + 4.0)]}, "slate")
    for s, a, b in ((-1, -90.0, -15.2), (1, 15.2, 90.0)): deck(B, f"approach {s + 2}", a, b, DY, W, depth=1.2, walks=1.6, rail="iron")
    B.about = ("A BASCULE BRIDGE, generic (code/tools/archgen/bridges.py movable kind='bascule'): a single-leaf trunnion bascule of 30 m, BUILT RAISED "
               "to 72 degrees (the engine moves no architecture; open_deg=0 builds it closed) -- its tail in the pit, cantilevered from the "
               "trunnions. Parameters: span, leaves (1 or 2), opening angle, width.")
    B.view(c=[0, 8, 0], L=120, deck=[-60, DY + 1.8, 2], deck_to=[0, DY + 8, 0])
    B.write()

@bridge
def generic_swing():
    """a generic swing bridge: a through truss balanced on a pivot pier, built closed"""
    B = Bridge("bridges/generic-swing", "Swing bridge (generic)", "1870-today", "Anywhere", "", mats={"steel": "bridge-grey"})
    DY = 6.0
    g = site(B, -120, 120, [(-120, .3), (-102, DY - .3), (-41, DY - .3), (-40, -1.5), (40, -1.5), (41, DY - .3), (102, DY - .3), (120, .3)], 50.0, cell=2.0, wobble=0.0)
    x0, x1 = movable(B, "bridge", "swing", 72.0, DY, turn=0.0)
    for s, a, b in ((-1, -100.0, -36.1), (1, 36.1, 100.0)): deck(B, f"approach {s + 2}", a, b, DY, 7.4, depth=1.2, walks=1.2, rail="iron")
    B.about = ("A SWING BRIDGE, generic (code/tools/archgen/bridges.py movable kind='swing'): a 72 m through truss balanced on a pivot pier in the "
               "middle of the river, its ends on rest piers; built closed (turn=90 builds it open along the river).")
    B.view(c=[0, 6, 0], L=140, deck=[-60, DY + 1.8, 2], deck_to=[0, DY + 4, 0])
    B.write()


@bridge
def generic_lift():
    """a generic vertical-lift bridge, its span raised"""
    B = Bridge("bridges/generic-lift", "Lift bridge (generic)", "1890-today", "Anywhere", "", mats={"steel": "bridge-grey"})
    DY = 5.0; SPAN = 60.0
    g = site(B, -120, 120, [(-120, .3), (-100, DY - .3), (-31, DY - .3), (-30, -1.5), (30, -1.5), (31, DY - .3), (100, DY - .3), (120, .3)], 40.0, cell=2.0, wobble=0.0)
    x0, x1 = movable(B, "bridge", "lift", SPAN, DY, width=9.0, lift=18.0)
    for s, a, b in ((-1, -100.0, x0), (1, x1, 100.0)): deck(B, f"approach {s + 2}", a, b, DY, 9.0, depth=1.0, walks=1.4, rail="iron")
    B.about = ("A LIFT BRIDGE, generic (code/tools/archgen/bridges.py movable kind='lift'): a 60 m through-truss span between two lattice towers, "
               "built RAISED 18 m on its ropes over the sheaves, the counterweights down in the towers (lift=0 builds it down; the "
               "towers' height checked against the lift). Duluth's Aerial Lift Bridge is the large one.")
    B.view(c=[0, 15, 0], L=160, deck=[-70, DY + 1.8, 2], deck_to=[0, DY + 15, 0])
    B.write()

# ================================================================ TIMBER
@bridge
def kapellbruecke():
    """KAPELLBRÜCKE, Lucerne (1365, rebuilt after the fire of 1993): a covered timber footbridge across the Reuss, with the Wasserturm"""
    B = Bridge("bridges/kapellbruecke", "Kapellbrücke", "1365-today", "Switzerland", "",
               mats={"timber": "kapell-wood", "timber2": "kapell-wood", "boards": "kapell-wood",
                     "water": {"color": "#3b6a6a", "accent": "#335e5e", "pat": "plaster"}},
               facts={"length": {"value": 204.7, "src": "Wikipedia"}, "tower": {"value": 34.5, "src": "Wikipedia"}})
    DY = 3.4; W = 3.6
    runs = [(70.0, 0.0), (66.0, .30), (68.7, .12)]
    pts = [(-100.0, 0.0)]
    for L, yaw in runs: pts.append((pts[-1][0] + L * math.cos(yaw), pts[-1][1] - L * math.sin(yaw)))
    xe = pts[-1][0]
    wx, wz = pts[1][0] - 8.0, pts[1][1] + 12.6; DOOR = 2.0                 # the Wasserturm's middle, and the way into it
    g = site(B, -140, xe + 40, banks(-100, xe, DY - .3, slope=1.0, margin=40, inset=1.0), 70.0, cell=2.0, zc=-15.0, wobble=0.0,
             about="the Reuss where it leaves the lake")
    for i, ((L, yaw), (x0, z0), (x1, z1)) in enumerate(zip(runs, pts, pts[1:])):
        with B.frame((x0 + x1) / 2, (z0 + z1) / 2, yaw):
            B.add(f"floor {i + 1}", box(L, W, .3, [at1(0, DY - .3, 0)], walked=True), "boards", "the floor" if i == 0 else None)
            xs = [-L / 2 + 1.0 + (L - 2.0) * k / round(L / 7.5) for k in range(round(L / 7.5) + 1)]
            trestle_bents(B, f"piles {i + 1}", xs, [DY - .25] * len(xs), lambda x: -1.5, W - .4, posts=3, batter=.03, mat="timber2",
                          about="the oak piles, driven into the river's bed in bents" if i == 0 else None, post_w=.3)
            covered_house(B, f"house {i + 1}", -L / 2, L / 2, DY, W, wall_h=2.5, roof_pitch=40, open_sides=True, mat="timber", roof_mat="roof",
                          portals=(i in (0, len(runs) - 1)), posts_every=2.6, roof_over=.5, gaps=[(1, wx - x0 - L / 2 - DOOR / 2, wx - x0 - L / 2 + DOOR / 2)] if i == 0 else (),
                          about="the HOUSE: a tiled gable roof on posts over a breast-high parapet, open between (the triangular paintings in its "
                                "trusses, 17th century, mostly lost in 1993)" if i == 0 else None)
    for k, ((x, z), yaw) in enumerate(zip(pts[1:-1], [(runs[j][1] + runs[j + 1][1]) / 2 for j in range(len(runs) - 1)])):
        B.add(f"joint {k + 1}", box(W + 1.0, W, .3, [at1(x, DY - .3, z, yaw)], walked=True), "boards")
    # the Wasserturm, in the river beside the first kink, and the short roofed passage from the bridge to its door
    corner = lambda flat: flat / math.cos(math.pi / 8)                     # (an octagon's radius to its corners from that to its faces)
    A, T, TOP = 6.6, 1.5, 20.0; room = {"sides": 8, "radius": corner(A - T) + .1}
    slit = lambda x, sill: op(x, .3, sill, sill + 1.3, FLAT)
    octagon = lambda flat, h, t, y, **k: {"type": "enclosure", "plan": {"sides": 8, "radius": r4(corner(flat))}, "height": r4(h), "thickness": t, "openings": [], "at": [at1(wx, y, wz)], **k}
    B.add("wasserturm", octagon(A, 14.0, T, -2.0, faces={"3": [op(0, 1.3, DY + 2.0, DY + 4.1, FLAT, glass=False)],
                                                         **{k: [slit(0, DY + 3.4)] for k in "157"}}), "rubble",
          "the WASSERTURM, octagonal, about 1300, of rough stone: a water tower in name only -- watch tower, archive, prison")
    B.add("wasserturm upper walls", octagon(A, TOP - 12.0, T, 12.0, openings=[slit(-.3, 5.6), slit(.3, 5.6)]), "rubble")
    for name, y in (("floor", DY), ("ceiling", DY + 4.2)): B.add(f"wasserturm {name}", {"type": "prism", "plan": room, "height": .3, "at": [at1(wx, y - .3, wz)], **({"walked": True} if name == "floor" else {})}, "boards")
    B.add("wasserturm wall plate", {"type": "prism", "plan": {"sides": 8, "radius": r4(corner(A + .9))}, "height": .3, "at": [at1(wx, TOP, wz)]}, "timber")
    B.add("wasserturm timber storey", octagon(A + .8, 3.0, .25, TOP + .3), "timber", "the boarded storey under the roof, out over the walls")
    B.add("wasserturm roof", {"type": "column", "radius": r4(corner(A + 1.6)), "height": 34.5 - TOP - 3.25, "sides": 8, "taper": .08, "at": [at1(wx, TOP + 3.25, wz, math.pi / 8)]}, "roof",
          "its octagonal spire roof, 34.5 m to the top over the water")
    z0, z1 = W / 2 - .1, wz - A + .05; zc, l = (z0 + z1) / 2, z1 - z0       # (the passage, from the bridge's side to the tower's face)
    B.add("passage piles", box(.3, .3, DY + 1.25, [at1(wx + s * 1.0, -1.5, z) for s in (-1, 1) for z in (z0 + 1.2, z1 - .6)]), "timber2")
    B.add("passage floor", box(DOOR + .4, l, .3, [at1(wx, DY - .3, zc)], walked=True), "boards", "the short roofed passage from the bridge to the tower's door")
    B.add("passage walls", box(.12, l, 2.45, [at1(wx + s * (DOOR / 2 + .1), DY, zc) for s in (-1, 1)]), "timber")
    B.add("passage roof", {"type": "roof", "form": "gable", "width": DOOR + .8, "length": r4(l - .1), "pitch": 32, "overhang": .0, "at": [at1(wx, DY + 2.45, zc + .05)]}, "roof")
    B.about = ("KAPELLBRÜCKE, Lucerne (built about 1365; most of it rebuilt after the fire of 18 August 1993; x along it, kinked): SOURCED -- 204.7 m "
               "long (once 279 m), the oldest covered wooden bridge in Europe, the octagonal Wasserturm (34.5 m) in the river beside it. WELL KNOWN: "
               "the tiled roof on posts, open sides with flower boxes, the oak piles, its crossing the Reuss on a slant in three kinked runs. "
               "FROM PHOTOGRAPHS: the tower's rough stone, its boarded top storey and steep roof, the roofed passage from the bridge to its door. "
               "ESTIMATED: the runs' lengths and angles, the width (3.6 m), the tower's breadth (13.2 m) and windows, the room behind the door. "
               "NOT BUILT: the paintings, the flower boxes, the tower's upper floors.")
    B.view(c=[0, 6, -14], L=240, deck=[-98, DY + 1.7, 0], deck_to=[-40, DY + 1.7, 0], tower=[[wx - 30, 14, wz + 40], [wx, 14, wz]])
    B.write()


@bridge
def kintaikyo():
    """KINTAIKYŌ, Iwakuni (1673, rebuilt 1953): five timber arches on stone piers over the Nishiki"""
    B = Bridge("bridges/kintaikyo", "Kintaikyō", "1673-today", "Japan", "",
               mats={"timber": "kintai-wood", "timber2": "kintai-wood", "boards": "kintai-wood", "stone": "granite",
                     "water": {"color": "#3f6f73", "accent": "#376569", "pat": "plaster"}},
               facts={"length": {"value": 193.3, "src": "Wikipedia"}, "arch": {"value": 35.1, "src": "Wikipedia"}, "width": {"value": 5.0, "src": "Wikipedia"}})
    W = 5.0; DY0 = 7.0; YS = 6.4; RD = 5.3; RI = 4.6; END = 96.65; YE = 4.5
    sp, pm, _ = layout(-57.25, [35.1, 35.1, 35.1], 4.6)
    def f(x):
        for xa, xb in sp:
            if xa <= x <= xb:
                u = (x - (xa + xb) / 2) / ((xb - xa) / 2); return DY0 + RD * (1 - u * u)
        if abs(x) >= 61.85:
            t = (END - abs(x)) / (END - 61.85); return YE + (DY0 - YE) * t + 1.0 * math.sin(math.pi * t)
        return DY0
    g = site(B, -END - 50, END + 50, banks(-END, END, YE - .3, slope=.3, margin=48, inset=1.0), 70.0, cell=2.0,
             about="the Nishiki river, wide and shallow over its pebbles")
    xs = [-END + (2 * END) * k / 240 for k in range(241)]
    B.add("walk", screen([(x, f(x) - .3) for x in xs] + [(x, f(x)) for x in xs[::-1]], W, [at1(0, 0, W / 2)], walked=True), "boards",
          "the walk over the arches, rising and falling with them (stepped, on the real bridge)")
    for i, (xa, xb) in enumerate(sp):
        c = (xa + xb) / 2; h = (xb - xa) / 2
        intr = [(c + h * (k / 20 * 2 - 1), YS + RI * (1 - (k / 20 * 2 - 1) ** 2)) for k in range(21)]
        top = [(x, f(x) - .28) for x in [xb - (xb - xa) * k / 20 for k in range(21)]]
        B.add(f"arch {i + 1}", screen(intr + top, W - .3, [at1(0, 0, (W - .3) / 2)]), "timber",
              "the three ARCHES of 35.1 m: laminated timber, built without nails, on the stone piers" if i == 0 else None)
        B.add(f"arch {i + 1} beams", screen([(x, y + .02) for x, y in intr] + [(x, y + .65) for x, y in intr[::-1]], .12,
                                           [at1(0, 0, W / 2 - .02), at1(0, 0, -W / 2 + .14)]), "dark")
    for i, x in enumerate([-59.55, -19.85, 19.85, 59.55]):
        B.add(f"pier {i + 1}", prism(cutwater_plan(4.6, 12.0, 4.5, "pointed"), YS + .05 + 1.5, [at1(x, -1.5, 0)], batter={"out": .8}), "stone",
              "the stone PIERS, their cutwaters pointed both ways" if i == 0 else None)
    for s in (-1, 1):
        bx = [s * (61.85 + 1.5 + (END - 61.85 - 2.5) * k / 5) for k in range(6)]
        trestle_bents(B, f"piles {s + 2}", bx, [f(x) - .25 for x in bx], g, W - .6, posts=4, batter=.05, mat="timber2",
                      about="the end spans on timber piles" if s > 0 else None, post_w=.35)
    railing(B, "railing", -END, END, 0, [W / 2 - .1, -W / 2 + .1], "timber", 1.0, mat="timber", yfn=f)
    B.about = ("KINTAIKYŌ, Iwakuni, Yamaguchi (1673; washed away 1950, rebuilt 1953; x along it): SOURCED -- 193.3 m long, five spans, the three "
               "middle ones timber arches of 35.1 m on four stone piers, the two end spans on timber piles, about 5 m wide. WELL KNOWN: the walk "
               "rising and falling over each arch, the arches built of interlocked beams. ESTIMATED: the arches' rise (deck 5.3 m), the piers' "
               "height and plan, the end spans' piles. NOT BUILT: the copper plates and the steps on the arches, Iwakuni castle on its hill.")
    B.view(c=[0, 6, 0], L=230, deck=[-60.0, DY0 + 1.7, 1.2], deck_to=[-38, DY0 + 5, 0], low=[[-30, 2.0, 60], [0, 6, 0]])
    B.write()


@bridge
def generic_covered():
    """a generic covered bridge: a Town lattice truss in a boarded, roofed house"""
    B = Bridge("bridges/generic-covered", "Covered bridge (generic)", "1820-today", "North America", "",
               mats={"boards": "covered-red", "timber": "kapell-wood", "timber2": "kapell-wood"})
    DY = 6.0; L = 46.0
    g = site(B, -70, 70, banks(-L / 2, L / 2, DY - .3, slope=.45, margin=24, inset=1.0), 30.0, cell=1.0)
    covered(B, "bridge", L, DY, g, width=5.4, truss="lattice", walls="boards", windows=3)
    B.about = ("A COVERED BRIDGE, generic (code/tools/archgen/bridges.py covered): a 46 m Town lattice truss (Ithiel Town's patent, 1820) in a red "
               "board house with a ceiling on its ties, on stone abutments. Parameters: span, width, the truss pattern (lattice, howe, pratt, "
               "x), the walls (boards or open: Kapellbrücke), roof pitch and material, windows.")
    B.view(c=[0, 6, 0], L=80, deck=[-30, DY + 1.7, 0], deck_to=[0, DY + 1.7, 0])
    B.write()


@bridge
def generic_timber_arch():
    """a generic Japanese timber arch bridge: three arches on stone piers"""
    B = Bridge("bridges/generic-timber-arch", "Timber arch bridge (generic)", "1600-today", "Japan", "",
               mats={"timber": "kintai-wood", "timber2": "kintai-wood", "boards": "kintai-wood", "stone": "granite"})
    g = site(B, -80, 80, banks(-35.0, 35.0, 4.3, slope=.3, margin=40, inset=1.0, fall=True), 40.0, cell=1.0)
    timber_arch(B, "bridge", [18.0, 22.0, 18.0], 3.0, 4.6, 2.6, 2.8, 4.0, g, ends=(0.0, 0.0))
    B.about = ("A TIMBER ARCH BRIDGE, generic (code/tools/archgen/bridges.py timber_arch): three laminated timber arches of 18-22 m on stone piers, "
               "the walk rising over each (its slope checked: at most .62). Parameters: the arches' spans, piers, the walk's rise and the "
               "intrados', width, pile-borne end spans. Kintaikyō is the large one.")
    B.view(c=[0, 5, 0], L=90, deck=[-36, 6.5, 0], deck_to=[0, 8, 0])
    B.write()

@bridge
def generic_trestle():
    """a generic timber railway trestle over a valley"""
    B = Bridge("bridges/generic-trestle", "Trestle bridge (generic)", "1850-1930", "North America", "", mats={"timber2": "kapell-wood", "timber": "kapell-wood"})
    DY = 32.0; L = 75.0
    prof = gentle([(-160, DY - .3), (-L - 3, DY - .3), (-8, -1.5), (8, -1.5), (L + 3, DY - .3), (160, DY - .3)], .9)
    g = site(B, -160, 160, prof, 50.0, cell=2.0, about="a valley with a creek")
    trestle(B, "trestle", -L, L, DY, g, every=6.0, width=6.0, posts=4, tracks=1)
    B.about = ("A TRESTLE BRIDGE, generic (code/tools/archgen/bridges.py trestle): a timber railway trestle 150 m long and 32 m high, bents every 6 m. "
               "Parameters: the bents' spacing, width, posts, batter; the deck and its tracks.")
    B.view(c=[0, 18, 0], L=200, deck=[-80, DY + 1.8, 0], deck_to=[0, DY + 2, 0])
    B.write()

# ================================================================ MASONRY (with houses; humped)
@bridge
def ponte_vecchio():
    """PONTE VECCHIO, Florence (1345): three segmental arches carrying shops, and the Vasari Corridor over them"""
    B = Bridge("bridges/ponte-vecchio", "Ponte Vecchio", "1345-today", "Italy", "",
               mats={"stone": "sandstone", "voussoir": "sandstone", "plaster": "ochre-render", "plaster2": {"pattern": "stone/plaster", "palette": "plaster-ochre"},
                     "plaster3": {"pattern": "stone/plaster", "palette": "plaster-rose"}, "plaster4": {"pattern": "stone/plaster", "palette": "plaster-white"},
                     "plaster5": {"pattern": "stone/plaster", "palette": "carcassonne-render"}, "water": {"color": "#55705a", "accent": "#4b6450", "pat": "plaster"}},
               facts={"central span": {"value": 30, "src": "Wikipedia"}, "side spans": {"value": 27, "src": "Wikipedia"}})
    W = 18.0; DY = 10.0; RD = 3.5; PW = 6.0
    spans, rises = [27.0, 30.0, 27.0], [3.5, 4.4, 3.5]
    x0 = -(sum(spans) + 2 * PW + 6.0) / 2
    g = site(B, x0 - 50, -x0 + 50, banks(x0 + 1.0, -x0 - 1.0, DY - .3, slope=2.0, margin=48, inset=1.0, fall=True), 60.0, cell=2.0, wobble=0.0,
             about="the Arno between its embankment walls")
    sp, pm, x1, _ = masonry(B, "bridge", x0, spans, PW, RD, "segmental", rises, W, DY, found=-2.5, ends=3.0, g=g, ring=1.0, parapet=0,
                            cutwaters=dict(w=PW, nose=5.0, h=1.0), about="the BRIDGE, three segmental arches (rise 3.5-4.4 m) on two piers with cutwaters")
    # the shops: houses on both sides, hung out over the water on brackets -- each its own width, depth, height and colour
    # (the downstream row all of a height: the Vasari Corridor runs on its roofs)
    import random
    rnd = random.Random(1345)
    rows = {}
    brackets = []
    for s in (-1, 1):
        x = x0 + 1.0
        while x < x1 - 1.0:
            w = rnd.choice([3.0, 3.4, 3.8, 4.2, 4.6, 5.2])
            if x + w > x1 - 1.0: w = x1 - 1.0 - x
            if abs(x + w / 2) < 9.0:
                x = 9.0 if x < 9.0 else x + w; continue
            h = 9.05 if s > 0 else rnd.choice([5.2, 5.6, 6.4, 7.0, 7.8, 8.4])
            out = rnd.choice([1.4, 1.8, 2.0, 2.4, 2.8])
            col = rnd.choice(["plaster", "plaster2", "plaster3", "plaster4", "plaster5"])
            d = W / 2 - 3.5 + out
            rows.setdefault((r4(w - .04), h, out, col), []).append(at1(x + w / 2, DY - .05, s * (3.5 + d / 2)))
            for xb in (x + .5, x + w - .5):
                brackets.append([xb, DY - 3.0, s * (W / 2 - .1), xb, DY + .02, s * (W / 2 + out - .2)])
            x += w
    k = 0
    for (w, h, out, col), places in sorted(rows.items()):
        k += 1
        d = W / 2 - 3.5 + out
        B.add(f"shops {k}", box(w, d, h, places), col,
              "the SHOPS (goldsmiths' since 1593), houses of two and three storeys hung out over the water on wooden brackets" if k == 1 else None)
        if h < 9:
            B.add(f"shop roofs {k}", {"type": "roof", "form": "shed", "width": r4(w + .1), "length": r4(d + .3), "pitch": 14, "overhang": .0,
                                      "at": [[p[0], r4(DY - .05 + h), p[2], 0 if p[2] < 0 else math.pi] for p in places]}, "roof")
    B.add("brackets", bars(brackets, .22, kind="beam"), "timber2", "the brackets (sporti) under the shops' overhang")
    B.add("shop fronts", box(2.6, .12, 2.6, [at1(p[0], DY - .02, (-1 if p[2] < 0 else 1) * 3.5) for places in rows.values() for p in places]), "dark")
    # the Vasari Corridor along the east (downstream, +z) row's tops, on arches across the middle
    B.add("vasari corridor", box(x1 - x0 - 2.0, 3.0, 3.2, [at1((x0 + x1) / 2, DY + 9.0, 8.0)]), "plaster",
          "the VASARI CORRIDOR (1565), the Medici's covered way from the Uffizi to the Palazzo Pitti, along the shops' roofs")
    B.add("corridor roof", {"type": "roof", "form": "gable", "width": 3.4, "length": r4(x1 - x0 - 2.0), "pitch": 25, "overhang": .0, "at": [at1((x0 + x1) / 2, DY + 12.2, 8.0, Q)]}, "roof")
    B.add("corridor piers", box(.9, .9, 9.1, [at1(x, DY - .05, z) for x in (-8.0, -2.7, 2.7, 8.0) for z in (6.9, 9.1)]), "stone",
          "the corridor's piers over the middle terrace")
    B.add("corridor windows", box(.9, .1, 1.1, [at1(x0 + 4.0 + 4.0 * i, DY + 10.2, 9.53) for i in range(int((x1 - x0 - 8.0) / 4.0))]), "dark")
    railing(B, "terrace railing", -8.5, 8.5, DY, [-W / 2 + .7, W / 2 - .7], "balustrade", 1.0, mat="stone")
    B.about = ("PONTE VECCHIO, Florence, over the Arno (rebuilt 1345 after the flood of 1333; x along it, +z downstream): SOURCED -- three segmental "
               "arches, the middle one 30 m and the side ones 27 m, their rise 3.5-4.4 m. WELL KNOWN: the shops on both sides hung out over the water "
               "on brackets, the open terraces in the middle, the Vasari Corridor (1565) along the top of the downstream row. ESTIMATED: the piers "
               "(6 m), the width (18 m), the shops' sizes, heights and colours, the corridor's section. NOT BUILT: the Torre dei Mannelli, "
               "Cellini's bust, the shops' shutters.")
    B.view(c=[0, 6, 0], L=150, deck=[x0 - 4, DY + 1.7, 0], deck_to=[0, DY + 2, 0], side=[[0, 6, 110], [0, 8, 0]])
    B.write()


@bridge
def stari_most():
    """STARI MOST, Mostar (1566, rebuilt 2004): one steep limestone arch over the Neretva between two towers"""
    B = Bridge("bridges/stari-most", "Stari Most", "1566-today", "Bosnia and Herzegovina", "",
               mats={"stone": "mostar-stone", "voussoir": "mostar-stone", "paving": "mostar-stone", "water": {"color": "#2f7a6a", "accent": "#286a5c", "pat": "plaster"}},
               facts={"span": {"value": 28.7, "src": "Wikipedia"}, "height": {"value": 21, "src": "Wikipedia"}})
    SPAN = 28.7; YS = 8.3; RISE = 11.8; W = 4.55; XE = 30.0
    f = lambda x: 21.0 - 9.0 * (x / XE) ** 2          # (the hump at most .6 steep: what the access walk climbs, the real one's ribbed steps aside)
    prof = [(-110, .3), (-62, 12.5), (-XE - 1.0, 11.7), (-SPAN / 2 - .2, 8.6), (-13.0, -3.0), (13.0, -3.0), (SPAN / 2 + .2, 8.6), (XE + 1.0, 11.7), (62, 12.5), (110, .3)]
    g = site(B, -110, 110, prof, 50.0, cell=1.0, wobble=1.5, about="the Neretva's gorge, limestone cliffs, the old town on both sides")
    masonry(B, "bridge", -XE, [SPAN], [], YS, "segmental", RISE, W, f, found=-3.0, ends=XE - SPAN / 2, g=g, ring=.7, parapet=1.0, parapet_t=.35,
            about="the BRIDGE: one arch of 28.7 m springing from the cliffs, the deck humped steeply over it (ribbed steps on the real one)")
    B.add("halebija tower", box(9.0, 9.0, 20.0, [at1(-XE - 8.5, 9.0, -8.0)]), "stone", "the Halebija tower, at the west end")
    B.add("halebija roof", {"type": "roof", "form": "pyramid", "width": 10.0, "length": 10.0, "pitch": 38, "overhang": .0, "at": [at1(-XE - 8.5, 28.95, -8.0)]}, "roof")
    B.add("tara tower", prism([(6.5 * math.cos(math.pi * k / 12), 6.5 * math.sin(math.pi * k / 12)) for k in range(24)], 19.0, [at1(XE + 8.0, 9.0, 8.5)]), "stone",
          "the Tara tower, round, at the east end")
    # (the tower's body is solid masonry where it stands on the bank: two squares turned 45 degrees fill the round shell)
    B.add("tara core", box(9.0, 9.0, 18.9, [at1(XE + 8.0, 9.0, 8.5), at1(XE + 8.0, 9.0, 8.5, math.pi / 4)]), "stone")
    B.add("tara roof", {"type": "column", "radius": 6.9, "height": 6.0, "sides": 24, "taper": .05, "at": [at1(XE + 8.0, 27.95, 8.5)]}, "roof")
    B.add("tower windows", box(.8, .2, 1.2, [at1(-XE - 8.5, y, -3.45) for y in (16.0, 22.0)] + [at1(XE + 8.0, y, 2.05) for y in (16.0, 22.0)]), "dark")
    B.about = ("STARI MOST, Mostar (Mimar Hayruddin, 1557-66; destroyed 1993, rebuilt 2001-04; x along it): SOURCED -- one arch of 28.7 m, the crown "
               "about 21 m over the summer river, the Halebija and Tara towers at its ends. WELL KNOWN: the steep hump, the limestone (tenelija), "
               "the divers. ESTIMATED: the springing's height (8.3 m), the arch's rise (11.8 m), the ramps' length (the hump eased to a slope of .6), the towers' sizes and roofs, the gorge. NOT BUILT: the "
               "deck's ribbed steps, the bazaar streets.")
    B.view(c=[0, 12, 0], L=90, deck=[-XE - 4, 13.5, 0], deck_to=[0, 22.0, 0], side=[[0, 8, 70], [0, 12, 0]])
    B.write()


@bridge
def anji_bridge():
    """ANJI BRIDGE, Zhao County, Hebei (Li Chun, 595-605): the oldest open-spandrel stone arch"""
    B = Bridge("bridges/anji-bridge", "Anji Bridge (\u5b89\u6d4e\u6865)", "605-today", "China", "",
               mats={"stone": "limestone", "voussoir": "limestone", "paving": "limestone", "carved": {"pattern": "panels/balustrade", "palette": "limestone", "align": "part"},
                     "water": {"color": "#55705a", "accent": "#4b6450", "pat": "plaster"}},
               stone_color="#b9b2a0", facts={"length": {"value": 64, "src": "Wikipedia"}, "span": {"value": 37.37, "src": "Wikipedia"}, "rise": {"value": 7.3, "src": "Wikipedia"}, "width": {"value": 9, "src": "Wikipedia"}})
    SP, RI, R, W, YS, XE, RT = 37.37, 7.3, 27.27, 9.0, 1.2, 32.0, 1.03
    cy = YS + RI - R
    f = lambda x: 10.3 - 2.6 * (x / XE) ** 2                                      # (the deck, slightly humped)
    ext = lambda x: cy + math.sqrt((R + RT) ** 2 - x * x)
    g = site(B, -92, 92, banks(-XE, XE, f(XE) - .2, slope=.45, margin=60, inset=1.0), 50.0, cell=1.0, wobble=.6, about="the Xiaohe and its banks, the deck reached from the roads at both ends")
    n = 28; a0 = math.asin(SP / 2 / R)
    arc = lambda r, a, b, m: [(r * math.sin(a + (b - a) * i / m), cy + r * math.cos(a + (b - a) * i / m)) for i in range(m + 1)]
    aa = math.asin((SP / 2 + .55) / (R + RT))
    B.add("great arch", screen(arc(R, -a0, a0, n) + arc(R + RT, aa, -aa, n), W, [at1(0, 0, W / 2)]), "voussoir",
          "THE GREAT ARCH: 37.37 m across and only 7.3 m high, a flat piece of a 27.27 m circle; twenty-eight thin rings of stone side by side, tied with iron")
    small = [(10.2, 2.85, .95, 7.75), (14.35, 3.8, 1.75, 6.15)]                   # (inner and outer: from, span, rise, springing)
    def notch(x0, s, r, y, m=12):
        c = arch_curve("segmental", s, r, m); return [(x0, ext(x0) - .02), (x0, y)] + [(x0 + s / 2 + u, y + v) for u, v in c[1:-1]] + [(x0 + s, y), (x0 + s, ext(x0 + s) - .02)]
    right = []; x = 0.0
    for q in small: right += [(x + (q[0] - x) * i / 5, ext(x + (q[0] - x) * i / 5) - .02) for i in range(5)] + notch(*q); x = q[0] + q[1]
    xe = SP / 2 + .55
    right += [(xe, ext(xe) - .02), (xe, -2.5), (XE, -2.5)]
    under = [(-a, b) for a, b in right[:0:-1]] + right
    top = [(XE - 2 * XE * i / 40, f(XE - 2 * XE * i / 40) - .25) for i in range(41)]
    B.add("spandrels", screen(under + top, W, [at1(0, 0, W / 2)], walked=True), "stone",
          "the spandrels, OPENED BY FOUR SMALL ARCHES, two over each haunch: they lighten the bridge by some 700 tons and let a flood through -- a thousand years before Europe did the same; the abutments")
    for k, (x0, s, r, y) in enumerate(small):
        c = arch_curve("segmental", s, r, 12); e = arch_curve("segmental", s + 1.1, r + .45, 12)
        band = [(x0 + s / 2 + u, y + v) for u, v in c] + [(x0 + s / 2 + u, y + v + .05) for u, v in e[::-1]]
        for m, sg in enumerate((1, -1)):
            b2 = band if sg > 0 else [(-u, v) for u, v in band[::-1]]
            B.add(f"small arch ring {2 * k + m + 1}", screen(b2, .1, [at1(0, 0, W / 2 + .1), at1(0, 0, -W / 2)]), "voussoir")
    hood = arc(R + RT, -aa, aa, n) + arc(R + RT + .22, aa, -aa, n)
    B.add("hood course", screen(hood, .16, [at1(0, 0, W / 2 + .16), at1(0, 0, -W / 2)]), "stone", "the thin hood stones over the arch")
    B.add("keystone beasts", box(.7, .3, .8, [at1(0, YS + RI + .1, s * (W / 2 + .13)) for s in (-1, 1)]), "stone", "the water beast (taotie) on the keystone of each face")
    xs = [-XE + 2 * XE * i / 40 for i in range(41)]; inn = W - .7
    B.add("paving", screen([(x, f(x) - .27) for x in xs] + [(x, f(x)) for x in xs[::-1]], inn, [at1(0, 0, inn / 2)], walked=True), "paving")
    B.add("kerb", screen([(x, f(x) - .27) for x in xs] + [(x, f(x) + .06) for x in xs[::-1]], .55, [at1(0, 0, W / 2 + .12), at1(0, 0, -W / 2 + .43)]), "stone")
    m = 40; w = 2 * XE / m; zs = (W / 2 - .16, -W / 2 + .16)
    B.add("balustrade panels", {"type": "sweep", "paths": [[[r4(x), r4(f(x)), z] for x in xs] for z in zs], "profile": rect_profile(.16, .85), "step": 2.0}, "carved", "THE BALUSTRADE: carved slabs (dragons, on the best) between posts like jointed bamboo")
    ps = [at1(-XE + w * i, f(-XE + w * i) - .02, z) for i in range(m + 1) for z in zs]
    B.add("balustrade posts", box(.24, .24, 1.15, ps), "stone")
    B.add("post knobs", {"type": "dome", "radius": .13, "head": {"profile": "pointed", "spread": .9}, "at": [[q[0], r4(q[1] + 1.15), q[2], 0] for q in ps]}, "stone")
    B.about = ("ANJI BRIDGE (Zhaozhou Bridge), Zhao County, Hebei (the mason Li Chun, 595-605, under the Sui; x along it): SOURCED -- about 64 m long, 9 m wide, the arch's span 37.37 m, "
               "rise 7.3 m, radius 27.27 m, twenty-eight parallel rings of limestone joined by iron keys, two small arches in each spandrel. WELL KNOWN: the small arches' "
               "spans (3.8 and 2.85 m), the arch's 1.03 m depth, the carved balustrade. ESTIMATED: the deck's hump, the banks. NOT BUILT: the slabs' own dragons (a plain carved panel "
               "stands for them), the wheel and hoof marks shown to visitors.")
    B.view(c=[0, 6, 0], L=80, deck=[-XE - 4, f(XE) + 1.7, 0], deck_to=[0, f(0) + 1, 0], side=[[6, 5, 48], [0, 5, 0]]); B.write()


@bridge
def ponte_di_rialto():
    """PONTE DI RIALTO, Venice (Antonio da Ponte, 1588-91): one arch, three stairs, twenty-four shops"""
    B = Bridge("bridges/ponte-di-rialto", "Ponte di Rialto", "1591-today", "Italy", "",
               mats={"stone": {"pattern": "stone/ashlar fine", "palette": "istrian-stone"}, "voussoir": {"pattern": "stone/voussoirs", "palette": "istrian-stone"}, "paving": {"pattern": "floors/flagstones", "palette": "marble-grey"},
                     "rustic": {"pattern": "stone/rusticated", "palette": "istrian-stone"}, "lead": {"pattern": "roofs/sheet metal", "palette": "lead"}, "shutters": {"pattern": "timber/boards", "palette": "walnut"},
                     "plastered": {"pattern": "stone/plaster", "palette": "plaster-white"}, "water": {"color": "#3d7268", "accent": "#33635a", "pat": "plaster"}, "ground": {"pattern": "floors/flagstones", "palette": "granite"}},
               stone_color="#ded9cc", facts={"span": {"value": 28, "src": "it.wikipedia"}, "arch height": {"value": 7.5, "src": "it.wikipedia"}, "length": {"value": 48, "src": "it.wikipedia"}, "width": {"value": 22, "src": "it.wikipedia"}, "shops": {"value": 24, "src": "it.wikipedia"}})
    SP, W, XE, XT, Y0, YT = 28.0, 22.0, 24.0, 3.7, 1.3, 9.1
    N = 48; ris = (YT - Y0) / N; run = (XE - XT) / N
    line = lambda x: YT if abs(x) <= XT else max(Y0, YT - (abs(x) - XT) * (YT - Y0) / (XE - XT))
    g = site(B, -52, 52, [(-52, .3), (-40, Y0), (-SP / 2 - .6, Y0), (-SP / 2 - .2, -2.0), (SP / 2 + .2, -2.0), (SP / 2 + .6, Y0), (40, Y0), (52, .3)], 36.0, cell=.5, wobble=0.0, about="the Grand Canal between its paved quays (the Riva del Vin and the Riva del Ferro)")
    curve = arch_curve("segmental", SP, 7.4, 28); ys = .1
    body = [(-XE, -2.5), (-SP / 2, -2.5), (-SP / 2, ys)] + [(u, ys + v) for u, v in curve[1:-1]] + [(SP / 2, ys), (SP / 2, -2.5), (XE, -2.5), (XE, Y0 - .3), (XT, YT - .3), (-XT, YT - .3), (-XE, Y0 - .3)]
    B.add("bridge", screen(body, W, [at1(0, 0, W / 2)], walked=True), "stone", "THE BRIDGE: a single arch of 28 m, 7.5 m high in the middle so that a galley could pass, on twelve thousand elm piles")
    ring = [(u, ys + v) for u, v in curve] + [(u * 1.075, ys + v + .95) for u, v in curve[::-1]]
    B.add("arch ring", screen(ring, .14, [at1(0, 0, W / 2 + .14), at1(0, 0, -W / 2)]), "voussoir")
    C, SH, L_ = 6.4, 4.5, 3.3                                                     # the lanes: the middle stair, the shops, the outer stairs (6.4 + 2 x 4.5 + 2 x 3.3 = 22)
    zs = C / 2 + SH / 2; zl = C / 2 + SH + L_ / 2 - .15
    B.add("crown floor", box(2 * XT + .1, W - .4, .32, [at1(0, YT - .32, 0)], walked=True), "paving", "the platform at the crown, crossing from lane to lane under the portico")
    for i, s in enumerate((-1, 1)):
        for j, (z, w) in enumerate(((0, C), (zl, L_ - .3), (-zl, L_ - .3))):
            B.add(f"stairs {2 * i + 1 + 6 * j}", {**flight((s * XE, z), (-s, 0), w, Y0, YT, run=r4(run), rise=ris), "soffit": .32}, "paving", "THE THREE STAIRS: a broad one between the shops, a narrow one along each balustrade" if i + j == 0 else None)
    # the shops
    k = 0; bays = [XT + .35 + 3.2 * (i + .5) for i in range(6)]; H = 3.5; DN = 1.0
    for x in bays:
        k += 1; y = line(x); op = {"at": 0, "width": 1.9, "sill": DN + .02, "springing": DN + 2.1, "head": {"profile": "semicircular"}}
        B.add(f"shops {k}", {"type": "enclosure", "plan": {"rect": [3.2, SH]}, "thickness": .35, "height": r4(H + DN), "glass": False, "openings": [], "faces": {"0": [op], "2": [op]},
                             "at": [at1(sx * x, y - DN, sz * zs) for sx in (-1, 1) for sz in (-1, 1)]}, "rustic", "THE TWENTY-FOUR SHOPS, six on each side of each ramp, three metres wide, open to the middle stair and to the outer one through rusticated arches" if k == 1 else None)
        B.add(f"shop floors {k}", box(2.6, SH, .3, [at1(sx * x, y - .28, sz * zs) for sx in (-1, 1) for sz in (-1, 1)], walked=True), "paving")
        B.add(f"shop counters {k}", box(.5, SH - 1.6, .95, [at1(sx * (x + 1.0), y, sz * zs) for sx in (-1, 1) for sz in (-1, 1)]), "shutters", "a counter in each" if k == 1 else None)
        B.add(f"shop shelves {k}", box(.3, SH - 1.4, 2.4, [at1(sx * (x - 1.08), y, sz * zs) for sx in (-1, 1) for sz in (-1, 1)]), "shutters")
        B.add(f"shop pilasters {k}", box(.36, .16, H, [at1(sx * (x + d), y - .02, sz * zs + e * (SH / 2 + .06)) for sx in (-1, 1) for sz in (-1, 1) for d in (-1.4, 1.4) for e in (-1, 1)]), "stone")
    sl = (YT - Y0) / (XE - XT); xa, xb = XT + .35, XT + .35 + 19.2
    low = []
    for x in bays: y = line(x) + H - .02; low += [(x - 1.6, y), (x + 1.6, y)]
    lid = lambda x: YT - (x - XT) * sl + H + 1.6 * sl
    fascia = [(a, b) for a, b in low] + [(xb, lid(xb)), (xa, lid(xa))]
    fl = [(-a, b) for a, b in fascia[::-1]]
    zf = [sz * zs + e * (SH / 2 - .02) + .18 for sz in (-1, 1) for e in (-1, 1)]
    B.add("shop fascias", screen(fascia, .36, [at1(0, 0, z) for z in zf]), "stone", "the wall over the shops, its top along the ramp")
    B.add("shop fascias west", screen(fl, .36, [at1(0, 0, z) for z in zf]), "stone")
    ends = lambda y_off, x1=xa - .02, x2=xb + .25: [[[r4(s * x1), r4(lid(x1) + y_off), r4(sz * zs)], [r4(s * x2), r4(lid(x2) + y_off), r4(sz * zs)]] for s in (-1, 1) for sz in (-1, 1)]
    B.add("shop cornices", {"type": "sweep", "paths": ends(-.02), "profile": rect_profile(SH + .75, .3), "step": 30.0}, "stone", "the cornice climbing with the stairs")
    B.add("shop roofs", {"type": "sweep", "paths": ends(.26), "profile": [[-SH / 2 - .3, 0], [SH / 2 + .3, 0], [0, 1.15]], "step": 30.0}, "lead", "the lead roofs")
    # the portico at the crown
    PH = 7.0; xp = 3.95
    arc = arch_curve("semicircular", 4.4, None, 18); ya = YT + 3.4
    por = [(-xp, YT - .1), (-2.2, YT - .1), (-2.2, ya)] + [(u, ya + v) for u, v in arc[1:-1]] + [(2.2, ya), (2.2, YT - .1), (xp, YT - .1), (xp, YT + PH), (-xp, YT + PH)]
    B.add("portico", screen(por, SH, [at1(0, 0, sz * zs + SH / 2) for sz in (-1, 1)]), "rustic", "THE PORTICO at the crown: a great arch in each row, through which the three stairs meet")
    pr = [(u, ya + v) for u, v in arc] + [(u * 1.24, ya + v * 1.24) for u, v in arc[::-1]]
    fz = [sz * zs + e for sz in (-1, 1) for e in (SH / 2 + .1, -SH / 2)]
    B.add("portico arch rings", screen(pr, .1, [at1(0, 0, z) for z in fz]), "voussoir")
    B.add("portico keystones", box(.6, .26, .95, [at1(0, ya + 2.1, sz * zs + e * (SH / 2 + .08)) for sz in (-1, 1) for e in (-1, 1)]), "stone")
    B.add("portico pilasters", box(.7, .2, PH - .1, [at1(sx * 3.45, YT - .05, sz * zs + e * (SH / 2 + .07)) for sx in (-1, 1) for sz in (-1, 1) for e in (-1, 1)]), "stone")
    B.add("portico cornice", box(2 * xp + .9, SH + .9, .45, [at1(0, YT + PH, sz * zs) for sz in (-1, 1)]), "stone")
    B.add("portico pediments", {"type": "sweep", "paths": [[[0, r4(YT + PH + .43), r4(sz * zs - SH / 2 - .25)], [0, r4(YT + PH + .43), r4(sz * zs + SH / 2 + .25)]] for sz in (-1, 1)], "profile": [[-xp - .2, 0], [xp + .2, 0], [0, 2.0]], "step": 30.0}, "stone")
    B.add("portico roofs", {"type": "sweep", "paths": [[[0, r4(YT + PH + .46), r4(sz * zs - SH / 2 - .45)], [0, r4(YT + PH + .46), r4(sz * zs + SH / 2 + .45)]] for sz in (-1, 1)], "profile": [[-xp - .45, 0], [-xp - .1, 0], [0, 2.02], [xp + .1, 0], [xp + .45, 0], [0, 2.3]], "step": 30.0}, "lead")
    # the balustrades over the water, their cornice on consoles
    yf = lambda x: line(x)
    railing(B, "balustrade", -XE + .3, XE - .3, 0, [W / 2 - .2, -W / 2 + .2], "balustrade", 1.05, mat="stone", yfn=lambda x: line(x) + .12)
    knots = [-XE, -XT, XT, XE]
    B.add("balustrade kerb", {"type": "sweep", "paths": [[[x, r4(line(x) - .3), s * (W / 2 - .08)] for x in knots] for s in (-1, 1)], "profile": rect_profile(.75, .43), "step": 1.0}, "stone", "the cornice under the balustrades")
    B.add("balustrade dies", box(.5, .5, 1.25, [at1(x, line(x) - .1, s * (W / 2 - .2)) for x in (-XE + .3, -17.4, -10.6, -XT, XT, 10.6, 17.4, XE - .3) for s in (-1, 1)]), "stone")
    cs = [x for i in range(48) for x in [-XE + .5 + i * (2 * XE - 1) / 47] if line(x) - 1.0 > ys + 0]
    B.last(["balustrade balusters", "balustrade rail"])
    B.add("consoles", box(.26, .42, .4, [at1(x, line(x) - .68 - (.09 if abs(x) > XT else 0), s * (W / 2 + .16)) for x in cs for s in (-1, 1)]), "stone")
    # the reliefs in the spandrels: the Annunciation on the south face, St Mark and St Theodore on the north
    for i, (x, z, d) in enumerate(((-10.2, 1, dict(kind="man", pose="blessing", wings="raised")), (10.2, 1, dict(kind="woman", pose="prayer")), (-10.2, -1, dict(kind="man", pose="orator", hold={"R": "items/tools/book"})), (10.2, -1, dict(kind="man", pose="stand", hold={"R": "items/weapons/spear"})))):
        B.D.add(f"relief {i + 1}", statue((x, 3.55 + .35, z * (W / 2 + .3)), style="roman", stone="marble", scale=1.05, seed=1588 + i, face=FACE_PZ if z > 0 else FACE_NZ, **d),
                "THE ANNUNCIATION (Agostino Rubini) on the south face: Gabriel left, Mary right, the dove at the keystone; St Mark and St Theodore on the north" if i == 0 else None); B.mat[f"relief {i + 1}"] = "stone"
    B.add("relief corbels", box(1.3, .95, .35, [at1(x, 3.55, z * (W / 2 + .2)) for x in (-10.2, 10.2) for z in (-1, 1)]), "stone")
    B.add("relief panels", box(1.9, .1, 2.6, [at1(x, 3.7, z * (W / 2 + .04)) for x in (-10.2, 10.2) for z in (-1, 1)]), "plastered")
    B.add("keystone dove", box(.8, .3, 1.0, [at1(0, ys + 7.3, s * (W / 2 + .1)) for s in (-1, 1)]), "stone")
    B.about = ("PONTE DI RIALTO, Venice (Antonio da Ponte, 1588-91; x along it, +x west to San Polo and the market, +z south): SOURCED (it.wikipedia) -- one arch of 28 m, 7.5 m high, 48 m long, 22 m wide, "
               "twenty-four shops, six a side on each ramp, three metres wide; the Annunciation on the south face. WELL KNOWN: the three stairs, the rusticated shop arches under climbing lead roofs, the portico "
               "with its two great arches and pediments, the balustrades. ESTIMATED: the lanes' widths (6.4 and 3.3 m), the shops' depth and height, the portico's height, the stairs' count (48 a side; the real "
               "ones broken by landings). The reliefs are figures on corbels. NOT BUILT: the houses at both ends, the shops' shutters and wares.")
    B.view(c=[0, 6, 0], L=70, deck=[-26, 3.0, 0], deck_to=[0, 11, 0], side=[[8, 5, 48], [0, 7, 0]]); B.write()


@bridge
def ponte_sant_angelo():
    """PONTE SANT'ANGELO, Rome (Hadrian's Pons Aelius, 134): the way to his mausoleum, Bernini's angels on its parapets"""
    B = Bridge("bridges/ponte-sant-angelo", "Ponte Sant'Angelo", "134-today", "Italy", "",
               mats={"stone": {"pattern": "stone/ashlar", "palette": "travertine"}, "voussoir": "travertine", "paving": {"pattern": "floors/sampietrini", "palette": "granite"}, "marble": {"pattern": "stone/marble", "palette": "statuary-white"},
                     "water": {"color": "#5d6a4a", "accent": "#525f41", "pat": "plaster"}},
               stone_color="#cfc5ae", facts={"length": {"value": 135, "src": "Wikipedia"}, "completed": {"value": 134, "src": "Wikipedia"}, "angels": {"value": 10, "src": "Wikipedia"}})
    SPAN, PW, YS, DY, W = 18.39, 7.3, 2.6, 13.4, 10.9
    ends = (135 - 5 * SPAN - 4 * PW) / 2; X0 = -67.5
    g = site(B, X0 - 60, -X0 + 60, banks(X0, -X0, DY - .2, slope=2.0, margin=58, inset=ends - 1.0, fall=True), 46.0, cell=1.0, wobble=0.0, about="the Tiber between its embankments (the Lungotevere, 1892)")
    sp, pm, x1, cr = masonry(B, "bridge", X0, [SPAN] * 5, [PW] * 4, YS, "semicircular", None, W, DY, found=-2.5, ends=ends, g=g, ring=1.15, parapet=0, cutwaters=dict(w=PW - 1.2, nose=3.6, h=3.4, back="round"),
                             about="THE BRIDGE: five round arches of 18.39 m, the middle three Hadrian's own (134), the outer two of 1892 where his ramps stood")
    B.add("pier niches", box(2.0, .5, 4.6, [at1(x, YS + 4.4, s * (W / 2 + .1)) for x in pm for s in (-1, 1)]), "stone", "the shallow piers standing up from the cutwaters to the parapet")
    B.add("string course", box(x1 - X0, .35, .45, [at1(0, DY - .5, s * (W / 2 + .1)) for s in (-1, 1)]), "stone")
    # the parapet: travertine dies and plinth with iron grilles between, the angels' pedestals over the piers and the crowns
    zp = W / 2 - .3; stops = sorted([X0 + 3.0, -X0 - 3.0] + [-41.1, -20.55, 0, 20.55, 41.1])
    B.add("parapet plinth", box(x1 - X0, .55, .35, [at1(0, DY - .02, s * zp) for s in (-1, 1)]), "stone")
    B.add("pedestals", box(1.5, 1.35, 2.1, [at1(x, DY - .02, s * zp) for x in stops for s in (-1, 1)]), "marble", "THE PEDESTALS, white marble with a grey panel, over each arch")
    B.add("pedestal cornices", box(1.75, 1.6, .22, [at1(x, DY + 2.06, s * zp) for x in stops for s in (-1, 1)]), "marble")
    dies, bays, bl = [], [], []
    for a, b in zip(stops, stops[1:]):
        n = 4; q = (b - a - 1.5) / n
        for i in range(1, n): dies.append(a + .75 + q * i)
        for i in range(n):
            xa, xb = a + .75 + q * i + (.35 if i else 0), a + .75 + q * (i + 1) - (.35 if i < n - 1 else 0)
            bays += [[xa, DY + h, s * zp, xb, DY + h, s * zp] for s in (-1, 1) for h in (.42, 1.28)]
            m = max(2, int((xb - xa) / .28)); xx = [xa + (xb - xa) * j / m for j in range(m + 1)]
            bl += [[u, DY + .42, s * zp, v, DY + 1.28, s * zp] for u, v in zip(xx, xx[1:]) for s in (-1, 1)] + [[v, DY + .42, s * zp, u, DY + 1.28, s * zp] for u, v in zip(xx, xx[1:]) for s in (-1, 1)]
    B.add("parapet dies", box(.7, .5, 1.15, [at1(x, DY + .3, s * zp) for x in dies for s in (-1, 1)]), "stone")
    B.add("parapet coping", box(.85, .62, .14, [at1(x, DY + 1.43, s * zp) for x in dies for s in (-1, 1)]), "stone")
    B.add("grille rails", bars(bays, .07), "rail", "the iron grilles between, that the water be seen from the bridge (Bernini's wish)"); B.add("grilles", bars(bl, .035), "rail")
    yt = DY + 2.28; names = [("the Column", "the Scourges"), ("the Crown of Thorns", "the Sudarium"), ("the Garment and Dice", "the Nails"), ("the Cross", "the Superscription"), ("the Sponge", "the Lance")]
    for s, nm, h, sd in ((-1, "St Peter", "items/tools/book", 1), (1, "St Paul", "items/weapons/sword", 2)):
        B.D.add(nm, statue((stops[0], yt, -s * zp), kind="man", pose="stand", style="roman", stone="marble", scale=1.5, seed=sd, face=math.pi, hold={"R": h}), f"{nm}, at the city's end of the bridge"); B.mat[nm] = "marble"
    # (the angels: x from the city; the first of each pair on the walker's left, -z)
    AX = [stops[1], stops[2], stops[3], stops[4], stops[5]]
    for i, (pair, x) in enumerate(zip(names, AX)):
        for s, what in zip((-1, 1), pair):
            B.D.add(f"angel {what.replace('the ', '')}", statue((x, yt + .35, s * zp), kind="woman", pose=("offering", "contrapposto", "blessing", "prayer")[(i + (s > 0)) % 4], style="roman", stone="marble", scale=1.6, seed=1669 + 2 * i + (s > 0), wings="raised",
                    face=FACE_NZ if s > 0 else FACE_PZ, **({"hold": {"R": "items/weapons/spear"}} if what == "the Lance" else {})),
                    f"the angel with {what}" + (" -- BERNINI'S TEN ANGELS (1668-71) carry the instruments of the Passion" if i == 0 and s < 0 else "")); B.mat[f"angel {what.replace('the ', '')}"] = "marble"
    B.add("angel clouds", {"type": "dome", "radius": .72, "head": {"profile": "segmental", "rise": .42}, "at": [at1(x, yt - .03, s * zp) for x in AX for s in (-1, 1)]}, "marble", "the clouds they stand on")
    Z = lambda s, o=0: s * zp + o
    B.add("instrument column", {"type": "column", "radius": .17, "height": 1.9, "sides": 12, "taper": .85, "at": [at1(AX[0] + .62, yt, Z(-1))]}, "marble", "the instruments, in marble beside each angel: the column")
    B.add("instrument staves", bars([[AX[3] + .62, yt, Z(-1), AX[3] + .75, yt + 4.0, Z(-1)], [AX[3] + .05, yt + 3.0, Z(-1), AX[3] + 1.4, yt + 2.96, Z(-1)], [AX[4] + .62, yt, Z(-1), AX[4] + .7, yt + 3.9, Z(-1)], [AX[0] + .6, yt, Z(1), AX[0] + .7, yt + 1.7, Z(1)]], .13), "marble", "the cross, the sponge's reed, the scourge")
    B.add("instrument tablets", box(.75, .08, .5, [at1(AX[3] + .62, yt + 1.9, Z(1))]), "marble", "INRI"); B.add("instrument tablet post", box(.1, .1, 1.95, [at1(AX[3] + .62, yt, Z(1))]), "marble")
    B.last(["instrument tablets"])
    B.add("instrument sponge", {"type": "dome", "radius": .17, "at": [at1(AX[4] + .7, yt + 3.6, Z(-1))]}, "marble")
    B.about = ("PONTE SANT'ANGELO, Rome (the Pons Aelius of the emperor Hadrian, finished 134; x along it, +x to the Castel Sant'Angelo, -x to the city; +z downstream): SOURCED -- 135 m long, five arches, three of them "
               "Roman, the outer two rebuilt in 1892; the statues of Peter and Paul (1535) at the city's end, ten angels with the instruments of the Passion to Bernini's design (1668-71). WELL KNOWN: the 18.39 m spans, the angels' order. "
               "ESTIMATED: the piers (7.3 m), the springing and the deck's height, the width (10.9 m), the parapet's bays. The angels are the figure kit's, their instruments simplified (no crown, nails, garment or sudarium in their hands). NOT BUILT: the inscriptions, the castle (an asset of its own to come).")
    B.view(c=[0, 8, 0], L=170, deck=[X0 - 3, DY + 1.7, 0], deck_to=[0, DY + 3, 0], side=[[20, 9, 90], [0, 9, 0]]); B.write()


if __name__ == "__main__":
    ensure_setup()
    want = sys.argv[1:]
    for k, fn in BRIDGES.items():
        if not want or any(w in k for w in want): fn()
