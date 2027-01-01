// THE SCRIPT CHECK (2026-12-01): the pages' own code -- the inline <script> of every page (code/html, test/pages) (index.html's
// half a megabyte of game, the labs, the viewers) is parsed by no other check: a slip there (a comment swallowing the
// statement after it) shows only when the page is opened. Each inline script is written out and parsed (node --check:
// a module's as a module, a plain one's as a script); an importmap is parsed as JSON.
//
//     node test/scriptcheck.mjs            # every page
//     node test/scriptcheck.mjs index      # those whose name holds that
import { readFileSync, writeFileSync, rmSync, mkdtempSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { join } from "node:path";
import { ROOT, TEMP, filesUnder, argWords } from "./nodeenv.mjs";

const which = argWords();
const dir = mkdtempSync(join(TEMP, "scriptcheck-"));
let bad = 0, n = 0;
for (const page of [...filesUnder("code/html", ".html"), ...filesUnder("test/pages", ".html"), "index.html"]) {
  if (which.length && !which.some((w) => page.includes(w))) continue;
  const html = readFileSync(join(ROOT, page), "utf8");
  let i = 0;
  for (const m of html.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)) {
    const [, attrs, code] = m; i++;
    if (/\bsrc=/.test(attrs) || !code.trim()) continue;
    n++;
    if (/importmap/.test(attrs)) { try { JSON.parse(code); } catch (e) { bad++; console.log(`${page} script ${i} (importmap): ${e.message}`); } continue; }
    const f = join(dir, `s${n}.${/module/.test(attrs) ? "mjs" : "cjs"}`);
    writeFileSync(f, code);
    const r = spawnSync(process.execPath, ["--check", f], { encoding: "utf8" });
    if (r.status) { bad++; const at = (r.stderr.match(/:(\d+)\n/) ?? [])[1]; console.log(`${page} script ${i}${at ? ` line ${at}` : ""}: ${(r.stderr.match(/^\w*Error: .*$/m) ?? [r.stderr.trim()])[0]}`); }
  }
}
rmSync(dir, { recursive: true, force: true });
console.log(`${n} inline scripts`);
console.log(bad ? `${bad} do not parse\nFAIL` : "PASS");
process.exit(bad ? 1 : 0);
