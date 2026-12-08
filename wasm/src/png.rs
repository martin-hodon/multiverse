//! THE PREGEN TILES' PNG DECODER (pregen_tiles.js pngRGBA), in Rust: zlib's inflate (RFC 1950/1951) and PNG's
//! scanline filters, for 8-bit RGBA, not interlaced, as build/pregen.py writes them. The bytes are the JS's.

struct Bits<'a> { d: &'a [u8], p: usize, b: u64, n: u32 }
impl<'a> Bits<'a> {
    #[inline(always)]
    fn need(&mut self, k: u32) -> bool {
        while self.n < k { if self.p >= self.d.len() { return false; } self.b |= (self.d[self.p] as u64) << self.n; self.p += 1; self.n += 8; }
        true
    }
    #[inline(always)]
    fn get(&mut self, k: u32) -> Option<u32> { if k == 0 { return Some(0); } if !self.need(k) { return None; } let v = (self.b & ((1u64 << k) - 1)) as u32; self.b >>= k; self.n -= k; Some(v) }
}

// a canonical Huffman code as a fast table: (symbol << 4 | length) by the next FAST bits, longer codes by counts
const FAST: u32 = 10;
struct Huff { fast: Vec<u16>, counts: [u16; 16], syms: Vec<u16> }
impl Huff {
    fn new(lens: &[u8]) -> Option<Huff> {
        let mut counts = [0u16; 16];
        for &l in lens { counts[l as usize] += 1; }
        counts[0] = 0;
        let mut offs = [0u16; 16];
        for i in 1..16 { offs[i] = offs[i - 1] + counts[i - 1]; }
        let mut syms = vec![0u16; lens.len()];
        for (s, &l) in lens.iter().enumerate() { if l != 0 { syms[offs[l as usize] as usize] = s as u16; offs[l as usize] += 1; } }
        let mut fast = vec![0u16; 1 << FAST];
        let mut code: u32 = 0;
        let mut k = 0usize;
        for len in 1..=15u32 {
            for _ in 0..counts[len as usize] {
                let s = syms[k]; k += 1;
                if len <= FAST {
                    let rev = code.reverse_bits() >> (32 - len);   // (deflate's codes are read bit by bit from the low end)
                    let mut r = rev;
                    while r < (1 << FAST) { fast[r as usize] = (s << 4) | len as u16; r += 1 << len; }
                }
                code += 1;
            }
            code <<= 1;
        }
        Some(Huff { fast, counts, syms })
    }
    #[inline(always)]
    fn decode(&self, br: &mut Bits) -> Option<u16> {
        br.need(FAST);   // (may fall short at the end of the stream: the slow path below takes it bit by bit)
        if br.n >= FAST {
            let e = self.fast[(br.b & ((1 << FAST) - 1)) as usize];
            if e != 0 { let l = (e & 15) as u32; br.b >>= l; br.n -= l; return Some(e >> 4); }
        }
        let (mut code, mut first, mut index) = (0i32, 0i32, 0i32);
        for len in 1..16 {
            code |= br.get(1)? as i32;
            let count = self.counts[len] as i32;
            if code - count < first { return Some(self.syms[(index + (code - first)) as usize]); }
            index += count; first += count; first <<= 1; code <<= 1;
        }
        None
    }
}
const LBASE: [u16; 29] = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258];
const LEXT: [u8; 29] = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0];
const DBASE: [u16; 30] = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577];
const DEXT: [u8; 30] = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13];

/// a zlib stream inflated into out (its size known): the bytes written, or None (a stream it cannot read)
pub fn unzlib(z: &[u8], out: &mut [u8]) -> Option<usize> {
    if z.len() < 2 { return None; }
    let mut br = Bits { d: &z[2..], p: 0, b: 0, n: 0 };
    let mut o = 0usize;
    loop {
        let last = br.get(1)?; let ty = br.get(2)?;
        match ty {
            0 => {
                let drop = br.n % 8; br.get(drop)?;
                let len = br.get(16)? as usize; let _nlen = br.get(16)?;
                for _ in 0..len { if o >= out.len() { return None; } out[o] = br.get(8)? as u8; o += 1; }
            }
            1 | 2 => {
                let (lit, dist);
                if ty == 1 {
                    let mut l = [0u8; 288];
                    for (i, v) in l.iter_mut().enumerate() { *v = if i < 144 { 8 } else if i < 256 { 9 } else if i < 280 { 7 } else { 8 }; }
                    lit = Huff::new(&l)?; dist = Huff::new(&[5u8; 30])?;
                } else {
                    let hlit = br.get(5)? as usize + 257; let hdist = br.get(5)? as usize + 1; let hclen = br.get(4)? as usize + 4;
                    const ORD: [usize; 19] = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];
                    let mut cl = [0u8; 19];
                    for i in 0..hclen { cl[ORD[i]] = br.get(3)? as u8; }
                    let ch = Huff::new(&cl)?;
                    let mut lens = vec![0u8; hlit + hdist];
                    let mut i = 0;
                    while i < hlit + hdist {
                        let s = ch.decode(&mut br)?;
                        match s {
                            0..=15 => { lens[i] = s as u8; i += 1; }
                            16 => { if i == 0 { return None; } let p = lens[i - 1]; for _ in 0..3 + br.get(2)? { if i >= lens.len() { return None; } lens[i] = p; i += 1; } }
                            17 => { for _ in 0..3 + br.get(3)? { if i >= lens.len() { return None; } lens[i] = 0; i += 1; } }
                            _ => { for _ in 0..11 + br.get(7)? { if i >= lens.len() { return None; } lens[i] = 0; i += 1; } }
                        }
                    }
                    lit = Huff::new(&lens[..hlit])?; dist = Huff::new(&lens[hlit..])?;
                }
                loop {
                    let s = lit.decode(&mut br)? as usize;
                    if s < 256 { if o >= out.len() { return None; } out[o] = s as u8; o += 1; }
                    else if s == 256 { break; }
                    else {
                        let s = s - 257; if s >= 29 { return None; }
                        let len = LBASE[s] as usize + br.get(LEXT[s] as u32)? as usize;
                        let ds = dist.decode(&mut br)? as usize; if ds >= 30 { return None; }
                        let d = DBASE[ds] as usize + br.get(DEXT[ds] as u32)? as usize;
                        if d > o || o + len > out.len() { return None; }
                        for k in 0..len { out[o + k] = out[o + k - d]; }
                        o += len;
                    }
                }
            }
            _ => return None,
        }
        if last == 1 { return Some(o); }
    }
}

/// the scanlines raw (each a filter byte and row bytes) unfiltered into out (w*h*4 bytes); flip: bottom row first
pub fn unfilter(raw: &[u8], w: usize, h: usize, flip: bool, out: &mut [u8]) -> bool {
    let row = w * 4;
    if raw.len() < (row + 1) * h || out.len() < row * h { return false; }
    let at = |y: usize| (if flip { h - 1 - y } else { y }) * row;
    let mut s = 0;
    for y in 0..h {
        let f = raw[s]; s += 1;
        let cur = at(y); let prev = if y > 0 { at(y - 1) } else { 0 };
        for x in 0..row {
            let a = if x >= 4 { out[cur + x - 4] as i32 } else { 0 };
            let b = if y > 0 { out[prev + x] as i32 } else { 0 };
            let c = if x >= 4 && y > 0 { out[prev + x - 4] as i32 } else { 0 };
            let mut v = raw[s] as i32;
            match f {
                1 => v += a,
                2 => v += b,
                3 => v += (a + b) >> 1,
                4 => { let p = a + b - c; let (pa, pb, pc) = ((p - a).abs(), (p - b).abs(), (p - c).abs()); v += if pa <= pb && pa <= pc { a } else if pb <= pc { b } else { c }; }
                _ => {}
            }
            out[cur + x] = (v & 255) as u8;
            s += 1;
        }
    }
    true
}

static mut RAW: Vec<u8> = Vec::new();
/// a PNG's concatenated IDAT bytes (zn at z) inflated and unfiltered into out (w*h*4 at out): 1, or 0 (not readable)
#[no_mangle]
#[allow(static_mut_refs)]
pub extern "C" fn png_decode(z: *const u8, zn: usize, w: usize, h: usize, flip: u32, out: *mut u8) -> u32 {
    let need = (w * 4 + 1) * h;
    let raw = unsafe { &mut RAW };
    if raw.len() < need { raw.resize(need, 0); }
    let (zs, os) = unsafe { (std::slice::from_raw_parts(z, zn), std::slice::from_raw_parts_mut(out, w * h * 4)) };
    match unzlib(zs, &mut raw[..need]) {
        Some(n) if n == need => unfilter(&raw[..need], w, h, flip != 0, os) as u32,
        _ => 0,
    }
}
