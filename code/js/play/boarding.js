// OUT OF THE WATER, ABOARD: a swimmer beside anything afloat that has a floor -- a canoe, a barge, a ship under way -- climbs
// its side onto the nearest place there one can stand, hand over hand, carried along with it meanwhile.
//   const boarding = createBoarding({ movers, bedsOf, collides })
//   boarding.reach(x, z)       the climb there is from here, or null: { k, from, over, to }
//   boarding.start(climb)      then, every frame until it is done:
//   boarding.step(dt)          -> { x, y, z, turn } where the climber's feet are (turn: how far the ship has turned him), or null
const ARM = 1.3, UP = 1.7, OVER = 1.4, RIM = .15;   // m from the side one still reaches it; m/s up it and in over the rail; m over the rail

export function createBoarding({ movers, bedsOf, collides }) {
  let now = null;
  const local = (k, x, z) => { const dx = x - k.body.position.x, dz = z - k.body.position.z, c = Math.cos(k.yaw), s = Math.sin(k.yaw); return [dx * c - dz * s, dx * s + dz * c]; };
  const world = (k, [lx, lz]) => { const c = Math.cos(k.yaw), s = Math.sin(k.yaw); return [k.body.position.x + lx * c + lz * s, k.body.position.z - lx * s + lz * c]; };
  const within = (v, h) => Math.max(-h, Math.min(h, v));
  // from the side toward the middle line: the first place with a floor and room for a body
  function landing(k, lx, side) {
    for (let z = k.halfW - .1; z > -.1; z -= .2) for (const y of bedsOf(k, lx, side * z).sort((a, b) => a - b)) {
      const [x, wz] = world(k, [lx, side * z]); if (!collides(x, wz, y)) return { at: [lx, side * z], y: y - k.body.position.y };
    }
    return null;
  }
  return {
    get active() { return !!now; },
    reach(x, z) {
      let best = null;
      for (const k of movers) {
        if (k.ramp || !k.carry) continue;
        const [lx, lz] = local(k, x, z), d = Math.hypot(lx - within(lx, k.halfL), lz - within(lz, k.halfW));
        if (d > ARM || (best && d >= best.d)) continue;
        const side = lz < 0 ? -1 : 1;
        for (const back of [.95, .8, .6, .35]) {   // (at the bow or the stern: farther along, where she is broad enough)
          const to = landing(k, within(lx, k.halfL * back), side);
          if (to) { best = { k, d, from: [lx, lz], to }; break; }
        }
      }
      return best;
    },
    start({ k, from, to }, y) {
      const foot = y - k.body.position.y, rail = Math.max(to.y, k.top + (k.side ?? 0)) + RIM;
      now = { k, from, to, foot, rail, t: 0, up: Math.max(.2, (rail - foot) / UP), over: Math.max(.3, Math.hypot(to.at[0] - from[0], to.at[1] - from[1]) / OVER), yaw: k.yaw };
    },
    step(dt) {
      if (!now) return null;
      const { k, from, to, foot, rail, up, over } = now; now.t += dt;
      const a = Math.min(1, now.t / up), b = Math.max(0, Math.min(1, (now.t - up) / over)), at = [0, 1].map((i) => from[i] + (to.at[i] - from[i]) * b);
      const [x, z] = world(k, at), y = k.body.position.y + (b > 0 ? rail + (to.y - rail) * b * b : foot + (rail - foot) * a), turn = k.yaw - now.yaw;
      now.yaw = k.yaw; if (b >= 1) now = null;
      return { x, y, z, turn: Math.atan2(Math.sin(turn), Math.cos(turn)) };
    },
  };
}
