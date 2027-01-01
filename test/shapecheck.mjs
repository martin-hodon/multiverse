// THE SHAPES CHECK (2026-12-06): shapes.js, each shape's rig against what it claims. Every sample finite; the `law`
// (an ellipse's |PF1| + |PF2|, a Tusi couple's y) the same at every u; a closed curve back where it began; and every
// frame drawable (a recording context: no canvas in node). --sheet OUT.svg also writes the gallery as one SVG (u ~ .7,
// the changes at .5) to look at without a browser (rsvg-convert OUT.svg -o OUT.png).
//
//     node test/shapecheck.mjs [--sheet OUT.svg] [ids...]
import fs from "node:fs";
import { SHAPES, samples, drawShape, dist } from "../code/js/patterns/shapes.js";

const argv = process.argv.slice(2), si = argv.indexOf("--sheet"), sheet = si >= 0 ? argv[si + 1] : null;
const want = argv.filter((a, i) => si < 0 || (i !== si && i !== si + 1));
const OPEN = new Set(["parabola", "hyperbola", "sine", "cycloid", "involute", "spiral", "helix"]);   // (curves that do not close)
// (S.tol: a law measured on a polyline -- the bent strip's edge, 48 chords -- keeps it only so near)
const fin = (p) => p.every(Number.isFinite);

// a 2D context that writes SVG (enough of it for drawShape)
function svgCtx() {
  const out = [];
  let d = "", st = {};
  const c = {
    out, lineWidth: 1, strokeStyle: "#000", fillStyle: "#000", font: "12px monospace", textAlign: "left", lineCap: "", lineJoin: "",
    beginPath() { d = ""; }, moveTo(x, y) { d += `M${x.toFixed(1)} ${y.toFixed(1)}`; }, lineTo(x, y) { d += `L${x.toFixed(1)} ${y.toFixed(1)}`; },
    closePath() { d += "Z"; },
    arc(x, y, r) { d += `M${(x - r).toFixed(1)} ${y.toFixed(1)}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0`; },
    stroke() { if (!Number.isFinite(c.lineWidth) || /NaN/.test(d)) throw new Error("NaN in a path"); out.push(`<path d="${d}" fill="none" stroke="${c.strokeStyle}" stroke-width="${c.lineWidth}" stroke-linecap="round" stroke-linejoin="round"/>`); },
    fill() { if (/NaN/.test(d)) throw new Error("NaN in a path"); out.push(`<path d="${d}" fill="${c.fillStyle}"/>`); },
    fillText(t, x, y) { out.push(`<text x="${x}" y="${y}" fill="${c.fillStyle}" font-family="monospace" font-size="${parseFloat(c.font)}" text-anchor="${c.textAlign === "center" ? "middle" : "start"}">${t.replace(/&/g, "&amp;").replace(/</g, "&lt;")}</text>`); },
  };
  return c;
}

let bad = 0;
const list = want.length ? SHAPES.filter((S) => want.includes(S.id)) : SHAPES;
for (const S of list) {
  const all = samples(S), errs = [];
  const pts = (g) => S.mode === "path" ? [g.at] : S.mode === "sweep" ? g.curve : g.lines.flat();
  all.forEach((g, k) => { if (!pts(g).every(fin)) errs.push(`non-finite at u=${(k / (all.length - 1)).toFixed(3)}`); });
  if (S.law) {
    const ls = all.map((g) => g.law).filter((x) => x !== undefined), lo = Math.min(...ls), hi = Math.max(...ls);
    if (ls.length !== all.length) errs.push("law missing at some u");
    else if (hi - lo > (S.tol ?? 1e-6) * Math.max(1, Math.abs(hi))) errs.push(`${S.law} not kept: ${lo.toFixed(5)} .. ${hi.toFixed(5)}`);
  }
  if (S.mode === "path" && !OPEN.has(S.id) && dist(all[0].at, all.at(-1).at) > 1e-6) errs.push("does not close");
  for (const t of [0, 1.3, 2.7, 4.1, 5.5, 7.9]) try { drawShape(svgCtx(), S, t, 200, 200); } catch (e) { errs.push(`draw at ${t}s: ${e.message}`); }
  if (errs.length) { bad++; console.log(`FAIL ${S.id}: ${errs.join("; ")}`); }
}
console.log(`${list.length} shapes, ${bad} failing`);

if (sheet) {
  const W = 220, cols = 6, rows = Math.ceil(list.length / cols), parts = [];
  list.forEach((S, i) => {
    const c = svgCtx(), x = (i % cols) * W, y = Math.floor(i / cols) * (W + 18);
    drawShape(c, S, 0, W, W, { u: S.mode === "change" ? .5 : .72, yaw: .6 });
    parts.push(`<g transform="translate(${x},${y})"><rect width="${W}" height="${W + 18}" fill="#1b1d21" stroke="#333"/>${c.out.join("")}<text x="6" y="${W + 13}" fill="#d8d4cc" font-family="monospace" font-size="12">${S.name}</text></g>`);
  });
  fs.writeFileSync(sheet, `<svg xmlns="http://www.w3.org/2000/svg" width="${cols * W}" height="${rows * (W + 18)}">${parts.join("")}</svg>`);
}
process.exit(bad ? 1 : 0);
