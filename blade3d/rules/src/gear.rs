//! Sticks and gloves that are thrown down: small bodies that turn, bounce, slide and come to rest on the ice.
use godot::prelude::*;
use rink_core::{math::v2, rink::wall};
/// the two halves of a broken one
const TOP: [Vector3; 3] = [Vector3::new(0.0, 0.05, 0.0), Vector3::new(0.0, -0.40, 0.02), Vector3::new(0.0, -0.84, 0.0)];
const END: [Vector3; 4] = [Vector3::new(0.0, -0.84, 0.0), Vector3::new(0.0, -1.44, 0.0), Vector3::new(0.03, -1.44, 0.27), Vector3::new(-0.03, -1.40, 0.27)];
fn wood(what: u8) -> bool { what & 25 != 0 }
pub struct Gear { pub who: usize, pub what: u8, pub t: Transform3D, v: Vector3, w: Vector3, left: f32, still: f32, mid: Vector3, points: Vec<Vector3> }
/// where a piece touches the ice, seen from the hand that held it
const STICK: [Vector3; 5] = [Vector3::new(0.0, 0.05, 0.0), Vector3::new(0.0, -0.70, 0.02), Vector3::new(0.0, -1.44, 0.0), Vector3::new(0.03, -1.44, 0.27), Vector3::new(-0.03, -1.40, 0.27)];
impl Gear {
    pub fn new(who: usize, what: u8, t: Transform3D, v: Vector3, ahead: Vector3) -> Gear { let side = v.cross(Vector3::UP);
        // a glove: along the fingers, across them, and through the palm, as the hand of the figure is laid
        let (mid, points) = if what == 8 { (Vector3::new(0.0, -0.40, 0.0), TOP.to_vec()) } else if what == 16 { (Vector3::new(0.0, -1.20, 0.06), END.to_vec()) } else if what == 1 { (Vector3::new(0.0, -0.78, 0.04), STICK.to_vec()) } else { let e = if what == 2 { 1.0 } else { -1.0 }; let u = Vector3::new(0.783 * e, -0.608, 0.129); let s = Vector3::new(-0.102 * e, 0.079, 0.992); let n = u.cross(s).normalized(); let mid = u * 0.09; (mid, vec![mid + u * 0.13, mid - u * 0.11, mid + s * 0.075, mid - s * 0.075, mid + n * 0.055, mid - n * 0.055]) };
        Gear { who, what, t, v, mid, points, w: if what == 16 { side * 4.0 + Vector3::UP * 13.0 } else if wood(what) { ahead * 1.6 + Vector3::UP * 2.2 } else { side * 3.0 + ahead * 4.0 }, left: 0.0, still: 0.0 } }
    pub fn run(&mut self, dt: f32) { if self.still > 0.6 { return; } self.left += dt.min(0.1); while self.left > 0.0 { self.left -= 1.0 / 240.0; self.tick(1.0 / 240.0); } if self.v.length() + self.w.length() * 0.2 < 0.06 { self.still += dt; } else { self.still = 0.0; } }
    fn tick(&mut self, h: f32) {
        let stick = wood(self.what); let slow = if self.what == 1 { 0.21 } else if stick { 0.055 } else { 0.012 }; let thin = if stick { 0.018 } else { 0.0 }; self.v.y -= 9.8 * h; let mid = self.mid; let c = self.t * mid + self.v * h; let turn = self.w.length(); if turn > 1e-4 { self.t.basis = (Basis::from_axis_angle(self.w / turn, turn * h) * self.t.basis).orthonormalized(); } let mut c = c;
        let mut deep = 0.0f32;
        for p in &self.points {
            let r = self.t.basis * (*p - mid); let y = c.y + r.y - thin; if y >= 0.0 { continue; } deep = deep.max(-y); let at = self.v + self.w.cross(r); let n = Vector3::UP; let rn = r.cross(n);
            let j = if at.y < 0.0 { -at.y * if at.y < -0.8 { 1.30 } else { 1.0 } / (1.0 + rn.dot(rn) / slow) } else { 0.0 }; self.v += n * j; self.w += r.cross(n * j) / slow;
            // ice: it slides a good way
            let flat = Vector3::new(at.x, 0.0, at.z); let s = flat.length(); if s > 1e-3 { let q = flat / s; let rq = r.cross(q); let most = s / (1.0 + rq.dot(rq) / slow); let f = (j * 0.16 + 0.10 * 9.8 * h).min(most); self.v -= q * f; self.w -= r.cross(q * f) / slow; }
        }
        c.y += deep * 0.6; self.w *= 1.0 - h * if deep > 0.0 { 2.6 } else { 0.3 };
        let (d, inw) = wall(v2(c.x, c.z)); let room = if stick { 0.45 } else { 0.12 }; if d < room { let q = Vector3::new(inw.x, 0.0, inw.y); c += q * (room - d); let into = -self.v.dot(q); if into > 0.0 { self.v += q * (into * 1.3); } }
        self.t.origin = c - self.t.basis * mid;
    }
}
