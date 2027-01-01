# Running water (2026-12-31)

Fountains, cascades, waterfalls: all of it drawn on the GPU from the clock; per frame only uniforms change.

| file | what it does |
|---|---|
| `code/js/water/waterworks.js` | draws: strands (jets), falls (sheets), pools, froth, spray |
| `code/js/water/fountains.js` | a building's `flow` markers as what the waterworks draw; its head lists every `kind` (jet, spray, fall, pool, sheet, oval, ring, row, rim, basin). Pure |
| `code/js/water/show.js` | how high each jet stands and in what light, second by second: a marker's `play: [show, ring, angle]` |
| `code/js/water/cataracts.js` | the grown map's own waterfalls, found from its water heights. Pure |
| `code/js/water/watervoices.js` | how loud all of it is from where you stand: `{ roar, splash }`, played by `sound/environment.js`. Pure |
| `code/js/viewer/water.js` | the same water on the viewers' stands (assets.html, arch_lab.html) |
| `code/js/sky/searchlights.js` | beams in the night sky (`searchlight` markers), such as the Palau Nacional's nine |

- **A jet's water keeps the speed its spout gave it.** What is drawn left the spout `tau` seconds ago, so a jet that swells or drops
  sends the change up its own water.
- **Frost** (`W.update(t, { ice })`): the clock slows as the ice grows and stops; from half frozen on jets, froth and spray are gone.
- **A curved lip** (`rim`) is many short falls. They are marked `joined` (a negative width in the shader), so no seam shows between them.

## Giving a building water
Put `flow` markers in its definition, heights at the water's top: `{ "type": "marker", "role": "flow", "at": [[x, y, z, yaw]],
"data": { "kind": "fall", "w": 13, "h": 1.2, "out": 0.8 } }`. A list in `data` gives each copy its own value. Do not draw jets as cones.

`code/tools/archgen/waters.py` does this for 26 monuments from its tables (SURFACES, JETS, GONE, MORE). It replaces only its own parts and
can be run again. Written by their own scripts instead: the Trevi fountain (`trevi_*.py`), Montjuïc (`montjuic.py`), the Belvedere (`belvedere_lower.py`).

## Montjuïc
The whole chain as one landmark: the Magic Fountain at the foot, the cascades and stairs, the Palau Nacional above with its searchlights.
By night the fountain plays the show `magic`, and the town's fireworks go up over it.

To look: `code/html/arch_lab.html?def=montjuic&finish=1`, or the world with `?monument=montjuic&night=1`.
