"""The Pantheon's marbles (2026-12-26): the revetment of its lower zone and its attic in pavonazzetto, giallo antico, porphyry and
serpentine, and the brick of the drum with its relieving arches. After Piranesi's and Desgodetz's plates of the interior before
1747, the attic as restored over one bay in the 1930s: ESTIMATED in its measures.   python3 code/tools/archgen/pantheon_paint.py"""
import math, json, os
from paintkit import add_patterns, R, veins, slab, disc, ROOT
#        0 pavonazzetto 1 its vein  2 giallo   3 its vein 4 porphyry 5 serpentine 6 white    7 white's vein
MARBLE = ["#d8ccc6", "#8d7480", "#cf9f58", "#a8743a", "#6b2e35", "#4c6650", "#e6e0d4", "#b9b0a4"]
wall = {"size": [2.8, 10.2], "palette": MARBLE, "ground": 0, "res": 2048, "_about": "the Pantheon's lower zone, a bay of its revetment: a serpentine-green plinth, a dado, a tall slab of giallo antico with a porphyry roundel over it, a pavonazzetto field above",
        "layers": [veins(0, 1, .9, .7), R(2.8, .55, 0, -4.825, 5), R(2.8, .12, 0, -4.49, 6),
                   *slab(2.3, 1.0, 0, -3.75, 4, 4, edge=6), R(2.8, .16, 0, -3.02, 6),
                   *slab(2.2, 3.1, 0, -1.2, 2, 3, .7, .7, edge=6, t=.09), *slab(2.2, 1.9, 0, 1.65, 6, 7, .8, .6, edge=5, t=.07), *disc(.72, 0, 1.65, 4, 2, .08),
                   R(2.8, .14, 0, 2.86, 6), *slab(2.2, 1.7, 0, 4.0, 2, 3, .7, .7, edge=4, t=.07)]}
AH = 21.7 - .6 - 10.2 - 2.2
AW = 2 * math.pi * 22.2 / 32                  # half a bay of the attic at its ring's outer face: a panel between two pilasters, then the window's plain field
attic = {"size": [round(2 * AW, 4), AH], "palette": MARBLE, "ground": 6, "res": 2048, "_about": "the attic, a bay: four slender porphyry pilasters with white capitals, panels of pavonazzetto and giallo between them, and a plain field where the blind window stands",
         "layers": [veins(6, 7, .8, .5), R(2 * AW, .5, 0, -AH / 2 + .25, 5), R(2 * AW, .1, 0, -AH / 2 + .55, 2), R(2 * AW, .3, 0, 3.75, 4),
                    *[q for x in (-1.95, 1.95, -3.85, 3.85) for q in (R(.34, 6.6, x, -.2, 4), R(.46, .42, x, 3.25, 6), R(.46, .2, x, -3.55, 6))],
                    *[q for x in (-2.9, 2.9) for q in (*slab(1.2, 3.0, x, -1.85, 0, 1, .9, .8, edge=4, t=.06), *slab(1.2, 1.9, x, .95, 2, 3, .7, .7, edge=5, t=.06), *slab(1.2, .9, x, 2.75, 0, 1, .9, .8, edge=4, t=.05))]]}
frieze = {"size": [2.4, .75], "palette": MARBLE, "ground": 4, "_about": "the frieze's porphyry between white fillets",
          "layers": [{"field": "speckle", "colors": [4, 1], "grain": .012, "amount": .35}, R(2.4, .05, 0, .35, 6), R(2.4, .05, 0, -.35, 6)]}
# THE DRUM'S BRICK, with the great relieving arch over each of the hollows in the wall: two rings of bipedales on edge
W, H, n = 27.9 * 2 * math.pi / 8, 9.3, 34
ring = lambda r, d, k0: [{"shape": "rect", "w": d, "h": .2, "rot": round(math.degrees(a), 2), "at": [round((r) * math.cos(a), 3), round(-H / 2 + .2 + r * math.sin(a), 3)], "fill": 2 if (k + k0) % 2 else 3}
                         for k in range(n) for a in [math.pi * (k + .5) / n]]
brick = {"size": [round(W / 8, 4), 1.2], "palette": "roman-brick"}
drum = {"size": [round(W, 4), H], "palette": "roman-brick", "ground": 0, "res": 2048, "_about": "the Pantheon's brick face with a great relieving arch in it, two rings of tiles on edge",
        "layers": [{"use": "stone/brick", "shape": "rect", "w": round(W, 4), "h": H, "at": [0, 0]}, *ring(4.6, .56, 0), *ring(5.2, .56, 1)]}
add_patterns("panels", {"pantheon wall": wall, "pantheon attic": attic, "pantheon frieze": frieze, "pantheon drum": drum})

P = lambda parts, pattern, palette=None, about=None, **kw: {"parts": parts, **kw, "pattern": pattern, **({"palette": palette} if palette else {}), **({"_about": about} if about else {})}
gods = ["aedicula pediments", "aedicula round pediments"]
rules = [
    P("inner columns shafts", "stone/granite", "granite-red", "rose granite of Aswan"), P("front columns shafts", "stone/granite", "granite", "grey granite of Mons Claudianus"),
    {"parts": "inscription", "color": "#8a6a34", "accent": "#5f4722", "pat": "plain", "_about": "the letters of gilt bronze"},
    P(["niche columns shafts", "niche pilasters"], "stone/fluted", MARBLE[2:4] + [MARBLE[3], MARBLE[2]], "fluted giallo antico"),
    P("aedicula columns shafts", "stone/granite", ["#6b2e35", "#5a262d", "#7d3b42", "#4b1f26"], "porphyry"),
    P([f"{c} {q}" for c in ("niche columns", "aedicula columns") for q in ("bases", "capitals", "abaci")] + ["aedicula columns entablature", "attic inner surrounds", *gods, "interior architrave", "interior cornice", "attic cornice"], "stone/marble", "carrara", "white marble: bases, capitals, the entablature, the aediculae"),
    P("aediculae", "stone/revetment", "marble-rose"),
    P("interior frieze", "panels/pantheon frieze", None, "the porphyry frieze", align="part"),
    P(["dome", "pediment", "upper pediment"], "roofs/sheet metal", "lead", surface="roof"),
    P("dome", "stone/plaster", "marble-grey", "the coffered dome inside: bare concrete"),
    P(["pediment rake", "upper pediment rake", "kind:moulding"], "stone/ashlar fine", "carrara", "the cornices: marble, on the brick"),
    P(["outer wall", "entrance"], "panels/pantheon drum", None, "the brick with its relieving arches", surface="wall", side="out", above=12.4),
    P(["outer wall", "entrance", "drum", "step", "intermediate block"], "stone/brick", "roman-brick", surface="wall", side="out"),
    P("square", "floors/flagstones", "travertine"),
    P("attic back", "stone/marble", "marble-grey", "the blind windows' backs", surface="wall", side="in"),
    P("attic inner", "panels/pantheon attic", None, "the attic's panels and pilasters", surface="wall", side="in", align="part"),
    P(["niches", "niche piers", "entrance and apse"], "panels/pantheon wall", None, "the revetment of the lower zone", surface="wall", side="in", align="part"),
    {"surface": "ceiling", "side": "in", "pattern": "stone/plaster", "palette": "marble-grey"},
    {"surface": "floor", "side": "in", "pattern": "floors/opus sectile", "palette": "porphyry"},
    {"surface": "floor", "pattern": "floors/flagstones", "palette": "travertine"},
    {"surface": "wall", "side": "in", "pattern": "stone/revetment", "palette": "marble-rose"},
    {"surface": "wall", "pattern": "stone/ashlar fine", "palette": "carrara"},
]
f = os.path.join(ROOT, "assets/finishes/pantheon.json"); d = json.load(open(f)); d["rules"] = rules
d["_about"] = ("The Pantheon in Hadrian's marbles: brick-faced concrete outside with its relieving arches, the portico in white marble on columns of grey granite (rose behind), bronze letters on "
               "its frieze; inside, a revetment of giallo antico, pavonazzetto, porphyry and serpentine by zones, fluted giallo columns, the coffered dome grey, the floor its discs and squares.")
open(f, "w").write(json.dumps(d, indent=1) + "\n")
