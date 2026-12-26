// THE SUPPORT CHECK IN NODE (2026-12-21): arch/check.js `floating` -- nothing on air, nothing standing on a roof, built in
// order, and (new) OVERHANG: a part's weight over what carries it, not only touching it -- over the architecture assets,
// without a browser (build/archcheck.py runs it in archcheck.html with the stairs and the rest). One line a finding.
//     node build/supportcheck.mjs                  # every landmark (not components/, village/, dwellings/)
//     node build/supportcheck.mjs golden-temple    # those whose path holds one of these
//     ALL=1 node build/supportcheck.mjs            # components, village and dwellings too
//     DETAIL=2 node build/supportcheck.mjs pantheon   # at another detail: 2 gives columns as plain drums of the same heights and reach
//                                                  (arch/capital.js), many times faster where there are many carved capitals
import { load, archNames, argWords } from "./nodeenv.mjs";
const { archAssembly } = await load("architecture.js"), { floating } = await load("arch/check.js");
const which = argWords();
let n = 0, bad = 0, found = 0;
for (const b of archNames({ which })) {
  if (!process.env.ALL && !which.length && /^(components|village|dwellings|elements|furniture|harbour)\//.test(b)) continue;
  let A; try { A = archAssembly(b, process.env.DETAIL ? { detail: +process.env.DETAIL } : {}); } catch (e) { console.log(`${b}: NOT CHECKED, it does not assemble: ${e.message}`); continue; }
  if (!A?.parts?.length) continue;
  n++;
  const t = Date.now(), f = floating(A);
  if (f.length) bad++;
  found += f.length;
  const kinds = {}; for (const x of f) kinds[x.kind] = (kinds[x.kind] ?? 0) + 1;
  console.log(`${b}: ${f.length ? Object.entries(kinds).map(([k, v]) => `${v} ${k}`).join(", ") : "ok"} (${Date.now() - t} ms)`);
  const shown = new Set();
  for (const x of f) { const key = x.kind + x.part.replace(/ \d+$/, ""); if (shown.has(key)) continue; shown.add(key);
    console.log(`   ${x.kind.padEnd(14)} ${x.part}#${x.inst} @${x.at}` + (x.gap !== null && x.gap !== undefined ? ` gap ${x.gap}` : "") + (x.by ? ` by ${x.by}` : "")); }
}
console.log(`${n} buildings, ${bad} with findings, ${found} findings`);
