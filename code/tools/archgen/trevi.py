"""THE TREVI FOUNTAIN, ROME (2026-12-25): python3 code/tools/archgen/trevi.py -- writes assets/architecture/trevi-fountain.json, its finish, its doors and patterns.

trevi_kit      the facade's frame, the levels, OpenStreetMap's outlines        trevi_clay     carving: limbs melted together, cloth, leaves; drawings of a mesh
trevi_figures  Oceanus, tritons, sea horses, virtues, seasons, Fames, reliefs  trevi_rock     the cliff, the shells, the basins, the plants  trevi_water  the running water
trevi_front    Salvi's front                                                   trevi_palace   the Palazzo Poli and its rooms
trevi_site     steps, piazza, lamps                                           trevi_paint  colours, files
(trevi_vicus, the excavation of the Vicus Caprarius a street away, is not built since 2026-12-30: the fountain and its palace alone)
TREVI_CACHE=<folder> keeps the carved pieces between runs (without it a run takes some ten minutes)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from trevi_kit import *
import trevi_front, trevi_palace, trevi_rock, trevi_site, trevi_paint

Y = Yard(); trevi_rock.build(Y); trevi_front.build(Y); trevi_palace.masses(Y); trevi_palace.rooms(Y); trevi_site.build(Y); Y.flush()
items = [(f"{k.split('/')[-1]} {i + 1}", {"type": "item", "item": k, "at": at, **({"params": dict(p)} if p else {})}) for i, ((k, p), at) in enumerate(sorted(trevi_palace.ITEMS.items()))]
tri = {}
for n, d, _ in Y.parts: k = d["at"] and len(d["at"]) * (len(d["faces"]) // 3 if d["type"] == "mesh" else 12); tri[n] = k
print("triangles", sum(tri.values()), sorted(((v, k) for k, v in tri.items()), reverse=True)[:40])
trevi_paint.write(Y, items, trevi_palace.DOORS, trevi_palace.interiors(), [[-22.5, 0, 24.9, 28.6]])
