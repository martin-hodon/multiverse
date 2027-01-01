// A SHIP'S DECKS (2026-12-29): where one can stand and walk on a ship as it is drawn -- the waist, up the ladder to the
// quarterdeck and the poop, forward to the forecastle -- read from the item's own triangles, not from numbers beside them.
// The hull's box is cut into cells CELL square and BIN high; every triangle marks the bins it runs through, and a level
// one is a floor where a body has room over it. What is reached from the gangplank's deck by steps of at most STEP is
// deck; sails and ropes are walked through, everything else is a wall. `over`: how far above that deck it looks.
//   decksOf(built, { at: [x, y, z], over })  -> { floorsAt(x, z), bars(x, z, feet, tall), floors } in the item's own frame
//     floorsAt  the heights one can stand at there (none: [])
//     bars      is there no way for a body with its feet at that height? Its feet go up or down to the floor there, a step at
//               most; its legs are a line, its breast and head BODY wide (a tread ahead stops no shoulder)
//   = answers(survey(built, …)): the survey is the slow part (0.01 to 2 s) and plain data -- a worker's (decksurvey.js)
//     floors    every level place with room over it: { x, y, z, deck, reached } (test/deckcheck.mjs; `deck`: laid as one)
const CELL = .2, BIN = .1, STEP = .5, HEAD = 1.65, UNDER = 4, OVER = 9, LEVEL = .72, FINE = CELL / 2, BODY = .2, BREAST = 1;
const AROUND = [0, 1, 2, 3, 4, 5, 6, 7].map((k) => [Math.cos(k * Math.PI / 4), Math.sin(k * Math.PI / 4)]);
const SOFT = new Set(["rope", "cloth", "cord", "hemp"]);

// the bins the solid triangles run through, and how high each level bin's face is
function marks(built, grid) {
  const { x0, y0, z0, nx, ny, nz } = grid, bins = new Uint8Array(nx * ny * nz), level = new Float32Array(nx * ny * nz).fill(-1);   // (a bin: 1 taken, 2 level, 4 of a deck's boards)
  for (const g of built.groups) {
    if ([...g.roles].every((r) => SOFT.has(r))) continue;
    const { pos, idx } = g, laid = g.roles.has("deck") ? 7 : 3;
    for (let t = 0; t < idx.length; t += 3) {   // (numbers alone, no arrays: a ship of the line has 200 000 of these)
      const a = 3 * idx[t], b = 3 * idx[t + 1], c = 3 * idx[t + 2], ax = pos[a] - x0, ay = pos[a + 1] - y0, az = pos[a + 2] - z0;
      const ux = pos[b] - x0 - ax, uy = pos[b + 1] - y0 - ay, uz = pos[b + 2] - z0 - az, wx = pos[c] - x0 - ax, wy = pos[c + 1] - y0 - ay, wz = pos[c + 2] - z0 - az;
      if (ay + Math.max(0, uy, wy) < 0 || ay + Math.min(0, uy, wy) > ny * BIN) continue;
      const nX = uy * wz - uz * wy, nY = uz * wx - ux * wz, nZ = ux * wy - uy * wx, area = nX * nX + nY * nY + nZ * nZ; if (area < 1e-18) continue;
      const flat = nY * nY > LEVEL * LEVEL * area, vx = ux - wx, vy = uy - wy, vz = uz - wz;
      const m = Math.max(1, Math.ceil(Math.sqrt(Math.max(ux * ux + uy * uy + uz * uz, wx * wx + wy * wy + wz * wz, vx * vx + vy * vy + vz * vz)) / FINE));
      for (let i = 0; i <= m; i++) for (let j = 0; i + j <= m; j++) {
        const p = i / m, q = j / m, x = ax + ux * p + wx * q, y = ay + uy * p + wy * q, z = az + uz * p + wz * q, I = Math.floor(x / CELL), J = Math.floor(y / BIN), K = Math.floor(z / CELL);
        if (I < 0 || J < 0 || K < 0 || I >= nx || J >= ny || K >= nz) continue;
        const k = (I * nz + K) * ny + J; bins[k] |= flat ? laid : 1; if (flat && y > level[k]) level[k] = y;
      }
    }
  }
  return { bins, level };
}

// the same as a moving floor's footing (index.html collides, bedsOf): asked and answered from the point `o` of the item
export function footingFrom(data, o) {
  const D = answers(data);
  return { floorsAt: (x, z) => D.floorsAt(x + o[0], z + o[2]).map((y) => y - o[1]), bars: (x, z, feet, tall) => D.bars(x + o[0], z + o[2], feet + o[1], tall),
           floors: D.floors.map((f) => ({ ...f, x: f.x - o[0], y: f.y - o[1], z: f.z - o[2] })) };
}

export const decksOf = (built, opts) => answers(survey(built, opts));

// -> { grid, bins, first, y, deck, reached }: the floors cell after cell, those of cell c from first[c] to first[c + 1]
export function survey(built, { at, over = OVER }) {
  const { lo, hi } = built.bounds, y0 = at[1] - UNDER, grid = { x0: lo[0], y0, z0: lo[2], nx: Math.ceil((hi[0] - lo[0]) / CELL) + 1, ny: Math.round((UNDER + over) / BIN), nz: Math.ceil((hi[2] - lo[2]) / CELL) + 1 };
  const { nx, ny, nz } = grid, { bins, level } = marks(built, grid), room = Math.round(HEAD / BIN), foot = Math.round(STEP / BIN);
  // THE FLOORS: a level face with room for a body over it (what is lower than a step does not stop one)
  const floors = Array.from({ length: nx * nz }, () => []), all = [];
  for (let k = 0; k < level.length; k++) {
    if (level[k] < 0) continue;
    const cell = Math.floor(k / ny), J = k % ny; let free = J + room < ny;
    for (let j = J + foot; free && j <= J + room; j++) if (bins[k + j - J]) free = false;
    if (free) { const f = { cell, y: level[k] + y0, patch: -1, reached: false, deck: !!(bins[k] & 4) }; floors[cell].push(f); all.push(f); }
  }
  // (the floors one step away)
  const beside = (f) => {
    const i = Math.floor(f.cell / nz), k = f.cell % nz, near = [];
    for (const c of [i ? f.cell - nz : -1, i + 1 < nx ? f.cell + nz : -1, k ? f.cell - 1 : -1, k + 1 < nz ? f.cell + 1 : -1]) if (c >= 0) for (const o of floors[c]) if (Math.abs(o.y - f.y) <= STEP) near.push(o);
    return near;
  };
  const spread = (start, visit) => { const stack = [start]; visit(start); while (stack.length) for (const o of beside(stack.pop())) if (o.patch < 0) { visit(o); stack.push(o); } };
  const mid = (f) => [grid.x0 + (Math.floor(f.cell / nz) + .5) * CELL, f.y, grid.z0 + (f.cell % nz + .5) * CELL];
  let patches = 0;
  for (const f of all) if (f.patch < 0) { const id = patches++; spread(f, (o) => { o.patch = id; }); }
  // THE DECK is every patch one steps onto from the gangplank: those with a floor of its height within two metres of it
  const landed = new Set(all.filter((f) => { const [x, , z] = mid(f); return Math.abs(f.y - at[1]) < STEP && Math.hypot(x - at[0], z - at[2]) < 2; }).map((f) => f.patch));
  const first = new Uint32Array(nx * nz + 1); for (const f of all) first[f.cell + 1]++;
  for (let c = 0; c < nx * nz; c++) first[c + 1] += first[c];   // (`all` runs cell after cell, as the bins do)
  return { grid, bins, first, y: Float32Array.from(all, (f) => f.y), deck: Uint8Array.from(all, (f) => f.deck), reached: Uint8Array.from(all, (f) => landed.has(f.patch)) };
}

export function answers({ grid, bins, first, y: heights, deck, reached }) {
  const { x0, y0, z0, nx, ny, nz } = grid;
  const each = (c, take) => { for (let i = first[c]; i < first[c + 1]; i++) take(heights[i], i); };
  const cellAt = (x, z) => { const i = Math.floor((x - x0) / CELL), k = Math.floor((z - z0) / CELL); return i < 0 || k < 0 || i >= nx || k >= nz ? -1 : i * nz + k; };
  const filled = (x, z, a, b) => {
    const c = cellAt(x, z); if (c < 0) return false;
    for (let j = Math.max(0, Math.floor((a - y0) / BIN)), to = Math.min(ny, Math.ceil((b - y0) / BIN)); j < to; j++) if (bins[c * ny + j]) return true;
    return false;
  };
  return {
    floorsAt: (x, z) => { const c = cellAt(x, z); const out = []; if (c >= 0) each(c, (y, i) => { if (reached[i]) out.push(y); }); return out; },
    bars: (x, z, feet, tall = HEAD) => {
      const c = cellAt(x, z); if (c < 0) return false;
      let y = -Infinity; each(c, (h, i) => { if (reached[i] && h <= feet + STEP && h > y) y = h; });
      if (y < feet - STEP) y = feet;
      return filled(x, z, y + STEP, y + tall) || AROUND.some(([u, w]) => filled(x + u * BODY, z + w * BODY, y + BREAST, y + tall));
    },
    get floors() {
      const out = [];
      for (let c = 0; c < nx * nz; c++) each(c, (y, i) => out.push({ x: x0 + (Math.floor(c / nz) + .5) * CELL, y, z: z0 + (c % nz + .5) * CELL, deck: !!deck[i], reached: !!reached[i] }));
      return out;
    },
  };
}
