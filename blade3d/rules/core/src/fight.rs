//! When tempers go: two men throw down sticks and gloves, box, get hold of each other, pull the jersey over the other's head,
//! throw him down. The rest stand round them, the referee waits his moment, goes between, and both sit for five minutes.
use crate::{game::*, law::*, math::*, rink::*};
/// what one of the two is doing
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Blow {
    /// stick and gloves go, fists come up; on his guard
    Square, Guard, Jab, Cross, Hook, Upper, Low, Block, Duck, Reach,
    /// struck: 0 the head goes back, 1 and 2 to a side, 3 into the ribs; and hardly on his feet any more
    Hurt(u8), Dizzy,
    /// holding on to each other: just so, a fist, the jersey over his head, round and down with him
    Hold, Pound, Pull, Swing, Flung, Shove,
    /// down; on top of him; the arms up
    Floor, Pin, Proud }
use Blow::*;
impl Blow {
    /// when it lands, how long it all takes, how far it goes, what it does, what it costs
    pub fn is(self) -> (u16, u16, f32, f32, f32) { match self { Jab => (6, 17, 1.34, 0.045, 0.03), Cross => (10, 27, 1.36, 0.095, 0.07), Hook => (11, 29, 1.24, 0.11, 0.08), Upper => (12, 32, 1.16, 0.14, 0.11), Low => (9, 25, 1.22, 0.065, 0.05), Pound => (9, 22, 9.0, 0.075, 0.05), Reach => (10, 24, 1.42, 0.0, 0.04), Pull => (30, 40, 9.0, 0.0, 0.08), Swing => (34, 52, 9.0, 0.0, 0.10), Shove => (6, 22, 9.0, 0.0, 0.03), _ => (0, 0, 0.0, 0.0, 0.0) } }
    pub fn blow(self) -> bool { matches!(self, Jab | Cross | Hook | Upper | Low | Pound) }
}
pub const NEAR: f32 = 0.80; const RANGE: f32 = 1.01;
/// sticks and gloves that lie about: 1 the stick, 2 the left glove, 4 the right one
pub const STICK: u8 = 1; pub const BARE: u8 = 7;
#[derive(Clone, Debug)]
pub struct Fight {
    /// the blue one and the red one; ticks since the whistle, 0 while they still skate at each other
    pub men: [usize; 2], pub t: u32, wait: u16,
    /// what each can still take, and how much breath he has: 1 to 0
    pub tough: [f32; 2], pub wind: [f32; 2], pub hits: [u32; 2],
    /// have hold of each other; who is getting the better of it, 1 blue, -1 red
    pub held: bool, pub tug: f32, turn: f32, long: u16, rest: [u16; 2], plan: [u16; 2],
    /// who lies on the ice, and for how long it has been over
    pub down: Option<usize>, pub over: u16 }
impl Game {
    /// may they, and does it come to it by itself?
    pub fn fights(&mut self, on: bool) { self.law.fights = on; if !on { self.law.grudge = None; } }
    fn may(&self) -> bool { self.law.fights && self.full && self.law.fight.is_none() && self.law.solo.is_none() && self.pause == 0 && self.draw == 0 && self.on_ice(0) > 3 && self.on_ice(1) > 3 && (self.time.len == 0 || self.time.clock > 600) }
    /// after a hard check, a held arm, a stick between the skates
    pub(crate) fn temper(&mut self, by: usize, on: usize, hard: f32) {
        if !self.law.fights || self.men[by].team == self.men[on].team || self.men[by].role == 0 || self.men[on].role == 0 { return; } self.law.grudge = Some((by, on, 480));
        let q = 0.034 * (hard / 9.0).clamp(0.5, 1.6) * (self.men[by].card.rough + self.men[on].card.rough) * 0.5 * if self.law.fought == 0 { 1.0 } else { 0.25 }; if self.dice.next() < q { self.law.hot = true; }
    }
    /// whom of the others you could have it out with just now
    pub fn dare(&self) -> Option<usize> {
        self.law.grudge?; let y = &self.men[self.you]; if self.holder == Some(self.you) || !self.may() || y.role == 0 || !y.free() || y.team != 0 { return None; }
        (0..self.men.len()).filter(|k| { let m = &self.men[*k]; m.team == 1 && m.role != 0 && m.free() && (m.p - y.p).len() < 4.2 }).min_by(|a, b| (self.men[*a].p - y.p).len().total_cmp(&(self.men[*b].p - y.p).len()))
    }
    pub(crate) fn tempers(&mut self) {
        if let Some((by, on, t)) = self.law.grudge {
            self.law.grudge = if t > 1 { Some((by, on, t - 1)) } else { self.law.hot = false; None };
            if self.men[self.you].pad.held & !self.men[self.you].before & F != 0 && let Some(k) = self.dare() { self.square_up(self.you, k); return; }
            // he or the nearest of his mates
            if self.law.hot && self.may() && self.men[by].free() { let team = self.men[on].team; let at = self.men[by].p; let who = (0..self.men.len()).filter(|k| { let m = &self.men[*k]; m.team == team && m.role != 0 && !m.banned && m.free() && !m.leaving && ((m.p - at).len() < 7.0) }).min_by(|a, b| (self.men[*a].p - at).len().total_cmp(&(self.men[*b].p - at).len())); if let Some(k) = who { self.square_up(by, k); } }
        }
    }
    /// they are going to fight: the whistle goes, nobody else touches them
    pub fn square_up(&mut self, a: usize, b: usize) {
        let (a, b) = if self.men[a].team == 0 { (a, b) } else { (b, a) }; self.law.grudge = None; self.law.hot = false; self.law.wait = None; self.law.dump = None; self.law.iced = false; self.law.fought += 1; self.draw = 0; self.pause = 0; self.walk = 0;
        self.law.fight = Some(Fight { men: [a, b], t: 0, wait: 0, tough: [1.0; 2], wind: [1.0; 2], hits: [0; 2], held: false, tug: 0.0, turn: 0.0, long: 0, rest: [0; 2], plan: [30; 2], down: None, over: 0 });
        self.aim = None; self.holder = None; self.to = None; self.you = a; for m in self.men.iter_mut() { m.leaving = false; m.wind = 0; if m.act == Act::Wind { m.go(Act::Free); } } for i in [a, b] { self.men[i].go(Act::Free); self.men[i].hood = 0.0; self.men[i].back = false; } self.official.go(Act::Free); self.say(Tell::Whistle, 1.0, 0); self.say(Tell::Dare, 0.0, a);
    }
    /// one tick of it; the clock stands
    pub(crate) fn brawl(&mut self, pad: Pad, alone: bool) {
        let mut f = self.law.fight.take().unwrap(); let [a, b] = f.men; let puck = &mut self.puck; puck.v = v3(puck.v.x * 0.97, puck.v.y, puck.v.z * 0.97); { let mut t = vec![]; puck.step(TICK, &mut t); puck.netted = 0; }
        for k in 0..2 { let i = f.men[k]; self.men[i].pad = if k == 0 && !alone { pad } else { self.mind(&mut f, k) }; }
        if f.t == 0 { self.close_in(&mut f); } else {
            f.t += 1; for k in 0..2 { self.fighter(&mut f, k); } self.footing(&mut f);
        }
        self.ring(&f); self.drift(&f); self.between_them(&mut f);
        for k in 0..2 { let m = &mut self.men[f.men[k]]; m.gone = 1.0 - f.tough[k]; m.wobble = f.held; }
        if f.over > 250 { self.settle(&f); return; }
        let _ = (a, b); self.law.fight = Some(f);
    }
    /// still with their sticks, straight at each other
    fn close_in(&mut self, f: &mut Fight) {
        f.wait += 1; let [a, b] = f.men; let d = self.men[b].p - self.men[a].p; let l = d.len();
        for (i, d) in [(a, d), (b, -d)] { let u = d.unit(); let m = &mut self.men[i]; let go = (l - 1.9).max(0.0).min(4.5) * 1.6; m.v = m.v + (u * go - m.v) * 0.07; m.p += m.v * TICK; m.t = m.t.saturating_add(1); let q = wrap(u.angle() - m.face); m.face = wrap(m.face + q.clamp(-0.10, 0.10)); m.drive = m.face; m.turning = mix(m.turning, 0.0, 0.2); m.push = if l > 3.0 { 0.7 } else { 0.0 }; if m.push > 0.0 { m.beat += (0.95 + 0.040 * m.v.len()) * TICK; } }
        self.inside(f); if l < 2.15 && (self.men[a].v - self.men[b].v).len() < 2.6 || f.wait > 300 { f.t = 1; for i in [a, b] { let m = &mut self.men[i]; m.push = 0.0; m.kind = (f.wait & 1) as u8; m.go(Act::Fight(Square)); } self.say(Tell::Dare, 1.0, a); }
    }
    fn inside(&mut self, f: &Fight) { for i in f.men { let m = &mut self.men[i]; let (d, inw) = wall(m.p); if d < 0.62 { m.p += inw * (0.62 - d); let q = -m.v.dot(inw); if q > 0.0 { m.v += inw * q; } } for s in [-1.0f32, 1.0] { let c = v2(s * (GOAL + 0.3), 0.0); let e = m.p - c; if e.len() < 1.7 { m.p = c + e.unit() * 1.7; } } } }
    /// what the computer would do in his place
    fn mind(&mut self, f: &mut Fight, k: usize) -> Pad {
        let (i, o) = (f.men[k], f.men[1 - k]); let d = self.men[o].p - self.men[i].p; let l = d.len(); let u = d.unit(); let mut p = Pad::default(); let Act::Fight(now) = self.men[i].act else { return p; }; if f.down.is_some() || f.over > 0 { return p; } let theirs = self.men[o].act; let r = self.dice.next(); let q = self.dice.next();
        f.plan[k] = f.plan[k].saturating_sub(1); let side = u.left() * if (f.t / 150 + k as u32) % 2 == 0 { 1.0 } else { -1.0 };
        match now {
            Guard => {
                p.stick = if l > 1.30 { u * 0.9 + side * 0.3 } else if l < 0.98 { -u * 0.7 + side * 0.5 } else { side * 0.45 };
                if let Act::Fight(b) = theirs && b.blow() && self.men[o].t < 4 && r < 0.10 { p.stick = -u; p.held = A; return p; }
                if f.plan[k] == 0 && l < 1.42 { f.plan[k] = (14.0 + 46.0 * q * (1.4 - f.wind[k])) as u16; if r < 0.36 { p.held = B; p.stick = v2(0.0, 0.0); } else if r < 0.46 { p.held = B; p.stick = -u; } else if r < 0.64 { p.held = C; p.stick = u; } else if r < 0.76 { p.held = C; p.stick = side; } else if r < 0.84 { p.held = C; p.stick = -u; } else { p.held = A; p.stick = u; } } }
            Hold => { p.stick = side; if f.plan[k] == 0 { f.plan[k] = (16.0 + 34.0 * q) as u16; let ahead = f.tug * if k == 0 { 1.0 } else { -1.0 }; p.held = if self.men[o].hood < 0.5 && r < 0.62 { B } else if r > 0.93 - 0.10 * ahead.max(0.0) - if f.long > 300 { 0.3 } else { 0.0 } { A } else { C }; } if self.men[i].hood > 0.3 { p.held = if f.t % 14 == 0 { B } else { 0 }; } }
            _ => {}
        } p
    }
    /// one of the two: what he presses, and what comes of what he does
    fn fighter(&mut self, f: &mut Fight, k: usize) {
        let (i, o) = (f.men[k], f.men[1 - k]); let sg = if k == 0 { 1.0 } else { -1.0 }; let Act::Fight(now) = self.men[i].act else { return; }; self.men[i].t += 1; let t = self.men[i].t; let d = self.men[o].p - self.men[i].p; let l = d.len(); let u = d.unit(); let hit = self.men[i].pad.held & !self.men[i].before; let stick = self.men[i].pad.stick; let to = stick.dot(u);
        f.wind[k] = (f.wind[k] + 0.0016).min(1.0); f.rest[k] = f.rest[k].saturating_sub(1); let set = |g: &mut Game, i: usize, b: Blow| g.men[i].go(Act::Fight(b)); let done = now.is().1; let end = f.over > 0 || f.down.is_some();
        match now {
            Square => {
                let late = if k == 0 { 0 } else { 7 }; for (at, bit) in [(13, 1u8), (27, 2), (38, 4)] { if t == at + late && self.men[i].kit & bit == 0 { self.men[i].kit |= bit; self.say(Tell::Gear, bit as f32, i); } }
                if t > 66 + late { set(self, i, Guard); }
            }
            Guard | Hold if f.down == Some(1 - k) => set(self, i, Proud),
            Guard if !end && f.rest[k] == 0 => {
                let side = stick.dot(u.left()).abs(); let b = if hit & C != 0 { if to < -0.35 { Upper } else if side > 0.5 { Hook } else if to > 0.35 { Cross } else { self.men[i].kind = self.men[i].kind.wrapping_add(1); if self.men[i].kind & 1 == 0 { Cross } else { Hook } } } else if hit & B != 0 { if to < -0.35 { Low } else { Jab } } else if hit & A != 0 { if to < -0.35 { Duck } else { Reach } } else { return; };
                f.wind[k] = (f.wind[k] - b.is().4).max(0.0); set(self, i, b); self.say(Tell::Swing, b.is().3 * 10.0, i);
            }
            Hold if !end => {
                f.tug = (f.tug + sg * 0.0022 * (self.strong(i) - self.strong(o)) + 0.012 * self.dice.both()).clamp(-1.0, 1.0);
                if self.men[i].hood > 0.0 { if hit != 0 { self.men[i].hood -= 0.10; if self.men[i].hood < 0.55 { self.men[i].hood = 0.0; self.say(Tell::Rip, 0.4, i); f.tug = 0.0; } } return; }
                if hit & C != 0 { f.wind[k] = (f.wind[k] - Pound.is().4).max(0.0); set(self, i, Pound); self.men[i].kind = self.men[i].kind.wrapping_add(1); self.say(Tell::Swing, 0.7, i); }
                else if hit & B != 0 { f.tug += sg * (0.16 + 0.12 * self.dice.next()) * self.strong(i) * (0.5 + 0.5 * f.wind[k]); f.wind[k] = (f.wind[k] - 0.025).max(0.0); if f.tug * sg > 0.52 && self.men[o].hood == 0.0 && self.men[o].act == Act::Fight(Hold) { set(self, i, Pull); self.say(Tell::Rip, 1.0, o); f.tug = sg * 0.4; } }
                else if hit & A != 0 { if f.tug * sg > 0.45 || f.tough[1 - k] < 0.35 || self.men[o].hood > 0.5 { set(self, i, Swing); set(self, o, Flung); self.men[i].kind = (self.dice.next() < 0.5) as u8; self.men[o].kind = self.men[i].kind; self.say(Tell::Hold, 1.0, i); } else { set(self, i, Shove); } }
            }
            Pound if f.held && t >= done => set(self, i, Hold),
            Pull => { let q = ease((t as f32 - 7.0) / 24.0); self.men[o].hood = self.men[o].hood.max(q); if t >= done { set(self, i, Hold); } }
            Swing => { if t == 34 { f.tough[1 - k] = (f.tough[1 - k] - 0.25).max(0.0); set(self, o, Floor); f.down = Some(1 - k); f.held = false; self.say(Tell::Fall, 9.0, o); } if t >= done { let r = self.dice.next(); set(self, i, if r < 0.55 { Pin } else { Proud }); } }
            Pin => { if t == 16 || t == 40 { self.say(Tell::Punch, 0.8, o); } if t > 96 { set(self, i, Proud); } }
            Shove if t == 6 => { f.held = false; f.long = 0; for (q, s) in [(o, 1.0), (i, -0.7)] { self.men[q].v += u * (2.6 * s); } if self.men[o].hood < 0.5 { set(self, o, Hurt(0)); } self.say(Tell::Bump, 6.0, i); }
            Reach if t == 10 => { let safe = matches!(self.men[o].act, Act::Fight(Guard | Block | Hurt(_) | Dizzy | Jab | Reach)); if l < 1.42 && safe { f.held = true; f.long = 0; f.tug = sg * 0.12; f.turn = 0.0; for q in [i, o] { set(self, q, Hold); } self.say(Tell::Hold, 1.0, i); } }
            Hurt(_) if t > 17 => set(self, i, if f.held { Hold } else { Guard }),
            Dizzy if t > 62 => set(self, i, Guard), Block if t > 12 => set(self, i, Guard), Duck if t > 22 => set(self, i, Guard),
            _ if done > 0 && t >= done => { set(self, i, if f.held { Hold } else { Guard }); f.rest[k] = (3.0 + 15.0 * (1.0 - f.wind[k])) as u16; }
            _ => {}
        }
        if now.blow() && t == now.is().0 { self.lands(f, k, now, l); }
    }
    fn strong(&self, i: usize) -> f32 { let c = &self.men[i].card; (0.45 * c.weight / 90.0 + 0.30 * c.power + 0.25 * c.check).clamp(0.7, 1.4) }
    fn lands(&mut self, f: &mut Fight, k: usize, b: Blow, l: f32) {
        let (i, o) = (f.men[k], f.men[1 - k]); let (_, _, far, harm, _) = b.is(); let Act::Fight(his) = self.men[o].act else { return; }; let r = self.dice.next(); let back = { let d = self.men[i].p - self.men[o].p; self.men[o].pad.stick.dot(d.unit()) < -0.35 };
        if l > far || f.down.is_some() || matches!(his, Floor | Flung) || his == Duck && !matches!(b, Upper | Low) { self.say(Tell::Miss, 1.0, i); return; }
        let u = (self.men[o].p - self.men[i].p).unit(); let ready = matches!(his, Guard | Block) && !f.held && self.men[o].hood < 0.3; if ready && r < if back { 0.75 } else if b == Low { 0.15 } else { 0.32 } { f.tough[1 - k] -= harm * 0.12; self.men[o].go(Act::Fight(Block)); self.men[o].v += u * 0.5; self.say(Tell::Block, 6.0, o); return; }
        let harm = harm * self.strong(i) / self.strong(o) * (0.55 + 0.45 * f.wind[k]) * if self.men[o].hood > 0.5 { 1.5 } else if his.blow() || his == Reach { 1.25 } else { 1.0 }; f.tough[1 - k] = (f.tough[1 - k] - harm).max(0.0); f.hits[k] += 1; self.say(Tell::Punch, harm * 10.0, o);
        if matches!(his, Pull | Swing) { return; } // he does not let go for that
        self.men[o].v += u * if f.held { 0.0 } else { 0.7 + harm * 7.0 };
        if f.tough[1 - k] <= 0.0 { f.held = false; f.down = Some(1 - k); self.men[o].kind = matches!(b, Hook) as u8; self.men[o].go(Act::Fight(Floor)); self.men[o].v = u * 1.6; self.say(Tell::Fall, 10.0, o); return; }
        let kind = match b { Hook => 1, Low => 3, Jab | Cross => 0, Pound => if self.men[i].kind & 1 == 0 { 2 } else { 0 }, _ => 0 }; let swim = !f.held && harm > 0.085 && self.dice.next() < 0.28 + 0.4 * (1.0 - f.tough[1 - k]); self.men[o].go(Act::Fight(if swim { Dizzy } else { Hurt(kind) }));
    }
    /// how they move about: round each other, or as one piece
    fn footing(&mut self, f: &mut Fight) {
        let [a, b] = f.men; let d = self.men[b].p - self.men[a].p; let l = d.len().max(1e-3); let u = d * (1.0 / l); let now = |g: &Game, i: usize| if let Act::Fight(b) = g.men[i].act { b } else { Guard };
        if f.held { // round and round, now this way, now that
            f.long += 1; let mid = (self.men[a].p + self.men[b].p) * 0.5; let v = (self.men[a].v + self.men[b].v) * 0.5; let pull = |m: &Skater, u: V2| m.pad.stick.dot(u.left()); let want = 0.7 * (pull(&self.men[a], u) + pull(&self.men[b], -u)) + 0.9 * (f.t as f32 * 0.021).sin(); f.turn += (want - f.turn) * 0.05;
            let (x, y) = (now(self, a), now(self, b)); let mut gap = NEAR; if x == Swing || y == Swing { let k = if x == Swing { a } else { b }; let t = self.men[k].t as f32; let e = if self.men[k].kind == 0 { 1.0 } else { -1.0 }; f.turn = e * 5.2 * (ease(t / 14.0) - 0.75 * ease((t - 20.0) / 16.0)); gap = NEAR + 0.26 * ease(t / 24.0); }
            let at = u.angle() + f.turn * TICK; let u = V2::turned(at); let l = l + (gap - l) * 0.14; let push = (self.men[a].pad.stick + self.men[b].pad.stick) * 0.6; let v = v + (push - v) * 0.04; let mid = mid + v * TICK; for (i, s) in [(a, -0.5), (b, 0.5)] { let m = &mut self.men[i]; m.v = v; m.p = mid + u * (l * s); let q = wrap((u * -s).angle() - m.face); m.face = wrap(m.face + q.clamp(-0.12, 0.12)); m.drive = m.face; m.turning = 0.0; }
            if f.long > 620 && f.down.is_none() && x == Hold && y == Hold { self.men[a].go(Act::Fight(Shove)); }
        } else {
            for (k, u) in [(0, u), (1, -u)] {
                let i = f.men[k]; let what = now(self, i); let m = &mut self.men[i]; let stick = m.pad.stick; let mut want = v2(0.0, 0.0); if what == Guard && stick.len() > 0.3 { let s = stick * (1.0 / stick.len().max(1.0)); want = u * (s.dot(u) * 1.5) + u.left() * (s.dot(u.left()) * 1.25); }
                if matches!(what, Guard | Square | Block) && l > 1.75 { want += u * ((l - 1.75) * 1.2); }
                let slip = if matches!(what, Floor | Flung) { 0.04 } else { 0.10 }; m.v = m.v + (want - m.v) * slip; m.p += m.v * TICK; let q = wrap(u.angle() - m.face); if !matches!(what, Floor | Pin | Proud | Flung) && f.down != Some(1 - k) { let n = q.clamp(-0.09, 0.09); m.face = wrap(m.face + n); m.turning = 0.0; } m.drive = m.face;
                // a blow is thrown from the right distance: half a step in or out while it is on its way
                if (what.blow() || what == Reach) && m.t < what.is().0 && l < what.is().2 + 0.10 { let e = (l - if what == Upper || what == Reach { 0.93 } else { RANGE }).clamp(-0.34, 0.30); m.p += u * (e * 0.20); }
            }
            let d = self.men[b].p - self.men[a].p; let l = d.len().max(1e-3); let least = if f.down.is_some() { 0.0 } else { 0.88 }; if l < least { let e = d * ((least - l) * 0.5 / l); self.men[a].p += -e; self.men[b].p += e; }
            // on top of him: down on his knees beside the chest; otherwise he makes room
            if let Some(k) = f.down { let (w, o) = (f.men[1 - k], f.men[k]); let (p, face) = (self.men[o].p, self.men[o].face); let h = V2::turned(face); let e = if (self.men[w].p - p).dot(h.left()) >= 0.0 { 1.0 } else { -1.0 }; let pin = self.men[w].act == Act::Fight(Pin); let m = &mut self.men[w]; if pin { let to = p - h * 0.42 + h.left() * (0.62 * e); let q = ease(m.t as f32 / 12.0) * 0.2; m.p = m.p.mix(to, q); let a = wrap((h.left() * -e).angle() - m.face); m.face = wrap(m.face + a * q); m.v = v2(0.0, 0.0); } else { let d = m.p - (p - h * 0.25); let l = d.len(); if l < 1.5 && l > 1e-3 { m.v += d * (0.10 / l); } } m.drive = m.face; }
        }
        self.inside(f);
    }
    /// the others keep their distance and look on
    fn ring(&mut self, f: &Fight) {
        let c = (self.men[f.men[0]].p + self.men[f.men[1]].p) * 0.5; let mut n = [0.0f32; 2]; let home = if c.len() > 2.0 { (-c).angle() } else { 0.0 };
        for i in 0..self.men.len() {
            if f.men.contains(&i) { continue; } if self.men[i].role == 0 { self.men[i].v = v2(0.0, 0.0); crate::keeper::tend(self, i); continue; } if self.men[i].outside() || self.men[i].banned { self.skate(i); continue; }
            let m = &mut self.men[i]; let t = m.team as usize; let s = m.attack(); let a = home + s * -(0.62 + 0.42 * n[t]); n[t] += 1.0; let mut to = c + V2::turned(a) * (6.0 + 0.7 * (i % 3) as f32); let (d, inw) = wall(to); if d < 1.0 { to += inw * (1.0 - d); } let d = to - m.p; let l = d.len(); m.pad = Pad::default();
            if l > 2.6 { m.pad.stick = d * (0.75 / l); } else { m.v = m.v + (d * 1.1 - m.v) * 0.08; if m.act == Act::Stop { m.go(Act::Free); } let q = wrap((c - m.p).angle() - m.face); m.face = wrap(m.face + q.clamp(-0.06, 0.06)); m.drive = m.face; } self.skate(i);
            // round them, not through
            let m = &mut self.men[i]; let d = m.p - c; let l = d.len(); if l < 3.4 && l > 1e-3 { m.p += d * ((3.4 - l) * 0.10 / l); }
            let e = self.eye; aside(&mut self.men[i], c, e);
        }
        let n = self.told.len(); for i in 0..self.men.len() { for k in i + 1..self.men.len() { if f.men.contains(&i) || f.men.contains(&k) { continue; } let d = self.men[k].p - self.men[i].p; let l = d.len(); if l < 1.12 && l > 1e-3 && !self.men[i].outside() && !self.men[k].outside() { let e = d * ((1.12 - l) * 0.5 / l); self.men[i].p += -e; self.men[k].p += e; } } } self.told.truncate(n);
    }
    /// the referee: circles, goes in when one is down or when it takes too long
    /// in front of the goal there is no room: they drag each other out to open ice
    fn drift(&mut self, f: &Fight) {
        if f.t < 40 || f.down.is_some() || f.over > 0 { return; } let c = (self.men[f.men[0]].p + self.men[f.men[1]].p) * 0.5; let (x, near) = (c.x.abs(), 1.0 - ((c.y.abs() - 3.5) / 2.0).clamp(0.0, 1.0)); let k = near * ((x - 19.5) / 1.5).clamp(0.0, 1.0); if k <= 0.0 { return; }
        // behind the goal line first past the post
        let to = if x > 25.5 { v2(0.0, if c.y < 0.0 { -1.0 } else { 1.0 }) } else { v2(-c.x.signum(), 0.0) }; let soft = ((f.t - 40) as f32 / 40.0).min(1.0); for i in f.men { self.men[i].p += to * (0.024 * k * soft); }
    }
    fn between_them(&mut self, f: &mut Fight) {
        let [a, b] = f.men; let c = (self.men[a].p + self.men[b].p) * 0.5; let u = (self.men[b].p - self.men[a].p).unit(); let mut side = u.left(); if side.dot(c) < 0.0 { side = -side; } if c.len() < 1.0 { side = if (self.official.p - c).dot(u.left()) > 0.0 { u.left() } else { -u.left() }; }
        // opposite the picture, and there he gets round behind, never across it
        if let Some(e) = self.eye { let away = (c - e).unit(); side = if u.left().dot(away) > 0.0 { u.left() } else { -u.left() }; let now = (self.official.p - c).unit(); if now.dot(side) < 0.3 { let turn = now.left(); side = (now * 0.55 + if turn.dot(away) > 0.0 { turn } else { -turn }).unit(); } }
        let wait = if let Some(k) = f.down { if self.men[f.men[1 - k]].act == Act::Fight(Proud) { 24 } else { u16::MAX } } else { 0 };
        if f.over > 0 || f.down.is_some() && wait != u16::MAX { f.over += 1; } else if f.down.is_none() && f.t > 60 * 34 { let still = f.men.iter().all(|i| matches!(self.men[*i].act, Act::Fight(Guard | Hold))); if still { if f.held { self.men[a].go(Act::Fight(Shove)); } f.over = 1; self.say(Tell::Whistle, 1.0, 0); } }
        if f.over == 40 && f.down.is_some() { self.say(Tell::Whistle, 1.0, 0); }
        // nobody is down: both have had enough
        if f.over == 70 && f.down.is_none() { let k = if f.tough[0] >= f.tough[1] { 0 } else { 1 }; if self.men[f.men[k]].act == Act::Fight(Guard) { self.men[f.men[k]].go(Act::Fight(Proud)); } }
        if f.over == 80 && let Some(k) = f.down { let m = &mut self.men[f.men[k]]; m.go(Act::Down { back: true }); m.t = 40; m.hood = 0.0; } if f.over > 80 { for i in f.men { if matches!(self.men[i].act, Act::Down { .. } | Act::Rise { .. } | Act::Free) { let v = self.men[i].v; self.men[i].pad = Pad::default(); self.skate(i); if self.men[i].act == Act::Free { self.men[i].v = v * 0.96; } } } }
        let far = if f.over > 0 { 1.25 } else { 2.7 }; let mut to = if f.over > 0 && f.down.is_none() { c } else { c + side * far }; if f.over > 0 && f.down.is_none() && (self.men[a].p - self.men[b].p).len() < 1.9 { for (i, s) in [(a, -1.0), (b, 1.0)] { self.men[i].v += u * (s * 0.06); } to = c + side * 0.75; } let (d, inw) = wall(to); if d < 0.7 { to += inw * (0.7 - d); }
        let mut o = std::mem::replace(&mut self.official, Skater::new(2, v2(0.0, 0.0), 0.0, REFEREE)); o.was = (o.p, o.face); o.before = 0; let d = to - o.p; let l = d.len(); o.t = o.t.saturating_add(1); if l > 3.0 { o.pad.stick = d * (1.0 / l); } else { o.pad.stick = v2(0.0, 0.0); let w = d * 1.7; let w = if w.len() > 3.0 { w.unit() * 3.0 } else { w }; o.v = o.v + (w - o.v) * 0.08; }
        let n = self.told.len(); self.men.push(o); let k = self.men.len() - 1; self.skate(k); let mut o = self.men.pop().unwrap(); self.told.truncate(n); if l <= 3.0 { let q = wrap((c - o.p).angle() - o.face); if q.is_finite() { o.face = wrap(o.face + q.clamp(-0.08, 0.08)); o.drive = o.face; } } for i in 0..self.men.len() { let d = o.p - self.men[i].p; let l = d.len(); if l < 0.95 && l > 1e-3 && !self.men[i].outside() { o.p += d * ((0.95 - l) * 0.3 / l); } } let e = self.eye; aside(&mut o, c, e); self.official = o;
    }
    /// it is over: five minutes for both, and a face-off on the nearest spot
    fn settle(&mut self, f: &Fight) {
        let long = self.minor() * 5 / 2; let won = f.down.map(|k| 1 - k); if let Some(k) = won { self.law.bouts[k] += 1; } let first = f.men[won.unwrap_or(0)];
        for i in f.men { let t = self.men[i].team; self.law.count[t as usize] += 1; let m = &mut self.men[i]; m.banned = true; m.leaving = false; m.hood = 0.0; m.gone = 0.0; m.wobble = false; m.pad = Pad::default(); if !matches!(m.act, Act::Down { .. } | Act::Rise { .. }) { m.go(Act::Free); } self.law.serving.push(Serve { who: i, foul: FIGHTING, left: long }); self.places(t); }
        self.anybody(); self.pause = 0; let at = dot(self.puck.flat()); self.say(Tell::Penalty, FIGHTING as f32, first); self.whistle(FIGHTING, first, at, 230);
    }
}

/// out of the way between the picture and the two
fn aside(m: &mut Skater, c: V2, eye: Option<V2>) {
    let Some(e) = eye else { return }; let w = e - c; let far = w.len(); if far < 0.5 { return; } let w = w * (1.0 / far); let d = m.p - c; let on = d.dot(w); let q = w.left(); let off = d.dot(q);
    if on > 0.3 && on < far + 1.2 && off.abs() < 1.7 { let push = q * (if off < 0.0 { -1.0 } else { 1.0 } * (1.7 - off.abs()) * 0.07); m.p += push; if m.v.dot(push) < 0.0 { m.v = m.v * 0.92; } }
}
