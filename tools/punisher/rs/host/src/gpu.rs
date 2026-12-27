//! Drawing: the game's Direct3D states and calls carried out with OpenGL ES 3.
use crate::{d3d::*, gl::Gl, shade::*, *};
use std::ffi::{c_void, CString};
#[derive(Default, Clone)] pub struct TexGl { pub name: u32, pub target: bool, stamp: u32 }
struct Program { id: u32, last: Vec<f32>, lastc: Vec<f32>, lastp: Vec<f32>, lastb: Vec<f32>, lastw: Vec<f32>, u: i32, b: i32, vc: i32, pc: i32, w: i32, used: usize }
#[derive(Default)] pub struct Gpu {
    pub gl: Option<Gl>, pub draws: u32, pub programs: HashMap<Key, usize>, list: Vec<Program>, now: usize, back: u32, depth: u32, w: u32, h: u32, fbo: HashMap<(u32, u32, u32), u32>, zbufs: HashMap<u32, u32>, pub bound: u32, tw: u32, th: u32, samplers: HashMap<[u32; 6], u32>, on: [u32; 8], onsam: [u32; 8],
    ring: [(u32, usize); 2], attrs: u32, arr: Option<(u32, u32, u32, u32)>, elem: u32, cache: Vec<u32>, s3tc: bool, aniso: bool, pub scale: f32, /** the player's own brightness, 1 as the game has it */ pub bright: f32, /** how much wider than the game's 4:3 the picture is */ pub wide: f32, /** this picture is a view into the world: across the whole width; else the game's own shape in the middle */ pub world: bool, screen: bool, blit: u32, ramp: u32, gamma_on: bool, temp: u32, last_key: Option<(Vec<u32>, usize)>, pub trace: bool, pub mute: bool, join: Vec<u16>, pub cut: bool, joined: (u32, u32, u32), pub calls: u32, pub shots: Vec<String>, line: String, pub triangles: u32,
}
pub enum Source { Plain { start: u32 }, Index { min: u32, count: u32, start: u32 }, Given { mem: u32, stride: u32 }, GivenIndex { min: u32, count: u32, index: u32, wide: bool, mem: u32, stride: u32 } }
pub fn times(a: &[f32; 16], b: &[f32; 16]) -> [f32; 16] { let mut r = [0.; 16]; for i in 0..4 { for j in 0..4 { r[4 * i + j] = a[4 * i] * b[j] + a[4 * i + 1] * b[4 + j] + a[4 * i + 2] * b[8 + j] + a[4 * i + 3] * b[12 + j] } } r }
fn turn(m: &[f32; 16]) -> [f32; 16] { let mut r = [0.; 16]; for i in 0..4 { for j in 0..4 { r[4 * i + j] = m[4 * j + i] } } r }
const RING: usize = 8 << 20;
fn rgba(c: u32) -> [f32; 4] { [(c >> 16 & 255) as f32 / 255., (c >> 8 & 255) as f32 / 255., (c & 255) as f32 / 255., (c >> 24) as f32 / 255.] }
impl Gpu {
    pub unsafe fn start(&mut self, gl: Gl) { (gl.Enable)(0x8d69);
        self.gl = Some(gl); let mut v = [0u32; 1]; let mut va = 0; (gl.GenVertexArrays)(1, &mut va); (gl.BindVertexArray)(va);
        let e = (gl.GetString)(0x1f03); let e = if e.is_null() { String::new() } else { std::ffi::CStr::from_ptr(e as _).to_string_lossy().to_string() }; self.s3tc = std::env::var("PLAIN").is_err() && (e.contains("texture_compression_s3tc") || e.contains("texture_compression_dxt1") && e.contains("dxt5")); self.aniso = e.contains("filter_anisotropic");
        let r = (gl.GetString)(0x1f01); if !r.is_null() { eprintln!("drawing with {:?}, s3tc {}", std::ffi::CStr::from_ptr(r as _), self.s3tc) }
        for k in 0..2 { (gl.GenBuffers)(1, v.as_mut_ptr()); self.ring[k].0 = v[0]; let t = [0x8892, 0x8893][k]; (gl.BindBuffer)(t, v[0]); (gl.BufferData)(t, RING as isize, std::ptr::null(), 0x88e0) }
        if self.scale == 0. { self.scale = 1. } if self.bright == 0. { self.bright = 1. } if self.wide < 1. { self.wide = 1. } (gl.PixelStorei)(0xcf5, 1); (gl.PixelStorei)(0xd05, 1); self.size(self.w.max(16), self.h.max(16));
    }
    unsafe fn storage(gl: &Gl, w: u32, h: u32) -> u32 { let mut t = 0; (gl.GenTextures)(1, &mut t); (gl.ActiveTexture)(0x84c0); (gl.BindTexture)(0xde1, t); (gl.TexStorage2D)(0xde1, 1, 0x8058, w as i32, h as i32); for (k, v) in [(0x2801, 0x2601), (0x2800, 0x2601), (0x2802, 0x812f), (0x2803, 0x812f)] { (gl.TexParameteri)(0xde1, k, v) } t }
    pub fn size(&mut self, w: u32, h: u32) { self.flush(); self.w = w; self.h = h; let Some(gl) = self.gl else { return }; unsafe {
        for f in self.fbo.values() { (gl.DeleteFramebuffers)(1, f) } self.fbo.clear(); for z in self.zbufs.values() { (gl.DeleteRenderbuffers)(1, z) } self.zbufs.clear(); if self.back != 0 { (gl.DeleteTextures)(1, &self.back) }
        let (a, b) = self.real(w, h); self.back = Self::storage(&gl, a, b); self.on = [0; 8]; self.depth = 0; self.bound = u32::MAX; self.bind(0, 1, 0, w, h); (gl.ClearColor)(0., 0., 0., 1.); (gl.Clear)(0x4000);
    } }
    /// the game's own measure times how finely we draw
    pub fn real(&self, w: u32, h: u32) -> (u32, u32) { ((w as f32 * self.scale * self.wide.max(1.)).round() as u32, (h as f32 * self.scale).round() as u32) }
    /// from the game's measure to ours on what is drawn on now: x = k·x + o, y = l·y
    fn map(&self) -> (f32, f32, f32) { if self.tw != self.w || self.th != self.h { return (1., 0., 1.) } let wide = self.wide.max(1.); if self.screen && !self.world { (self.scale, ((self.w as f32 * self.scale * wide).round() - self.w as f32 * self.scale) / 2., self.scale) } else { (self.scale * wide, 0., self.scale) } }
    /// colour (0 the screen, or a texture), depth surface (0 none), level
    unsafe fn bind(&mut self, color: u32, z: u32, level: u32, w: u32, h: u32) {
        let gl = self.gl.unwrap(); let key = (color, z, level);
        let f = if let Some(f) = self.fbo.get(&key) { *f } else {
            let mut f = 0; (gl.GenFramebuffers)(1, &mut f); (gl.BindFramebuffer)(0x8d40, f); (gl.FramebufferTexture2D)(0x8d40, 0x8ce0, 0xde1, if color == 0 { self.back } else { color }, level as i32);
            if z != 0 { let r = if let Some(r) = self.zbufs.get(&z) { *r } else { let mut r = 0; (gl.GenRenderbuffers)(1, &mut r); (gl.BindRenderbuffer)(0x8d41, r); let (a, b) = if z == 1 { self.real(self.w, self.h) } else { let s = &crate::w().d3d.surf[&z]; self.real(s.w, s.h) }; (gl.RenderbufferStorage)(0x8d41, 0x88f0, a as i32, b as i32); self.zbufs.insert(z, r); r }; (gl.FramebufferRenderbuffer)(0x8d40, 0x821a, 0x8d41, r) }
            let e = (gl.CheckFramebufferStatus)(0x8d40); if e != 0x8cd5 { once(format!("target {key:?} is not complete: {e:x}")) } self.fbo.insert(key, f); f
        };
        if f != self.bound { (gl.BindFramebuffer)(0x8d40, f); self.bound = f } self.tw = w; self.th = h; self.screen = color == 0;
    }
    pub fn drop_tex(&mut self, t: &TexGl) { self.flush(); let Some(gl) = self.gl else { return }; if t.name != 0 { unsafe { let n = t.name; let dead: Vec<_> = self.fbo.iter().filter(|(k, _)| k.0 == n).map(|(k, v)| (*k, *v)).collect(); for (k, v) in dead { (gl.DeleteFramebuffers)(1, &v); self.fbo.remove(&k); if self.bound == v { self.bound = u32::MAX } } (gl.DeleteTextures)(1, &n); for o in self.on.iter_mut() { if *o == n { *o = 0 } } } } }
    pub fn drop_buf(&mut self, b: u32) { self.flush(); let Some(gl) = self.gl else { return }; if b != 0 { unsafe { (gl.DeleteBuffers)(1, &b) } self.arr = None; self.elem = 0 } }
    pub fn gamma(&mut self, g: &[u8]) { let Some(gl) = self.gl else { return }; let mut p = vec![0u8; 1024]; let mut on = false; for i in 0..256 { for c in 0..3 { let v = u16::from_le_bytes([g[512 * c + 2 * i], g[512 * c + 2 * i + 1]]) >> 8; p[4 * i + c] = v as u8; if (v as i32 - i as i32).abs() > 1 { on = true } } p[4 * i + 3] = 255 } self.gamma_on = on; unsafe { if self.ramp == 0 { self.ramp = Self::storage(&gl, 256, 1) } (gl.ActiveTexture)(0x84c0); (gl.BindTexture)(0xde1, self.ramp); self.on[0] = 0; (gl.TexSubImage2D)(0xde1, 0, 0, 0, 256, 1, 0x1908, 0x1401, p.as_ptr() as _) } }
    unsafe fn compile(gl: &Gl, v: &str, f: &str) -> u32 {
        let p = (gl.CreateProgram)(); for (k, t) in [(0x8b31, v), (0x8b30, f)] { let s = (gl.CreateShader)(k); let c = CString::new(t).unwrap(); let q = c.as_ptr(); (gl.ShaderSource)(s, 1, &q, std::ptr::null()); (gl.CompileShader)(s); let mut ok = 0; (gl.GetShaderiv)(s, 0x8b81, &mut ok); if ok == 0 { let mut b = vec![0u8; 4000]; let mut n = 0; (gl.GetShaderInfoLog)(s, 4000, &mut n, b.as_mut_ptr() as _); eprintln!("SHADER: {}\n{t}", String::from_utf8_lossy(&b[..n.max(0) as usize])) } (gl.AttachShader)(p, s); (gl.DeleteShader)(s) }
        (gl.LinkProgram)(p); let mut ok = 0; (gl.GetProgramiv)(p, 0x8b82, &mut ok); if ok == 0 { let mut b = vec![0u8; 4000]; let mut n = 0; (gl.GetProgramInfoLog)(p, 4000, &mut n, b.as_mut_ptr() as _); eprintln!("LINK: {}", String::from_utf8_lossy(&b[..n.max(0) as usize])) } p
    }
    /// puts bytes where the graphics side can read them, gives their place
    unsafe fn stream(&mut self, k: usize, d: &[u8], align: usize) -> usize { let gl = self.gl.unwrap(); let t = [0x8892, 0x8893][k]; (gl.BindBuffer)(t, self.ring[k].0); if k == 1 { self.elem = self.ring[1].0 } let mut at = self.ring[k].1.div_ceil(align) * align; if at + d.len() > RING { (gl.BufferData)(t, RING.max(d.len()) as isize, std::ptr::null(), 0x88e0); at = 0 } let p = (gl.MapBufferRange)(t, at as isize, d.len().max(1) as isize, 0x2 | 0x4 | 0x20); if p.is_null() { (gl.BufferSubData)(t, at as isize, d.len() as isize, d.as_ptr() as _) } else { std::ptr::copy_nonoverlapping(d.as_ptr(), p as *mut u8, d.len()); (gl.UnmapBuffer)(t); } self.ring[k].1 = at + d.len(); at }
    unsafe fn cap(&mut self, slot: usize, c: u32, on: bool) { if self.cache[slot] != on as u32 { self.cache[slot] = on as u32; let gl = self.gl.unwrap(); if on { (gl.Enable)(c) } else { (gl.Disable)(c) } } }
    fn fresh(&mut self, slot: usize, v: u32) -> bool { if self.cache[slot] != v { self.cache[slot] = v; true } else { false } }
    /// draws with the same settings wait here and go out together, strips parted by 65535
    pub fn flush(&mut self) { if self.join.is_empty() { return } let Some(gl) = self.gl else { return }; unsafe { let v = std::mem::take(&mut self.join); let at = self.stream(1, std::slice::from_raw_parts(v.as_ptr() as *const u8, v.len() * 2), 4); (gl.DrawElements)([0, 0, 1, 3, 4, 5, 6][self.joined.0 as usize % 7], v.len() as i32, 0x1403, at as *const c_void); self.join = v; self.join.clear(); self.calls += 1 } }
    pub fn cached_off(&self) -> bool { self.cache.is_empty() }
    /// after somebody else has drawn
    pub fn forget(&mut self) { self.cache = vec![0xdead_beef; 64]; self.arr = None; self.attrs = 0; self.elem = 0; self.now = usize::MAX; self.on = [0; 8]; self.onsam = [0; 8]; self.bound = u32::MAX; self.last_key = None }
    /// the finished picture onto the window, as large as fits
    pub unsafe fn show(&mut self, x: i32, y: i32, wi: i32, h: i32) {
        let gl = self.gl.unwrap(); if self.blit == 0 { self.blit = Self::compile(&gl, &format!("{HEAD}out vec2 t;void main(){{vec2 p=vec2(float(gl_VertexID&1)*4.0-1.0,float(gl_VertexID>>1)*4.0-1.0);t=vec2(p.x*0.5+0.5,0.5-p.y*0.5);gl_Position=vec4(p,0.0,1.0);}}"), &format!("{HEAD}in vec2 t;out vec4 o;uniform sampler2D s;uniform sampler2D g;uniform vec4 k;void main(){{vec3 c=texture(s,t).rgb;if(k.x>0.5)c=vec3(texelFetch(g,ivec2(int(c.r*255.0+0.5),0),0).r,texelFetch(g,ivec2(int(c.g*255.0+0.5),0),0).g,texelFetch(g,ivec2(int(c.b*255.0+0.5),0),0).b);o=vec4(k.y==1.0?c:pow(c,vec3(k.y)),1.0);}}")) }
        (gl.BindFramebuffer)(0x8d40, 0); for c in [0xbe2, 0xb71, 0xb44, 0xb90, 0xc11, 0x8037] { (gl.Disable)(c) } (gl.ColorMask)(1, 1, 1, 1); (gl.ClearColor)(0., 0., 0., 1.); (gl.Clear)(0x4000); (gl.Viewport)(x, y, wi, h); (gl.UseProgram)(self.blit);
        for (k, t) in [(1, self.ramp), (0, self.back)] { (gl.ActiveTexture)(0x84c0 + k); (gl.BindTexture)(0xde1, t); (gl.BindSampler)(k, 0) } let u = |n: &str| { let c = CString::new(n).unwrap(); (gl.GetUniformLocation)(self.blit, c.as_ptr()) }; (gl.Uniform1i)(u("s"), 0); (gl.Uniform1i)(u("g"), 1); (gl.Uniform4fv)(u("k"), 1, [self.gamma_on as u32 as f32, 1. / self.bright.max(0.2), 0., 0.].as_ptr());
        for k in 0..16 { (gl.DisableVertexAttribArray)(k) } (gl.DrawArrays)(4, 0, 3); self.forget();
    }
    /// what is in the window, for tests
    pub unsafe fn window(&mut self, a: i32, b: i32) -> (u32, u32, Vec<u8>) { let gl = self.gl.unwrap(); (gl.BindFramebuffer)(0x8d40, 0); self.bound = u32::MAX; let mut v = vec![0; (a * b * 4) as usize]; (gl.ReadPixels)(0, 0, a, b, 0x1908, 0x1401, v.as_mut_ptr() as _); (a as u32, b as u32, v.chunks(a as usize * 4).rev().flatten().copied().collect()) }
    pub unsafe fn grab(&mut self) -> (u32, u32, Vec<u8>) { let gl = self.gl.unwrap(); let (a, b) = self.real(self.w, self.h); let z = 1; self.bind(0, z, 0, self.w, self.h); let mut v = vec![0; (a * b * 4) as usize]; (gl.ReadPixels)(0, 0, a as i32, b as i32, 0x1908, 0x1401, v.as_mut_ptr() as _); (a, b, v) }
}
fn unpack565(c: u32) -> [u32; 3] { let (r, g, b) = (c >> 11 & 31, c >> 5 & 63, c & 31); [r << 3 | r >> 2, g << 2 | g >> 4, b << 3 | b >> 2] }
/// how much memory all textures take, as the game has them and as they are kept without the extension
pub fn weight(d: &D3d) -> (usize, usize) { let (mut a, mut b) = (0, 0); for t in d.tex.values() { if t.gl.name == 0 { continue } for l in &t.sub { let n = (l.w * l.h) as usize; a += l.size as usize; b += if dxt(t.fmt) { if t.fmt >> 24 & 15 == 1 { 2 * n } else { 4 * n } } else { l.size as usize } } } (a >> 20, b >> 20) }
/// DXT blocks to plain dots
pub fn unblock(d: &[u8], w: u32, h: u32, f: u32) -> Vec<u8> {
    let k = f >> 24 & 15; let size = if k == 1 { 8 } else { 16 }; let mut o = vec![0u8; (w * h * 4) as usize];
    for by in 0..h.div_ceil(4) { for bx in 0..w.div_ceil(4) {
        let p = ((by * w.div_ceil(4) + bx) * size) as usize; let b = &d[p..p + size as usize]; let c = &b[size as usize - 8..]; let (c0, c1) = (u16::from_le_bytes([c[0], c[1]]) as u32, u16::from_le_bytes([c[2], c[3]]) as u32); let (a, e) = (unpack565(c0), unpack565(c1));
        let mut pal = [[0u32; 4]; 4]; for i in 0..3 { pal[0][i] = a[i]; pal[1][i] = e[i]; if c0 > c1 || k != 1 { pal[2][i] = (2 * a[i] + e[i]) / 3; pal[3][i] = (a[i] + 2 * e[i]) / 3 } else { pal[2][i] = (a[i] + e[i]) / 2 } } for q in pal.iter_mut() { q[3] = 255 } if k == 1 && c0 <= c1 { pal[3][3] = 0 }
        let bits = u32::from_le_bytes(c[4..8].try_into().unwrap()); let al = u64::from_le_bytes(b[..8].try_into().unwrap()); let (a0, a1) = (al as u32 & 255, al as u32 >> 8 & 255);
        for y in 0..4 { for x in 0..4 { let (px, py) = (bx * 4 + x, by * 4 + y); if px >= w || py >= h { continue } let i = y * 4 + x; let q = pal[(bits >> (2 * i) & 3) as usize]; let alpha = match k { 1 => q[3], 2 | 3 => { let v = (al >> (4 * i) & 15) as u32; v * 17 } _ => { let v = (al >> (16 + 3 * i) & 7) as u32; match v { 0 => a0, 1 => a1, _ if a0 > a1 => ((8 - v) * a0 + (v - 1) * a1) / 7, 6 => 0, 7 => 255, _ => ((6 - v) * a0 + (v - 1) * a1) / 5 } } }; let t = ((py * w + px) * 4) as usize; o[t] = q[0] as u8; o[t + 1] = q[1] as u8; o[t + 2] = q[2] as u8; o[t + 3] = alpha as u8 } }
    } } o
}
/// draws finer or coarser from now on; pictures of the screen that the game keeps are carried over
pub fn finer(d: &mut D3d, k: f32) { let g = &mut d.gpu; g.flush(); let Some(gl) = g.gl else { return }; unsafe {
    let from = g.real(g.w, g.h); g.scale = k; let to = g.real(g.w, g.h); if from == to { return } let mut f = [0u32; 2]; (gl.GenFramebuffers)(2, f.as_mut_ptr()); (gl.Disable)(0xc11); (gl.ColorMask)(1, 1, 1, 1);
    let carry = |old: u32| { let n = Gpu::storage(&gl, to.0, to.1); for (t, f, n) in [(0x8ca8, f[0], old), (0x8ca9, f[1], n)] { (gl.BindFramebuffer)(t, f); (gl.FramebufferTexture2D)(t, 0x8ce0, 0xde1, n, 0) } (gl.BlitFramebuffer)(0, 0, from.0 as i32, from.1 as i32, 0, 0, to.0 as i32, to.1 as i32, 0x4000, 0x2601); (gl.DeleteTextures)(1, &old); n };
    if g.back != 0 { g.back = carry(g.back) }
    for t in d.tex.values_mut() { if t.usage & 1 != 0 && t.gl.name != 0 && t.kind == iface::I_DTEXTURE8 && t.sub[0].w == g.w && t.sub[0].h == g.h { t.gl.name = carry(t.gl.name); if matches!(t.fmt, 22 | 23) { (gl.ActiveTexture)(0x84c0); (gl.BindTexture)(0xde1, t.gl.name); (gl.TexParameteri)(0xde1, 0x8e45, 1) } } }
    (gl.DeleteFramebuffers)(2, f.as_ptr()); for f in g.fbo.values() { (gl.DeleteFramebuffers)(1, f) } g.fbo.clear(); for z in g.zbufs.values() { (gl.DeleteRenderbuffers)(1, z) } g.zbufs.clear(); g.forget(); d.changed = 1 } }
/// brings a texture up to date and gives its name; 0 if there is none
unsafe fn ready(d: &mut D3d, m: *mut u8, id: u32) -> u32 {
    let gl = d.gpu.gl.unwrap(); let Some(t) = d.tex.get_mut(&id) else { return 0 }; if t.gl.name != 0 && !t.dirty { return t.gl.name }
    let target = t.usage & 1 != 0; let (tt, face0) = if t.faces == 6 { (0x8513, 0x8515) } else { (0xde1, 0xde1) }; if t.kind == iface::I_DVOLUMETEXTURE8 { return 0 }
    if target { if t.gl.name == 0 { let (a, b) = if t.sub[0].w == d.gpu.w && t.sub[0].h == d.gpu.h { d.gpu.real(d.gpu.w, d.gpu.h) } else { (t.sub[0].w, t.sub[0].h) }; let n = Gpu::storage(&gl, a, b); t.gl.name = n; t.gl.target = true; d.gpu.on[0] = 0; if matches!(t.fmt, 22 | 23) { (gl.TexParameteri)(0xde1, 0x8e45, 1) } } t.dirty = false; return t.gl.name }
    let new = t.gl.name == 0; if new { (gl.GenTextures)(1, &mut t.gl.name) } (gl.ActiveTexture)(0x84c0); (gl.BindTexture)(tt, t.gl.name); d.gpu.on[0] = 0;
    if new { (gl.TexParameteri)(tt, 0x813d, t.levels as i32 - 1); let sw: Option<[i32; 4]> = match t.fmt { 21 => Some([0x1905, 0x1904, 0x1903, 0x1906]), 22 => Some([0x1905, 0x1904, 0x1903, 1]), 28 => Some([0, 0, 0, 0x1903]), 50 => Some([0x1903, 0x1903, 0x1903, 1]), 51 => Some([0x1903, 0x1903, 0x1903, 0x1904]), 60 => Some([0x1903, 0x1904, 0, 1]), 24 => Some([0x1903, 0x1904, 0x1905, 1]), _ => None }; if let Some(s) = sw { for k in 0..4 { (gl.TexParameteri)(tt, 0x8e42 + k, s[k as usize]) } } }
    for (i, l) in t.sub.iter_mut().enumerate() {
        if !new && !l.dirty { continue } l.dirty = false; let (face, lev) = (i as u32 / t.levels, (i as u32 % t.levels) as i32); let at = if t.faces == 6 { face0 + face } else { face0 };
        let data: &[u8] = if l.mem == 0 { &[] } else { bytes(m, l.mem, l.size) }; let (wi, h) = (l.w as i32, l.h as i32); let up = |inner: u32, fmt: u32, kind: u32, p: &[u8]| { if new { (gl.TexImage2D)(at, lev, inner as i32, wi, h, 0, fmt, kind, if p.is_empty() { std::ptr::null() } else { p.as_ptr() as _ }) } else { (gl.TexSubImage2D)(at, lev, 0, 0, wi, h, fmt, kind, p.as_ptr() as _) } };
        let tight = |n: u32| -> Vec<u8> { let p = measure(t.fmt, l.w, 1).0 as usize; if data.is_empty() { return vec![] } (0..l.h as usize).flat_map(|y| data[y * p..y * p + (n * l.w) as usize].iter().copied()).collect() };
        let words = |f: &dyn Fn(u16) -> u16| -> Vec<u8> { tight(2).chunks_exact(2).flat_map(|b| f(u16::from_le_bytes([b[0], b[1]])).to_le_bytes()).collect() };
        match t.fmt {
            f if dxt(f) => if d.gpu.s3tc { let g = match f >> 24 & 15 { 1 => 0x83f1, 2 | 3 => 0x83f2, _ => 0x83f3 }; let z; let p = if data.is_empty() { z = vec![0u8; l.size as usize]; &z[..] } else { data }; if new { (gl.CompressedTexImage2D)(at, lev, g, wi, h, 0, l.size as i32, p.as_ptr() as _) } else { (gl.CompressedTexSubImage2D)(at, lev, 0, 0, wi, h, g, l.size as i32, p.as_ptr() as _) } }
                else if data.is_empty() { if f >> 24 & 15 == 1 { up(0x8057, 0x1908, 0x8034, &[]) } else { up(0x8058, 0x1908, 0x1401, &[]) } } else { let p = unblock(data, l.w, l.h, f); if f >> 24 & 15 == 1 { let q: Vec<u8> = p.chunks_exact(4).flat_map(|c| ((c[0] as u16 >> 3) << 11 | (c[1] as u16 >> 3) << 6 | (c[2] as u16 >> 3) << 1 | c[3] as u16 >> 7).to_le_bytes()).collect(); up(0x8057, 0x1908, 0x8034, &q) } else { up(0x8058, 0x1908, 0x1401, &p) } },
            21 | 22 => up(0x8058, 0x1908, 0x1401, data), 23 => up(0x8d62, 0x1907, 0x8363, &tight(2)), 24 | 25 => up(0x8057, 0x1908, 0x8034, &words(&|v| v << 1 | v >> 15)), 26 => up(0x8056, 0x1908, 0x8033, &words(&|v| v << 4 | v >> 12)),
            28 | 50 => up(0x8229, 0x1903, 0x1401, &tight(1)), 51 => up(0x822b, 0x8227, 0x1401, &tight(2)), 60 => up(0x8f95, 0x8227, 0x1400, &tight(2)), f => { once(format!("texture format {f}")); up(0x8058, 0x1908, 0x1401, &[]) }
        }
    }
    t.dirty = false; t.gl.name
}
unsafe fn aim(d: &mut D3d) {
    let id = |a: u32| if a == 0 { 0 } else { l32(w().m, a + 4) }; let (t, z) = (id(d.target), id(d.zbuf)); let s = &d.surf[&t]; let (wi, h, place) = (s.w, s.h, s.place);
    let z = if z == 0 { 0 } else { match d.surf[&z].place { Where::Depth => 1, _ => z } }; let (c, l) = match place { Where::Tex(t, l) => (ready(d, w().m, t), l), Where::Back => (0, 0), _ => { once(format!("drawing onto {place:?}")); (0, 0) } };
    // a depth surface of another size than the picture cannot be used with it here
    d.gpu.bind(c, z, l, wi, h);
}

fn view(g: &mut Gpu, v: &[f32; 6]) { let gl = g.gl.unwrap(); let (k, o, l) = g.map(); let r = [(v[0] * k + o).round() as i32, (v[1] * l).round() as i32, (v[2] * k).round() as i32, (v[3] * l).round() as i32]; if g.fresh(0, r[0] as u32 | (r[1] as u32) << 16) | g.fresh(1, r[2] as u32 | (r[3] as u32) << 16) { unsafe { (gl.Viewport)(r[0], r[1], r[2], r[3]) } } if g.fresh(2, v[4].to_bits()) | g.fresh(3, v[5].to_bits()) { unsafe { (gl.DepthRangef)(v[4], v[5]) } } }
pub fn clear(d: &mut D3d, rects: &[[i32; 4]], flags: u32, color: u32, z: f32, st: u32) { d.gpu.flush(); d.changed = 1;
    if d.gpu.gl.is_none() { return } unsafe {
        let gl = d.gpu.gl.unwrap(); if d.gpu.cache.is_empty() { d.gpu.forget() } aim(d); let g = &mut d.gpu; let (k, o, l) = g.map(); if g.trace { g.line += &format!("clear {flags} {color:x} on {}\n", g.bound) }
        let v = d.s.view; let whole = [v[0] as i32, v[1] as i32, (v[0] + v[2]) as i32, (v[1] + v[3]) as i32]; let c = rgba(color); let mut b = 0; if flags & 1 != 0 { b |= 0x4000; (gl.ClearColor)(c[0], c[1], c[2], c[3]); (gl.ColorMask)(1, 1, 1, 1); g.cache[4] = 0xdead } if flags & 2 != 0 { b |= 0x100; (gl.ClearDepthf)(z); (gl.DepthMask)(1); g.cache[5] = 1 } if flags & 4 != 0 { b |= 0x400; (gl.ClearStencil)(st as i32); (gl.StencilMask)(255); g.cache[6] = 0xdead }
        let list: Vec<[i32; 4]> = if rects.is_empty() { vec![whole] } else { rects.iter().map(|r| [r[0].max(whole[0]), r[1].max(whole[1]), r[2].min(whole[2]), r[3].min(whole[3])]).collect() };
        for r in list { if r[2] <= r[0] || r[3] <= r[1] { continue } let all = r[0] == 0 && r[1] == 0 && r[2] as u32 >= g.tw && r[3] as u32 >= g.th; if all { (gl.Disable)(0xc11) } else { (gl.Enable)(0xc11); (gl.Scissor)((r[0] as f32 * k + o) as i32, (r[1] as f32 * l) as i32, ((r[2] - r[0]) as f32 * k).ceil() as i32, ((r[3] - r[1]) as f32 * l).ceil() as i32) } (gl.Clear)(b) } (gl.Disable)(0xc11);
    }
}
pub fn present(d: &mut D3d) { d.gpu.flush(); d.changed = 1; let g = &mut d.gpu;
    // menus stand in the middle: nothing of an older, broader picture may stay beside them
    if let (Some(gl), true) = (g.gl, g.wide > 1. && !g.world && !g.mute) { unsafe { if g.cache.is_empty() { g.forget() } let (a, b) = g.real(g.w, g.h); g.bind(0, 1, 0, g.w, g.h); let o = ((a as f32 - a as f32 / g.wide) / 2.).ceil() as i32 + 1; (gl.ColorMask)(1, 1, 1, 1); g.cache[4] = 0xdead; (gl.ClearColor)(0., 0., 0., 1.); (gl.Enable)(0xc11); for x in [0, a as i32 - o] { (gl.Scissor)(x, 0, o, b as i32); (gl.Clear)(0x4000) } (gl.Disable)(0xc11) } }
    if g.trace { g.shots.push(std::mem::take(&mut g.line)) } }
pub fn read_back(d: &mut D3d, b: &mut [u8], wi: u32, h: u32, f: u32) { let t = d.back; if t == 0 { return } let id = unsafe { l32(w().m, t + 4) }; read_surface(d, id, b, wi, h, f) }
pub fn read_surface(d: &mut D3d, a: u32, b: &mut [u8], wi: u32, h: u32, f: u32) { d.gpu.flush(); d.changed = 1;
    let Some(gl) = d.gpu.gl else { return }; unsafe {
        let (sw, sh, place) = { let s = &d.surf[&a]; (s.w, s.h, s.place) }; let (c, l) = match place { Where::Tex(t, l) => (ready(d, w().m, t), l), _ => (0, 0) }; d.gpu.bind(c, 0, l, sw, sh); let (rw, rh) = if sw == d.gpu.w && sh == d.gpu.h { d.gpu.real(sw, sh) } else { (sw, sh) }; let (kx, ox, ky) = d.gpu.map(); let mut v = vec![0u8; (rw * rh * 4) as usize]; (gl.ReadPixels)(0, 0, rw as i32, rh as i32, 0x1908, 0x1401, v.as_mut_ptr() as _);
        let p = measure(f, wi, h).0 as usize; for y in 0..h.min(sh) as usize { for x in 0..wi.min(sw) as usize { let q = (((y as f32 * ky) as usize).min(rh as usize - 1) * rw as usize + ((x as f32 * kx + ox) as usize).min(rw as usize - 1)) * 4; let (r, g, bl, al) = (v[q] as u32, v[q + 1] as u32, v[q + 2] as u32, v[q + 3] as u32); match f { 21 | 22 => b[y * p + 4 * x..y * p + 4 * x + 4].copy_from_slice(&(al << 24 | r << 16 | g << 8 | bl).to_le_bytes()), 23 => b[y * p + 2 * x..y * p + 2 * x + 2].copy_from_slice(&((r >> 3 << 11 | g >> 2 << 5 | bl >> 3) as u16).to_le_bytes()), 24 | 25 => b[y * p + 2 * x..y * p + 2 * x + 2].copy_from_slice(&((al >> 7 << 15 | r >> 3 << 10 | g >> 3 << 5 | bl >> 3) as u16).to_le_bytes()), _ => {} } } }
    }
}
pub fn copy(d: &mut D3d, a: u32, b: u32, r: &[([u32; 4], [u32; 2])]) { d.gpu.flush(); d.changed = 1;
    let Some(gl) = d.gpu.gl else { return }; unsafe {
        let mut go = |i: u32| { let (sw, sh, place) = { let s = &d.surf[&i]; (s.w, s.h, s.place) }; let (c, l) = match place { Where::Tex(t, l) => (ready(d, w().m, t), l), _ => (0, 0) }; d.gpu.bind(c, 0, l, sw, sh); let k = d.gpu.map(); (d.gpu.bound, k) };
        let (from, k) = go(a); let (to, j) = go(b); (gl.BindFramebuffer)(0x8ca8, from); (gl.BindFramebuffer)(0x8ca9, to); (gl.Disable)(0xc11); (gl.ColorMask)(1, 1, 1, 1); if d.gpu.cache.is_empty() { d.gpu.forget() } d.gpu.cache[4] = 0xdead;
        for (s, t) in r { let q = |v: u32, k: (f32, f32, f32)| (v as f32 * k.0 + k.1).round() as i32; let y = |v: u32, k: (f32, f32, f32)| (v as f32 * k.2).round() as i32; let (wi, h) = (s[2] - s[0], s[3] - s[1]); (gl.BlitFramebuffer)(q(s[0], k), y(s[1], k), q(s[2], k), y(s[3], k), q(t[0], j), y(t[1], j), q(t[0] + wi, j), y(t[1] + h, j), 0x4000, if (k.0, k.2) == (j.0, j.2) { 0x2600 } else { 0x2601 }) } d.gpu.bound = u32::MAX;
        if d.gpu.trace { d.gpu.line += &format!("copy {a} to {b} {r:?}\n") }
    }
}
unsafe fn attribute(gl: &Gl, r: u32, n: i32, kind: u32, stride: u32, at: usize) { let (t, norm) = match kind { 0 => (0x1406, 0), 1 => (0x1401, 1), 2 => (0x1401, 0), 3 => (0x1402, 0), _ => (0x1402, 1) }; (gl.VertexAttribPointer)(r, n, t, norm, stride as i32, at as *const c_void) }
/// what a Direct3D vertex program reads: (register, place, numbers, kind, D3D type) for every stream
fn declaration(v: &[u32]) -> Vec<(u32, u32, u32, i32, u32, u32)> { let mut r = vec![]; let (mut s, mut o) = (0, 0); for &t in v { match t >> 29 { 1 => { s = t & 15; o = 0 } 2 => { if t >> 28 & 1 != 0 { o += (t >> 16 & 15) * 4; continue } let k = t >> 16 & 15; let (n, kind, size) = [(1, 0, 4), (2, 0, 8), (3, 0, 12), (4, 0, 16), (4, 1, 4), (4, 2, 4), (2, 3, 4), (4, 3, 8)][k as usize & 7]; r.push((s, t & 31, o, n, kind, k)); o += size } _ => {} } } r }
pub fn draw(d: &mut D3d, m: *mut u8, kind: u32, src: Source, prims: u32) {
    d.gpu.draws += 1; d.gpu.triangles += prims; if d.gpu.gl.is_none() || prims == 0 || d.gpu.mute { return } unsafe {
        // plain indexed strips and lists from buffers that stay as they are can be joined
        let plain = if let Source::Index { start, .. } = &src { let (b, _) = d.s.index; match (d.buf.get(&d.s.stream[0].0), d.buf.get(&b)) { (Some(v), Some(i)) if (kind == 4 || kind == 5) && d.s.vs & 1 == 0 && v.usage & 0x200 == 0 && i.fmt != 102 => { let n = if kind == 4 { prims * 3 } else { prims + 2 }; if (start + n) * 2 <= i.len { Some((i.mem + start * 2, n)) } else { None } } _ => None } } else { None };
        if let Some((p, n)) = plain { if d.changed == 0 && !d.gpu.join.is_empty() && d.gpu.joined == (kind, d.s.index.0, d.s.index.1) && d.gpu.join.len() < 200_000 { if kind == 5 { d.gpu.join.push(0xffff) } let from = m.add(p as usize) as *const u16; let to = &mut d.gpu.join; to.reserve(n as usize); std::ptr::copy_nonoverlapping(from, to.as_mut_ptr().add(to.len()), n as usize); to.set_len(to.len() + n as usize); return } }
        d.gpu.flush(); d.changed = 0;
        let gl = d.gpu.gl.unwrap(); if d.gpu.cache.is_empty() { d.gpu.forget() } aim(d);
        let n = match kind { 1 => prims, 2 => prims * 2, 3 => prims + 1, 4 => prims * 3, _ => prims + 2 }; let mode = [0, 0, 1, 3, 4, 5, 6][kind as usize % 7];
        // ------------------------------------------------ textures
        let prog = d.s.vs & 1 != 0 && d.shaders.contains_key(&d.s.vs); let ps = if d.s.ps != 0 && d.shaders.contains_key(&d.s.ps) { d.s.ps } else { 0 }; let mut names = [(0u32, 0u8); 4]; let mut count = 0;
        for j in 0..4 { if ps == 0 { if d.s.tss[j][1] == 1 { break } count = j + 1 } let t = d.s.tex[j]; if t != 0 { let n = ready(d, m, t); if n != 0 { names[j] = (n, if d.tex[&t].faces == 6 { 2 } else { 1 }) } } }
        for j in 0..4 { let (n, k) = names[j]; if k == 0 { continue } let t = &d.s.tss[j];
            if d.gpu.on[j] != n { (gl.ActiveTexture)(0x84c0 + j as u32); (gl.BindTexture)(if k == 2 { 0x8513 } else { 0xde1 }, n); d.gpu.on[j] = n }
            let mips = d.tex[&d.s.tex[j]].levels > 1; let want = [t[13], t[14], t[16], t[17], if mips { t[18] } else { 0 }, if t[17] == 3 || t[16] == 3 { t[21] } else { 0 }]; let sam = if let Some(s) = d.gpu.samplers.get(&want) { *s } else { let mut s = 0; (gl.GenSamplers)(1, &mut s); let wrap = |v: u32| match v { 2 => 0x8370, 3 | 4 => 0x812f, _ => 0x2901 }; (gl.SamplerParameteri)(s, 0x2802, wrap(want[0])); (gl.SamplerParameteri)(s, 0x2803, wrap(want[1])); (gl.SamplerParameteri)(s, 0x2800, if want[2] < 2 { 0x2600 } else { 0x2601 }); let l = want[3] >= 2; (gl.SamplerParameteri)(s, 0x2801, match (l, want[4]) { (false, 0) => 0x2600, (true, 0) => 0x2601, (false, 1) => 0x2700, (true, 1) => 0x2701, (false, _) => 0x2702, _ => 0x2703 }); if d.gpu.aniso && want[5] > 1 { (gl.SamplerParameterf)(s, 0x84fe, want[5].min(8) as f32) } d.gpu.samplers.insert(want, s); s };
            if d.gpu.onsam[j] != sam { (gl.BindSampler)(j as u32, sam); d.gpu.onsam[j] = sam } }
        // ------------------------------------------------ program
        let s = &d.s; let rs = &s.rs; let fvf = if prog { 0 } else { s.vs }; let rhw = fvf & 0xe == 4; let lights: Vec<&Light> = s.lights.values().filter(|l| l.1).map(|l| &l.0).take(8).collect();
        let mut quick: Vec<u32> = Vec::with_capacity(96); quick.extend([s.vs, ps, rs[137], rs[29], rs[28], rs[35], rs[140], rs[48], rs[15], rs[25], rs[9], rs[143], rs[142], rs[141], rs[145], rs[146], rs[147], rs[148], rs[151], rs[156], rs[157], (kind == 1) as u32, count as u32]); for l in &lights { quick.push(l.v[0]) } for j in 0..count { let t = &s.tss[j]; quick.extend([t[1], t[2], t[3], t[4], t[5], t[6], t[11], t[24], t[26], t[27], t[28], (t[19] != 0) as u32]) } for j in 0..4 { quick.push(names[j].1 as u32) }
        let which = if let Some((q, k)) = &d.gpu.last_key { if *q == quick { Some(*k) } else { None } } else { None };
        let which = if let Some(k) = which { k } else {
            let lit = !prog && rs[137] != 0; let fogon = rs[28] != 0; let col = rs[141] != 0;
            let key = Key { vs: if prog { s.vs } else { 0 }, ps, fvf, stages: if ps != 0 { vec![] } else { (0..count).map(|j| { let t = &s.tss[j]; Stage { color: [t[1], t[2], t[3], t[26]], alpha: [t[4], t[5], t[6], t[27]], temp: t[28] == 5, coord: t[11] & 0xffff, gen: if prog { 0 } else { t[11] >> 16 }, ttf: if prog { t[24] & 0x100 } else { t[24] }, kind: names[j].1, bias: t[19] != 0 } }).collect() }, kinds: [names[0].1, names[1].1, names[2].1, names[3].1], lights: if lit { lights.iter().map(|l| l.v[0] as u8).collect() } else { vec![] }, lit, specular: rs[29] != 0, sources: if col { [rs[145], rs[147], rs[146], rs[148]] } else { [0; 4] }, normalize: rs[143] != 0, local: rs[142] != 0, fog: if fogon { rs[35] } else { 0 }, fogv: if fogon { if prog || rhw { 3 } else { rs[140] } } else { 0 }, ranged: rs[48] != 0, test: if rs[15] != 0 { rs[25] } else { 0 }, flat: rs[9] == 1, sprite: rs[156] != 0 && kind == 1, points: kind == 1, blend: if prog { 0 } else { (rs[151] & 3).min(3) }, oned: 0 };
            let k = if let Some(k) = d.gpu.programs.get(&key) { *k } else {
                let vs = if prog { let sh = &d.shaders[&s.vs]; let regs: Vec<_> = declaration(&sh.decl).iter().map(|r| (r.1, r.5)).collect(); program(&sh.code, &regs, &key) } else { vertex(&key) }; let fs = if ps != 0 { pixel(&d.shaders[&ps].code, &key) } else { fragment(&key) }; if std::env::var("PIX").is_ok() { eprintln!("SHADER {}\n{vs}\n----\n{fs}\nEND", d.gpu.list.len()) } let id = Gpu::compile(&gl, &vs, &fs); (gl.UseProgram)(id); let u = |n: &str| { let c = CString::new(n).unwrap(); (gl.GetUniformLocation)(id, c.as_ptr()) }; for j in 0..4 { let q = u(&format!("s{j}")); if q >= 0 { (gl.Uniform1i)(q, j) } }
                let used = (if key.lit { 36 + 6 * key.lights.len() } else { 36 }) * 4; let k = d.gpu.list.len(); d.gpu.list.push(Program { id, last: vec![], lastc: vec![], lastp: vec![], lastb: vec![], lastw: vec![], u: u("u"), b: u("b"), vc: u("vc"), pc: u("pc"), w: u("w"), used }); d.gpu.programs.insert(key.clone(), k); d.gpu.now = usize::MAX; if w().cfg.log { eprintln!("program {k}: {key:?}") } k
            };
            d.gpu.last_key = Some((quick, k)); k
        };
        if d.gpu.now != which { (gl.UseProgram)(d.gpu.list[which].id); d.gpu.now = which }
        // ------------------------------------------------ numbers for it
        let s = &d.s; let rs = &s.rs; let mut u = [0f32; 84 * 4]; let blend = if prog { 0 } else { (rs[151] & 3) as usize };
        if !prog && !rhw { let v = s.matrix(2); let p = s.matrix(3); let wv = times(&s.matrix(256), &v); u[..16].copy_from_slice(&turn(&if blend > 0 { p } else { times(&wv, &p) })); u[16..32].copy_from_slice(&turn(&wv)); if blend > 0 { let mut b = vec![0f32; 144]; for k in 0..blend { b[12 * k..12 * k + 12].copy_from_slice(&turn(&times(&s.matrix(257 + k as u32), &v))[..12]) } let q = &mut d.gpu.list[which]; if q.lastw != b && q.w >= 0 { (gl.Uniform4fv)(q.w, 12, b.as_ptr()); q.lastw = b } } }
        for j in 0..count { if s.tss[j][24] & 0xff != 0 { let mut m = s.matrix(16 + j as u32); if s.tss[j][11] >> 16 == 0 { /* two numbers come in as (u, v, 1) */ } if s.tss[j][24] & 0xff == 2 { m[2] = 0.; m[6] = 0.; m[10] = 0.; } u[32 + 16 * j..48 + 16 * j].copy_from_slice(&turn(&m)) } }
        for k in 0..4 { let from = [0, 4, 8, 12][k]; for i in 0..4 { u[96 + 4 * k + i] = f32::from_bits(s.material[from + i]) } } u[112] = f32::from_bits(s.material[16]); u[116..120].copy_from_slice(&rgba(rs[139]));
        let (tw, th) = (d.gpu.tw as f32, d.gpu.th as f32); let sc = d.gpu.map().2; let vp = s.view; let half = 0.5 / sc; let _ = half;
        u[120] = 2. / vp[2]; u[121] = 2. / vp[3]; u[122] = tw; u[123] = vp[3] * sc; let mut middle = false; let mut box_ = [0f32; 4]; if rhw { u[120] = 2. / tw; u[121] = 2. / th; if d.gpu.tw == d.gpu.w && d.gpu.th == d.gpu.h && d.gpu.world && d.gpu.wide > 1. && { let q = reach(d, m, &src, n); box_ = q; !(q[0] <= 1. && q[1] >= tw - 2.) } { middle = true; let k = d.gpu.wide; u[120] /= k; u[139] = 1. - 1. / k } }
        u[124] = f32::from_bits(rs[36]); u[125] = f32::from_bits(rs[37]); u[126] = f32::from_bits(rs[38]); u[127] = f32::from_bits(rs[158]); u[128..132].copy_from_slice(&rgba(rs[34])); u[132..136].copy_from_slice(&rgba(rs[60])); u[136] = (rs[24] & 255) as f32; u[137] = 1. / vp[2]; u[138] = 1. / vp[3];
        u[140] = f32::from_bits(rs[154]) * if rs[157] != 0 { 1. } else { sc }; u[141] = f32::from_bits(rs[159]); u[142] = f32::from_bits(rs[160]); u[143] = (rs[157] != 0) as u32 as f32;
        if !prog && rs[137] != 0 { let v = s.matrix(2); for (i, l) in s.lights.values().filter(|l| l.1).map(|l| &l.0).take(8).enumerate() { let g = |k: usize| f32::from_bits(l.v[k]); let b = (36 + 6 * i) * 4; for k in 0..3 { u[b + k] = g(1 + k); u[b + 4 + k] = g(5 + k); u[b + 8 + k] = g(9 + k); u[b + 12 + k] = g(13) * v[k] + g(14) * v[4 + k] + g(15) * v[8 + k] + v[12 + k]; u[b + 16 + k] = g(16) * v[k] + g(17) * v[4 + k] + g(18) * v[8 + k]; u[b + 20 + k] = g(21 + k) } let n = (u[b + 16] * u[b + 16] + u[b + 17] * u[b + 17] + u[b + 18] * u[b + 18]).sqrt().max(1e-9); for k in 0..3 { u[b + 16 + k] /= n } u[b + 3] = (g(24) / 2.).cos(); u[b + 7] = (g(25) / 2.).cos(); u[b + 15] = g(19); u[b + 19] = g(20) } }
        let mut bb = [0f32; 16]; for j in 0..4 { let t = &s.tss[j]; bb[4 * j] = f32::from_bits(t[7]); bb[4 * j + 1] = f32::from_bits(t[8]); bb[4 * j + 2] = if t[19] != 0 { f32::from_bits(t[19]) } else { f32::from_bits(t[10]) }; bb[4 * j + 3] = f32::from_bits(t[9]) }
        let q = &mut d.gpu.list[which]; if q.last.len() != q.used || q.last[..] != u[..q.used] { if q.u >= 0 { (gl.Uniform4fv)(q.u, (q.used / 4) as i32, u.as_ptr()) } q.last = u[..q.used].to_vec() } if q.b >= 0 && q.lastb != bb { (gl.Uniform4fv)(q.b, 4, bb.as_ptr()); q.lastb = bb.to_vec() }
        if q.vc >= 0 { let f: &[f32] = std::slice::from_raw_parts(s.vc.as_ptr() as _, 384); if q.lastc != f { (gl.Uniform4fv)(q.vc, 96, f.as_ptr()); q.lastc = f.to_vec() } } if q.pc >= 0 { let f: &[f32] = std::slice::from_raw_parts(s.pc.as_ptr() as _, 32); if q.lastp != f { (gl.Uniform4fv)(q.pc, 8, f.as_ptr()); q.lastp = f.to_vec() } }
        // ------------------------------------------------ states
        // a sight through a scope is made of quarters that end at the picture's edge: beyond it everything is dark
        if middle && box_[1] - box_[0] > 250. && box_[3] - box_[2] > 200. && (box_[0] <= 1. && box_[1] < 330. || box_[1] >= tw - 2. && box_[0] > 310.) && (box_[2] <= 1. || box_[3] >= th - 2.) {
            let g = &mut d.gpu; let (a, b) = g.real(g.w, g.h); let o = ((a as f32 - a as f32 / g.wide) / 2.).ceil() as i32; let k = b as f32 / th; let (y, e) = ((box_[2].max(0.) * k) as i32, (box_[3].min(th) * k).ceil() as i32);
            (gl.ColorMask)(1, 1, 1, 1); g.cache[4] = 0xdead; (gl.ClearColor)(0., 0., 0., 1.); (gl.Enable)(0xc11); (gl.Scissor)(if box_[0] <= 1. { 0 } else { a as i32 - o }, y, o, e - y); (gl.Clear)(0x4000); (gl.Disable)(0xc11)
        }
        let rs = d.s.rs; let vp = if rhw { [0., 0., tw, th, 0., 1.] } else { d.s.view }; let cut = d.s.view; let g = &mut d.gpu; view(g, &vp);
        // flat drawing in screen numbers is cut off at the viewport's edge: the game makes its bars that way
        if rhw && (cut[0] > 0. || cut[1] > 0. || cut[0] + cut[2] < tw || cut[1] + cut[3] < th) {
            let (mut k, mut o, l) = g.map(); if middle { k = g.scale; o = g.w as f32 * k * (g.wide - 1.) / 2. }
            let (x, y) = ((cut[0] * k + o).round() as i32, (cut[1] * l).round() as i32); (gl.Enable)(0xc11); (gl.Scissor)(x, y, ((cut[0] + cut[2]) * k + o).round() as i32 - x, ((cut[1] + cut[3]) * l).round() as i32 - y); g.cut = true
        } else if g.cut { (gl.Disable)(0xc11); g.cut = false }
        let c = rs[168] & 15; if g.fresh(4, c) { (gl.ColorMask)((c & 1) as u8, (c >> 1 & 1) as u8, (c >> 2 & 1) as u8, (c >> 3 & 1) as u8) }
        g.cap(7, 0xb71, rs[7] != 0); if g.fresh(5, (rs[14] != 0) as u32) { (gl.DepthMask)((rs[14] != 0) as u8) } if g.fresh(8, rs[23]) { (gl.DepthFunc)(0x200 + rs[23].clamp(1, 8) - 1) }
        g.cap(9, 0xbe2, rs[27] != 0); if rs[27] != 0 { let f = |v: u32| [1, 0, 1, 0x300, 0x301, 0x302, 0x303, 0x304, 0x305, 0x306, 0x307, 0x308, 0x302, 0x303][v as usize % 14]; let (a, b) = match rs[19] { 12 => (0x302, 0x303), 13 => (0x303, 0x302), a => (f(a), f(rs[20])) }; if g.fresh(10, a | b << 16) { (gl.BlendFunc)(a, b) } let e = [0x8006, 0x8006, 0x800a, 0x800b, 0x8007, 0x8008][rs[171] as usize % 6]; if g.fresh(11, e) { (gl.BlendEquation)(e) } }
        g.cap(12, 0xb44, rs[22] >= 2); if rs[22] >= 2 && g.fresh(13, rs[22]) { (gl.CullFace)(if rs[22] == 3 { 0x405 } else { 0x404 }) }
        g.cap(14, 0x8037, rs[47] != 0); if rs[47] != 0 && g.fresh(15, rs[47]) { let z = rs[47] as i32 as f32; (gl.PolygonOffset)(-z * 0.5, -z * 4.) }
        g.cap(16, 0xb90, rs[52] != 0); if rs[52] != 0 { if g.fresh(17, rs[56] | rs[57] << 8 | rs[58] << 16) { (gl.StencilFunc)(0x200 + rs[56].clamp(1, 8) - 1, rs[57] as i32, rs[58]) } let o = |v: u32| [0x1e00, 0x1e00, 0, 0x1e01, 0x1e02, 0x1e03, 0x150a, 0x8507, 0x8508][v as usize % 9]; if g.fresh(18, rs[53] | rs[54] << 8 | rs[55] << 16) { (gl.StencilOp)(o(rs[53]), o(rs[54]), o(rs[55])) } if g.fresh(6, rs[59]) { (gl.StencilMask)(rs[59]) } }
        if rs[8] != 3 { once(format!("fill mode {}", rs[8])) } if rs[152] != 0 { once("clip planes".into()) }
        // ------------------------------------------------ vertices
        let (first, verts, base) = match src { Source::Plain { start } => (start, n, 0), Source::Index { min, count, .. } => if plain.is_some() { (d.s.index.1, min + count, 0) } else { (min + d.s.index.1, count, d.s.index.1) }, Source::Given { .. } => (0, n, 0), Source::GivenIndex { min, count, .. } => (min, count, 0) };
        let mut shift = 0i64; // vertex numbers as drawn = numbers as given + shift
        if let Source::Given { mem, stride } | Source::GivenIndex { mem, stride, .. } = src {
            let data = bytes(m, mem + first * stride, verts * stride); let at = d.gpu.stream(0, data, stride.max(4) as usize); let (l, _) = layout(fvf); let sel = l.iter().fold(0, |a, e| a | 1 << e.0); enable(&gl, &mut d.gpu, sel); for (r, o, n, k) in l { attribute(&gl, r, n, k, stride, at + o as usize) } defaults(&gl, sel); d.gpu.arr = None; shift = -(first as i64);
        } else if prog {
            let dl = declaration(&d.shaders[&d.s.vs].decl); let sel = dl.iter().fold(0, |a, e| a | 1 << e.1); enable(&gl, &mut d.gpu, sel); d.gpu.arr = None; let mut places = [(0u32, 0usize); 16]; for st in 0..16 { if dl.iter().any(|e| e.0 == st as u32) { let (b, stride) = d.s.stream[st]; places[st] = vertices(d, m, b, stride, first, verts); } } shift = -(first as i64);
            for (st, r, o, n, k, _) in dl { let (name, at) = places[st as usize]; (gl.BindBuffer)(0x8892, name); attribute(&gl, r, n, k, d.s.stream[st as usize].1, at + o as usize) }
        } else {
            let (b, stride) = d.s.stream[0]; let (name, at) = vertices(d, m, b, stride, first, verts); shift = -(first as i64); let same = d.gpu.arr == Some((name, at as u32, stride, fvf)); if !same { let (l, _) = layout(fvf); let sel = l.iter().fold(0, |a, e| a | 1 << e.0); enable(&gl, &mut d.gpu, sel); (gl.BindBuffer)(0x8892, name); for (r, o, n, k) in l { attribute(&gl, r, n, k, stride, at + o as usize) } defaults(&gl, sel); d.gpu.arr = Some((name, at as u32, stride, fvf)) }
        }
        if d.gpu.trace { if let Some(n) = std::env::var("STOP").ok().and_then(|v| v.parse::<u32>().ok()) { if d.gpu.draws > n && d.gpu.bound != 1 && d.gpu.bound != 5 { return } } }
        if d.gpu.trace { let t = format!("draw {kind} ×{prims} prog {which} fvf {:x} ps {:x} tex {:?} on {} blend {}:{}:{}:{} z {}{} test {}:{} fog {} vb {} {}×{} cull {} cw {} fac {:x} lit {} view {:?} st {:?}\n", d.s.vs, d.s.ps, d.s.tex, d.gpu.bound, rs[27], rs[19], rs[20], rs[171], rs[7], rs[14], rs[15], rs[24], rs[28], d.s.stream[0].0, first, verts, rs[22], rs[168], rs[60], rs[137], d.s.view, d.s.tss[0][1..7].to_vec()); d.gpu.line += &t; if rs[137] != 0 { let l: Vec<String> = d.s.lights.iter().map(|(k, l)| format!("{k}:{} {:.2?}", l.1, l.0.v.iter().enumerate().map(|(i, v)| if i == 0 { *v as f32 } else { f32::from_bits(*v) }).collect::<Vec<_>>())).collect(); if let (Source::Index { min, .. } | Source::Plain { start: min }, Some(b)) = (&src, d.buf.get(&d.s.stream[0].0)) { let k = b.mem + (min + d.s.index.1) * d.s.stream[0].1; let v: Vec<f32> = (0..d.s.stream[0].1 / 4).map(|i| lf32(m, k + 4 * i)).collect(); d.gpu.line += &format!("  vertex {v:.3?} blend {} world {:.2?} {:.2?} view {:.2?}\n", rs[151], d.s.matrix(256), d.s.matrix(257), d.s.matrix(2)) } let mt: Vec<f32> = d.s.material.iter().map(|v| f32::from_bits(*v)).collect(); d.gpu.line += &format!("  light ambient {:x} sources {} {} {} {} v {} spec {} norm {} material {mt:.2?} {}\n", rs[139], rs[145], rs[146], rs[147], rs[148], rs[141], rs[29], rs[143], l.join(" ")) } }
        if let Some((p, n)) = plain { d.gpu.joined = (kind, d.s.index.0, d.s.index.1); let from = m.add(p as usize) as *const u16; let to = &mut d.gpu.join; to.reserve(n as usize); std::ptr::copy_nonoverlapping(from, to.as_mut_ptr(), n as usize); to.set_len(n as usize); if d.gpu.trace { d.gpu.flush(); d.changed = 1 } return }
        d.gpu.calls += 1; let pix = d.gpu.trace && std::env::var("PIX").is_ok();
        match src {
            Source::Plain { .. } | Source::Given { .. } => (gl.DrawArrays)(mode, 0, n as i32),
            Source::Index { min, start, .. } => { let (b, _) = d.s.index; let Some(i) = d.buf.get(&b) else { return }; let wide = i.fmt == 102; let z = if wide { 4 } else { 2 }; let _ = base; if start * z + n * z > i.len { once(format!("indices beyond the end {start}+{n} of {}", i.len / z)); return }
                // numbers count from the first vertex used
                let (name, at) = if min == 0 && i.usage & 0x200 == 0 { let nm = upload(&gl, &mut d.gpu, d.buf.get_mut(&b).unwrap(), m, 0x8893); (nm, (start * z) as usize) } else { let p = i.mem + start * z; let v: Vec<u8> = if wide { (0..n).flat_map(|k| (l32(m, p + 4 * k) - min).to_le_bytes()).collect() } else { (0..n).flat_map(|k| l16(m, p + 2 * k).wrapping_sub(min as u16).to_le_bytes()).collect() }; let at = d.gpu.stream(1, &v, 4); (d.gpu.ring[1].0, at) };
                if d.gpu.elem != name { (gl.BindBuffer)(0x8893, name); d.gpu.elem = name } (gl.DrawRangeElements)(mode, 0, verts.max(1) - 1, n as i32, if wide { 0x1405 } else { 0x1403 }, at as *const c_void) }
            Source::GivenIndex { index, wide, .. } => { let v: Vec<u8> = if wide { (0..n).flat_map(|k| ((l32(m, index + 4 * k) as i64 + shift) as u32).to_le_bytes()).collect() } else { (0..n).flat_map(|k| ((l16(m, index + 2 * k) as i64 + shift) as u16).to_le_bytes()).collect() }; let at = d.gpu.stream(1, &v, 4); (gl.DrawElements)(mode, n as i32, if wide { 0x1405 } else { 0x1403 }, at as *const c_void) }
        }
        if pix { let mut p = [[0u8; 4]; 2]; (gl.ReadPixels)(320, 100, 1, 1, 0x1908, 0x1401, p[0].as_mut_ptr() as _); (gl.ReadPixels)(200, 240, 1, 1, 0x1908, 0x1401, p[1].as_mut_ptr() as _); let e = (gl.GetError)(); if d.gpu.bound == 1 { let mut t = String::new(); for k in [0x84e0u32, 0x8069, 0x8919, 0xc10, 0xc11, 0xba2, 0xc23, 0x8b8d, 0xbe2, 0xb71, 0xb74, 0xb90, 0xb44, 0xb45, 0xb46, 0x8ca6, 0x8894, 0x8c89, 0x8dfc] { let mut v = [0i32; 4]; (gl.GetIntegerv)(k, v.as_mut_ptr()); t += &format!(" {k:x}:{v:?}") } for k in 0..12u32 { let mut v = [0i32; 4]; (gl.GetVertexAttribiv)(k, 0x8622, v.as_mut_ptr()); let mut c = [0f32; 4]; (gl.GetVertexAttribfv)(k, 0x8626, c.as_mut_ptr()); let mut b = [0i32; 4]; (gl.GetVertexAttribiv)(k, 0x889f, b.as_mut_ptr()); let mut st = [0i32; 4]; (gl.GetVertexAttribiv)(k, 0x8624, st.as_mut_ptr()); t += &format!(" a{k}:{}:{}:{}:{c:?}", v[0], b[0], st[0]) } d.gpu.line += &format!("  gl{t} program {}\n", d.gpu.list[which].id); if let Some(b) = d.buf.get(&d.s.stream[0].0) { let v: Vec<f32> = (0..36).map(|k| lf32(m, b.mem + first * d.s.stream[0].1 + 4 * k)).collect(); d.gpu.line += &format!("  numbers {v:?} u {:?} rs {:?} size {}×{} stride {}\n", &u[120..140], &d.s.rs[..176], d.gpu.tw, d.gpu.th, d.s.stream[0].1) } } d.gpu.line += &format!("  pixels {p:?} on {} error {e:x} names {names:?} zbuf {:x} z {:?} stencil {:?} tss {:?}\n", d.gpu.bound, d.zbuf, [d.s.rs[7], d.s.rs[14], d.s.rs[23]], [d.s.rs[52], d.s.rs[56], d.s.rs[57], d.s.rs[58]], d.s.tss[0]) }
        if w().cfg.log { let e = (gl.GetError)(); if e != 0 { once(format!("GL error {e:x} program {which}")) } }
    }
}
/// flat things as broad as the picture (fades, bars) go across all of it; gauges and writing keep their shape
unsafe fn reach(d: &D3d, m: *mut u8, src: &Source, n: u32) -> [f32; 4] {
    let (p, stride, count) = match src { Source::Given { mem, stride } => (*mem, *stride, n), Source::GivenIndex { mem, stride, min, count, .. } => (mem + min * stride, *stride, *count), Source::Plain { start } => { let (b, s) = d.s.stream[0]; let Some(b) = d.buf.get(&b) else { return [0.; 4] }; (b.mem + start * s, s, n) } Source::Index { min, count, .. } => { let (b, s) = d.s.stream[0]; let Some(b) = d.buf.get(&b) else { return [0.; 4] }; (b.mem + (min + d.s.index.1) * s, s, *count) } };
    let mut r = [f32::MAX, f32::MIN, f32::MAX, f32::MIN]; for k in 0..count.min(256) { let (x, y) = (lf32(m, p + k * stride), lf32(m, p + k * stride + 4)); r = [r[0].min(x), r[1].max(x), r[2].min(y), r[3].max(y)] } r
}
unsafe fn enable(gl: &Gl, g: &mut Gpu, sel: u32) { let old = g.attrs; for k in 0..16 { let (a, b) = (old >> k & 1, sel >> k & 1); if a != b { if b == 1 { (gl.EnableVertexAttribArray)(k) } else { (gl.DisableVertexAttribArray)(k) } } } g.attrs = sel }
unsafe fn defaults(gl: &Gl, sel: u32) { for k in 5..9 { if sel >> k & 1 == 0 { (gl.VertexAttrib4f)(k, 0., 0., 0., 1.) } } }
unsafe fn upload(gl: &Gl, g: &mut Gpu, b: &mut Buf, m: *mut u8, t: u32) -> u32 {
    if b.gl == 0 { (gl.GenBuffers)(1, &mut b.gl); (gl.BindBuffer)(t, b.gl); (gl.BufferData)(t, b.len as isize, m.add(b.mem as usize) as _, 0x88e4); b.dirty = (u32::MAX, 0); if t == 0x8893 { g.elem = b.gl } }
    else if b.dirty.1 > b.dirty.0 { (gl.BindBuffer)(t, b.gl); (gl.BufferSubData)(t, b.dirty.0 as isize, (b.dirty.1 - b.dirty.0) as isize, m.add((b.mem + b.dirty.0) as usize) as _); b.dirty = (u32::MAX, 0); if t == 0x8893 { g.elem = b.gl } } b.gl
}
/// the vertices from number first on: buffer and place
unsafe fn vertices(d: &mut D3d, m: *mut u8, id: u32, stride: u32, first: u32, n: u32) -> (u32, usize) {
    let gl = d.gpu.gl.unwrap(); let Some(b) = d.buf.get_mut(&id) else { once("drawing without vertices".into()); return (d.gpu.ring[0].0, 0) };
    if b.usage & 0x200 != 0 { let (o, e) = ((first * stride).min(b.len), ((first + n) * stride).min(b.len)); let at = d.gpu.stream(0, bytes(m, b.mem + o, e - o), stride.max(4) as usize); (d.gpu.ring[0].0, at) } else { let n = upload(&gl, &mut d.gpu, b, m, 0x8892); (n, (first * stride) as usize) }
}
