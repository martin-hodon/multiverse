# Beasts called up, and being one (2026-12-31)

**Key 2** opens the panel: a mount to call up beside you, or a creature to be. The kinds are listed in `assets/world/beasts.json`.

| file (`code/js/`) | what it does |
|---|---|
| `play/beasts.js` | the panel |
| `play/guests.js` | puts a creature into the world near you on open, dry ground with room for it; past a few, the one longest unused goes again |
| `play/body.js` | the body you are in: radius, step, height, eyes, jump, pace. The walk and the walls ask only this |
| `play/chase.js` | the view from behind (**3**, on foot as well; **C** too on a mount or as a creature); the camera is moved for the picture alone |

- **Pace by leg length.** A creature walks and runs at speeds of equal Froude number (v² / leg), so a mouse scurries and a giraffe strides.
  Winged ones fly (E up, Q down).
- **A small body** goes through what is open to it and hops up a stair that a person steps.
- **A new kind**: add its species name to `beasts.json`; nothing else is needed if the species exists.

## Mouths
`creatures/mouths.js` gives a sculpted creature a mouth without modelling it again: the closed skin is cut along the lips and what lies
under the cut hangs on one more bone, the jaw. A bird's bill is two horns already; its lower one turns whole. Shut, the animal is unchanged to
the last vertex. `creatures/chewing.js` opens it, reading what the animal is doing: grazing and chewing, pecking, calling, yawning.
An animal with no head shape to cut (insects, snails) has no mouth: `mouthSpec` returns null.

In the viewer, "doing" beside walk and fly (key G; `viewer/doing.js`) shows a creature grazing, pecking, calling, yawning, or its mouth
held open by a slider: only what it can do is offered.

## Grazing
`graze` in an asset, from 0.4 on, brings a four-legged beast's muzzle down to the ground: `engine/graze.js` works out once, from its own
skeleton, how far its neck swings, its face turns, its neck stretches and its forequarters come down (the forelegs fold by it), until the
lowest of the face meets the ground. A short-necked beast stops a hand or two above it, in the grass. Below 0.4 it is only a nod of so many
radians (a monkey, a weasel looking down). `an.nodT = -graze` sends the head down, 0 brings it up.

## In the trees
`wildlife/treeways.js` finds what a climber can stand on: trunks, near-level boughs joined into lines, and the leaps between them.
`wildlife/treefolk.js` sends squirrels, monkeys and apes along them, in legs from place to place; a troop keeps to the trees round its home.
