// FIREWORKS (F, and by themselves on a festive night: pyro.js): the stage a show is fired on -- rockets climbing on a trail
// of sparks, bursting into a PEONY (a sphere of stars), a RING, a WILLOW (gold that hangs and droops a long time) or a
// KAMURO (a great one, down to the ground), a PALM (a few heavy comets, drooping), a STROBE (silver, blinking all its
// life), a PISTIL (a white-gold heart in a sphere of colour), a CROSSETTE (each star splitting in four), a CHANGE (the
// henka: each star turning colour), a HEART, a SALUTE (a white flash and the loudest bang) -- and from the ground a COMET
// (a rocket that is all tail), a MINE (a cone of stars straight up), a GERB (a fountain of sparks) and a WHEEL. Heard where
// you stand: the whistle going up, the BANG late by the speed of sound, the crackle after.
//
// All on the GPU: a pool of BURSTS, each a set of sparks whose place at any moment is worked out in closed form (starAt:
// drag and gravity) from the few numbers its launch wrote (a uniform array: a launch uploads a few dozen floats). One mesh,
// one draw, in the night-glow scene (drawn after the darkening, so the sparks keep their full brightness).
//
//   const fw = createFireworks(scene, { centre: [x, y, z], programme, audio: () => ctx, camera })   // programme: fireworks.json's, one
//   fw.show()                // the whole programme from now on (pyro.js score)
//   fw.update(t)             // every frame; fw.active() while any burst is in the air; fw.lastBurst() [t0, x, y, z, ...]
//   (glow: false -- no sky glow round the bursts; index.html ?fwglow=0. trails: false -- round sparks, ?fwtrail=0. only: one kind fired all show, ?fwkind=<kind>)
import * as THREE from "three";
import { attribute, uniform, uniformArray, varying, vec2, vec4, float, uv, smoothstep, exp, max, int, cameraViewMatrix, cameraProjectionMatrix, cameraPosition, positionGeometry, wgslFn } from "three/tsl";
import { SR, toBuffer, play } from "../sound/dsp.js";
import { score } from "./pyro.js";

const POOL = 44, SPARKS = 300, SLOT = 6, RISE = [1.4, 2.0];   // (bursts at once; sparks in one; vec4s a burst is told by; a rocket's climb, s)
const COLOURS = [[1, .25, .2], [.25, 1, .35], [.3, .5, 1], [1, .85, .3], [.85, .4, 1], [1, 1, 1], [1, .55, .15], [.3, .95, 1]];
// (EARLY fireworks -- before the chlorate stars of the 1830s the fire had no true colour: charcoal's orange and gold, iron
//  and steel filings' white-gold sparks, camphor's pale flame)
const EARLY = [[1, .78, .38], [1, .95, .82], [1, .55, .2], [1, .7, .45], [1, .86, .6]], GOLD = [1, .78, .35];

// THE KINDS. shape: what starAt makes of it; drag (1/s), speed (m/s), grav (m/s2), life (s): its stars' flight; size (m),
// trail (s of its way drawn behind a star); bang, crackle, flash: how loud, how bright; tint: a colour of its own (mixed in);
// ground: fired from where it stands, burning `burns` s
const STAR = { shape: 0, drag: 1.6, speed: 34, grav: 4.5, life: 2.2, size: .85, trail: .17, bang: 140, crackle: 1, flash: 1, tint: null, burns: 0 };
const kind = (o) => ({ ...STAR, ...o });
const KINDS = {
  peony: kind({}), ring: kind({ shape: 1 }), pistil: kind({ shape: 2 }), change: kind({ shape: 3 }), crossette: kind({ shape: 4 }), heart: kind({ shape: 5 }),
  willow: kind({ drag: .9, speed: 20, grav: 7, life: 4.5, size: .9, trail: .42, crackle: .4, tint: GOLD }),
  kamuro: kind({ drag: 1.05, speed: 30, grav: 6, life: 6.2, size: .85, trail: .5, crackle: .7, tint: [1, .8, .45] }),
  palm: kind({ shape: 6, drag: 1, speed: 24, grav: 8.5, life: 3.6, size: 1.8, trail: .5, crackle: .4, flash: .7, tint: [1, .72, .3] }),
  strobe: kind({ shape: 7, life: 3, trail: .03, crackle: 1.3, flash: .7, tint: [.92, .94, 1] }),
  salute: kind({ drag: 3.2, speed: 34, life: .5, size: 2.6, bang: 260, crackle: 0, flash: 2.2, tint: [1, 1, 1] }),
  comet: kind({ shape: 8, drag: 1, speed: .9, grav: 2.2, life: 1.6, size: 1.4, trail: .02, bang: 0, crackle: 0, flash: 0 }),
  mine: kind({ shape: 9, drag: .9, speed: 34, grav: 9.8, life: 2.3, size: .9, trail: .16, bang: 110, crackle: .3, flash: .5, ground: true }),
  gerb: kind({ shape: 10, drag: .5, speed: 14, grav: 9.8, life: 1.7, size: .45, trail: .06, bang: 0, crackle: .8, flash: 0, tint: [1, .9, .66], ground: true, burns: 9 }),
  wheel: kind({ shape: 11, drag: 1.4, speed: 11, grav: 6, life: 1.1, size: .45, trail: .07, bang: 0, crackle: .8, flash: 0, tint: GOLD, ground: true, burns: 10 }),
};
export const FIREWORK_KINDS = Object.keys(KINDS);   // (assets.html: one kind fired a whole show)

// A SPARK AT A MOMENT. d: its own way out and speed (a sphere's, evenly spread), first: 1 for the rocket's own spark; the
// burst's numbers: at (where, when), col (rgb, shape), way (drag, speed, grav, life), rise (climb s; up from the launch to
// the burst), draw (size, trail, burns, seed), tip (the second colour) -> its place and how much of it is there; its
// velocity over the screen's trail and its size; its light
const starAt = wgslFn(`
  fn starAt(d: vec4<f32>, first: f32, at: vec4<f32>, col: vec4<f32>, way: vec4<f32>, rise: vec4<f32>, draw: vec4<f32>, tip: vec4<f32>, t: f32, eye: vec3<f32>) -> mat4x4<f32> {
    let age = t - at.w; let shape = i32(round(col.w)); let turn = 6.2831853;
    let hs = fract(sin(d.x * 91.7 + d.y * 47.3) * 4375.5);   // (the star's own number, 0..1)
    let dead = mat4x4<f32>(vec4<f32>(at.xyz, 0.0), vec4<f32>(0.0), vec4<f32>(0.0), vec4<f32>(0.0));
    // the rocket: from the ground, slowing to the top, a little wobble
    if (age < 0.0 && first > 0.5 && age > -rise.x) {
      let u = age / rise.x; let big = select(1.3, 2.6, shape == 8);
      return mat4x4<f32>(vec4<f32>(at.xyz - rise.yzw * u * u + vec3<f32>(sin(t * 31.0 + at.x) * 0.15, 0.0, 0.0), 1.0), vec4<f32>(-2.0 * u / rise.x * rise.yzw * 0.08, big), vec4<f32>(select(vec3<f32>(1.0, 0.85, 0.55), col.rgb * 1.3 + 0.2, shape == 8), 1.0), vec4<f32>(0.0));
    }
    // (shed, not burst: a comet's tail left along its climb; a gerb's and a wheel's fire, thrown again and again)
    var since = age; var from_ = at.xyz; var v = d.xyz * way.y * d.w; var speck = 1.0; var c = col.rgb;
    if (shape == 8) {
      let shed = -rise.x * (1.0 - hs); since = age - shed; let u = shed / rise.x; from_ = at.xyz - rise.yzw * u * u;
    } else if (shape >= 10) {
      let tau = fract(age / way.w + hs) * way.w; let lit = age - tau; if (lit < 0.0 || lit > draw.z || age < 0.0) { return dead; }
      since = tau; let sway = sin(lit * 1.7 + draw.w) * 0.06;
      if (shape == 10) { v = normalize(vec3<f32>(d.x * 0.24 + sway, 1.0, d.z * 0.24)) * way.y * (0.6 + 0.5 * d.w) * min(1.0, 0.3 + lit * 0.7); }
      else {
        let a = lit * lit * min(1.0, 3.0 / lit) * 2.6 + floor(hs * 97.0 % 3.0) * turn / 3.0; let e = vec3<f32>(cos(draw.w), 0.0, sin(draw.w));
        from_ = at.xyz + (e * cos(a) + vec3<f32>(0.0, sin(a), 0.0)) * 1.5; v = (vec3<f32>(0.0, cos(a), 0.0) - e * sin(a)) * -way.y * d.w + d.xyz * 0.9;
      }
    }
    if (since < 0.0 || since > way.w) { return dead; }
    let f = since / way.w; let k = way.x; let out = (1.0 - exp(-k * since)) / k; let keep = exp(-k * since);
    var extra = vec3<f32>(0.0); var extraV = vec3<f32>(0.0);
    if (shape == 1) {        // a ring: all out in one flat circle, standing more or less upright, facing a way of its own
      let n = normalize(vec3<f32>(sin(draw.w * 1.7), 0.35, sin(draw.w * 2.3 + 1.0))); v = normalize(d.xyz - n * dot(d.xyz, n)) * way.y * (0.94 + 0.06 * d.w);
    } else if (shape == 2) { // a pistil: a third of its stars slower, white-gold
      if (hs < 0.35) { v = v * 0.45; c = vec3<f32>(1.0, 0.9, 0.7); }
    } else if (shape == 3) { c = mix(c, tip.rgb, smoothstep(0.4, 0.5, f));
    } else if (shape == 4) { // a crossette: twenty heavy stars, each splitting in four crosswise to its way
      let par = floor(hs * 20.0); let ch = i32(floor(fract(hs * 20.0) * 4.0)); let split = 0.8;
      let pd = normalize(vec3<f32>(sin(par * 12.9 + 1.3), sin(par * 7.3 + 2.1) * 0.8 + 0.25, sin(par * 5.1 + 3.7))); let side = normalize(cross(vec3<f32>(0.0, 1.0, 0.0), pd)); let up = cross(pd, side);
      var arm = side; if (ch == 1) { arm = -side; } if (ch == 2) { arm = up; } if (ch == 3) { arm = -up; }
      let s = max(since - split, 0.0); v = pd * way.y; extra = arm * 15.0 * (1.0 - exp(-2.2 * s)) / 2.2; extraV = arm * 15.0 * exp(-2.2 * s) * step(split, since);
      c = mix(vec3<f32>(1.0, 0.82, 0.45), c, step(split, since));
    } else if (shape == 5) { // a heart, in the upright plane square to the line to you
      let u = hs * turn; let to = normalize(vec3<f32>(eye.x - at.x, 0.0, eye.z - at.z)); let s = sin(u);
      v = (vec3<f32>(to.z, 0.0, -to.x) * 16.0 * s * s * s + vec3<f32>(0.0, 15.0 * cos(u) - 5.0 * cos(2.0 * u) - 2.0 * cos(3.0 * u) - cos(4.0 * u), 0.0)) / 17.0 * way.y;
    } else if (shape == 6) { if (hs > 0.18) { return dead; }   // (a palm: a few heavy comets)
    } else if (shape == 7) { speck = 1.0 + smoothstep(0.08, 0.15, f) * (step(0.5, fract(t * 11.0 + hs * 7.0)) * 1.7 - 1.0);   // (a strobe: on and off, each its own beat)
    } else if (shape == 9) { v = normalize(vec3<f32>(d.x * 0.34, 1.0, d.z * 0.34)) * way.y * (0.45 + 0.6 * hs) * d.w; if (hs > 0.6) { c = tip.rgb; } }
    let p = from_ + v * out - vec3<f32>(0.0, way.z * since * since * 0.5, 0.0) + extra;
    if (p.y < at.y - rise.z - 1.0) { return dead; }   // (down on the ground: out)
    let now = v * keep - vec3<f32>(0.0, way.z * since, 0.0) + extraV;
    // the light: white-hot, then its colour, then fading -- and crackling as it dies
    let crackle = mix(1.0, smoothstep(0.35, 0.8, fract(sin(d.x * 91.0 + t * 13.0) * 4375.5)) * 2.0, smoothstep(0.6, 0.75, f));
    let light = mix(c, vec3<f32>(1.0, 1.0, 0.95), smoothstep(0.12, 0.0, f)) * smoothstep(1.0, 0.55, f) * crackle * speck;
    let swell = select(1.0 + 1.4 * smoothstep(0.06, 0.0, since), 1.0, shape == 8 || shape >= 10);   // (swollen at the bursting instant)
    return mat4x4<f32>(vec4<f32>(p, 1.0), vec4<f32>(now * draw.y, draw.x * swell), vec4<f32>(light, 1.0), vec4<f32>(0.0));
  }`);

export function createFireworks(scene, { centre, programme, audio = () => null, camera, glow: qp_glow = true, only = null, trails = true }) {
  const { acts, height = [60, 90], spread = 45, early = false } = programme, palette = early ? EARLY : COLOURS;
  const N = POOL, M = SPARKS, V = N * M * 4;
  const dirA = new Float32Array(V * 4), slotA = new Float32Array(V * 2), cr = new Float32Array(V * 2), idx = new Uint32Array(N * M * 6);
  for (let b = 0; b < N; b++) for (let k = 0; k < M; k++) {
    // a direction on the sphere, evenly spread (a Fibonacci sphere), and its own speed
    const i = k + .5, phi = Math.acos(1 - 2 * i / M), th = Math.PI * (1 + Math.sqrt(5)) * i, q = (b * M + k) * 4, w = .85 + Math.random() * .3;
    for (let v = 0; v < 4; v++) {
      dirA.set([Math.sin(phi) * Math.cos(th), Math.cos(phi), Math.sin(phi) * Math.sin(th), w], (q + v) * 4);
      cr.set([v & 1 ? .5 : -.5, v & 2 ? .5 : -.5], (q + v) * 2);
      slotA.set([b, k === 0 ? 1 : 0], (q + v) * 2);   // (which burst it is of; the first spark of one is its rocket)
    }
    idx.set([q, q + 1, q + 3, q, q + 3, q + 2], (b * M + k) * 6);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(V * 3), 3));
  g.setAttribute("dirA", new THREE.BufferAttribute(dirA, 4)); g.setAttribute("slot", new THREE.BufferAttribute(slotA, 2));
  g.setAttribute("corner", new THREE.BufferAttribute(cr, 2)); g.setAttribute("uv", new THREE.BufferAttribute(cr.map((v) => v + .5), 2));
  g.setIndex(new THREE.BufferAttribute(idx, 1));

  const told = Array.from({ length: N * SLOT }, (_, i) => new THREE.Vector4(0, 0, 0, i % SLOT ? 1 : 1e9));   // (never yet)
  const U = { t: uniform(0), told: uniformArray(told, "vec4") };
  const slot = int(attribute("slot", "vec2").x).mul(SLOT), of = (i) => U.told.element(slot.add(i)), Q = attribute("corner", "vec2");
  const S = starAt({ d: attribute("dirA", "vec4"), first: attribute("slot", "vec2").y, at: of(0), col: of(1), way: of(2), rise: of(3), draw: of(4), tip: of(5), t: U.t, eye: cameraPosition });
  const alive = S.element(0).w, size = S.element(1).w.mul(alive);
  const mat = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
  // (a star is a streak, not a dot: the quad drawn out behind it along its way across the screen, the head where it is)
  const vv = cameraViewMatrix.mul(vec4(S.element(1).xyz, 0)).xy.mul(trails ? 1 : 0), vl = vv.length().mul(alive);
  const vd = vl.greaterThan(1e-4).select(vv.div(max(vv.length(), 1e-4)), vec2(1, 0)), vp = vec2(vd.y.negate(), vd.x);
  const ofs = vd.mul(Q.x.mul(size.add(vl))).add(vp.mul(Q.y.mul(size))).sub(vd.mul(vl.mul(.5)));
  mat.vertexNode = cameraProjectionMatrix.mul(cameraViewMatrix.mul(vec4(S.element(0).xyz, 1)).add(vec4(ofs, 0, 0)));
  const r = uv().sub(.5).mul(2).length(), spot = smoothstep(1, 0, r).pow(2.4).add(smoothstep(.25, 0, r));
  const tail = trails ? uv().x.mul(.75).add(.25) : float(1);   // (a trail dims back from its head: the quad's +x end)
  mat.colorNode = varying(S.element(2).xyz.mul(alive)).mul(spot).mul(tail).mul(1.6);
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
  glowMat.colorNode = GL.col.mul(GL.f).mul(exp(dS.mul(-2.6)).mul(.16).mul(front).add(.01));
  glowMat.opacityNode = float(1);
  const glowQ = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), glowMat);
  glowQ.frustumCulled = false; glowQ.renderOrder = 98; glowQ.visible = false;
  scene.add(glowQ);
  const flashes = [];   // [t0, x, y, z, r, g, b, strength] of the latest bursts

  // ---- the show: the score's launches, each into the burst of the pool that has been out the longest
  let queue = [], clock = 0, lastEnd = -1;
  const ends = new Float64Array(N).fill(-1), mixed = (c, tint) => (tint ? c.map((v, i) => v * .25 + tint[i] * .75) : c);
  const launch = (L) => {
    const K = KINDS[L.kind] ?? KINDS.peony, b = ends.indexOf(Math.min(...ends)), rise = K.ground ? 1e-3 : RISE[0] + Math.random() * (RISE[1] - RISE[0]);
    const h = K.ground ? .4 + (K.shape === 11 ? 3 : 0) : height[0] * (L.high < .55 ? L.high / .55 : 1) + (height[1] - height[0]) * Math.max(0, (L.high - .55) / .45), lean = L.lean * h * .62;
    const x = centre[0] + L.u * spread + lean, y = centre[1] + h, z = centre[2] + L.w * spread * .5, t0 = clock + rise, c = mixed(L.colour, K.tint);
    // (its numbers, in starAt's order; the climb from straight under for a shell, from the foot of the fan for a leaning one)
    const say = [[x, y, z, t0], [...c, K.shape], [K.drag, K.speed * (K.ground || K.shape === 8 ? 1 : L.size), K.grav, K.life], [rise, lean, h, 0], [K.size, K.trail, K.burns, K.shape === 11 ? Math.random() * .8 - .4 : Math.random() * 6.28], [...mixed(L.tip, K.tint), 0]];
    say.forEach((v, i) => told[b * SLOT + i].set(...v));
    ends[b] = t0 + K.life + K.burns; lastEnd = Math.max(lastEnd, ends[b]);
    if (K.flash) { flashes.push([t0, x, y, z, ...c, K.flash * (.6 + .4 * L.size)]); if (flashes.length > 8) flashes.shift(); }
    // the sounds: the whistle now, the bang when the light has gone and its sound has come the distance
    const dist = Math.hypot(camera.position.x - x, camera.position.y - y, camera.position.z - z), late = rise + dist / 343;
    if (!K.ground && L.kind !== "comet") sound("whistle", .5 / Math.max(1, dist / 60), 0);
    if (K.bang) sound("bang", Math.min(1, K.bang / Math.max(dist, 30)), late);
    if (K.crackle) for (let s = 0; s <= K.burns; s += 1.6) sound("crackle", Math.min(.8, 90 / Math.max(dist, 30)) * K.crackle * (K.burns ? .35 : 1), late + (K.burns ? s : 1.1));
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
  return {
    mesh,
    active: () => clock < lastEnd || queue.length > 0,
    // the latest burst, for those watching: [t0, x, y, z, ...] (when it burst and where; null before the first) -- one
    // that has burst: a flash is listed at its launch, its t0 the rise ahead
    lastBurst() { for (let k = flashes.length - 1; k >= 0; k--) if (flashes[k][0] <= clock) return flashes[k]; return null; },
    show() { queue = queue.concat(score(acts, { palette, only }).map((L) => ({ ...L, t: L.t + clock }))).sort((p, q) => p.t - q.t); },
    update(t) {
      clock = t; U.t.value = t;
      while (queue.length && queue[0].t <= t) launch(queue.shift());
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
