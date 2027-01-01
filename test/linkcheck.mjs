// THE LINK CHECK (2026-11-30): every root module and the game page's own module script imported in node (the browser's
// world: test/nodeenv.mjs -- three vendored, fetch from disk, inert canvases). Node links a
// module's whole import graph before it runs a line of it, so a name imported that its module does not export, a name
// bound twice, a file that is not there, fails here without a browser (the game itself needs ~2.3 GB to load). What
// fails only when the code RUNS (no GPU, no DOM) is counted apart and is no failure.
//
//     node test/linkcheck.mjs            # every *.js at the root and index.html's module
//     node test/linkcheck.mjs a.js b.js  # just these
import { ROOT, TEMP, filesUnder } from "./nodeenv.mjs";   // (first: three, fetch and the browser's globals -- nodeenv.mjs)
import { pathToFileURL } from "node:url";
import fs from "node:fs";
import path from "node:path";

const LINK = /does not provide an export|has already been declared|Cannot find module|Cannot find package|is not defined in module/;
let files = process.argv.slice(2);
if (!files.length) files = [...filesUnder("code/js", ".js"), "code/html/index.html"];
let bad = 0, ran = 0, ok = 0, tmpDir = null;
for (const f of files) {
  let url = pathToFileURL(path.join(ROOT, f)).href;
  if (f.endsWith(".html")) {   // (the page's <script type="module">, its "./" imports made absolute)
    const s = fs.readFileSync(path.join(ROOT, f), "utf8"), tag = '<script type="module">';
    const i = s.indexOf(tag) + tag.length, src = s.slice(i, s.indexOf("</script>", i)).replace(/from "(\.{1,2}\/[^"]+)"/g, (_, u) => `from "${new URL(u, pathToFileURL(path.join(ROOT, f))).href}"`);
    tmpDir = fs.mkdtempSync(path.join(TEMP, "linkcheck-"));
    const tmp = path.join(tmpDir, "page.mjs");
    fs.writeFileSync(tmp, src); url = pathToFileURL(tmp).href;
  }
  try { await import(url); ok++; }
  catch (e) {
    const m = String(e?.message ?? e).split("\n")[0];
    if (LINK.test(m) || e instanceof SyntaxError) { bad++; console.log(`FAIL ${f}: ${m}`); } else ran++;
  }
}
if (tmpDir) fs.rmSync(tmpDir, { recursive: true, force: true });
console.log(`${files.length} modules: ${ok} ran clean, ${ran} linked (stopped only when run: no GPU, no DOM), ${bad} failed to link`);
console.log(bad ? "FAIL" : "PASS");
process.exit(bad ? 1 : 0);
