# Pic2d: the language of the 2D pictures

`assets2d/` holds pictures of things (animals, people, tools, places ...) written as TEXT: what a thing is made of, not
lines of an outline. `pic2d.js` reads the text and draws the SVG, in the page (`assets2d.html`, with a live editor) and in
node (`code/tools/pic2d.mjs`).

    assets2d/colours.txt          colours by name (skin2, oak, brass ...)
    assets2d/parts/*.txt          KINDS: what several pictures share (person, arm, eye, wheel ...)
    assets2d/things/<group>.txt   PICTURES of a group: things/animals/birds.txt holds animals/birds/blackbird ...
                                  (a long group in several files: birds.txt, birds.more.txt -- one group)
    assets2d/concepts/<topic>.txt which picture shows which dictionary concept
    assets2d/<group>/<name>.svg   what is built from them (never edited by hand)

## One structure

**A thing is a KIND with its own settings, made of named PARTS. A part is itself a thing, placed on its parent.**
Kinds, pictures and parts are the same definition; a picture only has a title. At the bottom are a dozen shapes.

    blackbird : songbird "Blackbird"       a definition: name : kind "Title" settings
      coat black                           a setting of the kind
      beak amber                           a part the kind has: changed
      head.eye ring gold                   a part's part (or written indented under `head`)
      tuft: leaf 14,5 black at head.top    a part of its own -- name: kind settings place
      no crest                             a part left out

    songbird : group                       no title: a kind for others
      with coat brown, legs tan, tilt 24   its settings and what they are unless told
      point neck 40,-20                    a named place on it
      ...parts, painted in the order written, later ones over earlier ones

A line `name ...` changes the part `name` if the kind has one; otherwise it adds a part of that kind (an unnamed part gets
its kind's name). `name: kind` with a name the kind has replaces that part and keeps its place. `# ` comments; a line that starts with `... `
goes on from the one before. `@` lines say something about the picture: `@note` text, `@3d` the 3-D asset's key, `@stand`
(it stands on the ground: a shadow under it; kinds pass it on; `@stand no`), `@fit .7` (smaller in its frame), `@canvas 1024,768` (a sheet of that
size, drawn as written, not fitted: the walk sheets).

**A part of a thing as a picture of its own** (beak, elbow, spoke) is not drawn again: it is shown on the thing, the rest pale:

    beak : eagle "Beak"
      @show head.beak
      @zoom 3                              the frame is 3 times the part's size (left out: the whole thing)

## Settings

Written `name value`, or the value alone: colours fill the kind's colours in their order, numbers and points the others.
**Colours flow down by name**: a part whose kind has a colour `skin` takes its owner's `skin` unless told another; so a
person's hand needs no colour. (Never for a shape's own `color`.) Numbers do not flow: `trousers navy girth*1.1`.

Values: a number or a sum without spaces (`len*.5`, `-w/2`, `(a+b)*2`, `sin(30)`, `rnd(i)` a repeatable random 0..1,
`rnd(i;5;9)`, `min max abs mod odd not floor sqrt`; several arguments are parted by `;`); a point `x,y`; a colour `red`,
`red-20` (darker), `red+30` (lighter), `mix(red;white;.3)`, `pick(i;red;blue;green)` (one of them, by number), `#a03020`, `none`; a word (a kind's name); `yes`/`no`; `"text"`.
A setting may be a kind's name, and a part `bill: beak` is then of whatever kind `beak` says; `none` draws nothing.

x goes right, y goes DOWN, in any unit: the picture is fitted to its frame at the end. Angles are in degrees clockwise.

## Shapes

| shape | settings in order (then colour) | |
| --- | --- | --- |
| `oval 20,12` / `oval 9` | half width, half height | |
| `box 40,20 round 4` | width, height; middle at the origin | |
| `blob p p p ...` | a smooth outline through its key points; `x,y!` is a corner; `both`: the right half given from top to bottom, the left its mirror | |
| `poly p p p ...` | straight edges; `both`, `round r` | |
| `limb p p ...` | a strand along points `x,y,width` (or `wide w`); `flat` ends | limbs, tails, ropes, handles, branches |
| `leaf 30,9` | length, width; from the origin to the right; `bend`, `fat` (where widest, .45), `blunt` | leaves, petals, feathers, ears, flames |
| `ring 20,14` `sector 20 90 -90` `crescent 20 .4` | outer, inner radius; radius, span, start, `inner`; radius, part lit | |
| `star 20 5 .4` `ngon 20 6` | radius, points, inner; radius, sides, `round` | |
| `line p p ... wide 2` `arc 20,10 180 180` | a line without outline; radii, span, start, wide | wires, veins, seams |
| `text "STOP" 12` | words, height; `bold serif script` | |
| `group` `fused` `view` `none` | parts together; parts run into ONE outline; the first shape a frame, the rest seen only inside it (a landscape, a view); nothing | |

`fused`: its shapes (and the shapes of its parts marked `melt`) get a single outline round them all: a body, neck and
head; a cloud of ovals; a tree crown. A shape marked `apart` stays out of it. Names are found through `group` and
`fused`: say `head.eye`, not `skin.head.eye`.

## Words any part takes

Place: `at x,y` / `at NAME` / `at part.point` (every shape and part has `top bottom left right middle`; a limb, leaf, blob
`tip`; a limb or line also `foot`), `by dx,dy` further, `turn deg` (of a point written `point p x,y turn 30` too), `size k` / `size kx,ky`,
`flip` `flipv`, `skew deg`, `level` (upright whatever it stands on), `from A to B` (laid from point to point: a leaf, or a kind with a setting
`len`; `stretch yes` in the kind keeps its width).

Again: `mirror` (this and its mirror image about x = 0), `x 5 step 8,0` (`spin deg` each), `around 12 by 20,0` (round its place, pointing outward,
20 out; `fan 90` over 90 degrees only, `first deg` the first's direction or the fan's middle, up is -90; `upright`). In a repeated part
`i` is 0, 1, 2 ..., `t` 0 to 1, `n` the count (unless the kind has a setting `n` of its own), `j` the `i` of the repeat round this one, `side` 1 / -1 in a mirror: `size 1-t*.4`.

`beyond`: it may run out of the frame and does not count when the picture is fitted (the sea under a ship, rails).

Order: `behind` (before everything in its thing), `under NAME`, `over NAME`. `if x`: only when x is not 0 / none.

Paint: `edge COLOUR|none`, `thick px`, `tone -20` (it and all in it darker: a far leg), `fade .5`, `shaded` (`shaded 20`: a darker side lower
right), `shine` (a highlight upper left).

Outline: `shaggy h,n` (fur, straw), `scallop h,n` (foliage, wool, cloud), `teeth h,n`, `cogs h,n`, `rough h,n` (rock), `wavy h,n`; h the height, n how many, `seed`.

Markings: `mark` before a part paints it INSIDE what it lies on, without outline: the shape it is written under, else the shape painted just before it, or `on part`:

    trunk: blob ... coat
      mark oval 30,14 coat+25 at 10,20       a pale belly
    mark stripes black 7 on trunk            a pattern (parts/base.txt: stripes bands spots checks bricks planks grain mesh tiles speckle)

In a mark `left right top bottom width height` are the reach of what it lies on.

## The look

A 256 box, clear ground. Flat fills in two or three tones; one dark outline of the fill's own colour, made by the engine (never drawn);
light from the upper left; no gradients. Animals side on, facing right; people facing us. The thing at a glance: its
telling parts big and clear, small detail left out. Front view or a slight 3/4 view for things. A place is a picture in a `scene` frame.

## How to write a definition

1. Say what it is made of, in words; those words are the parts' names.
2. Look for a kind that has them (parts/, or another picture: a picture may be a kind). Change it. Two pictures that differ in
   settings are one kind; the second time a group of lines is wanted, it is a kind.
3. Few key points. A round thing is an oval, not eight points. Halves by `both` or `mirror`, repeats by `x` / `around`. Never trace.
4. Place parts on named places (`at head.top`), so that a change of one carries the others.
5. A setting is there because pictures differ in it. No setting nobody sets, no kind used once by one picture for no reason.

    node code/tools/pic2d.mjs sheet OUT.png words... [--big]    look at pictures
    node code/tools/pic2d.mjs build words...                    write the SVG files and the index
    node code/tools/pic2d.mjs parts id                          the names of a picture's parts
    node code/tools/pic2d.mjs check                             everything draws; unused kinds; sizes
    node code/tools/pic2d.mjs concepts                          which dictionary concepts have no picture yet
