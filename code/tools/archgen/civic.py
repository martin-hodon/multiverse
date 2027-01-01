#!/usr/bin/env python3
"""THE SMALL CIVIC BUILDINGS (2026-12-01): a period town's own public buildings that are not houses -- each one plot of
its street (periods.json town `civic`; town.js places them LARGEST FIRST, each in the first plot with the room), so
each is a few parts: a sill or a court, an `enclosure` of walls, a roof or a vault, its furniture as items, its life as
markers. Written here as functions of their few numbers, so a building can be resized and written again: the han was
12 x 11 m first and found no plot in the Ottoman town, and is 11 x 10 from han(11, 10).

    python3 code/tools/archgen/civic.py           # write assets/architecture/village/{bakehouse,han,kalancha,kegelbahn}.json
    python3 code/tools/archgen/civic.py --check   # compare with the files as they stand (as JSON), write nothing

Each building's finish is its own hand-laid file (assets/finishes/<name>.json): name a part here differently and
test/asmcheck.mjs (its finish pass, --strict for village/) fails on the part left bare.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import box, col, item, marker, enclosure, opening, roof, dome, ROOT

PI2 = 1.5707963
r3 = lambda v: round(v, 3)


def about(part, text): return {**part, "_about": text}


def bakehouse():
    """THE BAKEHOUSE: the common oven on the badestube's plan -- 7.5 x 5.5 m, the oven against the blind back wall"""
    win = lambda pat, **k: opening(0.8, 2.1, sill=1.1, glass=True, pattern=pat, gap=1.4, **k)
    P = {
        "sill": box(7.5, 5.5, 0.3, (0, 0, 0)),
        "walls": about(enclosure([7.25, 5.25], 0.25, 3.0, {"0": win(3, middle={"width": 1.1, "sill": 0, "springing": 2.2, "glass": False}), "1": win(1), "3": win(1)}, (0, 0.3, 0)),
                       "face 0 the front (+z) with its door, 1 +x and 3 -x a window each, 2 the back blind behind the oven"),
        "floor": box(7.0, 5.0, 0.1, (0, 0.3, 0), walked=True),
        "oven": about(box(3.0, 2.0, 1.0, (0, 0.4, -1.35)), "the oven's masonry body against the back wall, its hearth at 1.4 m"),
        "oven vault": about(dome(0.95, (0, 1.4, -1.35)), "the low vault the bread bakes under, heated by a fire raked out before the loaves go in"),
        "oven mouth": box(0.6, 0.08, 0.4, (0, 1.45, -0.38)),
        "chimney": box(0.5, 0.5, 3.4, (0, 1.4, -2.0)),
        "roof": roof("gable", 5.5, 7.5, 50, 0.4, (0, 3.3, 0, PI2)),
        "kneading table": item("items/furniture/trestle-table", (1.9, 0.4, 1.2)),
        "loaves": item("items/food/round-loaf", (1.5, 1.14, 1.2), (1.9, 1.14, 1.25, 0.6), (2.3, 1.14, 1.15, 1.3), solid=False),
        "peel": item("items/tools/oven-peel", (-2.0, 0.4, -0.25), solid=False),
        "flour sacks": item("items/tools/sack-standing", (-2.9, 0.4, 1.0), (-2.9, 0.4, 1.75)),
        "bread basket": item("items/tools/basket", (-1.2, 0.4, 1.9), solid=False),
        "woodpile": about(item("items/furniture/woodpile", (-4.6, 0, 0, PI2), solid=False), "the faggots that fire the oven, stacked along the -x wall outside"),
        "door": marker("door", (0, 0.3, 2.625), w=1.1, h=2.2),
        "baker": marker("spot", (-0.7, 0.4, 0.2, 3.14159), pose="stand", work=1),
        "waiting": marker("spot", (-1.4, 0.4, 1.3, 0.4), (0.5, 0.4, 1.7, -0.4), pose="stand"),
    }
    return {"name": "Bakehouse",
            "_about": "THE BAKEHOUSE (2026-12-01): the village's common oven -- the lord's four banal, the German Backhaus -- where every household baked its bread, the oven's due paid in loaves: a small stone house under a steep roof (an `enclosure` on a rect plan: face 0 the front, +z, with its door), the oven's masonry body and low vault against the blind back wall, its flue up through the roof, the kneading table with the loaves, the peel, the flour sacks; the woodpile outside. The medieval town's third civic building (periods.json town `civic`; town.js)",
            "era": "1100-1900", "region": "Western and Central Europe", "params": {"detail": 4}, "build": list(P), "parts": P}


def han(W=11.0, D=10.0):
    """THE HAN: a caravanserai W x D -- its ranges, galleries, kiosk and furniture laid out from the court's size"""
    t = 0.45; iw, idp = W - 2 * t, D - 2 * t; hx, hz = iw / 2, idp / 2      # the court inside the walls, its half sizes
    rw, bd = 2.2, 2.4                                                     # a side range's width, the back range's depth
    zb = -hz + bd                                                         # the back range's front face
    sl = (hz - 1.0) - zb; sz = zb + sl / 2                                # the side ranges: from it to 1 m short of the front
    px = hx - rw - 0.8                                                    # the gallery piers' x
    P = {
        "court": box(r3(iw), r3(idp), 0.1, (0, 0, 0), walked=True),
        "walls": about(enclosure([W, D], t, 5.0, {"0": opening(2.4, 2.6, profile="pointed")}, (0, 0, 0)),
                       "the blind outer wall, face 0 (+z) the one gate tall enough for a loaded camel"),
        "back range": about(box(r3(iw), bd, 3.6, (0, 0, r3(-hz + bd / 2))), "the stable hall across the back"),
        "side ranges": about(box(rw, r3(sl), 3.6, (r3(-hx + rw / 2), 0, r3(sz)), (r3(hx - rw / 2), 0, r3(sz))), "the travellers' rooms down both sides"),
        "piers": col(0.22, 3.2, *[(s * r3(px), 0.1, r3(z)) for s in (-1, 1) for z in (zb + 0.9, zb + 0.9 + sl / 2 - 0.45, hz - 1.5)],
                     (-1.1, 0.1, r3(zb + 0.6)), (1.1, 0.1, r3(zb + 0.6))),
        "gallery roofs": box(r3(hx - rw - px + 0.3), r3(sl), 0.25, *[(s * r3((px - 0.3 + hx - rw) / 2), 3.3, r3(sz)) for s in (-1, 1)]),
        "back gallery roof": box(r3(2 * px), 0.9, 0.25, (0, 3.3, r3(zb + 0.45))),
        "kiosk piers": col(0.18, 2.3, *[(sx, 0.1, r3(0.6 + dz)) for sx in (-0.85, 0.85) for dz in (-0.85, 0.85)]),
        "kiosk floor": about(box(2.2, 2.2, 0.3, (0, 2.4, 0.6)), "the köşk mescit: the little mosque raised on four piers in the court's middle"),
        "kiosk dome": dome(0.95, (0, 2.7, 0.6)),
        "trough": item("items/tableware/trough", (1.6, 0.1, r3(hz - 1.9), PI2)),
        "jars": item("items/tools/storage-jar", (-0.55, 0.1, r3(zb + 1.1)), (-0.1, 0.1, r3(zb + 1.0), 0.7), solid=False),
        "sacks": item("items/tools/sack-standing", (0.5, 0.1, r3(zb + 1.0))),
        "door": marker("door", (0, 0, D / 2), w=2.4, h=3.0),
        "hanci": about(marker("spot", (-1.4, 0.1, r3(hz - 1.2), PI2), pose="stand", work=1), "the keeper at the gate"),
        "travellers": marker("spot", (1.3, 0.1, r3(zb + 1.4), -PI2), (-1.5, 0.1, r3(hz - 2.6), 0.4), (0.8, 0.1, r3(hz - 1.0), 2.6), pose="stand"),
    }
    return {"name": "Han",
            "_about": f"THE HAN (2026-12-01): a town's caravanserai, the inn of the caravans and the merchants' warehouse -- a blind-walled court entered by one gate tall enough for a loaded camel (+z), the stable hall across the back, the travellers' rooms down both sides, each range behind its gallery on piers, in the court's middle the köşk mescit, the little mosque raised on four piers, the trough for the animals, the bales and jars of the goods; {W:g} x {D:g} m, in a house's plot on its street (periods.json ottoman and islamic town `civic`; town.js)",
            "era": "1100-1900", "region": "Anatolia, Iran, Syria, the Ottoman Balkans", "params": {"detail": 4}, "build": list(P), "parts": P}


def kalancha(TX=-3.0, GY=11.2):
    """THE KALANCHA: the fire depot at +x, its tower at x TX, the gallery at height GY"""
    P = {
        "sill": box(9.6, 5.5, 0.2, (-0.2, 0, 0), walked=True),
        "depot": about(enclosure([6.0, 5.0], 0.25, 3.2, {"0": opening(2.4, 2.6), "1": opening(0.8, 2.1, sill=1.1, glass=True)}, (1.6, 0.2, 0)),
                       "the fire depot: the barrels and the pump on their carts behind the wide gates (face 0, +z), a window to +x"),
        "depot floor": box(5.5, 4.5, 0.1, (1.6, 0.2, 0), walked=True),
        "depot roof": roof("gable", 5.0, 6.0, 35, 0.4, (1.6, 3.4, 0, PI2)),
        "tower": about(box(2.6, 2.6, 11.0, (TX, 0.2, 0)), "the tower beside the depot, its stair inside"),
        "gallery": about(box(3.6, 3.6, 0.12, (TX, GY, 0), walked=True), "the watchman's walk round the lookout"),
        "rails": box(3.6, 0.06, 0.06, (TX, GY + 1.0, -1.77), (TX, GY + 1.0, 1.77)),
        "side rails": box(0.06, 3.6, 0.06, (TX - 1.77, GY + 1.0, 0), (TX + 1.77, GY + 1.0, 0)),
        "rail posts": box(0.06, 0.06, 0.9, *[(TX + sx, GY + 0.12, sz) for sx in (-1.77, 1.77) for sz in (-1.77, 1.77)]),
        "lookout": about(col(1.0, 2.3, (TX, GY + 0.12, 0)), "the octagonal lookout room, windows all round"),
        "lookout roof": roof("pyramid", 2.4, 2.4, 40, 0.15, (TX, GY + 2.42, 0)),
        "mast": about(col(0.06, 3.2, (TX, GY + 3.2, 0), sides=6), "the signal mast: by day its balls, by night its lanterns told the town which quarter burned"),
        "yard": box(1.8, 0.06, 0.06, (TX, GY + 5.6, 0)),
        "ladder": item("items/tools/ladder", solid=False, params={"style": "wood", "n": 12, "lean": 0}, at=[[4.75, 0.2, 1.2, PI2, 0, 0]]),
        "buckets": item("items/tools/bucket", solid=False, at=[[x, 0.3, -1.6, 0, 0, 0] for x in (0.2, 0.5, 0.8)]),
        "door": marker("door", (1.6, 0.2, 2.5), w=2.4, h=2.6),
        "watchman": marker("spot", (TX + 1.5, GY + 0.12, 0.4, PI2), pose="stand", work=1),
        "fireman": marker("spot", (2.4, 0.3, 0.6, 3.14159265), pose="stand", work=1),
    }
    return {"name": "Fire watchtower",
            "_about": "THE KALANCHA (2026-12-01): a Russian town's pozharnaya kalancha, its fire watchtower over the fire depot -- the log depot with its wide gates (+z), the tall timber tower beside it, the watchman's railed gallery at 11 m round the octagonal lookout under its tent roof, the signal mast with its yard above; a ladder and buckets at the depot. The russian town's third civic building (periods.json town `civic`; town.js)",
            "era": "1800-1930", "region": "Russia, Ukraine, Belarus", "params": {"detail": 4}, "build": list(P), "parts": P}


def kegelbahn(L=10.0, D=3.4, yaw=-PI2):
    """THE SKITTLE ALLEY: a lean timber shed L along x, D deep, open to the street (+z); `yaw` turns items/games/skittles
    (its lane runs +z from the pins) to run along -x, the pins at the +x end"""
    hx, hz = L / 2, D / 2
    posts = [(round(-hx + 0.2 + i * (L - 0.4) / 4, 3), 0.15, z) for z in (-hz + 0.15, hz - 0.15) for i in range(5)]
    P = {
        "sill": box(L, D, 0.15, (0, 0, 0), walked=True),
        "back wall": box(L, 0.15, 2.4, (0, 0.15, -hz + 0.075)),
        "posts": col(0.1, 2.4, *posts),
        "roof": roof("gable", D + 0.2, L + 0.2, 25, 0.3, (0, 2.55, 0, PI2)),
        "skittles": about(item("items/games/skittles", (hx - 1.4, 0.15, 0.2, yaw), params={"alley": 1}), "the nine pins at the +x end, their lane toward -x"),
        "bench": box(2.4, 0.4, 0.45, (-2.0, 0.15, -hz + 0.45), walked=True),
        "casks": item("items/furniture/cask", (-4.2, 0.15, -hz + 0.5), solid=False),
        "stools": item("items/furniture/stool", (-0.4, 0.15, -0.6), solid=False),
        "door": marker("door", (0, 0.15, hz), w=2.0, h=2.2),
        "bowler": marker("spot", (-hx + 0.8, 0.15, 0.6, -PI2), pose="stand"),
        "pin boy": about(marker("spot", (hx - 0.4, 0.15, -0.9, PI2), pose="stand", work=1), "the boy who set the pins up again and rolled the ball back"),
        "watchers": marker("spot", (-2.6, 0.6, -hz + 0.45, 0), (-1.4, 0.6, -hz + 0.45, 0), pose="sit"),
    }
    return {"name": "Skittle alley",
            "_about": f"THE SKITTLE ALLEY (2026-12-01): the Kegelbahn beside the German inn, the English alehouse's skittle alley -- a lean timber shed {L:g} m long, open to the street (+z) on its posts, its back wall boarded: the plank lane, the nine pins at its far end (items/games/skittles, `alley` 1), the bench and the cask for the watchers, the bowler at the near end, the pin boy by the pins. The industrial town's civic building (periods.json town `civic`; town.js)",
            "era": "1800-1960", "region": "Germany, Austria, the Low Countries, England", "params": {"detail": 4}, "build": list(P), "parts": P}


BUILDINGS = {"bakehouse": bakehouse, "han": han, "kalancha": kalancha, "kegelbahn": kegelbahn}


def same(a, b):   # (equal as JSON, numbers to 1e-6)
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool): return abs(a - b) < 1e-6
    if isinstance(a, dict) and isinstance(b, dict): return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list): return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


if __name__ == "__main__":
    check, bad = "--check" in sys.argv, 0
    for name, make in BUILDINGS.items():
        path = os.path.join(ROOT, "assets", "architecture", "village", name + ".json")
        doc = make()
        if check:
            if not os.path.exists(path): print(f"{name}: not written yet"); bad += 1; continue
            old = json.load(open(path))
            ok = same(doc, old)
            bad += not ok
            print(f"{name}: {'same' if ok else 'DIFFERS'}")
            if not ok:
                for k in sorted(set(doc["parts"]) | set(old["parts"])):
                    if not same(doc["parts"].get(k), old["parts"].get(k)): print(f"  part {k}:\n    new {json.dumps(doc['parts'].get(k))[:300]}\n    old {json.dumps(old['parts'].get(k))[:300]}")
                for k in doc:
                    if k != "parts" and not same(doc.get(k), old.get(k)): print(f"  {k} differs")
        else:
            open(path, "w").write(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
            print(f"wrote {os.path.relpath(path, ROOT)}")
    sys.exit(1 if bad else 0)
