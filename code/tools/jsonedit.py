#!/usr/bin/env python3
"""EDIT ONE VALUE OF A JSON FILE BY ITS PATH (2026-12-01) -- for the files a json dump writes exactly as they are
(periods.json, farms.json and about three in four assets: found out, not assumed -- the file is dumped back in its own
indent and compared before anything is changed; a file laid out by hand is refused, for a text edit or code/tools/addrule.py).

    python3 code/tools/jsonedit.py assets/world/periods.json periods.greek.town.without append '"sawPit"'
    python3 code/tools/jsonedit.py assets/world/periods.json periods.islamic.town.farm.sawPit set '"yakhchal"'
    python3 code/tools/jsonedit.py assets/world/periods.json periods.modern.town.without remove '"limeKiln"'
    python3 code/tools/jsonedit.py assets/world/periods.json periods.maya.town.cemetery get

A path's keys are split on dots (a list index is a number). `set` makes a missing last key; the value is JSON.
"""
import json, os, sys


def form(raw):
    """the dump that writes `raw` back exactly -- (indent, ensure_ascii) -- or None"""
    d = json.loads(raw)
    nl = "\n" if raw.endswith("\n") else ""
    for ind in (1, 2, 4, None):
        for asc in (False, True):
            if json.dumps(d, indent=ind, ensure_ascii=asc) + nl == raw:
                return ind, asc, nl
    return ("lines", False, "") if isinstance(d, dict) and brief_lines(d) == raw else None


def brief_lines(d):
    """a building in its short form, a line to a part (code/tools/archgen/solids.py)"""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "archgen"))
    from solids import lines
    return lines(d)


def dump(d, f):
    return brief_lines(d) if f[0] == "lines" else json.dumps(d, indent=f[0], ensure_ascii=f[1]) + f[2]


def write_back(path, raw, doc):
    """write doc over the file `raw` was read from, in that file's own dump -- False (nothing written) where it was
    laid out by hand (code/tools/place.py, code/tools/mergeparts.py)"""
    f = form(raw)
    if f is None:
        return False
    open(path, "w", encoding="utf-8").write(dump(doc, f))
    return True


def walk(d, keys):
    for i, k in enumerate(keys):
        try:
            d = d[int(k)] if isinstance(d, list) else d[k]
        except (KeyError, IndexError, ValueError, TypeError):
            sys.exit(f"no {'.'.join(keys[:i + 1])}")
    return d


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    path, where, op = sys.argv[1:4]
    raw = open(path, encoding="utf-8").read()
    f = form(raw)
    if not f:
        sys.exit(f"{path}: not written as a plain json dump (laid out by hand) -- edit its text instead")
    doc = json.loads(raw)
    keys = where.split(".")
    if op == "get":
        print(json.dumps(walk(doc, keys), ensure_ascii=False))
        return
    if len(sys.argv) < 5:
        sys.exit(f"{op}: needs a JSON value")
    val = json.loads(sys.argv[4])
    parent, last = walk(doc, keys[:-1]), keys[-1]
    if op == "set":
        if isinstance(parent, list): parent[int(last)] = val
        else: parent[last] = val
    elif op in ("append", "remove"):
        lst = parent[int(last)] if isinstance(parent, list) else parent.setdefault(last, []) if op == "append" else parent[last]
        if not isinstance(lst, list):
            sys.exit(f"{where} is no list")
        if op == "append":
            if val in lst:
                sys.exit(f"{where} has {sys.argv[4]} already -- nothing written")
            lst.append(val)
        else:
            if val not in lst:
                sys.exit(f"{where} has no {sys.argv[4]} -- nothing written")
            lst.remove(val)
    else:
        sys.exit(f"unknown op {op}: get, set, append, remove")
    ind, asc, nl = f
    out = dump(doc, f)
    json.loads(out)
    open(path, "w", encoding="utf-8").write(out)
    print(f"{path}: {where} {op} {sys.argv[4]}")


if __name__ == "__main__":
    main()
