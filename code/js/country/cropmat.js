// THE STANDING CROPS' LOOK (fields.js cropRows): grain with its ears, or low leafy plants, painted on the rows' upright ribbons and
// cut out between them. The grain leans with the one wind clock; far off, where a stalk is finer than a pixel, the row closes into a
// ragged strip of its colour, and past FAR it sinks into the ground, which is coloured the same. After the harvest it is stubble;
// under snow it is gone.
// The canopy (fields.js CANOPY) closes the rows from a few metres on.
//   cropMaterial() -> the material (attributes: uv, plant, color)
import * as THREE from "three";
import { wgslFn, uniform, uv, attribute, positionLocal, positionWorld, cameraPosition, renderGroup, varying, vec3, float, smoothstep } from "three/tsl";
import { FOLIAGE_T, HARVEST } from "../plants/foliage.js";
import { GROUND_SNOW } from "../plants/grass.js";
import { landShade } from "../sky/cloudshadow.js";

const FAR = [110, 165];   // m: it begins to sink; gone

const plants = wgslFn(`fn plants(uvc: vec2<f32>, plant: vec3<f32>, c: vec3<f32>, wp: vec3<f32>, cam: vec3<f32>, t: f32, cut: f32) -> vec4<f32> {
  let H = plant.x; let y = uvc.y * H;
  let fine = max(length(vec2<f32>(dpdx(uvc.x), dpdy(uvc.x))), 1e-5);          // m of the row under a pixel
  let gust = 0.5 + 0.5 * sin(t * 0.9 - (wp.x * 0.31 + wp.z * 0.95) * 0.42);
  let lean = uvc.y * uvc.y * H * (0.05 * sin(t * 1.3 + uvc.x * 0.35) + 0.08 * gust);
  var a = 0.0; var shade = 0.0;
  for (var k = 0; k < 2; k++) {                                              // (two sets of plants, one a little behind the other)
    let cw = select(select(0.075, 0.1, k == 1), select(0.34, 0.45, k == 1), plant.y > 0.5);
    let x = uvc.x - lean + f32(k) * 0.031; let id = floor(x / cw);
    let h1 = fract(sin(id * 127.1 + f32(k) * 31.7) * 43758.5); let h2 = fract(h1 * 57.31);
    let dx = abs((fract(x / cw) - 0.5) * cw + (h1 - 0.5) * cw * 0.5 * uvc.y);
    let top = H * (0.74 + 0.26 * h2);
    var half_w = 0.0045 + 0.0062 * smoothstep(0.0, 0.05, y - top * 0.76) * smoothstep(0.0, 0.07, top - y);      // a stalk and its ear
    if (plant.y > 0.5) { let q = y / top; half_w = cw * 0.46 * sqrt(max(0.0, 1.0 - q * q)) * (0.62 + 0.38 * sin(q * 21.0 + h1 * 9.0)); }   // leaves, tier on tier
    let on = select(0.0, 1.0, y < top && dx < max(half_w, fine * 0.35));
    if (on > a) { a = on; shade = 0.9 + 0.2 * h2 - 0.12 * f32(k); }
  }
  let far = smoothstep(0.02, 0.07, fine);                                    // the row as one strip, its top ragged
  let rag = H * (0.84 + 0.16 * sin(uvc.x * 1.9 + wp.x) * sin(uvc.x * 0.7));
  if (far > 0.5 && y < rag) { if (a < 0.5) { a = 1.0; shade = 0.86; } }
  let above = 0.85 * smoothstep(0.12, 0.45, normalize(cam - wp).y) * far;           // (from above: no lattice of rows, one field)
  if (cut > 0.5) { a = select(0.0, a, y < 0.12 && above < 0.4); }
  let ear = smoothstep(0.6, 0.8, uvc.y) * (1.0 - plant.y);
  let low = mix(0.42, 1.0, smoothstep(0.0, 0.75, uvc.y));                     // darker down between the stalks
  let straw = mix(c * vec3<f32>(0.86, 0.95, 0.72), c * (1.04 + 0.14 * gust), ear);
  // the canopy over the rows, from a few metres on: the gusts run over it, a little mottled
  let grain = fract(sin(dot(floor(wp.xz * 9.0), vec2<f32>(127.1, 311.7))) * 43758.5);
  let mottle = 0.5 + 0.25 * (sin(wp.x * 1.7 + sin(wp.z * 1.1)) + sin(wp.z * 2.3 + sin(wp.x * 0.9)));
  let closed = c * (0.76 + 0.1 * gust + 0.1 * mottle);
  if (plant.z < 0.5) { a = 0.0; }
  if (uvc.y > 1.5) { return vec4<f32>(closed, select(0.0, 1.0, cut < 0.5 && plant.z >= 0.5 && smoothstep(9.0, 20.0, distance(cam, wp)) > grain)); }
  return vec4<f32>(mix(straw * shade * low, closed, above), a);
}`);

export function cropMaterial() {
  const live = (v) => uniform(0).setGroup(renderGroup).onRenderUpdate(v), t = live(() => FOLIAGE_T.value), cut = live(() => HARVEST.value);
  const mat = new THREE.MeshBasicNodeMaterial({ side: THREE.DoubleSide, alphaTest: .5 }), plant = attribute("plant", "vec3");
  const away = smoothstep(FAR[0], FAR[1], positionLocal.xz.sub(cameraPosition.xz).length()), sunk = away.max(float(GROUND_SNOW).greaterThan(.4).select(1, 0));
  mat.positionNode = positionLocal.sub(vec3(0, sunk.mul(plant.x.add(.15)), 0));
  const out = plants({ uvc: uv(), plant: varying(plant), c: varying(attribute("color", "vec3")), wp: positionWorld, cam: cameraPosition, t, cut });
  mat.colorNode = out.xyz.mul(landShade());
  mat.opacityNode = out.w;
  return mat;
}
