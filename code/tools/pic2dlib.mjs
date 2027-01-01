// pic2dlib.mjs -- the texts of assets2d/ read into one Library (node side; the page reads the same files by fetch)
import fs from "node:fs"; import path from "node:path"; import { Library } from "../js/patterns/pic2d.js";
export const ROOT = path.resolve(import.meta.dirname, "../.."), OUT = path.join(ROOT, "assets2d");
/** every text file under assets2d/<dir>, as paths from assets2d/ */
export function texts(dir) { const d = path.join(OUT, dir); return !fs.existsSync(d) ? [] : fs.readdirSync(d, { recursive: true }).filter((f) => f.endsWith(".txt")).map((f) => path.join(dir, f)).sort(); }
/** things/animals/birds.txt: its pictures are animals/birds/<name>; birds.more.txt too (a group in several files) */
export const groupOf = (f) => f.startsWith("things/") ? f.slice(7).replace(/(\.[\w-]+)?\.txt$/, "") : "";
export function loadLibrary() {
  const lib = new Library(); lib.addColors(fs.readFileSync(path.join(OUT, "colours.txt"), "utf8"));
  for (const f of [...texts("parts"), ...texts("things")]) { try { lib.add(fs.readFileSync(path.join(OUT, f), "utf8"), groupOf(f), f); } catch (e) { console.error(e.message); process.exitCode = 1; } }
  for (const e of lib.errors) { console.error(e); process.exitCode = 1; }
  return lib;
}
