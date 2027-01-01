// THE COUNTRY'S TREES (docs/country.md): each tile (tiles.js) says where they stand and which of the period's kinds each is.
// Round the traveller they are the world's own trees (plants/render.js: its guests); past REACH each is its own portrait
// (plants/portraits.js), a card turned to the eye: the same tree, at the same place and size. The two share the pixels of the
// last metres between them. Farther on there are ever fewer, each a little bigger, shrinking away one by one, never a tile at once;
// past the third size of tile the wood is only the colour of the ground.
//   const woods = createWoods({ country, plants, portraits, kinds, trunks })      portraits(kinds): of these kinds (portraits.js); trunks: what a walker bumps into (treeCols)
//   woods.update(eye)     woods.haste = n: n times the work a frame     woods.settled()
import * as THREE from "three";
import { wgslFn, attribute, varying, positionGeometry, cameraPosition, screenCoordinate, uniform } from "three/tsl";
import { DITHER, PLANT_LOD } from "../plants/render.js";
import { cardCorner } from "../plants/portraits.js";
import { cloudShade, CLOUD } from "../sky/cloudshadow.js";
import { SHARES } from "./tiles.js";

const REACH = 170, MOVE = 12, TRUNKS = 30;   // m: real trees up to there (woods.reach); the eye's way before that is asked again; how near a trunk is in the way
const KINDS = 10, CAP = 1024, VIEWS = 6;     // (kinds of tree in the country at most; the trees of a tile at most; portraits drawn in a frame)

// a tree's card, by its distance d in the finest tiles' sides: its share of the trees there, its growth, and how much of it is there
const standing = wgslFn(`
  fn standing(d: f32, side: f32, rank: f32) -> f32 {
    let q = d / side;
    var share = mix(1.0, ${SHARES[2]}, smoothstep(1.2, 1.9, q));
    share = mix(share, ${SHARES[4]}, smoothstep(2.5, 3.8, q)) * (1.0 - smoothstep(6.0, 7.7, q));
    return smoothstep(0.0, 0.06, share - rank) * (1.0 + 0.35 * smoothstep(1.5, 6.0, q));
  }`);

function cardMaterial(portraits, side, reach) {
  const at = attribute("iAt", "vec4"), look = attribute("iLook", "vec3"), m = new THREE.MeshBasicNodeMaterial({ alphaToCoverage: true });
  const dir = cameraPosition.sub(at.xyz), d = dir.length(), size = standing({ d, side: uniform(side), rank: look.z });
  // (it stands on its foot: the middle rises as it grows)
  m.positionNode = cardCorner({ p: positionGeometry.xy, dir }).mul(at.w.mul(size)).add(at.xyz).add(wgslFn(`fn lifted(h: f32) -> vec3<f32> { return vec3<f32>(0.0, h, 0.0); }`)({ h: attribute("iFoot", "float").mul(size.sub(1)) }));
  const c = portraits.colour({ card: varying(positionGeometry.xy), row: look.x, dir, tint: look.y });
  const seen = wgslFn(`fn handedOver(c: vec4<f32>, near: f32, frag: vec2<f32>) -> vec4<f32> { if (near >= 1.0) { discard; } let fade = select(1.0, -near, near > 0.0); ${DITHER} return c; }`)
    ({ c, near: varying(reach.sub(d).div(reach.mul(PLANT_LOD.fade)).clamp(0, 1)), frag: screenCoordinate });
  m.colorNode = seen.rgb.mul(varying(cloudShade({ p: at.xz, t: CLOUD.t, amount: CLOUD.amount, cover: CLOUD.cover })));
  m.opacityNode = seen.a;
  return m;
}

export function createWoods({ country, plants, portraits, kinds, trunks }) {
  const reach = uniform(REACH), far = new Map(), mine = new Set(), pool = [];   // far: tile -> its cards; mine: the trunks put into `trunks`
  let at = null, shownNow = null, built = [], P = null, mat = null;
  country.onTiles((shown) => { shownNow = shown; at = null; });
  const kindOf = (u) => built[Math.min(built.length - 1, Math.floor(u * built.length))], seedOf = (u) => Math.floor(u * 1e6);
  const distance = (T, eye) => Math.hypot(Math.max(T.x - eye.x, 0, eye.x - T.x - T.S), Math.max(T.z - eye.z, 0, eye.z - T.z - T.S));
  function start() {   // (once the world's own trees are grown: the kinds there are)
    const have = new Set(plants.kindsBuilt()), all = kinds.filter((k) => have.has(k)); if (!all.length) return false;
    built = all.filter((_, i) => all.length <= KINDS || Math.floor(i * KINDS / all.length) !== Math.floor((i - 1) * KINDS / all.length));
    P = portraits(built); mat = cardMaterial(P, country.S0 * country.SPLIT, reach); return true;
  }
  const quad = new THREE.PlaneGeometry(2, 2);
  function cardMesh() {
    const G = new THREE.InstancedBufferGeometry(); G.setIndex(quad.index); G.setAttribute("position", quad.attributes.position);
    for (const [k, n] of [["iAt", 4], ["iLook", 3], ["iFoot", 1]]) G.setAttribute(k, new THREE.InstancedBufferAttribute(new Float32Array(CAP * n), n));
    const m = new THREE.Mesh(G, mat); m.matrixAutoUpdate = false; m.userData.noMerge = m.userData.cut = true; m.name = "far trees"; return m;
  }
  // a tile's trees as cards, out of a pool (a tile let go gives its back)
  function cardsOf(T) {
    const m = pool.pop() ?? cardMesh(), G = m.geometry, A = G.attributes, t = T.trees, n = Math.min(CAP, t.length / 6);
    for (let k = 0; k < n; k++) {
      const i = k * 6, { row, tint, H, r } = P.look(kindOf(t[i + 3]), seedOf(t[i + 3])), s = t[i + 4];
      A.iAt.array.set([t[i], t[i + 1] + H / 2 * s, t[i + 2], r * s], k * 4); A.iLook.array.set([row, tint, t[i + 5]], k * 3); A.iFoot.array[k] = H / 2 * s;
    }
    for (const a of [A.iAt, A.iLook, A.iFoot]) a.needsUpdate = true;
    G.instanceCount = n; G.boundingSphere = new THREE.Sphere(new THREE.Vector3(T.x + T.S / 2, t[1], T.z + T.S / 2), T.S * .75 + 60);
    return m;
  }
  const woods = {
    far, reach, haste: 1, get portraits() { return P; },
    settled: () => !!P?.ready() && at !== null,
    update(eye) {
      if (!built.length && !start()) return;
      P.tend(VIEWS * woods.haste);
      if (!shownNow || (at && Math.hypot(eye.x - at.x, eye.z - at.z) < MOVE)) return;
      at = { x: eye.x, z: eye.z };
      let made = 0, later = false; const real = [];
      for (const T of shownNow) {
        if (!T.trees?.length || !T.group) continue;
        if (!far.has(T)) { if (made++ < 2 * woods.haste) { const m = cardsOf(T); far.set(T, m); T.group.add(m); } else later = true; }   // (two tiles a frame)
        if (distance(T, eye) < reach.value + MOVE) for (let i = 0; i < T.trees.length; i += 6) if (Math.hypot(T.trees[i] - eye.x, T.trees[i + 2] - eye.z) < reach.value + MOVE) real.push(T.trees.subarray(i, i + 6));
      }
      for (const [T, m] of far) if (!T.group?.parent) { m.removeFromParent(); pool.push(m); far.delete(T); }
      // (turned as their portraits are: not at all)
      plants.guests(real.map(([x, y, z, u, scale]) => ({ kind: kindOf(u), x, y, z, yaw: 0, scale, seed: seedOf(u) })), reach.value);
      if (mine.size) { for (let i = trunks.length - 1; i >= 0; i--) if (mine.has(trunks[i])) trunks.splice(i, 1); mine.clear(); }
      for (const [x, , z, , scale] of real) if (Math.hypot(x - eye.x, z - eye.z) < TRUNKS) { const c = { x, z, r: .22 * scale }; mine.add(c); trunks.push(c); }
      if (later) at = null;
    },
  };
  return woods;
}
