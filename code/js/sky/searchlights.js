// SEARCHLIGHTS (2026-12-31): beams standing in the night sky -- the nine that fan over the Palau Nacional, a harbour's, a
// premiere's. Each a ribbon turned to the eye along its beam, widening and fading out as it climbs; one draw for all of a
// site's, nothing touched per frame but the night's share of light.
//   const S = createSearchlights(scene, [{ x, y, z, yaw, tilt, long, tint }])   // tilt: off the upright, toward yaw (radians)
//   S.update({ dark })                                                            // 0 by day (not drawn) .. 1 at night
import * as THREE from "three";
import { attribute, uniform, varying, positionGeometry, cameraPosition, wgslFn } from "three/tsl";

const FOOT = .9, SPREAD = .035, TINT = [.62, .74, 1];   // (half its width at the lamp, m; what it gains a metre; a carbon arc's blue-white)
const beamAt = wgslFn(`
  fn beamAt(g: vec3<f32>, at: vec4<f32>, dir: vec4<f32>, eye: vec3<f32>) -> vec3<f32> {
    let p = at.xyz + dir.xyz * at.w * g.y;
    return p + normalize(cross(dir.xyz, eye - p)) * g.x * (${FOOT} + ${SPREAD} * at.w * g.y);
  }`);
const beamLook = wgslFn(`
  fn beamLook(q: vec2<f32>, tint: vec3<f32>, dark: f32) -> vec4<f32> {
    let core = 1.0 - q.x * q.x; let up = 1.0 - q.y;
    return vec4<f32>(tint, core * core * up * up * dark * 0.42);
  }`);

export function createSearchlights(scene, beams) {
  if (!beams.length) return { update() {} };
  const dark = uniform(0), ALONG = 12, pos = [], idx = [];
  for (let j = 0; j <= ALONG; j++) pos.push(-1, j / ALONG, 0, 1, j / ALONG, 0);
  for (let j = 0; j < ALONG; j++) { const a = j * 2; idx.push(a, a + 1, a + 3, a, a + 3, a + 2); }
  const g = new THREE.InstancedBufferGeometry(), each = (f) => new THREE.InstancedBufferAttribute(new Float32Array(beams.flatMap(f)), 4);
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.instanceCount = beams.length;
  g.setAttribute("at", each((b) => [b.x, b.y, b.z, b.long ?? 300]));
  g.setAttribute("dir", each(({ yaw = 0, tilt = 0 }) => [Math.sin(tilt) * Math.sin(yaw), Math.cos(tilt), Math.sin(tilt) * Math.cos(yaw), 0]));
  g.setAttribute("tint", each((b) => [...(b.tint ?? TINT), 1]));
  const mat = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, fog: false });
  mat.positionNode = beamAt({ g: positionGeometry, at: attribute("at", "vec4"), dir: attribute("dir", "vec4"), eye: cameraPosition });
  const look = beamLook({ q: varying(positionGeometry.xy), tint: varying(attribute("tint", "vec4").xyz), dark });
  mat.colorNode = look.xyz; mat.opacityNode = look.w;
  const mesh = new THREE.Mesh(g, mat); mesh.name = "searchlights"; mesh.renderOrder = 5; mesh.frustumCulled = false; mesh.visible = false;
  scene.add(mesh);
  return { mesh, update({ dark: d }) { dark.value = d; mesh.visible = d > .02; } };
}
