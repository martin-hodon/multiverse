# MORE FAMOUS BRIDGES (2026-12-26), on code/tools/archgen/bridges.py like bridge_assets.py: the long suspension bridges and
# the cable-stayed ones from two tables, the half-through arches from one function (half_through), and the ones with a
# form of their own by hand.
#     python3 code/tools/archgen/bridges_more.py                 # every bridge
#     python3 code/tools/archgen/bridges_more.py tsing alamillo  # those whose name holds one of these words
# SOURCED numbers are the infoboxes of Wikipedia's articles (read 2026-12-26: spans, heights, widths, clearances); what a
# table row calls `est` was set from proportions and photographs, and each asset's _about says so.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridges import *

BRIDGES = {}
def bridge(fn): BRIDGES[fn.__name__.replace("_", "-")] = fn; return fn
W_ = lambda v: {"value": v, "src": "Wikipedia"}
SEA = {"color": "#2a5a78", "accent": "#255070", "pat": "plaster"}
paint = lambda p: {"pattern": "materials/paint", "palette": p}
RED = ["#b5322a", "#a32c25", "#c23b32", "#8a241f"]; YELLOW = ["#d8a21c", "#c89417", "#e4b23a", "#a87c14"]
IVORY = ["#d9d4c2", "#cdc8b6", "#e4dfce", "#b9b4a2"]; BLUEGREY = ["#7f93a3", "#748897", "#8c9fae", "#657886"]


def shore(B, xl, xr, dy, zh, margin, slope=.42, about=None, cell=None, **kw):
    """the banks up to the deck at both ends, over water"""
    return site(B, xl - margin - 20, xr + margin + 20, banks(xl, xr, dy - .3, slope=slope, margin=margin, **kw), zh, about=about,
                cell=cell or max(3.0, round((xr - xl) / 150.0)))


def spaced(main):
    """the towers' places for a main span, or for several ((a, b, ...)): the whole centred on 0"""
    m = main if isinstance(main, tuple) else (main,); x = [-sum(m) / 2]
    for v in m: x.append(x[-1] + v)
    return x, m

def sides_of(X): return [-1] + [0] * (len(X) - 2) + [1]
def tower_names(X):
    n = len(X) - 2
    return ["left"] + (["middle"] if n == 1 else [f"middle {k + 1}" for k in range(n)]) + ["right"]

def gorge(B, xl, xr, X, dy, feet, river=22.0, cell=12.0, zh=300.0, about="the gorge"):
    """a canyon under the deck instead of a river's banks: the towers stand on its shoulders, at the heights `feet`, and the
    rock falls from there to a river 2 x `river` wide"""
    a, b = X[0], X[-1]; ha, hb = feet; w = lambda x, f: x + (-x - (river if x < 0 else -river)) * f
    fall = [(.10, .88), (.30, .55), (.55, .24), (.86, .05), (1.0, 0.0)]
    prof = [(xl - 160, dy - .3), (xl, dy - .3), (xl + 20, dy - max(4.0, (dy - ha) * .25)), (a - 25, ha + 2), (a + 25, ha - 4)] + [(w(a + 25, f), (ha - 4) * h - 1.5 * (h == 0)) for f, h in fall] + \
           [(w(b - 25, f), (hb - 4) * h - 1.5 * (h == 0)) for f, h in fall[::-1]] + [(b - 25, hb - 4), (b + 25, hb + 2), (xr - 20, dy - max(4.0, (dy - hb) * .25)), (xr, dy - .3), (xr + 160, dy - .3)]
    return site(B, xl - 160, xr + 160, prof, zh, cell=cell, wobble=18.0, rock=.75, about=about)

def twin_deck(B, xl, xr, dy, width, dep, gap, every=36.0):
    """two boxes side by side with the air between them, tied by cross beams: what steadies the longest spans in the wind"""
    w = (width - gap) / 2; zc = (width + gap) / 4
    for s, nm in ((-1, "left"), (1, "right")):
        stayed_deck(B, f"{nm} deck", xl, xr, lambda x: dy, w, dep, bottom_w=w * .6, zc=s * zc, about=f"the DECK: two boxes {gap:g} m apart, {dep:g} m deep, the wind passing up between them" if s < 0 else None)
        railing(B, f"{nm} deck railing", xl, xr, dy, [s * zc - w / 2 + .3, s * zc + w / 2 - .3], "mesh", 1.3)
    n = int((xr - xl) / every)
    B.add("deck cross beams", box(2.4, gap + 3.0, dep * .6, [at1(xl + (k + .5) * (xr - xl) / n, dy - dep * .85, 0) for k in range(n)]), "steel")

def truss_deck(B, xs, dy, width, dep, walks=0.0, lamp=60.0, sizes=None, lower=False):
    """a deck on two trusses `dep` deep (without their top slab), from each of `xs` [(x0, x1), ...]; `lower`: a second floor inside"""
    T = Lines(); under = dy - 1.1 - dep; x0, x1 = xs[0][0] + 2, xs[-1][1] - 2
    for xa, xb in xs: truss_span(T, xa, xb, max(4, int(round((xb - xa) / (dep * 1.25)))), under, dep, width / 2 - .6, "warren-v", inclined=False)
    T.flush(B, "stiffening truss", sizes or {"chords": .9, "web": .5, "floor beams": .5, "bracing": .3}, "steel", f"the STIFFENING TRUSS, {dep:g} m deep, the road on its top")
    if lower: B.add("lower deck", box(x1 - x0, width - 2.4, .7, [at1((x0 + x1) / 2, under + .2, 0)]), "road", "the LOWER DECK, inside the truss")
    deck(B, "deck", x0 - 60, x1 + 60, dy, width, depth=1.2, walks=walks, rail="mesh", rail_h=1.3, lamp=lamp)


# ================================================================ SUSPENSION, from a table
def susp(key, title, era, region, about, *, main, sides, top, sag, dy, cz, width, stiff=("box", 3.0), leg=(10.0, 7.0), top_leg=(7.0, 5.0), struts=(.5,),
         x_low=(), x_high=(), mats=None, facts=None, hanger=20.0, r=.5, tower_mat="steel", hang_side=True, pier=(30.0, 20.0), zs=None, extra=None,
         deck_strut=True, tops=None, zh=150.0, anchor=(50.0, 60.0), lamp=60.0, walks=0.0, gap=0.0, feet=None, splay=0.0, fork=None, lower=False, side_mat="concrete", by="bridge_assets.py"):
    """one suspension bridge: `main` between the towers (one span, or several of a bridge with more than two towers), `sides`
    (left, right) out to the anchorages, the towers `top` over the water (`tops` one each if they differ), their struts at these
    shares of the height over the deck and their X-bracing over (`x_high`) and under (`x_low`) it in shares likewise, their feet
    `splay` further out; `fork` the middle tower's legs parted along the bridge (dx, share of its height); the deck at `dy` on a
    steel box (two with a `gap`) or on trusses of `stiff`'s depth; `zs` more cables than one a side; side spans the cables do not
    hold (`hang_side` False, or one answer each) stand on piers; `feet`: the towers' ground over a gorge"""
    B = Bridge("bridges/" + key, title, era, region, "", mats={"water": SEA, **(mats or {})}, facts=facts)
    X, mains = spaced(main); xl, xr = X[0] - sides[0], X[-1] + sides[1]; tp = tops or (top,) * len(X); cabs = zs or [-cz, cz]
    hung = hang_side if isinstance(hang_side, tuple) else (hang_side, hang_side)
    g = gorge(B, xl, xr, X, dy, feet) if feet else shore(B, xl, xr, dy, zh, 160.0)
    dig = 14.0 if feet else 0.0                            # (a canyon's ground wanders further off its profile than a bank's)
    kind, dep = stiff; under = dy - 1.1 - dep if kind == "truss" else dy - dep
    for x, s, nm, t in zip(X, sides_of(X), tower_names(X), tp):
        y0 = foot(g, x, 6.0); up = max(0.0, g(x)); last = x == X[-1]
        B.add(f"{nm} pier", box(pier[0] + (2 * fork[0] if fork and not s else 0), 2 * (cz + splay) + pier[1], 6.0 - y0 + up, [at1(x, y0, 0)]), "concrete", "the TOWERS' foundations, standing out of the water" if last else None)
        yb = 5.9 + up; H = t - 3.0 - dy
        st = ([(under - 5.0, under - 1.0)] if deck_strut else []) + [(dy + H * f, dy + H * f + 4.0) for f in struts] + [(t - 7.5, t - 3.0)]
        xb = [(yb + (under - 5 - yb) * a, yb + (under - 5 - yb) * b) for a, b in x_low] + [(dy + 6 + (H - 10) * a, dy + 6 + (H - 10) * b) for a, b in x_high]
        portal_tower(B, f"{nm} tower", x, yb, t - 3.0, [-cz, cz], leg=leg, top_leg=top_leg, struts=st, mat=tower_mat, xbrace=xb or None, splay=splay,
                     fork=(fork[0], yb + (t - 3.0 - yb) * fork[1]) if fork and not s else None, about="the TOWERS: two legs drawing in to the saddles, tied across" if last else None)
        if not s: continue
        side = sides[last]
        anchorage(B, f"{nm} anchorage", x + s * side, s, under, 2 * cz + anchor[0] - 20.0, anchor[1], g=g, about="the ANCHORAGES that hold the cables' ends" if last else None,
                  housings=([cabs[0], cabs[-1]], dy + 8.0 - under, 6.0, 26.0))
        if not hung[last]:
            n = max(1, int(side // 55)); d = side / (n + 1)
            for k in range(1, n + 1):
                xp = x + s * d * k; f = foot(g, xp, 3.0) - dig
                if under - f > 4: pier_column(B, f"{nm} side pier {k}", xp, f, under + .05, "twin", w=3.0, d=3.0, gap=2 * cz * .7, cap=(2.5, 4.0, 2 * cz * .95), mat=side_mat)
    suspension(B, "cable", X, [t - 1.6 for t in tp], sag, dy, cabs, anchors=[(xl - 8, dy + 5.0), (xr + 8, dy + 5.0)], side_sag=max(sides) ** 2 / mains[0] ** 2 * sag, hanger=hanger,
               cable_r=r, hanger_w=.24, hang_to=dy - 1.2 if kind == "truss" else dy - .6, saddle=(top_leg[0] + 1.5, 3.4, 4.0), hang_side=hang_side,
               about=f"the MAIN CABLES, {2 * r:.2f} m thick, sagging {sag:g} m between the saddles")
    B.last([k for k in list(B.D.build) if k.startswith("cable") and k[-1].isdigit()] + ["cable bands", "cable hangers"])
    if kind == "truss":
        ends = [xl - 2] + [x + d * leg[0] / 2 for x in X for d in (-1, 1)] + [xr + 2]
        truss_deck(B, list(zip(ends[::2], ends[1::2])), dy, width, dep, walks, lamp, lower=lower)
    elif gap: twin_deck(B, xl - 60, xr + 60, dy, width, dep, gap)
    else:
        stayed_deck(B, "deck", xl - 60, xr + 60, lambda x: dy, width, dep, bottom_w=width * .55, about=f"the DECK, one streamlined steel box {dep:g} m deep, like a wing")
        railing(B, "deck railing", xl - 60, xr + 60, dy, [width / 2 - .4, -width / 2 + .4], "mesh", 1.3)
        lamps(B, "deck lamps", xl - 40, xr + 40, dy, [0.0], every=lamp, h=9.0)
    if extra: extra(B, g)
    B.about = about
    B.view(c=[0, max(tp) * .4, 0], L=sum(mains) + sum(sides) + 200)
    B.write(by=by)


@bridge
def bosphorus_bridge():
    susp("bosphorus-bridge", "Bosphorus Bridge", "1973-today", "Turkey",
         "BOSPHORUS BRIDGE (15 July Martyrs Bridge), Istanbul, between Ortakoy in Europe (-x) and Beylerbeyi in Asia (+x), 1970-73: SOURCED -- main span 1,074 m, 1,560 m in all, "
         "towers 165 m, deck 33.4 m wide, 64 m clearance. WELL KNOWN: slender steel towers on the shores, the wing-like steel box deck, side spans standing on their own columns and "
         "not hung. ESTIMATED: side spans 231 and 255 m, the cables' sag (95 m), the legs' sections, the columns' spacing. NOT BUILT: the hangers' first zigzag (now upright, as here), the toll plaza.",
         main=1074, sides=(231, 255), top=165, sag=90, dy=68, cz=15.0, width=33.4, leg=(7.0, 5.2), top_leg=(6.0, 4.0), struts=(.48,), hanger=17.9, r=.29, hang_side=False,
         mats={"steel": paint(BLUEGREY)}, facts={"main span": W_(1074), "towers": W_(165), "deck width": W_(33.4)})

@bridge
def tsing_ma_bridge():
    susp("tsing-ma-bridge", "Tsing Ma Bridge", "1997-today", "Hong Kong",
         "TSING MA BRIDGE, Hong Kong, between Tsing Yi (+x) and Ma Wan (-x), 1992-97: SOURCED -- main span 1,377 m, the deck 41 m wide on two levels (road above, railway and sheltered "
         "lanes inside). WELL KNOWN: concrete portal towers of 206 m with four cross beams, cables 1.1 m thick, the Ma Wan side span hung and the Tsing Yi one on piers, the deck a closed "
         "7.3 m deep frame. ESTIMATED: side spans 355 and 300 m (both hung here), the sag (112 m), the deck's level. NOT BUILT: the railway inside the deck.",
         main=1377, sides=(355, 300), top=206, sag=112, dy=76, cz=20.0, width=36.0, stiff=("truss", 7.3), leg=(18.0, 6.0), top_leg=(9.0, 6.0), struts=(.33, .66), hanger=18.0, r=.55,
         tower_mat="concrete", mats={"steel": "bridge-grey"}, facts={"main span": W_(1377), "deck width": W_(41)})

@bridge
def verrazzano_narrows_bridge():
    susp("verrazzano-narrows-bridge", "Verrazzano-Narrows Bridge", "1964-today", "United States",
         "VERRAZZANO-NARROWS BRIDGE, New York, between Staten Island (-x) and Brooklyn (+x), Othmar Ammann, 1959-64: SOURCED -- main span 1,298 m, towers 211 m, 31.4 m wide, 69.5 m "
         "clearance, two decks. WELL KNOWN: smooth steel towers with a flat arch-like portal at the top and under the deck, four cables in two pairs, equal side spans of 370 m. "
         "ESTIMATED: the sag (117 m), the legs' sections. NOT BUILT: the lower roadway inside the truss, the forts at its feet.",
         main=1298, sides=(370, 370), top=211, sag=117, dy=79, cz=16.5, zs=[-18.0, -15.4, 15.4, 18.0], width=30.0, stiff=("truss", 7.3), leg=(15.0, 9.0), top_leg=(11.0, 7.0), struts=(),
         hanger=18.4, r=.46, mats={"steel": paint(BLUEGREY)}, facts={"main span": W_(1298.4), "towers": W_(211), "width": W_(31.4)})

@bridge
def george_washington_bridge():
    def lighthouse(B, g):
        # the Little Red Lighthouse at the foot of the New York tower
        x, z = 533.5 + 34.0, 62.0; y = max(0.0, g(x))
        B.add("little red lighthouse base", {"type": "column", "radius": 5.0, "height": 2.6 - foot(g, x, 6.0) + y, "sides": 24, "at": [at1(x, foot(g, x, 6.0), z)]}, "concrete")
        B.add("little red lighthouse", {"type": "column", "radius": 2.6, "height": 9.0, "sides": 24, "taper": .72, "at": [at1(x, y + 2.55, z)]}, "red",
              "the LITTLE RED LIGHTHOUSE (Jeffrey's Hook, 1889, moved here 1921), 12 m, under the New York tower")
        B.add("little red lighthouse gallery", {"type": "column", "radius": 2.5, "height": .2, "sides": 24, "at": [at1(x, y + 11.5, z)]}, "white")
        B.add("little red lighthouse lantern", {"type": "column", "radius": 1.1, "height": 1.7, "sides": 10, "at": [at1(x, y + 11.65, z)]}, "glass")
        B.add("little red lighthouse cap", {"type": "dome", "radius": 1.35, "head": {"profile": "segmental", "rise": .9}, "at": [at1(x, y + 13.3, z)]}, "white")
        # the towers' lattice: legs braced on every face, as the steel was left bare
        for s in (-1, 1):
            T = Lines()
            for z0 in (-16.5, 16.5): lattice_pier(T, s * 533.5, 6.0, 176.0, 17.6, 12.6, 13.6, 8.6, z=z0, step=14.0)
            T.flush(B, f"{'right' if s > 0 else 'left'} tower lattice", {"legs": 1.4, "web": .8}, "steel", "the bare STEEL LATTICE of the towers, meant to be cased in granite and never cased" if s > 0 else None)
            # the round-headed portals, over the road and at the top
            for y0, nm in ((118.0, "middle"), (158.0, "upper")):
                ring = [(12.5 * math.cos(math.pi * k / 16), 12.5 * math.sin(math.pi * k / 16)) for k in range(17)]
                B.add(f"{'right' if s > 0 else 'left'} tower {nm} arch", screen([(14.4, 0), (14.4, 14.6), (-14.4, 14.6), (-14.4, 0)] + ring[::-1], 4.0, [at1(s * 533.5 + 2.0, y0, 0, math.pi / 2)]), "steel")
    susp("george-washington-bridge", "George Washington Bridge", "1931-today", "United States",
         "GEORGE WASHINGTON BRIDGE, over the Hudson between Fort Lee (-x) and Manhattan (+x), Othmar Ammann and Cass Gilbert, 1927-31, lower deck 1962: SOURCED -- main span 1,067 m, towers "
         "184 m, 36 m wide, 65 m clearance, two decks. WELL KNOWN: the towers' bare steel lattice with round-headed portals, four cables 0.9 m thick, short side spans (186 and 198 m), "
         "Jeffrey's Hook lighthouse under the New York tower. ESTIMATED: the sag (99 m), the lattice's panels, the lighthouse's place. NOT BUILT: the lower roadway inside the truss, the ramps.",
         main=1067, sides=(186, 198), top=184, sag=96, dy=77, cz=16.5, zs=[-17.8, -15.0, 15.0, 17.8], width=32.0, stiff=("truss", 9.0), leg=(13.0, 8.0), top_leg=(9.0, 6.0), struts=(), hanger=18.4, r=.46,
         mats={"steel": paint("bridge-grey"), "red": paint(RED)}, facts={"main span": W_(1066.8), "towers": W_(184), "width": W_(36)}, extra=lighthouse)

@bridge
def humber_bridge():
    susp("humber-bridge", "Humber Bridge", "1981-today", "England",
         "HUMBER BRIDGE, between Hessle (-x) and Barton (+x), 1972-81: SOURCED -- main span 1,410 m (the longest in the world until 1998), 2,220 m in all, towers 155.5 m, 28.5 m wide, 30 m "
         "clearance. WELL KNOWN: slip-formed concrete towers with four cross beams, unequal side spans (280 and 530 m), a shallow steel box deck with footways outside. ESTIMATED: the sag "
         "(115 m), the legs' sections, the deck's level. NOT BUILT: the zigzag of the inclined hangers (upright here).",
         main=1410, sides=(280, 530), top=155.5, sag=112, dy=36, cz=12.5, width=28.5, stiff=("box", 4.5), leg=(6.0, 6.0), top_leg=(4.75, 4.5), struts=(.30, .64), hanger=18.1, r=.34,
         tower_mat="concrete", mats={"steel": "bridge-grey"}, facts={"main span": W_(1410), "towers": W_(155.5), "width": W_(28.5)})

@bridge
def ponte_25_de_abril():
    susp("ponte-25-de-abril", "25 de Abril Bridge", "1966-today", "Portugal",
         "PONTE 25 DE ABRIL, Lisbon, over the Tagus between Alcantara (-x) and Almada (+x), 1962-66, the railway added 1999: SOURCED -- main span 1,012.9 m, towers 180 to 190 m, 24.5 m "
         "wide, 70 m clearance. WELL KNOWN: painted red, the towers X-braced over and under the deck, the deep truss with trains in it. ESTIMATED: side spans 483 m, the sag (106 m), the "
         "truss 10.7 m, the bracing's stages. NOT BUILT: the railway in the truss, the approach viaduct over Alcantara (the land rises instead), the Cristo Rei beyond the south end.",
         main=1012.9, sides=(483, 483), top=190.5, sag=102, dy=83, cz=13.0, width=21.0, stiff=("truss", 10.7), leg=(9.0, 5.0), top_leg=(6.0, 4.0), struts=(), x_low=((0.05, .98),),
         x_high=((.02, .34), (.34, .66), (.66, .96)), hanger=23.0, r=.29, mats={"steel": paint(RED), "cable": paint(RED)}, facts={"main span": W_(1012.9), "width": W_(24.5), "clearance": W_(70)})

@bridge
def canakkale_1915_bridge():
    susp("canakkale-1915-bridge", "1915 Çanakkale Bridge", "2022-today", "Turkey",
         "1915 CANAKKALE BRIDGE over the Dardanelles between Gelibolu (-x) and Lapseki (+x), 2017-22: SOURCED -- main span 2,023 m, the longest in the world (for the republic's hundredth year), "
         "towers 318 m (334 with their ornament), 45.06 m wide, 70 m clearance. WELL KNOWN: red and white steel towers of rounded legs with three cross beams, side spans 770 m, a twin box "
         "deck. ESTIMATED: the sag (222 m), the legs' sections, the deck as one box. NOT BUILT: the gap between the two boxes, the approach viaducts (the land rises instead).",
         main=2023, sides=(770, 770), top=318, sag=222, dy=78, cz=21.5, width=42.0, stiff=("box", 3.5), leg=(11.0, 9.5), top_leg=(8.0, 7.5), struts=(.36, .70), hanger=24.0, r=.44,
         mats={"steel": "bridge-white", "tower": paint(RED)}, tower_mat="tower", zh=200, facts={"main span": W_(2023), "height": W_(334), "width": W_(45.06), "clearance": W_(70)})

@bridge
def great_belt_bridge():
    susp("great-belt-bridge", "Great Belt Bridge (East Bridge)", "1998-today", "Denmark",
         "THE GREAT BELT'S EAST BRIDGE between Sprogo (-x) and Zealand (+x), 1991-98: SOURCED -- main span 1,624 m, pylons 254 m, 31 m wide, 65 m clearance. WELL KNOWN: concrete pylons with "
         "only two cross beams, none under the deck, which passes free between the legs; side spans 535 m; the anchorages open concrete frames in the sea. ESTIMATED: the sag (180 m), the "
         "legs' sections. NOT BUILT: the approach spans (6,790 m in all; the land rises instead), the anchorages' openings.",
         main=1624, sides=(535, 535), top=254, sag=176, dy=70, cz=18.5, width=29.0, stiff=("box", 4.3), leg=(12.0, 9.0), top_leg=(7.5, 6.5), struts=(.42,), hanger=24.0, r=.41, deck_strut=False,
         tower_mat="concrete", mats={"steel": "bridge-white"}, facts={"main span": W_(1624), "pylons": W_(254), "width": W_(31), "clearance": W_(65)})

@bridge
def yangsigang_bridge():
    susp("yangsigang-bridge", "Yangsigang Yangtze River Bridge", "2019-today", "China",
         "YANGSIGANG YANGTZE RIVER BRIDGE, Wuhan, between Hanyang (-x) and Wuchang (+x), 2014-19: SOURCED -- one span of 1,700 m, the longest double-deck suspension span, towers 243.9 and "
         "231.9 m, 32.5 m wide. WELL KNOWN: the yellow truss with a road on each level, concrete towers on the banks. ESTIMATED: side spans 465 m on piers, the sag (165 m), the truss "
         "10 m, the deck's level. NOT BUILT: the lower roadway.",
         main=1700, sides=(465, 465), top=243.9, tops=(243.9, 231.9), sag=165, dy=58, cz=18.0, width=30.0, stiff=("truss", 10.0), leg=(12.0, 8.0), top_leg=(9.0, 6.5), struts=(.5,), hanger=18.0,
         r=.54, hang_side=False, tower_mat="concrete", mats={"steel": paint(YELLOW)}, facts={"main span": W_(1700), "towers": {"value": [243.9, 231.9], "src": "Wikipedia"}, "width": W_(32.5)})

@bridge
def mackinac_bridge():
    susp("mackinac-bridge", "Mackinac Bridge", "1957-today", "United States",
         "MACKINAC BRIDGE, Michigan, between Mackinaw City (-x) and St Ignace (+x), David Steinman, 1954-57: SOURCED -- main span 1,158 m, towers 168 m over the water, 20.9 m wide, the "
         "roadway 61 m up at the middle, 47 m clearance. WELL KNOWN: ivory towers pierced by portals and a green deck, side spans 549 m, the truss 11.6 m deep. ESTIMATED: the sag (105 m), "
         "the legs' sections. NOT BUILT: the truss approaches (8 km in all; the land rises instead), the deck's camber, the grating lanes.",
         main=1158, sides=(549, 549), top=168, sag=101, dy=61, cz=12.5, width=20.9, stiff=("truss", 11.6), leg=(9.0, 5.5), top_leg=(6.0, 4.2), struts=(.25, .5, .75), hanger=12.0, r=.31,
         tower_mat="tower", mats={"steel": "bridge-green", "tower": paint(IVORY)}, facts={"main span": W_(1158), "towers": W_(168), "width": W_(20.9), "clearance": W_(47)})


# ================================================================ CABLE-STAYED, from a table
def stayed(key, title, era, region, about, *, main, sides, top, dy, width, kind, zl, n, first, step, leg, top_leg, dep=3.5, arrangement="semi-fan", piers=(3, 3), mats=None, facts=None,
           tops=None, side_step=None, planes=2, mat="concrete", hook=None, zh=130.0, walls=0.0, truss=0.0, lower=False, gap=0.0, feet=None, by="bridge_assets.py"):
    """one cable-stayed bridge: `main` between two pylons `top` high (`kind` as pylon()), or several spans between more, `n` stays
    a side of each every `step` m from `first` out (`side_step` toward the shore) in 1, 2 or 3 `planes`, side spans on `piers`
    piers each; the deck a box `dep` deep (two with a `gap`), or on a `truss` so deep; `feet`: the pylons' ground over a gorge"""
    B = Bridge("bridges/" + key, title, era, region, "", mats={"water": SEA, **(mats or {})}, facts=facts)
    X, mains = spaced(main); xl, xr = X[0] - sides[0], X[-1] + sides[1]; tp = tops or (top,) * len(X)
    g = gorge(B, xl, xr, X, dy, feet) if feet else shore(B, xl, xr, dy, zh, 120.0)
    dep = truss + 1.1 if truss else dep
    zd = {1: [0.0], 2: [-width / 2 + .7, width / 2 - .7], 3: [-width / 2 + .7, 0.0, width / 2 - .7]}[planes]
    for x, s, nm, t in zip(X, sides_of(X), tower_names(X), tp):
        y0 = foot(g, x, 8.0); up = max(0.0, g(x)); last = x == X[-1]
        B.add(f"{nm} pylon footing", box(leg[0] * 2.6, 2 * zl + leg[1] * 2.4, 6.0 + up - y0, [at1(x, y0, 0)]), "concrete")
        anc = pylon(B, f"{nm} pylon", x, 5.9 + up, dy, t, kind, zl=zl, leg=leg, top_leg=top_leg, mat=mat, about="the PYLONS" if last else None, under=dep if truss else 1.0)
        if hook: anc = hook(B, nm, s, x, dy, t) or anc
        side = sides[last]; ss = side_step or min(step, (side - first - 2) / (n - 1))
        xs = [x - (s or 1) * (first + step * i) for i in range(n)] + [x + (s or 1) * (first + (ss if s else step) * i) for i in range(n)]
        stays(B, f"{nm} stays", anc, x, xs, dy, zd, arrangement, w=.24, about=f"the STAYS, {n} a side of each pylon in {('one plane', 'two planes', 'three planes')[planes - 1]}" if last else None, deck=(xl - 40, xr + 40))
        if not s: continue
        np_ = piers[last]
        for k in range(1, np_ + 1):
            xp = x + s * side * k / (np_ + 1); f = foot(g, xp, 3.0) - (14.0 if feet else 0.0)
            if dy - dep - f > 3: pier_column(B, f"{nm} side pier {k}", xp, f, dy - dep + .05, "twin", w=3.5, d=3.5, gap=width * .45, cap=(2.4, 4.5, width * .62))
        abutment(B, f"{nm} abutment", x + s * side, s, dy - dep, width, g=g, mat="concrete")
    if truss: truss_deck(B, [(xl - 2, xr + 2)], dy, width, truss, sizes={"chords": 1.2, "web": .7, "floor beams": .6, "bracing": .35}, lower=lower)
    elif gap: twin_deck(B, xl - 40, xr + 40, dy, width, dep, gap)
    else:
        stayed_deck(B, "deck", xl - 40, xr + 40, lambda x: dy, width, dep, walls=walls, about=f"the DECK, a box {dep:g} m deep")
        railing(B, "deck railing", xl - 40, xr + 40, dy, [width / 2 - .3, -width / 2 + .3], "mesh", 1.3)
    B.about = about; B.view(c=[0, max(tp) * .4, 0], L=sum(mains) + sum(sides) + 100); B.write(by=by)


@bridge
def sutong_bridge():
    stayed("sutong-bridge", "Sutong Yangtze River Bridge", "2008-today", "China",
           "SUTONG YANGTZE RIVER BRIDGE, between Changshu (-x) and Nantong (+x), 2003-08: SOURCED -- main span 1,088 m, the first cable-stayed span over a kilometre, pylons 300.4 m, 62 m clearance. "
           "WELL KNOWN: inverted-Y concrete pylons, stays up to 577 m long, two planes, a steel box deck 41 m wide. ESTIMATED: side spans 500 m, 26 stays a side (34 in truth), the pylons' "
           "sections, the deck's level. NOT BUILT: the viaducts (8,206 m in all; the land rises instead).",
           main=1088, sides=(500, 500), top=300.4, dy=69, width=41.0, kind="invY", zl=26.0, n=26, first=26, step=20.0, side_step=18.2, leg=(15.0, 8.0), top_leg=(9.0, 9.0), dep=4.0, piers=(3, 3),
           mats={"steel": "bridge-white", "cable": paint(YELLOW)}, facts={"main span": W_(1088), "pylons": W_(300.4), "clearance": W_(62)})

@bridge
def stonecutters_bridge():
    def masts(B, nm, s, x, dy, t):
        # (the top third sheathed in stainless steel, a little proud of the concrete)
        B.add(f"{nm} pylon steel", leg_loft([(dy + 98, x, 0, 6.0, 6.0), (t + .3, x, 0, 3.7, 3.7)], sides=20), "stainless", "the pylons' upper part, sheathed in STAINLESS STEEL to 298 m" if s > 0 else None)
    stayed("stonecutters-bridge", "Stonecutters Bridge", "2009-today", "Hong Kong",
           "STONECUTTERS BRIDGE, Hong Kong, over the Rambler Channel between Tsing Yi (-x) and Stonecutters Island (+x), 2004-09: SOURCED -- main span 1,018 m, 1,596 m in all, 53.3 m wide, 73.5 m "
           "clearance, 293.5 m high. WELL KNOWN: each pylon one tapering round shaft standing in the gap between two decks, its top in stainless steel; the stays from the outer edges. "
           "ESTIMATED: 25 stays a side at 18 m, the shafts' diameters. NOT BUILT: the open gap between the two decks (one deck here, the shaft through its middle).",
           main=1018, sides=(289, 289), top=293.5, dy=78, width=53.3, kind="single", zl=9.0, n=25, first=30, step=18.0, side_step=10.2, leg=(18.0, 18.0), top_leg=(7.0, 7.0), dep=4.0, piers=(3, 3),
           mats={"steel": "bridge-white", "cable": "bridge-white", "stainless": paint("chrysler-steel")}, hook=masts,
           facts={"main span": W_(1018), "height": W_(293.5), "width": W_(53.3), "clearance": W_(73.5)})

@bridge
def pont_de_normandie():
    stayed("pont-de-normandie", "Pont de Normandie", "1995-today", "France",
           "PONT DE NORMANDIE, over the Seine between Le Havre (-x) and Honfleur (+x), Michel Virlogeux, 1988-95: SOURCED -- main span 856 m, 2,141 m in all with approach spans of 96 m beside it, "
           "pylons 202.7 m, 23.6 m wide, 52 m clearance. WELL KNOWN: inverted-Y concrete pylons, the stays a fan in two planes, the deck a streamlined box carried on many slender piers. "
           "ESTIMATED: the parts built of the side spans (430 m each), 23 stays a side, the pylons' sections. NOT BUILT: the rest of the viaducts, the ropes that tie the stays together.",
           main=856, sides=(430, 430), top=202.7, dy=57, width=23.6, kind="invY", zl=18.0, n=23, first=22, step=18.0, side_step=18.0, leg=(9.0, 6.0), top_leg=(6.0, 6.0), dep=3.0, piers=(9, 9),
           mats={"steel": "bridge-white", "cable": "bridge-white"}, facts={"main span": W_(856), "pylons": W_(202.74), "width": W_(23.6), "clearance": W_(52)})

@bridge
def tatara_bridge():
    stayed("tatara-bridge", "Tatara Bridge", "1999-today", "Japan",
           "TATARA BRIDGE, on the Shimanami Kaido between Ikuchijima (-x) and Omishima (+x), 1990-99: SOURCED -- main span 890 m, the longest cable-stayed span until 2008, 1,480 m in all, 30.6 m "
           "wide, 26 m clearance. WELL KNOWN: steel pylons of 220 m, an inverted Y whose stem is two slender masts, 21 stays a side in a fan, side spans of 270 and 320 m, the cycle path. "
           "ESTIMATED: the deck's level, the pylons' sections. NOT BUILT: the slit in the pylons' stems.",
           main=890, sides=(270, 320), top=220, dy=32, width=30.6, kind="invY", zl=20.0, n=21, first=24, step=20.0, leg=(8.5, 5.6), top_leg=(5.9, 6.6), dep=2.7, piers=(3, 3), mat="steel",
           mats={"steel": "bridge-grey", "cable": "bridge-white"}, facts={"main span": W_(890), "length": W_(1480), "width": W_(30.6), "clearance": W_(26)})

@bridge
def ponte_vasco_da_gama():
    stayed("ponte-vasco-da-gama", "Vasco da Gama Bridge (main span)", "1998-today", "Portugal",
           "PONTE VASCO DA GAMA, Lisbon, over the Tagus, 1995-98: SOURCED -- the main span 420 m, pylons 148 m, 30 m wide, 17.2 km in all. BUILT: the cable-stayed main bridge with 205 m of side span at each "
           "end. WELL KNOWN: H-shaped concrete pylons whose legs lean in, the stays in two planes. ESTIMATED: 16 stays a side, the deck's level (50 m), the side piers. NOT BUILT: the "
           "viaducts across the estuary (the land rises instead).",
           main=420, sides=(205, 205), top=148, dy=50, width=30.0, kind="H", zl=17.5, n=16, first=12, step=12.6, leg=(7.5, 5.0), top_leg=(5.0, 4.0), dep=2.6, piers=(2, 2),
           mats={"steel": "concrete-white", "cable": "bridge-white"}, facts={"main span": W_(420), "pylons": W_(148), "width": W_(30)})


@bridge
def rio_antirrio_bridge():
    """RIO-ANTIRRIO: four pylons, each four legs on an octagonal pier under an inverted pyramid"""
    B = Bridge("bridges/rio-antirrio-bridge", "Rio–Antirrio Bridge", "2004-today", "Greece", "", mats={"water": SEA, "steel": "bridge-white", "cable": "bridge-white", "concrete": {"pattern": "stone/plaster", "palette": "concrete-white", "moss": False}},
               facts={"spans": {"value": [286, 560, 560, 560, 286], "src": "Wikipedia"}, "length": W_(2880), "width": W_(27.2)})
    P = [-840.0, -280.0, 280.0, 840.0]; DY = 57.0; TOP = 164.0; W = 27.2; XE = 840 + 286.0
    g = shore(B, -XE, XE, DY, 130.0, 120.0)
    # the piers: a cone out of the sea, an octagonal shaft, an inverted pyramid to a 40 m square head
    B.add("pier cones", {"type": "column", "radius": 19.0, "height": 6.5, "sides": 32, "taper": .72, "at": [at1(x, -2.0, 0) for x in P]}, "concrete",
          "the foundations' cones: under them caissons 90 m across lie on the gravel of the sea bed, free to slide in an earthquake")
    B.add("pier shafts", {"type": "column", "radius": 13.0, "height": 24.0, "sides": 8, "at": [at1(x, 4.4, 0, math.pi / 8) for x in P]}, "concrete", "octagonal shafts")
    for i, x in enumerate(P):
        B.add(f"pier head {i + 1}", leg_loft([(28.3, x, 0, 12.6, 12.6), (43.0, x, 0, 19.5, 19.5), (46.0, x, 0, 19.5, 19.5)]), "concrete", "the heads, opening to 39 m" if i == 0 else None)
        for j, (sx, sz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            B.add(f"pylon {i + 1} leg {j + 1}", leg_loft([(45.9, x + sx * 17.0, sz * 17.0, 2.2, 2.2), (TOP - 35.0, x + sx * 1.9, sz * 1.9, 2.0, 2.0)]), "concrete",
                  "the PYLONS: four legs leaning together from the head's corners" if i == j == 0 else None)
        B.add(f"pylon {i + 1} head", leg_loft([(TOP - 36.5, x, 0, 3.8, 3.8), (TOP, x, 0, 3.0, 3.0)]), "concrete")
        xs = [x + s * (16.0 + 11.6 * k) for s in (-1, 1) for k in range(23)]
        stays(B, f"stays {i + 1}", lambda t, s, x=x: (x, TOP - 3.0 - (1 - t) * 29.0, s * 2.4), x, xs, DY, [-W / 2 + .7, W / 2 - .7], "harp", w=.24, about="the STAYS, 23 a side in two planes, the deck hung whole from them" if i == 0 else None)
    for s in (-1, 1): abutment(B, f"abutment {s + 2}", s * XE, s, DY - 2.4, W, g=g, mat="concrete")
    stayed_deck(B, "deck", -XE - 40, XE + 40, lambda x: DY, W, 2.4, about="the DECK, 2,252 m of it without a joint, touching no pier")
    railing(B, "deck railing", -XE - 40, XE + 40, DY, [W / 2 - .3, -W / 2 + .3], "mesh", 1.3)
    B.about = ("RIO-ANTIRRIO BRIDGE (Charilaos Trikoupis), over the Gulf of Corinth between Rio (-x) and Antirrio (+x), Berdj Mikaelian, 1998-2004: SOURCED -- three spans of 560 m and two of 286 m, 2,880 m in all "
               "with the approaches, 27.2 m wide. WELL KNOWN: four pylons of four legs each, on octagonal piers with inverted-pyramid heads, the deck hung free of the piers. ESTIMATED: the "
               "pylons' tops (164 m over the sea), the piers' profile, 23 stays a side. NOT BUILT: the approach viaducts, what lies under the sea.")
    B.view(c=[0, 60, 0], L=2300); B.write()


@bridge
def queensferry_crossing():
    B = Bridge("bridges/queensferry-crossing", "Queensferry Crossing", "2017-today", "Scotland", "", mats={"water": SEA, "steel": "bridge-white", "cable": "bridge-white", "concrete": {"pattern": "stone/plaster", "palette": "concrete-white", "moss": False}},
               facts={"main spans": {"value": [650, 650], "src": "Wikipedia"}, "towers": W_(207), "length": W_(2700)})
    P = [-650.0, 0.0, 650.0]; DY = 60.0; TOP = 207.0; W = 39.8; XE = 650 + 223 + 104.0
    g = shore(B, -XE, XE, DY, 130.0, 120.0)
    for i, x in enumerate(P):
        B.add(f"tower footing {i + 1}", box(30.0, 34.0, 8.0, [at1(x, -2.0, 0)]), "concrete")
        B.add(f"tower {i + 1}", leg_loft([(5.9, x, 0, 8.0, 7.0), (DY, x, 0, 6.4, 3.0), (TOP, x, 0, 3.6, 2.2)]), "concrete", "the TOWERS: three single shafts, the deck parting round them" if i == 0 else None)
        far = 24
        xs = [x + s * (24.0 + 16.0 * k) for s in (-1, 1) for k in range(far) if abs(x + s * (24.0 + 16.0 * k)) < XE - 60]
        stays(B, f"stays {i + 1}", lambda t, s, x=x: (x, DY + 45 + (TOP - 5 - DY - 45) * t, s * .8), x, xs, DY, [-3.2, 3.2], "harp", w=.24,
              about="the STAYS in two close planes along the middle, those of neighbouring towers CROSSING over the middle of each span to steady the central tower" if i == 0 else None)
    for s in (-1, 1):
        for k, d in enumerate((223.0, 223 + 52.0)):
            xp = s * (650 + d); f = foot(g, xp, 3.0)
            if DY - 4.6 - f > 3: pier_column(B, f"side pier {s + 2} {k + 1}", xp, f, DY - 4.6, "twin", w=4.0, d=4.0, gap=18.0)
        abutment(B, f"abutment {s + 2}", s * XE, s, DY - 4.6, W, g=g, mat="concrete")
    stayed_deck(B, "deck", -XE - 40, XE + 40, lambda x: DY, W, 4.7, walls=3.2, about="the DECK, a steel and concrete box, two carriageways beside the towers")
    B.about = ("QUEENSFERRY CROSSING, over the Firth of Forth beside the Forth Bridge, South Queensferry (-x) to North Queensferry (+x), 2011-17: SOURCED -- two main spans of 650 m, towers 207 m, 2,700 m in all. "
               "WELL KNOWN: three single towers in the middle of the deck, the stays of neighbouring towers crossing in mid-span, wind screens along the edges. ESTIMATED: side spans, 24 "
               "stays a side, the deck 39.8 m wide at 60 m. NOT BUILT: the approach viaducts.")
    B.view(c=[0, 80, 0], L=2000); B.write()


@bridge
def yavuz_sultan_selim_bridge():
    """the third Bosphorus bridge: main cables for the middle, stiff stays from the towers"""
    B = Bridge("bridges/yavuz-sultan-selim-bridge", "Yavuz Sultan Selim Bridge", "2016-today", "Turkey", "", mats={"water": SEA, "steel": "bridge-white", "cable": "bridge-white", "concrete": {"pattern": "stone/plaster", "palette": "concrete-white", "moss": False}},
               facts={"main span": W_(1408), "towers": W_(322), "width": W_(58.5), "clearance": W_(64)})
    TX = 704.0; SIDE = 378.0; DY = 72.0; TOP = 322.0; W = 58.5; XE = TX + SIDE
    g = shore(B, -XE, XE, DY, 170.0, 140.0)
    for s in (-1, 1):
        x = s * TX; up = max(0.0, g(x)); nm = "Asian" if s > 0 else "European"
        for sz in (-1, 1):
            B.add(f"{nm} footing {sz + 2}", {"type": "column", "radius": 13.0, "height": 8.0 + up - foot(g, x, 13.0), "sides": 32, "at": [at1(x, foot(g, x, 13.0), sz * 38.0)]}, "concrete")
            B.add(f"{nm} tower leg {sz + 2}", leg_loft([(5.9 + up, x, sz * 38.0, 6.8, 6.2), (DY + 10, x, sz * 34.0, 5.6, 4.4), (TOP, x, sz * 15.0, 4.0, 3.4)]), "concrete",
                  "the TOWERS: two triangular legs leaning together, 322 m, the tallest of any suspension bridge" if s > 0 and sz > 0 else None)
        B.add(f"{nm} tower cross beam", box(8.0, 74.0, 6.0, [at1(x, DY - 11.6, 0)]), "concrete")
        B.add(f"{nm} tower top beam", box(6.0, 34.0, 9.0, [at1(x, TOP - 20.0, 0)]), "steel")
        def a(t, sg, x=x):
            y = 232.0 + 66.0 * t; f = (y - DY - 10) / (TOP - DY - 10); return (x, y, sg * (34.0 - 19.0 * f))
        xs = [x - s * (30.0 + 24.0 * k) for k in range(22)] + [x + s * (24.0 + 15.8 * k) for k in range(22)]
        stays(B, f"{nm} stays", a, x, xs, DY, [-W / 2 + .8, W / 2 - .8], "harp", w=.3, about="the stiffening STAYS, 22 a side of each tower: the deck carries a railway and may not sag" if s > 0 else None)
        for k in range(1, 6):
            xp = x + s * SIDE * k / 6; f = foot(g, xp, 3.0)
            if DY - 5.5 - f > 3: pier_column(B, f"{nm} side pier {k}", xp, f, DY - 5.45, "twin", w=4.0, d=4.0, gap=28.0)
        anchorage(B, f"{nm} anchorage", s * XE, s, DY - 5.5, 70.0, 60.0, g=g, housings=([-15.0, 15.0], 12.0, 6.0, 26.0))
    suspension(B, "cable", (-TX, TX), TOP - 1.0, TOP - 1 - DY - 4.0, DY, [-15.0, 15.0], anchors=[(-XE - 8, DY + 5), (XE + 8, DY + 5)], side_sag=14.0, hanger=24.0, cable_r=.36, hanger_w=.24, hang_to=DY - .6,
               hang_side=False, saddle=(9.0, 4.0, 4.0), about="the MAIN CABLES, whose hangers take only the middle of the span")
    # (the hangers only where the stays end)
    h = B.D.parts["cable hangers"]
    for k in ("lines", "bars", "paths"):
        if k in h: h[k] = [l for l in h[k] if abs(l[0]) < 330]
    b = B.D.parts.get("cable bands")
    if b: b["at"] = [q for q in b["at"] if abs(q[0]) < 330]
    stayed_deck(B, "deck", -XE - 60, XE + 60, lambda x: DY, W, 5.5, bottom_w=38.0, about="the DECK, 58.5 m wide: eight lanes and two railway tracks on one level")
    railing(B, "deck railing", -XE - 60, XE + 60, DY, [W / 2 - .3, -W / 2 + .3], "mesh", 1.3)
    deck_t = [(-2.4), (2.4)]
    B.add("railway tracks", box(2 * XE + 100, .08, .16, [at1(0, DY - .02, z + s * .72) for z in deck_t for s in (-1, 1)]), "rail", "the two tracks along the middle")
    B.about = ("YAVUZ SULTAN SELIM BRIDGE, the third over the Bosphorus, Garipce in Europe (-x) to Poyrazkoy in Asia (+x), Michel Virlogeux and Jean-Francois Klein, 2013-16: SOURCED -- main span 1,408 m, 2,164 m "
               "long, towers 322 m, 58.5 m wide, 64 m clearance, a hybrid of suspension and cable-stayed. WELL KNOWN: the legs leaning together, stays near the towers and hangers in the "
               "middle, the railway between the carriageways. ESTIMATED: 22 stays a side, where the hangers begin (330 m from the middle), the sections, the cables' sag.")
    B.view(c=[0, 130, 0], L=2300); B.write()


@bridge
def duge_bridge():
    """DUGE: a truss deck between two H pylons over a gorge 565 m deep"""
    B = Bridge("bridges/duge-bridge", "Duge Bridge", "2016-today", "China", "", mats={"steel": "bridge-grey", "cable": "bridge-white"},
               facts={"main span": W_(720), "height over the river": W_(565), "towers": {"value": [269, 248], "src": "Wikipedia"}, "length": W_(1341), "width": W_(27.9)})
    DY = 565.0; PX = 360.0; SIDE = 240.0; XE = PX + SIDE; W = 27.9; ZC = 14.6
    prof = [(-XE - 160, DY - .3), (-XE, DY - .3), (-XE + 60, DY - 16), (-PX - 60, DY - 78.0), (-PX + 40, DY - 92.0), (-250, 330.0), (-170, 190.0), (-60, 30.0), (-22, -1.5), (22, -1.5),
            (70, 40.0), (190, 230.0), (265, 380.0), (PX - 40, DY - 80.0), (PX + 60, DY - 66.0), (XE - 60, DY - 14), (XE, DY - .3), (XE + 160, DY - .3)]
    g = site(B, -XE - 160, XE + 160, prof, 300.0, cell=12.0, wobble=18.0, rock=.75, about="the gorge of the Beipan river, 565 m under the deck")
    for s, base in ((-1, "Guizhou"), (1, "Yunnan")):
        x = s * PX; y0 = foot(g, x, 10.0); H = 269.0 if s > 0 else 248.0; t = g(x) + H
        B.add(f"{base} footing", box(26.0, 52.0, 6.0 + g(x) - y0, [at1(x, y0, 0)]), "concrete")
        anc = pylon(B, f"{base} pylon", x, g(x) + 5.9, DY - 8.0, t, "H", zl=ZC + 4.0, leg=(11.0, 7.5), top_leg=(7.5, 5.0), about="the PYLONS, H-shaped, 269 and 248 m of concrete" if s > 0 else None)
        xs = [x - s * (20.0 + 14.6 * k) for k in range(23)] + [x + s * (18.0 + 10.0 * k) for k in range(23)]
        stays(B, f"{base} stays", lambda t_, sg, x=x, t=t: (x, DY + (t - 8 - DY) * (.42 + .58 * t_), sg * (ZC + 4.0)), x, xs, DY - .8, [-ZC, ZC], "harp", w=.24, about="the STAYS, in two planes" if s > 0 else None)
        for k in (1, 2):
            xp = x + s * SIDE * k / 3; f = foot(g, xp, 4.0) - 14.0
            pier_column(B, f"{base} side pier {k}", xp, f, DY - 9.2 + .05, "twin", w=5.0, d=4.0, gap=20.0, cap=(3.0, 5.0, 30.0))
        abutment(B, f"{base} abutment", s * XE, s, DY - 9.2, W, g=g, mat="concrete")
    T = Lines(); truss_span(T, -XE + .5, XE - .5, 100, DY - 9.2, 8.0, ZC - .6, "warren-v", inclined=False)
    T.flush(B, "truss", {"chords": .8, "web": .5, "floor beams": .5, "bracing": .3}, "steel", "the deck's TRUSSES, 8 m deep")
    deck(B, "deck", -XE - 60, XE + 60, DY, W, depth=1.2, rail="mesh", rail_h=1.4, lamp=60.0)
    B.about = ("DUGE BRIDGE (Beipanjiang Bridge), between Guizhou (-x) and Yunnan (+x), 2011-16: SOURCED -- the deck 565 m over the river, the highest in the world when opened; main span 720 m, 1,341 m in all; "
               "pylons 269 and 248 m; 27.9 m wide. WELL KNOWN: H-shaped concrete pylons on the shoulders of the gorge, a steel truss deck. ESTIMATED: the gorge's profile, 23 stays a "
               "side, side spans 240 m (the approach spans beyond them left out), the pylons' sections.")
    B.view(c=[0, 420, 0], L=1500); B.write()


@bridge
def most_snp():
    """MOST SNP, Bratislava: one leaning A pylon with a saucer restaurant on its head"""
    B = Bridge("bridges/most-snp", "Most SNP (UFO Bridge)", "1972-today", "Slovakia", "", mats={"steel": "bridge-grey", "cable": "bridge-white", "white": paint("concrete-white"), "glass": {"pattern": "materials/curtain wall", "palette": ["#5f7f92", "#a9c4d2", "#3c4a52", "#c9ced0"], "opacity": .55, "surface": "wall"}},
               facts={"main span": W_(303), "length": W_(430.8), "width": W_(21), "pylon": W_(84.6)})
    DY = 14.0; XL, XR = -215.4, 215.4; PX = 141.4     # (the pylon stands 74 m from the south end)
    LEAN = 17.0; TOP = 78.0
    g = shore(B, XL, XR, DY, 90.0, 60.0, cell=3.0, about="the Danube: the old town to the north (-x), Petrzalka to the south (+x)")
    y0 = foot(g, PX, 5.0); up = max(0.0, g(PX))
    B.add("pylon footings", box(12.0, 9.0, 3.0 + up - y0, [at1(PX, y0, s * 15.0) for s in (-1, 1)]), "concrete")
    zf = lambda y: 15.0 - 9.0 * (y - 2) / (TOP - 2); xf = lambda y: PX + LEAN * (y - 2) / (TOP - 2)
    for s in (-1, 1):
        B.add(f"pylon leg {s + 2}", leg_loft([(up + 2.9, xf(up + 2.9), s * 15.0, 3.0, 2.2), (TOP, xf(TOP), s * zf(TOP), 2.3, 1.7)]), "steel", "the PYLON: two steel legs leaning back toward Petrzalka, a lift in one and a stair in the other" if s > 0 else None)
    B.add("pylon struts", box(3.4, 13.4, 2.6, [at1(xf(TOP - 6), TOP - 7.0, 0)]), "steel")
    X = xf(TOP)
    # the saucer: a dish 32 m across, a glazed room, a flat roof with a terrace
    R = 16.0
    B.add("saucer foot", {"type": "column", "radius": 7.0, "height": .4, "sides": 48, "at": [at1(X, TOP - .1, 0)]}, "steel")
    B.add("saucer bowl", leg_loft([(TOP + .2, X, 0, 7.0, 7.0), (TOP + 2.6, X, 0, 14.0, 14.0), (TOP + 3.4, X, 0, R, R)], sides=48), "steel", "the SAUCER on the pylon's head that gave the bridge its name, UFO")
    B.add("restaurant floor", {"type": "column", "radius": R - .1, "height": .25, "sides": 48, "walked": True, "at": [at1(X, TOP + 3.35, 0)]}, "boards", "the restaurant's floor, 80 m over the Danube")
    B.add("restaurant glass", {"type": "enclosure", "plan": {"radius": R - .5, "sides": 48}, "height": 3.2, "thickness": .12, "openings": [], "at": [at1(X, TOP + 3.6, 0)]}, "glass", "the glass all round")
    B.add("restaurant core", {"type": "column", "radius": 3.0, "height": 3.25, "sides": 24, "at": [at1(X, TOP + 3.58, 0)]}, "white", "the lift and stair's core")
    tb = [(9.0, 2 * PI * k / 12) for k in range(12)] + [(12.6, 2 * PI * (k + .5) / 16) for k in range(16)]
    pts = [(X + r * math.cos(a), r * math.sin(a), a) for r, a in tb]
    B.add("table legs", {"type": "column", "radius": .06, "height": .7, "sides": 8, "at": [at1(x, TOP + 3.6, z) for x, z, a in pts]}, "steel2")
    B.add("tables", {"type": "column", "radius": .55, "height": .05, "sides": 20, "at": [at1(x, TOP + 4.28, z) for x, z, a in pts]}, "white", "the tables in two rings round the core")
    B.add("chairs", box(.45, .45, .46, [at1(x + .95 * math.cos(a + q), TOP + 3.6, z + .95 * math.sin(a + q)) for x, z, a in pts for q in (PI / 2, -PI / 2)]), "red")
    B.add("chair backs", box(.45, .07, .9, [at1(x + 1.15 * math.cos(a + q), TOP + 3.6, z + 1.15 * math.sin(a + q), PI / 2 - a - q) for x, z, a in pts for q in (PI / 2, -PI / 2)]), "red")
    B.add("saucer roof", {"type": "column", "radius": R + .3, "height": .5, "sides": 48, "walked": True, "at": [at1(X, TOP + 6.75, 0)]}, "steel", "the roof, the viewing terrace on it")
    ring = [[X + (R - .3) * math.cos(2 * PI * k / 48), (R - .3) * math.sin(2 * PI * k / 48)] for k in range(48)]
    rl = [[*[ring[k][0], TOP + 7.25 + h, ring[k][1]], *[ring[(k + 1) % 48][0], TOP + 7.25 + h, ring[(k + 1) % 48][1]]] for k in range(48) for h in (.55, 1.1)] + [[p[0], TOP + 7.2, p[1], p[0], TOP + 8.35, p[1]] for p in ring]
    B.add("terrace railing", bars(rl, .06), "rail")
    B.add("terrace head", {"type": "column", "radius": 3.0, "height": 2.6, "sides": 24, "at": [at1(X, TOP + 7.2, 0)]}, "white")
    B.add("mast", {"type": "column", "radius": .25, "height": 8.0, "sides": 10, "taper": .4, "at": [at1(X, TOP + 9.75, 0)]}, "steel")
    # three fore stays a side and the back stay to the anchorage in the south abutment
    st = []
    for xd in (PX - 70.0, PX - 145.0, PX - 215.0): st += [[X, TOP - 1.0, s * .8, xd, DY - .4, s * .8] for s in (-1, 1)]
    st += [[X, TOP - 1.0, s * z, XR - 4.0, DY - .4, s * z] for s in (-1, 1) for z in (.8, 1.8)]
    B.add("stays", bars(st, .42), "cable", "the STAYS along the deck's middle: three forward, one bundle back to the anchorage")
    B.add("pylon head beam", box(4.0, 14.0, 2.0, [at1(X, TOP - 2.0, 0)]), "steel")
    for k, xp in enumerate((XL + 46.0, )):
        f = foot(g, xp, 3.0); pier_column(B, f"bank pier {k + 1}", xp, f, DY - 4.6, "twin", w=3.0, d=3.0, gap=9.0)
    for s in (-1, 1): abutment(B, f"abutment {s + 2}", s * 215.4, s, DY - 4.6, 21.0, g=g, mat="concrete")
    stayed_deck(B, "deck", XL - 40, XR + 40, lambda x: DY, 21.0, 4.6, bottom_w=12.6, about="the DECK, a steel box 4.6 m deep with footways slung low beside it")
    railing(B, "deck railing", XL - 40, XR + 40, DY, [10.1, -10.1], "iron", 1.2)
    xa, xb = XL + 40, XR - 30
    B.add("footways", box(xb - xa, 3.0, .25, [at1((xa + xb) / 2, DY - 3.2, s * 9.6) for s in (-1, 1)], walked=False), "walk", "the footways under the road's edges")
    B.add("footway hangers", box(.2, .2, 2.9, [at1(xa + 4 + 8.0 * k, DY - 3.0, s * 10.1) for k in range(int((xb - xa) / 8)) for s in (-1, 1)]), "steel")
    in_order(B, "footway hangers", "footways", "stays")
    B.about = ("MOST SNP, Bratislava, over the Danube between the old town (-x) and Petrzalka (+x), Tesar, Lacko, Kusy, Slamen, 1967-72: SOURCED -- main span 303 m, 430.8 m long, 21 m wide, the pylon 84.6 m, double-decked "
               "(footways under the road). WELL KNOWN: one leaning A-shaped steel pylon, one plane of stays and no pier in the river, the saucer restaurant with a terrace on its roof. "
               "ESTIMATED: the lean (17 m), the saucer (32 m across), the stays' feet. NOT BUILT: the lift and the stair inside the legs, the footways' stairs.")
    B.view(c=[0, 40, 0], L=520); B.write()


@bridge
def puente_del_alamillo():
    B = Bridge("bridges/puente-del-alamillo", "Puente del Alamillo", "1992-today", "Spain", "", mats={"steel": "bridge-white", "cable": "bridge-white", "concrete": {"pattern": "stone/plaster", "palette": "concrete-white", "moss": False}},
               facts={"span": W_(200), "length": W_(250), "tower": W_(140), "lean from upright": W_(32)})
    DY = 10.0; PX = -100.0; XR = 100.0; A = math.radians(32)
    g = shore(B, PX - 25, XR, DY, 80.0, 60.0, cell=3.0, about="the Meandro de San Jeronimo, an old arm of the Guadalquivir")
    B.add("tower base", prism([(-26, 7.5), (14, 7.5), (14, -7.5), (-26, -7.5)][::-1], DY - 1.6 - foot(g, PX, 20.0), [at1(PX, foot(g, PX, 20.0), 0)]), "concrete", "the block the mast grows from, holding it down without back stays")
    H = 131.0; at_ = lambda t: (PX - 4.0 - H * t * math.tan(A), DY - 2 + H * t)
    B.add("mast", leg_loft([(at_(0)[1], at_(0)[0], 0, 7.4, 6.0), (at_(.12)[1], at_(.12)[0], 0, 5.6, 4.2), (at_(.9)[1], at_(.9)[0], 0, 3.6, 2.4), (at_(1)[1], at_(1)[0], 0, 1.6, 2.0)]), "concrete",
          "the MAST, 140 m high, leaning back 32 degrees from the upright: its own weight, steel filled with concrete, balances the deck with no stay behind it")
    st = []
    for k in range(13):
        x1 = PX + 34.0 + 12.4 * k; t = .235 + .058 * k; p = at_(t)
        st += [[p[0] + 2.0, p[1], s * 1.2, x1, DY + 1.2, s * 1.7] for s in (-1, 1)]
    B.add("stays", bars(st, .22), "cable", "thirteen pairs of STAYS, all parallel, like a harp")
    W = 32.0
    stayed_deck(B, "deck", PX - 60, XR + 40, lambda x: DY, W, 2.6, bottom_w=6.0, about="the DECK: a steel spine with ribs out to the carriageways")
    B.add("spine walk", box(200.0 + 20, 4.4, 1.6, [at1(5.0, DY - .05, 0)], walked=False), "walk", "the raised footway along the spine, between the stays")
    B.D.parts["spine walk"]["flatRoof"] = True
    B.add("ribs", box(.5, W - 5.0, 1.5, [at1(PX + 24 + 8.0 * k, DY - 2.4, 0) for k in range(22)]), "steel", "the ribs under the carriageways")
    railing(B, "deck railing", PX - 60, XR + 40, DY, [W / 2 - .3, -W / 2 + .3], "iron", 1.1)
    abutment(B, "abutment", XR, 1, DY - 2.6, W, g=g, mat="concrete")
    B.about = ("PUENTE DEL ALAMILLO, Seville, Santiago Calatrava for the Expo of 1992, 1989-92: SOURCED -- a span of 200 m, 250 m in all, the tower 140 m leaning back 32 degrees from the upright, no back stays. "
               "WELL KNOWN: thirteen pairs of parallel stays, white throughout, a raised footway along the spine. ESTIMATED: the deck 32 m wide at 10 m, the mast's section. NOT BUILT: the "
               "stair inside the mast, the viaduct to La Cartuja.")
    B.view(c=[0, 60, 0], L=330); B.write()


@bridge
def samuel_beckett_bridge():
    B = Bridge("bridges/samuel-beckett-bridge", "Samuel Beckett Bridge", "2009-today", "Ireland", "", mats={"steel": "bridge-white", "cable": "bridge-white"}, facts={"length": W_(120), "height": W_(48)})
    DY = 5.2; XL, XR = -60.0, 60.0; PX = -32.0
    g = shore(B, XL, XR, DY, 55.0, 40.0, cell=2.0, about="the Liffey between its quays: Sir John Rogerson's Quay to the south (-x), North Wall to the north (+x)")
    B.add("pivot pier", {"type": "column", "radius": 8.5, "height": DY - 1.7 + 2.0, "sides": 40, "at": [at1(PX, -2.0, 0)]}, "concrete", "the round pier the whole bridge TURNS on, through 90 degrees, to let ships by")
    # the pylon: a curve like a harp's, forward and up
    pt = lambda t: (PX + 3.0 - 20.0 * (t ** 1.9), DY + 42.5 * (1 - (1 - t) ** 1.25))
    n = 14; pl = [(pt(k / n)[0], pt(k / n)[1], 0) for k in range(n + 1)]
    B.add("pylon", leg_loft([(y - (.4 if i == 0 else 0), x, 0, 1.5 - .9 * i / n, 1.1 - .6 * i / n) for i, (x, y, _) in enumerate(pl)]), "steel", "the PYLON, a steel arm curving back to 48 m like the frame of a harp, Ireland's emblem")
    st = []
    for k in range(25):
        t = .22 + .76 * k / 24; p = pt(t); xd = PX + 12 + (XR - 6 - PX - 12) * k / 24; st.append([p[0], p[1], 0, xd, DY + .3, 0])
    B.add("fore stays", bars(st, .09), "cable", "twenty-five STAYS, the harp's strings")
    p = pt(1); B.add("back stays", bars([[pt(f)[0], pt(f)[1], 0, XL + 4 + 2.2 * j, DY - .3, s * 9.0] for j, f in enumerate((.99, .93, .86)) for s in (-1, 1)], .16), "cable", "the back stays to the short tail that balances it")
    stayed_deck(B, "deck", XL - 25, XR + 25, lambda x: DY, 27.0, 1.8, bottom_w=8.0, about="the DECK: four lanes, tram way and footways")
    B.add("median", box(80.0, 1.6, .35, [at1(16.0, DY - .05, 0)], walked=False), "steel")
    railing(B, "deck railing", XL - 25, XR + 25, DY, [13.2, -13.2], "mesh", 1.2)
    for s in (-1, 1): abutment(B, f"abutment {s + 2}", s * 60.0, s, DY - 1.8, 27.0, g=g, mat="stone2")
    B.about = ("SAMUEL BECKETT BRIDGE, Dublin, Santiago Calatrava, 2007-09: SOURCED -- 120 m long, 48 m high; a swing bridge. WELL KNOWN: the curved pylon and its strings drawn as a harp on its side, the deck turning on "
               "a pier near the south quay. ESTIMATED: 25 fore stays, the pylon's curve, 27 m width, the deck's level. BUILT closed to ships.")
    B.view(c=[0, 18, 0], L=160); B.write()


# ================================================================ HALF-THROUGH ARCHES
def half_through(B, g, *, span, foot_y, crown, dc, ds, zt, dy, width, n, rib="truss", sizes, deck_dep=1.4, about=None, z_spread=0.0, rail="iron", tracks=0, walks=0.0, x0, x1, under=None, shape="parabolic", lamp=40.0, in_plane=False):
    """an arch springing under its deck and rising over it: ribs `zt` from the middle from (+-span/2, foot_y) to `crown`
    (the rib's middle line), hangers down to the deck where it is over it and posts up where it is under; `in_plane`: the
    hangers of leaning ribs in the ribs' own plane, down to the deck's edges"""
    a = span / 2
    yb, yt = arch_ribs(B, "arch", -a, a, foot_y, crown - foot_y, dc, ds, zt, kind=rib, n=n, mat="steel", sizes=sizes, about=about, z_spread=z_spread, shape=shape, way=(dy - deck_dep, dy + HEADROOM["road"] + .5))
    H, P = [], []; ud = under or deck_dep
    zf = lambda x: zt + z_spread * abs(x / a) ** 2
    for i in range(1, n):
        x = -a + span * i / n
        for s in (-1, 1):
            if yb(x) > dy + 2.0: H.append([x, dy - deck_dep - .8, s * (zt + z_spread * (crown - dy + deck_dep) / (crown - foot_y) if in_plane else min(zf(x), width / 2 if z_spread else zt)), x, yb(x) + .3, s * zf(x)])
            elif yt(x) < dy - ud - 1.5: P.append([x, yt(x) - 1.2, s * zf(x), x, dy - ud - .6, s * (zf(x) if not z_spread else zt)])
    B.add("hangers", bars(H, .42), "steel", "the hangers, from the arch down to the deck")
    if P: B.add("arch posts", bars(P, 1.0), "steel", "the posts, up from the arch to the deck near its ends")
    cross = [-a + span * i / n for i in range(1, n) if yb(-a + span * i / n) > dy + 2.0 or yt(-a + span * i / n) < dy - ud - 1.5]
    B.add("cross girders", box(1.1, 2 * (zt + z_spread * (crown - dy + deck_dep) / (crown - foot_y) if in_plane else zt) + 1.2, 1.4, [at1(x, dy - deck_dep - 1.35, 0) for x in cross]), "steel", "the cross girders the hangers hold")
    deck(B, "deck", x0, x1, dy, width, depth=deck_dep, walks=walks, rail=rail, lamp=lamp, tracks=tracks)
    return yb, yt


def in_order(B, *starts):
    """the parts whose names begin so, last and in this order: as the load runs, what holds before what is held"""
    for st in starts: B.last([k for k in list(B.D.build) if k.startswith(st)])


@bridge
def lupu_bridge():
    B = Bridge("bridges/lupu-bridge", "Lupu Bridge", "2003-today", "China", "", mats={"steel": "bridge-white"}, facts={"span": W_(550), "height": W_(100), "deck width": W_(28.7), "clearance": W_(46)})
    DY = 50.0; A = 275.0; XE = 375.0
    g = shore(B, -XE, XE, DY, 110.0, 100.0, about="the Huangpu at Shanghai: Puxi to the north (-x), Pudong to the south (+x)")
    half_through(B, g, span=550, foot_y=6.0, crown=103.0, dc=6.0, ds=9.0, zt=16.8, z_spread=9.0, dy=DY, width=28.7, n=40, rib="box", sizes=2.5, x0=-XE - 40, x1=XE + 40, deck_dep=2.7,
                 about="the ARCH: two steel boxes 5 m wide leaning together, 550 m from foot to foot")
    ry = lambda x: 6.0 + 97.0 * (1 - (x / A) ** 2)
    B.add("arch ties", box(3.0, 32.0, 2.4, [at1(x, ry(x) - 1.2, 0) for x in [-110 + 20.0 * k for k in range(12)]]), "steel", "the box ties between the two ribs, over the road")
    for s in (-1, 1):
        x = s * A; y0 = foot(g, x, 10.0)
        B.add(f"foot block {s + 2}", box(26.0, 66.0, 11.0 + max(0, g(x)) - y0, [at1(x + s * 7.0, y0, 0)]), "concrete")
        # the side spans: a half arch back to the shore
        for sz in (-1, 1):
            B.add(f"side rib {s + 2} {sz + 2}", girder_loft(sorted([(s * (A + 2 + 96.0 * k / 8), 8.0 + (DY - 6.5 - 8.0) * (1 - (1 - k / 8) ** 2), sz * (25.8 - 9.0 * k / 8), 3.4, 2.5) for k in range(9)])), "steel")
        for k in range(1, 5):
            xp = s * (A + 100.0 * k / 5); yr = 8.0 + (DY - 14.5) * (1 - (1 - k / 5) ** 2)
            if DY - 2.7 - yr > 4: B.add(f"side posts {s + 2} {k}", box(1.6, 1.6, DY - 2.65 - yr, [at1(xp, yr, sz * (25.8 - 9.0 * k / 5)) for sz in (-1, 1)]), "steel")
            B.add(f"side cross {s + 2} {k}", box(1.8, 2 * (25.8 - 9.0 * k / 5) + 2.0, 1.6, [at1(xp, DY - 4.2, 0)]), "steel")
        abutment(B, f"abutment {s + 2}", s * XE, s, DY - 2.7, 28.7, g=g, mat="concrete")
    in_order(B, "side rib", "side posts", "side cross", "arch", "hangers", "cross girders", "deck")
    B.about = ("LUPU BRIDGE, Shanghai, over the Huangpu, 2000-03: SOURCED -- the arch 550 m, the longest in the world until 2009, 100 m high, the deck 28.7 m wide, 46 m clearance. WELL KNOWN: a steel box arch passing "
               "through its deck, the ribs leaning together, side spans of 100 m. ESTIMATED: the ribs' depth (6 to 9 m), their lean, the hangers' spacing. NOT BUILT: the 280 steps up the "
               "rib to the platform at the crown, the spiral ramps.")
    B.view(c=[0, 50, 0], L=850); B.write()

@bridge
def chaotianmen_bridge():
    B = Bridge("bridges/chaotianmen-bridge", "Chaotianmen Bridge", "2009-today", "China", "", mats={"steel": paint(RED)}, facts={"span": W_(552), "height": W_(142), "width": W_(36.5), "length": W_(1741)})
    DY = 62.0; A = 276.0; XE = A + 190.0; ZT = 15.0
    g = shore(B, -XE, XE, DY, 120.0, 110.0, about="the Yangtze at Chongqing")
    yb, yt = half_through(B, g, span=552, foot_y=52.0, crown=172.0, dc=14.0, ds=70.0, zt=ZT, dy=DY, width=28.0, n=34, sizes={"chords": 2.0, "web": 1.1, "bracing": .6}, x0=-XE - 40, x1=XE + 40, deck_dep=1.4,
                 about="the ARCH: two steel trusses, the longest arch span in the world when built, 142 m from its bearings to its crown")
    T = Lines()
    for s in (-1, 1):
        xs = [s * (A + 190.0 * k / 12) for k in range(13)]
        for z in (-ZT, ZT):
            bot = [[x, 18.0 + (DY - 13.6 - 18.0) * min(1, k / 7), z] for k, x in enumerate(xs)]; top = [[x, DY - 1.4 + 24.0 * max(0, 1 - k / 7), z] for k, x in enumerate(xs)]
            truss_face(T, bot, top, "warren-v", grp="web")
        for k in range(0, 13):
            T.add("bracing", [xs[k], 18.0 + (DY - 13.6 - 18.0) * min(1, k / 7), -ZT], [xs[k], 18.0 + (DY - 13.6 - 18.0) * min(1, k / 7), ZT])
        x = s * A; y0 = foot(g, x, 9.0)
        B.add(f"main pier {s + 2}", prism(cutwater_plan(16.0, 44.0, 9.0, "round"), 17.5 - y0, [at1(x, y0, 0)]), "concrete", "the river piers the bearings stand on" if s > 0 else None)
        abutment(B, f"abutment {s + 2}", s * XE, s, DY - 13.6, 34.0, g=g, mat="concrete")
    truss_span(T, -A, A, 34, DY - 13.4, 12.0, ZT, "warren-v", inclined=False)
    T.flush(B, "trusses", {"chords": 1.4, "web": .9, "bracing": .5, "floor beams": .6}, "steel", "the side spans' trusses and the ties at the lower deck's level")
    in_order(B, "arch", "hangers", "trusses", "cross girders", "deck")
    B.about = ("CHAOTIANMEN BRIDGE, Chongqing, over the Yangtze, 2004-09: SOURCED -- the arch span 552 m, 142 m from the middle supports to the arch's top, 36.5 m wide, 1,741 m in all; WELL KNOWN: a red steel truss arch "
               "through two decks (six lanes above, a metro below), side spans of 190 m. ESTIMATED: the truss's depths and panels, the deck's level. NOT BUILT: the metro on the lower deck, the approaches.")
    B.view(c=[0, 70, 0], L=1000); B.write()

@bridge
def bayonne_bridge():
    B = Bridge("bridges/bayonne-bridge", "Bayonne Bridge", "1931-today", "United States", "", mats={"steel": paint("steel"), "stone": "granite"}, facts={"span": W_(510.54), "width": W_(26), "clearance": W_(66), "length": W_(1762)})
    DY = 70.0; A = 255.27; XE = A + 260.0
    g = shore(B, -XE, XE, DY, 120.0, 100.0, about="the Kill Van Kull between Staten Island (-x) and Bayonne (+x)")
    half_through(B, g, span=510.54, foot_y=24.0, crown=92.0, dc=11.4, ds=20.5, zt=11.3, dy=DY, width=20.6, n=40, sizes={"chords": 1.5, "web": .8, "bracing": .5}, x0=-XE - 40, x1=XE + 40,
                 about="the ARCH: two steel trusses 510.5 m from bearing to bearing, the longest in the world until 1977")
    for s in (-1, 1):
        x = s * (A + 6); y0 = foot(g, x, 9.0)
        B.add(f"abutment block {s + 2}", box(24.0, 36.0, 16.6 + max(0, g(x)) - y0, [at1(x, y0, 0)]), "stone", "the abutments, left as bare steel frames over granite feet" if s > 0 else None)
        for k in range(0, 8):
            xp = s * (A + 14 + 32.0 * k); f = foot(g, xp, 3.0)
            if DY - 4.4 - f > 4: pier_column(B, f"approach pier {s + 2} {k + 1}", xp, f, DY - 4.4, "twin", w=3.0, d=2.6, gap=12.0, cap=(2.0, 3.0, 20.0))
        i_girders(B, f"approach girders {s + 2}", min(s * (A + 2), s * XE), max(s * (A + 2), s * XE), DY - 1.4, 3.0, [-7.5, -2.5, 2.5, 7.5])
        abutment(B, f"abutment {s + 2}", s * XE, s, DY - 4.4, 22.0, g=g, mat="stone")
    in_order(B, "arch", "hangers", "cross girders", "deck")
    B.about = ("BAYONNE BRIDGE, between Staten Island (-x) and New Jersey (+x), Othmar Ammann and Cass Gilbert, 1928-31, the roadway raised inside the arch 2013-17: SOURCED -- span 510.54 m, 26 m wide, 66 m clearance. "
               "WELL KNOWN: a parabolic truss arch, its crown 99 m over the water, the deck hung high in it since 2017. ESTIMATED: the bearings' height, the truss's depths, the approach piers. "
               "NOT BUILT: the shared path's lookouts.")
    B.view(c=[0, 50, 0], L=1000); B.write()

def stone_tower(B, name, x, z, y0, y1, w, d, mat="stone", cap=1.2, about=None):
    """a plain masonry tower, a plinth, a string course and a cornice"""
    B.add(name, box(w, d, y1 - y0, [at1(x, y0, z)]), mat, about)
    B.add(name + " cornice", box(w + 1.6, d + 1.6, cap, [at1(x, y1 - .05, z)]), mat)

@bridge
def tyne_bridge():
    B = Bridge("bridges/tyne-bridge", "Tyne Bridge", "1928-today", "England", "", mats={"steel": "bridge-green", "stone": "granite"}, facts={"span": W_(161.8), "length": W_(389), "width": W_(17), "clearance": W_(26)})
    DY = 28.0; A = 80.9; XE = 150.0
    g = shore(B, -XE, XE, DY, 60.0, 50.0, cell=2.5, about="the Tyne between Newcastle (-x) and Gateshead (+x)")
    half_through(B, g, span=161.8, foot_y=7.0, crown=55.0, dc=5.0, ds=17.0, zt=9.4, dy=DY, width=17.0, n=26, sizes={"chords": .9, "web": .45, "bracing": .3}, x0=-XE - 25, x1=XE + 25, walks=2.0, lamp=30.0,
                 about="the ARCH, a two-hinged steel truss 161.8 m from pin to pin, its crown 59 m over the river")
    for s in (-1, 1):
        x = s * (A + 9.0); y0 = foot(g, x, 9.0)
        B.add(f"hinge block {s + 2}", box(8.0, 27.0, 5.0 + max(0, g(s * A)) - foot(g, s * A, 4.0), [at1(s * (A + 2.6), foot(g, s * A, 4.0), 0)]), "stone")
        for sz in (-1, 1):
            z = sz * 13.6
            stone_tower(B, f"tower {s + 2} {sz + 2}", x + s * 2, z, y0, 43.0, 13.0, 8.6, about="the four TOWERS of Cornish granite over the abutments, meant as warehouses and never fitted out" if s > 0 and sz > 0 else None)
            B.add(f"tower attic {s + 2} {sz + 2}", box(10.0, 6.4, 3.4, [at1(x + s * 2, 44.0, z)]), "stone")
            B.add(f"tower windows {s + 2} {sz + 2}", screen([(-.8, 0), (.8, 0), (.8, 6.5), (-.8, 6.5)], .12, [at1(x + s * 2 + dx, y, z + sz * 4.32, 0) for dx in (-3.4, 0, 3.4) for y in (12.0, 21.0, 31.5) if y > g(x) + 1]), "dark")
        for k in range(1, 3):
            xp = s * (A + 16 + 27.0 * k); f = foot(g, xp, 2.0)
            if DY - 4 - f > 3: pier_column(B, f"approach pier {s + 2} {k}", xp, f, DY - 4.0, "twin", w=2.0, d=2.0, gap=9.0, cap=(1.4, 2.4, 14.0), mat="steel")
        i_girders(B, f"approach girders {s + 2}", min(s * (A + 2), s * XE), max(s * (A + 2), s * XE), DY - 1.4, 2.6, [-6.5, 0, 6.5])
        abutment(B, f"abutment {s + 2}", s * XE, s, DY - 4.0, 17.0, g=g)
    in_order(B, "arch", "hangers", "cross girders", "deck")
    B.about = ("TYNE BRIDGE, between Newcastle (-x) and Gateshead (+x), Mott, Hay and Anderson, built by Dorman Long, 1925-28: SOURCED -- arch span 161.8 m, 389 m in all, 17 m wide, 26 m clearance. WELL KNOWN: a green "
               "two-hinged truss arch, the little brother of Sydney's, with granite towers over the abutments. ESTIMATED: the crown (59 m), the truss's depths, the towers' size. NOT BUILT: the "
               "lifts and floors inside the towers, the far approaches.")
    B.view(c=[0, 28, 0], L=340); B.write()

@bridge
def hell_gate_bridge():
    B = Bridge("bridges/hell-gate-bridge", "Hell Gate Bridge", "1916-today", "United States", "", mats={"steel": paint(["#6e3a34", "#63332e", "#7b443d", "#542a26"]), "stone": "granite"}, facts={"span": W_(310), "width": W_(30.5), "clearance": W_(41.1)})
    DY = 44.0; A = 155.0; XE = 300.0
    g = shore(B, -XE, XE, DY, 90.0, 70.0, about="Hell Gate, the strait of the East River between Randalls Island (-x) and Astoria (+x)")
    half_through(B, g, span=310, foot_y=26.0, crown=81.0, dc=12.0, ds=42.0, zt=9.2, dy=DY, width=17.0, n=22, sizes={"chords": 1.9, "web": 1.0, "bracing": .5}, x0=-XE - 30, x1=XE + 30, tracks=3, lamp=None,
                 about="the ARCH: two steel trusses, the lower chord carrying, the upper one curving up again at the ends")
    for s in (-1, 1):
        x = s * (A + 11.0); y0 = foot(g, x, 9.0)
        B.add(f"tower foot {s + 2}", box(24.0, 42.0, DY - 1.4 - y0, [at1(x - s * 2.0, y0, 0)]), "stone", "the granite TOWERS, the arch thrusting against them" if s > 0 else None)
        for sz in (-1, 1): B.add(f"tower {s + 2} {sz + 2}", box(17.0, 10.0, 24.0, [at1(x, DY - 1.45, sz * 14.6)]), "stone")
        r = 9.4; out = [(-19.4, 24.0), (-19.4, 12.0), (-r, 12.0)] + [(-r * math.cos(PI * k / 12), 12.0 + r * math.sin(PI * k / 12)) for k in range(1, 12)] + [(r, 12.0), (19.4, 12.0), (19.4, 24.0)]
        B.add(f"tower arch {s + 2}", screen(out[::-1], 16.6, [at1(x + 8.3, DY + 10.6, 0, PI / 2)]), "stone", "the round arch over the tracks" if s > 0 else None)
        B.add(f"tower cornice {s + 2}", box(19.0, 41.0, 1.6, [at1(x, DY + 34.5, 0)]), "stone"); B.add(f"tower attic {s + 2}", box(15.0, 36.0, 4.0, [at1(x, DY + 36.0, 0)]), "stone")
        for k in range(1, 5):
            xp = s * (A + 21 + 26.0 * k); f = foot(g, xp, 2.0)
            if DY - 5 - f > 3: B.add(f"viaduct pier {s + 2} {k}", box(3.4, 15.0, DY - 4.35 - f, [at1(xp, f, 0)]), "concrete")
        i_girders(B, f"viaduct girders {s + 2}", min(s * (A + 21), s * XE), max(s * (A + 21), s * XE), DY - 1.4, 3.0, [-6.5, -2.2, 2.2, 6.5])
        abutment(B, f"abutment {s + 2}", s * XE, s, DY - 4.4, 17.0, g=g, mat="concrete")
    in_order(B, "arch", "hangers", "cross girders", "deck")
    B.about = ("HELL GATE BRIDGE, New York, Gustav Lindenthal and Henry Hornbostel, 1912-16, a railway bridge: SOURCED -- arch span 310 m (1,017 ft), 30.5 m wide, 41 m clearance; the model for Sydney's and the Tyne's. WELL "
               "KNOWN: a deep red truss arch between granite towers with a round arch over the tracks. ESTIMATED: the crown (87 m), the towers' size, three tracks. NOT BUILT: the 5 km of "
               "viaducts, the upper chord's turn-up at the towers.")
    B.view(c=[0, 40, 0], L=640); B.write()

@bridge
def dom_luis_i_bridge():
    B = Bridge("bridges/dom-luis-i-bridge", "Dom Luís I Bridge", "1886-today", "Portugal", "", mats={"steel": paint(["#5b6670", "#525c66", "#67727c", "#454e57"]), "stone": "granite"},
               facts={"arch span": W_(172), "upper deck": W_(395.25), "lower deck": W_(172), "width": W_(8)})
    DU, DL = 60.0, 11.5; A = 86.0; XE = 197.6
    prof = [(-XE - 50, DU - .3), (-XE, DU - .3), (-150, 52.0), (-122, 30.0), (-104, 11.2), (-84, 11.2), (-83, -1.5), (83, -1.5), (84, 11.2), (104, 11.2), (122, 30.0), (150, 52.0), (XE, DU - .3), (XE + 50, DU - .3)]
    g = site(B, -XE - 50, XE + 50, prof, 60.0, cell=2.0, wobble=0.0, rock=.9, about="the gorge of the Douro: the Ribeira of Porto to the north (-x), Vila Nova de Gaia to the south (+x)")
    ys = 12.0
    yb, yt = arch_ribs(B, "arch", -A, A, ys, 41.6, 8.0, 16.0, 4.0, kind="truss", n=22, pattern="x", mat="steel", sizes={"chords": .9, "web": .4, "bracing": .3}, z_spread=4.4,
                       about="the ARCH, wrought iron, 172 m from pier to pier and 44.6 m high, the widest of its kind when built")
    xs = [-66.0, -48.0, 48.0, 66.0]
    T = Lines(); th = 5.0
    truss_span(T, -XE, XE, 80, DU - 1.0 - th, th, 3.6, "x", inclined=False)
    T.flush(B, "upper truss", {"chords": .5, "web": .22, "floor beams": .3, "bracing": .2}, "steel", "the upper deck's lattice girder")
    P = Lines()
    for x in (-58.0, -34.0, 34.0, 58.0): lattice_pier(P, x, yt(x) - .4, DU - 6.0, 3.6, 8.0, 3.0, 7.2)
    for x in (-A - 5, A + 5): lattice_pier(P, x, 17.0, DU - 6.0, 6.0, 11.0, 4.0, 7.4)
    for x in (-140.0, 140.0): lattice_pier(P, x, g(x) + 1.4, DU - 6.0, 3.6, 8.0, 3.0, 7.4)
    P.flush(B, "lattice piers", {"legs": .5, "web": .2}, "steel", "the iron piers, on the arch and on the banks")
    # (the lower road runs through the masonry at the quays: the two stone gates)
    B.add("gate piers", box(9.0, 3.6, 17.2 - 9.0, [at1(s * (A + 5), 9.0, sz * 6.6) for s in (-1, 1) for sz in (-1, 1)]), "stone", "the granite piers at the quays, the lower road passing between them")
    B.add("gate lintels", box(9.0, 16.8, 1.2, [at1(s * (A + 5), 17.1, 0) for s in (-1, 1)]), "stone")
    B.add("arch seats", box(6.0, 5.0, 8.0, [at1(s * (A - 1.0), -2.0, sz * 9.6) for s in (-1, 1) for sz in (-1, 1)]), "stone")
    B.add("bank pier feet", box(6.0, 11.0, 5.0, [at1(x, g(x) - 3.5, 0) for x in (-140.0, 140.0)]), "stone")
    H = []
    for i in range(1, 22):
        x = -A + 2 * A * i / 22
        if yb(x) > DL + 6: H += [[x, DL - .6, s * 4.3, x, yb(x) + .2, s * (4.0 + 4.4 * (x / A) ** 2)] for s in (-1, 1)]
    B.add("lower hangers", bars(H, .22), "steel", "the lower deck's hangers")
    deck(B, "lower deck", -A - 20, A + 20, DL, 8.0, depth=1.0, walks=1.2, rail="iron", lamp=None, about="the LOWER DECK, 172 m, between the quays")
    deck(B, "upper deck", -XE - 20, XE + 20, DU, 8.0, depth=1.0, rail="iron", lamp=24.0, about="the UPPER DECK, 395 m, from the cathedral's hill to the Serra do Pilar: the metro and walkers")
    B.add("metro rails", box(2 * XE + 30, .08, .06, [at1(0, DU - .01, z + s * .72) for z in (-1.7, 1.7) for s in (-1, 1)]), "rail", "the metro's tracks, set flush")
    for s in (-1, 1): abutment(B, f"abutment {s + 2}", s * XE, s, DU - 6.0, 9.0, g=g)
    B.last([k for k in list(B.D.build) if k.startswith(("arch", "lattice piers", "upper", "lower hangers", "metro")) and k != "arch seats"])
    B.about = ("PONTE DOM LUIS I, Porto, over the Douro to Vila Nova de Gaia (+x), Theophile Seyrig, 1881-86: SOURCED -- the arch 172 m, the upper deck 395.25 m, the lower 172 m, 8 m wide. WELL KNOWN: one iron lattice "
               "arch with a road at its foot and another over its crown, lattice piers, granite gates at the quays. ESTIMATED: the decks' levels (60 and 11.5 m), the arch's depths, the "
               "banks. NOT BUILT: the houses of the Ribeira and Gaia.")
    B.view(c=[0, 34, 0], L=440); B.write()


# ================================================================ OF THEIR OWN KIND
@bridge
def juscelino_kubitschek_bridge():
    B = Bridge("bridges/juscelino-kubitschek-bridge", "Juscelino Kubitschek Bridge", "2002-today", "Brazil", "", mats={"steel": "bridge-white", "cable": "bridge-white", "concrete": {"pattern": "stone/plaster", "palette": "concrete-white", "moss": False}},
               facts={"length": W_(1200), "spans": {"value": [240, 240, 240], "src": "Wikipedia"}, "width": W_(24), "height": W_(60), "clearance": W_(18)})
    DY = 21.0; XE = 480.0; W = 24.0; S = 240.0
    g = shore(B, -XE, XE, DY, 90.0, 70.0, about="Lake Paranoa, Brasilia")
    feet = []
    for k in range(3):
        cx = (k - 1) * S; sg = 1 if k % 2 == 0 else -1; xa, xb = cx - S / 2 + 6, cx + S / 2 - 6; n = 40
        # the arch leaps over the road from one side to the other
        P = []
        for i in range(n + 1):
            u = 2 * i / n - 1; P.append([cx + u * (S / 2 - 6), 1.0 + 59.0 * (1 - u * u), sg * 24.0 * u])
        secs = []
        for i, (x, y, z) in enumerate(P):
            j0, j1 = max(0, i - 1), min(n, i + 1); sl = abs((P[j1][1] - P[j0][1]) / (P[j1][0] - P[j0][0]))
            secs.append((x, y, z, 2.0 * math.sqrt(1 + sl * sl), 3.0))
        B.add(f"arch {k + 1}", girder_loft(secs, n=40), "steel", "the three ARCHES, 60 m high, each crossing over the road from one side to the other, like a stone skipped on the water" if k == 0 else None)
        feet += [(P[0][0], P[0][2]), (P[-1][0], P[-1][2])]
        hl = []
        for i in range(8):
            for s in (-1, 1):
                t = (i + .5) / 8; xd = cx - S * .36 + S * .72 * t
                u = max(-.72, min(.72, (xd - cx) / (S / 2) * .9)); hl.append([cx + u * (S / 2 - 6), 1.0 + 59.0 * (1 - u * u), sg * 24.0 * u, xd, DY - .5, s * (W / 2 - .5)])
        B.add(f"stays {k + 1}", bars(hl, .16), "cable", "the stays, a twisting fan from the arch down to both edges of the deck" if k == 0 else None)
    B.add("arch feet", box(14.0, 11.0, 6.0, [at1(x, -2.0, z) for x, z in feet]), "concrete")
    for s in (-1, 1):
        for x in (s * 120.0, ):
            B.add(f"river pier {s + 2}", box(4.0, 14.0, DY - 3.0 + 2.05, [at1(x, -2.0, 0)]), "concrete")
        xs = [s * (360.0 + 60.0 * k) for k in range(0, 2)]
        for j, xp in enumerate(xs):
            f = foot(g, xp, 2.0)
            if DY - 3 - f > 2: B.add(f"approach pier {s + 2} {j + 1}", box(3.0, 12.0, DY - 2.95 - f, [at1(xp, f, 0)]), "concrete")
        abutment(B, f"abutment {s + 2}", s * XE, s, DY - 3.0, W, g=g, mat="concrete")
    stayed_deck(B, "deck", -XE - 40, XE + 40, lambda x: DY, W, 3.0, about="the DECK, 24 m wide")
    railing(B, "deck railing", -XE - 40, XE + 40, DY, [W / 2 - .3, -W / 2 + .3], "iron", 1.1)
    B.last([k for k in list(B.D.build) if k.startswith("stays")])
    B.about = ("PONTE JUSCELINO KUBITSCHEK, Brasilia, over Lake Paranoa, Alexandre Chan and Mario Vila Verde, 2000-02: SOURCED -- three arches of 240 m, 60 m high, 1,200 m in all, 24 m wide, 18 m clearance. WELL KNOWN: "
               "the arches cross the deck diagonally, each the other way from the last, the stays making a twisted plane. ESTIMATED: the feet 24 m from the middle, 8 stays an edge and arch, "
               "the approach spans (240 m a side built of them). NOT BUILT: the curve of the deck.")
    B.view(c=[0, 25, 0], L=1000); B.write()

@bridge
def gateshead_millennium_bridge():
    B = Bridge("bridges/gateshead-millennium-bridge", "Gateshead Millennium Bridge", "2001-today", "England", "", mats={"steel": "bridge-white", "cable": "bridge-white"}, facts={"span": W_(105), "length": W_(126), "width": W_(8)})
    A = 52.5; DY = 5.0
    g = site(B, -100, 100, [(-100, .3), (-90, DY - .2), (-A - 5, DY - .2), (-A - 4.4, -1.5), (A + 4.4, -1.5), (A + 5, DY - .2), (90, DY - .2), (100, .3)], 50.0, cell=1.0, wobble=0.0, about="the Tyne between the Newcastle quay (-x) and Gateshead (+x)")
    n = 36
    # the deck: a parabola in plan, bowing out downstream; the arch: a parabola leaning the other way over it
    dk = [(-A + 2 * A * i / n, DY + 1.6 * (1 - (2 * i / n - 1) ** 2), 21.0 * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
    R = [(dk[i], dk[i + 1]) for i in range(n)]
    for nm, z0, wd, y, m in (("cycle path", 1.4, 3.0, -.3, "walk"), ("footpath", -2.0, 3.2, 0.0, "boards")):
        B.add(nm, sweep([[x, h + y, z + z0] for x, h, z in dk], [[-wd / 2, -.3], [wd / 2, -.3], [wd / 2, 0], [-wd / 2, 0]], step=20.0, walked=True), m, {"cycle path": "the cyclists' path, a step lower on the outside", "footpath": "the footpath, inside"}[nm])
    B.add("deck box", sweep([[x, h - .3, z] for x, h, z in dk], [[-3.7, -.6], [-1.0, -1.4], [1.0, -1.4], [3.0, -.6], [3.0, -.3], [-3.7, -.3]], step=20.0), "steel", "the DECK, a steel box curved in plan")
    aL = math.radians(18); ZF = -5.3      # (the arch's feet stand beside the way, not on it)
    ar = [(-A + 2 * A * i / n, DY - 1.0 + 45.0 * (1 - (2 * i / n - 1) ** 2), ZF - 45.0 * math.tan(aL) * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
    secs = []
    for i, (x, y, z) in enumerate(ar):
        j0, j1 = max(0, i - 1), min(n, i + 1); sl = abs((ar[j1][1] - ar[j0][1]) / (ar[j1][0] - ar[j0][0])); u = abs(2 * i / n - 1)
        secs.append((x, y, z, (.8 + .5 * u) * math.sqrt(1 + sl * sl), .7 + .5 * u))
    B.add("arch", girder_loft(secs, n=40), "steel", "the ARCH, 50 m high, leaning away from the deck: arch and deck turn together on the pivots at their ends, like an eye opening, and ships pass under")
    B.add("stays", bars([[*ar[i], dk[i][0], dk[i][1] - .4, dk[i][2] - 3.7] for i in range(5, n - 4) if i % 2 == 0], .09), "cable", "the stays from the arch to the deck's inner edge")
    for s in (-1, 1):
        B.add(f"pivot {s + 2}", box(6.0, 13.4, DY - .4 + 2.0, [at1(s * (A + 2.0), -2.0, -1.2)]), "concrete", "the concrete feet with the pivots and rams" if s > 0 else None)
        B.add(f"landing {s + 2}", box(6.6, 10.0, .3, [at1(s * (A + 2.9), DY - .35, 0)], walked=True), "paving")
    rl = []
    for zz in (-3.6, 2.9):
        for a, b in R:
            for h in (.55, 1.1): rl.append([a[0], a[1] + h, a[2] + zz, b[0], b[1] + h, b[2] + zz])
            rl.append([a[0], a[1] - .5, a[2] + zz, a[0], a[1] + 1.12, a[2] + zz])
    B.add("railings", bars(rl, .06), "rail")
    in_order(B, "arch", "stays", "deck box", "cycle path", "footpath", "railings")
    B.about = ("GATESHEAD MILLENNIUM BRIDGE, WilkinsonEyre and Gifford, 1999-2001, for walkers and cyclists: SOURCED -- span 105 m, 126 m in all, 8 m wide, the first bridge to open by tilting. WELL KNOWN: a curved deck and "
               "a leaning arch joined by stays, both turning 40 degrees about their ends, the 'blinking eye'. ESTIMATED: the arch's height over the quay (about 45 m) and lean, the deck's "
               "bow (21 m). BUILT closed to ships.")
    B.view(c=[0, 20, 0], L=160); B.write()

@bridge
def royal_albert_bridge():
    B = Bridge("bridges/royal-albert-bridge", "Royal Albert Bridge", "1859-today", "England", "", mats={"steel": "bridge-grey", "stone": "granite"},
               facts={"main spans": {"value": [138.7, 138.7], "src": "Wikipedia"}, "length": W_(666.75), "height": W_(52.4), "clearance": W_(30.5)})
    DY = 34.0; S = 138.7; XE = 139.0 + 140.0
    g = shore(B, -XE, XE, DY, 60.0, 50.0, about="the Tamar between Plymouth (-x) and Saltash (+x)")
    ZT = 5.0
    f0 = foot(g, 0, 4.0)
    B.add("central pier", {"type": "column", "radius": 5.3, "height": 4.0 - f0, "sides": 32, "at": [at1(0, f0, 0)]}, "stone", "the central pier's foot: a granite drum built in a caisson on the bed of the river, 26 m under high water")
    B.add("central columns", {"type": "column", "radius": 1.5, "height": DY - 2.2 - 3.9, "sides": 8, "at": [at1(sx * 2.7, 3.9, sz * 2.7) for sx in (-1, 1) for sz in (-1, 1)]}, "steel", "four octagonal cast-iron columns on it")
    B.add("central head", box(9.0, 13.4, 1.0, [at1(0, DY - 2.25, 0)]), "steel")
    for s in (-1, 1):
        x = s * S; f = foot(g, x, 4.0)
        B.add(f"land pier {s + 2}", box(7.0, 14.0, DY - 1.25 - f, [at1(x, f, 0)]), "stone")
    # the portals the tubes land on
    for i, x in enumerate((-S, 0.0, S)):
        m = "steel" if x == 0 else "stone"; r = 2.75
        B.add(f"portal legs {i + 1}", box(5.6, 2.4, 9.6, [at1(x, DY - 1.3, sz * 5.0) for sz in (-1, 1)]), m)
        out = [(-6.2, 0.0), (-3.8, 0.0)] + [(-3.8 * math.cos(PI * k / 10), 2.2 * math.sin(PI * k / 10)) for k in range(1, 10)] + [(3.8, 0.0), (6.2, 0.0), (6.2, 8.6), (-6.2, 8.6)]
        B.add(f"portal head {i + 1}", screen(out, 5.6, [at1(x + 2.8, DY + 8.25, 0, PI / 2)]), m, "the PORTALS the trains pass through, the tubes landing on their heads, I. K. BRUNEL ENGINEER 1859 over the outer ones" if i == 0 else None)
    # the two trusses: a wrought-iron tube arching up, the chains sagging as much below
    yl = DY + 12.2
    for k, cx in enumerate((-S / 2, S / 2)):
        n = 24; a = S / 2 - 1.0
        up = lambda x: yl + 8.4 * (1 - ((x - cx) / a) ** 2); dn = lambda x: yl - 1.0 - 9.0 * (1 - ((x - cx) / a) ** 2)
        B.add(f"tube {k + 1}", girder_loft([(cx - a + 2 * a * i / n, up(cx - a + 2 * a * i / n), 0, 1.86, 2.55) for i in range(n + 1)], sides=20), "steel",
              "the TUBES, wrought iron, oval, 5.1 m wide and 3.7 m high, arching over the railway" if k == 0 else None)
        for sz in (-1, 1):
            for q in (0, .9):
                cable(B, f"chain {k + 1} {'n' if sz < 0 else 's'}{'' if not q else ' lower'}", [(cx - a + 2 * a * i / n, dn(cx - a + 2 * a * i / n) - q, sz * 3.6) for i in range(n + 1)], .16, "steel", "the CHAINS hung under each tube, pulling in as the tube thrusts out, so that nothing pushes at the piers" if k == 0 and sz < 0 and not q else None, chain=True)
        L, X = [], []
        for i in range(1, 12):
            x = cx - a + 2 * a * i / 12
            for sz in (-1, 1):
                L.append([x, DY - 1.4, sz * 3.6, x, up(x) - .2, sz * 2.3])
                if i < 11:
                    x2 = cx - a + 2 * a * (i + 1) / 12
                    X += [[x, dn(x), sz * 3.6, x2, up(x2) - .6, sz * 2.2], [x2, dn(x2), sz * 3.6, x, up(x) - .6, sz * 2.2]]
        B.add(f"standards {k + 1}", bars(L, .34), "steel", "the standards, from the deck through the chains to the tube" if k == 0 else None)
        B.add(f"bracing {k + 1}", bars(X, .1), "steel")
    for s in (-1, 1):
        for j in range(1, 7):
            xp = s * (S + 21.0 * j); f = foot(g, xp, 2.0)
            if DY - 3.4 - f > 2: B.add(f"approach piers {s + 2} {j}", box(3.0, 3.0, DY - 3.35 - f, [at1(xp, f, sz * 2.6) for sz in (-1, 1)]), "stone")
        i_girders(B, f"approach girders {s + 2}", min(s * (S + 3), s * XE), max(s * (S + 3), s * XE), DY - 1.0, 2.4, [-3.2, 3.2])
        abutment(B, f"abutment {s + 2}", s * XE, s, DY - 3.4, 9.0, g=g)
    i_girders(B, "deck girders", -S, S, DY - .95, 1.3, [-3.6, 3.6])
    deck(B, "deck", -XE - 20, XE + 20, DY, 6.4, depth=1.0, rail="iron", tracks=1, lamp=None, about="the single track, 30 m clear over the high water as the Admiralty asked")
    B.last([k for k in list(B.D.build) if k.startswith(("tube", "chain", "standards", "bracing"))])
    B.about = ("ROYAL ALBERT BRIDGE, over the Tamar between Plymouth (-x) and Saltash (+x), Isambard Kingdom Brunel, 1854-59, a railway bridge: SOURCED -- two main spans of 138.7 m (455 ft), 666.75 m in all, 52.4 m high, 30.5 m "
               "clearance. WELL KNOWN: lenticular trusses, an oval tube above and chains below, standing on masonry portals and one iron-columned pier in mid-river. ESTIMATED: the rise of tube and "
               "sag of chains, the portals' size, 11 standards a span. NOT BUILT: the far approach spans, the lettering, the road bridge of 1961 beside it.")
    B.view(c=[0, 28, 0], L=560); B.write()

@bridge
def clifton_suspension_bridge():
    B = Bridge("bridges/clifton-suspension-bridge", "Clifton Suspension Bridge", "1864-today", "England", "", mats={"steel": "bridge-grey", "cable": paint("bridge-grey"), "stone": "sandstone"},
               facts={"span": W_(214.05), "length": W_(412), "width": W_(9.4), "height over high water": W_(101), "towers over the deck": W_(26), "clearance": W_(75)})
    DY = 76.0; TX = 107.0; XE = 176.0; CZ = 3.55
    prof = [(-XE - 70, DY - .3), (-TX - 14, DY - .3), (-TX + 8, DY - 1.4), (-TX + 13, 60.0), (-66, 30.0), (-40, 5.0), (-26, -1.5), (30, -1.5), (46, 6.0), (62, 28.0), (78, 44.0), (92, 50.0), (112, 58.0), (TX + 20, DY - .3), (XE + 70, DY - .3)]
    g = site(B, -XE - 70, XE + 70, prof, 80.0, cell=2.5, wobble=5.0, rock=.8, about="the Avon Gorge: Clifton to the east (-x), Leigh Woods to the west (+x)")
    f = foot(g, TX, 10.0)
    B.add("leigh abutment", box(24.0, 16.0, DY - 1.0 - f, [at1(TX + 1.0, f, 0)]), "stone2", "the great abutment on the Leigh Woods side, 33 m of red sandstone with vaulted chambers inside")
    B.add("clifton abutment", box(14.0, 14.0, 20.0, [at1(-TX - 1.0, DY - 21.0, 0)]), "stone2")
    # the towers: battered legs, a tall parabolic opening for the road
    for s in (-1, 1):
        w0, w1 = 6.1, 4.9
        H = 24.5; op = lambda y: 2.9 * math.sqrt(max(0, 1 - max(0, y - 7.5) / 6.8 * max(0, y - 7.5) / 6.8)) if y < 14.3 else 0
        ys = [7.5 + 6.8 * math.sin(PI / 2 * k / 10) for k in range(11)]
        side = [(2.9, 0.0)] + [(2.9 * math.cos(PI / 2 * k / 10), ys[k]) for k in range(11)]
        out = [(-w0, 0.0)] + [(-x, y) for x, y in side] + [(x, y) for x, y in side[::-1][1:]] + [(w0, 0.0), (w1, H), (-w1, H)]
        B.add(f"tower {s + 2}", screen(out, 5.2, [at1(s * TX + 2.6, DY - .1, 0, PI / 2)]), "stone", "the TOWERS, 26 m over the road, rough Pennant stone, left without the sphinxes and iron plates Brunel drew" if s < 0 else None)
        B.add(f"tower cap {s + 2}", box(6.6, 11.6, 1.2, [at1(s * TX, DY + 24.3, 0)]), "stone")
    suspension(B, "chain", (-TX, TX), DY + 23.3, 21.3, DY, [-CZ, CZ], anchors=[(-XE, DY - .6), (XE, DY - .6)], side_sag=1.2, hanger=2.44, cable_r=.12, hanger_w=.05, chain=True, chains=3, chain_gap=.6, hang_side=False,
               saddle=(4.4, 1.0, 1.0), min_hanger=.3, hang_to=DY - .4, mat="steel", about="the CHAINS of wrought-iron eyebars, three a side, taken in part from Brunel's Hungerford Bridge")
    B.add("land saddles", box(5.0, 1.6, 2.2, [at1(s * XE, DY - 1.4, z) for s in (-1, 1) for z in (-CZ, CZ)]), "stone", "the land saddles, where the chains turn down into the rock")
    T = Lines(); truss_span(T, -TX + 2.6, TX - 2.6, 88, DY - 1.5, 1.4, CZ - .1, "x", inclined=False)
    T.flush(B, "girders", {"chords": .22, "web": .09, "floor beams": .16, "bracing": .08}, "steel", "the wrought-iron girders under the edges")
    deck(B, "deck", -TX - 30, TX + 30, DY, 6.2, depth=.3, rail="iron", rail_h=1.4, mat="boards", lamp=None, about="the DECK, timber planks")
    B.about = ("CLIFTON SUSPENSION BRIDGE, Bristol, over the Avon Gorge, Isambard Kingdom Brunel, begun 1831, finished 1864 by Hawkshaw and Barlow as his memorial: SOURCED -- span 214.05 m, 412 m in all, 9.4 m wide, the "
               "deck 75 m over high water, the towers 26 m over the deck. WELL KNOWN: three chains a side, 81 hangers a side, unlike towers in rough stone, the Leigh abutment. ESTIMATED: the "
               "gorge's profile, the chains' sag (21.3 m), the towers' openings. NOT BUILT: the footways outside the chains, the toll houses, the vaults in the abutment.")
    B.view(c=[0, 60, 0], L=420); B.write()


if __name__ == "__main__":
    ensure_setup()
    want = sys.argv[1:]; bad = []
    for k, fn in BRIDGES.items():
        if not want or any(w in k for w in want):
            try: fn()
            except ValueError as e: bad.append(k); print(k, "FAILED:", e)
    if bad: sys.exit(1)
