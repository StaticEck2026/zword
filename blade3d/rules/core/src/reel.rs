//! Recorded moves, brought in as numbers of a pose (fit.rs). They are not played back stiffly: a smooth curve goes through the
//! recorded moments, one move runs over into the next, and the springs, the puck, the lean and the falls of body.rs work on top.
use super::*;
use std::{collections::HashMap, sync::OnceLock};
pub struct Clip { pub group: String, pub name: String, pub fps: f32, pub kind: u32, pub p: Vec<Pose>, /// how he has travelled and turned since the beginning; where the puck is; what happens
    pub path: Vec<[f32; 3]>, pub puck: Vec<V3>, pub told: Vec<u16>, /// for what goes round: how far its beat is off ours
    pub beat: f32 }
struct All { l: Vec<Clip>, by: HashMap<String, usize> }
static ALL: OnceLock<All> = OnceLock::new();
/// are they there? Without the file everybody just stands as he is
pub fn on() -> bool { ALL.get().is_some() }
pub fn clips() -> &'static [Clip] { ALL.get().map_or(&[], |a| &a.l) }
pub fn find(n: &str) -> Option<usize> { ALL.get().and_then(|a| a.by.get(n).copied()) }
/// where in the beat of the game the left skate is furthest behind
const BEAT: f32 = -0.329022;
/// how the left skate goes against the right one: where in the round it is furthest behind
fn beat(f: impl Fn(f32) -> f32) -> f32 { let (mut a, mut b) = (0.0, 0.0); for i in 0..64 { let p = i as f32 / 64.0; let v = f(p); a += v * (p * TAU).cos(); b += v * (p * TAU).sin(); } b.atan2(a) / TAU }
/// for the tests: REEL says where the file lies
pub fn told() { static ONCE: std::sync::Once = std::sync::Once::new(); if cfg!(not(target_os = "android")) { ONCE.call_once(|| if let Some(p) = std::env::var_os("REEL") && let Ok(d) = std::fs::read(p) { load(&d); }); } }
/// false: not a file of ours
pub fn load(d: &[u8]) -> bool {
    if ALL.get().is_some() { return true; } let Some(a) = read(d) else { return false; }; ALL.set(a).is_ok()
}
fn read(d: &[u8]) -> Option<All> {
    let u = |o: usize| Some(u32::from_le_bytes(d.get(o..o + 4)?.try_into().ok()?)); let s = |o: usize| Some(String::from_utf8_lossy(d.get(o..o + 16)?).trim_end_matches('\0').to_string()); let mut o = 4; let mut l = vec![]; let mut by = HashMap::new();
    for _ in 0..u(0)?.min(5000) {
        let (fps, kind, n) = (f32::from_bits(u(o + 32)?), u(o + 36)?, u(o + 40)? as usize); let w = N + 7; let b = d.get(o + 44..o + 44 + n * w * 2)?; let v = |k: usize, c: usize| { let i = (k * w + c) * 2; i16::from_le_bytes([b[i], b[i + 1]]) as f32 };
        let mut c = Clip { group: s(o)?, name: s(o + 16)?, fps: fps.clamp(1.0, 120.0), kind, p: (0..n).map(|k| std::array::from_fn(|i| v(k, i) / 3000.0)).collect(), path: (0..n).map(|k| std::array::from_fn(|i| v(k, N + i) / 1000.0)).collect(), puck: (0..n).map(|k| v3(v(k, N + 3), v(k, N + 4), v(k, N + 5)) * 0.001).collect(), told: (0..n).map(|k| v(k, N + 6) as u16).collect(), beat: 0.0 };
        if n == 0 { return None; } for k in 1..n { let to = c.p[k - 1]; nearest(&mut c.p[k], &mut [0.0; N], &to); }
        // the hold on the stick and how low he grips it do not jump
        for i in [GR, LOW] { let was: Vec<f32> = c.p.iter().map(|p| p[i]).collect(); for k in 0..n { let (a, b) = (k.saturating_sub(2), (k + 2).min(n - 1)); c.p[k][i] = was[a..=b].iter().sum::<f32>() / (b - a + 1) as f32; } }
        if n > 5 { c.beat = beat(|p| { let q = c.round(p); q[LF + 1] - q[RF + 1] }) - BEAT; } if c.group.starts_with("g_") { by.entry(c.name.clone()).or_insert(l.len()); } else { by.insert(c.name.clone(), l.len()); } l.push(c); o += 44 + n * w * 2;
    } Some(All { l, by })
}
fn curve(a: &Pose, b: &Pose, c: &Pose, d: &Pose, u: f32) -> Pose { let (u2, u3) = (u * u, u * u * u); std::array::from_fn(|i| { let (m0, m1) = ((c[i] - a[i]) * 0.5, (d[i] - b[i]) * 0.5); (2.0 * u3 - 3.0 * u2 + 1.0) * b[i] + (u3 - 2.0 * u2 + u) * m0 + (3.0 * u2 - 2.0 * u3) * c[i] + (u3 - u2) * m1 }) }
impl Clip {
    pub fn lasts(&self) -> f32 { (self.p.len() - 1) as f32 / self.fps }
    /// at a frame, with anything between two of them
    pub fn at(&self, f: f32) -> Pose { let n = self.p.len() as i32; let f = f.clamp(0.0, (n - 1) as f32); let i = f.floor() as i32; let g = |k: i32| &self.p[k.clamp(0, n - 1) as usize]; let mut o = curve(g(i - 1), g(i), g(i + 1), g(i + 2), f - i as f32); if self.turns_over() { let (a, b, u) = (g(i), g(i + 1), f - i as f32); for c in [HL, CL, NL, LF + 3, RF + 3] { let (x, y) = (M3::rot(a[c], a[c + 1], a[c + 2]), M3::rot(b[c], b[c + 1], b[c + 2])); let m = M3(x.0.mix(y.0, u), x.1.mix(y.1, u), x.2.mix(y.2, u)).tidy(); let near = if u < 0.5 { a } else { b }; o[c] = m.1.z.atan2(m.2.z); o[c + 1] = (-m.0.z).clamp(-1.0, 1.0).asin(); o[c + 2] = m.0.y.atan2(m.0.x); nearest(&mut o, &mut [0.0; N], near); } } o }
    /// right over in the air: between two frames the turns themselves are mixed, not their numbers
    fn turns_over(&self) -> bool { ["HIPHIT", "OVBENC", "SPIN_"].iter().any(|n| self.name.starts_with(n)) }
    /// round and round: 0 to 1 is once
    pub fn round(&self, p: f32) -> Pose { let n = self.p.len() as i32; let f = p.rem_euclid(1.0) * n as f32; let i = f.floor() as i32; let g = |k: i32| &self.p[k.rem_euclid(n) as usize]; curve(g(i - 1), g(i), g(i + 1), g(i + 2), f - i as f32) }
    pub fn way(&self, f: f32) -> [f32; 3] { let n = self.path.len(); let f = f.clamp(0.0, (n - 1) as f32); let i = (f as usize).min(n.saturating_sub(2)); let u = f - i as f32; let b = self.path[(i + 1).min(n - 1)]; std::array::from_fn(|k| mix(self.path[i][k], b[k], u)) }
}
/// the same turn said in other numbers, those nearest to what is wanted: then nothing swings round the long way
pub fn nearest(p: &mut Pose, v: &mut Pose, to: &Pose) {
    for c in [HL, CL, NL, LF + 3, RF + 3] {
        let near = |a: f32, b: f32| a + TAU * ((b - a) / TAU).round(); let one = [near(p[c], to[c]), near(p[c + 1], to[c + 1]), near(p[c + 2], to[c + 2])]; let two = [near(p[c] + PI, to[c]), near(PI - p[c + 1], to[c + 1]), near(p[c + 2] + PI, to[c + 2])];
        let far = |q: &[f32; 3]| (0..3).map(|i| (q[i] - to[c + i]).abs()).sum::<f32>(); let other = far(&two) + 0.3 < far(&one); let q = if other { v[c + 1] = -v[c + 1]; two } else { one }; p[c..c + 3].copy_from_slice(&q);
    }
}

// ---- which move when
/// one being played: ticks of what he does against frames of the move; after the last of them it goes on by itself and dies away
#[derive(Clone)]
pub struct Play { pub clip: usize, map: Vec<(f32, f32)>, pub f: f32, rate: f32, pub k: f32, act: Act, pub over: bool, /// to and fro between two frames once it is there, and how fast; less than nothing: round and round
    sway: Option<(f32, f32, f32)>, /// where the game knows better where the blade (1), the left (2) or the right hand (4) has to be, and when
    help: (u8, f32, f32), /// only the upper part of him
    top: bool, since: f32, /// he turns with it: 1 and stays turned until it is over, 2 and has come back by the end; what stays all along where the game wants it: blade 1, left 2, right hand 4
    turn: u8, own: u8, /// left for right
    flip: bool }
impl Play {
    fn new(act: Act, n: &str, map: &[(f32, f32)]) -> Play { let clip = find(n).unwrap_or(0); Play { clip, map: map.to_vec(), f: map.first().map_or(0.0, |q| q.1), rate: clips()[clip].fps / 60.0, k: 1.0, act, over: false, sway: None, help: (0, 0.0, 1.0), top: false, since: 0.0, turn: 0, own: 0, flip: false } }
    fn sway(self, a: f32, b: f32) -> Play { Play { sway: Some((a, b, 0.6)), ..self } }
    fn slow(self, a: f32, b: f32, v: f32) -> Play { Play { sway: Some((a, b, v)), ..self } }
    fn help(self, bits: u8, when: f32, wide: f32) -> Play { Play { help: (bits, when, wide), ..self } }
    fn top(self) -> Play { Play { top: true, ..self } }
    fn own(self, own: u8) -> Play { Play { own, ..self } }
    fn turn(self, turn: u8) -> Play { Play { turn, ..self } }
    fn flip(self, y: bool) -> Play { Play { flip: y, ..self } }
    fn free(act: Act, n: &str, f: f32) -> Play { Play { f, k: 0.0, map: vec![], ..Play::new(act, n, &[]) } }
}
#[derive(Clone, Default)]
pub struct Reels { pub one: Option<Play>, last: (Option<Act>, f32), still: f32, count: u32, quick: f32, side: f32, /// what part of a longer business he is at; ticks that went before, when one move goes on through two of them
    stage: u8, base: f32, puck: bool }
/// left and right as in the recordings: their l is his right
fn lr(n: &str, left: bool) -> String { format!("{n}{}", if left { "R" } else { "L" }) }
fn lrs(n: &str, left: bool) -> String { format!("{n}{}", if left { "r" } else { "l" }) }
/// what takes long is played with more than one move
fn stage(m: &Skater, t: f32) -> u8 {
    use crate::fight::Blow::*; use crate::party::*; let at = |a: f32| (t >= a) as u8;
    match m.act { Act::Shot if m.wobble => at(20.0), Act::Boards => at(50.0), Act::Dive => at(44.0), Act::Over => if m.kind & 8 != 0 { 1 } else { 2 * at(104.0) }, Act::Heels => at(90.0), Act::Hurt { out: false } => at(62.0), Act::Down { .. } => at(60.0), Act::Draw => (m.wind > 0) as u8, Act::Joy if m.kind == K_BELLY => at(100.0),
        Act::Shield => { let c = -m.screen; if c < -0.3 { 1 } else if c > 0.3 { 2 } else { 0 } } Act::Cup => (m.v.len() > 0.6) as u8, Act::Sign(_) => (m.v.len() > 0.8) as u8, Act::Hold => (m.guard.glove.y < 0.32) as u8, Act::Give => (m.wind > 0) as u8,
        Act::Fight(Square) => if m.kit & 1 == 0 { 0 } else { 1 + at(46.0) }, Act::Fight(Guard) => { let v = m.v.dot(V2::turned(m.face)); if v > 0.25 { 1 } else if v < -0.25 { 2 } else { 0 } } Act::Fight(Hold) => (m.hood > 0.3) as u8, _ => 0 }
}
/// gets him up, whatever it is called
fn rises(n: &str) -> bool { n.contains("UP_") || n.starts_with("GTUP") || n.starts_with("REC") || n.starts_with("BLOC_L") || n.starts_with("BLOC_R") }
impl Reels {
    fn start(&self, m: &Skater, t: f32, held: bool, whole: f32) -> Option<Play> {
        let c = self.count.wrapping_mul(7).wrapping_add(m.own as u32 * 3 + (m.card.weight * 10.0) as u32); let flip = m.card.right && m.role != 0; let s = self.stage; let d = |n: &[&'static str], c: u32| n[c as usize % n.len()];
        let p = |n: &str, map: &[(f32, f32)]| Play::new(m.act, n, map); let sl = (m.kind & 1 == 0) != flip;
        if m.role == 0 && matches!(m.act, Act::Save(_) | Act::Hold | Act::Pass | Act::Limber(_)) { return self.keeper(m, &p); }
        Some(match m.act {
            Act::Shot if s == 1 => p("STUMBL1", &[(20.0, 1.0), (40.0, 8.0)]),
            Act::Shot => if m.hand { if m.wind > 12 { p("SS_BKH", &[(0.0, 18.5), (22.0, 34.0)]) } else { p("WS_BKH", &[(0.0, 15.5), (22.0, 33.0)]) } } else if m.wind > 10 { p("SS_F", &[(0.0, 27.5), (22.0, 45.0)]) } else { let n = if m.wind > 3 || m.wobble { "WRISTSHO" } else { d(&["WRISTSHO", "NOLAN", "LEMIEUX"], c) }; let h = match n { "NOLAN" => 34.5, "LEMIEUX" => 17.5, _ => 20.5 }; p(n, &[(0.0, h), (22.0, h + 15.5)]) }.help(1, 0.0, 5.0),
            Act::Pass => if m.hand { match d(&["PBKH_FWD", "PBKH_SW"], c) { "PBKH_FWD" => p("PBKH_FWD", &[(0.0, 18.0), (24.0, 29.0)]), n => p(n, &[(0.0, 11.0), (24.0, 21.0)]) } } else { p("PFH_FWD", &[(0.0, 14.0), (24.0, 29.0)]) }.help(1, 0.0, 6.0),
            Act::Flip => if m.hand { p("FLIPP_BK", &[(0.0, 12.0), (26.0, 34.0)]) } else { p("FLIPP_FW", &[(0.0, 6.0), (26.0, 26.0)]) }.help(1, 0.0, 6.0),
            Act::Saucer => p(if m.hand { "ROOFPUKB" } else { "FLIPP_FW" }, &[(0.0, 5.0), (26.0, 24.0)]).help(1, 5.0, 8.0),
            Act::Poke => { let n = d(&["POKE_F", "POKECH", "POKE_R", "POKE_L"], c); let hit = match n { "POKECH" => 6.0, "POKE_L" => 5.0, _ => 7.0 }; p(n, &[(0.0, hit - 4.0), (6.0, hit), (11.0, hit + 0.8), (22.0, hit + 4.5)]).help(1, 8.0, 9.0) }
            Act::Hook => p(d(&["HOOK_F", "HOOK_F", "HOOK_L"], c), &[(0.0, 1.0), (7.0, 4.5), (30.0, 12.0)]).help(1, 14.0, 24.0),
            Act::Grab => p("HOLD", &[(0.0, 2.0), (8.0, 6.0), (30.0, 14.0)]).help(2, 13.0, 20.0),
            Act::Tug { stick } => if stick { p("HOOK_F", &[(0.0, 3.0), (40.0, 13.0)]).help(1, 20.0, 30.0) } else { p("HOLD", &[(0.0, 6.0), (40.0, 20.0)]).help(2, 20.0, 30.0) },
            Act::Held => p(d(&["STUMBL3", "STUMBL5"], c), &[(0.0, 1.0), (40.0, 12.0)]),
            // the one with the puck digs for it with his skates, the other one leans on him
            Act::Scrum if m.kind & 2 == 0 => p(d(&["KICK2STL", "KICK2STR"], c), &[(0.0, 6.0), (8.0, 10.0)]).slow(10.0, 26.0, 0.9).help(1, 0.0, 9999.0),
            Act::Scrum | Act::Lean if m.act == Act::Scrum || m.kind & 2 != 0 => p("DXPUSH_L", &[(0.0, 6.0), (12.0, 13.0)]).slow(12.0, 18.0, 0.35).own(2),
            Act::Lean => p("P_STAND", &[(0.0, 0.0)]),
            Act::Lift => p("POKECH", &[(0.0, 3.0), (5.0, 6.0), (11.0, 8.0), (26.0, 13.0)]).help(1, 7.0, 10.0),
            Act::Shield => match s { 1 => p("LINDROSR", &[(0.0, 0.0), (8.0, 4.0)]).slow(3.0, 8.0, 0.25), 2 => p("LINDROSL", &[(0.0, 1.0), (8.0, 7.0)]).slow(5.0, 11.0, 0.3), _ => return None }.top(),
            Act::Drag => p("PTRICK", &[(0.0, 8.0), (8.0, 14.0), (18.0, 26.0), (26.0, 29.0)]),
            Act::Leave => p("PBKWRD", &[(0.0, 2.0), (8.0, 10.0), (22.0, 20.0)]),
            Act::Wrap => if m.hand { p("WRAPL", &[(0.0, 5.0), (30.0, 18.0)]) } else { p("WRAPR", &[(0.0, 5.0), (30.0, 17.0)]) },
            Act::Tuck => if m.hand { p("WRAPL", &[(0.0, 26.0), (8.0, 31.0), (26.0, 42.0)]) } else { p("WRAPR", &[(0.0, 26.0), (8.0, 31.0), (26.0, 42.0)]) }.help(1, 2.0, 8.0),
            Act::Dive => if s == 0 { p("HGHIT_BF", &[(0.0, 2.0), (10.0, 7.0), (36.0, 11.0)]).help(5, 18.0, 30.0) } else { p("GTUP_TUP", &[(44.0, 0.0), (74.0, 14.0), (104.0, 42.0)]) },
            Act::Rise { .. } => p("GTUP_TUP", &[(0.0, 17.0), (28.0, 42.0)]),
            Act::Tip => { let w = m.wind as f32; p(if (m.spot - m.p).dot(V2::turned(m.face).left()) < -0.3 { "POKE_L" } else { "POKECH" }, &[((w - 6.0).max(0.0), 3.0), (w.max(1.0), 6.0), (w + 12.0, 13.0)]).help(1, w, 12.0) }
            Act::Spin | Act::Reverse => p(if if m.act == Act::Spin { whole > 0.0 } else { sl } { "SPINA_R" } else { "SPINA_L" }, &[(0.0, 2.0), (32.0, 34.0)]),
            Act::Hit(0) => p(d(&["CRSCHK_F", "HIGH_ST"], c / 3), &[(0.0, 1.0), (4.0, 2.6), (24.0, 9.0)]),
            Act::Hit(1) => p(d(&["SHOUL_F", "ROUGHING"], c / 3), &[(0.0, 2.5), (5.0, 5.0), (24.0, 9.0)]),
            Act::Hit(k) => { let left = (k == 2) != flip; let n = d(&["SHOUL_", "ELBOW_", "CRSCHK_"], c / 2); let hit = if n == "CRSCHK_" || !left { 2.0 } else { 5.0 }; p(&lr(n, left), &[(0.0, hit - 1.0), (4.0, hit), (24.0, hit + 5.5)]) }
            Act::Hip => p(&lr("HIP_", sl), &[(0.0, 1.0), (20.0, 5.5), (36.0, 9.0)]),
            Act::Recoil => p(d(&["HIHIT_F", "STUMBL1", "STUMBL5"], c), &[(0.0, 1.0), (24.0, 7.0)]),
            // headlong into the boards: he takes it on both hands and pushes himself off
            Act::Reel if m.kind == 32 => p("DXPUSH_F", &[(0.0, 9.0), (9.0, 12.5), (25.0, 21.0)]),
            Act::Reel => p(d(&["HIHIT_F", "HIHIT_R", "HIHIT_L", "STUMBL1", "STUMBL5"], c), &[(0.0, 1.0), (25.0, 7.5)]),
            Act::Block if m.kind & 1 == 0 => p(d(&["BLOC_KNL", "BLOC_F"], c), &[(0.0, 1.0), (10.0, 5.0), (40.0, 9.0), (60.0, 15.0)]),
            Act::Block => p(&lr("BLOC_", (m.kind & 2 == 0) != flip), &[(0.0, 1.0), (14.0, 7.0), (46.0, 9.5), (86.0, 17.0), (112.0, 23.0)]),
            Act::Stop => { let n = if m.back { "stpbw_" } else if m.v.len() > 4.0 { "qstp_" } else { "casstp" }; p(&lrs(n, held), &[(0.0, 3.0), (16.0, 11.0), (30.0, 16.0)]).turn(if m.turning.abs() > 0.4 { 0 } else { 1 }) }
            Act::Burst => { let n = lr("PACCL_", sl); p(if self.puck { &n } else if sl { "accl_r" } else { "accl_l" }, &[(0.0, 1.0), (26.0, 12.0)]) }
            Act::Draw => if s == 0 { let n = d(&["FOFSHUF1", "FOFSHUF2", "FOFSHUF3"], c); let p = p(n, &[(0.0, 0.0)]); let e = (clips()[p.clip].p.len() - 1) as f32; p.sway(0.0, e).help(1, 0.0, 9999.0) } else { p("FOFPOK_L", &[(0.0, 2.0), (8.0, 8.0), (22.0, 13.0)]).help(1, 0.0, 9999.0) },
            Act::Down { back } => if s == 1 { if back { p("RECV_BFS", &[(60.0, 0.0), (62.0, 0.0), (140.0, 29.0)]).turn(2) } else { let n = d(&["GETUP_F", "GTUP_CHT"], c); let p = p(n, &[(60.0, 0.0), (62.0, 0.0)]); let e = (clips()[p.clip].p.len() - 1) as f32; let mut p = p.turn(2); p.map.push((140.0, e)); p } }
                else { let n = if back { if m.kit & 1 != 0 { "HGHIT_FF" } else { d(&["HGHIT_FF", "HGHIT_FF", "HGHIT_FF", "HIPHIT_R"], c) } } else { d(&["HGHIT_BF", "BIGHIT_B"], c) }; let p = p(n, &[(0.0, 2.0)]); Play { rate: p.rate * if n == "HIPHIT_R" { 0.75 } else { 1.0 }, ..p } },
            // against the boards: with his face if he came that way, or with his back; down he goes
            Act::Boards => if s == 1 { p("GTUP_TUP", &[(50.0, 0.0), (94.0, 40.0)]) } else if m.kind & 2 == 0 { p("HGHIT_BF", &[(0.0, 2.0), (24.0, 11.0)]) } else { p("FAL_BRDB", &[(0.0, 3.0), (30.0, 15.0)]) },
            Act::Over => match s { 0 => p("OVBENC_L", &[(0.0, 8.0), (22.0, 15.0), (36.0, 20.0), (44.0, 22.0)]).flip(!sl), 1 if m.kind & 4 != 0 => p("GTUP_TUP", &[(88.0, 0.0), (134.0, 40.0)]), 1 => p("RECOV_B", &[(88.0, 4.0), (134.0, 46.0)]).turn(2), _ => p("RECOV_B", &[(104.0, 8.0), (134.0, 46.0)]).turn(2) },
            Act::Heels => if s == 1 { p("RECV_BFS", &[(90.0, 0.0), (140.0, 29.0)]).turn(2) } else { p(&lr("HIPHIT_", sl), &[(0.0, 2.0), (34.0, 20.0), (50.0, if sl { 19.0 } else { 26.0 })]) },
            Act::Hurt { out } => if out { p("RECOV_B", &[(0.0, 0.0), (0.1, 0.0)]).slow(0.0, 4.0, 0.25) } else if s == 0 { p("HGHIT_FF", &[(0.0, 2.0), (20.0, 11.0)]) } else { p("RECOV_B", &[(62.0, 0.0), (100.0, 5.0), (150.0, 10.0), (240.0, 33.0), (268.0, 49.0)]).turn(2) },
            Act::Swat => p("HOLD", &[(0.0, 2.0), (9.0, 6.0), (18.0, 9.0)]).help(2, 7.0, 8.0),
            Act::Cup => if s == 1 { p("CUP_SK8", &[(0.0, 0.0)]).sway(0.0, 37.0) } else { p("CUP_UPDW", &[(0.0, 0.0)]).sway(0.0, 24.0) }.own(7),
            Act::Joy => { use crate::party::*; match m.kind {
                0..=2 => match d(&["CELEBR3", "CELEBR13", "CELEBR8", "CELEBR9", "CELEBR5"], c / 2) { "CELEBR8" => p("CELEBR8", &[(0.0, 0.0)]).sway(14.0, 29.0), "CELEBR9" => p("CELEBR9", &[(0.0, 0.0)]).sway(16.0, 34.0), n => p(n, &[(0.0, 0.0)]) },
                K_KNEE | K_BOW => { let e = lasts(m.kind) as f32; p("CELEBR5", &[(0.0, 6.0), (16.0, 15.0), (e - 34.0, 25.0), (e, 47.0)]) }
                K_HUG => p("CELEBR13", &[(0.0, 8.0), (14.0, 20.0)]).slow(20.0, 60.0, 0.5).own(7), K_BUMP => p("STROKE_L", &[(0.0, 4.0)]).slow(4.0, 30.0, 0.5).own(if m.hand { 5 } else { 2 }),
                K_LEAP => p("JUMPUK", &[(0.0, 5.0), (12.0, 14.0), (27.0, 25.0), (44.0, 34.0)]), K_RIDE => p("CELEBR8", &[(0.0, 2.0), (22.0, 14.0)]).sway(14.0, 29.0), K_SHEATH => p("WHOME_B", &[(0.0, 2.0), (30.0, 16.0)]).slow(16.0, 34.0, 0.4), K_EAR => p("WHOME", &[(0.0, 2.0), (26.0, 16.0)]).slow(16.0, 30.0, 0.35), K_POINT => p("ARGUE", &[(0.0, 4.0), (18.0, 17.0)]).slow(17.0, 50.0, 0.5),
                K_BELLY => if s == 1 { p("GTUP_TUP", &[(100.0, 0.0), (170.0, 42.0)]) } else { p("HGHIT_BF", &[(0.0, 2.0), (16.0, 7.0), (40.0, 11.0)]) },
                K_SALUTE => p("CELEBR13", &[(0.0, 2.0), (18.0, 14.0)]).sway(14.0, 66.0), K_PUMP => p("CELEBR9", &[(0.0, 2.0), (20.0, 14.0)]).sway(14.0, 40.0), _ => p("CELEBR3", &[(0.0, 0.0), (40.0, 20.0)]).sway(14.0, 50.0) } }
            Act::Give => if s == 0 { p("a_dropuk", &[(0.0, 0.0), (16.0, 8.0), (17.0, 8.0)]).slow(7.5, 8.5, 0.05) } else { p("a_dropuk", &[(0.0, 8.0), (4.0, 10.0), (24.0, 19.0)]) }.own(4),
            Act::Sign(n) => { use crate::law::*; let n = match n { ICING => "cl_icing", GOAL_ => "cl_goal", WASH => "cl_wsnog", HOOKING => "cl_hook", HOLDING => "cl_hold", TRIPPING => "cl_trip", SLASHING => "cl_slash", CROSS => "cl_crchk", ELBOW => "cl_elbow", HIGH => "cl_higst", BOARDING => "cl_board", CHARGING => "cl_charg", INTERFERENCE => "cl_intrf", ROUGHING => "cl_rough", FIGHTING => "cl_misco", ARM => "rf_stnda", _ => "cl_penal" };
                match (m.act, n) { (_, "rf_stnda") => p(if s == 1 { "rf_gldau" } else { n }, &[(0.0, 0.0)]).top(), (Act::Sign(STOP), _) => p(n, &[(0.0, 1.0), (14.0, 7.0)]).slow(5.0, 10.0, 0.2), (_, "cl_penal") => p(n, &[(0.0, 2.0), (26.0, 11.0), (44.0, 20.0)]).slow(20.0, 26.0, 0.2), (_, "cl_wsnog") => p(n, &[(0.0, 0.0), (0.1, 0.0)]), _ => p(n, &[(0.0, 0.0), (26.0, 1.0)]) } }
            Act::Fight(b) => return self.fight(m, b, c, t),
            _ => return None,
        })
    }
    /// They take hold with the right hand and hit with the left; here it is the other way round, so much of it is seen in a mirror
    fn fight(&self, m: &Skater, b: crate::fight::Blow, c: u32, _t: f32) -> Option<Play> {
        use crate::fight::Blow::*; let all = b.is(); let (hit, all) = (all.0 as f32, all.1 as f32); let s = self.stage; let p = |n: &str, map: &[(f32, f32)]| Play::new(m.act, n, map); let to = |n: &str, h: f32, e: f32, hand: u8| p(n, &[(0.0, (h - 3.5).max(0.0)), (hit, h), (hit + 2.0, h + 0.7), (all, e)]).help(hand, hit + 1.0, 7.0); let o = if m.team == 0 { 0.0 } else { 7.0 }; let (e, w) = ((m.kind & 1 == 0), m.hood > 0.3);
        Some(match b {
            Square => match s { 0 => return None, 1 => p("SHAKEOFF", &[(13.0 + o, 0.0), (20.0 + o, 3.0), (28.0 + o, 7.0), (40.0 + o, 11.0)]), _ => p("SQUARE", &[(46.0, 0.0), (57.0, 6.0)]) },
            Guard => match s { 1 => p("SHUFFW", &[(0.0, 0.0)]).slow(0.0, 12.0, -1.0), 2 => p("SHUFFBK", &[(0.0, 0.0)]).slow(0.0, 17.0, -1.0), _ => p("F_BREATH", &[(0.0, 0.0)]).slow(0.0, 14.0, 0.5) },
            Jab => to("JAB", 4.0, 9.0, 2).flip(true), Low => to("JAB", 4.0, 9.0, 4), Cross => to("HAYMKR", 8.0, 15.0, 4).flip(true), Hook => to("HOOK", 6.3, 14.0, 2), Upper => to("PIPE", 8.0, 15.0, 4).flip(true),
            Block => p("AVOIDLT", &[(0.0, 1.0), (5.0, 3.5), (13.0, 1.0)]), Duck => p(if e { "AVOIDLT" } else { "AVOIDRT" }, &[(0.0, 3.0), (5.0, 7.0), (14.0, 9.0), (22.0, 14.0)]),
            Reach => to("GRAB_GO", 7.0, 12.0, 6),
            Hold => if s == 1 { p("GRAB_SHB", &[(0.0, 2.0)]).slow(2.0, 6.0, 0.4) } else { p("GRB_BREA", &[(0.0, 0.0)]).slow(0.0, 24.0, 0.5).flip(true).own(2) },
            Pound => if e { to("GBJ_HOOK", 9.0, 18.0, 4) } else { to("GBJ_RABU", 6.0, 13.0, 4) }.flip(true), Pull => p("GRAB_SHF", &[(0.0, 0.0), (20.0, 5.0), (40.0, 12.0)]).own(6),
            Swing => p("GRAB_GO", &[(0.0, 2.0), (22.0, 5.0), (34.0, 8.0), (52.0, 14.0)]).help(6, 26.0, 18.0), Shove => p("GRAB_GO", &[(0.0, 4.0), (6.0, 7.5), (22.0, 14.0)]).help(6, 7.0, 7.0), Flung => p("GRAB_GOR", &[(0.0, 3.0), (52.0, 14.0)]),
            Hurt(_) if w => p("GRAB_SHB", &[(0.0, 9.0), (18.0, 5.0)]), Hurt(_) if m.wobble => p("GJ_HOOKR", &[(0.0, 9.0), (18.0, 15.0)]).flip(true),
            Hurt(k) => match k { 0 => p("PIPER", &[(0.0, 8.0), (18.0, 14.0)]), 3 => p("GJ_STRTR", &[(0.0, 8.5), (18.0, 15.0)]), k => p("HOOKR", &[(0.0, 6.5), (18.0, 13.0)]).flip(k == 2) },
            Dizzy => p("STUMBL3", &[(0.0, 1.0)]).slow(1.0, 12.0, 0.35), Floor => p(["NOCK_BCK", "NOCK_KNE"][c as usize % 2], &[(0.0, 1.0)]),
            Pin => p("GTUP_TUP", &[(0.0, 15.0), (12.0, 17.0)]).slow(17.0, 20.0, 0.1).own(6), Proud => p("CELEBR13", &[(0.0, 6.0), (16.0, 16.0)]).slow(16.0, 64.0, 0.7),
        })
    }
    fn keeper(&self, m: &Skater, p: &dyn Fn(&str, &[(f32, f32)]) -> Play) -> Option<Play> {
        use crate::keeper::Kind::*; let g = &m.guard; let k = match m.act { Act::Save(k) => k, Act::Pass => return Some(p("PASFWD", &[(0.0, 8.0), (24.0, 15.0)]).help(1, 0.0, 6.0)), Act::Limber(k) => return Some(if k & 1 == 1 { p("POST", &[(0.0, 2.0), (50.0, 16.0)]) } else if self.count & 1 == 0 { p("BANG", &[(0.0, 0.0), (50.0, 28.0)]) } else { p("LOOKHAND", &[(0.0, 0.0), (50.0, 15.0)]) }), _ => return Some(if self.stage == 1 { p("BTCOVER", &[(0.0, 0.0)]) } else { p("P_HAND", &[(0.0, 0.0)]).slow(0.0, 14.0, 0.3) }.own(2)) };
        let n = crate::keeper::lasts(k) as f32; let e = (n - 9.0).max(14.0); let to = |n: &str, hit: f32, last: f32| p(n, &[(0.0, (hit - 3.0).max(0.0)), (7.0, hit), (e.max(8.0), last)]); let side = |n: &str, s: i8| lr(n, s > 0);
        let own = match k { Stack(_) | Dive | Lunge(_) => 0, Stick(_) => 2, _ => 7 };
        Some(match k { Glove => if g.glove.y > 0.85 { to("GLOV_HI", 5.0, 9.0) } else { to("GLOV_LO", 5.0, 9.0) }, Block => if g.block.y > 0.85 { to("BLOC_HI", 6.5, 12.0) } else { to("BLOC_LO", 6.5, 12.0) }, Body => to("GUT", 6.0, 14.0), Stick(s) => to(&side("STICK_", s), 5.0, 12.0), Kick(s) => to(&side("SKSAV_", s), 8.0, 12.0),
            Stack(s) => p(if s > 0 { "HBRSTACK" } else { "HBLSTACK" }, &[(0.0, 3.0), (13.0, 17.0), (e, 24.0)]), Dive => p("DIVE_F", &[(0.0, 4.0), (12.0, 17.0), (e, 29.0)]),
            // down on both knees; the legs flat to the sides; one of them shot out; across on the knees
            Fly => p("INTOBUT", &[(0.0, 0.0), (7.0, 3.0), (e, 5.0), (n, 1.0)]), Spread => p(if g.glove.x > 0.5 { "HBRFLAT" } else { "HBLFLAT" }, &[(0.0, 0.0), (8.0, 6.0), (e, 16.0), (n, 24.0)]), Split(_) => p("SPLITS1", &[(0.0, 14.0), (10.0, 34.0), (e, 52.0), (n, 66.0)]), Slide(_) => p("INTOBUT", &[(0.0, 0.0), (7.0, 3.0), (e, 5.0), (n, 1.0)]),
            Lunge(s) => p(if s > 0 { "BTDIVE_R" } else { "BTDIVE_L" }, &[(0.0, 1.0), (14.0, 7.5), (e, 9.0), (n, 3.0)]), Paddle => p("BUTSWEEP", &[(0.0, 0.0), (10.0, 3.0), (e, 8.0), (n, 10.0)]), Post(s) => p(if s > 0 { "HUGR" } else { "HUGL" }, &[(0.0, 0.0)]) }.own(own))
    }
    /// every picture: goes on, begins or lets go
    pub fn step(&mut self, m: &Skater, t: f32, dt: f32, puck: bool, left: bool, whole: f32) {
        if !on() { self.one = None; return; } self.puck = puck; let new = self.last.0 != Some(m.act) || t + 2.0 < self.last.1; let was = self.last; self.last = (Some(m.act), t); let lag = 3.0;
        let name = |p: &Option<Play>| p.as_ref().filter(|p| !p.over).map_or("", |p| clips()[p.clip].name.as_str()); let s = stage(m, t); let next = s != self.stage; self.stage = s;
        // what begins; getting up goes on through what comes after it
        let rising = new && matches!(m.act, Act::Rise { .. }) && rises(name(&self.one)); if rising { self.base += was.1.ceil(); } else if new { self.base = 0.0; }
        if (new || next) && !rising { self.count = self.count.wrapping_add(1); if let Some(p) = self.start(m, t, left, whole) { self.one = Some(p); } else if let Some(p) = &mut self.one { p.over = true; } }
        // standing about: he wipes his face, looks at his skates, stretches
        let idle = m.act == Act::Free && m.role != 0 && m.team < 2 && m.kit == 0 && !puck && m.v.len() < 0.5 && m.push < 0.1 && m.turning.abs() < 0.3; self.still = if idle { self.still + dt } else { 0.0 };
        if self.still > 2.5 && self.one.is_none() { self.count = self.count.wrapping_add(1); self.still = -3.0 - (self.count * 5 % 7) as f32; let c = self.count.wrapping_mul(5).wrapping_add(m.own as u32 * 3 + (m.card.weight * 10.0) as u32 + m.team as u32); self.one = Some(Play::free(Act::Free, ["WIPEFACE", "CHKSKT", "STRETCH", "CHKSTK", "CST_L", "CST_R", "CST_F", "CST_B", "l_strk", "r_strk", "f_strk", "JUMPUK"][c as usize % 12], 0.0)); }
        // off he goes
        let quick = m.v.len(); if m.act == Act::Free && m.push > 0.5 && quick > 0.25 && self.quick < 0.25 && self.one.is_none() && m.role != 0 && m.team < 2 && m.kit == 0 { let p = Play::free(Act::Free, if m.back { "bstart" } else if puck { "PSTART_F" } else { "start_f" }, 1.0); let end = (clips()[p.clip].p.len() - 1) as f32; self.one = Some(Play { rate: (end / 20.0).max(0.5), ..p }); } self.quick = if quick > 2.0 { 9.0 } else if quick < 0.25 && m.push < 0.3 { 0.0 } else { self.quick };
        // from one side of the stick to the other
        if puck && m.act == Act::Free && self.side * m.side < 0.0 && self.side != 0.0 && self.one.is_none() && !m.back { self.one = Some(Play { rate: 0.9, ..Play::free(Act::Free, &lr("DEKE_", m.side > 0.0), 3.0).help(1, 0.0, 9999.0).top() }); } if m.side.abs() > 0.3 { self.side = m.side; }
        let base = self.base; let Some(p) = &mut self.one else { return; }; p.since += dt * 60.0; let c = &clips()[p.clip]; let end = (c.p.len() - 1) as f32; let free = p.act == Act::Free;
        if free { let go = match c.name.as_str() { "PSTART_F" | "start_f" | "bstart" => m.act == Act::Free, n if n.starts_with("DEKE") => m.act == Act::Free && puck, _ => idle }; if !go || p.f >= end - 6.0 * p.rate { p.over = true; } }
        if p.over { p.k -= dt / if free { 0.30 } else { 0.24 + 0.16 * c.at(p.f)[BZ].clamp(0.0, 2.2) }; p.f += p.rate * dt * 60.0; if p.k <= 0.0 { self.one = None; } return; }
        p.k = (p.k + dt / if free { 0.22 } else { 0.06 }).min(1.0); if free { p.f += p.rate * dt * 60.0; return; }
        // with the puck under him he stays down
        let t = base + if m.act == Act::Draw && m.wind > 0 { m.wind as f32 } else { t } + lag; let t = if matches!(m.act, Act::Save(_)) && m.guard.held > 0 && p.own == 7 { t.min(13.0) } else { t }; let l = p.map[p.map.len() - 1];
        p.f = if t >= l.0 { l.1 + (t - l.0) * p.rate } else if t <= p.map[0].0 { p.map[0].1 } else { let i = p.map.windows(2).position(|w| t < w[1].0).unwrap_or(0); let (a, b) = (p.map[i], p.map[i + 1]); mix(a.1, b.1, ((t - a.0) / (b.0 - a.0)).clamp(0.0, 1.0)) };
        if let Some((a, b, v)) = p.sway { if p.f > b { let l = b - a; if v < 0.0 { p.f = a + ((p.f - a) * -v).rem_euclid(l); } else { let u = ((p.f - b) * v / l).rem_euclid(2.0); let u = if u < 1.0 { 1.0 - u } else { u - 1.0 }; p.f = a + l * (0.5 - 0.5 * (u * PI).cos()); } } } else if p.f >= end && matches!(m.act, Act::Joy | Act::Sign(crate::law::WASH)) { p.over = true; }
    }
    /// what runs was recorded without a stick
    pub fn bare(&self) -> bool { self.one.as_ref().is_some_and(|p| clips()[p.clip].kind == 2) }
    /// head over heels: the turns are taken as they are
    pub fn flips(&self) -> bool { self.one.as_ref().is_some_and(|p| clips()[p.clip].turns_over()) }
    /// what is played comes over how he stands or skates; what of hands and blade the game has a say in stays in reach of it
    pub fn put(&self, q: &Pose, t: f32) -> Pose {
        let Some(p) = &self.one else { return *q; }; let c = &clips()[p.clip]; let mut a = c.at(p.f); if p.flip { a = mirrored(&a); } for i in [TZ, FZ] { a[i] = a[i].max(0.09); } let k = ease(p.k); let h = if p.help.0 == 0 || p.over { 0.0 } else { let u = ((t - p.help.1).abs() / p.help.2).min(1.0); 1.0 - u * u * (3.0 - 2.0 * u) };
        if p.turn > 0 { let e = (c.p.len() - 1) as f32; let y = c.way(p.f)[2] - if p.turn == 2 { c.way(e)[2] * ease(p.f / e) } else { 0.0 }; turn(&mut a, y); a[NW] -= if p.turn == 1 { 0.55 * y } else { 0.0 }; } nearest(&mut a, &mut [0.0; N], q);
        for (b, n) in [(1u8, BX), (2, FX), (4, TX)] { let k = if p.own & b != 0 && !p.over { 1.0 } else if p.help.0 & b != 0 { h } else { continue; }; for i in n..n + 3 { a[i] = mix(a[i], q[i], k); } if b == 2 { a[GR] = mix(a[GR], q[GR], k); } }
        let mut o: Pose = std::array::from_fn(|i| if p.top && (i < CL || (LF..TX).contains(&i)) { q[i] } else { mix(q[i], a[i], k) }); swing(&mut o, q, &a, k); o
    }
}
/// left for right, for one with both hands free
fn mirrored(p: &Pose) -> Pose { let mut o = *p; for i in [HX, HR, HW, CR, CW, NR, NW] { o[i] = -p[i]; } for (a, b) in [(LF, RF), (RF, LF)] { for i in 0..6 { o[a + i] = if matches!(i, 0 | 4 | 5) { -p[b + i] } else { p[b + i] }; } } for (a, b) in [(TX, FX), (FX, TX)] { o[a] = -p[b]; o[a + 1] = p[b + 1]; o[a + 2] = p[b + 2]; } for (a, b) in [(BX, BY), (KL, KR), (EL, ER)] { o[a] = p[b]; o[b] = p[a]; } o }
/// one picture of a move; without the recordings: just standing
pub fn frame(n: &str, f: f32) -> Pose { find(n).map_or(READY, |c| clips()[c].at(f)) }
/// ticks against frames, straight from one to the next
pub fn when(map: &[(f32, f32)], t: f32) -> f32 { crate::math::along(map, t) }
pub fn way(n: &str, f: f32) -> [f32; 3] { find(n).map_or([0.0; 3], |c| clips()[c].way(f)) }
/// only the hands and the stick, part of the way from a to b
pub fn over(a: &Pose, b: &Pose, k: f32) -> Pose { let mut o: Pose = std::array::from_fn(|i| if (TX..=FZ).contains(&i) { mix(a[i], b[i], k) } else { b[i] }); swing(&mut o, a, b, k); o }
/// a stick that goes from one way of holding it to another swings round his hand, it does not pass through it
fn swing(o: &mut Pose, a: &Pose, b: &Pose, k: f32) {
    let w = |p: &Pose| v3(p[BX] - p[TX], p[BY] - p[TY], p[BZ] - p[TZ]); let (u, v) = (w(a), w(b)); let (l, m) = (u.len(), v.len()); if l < 0.05 || m < 0.05 { return; } let (u, v) = (u * (1.0 / l), v * (1.0 / m)); let c = u.dot(v).clamp(-1.0, 1.0); let t = c.acos() * k;
    let mut side = v - u * c; if side.len() < 0.05 { if c > 0.0 { return; } side = v3(-1.0, 0.0, 0.0) - u * -u.x; } let n = (u * t.cos() + side.unit() * t.sin()) * mix(l, m, k); o[BX] = o[TX] + n.x; o[BY] = o[TY] + n.y; o[BZ] = (o[TZ] + n.z).max(0.0);
}
/// the whole man turned round where he stands
pub fn turn(p: &mut Pose, a: f32) { let (s, c) = a.sin_cos(); for i in [HX, LF, RF, TX, BX, FX] { let (x, y) = (p[i], p[i + 1]); p[i] = x * c - y * s; p[i + 1] = x * s + y * c; } for i in [HW, CW, NW, LF + 5, RF + 5] { p[i] += a; } }
/// drawing back for a shot: as far as he has got with it, and through to the puck when he lets it go
pub fn wind(m: &Skater, t: f32, q: &Pose) -> Option<Pose> {
    if !on() { return None; } let w = m.wind as f32 + 2.0; let c = |n: &str, f: f32| Some(clips()[find(n)?].at(f)); let left = m.release() as f32 - t; let k = if m.letgo && left < 8.0 { ease(1.0 - left / 8.0) } else { 0.0 }; let high = ease((w - 7.0) / 15.0);
    let (wrist, slap) = if m.hand { (("WS_BKH", 11.0, 15.0), ("SS_BKH", 15.0, 18.0)) } else { (("WRISTSHO", 13.0, 20.0), ("SS_F", 17.0, 27.0)) }; let f = |(n, top, hit): (&str, f32, f32), long: f32| c(n, mix(top * ease(w / long), hit, k)); let mut p = between(&f(wrist, 13.0)?, &f(slap, 24.0)?, high); nearest(&mut p, &mut [0.0; N], q);
    for i in [BX, BY, BZ] { p[i] = mix(p[i], q[i], k * k); } Some(p)
}
/// How a goalkeeper stands: crouched, or easy while the puck is far away. `side` how fast he goes to his left, `ahead` forwards, `step` where
/// he is in the steps he takes for it
pub fn goalie(far: f32, time: f32, side: f32, ahead: f32, step: f32) -> Option<Pose> {
    if !on() { return None; } let set = between(&frame("SETPOS", 0.0), &frame("RELAXSET", 0.0), far); let c = |n: &str| clips()[find(n).unwrap_or(0)].round(step); let a = (side.abs() / 0.9).min(1.0); let b = ((ahead.abs() - 0.5) / 1.5).clamp(0.0, 1.0);
    let mut p = mixed(&[((1.0 - a) * (1.0 - b), set), (a * (1.0 - 0.6 * b), c(if side > 0.0 { "STEP_R" } else { "STEP_L" })), (b * (1.0 - 0.6 * a), c(if ahead > 0.0 { "SK8" } else { "BSK8" }))])?;
    let (a, b) = ((time * 2.1).sin(), (time * 0.9).sin()); p[HZ] += 0.006 * a; p[CL] += 0.014 * a; p[HX] += 0.012 * b; p[CR] += 0.02 * b; Some(p)
}
/// How he skates: one round of the recorded stride, in time with the beat of the game. `amp` how hard he pushes, `over` across in a bend, `back` backwards
pub struct Way { pub amp: f32, pub over: f32, pub back: f32, pub pace: f32, pub puck: f32, pub time: f32, pub beat: f32, pub kind: u8 }
fn mixed(l: &[(f32, Pose)]) -> Option<Pose> { let n: f32 = l.iter().map(|q| q.0).sum(); if n < 1e-3 { return None; } Some(std::array::from_fn(|i| l.iter().map(|q| q.0 * q.1[i]).sum::<f32>() / n)) }
/// hips, chest and head at rest and in the round, how far they lean over by themselves
pub fn skate(w: &Way) -> Option<(Pose, f32)> {
    if !on() { return None; } let c = |n: &str, p: f32| -> Option<Pose> { let c = &clips()[find(n)?]; Some(if c.p.len() < 3 { c.p[0] } else { c.round(p + c.beat) }) }; let b = w.beat; let fast = ((w.pace - 2.0) / 7.0).clamp(0.0, 1.0); let blend = |a: Pose, b: Pose, k: f32| between(&a, &b, k.clamp(0.0, 1.0)); let (l, r) = ((w.over).max(0.0), (-w.over).max(0.0)); // over > 0: to his left
    if w.kind == 2 { // the referee
        let calm = blend(c("ref_stnd", 0.0)?, c("ref_glid", 0.0)?, w.pace / 2.0); let on = mixed(&[((1.0 - l - r).max(0.0), c("ref_sk8", b)?), (l, c("rcsovf_r", b)?), (r, c("rcsovf_l", b)?)])?; let f = blend(calm, on, w.amp); let g = blend(c("rf_bgld", 0.0)?, mixed(&[((1.0 - l - r).max(0.0), c("ref_bsk8", b)?), (l, c("rbcsov_r", b)?), (r, c("rbcsov_l", b)?)])?, w.amp); return Some((blend(f, g, w.back), 0.0)); }
    let one = |calm: [&str; 4], go: [&str; 4], rear: [&str; 6]| -> Option<Pose> {
        let still = blend(c(calm[0], 0.0)?, c(calm[1], 0.0)?, w.pace / 2.5); let glide = mixed(&[((1.0 - l - r).max(0.0), still), (l, c(calm[3], 0.0)?), (r, c(calm[2], 0.0)?)])?;
        let ahead = blend(c(go[0], b)?, c(go[1], b)?, fast); let push = mixed(&[((1.0 - l - r).max(0.0), ahead), (l, c(go[3], b)?), (r, c(go[2], b)?)])?; let f = blend(glide, push, w.amp); if w.back < 0.01 { return Some(f); }
        let g = mixed(&[((1.0 - l - r).max(0.0), c(rear[0], 0.0)?), (l, c(rear[2], 0.0)?), (r, c(rear[1], 0.0)?)])?; let h = mixed(&[((1.0 - l - r).max(0.0), c(rear[3], b)?), (l, c(rear[5], b)?), (r, c(rear[4], b)?)])?; Some(blend(f, blend(g, h, w.amp), w.back)) };
    let bare = one(["wait2", "glide", "flturn", "frturn"], ["sk8n_sd", "sk8ff_sd", "csovf_l", "csovf_r"], ["glidbk_s", "blturn", "brturn", "bsk8", "bcsov_l", "bcsov_r"])?;
    let with = one(["P_STAND", "PUK_GLID", "PFLTURN", "PFRTURN"], ["PUK_SK8", "SK8FF_SP", "PCSOV_L", "PCSOV_R"], ["PGLDBK_S", "PBLTURN", "PBRTURN", "bsk8", "bcsov_l", "bcsov_r"])?;
    Some((blend(bare, with, w.puck), (0.36 * (l - r)) * mix(0.8, 1.0, w.amp)))
}
