# Clothes

What people wear is written the way a tailor cuts it: as flat PIECES of cloth -- a 2D sheet with its edges, its
openings and its hems -- laid round the body. A piece is mathematics (where it starts and ends on the body, how far
round it goes, what is cut out of it); a garment is pieces; an outfit is garments in layers; and the cloth itself is a
pattern of the same language the buildings' finishes use (docs/patterns.md), in the garment's own colours.

    assets/people/body.json        the body the clothes are cut for (the unisex canon)
    assets/clothes/components/*    reusable pieces with parameters: a bodice, a sleeve, a skirt, a hood...
    assets/clothes/*.json          garments: components, their parameters, the fabrics they are cut from
    assets/clothes/wardrobe.json   who wears what: the garments and dyes a villager is dressed from
    assets/patterns/fabrics.json   the cloths: weaves, stripes, checks, twill, mail, leather... (four colour slots)
    assets/clothes/builder*.json   the clothing builder: its outfit, its menus (what things are called, what is offered)
    drape.js                       how a hanging piece falls: the body's outline -> the oval sections of a loft (engine/loft.js)
    clothes.js                     the tailor: an outfit and a body -> the parts the figure engine draws
    people.js                      the body; asks clothes.js to dress it

## The body it is cut for

The canon (assets/people/body.json) is UNISEX: the means of men's and women's proportions, each against their own
stature (segment lengths after Drillis & Contini; breadths, depths and girths after the ANSUR II survey), with a few
widths moved by sex (`build.sex`: shoulders, waist, hips, thighs, bust) and a child's head, hips and legs by age --
and, given one (makePerson `physique`, 2026-10-30: a statue's), by an IDEAL (`build.physiques`: `heroic`, the
athlete's broad chest over a narrow waist and full arms; `classical`, a goddess's waist; `lion`, a Buddha's shoulders),
its factors multiplied in, `arms` the arms' girth. Carved at the survey's mean a nude's trunk was a box.

EVERY PERSON IS BUILT A LITTLE DIFFERENTLY (2026-11-03, `build.variety`; people.js, drawn from a stream of the seed's own
so every other draw -- skin, hair, outfit -- keeps its seed, and the same seed is always the same body: village-life.js's
walking, seated, lying and carrying copies of one villager agree). Before it everybody was one shape scaled by a +-8%
`spread`: no one fat, no one thin. Now:

- FAT, one number per person: about a bell round 0 (three draws averaged, `sd` .85 -- .7 at first, and a crowd of 24
  showed no one clearly fat or thin), its upper side stretched (`skew` .5) and clamped to -1.6..2.6; the thin side narrows
  by the full `perFat` (`thinShare` 1). The stream is seeded by the seed AND the kind (man/woman), so a man and a woman of
  one seed -- every lineup pairs them -- are not built alike (they were: one fat stream for both). Roughly a fifth come
  out stout, one in ten fat, one in six lean; a child half as much, the old a
  little more (`old`), an ideal (a `physique`: a statue) and a beast none; `makePerson({ fat })` sets it (lineups, tests).
  Each unit widens by `perFat` (by sex): a man's waist .2, his belly, his chest, arms and thighs -- an apple; a woman's
  hips, thighs and bust more and her waist less -- a pear; the neck, the knees and elbows, the torso's depth with them. On
  the thin side everything narrows by `thinShare` of that. The BELLY is a swell of its own on the trunk's front over the
  waist (`perFat.belly` a unit, carried by the torso's cuts as `pot` -- composite.js packs it as a negative C.y, the palm
  flag's slot -- and drawn by shell.js TRUNK.pot, round before and a quarter of it over the flanks).
- FRAME: the skeleton's breadth, the shoulders and the hips together (`frame`, +-3.5% sd), independent of fat.
- HEIGHT: the stature's uniform draw averaged with one more (`height` .25), over a wider `stature` (man 1.63-1.93,
  woman 1.50-1.75 m): a crowd of 24 runs about 1.53 to 1.90.
- NECK (`head.neckRadius`): a man's .56 cranium radii, a woman's .38 -- about the mesh face's own neck ring; at .56 and
  .44 her body's neck stood out round the face's from under her jaw up to her ears, as wide as the jaw.
- The FACE's fullness follows the fat in steps (`fullBins`: lean, average, stout, fat -- heads.js `full`, docs/face.md).

What a wider body asks of the rest: the ARMS lean out further than the canon's 5.5 degrees where the waist, the hips or
a woman's thighs below the shoulders would take them in (`abduction`, at most ARM_TOUCH of the arm's radius lying in the
body: a hand rests against the thigh); what hangs clears the belly by the body's outline
(`trunkReach`, its `pot`), before more than behind. Fitted
cloth -- a bodice, a sleeve, hose -- is laid on the body's own parts and fits whatever it is.

Known (2026-11-03, clipcheck): a SEATED short skirt's lap (people.js LAP_SHORT, LAP_SQUASH) lets the thighs through it
already at fat 0 (a tunic's, a tunica's, a cotehardie's: 7.5-9 cm); a fat body adds ~1 cm to it, more under a loincloth
(4.5 -> 9.7) and a doublet's skirt (0 -> 11 cm; seed 16170 gothic). The ring is still centred on the trunk, so a belly
makes it round where it might rather be set forward (an offset along the forward the engines and clipcheck would need).
Standing and walking, the worst clips are as before (whole run: 7,026 kinds over 1 cm, it was 7,172 before the rounder oval).

The TORSO is one shape: three cuts swept as a single flattened lathe through four rings -- the shoulders' rim, the chest
under the armpits, the natural waist, the hips -- closed at the top by a low, squared cap that is the shoulders and at the
bottom by a rounder one down to the crotch (the engine's flat `spine` chain and `caps`). The ARMS hang beside it: the
shoulder joint at the end of the shoulders' rim, the arm's cap ending their line as a deltoid does, the arm 5.5 degrees out
from the vertical -- so below the armpit no arm passes through the chest or the hips, and a bodice and a sleeve are two
sheets that meet at the shoulder, not one passing through the other. The shoulders measure the real mean (bideltoid .28 of
the stature; the joint used to stand clear of the chest, which made .30 and an epaulette over a notch).

## The sheet

A PIECE is a sheet laid round a HOST -- a region of the body -- between two LANDMARKS:

| host | its landmarks, top down |
|---|---|
| `torso` | `collar` (where the neck leaves the shoulders), `armtop` (the top of the arms beside it), `shoulder` (the rim), `armpit`, `chest`, `waist`, `hip`, `crotch` -- and below it, for what hangs from it, `thigh`, `knee`, `calf`, `ankle`, `floor` |
| `arm` | `shoulder`, `biceps`, `elbow`, `forearm`, `wrist`, `knuckles` |
| `leg` | `hip`, `thigh`, `knee`, `calf`, `ankle` |
| `neck`, `head` | `jaw`, `ear`, `brow`, `crown` |

A landmark may be moved by metres (`"waist + 0.05"`) or the piece may stop at a fraction between two (`"0.6 knee"`).
Round the host it is CLOSED (it goes all the way round: a sleeve, a skirt) or OPEN (`wrap`: an arc about the figure's
front, in degrees -- a cloak open at the front is `{ "centre": 180, "span": 320 }`, an apron `{ "centre": 0, "span": 110 }`).
Along it, it may FOLLOW the body (a bodice, hose, a fitted sleeve; `loose` stands it off, most between the landmarks) or
HANG from it (`kind` "hang"): a skirt from the waist, a cloak from the shoulders, swinging behind the stride. How it falls
is drape.js: laid on the body's outline from its top edge down it never goes inside what is under it (`ease` clear), falls
straight from the widest thing above it, or follows the body back in by `hug` (a gown's waist) and `taper` (a pencil
skirt); `flare` is how much wider it gets a metre below the hip, `puff` from its very top (a gathered skirt), `train` more
behind, `curve` late (a trumpet) or early (a bell). It is drawn as a LOFT, an oval at each of at most six knots down it
(until 2026-12-30 one cone: whatever cleared the hips stood off the waist, the hump round every dress). `sewn` 1 starts
it in the cloth above, no step where a bodice and its skirt meet. One hung over the arms (`arms` true) clears them both;
`arms` "left" or "right" (2026-10-29) clears that arm alone, its axis set off toward it and the other arm free outside it --
and its top may FALL ROUND IT (`edge` [drop, high]: at its own top at `high` -- degrees, or a side by name -- `drop` metres
lower opposite). So the himation, the toga, the palla and a sari's end are worn: the `mantle`'s `over` "left" hangs it from the collar over
that shoulder and its edge crosses the chest from there to under the right arm, one cloth (until 2026-12-30 a cape over the
shoulder and a body under it, the shoulder bare where they did not meet).
Down its OPENING the ends of the cloth hang in a CASCADE (2026-10-30, a piece's `cascade` [out, step]: the mantle's
up to .11 m out, the first .09 m down and each further apart and deeper as they fall, each easing out and turning
back in short (shell.js `CASCADE`) -- layerIn zigzags the opening's edges, so the silhouette of a himation's slit or a
chlamys's open side is the classical zigzag of folded ends, not a ruled line). Under such an edge the folds are SWAGS (2026-10-30, shell.js `SWAG`): they run along it -- the himation's roll, the
toga's sinus -- close at the edge and wider below, giving way to the hanging folds a hand's breadth or two further down
(the edge used to cut straight across the hanging folds over a plain front: a board). The wrap's angle counts from the
front toward the figure's LEFT (`left` is 90): the
chlamys and the paludamentum (centre 110: open down the right side, pinned at the right shoulder) were set as though it
counted to the right, their openings on the wrong side; the toga, the himation and the palla are CLOSED
round the body (span 360), the toga's sinus falling to the right hip. It clears what hangs under it with the two axes apart by both offsets.
Mantles (himation, toga, palla, chlamys, paludamentum, shawl) are layer 5, as a cloak is: worn over the girdle.

OPENINGS are cut out of the sheet, in its own coordinates: a NECKLINE at its top edge (`round`, `scoop`, `v`, `square`,
`boat`, with a width and a depth at the front and the back), a WINDOW anywhere (an ellipse or a rounded slot at an
angle round the host and a height on it: a sideless surcoat's great armholes, a keyhole, a tunic's side vents). Its
EDGES are straight, or DAGGED (scalloped, the late medieval fashion), and any edge may carry a BAND of another fabric --
a hem's embroidered border, a neckline's trim.

## How the figure engine draws a sheet

Two ways, chosen from the piece's own geometry, never by hand:

* A piece that FOLLOWS the body is drawn ON it: the body part's surface wears it. Each body part carries a short stack of
  LAYERS (outermost first) -- the region of the sheet that lies on that part (from/to along it, its arc round it, its
  openings), its fabric and colours, its thickness -- and the engine (shell.js) lifts the surface by the thickness of what
  covers each point and, per pixel, shows the outermost layer that covers it: a V-neck shows the shirt under the tunic, the
  tunic's hem shows the hose under it, and where nothing covers the body it is skin. A sleeve to the elbow and a bare
  forearm are one arm.
* A piece that stands OFF the body (a skirt, a cloak, a hood, a bell sleeve, a short sleeve's mouth) is a SHELL of its
  own: a lathe between two cuts round its host's axis, open where its `wrap` says, with its own layers -- and where no
  layer covers a point of it, there is no cloth: the openings are HOLES (the surcoat's armholes, a dagged hem's scallops).

The sheet's coordinates ARE the fabric's: `u` round the host (a whole number of repeats round a closed piece, so the
pattern meets itself at the back seam), `v` down it from the garment's own top edge -- stripes run on from the chest to
the hips, a check is square on the sleeve as on the skirt.

THE CLOTH'S FRAME (2026-10-05). The fabric's coordinates are the part's length (`s`, from its A end) and the angle
round it (`th`). The angle used to be counted from the FIGURE's forward, which does not move with an arm -- so a
working arm's sleeve slid its weave round itself as it swung. Now each dressed part keeps its REST AXIS (its axis
when first posed, in the figure's frame: composite.js `restAxes`, in the second colour's texel, marked -1 in the
strands' slot), and the shader carries the figure's forward and left from that axis to the part's axis now by the
least rotation before measuring the angle: the weave stays on the cloth whatever the arm does (a twist about the arm's
own axis is not followed -- the rig's limbs do not twist).

## Fabrics

A FABRIC is a pattern (patterns.js) of at most four colour SLOTS, in `assets/patterns/fabrics.json`. The engine does not
keep a picture of each colouring: it bakes each fabric once into a layer of a texture ARRAY as the WEIGHTS of its slots
(red, green and blue are slots 1-3, slot 0 what is left), and the colours come from the garment -- so every fabric is
every dye, a whole village is dressed from one small array, and a pattern is exact where it is sharp and mipmapped where
it is far. The dyes are palettes (`assets/patterns/palettes.json`): madder, woad, weld, walnut, undyed linen and wool...

## Cuts, choices and the builder (2026-12-30)

A garment is mostly a CUT with its choices made. The cuts are components: `top` (bodice, sleeves, collar), `frock` (a top and
a skirt joined at the `waistline`, a sash over the seam), `trousers`, `skirt-cut`, `coat`; under them `bodice`, `sleeve`,
`skirt`, `collar`, `lapel`. Each names its CHOICES, a word standing for a set of its params:

    "choices": { "neckline": { "scoop": { "cut": "scoop", "neckFront": 0.09 }, ... }, "length": { "knee": "knee + 0.03", ... } }

and a garment is a few words (assets/clothes/sheath-dress.json): `"params": { "neckline": "scoop", "sleeves": "none", "skirt":
"sheath", "length": "knee" }, "use": [ { "use": "clothes/components/frock", "pass": true } ]`. `pass` hands all it was given
on to the component; what the `use` says itself in `params` is fixed. Levels are settled one over the other -- the component's
defaults, the garment, the wearer (an outfit's `{ garment, params, fabrics }`) -- and at one level a number beats the word that
stands for it. A landmark's name is always the landmark: no param may be called `waist` or `collar` and be used in an
expression. `clothes.js choicesOf(def, params)` says what is left to choose. A `type` (dress, top, coat...) and a `period`
file a garment in the builder's shelf.

**The clothing builder** (assets.html, People & clothes; `assets.html?a=clothes/builder`; viewer/clothesbuilder.js): pick a
garment by type and period, then its cloth and dye a slot, its choices and a few numbers, on a woman, a man or a child, over
other pieces. It edits `clothes/builder.json`; a piece's `copy` is the garment as a file of its own for assets/clothes/. A
new choice in a component shows by itself once builder-menu.json names it. Slots: `main`, `trim`, and `skirt`, `collar`
where the cut has them (the main cloth as WORN unless given: a dyed tunic's skirt is dyed too).

**A collar** (`kind` "collar") is a sheet stood up round the neck and folded over: `stand`, `fall`, `spread`, `tip` (its points),
`gap` (open at the front); `setts` waves `sett` high round its edge make it a RUFF, modelled on the cloth grid near by (shell.js GOFFERED). **Lapels** are a worn layer with `lapel` "notch" or "shawl", drawn along the coat's v. **`over`** lays
a worn piece on its own garment's skirt too (a sash); a garment's `waistband` true tucks a top of its layer in.

**What there is** (170 garments): dresses and robes of every period in the menu, tops, skirts, trousers, coats, cloaks, headwear,
footwear, armour. A new garment is its file, its line in wardrobe.json `garments` and in assets/index.json.

## Hands on the skirt, not in it (2026-12-30)

engine/yield.js, at the end of every pose (skeleton.js `writeAnimal`): where a forearm or a hand lies in the cloth hanging beside
it, the whole arm swings out about its shoulder until it lies on it -- any skirt, gait, gesture. What it holds goes along upright.
Left alone: an arm the cloth is draped over, and one held in a position (a statue's, a trade's).
SEATED in a mantle over the arms, one or both, a sari's end too (people.js `seatPose`), the mantle ends gathered above the elbows, the forearms out from under
it, its cloth worn on the back below: to the seat, the forearms carried its hem out before the belly, a tray.
An APRON goes on over the lap and down the fall by what is left of its length; the fall itself hangs its whole length to the floor.
A RAISED FOREARM lets go of a mantle (shell.js `CLING.slide`): the cloth slides back to the elbow and the arm comes out of its
folds. The clip check counts neither that nor a drape.
A WIDE SLEEVE HANGS FLAT (shell.js `CLING.flat`): its two sides fall together, across a level arm, across the body on one
hanging or raised, never narrower than `flatMin` a side (room for the arm; no step at the elbow). The widest (skeleton.js
`SLIDE.wide`: a houppelande's, a bliaut's) hangs from the elbow of a raised arm, the forearm out of its mouth; the sleeve
round the arm under it ends at the wrist.
A SKIRT OVER TROUSERS clears the thigh as it is dressed (clothes.js `onLegs`: the muscles' swell, the cloth on it), its folds
cut no deeper than the room left over the limb under them (`roomD`), and a mantle clears the belly as well as the chest.
A SHIRT OVER A WAISTBAND comes out to it over 6 cm (shell.js `OVER_EDGE`): the hidden waistband is kept on the belly for that.
The trunk's painted folds run down the whole of it, not from each part's top (both were a ledge at the waist).
HATS are cut in cranium radii times people.js `HAT_ROOM` (room for the hair; a child's head is rounder). A hat is never darned.

## Components and garments

A COMPONENT is a parameterized piece (or a few): `components/bodice` (from the collar to the waist or the hip, its
neckline, its lacing), `components/sleeve` (to the elbow or the wrist, fitted or belled or hanging), `components/skirt`
(from the waist or the hip, its length, its fullness), `components/hood` (the cowl, its face opening, a liripipe, a
capelet), `components/hose`, `components/cloak`, `components/apron`, `components/belt`...

A GARMENT uses components with its own numbers, names its FABRIC SLOTS (`main`, `lining`, `trim`...) and its LAYER (the
chemise is next to the skin, the kirtle over it, the surcoat over that, the cloak outside everything):

    { "name": "Kirtle", "layer": 2,
      "fabrics": { "main": { "pattern": "fabrics/plain", "palette": "madder" }, "trim": { "pattern": "fabrics/braid" } },
      "use": [ { "use": "components/bodice", "params": { "to": "hip", "neckline": "scoop", "lacing": true } },
               { "use": "components/sleeve", "params": { "to": "wrist" } },
               { "use": "components/skirt", "params": { "from": "hip", "to": "ankle", "flare": 0.35 } } ] }

An OUTFIT is a list of garments, each with its fabrics (dyed as the wardrobe draws them), worn in layer order.
A garment says what it is for the rest of the world: `head` (a hood, a cap, a hat: the hair lies flat under it, and
`hat: "none"` takes it off), `feet` (shoes, boots: never on a beast's hooves), `skirted` (ridden in as a tunic of the
same cloth).

## Other times and places (2026-09-27)

The wardrobe's `styles` hold the same lists as its `people` -- by kind, outfits by weight -- for the dress of other ages,
and `makePerson({ style })` draws from them:

| style | garments |
|---|---|
| `greek` | the Ionic `chiton` (pinned loose sleeves, fine pleats, a key border), the Doric `peplos` (sleeveless, its `overfold` hanging to below the waist OVER its skirt -- a garment's standing pieces go on from the skin out in its `use` order, so the skirt is listed first: listed after, it was laid over the overfold and stood out of it in a band at the hips, 2026-10-30); the overfold from the shoulders' line down (2026-10-30: from under the armpits, the bodice showed above it as a bare unpleated shelf -- a tube top; from `armtop`, over the shoulders' cap, its ring flared out to a disc), the `himation` and the short `chlamys` (both `mantle`s), `sandals`, the `petasos` |
| `roman` | the `tunica` (short sleeves, to the knee; a matron's to the feet), `clavi` (the purple stripes: a garment of four `strip`s over it, running on over its skirt), the `toga` (a `mantle` to the ankles, open at the right front, the praetexta's purple hem), the `stola` (girded under the breast), the `palla` |
| `chinese` | the `shenyi` (one deep robe, its crossed collar edged in black -- a `strip` -- great hanging sleeves), the `ruqun` (a short jacket with the `qun`, its skirt, tied high at the breast), the `sash`, the `guan` (a tall black cap: `tall-hat`), cloth shoes |
| `gothic` | the `doublet` (padded, a short pleated skirt) with parti-coloured hose, the `hennin` (a steeple headdress), with the cote-hardie, the houppelande, the sideless surcoat and the hood with its liripipe |
| `indian` | the `sari` (a pleated skirt to the feet and its pallu over the shoulder: `skirt` and `mantle`, a zari border) over the `choli`, the `dhoti`, a kurta (the tunic), the turban and the kaftan of a merchant (2026-10-27) |
| `maya` | the `huipil` (a loose tunic brocaded round the neck) over the `wrap-skirt`, the `loincloth` (a short wrap and its hanging flap: `apron`), a cloak for a noble; ear spools (2026-10-27) |
| `russian` | the `sarafan` (a pinafore dress high on the breast, braid down its front) over the white shirt, the `kokoshnik` and the kerchief; the belted shirt over trousers, the kaftan, the `fur-hat`, boots (2026-10-27) |

New components: `mantle` (a great cloth wrapped round the body over the arms, open where its `wrap` is not: `centre` the
middle of the cloth round the body, `span` how far round), `overfold`, `strip`, `qun`, `hennin`, `tall-hat`. New fabrics:
`meander` (the Greek key -- the Chinese hui fret too), `clouds` (xiangyun silk), `straps` (a sandal's thongs); dyes
`tyrian`, `wool-white`, the `silk-*` colours, `meander-red`/`-black`, `sandal`.

In the world a landmark's people wear its dress (architecture.js `DRESS`: the Greek temples Greek, the arena and the
Pantheon Roman, the Temple of Heaven Chinese, the Gothic cathedrals and the castle Gothic), and two in five wanderers
dress as the people of a landmark standing in that world (or of any style when none has one). The village keeps its own.

**Who wears it (2026-12-30).** A period may also say how its people are drawn: `looks` in `assets/world/periods.json`,
the weights of the skins (pale to dark) and of the hair colours (black to blond, grey, red; people.js `SKIN`, `HAIR`).
Without it all are equally likely.

## The tailor

`clothes.js tailor(form, outfit, { add, bone })`: people.js builds the body and hands it a FORM -- each host's parts
(the torso's three cuts, each arm's upper arm, forearm and hand, each leg's thigh and shin, the feet, the neck, the
head), its landmarks in metres down it, its girth and, for the torso, its half-width at any height with and without the
arms beside it. The tailor:

* evaluates every piece of every garment (a component's params over the garment's, expressions over params and
  landmarks);
* lays a WORN piece on each part it reaches, in that part's own coordinates, its fabric's repeat carried across the
  joints (and a hem band as a layer of its own over the piece's last centimetres);
* builds the STANDING pieces from the skin out, each over the body's outline (engine/trunk.js `trunkReach`, the same masses
  the shader draws), the cloth worn there, the arms if it says (`arms`) and whatever already hangs -- a mail skirt over a
  gambeson's, a tabard's over both;
* lays whatever is worn OVER a standing piece on the torso onto it too, where it reaches (a belt round a skirt's
  top, an apron on it);
* drops what cannot be seen: a layer an outer one covers everywhere on a part (the chemise under a kirtle's bodice);
  the engine reads six at most.

It returns the parts' layers, the standing parts (already added), the skirts and the height of the lowest hem --
the legs a skirt covers are not drawn, and a skirted walk takes shorter strides. Seated, a short skirt becomes a lap
riding up the thighs from the hips' crease, drawn close over them, cut open `LAP_SHORT` of the way to the knees, the thighs and the knees out of it (2026-10-30: it
rounded off closed past the knees, a lens of cloth lying on them like a tray); a long one (2026-10-29: it tilted
forward whole, a bell half again as wide as the knees) is a LAP over the thighs -- flattened, its end well short of
the knees (`LAP_BACK` of its radius), the fall rolling over them -- and a FALL, a part of its own hung straight down
before the shins to the floor, its hem band and folds going on from the lap's: hung forward of the lap's end by what
its flatter depth lacks (`FALL_TUCK` of it, its open top kept inside), so the cloth rolls over the knees into it --
hung at the end itself, the lap's round end stood out over it, a cushion on the knees (people.js `LAP`, `LAP_SQUASH`,
`LAP_BACK`, `LAP_SHORT`, `FALL_SQUASH`, `FALL_FLARE`, `FALL_TUCK`). Behind it the same cloth is WORN on the seat and the
thighs' roots, where the lap does not reach (2026-12-30: bare). A seated build's skirts are no rig's to drape
again (`motion.skirts` empty). A mantle wrapped round the legs (a piece's `lap`: the toga, the himation, the palla) is
cut at the seat and its cloth from the waist down becomes a skirt of its own for the lap and the fall, closed and round
the torso; the skirts under it are under it everywhere and are not drawn. So is a HIGH-WAISTED skirt (a stola's, from
under the breast: its lap hung from there was a slab at the belly over the gap where the thighs are), its own cone
going on at the waist. A part `open` at its end -- a sleeve's mouth, a short lap's hem -- stays open carved
(statues.js), its inside in shade.

**What is worn on top** (2026-10-06, docs/jewelry.md): `outerSurface(form, worn)` hands the tailor's own data to the
jewelry -- the torso's oval and the neck joined by the fillet, every worn layer's thickness over a point except inside
its neckline (the shader's ball), the standing torso shells round it -- as one function of height and angle; a
necklace lies on it. The wardrobe's `egyptian` style (linen kilts, chitons cut as sheaths) dresses Giza's people.

## In the game and the viewer

`makePerson({ outfit })`: `wear` (the garments), `named` (a kit of the wardrobe's: the town guard is `soldier`, the
beast-men theirs), `bare` (nothing: the canon), `hat: "none"`, and the looks (`hair`, `fringe`). Without them a person
is dressed from the wardrobe by kind (man, woman, boy, girl) from their own seeded stream.

THE PERIOD'S WATCH (2026-12-01): a period may dress its guards and its sentry otherwise -- periods.json town
`guard: { outfit, kit }`, read once into index.html GUARD_DRESS / GUARD_KIT (without it: `soldier` and items/kits/guard).
The Greek town's watch is `soldier-greek` (a short madder chiton, clothes/pteruges -- the leather strips -- under
clothes/cuirass in bronze, sandals, the crested helmet) with items/kits/guard-greek (dory or xiphos, the aspis); the
Roman's `soldier-roman` (the red tunica, pteruges, the cuirass in `plain:steel`, a belt, sandals, the helmet with a
scarlet plume) with items/kits/guard-roman (pilum, gladius or spatha behind the scutum). The cuirass is a sleeveless
bodice to the waist, the pteruges a skirt from it: two garments, so either is worn alone. test/periodcheck.mjs asks
the outfit, its garments and every kit item to be there.
The Japanese town's watch is `soldier-japanese` (an indigo kosode, grey trousers, clothes/lamellar -- the do and its
kusazuri in fabrics/lamellar, black lacquer laced red -- a black sash, the steel cap) with items/kits/guard-japanese
(yari, naginata or katana, no shield); the Chinese `soldier-chinese` (a red shenyi, black hose, the lamellar coat in
`lamellar:lamellar-iron` to the knee, laced indigo, boots) with items/kits/guard-chinese (dao or spear behind the rattan
shield, the guandao, an officer's jian). fabrics/lamellar: plates with rounded corners in rows, each row hung from its
band of lacing (slot 0 the plates, 1 the lacing, 3 the gaps; palettes lamellar-black, lamellar-iron).
Every walled period has its watch now (same day): Egypt's spearmen in the linen kilt (spear, axe or javelin behind
items/shields/egyptian, an oblong of hide), India's in a saffron quilted coat and turban (spear or curved sword, the
dhal), the Islamic town's in mail over the entari (shamshir, spear or mace, a small round shield), the Ottoman
janissary in a blue kaftan and the tall white felt cap (musket, sword, spear), the Byzantine klibanion -- the lamellar
in iron -- over a madder tunica (spear, spatha or mace behind the kite), Russia's in mail (spear, axe, mace, the
musket), the Maya warrior in the white quilted cotton (the ichcahuipilli: the gambeson in `quilted:undyed`; spear, club
or javelin behind items/shields/maya), and the industrial town's line infantryman in the scarlet coat with his musket.
The medieval town keeps `soldier` and items/kits/guard; the modern town has no wall, so no watch.
Their helmets (same day): clothes/conical-helmet -- the pointed-hat component in steel, its `length` the cone's
(cranium radii): .8 the Chinese, .85 the Byzantine, 1.0 the Islamic, 1.5 the Russian shishak (a cone 8-15 cm) -- and
clothes/jingasa, the ashigaru's black lacquered war hat (the brimmed-hat component, a low crown on a broad rim). The
medieval steel cap stays the medieval watch's.

`assets.html`: **Clothes** -- a garment on the canon's body (a skirted one on a woman), edited live; **Garment
components** -- a component worn alone; **Wardrobe** -- ten villagers dressed from it; **Patterns / fabrics** -- the
cloths as a sheet, each in its dyes. `wardrobe.html` is the bench: every garment over a shirt and hose, the kits,
every hat, hairstyles, poses, trades and faces.

Cost, measured on this machine (headless): dressing a person takes about 4.7 ms (the bare body 0.9) -- about a
second for the ~240 people of a world. The shell material now DISCARDS (a standing piece's openings), which costs
the figures early depth rejection; if that shows on the iGPU, standing pieces can move to a material of their own.

## Limbs and static cloth (2026-10-23)

The cloth does not move with the body, so two cases let a limb come out through it, both now handled by rules, not
per-garment fixes:

- **A thigh under a skirt is a BONE** (people.js: posed, never drawn) -- only under a skirt reaching past the knee
  (2026-10-24: from 80% of the thigh down, a guard's tabard left the thighs' last hand's breadth missing above the boots). It used to be "hidden" by an empty cut
  (`clip: { lo: 1e3, hi: 1e3 }`), which the shell engine drew whole after all; a standing thigh only looked hidden
  because it lay inside the skirt's cone, and a crouch (skeleton.js `an.rest`, the gestures' `crouch`) brought the
  knee out through the front of the gown.
- **Under a cloak the upper arm stays down.** The tailor reports `armsUnder`: the lowest edge of what is hung over the
  arms (a cloak, a mantle, a hood's fall; clothes.js `arms` pieces). When it reaches below mid upper arm, the figure's
  gestures are built low (people.js LOW_ARM: the upper arm never lifted out to the side, at most 32 degrees forward;
  a forearm swung sideways -- a clap -- swings up in front instead), so the forearm and hand do the gesture and come
  out from under the cloak's front: a cloaked wave is a wave from the elbow.
- **A stride no wider than the hem.** Where a skirt hides the thighs, both the walk's and the run's stride are capped
  by its hem (people.js `cap`: the lowest skirt's bottom radius, front to back, less half a foot), and the run's knee
  lift halved: a child running at tag in a gown had a foot swinging out behind the hem with nothing above it. A tunic
  above the knee leaves the stride alone.
- **A bell sleeve sags.** Its mouth piece (clothes.js `hang` on the arm) carries `sag` (skeleton.js): each pose its
  axis is tipped toward the plumb line by up to the cone's own half-angle less a margin (`atan(flare) - .08`), so the
  sleeve's top rests along the arm and the cloth hangs below it -- arms out or raised no longer hold the bells up like
  trumpets, and the arm inside never comes through the side. The bell is one piece past the elbow (the hand's length
  added to the forearm's: loose cloth does not bend at the wrist); it used to be cut at the wrist, and a sleeve running
  past the knuckles never counted its last piece as the mouth.
  Only the mouth piece has the garment's edge (clothes.js `dress(len, mouth)`): its hem band and dags. A sleeve
  from the shoulder (the dalmatica's) is two pieces, and both had a hem band -- a second gold ring at the elbow.
- **Seated, the shins show whole.** A long skirt hides all but the last few centimetres of shin standing; seated it
  goes over the knees as its lap and its fall, so the clip is skipped for `pose: "sit"` -- the shoes used to stand below
  the hem with nothing above them.
- **Reclining, the cloth falls in** (people.js `recline`): a figure built standing and laid on its side by its joints
  (a pediment's corner) keeps its skirt -- and a mantle wrapped round the legs -- to RECLINE_FLARE: a long gown's bell
  laid along the floor was a megaphone wider than the figure was tall -- and those pieces lose their `cascade`: its
  teeth hung down the piece, and along a body lying on its side they were a torn edge across the hips (2026-10-30).
- **No folds on a cap** (shell.js dressAt `axial`): folds round a piece meet in a star on its round end (a lap's at
  the knees), so they fade where the surface faces along the axis or lies past an uncut end; a worn piece running on
  past its part (a bodice's `pleats`) folds half as deep as a hem.
- **A skirt over rising thighs drapes forward with them** (skeleton.js `DRAPE`, shared with joints.js `setAngles`):
  a skirt part (the person's `motion.skirts`) is turned forward by .55 of the thighs' MEAN swing, up to 70 degrees --
  a crouch or a stoop (a gesture's `crouch`: tending, scrubbing) lifts both thighs and the skirt goes with them; a
  stride's thighs swing both ways and leave it hanging. The robes of the Islamic and Ottoman styles had both knees
  out through the front while tending a fire (found by the check below).
- **A skirt falls ONTO the legs** (2026-10-30, shell.js `CLING`; a piece's `cling`, the skirt component's .5): a
  standing piece hung over the legs is no longer its own cone. Round each way from its axis, its outer wall reaches at
  least as far as the legs do anywhere ABOVE that height -- cloth falls straight on from the furthest it was pushed, so
  a bent knee carries the front of a gown out to its hem and a stride carries the skirt with the leg -- plus its ease;
  where its cone stands further out, it comes in `cling` of the way, so a chiton falls as a column along the legs (a
  statue's peplos) and a stiff skirt (`cling` 0) keeps its bell. It comes in over the first `settle` of its top radius
  below its top (the hips are the torso's), and is shaded by the drape's own normal. The vertex stage does it: a cut
  shell is a one-part chain, so its spare chain texels carry the four leg parts' slots and its cling and ease. A piece
  hung over one that clings clings too, never harder than it and clear of it by its own ease (cling 0: pushed out
  only, a toga over a striding tunica); seated, a lap and its fall do not (they are hung by the knees already). The
  clipping check still measures the plain cones: the cling only ever moves cloth in toward the legs, never closer than
  their reach, so it cannot add a clip there.
- **A mantle is DRAPED over the arms** (2026-10-30, the mantle component's `cling` .7): hung over the arms (`arms`),
  a mantle falls from the UPPER ARMS it covers as a skirt falls from the legs -- their slots in the spare three of
  its own chain's texels (`ch.yzw`; the legs keep `ch2`) -- so it lies on the shoulders, falls straight from the
  elbows and is pushed out by a knee below, its cone's flare taken in. It was a lampshade: a cone from a ring that
  cleared the arms, flaring a quarter of a metre past them to the hem, the arms and whatever the hands held lost in
  it. A forearm held out is not among what it covers: it comes out through the cloth, as an arm comes out of a
  himation. Only what hangs on DOWN OVER THE LEGS under a piece holds its cling back (a cape over the shoulders, a
  peplos's overfold to the hips do not: an overfold under its skirt kept the reclining peplos a rigid tube);
  the antique gowns cling harder so a mantle over them can (the linen chiton .75, the stola and the tunica .7, the
  woollen peplos .6).
- **Cloth hung across, not down** (2026-10-30, shell.js `CLING` give): cloth falls straight on from the furthest it
  was pushed only as far as it hangs DOWN its axis. Tipped -- a figure reclining on its side, its gown's axis along
  the floor -- it gives: what pushed it out higher up the axis holds it out less by `give` metres a metre past it (the
  tangent of the axis's tilt from straight down, at most `giveMax` 3), and its cling grows toward 1 as it tips (a bell
  does not stand on its side). Lying, the cloth lies on each leg as it comes to it and falls off a drawn-up knee
  toward the shin; it held the knee's reach and the bell's flare to the feet, a closed tube round both legs. Upright
  (a standing figure, a walker's swing) the tilt is a few degrees and nothing changes.
- **Cling comes in over an onset** (2026-10-30, shell.js `CLING.onset` .8): below the highest point of what it drapes
  over (a hip joint), over `onset` of its top radius. Just above it there was nothing to fall from and the cone stood as
  it was; just below, it was pulled in whole, and the wall stepped in across the skirt there and showed its dark lining
  through the tear (a slot at the hips on most figures).
- **A mantle is laid on, from its top** (2026-10-30, clothes.js `over`, shell.js `drapeReach`, LAID ON): a piece hung
  over the arms drapes over the chest it hangs from too (its `over`: the legs in their four slots, then the arms it
  covers, then that part), and a flat part reaches as deep as it is that way (the torso squashed front to back: round, it
  held a mantle a barrel's depth out). Draping over the part it hangs from, it is laid on from its top -- no `settle`
  below the top and no `onset` below what it drapes over (the shell packs it 2^20 in the part's cling word). The cape
  over the shoulders (mantle.json: `cling` with the body, `open` at its wrap) was a cone 4 cm deep and a quarter metre
  wide, a flat millstone's brim round the neck standing a hand off the back; it now slopes over the shoulder, its folds
  showing, and the mantle's top lies on the back below it.
- **A mantle falls in under the arms** (2026-10-30, shell.js `CLING.tent`, `CLING.fall`). An arm a mantle
  covers holds it out only so far below the arm's end -- it gives `fall` metres a metre past it (the torso and the legs
  do not): the cloth falls in from the elbows toward the hips, where it hung a box's walls straight down from both
  elbows to the hem. A mantle over both shoulders can still have a FALLING EDGE (`edgeHigh`: the side it falls from,
  that shoulder it is worn `over` by default): the palla is wrapped from the left, its edge across the body from the
  left shoulder to under the right arm, the tunica showing above it -- it had been an open coat.
- **The forearms under a mantle; a raised arm out of it; seated, still draped** (2026-10-30). Falling in under the arm,
  the cloth came out through the forearm by the wrist (a grey facet of arm in the drapery): the forearm holds it out
  too -- skeleton.js finds each covered arm's forearm in the very next slot (people.js adds arm, forearm, hand in that
  order: `cling.fore`), the shell packs 2^21 and `drapeReach` reads that slot, where the forearm's elbow is within the
  piece's length (a cape on the shoulders ends above it), never for the tent -- and the HAND in the slot after it
  (where it is a flat part, its wrist within the piece's length, squashed palm in as it is drawn): a hand hanging in a
  mantle had its fingertips out through the cloth, a pale oval on every carved himation's flank. A toga now hangs over the orator's bent
  forearm, the hand out of its fold. An arm's end RAISED above the piece's top is out of it and holds nothing out (it
  hung a curtain from a raised hand). Seated (people.js), the lap and its fall keep no drape -- a lap draped over the
  thighs came in off its fall, crevices at the knees -- but what is draped over the arms stays draped, without the legs:
  undraped, a seated figure's cape stood a millstone and its mantle a bell round the torso to the seat.
- **Between the legs it sags; a seated fall lies on the shins** (2026-10-30, shell.js `CLING.sag`, `sagMax`; people.js
  `FALL_CLING`, `FALL_EASE`). A cling's reach is what it lies over at the most -- a hull, a straight chord between two
  legs: a ray from the axis that meets none of the legs crossing its ring passes through the gap between them, and the
  cloth there sinks `sag` (.6) of how far the ray misses the nearer one, at most `sagMax` (5 cm): a valley between a
  striding gown's knees. A seated skirt's FALL (from the knees to the floor) is draped over the shins it hangs before
  (`over`: the shins alone, the feet out under its hem; its cling marked `seated`, kept where the seated figure's other
  laps lose theirs): a drum from the knees to the floor, it stood a column under every seated statue's lap. A long
  skirt's LAP lies on the thighs too (`LAP_CLING`, `over` the thighs, `seated`): left round, it stood a dome over the
  knees; laid on them, it sinks between them. The fall is LAID on (its lap among what it is draped over: full cling
  from its top, no onset): clinging only below its top, its round open top stood out over the clung lap, a square
  corner at the knees -- now it rounds over each knee. (A leg's end taken as a ball in the reach, the lap rounding over
  the knee past the thigh, was tried and dropped: the lap then reached past the fall and its underside showed.)
- **The hem rises where the cloth is carried out** (2026-10-30, shell.js `CLING.rise`, `riseMax`): cloth pushed out
  over a limb spends its length going out and hangs the shorter below -- round each way, a clinging piece is taken in
  by `rise` (.8) of its reach at the hem past its own girth (at most `riseMax` of its length), its rings laid over what
  is left. A kneeling figure's skirt fell from the knee to the floor a box; now its hem climbs to the knee in front.
  A striding knee lifts the hem a little; standing figures barely change.
- **Worn at another layer; folds no deeper than the room; a piece wholly covered** (2026-10-30, clothes.js): a wardrobe
  `wear` entry may give the `layer` it is worn at, over its garment's own -- the peplos's belt at 2, girded under the
  overfold (at its own 3 it sat over the overfold, a strap round the folds). A piece that does not cling counts its
  ROOM: how far in its cone may go anywhere down it before meeting the body or the cloth under it, at the folds' full
  depth (shallower toward the top, fabric.js `FOLD_TOP` .35 of it there); carved, a fold is cut no deeper (packed in
  L3.z from 16384 as room in mm + 1; shell.js dressFold) -- an overfold's valleys over the skirt cut through to it, a row
  of the skirt's teeth. What a clinging piece is draped over but NOT held out by (`holds`: only what hangs on down
  past it) gets room 0: the overfold to the hips under a himation is laid over by its cloth, no valleys. A torso piece
  wholly under a whole closed piece that covers its height (`covered`: the matron's tunica under the stola) is not
  carved (statues.js: a bone) -- its stone never shows, and its cone cut through the one over it.
- **What holds a mantle out is drawn close with it** (2026-10-30, statues.js fitToPose; clothes.js `cling.holds`,
  `cling.trunk`): an arm raised out of a mantle draws its cloth close (docs/arch.md); what it hangs over and is held
  out by (a matron's stola and tunica under her palla) is drawn as close and LAID on what it hangs from, or the palla
  lay inside its skirt and the stola's folds showed it through in teeth. Drawn close, the cloth lies on the TRUNK it
  hangs over in the slots the arms left (the belly, the hips): on the chest and the legs alone, a woman's hips came
  out through the palla in a bare band under a step. Laid over the legs it spans down as a gentler tent (shell.js
  `CLING.tentLeg` .7: at the shoulders' 2.2 it stepped out over the hip joints in a shelf), and the sag between the
  legs comes in over `sagIn` below their top.
- **Carved, a mantle clings as its cloth would** (2026-10-30, clothes.js `cling.want`; statues.js fitToPose;
  statuary.json `drape.carved` .9; shell.js drapeReach): a clinging piece keeps its own cling as `want` beside the `k`
  that what it hangs over holds it back to (a houppelande's skirt clings .5). In stone it clings at its `want`, and
  one hung over the arms at least `drape.carved`, with what holds it out drawn as close: what was left of its cone, cut
  to clear a gown's bell, stood a wall of stone from the elbows down (a Gothic queen's, a king's, a Byzantine palla's
  brim). The cloth falls in under a HAND it lies over as under the forearm (it is flat, but the arm's end): it hung
  walls straight down from both hands to the hem. A sleeve on an arm a mantle lies over is carved close (as on a
  raised arm): hanging in its bell, a houppelande's sleeve came out through the king's mantle at the hand, a fin.
- **Seated on the floor** (2026-10-30, people.js pose "floor": a Buddha cross-legged, statues.js): every standing piece
  on the torso is cut `FLOOR_HEM` of the thigh's radius under the hip joint, its hem along the thighs' tops, and drapes
  the arms and chest only; the legs are drawn whole under it (no hem hides them). Hung its length, the robe stood a
  drum into the pedestal; cut under the crotch and draping the legs, a lampshade out to the knees.
- **An outfit's own hair and beard** (2026-10-30, wardrobe outfit `hair`, `beard`): an outfit may set the hairstyle it
  is worn with and the beard (face.js BEARDS, over the face's own draw; heads.js keys the face by it) -- the Buddha's
  `ushnisha`, snail curls carved, and `beard: "none"` (a seed's carved curly beard sat on a Buddha's chin).
- **Statue-only outfits** (2026-10-30, clothes.js drawOutfit): an outfit marked `statue` in wardrobe.json is carved, never
  worn -- drawn only where a statue's dress names it (people/statuary.json `dress`): the Greek `hero` (the himation
  alone, the chest bare) and the `nude`.
- **A painted statue's drapery is dyed** (2026-10-30, clothes.js drawOutfit `avoid`; people/statuary.json `paint`): the
  palettes in `avoid` (undyed, wool-grey, russet, linen) are not drawn where a garment's choice has others. A painted
  kore wears a coloured chiton and himation, not the undyed wool a villager might. A choice with nothing else keeps its own.
- **A standing piece begins where its cloth does** (2026-10-30, shell.js `dressTop`, `EDGE_RIM`): its rings are laid
  round each way from its layers' top there (a mantle's falling edge, lower on the side it falls to), not from the
  cone's. Cut at the cone's top, with the cloth cut away below it pixel by pixel, the wall stood on at the cone's girth
  above the edge, and the lining showed through the gap to the body: a dark slot along every himation's edge. Painted,
  that rim is open (the cloth's own thickness). Carved, it is closed like the waistband (a standing piece keeps its
  `lid` in stone, and its hem is shut with it), lit as cloth's top: only the lining and a hem's underside are hollows in
  shade. The vertex counts the angle round the piece as the fragment does (`clothFrame`, one function for both).
- **Cloth that trails** (skeleton.js `TRAIL`, a piece's `trail` in degrees: the cloak's body 14, the mantle's 8): a
  cloak's hem is swept back as its wearer goes, `walk` (.35) of its `trail` at a walk and all of it at a run, on a
  damped spring (`w` 6 rad/s, `zeta` .45) so it swings on past when they stop; and as the body turns, the cloth's
  heading lags behind it (`turn` 4 /s), the hem twisted by that lag (`twist` .6, at most `maxTwist` .5 rad). Per
  figure, on the frame's clock (display only); a part that trails is never cached as still.
- **A cloak's front lifts with the arm** (skeleton.js `LIFT`, a torso piece's `follow`): the cloak is three pieces --
  the back and a panel either side of the opening (components/cloak: `body`, `front a`, `front b`, their `wrap`s
  meeting) -- and each panel swings forward with the arm on its side (the wrap's middle tells which: +z is the rig's
  "L"), `follow` (.5) of that arm's swing forward in the chest past `from` (8 degrees: a hanging arm, a walk's swing
  leave it), at most `max` (45). A raised hand lifts the cloth's edge instead of coming through it, and a carried load
  opens the cloak over both forearms. Measured with the check below (n=2): the cloak's clips 2010 -> 1535, their mean
  depth 4.6 -> 4.0 cm (a rigid panel cannot fold round a forearm bent up to the brow: those remain).

## Checking for clipping (2026-10-23)

(2026-12-30: the check knows the DRAPE -- a limb in a piece's `cling.over`, with an arm its forearm and hand, has the cloth laid
over it by the shader and is no clip --, a hand's flatness, the lofts. Counts from before are not comparable: the same clothes
went from 9,949 kinds to 5,449 by the drape alone, then to 3468 by the arms' yielding, the seated mantles and flat hands. It reads 4,177 since the widest sleeves hang from a raised arm's elbow: the forearm coming out of them is counted, and meant.)

`python3 test/clipcheck.py [QUERY]` (clipcheck.html, clipcheck.js; no GPU, a couple of seconds) dresses people of
every style and kind, `n=` seeds each (4), standing, sitting, carrying, on guard and drawing a bow, and poses each
through `CLIP_STATES` -- a walk's and a run's stride at eight points, every gesture at eight moments -- with the
skeleton's own `writeAnimal`. Every HANGING piece (skirts, cloaks, capes, hoods' falls, bell sleeves: the cut cones of
clothes.js `standPiece`, oval by their `squash`, open where their `wrap` leaves them open) is tested against every
limb that is drawn, as the engines draw both: the limb a round cone thickened by the cloth worn on it, the piece its
cone, its angle counted from the figure's forward as shell.js counts it. A limb's surface past the cloth by more than
`tol=` (1 cm) -- out through it from inside, or into it from outside -- is a clip, unless another hanging piece covers
that point (a thigh in the skirt a sleeve hangs against) or it lies at the joint the piece starts from (a forearm's
sleeve always meets the upper arm at the elbow). It prints the worst of each garment piece, limb and motion, with a
person to see it on: `wardrobe.html?specs=[that person]&crowd=0` (`&gesture=` in the spec, `&t=` to freeze), and
`clipcheck.html?specs=[...]` lists that person's every clip by the parts' own ids.

Known and left (2026-10-23): with the forearm raised, a middling bell sleeve tips toward the plumb line and onto the
upper arm (shenyi, ruqun: ~6 cm) -- a real sleeve slides down the arm and folds, which a rigid cone cannot;
and a hood's fall that a raised arm goes through (the bow-drawing arm). The cloak now lifts with the arm (above).

THE HAIR UNDER A HAT (clipcheck.js `hairClips`, in the same run): the mesh hair of everyone wearing something on the
head (heads.js places it as the game does) against each head piece -- a crown (a cone, its top closed), a cowl (a
ball, open at the face) -- printing how far the worst hair point comes through and what share of the hair does. A
point inside ANOTHER standing piece is hidden by it (an official's tall kavuk stands out of his turban; a hood's fall
covers the nape); a brim (a slab a few centimetres thick) covers nothing. The check used to skip every piece whose
cut lies behind its centre -- meant for the brims, it skipped all the hoods, caps, headscarves and turbans, so these
were never checked and never counted as cover. Found then: under a headscarf or a maphorion the flat hair's ends
showed at the nape below it; a garment that covers the hair whole now says so (`"hair": "none"`: headscarf,
maphorion) and people.js draws none under it; under a coif or a bonnet it is tucked up (`"hair": "tucked"`,
`items/hair/tucked`): it shows over the brow and ends inside the linen above the nape. A hairstyle worn under something says `"covered": true`,
and the face then puts no flower in it (heads.js `hairFaceParams`). The scalp itself is drawn in the hair's colour
wherever the haircut's cap covers it (face.js `hairy`), so thin hair shows no skin. Left: a poke bonnet shows the hair at the nape (as it does), a hood's
ball by the check's reckoning (its fall hides it: seen from behind).

## A sleeve bends as one sheet (2026-10-24)

A worn piece was always one sheet on one swept arm (its layers run across the elbow), but the arm itself bent like two
tubes: the ring at the elbow was a circle turned halfway, which pinched a bent elbow to cos(half the bend) of its girth,
and past a few metres no ring fell on the elbow at all. Now a joint between two long parts is a SEAM shared by both
(shell.js "THE JOINT IS A SEAM", docs/engines.md): the mitre of the two cones, one ring of points that moves with both,
always a ring at every detail -- the sleeve, the hose at the knee, the bare arm alike. And a limb's top belongs to the
body: an arm's and a leg's ROOT (people.js `ROOT`, 1.6 of its top radius) keeps its rest as the limb moves and the limb
bends out of it, so a sleeve's top stays sewn in at the shoulder instead of its round end swinging out behind it.
Left: the hand and the foot are shells of their own (a flat hand, a shoe), and the bodice and the sleeve still meet
where the arm's shell meets the torso's, as before.

## Folds, hems that wave, skirts that sway (2026-10-24)

- **Folds** (`shell.js` `foldPhase`, the `pleats` of a piece): not even pleats (a ribbed cone) but `pleats` folds
  round it whose phase is warped by a few slow waves -- more so lower down, where folds fan out -- shallow gathers at
  the top of the piece deepening to the hem; a broad lit ridge and a narrow dark valley, the same profile tilting the
  normal. The skirt component folds softly by default (`pleats` 9); stiff ones say 0 (the gambeson, mail, the tabard);
  the kilt 26. The mantle folds 20 times round (its `pleats`; its cape .7 of that -- a dozen round so wide a cloth read as a board, 2026-10-30); the cloak, overfold, bell sleeve and the hood's cape and fall fold too (the hood's fall flares
  .4 now: straight, it read as a lampshade).
  A HAND'S WIDTH APART (2026-10-30, clothes.js `FOLD_W` .14 m, `foldsRound`): a pleated standing piece has at least
  one fold every `FOLD_W` round its hem, more than its `pleats` where it is wide -- a bell sleeve's nine round a wide
  mouth, a long gown's default nine, were a hand and a half wide each, a smooth cone (painted people's too).
  EACH FOLD ITS OWN DEPTH (2026-10-30, `FOLD`, `foldDeep`): cut all alike they read as a fluted column, so each valley
  is `lo` to `hi` of that depth, by its number round the piece and the piece's slot, and another by the hem -- some
  deepen as they fall, some die out; the depth changes at the ridges, where nothing shows, and the hem's wave follows.
- **The hem waves** with them (`HEM_WAVE`: a valley lifts it by that share of a fold's width): `layerIn` lifts the
  hem, and a standing piece is cut where no layer is, so its silhouette waves; a hem band keeps its piece's pleats and
  follows.
- **Sway**: a standing piece's `anim.sway` (3 degrees) swings it side to side once a stride with the legs
  (`skeleton.js`), as the hips carry it from foot to foot.
- **Trims drawn person by person** (wardrobe.json, `clothes.js drawOutfit`): a param given as a LIST is drawn from it
  -- the folk's tunics and kirtles carry `hem: [0, 0, .03, .04]` and a `trim` fabric list (undyed, black, madder, woad,
  braids, a check), so some wear a contrasting band at the hem and most none; only listed params draw from the seed.
- **No fringe under a hat** (people.js face `fringe`): the flat hair a hat leaves kept its forelock, which came through
  a coif, a bonnet, a hood's cowl, a fez (clipcheck: up to 58 mm) -- under any hat the face goes without it. The coif
  and the bonnet cover the hair (`hair: "none"`, as the headscarf): the flat hair still came 5 cm through them. Left
  (clipcheck n=4): 4 kinds over 5 mm, the worst a child's hair 20 mm through a fez -- it was 9 kinds, 58 mm.
- **A cowl drawn out behind** (clothes.js `cowl`: `length` head radii, `taper`): the hood's cowl runs back along its axis
  and narrows a little (.5, .86) -- a hood, not a ball round the head; other cowls keep the ball (length 0).
- **A pouch at the belt** (components/belt `pouch`, the belt garment's default 1): a leather purse hanging at the left
  hip -- a thick worn patch (16 mm proud) under the belt, standing out over a tunic or the top of a skirt.
- **Standing pieces end at their hem** (clothes.js `standPiece` dress, `LAYER_TOP`; fixed later the same night): a
  standing piece's layers ran from -1e3 to 1e3, so on a skirt, a cloak or a bell sleeve the fold depth was one value
  all down it, the hem wave and the soiling sat at 1e3 m (never seen), and dags never cut -- the claims above held only
  for worn pieces. Now a piece ending at the garment's edge has its layers end at its own length (`len`) and begin
  LAYER_TOP (.25 m) above it; seated, the layers that ended at the hem move with it (people.js -- an apron keeps its own
  end). HEM_WAVE .12 (at .22, once real, it read as dags). Clipcheck unchanged.
- **Brims with a thickness** (components/brimmed-hat `brimT` .1 head radii, ~9 mm): at .05 a straw hat's or a felt
  hat's brim read as a hairline from the side.
- **A crested helmet** (2026-10-30, `clothes/crested-helmet`: components/cap + components/crest): a `brim` may stand
  square to an `axis` round a `centre` [x, y] (head radii) -- the crest is one turned upright, fore and aft over the
  crown, its lower part sunk in the cap; the cap's `brow` (.38) is its cut's height at the front, .62 for a helmet pushed
  up off the face, the hair showing under it. Worn by Athena's statues (a marker's `wear`, people.js outfit `add`:
  garments put on over the drawn ones, one for the head in place of any hat).
- **A crown and a mantle for the portal's kings** (2026-10-30, `clothes/crown`: components/circlet; `clothes/mantle`):
  a `cone` piece may stand `around` -- n of them in a ring `ring` head radii round the head's upright through `at`, the
  first in front, each leaning `out` -- and a hat's `crown` piece may sit `x` forward of the head's middle: the circlet
  is a band over the brow and `points` (0: a fillet) standing off its top edge. The medieval mantle is the antique
  mantle component (open down the front, to the calf), so carved it lies on the arms; the cloak hangs clear of them and,
  with a hand held out, stood from the shoulders as a pair of wings, its lifted front panel a tray of stone. Gothic
  statues (statuary.json `dress`) are the portal's figures, wardrobe outfits marked `statue`: `king` and `saint` (the
  houppelande and the mantle, crowned or bareheaded), `queen` and `veiled` (the gown, the mantle, the crown or the veil)
  -- they had been a gallant in a felt hat's broad disc and a lady under a hennin.
- **Patches** (shell.js `PATCH`): about three worn pieces in ten (by their layer's slot: it stays where it is) carry a
  darned square of near-matching cloth -- a shade off its own, a touch of its second colour -- edged with a dashed
  stitch, at a place round it and down it drawn from the same hash; not on bands or thin pieces, gone where finer than
  a few pixels.
- **A seam is no hem** (clothes.js tailor: `seam` on a standing piece the next one of its garment hangs on from -- a
  hood's cape above its fall, a mantle's cape above its body): no wave, dags or border there -- once the hems waved for
  real, they cut slivers of holes along those seams. The hood's fall flares .25 in 9 broad folds (at .4 and 14, with
  the wave, it read as a frill).
- **Sleeves fall off a raised arm** (superseded, see A WIDE SLEEVE HANGS FLAT above; skeleton.js `SLIDE`, clothes.js `fall` on every hanging piece of a sleeve):
  once the arm rises past level, the sag's limit (keep the arm inside the cone) gives way over the first .35 of the
  rise, and the piece hangs plumb from its top ring, the arm going up out of it -- a dalmatica's upper sleeve from the
  shoulder, a bell from the elbow. (First it was shortened instead, to .35 of itself with its mouth drawn in -- still a
  funnel round the raised hand; that is gone.)

## Creases, hands, and cloth that is stiff (2026-12-30)

- **A loose edge is a MOUTH** (shell.js `MOUTH`, `dressMouth`): where a worn piece ends standing off the body by 4 mm or more (a
  bell sleeve, a T-shirt's sleeve and hem, a shorts' leg) the body's ring nearest its edge is laid exactly on it, and the next one
  is folded back up inside -- a hollow with the cloth's plain, darker back, the hand coming out of it. Which rings those are goes by
  the mesh, never the pose. Before, each vertex was lifted if it happened to lie under the cloth: the step from sleeve to skin was a cone
  between two rings, and jumped as the arm swung. Toward such an edge the cloth is lifted straight out from the limb (beside a
  skirt the blended normal leaned, and pushed the ring above the edge out below it).
- **A sleeve ends at the wrist** (clothes.js `ON_HAND`): one reaching less than 2.5 cm past it is not carried on onto the hand.
- **Creases** (shell.js `CREASE`, `creaseH`): worn cloth has shallow folds where a body folds it -- at the elbow, the
  armpit, the waist, behind the knee -- in the shading only, no vertex moves. A garment that does not crease says
  `"stiff": true` (cuirass, lamellar, mail, gambeson, pteruges, puffer jacket, hi-vis vest).
- **Bare skin** carries the statues' anatomy softly (`FLESH`), eased off at the joints.
- **Hands** (`HAND`): a palm wider than it is thick, fingertips in an arc, and a thumb of its own (people.js `thumbL/R`,
  `palm`: never swept into the sleeve's chain).
- **The cloak** (components/cloak.json) lies on the shoulders and falls from them in one cloth from the collar (`cling` .22).
  A **hood**'s capelet runs up the neck into its cowl.
- A whole person is about 7% dearer than before (wardrobe row 1, 33 people: 153,349 triangles, then 164,473);
  with the lofts, collars and the row's new garments the same row draws 205,229.
- **A T-shirt's and a polo's sleeve** falls loose from the shoulder (the mouth's hang starts at `biceps - 0.12`): from
  lower down it came out through the fitted sleeve in a ragged ring.
- **The arm sits further into the shoulder** (body.json `arm`: gap -.011, drop .012, lean 7), its cap lower than a ball's
  (shell.js `ARM_CAP` .58): the shoulder's line runs on into the arm. The price: hands and forearms brush wide skirts a
  little more often (test/clipcheck.py: 10194 kinds of clip against 9623), hardly deeper than they did.
- **A mantle stands 4.5 cm off the gown under it** (components/mantle.json `ease`): at the usual .6 cm the gown's folds
  came out through it, a comb of slits at the hem of every painted statue.
- **A peplum is no lap** (people.js `PEPLUM` .4): a seated man's doublet skirt, over the hips and no further, hangs down
  onto his thighs. Laid along them from the waist, as a gown is, it stood out round the belly, a tray 12 cm through him.
