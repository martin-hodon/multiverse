// THE CREATURES' DEFINITION LAYER: what an animal IS, as JSON, in terms of what it is made of.
//
// It is the same idea as the buildings' (code/js/arch/assemble.js, docs/arch.md), one level down: a building is walls
// and vaults and arches over openings; an animal is a body of two lobes, a neck, a head cluster, four legs of
// two bones and a foot, a tail of linked arcs -- and each of those is written in terms of the one below it,
// down to the capsules, ellipsoids, tubes and membranes the engines draw.
//
//   frames/horse.json     a BODY PLAN at one scale, every number an expression over its params ("0.55*s")
//   horse.json            a SPECIES: the frame it stands on, its size, its colours, what it carries
//   swan.json             ...or the parts themselves, for the animals that share no plan with anything
//
// Nothing here draws: it produces exactly the part lists species.js has always produced, and mammals.js
// mammal() is still what turns a body plan into parts. What has changed is where the numbers live.
import { evalValue } from "../base/expr.js";
import { readArch, readData } from "../arch/text.js";
import { unfoldCreature } from "./creaturefold.js";   // (and a creature's)
import { unfold } from "../arch/folded.js";   // (what a building's file says once and means many times)
import { merge, chain } from "../base/defs.js";
import { mammal, COMPONENTS } from "./mammals.js";
import { scaleDef } from "../base/geom.js";
import { proportioned } from "./proportions.js";

// ---- the bank: path -> definition, as loaded (the editor keeps its own, with unsaved text in it) -----------
export const ASSET_BASE = new URL("../../../assets/", import.meta.url).href;   // (the game, the viewer and the harnesses all read the same files)
export const fetchAsset = async (path) => { const doc = await (await fetch(ASSET_BASE + path + ".json")).json(); return path.startsWith("creatures/") ? unfoldCreature(doc) : doc; };

// A BANK whose definitions may be kept as TEXT and read when they are first asked for (2026-12-25): a world stands on a few
// dozen of the catalogue's five hundred buildings, and all of them read at the start cost their time and their memory. A
// Map in every other way; whoever goes through all of it names what it wants -- under("species/") -- so as not to read the rest.
class Unread { constructor(make) { this.make = make; } read() { return this.v ??= this.make(); } }   // (read once, whoever asks: a copy of the bank shares it)
export class Bank extends Map {
  get(k) { let v = super.get(k); if (v instanceof Unread) { v = v.read(); super.set(k, v); } return v; }
  *entries() { for (const k of this.keys()) yield [k, this.get(k)]; }
  *values() { for (const k of this.keys()) yield this.get(k); }
  [Symbol.iterator]() { return this.entries(); }
  forEach(f) { for (const [k, v] of this) f(v, k, this); }
  // (the same bank with some definitions of one's own over it -- the viewer's, as its editor has them -- nothing read for it)
  copy() { const b = new Bank(); for (const k of this.keys()) b.set(k, super.get(k)); return b; }
  *under(...paths) { for (const k of this.keys()) if (paths.some((p) => k.startsWith(p))) yield [k, this.get(k)]; }
  *besides(...paths) { for (const k of this.keys()) if (!paths.some((p) => k.startsWith(p))) yield [k, this.get(k)]; }
}
// a building: its JSON, or its text (docs/arch-text.md: NAME.arch, and its raw numbers NAME.data where the text names some)
const ARCH_TEXT = new URLSearchParams(globalThis.location?.search ?? "").get("archtext") === "1";
async function fetchBuilding(path) {
  const text = async (ext) => { const r = await fetch(ASSET_BASE + path + ext); if (!r.ok) throw new Error(`${path}${ext}: ${r.status}`); return r.text(); };
  if (!ARCH_TEXT || path === "architecture/furnishing") { const t = await text(".json"); return new Unread(() => unfold(JSON.parse(t))); }
  const t = await text(".arch"), d = /[\s,|>[]@\w/.test(t) ? await text(".data") : "";
  return new Unread(() => { try { return readArch(t, readData(d)); } catch (e) { throw new Error(`${path}.arch: ${e.message}`); } });
}
// THE ASSET VIEWER'S BUILDINGS (assets.html says so before anything loads: globalThis.BUILDINGS_WHEN_ASKED): 96 of the
// catalogue's 125 MB, of which it shows one -- each file fetched only when its definition is first read. The reading is
// within a plain call (Map.get), so the file is asked for there and waited for: a few ms from a local server or the disk
const buildingWhenAsked = (path) => new Unread(() => {
  const x = new XMLHttpRequest();
  x.open("GET", ASSET_BASE + path + ".json", false); x.send();
  if (x.status && x.status !== 200) throw new Error(`${path}.json: ${x.status}`);   // (0: a page opened from the disk)
  return unfold(JSON.parse(x.responseText));
});
const fetchKept = (path) => path.startsWith("architecture/") && globalThis.BUILDINGS_WHEN_ASKED && !ARCH_TEXT ? buildingWhenAsked(path)
  : path.startsWith("architecture/") ? fetchBuilding(path) : fetchAsset(path);

// (a few dozen fetches in flight, not all at once: with 1300 assets in the catalogue (2026-11-10) Chromium refused the last
//  of them -- net::ERR_INSUFFICIENT_RESOURCES, its cap on requests in flight -- and the page never came up)
const IN_FLIGHT = 48;
export async function loadBank(paths, fetchJSON = fetchAsset) {
  const bank = new Bank();
  let next = 0;
  const worker = async () => { while (next < paths.length) { const path = paths[next++]; bank.set(path, await fetchJSON(path)); } };
  await Promise.all(Array.from({ length: Math.min(IN_FLIGHT, paths.length) }, worker));
  return bank;
}
// the whole catalogue (assets/index.json): every asset, by category
export async function loadCatalogue(fetchJSON = fetchKept) {
  const index = await (await fetch(ASSET_BASE + "index.json")).json();
  const paths = index.categories.flatMap((c) => c.paths);
  return { index, bank: await loadBank(paths, fetchJSON) };
}

// ---- resolution -------------------------------------------------------------------------------------------
// (how definitions merge, and the chain one stands on: defs.js, shared with the items)
const isPlain = (v) => v && typeof v === "object" && !Array.isArray(v);

const WORDS = new Set(["name", "kind", "use", "id", "parent", "shape", "pat", "patOn", "pupil", "axis", "frame",
                       "active", "geomRot", "ik", "anim", "colors", "gaits", "mount", "fly", "swim", "_about",
                       "person", "wing", "fleece",   // (a winged person's: makePerson's options and the wing's, as written)
                       "dragon",                     // (a dragon's style: dragons.js reads its words itself)
                       "headForm"]);                 // (a head's family preset, mammals.js FACES: a word, or its numbers as written)
// (NOT "c": that is the tail's arc CENTRE as often as it is a colour table, and the table is taken out before
//  anything is resolved)
const keepKey = (k) => k[0] === "_" || WORDS.has(k);
// THE SCULPT OVERLAY (`sculpt`: bodyspec.js -- the authored shapes a converted creature is drawn with) is resolved by
// its OWN words: there "shape" is the list of primitives (numbers, expressions over the params, "@colour"s -- all
// resolved), and only these are words: a primitive's type, its bone, its op, its id, a pattern's name, a pupil's,
// the `keep` patterns (regular expressions over the rig's part ids), a feather's outline
const SCULPT_WORDS = new Set(["type", "bone", "apart", "op", "id", "pat", "pupil", "keep", "outline", "frame", "_about"]);
const sculptKey = (k) => k[0] === "_" || SCULPT_WORDS.has(k);

// A VALUE MAY BE A COLOUR OUT OF THE SPECIES' OWN TABLE: "@mane" is whatever it calls its mane, and a list is
// a fallback chain ("@mane" or else "@tail"), which is how a frame says "in its mane's colour" without
// knowing which animals have one.
// ...and a colour is written as it is everywhere else a person reads one: "#8a5a33".
const HEX = /^#[0-9a-fA-F]{6}$/;
const colourOf = (v, colors) => {
  const names = Array.isArray(v) ? v : [v];
  for (const n of names) { const c = colors[String(n).slice(1)]; if (c !== undefined) return c; }
  return undefined;
};
const isColourRef = (v) => (typeof v === "string" && v.startsWith("@")) ||
                           (Array.isArray(v) && v.length > 0 && v.every((x) => typeof x === "string" && x.startsWith("@")));

// `when`: a part, a limb or a whole head that a species may not have. { "when": ["mane", "head"], "v": ... }
// is its value when every named param is true, and nothing at all when one is not -- so one frame serves the
// horse that has a mane and the one that is only a body (a centaur's).
// ...and a WORD may be gated the same way: `"pat": { "when": "tabby", "v": "tabby" }` is the tabby's stripes while the
// param holds and no pattern when it does not (a black cat's coat: its `params`), and a list of them is the first that
// holds -- `[{ "when": "pinto", "v": "piebald" }, { "when": "spotted", "v": "dots" }]` (a horse's coats)
const holds = (when, params) => (Array.isArray(when) ? when : [when]).every((n) => !!params[n]);
const isGated = (v) => (isPlain(v) && "when" in v) || (Array.isArray(v) && v.length > 0 && v.every((g) => isPlain(g) && "when" in g));
const gatedWord = (v, params) => (Array.isArray(v) ? v : [v]).find((g) => holds(g.when, params))?.v;
function resolveDeep(v, params, colors, keep = keepKey) {
  if (typeof v === "number") return v;                 // (most of what a definition holds: numbers, and rows of them)
  if (Array.isArray(v)) {
    if (typeof v[0] === "number" && v.every((x) => typeof x === "number")) return v.slice();
    if (isColourRef(v)) return colourOf(v, colors);
    const out = [];   // (one array, not a map's and then a filter's)
    for (const x of v) { const r = resolveDeep(x, params, colors, keep); if (r !== undefined) out.push(r); }
    return out;
  }
  if (isPlain(v)) {
    if ("when" in v) {
      const names = Array.isArray(v.when) ? v.when : [v.when];
      if (!names.every((n) => !!params[n])) return undefined;
      const { when, v: inner, ...rest } = v;            // (the key itself goes, or it would gate its own copy)
      return resolveDeep("v" in v ? inner : rest, params, colors, keep);
    }
    const out = {};
    for (const k of Object.keys(v)) {
      if (v[k] === undefined) continue;
      // (a `frame` that is a word -- "body" -- stays one; an authored frame { o, u, v } is numbers)
      const word = keep(k) && !(k === "frame" && isPlain(v[k]));
      const r = k === "sculpt" && keep === keepKey && isPlain(v[k]) ? resolveDeep(v[k], params, colors, sculptKey)
              : word && isGated(v[k]) ? gatedWord(v[k], params)
              : word ? v[k] : resolveDeep(v[k], params, colors, keep);
      if (r !== undefined) out[k] = r;
    }
    return out;
  }
  if (isColourRef(v)) return colourOf(v, colors);
  if (typeof v === "string" && HEX.test(v)) return parseInt(v.slice(1), 16);
  return typeof v === "string" ? evalValue(v, params) : v;
}

// ---- building ------------------------------------------------------------------------------------------------
// what a definition resolves to, before any engine sees it: the plain object mammal() (or the part list) wants
export function resolveDef(def, bank) {
  const parts = chain(def, bank);
  let flat = {};
  for (const d of parts) flat = merge(flat, d);
  // (a kin's shape `{ "id": "fin", "drop": true }` takes the base's of that id out: the beluga's dorsal fin -- as a variant's does, sculptOver)
  if (Array.isArray(flat.sculpt?.shape) && flat.sculpt.shape.some((s) => s?.drop)) flat.sculpt = { ...flat.sculpt, shape: flat.sculpt.shape.filter((s) => !s?.drop) };
  if (Array.isArray(flat.parts) && flat.parts.some((q) => q?.drop)) {   // (a part taken out takes the parts hung on it along)
    const gone = new Set(flat.parts.filter((q) => q?.drop).map((q) => q.id));
    for (let more = true; more;) { more = false; for (const q of flat.parts) if (q && !gone.has(q.id) && gone.has(q.parent)) { gone.add(q.id); more = true; } }
    flat.parts = flat.parts.filter((q) => q && !gone.has(q.id));
  }
  const params = { ...(flat.params ?? {}) };
  const colors = Object.fromEntries(Object.entries(flat.colors ?? flat.c ?? {})
    .map(([k, v]) => [k, typeof v === "string" && HEX.test(v) ? parseInt(v.slice(1), 16) : v]));
  // (its `coats` and `variants` are what it MAY be dressed in -- dressed() below, before it is built: not built with it)
  let out = resolveDeep({ ...flat, params: undefined, use: undefined, colors: undefined, coats: undefined, variants: undefined, build: undefined }, params, colors);
  delete out.params; delete out.use;
  if (flat.build) {
    const { overlay, ...base } = out;
    out = proportioned(base, flat.build);
    if (overlay?.sculpt && out.sculpt) out.sculpt = sculptOver(out.sculpt, overlay.sculpt);
  }
  out.c = colors;
  return out;
}

// ---- COATS AND VARIANTS: what one definition may be dressed in (docs/assets.md "Coats and variants") ----------
//   `coats`     a LIST the world picks from by seed (a herd of horses bay, chestnut, grey; a black sheep in the flock):
//               each a colour table laid over the definition's own -- and, if it says, its `name` ("dapple grey") and
//               the `params` it changes too (a black cat's { "tabby": false }, a pinto's { "pinto": true }). A coat
//               written twice is picked twice as often.
//   `variants`  NAMED ones the world asks for by name: { "rooster": { "params": {...}, "colors": {...} } } -- a variant
//               may also carry a `sculpt` of its own: shapes over the base's by id (sculptOver, below); and `flags`
// ...and either may say its `scale`: the whole creature at that share of the definition's size, once built (geom.js
// scaleDef, as a species' young: the lioness, .8 of the lion) -- what is written in metres stays as written
// Both are taken off what comes back, so a dressed definition is built like any other. The asset viewer dresses with
// the same function: what it shows for a coat is what the world builds.
// (a coat may also nest its colours as `colors`, the way a variant does: both spellings dress alike)
const COAT_WORDS = new Set(["name", "params", "scale", "colors"]);
export const coatColours = (c) => ({ ...Object.fromEntries(Object.entries(c ?? {}).filter(([k]) => !COAT_WORDS.has(k) && !k.startsWith("_"))),
                                     ...(c?.colors && typeof c.colors === "object" ? c.colors : {}) });
// a coat that changes nothing (a herd's own colour, written to be picked): the definition itself serves
export const bareCoat = (c) => !Object.keys(coatColours(c)).length && !Object.keys(c?.params ?? {}).length && !(typeof c?.scale === "number" && c.scale !== 1);
// the definition in coat `coat` (its index) or variant `variant` (its name); neither: as it is. Its colour table is the
// one it writes, by either name (`colors`, or the older `c`)
export function dressed(def, { coat = null, variant = null } = {}) {
  const table = def.colors || !def.c ? "colors" : "c";
  const over = variant != null ? def.variants?.[variant] : coat != null ? def.coats?.[coat] : null;
  const colours = variant != null ? over?.colors ?? {} : coatColours(over);
  const scale = typeof over?.scale === "number" && over.scale > 0 && over.scale !== 1 ? over.scale : undefined;
  const out = { ...def, params: { ...(def.params ?? {}), ...(over?.params ?? {}) }, [table]: { ...(def[table] ?? {}), ...colours },
                coats: undefined, variants: undefined, scaleBy: scale };
  if (variant != null && over?.flags) out.flags = { ...def.flags, ...over.flags };   // (its own way of moving: the giant squid deep under the squid)
  if (variant != null && over?.build) Object.assign(out, { build: over.build, overlay: { sculpt: over.sculpt } });   // (`build`: its own proportions, proportions.js -- taken by resolveDef, its frame's numbers known)
  else if (variant != null && over?.sculpt && def.sculpt) out.sculpt = sculptOver(def.sculpt, over.sculpt);
  return out;
}
// A VARIANT THAT IS AN ANIMAL OF ITS OWN says `"own": true` -- the llama's guanaco, the cobra's king cobra: a species by its own
// name wherever one is asked for (species.js, a region's list in assets/world/fauna.json), cast beside its base, not with it
export const ownKinds = (def) => Object.keys(def?.variants ?? {}).filter((v) => def.variants[v]?.own).map((v) => ({ ...dressed(def, { variant: v }), name: v, young: undefined }));
// A VARIANT'S OWN SCULPT (2026-11-08): `"sculpt": { "shape": [...] }` in a variant -- each of its shapes over the
// base's of the same `id` (its fields over the base's, a field `null` taken out: the fennec's ears, the fox's
// grown), one with `"drop": true` taken out, one of a new id added at the end (a paint: the fennec's dark streak under
// the eye); any other sculpt field (`eyes`, `mesh`...) over the base's. A variant that changes only a fin, a horn or a paint (bodies.js) shares the
// base's shape build and redraws only those.
export function sculptOver(base, over) {
  const { shape = [], ...rest } = over;
  const by = new Map(shape.filter((s) => s?.id).map((s) => [s.id, s]));
  const out = (base.shape ?? []).flatMap((s) => { const o = s?.id && by.get(s.id); if (!o) return [s]; by.delete(s.id); return o.drop ? [] : [Object.fromEntries(Object.entries({ ...s, ...o }).filter(([, v]) => v !== null))]; });
  for (const s of shape) if (!s?.id || (by.has(s.id) && !s.drop)) out.push(s);
  return { ...base, ...rest, shape: out };
}

// A PIECE ASKED FOR BY NAME. `{ "component": "curlHorn", "s": 1.1 }` among the extras is a ram's horns: the
// rule that draws them (mammals.js COMPONENTS), with the definition's own numbers, expanded into the parts it
// comes to. The definition keeps the question ("a curl of four links"); only the engine knows the answer.
function expand(list) {
  if (!Array.isArray(list)) return list;
  return list.flatMap((x) => {
    if (!x?.component) return [x];
    const make = COMPONENTS[x.component];
    if (!make) throw new Error(`creatures: no component "${x.component}"`);
    const { component, ...o } = x;
    return make(o);
  });
}

// KINDS BUILT ELSEWHERE: a module that builds a kind of definition from other engines (winged.js: a person and its
// wings) registers it here -- it imports this file, never the other way round
export const KINDS = {};

// ...and the species definition the engines take (species.js SPECIES entries)
export function buildCreature(def, bank) {
  // (dressed in a variant with a `scale` of its own: built at the definition's size, then scaled as a whole)
  if (def.scaleBy !== undefined) { const { scaleBy, ...own } = def; const b = buildCreature(own, bank); return scaleBy ? scaleDef(b, scaleBy) : b; }
  const d = resolveDef(def, bank);
  // (2026-11-21) `size`: a KIN species -- one written as another's (`use`: "creatures/mammals/leopard", a cheetah) -- at that
  // share of its size, built as the other and scaled as a whole (as a coat's `scale`). The definition's own, or else its base's
  const size = typeof d.size === "number" && d.size > 0 && d.size !== 1 ? d.size : null;
  delete d.size;
  if (size) return scaleDef(buildOf(d), size);
  return buildOf(d);
}
function buildOf(d) {
  if (d.extras) d.extras = expand(d.extras);
  const kind = d.kind ?? "mammal";
  delete d.kind;
  if (kind === "mammal") return mammal(d);
  // (a creature of ready parts -- a bird, a frog, a crocodile -- is FACETED like the mammals: shell.js FACET; `facet: false` keeps it smooth)
  // (`sculpt`, `patScale`: the overlay a converted creature is drawn with, bodyspec.js -- carried on whatever the kind builds)
  const keep = (o) => { if (d.sculpt !== undefined && o && o.sculpt === undefined) o.sculpt = d.sculpt; if (d.patScale !== undefined && o && o.patScale === undefined) o.patScale = d.patScale; return o; };
  if (kind === "parts") return keep({ name: d.name, ...d.flags, parts: d.facet === false ? d.parts : d.parts.map((p) => ({ ...p, facet: true })) });
  if (KINDS[kind]) return keep(KINDS[kind](d));
  throw new Error(`creatures: "${d.name}" is a "${kind}", which nothing here builds`);
}
