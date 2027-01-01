"""PENA PALACE, Sintra, written out: python3 code/tools/archgen/pena.py (the New Palace: pena_palace.py; the monastery, chapel, terraces, kitchen: pena_old.py; the way
up and the hill: pena_site.py; vaults, stucco, furniture: pena_rooms.py; colours and files: pena_paint.py; the masonry: pena_kit.py)"""
import os
import pena_site as S
import pena_paint
if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pena_rooms.py")): import pena_rooms as I
else: I = None

ABOUT = ("PENA PALACE, Sintra, AS IT STANDS TODAY, in the colours restored in the 1990s: the Hieronymite monastery of 1511 with its clock tower, red; the New Palace, yellow, that Ferdinand II and Baron von Eschwege built beside it in 1838-54 (planned 1838, "
         "roofed in the 1840s, the interiors to about 1870), its front in blue-violet tiles; the Triton arch, the Arches Yard, the Queen's Terrace, the ramparts and the hilltop of granite. Up the road, under the lower arch, over the forecourt, through the gate of pointed stones "
         "and the tunnel to the terrace; by the Triton arch into the yard and the palace. Plans after the measured drawings 1:1000 in a University of Porto thesis (repositorio-aberto.up.pt 10216/172279) and OpenStreetMap " + pena_paint.ATTR + "; heights scaled from photographs. (code/tools/archgen/pena.py)")
S.W.finish(); S.Y.flush()
for f in getattr(I, "AFTER", [])[:int(os.environ.get("N", 99))]: f()
S.Y.flush()
pena_paint.write(S.Y, S.W, {"about": ABOUT, "signature": ["great dome", "Triton", "coral of the Triton arch", "clock faces", "violet tile", "red wall", "pointed stones"], "facts": {"great dome": {"parts": ["great dome"], "top": 43.0, "src": "28 m over the terrace, scaled from photographs"}}, "frames": [S.M, S.C], "items": getattr(I, "ITEMS", []), "late": getattr(I, "LATE_", ())})
L = [(len(d.get("faces", [])) // 3 * len(d["at"]), n, len(d["at"])) for n, d, _ in S.Y.parts]; print("parts", len(L), "tris", sum(l[0] for l in L)); [print(" ", *l) for l in sorted(L)[::-1][:40]] if os.environ.get("V") else None
