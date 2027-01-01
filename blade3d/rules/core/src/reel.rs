//! Recorded moves, brought in as numbers of a pose (fit.rs). They are not played back stiffly: a smooth curve goes through the
//! recorded moments, one move runs over into the next, and the springs, the puck, the lean and the falls of body.rs work on top.
use super::*;
use std::{collections::HashMap, sync::{OnceLock, atomic::{AtomicBool, Ordering::Relaxed}}};
pub struct Clip { pub group: String, pub name: String, pub fps: f32, pub kind: u32, pub p: Vec<Pose>, /// how he has travelled and turned since the beginning; where the puck is; what happens
    pub path: Vec<[f32; 3]>, pub puck: Vec<V3>, pub told: Vec<u16>, /// for what goes round: how far its beat is off ours
    pub beat: f32 }
struct All { l: Vec<Clip>, by: HashMap<String, usize> }
static ALL: OnceLock<All> = OnceLock::new();
static ON: AtomicBool = AtomicBool::new(true);
pub fn on() -> bool { ON.load(Relaxed) && ALL.get().is_some() }
pub fn switch(y: bool) { ON.store(y, Relaxed); }
pub fn clips() -> &'static [Clip] { ALL.get().map_or(&[], |a| &a.l) }
pub fn find(n: &str) -> Option<usize> { ALL.get().and_then(|a| a.by.get(n).copied()) }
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
        if n > 5 { let own = beat(|p| stride(p)[1] - stride(p + 0.5)[1]); c.beat = beat(|p| { let q = c.round(p); q[LF + 1] - q[RF + 1] }) - own; } if c.group.starts_with("g_") { by.entry(c.name.clone()).or_insert(l.len()); } else { by.insert(c.name.clone(), l.len()); } l.push(c); o += 44 + n * w * 2;
    } Some(All { l, by })
}
fn curve(a: &Pose, b: &Pose, c: &Pose, d: &Pose, u: f32) -> Pose { let (u2, u3) = (u * u, u * u * u); std::array::from_fn(|i| { let (m0, m1) = ((c[i] - a[i]) * 0.5, (d[i] - b[i]) * 0.5); (2.0 * u3 - 3.0 * u2 + 1.0) * b[i] + (u3 - 2.0 * u2 + u) * m0 + (3.0 * u2 - 2.0 * u3) * c[i] + (u3 - u2) * m1 }) }
impl Clip {
    pub fn lasts(&self) -> f32 { (self.p.len() - 1) as f32 / self.fps }
    /// at a frame, with anything between two of them
    pub fn at(&self, f: f32) -> Pose { let n = self.p.len() as i32; let f = f.clamp(0.0, (n - 1) as f32); let i = f.floor() as i32; let g = |k: i32| &self.p[k.clamp(0, n - 1) as usize]; let mut o = curve(g(i - 1), g(i), g(i + 1), g(i + 2), f - i as f32); if self.name.starts_with("HIPHIT") { let (a, b, u) = (g(i), g(i + 1), f - i as f32); for c in [HL, CL, NL, LF + 3, RF + 3] { let (x, y) = (M3::rot(a[c], a[c + 1], a[c + 2]), M3::rot(b[c], b[c + 1], b[c + 2])); let m = M3(x.0.mix(y.0, u), x.1.mix(y.1, u), x.2.mix(y.2, u)).tidy(); let near = if u < 0.5 { a } else { b }; o[c] = m.1.z.atan2(m.2.z); o[c + 1] = (-m.0.z).clamp(-1.0, 1.0).asin(); o[c + 2] = m.0.y.atan2(m.0.x); nearest(&mut o, &mut [0.0; N], near); } } o }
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
pub struct Play { pub clip: usize, map: Vec<(f32, f32)>, pub f: f32, rate: f32, pub k: f32, act: Act, pub over: bool, /// round and round between two frames once it is there
    sway: Option<(f32, f32)>, /// where our own pose knows better where the blade (1), the left (2) or the right hand (4) has to be, and when
    help: (u8, f32, f32), /// only the upper part of him
    top: bool, since: f32, /// he turns with it: 1 and stays turned until it is over, 2 and has come back by the end; what of our own stays as it is: blade 1, left 2, right hand 4
    turn: u8, own: u8 }
#[derive(Clone, Default)]
pub struct Reels { pub one: Option<Play>, last: (Option<Act>, f32), still: f32, count: u32, quick: f32, side: f32 }
fn pick(n: &[&str], c: u32) -> Option<usize> { let c = c as usize; (0..n.len()).find_map(|i| find(n[(c + i) % n.len()])) }
/// left and right as in the recordings: their l is his right
fn lr(n: &str, left: bool) -> String { format!("{n}{}", if left { "R" } else { "L" }) }
fn lrs(n: &str, left: bool) -> String { format!("{n}{}", if left { "r" } else { "l" }) }
impl Reels {
    fn start(&self, m: &Skater, held: bool, puck: bool, whole: f32) -> Option<Play> {
        let c = self.count.wrapping_mul(7).wrapping_add(m.own as u32 * 3 + (m.card.weight * 10.0) as u32); let flip = m.card.right && m.role != 0; let _ = puck;
        let play = |clip: Option<usize>, map: &[(f32, f32)]| clip.map(|clip| Play { clip, map: map.to_vec(), f: map[0].1, rate: clips()[clip].fps / 60.0, k: 1.0, act: m.act, over: false, sway: None, help: (0, 0.0, 1.0), top: false, since: 0.0, turn: 0, own: 0 });
        let with = |p: Option<Play>, help: (u8, f32, f32)| p.map(|p| Play { help, ..p });
        let (sl, sr) = { let l = m.kind & 1 == 0; (l != flip, !(l != flip)) }; let _ = sr;
        if m.role == 0 { return self.keeper(m, &play); }
        match m.act {
            Act::Shot if m.wobble => None,
            Act::Shot => { let p = if m.hand { if m.wind > 12 { play(pick(&["SS_BKH"], 0), &[(0.0, 18.5), (22.0, 34.0)]) } else { play(pick(&["WS_BKH"], 0), &[(0.0, 15.5), (22.0, 33.0)]) } } else if m.wind > 10 { play(find("SS_F"), &[(0.0, 27.5), (22.0, 45.0)]) } else { play(pick(if m.wind > 3 { &["WRISTSHO"] } else { &["WRISTSHO", "NOLAN", "LEMIEUX"] }, c), &[(0.0, 20.5), (22.0, 36.0)]) }; let p = p.map(|mut p| { let n = &clips()[p.clip].name; let hit = match n.as_str() { "SS_L" => 29.5, "NOLAN" => 34.5, "LEMIEUX" => 17.5, _ => p.map[0].1 }; let d = hit - p.map[0].1; for q in p.map.iter_mut() { q.1 += d; } p }); with(p, (1, 0.0, 5.0)) }
            Act::Pass => { let p = if m.hand { play(pick(&["PBKH_FWD", "PBKH_SW"], c), &[(0.0, 18.0), (24.0, 29.0)]) } else { play(pick(&["PFH_FWD"], c), &[(0.0, 14.0), (24.0, 29.0)]) }; let p = p.map(|mut p| { if clips()[p.clip].name == "PBKH_SW" { p.map = vec![(0.0, 11.0), (24.0, 21.0)]; } p }); with(p, (1, 0.0, 6.0)) }
            Act::Flip => with(play(pick(&[if m.hand { "FLIPP_BK" } else { "FLIPP_FW" }], 0), &if m.hand { [(0.0, 12.0), (26.0, 34.0)] } else { [(0.0, 6.0), (26.0, 26.0)] }), (1, 0.0, 6.0)),
            Act::Saucer => with(play(pick(&[if m.hand { "ROOFPUKB" } else { "FLIPP_FW" }], 0), &[(0.0, 5.0), (26.0, 24.0)]), (1, 5.0, 8.0)),
            Act::Poke => { let n = ["POKE_F", "POKECH", "POKE_R", "POKE_L"][c as usize % 4]; let hit = match n { "POKECH" => 6.0, "POKE_L" => 5.0, _ => 7.0 }; with(play(find(n), &[(0.0, hit - 4.0), (6.0, hit), (11.0, hit + 0.8), (22.0, hit + 4.5)]), (1, 8.0, 9.0)) }
            Act::Hook => with(play(pick(&["HOOK_F", "HOOK_F", "HOOK_L"], c), &[(0.0, 1.0), (7.0, 4.5), (30.0, 12.0)]), (1, 14.0, 24.0)),
            Act::Grab => with(play(find("HOLD"), &[(0.0, 2.0), (8.0, 6.0), (30.0, 14.0)]), (2, 13.0, 20.0)),
            Act::Tug { stick } => if stick { with(play(find("HOOK_F"), &[(0.0, 3.0), (40.0, 13.0)]), (1, 20.0, 30.0)) } else { with(play(find("HOLD"), &[(0.0, 6.0), (40.0, 20.0)]), (2, 20.0, 30.0)) },
            Act::Held => play(pick(&["STUMBL3", "STUMBL5"], c), &[(0.0, 1.0), (40.0, 12.0)]),
            Act::Hit(0) => play(pick(&["CRSCHK_F", "HIGH_ST"], c / 3), &[(0.0, 1.0), (4.0, 2.6), (24.0, 9.0)]),
            Act::Hit(1) => play(pick(&["SHOUL_F", "ROUGHING"], c / 3), &[(0.0, 2.5), (5.0, 5.0), (24.0, 9.0)]),
            Act::Hit(k) => { let left = (k == 2) != flip; let n = ["SHOUL_", "ELBOW_", "CRSCHK_"][(c / 2) as usize % 3]; let hit = if n == "CRSCHK_" || n != "CRSCHK_" && !left { 2.0 } else { 5.0 }; play(find(&lr(n, left)), &[(0.0, hit - 1.0), (4.0, hit), (24.0, hit + 5.5)]) }
            Act::Hip => play(find(&lr("HIP_", sl)), &[(0.0, 1.0), (20.0, 5.5), (36.0, 9.0)]),
            Act::Recoil => play(pick(&["HIHIT_F", "STUMBL1", "STUMBL5"], c), &[(0.0, 1.0), (24.0, 7.0)]),
            Act::Reel if m.kind == 32 => None,
            Act::Reel => play(pick(&["HIHIT_F", "HIHIT_R", "HIHIT_L", "STUMBL1", "STUMBL5"], c), &[(0.0, 1.0), (25.0, 7.5)]),
            Act::Block if m.kind & 1 == 0 => with(play(pick(&["BLOC_KNL", "BLOC_F"], c), &[(0.0, 1.0), (10.0, 5.0), (40.0, 9.0), (60.0, 15.0)]), (0, 0.0, 1.0)),
            Act::Block => play(find(&lr("BLOC_", (m.kind & 2 == 0) != flip)), &[(0.0, 1.0), (14.0, 7.0), (46.0, 9.5), (70.0, 22.0)]),
            Act::Reverse => play(find(if whole > 0.0 { "SPINA_R" } else { "SPINA_L" }), &[(0.0, 2.0), (34.0, 34.0)]),
            Act::Stop => { let left = held; let n = if m.back { "stpbw_" } else if m.v.len() > 4.0 { "qstp_" } else { "casstp" }; let turned = m.turning.abs() > 0.4; play(find(&lrs(n, left)), &[(0.0, 3.0), (16.0, 11.0), (30.0, 16.0)]).map(|p| Play { turn: if turned { 0 } else { 1 }, ..p }) }
            Act::Joy if m.kind < 3 => { let n = ["CELEBR3", "CELEBR13", "CELEBR8", "CELEBR9", "CELEBR5"][(c / 2) as usize % 5]; play(find(n), &[(0.0, 0.0)]).map(|p| Play { sway: match n { "CELEBR8" => Some((14.0, 29.0)), "CELEBR9" => Some((16.0, 34.0)), _ => None }, ..p }) }
            Act::Draw => play(pick(&["FOFSHUF1", "FOFSHUF2", "FOFSHUF3"], c), &[(0.0, 0.0)]).map(|p| Play { sway: Some((0.0, (clips()[p.clip].p.len() - 1) as f32)), help: (1, 0.0, 9999.0), ..p }),
            Act::Down { back } => if m.t >= 60 { self.up(m, back, c) } else { let n = if back { if m.kit & 1 != 0 { "HGHIT_FF" } else { ["HGHIT_FF", "HIPHIT_R"][(c as usize % 4) / 3] } } else { ["HGHIT_BF", "BIGHIT_B"][c as usize % 2] }; play(find(n), &[(0.0, 2.0)]).map(|p| Play { rate: p.rate * if n == "HIPHIT_R" { 0.75 } else { 1.0 }, ..p }) },
            Act::Sign(n) => { use crate::law::*; let n = match n { ICING => "cl_icing", GOAL_ => "cl_goal", WASH => "cl_wsnog", HOOKING => "cl_hook", HOLDING => "cl_hold", TRIPPING => "cl_trip", SLASHING => "cl_slash", CROSS => "cl_crchk", ELBOW => "cl_elbow", HIGH => "cl_higst", BOARDING => "cl_board", CHARGING => "cl_charg", INTERFERENCE => "cl_intrf", ROUGHING => "cl_rough", FIGHTING => "cl_misco", _ => return None }; play(find(n), &if n == "cl_wsnog" { [(0.0, 0.0), (0.1, 0.0)] } else { [(0.0, 0.0), (26.0, 1.0)] }) }
            Act::Fight(b) => { use crate::fight::Blow::*; let b_ = b.is(); let (hit, all) = (b_.0 as f32, b_.1 as f32); let to = |n: &str, h: f32, e: f32| play(find(n), &[(0.0, (h - 3.5).max(0.0)), (hit, h), (hit + 2.0, h + 0.7), (all, e)]).map(|p| Play { help: (4, hit - 1.5, 5.0), ..p });
                match b { Jab => to("JAB", 4.0, 9.0), Low => to("JAB", 4.0, 9.0), Cross => to("HAYMKR", 8.0, 15.0), Hook => to("HOOK", 6.3, 14.0), Upper => to("PIPE", 8.0, 15.0), Duck => play(find(if m.kind & 1 == 0 { "AVOIDLT" } else { "AVOIDRT" }), &[(0.0, 3.0), (5.0, 7.0), (14.0, 9.0), (22.0, 14.0)]),
                    Hurt(k) if !m.wobble && m.hood < 0.05 => match k { 0 => play(find("PIPER"), &[(0.0, 8.0), (18.0, 14.0)]), 1 | 2 => play(find("HOOKR"), &[(0.0, 6.5), (18.0, 13.0)]), _ => None },
                    Floor => play(pick(&["NOCK_BCK", "NOCK_KNE"], c), &[(0.0, 1.0)]), _ => None } }
            _ => None,
        }
    }
    /// up again from where he lies; it goes on while he rises
    fn up(&self, m: &Skater, back: bool, c: u32) -> Option<Play> { let n = if back { "RECV_BFS" } else { ["GETUP_F", "GTUP_CHT"][c as usize % 2] }; let clip = find(n)?; let end = (clips()[clip].p.len() - 1) as f32; Some(Play { clip, map: vec![(0.0, 0.0), (62.0, 0.0), (140.0, end)], f: 0.0, rate: 0.25, k: 1.0, act: m.act, over: false, sway: None, help: (0, 0.0, 1.0), top: false, since: 0.0, turn: 2, own: 0 }) }
    fn keeper(&self, m: &Skater, play: &dyn Fn(Option<usize>, &[(f32, f32)]) -> Option<Play>) -> Option<Play> {
        use crate::keeper::Kind::*; let Act::Save(k) = m.act else { return None; }; let n = crate::keeper::lasts(k) as f32; let e = (n - 9.0).max(14.0); let p = |n: &str, hit: f32, last: f32| play(find(n), &[(0.0, (hit - 3.0).max(0.0)), (7.0, hit), (e.max(8.0), last)]); let g = &m.guard; let side = |n: &str, s: i8| lr(n, s > 0);
        let own = match k { Stack(_) | Dive => 0, Stick(_) => 2, _ => 7 };
        match k { Glove => if g.glove.y > 0.85 { p("GLOV_HI", 5.0, 9.0) } else { p("GLOV_LO", 5.0, 9.0) }, Block => if g.block.y > 0.85 { p("BLOC_HI", 6.5, 12.0) } else { p("BLOC_LO", 6.5, 12.0) }, Body => p("GUT", 6.0, 14.0), Stick(s) => p(&side("STICK_", s), 5.0, 12.0), Kick(s) => p(&side("SKSAV_", s), 8.0, 12.0),
            Stack(s) => play(find(if s > 0 { "HBRSTACK" } else { "HBLSTACK" }), &[(0.0, 3.0), (13.0, 17.0), (e, 24.0)]), Dive => play(find("DIVE_F"), &[(0.0, 4.0), (12.0, 17.0), (e, 29.0)]), _ => None }.map(|p| Play { own, ..p })
    }
    /// every picture: goes on, begins or lets go
    pub fn step(&mut self, m: &Skater, t: f32, dt: f32, puck: bool, left: bool, whole: f32) {
        if !on() { self.one = None; return; } let new = self.last.0 != Some(m.act) || t + 2.0 < self.last.1; let was = self.last.0; self.last = (Some(m.act), t); let lag = 3.0;
        // what begins
        let rising = matches!((was, m.act), (Some(Act::Down { .. }), Act::Rise { .. })) && self.one.as_ref().is_some_and(|p| !p.over);
        let late = matches!(m.act, Act::Down { .. }) && m.t >= 60 && self.one.as_ref().is_none_or(|p| !clips()[p.clip].name.contains("UP") && !clips()[p.clip].name.starts_with("REC"));
        if new && !rising || late { self.count = self.count.wrapping_add(1); if let Some(p) = self.start(m, left, puck, whole) { self.one = Some(p); } else if let Some(p) = &mut self.one { p.over = true; } }
        // standing about: he wipes his face, looks at his skates, stretches
        let idle = m.act == Act::Free && m.role != 0 && m.team < 2 && m.kit == 0 && !puck && m.v.len() < 0.5 && m.push < 0.1 && m.turning.abs() < 0.3; self.still = if idle { self.still + dt } else { 0.0 };
        if self.still > 2.5 && self.one.is_none() { self.count = self.count.wrapping_add(1); self.still = -3.0 - (self.count * 5 % 7) as f32; let c = self.count.wrapping_mul(5).wrapping_add(m.own as u32 * 3 + (m.card.weight * 10.0) as u32 + m.team as u32); if let Some(clip) = pick(&["WIPEFACE", "CHKSKT", "STRETCH", "CHKSTK", "CST_L", "CST_R", "CST_F", "CST_B", "l_strk", "r_strk", "f_strk", "JUMPUK"], c) { self.one = Some(Play { clip, map: vec![], f: 0.0, rate: clips()[clip].fps / 60.0, k: 0.0, act: Act::Free, over: false, sway: None, help: (0, 0.0, 1.0), top: false, since: 0.0, turn: 0, own: 0 }); } }
        // off he goes
        let quick = m.v.len(); if m.act == Act::Free && m.push > 0.5 && quick > 0.25 && self.quick < 0.25 && self.one.is_none() && m.role != 0 && m.team < 2 && m.kit == 0 && let Some(clip) = find(if m.back { "bstart" } else if puck { "PSTART_F" } else { "start_f" }) { let end = (clips()[clip].p.len() - 1) as f32; self.one = Some(Play { clip, map: vec![], f: 1.0, rate: (end / 20.0).max(0.5), k: 0.0, act: Act::Free, over: false, sway: None, help: (0, 0.0, 1.0), top: false, since: 0.0, turn: 0, own: 0 }); } self.quick = if quick > 2.0 { 9.0 } else if quick < 0.25 && m.push < 0.3 { 0.0 } else { self.quick };
        // from one side of the stick to the other
        if puck && m.act == Act::Free && self.side * m.side < 0.0 && self.side != 0.0 && self.one.is_none() && !m.back && let Some(clip) = find(&lr("DEKE_", m.side > 0.0)) { self.one = Some(Play { clip, map: vec![], f: 3.0, rate: 0.9, k: 0.0, act: Act::Free, over: false, sway: None, help: (1, 0.0, 9999.0), top: true, since: 0.0, turn: 0, own: 0 }); } if m.side.abs() > 0.3 { self.side = m.side; }
        let Some(p) = &mut self.one else { return; }; p.since += dt * 60.0; let c = &clips()[p.clip]; let end = (c.p.len() - 1) as f32; let free = p.act == Act::Free;
        if free { let go = match c.name.as_str() { "PSTART_F" | "start_f" | "bstart" => m.act == Act::Free, n if n.starts_with("DEKE") => m.act == Act::Free && puck, _ => idle }; if !go || p.f >= end - 6.0 * p.rate { p.over = true; } }
        if p.over { p.k -= dt / if free { 0.30 } else { 0.24 + 0.16 * c.at(p.f)[BZ].clamp(0.0, 2.2) }; p.f += p.rate * dt * 60.0; if p.k <= 0.0 { self.one = None; } return; }
        p.k = (p.k + dt / if free { 0.22 } else { 0.06 }).min(1.0); if free { p.f += p.rate * dt * 60.0; return; }
        let t = match m.act { Act::Rise { .. } => 112.0 + t, Act::Draw if m.wind > 0 => 0.0, _ => t } + lag; let l = p.map[p.map.len() - 1]; p.f = if t >= l.0 { l.1 + (t - l.0) * p.rate } else { let i = p.map.windows(2).position(|w| t < w[1].0).unwrap_or(0); let (a, b) = (p.map[i], p.map[i + 1]); mix(a.1, b.1, ((t - a.0) / (b.0 - a.0)).clamp(0.0, 1.0)) };
        if let Some((a, b)) = p.sway { if p.f > b { let l = b - a; let u = ((p.f - b) * 0.6 / l).rem_euclid(2.0); let u = if u < 1.0 { 1.0 - u } else { u - 1.0 }; p.f = a + l * (0.5 - 0.5 * (u * PI).cos()); } } else if p.f >= end && matches!(m.act, Act::Joy | Act::Sign(crate::law::WASH)) { p.over = true; }
    }
    pub fn flips(&self) -> bool { self.one.as_ref().is_some_and(|p| clips()[p.clip].name.starts_with("HIPHIT")) }
    /// what is played comes over our own pose
    pub fn put(&self, q: &Pose, t: f32, blade: bool) -> Pose {
        let Some(p) = &self.one else { return *q; }; let mut a = clips()[p.clip].at(p.f); for i in [TZ, FZ] { a[i] = a[i].max(0.09); } let k = ease(p.k); let h = if p.help.0 == 0 || p.over { 0.0 } else { let u = (((t - p.help.1).abs() - if p.help.0 == 4 { 5.0 } else { 0.0 }).max(0.0) / p.help.2).min(1.0); 1.0 - u * u * (3.0 - 2.0 * u) }; if p.turn > 0 { let c = &clips()[p.clip]; let e = (c.p.len() - 1) as f32; let y = c.way(p.f)[2] - if p.turn == 2 { c.way(e)[2] * ease(p.f / e) } else { 0.0 }; turn(&mut a, y); a[NW] -= if p.turn == 1 { 0.55 * y } else { 0.0 }; } nearest(&mut a, &mut [0.0; N], q); for (b, n) in [(1u8, BX), (2, FX), (4, TX)] { if p.own & b != 0 { a[n..n + 3].copy_from_slice(&q[n..n + 3]); } }
        if h > 0.0 { let (n, l): (usize, usize) = match p.help.0 { 1 => (BX, 3), 2 => (FX, 3), _ => (TX, 3) }; if p.help.0 == 4 { for i in [FX, FX + 1, FX + 2, EL, ER] { a[i] = mix(a[i], q[i], h); } for i in HX..NL { a[i] = mix(a[i], q[i], 0.8 * h); } } for i in n..n + l { a[i] = mix(a[i], q[i], h); } if p.help.0 == 2 { a[GR] = mix(a[GR], q[GR], h); } } let _ = blade;
        let mut o: Pose = std::array::from_fn(|i| if p.top && (i < CL || (LF..TX).contains(&i)) { q[i] } else { mix(q[i], a[i], k) }); swing(&mut o, q, &a, k); o
    }
}
/// only the hands and the stick, part of the way from a to b
pub fn over(a: &Pose, b: &Pose, k: f32) -> Pose { let mut o: Pose = std::array::from_fn(|i| if (TX..=FZ).contains(&i) { mix(a[i], b[i], k) } else { b[i] }); swing(&mut o, a, b, k); o }
/// a stick that goes from one way of holding it to another swings round his hand, it does not pass through it
fn swing(o: &mut Pose, a: &Pose, b: &Pose, k: f32) {
    let w = |p: &Pose| v3(p[BX] - p[TX], p[BY] - p[TY], p[BZ] - p[TZ]); let (u, v) = (w(a), w(b)); let (l, m) = (u.len(), v.len()); if l < 0.05 || m < 0.05 { return; } let (u, v) = (u * (1.0 / l), v * (1.0 / m)); let c = u.dot(v).clamp(-1.0, 1.0); let t = c.acos() * k;
    let mut side = v - u * c; if side.len() < 0.05 { if c > 0.0 { return; } side = v3(-1.0, 0.0, 0.0) - u * -u.x; } let n = (u * t.cos() + side.unit() * t.sin()) * mix(l, m, k); o[BX] = o[TX] + n.x; o[BY] = o[TY] + n.y; o[BZ] = (o[TZ] + n.z).max(0.0);
}
/// the whole man turned round where he stands
fn turn(p: &mut Pose, a: f32) { let (s, c) = a.sin_cos(); for i in [HX, LF, RF, TX, BX, FX] { let (x, y) = (p[i], p[i + 1]); p[i] = x * c - y * s; p[i + 1] = x * s + y * c; } for i in [HW, CW, NW, LF + 5, RF + 5] { p[i] += a; } }
/// drawing back for a shot: as far as he has got with it, and through to the puck when he lets it go
pub fn wind(m: &Skater, t: f32, q: &Pose) -> Option<Pose> {
    if !on() || m.wobble { return None; } let w = m.wind as f32 + 2.0; let c = |n: &str, f: f32| Some(clips()[find(n)?].at(f)); let left = m.release() as f32 - t; let k = if m.letgo && left < 8.0 { ease(1.0 - left / 8.0) } else { 0.0 }; let high = ((w - 9.0) / 8.0).clamp(0.0, 1.0);
    let (wrist, slap) = if m.hand { (("WS_BKH", 11.0, 15.0), ("SS_BKH", 15.0, 18.0)) } else { (("WRISTSHO", 13.0, 20.0), ("SS_F", 17.0, 27.0)) }; let f = |(n, top, hit): (&str, f32, f32), long: f32| c(n, mix(top * ease(w / long), hit, k)); let mut p = between(&f(wrist, 13.0)?, &f(slap, 24.0)?, high); nearest(&mut p, &mut [0.0; N], q);
    for i in [BX, BY, BZ] { p[i] = mix(p[i], q[i], k * k); } Some(p)
}
/// how a goalkeeper stands: crouched, or easy while the puck is far away
pub fn goalie(far: f32, time: f32) -> Option<Pose> { if !on() { return None; } let mut p = between(&clips()[find("SETPOS")?].p[0], &clips()[find("RELAXSET")?].p[0], far); let (a, b) = ((time * 2.1).sin(), (time * 0.9).sin()); p[HZ] += 0.006 * a; p[CL] += 0.014 * a; p[HX] += 0.012 * b; p[CR] += 0.02 * b; Some(p) }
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
