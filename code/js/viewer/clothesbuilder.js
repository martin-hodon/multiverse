// THE CLOTHING BUILDER's panel in the asset viewer (docs/clothes.md): an outfit put together piece by piece. A garment is
// picked by its type and its period; each piece worn is a card with what its cut leaves to choose -- the words its components
// name (clothes.js choicesOf: a neckline, a sleeve, a skirt's shape), a few numbers on sliders, a cloth and a dye a slot.
//
// It works on the document itself, an outfit as the wardrobe writes one,
//   { who, seed, hair, wear: [{ garment, params: { neckline: "scoop" }, fabrics: { main: { pattern, palette } } }] }
// and hands every change to `onChange(doc)`: the viewer writes the JSON and dresses the figure. What things are called and
// what is offered: assets/clothes/builder-menu.json.
import { WARDROBE, garmentDef, choicesOf } from "../people/clothes.js";
import { PALETTES } from "../patterns/patterns.js";

const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids.filter((k) => k !== null && k !== undefined && k !== false)); return e; };
const said = (word) => word.replace(/-/g, " ").replace(/^./, (c) => c.toUpperCase());
const row = (label, ...fields) => el("div", { className: "frow" }, el("span", { className: "fkey", textContent: label }), ...fields);
const css = (c) => typeof c === "number" ? "#" + c.toString(16).padStart(6, "0") : c;
const select = (options, value, onPick) => {
  const s = el("select", { className: "cbSel" }, ...options.map(([v, l]) => new Option(l, v)));
  s.value = value; s.onchange = () => onPick(s.value);
  return s;
};

// the figure an outfit is worn by, as makePerson takes it
export function builderFigure(doc) {
  const child = doc.who === "girl" || doc.who === "boy";
  return { seed: doc.seed ?? 12, kind: child ? "child10" : doc.who ?? "woman",
           outfit: { ...(child ? { female: doc.who === "girl" } : {}), hair: doc.hair ?? "short", wear: doc.wear ?? [] } };
}

// one worn piece as a garment of its own: the definition with the choices and the cloth made its own
export function garmentFrom(piece) {
  const def = garmentDef(piece.garment);
  return { ...def, name: `${def.name} (mine)`, params: { ...def.params, ...piece.params }, fabrics: { ...def.fabrics, ...piece.fabrics } };
}

// ---- the panel -----------------------------------------------------------------------------------------------------
let shelf = { type: "dress", period: "" };                    // (what the shelf shows: kept while the page is open)

export function builderPanel(host, doc, menu, onChange) {
  const wear = doc.wear ??= [];
  const draw = () => builderPanel(host, doc, menu, onChange);
  const changed = (redraw = true) => { onChange(doc); if (redraw) draw(); };
  const at = host.scrollTop;
  host.replaceChildren(figureOf(doc, menu, changed), ...wear.map((w, i) => garmentDef(w.garment) ? cardOf(w, menu, changed, () => { wear.splice(i, 1); changed(); }) : null).filter(Boolean),
                       shelfOf(doc, menu, changed, draw));
  host.scrollTop = at;
}

function figureOf(doc, menu, changed) {
  const start = (name) => { const o = menu.outfits[name]; if (!o) return; Object.assign(doc, structuredClone(o), { hair: o.who === "woman" || o.who === "girl" ? "bun" : "short" }); changed(); };
  return el("div", { className: "vpanel" },
    row("Worn by", el("div", { className: "cbChips" }, ...Object.entries(menu.who).map(([k, l]) => chip(l, doc.who === k, () => { doc.who = k; changed(); })))),
    row("Start from", select([["", "an outfit…"], ...Object.keys(menu.outfits).map((n) => [n, n])], "", start)),
    row("Another one", el("button", { textContent: "next person", title: "the same clothes on somebody else", onclick: () => { doc.seed = (doc.seed ?? 12) + 1; changed(); } })));
}
const chip = (label, on, onclick) => el("button", { className: "cbChip" + (on ? " on" : ""), textContent: label, onclick });

// one piece worn: its choices, its numbers, its cloth
function cardOf(w, menu, changed, remove) {
  const def = garmentDef(w.garment), { choices, values } = choicesOf(def, w.params);
  const params = w.params ??= {}, fabrics = w.fabrics ??= {};
  // (a word picked takes with it whatever was set by hand of what the choice stands for; another choice only if this very word names it)
  const pick = (k, word) => {
    const own = choices[k].words[word], names = (o, p) => o && typeof o === "object" && p in o;
    for (const p of Object.keys(params)) if (names(own, p) || (!choices[p] && Object.values(choices[k].words).some((o) => names(o, p)))) delete params[p];
    params[k] = word; changed();
  };
  const words = Object.keys(menu.choices).filter((k) => choices[k]).map((k) =>
    row(menu.choices[k], select([...(choices[k].is ? [] : [["", "its own"]]), ...Object.keys(choices[k].words).map((x) => [x, said(x)])], choices[k].is ?? "", (x) => x && pick(k, x))));
  const numbers = Object.entries(menu.sliders).filter(([k]) => typeof values[k] === "number").map(([k, [label, min, max, step]]) => {
    const r = el("input", { type: "range", min, max, step, value: values[k] });
    r.oninput = () => { params[k] = +r.value; changed(false); };
    return row(label, r);
  });
  const slots = [...new Set([...Object.keys(def.fabrics ?? {}), ...Object.entries(menu.extraSlots).filter(([k]) => choices[k] && choices[k].is !== "none").map(([, s]) => s)])];
  return el("div", { className: "vpanel" },
    el("div", { className: "vhead" }, el("b", { textContent: def.name }), el("span", { className: "fdim", textContent: def.period ?? "" }), el("span", { style: "flex:1" }),
      el("button", { className: "vx", textContent: "reset", title: "as it was made", onclick: () => { w.params = {}; w.fabrics = {}; changed(); } }),
      el("button", { className: "vx", textContent: "copy", title: "this piece as a garment of its own, its JSON to the clipboard (assets/clothes/)", onclick: () => navigator.clipboard?.writeText(JSON.stringify(garmentFrom(w), null, 1)) }),
      el("button", { className: "vx", textContent: "×", title: "take it off", onclick: remove })),
    ...slots.map((s) => clothOf(menu, menu.slots[s] ?? said(s), fabrics[s] ?? def.fabrics?.[s] ?? fabrics.main ?? def.fabrics?.main ?? {}, (f) => { fabrics[s] = f; changed(); })),
    words.length ? el("div", { className: "vsub", textContent: "cut" }) : null, ...words,
    numbers.length ? el("div", { className: "vsub", textContent: "details" }) : null, ...numbers);
}

// a slot's cloth: its weave from a list, its dye from swatches
function clothOf(menu, label, f, set) {
  const weave = (f.pattern ?? "fabrics/plain").split("/")[1], weaves = menu.patterns.includes(weave) ? menu.patterns : [weave, ...menu.patterns];
  const dyes = menu.palettes.includes(f.palette) || !f.palette ? menu.palettes : [f.palette, ...menu.palettes];
  const swatch = (p) => {
    const cs = (PALETTES[p] ?? ["#888888"]).slice(0, 3).map(css), n = cs.length;
    const b = el("button", { className: "cbDye" + (p === f.palette ? " on" : ""), title: said(p), onclick: () => set({ pattern: "fabrics/" + weave, palette: p }) });
    b.style.background = n > 1 ? `linear-gradient(135deg, ${cs[0]} 0 62%, ${cs[1]} 62% 84%, ${cs[2] ?? cs[1]} 84%)` : cs[0];
    return b;
  };
  return el("details", { className: "cbCloth" },
    el("summary", {}, el("span", { className: "fkey", textContent: label }), swatch(f.palette ?? "undyed"), el("span", { className: "fdim", textContent: `${said(weave)}, ${said(f.palette ?? "undyed").toLowerCase()}` })),
    row("Weave", select(weaves.map((x) => [x, said(x)]), weave, (x) => set({ ...f, pattern: "fabrics/" + x }))),
    el("div", { className: "cbDyes" }, ...dyes.map(swatch)));
}

// what can be put on: the wardrobe's garments by type and period
function shelfOf(doc, menu, changed, draw) {
  const all = Object.keys(WARDROBE.garments).map((id) => [id, garmentDef(id)]).filter(([, d]) => d?.type);
  const ofType = all.filter(([, d]) => d.type === shelf.type), periods = menu.periods.filter((p) => ofType.some(([, d]) => d.period === p));
  if (shelf.period && !periods.includes(shelf.period)) shelf.period = "";
  // (one dress at a time, one pair of shoes: a new one of its type takes the old one's place, and a dress a skirt's)
  const on = (id, d) => {
    const old = menu.types[d.type]?.one ? doc.wear.findIndex((w) => garmentDef(w.garment)?.type === d.type) : -1;
    if (old >= 0) doc.wear.splice(old, 1, { garment: id }); else doc.wear.push({ garment: id });
    changed();
  };
  const worn = new Set(doc.wear.map((w) => w.garment));
  return el("div", { className: "vpanel" },
    el("div", { className: "vhead" }, el("b", { textContent: "Put on" })),
    el("div", { className: "cbChips" }, ...Object.entries(menu.types).map(([k, t]) => chip(t.label, shelf.type === k, () => { shelf = { type: k, period: "" }; draw(); }))),
    periods.length > 1 ? row("Period", select([["", "any"], ...periods.map((p) => [p, said(p)])], shelf.period, (p) => { shelf.period = p; draw(); })) : null,
    el("div", { className: "cbShelf" }, ...ofType.filter(([, d]) => !shelf.period || d.period === shelf.period).sort((a, b) => a[1].name.localeCompare(b[1].name))
      .map(([id, d]) => el("button", { className: "cbItem" + (worn.has(id) ? " on" : ""), title: d._about ?? "", onclick: () => on(id, d) }, el("span", { textContent: d.name }), el("span", { className: "fdim", textContent: d.period ?? "" })))));
}
