# The branch line and the sealed roads' markings (2026-12-31)

| file | what it does |
|---|---|
| `code/js/land/railway.js` | plans the line between two stations, before the ground is built. Pure |
| `code/js/land/paths.js`, `ground.js` | cut the land along it: a bed with banks |
| `code/js/town/trains.js` | the track, the crossings' barriers, and the train, which you can ride |
| `code/js/land/roadmarks.js` | zebra crossings, give-way lines, and where their signs stand |

## How the line is planned
A search over (place, heading), cheapest first, growing the line by one step at a time, straight on or on the arc of the least radius.
The line's own level is part of the search: the ground may rise faster than a train can climb, and the difference is a cutting.

- Limits (`RAIL`): grade at most 4 %, at least 240 m long, no cut deeper than 8 m, never close along a cliff, never close to itself.
- Earthwork costs, so the line goes round a hill where that is cheaper. A lane may be crossed, at a price: a level crossing.
- Each sample carries how wide its banks run out. The ground uses that width, so a deep cut has a slope and not a wall.
- Up to 40 starting places are tried. **A world where none works has no railway**: 8 of the 9 worlds tried have one.
- `?railway=0` leaves it out.

## The train
Steam in the industrial period, diesel in the modern. It is where the world's clock has it, so everyone in a shared world sees it in the same place.
Its carriages are moving floors: walk in from the platform while the doors stand open.
