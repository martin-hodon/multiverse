// THE COUNTRY'S BUILDINGS, made off the main thread (places.js asks): a monument or a house assembled from its asset,
// finished, its floors and walls read, and its FAR SHAPE -- the same building in a few thousand coloured triangles -- so the
// page only draws what comes back. The definitions are fetched here, each building's own and what it is made of.
//   { library } once: the pattern library (architecture.js PATTERN_LIBRARY), for the far shape's colours
//   { key, doc, params, finish, sizes, sun, most, open, full } -> { key, far, box, full? }
//     open: it has no roof, so what it is furnished with is part of its far shape
//     far { pos, nor, col }, at most `most` triangles; box { cx, cz, w, d, h }: its middle, its size, its height
//     full { groups, items, floors, walls, low, doors, windows, glazed, plate }: groups as finishpool.js gives them (rule: its number)
import { assemble, loadUses } from "../arch/assemble.js";
import { finishPieces } from "../arch/finish.js";
import { mergeItems } from "../arch/furniture.js";
import { floorTris, wallCells, lowDoors } from "../arch/fields.js";
import { registerPatterns, renderPattern } from "../patterns/patterns.js";
import { registerGlyphs } from "../patterns/glyphs.js";
import { registerMurals } from "../patterns/murals.js";
import "../patterns/ornament.js";
import "../patterns/mosaic.js";
import "../patterns/medieval.js";
import "../patterns/glass.js";
import { registerGreek } from "../patterns/greek.js";
import { farShape } from "./farshape.js";

const ASSETS = new URL("../../../assets/architecture/", import.meta.url);
const fetchDoc = async (path) => { const r = await fetch(new URL(path + ".json", ASSETS)); if (!r.ok) throw new Error(`${path}: ${r.status}`); return r.json(); };

// what a surface looks like from afar: its pattern's middle colour, drawn once, small
const tones = new Map(), lin = (c) => { c /= 255; return c < .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; };
const hex = (c, d) => { const v = c === undefined ? d : typeof c === "number" ? c : parseInt(String(c).replace("#", ""), 16); return [v >> 16 & 255, v >> 8 & 255, v & 255].map(lin); };
function toneOf(rule, stone, glass) {
  if (glass && !rule) return hex(0x4d5f7a);
  if (!rule?.pattern) return hex(rule?.color ?? stone?.color, 0xd9cdb4);
  const key = rule.pattern + "|" + JSON.stringify([rule.palette, rule.params]);
  if (!tones.has(key)) {
    let t = hex(stone?.color, 0xc9bda4);
    try {
      const { canvas } = renderPattern(rule.pattern, { palette: rule.palette, params: rule.params, res: 48 }), d = canvas.getContext("2d").getImageData(0, 0, canvas.width, canvas.height).data;
      const s = [0, 0, 0]; let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 40) { for (let k = 0; k < 3; k++) s[k] += lin(d[i + k]); n++; }
      if (n) t = s.map((v) => v / n);
    } catch { /* (a pattern that cannot be drawn small: the building's stone) */ }
    tones.set(key, t);
  }
  return tones.get(key);
}

function boxOf(asm) {
  const b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9];
  for (const p of asm.parts) for (const [a, X, Y, Z] of p.instances) {
    const P = p.geometry.position, c = Math.cos(a), s = Math.sin(a);
    for (let i = 0; i < P.length; i += 3) { const v = [P[i] * c + P[i + 2] * s + X, P[i + 1] + Y, -P[i] * s + P[i + 2] * c + Z]; for (let k = 0; k < 3; k++) { if (v[k] < b[k]) b[k] = v[k]; if (v[k] > b[k + 3]) b[k + 3] = v[k]; } }
  }
  return { cx: (b[0] + b[3]) / 2, cz: (b[2] + b[5]) / 2, w: b[3] - b[0], d: b[5] - b[2], h: b[4] };
}
// its doorways and windows, as their markers say (architecture.js lifeOf reads them the same way)
const openings = (asm, role) => asm.parts.filter((p) => p.kind === "marker" && p.role === role).flatMap((p) => p.instances.map(([yaw, x, y, z], i) => {
  const d = Object.fromEntries(Object.entries(p.data ?? {}).map(([k, v]) => [k, Array.isArray(v) && p.instances.length > 1 ? v[i] : v]));
  return { x, y, z, yaw, w: d.w ?? 1, h: d.h ?? 2, panel: d.panel !== 0, ...(d.head ? { head: { per90: 4, ...d.head }, spring: d.spring ?? d.h } : {}) };
}));

const kept = new Map(), KEEP = 1;   // (the last one made: what is asked for whole may just have been seen)
async function make({ doc: name, params = {}, finish, sizes, sun, most, open }) {
  const key = name + JSON.stringify(params); if (kept.has(key)) return kept.get(key);
  const doc = await fetchDoc(name); await loadUses(doc, fetchDoc);
  const asm = assemble(doc, params), size = new Map(finish.rules.map((r, i) => [r, sizes[i]]));
  const groups = finishPieces(asm, finish, { sizeOf: (r) => size.get(r) ?? [1, 1], sun, mix: false }).groups, box = boxOf(asm);
  const furnishings = open ? mergeItems(asm).map(({ material, pos, idx }) => ({ pos: Float32Array.from({ length: idx.length * 3 }, (_, i) => pos[idx[i / 3 | 0] * 3 + i % 3]), tone: toneOf(material) })) : [];
  const far = farShape([...groups.filter((g) => !g.cast).map((g) => ({ pos: g.pos, tone: toneOf(g.rule, finish.stone, g.glass) })), ...furnishings], Math.max(box.w, box.d, box.h), most);
  const m = { asm, groups, box, far, finish, glazed: !!(doc.site?.glazed || asm.params?.glazed) };
  kept.set(key, m); if (kept.size > KEEP) kept.delete(kept.keys().next().value);
  return m;
}

let line = Promise.resolve();
self.onmessage = ({ data: m }) => {
  if (m.library) { registerPatterns(m.library.families); registerGlyphs(m.library.glyphs); registerMurals(m.library.murals); registerGreek(m.library.greek); return; }
  line = line.then(async () => {
    try {
      const b = await make(m), out = { key: m.key, box: b.box, far: Object.fromEntries(Object.entries(b.far).map(([k, a]) => [k, a.slice()])) }, hand = Object.values(out.far).map((a) => a.buffer);
      if (m.full) {
        const groups = b.groups.map((g) => ({ glass: g.glass, cast: g.cast, pos: g.pos.slice(), nor: g.nor.slice(), uv: g.uv?.slice() ?? null, rule: g.rule ? b.finish.rules.indexOf(g.rule) : -1 })), items = mergeItems(b.asm), floors = floorTris(b.asm);
        out.full = { groups, items, floors, walls: wallCells(b.asm), low: lowDoors(b.asm), doors: openings(b.asm, "door"), windows: openings(b.asm, "window"), glazed: b.glazed, plate: !!b.asm.params?.plate };
        for (const g of [...groups, ...items]) hand.push(g.pos.buffer, g.nor.buffer, ...(g.uv ? [g.uv.buffer] : []), ...(g.idx ? [g.idx.buffer] : []));
        hand.push(floors.buffer);
      }
      self.postMessage(out, hand);
    } catch (e) { self.postMessage({ key: m.key, err: String(e?.stack ?? e) }); }
  });
};
