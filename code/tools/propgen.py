#!/usr/bin/env python3
"""PROPS (2026-10-02): the world's moving and carried things as items, out of the code that used to build them --
the sack (architecture.js sack), the mill's water wheel (waterWheel), the windmill's sail cross (index.html), the river
barge and its gangplank (architecture.js barge, freight.js), the cart wheel and the three cart bodies with their five
loads each (carts.js wheelDef, cartBody, load), the arrow (archery.js). Same dimensions as before, from the same
period sources; the game builds them through items.js now (architecture.js itemGroup / itemInstanced).

    python3 code/tools/propgen.py
"""
import json, math, os, sys
from potshapes import POTS, fit, rounded
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "modern"))
from kit import runs   # (2026-11-22: a cart's load, the woodpile's billets as `each` runs -- docs/items.md "Repeats")

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
ITEMS = os.path.join(ROOT, "assets", "items")
DARK, IRON, STAVE = "#4e3a24", "#3e3a38", "#9a7040"

from roundwares import round_wares   # (thrown, cast and stuffed things shaded round)


def write(path, doc):
    full = os.path.join(ITEMS, path + ".json")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        json.dump(round_wares(path, doc), f, indent=1, ensure_ascii=False)
        f.write("\n")


def item(name, category, about, params, materials, parts, markers=None, hold=None, era="-500-1900", region="everywhere"):
    d = {"kind": "item", "name": name, "category": category, "era": era, "region": region, "_about": about,
         "params": params, "materials": materials, "parts": parts}
    if markers: d["markers"] = markers
    if hold: d["hold"] = hold
    return d


def box(id_, mat, size, at, **k):
    return {"id": id_, "type": "box", "material": mat, "size": size, "at": at, **k}


def rod(id_, mat, r, a, b, sides=8, **k):
    return {"id": id_, "type": "rod", "material": mat, "r": r, "from": a, "to": b, "sides": sides, **k}


PROPS = {}

def cord_ring(id_, mat, r, tube, at, sides, seg=6, **k):
    """a cord, a rope or a lashing round something: a torus in the xz plane as an open LATHE of a hexagonal section (as
    craftgen's ring) -- `sides` round, matching the body it girds. items.js `ring` (a closed sweep smoothed to twice
    its 12..24 stations, 8 sides) made 512 triangles of a sack's neck cord and 768 of each rope round a rice bale.
    `seg`: the section's sides (2026-11-22: 3 for a rice bale's ropes -- 1.2 cm thick, half sunk in the straw, a
    triangle's or a hexagon's section the same at any distance a cart is seen from)"""
    prof = [[round(r + tube * math.cos(2 * math.pi * i / seg), 5), round(tube * math.sin(2 * math.pi * i / seg), 5)] for i in range(seg + 1)]
    return {"id": id_, "type": "lathe", "material": mat, "profile": prof, "sides": sides, "caps": False, "at": at, **k}

# ---- the sack: lying along x, its bottom at the origin, the tied neck at +x
PROPS["tools/sack"] = item("Sack", "tool", "a grain sack lying on its side, tied at the neck -- the mill's, a cart's load, the barge's cargo: one turned profile (the full belly, the gathered waist, the tied-off ear) sagging flat under its own weight, a cord round the neck",
    {}, {"cloth": "#c4a672", "neck": "#9c8258"}, [
        {"id": "sack", "type": "lathe", "material": "cloth", "sides": 12, "at": [-0.495, 0.238, 0, 0, 0, -90], "stretch": [1, 0.82, 0.98],
         "profile": [[0, 0], [0.18, 0.012], [0.265, 0.07], [0.29, 0.22], [0.285, 0.62], [0.25, 0.8], [0.15, 0.91], [0.07, 0.96], [0.062, 1.0], [0.085, 1.05], [0.05, 1.1], [0, 1.11]]},
        cord_ring("neck", "neck", 0.068, 0.014, [0.48, 0.238, 0, 0, 90, 0], 10)],
    hold={"grip": [0, 0.24, 0], "axis": [1, 0, 0], "face": [0, 1, 0]})

# ---- the sheaf: a bound bundle of cut corn lying along x, centred on the origin, its bottom at y 0 -- the butts at -x,
# the ears at +x fanning out past the band (a cart's harvest load: index.html CHORES)
PROPS["tools/sheaf"] = item("Sheaf", "tool", "a sheaf of corn bound with a twist of its own straw: the butts at -x, the ears fanning out at +x, a metre long -- the harvest wagon's load",
    {}, {"straw": "#d8bb62", "ears": "#c79f48", "band": "#a88a40"}, [
        rod("butts", "straw", 0.12, [-0.5, 0.15, 0], [0, 0.15, 0], 8, r0=0.12, r1=0.095),
        rod("ears", "ears", 0.12, [0, 0.15, 0], [0.5, 0.15, 0], 8, r0=0.095, r1=0.15),
        rod("band", "band", 0.1, [-0.06, 0.15, 0], [0.01, 0.15, 0], 8)],
    hold={"grip": [0, 0.15, 0], "axis": [1, 0, 0], "face": [0, 1, 0]})

# ---- the sack stood on its end, the neck up (tools/sack turned: an arch item turns only about y)
PROPS["tools/sack-standing"] = item("Sack (standing)", "tool", "a grain sack stood on its end, tied at the neck on top -- tools/sack rolled up, its bottom at the origin",
    {}, {}, [{"id": "sack", "use": "items/tools/sack", "at": [0.24, 0.495, 0, 0, 0, 90]}])

# ---- THE GOODS' VESSELS BY CULTURE (2026-11-03; assets/world/goods.json says which culture ships in which, freight.js
# and the cart loads below use them). Each stands upright on its foot at the origin unless said; sizes are the usual
# ones (sources in the notes): the game lays or carries them by goods.json's `rest` / `carry`.
# a TRANSPORT AMPHORA (Greek, Roman, Byzantine): plain, unglazed, a long ovoid body on a spike toe (Dressel 1 / Greek
# trade amphorae 0.6-1.1 m, ~25 l: here 0.74 m), a narrow neck stoppered with resin-sealed clay, two strap handles
# (2026-11-22: 12 sides, the handles 3 steps a span round 6 -- 1456 -> 974 triangles: fifteen of them in a gaulos's
#  hold, fourteen on a freight wagon, eighty on a Roman quay)
PROPS["tools/transport-amphora"] = item("Transport amphora", "tool", "a plain trade amphora for wine or oil: a long ovoid body on a spike toe, a narrow neck stoppered and sealed, two strap handles from the neck to the shoulder -- 0.74 m, its toe at the origin; shipped lying in straw, carried on the shoulder",
    {}, {"clay": {"pick": ["#b0643e", "#b98458", "#a85a38"]}, "seal": "#5a3a24"}, [
        {"id": "body", "type": "lathe", "material": "clay", "sides": 12, "profile": rounded([[0, 0], [.022, .004], [.03, .05], [.04, .1], [.1, .2], [.155, .32], [.17, .42], [.16, .52], [.12, .585], [.065, .625], [.048, .65], [.044, .7], [.058, .715], [.058, .735], [.04, .738]], 2)},
        {"id": "seal", "type": "lathe", "material": "seal", "sides": 10, "profile": [[.042, .726], [.042, .742], [0, .748]]},
        {"id": "handles", "type": "sweep", "material": "clay", "r": .013, "path": [[.045, .69, 0], [.1, .705, 0], [.13, .655, 0], [.125, .59, 0]], "mirror": "x", "seg": 3, "sides": 6}],
    hold={"grip": [0, .66, 0], "axis": [0, 1, 0], "face": [1, 0, 0]}, era="-800-700", region="the Mediterranean")
# a PITHOS: the great storage jar (Knossos, Akrotiri: 1-2 m), kept in a store, never shipped full -- here 1.35 m, a
# thick rolled rim, raised rope bands moulded round the belly
PROPS["tools/pithos"] = item("Pithos", "tool", "a great storage jar for grain, oil or wine: 1.35 m on a narrow foot, a broad belly with raised rope bands, a thick rolled rim -- set in a store's row, half its height in the ground or standing",
    {}, {"clay": {"pick": ["#a8603c", "#b07a52"]}}, [
        {"id": "body", "type": "lathe", "material": "clay", "sides": 18, "profile": rounded([[0, 0], [.2, 0], [.24, .04], [.38, .3], [.47, .6], [.46, .88], [.38, 1.1], [.29, 1.22], [.3, 1.27], [.34, 1.3], [.33, 1.35], [.27, 1.34]], 2)},
        {"id": "bands", "type": "ring", "material": "clay", "r": .475, "tube": .022, "at": [[0, .55, 0, 90, 0, 0], [0, .78, 0, 90, 0, 0]], "smooth": False, "stations": 18, "sides": 6},
        {"id": "lugs", "type": "ring", "material": "clay", "r": .05, "tube": .016, "at": [[.4, 1.0, 0, 0, 0, 0], [-.4, 1.0, 0, 0, 0, 0]], "smooth": False, "stations": 10, "sides": 6}],
    era="-2000-400", region="the Mediterranean")
# a STORAGE JAR (Egypt, the Islamic lands, India, the Maya): ovoid, a short neck, a small flat foot, two lug handles,
# the mouth tied over with cloth -- 0.62 m (the Egyptian "wine jar", the Maya olla, the Islamic zir in small)
PROPS["tools/storage-jar"] = item("Storage jar", "tool", "an earthenware jar for grain, oil, wine or water: ovoid on a small flat foot, a short neck, two lug handles, the mouth tied over with cloth -- 0.62 m, carried on the head or on the back, shipped standing in straw",
    {}, {"clay": {"pick": ["#ae6a44", "#a87a54", "#c4a07a", "#8a5a3a"]}, "cloth": "linen", "cord": "hemp"}, [
        {"id": "body", "type": "lathe", "material": "clay", "sides": 14, "profile": rounded([[0, 0], [.07, 0], [.1, .03], [.19, .17], [.22, .32], [.2, .45], [.12, .54], [.075, .565], [.075, .59], [.09, .61], [.07, .615]], 2)},
        {"id": "cover", "type": "lathe", "material": "cloth", "sides": 10, "profile": [[.095, .575], [.1, .61], [.07, .63], [0, .635]]},
        {"id": "tie", "type": "ring", "material": "cord", "r": .08, "tube": .008, "at": [0, .585, 0, 90, 0, 0], "smooth": False, "stations": 10, "sides": 4},
        {"id": "lugs", "type": "ring", "material": "clay", "r": .035, "tube": .012, "at": [[.17, .44, 0, 0, 0, 0], [-.17, .44, 0, 0, 0, 0]], "smooth": False, "stations": 6, "sides": 4}],
    hold={"grip": [0, .3, 0], "axis": [0, 1, 0], "face": [1, 0, 0]}, era="-3000-1900", region="Egypt, the Islamic lands, India, the Americas")
# a HAMPER: a big lidded basket of cane or palm, lashed shut (the porters' load in Egypt, India, China, the Maya) -- 0.55 m
PROPS["tools/hamper"] = item("Hamper", "tool", "a big round basket with a domed lid, woven of cane or palm leaf and lashed shut with cord -- 0.55 m; hollow, its lid (with the cross cord) lifted on its back edge by `open` onto the grain and fruit in it; carried on the head, on a pole or on the back by a tumpline",
    {"open": 0}, {"wicker": {"pick": ["cane", "reed", "straw"]}, "cord": "hemp", "grain": {"pick": ["#c9a85a", "#b8935a", "#8a6a3a"]}, "fruit": {"pick": ["#c8462a", "#d99a2a", "#7a9a3a"]}, "cloth": "linen"}, [
        {"id": "body", "type": "lathe", "material": "wicker", "sides": 14, "double": True, "caps": False, "profile": [[.2, 0], [.255, .07], [.27, .3], [.265, .46]]},
        {"id": "bottom", "type": "lathe", "material": "wicker", "sides": 14, "profile": [[.2, 0], [.2, .015]]},
        cord_ring("lashing", "cord", .272, .008, [0, .15, 0], 14),            # (14 sides round, unturned: on the body's own corners)
        cord_ring("lashing top", "cord", .277, .008, [0, .38, 0], 14),
        {"id": "cord ends", "type": "sweep", "material": "cord", "r": .007, "path": [[-.274, .38, 0], [-.281, .45, 0]], "mirror": "x", "seg": 1},
        {"id": "lid", "type": "hinge", "pivot": [0, .45, -.285], "axis": [1, 0, 0], "max": -110, "parts": [
            {"id": "lid", "type": "lathe", "material": "wicker", "sides": 14, "profile": [[.28, .45], [.28, .49], [.2, .53], [0, .55]]},
            {"id": "cross cord", "type": "sweep", "material": "cord", "r": .007, "path": [[-.281, .45, 0], [-.285, .47, 0], [-.18, .54, 0], [0, .558, 0], [.18, .54, 0], [.285, .47, 0], [.281, .45, 0]], "seg": 2}]},
        {"id": "grain", "type": "lathe", "material": "grain", "sides": 14, "profile": [[.262, .3], [.2, .33], [0, .34]], "inside": True},
        {"id": "fruit", "type": "sphere", "material": "fruit", "r": .045, "sides": 8, "at": [[.05, .345, .04], [-.06, .34, .08], [.1, .335, -.07], [-.02, .35, -.06], [-.12, .33, -.02]], "inside": True},
        {"id": "cloth", "type": "box", "material": "cloth", "size": [.2, .03, .14], "round": .012, "at": [.02, .335, .15, 20, 0, 0], "inside": True}],
    hold={"grip": [0, .55, 0], "axis": [1, 0, 0], "face": [0, 0, 1]}, era="-3000-1900")
# a BALE: goods (cloth, silk, cotton, wool, spice) sewn into canvas or matting and corded (the caravans' and the
# ports' freight from Basra to Canton) -- 0.9 x 0.5 x 0.6 m, its long side along x
PROPS["tools/bale"] = item("Bale", "tool", "a bale of cloth, cotton, silk or spice sewn into canvas or matting and corded both ways -- 0.9 x 0.5 x 0.6 m, its long side along x; carried on the back or the shoulder, shipped in courses",
    {}, {"cover": {"pick": ["canvas", "hemp", "#b8a27a", "#9a8a6a"]}, "cord": "hemp"}, [
        {"id": "bale", "type": "box", "material": "cover", "size": [.9, .5, .6], "at": [0, .25, 0], "round": .07},
        {"id": "cords across", "type": "box", "material": "cord", "size": [.025, .515, .615], "at": [[-.27, .25, 0], [0, .25, 0], [.27, .25, 0]]},
        {"id": "cord along", "type": "box", "material": "cord", "size": [.915, .515, .025], "at": [0, .25, 0]}],
    hold={"grip": [0, .25, 0], "axis": [1, 0, 0], "face": [0, 1, 0]}, era="-1000-1900")
# a TAWARA: the Japanese rice bale -- rice straw matting rolled round 60 kg of rice, its ends closed with straw lids
# (sandawara), roped round -- 0.75 m long, 0.5 m across, lying along x, its belly on the ground at the origin
PROPS["tools/straw-bale"] = item("Rice bale (tawara)", "tool", "a Japanese rice bale: rice-straw matting rolled round the rice, the ends closed with round straw lids, roped round in three places -- 0.75 m long, lying along x; carried on the shoulder, stacked on carts and boats",
    {}, {"straw": "straw", "rope": "hemp"}, [
        {"id": "roll", "type": "rod", "material": "straw", "r0": .22, "r1": .22, "from": [-.375, .25, 0], "to": [.375, .25, 0], "sides": 12},
        {"id": "belly", "type": "sphere", "material": "straw", "r": .25, "sides": 12, "at": [0, .25, 0], "stretch": [1.45, 1, 1]},
        {"id": "lids", "type": "rod", "material": "straw", "r": .2, "from": [-.39, .25, 0], "to": [-.37, .25, 0], "sides": 12, "mirror": "x"},
        cord_ring("ropes", "rope", .245, .012, [[-.24, .25, 0, 0, 90, 0], [0, .25, 0, 0, 90, 0], [.24, .25, 0, 0, 90, 0]], 12, seg=3)],   # (12 round as the roll is, 3 across: 72 triangles a rope, not 192 -- 18 bales on a freight wagon)
    hold={"grip": [0, .25, 0], "axis": [1, 0, 0], "face": [0, 1, 0]}, era="700-1900", region="Japan")
# a CRATE: boards nailed on battens (Europe's crates for crockery, glass, tools, fruit) -- 0.8 x 0.5 x 0.55 m
PROPS["tools/crate"] = item("Crate", "tool", "a wooden crate of boards nailed on corner battens, its lid nailed down -- 0.8 x 0.5 x 0.55 m, its long side along x; three boards a side with gaps between (the dark lining showing), three lid boards, cleats across the ends; hollow, its lid prised up on its back edge by `open` (as far as `lift`, degrees) onto bottles and stoneware jugs packed in straw; carried in the arms, stacked on carts",
    {"open": 0, "lift": 105}, {"boards": {"pick": ["planks-pine", "planks", "planks-grey"]}, "batten": "#6a4e32", "inside": "#3b2d1f", "straw": "straw", "glass": "#3f6a3a", "stoneware": "#b8a88a"}, [
        {"id": "floor", "type": "box", "material": "inside", "size": [.74, .02, .49], "at": [0, .025, 0]},
        {"id": "liner", "type": "box", "material": "inside", "size": [.74, .44, .01], "at": [0, .255, .24], "mirror": "z"},
        {"id": "liner ends", "type": "box", "material": "inside", "size": [.01, .44, .47], "at": [.365, .255, 0], "mirror": "x"},
        {"id": "straw", "type": "box", "material": "straw", "size": [.72, .1, .47], "round": .04, "at": [0, .08, 0], "inside": True},
        {"id": "bottles", "type": "lathe", "material": "glass", "sides": 8, "profile": [[0, 0], [.04, 0], [.04, .2], [.015, .26], [.015, .3], [0, .3]],
         "at": [[x, .1, z] for x in (-.25, -.12, .01) for z in (-.15, 0, .15)], "inside": True},
        {"id": "jugs", "type": "lathe", "material": "stoneware", "sides": 10, "profile": [[0, 0], [.07, 0], [.09, .1], [.08, .2], [.04, .26], [.045, .28], [0, .28]],
         "at": [[.19, .1, -.11], [.2, .1, .12]], "inside": True},
        {"id": "straw top", "type": "box", "material": "straw", "size": [.3, .06, .4], "round": .025, "at": [-.12, .33, 0, 0, 0, 6], "inside": True},
        {"id": "sides", "type": "box", "material": "boards", "size": [.8, .148, .02], "at": [[0, .08, .265], [0, .25, .265], [0, .42, .265]], "mirror": "z"},
        {"id": "ends", "type": "box", "material": "boards", "size": [.02, .148, .51], "at": [[.39, .08, 0], [.39, .25, 0], [.39, .42, 0]], "mirror": "x"},
        {"id": "lid", "type": "hinge", "pivot": [0, .5, -.27], "axis": [1, 0, 0], "max": "-lift", "parts": [   # (`lift`: how far it can rise -- 0 under another crate)
            {"id": "lid", "type": "box", "material": "boards", "size": [.8, .02, .175], "at": [[0, .49, -.183], [0, .49, 0], [0, .49, .183]]},
            {"id": "lid battens", "type": "box", "material": "batten", "size": [.04, .02, .5], "at": [[-.3, .47, 0], [.3, .47, 0]], "inside": True}]},
        {"id": "battens", "type": "box", "material": "batten", "size": [.05, .5, .05], "at": [[.39, .25, .26], [-.39, .25, .26], [.39, .25, -.26], [-.39, .25, -.26]]},
        {"id": "cleats", "type": "box", "material": "batten", "size": [.03, .05, .47], "at": [[.405, .04, 0], [.405, .46, 0]], "mirror": "x"}],
    hold={"grip": [0, .25, 0], "axis": [1, 0, 0], "face": [0, 1, 0]}, era="1300-1900", region="Europe")
# a TUB: the Chinese and Japanese cooper's tub (taru, tong) -- straight tapered staves bound with split-bamboo hoops,
# a lid, two staves standing up as ears with a rope between them to hang it from a carrying pole -- 0.5 m
PROPS["tools/tub"] = item("Tub", "tool", "a lidded wooden tub (taru, tong) of straight staves bound with split-bamboo hoops, two staves standing up as ears with a rope between them for the carrying pole -- 0.5 m; for oil, sauce, sake, pickles, salted fish",
    {}, {"wood": {"pick": ["pine", "oak", "#a07848"]}, "hoop": "bamboo", "rope": "hemp"}, [
        {"id": "staves", "type": "lathe", "material": "wood", "sides": 14, "double": True, "caps": False, "profile": [[.22, 0], [.25, .5]]},
        {"id": "bottom", "type": "lathe", "material": "wood", "sides": 14, "profile": [[.22, .01], [.22, .03]]},
        {"id": "lid", "type": "lathe", "material": "wood", "sides": 14, "profile": [[.24, .44], [.24, .47]]},
        {"id": "hoops", "type": "lathe", "material": "hoop", "sides": 14, "caps": False, "profile": [[.232, .07], [.236, .11]]},
        {"id": "hoop top", "type": "lathe", "material": "hoop", "sides": 14, "caps": False, "profile": [[.25, .4], [.255, .45]]},
        {"id": "ears", "type": "box", "material": "wood", "size": [.06, .16, .03], "at": [[.24, .56, 0], [-.24, .56, 0]]},
        {"id": "rope", "type": "sweep", "material": "rope", "r": .008, "path": [[-.24, .6, 0], [-.1, .66, 0], [0, .67, 0], [.1, .66, 0], [.24, .6, 0]]}],
    hold={"grip": [0, .66, 0], "axis": [1, 0, 0], "face": [0, 0, 1]}, era="-500-1900", region="China, Japan")
# the CARRYING POLE (biandan, tenbin-bo): a bamboo pole on the shoulder, a load hung from each end on cords. The
# porter's own counterweight -- a basket -- hangs behind; the piece he carries hangs in front from the front cords (the
# game hangs it there). Origin: where the pole lies on the shoulder; the pole along x (forward), the loads' feet `drop` below
PROPS["tools/carrying-pole"] = item("Carrying pole", "tool", "a bamboo carrying pole on the shoulder with a load on cords at each end: the front cords for the piece carried, a basket of the porter's own behind -- origin where it lies on the shoulder, along x; the loads' feet `drop` below it",
    {"drop": 1.12, "reach": .78, "top": .5}, {"pole": "bamboo", "cord": "hemp", "wicker": "cane"}, [
        {"id": "pole", "type": "rod", "material": "pole", "r": .02, "from": [-.92, 0, 0], "to": [.92, 0, 0], "sides": 6},
        *[{"id": f"cords {e} {j}", "type": "rod", "material": "cord", "r": .005, "from": [f"{sg} * reach", 0, 0], "to": [f"{sg} * reach + {dx}", "top - drop", dz], "sides": 3}
          for e, sg in (("front", 1), ("back", -1)) for j, (dx, dz) in enumerate(((.16, 0), (-.16, 0), (0, .16), (0, -.16)))],
        {"id": "basket", "type": "lathe", "material": "wicker", "sides": 12, "double": True, "caps": False, "at": ["0 - reach", "0 - drop", 0],
         "profile": [[.17, 0], [.2, .05], [.2, .42]]},
        {"id": "basket bottom", "type": "lathe", "material": "wicker", "sides": 12, "at": ["0 - reach", "0 - drop", 0], "profile": [[.17, 0], [.17, .015]]}],
    era="-500-1900", region="China, Japan, South-East Asia")
# the TUMPLINE: a broad strap round the load on the back and over the forehead (the Maya porters', and across Central
# America and the Himalaya) -- in the carrier's frame (origin at its feet, +x forward, +z its right): `hy` the
# forehead's height, `ly` the load's top behind the shoulders, `lx` how far back the load's front face is
PROPS["tools/tumpline"] = item("Tumpline", "tool", "a carrying strap (mecapal): a band over the forehead, its two cords down past the ears to the load on the back -- in the carrier's frame, its forehead at hy",
    {"hy": 1.62, "ly": 1.3, "lx": -.2}, {"band": "#8a6a44", "cord": "hemp"}, [
        {"id": "band", "type": "sweep", "material": "band", "r": .014, "path": [[-.02, "hy + 0.02", .085], [.085, "hy + 0.04", .05], [.1, "hy + 0.045", 0], [.085, "hy + 0.04", -.05], [-.02, "hy + 0.02", -.085]]},
        {"id": "cords", "type": "sweep", "material": "cord", "r": .007, "path": [[-.02, "hy + 0.02", .085], [-.08, "hy - 0.12", .13], ["lx", "ly", .16]], "mirror": "z"}],
    era="-1500-1900", region="the Americas")

# ---- the water wheel: axis along z through the origin, the axle running back (-z) through the wall to the pit wheel
PROPS["components/water-wheel"] = item("Water wheel", "components", "an undershot mill wheel: two rims of fourteen felloes on seven spokes each, paddle boards between them, the axle back through the wall to the pit wheel inside -- turned about z by the game",
    {"r": 3.05, "w": 1.2, "axleBack": 5.2, "axleFwd": 0.95, "paddles": 14},
    {"dark": DARK, "plank": "#7a5a36"}, [
        rod("hub", "dark", 0.22, [0, 0, "0 - (w + 0.3) / 2"], [0, 0, "(w + 0.3) / 2"], 10),
        rod("axle", "dark", 0.14, [0, 0, "0 - axleBack"], [0, 0, "axleFwd"], 8),
        {"id": "pit wheel", "use": "items/components/face-gear", "params": {"r": 1.05, "w": 0.16, "n": 24}, "at": [0, 0, "0 - axleBack + 0.3"]},   # (its cogs toward -z: into the wallower)
        box("felloes", "dark", ["2 * (r - 0.08) * 0.2282 + 0.02", 0.16, 0.1], [[0, 0, "w / 2"], [0, 0, "0 - w / 2"]], around={"n": 14, "r": "r - 0.08", "plane": "xy", "start": 12.857}),
        box("spokes", "plank", ["r - 0.08 - 0.28", 0.1, 0.08], [[0, 0, "w / 2", 0, 0, 90], [0, 0, "0 - w / 2", 0, 0, 90]], around={"n": 7, "r": "(r - 0.08 - 0.08 + 0.2) / 2", "plane": "xy"}),
        box("paddles", "plank", [0.6, 0.05, "w - 0.12"], [0, 0, 0, 0, 0, 90], around={"n": "paddles", "r": "r - 0.32", "plane": "xy"})])

# ---- the windmill's sail cross: about z, the arm upright at its own +y; the game turns it
PROPS["components/windmill-arm"] = item("Windmill arm", "components", "one arm of a sail cross: the whip (spar) up its +y and the cloth sail laced to its lattice beside it -- the LATTICE in front of the cloth: bars across every ~45 cm and the hemlath along its outer edge (a component of the sail cross)",
    {"R": 5.0}, {"wood": "#6a5236", "cloth": "canvas"}, [
        box("whip", "wood", [0.28, "R", 0.16], [0, "R / 2", 0]),
        box("sail", "cloth", [1.5, "R * 0.78", 0.07], [0.85, "R * 0.56", 0]),
        box("bars", "wood", [1.62, 0.07, 0.06], [[0.85, f"R * 0.17 + {i} * R * 0.78 / 9", 0.065] for i in range(10)]),
        box("hemlath", "wood", [0.08, "R * 0.79", 0.08], [1.62, "R * 0.56", 0.03])])
PROPS["components/windmill-sails"] = item("Windmill sails", "components", "the sail cross of a post or tower mill: four arms on the windshaft, R long, the shaft running back into the cap",
    {"R": 5.0}, {"wood": "#6a5236", "cloth": "canvas"}, [
        {"id": "arms", "use": "items/components/windmill-arm", "params": {"R": "R"}, "around": {"n": 4, "r": 0, "plane": "xy", "start": 90}},
        rod("windshaft", "wood", 0.24, [0, 0, 0.2], [0, 0, -1.6], 8)])

# ---- the river barge: +x forward, its deck at deckY; the hold's ten cargo places, the gangplank's foot
PROPS["ships/barge"] = item("River barge", "ships", "a flat river barge for freight: a long hull with a raked bow and stern, a plank deck, gunwales, the cabin aft with its roof, the tiller, bollards; ten cargo places on deck (`hold` markers), the gangplank hinged at the north gunwale (its foot a `plank` marker)",
    {"deckY": 0.63, "halfL": 5.4, "halfW": 1.7},
    {"hull": "planks", "deck": "deck", "dark": DARK}, [
        box("hull", "hull", [11, 1.4, 3.5], [0, -0.1, 0]),
        box("bow", "hull", [2.4, 1.1, 3.2], [6.0, 0.05, 0, 0, 0, 32]),
        box("stern", "hull", [2.0, 1.1, 3.2], [-6.0, 0.05, 0, 0, 0, -28]),
        box("deck", "deck", [10.8, 0.06, 3.3], [0, 0.6, 0]),
        box("gunwales", "dark", [11, 0.35, 0.12], [[0, 0.8, 1.7], [0, 0.8, -1.7]]),
        box("cabin", "hull", [2.2, 1.5, 2.2], [-4.0, 1.38, 0]),
        box("cabin roof", "dark", [2.5, 0.1, 2.5], [-4.0, 2.18, 0]),
        box("tiller", "dark", [1.8, 0.08, 0.08], [-5.6, 1.15, 0, 0, 0, -20]),
        rod("bollards", "dark", 0.11, [0, 0.6, 0], [0, 1.1, 0], 8, at=[[-2.5, 0, -1.55], [2.5, 0, -1.55]])],
    markers=[{"role": "hold", "at": [-2.5 + (i % 5) * 1.3, 0.63, -0.75 if i < 5 else 0.75], "data": {"i": i}} for i in range(10)]
            + [{"role": "plank", "at": [-0.5, 0.63, -4.1]}]
            # (2026-11-03, docs/ships.md: the anchors every ship carries -- the origin is the waterline here)
            + [{"role": "waterline", "at": [0, 0, 0], "data": {"draught": 0.8}},
               {"role": "moor", "at": [2.5, 1.1, -1.55], "data": {"end": "bow"}}, {"role": "moor", "at": [-2.5, 1.1, -1.55], "data": {"end": "stern"}},
               {"role": "gangplank", "at": [-0.5, 0.98, 1.7, -90], "data": {"side": "starboard", "deck": 0.63}},
               {"role": "gangplank", "at": [-0.5, 0.98, -1.7, 90], "data": {"side": "port", "deck": 0.63}},
               {"role": "helm", "at": [-5.0, 0.63, 0]}], era="1000-1900", region="Europe's rivers")
PROPS["components/gangplank"] = item("Gangplank", "components", "a plank to walk aboard, hinged at its origin, running 2.6 m along -z",
    {}, {"wood": "#7a5a36"}, [box("plank", "wood", [1.2, 0.06, 2.6], [0, 0, -1.3])])

# ---- the cart wheel: axis along z, centred on its axle; hub, radial spokes, iron-shod felloes
PROPS["components/cart-wheel"] = item("Cart wheel", "components", "a spoked cart wheel r in radius: hub, n radial spokes, iron-shod felloe segments -- rolled about z by the game",
    {"r": 0.75, "n": 12}, {"dark": DARK, "spoke": "#846040"}, [
        rod("hub", "dark", 0.1, [0, 0, -0.12], [0, 0, 0.12], 10),
        box("spokes", "spoke", ["r - 0.04 - 0.035 - 0.08", 0.04, 0.04], [0, 0, 0, 0, 0, 90], around={"n": "n", "r": "(0.08 + r - 0.04 - 0.035) / 2", "plane": "xy"}),
        box("felloes", "dark", ["2 * (r - 0.04) * sin(3.14159265 / n) / cos(3.14159265 / n) + 0.015", 0.08, 0.06], [0, 0, 0], around={"n": "n", "r": "r - 0.04", "plane": "xy", "start": "180 / n"})])

# ---- the three cart bodies and their loads (carts.js CART_SIZES, load): origin on the ground under the bed's centre, +x forward
CARTS = {
    "small": {"name": "Cart", "bedL": 1.6, "bedW": 1.05, "floor": 0.8, "side": 0.35, "seatX": 0.5, "wheels": [(-0.1, 0.75)]},
    "medium": {"name": "Farm wagon", "bedL": 2.8, "bedW": 1.4, "floor": 0.85, "side": 0.45, "seatX": 1.05, "wheels": [(1.05, 0.45), (-1.05, 0.6)]},
    "large": {"name": "Freight wagon", "bedL": 4.2, "bedW": 1.7, "floor": 0.95, "side": 0.6, "seatX": 1.75, "wheels": [(1.55, 0.6), (-1.55, 0.75)]},
}
BIG = {"r": 0.35, "h": 0.95, "bulge": round(1 - 0.29 / 0.35, 3)}
KEG = {"r": 0.21, "h": 0.55, "bulge": round(1 - 0.17 / 0.21, 3)}


def loads(size, floor):
    """the five load variants, as item placements: big casks lying across the bed (chocked pyramids), standing casks,
    kegs filling the gaps, grain sacks across the bed in two courses (carts.js load, the same numbers)"""
    out = {k: [] for k in range(6)}
    def big_lying(v, xs, y=None):
        y = floor + BIG["r"] if y is None else y
        for x in xs: out[v].append(("cask", BIG, [x, round(y, 4), -BIG["h"] / 2, 0, 90, 0]))
    top = floor + BIG["r"] + BIG["r"] * math.sqrt(3)
    def kegs_up(v, pts):
        for x, z in pts: out[v].append(("cask", KEG, [x, floor, z]))
    def big_up(v, pts):
        for x, z in pts: out[v].append(("cask", BIG, [x, floor, z]))
    def sacks(v, xs, course=0):
        for x in xs: out[v].append(("sack", None, [x, round(floor + course * 0.4, 4), 0, 90, 0, 0]))
    def sheaves(v, L, courses):   # (the harvest load, 5: sheaves across the bed, butts out to either side in turn, heaped)
        for c in range(courses):
            half = (L - 0.36) / 2 - c * 0.14
            n = int(round(2 * half / 0.28)) + 1
            for j in range(n): out[v].append(("sheaf", None, [round(-half + j * 0.28, 4), round(floor + c * 0.22, 4), 0, 90 if (j + c) % 2 else -90, 0, 0]))
    if size == "small":
        big_lying(0, [-0.15]); kegs_up(0, [(0.5, 0)])
        kegs_up(1, [(-0.45, 0.25), (-0.45, -0.25), (0.05, 0.25), (0.05, -0.25), (0.5, 0)])
        big_up(2, [(-0.35, 0), (0.4, 0)])
        sacks(3, [-0.55, -0.03, 0.49]); sacks(3, [-0.29, 0.23], 1)
        big_lying(4, [-0.3]); sacks(4, [0.35])
        sheaves(5, 1.6, 3)
    elif size == "medium":
        big_lying(0, [-0.95, -0.2, 0.55]); big_lying(0, [-0.575, 0.175], top)
        big_up(1, [(-0.85, 0), (-0.1, 0)]); kegs_up(1, [(0.55, 0.4), (0.55, 0), (0.55, -0.4)])
        kegs_up(2, [(-1, 0.45), (-1, 0), (-1, -0.45), (-0.55, 0.45), (-0.55, 0), (-0.55, -0.45), (-0.1, 0.45), (-0.1, 0), (-0.1, -0.45), (0.35, 0.2), (0.35, -0.2)])
        sacks(3, [-1.15, -0.63, -0.11, 0.41, 0.93]); sacks(3, [-0.89, -0.37, 0.15, 0.67], 1)
        big_lying(4, [-0.95, -0.2]); sacks(4, [0.45, 0.97])
        sheaves(5, 2.8, 4)
    else:
        big_lying(0, [-1.6, -0.85, -0.1, 0.65]); big_lying(0, [-1.225, -0.475, 0.275], top); kegs_up(0, [(1.3, 0.45), (1.3, -0.45)])
        big_up(1, [(-1.5, 0.38), (-1.5, -0.38), (-0.75, 0.38), (-0.75, -0.38), (0, 0.38), (0, -0.38), (0.75, 0.38), (0.75, -0.38)])
        big_lying(2, [-1.6, -0.85, -0.1]); kegs_up(2, [(0.55, 0.55), (0.55, 0), (0.55, -0.55), (1.0, 0.55), (1.0, 0), (1.0, -0.55)])
        xs = [-1.82, -1.3, -0.78, -0.26, 0.26, 0.78, 1.3, 1.82]; sacks(3, xs); sacks(3, [x + 0.26 for x in xs[:-1]], 1)
        big_lying(4, [-1.6, -0.85, -0.1]); big_lying(4, [-1.225, -0.475], top); sacks(4, [0.6, 1.12, 1.64]); sacks(4, [0.86, 1.38], 1)
        sheaves(5, 4.2, 4)
    cultural(out, size, floor)
    return out


def cultural(out, size, F):
    """the loads of the other cultures (2026-11-03; goods.json `loads` picks them per culture): 6 transport amphorae lying
    across the bed in a straw bed, two courses nested (how they travelled by cart and in ships' holds); 7 amphorae in
    front, sacks behind; 8 storage jars standing in straw with hampers; 9 bales in two courses; 10 crates in two courses
    and sacks; 11 tubs standing and bales; 12 Japanese rice bales (tawara) heaped in a pyramid"""
    S = CARTS[size]; L, W = S["bedL"], S["bedW"]
    x0, x1 = -L / 2 + 0.05, min(L / 2 - 0.05, S["seatX"] - 0.22)   # (behind the driver's board)
    def row(pitch, lo=x0, hi=x1):
        n = max(1, int((hi - lo) // pitch)); c = (lo + hi) / 2
        return [round(c + (i - (n - 1) / 2) * pitch, 4) for i in range(n)]
    put = lambda v, kind, at: out.setdefault(v, []).append((kind, None, [round(a, 4) for a in at]))
    straw = lambda v, h: put(v, "straw", [(x0 + x1) / 2, F + h / 2, 0, x1 - x0, h, W - 0.04])
    def amphorae(v, lo=x0, hi=x1):   # lying across, toes to alternate sides, the second course in the first's hollows
        xs = row(0.36, lo, hi)
        for c, xc in enumerate((xs, [(a + b) / 2 for a, b in zip(xs, xs[1:])])):
            for j, x in enumerate(xc):
                s = 1 if (j + c) % 2 else -1
                put(v, "transport-amphora", [x, F + 0.1 + 0.17 + c * 0.29, -s * 0.37, s * 90, 0, 0])
    straw(6, 0.12); amphorae(6)
    mid = x0 + (x1 - x0) * 0.62
    straw(7, 0.12); amphorae(7, x0 + (x1 - mid) + 0.05, x1)
    for x in row(0.52, x0, x0 + (x1 - mid)): put(7, "sack", [x, F, 0, 90, 0, 0])
    straw(8, 0.18)
    zs = [-W / 4, W / 4] if W >= 1.3 else [0]
    xs = row(0.48)
    for j, x in enumerate(xs):
        for z in zs: put(8, "hamper" if (j % 3 == 2) else "storage-jar", [x, F + 0.02, z])
    for c in range(2):
        for x in row(0.58 if c == 0 else 0.62, x0 + c * 0.25, x1 - c * 0.05): put(9, "bale", [x, F + c * 0.5, 0, 0, 90, 0])
    xc = row(0.6, x0, x0 + (x1 - x0) * 0.7)
    for c in range(2):   # (standing lid up, long side across; a crate with another on it keeps its lid down, the front one stops upright against the course above)
        for k, x in enumerate(xc if c == 0 else xc[:-1]):
            out.setdefault(10, []).append(("crate", ({"lift": 0} if k < len(xc) - 1 else {"lift": 88} if len(xc) > 1 else None) if c == 0 else None, [round(x + c * 0.1, 4), round(F + c * 0.5, 4), 0, 90, 0, 0]))
    for x in row(0.52, x0 + (x1 - x0) * 0.72, x1): put(10, "sack", [x, F, 0, 90, 0, 0])
    xt = row(0.56, x0, x0 + (x1 - x0) * 0.6)
    for x in xt:
        for z in ([-W / 4 + 0.03, W / 4 - 0.03] if W >= 1.3 else [0]): put(11, "tub", [x, F, z])
    for x in row(0.6, x0 + (x1 - x0) * 0.62, x1): put(11, "bale", [x, F, 0, 0, 90, 0])
    xb = row(0.45)   # (side by side, touching: two even on the small cart)
    for c in range(3):
        for x in xb: put(12, "straw-bale", [x, F + c * 0.39, 0, 0, 90, 0])
        xb = [(a + b) / 2 for a, b in zip(xb, xb[1:])]   # (the next course in this one's hollows)


for size, S in CARTS.items():
    L, W, F, H = S["bedL"], S["bedW"], S["floor"], S["side"]
    parts = [
        box("bed", "wood", [L, 0.06, W], [0, F - 0.03, 0]),
        box("sides", "wood", [L, H, 0.05], [[0, F + H / 2, W / 2 + 0.025], [0, F + H / 2, -W / 2 - 0.025]]),   # (an item's box is placed by its centre)
        box("headboard", "wood", [0.05, H, W + 0.1], [[L / 2 + 0.025, F + H / 2, 0], [-L / 2 - 0.025, F + H / 2, 0]]),
        box("driver's board", "dark", [0.42, 0.05, W - 0.1], [S["seatX"], F + 0.44, 0]),
        box("board legs", "dark", [0.05, 0.42, 0.06], [[S["seatX"], F + 0.21, W / 2 - 0.1], [S["seatX"], F + 0.21, -W / 2 + 0.1]]),
        box("footboard", "dark", [0.36, 0.04, W - 0.2], [L / 2 + 0.2, F + 0.08, 0]),
    ]
    for i, (x, r) in enumerate(S["wheels"]):
        parts.append(rod(f"axle {i + 1}", "dark", 0.05, [x, r, -(W + 0.5) / 2], [x, r, (W + 0.5) / 2], 8))
        bh = max(0.04, F - 0.06 - r)
        parts.append(box(f"bolster {i + 1}", "dark", [0.16, round(bh, 4), W * 0.8], [x, round((F - 0.06 + r) / 2, 4), 0]))
    if len(S["wheels"]) > 1:
        parts.append(box("reach", "dark", [L - 0.4, 0.08, 0.12], [0, F - 0.11, 0]))
    for v, pieces in loads(size, F).items():
        load = []
        for j, (kind, P, at) in enumerate(pieces):
            if kind == "cask": load.append({"id": f"load {v} cask {j + 1}", "use": "items/furniture/cask", "params": P, "at": at, "when": {"load": v}, "seed": j})
            elif kind == "straw": load.append(box(f"load {v} straw", "straw", at[3:], at[:3], when={"load": v}))   # (the bed of straw the jars stand in)
            elif kind != "sack" and kind != "sheaf": load.append({"id": f"load {v} {kind} {j + 1}", "use": f"items/tools/{kind}", **({"params": P} if P else {}), "at": at, "when": {"load": v}, "seed": j})
            else: load.append({"id": f"load {v} {kind} {j + 1}", "use": f"items/tools/{kind}", "at": at, "when": {"load": v}})
        # (each kind's run -- a course of sacks, a block of kegs -- one `each` part: the same pieces, seeds and places)
        # (a crate's and a hamper's lids fold too: their joints are named by the copy, "load 10 crate#2.lid" -- docs/items.md)
        n = {}
        for q in runs(f"load {v}", load, key=lambda q: (q.get("use"), json.dumps(q.get("params"))), least=2):
            if "each" in q:   # (named by what it lays: "load 0 cask", "load 0 cask 2", ..)
                name = f"load {v} {q['use'].rsplit('/', 1)[1].replace('furniture/', '')}"
                n[name] = n.get(name, 0) + 1
                q["id"] = name if n[name] == 1 else f"{name} {n[name]}"
            parts.append(q)
    PROPS[f"components/cart-{size}"] = item(S["name"], "components", f"the body of a {S['name'].lower()} ({L} m bed on {len(S['wheels'])} axle(s)): bed, sides, head- and tailboards, the driver's board, footboard, axles and bolsters -- its wheels apart (components/cart-wheel), and its LOAD by `load` (0..4: casks lying in chocked pyramids, standing casks, kegs, sacks in two courses; 5 sheaves heaped, the harvest's, never on the road; 6..12 the other cultures' -- amphorae in straw, amphorae and sacks, jars and hampers, bales, crates and sacks, tubs and bales, rice bales, as assets/world/goods.json picks them; -1 empty)",
        {"load": 0, "seatTop": round(F + 0.465, 4), "seatX": S["seatX"], "bedL": L, "bedW": W, "floor": F, "side": H,
         **{k: v for i, (x, r) in enumerate(S["wheels"]) for k, v in ((f"axle{i + 1}X", x), (f"wheel{i + 1}R", r))}}, {"wood": {"pick": ["#7a5a36", "#6f5433", "#846040", "#6a4a2c"]}, "dark": DARK, "straw": "straw"}, parts)

# ---- the arrow: its tip at the origin, the shaft back along -x
PROPS["weapons/arrow"] = item("Arrow", "weapon/missile", "a war arrow: an iron bodkin head, a 76 cm shaft, two crossed fletchings -- its tip at the origin, back along -x",
    {}, {"shaft": "#9a7a4a", "head": "#5e6266", "fletch": "#d8d0c0", "cock": "#b03a2e"}, [
        rod("shaft", "shaft", 0.0045, [-0.8, 0, 0], [-0.04, 0, 0], 5),
        {"id": "head", "type": "rod", "material": "head", "r0": 0.009, "r1": 0.0005, "sides": 4, "from": [-0.05, 0, 0], "to": [0, 0, 0]},
        {"id": "fletch", "type": "plate", "material": "fletch", "thick": 0.001, "at": [0, 0, 0], "outline": [[-0.79, 0.022], [-0.79, -0.022], [-0.68, 0]]},
        {"id": "cock feather", "type": "plate", "material": "cock", "thick": 0.001, "at": [0, 0, 0, 0, 90, 0], "outline": [[-0.79, 0.022], [-0.79, -0.022], [-0.68, 0]]}],
    hold={"grip": [-0.72, 0, 0], "axis": [1, 0, 0], "face": [0, 1, 0]})


# ---- ALTERNATIVES (2026-10-02): the code-built versions of things the catalogue already had, kept as assets beside them
# (the game uses these: they are what it always drew) -- the fisherman's rowing boat (beside ships/skiff), its oars, the
# plain rod (beside tools/fishing-rod), the two-frustum stave barrel (beside furniture/cask), the tableware's mug, jug,
# bucket and trough and the plain foods on its plates (beside tools/pitcher, tools/bucket, food/*)
PROPS["ships/fisher-boat"] = item("Fisherman's boat", "ships", "the fisherman's rowing boat, 3.6 x 1.5 m: a box hull with a raked bow and stern, the dark bilge, two thwarts, the creel -- bow along +x, its origin at the waterline's centre (an alternative to ships/skiff)",
    {}, {"hull": "#4e3a24", "plank": "#7a5a36", "bilge": "#3a2a18", "creel": "#b8965a"}, [
        # (the hull open: its bottom up to the waterline, two sides and two ends -- whole, it buried the bilge and the
        #  deck its markers stand on: test/hiddencheck.mjs, 2026-12-01)
        box("hull", "hull", [3.6, 0.275, 1.5], [0, -0.1375, 0]),
        box("sides", "hull", [3.6, 0.55, 0.06], [[0, 0, 0.72], [0, 0, -0.72]]),
        box("ends", "hull", [0.06, 0.55, 1.38], [[1.77, 0, 0], [-1.77, 0, 0]]),
        box("bow", "hull", [1.0, 0.5, 1.3], [2.0, 0.12, 0, 0, 0, 30]),
        box("stern", "hull", [0.8, 0.45, 1.3], [-1.9, 0.08, 0, 0, 0, -22]),
        box("bilge", "bilge", [3.2, 0.04, 1.2], [0, 0.02, 0]),
        box("thwarts", "plank", [0.25, 0.05, 1.4], [[-0.7, 0.3, 0], [0.6, 0.3, 0]]),
        box("creel", "creel", [0.5, 0.3, 0.6], [1.2, 0.19, 0.3])],   # (the creel on the bilge: it stood 11 cm over it)
    markers=[{"role": "waterline", "at": [0, 0, 0], "data": {"draught": 0.28}},   # (2026-11-03, docs/ships.md: the origin is the waterline)
             {"role": "moor", "at": [2.3, 0.4, 0], "data": {"end": "bow"}}, {"role": "moor", "at": [-2.2, 0.32, 0], "data": {"end": "stern"}},
             {"role": "gangplank", "at": [0, 0.3, 0.75, -90], "data": {"side": "starboard", "deck": 0.02}},
             {"role": "gangplank", "at": [0, 0.3, -0.75, 90], "data": {"side": "port", "deck": 0.02}},
             {"role": "hold", "at": [1.2, 0.04, -0.3], "data": {"i": 0, "floor": 0.04}},
             {"role": "helm", "at": [-0.7, 0.33, 0]}], era="-500-1900", region="everywhere")
PROPS["components/fisher-oar"] = item("Oar", "components", "a rowing boat's oar, hinged at its origin (the gunwale): the handle inboard, the loom and blade outboard along +z (`side` -1: along -z) -- components/oar turned onto z",
    {"side": 1}, {"loom": "#7a5a36", "blade": "#6a4a2c"}, [
        {"id": "oar", "use": "items/components/oar", "at": [0, 0, "side * -0.4", "side * -90", 0, 0], "materials": {"wood": "loom"},
         "params": {"l": 2.65, "r": 0.025, "taper": 1, "sides": 6, "loomL": 2.6, "bladeL": 0.5, "bladeW": 0.14, "bladeT": 0.03}}])
PROPS["tools/fishing-pole"] = item("Fishing pole", "tool", "a plain rod cut from a sapling, 2.4 m, thick at the hand -- along +y from its origin (an alternative to tools/fishing-rod)",
    {}, {"wood": "#8a6a3a"}, [{"id": "pole", "type": "rod", "material": "wood", "r0": 0.014, "r1": 0.006, "sides": 5, "from": [0, 0, 0], "to": [0, 2.4, 0]}],
    hold={"grip": [0, 0.3, 0], "axis": [0, 1, 0], "face": [1, 0, 0]})
PROPS["components/fishing-line"] = item("Fishing line", "components", "a fishing line hanging 1.8 m from its origin (the rod's tip) -- the game stretches it to the water",
    {}, {"line": "#d8d8d0"}, [{"id": "line", "type": "rod", "material": "line", "r0": 0.004, "r1": 0.004, "sides": 3, "from": [0, 0, 0], "to": [0, -1.8, 0]}])
PROPS["furniture/barrel"] = item("Barrel", "furniture/storage", "a stave barrel: two frustums meeting at the belly, iron hoops at the chimes and quarters -- stood on its end, its foot at the origin; `h`, `belly`, `head` (big 0.95 / 0.35 / 0.29, a keg 0.55 / 0.21 / 0.17; an alternative to furniture/cask)",
    {"h": 0.95, "belly": 0.35, "head": 0.29, "hoop1": 0.06, "hoop2": 0.3, "hoop3": 0.65, "hoop4": 0.89},
    {"stave": "#9a7040", "hoop": "#4a4644"}, [
        {"id": "staves", "type": "lathe", "material": "stave", "sides": 12, "profile": [["head", 0], ["belly", "h / 2"], ["head", "h"]]},
        {"id": "hoops", "type": "lathe", "material": "hoop", "sides": 12, "caps": False,
         "profile": [["head + (belly - head) * (1 - abs(t - h / 2) / (h / 2)) + 0.012", "t - 0.0225"], ["head + (belly - head) * (1 - abs(t - h / 2) / (h / 2)) + 0.012", "t + 0.0225"]],
         "_about": "(one hoop per t: the four below)"}], era="-100-1900", region="Europe")
# (the hoops' t: written out, one part each -- an item's expressions have no loop)
PROPS["furniture/barrel"]["parts"] = [PROPS["furniture/barrel"]["parts"][0]] + [
    {"id": f"hoop {k}", "type": "lathe", "material": "hoop", "sides": 12, "caps": False,
     "profile": [[f"head + (belly - head) * (1 - abs(hoop{k} * h / 0.95 - h / 2) / (h / 2)) + 0.012", f"hoop{k} * h / 0.95 - 0.0225"],
                 [f"head + (belly - head) * (1 - abs(hoop{k} * h / 0.95 - h / 2) / (h / 2)) + 0.012", f"hoop{k} * h / 0.95 + 0.0225"]]} for k in (1, 2, 3, 4)]
# (components/meal-chute, a sloping plank, retired 2026-11-22: the water mill's and the windmill's meal chute is the
#  building's own upright duct from the tun down into the meal bin -- architecture/village/watermill, architecture/windmill)
# the tableware: a vessel's WALLS are one lathe (id "walls": the drink's level reads its inside from it, tableware.js),
# its floor `floor` thick; a trough's box by w, h, d, t, floor
def vessel(key, name, about, profile, floor, colour):
    PROPS["tableware/" + key] = item(name, "tableware", about, {"floor": floor}, {"ware": colour}, [
        {"id": "walls", "type": "lathe", "material": "ware", "sides": 10, "caps": False, "double": True, "profile": profile},
        {"id": "floor", "type": "lathe", "material": "ware", "sides": 10, "profile": [[profile[0][0], 0], [profile[0][0], floor]]}])
vessel("mug", "Mug", "a stoneware mug, open: you see the ale in it", [[0.045, 0], [0.045, 0.12]], 0.008, "#8b6a4a")
vessel("jug", "Jug", "a stoneware jug: a belly, then a mouth wider than its foot", [[0.065, 0], [0.085, 0.15], [0.075, 0.25]], 0.008, "#6f5a46")
vessel("bucket", "Wooden bucket", "a wooden bucket, the fountain's", [[0.11, 0], [0.13, 0.3]], 0.02, "#6b4a2c")
# ---- Greek pots: a lathe wrapped by a painting along its whole profile (items.js `wrap`), a few paintings picked by seed;
# their shapes and where each picture goes in potshapes.py, shared with greekgen.py
# (assets/patterns/greek.json, greek.js); handles the ware's, as black as its glaze
def _thin(P, tol=.0008):                         # (2026-11-22: a profile's points dropped where the curve is straight enough to
    keep = {0, len(P) - 1}                        #  skip them: Douglas-Peucker to `tol` m -- the painting's zones stay fitted to the
    def dp(i, j):                                 #  full rounded curve, its length near enough unchanged)
        ax, ay, bx, by = *P[i], *P[j]; L = math.hypot(bx - ax, by - ay) or 1e-9
        k, d = max(((k, abs((bx - ax) * (ay - P[k][1]) - (ax - P[k][0]) * (by - ay)) / L) for k in range(i + 1, j)), key=lambda q: q[1], default=(None, 0))
        if k is not None and d > tol: keep.add(k); dp(i, k); dp(k, j)
    dp(0, len(P) - 1)
    return [P[k] for k in sorted(keep)]
def _well(profile, neck):                         # the inside, all glaze, down from the lip; a narrow-necked pot's only to its neck,
    W = [[max(r - .003, 0), y] for r, y in reversed(profile)]   # closed there (the rest is never seen)
    if not neck: return W
    i = max(range(3), key=lambda k: W[k][0])
    while i + 1 < len(W) and W[i + 1][0] <= W[i][0]: i += 1
    return W[:i + 1] + [[0, round(W[i][1] - .01, 4)]]
def _greek(key, name, about, painting, handles, glaze="#17110e", sides=28, neck=False, era="-700--300"):
    def pick(of): return {"pick": [{"pattern": f"greek/{of}-{k}", "palette": ["#000000", "#000000", "#000000", "#000000"]} for k in range(1, 5)]}
    P = POTS[key]; profile, tondo = P["profile"], P.get("tondo")
    PROPS["tableware/" + key] = item(name, "tableware", about, {}, {"paint": pick(painting), "glaze": glaze, **({"tondo": pick(painting + "-tondo")} if tondo else {})}, [
        {"id": "body", "type": "lathe", "material": "paint", "sides": sides, "caps": False, "wrap": [-fit(key)[0][0], 1], "profile": _thin(rounded(profile))},
        {"id": "well", "type": "lathe", "material": "tondo" if tondo else "glaze", "sides": sides if tondo or neck else 24, "caps": False, **({"disc": tondo} if tondo else {}), "profile": P.get("well") or _well(profile, neck)},
        {"id": "foot", "type": "lathe", "material": "glaze", "sides": 16, "profile": [[profile[0][0], 0], [profile[0][0], .004]]},
        *handles], era=era, region="europe")
def _handle(id_, *pts, r=.012, sides=6):          # (a pulled strap of clay: one tube along its bends; 2026-11-22, was 4 rods a bend)
    return [{"id": id_, "type": "sweep", "material": "glaze", "path": [list(q) for q in pts], "r": r, "sides": sides, "seg": 4}]
_greek("amphora", "Amphora (black-figure)", "an Attic neck amphora, a panel of black-figure on each side of its belly: two handles from the neck to the shoulder, lip down to foot one painted surface, its height 0.5 m", "bf-amphora",
       _handle("handle R", (.05, .46, 0), (.1, .47, 0), (.12, .41, 0), (.12, .37, 0)) + _handle("handle L", (-.05, .46, 0), (-.1, .47, 0), (-.12, .41, 0), (-.12, .37, 0)), neck=True)
_greek("krater", "Bell krater (red-figure)", "a wide red-figure mixing bowl for wine, a picture on each side of its upper body under a lip of laurel: two handles low on its sides (2026-11-30: era to 400 -- made to about 300 BC, kept and copied in Roman houses after)", "rf-krater",
       _handle("handle R", (.14, .2, 0), (.205, .23, 0), (.205, .27, 0), (.165, .28, 0), r=.011) + _handle("handle L", (-.14, .2, 0), (-.205, .23, 0), (-.205, .27, 0), (-.165, .28, 0), r=.011), sides=32, era="-700-400")
_greek("lekythos", "Lekythos (white-ground)", "a slender white-ground oil flask, a figure scene on the front of its tall body: one handle at the back from neck to shoulder", "wg-lekythos",
       _handle("handle", (0, .27, -.012), (0, .262, -.038), (0, .24, -.036), r=.005), sides=24, neck=True)
_greek("hydria", "Hydria (red-figure)", "a water jar: a round shoulder, a picture on the front of its body, two side handles for lifting and a tall one at the back for pouring", "hydria-rf",
       _handle("lift R", (.15, .2, 0), (.19, .22, 0), (.155, .25, 0), r=.009) + _handle("lift L", (-.15, .2, 0), (-.19, .22, 0), (-.155, .25, 0), r=.009) + _handle("pour", (0, .41, -.05), (0, .42, -.13), (0, .34, -.15), (0, .3, -.13), r=.011), neck=True)
_greek("kylix", "Kylix (red-figure)", "a shallow two-handled wine cup on a tall stem, a round picture inside its bowl and figures round its outside", "kylix-rf",
       _handle("handle R", (.1, .09, 0), (.155, .092, 0), (.182, .118, 0), (.158, .13, 0), (.127, .118, 0), r=.006) + _handle("handle L", (-.1, .09, 0), (-.155, .092, 0), (-.182, .118, 0), (-.158, .13, 0), (-.127, .118, 0), r=.006), sides=32)

PROPS["tableware/trough"] = item("Water trough", "tableware", "a stone water trough, open at the top (the water at its level: tableware.js)",
    {"w": 2.2, "h": 0.5, "d": 0.7, "t": 0.09, "floor": 0.12}, {"stone": {"pattern": "stone/ashlar", "palette": "sandstone-grey"}}, [
        box("floor", "stone", ["w", "floor", "d"], [0, "floor / 2", 0]),
        box("long sides", "stone", ["w", "h", "t"], [[0, "h / 2", "(d - t) / 2"], [0, "h / 2", "0 - (d - t) / 2"]]),
        box("ends", "stone", ["t", "h", "d - 2 * t"], [["(w - t) / 2", "h / 2", 0], ["0 - (w - t) / 2", "h / 2", 0]])])
PROPS["food/plain-loaf"] = item("Loaf (plain)", "food/bread", "a plain loaf on a plate: one squashed ball", {}, {"crust": "#b8803e"},
    [{"id": "loaf", "type": "sphere", "material": "crust", "r": 0.085, "sides": 12, "at": [0, 0.06, 0], "stretch": [1.4, 0.6, 0.9]}])
PROPS["food/cheese-slice"] = item("Cheese (plain)", "food/dairy", "a plain wedge of cheese on a plate", {}, {"cheese": "#f0c95a"},
    [{"id": "wedge", "type": "plate", "material": "cheese", "thick": 0.05, "at": [-0.06, 0.04, 0.05, 0, -90, 0], "outline": [[-0.075, -0.06], [0.075, -0.06], [-0.075, 0.06]]}])
PROPS["food/sausage"] = item("Sausage", "food/meat", "one sausage, lying on a plate", {}, {"skin": "#8a3a2a"},
    [{"id": "sausage", "type": "lathe", "material": "skin", "profile": [[0, 0], [0.015, 0.006], [0.02, 0.022], [0.02, 0.168], [0.015, 0.184], [0, 0.19]], "sides": 9, "smooth": True, "at": [0.095, 0.035, 0, 0, 0, 90]}])
PROPS["food/cabbage-head"] = item("Cabbage head (field)", "food/vegetable", "a cabbage head standing in its field row: a pale round head in a cup of darker outer leaves spread open round it (2026-10-24: was one six-sided ball, which read as a green cube) -- still low-poly, for a field of hundreds (2026-11-22: the head a dome of three bands, not a ball whose lower half sat in the cup; the cup's bottom band one-sided, its inside: its underside faces the ground)", {"r": [0.16, 0.22]},
    {"head": {"pick": ["#b9d18c", "#aecb82"]}, "leaf": {"pick": ["#6f9a4c", "#628f45"]}},
    [{"id": "head", "type": "lathe", "material": "head", "sides": 8, "caps": False, "smooth": True, "profile": [["r * 0.42", "r * 0.12"], ["r * 0.62", "r * 0.57"], ["r * 0.44", "r * 0.97"], [0, "r * 1.14"]]},
     {"id": "cup", "type": "lathe", "material": "leaf", "profile": [["r * 0.3", 0], ["r * 0.85", "r * 0.22"]], "sides": 10, "caps": False, "smooth": True, "ribs": [5, 0.16]},
     {"id": "leaves", "type": "lathe", "material": "leaf", "profile": [["r * 0.85", "r * 0.22"], ["r * 1.05", "r * 0.6"], ["r * 0.9", "r * 0.95"]], "sides": 10, "caps": False, "double": True, "smooth": True, "ribs": [5, 0.16]}])

PROPS["furniture/barrel-on-side"] = item("Barrel on its side", "furniture/storage", "a stave barrel laid on its side, its axis along z, chocked -- its lowest point at the origin's height (furniture/barrel turned)",
    {"h": 0.95, "belly": 0.35, "head": 0.29}, {}, [{"id": "barrel", "use": "items/furniture/barrel", "params": {"h": "h", "belly": "belly", "head": "head"}, "at": [0, "belly", "0 - h / 2", 0, 90, 0]}])
PROPS["components/fish-hanging"] = item("Hanging fish", "components", "a fish hung by its tail from a drying rack: food/fish, head down", {}, {},
    [{"id": "fish", "use": "items/food/fish", "params": {"s": 1.0}, "at": [0, 0, 0, 0, 0, -90]}])


# ---- PLAIN FURNITURE (2026-10-02, were architecture.js furniture(): the palace's and the castle's) -- alternatives to the
# catalogue's finer pieces, a few boxes each; their sit and lie places markers
W_, CL_, GD_ = {"wood": "oak"}, {"cloth": "velvet-red"}, {"gold": "gilt"}
PROPS["furniture/plain-table"] = item("Table (plain)", "furniture/table", "a plain board table on four square legs, 1.8 x 0.95 m (an alternative to the kitchen and trestle tables)",
    {}, dict(W_), [box("top", "wood", [1.8, 0.08, 0.95], [0, 0.75, 0]),
                   box("legs", "wood", [0.09, 0.72, 0.09], [[a * 0.8, 0.36, b * 0.38] for a in (-1, 1) for b in (-1, 1)])])
PROPS["furniture/plain-chair"] = item("Chair (plain)", "furniture/seat", "a plain chair with a cushioned seat, its back toward -z",
    {}, {**W_, **CL_}, [box("seat", "cloth", [0.46, 0.07, 0.46], [0, 0.46, 0]), box("back", "wood", [0.46, 0.55, 0.07], [0, 0.77, -0.2]),
                        box("legs", "wood", [0.05, 0.44, 0.05], [[a * 0.19, 0.22, b * 0.19] for a in (-1, 1) for b in (-1, 1)])],
    markers=[{"role": "seat", "at": [0, 0, 0], "data": {"w": 0.46, "d": 0.46, "top": 0.495}}])
PROPS["furniture/plain-wardrobe"] = item("Wardrobe (plain)", "furniture/storage", "a tall plain wardrobe on four block feet, with a crown moulding and a gilt line where its doors meet (+z)",
    {}, {**W_, **GD_}, [box("body", "wood", [1.6, 2.3, 0.65], [0, 1.25, 0]), box("crown", "wood", [1.72, 0.14, 0.74], [0, 2.46, 0]),
                        box("doors", "gold", [0.04, 1.9, 0.06], [0, 1.2, 0.34]),
                        box("feet", "wood", [0.12, 0.11, 0.12], [[a * 0.72, 0.055, b * 0.24] for a in (-1, 1) for b in (-1, 1)])])
PROPS["furniture/plain-bed"] = item("Bed (plain)", "furniture/bed", "a plain bed: frame, mattress, a headboard at -z and a bolster",
    {}, {**W_, "bedding": "linen"}, [box("frame", "wood", [1.7, 0.35, 2.15], [0, 0.3, 0]), box("mattress", "bedding", [1.6, 0.22, 2.05], [0, 0.58, 0]),
                                     box("headboard", "wood", [1.7, 1.0, 0.09], [0, 0.8, -1.05]), box("bolster", "bedding", [1.2, 0.16, 0.5], [0, 0.74, -0.7]),
                                     box("legs", "wood", [0.09, 0.135, 0.09], [[a * 0.79, 0.0675, b * 1.0] for a in (-1, 1) for b in (-1, 1)])],
    markers=[{"role": "lie", "at": [0, 0, 0], "data": {"w": 1.6, "d": 2.05, "top": 0.69}}])
PROPS["furniture/sofa"] = item("Sofa", "furniture/seat", "an upholstered sofa (a canape) on four gilt legs, with its back toward -z and two arms",
    {}, {**CL_, **GD_}, [box("seat", "cloth", [2.1, 0.42, 0.85], [0, 0.35, 0]), box("back", "cloth", [2.1, 0.55, 0.18], [0, 0.82, -0.33]),
                    box("arms", "cloth", [0.18, 0.38, 0.85], [[-0.96, 0.73, 0], [0.96, 0.73, 0]]),
                    box("legs", "gold", [0.06, 0.15, 0.06], [[a * 0.98, 0.075, b * 0.36] for a in (-1, 1) for b in (-1, 1)])],
    markers=[{"role": "seat", "at": [0, 0, 0], "data": {"w": 2.1, "d": 0.85, "top": 0.56}}], era="1650-1900")
PROPS["furniture/chandelier"] = item("Chandelier", "furniture/light", "a gilt chandelier hanging 1.5 m below its origin (the ceiling): the rod, the bowl, its ring with eight candles, the drop",
    {}, {**GD_, "wax": "#f2ead6"}, [rod("rod", "gold", 0.035, [0, 0, 0], [0, -1.0, 0], 6),
                    {"id": "bowl", "type": "lathe", "material": "gold", "sides": 10, "profile": [[0.3, -1.26], [0.58, -0.98]]},
                    {"id": "ring", "type": "lathe", "material": "gold", "sides": 10, "profile": [[0.6, -0.995], [0.6, -0.925]]},
                    {"id": "drop", "type": "sphere", "material": "gold", "r": 0.14, "sides": 8, "at": [0, -1.35, 0]},
                    {"id": "candles", "type": "lathe", "material": "wax", "sides": 5, "caps": "top", "profile": [[0.016, -0.93], [0.014, -0.8]], "around": {"n": 8, "r": 0.585, "plane": "xz"}},
                    {"id": "pans", "type": "lathe", "material": "gold", "sides": 6, "profile": [[0.015, -0.945], [0.045, -0.92]], "around": {"n": 8, "r": 0.585, "plane": "xz"}},
                    {"id": "chains", "type": "rod", "material": "gold", "r": 0.008, "sides": 3, "from": [0.59, -0.94, 0], "to": [0.03, -0.35, 0], "around": {"n": 4, "r": 0, "plane": "xz"}}], era="1600-1900")


# ---- THE TRADE SIGNS (2026-10-02): what hung over a medieval workshop's door -- a wrought bracket out from the wall and
# the trade's emblem on chains from it: the smith's anvil, the baker's pretzel, the potter's jug, the weaver's shuttle,
# the tailor's shears, the carpenter's saw, the cooper's cask, the butcher's ham, the inn's ale-bush and tankard.
# Origin on the wall's face, +z out over the street, the emblem in the y-z plane (seen from along the street); `kind`
# picks it (a word: `when`)
import math as _m
def _heart(n=20, k=0.016):
    pts = []
    for i in range(n):
        t = 2 * _m.pi * i / n
        pts.append([round(16 * _m.sin(t) ** 3 * k, 4), round((13 * _m.cos(t) - 5 * _m.cos(2 * t) - 2 * _m.cos(3 * t) - _m.cos(4 * t)) * k, 4)])
    return pts[::-1]
def _emb(id_, mat, outline, y, kind, thick=0.035, roll=0):
    return {"id": id_, "type": "plate", "material": mat, "thick": thick, "outline": outline, "at": [0, y, 0.6, 90, 0, roll], "when": {"kind": kind}}
_S = 1.3
PROPS["components/trade-sign"] = item("Trade sign", "components", "a hanging trade sign: a wrought-iron bracket out from the wall, two short chains, the trade's emblem (`kind`: smithy, bakery, pottery, weaver, tailor, carpenter, cooper, butcher, tavern) -- origin on the wall face, the bracket along +z",
    {"kind": "smithy"}, {"iron": "iron", "gold": "gilt", "clay": "terracotta", "wood": "oak", "cloth": "velvet-red", "bush": "#4f6b2c"}, [
        rod("arm", "iron", 0.018, [0, 0, 0], [0, 0, 1.0], 6), rod("stay", "iron", 0.014, [0, -0.55, 0], [0, 0, 0.7], 6),
        rod("scroll", "iron", 0.01, [0, -0.25, 0.05], [0, -0.08, 0.4], 6),
        rod("chain", "iron", 0.006, [0, 0, 0.42], [0, -0.13, 0.42], 4), rod("chain 2", "iron", 0.006, [0, 0, 0.78], [0, -0.13, 0.78], 4),
        _emb("anvil", "iron", [[round(x * _S, 3), round(y * _S, 3)] for x, y in [(-0.25, 0), (0.2, 0), (0.38, -0.02), (0.2, -0.08), (0.08, -0.08), (0.08, -0.2), (0.18, -0.2), (0.18, -0.28), (-0.2, -0.28), (-0.2, -0.2), (-0.1, -0.2), (-0.1, -0.08), (-0.25, -0.08)]], -0.13, "smithy", 0.06),
        _emb("pretzel", "gold", _heart(), -0.33, "bakery", 0.05),
        _emb("jug", "clay", [[round(x * _S, 3), round(y * _S, 3)] for x, y in [(-0.07, 0), (0.07, 0), (0.06, -0.06), (0.14, -0.18), (0.15, -0.3), (0.11, -0.42), (-0.11, -0.42), (-0.15, -0.3), (-0.14, -0.18), (-0.06, -0.06)]], -0.13, "pottery", 0.08),
        _emb("shuttle", "wood", [[-0.34, -0.09], [-0.2, 0], [0.2, 0], [0.34, -0.09], [0.2, -0.18], [-0.2, -0.18]], -0.15, "weaver", 0.06),
        _emb("shuttle yarn", "cloth", [[-0.1, -0.05], [0.1, -0.05], [0.1, -0.13], [-0.1, -0.13]], -0.15, "weaver", 0.08),
        _emb("blade", "iron", [[-0.03, 0], [0.03, 0], [0.025, -0.4], [0, -0.48], [-0.025, -0.4]], -0.15, "tailor", 0.025, 22),
        _emb("blade 2", "iron", [[-0.03, 0], [0.03, 0], [0.025, -0.4], [0, -0.48], [-0.025, -0.4]], -0.15, "tailor", 0.025, -22),
        _emb("saw blade", "iron", [[-0.38, -0.02], [0.24, -0.02]] + [[round(0.24 - k * 0.062 - d, 3), -0.15 - (0.025 if d else 0)] for k in range(10) for d in (0, 0.031)] + [[-0.38, -0.1]], -0.13, "carpenter", 0.02),
        _emb("saw handle", "wood", [[0.22, 0.02], [0.38, 0.02], [0.4, -0.18], [0.22, -0.16]], -0.13, "carpenter", 0.05),
        {"id": "cask", "use": "items/furniture/cask", "scale": 0.42, "at": [0, -0.56, 0.6, 0, 0, 0], "when": {"kind": "cooper"}},
        {"id": "ham", "use": "items/food/ham", "scale": 1.7, "at": [0, -0.62, 0.6, 90, 0, 0], "when": {"kind": "butcher"}},
        {"id": "bush", "type": "sphere", "material": "bush", "r": 0.22, "sides": 7, "at": [0, -0.3, 0.6], "when": {"kind": "tavern"}},
        {"id": "tankard", "use": "items/tableware/mug", "scale": 2.2, "at": [0, -0.82, 0.6, 90, 0, 0], "when": {"kind": "tavern"}}],
    era="1100-1800", region="Europe")


# ---- MILLWORK (2026-10-03): the gears, shafts and stones of the water mill and the windmill, each turned by the game
# about its own axis at a `spin` marker (architecture.js lifeOf) in step with the wheel or the sails
MW_ = {"oak": "oak-grey", "dark": DARK}
PROPS["components/face-gear"] = item("Face gear", "components", "a mill's big wooden gear with its cogs on one face -- the pit wheel, the brake wheel: in the x-y plane, its axle along z, the cogs pointing -z (into the pinion they drive)",
    {"r": 1.3, "w": 0.2, "n": 32}, MW_, [
        rod("hub", "dark", 0.2, [0, 0, "0 - w"], [0, 0, "w"], 10),
        box("felloes", "oak", ["2 * (r - 0.1) * 0.2611 + 0.03", 0.2, "w"], [0, 0, 0], around={"n": 12, "r": "r - 0.1", "plane": "xy", "start": 15}),
        box("arms", "oak", ["2 * r - 0.3", 0.14, 0.12], [[0, 0, 0], [0, 0, 0, 0, 0, 90]]),
        box("cogs", "dark", [0.08, 0.1, 0.2], [0, 0, "0 - w / 2 - 0.1"], around={"n": "n", "r": "r - 0.1", "plane": "xy"})])
PROPS["components/lantern-pinion"] = item("Lantern pinion", "components", "a lantern pinion -- the wallower, the stone nut: two discs and the staves between them, its axis vertical (y), its foot at the origin",
    {"r": 0.36, "h": 0.4, "n": 8}, MW_, [
        {"id": "discs", "type": "lathe", "material": "oak", "sides": 12, "profile": [["r", 0], ["r", 0.06]], "at": [[0, 0, 0], [0, "h - 0.06", 0]]},
        box("staves", "dark", [0.05, "h - 0.12", 0.05], [0, "h / 2", 0], around={"n": "n", "r": "r - 0.05", "plane": "xz"})])
PROPS["components/millstone"] = item("Millstone", "components", "a millstone: a ring of stone round its eye, lying flat, its foot at the origin (a bedstone or a runner)",
    {"r": 0.65, "h": 0.22, "eye": 0.12}, {"stone": "stone"}, [
        {"id": "stone", "type": "lathe", "material": "stone", "sides": 16, "caps": False, "profile": [["eye", 0], ["r", 0], ["r", "h"], ["eye", "h"], ["eye", 0]]}])
PROPS["components/tun"] = item("Tun", "components", "the wooden case round a pair of millstones, open at the top; its spout at -x where the meal comes out",
    {"r": 0.8, "h": 0.55}, MW_, [
        {"id": "case", "type": "lathe", "material": "oak", "sides": 16, "caps": False, "double": True, "profile": [["r", 0], ["r", "h"]]},
        box("spout", "oak", [0.3, 0.12, 0.2], ["0 - r - 0.12", 0.12, 0])])
PROPS["components/hopper-horse"] = item("Hopper and horse", "components", "the hopper on its horse (the frame standing on the tun), the shoe under it sloping down toward -x into the stones' eye",
    {}, MW_, [
        box("horse legs", "oak", [0.06, 0.4, 0.06], [[0.32, 0.2, 0.32], [-0.32, 0.2, 0.32], [0.32, 0.2, -0.32], [-0.32, 0.2, -0.32]]),
        box("horse rails", "oak", [0.7, 0.05, 0.05], [[0, 0.4, 0.32], [0, 0.4, -0.32]]),
        box("horse bearers", "oak", [0.05, 0.05, 0.7], [[0.1, 0.425, 0], [-0.1, 0.425, 0]]),   # (2026-12-08: the hopper rests on them -- it hung in the air between the rails)
        {"id": "hopper", "type": "lathe", "material": "oak", "sides": 4, "caps": False, "double": True, "profile": [[0.12, 0.38], [0.48, 1.0]], "at": [0, 0, 0, 45, 0, 0]},
        box("shoe", "oak", [0.55, 0.04, 0.16], [-0.3, 0.36, 0, 0, 0, 12])])
PROPS["components/mill-shaft"] = item("Mill shaft", "components", "a mill's shaft: an oak spindle L long and r thick, up along y from its origin (`along` y) or back along -z (`along` z: a windshaft)",
    {"L": 4.0, "r": 0.1, "along": "y"}, MW_, [
        rod("shaft", "oak", "r", [0, 0, 0], [0, "L", 0], 8, when={"along": "y"}),
        rod("shaft z", "oak", "r", [0, 0, 0], [0, 0, "0 - L"], 8, when={"along": "z"}),
        rod("iron", "dark", "r * 1.25", [0, 0, 0], [0, 0.12, 0], 8, when={"along": "y"})])


# ---- the chopping block and the woodpile: a stump with a round of log stood on it to split, the split billets stacked
# beside it at +x (index.html CHORES: wood chopping before winter); its origin at the block's foot
PROPS["furniture/woodpile"] = item("Chopping block and woodpile", "furniture", "a chopping block -- a stump with a round of log stood on it for the axe -- and the split billets stacked beside it at +x, a few lying where they fell",
    {}, {"stump": "#7a5a3a", "bark": "#6b4f35", "split": "#b08a5a"}, [
        rod("stump", "stump", 0.24, [0, 0, 0], [0, 0.45, 0], 10),
        rod("round", "bark", 0.11, [0, 0.45, 0], [0, 0.8, 0], 8),
        # (the billets in courses, each course in the last one's hollows, every third split face out: `each` runs)
        *runs("pile", sorted([rod(f"pile {c} {j}", "bark" if (j + c) % 3 else "split", 0.085, [round(0.75 + j * 0.18 + (c % 2) * 0.09, 3), round(0.085 + c * 0.16, 3), -0.22], [round(0.75 + j * 0.18 + (c % 2) * 0.09, 3), round(0.085 + c * 0.16, 3), 0.22], 6)
                               for c in range(4) for j in range(6 - c)], key=lambda q: q["material"])),
        rod("fallen 1", "split", 0.07, [-0.45, 0.07, 0.15], [-0.62, 0.07, 0.5], 6),
        rod("fallen 2", "split", 0.07, [0.25, 0.07, -0.45], [0.55, 0.07, -0.6], 6)])

# ---- a fishing hole in the ice: dark water in a round cut, slush and broken ice about it; origin on the ice
PROPS["components/ice-hole"] = item("Ice hole", "components", "a hole cut in the ice to fish through: the dark water in it, the slush and the broken pieces round it -- lying on the ice at the origin",
    {}, {"water": "#1d2a30", "slush": "#e2eaee", "chunk": "#cfdde3"}, [
        rod("slush", "slush", 0.36, [0, 0, 0], [0, 0.008, 0], 14),
        rod("water", "water", 0.2, [0, 0, 0], [0, 0.014, 0], 12),
        box("chunks", "chunk", [0.12, 0.04, 0.09], [[0.42, 0.02, 0.1], [-0.3, 0.02, 0.33], [0.05, 0.02, -0.45], [-0.4, 0.02, -0.2]])])


def main():
    for k, v in PROPS.items(): write(k, v)
    ipath = os.path.join(ROOT, "assets", "index.json")
    index = json.load(open(ipath))
    cats = {c["name"]: c for c in index["categories"]}
    where = {"tools": "Items: tools", "components": "Items: components", "ships": "Items: ships", "weapons": "Items: weapons",
             "furniture": "Items: furniture", "food": "Items: food", "tableware": "Items: tools"}
    added = []
    for k in PROPS:
        c = cats[where[k.split("/")[0]]]["paths"]
        if "items/" + k not in c: c.append("items/" + k); added.append(k)
    if added:   # (only when something is new, and in the file's own format: index.json is indent 2 with a final newline)
        open(ipath, "w").write(json.dumps(index, indent=2, ensure_ascii=False) + "\n")
        print("registered", added)
    print(len(PROPS), "props")


if __name__ == "__main__":
    main()
