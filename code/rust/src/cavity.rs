//! A FACE'S SMOOTHED NORMALS AND HOLLOWS (facecavity.js smoothArrays, cavityArrays), in Rust: the same grid of cells,
//! the same lists in the same order, the same sums -- the same float32s out.
use std::collections::HashMap;

#[inline(always)]
fn jround(x: f64) -> f64 { let r = x.floor(); if x - r >= 0.5 { r + 1.0 } else { r } }   // (Math.round: ties up)
#[inline(always)]
fn truthy(v: f32) -> bool { v != 0.0 && !v.is_nan() }
#[inline(always)]
fn ukey(p: &[f32], i: usize) -> i64 {
    let r = |v: f32| jround(v as f64 * 2e4) + 8192.0;
    (r(p[i * 3]) + r(p[i * 3 + 1]) * 16384.0 + r(p[i * 3 + 2]) * 268435456.0) as i64
}
#[inline(always)]
fn ck(a: i64, b: i64, c: i64) -> i64 { (a + 512) + (b + 512) * 1024 + (c + 512) * 1048576 }
#[inline(always)]
fn hypot(a: f64, b: f64, c: f64) -> f64 { crate::sdf::hyp3(a, b, c) }   // (V8's Math.hypot, bit for bit)
#[inline(always)]
fn jmax(a: f64, b: f64) -> f64 { if a.is_nan() || b.is_nan() { f64::NAN } else if a > b { a } else if b > a { b } else if a.is_sign_negative() { b } else { a } }
#[inline(always)]
fn jmin(a: f64, b: f64) -> f64 { if a.is_nan() || b.is_nan() { f64::NAN } else if a < b { a } else if b < a { b } else if a.is_sign_negative() { a } else { b } }

pub fn smooth(p: &[f32], nr: &[f32], hm: Option<&[f32]>, wm: Option<&[f32]>, rr: f64, cos: f64, out: &mut [f32]) {
    let n = p.len() / 3;
    let wet = |i: usize| wm.map_or(false, |w| truthy(w[i]));
    let mut uniq: HashMap<i64, Vec<u32>> = HashMap::new();
    let mut of = vec![-1i32; n];
    let (mut uu, mut ww): (Vec<usize>, Vec<f64>) = (Vec::new(), Vec::new());
    for i in 0..n {
        if hm.map_or(false, |h| truthy(h[i])) { continue; }
        let l = uniq.entry(ukey(p, i)).or_default();
        let mut u = -1i32;
        for &q in l.iter() {
            let j = uu[q as usize];
            if nr[j * 3] == nr[i * 3] && nr[j * 3 + 1] == nr[i * 3 + 1] && nr[j * 3 + 2] == nr[i * 3 + 2] && wet(j) == wet(i) { u = q as i32; break; }
        }
        if u < 0 { u = uu.len() as i32; uu.push(i); ww.push(0.0); l.push(u as u32); }
        ww[u as usize] += 1.0; of[i] = u;
    }
    let mut cell: HashMap<i64, Vec<u32>> = HashMap::new();
    let fl = |v: f32| (v as f64 / rr).floor() as i64;
    for (u, &i) in uu.iter().enumerate() { cell.entry(ck(fl(p[i * 3]), fl(p[i * 3 + 1]), fl(p[i * 3 + 2]))).or_default().push(u as u32); }
    out.copy_from_slice(nr);
    let mut su = vec![0f32; uu.len() * 3];
    let mut ok = vec![false; uu.len()];
    for (u, &i) in uu.iter().enumerate() {
        let (x, y, z) = (p[i * 3] as f64, p[i * 3 + 1] as f64, p[i * 3 + 2] as f64);
        let (nx, ny, nz) = (nr[i * 3] as f64, nr[i * 3 + 1] as f64, nr[i * 3 + 2] as f64);
        let we = wet(i);
        let (cx, cy, cz) = (fl(p[i * 3]), fl(p[i * 3 + 1]), fl(p[i * 3 + 2]));
        let (mut sx, mut sy, mut sz) = (0.0f64, 0.0f64, 0.0f64);
        for a in -1..=1 { for b in -1..=1 { for c in -1..=1 {
            if let Some(l) = cell.get(&ck(cx + a, cy + b, cz + c)) {
                for &q in l {
                    let j = uu[q as usize];
                    if wet(j) != we { continue; }
                    let (mx, my, mz) = (nr[j * 3] as f64, nr[j * 3 + 1] as f64, nr[j * 3 + 2] as f64);
                    if mx * nx + my * ny + mz * nz < cos { continue; }
                    let d = hypot(p[j * 3] as f64 - x, p[j * 3 + 1] as f64 - y, p[j * 3 + 2] as f64 - z);
                    if d < rr { let w = (1.0 - d / rr) * ww[q as usize]; sx += mx * w; sy += my * w; sz += mz * w; }
                }
            }
        } } }
        let l = hypot(sx, sy, sz);
        if l > 1e-9 { su[u * 3] = (sx / l) as f32; su[u * 3 + 1] = (sy / l) as f32; su[u * 3 + 2] = (sz / l) as f32; ok[u] = true; }
    }
    for i in 0..n { let u = of[i]; if u >= 0 && ok[u as usize] { let u = u as usize; out[i * 3] = su[u * 3]; out[i * 3 + 1] = su[u * 3 + 1]; out[i * 3 + 2] = su[u * 3 + 2]; } }
}

pub fn cavity(p: &[f32], nr: &[f32], hm: Option<&[f32]>, r0: f64, r1: f64, k0: f64, k1: f64, max: f64, out: &mut [f32]) {
    let n = p.len() / 3;
    let mut uniq: HashMap<i64, u32> = HashMap::new();
    let mut of = vec![0i32; n];
    let mut uu: Vec<usize> = Vec::new();
    for i in 0..n {
        if hm.map_or(false, |h| truthy(h[i])) { of[i] = -1; continue; }
        let k = ukey(p, i);
        let u = *uniq.entry(k).or_insert_with(|| { uu.push(i); (uu.len() - 1) as u32 });
        of[i] = u as i32;
    }
    let rr = jmax(r0, r1);
    let fl = |v: f32| (v as f64 / rr).floor() as i64;
    let mut cell: HashMap<i64, Vec<u32>> = HashMap::new();
    for &i in &uu { cell.entry(ck(fl(p[i * 3]), fl(p[i * 3 + 1]), fl(p[i * 3 + 2]))).or_default().push(i as u32); }
    let mut du = vec![0f32; uu.len()];
    for (u, &i) in uu.iter().enumerate() {
        let (x, y, z) = (p[i * 3] as f64, p[i * 3 + 1] as f64, p[i * 3 + 2] as f64);
        let (cx, cy, cz) = (fl(p[i * 3]), fl(p[i * 3 + 1]), fl(p[i * 3 + 2]));
        let (mut ax, mut ay, mut az, mut aw, mut bx, mut by, mut bz, mut bw) = (0.0f64, 0.0f64, 0.0f64, 0.0f64, 0.0f64, 0.0f64, 0.0f64, 0.0f64);
        for a in -1..=1 { for b in -1..=1 { for c in -1..=1 {
            if let Some(l) = cell.get(&ck(cx + a, cy + b, cz + c)) {
                for &j in l {
                    let j = j as usize;
                    let (dx, dy, dz) = (p[j * 3] as f64 - x, p[j * 3 + 1] as f64 - y, p[j * 3 + 2] as f64 - z);
                    let d = (dx * dx + dy * dy + dz * dz).sqrt();
                    if d < r0 { let w = 1.0 - d / r0; ax += dx * w; ay += dy * w; az += dz * w; aw += w; }
                    if d < r1 { let w = 1.0 - d / r1; bx += dx * w; by += dy * w; bz += dz * w; bw += w; }
                }
            }
        } } }
        let (nx, ny, nz) = (nr[i * 3] as f64, nr[i * 3 + 1] as f64, nr[i * 3 + 2] as f64);
        let v = (if aw > 0.0 { k0 * jmax(0.0, (ax * nx + ay * ny + az * nz) / aw / r0) } else { 0.0 }) + (if bw > 0.0 { k1 * jmax(0.0, (bx * nx + by * ny + bz * nz) / bw / r1) } else { 0.0 });
        du[u] = jmin(max, v) as f32;
    }
    for i in 0..n { out[i] = if of[i] < 0 { 0.0 } else { du[of[i] as usize] }; }
}

unsafe fn sl<'a>(p: *const f32, n: usize) -> Option<&'a [f32]> { if p.is_null() { None } else { Some(std::slice::from_raw_parts(p, n)) } }
/// smoothArrays: n vertices, P N (3n each) hm wm (n, or null) -> out (3n)
#[no_mangle]
pub unsafe extern "C" fn face_smooth(n: usize, p: *const f32, nr: *const f32, hm: *const f32, wm: *const f32, r: f64, cos: f64, out: *mut f32) {
    smooth(sl(p, 3 * n).unwrap(), sl(nr, 3 * n).unwrap(), sl(hm, n), sl(wm, n), r, cos, std::slice::from_raw_parts_mut(out, 3 * n));
}
/// cavityArrays: n vertices, P N (3n) hm (n, or null) -> out (n)
#[no_mangle]
pub unsafe extern "C" fn face_cavity(n: usize, p: *const f32, nr: *const f32, hm: *const f32, r0: f64, r1: f64, k0: f64, k1: f64, max: f64, out: *mut f32) {
    cavity(sl(p, 3 * n).unwrap(), sl(nr, 3 * n).unwrap(), sl(hm, n), r0, r1, k0, k1, max, std::slice::from_raw_parts_mut(out, n));
}
