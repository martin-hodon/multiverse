# shared for the extinct birds (2026-12-21): load a parts-rigged bird, scale it uniformly (dlib.scale_def: parts, sculpt,
# feather rows), write it to creatures/birds/, index, check, render
import sys, os, json
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "dozen")); sys.path.insert(0, os.path.join(HERE, "..", "..", "sc", "sea2", "gen"))
from dlib import scale_def
from sealib import dumps_def
import ilib
REPO = os.path.normpath(os.path.join(HERE, "../..", "..", "..", ".."))
def load(base, name, K):
    d = read(os.path.join(REPO, f"assets/creatures/birds/{base}.json"))
    d["name"] = name
    for k in ("variants", "coats", "_coats"): d.pop(k, None)
    d["sculpt"]["_about"] = f"(from birds/{base}.json at {K}; see _about)"
    scale_def(d, K)
    return d
def by(d, i): return next(s for s in d["sculpt"]["shape"] if s["id"] == i)
def finish(d, argv):
    name = d["name"]
    out = os.path.join(REPO, f"assets/creatures/birds/{name}.json")
    open(out, "w").write(dumps_def(d, 4)); print("wrote", out)
    ilib.reg(name, "birds"); ilib.check(name)
    if "--shot" in argv: ilib.render(name, argv[argv.index("--shot") + 1] if len(argv) > argv.index("--shot") + 1 else "side,q,head", "birds")
