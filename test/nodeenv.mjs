// THE PAGE'S WORLD IN NODE (2026-11-30): what the game's modules need from a browser, enough for them to load and build
// in node -- for the checks that run without one (the game itself needs ~2.3 GB and a GPU):
//   * "three", "three/webgpu", "three/tsl": the vendored builds (build/vendor); the two addons and fflate: small stubs
//   * fetch: the repository's own files, read from disk (a file: URL or a path from the root; ?query dropped)
//   * document / canvases / OffscreenCanvas / Path2D / ImageData / Image: inert -- a 2D context that takes every call
//     and draws nothing (so a pattern tile comes out blank: geometry, specs and shader text are what a check can trust)
// Import it FIRST (it registers the module hook before anything resolves "three"):
//     import { ROOT, load } from "./nodeenv.mjs";
//     const people = await load("code/js/people/people.js");
import { register } from "node:module";
import { pathToFileURL, fileURLToPath } from "node:url";
import fs from "node:fs";
import path from "node:path";
import { unfold } from "../code/js/arch/folded.js";
import { unfoldCreature } from "../code/js/creatures/creaturefold.js";

export const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
// the files under a folder of the project, in its subfolders too, by their paths from the root: filesUnder("code/js", ".js")
export const filesUnder = (dir, ext) => fs.readdirSync(path.join(ROOT, dir), { recursive: true }).filter((f) => f.endsWith(ext)).map((f) => path.join(dir, f)).sort();
export const TEMP = path.join(ROOT, "temp");   // (scratch: on the disk, not in /tmp, which is the machine's memory)
fs.mkdirSync(TEMP, { recursive: true });
const V = (f) => pathToFileURL(path.join(ROOT, "code/vendor", f)).href;
// (three's wgslFn, listened to where a check asks: wgslcheck.mjs sets globalThis.__onWgsl before it loads the modules)
const TSL = "data:text/javascript," + encodeURIComponent(`export * from "${V("vendor_tsl.js")}"; import { wgslFn as made } from "${V("vendor_tsl.js")}";
export const wgslFn = (code, includes) => { const f = made(code, includes); globalThis.__onWgsl?.(code, includes, f); return f; };`);
const MAP = {
  "three": V("vendor_three.js"), "three/webgpu": V("vendor_three.js"), "three/tsl": TSL,
  "three/addons/utils/BufferGeometryUtils.js": "data:text/javascript,export const mergeGeometries = () => null, mergeVertices = (g) => g;",
  "three/addons/controls/OrbitControls.js": "data:text/javascript,export class OrbitControls {}",
  "https://unpkg.com/fflate@0.8.2/esm/browser.js": "data:text/javascript,export const unzlibSync = () => null, unzipSync = () => ({}), strFromU8 = () => '';",
};
register("data:text/javascript," + encodeURIComponent(
  `export async function resolve(s, c, next) { const M = ${JSON.stringify(MAP)}; return M[s] ? { url: M[s], shortCircuit: true } : next(s, c); }`));

const ctx2d = () => new Proxy({ canvas: {} }, {
  get: (t, k) => k in t ? t[k]
    : k === "getImageData" || k === "createImageData" ? (x, y, w = 1, h = 1) => ({ data: new Uint8ClampedArray(4 * (w || 1) * (h || 1)), width: w, height: h })
    : k === "measureText" ? () => ({ width: 1 })
    : typeof k === "string" && k.startsWith("create") ? () => ({ addColorStop() {} })
    : () => {},
  set: (t, k, v) => (t[k] = v, true) });
const canvas = () => ({ width: 1, height: 1, style: {}, getContext: ctx2d, addEventListener() {}, toDataURL: () => "" });
globalThis.OffscreenCanvas = class { constructor(w, h) { this.width = w; this.height = h; } getContext() { return ctx2d(); } };
globalThis.Path2D = class { constructor() { return new Proxy(this, { get: (t, k) => k in t ? t[k] : () => {} }); } };
globalThis.ImageData = class { constructor(a, b, c) { if (typeof a === "number") { this.width = a; this.height = b; this.data = new Uint8ClampedArray(4 * a * b); } else { this.data = a; this.width = b; this.height = c ?? a.length / 4 / b; } } };
globalThis.Image = class { set src(v) { setTimeout(() => this.onload?.(), 0); } };
globalThis.createImageBitmap = async () => ({ width: 1, height: 1, close() {} });
globalThis.window = globalThis;
globalThis.document = { createElement: canvas, addEventListener() {}, getElementById: () => null, querySelector: () => null, body: { appendChild() {} } };
globalThis.navigator ??= {};
globalThis.location = { search: process.env.SEARCH ?? "", href: "http://localhost/" };
globalThis.addEventListener = () => {};
const answer = (b) => ({ ok: !!b, status: b ? 200 : 404, json: async () => (b ? JSON.parse(b) : {}), text: async () => (b ? b.toString() : ""),
                         arrayBuffer: async () => (b ? b.buffer.slice(b.byteOffset, b.byteOffset + b.length) : new ArrayBuffer(0)) });
globalThis.fetch = async (u) => {
  const s = String(u).split("?")[0];
  const p = s.startsWith("file:") ? fileURLToPath(s) : path.join(ROOT, s.replace(/^https?:\/\/[^/]+\//, "").replace(/^\.?\//, ""));
  try { return answer(fs.readFileSync(p)); } catch { return answer(null); }
};

// a module of the repository by its path from the root
export const load = (rel) => import(pathToFileURL(path.join(ROOT, rel)).href);

// THE ASSETS ON DISK (2026-12-01), for the checks that read them as JSON without the catalogue -- one walk, not one per
// check (spot, itemcost, roof, ring, door had each their own):
//   assetKeys("architecture/village")                -> ["architecture/village/bandstand", ...] (sorted, that folder only)
//   assetKeys("architecture", { deep: true })        -> every asset under it, in its subfolders too
//   readAsset("architecture/village/bandstand")      -> its JSON (null when it does not parse)
//   assetBank("items")                               -> Map key -> JSON of every asset under it (buildItem's bank)
const ASSETS_DIR = path.join(ROOT, "assets");
export function assetKeys(sub, { deep = false } = {}) {
  const out = [], walk = (rel) => {
    for (const e of fs.readdirSync(path.join(ASSETS_DIR, rel), { withFileTypes: true }))
      if (e.isDirectory()) { if (deep) walk(`${rel}/${e.name}`); }
      else if (e.name.endsWith(".json")) out.push(`${rel}/${e.name.slice(0, -5)}`);
  };
  walk(sub.replace(/\/+$/, ""));
  return out.sort();
}
// (every architecture asset's name -- "village/pub", not "architecture/village/pub" --, all folders; `only` a test of
//  the name, `which` the command line's path words, a name holding one of them: the walk asmcheck, fitcheck,
//  overlapcheck, footcheck and ringcheck each made)
export const archNames = ({ only = null, which = [] } = {}) => assetKeys("architecture", { deep: true }).map((k) => k.slice("architecture/".length))
  .filter((b) => (!only || only.test(b)) && (!which.length || which.some((w) => b.includes(w.replace(/^architecture\//, "")))));
export const readAsset = (key) => { try { return (key.startsWith("creatures/") ? unfoldCreature : unfold)(JSON.parse(fs.readFileSync(path.join(ASSETS_DIR, key + ".json"), "utf8"))); } catch { return null; } };
export const assetBank = (sub) => new Map(assetKeys(sub, { deep: true }).map((k) => [k, readAsset(k)]).filter(([, d]) => d));
// (a check's words on its command line -- the paths it is narrowed to, its flags left out -- and the number test
//  every check of numbers asks: ringcheck, roofcheck, hiddencheck, towncheck)
export const argWords = () => process.argv.slice(2).filter((a) => !a.startsWith("-"));
export const isNum = (v) => typeof v === "number" && isFinite(v);
// (a check's own file run as the program, not imported by another -- test/asmcheck.mjs imports two checks to share
//  their assemblies)
export const isMain = (url) => !!process.argv[1] && pathToFileURL(path.resolve(process.argv[1])).href === url;
// (each part of an item built alone -- the item's own seed 1, and `params` over its own -- for its bounds {lo, hi}, or
//  null where it builds nothing: a `when` that does not hold, a part that throws; the item lent to the bank under a
//  scratch key and taken back: hiddencheck, floatcheck)
export function partBounds(buildItem, bank, mats, d, params) {
  const out = d.parts.map((p) => {
    try {
      bank.set("tmp/part-alone", { ...d, parts: [p] });
      const b = buildItem("tmp/part-alone", bank, mats, { seed: 1, params }).bounds;
      return b && b.lo.every(isNum) && b.hi.every(isNum) && b.lo[0] <= b.hi[0] ? b : null;
    } catch { return null; }
  });
  bank.delete("tmp/part-alone");
  return out;
}

// (the variants of an item a check should build, as params over its own: undefined (seed 1's own) and, for each param a
//  part's `when` names, each of its `pick` values and each value a `when` asks for (the board game's "go", its own
//  param no pick) -- or 0 and 1 for a name, a part there only where the param is true.
//  One param at a time, not their product: the water tower's brick style and its steel one, the pole with and without
//  its transformer; items.js passes)
export function itemVariants(d) {
  const keys = new Map(), asked = new Map();   // (param -> "value" | "flag": how a `when` asks for it; param -> values asked)
  for (const p of d.parts ?? []) {
    const w = p.when;
    if (w && typeof w === "object" && !Array.isArray(w)) for (const [k, v] of Object.entries(w)) {
      if (k === "guard") continue;
      keys.set(k, "value");
      for (const x of Array.isArray(v) ? v : [v]) (asked.get(k) ?? asked.set(k, []).get(k)).push(x);
    }
    else for (const n of (Array.isArray(w) ? w : w === undefined ? [] : [w])) if (typeof n === "string" && !n.includes("{")) keys.set(n, keys.get(n) ?? "flag");
  }
  const out = [undefined], seen = new Set();
  for (const [k, how] of keys) {
    const spec = d.params?.[k], vals = how === "flag" ? (Array.isArray(spec?.pick) ? spec.pick : [0, 1]) : [...(Array.isArray(spec?.pick) ? spec.pick : []), ...(asked.get(k) ?? [])];
    for (const v of vals) { const id = `${k}=${JSON.stringify(v)}`; if (!seen.has(id)) { seen.add(id); out.push({ [k]: v }); } }
  }
  return out;
}
