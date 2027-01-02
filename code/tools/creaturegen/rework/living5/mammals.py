# mammals.py (2027-01-01): the small hunters and the serval, each from its nearest kin (l5lib.py)
from l5lib import *


def bushy(d, root, R, a0, a1, rad, n=5, sway=16, **kw):
    """a mustelid's furred tail: the rig's arc and one sweep on it"""
    drop(d, "tail"); tail_arc(d, root, R, a0, a1, rad(0) * .9, rad(.8) * .8, n=n, sway=sway, speed=.7)
    tail_sweep(d, rad, m=14, **{"k": .007, "kc": .004, "hair": .15, "color": "@tail", "fleece": {"amp": .0015, "size": .007}, **kw})


@sp("mammals/stoat", "mammals/weasel")
def stoat():
    d = base("mammals/weasel", 1.3); d["shy"] = 5
    for s in shapes(d):                                    # (the weasel's own line between brown and white is laid in its metres)
        if s.get("pat") == "weasel": s["pat"] = "agouti"
    for i in ("rump", "loin", "waist", "chest"): grow(d, i, 1, 1.06, 1.06)
    ear_fin(d, 1.1, 1.1, 1.1)
    ru = shape(d, "rump")
    bushy(d, [ru["c"][0] - ru["r"][0] * .8, ru["c"][1] + ru["r"][1] * .25], .22, 1.42, 1.98, lambda t: .0072 + .003 * t ** 2 - (.0085 * ((t - .8) / .2) ** 2 if t > .8 else 0), n=4, bands=[[.6, 1, "@tip"]], bandEdge=.006)
    # the pale underside: one crisp wavy line from the lip along the throat and flank to the groin
    for i, (x, y, rx, ry, rz, rot, b) in enumerate([(.126, .049, .03, .0105, .03, -14, "head"), (.098, .047, .034, .012, .03, 14, "neck"), (.05, .034, .04, .0135, .04, 2, "body"),
                                                    (.0, .034, .046, .012, .04, 0, "body"), (-.05, .035, .044, .0105, .04, 0, "body"), (-.092, .036, .03, .008, .03, 0, "body")]):
        add(d, paint(f"pale{i}", [x, y, 0], [rx, ry, rz], "@belly", .0015, bone=b, rot=[0, 0, rot]))
    for i in ("arm", "forearm", "thigh", "shank"): over(d, i, color="@leg")
    recolor(d, body="#8a5532", muzzle="#8a5532", ear="#7c4b2c", leg="#835030", tail="#835030", paw="#7a4a2c", belly="#f1e8cf", tip="#14100e")
    white = {k: "#f3f1ea" for k in ("body", "muzzle", "ear", "leg", "tail", "paw", "belly")}
    d["coats"] = [{"name": "summer"}, {"name": "summer"}, {"name": "ermine (winter)", **white},
                  {"name": "turning (late autumn)", **{k: "#cdb79c" for k in ("body", "muzzle", "ear", "tail")}, "leg": "#f0ece2", "paw": "#f0ece2", "belly": "#f4f1e8"}]
    d["_coats"] = "COATS: summer brown over cream; the ERMINE of the winter, all white; a beast half turned. The tail's tip is black in all"
    d["variants"] = {"jill": {"scale": .84}}
    d["_about"] = ("THE STOAT, Mustela erminea (2027-01-01, " + BY + "): the weasel's larger kin of the north, 28 cm and an 11 cm tail, from the weasel at 1.3 -- chestnut "
                   "above and cream below, one crisp line between them, and what tells it from a weasel at any distance: the longer tail with its BLACK BRUSH of a tip, kept even "
                   "when the whole beast turns white in winter. That white fur with its black tips is the ERMINE of kings' mantles and heralds' shields. It bounds with its back "
                   "arched and sits upright to look about. Variant `jill`, a sixth smaller.")
    return d


@sp("mammals/marten", "mammals/polecat")
def marten():
    d = base("mammals/weasel", 2.3); d["shy"] = 9
    for s in shapes(d):
        if s.get("pat") == "weasel": s["pat"] = "agouti"; s["hair"] = .25
    slimmer(d, ("fore", "hind"), 1.15, 1.05, 1.25)
    lift(d, .05, .055)
    for i, g in (("rump", (1, 1.25, 1.2)), ("loin", (1, 1.15, 1.15)), ("waist", (1, 1.12, 1.15)), ("chest", (1, 1.15, 1.2)), ("thigh", (1.15, 1.1, 1.2)), ("neck", (1.25,))): grow(d, i, *g)
    move(d, "loin", 0, .008, 0); move(d, "rump", 0, .006, 0)
    # a fox's wedge of a face under big round ears rimmed with cream
    snout(d, 1.12, fy=.92, fz=.9); grow(d, "cranium", 1, 1.15, 1.12)
    oval_ear(d, .036, .0165, [-.2, .9, .38], [-.5, -.05, .86], color="@ear", inner="@earIn", rim=.0035, rimColor="@rim", cup=.5)
    head_scale(d, 1.06)
    ru = shape(d, "rump")
    bushy(d, [ru["c"][0] - ru["r"][0] * .8, ru["c"][1] + ru["r"][1] * .25], .42, 1.5, 2.15, lambda t: .016 + .016 * math.sin(min(1, t * 2) * math.pi / 2) - (.029 * ((t - .5) / .5) ** 1.6 if t > .5 else 0), hair=.5, fleece={"amp": .004, "size": .014})
    nk, ch = shape(d, "neck")["pts"], shape(d, "chest")["c"]
    a, b = nk[0], nk[-1]
    add(d, paint("bib0", [b[0] + .012, b[1] - .018, 0], [.04, .026, .03], "@bib", .004, bone="neck", rot=[0, 0, 25]))
    add(d, paint("bib1", [a[0] + .008, a[1] - .018, 0], [.034, .034, .034], "@bib", .004, bone="neck", rot=[0, 0, 40]))
    add(d, paint("bib2", [ch[0] + .035, ch[1] - .014, 0], [.034, .03, .024], "@bib", .004, bone="body3", rot=[0, 0, 30]))
    for i in ("arm", "forearm", "thigh", "shank", "paw", "foot"): over(d, i, color="@leg")
    recolor(d, body="#6b4429", muzzle="#5c3a24", ear="#5c3a24", earIn="#d9c6a0", rim="#e6d6b4", leg="#35231a", tail="#4a2e1e", paw="#2c1d16", belly="#6b4a32", bib="#ecd08c", nose="#1c1412")
    d["coats"] = [{"name": "pine marten"}, {"name": "pine marten"},
                  {"name": "beech marten", "body": "#85705a", "muzzle": "#7a6450", "ear": "#7a6450", "leg": "#4a3a2e", "tail": "#5a4636", "bib": "#f2eee4", "belly": "#8a7864", "nose": "#a8786c", "rim": "#e8e0d2"},
                  {"name": "sable", "body": "#3a271c", "muzzle": "#6a5644", "ear": "#6a5240", "leg": "#1e1510", "tail": "#21170f", "bib": "#5a4028", "belly": "#3a2a20"}]
    d["_coats"] = "COATS: the pine marten, chocolate with a bib of yolk yellow; the beech or stone marten of barns and lofts, greyer, its bib white, its nose pink; the sable of the Siberian taiga, near black, hardly a bib"
    d["_about"] = ("THE MARTEN, Martes (2027-01-01, " + BY + "): the weasels' climber, a cat's size -- half a metre and a 25 cm BRUSH of a tail to balance with, long-legged and "
                   "arch-backed beside a polecat, a fox's pointed face under BIG ROUND EARS rimmed with cream, and a pale BIB from the chin to between the forelegs. It hunts squirrels "
                   "through the crowns of the forest by night. Its fur was money in the north: the Croatian kuna is the marten, and the sable opened Siberia.")
    return d


@sp("mammals/serval", "mammals/caracal")
def serval():
    d = base("mammals/caracal", 1.1); d["shy"] = 12
    drop(d, "tuft", "browLine", "whiskSpot", "^tearL", "eyeOut")
    slimmer(d, ("fore", "hind"), .84, 1, .8); slimmer(d, ("body",), 1, .94, .92)
    lift(d, .085, .07)
    grow(d, "belly", 1.1, 1.7, 1.15); move(d, "belly", 0, .022, 0); grow(d, "pouch", 1.25, 1.5, 1.1)
    # a small head on a long neck
    o = neck_end(d); head_scale(d, .84)
    for s in shapes(d):
        if region(s) == "head": map_shape(s, lambda p: [p[0] + .02, p[1] + .045, p[2]])
    for k in ("at", "from"): e = d["sculpt"]["eyes"][k]; e[0] += .02; e[1] += .045
    for k in ("head", "muzzle", "nose", "eyes", "ears"): d[k][0] += .02; d[k][1] += .045
    d["ears"][3] += .02; d["ears"][4] += .045; d["neck"][3] += .02; d["neck"][4] += .045
    n = shape(d, "neck"); n["r"] = [n["r"][0] * 1.3, n["r"][1] * .74, n["r"][2] * .88]; n["c"][0] += .01; n["c"][1] += .03; n["rot"] = [0, 0, 42]
    t = shape(d, "throat"); t["r"] = [t["r"][0] * 1.15, t["r"][1] * .8, t["r"][2] * .9]; t["c"][1] += .025; t["rot"] = [0, 0, 42]
    snout(d, 1.06)
    # the EARS: huge ovals standing close together on the crown, their tips round, a white bar across the black back
    at = oval_ear(d, .104, .036, [-.16, .97, .17], [-.55, -.16, .82], color="@earBack", inner="@earIn", rim=.004, rimColor="@earBack", cup=.5, thick=.004)
    add(d, paint("earBar", at(.5), [.05, .014, .05], "@white", .002, bone="earL", mirror=True))
    e = d["ears"]; e[4] = e[1] + .1
    # the coat: solid black spots, run together into bars down the nape and over the shoulders
    for s in shapes(d):
        if region(s) in ("body", "neck", "fore", "hind") and s.get("color") in ("@body", "@back", "@leg") and s.get("op") != "paint" and s["id"][:3] not in ("toe",): s["pat"] = "dots"
    d["pat"] = "dots"; d["sculpt"]["patScale"] = .6
    sx, sy = shape(d, "scapula")["c"][:2]; nx, ny = n["c"][:2]
    for i, (dz, r) in enumerate(((.014, .0055), (.036, .006))):
        add(d, {"id": f"nape{i}", "type": "tube", "op": "paint", "bone": "neck", "color": "@black", "kc": .002, "mirror": True,
                "pts": [[nx + .07, ny + .115, dz * .6, r], [nx + .01, ny + .075, dz, r], [nx - .06, ny + .03, dz * 1.25, r], [nx - .13, ny + .0, dz * 1.5, r * 1.1]]})
    root = [d["rear"][0] - d["rear"][3] * .92, d["rear"][1] + .015]
    tail_arc(d, root, .24, -.35, -1.55, .022, .018, n=4, sway=16, speed=.8)
    tail_sweep(d, lambda t: .024 - .007 * t, m=12, k=.018, kc=.004, color="@tail", bands=[[a, a + .07, "@black"] for a in (.3, .46, .62, .76)] + [[.9, 1, "@black"]], bandEdge=.005)
    C = d["sculpt"]["coat"]; C.update(tip="#dcb46e", base="#a87a3c", darkTip="#8a602c")
    recolor(d, body="#cf9f55", back="#c08f48", leg="#d2a660", tail="#cb9a50", earBack="#15110d", earIn="#e6d4b4", eye="#b08c34", nose="#3a2420", muzzle="#f0e6d2")
    d["coats"] = [{"name": "spotted"}, {"name": "spotted"}, {"name": "servaline (freckled)", "body": "#b98a50", "back": "#a87a44", "leg": "#bd915a", "black": "#5a4224"},
                  {"name": "melanistic (highland)", **{k: "#1c1815" for k in ("body", "back", "leg", "tail", "white", "muzzle")}, "earIn": "#3a322c", "black": "#0c0a09"}]
    d["_about"] = ("THE SERVAL, Leptailurus serval (2027-01-01, " + BY + "): the long-legged cat of Africa's tall grass, from the caracal -- for its size the LONGEST LEGS of any cat, a small "
                   "fine head on a long neck, and the biggest EARS: ovals set close together on the crown, black behind with a white bar, with which it hears a mole rat under the soil "
                   "before it leaps and lands on it with both forepaws. Gold, with solid black spots that run together into bars down the nape and over the shoulders; a short ringed tail. "
                   "60 cm at the shoulder. Egyptians carried them home from Nubia as tribute.")
    return d


main()
