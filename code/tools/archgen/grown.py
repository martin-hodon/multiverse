"""GROWN TREES for the buildings whose generators still draw trunks and crowns (2027-01-01): at the same places stand trees of
code/js/plants instead -- `plant` markers of a fitting species and height. TREES says which parts of which building; whatever
writes a building or its finish (solids.write, kit.write_json) asks here, so a generator run again keeps them.
Clipped trees, pot plants and trees carved in stone stay shapes.

    python3 code/tools/archgen/grown.py NAME...        the assets as they are now, converted in place (all of TREES: --all)

A line: (the parts, a pattern over whole names; the species; the height in metres; of a wood of hundreds, one tree in so many)."""
import json, os, re, sys
R = lambda w: rf"{w} (trunks?|crowns?|foliage|spires|fronds|stems|leaves|needles|blossom|flowers)\b.*"
BROAD, CYP, ORANGE = R("broadleaf"), R("(.* )?cypress(es)?"), R("(.* )?oranges?")
TREES = {
    "moritzburg": [(R("tree"), "linden", 7.5, 1)],
    "alhambra": [(ORANGE, "citrus", 3.6, 1), (CYP, "cypress", 11.5, 1)],
    "aurea": [(R("tree"), "plane", 7.5, 1)],
    "bourtange": [(R("lime"), "linden", 7.5, 1), (R("tree"), "oak", 9.5, 1.5)],
    "brihadisvara": [(R("(outer|court) tree"), "mango", 8.5, 1), (R("palm"), "coconut", 10, 1)],
    "chenonceau": [(R("allee"), "linden", 8, 1)],
    "cordoba": [(ORANGE, "citrus", 3.6, 1), (R("palm"), "palm", 9.5, 1)],
    "epidaurus": [(R("pine"), "pine", 7.5, 1)],
    "fushimi-inari": [(R("cedar"), "cryptomeria", 16.5, 1.5), (BROAD, "oak", 9, 1.5)],
    "hatshepsut": [(R("persea"), "laurel", 3.6, 1)],
    "konark": [(R("palm"), "coconut", 10, 1)],
    "la-rotonda": [(R("lemon"), "citrus", 1.5, 1), (CYP, "cypress", 11.5, 1), (BROAD, "oak", 9, 1)],
    "elbphilharmonie": [(BROAD, "linden", 8, 1)],
    "guggenheim-bilbao": [(BROAD, "plane", 9, 1), (R("palm"), "palm", 9.5, 1), (R("poplar"), "poplar", 12, 1), (R("round tree"), "citrus", 3.6, 1), (R("pine"), "pine", 7.5, 1)],
    "mont-saint-michel": [(R("wood"), "oak", 9, 1)],
    "mount-rushmore": [(R("pine"), "pine", 17, 1)],
    "neuschwanstein": [(r"spruces( trunks)?", "spruce", 12.4, 1), (r"spruces 2( trunks)?", "spruce", 15, 1), (r"spruces 3( trunks)?", "spruce", 17.6, 1)],
    "park-guell": [(R("pine small"), "pine", 5.5, 2), (R("pine"), "pine", 8.2, 2), (R("pine tall"), "pine", 11.5, 2), (R("carob small"), "olive", 4, 1), (R("carob"), "olive", 5.2, 2), (R("palm"), "palm", 9, 1), (R("palm tall"), "palm", 12.5, 1)],
    "pena-palace": [(R("cypress"), "cypress", 12, 1), (R("oak"), "oak", 10, 1), (R("camellia"), "rhododendron", 3, 1), (R("tree fern"), "treefern", 4, 1)],
    "petronas-towers": [(R("palm"), "coconut", 9.5, 1), (BROAD, "albizia", 8.6, 1)],
    "qasr-al-nur": [(CYP, "cypress", 11.5, 1), (R("fruit tree"), "citrus", 3.6, 1), (R("plane"), "plane", 10.7, 1)],
    "registan": [(R("court trees"), "plane", 8.6, 1)],
    "sagrada-familia": [(R("plane trees"), "plane", 9, 1)],
    "sanssouci": [(BROAD, "linden", 9.5, 1)],
    "segovia-aqueduct": [(R("tree"), "plane", 9, 1), (r"cypresses", "cypress", 11, 1), (R("pine"), "pine", 9, 1)],
    "shwedagon": [(R("bodhi"), "fig", 8, 1), (R("trees"), "mango", 8.6, 1)],
    "st-sophia-kyiv": [(R("lime"), "linden", 8, 1), (R("chestnut"), "chestnut", 9, 1)],
    "statue-of-liberty": [(R("trees"), "plane", 9, 1)],
    "taj-mahal": [(r"cypresses", "cypress", 4.8, 1)],
    "topkapi": [(R("tree"), "plane", 9, 1), (r"cypress(es| trunks)", "cypress", 9, 1)],
    "wild-goose-pagoda": [(R("pine"), "pine", 7.5, 1)],
    "yunding": [(R("cypress"), "cypress", 11.4, 1), (R("ginkgo"), "ginkgo", 14, 1), (R("pine"), "pine", 9, 1), (R("willow"), "willow", 9, 1)],
    "itimad-ud-daulah": [(r"cypresses", "cypress", 6.5, 1)], "humayun-tomb": [(r"cypresses", "cypress", 6.5, 1)], "bibi-ka-maqbara": [(r"cypresses", "cypress", 6.5, 1)],
    "einstein-tower": [(r"trees( trunks)?", "pine", 12.5, 1)],
    "temple-of-the-inscriptions": [(r"jungle( trunks)?", "ceiba", 14, 1)],
    "fallingwater": [(BROAD, "oak", 10, 1)], "habitat-67": [(BROAD, "maple", 8.6, 1)], "winter-palace": [(BROAD, "linden", 9, 1)],
    "burg-eltz": [(R("beech"), "beech", 11, 1)],
    "leshan-buddha": [(R("camphor"), "laurel", 9, 1)],
    "aachen-cathedral": [(R("plane trees'"), "plane", 10, 1)],
    "hanging-gardens": [(R("palms"), "palm", 9, 1), (CYP, "cypress", 11.5, 1), (ORANGE, "citrus", 3.6, 1), (R("planes"), "plane", 9, 1)],
    "grottoes-of-catullus": [(R("olive"), "olive", 5.5, 1)],
    "karlstejn-castle": [(R("ridge tree"), "oak", 9, 1)],
    "krak-des-chevaliers": [(R("oak"), "oak", 8.6, 1), (CYP, "cypress", 11.5, 1), (R("olive"), "olive", 4.5, 1)],
    "cliff-palace": [(r"tree (trunks|crowns) 1", "juniper", 2.6, 1), (r"tree (trunks|crowns) 2", "pine", 3.6, 1), (r"tree (trunks|crowns) 3", "juniper", 4.8, 1)],
    "great-zimbabwe": [(R("msasa 1"), "albizia", 7.2, 1), (R("msasa 2"), "albizia", 5.8, 1), (R("msasa 3"), "albizia", 4.8, 1)],
    "villa-jovis": [(R("pine"), "pine", 7.5, 1)], "miramare": [(R("pine"), "pine", 7.5, 1)],
    "golden-temple": [(R("ber tree"), "mulberry", 5.5, 1)],
    "golconda-fort": [(R("slope tree"), "albizia", 8, 1)],
    "matsumoto": [(R("pine"), "pine", 4.6, 1), (R("cherry"), "cherry", 5.2, 1)],
    "trevi-fountain": [(r"lemon (stems|crowns)|lemons", "citrus", 2.4, 1)],
    "marina-bay-sands": [(r"lobby trees", "fig", 7.4, 1), (r"palms", "coconut", 6.8, 1)],
    "palermo-cathedral": [(R("palm"), "palm", 9.5, 1)], "lednice": [(CYP, "cypress", 11.5, 1)], "dunrobin": [(CYP, "yew", 7, 1)],
    "lichtenstein": [(BROAD, "beech", 9, 1)], "kladruby": [(BROAD, "linden", 9, 1)], "gendarmenmarkt": [(R("7.0"), "linden", 8.6, 1)],
    "wilhelmshoehe": [(r"wood's firs", "spruce", 14, 3), (R("wood's trees"), "beech", 11, 3)],
}
name_of = lambda path: os.path.splitext(os.path.basename(path))[0]


def grown(path, doc):
    """a building's document with its drawn trees grown"""
    for pat, species, h, every in TREES.get(name_of(path), ()) if isinstance(doc, dict) and "/architecture/" in path.replace(os.sep, "/") else ():
        P, hit = doc.get("parts", {}), lambda k: re.fullmatch(pat, k) and P[k].get("type") != "marker" and isinstance(P[k].get("at"), list)
        old = [k for k in P if hit(k)]; at = {}
        for k in sorted(old, key=lambda k: not re.search("trunk|stem", k)):   # (the trunks first: a crown's place is its foot, high up)
            if not re.search("trunk|stem", k) and at: continue
            for a in P[k]["at"]: at.setdefault((round(a[0], 1), round(a[2], 1)), a)
        A = [a for i, a in enumerate(at.values()) if int((i + 1) / every) > int(i / every)]
        if not A: continue
        about = next((P[k]["_about"] for k in old if "_about" in P[k]), None); stem = re.sub(r" (trunks?|stems)\b", "", min(old, key=lambda k: not re.search("trunk|stem", k))) + " grown"; new = {}
        for v, f in enumerate((1, .9, 1.12)):
            if A[v::3]: new[f"{stem} {v + 1}"] = {"type": "marker", "role": "plant", **({"_about": about} if about and not v else {}), "at": A[v::3], "data": {"kind": "tree", "species": species, "height": round(h * f, 2), "seed": [1 + i % 3 for i in range(len(A[v::3]))] if len(A[v::3]) > 1 else 1 + v}}
        doc = {**doc, "parts": {n: p for k, q in P.items() for n, p in (new.items() if k == old[0] else () if k in old else [(k, q)])}}
        if isinstance(B := doc.get("build"), list): doc["build"] = [n for k in B if k not in old or k == old[0] for n in (new if k == old[0] else [k])] + ([] if old[0] in B else list(new))
        if "signature" in doc: doc["signature"] = [k for k in doc["signature"] if k not in old]
    return doc


def bare(path, fin):
    """its finish without the rules for them"""
    L = TREES.get(name_of(path)) if "/finishes/" in path.replace(os.sep, "/") and isinstance(fin, dict) else None
    if not L or not isinstance(fin.get("rules"), list): return fin
    gone = lambda k: isinstance(k, str) and any(re.fullmatch(p, k) for p, *_ in L); rules = []
    for r in fin["rules"]:
        K = r.get("parts") if isinstance(r, dict) else None
        if gone(K): continue
        if isinstance(K, list) and any(map(gone, K)):
            if not (K := [k for k in K if not gone(k)]): continue
            r = {**r, "parts": K}
        rules.append(r)
    return {**fin, "rules": rules}


if __name__ == "__main__":
    import folded, solids
    from kit import ROOT, write_json
    for n in TREES if "--all" in sys.argv else sys.argv[1:]:
        f = f"{ROOT}/assets/architecture/{n}.json"; doc = folded.unfold(json.load(open(f))); new = grown(f, doc)
        if new is doc: print(n, "nothing to do"); continue
        solids.write(f, new); print(n, *[f"{len(p['at'])} {p['data']['species']}" for k, p in new["parts"].items() if k not in doc["parts"]], sep=", ")
        g = f"{ROOT}/assets/finishes/{n}.json"
        if os.path.exists(g):
            raw = open(g).read(); old = json.loads(raw); fin = bare(g, old)
            if fin != old: write_json(g, fin, indent=len(re.match(r"\{\n( *)", raw)[1]) if re.match(r"\{\n( *)", raw) else None, ensure_ascii=raw.isascii())
