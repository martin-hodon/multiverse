// WHAT THE TRAVELLER HAS FOUND: the places of the country (country/land.js) come into on foot, kept for this world in the
// browser's storage.
//   const finds = createFinds({ land, key, onArrive(place, first) })     key: this world's own; first: found just now
//   finds.update(eye, t)        finds.has(place)        finds.count()
//   finds.tell(place)           heard of: it is on the map by its name       finds.knows(place): found or heard of
//   finds.here                  the place the traveller is at, or null
//   finds.goal                  a place to be led to (atlas.js sets it; reached: null again), or null
const NEAR = 26, EVERY = .5, AGAIN = 90;   // (m from its edge that is there; s between two looks; s away before it is named again)

// a set of names kept in the browser's storage (none: for this visit)
function kept(store) {
  let all = new Set(); try { all = new Set(JSON.parse(localStorage.getItem(store) ?? "[]")); } catch { /* */ }
  return { get size() { return all.size; }, has: (k) => all.has(k), add(k) { all.add(k); try { localStorage.setItem(store, JSON.stringify([...all])); } catch { /* */ } } };
}

export function createFinds({ land, key, onArrive }) {
  const left = new Map(), found = kept("bannerfield-found:" + key), told = kept("bannerfield-told:" + key); let here = null, last = -1e9;
  const finds = {
    goal: null,
    has: (p) => found.has(p.id), count: () => found.size,
    tell: (p) => told.add(p.id), knows: (p) => found.has(p.id) || told.has(p.id),
    get here() { return here; },
    update(eye, t) {
      if (t - last < EVERY) return; last = t;
      const p = land.placesIn(eye.x - NEAR, eye.z - NEAR, eye.x + NEAR, eye.z + NEAR)[0] ?? null;
      if (p?.id === here?.id) return;
      if (here) left.set(here.id, t);
      here = p; if (!p) return;
      if (finds.goal?.id === p.id) finds.goal = null;
      const first = !found.has(p.id);
      if (first) found.add(p.id);
      if (first || t - (left.get(p.id) ?? -1e9) > AGAIN) onArrive(p, first);
    },
  };
  return finds;
}
