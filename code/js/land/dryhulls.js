// DRY HULLS: the world's water is one sheet, flat through whatever floats on it. Inside a hull there is none: every pixel of
// the sheet asks whether it lies within one of the hulls afloat nearest the eye -- its plan at the water (items/hullplan.js),
// where the hull is, turned, rolling and pitching as it is this very frame.
//   DRY.add(object, plan)    a hull, its plan in the object's own frame; drawn where the object is, while it is visible
//   DRY.update(eye)          once a frame, when everything afloat stands where it is drawn
//   dryHulls({ wp, hulls: DRY.tex })   1 inside a hull, 0 on open water
import * as THREE from "three/webgpu";
import { texture, wgslFn } from "three/tsl";
import { STATIONS } from "../items/hullplan.js";

const MOST = 12, HEAD = 5, WIDE = HEAD + STATIONS;   // hulls at once; a hull's row of texels: 5 of its own, then its breadths, a station a texel
const data = new Float32Array(WIDE * MOST * 4), sheet = new THREE.DataTexture(data, WIDE, MOST, THREE.RGBAFormat, THREE.FloatType);
sheet.needsUpdate = true;
const hulls = [], inv = new THREE.Matrix4();
const shown = (o) => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
let drawn = 0;

export const DRY = {
  tex: texture(sheet),
  add(object, plan) { if (plan) hulls.push({ object, plan, d: 0 }); },
  update(eye) {
    const near = hulls.filter((h) => shown(h.object));
    for (const h of near) { h.object.updateWorldMatrix(true, false); const e = h.object.matrixWorld.elements; h.d = Math.hypot(e[12] - eye.x, e[14] - eye.z) - h.plan.R; }
    if (near.length > MOST) near.sort((a, b) => a.d - b.d).length = MOST;
    if (!near.length && !drawn) return;
    data.fill(0); drawn = near.length;
    near.forEach(({ object, plan: p }, i) => {
      const o = i * WIDE * 4, m = object.matrixWorld.elements, e = inv.copy(object.matrixWorld).invert().elements;
      data.set([m[12], m[14], p.R, p.inner, e[0], e[4], e[8], e[12], e[1], e[5], e[9], e[13], e[2], e[6], e[10], e[14], p.x0, p.x1, p.dy, 0], o);
      for (let k = 0; k < STATIONS; k++) for (let q = 0; q < 3; q++) data[o + (HEAD + k) * 4 + q] = p.breadths[k * 3 + q];
    });
    sheet.needsUpdate = true;
  },
};

export const dryHulls = wgslFn(`
  fn dryHulls(wp: vec3<f32>, hulls: texture_2d<f32>) -> f32 {
    for (var i: i32 = 0; i < ${MOST}; i = i + 1) {
      let c = textureLoad(hulls, vec2<i32>(0, i), 0);
      if (c.z <= 0.0) { break; }
      let d = wp.xz - c.xy;
      if (dot(d, d) > c.z * c.z) { continue; }
      let p = vec4<f32>(wp, 1.0);
      let x = dot(textureLoad(hulls, vec2<i32>(1, i), 0), p);
      let y = dot(textureLoad(hulls, vec2<i32>(2, i), 0), p);
      let z = abs(dot(textureLoad(hulls, vec2<i32>(3, i), 0), p));
      let b = textureLoad(hulls, vec2<i32>(4, i), 0);
      if (x < b.x || x > b.y || z < c.w) { continue; }
      let s = (x - b.x) / (b.y - b.x) * ${STATIONS - 1}.0;
      let k = min(i32(s), ${STATIONS - 2});
      let w = mix(textureLoad(hulls, vec2<i32>(${HEAD} + k, i), 0), textureLoad(hulls, vec2<i32>(${HEAD + 1} + k, i), 0), s - f32(k));
      let v = clamp(y / b.z, -1.0, 1.0);
      if (z < mix(w.y, select(w.x, w.z, v > 0.0), abs(v))) { return 1.0; }
    }
    return 0.0;
  }
`);
