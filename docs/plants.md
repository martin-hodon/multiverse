# Plants: trees, bushes and flowers

The world's trees, bushes and flowers are GROWN at load from species data, MESHED at a few levels of detail, and
PAINTED into textures on a canvas. There are no model or image files. The engine replaced the old `makeTree` and
leaf cards of flora.js and foliage.js, and the flowergen items, on 2026-11-18. The aims: a realistic forest of about
a thousand trees at about 5,000 triangles a tree nearest, see-through leaves only up close, and leaves baked into
textures everywhere else.

    assets/plants/      the species DATA: trees/*.json, bush.json (with its fruits), climbers/*.json, flowers/*.json -- shown and
                        edited live in the asset manager (assets.html, "Plants")
    code/js/plants/species.js   the species' parameters documented, and the JSON turned into the engine's form (speciesDef)
    code/js/plants/grow.js      a skeleton from a species and a seed: branches (polylines with radii), twig sprays, prickles
    code/js/plants/mesh.js      a skeleton into triangles: wood tubes, spray cards; per level of detail
    code/js/plants/bake.js      the textures: bark (albedo + normal), each species' spray atlas (sprays, flower, fruit, filled)
    code/js/plants/render.js    the PLANT FIELD: kinds, variants, instancing, culling, LOD cross-fade, the WGSL shaders
    code/js/plants/portraits.js FAR TREES: every kind's variants photographed from 8 sides and 3 heights into one atlas; a card shows the views nearest the eye's, mixed
    code/js/plants/grow.js      (also the climbers: a support -- supportOf -- and stems crept over it, twined round its posts)
    code/js/plants/flowers.js   the flowers: seventy-seven kinds grown and painted (houseplants in pots), one atlas, one material
    grove.html          the lab: every species twice, the bushes, the flowers in a row and a meadow; ?forest=1000,
                        ?kinds=olive,yew (only those species), ?lod=0/1/2 (one level forced)
    code/tools/pshot.py      headless screenshots, timings and a JS profile (see its docstring)

## The trees

`species.js` documents every parameter in its header. There are 102 species (TREES, with the shrubs):

| habit | what it is | species |
|---|---|---|
| broad | a trunk forking into leaders | oak, maple, apple, cherry, yew, olive, plane, horse chestnut (`chestnut`), jacaranda, acacia, citrus, linden, persimmon, paulownia, avocado, cacao, flame tree (`delonix`), silk tree (`albizia`), beech, ash, fig, eucalyptus (hanging sickle leaves, peeling gum bark), pear and plum (orchard: the apple's and the cherry's sprays, FRUIT_LOOK pear and plum), hornbeam (a fluted grey `muscle` trunk: trunk.flute), mango (`mango`: whorled dark leaves, fruit on long stalks), walnut and rowan (`compound` pinnate sprays: the walnut's green husks, the rowan's cream corymbs and scarlet berry bunches), cedar of Lebanon (`cedar`: level tiers, an umbrella crown), elm (a vase: `inverse` crown), mulberry, podocarpus (`podocarpus`: long narrow leaves in spirals, seeds on red fleshy feet), hawthorn (`hawthorn`: lobed leaves, thorns, white May heads, red haws), laburnum and robinia (the `compound` spray's hanging `raceme`s and `pods`), tree of heaven (`ailanthus`: `compound` with `samaras`), jackfruit (`jackfruit`; its fruit `pods` bodies, `look` "jack"), teak (`teak`: huge leaves, clouds of white flowers), pomegranate (`pomegranate`: scarlet flowers out of fleshy calyx urns, red fruit with the calyx's crown -- fruit() `crown`), bay laurel (`laurel`: dark glossy lance leaves, a dense flame crown of many stems, fluffy cream flowers, black berries) |
| excurrent | one leader to the top | birch, pine, spruce, cypress, magnolia, tulip tree (`tuliptree`), monkey puzzle (`araucaria`), ginkgo, silver fir (`fir`), Lombardy poplar (`poplar`: a flame crown, steep limbs), larch (the cedar's tufted spray, gold in autumn and bare in winter), giant sequoia (`sequoia`) and coast redwood (`redwood`), bald cypress (`baldcypress`: a flared, fluted foot and knees), dawn redwood (`metasequoia`), Wollemi pine (`wollemia`: unbranched ropes of leaves), Douglas fir (`douglas`), Archaeopteris (extinct: fern fronds on a conifer's limbs), Greek juniper (`juniper`: cord spray, blue berry-cones, fibrous bark), arborvitae (`thuja`: a column of flat cord sprays held upright), Japanese cedar (`cryptomeria`), Calamites (extinct: a giant horsetail, the `whorls` spray on a ribbed, jointed trunk), eastern hemlock (`hemlock`: the `feather` spray, a nodding leader -- `trunk.nod`), black alder (`alder`: round leaves, catkins, little woody cones) |
| weeping | broad, the outer levels hanging | willow |
| palm | a bare bole and fronds | date palm (`palm`), coconut palm (`coconut`), fan palm (`fanpalm`), banana (its paddle leaves are fronds, torn along their veins), tree fern (`treefern`: bipinnate fronds, a skirt, fiddleheads), cycad (`cycad`: stiff fronds round a cone), Mexican fan palm (`washingtonia`: tall and slim, a petticoat), fishtail palm (`fishtail`: twice-divided fronds, wedge leaflets -- the fern spray's `fish`), papaya (`papaya`: palmate lobed leaves on a fan frond -- bake.js `palmateLeaf` -- and its fruit as `nuts` bodies), dwarf fan palm (`chamaerops`: a CLUMP of short leaning stems -- `trunk.clump` -- stiff grey fans split to near the stalk into straps), windmill palm (`trachycarpus`: one slim trunk in a fibre mat -- bark `palmfibre` -- thicker up top, a round head of fans, a few dead ones hanging) |
| bottle | broad on a swollen bole | ceiba (*Ceiba speciosa*), baobab |
| forking | forks of forks, sword-leaf rosettes at the ends | dragon blood tree (`dragon`), Joshua tree (`joshua`), Lepidodendron (extinct: a scale tree, grass-leaf tufts on its forks), giant yucca (`yucca`: white flower panicles, bodies), ponytail palm (`ponytail`: a swollen foot, drooping rosettes) |
| shrub | stems from the ground | bougainvillea (`bougainvillea`: magenta bracts), box (`box`: clipped into a ball -- `crown.clip`), lilac (`lilac`: purple panicles), oleander, hibiscus, hydrangea, rhododendron, hazel, grapevine (`grape`), kiwi vine (`kiwi`), bamboo (canes), elder (`elder`: the `compound` spray of five leaflets with flat cream `umbel`s, in fruit the umbels hanging heavy with black berries), tea (`tea`: a waist-high bush clipped to a flat-topped plucking table -- `crown.clip` with `p` 4 -- dark glossy toothed leaves, the pale flush of two leaves and a bud on every shoot, white flowers with golden bosses, green capsules), cotton (`cotton`: reddish stems, lobed leaves, creamy flowers turning pink, the bolls green or split into a brown star with four white locks), the bush |
| column | a ribbed cactus column and its arms | saguaro, cardon (`cardon`: many arms from low down), Alluaudia (`alluaudia`: thin grey wands from the foot, its leaves in its bark -- bark `alluaudia`), old man cactus (`oldman`: one column of 14 low ribs, up to three branches from its foot, hidden under long white hair -- `twig.hair` rings of hair cards hung round the column (grow.js hair, its own `oldman` twig painting long wavy strands), and under them the cactus bark's `barkOpt.hair`) |
| pads | flat pads grown from each other's rims | prickly pear (`opuntia`) |

A tree also has a trunk (radius, taper, root flare, buttresses, lean, S-sway, fork, bulge, prickles, `gnarl` for a
contorted olive or yew), a crown envelope and asymmetry, and up to three LEVELS of branching (count, spacing, angles, spiral or whorls, length, radius, gravity, phototropism,
wiggle, sympodial kinks). Its TWIG is the spray painted at the ends.

`grow.js` walks the trunk, then each level's children along their parent within the crown envelope. Each branch bends
under gravity, turns up toward the light, wanders, and sometimes kinks. The deepest level is not wood but twig sprays:
each card is one painted twig with its leaves, placed and turned where that twig would grow. The leaves therefore
follow the branch structure, clumped at the shoots' ends, rather than being scattered over a sphere. Nothing is
symmetric: the crown leans to its light side (`asym`), has gaps and dead snags, and every variant is a different seed.

A FORKING tree (`fork` instead of levels) runs its trunk to `trunk.split.at`, then forks in two (sometimes three) for
`fork.depth` rounds, each shorter (`ratio`); a Joshua tree's arms stop early at random (`stop`). Every last shoot ends
in a ROSETTE: `twig.cards` crossed cards turned round its tip, each painted with a fan of sword leaves radiating from a
point `twig.mid` up the card (bake.js `rosettePaint`; dead ones hanging, `dead`). All the forks are level 1 wood, so
the far levels, which drop level 2, keep the arms the rosettes sit on.

A COLUMN (the saguaro: `grow.js columnCactus`) is one column, rounded at the top in a few closing rings, with `arms`
that leave it level (pinched where they join), turn up through an elbow and rise beside it, never above its top. Its
wood is meshed with RIBS (`trunk.ribs`, standing out `ribA`): a crest and a groove a rib near, the crests alone
further; the bark tile is one rib across (bake.js `cactus`: areoles and spines down the crest), and its rings are at
its own points, dense round an elbow, so a 16-ribbed saguaro stays within ~4k triangles. `trunk.stiff` takes most of
the wind out of it. A rosette card crowns each top: its felt and spines, flowers in May, red fruit after.

A PAD cactus (the prickly pear: `grow.js padPlant`) is a short woody stem with pads on it, each pad growing more from
its upper rim at its own angle, a few deep. A pad is a card (bake.js `opuntia` paints the oval it is grown on) but
FLAT: its corners are meshed where they are and never turned to the eye or fluttered, and the far levels keep every
pad -- they are its body, not its leaves.

A BANANA's bunch (`crown.bunch`) is not painted on a card -- too big and solid for one -- but BODIES: grow.js `bunch`
grows tubes (`sk.bodies`: the stalk bowing out of the crown and hanging, hands of fingers spiralling up it and curving
to the light, the bare rachis, the purple bud), mesh.js `bodyMeshes` meshes them with the fronds at every level
(fewer sides and rings further off, widened to keep their outline; ~1-1.5k triangles of a banana's 3-4k), in
swatches bake.js `paintBodies` paints into the atlas's last column (a palm has no far cards). Their uv is the
atlas's own (`aTone.w` -1: render.js `cardUv` takes it as it is). A bunch is there all year.
2026-12-20 (the gap list's conifers, ferns and fossils): new engine parameters, each built once for reuse --
- `trunk.flute` {n, a, h} (mesh.js woodPass): the trunk's girth waved round in n flutes of depth a, fading up it over
  h metres -- a sequoia's or a bald cypress's foot (would suit ceiba, kapok, old yew). Sides at least n*2 near, n mid.
- `trunk.knees` {n, out, h, r} (grow.js `knees`): woody cones standing round the trunk out of the ground (a bald
  cypress's knees; mangrove or kapok roots could use them), level-1 wood flagged `root` so they never sway.
- `crown.croziers` {n, len, r} (grow.js `croziers`): fiddleheads uncurling in a palm crown's heart, bodies of kind
  `crozier` (tree fern; a cycad's new flush could use them).
- `crown.cone` {len, r}: an upright ovoid body at a palm crown's heart (a cycad's cone). Every variant gets one: a kind's
  variants must all have bodies or none (render.js throws otherwise).
- Spray styles (bake.js SPRAYS): `fern` (a bipinnate frond: pinnae, pinnule, pw, reach, wide, dry, stout; its `dead`
  column brown -- tree fern, Archaeopteris; the flower fern could share it), `feather` (flat combs of needles in two
  ranks, opposite or alternate branchlets, cones in OVERLAY -- bald cypress, dawn redwood, coast redwood; `branchlets`
  0 makes the Wollemi pine's unbranched rope; a yew or larch-like spray could use it), `cord` (forking ropes of scale
  leaves -- giant sequoia; cypress/juniper/thuja could use it), `eucalyptus` (hanging strands of sickle leaves, puff
  flowers, gumnuts), `tuft` (the rosette painter, for Lepidodendron's grass leaves), `douglas` (the spruce painter,
  its own cones with three-pointed bracts). A new leaf kind `sickle` (a curved blade, a midrib only).
- A PALM with a skirt no longer shows the dead column on its live fronds (mesh.js frondMeshes `skirted`).
- LOD fix: a non-trunk branch always has its foot ring at every level (mesh.js woodPass); before, a short thick fork
  got only its end ring at LOD 1/2, so a forking tree's crown floated over a pointed trunk (seen on the dragon blood
  tree). This changed the meshes of olive, baobab, dragon, hydrangea, hazel, cacao, albizia, fig and the bush; every
  other species is byte-identical.

2026-12-21 (the second round): `fork.panicle` {n, len, r, stalk} (grow.js `panicles`): a stout stalk and a tall lumpy
head of bells with arching side spurs out of the highest rosettes, bodies of kind `panicle` (bake.js paintBodies: cream
bells) -- the yucca's; an agave's or a Joshua tree's flower stalk could use it. `twig.droop` (bake.js `droopBlade`):
a rosette's blades as long ribbons arching over and falling (the ponytail palm; a cordyline would use it). The cord
spray's `berries`/`coneR` (bake.js `berryCones`: blue, bloomed, a few green). The fern spray's `fish` (wedge
leaflets with ragged slanting tips). The `compound` spray (pinnate leaves: pairs, leaflet, kind, grow, rachis,
spread, look "husk" | "berries", corymb) -- ash, elder, sumac or pistachio could use it. Cypress now has the fibrous
bark (tried with the cord spray too: its own finer spray kept); the cedar and the ceiba were tried with fibrous bark and
flutes and kept as they were (see the report of that round).

2026-12-21 (the third round): spray styles `whorls` (a horsetail's jointed shoot and needle whorls), `lilac`, `mango`,
`pear` and `plum` (the apple's and cherry's painters with their own FRUIT_LOOK), and the frond painter `papaya`
(bake.js `palmateLeaf`: lobed blades raying from the hastula -- a castor-oil plant or a fatsia could use it); the cord
spray's cones sized by `twig.coneL` / `coneW`. Every species missing from assets/index.json (ash, beech, cedar, elm,
fig, fir, larch, mulberry, poplar) is listed now, so the asset manager opens them.

2026-12-21 (the fourth round): `trunk.nod` {top, angle} (grow.js `nod`): the top share of an excurrent trunk bending
over to one side (across the model's x), more toward its tip, the limbs on the bent part short -- a thin whip -- a hemlock's nodding leader (a deodar's would use it). A kind's `budget` (render.js `levels`) lowers its near triangles below the 5000 every tree gets (the hemlock: 4500). `crown.clip` {y, r, v,
deep} (grow.js `clipCrown`): every spray moved onto a shorn ellipsoid and laid flat on it, the wood cut back inside --
a clipped box ball (a yew or a privet hedge, a topiary cone with another shape, could use it). `pods.look` "jack"
(grow.js pods, bake.js paintBodies): rounder bodies, knobbed green-yellow -- a jackfruit's (breadfruit or durian could
use it). The `compound` spray's `raceme` (hanging chains of pea flowers, toward the card's tip on a hanging spray),
`look` "pods" (podL, podW) and "samaras" (wisteria, sophora or a pagoda tree could use them). Spray styles
`podocarpus`, `hawthorn`, `alder`, `teak`, `jackfruit`, `bougainvillea` (papery bracts in threes -- a poinsettia tree
could use it), `box`, `alluaudia` (a rosette card painting a stem's leafy tip); bark `alluaudia` (a column's skin
with rows of thorns and round leaves in it: its look's tone the leaves' green).

2026-12-21 (the fifth round): `trunk.clump` {n, h, out, lean, fronds} (grow.js, the palm habit): more stems round the
first, shorter, leaning out, each with its own smaller crown -- a dwarf fan palm's suckering clump (a date palm's
offshoots, a clumping rattan or a sago palm could use it). The fan spray's `twig.split` (how deep the segments part,
.62 by default), `twig.strap` (past the split each segment a strap of even width -- a Chamaerops's, a Livistona's) and
`twig.threads` (the share of segments with a Washingtonia's hanging threads, .75 by default; 0 none). Bark `palmfibre`
(a coarse criss-cross mat of brown fibre, `barkOpt.stub` the old leaf bases through it -- 0 none); the cactus bark's
`barkOpt.hair` (long white wavy locks over the ribs, a cephalocereus's; `barkLook.tone` their white). The `compound`
spray's `umbel` {n, R, rays} (bake.js umbelPaint: flat compound umbels -- rays to a flat top of florets' knots -- and
with `look` "umbel" the same hanging with berries: an elder's; a viburnum's or a dogwood's could use it); spray styles
`pomegranate` (fleshy calyx urns and crumpled petals; fruit() `crown`, the calyx's lobes standing on the fruit) and
`laurel`.

2026-12-21 (the sixth round): `crown.clip.p` (grow.js clipCrown): the shorn surface a superellipse up and down -- with 4
a flat top and foot and rounded sides, a tea bush's plucking table (a clipped hedge's or a topiary block's would use it);
without it the ellipsoid, as before. Spray styles `tea` (toothed glossy leaves, the pale flush at the shoots' tips,
nodding white flowers with a boss of golden stamens, green two- and three-lobed capsules), `cotton` (ivy-lobed leaves,
cup flowers cream or pink with a red eye, the bolls: green, or a dry brown star with four locks of fluff) and `hop` (the
climber's: `vitis` leaves in opposite pairs, hanging clusters of papery green-gold cones toward the card's tip). The
climbers' support `poles` (below).

A PALM's crown takes its shape from a few numbers (species.js): `rise` (the fronds' angles, oldest to youngest),
`droop`, `fold` (the leaflets' V: below 0 they hang, as a coconut's do) and `fan` (a fan leaf: a bare stalk for that
share of its length, then a round pleated blade, its width mesh.js `FAN_W`, which bake.js `fanLeaf` paints to the same
outline). The fronds spring from round the trunk's rim, whose tip is blunt. A fan palm's `skirt` hangs the dead
leaves flat down the trunk under the crown (painted dry in the atlas's second column), and a coconut's `nuts` are
bodies like the banana's bunch: green-to-orange ovoids in bunches under the fronds, there all year.
A CACAO's pods (`pods`) are bodies too: grow.js `pods` hangs ridged pointed pods on short stalks from the trunk and the
big limbs (not the twigs: cauliflory), yellow, maroon and green; a tree with bodies and far cards has a sixth atlas
column for their swatches. They too are there all year.

Where they grow: `assets/world/periods.json` names each world's trees (olive, oleander and grapevine in Greece; plane,
grapevine and hazel in Rome; acacia in Egypt; citrus, grapevine and banana in the Islamic world; banana and bamboo in
India; jacaranda and prickly pear with the Maya; bamboo and rhododendron in China, with hydrangea in Japan; yew,
linden and hazel in medieval Europe and Russia; horse chestnut, plane, magnolia, linden, tulip tree, monkey puzzle and
rhododendron in industrial Europe; persimmon and paulownia in China and Japan, with silk tree and kiwi in China; cacao
and avocado with the Maya; the flame tree in India; the silk tree in the Ottoman and Islamic worlds; coconut and hibiscus in India, ginkgo in China and Japan, hibiscus in China, the fan palm in the Islamic world and industrial Europe, with ginkgo). Since 2026-11-30 also beech, ash and silver fir in medieval Europe (fir and ash in Russia), the fig round the Mediterranean, Egypt and the Islamic world, the cedar of Lebanon in Byzantium and the Ottoman world, and the Lombardy poplar in Rome, the Ottoman world and industrial and modern Europe (with beech). Elm in medieval and industrial Europe, larch in medieval Europe and Russia, the mulberry (the silkworms') in China, the Ottoman and the Islamic worlds. Since 2026-12-20 the giant sequoia in industrial Europe, dawn redwood, bald cypress and Douglas fir in modern Europe, the cycad in China and Japan, the tree fern with the Maya. Since the fifth round of 2026-12-21: the pomegranate round the Mediterranean (Greece, Rome, Byzantium) and in the Ottoman and Islamic worlds, the bay laurel in Greece, Rome, Byzantium and the Ottoman world, the dwarf fan palm in Rome and the Islamic world, the elder in medieval Europe and Russia, the windmill palm in China, Japan and industrial and modern Europe; the old man cactus in none. Since the fourth round of 2026-12-21: hemlock in Japan and modern Europe, podocarpus in China and Japan, hawthorn and alder in medieval Europe, Russia and industrial Europe, laburnum and robinia in industrial and modern Europe, the tree of heaven in China and modern Europe, jackfruit and teak in India, bougainvillea in India and modern Europe, box in Rome and industrial and modern Europe; the cardon and Alluaudia (no Baja or Madagascar world) in none. Since the third round of 2026-12-21: thuja in China and industrial and modern Europe, cryptomeria in Japan and China, hornbeam in medieval Europe, Russia and industrial Europe, mango in India, papaya with the Maya, lilac in the Ottoman world, Russia and industrial and modern Europe; pear and plum are orchard kinds (not in the wild mix), in the orchards of medieval and modern Europe (plum also in Russia's and the Ottoman fig and plum orchard); Calamites, like the other fossils, in none. Since 2026-12-21 the yucca and the ponytail palm with the Maya (the yucca in modern Europe too), the Greek juniper in Greece, Byzantium and the Ottoman world, the walnut round the Mediterranean and in medieval Europe, the rowan in medieval Europe and Russia, the Mexican fan palm in modern Europe, the fishtail palm in India. Baobab, dragon blood, Joshua tree, saguaro, coast redwood, eucalyptus and the Wollemi pine are in no world yet, nor the extinct Lepidodendron and Archaeopteris (no prehistoric world): the grove and
the asset manager show them. Since the sixth round of 2026-12-21: tea in China and Japan, cotton in India and the Islamic world
(both `warm`; the climbers, the hop with them, are placed by nothing yet).

## Climbers

2026-12-21: a CLIMBER (habit `climber`; `assets/plants/climbers/*.json`, species.js `CLIMBERS` -- not in `TREES`, so
not in the wild mix or the periods' lists) grows over its own SUPPORT, which is part of its asset: grow.js `supportOf`
turns `climb.support` into the support's PARTS (boxes, drawn by the asset manager in the architecture's brick and wood
materials -- the plant field draws only the plant), the PLANE its stems creep over (a frame { o, u, v, n, box }) and
the POSTS they twine round. Two kinds:

- `wall` { w, h, t }: a wall's face, the plant on its +z side. Stems rise from `roots` along its foot, fanned (`fan`),
  and creep up it (grow.js `creep`: a tree's walk in the plane -- wandering, turned up by `photo`, turned back along the
  wall's edges).
- `pergola` { w, d, h }: four posts, two beams and rafters. Stems twine up the front posts (a helix, `pitch` metres a
  turn, `twine` its hand), then creep out over the roof.
- `poles` { w, h, strings } (2026-12-21, the sixth round): a hop garden's -- two timber poles `w` apart, `h` tall, a wire
  across their tops and `strings` strings hung plumb from it (none: the stems twine the poles). Each root's stems twine
  up a string (a helix of `pitch`, hand `twine`) to 84-96% of `h`; each stem's side shoots and cards lie in an upright
  plane of its own through the string, turned a random way round it (`climb.across` metres wide), so the column of
  leaves faces every way and is not a wall.
- `trellis` { w, h, style, cell, wires } (2026-12-21): free-standing, the plant on its +z side, its stems creeping up
  its face as up a wall's. `style` "lattice" -- a garden panel: two posts, a rail at the top and one at the foot,
  slats crossed diamond-wise between them `cell` metres apart (parts may carry `rz`, a turn in their plane: the asset
  manager turns the box) -- or "wire" -- a vineyard's: posts every 1.2 m or so, `wires` (heights) strung between them
  (parts of mat `wire`, drawn grey).

More `climb` keys (2026-12-21, each off by default, so ivy and wisteria are as they were): `stand` metres of standing
trunk before a wall's or trellis's stems fan out (a vineyard's: the root's stems twisted round each other to the first
wire, `pitch` their twist), `reach` (a share of the stems' length) and `aim` (of their heading's scatter) -- with
`fan` near 180 they run out level along a wire, the cordons; `bears` "hang": the hanging cards are the ones that bear
(a grapevine's bunches; render.js cardUv shows the fruit cell on them alone, as on ivy's adult cards); `sprout`
"along": on a pergola the side shoots leave along the stems' run over the roof -- without it (wisteria's, as first
grown) sproutPlane reads the plane's points from the twined part's and every side shoot leaves from the post's top. A
climber with no `twig.hang` flowers on any card (a rose's, a clematis's: `season.flowers` of them); with one, on the
hanging ones (wisteria).

Everything else is the trees' engine: the `levels` are a tree's read in the plane (`sproutPlane`: `angle` off the
parent in the plane, to either side in turn), the deepest level its cards (`climbCard`), the wood meshed by woodPass
(rung at its own bends, as a column is: a helix ringed every half metre would be a zigzag), the leaves by leafMesh in
the same budget (5000 or `budget`), baked by bake.js. A card lies on the surface facing out (`twig.flat`: never turned
to the eye, like a prickly pear's pads), stood off it by `climb.lift` and darker the deeper (its own `ao`), turned
`twig.splay` off its shoot and kept off the wall's sides and out of the ground; or a `twig.hang` share hangs from it
(wisteria's racemes: those are the cards that flower). `climb.bare` metres at the foot keep few leaves (the woody
stems show); above `climb.adult` (a share of the support's height, ragged) the cards are ADULT -- the ones that bear,
their chance picked so render.js cardUv shows the fruit cell on them alone. `trunk.stiff` 1: a wall's ivy never sways.
`twig.far` [[share, bigger] mid, far] overrides FAR_CARDS: a mat on a wall keeps more of its cards far off.

| climber | support | what it shows |
|---|---|---|
| ivy (*Hedera helix*) | a 3 x 3.2 m brick wall | woody grey-brown stems from 2-3 roots fanning up the face, a dense overlapping mat of dark glossy three-to-five-lobed pale-veined leaves (bake.js `ivy` spray, leaf kinds `ivy` and `rhomb`); at the top the adult form: unlobed leaves and umbels of black berries (season.fruit) |
| wisteria (*W. sinensis*) | a 3 x 1.8 m pergola, 2.3 m | grey stems twined round the front posts in pairs, out over the rafters; pinnate leaves (the `compound` spray) lying on the roof and hanging, long lilac racemes hanging (`racemeW`: fuller flowers than the laburnum's), grey-green pods |
| grapevine (*Vitis vinifera*) | a 3 x 1.8 m pergola, 2.3 m | the Roman pergula, the Greek courtyard's vine: thick shaggy brown stems twisted up the front posts (`pitch` 1.7), arms out over the rafters (`sprout` "along"); big five-lobed sawn leaves (bake.js `vitis` spray, leaf kind `vitis`), tendrils, lying on the roof and hanging; dark purple bunches with bloom on the hanging cards (`bears` "hang"), hung plumb below them |
| vineyard (*Vitis vinifera*, a white grape) | a 2.8 m post-and-wire trellis, 1.8 m (`trellis` "wire") | a short twisted trunk to the first wire (`stand`), two cordons out along it (`fan` 172, `reach`, `aim`), the shoots trained up between the wires (level 1 `photo` 3.5); the `vitis` spray, green-gold bunches hanging in the fruit zone |
| climbing-rose (*Rosa*) | a 2.2 x 2.2 m lattice panel (`trellis` "lattice") | green-brown canes fanned from two roots, bare at the foot; leaves of five dark oval leaflets (the `compound` spray, `pairs` 2) and clusters of full red roses with buds (`bloom` { kind: "rose" }: bake.js roseBloom, three rings of cupped petals and a furled heart) |
| hop (*Humulus lupulus*) | a hop garden's two 5.6 m poles 2.4 m apart, a wire and two strings (`poles`) | two roots, two or three thin green bines twining clockwise up each string (`pitch` .6) to near the top, bare at the foot; short side shoots of `vitis`-leaved sprays in opposite pairs (spray `hop`), a third hanging (`twig.hang`), the hanging ones bearing clusters of pale green-gold cones (`bears` "hang", `season.fruit`) |
| clematis (*C. x jackmanii*) | a 1.4 x 2.0 m lattice panel | thin stems from one root, a bare woody foot (`bare`), wandering up; leaves of three leaflets in pairs (`compound`, `pairs` 1, `opposite`) and big violet star flowers (`bloom` { kind: "star", petals 6, eye }: bake.js starBloom, pointed ridged tepals round a cream boss) |

New engine pieces, each reusable: `supportOf` (more kinds -- an obelisk, a fence -- are a frame and some parts; the
trellis is one), `creep`/`sproutPlane`/`climbCard` (a climbing rose or a clematis is a JSON: a wall or pergola, a spray with
flowers), `twig.far`, the compound spray's `racemeW`, leaf kinds `ivy` and `rhomb`, mesh.js leafMesh's per-card `ao`.
Existing species are byte-identical (meshhash over every tree and the bush). The second round (trellis, the two
grapevines, the rose, the clematis) added the compound spray's `bloom`, the `vitis` spray and leaf kind, roseBloom and
starBloom, the grape spray's tendrils as a helper (`tendrils`, the same strokes); ivy and wisteria byte-identical too.

On BUILDINGS (not done -- it wants a placement design): a climber's support is only a frame, so a building's wall face
could be one -- `supportOf` given the face's rectangle in the building's frame ({ o: its lower corner, u: along it, v:
up, n: out, box: its extent less the doors and windows }) instead of a brick box, the plant field adding the kind at the
face's foot turned to it (yaw from n). Something has to pick the faces (architecture.js knows every wall's rectangle,
its openings and its finish: a churchyard wall, a ruin, an old house's gable, at a rate per period and climate), and
the openings have to be cut out of the box (the creep turns back at the box's edges; holes need a test in `creep` and
`climbCard`). Pergolas would be placed by a garden or a villa's site as a whole asset, support and plant together.
The far levels are already a mat of filled cards, so a town's worth of ivy costs what as many bushes do.

## The levels of detail and the draws

| level | distance (scaled by the tree's height) | wood | leaves |
|---|---|---|---|
| 0 | under `PLANT_LOD.near` (34 m for a 15 m tree) | everything, fitted into the budget | every spray as an alpha-to-coverage card |
| 1 | under `PLANT_LOD.mid` (120 m) | trunk and limbs | 30% of the same cards, 1.15× bigger, filled spray |
| 2 | beyond | trunk and big limbs on few sides | 16% of the same cards, 1.3× bigger, filled spray |

A FAR LEVEL IS THE SAME TREE with details left out (mesh.js `FAR_CARDS`): its cards are a share of the near level's
very cards (the same thinning: `levels` passes the near level's `maxCards`), the outer ones first, each in its own
place and slant, grown about its middle so the crown keeps its outline, and painted with the FILLED spray (atlas
column 4: the spray laid over shifted copies of itself, so it is nearly solid and a far crown needs few layers). The
wood drops the twigs, then the thin branches. Until 2026-11-18 the far crowns were camera-facing clumps painted from
the skeleton: cheaper in pixels, but a different tree at every switch.

Levels cross-fade over a dithered band (`fade`), so they never pop. LEVEL 0 IS BUDGETED at `TRI_BUDGET` (5,000)
a tree: the leaves are meshed first, and `woodMesh` gets whatever is left (at least 1,200), coarsening its rings and
then dropping the thinnest twigs until it fits; if wood and leaves still overrun, the leaves are meshed again with
fewer cards (`levels`), never fewer than `MIN_CARDS` (15% of the budget: a bamboo's hundreds of side shoots once
left its leaves nothing). Every variant of every species is within 5,000 (the largest: maple 4,949, oak 4,996).
The cards of DROPPED TWIGS are moved (mesh.js `rootCards`): each is based where its twig left the nearest branch still
drawn and reaches toward where its tip was (grown up to 1.5x), swaying with that branch -- before, they hung in the
air where the twig had been (a yew drops nearly all of its; oak, plane, linden, chestnut many).

A KIND (a species, or a bush) grows `PLANT_LOD.variants` (3) skeletons. An instance is a variant placed with its
own yaw, scale, tint and wind phase. The DRAWS:

- wood and leaves are drawn apart, with two shaders. One merged shader halved the draws but cost the GPU half again:
  every pixel sampled both textures, and the leaves' discard cost the wood its early depth test.
- level 0: one draw per variant (they are heavy).
- levels 1 and 2: one draw per kind for all its variants, each instance carrying its variant in its phase
  (`PHASE_SPAN`). The WOOD's meshes are joined end to end, each vertex tagged with its variant (`aWind.z`), and the
  vertex shader sends the other variants' points out of view. The far CARDS are PULLED (render.js `pullBuffer`):
  every variant's vertices in a storage buffer, padded to the longest, and the draw runs only that many, each vertex
  reading its own instance's variant -- joined, every instance ran all three variants' cards, about 2 ms of a dense
  wood's GPU time, nearly all of it on vertices sent out of view. All far cards are quads, so one index serves all.

WebGPU allows 8 vertex buffers. The meshes use 6 and the instances 2, so anything new has to be packed into an
existing attribute.

CULLING is by 48 m cells (a sphere each, frustum-tested), then by instance. Only level 0 draws into the grass mask
(`NOGRASS_LAYER`), because the grass fringe is gone before level 1.

CARDS ARE TRIMMED to their paintings (bake.js `trims`): a spray card's quad is cut to the rectangle round the
sprays' paintings. The atlas is therefore baked BEFORE meshing (`grow`: skeletons, then `K.atlas`, then the meshes).

Measured (headless Chromium, this machine's integrated Radeon Vega (Renoir), 1280×800; `index.html?seed=353465086&
period=medieval&trees=1000`, standing inside the densest wood (74 trees within 40 m), three views; 25 s for the world
to finish streaming, then the plants' group shown and hidden in turn four times, medians -- single readings drift by
several ms while terrain tiles still load):

| view | GPU hidden → shown | CPU hidden → shown | draws |
|---|---|---|---|
| 0 | 19.0 → 28.4 ms | 21.6 → 30.1 ms | 839 → 910 |
| 1 | 15.8 → 21.8 ms | 15.1 → 20.3 ms | 554 → 616 |
| 2 | 12.3 → 16.2 ms | 12.9 → 16.0 ms | 425 → 489 |

(With the far clumps and the near cards fixed in space the GPU's share was 7.8 / 5.1 / 3.8 ms: the near cards
turned to the eye cost ~2 ms at view 0 -- a card seen edge-on covers no pixels, one turned does.) So the plants add
4 to 9 ms GPU and 3 to 9 ms CPU at the worst spot, on a world that already takes 13 to 21 ms
without them on this machine. The CPU part is three's per-draw cost: about 0.1 ms per plant draw (near meshes and far
meshes alone cost about the same; the grass-mask pass little), so the lever there is FEWER DRAWS -- each kind in view
adds up to 2 far draws and 2 near draws a variant. The grove with 1,030 trees (`?forest=1000`) runs at 60 fps (vsync),
~0.37 M plant triangles.

The plants are FILL-bound, not shader-bound: a cheaper leaf fragment changed nothing, and the near distance
(26 vs 34 m) changed nothing measurable. What costs is pixels covered by cards (when it was measured: L0 sprays
about 55%, the old clumps 25%, wood 15%) -- and, for the far levels, their vertices (above). A depth prepass was
judged useless for that reason.

## The textures

- BARK: a tileable height field per species (plates, ridges, fissures, rings, lenticels), turned into an albedo
  and a normal map and sampled in each branch's own frame. Recipes (bake.js `BARK`): furrowed, fissured, ridged,
  pine, scaly, stringy, flaky, birch, banded, palm, ceiba, smooth, yew (shedding strips), plane (camouflage patches),
  olive (twisting fissures), baobab (smooth folds), shaggy (a Joshua tree's dead-leaf thatch), cactus (a saguaro's
  rib, a tile across), banana (rolled sheaths, dry blotches), bamboo (a node ring and its white bloom a tile), ringed (a palm's frond-scar rings, fine vertical cracks), fibrous (braided vertical ridges: sequoia, redwood, bald cypress, dawn redwood -- cedar, cypress, juniper could use it), diamond (rhombic leaf cushions and scars: tree fern, cycad, Lepidodendron -- a palm stub or a pineapple-like trunk could use it), gum (peeling patches in four tones: eucalyptus -- a plane or a guava could), bubbly (the Wollemi pine's spongy knobs). A species may tune a recipe with `barkOpt` (passed to it as `o`: cols, deep, n, rows, scar, keel, gap, hair, wobble, relief) and its look with `barkLook` (over BARK_LOOK: rel, tone, toneK).
  Leaf outlines (bake.js `leafPath`) include `toothed` (hydrangea), `fan` (ginkgo: a notched wedge), `heart` (linden, hazel), `vine` (grapevine) and
  `tulip` (the tulip tree's, cut square at the tip), `sickle` (a eucalyptus's).
- SPRAYS: an atlas per species, 5 columns of 256×512. Columns 0 and 1 are two sprays in leaf, column 2 the spray
  in flower, column 3 in fruit (a leafy one where the species has none), column 4 column 0's spray FILLED (the far
  levels' cards: drawn over copies of itself shifted round a 7 px ring, a little darker, so its gaps close with its
  own leaves). The far cards show the flower and fruit cells as the near ones do. An apple both blossoms and bears, so the two need cells of their
  own: with one shared cell the blossom took it and the apples never showed. Every species bears something: where
  its spray recipe paints no fruit or flowers of its own, bake.js `OVERLAY` lays them on (acorns, cones, catkins,
  maple keys, dates, the ceiba's pods, the horse chestnut's conkers, the dragon blood tree's berries). Clear texels are bled with
  their neighbours' colour (`bleed`), so mipmaps pull in no dark edge.
- FRUIT (bake.js `fruit`): a ball whose shadow side is a deeper tone of its own colour, never toward black (an orange
  shaded to black read as brown), with its look by spray style (`FRUIT_LOOK`): an orange's pitted peel and green calyx,
  an apple's red blush streaked over a yellow-green ground with pale specks and a stalk in its dimple, a cherry's
  gloss, an olive's or a date's length, a grape's (and a baobab pod's, a linden nutlet's) dusty bloom. Sized to life
  at the card's scale (~2.5 mm a texel on a 1.3 m spray: an orange R 16). A grape `bunch` has a shoulder, uneven rows
  and gaps; a prickly pear's fruit is a barrel with a sunk top and glochid tufts.
- BUSH FRUIT: all bushes are one kind. Berries are painted in `FRUIT_MARKER` magenta and recoloured in the shader
  from an 8×1 palette by the instance's fruit slot, which is packed into its tint.

## The shaders

The world's one sun (light.js `lightWGSL`), cloud shadows, and snow on what faces up apply throughout.

- LEAVES are lit by the CROWN's normal (out from its middle), bent toward the card's own, so the crown reads as one
  mass. The sun shows through when it is behind a leaf.
- AUTUMN turns a share of the cards (each by its own random) to the species' autumn colour, keeping the painted
  light and dark.
- BARE and snowy seasons drop the deciduous cards.
- BLOOM (or a species' `flowers` in their season) shows the flower cells on a share of the sprays,
  FRUIT the fruit cells on another (each card by its own random, flowers winning): a tree can be in both.
- NEAR CARDS (render.js `cardCorner`): a card's corners sit on its midline (mesh.js leafMesh) and the shader spreads
  them to its side, turned round its own axis toward the eye, by at most `CARD_TURN` (~35°) from its grown facing
  (packed with its width into `aTone.w`). So a spray is never seen edge-on, as the old leaf banners never were, and
  close by nothing visibly swings round. Its tip flutters on its own phase, more in a gust; its base stays put.
- Leaf materials are OPAQUE with alpha-to-coverage, sharpened to a one-pixel edge and lifted with the mip so a far
  crown keeps its leaves. Blending them showed whatever had been drawn first: white fringes.
- WIND: every vertex sways by its bend weight (none at the foot) on its limb's phase (mesh.js `swayer`). A limb is
  the trunk's child a branch grew from, so a forking tree's forks of forks sway as one arm. A branch's foot takes its
  parent's weight and phase, blending to its own a few girths on, so no joint opens in the wind; a leaf card takes
  its branch's at its base (grow.js stores the branch on the card: `on`, `s`), so it stays on its twig. Eased on
  2026-11-18 (render.js `plantPoint`: `0.16 + 0.38 * gust`, was `0.25 + 0.6`; the cards' flutter by a third) -- the
  branches swung too wildly.
- FLOWERS sway too (flowers.js `flowerSway`): downwind by the square of their height on the plant, on the grass's
  gusts plus a flutter of their own.

`SEASON` (render.js) holds `autumn`, `bare`, `bloom`, `fruit` and `flowers`. The game sets them in `plantSeason`
(index.html).

## The flowers

`code/js/plants/flowers.js` grows seventy-seven kinds: daisy, poppy, sunflower, tulip, rose, cornflower, buttercup, bluebell,
foxglove, lavender, iris, lily, peony, marigold, nettle, heather (`erica`), aloe, agave, water lily (`waterlily`),
lotus, petunia, acanthus, the spring and garden flowers of 2026-12-06 (dandelion with its clock, clover, daffodil,
crocus, snowdrop, hyacinth, pansy, hosta, cyclamen, pelargonium) and the POTTED houseplants: amaryllis, tradescantia
(trailing over the rim), chlorophytum (the spider plant, its runners hanging), zamioculcas (the ZZ plant), monstera
(slit and holed leaves), sansevieria (the snake plant), pothos, spathiphyllum (the peace lily), orchid (phalaenopsis),
rubber plant (`rubberplant`), fern, echeveria, jade plant (`crassula`), cactus (a ribbed ball crowned with flowers, or a
column with one), poinsettia and African violet (`saintpaulia`); since 2026-12-21 welwitschia (`dry`: a woody `mound` and two `strap` leaves torn into ribbons -- new plant parts in plantParts, with the bloom's `fan`) and the bird of paradise (`strelitzia`, `garden`: its beak, sepals and arrow each a `fan`); in the third round the horsetail (`equisetum`, `water`: jointed stems with `whorlAt` needle whorls, spore cones), the giant water lily (`victoria`, `water`: `rimPad`, a polar-gridded pad with its rim turned up, the rim's red on the wall), living stones (`lithops`, `dry`: pairs of `stone`-painted balls sunk to their tops, a daisy from the cleft) and the pitcher plant (`sarracenia`, `water`: trumpets as the bloom's `tube` lathe under a `fan` lid). Horsetail in medieval Europe and Russia, the giant water lily in industrial Europe (Paxton's glasshouse); lithops and sarracenia in no world. In the fourth round rafflesia (`garden`: five warted lobes round a bowl -- petal `warts` -- and brown cabbage buds), the pineapple (`garden`: a spiny rosette, the fruit a `tube` lathe of the `pineapple` paint under a crown of `fan`s), the hanging heliconia (`garden`: paddle leaves, chains of boat bracts alternating down a hanging stalk), the calla (`garden`: a rolled spathe round a spadix), the dahlia (`garden`: tiers of cupped rays), the staghorn fern (`potted`: shield fronds and the leaf shape `antler`, forked twice, felted, spores at the tips) and the ghost pipe (`garden`: white stems as `tube`s of the seed cell, nodding bells). Pineapple, heliconia and dahlia with the Maya, calla, dahlia and the staghorn fern in industrial and modern Europe, the ghost pipe in Japan; rafflesia (no Sumatra) in none. In the last round two jungle cacti for the sill, `potted`: the Christmas cactus (`schlumbergera`: chains of flat `toothed` leaf-cell segments, joint on joint, arching and forking, magenta flowers at the tips -- a `tube` and two tiers of swept-back `fan` petals round a stamen `rod`) and rhipsalis (pencil stems as `tube`s of the seed cell, forking, arching over the pot's rim and hanging down its side, white berries); both in industrial and modern Europe. No epiphytes or climbers yet: the staghorn fern and the jungle cacti stand in their pots. In the fifth round (2026-12-21) a new bloom part, the compound UMBEL (`B.umbel({ rays, R, H, dome, ur, eye })`: thin ray tubes from the bloom's foot out on a sunflower spiral to a flat or domed top, each ending in an umbellet -- a low cap of the centre cell painted `umbel`, a knot of tiny five-petalled florets seen from above -- and a wild carrot's dark middle floret, `eye`), with hogweed (`hogweed`, white, broad lobed leaves), wild carrot (`wildcarrot`: lacy, domed, the dark eye; the leaf cell a `frond` with `fine` thread leaflets) and fennel (`fennel`: yellow umbels at every tip, fine feathery leaves); a dense REED stand as one kind (`reed`, `water`: twenty-odd thin canes as `curve`s, strap leaves, the spike cell's `plume` style -- a feathery nodding panicle), the bulrush (`bulrush`, `water`: stiff straps, the velvet cigars -- centre `velvet` -- as `rod`s with a thin spike over them), the Venus flytrap (`flytrap`, `water`: a new part, `P.trap`, two lobes of the petal cell hinged on a midrib and opening in a V toward the sky, the outline `trap` -- a half disc -- with `cilia` and `triggers`; its stalks `exact` leaves so the trap sits on the tip), the barrel cacti (`barrel`, `dry`: v0 the golden barrel, a ribbed ball, v1 a ferocactus column -- the lathe's `rib` [n, depth, uRep, vRep] cutting the grooves and laying the seed cell MIRRORED round and up it, one half rib a cell -- the `barrel` paint: a lit crest of felted areoles with stout spines, a shaded groove -- so the spines are painted at about a millimetre a texel; a centre's colour and dark may be lists, a variant's) and the thistle (`thistle`, `garden`: the leaf outline `spiny`, deep lobes each tipped with a spine; heads a `thistle`-painted ball under three tiers of purple `fan` florets). The umbel kinds and the thistle are `garden` (a world's own, among the meadow's), so no world's meadow changes: thistle, hogweed and wild carrot in medieval Europe, hogweed in Russia, fennel in Greece and Rome; reed and bulrush in Egypt, medieval Europe and Russia (the reed in China too); the flytrap and the barrel cacti (no Carolina or Mexican desert world) in none. In the sixth round (2026-12-21), all `garden`: the chrysanthemum (`chrysanthemum`: a leafy mound of stems branching at the top; v 0 the incurved show bloom -- five whorls of `spoon` rays curling up and in over the middle to a gold ball -- v 1 the single white sixteen-rayed kind of the Japanese seal), sugarcane (`sugarcane`: a stool of a dozen-odd canes 2.2-3.5 m, each a 5-sided lathe of the seed cell's new paint `cane` -- `nodes` joints, a dark ring at each, a white waxy band under it -- its profile's rings even up it so the joints are; long arching straps from the upper joints, a silver `plume` arrow on every fourth; green-gold v 0, purple v 1), the carnation (`carnation`: blue-grey `needle` leaves in a tuft and in pairs up stiff stems; one double flower a stem out of a calyx -- a `tube` of the stem cell -- five whorls of the new petal outline `frill`, a spoon-wedge whose broad end is cut into sixteen ragged teeth), lily of the valley (`convallaria`: pairs of broad glossy leaves standing up, an arching stalk -- a `curve` -- hung down one side with six to nine little round bells, their tips turned back), the gladiolus (`gladiolus`: v 0 a fan of swords and a metre-tall stalk, thirteen funnels in two ranks all turned one way, the top four buds of `petal2`; v 1 the freesia, a tuft and wiry stems bent flat at the top, yellow funnels sitting up along the bend) and dill (`dill`: fennel's smaller kin, one blue-green stem, wide dished yellow-green `umbel`s). The chrysanthemum in China and Japan, sugarcane in India and the Islamic world, the carnation in the Ottoman world and industrial and modern Europe, lily of the valley in medieval Europe, Russia and industrial and modern Europe, the gladiolus in industrial and modern Europe, dill in Egypt, Greece, Rome, medieval Europe and Russia. Each kind has a HABITAT (its JSON's `habitat`, `meadow` by default; `FLOWERS_OF(habitat)`): the meadow's kinds
are scattered everywhere; the `dry` ones (aloe, agave) the `water` ones (water lily, lotus) and the `garden` ones (petunia, acanthus, amaryllis, the houseplants) only where a world's
periods.json `flowers` names them -- a dry kind on a quarter of the meadow's spots, one plant a spot, a garden kind's on 30% of them (acanthus in Greece,
Rome and Byzantium, petunia, amaryllis, tradescantia and the spider plant in industrial and modern Europe, the ZZ plant in modern Europe only), and a water kind
in clumps on the lake's and the river's still margins, 0.25 to 1.2 m deep, at the water's surface. A `potted` kind
has a `pot` in its JSON (`{ r, h, colour, glaze }`: terracotta mottled, or glazed): the plant grows from the soil in
it (flowers.js `flowerPot(kind)`; the mesh's `lift`, the sway from the soil up). The game puts potted kinds of the
period (pot r <= .11) on a third of the plain ground-floor windows' sills (index.html `SILL_POTS`, `?pots=0` none;
no sill cat there).
The pot's shape is code/js/plants/pot.js; a leaf that would go into its wall is raised until it lies on the rim, and `node test/potcheck.mjs`, 2026-12-29, grows twelve variants of each potted kind and fails on any leaf, stem or flower in the pot. Each kind is a recipe of PARTS:

| part | what it is |
|---|---|
| stem | a curved tube |
| blade | a petal or leaf: a bent quad grid with cup, curl, cupping and twist, its outline in the texture |
| whorl | n blades, each jittered in length, angle and curl, so no two petals match |
| dome | a centre lathe |
| hang | a bell on a stalk |
| spike | two crossed quads: lavender |
| curve | a stem bent through a middle point (tradescantia over the rim) |
| ball, rod | a lathed ball (a dandelion clock, a hyacinth floret) and a rod (a spadix) |
| pot | the pot's wall and its soil, lathed |

The leaf paints added 2026-12-06: `frond` (a fern's pinnae), `bands` (snake plant), `marble` (pothos), `zone` (a
pelargonium's dark ring), `holes` (monstera's slits and holes, cut out); the petal's `blotch` (pansy); the centres
`clock`, `spadix`, `head`, `cactus` (ribs, areoles and spines wrapped round a ball); a leaf's `tip` blush (echeveria).

Shapes, veins, throats, crumple, spots, beards and seed spirals are all painted into one atlas (128 px cells; two
colourings a kind). A plant is 140 to 550 triangles. The material is opaque, alpha-to-coverage and double-sided.
In the game the flowers have their own batched pool (one draw), and the mushrooms a second (`litMaterial`, vertex
colours). code/tools/flowergen.py still writes the bloom items worn in the hair; the plant items it writes are no longer
used by the game.

## In the game (index.html)

- `plants = createPlantField(scene)`; `plants.add(kind, x, y, z, { yaw, scale, seed, height })` returns
  `{ kind, variant, info, position, rotY }`.
- `info` is the tree as the game knows it: trunk segments, boughs (perches), crown radius, height, evergreen and
  autumn colour. `treeCol` builds the colliders, squirrel runs, perches, shade and litter from it.
- `buildFlora` calls `plants.clear()`, adds the trees, bushes, hedges and site plants, then calls `plants.build()`.
  The frame loop calls `plants.update(camera)`.
- Debug hooks: `__dbg.plants` (stats, kinds, `first(kind)`) and `__dbg.treeCols`.

## The asset manager

assets.html lists `assets/plants` under "Plants" (kind `plant`): a tree shows three variants side by side, the bush
bare and with its fruits, a flower four plants; the stats line gives each variant's triangles per level. Editing the
JSON regrows it live (`createPlantField(scene, { species })` for trees, `setFlowerLook` for flowers). The "shown"
switch by walk/fly sets a tree or the bush in flowers + fruit, in flower, in fruit or in leaf only (live: the
season uniforms; `?season=` in the URL).

## Notes for later

- Draws: the far levels could share one draw across kinds (their atlases in a texture array, the bark tiles in
  another), which would cut the plants' CPU cost in a varied wood -- each new species in a world costs draws.
- The yew's sprays read a little as separate fishbones up close.
- The far levels' crowns are a little sparser than the near one where the card share is low (level 2): raising
  `FAR_CARDS` fills them at a cost in pixels and vertices.
- Light fringes show at the edges of some conifer spray cards in the game; not yet looked into.
- examples/webgpu_herd.html and webgl_herd_ref.html take the old capsule `makeTree` from the harness's frozen
  `/ref/flora.js` copy (docs/webgpu.md), not from the app.

PERFORMANCE NOTE (2026-11-30): code/js/plants/mesh.js crownShape (the crown's ellipsoid -- two sorts over every spray) was
asked three or four times of each grown plant (the wood, its AO, the leaves, render.js's impostor radius); it is kept
with the skeleton now (a WeakMap, redone if its sprays change in number). All 54 trees' wood and leaf meshes, two seeds
each, came out the same bytes; meshing them 4.0 s -> 3.4 s in node.
