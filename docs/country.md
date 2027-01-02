# The country: the world past the home square

The home square (`GROUND`, side 2R, about 600-1500 m) is the grown map with its town and its monument. From its border on the land
goes on without an end: it is worked out as the traveller goes, from the world's seed alone, so the same seed gives the same country.
`?country=0` leaves it out.

| file (`code/js/country/`) | what it does | runs |
|---|---|---|
| `land.js` | the plan, pure: heights, water, places, roads, bridges at any (x, z) | page and workers |
| `tiles.js` | one tile's arrays: ground, lakes and sea, roads, trees; the river's stretches | worker (river: page) |
| `cover.js` | which tiles cover the view: a quadtree round the eye, fine near, coarse far; pure, tested by test/countrycheck.mjs | page |
| `worker.js`, `country.js` | makes the tiles; puts them in the scene | worker, page |
| `towns.js` | a town's plan: its trees, its houses along the streets, church, well and market at the crossing, plots behind | page, worker (the trees) |
| `townsfolk.js` | a company of people, hens and a dog, dealt out to the nearest place within 230 m | page |
| `walk.js` | a figure put somewhere, turned, walked toward a point: shared by the three that use it | page |
| `wayfarers.js` | a few people on the roads, 110 to 260 m off when they are dealt out | page |
| `fields.js` | the ploughland round a town: which field lies where, what grows on it, its rows of plants and the canopy that closes them, in the nearest tiles; a field ends in a clean edge along the town, a road or water | worker |
| `cropmat.js` | how the standing crops look: grain and leafy plants cut out of upright ribbons, in the wind; stubble after the harvest, nothing under snow | page |
| `herds.js` | the animals: a haunt in nearly every square of the land (large beasts 120 m, small ones 52 m, birds on the wing 240 m); the same companies live in whichever are near | page |
| `stray.js` | the one animal an errand is about: out where it was lost, then at the traveller's heels | page |
| `country/streetlights.js` | the street lights of its towns: posts along the streets, of the period's kind (`assets/world/streetlights.json`: torch, lantern, stone lantern, gas, electric), handed to the night's glow |
| `names.js` | what a place is called: its landmark's name, or one made of `assets/world/placenames.json` | page |
| `chart.js` | a square of the land as a map's picture | worker (home: page) |
| `places.js`, `builders.js`, `build_worker.js` | towns, monuments and bridges as they come into sight; `builders.js` hands the work to the workers, and has the houses of the towns made ahead while the home is built | page, up to 3 workers (one in play) |
| `drape.js` | a road's strip cut along the ground mesh's own triangles, so it never sinks into it | worker |
| `farshape.js` | a building's far shape: a few hundred to 11,000 triangles | worker |
| `woods.js` | real trees within 170 m; beyond, the same trees as cards with their portraits (`plants/portraits.js`): one fixed kind, size and place each, thinned with distance | page |

## The plan (`land.js`)
- **Heights**: rolling country of its own, blended over 280 m with the height at the home's border. The river runs on west and east,
  a coast runs on along its line.
- **Places**: cells of max(820, 2.3 R) metres, one place or none in each. The eight cells round the home are dealt a fixed hand
  (3 monuments, 3 towns, a hamlet, a lake); farther out by chance.
- **Monuments** come from the period's landmarks in a shuffled order, none twice within 5 km of the home. Left out: those that stand in
  water, that are bridges, that are wider than 420 m or slow to assemble (`assets/world/monuments.json`, made by
  `code/tools/monumentsizes.mjs`).
- **Every size of tile carries its roads**, to the edge of sight; `test/countrycheck.mjs` steps along them all and wants paving under each step.
- **The river's channel is cut last**, into whatever stands there -- a place's levelled ground, a road's shoulder (`land.js` `channel`): before, 29 of 60 worlds had it dry somewhere.
- **Roads** join neighbouring places and the ends of the home's highway. At a monument they go on round its ground to the middle of its front
  (`approaches`). Where one crosses the river it does so straight, over
  `village/bridge` (`bridgesIn`).

## Without a stutter
Everything dear is done in workers or cut into steps of a few milliseconds: one tile is put in a frame, a building's meshes are made
one at a time and first drawn 3 km under the ground (`warm`), one more a frame, so that its shaders are ready when it is shown.
An `InstancedMesh`'s count is written into its shader up to 1024, so sets keep a fixed size. `haste` on both streams is the pace: 1 in
play, 6 behind the loading screen (`play/loading.js`), which waits for all within 1300 m, 9 s at most.

**The workers are paced too** (`places.js` `PACE`). On a graphics chip that shares the processor's memory, three builders at work
halved the frame rate for 40 s after every arrival (40-79 ms a frame for 23-34). So in play one builder works at a time, and after a
building that is only seen from afar it rests as long as it took; what the traveller is about to reach is built without a rest.
Behind the loading screen and a journey's veil all of them run.

## The seasons
The far shapes follow the seasons like the near ones: snow on far roofs (`places.js farMaterial`), far trees' portraits gold and
russet in autumn, twigs in the snow (taken anew when the season or the snow changes), the crops stubble after the harvest and gone under snow (`cropmat.js`).

## Towns
A town is built of the home town's own models: its dwellings, church, well, market and the plots of its farms (hen yard, haystacks,
dovecote ...: `index.html`, "THE COUNTRY"). The garden trees are decided first, from the place alone, so that the worker can plant
them; whatever is built keeps off them. A far shape of an open plot includes its furnishings (`open`).

## Life between the places
Which animals: `assets/world/fauna.json`, `country` of the period's region and how many go together: `kept` ones within
620 m of a town, and on the `open` land, in the `woods`, at the `shore` and in the `sky` by day and by `night` the wild ones; `countryKinds` says
how many kinds of each a world has (`fauna.js countryCompanies`). The shy ones run when the traveller comes close, birds fly up. They live on
the home square's open land too (`index.html homeGround`). `test/countrycheck.mjs` holds most squares to having something. Which people: the period's own (`COMPANY.roads`). Neither is on the clock two players share: each sees
his own.

## By night
Three quarters of a town's houses have lamplight in their windows: `places.js` hands the windows of a town within 1300 m to
`sky/nightglow.js` `light()`, one geometry a town. A third of the people are out of doors.

## Finding the way
`play/finds.js` keeps the places the traveller has come into (browser storage, one list a world) and names each as it is reached.
`play/atlas.js` is the map (key 1): the land, the roads, the marks. A click on a place found travels there, on another sets
`finds.goal`: an arrow and the metres at the top of the picture.

## Errands
In each town one of the people keeps to the crossing (`townsfolk.js` `host`) and has something to ask (`play/errands.js`, the words in
`assets/world/errands.json`): carry a letter to a town within 1700 m, go and see a monument and come back to tell of it, or bring
home an animal that strayed (`country/stray.js`: it grazes where it was lost, and once found walks at the traveller's heels). E takes it on, the arrow leads there, and for thanks a place not yet found, a monument first, is named on the map (`finds.tell`, in italics). Whoever is met on
the roads (`wayfarers.js` `near`) stands still and tells of the nearest place not yet known. One errand at a time, kept with the world in the browser's storage.

## Seen from far off
People smaller than `SPECK` of the picture are not drawn at all (`engine/composite.js`); past 300 m they are posed every 12th frame;
past 70 m a head is a run-together shape of some hundred triangles (`people/heads.js` `SPECK`, `engine/coarse.js`); past 45 m no
necklace is drawn (`people/jewels.js`).

## Going in
A house within 45 m has its floors and walls (`arch/fields.js`) among the page's height fields and collider sites, a monument while it
is whole. Its doors stand ajar.

Check: `node test/countrycheck.mjs`.
