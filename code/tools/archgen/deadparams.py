#!/usr/bin/env python3
"""List the params an architecture definition declares but nothing uses.

    python3 code/tools/archgen/deadparams.py [path-substring ...]

A param is used when another param or any part names it in an expression, or when the engine or the game reads it
from the definition (ENGINE below: kept in step with architecture.js, code/js/arch/assemble.js and index.html). What is
left is usually a leftover from a part since taken out (a stair after the loft went), or a generator constant written
into the file as a record. Remove it in the generator (code/tools/archgen/*.py) when there is one, or else in the JSON.
"""
import json, os, re, sys
import folded

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "assets", "architecture"))))
# read by code, not by the definition's own expressions
ENGINE = {"detail", "look", "storey", "furnish", "seed",
          "maxDetail",             # code/js/arch/assemble.js: the detail cap
          "footW", "footD",        # architecture.js: a site keeping its own origin, its yard
          "glazed", "plate",       # architecture.js / index.html: glass panes, not shutters; plate glass
          "sx", "sy", "sz", "sailR"}   # architecture.js: the windmill's sail hub


def dead(doc):
    P = doc.get("params")
    if not isinstance(P, dict):
        return []
    out = []
    for k in P:
        if k.startswith("_") or k in ENGINE:
            continue
        rest = json.dumps({q: v for q, v in P.items() if q != k and not q.startswith("_")}) + json.dumps({q: v for q, v in doc.items() if q != "params"})
        if not re.search(r"(?<![\w.])" + re.escape(k) + r"(?!\w)", rest):
            out.append(k)
    return out


if __name__ == "__main__":
    want = sys.argv[1:]
    n = 0
    for d, _, fs in sorted(os.walk(ROOT)):
        for f in sorted(fs):
            if not f.endswith(".json"):
                continue
            key = os.path.relpath(os.path.join(d, f), ROOT)[:-5]
            if want and not any(w in key for w in want):
                continue
            ks = dead(folded.read(os.path.join(d, f)))
            if ks:
                n += len(ks)
                print(f"{key}: {', '.join(ks)}")
    print(f"{n} unused params")
