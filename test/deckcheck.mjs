// THE DECK CHECK (2026-12-29): every ship of assets/world/ships.json, moored, walked over from its gangplank by a body as the
// game walks one (shipdecks.js: its floors, and what bars the way) -- which of its decks it never comes to: a quarterdeck
// without a ladder, a forecastle shut off by its rail, a cabin without a door.
//     node test/deckcheck.mjs            # all of them; exit 1 if LEAST m2 or more of a deck is out of reach
//     node test/deckcheck.mjs galleon cog
import { load, ROOT } from "./nodeenv.mjs";
import fs from "node:fs";
import path from "node:path";
const LEAST = 3, PACE = .1, STEP = .5, NEAR = .7, SIDES = [[1, 0], [-1, 0], [0, 1], [0, -1]];   // (NEAR: a floor this close to where one stood is a wall's foot, not a deck of its own)
const APART = new Set(["gondola"]);   // (its gondolier's stern lies behind the cabin, which fills the boat: one steps onto it from the quay)
const { itemGroup } = await load("code/js/arch/architecture.js"), { decksOf } = await load("code/js/items/shipdecks.js");
const { ships, states } = JSON.parse(fs.readFileSync(path.join(ROOT, "assets/world/ships.json"), "utf8")), asked = process.argv.slice(2);
// (and those of the catalogue too long for any quay: the liner, the container ship, whose bridge is 17 m over its deck: `over`)
for (const f of fs.readdirSync(path.join(ROOT, "assets/items/modern/sea"))) { const id = f.slice(0, -5); ships[id] ??= { item: `items/modern/sea/${id}`, params: [] }; }

// everywhere a body comes to from the plank: { x, y, z } a PACE apart
function walk(D, plank) {
  const seen = new Map(), todo = [], X = plank.at[0], ABOARD = 2;
  const step = (i, k, y) => { const id = `${i},${k},${Math.round(y * 5)}`; if (!seen.has(id)) { seen.set(id, { x: X + i * PACE, y, z: k * PACE }); todo.push([i, k, y]); } };
  // (from the deck about the plank: any place there one can stand)
  for (const f of D.floors) if (f.reached && Math.abs(f.y - plank.data.deck) < STEP && Math.hypot(f.x - X, f.z) < ABOARD && !D.bars(f.x, f.z, f.y)) step(Math.round((f.x - X) / PACE), Math.round(f.z / PACE), f.y);
  while (todo.length) {
    const [i, k, y] = todo.pop();
    for (const [a, b] of SIDES) {
      const x = X + (i + a) * PACE, z = (k + b) * PACE, f = Math.max(...D.floorsAt(x, z).filter((h) => h <= y + STEP));
      if (y - f <= STEP && !D.bars(x, z, y)) step(i + a, k + b, f);
    }
  }
  return [...seen.values()];
}

// the decks never stood on, by their patches: the floors laid as deck and not beside a place the walk came to
function missed(D, walked) {
  const cell = (x, z) => `${Math.floor(x / NEAR)},${Math.floor(z / NEAR)}`, on = Map.groupBy(walked, (w) => cell(w.x, w.z));
  const about = (map, f) => { const out = []; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) out.push(...map.get(cell(f.x + a * NEAR, f.z + b * NEAR)) ?? []); return out; };
  const left = D.floors.filter((f) => f.deck && !about(on, f).some((w) => Math.abs(w.y - f.y) < STEP)), by = Map.groupBy(left, (f) => cell(f.x, f.z)), out = [];
  for (const f of left) if (!f.seen) {
    const patch = [f]; f.seen = true;
    for (const g of patch) for (const o of about(by, g)) if (!o.seen && Math.abs(o.y - g.y) < STEP) { o.seen = true; patch.push(o); }
    out.push({ area: patch.length * .04, at: patch[patch.length >> 1] });
  }
  return out.filter((p) => p.area >= LEAST).sort((a, b) => b.area - a.area);
}

// is this place inside a closed box standing on the deck (a hatch, a house of painted windows), not a room without a door?
// Straight up from it, a room has the underside of its roof; a box, its top seen from within
function within(built, { x, y, z }) {
  const hits = [];
  for (const { pos, idx } of built.groups) for (let t = 0; t < idx.length; t += 3) {
    const [a, b, c] = [3 * idx[t], 3 * idx[t + 1], 3 * idx[t + 2]], ux = pos[b] - pos[a], uz = pos[b + 2] - pos[a + 2], vx = pos[c] - pos[a], vz = pos[c + 2] - pos[a + 2], n = uz * vx - ux * vz;
    if (Math.abs(n) < 1e-9) continue;
    const px = x - pos[a], pz = z - pos[a + 2], q = (pz * vx - px * vz) / n, r = (uz * px - ux * pz) / n; if (q < 0 || r < 0 || q + r > 1) continue;
    const h = pos[a + 1] + q * (pos[b + 1] - pos[a + 1]) + r * (pos[c + 1] - pos[a + 1]); if (h > y + .15) hits.push([h, n > 0]);
  }
  const low = Math.min(...hits.map((q) => q[0])); return hits.some(([h, top]) => top && h < low + .1);   // (.1: what stands on the box may be sunk in its top)
}

let bad = 0;
for (const [id, S] of Object.entries(ships)) {
  if (asked.length && !asked.includes(id)) continue;
  const params = Object.fromEntries(Object.entries(states.moored).filter(([k]) => S.params.includes(k))), built = itemGroup(S.item, { params }).userData.built;
  const plank = built.markers.find((m) => m.role === "gangplank"); if (!plank) continue;
  const t = performance.now(), D = decksOf(built, { at: [plank.at[0], plank.data.deck, 0], over: plank.data.over }), ms = performance.now() - t, walked = walk(D, plank), off = APART.has(id) ? [] : missed(D, walked).filter((p) => !within(built, p.at));
  bad += off.length;
  console.log(`${id.padEnd(16)} ${(walked.length * PACE * PACE).toFixed(0).padStart(4)} m2 walked ${ms.toFixed(0).padStart(4)} ms${off.length ? "   out of reach: " + off.map((p) => `${p.area.toFixed(0)} m2 @${[p.at.x, p.at.y, p.at.z].map((v) => v.toFixed(1))}`).join("; ") : ""}`);
}
console.log(bad ? `${bad} decks out of reach\nFAIL` : "PASS");
process.exit(bad ? 1 : 0);
