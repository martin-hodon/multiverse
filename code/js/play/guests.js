// BEASTS CALLED UP (2026-12-31): a creature that was not in the world a moment ago stands by you -- a mount to ride, or the body
// you play in. A few at a time: past MOST the one longest unused goes again.
//
//   const guests = createGuests({ enroll, dismiss, free, held })
//     enroll(def, spot) -> its entry { w, a, def }      put into the world (index.html: a herd of its own, a wanderer)
//     dismiss(entry)                                     and taken out again
//     free(x, z, r) -> bool                              open, dry ground, r metres round
//     held(entry) -> bool                                someone is on it now
//   guests.call(def, { x, z, yaw }, room, key, mount) -> entry, or null: nowhere near is there room for it
//   guests.at(def, spot, key, mount) -> entry            on this very spot (a peer's; the one you become)
//   guests.get(key), guests.drop(entry), guests.list
const MOST = 4;
const RINGS = [0, 2.5, 5.5, 10], ROUND = [0, .5, -.5, 1, -1, 1.6, -1.6, 2.4, -2.4, 3.1];   // m farther off; rad to either side of the way you look

export function createGuests({ enroll, dismiss, free, held }) {
  const list = [];
  const drop = (g) => { const i = list.indexOf(g); if (i >= 0) { list.splice(i, 1); dismiss(g); } };
  const at = (def, spot, key, mount = true) => {
    for (const g of list.filter((q) => q.mount && !held(q)).slice(0, Math.max(0, list.length + 1 - MOST))) drop(g);
    const g = Object.assign(enroll(def, spot, mount), { key, mount });
    list.push(g);
    return g;
  };
  return {
    list, drop, at, get: (key) => list.find((g) => g.key === key),
    call(def, you, room, key, mount) {
      for (const more of RINGS) for (const turn of ROUND) {
        const a = you.yaw + turn, d = room + 2 + more, x = you.x - Math.sin(a) * d, z = you.z - Math.cos(a) * d;
        if (free(x, z, room)) return at(def, { x, z, yaw: a }, key, mount);
      }
      return null;
    },
  };
}
