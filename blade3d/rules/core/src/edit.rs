//! Changes to how the players move, made by hand in the game: for every move a few keys, each says at which frame how far
//! hips, skates, hands, blade, chest and head are put somewhere else than the game has them. Legs and arms follow as always.
use crate::{body::*, fight::Blow, game::*, keeper::Kind, math::*};
use std::sync::{RwLock, atomic::{AtomicBool, Ordering::Relaxed}};

#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Way { /// from nought back to nought
    Once, /// round and round
    Round, /// goes there and stays
    Stay }
use Way::*;
/// group, name, how many frames, how it goes on, what he does, which way; for a goalkeeper where the puck comes
pub struct Slot { pub group: &'static str, pub name: &'static str, pub len: u16, pub way: Way, pub act: Act, pub at: (f32, f32), pub kind: u8 }
const fn s(group: &'static str, name: &'static str, len: u16, way: Way, act: Act) -> Slot { Slot { group, name, len, way, act, at: (0.0, 0.5), kind: 0 } }
/// one of several ways to do the same thing
const fn w(group: &'static str, name: &'static str, len: u16, act: Act, kind: u8) -> Slot { Slot { group, name, len, way: Once, act, at: (0.0, 0.5), kind } }
const fn k(name: &'static str, len: u16, kind: Kind, x: f32, h: f32) -> Slot { Slot { group: "GOALKEEPER", name, len, way: Once, act: Act::Save(kind), at: (x, h), kind: 0 } }
const fn f(name: &'static str, b: Blow) -> Slot { s("FIGHTING", name, 30, Stay, Act::Fight(b)) }
const fn r(name: &'static str, n: u8) -> Slot { s("REFEREE", name, 60, Stay, Act::Sign(n)) }
pub static SLOTS: [Slot; 92] = [
    s("SKATING", "SKATING FORWARDS", 48, Round, Act::Free), s("SKATING", "SKATING BACKWARDS", 48, Round, Act::Free), s("SKATING", "GLIDING AND STANDING", 30, Stay, Act::Free), s("SKATING", "HOCKEY STOP", 24, Stay, Act::Stop), s("SKATING", "BURST OF SPEED", 26, Once, Act::Burst),
    s("SHOTS AND PASSES", "WINDING UP", 37, Stay, Act::Wind), s("SHOTS AND PASSES", "SHOT", 22, Once, Act::Shot), s("SHOTS AND PASSES", "BACKHAND", 22, Once, Act::Shot), s("SHOTS AND PASSES", "SHOT OFF BALANCE", 40, Once, Act::Shot), s("SHOTS AND PASSES", "PASS", 24, Once, Act::Pass), s("SHOTS AND PASSES", "LIFTING THE PUCK", 26, Once, Act::Flip), s("SHOTS AND PASSES", "SWATTING IT DOWN", 18, Once, Act::Swat), s("SHOTS AND PASSES", "FACE-OFF", 60, Stay, Act::Draw),
    s("CHECKS", "BODY CHECK", 24, Once, Act::Hit(0)), s("CHECKS", "POKE CHECK", 22, Once, Act::Poke), s("CHECKS", "HOOKING", 30, Once, Act::Hook), s("CHECKS", "GRABBING", 30, Once, Act::Grab), s("CHECKS", "HOLDING HIM", 40, Once, Act::Tug { stick: false }), s("CHECKS", "BEING HELD", 40, Once, Act::Held), s("CHECKS", "SHIELDING THE PUCK", 30, Stay, Act::Shield), s("CHECKS", "BOUNCING OFF", 24, Once, Act::Recoil), s("CHECKS", "STAGGERING", 24, Once, Act::Reel), s("CHECKS", "SPUN ROUND", 32, Once, Act::Spin),
    s("CHECKS", "UP FROM HIS BACK", 28, Once, Act::Rise { back: true }), s("CHECKS", "GETTING UP FROM HIS FRONT", 28, Once, Act::Rise { back: false }),
    s("OTHERS", "CELEBRATING", 170, Once, Act::Joy), s("OTHERS", "WITH THE CUP", 60, Stay, Act::Cup), s("OTHERS", "ON THE BENCH", 30, Stay, Act::Bench),
    f("SQUARING UP", Blow::Square), f("ON HIS GUARD", Blow::Guard), f("JAB", Blow::Jab), f("CROSS", Blow::Cross), f("HOOK", Blow::Hook), f("UPPERCUT", Blow::Upper), f("TO THE BODY", Blow::Low), f("BLOCKING", Blow::Block), f("DUCKING", Blow::Duck), f("REACHING", Blow::Reach), f("HOLDING ON", Blow::Hold), f("POUNDING", Blow::Pound), f("PULLING THE JERSEY", Blow::Pull), f("SHOVING", Blow::Shove), f("PROUD WINNER", Blow::Proud),
    s("GOALKEEPER", "READY", 30, Stay, Act::Free), k("BUTTERFLY", 34, Kind::Fly, 0.3, 0.1), k("KICK LEFT", 34, Kind::Kick(1), 0.8, 0.2), k("KICK RIGHT", 34, Kind::Kick(-1), -0.8, 0.2), k("STACKED PADS LEFT", 46, Kind::Stack(1), 1.2, 0.2), k("STACKED PADS RIGHT", 46, Kind::Stack(-1), -1.2, 0.2), k("GLOVE SAVE", 26, Kind::Glove, 0.95, 1.2), k("BLOCKER SAVE", 30, Kind::Block, -0.9, 1.15), k("AGAINST THE CHEST", 26, Kind::Body, 0.0, 1.0), k("STICK LEFT", 34, Kind::Stick(1), 0.6, 0.0), k("STICK RIGHT", 34, Kind::Stick(-1), -0.6, 0.0),
    k("DIVE ON THE PUCK", 64, Kind::Dive, 0.0, 0.0), k("SPREAD OUT", 44, Kind::Spread, 0.0, 0.0), k("SPLITS LEFT", 46, Kind::Split(1), 1.1, 0.4), k("SPLITS RIGHT", 46, Kind::Split(-1), -1.1, 0.4), k("SLIDING LEFT", 40, Kind::Slide(1), 0.0, 0.0), k("SLIDING RIGHT", 40, Kind::Slide(-1), 0.0, 0.0), k("LUNGE LEFT", 58, Kind::Lunge(1), 1.4, 0.7), k("LUNGE RIGHT", 58, Kind::Lunge(-1), -1.4, 0.7), k("PADDLE DOWN", 42, Kind::Paddle, 0.0, 0.0),
    s("REFEREE", "HOLDING THE PUCK", 60, Stay, Act::Give), r("SIGN: OFFSIDE", 0), r("SIGN: ICING", 1), r("SIGN: HOOKING", 5), r("SIGN: HOLDING", 6), r("SIGN: TRIPPING", 7), r("SIGN: SLASHING", 8), r("SIGN: ROUGHING", 15),
    w("MOVES", "TOE DRAG", 26, Act::Drag, 0), w("MOVES", "SPIN-O-RAMA", 34, Act::Reverse, 0), w("MOVES", "DROP PASS", 22, Act::Leave, 0), w("MOVES", "SAUCER PASS", 26, Act::Saucer, 0), s("MOVES", "WRAPAROUND", 40, Stay, Act::Wrap), w("MOVES", "TUCKING IT IN", 26, Act::Tuck, 0), w("MOVES", "BLOCKING ON ONE KNEE", 56, Act::Block, 0), w("MOVES", "BLOCKING ON HIS SIDE", 86, Act::Block, 1), w("MOVES", "DIVING POKE CHECK", 74, Act::Dive, 0), w("MOVES", "HIP CHECK", 36, Act::Hip, 0), w("MOVES", "TIPPING A SHOT IN", 20, Act::Tip, 0),
    w("CELEBRATIONS", "ON ONE KNEE", 150, Act::Joy, 3), w("CELEBRATIONS", "HUG", 170, Act::Joy, 4), w("CELEBRATIONS", "GLOVES ALONG THE BENCH", 150, Act::Joy, 5), w("CELEBRATIONS", "INTO THE GLASS", 44, Act::Joy, 6), w("CELEBRATIONS", "RIDING THE STICK", 170, Act::Joy, 7), w("CELEBRATIONS", "STICK IN THE SHEATH", 130, Act::Joy, 8), w("CELEBRATIONS", "BOW AND ARROW", 130, Act::Joy, 9), w("CELEBRATIONS", "HAND TO THE EAR", 170, Act::Joy, 10), w("CELEBRATIONS", "POINTING AT THE PASSER", 70, Act::Joy, 11), w("CELEBRATIONS", "BELLY SLIDE", 170, Act::Joy, 12) ];
/// the numbers of a pose by name; angles are written in degrees
pub const PARTS: [&str; N] = ["hips.side", "hips.back", "hips.up", "hips.lean", "hips.tilt", "hips.turn", "chest.lean", "chest.tilt", "chest.turn", "head.nod", "head.tilt", "head.turn",
    "leftskate.side", "leftskate.back", "leftskate.up", "leftskate.toes", "leftskate.edge", "leftskate.turn", "rightskate.side", "rightskate.back", "rightskate.up", "rightskate.toes", "rightskate.edge", "rightskate.turn",
    "righthand.side", "righthand.back", "righthand.up", "blade.side", "blade.back", "blade.up", "lefthand.grip", "lefthand.side", "lefthand.back", "lefthand.up", "lefthand.down", "leftleg.flat", "rightleg.flat", "leftelbow.out", "rightelbow.out"];
pub fn turns(i: usize) -> bool { matches!(i, 3..=11 | 15..=17 | 21..=23 | 37..=38) }

pub type Key = (u16, Pose);
static ANY: AtomicBool = AtomicBool::new(false);
static PLAIN: AtomicBool = AtomicBool::new(false);
/// everything as the game has it, to compare
pub fn plain(on: bool) { PLAIN.store(on, Relaxed); }
static KEYS: RwLock<Vec<Vec<Key>>> = RwLock::new(Vec::new());
pub fn keys(n: usize) -> Vec<Key> { KEYS.read().unwrap().get(n).cloned().unwrap_or_default() }
pub fn set(n: usize, mut k: Vec<Key>) {
    if n >= SLOTS.len() { return; } k.retain(|q| q.0 <= SLOTS[n].len && q.1.iter().all(|v| v.is_finite())); k.sort_by_key(|q| q.0); k.dedup_by_key(|q| q.0); k.truncate(60);
    for q in k.iter_mut() { for (i, v) in q.1.iter_mut().enumerate() { let most = if turns(i) { 3.2 } else { 1.6 }; *v = v.clamp(-most, most); } }
    let mut w = KEYS.write().unwrap(); w.resize(SLOTS.len(), vec![]); w[n] = k; ANY.store(w.iter().any(|k| !k.is_empty()), Relaxed);
}
/// how far everything is put elsewhere at this moment, in a smooth curve through the keys
pub fn at(n: usize, t: f32) -> Pose { KEYS.read().unwrap().get(n).map_or([0.0; N], |k| curve(k, &SLOTS[n], t)) }
fn curve(k: &[Key], s: &Slot, t: f32) -> Pose {
    let none = [0.0; N]; if k.is_empty() { return none; } let len = s.len as f32; let mut q: Vec<(f32, Pose)> = k.iter().map(|q| (q.0 as f32, q.1)).collect();
    let t = match s.way {
        Round => { q.retain(|q| q.0 < len); if q.is_empty() { q.push((0.0, k[0].1)); } let n = q.len(); let (a, b) = (q[0], q[n - 1]); let (a2, b2) = (q[1 % n], q[(n + n - 2) % n]); q.insert(0, (b.0 - len, b.1)); q.push((a.0 + len, a.1)); if n > 1 { q.insert(0, (b2.0 - len, b2.1)); q.push((a2.0 + len, a2.1)); } t.rem_euclid(len) }
        Once => { if q[0].0 > 0.0 { q.insert(0, (0.0, none)); } if q[q.len() - 1].0 < len { q.push((len, none)); } t.clamp(0.0, len) }
        Stay => t };
    let n = q.len(); if t <= q[0].0 { return q[0].1; } if t >= q[n - 1].0 { return q[n - 1].1; } let i = (0..n - 1).find(|i| t < q[i + 1].0).unwrap_or(n - 2); let (a, b) = (&q[i], &q[i + 1]); let h = b.0 - a.0; let u = (t - a.0) / h;
    let (u2, u3) = (u * u, u * u * u); std::array::from_fn(|j| {
        // no swinging beyond the keys: where it turns back the curve lies flat
        let slope = |c: usize| { if c == 0 || c == n - 1 { return 0.0; } let (d0, d1) = ((q[c].1[j] - q[c - 1].1[j]) / (q[c].0 - q[c - 1].0), (q[c + 1].1[j] - q[c].1[j]) / (q[c + 1].0 - q[c].0)); if d0 * d1 <= 0.0 { 0.0 } else { 2.0 * d0 * d1 / (d0 + d1) } };
        (2.0 * u3 - 3.0 * u2 + 1.0) * a.1[j] + (u3 - 2.0 * u2 + u) * slope(i) * h + (3.0 * u2 - 2.0 * u3) * b.1[j] + (u3 - u2) * slope(i + 1) * h })
}
/// which moves he is in, and how much of each
fn which(m: &Skater, drive: f32, back: f32) -> [(usize, f32); 3] {
    let no = (usize::MAX, 0.0); let one = |n: usize| [(n, 1.0), no, no]; let find = |a: Act| SLOTS.iter().position(|s| s.act == a).map_or([no; 3], one);
    match m.act {
        Act::Free if m.team > 1 => [no; 3], Act::Free if m.role == 0 => one(43),
        Act::Free => [(0, drive * (1.0 - back)), (1, back), (2, (1.0 - drive) * (1.0 - back))],
        Act::Shot => one(if m.hand { 7 } else if m.wobble { 8 } else { 6 }), Act::Hit(_) => one(13), Act::Tug { .. } => one(17),
        Act::Joy | Act::Block => { let k = if m.act == Act::Block { m.kind & 1 } else if m.kind < 3 { 0 } else { m.kind }; SLOTS.iter().position(|s| s.act == m.act && s.kind == k).map_or([no; 3], one) } _ => find(m.act) }
}
/// what is added to his pose; the first number tells one move from another
pub fn of(m: &Skater, t: f32, beat: f32, drive: f32, back: f32) -> (usize, Pose) {
    let mut o = [0.0; N]; if !ANY.load(Relaxed) || PLAIN.load(Relaxed) { return (0, o); } let w = which(m, drive, back); let all = KEYS.read().unwrap();
    for (n, k) in w { if n < all.len() && k > 0.0 && !all[n].is_empty() { let p = curve(&all[n], &SLOTS[n], if SLOTS[n].way == Round { beat * SLOTS[n].len as f32 } else { t }); for i in 0..N { o[i] += p[i] * k; } } }
    (w[0].0, o)
}

// ---------------------------------------------------------------- as text
pub fn text() -> String {
    let mut o = String::new(); let all = KEYS.read().unwrap();
    for (n, k) in all.iter().enumerate() { if k.is_empty() { continue; } o += &format!("move = {}\n", SLOTS[n].name); for (f, p) in k { o += &format!("key = {f}"); for i in 0..N { if p[i].abs() > 0.0004 { o += &format!(" ; {} {:.3}", PARTS[i], if turns(i) { p[i].to_degrees() } else { p[i] }); } } o.push('\n'); } } o
}
/// replaces everything by what the text says; how many lines were understood. Without any move in it nothing changes
pub fn take(t: &str) -> usize {
    let mut n = 0; let mut now: Option<usize> = None; let mut new: Vec<Vec<Key>> = vec![vec![]; SLOTS.len()];
    for l in t.lines() { let l = l.split('#').next().unwrap(); let Some((a, b)) = l.split_once('=') else { continue; }; let b = b.trim();
        match a.trim().to_lowercase().as_str() {
            "move" => { now = SLOTS.iter().position(|s| s.name.eq_ignore_ascii_case(b)); n += now.is_some() as usize; }
            "key" => { let Some(k) = now else { continue; }; let mut q = b.split(';'); let Some(f) = q.next().and_then(|f| f.trim().parse::<u16>().ok()) else { continue; }; let mut p = [0.0; N]; for w in q { let mut w = w.split_whitespace(); let (Some(name), Some(v)) = (w.next(), w.next().and_then(|v| v.parse::<f32>().ok())) else { continue; }; if let Some(i) = PARTS.iter().position(|p| *p == name) && v.is_finite() { p[i] = if turns(i) { v.to_radians() } else { v }; } } new[k].push((f, p)); n += 1; }
            _ => {} } }
    if n > 0 { for (i, k) in new.into_iter().enumerate() { set(i, k); } } n
}

// ---------------------------------------------------------------- one man alone, to look at a move frame by frame
#[derive(Clone)]
pub struct Stage { pub body: Body, m: Skater, slot: usize, frame: i32 }
pub const POINTS: usize = 8; // head, chest, hips, left hand, right hand, blade, left skate, right skate
impl Stage {
    pub fn new() -> Stage { Stage { body: Body::new(), m: Skater::new(0, v2(0.0, 0.0), 0.0, Card::PLAIN), slot: 0, frame: -1 } }
    fn tick(&mut self, j: &Joints) {
        let s = &SLOTS[self.slot]; let m = &mut self.m; let f = self.frame; m.before = 0; m.push = 0.0; m.back = false;
        if f < 0 { m.act = if s.group == "FIGHTING" { Act::Fight(Blow::Guard) } else if matches!(s.act, Act::Bench | Act::Cup | Act::Sign(_) | Act::Give) { s.act } else if let Act::Rise { back } = s.act { Act::Down { back } } else { Act::Free }; m.t = (f + 200) as u16; if let Act::Down { .. } = m.act { m.t = (112 + f).max(0) as u16; } }
        else { m.act = s.act; m.t = f as u16; } m.kind = s.kind;
        m.v = v2(0.0, 0.0); match self.slot { 0 => { m.push = 1.0; m.v = v2(7.0, 0.0); } 1 => { m.push = 1.0; m.back = true; m.v = v2(-5.0, 0.0); } 3 => m.v = v2((8.0 - f.max(0) as f32 * 0.45).max(0.0), 0.0), 4 => { m.v = v2(9.0, 0.0); m.push = 1.0; } _ => {} }
        if SLOTS[self.slot].way == Round { m.beat = 3.0 + f as f32 / s.len as f32; } m.wind = if s.act == Act::Wind { (f.max(0) as u16).min(22) } else if matches!(s.act, Act::Shot) { 22 } else if s.act == Act::Tip { 9 } else { 0 }; m.letgo = s.act == Act::Wind && f >= 22; m.hand = self.slot == 7; m.spot = v2(1.2, 0.5); m.wobble = self.slot == 8;
        self.body.beat = m.beat; self.body.step(m, v2(0.0, 0.0), 0.0, None, 0.0, 1.0 / 60.0, &MAN, j);
    }
    /// as he is at this frame; `fresh`: something was changed
    pub fn seek(&mut self, slot: usize, frame: i32, fresh: bool, j: &Joints) {
        let slot = slot.min(SLOTS.len() - 1); let s = &SLOTS[slot]; let frame = frame.clamp(0, s.len as i32);
        if !fresh && slot == self.slot && frame == self.frame { return; }
        if fresh || slot != self.slot || frame != self.frame + 1 || self.frame < 0 {
            let team = if s.group == "REFEREE" { 2 } else { 0 }; self.m = Skater::new(team, v2(0.0, 0.0), 0.0, Card::PLAIN); self.m.role = if s.group == "GOALKEEPER" { 0 } else if team == 2 { 8 } else { 4 }; self.m.own = self.m.role; if s.group == "FIGHTING" { self.m.kit = 7; } if s.act == Act::Bench { self.m.breath = 0.0; } self.m.guard.aim_at(s.at.0, s.at.1);
            self.body = Body::new(); self.slot = slot; self.frame = -50; while self.frame < frame - 1 { self.tick(j); self.frame += 1; }
        }
        self.frame = frame; self.tick(j);
    }
    fn points(b: &[(M3, V3); 18], long: f32) -> [Option<V3>; POINTS] { let o = |k: usize, x: f32, y: f32, z: f32| Some(b[k].1 + b[k].0 * v3(x, y, z)); [o(4, 0.0, -0.02, 0.12), o(2, 0.0, -0.10, 0.17), o(0, 0.0, -0.02, 0.0), o(7, 0.0, 0.0, 0.0), o(10, 0.0, 0.0, 0.0), if b[17].0.2.len() < 0.5 { None } else { o(17, 0.0, -0.10, -long * if (b[17].0.2.len() - 1.0).abs() < 0.5 { 1.0 } else { 0.0 }) }, o(13, 0.0, -0.05, -0.03), o(16, 0.0, -0.05, -0.03)] }
    pub fn man(&self) -> &Skater { &self.m }
    pub fn handles(&self) -> [Option<V3>; POINTS] { Self::points(&self.body.bones, self.long()) }
    fn long(&self) -> f32 { if self.m.role == 0 { 0.80 } else { SHAFT } }
    /// which numbers of the pose a point is moved by
    pub fn moves(&self, point: usize) -> Vec<usize> { let bare = self.m.kit & 1 != 0 || self.m.team > 1; match point { 0 => vec![9, 10], 1 => vec![6, 7], 2 => vec![0, 1, 2], 3 => if bare || self.body.pose[30] < 0.5 || self.m.act == Act::Cup { vec![31, 32, 33] } else { vec![34] }, 4 => vec![24, 25, 26], 5 => if bare { vec![] } else { vec![27, 28, 29] }, 6 => vec![12, 13, 14], _ => vec![18, 19, 20] } }
    /// a point was pulled this far: which way its numbers have to go, found by trying
    pub fn pull(&self, point: usize, d: V3, j: &Joints) -> Pose {
        let mut o = [0.0; N]; let base = at(self.slot, self.frame as f32); let w = self.moves(point); let see = |p: &Pose| Self::points(&self.body.probe(p, &MAN, j), self.long())[point]; let Some(p0) = see(&base) else { return o; };
        // where a limb is stretched the way is not straight: look again from there, and keep the best
        let e = 0.01; let mut x = vec![0.0f32; w.len()]; let (mut best, mut off) = (x.clone(), d.len()); for _ in 0..5 {
            let put = |x: &[f32]| { let mut q = base; for (i, v) in w.iter().zip(x) { q[*i] += v.clamp(-0.6, 0.6); } q }; let here = put(&x); let Some(now) = see(&here) else { break; }; let left = d - (now - p0); if left.len() < off { off = left.len(); best = x.clone(); } if off < 0.003 { break; }
            let col: Vec<V3> = w.iter().map(|i| { let mut q = here; q[*i] += e; see(&q).map_or(v3(0.0, 0.0, 0.0), |p| (p - now) * (1.0 / e)) }).collect();
            // least squares with a little rest, by simple steps
            let mut y = vec![0.0f32; w.len()]; for _ in 0..60 { for i in 0..w.len() { let mut rest = left; for k in 0..w.len() { if k != i { rest = rest - col[k] * y[k]; } } y[i] = rest.dot(col[i]) / (col[i].dot(col[i]) + 0.004); } } for (a, b) in x.iter_mut().zip(y) { *a += b; } }
        let x = best;
        for (i, v) in w.iter().zip(x) { o[*i] = v.clamp(-0.6, 0.6); } o
    }
}
impl Default for Stage { fn default() -> Self { Self::new() } }
