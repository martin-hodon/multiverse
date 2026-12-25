// MINT MARKET -- the lot: a grid of tiles (outside / shop floor), fixtures on it, dirt, paths.
// Fixtures face south: a fixture at (x, y) of width w covers tiles (x..x+w-1, y); people use it from the tile in
// front, (x+i, y+1). The shop's walls run around the floor; people cross between outside and floor only through a
// door fixture (a floor tile whose south neighbour is outside), moving straight north/south.
import { FIXTURES, FACINGS } from "./data.js";

export const OUT = 0, FLOOR = 1;
export const W = 34, H = 24;            // the lot; rows H-2.. are the street pavement
export const STREET = H - 2;

export class World {
  constructor() {
    this.floor = new Uint8Array(W * H);  // OUT / FLOOR
    this.occ = new Int32Array(W * H);    // fixture id + 1 blocking the tile, 0 free
    this.dirt = new Float32Array(W * H); // 0..1.5
    this.spill = new Uint8Array(W * H);  // a broken jar etc. (a puddle drawn, dirt 1.2)
    this.fixtures = new Map();           // id -> fixture
    this.nextId = 1;
    this.jobs = [];                      // construction: {id, kind:'fixture'|'floor', tiles:[i], fx, work, done, workers:Set}
    this.version = 0;                    // bumps on any layout change (path caches)
  }
  idx(x, y) { return y * W + x; }
  inside(x, y) { return x >= 0 && y >= 0 && x < W && y < H; }
  isFloor(x, y) { return this.inside(x, y) && this.floor[y * W + x] === FLOOR; }
  floorCount() { let n = 0; for (const v of this.floor) n += v; return n; }

  startLayout() {
    // a modest first shop: 16 x 9 floor above the street, doors in the middle of the front wall
    for (let y = STREET - 9; y < STREET; y++) for (let x = 9; x < 25; x++) this.floor[this.idx(x, y)] = FLOOR;
    this.version++;
  }

  fixtureAt(x, y) { const o = this.inside(x, y) ? this.occ[this.idx(x, y)] : 0; return o ? this.fixtures.get(o - 1) : null; }

  // can this kind go at (x, y)? -> "" or the reason
  canPlace(key, x, y) {
    const d = FIXTURES[key];
    for (let i = 0; i < d.w; i++) {
      const tx = x + i;
      if (!this.isFloor(tx, y)) return "needs shop floor";
      if (this.occ[this.idx(tx, y)]) return "something is in the way";
      if (this.jobs.some((j) => j.tiles.includes(this.idx(tx, y)))) return "a building site is there";
      if (d.kind === "door") { if (this.isFloor(tx, y + 1) || y + 1 >= H) return "doors go on the front wall (street side)"; }
      else {
        if (!this.isFloor(tx, y + 1) && d.kind !== "decor") return "leave the tile in front free (it opens south)";
        const f = this.fixtureAt(tx, y + 1);
        if (f && d.kind !== "decor" && FIXTURES[f.key].kind !== "door") return "the tile in front is blocked";
      }
    }
    // would it cut a part of the floor off? place it tentatively and compare
    if (d.kind !== "door") {
      const before = this.unreachable();
      for (let i = 0; i < d.w; i++) this.occ[this.idx(x + i, y)] = -1;
      const after = this.unreachable();
      for (let i = 0; i < d.w; i++) this.occ[this.idx(x + i, y)] = 0;
      if (after > before) return "that would block an aisle";
    }
    return "";
  }

  add(key, x, y, extra = {}) {
    const d = FIXTURES[key], id = this.nextId++;
    const f = { id, key, x, y, w: d.w, built: true, staff: null, queue: [], slots: [], ...extra };
    if (d.kind === "stock") for (let s = 0; s < FACINGS[d.layout].length; s++) f.slots.push({ prod: null, n: 0 });
    this.fixtures.set(id, f);
    for (let i = 0; i < d.w; i++) if (d.kind !== "door") this.occ[this.idx(x + i, y)] = id + 1;
    this.version++;
    return f;
  }
  remove(f) {
    for (let i = 0; i < f.w; i++) if (this.occ[this.idx(f.x + i, f.y)] === f.id + 1) this.occ[this.idx(f.x + i, f.y)] = 0;
    this.fixtures.delete(f.id);
    this.version++;
  }
  doors() { return [...this.fixtures.values()].filter((f) => f.built && FIXTURES[f.key].kind === "door"); }
  doorTiles() { const t = []; for (const f of this.doors()) for (let i = 0; i < f.w; i++) t.push([f.x + i, f.y]); return t; }
  isDoor(x, y) { return this.doorTiles().some(([a, b]) => a === x && b === y); }

  // walkable for people (fixture tiles block, door tiles don't)
  free(x, y) { return this.inside(x, y) && !this.occ[this.idx(x, y)]; }

  // moving from (x,y) to (nx,ny): walls between floor and outside except straight through a door
  step(x, y, nx, ny, doorSet) {
    if (!this.free(nx, ny)) return false;
    const a = this.floor[this.idx(x, y)], b = this.floor[this.idx(nx, ny)];
    if (a === b) return true;
    if (nx !== x) return false;
    const fl = a === FLOOR ? this.idx(x, y) : this.idx(nx, ny);
    return doorSet.has(fl);
  }
  doorSet() {
    if (this._dsv !== this.version) { this._ds = new Set(this.doorTiles().map(([x, y]) => this.idx(x, y))); this._dsv = this.version; }
    return this._ds;
  }

  // how many free floor tiles can't be reached from the street (0 when all is well; no doors: all count)
  unreachable() {
    const ds = this.doorSet(), seen = this.flood(1, STREET + 1, ds);
    let n = 0;
    for (let i = 0; i < W * H; i++) if (this.floor[i] === FLOOR && !this.occ[i] && !seen[i]) n++;
    return n;
  }
  flood(sx, sy, ds) {
    const seen = new Uint8Array(W * H), q = [this.idx(sx, sy)];
    seen[q[0]] = 1;
    while (q.length) {
      const i = q.pop(), x = i % W, y = (i / W) | 0;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const nx = x + dx, ny = y + dy;
        if (!this.inside(nx, ny)) continue;
        const j = this.idx(nx, ny);
        if (seen[j] || !this.step(x, y, nx, ny, ds)) continue;
        seen[j] = 1; q.push(j);
      }
    }
    return seen;
  }

  // A* on the grid, 8 directions without corner cutting -> [[x,y],...] tile centres (excluding the start) or null
  path(sx, sy, tx, ty) {
    sx = Math.round(sx); sy = Math.round(sy);
    if (!this.inside(sx, sy) || !this.inside(tx, ty)) return null;
    if (sx === tx && sy === ty) return [];
    const ds = this.doorSet(), N = W * H;
    const g = new Float32Array(N).fill(1e9), from = new Int32Array(N).fill(-1), closed = new Uint8Array(N);
    const s = this.idx(sx, sy), t = this.idx(tx, ty);
    const h = (i) => { const x = i % W, y = (i / W) | 0, dx = Math.abs(x - tx), dy = Math.abs(y - ty); return Math.max(dx, dy) + 0.41 * Math.min(dx, dy); };
    const open = new Heap();
    g[s] = 0; open.push(s, h(s));
    while (open.size) {
      const i = open.pop();
      if (i === t) break;
      if (closed[i]) continue;
      closed[i] = 1;
      const x = i % W, y = (i / W) | 0;
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
        if (!dx && !dy) continue;
        const nx = x + dx, ny = y + dy;
        if (!this.inside(nx, ny)) continue;
        const j = this.idx(nx, ny);
        // the start tile may be a fixture tile (staff stepping out from behind a counter)
        if (j !== t && !this.free(nx, ny)) continue;
        if (dx && dy) {
          if (!this.step(x, y, nx, y, ds) || !this.step(x, y, x, ny, ds)) continue;
          if (this.floor[i] !== this.floor[j]) continue;
        } else if (!(j === t && this.occ[j]) && !this.step(x, y, nx, ny, ds)) continue;
        const c = g[i] + (dx && dy ? 1.414 : 1) + (this.floor[j] === FLOOR ? 0 : 0.15);
        if (c < g[j]) { g[j] = c; from[j] = i; open.push(j, c + h(j)); }
      }
    }
    if (from[t] < 0) return null;
    const out = [];
    for (let i = t; i !== s; i = from[i]) out.push([i % W, (i / W) | 0]);
    return out.reverse();
  }
}

class Heap {
  constructor() { this.k = []; this.p = []; }
  get size() { return this.k.length; }
  push(k, p) {
    const K = this.k, P = this.p; let i = K.length; K.push(k); P.push(p);
    while (i > 0) { const u = (i - 1) >> 1; if (P[u] <= p) break; K[i] = K[u]; P[i] = P[u]; i = u; }
    K[i] = k; P[i] = p;
  }
  pop() {
    const K = this.k, P = this.p, top = K[0], k = K.pop(), p = P.pop();
    if (K.length) {
      let i = 0; const n = K.length;
      for (;;) { let c = 2 * i + 1; if (c >= n) break; if (c + 1 < n && P[c + 1] < P[c]) c++; if (P[c] >= p) break; K[i] = K[c]; P[i] = P[c]; i = c; }
      K[i] = k; P[i] = p;
    }
    return top;
  }
}
