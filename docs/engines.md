# The banner engines

> **THE FIGURES ARE POLYGONS, AND THE SDF THAT DREW THEM IS GONE (2026-09-24).** Animals, monsters and people
> are swept by shell.js and nothing else; `composite.js` is now their data path alone (the skeleton walk, the
> part textures, the herd) and `composite_wgsl.js` what the surface still shares with it (the part encoding,
> cloth, fur). Deleted with the SDF: the per-figure quad and its screen cells, the solid-cell test, the
> nearest-first part order, the stencil bound, the half-resolution pass and its blit, the marched 3D fillet
> pre-pass, the occlusion buffer the figures tested against, and every `PIPE` switch but `viewSpace`
> (`?cells=`, `?half=`, `?early=`, `?solid=`, `?flatdepth=`, `?stencilcull=`, `?near=`, `?occlude=`).
> **Everything below about them is kept as the record of what was tried and what it cost** -- the measurements
> are still true of the code that was there, and several of them are the reason the polygons look the way they
> do. The SDF itself is alive and unchanged in `instanced.js`, which draws the trees, plants, clouds and
> butterflies as banners.

> The world runs on **WebGPU**, and every shader here is **WGSL** through three's node materials. The shapes of
> the engines are unchanged -- what follows describes them as they are -- but the crossing had traps of its own,
> and those are in [webgpu.md](webgpu.md).

## Why banners

A capsule tessellated the classic way costs ~600 triangles, twice (fill +
outline hull). A banner costs 2 triangles and draws a *mathematically
perfect* silhouette at any zoom: the fragment shader evaluates a 2D signed
distance function and discards outside pixels. Flat fill (plus an optional
1px outline, Shift+O) replaces lighting, matching the 2D game's look. That's a ~300x geometry
reduction per part, and the instanced variant collapses draw calls too.

## From part to silhouette

Every primitive reduces to a canonical **segment** `(A, B, r1, r2)` in part
space (`segmentFor` in `banner.js`):

- capsule → its axis endpoints, equal radii
- sphere → degenerate segment (a point) — a circle; non-uniformly scaled
  spheres approximate as a capsule along the longest semi-axis
- cone → base-to-apex segment, `r2` near zero → the uneven-capsule SDF draws
  a triangular-ish sail (iq's `sdUnevenCapsule`)
- tri → three explicit corner points (`sdTriangle`), for genuinely flat
  membranes: bat wings, fish fins, flower petals, butterfly wings

## Perspective-correct flattening

The quad lives in the camera-parallel plane through the segment's midpoint
depth `zc`. Each endpoint is projected onto that plane by scaling its view
xy *and its radius* by `zc / z`. Without this, depth-slanted limbs shift by
different amounts and gaps open at joints that genuinely overlap in 3D; with
it, a slanted capsule correctly becomes an uneven pill (near cap fatter).
The fragment shader then works entirely in that 2D plane.

## Per-pixel depth: the exact surface

The 2D silhouette only decides which pixels a part covers. For each covered
pixel the fragment shader intersects the pixel's view ray with the actual
3D primitive -- a round cone from A (radius r1) to B (radius r2), a capsule
when the radii match, a sphere when A = B (`hitCone`, iq's rounded-cone
intersection: one closed-form hit, no marching) -- and writes that depth to
`gl_FragDepth`. Costs early-z, buys exact intersection curves where parts
interpenetrate: eyes sit *on* heads, a leg meets the belly along the true
curve, and the solid textures get the true surface point, so a stripe
crossing from rump to chest lands on the same 3D point in both parts and
never jumps. Where the flattened silhouette overhangs the solid by a
sliver the ray misses; that pixel is the primitive's limb and takes the
depth of the ray's closest approach to the axis (`approachT`), the same
depth as the hit pixels beside it, so a nearer part never loses its own
rim to a farther one (the cause of a brief "double layer" look). Fillet
pixels of the composite's smooth union use the same limb depth. Triangle
membranes stay at plane depth (they are flat skins). `?depth=flat`
disables all of it.

## Shading without lights

Banners are no longer flat: every pixel is shaded by the same
term the buildings use, on the world-space normal, so a back reads lighter
than a belly and animals, people and trees sit in the same light as the
town. Since 2026-10-02 that term is LAMBERT under one static sun
(`light.js`, `config.json` `light`: `dir`, `ambient`, `sky`):
`k = ambient * (1 - sky + sky * (.5 + .5 n_y)) + (1 - ambient) * max(0, n . dir)`
-- written once (`lightWGSL`) and spliced into `shadeOf` (banners, instanced
flora, shells), the buildings' and furniture's `SHADE_K`, the leaves, the
arrows (`litMaterial`) and the ground's key light's direction. The mesh
FACES are HALF-LAMBERT under the same sun (`heads.js faceMaterial`: `(n . dir
+ 1) / 2` through a 256-texel ramp of `people.faceShade` -- dark/gamma or a
curve), shaded in the shader with the world normal, so a head turning
toward the sun lights up. (Before: `k = .82 + .2n_y + .1n_x + .06n_z`, a
light so flat a shadowed side kept 70% -- and the faces and arrows baked
theirs in their own frame, so it turned with them.) The
normal costs nothing extra: for a capsule it is the direction from the
nearest point of the axis to the exact surface point the ray hit, for a
membrane the plane of its three corners, and in the marched 3D pre-pass
the gradient of the smooth-union field. Because normals are per
primitive, the shading shows where two blended parts meet (a shoulder
lobe against the chest); the `?near=` pre-pass smooths exactly those
fillets. The outline band is never shaded.

## Outline and patterns

Banners are flat fills with no outline by default -- the cheapest thing a
fragment can be. **Shift+O** turns on a 1px outline: the fragment shader
compares the silhouette distance with its screen-space derivative
(`fwidth`), so the band is one pixel wide at any distance, still capped at
half the smallest radius so a thin tail keeps its fill. It costs one
comparison per pixel and no extra pass; off, not even that (the shared
`OUTLINE` uniform is the switch, `setRigOutline` shows or hides the polygon
engine's inverted-hull copies). In the composite engine the outline runs
round the whole animal's silhouette; parts flagged `edge` (a rider, a
classic species) also get their own band inside it.

Patterns are SOLID textures: functions of a 3D point in metres, never of
the screen plane, so a tiger's stripes keep their spacing from any angle
and wrap round the chest seen head-on instead of squashing. Each shaded
pixel's surface point is the exact ray hit above, taken back to world
space through the camera's matrix (`uInvView`, refreshed in
`onBeforeRender`). Limbs, tails and every
classic part evaluate the pattern in their own frame (x along the segment
from A, `partLocal`), so leg rings swing with the leg; the mammal rig's
torso pieces are flagged `frame: "body"` and use the animal's frame,
rebuilt from the root part's world segment, so rump, chest, neck and head
wear one continuous coat with no seams. `patternAt` (in `banner_wgsl.js`, shared
by all three banner engines): `1` leaf mottle, `2` bark streaks running
along the axis and wavering round it, `3` wavy tiger stripes, `4` straight
zebra bands (~18cm), `5` giraffe patches (3D voronoi cell borders), `6`
butterfly wing spots, `7` turtle scutes, `8` beaver-tail diamonds.

## The instanced engine

`instanced.js` erases the scene graph: `compileDef` (in `skeleton.js`,
shared with the composite engine) flattens a species'
skeleton once (parents before children), and `herd.update(t)` walks each
animal's transform chain in plain JS — the same T·R·S chain the THREE groups
would perform, including the per-part `anim` swing — writing final
world-space segment endpoints into two big Float32Arrays (`aA`, `aB`, plus
`aC` for triangles). One buffer upload per frame, one draw call for the whole
herd; radii, colors and pattern ids are written once at `add()` time. Each
animal carries its own gait clock (`animT`) so individuals can stop, trot at
their own speed, or be driven externally (riders, mounted horse, remote
avatars), plus an optional wing clock (`wingT`) for parts flagged
`anim.wing` -- a flying mount beats its wings without trotting. Draw order inside the call is arbitrary: banners are opaque
cutouts, so the z-buffer sorts every pixel.

## The composite engine

`composite.js` draws ONE quad per animal. Per frame the shared skeleton
walk (`skeleton.js`) writes every part's world-space endpoints into a
float texture -- three texels per part: (A, r1), (B, r2), (C, k) -- next
to two static texels, (colour, pattern + frame/edge/seam flags) and
(second colour, cloth code); each instance carries
where its parts start and how many there are. The vertex shader loops over
them once to fit the quad to their projected bounding box in the plane of
the nearest part (perspective-correct, as above), the fragment shader
loops again: every part's 2D silhouette distance is evaluated and joined
into one distance by a smooth minimum with that part's `k` (0 = hard
union), so a rump and chest, neck, head and muzzle read as one metaball
torso and legs and tail fillet into it. The optional outline (Shift+O) is
drawn once around that union's silhouette; parts flagged `edge` (a fused
rider, any classic species) also draw their own band inside it, so a
person in the saddle keeps their outline. There is no raymarching: ~25
pill distances per pixel, no loop over steps.

Which part a covered pixel shows is decided by depth, exactly what the
z-buffer did between separate banners: each covering part's plane depth
plus its round bulge, nearest wins and writes `gl_FragDepth` -- eyes sit on
heads, a far leg stays behind the belly. Fillet pixels that no part covers
take the nearest part's colour at its plane. Still one buffer upload and
one draw call per herd; the textures grow if a herd outruns its hint. Two details of the single plane: a part's blend
radius `k` is world metres, so it is scaled by the plane depth over the
part's own depth before the smooth minimum (otherwise the head seen from
the saddle, far behind the plane through the body under the camera, would
melt with a radius many times its own); and a segment with one end behind
the camera is clipped at the near plane rather than dropped, so the
mount's body still shows its front half under the rider.

The quad's plane never comes nearer than the camera's near plane (read
from the projection matrix): a part closer than that -- the withers under
a rider's eye -- would otherwise put the whole animal's quad in front of
the near plane, and the GPU would clip every part of it at once. The
fragment shader then clips only the surfaces that really are nearer, the
way a mesh would be cut.

### The pipeline and its switches

Every stage of the composite engine is general -- animals, people and
fused riders go through the same path -- and each is switched by one
condition in `PIPE` (composite.js), so any of them can be turned off to
compare or debug; `setPipe({...})` changes them live (the shaders recompile,
the grids rebuild) and `?viewspace=0|1 ?cells=N ?cellmin= ?pipedebug=1` set
them from the URL (index.html also exposes `__dbg.setPipe`; wardrobe.html
toggles them with C, V, X):

1. **pose** -- the CPU skeleton walk writes world-space endpoints into a
   mirror array (always).
2. **viewSpace** -- just before a herd draws (`onBeforeRender`), the CPU
   takes the endpoints into camera space once, so the vertex and fragment
   shaders never multiply a matrix per part per pixel (off: they are copied
   as they are and the shaders transform them). Only the winning part's
   endpoints go back to the world, once per pixel, for patterns and shading.
3. **cells** (`PIPE.cells = N`, default 4, 1 = off) -- the animal's quad is
   drawn as N x N cells laid over its ON-SCREEN part (the frustum's
   cross-section at the plane's depth). Each cell's vertices test every
   part against the cell -- box overlap, then the capsule's own 2D distance
   from the cell -- padded by the animal's largest blend radius at that
   part's depth (beyond it a part cannot change the smooth union, the
   colour, the depth or a seam), and hand the survivors to the pixels as a
   128-bit mask; a pixel skips every other part. Empty cells are dropped;
   animals smaller on screen than `PIPE.cellMin` stay one cell. This is
   what keeps close-ups cheap: a rider looking at the mount's neck evaluates
   a few parts per pixel instead of all of them.
3b. **occlude** (`OCC.on`, off by default until it is measured on a GPU; `?occlude=1`) -- the world's
   occluders (the buildings and the ground, opted in by `OCC_LAYER`; never a transparent pane, which would
   hide what is seen through it) draw their DEPTH ALONE into a buffer a quarter of the canvas, in the same
   frame and from the same camera as the figures, so there is nothing to reproject. A figure whose whole
   bounding sphere lies behind all 4 x 4 samples over its own screen box culls every one of its cells in the
   vertex shader. This is the one thing `gl_FragDepth` costs us: writing depth turns off early-z, so a
   villager behind a house is otherwise shaded in full and only then thrown away by the depth test. It is
   conservative by construction -- the sphere's NEAREST point must be behind the occluder (so the ground
   running up to a figure's feet never hides it), a sample that saw nothing reads the far plane and refuses,
   a figure crossing the screen's edge is left alone, and figures taller than `OCC.big` of the screen are not
   tested at all. `__dbg.bench(n, ["life"])` in the game measures what it saves from where you stand.
4. **near** (`NEAR.dist`, off by default) -- the raymarched fillet pre-pass.
5. **main pass** -- silhouettes, exact hits, cuts, cloth, seams, outline.

`PIPE.debug` tints each pixel by the share of parts it evaluated (green few,
red all). Verified headless: renders with each switch on and off differ
only by float noise at pattern edges (clusters of a few pixels).

### People: cut shells, cloth and seams

People (`people.js`) are composite figures too, and they add three things
to the engine, all of them per part and all still closed-form:

- **Cuts.** A non-triangle part may carry a slab along its own axis --
  `C.xyz = (lo, hi, mode)`, metres from A along A->B. Only an exact ray hit
  that survives the cut covers a pixel; the ray's exit from the round cone
  (the same `hitCone` run backwards from beyond the solid) gives the far
  wall. Mode 1 is an open shell: where the near side is cut away the far
  wall's inside shows, darkened (a hood's lining, a hair cap that leaves the
  face free). Mode 2 is a solid: the cone intersected with the slab, with flat
  caps that shade by the axis (a belt, a hat's brim disc, a skirt's
  waistband and hem). This is the clothing lab's "shell cut by a plane" --
  here the plane is always square to the part's axis, which is why a hair
  cap is a sphere whose (1 cm long) axis points up-and-back at the hairline.
- **Cloth.** Patterns 9-15 (horizontal and vertical stripes, checks, twill
  weave, leather mottle, mail rings, a plait's chevrons) mix the part's two
  colours in a wrapped frame -- the ANGLE round the axis times ONE radius for
  the whole part, chosen so a whole number of the pattern's periods fits the
  turn (2026-09-15), and height, in the
  person's frame for torso pieces so a shirt's stripes run on across the
  lobes. The cloth code adds uneven dye, wear toward a hem (by the fraction
  along the axis up to the cut), pleat folds darkening the valleys, a trim
  above the hem or cuff (plain band, embroidered, scalloped; not on caps),
  and a bodice's front lacing in the chest lobe's own frame.
- **Relief** (2026-09-15, `gRelief`). What a surface shows in the LIGHT without
  showing it in the silhouette. Every producer adds the surface (tangential)
  gradient of its own height field in metres, and the shading tilts the normal
  by it just before `shadeOf`; one shared gain carries it, because the world's
  light was deliberately flat when it was set (`shadeOf`'s gradient was .23 -- Lambert's is up to 1 - ambient, ~.4, so the relief now reads about twice as strong -- and only ~.08 along
  the horizontal tangents a skirt's folds run across, so an honest slope would
  move the shade by about 1%). It costs no geometry and no part, and the same
  field that tilts the normal shades the colour, so the two cannot drift apart.
  Three wear it: a skirt's PLEATS (the valleys that were only darkened before
  now catch the light, and fade out once a fold falls under a few pixels, as
  fur and scales do), an EYEBALL (a parabolic cap inside the mark's outline, so
  the white and the iris shade as a ball, with the upper lid's shadow over the
  top of it) and a BROW RIDGE (`dot.relief: 1` on the eyebrow mark, with
  `dot.reach` saying how far past the mark the cells must list it) -- which is
  the forehead a head that is one sphere has no shape for. The nose is the
  other half of that face and is a real part again (`people.nose`, on by
  default): a ridge in the light and a nose in the silhouette.
- **The head** (2026-09-15). A person's head is an OVOID, not a ball: a round
  cone standing on its own axis. The CRANIUM is the sphere it always was -- the
  cone's top cap centre sits at the part's own origin, so the hair, the hats and
  the eyes keep exactly the places they had -- and below it the head runs on for
  `hL` (.40 `hr`) and narrows to `hJaw` (.74 `hr`): a jaw and a chin. That, not a
  symmetric stretch, is what makes a head read as a head: a stretch hides under
  the hair, the jaw is the part a face shows. (Round about its axis: it cannot
  also be narrower across than deep.) Everything anchored on that surface -- every
  face mark, the nose -- is placed by `onHead`, which bisects for where the ray
  from the head's origin leaves the ovoid (inside a round cone is "within the
  tapered radius of some point of its axis"), at build time, once. It keeps each
  feature's ANGLE, so the face's layout is the one the sphere gave. Without it a
  mark placed at `hr` would sit a centimetre inside the skin at the chin, and the
  composite -- which paints a mark only within a hair of its own plane -- would
  silently drop it (the mouth goes first). A beast wears its own animal head, a
  sphere as before.
- **Panels** (2026-09-15). A part may carry a PANEL painted on it -- a sector
  about the figure's forward, from one fraction down its axis to another, in
  another colour, with no shape of its own (`panel: { color, half, from, to }`,
  the third static texel). The APRON is one: it was two triangle membranes hung
  2cm in front of the skirt with a `1/cos` correction for the cone's slope, and
  a width and a height is all it ever was. Painted, it rides the skirt's swing
  exactly, no knee can poke through it, and it takes every shading term the
  cloth has -- dye, wear, the pleats' valleys and their relief -- so it lies ON
  the folds instead of floating over them. Its own edge is darkened: that is
  what a silhouette used to do for it. Two parts fewer on every woman in an
  apron, and the same mechanism would serve a tabard or a surcoat's front panel.
- **Hair caps are SOLID cuts**, not open shells. A shell shows the far wall's
  inside at its cut, darkened, which at a hairline reads as a gap between the
  hair and the skin -- hollow hair. Solid, the cut is a filled face and the hair
  meets the skin along an edge, the way the chiton demo's cap does. (A hood
  stays a shell: you are meant to see its lining.)
- **Seams.** The main loop keeps the second-nearest covering surface too;
  where a part flagged `seam` shows within one pixel of its own silhouette
  or of its cut, and the surface behind it there has another colour, the
  pixel is darkened -- the lab's id-edge post pass without a second pass.
  Membranes (triangles) take their depth from their own plane along the
  ray, so a slanted apron sits exactly in front of the skirt it hangs over.
- **Bones.** A part flagged `bone` is posed like any other (what hangs on
  it, `ends()` for what rides on it, the root's axis for the figure's
  forward) but never drawn: it compiles with a blend radius of -1, and the
  vertex shader's cell mask, the pixel loop and the near pass all skip it.
  A person's pelvis is one (the hips carry its girth).
- **Two texel reads, adaptive cells, early exit** (composite.js stages 3
  and 7). A part's first radius, its blend radius and whether its third
  texel carries anything are packed into A.w (`unpackAw`), so a plain
  capsule is read with two texel fetches, not three. The cell grid goes up
  to `PIPE.cells` (8) each way for figures at least `PIPE.cellBig` of the
  screen tall (from a per-figure bounding sphere, `aBound`, before any
  work), half that otherwise. Stage 7 (`PIPE.early`, off by default: no
  gain measured in the software renderer) sorts each figure's parts
  nearest-first per camera -- the root stays in slot 0, the body frame
  (coat patterns, forward, a flat part's squash) is read from it -- and a
  pixel stops once deep inside the surface it has won; its union keeps the
  eight nearest parts and blends them in the figure's own list order
  (`tOrd`), identical to the running union.
- **Fur, rosettes, twist** (2026-09-14). Mammals' coat parts carry a fur
  flag (stat flags + 256, set by `mammal()` -- off for dinosaurs, elephant,
  hippo, rhino, dragon, hydra): the composite lays short strands along the
  body and down the limbs over any colour or pattern (`furAt`, two
  stretched value noises, fading out beyond a couple of pixels per
  strand). Pattern 18 `rosettes` (leopard: broken rings on a regular
  staggered grid, jittered, laid out on the coat's own surface -- unwrapped
  round the body's or limb's axis, since a 3D grid sliced by the curved skin
  showed rings cut short -- fading out on a part's rounded ends) and 19 `twist` (spiral ridges round a part's
  axis: the blackbuck's horns, the ram's tube-built curls).
- **Solid cells and the CPU's share** (2026-09-14). A screen cell lying
  wholly inside one solid part's outline (all four corners a few pixels
  deep) whose far bound is nearer than the near bound of every part whose
  own outline reaches the cell lists that part alone (plus face marks):
  big shapes filling the screen test one part per pixel -- an elephant
  seen from its back went 1333 -> 800 ms per frame in the software
  renderer, pixel-identical (`PIPE.solidCells`, config `solidCells`,
  `?solid=0`). On the CPU, figures outside the camera's view are neither
  posed, synced nor drawn (`LOD.camera`; off while a mirror or the
  paintings look elsewhere), and a part that never moves in its parent
  keeps its local transform cached (skeleton.js).
- **Reptile scales** (pattern `scales`, 17 -- after the cloth ids, so the
  cloth routing skips it): pebbly scales in a 3D voronoi, each a dome
  lighter in its middle with a dark seam and its own tone, sized by the
  limb's girth (7% of its radius, 3 mm to 5 cm -- the floor was 1.2 cm until 2026-11-05, which left a snake's
  scales a third of its girth), patches of bigger feature scales under a slow mottle; the
  composite sets `gPatPx` (the pixel's size at the surface) before
  `patternAt`, and the scales fade to the mottle once they fall under ~2
  pixels (vertex shaders share the code but have no derivatives). The
  composite reads the cells from a baked, tiling 64^3 volume (`scaleVolume`:
  seam distance, tone, centre distance per texel; one mipmapped lookup
  instead of a 27-cell search; the other engines keep the search). The
  dinosaurs wear it; the ankylosaurus keeps `scutes`.
- **Flat parts.** `flat: f` squashes a capsule along the figure's forward
  (the root segment, square to the part's axis) to f of its width (`palm`:
  across the forward and its own axis instead -- a hand, palm in; the shell
  cuts its fingers, shell.js `FINGERS`): the
  outline narrows with the view's angle to that axis, the exact hit is the
  round cone's in the unsquashed space, the normal is carried back through
  the squash (the near pass marches it round). Marked by a negative first
  radius, f in the spare clip slot (so a flat part cannot also be cut; the
  slot's other two carry a PAINTED BAND -- a person's belt, with a buckle
  at the front -- instead of a shape of its own). A
  person's torso is one flat pill from the hips to the shoulders (and a
  surcoat a thicker copy of it) -- it replaced four lobes, measured ~5-7%
  cheaper per figure; the waist, the bust and the trousers' colour above
  the crotch went with them.
- **Face marks.** A part flagged `dot` is no SDF at all: its two posed
  endpoints are the corners of a mark on its parent sphere (eyes, a mouth).
  After posing, the herd turns its rows into the mark's frame on the
  parent's surface (centre, half-width, half-height); the cells list it
  like a part, and once a pixel knows its winning surface point, the
  fragment shader paints the mark there if that point lies within a hair
  of the mark's touching plane and inside its outline -- so the mark is
  only ever on the head's own surface, never on hair, a brim or a nose in
  front, and needs no depth tricks (it is exact in the half-resolution pass
  too). `dot: { iris, pupil, round }`: an eye -- a lens with pointed corners
  (people) or round (animals, `mammals.js eyeMark`: iris inside a dark
  rim), a pupil round, a bar (grazers) or a slit (small cats, reptiles), a
  glint; `dot: {}` a plain mark (the lips). A classic species' eye sits on
  whatever stands proud of the head where it looks out (an owl's face
  disc, a parrot's cheek patch: `species.js snapEyes`), and an animal's
  round eye takes a surface a little farther off its plane than a
  person's, whose marks keep tight to the skin (hair stands 5-8mm out).
- **Facial expressions** (2026-09-14, `faces.js`). What a face shows is
  its own module in two levels: FEATURES -- what one kind of mark can do
  (an eye open, wide or closed; a brow level, raised, angry or sad; a mouth
  at rest, smiling, frowning, open round or showing teeth), each a small
  recipe (w, h scale, lift, tilt, a style code) -- and EMOTIONS, a feature
  per kind of mark: neutral, happy, sad, angry, surprised, grin, asleep.
  A figure shows `an.expr` (`expression(name)`; its def's resting face:
  a sleeper's closed eyes). The marks carry `role` (eye, brow, mouth) and
  `side`; `markRows` applies the recipe to the mark's frame (tilt in the
  face's plane, the outer end up, mirrored per side; lift up the face; the
  half-height always pointing up it) and writes the style code into the
  mark's B.w, which the mark shader draws: a smile's or frown's curve, the
  teeth, the round open mouth, the closed lid's lash line.
  `createFaces().speak(an, seconds, mood)` (index.html's speech) pulls one
  to three random faces across an utterance, leaned by the voice's mood,
  then returns to the resting face. Crying (sad brows, a frown, a tear per
  eye running down the cheek, fading, then the next: the eye's code carries
  the tear's phase, its reach grows so the cells cover the cheek), laughing
  (eyes squeezed shut in arcs, a wide toothy mouth), coughing and sneezing go
  with speech.js's NON-VERBAL SOUNDS (`sp.vocal(kind)`, VOCALS laugh, cry,
  cough, sneeze -- frames built straight for render(), so in the speaker's
  own voice; each built from what makes it recognisable: a laugh's regular
  ~5/s breath pulses, twice the speaking pitch, decaying and slowing, the
  noisy inhaled voice after; a cry's shaking stuffed-nose wail with a voice
  break into creak, the "hu-hu" stutter, gasps cut off by a glottal catch,
  sniffs; a cough's shut glottis, broadband blast with chest rumble and rough
  voiced tail; a sneeze's rising jerky inhales, held breath, crack, "tsch"
  hiss and falling "oo". render() gained per-frame pop (a blast, rolled off
  above ~2.6 kHz), rumble (chest noise), creak (fry) and jit (roughness), and
  normAll (the level set by the whole sound, so a blast may be loudest)): now and then a talker laughs, cries, coughs or sneezes instead
  of speaking, and `faces.show(an, VOCAL_FACES[kind], seconds)` holds the
  face exactly as long as the sound; a sleeper only coughs or sneezes, its
  eyes shut again after. A wink shuts only one eye (a feature's `side`),
  for .4s while talking, the smile staying. `wardrobe.html?row=6` shows each emotion.

### Fewer parts for the same shape (2026-09-15)

Every part costs per pixel in the cells it touches, so a curve built out of
short pills is the expensive way to draw one. Two went:

- **Arcs are tubes.** `arcChain` (tails, an elephant's trunk, a hydra's necks)
  emitted five or six aimed pills; it now emits one quadratic Bezier per 1.2
  radians of turn, its control where the arc's end tangents cross
  (`R / cos(dA/2)`), which holds a circular arc to well under a millimetre at
  this size. Most tails are one tube and a tuft -- three to five parts fewer
  each. The links never bent against each other (only the first carried the
  sway), so the motion is unchanged, and each segment keeps the pills' own
  frame -- aimed with +y along its chord, far end at `[0, len, 0]` -- so
  anything parented to a link still hangs where it did. A tail whose links
  CARRY other parts by id declares `links: true` and keeps its n: a dragon's
  spades, a stegosaur's plates and thagomizer, an ankylosaur's club.
- **A blackbuck's horns are pattern, not geometry.** Nine short pills a side
  wobbled along a corkscrew; a helix is not planar, so no tube could hold it
  either -- but the wobble was two centimetres, which is what a pattern is for.
  One tapering horn a side now wears `twist` (the ridges the ram's curls
  already had): 18 parts a pair became 2. `twist` also became two-sided
  (x.62 .. x1.30 instead of x.55 .. x1.0), because a ridge catches the light as
  well as its groove loses it -- on a near-black horn the darkening alone was
  invisible.

### The 3D LOD: marched fillets near the camera

Every pixel whose ray exactly hits a primitive is already a true 3D
result, so the only place the composite still differs from a real
raymarched metaball is the smooth-union FILLET, where the surface is the
blend of two parts and no primitive is hit. For animals nearer than
`?near=` metres (off by default: it costs more than it shows; `?near=10`
turns it on) a pre-pass (`renderNearPass`, before
the main render) marches exactly those pixels: it re-evaluates the 2D
silhouette, discards pixels with an exact hit or far outside the union,
culls to the few parts the ray passes within blending reach of, and
sphere-traces the smooth union of their exact rounded-cone distance
fields (iq's `sdRoundCone`), writing colour with pattern, coverage,
view depth and the field's normal to a shared two-target buffer. The main pass takes colour and
depth from it for its fillet pixels and lets the marched coverage decide
the silhouette there, so near animals have the real 3D fillet surface,
depth and outline while everything else keeps the exact per-primitive
result at full resolution. Only a few percent of pixels march, so the
buffer runs at full size (`?scale3d=`, a fraction of the canvas, exists
for experiments; below 1 the fillets go soft). Visually the difference
from the plain composite is small by design: it is the same surface
almost everywhere.

## Building materials

### Grass: blades in the tile, bending with the wind (2026-09-15)

The ground's grass was blade-scale FLECKS -- two binary masks per 14cm cell.
It is blades now, and they move, with no geometry, no pass and no CPU per
frame. Three tiles hold the same blades leaning three ways (bent left,
upright, bent right, `grassL` / `grass` / `grassR`, one pattern baked three
times through `gTilePhase`), and every ground pixel blends the TWO that
bracket the wind where it stands -- two slow waves crossing the meadow, so
gusts travel instead of the whole field pulsing. That is one extra mipmapped
sample per ground pixel; the mip chain is what keeps blades from shimmering
at distance, which is the whole reason the tiles are baked.

A blade is three to a 6cm cell, tapering from 8mm at the root, leaning far
enough to read as a stroke, its tip pushed along the wind by the tile's
phase. A texel tests the 3 x 3 cells around it (cells stay big enough that no
blade reaches further) and the NEAREST blade wins it: R is its coverage, G and
B its place along the blade and its own tone, both PREMULTIPLIED by the
coverage so the mip chain averages them the way it averages the coverage --
the ground divides them back out. The tile is 1m to 512 texels, .2cm each,
because a blade has to be a few texels wide; it therefore repeats every metre,
which the broad tone patches and the per-blade tone hide.

One thing it cannot do: a real blade is 4mm wide, which from standing eye
height is about ONE PIXEL at the nearest ground you can see (~4m at the bottom
of the screen) -- so these are painted wider than life, or they would be
invisible. `?grass=flecks` brings the old flecks back to compare.

**The fringe** (`grass.js`) is the other thing a texture cannot do: STAND UP.
One pass after the world, no copy of the frame. Each pixel looks a few pixels
DOWN; where it finds visible ground, a stalk rooted in that ground may reach
up this far, and the pixel is painted as a blade. That is right far more often
than it sounds, because on a ground plane seen from above, DOWN THE SCREEN IS
NEARER: grass found below a cart is grass in FRONT of the cart, and a stalk
over its wheels is what really happens -- likewise over boots, a barrel's foot,
and along the skyline. The one case that inverts, a far lawn seen below a near
ridge, is settled by perspective, which we want anyway: a stalk's height in
PIXELS is its height in metres over the distance of the ground it grows from,
so far grass shrinks to nothing. Every step down is nearer ground and so taller
stalks, which is why a step that grows nothing never ends the search -- only a
stalk that covers the pixel does.

Its own pass writes the only depth it reads: the ground alone (`GRASS_LAYER`),
depth-tested against the world's occluders (`OCC_LAYER`, the same set the
occlusion cull uses), into a half-size buffer -- R marks visible grass, GB its
distance from the eye, and A is ONE BIT saying whether the pixel's own surface
may be painted over at all. A stalk reaches a hand's breadth off the ground, so
it may cover a cart's wheel or a wall's footing but must never climb them. The
bit is cleared to 1 (paintable) and only the occluders write 0, where they
stand higher than `FRINGE.height` -- which needs no terrain lookup, because a
building, a cart, a barrel is placed with its base on the ground, so the mesh's
own LOCAL Y already is its height above it. Clearing to paintable is what keeps
the figures: they cannot go through an override material, so they write no bit,
and the grass still closes over their boots. The SDF figures are not in that set: their materials
write their own `gl_FragDepth` and an override material would hand back their
whole quad's depth instead, so a figure standing in grass does not stop the
ground behind it growing a fringe. Those stalks are farther, hence shorter, and
grass over someone's feet is what should happen anyway. The wind is the tile's
wind -- `grassWind`, one definition both halves read -- so a stalk agrees
with the lawn it rises out of. `?fringe=0` turns it off, `FRINGE` holds the
knobs (height in metres, roots per metre, the share that grow one).

### Pattern tiles (textures.js)

The flat repeating patterns of the building materials -- ashlar, brick,
marble joints, roof tiles, checker floors, parquet, gothic bands, grooves,
stars, ornament, scrollwork -- and the ground's grass are
*calculated* at startup, not drawn by hand: `bakeTiles(renderer)` renders
(each tile when a material first asks for it: 2026-12-02) the same WGSL the materials evaluate per pixel (`textures_wgsl.js`,
one source of truth) over exactly one period of each pattern, 3 x 3 samples
per texel, into a texture with mipmaps and the GPU's full anisotropy. Per
pixel a material then reads the filtered tile at its world coordinates
(along the face and up on walls, x/z on floors) instead of evaluating
hard-edged steps, so thin joints fade instead of flickering at distance
and a checker floor seen along a nave no longer turns to moire. A tile
stores what the pattern does, not colours (R brightness factor / 1.5, G
accent share, B dark-figure share), so one tile serves every colour and
averaging down the mip chain averages the coloured result exactly. To
repeat exactly, the scrollwork's frequencies sit on one common base, the
gothic joints are 8 to a 6.5m course and parquet tones repeat every 16 x 4
boards. Crops (cut-outs), fruit dots (3D), wood grain (moving doors),
marble veining (smooth), the snow cover and the orientation shading stay
per pixel. `?textures=0` evaluates everything per pixel again, to compare.
`textures.html` shows the tiles; `code/build/textures.py` saves them as PNG
files into `texture/` for inspection -- the game never loads those files.

**Parallax** (2026-09-14). Each tile's alpha holds the pattern's relief
(`patternHeight`, the same joints: bevelled stones proud of recessed
mortar, roof courses thick at their lower edge, sunk grooves and tracery,
raised pilasters, lattice and bosses), and `TILES[..].depth` how deep it
is in metres (gothic 6cm, ashlar and roof tiles 3cm, brick 1.8cm, marble,
checker and parquet a few mm; stars and scrollwork flat). `archMaterial`
walks the view ray -- in the object's own frame, along the pattern's axes --
down into it in 8 layers with a linear refine between the last two, reads
the colour where it meets the relief (every read at the unshifted
gradients, so the mip level never jumps) and shades the deep parts a little darker. The relief is LIT: its slope (two
more reads) tilts the normal along the face's axes and the world's own
orientation shading takes it (1.8x, or the flat-lit world would hardly
show it) -- a stone's top edge catches the light, its underside goes
dark, head-on too -- and it SHADOWS itself: from the hit,
`parallaxShadowSteps` (4) reads climb toward the light that shading
implies (high, from +x and +z); relief above that ray darkens the spot,
so stones throw short shadows onto the mortar below them (faces turned
from that light skip it). The heights carry detail the colours do not:
pitted ashlar, unevenly worn arrises, chipped bricks, grainy mortar, rough
roof tiles -- value noise on a lattice that wraps with the tile
(`tileNoise`), so every tile still repeats seamlessly. Wood (doors, shutters,
planks) goes through the same walk with its relief worked out per pixel
(`reliefAt`: raised grain, 4mm, across and along the board on upright and
level faces alike), and so do the trees' trunks and boughs in the instanced
engine: `barkHeight` over the cylinder (along the axis, round it by arc
length, a whole number of ridges round so the unwrap has no seam) --
furrowed bark, ridges running up the trunk parted into plates (most
trees), or ringed, lenticel grooves across it (birch, cherry: `bark:
"barkH"` in flora.js TREES) -- a fifth of the radius deep (2.5cm at most,
twigs smooth), lit and self-shadowed like the walls. It works on a wall's faces and a floor's top only and fades
out toward 15m, where the joints are under a pixel anyway. Settings in
`config.json` (`textures.parallax`, `parallaxSteps`, `parallaxFar`),
`?parallax=0|1` to compare. Cost at a worst-case glancing view (a wall
filling half the screen, measured in the headless software renderer):
about +9% of the frame's GPU time.

Buildings and carts take part in the same outline switch: every part gets
a backface-only hull copy whose per-vertex inflation direction is baked
from a slightly larger re-generated primitive (exact at box corners), and
the vertex shader pushes it out by one pixel's worth of metres at its
depth, so the rim is one pixel wide near or far. With outlines off the
hull meshes are hidden and cost nothing.

Buildings use conventional geometry (they're mostly boxes and extrusions —
polygons are the right tool there) with one shared `ShaderMaterial` family:
deterministic orientation shading (`k = .82 + .2n_y + .1n_x + .06n_z`
substitutes for lighting, on the world normal), procedural patterns (ashlar, brick,
marble, roof tiles, grooves, star fields, scrollwork, gothic wall
articulation, checkerboard floors, ornament lattice, wood grain) in the
OBJECT's own frame -- geometry position and normal, an instance's scale
folded in -- so a barge, a cart or a swinging door carries its texture and
every orientation gets the same pattern (buildings are placed by translation
only, so for them object frame = world frame), a shared `SNOW`
uniform that whitens upward faces, and per-part millimeter inflation so no
two components ever share an exact plane (z-fighting). Stained glass is a
single translucent shader drawing a diamond lattice in the same object frame.

## Tubes and the half-resolution pass (composite engine)

A third primitive beside the rounded cone and the triangle: the **tube** (`shape: "tube"`,
`size: { a, c, b, r1, r2, bulge }`) -- a quadratic Bezier centreline a -> (control c) -> b whose
radius runs r1 -> r2 plus `bulge * 4t(1-t)`. Per pixel: the nearest curve parameter in the
projection plane (iq's cubic, `bezierT` in banner.js), the silhouette distance there, and along the
ray the sphere of the tube's radius at that point for depth, texture and shading (a tangent frame
placed so patterns run along the curve). The end radius and bulge are packed into b's radius slot
(`-2 - (r2 mm + 4096 * bulge mm)`; a triangle's is -1). A swan's S-neck is two tubes, a snake four,
a fish, dolphin or shark body one straight tube with a bulge (a spindle); the crocodile is three.
The banner/instanced engines draw a tube as the capsule a-b, the mesh engine as a THREE tube.
`partExtent(part)` (species.js) is the one reader of a body part's girth and length.

Stage 5 of the pipeline, **half resolution** (`PIPE.half`, Shift+M, `?half=0`): figures whose
nearest part is within `PIPE.halfDist` (12 m) are left out of the main pass and drawn by its twin
into a half-size buffer (colour + 24-bit depth). Its alpha holds the EDGE AS A DISTANCE -- a ramp
through the silhouette (1/2 on it) -- and two buffer pixels past the edge still carry real colour and
depth; one full-screen blit upsamples it bilinearly and thresholds the ramp at 1/2 with one screen
pixel of smoothing: crisp, anti-aliased edges that never go see-through (a coverage fade made thin
parts ghostly and ringed the heads). A quarter of the pixels where figures fill the screen.
The fish, dolphins and sharks moved from the instanced herd to a composite one (their tube bodies
are exact only there; elsewhere a tube falls back to a capsule at its mean girth).

## Depth through any projection

Every SDF shader (banner, instanced, composite and its passes) writes its pixel depth with
`viewDepth(projectionMatrix, pv)` (banner.js): the view-space point through the FULL projection, not
the plain-perspective shortcut -- a mirror's camera (three's Reflector) tilts its near plane onto the
glass, and only the full matrix puts the figures at the same depths as the meshes around them; a point
before the (tilted) near plane returns -1 and is discarded (behind the glass, or too close).

## Depth reversed (depth.js, 2026-12-30)

Every page's renderer runs a reversed 32-bit float depth buffer (`DEPTH`): the precision that a float has near 0 falls on the far
distance, so two surfaces a centimetre apart no longer flicker across a square. `?depth=plain` goes back, to compare.
Surfaces that truly share a plane still flicker at any precision: `test/coplanarcheck.mjs` finds those.

## What a frame walks (and why it used to walk it five times)

A frame here renders the scene five times: the grass mask's three draws (`grass.js`), the occluders' depth
(stage 3b) and the picture itself. Every `renderer.render()` walks the WHOLE graph before it draws anything --
world matrices, visibility, frustum tests, render list, bind groups -- and this world is about 1100 objects,
so that was 5600 object visits a frame whatever the GPU was doing. Three things fixed it, none of which
changes a pixel (the probe compares the picture):

- **One matrix walk a frame.** `scene.updateMatrixWorld()` is called once in the tick and
  `scene.matrixWorldAutoUpdate` is then false for the rest of the frame: nothing moves between the passes, so
  the other four walks were re-deriving matrices that were already right.
- **The occluders are a flat list, shared.** Stage 3b and the grass mask's first pass draw exactly the same
  set -- everything on `OCC_LAYER` -- so `occluderScene(scene)` (composite.js) keeps that set as a scene of
  its own: the same objects, no hierarchy to recurse, gathered with `traverseVisible` and re-gathered when the
  world changes or every fifteen calls.
- **The mask's other two passes have their own lists too.** They draw six objects and one; they were walking
  eleven hundred to find them.

**The buildings' colour rides in their vertices.** `buildBuilding` has always merged a building's parts by
MATERIAL -- but a material was keyed by colour, so a farmhouse of thirty-nine colours stayed thirty-nine
meshes, each of them an object to walk five times a frame and a draw call when in view. The shader is the same
for all of them; only two vec3 uniforms differed. So `paintGeometry` writes the colour and the accent per
vertex and `archMaterial(side, pat)` is keyed by what actually changes the shader. The world went from 1117
objects to 751 (953 drawable to 587), and the picture is the same to within one cell of the probe's ASCII
frame -- that one being two coincident surfaces whose draw order changed when they landed in the same mesh.

This is also the answer to "why not instance the village": with colour out of the material, what is left
between two walls is their shape, and the generators give every wall its own. True instancing would mean
building the village out of a few unit primitives (a box, a right-angle prism) with the transform, the size,
the colour and the pattern as per-instance attributes -- and then the pattern has to be evaluated in the
INSTANCE's space (the shader reads `positionGeometry`, which for an InstancedMesh is the unit primitive, not
the wall). That is a real rewrite of architecture.js, and it would trade per-object CPU for lost per-building
frustum culling, so it is worth doing only if the frame's cpu line says CPU is what runs out.

**The buildings have no outline geometry any more.** The 1px outline is off by default and is the world's one
option, but every building generated a backface hull copy of every part regardless -- 81 meshes and 220k
triangles, built, walked and never drawn. Removed: `outline: false` in a part definition is now inert, and the
switch (Shift+O) reaches only the SDF engines, whose border is a line in the shader and costs no geometry. The
probe checks it: switching the outline on must not add a single mesh to the world.

**One glass material for every window**, its colour in the vertices like the walls'. `glassFor(color)` used to
cache a `MeshBasicMaterial` per pane colour -- about sixty materials, one mesh each. The tableware's drinks
were the same mistake (a material per vessel for a sixteen-triangle disc) and are now one per drink. World
materials: 385 building + ~60 glass, down to 18 + 1.

**Merging (merge.js)** joins parts that share a parent and a material into one mesh, and refuses anything that
is not already at identity -- the building shaders read the LOCAL position and normal, so baking a transform
would move their planks and stone courses. In this world it finds almost nothing (every part is generated with
its own material, and the buildings are placed by group transforms, so nothing repeats), which is itself the
answer to "why not instance the village": there is nothing repeated to instance. It stays for the worlds where
there is, and `?merge=0` switches it off.

**Merging ACROSS buildings (merge.js `mergeAcross`).** A building is a parent, so the merge above stops at every
house -- and after it a village is still a few hundred meshes. But the site buildings differ from one another by
a translation alone, never move and are kept by nobody, so parts that share a material are joined across them,
per 96 m cell of ground (one mesh for the whole world would never be culled). The pattern problem is solved, not
dodged: the merged vertices carry their ORIGINAL local position in an `aLocal` attribute and the building material
has a `placed` twin (architecture.js `placedMaterial`) that reads its pattern frame from it -- bit for bit what it
read before. The village goes from 686 objects in the graph to 565 and the picture is pixel-identical (`?across=0`
to compare).

**Small things far away leave the graph (farhide.js).** A frustum test stops a mug being drawn, not being
visited -- in every one of the frame's scene renders. Each site's tableware and the palace's paintings are now ONE
group per place, switched off past the distance at which they cannot amount to a pixel (45 m / 70 m plus the
place's own size, four checks a second, a tenth of hysteresis). From the green, three of the four groups are off
and the occluder/grass-mask list drops from 470 objects to 303 (`?farhide=0` to compare).

**Measuring this headless is a trap.** Under the software GPU the same configuration's median "draw submit" ran
4.9 ms in one run and 13.0 ms in the next -- the rasteriser shares the CPU with the page. Object and list counts are
the honest headless metric; milliseconds want the real GPU (`__dbg.profile()`, or `?prof=1` with its
`PROFILE-MEDIAN` line, which skips the warm-up frames where pipelines compile and the paintings are taken).

**The ground is tiled and tessellated to its error (terrain.js).** It used to be one `PlaneGeometry` of
400x400 cells over the whole world: 320,000 triangles, the heaviest geometry in the game by an order of
magnitude, drawn three times a frame and never frustum-culled -- a mesh that spans the world is always on
screen. But `groundH` is a long, smooth swell (wavelengths of 145 to 700 metres) with a few sharp things cut
into it: every building's plot levelled flat with a 2.5m transition, the river's 16m groove, the moats, the
lake rim. A uniform grid paid the same price for empty meadow as for the village, and still sampled the
village more coarsely (4.2m cells) than the features deserve.

Now each tile is sampled on a lattice and given the coarsest subdivision whose flat cells stay within 0.15m
of the real ground: **3.3m cells where the ground is carved or levelled, 13 to 26m over open swell**.

| | before | after |
|---|---|---|
| ground triangles | 320,000 | **134,656** |
| triangles in the frame (spawn view) | 6.11M | **4.17M** |
| ground draws | 1, never culled | **64 blocks, frustum-culled** |
| build | 1.26s | 2.4s |

Two things make the LOD invisible, and both are load-bearing:

- **Normals come from `groundH`, not from the triangles.** One lattice per tile with a row of halo serves
  three purposes -- the error verdict, the vertices' heights, and central differences for the normals. Every
  tile samples the same world lattice, so a neighbour's first interior point is this tile's halo point and two
  tiles at different subdivisions compute the *identical* normal along their shared edge.
  `computeVertexNormals` would have drawn a crease along every tile border.
- **The finer side follows the coarser one's line** (2026-09-28). A coarse tile's edge is a straight chord
  between its own vertices, and its finer neighbour's border vertices between them sat on the ground, above or
  below that chord: a sliver of sky along the join. The coarse triangle cannot bend, so the fine side gives way:
  every tile is sampled and its subdivision chosen first, then each is built knowing its neighbours', and a
  border vertex facing a coarser neighbour takes the height of that neighbour's edge at its place (the coarse
  vertices are lattice points of the same world lattice, so both edges are then the same line). Checked on 44
  mixed borders, down to 5 vertices against 33: the worst difference along any border is 0.000 cm.
- **Skirts**, still: a shallow curtain from every border, emitted with whichever winding faces outward (tested,
  not assumed -- a skirt culled by its winding hides nothing). With the borders matched it only covers what the
  rasterizer may leave along a T-junction, a pixel here and there.

Checked against the old grid, same viewpoint, clock pinned: the village and river view differs on **0.74% of
pixels**, the aerial view on **0.13%**. At ground level ~19% of pixels differ, all of it the grass fringe
choosing different individual blades (their root cells shift with the ground's interpolated height) -- the lawn
itself is the same. `?terrain=grid` brings the old grid back for comparison and `?terraintol=` sets the error
budget in metres. Sampling the whole world at the finest cell is the floor on the build cost: to know where
the ground needs 3-metre cells you have to look at it at 3 metres.

**Stage 3c is on by default now.** The figures write their own depth, so the hardware cannot reject them
early; the bound pass marks a stencil where a figure is not definitely behind the world and the real pass
tests that mark. The performance lab's self-check proves it changes no picture in the open and leaves nothing
of a figure behind a wall. `?stencilcull=0` to switch it off, `=show` to paint the mask.

**The frame-cost readout** (top bar) now reads like the lab's: fps, the real ms/frame, and then cpu (the
tick's own JavaScript), gpu (the device's own time for the draws) and rest (waiting -- for the display, the
present, the GPU). They are separate on purpose: adding cpu and gpu counts the same wall clock twice, and they
overlap, so the budget percentage is judged on the longer of the two.

## Open: stalks painted over water (the streaks near the origin)

Standing near the origin and looking across the lake, the grass fringe paints long thin streaks over the
water. What is established, by measurement rather than by eye:

- **The water is real.** Within 140m of the origin the ground runs from -8.8m to +1.9m and 250 of 3249 samples
  are below the water level; the lake sits at (18, 157) with a 70m radius, and there is one moat. The sheet is
  the lake seen almost edge-on, not a stray plane.
- **It is not the terrain rewrite.** The same water area appears with `?terrain=grid` (31,512 pixels against
  33,280), so it predates the tiles.
- **The streaks are the fringe.** With `?fringe=0` the water is clean.
- **The mask believes that water is grass.** `?fringe=alpha` reads 255 (grass) over ~26,000 of the water's
  33,000 pixels, and the mask's distance channel there decodes to roughly 140-180m -- the lake's own distance.

Two fixes were tried and neither held, so neither is in the code:

1. **A fourth mask pass** stamping the water as "nothing may be painted here" (`MASK_BLOCK_LAYER`, layer 6,
   still reserved). With a depth test the stamp is rejected; without one the world-spanning water plane blacks
   out the fringe everywhere; placed before the ground pass, the ground pass re-marks the same pixels as grass.
2. **A reach rule** in the fringe -- a stalk may not be painted over a surface more than four times its root's
   distance away. It never fires at the streak pixels, which means the model of which mask texels feed those
   streaks is still wrong: the streaks are far too long (a third of the screen) to be rooted at the distance
   the mask records there.

The next step is to work from the exact spot rather than a viewpoint picked from outside: the frame-cost line
now carries the camera's position, and `?eye=x,y,z&look=x,y,z&sweep=N&shot=N` puts the headless probe there.

## The ground is built on another thread

`groundH` is asked a few hundred thousand times to build the terrain -- about 2.4 seconds of arithmetic -- and
none of it touches three or the DOM. So it runs in a worker (`terrain_worker.js`) while the main thread lays
the world out, and the ground appears when the arrays arrive. Nothing waits on it: `groundH` itself is on the
main thread, and it is what the walking, the placing and the collisions ask.

Three pieces make that possible, and each is worth keeping straight:

- **`ground.js`** holds the shape of the land -- the lake's C, the river's groove, the moats, and the height
  function that carves them -- as a factory over plain data (two numbers and two lists). A worker cannot see
  index.html's closures, and a second copy of the terrain's shape would be the worst kind of duplicate, so
  there is exactly one and both threads import it. The lists are read by reference, so the world can keep
  filling them in as it lays itself out.
- **`terrain_data.js`** is the arithmetic with nothing of three in it (import maps do not reach workers, so a
  worker cannot resolve a bare `three` specifier at all). `terrain.js` is the thin half that wraps the arrays
  it returns in meshes.
- The arrays come back **transferred**, not copied.

Verified: the probe's picture is byte-identical to the same build without the worker, which is the proof that
the worker's height function and the main thread's are the same function.

## Two counters that were lying

- `renderer.info.render.calls` is a **lifetime** total in three; only `render.drawCalls` is per frame. The
  readout was showing the former, which is why it climbed into the thousands and never came down.
- An app that drives its own animation loop -- this one does -- must call `renderer.info.reset()` itself.
  three only calls it from `Renderer.start()`, the loop we do not use, so even the per-frame counters never
  cleared. Reset is now the first thing `tick()` does.

With both fixed the readout is flat at ~144 draws a frame, and geometries, textures and heap are flat over 75
frames: nothing was leaking, the number was lying.

## A typed array will drop a write and say nothing

The terrain's skirt allocates one dropped vertex per border vertex: `4 * (seg + 1)`, not `4 * seg`. It was
written as the latter, so the last vertex of each of the four borders fell off the end of the arrays --
silently, because an out-of-range write to a typed array is a no-op -- and the triangles that referenced those
indices read **zeros**: black, and anchored at (0, 0, 0). On screen that was long black wedges fanning out of
the origin across the meadow, which is a strange enough picture to be worth remembering as a symptom: geometry
that is black AND converges on the world origin is an index running past the end of a buffer.

## The geometry view (T), and the simple SDF

**T** in the game shows what the picture is made of, in the two kinds this world has:

- **red lines: triangles.** Every mesh's triangle edges, baked once into a single `LineSegments` when the view is
  switched on. Two things make it usable. It is built **nearest first** — the world is over a million triangles and
  the budget is `WIRE.max` (900 000 edges, about 300 000 triangles), so what gets in is what you are looking at; and
  every vertex is pulled `WIRE.bias` (0.4 %) of the way to the eye, or the lines sit exactly in the surfaces they
  outline and z-fighting eats them. Without the nearest-first sort the budget went on the terrain and the buildings
  had no edges at all.
- **blue rectangles: SDF banners.** Each banner shader draws a hairline round its own quad when `outline.js QUADS`
  is on — `banner.js` (single props, clouds), `instanced.js` (herds, plants) and the composite engine (near
  figures). The card's EDGE only, never a fill: a filled card hides what it covers, and one quad with a bad extent
  filled the screen. The line is drawn at the quad's own plane depth — returning 0 there puts it on the near plane,
  which is the same bug in a different dress.

A banner's corners are worked out in the shader from the camera and the part's ends, so nothing on the CPU knows
where they are: that is why the cards must draw themselves and cannot join the line set.

**What you see per figure.** A near figure is ONE card, but that card is cut into up to `PIPE.cells` × `PIPE.cells`
(8 × 8) screen cells, each carrying the short list of parts that touch it — which is what keeps the per-pixel loop
short, and what makes a person look like a grid of small rectangles in this view. `?cells=1` gives one card per
figure. A distant animal, a tree or a plant is the instanced engine instead: one card per PART, each capsule its
own banner (perf_lab's K key is the same question asked as a measurement: 1, 2, 4 or 8 shapes per banner).

**The simple SDF.** `PIPE.blend` is now **off** by default: parts no longer melt into one another with a smooth
union — a leg meets the belly along a crease. It costs less two ways (the `smin` itself, and the padding every
screen cell has to put round every part so that a part can reach beyond its own outline), and `?blend=1` brings the
fillets back.

## A merge that moved things to the origin

`mergeStatic` refuses any mesh that is not at identity — it concatenates geometry verbatim, so a mesh with a
transform of its own would be baked in the wrong place. The test read `o.matrix`, and **three only recomputes that
when it walks the graph to render**: the merge runs before the first frame, so every mesh that had just been given
a position still carried the identity there, passed the test, and was baked at the world's origin.

In this world that was the fountain: its pool, its two basins and its jets are meshes positioned straight onto the
scene (they are live-water shaders, not building parts), and they ended up 97 m away from the fountain, at 0, 0, 0
— a dome of ripples sitting on the grass by the path. Both merge passes now call `updateMatrixWorld(true)` first.

The cost of the fix is nothing: `mergeStatic` merged exactly two groups in this scene before, and those two groups
were the mis-placed water. The merge that earns its keep is `mergeAcross` (206 meshes → 103), which was always
honest because it updates each group's matrix itself.


## What the grass fringe costs (and why it is off by default now)

Measured on a quiet machine, the whole town with 40 animals, one browser per run, best of two:

| | CPU a frame | draw submit | grass mask | GPU |
| --- | --- | --- | --- | --- |
| fringe off (the default now) | **8.59 ms** | 4.41 | 0.01 | **7.79 ms** |
| fringe on | 11.15 ms | 5.18 | 2.57 | 11.61 ms |

So the stalks cost **2.6 ms of CPU and 3.8 ms of GPU** — a quarter of the frame on each side. The CPU half is the
mask's three draws (the occluders' depth, the ground, the blockers); the GPU half is mostly the full-screen blade
quad, which is why skipping the mask on alternate frames would recover only about a fifth of the total: the quad
is drawn every frame regardless.

`config.json renderer.grassFringe: true`, or `?fringe=1`, brings it back. Nothing else breaks without it: the
composite engine's occlusion cull borrows the mask's depth buffer when the fringe is on (`occluderDepth()`), and
falls back to rendering its own when it is off — and occlusion is off by default anyway.

The measurement lesson that came with it: the first numbers taken for this (4.5 ms of mask, 16.6 ms of draw
submit, "100 µs a draw call") were taken on a machine with leftover browsers on it and were wrong by 3x. One
browser per run, killed by PID afterwards, and each configuration measured twice with the baseline repeated last.

## Render bundles: measured, and they do not pay here

A WebGPU render bundle is a recorded list of draws replayed as one call: the commands still go in every frame --
a GPU remembers nothing of the last one -- but what three does per object on the way there (world matrix, frustum
test, render-list entry, bind group, pipeline lookup) happens once instead of once a frame. three exposes it as
`BundleGroup` with `static = true`. The static world is the obvious candidate: buildings and ground never move.

Built it (`?bundle=1`, index.html): everything at the top of the scene that is not flagged `moves` / `noMerge` /
`sdf` / `screen`, and is not one of the things the file animates by hand (doors, carts, windmill sails, water
wheels, fires), grouped by 96 m cell -- 28 cells holding 89 top-level objects. Whole town, 40 animals, grass off,
on a quiet machine:

| | CPU a frame | draw submit |
| --- | --- | --- |
| no bundles | 8.56 ms | 4.34 ms |
| bundles, each cell shown/hidden per frame by its own box | **10.72 ms** | 5.89 ms |
| bundles, no visibility toggling | 8.48 ms | 3.99 ms |
| one bundle for the lot (`?bundlecell=100000`) | 8.81 ms | 4.18 ms |

Two things to take away. **Toggling a BundleGroup's `visible` costs more than the bundle saves** -- 2.2 ms a frame
for 28 groups, because three re-records a bundle it has to bring back. And with the toggling gone the gain is
0.08 ms, which is noise: the per-object work bundles skip is work `ONE_MATRIX` had already taken out of the frame
(the world's matrices are walked once, and three is told not to walk them again).

Note also that `renderer.info.render.drawCalls` drops from 91 to 50 when bundles are on. That is the counter not
seeing replayed draws, not fewer draws -- do not read it as a win.

Left in behind `?bundle=1` with the measurement written down, because the idea is sound and someone will think of
it again; the reason it does not pay is particular to this frame, not to bundles.

## What a draw costs, measured (three 185, this machine)

`ref/drawbench.html` in the session scratchpad draws 100 boxes 240 times and varies one thing at a time:

| what each material carries | µs a draw |
| --- | --- |
| one `MeshBasicMaterial`, shared | 7.2 |
| its own node material, nothing live | 10.0 |
| + 10 STATIC uniforms | 7.7 |
| + 20 static uniforms | 7.9 |
| + a node graph 200 nodes deep | 5.0 |
| + 1 `onRenderUpdate` uniform | 10.6 |
| + 5 | 19.8 |
| + 10 | 29.6 |
| + 20 | 47.2 |
| 20 live uniforms, but the same NODES shared by every material | 14.0 |
| the same, in a shared `uniformGroup` | 9.3 |
| 900 extra objects that are walked and culled, never drawn | +0.34 µs each |

So: the floor for a draw is **8–10 µs**. Static uniforms are free. A deep node graph is free. Culling is nearly
free. **A live uniform costs about 2 µs per draw**, every draw that uses that material, every frame -- and the
cost goes away if the uniform NODE is shared between materials rather than made per material.

That is why `banner_wgsl.js U` exists (the instanced engine has one `uniform(` call in the file), and the same is
now done in banner.js and composite.js: their `outline`, `quads`, `full`, `nearDist`, `halfDist`, `occOn`,
`occBig` and `px3` are made once for the file instead of once per part or once per herd. Measured in the world,
that came out inside the noise (draw submit 4.61 -> 4.52 ms), because those materials were already sharing within
a herd; it is kept because it is the pattern that avoids the cost, and because a new live uniform added per
material -- which is what `quads` was when the geometry view was written -- would otherwise be a tax on every draw.

**What was unexplained** was that the world paid about 70 µs a draw where the bench's floor is 10, and neither
the object count (412 walked, 326 culled, ~0.1 ms) nor the live uniforms (4–16 µs of it) accounted for the gap.
A DevTools profile of a real frame pointed at `GPUQueue.writeBuffer` under `updateAttribute`, and the answer was
not the draws at all:

## The draws were not expensive -- the frame was re-uploading buffers that had not changed

`ref/writes.html` and `ref/dirty.html` (scratchpad) wrap `device.queue.writeBuffer` and the `needsUpdate` setter
on `BufferAttribute.prototype`, and count both per frame. Before:

    writeBuffer 112 calls a frame, 4151 KB a frame (182 MB/s)
    attributes actually MARKED needsUpdate: 1133 KB a frame

Three megabytes a frame were being uploaded that nobody had marked dirty. The reason is one line in three's
`Attributes.update` (WebGPU backend, r185):

```js
if ( data.version < bufferAttribute.version || bufferAttribute.usage === DynamicDrawUsage ) {
    this.backend.updateAttribute( attribute );
```

**`DynamicDrawUsage` means "upload this whole buffer on every draw", version or no version.** The flag reads like
a hint about memory placement (it is, in WebGL); here it is an unconditional re-upload. The banner herds set it
on `aA`/`aB`/`aC`, and the biggest herd by far is the FOREST -- 82,788 parts, three 970 KB buffers -- which is
written once, at world build, and then stands still for the rest of the run. 2.9 MB a frame went up the wire for
trees that do not move.

The other half was the opposite mistake. `needsUpdate` with no update range uploads the WHOLE array, and both
engines allocate generously and fill a little: a composite herd has room for 4096 figures (`MAXA`) and carries a
handful, so each of the ~14 herds sent a 64 KB `aBound` a frame to move a few hundred bytes of bounding spheres.

The fix is `touch(attr, count)` (composite.js, used by both engines): clear the ranges, mark the used prefix,
bump the version. The backend clears the range once it has uploaded, so a later pass in the same frame finds the
version current and sends nothing at all. `DynamicDrawUsage` is gone from instanced.js -- with it there, ranges
make things WORSE: the first draw uploads the range and clears it, and every later draw in the frame re-uploads
the lot.

| defaults, 1100x700, best of two | CPU a frame | draw submit | ms/frame | writeBuffer |
| --- | --- | --- | --- | --- |
| whole-buffer uploads | 13.99 ms | 6.88 ms | 19.46 | 4151 KB a frame |
| used range only | **10.51 ms** | **4.68 ms** | **17.29** | **188 KB a frame** |

A quarter of the frame's CPU, and a third of "draw submit", was buffer traffic; 22x less of it goes up now. The
per-draw figure fell from ~72 to 44.7 µs with the draws themselves untouched -- which is the lesson: "draw
submit" in this renderer is where attribute and binding uploads are paid, so an expensive draw is usually an
upload wearing a draw's clothes.

## The same waste in the textures: only the rows that changed

The composite engine keeps each herd's parts in a float texture (`dyn`, 3 texels a part, 1024 texels a row) and
`sync()` marked it `needsUpdate` -- and three has no update range for a texture in r185, so that sends the whole
thing. `__dbg.herds.map(h => h.stats())` (`ref/herds.html`) says what is in them, standing in the village:

| animals | shown | parts | rows a sync writes | uploaded |
| --- | --- | --- | --- | --- |
| 237 | 70 | 6598 / 9480 | 14 / 28 in 3 runs | 448 KB |
| 305 | 41 | 4332 / 7936 | 10 / 24 in 3 runs | 384 KB |
| 144 | 0 | 4120 / 6912 | 0 / 21 | 336 KB |
| 42 | 2 | 1640 / 1640 | 1 / 5 | 80 KB |
| ...9 more | | | | 16-32 KB each |

1424 KB a frame for 448 KB of change: the pose variants a villager is not wearing, figures the camera cannot
see, and whole herds with nobody shown at all (the third row sent 336 KB a frame for an empty picture).

`sync()` now marks the rows it writes (`markDyn`) and `uploadDyn()` sends those runs through the backend's own
`device.queue.writeTexture`, leaving the texture's version alone so three sends nothing of its own. The first
frame and the frame after a reallocation still go through three -- the GPU texture has to exist first.

| | writeTexture | CPU a frame |
| --- | --- | --- |
| whole texture a herd | 14.0 calls, 1532 KB, 1.06 ms | 10.51 ms |
| the rows that changed | 11.6 calls, 604 KB, 0.82 ms | **9.74 ms** |

Worth knowing what these calls cost before trying to be clever about them (`ref/texbench.html`, plain WebGPU, no
three): a `writeTexture` of one 16 KB row costs 33 µs, of 512 KB 718 µs; eight calls of 4 rows cost the same
740 µs as one call of 32. So the cost is VOLUME, roughly 1.4 µs per KB, on a per-call floor of about 16-25 µs
(`writeBuffer` is about half that per byte). Splitting an upload into runs is therefore nearly free, and there is
nothing to be gained by merging runs into one span that also carries clean rows.

Since the session started, these two changes together: CPU 13.99 -> 9.74 ms a frame, draw submit 6.88 -> 4.59 ms,
uploads 4151 -> 196 KB of buffer and 1532 -> 604 KB of texture.

## The shell engine: the figures as polygons (?shell=1)

An alternative to evaluating the figures per pixel: draw the same parts as GEOMETRY -- cuts along an axis, a
ring of N points per cut, triangles between neighbouring rings, which is what a lathe would turn and what
arch.js does for a vault. Once the shape is triangles the hardware does the work it is built for, early-z
lives, no shader writes its own depth, and the surface normal is exact and free.

It is not a second world. Every part, pose and colour comes from the composite herd that owns it: the skeleton
walk, the world mirror, the dyn/stat textures, the culling and the per-frame upload are already there, and
shell.js reads the same texels the fragment shader reads. The quad stays (it is what syncs the data) drawing no
instances; the half-resolution twin, the 3D pre-pass and the stencil bound have nothing left to do.

**One lathe per CHAIN, not per part.** A body is not one cone: a crocodile is tail, body, neck, head and snout
laid end to end. Two shells that each cover the joint land on the SAME surface and fight for the depth test --
that is what made the deer look see-through, a texture of polygon-shaped patches where the two surfaces
crossed. So the parts that run end to end along one axis are found once per species and swept as ONE continuous
mesh: `u` walks the whole chain, the profile follows each part in turn, and the colour crosses each joint as a
short gradient. Limbs, horns, ears and garments are chains of their own -- one main axis, the limbs separate.

**The surface.** Each ring is a cut square to the local axis, centre and radius interpolated along the part;
then TWO NEWTON STEPS put it on the true smooth union of the chain's own parts and the few parts of other
chains it touches, `P -= n * smin(own, neighbour, k)`. The SDF is unit-gradient, so a step lands on the surface
and the second cleans up the taper and the fillet, and the step is clamped to 60% of the local radius so it
stays a correction. The normal is mixed by the same weights, which matters more than the silhouette: without it
two lobes still read as two, because the shading breaks at the seam. What the SDF pays per pixel, this pays per
vertex. Where two separate chains do both cover one fillet, the higher slot sinks 1.5 mm so the depth test has
a deterministic winner.

**Two things that had to be learned the hard way.**
  * A chain must be worked out from the POSED endpoints (`herd.ends`). A compiled part's own `pA`/`pB` are in
    its OWN frame, relative to its pivot -- "this part's B end sits on that part's A end" is not a question
    local coordinates can answer. Asked there, it chained a head to a tail and swept a sail between them.
  * The ring frame must be the CHAIN's, not the ring's. A frame built from each part's own axis turns by a
    different amount at every joint, the rings stop lining up, and the strip between them spans the chain in
    long spikes. One reference direction across the chain, squared to the local axis per ring, fixes it.

**The parts that are not round.** A triangle (an ear, a fin, a wing membrane) is a flat EXTRUSION -- two flat
faces a hair apart with a rim band between them, the rim following the triangle's own edges: an ear is a plate,
not a pillow. A flat part (a garment slab) is squashed to C.x of its width along the figure's forward, as the
SDF squashes it. A cut (a garment's slab along its own axis, C.x..C.y metres from its A end: a skirt at waist
and hem, a hair cap at the hairline, a brim) clamps the rings onto the cutting planes, which leaves the flat
cap the "solid" cut asks for. A tube is the capsule between its ends at mean girth. A bone (k < -.5) and a face
mark (an eye, a nostril -- painted onto the head by the fragment shader, and its A.w is the mark's reach, not a
radius) are left out.

**The chain's own profile: each part's shape, smoothed only at the hand-over.** Away from a joint a part keeps
exactly the centre line and the girth it was given. At a joint the sweep reaches the JOINT's own point and
girth -- the average of the two ends that meet there -- and leaves again from it, so both spans agree and no
crease is left. Two earlier versions of this were worse and are worth remembering: a Catmull-Rom spline through
the joints carries a chest's girth all the way down a neck (and a mane lying along that neck disappears inside
it), and extrapolating each neighbour's cone into this span squeezes a short part from both sides (a horse's
head shrank until its muzzle floated free).

**A joint between two long spans is a SEAM** (2026-10-24; an elbow, a knee, a hock -- each span longer than twice the
joint's girth). The hand-over above also turned each ring's direction halfway toward the next span over the last half
of each: a bent elbow was pinched to cos(half the bend) of its girth and both bones bowed into it, and a sleeve read as
two tubes stuck together. Now each span keeps its own axis up to the joint, and the ring ON the joint is where both
cones cross the plane halfway between their directions -- the mitre, one ring of vertices the strips on both sides
share, the same point seen from either side (with the least-rotation frames, reflecting a ring across that plane is
the same as turning it with the bend). Every other point of a span is kept on its own side of the plane: one past it
(the inside of the bend) slides back along its own axis onto it. Its normal is the two cones' mean, and what is worn
lifts it 1/cos further (the mitre is that much wider). Only the girth still hands over.
  **The rings by number.** The joints must be rings, at every detail: spread by fractions of u, the elbow fell between
two rings on the 5-ring grid (past a few metres) and a bent arm was one chord. Each cap gets a fifth of the grid's
rings, each span a whole number of the rest, joints on the boundaries (a chain with more spans than rings -- a tail far
off -- spreads them as before).
  **A plate's rows by number too** (a membrane, a face mark). Its front face ran to u = 0.45, the rim to 0.55, the back
face after: a grid of an odd number of rings (the middle band's 5) had no row in the rim's band, the faces stopped at 89%
of the way out, and every membrane was drawn shrunk round its middle -- the shared edges of a manticore's wing opened into
wedges, and a mark was drawn at 80%. Now: the front face's centre, rings out to a row ON the rim, the rim again on the
back, rings in. A rule for every lathe here: where a row must be, give it a row number, never a fraction of u.
  **A limb's root** (people.js `root`: arms and legs). Between chains there is no shared ring -- the arm is its own
shell beside the torso -- and its round top swung out behind the shoulder as the arm came forward. A root part keeps its
bind-pose axis (composite.js restAxes, now from skeleton.js `bindDir` -- the pose with no motion, not the first frame
drawn); its cap stays at that rest, and its rings turn from the rest to the limb's own axis over its first `root`
metres about the joint -- a skinned shoulder, the sleeve's top staying where it is sewn in. Held back at most as far as
that length can bend without the inside folding (an arm straight up made a spike of it). `?shellseam=0` draws the
joints as before, to compare.

**The torso is a SPINE, in the data** (mammals.js). It used to be two lobes -- a rump capsule along x and a
chest ellipsoid crossing it, overlapping in the middle. As an SDF those melt into one body; as geometry they
are two shapes at right angles, and no sweep can make one lathe of them, so every quadruped read as two balls
stuck together. No linking rule can fix that: the data has to say what the shape is. The same measurements now
describe a chain -- the rump keeps its capsule (it is the root, and every other part hangs off its frame) and
from its front end the torso continues as cuts laid end to end to the front of the chest, each cut's girth what
the two ellipsoids actually have at that station, softened (a hard max of the two leaves a wasp waist between
the shoulders and the hips). Both engines gain it: the SDF draws the chain as a smooth union exactly as it drew
the two lobes.
  Three rules keep those chains honest. A LIMB IS NEVER A CONTINUATION of the torso (the torso's cuts carry
`spine`, and a spine part only chains with another) -- without it a bear's torso reached down and swallowed a
hind leg. A link must go FORWARD: "their end caps touch" alone will happily link an elephant's chest back to
its rump and swallow everything between. And the chain's parts must run the same WAY: a pillPart's posed axis
runs from its second point to its first, so the spine is built back to front, or it will not join the rump it
continues.

**A ball is not a segment.** A chain caps only its two ends, so a part with no length of its own -- a head
modelled as a sphere, a joint blob -- loses its roundness inside one and becomes a bulge on its neighbour.
Those keep their own shell. (And a zero-length part divided by its own length collapsed the ring frame
entirely, which is what made the head vanish in the first place.)

**A limb bends hard and is still one limb.** The chain test asks that the next part carry on in roughly the
same direction; at 53 degrees a horse's hind legs stayed two shells apiece while the front ones swept as one,
and the back legs read differently from the front. Only a right angle or worse now breaks a chain.

**A TUBE** (a tail, a fish, an elephant's trunk, a hydra's neck, an antler) follows its own quadratic curve at
its own girth profile, rather than the mean-girth capsule the banner engines draw -- which is what made tails
far too thick. It is never swept INTO a chain, because the chain sweep draws straight spans and a tube is a
curve; but it IS a neighbour like any other, met at the girth of the capsule it is closest to. Leaving tubes
out of the fillet as well as out of the chains is what made an elephant's trunk, a reindeer's antlers and a
hydra's necks read as separate pieces stuck to the animal rather than growing out of it.

**The fillet, and only the fillet.** Where another chain comes within a part's blend radius the surface bulges
out by at most k/4 from each side, which is the smooth union's fillet and nothing more. It must NOT be pushed
out to the union itself: a horse's neck then swells out to the surface of the mane lying along its crest and
swallows it. Where a vertex is INSIDE a neighbour it is covered by that neighbour's own shell and is left where
it is. The blend radius is the part's OWN k, not the wider of the two -- a mane asks for .3 m, and taking the
wider one bulges the whole neck by a quarter of that. Both sides build the fillet (suppressing one leaves a
muzzle floating off its head); the one that gives way -- decided on the CPU and carried in the SIGN of the
neighbour slot, because chains interleave and part slots alone cannot settle it -- sinks 2 mm so that two
coincident fillets cannot fight for the depth test.

**A colour boundary is not a continuation.** A lathe has one colour per cut, so chaining a crocodile's pale
belly plate into its flank would paint the pale right round the body. Parts that do not share a colour stay
separate shells.

**A cut leaves the shape's own cross-section.** A garment's slab cut (a skirt at waist and hem, a hair cap at
the hairline, a hat brim) slides the rings beyond it flat onto the cutting plane. Leaving their radius alone
gives a disc as wide as the whole part -- on a hair cap that is a ring of hair right round the face, meeting in
front of it. The disc is clamped to the girth the shape actually has at the plane instead.

**How many cuts follows how much it BENDS**, not how long it is. A horn, a skirt or a leg bone is straight and
a handful of cuts draws it exactly; a cat's tail, a swan's neck, an elephant's trunk and a snake turn through a
large angle and need them spread along the turn. `LENGTHS` are the ring multipliers for straight, bending and
curling chains, and the bend is measured once per species: the angles at the joints, plus what the girth does,
since a strong taper turns the surface even where the axis is straight.

**A bucket is uploaded only when its list changed.** What a frame writes into the instance lists hardly ever
changes: a figure that walks across the world keeps the same parts in the same slots, and only appearing,
disappearing or crossing into another detail bucket moves anything. Each value is therefore compared before it
is stored, and a bucket that came out identical is not uploaded -- it was four attribute uploads a bucket, nine
buckets a herd, every frame. CPU in the village: 10.5 -> 7.6-8.5 ms, with the face marks now in the lists.

**A bucket that is full waits.** `push()` runs inside the render -- the herd syncs in `onBeforeRender` -- and
swapping a geometry's attributes there hands three a buffer it has already bound for this frame, which is a GPU
validation error and a lost device a moment later. A bucket that runs out of room asks for more instead, and
`grow()`, called from the herd's `update()` between frames, gives it. One frame without a chain in an over-full
bucket is invisible; the crash was not.

**A membrane is a plate, and its edges are exact.** A triangle part (an ear, a fin, a wing) is a thin flat
extrusion whose rim is walked by PERIMETER, not by angle from the centroid: an angle sweep traces the right
outline but lands on the corners only by luck, so every corner is cut off by a chord and two triangles that
share an edge leave a gap along it. The cuts are shared out between the three edges as whole steps, so a corner
always falls on a cut and a shared edge is the same straight line from either side. Thickness follows the
membrane's own size, so an ear is not a slab.

**LOD, on three axes.** By distance (`SHELL.lod` = [out to N metres, rings, points round a cut], by default 14 m:
16x20, 34 m: 10x12, beyond: 6x7) by LENGTH (`LENGTHS`): a swan's neck, an elephant's trunk, a cat's tail
and a snake are long curved sweeps and want their rings spread along that length, where a stubby part is happy
with a handful -- and a tube is one part but a curve, so it counts as long. The distance is measured in CHAIN
LENGTHS, not metres, so a muzzle or an ear falls to the coarse grid while a body a hundred times its size keeps
the fine one at the same distance. Nine grids, grown on demand, most
of them nearly empty -- and three more, the finest
with `STONE.divs` x its points round, for a statue's carved cloth near (its folds cut into the surface, docs/arch.md).
And one grid outside the bands, for SPIKES (2026-11-04, `SHELL.spike`): a lone, straight, pointed part no thicker than
1.2 cm and no longer than 12 cm -- a quill, a claw, a stinger -- is a spindle of 2 rings x 4 points (16 triangles) at
every distance. A hedgehog's 126 quills had been 126 full chains: 16.8k triangles near, 8k at a metre, now 3.7k and
3k. (Its quills had also been blunt rods: banner.js `segmentFor` floored a cone's apex at 8 mm, more than their 6 mm
base; the floor is now at most 30% of the base.) `?shellspike=0` turns it off. (The hedgehog itself has since left
the shell engine altogether: it is sculpted -- "Sculpted bodies" below.)

**Hair at a distance** (2026-09-28): a head of hair vanished a few metres off. Two chord errors together, both
about a centimetre -- and hair is a cut shell 1.2 cm thick over the scalp. ALONG the cap: a hair cap's chain is
straight, so the far grid gave it four rings, two of them for its outer wall, and the wall from the hairline over
the crown came out as one cone from the hairline to a point deep inside the skull. A cut shell (a part with
`clip`: hair, hoods, skirts, brims) now counts as curling, whatever its axis. ROUND it: seven points on the
circle leave the faces between them a tenth of the radius inside it, under the head's own points; the outer wall
of a cut shell (and its rim) is now circumscribed, its faces touching the circle from outside (`1/cos` of half
the step). Checked at 6, 16 and 40 m: the hair, a bun and a ponytail under a hat all hold.

**A cut shell over the legs** (2026-10-30, shell.js `CLING`): a skirt that clings (docs/clothes.md) is reshaped per
vertex by the posed legs -- its outer wall at least as far out as they reach above that height, the cone's excess
taken in by its share. A cut shell is a one-part chain, so its instance's spare texels carry it: `aCh2` the four leg
parts' slots, `aPart.w` 2 + cling in hundredths + 256 x its ease in tenths of a millimetre (a face mark's 1 is
unchanged). The normal comes from two more reaches, a step down and a step round.

`?shellchain=0` goes back to one lathe per part, `?shellblend=0` drops the fillets,
`?shellthin=` sets a membrane's thickness, `?shell=0` brings the SDF engine back.

| the village, 1100x700, same viewpoint | CPU a frame | GPU | draws | triangles |
| --- | --- | --- | --- | --- |
| composite (SDF) | 9.74 ms | 8.12 ms | 96 | 910k |
| shells, one per part | 10.1-10.8 ms | 4.42 ms | 83 | 900k |
| shells, one per chain | 11.3 ms | 4.99 ms | 83 | 960k |
| shells, chains + spline + length LOD | 11.0 ms | 5.16 ms | 90 | 967k |
| shells, after the shape pass (the default) | **7.9-8.2 ms** | **4.43 ms** | 89 | 934k |

The GPU cost drops by nearly 40%: on this iGPU the per-pixel union was the expensive half of the frame, and a
few hundred thousand small triangles are not. The CPU pays about 1.5 ms more than the SDF -- the instance lists
are four vec4s per chain and are written and uploaded every frame, which is the obvious thing to fix next
(they only change when a figure's visibility or detail level does).

**It is the default** (`config.json`, composite.shell). With it on, the passes that exist to make the SDF
cheaper or sharper -- the half-resolution twin, the 3D pre-pass, the stencil bound -- are not even built, and
the quad stays only because its `onBeforeRender` is what syncs the data.

**The see-through, for the third time: a WINDING bug.** A crocodile showed its pale belly through its flank,
and a leg through a trunk, with the part in front clearly nearer -- and it survived `?shellblend=0`, which
looked like proof that the shapes themselves were wrong. They were not. A Catmull-Rom derivative points
BACKWARDS wherever the knots double back (two parts of a chain that overlap along it), the rings then wind the
other way, that stretch of the shell faces inward, and backface culling simply deletes it -- so you look
straight through the body at whatever is behind. The sweep's direction is now held to the chain's own
direction, and the material draws both faces, so no winding can open a hole again. Worth remembering as a
class: with an SDF a sign error shades wrong, with polygons it makes the surface disappear.

**The caps by ANGLE.** Even steps in the height up the axis put nearly all the rings round the equator and none
near the pole, and a big round body (an elephant, a whale) ends in a point. The cap rings are spaced by angle
instead, and along a span the cuts gather at the joints (where the sweep bends and the girth turns) and thin
out along the straight middle.

**A FACE MARK IS AN ELLIPSE, AND A FLAT PLATE DRAWS IT.** This one cost three wrong guesses, so here is what
a mark actually is (composite.js markRows): centre in A, half WIDTH in B - A, half HEIGHT in C - A, all three
already laid on the head's surface; A.w is the reach its relief paints over, and **B.w is a STYLE CODE** -- the
expression's own number, not a size at all. Reading B.w as a radius is why the faces stayed blank (the code is
often a fraction of a millimetre) and why a figure sprouted shapes when it was TALKED to or struck by an arrow:
the expression changes, the code changes, and the "radius" jumped to metres. A mark is drawn as a thin plate
over its ellipse, lifted clear of the head by its neighbour's own bulge, shaded from its rim inwards -- rim,
iris, pupil -- which is the flat surface to paint on that the shape was always asking for. Marks are flagged by
a blend radius of -2 (a bone is -1): that, not a field, is what the CPU has to test.

**A mark climbs out of its PARENT, not out of whatever it is near.** An eye is painted on the head, so the head
is what it has to stand proud of. Handing it the nearest parts instead let it climb out of the HAT ball it
happened to sit inside, which put the eyes and the mouth a hand's width off the face.

**A CUT PART IS A SHELL, not a solid with a lid.** Hair, a hood, a hat's crown, a skirt, a sleeve: the rig cuts
a ball or a cone with a slab along its own axis, and the composite engine fills the cut with a flat cap -- which
as geometry is a disc standing in the middle of the head. Since a hair ball is wider than the skull it sits on,
that disc came out all round the face and the two sides met in front of it. What the shape IS -- and what
people.js calls it -- is a shell round the body: the surface between the two cuts, SHELL.skin thick, closed by a
rim at each end. A bent plate with thickness, which hugs what it covers instead of swallowing it.
  Which cuts still get a LID: the far one always (a hat's flat crown, a boot's sole, a skirt's hem -- the end
of the thing, where the SDF capped it too), and the near one when nothing solid fills it, when the shape is
kept as a thin slab (a brim, a belt: there the flat faces ARE the shape) or when its circle is small against
the shape's girth. A hairline is none of those, so it stays open and the face shows through it.

**What a solid cannot do is hide what it does not cover.** The SDF drew, per pixel, the nearest surface among
the parts covering it -- so a hat crown that stopped at .8 of the head's radius, well below the skull, still
hid the head and the hair above it. As geometry it hides nothing: the head came out through the top of the hat.
Two data fixes in people.js follow from that and are the kind to expect elsewhere: the brim and straw crowns now
start ABOVE the skull, and hair lies flat (1.015 of the head, rather than 1.1) when a hat is worn.

**A figure that has not been posed yet has no geometry.** One added in the middle of a frame -- the rider an
arrow parts from his horse -- still has zeroed rows, and drawing it stretches its shells from the world's
origin. Worse, it is usually the FIRST of its species to be drawn, so the chains worked out from those zeros
would be cached and wrong for every figure of that species afterwards. It waits a frame.

**What is not there yet.** Animals come out right. People are close -- bodies, sleeves, skirts, hair and boots
all read -- but a garment's cut still leaves dark flat caps where the SDF hides them, faces are blank (the
marks are the fragment shader's), and patterns, bands, relief and the outline have no vertex equivalent at all.

## A membrane is fatter than its triangle

The SDF draws a `tri` part as the Minkowski sum of its triangle with a sphere of radius r1 -- r past every
edge, a spherical corner at every vertex, 2r thick. The shell drew the bare triangle 2.4 cm thick, so two
panels that share an edge stopped on the same line with nothing to cover the join: a ceratopsian's frill had
slits you could see the sky through, and every membrane was r smaller than the SDF's.

Three things put it right, and the order they were found in is the useful part:

- **Offset the outline outward by r.** Neighbours then overlap by 2r along a shared edge and no seam can show.
- **But pinch the offset back at the CORNERS.** Carried all the way round -- mitred along the bisector, or on
  the SDF's own corner arc -- two plates that meet at a POINT (all three frill panels reach the apex) each
  carry their corner out in their own PLANE, and those are different directions: the apex came out as a step
  with a notch beside it. Held back over the last r of each edge (to .4 of the offset, not to nothing, or the
  outline dips into a notch between two bulged edges) both plates end on the corner they share.
- **And make it as thick as the SDF: th = r.** Two plates meeting at an angle leave a wedge between their
  planes near a shared corner; a pair of wafers left it open, and 7 cm of plate fills it from inside.

What remains is a nick a centimetre or two across right at the apex, where three panels in three planes meet
at one point. The SDF has none because its union is SMOOTHED (the frill's parts carry k = 5 cm) -- and the
shell's fillet is a chain's business, so a triangle plate takes no part in it. That is where to start if it
ever matters: let membranes into `shellNeighbours` and give the triangle branch the same smin step the chains
get, with `sdTri` for a membrane neighbour.

Worth knowing when hunting the next one: the seam was NOT in the data. The three panels share their corners
exactly, in local space and posed, which is what made it look like a shader bug -- the shapes were simply both
correct and both too small.

## A screw is a shape, not a shade

`twist` (pattern 19) paints ridges spiralling round a part's axis -- a blackbuck's horns, a ram's curls. As
paint it does what paint can: from the side the horn's outline was a straight taper whatever the light did.

The sweep now turns the ring between cuts. Its radius rises and falls with the SHADER'S OWN PHASE -- one turn
per `TWIST_PITCH` radii, exported from banner_wgsl.js and read by both, so the ridge the light draws and the
ridge the silhouette shows can never drift apart -- at an amplitude of .35 of the local girth. The normal
comes from the surface's own cross product (how the point moves round the ring against how it moves along the
sweep), which for a plain cone is exactly the `rad - ax * slope` it replaces, so nothing else changed shape.

**Cuts are what a screw is made of**, and the LOD had none to give: a chain asks for detail by its GIRTH (so a
muzzle and a body at the same distance are not the same problem), and by girth a horn is tiny at any distance
and always lands on the coarsest grid -- the spiral came out as a handful of chunky kinks. A twisted chain
asks by its own LENGTH instead (a third of it), which near the camera is 32 rings and at twelve metres is
twelve. It also counts as a curve when its ring budget is worked out, like a bend or a tube's arc.

Cost in the village: GPU 6.2 -> 6.4 ms, for the two species that have twisted horns plus the membranes'
inflation.

## Fewer draw calls (2026-09-24)

A draw call is not free even when it draws nothing: three walks the object, tests it, makes a render-list
entry and a bind group, and the frame does that five times over (the grass mask's passes, the occluders'
depth, the pictures). The village was spending a hundred and thirty of them on a town view. Where they went,
and what they cost:

| what | was | now | how |
|---|---|---|---|
| the palace's paintings | 17 | 1 | one atlas target, a cell per view, and the canvases one merged mesh |
| the mirrors' still glass | 16 | 1 | every pane in the world baked into one geometry (none of them ever moves or hides) |
| the figures | up to 21 | 2-4 | one POOL of textures and one set of swept meshes for every herd (below) |
| the doors | one apiece | 1 | an instanced mesh, as the window panes already were |
| the windmill's sail cross | 9 | 2 | the four arms and the axle baked into one wood mesh and one cloth mesh |
| the landmarks | 5-8 each | ~2 each | `mergeAcross` at 400m cells instead of 96 -- they stand further apart than that |

**The figures' pool is the structural one.** A herd used to own its part textures and its own set of detail
buckets, and the world holds a dozen herds -- the wanderers, the villagers, the village's own life, the
guards, the riders, the cart teams, the fishermen, the swimmers, the arena's cast, and the spares combat
parts figures into. Every one of them drew its own buckets. They share ONE pool now: a part's slot is a
global index (which is what the shaders always read), so a herd owns a RANGE of slots and the animals in it,
nothing more. One texture pair, one shell, one set of meshes, three or four draws for every figure in the
world.
  The frame is driven from a single quad that draws nothing: it begins the shell, lets every herd write its
poses (skipped for a herd whose figures have not moved and whose camera has not), then lets every herd hand
over its chains -- that half always runs, because the buckets were cleared at the start of the pass and a
herd that skipped would simply not be drawn -- and ends it.

Measured, same three views: the town centre 131 -> 77, the temple row 131 -> 97, the village 119 -> 102, the
herd's own view 89 -> 69. GPU unchanged at 6.7 ms.

**What is left**, in order: the terrain's visible tiles (9), the landmarks' materials (each pattern is its own
material, so a building is one draw per pattern it uses -- an atlas or a texture array would make them one),
and the props.

## The model audit: what a solid engine finds that an SDF hid

`ref/audit.html` (session scratchpad) poses every species once -- no pictures -- and measures the three faults
that only show when the figures are geometry:

* **FLOATS**: a part whose nearest neighbour's surface is more than a couple of millimetres away. The SDF's
  smooth union closed such gaps and its per-pixel compositing hid the rest; as solids they are a tail or a horn
  hanging in the air. Found and fixed: a smilodon's tail (3.9 cm clear of the rump), a unicorn's horn (3.6 cm
  clear of the skull), a peacock's legs (.7 cm), a hedgehog's nose (.4 cm), a dog's tail (.3 cm).
* **STEPS**: an end-to-end joint where the two girths differ by more than 1.8x. Most are anatomy -- a head IS
  wider than a neck, a mane than the neck under it -- so this is a list to read, not a list to fix; what it
  did prompt was the fillet rule below.
* **STRAIGHT runs**: parts long against their girth with almost no taper, which are paying for cuts they do
  not need.

A plate counts as a neighbour (its three edges are measured), or every spike on a ceratopsian's frill reads as
floating. 56 of the 60-odd species now come back clean, and the rest are the anatomical steps.

**Cuts round a chain follow its GIRTH, not its length.** A horn, an antler or a leg bone is long and thin: the
ring needs few points and the sweep needs few rings, but the LOD bucket was picked by the chain's overall size,
so a 2 cm horn was drawn with the same twenty points round as a body. The distance is now measured in the
chain's own GIRTHS (`SHELL.lod` thresholds 25 / 70), which drops thin parts to the coarse grid at any distance
they are actually seen from.

**A thin part running into a fat one takes half the fat one's blend.** The fillet is a part's OWN blend radius
(a mane's .3 m must not bulge the neck it lies on), but where a neck runs into a head or a tail into a rump,
its own blend is far too small for the step and the joint reads as a shoulder. Where the neighbour is more than
half again as wide, the fillet takes half of the wider blend -- which rounds the step without touching what a
thin part lies on.

**A wing is a membrane, not a flattened ball.** `segmentFor` can only approximate an ellipsoid (a sphere with a
non-uniform `scale`) as a capsule along its longest axis, so an owl's wing -- 4 cm thick in the data -- was
drawn as a 12 cm sausage, and the bird did not read at all. The owl's and the eagle's wings and tails are now
`tri` membranes, which the shell engine draws as thin plates with exact edges. About a dozen other strongly
flattened parts in species.js are candidates for the same treatment.

## Patterns, cloth and fur on the swept surface

The shell engine started with flat fills, and a figure drawn that way loses what the composite engine paints:
a tiger's stripes, a zebra's bands, a leopard's rosettes, the dinosaurs' scales, a coat's fur, and every
garment's cloth -- stripes, checks, weave, braid, pleats, trim and hems.

None of it had to be rewritten. What a pattern wants to know is where a point lies ON the part it belongs to --
how far ALONG the axis, at what ANGLE round it, and how far OUT from it -- which is exactly the vector
`partLocal(point, A, B)` returns, and exactly what a lathe knows about every vertex it makes. So the shell's
fragment shader calls the composite engine's own library on the same numbers: `patternAt` for coats and horns
and bark, `clothAt` for garments and hair, `furAt` over either.

**The fragment fetches the part's texels itself**, by a slot handed down as a flat varying: colours, flags
(pat * 8 + bodyFrame * 4 + edge * 2 + seam, fur at 256, a painted panel at 512), the cloth code and the cut.
That is fewer varyings than carrying them across, and it reads exactly what the SDF reads. Four numbers ride
along with it -- the surface point in world space, its normal, the colour the sweep chose (a chain's gradient,
a mark's iris) and the part's girth there -- plus which face of a shell the point is on (outer wall, lining, or
a cut's flat cap), since cloth shades those differently.

**A cloth pattern laid in the FIGURE's frame** -- a coat over rump, chest, neck and head; a skirt's stripes
round the body -- reads the figure's root, slot `base`, for that frame, as the composite does.

**RELIEF comes back with it**: `clothAt` returns the surface gradient of a pleat, a fold or a hem, and the
normal is tilted by it before the light is applied, so the same numbers that darken the colour also turn the
light. A face MARK is handed a slot of -1 and keeps its own colour: the flags in its texel are iris, pupil,
round and relief, which are not a pattern.

**A pattern is fixed to the SURFACE, and that is a question of frames.** The engine keeps a part's ends in
CAMERA space while the camera is where it is (`PIPE.viewSpace` saves a matrix per part per pixel), so reading
them straight and pairing them with a world-space point mixes two frames -- and the pattern then slides over
the coat as the camera turns, which is exactly what a texture must never do. The ends are brought back to the
world before the local frame is built. The check is two renders of one frozen animal from two angles: the
stripes fall on the same places.

Measured in the village: CPU 8.5 ms, GPU 4.55 ms -- unchanged. The patterns are a few dozen instructions on
fragments the frame was already shading.

**A ring is not a good pattern at a cat's scale.** Leopard rosettes are drawn as rings, and at any honest
distance the ring itself is a pixel or two wide, so the coat reads as speckle rather than as spots. The
giraffe's patches -- filled Voronoi cells -- hold their shape all the way out, and a leopard is the same coat
at a fifth of the scale. Worth remembering when adding any pattern: what survives is the FILLED shape, not the
outline.

**...but a leopard is a yellow cat with dark spots, not a dark cat with yellow veins.** Painting the whole
cell, as the giraffe does, inverts the animal: the tawny survives only as thin lines between the patches. The
spot is the small dark thing ON the coat, so pattern 21 paints only each cell's CORE (cellBorder3 gives the
distance to the border; the paint starts well inside it) at .065 m cells -- and the yellow between them is the
cat's own colour, untouched.

**A torso's ends need their own cuts.** The rings were spread evenly over (cnt + 1) units, half a unit to each
cap -- which on a four-part body left under one ring per cap and the ends came to a cone. A fifth of the cuts
now goes to each cap whatever the chain's length, and a chain of many parts asks for a finer grid even when it
is straight (the demand is the bend plus a share per part). An elephant's rump is a dome again, for 23k more
triangles in the village.

**And a torso's middle needs filling.** The spine's girth is a soft maximum of the two lobes the species
declares; at a power of 6 an elephant still had a wasp waist, because its lobes are far apart and both are
tapering hard by the time they meet. At 3 the overlap fills the way the SDF's own blend filled it, and a single
lobe is untouched either way -- (a^p + 0)^(1/p) is a.

**What hangs on the chest hangs on the ROOT.** The torso's cuts are `pillPart`s, and a pillPart carries the
rotation that aims it, which its children inherit. The chest used to be an ellipsoid with no rotation of its
own, so extras written in the species' own coordinates landed where they were written; through a spine segment
they came out turned -- a tyrannosaur's arms ended up at its throat. Extras naming `front` as their parent now
hang on the rump capsule, whose frame IS the species' frame because it is never aimed.

**A pattern is fixed to the MESH, not to the pose.** The local frame was built from the part's posed ends, so
a swinging leg dragged its stripes through the coat. It now comes from the sweep's own parametrization --
how far along the chain the ring is, and where round it the vertex lies -- which is the same pair of numbers
whatever the animal is doing. Coats laid in the figure's frame are the exception, and are meant to move with
it. The check is two renders of one animal at two times: the stripes sit on the same places on each bone.

**One pixel is one pixel.** Patterns fade out when their cells get smaller than a pixel, and the fade is fed
the pixel's footprint at the surface, in metres. The shell measured it as `length(fwidth(pl))` -- but `fwidth`
is |ddx| + |ddy|, so taking it per component and then the length of the three counts one pixel three or four
times over. Every scale, scute and cloth weave was past its own fade at any distance: a dinosaur came out in
flat paint. It is the step the point itself takes across one pixel, `max(length(dpdx(pw)), length(dpdy(pw)))`,
as the SDF measures it. Nothing else changed and the hides, scutes and weaves all came back at once.

**A tube's third texel is its BEND POINT, not a cut.** The fragment decides between `clothAt` and `patternAt`
by `C.z < -0.5` -- the flag a garment's cut slab carries. A tube's C is a coordinate, and in view space
almost always a large negative one, so every tube went down the garment path and lost its own pattern: no
dinosaur had scales on its tail, no cat had spots on hers. The SDF's own fragment escapes this by accident
(it zeroes C for anything whose second radius is negative, which covers triangles AND tubes); the shell now
does it on purpose.

**And an extra's arc has a pattern too.** `arcChain` takes one and writes it into every link, but the extras
loop -- the path a hydra's necks, a trunk and a dinosaur's arc tails take -- did not pass it on, so those
parts were bare whatever the species declared.

## A run of tubes is one tail

A tube is a spindle with a curve of its own (a quadratic through its bend point) and a girth that tapers
along it, and the chains left them out: a chain span was a straight round cone, and a tube's profile is not
something a straight span can hand over to. An arc chain is a string of them -- a stegosaur's tail is seven
links, a hydra's neck five -- so the tail came out as a string of beads, each one capped, with a step at
every link.

The sweep now walks each span on ITS OWN curve: where the span is a tube it takes that tube's Bezier and its
own tapering radius, and where it is not it takes the straight profile and the joint hand-over as before.
Tubes chain only with each other (`isTube(p) !== isTube(q)` ends a chain), since the two profiles have
nothing to hand over. The chain's caps are its first part's A end and its last part's B end, as for any
chain.

Two details the link tests needed: a tube's END radius is packed into its `r2` with its bulge, and read raw
(a large negative) every gap and step test is answered by nonsense -- hence `endR()`. And a chain of tubes is
not one big curve but several small ones, so it asks for a share of the ring budget per link (.45 radians
each) rather than the 1.4 a lone tube claims.

Measured in the village: GPU 6.2 ms with the tube chains and 6.2 ms without them -- a tail that was seven
shells with fourteen caps is one shell with two, and the rings it saves pay for the rings the curve wants.


## A fall of hair is cut open at the front (2026-09-25)

`clip.back` (people.js, packed by skeleton.js into the cut texel) means: *also* cut away everything more than
that many metres in FRONT of the shell's start, along the FIGURE's own forward. It is what makes long hair a
fall round the back of the head and the shoulders with the face left free. The SDF did that cut; when the
figures became polygons the shell engine kept the slab (`lo`, `hi`, mode) and quietly dropped the front cut,
so every long-haired person has been wearing a veil since -- hair closed over the face down to the chin, an
eye slot to see out of.

The shell sweeps a surface of revolution, so the cut is not a clip: it is the ARC the sweep covers. For a
vertex at `sPos` along the axis at radius `r`, the plane test
`dot(ax, fwd) * sPos + r * m * cos(ang - phi) <= back` (with `m`, `phi` the forward's length and angle in the
shell's own radial frame) is satisfied on an arc centred away from the forward, of half-width `pi - acos(t)`,
`t = (back - along) / (r * m)`. The sweep starts at `phi + acos(t)` and spans the rest, per vertex -- so the
opening narrows and widens correctly down a cone that widens toward the shoulders. `t` clamps to 1 for points
on the axis (full turn) and to -1 for a shell entirely in front of the plane (a closed sliver).

Parts with a slab but no `back` (a hat's crown, a skirt, a sleeve, a boot) take the full turn as before: the
packed code is 0 for them.

## Heads, hands and the figures' proportions (2026-09-25)

Measured against real animals (`ref/prop.html`: withers, torso, head from the posed model) every mammal's head
was a third to three quarters too long -- a dog's was .38 m on a .57 m dog, a wolf's half a metre. It is one
property now, `headScale` on `mammal()`, which shrinks the whole cluster (skull, muzzle, nose, ears, eyes)
ABOUT THE NECK JOINT, so the head stays seated and only its size changes. What hangs on the head keeps its own
size: a horn, a tusk or a fang is moved so its ROOT lands back on the smaller skull (they floated by up to
13 cm otherwise -- an elephant's tusks), and a soft piece that IS the head, like a sheep's fleece cap, says
`headPiece: true` and shrinks with it. The big cats' frame was also a third too short in the body and half
again too deep in the chest (a tiger stands on 50% leg), and the bear stood at 1.45 m with a metre-deep chest.

**Stance and feet, 2026-11-01.** `mammal()` draws the foot by the species' `print`: a `hoof` or `cloven` foot is a flared horn
cone kept level (its round end under the ground, so its tread is flat) where an ellipsoid came out a diamond under a
column; a `paw` is a longer pad, kept level. Legs fold a little at rest (`legs.bend`, by `print` unless given: a hock
behind the hind leg): the bones are that much longer than the reach, `legLen` stays the reach, so the gaits are as they
were. A thigh's top stays inside the flank (a biped's excepted), and a leg a shade off the coat fades into it down the leg
instead of a patch sewn on. Measures now, against zoology (over withers height, before > after): dog body 1.44 > 1.25,
wolf 1.43 > 1.33, cow 1.47 > 1.36, deer 1.40 > 1.30, horse head .37 > .30 (and carried at 45 degrees, not level like a
llama's), big cats' tail .57 > .95, sheep withers .94 > .80 m, giraffe 4.76 > 5.07 m tall; pigs, boars and hippos have
necks. The chain of people (`assets/people/body.json`, shell.js `TRUNK`, `PLAIN_LIMBS`, `PLAIN_FOOT`) was measured against
an anatomical atlas the same day: every figure's trunk has its chest, back and buttocks in profile, every limb its calf and
forearm, and a foot its ball, in the vertex shader -- no more parts or rings than before.

For people, the cranium was cut to the head's HEIGHT: a 24 cm-wide skull, half a head too broad seen from the
front. A head is 23 cm chin to crown but 15 across and 20 deep, and a cross-section here is a circle, so the
sphere is cut between the width and the depth (`hr = .056 h`) and the jaw below it carries the height. And the
hand was a ball on the wrist, which left every arm a tenth of a body short: it is a flattened pill down the
forearm now, .11 of the stature long -- the wrist at .49 h, the fingertips at .38, as they are.

## The pattern slid because the frame was the world's (2026-09-25)

A sweep needs a reference square to the axis to measure the angle round it from, and it took
`cross(worldUp, axis)` -- with a switch to `cross(worldZ, axis)` whenever the axis came within 26 degrees of
vertical, or the cross product would vanish. A hanging arm sits inside that cone and a swinging one leaves it:
so a sleeve's checks JUMPED a quarter turn round the arm mid-stride, and rolled steadily the rest of the time
as the reference turned with the tilting axis. (With the ends kept in camera space, that "world up" is the
camera's, so the frame also turned as you walked round a figure.)

The reference is the FIGURE's own side now -- `cross(up, forward)` from the root part, squared to the axis --
which stays perpendicular to a limb swinging fore and aft, so the pattern does not move on it at all. It only
degenerates where a part runs ALONG the body's side (a horn, a spread wing, an outstretched arm), and there
the figure's forward stands in. Both the chain sweep and the cut shells (a skirt's stripes) use it.

## Shoulders, and what "long necks" really was (2026-09-25)

Measured, the neck showed 4cm of skin between collar and chin, which is what a body shows -- and every person
still read as long-necked. `ref/neck.html` prints the DRAWN silhouette (the widest surface at each height,
every part being a union of spheres) and the reason was plain: from .84 to .91 of the stature the figure was a
column 11 to 15cm wide. The torso's pill ends in a dome, so the body fell from 42cm to 14cm in the last four
centimetres under the chin, and the jaw -- a cone tapering to three quarters of the cranium -- was no wider
than the neck. Everything from the collarbone to the cheek was one stalk.

What was missing is the mass a real pair of shoulders carries BESIDE the neck: `yoke`, a capsule across the top
of the torso in whatever the chest wears (trapezius and collarbones). The body now holds 25-35cm of width right
up to the collar, the narrow part is the handspan of neck it should be, and the shoulder joint the arms hang
from sits at .79 of the stature. The head keeps a jawline of its own by starting the neck UNDER the jaw rather
than inside the skull: head and neck sweep as one lathe (same colour, same direction, ends touching), and with
the neck's top above the chin that lathe doubled back and came out as a funnel with no jaw in it at all.

## One torso, and what a body wears (2026-09-27)

The yoke is gone: the shoulders are the TORSO's own. The torso is three flattened cuts (`chest` shoulders to
armpits, `belly` to the natural waist, `hips` to the hip ring), all `flat` and `spine`, which the shell engine now
chains like an animal's torso lobes -- a flat part sweeps only with other flat torso cuts -- so it is one lathe
through four rings, with a waist. Its ends are `caps` (skeleton.js; composite.js packs them into the third texel's w,
which no shader read before): each cap as tall as its share of the radius and as square as a superellipse exponent,
so the top is a low, squared cap -- the shoulders -- instead of a hemisphere as tall as it is wide (which is why a
second shape across the top was ever needed). The arms hang beside it (their shafts clear of the chest and the hips,
their joint ball tucked under the shoulders' flare, as a deltoid covers the joint). Canon: assets/people/body.json.

WHAT A PART WEARS (clothes.js, docs/clothes.md) is `dress`: layers of sheet, outermost first, six static texels
each in pseudo-slots after the figure's parts (composite.js `packDress`: where the layer lies along the part and
round it, its four colours, its fabric and repeat, its thickness, pleats, wear and dags, a band's width, a neckline
or a window). The vertex stage lifts a dressed part's surface by every layer over the point, and hands the ring's OWN
part to the fragment through a FLAT varying -- a triangle takes its first vertex's, so a joint's strip belongs to one
part -- and the fragment finds the point on that part geometrically (along its axis, round it from the figure's
front), picks the outermost layer covering it and mixes its colours by the fabric's slot weights (fabric.js: one
texture ARRAY, a layer per fabric, sampled with the seamless gradient of the angle). A STANDING part (a skirt, a cloak)
is cloth only where a layer covers it: elsewhere the fragment discards -- its openings are holes.

A cut shell (a garment standing off the body) may be squashed front to back (`clip.squash`, the third texel's w)
and gets its true normals now (the cone's lean, a sphere's over a rounded end). Its rings are laid BY NUMBER --
ring 0 the low cut's rim, then the outer surface, one ring for the high rim, the inner surface back -- because the
grid's ring count is now in the geometry (position.z). Laid out by fractions of u, the high rim's inner end fell
between two rings at every grid the figures use: every skirt was an open tube at its hem and a seated lap ended in
a hole. The inner rings lie at the OUTER ones' heights, in reverse (2026-10-30: on an even grid the lining had one
ring fewer; its spare ring now lies on the low end), and each of their quads is split across the other diagonal
(shellGrid), so both walls fold alike: where the drape turns sharply -- a mantle's tent over a forearm -- the lining
had come out through the cloth, a dark diamond, by half the turn's height. `clip.lid` (mode 3) closes a garment's near cut too (a skirt's waistband over the gap between a round skirt
and a flat torso). The FAR cut is an edge, not a lid -- a skirt's hem, a cloak's, a sleeve's mouth, a fall of hair end
in their own thickness and stay open -- unless the cut is solid (mode 2: a hat's crown) or a thin slab (a brim).

## A figure the pool was still drawing (2026-09-25)

Two ways to leave a copy of yourself standing in the field, both from the same change: since the figures share
ONE pool with one driver, a herd is drawn because it is on the pool's list -- not because its mesh is in the
scene, and not because anyone is still updating it.

- **Crouch.** `updateSelf` hides the player's own body and returns without updating its herd. `hidden` was only
  read inside `update()` (where it sets `_off`), so nothing ever told the pool: it went on posing and drawing
  the body where it last stood. `poseInto` and `pushChains` read `hidden` directly now.
- **Drawing a bow.** The player's body is rebuilt when its pose kind changes (walk -> draw -> walk), and the
  old one was disposed of with `scene.remove(herd.mesh)` -- which stopped nothing. Every shot left a frozen
  archer behind and leaked its slots. `herd.dispose()` takes its figures off the pool's list, hands the slots
  back (`P.take`/`P.give`, a free list with merging) and removes its Group -- carrying the pool's own group to
  a surviving herd if it happened to hang there. Peers who leave and duplicates that fall off the end of the
  list (Shift+N keeps ten) dispose the same way.

`ref/clone.html` drives it: crouch, stand, then eight arrows. Herds 13 and pool slots 15854 throughout, one
figure fewer drawn while crouched.

## Empty instanced pools are not drawn (2026-10-23)

three's WebGPU renderer walks every visible object through its render list -- bindings, node updates, the pipeline --
before it finds an InstancedMesh has `count` 0 and skips the draw. The world keeps ~170 such pools (a mesh head per
face variant, a tool per kind and material, the jewels, the manes), almost all empty in any one frame: that walk was
~3 ms of a 13 ms frame. `bounds.js setCount(mesh, n)` sets the count and hides the pool while it is 0 (and uploads the
matrices only when there are some); heads.js, tools.js, jewels.js, manes.js and the snowballs use it. Measured headless:
frame median 13.4 -> 10.3 ms. Any new instanced pool should go through it.

## Global values in shaders belong in the RENDER group (2026-10-23)

A `uniform(...).onRenderUpdate(...)` left in the default OBJECT group is written once per render, but each object
(each terrain tile, each mesh sharing a building material) has its own copy of that group's buffer -- only the first
object drawn got the new value; the rest kept a stale one. Seen as snow whitening some terrain tiles and not others
(and it is why the abandoned dew glint "read 0 in GroundMaterial"). Every such global value -- the snow, the frost
(grass.js GROUND_SNOW), the wet, the harvest, the wind clock, the mask mode, the outline/quads switches -- is now
`.setGroup(renderGroup)`: written once a render, read by every object. Any new global uniform should be too.

## One tile array, batched pools: fewer objects for three (2026-10-23)

In the market's view the frame's CPU was 7.2 ms headless, 4.1 ms of it three submitting 255 draws (about 16 us a
draw here; a browser with a dearer WebGPU path showed 17.8 ms of CPU at 301 draws). The draws were mostly many small
objects that differed only in a texture or a shape: 159 materials among 249 objects, 135 of them used once.

- **Finish tiles in one texture array** (archmat.js, `?tilearray=0` for the old way). Every finish tile is a layer of one
  512x512 DataArrayTexture (repeat and mipmaps per layer, as fabric.js keeps the cloths); a finish -- tile and scale --
  is a texel of a small float table, its SLOT, and a finished surface carries its slot per vertex (`aSlot`, set by
  `finishMaterial(r, side, open, geo)`, which now needs the geometry). So every pattern shares the same few materials
  (front or both sides x weathered or dry x open air: 6 in the medieval town, from 81), and merge.js joins a
  building's walls, roofs, timbers and furniture into one mesh. A tile's canvas is dropped once copied in (kept when
  pregen records); the array grows 16 layers at a time (the medieval town: 111 tiles, 112 layers, ~150 MB on the GPU
  with mipmaps, ~130 MB before). No bigger than the device allows (2026-11-25): WebGPU's default is 256 layers and the modern
  town needs 272 -- the array failed to be made and every frame with it, a blank screen -- so index.html asks for the
  adapter's own maximum (up to 2048: `requiredLimits.maxTextureArrayLayers`) and tells archmat.js (`setTileLayers`);
  past it a tile borrows layer 0, with a warning, instead of breaking the frame. 272 layers are ~360 MB on the GPU.
  ON THE GPU ONLY (2026-11-25): three uploads an array's layers from one CPU copy of the whole array, so that copy
  (`TA.data`, 208-310 MB) was held all game, and each growth by 16 layers made a new one and sent all of it up again.
  Now, with the renderer known (`setTileLayers(n, renderer)`), the texture is made with no data (`source.dataReady =
  false`; `renderer.initTexture` makes it on the GPU), each layer is written in as it is drawn (`queue.writeTexture`,
  through one scratch layer), a growth (32 layers) copies the layers GPU to GPU (`copyTextureToTexture`), and the
  mipmaps are made once a batch, in a microtask after the job that drew the layers. While code/build/pregen.py records,
  or without a renderer, the CPU copy as before. The picture is the same to within resampling (narrow tiles stretched to the square
  layer and back: mean difference 1.4 of 765 in the market view). Pregen keys are untouched (they hash geometry and
  tiles, not materials).
- **Batched pools** (batchpool.js, three's BatchedMesh): many shapes of one material as one object -- the tools in
  hands (one pool per material: with the tile array, a draw or two for every tool in view), the faces (one pool),
  the meadow's flowers (every kind and colouring in one pool, each flower culled on its own; they were twenty-odd
  instanced meshes drawn every frame wherever you looked, `frustumCulled` off). BatchedMesh draws each copy with a
  cheap draw inside one render object, so it is for tens or hundreds of copies, not thousands.
  GROWING BUILDS A NEW ONE (2026-10-23, user: "all people lost heads, the heads all in one place"): three's own resizing
  (setInstanceCount, setGeometrySize) left the WebGPU draw on what it had before -- after the first growth it drew the
  copies of then, where they were then, and nothing added since (a test: 10 boxes, then 20, 40, 140 placed -- 11 drawn,
  frozen). So a pool that must grow makes a fresh BatchedMesh of twice the room, adds every shape and copy again in the
  same order (the same ids) and takes the old one's place; checked the same way: every copy in place at 20, 40 and 140,
  and hidden again at 30. (The tools in hands share the pool: they froze the same way.)
- **Butterflies** are culled per species by a sphere round its fliers (they were 13 meshes drawn every frame).

Measured headless at the market, CPU per frame: 7.16 -> 5.21 ms; three's submit 4.09 -> 2.29 ms; objects walked
249 -> ~130. (three's `drawCalls` still counts each batched copy, so it fell less: 255 -> 152.)


## Animals: wedge heads, wool, ears (2026-10-24)

- **A muzzle of two ends** (`mammals.js`): `muzzle: [ax, ay, az, bx, by, bz, rA, rB]` is a TAPERED pill from inside
  the skull to the nose, where the old ellipsoid became a capsule -- a box on the head. The horse's head is one now
  (frames/horse.json `_proportions`: the trunk shorter and shallower, the neck deep at the chest, full thighs, round
  hooves, a tail widening as its hair falls), and the cow's (with an udder and teats `"when": "grown"` -- `species.js
  makeYoung` builds the young with `grown` false).
- **FLEECE** (`fleece`: the ids of the pieces it covers -- the sheep frame's trunk, neck and cap; stat bit 512): the
  shell's vertices heaped out by a field of blobs fixed in the animal's root frame (`shell.js FLEECE.size`, `amp`), and
  in the fragment the small locks' crevices darkened (`lock`, `crease`; faded where finer than a pixel).
- **Ears flick** (`anim.flick`: that power of the sine's crest -- a quick twitch now and then), and the idle parts (head,
  ears, tail) run each animal on its own beat (`an.idx`): a herd no longer looked about in step.
- **A gait's rock** (2026-11-06, `gaits.walk.roll` / `.pitch`, radians, `rollPh` / `pitchPh`: skeleton.js): the root
  rocked once a stride, fading with it -- a badger's rolling waddle side to side; a bounding weasel's body tipping nose
  up as its forefeet leave the ground and down as they land. **FLEX** (`flex`: degrees, `flexPh`; mammals.js): the two
  spine cuts behind the chest tip nose-down together once a stride, so the back between rump and chest humps up as the
  hind feet come up to the fore and lies out again (the shapes on `body2`/`body3` ride them). **UPRIGHT** (`upright`:
  { deg, fold }; `an.upright` 0..1 eased toward `an.uprightT`): standing up on the hind legs -- the body part tipped nose
  up about the hind hips, the hind feet's targets turned back so they stay on the ground (legPose `tip`), the forelegs
  drawn up off the ground, the paws hanging below the chest (`draw`, then turned like the hind feet), the tail laid back; the root's frame untouched, so the feet stay level. A weasel
  stopping does it half the time, its head nodded down to look ahead (index.html). And a rig leg's `ankle` (mammals.js,
  default .02 m) sets the ankle joint's height over the foot -- a weasel's is a few millimetres.
- **Heads nod with the step** (`walkNod` degrees, a necked mammal 4 by default, the horse frame 7; skeleton.js
  `stepNod` into the neck's nod): twice a stride, fading as the walker stops, halved at a run.
- **Soiled hems** (shell.js `SOIL`): a long pleated piece (a skirt sweeping the street) darker and browner along its
  lowest hand's breadth, the line ragged.
- **Coats** (a species asset's `coats`: colour tables over its own, with an optional `name` and the `params` they change;
  `species.js coatDef(species, k)`, built once each; creatures.js `dressed`, docs/assets.md "Coats and variants"):
  the stables' horses -- every other coat from a start the town's seed picks -- and since 2026-11-06 the riders' and
  the loose horses too, each in a coat of its own out of fourteen: bay, chestnut, black, grey, dun, dark bay, palomino,
  buckskin, flaxen chestnut; with white socks (`pastern`: the fetlock and pastern) or stockings (`sock`: the leg from the
  knee down), a blaze (`"blaze": true`, a white plate down the face); dapple grey, piebald and appaloosa, their body's
  shapes patterned by a gated `pat` (mottle, piebald, dots). The shepherd's flock has a black sheep and a cream one, the
  pigs pink, ginger or black, the dog a black sheepdog; the house cats their eight coats (cat.json, once mammals.js
  CAT_COATS; the plain ones `"tabby": false`).
- **A horse's mane of locks** (manes.js `arc`: a CREST along the top of the neck instead of a ring round it -- the
  lattice open at its edges; frames/horse.json mane an ellipsoid with `thorns`): locks from the withers to the poll,
  swept back and up, a little to the side, varied -- in each coat's mane colour. It was a pill mostly inside the neck
  (a dark wedge at the poll). The game draws thorn manes, and (since 2026-11-04) the menagerie bench too (`?nomane`: not).
- **The fox's brush** (fox.json tail widening .065 -> .1 and a white tip; mammals.js arcChain `tuftOut`: the tuft set past
  the tail's end, not buried in a wide one).

## Animals: faces, facets, eyes in their sockets (2026-11-04)

Measured against a stylised low-poly lion (flat triangles, a mane framing the face, a muzzle with a pale chin, eyes set
in under a brow, heavy legs on real paws) -- without more triangles near by:
- **Eyes on the head, not beside it** (shell.js chain sweep, face marks): a mark used to stand on the parent's SPHERE,
  lifted by a quarter of its blend radius -- 2 cm off a skull drawn smaller than its sphere, or between the coarse rings
  of a lone ball. The plate is now projected onto the parent's drawn surface (its capsule plus the bulge its blends
  with its neighbours add) and climbs out of any neighbour it ends up inside (a brow, a cheek). A lone ball (a skull, a
  hen's head) spends all its rings on its two caps by latitude, where half went to a zero-length span.
- **Faces** (mammals.js `faceParts`, `headForm` on the species or its frame: cat, canid, horse, cervid, bovid, cattle, bear, pig, rodent,
  reptile, dragon; plain by default, `false` none): a brow over the eyes (across the forehead for eyes in front, a short
  ridge over each for eyes on the sides of the head), cheekbones, a jaw line in the `chin` colour, a nose bridge
  (`bridge` colour) and a cat's whisker pads (`pads`) -- pills sunk into the skull so only their ridges stand out. They are
  `detail` parts: shell.js leaves them out past `SHELL.detail` (250) times their own girth.
- **Ears are plates** (a pointed ear: a thick round-rimmed triangle facing forward and out, with its hollow in `earIn`,
  else the ear darkened); round ears (a bear's) stay stubs; `earPlate: false` keeps the cones.
- **Faceted** (stat bit 16384 on a non-stone part; mammals.js and parts-kind creatures by default, `facet: false` not):
  shellShade mixes the triangle's own plane into the normal (`FACET.mix` .8, `?facet=`), and push() treats a faceted
  chain as `FACET.coarse` (2) times further away -- broad planes are the look, and what that saves on the body pays
  for the face. Measured over all 71 species (menagerie, one at a time, 6 / 20 / 60 m): 434k / 232k / 163k triangles
  before, 336k / 191k / 151k after -- near, most draw fewer (lion 5464 > 4152, bear 7328 > 4320); far, a mammal with a
  face about 10% more (lion 1484 > 1624: the extra chains), the worst the house cat (+29% near, +14% far).
- **Eyes find what they sit under**: a creature's eye (a faceted parent) climbs out of its OWN nearest parts, not its
  head's first three neighbours (which on a head with a brow, cheeks and a jaw are those, and missed the neck a pig's
  small head half sinks into); a person's keeps its head's.
- **Bodies**: a `waist` (mammals.js: the spine tucked up and in between chest and haunch -- cats .12-.14, canids .1-.12,
  deer .1), a big cat's heavy fore leg (`legs.shoulder`, the fore counterpart of `thigh`) and bigger paws
  (frames/cat.json), the lion's mane larger, darker and round the face, its muzzle tan with a pale chin.
- **Second round** (after review against the reference):
  - *Manes of lumps* (manes.js `tufts`): instead of a sleeve of spikes (it read as a porcupine), a dozen or two big
    faceted masses -- icosahedra (20 flat faces) stretched along their lock's fall, a little turned, each its own size
    and a shade apart (`tone`), no fibre sheen -- in rings: `tufts: [[along, count, size, from?, to?], ...]` (an arc
    for a crest or the chest), `shape` [long, wide, thick], `sink`. Lion and manticore: 20 lumps (a ruff of six round
    the back of the head framing the face, two rings down the neck, three down the chest); the horse: 16 flat locks in
    pairs along its crest. 400 / 320 triangles, one instanced mesh per kind (the lion's spikes were ~450).
  - *Heads by family from the front*: a horse's skull smaller and its muzzle a long wedge from inside it (narrow
    jowls: `horse` cheeks), a deer the same (`cervid`, its muzzle a tapered pill now); cattle (`cattle`: cow, ox) a
    box -- a `poll` pill across the top of the face squares the skull's upper corners, broad muzzle `pads`.
  - *Crisper facets*: `FACET.mix` 1 (the plane's own normal), and `FACET.contrast` (2.2, `?facetcontrast=`): a plane's
    light is pushed that many times away from the smooth shape's under it -- the world's ambient (.62) left the planes
    only a few percent apart; the coat's strand noise is 70% off a faceted hide (`FACET.fur`), it blurred them.
  - *Shoulders and haunches*: `legs.shoulder` 1.2-1.25 on horse, cow, wolf and deer (wolf and deer `thigh` 1.45).
  - Triangles (shell, 6 / 20 / 60 m): lion 4152 / 2160 / 1624, horse 3936 / 1964 / 1484, cow 3640 / 1976 / 1764,
    wolf 2432 / 1736 / 1568 (before this work: 5464 / 2236 / 1484, 4840 / 1940 / 1344, 4824 / 2528 / 1808,
    3640 / 1584 / 1428).
- Test it: menagerie.html `?only=lion,horse` (`?facet=0`: smooth, `?nomane`).

### The hen (assets/creatures/birds/chicken.json, 2026-10-24)
The hen was separate faceted balls (body, head, tail fan) with no blend and the classic border band, and from across
the yard they read as stones. It is still a `parts` creature, now drawn as one blended figure. Every part has
`edge: 0` (only the outer outline) and a smooth-union `k`. The body is a `tube`: low and round in front, rising to the
back, with a breast sphere blended into it. A tube tail rises up and back, and the folded wings are flattened spheres.
A part with id `neck` (a tube from its root) makes the rig nod the neck and the head together about the neck's root,
so a peck bends the neck and is no longer a head swinging loose. The comb is four small beads; there are wattles,
ear lobes, eyes (face marks), legs and a toe forward and back on each. Colours come from its `colors` table (`@body`,
`@breast`, `@wing`, `@tail`, `@head`, `@comb`, `@lobe`, `@beak`, `@leg`), and `coats` gives brown, white, buff and
black. Six entries are spread so that both of coatDef's every-other picks mix them.
The ROOSTER is the chicken's `rooster` variant. The asset declares `variants.rooster` as params plus colours, and
species.js `variantDef(species, name)` builds it once under that name. The parts written `"when": "rooster"` add a
tall comb of five beads, long wattles and three sickle feathers (tubes) arching up and over off the tail, in a cock's
colours: golden hackles, red-brown body, dark breast, green-black tail. One struts among the hens in the hen yard
(index.html, after the hens), where the crow at dawn already came from.

### Shell buckets start full-sized (2026-10-24)
A shell bucket (shell.js, one per LOD × length class) that GROWS after its first draw still draws only its old room.
Found with a hedgehog of 137 chains in a near bucket grown from 64 to 256: `herd.stats().shell` (now with `room` and
`want`) listed all 137, but only the first 64 were drawn, and reversing the part order flipped which half showed.
Disposing the geometry did not help, nor did giving the bucket a new grid as setDetail does, nor flagging the shared
shell material for a rebuild (`needsUpdate`), nor a brand-new Mesh for the bucket -- so it is not three's binding or
caching. Nor is it the fill: the CPU arrays hold every chain after the growth and three uploads them (versions move,
ranges clear), and full uploads every frame (`DynamicDrawUsage`) changed nothing. Found on the way: three's compiled material holds
the attribute OBJECTS it was built with, and a geometry's dispose frees their GPU buffers only the first time (its
listener is registered once) -- keeping the same attribute objects with bigger arrays on a fresh grid removed the GPU
validation errors that otherwise follow, yet still only the old room was drawn. More remains; a bucket born with the
room draws everything. The cause is not found. Every bucket now starts with `SHELL_ROOM` = 4096 chains (16 bytes ×
4 slots a chain, nine buckets: about 2.4 MB). A frame draws and uploads only the listed prefix, and an A/B of GPU time
on one world showed no difference. A bucket that grows BEFORE its first draw, as the far ones do at startup, was
always fine: a market view A/B'd at 64 against 4096 was identical pixel for pixel. What it hit is a bucket overflowing
later, when many chains come close (the hedgehog's quills; a crowd walking up to you could too). A bucket still grows
past 4096, and would then show the bug -- it says so in the console (`shell: a bucket ... grew past`); none does in a
whole town.

## Asking the ground its height (2026-11-01)

`naturalH` walked every flat zone (one per building plot) on each height query, though a zone only reaches 20 m past its
rectangle. On the medieval world that was 4% of the main thread in play and most of what the terrain worker does at
load. Zones are now found through a 64 m grid (`indexZones`, ground.js; it follows `flatZones.length`, because the list
grows while the town is laid out): 445k queries went from 2,189 ms to 60 ms, with the heights hash-identical. A zone
whose position or size is changed in place would leave the grid stale; nothing does that today.

## What the leaves cost (2026-11-01)

Facing a wood from inside the medieval world, `__dbg.bench()` put the 64k leaf cards at 17-22 ms of about 31 ms of GPU work
(bench figures with other jobs running on the machine: compare them with each other, not with the HUD). It is nearly all
fill: a quarter of the pixels took it from 20.4 ms to 3.5 ms, half the cards only to 15.7 ms, because the nearest bushes
cover the screen several times over. So thinning far crowns would buy little. The cloud shadow moved from the pixel to the
card's corners (about 10%, A/B on two runs each; no visible change, a cloud's edge is far wider than a card). The rest of the
card's light went the same way (2026-11-02: `leafLit`, `leafThrough`; a card is flat, so it's the same all over it): about 0.7 ms,
15 paired runs on a quiet machine, 12 in its favour; the picture's mean colour within 0.1 of 255.

Tried and not kept, same day. A depth pre-pass (the cut-out alone, then the colour with the depth test): 1-2 ms at most, in runs
too noisy to say better, and it changes the picture, whichever way it's done: crowns go pale and speckled, because an edge that is
now the only leaf left in its sample shows the sky or the ground, not the darker leaves behind it. Dropping `transparent` alone
pales them the same way. Thinning crowns past 60 m (half the cards fade, the others grow a quarter): no gain (-0.02 ms) facing a
wood, as the figures above said. Cutting each card to an octagon round its leaves (59-78% of the quad for the leaf styles): no
gain either (-0.31 ms, 15 paired runs, 4 in its favour): an empty pixel is cheap, and 6 triangles a card pay back what it saves.
Less MSAA is what's left, and that's a visible trade: not done.

## Sculpted bodies: a field, meshed and skinned (2026-11-04)

The hedgehog showed what the shell engine cannot do for a small, round, close-up animal: each part a chain of its own
rings, so a thin part beside a fat one was a step in the surface and the density jumped from piece to piece; and a face
mark stood on its parent's sphere, which is not where the blended head's surface is -- the eyes floated beside the
face. A `"kind": "sculpt"` creature is not parts at all.

- **The definition** (bodyspec.js, data only): its parts are all BONES (`bone: true`: posed by skeleton.js like any
  rig -- the walk, IK legs, the head's idle turn -- never drawn by the composite), and `def.sculpted` is the shape: blended
  primitives on those bones, the eyes, the coat, the budgets. Legs make their own shapes (round cones hip-knee-ankle,
  an ellipsoid foot) on the straight bone chain, so the rest frames are pure translations.
- **The field** (sculpt.js): signed distances blended by smooth minimum (`k`) or carved (`op: "sub"`) -- or only painted (`op: "paint"`: no shape at all, the surface inside it takes its colour, `kc` either side of its edge; after everything else), each primitive
  carrying an attribute vector blended exactly as the distance is: colour, wetness, fibres, the coat's mask, and a
  weight of one on its bone. Where the head melts into the body the bone weights do too, so the neck bends instead of
  tearing.
- **The mesh**: surface nets on a `cell` grid (evaluated in a narrow band: a coarse pass every 4 cells, the fine one only
  near the surface -- 3x faster, the same faces), then quadric-error simplification to `tris[0]` and from that to
  `tris[1]` (never flipping a face, never leaving a sliver, never joining two sheets), every vertex put back on the
  surface with the gradient for its normal and the field's attributes, its four heaviest bones its skin.
- **Seated shapes and eyes**: an eye is found by marching from inside the head toward `at` until the field crosses
  zero; a socket is carved round that point (its hollow in the `lid` colour) and a real eyeball set `sink` of its radius
  into it. A shape with `seat` (an ear) is moved the same way onto the surface the unseated shapes make. Neither can float
  or be buried, whatever the blends did to the head.
- **The coat**: quills sown on the FINE mesh (the true surface, before simplification) by dart throwing -- blue noise, a
  gap apart -- where the coat attribute is over `hold` and the skirt rule allows; four vertices each (three root corners
  and the tip, smooth-shaded), skinned with their root's weights, so they ride the body and the head exactly where they
  stand. The far mesh has its own sparser, thicker coat (bodymesh.js COAT_FAR).
  A shape's `coat` may be a NUMBER instead of `true`: the attribute's value, and over 1 the quills sown there grow that
  many times longer (2026-11-06: the porcupine's -- 1 its back, 1.3 the bristle crest on its head and neck, 1.5 the fan
  over its rump). `coat.bands: [[f, colour], ...]` bands each quill SHARPLY: at each fraction f of its length a doubled
  ring (the two coincident, one the colour below and one the colour above), so the colour steps there instead of
  fading; the root takes `base`, the tip vertex the last band's colour -- 3 sides x (bands + 1) sections x 2 + 3
  triangles a quill (21 for three bands; plain ones 3).
  Two more (2026-11-06, the porcupine's 2nd pass): `coat.fan` -- where the attribute is over `coat.fanAt` (default 1)
  each quill's `lean` drops by `fan` x the excess (floor .05), so the quills there stand up off the skin while the rest
  lie swept back (a rump's raised FAN over a coat lying 25-40 degrees to the skin); `coat.sparse` -- that share of the
  darts thrown on a vertical side dropped, scaled by how far the normal is off the vertical (`1 - max(0, n.y)`), so the
  coat is densest on the back and thins down the flanks.
- **Drawing** (bodies.js): built once per species (hedgehog: ~2 s in the browser, logged), each animal a SkinnedMesh over
  the shared geometry; three's skinning reads `skeleton.boneMatrices`, which place() writes straight from the frames
  skeleton.js keeps for such an animal (`an._bm`): bone j = W_j * S(f) * T(-rest_j), f the animal's size against the
  definition's. Past `mesh.far` the far geometry, a few dozen pixels across the very far one, under a few pixels none ("A herd at a distance", below). Material: heads.js faceMaterial with the manes' softer sheen.
  Callers: index.html, menagerie.html, assets.html (`createBodies(scene)`, `bodies.place(herds, camera.position, camera)` -- the camera for the pixel sizes; without it a 45-degree, 800-pixel view is assumed).

### Every other creature, converted (2026-11-04)

The hedgehog was so much better than the shells that every animal is now drawn this way, without rewriting any
definition: **bodyspec.js `sculptOf(def)`** turns a creature of parts into a sculpted body when it joins a herd
(composite.js herd.add). The parts stay exactly as they were, as BONES: the walk, the IK legs, the wings' beat, the
tails, the head's turn, riders, shadows and culling all read them as before, but the composite draws none of them.
Each part's SHAPE, in the rest pose, goes into the field instead:

- a capsule or cone becomes a round cone between its ends; a scaled sphere becomes a true ellipsoid in its frame; a
  tube becomes a spline of round cones through its Bezier (its radius eased and bulged); a triangle becomes a slab as
  thick as its rounding; a face mark (`dot`) becomes an eye found on its parent's blended surface, with its iris and
  pupil as rings on the eyeball (round, slit or bar);
- the blend is the part's own `k`, but never more than most of its radius, because a big blend melted small parts
  away. The PAINT blends at a third of that (sculpt.js `kc`: the first `sharp` attributes), so a muzzle's white keeps its
  edge on a smoothly blended head while the bone weights still fade softly across the joint;
- the grid is sized for about 32k faces of surface (`CONVERT.faces`, at most 6M cells). Whatever is thinner than
  0.8 cell (a claw, a whisker, an ear's plate, a wing's membrane) becomes explicit geometry on its bone (`details`:
  a six-sided smooth lathe, a two-sided plate, a small ball), so it is not lost between samples;
- the near budget is 1000 + 22 per shape (1600-3200 triangles), the far budget a third of that; the far LOD starts at
  14 half-lengths of the animal (at least 4 m);
- `fleece` heaps its shape in lumps (sculpt.js `lumps`: cellular displacement) -- `true` sizes them by the shape's
  thickness (`CONVERT.lumps`), `{amp, size}` (metres) sets them: small and sharp, a fringe of fine hair tips (a skunk's tail).

The rest frames carry rotation and scale, so the skin is the general form: bone j = W_j * S(f) * RestInv_j.

**Colour boundaries** survive simplification: before the QEM pass, every nets vertex whose paint differs from a
neighbour's gets a point quadric (sculpt.js `anchor`, weight `PAINT_ANCHOR` x contrast x cell area) that holds it in
place. The edge of a muzzle, a sock or a belly stays in the vertices, and the coarsening happens between them.
Without it, a 2k-triangle tiger's face was a pink-white smear.

**The face kept finer** (`sculpt.mesh.focus`, 2026-11-05): `{ boneId: factor }`, which applies to that bone and every bone
below it (a head's jaw, ears and nose). A deeper name overrides its ancestor's. The factor is blended by each vertex's
bone weights, so the density changes as softly as the joint does. It acts in two ways:
- the vertex's quadric weighs `factor`× more (sculpt.js `scale`);
- on the near LOD only, no collapse may leave an edge there longer than `FOCUS_EDGE` (6) × cell / √factor (sculpt.js
  `maxEdge`, the lesser of an edge's two ends). A refused collapse stays, so the budget can be overrun slightly; the
  scorpion overruns by 3%.

QEM on its own spans a gently curved cheek with a few long, flat triangles. Shading follows the field's normals, so the
inside looks smooth, but the silhouette is drawn in straight segments: the "faceted heads" reviews kept flagging. On a
6.5k fox the longest head edge went from 65 mm to 22 mm, at the same total. The default is `{ head: 4 }` for every
converted body (bodyspec.js `CONVERT.focus`); `{}` turns it off. The paint anchors and the focus read one shared
evaluation of the field at the fine vertices, so build time is unchanged.

**Mirror-symmetric bodies, meshed as a half** (2026-11-08, sculpt.js `mirrorOf`, `surfaceNets(..., { half })`,
`mirrorMesh`): x is forward, y up, z across, so an animal is its own mirror image in z = 0. A whole mesh simplified
greedily is NOT symmetric even when its field is -- a collapse on one flank comes before its twin on the other, and a
coarse budget cuts the two sides differently (the orangutan's trunk, 68 faces, visibly lopsided). A symmetric body is
now meshed as its +z half and reflected:
- **detection, from the primitives** (`mirrorOf(F, cell)`): every shape has a twin -- the same primitive reflected,
  within 2% of a cell -- or is its own (on the plane: an ellipsoid whose axes the reflection only re-signs, a cone or a
  tube whose ends it swaps). A sampled test cannot do it: the ORDER of blending makes the field itself differ slightly
  (smin(smin(belly, left leg), right leg) is not smin(smin(belly, right), left) where both reach the belly: the dolphin's
  flukes differ by .7 cell) -- as much as a deliberate one-sided mane does. Shapes with `lumps` (a fleece's noise) are not
  mirrored. 117 of 154 creatures pass; the rest really are one-sided (the horses' mane, the walrus's bosses, the
  narwhal's tusk side and bumps, stegosaurus's alternating plates, the snakes' and the serpent dragons' S-curves, the
  owls' streaks, the fleeces). `mesh.symmetric: true | false` says outright (bodymesh.js; for the sculpt overlay
  bodyspec.js `sculptOf` must pass the key through -- it copies only cell/tris/far/anchor/focus);
- **the half grid**: samples at z = +-cell/2, +-3cell/2 ..., the layer at -cell/2 a copy of +cell/2, so no grid edge
  crosses the plane, every face lies on the +z side and the middle layer's vertices are EXACTLY on it (z = 0, `mid`):
  half the field's evaluations;
- **the half simplified to half the budget** with the midline held: a collapse with a midline vertex lands on the plane
  (a 2x2 quadric solve there), two midline vertices join only along the boundary they draw, no face may come to lie flat
  in the plane, nothing crosses it, and a midline vertex's cost counts twice (its quadric in the whole mesh is its
  half's and its twin's) -- so the budget is spent as the whole mesh would spend it. Anchors and focus are each
  computed for both sides (the attributes read at the half's vertices and at their reflections) and the larger kept, so
  a one-sided paint boundary is held on the half too;
- **reflected** (`mirrorMesh`): the off-plane vertices doubled with z negated, the midline's shared (no crack can open),
  the reflected faces wound the other way; `finish` places each pair once and reflects it (the midline's normal kept
  in the plane) but reads every vertex's ATTRIBUTES where it really is: the left leg's bones on the left, a zebra's
  stripes and the mottle not mirrored. The coat is sown on the reflected fine mesh (its quills are not mirrored either).
Measured (Node, one build each, ms before -> after): tiger 9840 -> 6030, zebra 2320 -> 1070, dolphin 14980 -> 9840,
plesiosaurus 24980 -> 15140, orangutan 16520 -> 10840 (with its old budget); horse, walrus, narwhal unchanged
(one-sided). Output: the largest distance from a reflected vertex to its nearest vertex 0 (before 9-12 mm), no open
edge, no face turned over.

**Half-drawn on the GPU** (2026-11-08, bodyhalf.js; bodies.js `?halfdraw=1`, OFF by default -- measured not worth it,
below). A mirrored LOD says where its half is (buildBody: `L.half = { n, t, twin }` -- its first n vertices, the
midline's among them, and first t triangles; the rest of its surface their reflections). `halfOf` keeps the half and
the extras (eyes, details, coat) and drops the reflections; bodies.js draws it twice over the SAME buffers: once as it
is, once as a second SkinnedMesh on the same skeleton whose world AND bind matrices are M = diag(1, 1, -1) -- three
skins M^-1 (sum w B) M v and places it by M, so the vertex lands at sum w B (M v), the reflection skinned by the bones
its own `skinIndex` names: each bone's TWIN (found from the mesh: a half vertex's bones against its reflection's, by
weight; a bone with no twin is its own -- the rigs' `cheeks`, `pads` carry both sides). The legs stay independent (a
walk swings one foreleg forward and the other back, flight beats both wings). A negative-determinant world matrix makes
three's WebGPU pipeline flip the front face, and the normals come out of the same matrices reflected: nothing inside
out. The MIDLINE is drawn by both and must land on the same spot to the bit: its weights are made symmetric (a bone and
its twin the mean of the two, a pair kept whole in the four slots) and the reflected draw takes the same slots in the
same order, so both sums are the same arithmetic. Its own colour (the mottle where the reflection really is) and
skinIndex are the reflected draw's only buffers (padded over the extras: three's CPU skinning -- a box, a pick ray --
reads every vertex the position has); its PATTERNS are the near side's coordinates with the across axis turned over
(the material's `FLIP`): every frame bodymesh.js lays has its twin's reflected as (Mu, Mv, -Mw), so the far side's
stripes are its own, not a mirror copy. Checked: tiger and zebra rendered still with it on and off differ only where
the idle head and tail moved between the shots; walking (tiger, zebra) and flying (eagle, manticore), no seam along the
back or the belly. Measured -- why it is off:
- memory: over all 154 creatures the vertex+index bytes go 270 -> 258.5 MB (4.2%; 6% over the 117 symmetric ones):
  a tiger 1.67 -> 1.23 MB, a leopard 1.39 -> 1.07, but a zebra, a manticore 0% (their coat and membranes are most of
  the vertices and are not halved) and the feathered birds WORSE (eagle 2.68 -> 2.91 MB: the reflected draw's colour
  and bones padded over the feathers). The 37 one-sided bodies (horse, elephant, lion, cow...) gain nothing;
- time: every symmetric animal is two draws. 300 tigers on the far LOD: 32.7, 32.2 -> 43.1, 47.9 ms a frame (two
  headless runs, each the median of 60 frames: CPU submit 7-11 -> 16 ms); near LOD 57.8, 53.8 -> 54.5, 64 (the vertex
  work is the same: the half is skinned twice); 100 tigers within the noise (17-25 ms either way). Halving at hand-over
  costs up to ~50 ms a species on the main thread (the tiger 30-47 ms in the browser).
The vertices skinned per frame do not fall (each half vertex is skinned twice), so the GPU saves nothing and the CPU
pays a draw call; the buffers saved are a few hundred kB a species. Worth revisiting only with instanced drawing of
both halves in one call (a per-instance bone offset and front face) or if memory, not draws, becomes the limit.

**Patterns** are the composite's own (banner_wgsl patternAt), painted per pixel by bodies.js. Each vertex carries
THREE pattern slots (2026-11-08; two before): a point in each slot's frame (`patP`, `patQ`, `patR`), the three ids
(`patId`, flat-interpolated, so a seam never shows a pattern between two), and `patKT` = the patterned amount (blended
in the field like the colour, so a pattern fades out where its shape meets a plain one) and the shares of slots 1
and 2 (slot 0 has the rest). The slots are chosen over the
whole mesh at once (bodymesh.js patternsMesh, below), because a slot that holds one frame at one corner of a triangle
and another at the next interpolates to a point in neither: ordering by distance squeezed the stripes into a zigzag
inside each triangle, and a fixed order still terraced them wherever a vertex's idle second group changed. A shape with `frame: "body"` uses the animal's frame, as shell.js
`bodyFrame` does, so a tiger's stripes run on across its trunk pieces. The solid patterns (giraffe cells, piebald,
scales, scutes, leopard patches) are laid in the rest pose's own space.

**What is converted**: every definition species.js builds for a creature is marked (`markSculpt`): A() for each
catalogue species, its coats, its variants, its young, the house cats (one definition per coat, cached), the fish
(assets/creatures/sea/fish.json in one of its coats at one of three sizes, cached; its overlay scaled by `sculptScale: k`),
the dolphin and the shark (sea/dolphin, sea/shark). People, the winged people (angel, demon), hybrids built
from a person (centaur, sphinx...) and statues are not marked; the instanced dragonflies (others/dragonfly.json) opt out
with `"sculpt": false`. `"sculpt": false` on a
definition opts it out, and `?sculpt=0` draws everything the old way for comparison.

**In the asset viewer** (2026-12-26) a body is built on several processors: `globalThis.BODY_HELPERS` (assets.html; `?bodyhelpers=N`)
threads share the reading of the field, the patterns and the details (bodymesh.js `shapeSteps`, `dressSteps`: generators that ask for
JOBS; `fieldJob` does one), the same numbers whoever does them. A QUICK LOOK on a grid twice as coarse is drawn first (bodies.js QUICK),
and the neighbours in the list are built behind the one shown (assets.html `ahead`). The game has none of this: one worker, for its memory.
After a change to sculpt.js or bodymesh.js the shapes must stay the same to the bit, or every kept body is built again.
**Building** happens in module workers (bodyworker.js, up to 4) and is cached in IndexedDB under the body's hash and
the mesher's source hash, so a change to either rebuilds (`?bodycache=0` skips the cache). An animal is not drawn
until its mesh arrives: about 1-1.5 s per species on a worker (0.7-5 s; the longest are the long-necked birds and
the snake, whose thin parts need a fine grid), and instant from the cache. WebGPU allows 8 vertex buffers, so every
float attribute is interleaved into one buffer, plus the skin indices.

**Shapes shared by a definition's looks (2026-11-08).** A body is built in two passes (bodymesh.js `buildBody` =
`dressBody(body, buildShape(body))`): the SHAPE -- the field sampled, surface nets, the simplifier's LODs: positions,
normals, triangles, the mirror's half and the coat's quills, everything that costs -- and the DRESS laid on it: each
vertex's colour, hair, wetness, the coat patterns' frames, countershading, the skin weights, the eyes, the details
(fins, horns, feathers, membranes, thin prims: never in the field, so redrawn per look) and the quills' colours. The shape
depends only on `shapeSpec(body)`: the field's (non-paint) shapes, the eyes, bones and rest pose, the mesh budgets and
the coat, every length divided by the grid cell -- so a body scaled by f (whose cell scales with it) has the same spec,
and the dress lays it out at f times the stored shape. bodies.js keys the shape on that spec, keeps the latest 48 in
memory and each in IndexedDB (`shape:` + key), and dresses each look on it in a worker; the dressed body is still kept
by its whole JSON as before, so a reload reads it back without a pass. Which bodies share: every LOOK of one definition
-- its base, coats, variants and young (`bodyspec.js lookFamily(def, () => looks)`, told by species.js for the world's
and by assets.html for the stand; `familyOf(body)` asks) -- whose shapeSpec is the same: the coats; a variant or young
that only rescales (the arctic fox .82, the fennec .58, Grevy's zebra 1.12, the lamb .56); a variant that changes only
its details or paint (the fennec's ears are fins, its eye streak a paint: `creatures.js sculptOver`, a variant's own
`sculpt` over the base's by id). One that changes the field (the rooster's comb and tail, the mallard hen's head, the
Jersey's udder, a calf's proportions) builds its own. The simplifier holds colour boundaries (paint anchors), so the
shared shape is simplified holding the boundaries of EVERY look in the family (each look's paint read on the fine
surface, the max of their weights) -- the bay's black legs and the chestnut's socks both stay crisp -- and the shape key
holds the set of the family's paints, so every look computes the same key (a single look: exactly the old build).
Measured in Node (no workers): the fox's six looks 4.2 s instead of about 11 (one shape 1.6 s, each other look
dressed in 0.4 s); the dog's nine 6.9 s, the cat's nine 9.0 s, the chicken's six hens 3.8 s (each hen 0.1 s). The
scaled shape is not bit-equal to one built at that size (the simplifier's float ties fall differently), but the same
surface: its vertices within a cell of a fresh build's. On the GPU, the geometry -- position, normal, skin weights, uv --
is one interleaved buffer and the paint (colour, hair, wet, the pattern ids and frames) another (`bodies.js geometry`):
looks that share a shape at the same size share the geometry buffer, the skin indices and the index buffer (found by
content), and only the paint buffer is their own (`its geometry shared` in the log). The worker queue is held in
bodies.js and hands a free worker a DRESS before any shape (a load asks for every species at once; a dress queued in a
worker behind forty shapes drew nothing until they were all built). In the viewer, all of a horse's fourteen coats in
turn: 25.4 s -> 11.9 s; the dog's eight 8.9 -> 4.7 s, the cat's 9.4 -> 3.7 s; the first look of a family costs more
(the horse 2.2 -> 4.9 s: one paint field per other look read on the fine surface, about 0.15 s each). A game load (seed
353465086, 125 s, headless): 69 bodies to hand against 63 before, and 38 of the cast's looks asked for a shape already
being built -- each a full build before. IndexedDB: a shape is about 0.2 MB (the horse's), a dressed body 2.6 MB.

**The field in WebAssembly (2026-11-25).** `sculpt.js` `field`'s `dist` and `at`, and each primitive's own distance,
run in Rust (`code/rust/src/sdf.rs`), loaded by `wasmcore.js`, to the same bits as the JS. Shape builds take ~38 % less time,
dresses ~33 % less; in a load the creatures are dressed ~4 s sooner. The PNG tiles and the faces' hollows run there
too. See docs/wasm.md, which also has the CPU profile that ranked them.

**Only the neighbours asked (2026-12-29).** A shape blends with those beside it alone -- about four of a cow's sixty matter at
a point --, yet each sample tested every one. `sdf.rs` cuts space into blocks, sixteen to the body's longest side, and
keeps for each a list of the shapes that can matter anywhere in it (`Field::listed`); the field takes a third to a half less
time. So a cow's trunk made of many shapes costs little: taking seven of them out saved 3 %. The lists are exact, not a guess: `Prim::bounds` says the
least and the most a shape's distance can be within the block (no fixed steepness would do: near the middle of a long ellipsoid
its distance swings from the short radius to the long). Making a list may let the module's memory GROW in the middle of a call,
and a view of it taken before the call is void after: `wasmcore.js held()` asks for it anew on either side -- until it did, a
few looks in a thousand had a point without colour. `hyp3` is a plain square root now, in both the JS and the Rust.

**Faster shapes, baked shapes -- and why the cat's mesh is not warped into the smilodon (2026-11-08).** Where a shape's
time went (Node, the original code): the cat 1.4 s = surface nets 0.56 (the field sampled) + the first simplify 0.41 +
finish 0.10 + the paint read on the fine surface 0.18; the lion 6.0 s = nets 3.2 + simplify 1.2 + finish 0.8 + paint
0.4. The lion is 4-5 cats because it has 141 prims to the cat's 63 (the mane), is not mirror-symmetric (the whole grid
meshed, not half) and its fine surface is 4x the cat's (38k vertices, 77k triangles to simplify), so 4x the samples
at 2x the cost each. Of a sample's cost almost nothing was the prims that count (9.6 a sample of 141): it was the
bounding-sphere test every prim makes, `Math.hypot` -- 127 of them a sample, 7.4 us. The dress, the worker hand-over and
IndexedDB are small beside it (dress 0.3-0.8 s; the rest tens of ms).

*Faster, to the bit* (sculpt.js; every one of the 159 species' shapes and dresses, positions, normals, triangles, colours,
weights, compared byte for byte against the old code: all equal). `hyp3` is V8's Math.hypot for three arguments
written out (the same Kahan sum, the same float ops: the same bits) but without the call's overhead; the bounding-sphere
test asks a plain square root first and only a sample within 1e-12 of the threshold asks hyp3 -- the decision is the
old one; a tube's spans are culled by their own bounding spheres, nearest group first (a minimum, order-free);
ellipsoids and boxes have their rotation inlined. Surface nets keeps its rounding tables and visits only the cells and
quads near a sign change (rows that can emit nothing are skipped, the emission order unchanged). The simplifier was
rewritten on typed arrays (a slot heap with the same comparisons, rings by stamp arrays in the old Sets' order, no
allocation in its tests). Node, a shape + its dress, old -> new: the cat 2.2 -> 0.8 s, the smilodon 1.3 -> 0.5,
the lion 6.3 -> 2.9, the tiger 5.8 -> 2.6, the horse 2.0 -> 0.8, the zebra 1.4 -> 0.6; all 159: 581 -> 221 s.
Still the biggest: the walrus and the crab (14-15 million grid points, asymmetric): 7 s, of it 2.5 s sampling and
1.7 s the garbage collector freeing the 56 MB sample and index grids.

*Baked shapes.* `python3 code/build/pregen.py --bodies` (pregen.html part "bodies") builds every look's shape once
(species.js `allLooks`: the catalogue, coats, variants, young, the fish) and writes local/pregen/shapes/: one gzipped binary a
shape (bodies.js `packShape`: the arrays to the bit; 199 shapes for 452 looks, 25 MB, 30-380 kB each; 108 s, the
browser at 1.1 GB) and index.json with the mesher's hash. A shape not in
IndexedDB is fetched from there before it is built; an index made by other mesher code is ignored whole, a key not in
it (a species edited since) is built as before. A world fetches only its own species. Run it after an edit to the
mesher or a species (a full pregen run makes it too); a stale bake costs nothing but the old build times.

Headless game load, seed 353465086, a fresh profile (no IndexedDB), 192 bodies (154 shapes built, 38 shared), time from
the first body asked for: the first body to hand 8.2 s -> 6.8 s (new code) -> 6.2 s (baked); all 192: 217 s -> 116 s
-> 31 s. (Of the first body's 6 s the mesher is a fraction -- a baked shape, a 0.2 s dress; the rest is the load around it, not
measured further.) The viewer
(assets.html, fresh profile), cat, then smilodon, then lion: 1.9 / 1.1 / 5.0 s -> 1.2 / 0.6 / 2.9 s -> 0.6 / 0.3 /
0.8 s.

*Not done: one species' mesh bent into another's.* The cat and the smilodon load alike, so: mesh the cat once, then
move each vertex with the bone it is skinned to (the smilodon's rest bone over the cat's, per-bone affine) -- 3-7 ms
instead of a build. Measured against the smilodon's own field, in its grid cells: median 1.5, 90% within 4.5, worst
15; 30% of the vertices within one cell. The renders show why: a slim cat where the smilodon has its massive shoulders
and hump, the cat's head, the cat's two-bone tail folded onto the smilodon's one. The tiger bent into the lion (no
mane: median 2.1, p90 7.7), the leopard into the tiger (1.1, 4.9) no better; only the horse scaled into the zebra
comes close (median 0.36, p90 0.94, worst 2.4 cells -- the barrel and the mane ridge off). A shape is its prims, not its
skeleton: bones move a body, they do not make the smilodon's neck from the cat's. As a placeholder until the real one
comes it would pop visibly to another animal -- and the real one now comes in well under a second, or baked at once.
Sharing samples per prim across species does not work either (the grids, cells and prims differ); what CAN be shared,
looks of one definition with the same field, already is (shapeSpec, above).


### Faster shapes again, one shader for every skeleton, and the picture that stood still (2026-12-29)

- **The mesher** takes ~60 % less time: 72 animals (every tenth species) 116 s of CPU -> 46 s, the cow 1.7 -> 0.75 s, the
  snail 17.7 -> 4.7 s, at the same mean error against the field (0.088 -> 0.086 of a cell). `sculpt.js sampleLayers` samples
  coarse to fine (16, 8, 4, 2, 1 cells; a block farther from the surface than `REACH` times its own size is not refined) and
  `surfaceNets` walks only the stretches of rows that hold a sample inside; `simplify.js` (out of sculpt.js) keeps its edges in
  a bucket queue and measures one again only when it comes up; `sharp.js crossing` finds a fin's or a horn's foot by false
  position, not bisection.
- **Fewer shapes** (tools/creaturegen/slim): what the others cover is gone, markings that lay under the skin are paint on it.
- **The picture stood still** a second after an animal opened in the asset viewer: its quick look's geometries were disposed
  while its mesh had already been given the whole body's -- three's dispose listener (r185, `Geometries.initGeometry`) then
  destroys the buffers of the geometry the mesh has NOW, and WebGPU refuses every frame after. The whole body gets meshes of
  its own (bodies.js `rec.geos`, `letGo`). Rule: dispose a mesh's geometry before it is given another, never after.
- **17 s of a standing picture** the first time an animal was seen (a Radeon): three writes a skeleton's bone count into the
  shader, and the species have some 60 counts -- 60 shaders to compile. Every near body's skeleton now has room for the same
  256 bones (`skeletonFor`): one shader. (That one still compiles for as long, once a machine: the driver keeps it.)

### A grid no finer than the mesh, a face that does not starve the body, the skin alone (2026-12-29)

- **The grid** (`mesh.cell`; code/tools/creaturegen/slim/cells.mjs): many bodies were netted with 10-30 triangles for each one their
  budget keeps. The tool nets every such animal on coarser grids, measures each finished near mesh against the field itself and
  names the coarsest that lies as near (or within .05 % of the body's size on the mean, .16 % for one point in a hundred, .5 % in
  a thousand); `--write` puts it into the asset -- no coarser than 1.65 times, than the finest painted mark or carved nostril
  allows (1.5 cells to its half width), nor than any of its variants stands. 136 species; those take 30-40 % less time.
- **The focus** (`mesh.focus`, a face kept finer) limited its edges' length whatever the budget, and could take nearly all of it:
  the siamang's and the gibbon's legs were one skirt, the tarsier a handful of planes. bodymesh.js `focusEdges` lengthens that
  limit where it alone would take more than half the triangles.
- **The skin alone** (sculpt.js `skinOf`): closed pieces of the net nobody sees -- hollows inside (the giant tortoise's sealed
  shell: 11 % of its net), specks beside a claw's tip -- are left out before the simplification.
- **What hangs loose** (code/tools/creaturegen/slim/loose.mjs) names every closed piece apart from the body, and how far. It found the
  raccoon's and the coati's hind legs ending short of the body, 14 birds' folded wing tips standing off the wing, the termite in
  two halves, the chameleon's feet, the warthog's wart. What it still names hangs by a detail drawn as itself (a tassel on its
  thin stem, a claw on a fin). Both tools read the field as the mesher does (`jobRoom`: the seated shapes seated) -- measured on
  the bare shapes, a leopard's belly spots seemed to hang in the air.

### Swept, then in order (2026-12-29)

simplify.js took a quarter of a body's time: in its queue each collapse cost ten measurings, of edges whose neighbour had
just moved. A net more than four times its budget is now first swept face by face (`sweep`): an edge among the cheapest 40 %
is joined where it is met, each vertex once a sweep, and the net renumbered; only the last of the way goes through the queue.
Twelve bodies' own calls: 2435 -> 1126 ms; all of a body's build: 8 % less, the finely netted most (the dung beetle 7.1 -> 5.0 s).
The dense surface lies from the finished mesh as before, +.8 % on the mean, +1.8 % for one point in a thousand (thousandths of a cell).

### What stands apart (2026-12-29)

A dung beetle's ball was netted on the grid its feet need: 696,000 triangles for a sphere. A shape that touches the body and does
not blend into it may say `apart: "ball"`, and the mesh how it is made: `mesh.apart: { ball: { coarser: 6, tris: [2600, 700] } }`,
a grid so many times coarser than the body's and a budget of its own (bodymesh.js `piecesOf`). Each piece is netted, thinned and
settled by itself; then they are one mesh, painted and skinned from the whole field. A body without it is the same to the bit.
Dung beetle, snail and hermit crab, the three slowest: 5.0, 5.5 and 4.6 s -> .7, 1.5 and .8. A painted shell wants a budget
that carries its bands (the snail's: 7600 of 12000), not only its shape.

### A herd at a distance: the very far mesh and the hidden speck (2026-11-22)

After the pregen re-run a medieval world (seed 7) drew 211 sculpted bodies from 40 m outside the crowd -- 971,000 of
the frame's triangles -- and nearly all of them were 100-450 m away: median 6 pixels across, 37 % under 4, 145 beyond
200 m. The far mesh is no help out there: a horse's is 2200 triangles of body and 8600 of tubes (mane, tail strands),
an owl's 4360. Measured (headless, `?fps=max`): hiding those meshes saved 4.7 ms of CPU (about 22 us a skinned draw:
three's per-object state and bone upload) and 4.7 ms of GPU; their bone writes 1.4 ms more; posing the figures 3.6 ms.

**The very far mesh** (bodyfar.js `withVeryFar`, `VFAR` `{ share: .35, min: 500, max: 1800, cells: 48, anchor: 400 }`):
a third geometry made from the DRESSED far mesh where the dress is made (bodyworker.js, and bodies.js's no-worker
fallback), so the baked shapes and their hash (bodymesh.js, sculpt.js, simplify.js, sharp.js) are untouched and nothing in pregen/
changes. The body's own surface is simplified again (simplify.js `simplify`, to 35 % of the far mesh's surface, 500..1800
triangles) with its colour boundaries held (`paintAnchors`, as bodymesh.js holds them: a vertex whose paint steps from
its neighbour's is anchored, `anchor` times the step times the mean squared edge) and its normals made again from the
coarser surface (copying the far mesh's made it look faceted); each vertex kept takes the paint and skin of the one it
was. The eyes and the details are CLUSTERED on a 48-cell grid across the body's box (a strand thinner than a cell goes,
a wing, an ear or a fin keeps its outline); the coat (quills) is left out -- a sheep's fleece is not a coat but its
surface, kept. Not 20 % smaller than the far mesh: none. Horse 10,848 -> 1432, sheep 3200 -> 810, cow 4420 -> 1031,
chicken 3276 -> 1757. A dressed body cached in IndexedDB without one (`vfar` unset) is dressed again once.

**Which mesh** (bodies.js `BODY_LOD` `{ vfar: 12, hide: 2.5, band: 1.2, near: .92 }`), per body each frame, from its
size on screen (`px` = 2 R f / d, R the far mesh's bounding radius, f the pixels per radian of the camera):
near until `mesh.far` -- back to near only under 0.92 of it; the far mesh; the very far one under 12 pixels (back to the
far one above 12 x 1.2); and under 2.5 pixels (back above 3) NOTHING -- for a figure that is one body, standing still
(`!an.moving`): it is marked `an._tiny`, composite.js stops easing and posing it (its last pose stands), place() hides it.
When it grows past the band again it is posed first and drawn from the next frame, so it never shows a stale pose. A
moving speck stays drawn on the very far mesh (it would otherwise blink as it walks). The near and the far meshes and
`mesh.far` are as they were: a close-up is pixel for pixel what it was. 12 pixels is a sheep at ~125 m, a horse at
~220 m, a pig at ~120 m, a chicken at ~50 m: a herd in a field 25-60 m off is on the far mesh, as before.
`BODY_LOD.force` (a level, or null) puts every body on that mesh: for the checks (same frame, levels on and off).

*The first tuning was too coarse.* A seventh to a quarter of the surface, 32-40 cells and the switch at 24-28 px put the
sheep 25-60 m off on the very far mesh, and there they were flat white slabs -- the black faces and the legs' colour
smeared into the fleece (the simplify did not hold the colour boundaries), faceted by copied normals, the head and legs
thinned. The silhouette itself survived (rendered from the dumped meshes); the paint and the shading did not, and at
20-50 px that reads as a different animal. Hence the anchors, the new normals, a bigger budget and the switch at 12 px,
where a cow's patches are two pixels and their smearing is not seen.

Also: place() skips the bone write when the frames have not changed since the last write (skeleton.js counts its writes
in `an._bmN`; a figure posed every 2nd or 4th frame far off); composite.js no longer marks dirty or uploads the part
rows of a figure that is ALL bones of its body (a sculpted animal on its own: its parts are not drawn by the composite).

Measured (headless, uncapped `?fps=max`, the levels OFF and ON alternated three times in one session at each view, medians
of nine readings -- the machine was shared, so A/B runs in separate sessions drifted by more than the effect):

| view | body triangles off -> on | ms a frame | cpu | gpu | draws |
|---|---|---|---|---|---|
| seed 7, 40 m outside the crowd | 974k -> 424k | 63 -> 58 | 30.9 -> 28.2 | 22.0 -> 19.9 | 1471 -> 1424 |
| seed 7, the crowd's middle | 829k -> 373k | 62 -> 57 | 29.1 -> 26.5 | 23.2 -> 21.2 | 1253 -> 1209 |
| recorded world, 40 m out | 1.43M -> 742k | 59 -> 53 | 28.2 -> 25.1 | 22.3 -> 19.2 | 1110 -> 1042 |
| recorded world, middle | 1.25M -> 685k | 58 -> 54 | 26.6 -> 25.0 | 22.5 -> 20.3 | 966 -> 916 |

(The first, too coarse tuning took seed 7's 40 m view to 137k body triangles and 80 -> 65 ms against the old code.)
The herd renders, the same frame with the levels on and on the far mesh only: sheep at 25, 60, 120, 200 m, and a staged
row of horses, a cow, pigs and chickens at 25-130 m -- alike; at 25-60 m every one of them is on the far mesh.
What is left of the creatures' cost is the ~160 skinned draws (about 3.5 ms of CPU) and the posing.
*Not done:* posing the very far figures less often (choppy at 20 px).

### Far and very far bodies batched: one object, not two hundred (2026-11-22)

**Where a frame's draws go** (seed 7 medieval, orbit camera, headless, `?fps=max`; counted by wrapping three's
`backend.draw` and splitting by object, a frame ending at the game's `renderer.info.reset()` -- three's own rAF loop
resets `info` too, so `info.render.drawCalls` read from outside is a fraction of a frame). three counts every BatchedMesh
COPY as a draw call, so the count is dominated by the batched pools, which are cheap a copy; the OBJECTS (a render
object, a bind group, ~20 us of CPU each) were dominated by the creatures:

| view | three's draws | flowers + mushrooms (batched copies) | far heads (copies) | body L2 / L1 objects | plants |
|---|---|---|---|---|---|
| zoo, 30 m | 998 | 457 + 133 | 43 | 54 / 42 | 44 |
| zoo, 120 m | 908 | 160 + 264 | 121 | 105 / 67 | 44 |
| zoo, 300 m | 1449 | 378 + 423 | 154 | 188 / 46 | 42 |
| farm, 60 m | 340 | 67 + 29 | 29 | 15 / 14 | 48 |
| overview, 70 m up | 1617 | 484 + 388 | 190 | 195 / 35 | 42 |

And the very far bodies were nearly all DIFFERENT looks: the zoo keeps one of each of ~130 species, so 217 bodies were
132 looks -- instancing per look alone would have saved a third.

**Now** (bodies.js `BATCH`, "FEWER DRAWS PAST THE NEAR MESH"): every very far body (level 2) of every look is a copy in
ONE BatchedMesh (batchpool.js, a new `setup` option turns off per-copy culling and sorting); each look's very far mesh is
added on first use with eight vertex attributes (position, normal, skin weight and index, uv, colour, hair and wet
masks: WebGPU's limit of eight vertex buffers) and its five pattern slots in a storage buffer (PAT, read by
`vertexIndex`). Every far body (level 1) of a look is one instanced draw (a plain Mesh with `count`, an instanced `aBone`):
the far meshes are 5-10x the very far ones, too big to copy every look's into the batch. Both skin in the vertex shader
(`skinAll`, a `void` Fn called from the material's `setupPosition`, as three's own skinning is -- a non-void Fn's
assignments never reach the stack and the bodies vanished) from one storage buffer of bone matrices (BONES), each body
record's run of nb written exactly as its skeleton's were and uploaded by update ranges only when posed. A BatchedMesh
copy finds its run in its own matrix's element 15 (the matrix otherwise identity; that element only reaches w). Near
and half-drawn bodies stay SkinnedMeshes; `BODY_LOD.batch = 9` puts everything back on them.

Checked the same instant both ways (one task: `batch` 9, 9, 1, 1, 9, each `place()` + `render()` + `toDataURL`, the
renders compared at the same parity, each over an opaque backing -- the canvas's alpha in the foliage let the live
frame show through): at 30, 120 and 300 m from the zoo, a farm, the village and an overview the batched picture is the
skinned one to the pixel but for at most ONE pixel a view over 24/765 (max 101: the weighted bone sum is added in
another order, a silhouette edge rounds the other way); two skinned renders are identical. (The first version drew nothing at all: the shadows stood empty.)

Measured over the same path, before (batch 9) -> after:

| view | objects drawn (top rows) | three's draws | triangles | ms a frame | cpu | gpu |
|---|---|---|---|---|---|---|
| zoo, 30 m | 216 -> 156 | 998 -> 992 | 2.16M -> 2.13M | 75.3 -> 73.2 | 28.9 -> 27.3 | 34.4 -> 34.7 |
| zoo, 120 m | 300 -> 185 | 908 -> 898 | 2.86M -> 2.79M | 108.3 -> 104.3 | 38.8 -> 35.1 | 59.5 -> 59.1 |
| zoo, 300 m | 362 -> 175 | 1449 -> 1449 | 3.57M -> 3.57M | 105.1 -> 98.6 | 44.9 -> 36.2 | 51.0 -> 51.0 |
| farm, 60 m | 128 -> 111 | 340 -> 337 | 1.16M -> 1.15M | 51.0 -> 50.0 | 20.9 -> 20.5 | 22.4 -> 22.6 |
| village, 80 m | 83 -> 79 | 372 -> 370 | 0.96M -> 0.95M | 40.2 -> 42.7 | 17.5 -> 16.0 | 18.1 -> 18.5 |
| overview | 368 -> 173 | 1617 -> 1623 | 3.86M -> 3.85M | 113.3 -> 106.0 | 44.6 -> 40.5 | 55.1 -> 54.8 |

(Separate sessions on a shared machine: the cpu column is the readout's, the ms the median frame.) three's draw count
barely moves -- a batched copy is still one of its draws -- but the objects it walks fall by up to half and the CPU by
4-9 ms where the herds are far. The GPU is unchanged (the same triangles). **What is left of the count** is the batched
meadow: flowers and mushrooms, 100-900 copies, each its own `drawIndexed` in three's WebGPU BatchedMesh path, and the far
heads (up to 190). Collapsing consecutive copies of one shape into one instanced `drawIndexed` (their `instance_index`
is the draw id three's batch shader reads) would cut those; not done.

### A sculpted body inside a bigger figure (2026-11-08)

A fused rider (index.html `fuseRider`: the mount's parts, then the person's hung at the saddle), a cart's team
(carts.js `teamDef`: one beast between shafts, or two under a yoke, their ids prefixed `L_` / `R_`) and the tauric
hybrids (species.js `tauric`: a horse without its head and neck, a person's upper body on its chest) are definitions
put together from an animal's parts and more. `sculptOf` converts only what species.js marked, and these were new
objects, so they stayed PARTS: the ridden horse and the team were drawn as plain pills while the loose horse grazing
beside them was a skinned body -- "the animals in carriages are very low-detail".

Now the animal is converted on its own and carried inside the figure: bodyspec.js **`sculptPart(def)`** returns its
parts as bones and its body, and the figure's definition lists **`sculpts: [{ body, base }]`** -- `base` the index of
the body's first bone among the figure's parts (its parts, in order, in one block). composite.js keeps `sculpts` on
the animal, skeleton.js keeps the frames (`an._bm`) for a figure with either, and bodies.js `place` draws every body of
the list from the frames at `base` on (one record per body, `live` holds a list per figure; a figure's size against
its body's is read at `an.parts[base]`). The rest of the figure -- the man, the yoke, the shafts, the pole -- is drawn
by the composite as before. A pair under a yoke is two bodies of one shape (`sculpts` twice, `base` 0 and n). For the
centaur and the sphinx the overlay is TRIMMED first (`trimOverlay`): the shapes on the bones that are gone (the neck's
and the head's) are left out and so are its eyes (they sat on the head), and what is left is converted as a body of
its own (`<name> trunk`).

### Authoring a converted creature: the sculpt overlay (2026-11-04)

A converted animal keeps its rig's pill proportions: a tiger whose trunk is one capsule with straight-cone legs. The
OVERLAY lets a species say what its body is, while its rig stays as it is: the same bones, gaits, IK, riders and
saddle. Add `"sculpt": { shape, keep, eyes, mesh, coat, ... }` to the species JSON or to its frame. The schema is the
comment at the top of bodyspec.js, and **assets/creatures/mammals/tiger.json is the worked example**.

- **What is drawn.** With an overlay, none of the rig's parts are drawn except those `keep` names. `keep` holds
  regular expressions over the whole id, e.g. `"tail\\d*"`, `"tailTuft"`, `"horn.*"`. The rig's dot eyes are found on
  the new head unless the overlay authors its own `eyes`, written like the hedgehog's and mirrored, on bone `head` by
  default.
- **Where shapes go.** Shapes are written in the REST frame: x forward, y up, z left, metres, as `node t_dump.mjs <name>`
  prints the rig.
  - Each shape rides the bone it names. An unknown bone throws, and the message lists the bones.
  - Any point can name a joint: `"$legFLl"` is the bone's origin (the knee), `"$legFLl.end"` is the segment's far end,
    and `["$head", dx, dy, dz]` is an offset from a joint.
  - Shape types: sphere, ell (with `rot` in degrees), cone, tube (`pts` with a radius each), box, tri, feathers,
    membrane (below), and the sharp parts `horn` and `fin` (below).
  - Shape features: `mirror` (the twin goes on the twin bone, e.g. legFLu becomes legFRu and earL becomes earR), `seat`,
    `op: "sub"`, `op: "paint"` (colour only: a snake's rings, a frog's stripe), `k`, and `kc` (paint blend, which defaults to half of `k`). Paint and finish: `color` (`"@ref"`
    colours from the species' `colors`), `wet`, `hair`, `coat` and `fleece`.
  - Shapes with an `id` merge by id between a frame and a species, so a species can retouch one shape of its frame's.
- **Rig proportions** are the frame's own params, overridden in the species. The tiger moves its hips back with
  `"legs": { "hind": [-0.66*s, ...] }` and thickens its tail with `"tail": { "r1", "r2" }`. The joints then move, and
  shapes written on them follow.
- **Young and variants.** geom.js `scaleDef` carries `sculptScale`, and every length in the overlay is scaled by it
  (directions are not). Coats and variants pass the overlay through, because buildCreature copies `sculpt` and
  `patScale` onto KINDS output. A tiger cub at 0.45 builds at 0.45 with the same number of stripes, because `patScale`
  goes 1 to 0.45.

**The primates and the kangaroo (2026-11-05): written in the STANDING pose.** The overlay is in the rest frame, where
the legs hang straight; a leg the IK folds a lot at rest (a kangaroo's hind leg, `bend` 1.15: the thigh 50 degrees
forward, the shank back) is hard to write there. The generators (scratchpad sc/prim/gen: gorilla, orangutan, baboon,
lemur, kangaroo) write every shape where it should be when the animal STANDS (skeleton.js `writeAnimal`, amp 0) and
carry it back onto its bone's rest frame (sk.py: rest = W_rest * W_standing^-1 per bone, a point moved, an `ell`'s
`rot` composed) -- so the JSON is ordinary rest-frame overlay. The field is still blended in the rest pose, so keep
the mass that must not stretch on the bone that does not move (the kangaroo's haunch on the body, not the thigh).
Their hands are written as hands: a gorilla's curled fingers with bare pads under the middle joints (knuckle-walking),
an orangutan's fists, a baboon's and a lemur's flat palms with fingers, and an ape's foot with the great toe apart.
Two coats for them in coatpat.js: 36 `shag` (long hair in the shape's own frame: locks a centimetre across along its
axis with dark partings and fine strands -- down a hanging arm, back along a trunk) and 37 `agouti` (ticked fur, a
SOLID pattern: a fine salt-and-pepper over a soft mottle). The lemur's tail is 27 cones, one a band, re-cut by arc
length and painted with `kc` 0.0008 so the 13 rings stay crisp.

**Countershading: `shade` (2026-11-05).** This is opt-in; a body without it builds exactly as before.

Add `"shade": { "back": "#8a4f22", "belly": "#d8b48a", "k": 0.18, "at": 0.05 }` to the overlay. bodymesh.js then crossfades every body vertex's painted colour from the back tone on top to the belly tone below. A tone can also be a number under 4, meaning that factor of `on`, e.g. `"back": 0.8, "belly": 1.15`. A coat variant then keeps its own hue.

- **Height.** The crossfade runs by rest-pose height along `up` (default `[0, 1, 0]`), measured from the root joint. It is even at `at` metres above that joint, the trunk's middle by default. It is a smoothstep `k` metres either side, which defaults to half the trunk's girth.
- **`mode: "mul"` (default).** Each vertex is scaled by tone / `on`. `on` is the coat colour, by default the colour the most shape volume is painted in. The coat itself becomes exactly the tone, while a black mark stays black and a white belly takes the tone's lightness. Markings, patterns and the mottle keep their contrast.
- **`mode: "mix"`.** Only paint near `on` is replaced: within `tol` (linear rgb, default 0.25), by `amount` (default 1). Markings are left untouched.
- **`low`.** A tone the legs return to below `lowAt` (metres from the root joint, default 1.3 girths down), over the same `k`. Use `low: 1` for a pale belly over legs in the coat's own colour.
- **Scaling.** `k`, `at` and `lowAt` are lengths and scale with `sculptScale`, like the rest of the overlay.
- **What it skips.** It shades the skinned surface only. Details too thin for the grid, the eyes and the quills keep their own colours.

**Big bodies (2026-11-06, the whales).** `sculpt.mottle` overrides bodymesh.js `MOTTLE` ({ scale, amount }): the sea's
giants say `{ amount: 0 }` -- a whale's vertices lie ~7 cm apart, so the centimetre mottle aliases into speckle (their
colour variation is the SOLID pattern's). An eye's `lid: false` drops the socket rim (on a whale's small eye it read as a grey
rivet). `mesh.far` (metres, default 4) is where the far LOD takes over: the humpback's 40, the orca's 20. A shape's `wet`
(0-1, the nose's shine) on the orca's skin, 0.14: a faint glint and rim, so the black is not a flat silhouette.

**Patterns on authored shapes.** Set `pat` by name. On the trunk, use `frame: "body"`: the whole trunk is then one
coat, laid along the root's axis, with one girth `r` for all the trunk's pieces. Before this, each piece spaced its
stripes by its own radius, which gave the belly thin barcode lines. A limb or the head can take a frame of its own:
`{ o, u, v, r }`.

- `u` is what the pattern runs across: stripes are bands across `u`, so `u: [0,-1,0]` gives a leg its rings.
- `v` is where the pattern is measured round from (the stripe's root). It defaults to up, or to a limb's outer side.
- `o` defaults to the joint of the bone the shape rides.
- Shapes written with the same frame SHARE it: bodyspec dedupes the frames by value after mirroring.

bodymesh.js chooses a vertex's pattern slots by GROUP (shapes with the same frame and pattern), not by shape:

- for each group, the distance to its nearest shape;
- the nearest groups (up to three: THE SLOTS below).

A chest, a withers and a shoulder blade all in the body frame therefore need no crossfade. Before, a shoulder where
five shapes met swapped frames between neighbouring vertices and painted a moiré of fine lines. The tiger gives each
leg ONE frame (`o: "$legFLu"` for all its pieces), so only the body-to-leg seam crossfades.

A group is also one SIZE (2026-11-08). The rest pose's space (the solid patterns) and the animal's frame are shared,
but each shape brings its own size `r`, and the lattice is laid from the frame's origin at that size. Two shapes of
different sizes in one frame therefore disagree everywhere, and a vertex-by-vertex switch between them garbled the
seam: the whale shark's spots between its trunk tubes of falling girth (not the fins' frame borrowing). Shapes of
different sizes now form separate groups and crossfade -- but only for the patterns whose lattice is laid AT that size
(bodymesh.js `SIZED`: 17 scales, 25 osteoderms, 27 palespots, 28 trout, 29 mottle, 32 rowscales). The rest (a
giraffe's cells, a tiger's stripes, piebald, a lynx's spots) paint the same at any `r`, and splitting them by it only
crowded a third group into seams that two slots could hold (the giraffe's hind leg, the zebra's rump).

THE SLOTS, mesh-wide (patternsMesh, 2026-11-08). Each vertex has its ACTIVE groups (its nearest, and up to two more
where the crossfade gives them a share: each one's odds t / (1 - t) against the nearest, so two groups blend exactly as
the two-slot crossfade did), and NEEDS every group active at a corner of any triangle it is in -- painted in that
group's frame even where its own share is nil. A first arrangement gives every group ONE slot mesh-wide, coloured like
a map (DSatur: groups needed together by some vertex get different slots, the most constrained first); a vertex holds
each group it needs in that group's slot and fills a slot it has no use for with its nearest group (share nil). Then a
local search, vertex by vertex and region by region (a connected run of one arrangement, its slots permuted as a
whole), takes whichever arrangement tears the fewest triangles (a slot torn: different groups at its corners, weighted
by the share it carries). THREE slots (2026-11-08; two before): where three frames meet -- a cat's cheek, skull and
neck below its ear -- two slots tore a triangle at every vertex of the junction and drew
a stair-stepped line. Over the 125 patterned species: torn weight -17% (leopard 144 torn triangles -> 4, tiger 117 ->
17, giraffe 77 -> 0, cat's head 81 -> 0); a few mottled bodies (lion, seal, walrus, gorilla) tear more triangles, but
by less weight. The shader (bodies.js patBase) blends c0 + (c1 - c0) k1 + (c2 - c0) k2, each slot only where its
share is above .002 -- 13 vertex attributes in one interleaved buffer. Torn triangles: zebra 1.2% -> 0, giraffe 21.5% -> 1.4%, tiger 5.2% -> 3.4% (nearly all of it its tail, where three groups meet). Where a frame
is implicit, give `v` explicitly when the shape's `u` is a limb's (|u_y| > .7): bodyspec otherwise turns `v` to each
side, splitting one frame into a left, a right and a middle group (the zebra's head and hindquarters now say `v`). The whale shark itself authors one `patFrame` for its whole
trunk (shark.py), so its spots are one size from snout to tail and the tail fin borrows the same frame.

**Coat patterns** (coatpat.js, new: WGSL called by bodies.js patBase for each slot). Antialiasing comes from the
screen derivative of the pattern coordinate. Every pattern divides by `PAT_S`, the body's `patScale`, so patterns
scale with the animal. `patScale` defaults to the root girth over a tiger's (`PAT_GIRTH` 0.28), clamped to 0.2–3.

- **stripes** (3), tiger:
  - Bands across `u`, noise-warped so no two are parallel.
  - Each band reaches round from `v` a random distance and tapers to a point. Bands reach further round thin parts,
    so legs and the tail get near-rings.
  - Some fork part way down (two thinner branches), some get a short thin companion, some are broken by a gap.
  - The spacing grows a little with the girth: thinner bands on legs, broader on the flank.
  - White underparts are colours, not pattern: authored white shapes, with stripes fading into them.
- **zebra** (4): the same, regular, broad, reaching nearly all round, square-ended, black on white.
- **rosettes** (18), leopard (now `"pat": "rosettes"`):
  - Solid-3D cells, each a broken ring of 3–5 blotches (angular noise cuts the ring) around a centre a shade darker
    than the coat.
  - 16% of cells are solid spots instead.
  - Where the girth is small (head, lower legs), small solid spots on a finer cell.
- **dots** (21): solid spots alone.
- **giraffe** (5): a warped Voronoi; each cell is a liver patch with its own tone, parted by a thin pale network.
- **piebald** (22): the composite's blotches, laid near black in the sculpted body's linear colour (a cow's).
- **tabby** (24, 2026-11-05): the tiger's stripes, darkened from the coat itself (× 0.34/0.24/0.17), not laid in
  black. A ginger cat's come out ginger-brown, a grey cat's grey-brown. A dun's dorsal stripe or a brindle can use it too.
- **ridges** (34, 2026-11-05): rings across `u` about every 1.3 `r` (a frame's radius), a raised crest and a dark groove each,
  fading out when a ring is under a pixel. No two alike: the spacing wanders, each ring leans and waves a little round
  the horn, and each has its own depth (evenly spaced, they read as an accordion). An impala's horns: ridged cones
  along the lower two thirds with an explicit frame each, the rest a smooth point.
- **pangolin** (35, 2026-11-05): staggered rows of broad rounded scales overlapping tailward (4 cm along, 4.4 cm round,
  in patScale units), each with its own shade, a pale lip on its free rim, fine grain along it and the shadow of the
  scale over it; dark between the rows. The scale shapes carry it with `frame: "body"`. (A coat of flat
  plates sown over it was tried and dropped: close up they read as loose shards lying across the painted rows.)
- **anteater** (38, 2026-11-05, a SOLID pattern: the rest pose's own space, metres): a giant anteater's black band,
  a polyline of (x, arc round the trunk's axis) knots with a half-width each, from under the throat back and up over
  the shoulder to a point on the back, white-bordered, mirrored across z. It is on every trunk shape and the upper
  forelegs. Laid as paint ells on the measured skin instead, the near mesh's vertices tore its edges into shards.
- **skunk** (39, 2026-11-05, SOLID): a striped skunk's white -- knots along x, each the axis height there and the
  white's centre and half-width as angles round that axis from the top: the blaze up the snout, a gap, the cap over
  crown and nape, parting at the shoulders into two bands to the rump. On every shape of the coat, tail included, all
  of it in coarse fur (`hairOf`, below), black with grey glints. The tail is found by height and by being behind the
  rump. It is black with white hairs all through it, and its hair runs up it.
- **coarse** (40, 2026-11-05, SOLID): a capybara's sparse coarse hair. `hairOf` (also inside `skunk`) draws strands L
  long and W across as value noise stretched along x on the trunk (hair lying back) and along y down the legs. The
  noise's across-axes are turned off its grid, with a second octave at another turn, so no squares show up close.
  It adds clumps, dark partings, an optional grey `lift` on the crests (a black coat's glints) and a grizzle of
  pale tips. Every scale fades to its mean under the pixels. With the shapes' `hair` kept low (0.15–0.2), the
  coat reads as matt fur, not plastic.
- **orca** (41, 2026-11-06, SOLID): a bull killer whale's markings. Round the body's axis (`AX` knots: x, the axis's
  height, half height, half width) each point has an ELLIPTIC ANGLE from the belly's midline (0) to the spine (pi); the
  white and the grey are polygons in (x, that angle x a radius), signed-distance tested and antialiased by the pixel,
  so every edge is sharp: the white lower jaw under the lip line, throat and belly narrowing between the flippers and
  parting into the flank lobes behind the fin; the grey saddle; the egg-shaped eye patch; the flukes' white underside in
  a black margin. The generator (scratchpad sc/sea3/gen/orca.py, wgsl_orca.py) writes the numbers.
- **humpback** (42, 2026-11-06, SOLID): the same elliptic angle (its axis table the real section: top, the throat's
  sagging bottom, half width): the dark back -- matte but not flat: a broad mottle, paler down the flanks, here and there
  thin pale lengthwise SCARS behind the head -- the white belly with a wandering edge, grey blotches and white flecks; 15 throat-pleat grooves a side from chin to navel, fanning over the throat (faded
  once a pixel is wider than a groove); the flippers white and mottled, dark at the root; the flukes' underside white
  inside a black margin (a polygon SDF of the fluke outline) with black blotches; a dark mouth line.
- **plesio** (43, 2026-11-06, SOLID): countershading at a wandering line through the body's mid-height, rising with
  the neck's resting curve, out on a flipper its (down-angled) mid-plane -- the tops dark, the undersides pale; the back finely blotched, a pebbled skin that fades under the pixel.
- **badger** (44, 2026-11-06, SOLID): a European badger's coat. THE FACE round the head's axis: knots along x (the axis's
  height, the white blaze's half-angle, the black stripe's lower edge, the white cheek's lower edge, and how much of the
  face there is -- 1 on the head, 0 on the neck behind it), each point's angle from the top round that axis: a white
  blaze up the middle, a black stripe either side from beside the nose pad over the eye and the ear (its upper rim white)
  back to the neck, white cheeks and upper lip, the chin and throat black -- each edge antialiased by the pixel; behind
  the ears the cheek band tapers out and the face fades, its edge looked up a little ragged. THE BODY grizzled: a dark
  undercoat (`hairOf`'s strands), silver tips over it -- `hairOf` called again on black returns just its tip mask, two
  sets of strands on the flanks, one along the spine (darker there), gathered in locks a centimetre or two long; where
  the strands are too fine to draw, their mean, so the grizzle still shows as a silver-grey mottle further off. Black
  under a line along the flank (x, its height): legs, chest and belly. Its numbers are written in coatpat.js by hand
  from the generator's shapes.
- **weasel** (45, 2026-11-06, SOLID): a least weasel's russet above and white below -- the upper lip, chin, throat,
  chest and belly: the line an angle round the body's axis per knot along x, wavering along the flank (a low noise along
  x) and sharp at the pixel; the legs brown below the line; the chestnut darker down the back, paler toward the
  flanks; short fine fur (`hairOf`, strands 6.5 mm) over all of it.
- **seal** / **greyseal** (60 / 61, 2026-11-06, SOLID, assets/creatures/sea/seal.json -- the asset's `pat` is gated
  on its `harbour` / `greyseal` params, so a coat picks the pattern): COUNTERSHADED -- the coat's colour above, a pale
  silvery belly under a line low on the flank (wandering by a low noise, a little higher at the head: the chin and
  throat pale), the middle of the back darker. A harbour seal's (60): dense small dark SPOTS (Voronoi cells of 3.6 cm
  on the body, 2.2 cm on the head, warped so they are not round), some inside a pale ring, fewer and fainter on the
  belly. A grey seal's (61): big irregular BLOTCHES of a three-octave noise instead -- pale on a dark coat (the bull),
  dark on a pale one (the cow). Fine fur noise over all; the marks fade once a pixel is wider than they are.
- **walrus** (62, 2026-11-06, SOLID, assets/creatures/sea/walrus.json): a bull's hide -- cinnamon brown, darker
  along the back, PINKER low down and over the neck and chest (a walrus warm on land flushes); WRINKLED: deep creases
  across the neck and shoulders (rings ~6 cm apart, wandering) and a net of finer ones over the rest, each with a paler
  ridge beside it; the flippers' bare soles darker; a sparse stipple of short hairs. The creases fade once a pixel is
  wider than they are.
- **lynx** (63, 2026-11-06, SOLID and a COAT pattern -- the body's `patScale`, 1 = metres; assets/creatures/mammals/
  lynx.json): a Eurasian lynx's spots, solid and dark, of DIFFERENT sizes in three scattered layers (`spotsOf`, each
  its own seed): a fine sprinkle (~8 mm) everywhere, densest below y .55 m (the legs and flanks), middling ones
  (~1.5 cm) on the body and legs behind the neck (x < .42 m), and the largest (~2.5 cm -- medium-small; at twice that
  they read as a leopard's blotches) only below the back's line (y < .59 m) -- the flanks, haunches and legs. The
  edges wobbled a little by a noise; each layer fades to its mean once a pixel is wider than its spots. Which spots a
  layer keeps is decided at each spot's centre (`lynxSpots` returns it), so a spot is whole or absent, never cut along
  the line where its region ends.
- **panda** / **qinling** (64 / 65, 2026-11-06, SOLID, assets/creatures/mammals/giantpanda.json -- `pat` gated on its
  `panda` / `qinling` params, so the brown coat picks 65): a giant panda's markings per pixel -- two ellipsoids, each its
  centre and the rows of its inverse frame (the generator, sc/m5/giantpanda.py, prints them): the EYE PATCHES (mirrored
  across z), big ovals slanting down and out round the eyes, and the SHOULDER BAND right round the trunk; black there
  (65: dark brown), the edge antialiased by the pixel and softened 3 / 8 mm (fur). Laid as paints, the near mesh's
  coarse vertices tore the black-to-white edge into grey shards; the patch keeps a paint CORE (70% of it) so the eye's
  socket, which no pattern reaches, sits in black.

The ids are the old engine's, so the old NAMES say something else: `"bands"` is 4 (drawn as zebra here), `"spots"`
is 5 (drawn as giraffe) and `"patches"` is 21 (drawn as dots). The names `"zebra"`, `"giraffe"` and `"dots"`
(bodyspec.js PATS, 2026-11-05) say what is drawn; write those.

The other patterns still go to banner_wgsl `patternAt`. `?sculpt=0` does not use coatpat.js, and the shell path is
unchanged.

**Feathers** are a detail type (bodymesh.js featherMesh). They are thin geometry beside the field, never in it.

- **Rows and blades.** A feather shape has `rows` (`{ at, dir | to, len, w, bone, up }`) and `n` blades spread from the
  first row to the last. Each blade's root, direction, length, width and BONES are interpolated between the two rows it
  lies between. Its skin is those two bones weighted by where it lies, so a wing folds feather by feather.
- **Blade shape.** Each blade is tapered to an `outline`: `flight` (a narrow leading vane and a broad trailing one),
  `round` (covert or tail), or `train` (a bare shaft opening into a broad round eye).
  - It is cambered across, curved along toward `up`, and lifted off its row (`lift`, `stagger`, `stack`), with length
    varied by `vary`.
  - It has rows dense toward the tip and two sides with their own normals.
- **Colour.** The vertex colour runs from `color` at the root to `tip` (by s^1.4, ±7% tone per blade).
- **Per-pixel detail** (coatpat.js featherOf, from the blade's own coordinates): barbs, a pale rachis, optional
  `bars: { n, dark }`, and an `ocellus: { at, r }` drawn as concentric rings (navy heart, turquoise, bronze, green,
  dark rim).
- **Every bird gets them without a line of its own** (bodyspec.js birdFeathers, unless `feathers: false`):
  - A flapping wing's triangle becomes 13 flight feathers, 11 greater and 10 lesser coverts, and a leading-edge arm.
  - A folded wing keeps its slab under 9 + 7 feathers.
  - A tail triangle or cone becomes a fan of 12.
  - The peacock's plume becomes a train of 18 ocellated feathers on a wedge opened 35% each way.
- **Budgets.** Eagle 13.6k/3.4k triangles, peacock about 15k/3.7k, duck 8.4k/2.3k (near/far).
- **The nine birds now author their own** (assets/creatures/birds/*.json `sculpt`, no rig plates kept, so birdFeathers
  does not run for them). Their generator scripts and helpers live outside the repo; the conventions they follow:
  - A flier's wing is three bones: `wingL` (the beat, about x), `wristL` at the wrist (about y, a `flick` that sweeps the
    hand back on the upstroke) and `handL` on it (its own beat, lagging). Wrist and hand carry `fold: [0, 0, 0]` so only
    the arm folds when struck down. The fliers have no `flight`: they are authored aloft.
  - A "parts" creature keeps only `flags` beside its parts (creatures.js), so a species' `flight` goes in `flags.flight`;
    a top-level `flight` is dropped.
  - The duck, swan, heron and flamingo fly in the asset viewer (`fly`) with their folded wing: its tracts are skinned to
    `wrollL`, on `wfoldL`, on `wingL` at the wing's bend. Aloft, `wfoldL`'s `flyRot` turns the tip out from the tail to
    square across and `wrollL`'s lays it flat with the coverts' edge leading. `wingL` flutters 0.5 degrees on the ground
    and `flags.flight.beat` (44) times that aloft. The waders' swinging legs trail back by a `flyRot` on `legL`/`legR`.
    There is no runtime bone scale, so the spread span is lengthened by a `wtipL` bone (pivot `reach` m behind the wrist, `flyRot` z ~25°) that swings the primaries outward aloft. The slide must stay under the primaries' overlap with the secondaries, or they float detached: `fold_wing(proot=.12)` roots them further up under the coverts so a reach of .25-.3 stays attached;
    the span itself is widened by `ext`: a pure translation aloft (a +90 deg flyRot about z on wextA and -90 on its child wextB, half of `ext` out in x and y) carries the whole folded wing `ext` m further out, and hidden inner arm feathers (inSec/inCov, sunk just under the body surface at rest, raised level by a matching wliftA/B translation about x, and turned `iturn` deg aloft on witurn so they point straight out rather than down the fold's slope) fill the arm between the body and the slid wing. Keep `inner.len` at least `ext` + .3 x the fold length (where the slid secondaries start), or a gap opens;
    the swan and flamingo reach their necks forward in flight with `flyRot` on `neck` (about -72°) and `head` (about +65°). The heron keeps its folded S.
    The spread wing is the folded one's size, short and narrow next to a real span.
  - **The birds that came over from items/birds (2026-11-05)** are creatures too:
    - Fifteen standing birds share one parametric body plan (generator nb.py, units of the bird's length): sparrow, robin, swallow, blackbird, magpie, crow, raven, pigeon, dove, kingfisher, gull, goose, stork, crane and pheasant. Each has a folded wing that spreads aloft (`flags.flight`) and real sizes, from the 15 cm sparrow to the 1.2 m crane.
    - The buzzard and the falcon are sky fliers like the eagle: its soaring plan with their own wings and tail, scaled to 0.6 and 0.47.
    - The fold's tracts stand off the body by a margin scaled to the bird's size (the duck's at 0.5 m and up). An absolute margin floats a small bird's coverts a centimetre off its back.
    - The items/birds stork stays: index.html's chimney nest uses its poses.
    - Their wings (generator nbwing.py, round 8) are six tracts of long overlapping strips: lesser coverts, primary coverts, greater coverts, secondaries, tertials and a narrow primary bundle that projects past the tertials. The tips are pointed (swallow, gull) or rounded (pigeon, pheasant, stork). Each blade's tip is a shade darker, so the layering reads.
    - Each feather rides its own row of three bones: yaw, pitch and roll. Feathers that blend two rows' bones across a big turn get squashed. Their `flyRot` opens the fold into a full span aloft, with the wrist forward, the primaries fanned (`th`) and the secondaries set back for chord. Broad fills lie on the skin under the fold, out of sight at rest, and close the arm and hand when spread.
    - The legs tuck aloft (`flyRot` on the leg, tarsus and foot, with the walk swing faded by `amp`). There are three tucks: drawn up under the belly (passerines, corvids), back under the tail (gull, goose, pigeon) and trailing straight (stork, crane).
    - The sparrow's bib is a flat paint patch (an ell sunk into the throat along its surface normal), not a lump.
    - The SPREAD wing (round 9) is its own geometry, not the fold opened: per wing a fan of secondaries along the arm, two covert bands laid span-wise over them, primary coverts and five or six primaries round the hand, every blade overlapping its neighbours by 40% or more, flat at the shoulder's height with a few degrees' dihedral. Spans are the real ones (about 1.5x the body's length for a passerine, 2x a crow's, 2.3x the gull's, 2.5x the stork's and crane's); the crow, stork and crane are fingered (separate tips in the hand's outer third), the gull long and pointed, the swallow pointed and swept, the pigeon and dove pointed (nbwing.py SPREAD, a species' `spread`).
    - There is no visibility switch, so each set hides inside the body when it is not wanted. On the ground every spread blade stands on edge in the trunk's vertical section (a 90° roll aloft lays it flat, then a yaw swings it out); aloft each fold tract turns about a point inside the trunk (a 180° yaw, a pitch) and sinks into it. Both are checked against the body's field when built (nb.py prints how deep the shallowest point is).
    - Flightless birds (`flightless`): no `flags.flight` and no `flyRot` on any part, so skeleton.js gives them no flight pose. The ostrich keeps its fold as plumes; the penguin's `flipper` is a flat paddle on wingL that flaps a little with the walk, and its `waddle` rocks the body once a stride. `toes2` is the ostrich's two-toed foot.
  - A spread wing is a thin slab (about 6% of its chord each side) of overlapping pieces from root to tip (no window at
    the wrist), its leading edge angled forward to the wrist and back to the tip, the hand's chord narrowing, colour
    bands just inside its underside for the underwing lining (the eagle's pale bar, the parrot's red), with a fine leading edge, round overlapping
    secondaries, primaries fanned over about 30 degrees behind the leading edge, and two covert tracts plus primary
    coverts over the front half. A folded wing is four tracts (coverts, greater coverts, secondaries, primaries, each
    over the one before) laid on the flank, the primaries' tips over the tail's base.
  - The peacock's walking train is slope tiers (one concave profile from the rump down to the ground: every tier's
    `curve` in proportion to its length) and ground tiers lying flat beyond, over plain underlay blades; its `display`
    variant is a four-tier fan of 102 feathers. Three tiers of short eyed coverts lie over the mass's end and the
    slope's start, so the eyes begin about 15 cm behind the rump. The world keeps three peacocks, and one of them (chosen by the town's
    seed) is in display (index.html, from `variantDef`, renamed "peacock" for his calls).
  - Budgets: every blade is 160 triangles near and 32 far, so the tracts keep only the blades that show (secondaries
    under greater coverts, a few lesser coverts on the slab). Every bird except the peacock is 11–12k/3k; the peacock is
    23k/5.7k walking and 25k/6k in display.

**The tiger** (34 shapes, 7.5k/2.5k triangles, built in about 1.7 s):

- **Trunk:** a long deep chest, a cream keel under it, a withers hump, a lean loin over a white belly with the loose
  belly-skin pouch, and a high rump.
- **Forelegs:** shoulder blades tilted back; a thick upper arm with a triceps bulge; a massive forearm over a flexor
  bulge; a short pastern; a big round paw.
- **Hind legs:** a heavy tilted thigh, the gaskin back to a high hock, and the metatarsus down to a paw.
- **Neck:** a deep, narrower-than-round neck with a white throat.
- **Head:** a broad, cheek-heavy head 10% larger than the rig's, with flared white cheeks and ruff (striped), white
  brows, an orange bridge and muzzle, white whisker pads and chin, a wet pink-brown nose, short rounded black-backed
  ears with cream insides, and amber eyes.
- **Tail:** the rig's own tail, kept and thickened, with rings and a dark tip.

It walks in the menagerie with the skin holding.

**Limits, for whoever authors the next species:**

- The trunk is rigid: the rig's trunk cuts all ride `body`, so the spine does not flex.
- Feathers are not in the field, so a feather never blends into the body.
- The angel's and griffin's `birdWing` vanes are not converted.
- `$` joints are rest positions: a shape on bone A written at bone B's joint rides A, not B.
- Where FOUR pattern groups meet within one triangle, three slots cannot hold them all and a slot is torn there.
  Give a limb one frame. The tiger's and the cat's tails still have a frame per segment (tailSeg0..9): most of what
  is still torn on them is there.

**Sharp parts: `horn` and `fin`** (2026-11-08, sharp.js; the schema is in the bodyspec.js comment). The field cannot
draw a POINT or an EDGE. A horn, tusk, claw or beak made of field shapes is a round cone sampled on the grid: its tip is
a blob a cell or two across, it is stepped wherever it is thinner than a few cells, and it blends into whatever it
touches. A fin, ear or fluke made of stacked flat ellipsoids is stepped along its edge (the dolphin's dorsal fin was 26
slices, its flukes 24) and bumpy across it. The two sharp types are explicit meshes like feathers and membranes. They
are never in the field and never blend, are skinned to their bone, and are built per LOD (the far mesh has about half
the rings and rim samples).
- **horn**: `pts` is a CENTRELINE, a centripetal Catmull-Rom through `[x, y, z, r, (aspect)]`. The first point is buried
  in the body (its end is closed), and the last is the tip: its radius is forced to 0, a true apex. The cross-section
  is an ellipse, `r` wide and `r × aspect` along `up`. It is carried along the curve by a rotation-minimising frame, so
  it does not turn unless `twist` (degrees, root to tip) says so. It can be `flat` on the −up side (a bill's closing
  face) and can have a `keel` (a ridge on +up). Rings are placed where the curve turns or the radius bends, not evenly.
  The normals are the surface's own. Colour is `color` fading to `tip` from `tipAt`. `bone2` and `blend` pass the skin
  to a second bone along it (a talon riding the toe and the claw).
  Used for tusks (boar, walrus, elephant), the horns of the ox, cow, oryx, impala, chamois, rhinoceros and
  carnotaurus (code/tools/creaturegen/sharp/horns.py: the field horn and its thin detail tip merged into one centreline), and the crane's and crowned crane's bills: the upper mandible `flat` 1 with a
  keel, the lower `flat` 1 the other way up, meeting along the commissure. The second pass (same folder: claws.py,
  teeth.py, spikes.py, antlers.py, bills.py) made every remaining pointed part one: the claws, talons and nails of
  mammals, birds, reptiles and dinosaurs (a theropod's hand a field finger plus a hooked claw; the hoof-nails of
  camels, hippo, rhino and capybara short flat shells with a rounded end -- the last two points close together); the
  teeth and fangs; the ceratopsians' horns and frill spikes, the armoured dinosaurs' spikes; the deer's and reindeer's
  antlers (each beam and tine a horn, a tine's root ON its beam's centreline at most of its girth; the reindeer's palms
  first flat horns, now `fin` sheets -- below); the unicorn's and blackbuck's spiral horns (a thin ridge horn wound
  round the main one: `twist` turns the ring's vertices but not its section, so a keel does not spiral) and the ram's
  coil (its growth rings relief in the horn, the radius raised and sunk every half pitch); and every bird's bill (two
  mandibles as the crane's, per-point aspect carrying the old outline; a duck's and swan's flat with a rounded end and
  a nail shell; the hornbill's casque a third horn). Two points of a horn at ONE place (a zero-length segment) give
  sharp.js a NaN tangent and the horn is drawn as a sheet across the scene: sharp2.py `dedup` drops them.
- **fin**: a SHEET. `root` is a line buried in the body. `edge` is the free rim from `root[0]` round to the root's last
  point, and its points may carry a bluntness `b` (default 1; about 1.8 on a leading edge). The rim is smoothed through
  the points and resampled by arc length, keeping the root's ends and `corners` (indices into edge: a fin's tip, a
  fluke's notch) exact. The rim is EXACTLY the authored outline.
  - Rows run from the root to the rim, closer toward the rim. The middle is relaxed (the rows keep their spacing), so a
    concave outline does not fold. `grid: "flow"` (2026-11-08, pass 2; the cetaceans' sheets, cetlib.py `fin_sheet`)
    instead solves the inside HARMONIC over the parameter rectangle (sharp.js `harmonicGrid`: weights from the row
    spacing and the column lengths, conjugate gradients per coordinate): the columns curve with the outline. Straight
    columns fanned out of a short root bunched into a line of slivers down a swept fluke or flipper, and that line showed
    as a ridge down the middle of every fluke -- the dolphin's "steppy" tail. `rootBy: c` shares the root out over the
    rim by its length weighted 1 / (distance from the root + c × the root's length) instead of plain length.
  - THICKNESS is a function of the distance d from the rim: `thick × tanh(slope × b × d / thick)`. So the rim is sharp
    everywhere, a broad fin is thicker than a narrow one, the tip is thinner than the root, and the cross-section is
    regular (an airfoil where the leading edge is blunt). `thick` defaults to 6% of the span and `slope` to .3.
    (2026-11-08, pass 2) d is a SMOOTH rim distance (sharp.js `smoothRimDist`): the true distance has a crease along the
    medial axis (two parts of the rim equally near) and so every blade had a ridge line down its middle. Instead u, the
    Poisson solution (-Δu = 1, u = 0 on the rim and the root's ends, the root row free: P1 finite elements, cotangent
    weights, CG); a = sqrt(|∇u|² + 2u) is the local half-width, τ = u / a², d = a (τ + τ²) -- the true distance near the
    rim, easing to 3/4 of it on the axis, smooth throughout; the bluntness `b` carried in harmonically. On a FAIRED sheet
    it is solved on the even grid and carried along each column to its bunched rows (cubic Hermite): solved on the
    bunched grid, its slivers threw spikes into the thickness. `thickBy: "rim"` keeps the raw distance. Every fin uses
    it (ears, plates, palms too).
  - Shaping toward `face`: `cup` (a hollow, as in an ear), `camber`, `curl` (the far part folded over, from `curlAt`).
  - `inner` is the face side's colour, and `innerRim` a band of `color` round it on that side (an ear's lining).
  - `rootBone` / `rootBlend` skin the rows near the root to a second bone.
  - `cup` is the distance to the rim SMOOTHED over the grid (relaxed, rim and root held): the raw distance has a ridge
    along the sheet's middle and creased every ear's hollow into a V.
  - `rim` (metres) is a band of `rimColor` (default `tip`, else `color`) round the rim on both faces, from `rimAt` of the
    way out (default all round): the zebra's dark ear edge, the giraffe's and kangaroo's dark far edge; `rimBack` (0..1, default 1) how strongly it shows on the back face (the
    fennec's white-haired hollow edge, only a little paler behind). `patFace`
    ("back" | "face") paints a `pat` on one face only: the zebra's ear striped behind, its hollow plain white.
  - THE JOIN (2026-11-08, `fair`: a radius, or `{ r, sink, reach, color }`): where the sheet leaves the body each face is
    the SMOOTH UNION of the sheet's face and the body's field. Every face point is marched out along the sheet's normal
    to where `smin(t - h, f(p + t n), r)` crosses 0 (h the half-thickness, f the body's distance: sharp.js `fairAt`),
    so the body swells out into the sheet with a fillet `r` wide and a regular cross-section. The RIM is never faired:
    the fillet fades out within `edge` (default [.2, 1.5] times `r`) of it, the face points eased back onto the plain
    face (`round` > 0, opt-in: within `round` r of the rim the march turns toward the rim's own outward direction, the
    rim rounded into the body -- sharp.js `fairFin`; off by default, as where a sheet dives into the body at a grazing
    angle its face points marched in-plane overtook the rim and folded) (2026-11-08: the old band where the two rims parted as they ran in made a flat wedge with a flap at each rim
    end -- the dolphin's "steppy" flipper root). The normal there is the union's own
    gradient -- the two normals mixed by the blend's share, exact for this blend -- and the paint, wetness and skin
    weights pass to the body's (bodymesh.js `fairContext`: the field's colour countershaded and mottled as the body's
    own vertices get it) by the same share. Extra rows are bunched where each column leaves the body (the degenerate
    root-end columns kept in their place among them). Deeper in, the face is drawn just under the body's surface
    (`sink` cells, along the BODY's normal there, not the march: a sheet lying close along the body, as a flipper does,
    meets it at a grazing angle, where a sink along the march slid sideways into a sawtooth), and wherever the skin is
    met well clear of the sheet's own face (from 1 to 1.5 `r`; horns 1.6-3) the face is drawn back down to its own --
    neighbouring points that met the skin near and far no longer spike. It replaced the field fillets (`finBase`,
    `flukeBase`, `pectPad`, `earBase` and the kangaroo's `earB` are gone), which ended as a rounded stump on the sheet.
    `swell: [t, len, slope]` thickens the sheet toward its root (t, held 40% of `len` from it, gone at `len`): a fluke's
    middle as deep as the stock it leaves. Its wedge is on the SMOOTHED rim distance (as the cup's) and it meets the
    sheet's own thickness by a smooth max (a third of the greater, none at the rim): the raw distance's medial ridge and a
    plain max creased the underside of every fluke where stock met sheet.
  Used for the ears of the boar, zebra, kangaroo and giraffe (cupped, with an inner colour, faired), and
  for the dolphin's, orca's and humpback's dorsal fins, flippers and flukes. The flukes are ONE sheet rooted across
  the stock, round both tips (corners) and the notch (a corner); its root's ends lie ON the leading edges (2026-11-08,
  pass 2: the humpback's were 10 cm ahead of them, the rim ran back along the stock into a concave corner and the sheet
  folded there -- `fluke_sheet_blade(root_x="le")`), and the stock tube ends where it is down to the flukes' swollen
  depth (the orca's ran on past it and its flanks stood above the thin sheet as a rounded lip). The humpback's knobbed flipper edge and serrated fluke
  edge are in the outline itself. The cetacean helpers are in code/tools/creaturegen/sc/sea3/gen/cetlib.py (`fin_sheet`,
  `dorsal_sheet`, `flipper_sheet`, `fluke_sheet2`, `fluke_sheet_blade`). Also (2026-11-08) for antler PALMS and for PLATES and CRESTS:
  the reindeer's crown, bez palm and shovel (code/tools/creaturegen/sharp/caribou.py: each a sheet in its own plane, rooted
  along the beam or the tine it spreads from -- that horn flattened there by a per-point aspect with `up` the plane's
  normal, so the two are flush -- `swell` as thick as it at the root, `slope` ~1.2-1.6 so the middle is a flat slab and
  the thickness has no medial-axis crease; each tine a horn in the plane rooted inside the sheet behind its base on the
  rim, the rim flaring in onto the tine's sides; a fan rooted ACROSS a stem's end streaked and crumpled -- the rows
  converge on a short root -- so a palm is rooted along its stem and one-sided), the stegosaurus's plates and the
  dilophosaurus's crests (sharp/plates.py: rooted on the back measured with fd.mjs rays, `fair`, `swell`, an apex
  `corner`, the plates grooved by `finrays` in a frame of their own whose origin is below the base; 19 fins add up:
  `n` 72 / `across` 8 / 7 fair rows made the animal 106k tris, `n` 20-40 by size / `across` 4 / `fair.rows` 3 make it 40k).
- A horn takes `fair` too (2026-11-08: a ROOT FLARE): each ring's spokes reach out to the smooth union of the horn and
  the body, smoothed round the ring and never sunk, with rings bunched where the horn leaves the body; a ring whose
  centre is deeper than its radius is left alone. The paint is the body's below ONE LINE round the horn: where each
  spoke's share of the body falls through half of `fair.skin` (default .3), smoothed round the ring, and never lower than
  a little past where that spoke comes out of the skin (so the horn's edge on the body's facets is skin on skin). Until
  2026-11-08 it passed vertex by vertex by the share itself, and the spokes that just caught the body and those that just
  missed it painted a ragged collar of blotches up the ox's horn. A gum round the boar's tusk, the elephant's lip round its tusks, a boss at
  the base of the ox's, cow's, oryx's, impala's, chamois's, rhinoceros's and carnotaurus's horns
  (code/tools/creaturegen/sharp/fair_bases.py; it also re-placed the boar's tusk, its root deep in the jaw, out from under the
  upper lip and standing clear of the snout).
- Both take `pat`. A detail with a pattern and no frame of its own is painted in the frame of the nearest field shape
  with the same pattern, so a sheet's spots are the size of the body's. A `membrane`'s pattern name is now resolved
  too: the whale shark's tail spots.
- `mirror` twins them across z on the twin bone (root, edge, face, pts, up, bone2 and rootBone mirrored, a twist turned the other way): the twin's vertices are the exact reflection (checked).
- They do not count as "something to sculpt": an overlay still needs field shapes.

**Whiskers** (`type: "whiskers"`, 2026-11-08; bodyspec.js `whiskerStrands`, sharp.js `strandMesh`). One shape per group
of vibrissae, expanded where the overlay is placed into `rows` × `per` horn STRANDS (`strand: true`) and mirrored. A
strand is a horn mesher's light cousin: `sides` round (default 3), `n` segments past the skin (default 3), no fair,
skinned to its bone alone, its first point buried and its last an exact apex. It costs about 21 triangles, so a cat's
whole face (12 mystacial and 3 brow whiskers a side) is about 630. It is drawn on the NEAR mesh only (`far: true` to
keep it): past a few metres a whisker is a tenth of a pixel across and would only sparkle.
- `at` is the pad's centre, a little under its skin (the left one; it may name a joint). The roots form a grid round
  it: `gap` [along the row, between the rows], on the skin's tangent plane when `normal` is given (a muzzle that
  narrows toward the nose then has its front roots no further out than its back ones), otherwise square to `dir`.
  `along` turns the rows (a brow's runs along the brow's slope). Each root is buried `bury` (default 4 r) back along
  its own line.
- Direction: `dir` is the fan's middle line. Each row pitches from `fan[0]` (the top row, degrees up) to `fan[1]` (the
  bottom row), and each strand sweeps from `sweep[0]` (the front one, degrees back around the up axis) to `sweep[1]`
  (the back one). `len` is [front, back] times `rowLen` [top, bottom]. `droop` sags the tip (a share of the length) and
  `curl` bends it toward the snout (a cat's forward arc). `jitter` (degrees) and `seed` keep the grid from looking
  combed. `r` is the root radius; the strand tapers to 0. `color`, `tip` and `tipAt` work as on a horn.
- Strands are details, so they never enter the field. bodies.js keys a shape on the field alone, so the coats and
  variants of a species still share one mesh (the fox's arctic and fennec looks, the cat's eight coats). A young or
  scaled look scales them (`bury` is among the overlay's lengths).
- Authored per species by code/tools/creaturegen/sharp/whiskers.py, one table with the audit. It finds `at` by a ray from a
  seed inside the head along `dir` to the skin (wprobe.mjs), and `normal` from the field's gradient there. Its
  `--check` reports every strand's buried root and skin point against the field. Felids get white or ivory whiskers,
  four rows fanned out of the pad with the back ones longest, plus a brow tuft of three. Canids, rodents, mustelids,
  the hedgehog and the red panda get fewer and mostly dark ones. The seal gets a pale fan and two brow whiskers. The
  lion's and tiger's `at` is written over their head params (the pad's own expressions plus the offset, lengths × `hs`),
  so the lioness's bigger head carries them. The rat's, weasel's, seal's and porcupine's hand-placed cones and tubes
  were converted. The walrus keeps its own grid of thick cones: its moustache covers the whole front of a muzzle too
  curved for one root plane.

**Sweeps: a long neck or a thin tail as one tube** (`type: "sweep"`, 2026-11-08; sculpt.js `sweepCurve` /
`prepareSweep`, sharp.js `sweepMesh`, bodyspec.js `sweepSkin` / `splitSweep`; the schema is in the bodyspec.js comment).
- WHY. A swan's neck written as three tubes (neckA, neckB, neckC, one per bone) was a string of beads. Where two tubes
  overlap, the smooth union of two surfaces that nearly agree is fatter than either, by up to k/4. The swan's field
  was 56 mm across at the neckA/neckB join where both tubes said 47, and 46.5 at neckB/neckC where they said 40. The
  Catmull-Rom radius of a tube also overshoots before every narrowing. A cat's tail written as 18 blended cones at
  2.4 to 4.5 grid cells across was faceted, lumpy at the root and blunt at the tip.
- WHAT. One shape for the whole run. Its centreline is a centripetal Catmull-Rom spline through `pts` (no cusps or
  loops), sampled 8 to 64 times a span (finer where it is thin). The radius is a monotone cubic over ARC LENGTH
  (Fritsch-Carlson), so it is C1 and never swells past its neighbours. Its distance is the exact union of the round
  cones between the samples (a canal surface). With `aspect` (an ellipse), it is the section's distance at the nearest
  foot, in a rotation-minimising frame started from `up`. Samples are grouped 8 to a bounding sphere, so a point far
  away costs one test a group. One sample costs about 2.5 times a tube's (200k samples: 253 against 97 ms).
- SKIN. `bones` is the rig chain it rides, root first. bodyspec.js `sweepSkin` finds where each later bone's joint
  falls along the curve (the knots). Every point of the surface (field vertices through the prim's `atf`, and the
  detail rings) is weighted from one bone to the next across a smoothstep `blend` x radius wide. So the neck bends
  with the bones and has no seam at a joint. The swan in flight and a walking cat were checked.
- FLIGHT NECKS. A bone turned rigidly keeps the curve of the stretch it carries, so turning an S-shaped neck's bones
  aloft drew a wave with a kink behind the head. Two options move the hand-offs off the joints: `knotsAt` (shares of
  the length where each bone takes over, put on the rest curve's bends) and `spread` (each hand-off widened to that
  share of the gap to its nearer neighbour, so the turn is shared out along the neck). `bones` may start with "body",
  so the root is handed from the body to the neck and not torn off it. Nothing moves at rest.
  code/tools/creaturegen/sweep/flynecks.py sets these and the parts' `flyRot` together for the swan, goose, crane, stork,
  flamingo (given a third neck bone, `neck3`), ibis and spoonbill. The values were searched with the flight centreline
  skinned through skeleton.js's flight pose: its stretches run from -6 degrees at the root to +2 at the head, a slight
  sag. The heron flies with its neck folded and was left alone.
- THIN ENDS. The field cannot draw a tube under about 2 cells across. bodyspec.js `splitSweep` cuts the sweep where
  its radius falls under `thin` cells (default 2). The part before the cut stays in the field and blends into the
  body. It is shrunk by `shrinkBy` (8%) over its last 2 radii, under the detail. The rest is drawn by sharp.js
  `sweepMesh` as exact rings: their count set by the bend and the taper, their sides by the girth in cells (6 to 16
  near, 5 to 8 far). It ends in a hemisphere cap, or with `end: "point"` it eases to a point. A sweep that is thin all
  along is all detail. Paint (`color`, `bands`, the shade and mottle) goes through the same `fairCtx.paint` as a fin's.
  Its `hair` is carried onto the rings, so the tone does not change where the field part hands over (the dog's tail).
  A band from 0 or to 1 has no edge there: a dark tip stays dark over the round cap to its pole.
- PATTERN. A sweep's `pat` is laid in a frame that BENDS with it (bodymesh.js `sweepFrame`). "Along" is the arc
  length and "round" is measured from `v` carried along without twisting, so a curled tail keeps its rings square.
- SHARING. Its shape lengths (`knots`, `cut`, `shrink`, `bandEdge`) are in bodymesh.js LEN and `bands` is in PAINT. So
  coats and variants still share one shape. `mirrorOf` compares sweeps too, so a body stays half-meshed.
- AUTHORING. code/tools/creaturegen/sweep/necks.py merges a bird's neckA/neckB/neckC tubes into one sweep. It divides the
  radii by the square root of the aspect (1.1) to keep the area. tails.py joins a mammal's tail cones or tube into one
  sweep: the commonest colour becomes its colour and the others become `bands`. Both append a note to `_about`.
- COST, measured (node, one build): the swan built in 769 to 827 ms before and 790 after; the cat in 2.1 to 2.5 s
  before and 1.7 to 1.8 s after (one sweep and a detail tube in place of 18 blended cones).

**A membrane** (`type: "membrane"`, 2026-11-06; the pteranodon's wings): a skin stretched between bones, drawn as
explicit geometry (a detail, never in the field), two-sided `r` apart (bodymesh.js membraneMesh).
- `pts` are its points where the rest pose puts them, `tris` three indices a face, `bones` a list of ids, and `skin` one
  entry a point: an index into `bones`, or `[i, j, t]` for 1 - t of bone i and t of bone j. Optional per point: `tone`
  (scales the colour) and `nrm` (the normal outright). `mirror` puts the twin on the twin bones, its faces wound back.
- Optional `under` scales the colour of the side the normals point away from (the pteranodon's 1.3: a wing lighter from
  below, as if lit through).
- The pteranodon's skin is a grid of streamwise CHORDS (its generator: scratchpad sc/ptero/gen.py, round 2). The root
  chord (shoulder to hip) rides `body`, on the axis the whole wing beats about (one bone, `wRoot*`), so it never leaves
  the flank.
- A FREE chord (its trailing end loose: forearm, metacarpal, wing finger, the propatagium) FURLS. It has one bone T of
  its own, a child of its leading bone, hinged about one chord-length above the chord's middle. T is in line with the
  leading bone aloft and turned back at rest (its flyRot undoes that). Each point is skinned `[lead, T, w]`, with
  w = u (1 - W / l), and its rest point is solved so that this blend carries it exactly onto its flight position.
  With w = u the whole chord would close onto its leading point. The W/l short of that leaves a strip W wide beside
  the bone (5 and 3 cm, alternately: pleats).
- A chord whose trailing end is on the LEG (humerus to thigh and shin, the skin ending at the ankle) is skinned
  `[arm, X]`. X is a bone of its own, a child of the leg, that is in line with the leg aloft and swung up at rest to
  lay the chord beside the arm. Its rest turn is searched (within 60 deg of the arm's own) for the shortest rest chord,
  so the blend stays well conditioned.
- Aloft every point is where the generator meant it, bar the flight's bob (sc/ptero/t_pose.mjs checks it).
- A furled skin has no sound normal at rest. Pass `nrm`: the flight normal carried back through each point's own
  blended skinning (M_w^-1 n). Without it, the creases shade as dark blotches in flight.
- A WING OF PANELS is one membrane too, never a plate a panel (2026-11-08, the manticore: tools/creaturegen/var/isl/
  mantwing.py). It was 22 `tri` plates a wing, each on a bone of its own: plates on different bones pose apart, and every
  shared edge opened into a sliver aloft. Now each wing is one sheet whose neighbouring panels SHARE their edge's
  vertices, so no pose can open a seam: a fan of rings from the wrist (a point between two fingers rides both by its
  angle) and one from the shoulder (riding `[wRoot, last finger]` by how far it lies from the root line toward that
  finger), meeting on the last finger's spoke. Rest points solved from the spread pose as above; `wRoot` is the body's
  frame aloft and folds the root strip up against the flank at rest.


## Memory: the game back near 2 GB (2026-11-25)

A world's load peaked at ~3.5 GB (the browser's processes together) and three loads were killed by the system's OOM
killer on this 7 GB machine. Measured (the modern town, seed 7, default flags; scratchpad probes: every typed array of
256 KB or more recorded with its stack, the live ones summed after gc, a FinalizationRegistry -- a WeakRef keeps its
target to the end of the job and itself ran the page out of memory), the cuts:

- **The animals** (fauna.js, assets/world/fauna.json; docs/world.md): one of every species in every world was ~840 MB
  of sculpted skinned bodies. A world now has its period's region's animals: ~30 species of 130.
- **The tile array's CPU copy** (archmat.js, above): 208-310 MB, and a 600 MB spike at each growth -- gone.
- **The pregen tiles** (pregen_tiles.js): loadPregen decoded every tile the world's buildings might use -- the modern
  town 649, ~700 MB of canvases -- before the first went into the array; ~210 ever did. Now the PNG files are held
  (~85 KB each) and one is decoded (fflate, synchronously) when a finish first asks for it; the rest are let go once
  the world is built (`releasePregenTiles`). pregen.js is not edited: its source is hashed into every section of the
  cache, so the store stands in for `PREGEN.tiles` instead.

| modern town, seed 7 | peak | settled |
|---|---|---|
| before (2026-11-24) | ~3.5 GB | ~3.0 GB |
| now, default flags | 2.70 GB | 2.10 GB |
| now, ?shadows=0&trees=0&forest=0... (the lite checks) | 2.78 GB | 2.25 GB |
| + the pools and heads below, default flags | 2.55 GB | 2.13 GB (the page 1.40) |
| + pregen tiles decoded straight into layers (docs/pregen.md) | 2.47 GB (the page 1.75) | 2.10 GB (the page 1.38) |
| + the merged buildings' arrays let go (below) | 2.5 GB (the page 1.85) | 2.01 GB (the page 1.32) |
| + workers closed when idle, less load garbage (below) | 2.29 GB (the page 1.72) | 1.87 GB (the page 1.28) |
| the same, a second load (IndexedDB warm) | 2.33 GB | 1.87 GB |

Then, the same day:

- **The batched pools keep no shapes** (batchpool.js): a pool held each shape's own geometry to add again when it
  grew -- 94 MB beside the near heads' pool. A growing pool now cuts each shape out of the old mesh's arrays; of each
  geometry it keeps a stub (counts, bounding sphere, `userData`: architecture.js itemBudget).
- **Smaller starting room**: the far heads' pools 2^16 vertices (were 2^18: three of them held 19 MB each for one
  or two heads), the very far bodies' 2^15 (BATCH.verts; 12 MB for 5.6k vertices).
- **The near heads indexed** (heads.js `indexedGeometry(geo, built, true)`, as the far ones were): 1.9M vertices for
  109 heads, 104 MB, now 470k, 60 MB. Lossless -- a corner's vertex is shared only with corners of the same group and
  source vertex, which carry the same values; a wardrobe.html close-up differs by 0.18 of 765 on average.

- **The merged buildings' arrays let go once on the GPU** (merge.js `mergedArraysSweeper`, index.html at `__ready`):
  three keeps every attribute's CPU copy all game. Three seconds after ready the merged meshes are uploaded at once
  (`compileAsync`, their frustum culling off for that pass -- it uploads only what it would draw), then every
  attribute but the position (raycasts) is emptied; `count` stays. A hidden mesh waits, swept every 10 s until drawn:
  71 MB in the modern town.

- **The peak is after `__ready`**, not in the build: the page climbs ~450 MB in the 10 s after it while the animals
  are dressed, the far faces built and nature placed -- ~940 MB of JS objects made in those 10 s (a sampling heap
  profile, garbage included), then collected. Cut: the **body and face workers close when idle** (bodies.js 3 s,
  heads.js 5 s after their last job; a later job starts them again -- a worker's heap otherwise stays the size of its
  biggest job all game, 100-250 MB of the settled size); **paintedGeometry writes typed arrays of the known size** (it
  pushed into plain arrays and copied them: 80 MB, the far faces); **a body's bounding sphere once a shape, from its
  positions** (bodies.js sphereOf; three's computeBoundingSphere read every coat through the interleaved getters: 40
  MB); **bodyspec's grid bounds once a shape**, not six times (50 MB). Left for the next round: the per-frame garbage
  (skeleton.js writeAnimal ~3 MB/s, index.html findInteraction, driving.js corners) -- young garbage, collected cheaply. After these the 10 s after ready make ~740 MB of JS
  objects (was 940), none over ~40 MB: skeleton.js writeAnimal per frame, nature's placement (burrows.js
  terrainSampler, index.html clearOfStands, nests' blockMesh), BatchedMesh's first bounding sphere of each shape.
- **The per-frame garbage, then (2026-11-25):** skeleton.js `legPose` hands back one reused array and writeAnimal reads
  `baseRot` and a hinge's limits by index (array destructuring made an iterator per part per frame); index.html
  `clearOfStands` loops with squared distances (hypot and two closures per tree, thousands of calls in nature's
  placement); driving.js skips a pair of lane cars before building their boxes, and two cars further apart than their
  bounding radii (`c.rad`). Frame cost down; the peak is not: 2.34 GB against 1.85 settled, within run-to-run noise of
  2.29. **Why the peak stays ~0.45 GB over settled:** V8 lets the heap grow about half past what was live at its last
  full collection before it runs the next one, and `usedJSHeapSize` settled is ~920 MB, of which only ~190 MB are JS
  objects -- the rest is geometry arrays three keeps after upload (516 MB; the skinned bodies' 251 MB of it). Those
  cannot simply be emptied as the merged buildings' are: bodies.js `vshape` reads a look's attributes the first time a
  body goes very far, at any time in the game. The next cut, if wanted: copy every look into the very-far batch when it
  is made, then empty its non-position arrays once uploaded (as merge.js mergedArraysSweeper).
- **The bodies, then (2026-11-25):** (1) **a look's near mesh is made when a body of it first comes near**
  (bodies.js `nearOf`, LAZY_NEAR; `?lazynear=0` as before): the near level is drawn within ~4 m and is two thirds of a
  look's triangles, and the town's ~90 looks built it at once. kindOf now makes the far levels; the near one is read
  again from IndexedDB (`built`) the first time `place` wants it, the far level drawn till then. Scene geometry 516 ->
  263 MB; settled -140 MB in a same-session A/B (2061 -> 1922). (2) **The worker packs each level as the GPU takes it**
  (bodypack.js `packBody`: the GEO and PAINT interleaved arrays and the bounding sphere; bodies.js `geometry` wraps
  them, and still interleaves an unpacked level -- an older cache entry, ?halfdraw). (3) **The paint's arrays let go once
  uploaded** (bodies.js `sweepPaint`, every 10 s; the near and far levels -- the very far one vshape copies): little so
  far, ~7 MB, since most looks are never drawn near. The renderer's PEAK did not fall (~1.72-1.78 GB): it is V8's
  heap growing to ~1.5x what was live (usedJSHeapSize ~830 MB after a GC, ~1.3 GB before the next). `Runtime.getHeapUsage`
  after gc: 216 MB of JS objects, 595 MB of array buffers; of the buffers over 256 KB still alive (scratchpad
  bigbufs.js: the typed-array constructors wrapped, their prototypes' `constructor` pointed at the wrapper or three's
  vertex formats break): batchpool's BatchedMesh arrays ~90 MB (its working copy -- new shapes are written into it and
  a growing pool copies out of it), plants bakeSprays 42 MB, the merged positions and indices 48 MB (raycasts).
  Each is a redesign of its own; none is done. (The browser process itself read 100 MB more in every run this
  afternoon than this morning, both arms of the A/B alike: compare runs from one session only.)
- **Baked textures let go once on the GPU, and two body workers (2026-11-25):** gpuonly.js -- a texture marked
  `gpuOnly` (the plants' spray atlases and barks, code/js/plants/bake.js; the meadow flowers' atlas, code/js/plants/flowers.js) has its
  pixel array emptied once three has made it on the GPU (three's Textures.updateTexture returns early for a texture
  made and not changed since, and nothing else reads `image.data`; width and height are kept). With the bodies' paint
  (index.html runs both every 10 s) ~60 MB let go; the renderer settles ~70 MB lower (1229 -> ~1160 MB). And the body
  workers are **two, not four** (bodies.js WORKERS; `?bodyworkers=N`): each is a heap of its own in the page's process
  while it dresses; over three runs each the tree's peak was 2.48 GB with two against 2.69 with four, the animals
  ready 15.8 s after __ready against 14.7. Peak now ~2.45-2.5 GB in this session's runs (whose browser process reads
  ~100 MB over this morning's); of it Chromium's own processes (browser, GPU, network) are ~650 MB.
- **What three kept of the pieces merged away (2026-11-25):** ~2100 furniture and finish meshes (~90 MB of arrays, and
  their GPU buffers) outlived merge.js all game. The holder: the sun-shadow bake (sunshadow.js) draws the buildings
  before the merge, into shadow-map targets kept all game; three keys a render context by its target and the context
  keeps its camera, so the one-off sun camera -- and with it the (scene, camera) render list, its last items every
  piece it drew -- never went. gpuonly.js `forgetView(renderer, scene, cam)` draws that view once more with no layer on
  (into a 1x1 throwaway target), leaving the list empty; the bake calls it for both maps and the CPU copy. And three
  keeps a render object per drawn mesh listening on its material, so a mesh drawn with a shared material lives until
  that material is disposed: `trackRenderObjects(renderer)` (index.html, after init) notes each object's render
  objects, `release(o, { geometry })` disposes them (and the geometry: `geometry.dispose()` alone only clears their
  attribute cache); merge.js releases every piece it joins away (the geometry when no mesh still draws it). Peak
  ~2.48 -> ~2.27 GB (three runs: 2234 / 2306 / 2284), settled tree ~1.87 -> ~1.76 GB. Found by Runtime.queryObjects
  (every live Mesh not in the scene), then switching passes off (`?sunshadow=0`: none left over).
- **The same round, further (2026-11-25):** batchpool.js -- a retired (outgrown) pool is `release`d before it is
  disposed (its render objects would keep it), and the vertex and index room double each on its own (the near heads'
  indices drove both: 1 M vertices made for 470 k used -- 52 -> 26 MB). gpuonly.js `uploadsByWrite(device)` (index.html,
  default; `?upload=map` the old way): a buffer three makes `mappedAtCreation` is filled by queue.writeBuffer instead
  (GPU process 25-50 MB lighter at the peak). Garbage cut where it was per call: findInteraction (ten times a second:
  a `some` closure per caller, two arrays per lift -- now after the reach test, and without), claimedAt / claimD (a
  loop, no destructuring: asked thousands of times while nature is placed). Now: peak ~2.25-2.33 GB, settled ~1.70.
  **Where the rest of the peak is:** after ready the live set is flat -- ~205 MB of JS objects, ~370 MB of ArrayBuffers
  (forced gc every 3 s) -- while the renderer peaks ~1.6 GB: V8 lets its old generation grow to ~1.2 GB of mostly
  garbage before the major GC ~15 s after ready (the JS heap at the peak about equals all allocated since ready, ~1 GB
  in 18 s by a sampling profile with collected objects: animal posing, nature placement, the frame's own). A page cannot
  set V8's growing factor; what lowers it is less allocated in those seconds, or less live while the town is built (the
  limit is set from it). Chromium's own processes are ~650 MB of the rest.
  **Tried and left out (2026-11-25):** asking V8 for a major GC by a large ArrayBuffer made and dropped (every 3 s after
  ready on the page: no change, 2269/2324 against 2264/2258; after each job in the body workers: 2139/2265 against
  2207/2215, the animals 2.5 s later); body workers replaced after 2 or 4 jobs (their heaps' garbage with them: peak
  ~70 MB lower, the animals 6 s later -- each new worker loads and warms its code again). The peak builds while the
  animals are dressed (ready+2 s to +16 s, the renderer 1.33 -> 1.57 GB); the workers' heaps are in the renderer.

(Chromium's own processes -- browser, network, GPU -- are 450-700 MB of it, the browser's alone 70-220 MB from run to
run.) Left: the merged buildings' positions and indices (raycasts), the pools' doubling slack, and the
load's churn (the peak: the page ~1.85 GB while building, 1.40 GB after). Not a cut: an animal's coats already share
its shape's buffers (bodies.js `geometry`: only the paint buffer is a coat's own).

## Memory, counted with the GPU's (2026-12-02)

**What was not counted.** This machine's GPU is part of the processor (512 MB of its own); what WebGPU allocates past
that comes out of system RAM as GTT (`/sys/class/drm/card1/device/mem_info_gtt_used`), charged to no process and no
cgroup. The figures above were the browser processes alone. Counted with the GPU's growth, the modern town (seed 7)
peaked at **~3.7-3.8 GB** (processes ~2.3 GB + GPU ~1.5 GB). Probe (scratchpad, not shipped): the browser tree's PSS
and the GPU's GTT+VRAM growth sampled together, one load at a time under a 2.9 GB cgroup cap.

- **The old tile array came back (gpuonly.js `retire`)**: three r185 takes a sampled texture's binding from its node
  when the material is built, so a render object made after the finish tiles' array grew (archmat.js swaps
  `TA.node.value`) made the disposed old array on the GPU again -- 341 MB held all game. `retire(t)` shrinks a texture
  to one texel (one 4x4 block if compressed) before disposing it: whatever makes it again makes that.
- **The finish tiles compressed (BC1)** (archmat.js, bc1.js, bc1_worker.js; `?tilebc=0` RGBA as before): 288 layers of
  512 x 512 RGBA with mipmaps were 384 MB of GPU memory; as BC1 (`bc1-rgba-unorm-srgb`, the device's
  `texture-compression-bc`) 48 MB. The tiles are read for colour only (`finishTexel` .rgb). bc1.js is the stb_dxt-style
  quick encoder -- the block's principal axis, its extreme texels, one least-squares refit -- with mipmaps made on the
  CPU, each a 2 x 2 mean in linear light (a compressed texture cannot be drawn into). 40.4 dB on a layer, a street
  view 45 dB against RGBA; ~36 ms a layer in two module workers that close 3 s after their last layer. A layer's own
  pixels (a pregen tile decoded, a worker's) are handed to the worker, not copied.
- **The load's garbage** (all output-identical, checked against the old code): code/js/arch/finish.js `groundBelow` and
  `cutByInteriors` (no array per triangle or plane), code/js/arch/solid.js `heightOver`/`upFacing`, architecture.js floor and
  wall tests (index loops) -- every finish fingerprinted before and after (217 identical, finishPieces 189 -> 106 s
  over them); code/js/plants/mesh.js `woodMesh` COUNTS a pass's triangles (its rings and sides fix them) and builds only the
  pass that fits -- a big tree built up to nine (1980 cases identical, 6.5x faster); code/js/plants/bake.js `bakeBark` on three
  numbers, not arrays (220 barks identical); batchpool.js gives three each shape's bounds before `addGeometry` (it
  walked the pool's arrays for them, a boxed number a coordinate: ~200 MB of garbage in the 15 s after ready). All
  allocation to ready+15 s: 15.7 -> 9.7 GB.
- **Dead ArrayBuffers** (the biggest part of the page's peak): an ArrayBuffer's memory goes back only when V8 finishes
  a full collection, which a page with a ~250 MB JS heap seldom starts -- and whose last step waits for the page to
  yield. At the load's peak ~900 MB of buffers were held, ~360 MB of them live. Cuts: **gpuonly.js `drop(view)`** detaches
  an array nothing else holds (`ArrayBuffer.transfer` to nothing: freed at once) -- the batch pools' outgrown arrays,
  merge.js's own joins when joined again (mergeAcross of mergeStatic's: `MADE`), the canvas readback of a spray atlas
  (whose bleed copy is now flipped in place and used as the texture), the body levels a look does not keep
  (bodies.js `dropLevels`: the near one LAZY_NEAR leaves for later, once its IndexedDB copy is written); **a breath in
  the build** (index.html `breathe`, `?breath=0` to compare): the buildings' loop yields every 4th building, and after
  the flora and the villagers -- 2607 MB mean against 2781 (three pairs), __ready no later; **one body worker**
  (bodies.js WORKERS; `?bodyworkers=2`): 2579 against 2751 mean over five pairs, the animals ~3 s later.

- **The sun's shadow maps** (sunshadow.js): their colour targets -- drawn, never read, 3072^2 and 2048^2 RGBA, 52 MB
  of GPU memory -- are `retire`d once baked (three destroys a render target's texture on its own `dispose`), and the
  depth is 16 bits, not 32 (`UnsignedShortType`: the light's ~500 m range in 8 mm steps against a ~30 cm bias; a
  same-view shot against 32 bits differs only where the wind moved the leaves): 26 MB more.

- **The plants' spray atlases as BC3** (code/js/plants/bake.js `SPRAY_BC`, bc1.js `bc3Levels`, `?spraybc=0` RGBA as before): a
  town's ~17 atlases (1280 x 512 RGBA with mipmaps) 50-57 -> 12-14 MB. BC3 keeps the leaves' alpha (eight steps
  between a block's two ends: 43 dB on a test atlas); the levels are made in a worker and the texture is blank --
  leaves not drawn -- for the ~0.1 s till they come back. bcpool.js is now the one pair of block-compression workers,
  the finish tiles' and the atlases'.
- **Only the pattern tiles asked for** (textures.js): bakeTiles drew all 13 (five 1024^2, 43 MB with mipmaps); now
  those a material has asked for, and the rest when one does (`tileTexture`) -- 18-22 MB in the modern and medieval
  towns.
- **Normals packed** (merge.js `packedNormals`, `?packnormals=0` floats as before): the merged meshes' normals as
  snorm8 x 4 (the shaders read `attribute("normal", "vec3")` either way; nothing on the CPU reads a merged normal):
  vertex buffers 140 -> 127 MB in the medieval town, a same-view shot alike.
- **Freed at once** (gpuonly.js `drop`): merge.js's own concat arrays once uploaded, a `gpuOnly` texture's pixels --
  not at the next full gc. The flower atlas lets its 8 MB canvas go once read (code/js/plants/flowers.js; nothing showed it).
- **Less garbage in the build** (all output-identical, compared byte for byte over every finish, item, face and
  plant): code/js/arch/finish.js grows its groups in Float32Arrays (they were JS arrays of doubles, copied as they grew) and
  works out `mixed` -- the checks' report -- only when asked (`mix: false` from architecture.js); code/js/plants/mesh.js `Geo`
  the same (positions and normals 64-bit: smoothNormals reads them); face.js fills its membrane's free nodes in place
  (two new arrays a node a sweep, 120 sweeps); items.js loft works out each station row once. finishPieces 9 % faster.
  What a load allocates in all (Chromium's sampling profiler, collected objects included): ~7.4 GB, the
  buildings' finish ~1.1-1.4 GB, the items (cars, furniture) ~1.7-2.5, the faces ~1.5, the plants ~1.4. A full gc
  comes when V8 decides: the same load peaks 2.35-2.65 GB by when it does.
- **Near faces in the worker** (heads.js `shapeOf`): a face pregen/ lacks was built on the main thread at once --
  ~35 MB of garbage each (the field, the hair, the hollows, the smoothing), 42 of them in the modern town's last
  seconds of loading. Built in faceworker.js now, near as far, its heap its own and gone when the worker closes; the
  head waits the moment it takes, as a cached one does while fetched. Only where there is no worker is one built here.
- **Scratch let go at once** (a typed-array tracker over a load: which arrays were collected, which detached):
  the finish's and the plant meshes' outgrown and copied-out buffers, the spray bleed's ring values, a decoded PNG
  once on its canvas, a face's painted and indexed arrays once copied into the heads' pool (not the shape's kept
  smoothing) -- ~150 MB that waited on the full collection.
- **A car built once per paint** (code/js/arch/assemble.js `itemSplitOf`): each car of the traffic was built afresh, ~170 ms
  and ~20 MB of garbage, and kept its own arrays all game -- but a car's seed changes only the paint it draws (car,
  saloon, taxi, van: one geometry over every seed). The item's own picks are drawn from the seed there and the build
  kept by path, params and paint; the copies share its arrays, each with its own pivots.
- **What stays after the load, slimmer** (Chromium's sampling profile of the live heap after a gc): a plant variant
  kept its whole skeleton once meshed -- branches, cards, twigs, ~45 MB in a medieval town -- read after for its height
  alone (code/js/plants/render.js: a stub of the height and the trunk's line, grove.html's); a person wearing a necklace kept
  the neck's fit, 48 meridians sampled down the neck, ~0.3 MB each, though jewels.js reads its key each frame and its
  surface once (people.js `keptFit`: the key, the surface made again when asked, into one slot -- the same numbers);
  the pregen wall fields' cells share their interval lists (index.html after loadPregen: the cells along a wall hold
  the same list; ~33 MB in a Roman town).
- **While playing** (two minutes walked round the town after the load: the page's major-collection garbage sampled,
  Chromium's `includeObjectsCollectedByMajorGC`): 295 MB in medieval, then 145. The sim's tracks kept each tick's
  snapshot arrays as prev and cur, long enough to be promoted (index.html `tracksSnap`: copied into the track's own two
  buffers now, 115 MB); the plant field's update ranges and stats were made anew each frame (code/js/plants/render.js: kept);
  every buffer three uploads when a building, a face, a body is first drawn left its staging ArrayBuffer to the next full
  collection (gpuonly.js uploadsByWrite: `transfer(0)` once written). What is left is three's own (its bind groups'
  update, ~46 MB). Live growth over the walk is ~28 MB: no leak.
- **Pool normals packed**: the batch pools (batchpool.js `packed`: the faces near and far, the tools, the flowers) take
  their shapes' normals as four signed bytes, as the merged buildings do -- the head pools are ~100 MB kept on the CPU
  and on the GPU both. The same frame times (16.7 ms median); `?packnormals=0` as before.
- **Near heads only for the near** (heads.js place): every face's near shape was made first, whatever its distance --
  the near pool held the whole town's heads (211 after a walk, 737 000 vertices, 68 MB on the CPU and as much on the
  GPU) for the few within FAR.out (10 m). A face seen far takes its far shape; till that is made, its near one if it
  already has one, else no head for those frames. After the same walk: 3 near shapes, 9 000 vertices.
- **A pool's bounds given** (batchpool.js): three walked a pool's whole room for its geometry's sphere -- 262 144
  vertices of the very-far bodies' pool, each time it grew -- to sort it by; drawn unculled, it gets one up front.
- **Small GPU buffers stay with the allocator** (index.html flowers/mushrooms): Dawn cuts buffers of 4 MB or less
  from shared blocks and keeps much of what is given back (a test page: 262 MB of 1 MB buffers made and destroyed, +548
  MB kept; 8 MB ones went back). The flower and mushroom pools, whose shapes are all known at the start, are now made
  big enough at once (they were built again eight and three times). The browser flag
  `--enable-dawn-features=disable_resource_suballocation` gave ~120 MB less GPU memory in a medieval walk -- a launcher's
  business, not the page's. Play peaks now: medieval 2.22, modern 2.26, roman 2.22, industrial 2.27 GB.
- **Placed vertices shared** (code/js/arch/solid.js `index`, code/js/arch/finish.js `coverIndex`): each made three new arrays a
  triangle, a vertex placed again for every triangle round it, and the indexes live through a building's fit -- so
  their garbage reached the old generation. Now each copy's vertices are placed once and shared (read only). Garbage
  dying in major GCs over an industrial load 573 -> 422 MB; pregen re-run, buildings and wall fields byte-identical.
- **Ivy in typed arrays** (ivy.js `grower`): its leaves and stems were plain arrays of numbers (eight bytes each,
  copied on each growth and again into Float32), ~56 MB of a medieval load's old-generation garbage; now Float32 /
  Uint32 grown by doubling, cut once. The meshes checked identical (types, lengths, a hash of every value).
- **Never a power of two** (batchpool.js SLACK): a GPU buffer of exactly 2^k bytes (4 MB or less) costs TWICE its
  size here -- 256 MB in 1 MB buffers took +542 MB of GTT, in buffers 256 bytes smaller +281 (the same at 256 kB and
  64 kB; textures do not, a 512 x 512 RGBA one costs its size). A pool's normals (4 B), uvs (8 B) and indices (4 B) by
  a power-of-two room were exactly that; the room is now 2^k - 64. Medieval walk GPU peak ~650 -> ~610 MB.
  (Not it: the finish-tile array grown 64 -> 192 layers -- big textures go back when destroyed; made at 192 at once,
  the same memory.) When sizing a GPU buffer by hand: never an exact power of two.
- **A car at rest is not placed again** (driving.js `place`): every car, parked ones too, was set on the ground every
  frame -- nineteen ground heights and a few closures a car, ~360 MB of the 1.86 GB a modern town allocated in 30 s of
  play. Now one whose place, heading and steering are as when it came to rest stands where it stood: 1.86 -> 1.44 GB.
  (The play peak is the heap's ceiling, set from what is live after a full GC -- less garbage only reaches it later.)
- **What is live after the load** (modern, a heap snapshot streamed and summed: scratch snap.py / snapsum.py /
  snapret.py): 437 MB used after gc, 274 MB of it ArrayBuffer data -- 126 MB the scene's geometry kept on the CPU (48
  of it the merged buildings' positions and indices, which the raycasts read; 20 MB plants', their kinds keep the
  arrays for rebuilds), the rest compressed tiles' sources, bodies, pools; ~40 MB JS objects and arrays; 24 MB code.
- **Merged positions and indices let go too** (merge.js sweeper): kept "for the raycasts", but nothing in the game
  casts a ray at a merged mesh (wallOuter asks a building before it is merged; cursornav is the viewers'). Once both
  are on the GPU they go: the sweep frees 89 MB in a modern town (was 41), 55 in a medieval; live after gc ~500 ->
  ~455 MB. The geometry view skips them (`userData.gpuOnly`); `?keeppos` keeps them. Same picture, shot A/B.
- **The plants' far draws' arrays let go too** (code/js/plants/render.js makeDraw `own`, gpuonly.js `gpuOnlyAttr`): a far
  level's arrays are joined from its variants' meshes for that draw alone (and a near one's wind with its variant), so
  once three has them on the GPU they go; the variants' own meshes stay for a rebuild (`unmarkAttrs` on the old
  draws). ~6 MB at the start, more as the far levels come into view. `?keepplants` keeps them.
- **2D canvases on the CPU** (`willReadFrequently: true`, 2026-12-02): Chromium draws a plain 2D canvas on the GPU,
  and that canvas's memory -- system RAM here, the GTT -- goes back only when V8 collects the canvas. A town's load
  makes ~320 canvases (sprays, flower atlas, barks); at its end ~110 MB of them were dead and uncollected. The live
  WebGPU allocations of a modern town are ~295 MB against ~520 MB of GTT growth; code/js/plants/bake.js, code/js/plants/flowers.js
  and driving.js now ask for CPU canvases: GTT settled ~520 -> ~475 MB, and the flora step 4.6 -> 3.5 s. Forcing
  every canvas (a getContext shim) gained nothing more. The hashed files' (patterns.js, fabric.js, greek*, glass/
  stain.js, butterflies.js) are left as they are: their canvases run on a cache miss, and an edit retires pregen/.
- **Load garbage, more of it** (a profile of what dies only in a full GC, mem4 `MAJ=1`): code/js/arch/finish.js `coverIndex`
  keeps a copy's placed points in one Float64Array and a triangle's normal and corners as its own numbers (~45 MB
  of a modern load's arrays; 217 finishes compared byte for byte, 13% faster; pregen re-run); index.html `inSites`
  tests a site's rectangles without making them (~17 MB: the wanderers' routes ask it every 2 m); creatures.js
  `resolveDeep` makes one array, not a map's and a filter's.
- **Every plant shape on the GPU alone** (code/js/plants/render.js `gpuOnly`, called by index.html after its one `build`): the
  near draws' arrays, the far cards' pulled buffers and the variants' own meshes go once three has them up -- ~25 MB
  of a town's live heap (the gpu-only sweep 29 -> 53 MB in a medieval town). A later build that outgrows a kind's
  capacity meshes its variants again from the same seeds (`regeo`; tried: 400 more ash, 86 -> 886, no error). The
  viewers, which build again and again, do not call it; `?keepplants` keeps it all.
- **Sixteen-bit indices kept so** (gpuonly.js `indices16`, index.html; `?idx32` as before): three (r185) widened
  every Uint16 index to a Uint32 copy before upload and kept the copy as the attribute's array -- each small mesh's
  indices twice over on the GPU, and a second array in the heap during the load. WebGPU draws uint16 as it is (three
  takes the format from the array's type at the draw). BatchedMesh pools under 65536 vertices write their Uint16
  index in ranges of any length; those writes are widened to 4-byte ends here. Industrial walk 2.08/2.15 against
  2.21/2.19 GB; screenshots alike, no validation errors.
- **Not reachable from here:** three's uniform groups clear a Set each draw (UniformsGroup.clearUpdateRanges) and V8
  makes a new table for every clear, and for a delete that empties one -- ~45 MB over the two minutes, three's own.
- **The window's size counts** (every reading above: the headless 780 x 437): the frame three draws into before its sRGB
  output is 16-bit RGBA, multisampled 4x, with its depth and its resolve -- at 1920 x 1080 ~100 MB of the GPU's (55 +
  27 + 14), at config.json's maxPixelRatio 2 on a HiDPI screen four times that. A medieval walk at 1920 x 1080 peaked at
  2.39 GB. Now drawn in 8 sRGB bits a channel (index.html: outputBufferType UnsignedByteType, its texture marked sRGB:
  rgba8unorm-srgb, blended and resolved in linear light) -- half the colour, ~35 MB at 1080p, ~165 at twice the
  pixels. With no tone mapping and no post effect the screen gets 8 sRGB bits anyway; day and night shots the same as
  the 16-bit buffer's (8 bits of LINEAR light would band a night sky). `?fb=half` as before; `?dpr=1` /
  maxPixelRatio is the other lever.
- What is not the game's: a blank WebGPU page grows the GPU's share by 12 MB; Dawn's sub-allocation (power-of-two
  blocks up to 4 MiB) ~60 MB over the live allocations; `?upload=map` the same as written uploads.

| modern, seed 7 (page processes + GPU growth) | peak | settled (ready + 30 s) |
|---|---|---|
| before (2026-12-01) | ~3.75 GB (2.3 + 1.5) | ~3.3 GB |
| + retire | ~3.35 GB | |
| + BC1 tiles | ~2.95 GB (2.2 + 0.75) | |
| + the load's garbage, drop, breath, one body worker | ~2.6 GB (1.9 + 0.72) | ~2.1-2.2 GB |
| + near faces in the worker, cars once per paint, scratch let go (2026-12-02 evening) | 2.28-2.39 GB | ~2.1-2.25 GB |
| medieval, the same | ~2.7 GB; 2.35-2.63 after the above | |
| + plants, necks and wall fields slimmer -- every period, one load each | modern 2.17-2.38, medieval 2.26-2.30, roman 2.36-2.41, industrial 2.39-2.44, the others 1.78-2.03 GB | |
| playing: loaded, then two minutes walked round (2026-12-02 late) | medieval 2.47-2.50, modern 2.43, roman 2.43, industrial 2.36 GB | |
| + near heads only for the near | medieval 2.28-2.43, modern 2.28, roman 2.17, industrial 2.30; the other ten 1.78-1.98 GB | |
| japanese | ~2.07 GB | |

Left: the live arrays after the load (~340 MB of ArrayBuffers after a GC: the far bodies' levels, the merged
buildings, the batch pools, the pregen faces), the GPU's ~0.65 GB (vertex buffers ~170 MB, the BC1 tile array 48 MB,
the shadow maps 26 MB), and Chromium's own processes
(~450 MB).
