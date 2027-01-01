//! Which picture is on the screen in which beat. The menus bring a new one every beat. The match brings one every second
//! beat; before it comes the one in between, so that there is a new one every beat all the same.
use crate::{gfx::{Frame, Gfx}, gl::{Gl, ASIDE}, sys::{self, Sys}};
#[derive(Default)] pub struct Screen { seen: u64, ready: Frame, held: bool, at: u32, /** pictures drawn */ pub n: u64, /** of these in between */ pub mid: u64 }
fn target(f: &Frame) -> u32 { f.d.iter().rev().find(|d| d.to != 0).map_or(0, |d| d.to) }
impl Screen {
    /// after a beat of the game: draws what is due and says where it lies
    pub fn beat(&mut self, s: &Sys, g: &mut Gfx, gl: &mut Gl, height: i32, ms: i32, wide: f32) -> u32 {
        let fill = Self::fill(s); let mut at = 0;
        if self.held { self.held = false; at = target(&self.ready); gl.frame(&mut self.ready, height, ms, wide, false); self.n += 1 }
        if g.f.n != self.seen {
            self.seen = g.f.n; self.n += 1;
            // textures wait with the picture that first needs them; whichever is drawn first takes them all
            if g.mid.n == g.f.n && !g.mid.d.is_empty() {
                let mut new = std::mem::take(&mut g.f.new); new.append(&mut g.mid.new); g.mid.new = new;
                gl.frame(&mut g.mid, height, ms, wide, true); self.mid += 1; let n = g.f.n; std::mem::swap(&mut self.ready, &mut g.f); g.f.n = n; self.held = true; at = ASIDE
            } else { g.f.new.append(&mut g.mid.new); at = target(&g.f); gl.frame(&mut g.f, height, ms, wide, false) }
        }
        // in the match what has just been drawn goes straight to the screen; elsewhere the game says when
        if at != 0 { self.at = at } if fill && self.at != 0 { self.at } else { self.at = 0; s.fb }
    }
    /// is a picture in between wanted now?
    pub fn fill(s: &Sys) -> bool { s.brisk && sys::half() == 2 }
}
