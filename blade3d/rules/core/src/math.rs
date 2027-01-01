//! Just enough vectors and matrices. The rink: x along it, z across, y up. A body: x to its left, y backwards, z up.
use std::ops::*;
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct V2 { pub x: f32, pub y: f32 }
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct V3 { pub x: f32, pub y: f32, pub z: f32 }
pub const fn v2(x: f32, y: f32) -> V2 { V2 { x, y } }
pub const fn v3(x: f32, y: f32, z: f32) -> V3 { V3 { x, y, z } }
macro_rules! ops { ($t:ident, $($f:ident),*) => {
    impl Add for $t { type Output = $t; fn add(self, o: $t) -> $t { $t { $($f: self.$f + o.$f),* } } }
    impl Sub for $t { type Output = $t; fn sub(self, o: $t) -> $t { $t { $($f: self.$f - o.$f),* } } }
    impl Mul<f32> for $t { type Output = $t; fn mul(self, k: f32) -> $t { $t { $($f: self.$f * k),* } } }
    impl Neg for $t { type Output = $t; fn neg(self) -> $t { $t { $($f: -self.$f),* } } }
    impl AddAssign for $t { fn add_assign(&mut self, o: $t) { *self = *self + o; } }
    impl $t {
        pub fn dot(self, o: $t) -> f32 { let mut s = -0.0; $(s += self.$f * o.$f;)* s }
        pub fn len(self) -> f32 { self.dot(self).sqrt() }
        pub fn unit(self) -> $t { let n = self.len(); if n < 1e-9 { self } else { self * (1.0 / n) } }
        pub fn mix(self, o: $t, k: f32) -> $t { self + (o - self) * k }
    }
} }
ops!(V2, x, y);
ops!(V3, x, y, z);
impl V2 {
    pub fn turned(a: f32) -> V2 { v2(a.cos(), a.sin()) }
    pub fn angle(self) -> f32 { self.y.atan2(self.x) }
    pub fn left(self) -> V2 { v2(self.y, -self.x) }
}
impl V3 {
    pub fn cross(self, o: V3) -> V3 { v3(self.y * o.z - self.z * o.y, self.z * o.x - self.x * o.z, self.x * o.y - self.y * o.x) }
}
/// three columns
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct M3(pub V3, pub V3, pub V3);
impl Default for M3 { fn default() -> M3 { M3(v3(1.0, 0.0, 0.0), v3(0.0, 1.0, 0.0), v3(0.0, 0.0, 1.0)) } }
impl Mul<V3> for M3 { type Output = V3; fn mul(self, v: V3) -> V3 { self.0 * v.x + self.1 * v.y + self.2 * v.z } }
impl Mul<M3> for M3 { type Output = M3; fn mul(self, o: M3) -> M3 { M3(self * o.0, self * o.1, self * o.2) } }
impl M3 {
    pub fn t(self) -> M3 { M3(v3(self.0.x, self.1.x, self.2.x), v3(self.0.y, self.1.y, self.2.y), v3(self.0.z, self.1.z, self.2.z)) }
    pub fn rx(a: f32) -> M3 { let (s, c) = a.sin_cos(); M3(v3(1.0, 0.0, 0.0), v3(0.0, c, s), v3(0.0, -s, c)) }
    pub fn ry(a: f32) -> M3 { let (s, c) = a.sin_cos(); M3(v3(c, 0.0, -s), v3(0.0, 1.0, 0.0), v3(s, 0.0, c)) }
    pub fn rz(a: f32) -> M3 { let (s, c) = a.sin_cos(); M3(v3(c, s, 0.0), v3(-s, c, 0.0), v3(0.0, 0.0, 1.0)) }
    pub fn rot(x: f32, y: f32, z: f32) -> M3 { M3::rz(z) * M3::ry(y) * M3::rx(x) }
    /// axes with the first along d and the second near p
    pub fn aim(d: V3, p: V3) -> M3 { let a = d.unit(); let b = (p - a * p.dot(a)).unit(); M3(a, b, a.cross(b)) }
    /// a true turn again after two were averaged
    pub fn tidy(self) -> M3 { let a = self.0.unit(); let b = (self.1 - a * self.1.dot(a)).unit(); M3(a, b, a.cross(b)) }
    pub fn mean(self, o: M3) -> M3 { M3(self.0.mix(o.0, 0.5), self.1.mix(o.1, 0.5), self.2.mix(o.2, 0.5)).tidy() }
}
pub fn wrap(a: f32) -> f32 { use std::f32::consts::{PI, TAU}; let r = (a + PI).rem_euclid(TAU) - PI; if r == -PI { PI } else { r } }
pub fn mix(a: f32, b: f32, k: f32) -> f32 { a + (b - a) * k }
pub fn ease(k: f32) -> f32 { let k = k.clamp(0.0, 1.0); k * k * (3.0 - 2.0 * k) }
/// along a list of (at, value), straight between them
pub fn along(list: &[(f32, f32)], x: f32) -> f32 {
    if x <= list[0].0 { return list[0].1; }
    for w in list.windows(2) { if x <= w[1].0 { return mix(w[0].1, w[1].1, (x - w[0].0) / (w[1].0 - w[0].0)); } }
    list[list.len() - 1].1
}
/// chance, the same for the same start
#[derive(Clone)]
pub struct Dice(pub u32);
impl Dice {
    pub fn next(&mut self) -> f32 { self.0 ^= self.0 << 13; self.0 ^= self.0 >> 17; self.0 ^= self.0 << 5; (self.0 >> 8) as f32 / 16777216.0 }
    pub fn both(&mut self) -> f32 { self.next() * 2.0 - 1.0 }
}
