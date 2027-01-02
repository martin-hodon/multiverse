// THE TOWN (2026-09-27): a walled market town on the river's south bank and the farms over the river, laid out by
// SEED from the village assets alone (assets/architecture/village: four kinds of town house, the longhouse, the wall,
// its round towers and gatehouses, the church -- code/tools/archgen/village.py writes them).
//
// The seed draws a STYLE first -- what the town is built of -- and every building shares it: one stone (the walls,
// the church, the cellars, the flagstones), one roof covering on every roof in town, one wood, a few plasters and
// timber colours the houses choose among, the house kinds the town favours, and the tops of its church tower, its
// wall towers and its gates. A timbered town of the German lands, a grey stone town under slate, a brick town of the
// Baltic, a plastered town of the south: within one, houses differ in their frontage, depth, storeys, pitch, cellar,
// their plaster and their timbers, but never in their roofs, so the town reads as one place.
//
// Then the PLAN (planTown): the streets, every plot along them and every building's params, the wall ring with its
// towers and gates, the square with the market and the fountain, the church, the inn, the shops of the trades, and
// longhouse farmsteads with their fields across the river. It returns the SITES (index.html places them as it places
// every building), the STREETS (paths.js draws them; the villagers walk them), the level ground, and the guards.
//
// Coordinates are the world's: +x east, +z south; the river runs east along z = riverZ(x).
import { archBuilding, archAssembly, FINISHES } from "../arch/architecture.js";
import { rng, pickWeighted as pickW } from "../base/rng.js";
import { ASSETS } from "../base/catalogue.js";
// the church-less periods' own places of worship (assets/world/shrines.json: name, asset, params, finish)
const SHRINES = () => ASSETS.get("world/shrines")?.shrines ?? {};

const pickOf = (r, list) => list[Math.floor(r() * list.length) % list.length];
const some = (r, list, n) => { const a = list.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a.slice(0, Math.max(1, n)); };
const between = (r, a, b, step = .1) => Math.round((a + r() * (b - a)) / step) * step;

// the way out of a building's door, [x, z] (unit): its doors stand in walls along x or z, and face away from the middle
export function doorNormal(d) {
  const alongZ = Math.abs(Math.abs(d.yaw ?? 0) - 90) < 1;
  return alongZ ? [Math.sign(d.x || 1), 0] : [0, Math.sign(d.z || 1)];
}

// ---- THE STYLES ---------------------------------------------------------------------------------------------------
// weight: how often the seed draws it. houses: the kinds of town house and how often. stones: the stone it quarries
// (one is drawn); masonry: how its stone buildings are laid ("S" is that stone). roofs: [pattern, palette], one drawn
// for the whole town. ground / upper: how a house's ground storey and upper storeys are finished (plaster, frame,
// studs: close studding, masonry). plasters, frames: a few are drawn and each house takes one. church, towers,
// gates: the tops the town builds, by weight.
export const STYLES = {
  timbered: { weight: 3, houses: { jettied: 3, gable: 3, eaves: 2, stone: 1 },
              stones: ["limestone", "sandstone", "sandstone-grey", "red-sandstone"], masonry: [["stone/rubble", "S"]], fine: [["stone/ashlar", "S"]],
              roofs: [["roofs/fish scale", "tile-red"], ["roofs/fish scale", "tile-brown"], ["roofs/slate", "slate"]],
              ground: { plaster: 5, frame: 2, masonry: 2 }, upper: { frame: 6, studs: 2, plaster: 1 },
              plasters: ["plaster-white", "plaster-ochre", "plaster-rose"], frames: ["frame-dark", "frame-oxblood", "frame-ochre", "frame-grey"], wood: ["oak"],
              church: { spire: 3, pyramid: 2, saddleback: 1, onion: 1 }, towers: { cone: 3, tent: 2, merlons: 1, bell: 1 }, gates: { roof: 3, battlements: 1 } },
  stone: { weight: 2, houses: { stone: 4, gable: 2, eaves: 2 },
           stones: ["granite", "limestone", "sandstone-grey"], masonry: [["stone/rubble", "S"], ["stone/ashlar", "S"]], fine: [["stone/ashlar", "S"]],
           roofs: [["roofs/slate", "slate"]],
           ground: { masonry: 1 }, upper: { masonry: 5, plaster: 1 },
           plasters: ["plaster-white"], frames: ["frame-grey"], wood: ["oak-grey", "oak"],
           church: { battlements: 3, pyramid: 2, spire: 2, saddleback: 1 }, towers: { merlons: 3, cone: 2 }, gates: { battlements: 3, roof: 1 } },
  brick: { weight: 2, houses: { gable: 5, eaves: 2, stone: 1 },
           stones: ["sandstone-grey", "limestone"], masonry: [["stone/brick", "brick"]], fine: [["stone/brick flemish", "brick"]],
           roofs: [["roofs/fish scale", "tile-red"], ["roofs/slate", "slate"]],
           ground: { masonry: 3, plaster: 1 }, upper: { masonry: 4, plaster: 1 },
           plasters: ["plaster-white", "plaster-ochre"], frames: ["frame-dark"], wood: ["oak"],
           church: { spire: 3, saddleback: 2, pyramid: 1 }, towers: { cone: 2, tent: 2, merlons: 1 }, gates: { roof: 2, battlements: 1 } },
  plastered: { weight: 2, houses: { eaves: 3, gable: 2, stone: 1, jettied: 1 },
               stones: ["limestone", "sandstone"], masonry: [["stone/rubble", "S"], ["stone/ashlar", "S"]], fine: [["stone/ashlar", "S"]],
               roofs: [["roofs/fish scale", "tile-red"], ["roofs/fish scale", "tile-brown"]],
               ground: { plaster: 4, masonry: 1 }, upper: { plaster: 1 },
               plasters: ["plaster-white", "plaster-ochre", "plaster-rose", "plaster-red"], frames: ["frame-dark"], wood: ["pine", "oak"],
               church: { onion: 3, pyramid: 2, spire: 1 }, towers: { bell: 2, tent: 2, cone: 1 }, gates: { roof: 3, battlements: 1 } },
};
// the town's style, drawn from the seed (`name` forces one: ?townstyle=)
export function townStyle(seed, name = null) {
  const r = rng(seed * 7 + 3);
  const kind = name && STYLES[name] ? name : pickW(r, Object.fromEntries(Object.entries(STYLES).map(([k, s]) => [k, s.weight])));
  const T = STYLES[kind], stone = pickOf(r, T.stones);
  const lay = ([pattern, palette]) => ({ pattern, palette: palette === "S" ? stone : palette });
  const [rp, rpal] = pickOf(r, T.roofs);
  return {
    kind, stone, masonry: lay(pickOf(r, T.masonry)), fine: lay(pickOf(r, T.fine)),
    roof: { pattern: rp, palette: rpal }, roofs: T.roofs.map(([pattern, palette]) => ({ pattern, palette })),
    wood: pickOf(r, T.wood), plasters: some(r, T.plasters, 2 + Math.floor(r() * 2)), frames: some(r, T.frames, 1 + Math.floor(r() * 2)),
    houses: T.houses, ground: T.ground, upper: T.upper,
    church: pickW(r, T.church), tower: pickW(r, T.towers), gate: pickW(r, T.gates),
  };
}

// ---- THE FINISHES the style gives each kind of building (code/js/arch/finish.js rules: the first that matches wins) ---------
const TRADES = ["smithy", "bakery", "pottery", "weaver", "tailor", "carpenter", "cooper", "butcher", "tavern-room"];
// (the workshops' look: periods.json town `workshop`, finishes/workshop-<look>; else finishes/workshop)
export const workshopFinish = (period) => `finishes/workshop${period?.workshop ? "-" + period.workshop : ""}`;
// the workshop's finish as the town dresses it: the period's (finishes/workshop-*: its walls, roof, floor) after the
// trades' own -- each room's parts by their material word, the rest of the room in the town's wood -- and the rooms'
// inside walls after it (2026-12-01: the asset alone named none of the rooms, and every forge, oven, kiln, loom and
// bolt of cloth was the plain stone -- test/finishcheck.mjs --bare)
export function workshopDress(period, S) {
  const F = ASSETS.get(workshopFinish(period));
  return F && { ...F, rules: [...tradeMaterials(), { parts: TRADES.map((t) => "trade " + t), pattern: "timber/wood", palette: S.wood }, ...F.rules, ...inside(S)] };
}
const DW_TRADES = ["smithy", "pottery", "bakery", "weaver", "carpenter"];   // (a town of dwellings' workshops: the trades of every age)
const SHOP_NAMES = { smithy: "Smithy", bakery: "Bakery", pottery: "Pottery", weaver: "Weaver's", tailor: "Tailor's", carpenter: "Carpenter's", cooper: "Cooper's", butcher: "Butcher's" };
const WOODWORK = ["table", "bed 1", "bed 2", "flight 0", "flight 1", "joists 1", "joists 2", "jetty 1", "jetty 2", "cellar flight", "cellar rail", "cellar rail posts", "cellar casks", "seating", "altar",
                  "beds", "chest", "stalls", "partition", ...TRADES.map((t) => "trade " + t)];
const GROUND_FLOORS = ["floor 0", "floor 0 cellar beside", "floor 0 cellar front", "floor 0 cellar back", "floor 0 cellar col A", "cellar floor"];
// THE TRADES' MATERIALS: a workshop's parts are named by what they are made of (village.py furniture: "forge brick",
// "anvil face iron", "pots clay", "bolts woad"...) -- the last word picks the finish; everything else is the town's wood
const TRADE_MATERIAL = { brick: { pattern: "stone/brick", palette: "brick" }, iron: { pattern: "materials/metal", palette: "iron" },
  clay: { pattern: "stone/plaster", palette: "fired-clay" }, leather: { pattern: "stone/plaster", palette: "leather" },
  cloth: { pattern: "fabrics/linen", palette: "linen" }, wool: { pattern: "fabrics/twill", palette: "wool-white" },
  meat: { pattern: "stone/plaster", palette: "meat" }, linen: { pattern: "fabrics/linen", palette: "linen" },
  madder: { pattern: "fabrics/twill", palette: "madder" }, woad: { pattern: "fabrics/twill", palette: "woad" },
  weld: { pattern: "fabrics/twill", palette: "weld" }, russet: { pattern: "fabrics/twill", palette: "russet" } };
let tradeRules = null;
const tradeMaterials = () => tradeRules ??= (() => {
  const names = new Set(TRADES.flatMap((t) => archAssembly("furniture/" + t).parts.map((p) => p.name.replace(/ \d+$/, ""))));
  return Object.entries(TRADE_MATERIAL).map(([w, look]) => ({ parts: [...names].filter((n) => n.split(" ").pop() === w), ...look })).filter((r) => r.parts.length);
})();
const inside = (S) => [
  { surface: "floor", side: "in", pattern: "timber/boards", palette: S.wood },
  { surface: "ceiling", pattern: "timber/boards", palette: S.wood },
  { surface: "wall", side: "in", pattern: "stone/plaster", palette: "plaster-white" },
];
// a town house: `look` is how its ground storey and its upper storeys (and its gables) are finished
function houseFinish(S, look) {
  return { name: "town house", building: "town", rules: [
    { parts: "roof", surface: "roof", ...(look.roof ?? S.roof) },
    { parts: "chimney", pattern: "stone/brick", palette: "brick" },
    { parts: ["plinth", "plinth shop"], ...S.masonry },   // (the plinth: the town's rough stone)
    { parts: ["course 1", "course 2", "quoins", "quoins b"], ...S.fine },   // (the string courses and the quoins: dressed stone)
    { parts: "hearth/fireback", pattern: "stone/brick", palette: "iron" },   // (the fireback: sooted black)
    { parts: ["hearth", "cellar walls"], pattern: "stone/rubble", palette: S.stone },
    ...tradeMaterials(),
    { parts: WOODWORK, pattern: "timber/wood", palette: S.wood },   // (furniture, stairs, joists: planed wood -- bark read as zebra stripes on a counter)
    { parts: "kind:railing", pattern: "timber/wood", palette: S.wood },   // (the stairs' stringers, balusters and handrails: the flights' wood)
    { parts: GROUND_FLOORS, surface: "floor", pattern: "floors/flagstones", palette: S.stone },
    { parts: "roof", side: "in", pattern: "timber/boards", palette: S.wood },
    ...inside(S),
    { parts: ["walls 0", "walls 0 shop"], ...look.ground },
    { parts: ["walls 1", "walls 2", "roof"], ...look.upper },
  ] };
}
// A HOUSE'S ROOF: mostly the town's own, but every so often (ROOF_MIX) another the style roofs with -- a red-tiled roof
// among the slates, as a town re-roofed over the years has; by where the house stands (a hash: no draw from the seed's
// stream, so everything else the seed picks stays as it was)
const ROOF_MIX = .3;
function roofAt(S, x, z) {
  const others = S.roofs.filter((o) => o.pattern !== S.roof.pattern || o.palette !== S.roof.palette);
  const h = (k) => { const v = Math.sin(x * 12.9898 + z * 78.233 + k * 37.719) * 43758.5453; return v - Math.floor(v); };
  return others.length && h(0) < ROOF_MIX ? others[Math.floor(h(1) * others.length)] : S.roof;
}
// how a storey is finished: plaster (in its colour), a timber frame or close studding (in its timbers), or the town's masonry
const lookOf = (S, how, plaster, frame) => how === "plaster" ? { pattern: "stone/plaster", palette: plaster }
  : how === "frame" ? { pattern: "timber/frame", palette: frame, align: "part" }
  : how === "studs" ? { pattern: "timber/close studding", palette: frame, align: "part" }
  : { ...S.masonry };
const HOWS = ["plaster", "frame", "studs", "masonry"];
function houseLook(S, kind, r) {
  const plaster = pickOf(r, S.plasters), frame = pickOf(r, S.frames), of = (how) => lookOf(S, how, plaster, frame);
  if (kind === "stone") return { ground: of("masonry"), upper: of("masonry") };
  // (a jettied house shows its frame -- but in a plastered town, Byzantium's or the Ottomans', its overhang is plastered too)
  const up = kind === "jettied" && (S.upper.frame || S.upper.studs) ? pickW(r, { frame: 3, studs: 1 }) : pickW(r, S.upper);
  return { ground: of(kind === "jettied" && r() < .4 ? up : pickW(r, S.ground)), upper: of(up) };
}
// the nave's plan inside its walls (the church's own numbers: a rule's `within` is in the building's frame)
const NAVE = () => { const P = archAssembly("village/church").params; return [-P.L / 2 + P.t - .1, -P.B / 2 + P.t - .1, P.L / 2 - P.t + .1, P.B / 2 - P.t + .1]; };
function churchFinish(S) {
  const spire = S.roof.pattern === "roofs/slate" ? S.roof : { pattern: "roofs/slate", palette: "slate" };
  return { name: "church", building: "town", rules: [
    { parts: ["spire", "pyramid", "saddleback"], surface: "roof", ...spire },
    { parts: "onion", surface: "roof", pattern: "roofs/sheet metal", palette: "copper" },
    { parts: "byz dome", surface: "roof", pattern: "roofs/sheet metal", palette: "lead" },
    { parts: ["nave roof", "chancel roof"], surface: "roof", ...S.roof },
    { parts: WOODWORK, pattern: "timber/wood", palette: S.wood },
    { parts: ["nave roof", "chancel roof"], side: "in", pattern: "timber/boards", palette: S.wood },
    { surface: "floor", side: "in", pattern: "floors/flagstones", palette: S.stone },
    { parts: ["nave", "chancel north", "chancel south", "chancel east"], surface: "wall", side: "in", pattern: "stone/plaster", palette: "plaster-white" },   // (the tower's inside stays stone)
    // ...and the tower's east wall IS the nave's west wall where it stands (village.py church): every wall face inside the
    // nave's plan plastered, by region (the strips of the nave's west wall beside the tower read as "out" by the rays)
    { parts: ["nave", "tower"], surface: "wall", within: NAVE(), pattern: "stone/plaster", palette: "plaster-white" },
    { ...S.fine },
  ] };
}
// the wall, its towers and its gatehouses: all the town's stone; roofs as the town's; the walk and the floors flagged
function fortFinish(S) {
  return { name: "town wall", building: "town", rules: [
    { parts: ["cone", "bell", "tent", "roof"], surface: "roof", ...(S.fortRoof ?? S.roof) },
    { parts: ["upper floor", "platform"], surface: "floor", pattern: "timber/boards", palette: S.wood },
    { parts: ["kind:railing", "inner parapet", "inner parapet by the stair", "inner parapet past the stair"], pattern: "timber/wood", palette: S.wood },   // (the walk's and the stairs' balustrades: timber, on stone walls)
    { surface: "floor", pattern: "floors/flagstones", palette: S.stone },
    { ...S.masonry },
  ] };
}
// the farmyards (village/pig-yard, hen-yard, stable-yard: fence, gate, shed as components): wood and thatch in the
// town's style; the fence's STYLE goes with the town's -- rails or picket in a timbered town, dykes in a stone one
const YARD_WOOD = ["fence north west", "fence north east", "fence east", "fence south", "fence west", "gate", "shed",
                   "fence north", "fence south west", "fence south east", "bench", "bench legs", "comb frame",   // (the apiary's too)
                   "wire posts"];   // (the vineyard's, a farm kin dressed by the yard: no rule took them, so they were the default stone)
export function yardFinish(S) {
  return { name: "farmyard", building: "town", open: true, rules: [   // (open: under the sky -- archmat.js: snow at any height)
    { parts: "shed", surface: "roof", pattern: "roofs/thatch", palette: "thatch" },
    { parts: ["plinth", "end plinths", "dyke", "coping", "trough", "bowl"], pattern: "stone/rubble", palette: S.stone },
    { parts: ["hay", "bales", "grain"], pattern: "roofs/thatch", palette: "thatch" },
    { parts: ["wallow", "wallow rim", "slop"], pattern: "stone/sand", palette: "wallow" },   // (the pigs' trodden mud: warmer and wetter than the fields' earth -- 2026-12-03)
    { parts: ["floor", "soil", "ground", "bund n", "bund s", "bund w", "bund e", "bund x", "bund z"], pattern: "stone/sand", palette: "earth" },   // (and the farm kin's soil, its sides too: the floor rule takes only a top)
    { parts: ["wallow wet"], pattern: "stone/sand", palette: "mud" },   // (the wallow's wet middle)
    { parts: ["scratched", "scratched fringe", "scratched crumbs"], pattern: "stone/sand", palette: "dust" },   // (the hen yard's bare ground: dry, paler than the wallow)
    { parts: "shed", pattern: "timber/boards", palette: S.wood },   // (the sheds' walls: boards, after the hay, the floors and the ground -- the first rule that matches wins, and those are the sheds' own parts too -- the posts and fences below planed wood)
    { parts: YARD_WOOD, pattern: "timber/wood", palette: S.wood },
    { surface: "floor", pattern: "stone/sand", palette: "earth" },
  ] };
}
// a FARM BUILDING in the farmyard's own pairs (2026-11-30): the named stone parts in rubble, the wooden ones in the yard's
// wood, a thatch roof, an earth floor -- the well (village/well: drum, rim, posts, windlass) and the dovecote
function farmFinish(S, name, stone, wood) {
  return { name, building: "town", open: true, rules: [
    { parts: "roof", surface: "roof", pattern: "roofs/thatch", palette: "thatch" },
    { parts: ["hay", "bales", "grain"], pattern: "roofs/thatch", palette: "thatch" },   // (the barn's bays: as the yard's hay)
    { parts: stone, pattern: "stone/rubble", palette: S.stone },
    { parts: wood, pattern: "timber/wood", palette: S.wood },
    { surface: "floor", pattern: "stone/sand", palette: "earth" },
  ] };
}
// the market (village/market): the square's flagstones, the cross in the town's fine stone with a gilt cross on it
function marketFinish(S) {
  return { name: "market", building: "town", open: true, rules: [
    { parts: "paving", pattern: "floors/flagstones", palette: S.stone, puddles: true },   // (puddles after rain: archmat.js)
    { parts: ["cross", "cross arms"], pattern: "materials/metal", palette: "gold" },
    { ...S.fine },
  ] };
}
const FENCE_STYLES = { timbered: ["rails", "rails", "picket", "wattle"], stone: ["stone", "stone", "rails"], brick: ["rails", "picket", "zigzag"], plastered: ["picket", "rails", "wattle"] };
// the longhouse: thatch over an open roof space, timber-framed walls and gables, an earth floor; its frame, pot crane and
// mangers in the town's wood, the cauldron's chain iron
function longhouseFinish(S) {
  return { name: "longhouse", building: "town", rules: [
    { parts: "roof", surface: "roof", pattern: "roofs/thatch", palette: "thatch" },
    { parts: "roof", side: "in", pattern: "timber/boards", palette: S.wood },
    { parts: "hay", pattern: "roofs/thatch", palette: "thatch" },
    { parts: "hearth", pattern: "stone/rubble", palette: S.stone },
    { parts: WOODWORK, pattern: "timber/wood", palette: S.wood },
    { parts: ["aisle posts", "purlins", "tie beams", "wall plates", "king posts", "pot crane", "pot arm", "mangers"], pattern: "timber/wood", palette: S.wood },
    { parts: "pot chain", pattern: "materials/paint", palette: "iron" },
    { parts: "ash bed", pattern: "stone/sand", palette: "gravel" },
    { surface: "floor", pattern: "stone/sand", palette: "earth" },
    { parts: ["walls", "roof"], pattern: "timber/frame", palette: S.frames[0], align: "part" },   // (the roof's: its gables)
  ] };
}

// EVERY finish a town of this style may use, over every option it has (its stones, roofs, woods, plasters, timbers) --
// for code/build/pregen.py, which bakes the tiles they draw with, so whatever the seed draws is in the cache
export function styleFinishes(kind) {
  const T = STYLES[kind], out = [];
  const base = { ...townStyle(1, kind), plasters: T.plasters, frames: T.frames };
  const variants = [base];
  for (const stone of T.stones) for (const m of T.masonry) for (const f of T.fine) {
    const lay = ([pattern, palette]) => ({ pattern, palette: palette === "S" ? stone : palette });
    variants.push({ ...base, stone, masonry: lay(m), fine: lay(f) });
  }
  for (const [pattern, palette] of T.roofs) variants.push({ ...base, roof: { pattern, palette } });
  for (const wood of T.wood) variants.push({ ...base, wood });
  for (const S of variants) {
    out.push(churchFinish(S), fortFinish(S));
    for (const frame of T.frames) out.push(longhouseFinish({ ...S, frames: [frame] }));
    for (const plaster of T.plasters) for (const frame of T.frames) for (const how of HOWS)
      out.push(houseFinish(S, { ground: lookOf(S, how, plaster, frame), upper: lookOf(S, how, plaster, frame) }));
  }
  return out;
}

// the style a town is planned in: the seed's, as its period changes it
function periodStyle(seed, style, period) {
  const S = townStyle(seed, style);
  if (period?.houses) { S.tower = "merlons"; S.gate = "battlements"; }   // (the walls of an older town: battlements, no spires)
  if (period?.walls) S.masonry = { pattern: period.walls[0], palette: period.walls[1] };   // (its own masonry: mud brick, ashlar)
  if (period?.fort) {   // (periods.json town `fort`: its wall's own tops -- Japan's hipped towers and roofed gates, no merlons, grey tiles)
    const F = period.fort;
    if (F.tower) S.tower = F.tower;
    if (F.gate) S.gate = F.gate;
    if (F.parapet) S.parapet = F.parapet;
    if (F.roof) S.fortRoof = { pattern: F.roof[0], palette: F.roof[1] };
  }
  if (period?.churchTop) S.church = period.churchTop;   // (its church's top: Russia's onion, Byzantium's dome)
  return S;
}
// A PERIOD'S OWN BUILDINGS (periods.json town `inn`, `fountain`, `bank`): "village/<name>" -- a village asset of the period's
// own, dressed by finishes/<name> -- or a fountain of the builder's, "fountains/<name>" (arch/fountain: in the stone its recipe
// says), in the place of the village's; a list: one of them by the town's seed (periodOf). The name -- a fountain's with its
// folder -- or null (none, or an inn that is a dwelling)
export const OWN_KEYS = ["inn", "fountain", "bank"];   // (bank: a building on the town's river bank -- the ghat)
// a civic building's finish IN THIS PERIOD (2026-12-03): periods.json town `finishes` { asset: its variant } -- one roofed
// well, but Japan's with a wooden kerb under cedar shingles and China's in grey brick and tiles; one well platform, but the
// Maya's limestone and Egypt's mud brick (finishes/<variant>.json, the same parts)
export const finishName = (period, n) => period?.finishes?.[n] ?? n;
export const ownAsset = (period, k) => { const v = period?.[k]; return typeof v !== "string" ? null : v.startsWith("village/") ? v.slice(8) : v.startsWith("fountains/") ? v : null; };
const civicPath = (name) => name.includes("/") ? name : `village/${name}`;
const civicFinish = (period, name) => ASSETS.get(`finishes/${finishName(period, name)}`) ?? FINISHES[civicPath(name)];

// A PERIOD OF SEVERAL PEOPLES (`houses` a list: the tipis of the plains, the pueblos of the Southwest): a town is one of
// theirs, by its seed -- the period with that people's houses
const oneOf = (list, seed, salt) => list[Math.floor(rng(seed * 43 + salt)() * list.length)];
const peopleOf = (period, seed) => Array.isArray(period?.houses) ? { ...period, houses: oneOf(period.houses, seed, 17) } : period;
// ...and the period as THIS town has it: that people's houses, and of every list of its own buildings one
export function periodOf(period, seed) {
  const lists = OWN_KEYS.filter((k) => Array.isArray(period?.[k]));
  return lists.length ? { ...peopleOf(period, seed), ...Object.fromEntries(lists.map((k) => [k, oneOf(period[k], seed, 29)])) } : peopleOf(period, seed);
}

// EVERY finish THIS town may use -- the same arguments as planTown's, before it is planned (archmat.js drawTilesAhead
// draws their tiles while the map grows; the town is planned after it): its wall, market, yards, church, longhouse,
// and its houses in every look and roof its style can give them -- or the period's dwellings
export function townFinishes(seed, style = null, period = null) {
  period = periodOf(period, seed);
  const S = periodStyle(seed, style, period), out = [fortFinish(S), marketFinish(S), yardFinish(S), ...(period?.church === false ? [] : [churchFinish(S)])];
  // (the farm buildings' finishes are the yard's tiles over again; the shrine's -- carpets, caihua, a candi's niches -- its own)
  if (period?.shrine && SHRINES()[period.shrine]) out.push(SHRINES()[period.shrine].finish);
  for (const c of period?.civic ?? []) { const f = ASSETS.get(`finishes/${finishName(period, c)}`); if (f) out.push(f); }   // (its civic buildings')
  for (const k of OWN_KEYS) { const n = ownAsset(period, k), f = n && civicFinish(period, n); if (f) out.push(f); }   // (its own inn, fountain)
  if (period?.cemetery?.length && ASSETS.get("finishes/cemetery")) out.push(ASSETS.get("finishes/cemetery"));   // (its burial ground)
  if (period?.mill && period.mill !== "watermill" && ASSETS.get(`finishes/${period.mill}`)) out.push(ASSETS.get(`finishes/${period.mill}`));   // (its own mill: the noria)
  if (period?.houses && period.trades !== false && ASSETS.get(workshopFinish(period))) out.push(workshopDress(period, S));   // (a town of dwellings' workshops)
  for (const name of period?.outskirts ?? []) out.push(ASSETS.get(`finishes/${name}`));   // (its sites in the open land)
  for (const name of period?.camp ?? []) if (FINISHES[`dwellings/${name}`]) out.push(FINISHES[`dwellings/${name}`]);   // (its tents)
  if (period?.houses) return [...out, ...Object.keys(period.houses).map((name) => FINISHES[`dwellings/${name}`])];
  out.push(longhouseFinish(S));
  for (const roof of S.roofs) for (const plaster of S.plasters) for (const frame of S.frames) for (const how of HOWS) {
    const look = lookOf(S, how, plaster, frame);
    out.push(houseFinish(S, { ground: look, upper: look, roof }));
  }
  return out;
}

// ---- THE HOUSES ---------------------------------------------------------------------------------------------------
// each kind's range of frontage W, depth D, storeys and pitch (the stair needs D >= 7.5: a flight is 3.9m long)
const KINDS = {
  gable: { W: [6.2, 8], D: [9, 12], n: [2, 3], pitch: [50, 58] },
  eaves: { W: [8.5, 11], D: [8, 10], n: [2, 3], pitch: [42, 50] },
  jettied: { W: [6.5, 8], D: [9, 11], n: [2, 3], pitch: [52, 58], j: [.45, .6] },
  stone: { W: [7.5, 9.5], D: [8.5, 10.5], n: [2, 3], pitch: [35, 45] },
};
// a house's params and build list: `n` storeys, a cellar or not, a trade's shop front or not
function houseSpec(kind, r, { trade = null, cellar = r() < .35, big = false } = {}) {
  const K = KINDS[kind];
  const W = big ? K.W[1] + .5 : between(r, ...K.W), D = big ? Math.min(K.D[1], 10) : between(r, ...K.D);
  const n = big ? 2 : r() < .4 ? 3 : 2;
  const params = { W, D, n, pitch: Math.round(between(r, ...K.pitch, 1)) };
  if (K.j) params.j = between(r, ...K.j, .05);
  const build = [trade ? "walls 0 shop" : "walls 0", "walls 1", ...(n > 2 ? ["walls 2"] : []),
    ...(trade ? [] : ["windows 0 front"]), "windows 0 back", "windows 1", ...(n > 2 ? ["windows 2"] : []),   // (their shutters, or glass: the house's `glazed`)
    ...(cellar ? ["floor 0 cellar beside", "floor 0 cellar front", "floor 0 cellar back", "cellar walls", "cellar floor", "cellar flight", "cellar rail posts", "cellar rail", "cellar casks", "cellar casks east", "cellar chest", "cellar stool"] : ["floor 0"]),
    "floor 1 beside", "floor 1 front", "floor 1 back", "joists 1", "flight 0", "way 1", "way 1 top",
    ...(n > 2 ? ["floor 2 beside", "floor 2 front", "floor 2 back", "floor 2 col A", "joists 2", "flight 1", "way 2", "way 2 top", "bed 2"] : []),
    ...(K.j ? ["jetty 1", ...(n > 2 ? ["jetty 2"] : [])] : ["course 1", ...(n > 2 ? ["course 2"] : [])]),   // (string courses at the floors' lines; a jettied house its jetty's joist ends)
    "roof", "chimney", "hearth", "table", "bed 1", trade ? "door shop" : "door", ...(trade ? ["trade " + trade, "sign " + trade] : [])];
  return { params, build };
}

// ---- THE WALL RING: west, south and east, open to the river; a gatehouse on each street that leaves the town, a
// round tower at each corner and at each river end and between, every stretch at most 34m. The walk runs along the
// top all the way round: behind the towers (their doors face the town) and through the gatehouses' upper storeys;
// a flight climbs to it beside each gate. A tower BETWEEN flanks the wall as they were built: out from its field
// face, its back where the field parapet's inside runs, so the walk passes it full width, the field parapet running
// into it and the town-side balustrade on unbroken (astride the wall it took half the walk, both parapets stopped
// short of it). The corner and river-end towers stay astride: they close the wall's turn and its end.
// Called by planTown with its frame (XW, XE: the west and east wall lines; ZS: the south wall; zM: the main street;
// xB: the bridge street), its place / key, its guards list (the gates' watch goes into it) and the river bank line;
// returns { walkIn } (the frame's: the wall-walk's middle in from the wall's line -- whether or not the town is walled).
function buildTownWall({ period, S, place, key, guards, bank, XW, XE, ZS, zM, xB }) {
  const G = { W: 7.6, D: 8.4 };
  const TP = archAssembly("village/wall-tower").params, WP = archAssembly("village/wall").params;
  const ASTRIDE = 3.3, FLANK = WP.T / 2 - WP.fp + TP.R;   // (the towers' centres out from the wall's line; fp: the field parapet's thickness)
  const flankStop = Math.sqrt(TP.R ** 2 - (FLANK - WP.T / 2) ** 2) + .05;   // (where the field parapet's outer face meets a flanking tower)
  const fort = fortFinish(S);
  const towerBuild = { merlons: ["merlons"], cone: ["room", "cone"], bell: ["room", "bell"], tent: ["room", "tent"] }[S.tower];
  const towerDefs = new Map();
  const tower = (x, z, yaw, zt = ASTRIDE) => {
    const k = yaw + "|" + zt;
    if (!towerDefs.has(k)) towerDefs.set(k, archBuilding("village/wall-tower", { name: "Wall tower",
      params: { zt, yaw, build: ["base", "stage", "walk door", "stair", "platform", ...towerBuild] }, finish: fort }));
    place(towerDefs.get(k).__key ??= key("tower"), towerDefs.get(k), x, z, { bank: "wall" });
  };
  const gate = (x, z, yaw, armed) => {
    const def = archBuilding("village/gatehouse", { name: "Town gate", params: { yaw, build: ["walls", "upper floor", "passage",
      ...(S.gate === "roof" ? ["roof"] : ["flat roof", "battlements", "battlements x"]), ...(armed ? ["guards"] : [])] }, finish: fort });
    const s = place(key("gate"), def, x, z, { bank: "wall" });
    if (armed) for (const g of def.guards ?? []) guards.push({ x: s.x + g.x, z: s.z + g.z, h: g.h });   // (armed in index.html, out of the kit: assets/items/kits/guard)
  };
  // one side: from P0 to P1 (tower centres; `c0`/`c1` true for a corner), its gate at `g` along it (metres from P0)
  const side = (P0, P1, yaw, c0, c1, g, stairs) => {
    const L = Math.hypot(P1[0] - P0[0], P1[1] - P0[1]), ux = (P1[0] - P0[0]) / L, uz = (P1[1] - P0[1]) / L;
    const at = (t) => [P0[0] + ux * t, P0[1] + uz * t];
    // (the segment's own +x runs along the wall as the side's yaw turns it: west -> +z, south -> +x, east -> -z)
    const Y = yaw * Math.PI / 180, lx = [Math.cos(Y), -Math.sin(Y)], flip = lx[0] * ux + lx[1] * uz < 0;
    const seg = (t0, t1, e0, e1, stair) => {   // e: "tower" | "corner" | "gate" -- what stands at that end
      // (at a corner the town-side balustrades of both walls run to the corner, T/2 - .15 in: one post there, the one
      //  of the wall the corner ends -- the wall it begins leaves its own out)
      // (likewise the balustrades of the two walls either side of a flanking tower meet behind it: one post there)
      const stop = { tower: [2.8, 2.8, 1], flank: [flankStop, 0, 1], flank0: [flankStop, 0, 0], corner: [.7, WP.T / 2 - WP.ri, 1], corner0: [.7, WP.T / 2 - WP.ri, 0], gate: [0, 0, 1] };
      if (e0 === "corner" || e0 === "flank") e0 += "0";
      const [a, b] = flip ? [e1, e0] : [e0, e1], len = t1 - t0;
      const p = { len, pa: stop[a][0], pb: stop[b][0], ia: stop[a][1], ib: stop[b][1], ka: stop[a][2], kb: stop[b][2], yaw };
      const para = S.parapet === "plain" ? "parapet plain" : "parapet";
      let build = ["body", para, "inner parapet"];
      if (stair) {   // the flight climbs toward the gate, its landing 1m short of it
        const Lf = Math.round(6 / .19) * .28, toB = (stair === "b") !== flip;
        p.sx = toB ? len / 2 - p.ib - Lf - 1.3 - 1.0 : -len / 2 + p.ia + 1.0;
        build = ["body", para, "inner parapet by the stair", "inner parapet past the stair", "stair"];
      }
      const def = archBuilding("village/wall", { name: "Town wall", params: { ...p, build }, finish: fort });
      // (a lookout on the walk's middle, looking over the low town-side parapet: the palace's paintings)
      def.lookouts = [[-.45 * Math.sin(Y) + def.arch.offset[0], 7.8, -.45 * Math.cos(Y) + def.arch.offset[1]]];
      const [x, z] = at((t0 + t1) / 2);
      place(key("wall"), def, x, z, { bank: "wall", open: true });   // (open: the walk is under the sky -- no roof for the weather)
    };
    const run = (t0, t1, e0, e1, stairAt) => {   // towers between, stretches of at most 34m
      const k = Math.max(1, Math.ceil((t1 - t0) / 34)), step = (t1 - t0) / k;
      for (let i = 0; i < k; i++) {
        if (i) tower(...at(t0 + i * step), yaw, FLANK);
        seg(t0 + i * step, t0 + (i + 1) * step, i ? "flank" : e0, i === k - 1 ? e1 : "flank",
            stairAt === 1 && i === k - 1 ? "b" : stairAt === 0 && i === 0 ? "a" : null);
      }
    };
    if (g === null) run(0, L, c0 ? "corner" : "tower", c1 ? "corner" : "tower", null);
    else {
      run(0, g - G.W / 2, c0 ? "corner" : "tower", "gate", stairs ? 1 : null);
      run(g + G.W / 2, L, "gate", c1 ? "corner" : "tower", null);
    }
  };
  // (a period whose towns were never walled -- the modern one: its town's `ring: false`, assets/world/periods.json --
  //  has none: no towers, no gates, so no watch either; the streets run out into the country as before)
  if (period?.ring !== false) {
    const nW = bank(XW) + 6, nE = bank(XE) + 6;                     // the river ends: a tower 6m in from the bank
    tower(XW, nW, -90); tower(XE, nE, 90);
    tower(XW, ZS, -45); tower(XE, ZS, 45);                           // the corners
    side([XW, nW], [XW, ZS], -90, false, true, zM - nW, true);         // west, the gate on the main street (watched)
    side([XW, ZS], [XE, ZS], 0, true, true, xB - XW, true);           // south, the gate on the bridge street
    side([XE, ZS], [XE, nE], 90, true, false, ZS - zM, true);          // east, the gate on the main street
    gate(XW, zM, -90, true); gate(xB, ZS, 0, false); gate(XE, zM, 90, true);
  }
  return { walkIn: (WP.fp - WP.ri) / 2 };
}

// THE FARMS over the river (assets/world/farms.json): their LAYOUT -- each farmstead's anchor, offset and rows of plots --
// and the KIN a period swaps in for a plot (periods.json town `farm`), built from the town's style and its yards' finish;
// `farm` -- land the farmers work (a crop field's `crop`, the orchard's `plants`, say the same)
const FARMS_DOC = () => ASSETS.get("world/farms") ?? { layout: [], kin: {} };
// THE PLOTS a period's farms hold (2026-12-01, out of planTown): world/farms.json's layout -- the outer farms (`more`)
// only where the land has the room (`fits`) -- each row's plots less the period's `without`, each swapped for its
// `farm` kin, the orchard for the period's own grove ("orchardGrove": its `orchard`), the rows left empty dropped.
// [{ dx, from, more, plots: [[key, key?], ...] }] -- what planTown lays out, and what test/periodcheck.mjs judges.
export function farmPlots(period, fits = true) {
  const OR = period?.orchard;
  return farmLayout().filter((F) => fits || !F.more)
    .map((F) => ({ ...F, plots: F.plots.map((q) => q.filter((k) => !period?.without?.includes(k)).map((k) => period?.farm?.[k] ?? (OR && k === "orchard" ? "orchardGrove" : k))).filter((q) => q.length) }));
}
// THE FARMS' BUILDINGS (2026-12-01, out of planTown), into BUILDINGS: the period's orchard grove (a copy of the
// village orchard in the period's trees -- an olive grove in Greece, dates on the Nile, cacao with the Maya -- under
// its name; a tree [species, k] grown k times the orchard's height; "orchardGrove": still an orchard to the world -- no
// roof, no wall rects: the /orchard/ tests --, made from the cached orchard, architecture.js LAND), the hives, the
// well, every farm kin the plots name, the dovecote, the haystacks and the three yards -- each yard's fence drawn by
// `r` from the period's `fences` (else the town's kind's), in that order: the town's draws after it depend on it.
export function buildFarmBuildings(BUILDINGS, period, S, r, farms) {
  const OR = period?.orchard;
  if (OR) {
    const o = BUILDINGS.orchard, T = OR.trees.map((t) => (Array.isArray(t) ? t : [t, 1]));
    BUILDINGS.orchardGrove = { ...o, name: OR.name, plants: o.plants.map((p, i) => { const [species, k] = T[i % T.length]; return { ...p, species, height: p.height * k }; }) };
  }
  const yf = yardFinish(S);
  BUILDINGS.apiary = archBuilding("village/apiary", { name: "Beekeeper's garden", finish: yf });
  BUILDINGS.well = archBuilding("village/well", { name: "Well", finish: farmFinish(S, "well", ["well wall", "well rim"], ["posts", "windlass", "crank", "rope"]) });
  for (const k of new Set(farms.flatMap((F) => F.plots.flat()))) if (farmKin()[k]) BUILDINGS[k] = buildFarmKin(k, S, yf);
  BUILDINGS.dovecote = archBuilding("village/dovecote", { name: "Dovecote", finish: farmFinish(S, "dovecote", ["tower wall", "ledge"], ["door", "lantern"]) });
  BUILDINGS.haystacks = archBuilding("village/haystacks", { name: "Haystacks", finish: yf });   // (its stacks the farmyard's `hay`, thatch)
  for (const [k, doc, name] of [["pigYard", "village/pig-yard", "Pig yard"], ["henYard", "village/hen-yard", "Hen yard"], ["stableYard", "village/stable-yard", "Stable yard"]]) {
    const styles = period?.fences ?? FENCE_STYLES[S.kind] ?? FENCE_STYLES.timbered;   // (the period's own: periods.json town `fences`; the fence and the bench: the yards' wood)
    BUILDINGS[k] = archBuilding(doc, { name, params: { fence: styles[Math.floor(r() * styles.length)] }, finish: yf });
  }
}
export const farmLayout = () => FARMS_DOC().layout;
export const farmKin = () => FARMS_DOC().kin;
export function buildFarmKin(k, S, yf) {
  const K = farmKin()[k];
  // (its finish: none -- the yard's; a finish asset's path; or { stone, wood } -- the farm buildings' over those parts)
  const finish = typeof K.finish === "string" ? ASSETS.get(K.finish) : K.finish ? farmFinish(S, K.asset, K.finish.stone ?? [], K.finish.wood ?? []) : yf;
  const def = archBuilding(`village/${K.asset}`, { name: K.name, finish });
  return K.farm ? { ...def, farm: true } : def;
}
// ---- THE PLAN -----------------------------------------------------------------------------------------------------
// world: { seed, BUILDINGS, riverZ, riverHW, quayZ, BASIN, bridgeX, groundR, style (a STYLES name, or null), fits }
// fits(x0, z0, x1, z1): whether a house, a farm's building or one of its plots may stand on that rectangle (a
// landscape's land, index.html: its floor no more than 2 m off the ground anywhere under it, and dry) -- where it may
// not, it is left out: as many houses and farms as the land has room for, and more farms where it has more (null:
// every one, as the town has always been laid out)
// returns { style, sites, routes, flats, guards } -- sites as index.html places them ({ key, x, z, bank }), routes as
// paths.js lays them ({ w, pts }), flats as ground.js levels them
// period: the world's period's town (assets/world/periods.json `town`): `houses` -- its dwellings by weight
// (assets/architecture/dwellings) stand in the rows instead of the village's houses, also for the inn and the farms;
// `church: false` -- none, and no cross on the market; `ring: false` -- no town wall, towers, gates or watch; `inn`: the dwelling the inn is; `walls`: [pattern, palette] its stone buildings are laid in
// `furnish`: the word its village houses are furnished under (assets/architecture/furnishing.json `swaps`)
const CAMP = { n: 6, off: 40, z: 22, lane: 7, gap: 2.5 };   // (tents; its first row this far west of the road out; its lane south of the wall and as wide; metres between two tents)
// THE BUILDINGS OF A STREET PLOT, each turned to face its street (`yaw`) and built once for each turn (2026-12-01, out
// of planTown): `dwelling(name, yaw)` a dwelling of the period (assets/architecture/dwellings), `civicDef(name, yaw)` a
// civic building in its finish (village/<name>, finishes/<name>), `workshop(trade, yaw)` the open-fronted
// village/workshop with the trade's room and sign, dressed as the period's workshops (workshopDress) -- each tried plot
// after plot until one fits, so the same turn is asked for again and again.
function streetBuilders(period, S) {
  const turned = new Map(), once = (k, make) => { if (!turned.has(k)) turned.set(k, make()); return turned.get(k); };
  return {
    dwelling: (name, yaw) => once(`dwellings/${name}|${yaw}`, () => archBuilding(`dwellings/${name}`, { params: { yaw } })),
    civicDef: (name, yaw) => once(`${civicPath(name)}|${yaw}`, () => archBuilding(civicPath(name), { finish: civicFinish(period, name), params: { yaw } })),
    workshop: (t, yaw) => once(`workshop|${t}|${yaw}`, () => archBuilding("village/workshop", { name: SHOP_NAMES[t], finish: workshopDress(period, S),
      params: { yaw, build: ["hall", "floor", "door", `trade ${t}`, `sign ${t}`] } })),
  };
}
export function planTown({ seed, BUILDINGS, riverZ, riverHW, quayZ, BASIN, bridgeX, groundR, style = null, period = null, fits = null }) {
  period = periodOf(period, seed);
  const S = periodStyle(seed, style, period), r = rng(seed * 13 + 5);
  const DW = period?.houses ?? null;
  const FURN = period?.furnish ? { furnish: period.furnish } : {};   // (the period's own furniture in the village's houses: furnishing.json `swaps`)
  // THE CIVIC BUILDINGS (periods.json town `civic`: a bath house -- the hamam, a balneum, the banya, the sento --, a
  // ballcourt, a granary): each in the first street plot it fits, turned to its street like a dwelling (village/<name>,
  // its finish finishes/<name>), in the order given; `civicQ` what is still to place, `civicOf` the house each took
  // (2026-12-01: the LARGEST FIRST, by footprint area -- each takes the first plot with the room, so a small one ahead of
  //  a large one took the plot only the large one fitted: the 11 x 10 m han behind the hamam and the sebil found none.
  //  The list's order no longer decides what fits; equal ones keep it)
  const { dwelling, civicDef, workshop } = streetBuilders(period, S);
  const area = (n) => { const [fx, fz] = civicDef(n, 0).footprint; return fx * fz; };
  const civicQ = [...(period?.civic ?? [])].map((n, i) => [n, area(n), i]).sort((a, b) => b[1] - a[1] || a[2] - b[2]).map(([n]) => n), civicOf = new Map();
  // THE WORKSHOPS of a town of dwellings (a dwelling has no shop front): the period's `trades` (false: none), else
  // DW_TRADES -- each an open-fronted village/workshop with the trade's room, in a street plot after the civic buildings
  const tradeQ = DW && period?.trades !== false ? [...(period?.trades ?? DW_TRADES)] : [];

  const sites = [], routes = [], flats = [], guards = [], left = { houses: 0, farms: 0, plots: 0 };   // (left: what found no ground to stand on)
  const bank = (x) => riverZ(x) + riverHW(x);                       // the south bank line
  const room = (def, X, Z) => {   // (a definition placed so its origin is at X, Z: whether its footprint fits)
    if (!fits) return true;
    const [ox, oz] = def.arch?.offset ?? [0, 0], [fw, fd] = def.footprint;
    return fits(X - ox - fw / 2, Z - oz - fd / 2, X - ox + fw / 2, Z - oz + fd / 2);
  };
  const BR = BUILDINGS.bridge, xB = bridgeX;
  const footS = riverZ(xB) + BR.halfL + BR.ramp;                    // where the bridge's south ramp meets the ground
  // THE FRAME: the main street east-west 30m south of the bridge's foot, the south street 36m beyond, the south wall
  // 26m beyond that; the west and east walls 62m and 70m from the bridge, open to the river at their north ends
  const zM = footS + 30, zS2 = zM + 36, ZS = zS2 + 26;
  const XW = xB - 62, XE = xB + 70;
  const xL = xB - 31, xE2 = xB + 44;                                // the two lanes between the streets
  const HW = 1.75;                                                  // a street's half width (the lanes 1.25)
  let nKey = 0;
  const key = (base) => `${base}${++nKey}`;
  // PLACE a building so its definition's ORIGIN lands at (X, Z): archBuilding centres a site on its bounding box, so the
  // site's middle is the origin moved by that box's offset (already in the turned frame)
  const place = (k, def, X, Z, extra = {}) => {
    BUILDINGS[k] = def;
    const [ox, oz] = def.arch?.offset ?? [0, 0];
    const s = { key: k, x: X - ox, z: Z - oz, bank: "south", ...extra };
    sites.push(s);
    return s;
  };
  // ...where its footprint has the room (room), else counted in `left.plots` and null: a plot of the open land
  const placeIf = (k, def, X, Z, extra) => room(def, X, Z) ? place(k, def, X, Z, extra) : (left.plots++, null);
  const doorOut = (s, d, reach = 1.3) => {   // the point just outside a site's door (the villagers' `out`: village-life.js)
    const [nx, nz] = doorNormal(d);
    return [s.x + d.x + nx * reach, s.z + d.z + nz * reach];
  };

  // ---- the houses along a street: a ROW fills the free stretches of one side of it, house after house, eaves-drip
  // alleys between them; `axis` "x" for a street running east-west at z = at, "z" for one north-south at x = at; `side`
  // -1 the north (or west) side, +1 the south (or east); every house faces the street; `deep` the most a period's
  // dwelling may reach back from the street's edge (a row behind it, a wall) -- a deeper one is passed over for another
  const houses = [];
  const row = ({ axis, at, side, from, to, gaps = [], hw = HW, deep = Infinity }) => {
    const yaw = axis === "x" ? (side < 0 ? 0 : 180) : (side < 0 ? 90 : -90);
    const free = [[from, to]];
    for (const [a, b] of gaps) for (let i = free.length - 1; i >= 0; i--) {
      const [u, v] = free[i];
      if (b <= u || a >= v) continue;
      free.splice(i, 1, ...[[u, a], [b, v]].filter(([p, q]) => q - p > 1));
    }
    for (const [u, v] of free) {
      const mine = [];
      let p = u;
      for (let tries = 0; tries < 6;) {   // (a house that will not fit: another kind or size, a few times, then the stretch is full)
        if (DW) {   // the period's dwelling: its footprint along the street and across it
          // (a civic building still to place: the FIRST of the queue with the room here, not only its head -- one that
          //  fits nowhere on this stretch no longer keeps the others off it)
          const fitsHere = (d) => { const [fx, fz] = d.footprint, al = axis === "x" ? fx : fz, ac = axis === "x" ? fz : fx; return p + al + .6 <= v && 1.2 + ac <= deep; };
          const ci = civicQ.findIndex((n) => fitsHere(civicDef(n, yaw)));
          const civic = civicQ.length ? civicQ[Math.max(ci, 0)] : undefined, trade = civic ? null : tradeQ[0] ?? null, name = civic ?? (trade ? "workshop" : pickW(r, DW));
          const def = civic ? civicDef(civic, yaw) : trade ? workshop(trade, yaw) : dwelling(name, yaw), [fx, fz] = def.footprint;
          const along = axis === "x" ? fx : fz, across = axis === "x" ? fz : fx, w = along + .6;
          if (p + w > v || 1.2 + across > deep) { tries++; continue; }
          mine.push({ kind: name, def, depth: across / 2, spec: { params: { W: along, D: across } }, axis, at, side, yaw, along: p + w / 2, hw });
          if (civic) civicOf.set(mine[mine.length - 1], civicQ.splice(civicQ.indexOf(civic), 1)[0]);
          else if (trade) mine[mine.length - 1].trade = tradeQ.shift();
          p += w + between(r, .8, 2.4);
          continue;
        }
        const kind = pickW(r, S.houses), spec = houseSpec(kind, r);
        const w = spec.params.W + 2 * .4;                                 // (its roof's verge each side)
        if (p + w > v) { tries++; continue; }
        mine.push({ kind, spec, axis, at, side, yaw, along: p + w / 2, hw });
        p += w + between(r, .3, 1.2) + (r() < .12 ? 2.2 : 0);           // an eaves-drip alley, now and then a passage to the yards
      }
      const spare = Math.max(0, v - (mine.length ? mine[mine.length - 1].along + mine[mine.length - 1].spec.params.W / 2 + .4 : u));
      mine.forEach((h, i) => { h.along += spare * (i + .5) / mine.length; });   // (what is left over, shared out between them)
      houses.push(...mine);
    }
  };
  // the square: north of the main street at the bridge's head, east of the bridge street
  const SQ = { x0: xB + HW + 1.5, x1: xB + 36, z0: footS + 3, z1: zM - HW - 1 };
  // the church: south of the main street facing the square, its tower (and door) toward the bridge street
  const CH = { x0: xB + HW + 1, x1: xB + 42, z0: zM + HW, z1: zM + 24 };
  // THE INN on the square's east side, facing it; a house of the eaves kind at its largest
  const INN = { W: 11, D: 9.5 };
  const lane = (x) => [x - 3, x + 3];
  row({ axis: "x", at: zM, side: -1, from: XW + 9, to: xB - HW - 1, gaps: [] });                                  // main street, north, west of the bridge
  // (a period's named inn -- the modern block over the cafe -- its own depth across the square's east side; else the eaves house's)
  // (`inn` names a dwelling, or a village asset of its own -- "village/thermopolium" -- dressed by finishes/<name>)
  const OWN_INN = !!ownAsset(period, "inn");   // (an inn of its own stands in any town, of dwellings or not)
  const innDef = (yaw) => OWN_INN ? civicDef(ownAsset(period, "inn"), yaw) : dwelling(period.inn, yaw);
  const innD = (DW || OWN_INN) && period.inn ? Math.max(INN.D, innDef(-90).footprint[0]) : INN.D;
  row({ axis: "x", at: zM, side: -1, from: SQ.x1 + innD + 3.5, to: XE - 9 });                                   // ...east of the square and the inn
  // (the block between the two streets: two rows back to back, half its depth each -- but a period's deep house, a
  //  domus or a siheyuan, may run through it from the main street, and the south street's row leaves a gap behind it)
  const BLOCK = zS2 - zM - 2 * HW, half = BLOCK / 2 - .5;
  row({ axis: "x", at: zM, side: 1, from: XW + 9, to: XE - 9, gaps: [lane(xL), [xB - HW - 1, CH.x1], lane(xE2)], deep: BLOCK - 2.4 });   // main street, south
  const through = houses.filter((h) => h.at === zM && h.side > 0 && h.def && 1.2 + 2 * h.depth > half)
    .map((h) => [h.along - h.spec.params.W / 2 - 1, h.along + h.spec.params.W / 2 + 1]);
  row({ axis: "x", at: zS2, side: -1, from: XW + 9, to: XE - 9, gaps: [lane(xL), [xB - HW - 1, xB + HW + 1], lane(xE2), ...through], deep: half });   // south street, north
  row({ axis: "x", at: zS2, side: 1, from: XW + 9, to: XE - 9, gaps: [[xB - HW - 1, xB + HW + 1]], deep: ZS - zS2 - HW - 3 });                  // south street, south (the wall behind)
  // the bridge street's west side, between the ramp's foot and the main street's corner house
  const corner = Math.max(...houses.filter((h) => h.at === zM && h.side < 0 && h.along < xB).map((h) => h.spec.params.D + 2 * (h.spec.params.j ?? 0)), 10);
  row({ axis: "z", at: xB, side: -1, from: footS + 2, to: zM - HW - 1.2 - corner - 1.5 });
  // (a town of town houses gives up a house on the main street for each civic building: the first whose plot has the room
  //  -- between its neighbours along the street, no deeper than the house)
  if (!DW) {
    const row0 = houses.filter((h) => h.at === zM && h.axis === "x").sort((a, b) => a.along - b.along);
    for (let i = 0; i < row0.length && civicQ.length; i++) {
      const h = row0[i], same = (q) => q.side === h.side, prev = row0.slice(0, i).reverse().find(same), next = row0.slice(i + 1).find(same);
      if (civicOf.has(prev) || civicOf.has(next)) continue;
      const lo = prev ? prev.along + prev.spec.params.W / 2 + .4 : -Infinity, hi = next ? next.along - next.spec.params.W / 2 - .4 : Infinity;
      const room = (d) => { const [fx, fz] = d.footprint; return h.along - fx / 2 - .3 >= lo && h.along + fx / 2 + .3 <= hi && fz <= h.spec.params.D + .5; };
      const k = civicQ.findIndex((n) => room(civicDef(n, h.yaw)));   // (the first of the queue this house has the room for)
      if (k < 0) continue;
      const def = civicDef(civicQ[k], h.yaw);
      Object.assign(h, { def, kind: civicQ[k], depth: def.footprint[1] / 2 }); civicOf.set(h, civicQ.splice(k, 1)[0]);
    }
  }

  // THE TRADES: shop fronts on the main street and the bridge street, one trade a house (a house 7m across or more: the
  // arch and the trade's furniture want the room) -- the same house, its ground storey opened to the street
  const shops = DW ? [] : some(r, houses.filter((h) => !civicOf.has(h) && (h.at === zM || h.axis === "z") && h.spec.params.W >= 7), TRADES.length - 1);   // (a dwelling has no shop front)
  TRADES.filter((t) => t !== "tavern-room").forEach((t, i) => {
    const h = shops[i]; if (!h) return;
    h.spec.build = h.spec.build.filter((b) => b !== "windows 0 front")   // (no shutters in the shop's arch: the front windows went with the wall)
      .map((b) => b === "walls 0" ? "walls 0 shop" : b === "door" ? "door shop" : b).concat("trade " + t, "sign " + t);
    h.trade = t;
  });
  // build them: each its own definition (params, build list, turned to its street), finished in the style
  for (const h of houses) {
    const P = h.spec.params, depth = h.def ? h.depth : P.D / 2 + (P.j ?? 0);   // (the jetty over the street on the upper storeys)
    const set = h.hw + 1.2 + depth;                          // front wall 1.2m back from the street's edge
    const [mx, mz] = h.axis === "x" ? [h.along, h.at + h.side * set] : [h.at + h.side * set, h.along];   // (its plot's middle)
    const [ox, oz] = h.def?.arch?.offset ?? [0, 0], X = mx + ox, Z = mz + oz;   // (a dwelling with more on one side, a crannog's walkway: its origin off the middle)
    // (QUOINS up the corners of a plastered or stone house -- not a framed one: drawn after its look)
    const look = h.def ? null : houseLook(S, h.kind, r);
    const quoins = look && h.kind !== "jettied" && ![look.ground, look.upper].some((l) => l.pattern.startsWith("timber/")) ? ["quoins", "quoins b"] : [];
    const plinth = h.kind === "stone" || h.def ? [] : [h.trade ? "plinth shop" : "plinth"];   // (a plinth of rough stone at the foot: not under a stone house)
    const def = h.def ?? archBuilding(`village/${h.kind}-house`, { name: h.trade ? SHOP_NAMES[h.trade] : "Town house",
      params: { ...P, ...FURN, yaw: h.yaw, build: [...h.spec.build, ...quoins, ...plinth] }, finish: houseFinish(S, { ...look, roof: roofAt(S, X, Z) }) });
    if (!room(def, X, Z)) { left.houses++; continue; }
    const s = civicOf.has(h) ? place(civicOf.get(h), def, X, Z, { role: "civic" })   // (no one's home: the bathers, the players come and go)
                           : place(key(h.trade ?? "house"), def, X, Z, { home: true, ...(h.trade ? { trade: h.trade } : {}) });   // (a shop's trade: a lamp by its door, nightglow.js)
    const d = def.doors?.[0];
    if (d) {   // its door on the street
      const o = doorOut(s, d, 1.3);
      routes.push({ w: 1.2, pts: [h.axis === "x" ? [o[0], h.at] : [h.at, o[1]], o] });
    }
  }
  {   // the inn: the eaves house at its largest, a cellar, the tavern room in front, facing the square (west)
    const spec = houseSpec("eaves", r, { trade: "tavern-room", cellar: true, big: true });
    Object.assign(spec.params, { W: INN.W, D: INN.D });
    // (a town of the period's dwellings: its inn one of them -- the guests still eat there; `inn` names which: the
    //  modern town's is the block over the cafe)
    const def = OWN_INN ? innDef(-90) : DW ? (period.inn ? innDef(-90) : dwelling(pickW(r, DW), -90)) : archBuilding("village/eaves-house", { name: "The Bridge Inn", params: { ...spec.params, ...FURN, yaw: -90, build: spec.build },
      finish: houseFinish(S, houseLook(S, "eaves", r)) });
    const X = SQ.x1 + 1.2 + (DW || OWN_INN ? def.footprint[0] : INN.D) / 2, Z = (SQ.z0 + SQ.z1) / 2;
    const s = place("tavern", def, X, Z, { home: true, role: "inn" });
    if (def.doors?.[0]) { const o = doorOut(s, def.doors[0], 1.3); routes.push({ w: 2, pts: [[o[0], zM], o] }); }   // along the square's east side from the main street
  }
  if (period?.church !== false) {   // the church: its west end (the tower) 3m from the bridge street, its north side (the nave's eave) 2.5m from the main street
    const def = archBuilding("village/church", { name: "Church", params: { build: churchBuild(S.church) }, finish: churchFinish(S) });
    BUILDINGS.church = def;
    const s = { key: "church", x: CH.x0 + 3 + def.footprint[0] / 2, z: zM + HW + 2.5 + def.footprint[1] / 2, bank: "south", role: "church" };
    sites.push(s);
    const o = doorOut(s, def.doors[0], 1.3);
    routes.push({ w: 2, pts: [[xB, o[1]], o] });
  }
  else if (period?.shrine && SHRINES()[period.shrine]) {   // ...or the period's own (periods.json town `shrine`): in the church's place, its gate to the street
    const sh = SHRINES()[period.shrine], def = archBuilding(`village/${sh.asset ?? period.shrine}`, { name: sh.name, finish: sh.finish, ...(sh.params ? { params: sh.params } : {}) });
    BUILDINGS.shrine = def;
    const s = { key: "shrine", x: CH.x0 + 3 + def.footprint[0] / 2, z: zM + HW + 2.5 + def.footprint[1] / 2, bank: "south", role: "shrine" };
    sites.push(s);
    if (def.doors?.[0]) { const o = doorOut(s, def.doors[0], 1.3); routes.push({ w: 2, pts: [[o[0], zM + HW], o] }); }
  }
  // the market and the fountain on the square (the village's own: stalls, the market cross, the fountain's bard)
  // (assets/architecture/village/market: the stalls are items; no cross in a town with no church)
  const noCross = (ASSETS.get("architecture/village/market")?.build ?? []).filter((b) => !b.startsWith("cross"));
  // (the period's wares, periods.json town `market` { the stall's ware: the period's } -- spices for cheese in Delhi:
  // village/market reads each stall's through its `sell_<ware>` word)
  const sells = Object.fromEntries(Object.entries(period?.market ?? {}).map(([k, v]) => [`sell_${k}`, v]));
  // (`square`: more of the square's own -- the stocks by the cross, the maypole -- village/market parts outside its
  //  default build, added where periods.json town `square` lists them)
  const mBase = period?.church === false && noCross.length ? noCross : null;
  const mBuild = period?.square?.length ? [...(mBase ?? ASSETS.get("architecture/village/market")?.build ?? []), ...period.square] : mBase;
  const mParams = { ...sells, ...(mBuild ? { build: mBuild } : {}) };
  BUILDINGS.market = archBuilding("village/market", { name: "Market", finish: marketFinish(S), ...(Object.keys(mParams).length ? { params: mParams } : {}) });
  place("market", BUILDINGS.market, SQ.x0 + 9, (SQ.z0 + SQ.z1) / 2 - 1.5, { square: true });
  const ownF = ownAsset(period, "fountain");   // (the period's: the lacus, the cesme, a roofed well -- the same 8 x 8 paving)
  // (under its own key: BUILDINGS.fountain, the village's, is shared -- a lazy entry kept for the next town planned;
  //  index.html finds a fountain by /fountain/ in the key)
  place(ownF ? `fountain-${ownF.split("/").pop()}` : "fountain", ownF ? civicDef(ownF, 0) : BUILDINGS.fountain, SQ.x1 - 7, (SQ.z0 + SQ.z1) / 2 + 2, { square: true });
  routes.push({ w: 2, pts: [[SQ.x1 - 7, zM], [SQ.x1 - 7, (SQ.z0 + SQ.z1) / 2 + 6.3]] });   // from the main street to the fountain's paving
  // the fisherman's hut on the bank, east of the square (its jetty over the water)
  // ...and the period's own on the bank west of the bridge (`bank`: the ghat, its steps down into the river -- its
  //  terrace's edge 1.5 m short of the bank line; the bank not levelled under it; Egypt's: village/shaduf-bank, its sweep out
  //  over the water). A bank asset's origin stands 3.5 m inland of the bank line: its own z -3.5 is the water's edge.
  { const ownB = ownAsset(period, "bank"); if (ownB) { const x = xB - 44; place(`bank-${ownB}`, civicDef(ownB, 0), x, bank(x) + 3.5, { level: false, role: "civic" }); } }
  { const fp = BUILDINGS.fisherHut.footprint, x = xB + 53; sites.push({ key: "fisherHut", x, z: bank(x) + 1 + fp[1] / 2, bank: "south" }); }

  // ---- THE WALL RING (buildTownWall)
  const { walkIn } = buildTownWall({ period, S, place, key, guards, bank, XW, XE, ZS, zM, xB });

  // ---- THE STREETS (paths.js draws them; the villagers walk them): gate to gate, the bridge to the south gate, the
  // lanes between; the door spurs were laid with the houses
  routes.push({ w: 2 * HW, pts: [[XW - 14, zM], [XE + 14, zM]] });
  routes.push({ w: 2 * HW, pts: [[xB, footS], [xB, ZS + 14]] });
  routes.push({ w: 3, pts: [[XW + 8, zS2], [XE - 8, zS2]] });
  routes.push({ w: 2.5, pts: [[xL, zM], [xL, zS2]] }, { w: 2.5, pts: [[xE2, zM], [xE2, zS2]] });
  // the town's ground: level from the river to past the south wall (the river keeps its bed: not `level`)
  flats.push({ x: (XW + XE) / 2, z: (Math.min(bank(XW), bank(XE)) + ZS) / 2, hx: (XE - XW) / 2 + 12, hz: (ZS - Math.min(bank(XW), bank(XE))) / 2 + 12 });

  // ---- THE CEMETERY (periods.json town `cemetery`: its grave styles, items/graves/grave): a walled ground outside the
  // south gate, east of the road out, its gate to the road (west) -- the Romans' tombs along their roads; one style
  // fills both halves of its rows, two share them (village/cemetery `graves <style> a|b`); where the land has room
  if (period?.cemetery?.length) {
    const st = period.cemetery, build = ["walls", "path", "gate", "mourner", `graves ${st[0]} a`, `graves ${st[1] ?? st[0]} b`];
    const def = archBuilding("village/cemetery", { name: "Cemetery", finish: ASSETS.get("finishes/cemetery"), params: { yaw: -90, build } });
    const [fx, fz] = def.footprint, X = xB + HW + 2 + fx / 2, Z = ZS + 5 + fz / 2;
    if (placeIf("cemetery", def, X, Z, { role: "civic" })) {
      routes.push({ w: 1.6, pts: [[xB, Z], [X - fx / 2, Z]] });   // (from the road to its gate)
      flats.push({ x: X, z: Z, hx: fx / 2 + 1, hz: fz / 2 + 1 });
    }
  }

  // (a period's own small village asset -- its old stones, its waymark, its wayside shrine -- built once a town key)
  const ownSmall = (k) => { const n = ownAsset(period, k); return n && (BUILDINGS[`${k}-${n}`] ??= archBuilding(`village/${n}`, { name: ASSETS.get(`architecture/village/${n}`)?.name ?? n })); };
  // ---- THE OLD STONES (periods.json town `ancient`: a stone circle, a dolmen, a menhir -- raised by the first farmers,
  // standing still): in the open land outside the south gate, west of the road out, as the cemetery is east of it
  { const def = ownSmall("ancient");
    if (def) {
      const [fx, fz] = def.footprint, X = xB - HW - 6 - fx / 2, Z = ZS + 10 + fz / 2;
      if (placeIf("ancient", def, X, Z, { bank: undefined, level: false })) flats.push({ x: X, z: Z, hx: fx / 2 + 1, hz: fz / 2 + 1 });   // (a ring on level turf)
    } }

  // ---- THE CAMP (periods.json town `camp`: tents, dwellings/<name> -- the legion's leather, the Bedouin's goat hair, a
  // fair's marquee): two rows of them facing each other across a lane, past the old stones
  if (period?.camp?.length) {
    const tents = Array.from({ length: CAMP.n }, (_, i) => period.camp[i % period.camp.length]);
    let X = xB - HW - CAMP.off;
    for (let i = 0; i < tents.length; i += 2) {
      const pair = [dwelling(tents[i], 0), dwelling(tents[i + 1], 180)], w = Math.max(...pair.map((d) => d.footprint[0]));
      X -= w / 2;
      pair.forEach((def, k) => {
        const Z = ZS + CAMP.z + (k ? 1 : -1) * (CAMP.lane / 2 + def.footprint[1] / 2);
        if (placeIf(key("camp"), def, X, Z, { bank: undefined, level: false })) flats.push({ x: X, z: Z, hx: def.footprint[0] / 2 + 1, hz: def.footprint[1] / 2 + 1 });
      });
      X -= w / 2 + CAMP.gap;
    }
  }

  // ---- THE FARMS over the river: longhouse farmsteads west of the bridge road and one east of the landing, each with
  // its fields, pens and orchard in rows behind it (one plot a row, or two side by side), a farm track along their doors
  // (the WINDMILL stands among the fields of the first farm, as the water mill stands by the river -- unless the
  // period has none: its town's `without`, assets/world/periods.json, drops those plots) -- the plots farmPlots, their
  // buildings buildFarmBuildings (the period's orchard grove among them)
  const FARMS = farmPlots(period, fits).map(({ dx, from, plots }) => ({ x: (from === "basin" ? BASIN.x : xB) + dx, plots }));
  const lf = longhouseFinish(S);
  buildFarmBuildings(BUILDINGS, period, S, r, FARMS);
  const siteOf = (k, X, Z, extra) => { const [ox, oz] = BUILDINGS[k].arch?.offset ?? [0, 0]; return { key: k, x: X - ox, z: Z - oz, ...extra }; };
  const footN = riverZ(xB) - BR.halfL - BR.ramp, trackZ = footN - 8;
  let trackW = xB, westEdge = Infinity, eastEdge = -Infinity;   // (westEdge: the last western farm's plots' west edge; eastEdge the last eastern's east edge)
  for (const F of FARMS) {
    // how far the plots reach either side of the farm's line: a pair stands 1.5 m out each way from it, each plot its own
    // width beyond -- not half their sum (the wider one on the east had the side track running inside its fence)
    const reach = (side) => Math.max(...F.plots.map((q) => q.length === 2 ? 1.5 + BUILDINGS[q[side > 0 ? 1 : 0]].footprint[0] : BUILDINGS[q[0]].footprint[0] / 2));
    const west = reach(-1), eastR = reach(1), east = F.x > BASIN.x;
    // (a farm west of another keeps its side track and the plots beyond it clear of that farm's: moved west if need be)
    if (!east && F.x + eastR + 3 > westEdge) F.x = westEdge - eastR - 3;
    if (east && F.x - west - 3 < eastEdge) F.x = eastEdge + west + 3;  // (and one east of another, east of it)
    if (F.x - west < -groundR + 6 || F.x + eastR > groundR - 6) continue;   // (a small world: no room this far out)
    const tz = east ? quayZ(F.x) : trackZ;                            // (the east farm fronts the quay road)
    const L = between(r, 16, 19, .5), B = between(r, 6.5, 7.5, .5);
    const def = DW ? dwelling(pickW(r, DW), 0) : archBuilding("village/longhouse", { name: "Longhouse", params: { L, B, ...FURN, pitch: Math.round(between(r, 46, 54, 1)) }, finish: lf });   // (the period's farmhouse)
    // (its south face 2.5 m short of the track: the longhouse by its breadth, a period's dwelling by its own footprint --
    //  set back by the longhouse's it stood across the track, a domus or a siheyuan twice as deep)
    const Zh = DW ? tz - 2.5 - def.footprint[1] / 2 + (def.arch?.offset?.[1] ?? 0) : tz - 2.5 - B / 2 - .7;
    if (!room(def, F.x, Zh)) { left.farms++; continue; }
    const s = place(key("longhouse"), def, F.x, Zh, { bank: undefined, home: true });
    const d = def.doors?.find((q) => q.z > 0) ?? def.doors?.[0];
    if (d) { const o = doorOut(s, d, 1.3); routes.push({ w: 1.2, pts: [[o[0], tz], o] }); }
    let z = s.z - def.footprint[1] / 2 - 3;
    for (const q of F.plots) {
      const fps = q.map((k) => BUILDINGS[k].footprint), deep = Math.max(...fps.map((f) => f[1]));
      // (`plot`: a farm's; `farm`: land the farmers work -- a field, the currants, the orchard -- not a yard or the hives)
      const tag = (k) => ({ plot: true, ...(BUILDINGS[k].crop || BUILDINGS[k].plants || BUILDINGS[k].farm ? { farm: true } : {}) });
      const plot = (k, X, Z) => { if (room(BUILDINGS[k], X, Z)) sites.push(siteOf(k, X, Z, tag(k))); else left.plots++; };
      if (q.length === 1) plot(q[0], F.x, z - fps[0][1] / 2);
      else q.forEach((k, j) => plot(k, F.x + (j ? 1 : -1) * (fps[j][0] / 2 + 1.5), z - fps[j][1] / 2));
      z -= deep + 3;
    }
    routes.push({ w: 1.2, pts: [[F.x + eastR + 1.5, tz], [F.x + eastR + 1.5, z + 2]] });   // along the farm's side, past its plots
    if (!east) { trackW = Math.min(trackW, F.x - west); westEdge = F.x - west; } else eastEdge = F.x + eastR;
  }
  // (a small asset's centre off a 2 m road's middle line, along axis a (0: x, 1: z): its own half width off the road's
  //  edge -- 1 m out -- and a step, at least 1.8 m: a jizo or a fingerpost at 1.8, a stela or the qubba further)
  const setBack = (def, a) => Math.max(1.8, 1.15 + (def?.footprint?.[a] ?? 0) / 2);
  if (trackW < xB) {
    routes.push({ w: 2, pts: [[xB, footN + .5], [xB, trackZ], [trackW, trackZ]] });   // the farm track from the bridge's foot
    // the WAYMARK at its corner, off both ways (the road's and the track's half widths and a step): periods.json town
    // `waymark`, a village asset -- the fingerpost (an arm back to the bridge, one along the track), the Roman milestone
    const wd = ownSmall("waymark"), [wmX, wmZ] = [xB + setBack(wd, 0), trackZ - setBack(wd, 1)];
    if (wd) placeIf(key("waymark"), wd, wmX, wmZ, { bank: undefined, level: false });
  }
  // the WAYSIDE: a roadside shrine east of the bridge road, between the bridge's foot and the track's corner, facing the
  // road (periods.json town `wayside`: the herm, the Bildstock, the jizo)
  const wsd = ownSmall("wayside"), wsX = xB + setBack(wsd, 0);
  if (wsd) placeIf(key("wayside"), wsd, wsX, footN - 4, { bank: undefined, level: false });

  // (walkIn: the wall-walk's middle, in from the wall's line toward the town -- between the field parapet's inner face and
  //  the town-side rail -- where the watchman and the sentry walk, index.html)
  if (civicQ.length) left.civic = [...civicQ];   // (a civic building no plot had the room for: named, not dropped unsaid)
  return { style: S, sites, routes, flats, guards, left, frame: { xB, zM, zS2, ZS, XW, XE, xL, xE2, footS, square: SQ, walkIn, ring: period?.ring !== false } };
}
// the village church's tops (STYLES' `church` weights, periods.json town `churchTop`): the tower's parts for each
export const CHURCH_TOPS = { spire: ["spire", "cross"], pyramid: ["pyramid", "cross pyramid"], saddleback: ["saddleback"],
                             onion: ["onion base", "onion drum", "onion"],
                             dome: ["onion base", "onion drum", "byz dome", "byz cross", "byz cross arm"], battlements: ["battlement roof", "battlements", "battlements x"] };
function churchBuild(top) {
  const base = ["nave", "nave floor", "chancel north", "chancel south", "chancel east", "chancel floor", "nave roof", "chancel roof",
                "tower", "tower courses", "tower floor", "tower stair", "seating", "altar", "door",
                "graves stone", "graves cross", "graves kerb"];   // (the churchyard: items/graves/grave)
  return [...base, ...CHURCH_TOPS[top]];
}
