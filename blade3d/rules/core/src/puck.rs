use crate::{math::*, rink::*};
pub const SIZE: f32 = 0.05;
pub const GRAVITY: f32 = 9.8;
const GLIDE: f32 = 0.117; // of its speed lost every second on the ice
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Touch { Board, Glass, Post, Net, Ice, Goal(i8) }
#[derive(Clone, Default)]
pub struct Puck { pub p: V3, pub v: V3, pub spin: f32, pub turned: f32, pub netted: i8, pub tilt: f32 }
impl Puck {
    pub fn flat(&self) -> V2 { v2(self.p.x, self.p.z) }
    pub fn pace(&self) -> V2 { v2(self.v.x, self.v.z) }
    /// one sixtieth of a second for a loose puck
    pub fn step(&mut self, dt: f32, told: &mut Vec<(Touch, f32)>) {
        let n = 1 + (self.v.len() * dt / 0.08) as usize; let h = dt / n as f32;
        for _ in 0..n { self.bit(h, told); }
        self.turned += self.spin * dt; self.spin *= 1.0 - 0.6 * dt; self.tilt *= if self.p.y > SIZE { 1.0 } else { 1.0 - 9.0 * dt };
    }
    fn bit(&mut self, h: f32, told: &mut Vec<(Touch, f32)>) {
        let was = self.p; self.p += self.v * h;
        if self.p.y > 0.0 || self.v.y > 0.0 {
            self.v.y -= GRAVITY * h;
            if self.p.y <= 0.0 {
                self.p.y = 0.0; let hard = -self.v.y; self.v.y = if hard > 0.9 { hard * 0.42 } else { 0.0 };
                if hard > 1.2 { told.push((Touch::Ice, hard)); }
            }
        } else { self.p.y = 0.0; let k = 1.0 - GLIDE * h; self.v.x *= k; self.v.z *= k; }
        if self.netted != 0 { // it lies in the net
            let s = self.netted as f32; let k = (1.0 - 7.0 * h).max(0.0); self.v.x *= k; self.v.z *= k;
            self.p.x = s * (self.p.x * s).clamp(GOAL + 0.08, GOAL + 0.80); self.p.z = self.p.z.clamp(-0.80, 0.80); self.p.y = self.p.y.min(1.05); return;
        }
        for s in [-1.0f32, 1.0] { self.goal(s, was, told); }
        let (d, inw) = wall(self.flat()); let far = SIZE - d;
        if far > 0.0 {
            self.p.x += inw.x * far; self.p.z += inw.y * far; let out = -self.pace().dot(inw);
            if out > 0.0 {
                let bounce = if self.p.y < BOARDS { 0.38 } else { 0.24 }; let push = inw * (out * (1.0 + bounce)); let q = self.pace() + push; let q = q * 0.97; self.v.x = q.x; self.v.z = q.y; self.spin += self.pace().dot(v2(inw.y, -inw.x)) * 1.5;
                if out > 0.8 { told.push((if self.p.y < BOARDS { Touch::Board } else { Touch::Glass }, out)); }
            }
        }
    }
    fn goal(&mut self, s: f32, was: V3, told: &mut Vec<(Touch, f32)>) {
        let (x, x0) = (self.p.x * s - GOAL, was.x * s - GOAL); if !(-0.3..1.4).contains(&x) || self.p.z.abs() > 1.3 || self.p.y > BAR + 0.2 { return; }
        // posts and bar: a pipe the puck glances off
        for q in [-POST - 0.02, POST + 0.02] { if self.p.y < BAR { let d = v2(x, self.p.z - q); self.ring(d, s, true, told); } }
        if self.p.z.abs() < POST { let d = v2(x, self.p.y + 0.02 - BAR - 0.02); self.ring(d, s, false, told); }
        let (x, z) = (self.p.x * s - GOAL, self.p.z);
        if x0 <= 0.0 && x > 0.0 && z.abs() < POST && self.p.y < BAR { self.netted = s as i8; told.push((Touch::Goal(s as i8), self.v.len())); self.v = self.v * 0.35; return; }
        // the net from outside: roof, sides and back
        let deep = if self.p.y > 0.6 { 0.75 } else { 1.05 };
        if x > 0.0 && x < deep && z.abs() < 0.96 && self.p.y < BAR {
            let was_in = x0 > 0.0 && x0 < deep && was.z.abs() < 0.96 && was.y < BAR;
            let hard = self.v.len();
            if !was_in {
                if was.y >= BAR { self.p.y = BAR; self.v.y = self.v.y.abs() * 0.2; self.v.x *= 0.7; self.v.z *= 0.7; self.v.x += s * 0.6; }
                else if was.z.abs() >= 0.96 { self.p.z = was.z; self.v.z *= -0.2; self.v.x *= 0.6; }
                else { self.p.x = s * (GOAL + deep); self.v.x *= -0.2; self.v.z *= 0.6; }
            } else { self.p.x = s * (GOAL + deep + 0.02); }
            if hard > 1.0 { told.push((Touch::Net, hard)); }
        }
    }
    fn ring(&mut self, d: V2, s: f32, upright: bool, told: &mut Vec<(Touch, f32)>) {
        let r = 0.038 + 0.035; let l = d.len(); if l >= r || l < 1e-5 { return; }
        let n = d * (1.0 / l); let v = if upright { v2(self.v.x * s, self.v.z) } else { v2(self.v.x * s, self.v.y) }; let into = -v.dot(n); if into <= 0.0 { return; }
        let w = v + n * (into * 1.6); self.v.x = w.x * s; let q = n * (r - l); self.p.x += q.x * s;
        if upright { self.v.z = w.y; self.p.z += q.y; } else { self.v.y = w.y.clamp(-7.0, 7.0); self.p.y = (self.p.y + q.y).max(0.0); }
        self.spin += 20.0; if into > 1.0 { told.push((Touch::Post, into)); }
    }
}
