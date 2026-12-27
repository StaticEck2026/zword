//! bench states: pictures of every scene outside the caves, old and new, into v/st_*.raw
use digger_game::{Figure, Host, Input, Screen, Sound};
use digger_look::view::{Moment, View};
use std::{cell::RefCell, collections::BTreeMap, rc::Rc};
#[derive(Default)]
pub struct S { f: usize, state: u16, since: usize, seen: BTreeMap<String, usize>, step: usize, shown: usize }
pub struct H(pub Rc<RefCell<S>>, pub View);
const AT: [usize; 12] = [40, 120, 200, 330, 500, 650, 800, 950, 1100, 1300, 1500, 1800];
impl Host for H {
    fn view(&self) -> Option<(i32, i32)> { Some((384, 216)) }
    fn look(&mut self, ram: &mut [u8; 0x800]) {
        let mut j = self.0.borrow_mut(); let p = ram[0] as u16 | (ram[1] as u16) << 8;
        let q = if (0x8394..=0x8418).contains(&p) { 0x8394 } else { p };
        if q != j.state { println!("{} {:04x} -> {:04x} after {}", j.f, j.state, q, j.f - j.since); j.state = q; j.since = j.f }
        let d = j.f - j.since;
        if q == 0x8394 && ram[3] & 1 == 0 && ram[7] < 0x80 {
            if d == 60 { match j.step {
                0 => ram[3] |= 0x20,                          // cavern done
                1 => { ram[0x1b] = 1; ram[0x0a] = 0; ram[0x3f8] = 0; ram[0x140] = 0x39; ram[0x141] = 0x34 } // the end, with a high score
                2 => { ram[7] = 7; ram[3] |= 0x20 }
                _ => {} } j.step += 1 }
        }
    }
    fn figures(&mut self, placed: &[Figure], ram: &[u8; 0x800], screen: &Screen) {
        self.1.show(&Moment { ram, screen, placed });
        let j = self.0.borrow(); let d = j.f - j.since;
        if AT.contains(&d) && j.step < 9 {
            let o: Vec<u8> = self.1.picture.iter().flat_map(|c| [(c >> 16) as u8, (c >> 8) as u8, *c as u8]).collect();
            let n = format!("v/st_{}_{:04x}_{}", j.step, j.state, d); std::fs::write(format!("{n}.raw"), o).unwrap(); std::fs::write(format!("{n}.ram"), ram).unwrap(); std::fs::write(format!("{n}.map"), screen.map).unwrap(); std::fs::write(format!("{n}.fig"), format!("{:?}", placed.iter().map(|f| (f.kind, format!("{:x}", f.table), f.x, f.y, f.look)).collect::<Vec<_>>())).unwrap();
            if let Some(o) = &screen.old { std::fs::write(format!("{n}.old"), o).unwrap() }
        }
    }
    fn show(&mut self, scr: &mut Screen, snd: &mut Sound) -> Input {
        snd.orders.clear(); if scr.old.is_none() { scr.keep_old() }
        let mut j = self.0.borrow_mut(); j.f += 1; let d = j.f - j.since;
        if j.f > 16000 { std::process::exit(0) }
        let start = match j.state { 0x8116 => d > 340 && d < 344, 0x81a5 => d > 510 && d < 514 && j.step == 0 || j.step > 0 && d > 60 && d < 64, 0xfe13 => d > 210 && d < 214, 0x890c => d > 900 && d % 16 < 3, _ => false };
        Input { start, a: j.state == 0x890c && d > 130 && d < 900 && d % 40 < 4, right: j.state == 0x890c && d % 40 > 20 && d % 40 < 24, ..Default::default() }
    }
}
