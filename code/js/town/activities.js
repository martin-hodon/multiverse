// THE PIECES OF A GAME BESIDES ITS PLAYERS' MOVES (sports.js has those): who plays it and in what, the ball (or the rope,
// the disc, the wrestlers' sand ring), the goals -- shared by the world (index.html sport) and the asset viewer
// (assets.html: activities/sports), so both show one game. A field's frame: u along it, v across; W(u, v) -> [x, z].
import { blockMesh } from "../engine/blocks.js";

// the leisure dress of a period whose everyday wear is work wear (people.js outfitFor `dress`)
export const LEISURE = { modern: { man: ["casual"], woman: ["dress", "casual"] }, industrial: { man: ["gentleman"], woman: ["lady"] } };

// (the games played by men alone; wrestling's two in the ring, its onlookers anyone)
const MEN = new Set(["football", "kemari", "ulama", "tug", "discus", "gorodki", "archery", "kabaddi"]);
export const playerKind = (kind, i) => MEN.has(kind) || (kind === "wrestle" && i < 2) ? "man" : undefined;

// the sides' colours: today a shirt of the side's own over shorts; before, a sash across the chest over the day's
//  clothes (scarlet and woad) -- the keeper's own colour among his side's in either (sports.js: players 0..2 side 0)
const F = (c) => ({ main: { pattern: "fabrics/" + c.split(":")[0], palette: c.split(":")[1] } });
export function sportKit(kind, i, n, period) {
  if (kind === "ulama") return { wear: [   // (the ballplayer: a loincloth, and the thick hide yoke round the hips the ball comes off)
    { garment: "loincloth", params: {}, fabrics: F("plain:cotton-white") },
    { garment: "belt", params: { pouch: 0 }, fabrics: F(i < n / 2 ? "leather:leather-red" : "leather:leather-dark") }] };
  if (kind === "wrestle" && i < 2) return { wear: ["indian", "egyptian", "greek", "roman"].includes(period)   // (the kushti wrestler in his langot, Beni Hasan's and the palaestra's loincloth; the Ottoman's kispet, oiled leather breeches)
    ? [{ garment: "loincloth", params: {}, fabrics: F(i ? "plain:cotton-white" : "plain:scarlet") }]
    : [{ garment: "breeches", params: {}, fabrics: F(i ? "leather:leather-dark" : "leather:leather-tan") }] };
  if (kind === "kabaddi") return { dress: LEISURE, add: [{ garment: "sash", params: {}, fabrics: F(i < n / 2 ? "plain:scarlet" : "plain:woad") }] };   // (kabaddi: a side's sash)
  if (kind !== "football") return { dress: LEISURE };
  const side = i < n / 2 ? 0 : 1, keeper = i % (n / 2) === 0;
  if (period === "modern") return { wear: [
    { garment: "t-shirt", params: {}, fabrics: F(keeper ? (side ? "plain:tee-green" : "plain:hivis-yellow") : side ? "plain:viking-blue" : "plain:tee-red") },
    { garment: "shorts", params: {}, fabrics: F(side ? "plain:cotton-white" : "plain:navy") },
    { garment: "sneakers", params: {}, fabrics: F("leather:sneaker-white") }] };
  return { dress: LEISURE, add: [{ garment: "sash", params: {}, fabrics: F(keeper ? "plain:wool-white" : side ? "plain:woad" : "plain:scarlet") }] };
}

// the goals: two posts and a bar -- whitewashed now, plain wood before (null: a game without)
export function goalsMesh(game, W, groundH, yaw, period) {
  if (!game.goals) return null;
  const B = [], wood = period === "modern" || period === "industrial" ? [.95, .95, .92] : [.55, .42, .28];
  for (const [gu, hw] of game.goals) {
    for (const sgn of [-1, 1]) { const [x, z] = W(gu, sgn * hw); B.push({ at: [x, groundH(x, z) + .9, z], size: [1.8, .1, .1], tilt: Math.PI / 2, shape: "log", colour: wood, ends: wood }); }
    const [x, z] = W(gu, 0); B.push({ at: [x, groundH(x, z) + 1.8, z], size: [2 * hw + .1, .1, .1], yaw: yaw + Math.PI / 2, shape: "log", colour: wood, ends: wood });
  }
  return blockMesh(B, "goals");
}

// the ball, or what stands for it: tug-of-war's ROPE (hemp along the game's axis, a red rag tied at its middle -- the
// mesh moves with the middle), the wrestlers' RING of sand, a flying disc, a discus; nothing for a game of props alone
export function ballMesh(kind, game, yaw, period) {
  const bc = { football: period === "modern" ? [.96, .96, .94] : [.66, .46, .27], kemari: [.93, .9, .84], ulama: [.16, .13, .1], skittles: [.42, .28, .16] }[kind] ?? [.72, .3, .2];   // (ulama's: solid rubber, near black)
  if (kind === "tug") return blockMesh([{ at: [0, 0, 0], size: [game.size[0] - 1.6, .04, .04], yaw, shape: "log", colour: [.66, .55, .36], ends: [.6, .5, .32] },
                                       { at: [0, -.1, 0], size: [.07, .2, .03], yaw, colour: [.78, .14, .1] }], "rope");
  if (kind === "gorodki" || kind === "archery" || kind === "patolli" || kind === "kabaddi") return null;   // (its pins, bats and square are `props`)
  if (kind === "wrestle") return blockMesh([{ at: [0, 0, 0], size: [.04, 6.6, 6.6], tilt: Math.PI / 2, shape: "log", colour: [.74, .6, .42], ends: [.74, .6, .42] },   // (the ring: sand spread on the green,
                                            { at: [0, .012, 0], size: [.04, 5.6, 5.6], tilt: Math.PI / 2, shape: "log", colour: [.8, .67, .48], ends: [.8, .67, .48] }], "ring");   //  raked paler in the middle: discs)
  if (kind === "frisbee") return blockMesh([{ at: [0, 0, 0], size: [.27, .035, .27], shape: "ball", colour: [.98, .45, .12] }], "disc");   // (an orange flying disc)
  if (kind === "discus") return blockMesh([{ at: [0, 0, 0], size: [.22, .045, .22], shape: "ball", colour: [.62, .45, .22] }], "discus");   // (bronze, flat)
  const s = kind === "football" || kind === "ulama" || kind === "skittles" ? .22 : .18, B = [{ at: [0, 0, 0], size: [s, s, s], shape: "ball", colour: bc }];
  // (2026-12-04: what each is made of, to be seen as it rolls -- rollBall turns it. A MODERN FOOTBALL: white, its twelve
  //  black pentagons at an icosahedron's corners -- each a dark ball sunk in it, a disc showing; an OLD ONE: a pig's
  //  bladder in a leather case, its two seams crossing round it -- dark rings, discs a hair wider than the ball; the
  //  KEMARI's deerskin: white, the waist seam round it where its two halves are sewn)
  if (kind === "football" && period === "modern") {
    const f = (1 + Math.sqrt(5)) / 2, n = Math.hypot(1, f), p = s * .4, d = s * .5 - p * .32;
    for (const [a, b] of [[1, f], [1, -f], [-1, f], [-1, -f]]) for (const v of [[0, a, b], [a, b, 0], [b, 0, a]])
      B.push({ at: v.map((c) => c / n * d), size: [p, p, p], shape: "ball", colour: [.08, .08, .09] });
  } else if (kind === "football") {   // (two seams crossing: great circles in the xy and yz planes)
    seamBeads(B, s, (a) => [Math.cos(a), Math.sin(a), 0], [.2, .12, .06]); seamBeads(B, s, (a) => [0, Math.sin(a), Math.cos(a)], [.2, .12, .06]);
  } else if (kind === "kemari") {   // (the waist seam: round the middle)
    seamBeads(B, s, (a) => [Math.cos(a), 0, Math.sin(a)], [.5, .38, .26]);
  }
  const m = blockMesh(B, "ball"); m.userData.rolls = s / 2; return m;   // (rolls: its radius -- only a ball rolls: not the rope, the ring, a disc)
}
// a SEAM round a ball of diameter s: a ring of small stitch beads on its face, along the great circle `at(angle)` gives
// (not a disc: one wider than the ball, face-on, hides the whole ball)
function seamBeads(B, s, at, colour, n = 22) {
  const r = s * .5 - .003, b = s * .1;
  for (let k = 0; k < n; k++) B.push({ at: at(k / n * Math.PI * 2).map((c) => c * r), size: [b, b, b], shape: "ball", colour });
}
// ROLLING: the ball turned by how far it has gone since the last frame -- about the level axis across its way (a
// rolling ball's own turn: distance over radius); in the air it keeps turning as it goes
export function rollBall(m) {
  const r = m?.userData.rolls; if (!r) return;
  const p = m.position, q = m.userData.last;
  if (q) {
    const dx = p.x - q.x, dz = p.z - q.z, d = Math.hypot(dx, dz);
    if (d > 1e-4 && d < 3) { m.userData.axis ??= p.clone(); m.userData.axis.set(dz / d, 0, -dx / d); m.rotateOnWorldAxis(m.userData.axis, d / r); }
    q.copy(p);
  } else m.userData.last = p.clone();
}
// a moving prop (gorodki's pins and bats, patolli's pebbles): a log unless it says -- "box", "ball"
export const propMesh = (q) => blockMesh([{ at: [0, 0, 0], size: q.size, shape: q.shape ?? "log", colour: q.colour, ends: q.ends }], "prop");
// the fixed ones (kabaddi's chalk lines) on level ground at height h: one mesh
export const linesMesh = (props, W, h, yaw) => blockMesh(props.filter((q) => q.fixed).map((q) => {
  const lx = q.size[0] > q.size[2], [x, z] = W(q.x, q.z);
  return { at: [x, h + .015 - q.size[1] / 2 + q.y, z], size: [lx ? q.size[0] : q.size[2], q.size[1], lx ? q.size[2] : q.size[0]], yaw: q.yaw + yaw + (lx ? 0 : Math.PI / 2), colour: q.colour, ends: q.ends };
}), "lines");
