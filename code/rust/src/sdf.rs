//! THE SCULPTED BODIES' FIELD (sculpt.js field), in Rust: a body's primitives as sculpt.js `prepare` made them (their
//! numbers handed over flat by ../sdfwasm.js), their smooth union and carving, and the attributes blended along --
//! every expression in the order sculpt.js writes it, so each distance and attribute is the very same float (IEEE
//! doubles, no fused multiply-adds; Math.min/max/sign with their NaN and -0 rules; V8's hypot as sculpt.js hyp3).
use std::collections::HashMap;

const INF: f64 = f64::INFINITY;
const TOL: f64 = 1e-12;

// ---- JS's numbers -----------------------------------------------------------------------------------------------
#[inline(always)]
fn jmin(a: f64, b: f64) -> f64 {
    if a.is_nan() || b.is_nan() { return f64::NAN; }
    if a < b { a } else if b < a { b } else if a.is_sign_negative() { a } else { b }
}
#[inline(always)]
fn jmax(a: f64, b: f64) -> f64 {
    if a.is_nan() || b.is_nan() { return f64::NAN; }
    if a > b { a } else if b > a { b } else if a.is_sign_negative() { b } else { a }
}
#[inline(always)]
fn jsign(x: f64) -> f64 { if x > 0.0 { 1.0 } else if x < 0.0 { -1.0 } else { x } }
#[inline(always)]
fn clamp01(x: f64) -> f64 { if x < 0.0 { 0.0 } else if x > 1.0 { 1.0 } else { x } }
#[inline(always)]
fn or(v: f64, alt: f64) -> f64 { if v == 0.0 || v.is_nan() { alt } else { v } }   // (JS's `v || alt`)
#[inline(always)]
fn sstep01(a: f64, b: f64, x: f64) -> f64 { let t = clamp01((x - a) / or(b - a, 1e-12)); t * t * (3.0 - 2.0 * t) }

/// sculpt.js hyp3
#[inline(always)]
pub fn hyp3(a: f64, b: f64, c: f64) -> f64 { (a * a + b * b + c * c).sqrt() }

fn round_cone(px: f64, py: f64, pz: f64, a: &[f64], b: &[f64], r1: f64, r2: f64) -> f64 {
    let (bx, by, bz) = (b[0] - a[0], b[1] - a[1], b[2] - a[2]);
    let l2 = bx * bx + by * by + bz * bz;
    let rr = r1 - r2;
    let a2 = l2 - rr * rr;
    let (ax, ay, az) = (px - a[0], py - a[1], pz - a[2]);
    if a2 <= 1e-12 { let d1 = hyp3(ax, ay, az) - r1; let d2 = hyp3(px - b[0], py - b[1], pz - b[2]) - r2; return jmin(d1, d2); }
    let il2 = 1.0 / l2;
    let y = ax * bx + ay * by + az * bz;
    let z = y - l2;
    let (qx, qy, qz) = (ax * l2 - bx * y, ay * l2 - by * y, az * l2 - bz * y);
    let x2 = qx * qx + qy * qy + qz * qz;
    let y2 = y * y * l2;
    let z2 = z * z * l2;
    let k = jsign(rr) * rr * rr * x2;
    if jsign(z) * a2 * z2 > k { return (x2 + z2).sqrt() * il2 - r2; }
    if jsign(y) * a2 * y2 < k { return (x2 + y2).sqrt() * il2 - r1; }
    ((x2 * a2 * il2).sqrt() + y * rr) * il2 - r1
}
#[inline(always)]
fn off(lb: f64, r: f64, m: f64) -> bool { lb - m > 1e-6 * (r + lb.abs()) + 1e-9 }

// ---- the program as sdfwasm.js writes it --------------------------------------------------------------------------
struct Rd<'a> { a: &'a [f64], i: usize }
impl<'a> Rd<'a> {
    fn f(&mut self) -> f64 { let v = self.a[self.i]; self.i += 1; v }
    fn u(&mut self) -> usize { self.f() as usize }
    fn b(&mut self) -> bool { self.f() != 0.0 }
    fn n(&mut self, n: usize) -> Vec<f64> { let v = self.a[self.i..self.i + n].to_vec(); self.i += n; v }
    fn arr(&mut self) -> Vec<f64> { let n = self.u(); self.n(n) }
    fn idx(&mut self) -> Vec<usize> { self.arr().into_iter().map(|v| v as usize).collect() }
}

enum Kind {
    Sphere { c: [f64; 3], r: f64 },
    Ell { c: [f64; 3], r: [f64; 3], r2: [f64; 3], rmin: f64, rot: Option<[f64; 9]> },
    Boxy { c: [f64; 3], r: [f64; 3], rd: f64, rot: Option<[f64; 9]> },
    Cone { a: [f64; 3], b: [f64; 3], ra: f64, rb: f64 },
    Tube { per: usize, sb: Vec<f64>, gb: Vec<f64>, segs: Vec<f64>, glb: Vec<f64> },
    Sweep(Box<Sweep>),
    Sheet(Box<Sheet>),
    Tri { a: [f64; 3], ba: [f64; 3], cb: [f64; 3], ac: [f64; 3], nor: [f64; 3], b: [f64; 3], c: [f64; 3], e0: [f64; 3], e1: [f64; 3], e2: [f64; 3], nn: f64, r: f64 },
    Dabs { kids: Vec<Prim>, h: f64, grid: HashMap<i64, Vec<u32>> },
}
struct Sweep { g: usize, ell: bool, px: Vec<f64>, pr: Vec<f64>, pa: Vec<f64>, ps: Vec<f64>, pu: Vec<f64>, sb: Vec<f64>, gb: Vec<f64>, glb: Vec<f64>,
               last: f64, atf: Option<SweepAtf> }
struct SweepAtf { buf: Vec<f64>, base: Vec<f64>, chain: Option<Vec<usize>>, knots: Vec<[f64; 2]>, wts: Vec<f64>, bands: Option<Vec<[f64; 5]>>, len: f64, e: f64 }
struct Sheet { g: usize, x: Vec<f64>, t: Vec<usize>, fb: Vec<f64>, gb: Vec<f64>, glb: Vec<f64>, last: usize, lw: [f64; 3], w: [f64; 3], atf: Option<SheetAtf> }
struct SheetAtf { buf: Vec<f64>, s: Vec<usize>, own: i64, skin: Vec<usize> }

struct Prim { kind: Kind, sub: bool, paint: bool, k: f64, kc: f64, bc: [f64; 3], br: f64, at: Option<Vec<f64>>, lumps: Option<(f64, f64, f64)>, steep: (f64, f64) }

// HOW FAST A SHAPE'S DISTANCE CAN CHANGE: (flat, slope). A round shape's changes a metre in a metre. An ellipsoid's, and an
// elliptic sweep's, is k0 (k0 - 1) / k1, which lies between its shortest and its longest radius times (k0 - 1) and swings
// from one to the other as a point goes round its middle: `flat` is the longest over the shortest. `slope`: a sweep's or a
// sheet's own radii change along it.
fn steepness(kind: &Kind) -> (f64, f64) {
    match kind {
        Kind::Ell { r, .. } => (jmax(jmax(r[0], r[1]), r[2]) / jmin(jmin(r[0], r[1]), r[2]), 1.0),
        Kind::Sweep(s) => (if s.ell { s.pa.iter().fold(1.0, |m, &a| jmax(m, jmax(a, 1.0 / a))) } else { 1.0 }, 2.0),
        Kind::Sheet(_) => (1.0, 2.0),
        _ => (1.0, 1.0),
    }
}

fn v3(v: &[f64]) -> [f64; 3] { [v[0], v[1], v[2]] }
fn sub3(u: [f64; 3], v: [f64; 3]) -> [f64; 3] { [u[0] - v[0], u[1] - v[1], u[2] - v[2]] }
fn dt(u: [f64; 3], v: [f64; 3]) -> f64 { u[0] * v[0] + u[1] * v[1] + u[2] * v[2] }
fn cr(u: [f64; 3], v: [f64; 3]) -> [f64; 3] { [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]] }
fn rot(rd: &mut Rd) -> Option<[f64; 9]> { if rd.b() { let v = rd.n(9); let mut r = [0.0; 9]; r.copy_from_slice(&v); Some(r) } else { None } }

fn read_prim(rd: &mut Rd, l: usize) -> Prim {
    let t = rd.u();
    let sub = rd.b(); let paint = rd.b(); let k = rd.f(); let kc = rd.f();
    let bc = v3(&rd.n(3)); let br = rd.f();
    let lumps = if rd.b() { let amp = rd.f(); let size = rd.f(); Some((amp, size, 1.0 / size)) } else { None };
    let at = if rd.b() { Some(rd.n(l)) } else { None };
    let kind = match t {
        1 => { let c = v3(&rd.n(3)); Kind::Sphere { c, r: rd.f() } }
        2 => {
            let c = v3(&rd.n(3)); let r = v3(&rd.n(3)); let rot = rot(rd);
            Kind::Ell { c, r, r2: [r[0] * r[0], r[1] * r[1], r[2] * r[2]], rmin: -jmin(jmin(r[0], r[1]), r[2]), rot }
        }
        3 => { let c = v3(&rd.n(3)); let r = v3(&rd.n(3)); let rdd = rd.f(); let rot = rot(rd); Kind::Boxy { c, r, rd: rdd, rot } }
        4 => { let a = v3(&rd.n(3)); let b = v3(&rd.n(3)); let ra = rd.f(); Kind::Cone { a, b, ra, rb: rd.f() } }
        5 => { let per = rd.u(); let sb = rd.arr(); let gb = rd.arr(); let segs = rd.arr(); let ng = gb.len() / 4; Kind::Tube { per, sb, gb, segs, glb: vec![0.0; ng] } }
        6 => {
            let g = rd.u(); let ell = rd.b();
            let (px, pr, pa, ps, pu, sb, gb) = (rd.arr(), rd.arr(), rd.arr(), rd.arr(), rd.arr(), rd.arr(), rd.arr());
            let atf = if rd.b() {
                let chain = if rd.b() { Some(rd.idx()) } else { None };
                let nk = rd.u(); let knots: Vec<[f64; 2]> = (0..nk).map(|_| [rd.f(), rd.f()]).collect();
                let bands = if rd.b() { let nb = rd.u(); Some((0..nb).map(|_| { let v = rd.n(5); [v[0], v[1], v[2], v[3], v[4]] }).collect()) } else { None };
                let len = rd.f(); let e = rd.f(); let base = rd.arr();
                Some(SweepAtf { buf: base.clone(), base, chain, wts: vec![0.0; knots.len() + 1], knots, bands, len, e })
            } else { None };
            let ng = gb.len() / 4;
            Kind::Sweep(Box::new(Sweep { g, ell, px, pr, pa, ps, pu, sb, gb, glb: vec![0.0; ng], last: 0.0, atf }))
        }
        7 => {
            let g = rd.u(); let x = rd.arr(); let t: Vec<usize> = rd.idx(); let fb = rd.arr(); let gb = rd.arr();
            let atf = if rd.b() { let s = rd.idx(); let own = rd.f() as i64; let skin = rd.idx(); let base = rd.arr(); Some(SheetAtf { buf: base, s, own, skin }) } else { None };
            let ng = gb.len() / 4;
            Kind::Sheet(Box::new(Sheet { g, x, t, fb, gb, glb: vec![0.0; ng], last: 0, lw: [1.0, 0.0, 0.0], w: [0.0; 3], atf }))
        }
        8 => {
            let a = v3(&rd.n(3)); let b = v3(&rd.n(3)); let c = v3(&rd.n(3)); let r = rd.f();
            let (ba, cb, ac) = (sub3(b, a), sub3(c, b), sub3(a, c)); let nor = cr(ba, ac);
            Kind::Tri { a, b, c, ba, cb, ac, nor, e0: cr(ba, nor), e1: cr(cb, nor), e2: cr(ac, nor), nn: dt(nor, nor), r }
        }
        9 => {
            let h = rd.f(); let n = rd.u();
            let kids: Vec<Prim> = (0..n).map(|_| read_prim(rd, l)).collect();
            let mut grid: HashMap<i64, Vec<u32>> = HashMap::new();
            for (ci, c) in kids.iter().enumerate() {
                let r = c.br + c.kc;
                let a: Vec<i64> = (0..3).map(|k| ((c.bc[k] - r) / h).floor() as i64).collect();
                let b: Vec<i64> = (0..3).map(|k| ((c.bc[k] + r) / h).floor() as i64).collect();
                for i in a[0]..=b[0] { for j in a[1]..=b[1] { for kk in a[2]..=b[2] { grid.entry(key(i, j, kk)).or_default().push(ci as u32); } } }
            }
            Kind::Dabs { kids, h, grid }
        }
        _ => panic!("sdf: no primitive kind {t}"),
    };
    let steep = steepness(&kind);
    Prim { kind, sub, paint, k, kc, bc, br, at, lumps, steep }
}
const O: i64 = 65536;
#[inline(always)]
fn key(i: i64, j: i64, k: i64) -> i64 { ((i + O) * 131072 + (j + O)) * 131072 + (k + O) }

// (the lumps' cell hash: sculpt.js prepare's h, Math.imul's wrapping and >>>'s unsigned bits)
#[inline(always)]
fn lh(i: f64, j: f64, k: f64, s: f64) -> f64 {
    let ti = |v: f64| (v as i64) as i32;
    let sum = ti(i).wrapping_mul(374761393) as i64 + ti(j).wrapping_mul(668265263) as i64 + ti(k).wrapping_mul(2147483647) as i64 + (s * 1013904223.0) as i64;
    let v = sum as i32;
    let v = (v ^ ((v as u32) >> 13) as i32).wrapping_mul(1274126177);
    ((v ^ ((v as u32) >> 16) as i32) as u32) as f64 / 4294967296.0
}

fn tri_foot(px: f64, py: f64, pz: f64, ax: f64, ay: f64, az: f64, bx: f64, by: f64, bz: f64, cx: f64, cy: f64, cz: f64, out: &mut [f64; 3]) {
    let (abx, aby, abz, acx, acy, acz) = (bx - ax, by - ay, bz - az, cx - ax, cy - ay, cz - az);
    let (apx, apy, apz) = (px - ax, py - ay, pz - az);
    let d1 = abx * apx + aby * apy + abz * apz; let d2 = acx * apx + acy * apy + acz * apz;
    if d1 <= 0.0 && d2 <= 0.0 { *out = [1.0, 0.0, 0.0]; return; }
    let (bpx, bpy, bpz) = (px - bx, py - by, pz - bz);
    let d3 = abx * bpx + aby * bpy + abz * bpz; let d4 = acx * bpx + acy * bpy + acz * bpz;
    if d3 >= 0.0 && d4 <= d3 { *out = [0.0, 1.0, 0.0]; return; }
    let vc = d1 * d4 - d3 * d2;
    if vc <= 0.0 && d1 >= 0.0 && d3 <= 0.0 { let v = d1 / (d1 - d3); *out = [1.0 - v, v, 0.0]; return; }
    let (cpx, cpy, cpz) = (px - cx, py - cy, pz - cz);
    let d5 = abx * cpx + aby * cpy + abz * cpz; let d6 = acx * cpx + acy * cpy + acz * cpz;
    if d6 >= 0.0 && d5 <= d6 { *out = [0.0, 0.0, 1.0]; return; }
    let vb = d5 * d2 - d1 * d6;
    if vb <= 0.0 && d2 >= 0.0 && d6 <= 0.0 { let w = d2 / (d2 - d6); *out = [1.0 - w, 0.0, w]; return; }
    let va = d3 * d6 - d5 * d4;
    if va <= 0.0 && d4 - d3 >= 0.0 && d5 - d6 >= 0.0 { let w = (d4 - d3) / ((d4 - d3) + (d5 - d6)); *out = [0.0, 1.0 - w, w]; return; }
    let den = 1.0 / (va + vb + vc); let v = vb * den; let w = vc * den;
    *out = [1.0 - v - w, v, w];
}

impl Sweep {
    fn span(&self, i: usize, x: f64, y: f64, z: f64) -> f64 {
        let (px, pr, pa, pu) = (&self.px, &self.pr, &self.pa, &self.pu);
        let j = i + 1;
        if !self.ell { return round_cone(x, y, z, &px[3 * i..3 * i + 3], &px[3 * j..3 * j + 3], pr[i], pr[j]); }
        let (ex, ey, ez) = (px[3 * j] - px[3 * i], px[3 * j + 1] - px[3 * i + 1], px[3 * j + 2] - px[3 * i + 2]);
        let l2 = or(ex * ex + ey * ey + ez * ez, 1e-18);
        let (vx0, vy0, vz0) = (x - px[3 * i], y - px[3 * i + 1], z - px[3 * i + 2]);
        let t0 = (vx0 * ex + vy0 * ey + vz0 * ez) / l2; let t = clamp01(t0);
        let r = pr[i] + (pr[j] - pr[i]) * t; let a = pa[i] + (pa[j] - pa[i]) * t;
        let (vx, vy, vz) = (vx0 - ex * t, vy0 - ey * t, vz0 - ez * t);
        let il = 1.0 / l2.sqrt(); let (tx, ty, tz) = (ex * il, ey * il, ez * il);
        let mut ux = pu[3 * i] + (pu[3 * j] - pu[3 * i]) * t; let mut uy = pu[3 * i + 1] + (pu[3 * j + 1] - pu[3 * i + 1]) * t; let mut uz = pu[3 * i + 2] + (pu[3 * j + 2] - pu[3 * i + 2]) * t;
        let ud = ux * tx + uy * ty + uz * tz; ux -= tx * ud; uy -= ty * ud; uz -= tz * ud;
        let ul = or((ux * ux + uy * uy + uz * uz).sqrt(), 1.0); ux /= ul; uy /= ul; uz /= ul;
        let (wx, wy, wz) = (ty * uz - tz * uy, tz * ux - tx * uz, tx * uy - ty * ux);
        let cu = vx * ux + vy * uy + vz * uz; let cw = vx * wx + vy * wy + vz * wz; let ca = vx * tx + vy * ty + vz * tz;
        let rw = jmax(r, 1e-7); let ru = rw * a; let rt = jmin(rw, ru);
        let k0 = hyp3(cw / rw, cu / ru, ca / rt); let k1 = hyp3(cw / (rw * rw), cu / (ru * ru), ca / (rt * rt));
        if k1 < 1e-12 { -rt } else { k0 * (k0 - 1.0) / k1 }
    }
    fn d(&mut self, x: f64, y: f64, z: f64) -> f64 {
        let ng = self.gb.len() / 4; let ns = self.sb.len() / 4; let g8 = self.g;
        let mut lo = INF; let mut j = 0;
        for g in 0..ng {
            let gb = &self.gb;
            let lb = hyp3(x - gb[4 * g], y - gb[4 * g + 1], z - gb[4 * g + 2]) - gb[4 * g + 3];
            self.glb[g] = lb;
            if lb < lo { lo = lb; j = g; }
        }
        let mut mm = INF; let mut bi = 0;
        for t in 0..ng {
            let g = if t == 0 { j } else if t <= j { t - 1 } else { t };
            if t != 0 && off(self.glb[g], self.gb[4 * g + 3], mm) { continue; }
            let i1 = ns.min(g * g8 + g8);
            for i in g * g8..i1 {
                let sb = &self.sb;
                let r = sb[4 * i + 3]; let lb = hyp3(x - sb[4 * i], y - sb[4 * i + 1], z - sb[4 * i + 2]) - r;
                if off(lb, r, mm) { continue; }
                let d = self.span(i, x, y, z);
                if d < mm { mm = d; bi = i; }
            }
        }
        let (px, ps) = (&self.px, &self.ps);
        let i = bi; let k = i + 1;
        let (ex, ey, ez) = (px[3 * k] - px[3 * i], px[3 * k + 1] - px[3 * i + 1], px[3 * k + 2] - px[3 * i + 2]);
        let t = clamp01(((x - px[3 * i]) * ex + (y - px[3 * i + 1]) * ey + (z - px[3 * i + 2]) * ez) / or(ex * ex + ey * ey + ez * ez, 1e-18));
        self.last = ps[i] + (ps[k] - ps[i]) * t;
        mm
    }
    fn atf(&mut self) -> Option<&[f64]> {
        let last = self.last;
        let a = self.atf.as_mut()?;
        if let Some(chain) = &a.chain {
            // sculpt.js sweepWeights
            let mut prev = 1.0;
            for (jj, kw) in a.knots.iter().enumerate() { let f = jmin(prev, sstep01(kw[0] - kw[1], kw[0] + kw[1], last)); a.wts[jj] = prev - f; prev = f; }
            a.wts[a.knots.len()] = prev;
            // (a Float64Array's ways: a write past its end is dropped, a read past it undefined -- NaN in a sum)
            for &ix in chain { if let Some(v) = a.buf.get_mut(ix) { *v = 0.0; } }
            for (b, &ix) in chain.iter().enumerate() { let w = a.wts.get(b).copied().unwrap_or(f64::NAN); if let Some(v) = a.buf.get_mut(ix) { *v += w; } }
        }
        if let Some(bands) = &a.bands {
            // sculpt.js sweepColour over the base colour
            let (l, e) = (a.len, a.e);
            let mut out = [a.base[0], a.base[1], a.base[2]];
            for bd in bands {
                let (aa, bb) = (bd[0], bd[1]);
                let m = (if aa <= 0.0 { 1.0 } else { sstep01(aa * l - e, aa * l + e, last) }) * (if bb >= 1.0 { 1.0 } else { 1.0 - sstep01(bb * l - e, bb * l + e, last) });
                if m > 0.0 { for kk in 0..3 { out[kk] += (bd[2 + kk] - out[kk]) * m; } }
            }
            a.buf[0] = out[0]; a.buf[1] = out[1]; a.buf[2] = out[2];
        }
        Some(&a.buf)
    }
}

impl Sheet {
    fn face_d(&mut self, f: usize, x: f64, y: f64, z: f64) -> f64 {
        let (xx, t) = (&self.x, &self.t);
        let (a, b, c) = (4 * t[3 * f], 4 * t[3 * f + 1], 4 * t[3 * f + 2]);
        tri_foot(x, y, z, xx[a], xx[a + 1], xx[a + 2], xx[b], xx[b + 1], xx[b + 2], xx[c], xx[c + 1], xx[c + 2], &mut self.w);
        let w = self.w;
        let fx = w[0] * xx[a] + w[1] * xx[b] + w[2] * xx[c];
        let fy = w[0] * xx[a + 1] + w[1] * xx[b + 1] + w[2] * xx[c + 1];
        let fz = w[0] * xx[a + 2] + w[1] * xx[b + 2] + w[2] * xx[c + 2];
        hyp3(x - fx, y - fy, z - fz) - (w[0] * xx[a + 3] + w[1] * xx[b + 3] + w[2] * xx[c + 3])
    }
    fn d(&mut self, x: f64, y: f64, z: f64, cut: f64) -> f64 {
        let ng = self.gb.len() / 4; let nf = self.fb.len() / 4; let gg = self.g;
        let mut lo = INF; let mut j = 0;
        for g in 0..ng {
            let gb = &self.gb;
            let (dx, dy, dz) = (x - gb[4 * g], y - gb[4 * g + 1], z - gb[4 * g + 2]);
            let l = (dx * dx + dy * dy + dz * dz).sqrt() - gb[4 * g + 3];
            self.glb[g] = l; if l < lo { lo = l; j = g; }
        }
        if lo > cut { return lo; }
        let mut m = INF;
        for t in 0..ng {
            let g = if t == 0 { j } else if t <= j { t - 1 } else { t };
            if t != 0 && off(self.glb[g], self.gb[4 * g + 3], if m < cut { m } else { cut }) { continue; }
            let f1 = nf.min(g * gg + gg);
            for f in g * gg..f1 {
                let fb = &self.fb;
                let (dx, dy, dz) = (x - fb[4 * f], y - fb[4 * f + 1], z - fb[4 * f + 2]);
                let l = (dx * dx + dy * dy + dz * dz).sqrt() - fb[4 * f + 3];
                if m < INF && off(l, fb[4 * f + 3], if m < cut { m } else { cut }) { continue; }
                let d = self.face_d(f, x, y, z);
                if d < m { m = d; self.last = f; self.lw = self.w; }
            }
        }
        if m < INF { m } else { lo }
    }
    fn atf(&mut self) -> Option<&[f64]> {
        let a = self.atf.as_mut()?;
        // (as a Float64Array takes them: writes past its end dropped)
        if a.own >= 0 { if let Some(v) = a.buf.get_mut(a.own as usize) { *v = 0.0; } }
        for &ix in &a.skin { if let Some(v) = a.buf.get_mut(ix) { *v = 0.0; } }
        for j in 0..3 {
            let Some(&ix) = a.s.get(self.t[3 * self.last + j]).and_then(|&k| a.skin.get(k)) else { continue };
            if let Some(v) = a.buf.get_mut(ix) { *v += self.lw[j]; }
        }
        Some(&a.buf)
    }
}

impl Prim {
    // the shape's own distance (a sheet stops measuring past `cut`), before the lumps
    fn d0(&mut self, x: f64, y: f64, z: f64, cut: f64) -> f64 {
        match &mut self.kind {
            Kind::Sphere { c, r } => hyp3(x - c[0], y - c[1], z - c[2]) - *r,
            Kind::Ell { c, r, r2, rmin, rot } => {
                let (u, v, w);
                if let Some(rr) = rot {
                    let (u0, v0, w0) = (x - c[0], y - c[1], z - c[2]);
                    u = rr[0] * u0 + rr[3] * v0 + rr[6] * w0; v = rr[1] * u0 + rr[4] * v0 + rr[7] * w0; w = rr[2] * u0 + rr[5] * v0 + rr[8] * w0;
                } else { u = x - c[0]; v = y - c[1]; w = z - c[2]; }
                let k0 = hyp3(u / r[0], v / r[1], w / r[2]); let k1 = hyp3(u / r2[0], v / r2[1], w / r2[2]);
                if k1 < 1e-12 { *rmin } else { k0 * (k0 - 1.0) / k1 }
            }
            Kind::Boxy { c, r, rd, rot } => {
                let (mut u, mut v, mut w) = (x - c[0], y - c[1], z - c[2]);
                if let Some(rr) = rot { let (u0, v0, w0) = (u, v, w); u = rr[0] * u0 + rr[3] * v0 + rr[6] * w0; v = rr[1] * u0 + rr[4] * v0 + rr[7] * w0; w = rr[2] * u0 + rr[5] * v0 + rr[8] * w0; }
                let (ex, ey, ez) = (u.abs() - r[0] + *rd, v.abs() - r[1] + *rd, w.abs() - r[2] + *rd);
                hyp3(jmax(ex, 0.0), jmax(ey, 0.0), jmax(ez, 0.0)) + jmin(jmax(jmax(ex, ey), ez), 0.0) - *rd
            }
            Kind::Cone { a, b, ra, rb } => round_cone(x, y, z, a, b, *ra, *rb),
            Kind::Tube { per, sb, gb, segs, glb } => {
                let ng = gb.len() / 4; let ns = sb.len() / 4; let per = *per;
                let mut lo = INF; let mut j = 0;
                for g in 0..ng {
                    let (dx, dy, dz) = (x - gb[4 * g], y - gb[4 * g + 1], z - gb[4 * g + 2]);
                    let lb = (dx * dx + dy * dy + dz * dz).sqrt() - gb[4 * g + 3];
                    glb[g] = lb; if lb < lo { lo = lb; j = g; }
                }
                let mut m = INF;
                for t in 0..ng {
                    let g = if t == 0 { j } else if t <= j { t - 1 } else { t };
                    if t != 0 && off(glb[g], gb[4 * g + 3], m) { continue; }
                    let i1 = ns.min(g * per + per);
                    for i in g * per..i1 {
                        let (dx, dy, dz) = (x - sb[4 * i], y - sb[4 * i + 1], z - sb[4 * i + 2]); let r = sb[4 * i + 3];
                        let lb = (dx * dx + dy * dy + dz * dz).sqrt() - r;
                        if off(lb, r, m) { continue; }
                        let s = &segs[8 * i..8 * i + 8];
                        let d = round_cone(x, y, z, &s[0..3], &s[4..7], s[3], s[7]);
                        if d < m { m = d; }
                    }
                }
                m
            }
            Kind::Sweep(s) => s.d(x, y, z),
            Kind::Sheet(s) => s.d(x, y, z, cut),
            Kind::Tri { a, b, c, ba, cb, ac, nor, e0, e1, e2, nn, r } => {
                let pa = [x - a[0], y - a[1], z - a[2]]; let pb = [x - b[0], y - b[1], z - b[2]]; let pc = [x - c[0], y - c[1], z - c[2]];
                let seg = |pa: [f64; 3], e: [f64; 3]| { let t = jmax(0.0, jmin(1.0, dt(e, pa) / dt(e, e))); let (p, q, s) = (e[0] * t - pa[0], e[1] * t - pa[1], e[2] * t - pa[2]); p * p + q * q + s * s };
                let inside = jsign(dt(*e0, pa)) + jsign(dt(*e1, pb)) + jsign(dt(*e2, pc)) < 2.0;
                let d2 = if inside { jmin(jmin(seg(pa, *ba), seg(pb, *cb)), seg(pc, *ac)) } else { let q = dt(*nor, pa); q * q / *nn };
                d2.sqrt() - *r
            }
            Kind::Dabs { .. } => INF,
        }
    }
    #[inline]
    fn d(&mut self, x: f64, y: f64, z: f64, cut: f64) -> f64 {
        let Some((amp, _size, inv)) = self.lumps else { return self.d0(x, y, z, cut); };
        let b = self.d0(x, y, z, INF);   // (the lumps' wrapper drops the cut: sculpt.js's (x, y, z) => d0(x, y, z))
        if b > amp * 2.0 || b < -amp * 4.0 { return b; }
        let (u, v, w) = (x * inv, y * inv, z * inv);
        let (i0, j0, k0) = (u.floor(), v.floor(), w.floor());
        let mut m = 9.0;
        let mut i = i0 - 1.0;
        while i <= i0 + 1.0 {
            let mut j = j0 - 1.0;
            while j <= j0 + 1.0 {
                let mut k = k0 - 1.0;
                while k <= k0 + 1.0 {
                    let dx = i + lh(i, j, k, 1.0) - u; let dy = j + lh(i, j, k, 2.0) - v; let dz = k + lh(i, j, k, 3.0) - w;
                    let e = dx * dx + dy * dy + dz * dz;
                    if e < m { m = e; }
                    k += 1.0;
                }
                j += 1.0;
            }
            i += 1.0;
        }
        b - amp * (1.0 - jmin(1.0, m.sqrt() * 1.4))
    }
    // the least and the most its distance can be within `half` of a point (see `steep`)
    fn bounds(&mut self, x: f64, y: f64, z: f64, half: f64) -> (f64, f64) {
        let (flat, slope) = self.steep; let room = flat * slope * half; let amp = self.lumps.map_or(0.0, |l| l.0.abs());
        let d = self.d(x, y, z, INF);
        let lo = (if d < 0.0 { flat * d } else { d }) - room;
        let hi = d + amp; let hi = (if hi < 0.0 { hi } else { flat * hi }) + room;
        ((if lo < 0.0 { lo } else { lo / flat }) - amp, if hi < 0.0 { hi / flat } else { hi })
    }
    // its attributes as sculpt.js's `q.atf ? q.atf() : q.at` (a sweep's or a sheet's where its last distance was nearest)
    fn attrs(&mut self) -> Option<&[f64]> {
        let has_atf = match &self.kind { Kind::Sweep(s) => s.atf.is_some(), Kind::Sheet(s) => s.atf.is_some(), _ => false };
        if has_atf {
            return match &mut self.kind { Kind::Sweep(s) => s.atf(), Kind::Sheet(s) => s.atf(), _ => None };
        }
        self.at.as_deref()
    }
    // a paint's colour laid over out (sculpt.js field `at`'s paint branch, and a dab's)
    fn paint_into(&mut self, x: f64, y: f64, z: f64, out: &mut [f64], sharp: usize) {
        if self.at.is_none() || hyp3(x - self.bc[0], y - self.bc[1], z - self.bc[2]) - self.br >= self.kc { return; }
        let b = self.d(x, y, z, INF); let kc = self.kc;
        let hc = if kc > 0.0 { clamp01(0.5 + 0.5 * b / kc) } else if b < 0.0 { 0.0 } else { 1.0 };
        if hc < 1.0 { let a = self.at.as_ref().unwrap(); for k in 0..sharp { out[k] = a[k] + (out[k] - a[k]) * hc; } }
    }
}

// THE NEIGHBOURS (2026-12-29): shapes blend with those beside them only, yet every sample asked every shape whether it was
// near. Space is cut into blocks (BLOCKS to the body's longest side); a block's second sample lists the shapes that could
// change anything within it, and it and all later ones ask those alone: the same bits, since a shape left out is one every
// sample there would have passed over -- its bound further off than its blend, whatever the running distance in the block
// (kept as the least and the most it can be: Prim::bounds). A block asked once -- the coarse grids' samples -- lists nothing.
const BLOCKS: f64 = 16.0;
const MOST: usize = 60000;   // (blocks kept: past it the lists begin anew)
#[derive(Default)]
struct Near { solid: Vec<u32>, all: Vec<u32> }   // (what dist asks; what at asks: the paints too, in their order)
#[derive(Default, Clone, Copy)]
struct Mix(u64);
impl std::hash::Hasher for Mix {
    fn finish(&self) -> u64 { self.0 }
    fn write(&mut self, _: &[u8]) {}
    fn write_u64(&mut self, v: u64) { let h = v.wrapping_mul(0x9E37_79B9_7F4A_7C15); self.0 = h ^ (h >> 32); }
}
type Hash = std::hash::BuildHasherDefault<Mix>;
struct Blocks { inv: f64, half: f64, at: std::collections::HashMap<u64, u32, Hash>, lists: Vec<Near>, last: (u64, u32) }
const ONCE: u32 = u32::MAX;

pub struct Field { prims: Vec<Prim>, l: usize, sharp: usize, pub out: Vec<f64>, blocks: Blocks, every: Near }

// the running distance d with the i-th shape's b laid to it: a union or a carving, blended over k
#[inline(always)]
fn blend(i: usize, sub: bool, k: f64, d: f64, b: f64) -> f64 {
    if i == 0 { return if sub { -b } else { b }; }
    if sub {
        if k > 0.0 { let h = clamp01(0.5 - 0.5 * (d + b) / k); d + (-b - d) * h + k * h * (1.0 - h) } else { jmax(d, -b) }
    } else if k > 0.0 { let h = clamp01(0.5 + 0.5 * (b - d) / k); b + (d - b) * h - k * h * (1.0 - h) } else { jmin(d, b) }
}

impl Field {
    pub fn new(prog: &[f64], l: usize, sharp: usize) -> Field {
        let mut rd = Rd { a: prog, i: 0 };
        let n = rd.u();
        let prims: Vec<Prim> = (0..n).map(|_| read_prim(&mut rd, l)).collect();
        let (mut lo, mut hi) = ([INF; 3], [-INF; 3]);
        for q in prims.iter().filter(|q| !q.sub && !q.paint) { for c in 0..3 { lo[c] = lo[c].min(q.bc[c] - q.br); hi[c] = hi[c].max(q.bc[c] + q.br); } }
        let side = (0..3).map(|c| hi[c] - lo[c]).fold(0.0, f64::max) / BLOCKS;
        let blocks = Blocks { inv: if side > 0.0 && side < INF { 1.0 / side } else { 0.0 }, half: side * 0.8660254037844387, at: Default::default(), lists: Vec::new(), last: (u64::MAX, ONCE) };
        let every = Near { solid: (0..n as u32).filter(|&i| !prims[i as usize].paint).collect(), all: (0..n as u32).collect() };
        Field { prims, l, sharp, out: vec![0.0; l.max(1)], blocks, every }
    }
    /// the list of the block round a point (ONCE: none yet, ask every shape)
    #[inline]
    fn near(&mut self, x: f64, y: f64, z: f64) -> u32 {
        let b = &mut self.blocks; let inv = b.inv;
        let (i, j, k) = ((x * inv).floor(), (y * inv).floor(), (z * inv).floor());
        const R: f64 = 1_000_000.0;
        if inv == 0.0 || !(i.abs() < R && j.abs() < R && k.abs() < R) { return ONCE; }
        let key = (((i + R) as u64) << 42) | (((j + R) as u64) << 21) | ((k + R) as u64);
        if b.last.0 == key { return b.last.1; }
        if b.lists.len() > MOST { b.at.clear(); b.lists.clear(); }
        let id = match b.at.get(&key) {
            None => { b.at.insert(key, ONCE); return ONCE; }
            Some(&ONCE) => {
                let list = self.listed((i + 0.5) / inv, (j + 0.5) / inv, (k + 0.5) / inv);
                let b = &mut self.blocks; b.lists.push(list); let id = b.lists.len() as u32 - 1; b.at.insert(key, id); id
            }
            Some(&id) => id,
        };
        self.blocks.last = (key, id);
        id
    }
    // the shapes that matter within `half` of a point: the same walk as dist's, the running distance between lo and hi
    fn listed(&mut self, x: f64, y: f64, z: f64) -> Near {
        let half = self.blocks.half * 1.000001;
        let mut out = Near::default(); let (mut lo, mut hi) = (INF, INF);
        for (i, q) in self.prims.iter_mut().enumerate() {
            let (dx, dy, dz) = (x - q.bc[0], y - q.bc[1], z - q.bc[2]);
            let lb = (dx * dx + dy * dy + dz * dz).sqrt() - q.br - half;
            if q.paint { if matches!(q.kind, Kind::Dabs { .. }) || !(lb >= q.kc) { out.all.push(i as u32); } continue; }
            if i != 0 && (if q.sub { lb >= q.k - lo } else { lb - hi >= q.k }) { continue; }
            out.solid.push(i as u32); out.all.push(i as u32);
            let (a, b) = q.bounds(x, y, z, half); let round = jmax(q.k, 0.0) / 4.0;   // (a blend moves the nearer of two by no more)
            (lo, hi) = if i == 0 { if q.sub { (-b, -a) } else { (a, b) } }
                else if q.sub { (jmax(lo, -b), if a >= q.k - lo { hi } else { jmax(hi, -a) + round }) }
                else { (if a - hi >= q.k { lo } else { jmin(lo, a) - round }, jmin(hi, b)) };
        }
        out
    }
    #[inline(always)]
    fn far(q: &Prim, x: f64, y: f64, z: f64, d: f64) -> bool {
        let (dx, dy, dz) = (x - q.bc[0], y - q.bc[1], z - q.bc[2]); let br = q.br;
        let e = (dx * dx + dy * dy + dz * dz).sqrt();
        let g = if q.sub { (e - br) - (q.k - d) } else { (e - br - d) - q.k };
        let tol = TOL * (e + br + d.abs() + q.k);
        if g > tol { return true; }
        if !(g > -tol) { return false; }
        let lb = hyp3(dx, dy, dz) - br;
        if q.sub { lb >= q.k - d } else { lb - d >= q.k }
    }
    pub fn dist(&mut self, x: f64, y: f64, z: f64) -> f64 {
        let id = self.near(x, y, z);
        let list = if id == ONCE { &self.every } else { &self.blocks.lists[id as usize] };
        let mut d = INF;
        for &i in &list.solid {
            let i = i as usize; let q = &mut self.prims[i];
            if i != 0 && Self::far(q, x, y, z, d) { continue; }
            let b = q.d(x, y, z, if q.sub { INF } else { d + q.k });
            d = blend(i, q.sub, q.k, d, b);
        }
        d
    }
    /// sculpt.js field `at`: the distance, the attributes blended into self.out (as it was handed in)
    pub fn at(&mut self, x: f64, y: f64, z: f64) -> f64 {
        let (l, sharp) = (self.l, self.sharp);
        let id = self.near(x, y, z);
        let list = if id == ONCE { &self.every } else { &self.blocks.lists[id as usize] };
        let out = &mut self.out;
        let mut d = INF;
        for &i in &list.all {
            let i = i as usize; let q = &mut self.prims[i];
            if q.paint {
                if let Kind::Dabs { kids, h, grid } = &mut q.kind {
                    let (fx, fy, fz) = ((x / *h).floor(), (y / *h).floor(), (z / *h).floor());
                    if !(fx.is_finite() && fy.is_finite() && fz.is_finite()) { continue; }
                    if let Some(list) = grid.get(&key(fx as i64, fy as i64, fz as i64)) {
                        for &ci in list { kids[ci as usize].paint_into(x, y, z, out, sharp); }
                    }
                    continue;
                }
                q.paint_into(x, y, z, out, sharp);
                continue;
            }
            if i != 0 && Self::far(q, x, y, z, d) { continue; }
            let b = q.d(x, y, z, if q.sub { INF } else { d + q.k });
            let (k, kc, sub) = (q.k, q.kc, q.sub);
            let has_at = q.at.is_some();
            let qa = q.attrs();
            if i == 0 { d = if sub { -b } else { b }; if let Some(a) = qa { out[..l].copy_from_slice(&a[..l]); } continue; }
            let h; let mut hc = 0.0;
            if sub {
                if k > 0.0 { let s = clamp01(0.5 - 0.5 * (d + b) / k); d = d + (-b - d) * s + k * s * (1.0 - s); h = 1.0 - s; }
                else { h = if -b > d { 0.0 } else { 1.0 }; d = jmax(d, -b); }
                if !has_at { continue; }
            } else if k > 0.0 {
                h = clamp01(0.5 + 0.5 * (b - d) / k);
                hc = if kc > 0.0 { clamp01(0.5 + 0.5 * (b - d) / kc) } else if b < d { 0.0 } else { 1.0 };
                d = b + (d - b) * h - k * h * (1.0 - h);
            } else { h = if b < d { 0.0 } else { 1.0 }; hc = h; d = jmin(d, b); }
            if sub { hc = h; }
            if let Some(a) = qa {
                if h < 1.0 { for kk in sharp..l { out[kk] = a[kk] + (out[kk] - a[kk]) * h; } }
                if hc < 1.0 { for kk in 0..sharp { out[kk] = a[kk] + (out[kk] - a[kk]) * hc; } }
            }
        }
        d
    }
}

// ---- the exports ------------------------------------------------------------------------------------------------
static mut FIELDS: Vec<Option<Field>> = Vec::new();
#[allow(static_mut_refs)]
fn fields() -> &'static mut Vec<Option<Field>> { unsafe { &mut FIELDS } }

/// a field from its program (n f64s at ptr, as sdfwasm.js encodes it): its id (1 up)
#[no_mangle]
pub extern "C" fn sdf_new(ptr: *const f64, n: usize, l: usize, sharp: usize) -> u32 {
    let prog = unsafe { std::slice::from_raw_parts(ptr, n) };
    let f = Field::new(prog, l, sharp);
    let fs = fields();
    if let Some(i) = fs.iter().position(|s| s.is_none()) { fs[i] = Some(f); return i as u32 + 1; }
    fs.push(Some(f)); fs.len() as u32
}
#[no_mangle]
pub extern "C" fn sdf_free(id: u32) { if let Some(s) = fields().get_mut(id as usize - 1) { *s = None; } }
#[no_mangle]
pub extern "C" fn sdf_dist(id: u32, x: f64, y: f64, z: f64) -> f64 { fields()[id as usize - 1].as_mut().unwrap().dist(x, y, z) }
/// at: the attributes read from and written to sdf_out(id)
#[no_mangle]
pub extern "C" fn sdf_at(id: u32, x: f64, y: f64, z: f64) -> f64 { fields()[id as usize - 1].as_mut().unwrap().at(x, y, z) }
#[no_mangle]
pub extern "C" fn sdf_out(id: u32) -> *mut f64 { fields()[id as usize - 1].as_mut().unwrap().out.as_mut_ptr() }
/// many points at once: n xyz triples at pts -> their distances into ds
#[no_mangle]
pub extern "C" fn sdf_dist_many(id: u32, pts: *const f64, n: usize, ds: *mut f64) {
    let f = fields()[id as usize - 1].as_mut().unwrap();
    let (p, o) = unsafe { (std::slice::from_raw_parts(pts, 3 * n), std::slice::from_raw_parts_mut(ds, n)) };
    for i in 0..n { o[i] = f.dist(p[3 * i], p[3 * i + 1], p[3 * i + 2]); }
}
/// n points' attributes, each from zeros (bodymesh.js's `tmp.fill(0); F.at(...)`), L a point into attrs
#[no_mangle]
pub extern "C" fn sdf_at_many(id: u32, pts: *const f64, n: usize, attrs: *mut f64) {
    let f = fields()[id as usize - 1].as_mut().unwrap();
    let l = f.l;
    let (p, o) = unsafe { (std::slice::from_raw_parts(pts, 3 * n), std::slice::from_raw_parts_mut(attrs, n * l)) };
    for i in 0..n { f.out[..l].fill(0.0); f.at(p[3 * i], p[3 * i + 1], p[3 * i + 2]); o[i * l..i * l + l].copy_from_slice(&f.out[..l]); }
}
/// one primitive's own distance (sculpt.js's q.d: patternsMesh asks which patterned part is nearest)
#[no_mangle]
pub extern "C" fn sdf_prim_d(id: u32, i: u32, x: f64, y: f64, z: f64, cut: f64) -> f64 { fields()[id as usize - 1].as_mut().unwrap().prims[i as usize].d(x, y, z, cut) }
