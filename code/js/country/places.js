// WHAT STANDS IN THE COUNTRY (docs/country.md): its towns -- a few house models, the home town's own, each drawn many times
// -- and its monuments. Every building has two shapes, both made in a worker (build_worker.js): the FAR SHAPE, a few
// thousand coloured triangles, seen from kilometres off; and the building itself, near, with its floors and walls to walk
// by. Nothing is made before it can be seen, one thing at a time, nearest first.
//   const places = createPlaces({ scene, land, houses, builders, monument, bridge, heightFields, colliderSites, light, mark, ready })
//     houses: [{ def (an asset's name), params, finish, size: "house" | "church" | "well" | "market" | "plot" }]
//     builders: who makes them (builders.js)
//     monument(key): { def, params, finish } of a landmark by its key; bridge(b): the same of one of land.js bridgesIn
//     light(windows, seed): a town's windows, lit at night (sky/nightglow.js) -> put them out
//     ready(mesh): a promise -- its shader compiled
//   places.haste = n   n times the work a frame (behind the loading screen); places.share(eye, r): how much of what stands within r m is drawn, 0..1
//   places.update(eye); places.settled(); places.near() -> the place the eye is in or by
import * as THREE from "three";
import { attribute, mix, normalWorld, smoothstep, vec3 } from "three/tsl";
import { lit } from "../engine/light.js";
import { GROUND_SNOW } from "../plants/grass.js";
import { drawPieces, tilesFor, doorPanel, windowPane, paintGeometry, woodMaterial } from "../arch/architecture.js";
import { leadedGlass } from "../arch/archmat.js";
import { floorField, wallField } from "../arch/fields.js";
import { mergeStatic } from "../engine/merge.js";
import { planTown } from "./towns.js";

const SEE = 4200;                                    // m: how far off the places are looked for
const HOUSE = { near: 95, far: 3200, most: 420, cap: 40, step: 6 };   // (near: whole up to there; far: seen up to there; most: a far house's triangles; cap: whole ones of one model at once; step: the eye's way before they are dealt out again)
const LAMPS = { seen: 1300, out: 1700 };              // (m: a town's windows are lit from there; put out past there)
const MONUMENT = { near: 1.6, least: 170, drop: 1.5, most: 11000 };   // (whole within `least` m + `near` of its sizes from its edge; let go at `drop` times that)
const BRIDGE = { see: 1600, most: 1200 };              // (seen up to there, m; a far one's triangles)
// WHILE SOMEONE PLAYS (haste 1) one builder works, and after a building seen only from afar it rests `rest` times as long as it
// took, at most `longest` ms: a graphics chip that shares the processor's memory draws half as fast beside three of them.
// Behind a loading screen or a journey's veil all of them run
const PACE = { rest: 1, longest: 6000 };
const SLICE = 5;                                     // ms a frame for making what has come

/** a house as the builders are asked for it */
export const modelOf = (h) => ({ ...h, most: h.size === "church" ? 2500 : HOUSE.most, open: h.size === "market" || h.size === "plot" });

export function createPlaces({ scene, land, houses, builders, monument, bridge, heightFields, colliderSites, light = () => () => {}, mark = () => {}, ready = async () => {} }) {
  const group = new THREE.Group(); group.name = "places"; scene.add(group);
  const farMat = farMaterial();
  let restTill = 0;
  const free = () => (places.haste > 1 || builders.idle() ? builders.free() : null), rested = () => places.haste > 1 || performance.now() >= restTill;
  const { order, idle } = builders;

  // work cut into steps, a few milliseconds of it a frame
  const steps = [], step = (f) => new Promise((ok, fail) => steps.push(() => { try { ok(f()); } catch (e) { fail(e); } }));
  // SHOWN WITHOUT A STUTTER: a mesh's first draw is dear (its shaders put together for every pass that draws it), so a new building's
  // meshes are drawn first far under the ground, one more a frame; then all of it is moved to its place
  const frames = [], frame = () => new Promise((ok) => frames.push(ok)), DEEP = 3000;
  async function warm(g) {
    for (const m of g.children) m.visible = false;
    g.position.y -= DEEP; g.updateMatrixWorld(true); group.add(g);
    for (const m of g.children) { await ready(m); const cull = m.frustumCulled; m.frustumCulled = false; m.visible = true; await frame(); await frame(); m.frustumCulled = cull; }
    g.position.y += DEEP; g.updateMatrixWorld(true);
  }
  const work = () => {
    for (const ok of frames.splice(0)) ok();
    const t = performance.now(); while (steps.length && performance.now() - t < SLICE * places.haste) steps.shift()(); };

  const farGeometry = ({ pos, nor, col }) => { const g = new THREE.BufferGeometry(); for (const [k, a] of [["position", pos], ["normal", nor], ["color", col]]) g.setAttribute(k, new THREE.BufferAttribute(a, 3)); g.computeBoundingSphere(); return g; };
  // the building itself out of the worker's arrays: its meshes one at a time, its doors ajar, its panes in
  async function whole(m, { groups, items, doors, windows, glazed, plate }) {
    const { finish } = m.dress, out = new THREE.Group();
    await tilesFor(finish, items);
    const parts = [...groups.map((g) => ({ groups: [{ ...g, rule: g.rule < 0 ? null : finish.rules[g.rule] }], items: [] })), ...items.map((o) => ({ groups: [], items: [o] }))];
    for (const p of parts) await step(() => { for (const mesh of [...drawPieces(p, finish).children]) out.add(mesh); });
    await step(() => { for (const mesh of fittings(doors, windows, m.glazed || glazed, plate)) out.add(mesh); });
    await step(() => mergeStatic(out));   // (one mesh a material: the finishes share a few)
    return out;
  }
  // its places to go in and walk on: the fields in its own frame, moved and turned to where it stands
  function solid({ floors, walls, low }, box, { x, y, z, yaw = 0 }) {
    const f = floorField(floors), w = wallField(walls, low), c = Math.cos(yaw), s = Math.sin(yaw), own = (lx, lz) => [lx * c - lz * s + box.cx, lx * s + lz * c + box.cz];
    const turned = Math.abs(s) > .7, hx = (turned ? box.d : box.w) / 2 + 2, hz = (turned ? box.w : box.d) / 2 + 2;
    const H = { x, z, dig: null, deep: 6, f: (lx, lz) => { if (Math.abs(lx) > hx || Math.abs(lz) > hz) return 0; const h = f(...own(lx, lz)); return h ? h.map((v) => v + y) : 0; } };
    const S = { x, z, rx: hx, rz: hz, cols: [], solids: [], field: (lx, lz, lo, hi) => w(...own(lx, lz), lo - y, hi - y) };
    heightFields.push(H); colliderSites.push(S);
    return () => { heightFields.splice(heightFields.indexOf(H), 1); colliderSites.splice(colliderSites.indexOf(S), 1); };
  }

  // ---- THE HOUSES: each model's copies in two instanced sets, whole and far, dealt out anew as the eye moves
  const models = houses.map((h, i) => ({ ...modelOf(h), key: `house ${i}`, far: null, whole: null, state: "none" }));
  const towns = new Map(), solids = new Map(); let dealtAt = null;
  const ready4towns = () => models.every((m) => m.state !== "none" && m.state !== "making");
  async function makeModel(m) {
    m.state = "making";
    const b = await order(m.key, m, true);
    if (!b) { m.state = "none"; m.failed = true; models.splice(models.indexOf(m), 1); return; }
    Object.assign(m, { box: b.box, w: b.box.w, d: b.box.d, full: b.full, front: frontOf(b), low: true });
    m.farSet = instanced([[farGeometry(b.far), farMat]], 700); m.state = "far"; dealtAt = null;
    const g = await whole(m, b.full);
    m.nearSet = instanced(g.children.map((q) => [q.geometry, q.material]), HOUSE.cap); mark(m.nearSet.group);
    m.nearSet.count(1); m.nearSet.put(0, 0, 0, 0, 0, m.box); await warm(m.nearSet.group); m.nearSet.count(0);
    m.full = { floors: b.full.floors, walls: b.full.walls, low: b.full.low }; m.panes = b.full.windows.map((w) => ({ ...w, glazed: (m.glazed || b.full.glazed) && !b.full.plate })); m.state = "whole"; dealtAt = null;
  }
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), ONE = new THREE.Vector3(1, 1, 1), UP = new THREE.Vector3(0, 1, 0);
  function instanced(parts, cap) {
    const g = new THREE.Group(); group.add(g);
    const sets = parts.map(([geo, mat]) => { const q = new THREE.InstancedMesh(geo, mat, cap); q.count = 0; q.frustumCulled = false; q.userData.noMerge = true; g.add(q); return q; });
    return { group: g, cap, count: (n) => { for (const q of sets) { q.count = n; q.visible = n > 0; q.instanceMatrix.needsUpdate = true; } },
             put: (i, x, y, z, yaw, box) => { M.compose(V.set(x, y, z), Q.setFromAxisAngle(UP, yaw), ONE).multiply(T.makeTranslation(-box.cx, 0, -box.cz)); for (const q of sets) q.setMatrixAt(i, M); } };
  }
  const T = new THREE.Matrix4();
  function dealHouses(eye) {
    if (!models.length || !ready4towns() || (dealtAt && Math.hypot(eye.x - dealtAt.x, eye.z - dealtAt.z) < HOUSE.step)) return;
    dealtAt = { x: eye.x, z: eye.z };
    const near = new Map(models.map((m) => [m, []])), far = new Map(models.map((m) => [m, []])), solidNow = new Set();
    for (const p of land.placesIn(eye.x - HOUSE.far, eye.z - HOUSE.far, eye.x + HOUSE.far, eye.z + HOUSE.far)) {
      if (p.kind !== "town" && p.kind !== "hamlet") continue;
      if (!towns.has(p.id)) towns.set(p.id, planTown(p, models));
      towns.get(p.id).forEach((h, k) => {
        const m = models[h.model], d = Math.hypot(h.x - eye.x, h.z - eye.z), at = { ...h, y: p.y + .01, d };
        (d < HOUSE.near && m.state === "whole" ? near : far).get(m).push(at);
        if (d < 45) { const id = p.id + "#" + k; solidNow.add(id); if (!solids.has(id)) solids.set(id, solid(m.full, m.box, at)); }
      });
    }
    for (const m of models) for (const [set, list] of [[m.nearSet, near.get(m)], [m.farSet, far.get(m)]]) {
      if (!set) continue;
      list.sort((a, b) => a.d - b.d); const over = list.splice(set.cap); if (set === m.nearSet) far.get(m).push(...over);
      list.forEach((h, i) => set.put(i, h.x, h.y, h.z, h.yaw, m.box)); set.count(list.length);
    }
    for (const [id, off] of solids) if (!solidNow.has(id)) { off(); solids.delete(id); }
  }

  // a town's windows by lamplight, once its models are whole
  const lamps = new Map();
  function windowsOf(p) {
    return towns.get(p.id).flatMap((h) => {
      const m = models[h.model], c = Math.cos(h.yaw), s = Math.sin(h.yaw);
      return m.open || m.size === "well" ? [] : m.panes.map((w) => { const x = w.x - m.box.cx, z = w.z - m.box.cz;
        return { x: h.x + x * c + z * s, y: p.y + w.y + w.h / 2, z: h.z - x * s + z * c, w: w.w, h: w.h, base: w.yaw + h.yaw, glazed: w.glazed, arched: !!w.head && w.head.profile !== "flat", cx: h.x, cz: h.z, rec: { open: 1 } }; });
    });
  }
  function tendLamps(eye) {
    for (const [p, off] of lamps) if (edgeD(p, eye) > LAMPS.out) { off(); lamps.delete(p); }
    if (!models.every((m) => m.state === "whole")) return;
    const W = LAMPS.seen, p = land.placesIn(eye.x - W, eye.z - W, eye.x + W, eye.z + W).find((q) => towns.has(q.id) && !lamps.has(q) && edgeD(q, eye) < W);
    if (p) lamps.set(p, light(windowsOf(p), p.seed));   // (one town at a time)
  }

  // ---- THE MONUMENTS: each once in the world, whole while the traveller is by it
  const monuments = new Map();
  const reach = (p) => MONUMENT.least + MONUMENT.near * Math.max(p.hx, p.hz), edgeD = (p, eye) => Math.hypot(Math.max(0, Math.abs(eye.x - p.x) - p.hx), Math.max(0, Math.abs(eye.z - p.z) - p.hz));
  async function makeMonument(q, full) {
    q.busy = true;
    const t = performance.now(), b = await order(`${q.p.id} ${q.name}`, q, full);
    if (!full) restTill = performance.now() + Math.min(PACE.longest, PACE.rest * (performance.now() - t));
    if (!b) { q.failed = true; q.busy = false; return; }
    q.box = b.box;
    const place = (o) => { o.position.set(q.p.x - b.box.cx, q.p.y + .01, q.p.z - b.box.cz); o.updateMatrixWorld(true); o.traverse((m) => { m.userData.noMerge = true; }); return o; };
    if (!q.far) { q.far = place(new THREE.Mesh(farGeometry(b.far), farMat)); q.far.name = "far " + q.name; group.add(q.far); }
    if (full) {
      const g = place(await whole(q, b.full)); g.name = q.name; mark(g); await warm(g);
      q.whole = g; q.far.visible = false; q.off = solid(b.full, b.box, { x: q.p.x, y: q.p.y + .01, z: q.p.z });
    }
    q.busy = false;
  }
  function letGo(q) { if (q.whole) { group.remove(q.whole); for (const m of q.whole.children) m.geometry.dispose(); q.whole = null; q.off(); q.off = null; } if (q.far) q.far.visible = true; }
  function tendMonuments(eye) {
    for (const p of land.placesIn(eye.x - SEE, eye.z - SEE, eye.x + SEE, eye.z + SEE)) if (p.monument && !monuments.has(p.id)) monuments.set(p.id, { p, name: p.monument, order: () => monument(p.monument), most: MONUMENT.most });
    const W = BRIDGE.see; for (const b of land.bridgesIn(eye.x - W, eye.z - W, eye.x + W, eye.z + W)) if (!monuments.has(b.id)) monuments.set(b.id, { p: { ...b, hx: 4, hz: b.hw + 14 }, name: b.id, order: () => bridge(b), most: BRIDGE.most });
    const list = [...monuments.values()].map((q) => ({ q, d: edgeD(q.p, eye) })).sort((a, b) => a.d - b.d);
    for (const { q, d } of list) {
      if (q.whole && d > reach(q.p) * MONUMENT.drop) letGo(q);
      if (q.far && d > SEE * 1.3) { letGo(q); group.remove(q.far); q.far.geometry.dispose(); monuments.delete(q.p.id); }
    }
    if (!free()) return;
    const next = list.find(({ q, d }) => !q.busy && !q.failed && (d < reach(q.p) ? !q.whole : !q.far && d < SEE && rested()));
    if (next) { const { q, d } = next; if (!q.def) Object.assign(q, q.order()); makeMonument(q, d < reach(q.p)); }
  }

  let lastT = 0;
  const places = {
    group, monuments, models, haste: 1,
    share(eye, r) {
      if (!ready4towns()) return .5 * models.filter((m) => m.far).length / models.length;
      const by = [...monuments.values()].filter((q) => edgeD(q.p, eye) < r), due = (q) => q.failed || (edgeD(q.p, eye) < reach(q.p) ? q.whole : q.far);
      const done = models.filter((m) => m.state === "whole").length + by.filter(due).length;
      return dealtAt && monuments.size ? .5 + .5 * done / (models.length + by.length) : .5;
    },
    settled: () => idle() && !steps.length && ready4towns() && dealtAt !== null,
    stats: () => ({ monuments: [...monuments.values()].map((q) => `${q.name}${q.whole ? "*" : q.far ? "" : "?"}`).join(" "), models: models.map((m) => m.state).join(" "), towns: towns.size }),
    update(eye, t = performance.now()) {
      work();
      if (t - lastT < 120) return; lastT = t;
      const next = models.find((m) => m.state === "none" && (builders.has(m) || free()));
      if (next) makeModel(next);
      dealHouses(eye);
      if (ready4towns()) { tendMonuments(eye); tendLamps(eye); }
    },
  };
  return places;
}

// a far shape's look: its own colours in the world's light, snow on what faces up
function farMaterial() {
  const m = new THREE.MeshBasicNodeMaterial(), snow = GROUND_SNOW.mul(smoothstep(.06, .45, normalWorld.y));
  m.colorNode = mix(attribute("color", "vec3"), vec3(.86, .88, .93), snow).mul(lit()); return m;
}
// which way a building's front looks (rad, 0: +z): as its first door says (`front`), else to the side that door is nearest to
function frontOf({ box, full }) {
  const d = full.doors[0]; if (!d) return 0; if (d.front !== undefined) return d.front * Math.PI / 180;
  const x = d.x - box.cx, z = d.z - box.cz, sides = [[box.d / 2 - z, 0], [box.w / 2 - x, Math.PI / 2], [box.d / 2 + z, Math.PI], [box.w / 2 + x, -Math.PI / 2]];
  return sides.sort((a, b) => a[0] - b[0])[0][1];
}
// ITS DOORS, standing ajar, AND ITS PANES, in their openings: one mesh of each kind
const AJAR = 1.45;
function fittings(doors, windows, glazed, plate) {   // (plate: one clear sheet, a modern house's; else glass in lead)
  const at = (geo, o, dx = 0, dy = 0, turn = 0) => (geo.index ? geo.toNonIndexed() : geo.clone()).applyMatrix4(new THREE.Matrix4().makeRotationY(turn)).applyMatrix4(new THREE.Matrix4().makeTranslation(dx, dy, 0)).applyMatrix4(new THREE.Matrix4().makeRotationY(o.yaw)).applyMatrix4(new THREE.Matrix4().makeTranslation(o.x, o.y, o.z));
  const joined = (geos, mat) => {
    if (!geos.length) return [];
    const names = Object.keys(geos[0].attributes).filter((k) => geos.every((g) => g.attributes[k])), g = new THREE.BufferGeometry();
    for (const k of names) { const n = geos[0].attributes[k].itemSize, a = new Float32Array(geos.reduce((s, q) => s + q.attributes[k].count * n, 0)); let o = 0; for (const q of geos) { a.set(q.attributes[k].array, o); o += q.attributes[k].array.length; } g.setAttribute(k, new THREE.BufferAttribute(a, n)); }
    g.computeBoundingSphere(); return [new THREE.Mesh(g, mat)];
  };
  const leaves = doors.filter((d) => d.panel).map((d) => at(doorPanel(d), d, -d.w / 2, 0, AJAR));
  const shaped = (w) => w.head && w.head.profile !== "flat";
  const board = (w) => paintGeometry(new THREE.BoxGeometry(w.w / 2 - .02, w.h, .04), 0x6e4c2e);   // (a shutter's half, folded back beside its window)
  const panes = glazed ? windows.map((w) => shaped(w) ? at(windowPane(w), w, -w.w / 2) : at(new THREE.BoxGeometry(w.w, w.h, .05), w, 0, w.h / 2)) : [];
  const shutters = glazed ? [] : windows.filter((w) => !shaped(w)).flatMap((w) => [-1, 1].map((s) => at(board(w), w, s * (w.w / 2 - .02), w.h / 2, s * 1.35)));
  return [...joined(leaves, woodMaterial()), ...joined(panes, leadedGlass(false, plate)), ...joined(shutters, woodMaterial())];
}
