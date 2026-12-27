//! Keyboard, mouse and controller as DirectInput shows them.
use crate::{iface::*, *};
pub struct Input { pub keys: [bool; 256], pub mouse: [i32; 3], pub buttons: [bool; 8], pub pad: Pad, events: Vec<(u32, u32, u32)>, count: u32, format: HashMap<u32, Vec<(u32, u32, u32)>>, size: HashMap<u32, u32> }
#[derive(Default, Clone, Copy)] pub struct Pad { pub there: bool, pub axes: [f32; 6], pub hat: i32, pub buttons: u32 }
impl Input {
    pub fn new() -> Input { Input { keys: [false; 256], mouse: [0; 3], buttons: [false; 8], pad: Pad { hat: -1, ..Default::default() }, events: vec![], count: 0, format: HashMap::new(), size: HashMap::new() } }
    pub fn key(&mut self, k: u8, down: bool) { if self.keys[k as usize] != down { self.keys[k as usize] = down; self.count += 1; self.events.push((1, k as u32, if down { 0x80 } else { 0 })); os::key(k, down) } }
    pub fn button(&mut self, k: usize, down: bool) { if self.buttons[k] != down { self.buttons[k] = down; self.count += 1; self.events.push((2, 12 + k as u32, if down { 0x80 } else { 0 })) } }
    pub fn motion(&mut self, x: i32, y: i32, z: i32) { for (k, v) in [x, y, z].into_iter().enumerate() { if v != 0 { self.mouse[k] += v; self.count += 1; self.events.push((2, 4 * k as u32, v as u32)) } } }
}
const KEYBOARD: [u32; 4] = [0x6F1D2B61, 0x11CFD5A0, 0x4544C7BF, 0x00005453];
const MOUSE: [u32; 4] = [0x6F1D2B60, 0x11CFD5A0, 0x4544C7BF, 0x00005453];
const PAD: [u32; 4] = [0x504E5541, 0x11CFD5A0, 0x4544C7BF, 0x00005453];
fn instance(x: &mut X, a: u32, d: u32) { let n = 580; x.bytes(a, n).fill(0); x.p(a, n); let (g, t, s): ([u32; 4], u32, &[u8]) = match d { 1 => (KEYBOARD, 0x413, b"Keyboard"), 2 => (MOUSE, 0x112, b"Mouse"), _ => (PAD, 0x10215, b"Controller") }; for k in 0..4 { x.p(a + 4 + 4 * k, g[k as usize]); x.p(a + 20 + 4 * k, g[k as usize]) } x.p(a + 36, t); x.bytes(a + 40, s.len() as u32).copy_from_slice(s); x.bytes(a + 300, s.len() as u32).copy_from_slice(s); }
pub fn method(x: &mut X, k: u32, n: &str, this: u32, id: u32) -> u32 {
    if k == I_DINPUT8 {
        return match n {
            "CreateDevice" => { let g = x.r(x.a(0)); let d = match g { 0x6F1D2B61 => 1, 0x6F1D2B60 => 2, 0x504E5541 => 3, _ => { once(format!("control device {g:x}")); return 0x8007_0002 } }; let o = com::new(x.m, I_DINDEVICE8, d); x.p(x.a(1), o); 0 }
            "EnumDevices" => { let (class, f, u) = (x.a(0), x.a(1), x.a(2)); say!("EnumDevices {class}"); for d in 1..=3 { let c = [3, 2, 4][d as usize - 1]; if !(class == 0 || class == c) || d == 3 && !w().input.pad.there { continue } let a = w().heap.get(580, true); instance(x, a, d); let go = unsafe { guest(x.c, x.m, f, &[a, u], true) }; w().heap.put(a); if go == 0 { break } } 0 }
            "QueryInterface" => 0x8000_4002, _ => 0 };
    }
    let i = &mut w().input;
    match n {
        "GetCapabilities" => { let a = x.a(0); x.p(a + 4, 1); x.p(a + 8, match id { 1 => 0x413, 2 => 0x112, _ => 0x10215 }); x.p(a + 12, match id { 1 => 0, 2 => 3, _ => 6 }); x.p(a + 16, match id { 1 => 128, 2 => 5, _ => 12 }); x.p(a + 20, (id == 3) as u32); 0 }
        "GetDeviceInfo" => { instance(x, x.a(0), id); 0 }
        "SetDataFormat" => { let a = x.a(0); let (one, size, n, l) = (x.r(a + 4), x.r(a + 12), x.r(a + 16), x.r(a + 20)); let v: Vec<_> = (0..n).map(|k| { let e = l + one * k; let g = x.r(e); (if g != 0 { x.r(g) } else { 0 }, x.r(e + 4), x.r(e + 8)) }).collect(); say!("format of {id}: {size} bytes, {n} things"); i.format.insert(id, v); i.size.insert(id, size); 0 }
        "GetDeviceState" => {
            let (n, a) = (x.a(0), x.a(1)); let b = x.bytes(a, n); b.fill(0);
            match id { 1 => for k in 0..n.min(256) as usize { b[k] = if i.keys[k] { 0x80 } else { 0 } },
                2 => { for k in 0..3 { x.p(a + 4 * k, i.mouse[k as usize] as u32) } i.mouse = [0; 3]; for k in 0..(n - 12).min(8) as usize { b[12 + k] = if i.buttons[k] { 0x80 } else { 0 } } }
                _ => { for k in 0..6 { x.p(a + 4 * k, (32767.5 + i.pad.axes[k as usize] * 32767.5) as u32) } for k in 0..4 { if 32 + 4 * k < n { x.p(a + 32 + 4 * k, if k == 0 { i.pad.hat as u32 } else { u32::MAX }) } } for k in 0..n.saturating_sub(48).min(32) { b[48 + k as usize] = if i.pad.buttons >> k & 1 != 0 { 0x80 } else { 0 } } } } 0
        }
        "GetDeviceData" => { let (one, a, p) = (x.a(0), x.a(1), x.a(2)); let max = x.r(p); let mut n = 0; let t = (w().os.micro() / 1000) as u32; let mut rest = vec![]; let c = i.count; for e in i.events.drain(..) { if e.0 == id && n < max { if a != 0 { let o = a + one * n; x.p(o, e.1); x.p(o + 4, e.2); x.p(o + 8, t); x.p(o + 12, c + n); if one >= 20 { x.p(o + 16, 0) } } n += 1 } else { rest.push(e) } } i.events = rest; if i.events.len() > 500 { i.events.clear() } x.p(p, n); 0 }
        "GetProperty" => { let (p, a) = (x.a(0), x.a(1)); say!("GetProperty {p}"); match p { 4 => { x.p(a + 16, 0); x.p(a + 20, 65535) } 3 => x.p(a + 16, if id == 2 { 120 } else { 1 }), _ => x.p(a + 16, 0) } 0 }
        "EnumObjects" => { say!("EnumObjects of {id} kinds {:x}", x.a(2)); 0 }
        "QueryInterface" => { com::add(this); x.p(x.a(1), this); 0 }
        "SetProperty" | "Acquire" | "Unacquire" | "SetCooperativeLevel" | "Poll" | "SetEventNotification" => 0,
        n => { once(format!("control device: {n}")); 0 }
    }
}
