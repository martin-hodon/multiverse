// THE MARKINGS OF SEALED ROADS (2026-12-31), from the plan (paths.js planRoads): a ZEBRA where a footway comes to a road two
// lanes wide or more, and the broken GIVE-WAY LINE across a road's own lane where it runs out onto another or onto a
// roundabout -- with the places for their signs. Painted stripes, one mesh, each corner at the road's own height.
//
//   planMarks(plan) -> { stripes: [{ x, z, h, l, w }], signs: [{ kind: "crossing" | "give-way", x, z, yaw }] }   (h: along l; forward = (cos h, -sin h))
//   drawMarks(scene, plan, marks) -> the mesh
import * as THREE from "three";
import { vec3, positionWorld, float } from "three/tsl";
import { landShade } from "../sky/cloudshadow.js";
import { GROUND_SNOW } from "../plants/grass.js";

const ZEBRA = { stripe: .5, long: 3, apart: 24, least: 4.8, ring: 16 }, YIELD = { dash: .6, gap: .3, deep: .35, back: .35 }, SIGN = .55;   // (metres; apart: from one zebra to the next; least: the road it crosses; ring: off a roundabout's middle)

const heading = (a, b) => Math.atan2(a[1] - b[1], b[0] - a[0]);
const walkway = (rt) => (rt.w >= 11 ? 1.6 : 0);   // (paths.js ROADS.walk)

export function planMarks(plan) {
  const stripes = [], signs = [], zebras = [], rings = plan.pathRoutes.filter((r) => r.loop && r.samples).map((r) => r.samples.reduce((m, q, _, a) => [m[0] + q[0] / a.length, m[1] + q[1] / a.length], [0, 0]));
  const roads = new Map(plan.pathRoutes.filter((r) => r.samples).map((r) => [r.samples, r]));
  const put = (at, h, a, b, l, w) => stripes.push({ x: at[0] + Math.cos(h) * a + Math.sin(h) * b, z: at[1] - Math.sin(h) * a + Math.cos(h) * b, h, l, w });   // (a forward, b to the right)
  const sign = (kind, at, h, a, b, face) => signs.push({ kind, x: at[0] + Math.cos(h) * a + Math.sin(h) * b, z: at[1] - Math.sin(h) * a + Math.cos(h) * b, yaw: face });
  // ---- zebras: at the middle of the wider road, where the footway meets it
  for (const rt of plan.pathRoutes) if (rt.w < 3 && rt.samples) {
    let best = null;
    for (const q of rt.samples) { const L = plan.joint(q[0], q[1], rt, 0); if (L && L.L.w >= ZEBRA.least && (!best || L.d < best.d)) best = L; }
    const road = best && roads.get(best.L.smp); if (!road || road.loop || best.d > -best.L.w * .3) continue;
    const a = best.L.smp[best.i], b = best.L.smp[best.i + 1], at = [a[0] + (b[0] - a[0]) * best.t, a[1] + (b[1] - a[1]) * best.t], h = heading(a, b), half = road.w / 2 - walkway(road) - .2;
    if (zebras.some((q) => Math.hypot(q[0] - at[0], q[1] - at[1]) < ZEBRA.apart) || rings.some((q) => Math.hypot(q[0] - at[0], q[1] - at[1]) < ZEBRA.ring)) continue;
    zebras.push(at);
    for (let v = -half + ZEBRA.stripe; v <= half - ZEBRA.stripe / 2; v += 2 * ZEBRA.stripe) put(at, h, 0, v, ZEBRA.long, ZEBRA.stripe);
    if (road.w >= 6) for (const s of [1, -1]) sign("crossing", at, h, -s * (ZEBRA.long / 2 + .6), s * (road.w / 2 - walkway(road) + SIGN), h + (s > 0 ? Math.PI : 0));   // (on each way's right, before the stripes, its face to who comes)
  }
  // ---- give way: where a road's end lies on another, across the lane that comes out there
  for (const rt of plan.pathRoutes) if (rt.w >= 3 && !rt.loop && rt.samples) for (const S of [rt.samples, rt.samples.slice().reverse()]) {
    const on = (q) => { const L = plan.joint(q[0], q[1], rt, .1); return L && (L.L.w > rt.w || roads.get(L.L.smp)?.loop) ? L : null; };
    if (!on(S[0])) continue;
    const k = S.findIndex((q) => !on(q)); if (k < 1 || k + 1 >= S.length) continue;
    const at = S[k], h = heading(S[k + 1], S[k]), lane = rt.w / 2 - walkway(rt);   // (h: toward the other road)
    for (let v = .25; v + YIELD.dash <= lane; v += YIELD.dash + YIELD.gap) put(at, h, -YIELD.back, v + YIELD.dash / 2, YIELD.deep, YIELD.dash);
    if (rt.w >= 5) sign("give-way", at, h, -1.2, rt.w / 2 + SIGN, h + Math.PI);
  }
  return { stripes, signs };
}

export function drawMarks(scene, plan, { stripes }) {
  if (!stripes.length) return null;
  const pos = [], idx = [];
  for (const s of stripes) {
    const c = Math.cos(s.h), n = Math.sin(s.h), base = pos.length / 3, y0 = plan.onRoad(s.x, s.z)?.y; if (y0 === undefined) continue;
    for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const x = s.x + c * a * s.l / 2 + n * b * s.w / 2, z = s.z - n * a * s.l / 2 + c * b * s.w / 2; pos.push(x, (plan.onRoad(x, z)?.y ?? y0) + .012, z); }
    idx.push(base, base + 2, base + 1, base, base + 3, base + 2);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  const mat = new THREE.MeshBasicNodeMaterial({ polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6 });
  const worn = positionWorld.x.mul(7.3).sin().mul(positionWorld.z.mul(5.9).sin()).mul(.05).add(.84);
  mat.colorNode = vec3(worn, worn, worn.mul(.96)).mul(landShade()).mul(float(1).sub(GROUND_SNOW.mul(.1)));
  const mesh = new THREE.Mesh(g, mat); mesh.name = "road markings"; mesh.userData.noMerge = true;
  scene.add(mesh);
  return mesh;
}
