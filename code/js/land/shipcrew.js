// A SHIP'S CREW: whoever sails her -- one at the helm, and hands about the deck of a bigger one -- standing where the ship's
// own decks are (items/shipdecks.js), carried as she heaves. One herd for all the ships of a port.
//   const crews = createCrews(scene, { ships, seed })    crews.herd: the composite they are drawn in (its owner updates it)
//   crews.board(ship)     her crew comes aboard: once her footing is known, the ship's `crew` from then on
//   crews.place(ship)     where they stand, after the ship is posed
import * as THREE from "three/webgpu";
import { createComposite } from "../engine/composite.js";
import { makePerson } from "../people/people.js";
const SMALL = 9, A_HAND = 9, HANDS = 4, APART = 2.2;   // m: under SMALL one alone, sitting; one hand every A_HAND m of her, HANDS at most

const handsOf = (L) => L < SMALL ? 0 : Math.min(HANDS, Math.round(L / A_HAND));
// the floor nearest a spot, of those a body can stand on
const nearest = (floors, [x, y, z]) => floors.reduce((b, f) => { const d = Math.hypot(f.x - x, f.z - z) + .4 * Math.abs(f.y - y); return !b || d < b.d ? { ...f, d } : b; }, null);

export function createCrews(scene, { ships, seed = 1 }) {
  const herd = createComposite(ships.reduce((n, S) => n + 1 + handsOf(S.L), 0) * 60); scene.add(herd.mesh);
  const v = new THREE.Vector3(); let made = 0;
  const man = (at, yaw, sits) => {
    const def = makePerson({ seed: seed * 17 + 1200 + made++, still: true, adult: true, work: true, ...(sits ? { pose: "sit" } : {}) }), an = herd.add(def);
    an.animT = 0; return { an, at, yaw, y: sits ? def.sitAt(.18) : 0 };
  };
  return {
    herd,
    board(S) {
      const floors = S.footing.floors.filter((f) => f.reached), small = S.L < SMALL, helm = nearest(floors, S.helm) ?? { x: S.helm[0], y: S.helm[1], z: S.helm[2] };
      S.crew = [man([helm.x, helm.y, helm.z], 0, small)];
      // (the hands: on the open deck, along her and apart from each other and the cargo)
      const deck = floors.filter((f) => f.deck && Math.abs(f.y - S.deck) < .6), n = handsOf(S.L), taken = [S.crew[0].at, ...S.slots];
      for (let k = 0; k < n; k++) {
        const x = S.L * ((k + 1) / (n + 1) - .5) * .7, f = nearest(deck.filter((q) => taken.every((t) => Math.hypot(t[0] - q.x, t[2] - q.z) > APART * .5)), [x, S.deck, (k % 2 ? 1 : -1) * S.B * .25]);
        if (!f) break;
        taken.push([f.x, f.y, f.z]); S.crew.push(man([f.x, f.y, f.z], (k % 2 ? -1 : 1) * 1.2, false));
      }
    },
    place(S) {
      S.root.updateMatrixWorld();
      for (const c of S.crew) {
        c.an.hidden = !S.root.visible; if (c.an.hidden) continue;
        v.set(...c.at).applyMatrix4(S.root.matrixWorld);
        if (c.an.down) { c.an.position.x = v.x; c.an.position.z = v.z; } else { c.an.position.set(v.x, v.y + c.y, v.z); c.an.rotY = S.yaw + c.yaw; }   // (struck down: he lies there and rides on)
      }
    },
  };
}
