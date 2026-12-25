# RAJPUT PARTS (2026-12-22, written for the Hawa Mahal; for any Rajput or late Mughal front -- the City Palace, Amber,
# the havelis of Shekhawati): the pieces such a front is made of, each a set of INSTANCED parts placed by a list of
# placements [x, y, z, yaw] on a wall's face (y its foot, +z out of the wall at yaw 0), so a hundred bays cost one
# definition each.
#   semi_oct(w, d, fw)        the plan of a bay window: half an octagon standing out d from the wall, w wide at it
#   jharokha(add, name, ...)  a JHAROKHA: the bay window on its bracket, its sill, the latticed body (the finish draws
#                             the jali on it: rule `panels/jali` on `name`), its chhajja, and a cap -- "dome" (a little
#                             ribbed onion), "bangaldar" (the curved Bengal roof) or None -- and the finial on it
#   bangaldar(L, d, h)        the BANGALDAR roof as a loft: a hood curving down to both ends and to front and back
#   finials(add, name, ...)   brass-coloured spikes with a ball, instanced
#   chhatri(add, name, ...)   the domed kiosk: components/chhatri, as a roof ornament (floor 0) unless told
# The finish: rules by these names (name, name + " bracket"/" sill"/" eave"/" cap"/" finial").
import math
from kit import r4
from shapes import onion_height


def semi_oct(w, d, fw=None):
    """a bay's plan: back corners on the wall (z 0) w apart, the front face 2*fw wide at z = d; wound as prisms want
    (clockwise seen from above in x, z)"""
    fw = w * .3 if fw is None else fw
    return [[r4(-w / 2), 0.0], [r4(-fw), r4(d)], [r4(fw), r4(d)], [r4(w / 2), 0.0]]


def _off(p, dx, dy, dz):
    """placement p moved by (dx, dy, dz) in its own frame (local +z out of the wall)"""
    c, s = math.cos(p[3]), math.sin(p[3])
    return [r4(p[0] + dx * c + dz * s), r4(p[1] + dy), r4(p[2] - dx * s + dz * c), r4(p[3])]


def bangaldar(L, d, h, n=2.4, sections=7):
    """THE BANGALDAR ROOF (do-chala, the Bengal hut's curved thatch done in stone): L long (along x), d deep, h high at
    the middle of its ridge, the ridge and the eaves curving down to both ends; a half loft standing on its placement"""
    secs = []
    for i in range(sections):
        t = -1 + 2 * i / (sections - 1)
        f = (1 - t * t) ** .7 * .88 + .12                                # (the ridge's curve, drooping to the ends)
        secs.append({"s": r4(t * L / 2), "u": 0, "v": 0, "a": r4(d / 2), "b": r4(h * f), "n": n})
    return {"type": "loft", "axis": "x", "sides": 10, "half": True, "smooth": 1, "sections": secs}


def finials(add, name, places, h=.4, about=None):
    """a finial (kalasha) on each place: a spike h tall and a ball at two fifths"""
    d = {"type": "column", "radius": r4(max(.025, h * .07)), "height": r4(h), "sides": 6, "taper": .25, "at": places}
    if about: d["_about"] = about
    add(name, d)
    add(name + " ball", {"type": "column", "radius": r4(h * .16), "height": r4(h * .2), "sides": 8, "taper": .5,
                         "at": [[p[0], r4(p[1] + h * .3), p[2], p[3]] for p in places]})


def cap_height(w, cap="dome", cap_k=.36):
    """how tall a jharokha's cap stands over its chhajja"""
    return onion_height(w * cap_k, 1.18, .4) if cap == "dome" else w * cap_k if cap == "bangaldar" else 0.0


def jharokha(add, name, places, w=1.4, d=.6, h=2.0, cap="dome", bracket=.3, fw=None, finial=.25, lights=True, cap_k=.36, frames=True, about=None):
    """JHAROKHAS at `places` (each [x, y, z, yaw] on the wall's face at the bracket's foot): bracket, sill, the body h
    tall, its LIGHTS (latticed panels on its three outer faces: `name + " lights"` the front, `" side lights"` the
    slants -- the finish draws the jali on them), the chhajja, a cap ("dome" | "bangaldar" | None, cap_k * w its radius
    or height) and a finial on it; `frames`: a white surround behind each light. Returns the cap's top (with the finial) over y."""
    P = places; fw = w * .3 if fw is None else fw
    add(name + " bracket", {"type": "prism", "plan": {"points": semi_oct(w * .72, d * .8, fw * .6)}, "height": r4(bracket), "at": P})
    y1 = bracket
    add(name + " sill", {"type": "prism", "plan": {"points": semi_oct(w + .08, d + .07, fw + .04)}, "height": .09,
                         "at": [_off(p, 0, y1, 0) for p in P]})
    y1 += .09
    add(name, {"type": "prism", "plan": {"points": semi_oct(w, d, fw)}, "height": r4(h), "at": [_off(p, 0, y1, 0) for p in P]},
        about=about)
    if lights:
        lh, ly = h * .74, y1 + h * .1
        add(name + " lights", {"type": "box", "width": r4(2 * fw * .8), "length": .04, "height": r4(lh),
                               "at": [_off(p, 0, ly, d + .01) for p in P]})
        sx, sz = w / 2 - fw, d                                       # (a slant face: from (fw, d) back to (w/2, 0))
        sl = math.hypot(sx, sz); n = (sz / sl, sx / sl)              # (its outward normal, on the +x side)
        yaw = math.atan2(n[0], n[1])
        add(name + " side lights", {"type": "box", "width": r4(sl * .7), "length": .04, "height": r4(lh),
                                    "at": [[*_off(p, s * ((fw + w / 2) / 2 + n[0] * .01), ly, d / 2 + n[1] * .01)[:3], r4(p[3] + s * yaw)]
                                           for p in P for s in (-1, 1)]})
        if frames:
            add(name + " frames", {"type": "box", "width": r4(2 * fw * .8 + .12), "length": .02, "height": r4(lh + .12),
                                   "at": [_off(p, 0, ly - .06, d) for p in P]})
            add(name + " side frames", {"type": "box", "width": r4(sl * .7 + .1), "length": .02, "height": r4(lh + .12),
                                        "at": [[*_off(p, s * (fw + w / 2) / 2, ly - .06, d / 2)[:3], r4(p[3] + s * yaw)]
                                               for p in P for s in (-1, 1)]})
    y1 += h
    add(name + " eave", {"type": "prism", "plan": {"points": semi_oct(w + .26, d + .2, fw + .14)}, "height": .1,
                         "at": [_off(p, 0, y1, 0) for p in P]})
    y1 += .1
    top = y1
    if cap == "dome":
        a = w * cap_k
        add(name + " cap", {"type": "dome", "radius": r4(a), "thickness": 0, "sides": 12, "head": {"profile": "onion", "bulge": 1.18, "neck": .4},
                            "at": [_off(p, 0, y1, d * .42) for p in P]})
        top = y1 + onion_height(a, 1.18, .4)
    elif cap == "bangaldar":
        hb = w * cap_k
        add(name + " cap", {**bangaldar(w + .3, d + .2, hb, n=2.0), "at": [_off(p, 0, y1, (d + .2) / 2) for p in P]})
        top = y1 + hb
    if cap and finial:
        finials(add, name + " finial", [_off(p, 0, top - .03, d * .42 if cap == "dome" else (d + .2) / 2) for p in P], finial)
        top += finial
    return r4(top)


def chhatri(add, name, places, r=1.2, floor=0, about=None, **params):
    """the domed kiosk (components/chhatri), an ornament on a roof unless floor=1"""
    d = {"type": "component", "use": "components/chhatri", "params": {"r": r, "floor": floor, **params}, "at": places}
    if about: d["_about"] = about
    add(name, d)
