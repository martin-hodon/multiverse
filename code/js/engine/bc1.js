// BC1 (DXT1) COMPRESSION OF A SQUARE RGBA LAYER, mipmaps and all (2026-12-02). The finish tiles' array (archmat.js) was
// 288 layers of 512 x 512 RGBA with their mipmaps -- 384 MB of GPU memory, and on a machine without a GPU of its own that
// is 384 MB of the system's RAM. A BC1 block is 8 bytes for 4 x 4 texels, one eighth of RGBA: the same array is 48 MB.
// The tiles are read for their colour only (archmat finishTexel: .rgb), so BC1's lack of a real alpha costs nothing.
//   The encoder is the classic quick one (as stb_dxt's): the block's principal colour axis by a few power iterations of
// its covariance, the end points the texels furthest along it, every texel its nearest of the four colours on that
// line, then one least-squares refit of the two ends to those choices. The colours are sRGB, as the GPU format reads
// them (bc1-rgba-unorm-srgb); the mipmaps are made here (a compressed texture cannot be drawn into), each a 2 x 2 mean
// in linear light, as the GPU's own mipmaps of an sRGB texture are.
//   bc1Levels(rgba, R) -> [{ data, width, height, bytesPerRow, rows }] level 0 (R x R) down to 1 x 1
const S2L = new Float32Array(256), L2S = new Uint8Array(4096);
for (let i = 0; i < 256; i++) { const c = i / 255; S2L[i] = c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; }
for (let i = 0; i < 4096; i++) { const l = i / 4095; L2S[i] = Math.round(255 * (l <= .0031308 ? l * 12.92 : 1.055 * l ** (1 / 2.4) - .055)); }

const P = new Float32Array(48);   // (one block's texels, r g b)
const to565 = (r, g, b) => ((Math.min(31, Math.max(0, Math.round(r * 31 / 255))) << 11) | (Math.min(63, Math.max(0, Math.round(g * 63 / 255))) << 5) | Math.min(31, Math.max(0, Math.round(b * 31 / 255))));
const r5 = (c) => { const v = c >> 11; return (v << 3) | (v >> 2); }, g6 = (c) => { const v = (c >> 5) & 63; return (v << 2) | (v >> 4); }, b5 = (c) => { const v = c & 31; return (v << 3) | (v >> 2); };
const IDX = [1, 3, 2, 0];   // (a texel's step along c1 -> c0, 0..3, as BC1's index: c1 = 1, 1/3 = 3, 2/3 = 2, c0 = 0)
const W0 = [1, 0, 2 / 3, 1 / 3];   // (each index's share of c0)

// the indices for c0, c1 (565): every texel's nearest of the four colours along the line; returns the 32-bit index word
function indices(c0, c1) {
  const ar = r5(c0), ag = g6(c0), ab = b5(c0), br = r5(c1), bg = g6(c1), bb = b5(c1);
  const dr = ar - br, dg = ag - bg, db = ab - bb, dd = dr * dr + dg * dg + db * db;
  let word = 0;
  if (dd === 0) return 0;
  for (let i = 0; i < 16; i++) {
    const t = ((P[i * 3] - br) * dr + (P[i * 3 + 1] - bg) * dg + (P[i * 3 + 2] - bb) * db) / dd;
    const s = Math.min(3, Math.max(0, Math.round(t * 3)));
    word |= IDX[s] << (i * 2);
  }
  return word >>> 0;
}
function block(out, o) {   // (the 16 texels in P -> 8 bytes at out[o])
  let mr = 0, mg = 0, mb = 0;
  for (let i = 0; i < 48; i += 3) { mr += P[i]; mg += P[i + 1]; mb += P[i + 2]; }
  mr /= 16; mg /= 16; mb /= 16;
  let crr = 0, crg = 0, crb = 0, cgg = 0, cgb = 0, cbb = 0;
  for (let i = 0; i < 48; i += 3) {
    const r = P[i] - mr, g = P[i + 1] - mg, b = P[i + 2] - mb;
    crr += r * r; crg += r * g; crb += r * b; cgg += g * g; cgb += g * b; cbb += b * b;
  }
  let c0, c1;
  if (crr + cgg + cbb < 1e-3) { c0 = c1 = to565(mr, mg, mb); }
  else {
    let vr = .9, vg = 1, vb = .7;
    for (let k = 0; k < 4; k++) {
      const r = crr * vr + crg * vg + crb * vb, g = crg * vr + cgg * vg + cgb * vb, b = crb * vr + cgb * vg + cbb * vb;
      const m = Math.max(Math.abs(r), Math.abs(g), Math.abs(b)) || 1;
      vr = r / m; vg = g / m; vb = b / m;
    }
    let lo = Infinity, hi = -Infinity, il = 0, ih = 0;
    for (let i = 0; i < 16; i++) { const d = P[i * 3] * vr + P[i * 3 + 1] * vg + P[i * 3 + 2] * vb; if (d < lo) { lo = d; il = i; } if (d > hi) { hi = d; ih = i; } }
    c0 = to565(P[ih * 3], P[ih * 3 + 1], P[ih * 3 + 2]); c1 = to565(P[il * 3], P[il * 3 + 1], P[il * 3 + 2]);
    if (c0 !== c1) {   // (one refit: the two ends that best give each texel its chosen mix)
      if (c0 < c1) { const t = c0; c0 = c1; c1 = t; }
      const w = indices(c0, c1);
      let aa = 0, bb = 0, ab = 0, ar = 0, ag = 0, abl = 0, br = 0, bg = 0, bbl = 0;
      for (let i = 0; i < 16; i++) {
        const a = W0[(w >>> (i * 2)) & 3], b = 1 - a, r = P[i * 3], g = P[i * 3 + 1], bl = P[i * 3 + 2];
        aa += a * a; bb += b * b; ab += a * b; ar += a * r; ag += a * g; abl += a * bl; br += b * r; bg += b * g; bbl += b * bl;
      }
      const det = aa * bb - ab * ab;
      if (Math.abs(det) > 1e-6) {
        const f = 1 / det;
        const n0 = to565((ar * bb - br * ab) * f, (ag * bb - bg * ab) * f, (abl * bb - bbl * ab) * f);
        const n1 = to565((br * aa - ar * ab) * f, (bg * aa - ag * ab) * f, (bbl * aa - abl * ab) * f);
        if (n0 !== n1) { c0 = n0; c1 = n1; }
      }
    }
  }
  if (c0 < c1) { const t = c0; c0 = c1; c1 = t; }   // (c0 > c1: the four-colour mode)
  const w = c0 === c1 ? 0 : indices(c0, c1);
  out[o] = c0 & 255; out[o + 1] = c0 >> 8; out[o + 2] = c1 & 255; out[o + 3] = c1 >> 8;
  out[o + 4] = w & 255; out[o + 5] = (w >>> 8) & 255; out[o + 6] = (w >>> 16) & 255; out[o + 7] = w >>> 24;
}
function encode(src, w, h) {   // (an RGBA level w x h -> its BC1 blocks; a level under 4 texels repeats its edge)
  const bw = Math.max(1, (w + 3) >> 2), bh = Math.max(1, (h + 3) >> 2), out = new Uint8Array(bw * bh * 8);
  for (let by = 0; by < bh; by++) for (let bx = 0; bx < bw; bx++) {
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) {
      const sx = Math.min(w - 1, bx * 4 + x), sy = Math.min(h - 1, by * 4 + y), s = (sy * w + sx) * 4, d = (y * 4 + x) * 3;
      P[d] = src[s]; P[d + 1] = src[s + 1]; P[d + 2] = src[s + 2];
    }
    block(out, (by * bw + bx) * 8);
  }
  return { data: out, width: bw * 4, height: bh * 4, bytesPerRow: bw * 8, rows: bh };
}
function half(src, w) {   // (an RGBA level w x w -> w/2 x w/2: the mean of each 2 x 2 in linear light)
  const n = w >> 1, out = new Uint8Array(n * n * 4);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const a = ((2 * y) * w + 2 * x) * 4, b = a + 4, c = a + w * 4, d = c + 4, o = (y * n + x) * 4;
    for (let k = 0; k < 3; k++) out[o + k] = L2S[Math.round((S2L[src[a + k]] + S2L[src[b + k]] + S2L[src[c + k]] + S2L[src[d + k]]) * 1023.75)];
    out[o + 3] = 255;
  }
  return out;
}
export function bc1Levels(rgba, R) {
  const levels = [];
  let src = rgba;
  for (let w = R; w >= 1; w >>= 1) {
    levels.push(encode(src, w, w));
    if (w > 1) src = half(src, w);
  }
  return levels;
}
// (the bytes a layer takes, all its levels: the array's size in the log)
export const bc1Bytes = (R) => { let b = 0; for (let w = R; w >= 1; w >>= 1) b += Math.max(1, (w + 3) >> 2) ** 2 * 8; return b; };

// BC3 (DXT5): a BC1 colour block after an alpha block of its own -- two end values and eight steps between them, three
// bits a texel -- 16 bytes for 4 x 4 texels, a quarter of RGBA (2026-12-02: the plants' spray atlases, code/js/plants/bake.js,
// whose leaves are cut out by their alpha). A level of any shape (the atlases are 1280 x 512): bc3Levels(rgba, w, h)
// -> the levels as bc1Levels', down to 1 x 1, each made from the one before as a 2 x 2 mean (the colour in linear light,
// the alpha as it is: as the GPU's own mipmaps were).
const A = new Uint8Array(16);
function alphaBlock(out, o) {   // (the 16 alphas in A -> 8 bytes at out[o]: a0 > a1, the eight-step mode)
  let lo = 255, hi = 0;
  for (let i = 0; i < 16; i++) { if (A[i] < lo) lo = A[i]; if (A[i] > hi) hi = A[i]; }
  out[o] = hi; out[o + 1] = lo;
  if (hi === lo) return;   // (every index 0: the array is zeroed)
  for (let i = 0, bit = 0; i < 16; i++, bit += 3) {
    const s = Math.round((hi - A[i]) / (hi - lo) * 7), idx = s === 0 ? 0 : s === 7 ? 1 : s + 1;   // (0 a0, 1 a1, 2..7 a0 -> a1)
    const b = o + 2 + (bit >> 3), sh = bit & 7;
    out[b] |= (idx << sh) & 255;
    if (sh > 5) out[b + 1] |= idx >> (8 - sh);
  }
}
function encode3(src, w, h) {
  const bw = Math.max(1, (w + 3) >> 2), bh = Math.max(1, (h + 3) >> 2), out = new Uint8Array(bw * bh * 16);
  for (let by = 0; by < bh; by++) for (let bx = 0; bx < bw; bx++) {
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) {
      const sx = Math.min(w - 1, bx * 4 + x), sy = Math.min(h - 1, by * 4 + y), s = (sy * w + sx) * 4, d = (y * 4 + x) * 3;
      P[d] = src[s]; P[d + 1] = src[s + 1]; P[d + 2] = src[s + 2]; A[y * 4 + x] = src[s + 3];
    }
    const o = (by * bw + bx) * 16;
    alphaBlock(out, o); block(out, o + 8);
  }
  return { data: out, width: w, height: h, bytesPerRow: bw * 16, rows: bh };
}
function half2(src, w, h) {   // (w x h -> max(1, w/2) x max(1, h/2); a side already 1 is not halved)
  const nw = Math.max(1, w >> 1), nh = Math.max(1, h >> 1), out = new Uint8Array(nw * nh * 4);
  const dx = w > 1 ? 4 : 0, dy = h > 1 ? w * 4 : 0;
  for (let y = 0; y < nh; y++) for (let x = 0; x < nw; x++) {
    const a = ((h > 1 ? 2 * y : y) * w + (w > 1 ? 2 * x : x)) * 4, b = a + dx, c = a + dy, d = c + dx, o = (y * nw + x) * 4;
    for (let k = 0; k < 3; k++) out[o + k] = L2S[Math.round((S2L[src[a + k]] + S2L[src[b + k]] + S2L[src[c + k]] + S2L[src[d + k]]) * 1023.75)];
    out[o + 3] = (src[a + 3] + src[b + 3] + src[c + 3] + src[d + 3] + 2) >> 2;
  }
  return out;
}
export function bc3Levels(rgba, w, h) {
  const levels = [];
  let src = rgba;
  for (;;) {
    levels.push(encode3(src, w, h));
    if (w === 1 && h === 1) return levels;
    src = half2(src, w, h); w = Math.max(1, w >> 1); h = Math.max(1, h >> 1);
  }
}
