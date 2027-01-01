// THE SUPPORT CHECK IN NODE (2026-12-21): code/js/arch/check.js `floating` -- nothing on air, nothing standing on a roof, built in
// order, and OVERHANG: a part's weight over what carries it, not only touching it; `footings` -- a high wall's whole foot on
// something, not hanging out in the open; `roofJoins` -- a choir's end roof up to the ridge -- over the architecture assets,
// without a browser (test/archcheck.py runs it in archcheck.html with the stairs and the rest). One line a finding.
// `overDig` -- nothing left at the old level over ground the site digs away.
//     node test/supportcheck.mjs                  # every landmark (not components/, village/, dwellings/)
//     node test/supportcheck.mjs golden-temple    # those whose path holds one of these
//     ALL=1 node test/supportcheck.mjs            # components, village and dwellings too
//     QUICK=1 node test/supportcheck.mjs          # the last two alone: every landmark in minutes
//     SHARD=0/8 node test/supportcheck.mjs        # every eighth building, from the first: eight at once
//     DETAIL=2 node test/supportcheck.mjs pantheon   # at another detail: 2 gives columns as plain drums of the same heights and reach
//                                                  (code/js/arch/capital.js), many times faster where there are many carved capitals
import { load, archNames, argWords } from "./nodeenv.mjs";
const { archAssembly } = await load("code/js/arch/architecture.js"), { docOf } = await load("code/js/arch/assemble.js"), { floating, overDig, footings, roofJoins } = await load("code/js/arch/check.js");
const which = argWords();
const [shard, shards] = (process.env.SHARD ?? "0/1").split("/").map(Number);
let n = 0, bad = 0, found = 0;
for (const b of archNames({ which }).filter((_, i) => i % shards === shard)) {
  if (!process.env.ALL && !which.length && /^(components|village|dwellings|elements|furniture|harbour)\//.test(b)) continue;
  let A; try { A = archAssembly(b, process.env.DETAIL ? { detail: +process.env.DETAIL } : {}); } catch (e) { console.log(`${b}: NOT CHECKED, it does not assemble: ${e.message}`); continue; }
  if (!A?.parts?.length) continue;
  n++;
  const t = Date.now(), f = [...(process.env.QUICK ? [] : floating(A)), ...overDig(A, docOf(b)?.site?.dig), ...footings(A), ...roofJoins(A)];
  if (f.length) bad++;
  found += f.length;
  const kinds = {}; for (const x of f) kinds[x.kind] = (kinds[x.kind] ?? 0) + 1;
  console.log(`${b}: ${f.length ? Object.entries(kinds).map(([k, v]) => `${v} ${k}`).join(", ") : "ok"} (${Date.now() - t} ms)`);
  const shown = new Set();
  for (const x of f) { const key = x.kind + x.part.replace(/ \d+$/, ""); if (shown.has(key)) continue; shown.add(key);
    console.log(`   ${x.kind.padEnd(14)} ${x.part}#${x.inst} @${x.at}` + (x.gap !== null && x.gap !== undefined ? ` gap ${x.gap}` : "") + (x.by ? ` by ${x.by}` : "")); }
}
console.log(`${n} buildings, ${bad} with findings, ${found} findings`);
