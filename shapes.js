// SHAPES FROM MOTION (2026-12-06): how a shape is drawn by something moving -- a rod turning about a pin draws a circle,
// a string held taut round two pins an ellipse, a wheel rolling on a line a cycloid, a circle turning about its diameter
// a ball, a line turning about a skew axis a hyperboloid. Plus changes of a whole shape that are neither a rotation nor a
// scaling: shear, reflection, twist, bend, taper, morph, a cube's net folding up.
//
// A shape is a RIG (pins, rods, strings, wheels: lines and dots, drawn thin) and what it draws, a function of u in 0..1:
//   mode "path"   gen(u) -> { at, rig, dots, law }     a point; its trail is the shape
//   mode "sweep"  gen(u) -> { curve, rig, dots }       a curve (polyline); its copies over time are the surface
//   mode "change" gen(u) -> { lines, rig, dots, fill } the whole figure now; u=0 shown faint
// Points are [x, y, z] (z = 0 in 2D), y up, the figure inside about [-1, 1]. `law`: the quantity the rig keeps the same
// (an ellipse's |PF1| + |PF2|), shown live under the card and tested (tools/shapecheck.mjs).
// drawShape(ctx, shape, time, w, h) draws one frame; shapes.html is the gallery.
const TAU = Math.PI * 2, PI = Math.PI, { sin, cos, sqrt, hypot, abs, min, max, floor, cosh, sinh, asinh, acos, atan2 } = Math;
export const V = (x, y, z = 0) => [x, y, z];
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const lerp = (a, b, t) => add(a, mul(sub(b, a), t));
export const dist = (a, b) => hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const clamp01 = (x) => min(1, max(0, x));
const smooth = (x) => { x = clamp01(x); return x * x * (3 - 2 * x); };
// a circle (or an arc) as a polyline: in the xy plane, or the xz plane (flat on the ground)
const ring = (c, r, n = 64, from = 0, to = TAU) => Array.from({ length: n + 1 }, (_, i) => { const a = from + (to - from) * i / n; return V(c[0] + r * cos(a), c[1] + r * sin(a), c[2]); });
const ringXZ = (c, r, n = 64) => Array.from({ length: n + 1 }, (_, i) => { const a = TAU * i / n; return V(c[0] + r * cos(a), c[1], c[2] + r * sin(a)); });
const roty = (p, a) => V(p[0] * cos(a) + p[2] * sin(a), p[1], -p[0] * sin(a) + p[2] * cos(a));
const O = V(0, 0), AXIS = [V(0, -.95, 0), V(0, .95, 0)];
const angleAt = (P, A, B) => { const a = sub(A, P), b = sub(B, P), la = hypot(...a), lb = hypot(...b); return la < 1e-9 || lb < 1e-9 ? 90 : acos((a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) / la / lb) * 180 / PI; };
// the distance from the centre to a polygon's edge along a ray at angle t (the polygon round the centre)
function polyRadial(vs, t) {
  const d = [cos(t), sin(t)];
  let best = Infinity;
  for (let i = 0; i < vs.length; i++) {
    const a = vs[i], b = vs[(i + 1) % vs.length], e = [b[0] - a[0], b[1] - a[1]], den = d[0] * e[1] - d[1] * e[0];
    if (abs(den) < 1e-12) continue;
    const r = (a[0] * e[1] - a[1] * e[0]) / den, s = (a[0] * d[1] - a[1] * d[0]) / den;
    if (r > 0 && s >= -1e-9 && s <= 1 + 1e-9) best = min(best, r);
  }
  return best;
}
const polygon = (n, R, rot = PI / 2) => Array.from({ length: n }, (_, i) => [R * cos(rot + TAU * i / n), R * sin(rot + TAU * i / n)]);
const starPoly = (n, R, r) => Array.from({ length: 2 * n }, (_, i) => { const a = PI / 2 + PI * i / n, q = i % 2 ? r : R; return [q * cos(a), q * sin(a)]; });
// box edges (12 lines) from a corner and three sides
const boxEdges = (c, sx, sy, sz) => {
  const p = (i, j, k) => V(c[0] + i * sx, c[1] + j * sy, c[2] + k * sz);
  return [[p(0, 0, 0), p(1, 0, 0), p(1, 0, 1), p(0, 0, 1), p(0, 0, 0)], [p(0, 1, 0), p(1, 1, 0), p(1, 1, 1), p(0, 1, 1), p(0, 1, 0)],
    [p(0, 0, 0), p(0, 1, 0)], [p(1, 0, 0), p(1, 1, 0)], [p(1, 0, 1), p(1, 1, 1)], [p(0, 0, 1), p(0, 1, 1)]];
};

// ---------------------------------------------------------------- the list
export const SHAPES = [
  // ---- CURVES: a point on a rig
  { id: "circle", group: "curve", name: "Circle", how: "the end of a rod turning about a pin", law: "|OP|",
    gen(u) { const a = TAU * u, P = V(.8 * cos(a), .8 * sin(a)); return { at: P, rig: [[O, P]], dots: [O], law: dist(O, P) }; } },
  { id: "thales", group: "curve", name: "Circle (Thales)", how: "the corner of a set square whose two edges slide on two pins", law: "angle APB°",
    gen(u) {
      const a = TAU * u + .3, A = V(-.8, 0), B = V(.8, 0), P = V(.8 * cos(a), .8 * sin(a));
      return { at: P, rig: [[A, lerp(A, P, 1.3)], [B, lerp(B, P, 1.3)]], dots: [A, B], law: angleAt(P, A, B) };
    } },
  { id: "ellipse", group: "curve", name: "Ellipse (gardener's)", how: "a loop of string round two pins, pulled taut by the pen", law: "|PF₁| + |PF₂|",
    gen(u) {
      const a = .9, b = .55, c = sqrt(a * a - b * b), t = TAU * u, P = V(a * cos(t), b * sin(t)), F1 = V(-c, 0), F2 = V(c, 0);
      return { at: P, rig: [[F1, P, F2, F1]], dots: [F1, F2], law: dist(P, F1) + dist(P, F2) };
    } },
  { id: "trammel", group: "curve", name: "Ellipse (trammel)", how: "a point on a rod whose two pins slide in a cross of grooves", law: "|S₂P| (the rod)",
    gen(u) {
      const a = .9, b = .5, t = TAU * u, S1 = V((a - b) * cos(t), 0), S2 = V(0, -(a - b) * sin(t)), P = V(a * cos(t), b * sin(t));
      return { at: P, rig: [[V(-1, 0), V(1, 0)], [V(0, -1), V(0, 1)], [S2, P]], dots: [S1, S2], law: dist(S2, P) };
    } },
  { id: "parabola", group: "curve", name: "Parabola", how: "a point always as far from a pin (focus) as from a line (directrix)", law: "|PF| − |PD|",
    gen(u) {
      const x = -1 + 2 * u, P = V(x, x * x - .4), F = V(0, -.15), D = V(x, -.65);
      return { at: P, rig: [[V(-1.1, -.65), V(1.1, -.65)], [F, P], [P, D]], dots: [F, D], law: dist(P, F) - dist(P, D) };
    } },
  { id: "hyperbola", group: "curve", name: "Hyperbola", how: "a point whose distances to two pins always differ by the same", law: "| |PF₁| − |PF₂| |",
    gen(u) {
      const a = .35, c = .6, b = sqrt(c * c - a * a), S = asinh(.95 / b), side = u < .5 ? 1 : -1, s = -S + 2 * S * (u < .5 ? 2 * u : 2 * u - 1);
      const P = V(side * a * cosh(s), b * sinh(s)), F1 = V(-c, 0), F2 = V(c, 0);
      return { at: P, rig: [[F1, P], [F2, P]], dots: [F1, F2], law: abs(dist(P, F1) - dist(P, F2)) };
    } },
  { id: "sine", group: "curve", name: "Sine wave", how: "a point turning on a circle, its height carried onto a moving strip",
    gen(u) {
      const C = V(-.65, 0), r = .3, t = TAU * 2 * u, Q = add(C, V(r * cos(t), r * sin(t))), P = V(-.2 + 1.15 * u, Q[1]);
      return { at: P, rig: [ring(C, r), [C, Q], [Q, P], [V(-.2, 0), V(1, 0)]], dots: [C, Q] };
    } },
  { id: "cycloid", group: "curve", name: "Cycloid", how: "a point on the rim of a wheel rolling along a line", law: "|CP|",
    gen(u) {
      const r = .17, t = TAU * 1.5 * u, y0 = -.25, C = V(-.8 + r * t, y0 + r), P = add(C, V(-r * sin(t), -r * cos(t)));
      return { at: P, rig: [[V(-1, y0), V(1, y0)], ring(C, r), [C, P]], dots: [C, V(C[0], y0)], law: dist(C, P) };
    } },
  { id: "cardioid", group: "curve", name: "Cardioid", how: "a point on a wheel rolling round a fixed wheel of the same size",
    gen(u) {
      const r = .3, t = TAU * u, s = V(r, 0), C = add(V(2 * r * cos(t), 2 * r * sin(t)), s), P = sub(C, V(r * cos(2 * t), r * sin(2 * t)));
      return { at: P, rig: [ring(s, r), ring(C, r), [C, P]], dots: [s, C] };
    } },
  { id: "astroid", group: "curve", name: "Astroid", how: "a point on a wheel a quarter the size, rolling inside a ring",
    gen(u) {
      const R = .85, r = R / 4, t = TAU * u, C = V((R - r) * cos(t), (R - r) * sin(t)), P = add(C, V(r * cos(3 * t), -r * sin(3 * t)));
      return { at: P, rig: [ring(O, R), ring(C, r), [C, P]], dots: [C] };
    } },
  { id: "tusi", group: "curve", name: "Straight line (Tusi couple)", how: "a wheel half the size rolling inside a ring: each rim point goes straight", law: "y of P",
    gen(u) {
      const R = .85, r = R / 2, t = TAU * u, C = V(r * cos(t), r * sin(t)), P = add(C, V(r * cos(t), -r * sin(t))), Q = sub(C, V(r * cos(t), -r * sin(t)));
      return { at: P, rig: [ring(O, R), ring(C, r), [P, Q], [V(0, -R), V(0, R)]], dots: [C, Q], law: P[1] };
    } },
  { id: "spirograph", group: "curve", name: "Spirograph", how: "a pen inside a toothed wheel rolling round inside a ring", steps: 720,
    gen(u) {
      const R = .85, r = R * 3 / 8, d = .24, k = (R - r) / r, t = TAU * 3 * u, C = V((R - r) * cos(t), (R - r) * sin(t)), P = add(C, V(d * cos(k * t), -d * sin(k * t)));
      return { at: P, rig: [ring(O, R), ring(C, r), [C, P]], dots: [C] };
    } },
  { id: "involute", group: "curve", name: "Involute", how: "the end of a string kept taut as it unwinds off a reel", law: "|TP| − unwound", steps: 360,
    gen(u) {
      const a = .1, t = 3 * PI * u, T = V(a * cos(t), a * sin(t)), P = add(T, V(a * t * sin(t), -a * t * cos(t)));
      return { at: P, rig: [ring(O, a), [T, P]], dots: [T], law: dist(T, P) - a * t };
    } },
  { id: "spiral", group: "curve", name: "Spiral (Archimedes)", how: "a bead sliding out along a turning rod at an even pace", law: "r ÷ angle", steps: 360,
    gen(u) {
      const t = TAU * 3 * u, r = .9 * u, P = V(r * cos(t), r * sin(t));
      return { at: P, rig: [[O, V(.95 * cos(t), .95 * sin(t))]], dots: [O], law: u ? r / t : .9 / (TAU * 3) };
    } },
  { id: "lissajous", group: "curve", name: "Lissajous figure", how: "two sliders swinging across and up at 3 : 2, the pen where their lines cross", steps: 360,
    gen(u) {
      const t = TAU * u, P = V(.8 * sin(3 * t + PI / 2), .8 * sin(2 * t)), X = V(P[0], .95), Y = V(-.95, P[1]);
      return { at: P, rig: [[V(-.8, .95), V(.8, .95)], [V(-.95, -.8), V(-.95, .8)], [X, P], [Y, P]], dots: [X, Y] };
    } },
  { id: "epicycles", group: "curve", name: "Epicycles (a square)", how: "rods on rods, each turning at its own pace (1, −3, 5, −7, 9 turns; lengths 1/n²): their sum nears a square", steps: 480,
    gen(u) {
      const t = TAU * u, rig = [], dots = [];
      let p = O;
      for (const n of [1, -3, 5, -7, 9, -11]) {   // (a square's Fourier series: only n = 1 mod 4, each 1/n² of the first)
        const R = .66 / (n * n), q = add(p, V(R * cos(n * t + PI / 4), R * sin(n * t + PI / 4)));
        rig.push(ring(p, R, R > .05 ? 40 : 16), [p, q]); dots.push(p); p = q;
      }
      return { at: p, rig, dots };
    } },
  { id: "rose", group: "curve", name: "Rose", how: "a turning rod that grows and shrinks twice a half-turn",
    gen(u) { const t = TAU * u, r = .85 * cos(2 * t), P = V(r * cos(t), r * sin(t)); return { at: P, rig: [[O, P]], dots: [O] }; } },

  // ---- SOLIDS: a point or a curve moved through space
  { id: "helix", group: "solid", dim: 3, name: "Helix", how: "a point turning about an axis while it climbs at an even pace", steps: 360, law: "distance to the axis",
    gen(u) { const t = TAU * 3 * u, P = V(.5 * cos(t), -.85 + 1.7 * u, .5 * sin(t)), A = V(0, P[1], 0); return { at: P, rig: [AXIS, [A, P]], dots: [A], law: dist(A, P) }; } },
  { id: "sphere", group: "solid", dim: 3, mode: "sweep", name: "Ball (sphere)", how: "a circle turning half a turn about its diameter", every: 4,
    gen(u) { const a = PI * u; return { curve: ring(O, .8, 48).map((p) => roty(p, a)), rig: [AXIS] }; } },
  { id: "torus", group: "solid", dim: 3, mode: "sweep", name: "Ring (torus)", how: "a circle turning about an axis beside it", every: 4,
    gen(u) { const a = TAU * u, c = V(.55, 0); return { curve: ring(c, .25, 32).map((p) => roty(p, a)), rig: [AXIS, [O, roty(c, a)]], dots: [roty(c, a)] }; } },
  { id: "cylinder", group: "solid", dim: 3, mode: "sweep", name: "Cylinder", how: "a line turning about an axis it runs beside",
    gen(u) { const a = TAU * u, pts = [-.7, -.35, 0, .35, .7].map((y) => roty(V(.5, y), a)); return { curve: pts, rig: [AXIS, [V(0, -.7, 0), pts[0]]] }; } },
  { id: "cone", group: "solid", dim: 3, mode: "sweep", name: "Cone", how: "a line through a point of the axis, turning about it",
    gen(u) { const a = TAU * u, pts = [0, .25, .5, .75, 1].map((t) => roty(lerp(V(0, .75), V(.6, -.7), t), a)); return { curve: pts, rig: [AXIS] }; } },
  { id: "hyperboloid", group: "solid", dim: 3, mode: "sweep", name: "Hyperboloid", how: "a straight line turning about an axis it does not meet: a waist from straight rods", law: "|ends| (a rod)",
    gen(u) {
      const a = TAU * u, A = V(.5 * cos(-1), -.75, .5 * sin(-1)), B = V(.5 * cos(1), .75, .5 * sin(1));
      const pts = Array.from({ length: 9 }, (_, i) => roty(lerp(A, B, i / 8), a));
      return { curve: pts, rig: [AXIS], law: dist(pts[0], pts[8]) };
    } },
  { id: "paraboloid", group: "solid", dim: 3, mode: "sweep", name: "Paraboloid (a dish)", how: "a parabola turning half a turn about its axis", every: 2,
    gen(u) { const a = PI * u, pts = Array.from({ length: 13 }, (_, i) => { const x = -.75 + 1.5 * i / 12; return roty(V(x, -.7 + 2.6 * x * x), a); }); return { curve: pts, rig: [AXIS] }; } },
  { id: "mobius", group: "solid", dim: 3, mode: "sweep", name: "Möbius strip", how: "a rod going round a circle while it turns half a turn about the circle",
    gen(u) {
      const R = .6, w = .25, a = TAU * u, s = a / 2, rad = V(cos(a), 0, sin(a)), d = add(mul(rad, cos(s)), V(0, sin(s), 0)), c = mul(rad, R);
      return { curve: [-1, -.5, 0, .5, 1].map((k) => add(c, mul(d, k * w))), rig: [ringXZ(O, R)], dots: [c] };
    } },
  { id: "prism", group: "solid", dim: 3, mode: "sweep", name: "Prism (extrusion)", how: "a flat shape pushed straight up through space",
    gen(u) { const y = -.6 + 1.2 * u, pts = polygon(6, .55, 0).map(([x, z]) => V(x, y, z)); pts.push(pts[0]); return { curve: pts, rig: [AXIS] }; } },
  { id: "conics", group: "solid", dim: 3, mode: "change", name: "Conic sections", how: "a plane tilting through a cone cuts a circle, then ellipses, then (as steep as the cone's side) a parabola",
    gen(u) {
      const A = .8, k = .55, c = -.3, m = u * 1.25 / k * .8, rmax = k * (A + .85), rig = [];   // (the cone y = A - rho/k down to y = -.85; the plane y = c + m x)
      for (let i = 0; i < 12; i++) { const a = TAU * i / 12; rig.push([V(0, A), V(rmax * cos(a), -.85, rmax * sin(a))]); }
      rig.push(ringXZ(V(0, -.85), rmax, 48));
      const pts = [], cut = [];
      for (let j = 0; j <= 240; j++) {
        const th = TAU * j / 240, den = 1 / k + m * cos(th), rho = den > 1e-6 ? (A - c) / den : Infinity;
        if (rho <= rmax) pts.push(V(rho * cos(th), A - rho / k, rho * sin(th))); else if (pts.length) { cut.push(pts.splice(0)); }
      }
      if (pts.length) cut.push(pts);
      if (cut.length > 1 && dist(cut[0][0], V(...cut.at(-1).at(-1))) < .1) cut[0] = [...cut.pop(), ...cut[0]];   // (one arc across theta = 0)
      const w = .7, pl = (x, z) => V(x, c + m * x, z);
      rig.push([pl(-w, -w), pl(w, -w), pl(w, w), pl(-w, w), pl(-w, -w)]);
      return { lines: cut.length ? cut : [[V(0, A)]], rig };
    } },
  { id: "ladder", group: "solid", dim: 3, mode: "change", once: true, name: "Point → line → square → cube", how: "each shape pushed out at a right angle to itself makes the next",
    gen(u) {
      const sx = clamp01(3 * u) * 1.2, sz = clamp01(3 * u - 1) * 1.2, sy = clamp01(3 * u - 2) * 1.2, c = V(-.6, -.6, -.6);
      return { lines: boxEdges(c, sx, sy, sz), dots: [c] };
    } },

  // ---- CHANGES of a whole shape: neither rotation nor scaling
  { id: "shear", group: "change", mode: "change", name: "Shear", how: "each row slides sideways in proportion to its height: area kept", law: "area of the square",
    gen(u) {
      const k = .7 * u, f = (p) => V(p[0] + k * p[1], p[1]);
      const sq = [V(-.5, -.5), V(.5, -.5), V(.5, .5), V(-.5, .5), V(-.5, -.5)], lines = [sq];
      for (const t of [-.25, 0, .25]) lines.push([V(t, -.5), V(t, .5)], [V(-.5, t), V(.5, t)]);
      lines.push(ring(O, .3, 48));
      const out = lines.map((l) => l.map(f)), q = out[0];
      let A = 0; for (let i = 0; i < 4; i++) A += q[i][0] * q[i + 1][1] - q[i + 1][0] * q[i][1];
      return { lines: out, law: abs(A) / 2 };
    } },
  { id: "reflect", group: "change", mode: "change", name: "Reflection", how: "each point crosses the mirror at a right angle, to as far again behind it",
    gen(u) {
      const F = [[V(.2, -.6), V(.2, .6), V(.75, .6)], [V(.2, .1), V(.6, .1)]], f = (p) => V(p[0] * (1 - 2 * u), p[1]);
      const tips = [V(.2, -.6), V(.75, .6), V(.6, .1)];
      return { lines: F.map((l) => l.map(f)), rig: [[V(0, -.9), V(0, .9)], ...tips.map((p) => [p, f(p)])], dots: tips.map((p) => V(0, p[1])) };
    } },
  { id: "twist", group: "change", mode: "change", dim: 3, name: "Twist", how: "each slice of a block turned by an angle growing with its height",
    gen(u) {
      const n = 16, sl = (y) => { const a = u * PI / 2 * (y + .8) / 1.6; return polygon(4, .5, PI / 4).map(([x, z]) => roty(V(x, y, z), a)); };
      const levels = Array.from({ length: n + 1 }, (_, i) => sl(-.8 + 1.6 * i / n));
      const lines = [0, n / 2, n].map((i) => [...levels[i], levels[i][0]]);
      for (let k = 0; k < 4; k++) lines.push(levels.map((L) => L[k]));
      return { lines };
    } },
  { id: "bend", group: "change", mode: "change", dim: 3, name: "Bend", how: "a flat strip curled until its ends meet: a tube; lengths along it kept", law: "length of the edge", tol: 2e-3,
    gen(u) {
      const R = .3, L = TAU * R, k = max(1e-6, u * TAU / L), zc = (1 - cos(min(PI, k * L / 2))) / k / 2;
      const f = (s, h) => { const a = k * s; return V(sin(a) / k, h, (1 - cos(a)) / k - zc); };
      const S = (n) => Array.from({ length: n + 1 }, (_, i) => -L / 2 + L * i / n);
      const lines = [-.4, 0, .4].map((h) => S(48).map((s) => f(s, h)));
      for (const s of S(8)) lines.push([f(s, -.4), f(s, .4)]);
      let len = 0; for (let i = 1; i < lines[0].length; i++) len += dist(lines[0][i - 1], lines[0][i]);
      return { lines, law: len };
    } },
  { id: "taper", group: "change", mode: "change", dim: 3, name: "Taper", how: "each slice shrunk by its height: a block becomes a pyramid",
    gen(u) { const f = (p) => { const s = 1 - u * (p[1] + .6) / 1.2; return V(p[0] * s, p[1], p[2] * s); }; return { lines: boxEdges(V(-.6, -.6, -.6), 1.2, 1.2, 1.2).map((l) => l.map(f)) }; } },
  { id: "morph", group: "change", mode: "change", once: true, loop: 12, name: "Morph", how: "every point slides along its ray from one outline to the next: square, circle, triangle, star",
    gen(u) {
      const shapes = [(t) => polyRadial(polygon(4, .75, PI / 4), t), () => .62, (t) => polyRadial(polygon(3, .8), t), (t) => polyRadial(starPoly(5, .85, .36), t)];
      const q = u * 4, i = min(3, floor(q)), f = smooth((q - i - .35) / .65), A = shapes[i], B = shapes[(i + 1) % 4];
      const pts = Array.from({ length: 241 }, (_, j) => { const t = TAU * j / 240, r = A(t) + (B(t) - A(t)) * f; return V(r * cos(t), r * sin(t)); });
      const spokes = Array.from({ length: 12 }, (_, j) => [O, pts[j * 20]]);
      return { lines: [pts], rig: spokes, dots: [O] };
    } },
  { id: "net", group: "change", mode: "change", dim: 3, name: "Cube net folding", how: "six squares in a cross, each turning about the edge it shares", fill: true,
    gen(u) {
      const th = u * PI / 2, s = .27, up = V(0, 1, 0), faces = [];
      const sq = (P) => [P(0, 0), P(1, 0), P(1, 1), P(0, 1), P(0, 0)];
      faces.push(sq((i, j) => V((i - .5) * 2 * s, -s, (j - .5) * 2 * s)));                // the base
      for (const [h, t] of [[V(0, 0, 1), V(1, 0, 0)], [V(0, 0, -1), V(1, 0, 0)], [V(1, 0, 0), V(0, 0, 1)], [V(-1, 0, 0), V(0, 0, 1)]]) {
        const a = add(mul(h, cos(th)), mul(up, sin(th))), n = sub(mul(up, cos(th)), mul(h, sin(th)));   // (along the face, its normal)
        const hinge = (i) => add(V(0, -s, 0), add(mul(h, s), mul(t, (i - .5) * 2 * s)));
        faces.push(sq((i, j) => add(hinge(i), mul(a, j * 2 * s))));
        if (h[2] === 1) {                                                                       // (the lid, on the front face's far edge)
          const a2 = add(mul(a, cos(th)), mul(n, sin(th)));
          faces.push(sq((i, j) => add(add(hinge(i), mul(a, 2 * s)), mul(a2, j * 2 * s))));
        }
      }
      return { lines: faces.map((f) => f.map((p) => add(p, V(0, .1, -s * (1 - u))))) };   // (the flat cross centred, the cube too)
    } },
];
export const GROUPS = { curve: "Curves: a point on a rig", solid: "Solids: a point or a line moved through space", change: "Changes: not turning, not scaling" };
for (const S of SHAPES) { S.mode ??= "path"; S.dim ??= 2; S.loop ??= S.mode === "change" ? 8 : S.mode === "sweep" ? 7 : 6; }

// ---------------------------------------------------------------- timing, samples
// u at a time (s): drawing 0 -> 1 over 80 % of the loop then held; a change goes there and back with pauses
export function phase(S, time) {
  const x = (time % S.loop) / S.loop;
  if (S.mode !== "change") return min(1, x / .8);
  if (S.once) return min(1, x / .9);
  return x < .15 ? 0 : x < .5 ? smooth((x - .15) / .35) : x < .65 ? 1 : 1 - smooth((x - .65) / .35);
}
// the shape at evenly spaced u, kept (the trail is drawn from these)
export function samples(S) {
  if (S._s) return S._s;
  const N = S.steps ?? (S.mode === "sweep" ? 96 : 240);
  return (S._s = Array.from({ length: N + 1 }, (_, k) => S.gen(k / N)));
}

// ---------------------------------------------------------------- drawing
export const COLOURS = { bg: "#1b1d21", rig: "#6f8fb0", pen: "#f0b35a", ghost: "rgba(240,179,90,.22)", dot: "#e8e4dc", text: "#8d8a84", fill: "rgba(240,179,90,.13)" };
export function drawShape(ctx, S, time, w, h, { u = phase(S, time), yaw = .6 + time * .25, pitch = .4, C = COLOURS, law = true } = {}) {
  const s = min(w, h) * .43, cx = w / 2, cy = h / 2 - (law && S.law ? h * .03 : 0), lw = max(1, s / 120);
  const cy0 = cos(yaw), sy0 = sin(yaw), cp = cos(pitch), sp = sin(pitch);
  const pr = S.dim === 3
    ? (p) => { const x = p[0] * cy0 + p[2] * sy0, z0 = -p[0] * sy0 + p[2] * cy0, y = p[1] * cp - z0 * sp, z = p[1] * sp + z0 * cp, f = 3.5 / (3.5 - z); return [cx + x * s * f, cy - y * s * f]; }
    : (p) => [cx + p[0] * s, cy - p[1] * s];
  const poly = (pts, { close = false, fill = null } = {}) => {
    if (pts.length < 2) return;
    ctx.beginPath();
    let last = null;
    for (const p of pts) {   // (a jump -- a hyperbola's other branch -- lifts the pen)
      const q = pr(p);
      if (!last || (S.mode === "path" && dist(p, last) > .35)) ctx.moveTo(q[0], q[1]); else ctx.lineTo(q[0], q[1]);
      last = p;
    }
    if (close) ctx.closePath();
    if (fill) { ctx.fillStyle = fill; ctx.fill(); }
    ctx.stroke();
  };
  const dot = (p, r, col) => { const q = pr(p); ctx.beginPath(); ctx.arc(q[0], q[1], r, 0, TAU); ctx.fillStyle = col; ctx.fill(); };
  ctx.lineCap = ctx.lineJoin = "round";
  const all = samples(S), N = all.length - 1, k = floor(u * N + 1e-9), g = S.gen(u);
  if (S.mode === "path") {
    ctx.strokeStyle = C.pen; ctx.lineWidth = lw * 2;
    poly([...all.slice(0, k + 1).map((x) => x.at), g.at]);
  } else if (S.mode === "sweep") {
    const G = 12, every = S.every ?? 1;
    ctx.strokeStyle = C.ghost; ctx.lineWidth = lw;
    for (let j = 0; j <= k; j += N / G) poly(all[j].curve);                                  // (the curve where it was)
    for (let v = 0; v < g.curve.length; v += every) poly([...all.slice(0, k + 1).map((x) => x.curve[v]), g.curve[v]]);   // (each of its points' tracks)
    ctx.strokeStyle = C.pen; ctx.lineWidth = lw * 2.2;
    poly(g.curve);
  } else {
    ctx.strokeStyle = C.ghost; ctx.lineWidth = lw;
    if (!S.once) for (const l of all[0].lines) poly(l);                                      // (where it started)
    ctx.strokeStyle = C.pen; ctx.lineWidth = lw * 2;
    for (const l of g.lines) poly(l, { fill: S.fill ? C.fill : null });
  }
  ctx.strokeStyle = C.rig; ctx.lineWidth = lw;
  for (const l of g.rig ?? []) poly(l);
  for (const p of g.dots ?? []) dot(p, lw * 2.4, C.dot);
  if (S.mode === "path") dot(g.at, lw * 3, C.pen);
  if (law && S.law && g.law !== undefined) {
    ctx.fillStyle = C.text; ctx.font = `${max(10, round(s / 11))}px ui-monospace, monospace`; ctx.textAlign = "center";
    ctx.fillText(`${S.law} = ${(abs(g.law) < 5e-4 ? 0 : g.law).toFixed(3)}`, w / 2, h - max(6, h * .035));
  }
}
const round = Math.round;
