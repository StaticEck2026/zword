//! Puts the triangles on the screen (OpenGL ES 3).
use crate::gfx::*;
use glow::{HasContext as _, *};
use std::collections::HashMap;
type Key = ((u32, u32), u8, u32, bool, bool, bool, [bool; 2]);
/// `set` is what was last handed to the program; it keeps that, so only what is new has to go there
struct Prog { p: Program, u: Vec<Option<UniformLocation>>, set: Option<(Look, [f32; 4])>, easy: [[f32; 4]; 2] }
const U: [&str; 17] = ["s0", "s1", "prim", "env", "lod", "lk0", "lk1", "mh0", "mh1", "hi0", "hi1", "soft", "wide", "fogc", "blc", "in0", "in1"];
pub struct Gl { g: Context, tex: HashMap<u64, (Texture, u64, i32, i32)>, smp: Vec<Sampler>, pub own: bool, pub draws: u64, prog: HashMap<Key, Prog>, va: VertexArray, vb: Buffer, buf: HashMap<u32, Shot>, show: (Program, VertexArray), sign: Option<Fence>, arena: Option<crate::hall::Arena>, /** the address of what was shown last */ last: u32, pub n: u64 }
/// where pictures in between are drawn (no picture of the game's lies at this address)
pub const ASIDE: u32 = 4;
struct Shot { z: Renderbuffer, ms: Option<(Framebuffer, Renderbuffer)>, f: Framebuffer, t: Texture, w: i32, h: i32, k: i32 }
const VS: &str = "#version 300 es
layout(location=0) in vec4 p;layout(location=1) in vec2 u;layout(location=2) in vec4 c;layout(location=3) in float f;out vec2 uv;out vec4 vi;out float fo;uniform vec4 wide;void main(){uv=u;vi=c;fo=f;gl_Position=vec4(p.x*wide.x,p.y*wide.y,p.z,p.w);gl_Position.xy+=wide.zw*p.w;}";
unsafe fn build(g: &Context, v: &str, f: &str) -> Program {
    let p = g.create_program().unwrap(); for (k, s) in [(VERTEX_SHADER, v), (FRAGMENT_SHADER, f)] { let h = g.create_shader(k).unwrap(); g.shader_source(h, s); g.compile_shader(h); if !g.get_shader_compile_status(h) { panic!("{}\n{s}", g.get_shader_info_log(h)) } g.attach_shader(p, h) } g.link_program(p); if !g.get_program_link_status(p) { panic!("{}", g.get_program_info_log(p)) } p
}
impl Gl {
    pub fn new(g: Context) -> Gl { unsafe {
        let va = g.create_vertex_array().unwrap(); g.bind_vertex_array(Some(va)); let vb = g.create_buffer().unwrap(); g.bind_buffer(ARRAY_BUFFER, Some(vb));
        g.enable_vertex_attrib_array(0); g.vertex_attrib_pointer_f32(0, 4, FLOAT, false, 32, 0); g.enable_vertex_attrib_array(1); g.vertex_attrib_pointer_f32(1, 2, FLOAT, false, 32, 16); g.enable_vertex_attrib_array(2); g.vertex_attrib_pointer_f32(2, 4, UNSIGNED_BYTE, true, 32, 24); g.enable_vertex_attrib_array(3); g.vertex_attrib_pointer_f32(3, 1, FLOAT, false, 32, 28);
        let show = (build(&g, "#version 300 es\nout vec2 u;void main(){vec2 p=vec2(float((gl_VertexID&1)<<2),float((gl_VertexID&2)<<1));u=(p*0.5-0.5)*vec2(0.988,0.99)+0.5;gl_Position=vec4(p-1.0,0.0,1.0);}", "#version 300 es\nprecision highp float;in vec2 u;out vec4 o;uniform sampler2D t;void main(){o=vec4(texture(t,u).rgb,1.0);}"), g.create_vertex_array().unwrap());
        let mut smp = vec![]; for soft in [NEAREST, LINEAR] { for a in [REPEAT, CLAMP_TO_EDGE, MIRRORED_REPEAT] { for b in [REPEAT, CLAMP_TO_EDGE, MIRRORED_REPEAT] { let s = g.create_sampler().unwrap(); for (k, v) in [(TEXTURE_MIN_FILTER, soft), (TEXTURE_MAG_FILTER, soft), (TEXTURE_WRAP_S, a), (TEXTURE_WRAP_T, b)] { g.sampler_parameter_i32(s, k, v as i32) } smp.push(s) } } }
        Gl { g, smp, own: std::env::var("BYHAND").is_ok(), draws: 0, tex: HashMap::new(), prog: HashMap::new(), va, vb, buf: HashMap::new(), show, sign: None, arena: None, last: 0, n: 0 }
    } }
    pub fn ctx(&self) -> &Context { &self.g }
    /// the picture that the screens of the arena may show
    pub fn seen(&mut self, fb: u32) { unsafe { self.solve(fb) } self.last = fb & 0x7fffff }
    unsafe fn target(&mut self, to: u32, w: i32, h: i32, ms_: i32) {
        if self.buf.get(&to).is_some_and(|b| b.w == w && b.h == h && b.k == ms_) { return } let g = &self.g;
        if let Some(b) = self.buf.remove(&to) { g.delete_framebuffer(b.f); g.delete_texture(b.t); g.delete_renderbuffer(b.z); if let Some((f, r)) = b.ms { g.delete_framebuffer(f); g.delete_renderbuffer(r) } }
        let t = g.create_texture().unwrap(); g.bind_texture(TEXTURE_2D, Some(t)); g.tex_storage_2d(TEXTURE_2D, 1, RGBA8, w, h); for (k, v) in [(TEXTURE_MIN_FILTER, LINEAR), (TEXTURE_MAG_FILTER, LINEAR), (TEXTURE_WRAP_S, CLAMP_TO_EDGE), (TEXTURE_WRAP_T, CLAMP_TO_EDGE)] { g.tex_parameter_i32(TEXTURE_2D, k, v as i32) }
        let f = g.create_framebuffer().unwrap(); g.bind_framebuffer(FRAMEBUFFER, Some(f)); g.framebuffer_texture_2d(FRAMEBUFFER, COLOR_ATTACHMENT0, TEXTURE_2D, Some(t), 0); g.clear_color(0.0, 0.0, 0.0, 1.0); g.disable(SCISSOR_TEST); g.clear(COLOR_BUFFER_BIT);
        let ms = if ms_ > 1 { let r = g.create_renderbuffer().unwrap(); g.bind_renderbuffer(RENDERBUFFER, Some(r)); g.renderbuffer_storage_multisample(RENDERBUFFER, ms_, RGBA8, w, h); let f = g.create_framebuffer().unwrap(); g.bind_framebuffer(FRAMEBUFFER, Some(f)); g.framebuffer_renderbuffer(FRAMEBUFFER, COLOR_ATTACHMENT0, RENDERBUFFER, Some(r)); g.clear(COLOR_BUFFER_BIT); Some((f, r)) } else { None };
        let z = g.create_renderbuffer().unwrap(); g.bind_renderbuffer(RENDERBUFFER, Some(z)); if ms_ > 1 { g.renderbuffer_storage_multisample(RENDERBUFFER, ms_, DEPTH_COMPONENT24, w, h) } else { g.renderbuffer_storage(RENDERBUFFER, DEPTH_COMPONENT24, w, h) } g.framebuffer_renderbuffer(FRAMEBUFFER, DEPTH_ATTACHMENT, RENDERBUFFER, Some(z));
        self.buf.insert(to, Shot { z, ms, f, t, w, h, k: ms_ });
    }
    /// new textures, then every triangle, into a picture of the given height, four by three times `wide`
    pub fn frame(&mut self, f: &mut Frame, h: i32, ms: i32, wide: f32, aside: bool) { unsafe {
        // a picture in between has a place of its own, the game's are not touched
        if aside { for d in &mut f.d { if d.to != 0 { d.to = ASIDE } } }
        let w = ((h * 4 / 3) as f32 * wide / 2.0).round() as i32 * 2; for d in &f.d { if d.to != 0 { self.target(d.to, w, h, ms) } } self.n += 1; let g = &self.g; g.active_texture(TEXTURE0);
        for (id, w, h, d) in f.new.drain(..) { let t = g.create_texture().unwrap(); g.bind_texture(TEXTURE_2D, Some(t)); g.tex_image_2d(TEXTURE_2D, 0, RGBA8 as i32, w as i32, h as i32, 0, RGBA, UNSIGNED_BYTE, PixelUnpackData::Slice(Some(&d))); for (k, v) in [(TEXTURE_MIN_FILTER, NEAREST), (TEXTURE_MAG_FILTER, NEAREST)] { g.tex_parameter_i32(TEXTURE_2D, k, v as i32) } self.tex.insert(id, (t, 0, w as i32, h as i32)); }
        g.viewport(0, 0, w, h); g.bind_vertex_array(Some(self.va)); g.bind_buffer(ARRAY_BUFFER, Some(self.vb));
        g.buffer_data_u8_slice(ARRAY_BUFFER, std::slice::from_raw_parts(f.v.as_ptr() as *const u8, f.v.len() * 32), STREAM_DRAW); g.disable(CULL_FACE); g.disable(DEPTH_TEST); g.enable(SCISSOR_TEST);
        let mut now: Option<Key> = None; let mut to = 0; let mut bound = [(0u64, None); 2]; let mut pen = None; g.depth_func(LEQUAL);
        for d in &f.d {
            let k = &d.look; if d.to == 0 { continue } if d.to != to { to = d.to; let b = &self.buf[&to]; g.bind_framebuffer(FRAMEBUFFER, Some(b.ms.map_or(b.f, |m| m.0))) }
            let z = |v: i32| (v as f32 * h as f32 / d.h).round() as i32; let zx = |v: i32| if v <= 2 { 0 } else if v as f32 >= d.w - 2.0 { w } else { ((v as f32 / d.w - 0.5) / wide * w as f32 + w as f32 * 0.5).round() as i32 }; let c = k.clip; g.scissor(zx(c[0]), h - z(c[3]), (zx(c[2]) - zx(c[0])).max(0), (z(c[3]) - z(c[1])).max(0));
            if d.what == What::Wipe { g.depth_mask(true); g.clear_depth_f32(1.0); g.clear(DEPTH_BUFFER_BIT); continue }
            if d.what == What::Hall {
                let v = k.view; let v = [v[0] / d.w * 2.0 / wide, v[1] / d.h * 2.0, (v[2] / d.w * 2.0 - 1.0) / wide, 1.0 - v[3] / d.h * 2.0]; let live = self.buf.get(&self.last).filter(|_| self.last != d.to).map(|b| b.t);
                self.arena.get_or_insert_with(|| crate::hall::Arena::new(g, build)).draw(g, &f.hall[d.from], v, live); g.bind_vertex_array(Some(self.va)); g.bind_buffer(ARRAY_BUFFER, Some(self.vb)); (now, pen, bound) = (None, None, [(0, None); 2]); continue
            }
            // whole texels stay whole where a picture is laid flat on the screen
            let soft = k.smooth && !k.flat; let mut how = [None; 2]; let mut dots = [(1, 1); 2]; for i in 0..2 { if let Some(e) = self.tex.get(&k.tex[i].id) { dots[i] = (e.2, e.3); if !self.own { how[i] = k.tex[i].plain(e.2, e.3) } } } let plain = how.map(|h| h.is_some());
            let key = if k.cyc >= 2 { ((0, 0), k.cyc, 0, false, k.tex[0].id != 0, false, [plain[0], false]) } else { (k.comb, k.cyc, k.mode & 0xffff_7003, k.mist, k.tex[0].id != 0, k.tex[1].id != 0, plain) };
            if !self.prog.contains_key(&key) { let p = build(g, VS, &shader(k, plain)); let u = U.iter().map(|n| g.get_uniform_location(p, n)).collect(); self.prog.insert(key, Prog { p, u, set: None, easy: [[0.0; 4]; 2] }); }
            let Prog { p, u: places, set, easy } = self.prog.get_mut(&key).unwrap(); let u = |i: usize| places[i].as_ref(); if now != Some(key) { g.use_program(Some(*p)); now = Some(key) } let was = set.map(|s| s.0); if was.is_none() { g.uniform_1_i32(u(0), 0); g.uniform_1_i32(u(1), 1); }
            let col = |c: u32| c.to_be_bytes().map(|c| c as f32 / 255.0); let new = |f: fn(&Look) -> u32| was.map_or(true, |w| f(&w) != f(k));
            if new(|k| k.prim) { g.uniform_4_f32_slice(u(2), &col(k.prim)) } if new(|k| k.env) { g.uniform_4_f32_slice(u(3), &col(k.env)) } if new(|k| k.fog) { g.uniform_4_f32_slice(u(13), &col(k.fog)) } if new(|k| k.bl) { g.uniform_4_f32_slice(u(14), &col(k.bl)) } if new(|k| k.lod as u32) { g.uniform_1_f32(u(4), k.lod as f32 / 255.0) }
            if was.map_or(true, |w| (w.smooth && !w.flat) != soft) { g.uniform_1_f32(u(11), if soft { 1.0 } else { 0.0 }) }
            for i in 0..2 { let t = &k.tex[i]; if t.id != 0 { if let Some(e) = self.tex.get_mut(&t.id) { e.1 = self.n; let s = how[i].map(|h| self.smp[soft as usize * 9 + h[0] * 3 + h[1]]); if bound[i] != (t.id, s) { g.active_texture(TEXTURE0 + i as u32); if bound[i].0 != t.id { g.bind_texture(TEXTURE_2D, Some(e.0)) } g.bind_sampler(i as u32, s); bound[i] = (t.id, s) } }
                if plain[i] { let (w, h) = (dots[i].0 as f32, dots[i].1 as f32); let c = if soft { 0.5 } else { 0.0 }; let v = [t.k[0] / w, t.k[1] / h, (c - t.lo[0]) / w, (c - t.lo[1]) / h]; if v != easy[i] { easy[i] = v; g.uniform_4_f32_slice(u(15 + i), &v) } }
                else if was.map_or(true, |w| w.tex[i] != *t) { g.uniform_4_f32_slice(u(5 + i), &[t.lo[0], t.lo[1], t.k[0], t.k[1]]); g.uniform_4_i32_slice(u(7 + i), &[t.mask[0], t.mask[1], t.how[0], t.how[1]]); g.uniform_2_i32_slice(u(9 + i), &t.hi) } } }
            let (test, keep) = (k.deep && k.mode & 0x10 != 0, k.deep && k.mode & 0x20 != 0); if test || keep { g.enable(DEPTH_TEST); g.depth_func(if test { LEQUAL } else { ALWAYS }); g.depth_mask(keep) } else { g.disable(DEPTH_TEST) }
            if k.mode & 0xc00 == 0xc00 && test { g.enable(POLYGON_OFFSET_FILL); g.polygon_offset(-2.0, -4.0) } else { g.disable(POLYGON_OFFSET_FILL) }
            g.depth_range_f32(((k.zv[1] - k.zv[0]) / 1023.0).clamp(0.0, 1.0), ((k.zv[1] + k.zv[0]) / 1023.0).clamp(0.0, 1.0));
            let v = k.view; let v = [v[0] / d.w * 2.0 / wide, v[1] / d.h * 2.0, (v[2] / d.w * 2.0 - 1.0) / wide, 1.0 - v[3] / d.h * 2.0]; if set.map_or(true, |s| s.1 != v) { g.uniform_4_f32_slice(u(12), &v) } *set = Some((*k, v));
            let m = mixing(k).1; if pen != Some(m) { pen = Some(m); match m { 0 => g.disable(BLEND), m => { g.enable(BLEND); match m { 1 => g.blend_func(SRC_ALPHA, ONE_MINUS_SRC_ALPHA), 2 => g.blend_func(SRC_ALPHA, ONE), _ => g.blend_func(SRC_ALPHA, ZERO) } } } }
            self.draws += 1; g.draw_arrays(TRIANGLES, d.from as i32, d.n as i32); if self.n % 300 == 1 { let e = g.get_error(); if e != 0 { eprintln!("graphics error {e:x}") } }
        }
        g.disable(BLEND); g.disable(SCISSOR_TEST); g.disable(DEPTH_TEST); g.disable(POLYGON_OFFSET_FILL); g.depth_range_f32(0.0, 1.0); g.depth_mask(true); g.bind_sampler(0, None); g.bind_sampler(1, None); g.active_texture(TEXTURE0); f.done();
    } }
    unsafe fn solve(&self, fb: u32) { let g = &self.g; if let Some(b) = self.buf.get(&(fb & 0x7fffff)) { if let Some(m) = b.ms { g.bind_framebuffer(READ_FRAMEBUFFER, Some(m.0)); g.bind_framebuffer(DRAW_FRAMEBUFFER, Some(b.f)); g.blit_framebuffer(0, 0, b.w, b.h, 0, 0, b.w, b.h, COLOR_BUFFER_BIT, NEAREST) } } }
    /// the finished picture onto the real screen
    pub fn show(&mut self, fb: u32, x: i32, y: i32, w: i32, h: i32, black: bool) { unsafe {
        self.solve(fb); self.last = fb & 0x7fffff; let g = &self.g; g.bind_framebuffer(FRAMEBUFFER, None); g.clear_color(0.0, 0.0, 0.0, 1.0); g.clear(COLOR_BUFFER_BIT); if black { return } if let Some(b) = self.buf.get(&(fb & 0x7fffff)) { g.viewport(x, y, w, h); g.use_program(Some(self.show.0)); g.bind_vertex_array(Some(self.show.1)); g.bind_texture(TEXTURE_2D, Some(b.t)); g.draw_arrays(TRIANGLES, 0, 3) }
    } }
    /// leaves a sign behind the picture, to see when the chip gets there
    pub fn mark(&mut self) { unsafe { if let Some(f) = self.sign.take() { self.g.delete_sync(f) } self.sign = self.g.fence_sync(SYNC_GPU_COMMANDS_COMPLETE, 0).ok() } }
    pub fn finished(&self) -> bool { unsafe { self.sign.is_some_and(|f| matches!(self.g.client_wait_sync(f, 0, 0), ALREADY_SIGNALED | CONDITION_SATISFIED)) } }
    /// breadth and height of the finished picture
    pub fn size(&self, fb: u32) -> Option<(i32, i32)> { self.buf.get(&(fb & 0x7fffff)).map(|b| (b.w, b.h)) }
    /// how many samples a dot may have here
    pub fn samples(&self, want: i32) -> i32 { unsafe { self.g.get_parameter_i32(MAX_SAMPLES).min(want) } }
    pub fn read(&self, fb: u32) -> (i32, i32, Vec<u8>) { unsafe { self.solve(fb); let Some(b) = self.buf.get(&(fb & 0x7fffff)) else { return (4, 3, vec![0; 48]) }; let g = &self.g; let mut d = vec![0; (b.w * b.h * 4) as usize]; g.bind_framebuffer(FRAMEBUFFER, Some(b.f)); g.read_pixels(0, 0, b.w, b.h, RGBA, UNSIGNED_BYTE, PixelPackData::Slice(Some(&mut d))); let r = b.w as usize * 4; let o = (0..b.h as usize).rev().flat_map(|y| d[y * r..][..r].to_vec()).collect(); (b.w, b.h, o) } }
}
