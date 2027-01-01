// THE TEXT CHECK (2026-12-25): a building said as text (docs/arch-text.md) and read back is the same building -- not by
// looking at the two definitions, which is how rows of heights that had lost their spaces once passed for formulas, but
// by building both and comparing every part: its name, its kind, its places, its data, its geometry to the last digit.
//
//     node test/archtextcheck.mjs            # all of them (some minutes)
//     node test/archtextcheck.mjs melk krak  # those whose path holds one of these
import crypto from "node:crypto";
import { load, archNames, argWords, readAsset } from "./nodeenv.mjs";
const { archAssembly } = await load("code/js/arch/architecture.js");
const { readArch, readData } = await load("code/js/arch/text.js");
const { writeArch } = await load("code/tools/archtext.mjs");
const sum = (parts) => {
  const h = crypto.createHash("md5");
  for (const p of parts) {
    h.update(`${p.name}|${p.kind}|${JSON.stringify(p.instances)}|${JSON.stringify(p.data ?? 0)}`);
    const g = p.geometry;
    if (g?.position) { h.update(Buffer.from(Float64Array.from(g.position, (v) => v + 0).buffer)); h.update(Buffer.from(Uint32Array.from(g.index).buffer)); }
  }
  return h.digest("hex");
};
const built = (doc) => { try { return sum(archAssembly(doc, {}).parts); } catch (e) { return "does not build: " + e.message; } };
let n = 0, bad = 0;
for (const name of archNames({ which: argWords() })) {
  const doc = readAsset("architecture/" + name);
  if (!doc?.parts) continue;
  n++;
  try {
    const beside = new Map(), text = writeArch(doc, beside);
    const back = readArch(text, readData([...beside.values()].map((d) => `${d.name} ${d.text.replace(/\s*\n\s*/g, " ")}`).join("\n")));
    for (const k of ["name", "era", "region", "_about"]) if (doc[k] !== back[k]) throw new Error(`${k} reads "${back[k]}"`);
    if (built(doc) !== built(back)) throw new Error("builds otherwise from its text");
  } catch (e) { bad++; console.log(`${name}: ${e.message.slice(0, 200)}`); }
}
console.log(`${n} buildings, ${bad} not the same from their text`);
console.log(bad ? "FAIL" : "PASS");
process.exit(bad ? 1 : 0);
