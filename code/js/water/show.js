// THE SHOW A FOUNTAIN PLAYS (2026-12-31): how high each jet stands and what light it is in, second by second -- one shared
// function of the clock, run on the GPU for each drop at the moment it left its spout (waterworks.js). A jet plays by its
// `play`: [show, ring, angle]: ring 0 the middle one, 1 .. 3 outward; angle its place round (or along) in turns, 0 .. 1.
import { wgslFn } from "three/tsl";
export const SHOWS = { none: 0, magic: 1, avenue: 2, lit: 3 };
// MAGIC (Barcelona's Font Magica, Carles Buigas, 1929): four figures of FIGURE seconds each, one melting into the next -- the
// great middle jet over low crowns; crowns that swell in turn from the middle out; a wave running round; all of it up, beating.
// AVENUE: a row of jets along a walk, a slow wave passing down it. LIT: water that plays nothing, only lit from under (a cascade).
export const FIGURE = 16;
const parts = [wgslFn(`
  fn showFigure(k: i32, ring: f32, a: f32, t: f32) -> f32 {
    let turn = 6.2831853;
    if (k == 0) { return select(0.42 + 0.06 * sin(t * 1.3 + ring), 1.0, ring < 0.5); }
    if (k == 1) { return 0.25 + 0.7 * pow(0.5 + 0.5 * sin(t * 1.15 - ring * 1.5), 2.0); }
    if (k == 2) { return select(0.3 + 0.68 * pow(0.5 + 0.5 * sin(a * turn * 2.0 - t * 1.6 * select(-1.0, 1.0, fract(ring * 0.5) > 0.25)), 1.5), 0.6, ring < 0.5); }
    return 0.62 + 0.38 * pow(abs(sin(t * 1.9 + ring * 0.35)), 0.7);
  }`)];
const height = wgslFn(`
  fn showHeight(show: f32, ring: f32, a: f32, t: f32, seed: f32) -> f32 {
    let breath = 0.965 + 0.035 * sin(t * 5.3 + seed * 40.0) * sin(t * 3.1 + seed * 90.0);   // (no pump is quite even)
    if (show < 0.5 || show > 2.5) { return breath; }
    if (show > 1.5) { return breath * (0.62 + 0.38 * sin(t * 0.8 - a * 25.0)); }
    let f = t / ${FIGURE.toFixed(1)}; let k = i32(floor(f)) & 3; let m = smoothstep(0.86, 1.0, fract(f));
    return breath * mix(showFigure(k, ring, a, t), showFigure((k + 1) & 3, ring, a, t), m);
  }`, parts);
const light = wgslFn(`
  fn showLight(show: f32, ring: f32, a: f32, t: f32) -> vec3<f32> {
    if (show < 0.5) { return vec3<f32>(0.0); }
    if (show > 1.5) { return vec3<f32>(1.0, 0.84, 0.58) * 0.85; }   // (the avenue, the cascades: warm white)
    // (each ring its own hue, all of them wandering round the wheel -- rose, gold, green, blue, violet)
    let h = fract(t * 0.021 + ring * 0.13 + 0.05 * sin(a * 6.2831853 + t * 0.3));
    let c = 0.55 + 0.45 * cos(6.2831853 * (vec3<f32>(h) + vec3<f32>(0.0, 0.33, 0.67)));
    return mix(c * c, vec3<f32>(0.6), 0.14) * 1.35;
  }`, parts);
export const showWGSL = wgslFn(`fn showNone() -> f32 { return 0.0; }`, [height, light]);
