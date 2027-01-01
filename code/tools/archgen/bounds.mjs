// node code/tools/archgen/bounds.mjs items/modern/furniture/bed ... -> { path: { lo: [x, y, z], hi: [x, y, z] } } as JSON:
// the items' own boxes, built by items.js as the game builds them (interior.py measures the furniture with it);
// `--params '{"style":1}'` builds them with those params (code/tools/itemsite.py --param)
import { assetBank } from "../../../test/nodeenv.mjs";
import { buildItem } from "../../js/items/items.js";
const bank = assetBank("items");
const lib = bank.get("items/materials").materials, out = {};
const argv = process.argv.slice(2), pi = argv.indexOf("--params"), params = pi < 0 ? undefined : JSON.parse(argv.splice(pi, 2)[1]);
for (const k of argv) { const b = buildItem(k, bank, lib, { seed: 1, params }); out[k] = { lo: b.bounds.lo.map((v) => +v.toFixed(3)), hi: b.bounds.hi.map((v) => +v.toFixed(3)) }; }
console.log(JSON.stringify(out));
