#!/usr/bin/env python3
"""ONE ITEM ON ITS SPOT (2026-12-01): an architecture/village asset that only sets an item down -- the waysides and the
old stones (periods.json town `wayside`, `ancient`), the silo's and the bale stack's plots -- written from the item
itself: its name, era ("today" as 2030) and region, a footprint from its bounds (code/tools/archgen/bounds.mjs, turned by
the placement's yaw, `--margin` round it), `site.origin` (the spot is the item's own origin). Through code/tools/newasset.py:
never over an asset that is there, registered after its sibling.

    python3 code/tools/itemsite.py village/obelisk items/monuments/obelisk --after architecture/village/standing-stone \\
        --about "THE OLD STONES (OBELISK): ..."
    ... --at 0.3 0 0 3.1415927     # the item's placement (x y z yaw): set back, turned to the road
    ... --no-solid                 # nothing to walk round (a ring of stones one walks into)
    ... --name "Bus stop"          # (else the item's)
    ... --param style=1            # the item's params (repeatable; a number where it reads as one): one item, several sites
"""
import argparse, json, math, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("key", help="the asset under architecture/ (village/obelisk)")
    a.add_argument("item", help="the item's path (items/monuments/obelisk)")
    a.add_argument("--after", required=True, help="the sibling it is listed after (architecture/village/...)")
    a.add_argument("--about", required=True)
    a.add_argument("--at", nargs=4, type=float, default=[0, 0, 0, 0], metavar=("X", "Y", "Z", "YAW"))
    a.add_argument("--margin", type=float, default=0.2)
    a.add_argument("--name")
    a.add_argument("--no-solid", action="store_true")
    a.add_argument("--param", action="append", default=[], metavar="K=V")
    o = a.parse_args()
    num = lambda v: json.loads(v) if v.lstrip("-").replace(".", "", 1).isdigit() else v
    params = {k: num(v) for k, v in (p.split("=", 1) for p in o.param)}
    item = json.load(open(os.path.join(ROOT, "assets", o.item + ".json"), encoding="utf-8"))
    out = subprocess.run(["node", "code/tools/archgen/bounds.mjs", o.item, *(["--params", json.dumps(params)] if params else [])], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    b = json.loads(out.strip().splitlines()[-1])[o.item]
    x, _, z, yaw = o.at
    c, s = math.cos(yaw), math.sin(yaw)   # (the corners turned as a placement turns them: x' = x cos + z sin, z' = -x sin + z cos)
    xs, zs = [], []
    for px in (b["lo"][0], b["hi"][0]):
        for pz in (b["lo"][2], b["hi"][2]):
            xs.append(px * c + pz * s + x); zs.append(-px * s + pz * c + z)
    foot = lambda lo, hi: round(2 * max(abs(lo), abs(hi)) + 2 * o.margin, 1)   # (centred on the origin, as the town sets it)
    era = item.get("era", "").replace("today", "2030")
    part = {"type": "item", "item": o.item, **({"solid": False} if o.no_solid else {}), **({"params": params} if params else {}), "at": [[x, o.at[1], z, yaw]]}
    doc = {"name": o.name or item["name"], "_about": o.about, "era": era, "region": item.get("region", "everywhere").split(",")[0].split("(")[0].strip(),
           "site": {"origin": True}, "params": {"detail": 4, "footW": foot(min(xs), max(xs)), "footD": foot(min(zs), max(zs))},
           "build": ["item"], "parts": {"item": part}}
    r = subprocess.run([sys.executable, "code/tools/newasset.py", "architecture/" + o.key, "--after", o.after], cwd=ROOT, input=json.dumps(doc), text=True)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
