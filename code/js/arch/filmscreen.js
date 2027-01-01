// THE FILM on a cinema's screen (a building's `screen` markers): four shots that follow one another -- a sun going down over
// the sea, a train of hills passing under a moon, a city by night, a balloon over dunes -- each fading in and out, in the
// grain and flicker of a projector. All of it one material over one quad a screen, from the clock alone.
//
//   const films = createFilms(scene, [{ x, y, z, w, h, yaw }]);   // the foot's middle, the size, the way it faces (+z at 0)
//   films.update(t)
import * as THREE from "three";
import { uniform, uv, vec2, vec3, float, floor, fract, sin, mix, step, smoothstep, hash, select, Fn } from "three/tsl";

const SHOT = 11, FADE = .07, ASPECT = 2.2;   // seconds a shot runs; the share of it a fade takes; the picture's width in heights

const hill = (x, y, base, high, seed) => step(y, float(base).add(sin(x.mul(2.1).add(seed)).mul(high)).add(sin(x.mul(5.3).add(seed * 2.7)).mul(high * .4)));
const disc = (p, x, y, r) => smoothstep(r, r * .94, p.sub(vec2(x, y)).length());

function sea(p, t) {
  const sun = vec2(ASPECT * .6, float(.72).sub(t.mul(.026))), sky = mix(vec3(1, .52, .2), vec3(.22, .2, .42), smoothstep(.4, 1, p.y));
  const above = mix(sky, vec3(1, .86, .55), smoothstep(.13, .12, p.sub(sun).length()));
  const glint = step(.55, sin(p.y.mul(150).add(t.mul(3)).add(sin(p.x.mul(24)).mul(1.4)))).mul(smoothstep(.34, 0, p.x.sub(sun.x).abs().add(p.y.mul(.2))));
  return select(p.y.greaterThan(.4), above, mix(vec3(.1, .13, .26), vec3(1, .68, .36), glint.mul(.8)));
}
function hills(p, t) {
  let c = mix(vec3(.1, .16, .3), vec3(.03, .05, .13), p.y);
  c = mix(c, vec3(.95, .94, .82), disc(p, 1.6, .78, .085));
  c = mix(c, vec3(.08, .12, .2), hill(p.x.add(t.mul(.03)), p.y, .46, .09, 1));
  c = mix(c, vec3(.05, .08, .13), hill(p.x.add(t.mul(.09)), p.y, .32, .07, 4));
  return mix(c, vec3(.02, .03, .05), hill(p.x.add(t.mul(.26)), p.y, .16, .05, 8));
}
function city(p, t) {
  const x = p.x.add(t.mul(.035)).mul(9), n = floor(x), top = hash(n.add(7)).mul(.5).add(.22), house = step(p.y, top);
  const cell = vec2(floor(fract(x).mul(5)), floor(p.y.mul(34))), pane = fract(x.mul(5)).sub(.5).abs().lessThan(.3).and(fract(p.y.mul(34)).sub(.5).abs().lessThan(.28));
  const lit = select(pane, step(.6, hash(n.mul(57).add(cell.x.mul(13)).add(cell.y.mul(131)))), 0);
  return mix(mix(vec3(.34, .17, .3), vec3(.05, .05, .15), p.y), mix(vec3(.035, .04, .07), vec3(1, .8, .42), lit), house);
}
function balloon(p, t) {
  const at = vec2(t.mul(.05).add(.7), sin(t.mul(.5)).mul(.02).add(t.mul(.012)).add(.6)), q = p.sub(at);
  let c = mix(vec3(.98, .86, .66), vec3(.36, .62, .84), p.y);
  c = mix(c, mix(vec3(.82, .16, .12), vec3(.96, .9, .78), step(0, sin(q.x.mul(60)))), smoothstep(.13, .125, vec2(q.x, q.y.mul(.88)).length()));
  c = mix(c, vec3(.3, .17, .08), step(q.x.abs(), .025).mul(step(q.y.add(.2).abs(), .02)));
  c = mix(c, vec3(.86, .62, .34), hill(p.x.add(t.mul(.02)), p.y, .28, .06, 2));
  return mix(c, vec3(.7, .43, .2), hill(p.x.add(t.mul(.05)), p.y, .14, .06, 5));
}

export function createFilms(scene, screens) {
  if (!screens.length) return { count: 0, update() {} };
  const clock = uniform(0);
  const picture = Fn(() => {
    const p = uv().mul(vec2(ASPECT, 1)), k = clock.div(SHOT), t = fract(k).mul(SHOT), n = floor(k).mod(4), f = fract(k);
    const shot = select(n.lessThan(1), sea(p, t), select(n.lessThan(2), hills(p, t), select(n.lessThan(3), city(p, t), balloon(p, t))));
    const cut = smoothstep(0, FADE, f).mul(smoothstep(1, 1 - FADE, f)), flicker = sin(clock.mul(47)).mul(.03).add(1);
    const grain = hash(floor(uv().mul(vec2(420, 190))).dot(vec2(1, 421)).add(floor(clock.mul(18)).mul(97))).sub(.5).mul(.06);
    return shot.mul(cut).mul(flicker).add(grain).max(.004);
  });
  const material = new THREE.MeshBasicNodeMaterial(); material.colorNode = picture();
  const meshes = screens.map((s) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(s.w, s.h), material);
    m.position.set(s.x, s.y + s.h / 2, s.z); m.rotation.y = s.yaw; m.name = "film";
    scene.add(m);
    return m;
  });
  return { count: meshes.length, meshes, update(t) { clock.value = t % (SHOT * 400); } };
}
