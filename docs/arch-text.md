# Buildings as text

A definition under `assets/architecture` (docs/arch.md says what its parts mean) can be written as text. `code/js/arch/text.js` reads the text
into exactly the object the JSON holds; `code/tools/archtext.mjs` writes the text from JSON and proves that it reads back the same:

    node code/tools/archtext.mjs sizes [words]        all of them there and back; the bytes before and after
    node code/tools/archtext.mjs show melk 80         the first 80 lines of one
    node code/tools/archtext.mjs write DIR [words]    the texts written under DIR

State 2026-12-25: 543 buildings; from its text every one builds the very same geometry (`node test/archtextcheck.mjs`, which
builds both; comparing the definitions alone had let rows of heights pass that had lost their spaces). The game still loads the JSON.

## A building

    building "Stift Melk"
    about its abbey on the rock ...                      prose to the end of the line
    params {detail 4}                                     any other field of the definition: name value

    let gate_window {width 1.5 sill 1 springing 3.6 head flat}

    part kaisertrakt floors : box width 193.8 length 12 height .3 at 63.9,5.7|10.3|14.7,26,0
      about the Kaisertrakt's floors, storey over storey
    part gate : enclosure plan {rect 30,9} faces {0|2 [$gate_window{at -10.4|-6.2|6.2|10.4}] 1|3 []} at [0,0,40,0]

`part NAME : KIND` and then `name value name value ...`, over as many deeper lines as wanted. Parts are built in the order written;
`aside NAME : KIND` is one that others name but that is not built by itself. `#` begins a line of comment.

## Values

| written | is |
|---|---|
| `12`, `.3`, `-4.5` | a number |
| `yes`, `no`, `null` | true, false, null |
| `slate`, `w/2+t`, `4*max(3,min(detail,8))` | a word, a sum over the params (no spaces in it) |
| `"Great Hall"` | any text |
| `1,2,3` ; `7,` | a list of plain values; of one |
| `0,0>8,0>8,5` | points: a list of lists |
| `[a b c]` | a list of anything |
| `{sill 1 head pointed}` | an object; `{0\|2 X}` the same value under two names |
| `head flat` | short for `head {profile flat}` (`foot` too) |
| `@nandi_verts` | a long list of raw numbers (a sculpture's corners and faces, the heights of a hill), kept in `NAME.data` beside `NAME.arch`: one line each, `nandi_verts [...]` |

Raw numbers are for sculpture and ground only. What can be said as a box, a prism, a loft, a sweep or a row of bars is said so.

## Several at once

| written | is |
|---|---|
| `-5\|5,0,3\|6,0` | every combination, the last changing fastest: four placements |
| `0..12/5` | five even steps from 0 to 12, where an alternative may stand |
| `[0,0,0,0 to 0,0,30,0 in 11]` | eleven, evenly from the first to the second |
| `[-3.7262,9.4,0 by -.45224,0,0 in 52]` | fifty-two, each one step further, to whole millimetres: balusters, posts, rails |
| `[[3 1 2 ...] shifted 8 in 1279]` | in a mesh's faces: one solid's faces, then those of the next, 8 corners on |
| `[standing 1.75,3.29 0,0>2,0>2,1>0,1]` | in a mesh's corners: an upright outline (x,z) at each of the heights |
| `[upright 9.4,10.05 [-3.7262,67.1 by -.45224,0 in 52]]` | lines straight up from one height to the other, at each place x,z |
| `{at -3\|0\|3 width 1.4 ...}` in a list | the same opening at three places |
| `$window`, `$window{at 3}` | a shared value (`let`), with a change |

    for n y in 1,5 2,8 3,11
      part floor $n : box width 9 length 4 height .3 at [0,$y,0,0]

The parts below a `for` are said once for each row; `$y+3.2` and `2-$y` are sums with a row's number. Loops may stand in loops.

## What gets a name

The writer gives a repeated value a `let` only where that makes the text shorter than writing it out in its places. An
opening is named by its shape, and where that is not enough by its size in centimetres (`flat_window_160x300`,
`round_door`); anything else by the field it fills, with the part it belongs to in front where only one part uses it
(`kaisergang_openings`). A number at the end is left only for what none of this tells apart. By hand, any name will do.
