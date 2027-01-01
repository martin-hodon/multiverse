// THE COUNTRY AS IT IS SEEN (docs/country.md): the land past the home square (land.js), drawn as tiles round the traveller --
// small ones near, each twice the size of the last farther out -- made in a worker and put in one a frame, so nothing
// ever waits for them.
//   const country = createCountry({ scene, cfg, look, R, materials: { ground, water, track, crop }, mark })
//   country.land                 land.js's functions (heights, water, places, roads)
//   country.update(eye)          every frame; asks for what is missing, nearest first, and shows what covers the view best
//   country.chart({ x, z, S, n }) a promise of a square of the map (chart.js), RGBA
//   country.settled()            is everything wanted now drawn? (the loading screen waits for the first of it)
import * as THREE from "three";
import { makeCountry } from "./land.js";
import { makeCover } from "./cover.js";
import { riverStretch, STRETCH } from "./tiles.js";
import { NOGRASS_LAYER } from "../plants/grass.js";

const KEEP = 15, AHEAD = 3;                     // (KEEP: s a tile out of use is kept; AHEAD: how many the worker is given at once)

export function createCountry({ scene, cfg, look, R, materials, mark = () => {} }) {
  const land = makeCountry(cfg), group = new THREE.Group(); group.name = "country"; scene.add(group);
  const cover = makeCover(R), { S0, SPLIT, VIEW } = cover;
  const worker = new Worker(new URL("./worker.js", import.meta.url), { type: "module" });
  worker.postMessage({ cfg, look });
  const tiles = new Map(), arrived = [], asked = new Set(), listeners = [];   // tiles: key -> { x, z, S, group | null (nothing of it is ours), used }
  let shown = new Set(), wanted = [], clock = 0, lastAt = null;
  const charts = new Map(); let chartNo = 0;   // (its number -> who waits for it)
  worker.onmessage = ({ data }) => { if (data.rgba) { charts.get(data.key)(data.rgba); charts.delete(data.key); } else arrived.push(data); };
  worker.onerror = (e) => { e.preventDefault?.(); console.error("country: the worker failed (" + (e.message || "?") + ")"); };

  const geometry = (arrays, sizes) => { const g = new THREE.BufferGeometry(); for (const [name, [a, n]] of Object.entries(sizes)) g.setAttribute(name, new THREE.BufferAttribute(a, n)); g.setIndex(new THREE.BufferAttribute(arrays.idx, 1)); g.computeBoundingSphere(); return g; };
  const waterGeometry = (w) => geometry(w, { position: [w.pos, 3], river: [w.river, 1], fall: [w.fall, 1], flow: [w.flow, 2], wdepth: [w.wdepth, 1], open: [w.open, 1], depth: [w.depth, 1], surf: [w.surf, 1] });
  // the river, a stretch at a time (tiles.js riverStretch): those in sight, one more a frame
  const river = new Map();   // its number -> its mesh, null (none there)
  function tendRiver(eye) {
    const a = Math.floor((eye.x - VIEW) / STRETCH), b = Math.floor((eye.x + VIEW) / STRETCH), mid = Math.floor(eye.x / STRETCH);
    for (const [k, m] of river) if (k < a - 2 || k > b + 2) { if (m) { group.remove(m); m.geometry.dispose(); } river.delete(k); }
    for (let n = 0; n <= b - mid; n++) for (const k of n ? [mid - n, mid + n] : [mid]) if (!river.has(k)) {
      const w = riverStretch(land, k); let m = null; if (w) { m = new THREE.Mesh(waterGeometry(w), materials.water); m.matrixAutoUpdate = false; m.userData.noMerge = true; group.add(m); }
      river.set(k, m); if (m) return;
    }
  }
  function put({ key, tile }) {
    asked.delete(key);
    const T = { key, ...cover.squareOf(key), group: null, used: clock, trees: tile?.trees ?? null };
    if (tile) {
      const g = T.group = new THREE.Group(), add = (geo, mat) => { const m = new THREE.Mesh(geo, mat); m.matrixAutoUpdate = false; m.userData.noMerge = true; g.add(m); return m; };
      mark(add(geometry(tile.ground, { position: [tile.ground.pos, 3], normal: [tile.ground.nor, 3], color: [tile.ground.col, 3] }), materials.ground));
      if (tile.water) add(waterGeometry(tile.water), materials.water);
      if (tile.roads) { const r = tile.roads, m = add(geometry(r, { position: [r.pos, 3], uv: [r.uv, 2], roadW: [r.w, 1] }), materials.track); m.userData.cut = true; m.layers.enable(NOGRASS_LAYER); }
      if (tile.crops) { const r = tile.crops; add(geometry(r, { position: [r.pos, 3], uv: [r.uv, 2], plant: [r.plant, 3], color: [r.col, 3] }), materials.crop).userData.cut = true; }
      g.name = "country " + key; g.matrixAutoUpdate = false; g.visible = false; group.add(g);
    }
    tiles.set(key, T);
  }
  const drop = (T) => { tiles.delete(T.key); if (T.group) { group.remove(T.group); for (const m of T.group.children) m.geometry?.dispose(); } };

  function choose(eye) {   // (cover.js says which)
    const { show, want } = cover.choose(eye, tiles, clock), now = new Set(show); wanted = want;
    for (const T of shown) if (!now.has(T) && T.group) T.group.visible = false;
    for (const T of now) if (T.group) T.group.visible = true;
    const changed = now.size !== shown.size || [...now].some((T) => !shown.has(T));
    shown = now;
    if (changed) for (const f of listeners) f(shown);
  }

  const field = {
    land, group, worker, S0, SPLIT,
    haste: 1,                                // tiles put in a frame (more behind the loading screen)
    onTiles: (f) => listeners.push(f),       // f(the tiles shown): whenever they change
    chart: (square) => new Promise((ok) => { const key = ++chartNo; charts.set(key, ok); worker.postMessage({ key, chart: square }); }),
    settled: () => !wanted.length && !asked.size && !arrived.length && lastAt !== null,
    shown: () => shown,
    stats: () => ({ tiles: tiles.size, shown: shown.size, waiting: wanted.length + asked.size, tris: [...shown].reduce((a, T) => a + (T.group?.children.reduce((s, m) => s + (m.geometry?.index.count ?? 0) / 3, 0) ?? 0), 0) }),
    update(eye, t = performance.now() / 1000) {
      const got = arrived.splice(0, field.haste); got.forEach(put); if (!got.length && cfg.river) tendRiver(eye);
      if (!got.length && lastAt && t - clock < .25 && Math.hypot(eye.x - lastAt.x, eye.z - lastAt.z) < 8) return;
      clock = t; lastAt = { x: eye.x, z: eye.z };
      choose(eye);
      for (const w of wanted) { if (asked.size >= AHEAD) break; if (asked.has(w.key)) continue; asked.add(w.key); worker.postMessage({ key: w.key, tile: { x: w.x, z: w.z, S: w.S, near: w.S < S0 + 1, step: Math.round(w.S / S0) } }); }
      for (const T of [...tiles.values()]) if (clock - T.used > KEEP) drop(T);
    },
  };
  return field;
}
