// THE LOFT: the shape of a piece of cloth that hangs round the body -- not a cone between two rings but up to KNOTS oval
// SECTIONS down its axis, [s, w, d, c]: how far down (metres from its top), half as wide across, half as deep front to back,
// and how far its middle lies forward of the axis. Between two sections every measure runs on a monotone cubic: no
// overshoot, so a cloth cut to clear the body at its knots clears it between them.
//
// A fifth number, the ROOM: how far the cloth stands off what it hangs over there -- how deep its folds may go.
//
//   sectionAt(knots, s)   on the CPU (the tailor, the clipping check, jewelry): { w, d, c, f, b } (f before, b behind)
//   reachAt(knots, s, th) how far from the axis its cloth is at angle th round from the front
//   loftFn(texelFn, name) the same in WGSL: loftAt(sTex, k0, s) -> (w, d, c, room); k0 the first knot's texel
import { wgslFn } from "three/tsl";

export const KNOTS = 6;

const tangent = (m0, m1) => (m0 * m1 <= 0 ? 0 : 2 * m0 * m1 / (m0 + m1));
export function sectionAt(K, s) {
  const n = K.length, x = Math.max(K[0][0], Math.min(K[n - 1][0], s));
  let j = 0;
  while (j < n - 2 && x > K[j + 1][0]) j++;
  const A = K[j], B = K[j + 1], h = Math.max(B[0] - A[0], 1e-5), t = (x - A[0]) / h, t2 = t * t, t3 = t2 * t;
  const run = (k) => {
    const m = (B[k] - A[k]) / h;
    const a = j > 0 ? tangent((A[k] - K[j - 1][k]) / Math.max(A[0] - K[j - 1][0], 1e-5), m) : m;
    const b = j < n - 2 ? tangent(m, (K[j + 2][k] - B[k]) / Math.max(K[j + 2][0] - B[0], 1e-5)) : m;
    return (2 * t3 - 3 * t2 + 1) * A[k] + (t3 - 2 * t2 + t) * h * a + (3 * t2 - 2 * t3) * B[k] + (t3 - t2) * h * b;
  };
  const w = run(1), d = run(2), c = run(3);
  return { w, d, c, f: c + d, b: d - c, room: A[4] === undefined ? 1 : run(4) };
}
export function reachAt(K, s, th) {
  const { w, d, c } = sectionAt(K, s), C = Math.cos(th), S = Math.sin(th);
  // (the ray from the axis met with the oval, its middle c forward)
  const a = C * C / (d * d) + S * S / (w * w), b = -2 * c * C / (d * d), e = c * c / (d * d) - 1;
  return (-b + Math.sqrt(Math.max(0, b * b - 4 * a * e))) / (2 * a);
}
// the same knots cut off at `s1` (a skirt's cloth above a seat), or resampled to exactly KNOTS of them
export const cutKnots = (K, s1) => [...K.filter((k) => k[0] < s1 - 1e-3), (() => { const q = sectionAt(K, s1); return [s1, q.w, q.d, q.c, q.room]; })()];
export function fullKnots(K) {
  const out = K.map((k) => [...k]);
  while (out.length < KNOTS) {                               // (short of knots: the longest stretch halved, on the curve itself)
    let j = 1;
    for (let i = 2; i < out.length; i++) if (out[i][0] - out[i - 1][0] > out[j][0] - out[j - 1][0]) j = i;
    const s = (out[j][0] + out[j - 1][0]) / 2, q = sectionAt(K, s);
    out.splice(j, 0, [s, q.w, q.d, q.c, q.room]);
  }
  return out;
}

// (a knot in a texel: its middle and its room in one number -- the room in whole millimetres times 8, the middle plus 4)
export const packKnot = ([s, w, d, c, room = 1]) => [s, w, d, 8 * Math.round(1000 * Math.max(0, Math.min(1, room))) + c + 4];
const unpackKnot = (v, k) => `let ${v}8 = floor(${k}.w / 8.0);\n    let ${v} = vec4<f32>(${k}.yz, ${k}.w - 8.0 * ${v}8 - 4.0, ${v}8 * 0.001);`;
// A FOLDED SHEET -- a collar: up from its seam round the neck, over, and down on the shoulders -- is the same five numbers a
// knot, run through along the cloth instead of down the axis (its s goes up and comes down again), and its fifth is a TIP: how
// much further it falls at the front, a collar's points. foldAt(sTex, k0, u 0..1, cos of the angle from the front) -> (s, w, d, c)
export const foldFn = (texel) => wgslFn(`
  fn foldAt(sTex: texture_2d<f32>, k0: i32, u: f32, cosF: f32) -> vec4<f32> {
    let x = clamp(u, 0.0, 1.0) * ${KNOTS - 1}.0;
    let j = min(i32(x), ${KNOTS - 2});
    let t = x - f32(j);
    var K = array<vec4<f32>, 4>();
    let front = pow(0.5 + 0.5 * cosF, 8.0);
    for (var i: i32 = 0; i < 4; i = i + 1) {
      let T = texel(sTex, k0 + clamp(j + i - 1, 0, ${KNOTS - 1}));
      let tip = floor(T.w / 8.0);
      K[i] = vec4<f32>(T.x + 0.001 * tip * front, T.y, T.z, T.w - 8.0 * tip - 4.0);
    }
    let a = 0.5 * (K[2] - K[0]);
    let b = 0.5 * (K[3] - K[1]);
    let t2 = t * t;
    let t3 = t2 * t;
    return (2.0 * t3 - 3.0 * t2 + 1.0) * K[1] + (t3 - 2.0 * t2 + t) * a + (3.0 * t2 - 2.0 * t3) * K[2] + (t3 - t2) * b;
  }
`, [texel]);

export const loftFn = (texel) => wgslFn(`
  fn loftAt(sTex: texture_2d<f32>, k0: i32, s: f32) -> vec4<f32> {
    var j = 0;
    for (var i: i32 = 1; i < ${KNOTS - 1}; i = i + 1) { if (s > texel(sTex, k0 + i).x) { j = i; } }
    let A = texel(sTex, k0 + j);
    let B = texel(sTex, k0 + j + 1);
    ${unpackKnot("va", "A")}
    ${unpackKnot("vb", "B")}
    let h = max(B.x - A.x, 1e-5);
    let t = clamp((s - A.x) / h, 0.0, 1.0);
    let m = (vb - va) / h;
    var a = m;
    var b = m;
    if (j > 0) {
      let Z = texel(sTex, k0 + j - 1);
      ${unpackKnot("vz", "Z")}
      let q = (va - vz) / max(A.x - Z.x, 1e-5);
      a = select(vec4<f32>(0.0), 2.0 * q * m / (q + m), q * m > vec4<f32>(1e-12));
    }
    if (j < ${KNOTS - 2}) {
      let Z = texel(sTex, k0 + j + 2);
      ${unpackKnot("vz", "Z")}
      let q = (vz - vb) / max(Z.x - B.x, 1e-5);
      b = select(vec4<f32>(0.0), 2.0 * q * m / (q + m), q * m > vec4<f32>(1e-12));
    }
    let t2 = t * t;
    let t3 = t2 * t;
    return (2.0 * t3 - 3.0 * t2 + 1.0) * va + (t3 - 2.0 * t2 + t) * h * a + (3.0 * t2 - 2.0 * t3) * vb + (t3 - t2) * h * b;
  }
`, [texel]);
