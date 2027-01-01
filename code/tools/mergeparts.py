#!/usr/bin/env python3
"""MERGE NUMBERED COPIES INTO ONE PART (2026-12-01): "stool 1" .. "stool 16" -- item parts written one a placement
(code/tools/place.py sets them down so) whose definitions are the same but for `at` -- become one part, "stool", with all
their placements in its `at`, at the first one's place in the file and in `build`. The assembly is the same: an item
part's copies share one build (its `seed` is the part's, not its name's -- code/js/arch/assemble.js part_item), and its markers
(the seats, the places at a table) come out at every placement as they did at each. Item parts only (a numbered wall or
floor is a storey's, named in the builds town.js writes); only where every copy is in `build`, or the asset has none.

    python3 code/tools/mergeparts.py village/chaguan [village/chaya ...]     # architecture assets
    ... --dry                                                          # only say what would merge

The file is written back in its own json dump (code/tools/jsonedit.py `form`): one laid out by hand is refused.
"""
import json, os, re, sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jsonedit import form, write_back  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def merge(doc):
    """[(base, [names])] merged in doc (changed in place)"""
    parts, build = doc["parts"], doc.get("build")
    groups = defaultdict(list)
    for k, p in parts.items():
        m = re.match(r"^(.*) (\d+)$", k)
        if m and isinstance(p, dict) and p.get("type") == "item":
            groups[(m.group(1), json.dumps({a: v for a, v in p.items() if a != "at"}, sort_keys=True))].append(k)
    done = []
    for (base, _), names in groups.items():
        every = [k for k in parts if re.match(rf"^{re.escape(base)} \d+$", k)]   # (all of that name's copies, or none)
        if len(names) < 2 or base in parts or len(every) != len(names) or (build is not None and not all(n in build for n in names)):
            continue
        names.sort(key=lambda n: int(n.rsplit(" ", 1)[1]))
        at = []
        for n in names:
            a = parts[n]["at"]
            at += a if a and isinstance(a[0], list) else [a]
        new = {}
        for k, p in parts.items():   # (the merged part where the first copy stood)
            if k == names[0]:
                new[base] = {**p, "at": at}
            elif k not in names:
                new[k] = p
        doc["parts"] = parts = new
        if build is not None:
            i = build.index(names[0])
            build[:] = [b for b in build if b not in names]
            build.insert(min(i, len(build)), base)
        done.append((base, names))
    return done


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry" in sys.argv
    for a in args:
        path = os.path.join(ROOT, "assets/architecture", a + ".json")
        raw = open(path, encoding="utf-8").read()
        doc = json.loads(raw)
        done = merge(doc)
        for base, names in done:
            print(f"{a}: {names[0]} .. {names[-1]} ({len(names)}) -> \"{base}\"")
        if done and (form(raw) is None if dry else not write_back(path, raw, doc)):
            print(f"{a}: laid out by hand -- not written (merge it by a text edit)")


if __name__ == "__main__":
    main()
