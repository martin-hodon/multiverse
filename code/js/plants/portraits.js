// THE PLANTS' PORTRAITS: every variant of a few kinds, drawn by the plant field itself (render.js: its own shaders, so its own
// colours, its season and its snow) from AROUND directions and at HEIGHTS over the horizon, each view a cell of one picture. A
// tree far off is then a flat card turned to the eye that shows the two directions and the two heights nearest to where it is
// seen from: the same tree, for two triangles, from above as well.
//   const P = createPortraits(renderer, plants, kinds)
//   P.look(kind, seed) -> { row, tint, H, r } of the plant `plants` would grow of that seed at scale 1: its row of the picture; its height; half its card
//   P.tend(n)          n more views drawn (each frame; again when the snow or the season has changed)
//   P.ready()          is every view drawn?
//   P.colour({ card, row, dir, tint }) -> TSL vec4: its colour and its cover   card: vec2, -1..1; dir: from the plant to the eye
//   cardCorner         WGSL: the world's offset of a card's corner, -1..1, for that direction
import * as THREE from "three";
import { wgslFn, texture, uniform, mix, varying } from "three/tsl";
import { WIND } from "./grass.js";
import { SNOW } from "./foliage.js";
import { CLOUD } from "../sky/cloudshadow.js";

const CELL = 80, AROUND = 8, HEIGHTS = [0, 35, 70], VIEWS = AROUND * HEIGHTS.length, LEVELS = 4;   // (px; views; how many times the picture is halved: past that the cells would run together)
const LOD = 1, STALE = .12;                                                                        // (the plant's level that sits for it; how far the snow or the season may go before it is drawn again)
const ROOM = 1.15;   // (what a cell shows, in the plant's own reach: its topmost sprays stand over its height)
const RISE = (HEIGHTS[1] - HEIGHTS[0]) * Math.PI / 180;

export const cardCorner = wgslFn(`
  fn cardCorner(p: vec2<f32>, dir: vec3<f32>) -> vec3<f32> {
    let f = normalize(dir);
    let h = max(length(f.xz), 1e-4);
    let right = vec3<f32>(f.z, 0.0, -f.x) / h;
    return right * p.x + cross(f, right) * p.y;
  }`);

// the four views round a direction: their columns and their shares (each turn made in its middle third)
const views = wgslFn(`
  fn viewsOf(dir: vec3<f32>) -> vec4<f32> {
    let a = fract(atan2(dir.x, dir.z) / 6.2831853 + 1.0) * ${AROUND}.0;
    let e = clamp(atan2(dir.y, length(dir.xz)) / ${RISE.toFixed(5)}, 0.0, ${HEIGHTS.length - 1}.0);
    return vec4<f32>(floor(a), smoothstep(0.3, 0.7, fract(a)), min(floor(e), ${HEIGHTS.length - 2}.0), smoothstep(0.3, 0.7, e - min(floor(e), ${HEIGHTS.length - 2}.0)));
  }`);

export function createPortraits(renderer, plants, kinds) {
  const rows = kinds.flatMap((kind) => plants.variantsOf(kind).map(({ H, r }, n) => ({ kind, n, H, r: r * ROOM }))), first = new Map(kinds.map((k) => [k, rows.findIndex((q) => q.kind === k)]));
  const target = (w, h, samples) => {
    const t = new THREE.RenderTarget(w, h, { samples, depthBuffer: samples > 0, type: THREE.UnsignedByteType, format: THREE.RGBAFormat });
    t.texture.colorSpace = THREE.SRGBColorSpace; return t;
  };
  const sitter = target(CELL, CELL, 4), sheet = target(VIEWS * CELL, rows.length * CELL, 0), size = uniform(new THREE.Vector2(VIEWS * CELL, rows.length * CELL));
  sheet.texture.generateMipmaps = true;   // (while it is made: with room for the smaller ones; they are drawn once, when every view is in)
  sheet.texture.minFilter = THREE.LinearMipmapLinearFilter; sheet.texture.magFilter = THREE.LinearFilter;
  renderer.initRenderTarget(sheet); sheet.texture.generateMipmaps = false;
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 1, 400), at = new THREE.Vector2(), clear = new THREE.Color();
  const total = rows.length * VIEWS;
  const dress = [SNOW, ...Object.values(plants.SEASON)], worn = () => dress.map((u) => u.value);   // (what its colours hang on)
  let done = 0, drawn = worn(), whole = false;

  function sit(k, alone) {   // view k: its plant alone before the camera
    const { kind, n, H, r } = rows[Math.floor(k / VIEWS)], v = k % VIEWS, a = v % AROUND / AROUND * 2 * Math.PI, e = HEIGHTS[Math.floor(v / AROUND)] * Math.PI / 180;
    cam.left = cam.bottom = -r; cam.right = cam.top = r; cam.updateProjectionMatrix();
    cam.position.set(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)).multiplyScalar(200); cam.position.y += H / 2;
    cam.lookAt(0, H / 2, 0); cam.updateMatrixWorld(true);
    alone(kind, n, LOD);
    renderer.setRenderTarget(sitter); renderer.clear(); renderer.render(plants.group, cam);
    renderer.copyTextureToTexture(sitter.texture, sheet.texture, null, at.set(v * CELL, Math.floor(k / VIEWS) * CELL));
  }
  return {
    rows, picture: sheet.texture,
    look(kind, seed) { const { v, tint } = plants.lookOf(kind, seed), row = first.get(kind) + v; return { row, tint, H: rows[row].H, r: rows[row].r }; },
    ready: () => whole,
    tend(n) {
      if (done >= total) { if (dress.every((u, i) => Math.abs(u.value - drawn[i]) < STALE)) return; done = 0; }
      if (!done) drawn = worn();
      const was = renderer.getRenderTarget(), alpha = renderer.getClearAlpha(), wind = WIND.strength.value, cloud = CLOUD.amount.value; renderer.getClearColor(clear);
      renderer.setClearColor(0, 0); WIND.strength.value = 0; CLOUD.amount.value = 0;   // (held still, in no cloud's shadow)
      plants.sitting((alone) => { for (const end = Math.min(total, done + n); done < end; done++) sit(done, alone); });
      WIND.strength.value = wind; CLOUD.amount.value = cloud; renderer.setRenderTarget(was); renderer.setClearColor(clear, alpha);
      if (done >= total) { renderer.backend.generateMipmaps(sheet.texture); whole = true; }
    },
    colour({ card, row, dir, tint }) {
      const V = varying(views({ dir })), pick = wgslFn(`
        fn cellUv(card: vec2<f32>, col: f32, high: f32, row: f32) -> vec2<f32> {
          let c = clamp(vec2<f32>(card.x, -card.y) * 0.5 + 0.5, vec2<f32>(0.03), vec2<f32>(0.97));
          return (vec2<f32>(col % ${AROUND}.0 + high * ${AROUND}.0, row) + c) / vec2<f32>(${VIEWS}.0, ${rows.length}.0);
        }`);
      const mip = wgslFn(`fn cellMip(c: vec2<f32>, s: vec2<f32>) -> f32 { let q = c * 0.5 * ${CELL}.0; let d = max(dot(dpdx(q), dpdx(q)), dot(dpdy(q), dpdy(q))); return clamp(0.5 * log2(max(d, 1e-6)) + s.x * 0.0, 0.0, ${LEVELS - 1}.0); }`)({ c: card, s: size });
      const see = (i, j) => texture(sheet.texture, pick({ card, col: V.x.round().add(i), high: V.z.round().add(j), row: varying(row).round() })).level(mip);
      const all = mix(mix(see(0, 0), see(1, 0), V.y), mix(see(0, 1), see(1, 1), V.y), V.w);
      return wgslFn(`fn leafy(c: vec4<f32>, tint: f32) -> vec4<f32> {   // (its crown closed: what is half leaves is all leaves this far off)
        if (c.a < 0.2) { discard; }
        return vec4<f32>(c.rgb / c.a * (1.0 + 0.16 * tint), smoothstep(0.2, 0.5, c.a)); }`)({ c: all, tint: varying(tint) });
    },
  };
}
