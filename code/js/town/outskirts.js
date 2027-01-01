// THE OUTSKIRTS (2026-12-30): a period's own sites in the open land (periods.json town `outskirts`: village/<name> -- the
// coach yard, the railway, the flea market; code/tools/archgen/outskirts.py), each laid where the world still has room once
// the town, the monument and the mine stand: as near the town as it goes, on dry ground as level as can be had, turned
// whichever way fits. A world too small or too hilly for one goes without it.

const LAY = { step: 8, gap: 5, shore: 5, fall: 3.5, share: .04, slope: 12, proud: .05 };   // (metres: the search's grid; free ground round a site; from the water; the most its ground may fall across it, and as much more a metre of its length; how much farther a metre of fall is worth going)

// a rectangle's points on a grid of about `d` metres, its edges included
function* pointsOf([x0, z0, x1, z1], d) {
  const nx = Math.max(1, Math.ceil((x1 - x0) / d)), nz = Math.max(1, Math.ceil((z1 - z0) / d));
  for (let i = 0; i <= nx; i++) for (let j = 0; j <= nz; j++) yield [x0 + (x1 - x0) * i / nx, z0 + (z1 - z0) * j / nz];
}
const meet = (a, b) => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];

// where a footprint w by d can stand: the best of the free places as { x, z, y (its level), cost }, or null
function bestPlace([w, d], { ground, wet, busy, R, near }) {
  let best = null;
  const g = LAY.gap, reach = R - Math.hypot(w, d) / 2, fall = LAY.fall + LAY.share * Math.max(w, d);
  for (let x = -reach; x <= reach; x += LAY.step) for (let z = -reach; z <= reach; z += LAY.step) {
    const far = Math.hypot(x - near[0], z - near[1]);
    if (Math.hypot(x, z) > reach || (best && far >= best.cost)) continue;
    const box = [x - w / 2 - g, z - d / 2 - g, x + w / 2 + g, z + d / 2 + g];
    if (busy.some((b) => meet(b, box))) continue;
    let lo = Infinity, hi = -Infinity, dry = true;
    for (const [px, pz] of pointsOf(box, 10)) {
      if (wet(px, pz) < LAY.shore) { dry = false; break; }
      const y = ground(px, pz); lo = Math.min(lo, y); hi = Math.max(hi, y);
      if (hi - lo > fall) break;
    }
    const cost = far + LAY.slope * (hi - lo);
    if (dry && hi - lo <= fall && (!best || cost < best.cost)) best = { x, z, y: (lo + hi) / 2, cost };
  }
  return best;
}

// names: the sites, the largest laid first; make(name, yaw, lift) its building, on land `lift` high; busy: the rectangles taken [x0, z0, x1, z1] (each
// site laid is added); ground(x, z), wet(x, z) the land's height and the distance to water; R the land's radius; near
// the point they keep close to -> { laid: [{ name, def, x, z, y }], left: the names that found no room }
export function placeOutskirts({ names, make, busy, ...land }) {
  const laid = [], left = [];
  const area = (n) => { const [w, d] = make(n, 0).footprint; return w * d; };
  for (const [name] of names.map((n) => [n, area(n)]).sort((a, b) => b[1] - a[1])) {
    const best = [0, 90].map((yaw) => { const def = make(name, yaw), at = bestPlace(def.footprint, { busy, ...land }); return at && { name, yaw, def, ...at }; })
      .filter(Boolean).sort((a, b) => a.cost - b.cost)[0];
    if (!best) { left.push(name); continue; }
    const [w, d] = best.def.footprint;
    busy.push([best.x - w / 2, best.z - d / 2, best.x + w / 2, best.z + d / 2]);
    laid.push({ ...best, def: make(name, best.yaw, best.y + LAY.proud) });
  }
  return { laid, left };
}
