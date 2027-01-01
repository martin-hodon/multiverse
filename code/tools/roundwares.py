#!/usr/bin/env python3
"""ROUND WARES (2026-12-30): what is thrown, cast, blown or stuffed has no bands -- its turned parts are shaded round
(`smooth`, items.js lathe: a real edge, over some 50 degrees, stays one). Shading only: not a triangle more. The item
generators pass what they write through `round_wares`; run by itself it goes over the files as they are (the ones written
by hand too):

    python3 code/tools/roundwares.py
"""
import json, os

ITEMS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/items")
WARES = {"tools/pitcher", "tools/sack", "tools/sack-standing", "tableware/jug", "tableware/kettle", "tableware/samovar", "tableware/goblet",
         "tableware/cooking-pot", "tableware/tea-bowl", "tableware/bowl", "tableware/cauldron", "tools/bell", "tools/leather-churn",
         "tools/flowerpot", "toys/spinning-top", "tableware/bottle", "tools/oil-lamp", "tools/great-drum", "mushrooms/amanita",
         "mushrooms/boletus", "mushrooms/chanterelle", "toys/rag-doll", "tools/scarecrow", "tools/transport-amphora", "tools/pithos", "tools/storage-jar"}


def round_wares(path, doc):
    if path in WARES:
        for q in doc.get("parts", []):
            if q.get("type") == "lathe" and not (q.get("faceted") or q.get("wrap") or q.get("arc")):
                q["smooth"] = True
    return doc


if __name__ == "__main__":
    for path in sorted(WARES):
        full = os.path.join(ITEMS, path + ".json")
        if not os.path.exists(full): print("no such item:", path); continue
        old = json.load(open(full)); new = round_wares(path, json.loads(json.dumps(old)))
        if new != old:
            with open(full, "w") as f: json.dump(new, f, indent=1, ensure_ascii=False); f.write("\n")
            print("rounded", path)
