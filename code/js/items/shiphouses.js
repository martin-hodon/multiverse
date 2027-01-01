// A SHIP'S HOUSES (2026-12-27): the castles, quarterdecks, poops and stern cabins of a hull (items.js `hull`, its `houses`),
// built on the hull's own lines. They were boxes set on it: wider than the stern they stood on, hanging out over the
// water, their boards apart. A house's side goes on where the hull's side ends; where it is to be wider (`least`), a
// counter spreads from the hull below it, so that nothing hangs.
//   { from, to      shares of the length (over 1: out past the stem),
//     y, h          the deck it stands on, and its own floor's height over that; `rail` the parapet over the floor (0: none)
//     least         its breadth at least, a share of the beam: a number, or a line over its own length [[0, a], [1, b]]
//     open          "to" | "from": the end that looks along the deck -- a bulkhead with a doorway into the room behind it
//                   (2026-12-29: a board painted dark till then), a rail over it, steps up
//     windows, side n in the stern, n along each side;  crenels  the parapet notched
//     material, deckMaterial, glass, trim }
const NEAR = .02, STEP = .27, DOOR = { w: .9, h: 1.9, least: 1.72 };   // (a doorway as high as the room lets it be; under `least` none: nobody would pass)
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

// `K`: the hull's kit -- { L, B, lineAt, halfAt(t, y), sheerAt(t), emit(material), box(material, at, size, yaw), rod(material, path, r) }
export function shipHouse(h, K) {
  const { L, B, lineAt, halfAt, sheerAt } = K, wood = h.material ?? "planks", rail = h.rail ?? 0, floor = h.y + h.h, top = floor + rail;
  const e = K.emit(wood), n = Math.max(3, Math.round((h.to - h.from) * 28)), held = (t) => Math.max(0, Math.min(1, t));
  // ---- its outline at the share f of its own length: the points of one side from below up, [x, y, half breadth] ----
  const breadth = (f) => {
    const t = held(h.from + (h.to - h.from) * f);
    return { t, w: Math.max(halfAt(t, sheerAt(t)), B / 2 * lineAt(h.least ?? 0, f)) };
  };
  const side = (f) => {
    const x = L * (h.from + (h.to - h.from) * f), { t, w } = breadth(f), sheer = sheerAt(t), foot = Math.min(h.y, sheer);
    const out = w - halfAt(t, foot), low = foot - Math.max(0, out) * 1.1 - Math.max(0, Math.abs(x / L - t) * L * .5);   // (the counter: as steep as it is wide)
    const from = w - halfAt(t, sheer) > NEAR || Math.abs(x / L - t) > 1e-6 ? [[L * t, low, Math.min(w, halfAt(t, low))], [x, h.y, w]] : [[x, Math.min(floor, Math.max(h.y, sheer) - NEAR), w], [x, Math.min(floor, Math.max(h.y, sheer)), w]];
    return [...from, [x, floor, w], [x, top, w * .97]];
  };
  const rows = Array.from({ length: n + 1 }, (_, i) => side(i / n));
  const face = (q, out) => {   // four corners, turned to look along `out`
    let N = cross(q[1].map((v, k) => v - q[0][k]), q[2].map((v, k) => v - q[0][k])); const l = Math.hypot(...N);
    if (l < 1e-9) { N = cross(q[2].map((v, k) => v - q[0][k]), q[3].map((v, k) => v - q[0][k])); }
    const m = Math.hypot(...N) || 1, s = Math.sign(N[0] * out[0] + N[1] * out[1] + N[2] * out[2]) || 1; N = N.map((v) => v / m * s);
    e.quad(...q.map((p) => e.vert(p, N, [Math.abs(N[0]) > .7 ? p[2] : p[0], p[1]])));
  };
  const at = ([x, y, w], sg) => [x, y, w * sg];
  // ---- the sides, and the parapet's inner face; the parapet notched where it has crenels ----
  const notch = h.crenels ? Math.max(2, 2 * Math.round((h.to - h.from) * L / 1.5) + 1) : 0;
  for (const sg of [-1, 1]) {
    for (let i = 0; i < n; i++) for (let k = 0; k < 2; k++) {
      const q = [at(rows[i][k], sg), at(rows[i + 1][k], sg), at(rows[i + 1][k + 1], sg), at(rows[i][k + 1], sg)];
      face(q, [0, 0, sg]); face(q, [0, 0, -sg]);   // (from the room within, and past the stem from under the counter)
    }
    const m = notch || n;
    if (rail) for (let i = 0; i < m; i++) {
      const [a, b] = [side(i / m), side((i + 1) / m)], up = notch && i % 2 ? .62 : 1, lift = (s) => [s[3][0], floor + rail * up, s[3][2]];
      const q = [at(a[2], sg), at(b[2], sg), at(lift(b), sg), at(lift(a), sg)];
      face(q, [0, 0, sg]); face(q, [0, 0, -sg]);
    }
  }
  // ---- its floor, seen from under too ----
  const d = K.emit(h.deckMaterial ?? "deck");
  for (const up of [1, -1]) {
    const ids = rows.map((r) => [-1, 1].map((sg) => d.vert(at(r[2], sg), [0, up, 0], [r[2][0], r[2][2] * sg])));
    for (let i = 0; i < n; i++) d.quad(ids[i][0], ids[i][1], ids[i + 1][1], ids[i + 1][0]);
  }
  // ---- its ends ----
  for (const [f, sx, name] of [[0, -1, "from"], [1, 1, "to"]]) {
    const r = rows[f * n], w = r[2][2], x = r[2][0], open = h.open === name, tall = Math.min(DOOR.h, h.h - .1), door = open && tall >= DOOR.least ? tall : 0;
    const wall = (a, b) => { const q = [at(a, -1), at(a, 1), at(b, 1), at(b, -1)]; face(q, [sx, 0, 0]); face(q, [-sx, 0, 0]); };
    if (!door) for (let k = 0; k < 2; k++) wall(r[k], r[k + 1]);
    else doorway(r, w, x, sx, door);
    if (!open) {
      if (rail) { const q = [at(r[2], -1), at(r[2], 1), at(r[3], 1), at(r[3], -1)]; face(q, [sx, 0, 0]); face(q, [-sx, 0, 0]); }
      if (rail && !notch) K.rod("wood", [at(r[3], -1), at(r[3], 1)], .06);
      if (name === "from") windows(h.windows, (u) => [x - .02, h.y + h.h * .55, w * 1.5 * (u - .5)], 90, Math.min(.7, w * 1.1 / Math.max(1, h.windows)));
      continue;
    }
    // (the bulkhead: from the deck up, a door in its middle, a rail over it between two flights of steps)
    const wide = Math.min(.9, w * .3), z = w * .74, run = Math.ceil(h.h / STEP);
    if (!door && h.y < r[1][1]) wall([x, h.y, w], [x, r[1][1], w]);
    if (rail) {
      const b = z - wide / 2 - .05;
      K.rod("wood", [[x, floor + rail * .9, -b], [x, floor + rail * .9, b]], .05);
      for (let i = 0; i <= 6; i++) K.box("wood", [x, floor + rail * .45, -b + 2 * b * i / 6], [.07, rail * .9, .07]);
    }
    if (h.steps !== false) for (const sg of [-1, 1]) {
      const foot = [x + sx * (.12 + (run - 1) * .23), h.y], head = [x + sx * .04, floor - .06];   // (each flight on its two strings, from the deck to the bulkhead's head)
      for (const e of [-1, 1]) K.rod("wood", [foot, head].map(([X, Y]) => [X, Y, z * sg + e * (wide / 2 - .03)]), .045);
      for (let i = 1; i < run; i++) K.box("wood", [x + sx * (.12 + (run - 1 - i) * .23), h.y + h.h * i / run - .03, z * sg], [.25, .06, wide]);
    }
  }
  if (rail && !notch) for (const sg of [-1, 1]) K.rod("wood", rows.map((r) => at(r[3], sg)), .06);
  // ---- a bulkhead with a way through it: its wall beside and over the opening, a frame, the leaf laid back against it ----
  function doorway(r, w, x, sx, tall) {
    const head = h.y + tall, half = DOOR.w / 2, both = (q) => { face(q, [sx, 0, 0]); face(q, [-sx, 0, 0]); };
    for (const sg of [-1, 1]) both([[x, h.y, half * sg], [x, h.y, w * sg], [x, head, w * sg], [x, head, half * sg]]);
    both([[x, head, -w], [x, head, w], [x, floor, w], [x, floor, -w]]);
    for (const sg of [-1, 1]) K.box("wood", [x, h.y + tall / 2, (half + .04) * sg], [.14, tall, .08]);
    K.box("wood", [x, head + .04, 0], [.14, .08, DOOR.w + .16]);
    if (w > half + DOOR.w + .2) K.box("dark", [x + sx * .09, h.y + tall / 2, half + .1 + DOOR.w / 2], [.05, tall - .06, DOOR.w - .04]);
  }
  // ---- its windows: a frame and its pane, standing a little proud ----
  function windows(k, place, yaw, wide = .6) {
    for (let i = 0; i < (k ?? 0); i++) {
      const spot = place((i + .5) / k); if (!spot) continue;   // (behind the hull's own side)
      const [x, y, z] = spot, tall = Math.min(.9, h.h * .5);
      K.box(h.trim ?? "wood", [x, y, z], [wide + .16, tall + .16, .06], yaw); K.box(h.glass ?? "#3a4a54", [x, y, z], [wide, tall, .1], yaw);
    }
  }
  for (const sg of [-1, 1]) windows(h.side, (u) => { const f = .12 + .76 * u, s = side(f); if (sheerAt(breadth(f).t) > h.y + h.h * .4) return null; return [s[2][0], h.y + h.h * .55, (s[2][2] + .01) * sg]; }, 0);
}
