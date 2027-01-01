// THE ROADSTEAD (2026-12-30): a ship too big for the port's quays -- a liner, a container ship, a submarine on the surface
// (assets/world/ships.json `giants`, a culture's `roads` by weight) -- lying at anchor in the offing, one a sea world.
// Where: the open water a whole hull's length clear of the land, in deep water as far as there is any,
// as near the port as that goes, and lying along the coast. She is a floor among the movers, her decks read while the game
// begins: a swimmer climbs her side (play/boarding.js).
import * as THREE from "three";
import { rng } from "../base/rng.js";
import { DRY } from "./dryhulls.js";
import { hullPlan } from "../items/hullplan.js";
import { footingOf } from "../items/decksurvey.js";

const OFFING = { step: 12, clear: 25, deep: 3, roll: .004, heave: .06, period: 11 };   // (metres: the search's grid; off the land; the water she needs at least -- what of her draught is deeper stands in the bed, unseen; her slow motion)

// a hull L by B at x, z heading yaw: whether deep open water is all round it, `clear` metres off its sides
function floats(SEA, x, z, yaw, L, B) {
  const c = Math.cos(yaw), s = Math.sin(yaw), hl = L / 2 + OFFING.clear, hb = B / 2 + OFFING.clear;
  for (let i = -4; i <= 4; i++) for (const k of [-1, 0, 1]) {
    const a = hl * i / 4, b = hb * k, px = x + a * c + b * s, pz = z - a * s + b * c;
    if (!SEA.isOpenWater(px, pz) || SEA.depth(px, pz) < OFFING.deep) return false;
  }
  return true;
}
// -> { x, z, yaw } the nearest such place to `near`, within R of the middle, or null
export function anchorage(SEA, { L, B, near, R }) {
  let best = null;
  for (let x = -R; x <= R; x += OFFING.step) for (let z = -R; z <= R; z += OFFING.step) {
    const d = Math.hypot(x - near[0], z - near[1]);
    if (Math.hypot(x, z) > R || (best && d >= best.d) || !SEA.isOpenWater(x, z)) continue;
    for (let k = 0; k < 8; k++) { const yaw = k * Math.PI / 8; if (floats(SEA, x, z, yaw, L, B)) { best = { x, z, yaw, d }; break; } }
  }
  return best;
}

// her hull dry inside, her decks a floor
function aboard(root, built, S, yaw, movers) {
  const from = [0, S.draught, 0], plan = hullPlan(built, from), plank = built.markers.find((m) => m.role === "gangplank");
  if (plan) DRY.add(root, plan);   // (a submarine is shut)
  if (!plank) return;
  const deck = plank.data.deck, k = { body: root, yaw, carry: { dx: 0, dz: 0, dyaw: 0 }, halfL: S.length * .46, halfW: S.beam / 2, top: deck - S.draught, side: Math.max(.3, plank.at[1] - deck) };
  footingOf(built, { at: [plank.at[0], deck, 0], over: plank.data.over, from }).then((footing) => { k.footing = footing; movers.push(k); });
}

// table: ships.json; culture: its key; build(item, opts) -> the ship's group -> { ship, update(t) } or null; movers: index.html's floors that move
export function createRoadstead({ scene, SEA, table, culture, build, near, R, seed, movers }) {
  const list = (table?.cultures?.[culture]?.roads ?? []).filter(([id]) => table.giants?.[id]);
  if (!SEA || SEA.kind !== "sea" || !list.length) return null;
  const r = rng(seed * 71 + 5);
  // (drawn by weight; the next one where there is no room for her: a submarine fits a bay a liner does not)
  const order = list.map(([id, w]) => [id, Math.pow(r(), 1 / w)]).sort((a, b) => b[1] - a[1]).map(([id]) => id);
  for (const id of order) {
    const S = table.giants[id], at = anchorage(SEA, { L: S.length, B: S.beam, near, R });
    if (!at) continue;
    const root = new THREE.Object3D(), hull = build(S.item, { seed: 1 });
    root.name = S.name; root.rotation.order = "YXZ"; root.rotation.y = at.yaw; root.position.set(at.x, SEA.level, at.z);
    hull.position.y = -S.draught; hull.userData.moves = true; root.add(hull); scene.add(root);
    aboard(root, hull.userData.built, S, at.yaw, movers);
    return { id, ...at, ship: root, update(t) {
      const w = t * 2 * Math.PI / OFFING.period;
      root.position.y = SEA.level + OFFING.heave * Math.sin(w); root.rotation.x = OFFING.roll * Math.sin(w * .8 + 1);
    } };
  }
  return null;
}
