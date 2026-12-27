//! New pictures for the things in the game: what lies about, flies, burns, breaks and carries. People and animals stay the game's own.
//! A picture of the game is known by the kind of the object and by the place of its list of tiles.
use crate::wide::*;
use alloc::vec::Vec;

static OBJECTS: &[u8] = include_bytes!("../data/objects.dat");

struct Entry { world: u8, kind: u16, list: u16, first: usize, frames: usize, ticks: usize, dx: i32, dy: i32, front: Option<usize>, fronts: usize }
pub struct Objects { entries: Vec<Entry>, small: Vec<Small> }
impl Objects {
    pub fn new() -> Objects {
        let mut r = Reader { b: miniz_oxide::inflate::decompress_to_vec_zlib(OBJECTS).unwrap_or_else(|_| alloc::vec![0; 4]), at: 0 };
        let (n, s) = (r.u16(), r.u16());
        let entries = (0..n).map(|_| Entry {
            world: r.u8() as u8, kind: r.u16() as u16, list: r.u16() as u16, first: r.u16(), frames: r.u8().max(1), ticks: r.u8().max(1),
            dx: r.u8() as i8 as i32, dy: r.u8() as i8 as i32, front: Some(r.u16()).filter(|f| *f != 0xffff), fronts: r.u8().max(1),
        }).collect();
        let small = (0..s).map(|_| { let (w, h) = (r.u8(), r.u8()); Small { w: w as i32, h: h as i32, dots: r.take(w * h) } }).collect();
        Objects { entries, small }
    }
    /// the first picture of a kind of thing
    pub fn first(&self, kind: u16) -> Option<&Small> { self.small.get(self.entries.iter().find(|e| e.kind == kind)?.first) }
    /// one of the pictures that are no things: letters of the title, walled up doors, the gate, the rainbow
    pub fn sign(&self, kind: u16, n: u16) -> Option<&Small> { self.small.get(self.entries.iter().find(|e| e.kind == kind && e.list == n)?.first) }
    /// the picture for this moment, where it stands next to the old one, and what of it is in front of everybody
    pub fn find(&self, world: usize, kind: u16, list: u16, time: usize) -> Option<(&Small, i32, i32, Option<&Small>)> {
        let e = self.entries.iter().find(|e| (e.kind == kind || e.kind == 0xffff) && (e.list == list || e.list == 0) && (e.world == 0 || e.world as usize == world + 1))?;
        let front = e.front.and_then(|f| self.small.get(f + time / e.ticks % e.fronts));
        Some((self.small.get(e.first + time / e.ticks % e.frames)?, e.dx, e.dy, front))
    }
}
