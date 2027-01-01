// SMALL NUMBERS' HELPERS, shared (2026-11-25): the same one-liners were written again in a dozen modules (as the
// seeded draws were before rng.js). Pure, no three. (Not used by the sources the startup cache hashes -- pregen.js
// SECTIONS, the baked shapes' mesher: an edit there would send their cache back to building.)
export const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
export const lerp = (a, b, t) => a + (b - a) * t;
// the smooth step from 0 at a to 1 at b (as GLSL's smoothstep), and the same over 0..1
export const smoothstep = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export const smooth01 = (u) => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); };
// a full turn, a degree; an angle brought into [-pi, pi) -- the same expression ~25 modules wrote out (bit-identical:
// `b - a + PI` is `(b - a) + PI`) -- and the signed turn from a to b
export const TAU = 2 * Math.PI, DEG = Math.PI / 180;
export const wrapPi = (v) => ((v + Math.PI) % TAU + TAU) % TAU - Math.PI;
export const angDiff = (a, b) => wrapPi(b - a);
