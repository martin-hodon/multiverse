#!/usr/bin/env python3
"""SET AN ITEM DOWN IN A HOUSE (2026-12-01): add an `item` part to an architecture asset (a dwelling, a village
building, a furniture room) -- after test/spot.mjs has found its footprint clear -- and keep the file as it was
written: its own indent, its numbers, its trailing newline; the part's id appended to `build` where the asset has one.

    python3 code/tools/place.py dwellings/minka "goban 1" items/games/board-game -2.6 0.53 1.0 [yaw] [--params '{"style": "go"}']
    ... --dry       # only say whether the spot is clear
    ... --force     # set it down even where the spot is not
    python3 code/tools/place.py village/chaguan stool items/furniture/stool 1.0 0.0 2.0   # a part of that item there already:
                    # one more placement in its `at` (2026-12-01; code/tools/mergeparts.py folds "stool 1" .. "stool 16" so)

The footprint is the item's own (node: its box at these params, x and z apart, swapped by a quarter turn -- turned any
other way, the larger half-side both ways, so it is covered), its height the box's; the spot from 3 cm over y. Yaw is in radians, as the assets' `at` is.
"""
import argparse, json, math, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jsonedit import form, write_back  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SIZE_JS = """
import { load, assetBank } from "./build/nodeenv.mjs";
const { buildItem } = await load("code/js/items/items.js");
const bank = assetBank("items");
const [item, params] = process.argv.slice(1), g = buildItem(item, bank, bank.get("items/materials").materials, { seed: 1, params: JSON.parse(params) });
let rx = 0, rz = 0, h = 0; for (const q of g.groups ?? g) for (let i = 0; i < (q.pos?.length ?? 0); i += 3) { rx = Math.max(rx, Math.abs(q.pos[i])); rz = Math.max(rz, Math.abs(q.pos[i + 2])); h = Math.max(h, q.pos[i + 1]); }
console.log(JSON.stringify([rx, rz, h]));
"""


def node(args, script=None):
    cmd = ["node", "--input-type=module", "-e", script, "--"] + args if script else ["node"] + args
    out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return out.returncode, [l for l in out.stdout.splitlines() if not l.startswith("pregen")], out.stderr


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("asset"); a.add_argument("id"); a.add_argument("item")
    a.add_argument("x", type=float); a.add_argument("y", type=float); a.add_argument("z", type=float)
    a.add_argument("yaw", type=float, nargs="?", default=0.0)
    a.add_argument("--params", default="{}"); a.add_argument("--dry", action="store_true"); a.add_argument("--force", action="store_true")
    o = a.parse_args()
    params = json.loads(o.params)
    path = os.path.join(ROOT, "assets/architecture", o.asset + ".json")
    raw = open(path, encoding="utf-8").read()
    doc = json.loads(raw)
    if form(raw) is None:
        sys.exit(f"{o.asset} is laid out by hand -- place by a text edit")
    have = doc.get("parts", {}).get(o.id)   # (the same item already there under that id: one more of it, in its `at`)
    if have is not None and not (have.get("type") == "item" and have.get("item") == o.item and have.get("params", {}) == params):
        sys.exit(f"{o.asset} has a part {o.id!r} already, not this item with these params")
    if not os.path.exists(os.path.join(ROOT, "assets", o.item + ".json")):
        sys.exit(f"no item {o.item}")
    code, out, err = node([o.item, json.dumps(params)], SIZE_JS)
    if code:
        sys.exit(f"{o.item} does not build: {err.strip().splitlines()[-1] if err.strip() else '?'}")
    rx, rz, h = json.loads(out[-1])
    # (its footprint turned: a quarter turn swaps x and z; any other turn not square to the house, the larger both ways)
    q = (o.yaw / (math.pi / 2)) % 2
    if min(q, 2 - q) < .02:
        pass
    elif abs(q - 1) < .02:
        rx, rz = rz, rx
    else:
        rx = rz = max(rx, rz)
    code, out, _ = node(["test/spot.mjs", o.asset, str(o.x), str(o.y), str(o.z), f"{rx:.3f},{rz:.3f}", f"{max(h, .05):.3f}"])
    verdict = out[-1] if out else "?"
    print(f"{o.item} (half-sides {rx:.2f} x {rz:.2f} m, {h:.2f} m high) at [{o.x}, {o.y}, {o.z}]: {verdict}")
    if o.dry:
        sys.exit(code)
    if code and not o.force:
        sys.exit("not placed (--force to set it down anyway)")
    if have is not None:
        have["at"] = (have["at"] if have["at"] and isinstance(have["at"][0], list) else [have["at"]]) + [[o.x, o.y, o.z, o.yaw]]
    else:
        part = {"type": "item", "item": o.item, "solid": False, "at": [[o.x, o.y, o.z, o.yaw]]}
        if params:
            part["params"] = params
        doc["parts"][o.id] = part
        if isinstance(doc.get("build"), list):
            doc["build"].append(o.id)
    if not write_back(path, raw, doc):   # (in the file's own dump; one laid out by hand is not dumped over)
        sys.exit(f"{o.asset} is laid out by hand -- not written (add the part by a text edit)")
    print(f"placed {o.id!r} in {o.asset}")


if __name__ == "__main__":
    main()
