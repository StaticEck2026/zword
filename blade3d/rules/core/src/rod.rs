//! The stick as a springy rod. For a shot it comes down in an arc on to the ice just behind the puck, the blade is held back there while the
//! hands go on, the shaft bends like a bow, and straightens as the puck leaves it. Two sticks that hit each other ring and are thrown apart.
use super::*;
/// both halves of the bend, this far below the top of the stick
pub const KNEES: (f32, f32) = (0.62, 1.00);
#[derive(Clone, Copy, Default, Debug)]
pub struct Rod { /// how far the blade is out of line with the grip, along the flat of it
    at: f32, v: f32, load: f32, ice: f32, n: u32, seen: bool, /// the arc: from where, how far along, and for how long after it the blade stays down
    from: Option<(V3, f32)>, on: f32, /// which way the blade's toe pointed
    toe: V3, /// how the blade flies just now, how far down it is, and whether its face or its back meets the puck
    fly: (V3, f32, f32), /// where the puck was last, while he drew back
    last: Option<V3>, /// swung round along the boards: to which side, how far
    aside: f32, turned: f32, /// from the debug mode: how soft they are
    pub soft: f32 }
impl Rod {
    pub fn new() -> Rod { Rod { soft: 1.0, ..Default::default() } }
    fn run(&mut self, dt: f32) { self.ice = (self.ice - dt).max(0.0); let to = if self.ice > 0.0 { self.load } else { 0.0 }; if to == 0.0 && self.at.abs() < 4e-4 && self.v.abs() < 0.02 { self.at = 0.0; self.v = 0.0; return; } let n = (dt * 480.0).ceil().max(1.0) as usize; let h = dt / n as f32; for _ in 0..n { let (w, c) = if to != 0.0 { (78.0, 0.55) } else { (62.0, 0.30) }; self.v += (w * w * (to - self.at) - 2.0 * c * w * self.v) * h; self.at += self.v * h; } self.at = self.at.clamp(-0.30, 0.30); }
    pub(super) fn mirror(&mut self) { self.at = -self.at; self.v = -self.v; self.load = -self.load; self.toe.x = -self.toe.x; self.aside = -self.aside; self.turned = -self.turned; self.fly.0.x = -self.fly.0.x; if let Some(q) = &mut self.from { q.0.x = -q.0.x; } if let Some(q) = &mut self.last { q.x = -q.x; } }
}
impl Body {
    /// how far the blade is bent out of line, in metres
    pub fn flex(&self) -> f32 { self.rod.at }
    /// from the debug mode: how soft his stick is, how far he gives way when he is hit
    pub fn nature(&mut self, soft: f32, give: f32) { self.rod.soft = soft; self.shock.give = give; }
    /// the lower two thirds of the stick, as the picture needs them: bones 18 and 19
    pub fn bow(&self) -> [(M3, V3); 2] {
        let (m, o) = self.bones[17]; if self.rod.at == 0.0 || m.2.len() < 0.5 { return [(m, o); 2]; } let (a, b) = KNEES; let t = self.rod.at / ((1.45 - a) + (1.45 - b)); let (s, c) = t.sin_cos(); let r = M3(v3(c, 0.0, s), v3(0.0, 1.0, 0.0), v3(-s, 0.0, c));
        let (p, q) = (v3(0.0, 0.0, -a), v3(0.0, 0.0, -b)); let one = (m * r, o + m * (p - r * p)); let two = (one.0 * r, one.1 + one.0 * (q - r * q)); [one, two]
    }
    /// how much of the blade's way belongs to the shot just now
    pub(super) fn struck(&self) -> f32 { self.rod.on }
    /// The swing itself, after the springs of the pose: `puck` where it lies, as he sees it
    pub(super) fn swing(&mut self, m: &Skater, t: f32, puck: Option<V3>, dt: f32) {
        if self.guard || self.bare || self.free || falls(m.act) { self.rod.from = None; self.rod.on = 0.0; return; }
        let tip = v3(self.pose[BX], self.pose[BY], self.pose[BZ]); let hand = v3(self.pose[TX], self.pose[TY], self.pose[TZ]);
        if m.act == Act::Wind { self.rod.last = puck; } else if m.act != Act::Shot { self.rod.last = None; }
        // for a wrist shot the blade does not leave the puck far behind
        if m.act == Act::Wind && let Some(c) = puck { let w = m.wind as f32; let most = 0.09 + 0.026 * w.min(11.0) + 0.24 * (w - 11.0).max(0.0); let d = tip - c; let l = d.len(); if most < 1.2 && l > most && self.rod.from.is_none() { let to = c + d * (most / l); let e = to - tip; let p = tip + e * (0.10 * dt * 60.0 / e.len().max(1e-4)).min(1.0); for (i, x) in [(BX, p.x), (BY, p.y), (BZ, p.z)] { self.pose[i] = x; self.speed[i] *= 0.5; } } }
        let tip = v3(self.pose[BX], self.pose[BY], self.pose[BZ]);
        if m.act == Act::Wind && m.letgo && let Some(c) = puck {
            let rel = m.release() as f32; let long = (rel * 0.62).clamp(2.6, 8.5); let left = rel - t; if left < long {
                let (from, _) = *self.rod.from.get_or_insert((tip, long)); let u = (1.0 - left / long).clamp(0.0, 1.0); let hard = (m.wind as f32 / 18.0).min(1.0); let ahead = (c - hand) * (1.0 / v2(c.x - hand.x, c.y - hand.y).len().max(0.3));
                // it meets the ice a hand's breadth before the puck and bends there; what the bend takes, the hands are ahead
                let bow = 0.06 + 0.18 * hard; let to = v3(c.x - 0.02 * ahead.x, c.y + 0.05 - bow * 0.45, -0.42 * hard); let (a, b) = (from - hand, to - hand); let (la, lb) = (a.len().max(0.3), b.len().max(0.3)); let (ua, ub) = (a * (1.0 / la), b * (1.0 / lb)); let k = mix(u, u * u, 0.55);
                // round the outside, past his skates, never over his head
                let um = v3(c.x.signum(), 0.15, -0.10).unit(); let d = (ua * (1.0 - k).powi(2) + um * (2.0 * k * (1.0 - k)) + ub * (k * k)).unit(); let mut p = hand + d * mix(la, lb, k); p.z = p.z.max(0.0); { let e = p - tip; let most = 0.42 * dt * 60.0; let l = e.len(); if l > most { p = tip + e * (most / l); } } let v = (p - tip) * (1.0 / dt.max(1e-3)); let l = v.len(); let v = if l > 24.0 { v * (24.0 / l) } else { v };
                for (i, (x, s)) in [(BX, (p.x, v.x)), (BY, (p.y, v.y)), (BZ, (p.z, v.z))] { self.pose[i] = x; self.speed[i] = s; } self.rod.fly = (v, u, if c.x > 0.0 { -1.0 } else { 1.0 }); self.rod.on = ease((u * 2.5).min(1.0)).min(self.rod.on + 0.30 * dt * 60.0); if p.z < 0.03 && u > 0.55 { self.rod.ice = 0.030; self.press(m, v, bow); }
            }
        } else if matches!(m.act, Act::Shot) && self.rod.from.is_some() {
            // through the puck it stays on the ice for a hand's breadth, then it comes up
            self.rod.on = (1.0 - t / 9.0).clamp(0.0, 1.0); let low = (1.0 - t / 3.5).max(0.0); self.pose[BZ] = mix(self.pose[BZ].max(0.0), 0.0, low); if low > 0.0 { self.speed[BZ] = self.speed[BZ].min(6.0 * (1.0 - low)); } if self.rod.on <= 0.0 { self.rod.from = None; }
        } else if m.act == Act::Shot && let Some(c) = self.rod.last {
            // let go at once: a snap of the wrists, the blade comes up to the puck and pushes it off
            if t < 2.2 { let to = v3(c.x - 0.03, c.y - 0.10, 0.0); let v = (to - tip) * 18.0; for (i, x, s) in [(BX, to.x, v.x), (BY, to.y, v.y), (BZ, 0.0, 0.0)] { self.pose[i] = mix(self.pose[i], x, 0.45); self.speed[i] = mix(self.speed[i], s, 0.7); } self.rod.on = (self.rod.on + 0.35).min(0.7); if t < 1.6 { self.rod.ice = 0.030; self.press(m, v3(v.x, v.y.min(-4.0), 0.0), 0.055); } } else { self.rod.last = None; }
        } else { self.rod.from = None; self.rod.on = (self.rod.on - dt * 8.0).max(0.0); if matches!(m.act, Act::Pass | Act::Saucer | Act::Tip) && t < 1.5 { let v = v3(self.speed[BX], self.speed[BY], 0.0); self.rod.ice = 0.022; self.press(m, v, 0.030); } }
        if self.rod.from.is_none() && m.act != Act::Shot && m.act != Act::Wind { self.rod.load *= 0.5; }
    }
    /// The boards are in the way: the stick swings round along them, to the side it points to already, and back when there is room again
    pub(super) fn along_boards(&mut self, dt: f32) {
        let mut to = 0.0; if let Some((n, d)) = self.wall && !self.bare && !self.free && self.seat < 0.01 {
            let hand = v2(self.pose[TX], self.pose[TY]); let e = v2(self.pose[BX], self.pose[BY]) - hand; let n = v2(n.x, n.y); let l = e.len(); let room = mix(0.15, 0.03, self.hold); let c = (n.dot(hand) + d - room).max(-0.12);
            if l > 0.15 && -n.dot(e) > c { let at = -n.dot(e) / l; let at = at.clamp(-1.0, 1.0).acos(); let side = (-n.x * e.y + n.y * e.x).signum(); let side = if self.rod.aside != 0.0 && at < 0.5 { self.rod.aside } else if at < 0.12 { if self.side < 0.0 { 1.0 } else { -1.0 } } else { side }; self.rod.aside = side; let want = (c / l).clamp(-0.6, 1.0).acos(); let now = (-n.x * e.y + n.y * e.x).atan2(-n.dot(e)); to = wrap(side * want - now); }
        }
        let gone = self.rod.turned; let fast = 0.34 * dt * 60.0; self.rod.turned = if to != 0.0 && (to.signum() == gone.signum() || gone == 0.0) && to.abs() > gone.abs() { gone + (to - gone).clamp(-fast, fast) } else { let back = (-dt / 0.13).exp(); let x = to + (gone - to) * back; if x.abs() < 0.004 && to == 0.0 { self.rod.aside = 0.0; 0.0 } else { x } };
        let a = self.rod.turned; if a == 0.0 { return; } let (s, c) = a.sin_cos(); let (hx, hy) = (self.pose[TX], self.pose[TY]); let (ex, ey) = (self.pose[BX] - hx, self.pose[BY] - hy); self.pose[BX] = hx + ex * c - ey * s; self.pose[BY] = hy + ex * s + ey * c;
    }
    /// the ice holds the blade back against the way it goes
    fn press(&mut self, m: &Skater, v: V3, bow: f32) { let x = self.bones[17].0.0; let k = v.dot(x); if k.abs() < 3.0 { return; } self.rod.load = -k.signum() * bow * m.card.power.clamp(0.7, 1.3) * (k.abs() / 4.0).min(1.0) * self.rod.soft; }
    pub(super) fn ring(&mut self, m: &Skater, face: f32, dt: f32) {
        let r = m.rap; if !self.rod.seen { self.rod.seen = true; self.rod.n = r.n; } if r.n != self.rod.n { self.rod.n = r.n; let f = V2::turned(face); let d = v2(r.v.x, r.v.z); let v = v3(d.dot(f.left()), -d.dot(f), r.v.y); self.rod.v += (v.dot(self.bones[17].0.0) * 0.75).clamp(-7.0, 7.0) * self.rod.soft; self.shock.rap(v); }
        self.rod.run(dt);
    }
    /// The blade does not roll over from one moment to the next, whatever way it points: in the air it stays as it was turned, on the ice it lies flat
    pub(super) fn roll(&mut self, s: V3, y: V3) -> V3 {
        // in the swing it flies with the face that will meet the puck ahead
        let (v, u, way) = self.rod.fly; let y = if self.act == Act::Wind && self.rod.from.is_some() { let x = (v - s * v.dot(s)).unit() * way; let q = (s * -1.0).cross(x); let k = ease((u - 0.72) / 0.28); let q = q * (1.0 - k) + y * k; if q.len() > 0.1 { q.unit() } else { y } } else { y };
        let was = self.rod.toe - s * self.rod.toe.dot(s); let was = if was.len() < 0.1 || self.guard { self.rod.toe = y; return y; } else { was.unit() }; let a = s.dot(was.cross(y)).atan2(was.dot(y)); let k = self.quick / 0.47; let most = mix(0.55, 0.035, ((s.z + 0.15) / 0.45).clamp(0.0, 1.0)).max(if self.hold > 0.5 { 1.2 } else { 0.70 * self.rod.on }) * k; let a = a.clamp(-most, most); let o = was * a.cos() + s.cross(was) * a.sin(); self.rod.toe = o.unit(); self.rod.toe
    }
    /// the shaft from the grip to the heel of the blade, seen from him: to his left, up, ahead
    pub fn rod_at(&self) -> Option<(V3, V3)> { let (m, o) = self.bones[17]; if m.2.len() < 0.5 || self.doll.is_some() { return None; } let f = |v: V3| v3(v.x, v.z, -v.y); Some((f(o + m * v3(0.0, 0.0, -0.25)), f(o + m * v3(self.rod.at, 0.0, -self.shaft)))) }
}
