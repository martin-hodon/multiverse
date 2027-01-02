#!/usr/bin/env python3
"""THE FOLK OF THE TALES (2027-01-01): the people-shaped creatures of the world's stories, each a whole person of winged.js (kind
`winged`) with what makes it itself: a head of its own (`beast`), wings, horns, a goat's legs, a fish's or a serpent's body, and raw
`parts` in head radii (Medusa's snakes, a gnome's beard, a kappa's shell). Their four-legged, feathered and scaled kin: beasts.py.

    python3 code/tools/creaturegen/monsters/tales.py [name ...]     # -> assets/creatures/monsters/*.json, registered

THE FRAME of a part: x forward, y up, z to the left, in HEAD RADII from its bone's joint -- `head` (the skull's middle), `chest` (its
origin at the hips: the shoulders at y 4.8, z 1.7, the back at x -1.5), `handR` ..
"""
import math, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import creaturefold
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../..")


# ---- PARTS ----------------------------------------------------------------------------------------------------------
def seg(id, a, b, ra, rb, color, shape="capsule", **k):
    """a tapering limb from a to b (ra at a, rb at b); `cone`: its base at a, its point at b. In the right hand, written along z, it
    is held out before the fist"""
    if k.get("parent") == "handR": a, b = held(a), held(b)
    d = [b[i] - a[i] for i in range(3)]; L = math.hypot(*d); u = [v / L for v in d]
    rz = -math.degrees(math.asin(max(-1, min(1, u[0])))); rx = math.degrees(math.atan2(u[2], u[1])) if abs(u[1]) + abs(u[2]) > 1e-6 else 0
    size = {"r": ra, "h": round(L, 3)} if shape == "cone" else {"r": rb, "r2": ra, "len": round(L, 3)}
    return {"id": id, "shape": shape, "size": size, "pos": [round((a[i] + b[i]) / 2, 3) for i in range(3)], "rot": [round(rx, 1), 0, round(rz, 1)], "color": color, **k}


def held(p): return (p[2], p[1], -p[0])
def ball(id, at, r, color, **k): return {"id": id, "shape": "sphere", "size": {"r": r}, "pos": list(at), "color": color, **k}
def cone(id, a, b, r, color, **k): return seg(id, a, b, r, 0, color, "cone", **k)
def both(*parts): return [{**p, "mirror": True} for p in parts]
def line(id, pts, radii, color, **k): return [seg(f"{id}{i}", pts[i], pts[i + 1], radii[i], radii[i + 1], color, **k) for i in range(len(pts) - 1)]


def eyes(x, y, z, r, color, pupil="#0c0806", p=0.5):
    """two round eyes with their pupils"""
    return both(ball("eye", (x, y, z), r, color), ball("pupil", (x + r * 0.62, y, z + r * 0.3), r * p, pupil))


def cloth(garment, colour=None, trim=None, pattern="plain", **params):
    fab = {k: {"pattern": "fabrics/" + pattern, "palette": v} for k, v in (("main", colour), ("trim", trim)) if v}
    return {"garment": garment, **({"fabrics": fab} if fab else {}), **({"params": params} if params else {})}


def beard(color, long=1.2, wide=0.55, id="beard"):
    """a full beard from cheek to cheek down over the chest"""
    return [seg(f"{id}Chin", (0.66, -0.62, 0), (0.62, -0.62 - long, 0), wide * 0.95, wide * 0.25, color, k=0.15), *both(seg(f"{id}Side", (0.35, -0.3, 0.68), (0.55, -0.55 - long * 0.5, 0.3), 0.26, 0.3, color, k=0.15), seg(f"{id}Lip", (0.98, -0.34, 0.05), (0.86, -0.52, 0.42), 0.11, 0.06, color, k=0.05))]


def snake_hair(n, skin, seed=3):
    """n snakes on the crown, each in three bends, its head up and out with two red eyes"""
    out = []
    for i in range(n):
        u = (i + 0.5) / n; lat = math.radians(8 + 72 * (1 - u) ** 0.8); a = i * 2.39996 + seed
        d = [math.cos(a) * math.cos(lat), math.sin(lat), math.sin(a) * math.cos(lat)]
        if d[0] > 0.45 and d[1] < 0.75: d[1] += 0.5   # (none before the face)
        L = math.hypot(*d); d = [v / L for v in d]; side = [-math.sin(a + i), 0.2, math.cos(a + i)]
        P = [[d[j] * 0.8 + (0, 0.2, 0)[j] for j in range(3)], [d[j] * 1.35 + side[j] * 0.22 + (0, 0.25, 0)[j] for j in range(3)], [d[j] * 1.75 - side[j] * 0.15 + (0, 0.3, 0)[j] for j in range(3)], [d[j] * 2.1 + side[j] * 0.15 + (0.1, 0.42, 0)[j] for j in range(3)]]
        out += line(f"snake{i}_", P, [0.17, 0.15, 0.13, 0.12], skin[i % len(skin)]) + [seg(f"snakeH{i}", P[3], [P[3][j] + d[j] * 0.28 + (0.12, 0, 0)[j] for j in range(3)], 0.17, 0.09, skin[i % len(skin)])]
    return out


def insect_wings(color, vein, L=5.0):
    """two pairs of glassy wings from the shoulder blades, beating"""
    out = []
    for i, (up, w, l) in enumerate(((34, 1.0, 1.0), (-12, 0.8, 0.78))):
        a = math.radians(up); q = lambda s, t: [-0.3 - 0.5 * s, math.sin(a) * L * l * s + t * math.cos(a), math.cos(a) * L * l * s - t * math.sin(a)]
        anim = {"anim": {"axis": "y", "deg": 22, "speed": 3.2, "phase": 0.5 * i, "wing": True}}
        root = {"id": f"wing{i}", "parent": "chest", "shape": "sphere", "size": {"r": 0.1}, "pos": [-1.25, 4.3 - 0.5 * i, 0.35], "color": vein, **anim}
        tri = lambda n, A, B, C: {"id": f"wing{i}{n}", "parent": f"wing{i}", "shape": "tri", "size": {"a": A, "b": B, "c": C, "r": 0.02}, "pos": [0, 0, 0], "color": color}
        out += [(root, [tri("a", q(0, 0), q(0.55, 0.62 * w), q(0.55, -0.62 * w)), tri("b", q(0.55, 0.62 * w), q(0.9, 0.5 * w), q(0.55, -0.62 * w)), tri("c", q(0.9, 0.5 * w), q(0.9, -0.38 * w), q(0.55, -0.62 * w)), tri("d", q(0.9, 0.5 * w), q(1, 0.05), q(0.9, -0.38 * w)), seg(f"wing{i}v", q(0, 0), q(0.97, 0.12), 0.05, 0.02, vein, parent=f"wing{i}")])]
    # (`mirror` names the twin by L and R: the children follow their own side's root, so the pairs are written out)
    flip = lambda p: {**p, "pos": [p["pos"][0], p["pos"][1], -p["pos"][2]], **({"rot": [-p["rot"][0], -p["rot"][1], p["rot"][2]]} if "rot" in p else {}), **({"size": {k: [v[0], v[1], -v[2]] if isinstance(v, list) else v for k, v in p["size"].items()}})}
    res = []
    for root, kids in out:
        res += [root, *kids]; R = flip(root); R["id"] += "R"; R["anim"] = {**root["anim"], "deg": -root["anim"]["deg"]}
        res += [R] + [{**flip(k), "id": k["id"] + "R", "parent": k["parent"] + "R"} for k in kids]
    return res


def dragon_head(id, pts, r, skin, eye, parent="chest"):
    """a serpent's neck through pts ending in a dragon's head"""
    e, d = pts[-1], [pts[-1][i] - pts[-2][i] for i in range(3)]; L = math.hypot(*d); d = [d[0] / L + 0.9, d[1] / L * 0.3, d[2] / L]; L = math.hypot(*d); d = [v / L for v in d]; at = lambda s, up=0, z=0: [e[0] + d[0] * s, e[1] + d[1] * s + up, e[2] + d[2] * s + z]
    k = {"parent": parent}
    return line(id + "N", pts, [r * (1 - 0.12 * i) for i in range(len(pts))], skin, **k) + [ball(id + "Skull", at(r * 0.4), r * 1.05, skin, **k), seg(id + "Snout", at(r * 0.6, r * 0.1), at(r * 2.5), r * 0.75, r * 0.42, skin, **k), seg(id + "Jaw", at(r * 0.5, -r * 0.4), at(r * 2.1, -r * 0.75), r * 0.5, r * 0.25, skin, **k),
            *[ball(f"{id}Eye{s}", at(r * 0.95, r * 0.62, s * r * 0.6), r * 0.24, eye, **k) for s in (1, -1)], *[cone(f"{id}Horn{s}", at(0, r * 0.7, s * r * 0.5), at(-r * 1.5, r * 1.7, s * r * 0.9), r * 0.24, "#3a2f24", **k) for s in (1, -1)]]


# ---- THE FOLK --------------------------------------------------------------------------------------------------------
def folk(about, kind, height, skin=None, wear=(), hair="long", hairc=None, seed=7, beast=None, parts=(), call="siren", **k):
    person = {"seed": seed, "kind": kind, "height": height, **({"skin": skin} if skin else {}), **({"beast": beast} if beast else {}), **{q: k.pop(q) for q in ("physique", "old") if q in k}, "outfit": {"wear": list(wear), "hair": hair}}
    return {"kind": "winged", "_about": about, "person": person, "wing": k.pop("wing", None), **({"hair": hairc} if hairc else {}), **k, **({"parts": list(parts)} if parts else {}), "call": call}


def head(color, parts, hide, foot=None, build=1.0, scale=1.2, **k): return {"hide": hide, "foot": foot or hide, "build": build, "headScale": scale, "smooth": True, **k, "head": {"color": color, "parts": parts}}


def medusa():
    green = ["#4e6a3a", "#5d7a42", "#3f5a38"]
    return folk("MEDUSA (2027-01-01), the mortal one of the three GORGONS, whose look turns to stone: a woman with a live knot of SNAKES for hair, a greenish skin, a boar's tusks and staring eyes, in a dark chiton girt with two snakes. Perseus took her head while looking at her in his shield; it stares from temple gables, shields and the two upturned columns in Istanbul's cistern.",
        "woman", 1.72, "#a8ae86", [cloth("chiton", "black", "olive", length="ankle + 0.02"), {"garment": "belt"}], hair="shaved", seed=44, call="snake",
        parts=snake_hair(18, green) + both(cone("tusk", (0.86, -0.56, 0.2), (1.02, -0.3, 0.24), 0.05, "#ece4cc")) + line("girdle", [(1.5, 1.35, 0.2), (1.65, 1.2, 0.45), (1.72, 0.9, 0.2), (1.9, 0.75, -0.1)], [0.13, 0.15, 0.14, 0.1], green[0], parent="chest"))


def siren():
    return folk("SIREN (2027-01-01) as the Greeks painted her: a fair woman with a sea bird's white WINGS, tail and taloned legs, who sings from a flowery rock so that no sailor passes; Odysseus heard her bound to his mast. (The fish-tailed siren is the Middle Ages': mermaid.) Her kin with the ragged wings and the vulture's temper is the harpy.",
        "woman", 1.68, "#ecd0b4", [cloth("chiton", "wool-white", "meander-red", length="knee"), {"garment": "belt"}], hairc="#b88a3a", seed=23, wing={"kind": "bird", "k": 1.05, "color": "#eceae0", "tip": "#5a6a78", "warm": "#d8d0bc", "rows": [7, 6, 5, 4, 1]}, talons={"shin": "#d08a40", "claw": "#2a2018"},
        parts=[*(seg(f"tailF{i}", (-1.3, 0.8, 0.28 * (i - 2)), (-3.1, -0.6, 0.75 * (i - 2)), 0.26, 0.34, c, parent="chest") for i, c in enumerate(("#d8d8d0", "#eceae0", "#f4f2ea", "#eceae0", "#d8d8d0"))), ring_band("#d8b040")])


def ring_band(color, r=1.0, y=0.42):
    """a fillet round the brow"""
    return {"id": "fillet", "shape": "capsule", "size": {"r": r, "r2": r, "len": 0.06}, "pos": [0.02, y, 0], "rot": [0, 0, 6], "color": color}


def scylla():
    dogs = []
    for i in range(6):
        a = math.radians(-75 + 30 * i); c, s = math.cos(a), math.sin(a); skin = ("#4a4038", "#5a4a3c")[i % 2]
        q = lambda d, y, w=0.0: (c * d - s * w, y, s * d + c * w)
        dogs += line(f"dog{i}N", [q(1.2, 0.3), q(2.3, 0.0), q(3.1, 0.7)], [0.62, 0.46, 0.42], skin, parent="chest") + [ball(f"dog{i}H", q(3.25, 0.95), 0.56, skin, parent="chest"), seg(f"dog{i}S", q(3.5, 0.95), q(4.35, 0.78), 0.36, 0.24, skin, parent="chest"), seg(f"dog{i}J", q(3.4, 0.62), q(4.1, 0.34), 0.24, 0.14, "#7a2a22", parent="chest"), ball(f"dog{i}E", q(3.6, 1.28, 0.24), 0.1, "#e8b030", parent="chest"), ball(f"dog{i}F", q(3.6, 1.28, -0.24), 0.1, "#e8b030", parent="chest"),
                 cone(f"dog{i}A", q(3.1, 1.35, 0.3), q(2.95, 2.0, 0.42), 0.2, skin, parent="chest"), cone(f"dog{i}B", q(3.1, 1.35, -0.3), q(2.95, 2.0, -0.42), 0.2, skin, parent="chest")]
    return folk("SCYLLA (2027-01-01), the terror of the strait of Messina, across from the whirlpool Charybdis: a nymph whom a jealous witch changed -- a woman to the waist, a girdle of six snarling DOGS' HEADS round her hips and a fish's tail below -- she took six rowers from Odysseus's ship, one for every mouth. Twice a woman's size.",
        "woman", 3.4, "#9ab0a4", [cloth("choli", "prussian-blue")], hairc="#2a4a48", seed=31, fishtail={"color": "#2f5a62", "fin": "#6a9a98"}, parts=dogs, call="wolf")


def typhon():
    heads = []
    for i, (z, y, x) in enumerate(((2.0, 7.5, 0.5), (4.0, 6.4, 0.9))):
        for s in (1, -1): heads += dragon_head(f"h{i}{'L' if s > 0 else 'R'}", [(-0.5, 4.9, s * (1.0 + 0.35 * i)), (-0.9, 6.0 - 0.2 * i, s * (z * 0.75)), (x - 0.4, y, s * z)], 0.5, ("#3e4a34", "#4a5638", "#56603c")[i], "#ff8a1a")
    return folk("TYPHON (2027-01-01), the last and worst of the giants, father of monsters, whom Zeus buried under Etna: a giant of seven metres with a storm's black WINGS, a serpent's coils for legs, fiery eyes, and dragons' heads writhing from his shoulders, each with a voice of its own. Older pictures give him a hundred of them.",
        "man", 7.0, "#6a6a52", [cloth("sash", "black")], hair="long", hairc="#3a1a10", seed=52, physique="heroic", wing={"kind": "bat", "k": 1.5, "bone": "#1c1a18", "mem": "#3a2420", "claw": "#0e0c0a"}, fishtail={"color": "#3e4a34", "fin": "#3e4a34", "snake": True}, parts=heads + beard("#3a1a10", 1.4), call="dragon")


def echidna():
    return folk("ECHIDNA (2027-01-01), Typhon's wife and the mother of monsters -- of Cerberus, Orthrus, the Hydra, the Chimera, the Sphinx: half a fair-cheeked woman with glancing eyes, half a huge speckled SERPENT, lurking in her cave at Arima. 2.2 m to the crown, the body behind her longer than that again.",
        "woman", 2.2, "#c8a882", [cloth("choli", "black", "gold-braid")], hairc="#14100e", seed=29, fishtail={"color": "#5a6a34", "fin": "#8a7a3a", "snake": True, "k": 1.15}, parts=both(cone("fang", (0.97, -0.44, 0.13), (1.0, -0.68, 0.13), 0.04, "#f0ead8")), call="snake")


def geryon():
    out = []
    for s, t in ((1, "L"), (-1, "R")):   # (the two bodies beside the middle one, grown to it at the ribs; each its helmet and its arms)
        c = {"parent": "chest"}; z = lambda v: s * v
        out += [seg(f"trunk{t}", (-0.5, 1.0, z(1.2)), (-0.3, 4.6, z(2.5)), 1.35, 1.5, "#9a7a3c", **c), seg(f"nape{t}", (-0.2, 5.4, z(2.7)), (-0.1, 6.5, z(3.0)), 0.55, 0.5, "#b98a62", **c), ball(f"helm{t}", (0, 7.3, z(3.05)), 1.0, "#a8842e", **c), seg(f"cheekpiece{t}", (0.45, 7.2, z(3.05)), (0.6, 6.5, z(3.05)), 0.62, 0.5, "#a8842e", **c), seg(f"slit{t}", (1.02, 7.35, z(2.65)), (1.02, 7.35, z(3.45)), 0.12, 0.12, "#17120e", **c), seg(f"slitV{t}", (1.1, 7.2, z(3.05)), (1.06, 6.4, z(3.05)), 0.08, 0.08, "#17120e", **c),
                *line(f"crest{t}", [(0.9, 8.3, z(3.05)), (0.1, 8.75, z(3.05)), (-0.8, 8.4, z(3.05)), (-1.3, 7.4, z(3.05))], [0.24, 0.32, 0.3, 0.2], "#a82a22", **c),
                *line(f"armx{t}", [(0, 4.8, z(3.9)), (0.9, 2.4, z(4.9)), (3.0, 2.7, z(5.0))], [0.62, 0.5, 0.36], "#b98a62", **c), ball(f"fist{t}", (3.3, 2.75, z(5.0)), 0.45, "#b98a62", **c), seg(f"spear{t}", (3.3, -3.0, z(5.0)), (3.3, 10.5, z(5.0)), 0.1, 0.1, "#6a4a2a", **c), cone(f"point{t}", (3.3, 10.5, z(5.0)), (3.3, 12.0, z(5.0)), 0.26, "#b8bcc0", **c)]
    return folk("GERYON (2027-01-01), the giant of the far west with THREE BODIES grown together at the waist, three helmeted heads and a set of spears, whose red cattle the two-headed hound Orthrus guarded until Heracles drove them home to Greece. 3.4 m tall.",
        "man", 3.4, "#b98a62", [cloth("tunic", "madder", length="knee - 0.05"), {"garment": "cuirass"}, {"garment": "crested-helmet"}], hair="short", seed=15, physique="heroic", parts=out, call="troll")


def hecatoncheir():
    out, skin = [], "#a87a58"
    for s, t in ((1, "L"), (-1, "R")):
        for i in range(8):   # (a fan of arms from each shoulder blade, two joints and a fist, from straight up to down behind)
            a = math.radians(78 - 19 * i); x0 = -0.9 - 0.12 * (i % 2); e = (x0 - 0.5 + 0.9 * (i % 2), 4.4 + 2.6 * math.sin(a), s * (1.3 + 2.9 * math.cos(a) * 0.95 + 0.4)); w = (e[0] + 1.3, e[1] + 2.1 * math.sin(a + 0.5), e[2] + s * 2.2 * math.cos(a + 0.5))
            out += line(f"arm{i}{t}x", [(x0, 4.4, s * 1.2), e, w], [0.5, 0.42, 0.3], skin, parent="chest") + [ball(f"fist{i}{t}", w, 0.42, skin, parent="chest")]
        for i, (x, y, z) in enumerate(((-0.9, 6.9, 1.15), (-0.4, 6.3, 2.1), (-1.7, 6.2, 1.9), (-1.6, 7.9, 0.85))):
            out += [ball(f"face{i}{t}", (x, y, s * z), 0.78, skin, parent="chest"), ball(f"mop{i}{t}", (x - 0.16, y + 0.2, s * z), 0.8, ("#2a1c14", "#4a3222")[i % 2], parent="chest"), seg(f"chin{i}{t}", (x + 0.45, y - 0.4, s * z), (x + 0.5, y - 1.1, s * z), 0.42, 0.14, ("#2a1c14", "#4a3222")[i % 2], parent="chest"), ball(f"nose{i}{t}", (x + 0.84, y - 0.05, s * z), 0.14, skin, parent="chest"),
                    *[ball(f"eyeb{i}{t}{j}", (x + 0.68, y + 0.16, s * z + j * 0.27), 0.11, "#f0e8d8", parent="chest") for j in (1, -1)]]
    return folk("HECATONCHEIR (2027-01-01), a HUNDRED-HANDED one -- Briareos, Kottos, Gyges -- the sons of Earth and Sky with a hundred arms and fifty heads, who threw three hundred rocks at once and won Zeus his war with the Titans; they keep the gate of Tartarus. Eight arms to a side and nine heads stand here for the hundred and the fifty. 6 m tall.",
        "man", 6.0, skin, [cloth("loincloth", "russet")], hair="long", hairc="#2a1c14", seed=18, physique="heroic", parts=out + beard("#2a1c14", 1.0), call="troll")


def graeae():
    return folk("ONE OF THE GRAEAE (2027-01-01), the three grey sisters, old from their birth -- Deino, Enyo, Pemphredo -- who share one EYE and one tooth between them: this one holds the eye up in her hand to see who comes. Perseus snatched it and gave it back for the way to Medusa. Grey to the hair, in a grey peplos.",
        "woman", 1.5, "#a8a49c", [cloth("peplos", "wool-grey", "charcoal")], hairc="#c8c6c0", seed=12, old=True, call="crow",
        parts=both(ball("lid", (0.83, 0.12, 0.34), 0.2, "#8e8a82", k=0.05)) + [ball("eyeball", (0.35, -1.25, 0), 0.5, "#f2eee4", parent="handR"), ball("irisball", (0.66, -1.3, 0), 0.26, "#4a7a8a", parent="handR"), ball("pupilball", (0.86, -1.33, 0), 0.12, "#0c0a08", parent="handR"), cone("nose1", (0.9, 0.05, 0), (1.4, -0.35, 0), 0.17, "#a09c94")])


def selkie():
    fur, pale = "#6a6c6e", "#8a8c8c"
    return folk("SELKIE (2027-01-01): a grey seal of Orkney, Shetland, Ireland and the Faroes who puts off her SKIN on certain nights and dances on the shore as a woman; whoever hides the skin may marry her, and the day she finds it she is gone to the sea. Here she wears it as a cloak, the seal's head drawn up over her dark wet hair. In the water she is a seal like another (creatures/sea/seal).",
        "woman", 1.66, "#e2cdb8", [cloth("tunic", "undyed", "undyed", length="knee + 0.05"), cloth("mantle", "fur-grey", pattern="fur")], hairc="#1c1816", seed=37, call="sea-lion",
        parts=[ball("sealHead", (-0.18, 0.72, 0), 1.02, fur), seg("sealSnout", (0.45, 1.05, 0), (1.12, 0.86, 0), 0.5, 0.3, pale, k=0.15), ball("sealNose", (1.38, 0.95, 0), 0.13, "#151313"), *both(ball("sealEye", (0.62, 1.28, 0.44), 0.17, "#0e0c0c"), seg("sealWhisk", (1.15, 0.8, 0.2), (1.25, 0.66, 0.85), 0.025, 0.01, "#d8d4cc"), seg("sealFlip", (-0.5, 0.0, 0.7), (-0.7, -1.9, 1.35), 0.42, 0.25, fur)), seg("sealBack", (-0.6, 0.5, 0), (-1.2, -2.0, 0), 0.95, 0.8, fur)])


def vodnik():
    return folk("VODNIK (2027-01-01), the water man of Czech, Slovak and Slovene mill ponds and weirs, the Russians' vodyanoy: a green-skinned old fellow with weedy HAIR and frog's eyes who smokes his PIPE on a willow over the water in a green tail-coat whose left skirt always drips; ribbons hang from his hat to lure the girls, and he keeps the souls of the drowned under upturned cups.",
        "man", 1.6, "#7fa06a", [cloth("shirt", "linen"), cloth("breeches", "russet"), cloth("tailcoat", "green"), cloth("top-hat", "green"), {"garment": "shoes"}], hairc="#3f6a3a", seed=8, old=True, call="frog",
        parts=beard("#4a7a40", 0.9) + [*both(ball("frogEye", (0.82, 0.3, 0.42), 0.26, "#d8d070"), ball("frogPupil", (1.03, 0.3, 0.46), 0.12, "#101408")), *line("pipe", [(1.0, -0.45, 0.15), (1.7, -0.95, 0.4), (1.95, -0.9, 0.42)], [0.06, 0.07, 0.1], "#4a2e1a"), seg("bowl", (1.98, -0.98, 0.42), (1.98, -0.5, 0.42), 0.15, 0.21, "#d8cfc0"), *[seg(f"ribbon{i}", (-0.75, 1.35, 0.3 * (i - 1)), (-1.5 - 0.1 * i, -1.4, 0.55 * (i - 1)), 0.07, 0.12, c) for i, c in enumerate(("#c8343a", "#e8d04a", "#4a8ac8"))], *both(seg("weed", (-0.2, 0.2, 0.85), (-0.3, -1.9, 1.15), 0.24, 0.08, "#3f6a3a"))])


def kappa():
    skin = "#5f8a4a"
    return folk("KAPPA (2027-01-01), the river child of Japan: as big as a boy of ten, scaly green, a turtle's SHELL on its back, a yellow beak, webbed hands, and on its crown a DISH of water in a fringe of hair that holds its strength -- bow to it, it bows back, spills the dish and must obey. It wrestles, steals cucumbers and drags horses into the river, and it keeps every promise.",
        "man", 1.15, seed=9, call="frog", beast=head(skin, [ball("cheeks", (0.25, -0.25, 0), 0.82, skin, k=0.3), *eyes(0.72, 0.18, 0.42, 0.24, "#f0d860"), seg("beakU", (0.6, -0.16, 0), (1.5, -0.34, 0), 0.42, 0.16, "#d8b040", k=0.05), seg("beakL", (0.6, -0.45, 0), (1.3, -0.52, 0), 0.32, 0.12, "#b88e30", k=0.05), {"id": "dish", "shape": "capsule", "size": {"r": 0.62, "r2": 0.5, "len": 0.12}, "pos": [0, 0.93, 0], "color": "#e0dccc"}, {"id": "water", "shape": "capsule", "size": {"r": 0.48, "r2": 0.48, "len": 0.04}, "pos": [0, 1.06, 0], "color": "#7ac0d8"},
            *[cone(f"fringe{i}", (0.55 * math.cos(a), 0.85, 0.55 * math.sin(a)), (1.2 * math.cos(a), 0.42, 1.2 * math.sin(a)), 0.2, "#1c1a16") for i, a in enumerate(k * math.pi / 5.5 for k in range(11))]], skin, "#4e7440", 1.05, 1.25),
        parts=[{"id": "shell", "parent": "chest", "shape": "capsule", "size": {"r": 1.75, "r2": 1.9, "len": 1.8}, "pos": [-0.95, 2.9, 0], "color": "#6a5a34"}, *[ball(f"scute{i}", (-2.45, 4.6 - 1.15 * i, 0), 0.62, "#7c6a3e", parent="chest", k=0.1) for i in range(4)], *both(*[ball(f"scuteS{i}", (-1.9, 4.2 - 1.2 * i, 1.15), 0.6, "#5c4e2c", parent="chest", k=0.1) for i in range(3)]), {"id": "plastron", "parent": "chest", "shape": "capsule", "size": {"r": 1.2, "r2": 1.3, "len": 2.0}, "pos": [0.55, 2.8, 0], "color": "#d8c88a"}])


def leshy():
    bark, moss = "#5a4a34", "#5a7a34"
    antler = lambda: both(*line("antler", [(-0.1, 0.8, 0.45), (-0.4, 1.9, 1.0), (-0.1, 2.9, 1.5), (0.3, 3.7, 1.5)], [0.2, 0.16, 0.12, 0.05], "#6a5638"), cone("tineA", (-0.3, 1.7, 0.9), (0.6, 2.4, 1.0), 0.1, "#6a5638"), cone("tineB", (-0.1, 2.7, 1.4), (-0.7, 3.5, 2.0), 0.09, "#6a5638"), ball("leafA", (0.3, 3.75, 1.5), 0.3, "#6a9a3a"), ball("leafB", (-0.7, 3.5, 2.0), 0.26, "#7aa83c"), ball("leafC", (0.6, 2.4, 1.0), 0.22, "#6a9a3a"))
    return folk("LESHY (2027-01-01), the master of the forest in the tales of Russia, Ukraine, Belarus and Poland: as tall as the trees in the wood and as low as the grass in the field, with a skin of BARK, a beard of moss and lichen, branches for horns and green burning eyes; he leads walkers astray, herds the wolves and hares, and trades fairly with the hunter who leaves him bread. 2.7 m here.",
        "man", 2.7, seed=21, call="bear", beast=head(bark, [seg("jawb", (0.2, -0.3, 0), (0.4, -0.6, 0), 0.75, 0.6, bark, k=0.3), *eyes(0.78, 0.2, 0.36, 0.17, "#a8e050"), *both(seg("browb", (0.85, 0.5, 0.1), (0.7, 0.42, 0.75), 0.17, 0.12, "#463a28", k=0.1)), cone("noseb", (0.85, 0.15, 0), (1.5, -0.35, 0), 0.22, "#6a583c"), *antler(), *[seg(f"mossBeard{i}", (0.65, -0.55, 0.22 * (i - 2)), (0.75 - 0.05 * abs(i - 2), -2.4 + 0.35 * abs(i - 2), 0.36 * (i - 2)), 0.3, 0.1, (moss, "#6e8a40")[i % 2], k=0.1) for i in range(5)], *[seg(f"mane{i}", (-0.3, 0.6, 0.4 * (i - 2)), (-1.0, -1.6, 0.65 * (i - 2)), 0.42, 0.2, ("#4a6a2e", moss)[i % 2], k=0.1) for i in range(5)]], bark, "#463a28", 1.15, 1.15),
        parts=[*[ball(f"moss{i}", p, r, c, parent="chest", k=0.2) for i, (p, r, c) in enumerate((((-0.4, 5.2, 1.5), 0.75, moss), ((-0.4, 5.2, -1.5), 0.75, "#6e8a40"), ((-1.0, 3.8, 0.6), 0.9, "#4a6a2e"), ((0.9, 2.2, -0.5), 0.6, moss)))], *[cone(f"twig{i}", p, q, 0.14, "#6a5638", parent="chest") for i, (p, q) in enumerate((((-0.6, 5.3, 1.7), (-1.2, 7.2, 2.6)), ((-0.6, 5.3, -1.7), (-1.0, 7.0, -2.9)), ((-1.2, 4.2, 0.5), (-2.8, 5.6, 1.0)), ((-1.2, 4.2, -0.5), (-2.9, 5.2, -0.9))))]])


def small(name_about, height, skin, wear, hairc, seed, parts, **k): return folk(name_about, "man", height, skin, wear, hairc=hairc, seed=seed, old=k.pop("old", True), parts=parts, call=k.pop("call", "crow"), **{"hair": "long", **k})


def domovoi():
    return small("DOMOVOI (2027-01-01), the grandfather of the house in every Russian, Ukrainian and Belarusian home: a hairy old man of half a metre who lives behind the stove, minds the cattle and the sleeping children and pinches the lazy; a family that moves carries him along in an old boot. Porridge and bread are put out for him.",
        0.62, "#c89a78", [cloth("shirt", "linen", "madder"), cloth("trousers", "russet"), cloth("belt", "madder"), {"garment": "boots"}], "#d8d4ca", 61, beard("#dcd8ce", 1.9, 0.72) + [ball("mopTop", (-0.15, 0.35, 0), 1.06, "#d4d0c6"), *both(seg("browBush", (0.95, 0.38, 0.12), (0.78, 0.42, 0.62), 0.13, 0.08, "#e4e0d6"), seg("mopSide", (0.0, 0.3, 0.85), (0.1, -0.8, 1.0), 0.36, 0.2, "#d4d0c6"))])


def kobold():
    return small("KOBOLD (2027-01-01), the house and mine spirit of Germany: a sooty wrinkled little man of 70 cm in a red POINTED CAP who does the work at night for a bowl of milk and plays rough jokes when it is forgotten; the kobolds of the Ore Mountains' mines gave their name to cobalt, the silver ore they had spoiled. He has his miner's lamp and hammer with him.",
        0.7, "#8a6248", [cloth("tunic", "russet"), cloth("hose", "charcoal"), {"garment": "belt"}, cloth("pointed-hat", "scarlet"), {"garment": "shoes"}], "#6a4a34", 62, [cone("longNose", (0.88, 0.02, 0), (1.75, -0.3, 0), 0.24, "#9a6a4c"), *both(cone("earPt", (0.0, 0.0, 0.85), (-0.35, 0.75, 1.9), 0.3, "#8a6248")), *beard("#6a4a34", 0.6), seg("haft", (0.2, -0.9, -1.4), (0.2, -0.9, 1.9), 0.13, 0.13, "#7a5a38", parent="handR"), seg("hammer", (-0.6, -0.9, 1.9), (1.0, -0.9, 1.9), 0.36, 0.28, "#5a5e62", parent="handR"), seg("lantern", (0.1, -2.5, 0), (0.1, -1.6, 0), 0.42, 0.34, "#e8b84a", parent="handL"), seg("lanternTop", (0.1, -1.55, 0), (0.1, -1.15, 0), 0.4, 0.12, "#3a3632", parent="handL")])


def goblin():
    skin = "#6f8a3e"
    return folk("GOBLIN (2027-01-01), the spiteful small one of English and French tales (the gobelin that haunted Evreux in the twelfth century): a metre tall, green-skinned in all the later picture books, bent and quick, with a hooked NOSE, great pointed EARS, yellow eyes and a mouthful of crooked teeth, dressed in rags; he curdles milk, steals children and hoards what shines.",
        "man", 1.05, seed=14, call="crow", wear=[cloth("loincloth", "leather", pattern="leather")], beast=head(skin, [seg("jawg", (0.2, -0.35, 0), (0.55, -0.55, 0), 0.68, 0.45, skin, k=0.25), *eyes(0.78, 0.18, 0.38, 0.22, "#f0c828"), *both(seg("browg", (0.95, 0.5, 0.08), (0.7, 0.62, 0.7), 0.14, 0.1, "#5c7434", k=0.08), cone("earg", (-0.05, 0.1, 0.75), (-0.6, 0.75, 2.5), 0.42, skin), cone("earIn", (0.1, 0.13, 0.85), (-0.45, 0.68, 2.1), 0.22, "#a8765a"), *[cone(f"tooth{i}", (0.98 - 0.12 * i, -0.42, 0.1 + 0.2 * i), (1.02 - 0.12 * i, -0.66, 0.1 + 0.2 * i), 0.06, "#e8dfa8") for i in range(3)]), *line("noseg", [(0.85, 0.1, 0), (1.45, -0.05, 0), (1.72, -0.5, 0)], [0.24, 0.18, 0.06], "#7d9648"), seg("mouthg", (1.0, -0.42, -0.45), (1.0, -0.42, 0.45), 0.07, 0.07, "#3a1a18"), *[cone(f"tuft{i}", (-0.1 - 0.2 * i, 0.9 - 0.12 * i, 0), (-0.5 - 0.4 * i, 1.5 - 0.3 * i, 0), 0.16, "#2a2218") for i in range(3)]], skin, "#5c7434", 0.9, 1.45),
        parts=[seg("club", (0.2, -0.9, -0.6), (0.9, -0.9, 3.0), 0.2, 0.46, "#6a4a2c", parent="handR")])


def gnome():
    return small("GNOME (2027-01-01), the earth spirit of Paracelsus (1566), who walks through rock as a fish through water and guards the ore; since the 1870s, moulded in clay at Gräfenroda in Thuringia, the keeper of the world's gardens: half a metre, a tall RED CAP, a white beard, a blue coat, sturdy boots.",
        0.5, "#e0a888", [cloth("tunic", "woad"), cloth("trousers", "russet"), {"garment": "belt"}, cloth("pointed-hat", "scarlet"), {"garment": "boots"}], "#eceae4", 63, beard("#f0eee8", 1.7, 0.75) + [ball("roundNose", (1.08, -0.05, 0), 0.26, "#d88a70"), *both(ball("cheekRed", (0.78, -0.18, 0.5), 0.22, "#dc8c74", k=0.05))])


def leprechaun():
    return small("LEPRECHAUN (2027-01-01), the fairies' shoemaker of Ireland: a little old man of 60 cm with a RED BEARD, always mending one shoe, who knows where every crock of gold is buried; hold him with your eyes and he must tell, look away and he is gone. The older tales dress him in red; since the twentieth century he wears the green coat and the buckled HAT. The brogue and the hammer are in his hands.",
        0.62, "#e4b090", [cloth("shirt", "linen"), cloth("breeches", "olive"), cloth("tailcoat", "green", "gold-braid"), cloth("top-hat", "green"), {"garment": "shoes"}], "#b04a1c", 64, beard("#b8501e", 0.95, 0.66) + [ball("roundNose", (1.05, -0.03, 0), 0.19, "#d8846a"), seg("buckle", (1.02, 1.0, -0.2), (1.02, 1.0, 0.2), 0.17, 0.17, "#e0b83a"), seg("brogue", (-0.3, -1.25, 0), (0.9, -1.35, 0), 0.34, 0.24, "#6a3e22", parent="handL"), seg("haft", (0.2, -0.9, -0.9), (0.2, -0.9, 1.0), 0.09, 0.09, "#8a6438", parent="handR"), seg("hammer", (-0.25, -0.9, 1.0), (0.7, -0.9, 1.0), 0.2, 0.16, "#7a7e82", parent="handR")])


def pixie():
    return folk("PIXIE (2027-01-01), the small fair folk of Devon and Cornwall: pointed EARS, a turned-up nose, rags of leaf green -- they ride the moor ponies by night, knot their manes, lead travellers round in circles (turn your coat inside out) and dance in the ring of stones. The dragonfly WINGS are the painters' gift of the nineteenth century. 30 cm tall.",
        "woman", 0.3, "#ecc8a8", [cloth("tank-top", "green"), cloth("wrap-skirt", "green")], hairc="#b8642a", seed=71, call="lark", parts=insect_wings("#c4e4dc", "#6a9a8a") + both(cone("earPt", (-0.05, 0.05, 0.85), (-0.4, 0.95, 1.35), 0.24, "#ecc8a8")) + [ball("flower", (-0.1, 1.15, 0.3), 0.3, "#e07aa0"), ball("flowerC", (0.1, 1.38, 0.34), 0.14, "#f0d050")])


def cert():
    fur = "#2c221e"
    return folk("CERT (2027-01-01), the devil of Czech and Slovak tales, more fooled than feared: a shaggy black man with two short HORNS, one GOAT'S LEGS, a tail, a pig's snout and a long red tongue, in a worn green hunter's coat; he comes for sinners with a sack and a chain, and on the fifth of December he walks the streets beside Saint Nicholas and the angel.",
        "man", 1.8, "#4a342a", [cloth("waistcoat", "madder"), cloth("breeches", "black"), cloth("frock-coat", "olive")], hair="curly", hairc="#14100e", seed=33, goat={"hide": fur, "hoof": "#0e0c0a", "ear": "#3a2a22"}, horns={"r": 0.2, "len": 0.9, "color": "#1a1410"}, call="goat",
        parts=[seg("snout", (0.8, -0.05, 0), (1.25, -0.1, 0), 0.34, 0.28, "#6a4638", k=0.1), *both(ball("nostril", (1.48, -0.06, 0.12), 0.07, "#1a100c")), *line("tongue", [(0.9, -0.45, 0), (1.3, -0.75, 0), (1.35, -1.35, 0)], [0.13, 0.14, 0.09], "#c8242a"), *beard("#14100e", 0.8, 0.4), *line("tailT", [(-1.1, 0.5, 0), (-2.2, -0.3, 0.2), (-3.0, 0.8, 0.5), (-2.7, 2.2, 0.7)], [0.24, 0.17, 0.13, 0.1], fur, parent="chest"), ball("tailTuft", (-2.65, 2.6, 0.72), 0.38, "#14100e", parent="chest"), *chain("handR", 7)])


def chain(hand, n):
    """a length of chain hanging from a hand, link by link"""
    return [seg(f"link{i}", (0.1 * (i % 2), -1.0 - 0.52 * i, -0.16 * (i % 2)), (0.1 * (i % 2), -1.45 - 0.52 * i, 0.16 * (i % 2)), 0.16, 0.16, "#6a6c6e", parent=hand) for i in range(n)]


def krampus():
    fur = "#33281f"
    return folk("KRAMPUS (2027-01-01), Saint Nicholas's dark companion in Austria, Bavaria, South Tyrol, Slovenia and Croatia: 2.1 m of shaggy brown-black fur under a carved wooden face with great curling HORNS, fangs and a long red tongue, cloven hoofs, a BASKET on his back for bad children, a birch rod and rattling chains. On Krampus night, the fifth of December, whole companies of them run the streets.",
        "man", 2.1, seed=5, call="bear", goat={"hide": fur, "hoof": "#14100c", "ear": "#4a3a2c"}, beast=head("#6a3a28", [seg("jawk", (0.2, -0.35, 0), (0.6, -0.6, 0), 0.72, 0.5, "#6a3a28", k=0.25), *eyes(0.8, 0.2, 0.38, 0.2, "#f4e02a"), *both(seg("browk", (1.0, 0.42, 0.08), (0.72, 0.75, 0.72), 0.2, 0.12, "#4a2418", k=0.05), cone("fang", (1.0, -0.42, 0.3), (1.08, -0.9, 0.34), 0.09, "#ece4cc"), cone("fangL", (0.98, -0.6, 0.18), (1.1, -0.25, 0.2), 0.07, "#ece4cc"), *line("hornk", [(0.1, 0.75, 0.45), (-0.3, 1.7, 0.85), (-1.1, 2.2, 1.25), (-1.9, 1.9, 1.6), (-2.2, 1.1, 1.8)], [0.32, 0.28, 0.23, 0.16, 0.05], "#8a7654")), cone("nosek", (0.8, 0.05, 0), (1.5, -0.3, 0), 0.3, "#7a4630"), *line("tongue", [(0.95, -0.55, 0), (1.5, -0.95, 0), (1.55, -1.9, 0), (1.35, -2.5, 0.15)], [0.18, 0.2, 0.16, 0.07], "#c8202a"),
            *[seg(f"maneK{i}", (-0.35, 0.5 - 0.05 * abs(i - 3), 0.3 * (i - 3)), (-0.9 + 0.12 * abs(i - 3), -1.7, 0.62 * (i - 3)), 0.42, 0.24, (fur, "#46372a")[i % 2], k=0.1) for i in range(7)]], fur, "#14100c", 1.3, 1.2),
        parts=[*[seg(f"shag{i}", (x, y, z), (x * 1.25, y - 1.3, z * 1.15), 0.5, 0.14, (fur, "#46372a", "#281f18")[i % 3], parent="chest", k=0.1) for i, (x, y, z) in enumerate((x, y, z) for y in (4.9, 3.6, 2.2) for x, z in ((1.0, 0.7), (1.0, -0.7), (-0.9, 0.9), (-0.9, -0.9), (0.1, 1.6), (0.1, -1.6)))], seg("basket", (-2.6, 1.4, 0), (-2.7, 4.6, 0), 1.0, 1.35, "#a8824a", parent="chest"), seg("basketRim", (-2.7, 4.75, 0), (-2.7, 4.85, 0), 1.45, 1.45, "#7a5a30", parent="chest"), *both(seg("strap", (-1.6, 5.0, 1.0), (1.2, 4.6, 1.0), 0.14, 0.14, "#4a3220", parent="chest")), *[seg(f"birch{i}", (0.1, -0.9, 0.3), (0.5 + 0.25 * (i % 3), -0.9 + 0.4 * (i - 2), 3.6), 0.08, 0.04, "#8a6a4a", parent="handR") for i in range(5)], *chain("handL", 6)])


def grendel():
    hide = "#3e4238"
    return folk("GRENDEL (2027-01-01), the walker in the dark of the Old English Beowulf (about 700-1000), of Cain's kin, who came up from the mere for twelve winters to eat the thanes asleep in Heorot: the poem gives him a giant's size, a light like fire in his eyes, a hand of steel-hard nails and no sword that bites on him -- Beowulf tore his ARM off bare-handed. 2.9 m here, mossy and matted, long-armed and stooping.",
        "man", 2.9, seed=47, call="bear", beast=head(hide, [seg("jawr", (0.2, -0.45, 0), (0.75, -0.6, 0), 0.8, 0.55, hide, k=0.25), *eyes(0.82, 0.22, 0.36, 0.14, "#f8e8a0", "#e07a1a", 0.6), *both(seg("browr", (0.98, 0.42, 0.05), (0.68, 0.42, 0.75), 0.24, 0.18, "#31352c", k=0.15), ball("earr", (-0.1, 0.1, 0.95), 0.25, hide, k=0.1), *[cone(f"toothr{i}", (1.28 - 0.14 * i, -0.62, 0.08 + 0.19 * i), (1.34 - 0.14 * i, -0.2 - 0.05 * (i % 2), 0.08 + 0.19 * i), 0.09, "#d8cca0") for i in range(4)]), ball("noser", (1.02, 0.02, 0), 0.24, "#4a4c40", k=0.1), seg("mouthr", (1.12, -0.38, -0.5), (1.12, -0.38, 0.5), 0.12, 0.12, "#2a1210"), *[seg(f"matted{i}", (-0.2, 0.7, 0.3 * (i - 3)), (-0.5 + 0.12 * abs(i - 3), -2.1 + 0.2 * (i % 3), 0.6 * (i - 3)), 0.42, 0.12, ("#22241c", "#2e3a26")[i % 2], k=0.1) for i in range(7)]], hide, "#31352c", 1.45, 1.05),
        parts=[*[cone(f"nail{s}{i}", (0.25 - 0.17 * i, -1.3, 0), (0.45 - 0.17 * i, -2.5, 0), 0.13, "#a8a49a", parent=f"hand{s}") for s in "LR" for i in range(4)], *[seg(f"pelt{i}", (x, y, z), (x * 1.3, y - 1.5, z * 1.2), 0.55, 0.12, ("#2e3a26", "#22241c")[i % 2], parent="chest", k=0.15) for i, (x, y, z) in enumerate(((-0.9, 5.2, 0.9), (-0.9, 5.2, -0.9), (-0.2, 5.1, 1.7), (-0.2, 5.1, -1.7), (-1.1, 3.8, 0.5), (-1.1, 3.8, -0.5), (-1.0, 2.4, 0.8), (-1.0, 2.4, -0.8)))]])


def sylph():
    return folk("SYLPH (2027-01-01), the spirit of the AIR among Paracelsus's four elementals: slight and pale, in white gauze, on the clear WINGS the ballet gave her (La Sylphide, Paris 1832); she lives in the wind of the high places, and is seen when the mist moves. Her three fellows: the undine of the water, the gnome of the earth, the salamander of the fire.",
        "woman", 1.66, "#eee4e4", [cloth("peplos", "silk-white", "silver")], hairc="#e8e0c8", seed=73, call="lark", parts=insect_wings("#dfeaf2", "#a8bccc", 6.5) + [ring_band("#d8dce0")])


def undine():
    return folk("UNDINE (2027-01-01), the spirit of the WATER among Paracelsus's four elementals, who gains a soul only by marrying a man, and loses him if he rails at her near water (Fouqué's tale, 1811): a woman of the rivers and wells with blue-green skin, water-weed HAIR hung with drops and a gown that runs like a stream.",
        "woman", 1.68, "#8fb8bc", [cloth("evening-gown", "silk-azure")], hairc="#2f6a6a", seed=74, call="siren", parts=[*[ball(f"drop{i}", (0.25 - 0.28 * abs(i - 3), 0.95 - 0.1 * abs(i - 3), 0.28 * (i - 3)), 0.11, "#d8f0f4") for i in range(7)], *both(*line("lock", [(-0.1, 0.1, 0.9), (0.1, -1.3, 1.25), (0.45, -2.6, 1.2)], [0.26, 0.24, 0.06], "#3a7a74"), cone("finEar", (-0.05, 0.0, 0.85), (-0.7, 0.45, 1.7), 0.28, "#5a9a9c"))])


def golem():
    clay, dark = "#8a6a4a", "#6a4e34"
    return folk("THE GOLEM (2027-01-01), the man of CLAY whom Rabbi Loew is said to have shaped on the bank of the Vltava in 1580 to guard the Jews of Prague: heavy, faceless but for two hollows and a slit, he cannot speak; the word EMET, truth, stands on his brow, and when its first letter is wiped off MET remains, dead, and he is clay again. What is left of him lies, they say, in the attic of the Old-New Synagogue. 2.3 m.",
        "man", 2.3, seed=80, call="none", beast=head(clay, [seg("block", (0.0, 0.35, 0), (0.05, -0.55, 0), 0.92, 0.95, clay, k=0.15), seg("browc", (0.72, 0.42, -0.6), (0.72, 0.42, 0.6), 0.28, 0.28, clay, k=0.15), *both(ball("socket", (0.93, 0.12, 0.36), 0.2, "#241810"), ball("gleam", (1.06, 0.12, 0.36), 0.08, "#f0c060")), seg("nosec", (0.95, 0.2, 0), (1.08, -0.2, 0), 0.16, 0.22, clay, k=0.1), seg("slit", (1.02, -0.5, -0.38), (1.02, -0.5, 0.38), 0.07, 0.07, "#241810"),
            # (aleph, mem, tav: three signs cut in the brow, read from the right)
            *[seg(f"sign{i}", (1.0, a, z0), (1.0, b, z1), 0.035, 0.035, "#1c120a") for i, (z0, a, z1, b) in enumerate(((-0.42, 0.56, -0.2, 0.36), (-0.22, 0.56, -0.28, 0.46), (-0.42, 0.46, -0.38, 0.36), (-0.08, 0.36, -0.08, 0.54), (-0.08, 0.54, 0.12, 0.54), (0.12, 0.54, 0.12, 0.36), (0.24, 0.36, 0.24, 0.55), (0.22, 0.55, 0.44, 0.55), (0.44, 0.55, 0.44, 0.36)))]], clay, dark, 1.55, 1.12),
        parts=[*[ball(f"lump{i}", p, r, c, parent="chest", k=0.25) for i, (p, r, c) in enumerate((((0.2, 5.0, 1.9), 0.95, clay), ((0.2, 5.0, -1.9), 0.95, "#82623f"), ((0.9, 3.9, 0.8), 0.9, clay), ((0.9, 3.9, -0.8), 0.9, clay), ((0.8, 1.6, 0), 1.1, "#82623f")))], *[seg(f"crack{i}", p, q, 0.05, 0.03, "#3e2c1c", parent="chest") for i, (p, q) in enumerate((((1.95, 4.6, 0.3), (2.0, 3.6, -0.1)), ((2.0, 3.6, -0.1), (1.9, 2.9, 0.4))))]])


def green_knight():
    green = "#3f7a3a"
    return folk("THE GREEN KNIGHT (2027-01-01) of Sir Gawain and the Green Knight (England, about 1380), who rode into Arthur's hall at New Year GREEN from skin to hair to horse, a holly branch in one hand and a great AXE in the other, and asked for a blow in return for a blow a year later; beheaded, he picked his head up and reminded Gawain of the day.",
        "man", 2.05, "#5c9a52", [cloth("hose", "green"), {"garment": "mail"}, cloth("tabard", "green", "gold-braid"), {"garment": "belt"}, cloth("boots", "leather-dark", pattern="leather")], hairc="#2c5a2a", seed=90, physique="heroic", call="none",
        parts=beard("#2c5a2a", 1.6, 0.66) + [seg("axeHaft", (0.2, -7.6, 0.3), (0.2, 5.4, 0.3), 0.13, 0.13, "#4a6a34", parent="handR"), *[{"id": f"axeBlade{i}", "parent": "handR", "shape": "tri", "size": {"a": a, "b": b, "c": c, "r": 0.06}, "pos": [0, 0, 0], "color": col} for i, (a, b, c, col) in enumerate((([0.35, 3.6, -0.2], [0.35, 4.8, -0.2], [2.4, 5.8, -0.2], "#7aa06a"), ([0.35, 3.6, -0.2], [2.4, 5.8, -0.2], [2.7, 2.4, -0.2], "#7aa06a"), ([2.4, 5.8, -0.2], [3.05, 4.1, -0.2], [2.7, 2.4, -0.2], "#c8d4c0")))], *line("holly", [(0.1, -0.9, 0), (0.6, -0.4, 1.4), (1.2, 0.4, 2.3)], [0.09, 0.08, 0.05], "#5a4a2c", parent="handL"), *[ball(f"hollyLeaf{i}", p, 0.3, "#1f5a2a", parent="handL") for i, p in enumerate(((0.6, -0.1, 1.2), (0.5, -0.7, 1.7), (1.1, 0.6, 1.9), (1.3, 0.1, 2.3), (1.3, 0.8, 2.6)))], *[ball(f"berry{i}", p, 0.13, "#c8242a", parent="handL") for i, p in enumerate(((0.9, -0.1, 1.6), (1.0, 0.1, 1.9), (1.5, 0.5, 2.5)))], ring_band("#d8b040")])


def tengu():
    red = "#b83a28"
    return folk("TENGU (2027-01-01), the winged master of Japan's mountains, half crow and half hermit: a RED FACE with a nose a span long, white brows, crow's black WINGS, a mountain priest's robe and the little black cap on the brow, the fan of feathers that raises storms in his hand; proud men are reborn as tengu, and the boy Yoshitsune learnt the sword from their king Sojobo on Mount Kurama.",
        "man", 1.9, red, [cloth("kimono", "saffron"), cloth("hakama", "navy"), {"garment": "sandals"}], hairc="#d8d4cc", seed=54, old=True, call="crow", wing={"kind": "bird", "k": 1.1, "color": "#24242a", "tip": "#0e0e12", "warm": "#34343c", "rows": [7, 6, 5, 4, 1]},
        parts=[seg("longNose", (0.85, 0.02, 0), (2.5, 0.22, 0), 0.2, 0.17, red), *both(seg("browW", (0.95, 0.38, 0.1), (0.75, 0.55, 0.7), 0.13, 0.07, "#ece8e0")), *beard("#e4e0d8", 1.0, 0.4), seg("tokin", (0.72, 0.85, 0), (0.85, 1.25, 0), 0.34, 0.26, "#17161a"), seg("fanHaft", (0.1, -0.9, 0), (0.3, -0.9, 1.3), 0.09, 0.09, "#6a4a2a", parent="handR"), *[seg(f"fan{i}", (0.3, -0.9, 1.2), (0.3 + 1.5 * math.sin(math.radians(20 * (i - 3))), -0.9, 1.2 + 2.0 * math.cos(math.radians(20 * (i - 3)))), 0.1, 0.27, ("#e8e4da", "#3a3a40")[i % 2], parent="handR") for i in range(7)], *[ball(f"pompom{i}", p, 0.3, "#d86a2a", parent="chest") for i, p in enumerate(((1.75, 4.4, 0.75), (1.75, 4.4, -0.75), (1.85, 3.2, 0.7), (1.85, 3.2, -0.7)))]])


def nure_onna():
    return folk("NURE-ONNA (2027-01-01), the WET WOMAN of Japan's shores and rivers: a woman's pale head and arms, long black hair that is always dripping, and a SERPENT'S body behind her; she washes her hair at the water's edge, or asks a passer-by to hold her bundle, which grows as heavy as stone. Drawn by Toriyama Sekien in 1776.",
        "woman", 1.7, "#dcd6cc", [cloth("choli", "silk-white")], hairc="#0e0e12", seed=36, fishtail={"color": "#4a5a62", "fin": "#4a5a62", "snake": True, "k": 1.3}, call="snake",
        parts=[*both(*line("wet", [(-0.05, 0.3, 0.92), (0.3, -1.4, 1.2), (0.5, -3.3, 1.0), (0.55, -4.6, 0.8)], [0.3, 0.3, 0.22, 0.06], "#101014")), *line("wetB", [(-0.7, 0.3, 0), (-1.1, -1.8, 0), (-1.3, -4.2, 0)], [0.6, 0.62, 0.2], "#101014"), *line("tongue", [(0.95, -0.42, 0), (1.5, -0.5, 0), (1.9, -0.85, 0)], [0.06, 0.05, 0.03], "#b82a34")])


def tikbalang():
    hide, mane = "#4a3626", "#16120e"
    return folk("TIKBALANG (2027-01-01), the horse-man of the Philippines, at home in bamboo, balete trees and mountain passes: a tall bony man with a HORSE'S HEAD, mane and hoofs, limbs so long that his knees stand above his head when he squats; he leads travellers round and round until they turn their shirts inside out, and a bride's rain in sunshine is a tikbalang's wedding. Pluck the golden hairs of his mane and he serves you. 2.6 m.",
        "man", 2.6, seed=27, call="horse", wear=[cloth("loincloth", "madder")], beast=head(hide, [seg("neckMane", (-0.4, -0.3, 0), (-0.8, -2.0, 0), 0.55, 0.5, hide, k=0.3), seg("faceh", (0.35, 0.05, 0), (1.75, -0.95, 0), 0.72, 0.44, hide, k=0.25), ball("muzzleh", (1.9, -1.05, 0), 0.48, "#30241a", k=0.15), *both(ball("eyeh", (0.72, 0.28, 0.58), 0.18, "#e0a030"), ball("pupilh", (0.84, 0.28, 0.68), 0.1, "#0c0806"), ball("nostrilh", (2.2, -0.92, 0.24), 0.11, "#100a08"), cone("earh", (-0.15, 0.75, 0.42), (-0.2, 1.75, 0.62), 0.26, hide)), seg("lipg", (2.05, -1.35, -0.25), (2.05, -1.35, 0.25), 0.1, 0.1, "#1c120c"), *[seg(f"maneh{i}", (0.1 - 0.28 * i, 0.95 - 0.25 * i * i * 0.35, 0), (-0.55 - 0.4 * i, 0.55 - 0.85 * i, 0.35 * (-1) ** i), 0.3, 0.1, (mane, "#c8982e")[i == 2], k=0.05) for i in range(5)]], hide, "#14100c", 0.86, 1.2, hoof=True, tail=[seg("tail", (0, 0, 0), (-0.5, -2.8, 0), 0.24, 0.42, mane)]))


def manananggal():
    return folk("MANANANGGAL (2027-01-01), 'she who parts herself', of the Visayas in the Philippines: by day a fair woman, by night her upper half tears loose at the WAIST, spreads a bat's huge WINGS and flies out hunting, the legs left standing in the banana grove; salt or ash on them, and she cannot join herself again by sunrise. She hangs low in the air, her long hair loose, what trails below her wrapped in red.",
        "woman", 1.66, "#b88a66", [cloth("choli", "silk-white")], hairc="#0e0c0c", seed=42, wing={"kind": "bat", "k": 1.35, "bone": "#241a1a", "mem": "#4a2426", "claw": "#0e0a0a"}, fishtail={"color": "#7a2224", "fin": "#a8302c", "k": 0.34}, call="bat",
        parts=[*both(cone("fang", (0.97, -0.42, 0.14), (1.0, -0.72, 0.14), 0.045, "#f0ead8")), *line("tongue", [(0.95, -0.45, 0), (1.35, -0.9, 0), (1.3, -2.2, 0)], [0.06, 0.05, 0.02], "#c02a30"), *[cone(f"nail{s}{i}", (0.2 - 0.14 * i, -1.35, 0), (0.28 - 0.14 * i, -2.05, 0), 0.07, "#2a2020", parent=f"hand{s}") for s in "LR" for i in range(4)]])


def taweret():
    hide, gold = "#4a8a92", "#d8a838"
    return folk("TAWERET (2027-01-01), the Great One of Egypt's houses, who guards mothers and births: a HIPPOPOTAMUS standing upright with a round belly, hanging breasts, a lion's paws and a crocodile's back and tail, fierce so that evil keeps off; a striped wig, a low crown, and the SA, the knot of protection, under her hand. She was painted on beds and worn as a blue faience amulet by rich and poor.",
        "woman", 1.85, seed=66, call="hippo", beast=head(hide, [seg("wig", (-0.35, 0.3, 0), (-0.6, -1.9, 0), 0.95, 0.75, "#24406a"), *both(seg("wigLap", (-0.1, 0.1, 0.95), (0.35, -2.0, 0.95), 0.42, 0.34, "#24406a"), *[seg(f"wigBand{i}", (0.1 + 0.12 * i, -0.5 - 0.5 * i, 0.62), (0.1 + 0.12 * i, -0.5 - 0.5 * i, 1.3), 0.18, 0.18, gold) for i in range(3)], ball("eyet", (0.62, 0.55, 0.52), 0.2, "#f0e8d0"), ball("pupilt", (0.76, 0.58, 0.58), 0.11, "#14100c"), ball("nostrilt", (2.05, 0.18, 0.3), 0.12, "#1c3a40"), cone("eart", (-0.1, 0.8, 0.55), (-0.15, 1.35, 0.8), 0.2, hide), cone("tuskt", (1.75, -0.55, 0.36), (1.8, -0.1, 0.4), 0.1, "#ece4cc")), seg("snoutt", (0.4, 0.05, 0), (1.5, -0.15, 0), 0.78, 0.78, hide, k=0.25), seg("jawt", (0.4, -0.5, 0), (1.5, -0.72, 0), 0.5, 0.55, "#3e7a82", k=0.15), seg("crownT", (-0.1, 0.85, 0), (-0.1, 1.5, 0), 0.62, 0.72, gold)], hide, "#b88a42", 1.35, 1.2),
        parts=[ball("bellyT", (0.95, 1.6, 0), 1.9, "#c8a86a", parent="chest", k=0.4), *both(seg("breastT", (1.2, 4.0, 0.7), (1.75, 2.7, 0.85), 0.5, 0.45, hide, parent="chest", k=0.15)), *line("crocBack", [(-0.9, 5.6, 0), (-1.9, 3.2, 0), (-1.9, 0.6, 0), (-1.7, -4.0, 0), (-1.9, -8.2, 0)], [0.5, 0.75, 0.8, 0.5, 0.15], "#3a5a34", parent="chest"), *[cone(f"scuteT{i}", (-1.5 - 0.35 * min(i, 2), 5.0 - 1.35 * i, 0), (-2.9 - 0.1 * (i % 2), 4.7 - 1.35 * i, 0), 0.34, "#2c4828", parent="chest") for i in range(8)],
               *line("sa", [(0.5, -9.6, 0), (0.5, -4.2, 0)], [0.2, 0.2], gold, parent="handL"), *line("saLoop", [(0.5, -4.2, 0), (0.5, -3.0, 0.75), (0.5, -1.7, 0.6), (0.5, -1.2, 0), (0.5, -1.7, -0.6), (0.5, -3.0, -0.75), (0.5, -4.2, 0)], [0.17] * 7, gold, parent="handL")])


TALES = {"medusa": medusa, "siren": siren, "scylla": scylla, "typhon": typhon, "echidna": echidna, "geryon": geryon, "hecatoncheir": hecatoncheir, "graeae": graeae, "selkie": selkie, "vodnik": vodnik, "kappa": kappa, "leshy": leshy, "domovoi": domovoi, "kobold": kobold, "goblin": goblin, "gnome": gnome,
         "leprechaun": leprechaun, "pixie": pixie, "cert": cert, "krampus": krampus, "grendel": grendel, "sylph": sylph, "undine": undine, "golem": golem, "green-knight": green_knight, "tengu": tengu, "nure-onna": nure_onna, "tikbalang": tikbalang, "manananggal": manananggal, "taweret": taweret}


def publish(makers, names, after):
    """write them (`names`, or all), each listed in the catalogue after the one before it"""
    for k, make in makers.items():
        path = f"creatures/monsters/{k}"
        if not names or k in names:
            creaturefold.write(os.path.join(ROOT, "assets", path + ".json"), {"name": k, **make()})
            if f'"{path}"' not in open(os.path.join(ROOT, "assets/index.json"), encoding="utf-8").read():
                subprocess.run([sys.executable, os.path.join(ROOT, "code/tools/register.py"), path, "--after", f"creatures/monsters/{after}"], check=True)
        after = k


if __name__ == "__main__":
    publish(TALES, sys.argv[1:], "troll")
