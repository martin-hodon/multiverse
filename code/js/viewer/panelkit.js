// THE PIECES A BUILDER'S PANEL IS MADE OF (clothesbuilder.js, fountainbuilder.js): plain elements in the viewer's own style.
import { PALETTES } from "../patterns/patterns.js";

export const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids.filter((k) => k !== null && k !== undefined && k !== false)); return e; };
export const said = (word) => word.replace(/-/g, " ").replace(/^./, (c) => c.toUpperCase());
export const row = (label, ...fields) => el("div", { className: "frow" }, el("span", { className: "fkey", textContent: label }), ...fields);
export const select = (options, value, onPick) => {
  const s = el("select", { className: "cbSel" }, ...options.map(([v, l]) => new Option(l, v)));
  s.value = value; s.onchange = () => onPick(s.value);
  return s;
};
export const chip = (label, on, onclick) => el("button", { className: "cbChip" + (on ? " on" : ""), textContent: label, onclick });
// (no value yet: "auto" -- what it comes out as by itself --, the knob in the middle)
export const slider = (label, [min, max, step], value, onInput) => {
  const r = el("input", { type: "range", min, max, step, value: value ?? (min + max) / 2 }), says = el("span", { className: "fdim", textContent: value ?? "auto" });
  r.oninput = () => { says.textContent = r.value; onInput(+r.value); };
  return row(label, r, says);
};
// a palette as a swatch to pick
const css = (c) => typeof c === "number" ? "#" + c.toString(16).padStart(6, "0") : c;
export const swatch = (palette, on, onclick) => {
  const cs = (PALETTES[palette] ?? ["#888888"]).slice(0, 3).map(css), b = el("button", { className: "cbDye" + (on ? " on" : ""), title: said(palette), onclick });
  b.style.background = cs.length > 1 ? `linear-gradient(135deg, ${cs[0]} 0 62%, ${cs[1]} 62% 84%, ${cs[2] ?? cs[1]} 84%)` : cs[0];
  return b;
};
// a card: its title, what stands beside it, its rows
export const card = (title, extra, ...rows) => el("div", { className: "vpanel" }, el("div", { className: "vhead" }, el("b", { textContent: title }), el("span", { style: "flex:1" }), ...[extra].flat()), ...rows);
export const small = (label, title, onclick) => el("button", { className: "vx", textContent: label, title, onclick });
