"""quadlib.py -- shared anatomy for four-legged animals (mammals first; dinosaurs and reptiles reuse the strands, legs,
feet, tails, horns and coat patterns). Every builder draws into a core.Pic in picture coordinates (256 box, facing
right, GROUND the ground line) and keeps THE LOOK: flat fills, the outline in the fill's own dark.

  strand(p, pts, widths, col)            a tapered smooth tube along a smooth curve through pts (tails, necks, horns,
                                         trunks, arms); widths: (w0, w1) or one per point; tip=True ends in a point
  chain_d(joints)                        the outline of a tube through [(x, y, w[, 'l'|'r' corner side])]
  leg(p, kind, top, fx, col, muscle=)   a whole leg from its top (inside the body) to the ground at x = fx:
                                         kind hoof | paw | plant (plantigrade) | pillar | arm | bent (primates) | short
                                         (foot: hoof, cloven, paw, sole, pillar, pad, hand, knuckle, grasp); muscle>0
                                         adds the shoulder / thigh tear-drop for a near leg drawn OVER the body
  near = legs4(p, ...); ...body...; near()   far pair under the body, near pair over it (walk= a stride); the near
                                         tops take the body's coat above the belly line (coat_cap; near(body=False): not)
  torso(rump, withers, chest, belly, nape=, throat=, tuck=, sag=)   body + neck as one outline flowing into the head
  primate_body(p, fur, shoulder=, hip=, plan='monkey'|'ape', hand='hand'|'knuckle') -> (body d, near)
  Frame(x, y, L, rot)                    a head's frame: origin at the back of the skull on the eye line, L its
                                         length (back of skull to nose tip), rot degrees (+ = nose down)
  head(p, fr, col, kind, **over)         a head profile by family: canid felid ursid bovid cervid equid rodent pig
                                         primate mustelid camelid -- returns key points (eye, nose, ear, horn, jaw..)
  ear / round_ear                        pointed (with an inner leaf) or round ears
  horn(p, pts, w0, col, rings=)          a tapering horn along a curve, ridged rings clipped to it
  spiral_horn(p, axis, w0, col, turns=)  a corkscrew horn winding about an axis curve
  locks / ragged / brow                  hanging hair in locks, a ragged hair sheet's outline, a primate's brow ridge
  antler(p, beam, tines, w, col)         a beam and its tines
  tail(p, pts, w0, w1, col, tuft=)       a tail, with a tuft (cow, lion) or none
  spots / rosettes / stripes / bands / blotches   coat patterns, each CLIPPED to the path given
  restroke(p, d, col)                    the outline drawn again over clipped patterns (they cover its inner half)
  claws: claws=True (or CLAW) on a leg gives short dark-horn hooks at the toe tips (claw_col)
  with belly(p): ...                     marks the body's underside layers (the near leg tops leave them out)
  scales(p, d, box, col, rim=)           overlapping shingle scales clipped to d (pangolin, reptiles)
"""
import math, random, re
from contextlib import contextmanager
from core import GROUND, smooth, shade, outline, mix, leaf_d, ellipse_d, f

HOOF = "#3b302a"
CLAW = True          # legacy: claws=CLAW means the default dark horn hooks
NOSE = "#2a2220"


# ---- curves and tubes --------------------------------------------------------------------------------------------------
def _unit(dx, dy):
    L = math.hypot(dx, dy) or 1
    return dx / L, dy / L


def resample(pts, k=None):
    """points along the smooth (Catmull-Rom) curve through pts (an open curve): k per segment, or (k None) about one
    every 20 px -- enough for a smooth outline, few enough to keep the file small"""
    P = [(q[0], q[1]) for q in pts]
    n = len(P)
    out = []
    for i in range(n - 1):
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)]
        kk = k or max(1, min(6, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / 20 + .5)))
        for s in range(kk):
            t = s / kk
            t2, t3 = t * t, t * t * t
            out.append(tuple(.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                   + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(P[-1])
    return out


def chain_d(joints, cap0=True, cap1=True, t=.75):
    """the closed outline of a tube through joints [(x, y, w[, flags])]: each side offset by w/2 along the normal.
    flags 'l' / 'r' make that side's offset a corner ('l' is the left of the direction of travel on screen: going
    DOWN a leg of a right-facing animal 'l' is its front, 'r' its back). A last joint of w 0 ends in a point. cap0/cap1: round ends (else flat)."""
    n = len(joints)
    L, R = [], []
    for i, j in enumerate(joints):
        x, y, w = j[:3]
        fl = j[3] if len(j) > 3 else ""
        a, b = joints[max(0, i - 1)], joints[min(n - 1, i + 1)]
        dx, dy = _unit(b[0] - a[0], b[1] - a[1])
        nx, ny = dy, -dx                       # screen coords (y down): the left of travel
        h = w / 2
        L.append((x + nx * h, y + ny * h, 0) if "l" in fl else (x + nx * h, y + ny * h))
        R.append((x - nx * h, y - ny * h, 0) if "r" in fl else (x - nx * h, y - ny * h))
    pts = []
    x0, y0, w0 = joints[0][:3]
    d0 = _unit(joints[1][0] - x0, joints[1][1] - y0)
    tip = joints[-1][2] == 0
    if not cap0:
        L[0] = (*L[0][:2], 0); R[0] = (*R[0][:2], 0)
    if tip:
        xe, ye = joints[-1][:2]
        pts = L[:-1] + [(xe, ye, 0)] + R[:-1][::-1]
    else:
        xe, ye, we = joints[-1][:3]
        de = _unit(xe - joints[-2][0], ye - joints[-2][1])
        if cap1:
            pts = L + [(xe + de[0] * we * .45, ye + de[1] * we * .45)] + R[::-1]
        else:
            L[-1] = (*L[-1][:2], 0); R[-1] = (*R[-1][:2], 0)
            pts = L + R[::-1]
    if cap0: pts.append((x0 - d0[0] * w0 * .45, y0 - d0[1] * w0 * .45))
    return _round(smooth(pts, t=t))


def rsmooth(pts, closed=True, t=1.0):
    """core.smooth with whole-pixel numbers"""
    return _round(smooth(pts, closed, t))


def _round(d):
    """a path's numbers rounded to whole pixels (a 256 box drawn with 3 px outlines does not need tenths): ~30 % smaller"""
    return re.sub(r"-?\d+\.\d+", lambda m: str(round(float(m.group()))), d)


def _widths(widths, n):
    if len(widths) == n: return list(widths)
    if len(widths) == 2: return [widths[0] + (widths[1] - widths[0]) * i / (n - 1) for i in range(n)]
    # several widths spread evenly along the points
    out = []
    for i in range(n):
        s = i / (n - 1) * (len(widths) - 1)
        k = min(int(s), len(widths) - 2)
        out.append(widths[k] + (widths[k + 1] - widths[k]) * (s - k))
    return out


def strand_d(pts, widths, k=None, tip=False, cap0=True, cap1=True, t=.8):
    P = resample(pts, k)
    if len(P) < 3 and (tip or widths[0] != widths[-1]):
        P = resample(pts, 2)
    W = _widths(widths, len(P))
    if tip: W[-1] = 0
    return chain_d([(x, y, w) for (x, y), w in zip(P, W)], cap0, cap1, t)


def strand(p, pts, widths, col, line=True, **kw):
    return p.path(strand_d(pts, widths, **kw), col, line)


def restroke(p, d, col, width=3.0):
    """the outline of d drawn again (after patterns clipped into it covered its inner half)"""
    p.path(d, "none", line=outline(col), width=width)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


# ---- legs and feet ------------------------------------------------------------------------------------------------------
def claw_col(col):
    """claws: short hooks of dark horn, a little of the foot's own colour in them"""
    return mix(col, "#3a3028", .7)


def _claws(p, x, gy, w, col, n=3, ln=None):
    """n short curved claws hooking down at the toe tips, the front one at x"""
    ln = ln or max(4.0, w * .34)
    h = max(3.0, w * .26)
    for i in range(n):
        cx = x - i * w * .2
        cy = gy - i * .8
        p.shape([(cx - 1.5, cy - h), (cx + ln * .55, cy - h * .95), (cx + ln, cy - .5, 0), (cx + ln * .25, cy - h * .3)],
                col, width=1.4, t=.7)


def _toes(p, pts, col, r):
    """little round bumps (fingers / toes) along pts"""
    for x, y in pts:
        oval(p, x, y, r, r * .85, col, width=2)


def foot(p, kind, x, w, col, gy=GROUND, fcol=None, claws=None):
    """a foot at the bottom of a leg whose lower end (width w) stands at x. claws: True (or CLAW) for dark horn hooks,
    or a colour"""
    pc = fcol or col
    cc = claw_col(pc) if claws in (True, CLAW) else claws
    if kind in ("hoof", "cloven"):
        hc = fcol or HOOF
        hh, hw = max(5, w * .55), w * .55
        p.shape([(x - hw, gy - hh), (x + hw * .8, gy - hh), (x + hw + hh * .55, gy, 0), (x - hw - 1, gy, 0)], hc, t=.3)
        if kind == "cloven":
            p.stroke("M%s,%s L%s,%s" % (f(x + hw * .55), f(gy - hh * .55), f(x + hw * .7 + 1), f(gy - 1)), outline(hc), 1.6)
    elif kind == "paw":
        p.shape([(x - w * .55, gy - w * .9), (x + w * .45, gy - w * .9), (x + w * .5, gy - w * .4), (x + w * 1.05, gy - w * .25),
                 (x + w * 1.05, gy, 0), (x - w * .6, gy, 0)], pc, t=.6)
        if cc: _claws(p, x + w * .95, gy, w, cc)
    elif kind == "sole":   # plantigrade: a long sole, toes forward
        p.shape([(x - w * .6, gy - w * .7), (x + w * .4, gy - w * .75), (x + w * 1.0, gy - w * .4), (x + w * 1.1, gy, 0),
                 (x - w * .75, gy, 0)], pc, t=.6)
        if cc: _claws(p, x + w * 1.0, gy, w, cc)
    elif kind == "pillar":
        nc = claws if claws and claws not in (True, CLAW) else mix(pc, "#f0e6d0", .55)
        for i in range(3):
            cx = x - w * .28 + i * w * .3
            p.shape([(cx - w * .12, gy), (cx - w * .12, gy - w * .14), (cx + w * .12, gy - w * .14), (cx + w * .12, gy)], nc, t=.8, width=2)
    elif kind == "pad":    # camel: a broad soft two-toed pad
        p.shape([(x - w * .7, gy - w * .5), (x + w * .5, gy - w * .55), (x + w * 1.1, gy - w * .2), (x + w * 1.1, gy, 0),
                 (x - w * .9, gy, 0)], pc, t=.6)
        oval(p, x + w * 1.15, gy - 2, 3, 2.2, fcol or HOOF, width=1.5)
    elif kind == "hand":   # a primate's hand flat on the ground: 3-4 finger lobes forward, the palm over their roots
        r = max(3.4, w * .32)
        _toes(p, [(x + w * .4 + i * r * 1.15, gy - r * .85) for i in range(2, -1, -1)], pc, r)
        p.shape([(x - w * .5, gy - w * .62), (x + w * .35, gy - w * .64), (x + w * .62, gy - w * .3), (x + w * .6, gy, 0),
                 (x - w * .55, gy, 0)], pc, t=.6)
    elif kind == "knuckle":  # an ape's fist on its knuckles: the folded fingers' knuckle lobes at the front and bottom
        r = max(3.6, w * .32)
        _toes(p, [(x + w * .45 - i * r * 1.1, gy - r * .9 - i * r * .2) for i in range(3)], pc, r)
        p.shape([(x - w * .6, gy - w * .95), (x + w * .4, gy - w * 1.0), (x + w * .62, gy - w * .6), (x + w * .3, gy - r * 1.2),
                 (x - w * .55, gy - 1, 0)], pc, t=.7)
    elif kind == "grasp":  # a monkey's / ape's foot: a long sole, toe lobes forward, the big toe apart below the ball
        r = max(3.4, w * .3)
        _toes(p, [(x + w * .75 + i * r * 1.1, gy - r * .85) for i in range(2, -1, -1)], pc, r)
        oval(p, x + w * .1, gy - r * .8, r * 1.3, r * .95, pc, width=2)
        p.shape([(x - w * .6, gy - w * .7), (x + w * .5, gy - w * .7), (x + w * .95, gy - w * .3), (x + w * .9, gy, 0),
                 (x - w * .7, gy, 0)], pc, t=.6)


# stance per kind: hock = the hock's height as a share of the leg; hoofed stand on straight forearms with the pastern
# angled forward to the hoof; dogs, cats and antelopes carry the hock high, bears and primates low
HOCK = {"hoof": .4, "paw": .34, "plant": .2, "pillar": .3, "short": .3, "arm": .2}


# ---- the near legs' tops take the body's coat -----------------------------------------------------------------------------
_NUM = re.compile(r"-?\d+(?:\.\d+)?")


def _bbox(d):
    """a rough box around a path's numbers (control points included: never smaller than the curve)"""
    n = [float(v) for v in _NUM.findall(d)]
    xs, ys = n[0::2], n[1::2]
    return (min(xs), min(ys), max(xs), max(ys)) if xs and ys else None


def _el_box(el):
    m = re.match(r'<path d="([^"]*)"', el)
    if m: return _bbox(m.group(1))
    if el.startswith(("<circle", "<ellipse")):
        a = dict(re.findall(r'(\w+)="([-\d.]+)"', el))
        cx, cy = float(a.get("cx", 0)), float(a.get("cy", 0))
        rx, ry = float(a.get("rx", a.get("r", 0))), float(a.get("ry", a.get("r", 0)))
        return (cx - rx, cy - ry, cx + rx, cy + ry)
    return None


def share(p, d):
    """put path d once into the picture's defs (id) and point every copy of it -- drawn, restroked, in clip paths -- at
    it with <use>: a body outline used five times is stored once. Returns the id."""
    key = 'd="%s"' % d
    for x in p.defs:
        if x.startswith("<path id=") and key in x: return re.match(r'<path id="(\w+)"', x).group(1)
    p._id += 1; sid = "s%d" % p._id
    p.defs.insert(0, '<path id="%s" %s/>' % (sid, key))
    use = '<use href="#%s"' % sid
    p.out = [e.replace('<path ' + key, use) for e in p.out]
    p.defs = [x if x.startswith("<path id=") else x.replace('<path ' + key, use) for x in p.defs]
    return sid


@contextmanager
def belly(p):
    """mark what is drawn inside as the body's UNDERSIDE (pale belly, a belly shade band): the near legs' tops, which
    take the body's coat, leave it out -- the outer leg shows the body's colour and pattern only.
        with clipped(p, body, fur):
            p.path(body, fur, line=False)
            with belly(p): p.path(belly_band, pale, line=False)"""
    p.raw("<!--u-->")
    yield
    p.raw("<!--/u-->")


def coat_cap(p, leg_d, body, col, front, top, i1=None, line=True):
    """paint a near leg's top -- the part lying on the body -- with the body's own coat (its fill and every pattern drawn
    since it, replayed inside leg AND body, outlines left out; NOT the underside: layers drawn inside `with belly(p)`,
    and big unmarked layers lying wholly in the body's lower half), so the leg's colour shows only below the belly line;
    then the leg's outline again, but only its lower part inside the body (the last ~40 % of the body's depth for a
    thigh, ~20 % for an upper arm): the muscle's contour without a marionette joint."""
    key = 'd="%s"' % body
    sid = share(p, body)
    use = '<use href="#%s"' % sid
    i0 = next((i for i, e in enumerate(p.out) if e.startswith(use) and 'fill="none"' not in e), None)
    if i0 is None: return
    lid = share(p, leg_d)
    lb = _bbox(leg_d)
    bx = _bbox(body)
    if lb and bx:   # only what lies where the leg overlaps the body can show
        lb = (max(lb[0], bx[0]), max(lb[1], bx[1]), min(lb[2], bx[2]), min(lb[3], bx[3]))
    els, depth, under = [], 0, False
    bb = _bbox(body)
    mid = (bb[1] + bb[3]) * .5
    for e in p.out[i0:i1]:
        if e == "<!--u-->": under = True; continue
        if e == "<!--/u-->": under = False; continue
        if under and not e.startswith(("<g", "</g>")): continue
        if e.startswith("</g>"):
            if depth: depth -= 1; els.append(e)
            continue
        if e.startswith("<g"):
            depth += 1; els.append(e); continue
        if e.startswith(use):
            if 'fill="none"' in e: continue
            e = re.sub(r' stroke="[^"]*" stroke-width="[^"]*" stroke-linejoin="round" stroke-linecap="round"', "", e)
        else:
            b = _el_box(e)
            if b and (b[2] < lb[0] or b[0] > lb[2] or b[3] < lb[1] or b[1] > lb[3]): continue
            # an unmarked big layer lying wholly in the body's lower half is an underside band too
            if b and e.startswith("<path") and b[1] > mid and b[2] - b[0] > 40: continue
            m = re.match(r'<path d="([^"]*)"', e)
            if m and len(m.group(1)) > 80:      # a long path drawn twice: store it once
                e = e.replace('<path d="%s"' % m.group(1), '<use href="#%s"' % share(p, m.group(1)))
        els.append(e)
    els += ["</g>"] * depth
    # drop groups left empty by the filter
    s = "".join(els)
    while True:
        s2 = re.sub(r'<g[^>]*></g>', "", s)
        if s2 == s: break
        s = s2
    tx, ty = top
    near_x = [(x, y) for x, y in zip(*[[float(v) for v in _NUM.findall(body)][k::2] for k in (0, 1)]) if abs(x - tx) < 24]
    belly = max(y for x, y in near_x) if near_x else ty + 30
    back = min(y for x, y in near_x) if near_x else ty - 30
    with p.clip(body):
        with p.clip(leg_d):
            p.raw(s)
        if line:
            y0 = belly - (belly - back) * (.22 if front else .42)
            with p.clip("M0,%s H256 V256 H0 Z" % f(y0)):
                p.raw('<use href="#%s" fill="none" stroke="%s" stroke-width="2.4" stroke-linejoin="round"/>'
                      % (lid, outline(col)))
    share(p, body)


def body_of(p, i0):
    """the body's outline: the biggest filled path drawn since p.out[i0]"""
    best, area, under = None, 0, False
    for e in p.out[i0:]:
        if e in ("<!--u-->", "<!--/u-->"): under = e == "<!--u-->"; continue
        if under: continue
        m = re.match(r'<path d="([^"]*)" fill="(#\w+)"', e)
        if not m: continue
        b = _bbox(m.group(1))
        a = (b[2] - b[0]) * (b[3] - b[1]) if b else 0
        if a > area: best, area = m.group(1), a
    return best


def leg(p, kind, top, fx, col, *, w=18, front=True, foot_=None, fcol=None, claws=None, gy=GROUND, bend=1.0, low=None,
        line=True, muscle=0.0, hock=None, body=None, coat_end=None):
    """a leg from top (x, y) -- the shoulder / hip joint, inside the body -- to the ground at fx. w: its width at the
    top; low: the lower leg's width (by kind otherwise); hock: the hock's height (share of the leg, HOCK by kind).
    muscle > 0 (px) gives it the muscled top drawn OVER the body: the shoulder and upper arm, or the thigh, as a
    tear-drop from `top` (set it a third to half way up the flank) widening over `muscle` px into the leg (the near
    legs; the far ones, drawn under the body, need none). body: the body's outline -- the top then takes the body's coat
    (coat_cap) and the leg's own colour shows only below the belly line.
    Returns the leg's outline (to clip a pattern into)."""
    i_end = len(p.out) if coat_end is None else coat_end
    tx, ty = top
    H = gy - ty
    hk = hock or HOCK.get(kind, .3)
    J = None
    if kind == "hoof":
        lw = low or w * .3
        hh = max(5, lw * .55)
        pf = H * .035                                   # the pastern's forward lean
        if front:
            J = [(tx, ty, w), (tx - H * .03, ty + H * .3, w * .62), (fx - pf, gy - H * .33, lw * 1.25),
                 (fx - pf, gy - hh - H * .07, lw), (fx + 1, gy - hh + 1, lw * 1.1)]
        else:
            J = [(tx, ty, w), (tx + H * .1 * bend, ty + H * .3, w * .68), (fx - pf - H * .12 * bend, gy - H * hk, lw * 1.25, "r"),
                 (fx - pf, gy - hh - H * .07, lw), (fx + 1, gy - hh + 1, lw * 1.1)]
        end = (fx + 1, lw * 1.1, foot_ or "cloven")
    elif kind == "paw":
        lw = low or w * .38
        if front:
            J = [(tx, ty, w), (tx - H * .04, ty + H * .32, w * .6), (fx - 2, gy - H * .16, lw), (fx, gy - lw * .7, lw)]
        else:
            J = [(tx, ty, w), (tx + H * .12 * bend, ty + H * .3, w * .66), (fx - H * .16 * bend, gy - H * hk, lw * 1.05, "r"),
                 (fx - 1, gy - lw * .7, lw)]
        end = (fx, lw, foot_ or "paw")
    elif kind == "plant":   # plantigrade: bears, badgers
        lw = low or w * .72
        if front:
            J = [(tx, ty, w), (tx - H * .02, ty + H * .5, w * .84), (fx - 1, gy - lw * .55, lw)]
        else:
            J = [(tx, ty, w), (tx + H * .08 * bend, ty + H * .4, w * .8), (fx - lw * .3, gy - max(H * hk, lw * .55), lw, "r"),
                 (fx - lw * .1, gy - lw * .5, lw)]
        end = (fx, lw, foot_ or "sole")
    elif kind == "pillar":  # elephants, rhinos, the big extinct beasts
        lw = low or w * .84
        J = [(tx, ty, w), (tx + (fx - tx) * .5, ty + H * .5, w * .86), (fx, gy - lw * .3, lw), (fx, gy, lw * 1.04)]
        end = (fx, lw, foot_ or "pillar")
    elif kind == "arm":     # a primate's arm: long and nearly straight, the elbow a little back, hand or knuckles down
        lw = low or w * .62
        J = [(tx, ty, w), (tx + (fx - tx) * .35 - H * .05 * bend, ty + H * .48, w * .74), (fx, gy - lw * .75, lw)]
        end = (fx, lw, foot_ or "hand")
    elif kind == "bent":    # a primate's hind leg: the knee forward, the shin back down to a grasping foot
        lw = low or w * .55
        J = [(tx, ty, w), (tx + H * .3 * bend, ty + H * .45, w * .7), (fx - lw * .2, gy - lw * .9, lw * .9)]
        end = (fx, lw, foot_ or "grasp")
    elif kind == "short":   # a short stubby leg (rodents, mustelids): thigh then a foot
        lw = low or w * .6
        J = [(tx, ty, w), (lerp((tx, ty), (fx, gy), .55)[0], ty + H * .55, w * .75), (fx, gy - lw * .6, lw)]
        end = (fx, lw, foot_ or "paw")
    else:
        raise ValueError(kind)
    if muscle:
        # the muscled top: the leg's first joint widened, a narrower rounded cap up the flank (a tear-drop)
        m = muscle
        if front:
            J = [(tx - m * .1, ty, w * .6), (tx, ty + m, w * 1.05)] + [j for j in J[1:] if j[1] > ty + m + 4]
        else:   # the thigh: a broad tear-drop, its back edge rounding with the rump
            J = [(tx - m * .2, ty + m * .1, w * .75), (tx + m * .1, ty + m * .95, w * 1.15)] + \
                [j for j in J[1:] if j[1] > ty + m + 4]
    d = p.path(chain_d(J, cap1=False, t=.7), col, line)
    foot(p, end[2], end[0], end[1], col, gy, fcol, claws)
    if muscle and body:
        coat_cap(p, d, body, col, front, top, i_end, line=bool(line))
    return d


def legs4(p, kind, ftop, htop, ffx, hfx, col, far=None, wf=20, wh=26, spread=10, hkind=None, lowf=None, lowh=None,
          walk=0, muscle=None, hock=None, **kw):
    """the four legs: the FAR pair now (in shade, under the body), and returns near() to draw the NEAR pair after the
    body, over it, with their muscled tops (muscle px up the flank: ~ the leg's width by default). Front leg from
    ftop to the ground at ffx, hind from htop to hfx; the far pair `spread` px apart (front far one ahead, hind far one
    behind). walk: one diagonal pair (near front, far hind) that far forward, the other back -- a walking stride."""
    far = far or shade(col, -.22)
    hk = hkind or kind
    leg(p, kind, (ftop[0] + spread * .5, ftop[1]), ffx + spread - walk, far, w=wf, low=lowf, hock=hock, **kw)
    leg(p, hk, (htop[0] - spread * .5, htop[1]), hfx - spread + walk * .8, far, w=wh, front=False, low=lowh, hock=hock, **kw)
    i0 = len(p.out)

    def near(body=None):
        """draws the near pair; returns their outlines (front, hind). Their tops take the body's coat: body = its
        outline, found by itself (the biggest path drawn since legs4) when not given; body=False: the legs' own colour"""
        if body is None: body = body_of(p, i0)
        i1 = len(p.out)
        mf = wf * .9 if muscle is None else muscle
        mh = wh * 1.0 if muscle is None else muscle * 1.15
        a = leg(p, kind, ftop, ffx + walk, col, w=wf, low=lowf, muscle=mf, hock=hock, body=body or None, coat_end=i1, **kw)
        b = leg(p, hk, htop, hfx - walk * .8, col, w=wh, front=False, low=lowh, muscle=mh, hock=hock, body=body or None,
                coat_end=i1, **kw)
        return a, b
    return near


# ---- bodies ---------------------------------------------------------------------------------------------------------------
def torso(rump, withers, chest, belly, *, nape, throat, back=(), tuck=0.0, sag=0.0, crest=3.0, buttock=None, hump=0.0):
    """a quadruped's body and neck as ONE outline (the neck flows from the withers into the head, no square stop):
    rump -- the top of the rump at the tail; withers (x, y); nape / throat -- where the neck meets the head's back
    (top and underside; Frame points); chest -- the front of the chest; belly -- the belly line's y at mid-body.
    tuck lifts the belly toward the hind legs (dogs, cats, antelopes); sag lowers it in the middle (cattle, pigs);
    back: extra back-line points between rump and withers; hump raises the withers."""
    rx, ry = rump
    wx, wy = withers
    wy -= hump
    cx, cy = chest
    bt = buttock or (rx - 6, ry + (belly - ry) * .5)
    L = cx - rx
    mid_neck = lerp((wx, wy), nape, .5)
    pts = [bt, (rx, ry), *back, (wx, wy), (mid_neck[0], mid_neck[1] - crest), nape, throat,
           lerp(throat, (cx, cy), .55), (cx, cy), (cx - L * .08, belly + sag * .5), (rx + L * .55, belly + sag),
           (rx + L * .28, belly - tuck), (rx + L * .1, belly - tuck * .6 + (bt[1] - belly) * .2)]
    return rsmooth(pts)


def neck_pts(fr, k):
    """the head's nape and throat (where torso()'s neck meets it), from its frame and HEADS params"""
    return fr(.06, -k["hs"] * .5), fr(k["m"] * .3, k["jd"] * .85)


# ---- primates -------------------------------------------------------------------------------------------------------------
def primate_body(p, fur, *, shoulder, hip, gy=GROUND, aw=18, lw=24, hand="hand", plan="monkey", far=None, hcol=None,
                 spread=10, arch=8, chest_drop=14):
    """a monkey's or an ape's body plan on all fours: LONG arms reaching the ground (hands with finger bumps, or knuckles),
    bent hind legs on grasping feet, a curved spine -- plan 'monkey' carries the rump at or above the shoulder, 'ape'
    slopes the back down from high shoulders. Draws the far limbs and the body; returns (body d, near()) -- near()
    draws the near arm and leg over the body. gy: the ground line the hands and feet stand on (a branch, a rock)."""
    far = far or shade(fur, -.25)
    hcol = hcol or shade(fur, -.08)
    sx, sy = shoulder
    hx, hy = hip
    leg(p, "arm", (sx + spread * .6, sy), sx + 8 + spread, far, w=aw, gy=gy, foot_=hand, fcol=shade(hcol, -.2))
    leg(p, "bent", (hx - spread * .5, hy), hx + 4 - spread, far, w=lw, gy=gy, foot_="grasp", fcol=shade(hcol, -.2))
    r = (aw + lw) * .68
    if plan == "ape":
        pts = [(hx - r * .9, hy + r * .3), (hx - r * .7, hy - r * .55), ((hx + sx) / 2, (hy + sy) / 2 - r * .75 - arch * .3),
               (sx, sy - r * .95), (sx + r * .8, sy - r * .3), (sx + r * .55, sy + r * .55), ((hx + sx) / 2, hy + r * .55),
               (hx, hy + r * .7)]
    else:
        pts = [(hx - r * .85, hy + r * .25), (hx - r * .6, hy - r * .6), ((hx + sx) / 2, min(hy, sy) - r * .7 - arch),
               (sx, sy - r * .7), (sx + r * .7, sy - r * .1), (sx + r * .45, sy + r * .55), ((hx + sx) / 2, max(hy, sy) + r * .45 - chest_drop * .2),
               (hx, hy + r * .6)]
    body = rsmooth(pts)
    p.path(body, fur)


    def near(body=body):
        """draws the near leg and arm; returns their outlines (leg, arm); their tops take the body's coat (body=False:
        not)"""
        i1 = len(p.out)
        a = leg(p, "bent", (hx, hy), hx + 4, fur, w=lw, gy=gy, foot_="grasp", fcol=hcol, muscle=lw * .8, body=body or None, coat_end=i1)
        b = leg(p, "arm", (sx, sy), sx + 8, fur, w=aw, gy=gy, foot_=hand, fcol=hcol, muscle=aw * .9, body=body or None, coat_end=i1)
        return a, b
    return body, near


# ---- heads ----------------------------------------------------------------------------------------------------------------
class Frame:
    """a head's frame: (x, y) the back of the skull on the eye line, L px from there to the nose tip, rot degrees
    (+ turns the nose down). Local u runs back->nose (0..1), v downward (both in units of L)."""
    def __init__(self, x, y, L, rot=0.0):
        self.x, self.y, self.L = x, y, L
        a = math.radians(rot)
        self.c, self.s = math.cos(a), math.sin(a)

    def __call__(self, u, v):
        return (self.x + (u * self.c - v * self.s) * self.L, self.y + (u * self.s + v * self.c) * self.L)

    def pts(self, pts):
        return [(*self(q[0], q[1]), *q[2:]) for q in pts]

    def d(self, pts, t=1.0):
        return rsmooth(self.pts(pts), t=t)

    def len(self, k):
        return k * self.L


# m: where the muzzle starts (0..1); hs: crown height; stop: the forehead's dip; hm / md: the muzzle's height above /
# depth below the eye line at the tip; jd: the jaw's depth at the cheek; eye: (u, v); nose: (u, v) of the nose pad
HEADS = {
    "canid":    dict(m=.48, hs=.34, stop=.06, hm=.1, md=.1, jd=.3, eye=(.42, -.1), er=.055, ear=(.22, -.3)),
    "felid":    dict(m=.74, hs=.5, stop=.03, hm=.16, md=.14, jd=.38, eye=(.62, -.18), er=.07, ear=(.3, -.42)),
    "ursid":    dict(m=.52, hs=.42, stop=.1, hm=.14, md=.14, jd=.38, eye=(.46, -.16), er=.045, ear=(.18, -.38)),
    "bovid":    dict(m=.42, hs=.3, stop=.0, hm=.25, md=.22, jd=.32, eye=(.3, -.16), er=.05, ear=(.14, -.12)),
    "cervid":   dict(m=.44, hs=.3, stop=.03, hm=.12, md=.13, jd=.28, eye=(.36, -.13), er=.06, ear=(.14, -.24)),
    "equid":    dict(m=.36, hs=.28, stop=.0, hm=.16, md=.16, jd=.36, eye=(.28, -.14), er=.05, ear=(.12, -.26)),
    "rodent":   dict(m=.6, hs=.46, stop=.0, hm=.3, md=.22, jd=.38, eye=(.46, -.18), er=.07, ear=(.22, -.4)),
    "pig":      dict(m=.42, hs=.36, stop=.0, hm=.2, md=.14, jd=.3, eye=(.38, -.16), er=.04, ear=(.16, -.34)),
    "primate":  dict(m=.8, hs=.5, stop=.12, hm=.12, md=.1, jd=.44, eye=(.62, -.2), er=.06, ear=(.3, -.1), snout=.3),
    "mustelid": dict(m=.6, hs=.36, stop=.02, hm=.14, md=.12, jd=.3, eye=(.52, -.12), er=.06, ear=(.2, -.3)),
    "camelid":  dict(m=.4, hs=.3, stop=.04, hm=.17, md=.2, jd=.3, eye=(.32, -.16), er=.055, ear=(.12, -.26)),
}


def felid_pts(k):
    """a cat's round head: domed crown, a short nose, a small chin"""
    hs, jd = k["hs"], k["jd"]
    return [(0, -.08), (.06, -hs * .75), (.3, -hs), (.56, -hs * .84), (.74, -hs * .5), (.9, -hs * .34), (1.0, -hs * .16, 0),
            (.98, .02), (.92, .12), (.86, jd * .55), (.74, jd * .72), (.44, jd), (.14, jd * .8)]


def primate_pts(k):
    """a primate's head: a round cranium, the brow ridge, a flat face or (snout 0..1) a dog-like muzzle"""
    s, hs, jd = k.get("snout", .3), k["hs"], k["jd"]
    b = .72 - .34 * s                        # where the brow is
    return [(0, -.04), (.04, -hs * .7), (.28, -hs), (b - .06, -hs * .82), (b + .04, -hs * .5), (b + .02, -hs * .34, 0),
            (b + (1 - b) * .4, -hs * .28 + .06 * s), (.97, -.2 + .08 * (1 - s)), (1.0, -.04), (.97, .08), (.9, jd * .5),
            (b + (1 - b) * .3, jd * .8), (b - .1, jd), (.3, jd * .96), (.08, jd * .7)]


PROFILES = {"felid": felid_pts, "primate": primate_pts}


def head_pts(k):
    m, hs, stop, hm, md, jd = k["m"], k["hs"], k["stop"], k["hm"], k["md"], k["jd"]
    br = hm + (hs * .8 - hm) * .35           # the bridge's height just before the muzzle
    return [(0, -hs * .45), (m * .42, -hs), (m * .82, -hs * .88 + stop), (m + (1 - m) * .25, -br - stop * .2),
            (.93, -hm), (1.0, -hm * .25 + md * .15), (.97, md * .6), (.86, md), (m + (1 - m) * .2, md + (jd - md) * .25),
            (m * .7, jd), (m * .18, jd * .85)]


def head(p, fr, col, kind="canid", eye=True, nose=True, mouth=True, ncol=NOSE, iris="#1d1a18", pts=None, **over):
    """the head's profile by family (HEADS; any key overridden), drawn in frame fr; returns its key points in picture
    coords: d (the outline, to clip into), eye, nose, ear (the ear's base), crown, chin, jaw, k (the params)"""
    k = {**HEADS[kind], **over}
    P = pts or PROFILES.get(k.get("profile", kind), head_pts)(k)
    d = p.path(fr.d(P), col)
    out = dict(d=d, k=k, crown=fr(k["m"] * .42, -k["hs"]), chin=fr(.86, k["md"]), jaw=fr(k["m"] * .7, k["jd"]),
               nose=fr(.985, -k["hm"] * .2), ear=fr(*k["ear"]), eye=fr(*k["eye"]), fr=fr)
    if mouth:
        a = fr(.98, k["md"] * .42); b = fr(k["m"] + (1 - k["m"]) * .25, k["md"] * .5)
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(a[0]), f(a[1]), f((a[0] + b[0]) / 2), f((a[1] + b[1]) / 2 + 1), f(b[0]), f(b[1])), outline(col), 2)
    if nose:
        n = fr(.975, -k["hm"] * .3 + .01)
        oval(p, n[0], n[1], fr.len(.06), fr.len(.05), ncol, line=False)
    if eye:
        e = out["eye"]
        p.eye(e[0], e[1], max(2.2, fr.len(k["er"])), iris=iris)
    return out


def ear(p, base, tip, w, col, inner=None, bend=0.0, round_=.45, line=True):
    p.leaf(base, tip, w, col, bend=bend, round_=round_, line=line)
    if inner:
        b2 = lerp(base, tip, .12)
        p.leaf(b2, lerp(base, tip, .82), w * .5, inner, bend=bend, round_=round_, line=False)


def round_ear(p, c, r, col, inner=None, ry=None):
    oval(p, c[0], c[1], r, ry or r, col)
    if inner: oval(p, c[0] + r * .1, c[1] + r * .1, r * .55, (ry or r) * .55, inner, line=False)


# ---- horns, antlers, tails ------------------------------------------------------------------------------------------------
def horn(p, pts, w0, col, w1=0, rings=0, ring_col=None, k=None):
    """a horn along the smooth curve through pts, w0 wide at its base tapering to a point; rings: that many ridges"""
    P = resample(pts, k or (3 if rings else None))
    if len(P) < 4: P = resample(pts, 3)
    n = len(P)
    W = [w0 + (w1 - w0) * (i / (n - 1)) ** 1.1 for i in range(n)]
    W[-1] = 0
    d = p.path(chain_d([(x, y, w) for (x, y), w in zip(P, W)], cap0=False), col)
    if rings:
        rc = ring_col or outline(col)
        with p.clip(d):
            for r in range(rings):
                i = min(n - 2, 1 + int((n - 3) * r / max(1, rings)))
                (x, y), (x2, y2) = P[i], P[i + 1]
                dx, dy = _unit(x2 - x, y2 - y)
                h = W[i] * .7
                p.stroke("M%s,%s Q%s,%s %s,%s" % (f(x + dy * h), f(y - dx * h), f(x + dx * 2), f(y + dy * 2), f(x - dy * h), f(y + dx * h)), rc, 1.6)
    return d


def spiral_horn(p, axis, w0, col, turns=2.0, amp=5.0, rings=None, ring_col=None):
    """a corkscrew / spiral horn (addax, blackbuck, kudu, eland): the horn's centre line winds about the axis curve
    `turns` times, amp px to each side, tapering to a point; a ridge ring at each turn's crossing"""
    A = resample(axis, 4)
    n = len(A)
    pts = []
    for i, (x, y) in enumerate(A):
        a, b = A[max(0, i - 1)], A[min(n - 1, i + 1)]
        dx, dy = _unit(b[0] - a[0], b[1] - a[1])
        s = i / (n - 1)
        o = amp * (1 - s * .5) * math.sin(2 * math.pi * turns * s)
        pts.append((x + dy * o, y - dx * o))
    return horn(p, pts, w0, col, rings=rings if rings is not None else int(turns * 4), ring_col=ring_col, k=2)


def antler(p, beam, tines, w, col):
    """beam: points from the burr up; tines: [(s, tip)] -- from s (0..1 along the beam) out to tip (a point or points)"""
    B = resample(beam, 4)
    for s, tip in tines:
        b = B[min(len(B) - 1, int(round(s * (len(B) - 1))))]
        pts = [b] + (list(tip) if isinstance(tip[0], (tuple, list)) else [tip])
        strand(p, pts, (w * .75, w * .4), col)
    strand(p, beam, (w, w * .5), col)


def tail(p, pts, w0, w1, col, tuft=None, tuft_len=None, line=True, tip=False):
    d = strand(p, pts, (w0, w1), col, line=line, tip=tip)
    if tuft:
        a, b = pts[-2], pts[-1]
        dx, dy = _unit(b[0] - a[0], b[1] - a[1])
        L = tuft_len or w0 * 2.4
        p.leaf((b[0] - dx * 3, b[1] - dy * 3), (b[0] + dx * L, b[1] + dy * L), max(w0 * 1.3, L * .42), tuft)
    return d


def oval(p, cx, cy, rx, ry, col, rot=0, line=True, width=3.0):
    """an outlined ellipse as an <ellipse> element (Pic.blob draws a 24-point path: this is a tenth of its size)"""
    tr = ' transform="rotate(%s %s %s)"' % (f(rot), f(cx), f(cy)) if rot else ""
    p.raw('<ellipse cx="%s" cy="%s" rx="%s" ry="%s"%s %s/>' % (f(cx), f(cy), f(rx), f(ry), tr, p._attrs(col, line, width, 1.0)))


def dot(p, cx, cy, rx, ry, col, rot=0, opacity=1.0):
    """a small plain ellipse (no outline) as an <ellipse> element: cheap for the many spots of a coat"""
    if abs(rx - ry) < .3 and not rot:
        p.raw('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (f(cx), f(cy), f(rx), col)); return
    p.raw('<ellipse cx="%s" cy="%s" rx="%s" ry="%s"%s fill="%s"%s/>' % (f(cx), f(cy), f(rx), f(ry),
          ' transform="rotate(%s %s %s)"' % (f(rot), f(cx), f(cy)) if rot else "", col, ' opacity="%s"' % f(opacity) if opacity < 1 else ""))


def contour(p, pts, col, width=2.2):
    """an inner contour line (a thigh's or shoulder's edge on the body), in col's outline colour"""
    p.stroke(smooth(pts, closed=False), outline(col), width)


def locks(p, base_pts, length, col, w=9.0, lean=-3.0, seed=1, line=True):
    """long hair hanging in locks: a pointed lock from each base point straight down `length` px (+-25 %), leaning by
    lean px; drawn from the back so the front ones overlap"""
    rng = random.Random(seed)
    for x, y in base_pts:
        L = length * rng.uniform(.75, 1.25)
        p.leaf((x, y), (x + lean + rng.uniform(-2, 2), y + L), w * rng.uniform(.85, 1.15), col, round_=.3, line=line)


def ragged(top, bottom_y, x0, x1, n, seed=1, depth=10):
    """the outline of a sheet of long hair: top points (x1 -> x0) then a ragged pointed hem between x0 and x1 at
    bottom_y (tips `depth` px below the notches) -- a closed point list for Pic.shape"""
    rng = random.Random(seed)
    hem = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        if i % 2 == 0: hem.append((x, bottom_y + depth * rng.uniform(.45, 1.25), 0))
        else: hem.append((x, bottom_y + rng.uniform(-2, 2)))
    return list(top) + hem


def brow(p, F, col, u=(.52, .74), v=-.3, w=.09):
    """a primate's brow ridge over the eye: a short thick bar in the face's darker tone"""
    p.path(strand_d([F(u[0], v + .02), F((u[0] + u[1]) / 2, v - .02), F(u[1], v + .03)], (F.len(w), F.len(w * .7))), shade(col, -.25))


# ---- coat patterns (call inside nothing; each clips to d itself) -----------------------------------------------------------
def spots(p, d, box, col, r=4.0, gap=12.0, seed=1, jitter=.35, var=(.7, 1.25), squash=.8, rot=0, turn=False):
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    bb = _bbox(d)       # spots wholly outside d's box are clipped away anyway: don't write them
    with p.clip(d):
        row = 0
        y = y0
        while y <= y1:
            x = x0 + (gap / 2 if row % 2 else 0)
            while x <= x1:
                rr = r * rng.uniform(*var)
                cx, cy = x + rng.uniform(-1, 1) * gap * jitter, y + rng.uniform(-1, 1) * gap * jitter
                ro = round(rot + rng.uniform(-30, 30)) if squash < .95 and turn else rot
                if not bb or (bb[0] - rr < cx < bb[2] + rr and bb[1] - rr < cy < bb[3] + rr):
                    dot(p, cx, cy, rr, rr * squash, col, rot=ro)
                x += gap
            y += gap * .87; row += 1


def rosettes(p, d, box, col, mid, r=6.0, gap=17.0, seed=1, jitter=.25):
    """leopard / jaguar rosettes: broken rings of col round a centre a little darker than the coat (mid)"""
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    bb = _bbox(d)
    with p.clip(d):
        row, y = 0, y0
        while y <= y1:
            x = x0 + (gap / 2 if row % 2 else 0)
            while x <= x1:
                cx, cy = x + rng.uniform(-1, 1) * gap * jitter, y + rng.uniform(-1, 1) * gap * jitter
                rr = r * rng.uniform(.8, 1.15)
                a0 = rng.uniform(0, 6.28)
                aa = [a0 + i * 1.57 + rng.uniform(-.2, .2) for i in range(4)]
                if bb and not (bb[0] - 2 * rr < cx < bb[2] + 2 * rr and bb[1] - 2 * rr < cy < bb[3] + 2 * rr):
                    x += gap; continue
                dot(p, cx, cy, rr * .7, rr * .55, mid)
                for a in aa:
                    dot(p, cx + math.cos(a) * rr, cy + math.sin(a) * rr * .8, rr * .42, rr * .26, col, rot=round(math.degrees(a) + 90))
                x += gap
            y += gap * .85; row += 1


def stripes(p, d, xs, y0, y1, col, w=6.0, slant=0.0, taper=.25, wave=0.0, seed=1):
    """stripes from y0 (top) down to y1 at each x in xs, w wide, leaning by slant px over their height, tapering to
    taper*w at the bottom end; wave bends them"""
    rng = random.Random(seed)
    with p.clip(d):
        for x in xs:
            s = slant + rng.uniform(-2, 2)
            pts = [(x, y0), (x + s * .5 + wave, (y0 + y1) / 2), (x + s, y1)]
            p.path(strand_d(pts, (w, w * taper), cap0=True, cap1=True), col, line=False)


def bands(p, d, xs, y0, y1, col, w=5.0, slant=0.0):
    with p.clip(d):
        for x in xs:
            p.path(strand_d([(x, y0), (x + slant, y1)], (w, w)), col, line=False)


def blotches(p, d, box, col, rim, r=12.0, gap=26.0, seed=1, stretch=1.25, width=3.2):
    """clouded-leopard / giraffe blotches: irregular patches of col edged in rim"""
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    with p.clip(d):
        row, y = 0, y0
        while y <= y1:
            x = x0 + (gap / 2 if row % 2 else 0)
            while x <= x1:
                cx, cy = x + rng.uniform(-3, 3), y + rng.uniform(-3, 3)
                rr = r * rng.uniform(.8, 1.2)
                pts = [(cx + math.cos(a) * rr * rng.uniform(.75, 1.15) * stretch, cy + math.sin(a) * rr * rng.uniform(.75, 1.1) * .8)
                       for a in [i * math.pi / 3 + rng.uniform(-.2, .2) for i in range(6)]]
                p.path(rsmooth(pts), col, line=rim, width=width)
                x += gap
            y += gap * .8; row += 1


def scales(p, d, box, col, rim=None, r=7.0, gap=None, back=1, seed=1):
    """overlapping scales (pangolin; later reptiles / dinosaurs) clipped to d: rows of rounded scales whose free edge
    points backward (back=1: to the left, the animal facing right), each row offset half a scale; drawn rear-first so
    the scales nearer the head lie over the bases of those behind them. rim: their outline (the coat's dark)"""
    rng = random.Random(seed)
    gap = gap or r * 1.5
    x0, y0, x1, y1 = box
    rim = rim or outline(col)
    with p.clip(d):
        xs = []
        row, y = 0, y0
        while y <= y1:
            x = x0 + (gap / 2 if row % 2 else 0)
            while x <= x1 + gap:
                xs.append((x + rng.uniform(-1, 1), y + rng.uniform(-1, 1)))
                x += gap
            y += gap * .72; row += 1
        for x, y in sorted(xs, key=lambda q: q[0] * back):
            oval(p, x, y, r, r * .78, col, width=2, line=rim)


@contextmanager
def clipped(p, d, col):
    """draw inside d, then put d's outline back on top"""
    with p.clip(d):
        yield
    restroke(p, d, col)
