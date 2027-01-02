// THE FOUNTAIN BUILDER's panel in the asset viewer (docs/water.md): a fountain put together from its recipe -- its basin, what
// stands in it, the bowls, what ends it, beasts, jets, a wall or a roof, its stone. It works on the document itself
// (arch/fountain/build.js says what a recipe holds) and hands every change to `onChange(doc)`, which writes the JSON and builds it.
import { ASSETS } from "../base/catalogue.js";
import { OUTLINES } from "../arch/fountain/shapes.js";
import { BEASTS } from "../arch/fountain/beasts.js";
import { el, said, row, select, chip, slider, swatch, card, small } from "./panelkit.js";

const KINDS = { centre: ["pedestal", "column", "rock", "meta", "spire", "lotus", "cube", "dandelion", "bamboo"], crown: ["jet", "ball", "pinecone", "urn", "obelisk", "statue", "dolphin", "swan", "frog"], jets: ["middle", "ring", "row", "grid"] };
const SIZES = {   // (where a slider runs: from, to, step)
  basin: { size: ["Size", .4, 8, .1], height: ["Height", .1, 1.6, .05], wall: ["Wall", .1, .8, .02], water: ["Filled", .2, .95, .05] },
  paving: { size: ["Size", 3, 20, .5] },
  steps: { count: ["Steps", 0, 6, 1], rise: ["Rise", .08, .25, .01], tread: ["Tread", .2, .8, .02] },
  centre: { h: ["Height", .2, 10, .1], r: ["Thickness", .1, 3, .05] },
  tiers: { r: ["Reach", .25, 3, .05], h: ["Stem", .2, 2.5, .05], b: ["Stem's girth", .06, 1.5, .02] },
  crown: { h: ["Height", .1, 8, .1] },
  beasts: { count: ["How many", 1, 16, 1], size: ["Size", .2, 2, .05], r: ["From the middle", .2, 6, .05], out: ["Throws", .05, 4, .05] },
  jets: { count: ["How many", 1, 48, 1], h: ["Height", .1, 15, .1], r: ["From the middle", .1, 6, .05], out: ["Leans in", -2, 3, .05], gap: ["Apart", .3, 3, .05], wide: ["Strength", .008, .12, .002] },
  wall: { w: ["Width", 1, 10, .1], h: ["Height", 1, 5, .1], masks: ["Masks", 0, 7, 1], mask: ["Their size", .2, 1, .05] },
  canopy: { posts: ["Posts", 3, 16, 1], r: ["Reach", 1, 6, .1], h: ["Height", 2, 5, .1], taps: ["Taps", 0, 16, 1] },
};
const STARTS = {   // (what a thing is when it is first put there)
  basin: { shape: "octagon", size: 2.4, height: .6, wall: .3, water: .8 }, tiers: { bowl: "dish", r: 1, h: .8, b: .2, water: "rim" }, beasts: { kind: "dolphin", count: 4, at: "water", size: .6 },
  jets: { kind: "ring", count: 12, r: 1.5, h: 1, out: .6 }, wall: { w: 4, h: 2.4, head: "arch", masks: 1, mask: .5 }, canopy: { posts: 8, r: 3, h: 3, roof: "dome", taps: 8 }, steps: { count: 1, rise: .16, tread: .34 }, paving: { size: 8, pattern: "floors/flagstones", palette: "stone" },
};
const STONES = ["limestone", "travertine", "carrara", "marble-grey", "marble-rose", "marble-green", "sandstone", "red-sandstone", "rose-sandstone", "granite", "granite-rose", "granite-red", "basalt", "porphyry", "stone", "zellige", "iznik", "azulejo", "bronze", "copper", "iron", "lead", "gold", "iron-white"];
const CUTS = ["stone/ashlar fine", "stone/ashlar", "stone/marble", "stone/travertine", "stone/granite", "stone/plaster", "stone/rubble", "ornament/zellige 8"];
const PAVINGS = ["floors/flagstones", "floors/sampietrini", "floors/checker", "floors/checker diagonal", "floors/star and cross", "stone/sand", "stone/marble"];
const words = (list) => list.map((k) => [k, said(k)]);

export function fountainPanel(host, doc, onChange) {
  const F = doc.fountain, redraw = () => fountainPanel(host, doc, onChange), changed = () => { onChange(doc); redraw(); };
  const set = (o, k, v) => { if (v === "" || v === undefined) delete o[k]; else o[k] = v; changed(); };
  const sliders = (what, o, only) => Object.entries(SIZES[what]).filter(([k]) => !only || only.includes(k)).map(([k, [label, ...span]]) => slider(label, span, o[k] ?? STARTS[what]?.[k], (v) => { o[k] = v; onChange(doc); }));
  const pick = (label, o, k, list, none) => row(label, select([...(none ? [["", none]] : []), ...words(list)], o[k] ?? "", (v) => set(o, k, v)));
  const gone = (o, k, title) => small("×", title, () => { if (Array.isArray(o)) o.splice(k, 1); else if (k === "basin") o[k] = null; else delete o[k]; changed(); });
  const many = (what, title, body) => [...(F[what] ?? []).map((q, i) => card(`${title} ${i + 1}`, gone(F[what], i, "take it away"), ...body(q))),
    el("button", { textContent: `+ ${title.toLowerCase()}`, onclick: () => { (F[what] ??= []).push(structuredClone(STARTS[what])); changed(); } })];
  const one = (what, title, body) => F[what] ? card(title, gone(F, what, "take it away"), ...body(F[what])) : el("button", { textContent: `+ ${title.toLowerCase()}`, onclick: () => { F[what] = structuredClone(STARTS[what]); changed(); } });
  const surface = (label, k, cuts) => el("details", { className: "cbCloth" },
    el("summary", {}, el("span", { className: "fkey", textContent: label }), swatch(F[k]?.palette ?? F.stone?.palette ?? "limestone", false), el("span", { className: "fdim", textContent: said(F[k]?.palette ?? "as the stone") })),
    row("Cut", select(words([...new Set([...cuts, F[k]?.pattern].filter(Boolean))]), F[k]?.pattern ?? cuts[0], (v) => { F[k] = { palette: "limestone", ...F[k], pattern: v }; changed(); })),
    el("div", { className: "cbDyes" }, ...STONES.map((p) => swatch(p, p === F[k]?.palette, () => { F[k] = { pattern: cuts[0], ...F[k], palette: p }; changed(); }))));
  const presets = [...ASSETS.keys()].filter((k) => k.startsWith("architecture/fountains/"));
  const at = host.scrollTop, C = F.centre ??= {}, K = F.crown ??= {};
  host.replaceChildren(
    card("Fountain", small("copy", "the recipe's JSON to the clipboard (a file of assets/architecture/fountains/)", () => navigator.clipboard?.writeText(JSON.stringify(doc, null, 1))),
      row("Start from", select([["", "another fountain…"], ...presets.map((k) => [k, said(k.split("/").pop())])], "", (k) => { if (!k) return; doc.fountain = structuredClone(ASSETS.get(k).fountain); changed(); }))),
    one("basin", "Basin", (B) => [el("div", { className: "cbChips" }, ...OUTLINES.map((s) => chip(said(s), (B.shape ?? "round") === s, () => set(B, "shape", s)))), ...sliders("basin", B), pick("Its side", B, "section", ["plain", "moulded", "round", "battered"], "moulded")]),
    one("paving", "Paving", (q) => [pick("Shape", q, "shape", ["round", "oval", "hexagon", "octagon"], "square"), ...sliders("paving", q), surface("Stone", "paving", PAVINGS)]),
    one("steps", "Steps", (q) => sliders("steps", q)),
    card("In the middle", null, pick("What stands", C, "kind", KINDS.centre, "nothing"), ...(C.kind ? sliders("centre", C) : [])),
    ...many("tiers", "Bowl", (t) => [pick("Bowl", t, "bowl", ["dish", "cup", "shell", "gadroon", "beaker"]), pick("Stem", t, "stem", ["baluster", "column", "drum", "none"], "baluster"), pick("Water", t, "water", ["rim", "spouts", "none"], "rim"), ...sliders("tiers", t)]),
    card("At the top", null, pick("What ends it", K, "kind", KINDS.crown, "nothing"), ...(K.kind ? sliders("crown", K) : []),
      ...(K.kind === "statue" ? [pick("Who", K.statue ??= {}, "kind", ["man", "woman"], "man"), pick("Style", K.statue, "style", ["greek", "roman", "gothic", "egyptian", "chinese", "indian"], "greek"), pick("Pose", K.statue, "pose", ["contrapposto", "orator", "aloft", "colossus", "spear bearer", "seated", "offering", "victor"], "contrapposto"), pick("Made of", F, "stones", ["marble", "limestone", "sandstone", "bronze", "gold", "painted"], "limestone")] : [])),
    ...many("beasts", "Beasts", (b) => [pick("Which", b, "kind", Object.keys(BEASTS)), pick("Where", b, "at", ["water", "rim", "under", "outside", "corners"]), pick("Facing", b, "face", ["in", "out"], "as usual"), ...sliders("beasts", b)]),
    ...many("jets", "Jets", (j) => [pick("How", j, "kind", KINDS.jets), ...sliders("jets", j, { middle: ["h", "wide"], ring: ["count", "r", "h", "out", "wide"], row: ["count", "gap", "h", "wide"], grid: ["gap", "h", "wide"] }[j.kind])]),
    one("wall", "Wall behind", (w) => [pick("Its head", w, "head", ["flat", "arch", "gable"]), ...sliders("wall", w)]),
    one("canopy", "Roof over it", (c) => [pick("Roof", c, "roof", ["dome", "tent"]), ...sliders("canopy", c)]),
    card("Stone and light", null, surface("Stone", "stone", CUTS), surface("Trim", "trim", CUTS), pick("At night", F, "play", ["lit", "magic", "avenue"], "dark")));
  host.scrollTop = at;
}
