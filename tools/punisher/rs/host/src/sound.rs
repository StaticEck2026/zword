//! DirectSound, the wave file functions and the ADPCM decoder.
use crate::{iface::*, *};
use std::sync::Mutex;
#[derive(Clone)] pub struct Buffer { pub data: u32, pub len: u32, own: bool, pub rate: u32, pub chans: u32, pub bits: u32, pub volume: i32, pub pan: i32, pub play: bool, pub again: bool, pub pos: f64, pub flags: u32, three: Option<Three>, gain: [f32; 2], usage: bool }
#[derive(Clone, Copy)] pub struct Three { pos: [f32; 3], vel: [f32; 3], near: f32, far: f32, mode: u32 }
pub struct Ear { pos: [f32; 3], front: [f32; 3], up: [f32; 3], roll: f32 }
pub struct Mix { pub m: usize, pub list: HashMap<u32, Buffer>, ear: Ear, pub loud: f32 }
pub static MIX: Mutex<Option<Mix>> = Mutex::new(None);
pub struct Sound { next: u32, pub rate: u32 }
impl Sound { pub fn new() -> Sound { *MIX.lock().unwrap() = Some(Mix { m: 0, list: HashMap::new(), ear: Ear { pos: [0.; 3], front: [0., 0., 1.], up: [0., 1., 0.], roll: 1. }, loud: 1. }); Sound { next: 1, rate: 44100 } } }
fn mix<R>(f: impl FnOnce(&mut Mix) -> R) -> R { f(MIX.lock().unwrap().as_mut().unwrap()) }
fn loud(v: i32) -> f32 { if v <= -10000 { 0. } else { 10f32.powf(v as f32 / 2000.) } }
fn dot(a: [f32; 3], b: [f32; 3]) -> f32 { a[0] * b[0] + a[1] * b[1] + a[2] * b[2] }
impl Mix {
    /// adds n stereo pairs to the output
    pub fn render(&mut self, out: &mut [f32], rate: u32) {
        out.fill(0.); let n = out.len() / 2; let m = self.m as *mut u8; let e = &self.ear; let right = [e.up[1] * e.front[2] - e.up[2] * e.front[1], e.up[2] * e.front[0] - e.up[0] * e.front[2], e.up[0] * e.front[1] - e.up[1] * e.front[0]];
        for b in self.list.values_mut() {
            if !b.play || b.len == 0 { continue }
            let mut g = loud(b.volume) * self.loud; let mut l = if b.pan > 0 { loud(-b.pan) } else { 1. }; let mut r = if b.pan < 0 { loud(b.pan) } else { 1. };
            if let Some(t) = b.three.filter(|t| t.mode != 2) { let d = if t.mode == 1 { t.pos } else { [t.pos[0] - e.pos[0], t.pos[1] - e.pos[1], t.pos[2] - e.pos[2]] }; let k = dot(d, d).sqrt(); let q = k.clamp(t.near, t.far.max(t.near)); g *= t.near / (t.near + e.roll * (q - t.near)).max(1e-6); let s = if k > 1e-4 { dot(d, right) / k } else { 0. } * 0.8; l *= ((1. - s) / 2.).sqrt() * 1.3; r *= ((1. + s) / 2.).sqrt() * 1.3 }
            let to = [g * l, g * r]; let from = if b.usage { b.gain } else { to }; b.usage = true; b.gain = to;
            let step = b.rate as f64 / rate as f64; let frame = b.chans * b.bits / 8; let len = (b.len / frame) as usize; if len == 0 { continue } let base = unsafe { m.add(b.data as usize) };
            let at = |i: usize, c: usize| -> f32 { unsafe { if b.bits == 16 { (base.add((i * b.chans as usize + c) * 2) as *const i16).read_unaligned() as f32 / 32768. } else { (*base.add(i * b.chans as usize + c) as f32 - 128.) / 128. } } };
            let (cl, cr) = (0, (b.chans - 1) as usize); let mut p = b.pos;
            for k in 0..n { let i = p as usize; if i >= len { if b.again { p -= len as f64; } else { b.play = false; p = 0.; break } } let i = p as usize; let f = (p - i as f64) as f32; let j = if i + 1 < len { i + 1 } else if b.again { 0 } else { i }; let t = k as f32 / n as f32; out[2 * k] += (at(i, cl) * (1. - f) + at(j, cl) * f) * (from[0] + (to[0] - from[0]) * t); out[2 * k + 1] += (at(i, cr) * (1. - f) + at(j, cr) * f) * (from[1] + (to[1] - from[1]) * t); p += step }
            if p >= len as f64 { if b.again { p %= len as f64 } else { b.play = false; p = 0. } } b.pos = p;
        }
        for v in out.iter_mut() { let a = v.abs(); if a > 0.8 { *v = v.signum() * (0.8 + 0.2 * ((a - 0.8) / 0.2).tanh()) } }
    }
}
pub fn gone(k: u32, id: u32) { if k == I_DSBUFFER { mix(|x| if let Some(b) = x.list.remove(&id) { if b.own { w().heap.put(b.data); } }) } }
fn three(x: &mut X, id: u32, f: impl FnOnce(&mut Three)) -> u32 { let _ = x; mix(|m| if let Some(b) = m.list.get_mut(&id) { f(b.three.get_or_insert(NEW3)) }); 0 }
const NEW3: Three = Three { pos: [0.; 3], vel: [0.; 3], near: 1., far: 1e9, mode: 0 };
pub fn method(x: &mut X, k: u32, n: &str, this: u32, id: u32) -> u32 {
    let f3 = |x: &X, k: u32| [x.f(k), x.f(k + 1), x.f(k + 2)]; let put3 = |x: &X, a: u32, v: [f32; 3]| for k in 0..3 { x.p(a + 4 * k, v[k as usize].to_bits()) };
    match (k, n) {
        (I_DSOUND8, "Initialize") => { mix(|q| q.m = x.m as usize); 0 }
        (I_DSOUND8, "GetCaps") => { let a = x.a(0); let s = x.r(a); x.bytes(a + 4, s - 4).fill(0); for (o, v) in [(4, 0xf5f), (8, 100), (12, 200_000), (16, 1), (20, 64), (24, 64), (28, 64), (32, 64), (36, 64), (40, 64), (44, 64), (48, 64), (52, 64)] { x.p(a + o, v) } 0 }
        (I_DSOUND8, "GetSpeakerConfig") => { x.p(x.a(0), 4); 0 }
        (I_DSOUND8, "CreateSoundBuffer") => {
            mix(|q| q.m = x.m as usize); let d = x.a(0); let (flags, len, wf) = (x.r(d + 4), x.r(d + 8), x.r(d + 16)); let id = w().sound.next; w().sound.next += 1;
            let mut b = Buffer { data: 0, len, own: true, rate: 44100, chans: 2, bits: 16, volume: 0, pan: 0, play: false, again: false, pos: 0., flags, three: if flags & 0x10 != 0 { Some(NEW3) } else { None }, gain: [0.; 2], usage: false };
            if wf != 0 { let t = unsafe { l16(x.m, wf) }; unsafe { b.chans = l16(x.m, wf + 2) as u32; b.rate = l32(x.m, wf + 4); b.bits = l16(x.m, wf + 14) as u32; } if t != 1 || b.bits == 0 { once(format!("sound of kind {t}")); return 0x8878_0064 } }
            if flags & 1 == 0 { b.data = w().heap.get(len.max(16), true); } say!("sound {id}: {} bytes, {} Hz, {} ch, {} bit, flags {flags:x}", len, b.rate, b.chans, b.bits);
            mix(|q| q.list.insert(id, b)); let o = com::new(x.m, I_DSBUFFER, id); x.p(x.a(1), o); 0
        }
        (I_DSOUND8, "DuplicateSoundBuffer") => { let from = x.r(x.a(0) + 4); let id = w().sound.next; w().sound.next += 1; mix(|q| { let mut b = q.list[&from].clone(); b.own = false; b.play = false; b.pos = 0.; b.usage = false; q.list.insert(id, b); }); let o = com::new(x.m, I_DSBUFFER, id); x.p(x.a(1), o); 0 }
        (I_DSOUND8, _) => 0,
        (_, "QueryInterface") => { let g = x.r(x.a(0)); let k = match g { 0x279afa84 => I_DSLISTENER, 0x279afa86 => I_DS3DBUFFER, 0x31efac30 => I_KSPROPERTY, 0xb0210783 => I_DSNOTIFY, 0x279afa85 | 0x6825a449 => { com::add(this); x.p(x.a(1), this); return 0 } _ => { once(format!("sound interface {g:x}")); x.p(x.a(1), 0); return 0x8000_4002 } }; if k == I_KSPROPERTY { x.p(x.a(1), 0); return 0x8000_4002 } let o = com::new(x.m, k, id); x.p(x.a(1), o); 0 }
        (I_DSBUFFER, _) => mix(|q| { let Some(b) = q.list.get_mut(&id) else { return 0x8878_000a }; let frame = b.chans * b.bits / 8; match n {
            "GetCaps" => { let a = x.a(0); x.p(a + 4, b.flags); x.p(a + 8, b.len); x.p(a + 12, 0); x.p(a + 16, 0) }
            "GetCurrentPosition" => { let p = (b.pos as u32 * frame).min(b.len.saturating_sub(frame)); if x.a(0) != 0 { x.p(x.a(0), p) } if x.a(1) != 0 { x.p(x.a(1), if b.play && b.len > 0 { (p + b.rate / 66 * frame) % b.len } else { p }) } }
            "SetCurrentPosition" => { b.pos = (x.a(0) / frame.max(1)) as f64 }
            "GetVolume" => x.p(x.a(0), b.volume as u32), "SetVolume" => b.volume = x.a(0) as i32, "GetPan" => x.p(x.a(0), b.pan as u32), "SetPan" => b.pan = x.a(0) as i32, "GetFrequency" => x.p(x.a(0), b.rate), "SetFrequency" => if x.a(0) != 0 { b.rate = x.a(0) },
            "GetStatus" => x.p(x.a(0), if b.play { 1 | if b.again { 4 } else { 0 } } else { 0 }),
            "Play" => { b.play = b.flags & 1 == 0; b.again = x.a(2) & 1 != 0; } "Stop" => b.play = false,
            "Lock" => { let (mut o, mut n) = (x.a(0), x.a(1)); if x.a(6) & 1 != 0 { o = b.pos as u32 * frame } if x.a(6) & 2 != 0 { n = b.len } if o >= b.len || n > b.len { return 0x8007_0057 } let first = n.min(b.len - o); x.p(x.a(2), b.data + o); x.p(x.a(3), first); if x.a(4) != 0 { x.p(x.a(4), if n > first { b.data } else { 0 }); x.p(x.a(5), n - first) } }
            "GetFormat" => { let f = x.a(0); if f != 0 { x.p(f, 1 | b.chans << 16); x.p(f + 4, b.rate); x.p(f + 8, b.rate * frame); x.p(f + 12, frame | b.bits << 16); unsafe { s16(x.m, f + 16, 0) } } if x.a(2) != 0 { x.p(x.a(2), 18) } }
            _ => {} } 0 }),
        (I_DS3DBUFFER, "SetPosition") => { let v = f3(x, 0); three(x, id, |t| t.pos = v) }
        (I_DS3DBUFFER, "SetVelocity") => { let v = f3(x, 0); three(x, id, |t| t.vel = v) }
        (I_DS3DBUFFER, "SetMinDistance") => { let v = x.f(0); three(x, id, |t| t.near = v) }
        (I_DS3DBUFFER, "SetMaxDistance") => { let v = x.f(0); three(x, id, |t| t.far = v) }
        (I_DS3DBUFFER, "SetMode") => { let v = x.a(0); three(x, id, |t| t.mode = v) }
        (I_DS3DBUFFER, "GetAllParameters") => { let a = x.a(0); let mut t = NEW3; three(x, id, |q| t = *q); put3(x, a + 4, t.pos); put3(x, a + 16, t.vel); x.p(a + 28, 360); x.p(a + 32, 360); put3(x, a + 36, [0., 0., 1.]); x.p(a + 48, 0); x.p(a + 52, t.near.to_bits()); x.p(a + 56, t.far.to_bits()); x.p(a + 60, t.mode); 0 }
        (I_DS3DBUFFER, "SetAllParameters") => { let a = x.a(0); let g = |o: u32| f32::from_bits(x.r(a + o)); let t = Three { pos: [g(4), g(8), g(12)], vel: [g(16), g(20), g(24)], near: g(52), far: g(56), mode: x.r(a + 60) }; three(x, id, |q| *q = t) }
        (I_DSLISTENER, "SetPosition") => { let v = f3(x, 0); mix(|q| q.ear.pos = v); 0 }
        (I_DSLISTENER, "SetOrientation") => { let (f, u) = (f3(x, 0), f3(x, 3)); mix(|q| { q.ear.front = f; q.ear.up = u }); 0 }
        (I_DSLISTENER, "SetRolloffFactor") => { let v = x.f(0); mix(|q| q.ear.roll = v); 0 }
        (I_DSLISTENER, "SetAllParameters") => { let a = x.a(0); let g = |o: u32| f32::from_bits(x.r(a + o)); mix(|q| { q.ear.pos = [g(4), g(8), g(12)]; q.ear.front = [g(28), g(32), g(36)]; q.ear.up = [g(40), g(44), g(48)]; q.ear.roll = g(56) }); 0 }
        (I_DSLISTENER, "GetAllParameters") => { let a = x.a(0); x.bytes(a + 4, 60).fill(0); mix(|q| { put3(x, a + 4, q.ear.pos); put3(x, a + 28, q.ear.front); put3(x, a + 40, q.ear.up); x.p(a + 52, 1f32.to_bits()); x.p(a + 56, q.ear.roll.to_bits()); x.p(a + 60, 1f32.to_bits()) }); 0 }
        _ => { if n.starts_with("Get") { once(format!("sound: {n} of {k}")) } 0 }
    }
}
// ---------------------------------------------------------------- wave files
fn mm<'a>(x: &X) -> Option<&'a mut os::Mmio> { w().os.mmio.get_mut(&x.a(0)) }
fn word(d: &[u8], p: usize) -> u32 { if p + 4 > d.len() { 0 } else { u32::from_le_bytes(d[p..p + 4].try_into().unwrap()) } }
pub fn mm_open(x: &mut X) -> u32 {
    let i = x.a(1); let name = x.text(0); let mut o = os::Mmio { data: vec![].into(), pos: 0, buf: 0, blen: 0, start: 0 };
    if i != 0 && x.r(i + 4) == u32::from_le_bytes(*b"MEM ") { o.data = x.bytes(x.r(i + 28), x.r(i + 20)).to_vec().into(); o.buf = x.r(i + 28); o.blen = x.r(i + 20) }
    else { let p = files::plain(&name); if let Some(d) = w().files.view(&p) { o.data = d } else { let Ok(h) = w().files.open(&name, false, 3) else { say!("no wave {name}"); if i != 0 { x.p(i + 12, 257) } return 0 }; let n = w().files.seek(h, 0, 2).unwrap_or(0); w().files.seek(h, 0, 0); let mut b = vec![0; n as usize]; w().files.read(h, &mut b); w().files.open.remove(&h); o.data = b.into() } }
    let h = w().os.id(); w().os.mmio.insert(h, o); h
}
pub fn mm_seek(x: &mut X) -> u32 { let Some(o) = mm(x) else { return u32::MAX }; let p = match x.a(2) { 0 => 0, 1 => o.pos as i64, _ => o.data.len() as i64 } + x.a(1) as i32 as i64; o.pos = p.clamp(0, o.data.len() as i64) as usize; o.pos as u32 }
pub fn mm_read(x: &mut X) -> u32 { let Some(o) = mm(x) else { return u32::MAX }; let n = (x.a(2) as usize).min(o.data.len() - o.pos); x.bytes(x.a(1), n as u32).copy_from_slice(&o.data[o.pos..o.pos + n]); o.pos += n; n as u32 }
pub fn mm_descend(x: &mut X) -> u32 {
    let Some(o) = mm(x) else { return 5 }; let (ck, up, how) = (x.a(1), x.a(2), x.a(3)); let end = if up != 0 { (x.r(up + 12) + x.r(up + 4)) as usize } else { o.data.len() }.min(o.data.len());
    let (id, kind) = (x.r(ck), x.r(ck + 8)); let riff = u32::from_le_bytes(*b"RIFF"); let list = u32::from_le_bytes(*b"LIST");
    let (want, sub) = match how & 0x70 { 0x20 => (riff, kind), 0x40 => (list, kind), 0x10 => (id, 0), _ => (0, 0) };
    loop { if o.pos + 8 > end { return 265 } let (i, n) = (word(&o.data, o.pos), word(&o.data, o.pos + 4)); if i == 0 && n == 0 { return 265 } // blanked files: nothing further on either
        let t = if i == riff || i == list { word(&o.data, o.pos + 8) } else { 0 };
        if want == 0 || i == want && (sub == 0 || sub == t) { x.p(ck, i); x.p(ck + 4, n); x.p(ck + 8, t); x.p(ck + 12, o.pos as u32 + 8); x.p(ck + 16, 0); o.pos += if t != 0 { 12 } else { 8 }; return 0 }
        o.pos += 8 + (n as usize + 1 & !1) }
}
pub fn mm_ascend(x: &mut X) -> u32 { let Some(o) = mm(x) else { return 5 }; let ck = x.a(1); o.pos = ((x.r(ck + 12) + (x.r(ck + 4) + 1 & !1)) as usize).min(o.data.len()); 0 }
/// direct reading out of the file's window of memory
pub fn mm_get(x: &mut X) -> u32 { let Some(o) = mm(x) else { return 5 }; if o.buf == 0 { o.blen = 0x4000; o.buf = w().heap.get(o.blen, true) } let i = x.a(1); x.bytes(i, 72).fill(0); let n = (o.blen as usize).min(o.data.len() - o.pos); if o.blen == 0x4000 { x.bytes(o.buf, n as u32).copy_from_slice(&o.data[o.pos..o.pos + n]); o.start = o.pos; for (k, v) in [(20, o.blen), (24, o.buf), (28, o.buf), (32, o.buf + n as u32), (36, o.buf + o.blen), (40, o.pos as u32)] { x.p(i + k, v) } } else { for (k, v) in [(20, o.blen), (24, o.buf), (28, o.buf + o.pos as u32), (32, o.buf + o.blen), (36, o.buf + o.blen), (40, 0)] { x.p(i + k, v) } } 0 }
pub fn mm_set(x: &mut X) -> u32 { let Some(o) = mm(x) else { return 5 }; let i = x.a(1); o.pos = o.start + (x.r(i + 28) - o.buf) as usize; 0 }
pub fn mm_advance(x: &mut X) -> u32 { let e = mm_set(x); if e != 0 { return e } mm_get(x) }
// ---------------------------------------------------------------- ADPCM
pub struct Acm { block: u32, chans: u32, per: u32, coef: Vec<(i32, i32)> }
pub fn acm_metrics(x: &mut X) -> u32 { say!("acmMetrics {}", x.a(1)); x.p(x.a(2), if x.a(1) == 50 { 50 } else { 1 }); 0 }
pub fn acm_enum(x: &mut X) -> u32 { let (f, u) = (x.a(0), x.a(1)); unsafe { guest(x.c, x.m, f, &[0x4243, u, 1], true); } 0 }
pub fn acm_details(x: &mut X) -> u32 { let a = x.a(1); x.bytes(a + 4, 912).fill(0); x.p(a + 4, u32::from_le_bytes(*b"audc")); x.p(a + 12, 1 | 2 << 16); x.p(a + 24, 1); x.p(a + 28, 2); x.bytes(a + 40, 9).copy_from_slice(b"MS-ADPCM\0"); x.bytes(a + 72, 16).copy_from_slice(b"Microsoft ADPCM\0"); 0 }
pub fn acm_open(x: &mut X) -> u32 {
    let (s, d) = (x.a(2), x.a(3)); let h = |a: u32| unsafe { l16(x.m, a) as u32 }; if h(s) != 2 || h(d) != 1 { once(format!("sound conversion {} to {}", h(s), h(d))); return 512 }
    let coef = (0..h(s + 20)).map(|k| (h(s + 22 + 4 * k) as i16 as i32, h(s + 24 + 4 * k) as i16 as i32)).collect(); if x.a(7) & 1 != 0 { return 0 }
    let i = w().os.id(); w().os.acm.insert(i, Acm { block: h(s + 12), chans: h(s + 2), per: h(s + 18), coef }); x.p(x.a(0), i); 0
}
pub fn acm_size(x: &mut X) -> u32 { let Some(a) = w().os.acm.get(&x.a(0)) else { return 5 }; let out = a.per * a.chans * 2; let n = x.a(1); x.p(x.a(2), if x.a(3) & 15 == 0 { n.div_ceil(a.block) * out } else { n / out * a.block }); 0 }
pub fn acm_convert(x: &mut X) -> u32 {
    let Some(a) = w().os.acm.get(&x.a(0)) else { return 5 }; let h = x.a(1); let (s, n, d, room) = (x.r(h + 12), x.r(h + 16), x.r(h + 28), x.r(h + 32)); let whole = x.a(2) & 4 != 0;
    let src = x.bytes(s, n); let mut used = 0; let mut out: Vec<i16> = vec![];
    while used < n as usize { let b = &src[used..(used + a.block as usize).min(n as usize)]; if b.len() < a.block as usize && whole || b.len() < 7 * a.chans as usize { break } let v = block(b, a); if (out.len() + v.len()) * 2 > room as usize { break } used += b.len(); out.extend(v) }
    let o = x.bytes(d, out.len() as u32 * 2); for (k, v) in out.iter().enumerate() { o[2 * k..2 * k + 2].copy_from_slice(&v.to_le_bytes()) }
    x.p(h + 20, used as u32); x.p(h + 36, out.len() as u32 * 2); x.p(h + 4, x.r(h + 4) | 0x10000); 0
}
fn block(b: &[u8], a: &Acm) -> Vec<i16> {
    const STEP: [i32; 16] = [230, 230, 230, 230, 307, 409, 512, 614, 768, 614, 512, 409, 307, 230, 230, 230]; let c = a.chans as usize; let h = |p: usize| i16::from_le_bytes([b[p], b[p + 1]]) as i32;
    let mut s: Vec<(i32, i32, i32, (i32, i32))> = (0..c).map(|k| (h(c + 2 * k), h(3 * c + 2 * k), h(5 * c + 2 * k), a.coef.get(b[k] as usize).copied().unwrap_or((256, 0)))).collect();
    let mut o: Vec<i16> = Vec::with_capacity(a.per as usize * c); for q in &s { o.push(q.2 as i16) } for q in &s { o.push(q.1 as i16) } let mut k = 0;
    for &v in &b[7 * c..] { for n in [v >> 4, v & 15] { let q = &mut s[k % c]; let e = if n > 7 { n as i32 - 16 } else { n as i32 }; let p = ((q.1 * q.3.0 + q.2 * q.3.1) >> 8) + e * q.0; let p = p.clamp(-32768, 32767); q.2 = q.1; q.1 = p; q.0 = (STEP[n as usize] * q.0 >> 8).max(16); o.push(p as i16); k += 1; } }
    o.truncate(a.per as usize * c); o
}
