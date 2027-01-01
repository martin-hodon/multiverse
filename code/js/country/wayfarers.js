// PEOPLE ON THE ROADS between the country's places (docs/country.md): a few, always some way off on the roads round the traveller,
// going one way or the other; one left behind is dealt out anew farther on.
//   const wayfarers = createWayfarers({ land, cast, groundH })     cast: [{ an, pace, gait }] (walk.js)
//   wayfarers.update(eye, dt, { night, held })     held: the one the traveller is talking to: they stand and look at him
//   wayfarers.near(eye, m) -> the nearest of them within m, or null
// Pure: openWay(road) -> its points off the bridge, [[x, z, y], ...]
import { stand, walk, turn, facing } from "./walk.js";

const SHOWN = [110, 260], LET_GO = 330, KERB = 1.6, NIGHT = .25;   // (m from the traveller: dealt out between, taken up past; m right of the road's middle; the share of them about at night)
const ON_BRIDGE = 5;                                               // (a road's points that belong to its bridge: land.js roadOf)

export function openWay({ id, bridge, pts }) {
  if (id.includes("/")) return [];   // (a town's street: townsfolk.js)
  return id.endsWith("+") ? pts.slice(ON_BRIDGE) : bridge ? pts.slice(0, -ON_BRIDGE) : pts;
}

export function createWayfarers({ land, cast, groundH }) {
  let acc = 0;
  for (const f of cast) f.an.hidden = true;
  const spot = ({ pts, k, dir }) => {   // beside the road's point k, on the right hand of who goes along `dir`
    const a = pts[Math.max(0, k - 1)], b = pts[Math.min(pts.length - 1, k + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    return [pts[k][0] - (b[1] - a[1]) / l * KERB * dir, pts[k][1] + (b[0] - a[0]) / l * KERB * dir];
  };
  function deal(f, eye) {
    const far = SHOWN[1], ways = [...land.roadsIn(eye.x - far, eye.z - far, eye.x + far, eye.z + far)].map(openWay).filter((p) => p.length > 4), some = [];
    for (const pts of ways) pts.forEach(([x, z], k) => { const d = Math.hypot(x - eye.x, z - eye.z); if (d > SHOWN[0] && d < far && k + 1 < pts.length) some.push([pts, k]); });
    if (!some.length) return;
    const [pts, k] = some[Math.floor(Math.random() * some.length)];
    f.way = { pts, k, dir: Math.random() < .5 ? 1 : -1 };
    stand(f, spot(f.way), 0, groundH); on(f); f.h = f.an.rotY = facing(f, ...spot(f.way)); f.an.hidden = false;
  }
  const on = (f) => { const w = f.way; if (!w.pts[w.k + w.dir]) w.dir = -w.dir; w.k += w.dir; };   // (at its end: back again)
  return {
    cast,
    near(eye, m) { let best = null; for (const f of cast) { const d = f.an.hidden ? m : Math.hypot(f.x - eye.x, f.z - eye.z); if (d < m) { m = d; best = f; } } return best; },
    update(eye, dt, { night = false, held = null } = {}) {
      const s = Math.min(dt, .1); if (held) { held.an.ampT = 0; held.moving = false; turn(held, facing(held, eye.x, eye.z), s); }
      for (const f of cast) if (f !== held && !f.an.hidden && walk(f, spot(f.way), s, groundH)) on(f);
      if ((acc += dt) < 1) return; acc = 0;
      cast.forEach((f, i) => { if (!f.an.hidden && Math.hypot(f.x - eye.x, f.z - eye.z) > LET_GO) f.an.hidden = true; if (f.an.hidden && (!night || i < cast.length * NIGHT)) deal(f, eye); });
    },
  };
}
