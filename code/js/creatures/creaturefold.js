// A CREATURE'S DEFINITION UNFOLDED (2026-12-29): its file says once what repeats in it, and here it is spelled out again the
// moment the file is read (creatures.js, test/nodeenv.mjs). Written by code/tools/creaturegen/creaturefold.py, which undoes it too.
// A long list of rows of numbers may be packed ({ "packed", "row", "per", "back" }, "flat": of numbers) as the buildings' are.
// In any list of things (shapes, parts, a tract's feathers, a brush's items), one entry may stand for several:
//
//   { "type": "ell", "each": "id c r color", "rows": [["barrel", [..], [..], "@body"], ..] }
//        A TABLE: a thing a row, what they share said beside it; null or a row's missing end: the thing has no such key.
//        "pts|4|1000|1" in `each`: that cell is a list of points as text -- rows of 4 numbers, in thousandths, packed as the
//        buildings' are (code/js/arch/solids.js rowsOf, its `back` 1); a cell that is no text is the list itself
//        `columns`: { "c": {packed}, .. }: a column's numbers in one text, a row taking the next -- every row where `each` does not
//        name it, those with a 0 in the cell where it does ("c="). A word that is "": the row above's; "+": that with its number one up
//   { "both": [part, ..], "but": { "1": {..} } }
//        PAIRS: these parts of the left side, then their twins of the right (`twin`); `but`: what the second twin has otherwise
//   { "opens": ["sec0", ..], "on": "wingL", "by": [[qx, qy, qz, turn, cx, cy, cz], ..] }
//        A SPREAD WING'S BONES: two a feather (code/tools/creaturegen/birds/nbwing.py): one at q that turns it out about the
//        vertical, on it one at c that rolls it flat
import { rowsOf } from "../arch/solids.js";
import { copy } from "../base/defs.js";

const isThing = (v) => v !== null && typeof v === "object" && !Array.isArray(v);

const next = (name) => name.replace(/\d+$/, (n) => +n + 1);

function tableOf({ each, rows, columns = {}, ...shared }) {
  const cols = each.split(" ").filter(Boolean).map((k) => { const [name, row, per, back] = k.split("|"); return { key: name.replace("=", ""), taken: name.endsWith("="), row: +row, per: +per, back: +back, above: null }; });
  const packs = Object.fromEntries(Object.entries(columns).map(([key, q]) => [key, walk(q).values()])), every = Object.keys(packs).filter((key) => !cols.some((c) => c.taken && c.key === key));
  return rows.map((cells) => {
    const o = copy(shared);
    for (const key of every) o[key] = packs[key].next().value;
    cols.forEach((c, i) => {
      let v = cells[i] ?? null;
      if (v === "") v = c.above; else if (v === "+") v = next(c.above);
      c.above = v;
      if (v !== null) o[c.key] = c.taken && v === 0 ? packs[c.key].next().value : c.row && typeof v === "string" ? rowsOf({ ...c, packed: v }) : v;
    });
    return o;
  });
}

// the right-hand part of a left-hand one: its place, its ends and what turns it mirrored across z
const other = (id) => id.replace(/L$/, "R");
const neg = (v) => (v ? -v : v), flip = ([x, y, z]) => [x, y, neg(z)], turn = ([x, y, z]) => [neg(x), neg(y), z];
export function twin(p) {
  const q = copy(p);
  q.id = other(p.id);
  if (p.parent) q.parent = other(p.parent);
  if (p.pos) q.pos = flip(p.pos);
  for (const k of ["rot", "fold", "flyRot"]) if (p[k]) q[k] = turn(p[k]);
  for (const k of ["a", "b", "c"]) if (p.size?.[k]) q.size[k] = flip(p.size[k]);
  if (p.anim?.deg && p.anim.axis !== "z") q.anim.deg = -p.anim.deg;
  return q;
}
const pairs = ({ both, but = {} }) => { const L = list(both); return [...L, ...L.map((p, i) => ({ ...twin(p), ...but[i] }))]; };

const BONE = { shape: "sphere", size: { r: .004 }, color: "@cov" };
const opening = ({ opens, on, by }) => { const at = walk(by); return opens.flatMap((name, i) => {
  const [qx, qy, qz, out, cx, cy, cz] = at[i], id = `ws${name}`, s = on.slice(-1);
  return [{ id: `${id}y${s}`, parent: on, ...copy(BONE), pos: [qx, qy, qz], flyRot: [0, out, 0], fold: [0, 0, 0] },
          { id: `${id}x${s}`, parent: `${id}y${s}`, ...copy(BONE), pos: [cx, cy, cz], flyRot: [90, 0, 0], fold: [0, 0, 0] }];
}); };

const list = (L) => L.flatMap((v) => (!isThing(v) ? [walk(v)] : typeof v.each === "string" && v.rows ? tableOf(v).map(walk) : Array.isArray(v.both) ? pairs(v) : v.opens ? opening(v) : [walk(v)]));
function walk(v) {
  if (Array.isArray(v)) return typeof v[0] === "number" ? v : list(v);
  if (v?.packed && v.back !== undefined) return v.flat ? rowsOf(v).flat() : rowsOf(v);
  if (isThing(v)) for (const k in v) v[k] = walk(v[k]);
  return v;
}
export const unfoldCreature = walk;
