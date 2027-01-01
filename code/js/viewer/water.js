// A BUILDING'S RUNNING WATER on a viewer's stand (assets.html, arch_lab.html): the waterworks as the game has them, under a
// clear noon sky of their own.
//   const W = viewerWater();  W.show(group, flows)  // the last one's water gone, this one's in (none: just gone)
//   W.update({ dark })                               // each frame
import * as THREE from "three";
import { uniform } from "three/tsl";
import { createWaterworks } from "../water/waterworks.js";
import { fountainWater } from "../water/fountains.js";

export function viewerWater({ sky = 0xa9c8e6 } = {}) {
  let works = null, shown = [];
  return {
    show(group, flows = []) {
      for (const m of shown) { m.removeFromParent(); m.geometry.dispose(); }
      shown = [];
      if (!flows.length) return;
      works ??= createWaterworks({ sky: uniform(new THREE.Color(sky)), sunDir: uniform(new THREE.Vector3(-.5, .7, .5).normalize()), sunCol: uniform(new THREE.Color(1, .95, .85)) });
      shown = works.add(group, fountainWater(flows));
    },
    update({ dark = 0 } = {}) { if (shown.length) works.update(performance.now() / 1000, { dark }); },
  };
}
