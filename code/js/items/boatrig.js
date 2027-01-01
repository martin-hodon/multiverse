// THE ROWER'S RIG (2026-12-01): where a boat's one rower sits and what is about him -- the fisherman's boat in
// index.html, set on the water by its WATERLINE marker (a hull drawn from its stern, x = 0 .. L, the same as one drawn
// about its middle). Read from a built item (items.js buildItem: its markers and bounds), in the frame of the hull
// moved so its waterline is at the origin:
//   seat      the thwart [x, y, z] (sitAt takes its y)
//   oarlock   [x, y, z]: the starboard one; the port one is z mirrored
//   rod       the rod's butt in his hands, out over the starboard gunwale
//   lamp      the lantern at the stern
//   floor     the bottom boards' height, and `rail` the gunwale's (its `gangplank` marker: deck, at)
//   boards    the bottom boards' half length and half breadth (a fisherman struck down lies on them)
// The boat's own `rower` marker (at: the seat; data: oarlock, rod, lamp, boards) says it; a boat without one gets it
// from its `helm` (the aft seat, at least .2 above the water) and its breadth.
export function boatRig(built) {
  const mk = (role) => built?.markers?.find((m) => m.role === role), WL = mk("waterline")?.at ?? [0, 0, 0];
  const sh = (p) => [p[0] - WL[0], p[1] - WL[1], p[2] - WL[2]], RW = mk("rower"), HM = mk("helm");
  const lo = built?.bounds?.lo ?? [-2.35, -.34, -.75], hi = built?.bounds?.hi ?? [2.55, .58, .75], half = hi[2] - WL[2];
  const PL = mk("gangplank"), side = { floor: PL ? (PL.data.deck ?? 0) - WL[1] : .05, rail: PL ? PL.at[1] - WL[1] : half * .4 };
  if (RW) return { ...side, waterline: WL, seat: sh(RW.at), oarlock: [...sh(RW.data.oarlock).slice(0, 2), RW.data.oarlock[2]],
                   rod: sh(RW.data.rod), lamp: sh(RW.data.lamp), boards: RW.data.boards };
  const st = HM ? sh(HM.at) : [-.7, .25, 0]; st[1] = Math.max(st[1], .2);
  const beam = hullBeam(built, WL, st) ?? half;   // (the hull's own breadth there: not a paddle's, an outrigger's)
  return { ...side, waterline: WL, seat: st, oarlock: [st[0] - .3, st[1] + .05, beam * .97], rod: [st[0], st[1] + .2, beam * .6],
           lamp: [lo[0] - WL[0] + .25, st[1] + .6, 0], boards: [(hi[0] - lo[0]) * .37, beam * .8] };
}

// THE HULL'S HALF BREADTH at the seat: the item's vertices within .3 of the seat's x, from just under the water to
// half a metre over the seat, their |z| sorted, walked outward from the middle one -- the first gap of more than .3 m ends the hull (an
// outrigger's float, an oar laid out, a kayak's paddle across it lie beyond one). null: nothing there
export function hullBeam(built, WL, seat) {
  const zs = [];
  for (const g of built?.groups ?? []) for (let i = 0; i < g.pos.length; i += 3) {
    const x = g.pos[i] - WL[0], y = g.pos[i + 1] - WL[1];
    if (Math.abs(x - seat[0]) < .3 && y > -.1 && y < seat[1] + .5) zs.push(Math.abs(g.pos[i + 2] - WL[2]));
  }
  if (!zs.length) return null;
  zs.sort((a, b) => a - b);
  let k = zs.length >> 1, w = zs[k];   // (from the middle of them: a sternpost or a rudder on the keel is a few)
  for (; k < zs.length; k++) { if (zs[k] - w > .3) break; w = zs[k]; }
  return w;
}
