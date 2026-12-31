//! Collects what is to be drawn: boxes with round corners, shadows, lines and text. Knows nothing of OpenGL; gles.rs draws the list.
//! Everything is measured in units of a thousandth of the window's height.
use std::collections::HashMap;
#[derive(Clone, Copy, PartialEq, Debug, Default)] pub struct R { pub x: f32, pub y: f32, pub w: f32, pub h: f32 }
pub fn r(x: f32, y: f32, w: f32, h: f32) -> R { R { x, y, w, h } }
impl R { pub fn mid(&self) -> (f32, f32) { (self.x + self.w / 2., self.y + self.h / 2.) } pub fn pad(&self, d: f32) -> R { r(self.x + d, self.y + d, self.w - 2. * d, self.h - 2. * d) } pub fn right(&self) -> f32 { self.x + self.w } pub fn low(&self) -> f32 { self.y + self.h }
    pub fn far(&self, x: f32, y: f32) -> f32 { let d = |v: f32, a: f32, n: f32| (a - v).max(v - a - n).max(0.); d(x, self.x, self.w).max(d(y, self.y, self.h)) } }
/// a colour as 0xRRGGBB, with how much of it covers what lies beneath
#[derive(Clone, Copy, PartialEq, Debug)] pub struct C(pub u32, pub f32);
pub fn c(v: u32) -> C { C(v, 1.) }
impl C { pub fn a(self, a: f32) -> C { C(self.0, self.1 * a) } fn b(self) -> [u8; 4] { [(self.0 >> 16) as u8, (self.0 >> 8) as u8, self.0 as u8, (self.1.clamp(0., 1.) * 255.) as u8] }
    pub fn mix(self, o: C, t: f32) -> C { let f = |s: u32| { let (a, b) = ((self.0 >> s & 255) as f32, (o.0 >> s & 255) as f32); ((a + (b - a) * t).round() as u32) << s }; C(f(16) | f(8) | f(0), self.1 + (o.1 - self.1) * t) }
    pub fn light(self) -> f32 { let f = |s: u32| ((self.0 >> s & 255) as f32 / 255.).powf(2.2); f(16) * 0.2126 + f(8) * 0.7152 + f(0) * 0.0722 }
    /// black or white, whichever is easier to read on it
    pub fn ink(self) -> C { if self.light() > 0.36 { c(0x10151c) } else { c(0xffffff) } } }
#[derive(Clone, Copy, PartialEq, Eq, Hash, Debug)] pub enum F { Text, Bold, Slim, Head, Mono }
#[repr(C)] #[derive(Clone, Copy)] pub struct V { pub at: [f32; 2], pub own: [f32; 2], pub half: [f32; 2], pub form: [f32; 4], pub uv: [f32; 2], pub clip: [f32; 4], pub c0: [u8; 4], pub c1: [u8; 4] }
#[derive(Clone, Copy)] struct Glyph { x: u16, y: u16, w: u16, h: u16, left: f32, top: f32 }
pub const SHEET: usize = 2048;
pub struct Draw { pub v: Vec<V>, pub w: f32, pub h: f32, pub k: f32, clip: [f32; 4], fonts: Vec<fontdue::Font>, seen: HashMap<(F, char, u16), Glyph>, pub sheet: Vec<u8>, pub fresh: Option<(usize, usize)>, pen: (usize, usize, usize) }
impl Draw {
    pub fn new() -> Draw { let f = |b: &[u8]| fontdue::Font::from_bytes(b, fontdue::FontSettings { scale: 60., ..Default::default() }).expect("a font"); let fonts = vec![f(include_bytes!("../font/text.ttf")), f(include_bytes!("../font/bold.ttf")), f(include_bytes!("../font/slim.ttf")), f(include_bytes!("../font/head.ttf")), f(include_bytes!("../font/mono.ttf"))];
        Draw { v: vec![], w: 1600., h: 1000., k: 1., clip: [0.; 4], fonts, seen: HashMap::new(), sheet: vec![0; SHEET * SHEET], fresh: Some((0, SHEET)), pen: (1, 1, 0) } }
    /// a new picture for a window of so many dots
    pub fn begin(&mut self, w: f32, h: f32) { self.k = h.max(1.) / 1000.; self.w = w / self.k; self.h = 1000.; self.v.clear(); self.clip(None); if self.pen.1 > SHEET - 220 { self.seen.clear(); self.sheet.fill(0); self.pen = (1, 1, 0); self.fresh = Some((0, SHEET)) } }
    pub fn clip(&mut self, q: Option<R>) { let k = self.k; self.clip = q.map(|q| [q.x * k, q.y * k, q.right() * k, q.low() * k]).unwrap_or([0., 0., 1e6, 1e6]) }
    /// centre, half size, turned by `t`; `form`: corner, breadth of an outline (0: filled), softness, 1 for a letter
    fn quad(&mut self, m: [f32; 2], half: [f32; 2], grow: f32, t: f32, form: [f32; 4], uv: [f32; 4], c0: C, c1: C) { let (s, o) = t.sin_cos(); let (a, b) = (half[0] + grow, half[1] + grow); let p = |i: usize| { let (u, v) = ([-1., 1.][i & 1], [-1., 1.][i >> 1]); let (x, y) = (u * a, v * b); V { at: [m[0] + x * o - y * s, m[1] + x * s + y * o], own: [x, y], half, form, uv: [uv[(i & 1) * 2], uv[(i >> 1) * 2 + 1]], clip: self.clip, c0: c0.b(), c1: c1.b() } }; let q = [p(0), p(1), p(2), p(2), p(1), p(3)]; self.v.extend(q) }
    fn shape(&mut self, q: R, form: [f32; 4], c0: C, c1: C) { if q.w <= 0. || q.h <= 0. { return } let k = self.k; let m = q.mid(); self.quad([m.0 * k, m.1 * k], [q.w * k / 2., q.h * k / 2.], 1. + form[2] * k, 0., [form[0] * k, form[1] * k, form[2] * k, form[3]], [0.; 4], c0, c1) }
    pub fn fill(&mut self, q: R, round: f32, col: C) { self.shape(q, [round, 0., 0., 0.], col, col) }
    /// from one colour above to another below
    pub fn fade(&mut self, q: R, round: f32, up: C, low: C) { self.shape(q, [round, 0., 0., 0.], up, low) }
    pub fn edge(&mut self, q: R, round: f32, t: f32, col: C) { self.shape(q, [round, t, 0., 0.], col, col) }
    pub fn shade(&mut self, q: R, round: f32, soft: f32, col: C) { self.shape(q, [round, 0., soft, 0.], col, col) }
    pub fn disc(&mut self, x: f32, y: f32, d: f32, col: C) { self.fill(r(x - d, y - d, 2. * d, 2. * d), d, col) }
    pub fn ring(&mut self, x: f32, y: f32, d: f32, t: f32, col: C) { self.edge(r(x - d, y - d, 2. * d, 2. * d), d, t, col) }
    pub fn line(&mut self, a: (f32, f32), b: (f32, f32), t: f32, col: C) { let k = self.k; let (dx, dy) = (b.0 - a.0, b.1 - a.1); self.quad([(a.0 + b.0) * k / 2., (a.1 + b.1) * k / 2.], [(dx.hypot(dy) + t) * k / 2., t * k / 2.], 1., dy.atan2(dx), [t * k / 2., 0., 0., 0.], [0.; 4], col, col) }
    /// a box round a centre, turned
    pub fn turned(&mut self, x: f32, y: f32, w: f32, h: f32, t: f32, round: f32, col: C) { let k = self.k; self.quad([x * k, y * k], [w * k / 2., h * k / 2.], 1., t, [round * k, 0., 0., 0.], [0.; 4], col, col) }
    /// an American football: pointed at both ends, two stripes, laces; `len` from tip to tip, `roll` turns it about its length
    pub fn ball(&mut self, x: f32, y: f32, len: f32, turn: f32, roll: f32) { let k = self.k; let (a, b) = (len * k / 2., len * k * 0.3); let m = [x * k, y * k]; let dark = c(0x2a1206); self.quad(m, [a + 1.2 * k + a * 0.05, b + 1.2 * k + b * 0.05], 1., turn, [0., 0., 0., 2.], [0.; 4], dark, dark); self.quad(m, [a, b], 1., turn, [0., 0., 0., 2.], [0.; 4], c(0xb8662f), c(0x6f3616));
        self.quad(m, [a, b], 1., turn, [a * 0.6, (a * 0.055).max(0.6), 0., 3.], [0.; 4], c(0xfffaf0), c(0xd9cfc0)); let (s, o) = turn.sin_cos(); let (a, b) = (len / 2., len * 0.3); let at = |u: f32, v: f32| (x + (u * a) * o - (v * b) * s, y + (u * a) * s + (v * b) * o); let w = (len * 0.035).max(1.1); if roll.cos() > -0.05 { let v = -roll.sin() * 0.5; let h = 0.26 * roll.cos().max(0.35); let white = c(0xfffaf0); self.line(at(-0.36, v), at(0.36, v), w, white); let n = if len * self.k > 26. { 5 } else { 3 }; for i in 0..n { let u = -0.3 + 0.6 * i as f32 / (n - 1) as f32; self.line(at(u, v - h), at(u, v + h), w, white) } } }
    fn glyph(&mut self, f: F, ch: char, px: u16) -> Glyph { if let Some(g) = self.seen.get(&(f, ch, px)) { return *g } let (m, b) = self.fonts[f as usize].rasterize(ch, px as f32); if self.pen.0 + m.width + 1 >= SHEET { self.pen = (1, self.pen.1 + self.pen.2 + 1, 0) }
        let mut g = Glyph { x: self.pen.0 as u16, y: self.pen.1 as u16, w: m.width as u16, h: m.height as u16, left: m.xmin as f32, top: (m.ymin + m.height as i32) as f32 }; if self.pen.1 + m.height + 1 >= SHEET { g.w = 0; return g }
        for y in 0..m.height { let a = (self.pen.1 + y) * SHEET + self.pen.0; self.sheet[a..a + m.width].copy_from_slice(&b[y * m.width..(y + 1) * m.width]) } let (f0, f1) = self.fresh.unwrap_or((SHEET, 0)); self.fresh = Some((f0.min(self.pen.1), f1.max(self.pen.1 + m.height))); self.pen.0 += m.width + 1; self.pen.2 = self.pen.2.max(m.height); self.seen.insert((f, ch, px), g); g }
    fn step(&self, f: F, ch: char, px: f32) -> f32 { self.fonts[f as usize].metrics(ch, px).advance_width }
    pub fn wide(&self, f: F, size: f32, s: &str) -> f32 { let px = (size * self.k).round().max(6.); s.chars().map(|ch| self.step(f, ch, px)).sum::<f32>() / self.k }
    /// text whose capitals stand on `y`; `side` 0 begins at x, 0.5 has its middle there, 1 ends there. Returns its breadth.
    pub fn text(&mut self, x: f32, y: f32, f: F, size: f32, col: C, s: &str, side: f32) -> f32 { let px = (size * self.k).round().max(6.); let w = self.wide(f, size, s); let mut at = ((x - w * side) * self.k).round(); let base = (y * self.k).round(); let n = SHEET as f32;
        for ch in s.chars() { let g = self.glyph(f, ch, px as u16); if g.w > 0 { let (a, b, gw, gh) = ((at + g.left).round(), base - g.top, g.w as f32, g.h as f32); self.quad([a + gw / 2., b + gh / 2.], [gw / 2., gh / 2.], 0., 0., [0., 0., 0., 1.], [g.x as f32 / n, g.y as f32 / n, (g.x as f32 + gw) / n, (g.y as f32 + gh) / n], col, col) } at += self.step(f, ch, px) } w }
    /// text in the middle of a box, made narrower if it does not fit
    pub fn mid(&mut self, q: R, f: F, size: f32, col: C, s: &str) { let size = self.fit(f, size, s, q.w); self.text(q.x + q.w / 2., q.y + q.h / 2. + size * 0.35, f, size, col, s, 0.5); }
    pub fn fit(&self, f: F, size: f32, s: &str, w: f32) -> f32 { let n = self.wide(f, size, s); if n > w && n > 0. { (size * w / n * 0.985).max(8.) } else { size } }
    /// turned text round a centre
    pub fn spun(&mut self, x: f32, y: f32, f: F, size: f32, col: C, s: &str, t: f32) { let px = (size * self.k).round().max(6.); let (si, co) = t.sin_cos(); let w: f32 = s.chars().map(|ch| self.step(f, ch, px)).sum(); let mut at = -w / 2.; let n = SHEET as f32;
        for ch in s.chars() { let g = self.glyph(f, ch, px as u16); if g.w > 0 { let (gw, gh) = (g.w as f32, g.h as f32); let (a, b) = (at + g.left + gw / 2., px * 0.35 - g.top + gh / 2.); self.quad([x * self.k + a * co - b * si, y * self.k + a * si + b * co], [gw / 2., gh / 2.], 0., t, [0., 0., 0., 1.], [g.x as f32 / n, g.y as f32 / n, (g.x as f32 + gw) / n, (g.y as f32 + gh) / n], col, col) } at += self.step(f, ch, px) } }
    /// breaks text into lines of at most this breadth
    pub fn wrap(&self, f: F, size: f32, s: &str, w: f32) -> Vec<String> { let mut o = vec![]; for p in s.split('\n') { let mut l = String::new(); for q in p.split(' ') { let t = if l.is_empty() { q.to_string() } else { format!("{l} {q}") }; if !l.is_empty() && self.wide(f, size, &t) > w { o.push(std::mem::take(&mut l)); l = q.into() } else { l = t } } o.push(l) } o }
}
