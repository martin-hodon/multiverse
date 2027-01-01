# lemurlib.py (2026-12-21, code/tools/creaturegen/rework/living3/): helpers for the galago, sifaka and golden lion tamarin
# (prosimians and small monkeys on the tarsier's standing-pose plan or on mammalsA/aprim.py).
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "small"))
import slib   # noqa: E402

def bushy_path_tail(P, tpt, rad, color, n=7, fleece=None, root=None, k=None, kc=None, id="tail", **kw):
    """a BUSHY tail down a rig `path` tail (tail, tail1, ...: the path chain's m = len(P)-2 bones): one TUBE a bone
    (n points each, overlapping a point at the joints), lumped by `fleece` (sculpt.js lumps: the fur's tips) -- the
    galago's; slib.bushy_tail does the same for a tail_arc tail. tpt(g) -> [x, y] the path point, rad(g) its radius;
    `root` an extra first point [x, y, z, r] buried in the rump."""
    m = len(P) - 2
    out = []
    for i in range(m):
        pts = [[*tpt((i + j / n) / m), 0, rad((i + j / n) / m)] for j in range(n + 1)]
        if i == 0 and root: pts = [root] + pts
        if i > 0:
            g = (i - 1 / n) / m; pts = [[*tpt(g), 0, rad(g)]] + pts
        s = {"id": id if i == 0 else f"{id}{i}", "type": "tube", "bone": "tail" if i == 0 else f"tail{i}", "pts": slib.r4(pts),
             "k": k if k is not None else rad(0.5) * 0.5, "kc": kc if kc is not None else rad(0.5) * 0.08, "color": color}
        if fleece: s["fleece"] = fleece
        s.update(kw); out.append(s)
    return out
