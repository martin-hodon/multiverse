# coatlib.py (2026-12-21, code/tools/creaturegen/rework/living3/): long hair that LIES ON THE BODY and then hangs -- a gelada's
# cape, an uakari's shaggy coat. Built on primlib.lock (a tapered flat `horn` ribbon).
import math
from primlib import lock

def lying_locks(pre, rng, sect, x0, x1, rows, env, colors, bone=lambda x: "body", n=24, r0=0.01, when=None, **kw):
    """A COAT OF LONG LOCKS lying over the back and hanging down the flanks. sect(x) -> (top y, half-height, half-width)
    of the trunk's cross-section at x (standing pose, an ellipse round (x, top - half-height)); x0 > x1 the span along the
    body; rows: [(start angle from the spine (rad), lift off the skin (m), length share)], each row n locks staggered;
    env(x) the lock length there; colors a list picked in turn (tones); bone(x) the bone a lock rides. Each lock leaves
    the skin TANGENTIALLY (no spikes along the spine), follows the back's curve round to the flank's widest, then falls,
    drifting back, its length varied +-25 %. The coat strands (bodymesh) always lean back along the body: these hang."""
    S = []
    k = 0
    for row, (a0, off, rr) in enumerate(rows):
        for i in range(n):
            x = x0 - (x0 - x1) * (i + 0.5 * (row % 2)) / n + (rng.random() - 0.5) * 0.01
            top, hh, hw = sect(x)
            yc = top - hh
            aa = a0 + (rng.random() - 0.5) * 0.15
            L = env(x) * rr * (0.75 + 0.5 * rng.random())
            P = lambda ang, o: [x, yc + (hh + o) * math.cos(ang), (hw + o) * math.sin(ang)]
            path = [P(max(0.0, aa - 0.22), -0.006), P(aa, off)]
            arc, ang = 0.0, aa
            while ang < math.pi / 2 - 0.05:
                nxt = min(math.pi / 2, ang + 0.35); q = P(nxt, off + 0.006 * (nxt - aa))
                arc += math.dist(path[-1], q); path.append(q); ang = nxt
            rest = max(0.02, L - arc); e = path[-1]
            bk = 0.02 + 0.02 * rng.random(); wob = (rng.random() - 0.5) * 0.01
            path += [[e[0] - bk * 0.4, e[1] - rest * 0.5, e[2] + 0.008 + wob], [e[0] - bk, e[1] - rest, e[2] + 0.012 + wob * 1.5]]
            s = lock(f"{pre}{k}", path, r0 * (1 - 0.1 * row) * (0.8 + 0.4 * rng.random()), color=colors[(i + row) % len(colors)],
                     bone=bone(x), up=[0.0, math.cos(aa), math.sin(aa)], **kw)
            if when: s["when"] = when
            S.append(s); k += 1
    return S
