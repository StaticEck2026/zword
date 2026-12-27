//! Direct3D 8 as the game sees it: objects, states, memory of pictures and vertices. Drawing itself is in gpu.rs.
use crate::{iface::*, *};
pub const BAD: u32 = 0x8876_086c;
pub const OK: u32 = 0;
pub struct Level { pub w: u32, pub h: u32, pub d: u32, pub mem: u32, pub size: u32, pub dirty: bool, pub object: u32 }
pub struct Tex { pub at: u32, pub fmt: u32, pub usage: u32, pub pool: u32, pub kind: u32, pub levels: u32, pub faces: u32, pub sub: Vec<Level>, pub gl: gpu::TexGl, pub dirty: bool }
pub struct Buf { pub at: u32, pub mem: u32, pub len: u32, pub usage: u32, pub fmt: u32, pub pool: u32, pub gl: u32, pub dirty: (u32, u32), pub version: u32 }
#[derive(Clone, Copy, PartialEq, Debug)] pub enum Where { Back, Depth, Tex(u32, u32), Image, OwnDepth }
pub struct Surf { pub at: u32, pub place: Where, pub w: u32, pub h: u32, pub fmt: u32, pub mem: u32, pub usage: u32 }
#[derive(Clone, Default)] pub struct Light { pub v: [u32; 26] }
pub struct Shader { pub decl: Vec<u32>, pub code: Vec<u32>, pub fvf: u32 }
#[derive(Clone)] pub struct State {
    pub rs: [u32; 256], pub tss: [[u32; 32]; 8], pub tex: [u32; 8], pub stream: [(u32, u32); 16], pub index: (u32, u32), pub vs: u32, pub ps: u32, pub vc: [[f32; 4]; 96], pub pc: [[f32; 4]; 8],
    pub view: [f32; 6], pub material: [u32; 17], pub lights: std::collections::BTreeMap<u32, (Light, bool)>, pub tf: HashMap<u32, [f32; 16]>, pub clip: [[f32; 4]; 6],
}
pub struct D3d { pub tex: HashMap<u32, Tex>, pub buf: HashMap<u32, Buf>, pub surf: HashMap<u32, Surf>, pub shaders: HashMap<u32, Shader>, pub s: State, blocks: HashMap<u32, Box<State>>, next: u32, d3d: u32, device: u32, pub back: u32, pub depth: u32, pub target: u32, pub zbuf: u32, pub width: u32, pub height: u32, pub gpu: gpu::Gpu, params: Vec<u8>, gamma: Vec<u8>, pub changed: u32, pub calls: u32 }
const ONE: [f32; 16] = [1., 0., 0., 0., 0., 1., 0., 0., 0., 0., 1., 0., 0., 0., 0., 1.];
impl State { pub fn new() -> State {
    let mut rs = [0; 256]; for (k, v) in [(7, 1), (8, 3), (9, 2), (14, 1), (15, 0), (16, 1), (19, 2), (20, 1), (22, 3), (23, 4), (24, 0), (25, 8), (26, 0), (27, 0), (28, 0), (34, 0), (35, 0), (36, 0), (37, 1f32.to_bits()), (38, 1f32.to_bits()), (40, 0), (52, 0), (53, 1), (54, 1), (55, 1), (56, 8), (57, 0), (58, u32::MAX), (59, u32::MAX), (60, u32::MAX), (136, 1), (137, 1), (139, 0), (141, 1), (142, 1), (145, 1), (146, 2), (147, 0), (148, 0), (154, 1f32.to_bits()), (158, 1f32.to_bits()), (161, 1), (162, u32::MAX), (166, 64f32.to_bits()), (168, 15), (171, 1)] { rs[k] = v }
    let mut tss = [[0; 32]; 8]; for (k, t) in tss.iter_mut().enumerate() { t[1] = if k == 0 { 4 } else { 1 }; t[2] = 2; t[3] = 1; t[4] = if k == 0 { 2 } else { 1 }; t[5] = 2; t[6] = 1; t[11] = k as u32; t[13] = 1; t[14] = 1; t[25] = 1; t[16] = 1; t[17] = 1; t[18] = 0; t[21] = 1; t[26] = 1; t[27] = 1; t[28] = 1 }
    State { rs, tss, tex: [0; 8], stream: [(0, 0); 16], index: (0, 0), vs: 0, ps: 0, vc: [[0.; 4]; 96], pc: [[0.; 4]; 8], view: [0., 0., 640., 480., 0., 1.], material: [0; 17], lights: Default::default(), tf: HashMap::new(), clip: [[0.; 4]; 6] } }
    pub fn matrix(&self, k: u32) -> [f32; 16] { self.tf.get(&k).copied().unwrap_or(ONE) }
}
pub fn dxt(f: u32) -> bool { f & 0xffffff == 0x545844 }
/// bytes for a row and for all of a picture
pub fn measure(f: u32, wi: u32, h: u32) -> (u32, u32) { if dxt(f) { let b = if f >> 24 == 0x31 { 8 } else { 16 }; let p = wi.div_ceil(4).max(1) * b; return (p, p * h.div_ceil(4).max(1)) } let b = match f { 21 | 22 | 33 | 34 | 63 | 71 | 75 | 77 | 79 | 62 => 4, 20 => 3, 27 | 28 | 41 | 50 | 52 => 1, _ => 2 }; let p = (wi * b + 3) & !3; (p, p * h) }
pub fn unzip(m: *mut u8, a: u32) -> [f32; 16] { let mut r = [0.; 16]; for (k, v) in r.iter_mut().enumerate() { *v = unsafe { lf32(m, a + 4 * k as u32) } } r }
fn id_of(x: &X, a: u32) -> u32 { if a == 0 { 0 } else { x.r(a + 4) } }
impl D3d {
    pub fn new() -> D3d { D3d { tex: HashMap::new(), buf: HashMap::new(), surf: HashMap::new(), shaders: HashMap::new(), s: State::new(), blocks: HashMap::new(), next: 0x10, d3d: 0, device: 0, back: 0, depth: 0, target: 0, zbuf: 0, width: 640, height: 480, gpu: gpu::Gpu::default(), params: vec![0; 52], gamma: vec![0; 1536], changed: 0, calls: 0 } }
    fn id(&mut self) -> u32 { self.next += 1; self.next }
    fn surface(&mut self, x: &mut X, place: Where, wi: u32, h: u32, fmt: u32, usage: u32) -> u32 { let id = self.id(); let at = com::new(x.m, I_DSURFACE8, id); let mem = if place == Where::Image { w().heap.get(measure(fmt, wi, h).1, true) } else { 0 }; self.surf.insert(id, Surf { at, place, w: wi, h, fmt, mem, usage }); at }
    pub fn surf_mem(&mut self, id: u32) -> (u32, u32) { let s = &self.surf[&id]; let p = measure(s.fmt, s.w, s.h).0; match s.place { Where::Tex(t, l) => (self.level(t, l), p), _ => { if s.mem == 0 { let n = measure(s.fmt, s.w, s.h).1; let a = w().heap.get(n, true); self.surf.get_mut(&id).unwrap().mem = a } let s = &self.surf[&id]; (s.mem, measure(s.fmt, s.w, s.h).0) } } }
    /// the game's memory for one level of a texture
    pub fn level(&mut self, t: u32, l: u32) -> u32 { let e = &mut self.tex.get_mut(&t).unwrap().sub[l as usize]; if e.mem == 0 { e.mem = w().heap.get(e.size, true) } e.mem }
    fn texture(&mut self, x: &mut X, kind: u32, wi: u32, h: u32, d: u32, levels: u32, usage: u32, fmt: u32, pool: u32) -> u32 {
        let faces = if kind == I_DCUBETEXTURE8 { 6 } else { 1 }; let full = 32 - wi.max(h).max(d).leading_zeros(); let n = if levels == 0 { full } else { levels.min(full) }; let mut sub = vec![];
        for _ in 0..faces { for l in 0..n { let (a, b, c) = ((wi >> l).max(1), (h >> l).max(1), (d >> l).max(1)); sub.push(Level { w: a, h: b, d: c, mem: 0, size: measure(fmt, a, b).1 * c, dirty: false, object: 0 }) } }
        let id = self.id(); let at = com::new(x.m, kind, id); self.tex.insert(id, Tex { at, fmt, usage, pool, kind, levels: n, faces, sub, gl: Default::default(), dirty: false }); at
    }
    fn setup(&mut self, x: &mut X, p: u32) {
        for (o, d) in [(0, w().cfg.width), (4, w().cfg.height)] { if x.r(p + o) == 0 { x.p(p + o, d) } } if x.r(p + 8) == 0 { x.p(p + 8, 22) }
        self.params = x.bytes(p, 52).to_vec(); self.width = x.r(p); self.height = x.r(p + 4); let fmt = x.r(p + 8); eprintln!("[{}] screen {}×{} format {fmt}, {} back, windowed {}, depth {} format {}", w().frame, self.width, self.height, x.r(p + 12), x.r(p + 28), x.r(p + 32), x.r(p + 36));
        if self.back == 0 { self.back = self.surface(x, Where::Back, self.width, self.height, fmt, 1); self.depth = self.surface(x, Where::Depth, self.width, self.height, x.r(p + 36), 2) } else { for a in [self.back, self.depth] { let s = self.surf.get_mut(&id_of(x, a)).unwrap(); s.w = self.width; s.h = self.height } }
        self.target = self.back; self.zbuf = self.depth; com::add(self.back); com::add(self.depth); self.s = State::new(); self.s.view = [0., 0., self.width as f32, self.height as f32, 0., 1.]; self.gpu.size(self.width, self.height);
    }
}
pub fn gone(k: u32, id: u32) {
    let d = &mut w().d3d;
    match k { I_DTEXTURE8..=I_DCUBETEXTURE8 => if let Some(t) = d.tex.remove(&id) { for l in &t.sub { if l.mem != 0 { w().heap.put(l.mem); } if l.object != 0 { d.surf.retain(|_, s| s.at != l.object); w().heap.put(l.object); w().com.refs.remove(&l.object); } } d.gpu.drop_tex(&t.gl); for s in d.s.tex.iter_mut() { if *s == id { *s = 0 } } },
        I_DVERTEXBUFFER8 | I_DINDEXBUFFER8 => if let Some(b) = d.buf.remove(&id) { w().heap.put(b.mem); d.gpu.drop_buf(b.gl) },
        I_DSURFACE8 => if let Some(s) = d.surf.remove(&id) { if s.mem != 0 { w().heap.put(s.mem); } if let Where::Tex(t, l) = s.place { if let Some(t) = d.tex.get_mut(&t) { t.sub[l as usize].object = 0 } } }, _ => {} }
}
fn caps(x: &X, a: u32) {
    let v: [u32; 53] = [1, 0, 0, 0x2008_0000 | 0x2_0000, 0, 0x8000_000f, 1, 0x0001_bef0, 0xef2, 0x0073_2190 & !0x4000, 0xff, 0x1fff, 0x1fff, 0xff, 0x0008_4208, 0x0001_ec45, 0x0703_0700, 0x0303_0300, 0x0303_0300, 0x3f, 0x3f, 0x1f, 2048, 2048, 256, 8192, 2048, 8, 1e10f32.to_bits(), (-1e4f32).to_bits(), (-1e4f32).to_bits(), 1e4f32.to_bits(), 1e4f32.to_bits(), 0, 0xff, 8, 0x03fe_ffff, 8, 4, 0x3b, 8, 6, 4, 0, 64f32.to_bits(), 0xfffff, 65535, 16, 255, 0xfffe_0101, 96, 0xffff_0104, 1f32.to_bits()];
    for (k, v) in v.iter().enumerate() { x.p(a + 4 * k as u32, *v) }
}
fn modes() -> Vec<(u32, u32)> { let mut v = vec![(640, 480), (800, 600), (1024, 768), (1280, 720), (1280, 960)]; let c = (w().cfg.width, w().cfg.height); v.retain(|m| *m != c); v.push(c); v }
pub fn method(x: &mut X, k: u32, n: &str, this: u32, id: u32) -> u32 {
    let d = &mut w().d3d; d.calls += 1;
    match k {
        I_D3D8 => { d.d3d = this; match n {
            "GetAdapterIdentifier" => { let a = x.a(2); x.bytes(a, 1068).fill(0); x.bytes(a, 9).copy_from_slice(b"nv4_disp\0"); x.bytes(a + 512, 24).copy_from_slice(b"NVIDIA GeForce4 Ti 4600\0"); x.p(a + 1024, 0x4_1000); x.p(a + 1028, 0x6000_a_0e); x.p(a + 1032, 0x10de); x.p(a + 1036, 0x250); 0 }
            "GetAdapterModeCount" => modes().len() as u32,
            "EnumAdapterModes" => { let v = modes(); let Some(&(a, b)) = v.get(x.a(1) as usize) else { return BAD }; let p = x.a(2); for (k, v) in [a, b, 60, 22].into_iter().enumerate() { x.p(p + 4 * k as u32, v) } 0 }
            "GetAdapterDisplayMode" => { let p = x.a(1); for (k, v) in [w().cfg.width, w().cfg.height, 60, 22].into_iter().enumerate() { x.p(p + 4 * k as u32, v) } 0 }
            "GetDeviceCaps" => { caps(x, x.a(2)); 0 }
            "CheckDeviceFormat" => { let (u, t, f) = (x.a(3), x.a(4), x.a(5)); let good = if u & 2 != 0 { matches!(f, 75 | 77 | 80) } else { matches!(f, 21..=26 | 28 | 50 | 51 | 60) || dxt(f) && u & 1 == 0 }; say!("CheckDeviceFormat {u:x} {t} {f:x} {good}"); if good { 0 } else { 0x8876_086a } }
            "CheckDeviceType" | "CheckDepthStencilMatch" => 0,
            "CheckDeviceMultiSampleType" => if x.a(4) == 0 { 0 } else { 0x8876_086a },
            "CreateDevice" => { d.setup(x, x.a(4)); d.device = com::new(x.m, I_DDEVICE8, 1); x.p(x.a(5), d.device); 0 }
            "GetAdapterMonitor" => 1, "GetAdapterCount" => 1, _ => { once(format!("D3D {n}")); 0 } } }
        I_DDEVICE8 => device(x, n),
        I_DTEXTURE8..=I_DCUBETEXTURE8 => {
            let cube = (k == I_DCUBETEXTURE8) as u32; let t = d.tex.get_mut(&id).unwrap();
            match n {
                "GetLevelCount" => t.levels, "GetLOD" | "SetLOD" | "SetPriority" | "GetPriority" | "PreLoad" => 0, "GetType" => [3, 4, 5][(k - I_DTEXTURE8) as usize],
                "GetDevice" => { com::add(d.device); x.p(x.a(0), d.device); 0 }
                "GetLevelDesc" => { let l = &t.sub[x.a(0) as usize]; let p = x.a(1); let v = if k == I_DVOLUMETEXTURE8 { [t.fmt, 2, t.usage, t.pool, l.size, l.w, l.h, l.d] } else { [t.fmt, 1, t.usage, t.pool, l.size, 0, l.w, l.h] }; for (k, v) in v.iter().enumerate() { x.p(p + 4 * k as u32, *v) } 0 }
                "GetSurfaceLevel" | "GetCubeMapSurface" => { let l = if cube == 1 { x.a(0) * t.levels + x.a(1) } else { x.a(0) }; let out = x.a(1 + cube); if l as usize >= t.sub.len() { return BAD } let e = &t.sub[l as usize]; if e.object != 0 { com::add(e.object); x.p(out, e.object); return 0 } let (a, b, f, u) = (e.w, e.h, t.fmt, t.usage); let s = d.surface(x, Where::Tex(id, l), a, b, f, u); d.tex.get_mut(&id).unwrap().sub[l as usize].object = s; x.p(out, s); 0 }
                "LockRect" => { let l = if cube == 1 { x.a(0) * t.levels + x.a(1) } else { x.a(0) }; let (o, r, fl) = (x.a(1 + cube), x.a(2 + cube), x.a(3 + cube)); if l as usize >= t.sub.len() { return BAD } let (f, a, b) = (t.fmt, t.sub[l as usize].w, t.sub[l as usize].h); if fl & 0x10 == 0 { t.sub[l as usize].dirty = true; t.dirty = true; d.changed = 1 } let p = measure(f, a, b).0; let mem = d.level(id, l); x.p(o, p); x.p(o + 4, mem + inside(x, r, f, p)); 0 }
                "LockBox" => { d.changed = 1; let l = x.a(0) as usize; let e = &mut t.sub[l]; e.dirty = true; t.dirty = true; let (p, s) = measure(t.fmt, e.w, e.h); let mem = d.level(id, l as u32); let o = x.a(1); x.p(o, p); x.p(o + 4, s); x.p(o + 8, mem); 0 }
                "UnlockRect" | "UnlockBox" | "AddDirtyRect" | "AddDirtyBox" | "SetPrivateData" | "FreePrivateData" => 0,
                _ => { once(format!("texture {n}")); BAD } }
        }
        I_DVERTEXBUFFER8 | I_DINDEXBUFFER8 => { let b = d.buf.get_mut(&id).unwrap(); match n {
            "Lock" => { let (o, s, p, f) = (x.a(0), x.a(1), x.a(2), x.a(3)); let s = if s == 0 { b.len - o } else { s }; if o + s > b.len { once(format!("lock beyond the end: {o}+{s} of {}", b.len)) } if f & 0x10 == 0 { d.changed = 1; b.dirty = (b.dirty.0.min(o), b.dirty.1.max((o + s).min(b.len))); b.version += 1 } x.p(p, b.mem + o); 0 }
            "Unlock" => 0, "GetDesc" => { let p = x.a(0); for (k, v) in [b.fmt, if k == I_DVERTEXBUFFER8 { 6 } else { 7 }, b.usage, b.pool, b.len, if k == I_DVERTEXBUFFER8 { b.fmt } else { 0 }].into_iter().enumerate() { x.p(p + 4 * k as u32, v) } 0 }
            "GetType" => if k == I_DVERTEXBUFFER8 { 6 } else { 7 }, "GetDevice" => { com::add(d.device); x.p(x.a(0), d.device); 0 } _ => 0 } }
        I_DSURFACE8 => { let s = &d.surf[&id]; match n {
            "GetDesc" => { let p = x.a(0); for (k, v) in [s.fmt, 1, s.usage, 0, measure(s.fmt, s.w, s.h).1, 0, s.w, s.h].into_iter().enumerate() { x.p(p + 4 * k as u32, v) } 0 }
            "LockRect" => { let (o, r, fl) = (x.a(0), x.a(1), x.a(2)); let (f, pl, a, b) = (s.fmt, s.place, s.w, s.h); let (mem, p) = d.surf_mem(id); match pl { Where::Tex(t, l) => if fl & 0x10 == 0 { let t = d.tex.get_mut(&t).unwrap(); t.sub[l as usize].dirty = true; t.dirty = true; d.changed = 1 }, Where::Back => gpu::read_back(d, x.bytes(mem, p * b), a, b, f), _ => {} } x.p(o, p); x.p(o + 4, mem + inside(x, r, f, p)); 0 }
            "GetContainer" => { x.p(x.a(1), 0); 0x8000_4002 } "GetDevice" => { com::add(d.device); x.p(x.a(0), d.device); 0 } _ => 0 } }
        _ => { once(format!("{} {n}", ALL[k as usize].0)); BAD }
    }
}
fn inside(x: &X, r: u32, f: u32, pitch: u32) -> u32 { if r == 0 { return 0 } let (l, t) = (x.r(r), x.r(r + 4)); if dxt(f) { t / 4 * pitch + l / 4 * if f >> 24 == 0x31 { 8 } else { 16 } } else { t * pitch + l * measure(f, 1024, 1).0 / 1024 } }
fn give(x: &X, p: u32, o: u32) -> u32 { if o != 0 { com::add(o) } x.p(p, o); if o == 0 { 0x8876_0866 } else { 0 } }
fn device(x: &mut X, n: &str) -> u32 {
    let d = &mut w().d3d;
    match n {
        "SetRenderState" => { let k = x.a(0) as usize; if k < 256 && d.s.rs[k] != x.a(1) { d.s.rs[k] = x.a(1); d.changed = 1 } 0 }
        "GetRenderState" => { x.p(x.a(1), d.s.rs[x.a(0) as usize & 255]); 0 }
        "SetTextureStageState" => { let (s, k) = (x.a(0) as usize, x.a(1) as usize); if s < 8 && k < 32 && d.s.tss[s][k] != x.a(2) { d.s.tss[s][k] = x.a(2); d.changed = 1 } 0 }
        "GetTextureStageState" => { x.p(x.a(2), d.s.tss[x.a(0) as usize & 7][x.a(1) as usize & 31]); 0 }
        "SetTexture" => { let s = x.a(0) as usize; let t = id_of(x, x.a(1)); if s < 8 && d.s.tex[s] != t { d.s.tex[s] = t; d.changed = 1 } 0 }
        "GetTexture" => { let t = d.s.tex[x.a(0) as usize & 7]; let o = d.tex.get(&t).map_or(0, |t| t.at); give(x, x.a(1), o); 0 }
        "SetTransform" => { let m = unzip(x.m, x.a(1)); let e = d.s.tf.entry(x.a(0)).or_insert([f32::NAN; 16]); if *e != m { *e = m; d.changed = 1 } 0 }
        "GetTransform" => { let m = d.s.matrix(x.a(0)); for k in 0..16 { x.p(x.a(1) + 4 * k, m[k as usize].to_bits()) } 0 }
        "MultiplyTransform" => { let m = gpu::times(&unzip(x.m, x.a(1)), &d.s.matrix(x.a(0))); d.s.tf.insert(x.a(0), m); d.changed = 1; 0 }
        "SetVertexShader" => { if d.s.vs != x.a(0) { d.s.vs = x.a(0); d.changed = 1 } 0 } "GetVertexShader" => { x.p(x.a(0), d.s.vs); 0 }
        "SetPixelShader" => { if d.s.ps != x.a(0) { d.s.ps = x.a(0); d.changed = 1 } 0 } "GetPixelShader" => { x.p(x.a(0), d.s.ps); 0 }
        "SetVertexShaderConstant" => { d.changed = 1; let (a, p, n) = (x.a(0), x.a(1), x.a(2)); for k in 0..n { if a + k < 96 { for j in 0..4 { d.s.vc[(a + k) as usize][j as usize] = f32::from_bits(x.r(p + 16 * k + 4 * j)) } } } 0 }
        "SetPixelShaderConstant" => { d.changed = 1; let (a, p, n) = (x.a(0), x.a(1), x.a(2)); for k in 0..n { if a + k < 8 { for j in 0..4 { d.s.pc[(a + k) as usize][j as usize] = f32::from_bits(x.r(p + 16 * k + 4 * j)) } } } 0 }
        "SetStreamSource" => { let k = x.a(0) as usize; let v = (id_of(x, x.a(1)), x.a(2)); if k < 16 && d.s.stream[k] != v { d.s.stream[k] = v; d.changed = 1 } 0 }
        "SetIndices" => { let v = (id_of(x, x.a(0)), x.a(1)); if d.s.index != v { d.s.index = v; d.changed = 1 } 0 }
        "GetStreamSource" => { let (b, s) = d.s.stream[x.a(0) as usize & 15]; let o = d.buf.get(&b).map_or(0, |b| b.at); give(x, x.a(1), o); x.p(x.a(2), s); 0 }
        "GetIndices" => { let (b, s) = d.s.index; let o = d.buf.get(&b).map_or(0, |b| b.at); give(x, x.a(0), o); x.p(x.a(1), s); 0 }
        "SetMaterial" => { d.changed = 1; for k in 0..17 { d.s.material[k as usize] = x.r(x.a(0) + 4 * k) } 0 } "GetMaterial" => { for k in 0..17 { x.p(x.a(0) + 4 * k, d.s.material[k as usize]) } 0 }
        "SetLight" => { d.changed = 1; let e = d.s.lights.entry(x.a(0)).or_default(); for k in 0..26 { e.0.v[k as usize] = x.r(x.a(1) + 4 * k) } 0 }
        "GetLight" => { let v = d.s.lights.get(&x.a(0)).map(|l| l.0.v).unwrap_or([0; 26]); for k in 0..26 { x.p(x.a(1) + 4 * k, v[k as usize]) } 0 }
        "GetLightEnable" => { let v = d.s.lights.get(&x.a(0)).map_or(false, |l| l.1); x.p(x.a(1), v as u32); 0 }
        "GetClipPlane" => { for k in 0..4 { x.p(x.a(1) + 4 * k, d.s.clip[x.a(0) as usize % 6][k as usize].to_bits()) } 0 }
        "LightEnable" => { let e = d.s.lights.entry(x.a(0)).or_default(); let on = x.a(1) != 0; if e.1 != on { e.1 = on; d.changed = 1 } 0 }
        "SetViewport" => { d.changed = 1; let p = x.a(0); for k in 0..4 { d.s.view[k as usize] = x.r(p + 4 * k) as f32 } for k in 4..6 { d.s.view[k as usize] = f32::from_bits(x.r(p + 4 * k)) } 0 }
        "GetViewport" => { let p = x.a(0); for k in 0..4 { x.p(p + 4 * k, d.s.view[k as usize] as u32) } for k in 4..6 { x.p(p + 4 * k, d.s.view[k as usize].to_bits()) } 0 }
        "SetClipPlane" => { d.changed = 1; for k in 0..4 { d.s.clip[x.a(0) as usize % 6][k as usize] = f32::from_bits(x.r(x.a(1) + 4 * k)) } 0 }
        "DrawPrimitive" => { if d.gpu.trace && d.gpu.bound == 1 && std::env::var("HALT").is_ok() { unsafe { let b = d.buf[&d.s.stream[0].0].mem + x.a(1) * d.s.stream[0].1; let v: Vec<String> = (0..7).map(|k| format!("{:x}", l32(x.m, b + 4 * k))).collect(); fail(x.c, x.m, &v.join(" ")) } } gpu::draw(d, x.m, x.a(0), gpu::Source::Plain { start: x.a(1) }, x.a(2)); 0 }
        "DrawIndexedPrimitive" => { gpu::draw(d, x.m, x.a(0), gpu::Source::Index { min: x.a(1), count: x.a(2), start: x.a(3) }, x.a(4)); 0 }
        "DrawPrimitiveUP" => { gpu::draw(d, x.m, x.a(0), gpu::Source::Given { mem: x.a(2), stride: x.a(3) }, x.a(1)); d.s.stream[0] = (0, 0); 0 }
        "DrawIndexedPrimitiveUP" => { gpu::draw(d, x.m, x.a(0), gpu::Source::GivenIndex { min: x.a(1), count: x.a(2), index: x.a(4), wide: x.a(5) == 102, mem: x.a(6), stride: x.a(7) }, x.a(3)); d.s.stream[0] = (0, 0); d.s.index = (0, 0); 0 }
        "Clear" => { let mut r = vec![]; for k in 0..x.a(0) { let p = x.a(1) + 16 * k; r.push([x.r(p) as i32, x.r(p + 4) as i32, x.r(p + 8) as i32, x.r(p + 12) as i32]) } gpu::clear(d, &r, x.a(2), x.a(3), x.f(4), x.a(5)); 0 }
        "BeginScene" | "EndScene" | "ResourceManagerDiscardBytes" | "SetCursorProperties" | "SetCursorPosition" | "ShowCursor" | "SetClipStatus" | "GetClipStatus" | "TestCooperativeLevel" | "ValidateDevice" => { if n == "ValidateDevice" { x.p(x.a(0), 1) } 0 }
        "Present" => { let seen = x.c.seen; x.c.seen = 0; w().menu = seen & 1 != 0; if w().cfg.log { peek(x) } w().film = x.r(0x757904) & 255 != 0; w().note = x.r(0x73df49) & 255 != 0; { let k = x.r(0x61fa44) as i32; let t = if k < 0 { 0 } else { x.r(0x70fd70 + 4 * k as u32) }; if t != w().state { if w().cfg.log { eprintln!("[{}] state {:x} → {t:x} depth {k} menu {} film {} note {}", w().frame, w().state, w().menu, w().film, w().note) } w().state = t } } let world = seen & 2 != 0; gpu::present(d); os::tick(x); if w().cfg.fixed_clock { let o = &mut w().os; o.fake = (o.fake / 16667 + 1) * 16667 } let f = &mut w().present as *mut Box<dyn FnMut(&mut World)>; unsafe { (*f)(w()) } w().frame += 1; let g = &mut w().d3d.gpu; if world != g.world { g.world = world; if !g.cached_off() { g.forget() } }
            // a wider view: the game's dots count as broader, and its angle of view grows to match
            if g.wide > 1. { unsafe { let f = lf32(x.m, 0x913294).clamp(5., 150.).to_radians(); let k = 2. * ((f * 1.11 / 2.).tan() * g.wide).atan() / f; sf32(x.m, 0x676734, if world { k } else { 1.11 }); sf32(x.m, 0x9131c4, if world { 1. / g.wide } else { 1. }) } } 0 }
        "CreateTexture" => { let (f, p) = (x.a(4), x.a(6)); let t = d.texture(x, I_DTEXTURE8, x.a(0), x.a(1), 1, x.a(2), x.a(3), f, x.a(5)); say!("texture {}×{} {} levels usage {:x} format {f:x}", x.a(0), x.a(1), x.a(2), x.a(3)); x.p(p, t); 0 }
        "CreateVolumeTexture" => { let t = d.texture(x, I_DVOLUMETEXTURE8, x.a(0), x.a(1), x.a(2), x.a(3), x.a(4), x.a(5), x.a(6)); once("volume texture".into()); x.p(x.a(7), t); 0 }
        "CreateCubeTexture" => { let t = d.texture(x, I_DCUBETEXTURE8, x.a(0), x.a(0), 1, x.a(1), x.a(2), x.a(3), x.a(4)); once("cube texture".into()); x.p(x.a(5), t); 0 }
        "CreateVertexBuffer" | "CreateIndexBuffer" => { let k = if n == "CreateVertexBuffer" { I_DVERTEXBUFFER8 } else { I_DINDEXBUFFER8 }; let (len, usage, fmt, pool, p) = (x.a(0), x.a(1), x.a(2), x.a(3), x.a(4)); say!("{n} {len} usage {usage:x} format {fmt:x} pool {pool}"); let mem = w().heap.get(len + 16, true); let id = d.id(); let at = com::new(x.m, k, id); d.buf.insert(id, Buf { at, mem, len, usage, fmt, pool, gl: 0, dirty: (0, len), version: 0 }); x.p(p, at); 0 }
        "CreateRenderTarget" => { let s = d.surface(x, Where::Image, x.a(0), x.a(1), x.a(2), 1); once("extra render target".into()); x.p(x.a(5), s); 0 }
        "CreateDepthStencilSurface" => { let s = d.surface(x, Where::OwnDepth, x.a(0), x.a(1), x.a(2), 2); say!("depth surface {}×{}", x.a(0), x.a(1)); x.p(x.a(4), s); 0 }
        "CreateImageSurface" => { let s = d.surface(x, Where::Image, x.a(0), x.a(1), x.a(2), 0); say!("image surface {}×{} {}", x.a(0), x.a(1), x.a(2)); x.p(x.a(3), s); 0 }
        "GetBackBuffer" => give(x, x.a(2), d.back), "GetRenderTarget" => give(x, x.a(0), d.target), "GetDepthStencilSurface" => give(x, x.a(0), d.zbuf),
        "SetRenderTarget" => { d.changed = 1; let old = (d.target, d.zbuf); if x.a(0) != 0 { com::add(x.a(0)) } if x.a(1) != 0 { com::add(x.a(1)) }
            if x.a(0) != 0 { d.target = x.a(0); let s = &d.surf[&id_of(x, d.target)]; d.s.view = [0., 0., s.w as f32, s.h as f32, 0., 1.] } d.zbuf = x.a(1); if x.a(0) != 0 { com::release(old.0); } if old.1 != 0 { com::release(old.1); } 0 }
        "GetFrontBuffer" => { let i = id_of(x, x.a(0)); let (mem, p) = d.surf_mem(i); let s = &d.surf[&i]; let (a, b, f) = (s.w, s.h, s.fmt); gpu::read_back(d, x.bytes(mem, p * b), a, b, f); 0 }
        "CopyRects" => { let (a, b) = (id_of(x, x.a(0)), id_of(x, x.a(3))); let n = x.a(2); let mut v = vec![]; for k in 0..n { let r = x.a(1) + 16 * k; let p = x.a(4) + 8 * k; v.push(([x.r(r), x.r(r + 4), x.r(r + 8), x.r(r + 12)], if x.a(4) != 0 { [x.r(p), x.r(p + 4)] } else { [x.r(r), x.r(r + 4)] })) } if n == 0 { let s = &d.surf[&a]; v.push(([0, 0, s.w, s.h], [0, 0])) } copy(x, d, a, b, &v) }
        "UpdateTexture" => { d.changed = 1; let (a, b) = (id_of(x, x.a(0)), id_of(x, x.a(1))); let n = d.tex[&a].sub.len().min(d.tex[&b].sub.len()); for l in 0..n as u32 { let (p, q) = (d.level(a, l), d.level(b, l)); let s = d.tex[&b].sub[l as usize].size; let v = x.bytes(p, s).to_vec(); x.bytes(q, s).copy_from_slice(&v); let t = d.tex.get_mut(&b).unwrap(); t.sub[l as usize].dirty = true; t.dirty = true; d.changed = 1 } 0 }
        "CreateVertexShader" => { let (mut p, f) = (x.a(0), x.a(1)); let mut decl = vec![]; loop { let v = x.r(p); decl.push(v); p += 4; if v == 0xffff_ffff { break } if v >> 29 == 4 { for _ in 0..(v >> 25 & 15) * 4 { decl.push(x.r(p)); p += 4 } } } let code = if f == 0 { vec![] } else { tokens(x, f) }; let id = d.id() << 8 | 0x8000_0001; eprintln!("vertex program {id:x}: {} words, declaration {decl:x?}", code.len()); d.shaders.insert(id, Shader { decl, code, fvf: 0 }); x.p(x.a(2), id); 0 }
        "CreatePixelShader" => { let code = tokens(x, x.a(0)); let id = d.id() << 8 | 0x8000_0002; eprintln!("pixel program {id:x}: {code:x?}"); d.shaders.insert(id, Shader { decl: vec![], code, fvf: 0 }); x.p(x.a(1), id); 0 }
        "DeleteVertexShader" | "DeletePixelShader" => { d.shaders.remove(&x.a(0)); 0 }
        "GetDeviceCaps" => { caps(x, x.a(0)); 0 }
        "GetDisplayMode" => { let p = x.a(0); for (k, v) in [d.width, d.height, 60, 22].into_iter().enumerate() { x.p(p + 4 * k as u32, v) } 0 }
        "GetDirect3D" => give(x, x.a(0), d.d3d), "GetAvailableTextureMem" => 128 << 20,
        "Reset" => { d.changed = 1; d.setup(x, x.a(0)); 0 }
        "SetGammaRamp" => { if std::env::var("GAMMA").is_ok() { unsafe { let mut t = String::new(); let mut a = x.c.esp & !3; let e = a + 400; while a < e { let v = l32(x.m, a); if (0x401000..0x5f5000).contains(&v) && l8(x.m, v.wrapping_sub(5)) == 0xe8 { t += &format!(" {v:x}") } a += 4 } eprintln!("[{}] gamma top {} from{t}", w().frame, l16(x.m, x.a(1) + 510)) } } d.gamma = x.bytes(x.a(1), 1536).to_vec(); d.gpu.gamma(&d.gamma); 0 } "GetGammaRamp" => { let g = d.gamma.clone(); x.bytes(x.a(0), 1536).copy_from_slice(&g); 0 }
        "BeginStateBlock" => { once("state blocks being recorded".into()); let i = d.id(); d.blocks.insert(i, Box::new(d.s.clone())); 0 }
        "CreateStateBlock" => { let i = d.id(); d.blocks.insert(i, Box::new(d.s.clone())); x.p(x.a(1), i); 0 } "CaptureStateBlock" => { d.changed = 1; d.blocks.insert(x.a(0), Box::new(d.s.clone())); 0 } "ApplyStateBlock" => { if let Some(s) = d.blocks.get(&x.a(0)) { d.s = (**s).clone(); d.changed = 1 } 0 } "DeleteStateBlock" => { d.blocks.remove(&x.a(0)); 0 }
        "GetRasterStatus" => { x.p(x.a(0), 1); x.p(x.a(0) + 4, 0); 0 }
        "GetInfo" => 1,
        _ => { once(format!("device {n}")); 0 }
    }
}
fn tokens(x: &X, mut p: u32) -> Vec<u32> { let mut v = vec![]; loop { let t = x.r(p); v.push(t); if t == 0xffff { return v } p += 4; if t & 0xffff == 0xfffe { for _ in 0..t >> 16 { v.push(x.r(p)); p += 4 } } } }
fn copy(x: &mut X, d: &mut D3d, a: u32, b: u32, r: &[([u32; 4], [u32; 2])]) -> u32 {
    let (sp, dp) = (d.surf[&a].place, d.surf[&b].place); let gpu_side = |d: &D3d, p: Where| match p { Where::Back => true, Where::Tex(t, _) => d.tex[&t].usage & 1 != 0, _ => false };
    if gpu_side(d, sp) && gpu_side(d, dp) { gpu::copy(d, a, b, r); return 0 }
    if gpu_side(d, sp) { let (mem, p) = d.surf_mem(b); let s = &d.surf[&b]; let (wi, h, f) = (s.w, s.h, s.fmt); gpu::read_surface(d, a, x.bytes(mem, p * h), wi, h, f); if let Where::Tex(t, l) = dp { let t = d.tex.get_mut(&t).unwrap(); t.sub[l as usize].dirty = true; t.dirty = true; d.changed = 1 } return 0 }
    if gpu_side(d, dp) { once(format!("copy from memory to the graphics side {dp:?}")); return 0 }
    let (p, sp_) = d.surf_mem(a); let (q, dp_) = d.surf_mem(b); let f = d.surf[&a].fmt; let g = d.surf[&b].fmt; if f != g { once(format!("copy between formats {f} and {g}")) }
    for (r, t) in r { let (y, z, n, rows) = if dxt(f) { let k = if f >> 24 == 0x31 { 8 } else { 16 }; (r[1] / 4 * sp_ + r[0] / 4 * k, t[1] / 4 * dp_ + t[0] / 4 * k, (r[2] - r[0]).div_ceil(4) * k, (r[3] - r[1]).div_ceil(4)) } else { let k = measure(f, 1024, 1).0 / 1024; (r[1] * sp_ + r[0] * k, t[1] * dp_ + t[0] * k, (r[2] - r[0]) * k, r[3] - r[1]) }; for i in 0..rows { let v = x.bytes(p + y + i * sp_, n).to_vec(); x.bytes(q + z + i * dp_, n).copy_from_slice(&v) } }
    if let Where::Tex(t, l) = dp { let t = d.tex.get_mut(&t).unwrap(); t.sub[l as usize].dirty = true; t.dirty = true; d.changed = 1 } 0
}

/// tests: PEEK=pointer:first:last:every shows what changes among the numbers there
fn peek(x: &mut X) {
    static mut OLD: Vec<u32> = Vec::new();
    let Ok(t) = std::env::var("PEEK") else { return }; let v: Vec<u32> = t.split(':').map(|v| u32::from_str_radix(v, 16).unwrap()).collect();
    if w().frame % v[3] != 0 { return } let p = x.r(v[0]); if p < 0x10000 { return }
    let new: Vec<u32> = (v[1]..v[2]).step_by(4).map(|o| x.r(p + o)).collect(); let mut t = String::new();
    #[allow(static_mut_refs)] unsafe { for (i, (a, b)) in OLD.iter().zip(&new).enumerate() { if a != b { let (f, g) = (f32::from_bits(*a), f32::from_bits(*b)); if f.abs() < 1e6 && g.abs() < 1e6 && (f.abs() > 1e-5 || g.abs() > 1e-5) { t += &format!(" {:x}:{f:.3}→{g:.3}", v[1] + 4 * i as u32) } } } OLD = new; }
    eprintln!("[{}] peek {p:x}{t}", w().frame);
}
