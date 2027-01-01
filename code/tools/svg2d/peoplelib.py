"""peoplelib.py -- the supermarket game's people: full standing figures, FRONT view, one consistent build.

THE FIGURE (every person keeps it, so a crowd of them reads as one cast):
  - feet on y = 238 (FOOT), adult top of hair ~ y 33, ~205 tall; head about 1/5 of the height (friendly, a little
    stylised); child ~140 tall with a bigger head; teen and elder a few px shorter than an adult
  - flat 2-3 tones, outlines in each fill's own dark (core's look), light from the upper left: a darker band clipped
    onto the right side of torso / trousers
  - face: dot eyes with a glint, short brows, a small smile, a soft blush -- no nose, no caricature

  b = Body(kind)                       'adult' | 'teen' | 'elder' | 'child' | 'seated' -- the joints (b.cx, b.hip,
                                       b.sh, b.cy ...), arms set from presets or points (b.arm(side, spec))
  person(p, b, skin, hair, ...)        draws the whole figure in layers and calls the hooks
        hair=(style, colour)           styles: crop side buzz bald bob long bun pony afro curly puffs braids locs twists
                                       hijab
        top=(kind, colour, ...)        tee polo shirt sweater hoodie jacket coat cardigan dress whitecoat tabard track
        legs=(kind, colour)            trousers jeans skirt shorts none
        shoes=(kind, colour)           shoe sneaker boot
        arms={-1: spec, 1: spec}       side -1 = viewer's left; spec 'down' 'out' 'front' 'chest' 'lift' 'hip' or
                                       (elbow, hand) points
        hooks: back(p, b)  over(p, b)  head(p, b)  hold(p, b)  -- drawn behind the body, over the torso (aprons,
               vests, straps), on the head (hats, headsets), in the hands (held things, before the front hands)
  held things / wear: basket, tote, paper_list, phone, briefcase, cane, balloon, backpack, scarf, carton, parcel, mop,
        hammer, tool_belt, cable_coil, fish, clipboard, radio, newspaper, folder, cup, bouquet, bottle, badge, glasses,
        caps and hats (cap, flat_cap, toque, hard_hat, peaked_cap, paper_cap), headset, headphones, apron, hivis
  UNIFORM: TEAL / MINT / TROUSER_GREY -- the game's own chain (deep teal polo, mint collar & trim, blank white badge)
"""
import math
from core import asset, shade, smooth, poly, rect_d, oval_d, arc_d, outline, mix, f, STROKE, rot_pts

FOOT = 238
TEAL, MINT, TROUSER_GREY = "#1f6f6b", "#9fe3c9", "#3d4246"
SKIN = {1: "#f6d6bf", 2: "#ebbf9c", 3: "#d49a6f", 4: "#b27650", 5: "#8a5636", 6: "#643b25"}
HAIR = {"black": "#2a2220", "dark": "#3e2a1f", "brown": "#6b4428", "auburn": "#8e3b22", "ginger": "#c0652c",
        "blond": "#d9b45f", "grey": "#a9a7a3", "white": "#e4e1da", "salt": "#7d7872"}
EYE, MOUTH_K = "#2a201b", -.45
VIEW, PHASE = "front", None   # the walk renderer sets these: view front|back|side, phase 0..3 (None: the still picture)
_STATE = {"mirror": False, "nohand": False}
ALT = {}                      # (wear function name, view) -> its drawing in that view (see the WALK part at the end)


def views(fn):
    """a wear / headwear function that looks different from behind or the side: in those views it draws ALT[(name, view)]
    (or nothing, when it can't be seen from there)"""
    def wrap(p, b, *a, **k):
        if b.view == "front": return fn(p, b, *a, **k)
        alt = ALT.get((fn.__name__, b.view))
        return alt(p, b, *a, **k) if alt else None
    wrap.__name__ = fn.__name__
    wrap.__wrapped__ = fn
    return wrap


def ol(c):
    """the outline for a fill: core's own dark, but a cool grey for near-white cloth (no olive edges on white coats)"""
    import colorsys
    from core import _rgb
    return "#5b646b" if colorsys.rgb_to_hls(*_rgb(c))[1] > .86 else True


def side_shade(p, d, x0, col, opacity=1.0):
    """a darker band on the right of the shape d (from x0 to its right edge): the shadowed side (drawn mirrored inside
    a mirrored back view, so the light stays on the upper left)"""
    with p.clip(d):
        if _STATE["mirror"]: p.path(poly([(-4, 0), (256 - x0, 0), (256 - x0, 256), (-4, 256)]), col, line=False, opacity=opacity)
        else: p.path(poly([(x0, 0), (260, 0), (260, 256), (x0, 256)]), col, line=False, opacity=opacity)


class Body:
    KINDS = {   # leg, torso, neck, head rx, ry, shoulder half-width, hip half-width, arm length, arm w, leg w, hand r
        "adult": (96, 60, 5, 16.5, 20, 30, 21, 68, 15, 19, 6.5),
        "teen": (90, 57, 5, 16, 19.5, 27, 19, 64, 14, 18, 6.2),
        "elder": (91, 58, 4, 16.5, 20, 29, 22, 65, 15, 19, 6.5),
        "child": (56, 42, 3, 16, 18, 20, 15, 46, 11, 14, 5.2),
        "seated": (58, 56, 5, 16.5, 20, 30, 21, 66, 15, 19, 6.5),
    }

    def __init__(self, kind="adult", cx=128, build=0):
        L, T, n, rx, ry, sw, hw, arm, aw, lw, hr = self.KINDS[kind]
        self.kind, self.cx = kind, cx
        self.L, self.T, self.rx, self.ry = L, T, rx, ry
        self.sw, self.hw = sw + build, hw + build
        self.arm_len, self.aw, self.lw, self.hr = arm, aw, lw, hr
        self.hip = FOOT - L
        if kind == "seated": self.hip = 182
        self.sh = self.hip - T
        self.chin = self.sh - n
        self.cy = self.chin - ry
        self.top = self.cy - ry
        self.arms, self.specs = {}, {}
        self.view, self.phase = VIEW, PHASE
        for s in (-1, 1): self.arm(s, "down")

    def X(self, side, dx): return self.cx + side * dx

    def shoulder(self, side): return (self.X(side, self.sw - 6), self.sh + 8)

    def arm(self, side, spec):
        """set the arm on a side (-1 viewer's left, 1 right) from a preset or (elbow, hand); returns the hand point"""
        sw, sh, A, hip = self.sw, self.sh, self.arm_len, self.hip
        X = lambda dx: self.X(side, dx)
        if isinstance(spec, str):
            front = spec in ("front", "chest", "belly", "lift")
            el, ha = {
                "down": ((X(sw + 1), sh + A * .55), (X(sw - 1), sh + A)),
                "out": ((X(sw + 4), sh + A * .54), (X(sw + 9), sh + A * .96)),
                "front": ((X(sw + 2), sh + A * .58), (X(11), hip - 8)),
                "belly": ((X(sw + 2), sh + A * .6), (X(sw * .55), hip - 2)),
                "chest": ((X(sw + 3), sh + A * .66), (X(13), sh + A * .48)),
                "lift": ((X(sw + 5), sh + A * .62), (X(sw + 4), sh + A * .3)),
                "hip": ((X(sw + 14), sh + A * .42), (X(sw - 4), hip - 4)),
            }[spec]
        else:
            el, ha = spec[0], spec[1]
            front = spec[2] if len(spec) > 2 else abs(ha[0] - self.cx) < sw - 4
        self.arms[side] = (el, ha, front)
        self.specs[side] = spec
        return ha

    def hand(self, side): return self.arms[side][1]


# ---- the figure -----------------------------------------------------------------------------------------------------------
def person(p, b, skin, hair=("crop", HAIR["dark"]), top=("tee", "#4f86c6"), legs=("trousers", "#3b4a63"),
           shoes=("shoe", "#3a2e2a"), arms=None, sleeves="long", sleeve_col=None, cuff=None, collar=None, inner=None,
           back=None, over=None, head=None, hold=None, face=None, shadow=True, hands=True, top_hold=None, hands_over=None,
           hold_far=None):
    for s, spec in (arms or {}).items(): b.arm(s, spec)
    if b.view != "front" or b.phase is not None:
        return walk_person(p, b, dict(skin=skin, hair=hair, top=top, legs=legs, shoes=shoes, sleeves=sleeves, sleeve_col=sleeve_col,
                                      cuff=cuff, collar=collar, inner=inner, back=back, over=over, head=head, hold=hold, face=face or {},
                                      shadow=shadow, hands=hands, top_hold=top_hold, hands_over=hands_over or {},
                                      hold_far=hold_far))
    if shadow: p.shadow(b.cx, 78 if b.kind != "child" else 56, y=FOOT, h=6, opacity=.16)
    style, hcol = hair
    if style in HAIR_BACK: HAIR_BACK[style](p, b, hcol)
    if back: back(p, b)
    tkind, tcol = top[0], top[1]
    scol = sleeve_col or tcol
    for s in (-1, 1):
        if not b.arms[s][2]: draw_arm(p, b, s, skin, scol, sleeves, cuff, hands)
    if b.kind != "seated" and legs[0] != "none":
        draw_legs(p, b, skin, legs, shoes, tkind)
    neck(p, b, skin)
    draw_top(p, b, top, inner=inner, collar=collar)
    if over: over(p, b)
    draw_head(p, b, skin, hair, face or {})
    if head: head(p, b)
    if hold: hold(p, b)
    for s in (-1, 1):
        if b.arms[s][2]: draw_arm(p, b, s, skin, scol, sleeves, cuff, hands)
    if top_hold:   # a thing held up in front of the arm (a cup, a bottle): drawn over it, the hand again on top
        top_hold(p, b)
    for s, h in (hands_over or {}).items():   # hands drawn again over what they hold (a bag's handles)
        (h if callable(h) else (lambda p, at, r, sk, side: hand(p, at, r, sk)))(p, b.hand(s), b.hr, skin, s)
    return b


def draw_arm(p, b, s, skin, col, sleeves, cuff, hands=True):
    el, ha, _ = b.arms[s]
    sx, sy = b.shoulder(s)
    w = b.aw
    # the wrist sits a hand's radius back from the hand, along the forearm
    L = math.hypot(ha[0] - el[0], ha[1] - el[1]) or 1
    wr = (ha[0] - (ha[0] - el[0]) / L * b.hr * .9, ha[1] - (ha[1] - el[1]) / L * b.hr * .9)
    if sleeves == "short":
        mid = (sx + (el[0] - sx) * .7, sy + (el[1] - sy) * .7)
        p.tube(smooth([mid, el, wr], closed=False, t=.6), skin, w - 3)
        p.tube(smooth([(sx, sy), mid], closed=False), cuff or col, w + 2, line=ol(col))
        if cuff:   # the trim: a band at the sleeve's end (the sleeve drawn again a little shorter over it)
            k = 4.5 / max(1, math.hypot(mid[0] - sx, mid[1] - sy))
            m2 = (mid[0] - (mid[0] - sx) * k, mid[1] - (mid[1] - sy) * k)
            p.stroke(smooth([(sx, sy), m2], closed=False), col, w + 2)
    else:
        p.tube(smooth([(sx, sy), el, wr], closed=False, t=.6), col, w, line=ol(col))
        if cuff:
            c0 = (wr[0] + (el[0] - wr[0]) / L * 5, wr[1] + (el[1] - wr[1]) / L * 5)
            p.stroke("M%s,%s L%s,%s" % (f(c0[0]), f(c0[1]), f(wr[0]), f(wr[1])), cuff, w - 1)
    if hands: hand(p, ha, b.hr, skin)


def hand(p, at, r, skin):
    if _STATE["nohand"]: return
    p.circle(at[0], at[1], r, skin)


def draw_legs(p, b, skin, legs, shoes, tkind):
    kind, col = legs[0], legs[1]
    cx, hip, lw = b.cx, b.hip, b.lw
    ank = FOOT - 9
    gap, out = 3.5, lw - 2
    skirt = kind == "skirt" or tkind in ("dress",)
    shorts = kind == "shorts"
    if skirt or shorts:
        y0 = hip + (34 if skirt else 20)
        for s in (-1, 1):
            p.path(poly([(cx + s * 4, y0), (cx + s * (lw - 2), y0), (cx + s * (out - 4), ank), (cx + s * (gap + 1.5), ank)]),
                   legs[2] if len(legs) > 2 else skin)
    if not skirt:
        bot = hip + 36 if shorts else ank
        o2 = lw + 1 if shorts else out
        i2 = gap + (1 if shorts else 0)
        d = poly([(cx - b.hw, hip - 8), (cx + b.hw, hip - 8), (cx + b.hw + 1, hip + 18), (cx + o2, bot), (cx + i2, bot),
                  (cx, hip + 26), (cx - i2, bot), (cx - o2, bot), (cx - b.hw - 1, hip + 18)])
        p.path(d, col)
        side_shade(p, d, cx + b.hw * .45, shade(col, -.18))
        if kind == "jeans":
            for s in (-1, 1):
                p.stroke("M%s,%s L%s,%s" % (f(cx + s * (b.hw - 3)), f(hip + 4), f(cx + s * (out - 6)), f(bot - 4)), shade(col, .25), 1.4, .8)
    # shoes: front view, rounded toe-caps
    skind, scol = shoes
    for s in (-1, 1):
        x = cx + s * (gap + out) / 2 + s * 1
        w = out - gap + 6
        if skind == "boot":
            p.path(rect_d(x - w / 2, FOOT - 30, w, 30, (3, 3, 4, 4)), scol)
            p.stroke("M%s,%s L%s,%s" % (f(x - w / 2 + 2), f(FOOT - 26), f(x + w / 2 - 2), f(FOOT - 26)), shade(scol, .3), 2)
        else:
            p.path(rect_d(x - w / 2, FOOT - 11, w, 11, (7, 7, 3, 3)), scol)
            if skind == "sneaker":
                p.stroke("M%s,%s L%s,%s" % (f(x - w / 2 + 1.5), f(FOOT - 3), f(x + w / 2 - 1.5), f(FOOT - 3)), "#f4f4f0", 3)


def neck(p, b, skin):
    p.limb((b.cx, b.chin - 10), (b.cx, b.sh + 4), 14 if b.kind != "child" else 11, 14 if b.kind != "child" else 11, shade(skin, -.12))


def torso_d(b, hem, flare=0, neck_dip=6):
    cx, sh, sw, hw, hip = b.cx, b.sh, b.sw, b.hw, b.hip
    nw = 9 if b.kind != "child" else 7
    pts = [(cx - nw, sh - 1), (cx, sh + neck_dip), (cx + nw, sh - 1)]
    R = [(cx + sw - 5, sh + 1), (cx + sw, sh + 9), (cx + sw - 2, sh + 26), (cx + hw + 1, hip - 14), (cx + hw + 2 + flare, hem, 0)]
    L = [(2 * cx - x, y, *r) for x, y, *r in reversed(R)]
    return smooth(pts + R + L, t=.8)


TOPS = {  # hem below the hip, flare at the hem
    "tee": (4, 0), "polo": (4, 0), "shirt": (6, 0), "sweater": (6, 0), "hoodie": (8, 1), "track": (6, 0),
    "jacket": (12, 2), "cardigan": (10, 1), "coat": (46, 7), "dress": (46, 13), "whitecoat": (18, 3), "tabard": (6, 0),
    "overall": (4, 0), "blazer": (12, 2), "uniform": (6, 0),
}


def draw_top(p, b, top, inner=None, collar=None):
    kind, col = top[0], top[1]
    hem_off, flare = TOPS[kind]
    if b.kind == "child": hem_off = int(hem_off * .7)
    hem = b.hip + hem_off
    cx, sh = b.cx, b.sh
    if kind == "dress":
        # a bodice and a flared skirt in one
        d = torso_d(b, hem, flare)
    else:
        d = torso_d(b, hem, flare, neck_dip=9 if kind in ("jacket", "blazer", "cardigan", "coat") else 6)
    p.path(d, col, line=ol(col))
    side_shade(p, d, cx + b.sw * .42, shade(col, -.16))
    dk = shade(col, -.38)
    if kind in ("jacket", "blazer", "cardigan", "coat"):
        ic = inner or "#f1ede4"
        gap = 9 if kind in ("cardigan", "coat") else 7
        yv = b.hip - 6 if kind == "cardigan" else sh + 44
        vd = poly([(cx - 9, sh - 1), (cx + 9, sh - 1), (cx, yv)])
        p.path(vd, ic)
        if kind in ("jacket", "blazer", "coat"):
            for s in (-1, 1):   # lapels: from the neck along the V's edge, a notch, back to the V low down
                p.path(poly([(cx + s * 9, sh - 1), (cx + s * 15, sh + 1), (cx + s * 13, sh + 16), (cx + s * 17, sh + 19), (cx + s * 1, yv - 1)]), shade(col, -.1))
        if kind == "coat":
            p.stroke("M%s,%s L%s,%s" % (f(cx), f(sh + 44), f(cx), f(hem - 2)), dk, 2)
            for y in (sh + 52, sh + 70, sh + 88): p.circle(cx + 5, y, 2.8, shade(col, -.3), line=False)
        elif kind == "cardigan":
            for y in (sh + 30, sh + 42, b.hip - 4): p.circle(cx - 3, y, 2.4, shade(col, .35), line=dk, width=1.2)
            p.stroke("M%s,%s L%s,%s" % (f(cx - b.hw - 2), f(hem - 4), f(cx + b.hw + 2), f(hem - 4)), dk, 1.4, .6)
    if kind == "hoodie":
        p.path(smooth([(cx - 16, sh + 2), (cx - 12, sh - 6), (cx, sh - 3), (cx + 12, sh - 6), (cx + 16, sh + 2), (cx, sh + 12)]), shade(col, -.12))
        for s in (-1, 1): p.stroke("M%s,%s L%s,%s" % (f(cx + s * 4), f(sh + 8), f(cx + s * 5), f(sh + 26)), "#f1efe9", 2)
        p.path(poly([(cx - 17, b.hip - 14), (cx + 17, b.hip - 14), (cx + 22, b.hip + 2), (cx - 22, b.hip + 2)]), shade(col, -.06))
    if kind == "track":
        for s in (-1, 1): p.stroke("M%s,%s L%s,%s" % (f(cx + s * (b.sw - 1)), f(sh + 10), f(cx + s * (b.hw + 2)), f(hem - 3)), "#f4f4f0", 3)
        p.stroke("M%s,%s L%s,%s" % (f(cx), f(sh + 4), f(cx), f(hem - 2)), dk, 1.8)
        p.path(poly([(cx - 8, sh - 2), (cx + 8, sh - 2), (cx + 7, sh + 5), (cx - 7, sh + 5)]), shade(col, -.1))
    if kind == "whitecoat":
        for y in (sh + 20, sh + 36, sh + 52): p.circle(cx + 9, y, 2.6, "#cfd4d6", line=False)
        p.stroke("M%s,%s L%s,%s" % (f(cx + 4), f(sh + 8), f(cx + 4), f(hem - 2)), shade(col, -.2), 1.6)
    if kind == "dress":
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(cx - b.hw), f(b.hip - 12), f(cx), f(b.hip - 8), f(cx + b.hw), f(b.hip - 12)), dk, 1.6, .6)
    c = collar or {"polo": "polo", "shirt": "shirt", "whitecoat": "stand", "tabard": None}.get(kind)
    if c: draw_collar(p, b, c, top[2] if len(top) > 2 else None, col)
    return d


def draw_collar(p, b, kind, col, body):
    cx, sh = b.cx, b.sh
    if kind == "polo":
        cc = col or shade(body, .3)
        for s in (-1, 1): p.path(poly([(cx + s * 1, sh + 4), (cx + s * 9, sh - 3), (cx + s * 13, sh + 1), (cx + s * 7, sh + 10)]), cc)
        p.stroke("M%s,%s L%s,%s" % (f(cx), f(sh + 6), f(cx), f(sh + 18)), shade(body, -.4), 1.6)
    elif kind == "shirt":
        cc = col or "#f3f1ec"
        for s in (-1, 1): p.path(poly([(cx, sh + 6), (cx + s * 9, sh - 3), (cx + s * 12, sh + 2), (cx + s * 7, sh + 11)]), cc, line=ol(cc))
    elif kind == "stand":
        p.path(rect_d(cx - 10, sh - 4, 20, 8, 3), col or shade(body, -.05))


# ---- head ----------------------------------------------------------------------------------------------------------------
def draw_head(p, b, skin, hair, face):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    style, hcol = hair
    if style == "hijab":
        hijab(p, b, hcol, skin, face)
        return
    for s in (-1, 1): p.oval(cx + s * (rx - 0.5), cy + 3, 4.2, 5.6, skin)
    fd = oval_d(cx, cy, rx, ry)
    p.path(fd, skin)
    if style in HAIR_FRONT: HAIR_FRONT[style](p, b, hcol)
    features(p, b, skin, hcol, face)


def features(p, b, skin, hcol, face, dy=0):
    cx, cy = b.cx, b.cy + dy
    ex = 6.8 if b.kind != "child" else 6.4
    ey = cy + 2 + (1 if b.kind == "child" else 0)
    brow = face.get("brow", shade(hcol, -.1) if hcol not in (HAIR["white"], HAIR["grey"]) else shade(hcol, -.3))
    for s in (-1, 1):
        p.eye(cx + s * ex, ey, 2.7 if b.kind != "child" else 2.9, iris=EYE)
        p.stroke("M%s,%s L%s,%s" % (f(cx + s * (ex - 3.5)), f(ey - 6.5 + face.get("brow_tilt", 0) * s * 0), f(cx + s * (ex + 3.5)), f(ey - 7 - face.get("brow_up", 0))), brow, 2)
        p.circle(cx + s * (ex + 3.5), ey + 6, 3.4, mix(skin, "#ef8a7a", .45), line=False, opacity=.5)
    if face.get("beard"): beard(p, b, face["beard"], hcol)
    mc = shade(skin, MOUTH_K) if skin not in (SKIN[5], SKIN[6]) else shade(skin, -.35)
    my = cy + 11 + (0 if b.kind != "child" else 0)
    w = face.get("smile", 4.5)
    if face.get("open"):
        p.path("M%s,%s Q%s,%s %s,%s Z" % (f(cx - w), f(my - 1), f(cx), f(my + 5), f(cx + w), f(my - 1)), "#8e3b3b", line=mc, width=1.6)
    else:
        if face.get("beard"): p.oval(cx, my + 1.2, w + 1.5, 3.2, skin, line=False)
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(cx - w), f(my), f(cx), f(my + 3.2), f(cx + w), f(my)), mc, 2.2)
    if face.get("moustache"):
        mo = face["moustache"]
        p.path(smooth([(cx - 8, my - 1), (cx, my - 5), (cx + 8, my - 1), (cx, my - 1.5)]), mo, line=shade(mo, -.4), width=1.5)
    if face.get("lines"):   # an older face: two soft lines at the mouth
        for s in (-1, 1): p.stroke(arc_d(cx + s * 7, my - 2, 2.5, 4, 90 - s * 70, 90 - s * 20), shade(skin, -.2), 1.4)
    if face.get("glasses"): glasses(p, b, face["glasses"], ey)


def beard(p, b, col, hcol):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    d = smooth([(cx - rx + .5, cy + 2), (cx - rx + 2, cy + 12), (cx - 8, cy + ry + 2), (cx, cy + ry + 5), (cx + 8, cy + ry + 2),
                (cx + rx - 2, cy + 12), (cx + rx - .5, cy + 2), (cx + rx - 5, cy + 10), (cx + 6, cy + 8), (cx, cy + 8.5), (cx - 6, cy + 8), (cx - rx + 5, cy + 10)], t=.8)
    p.path(d, col, line=shade(col, -.4), width=2)


def glasses(p, b, col, ey):
    cx = b.cx
    for s in (-1, 1): p.path(rect_d(cx + s * 7 - 5.5, ey - 4.5, 11, 9, 3.5), "#dfeef4", line=col, width=1.8, opacity=1)
    p.stroke("M%s,%s Q%s,%s %s,%s" % (f(cx - 1.5), f(ey - 2), f(cx), f(ey - 3.5), f(cx + 1.5), f(ey - 2)), col, 1.8)
    for s in (-1, 1): p.eye(cx + s * 6.8, ey, 2.4, iris=EYE)


# hair: a BACK layer (behind the body: long hair, buns, clouds) and a FRONT layer (the cap of hair over the forehead)
def _cap(b, fringe_y, sides_y, puff=4, fringe=None):
    """the hair cap: round over the skull, down to sides_y at the temples, a fringe edge at fringe_y"""
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    fr = fringe or [(cx + rx - 4, cy + fringe_y + 3), (cx + 5, cy + fringe_y), (cx - 6, cy + fringe_y + 1), (cx - rx + 4, cy + fringe_y + 3)]
    return smooth([(cx - rx - 1.5, cy + sides_y, 0), (cx - rx - 1, cy - 8), (cx - rx * .6, cy - ry - puff * .6), (cx, cy - ry - puff),
                   (cx + rx * .6, cy - ry - puff * .6), (cx + rx + 1, cy - 8), (cx + rx + 1.5, cy + sides_y, 0)] + fr, t=.9)


def _short(b, puff, tufts, part=0):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    out = [(cx - rx + 1.5, cy + 1, 0), (cx - rx - 1.5, cy - 7), (cx - rx * .62, cy - ry - puff * .6), (cx, cy - ry - puff),
           (cx + rx * .62, cy - ry - puff * .6), (cx + rx + 1.5, cy - 7), (cx + rx - 1.5, cy + 1, 0)]
    inner = [(cx + rx - 3.5, cy - 3), (cx + rx - 4.5, cy - 10)] + tufts + [(cx - rx + 4.5, cy - 10), (cx - rx + 3.5, cy - 3)]
    return smooth(out + inner, t=.85)


def hair_crop(p, b, c):
    cx, cy, ry = b.cx, b.cy, b.ry
    tufts = [(cx + 8, cy - 12), (cx + 4, cy - 9, 0), (cx, cy - 13), (cx - 4, cy - 10, 0), (cx - 9, cy - 12)]
    p.path(_short(b, 4, tufts), c)
    p.stroke(arc_d(cx - 4, cy - ry + 2, 7, 3, 200, 320), shade(c, .28), 1.6)


def hair_side(p, b, c):   # side parting, a swept fringe
    cx, cy, rx = b.cx, b.cy, b.rx
    tufts = [(cx + 6, cy - 13), (cx - 4, cy - 9), (cx - 9, cy - 12, 0)]
    p.path(_short(b, 5, tufts), c)
    p.stroke("M%s,%s Q%s,%s %s,%s" % (f(cx - 9), f(cy - 12), f(cx - 6), f(cy - 19), f(cx - 7), f(cy - 24)), shade(c, -.3), 1.5)
    p.stroke(arc_d(cx + 4, cy - b.ry + 2, 7, 3, 200, 320), shade(c, .28), 1.6)


def hair_buzz(p, b, c):
    p.path(_cap(b, -12, -4, 2), c)


def hair_bald(p, b, c):   # hair only at the sides above the ears
    cx, cy, rx = b.cx, b.cy, b.rx
    for s in (-1, 1):
        p.path(smooth([(cx + s * (rx + 2), cy + 4, 0), (cx + s * (rx + 3), cy - 6), (cx + s * (rx - 2), cy - 12), (cx + s * (rx - 3), cy - 3), (cx + s * (rx - 1), cy + 4, 0)]), c)


def hair_bob_back(p, b, c):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    p.path(smooth([(cx - rx - 6, cy + ry - 1, 0), (cx - rx - 6, cy - 6), (cx, cy - ry - 6), (cx + rx + 6, cy - 6), (cx + rx + 6, cy + ry - 1, 0)], t=.9), shade(c, -.15))


def hair_bob(p, b, c):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    d = smooth([(cx - rx - 6, cy + ry - 1, 0), (cx - rx - 6, cy - 6), (cx - rx * .6, cy - ry - 4), (cx, cy - ry - 6), (cx + rx * .6, cy - ry - 4),
                (cx + rx + 6, cy - 6), (cx + rx + 6, cy + ry - 1, 0), (cx + rx - 1, cy + ry - 3, 0), (cx + rx - 1, cy - 4), (cx + 6, cy - 9),
                (cx - 7, cy - 8), (cx - rx + 1, cy - 4), (cx - rx + 1, cy + ry - 3, 0)], t=.8)
    p.path(d, c)
    for s in (-1, 1):   # a few strands and a light sheen, so it reads as hair, not a hood
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(cx + s * (rx + 1)), f(cy - 10), f(cx + s * (rx + 4)), f(cy + 2), f(cx + s * (rx + 2.5)), f(cy + ry - 5)), shade(c, -.28), 1.5)
    p.stroke(arc_d(cx - 4, cy - ry + 1, 8, 3.5, 200, 330), shade(c, .3), 1.8)


def hair_long_back(p, b, c, length=34):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    p.path(smooth([(cx - rx - 8, b.sh + length, 0), (cx - rx - 9, cy + 4), (cx - rx - 2, cy - ry), (cx, cy - ry - 6), (cx + rx + 2, cy - ry),
                   (cx + rx + 9, cy + 4), (cx + rx + 8, b.sh + length, 0), (cx, b.sh + length - 6)], t=.8), shade(c, -.15))


def hair_long(p, b, c):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    for s in (-1, 1):   # the side curtains in front of the shoulders, parted in the middle
        p.path(smooth([(cx + s * 1, cy - ry - 5), (cx + s * (rx * .7), cy - ry - 3), (cx + s * (rx + 5), cy - 6), (cx + s * (rx + 7), cy + 14),
                       (cx + s * (rx + 6), b.sh + 22, 0), (cx + s * (rx - 1), b.sh + 14), (cx + s * (rx - 1), cy + 2), (cx + s * (rx - 5), cy - 10),
                       (cx + s * 2, cy - 13, 0)], t=.8), c)


def hair_bun_back(p, b, c):
    p.circle(b.cx, b.cy - b.ry - 8, 10, shade(c, -.1))


def hair_bun(p, b, c):   # pulled back: no fringe, a smooth hairline
    cx, cy, rx = b.cx, b.cy, b.rx
    p.path(_cap(b, -10, -1, 5, [(cx + rx - 3, cy - 6), (cx, cy - 13), (cx - rx + 3, cy - 6)]), c)
    p.stroke("M%s,%s Q%s,%s %s,%s" % (f(cx - 8), f(cy - 12), f(cx - 4), f(cy - 20), f(cx - 2), f(cy - 24)), shade(c, -.3), 1.4)


def hair_pony_back(p, b, c):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    p.path(smooth([(cx + rx - 4, cy - ry + 2), (cx + rx + 10, cy - ry - 2), (cx + rx + 16, cy + 8), (cx + rx + 12, cy + 28, 0), (cx + rx + 8, cy + 10), (cx + rx, cy - 6)], t=.9), shade(c, -.1))


def hair_afro_back(p, b, c, r=None):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    r = r or rx + 11
    pts = []
    for i in range(16):
        a = math.radians(180 + 360 * i / 16 - 10)
        rr = r + (2.5 if i % 2 else -1)
        pts.append((cx + rr * math.cos(a), cy - 5 + rr * .92 * math.sin(a)))
    p.path(smooth(pts), shade(c, -.08))


def hair_afro(p, b, c):
    cx, cy, rx = b.cx, b.cy, b.rx
    p.path(_cap(b, -8, 0, 8, [(cx + rx - 3, cy - 6), (cx + 6, cy - 10), (cx - 6, cy - 10), (cx - rx + 3, cy - 6)]), c)
    for x, y in ((cx - 12, cy - 22), (cx + 3, cy - 26), (cx + 14, cy - 18), (cx - 4, cy - 15)):
        p.stroke(arc_d(x, y, 3, 2.5, 200, 340), shade(c, .25), 1.5)


def hair_curly_back(p, b, c):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    for i, (x, y, r) in enumerate([(-rx - 3, cy + 2, 8), (rx + 3, cy + 2, 8), (-rx - 1, cy + 14, 7), (rx + 1, cy + 14, 7),
                                   (-rx + 2, cy - 12, 9), (rx - 2, cy - 12, 9)]):
        p.circle(cx + x, y, r, shade(c, -.1))


def hair_curly(p, b, c):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    d = smooth([(cx - rx - 4, cy - 2), (cx - rx - 2, cy - 14), (cx - 10, cy - ry - 6), (cx, cy - ry - 8), (cx + 10, cy - ry - 6), (cx + rx + 2, cy - 14), (cx + rx + 4, cy - 2),
                (cx + rx - 1, cy - 6), (cx + rx - 4, cy - 10), (cx + 8, cy - 9), (cx + 1, cy - 12), (cx - 7, cy - 9), (cx - rx + 3, cy - 10), (cx - rx + 1, cy - 4)], t=.9)
    p.path(d, c)
    for x, y in ((cx - 9, cy - 18), (cx + 4, cy - 22), (cx + 13, cy - 13), (cx - 15, cy - 9)):
        p.stroke(arc_d(x, y, 3, 2.5, 200, 340), shade(c, .25), 1.5)


def hair_puffs_back(p, b, c):
    for s in (-1, 1): p.circle(b.cx + s * (b.rx + 3), b.cy - b.ry + 2, 10, shade(c, -.05))


def hair_puffs(p, b, c):
    cx, cy, rx = b.cx, b.cy, b.rx
    p.path(_cap(b, -10, -1, 4, [(cx + rx - 3, cy - 6), (cx, cy - 12), (cx - rx + 3, cy - 6)]), c)
    p.stroke("M%s,%s L%s,%s" % (f(cx), f(cy - 12), f(cx), f(cy - b.ry - 4)), shade(c, .25), 1.4)


def hair_braids_back(p, b, c):
    hair_long_back(p, b, c, 20)


def hair_braids(p, b, c):   # two braids over the shoulders
    cx, cy, rx = b.cx, b.cy, b.rx
    p.path(_cap(b, -10, 2, 5, [(cx + rx - 3, cy - 5), (cx, cy - 12, 0), (cx - rx + 3, cy - 5)]), c)
    for s in (-1, 1):
        x0 = cx + s * (rx + 3)
        for i in range(5):
            p.oval(x0 + s * i * .6, cy + 10 + i * 9, 4.8, 5.8, c if i % 2 == 0 else shade(c, .12))
        p.circle(x0 + s * 3, cy + 10 + 5 * 9 - 2, 2.6, "#e2b13c", line=False)


def hair_locs_back(p, b, c):
    cx, cy, rx = b.cx, b.cy, b.rx
    for i, dx in enumerate((-rx - 4, -rx + 1, rx - 1, rx + 4)):
        p.tube(smooth([(cx + dx * .7, cy - 4), (cx + dx, cy + 18), (cx + dx * 1.05, b.sh + 16)], closed=False), shade(c, -.1 if i % 2 else 0), 6)


def hair_locs(p, b, c):
    cx, cy, rx = b.cx, b.cy, b.rx
    p.path(_cap(b, -9, 3, 6, [(cx + rx - 2, cy - 4), (cx + 4, cy - 10), (cx - 6, cy - 9), (cx - rx + 2, cy - 4)]), c)
    for dx in (-7, 4): p.stroke("M%s,%s Q%s,%s %s,%s" % (f(cx + dx), f(cy - 12), f(cx + dx * 1.3), f(cy - 18), f(cx + dx * 1.1), f(cy - 22)), shade(c, .28), 1.6)


def hair_twists(p, b, c):   # short twists: a bumpy top
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    pts = [(cx - rx - 1.5, cy + 1, 0)]
    for i in range(9):
        a = math.radians(190 + 160 * i / 8)
        r = rx + (5 if i % 2 else 2)
        pts.append((cx + r * math.cos(a), cy - 4 + (ry + (4 if i % 2 else 1)) * math.sin(a)))
    pts += [(cx + rx + 1.5, cy + 1, 0), (cx + rx - 3, cy - 6), (cx, cy - 11), (cx - rx + 3, cy - 6)]
    p.path(smooth(pts, t=.9), c)


HAIR_BACK = {"bob": hair_bob_back, "long": hair_long_back, "bun": hair_bun_back, "pony": hair_pony_back, "afro": hair_afro_back,
             "curly": hair_curly_back, "puffs": hair_puffs_back, "braids": hair_braids_back, "locs": hair_locs_back}
HAIR_FRONT = {"crop": hair_crop, "side": hair_side, "buzz": hair_buzz, "bald": hair_bald, "bob": hair_bob, "long": hair_long,
              "bun": hair_bun, "pony": hair_bun, "afro": hair_afro, "curly": hair_curly, "puffs": hair_puffs, "braids": hair_braids,
              "locs": hair_locs, "twists": hair_twists}


def hijab(p, b, c, skin, face):
    """a headscarf: round over the head, framing the face, falling over the neck onto the shoulders"""
    cx, cy, rx, ry, sh = b.cx, b.cy, b.rx, b.ry, b.sh
    d = smooth([(cx, cy - ry - 7), (cx + rx + 7, cy - ry + 4), (cx + rx + 9, cy + 8), (cx + rx + 12, sh + 6), (cx + b.sw - 2, sh + 22, 0),
                (cx, sh + 30), (cx - b.sw + 2, sh + 22, 0), (cx - rx - 12, sh + 6), (cx - rx - 9, cy + 8), (cx - rx - 7, cy - ry + 4)], t=.85)
    p.path(d, c)
    side_shade(p, d, cx + 10, shade(c, -.14))
    p.stroke("M%s,%s Q%s,%s %s,%s" % (f(cx + rx + 4), f(sh - 2), f(cx + 4), f(sh + 16), f(cx - b.sw + 6), f(sh + 20)), shade(c, -.3), 1.6)
    p.path(oval_d(cx, cy + 1, rx - 1.5, ry - 1), skin)
    p.stroke(arc_d(cx, cy + 1, rx - 1.5, ry - 1, 195, 345), shade(c, .25), 3)    # the scarf's front edge
    features(p, b, skin, HAIR["dark"], face)


# ---- clothes over the torso ------------------------------------------------------------------------------------------
@views
def apron(p, b, col, top_y=None, bottom=None, bib=True, stripes=None, ties=True, pocket=True):
    cx, sh, hip = b.cx, b.sh, b.hip
    top_y = top_y or sh + 18
    bottom = bottom or hip + 60
    w0, w1 = 15, b.hw + 7
    pts = ([(cx - w0, top_y), (cx + w0, top_y), (cx + w0 + 1, hip - 18)] if bib else [(cx - b.hw - 1, hip - 12), (cx + b.hw + 1, hip - 12)]) + \
          [(cx + w1, hip - 14 if bib else hip - 12), (cx + w1 + 2, bottom), (cx - w1 - 2, bottom), (cx - w1, hip - 14 if bib else hip - 12)] + \
          ([(cx - w0 - 1, hip - 18)] if bib else [])
    d = poly(pts)
    if bib:
        for s in (-1, 1): p.stroke("M%s,%s L%s,%s" % (f(cx + s * (w0 - 2)), f(top_y), f(cx + s * 9), f(sh - 1)), shade(col, -.25), 3)
    p.path(d, col)
    if stripes:
        with p.clip(d):
            for x in range(int(cx - w1 - 4), int(cx + w1 + 6), 10): p.path(rect_d(x, top_y - 2, 4.5, bottom - top_y + 4), stripes, line=False)
        p.path(d, "none")
    side_shade(p, d, cx + 10, shade(col, -.12), .8)
    if ties: p.stroke("M%s,%s L%s,%s" % (f(cx - w1), f(hip - 13), f(cx + w1), f(hip - 13)), shade(col, -.3), 2.4)
    if pocket and bib: p.path(rect_d(cx - 10, hip - 4, 20, 14, (1, 1, 4, 4)), shade(col, -.06))
    return d


@views
def tabard(p, b, col, trim):
    """the shop's tabard: a sleeveless overgarment, trimmed in mint"""
    cx, sh, hip = b.cx, b.sh, b.hip
    d = smooth([(cx - 13, sh - 1, 0), (cx - b.sw + 4, sh + 2, 0), (cx - b.sw + 2, sh + 26), (cx - b.hw - 2, hip + 8, 0), (cx + b.hw + 2, hip + 8, 0),
                (cx + b.sw - 2, sh + 26), (cx + b.sw - 4, sh + 2, 0), (cx + 13, sh - 1, 0), (cx, sh + 14, 0)], t=.5)
    p.path(d, col)
    side_shade(p, d, cx + b.sw * .42, shade(col, -.16))
    p.stroke("M%s,%s L%s,%s L%s,%s" % (f(cx - 12), f(sh), f(cx), f(sh + 13), f(cx + 12), f(sh)), trim, 3)
    p.stroke("M%s,%s L%s,%s" % (f(cx - b.hw), f(hip + 4), f(cx + b.hw), f(hip + 4)), trim, 3)
    return d


@views
def hivis(p, b, col, band="#d9dcdc"):
    cx, sh, hip = b.cx, b.sh, b.hip
    for s in (-1, 1):
        d = poly([(cx + s * 7, sh - 1), (cx + s * (b.sw - 6), sh + 1), (cx + s * (b.sw - 4), sh + 28), (cx + s * (b.hw + 2), hip + 4), (cx + s * 4, hip + 4), (cx + s * 4, sh + 16)])
        p.path(d, col)
        with p.clip(d):
            for y in (sh + 32, hip - 10): p.path(rect_d(cx - 60, y, 120, 6), band, line=False)
        p.path(d, "none", line=outline(col))
        if s > 0: side_shade(p, d, cx + b.sw * .5, shade(col, -.12), .8)


@views
def badge(p, b, x=None, y=None):
    x = b.cx + 14 if x is None else x
    y = b.sh + 16 if y is None else y
    p.path(rect_d(x - 6, y - 3.5, 12, 7, 1.5), "#ffffff", line="#3a4a48", width=1.6)


@views
def tie(p, b, col):
    cx, sh = b.cx, b.sh
    p.path(poly([(cx - 3.5, sh + 4), (cx + 3.5, sh + 4), (cx + 2.5, sh + 9), (cx + 6, sh + 40), (cx, sh + 47), (cx - 6, sh + 40), (cx - 2.5, sh + 9)]), col)


@views
def scarf(p, b, col, stripe=None):
    cx, sh = b.cx, b.sh
    p.path(smooth([(cx - 15, sh - 6), (cx, sh - 2), (cx + 15, sh - 6), (cx + 17, sh + 3), (cx, sh + 9), (cx - 17, sh + 3)]), col)
    d = poly([(cx + 4, sh + 4), (cx + 14, sh + 4), (cx + 16, sh + 44), (cx + 4, sh + 46)])
    p.path(d, shade(col, -.08))
    if stripe:
        with p.clip(d):
            for y in (sh + 14, sh + 24): p.path(rect_d(cx, y, 20, 4), stripe, line=False)
        p.path(d, "none")
    for i in range(4): p.stroke("M%s,%s L%s,%s" % (f(cx + 5.5 + i * 3.3), f(sh + 45 - i * .5), f(cx + 5.5 + i * 3.3), f(sh + 50)), shade(col, -.2), 1.8)


@views
def backpack_back(p, b, col):
    cx, sh = b.cx, b.sh
    d = rect_d(cx - b.sw - 4, sh + 2, 2 * b.sw + 8, 64, 12)
    p.path(d, col)
    p.path(rect_d(cx - b.sw - 4, sh + 2, 2 * b.sw + 8, 14, (12, 12, 0, 0)), shade(col, -.15), line=outline(col))


@views
def backpack_straps(p, b, col):
    cx, sh = b.cx, b.sh
    for s in (-1, 1):
        p.path(poly([(cx + s * (b.sw - 16), sh - 1), (cx + s * (b.sw - 7), sh + 1), (cx + s * (b.sw - 10), sh + 52), (cx + s * (b.sw - 17), sh + 52)]), col)
        p.path(rect_d(cx + s * (b.sw - 13.5) - 4, sh + 30, 8, 6, 1.5), "#c7c9c6", line=outline("#7c7f7c"), width=1.5)


@views
def tool_belt(p, b, col="#7a5230"):
    cx, hip = b.cx, b.hip
    p.path(rect_d(cx - b.hw - 3, hip - 8, 2 * b.hw + 6, 8, 2), col)
    p.path(rect_d(cx - 4, hip - 9, 8, 10, 1.5), "#c9b26a", line=outline("#8c7a3c"), width=1.6)
    for s, w in ((-1, 16), (1, 15)):
        x = cx + s * (b.hw - 3)
        p.path(rect_d(x - w / 2, hip - 2, w, 20, (1, 1, 5, 5)), shade(col, .12))
        p.stroke("M%s,%s L%s,%s" % (f(x - w / 2 + 2), f(hip + 4), f(x + w / 2 - 2), f(hip + 4)), shade(col, -.3), 1.6)
    p.limb((cx - b.hw + 2, hip - 6), (cx - b.hw - 2, hip - 18), 4, 4, "#e0bf3a")   # a screwdriver in the pouch
    p.limb((cx + b.hw - 6, hip - 4), (cx + b.hw - 6, hip - 14), 6, 6, "#9aa0a4")   # a tape measure


# ---- headwear ------------------------------------------------------------------------------------------------------------
@views
def cap(p, b, col, brim=None, peak="front"):
    """a baseball cap, front view: the crown over the hair line, the peak a flat oval in front"""
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    crown = smooth([(cx - rx - 2, cy - 6, 0), (cx - rx, cy - 16), (cx, cy - ry - 7), (cx + rx, cy - 16), (cx + rx + 2, cy - 6, 0)], t=.9)
    p.path(crown, col)
    p.path(smooth([(cx - rx - 3, cy - 10, 0), (cx, cy - 13), (cx + rx + 3, cy - 10, 0), (cx + rx - 1, cy - 5), (cx, cy - 1), (cx - rx + 1, cy - 5)], t=.8), brim or shade(col, -.3))
    p.circle(cx, cy - ry - 6, 2, shade(col, -.2), line=False)


@views
def flat_cap(p, b, col):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    p.path(smooth([(cx - rx - 3, cy - 7, 0), (cx - rx - 1, cy - 17), (cx - 4, cy - ry - 5), (cx + rx + 3, cy - ry - 2), (cx + rx + 5, cy - 10), (cx + rx + 3, cy - 7, 0)], t=.9), col)
    p.path(smooth([(cx - rx - 2, cy - 8), (cx, cy - 12), (cx + rx + 3, cy - 8), (cx + rx - 1, cy - 4), (cx, cy - 4), (cx - rx + 1, cy - 4)]), shade(col, -.12))
    with p.clip(smooth([(cx - rx - 3, cy - 7, 0), (cx - rx - 1, cy - 17), (cx - 4, cy - ry - 5), (cx + rx + 3, cy - ry - 2), (cx + rx + 5, cy - 10), (cx + rx + 3, cy - 7, 0)], t=.9)):
        for x in range(int(cx - rx - 6), int(cx + rx + 8), 6): p.stroke("M%s,%s L%s,%s" % (f(x), f(cy - ry - 8), f(x - 6), f(cy - 4)), shade(col, .18), 1.3)


@views
def toque(p, b, col="#fbfbf8"):
    """a baker's / chef's tall pleated hat"""
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    top = smooth([(cx - rx + 1, cy - 12, 0), (cx - rx - 5, cy - ry - 16), (cx - 10, cy - ry - 26), (cx, cy - ry - 22), (cx + 10, cy - ry - 27), (cx + rx + 5, cy - ry - 16), (cx + rx - 1, cy - 12, 0)])
    p.path(top, col, line="#a7aeb0")
    for dx in (-7, 0, 7): p.stroke("M%s,%s L%s,%s" % (f(cx + dx), f(cy - 14), f(cx + dx * 1.3), f(cy - ry - 16)), "#c9cfd0", 1.5)
    p.path(rect_d(cx - rx - 1, cy - 19, 2 * rx + 2, 10, 2), col, line="#a7aeb0")


@views
def hard_hat(p, b, col):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    dome = smooth([(cx - rx - 2, cy - 9, 0), (cx - rx - 1, cy - 20), (cx, cy - ry - 10), (cx + rx + 1, cy - 20), (cx + rx + 2, cy - 9, 0)], t=.9)
    p.path(dome, col)
    side_shade(p, dome, cx + 7, shade(col, -.14))
    p.path(dome, "none", line=outline(col))
    p.path(rect_d(cx - 3.5, cy - ry - 9, 7, 13, 3), shade(col, .2), line=outline(col), width=1.8)
    p.path(rect_d(cx - rx - 7, cy - 12, 2 * rx + 14, 6, 3), shade(col, -.08))


@views
def peaked_cap(p, b, col, band=None, star=False):
    """a uniform cap: a flat round top wider than the head, a band, a black peak"""
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    p.path(smooth([(cx - rx - 1, cy - 12, 0), (cx - rx - 7, cy - ry - 8), (cx, cy - ry - 12), (cx + rx + 7, cy - ry - 8), (cx + rx + 1, cy - 12, 0)], t=.9), col)
    p.path(rect_d(cx - rx - 1, cy - 19, 2 * rx + 2, 8, 1), band or shade(col, -.3))
    p.path(smooth([(cx - rx, cy - 12), (cx, cy - 14), (cx + rx, cy - 12), (cx + rx - 3, cy - 6), (cx, cy - 5), (cx - rx + 3, cy - 6)]), "#1d1f24")
    if star: p.path(regular_star(cx, cy - ry - 4, 4.2), "#d8c26a", line="#8a7a30", width=1.2)


def regular_star(cx, cy, r):
    pts = []
    for i in range(10):
        a = math.radians(-90 + 36 * i); rr = r if i % 2 == 0 else r * .45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return poly(pts)


@views
def paper_cap(p, b, col="#fbfbf8", band=None):
    """a butcher's / deli paper cap: a low boat shape"""
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    p.path(poly([(cx - rx - 2, cy - 10), (cx - rx + 2, cy - ry - 8), (cx + rx - 2, cy - ry - 8), (cx + rx + 2, cy - 10)]), col, line="#9aa3a6")
    if band: p.path(rect_d(cx - rx - 1.5, cy - 15, 2 * rx + 3, 5, 1), band, line=outline(band), width=1.5)


@views
def headset(p, b, col="#d3dadd"):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    p.tube(arc_d(cx, cy - 2, rx + 3, ry + 5, 180, 360), col, 3.5, width=1.8)
    p.path(rect_d(cx - rx - 6, cy - 4, 9, 13, 4), col)
    p.tube("M%s,%s Q%s,%s %s,%s" % (f(cx - rx + 1), f(cy + 6), f(cx - rx + 4), f(cy + 14), f(cx - 5), f(cy + 12)), col, 2.6, width=1.5)
    p.circle(cx - 5, cy + 12, 3, MINT)


@views
def headphones(p, b, col="#e2483a", band="#2c3236"):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    p.tube(arc_d(cx, cy - 2, rx + 4, ry + 7, 180, 360), band, 4)
    for s in (-1, 1): p.path(rect_d(cx + s * (rx + 3) - 5.5, cy - 7, 11, 17, 5), col)


# ---- held things ---------------------------------------------------------------------------------------------------------
def basket(p, hx, hy, col="#d8473a"):
    """a shop basket hanging from the hand by its handle (the shop's own red plastic one)"""
    bw, top = 46, hy + 14
    p.stroke(arc_d(hx, top, 18, 14, 180, 360), shade(col, -.25), 4)
    d = poly([(hx - bw / 2, top), (hx + bw / 2, top), (hx + bw / 2 - 5, top + 30), (hx - bw / 2 + 5, top + 30)])
    p.path(d, col)
    with p.clip(d):
        for i in range(4):
            for j in range(2): p.path(rect_d(hx - 19 + i * 10, top + 7 + j * 11, 6, 6, 1.5), shade(col, -.28), line=False)
    p.path(rect_d(hx - bw / 2 - 2, top - 3, bw + 4, 6, 2), shade(col, .1))
    # a leek and a carton peeking out
    return d


def tote(p, hx, hy, col, w=40, h=42, goods=True):
    top = hy + 14
    if goods:   # a baguette and leek top sticking out
        p.limb((hx - 8, top + 10), (hx - 15, top - 22), 9, 8, "#d8a356")
        p.leaf((hx + 7, top + 6), (hx + 16, top - 22), 9, "#5e9a3e")
    for s in (-1, 1): p.stroke("M%s,%s Q%s,%s %s,%s" % (f(hx + s * 11), f(top + 2), f(hx + s * 9), f(hy - 8), f(hx), f(hy - 4)), shade(col, -.35), 3.2)
    d = rect_d(hx - w / 2, top, w, h, (2, 2, 5, 5))
    p.path(d, col)
    side_shade(p, d, hx + w * .2, shade(col, -.12))
    p.path(d, "none")
    return d


def paper_list(p, hx, hy):
    d = poly([(hx - 10, hy - 30), (hx + 12, hy - 32), (hx + 13, hy + 2), (hx - 9, hy + 4)])
    p.path(d, "#fbfaf4", line="#8d8a80")
    for i in range(4): p.stroke("M%s,%s L%s,%s" % (f(hx - 6), f(hy - 24 + i * 6.5), f(hx + 8 - (i % 2) * 5), f(hy - 25 + i * 6.5)), "#7ea4c8", 1.8)


def phone(p, hx, hy, col="#26292e"):
    p.path(rect_d(hx - 6, hy - 18, 12, 21, 2.5), col)
    p.path(rect_d(hx - 4, hy - 16, 8, 14, 1), "#7fc3df", line=False)


def briefcase(p, hx, hy, col="#6b4126"):
    top = hy + 8
    p.stroke("M%s,%s Q%s,%s %s,%s" % (f(hx - 8), f(top + 1), f(hx), f(hy - 8), f(hx + 8), f(top + 1)), shade(col, -.35), 4)
    d = rect_d(hx - 24, top, 48, 34, 4)
    p.path(d, col)
    side_shade(p, d, hx + 8, shade(col, -.15))
    p.path(d, "none")
    p.stroke("M%s,%s L%s,%s" % (f(hx - 23), f(top + 12), f(hx + 23), f(top + 12)), shade(col, -.35), 1.8)
    for s in (-1, 1): p.path(rect_d(hx + s * 13 - 3, top + 9, 6, 6, 1), "#d8c26a", line="#8a7a30", width=1.3)


def cane(p, hx, hy, col="#6e4a2e"):
    p.tube("M%s,%s L%s,%s" % (f(hx + 2), f(hy - 2), f(hx + 6), f(236)), col, 5)
    p.tube(smooth([(hx - 9, hy + 3), (hx - 6, hy - 6), (hx + 1, hy - 7), (hx + 3, hy - 1)], closed=False), col, 6)
    p.path(rect_d(hx + 2.5, 231, 7, 6, 2), "#3a3330")


def balloon(p, hx, hy, bx, by, col="#f2b632"):
    p.stroke("M%s,%s Q%s,%s %s,%s" % (f(hx), f(hy), f(bx + 12), f((hy + by) / 2), f(bx), f(by + 30)), "#7b746c", 1.6)
    d = smooth([(bx, by - 28), (bx + 22, by - 10), (bx + 16, by + 18), (bx, by + 27), (bx - 16, by + 18), (bx - 22, by - 10)])
    p.path(d, col)
    side_shade(p, d, bx + 6, shade(col, -.12))
    p.path(d, "none")
    p.poly([(bx - 4, by + 32), (bx + 4, by + 32), (bx, by + 26)], shade(col, -.15), width=2)
    p.oval(bx - 9, by - 10, 4, 7, "#ffffff", rot=25, line=False, opacity=.6)


def carton(p, cx, cy, w=64, h=46, col="#c99a5e", flaps=True, label=True):
    """a cardboard carton of stock, held in both hands"""
    d = rect_d(cx - w / 2, cy - h / 2, w, h, 2)
    if flaps:
        p.poly([(cx - w / 2, cy - h / 2), (cx - w / 2 - 8, cy - h / 2 - 9), (cx - 6, cy - h / 2 - 9), (cx - 2, cy - h / 2)], shade(col, .12))
        p.poly([(cx + w / 2, cy - h / 2), (cx + w / 2 + 8, cy - h / 2 - 9), (cx + 6, cy - h / 2 - 9), (cx + 2, cy - h / 2)], shade(col, -.06))
    p.path(d, col)
    side_shade(p, d, cx + w * .22, shade(col, -.12))
    p.path(d, "none")
    if not label: return d
    # its printed contents: a big apple picture
    p.circle(cx - 8, cy + 2, 10, "#cf3b30", width=2.2)
    p.leaf((cx - 7, cy - 8), (cx + 3, cy - 14), 6, "#5d9a3a", width=2)
    p.path(rect_d(cx + 6, cy - 4, 18, 4, 1), shade(col, -.3), line=False)
    p.path(rect_d(cx + 6, cy + 4, 12, 4, 1), shade(col, -.3), line=False)
    return d


def parcel(p, cx, cy, w=50, h=36, col="#d4b17e", tape="#a9845a"):
    d = rect_d(cx - w / 2, cy - h / 2, w, h, 2)
    p.path(d, col)
    side_shade(p, d, cx + w * .2, shade(col, -.12))
    p.path(d, "none")
    p.path(rect_d(cx - w / 2, cy - 3.5, w, 7), tape, line=False)
    p.path(rect_d(cx - w / 2, cy - h / 2, w, h, 2), "none")
    p.path(rect_d(cx + 2, cy - h / 2 + 4, 18, 11, 1), "#fbfaf4", line="#8d8a80", width=1.5)
    for i in range(3): p.stroke("M%s,%s L%s,%s" % (f(cx + 5 + i * 3.5), f(cy - h / 2 + 7), f(cx + 5 + i * 3.5), f(cy - h / 2 + 12)), "#2a2a2a", 1.4)


def mop(p, x0, y0, x1, y1, pole="#5f9fc2"):
    """a mop: the pole from (x0, y0) (top) to the head on the floor at (x1, y1)"""
    p.tube("M%s,%s L%s,%s" % (f(x0), f(y0), f(x1), f(y1 - 12)), pole, 5)
    p.path(rect_d(x1 - 10, y1 - 16, 20, 7, 2), "#8a8f94")
    for i in range(7):
        dx = -16 + i * 5.3
        p.tube("M%s,%s Q%s,%s %s,%s" % (f(x1 + dx * .4), f(y1 - 10), f(x1 + dx * .9), f(y1 - 4), f(x1 + dx), f(y1 + 1)), "#ecebe2", 4, line="#9b998e", width=1.4)


def hammer(p, hx, hy, ang=-80, L=58):
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    tip = (hx + ux * (L - 8), hy + uy * (L - 8))
    p.limb((hx - ux * 10, hy - uy * 10), tip, 7, 7, "#a9743d")
    nx, ny = -uy, ux
    hd = poly([(tip[0] + nx * 15 - ux * 1, tip[1] + ny * 15 - uy * 1), (tip[0] + nx * 15 + ux * 11, tip[1] + ny * 15 + uy * 11),
               (tip[0] - nx * 9 + ux * 11, tip[1] - ny * 9 + uy * 11), (tip[0] - nx * 20 + ux * 6, tip[1] - ny * 20 + uy * 6),
               (tip[0] - nx * 9 - ux * 1, tip[1] - ny * 9 - uy * 1)])
    p.path(hd, "#7d868c")


def cable_coil(p, hx, hy, col="#f08a24"):
    """a coil of cable hanging from the hand: five loops fanned a little, the end with its plug hanging below"""
    cx, cy = hx + 2, hy + 21
    p.tube(smooth([(cx + 10, cy + 18), (cx + 16, cy + 30), (cx + 13, cy + 40)], closed=False), col, 4)
    p.path(rect_d(cx + 9, cy + 39, 9, 10, 1.5), "#3a3e42")
    for i in range(5):
        d = oval_d(cx - 6 + i * 3, cy + i * .6, 15, 20)
        p.path(d, "none", line=outline(col), width=7.5)
        p.path(d, "none", line=col if i % 2 else shade(col, .14), width=4.2)


def fish(p, cx, cy, L=74, col="#8fa7b4"):
    """a whole fish held level, head to the right"""
    x0, x1 = cx - L / 2, cx + L / 2
    tail = poly([(x0 + 4, cy), (x0 - 10, cy - 12), (x0 - 7, cy), (x0 - 10, cy + 12)])
    p.path(tail, shade(col, -.15))
    d = smooth([(x0 + 2, cy), (x0 + 20, cy - 11), (cx + 14, cy - 13), (x1, cy - 2, 0), (x1 - 2, cy + 3), (cx + 10, cy + 12), (x0 + 20, cy + 9)])
    p.path(d, col)
    with p.clip(d):
        p.path(rect_d(x0, cy + 2, L, 14), shade(col, .3), line=False)
    p.path(d, "none")
    p.stroke(arc_d(x1 - 14, cy, 6, 10, -60, 60), shade(col, -.35), 1.6)
    p.eye(x1 - 8, cy - 4, 2.4)
    p.poly([(cx - 4, cy - 12), (cx + 8, cy - 19), (cx + 12, cy - 12)], shade(col, -.15), width=2)


def clipboard(p, cx, cy, w=36, h=46, ang=0):
    with p.group("rotate(%s %s %s)" % (f(ang), f(cx), f(cy))):
        p.path(rect_d(cx - w / 2, cy - h / 2, w, h, 3), "#a8763f")
        p.path(rect_d(cx - w / 2 + 4, cy - h / 2 + 7, w - 8, h - 11, 1), "#fbfaf4", line=False)
        for i in range(4): p.stroke("M%s,%s L%s,%s" % (f(cx - w / 2 + 8), f(cy - h / 2 + 16 + i * 7), f(cx + w / 2 - 8 - (i % 2) * 6), f(cy - h / 2 + 16 + i * 7)), "#9aa3ab", 1.8)
        p.path(rect_d(cx - 8, cy - h / 2 - 3, 16, 8, 2), "#9aa0a4")


def radio(p, hx, hy):
    p.limb((hx - 4, hy - 14), (hx - 4, hy - 34), 3.5, 3.5, "#2a2d31")
    p.path(rect_d(hx - 7, hy - 20, 14, 26, 3), "#2a2d31")
    p.path(rect_d(hx - 4, hy - 16, 8, 7, 1), "#7fd17f", line=False)
    p.circle(hx, hy - 2, 2.5, "#55595f", line=False)


def newspaper(p, cx, cy, w=44, h=34):
    d = poly([(cx - w / 2, cy - h / 2 + 2), (cx + w / 2, cy - h / 2), (cx + w / 2 + 1, cy + h / 2), (cx - w / 2 + 1, cy + h / 2 + 2)])
    p.path(d, "#efece2", line="#8d8a80")
    p.path(rect_d(cx - w / 2 + 4, cy - h / 2 + 4, w - 8, 5), "#5d5a55", line=False)
    p.path(rect_d(cx - w / 2 + 4, cy - h / 2 + 12, 16, 14), "#9db0bf", line=False)
    for i in range(4): p.stroke("M%s,%s L%s,%s" % (f(cx), f(cy - h / 2 + 13 + i * 4.5), f(cx + w / 2 - 5), f(cy - h / 2 + 13 + i * 4.5)), "#a3a097", 1.6)
    p.stroke("M%s,%s L%s,%s" % (f(cx - 2), f(cy - h / 2 + 1), f(cx - 1), f(cy + h / 2 + 1)), "#c2bfb5", 1.4)


def folder(p, cx, cy, col="#3f74c8", w=34, h=44, ang=0):
    with p.group("rotate(%s %s %s)" % (f(ang), f(cx), f(cy))):
        p.path(rect_d(cx - w / 2 + 3, cy - h / 2 - 3, w, h, 2), "#fbfaf4", line="#8d8a80")
        d = rect_d(cx - w / 2, cy - h / 2, w, h, 2)
        p.path(d, col)
        p.path(rect_d(cx - w / 2 + 6, cy - 6, w - 12, 10, 1.5), "#fbfaf4", line=False)
        p.path(rect_d(cx - w / 2 - 1, cy - h / 2, 6, h, 2), shade(col, -.2))


def cup(p, hx, hy, col="#f6f3ec", sleeve="#9a6a43"):
    d = poly([(hx - 9, hy - 22), (hx + 9, hy - 22), (hx + 7, hy + 4), (hx - 7, hy + 4)])
    p.path(d, col, line="#8d8a80")
    p.path(poly([(hx - 8.4, hy - 14), (hx + 8.4, hy - 14), (hx + 7.7, hy - 4), (hx - 7.7, hy - 4)]), sleeve, width=2)
    p.path(rect_d(hx - 11, hy - 27, 22, 6, 2.5), "#5a4a40")


def bouquet(p, hx, hy, colors=("#e64d6a", "#f2b632", "#f58ab0", "#e86b3a", "#ffffff")):
    """flowers in a paper cone, held by the cone's tip, the blooms up and to the side"""
    for i, (dx, dy) in enumerate([(-12, -12), (2, -18), (14, -10), (-4, -4), (9, 2)]):
        p.leaf((hx, hy - 10), (hx + dx * 1.7, hy - 30 + dy), 9, "#4f8a3a")
    for i, (dx, dy) in enumerate([(-16, -44), (0, -54), (16, -46), (-6, -34), (9, -32)]):
        c = colors[i % len(colors)]
        x, y = hx + dx, hy + dy
        pts = [(x + (8.5 if k % 2 == 0 else 6) * math.cos(math.radians(36 * k + i * 20)),
                y + (8.5 if k % 2 == 0 else 6) * math.sin(math.radians(36 * k + i * 20))) for k in range(10)]
        p.path(smooth(pts), c, width=1.6)
        p.circle(x, y, 3, "#f5d04a", width=1.4)
    d = poly([(hx - 22, hy - 30), (hx + 22, hy - 30), (hx + 3, hy + 12), (hx - 3, hy + 12)])
    p.path(d, "#e9dcc0")
    side_shade(p, d, hx + 4, shade("#e9dcc0", -.12))
    p.path(d, "none")
    p.stroke("M%s,%s L%s,%s" % (f(hx - 10), f(hy - 30), f(hx), f(hy + 8)), "#c9b993", 1.5)


def bouquet_arm(p, tip, mouth, heads=("#e64d6a", "#f2b632", "#f58ab0", "#e86b3a", "#ffffff", "#9b6fd0"), paper="#c8a06a"):
    """a big bunch of flowers lying in the crook of an arm: a kraft cone from its tip (down, out) to its mouth, stems
    and leaves spraying out of the mouth, 6 flower heads beyond it"""
    (tx, ty), (mx, my) = tip, mouth
    L = math.hypot(mx - tx, my - ty); ux, uy = (mx - tx) / L, (my - ty) / L; nx, ny = -uy, ux
    W = 21
    fan = [(-1.0, 30), (-.55, 40), (-.1, 46), (.35, 42), (.8, 34), (.15, 26)]
    tips = [(mx + ux * d + nx * k * 30, my + uy * d + ny * k * 30) for k, d in fan]
    for i, (x, y) in enumerate(tips[:5]):   # leaves
        k = fan[i][0]
        p.leaf((mx + nx * k * 12, my + ny * k * 12), (x + nx * (8 if i % 2 else -8), y + ny * (8 if i % 2 else -8)), 10, "#4f8a3a" if i % 2 else "#5f9e44", width=2.2)
    for x, y in tips: p.stroke("M%s,%s L%s,%s" % (f(mx - ux * 6), f(my - uy * 6), f(x), f(y)), "#3f7a30", 2.6)
    for i, (x, y) in enumerate(tips):
        r = 11 if i != 5 else 9.5
        pts = [(x + (r if k % 2 == 0 else r * .72) * math.cos(math.radians(36 * k + i * 17)),
                y + (r if k % 2 == 0 else r * .72) * math.sin(math.radians(36 * k + i * 17))) for k in range(10)]
        p.path(smooth(pts), heads[i % len(heads)], width=2)
        p.circle(x, y, 3.6, "#f5d04a" if heads[i % len(heads)] != "#f2b632" else "#c0642c", width=1.4)
    d = smooth([(tx, ty, 0), (mx + nx * W, my + ny * W, 0), (mx + ux * 5, my + uy * 5), (mx - nx * W, my - ny * W, 0)])
    p.path(d, paper)
    with p.clip(d):
        p.path(poly([(tx, ty), (mx + ux * 4, my + uy * 4), (mx - nx * W, my - ny * W)]), shade(paper, -.14), line=False)
    p.path(d, "none", line=outline(paper))
    p.stroke("M%s,%s L%s,%s" % (f(tx + ux * L * .62 + nx * 9), f(ty + uy * L * .62 + ny * 9), f(tx + ux * L * .62 - nx * 9), f(ty + uy * L * .62 - ny * 9)), "#7a9a3a", 3.5)


def leaflet(p, cx, cy, ang=-8):
    with p.group("rotate(%s %s %s)" % (f(ang), f(cx), f(cy))):
        p.path(rect_d(cx - 13, cy - 17, 26, 34, 1.5), "#fbfaf4", line="#7d8a88")
        p.path(rect_d(cx - 13, cy - 17, 26, 9, (1.5, 1.5, 0, 0)), MINT, line=False)
        p.path(rect_d(cx - 9, cy - 5, 10, 8, 1), "#f2b632", line=False)
        for i in range(3): p.stroke("M%s,%s L%s,%s" % (f(cx - 9), f(cy + 7 + i * 3.5), f(cx + 9 - (i % 2) * 5), f(cy + 7 + i * 3.5)), "#9aa3ab", 1.5)
        p.path(rect_d(cx - 13, cy - 17, 26, 34, 1.5), "none", line="#7d8a88")


def open_hand(p, at, r, skin, side=1):
    if _STATE["nohand"]: return
    """an open hand raised palm forward (a greeting, "can I help?"): palm, four fingers in one mitten, thumb out"""
    x, y = at
    d = smooth([(x - r * .9, y + r * .6), (x - r * 1.05, y - r * .6), (x - r * .7, y - r * 1.9), (x, y - r * 2.2), (x + r * .75, y - r * 1.9),
                (x + r * 1.0, y - r * .5), (x + r * .85, y + r * .7), (x, y + r * 1.1)])
    p.path(d, skin)
    p.limb((x - side * r * .7, y), (x - side * r * 1.9, y - r * 1.0), r * .75, r * .6, skin, width=2.6)
    for k in (-.35, .3): p.stroke("M%s,%s L%s,%s" % (f(x + k * r), f(y - r * 2), f(x + k * r), f(y - r * 1.1)), shade(skin, -.3), 1.3)


def bottle(p, hx, hy, col="#3fb3d9"):
    d = rect_d(hx - 7, hy - 22, 14, 32, 5)
    p.path(d, col)
    p.path(rect_d(hx - 4.5, hy - 29, 9, 8, 2), "#2a2d31")
    p.sheen(d, hx - 4, hx - 1.5, opacity=.5)


# ==== WALK: the same people from the FRONT, the BACK and the SIDE, in a 4-phase walk cycle ==========================
# A walk sheet is 4 x 3 cells of 256 (core's box): rows front / back / side (facing right), columns the cycle
# 0 contact (left foot forward), 1 passing, 2 contact (right foot forward), 3 passing. The picture functions are the
# same ones that draw the still front picture: walk_sheet() sets VIEW / PHASE and every Body built then carries them,
# person() hands the drawing to walk_person(). The parts that don't move within a view (torso, clothes over it, the
# head and its hat) are drawn once into <defs> and <use>d by every frame of that view (with the frame's bob).
# Back view: drawn in front coordinates inside a mirror (x -> 256 - x), so the person's right hand moves to the right;
#   no face, hair from behind, the backs of the clothes; things held in front go behind the body.
# Side view: facing right; a real stride (legs by two-segment IK), arm swing, the head in profile. Things held are
#   drawn by the same hooks in front coordinates, squeezed (x .55) about the holding hand and moved to the near
#   hand's place in front of the chest (or beside the hip for a bag carried at the side).

def _bobT(bob): return "translate(0 %s)" % f(bob) if bob else ""


def _cached(p, b, name, draw):
    cache = p.__dict__.setdefault("_wcache", {})
    if getattr(b, "nocache", False) or b.phase is None:
        draw(); return
    key = b.view + "/" + name
    if key not in cache:
        i = len(p.out); draw(); frag = "".join(p.out[i:]); del p.out[i:]
        cache[key] = "w%d" % len(cache)
        p.defs.append('<g id="%s">%s</g>' % (cache[key], frag))
    p.raw('<use xlink:href="#%s"/>' % cache[key])


def _sig(*v):
    out = []
    for x in v:
        if isinstance(x, (tuple, list)): out.append(_sig(*x))
        elif isinstance(x, float): out.append("%.1f" % x)
        else: out.append(str(x))
    return ",".join(out)


def walk_person(p, b, k):
    view, ph = b.view, (1 if b.phase is None else b.phase)
    bob = -2.5 if ph in (1, 3) and b.kind != "seated" else 0
    b.bob = bob
    if view == "side": return _walk_side(p, b, k, ph, bob)
    _swing_front(b, ph)
    mir = view == "back"
    if mir:
        p.raw('<g transform="matrix(-1 0 0 1 256 0)">'); _STATE["mirror"] = True
    skin, tkind = k["skin"], k["top"][0]
    scol = k["sleeve_col"] or k["top"][1]
    style, hcol = k["hair"]
    arm = lambda s: _cached(p, b, "arm" + _sig(s, b.arms[s]), lambda: draw_arm(p, b, s, skin, scol, k["sleeves"], k["cuff"], k["hands"]))
    hands_sig = _sig(*[b.arms[s] for s in (-1, 1) if b.specs.get(s, "down") != "down"])   # held things follow the holding hands
    held = lambda name: k[name] and _cached(p, b, name + ("" if getattr(b, "hold_static", False) else hands_sig), lambda: k[name](p, b))
    if k["shadow"]: p.shadow(b.cx, 78 if b.kind != "child" else 56, y=FOOT, h=6, opacity=.16)
    with p.group(_bobT(bob)):
        if view == "front":
            def behind():
                if style in HAIR_BACK: HAIR_BACK[style](p, b, hcol)
                if k["back"]: k["back"](p, b)
            _cached(p, b, "behind", behind)
            for s in (-1, 1):
                if not b.arms[s][2]: arm(s)
        else:   # from behind: what is held in front is behind the body, both arms behind the torso's outline
            held("hold"); held("top_hold")
            for s in (-1, 1): arm(s)
    if b.kind != "seated" and k["legs"][0] != "none":
        fs = 1 if ph == 0 else (-1 if ph == 2 else 0)
        _cached(p, b, "legs" + _sig(fs, bob), lambda: _legs_front(p, b, ph, skin, k["legs"], k["shoes"], tkind, bob, view))
    with p.group(_bobT(bob)):
        def upper():
            neck(p, b, skin)
            if view == "front": draw_top(p, b, k["top"], inner=k["inner"], collar=k["collar"])
            else: _top_back(p, b, k["top"])
            if k["over"]: k["over"](p, b)
            if view == "back" and k["back"]: k["back"](p, b)
            if view == "front": draw_head(p, b, skin, k["hair"], k["face"])
            else: _head_back(p, b, skin, k["hair"])
            if k["head"]: k["head"](p, b)
        _cached(p, b, "upper", upper)
        if view == "front":
            held("hold")
            for s in (-1, 1):
                if b.arms[s][2]: arm(s)
            held("top_hold")
        for s, h in k["hands_over"].items():
            if view == "back" and abs(b.hand(s)[0] - b.cx) < b.sw - 2: continue
            (h if callable(h) and view == "front" else (lambda p, at, r, sk, side: hand(p, at, r, sk)))(p, b.hand(s), b.hr, skin, s)
    if mir:
        p.raw("</g>"); _STATE["mirror"] = False
    return b


def _swing_front(b, ph):
    """free arms swing against the legs: the arm swinging toward the viewer shows shorter (hand higher, a little in)"""
    q = b.arm_len / 68
    for s in (-1, 1):
        if b.specs.get(s, "down") not in ("down", "out"): continue
        el, ha, fr = b.arms[s]
        fwd = (ph == 0 and s == -1) or (ph == 2 and s == 1)
        bwd = (ph == 0 and s == 1) or (ph == 2 and s == -1)
        if fwd: el, ha = (el[0] - s * 1.5 * q, el[1] - 2 * q), (ha[0] - s * 4 * q, ha[1] - 7 * q)
        elif bwd: el, ha = (el[0] + s * 1 * q, el[1] - 1 * q), (ha[0] + s * 3 * q, ha[1] - 3 * q)
        b.arms[s] = (el, ha, fr)


def _legs_front(p, b, ph, skin, legs, shoes, tkind, bob, view):
    """front / back walking legs: each leg its own shape; the stepping leg nearer the viewer lower and wider, the far
    one higher and narrower (passing: both planted, the standing pose)"""
    cx, lw = b.cx, b.lw
    hip = b.hip + bob
    gap, out = 3.5, lw - 2
    kind, col = legs[0], legs[1]
    skirt = kind == "skirt" or tkind == "dress"
    shorts = kind == "shorts"
    fs = 1 if ph == 0 else (-1 if ph == 2 else 0)     # the leg stepping forward (the person's left = +1 in front coords)
    q = .7 if b.kind == "child" else 1
    def dy(s):
        if not fs: return 0
        return 2 * q if (s == fs) == (view == "front") else -6 * q
    shade_s = -1 if _STATE["mirror"] else 1
    for s in sorted((-1, 1), key=dy):
        d_ = dy(s)
        ank = FOOT - 9 + d_
        if skirt or shorts:
            y0 = hip + (34 if skirt else 20)
            p.path(poly([(cx + s * 4, y0), (cx + s * (lw - 2), y0), (cx + s * (out - 4), ank), (cx + s * (gap + 1.5), ank)]),
                   legs[2] if len(legs) > 2 else skin)
        if not skirt:
            bot = hip + 36 if shorts else ank
            o2 = lw + 1 if shorts else out
            i2 = gap + (1 if shorts else 0)
            d = poly([(cx, hip - 8), (cx + s * b.hw, hip - 8), (cx + s * (b.hw + 1), hip + 18), (cx + s * o2, bot), (cx + s * i2, bot), (cx, hip + 26)])
            p.path(d, col)
            if s == shade_s: side_shade(p, d, cx + b.hw * .45, shade(col, -.18))
        skind, scol = shoes
        x = cx + s * (gap + out) / 2 + s * 1
        w = out - gap + 6 + (1.5 if d_ > 0 else -1.5 if d_ < 0 else 0)
        y = FOOT + d_
        if skind == "boot":
            p.path(rect_d(x - w / 2, y - 30, w, 30, (3, 3, 4, 4)), scol)
            p.stroke("M%s,%s L%s,%s" % (f(x - w / 2 + 2), f(y - 26), f(x + w / 2 - 2), f(y - 26)), shade(scol, .3), 2)
        else:
            p.path(rect_d(x - w / 2, y - 11, w, 11, (7, 7, 3, 3) if view == "front" else (5, 5, 4, 4)), scol)
            if skind == "sneaker":
                p.stroke("M%s,%s L%s,%s" % (f(x - w / 2 + 1.5), f(y - 3), f(x + w / 2 - 1.5), f(y - 3)), "#f4f4f0", 3)


# ---- from behind ---------------------------------------------------------------------------------------------------------
def _collar_col(top):
    kind, col = top[0], top[1]
    if len(top) > 2 and top[2]: return top[2]
    return {"polo": shade(col, .3), "shirt": "#f3f1ec" if kind == "shirt" and col.lower() not in ("#f2f3f0",) else shade(col, -.06),
            "whitecoat": shade(col, -.05)}.get(kind)


def _top_back(p, b, top):
    kind, col = top[0], top[1]
    hem_off, flare = TOPS[kind]
    if b.kind == "child": hem_off = int(hem_off * .7)
    hem = b.hip + hem_off
    cx, sh = b.cx, b.sh
    d = torso_d(b, hem, flare, neck_dip=-2)
    p.path(d, col, line=ol(col))
    side_shade(p, d, cx + b.sw * .42, shade(col, -.16))
    dk = shade(col, -.38)
    cc = _collar_col(top)
    if kind in ("polo", "shirt", "whitecoat") and cc:
        p.path(smooth([(cx - 11, sh - 1), (cx, sh - 4), (cx + 11, sh - 1), (cx + 9, sh + 5), (cx, sh + 3), (cx - 9, sh + 5)]), cc, line=ol(cc))
    if kind in ("cardigan", "sweater", "jacket", "blazer", "coat", "tee"):
        p.path(smooth([(cx - 10, sh - 1), (cx, sh - 4), (cx + 10, sh - 1), (cx + 9, sh + 3), (cx, sh + 1), (cx - 9, sh + 3)]), shade(col, -.12))
    if kind == "hoodie":
        p.path(smooth([(cx - 17, sh - 1), (cx, sh - 6), (cx + 17, sh - 1), (cx + 13, sh + 22), (cx, sh + 30), (cx - 13, sh + 22)]), shade(col, -.08))
        p.stroke(arc_d(cx, sh + 4, 10, 16, 20, 160), shade(col, -.3), 1.6)
    if kind == "track":
        for s in (-1, 1): p.stroke("M%s,%s L%s,%s" % (f(cx + s * (b.sw - 1)), f(sh + 10), f(cx + s * (b.hw + 2)), f(hem - 3)), "#f4f4f0", 3)
    if kind in ("coat", "jacket", "blazer", "whitecoat"):
        p.stroke("M%s,%s L%s,%s" % (f(cx), f(sh + 4), f(cx), f(hem - 2)), shade(col, -.25), 1.6)
        if kind == "coat": p.stroke("M%s,%s L%s,%s" % (f(cx - 4), f(hem - 22), f(cx), f(hem - 2)), shade(col, -.3), 1.6)
    if kind == "cardigan":
        p.stroke("M%s,%s L%s,%s" % (f(cx - b.hw - 2), f(hem - 4), f(cx + b.hw + 2), f(hem - 4)), dk, 1.4, .6)
    if kind == "dress":
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(cx - b.hw), f(b.hip - 12), f(cx), f(b.hip - 8), f(cx + b.hw), f(b.hip - 12)), dk, 1.6, .6)


def _cover_d(b, puff=4, low=-6, wide=0):
    """hair seen from behind: over the whole skull down to the nape (low: the nape line below cy+ry)"""
    cx, cy, rx, ry = b.cx, b.cy, b.rx + wide, b.ry
    return smooth([(cx - rx - 1.5, cy + 6), (cx - rx - 1, cy - 8), (cx - rx * .6, cy - ry - puff * .6), (cx, cy - ry - puff),
                   (cx + rx * .6, cy - ry - puff * .6), (cx + rx + 1, cy - 8), (cx + rx + 1.5, cy + 6), (cx + rx - 3, cy + ry + low),
                   (cx, cy + ry + low + 2), (cx - rx + 3, cy + ry + low)], t=.9)


def _head_back(p, b, skin, hair):
    cx, cy, rx, ry, sh = b.cx, b.cy, b.rx, b.ry, b.sh
    style, c = hair
    if style == "hijab":
        d = smooth([(cx, cy - ry - 7), (cx + rx + 7, cy - ry + 4), (cx + rx + 9, cy + 8), (cx + rx + 12, sh + 6), (cx + b.sw - 2, sh + 24, 0),
                    (cx, sh + 36), (cx - b.sw + 2, sh + 24, 0), (cx - rx - 12, sh + 6), (cx - rx - 9, cy + 8), (cx - rx - 7, cy - ry + 4)], t=.85)
        p.path(d, c)
        side_shade(p, d, cx + 10, shade(c, -.14))
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(cx - 8), f(cy - 4), f(cx - 2), f(sh + 10), f(cx - 10), f(sh + 30)), shade(c, -.3), 1.6)
        return
    hi = shade(c, .28)
    if style == "afro": hair_afro_back(p, b, c)
    if style == "curly": hair_curly_back(p, b, c)
    if style == "puffs":
        for s in (-1, 1): p.circle(cx + s * (rx + 3), cy - ry + 2, 10, shade(c, -.05))
    for s in (-1, 1): p.oval(cx + s * (rx - 0.5), cy + 3, 4.2, 5.6, skin)
    p.path(oval_d(cx, cy, rx, ry), skin)
    if style == "bald":
        p.path(smooth([(cx - rx - 1.5, cy - 4, 0), (cx, cy + 3), (cx + rx + 1.5, cy - 4, 0), (cx + rx - 1, cy + 9), (cx, cy + 15), (cx - rx + 1, cy + 9)], t=.8), c)
        return
    if style == "long":
        p.path(smooth([(cx - rx - 8, sh + 34, 0), (cx - rx - 9, cy + 4), (cx - rx - 2, cy - ry), (cx, cy - ry - 6), (cx + rx + 2, cy - ry),
                       (cx + rx + 9, cy + 4), (cx + rx + 8, sh + 34, 0), (cx, sh + 30)], t=.8), c)
        for dx in (-6, 5): p.stroke("M%s,%s Q%s,%s %s,%s" % (f(cx + dx), f(cy - 6), f(cx + dx * 1.4), f(sh), f(cx + dx * 1.2), f(sh + 26)), shade(c, -.25), 1.5)
    elif style == "bob":
        p.path(smooth([(cx - rx - 7, cy + ry + 2, 0), (cx - rx - 6, cy + 4), (cx - rx - 3, cy - ry + 2), (cx, cy - ry - 6), (cx + rx + 3, cy - ry + 2),
                       (cx + rx + 6, cy + 4), (cx + rx + 7, cy + ry + 2, 0), (cx + rx + 1, cy + ry), (cx + 9, cy + ry - 1), (cx + 5, cy + ry - 5),
                       (cx, cy + ry - 7, 0), (cx - 5, cy + ry - 5), (cx - 9, cy + ry - 1), (cx - rx - 1, cy + ry)], t=.85), c)
        for dx in (-9, 0, 9):
            p.stroke("M%s,%s Q%s,%s %s,%s" % (f(cx + dx * .4), f(cy - ry + 2), f(cx + dx * 1.2), f(cy + 2), f(cx + dx * 1.5), f(cy + ry - 3 - (5 if dx == 0 else 0))), shade(c, -.3), 1.6)
        p.stroke(arc_d(cx - 3, cy - ry + 3, 8, 3.5, 200, 330), hi, 1.8)
    else:
        puff = {"crop": 4, "side": 5, "buzz": 2, "twists": 6, "curly": 8, "afro": 8, "bun": 5, "pony": 5, "puffs": 4, "locs": 6, "braids": 5}.get(style, 4)
        p.path(_cover_d(b, puff, {"buzz": -9, "bun": -10}.get(style, -7)), c)
        if style in ("curly", "afro", "twists"):
            for x, y in ((cx - 9, cy - 12), (cx + 5, cy - 16), (cx + 10, cy - 2), (cx - 6, cy + 4)): p.stroke(arc_d(x, y, 3, 2.5, 200, 340), hi, 1.5)
        if style == "bun":
            for s in (-1, 1):   # the sides a shade darker, strands swept up to the bun
                p.path(smooth([(cx + s * (rx + 1), cy + 4), (cx + s * (rx - 1), cy - 10), (cx + s * (rx - 6), cy - 4), (cx + s * (rx - 5), cy + ry - 8)]), shade(c, -.14), line=False)
                for k_ in (0, 1):
                    x0 = cx + s * (4 + k_ * 7)
                    p.stroke("M%s,%s Q%s,%s %s,%s" % (f(x0), f(cy + ry - 8), f(x0 + s * 3), f(cy - 4), f(cx + s * 2), f(cy - ry - 2)), shade(c, -.3), 1.5)
            p.circle(cx, cy - ry - 6, 10, shade(c, -.06))
            p.stroke(arc_d(cx, cy - ry - 6, 6, 5, 200, 340), shade(c, -.3), 1.5)
        if style in ("crop", "side", "buzz"):   # a few strands at the nape
            for dx in (-6, 0, 6): p.stroke("M%s,%s L%s,%s" % (f(cx + dx), f(cy + ry - 13), f(cx + dx * 1.1), f(cy + ry - 7.5)), shade(c, -.28), 1.4)
        if style == "pony":
            p.circle(cx, cy - 2, 3.5, "#c94a6a", line=False)
            p.path(smooth([(cx - 5, cy - 2), (cx + 5, cy - 2), (cx + 6, cy + 18), (cx + 1, sh + 18, 0), (cx - 4, cy + 18)]), shade(c, -.06))
        if style == "braids":
            for s in (-1, 1):
                for i in range(5): p.oval(cx + s * 6, cy + ry - 2 + i * 9, 4.8, 5.8, c if i % 2 == 0 else shade(c, .12))
        if style == "locs":
            for dx in (-11, -4, 4, 11):
                p.tube(smooth([(cx + dx * .8, cy + 4), (cx + dx, cy + ry + 8), (cx + dx * 1.05, sh + 18)], closed=False), shade(c, -.1 if dx % 2 else 0), 6)
        if style not in ("curly", "afro", "twists", "buzz"): p.stroke(arc_d(cx + 2, cy - ry + 3, 8, 3.5, 200, 330), hi, 1.8)


# ---- from the side (facing right) ------------------------------------------------------------------------------------
def _ik(a, c, l1, l2, forward=True):
    """the middle joint of a two-segment limb from a to c: in front of the line (+x, a knee) or behind it (an elbow)"""
    dx, dy = c[0] - a[0], c[1] - a[1]
    d = math.hypot(dx, dy) or 1
    if d >= l1 + l2 - .01: return (a[0] + dx * l1 / (l1 + l2), a[1] + dy * l1 / (l1 + l2))
    x = (d * d + l1 * l1 - l2 * l2) / (2 * d)
    h = math.sqrt(max(0, l1 * l1 - x * x))
    mx, my = a[0] + dx * x / d, a[1] + dy * x / d
    e1, e2 = (mx - dy / d * h, my + dx / d * h), (mx + dy / d * h, my - dx / d * h)
    return max(e1, e2) if forward else min(e1, e2)


def _shoe_side(p, ank, ang, col, kind):
    ax, ay = ank
    if kind == "boot":
        pts = [(ax - 9, ay + 9), (ax - 9, ay - 20, 0), (ax + 5, ay - 20, 0), (ax + 6, ay - 2), (ax + 16, ay + 2), (ax + 17, ay + 9, 0)]
    else:
        pts = [(ax - 8, ay + 9, 0), (ax - 8.5, ay + 1), (ax - 3, ay - 3), (ax + 5, ay - 1.5), (ax + 14, ay + 2.5), (ax + 16.5, ay + 9, 0)]
    d = smooth(rot_pts(pts, ax, ay, ang), t=.7)
    p.path(d, col)
    if kind == "sneaker":
        s0 = rot_pts([(ax - 7.5, ay + 6.5), (ax + 15.5, ay + 6.5)], ax, ay, ang)
        p.stroke("M%s,%s L%s,%s" % (f(s0[0][0]), f(s0[0][1]), f(s0[1][0]), f(s0[1][1])), "#f4f4f0", 3)
    if kind == "boot":
        s0 = rot_pts([(ax - 8, ay - 16), (ax + 4, ay - 16)], ax, ay, ang)
        p.stroke("M%s,%s L%s,%s" % (f(s0[0][0]), f(s0[0][1]), f(s0[1][0]), f(s0[1][1])), shade(col, .3), 2)


def torso_side_d(b, hem, flare=0):
    cx, sh, hip, T = b.cx, b.sh, b.hip, b.T
    k = b.sw / 30
    F, Bk = 15 * k, 16 * k
    return smooth([(cx - 5 * k, sh - 3), (cx + 6 * k, sh - 1), (cx + F, sh + .18 * T), (cx + F + 1.5 * k, sh + .42 * T), (cx + F - 1 * k, hip - .15 * T),
                   (cx + F + flare * .8, hem, 0), (cx - Bk - flare * .5, hem, 0), (cx - Bk, hip - .2 * T), (cx - Bk - 1 * k, sh + .35 * T),
                   (cx - Bk + 4 * k, sh + 2)], t=.8)


def _top_side(p, b, top, inner):
    kind, col = top[0], top[1]
    hem_off, flare = TOPS[kind]
    if b.kind == "child": hem_off = int(hem_off * .7)
    hem = b.hip + hem_off
    cx, sh, T = b.cx, b.sh, b.T
    k = b.sw / 30
    F = 15 * k
    d = torso_side_d(b, hem, flare)
    p.path(d, col, line=ol(col))
    side_shade(p, d, cx + 4 * k, shade(col, -.12), .7)
    dk = shade(col, -.38)
    cc = _collar_col(top)
    if kind in ("jacket", "blazer", "cardigan", "coat"):
        yv = b.hip - 6 if kind == "cardigan" else sh + 44
        p.path(poly([(cx + 3 * k, sh - 1), (cx + F - 1, sh + 4), (cx + F + .5, yv)]), inner or "#f1ede4")
        p.stroke("M%s,%s L%s,%s" % (f(cx + F + .5), f(yv), f(cx + F + flare * .8 - 1), f(hem - 2)), dk, 1.6)
        if kind in ("jacket", "blazer", "coat"): p.path(poly([(cx + 3 * k, sh - 1), (cx + 9 * k, sh + 2), (cx + F - 2, yv - 8)]), shade(col, -.1))
    if kind == "hoodie":
        p.path(smooth([(cx - 4, sh - 4), (cx - 16 * k, sh - 2), (cx - 19 * k, sh + 12), (cx - 12 * k, sh + 22), (cx - 2, sh + 6)]), shade(col, -.1))
        p.path(poly([(cx - 2, b.hip - 14), (cx + F, b.hip - 14), (cx + F + 1, b.hip + 2), (cx - 2, b.hip + 2)]), shade(col, -.06))
    if kind == "track": p.stroke("M%s,%s L%s,%s" % (f(cx + F - .5), f(sh + 4), f(cx + F - 1), f(hem - 2)), dk, 1.8)
    if kind == "whitecoat":
        for y in (sh + 20, sh + 36, sh + 52): p.circle(cx + F - 3, y, 2.4, "#cfd4d6", line=False)
    if kind in ("polo", "shirt", "whitecoat") and cc:
        p.path(poly([(cx - 3 * k, sh - 3), (cx + 7 * k, sh - 2), (cx + 10 * k, sh + 6), (cx + 4 * k, sh + 3)]), cc, line=ol(cc))
    if kind == "dress":
        p.stroke("M%s,%s L%s,%s" % (f(cx - 15 * k), f(b.hip - 12), f(cx + F), f(b.hip - 10)), dk, 1.6, .6)
    return d


def _hair_side_cap(b, puff, low_back=-7, cover_ear=False, fringe=False):
    hx, cy, rx, ry = b.hcx, b.cy, b.rx, b.ry
    out = [(hx + rx - 2, cy - 11, 0), (hx + rx - 1, cy - 15), (hx + rx * .45, cy - ry - puff), (hx - 4, cy - ry - puff - .5),
           (hx - rx - 1.5, cy - 8), (hx - rx - 1, cy + 5)]
    if cover_ear:
        fx = 3 if fringe else -1    # the hair's front edge down the cheek (behind it: the face)
        out += [(hx - rx + 2, cy + ry + low_back, 0), (hx + fx, cy + ry + low_back + 1, 0), (hx + fx + 2, cy - 5), (hx + rx - 3, cy - (8 if fringe else 11))]
        return smooth(out, t=.85)
    out += [(hx - rx + 4, cy + ry + low_back, 0), (hx - 8, cy + 5), (hx - 3, cy - 5), (hx + 3, cy + 4, 0), (hx + 4, cy - 5), (hx + rx - 6, cy - 10)]
    return smooth(out, t=.85)


def _head_side(p, b, skin, hair, face):
    cx, cy, rx, ry, sh = b.cx, b.cy, b.rx, b.ry, b.sh
    hx = b.hcx = cx + 2
    style, c = hair
    hi = shade(c, .28)
    if style == "hijab":
        _head_profile(p, b, skin)
        d = smooth([(hx + rx - 4, cy - 13), (hx + rx * .3, cy - ry - 7), (hx - rx - 2, cy - ry + 2), (hx - rx - 6, cy + 6), (hx - rx - 4, sh + 8),
                    (hx - 14, sh + 28, 0), (hx + 16, sh + 22, 0), (hx + 12, cy + ry + 3), (hx + rx - 7, cy + ry - 3), (hx + rx - 9, cy + 6), (hx + rx - 7, cy - 6)], t=.85)
        p.path(d, c)
        side_shade(p, d, hx + 2, shade(c, -.14), .8)
        p.path(d, "none", line=outline(c))
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(hx + rx - 7), f(cy - 9), f(hx + rx - 11), f(cy + 6), f(hx + rx - 8), f(cy + ry - 3)), shade(c, .25), 2.5)
        _face_side(p, b, skin, HAIR["dark"], face)
        return
    # what lies behind the head: long hair down the back, a ponytail, a bun, a cloud
    if style == "long":
        p.path(smooth([(hx - 2, cy - ry), (hx - rx - 5, cy - 6), (hx - rx - 7, sh + 18), (hx - rx + 1, sh + 34, 0), (hx - 4, sh + 22), (hx - 2, cy + 6)]), shade(c, -.1))
    if style == "pony":
        p.path(smooth([(hx - rx + 2, cy - 14), (hx - rx - 9, cy - 10), (hx - rx - 12, cy + 10), (hx - rx - 8, cy + 30, 0), (hx - rx - 4, cy + 8), (hx - rx + 1, cy - 4)]), shade(c, -.08))
    if style == "bun": p.circle(hx - rx + 3, cy - ry + 5, 9.5, shade(c, -.08))
    if style == "afro": p.circle(hx - 3, cy - 5, rx + 10, shade(c, -.08))
    if style == "curly":
        for x, y, r in ((hx - rx - 2, cy + 2, 8), (hx - rx + 2, cy - 12, 9), (hx - rx, cy + 14, 7)): p.circle(x, y, r, shade(c, -.1))
    if style == "puffs": p.circle(hx - 4, cy - ry - 1, 10, shade(c, -.05))
    if style == "braids":
        for i in range(5): p.oval(hx - rx + 2 - i * .5, cy + ry - 4 + i * 9, 4.8, 5.8, c if i % 2 == 0 else shade(c, .12))
    if style == "locs":
        for i, dx in enumerate((-rx - 1, -rx + 5, -rx + 11)):
            p.tube(smooth([(hx + dx + 3, cy), (hx + dx, cy + ry), (hx + dx - 2, sh + 16 - i * 4)], closed=False), shade(c, -.1 if i % 2 else 0), 6)
    _head_profile(p, b, skin)
    ear = style not in ("bob", "long")
    if style == "bald":
        p.path(smooth([(hx - rx - 1, cy - 6, 0), (hx - rx + 2, cy + ry - 7), (hx - 4, cy + 6), (hx - 2, cy - 6, 0)]), c)
    elif style == "bob":
        p.path(_hair_side_cap(b, 6, 0, cover_ear=True, fringe=True), c)
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(hx - 4), f(cy - 10), f(hx - 10), f(cy + 4), f(hx - 6), f(cy + ry - 4)), shade(c, -.28), 1.5)
    elif style == "long":
        p.path(_hair_side_cap(b, 6, 6, cover_ear=True), c)
    else:
        puff = {"crop": 4, "side": 5, "buzz": 2, "twists": 6, "curly": 8, "afro": 8, "bun": 5, "pony": 5, "puffs": 4, "locs": 6, "braids": 5}.get(style, 4)
        p.path(_hair_side_cap(b, puff, -7 if style != "buzz" else -9), c)
        if style in ("curly", "afro", "twists"):
            for x, y in ((hx - 6, cy - 16), (hx + 6, cy - 18), (hx - 12, cy - 2)): p.stroke(arc_d(x, y, 3, 2.5, 200, 340), hi, 1.5)
        elif style != "buzz": p.stroke(arc_d(hx, cy - ry + 3, 8, 3.5, 200, 320), hi, 1.8)
    if ear: p.oval(hx - 3, cy + 3, 4.2, 5.6, skin)
    _face_side(p, b, skin, c, face)


def _head_profile(p, b, skin):
    hx, cy, rx, ry = b.hcx, b.cy, b.rx, b.ry
    p.path(smooth([(hx - 2, cy - ry), (hx + rx * .7, cy - ry * .75), (hx + rx, cy - 8), (hx + rx + 1, cy - 1), (hx + rx + 5, cy + 4.5, 0),
                   (hx + rx + .5, cy + 7.5), (hx + rx + 1.2, cy + 11), (hx + rx - 2, cy + ry - 2), (hx + 6, cy + ry + .5), (hx - 6, cy + ry - 5),
                   (hx - rx, cy + 3), (hx - rx + 1, cy - 11)], t=.85), skin)


def _face_side(p, b, skin, hcol, face):
    hx, cy, rx, ry = b.hcx, b.cy, b.rx, b.ry
    ex, ey = hx + rx - 6, cy + 2
    brow = face.get("brow", shade(hcol, -.1) if hcol not in (HAIR["white"], HAIR["grey"]) else shade(hcol, -.3))
    p.eye(ex, ey, 2.7, iris=EYE)
    p.stroke("M%s,%s L%s,%s" % (f(ex - 3.5), f(ey - 6.5), f(ex + 3), f(ey - 7)), brow, 2)
    p.circle(ex - 2.5, ey + 6, 3.4, mix(skin, "#ef8a7a", .45), line=False, opacity=.5)
    if face.get("beard"):
        bc = face["beard"]
        p.path(smooth([(hx - 4, cy + 2), (hx + 2, cy + 10), (hx + rx - 5, cy + 9.5), (hx + rx + 1, cy + 13), (hx + rx - 2, cy + ry + 2), (hx + 6, cy + ry + 3),
                       (hx - 5, cy + ry - 4)], t=.8), bc, line=shade(bc, -.4), width=2)
    mc = shade(skin, MOUTH_K) if skin not in (SKIN[5], SKIN[6]) else shade(skin, -.35)
    p.stroke("M%s,%s Q%s,%s %s,%s" % (f(hx + rx - 4), f(cy + 11), f(hx + rx - 2), f(cy + 12.5), f(hx + rx + .5), f(cy + 10.8)), mc, 2)
    if face.get("moustache"):
        mo = face["moustache"]
        p.path(smooth([(hx + rx - 5, cy + 9), (hx + rx + 2, cy + 7.5), (hx + rx + 1, cy + 10)]), mo, line=shade(mo, -.4), width=1.5)
    if face.get("glasses"):
        g = face["glasses"]
        p.path(rect_d(ex - 4, ey - 4.5, 9, 9, 3.5), "#dfeef4", line=g, width=1.8)
        p.stroke("M%s,%s L%s,%s" % (f(ex - 4), f(ey - 2), f(hx - 2), f(cy)), g, 1.8)
        p.eye(ex + .5, ey, 2.4, iris=EYE)


def _walk_side(p, b, k, ph, bob):
    cx, skin = b.cx, k["skin"]
    tkind = k["top"][0]
    scol = k["sleeve_col"] or k["top"][1]
    st = .62 if b.kind == "child" else 1.0
    if k["shadow"]: p.shadow(cx + 2, 72 if b.kind != "child" else 50, y=FOOT, h=6, opacity=.16)
    # arms: the holding hand goes to the front of the chest (or hangs at the hip with a bag); free arms swing
    H = [s for s in (-1, 1) if b.specs.get(s, "down") != "down"]
    if getattr(b, "side_hold", None): H = list(b.side_hold)
    sx, sy = cx - 2, b.sh + 8
    up = fo = b.arm_len * .5
    th = {0: -22, 1: 0, 2: 22, 3: 0}[ph] * (.8 if b.kind == "child" else 1)

    def swing(theta):
        t = math.radians(theta)
        el = (sx + up * math.sin(t), sy + up * math.cos(t))
        t2 = t + math.radians(12 + max(0, theta) * .7)
        return el, (el[0] + fo * math.sin(t2), el[1] + fo * math.cos(t2))

    anchor = target = None
    if H:
        hs = [b.hand(s) for s in H]
        anchor = (sum(h[0] for h in hs) / len(hs), sum(h[1] for h in hs) / len(hs))
        infront = len(H) == 2 or anchor[1] < b.hip - 20 or abs(anchor[0] - cx) < b.sw - 4
        target = (cx + (22 if infront else 5) * b.sw / 30, anchor[1])
        if not infront:   # hanging at the side: the hand where a nearly straight arm ends
            L = math.hypot(target[0] - sx, target[1] - sy) or 1
            k_ = (up + fo - 3) / L
            target = (sx + (target[0] - sx) * k_, sy + (target[1] - sy) * k_)
        target = getattr(b, "side_target", None) or target

        def carry(tg):
            if infront and tg[1] > sy + up * .5:   # elbow under the shoulder, the forearm forward
                el = (sx + 3, min(sy + up, tg[1] - 2))
                return (el, tg)
            return (_ik((sx, sy), tg, up, fo, forward=False), tg)
        near = carry(target)
        far = carry((target[0] - 3, target[1] + 1)) if len(H) == 2 else swing(-th)
    else:
        near, far = swing(th), swing(-th)
    b.side_hand, b.side_far_hand = near[1], far[1]
    farskin, farcol = shade(skin, -.12), shade(scol, -.16)
    cuff_far = shade(k["cuff"], -.16) if k["cuff"] else None

    def side_arm(arm, skin_, col_, cuff_):
        b.arms["side"] = (arm[0], arm[1], True)
        b._shoulder_side = (sx, sy)
        _cached(p, b, "sarm" + _sig(arm, skin_), lambda: draw_arm(p, b, "side", skin_, col_, k["sleeves"], cuff_, k["hands"]))

    with p.group(_bobT(bob)):
        side_arm(far, farskin, farcol, cuff_far)
        if k.get("hold_far"): k["hold_far"](p, b)
    # legs: far leg first, darker
    if b.kind != "seated" and k["legs"][0] != "none":
        hx, hy = cx - 1, b.hip + bob - 4
        T = (FOOT - 9 - (b.hip - 4)) / 2 + .5

        def pose(kind):
            if kind == "front": return (hx + 24 * st, FOOT - 10, -12)
            if kind == "back": return (hx - 22 * st, FOOT - 15, 28)
            if kind == "stance": return (hx + 1, FOOT - 9, 0)
            return (hx - 8 * st, FOOT - 9 - 13 * st, 22)
        nk, fk = [("front", "back"), ("stance", "swing"), ("back", "front"), ("swing", "stance")][ph]
        kind, col = k["legs"][0], k["legs"][1]
        skirt = kind == "skirt" or tkind == "dress"
        shorts = kind == "shorts"
        for which, far_ in ((fk, True), (nk, False)):
            ax, ay, ang = pose(which)
            knee = _ik((hx, hy), (ax, ay), T, T, forward=True)
            c_ = shade(col, -.18) if far_ else col
            sk = shade(k["legs"][2] if len(k["legs"]) > 2 else skin, -.12 if far_ else 0)
            leg_d = smooth([(hx, hy), knee, (ax, ay)], closed=False, t=.4)
            if skirt: p.tube(leg_d, sk, b.lw - 6)
            elif shorts:
                p.tube(smooth([knee, (ax, ay)], closed=False), sk, b.lw - 6)
                p.tube(smooth([(hx, hy), knee], closed=False), c_, b.lw)
            else: p.tube(leg_d, c_, b.lw - 2)
            _shoe_side(p, (ax, ay), ang, shade(k["shoes"][1], -.15 if far_ else 0), k["shoes"][0])
    with p.group(_bobT(bob)):
        def upper():
            p.limb((cx + 1, b.chin - 10), (cx, b.sh + 4), 13 if b.kind != "child" else 10, 13 if b.kind != "child" else 10, shade(skin, -.12))
            _top_side(p, b, k["top"], k["inner"])
            if k["over"]: k["over"](p, b)
            if k["back"]: k["back"](p, b)
            _head_side(p, b, skin, k["hair"], k["face"])
            if k["head"]: k["head"](p, b)
        b.hcx = cx + 2
        _cached(p, b, "upper", upper)

        def squeezed(hook, label):
            if not hook: return
            if getattr(b, "no_squeeze", False):
                _cached(p, b, "sq" + label + _sig(near, b.side_far_hand, b.phase), lambda: hook(p, b)); return
            ax_ = anchor[0] if anchor else cx
            ay_ = anchor[1] if anchor else 0
            tx = target[0] if target else cx + 20
            dy_ = (target[1] - ay_) if target else 0
            def draw():
                _STATE["nohand"] = True
                p.raw('<g transform="translate(%s %s) scale(.55 1) translate(%s 0)">' % (f(tx), f(dy_), f(-ax_)))
                hook(p, b)
                p.raw("</g>")
                _STATE["nohand"] = False
            _cached(p, b, "sq" + label + _sig(tx, ax_, dy_), draw)
        squeezed(k["hold"], "hold")
        side_arm(near, skin, scol, k["cuff"])
        if k["top_hold"]:
            squeezed(k["top_hold"], "top")
            hand(p, near[1], b.hr, skin)
    return b


_orig_shoulder = Body.shoulder
def _shoulder(self, side):
    return self._shoulder_side if side == "side" else _orig_shoulder(self, side)
Body.shoulder = _shoulder


# ---- the wear from behind and from the side (ALT, used by @views) ---------------------------------------------------
def _side_k(b): return b.sw / 30, 15 * b.sw / 30, 16 * b.sw / 30


def _apron_back(p, b, col, top_y=None, bottom=None, bib=True, stripes=None, ties=True, pocket=True):
    cx, hip = b.cx, b.hip
    p.stroke("M%s,%s L%s,%s" % (f(cx - b.hw - 2), f(hip - 13), f(cx + b.hw + 2), f(hip - 13)), outline(col), 6)
    p.stroke("M%s,%s L%s,%s" % (f(cx - b.hw - 2), f(hip - 13), f(cx + b.hw + 2), f(hip - 13)), col, 3.4)
    for s in (-1, 1):
        p.path(smooth([(cx, hip - 13), (cx + s * 9, hip - 19), (cx + s * 11, hip - 12), (cx + s * 3, hip - 11)]), col, width=2)
        p.limb((cx + s * 1, hip - 11), (cx + s * 5, hip + 6), 4, 3.5, col, width=2)
    p.circle(cx, hip - 13, 3, shade(col, -.1), width=2)
    if bib: p.stroke("M%s,%s Q%s,%s %s,%s" % (f(cx - 9), f(b.sh - 1), f(cx), f(b.sh + 5), f(cx + 9), f(b.sh - 1)), col, 3)


def _apron_side(p, b, col, top_y=None, bottom=None, bib=True, stripes=None, ties=True, pocket=True):
    cx, sh, hip = b.cx, b.sh, b.hip
    k, F, Bk = _side_k(b)
    top_y = top_y or sh + 18
    bottom = bottom or hip + 60
    y0 = top_y if bib else hip - 12
    d = poly([(cx + F - 2, y0), (cx + F + 2.5, y0), (cx + F + 3.5, hip - 14), (cx + F + 9, bottom), (cx - 2, bottom), (cx + 2, hip - 10), (cx + F - 6, hip - 12)])
    if bib: p.stroke("M%s,%s L%s,%s" % (f(cx + F - 1), f(top_y), f(cx + 4), f(sh - 2)), shade(col, -.25), 3)
    p.path(d, col)
    if stripes:
        with p.clip(d):
            for x in range(int(cx - 8), int(cx + F + 14), 8): p.path(rect_d(x, y0 - 2, 3.5, bottom - y0 + 4), stripes, line=False)
        p.path(d, "none")
    p.stroke("M%s,%s L%s,%s" % (f(cx + 2), f(hip - 12), f(cx - Bk - 1), f(hip - 13)), shade(col, -.15), 3)
    p.path(smooth([(cx - Bk, hip - 13), (cx - Bk - 7, hip - 18), (cx - Bk - 9, hip - 10)]), col, width=2)
    p.limb((cx - Bk - 1, hip - 12), (cx - Bk - 4, hip + 4), 3.5, 3, col, width=2)
    return d


def _hivis_back(p, b, col, band="#d9dcdc"):
    cx, sh, hip = b.cx, b.sh, b.hip
    d = poly([(cx - b.sw + 6, sh + 1), (cx + b.sw - 6, sh + 1), (cx + b.sw - 4, sh + 28), (cx + b.hw + 2, hip + 4), (cx - b.hw - 2, hip + 4), (cx - b.sw + 4, sh + 28)])
    p.path(d, col)
    with p.clip(d):
        for y in (sh + 32, hip - 10): p.path(rect_d(cx - 60, y, 120, 6), band, line=False)
        p.path(rect_d(cx - 3, sh, 6, 34), band, line=False)
    side_shade(p, d, cx + b.sw * .5, shade(col, -.12), .8)
    p.path(d, "none", line=outline(col))


def _hivis_side(p, b, col, band="#d9dcdc"):
    cx, sh, hip = b.cx, b.sh, b.hip
    k, F, Bk = _side_k(b)
    d = poly([(cx - Bk + 4, sh + 2), (cx + F - 4, sh + 2), (cx + F + 1, sh + 30), (cx + F, hip + 4), (cx - Bk, hip + 4), (cx - Bk - 1, sh + 30)])
    p.path(d, col)
    with p.clip(d):
        for y in (sh + 32, hip - 10): p.path(rect_d(cx - 40, y, 80, 6), band, line=False)
    p.path(d, "none", line=outline(col))


def _belt_back(p, b, col="#7a5230"):
    cx, hip = b.cx, b.hip
    p.path(rect_d(cx - b.hw - 3, hip - 8, 2 * b.hw + 6, 8, 2), col)
    for s, w in ((-1, 16), (1, 15)):
        x = cx + s * (b.hw - 3)
        p.path(rect_d(x - w / 2, hip - 2, w, 20, (1, 1, 5, 5)), shade(col, .12))


def _belt_side(p, b, col="#7a5230"):
    cx, hip = b.cx, b.hip
    k, F, Bk = _side_k(b)
    p.path(rect_d(cx - Bk - 1, hip - 8, F + Bk + 2, 8, 2), col)
    p.path(rect_d(cx - 9, hip - 2, 17, 22, (1, 1, 5, 5)), shade(col, .12))
    p.limb((cx - 4, hip - 4), (cx - 7, hip - 16), 4, 4, "#e0bf3a")


def _scarf_back(p, b, col, stripe=None):
    cx, sh = b.cx, b.sh
    p.path(smooth([(cx - 16, sh - 6), (cx, sh - 9), (cx + 16, sh - 6), (cx + 17, sh + 3), (cx, sh + 5), (cx - 17, sh + 3)]), col)


def _scarf_side(p, b, col, stripe=None):
    cx, sh = b.cx, b.sh
    k, F, Bk = _side_k(b)
    p.path(smooth([(cx - 9, sh - 9), (cx + 8, sh - 7), (cx + 10, sh + 3), (cx - 10, sh + 3)]), col)
    d = poly([(cx + F - 8, sh + 1), (cx + F + 1, sh + 1), (cx + F + 4, sh + 40), (cx + F - 4, sh + 42)])
    p.path(d, shade(col, -.08))
    if stripe:
        with p.clip(d):
            for y in (sh + 12, sh + 22): p.path(rect_d(cx, y, 40, 4), stripe, line=False)
        p.path(d, "none")


def _pack_back(p, b, col):
    cx, sh = b.cx, b.sh
    d = rect_d(cx - b.sw + 5, sh + 6, 2 * b.sw - 10, 60, 11)
    p.path(d, col)
    side_shade(p, d, cx + 10, shade(col, -.12))
    p.path(d, "none")
    p.path(rect_d(cx - b.sw + 5, sh + 6, 2 * b.sw - 10, 18, (11, 11, 3, 3)), shade(col, -.15))
    p.path(rect_d(cx - 15, sh + 36, 30, 22, 5), shade(col, .1))
    p.stroke("M%s,%s L%s,%s" % (f(cx - 12), f(sh + 41), f(cx + 12), f(sh + 41)), "#55595f", 1.6)
    p.stroke(arc_d(cx, sh + 6, 8, 6, 180, 360), shade(col, -.35), 3)


def _pack_side(p, b, col):
    cx, sh = b.cx, b.sh
    k, F, Bk = _side_k(b)
    d = rect_d(cx - Bk - 16, sh + 4, 22, 60, 9)
    p.path(d, col)
    p.path(rect_d(cx - Bk - 20, sh + 30, 10, 26, 4), shade(col, .1))


def _straps_side(p, b, col):
    cx, sh = b.cx, b.sh
    k, F, Bk = _side_k(b)
    p.tube(smooth([(cx - 6, sh - 1), (cx + F - 4, sh + 8), (cx + 2, sh + 34)], closed=False), col, 5)


def _tie_side(p, b, col):
    cx, sh = b.cx, b.sh
    k, F, Bk = _side_k(b)
    p.path(poly([(cx + F - 3, sh + 4), (cx + F + 1, sh + 6), (cx + F + 3, sh + 40), (cx + F, sh + 44)]), col)


def _cap_back(p, b, col, brim=None, peak="front"):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    p.path(smooth([(cx - rx - 2, cy - 4, 0), (cx - rx, cy - 16), (cx, cy - ry - 7), (cx + rx, cy - 16), (cx + rx + 2, cy - 4, 0)], t=.9), col)
    p.path(smooth([(cx - 6, cy - 4), (cx, cy - 10), (cx + 6, cy - 4)]), shade(col, -.3), width=2)
    p.circle(cx, cy - ry - 6, 2, shade(col, -.2), line=False)


def _cap_side(p, b, col, brim=None, peak="front"):
    hx, cy, rx, ry = b.hcx, b.cy, b.rx, b.ry
    p.path(smooth([(hx - rx - 2, cy - 3, 0), (hx - rx - 1, cy - 14), (hx - 2, cy - ry - 7), (hx + rx - 2, cy - ry + 2), (hx + rx + 1, cy - 9, 0)], t=.9), col)
    p.path(smooth([(hx + rx - 3, cy - 11), (hx + rx + 13, cy - 8.5), (hx + rx + 12, cy - 5.5), (hx + rx - 3, cy - 7)], t=.6), brim or shade(col, -.3))


def _flat_cap_side(p, b, col):
    hx, cy, rx, ry = b.hcx, b.cy, b.rx, b.ry
    p.path(smooth([(hx - rx - 2, cy - 5, 0), (hx - rx, cy - 15), (hx - 6, cy - ry - 4), (hx + rx + 2, cy - ry + 2), (hx + rx + 9, cy - 8, 0), (hx + rx - 2, cy - 8)], t=.85), col)


def _toque_side(p, b, col="#fbfbf8"):
    hx, cy, rx, ry = b.hcx, b.cy, b.rx, b.ry
    p.path(smooth([(hx - rx + 1, cy - 12, 0), (hx - rx - 5, cy - ry - 16), (hx - 4, cy - ry - 27), (hx + rx + 5, cy - ry - 17), (hx + rx - 1, cy - 12, 0)]), col, line="#a7aeb0")
    for dx in (-6, 2): p.stroke("M%s,%s L%s,%s" % (f(hx + dx), f(cy - 14), f(hx + dx * 1.3), f(cy - ry - 16)), "#c9cfd0", 1.5)
    p.path(rect_d(hx - rx - 1, cy - 19, 2 * rx + 2, 10, 2), col, line="#a7aeb0")


def _hard_hat_side(p, b, col):
    hx, cy, rx, ry = b.hcx, b.cy, b.rx, b.ry
    dome = smooth([(hx - rx - 2, cy - 9, 0), (hx - rx - 1, cy - 20), (hx - 1, cy - ry - 10), (hx + rx + 1, cy - 19), (hx + rx + 2, cy - 9, 0)], t=.9)
    p.path(dome, col)
    p.path(rect_d(hx - rx - 6, cy - 12, 2 * rx + 18, 6, 3), shade(col, -.08))


def _peaked_cap_back(p, b, col, band=None, star=False):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    p.path(smooth([(cx - rx - 1, cy - 12, 0), (cx - rx - 7, cy - ry - 8), (cx, cy - ry - 12), (cx + rx + 7, cy - ry - 8), (cx + rx + 1, cy - 12, 0)], t=.9), col)
    p.path(rect_d(cx - rx - 1, cy - 19, 2 * rx + 2, 8, 1), band or shade(col, -.3))


def _peaked_cap_side(p, b, col, band=None, star=False):
    hx, cy, rx, ry = b.hcx, b.cy, b.rx, b.ry
    p.path(smooth([(hx - rx, cy - 12, 0), (hx - rx - 4, cy - ry - 9), (hx + rx + 4, cy - ry - 11), (hx + rx + 1, cy - 12, 0)], t=.9), col)
    p.path(rect_d(hx - rx, cy - 19, 2 * rx + 1, 8, 1), band or shade(col, -.3))
    p.path(smooth([(hx + rx - 2, cy - 13), (hx + rx + 11, cy - 9), (hx + rx + 9, cy - 6), (hx + rx - 2, cy - 9)], t=.6), "#1d1f24")


def _paper_cap_side(p, b, col="#fbfbf8", band=None):
    hx, cy, rx, ry = b.hcx, b.cy, b.rx, b.ry
    p.path(poly([(hx - rx - 1, cy - 10), (hx - rx + 3, cy - ry - 8), (hx + rx - 3, cy - ry - 8), (hx + rx + 1, cy - 10)]), col, line="#9aa3a6")
    if band: p.path(rect_d(hx - rx - .5, cy - 15, 2 * rx + 1, 5, 1), band, line=outline(band), width=1.5)


def _headset_back(p, b, col="#d3dadd"):
    cx, cy, rx, ry = b.cx, b.cy, b.rx, b.ry
    p.tube(arc_d(cx, cy - 2, rx + 3, ry + 5, 180, 360), col, 3.5, width=1.8)
    p.path(rect_d(cx - rx - 6, cy - 4, 9, 13, 4), col)


def _headset_side(p, b, col="#d3dadd"):
    hx, cy, rx, ry = b.hcx, b.cy, b.rx, b.ry
    p.tube(arc_d(hx - 3, cy - 3, 11, ry + 3, 205, 335), col, 3.5, width=1.8)
    p.path(oval_d(hx - 3, cy + 3, 6, 7.5), col)
    p.tube("M%s,%s Q%s,%s %s,%s" % (f(hx - 1), f(cy + 7), f(hx + 6), f(cy + 14), f(hx + rx - 3), f(cy + 12)), col, 2.6, width=1.5)
    p.circle(hx + rx - 3, cy + 12, 3, MINT)


def _headphones_side(p, b, col="#e2483a", band="#2c3236"):
    hx, cy, rx, ry = b.hcx, b.cy, b.rx, b.ry
    p.tube(arc_d(hx - 2, cy - 2, 9, ry + 7, 200, 340), band, 4)
    p.path(oval_d(hx - 3, cy + 2, 8, 10), col)


def _same_back(name):
    fn = globals()[name]
    return lambda p, b, *a, **k: fn.__wrapped__(p, b, *a, **k)


for _n in ("toque", "hard_hat", "paper_cap", "headphones", "flat_cap"): ALT[(_n, "back")] = _same_back(_n)
for _n, _f in [("apron", _apron_back), ("hivis", _hivis_back), ("tool_belt", _belt_back), ("scarf", _scarf_back),
               ("backpack_back", _pack_back), ("cap", _cap_back), ("peaked_cap", _peaked_cap_back), ("headset", _headset_back)]:
    ALT[(_n, "back")] = _f
for _n, _f in [("apron", _apron_side), ("hivis", _hivis_side), ("tool_belt", _belt_side), ("scarf", _scarf_side),
               ("backpack_back", _pack_side), ("backpack_straps", _straps_side), ("tie", _tie_side), ("cap", _cap_side),
               ("flat_cap", _flat_cap_side), ("toque", _toque_side), ("hard_hat", _hard_hat_side), ("peaked_cap", _peaked_cap_side),
               ("paper_cap", _paper_cap_side), ("headset", _headset_side), ("headphones", _headphones_side)]:
    ALT[(_n, "side")] = _f


# ---- the sheet --------------------------------------------------------------------------------------------------------
def walk_sheet(fn, title):
    """the 4 x 3 walk sheet of one picture function (rows front, back, side; columns phases 0..3), as an SVG string"""
    global VIEW, PHASE
    from core import Pic, _esc
    p = Pic(title)
    try:
        for r, view in enumerate(("front", "back", "side")):
            for c in range(4):
                VIEW, PHASE = view, c
                p.raw('<g transform="translate(%d %d)">' % (c * 256, r * 256))
                fn(p)
                p.raw("</g>")
    finally:
        VIEW, PHASE = "front", None
        _STATE["mirror"] = _STATE["nohand"] = False
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1024 768" width="1024" height="768">'
            "<title>%s walk</title><defs>%s</defs>%s</svg>\n" % (_esc(title), "".join(p.defs), "".join(p.out)))
