// A BUILDING AS TEXT (docs/arch-text.md). The definitions under assets/architecture were JSON, every placement written
// out; this is the same definition said shortly, and read back to exactly the same object.
//
//   building "Melk Abbey"
//   about the abbey on its rock ...
//   let window {width 1.4 sill 1.6 springing 3.6 head {profile semicircular}}      a shared value: $window, $window{sill 0}
//   part library floor : prism height .3 plan {points 0,0>8,0>8,5>0,5}             key value key value ...
//     at -5|5,0,3|6|9,0                                                            every combination: six placements
//     about what it is
//   part post : box at [0,0,0,0 to 0,0,30,0 in 11]                                 eleven, evenly
//   for n y in 1,5 2,8 3,11                                                        parts said once for several
//     part floor $n : box width 9 length 4 height .3 at [0,$y,0,0]
//
// A value: a number; a word or an expression without spaces (w/2+t); "any text"; yes, no, null; 1,2,3 (one alone: 1,);
// points 0,0>4,0>4,3; [a list]; {key value ...}; $shared. a|b in it stands for each in turn, 0..12/5 for five even steps.
import { evalExpr } from "../base/expr.js";
const r4 = (v) => { const r = Math.round(v * 1e4) / 1e4; return r === 0 ? 0 : r; };
const NUM = /^-?(\d+\.?\d*|\.\d+)(e[+-]?\d+)?$/i;
const isObj = (v) => v !== null && typeof v === "object" && !Array.isArray(v);
const lerp = (a, b, t) => Array.isArray(a) ? a.map((x, i) => lerp(x, b[i], t)) : isObj(a) ? Object.fromEntries(Object.keys(a).map((k) => [k, lerp(a[k], b[k], t)])) : typeof a === "number" ? (a === b ? a : r4(a + (b - a) * t)) : a;
const r3 = (v) => { const r = Math.round(v * 1e3) / 1e3; return r === 0 ? 0 : r; };
/** a, a+d, a+2d ... to whole millimetres */
export const stepped = (a, d, k) => Array.isArray(a) ? a.map((x, i) => typeof x === "number" ? r3(x + d[i] * k) : x) : r3(a + d * k);
class Several extends Array {}                                   // what an a|b stands for: spread into the list it is in
const several = (list) => { const s = new Several(); for (const x of list) s.push(x); return s; };

// ---- reading -----------------------------------------------------------------------------------------------------------
/** the tokens of a text: marks [ ] { }, and atoms (quotes and round brackets keep theirs together) */
function tokens(s) {
  const out = []; let i = 0;
  while (i < s.length) {
    const c = s[i];
    if (c === " " || c === "\n" || c === "\t") { i++; continue; }
    if ("[]{}".includes(c)) { out.push(c); i++; continue; }
    let j = i, depth = 0;
    for (; j < s.length; j++) {
      const d = s[j];
      if (d === '"') { for (j++; j < s.length && s[j] !== '"'; j++) if (s[j] === "\\") j++; if (j >= s.length) throw new Error("a quote is not closed: " + s.slice(i, i + 40)); }
      else if (d === "(") depth++; else if (d === ")") depth--;
      else if (depth <= 0 && (d === " " || d === "\n" || "[]{}".includes(d))) break;
    }
    out.push(s.slice(i, j)); if (s[j] === "{" && s[i] === "$") out.push("+"); i = j;       // $shared{...}: with changes
  }
  return out;
}
const split = (s, ch) => { if (!s.includes(ch)) return [s]; if (!/[("]/.test(s)) return s.split(ch); const out = []; let d = 0, q = false, from = 0; for (let i = 0; i < s.length; i++) { const c = s[i]; if (q) { if (c === "\\") i++; else if (c === '"') q = false; } else if (c === '"') q = true; else if (c === "(") d++; else if (c === ")") d--; else if (c === ch && !d) { out.push(s.slice(from, i)); from = i + 1; } } out.push(s.slice(from)); return out; };
const product = (lists) => lists.every((l) => l.length === 1) ? [lists.map((l) => l[0])] : lists.reduce((acc, l) => acc.flatMap((a) => l.map((x) => [...a, x])), [[]]);

class Reader {
  constructor(text, vars) { this.t = tokens(text); this.i = 0; this.vars = vars; }
  shared(name) { if (!(name in this.vars)) throw new Error(`$${name} is not given`); return structuredClone(this.vars[name]); }
  /** one plain thing: a list of what it may be */
  one(s) {
    const c0 = s.charCodeAt(0); if ((c0 < 58 && c0 > 44) && NUM.test(s)) return [Number(s)];        // (by far the most: a plain number)
    const alts = split(s, "|"); if (alts.length > 1) return alts.flatMap((a) => this.one(a));
    if (NUM.test(s)) return [Number(s)];
    if (s[0] === "@") { const d = this.vars["@"]; if (!d || !(s.slice(1) in d)) throw new Error(`${s} is not in the data beside this text`); return [d[s.slice(1)]]; }
    if (s[0] === '"') return [JSON.parse(s).replace(/\$(\w+)/g, (all, n) => n in this.vars ? this.vars[n] : all)];
    if (s === "yes") return [true]; if (s === "no") return [false]; if (s === "null") return [null];
    if (/^\$\w+$/.test(s)) return [this.shared(s.slice(1))];
    const m = /^(-?[\d.]+?)\.\.(-?[\d.]+)\/(\d+)$/.exec(s); if (m) { const a = +m[1], b = +m[2], n = +m[3]; return Array.from({ length: n }, (_, i) => r4(a + (b - a) * (i / (n - 1)))); }
    if (!s.includes("$")) return [s];
    const w = s.replace(/\$(\w+)/g, (_, n) => { const v = this.shared(n); return v < 0 ? `(0${v})` : v; });        // $y+3.2: a sum with a shared number
    return [/^[-\d.+*/() ]+$/.test(w) ? r4(evalExpr(w, {})) : w];
  }
  tuple(s) { const parts = split(s, ","); if (parts.length === 1) return this.one(s); if (parts.at(-1) === "") parts.pop(); return product(parts.map((p) => this.one(p))); }
  atom(s) { const pts = split(s, ">"); const all = pts.length === 1 ? this.tuple(s) : product(pts.filter((p) => p !== "").map((p) => this.tuple(p))); return all.length === 1 ? all[0] : several(all); }
  value() {
    const t = this.t[this.i++];
    if (t === undefined) throw new Error("a value is missing at the end");
    if (t === "{") return this.fields("}");
    if (t === "[") {
      const out = [];
      while (this.t[this.i] !== "]") {
        if (this.i >= this.t.length) throw new Error("a [ is not closed");
        if (this.t[this.i] === "to" && out.length) { this.i++; const b = this.value(); if (this.t[this.i++] !== "in") throw new Error("`A to B in n` wants its n"); const n = this.value(), a = out.pop(); for (let k = 0; k < n; k++) out.push(lerp(a, b, k / (n - 1))); continue; }
        if (this.t[this.i] === "by" && out.length) {                       // A by STEP in n: evenly on, to the millimetre
          this.i++; const d = this.value(); if (this.t[this.i++] !== "in") throw new Error("`A by STEP in n` wants its n"); const n = this.value(), a = out.pop(); for (let k = 0; k < n; k++) out.push(stepped(a, d, k)); continue; }
        if (this.t[this.i] === "shifted" && Array.isArray(out.at(-1))) {   // [numbers] shifted 8 in n: the numbers again, each time 8 more, all in this one list
          this.i++; const d = this.value(); if (this.t[this.i++] !== "in") throw new Error("`[..] shifted 8 in n` wants its n"); const n = this.value(), a = out.pop(); for (let k = 0; k < n; k++) for (const x of a) out.push(x + d * k); continue; }
        if (this.t[this.i] === "upright") {                                // upright y,y2 [x,z ...]: lines straight up, from y to y2 at each place
          this.i++; const [y, y2] = this.value(); for (const [x, z] of this.value()) out.push([x, y, z, x, y2, z]); continue; }
        if (this.t[this.i] === "standing") {                               // standing y,y2 x,z>x,z>x,z: the outline at each of the heights, as x,y,z after x,y,z
          this.i++; const ys = this.value(), pts = this.value(); for (const y of ys) for (const [x, z] of pts) out.push(x, y, z); continue; }
        const v = this.value(); v instanceof Several ? out.push(...v) : out.push(v);
      }
      this.i++; return out;
    }
    if (t === "]" || t === "}") throw new Error(`a value is missing before ${t}`);
    if (this.t[this.i] === "+") { this.i += 2; const base = this.shared(t.slice(1)), more = this.fields("}"); return more instanceof Several ? several(more.map((m) => ({ ...structuredClone(base), ...m }))) : { ...base, ...more }; }
    return this.atom(t);
  }
  /** key value key value ...: an object; `at a|b` in it makes several of it (placements, `at -5|5,0,0,0`, stay one list) */
  fields(end) {
    const out = {}; let many = null;
    while (this.t[this.i] !== end) {
      const k = this.t[this.i++]; if (k === undefined) throw new Error(`a { is not closed`);
      if ("[]{}+".includes(k)) throw new Error(`a name is expected, not ${k}`);
      const bare = /^[a-z]+$/.test(this.t[this.i] ?? "") && !["yes", "no", "null"].includes(this.t[this.i]);
      let v = this.value(); if (bare && (k.split("|").every((n) => n === "head" || n === "foot"))) v = { profile: v };          // head pointed
      if (v instanceof Several) { if (end && k === "at" && !Array.isArray(v[0])) { many = v; v = v[0]; } else v = [...v]; }
      for (const key of split(k, "|")) { const name = key[0] === '"' ? JSON.parse(key) : key; if (name in out) throw new Error(`${name} is given twice`); out[name] = key === k ? v : structuredClone(v); }
    }
    this.i++; return many ? several(many.map((at) => ({ ...structuredClone(out), at }))) : out;
  }
}
const fieldsOf = (text, vars) => new Reader(text, vars).fields(undefined);
const list = (v) => v instanceof Several ? [...v] : v;

/** the data beside a text: `name numbers...` a line, in the same writing as a value */
export function readData(text) { const out = {}; for (const l of text.split("\n")) { const k = l.indexOf(" "); if (k > 0 && l[0] !== "#") out[l.slice(0, k)] = list(new Reader(l.slice(k + 1), {}).value()); } return out; }
/** the definition a text says; `data`: what its @names stand for (readData) */
export function readArch(text, data = null) {
  const lines = []; let no = 0;
  for (const raw of text.split("\n")) { no++; if (!raw.trim() || /^\s*#/.test(raw)) continue; lines.push({ no, in: raw.length - raw.trimStart().length, s: raw.trimStart() }); }
  // a statement: its line, with the deeper lines after it
  const tree = (from, to) => { const out = []; for (let i = from; i < to;) { let j = i + 1; while (j < to && lines[j].in > lines[i].in) j++; out.push({ ...lines[i], kids: [i + 1, j] }); i = j; } return out; };
  const doc = {}, parts = {}, build = [], vars = data ? { "@": data } : {};
  const prose = (s) => s.replace(/\\(n|\\)/g, (_, c) => c === "n" ? "\n" : c);
  const part = (st, vars) => {
    const aside = st.s.startsWith("aside "), h = st.s.slice(aside ? 6 : 5), k = h.indexOf(" : "); if (k < 0) throw new Error("`part name : kind ...` is expected");
    const name = h.slice(0, k).trim().split(" ").map((w) => w.includes("$") ? String(new Reader("", vars).one(w)[0]) : w).join(" "); if (name in parts) throw new Error(`the part ${name} is given twice`);
    const [kind, ...rest] = h.slice(k + 3).trim().split(" "); let body = rest.join(" "), about;
    for (let i = st.kids[0]; i < st.kids[1]; i++) { const s = lines[i].s; if (s.startsWith("about ")) about = prose(s.slice(6)); else body += "\n" + s; }
    const o = fieldsOf(body, vars); parts[name] = { ...(kind === "-" ? {} : { type: kind }), ...o, ...(about === undefined ? {} : { _about: about }) }; if (!aside) build.push(name);
  };
  const run = (sts, vars) => { for (const st of sts) { try {
    const [w] = st.s.split(" ", 1), rest = st.s.slice(w.length + 1), more = () => { let b = rest; for (let i = st.kids[0]; i < st.kids[1]; i++) b += "\n" + lines[i].s; return b; };
    if (w === "part" || w === "aside") part(st, vars);
    else if (w === "for") {
      const m = /^([\w ]+?)\s+in(?:\s+(.*))?$/s.exec(rest); if (!m) throw new Error("`for a b in 1,2 3,4` is expected");
      let head = m[2] ?? "", from = st.kids[0]; while (from < st.kids[1] && !/^(part|aside|for|let) /.test(lines[from].s)) head += "\n" + lines[from++].s;
      const names = m[1].split(" "), rows = new Reader(`[${head}]`, vars).value();
      for (const r of rows) { const row = names.length === 1 && !Array.isArray(r) ? [r] : r; if (row.length !== names.length) throw new Error(`${names.length} names, ${row.length} values in ${JSON.stringify(row)}`); run(tree(from, st.kids[1]), { ...vars, ...Object.fromEntries(names.map((n, i) => [n, row[i]])) }); }
    }
    else if (w === "let") { const m = /^(\w+)\s+(.+)$/s.exec(more()); vars[m[1]] = list(new Reader(m[2], vars).value()); }
    else if (w === "building") doc.name = JSON.parse(rest);
    else if (w === "about") doc._about = prose(rest);
    else if (w === "build") doc.build = new Reader(more(), vars).value();
    else doc[w] = list(new Reader(more(), vars).value());
  } catch (e) { throw e.line ? e : Object.assign(new Error(`line ${st.no}: ${e.message}`), { line: st.no }); } } };
  run(tree(0, lines.length), vars);
  return { ...doc, build: doc.build ?? build, parts };
}
