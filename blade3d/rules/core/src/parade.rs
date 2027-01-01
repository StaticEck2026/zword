//! Before the first face-off: the visitors stand on their blue line in the dark, the gate behind the goal opens, and the home team comes
//! out one by one, round the goal, along the boards, a bend through its own end and on to its line. After that it begins as always.
use crate::{game::*, law::BLUE, math::*};
/// when the gate opens, when the first comes out, how long till the next, how long they stand there at the end
pub const GATE: u32 = 75; pub const FIRST: u32 = 135; pub const NEXT: u32 = 50; const STAND: u32 = 75;
/// who comes when: the goalkeeper, both pairs, the captain last
pub const ORDER: [u8; 6] = [0, 1, 2, 3, 5, 4];
#[derive(Clone, Debug)]
pub struct Parade { pub t: u32, ways: Vec<(usize, Vec<V2>, f32)>, pub still: u32 }
impl Parade {
    /// how many are out, and who came last
    pub fn out(&self) -> (usize, Option<usize>) { let n = if self.t < FIRST { 0 } else { (((self.t - FIRST) / NEXT) as usize + 1).min(self.ways.len()) }; (n, n.checked_sub(1).map(|k| self.ways[k].0)) }
}
/// on his line, facing the others
pub fn stand(way: f32, n: usize) -> V2 { v2(-way * (BLUE + 0.35), -4.75 + 1.9 * n as f32) }
/// through points at even steps of five centimetres
fn smooth(p: &[V2]) -> Vec<V2> {
    let mut o = vec![]; let n = p.len(); for k in 0..n - 1 { let a = if k == 0 { p[0] + (p[0] - p[1]) } else { p[k - 1] }; let d = if k + 2 < n { p[k + 2] } else { p[k + 1] + (p[k + 1] - p[k]) }; let (b, c) = (p[k], p[k + 1]);
        for i in 0..40 { let t = i as f32 / 40.0; let (t2, t3) = (t * t, t * t * t); o.push((b * 2.0 + (c - a) * t + (a * 2.0 - b * 5.0 + c * 4.0 - d) * t2 + (b * 3.0 - a - c * 3.0 + d) * t3) * 0.5); } } o.push(p[n - 1]);
    let mut e = vec![o[0]]; let mut left = 0.05; for w in o.windows(2) { let d = w[1] - w[0]; let l = d.len(); let mut at = left; while at <= l { e.push(w[0] + d * (at / l)); at += 0.05; } left = at - l; } e
}
impl Game {
    pub fn enter(&mut self) {
        if !self.full || self.men.len() < 12 { return; } let s = self.way(0); let mut ways = vec![]; let mut n = 0;
        for i in 0..self.men.len() { let m = &mut self.men[i]; m.go(Act::Free); m.v = v2(0.0, 0.0); m.push = 0.0; m.turning = 0.0; if m.team == 1 { let k = ORDER.iter().position(|q| *q == m.role).unwrap_or(0); m.p = stand(-s, k); m.face = if s > 0.0 { std::f32::consts::PI } else { 0.0 }; } else { m.p = v2(37.5, 0.0); m.face = std::f32::consts::PI; } m.drive = m.face; m.was = (m.p, m.face); }
        // the gate is always at the same end, whichever way they play
        for r in ORDER { let Some(i) = self.men.iter().position(|m| m.team == 0 && m.role == r) else { continue; }; let to = stand(s, n); n += 1;
            let end = if s > 0.0 { vec![v2(-5.0, 9.9), v2(-14.0, 6.6), v2(-17.0, 0.5), v2(-13.6, (to.y - 4.0).max(-7.5)), v2(-10.6, to.y - 0.25), to] } else { vec![v2(17.0, 6.0), v2(12.2, to.y + 1.0), to] };
            let mut p = vec![v2(37.5, 0.0), v2(33.5, 0.0), v2(30.9, 0.45), v2(29.0, 2.7), v2(26.2, 6.4), v2(20.0, 9.6)]; if s > 0.0 { p.push(v2(8.0, 10.3)); } p.extend(end); let p = smooth(&p); ways.push((i, p, 0.0)); }
        self.holder = None; self.draw = 0; self.pause = 2; self.party = None; self.parade = Some(Parade { t: 0, ways, still: 0 });
        let o = &mut self.official; o.p = v2(0.0, 0.86); o.face = -1.571; o.drive = o.face; o.was = (o.p, o.face); o.v = v2(0.0, 0.0); o.wind = 0; o.go(Act::Give); self.puck.p = v3(0.0, 1.15, 0.0); self.puck.v = v3(0.0, 0.0, 0.0); self.puck_was = self.puck.p;
    }
    /// enough: on with the face-off
    pub fn enter_done(&mut self) { if self.parade.take().is_some() { self.drop_puck(); } }
    pub(crate) fn parading(&mut self, skip: bool) {
        let mut q = self.parade.take().unwrap(); q.t += 1; self.pause = 2; self.official.t = 1; let s = self.way(0); let mut moving = false; let mut before: Option<(f32, f32)> = None; let ahead = if s > 0.0 { 0.0 } else { std::f32::consts::PI };
        for (n, (i, way, d)) in q.ways.iter_mut().enumerate() {
            let m = &mut self.men[*i]; m.t = m.t.saturating_add(1); if q.t < FIRST + NEXT * n as u32 { moving = true; continue; } let long = (way.len() - 1) as f32 * 0.05; let left = long - *d; let old = m.face;
            if left > 0.02 { moving = true; let was = m.v.len(); // he slows down before the bend and before his place
                let bend = { let at = |x: f32| way[((x / 0.05) as usize).min(way.len() - 1)]; let (a, b, c) = (at(*d), at(*d + 1.2), at(*d + 2.4)); wrap((c - b).angle() - (b - a).angle()).abs() / 1.2 };
                let top = if m.role == 0 { 7.8 } else { 8.6 }; let top = before.map_or(top, |(x, l)| if l > 9.0 && x - *d < 4.2 { (top as f32).min(7.8 + (x - *d - 3.4) * 2.0) } else { top }); let want = (top as f32).min((7.0 / bend.max(0.05)).sqrt().max(5.0)).min((2.0 * 4.4 * left).sqrt().max(0.35)); let v = was + (want - was).clamp(-7.5 * TICK, 7.0 * TICK); let v = v.max(0.3);
                *d = (*d + v * TICK).min(long); let k = *d / 0.05; let a = (k as usize).min(way.len() - 2); m.p = way[a].mix(way[a + 1], k - a as f32); let b = (a + 14).min(way.len() - 1); let dir = (way[b] - m.p).unit(); let dir = if dir.len() > 0.5 { dir } else { V2::turned(ahead) }; m.v = (way[a + 1] - way[a]).unit() * v;
                let to = if left < 1.6 { ahead } else { dir.angle() }; m.face = wrap(m.face + wrap(to - m.face).clamp(-0.13, 0.13)); m.push = if v < want + 0.05 && left > 9.0 { 1.0 } else { 0.0 }; let b = m.beat; if m.push > 0.0 { m.beat += (0.95 + 0.040 * v) * TICK; } if (b * 2.0) as i64 != (m.beat * 2.0) as i64 { self.told.push((Tell::Push, 1.0, *i)); } if m.act == Act::Free && left < 2.2 && v > 2.6 { m.go(Act::Stop); self.told.push((Tell::Spray, 5.0, *i)); } if m.act == Act::Stop && v < 1.4 { m.go(Act::Free); } }
            else { m.v = v2(0.0, 0.0); m.push = 0.0; if m.act == Act::Stop { m.go(Act::Free); } m.face = wrap(m.face + wrap(ahead - m.face).clamp(-0.08, 0.08)); }
            before = Some((*d, left)); m.drive = m.face; let w = wrap(m.face - old) / TICK; m.turning = mix(m.turning, w, 0.25); }
        if !moving { q.still += 1; } let over = q.still > STAND || skip && q.t > 20; self.parade = Some(q); if over { self.enter_done(); self.say(Tell::Whistle, 1.0, 0); }
    }
}
