# THE QUADRIGA as a kit (2026-12-22, from the Brandenburg Gate's -- Schadow's copper quadriga -- and the Mausoleum's
# marble one, which drew the same team by hand): four horses abreast, the two outer ones turned a little out (the team
# fans as it pulls), each the riderless `components/equestrian` horse with a fuller barrel and a heavier, arched neck
# over it (draught horses, not the riding horse); the CHARIOT behind them -- a two-wheeled car rounded and raised at
# its front, the axle, the draught POLE forward between the inner pair to the YOKE over their withers -- and the
# figure in it (a `statue` marker: Victoria, a charioteer, a king). Optionally a STANDARD held up beside the figure:
# its staff, a wreath with a cross in it, an eagle on top (the Brandenburg Gate's since Schinkel, 1814).
# Frame: the team faces +z (turned by `yaw`), the horses' hooves on y; S the horses' size (1: 1.6 m at the withers).
import math
from kit import r4, at
from statuary import statue, FACE_PZ

# (the component's parts but its forelegs and ears, which are drawn here: stouter forelegs, one lifted -- the right on
#  the 1st and 3rd horse, the left on the 2nd and 4th, so the team walks out of step -- and shorter ears: the component's
#  long pricked ones read as a deer's at this size)
HORSE = ["hindleg right", "hindleg left", "body", "neck", "head", "mane", "tail"]
# (equestrian.json's forelegs in units of S: (s up, v forward, a across, b fore-and-aft) from the hoof; u is +-.15 a side)
LIFTED = [(.34, .74, .04, .045), (.42, .67, .035, .04), (.56, .6, .04, .05), (.68, .56, .055, .065), (.9, .52, .08, .1), (1.08, .5, .1, .13), (1.2, .5, .11, .15)]
PLANTED = [(0, .55, .05, .055), (.06, .55, .035, .04), (.3, .54, .035, .04), (.48, .53, .05, .055), (.7, .52, .055, .065), (.9, .52, .08, .1), (1.08, .5, .1, .13), (1.2, .5, .11, .15)]
THICK = 1.4                                  # (the cannon and forearm made a draught horse's: the component's are a riding horse's)


def quadriga(D, prefix, x, y, z, *, S=1.65, yaw=0.0, spacing=1.03, fan=.1, material="copper", figure=None, standard=None, about=True,
             head=None, wheel=None, axle=-1.3, fine=False):
    """the quadriga on (x, y, z): the four horses' middles on the line through it,
    `spacing` * S apart (inner pair at +-spacing/2), the outer pair turned `fan` radians outward and set a little back;
    the chariot behind. `head="draught"` (2026-12-22, the Mausoleum's): the component's long head, neck and mane replaced by
    a short deep wedge of a head carried low and tucked (the muzzle near vertical, about 0.6 of the neck's length), a thick
    arched neck, a cropped upright mane and a BRIDLE (noseband, cheek straps) -- after the British Museum's horse (1857,1220.238);
    `wheel`: the wheels' radius in metres (default .5 S; the Mausoleum's wheel was about 2.3 m across), `axle`: the axle's
    place behind the team's middle (in S). `fine` (2026-12-22, the Mausoleum's polish): SPOKED wheels (a rim of four arcs, six
    spokes, a hub) instead of solid discs, the car as a floor with a low curved BREASTWORK (about 1 m, rounded at its front,
    open behind), stouter forearms and gaskins and the hooves a little flared. Without them the team is drawn as before (the Brandenburg Gate's). `figure`: statue() keyword arguments for the figure in the car (None: none); `standard`:
    {"h": the staff's top over the car floor} -- a staff with wreath, cross and eagle at the figure's right (`u` across, `w` along, from the car's middle).
    `material`: the statue stone the figure is in unless it says (statues.js / shell.js STONES: "copper" -- verdigris, as the
    team's finish should be -- "bronze", "marble"...); the team and car take their colour from the building's finish.
    Returns {"floor": the car floor's height, "car": (x, z) of the car's middle, "figure": its feet (x, y, z) or None,
    "top": the standard's top (None without one)}"""
    p = prefix
    A = D.add
    c, s = math.cos(yaw), math.sin(yaw)
    P = lambda u, v, w, a=0.0: at(x + u * c + w * s, y + v, z - u * s + w * c, yaw + a)    # local (u across, v up, w forward)
    sp = spacing * S
    # (a placement's yaw turns the forward +z toward +x: the outer horse at -u turned out faces a little to -x, a negative yaw)
    team = [(-1.5 * sp, -.12 * S, -fan), (-.5 * sp, 0, 0), (.5 * sp, 0, 0), (1.5 * sp, -.12 * S, fan)]
    QAT = [P(u, 0, w, a) for u, w, a in team]
    dr = head == "draught"
    sec = lambda s_, u, v, a, b: {"s": r4(s_ * S), "u": r4(u * S), "v": r4(v * S), "a": r4(a * S), "b": r4(b * S)}
    if fine:                                                 # (the hind legs drawn here, before the body they carry: gaskins stouter, hooves flared)
        HIND = [(0, -.7, .05, .055), (.06, -.7, .035, .04), (.36, -.74, .035, .045), (.54, -.8, .05, .07), (.74, -.74, .07, .11), (1.0, -.66, .12, .19), (1.2, -.62, .14, .22)]
        kh = lambda s_: 1.25 if s_ == 0 else (1.3 if .7 < s_ < 1.1 else 1.0)
        for sg, k in ((1, "right"), (-1, "left")):
            A(p + "hindlegs " + k, {"type": "loft", "axis": "y", "sides": 10, "smooth": 2, "at": QAT,
                                    "sections": [{**sec(s_, sg * (.15 if s_ < .7 else .16), v, a * kh(s_), b * kh(s_)), "n": 2.0} for s_, v, a, b in HIND]},
              about="the hind legs, the gaskins stout, the hooves flared" if about and sg > 0 else None)
    A(p + "horses", {"type": "component", "use": "components/equestrian", "params": {"S": S}, "build": [h for h in HORSE if not (dr and h in ("neck", "head", "mane")) and not (fine and h.startswith("hindleg"))], "at": QAT},
      about="the TEAM: four horses abreast (components/equestrian, riderless), the outer pair turned out" if about else None)
    sec = lambda s_, u, v, a, b: {"s": r4(s_ * S), "u": r4(u * S), "v": r4(v * S), "a": r4(a * S), "b": r4(b * S)}
    A(p + "barrels", {"type": "loft", "axis": "z", "sides": 18, "smooth": 2, "at": QAT,
                      "sections": [sec(-.86, 0, 1.24, .22, .22), sec(-.62, 0, 1.24, .4, .38), sec(-.3, 0, 1.18, .42, .42), sec(.05, 0, 1.17, .42, .43),
                                   sec(.38, 0, 1.24, .4, .43), sec(.62, 0, 1.3, .32, .38), sec(.76, 0, 1.33, .16, .22)]},
      about="their full barrels and deep chests (draught horses)" if about else None)
    if not dr:
        A(p + "necks", {"type": "loft", "axis": "y", "sides": 14, "smooth": 1, "at": QAT,
                        "sections": [sec(1.2, 0, .54, .26, .38), sec(1.45, 0, .68, .21, .3), sec(1.7, 0, .8, .16, .22), sec(1.92, 0, .9, .12, .16), sec(2.04, 0, .95, .1, .12)]},
          about="their heavy arched necks" if about else None)
    else:
        A(p + "necks", {"type": "loft", "axis": "y", "sides": 14, "smooth": 1, "at": QAT,
                        "sections": [sec(1.12, 0, .5, .25, .38), sec(1.4, 0, .63, .21, .31), sec(1.65, 0, .76, .17, .25), sec(1.88, 0, .86, .14, .2), sec(2.06, 0, .93, .11, .15)]},
          about="their thick arched necks" if about else None)
        hs = lambda s_, v, a, b: {**sec(s_, 0, v, a, b), "n": 2.4}
        A(p + "heads", {"type": "loft", "axis": "y", "sides": 12, "smooth": 1, "at": QAT,
                        "sections": [hs(1.5, 1.2, .06, .08), hs(1.56, 1.2, .09, .115), hs(1.7, 1.15, .1, .14), hs(1.86, 1.08, .115, .18), hs(1.98, 1.01, .115, .18), hs(2.1, .96, .09, .12)]},
          about="their heads: short deep wedges carried low and tucked, the muzzle near vertical (the BM's horse)" if about else None)
        A(p + "manes", {"type": "loft", "axis": "y", "sides": 6, "smooth": 1, "at": QAT,
                        "sections": [sec(1.3, 0, .24, .03, .07), sec(1.6, 0, .44, .035, .075), sec(1.88, 0, .64, .03, .07), sec(2.12, 0, .82, .025, .05)]},
          about="the manes cropped short and upright" if about else None)
        A(p + "nosebands", {"type": "loft", "axis": "y", "sides": 12, "at": QAT, "sections": [sec(1.62, 0, 1.18, .1, .13), sec(1.68, 0, 1.165, .102, .135)]},
          about="the BRIDLE: a noseband and cheek straps up to the poll" if about else None)
        for sg, k in ((1, ""), (-1, " 2")):
            A(p + "cheek straps" + k, {"type": "loft", "axis": "y", "sides": 5, "at": QAT,
                                       "sections": [sec(1.64, sg * .095, 1.17, .014, .022), sec(1.85, sg * .112, 1.07, .014, .022), sec(2.06, sg * .085, .97, .014, .022)]})
    # the FORELEGS, stouter, one lifted on each horse and alternating along the team; short EARS
    def leg(rows, side):
        k = lambda s_: (THICK if s_ < .9 else 1.0) * ((1.25 if s_ == rows[0][0] else (1.2 if .66 < s_ < 1.1 else 1.0)) if fine else 1.0)
        return {"type": "loft", "axis": "y", "sides": 10, "smooth": 2,
                "sections": [{"s": r4(s_ * S), "u": r4(side * (.15 if s_ < .9 else .16) * S), "v": r4(v * S), "a": r4(a * k(s_) * S), "b": r4(b * k(s_) * S), "n": 2.0}
                             for s_, v, a, b in rows]}
    odd, even = QAT[0::2], QAT[1::2]
    A(p + "forelegs lifted", {**leg(LIFTED, 1), "at": odd}, about="the forelegs, a draught horse's, one lifted: the team walks" if about else None)
    A(p + "forelegs planted", {**leg(PLANTED, -1), "at": odd})
    A(p + "forelegs lifted 2", {**leg(LIFTED, -1), "at": even})
    A(p + "forelegs planted 2", {**leg(PLANTED, 1), "at": even})
    eu, ev = (.04, -.06) if dr else (0.0, 0.0)          # (the draught head's poll: the ears on it)
    ear = lambda sg: {"type": "loft", "axis": "x", "sides": 8, "smooth": 1, "at": QAT,
                      "sections": [{"s": r4(sg * .05 * S), "u": r4((.9 + eu) * S), "v": r4((2.16 + ev) * S), "a": r4(.03 * S), "b": r4(.022 * S)},
                                   {"s": r4(sg * .075 * S), "u": r4((.89 + eu) * S), "v": r4((2.2 + ev) * S), "a": r4(.022 * S), "b": r4(.014 * S)},
                                   {"s": r4(sg * .09 * S), "u": r4((.885 + eu) * S), "v": r4((2.225 + ev) * S), "a": r4(.006 * S), "b": r4(.004 * S)}][::sg]}
    A(p + "ears", ear(1), about="short ears, laid half back" if about else None)
    A(p + "ears left", ear(-1))
    # the YOKE over the inner pair's withers, the POLE back from it to the car
    yy, yz = 1.62 * S, .62 * S
    A(p + "yoke", {"type": "box", "width": r4(2.2 * sp), "length": r4(.09 * S), "height": r4(.09 * S), "at": [P(0, yy, yz)]},
      about="the yoke across the horses' withers" if about else None)
    # the CAR: its axle at w = -1.25 S (behind the hindquarters), the floor low, the front raised and rounded
    wc = axle * S
    wr = wheel or .5 * S                                     # the wheels' radius
    fl = wr * .95                                            # the car's floor
    old_car = wheel is None and axle == -1.3                 # (the Brandenburg Gate's, as it was drawn; else the axle first, its ends in the wheels' middles, carrying the car)
    if not old_car and not fine:
        A(p + "axle", {"type": "box", "width": r4(1.24 * S), "length": r4(.1 * S), "height": r4(.1 * S), "at": [P(0, wr - .05 * S, wc)]})
    if fine:
        # the WHEELS: each a rim of four arcs (the wreath's way: two along w over and under, two up the front and back), six
        # spokes through the hub, the hub; drawn about the wheel's own middle and set at both ends of the axle
        R, tr, tw = wr - .05 * S, .05 * S, .045 * S
        q = R * .7071
        WAT = [P(sg * .62 * S, 0, wc) for sg in (-1, 1)]
        arc = lambda sg: [{"s": r4(t), "u": 0, "v": r4(wr + sg * math.sqrt(R * R - t * t)), "a": r4(tw), "b": r4(tr * R / math.sqrt(R * R - t * t))}
                          for t in [q * (k / 3 - 1) for k in range(7)]]
        side = lambda sg: [{"s": r4(wr + t), "u": 0, "v": r4(sg * math.sqrt(R * R - t * t)), "a": r4(tw), "b": r4(tr * R / math.sqrt(R * R - t * t))}
                           for t in [q * (k / 3 - 1) for k in range(7)]]
        A(p + "wheel rims", {"type": "loft", "axis": "z", "sides": 8, "smooth": 1, "at": WAT, "sections": arc(-1)},
          about="the two WHEELS, spoked: rim, six spokes, hub" if about else None)
        A(p + "wheel rims 2", {"type": "loft", "axis": "y", "sides": 8, "smooth": 1, "at": WAT, "sections": side(1)})
        A(p + "wheel rims 3", {"type": "loft", "axis": "y", "sides": 8, "smooth": 1, "at": WAT, "sections": side(-1)})
        A(p + "wheel rims 4", {"type": "loft", "axis": "z", "sides": 8, "smooth": 1, "at": WAT, "sections": arc(1)})
        sr, sn, cs = .025 * S, math.sin(math.radians(60)), math.cos(math.radians(60))
        for k, (dv, dw) in enumerate(((1.0, 0.0), (sn, cs), (sn, -cs))):
            A(p + f"wheel spokes {k + 1}", {"type": "loft", "axis": "y", "sides": 6, "at": WAT,
                                            "sections": [{"s": r4(wr - R * dv), "u": 0, "v": r4(-R * dw), "a": r4(sr), "b": r4(sr)},
                                                         {"s": r4(wr + R * dv), "u": 0, "v": r4(R * dw), "a": r4(sr), "b": r4(sr)}]})
        A(p + "wheel hubs", {"type": "loft", "axis": "x", "sides": 10, "at": WAT,
                             "sections": [{"s": r4(-.09 * S), "v": r4(wr), "a": r4(.09 * S), "b": r4(.09 * S)}, {"s": r4(.09 * S), "v": r4(wr), "a": r4(.09 * S), "b": r4(.09 * S)}]})
        A(p + "axle", {"type": "box", "width": r4(1.24 * S), "length": r4(.1 * S), "height": r4(.1 * S), "at": [P(0, wr - .05 * S, wc)]})
        # the CAR: a floor on the axle, a low BREASTWORK round its front and sides (about 1 m), rounded at the front, open behind
        A(p + "car", {"type": "loft", "axis": "z", "sides": 12, "smooth": 1, "at": [P(0, 0, wc)],
                      "sections": [{"s": r4(-.42 * S), "v": r4(wr + .05 * S), "a": r4(.5 * S), "b": r4(.05 * S), "n": 4.0},
                                   {"s": r4(.3 * S), "v": r4(wr + .05 * S), "a": r4(.52 * S), "b": r4(.05 * S), "n": 4.0},
                                   {"s": r4(.5 * S), "v": r4(wr + .05 * S), "a": r4(.3 * S), "b": r4(.05 * S), "n": 2.5}]},
          about="the CHARIOT: its floor on the axle" if about else None)
        bh, bt = 1.0, .04 * S                                 # the breastwork's height (m) and thickness
        U = [(-.5, -.4), (-.5, .2), (-.34, .44), (0, .52), (.34, .44), (.5, .2), (.5, -.4)]
        yb = wr + .08 * S
        for k in range(len(U) - 1):
            (u1, w1), (u2, w2) = U[k], U[k + 1]
            du, dw = (u2 - u1) * S, (w2 - w1) * S
            a = math.atan2(-dw, du)
            A(p + f"breastwork {k + 1}", {"type": "box", "width": r4(math.hypot(du, dw) + bt), "length": r4(bt), "height": r4(bh),
                                          "at": [P((u1 + u2) / 2 * S, yb, wc + (w1 + w2) / 2 * S, a)]},
              about="its low BREASTWORK, curved round the front" if about and k == 0 else None)
        A(p + "breastwork rail", {"type": "loft", "axis": "z", "sides": 10, "smooth": 1, "at": [P(0, 0, wc)],
                                  "sections": [{"s": r4(.38 * S), "v": r4(yb + bh), "a": r4(.48 * S), "b": r4(.03 * S), "n": 2.0},
                                               {"s": r4(.5 * S), "v": r4(yb + bh), "a": r4(.36 * S), "b": r4(.03 * S), "n": 2.0}]})
        fl = wr + .1 * S                                     # (the figures stand on the floor)
    else:
        A(p + "car", {"type": "loft", "axis": "z", "sides": 14, "smooth": 1, "at": [P(0, 0, wc)],
                      "sections": [{"s": r4(-.42 * S), "v": r4(fl + .32 * S), "a": r4(.5 * S), "b": r4(.32 * S), "n": 3.0},
                                   {"s": r4(.1 * S), "v": r4(fl + .4 * S), "a": r4(.52 * S), "b": r4(.4 * S), "n": 3.0},
                                   {"s": r4(.42 * S), "v": r4(fl + .62 * S), "a": r4(.4 * S), "b": r4(.62 * S), "n": 2.6},
                                   {"s": r4(.52 * S), "v": r4(fl + .7 * S), "a": r4(.22 * S), "b": r4(.5 * S), "n": 2.2}]},
          about="the CHARIOT's car, low behind, its front raised and rounded" if about else None)
        for k, sg in ((0, -1), (1, 1)):
            u0 = sg * .62 * S
            A(p + ("wheel left" if sg < 0 else "wheel right"), {"type": "loft", "axis": "x", "sides": 20, "at": [P(0, 0, wc)],
                                                                "sections": [{"s": r4(u0 - .06 * S), "v": r4(wr), "a": r4(wr), "b": r4(wr)},
                                                                             {"s": r4(u0 + .06 * S), "v": r4(wr), "a": r4(wr), "b": r4(wr)}]},
              about="the two wheels" if about and k == 0 else None)
    if old_car:
        A(p + "axle", {"type": "box", "width": r4(1.4 * S), "length": r4(.1 * S), "height": r4(.1 * S), "at": [P(0, wr - .05 * S, wc)]})
    if not old_car and not fine:                             # (built in the order they bear: the wheels, the axle on them, the car on it)
        for n in (p + "axle", p + "car"): D.build.remove(n)
        i = D.build.index(p + "wheel right") + 1
        D.build[i:i] = [p + "axle", p + "car"]
    pr = .045 * S
    A(p + "pole", {"type": "loft", "axis": "z", "sides": 6, "at": [P(0, 0, 0)],
                   "sections": [{"s": r4(wc + (.42 if fine else .4) * S), "v": r4(fl - .02 * S if fine else fl + .32 * S), "a": r4(pr), "b": r4(pr)}, {"s": r4(yz), "v": r4(yy + .02 * S), "a": r4(pr), "b": r4(pr)}]},
      about="the draught POLE, rising from the car's front to the yoke" if about else None)
    out = {"floor": y + fl, "car": (P(0, 0, wc)[0], P(0, 0, wc)[2]), "figure": None, "top": None}
    if figure:
        f = dict(figure)
        f.setdefault("face", FACE_PZ + yaw)
        f.setdefault("stone", material)
        fx, _, fz, _ = P(0, 0, wc - .05 * S)
        A(p + "figure", statue((fx, y + fl, fz), **f), about="the FIGURE in the car" if about else None)
        out["figure"] = (fx, y + fl, fz)
    if standard:
        h = standard["h"]
        su = standard.get("u", -.55 * S)          # (the figure faces +z: her right hand is at -x)
        sw = wc + standard.get("w", .2 * S)
        st = .07 * S
        A(p + "staff", {"type": "box", "width": r4(st), "length": r4(st), "height": r4(h), "at": [P(su, fl, sw)]},
          about="the STANDARD's staff" if about else None)
        yt = fl + h                              # the staff's top: the wreath's foot
        R, tr = .27 * S, .045 * S                # the WREATH: its radius to the tube's middle, the tube's
        yc = yt + R                              # its middle
        q = R * .7071
        arc = lambda sg: [{"s": r4(t), "u": 0, "v": r4(sg * math.sqrt(R * R - t * t)), "a": r4(tr), "b": r4(tr * R / math.sqrt(R * R - t * t))}
                          for t in [q * (k / 3 - 1) for k in range(7)]]
        side = lambda sg: [{"s": r4(t), "u": r4(sg * math.sqrt(R * R - t * t)), "v": 0, "a": r4(tr * R / math.sqrt(R * R - t * t)), "b": r4(tr)}
                           for t in [q * (k / 3 - 1) for k in range(7)]]
        A(p + "wreath", {"type": "loft", "axis": "x", "sides": 8, "smooth": 1, "at": [P(su, yc, sw)], "sections": arc(-1)},
          about="the oak WREATH, a ring on the staff's top (its foot first, the sides, the top on them)" if about else None)
        A(p + "wreath side", {"type": "loft", "axis": "y", "sides": 8, "smooth": 1, "at": [P(su, yc, sw)], "sections": side(1)})
        A(p + "wreath side 2", {"type": "loft", "axis": "y", "sides": 8, "smooth": 1, "at": [P(su, yc, sw)], "sections": side(-1)})
        A(p + "wreath top", {"type": "loft", "axis": "x", "sides": 8, "smooth": 1, "at": [P(su, yc, sw)], "sections": arc(1)})
        # the IRON CROSS inside it: four arms flaring from the middle (pattee), a hair's breadth in from the ring
        L, w0, w1, th = R - tr * .6, .05 * S, .13 * S, .025 * S
        A(p + "cross", {"type": "loft", "axis": "x", "sides": 8, "at": [P(su, yc, sw)],
                        "sections": [{"s": r4(-L), "v": 0, "a": r4(th), "b": r4(w1), "n": 6.0}, {"s": 0, "v": 0, "a": r4(th), "b": r4(w0), "n": 6.0},
                                     {"s": r4(L), "v": 0, "a": r4(th), "b": r4(w1), "n": 6.0}]},
          about="the IRON CROSS in the wreath, its arms flaring (pattee)" if about else None)
        A(p + "cross upright", {"type": "loft", "axis": "y", "sides": 8, "at": [P(su, yc, sw)],
                                "sections": [{"s": r4(-L), "u": 0, "a": r4(w1), "b": r4(th), "n": 6.0}, {"s": 0, "u": 0, "a": r4(w0), "b": r4(th), "n": 6.0},
                                             {"s": r4(L), "u": 0, "a": r4(w1), "b": r4(th), "n": 6.0}]})
        # the EAGLE standing on the wreath, its wings spread and raised
        ye = yc + R + tr * .5
        A(p + "eagle", {"type": "loft", "axis": "y", "sides": 10, "smooth": 1, "at": [P(su, ye, sw)],
                        "sections": [{"s": 0, "a": r4(.05 * S), "b": r4(.05 * S)}, {"s": r4(.1 * S), "a": r4(.09 * S), "b": r4(.08 * S)},
                                     {"s": r4(.24 * S), "a": r4(.07 * S), "b": r4(.065 * S)}, {"s": r4(.3 * S), "a": r4(.035 * S), "b": r4(.04 * S)},
                                     {"s": r4(.36 * S), "v": r4(.02 * S), "a": r4(.045 * S), "b": r4(.05 * S)}, {"s": r4(.42 * S), "v": r4(.03 * S), "a": r4(.02 * S), "b": r4(.03 * S)}]},
          about="the EAGLE on the wreath, its wings spread" if about else None)
        wing = lambda sg: {"type": "loft", "axis": "x", "sides": 8, "smooth": 1, "at": [P(su, ye, sw)],
                           "sections": [{"s": r4(sg * .04 * S), "u": 0, "v": r4(.18 * S), "a": r4(.02 * S), "b": r4(.08 * S)},
                                        {"s": r4(sg * .22 * S), "u": r4(-.02 * S), "v": r4(.28 * S), "a": r4(.015 * S), "b": r4(.1 * S)},
                                        {"s": r4(sg * .4 * S), "u": r4(-.04 * S), "v": r4(.42 * S), "a": r4(.012 * S), "b": r4(.08 * S)},
                                        {"s": r4(sg * .5 * S), "u": r4(-.05 * S), "v": r4(.52 * S), "a": r4(.006 * S), "b": r4(.03 * S)}][::sg]}
        A(p + "eagle wings", wing(1))
        A(p + "eagle wings 2", wing(-1))
        out["top"] = y + ye + .52 * S
    return out
