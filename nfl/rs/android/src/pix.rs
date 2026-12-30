//! A picture in memory and what is drawn on it: boxes, text in the game's own letters, bulbs.
pub struct Pix { pub w: i32, pub h: i32, pub px: Vec<u32> }
#[derive(Clone, Copy, PartialEq, Debug, Default)] pub struct Rect { pub x: i32, pub y: i32, pub w: i32, pub h: i32 }
impl Rect { pub fn has(&self, x: i32, y: i32) -> bool { x >= self.x && y >= self.y && x < self.x + self.w && y < self.y + self.h } pub fn mid(&self) -> (i32, i32) { (self.x + self.w / 2, self.y + self.h / 2) }
    pub fn far(&self, x: i32, y: i32) -> i32 { let d = |v: i32, a: i32, n: i32| if v < a { a - v } else if v >= a + n { v - a - n + 1 } else { 0 }; d(x, self.x, self.w).max(d(y, self.y, self.h)) } }
pub fn rect(x: i32, y: i32, w: i32, h: i32) -> Rect { Rect { x, y, w, h } }
pub const NONE: u32 = 0;
/// the sixteen colours of the text screen
pub const C16: [u32; 16] = [0xff000000, 0xff0000aa, 0xff00aa00, 0xff00aaaa, 0xffaa0000, 0xffaa00aa, 0xffaa5500, 0xffaaaaaa, 0xff555555, 0xff5555ff, 0xff55ff55, 0xff55ffff, 0xffff5555, 0xffff55ff, 0xffffff55, 0xffffffff];
/// from the letters of the text screen to those of the program
pub fn cp(c: char) -> u8 { match c { '\0'..='~' => c as u8, '▲' => 30, '▼' => 31, '►' => 16, '◄' => 17, '■' => 254, '·' => 250, '•' => 7, '←' => 27, '→' => 26, '↑' => 24, '↓' => 25, '█' => 219, '¢' => 155, '½' => 171, '×' => b'x', '–' => b'-', '║' => 186, '═' => 205, '╔' => 201, '╗' => 187, '╚' => 200, '╝' => 188, _ => b'?' } }
pub fn uncp(b: u8) -> char { match b { 32..=126 => b as char, 155 => '¢', 171 => '½', _ => ' ' } }
impl Pix {
    pub fn new(w: i32, h: i32) -> Pix { Pix { w, h, px: vec![0; (w * h) as usize] } }
    pub fn clear(&mut self, c: u32) { self.px.fill(c) }
    #[inline] pub fn dot(&mut self, x: i32, y: i32, c: u32) { if x >= 0 && y >= 0 && x < self.w && y < self.h { let i = (y * self.w + x) as usize; self.px[i] = c } }
    pub fn fill(&mut self, r: Rect, c: u32) { let (x0, x1) = (r.x.max(0), (r.x + r.w).min(self.w)); if x1 <= x0 { return } for y in r.y.max(0)..(r.y + r.h).min(self.h) { let a = (y * self.w) as usize; self.px[a + x0 as usize..a + x1 as usize].fill(c) } }
    /// darkens what is there by a pattern of dots, as the old machines had to do it
    pub fn dim(&mut self, r: Rect, c: u32) { for y in r.y.max(0)..(r.y + r.h).min(self.h) { for x in r.x.max(0)..(r.x + r.w).min(self.w) { if x + y & 1 == 0 { self.dot(x, y, c) } } } }
    pub fn frame(&mut self, r: Rect, t: i32, c: u32) { self.fill(rect(r.x, r.y, r.w, t), c); self.fill(rect(r.x, r.y + r.h - t, r.w, t), c); self.fill(rect(r.x, r.y, t, r.h), c); self.fill(rect(r.x + r.w - t, r.y, t, r.h), c) }
    /// a letter, 8 by 16 dots, each `k` by `l` large
    pub fn letter(&mut self, x: i32, y: i32, b: u8, c: u32, k: i32, l: i32) { let f = &nfl::font::F16[b as usize * 16..][..16]; for (j, m) in f.iter().enumerate() { for i in 0..8 { if m >> (7 - i) & 1 != 0 { self.fill(rect(x + i * k, y + j as i32 * l, k, l), c) } } } }
    pub fn text(&mut self, x: i32, y: i32, s: &str, c: u32, k: i32) { for (i, ch) in s.chars().enumerate() { self.letter(x + i as i32 * 8 * k, y, cp(ch), c, k, k) } }
    /// small letters, 8 by 8 dots
    pub fn small(&mut self, x: i32, y: i32, s: &str, c: u32) { for (i, ch) in s.chars().enumerate() { let f = &nfl::font::F8[cp(ch) as usize * 8..][..8]; for (j, m) in f.iter().enumerate() { for q in 0..8 { if m >> (7 - q) & 1 != 0 { self.dot(x + i as i32 * 8 + q, y + j as i32, c) } } } } }
    pub fn mid(&mut self, r: Rect, s: &str, c: u32, k: i32) { let n = s.chars().count() as i32; self.text(r.x + (r.w - n * 8 * k) / 2, r.y + (r.h - 16 * k) / 2, s, c, k) }
    /// text of lamps, dark ones too, as on a scoreboard; `p` dots from lamp to lamp
    pub fn lamps(&mut self, x: i32, y: i32, s: &str, on: u32, off: u32, p: i32) {
        for (i, ch) in s.chars().enumerate() { let f = &nfl::font::F8[cp(ch) as usize * 8..][..8]; for (j, m) in f.iter().enumerate() { for q in 0..8 { let lit = m >> (7 - q) & 1 != 0; let (a, b) = (x + (i as i32 * 8 + q) * p, y + j as i32 * p); let c = if lit { on } else { off };
            if p >= 4 { self.fill(rect(a + 1, b, p - 2, p), c); self.fill(rect(a, b + 1, p, p - 2), c); if lit { self.dot(a + 1, b + 1, 0xffffffff) } self.frame(rect(a - 0, b, 0, 0), 0, c) } else { self.fill(rect(a, b, p - 1, p - 1), c) } } } }
    }
    /// a piece of another picture, enlarged without blurring
    pub fn blit(&mut self, src: &[u32], sw: i32, s: Rect, x: i32, y: i32, k: i32, l: i32) { for j in 0..s.h * l { for i in 0..s.w * k { let c = src.get(((s.y + j / l) * sw + s.x + i / k) as usize).copied().unwrap_or(0xff000000); self.dot(x + i, y + j, c) } } }
}
