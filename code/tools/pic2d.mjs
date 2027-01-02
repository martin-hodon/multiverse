#!/usr/bin/env node
// pic2d.mjs -- the 2D pictures' text (assets2d/parts, assets2d/things) made into SVG files, looked at and checked.
//   node code/tools/pic2d.mjs build [words...]        write assets2d/<id>.svg and the index (all, or ids with one of the words)
//   node code/tools/pic2d.mjs sheet OUT.png words...  a labelled contact sheet (--big: 420 px each; --old: the picture of the same id under the folder OLD2D beside)
//   node code/tools/pic2d.mjs parts id                the names of a picture's parts
//   node code/tools/pic2d.mjs check                   every definition draws; sizes; unused kinds; look-alike definitions
//   node code/tools/pic2d.mjs concepts [topics] [--list]   dictionary nouns without a picture (assets2d/concepts/*.txt)
import fs from "node:fs"; import path from "node:path"; import { execFileSync } from "node:child_process"; import os from "node:os";
import { loadLibrary, texts, groupOf, ROOT, OUT } from "./pic2dlib.mjs";
let [cmd, ...rest] = process.argv.slice(2); const flag = (f) => { const i = rest.indexOf(f); if (i >= 0) rest.splice(i, 1); return i >= 0; };
const big = flag("--big"), old = flag("--old"), lib = loadLibrary(cmd === "check" ? null : undefined);
const pick = (w) => lib.pictures().filter((d) => !w.length || w.some((x) => x.startsWith("=") ? d.id === x.slice(1) || d.name === x.slice(1) : d.id.includes(x) || d.file.includes(x)));
const tryIt = (d) => { try { return lib.svg(d.id); } catch (e) { if (!e.message.includes(":")) e.message = d.where + ": " + e.message; console.error(e.name === "Error" || e.constructor.name === "PicError" ? e.message + "   [" + d.id + "]" : e.stack); process.exitCode = 1; return null; } };
if (cmd === "build") {
  const idx = path.join(OUT, "index.json"), lock = path.join(OUT, "../temp/index2d.lock"), index = new Map(JSON.parse(fs.readFileSync(idx, "utf8")).map((e) => [e.id, e])); let n = 0;
  for (const d of pick(rest)) { const s = tryIt(d); if (!s) continue; const f = path.join(OUT, d.id + ".svg"); fs.mkdirSync(path.dirname(f), { recursive: true });
    if (!fs.existsSync(f) || fs.readFileSync(f, "utf8") !== s) fs.writeFileSync(f, s); n++;
    const m = lib.meta(d), was = index.get(d.id) ?? {}; index.set(d.id, { id: d.id, title: d.title, group: d.group, file: d.id + ".svg", text: d.file, ...(m.word ? { word: m.word } : was.word ? { word: was.word } : {}), ...(m.note ? { note: m.note } : {}), ...(m["3d"] ? { three_d: m["3d"] } : was.three_d ? { three_d: was.three_d } : {}) }); }
  if (!rest.length) for (const [k, e] of index) if (e.text && !lib.defs.has(k)) index.delete(k);
  fs.writeFileSync(idx + ".tmp" + process.pid, JSON.stringify([...index.values()].sort((a, b) => a.id < b.id ? -1 : 1), null, 1)); fs.renameSync(idx + ".tmp" + process.pid, idx);
  fs.writeFileSync(path.join(OUT, "texts.json"), JSON.stringify([...texts("parts"), ...texts("things")].map((f) => [f, groupOf(f)])));   // what the page reads
  console.log(`${n} pictures written, ${index.size} in the index`);
} else if (cmd === "sheet") {
  const out = rest.shift(), tmp = fs.mkdtempSync(path.join(ROOT, "temp", "pic2d-")), px = String(big ? 420 : 190), args = []; process.on("exit", () => fs.rmSync(tmp, { recursive: true, force: true }));
  for (const d of pick(rest)) { const s = tryIt(d); if (!s) continue; const f = path.join(tmp, d.id.replace(/\//g, "_"));
    fs.writeFileSync(f + ".svg", s); execFileSync("rsvg-convert", ["-w", px, "-h", px, "-b", "#f4f1ea", f + ".svg", "-o", f + ".png"]);
    const o = path.join(process.env.OLD2D ?? "old2d", d.id + ".svg"); if (old && fs.existsSync(o)) { execFileSync("rsvg-convert", ["-w", px, "-h", px, "-b", "#dfe6ea", o, "-o", f + ".old.png"]); args.push("-label", "old", f + ".old.png"); }
    args.push("-label", d.name, f + ".png"); }
  if (args.length) execFileSync("magick", ["montage", ...args, "-tile", big ? "4x" : "8x", "-geometry", "+5+5", "-pointsize", "13", "-background", "#ffffff", out]);
  console.log("sheet:", out, args.length / 3);
} else if (cmd === "parts") { console.log(lib.names(rest[0]).join("\n")); }
else if (cmd === "check") {
  let n = 0, bytes = 0; const used = new Set(), sizes = [];
  for (const d of lib.pictures()) { const s = tryIt(d); if (s) { n++; bytes += s.length; sizes.push([s.length, d.id]); if (/NaN|undefined|Infinity/.test(s.replace(/<title>.*?<\/title>|<text.*?<\/text>/g, ""))) { console.error(`${d.where}: a number is missing in ${d.id}`); process.exitCode = 1; } } }
  const src = [...lib.defs.values()]; const text = src.map((d) => JSON.stringify(d.body) + " " + d.base).join("\n");
  for (const d of src) if (d.title === null && !new RegExp(`["\\s]${d.name}["\\s\\n]|["\\s]${d.name}$`, "m").test(text)) console.log(`${d.where}: kind '${d.name}' is not used`);
  sizes.sort((a, b) => b[0] - a[0]); console.log(`${n} pictures, ${src.length - n} kinds, ${(bytes / 1e6).toFixed(1)} MB of SVG; heaviest: ${sizes.slice(0, 5).map(([b, i]) => i + " " + (b / 1000).toFixed(0) + "k").join(", ")}`);
} else console.log(fs.readFileSync(new URL(import.meta.url), "utf8").split("\n").slice(1, 8).join("\n"));
if (cmd === "concepts") {      // [topic words] [--list]: nouns of the dictionary without a line in assets2d/concepts/
  const list = flag("--list"), D = path.join(ROOT, "../welle/data/dictionaries/concepts"), ids = new Set([...lib.defs.keys(), ...JSON.parse(fs.readFileSync(path.join(OUT, "index.json"), "utf8")).map((e) => e.id)]);
  let all = 0, drawn = 0, abstract = 0, open = 0;
  for (const f of fs.readdirSync(D, { recursive: true }).filter((f) => f.includes("/") && f.endsWith(".txt")).sort()) {
    const nouns = [...fs.readFileSync(path.join(D, f), "utf8").matchAll(/^N (.+?)(?: : .*)?$/gm)].map((m) => m[1]), file = path.join(OUT, "concepts", f.replace("/", "-")), said = new Map();
    if (fs.existsSync(file)) for (const [i, l] of fs.readFileSync(file, "utf8").split("\n").entries()) { if (!l || l[0] === "#") continue; const k = l.lastIndexOf(" = "), c = l.slice(0, k), v = l.slice(k + 3).trim(), at = `concepts/${f.replace("/", "-")}:${i + 1}`;
      if (k < 0) { console.error(at + ": concept = picture"); continue; } if (said.has(c)) console.error(`${at}: twice: ${c}`); said.set(c, v); if (!nouns.includes(c)) console.error(`${at}: no noun '${c}'`); if (v !== "-" && !v.startsWith("flag:") && !ids.has(v)) console.error(`${at}: no picture ${v}`); }
    const miss = nouns.filter((c) => !said.has(c)); all += nouns.length; for (const v of said.values()) v === "-" ? abstract++ : drawn++; open += miss.length;
    if (!rest.length || rest.some((w) => f.includes(w))) { console.log(`${f}: ${nouns.length} nouns, ${miss.length} open`); if (list) for (const m of miss) console.log("  " + m); }
  }
  console.log(`${all} nouns: ${drawn} with a picture, ${abstract} abstract, ${open} open`);
}
