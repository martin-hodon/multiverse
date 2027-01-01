// THE NUMBER THAT IS WRITTEN AS A SUM. Every definition in this project -- a building's (assets/architecture), a
// creature's (assets/creatures) -- may write any number as an EXPRESSION over the definition's own params:
// "rOuter - wallT", "0.65 * s", "spring + openW * 0.5". That is what lets one definition stand on another:
// the lower one says what it is in terms of names, the higher one says what those names are.
//
// No eval and no library: names, numbers, + - * / and brackets, and a few functions -- min(a, b, ...), max(...),
// floor(a), ceil(a), round(a), abs(a), atan2(y, x), sin, cos, sqrt, rnd(...) (a seeded draw: below) -- for a count that must follow the detail level but stay within what the shape
// allows. A name may itself hold an expression (params are resolved as they are reached), so a param may be
// written in terms of another.
const FNS = { min: Math.min, max: Math.max, floor: Math.floor, ceil: Math.ceil, round: Math.round, atan2: Math.atan2, abs: Math.abs, sin: Math.sin, cos: Math.cos, sqrt: Math.sqrt };
// A SEEDED DRAW (2026-11-22): rnd(a, b, ...) is a number in [0, 1) hashed from its arguments and the seed the params
// carry under SEED (items.js: the item's seed) -- the same arguments, the same number, on every run and machine (an
// integer hash, no Math.random). Each copy of an `each` run draws its own by its index: "0.02 + 0.025 * rnd(i, 1)";
// two parts asking with the same arguments get the same number (a book's width, where its neighbour starts).
// (arguments are taken to a millionth, so i_t draws as well as i; without a SEED the seed is 0)
export const SEED = Symbol("seed");
export function rnd(seed, args) {
  let h = Math.imul((seed | 0) ^ 0x2545f491, 0x9e3779b1);
  for (const a of args) {
    h = Math.imul(h ^ Math.round(a * 1e6), 0x85ebca6b); h ^= h >>> 13;
    h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16;
  }
  h = Math.imul(h ^ h >>> 15, 0x2c1b3c6d); h ^= h >>> 12;
  return (h >>> 0) / 4294967296;
}
// AN EXPRESSION IS READ ONCE (2026-12-29): its text becomes a function of the params, kept by the text -- the catalogue asks
// for the same few thousand again and again. A text that cannot be read keeps its error the same way.
function compile(src) {
  let i = 0;
  const ws = () => { while (src[i] === " ") i++; };
  const close = () => { if (src[i] !== ")") throw new Error(`missing ) in "${src}"`); i++; };
  const num = () => {
    ws();
    if (src[i] === "(") { i++; const f = sum(); ws(); close(); return f; }
    if (src[i] === "-") { i++; const f = num(); return (p) => -f(p); }
    const tok = /[A-Za-z0-9_.]*/y; tok.lastIndex = i;
    const name = tok.exec(src)[0];
    if (name === "") throw new Error(`cannot read "${src}" at ${i}`);
    i += name.length;
    if (/^[0-9.]+$/.test(name)) { const v = parseFloat(name); return () => v; }
    ws();
    if (src[i] === "(" && (name in FNS || name === "rnd")) {
      i++; const args = [sum()];
      for (ws(); src[i] === ","; ws()) { i++; args.push(sum()); }
      close();
      const f = FNS[name], at = (p) => args.map((a) => a(p));
      return name === "rnd" ? (p) => rnd(p[SEED] ?? 0, at(p)) : (p) => f(...at(p));
    }
    return (p) => { if (!(name in p)) throw new Error(`"${name}" is not a parameter (in "${src}")`); return evalNum(p[name], p); };
  };
  const prod = () => { let f = num(); for (ws(); src[i] === "*" || src[i] === "/"; ws()) { const op = src[i++], a = f, b = num(); f = op === "*" ? (p) => a(p) * b(p) : (p) => a(p) / b(p); } return f; };
  const sum = () => { let f = prod(); for (ws(); src[i] === "+" || src[i] === "-"; ws()) { const op = src[i++], a = f, b = prod(); f = op === "+" ? (p) => a(p) + b(p) : (p) => a(p) - b(p); } return f; };
  const f = sum();
  ws();
  if (i < src.length) throw new Error(`cannot read "${src}" from ${i}`);
  return f;
}
const read = new Map();
export function evalExpr(src, params) {
  let f = read.get(src);
  if (!f) { try { f = compile(src); } catch (e) { f = () => { throw e; }; } read.set(src, f); }
  return f(params);
}
export const evalNum = (v, params) => (typeof v === "number" ? v : evalExpr(String(v), params));
// A PARAMETER MAY BE A WORD, not only a number: "pointed" for the arch profile a whole building is drawn
// with, "slit" for a cat's pupil. Anything that does not read as an expression is kept as it stands, and only
// the places that expect a word ever look at it.
// A NAME may stand for a word as it does for a number: a component's `stone` given "bronze" by the building using it.
const WORD = /^[A-Za-z_]\w*$/;
export const evalValue = (v, params) => {
  if (typeof v === "string" && WORD.test(v) && !(v in params)) return v;   // (a word: most of what is asked)
  try { return evalNum(v, params); } catch (e) {
    if (typeof v !== "string") throw e;
    return WORD.test(v) && v in params && params[v] !== v ? evalValue(params[v], params) : v; } };
// ...and a whole structure of them: arrays and objects of expressions, resolved in place. `keep` names the
// keys whose values are NOT numbers to be resolved (an id, a pattern, a colour): they are copied as they are.
export function evalDeep(v, params, keep = () => false) {
  if (Array.isArray(v)) return v.map((x) => evalDeep(x, params, keep));
  if (v && typeof v === "object") {
    const out = {};
    for (const k of Object.keys(v)) out[k] = keep(k) ? v[k] : evalDeep(v[k], params, keep);
    return out;
  }
  return evalValue(v, params);
}
