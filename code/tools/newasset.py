#!/usr/bin/env python3
"""WRITE A NEW ASSET (2026-12-01): the JSON on stdin to assets/<path>.json -- refused if that file is there already (a
new asset never overwrites one: an uncommitted asset has no copy in git to come back to) -- then registered in
assets/index.json by code/tools/register.py, after a sibling or at the end of a category. Written as the assets are: indent 1,
UTF-8 kept, a trailing newline; every float rounded to 10 significant digits (`tidy`: a script's 2.1999999999999997 is
the 2.2 it meant -- 3.14159265 and 1.5707963 come through as written). An item naming a material that is no colour, no
role of its own and not in assets/items/materials.json is refused (test/materialcheck.mjs's rule, before the write).

    python3 build/x.py | python3 code/tools/newasset.py architecture/village/shaduf-bank --after architecture/village/ghat
    ... --category "Items: tools"
    ... --no-register     # only write it (a file another one names, not listed in the index itself)
"""
import argparse, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def tidy(v):
    """floats to 10 significant digits (the arithmetic's last-bit noise off), all else as it is"""
    if isinstance(v, float):
        return float(f"{v:.10g}")
    if isinstance(v, list):
        return [tidy(x) for x in v]
    if isinstance(v, dict):
        return {k: tidy(x) for k, x in v.items()}
    return v


def unknown_materials(path, doc):
    """an item's material names that are no colour, no role of its own and not in the library (assets/items/
    materials.json) -- what test/materialcheck.mjs fails, caught before the file is written ([] for anything else)"""
    if doc.get("kind") != "item" or "/components/" in path or not isinstance(doc.get("materials"), dict):
        return []
    lib = json.load(open(os.path.join(ROOT, "assets/items/materials.json"), encoding="utf-8")).get("materials", {})
    def names(v):
        if isinstance(v, str): return [v]
        if isinstance(v, list): return [n for x in v for n in names(x)]
        if isinstance(v, dict) and isinstance(v.get("pick"), list): return names(v["pick"])
        return []
    return [f"{role} -> {n!r}" for role, v in doc["materials"].items() for n in names(v)
            if not n.startswith("#") and n not in lib and n not in doc["materials"]]


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("path")
    g = a.add_mutually_exclusive_group(required=True)
    g.add_argument("--after"); g.add_argument("--category"); g.add_argument("--no-register", action="store_true")
    o = a.parse_args()
    dest = os.path.join(ROOT, "assets", o.path + ".json")
    if os.path.exists(dest):
        sys.exit(f"assets/{o.path}.json exists already -- not overwritten (edit it, or pick another name)")
    try:
        doc = tidy(json.load(sys.stdin))
    except json.JSONDecodeError as e:
        sys.exit(f"stdin is not JSON: {e}")
    bad = unknown_materials(o.path, doc)
    if bad:   # (items.js would draw them in flat beige and say nothing)
        sys.exit("no such material (assets/items/materials.json): " + ", ".join(bad) + " -- not written")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "x", encoding="utf-8") as f:   # ('x': and not even a file that appeared meanwhile)
        f.write(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    print(f"wrote assets/{o.path}.json", flush=True)
    if o.no_register:
        return
    where = ["--after", o.after] if o.after else ["--category", o.category]
    r = subprocess.run([sys.executable, os.path.join(ROOT, "code/tools/register.py"), o.path, *where])
    if r.returncode:
        os.remove(dest)   # (not registered: nothing left half done)
        sys.exit(f"not registered -- assets/{o.path}.json removed again")


if __name__ == "__main__":
    main()
