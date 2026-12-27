//! The figures: which of them the game has put where, and their new drawings.
#[allow(unused_imports)] use crate::prelude::*;
use crate::art::{chapter, sheets, Sheet};
use crate::view::Paper;
use digger_game::{inside::DATA, Figure, Screen};
use alloc::collections::BTreeMap as HashMap;

/// how the console drew it: place, tile, colours and turn of each part
pub fn parts(f: &Figure) -> Vec<(i32, i32, usize, u8)> {
    if f.kind == 0 { return vec![] }
    let s = |v: u8| v as i8 as i32;
    let (n, x, y) = (if f.kind == 3 || f.kind == 4 { 4 } else { f.parts as usize }, f.x as i32, f.y as i32);
    (0..n).map(|i| {
        let d = &DATA[0x18000 + (f.table as usize & 0x7fff) + i * 4..][..4];
        let dy = if f.kind == 5 { -(d[0] as i32) } else { s(d[0]) };
        (x + s(d[3]), y + dy + 1, d[1].wrapping_add(f.base) as usize, d[2] | f.look)
    }).collect()
}
struct Entry { sheet: usize, turned: bool, by: i32 }
#[derive(Default)]
pub struct Figures {
    pub digger: Vec<Sheet>, middle: Vec<i32>, beasts: Vec<Sheet>, index: HashMap<(u8, u16, u8), Entry>,
    pub things: Vec<Sheet>, names: HashMap<String, usize>, grey: Vec<u8>,
    boom: (u16, u32),
}
/// where the picture of the cave lies: its corner in fine dots, and the place of the game's own screen in it
#[derive(Clone, Copy)]
pub struct Spot { pub sx: i32, pub sy: i32, pub cx: i32, pub cave: usize, pub time: i32 }
impl Figures {
    pub fn load() -> Figures {
        let mut index = HashMap::new();
        if let Some(mut r) = chapter(43) { for _ in 0..r.u16() { let k = (r.u16() as u8, r.u16() as u16, r.u16() as u8); let e = Entry { sheet: r.u16(), turned: r.u16() != 0, by: r.i16() }; index.insert(k, e); } }
        let (mut names, mut grey) = (HashMap::new(), vec![]);
        if let Some(mut r) = chapter(45) { for i in 0..r.u16() { let n = r.u8(); names.insert(String::from_utf8(r.take(n)).unwrap(), i); grey.push(r.u8() as u8) } }
        Figures { digger: sheets(40), middle: chapter(41).map(|mut r| (0..87).map(|_| r.i16()).collect()).unwrap_or_default(), beasts: sheets(42), index, things: sheets(44), names, grey, boom: (0, 0) }
    }
    /// stones and masonry take the colours of the cave
    pub fn dress(&mut self, rock: &[u32], trim: &[u32]) {
        for (s, g) in self.things.iter_mut().zip(&self.grey) { let r = match g { 1 => rock, 2 => trim, _ => continue }; for i in 1..s.colours.len().min(14) { s.colours[i] = r[(i - 1) * r.len() / 13] } }
    }
    pub fn thing(&self, name: &str) -> &Sheet { &self.things[self.names[name]] }
    /// Digger's drawing for a frame, whether it is turned, and how far to the right it has to go then
    pub fn digger(&self, f: &Figure) -> (&Sheet, bool, i32) { let n = f.table as usize % 87; let t = f.look & 0x40 != 0; (&self.digger[n], t, if t { self.middle[n] * 2 } else { 0 }) }

    /// a figure outside the caves, its corner at a place of the picture
    pub fn at(&mut self, p: &mut Paper, f: &Figure, x: i32, y: i32, cave: usize, time: i32, screen: &Screen) { self.draw(p, f, Spot { sx: x - f.x as i32 * 2, sy: y - f.y as i32 * 2, cx: 0, cave, time }, screen) }
    pub fn draw(&mut self, p: &mut Paper, f: &Figure, s: Spot, screen: &Screen) {
        let (x, y) = (s.sx + f.x as i32 * 2, s.sy + f.y as i32 * 2 + 2);
        let all = parts(f);
        let behind = if f.kind == 0 { f.look } else { all.first().map_or(0, |a| a.3) } & 0x20 != 0;
        if f.kind == 0 { let (d, turned, by) = self.digger(f); p.lay(d, x + by, y, turned, behind); return }
        let which = match f.table { 0xd189..=0xd32d => (s.cave != 1) as u8, 0xc844..=0xc894 => !matches!(s.cave, 0 | 1 | 5) as u8, _ => 0 };
        if f.kind == 2 || f.kind == 4 { if let Some(e) = self.index.get(&(f.kind, f.table, which)).or(self.index.get(&(f.kind, f.table, 0))) { p.lay(&self.beasts[e.sheet], if e.turned { x + e.by * 2 } else { x }, y, e.turned, behind); return } }
        let n = |b: u16, z: u16| ((f.table - b) / z) as usize;
        let mut dx = 0;
        let name = match (f.kind, f.table) {
            (1, 0xd65c | 0xda9e | 0xdaae | 0xdabe) | (2, 0xcad7 | 0xcae7) => { dx = if f.kind == 1 { all[0].0 - f.x as i32 } else { 0 }; format!("ball{}", ((f.x as i32 + s.cx) as f32 / 6.4).round() as i32 & 7) }
            (1, 0xd67e) => "tnt0".into(), (1, 0xd68e) => "tnt1".into(), (1, 0xd69e) => "tnt2".into(), (1, 0xd716) => "tnt3".into(), (1, 0xd726) => "tnt4".into(), (1, 0xd736) => "tnt5".into(),
            (1, 0xd834..=0xd86f) => format!("chunk{}", s.time / 4 & 3),
            (1, 0xd870..=0xd87f) => format!("splinter{}", n(0xd870, 4)), (1, 0xd8c0..=0xd8cf) => format!("splinter{}", n(0xd8c0, 4)),
            (1, 0xd880..=0xd89f) => format!("bone{}", n(0xd880, 4)), (1, 0xd8b0..=0xd8bf) => format!("dart{}", n(0xd8b0, 4)),
            (1, 0xd906..=0xd936) => { let k = n(0xd906, 16); self.boom = if self.boom.0 == f.table { (f.table, self.boom.1 + 1) } else { (f.table, 0) }; format!("boom{}", k * 2 + (self.boom.1 > 1) as usize) }
            (1, 0xd946..=0xda76) | (1, 0xd6ae..=0xd6de) => format!("m{:x}", f.table),
            (1, 0xdc86..=0xdd02) => { dx = all[0].0 - f.x as i32; let q = self.thing(&format!("pebble{}", s.time / 3 & 3)); let y = s.sy + all[0].1 * 2; p.lay(q, x + dx * 2, y, false, behind); return }
            (1, 0xdace) => { let q = self.thing("pillar3"); p.lay_part(q, x, y, 16, behind); return }
            (1, 0xdad6) => {
                let rows = f.parts as i32 / 2 * 16; p.lay_part(self.thing("pillar0"), x, y, rows.min(32), behind);
                let mut a = 32; while a < rows { p.lay_part(self.thing("pillar1"), x, y + a, (rows - a).min(32), behind); a += 32 }
                return
            }
            (2, 0xdb3e..=0xdc6a) => { let c = match (s.cave, f.look & 3) { (_, 1) => 4, (_, 0) => 4, (2, _) => 1, (5, _) => 2, (7 | 8, _) => 3, _ => 0 }; format!("gem{}_{}", c, n(0xdb3e, 20) & 15) }
            (2, 0xd0db..=0xd153) => { let q = self.thing(&format!("pole{}", n(0xd0db, 24))); p.lay(q, x, y - 32, false, behind); return }
            (2, 0xdd06) => "hang".into(),
            (3, 0xf053) => "roll".into(), (3, 0xf063) => "bundle".into(), (3, 0xf073) => "goblet".into(),
            _ => { for (x, y, t, a) in all.into_iter().rev() { if x > -8 && y < 230 { p.tile(screen, s.sx + x * 2, s.sy + y * 2, t, a) } } return }
        };
        // the pieces of stones start at the corner of their part
        if f.kind == 1 && (0xd834..=0xd8cf).contains(&f.table) { let (ax, ay) = (all[0].0 - f.x as i32, all[0].1 - 1 - f.y as i32); p.lay(self.thing(&name), x + ax * 2, y + ay * 2, false, behind) } else { p.lay(self.thing(&name), x + dx * 2, y, false, behind) }
    }
}
