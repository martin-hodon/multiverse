#!/usr/bin/env python3
"""REGISTER AN ASSET (2026-12-01): add paths to assets/index.json -- each after a sibling path, or at the end of a named
category -- as one line in the file's own indent, nothing else of the file touched (a json.dump would reflow its short
lists). Refuses a path that is already registered or has no file under assets/.

    python3 code/tools/register.py architecture/village/kahvehane --after architecture/village/chaya
    python3 code/tools/register.py items/games/board-game --category "Items: games"
    ... several paths at once, in order:  code/tools/register.py village-a village-b --after x   (b goes after a)
"""
import argparse, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INDEX = os.path.join(ROOT, "assets/index.json")


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("paths", nargs="+")
    g = a.add_mutually_exclusive_group(required=True)
    g.add_argument("--after"); g.add_argument("--category")
    o = a.parse_args()
    raw = open(INDEX, encoding="utf-8").read()
    have = {p for c in json.loads(raw)["categories"] for p in c.get("paths", [])}
    for p in o.paths:
        if p in have:
            sys.exit(f"{p} is registered already")
        if not os.path.exists(os.path.join(ROOT, "assets", p + ".json")):
            sys.exit(f"no file assets/{p}.json")
    if o.after:
        m = re.search(r'^([ \t]*)"' + re.escape(o.after) + r'"(,?)\n', raw, re.M)
        if not m:
            sys.exit(f"{o.after} is not in the index")
        ind, comma = m.group(1), m.group(2)
        lines = [f'{ind}"{p}"' for p in o.paths]
        # (after the last of a list: the sibling takes a comma, the new last line none)
        new = f'{ind}"{o.after}",\n' + ",\n".join(lines) + (",\n" if comma else "\n")
        raw = raw[:m.start()] + new + raw[m.end():]
    else:
        m = re.search(r'"name": *"' + re.escape(o.category) + r'"[^\]]*?"paths": *\[(.*?)\n([ \t]*)\]', raw, re.S)
        if not m:
            sys.exit(f'no category "{o.category}" with a paths list over several lines')
        last = m.group(1).rstrip().splitlines()[-1]
        ind = last[: len(last) - len(last.lstrip())]
        add = "".join(f',\n{ind}"{p}"' for p in o.paths)
        raw = raw[:m.end(1)] + add + raw[m.end(1):]
    json.loads(raw)   # (still JSON, or nothing written)
    open(INDEX, "w", encoding="utf-8").write(raw)
    print(f"registered {', '.join(o.paths)}")


if __name__ == "__main__":
    main()
