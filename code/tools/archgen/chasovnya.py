# THE CHASOVNYA (village/chasovnya): a Russian village's wooden chapel -- the definition was written by hand
# (2026-12-01); this script now writes it, so that its log corners and its dome come from the shared Russian wooden
# helpers (wooden.py): the log cell under its steep gable (a `tiered` storey, the door on the south, +z), the log ends
# standing out at its corners (wooden.log_frame's), and astride the ridge the aspen-shingle onion on its drum with the
# eight-pointed cross (wooden.shingle_onion, as on Kizhi's churches). The icon, the candle stand and the markers as
# they were.
#     python3 code/tools/archgen/chasovnya.py
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, write_json
from wooden import log_frame, shingle_onion

D = Doc(); add = D.add
W, L, H = 3.6, 4.4, 3.0
add("cell", {"type": "tiered", "storeys": [{"w": W, "l": L, "h": H}], "wall": {"t": 0.25}, "windows": False,
             "top": {"form": "gable", "pitch": 48, "overhang": 0.4}, "floors": False, "door": {"side": "s", "width": 0.9, "height": 1.8},
             "at": [[0, 0, 0, 0]]})
# (log_frame's ends only: the cell itself is the tiered storey above)
log_frame(lambda n, d: add(n, d) if n.endswith("log ends") else None, "cell", {"rect": [W, L]}, H, [(0, 0, 0, 0)], ends=.26, butt=.3,
          about=None)
D.parts["cell log ends"]["_about"] = "the log ends crossing out at the cell's four corners"
add("floor", {"type": "box", "width": 3.1, "length": 3.9, "height": 0.08, "walked": True, "at": [[0, 0, 0, 0]]})
add("icon", {"type": "box", "width": 0.6, "length": 0.04, "height": 0.8, "at": [[0, 1.3, -1.93, 0]]})
add("candles", {"type": "item", "item": "items/furniture/candlestand", "solid": False, "at": [[0, 0.08, -1.2, 0, 0, 0]]})
# the drum's foot inside the roof, below its ridge (5.0): the drum rises out of the ridge
shingle_onion(add, "dome", [(0, 4.55, 0, 0)], .5, 1.25, drum_r=.38, cross_h=1.25, sides=16, seg=12,
              about="astride the ridge: the onion in aspen shingles on its drum, the eight-pointed cross on it")
add("door", {"type": "marker", "role": "door", "at": [[0, 0, 2.2, 0]], "data": {"w": 0.9, "h": 1.8}})
add("praying", {"type": "marker", "role": "spot", "at": [[-0.4, 0.08, -0.6, 0], [0.5, 0.08, 0.3, 0]], "data": {"pose": "stand"}})
add("keeper", {"type": "marker", "role": "spot", "at": [[1.1, 0.08, -1.4, -0.8]], "data": {"pose": "stand", "work": 1}})
D.write("assets/architecture/village/chasovnya.json", "Chapel",
        "THE CHASOVNYA (2026-12-01): a Russian town's wooden chapel, its second civic building after the banya (periods.json town `civic`; "
        "town.js) -- a log cell under a steep gable (a `tiered` storey, its door on the south, +z, as the banya's), its log ends crossing "
        "out at the corners, astride its ridge the aspen-shingle onion on its drum with the eight-pointed cross (wooden.py, as Kizhi's); no "
        "altar, no priest of its own: the icon on the east wall, the candle stand before it, the townsfolk coming in to light a candle and "
        "cross themselves, as in Kizhi's and Vologda's villages. (code/tools/archgen/chasovnya.py)",
        era="1400-1920", region="Russia, the Russian North")
write_json("assets/finishes/chasovnya.json", {
    "name": "Chapel", "building": "architecture/village/chasovnya",
    "_about": "the chasovnya: pine logs gone grey, a plank roof, the onion and its drum in silvery aspen shingles, the cross gilt, the icon gold",
    "rules": [
        {"parts": ["dome onions", "dome drums", "dome collars"], "pattern": "roofs/fish scale", "palette": "aspen-shingle"},
        {"parts": ["dome crosses", "dome cross bars", "dome cross titles", "dome cross feet", "icon"], "pattern": "roofs/gold leaf", "palette": "gold"},
        {"parts": "kind:roof", "surface": "roof", "pattern": "timber/planks", "palette": "oak-grey"},
        {"surface": "floor", "pattern": "timber/boards", "palette": "pine"},
        {"parts": ["cell", "cell log ends"], "side": "out", "pattern": "timber/logs", "palette": "kizhi-pine"},
        {"pattern": "timber/wood", "palette": "oak-grey"}]})
