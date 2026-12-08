# Shapes from motion

`shapes.html` (the gallery) and `shapes.js` (the engine, 2026-12-06): how a shape is DRAWN by something moving, made
of the plainest parts -- points and lines. A rod turning about a pin draws a circle with its end; a loop of string
round two pins, pulled taut, an ellipse; a wheel rolling on a line a cycloid; a circle turned about its diameter a
ball. Each card shows the RIG (pins and rods blue-grey, dots white), what it has drawn so far (gold) and, where
there is one, the LAW the rig keeps, live (`|PF₁| + |PF₂| = 1.800`).

## The three groups

| group | mode | what moves | shapes |
|---|---|---|---|
| curves | `path` | a point on a rig; its trail is the curve | circle (rod; Thales' set square), ellipse (string; trammel), parabola (focus and directrix), hyperbola, sine (a turning point's height on a moving strip), cycloid, cardioid, astroid, straight line (Tusi couple), spirograph, involute (unwound string), Archimedes' spiral, Lissajous, epicycles (rods on rods at 1, −3, 5, −7 ... turns, lengths 1/n²: a square's Fourier series), rose |
| solids | `path`, `sweep` | a point or a curve through space; its copies are the surface | helix, ball (circle about its diameter), torus, cylinder, cone, hyperboloid (straight rods, a waist), paraboloid, Möbius strip, prism (extrusion), conic sections (a plane tilting through a cone: circle, ellipses, parabola), point → line → square → cube |
| changes | `change` | the whole figure, neither turned nor scaled | shear (area kept), reflection, twist, bend (a strip into a tube, lengths kept), taper, morph (square → circle → triangle → star along rays), a cube's net folding |

## A shape

    { id, group, name, how, mode, dim: 2|3, law: "label", tol, steps, every, loop (s), once, fill, gen(u) }

`gen(u)`, u from 0 to 1, returns `{ at }` (path), `{ curve }` (sweep: a polyline; `every` picks which of its points'
tracks are drawn) or `{ lines }` (change), plus `rig` (polylines), `dots` and `law` (a number). Points are
`[x, y, z]`, y up, the figure inside about [-1, 1]. The trail is drawn from `samples(S)` (gen at `steps` even u,
kept). `phase(S, time)`: a drawing runs over 80 % of its `loop` then holds; a change goes there and back with pauses
(`once`: one way only). `drawShape(ctx, S, time, w, h, { u, yaw, pitch })` draws one frame on a 2D canvas; 3D
shapes in a slowly turning view with a little perspective.

## The check

`node build/shapecheck.mjs [--sheet OUT.svg] [ids]` (in build/checks.mjs as `shape`): every sample finite, each
law kept at every u (to 1e-6, or the shape's `tol` where it is measured on a polyline), a closed curve back where it
began, and frames drawn on a recording context. `--sheet` writes the whole gallery as one SVG -- a look without a
browser.

## URL

`?shape=ellipse` one shape big, `?t=3` a still at 3 s, `?bare` no header.
