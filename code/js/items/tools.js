// WHAT PEOPLE HOLD: the tools and arms in their hands -- items (items.js, assets/items/**) built once per kind and
// drawn as plain LOW-POLY meshes, not SDF parts (a long thin shaft in the one-quad composite engine stretches that
// person's quad across the screen and smears into streaks). A kind is one shape per material (a sword's steel, its
// grip's leather, its guard's brass), and every shape of one material is in ONE batched pool (batchpool.js: with the
// tile array nearly every item shares a material, so all the tools in view are a draw or two), each copy placed every
// frame at a person's hand, read back from the posed skeleton (composite herd.ends) -- so the working swing
// (people.js GESTURES) carries it.
//
// Every item says where the hand closes on it (its `hold`: the grip, the handle's line, which way its face looks,
// how it is carried -- items.js holdMatrix), so a kind is moved into the HAND'S FRAME once, at build, and placing
// it is one matrix: origin at the hand, +y up, +x where the forearm points across the ground (forward), +z to the
// right -- tilted forward by the share of the forearm's lift the item's hold `follow`s (see place).
import * as THREE from "three";
import { batchPool } from "../engine/batchpool.js";
import { stoneMaterial, PAINTED } from "../engine/shell.js";   // a statue's item: carved (or painted)
import { ASSETS } from "../base/catalogue.js";
import { buildItem, holdMatrix, transformGroups } from "./items.js";
import { itemGeometry, itemMaterial } from "../arch/architecture.js";
import { litMaterial } from "../engine/light.js";   // (painted items: the colour in the vertices, the sun on them)
import { PALETTES } from "../patterns/patterns.js";   // (a palette named, not written out: "gold", "silver")

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const BODY_REST = .6;   // seconds an item resting against the body takes to settle where the hand holds it (a lute under a strumming hand)
// (the old pieces helpers -- rod, plate, piecesGeometry -- went with the arrow they built: it is an item now)

// A BUILT ITEM AS ONE PAINTED GEOMETRY: its colours in the vertices (each group's first paint), its normals (`flat`:
// the roles shaded by each triangle's own normal -- a face's lips), for one draw call lit by light.js litMaterial
// (the arrows) or heads.js faceMaterial (the faces)
// `strands`: roles drawn as HAIR -- their vertices keep their uv (v runs along the hair: the strand, the cap's and a
// sheet's height) and a `hairMask` of 1, for a material that shades along it (heads.js faceMaterial: Kajiya-Kay)
// (recolor: { "#hex": "#hex" } -- a group painted in one colour is painted in another: a head cached in placeholder
//  colours wearing its person's skin and hair, heads.js)
// (a material's colour: its palette's first -- written out, or a named one: "gold", "bronze"; a tan where there is none)
const firstHex = (pal) => {
  const named = typeof pal === "string" && !pal.startsWith("#") ? PALETTES[pal] : null;
  return Array.isArray(pal) ? pal[0] : named ? named[0] : typeof pal === "string" && pal.startsWith("#") ? pal : "#c8a080";
};
export function paintedGeometry(built, { flat = [], strands = null, wet = null, recolor = null } = {}) {
  // (typed arrays of the known size, written in place: plain arrays pushed into, then copied, were ~80 MB of a load's
  //  garbage -- the far faces)
  let n = 0; for (const g of built.groups) n += g.idx.length;
  const pos = new Float32Array(n * 3), col = new Float32Array(n * 3), nor = new Float32Array(n * 3), c = new THREE.Color();   // (wet: { role: how wet } -- the eyes, the lips: a sharp highlight, heads.js)
  const uvs = strands ? new Float32Array(n * 2) : null, mask = strands ? new Float32Array(n) : null, wets = wet ? new Float32Array(n) : null;
  let o = 0;
  for (const g of built.groups) {
    const hex0 = firstHex(g.material.palette);
    c.set(recolor?.[hex0] ?? hex0);
    const P = g.pos, N = g.nor, I = g.idx, isFlat = flat.some((r) => g.roles?.has(r)), U = g.uv, hairy = !!strands && strands.some((r) => g.roles?.has(r));
    let wv = 0; if (wet) for (const r of g.roles ?? []) wv = Math.max(wv, wet[r] ?? 0);
    for (let i = 0; i < I.length; i++, o++) {
      const a = I[i] * 3, o3 = o * 3;
      pos[o3] = P[a]; pos[o3 + 1] = P[a + 1]; pos[o3 + 2] = P[a + 2];
      let nx = N[a], ny = N[a + 1], nz = N[a + 2];
      if (isFlat) {
        const t = i - i % 3, A = I[t] * 3, B = I[t + 1] * 3, Cc = I[t + 2] * 3;
        const ux = P[B] - P[A], uy = P[B + 1] - P[A + 1], uz = P[B + 2] - P[A + 2], vx = P[Cc] - P[A], vy = P[Cc + 1] - P[A + 1], vz = P[Cc + 2] - P[A + 2];
        let fx = uy * vz - uz * vy, fy = uz * vx - ux * vz, fz = ux * vy - uy * vx; const l = Math.sqrt(fx * fx + fy * fy + fz * fz) || 1;
        fx /= l; fy /= l; fz /= l; if (fx * nx + fy * ny + fz * nz < 0) { fx = -fx; fy = -fy; fz = -fz; }   // (the way the vertices say)
        nx = fx; ny = fy; nz = fz;
      }
      nor[o3] = nx; nor[o3 + 1] = ny; nor[o3 + 2] = nz;
      col[o3] = c.r; col[o3 + 1] = c.g; col[o3 + 2] = c.b;
      if (strands) { uvs[o * 2] = hairy && U ? U[I[i] * 2] : 0; uvs[o * 2 + 1] = hairy && U ? U[I[i] * 2 + 1] : 0; mask[o] = hairy ? 1 : 0; }
      if (wet) wets[o] = wv;
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
  geo.setAttribute("normal", new THREE.BufferAttribute(nor, 3));
  if (strands) { geo.setAttribute("uv", new THREE.BufferAttribute(uvs, 2)); geo.setAttribute("hairMask", new THREE.BufferAttribute(mask, 1)); }
  if (wet) geo.setAttribute("wetMask", new THREE.BufferAttribute(wets, 1));
  for (const g of built.groups) if (g.src) (geo.userData.items ??= {})[g.src] = (geo.userData.items[g.src] ?? 0) + g.idx.length / 3;   // (architecture.js itemBudget)
  return geo;
}

// which of a person's parts carry the tool: the hand and the forearm that gives its direction -- the rig's "R" by default,
// which is the figure's LEFT (its sides are mirrored: "L" sits at +z, the right hand; index.html's guards hold their
// weapon there)
// AN ITEM IN MANY COPIES, ONE DRAW: its colours painted into the vertices (paintedGeometry: each material's first
// colour -- right for things of plain colours, a flower, not for a patterned one), lit by the sun (light.js), one
// InstancedMesh. -> { root, built, set(i, matrix), commit() } as architecture.js itemInstanced
// (or just its painted geometry, for a batched pool: batchpool.js -- the meadow's flowers)
export const paintedItemGeometry = (path, { seed = 1, params = {}, bank = ASSETS, lib = bank.get("items/materials")?.materials ?? {} } = {}) => paintedGeometry(buildItem(path, bank, lib, { seed, params }));
export function paintedInstanced(path, count, { seed = 1, params = {}, bank = ASSETS, lib = bank.get("items/materials")?.materials ?? {} } = {}) {
  const built = buildItem(path, bank, lib, { seed, params });
  const im = new THREE.InstancedMesh(paintedGeometry(built), litMaterial(), count);
  im.frustumCulled = false; im.name = built.name ?? path;
  return { root: im, built, set(i, m) { im.setMatrixAt(i, m); }, commit() { im.instanceMatrix.needsUpdate = true; } };
}
export const handIndex = (def, side = "R") => [def.parts.findIndex((p) => p.id === "hand" + side), def.parts.findIndex((p) => p.id === "fore" + side)];

// WHICH ITEM a person holds: a name the village has always used ("scythe", "sword"), an item's path
// ("items/weapons/falchion"), either with "#seed" for one of its kind ("items/shields/heater#3": its drawn sizes,
// shapes and heraldry -- items.js pickKit gives them so)
export const TOOL_ITEMS = {
  scythe: "items/tools/scythe", spade: "items/tools/spade", hoe: "items/tools/hoe", hammer: "items/tools/hammer",
  rod: "items/tools/fishing-rod", cleaver: "items/tools/cleaver", saw: "items/tools/saw", lute: "items/tools/lute",
  sword: "items/weapons/arming-sword", spear: "items/weapons/spear", bow: "items/weapons/longbow", shield: "items/shields/round",
  lantern: "items/tools/lantern", fiddle: "items/tools/fiddle", recorder: "items/tools/recorder", flute: "items/tools/flute",
  harp: "items/tools/harp", lyre: "items/tools/lyre", guitar: "items/tools/guitar", oar: "items/tools/oar",
  oud: "items/tools/oud", pipa: "items/tools/pipa", shamisen: "items/tools/shamisen", sitar: "items/tools/sitar",   // (the world's: periods.json `music`)
  koto: "items/tools/koto", erhu: "items/tools/erhu", ney: "items/tools/ney", aulos: "items/tools/aulos",
  balalaika: "items/tools/balalaika", banjo: "items/tools/banjo", accordion: "items/tools/accordion", clarinet: "items/tools/clarinet", saxophone: "items/tools/saxophone",
};
export function toolItem(tool) {
  const [name, s] = String(tool).split("#");
  return { path: TOOL_ITEMS[name] ?? name, seed: s ? +s || 1 : 1 };
}

// opts: { cap (copies of a kind), bank (path -> definition: the game's catalogue; the viewer its own), lib (the
// materials library: the bank's items/materials) }
export function createTools(scene, { cap = 64, bank = ASSETS, lib = bank.get("items/materials")?.materials ?? {} } = {}) {
  const kinds = new Map();   // tool -> { shapes, follow, n } | null (no such item)
  const pools = new Map();   // material -> its batched pool
  const poolOf = (mat) => { let p = pools.get(mat); if (!p) pools.set(mat, p = batchPool(scene, mat, { name: "tools" })); return p; };
  const kindOf = (tool) => {
    if (kinds.has(tool)) return kinds.get(tool);
    // (`@stone<m>` after it: the item CARVED -- a statue's sword, shield, book -- in that stone, shell.js stoneMaterial)
    const [tk, sm] = String(tool).split("@stone"), stone = sm ? +sm : 0;
    const { path, seed } = toolItem(tk);
    let k = null;
    if (bank.has(path)) {
      const built = buildItem(path, bank, lib, { seed });
      const groups = transformGroups(built.groups, holdMatrix(built.hold));
      const shapes = groups.map((g) => {
        const geo = itemGeometry(g), pool = poolOf(stone ? stoneMaterial(stone) : itemMaterial(g.material, false, geo));
        if (PAINTED.has(stone)) {   // (painted -- shell.js PAINTED: each material in its own colour, over the stone)
          const c = new THREE.Color(firstHex(g.material.palette)), n = geo.attributes.position.count;
          geo.setAttribute("color", new THREE.Float32BufferAttribute(Array.from({ length: n * 3 }, (_, i) => [c.r, c.g, c.b][i % 3]), 3));
        }
        return { pool, shape: pool.add(geo) };
      });
      // how much of the forearm's lift it takes: a hoe's .7 by default; a spear and a shield stay upright in a
      // raised hand (0), a guard's sword leans a little (.35). An item that RESTS ON THE GROUND (a spear, a halberd,
      // an ordered musket: `rest: "ground"`, and upright) stands on its butt wherever the hand is, the hand sliding
      // along it: how far its ends reach below and above the hand, kept to stand it on the feet
      let lo = 0, hi = 0;
      for (const g of groups) for (let i = 1; i < g.pos.length; i += 3) { lo = Math.min(lo, g.pos[i]); hi = Math.max(hi, g.pos[i]); }
      // ...and one that RESTS AGAINST THE BODY (a lute: `rest: "body"`) lies where the hand holds it on the whole, in the
      // figure's own frame, while the hand plays over it -- not bobbing with every stroke (holders' `rest`, in place)
      // (a holder may stand any item on the ground so -- `ground`: a statue's shield resting by its side -- by these extents)
      k = { shapes, follow: built.hold?.follow ?? .7, ground: built.hold?.rest === "ground" ? [lo, hi] : null, extent: [lo, hi], body: built.hold?.rest === "body", n: 0 };
    } else console.warn(`tools: no item "${path}" (for "${tool}")`);
    kinds.set(tool, k);
    return k;
  };
  const SC = V(1, 1, 1), M = new THREE.Matrix4(), H = V(0, 0, 0);
  let lastPlace = 0;
  let gripped = new Set(), was = new Set();   // (the figures whose hands hold something this frame, and last frame's)
  return {
    // made now rather than on the first frame it is held (its tiles drawn, its triangles built)
    prepare(tools) { for (const t of tools) if (t) kindOf(t); },
    // groups: [[herd, holders], ...] -- every composite herd with tools in hand this frame, after its update();
    // holders: [{ an, tool, hand: handIndex(def[, "L"]), scale?, follow?, turn?, ground? }] (turn: [x, y, z] degrees more in the
    // hand's frame, after the follow -- a statue's grip, statues.js; follow: this holder's share of the forearm's
    // lift, over the item's. A share tips the item's top BACK -- which swings a hanging tool's blade forward, a spade's;
    // a negative one tips it forward, for a thing worked by what reaches up out of the hand: a rod over the water, an
    // axe coming down on the block; ground: it stands on the ground under the hand, as an item that rests there does --
    // its turn about the upright alone, or its extents are not its height)
    place(groups) {
      const now = performance.now(), dt = Math.min(.1, (now - (lastPlace || now)) / 1000); lastPlace = now;
      for (const k of kinds.values()) if (k) k.n = 0;
      for (const p of pools.values()) p.begin();
      [was, gripped] = [gripped, was]; gripped.clear();
      for (const [herd, holders] of groups) for (const holder of holders) {
        const { an, tool, hand: [hi], scale = 1, follow, turn, ground } = holder;   // (scale: a colossus's sword is as big as it is)
        const k = tool && kindOf(tool);
        if (!k || k.n >= cap || an.hidden) continue;
        // IN THE HAND, as the hand is: the skeleton turns the hand by the item's share of the forearm's turn (an.grip:
        // skeleton.js "A HAND THAT HOLDS SOMETHING") and keeps its frame; the item is laid in that frame rigidly, its
        // grip in the fist -- the middle of the hand, not the wrist. (Read from the pose before this one on the first
        // frame it is held: the share is handed over here.)
        (an.grip ??= {})[hi] = follow ?? k.follow;
        gripped.add(an);
        const G = an.gripM?.[hi];
        if (!G) continue;
        const [h, f] = herd.ends(an, hi);
        H.set((h[0] + f[0]) / 2, (h[1] + f[1]) / 2, (h[2] + f[2]) / 2);
        M.extractRotation(G);
        // (`turn`: the item turned further in the hand's frame -- a statue's sword point down, a shield's face out to the side)
        if (turn) M.multiply(holder._turn ??= new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...turn.map((d) => d * Math.PI / 180))));
        if (scale !== 1) M.scale(SC.set(scale, scale, scale));
        if (k.body) {   // (the hand's place in the figure's frame -- forward, up, across -- eased toward it over BODY_REST seconds)
          const c = Math.cos(an.rotY), sn = Math.sin(an.rotY), dx = H.x - an.position.x, dz = H.z - an.position.z;
          const lx = c * dx - sn * dz, ly = H.y - an.position.y, lz = sn * dx + c * dz;
          const r = (an._restAt ??= {})[hi] ??= [lx, ly, lz], e = 1 - Math.exp(-dt / BODY_REST);
          r[0] += (lx - r[0]) * e; r[1] += (ly - r[1]) * e; r[2] += (lz - r[2]) * e;
          H.set(an.position.x + c * r[0] + sn * r[2], an.position.y + r[1], an.position.z - sn * r[0] + c * r[2]);
        }
        M.setPosition(H);
        const gr = k.ground ?? (ground ? k.extent : null);
        // (the butt on the floor it stands on -- its rig's `sole` over its origin, joints.js ground; the hand stays on it)
        if (gr) M.elements[13] = Math.max(H.y - gr[1] * scale, Math.min(H.y - gr[0] * scale, an.position.y + (an.rig?.sole ?? 0) - gr[0] * scale));
        for (const { pool, shape } of k.shapes) pool.put(shape, M);
        k.n++;
      }
      for (const p of pools.values()) p.end();
      for (const an of was) if (!gripped.has(an)) an.grip = an.gripM = null;   // (put down: the wrist straight again)
    },
    dispose() {
      for (const p of pools.values()) p.dispose();
      pools.clear(); kinds.clear();
    },
  };
}
