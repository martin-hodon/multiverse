// archtext.mjs -- buildings as text (code/js/arch/text.js reads it): JSON -> text, proving that it reads back the same.
//   node code/tools/archtext.mjs sizes [words]       every definition through the text and back; bytes before and after
//   node code/tools/archtext.mjs show name [lines]   the text of one definition
//   node code/tools/archtext.mjs write DIR [words]   the texts written under DIR
import { unfold } from "../js/arch/folded.js";
import fs from "node:fs"; import path from "node:path"; import { readArch, readData, stepped } from "../js/arch/text.js"; import { evalExpr } from "../js/base/expr.js";
const ROOT = path.join(import.meta.dirname, "../..", "assets", "architecture");
const r4 = (v) => { const r = Math.round(v * 1e4) / 1e4; return r === 0 ? 0 : r; };
const isObj = (v) => v !== null && typeof v === "object" && !Array.isArray(v), scalar = (v) => v === null || typeof v !== "object" || v instanceof Hole;
const ds = JSON.stringify;
class Hole { constructor(name, k = 1, c = 0) { this.name = name; this.k = k; this.c = c; } }
const same = (a, b) => { if (a === b) return true; if (Array.isArray(a)) return Array.isArray(b) && a.length === b.length && a.every((x, i) => same(x, b[i])); if (isObj(a) && isObj(b)) { const k = Object.keys(a); return k.length === Object.keys(b).length && k.every((x) => x in b && same(a[x], b[x])); } return typeof a === "string" && typeof b === "string" && isSum(a) && a.replace(/\s+/g, "") === b.replace(/\s+/g, ""); };
const num = (v) => { const s = String(v); return s.replace(/^(-?)0\./, "$1."); };
const NUMLIKE = /^-?(\d+\.?\d*|\.\d+)(e[+-]?\d+)?$/i;
const sums = new Map();
/** is this text an expression (then its spaces may go)? */
// (a row of heights, "-35 -35 -34", and a span of years, "1240 - today", would pass for one: a sign with a space before it and
//  none after begins the next number, and a year is no number to take another from)
function isSum(s) { if (sums.has(s)) return sums.get(s); let ok = /[-+*/()]/.test(s) && !/[^\w .+*/(),-]/.test(s) && !/[\w.)] +[-+][\w.(]/.test(s) && !/[\w.)] +[\w.(]/.test(s) && !/^-?\d+ - (-?\d+|today)$/.test(s); if (ok) try { evalExpr(s, new Proxy({}, { has: (_, k) => typeof k === "string", get: (_, k) => typeof k === "string" ? 1 : undefined })); } catch { ok = false; } if (ok && / - /.test(s) && !/[*/()+\d]/.test(s)) ok = !/ \w+ \w/.test(s); sums.set(s, ok); return ok; }
function word(v) {
  if (v instanceof Hole) return v.k === 1 ? v.c === 0 ? "$" + v.name : `$${v.name}${v.c > 0 ? "+" : "-"}${num(Math.abs(v.c))}` : `${num(v.c)}-$${v.name}`;
  if (typeof v === "number") return num(v); if (v === true) return "yes"; if (v === false) return "no"; if (v === null) return "null";
  if (isSum(v)) { const s = v.replace(/\s+/g, ""); if (!NUMLIKE.test(s) && !s.includes("..")) return s; }
  return /^[A-Za-z_][\w.-]*(\/[\w.-]+)*$/.test(v) && !/^(yes|no|null|to|in|by|shifted|standing|upright)$/.test(v) && !v.includes("..") ? v : ds(v);
}
const lerp = (a, b, t) => typeof a === "number" ? (a === b ? a : r4(a + (b - a) * t)) : Array.isArray(a) ? a.map((x, i) => lerp(x, b[i], t)) : a;
const shape = (v) => typeof v === "number" ? "n" : Array.isArray(v) ? `[${v.map(shape)}]` : v instanceof Hole ? null : ds(v);
/** how many items from i make one even run */
function runAt(L, i, sh) {
  if (i + 2 >= L.length || !Array.isArray(L[i]) && typeof L[i] !== "number" || sh[i] !== sh[i + 1] || sh[i] !== sh[i + 2]) return 1;
  const flat = (v) => typeof v === "number" ? [v] : Array.isArray(v) ? v.flatMap(flat) : [], a = flat(L[i]), b = flat(L[i + 1]);
  let n = 2; for (; i + n < L.length && sh[i + n] === sh[i]; n++) { const e = flat(L[i + n]); if (!a.every((x, k) => Math.abs(x + (b[k] - x) * n - e[k]) < 1e-4 * (n + 2))) break; }
  for (; n > 2; n--) { let ok = true; for (let k = 0; ok && k < n; k++) ok = ds(lerp(L[i], L[i + n - 1], k / (n - 1))) === ds(L[i + k]); if (ok) return n; }
  return 1;
}
/** how many tuples from i go on by one step, to the millimetre: {n, a, d} */
function stepAt(L, i) {
  const q = Array.isArray(L[i]) ? L[i] : [L[i]], at = (k) => Array.isArray(L[k]) ? L[k] : [L[k]], w = q.length;
  if (i + 3 > L.length || !q.length || !q.every((x) => typeof x === "number" && Math.abs(x * 1e3 - Math.round(x * 1e3)) < 1e-6)) return null;
  const fits = (k) => { const e = L[k]; return Array.isArray(e) === Array.isArray(L[i]) && at(k).length === w && at(k).every((x) => typeof x === "number"); };
  const J = [0, 1, -1, 2, -2, 3, -3, 4, -4]; let cand = q.map(() => J.map((j) => [j, -Infinity, Infinity])), n = 1;
  for (; i + n < L.length && fits(i + n); n++) {
    const e = at(i + n), next = cand.map((cs, c) => cs.map(([j, lo, hi]) => { const a = q[c] + j * 1e-4; return [j, Math.max(lo, (e[c] - 4.99e-4 - a) / n), Math.min(hi, (e[c] + 4.99e-4 - a) / n)]; }).filter((x) => x[1] <= x[2]));
    if (next.some((c) => !c.length)) break; cand = next;
  }
  if (n < 3) return null;
  const pick = cand.map((cs, c) => { let best = null; for (const [j, lo, hi] of cs) for (let dg = 0; dg < 9; dg++) { const m = 10 ** dg, d = Math.ceil(lo * m - 1e-9) / m; if (d <= hi && d >= lo - 1e-12) { const cost = dg + (j ? 4 : 0); if (!best || cost < best.cost) best = { cost, a: Math.round((q[c] + j * 1e-4) * 1e4) / 1e4, d: d === 0 ? 0 : d }; break; } } return best; });
  if (pick.some((x) => !x)) return null;
  const arr = Array.isArray(L[i]), a = arr ? pick.map((x) => x.a) : pick[0].a, d = arr ? pick.map((x) => x.d) : pick[0].d;
  for (let k = 0; k < n; k++) if (ds(stepped(a, d, k)) !== ds(L[i + k])) { n = k; break; }
  return n > 2 && !/e/.test(ds(d)) ? { n, a, d } : null;
}
/** a list of numbers that is one solid's again and again, each time further on: [length of the one, the shift] */
function shiftOf(F) {
  if (F.length < 24 || !F.every(Number.isInteger)) return null;
  for (let m = 3; m <= F.length / 2; m += 3) { const d = F[m] - F[0]; if (d <= 0 || F.length % m) continue; let ok = true; for (let i = m; ok && i < F.length; i++) ok = F[i] - F[i - m] === d; if (ok) return [m, d]; }
  return null;
}
/** x,y,z after x,y,z: the outlines that stand upright in it said by their outline and heights */
function upright(V) {
  if (V.length < 24 || V.length % 3 || !V.every((x) => typeof x === "number")) return null;
  const N = V.length / 3, out = []; let i = 0, plain = [], any = 0; const X = (k) => V[3 * k], Y = (k) => V[3 * k + 1], Z = (k) => V[3 * k + 2], flush = () => { if (plain.length) out.push(plain.map(num).join(" ")); plain = []; };
  while (i < N) {
    let r = 1; while (i + r < N && Y(i + r) === Y(i)) r++;
    let best = 0, size = 0;
    for (let q = r; q >= 3; q--) { let h = 1; for (;; h++) { let ok = i + (h + 1) * q <= N; for (let k = 0; ok && k < q; k++) { const m = i + h * q + k; ok = X(m) === X(i + k) && Z(m) === Z(i + k) && Y(m) === Y(i + h * q); } if (!ok) break; } if (h > 1 && h * q > size) { best = q; size = h * q; } }
    if (!best) { plain.push(X(i), Y(i), Z(i)); i++; continue; }
    flush(); any += size; const ys = Array.from({ length: size / best }, (_, h) => num(Y(i + h * best))); out.push(`standing ${ys.join(",")} ${Array.from({ length: best }, (_, k) => num(X(i + k)) + "," + num(Z(i + k))).join(">")}`); i += size;
  }
  flush(); return any * 3 > N ? `[${out.join(" ")}]` : null;
}
const alts = (vals) => { if (vals.length > 2 && vals.every((v) => typeof v === "number")) { const s = vals.map((_, k) => lerp(vals[0], vals.at(-1), k / (vals.length - 1))); if (ds(s) === ds(vals) && !/e/.test(vals.join())) { const t = `${num(vals[0])}..${num(vals.at(-1))}/${vals.length}`, u = vals.map(word).join("|"); return t.length < u.length ? t : u; } } return vals.map(word).join("|"); };
/** how many tuples from i are one product of alternatives, and its text */
function productAt(L, i) {
  const w = L[i].length; let best = null;
  for (let n = 2, cols = L[i].map((v) => [word(v)]), raw = L[i].map((v) => [v]); i + n <= L.length && n <= 600; n++) {
    const q = L[i + n - 1]; if (!Array.isArray(q) || q.length !== w || !q.every(scalar)) break;
    q.forEach((v, k) => { const s = word(v); if (!cols[k].includes(s)) { cols[k].push(s); raw[k].push(v); } });
    if (cols.reduce((a, c) => a * c.length, 1) !== n) { if (n > 24 && cols.reduce((a, c) => a * c.length, 1) > 4 * n) break; continue; }
    let ok = true; for (let m = 0; ok && m < n; m++) { let r = m; for (let k = w - 1; ok && k >= 0; k--) { ok = word(L[i + m][k]) === cols[k][r % cols[k].length]; r = Math.floor(r / cols[k].length); } }
    if (ok) best = { n, text: raw.map(alts).join(",") };
  }
  return best;
}
const RAW = new Set(["verts", "faces", "heights", "colors", "normals"]);
class Writer {
  constructor() { this.count = new Map(); this.lets = new Map(); this.used = new Map(); this.names = new Set(); this.tick = false; }
  key(k) { return /^[\w:.-]+$/.test(k) ? k : ds(k); }
  /** a value that is said more than once in the building gets a name */
  share(v, key) {
    if (!this.on) return null; const id = ds(v); if (id.length < 34 || id.includes('"k":') && hasHole(v)) return null;
    if (!this.lets.has(id)) { if ((this.count.get(id) ?? 0) < 2) return null; this.lets.set(id, { v, name: this.name(v, key), n: 0 }); }
    const l = this.lets.get(id); l.n++; return "$" + l.name;
  }
  name(v, key) { const id = ds(v), of = this.owners?.get(id), own = of?.size === 1 ? [...of][0].replace(/\W/g, "_").toLowerCase() : ""; let b = isObj(v) && "sill" in v ? (v.sill === 0 && v.glass === false ? "door" : "window") : { head: "arch", points: "outline", openings: "openings", at: "places" }[key] ?? key.replace(/\W/g, "_"); if (/^\d/.test(b) || b === "faces" || /^(in|out)/.test(b)) b = "face"; if (own && /^[a-z]\w{2,}$/.test(own)) b = own + "_" + b; if (this.reserved?.has(b)) b += "_";
    if (isObj(v) && "sill" in v) {   // (an opening by its shape, and where that is not enough by its size in centimetres: round_window_220x600)
      const h = v.head?.profile ?? v.head, cm = (x) => Math.round(x * 100); if (typeof h === "string" && /^[a-z]\w*$/.test(h)) b = (h === "semicircular" ? "round" : h) + "_" + b;
      if (this.names.has(b) && typeof v.width === "number" && typeof v.springing === "number" && typeof v.sill === "number") b += `_${cm(v.width)}x${cm(v.springing - v.sill)}`;
    }
    let n = b, k = 1; while (this.names.has(n)) n = b + ++k; this.names.add(n); return n; }
  value(v, key) {
    if (scalar(v)) return (key === "head" || key === "foot") && typeof v === "string" ? ds(v) : word(v);
    if ((key === "head" || key === "foot") && isObj(v) && typeof v.profile === "string" && /^[a-z]+$/.test(v.profile) && Object.keys(v).length === 1) return v.profile;
    if (this.data && RAW.has(key) && Array.isArray(v)) {                 // sculpture, ground: numbers nobody reads stand beside the text
      const id = ds(v); if (this.data.has(id)) return "@" + this.data.get(id).name;
      const on = this.on; this.on = false; const t = this.plain(v, key); this.on = on; if (t.length > 600 && !hasHole(v)) { const base = (this.part || "shape").replace(/\W+/g, "_") + "_" + key; let n = base, k = 1; while (this.dataNames.has(n)) n = base + ++k; this.dataNames.add(n); this.data.set(id, { name: n, text: t }); return "@" + n; }
    }
    const s = this.share(v, key); return s ?? this.plain(v, key);
  }
  plain(v, key) {
    if (Array.isArray(v)) return this.list(v, key);
    return `{${this.fields(v)}}`;
  }
  fields(o, skip = []) {
    const out = [], by = new Map();
    for (const k of Object.keys(o)) { if (skip.includes(k)) continue; const t = this.value(o[k], k); if (typeof o[k] === "object" && o[k] !== null && !(o[k] instanceof Hole) && by.has(t) && !k.includes("|")) out[by.get(t)][0] += "|" + this.key(k); else { by.set(t, out.length); out.push([this.key(k), t]); } }
    return out.map((e) => e.join(" ")).join(" ");
  }
  list(L, key) {
    if (!L.length) return "[]"; const tup = (t) => t.map(word).join(",") + (t.length === 1 ? "," : "");
    const flat = L.every(scalar), items = [];
    if (flat && L.length >= 24) { const sh = shiftOf(L); if (sh) return `[[${L.slice(0, sh[0]).join(" ")}] shifted ${sh[1]} in ${L.length / sh[0]}]`; const up = key === "verts" || /^\w*verts\d*$/.test(key ?? "") ? upright(L) : null; if (up) { const t = tup(L); return t.length <= up.length ? t : up; } } const sh = L.map((x) => scalar(x) && typeof x !== "number" ? null : isObj(x) ? null : hasHole(x) ? null : shape(x));
    let i = 0, patterned = false; const up = (x) => Array.isArray(x) && x.length === 6 && x.every((v) => typeof v === "number") && x[0] === x[3] && x[2] === x[5];
    while (i < L.length) {
      const x = L[i];
      if (up(x)) { let n = 1; while (i + n < L.length && up(L[i + n]) && L[i + n][1] === x[1] && L[i + n][4] === x[4]) n++;
        if (n > 2) { const p = L.slice(i, i + n).map((l) => [l[0], l[2]]), t = this.list(p, "at"); items.push(`upright ${num(x[1])},${num(x[4])} ${t[0] === "[" ? t : `[${t}]`}`); i += n; patterned = true; continue; } }
      if (isObj(x) && !(x instanceof Hole) && typeof x.at === "number") {          // openings alike but for their place
        const { at, ...rest } = x, id = ds(rest); let n = 1; while (i + n < L.length && isObj(L[i + n]) && typeof L[i + n].at === "number" && ds((({ at, ...r }) => r)(L[i + n])) === id) n++;
        const name = this.share(rest, key), a = alts(L.slice(i, i + n).map((o) => o.at)); items.push(name ? `${name}{at ${a}}` : `{at ${a} ${this.fields(rest)}}`); i += n; patterned = true; continue;
      }
      const r = sh[i] ? runAt(L, i, sh) : 1, p = Array.isArray(x) && x.length && x.every(scalar) ? productAt(L, i) : null;
      const st = (Array.isArray(x) ? x.length && x.every((y) => typeof y === "number") : typeof x === "number" && !flat) ? stepAt(L, i) : null, ways = [];
      if (st) ways.push([st.n, `${this.item(st.a)} by ${this.item(st.d)} in ${st.n}`]);
      if (r > 2) ways.push([r, `${this.item(x)} to ${this.item(L[i + r - 1])} in ${r}`]);
      if (p) ways.push([p.n, p.text]);
      ways.sort((a, b) => a[1].length / a[0] - b[1].length / b[0]);
      if (ways.length && (ways[0][1] === p?.text || r > 2 && ways[0][0] === r || ways[0][1].length < L.slice(i, i + ways[0][0]).map((y) => this.item(y)).join(" ").length)) { items.push(ways[0][1]); i += ways[0][0]; patterned = true; continue; }
      items.push(this.item(x)); i++;
    }
    const long = items.length === 1 && patterned && key === "at" && !/ (to|by) |^\$|^\{/.test(items[0]) ? items[0] : `[${items.join(" ")}]`;
    if (flat) { const t = tup(L); return t.length <= long.length ? t : long; }
    if (key !== "at" && L.length > 1 && L.every((t) => Array.isArray(t) && t.length && t.every(scalar))) { const t = L.map(tup).join(">"); return t.length <= long.length ? t : long; }
    return long;
  }
  item(x) { return scalar(x) ? word(x) : isObj(x) ? this.value(x, "item") : x.length && x.every(scalar) ? x.map(word).join(",") + (x.length === 1 ? "," : "") : x.length > 1 && x.every((t) => Array.isArray(t) && t.length && t.every(scalar)) ? x.map((t) => t.map(word).join(",") + (t.length === 1 ? "," : "")).join(">") : this.list(x, ""); }
}
const prose = (s) => s.replace(/\\/g, "\\\\").replace(/\n/g, "\\n");
const hasHole = (v) => v instanceof Hole || (v !== null && typeof v === "object" && Object.values(v).some(hasHole));
const wrap = (s, ind) => { const out = []; let line = "", d = 0; for (const w of s.match(/(?:"(?:\\.|[^"\\])*"|\S)+/g) ?? []) { if (line && line.length + w.length > 150 - ind.length) { out.push(line); line = w; } else line += (line ? " " : "") + w; } if (line) out.push(line); return out.map((l, i) => ind + (i ? "  " : "") + l).join("\n"); };

// ---- parts said once for several ----------------------------------------------------------------------------------------
const leaves = (v, out) => { if (scalar(v)) out.push(v); else for (const k of Object.keys(v)) leaves(v[k], out); return out; };
const skel = (v) => scalar(v) ? typeof v === "number" ? "#" : typeof v === "string" ? "s" : ds(v) : Array.isArray(v) ? `[${v.map(skel)}]` : `{${Object.keys(v).map((k) => k + ":" + (k === "type" ? v[k] : k === "_about" ? ds(v[k]) : skel(v[k])))}}`;
const fill = (v, next) => scalar(v) ? next(v) : Array.isArray(v) ? v.map((x) => fill(x, next)) : Object.fromEntries(Object.keys(v).map((k) => [k, fill(v[k], next)]));
function fold(items) {      // items: {name, def, aside}; -> the same, or {names, rows, body: items}
  const sk = items.map((p) => p.sk ??= `${p.aside}|${p.name.split(" ").length}|${skel(p.def)}`), size = items.map((p) => ds(p.def).length * .8 + p.name.length + 8), out = [];
  let i = 0;
  while (i < items.length) {
    let best = null;
    for (let p = 1; p <= 24 && i + 2 * p <= items.length; p++) {
      if (sk[i] !== sk[i + p]) continue; let n = p; while (i + n < items.length && sk[i + n] === sk[i + n - p]) n++;
      const r = Math.floor(n / p); if (r < 2) continue;
      const cols = Array.from({ length: r }, (_, k) => items.slice(i + k * p, i + (k + 1) * p).flatMap((q) => [...q.name.split(" ").map((w) => /^-?(0|[1-9]\d*)$/.test(w) ? +w : w), ...leaves(q.def, [])]));
      let mixed = false; const vars = [], holes = cols[0].map((v, c) => {
        const col = cols.map((row) => row[c]); if (col.every((x) => x === v)) return null; if (col.some((x) => typeof x !== typeof v || x === null)) { mixed = true; return null; }
        for (const [k, o] of vars.entries()) { if (col.every((x, q) => x === o[q])) return new Hole(k);
          if (typeof v === "number" && typeof o[0] === "number") for (const s of [1, -1]) { const d = r4(v - s * o[0]); if (col.every((x, q) => r4(s * o[q] + d) === x) && (s === 1 || d !== 0 || true)) return new Hole(k, s, d); } }
        vars.push(col); return new Hole(vars.length - 1);
      });
      if (mixed || vars.length > 9) continue;
      const rows = cols.map((_, q) => vars.map((v) => v[q])), all = size.slice(i, i + r * p).reduce((a, b) => a + b, 0), cost = size.slice(i, i + p).reduce((a, b) => a + b, 0) + ds(rows).length + 20, save = all - cost;
      if (save > 40 && (!best || save > best.save)) best = { save, p, r, holes, rows, vars };
    }
    if (!best) { out.push(items[i++]); continue; }
    const { p, r, holes, rows, vars } = best; let h = 0; const names = "nabcdefghjklmq".split("").slice(0, vars.length), hole = (v) => { const x = holes[h++]; return x ? new Hole(names[x.name], x.k, x.c) : v; };
    const body = items.slice(i, i + p).map((q) => ({ aside: q.aside, name: q.name.split(" ").map((w) => { const v = hole(w); return v instanceof Hole ? v : w; }), def: fill(q.def, hole) }));
    out.push({ names, rows, body }); i += p * r;
  }
  return out;
}
/** the text; `beside`: a map to be filled with the raw numbers that are to stand beside it */
export function writeArch(doc, beside = null) {
  const { name, _about, params, build, parts, ...rest } = doc, W = Object.assign(new Writer(), { data: beside, dataNames: new Set() }), plainBuild = build.every((x) => typeof x === "string") && new Set(build).size === build.length;
  const order = plainBuild ? [...build, ...Object.keys(parts).filter((p) => !build.includes(p))] : Object.keys(parts), listed = new Set(plainBuild ? build : order);
  // (a hole in a part's name must be a word of its own, so one with a sum is not foldable: checked on reading back)
  const items = fold(order.map((n) => ({ name: n, def: parts[n], aside: !listed.has(n) })));
  const all = items.flatMap((x) => x.body ?? [x]);
  const seen = (v) => { if (scalar(v)) return; const id = ds(v); if (id.length >= 34) { W.count.set(id, (W.count.get(id) ?? 0) + 1); if (W.count.get(id) > 1) return; } for (const x of Object.values(v)) { if (Array.isArray(v) && isObj(x) && !(x instanceof Hole) && typeof x.at === "number") { const { at, ...r } = x; seen(r); } else seen(x); } };
  for (const p of all) for (const k of Object.keys(p.def)) seen(p.def[k]);
  W.owners = new Map(); const own = (v, w) => { if (scalar(v)) return; const id = ds(v); if (id.length >= 34) { if (!W.owners.has(id)) W.owners.set(id, new Set()); W.owners.get(id).add(w); } for (const x of Object.values(v)) { if (isObj(x) && !(x instanceof Hole) && typeof x.at === "number") { const { at, ...r } = x; own(r, w); } own(x, w); } };
  for (const p of all) { const w = (Array.isArray(p.name) ? p.name : p.name.split(" ")).find((x) => typeof x === "string" && x) ?? ""; for (const k of Object.keys(p.def)) own(p.def[k], w); }
  W.reserved = new Set("nabcdefghjklmq".split("")); W.on = true;
  const line = (p, ind) => {
    const nm = Array.isArray(p.name) ? p.name.map((w) => w instanceof Hole ? word(w) : w).join(" ") : p.name, { type, _about, ...d } = p.def; if (_about === null) d._about = null; const keys = Object.keys(d).sort((a, b) => (a === "at") - (b === "at")), o = Object.fromEntries(keys.map((k) => [k, d[k]]));
    W.part = nm.replace(/\$/g, ""); const s = wrap(`${p.aside ? "aside" : "part"} ${nm} : ${type ?? "-"} ${W.fields(o)}`, ind); return s + (typeof _about !== "string" ? "" : `\n${ind}  about ${prose(_about)}`);
  };
  const body = () => items.map((x) => x.body ? wrap(`for ${x.names.join(" ")} in ${(x.names.length === 1 ? ((t) => t[0] === "[" ? t.slice(1, -1) : t.replace(/,/g, " "))(W.list(x.rows.map((r) => r[0]), "rows")) : ((t) => t[0] === "[" ? t.slice(1, -1) : t.replace(/>/g, " "))(W.list(x.rows, "at")))}`, "") + "\n" + x.body.map((p) => line(p, "  ")).join("\n") : line(x, "")).join("\n");
  const clear = () => { W.lets.clear(); W.names.clear(); W.data?.clear(); W.dataNames.clear(); };
  // (a name is worth its line only where it makes the text shorter: written out, what is dearer named goes back in its places)
  let text, lets;
  for (let pass = 0; ; pass++) {
    clear(); text = body(); lets = []; const done = new Map();
    for (let more = true; more;) { more = false; for (const [id, l] of [...W.lets]) if (!done.has(id)) { const t = W.plain(l.v, l.name); done.set(id, t); more = true; lets.push([l.name, wrap(`let ${l.name} ${t}`, "")]); } }
    let cut = 0; for (const [id, l] of W.lets) { const t = done.get(id).length, nm = l.name.length; if (l.n < 2 || t + nm + 6 + l.n * (nm + 1) >= l.n * t) { W.count.set(id, 1); cut++; } }
    if (!cut || pass > 7) break;
  }
  const at = new Map(lets.map((l) => [l[0], l])), sorted = [], put = (l) => { if (l.out) return; l.out = 1; for (const m of l[1].matchAll(/\$(\w+)/g)) if (at.has(m[1])) put(at.get(m[1])); sorted.push(l[1]); }; lets.forEach(put);
  const head = [`building ${ds(name)}`, ...(typeof _about === "string" ? [`about ${prose(_about)}`] : []), wrap("params " + `{${new Writer().fields(params)}}`, ""), ...Object.entries(rest).map(([k, v]) => wrap(`${k} ${new Writer().value(v, k)}`, ""))]; if (!plainBuild) head.push(wrap("build " + new Writer().list(build, "build"), ""));
  return [...head, "", ...sorted, "", text, ""].join("\n");
}
const files = (words) => fs.readdirSync(ROOT, { recursive: true }).filter((f) => f.endsWith(".json") && f !== "furnishing.json" && (!words.length || words.some((w) => f.includes(w)))).sort();
const [, , cmd, ...args] = process.argv[1]?.endsWith("archtext.mjs") ? process.argv : [];   // (nothing to do when another script imports it)
const diff = (a, b, p = "") => { if (same(a, b)) return null; if (a && b && typeof a === "object" && typeof b === "object") for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) { const d = same(a[k], b[k]) ? null : diff(a[k], b[k], p + "/" + k); if (d) return d; } return `${p}: ${ds(a)?.slice(0, 160)} <> ${ds(b)?.slice(0, 160)}`; };
if (cmd === "sizes" || cmd === "write") {
  const words = cmd === "write" ? args.slice(1) : args; let A = 0, B = 0, C = 0, E = 0, bad = 0; const big = [];
  for (const f of files(words)) {
    const raw = fs.readFileSync(path.join(ROOT, f), "utf8"), doc = unfold(JSON.parse(raw)); let t, beside = "";
    try { const D = new Map(); t = writeArch(doc, D); beside = [...D.values()].map((d) => `${d.name} ${d.text.replace(/\s*\n\s*/g, " ")}`).join("\n"); const back = readArch(t, readData(beside)), d = diff(doc, back); if (d) throw new Error("reads back otherwise: " + d); } catch (e) { bad++; if (bad < 16) console.log(f, e.message.slice(0, 400)); if (!t) continue; }
    A += raw.length; B += ds(doc).length; C += t.length; E += beside.length; big.push([t.length, raw.length, f]); if (cmd === "write") { const o = path.join(args[0], f.replace(".json", ".arch")); fs.mkdirSync(path.dirname(o), { recursive: true }); fs.writeFileSync(o, t); if (beside) fs.writeFileSync(o.replace(/\.arch$/, ".data"), beside + "\n"); }
  }
  console.log(`${big.length} buildings: ${(A / 1e6).toFixed(1)} MB as JSON (${(B / 1e6).toFixed(1)} without its white space) -> ${(C / 1e6).toFixed(2)} MB of text + ${(E / 1e6).toFixed(2)} MB of numbers beside; ${bad} do not read back the same`);
  if (args.length < 2) for (const [c, a, f] of big.sort((x, y) => y[0] - x[0]).slice(0, 12)) console.log(`  ${(c / 1e3).toFixed(0)}k of ${(a / 1e3).toFixed(0)}k ${f}`);
}
if (cmd === "show") { const f = files([args[0]])[0]; console.log(writeArch(unfold(JSON.parse(fs.readFileSync(path.join(ROOT, f), "utf8"))), new Map()).split("\n").slice(0, +(args[1] ?? 80)).join("\n")); }
