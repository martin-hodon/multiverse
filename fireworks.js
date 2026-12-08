// FIREWORKS (F): a show over the town -- rockets climbing on a trail of sparks, then bursting into a PEONY (a sphere of
// stars), a RING, a WILLOW (gold that hangs and droops a long time), a PALM (a few heavy comets, drooping), a STROBE
// (silver glitter blinking all its life), a PISTIL peony (a white-gold heart in a sphere of colour), a CROSSETTE (gold stars each splitting in four), a CHANGE (the henka: each star turning colour) and, in a
// modern show, a HEART -- white-hot at
// first, then their colour, then crackling out as they fall -- and to end, a barrage and the SALUTES (a white flash and
// the loudest bang). (2026-12-02: palm, strobe, pistil, salute, the finale) Heard where you stand: the whistle going up, the BANG arriving late by the speed of sound
// (a burst 300 m off is heard a second after it is seen), the crackle after.
//
// All on the GPU: a pool of BURSTS, each a set of sparks whose place at any moment comes from the burst's centre, its
// start, its kind and the spark's own direction (drag and gravity worked out in closed form); the CPU only hands a burst
// its numbers when it is launched. One mesh, one draw, in the night-glow scene (drawn after the darkening, so the sparks
// keep their full brightness).
//
//   const fw = createFireworks(scene, { centre: [x, y, z], audio: () => ctx, camera })
//   fw.show()                // a show of a dozen or so rockets over the next half minute
//   fw.update(t)             // every frame; fw.active() while any burst is in the air; fw.lastBurst() [t0, x, y, z, ...]
//   (glow: false -- no sky glow round the bursts; index.html ?fwglow=0. trails: false -- round sparks, ?fwtrail=0. only: one kind fired all show, ?fwkind=<kind>)
import * as THREE from "three";
import { attribute, uniform, vec2, vec3, vec4, float, uv, smoothstep, step, exp, sin, cos, fract, mix, clamp, max, cameraViewMatrix, cameraProjectionMatrix, cameraPosition, positionGeometry } from "three/tsl";
import { SR, toBuffer, play } from "./dsp.js";

export const FIREWORKS = { pool: 18, sparks: 150, rise: [1.4, 2.0], height: [55, 85], spread: 45, rockets: [12, 18], over: 28 };
const COLOURS = [[1, .25, .2], [.25, 1, .35], [.3, .5, 1], [1, .85, .3], [.85, .4, 1], [1, 1, 1], [1, .55, .15], [.3, .95, 1]];
// (2026-12-03: EARLY fireworks -- before the chlorate stars of the 1830s the fire had no true colour: charcoal's orange
//  and gold, iron and steel filings' white-gold sparks, camphor's pale flame -- for every period before the industrial)
const EARLY = [[1, .78, .38], [1, .95, .82], [1, .55, .2], [1, .7, .45], [1, .86, .6]];
const KIND = { peony: 0, ring: 1, willow: 2, palm: 3, strobe: 4, pistil: 5, salute: 6, crossette: 7, change: 8, heart: 9 };
export const FIREWORK_KINDS = Object.keys(KIND);   // (assets.html: one kind fired a whole show)
// how often each kind is fired in a show (the salutes come at its end)
// (2026-12-03: CHANGE -- a peony whose stars turn another colour halfway, the Japanese henka; HEART -- a pattern shell,
//  its stars flung out along a heart in the plane facing you: modern shows only)
const MIX = [["peony", .2], ["willow", .16], ["ring", .1], ["palm", .14], ["strobe", .12], ["pistil", .16], ["crossette", .12], ["change", .12]];
const MIX_MODERN = [...MIX, ["heart", .06]];

export function createFireworks(scene, { centre, audio = () => null, camera, glow: qp_glow = true, only = null, early = false, modern = false, trails = true }) {
  const PAL = early ? EARLY : COLOURS, MIXES = modern && !early ? MIX_MODERN : MIX;
  const N = FIREWORKS.pool, M = FIREWORKS.sparks, V = N * M * 4;
  const dirA = new Float32Array(V * 4), burstA = new Float32Array(V * 4), colA = new Float32Array(V * 4), riseA = new Float32Array(V * 2), cr = new Float32Array(V * 2), idx = new Uint32Array(N * M * 6);
  const dir = new THREE.Vector3();
  for (let b = 0; b < N; b++) for (let k = 0; k < M; k++) {
    // a direction on the sphere, evenly spread (a Fibonacci sphere), and its own speed and sparkle phase
    const i = k + .5, phi = Math.acos(1 - 2 * i / M), th = Math.PI * (1 + Math.sqrt(5)) * i;
    dir.set(Math.sin(phi) * Math.cos(th), Math.cos(phi), Math.sin(phi) * Math.sin(th));
    const q = (b * M + k) * 4;
    for (let v = 0; v < 4; v++) {
      dirA.set([dir.x, dir.y, dir.z, .85 + Math.random() * .3], (q + v) * 4);
      cr.set([v & 1 ? .5 : -.5, v & 2 ? .5 : -.5], (q + v) * 2);
      burstA.set([0, -1e4, 0, -1e4], (q + v) * 4);   // (x, y, z, start time: never yet)
      colA.set([1, 1, 1, k === 0 ? -1 : 0], (q + v) * 4);   // (colour, kind; the first spark of a burst is its ROCKET: -1)
    }
    idx.set([q, q + 1, q + 3, q, q + 3, q + 2], (b * M + k) * 6);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(V * 3), 3));
  const aDir = new THREE.BufferAttribute(dirA, 4), aBurst = new THREE.BufferAttribute(burstA, 4), aCol = new THREE.BufferAttribute(colA, 4), aRise = new THREE.BufferAttribute(riseA, 2);
  for (const a of [aBurst, aCol, aRise]) a.setUsage(THREE.DynamicDrawUsage);
  g.setAttribute("riseA", aRise);
  g.setAttribute("dirA", aDir); g.setAttribute("burst", aBurst); g.setAttribute("colK", aCol);
  g.setAttribute("corner", new THREE.BufferAttribute(cr, 2));
  g.setAttribute("uv", new THREE.BufferAttribute(cr.map((v) => v + .5), 2));
  g.setIndex(new THREE.BufferAttribute(idx, 1));

  const U = { t: uniform(0) };
  const D = attribute("dirA", "vec4"), B = attribute("burst", "vec4"), C = attribute("colK", "vec4"), Q = attribute("corner", "vec2"), RI = attribute("riseA", "vec2");
  const age = U.t.sub(B.w);                                   // since the burst (negative: the rocket still climbing)
  const kind = C.w, rocket = kind.lessThan(-.5).select(float(1), float(0)), isK = (n) => kind.sub(n).abs().lessThan(.5).select(float(1), float(0));
  const ring = isK(1), willow = isK(2), palm = isK(3), strobe = isK(4), pistil = isK(5), salute = isK(6), cross = isK(7), change = isK(8), heart = isK(9);
  const hs = fract(sin(D.x.mul(91.7).add(D.y.mul(47.3))).mul(4375.5));   // (the star's own number, 0..1)
  const core = pistil.mul(hs.lessThan(.35).select(float(1), float(0)));   // (a pistil's heart: a third of its stars, slower, white-gold)
  // the star's way out: v0 slowing under drag k, falling under gravity g -- x(t) = v0 (1 - e^-kt)/k, y also - g t^2/2
  const k = mix(mix(mix(float(1.7), float(.9), willow), float(1.0), palm), float(3.2), salute);
  const v0 = D.w.mul(mix(mix(mix(float(25), float(16), willow), float(19), palm), float(34), salute)).mul(mix(float(1), float(.45), core));
  const grav = mix(mix(float(4.5), float(7.5), willow), float(8.5), palm);
  // (a ring: the stars all out in one flat circle -- standing more or less upright, facing a way of its own)
  const rn = vec3(sin(B.x.mul(1.7).add(B.w)), .35, sin(B.z.mul(1.3).add(B.w.mul(.7)))).normalize();
  // (a heart: the star's number round the curve x = 16 sin^3 u, y = 13 cos u - 5 cos 2u - 2 cos 3u - cos 4u, in the
  //  upright plane square to the line from the burst to you -- its size the star's distance along it, not a sphere)
  const hu = hs.mul(6.2832), hx = sin(hu).pow(3).mul(16), hy = cos(hu).mul(13).sub(cos(hu.mul(2)).mul(5)).sub(cos(hu.mul(3)).mul(2)).sub(cos(hu.mul(4)));
  const toCam = vec3(cameraPosition.x.sub(B.x), 0, cameraPosition.z.sub(B.z)).normalize(), hside = vec3(toCam.z, 0, toCam.x.negate());
  const hd = hside.mul(hx).add(vec3(0, 1, 0).mul(hy.add(2))).div(17);
  const d = mix(mix(D.xyz, D.xyz.sub(rn.mul(D.xyz.dot(rn))).normalize(), ring), hd, heart);
  const a = max(age, 0);
  // (a CROSSETTE, 2026-12-03: twenty heavy stars fly out -- each spark belongs to one, `par` -- and at TS each splits in
  //  four, the pieces flung crosswise to its way: four of the spark's own number `ch` pick which arm of the cross)
  const par = hs.mul(20).floor(), ch = fract(hs.mul(20)).mul(4).floor(), TS = float(.8);
  const pd = vec3(sin(par.mul(12.9).add(1.3)), sin(par.mul(7.3).add(2.1)).mul(.8).add(.25), sin(par.mul(5.1).add(3.7))).normalize();
  const side = vec3(0, 1, 0).cross(pd).normalize(), upw = pd.cross(side);
  const arm = side.mul(ch.equal(0).select(float(1), ch.equal(1).select(float(-1), float(0)))).add(upw.mul(ch.equal(2).select(float(1), ch.equal(3).select(float(-1), float(0)))));
  const dd = mix(d, pd, cross), as = max(a.sub(TS), 0);
  const out = dd.mul(v0.mul(float(1).sub(exp(k.negate().mul(a)))).div(k)).sub(vec3(0, grav.mul(a).mul(a).mul(.5), 0))
    .add(arm.mul(float(15).mul(float(1).sub(exp(as.mul(-2.2)))).div(2.2)).mul(cross));
  // the rocket: below the burst point, climbing the last of its rise (age from -rise to 0), a little wobble
  const climb = vec3(sin(U.t.mul(31).add(B.x)).mul(.15), age.div(RI.x).pow(2).mul(RI.y).negate(), 0);   // (from the ground, slowing to the top)
  const life = mix(mix(mix(mix(float(2.2), float(4.5), willow), float(3.6), palm), float(3.0), strobe), float(.5), salute);
  const sparse = mix(float(1), hs.lessThan(.18).select(float(1), float(0)), palm);   // (a palm: a few heavy comets, not a sphere of stars)
  const alive = rocket.mul(age.lessThan(0).select(float(1), float(0))).add(rocket.oneMinus().mul(sparse).mul(age.greaterThan(0).and(age.lessThan(life)).select(float(1), float(0))));
  const P = B.xyz.add(mix(out, climb, rocket));
  const size = mix(mix(mix(mix(float(1.0), float(1.25), willow), float(2.1), palm), float(2.6), salute), float(1.3), rocket).mul(alive).mul(smoothstep(.06, 0, a).mul(rocket.oneMinus()).mul(1.4).add(1));   // (swollen at the bursting instant)
  const view = cameraViewMatrix.mul(vec4(P, 1));
  const mat = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
  // (2026-12-03: TRAILS -- a star is a streak, not a dot: the quad drawn out behind the spark along its way across the
  //  screen, as far as it goes in `tr` seconds -- its velocity the time derivative of the same closed form (the climb's
  //  for a rocket); the head stays where the spark is. trails: false -- index.html ?fwtrail=0 -- round sparks as before)
  const vel = mix(dd.mul(v0.mul(exp(k.negate().mul(a)))).sub(vec3(0, grav.mul(a), 0))
    .add(arm.mul(float(15).mul(exp(as.mul(-2.2)))).mul(cross).mul(step(TS, a))),
    vec3(0, age.mul(-2).mul(RI.y).div(RI.x.mul(RI.x)), 0), rocket);
  const tr = mix(mix(mix(float(.06), float(.2), willow), float(.17), palm), float(.08), rocket).mul(trails ? 1 : 0);
  const vv = cameraViewMatrix.mul(vec4(vel, 0)).xy.mul(tr), vl = vv.length().mul(alive);
  const vd = vl.greaterThan(1e-4).select(vv.div(max(vv.length(), 1e-4)), vec2(1, 0)), vp = vec2(vd.y.negate(), vd.x);
  const ofs = vd.mul(Q.x.mul(size.add(vl))).add(vp.mul(Q.y.mul(size))).sub(vd.mul(vl.mul(.5)));
  mat.vertexNode = cameraProjectionMatrix.mul(view.add(vec4(ofs, 0, 0)));
  // the light: white-hot, then its colour, then fading -- and crackling (on and off) as it dies; a willow goes gold
  const f = clamp(a.div(life), 0, 1);
  const hot = smoothstep(.12, 0, f), dim = smoothstep(1, .55, f);
  const crackle = mix(float(1), smoothstep(.35, .8, fract(sin(D.x.mul(91).add(U.t.mul(13))).mul(4375.5))).mul(2), smoothstep(.6, .75, f));
  const blink = mix(float(1), step(.5, fract(U.t.mul(11).add(hs.mul(7)))).mul(1.7), strobe.mul(smoothstep(.08, .15, f)));   // (a strobe: on and off, each its own beat)
  let base = mix(C.xyz, vec3(1, .78, .35), willow);
  base = mix(base, mix(C.xyz, vec3(1, .72, .3), .55), palm);
  base = mix(base, vec3(.92, .94, 1), strobe);
  base = mix(base, vec3(1, .9, .7), core);
  base = mix(base, vec3(1, 1, 1), salute);
  base = mix(base, mix(vec3(1, .82, .45), C.xyz, step(TS, a)), cross);
  base = mix(base, mix(C.xyz, C.zxy.mul(.8).add(.2), smoothstep(.4, .5, f)), change);   // (the henka: its colour turned at mid-life)   // (gold stars out; the split pieces in the colour)
  const col = mix(base, vec3(1, 1, .95), hot).mul(dim).mul(crackle).mul(blink).mul(mix(float(1), float(2.2), salute));
  const rcol = vec3(1, .85, .55);
  const r = uv().sub(.5).mul(2).length();
  const spot = smoothstep(1, 0, r).pow(2.4).add(smoothstep(.25, 0, r));
  const vCol = mix(col, rcol, rocket);
  const tail = trails ? uv().x.mul(.75).add(.25) : float(1);   // (a trail dims back from its head: the quad's +x end)
  mat.colorNode = vCol.mul(spot).mul(tail).mul(alive).mul(1.6);
  mat.opacityNode = float(1);
  const mesh = new THREE.Mesh(g, mat);
  mesh.frustumCulled = false; mesh.name = "fireworks";
  mesh.visible = false;
  scene.add(mesh);

  // ---- THE GLOW (2026-12-03): a burst lights the sky round it and the town below -- one screen quad, additive, the
  // newest bursts' colour, strongest about the burst's place on the screen and lifting the whole night a little, dying
  // in a second (a salute's white flash twice as strong). Drawn only while a burst is fresh: nothing kept but a quad.
  const GL = { col: uniform(new THREE.Vector3()), at: uniform(new THREE.Vector3()), f: uniform(0), aspect: uniform(1) };
  const glowMat = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, fog: false });
  glowMat.vertexNode = vec4(positionGeometry.xy, 0, 1);
  const clipAt = cameraProjectionMatrix.mul(cameraViewMatrix.mul(vec4(GL.at, 1))), sAt = clipAt.xy.div(max(clipAt.w, .001));
  const dS = positionGeometry.xy.sub(sAt).mul(vec2(GL.aspect, 1)).length(), front = clipAt.w.greaterThan(0).select(float(1), float(0));
  glowMat.colorNode = GL.col.mul(GL.f).mul(exp(dS.mul(-2.6)).mul(.16).mul(front).add(.028));
  glowMat.opacityNode = float(1);
  const glowQ = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), glowMat);
  glowQ.frustumCulled = false; glowQ.renderOrder = 98; glowQ.visible = false;
  scene.add(glowQ);
  const flashes = [];   // [t0, x, y, z, r, g, b, strength] of the latest bursts

  // ---- the show: a queue of launches; each takes the oldest burst of the pool
  const queue = [];
  let next = 0, lastEnd = -1;
  const pickKind = () => { if (KIND[only] !== undefined) return only; let x = Math.random() * MIXES.reduce((s, m) => s + m[1], 0); for (const [kd, w] of MIXES) if ((x -= w) < 0) return kd; return "peony"; };
  const launch = (now, forced = null) => {
    const b = next++ % N, rise = FIREWORKS.rise[0] + Math.random() * (FIREWORKS.rise[1] - FIREWORKS.rise[0]);
    const x = centre[0] + (Math.random() - .5) * FIREWORKS.spread * 2, z = centre[2] + (Math.random() - .5) * FIREWORKS.spread;
    const y = centre[1] + FIREWORKS.height[0] + Math.random() * (FIREWORKS.height[1] - FIREWORKS.height[0]);
    const kd = forced ?? pickKind(), c = PAL[Math.floor(Math.random() * PAL.length)];
    const t0 = now + rise;                                    // the burst's moment; the rocket climbs before it
    for (let s = 0; s < M; s++) for (let v = 0; v < 4; v++) {
      const q = ((b * M + s) * 4 + v) * 4;
      burstA.set([x, y, z, t0], q);
      colA.set([c[0], c[1], c[2], s === 0 ? -1 : KIND[kd]], q);
      riseA.set([rise, y - centre[1]], q / 2);
    }
    aBurst.needsUpdate = true; aCol.needsUpdate = true; aRise.needsUpdate = true;
    lastEnd = Math.max(lastEnd, t0 + 5);
    const gc = kd === "willow" || kd === "palm" ? [1, .75, .4] : kd === "strobe" || kd === "salute" ? [1, 1, 1] : c;
    flashes.push([t0, x, y, z, ...gc, kd === "salute" ? 2.2 : kd === "palm" || kd === "strobe" ? .7 : 1]); if (flashes.length > 6) flashes.shift();
    // the sounds: the whistle now, the bang when the light has gone and its sound has come the distance
    const dist = camera.position.distanceTo(new THREE.Vector3(x, y, z));
    sound("whistle", .5 / Math.max(1, dist / 60), 0);
    sound("bang", Math.min(1, (kd === "salute" ? 260 : 140) / Math.max(dist, 30)), rise + dist / 343);
    if (kd !== "salute") sound("crackle", Math.min(.8, 90 / Math.max(dist, 30)) * (kd === "willow" || kd === "palm" ? .4 : kd === "strobe" ? 1.3 : 1), rise + dist / 343 + 1.1);
  };
  let buf = null;
  const sound = (kind, gain, delay) => {
    const ctx = audio?.();
    if (!ctx) return;
    if (!buf) {
      const make = (dur, fn) => { const n = Math.round(dur * SR), x = new Float32Array(n); for (let i = 0; i < n; i++) x[i] = fn(i / SR, i); return toBuffer(x); };
      const nz = () => Math.random() * 2 - 1;
      let lp = 0, lp2 = 0;
      buf = {
        whistle: make(1.5, (t) => .35 * Math.sin(2 * Math.PI * (1400 + 900 * t) * t) * Math.min(1, t * 6) * Math.exp(-t * 1.2) + .1 * nz() * Math.exp(-t * 2)),
        bang: make(1.6, (t) => (lp = .96 * lp + .04 * nz(), lp2 = .7 * lp2 + .3 * nz(), 9 * lp * Math.exp(-t * 3.2) + 1.2 * lp2 * Math.exp(-t * 25))),
        crackle: make(1.8, (t) => (Math.random() < .004 * (1 + 3 * Math.exp(-t)) ? nz() * 1.2 : 0) * Math.exp(-t * .9)),
      };
    }
    const gnode = ctx.createGain(); gnode.gain.value = gain * .6; gnode.connect(ctx.destination);
    play(ctx, buf[kind], { dest: gnode, at: ctx.currentTime + delay });
  };
  let clock = 0;
  return {
    mesh,
    active: () => clock < lastEnd || queue.length > 0,
    // the latest burst, for those watching: [t0, x, y, z, ...] (when it burst and where; null before the first) -- one
    // that has burst: a flash is listed at its launch, its t0 the rise ahead
    lastBurst() { for (let k = flashes.length - 1; k >= 0; k--) if (flashes[k][0] <= clock) return flashes[k]; return null; },
    show() {
      const n = FIREWORKS.rockets[0] + Math.floor(Math.random() * (FIREWORKS.rockets[1] - FIREWORKS.rockets[0]));
      for (let i = 0; i < n; i++) queue.push({ t: clock + i * FIREWORKS.over / n + Math.random() * 1.2, kind: null });
      // the finale: a barrage of six in two seconds, then two salutes
      const end = clock + FIREWORKS.over + 2;
      for (let i = 0; i < 6; i++) queue.push({ t: end + Math.random() * 2, kind: null });
      queue.push({ t: end + 2.6, kind: "salute" }, { t: end + 2.9, kind: "salute" });
      queue.sort((p, q) => p.t - q.t);
    },
    update(t) {
      clock = t; U.t.value = t;
      while (queue.length && queue[0].t <= t) launch(t, queue.shift().kind);
      mesh.visible = t < lastEnd || queue.length > 0;
      // the glow: the fresh bursts summed, placed at the strongest (sharp rise at the burst, gone in a second or so)
      let f = 0, best = 0; GL.col.value.set(0, 0, 0);
      for (const F of flashes) {
        const a = t - F[0]; if (a < 0 || a > 1.6) continue;
        const w = F[7] * Math.min(1, a * 25) * Math.exp(-a * 3.2);
        f += w; GL.col.value.x += F[4] * w; GL.col.value.y += F[5] * w; GL.col.value.z += F[6] * w;
        if (w > best) { best = w; GL.at.value.set(F[1], F[2], F[3]); }
      }
      if (f > 0) GL.col.value.multiplyScalar(1 / f);
      GL.f.value = Math.min(2.4, f); GL.aspect.value = camera.aspect ?? 1;
      glowQ.visible = f > .01 && qp_glow;
    },
  };
}
