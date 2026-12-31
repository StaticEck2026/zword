//! The stadium: a crowd made of many single voices, whistles, pads, boots. Everything is worked out here when the app starts, nothing is recorded.
use std::{f32::consts::{PI, TAU}, sync::{Arc, Mutex}};
/// the sounds are kept at this many samples a second
pub const RATE: usize = 32000;
const LONG: usize = RATE * 11;

#[derive(Clone, Copy, PartialEq, Debug)] pub enum Fx { Whistle, Long, Hut, Snap, Kick, Punt, Catch, Hit, Crash, Bounce, Ooh, Groan, Horn }
const FX: usize = 13;
/// what the surface tells the stadium
#[derive(Clone, Copy, PartialEq, Debug)] pub enum Cue {
    /// a sound, how loud, after how many seconds
    At(Fx, f32, f32),
    /// how the home crowd takes it: from -1 (horror) to 1 (points)
    Joy(f32),
    Boo(f32),
    /// how loud they are meanwhile, 0 to 1
    Tense(f32),
    /// whether the match is on the screen and going on
    Open(bool),
    /// everything that rings on stops
    Still,
}
struct Dice(u32); impl Dice { fn f(&mut self) -> f32 { self.0 ^= self.0 << 13; self.0 ^= self.0 >> 17; self.0 ^= self.0 << 5; (self.0 >> 8) as f32 / 16777216. } fn to(&mut self, a: f32, b: f32) -> f32 { a + (b - a) * self.f() } fn n(&mut self) -> f32 { self.f() * 2. - 1. } }
/// a resonance
#[derive(Clone, Copy)] struct Ring { a: f32, b: f32, g: f32, y: [f32; 2] }
impl Ring { fn new(f: f32, wide: f32) -> Ring { let q = (-PI * wide / RATE as f32).exp(); let w = TAU * f / RATE as f32; Ring { a: 2. * q * w.cos(), b: -q * q, g: (1. - q * q) * w.sin().max(0.02), y: [0.; 2] } } fn go(&mut self, x: f32) -> f32 { let y = self.g * x + self.a * self.y[0] + self.b * self.y[1]; self.y = [y, self.y[0]]; y } }
/// how a mouth stands: three resonances and how strong each is
type Mouth = [(f32, f32); 3];
const AH: Mouth = [(760., 1.), (1250., 0.8), (2600., 0.35)]; const EH: Mouth = [(560., 1.), (1800., 0.6), (2550., 0.4)]; const OH: Mouth = [(480., 1.), (900., 0.8), (2500., 0.14)]; const OO: Mouth = [(340., 1.), (760., 0.6), (2300., 0.08)]; const UH: Mouth = [(620., 1.), (1180., 0.7), (2450., 0.25)]; const EE: Mouth = [(330., 0.9), (2200., 0.6), (2900., 0.45)];
/// One voice for a while, added to `o` from sample `at` (round and round when it is a loop): tone from `f0` over `f1` to `f2`.
struct Sung { at: usize, long: f32, tone: [f32; 3], mouth: Mouth, loud: f32, rise: f32, breath: f32 }
fn sing(o: &mut [f32], z: &mut Dice, s: Sung, round: bool) {
    let n = (s.long * RATE as f32) as usize; let k = z.to(0.9, 1.14); let mut r = s.mouth.map(|m| (Ring::new(m.0 * k, 70. + m.0 * 0.07), m.1)); let (mut p, mut wob) = (z.f(), z.f() * TAU); let speed = z.to(4.5, 6.5) * TAU / RATE as f32; let mut low = 0.; let mut rough = 0.; let mut t = vec![0f32; n];
    for i in 0..n { let u = i as f32 / n as f32; let f = if u < 0.35 { s.tone[0] + (s.tone[1] - s.tone[0]) * (u / 0.35) } else { s.tone[1] + (s.tone[2] - s.tone[1]) * ((u - 0.35) / 0.65) }; wob += speed; rough += (z.n() - rough) * 0.004; let f = f * (1. + 0.012 * wob.sin() + rough * 0.5); p += f / RATE as f32; p -= p.floor();
        // the throat opens slowly and shuts at once
        let open = if p < 0.6 { (p / 0.6 * PI).sin() * p / 0.6 } else { 0. }; let x = (open - low) * 3.; low += (open - low) * 0.35; let x = x + z.n() * s.breath; let e = (u * s.long / s.rise).min(1.) * ((1. - u) * 3.2).min(1.); let v: f32 = r.iter_mut().map(|(r, g)| r.go(x) * *g).sum(); t[i] = v * e * e }
    // nobody stands out because his tone happens to suit his mouth
    level(&mut t, s.loud * 0.1); for (i, v) in t.iter().enumerate() { let j = s.at + i; let j = if round { j % o.len() } else if j < o.len() { j } else { return }; o[j] += v }
}
fn level(o: &mut [f32], to: f32) { let e = (o.iter().map(|x| x * x).sum::<f32>() / o.len() as f32).sqrt().max(1e-9); for x in o { *x *= to / e } }
fn peak(o: &mut [f32], to: f32) { let e = o.iter().fold(1e-9f32, |a, x| a.max(x.abs())); for x in o { *x *= to / e } }
/// the end of a loop runs into its beginning: what rushes is made longer and laid over itself
fn rush(z: &mut Dice, o: &mut [f32], bands: &[(f32, f32, f32)], loud: f32) { let over = RATE / 2; let n = o.len(); let mut r: Vec<(Ring, f32, f32, f32)> = bands.iter().map(|b| (Ring::new(b.0, b.1), b.2, 1., z.f() * TAU)).collect(); let mut t = vec![0f32; n + over]; for x in t.iter_mut() { let w = z.n(); *x = r.iter_mut().map(|(r, g, k, ph)| { *ph += z.n() * 0.02; *k += (0.75 + 0.35 * ph.sin() - *k) * 0.0004; r.go(w) * *g * *k }).sum() } for i in 0..over { let u = i as f32 / over as f32; t[i] = t[i] * u.sqrt() + t[n + i] * (1. - u).sqrt() } level(&mut t[..n], loud); for (a, b) in o.iter_mut().zip(&t) { *a += b } }

pub struct Bank { murmur: Vec<f32>, cheer: Vec<f32>, clap: Vec<f32>, boo: Vec<f32>, fx: Vec<Vec<f32>> }
impl Bank {
    /// takes a second or two; done beside everything else
    pub fn new() -> Bank { let (mut a, mut b, mut c, mut d) = (vec![], vec![], vec![], vec![]); let mut fx = vec![]; std::thread::scope(|s| { let h = [s.spawn(murmur), s.spawn(cheer), s.spawn(boo)]; c = claps(); fx = effects(); let mut h = h.into_iter().map(|h| h.join().unwrap_or_default()); a = h.next().unwrap(); b = h.next().unwrap(); d = h.next().unwrap(); }); Bank { murmur: a, cheer: b, clap: c, boo: d, fx } }
}
/// people talking, some calling out
fn murmur() -> Vec<f32> { let mut z = Dice(77); let mut o = vec![0.; LONG]; for i in 0..2600 { let woman = z.f() < 0.4; let f = if woman { z.to(180., 280.) } else { z.to(95., 160.) }; let call = i % 36 == 0; let m = [AH, EH, OH, UH, EE, OO][(z.f() * 6.) as usize % 6]; let k = if call { 1.9 } else { 1. }; let s = Sung { at: (z.f() * LONG as f32) as usize, long: if call { z.to(0.3, 0.7) } else { z.to(0.1, 0.32) }, tone: [f * k, f * k * z.to(1., 1.25), f * k * z.to(0.8, 1.)], mouth: m, loud: z.to(0.3, 1.) * if call { 0.8 } else { 1. }, rise: 0.04, breath: 0.12 }; sing(&mut o, &mut z, s, true) } level(&mut o, 0.1); rush(&mut z, &mut o, &[(280., 260., 1.), (620., 500., 0.8), (1400., 1300., 0.4)], 0.06); level(&mut o, 0.1); o }
/// thousands shouting for joy: long open calls over a broad roar
fn cheer() -> Vec<f32> { let mut z = Dice(4242); let mut o = vec![0.; LONG]; for i in 0..520 { let woman = z.f() < 0.4; let f = if woman { z.to(420., 720.) } else { z.to(230., 430.) }; let m = [AH, AH, EH, OH, AH, EE][(z.f() * 6.) as usize % 6]; let whoop = i % 9 == 0; let s = Sung { at: (z.f() * LONG as f32) as usize, long: if whoop { z.to(0.35, 0.8) } else { z.to(0.7, 2.1) }, tone: if whoop { [f * 0.7, f * 1.1, f * 1.7] } else { [f * 0.85, f * z.to(1., 1.15), f * z.to(0.7, 0.95)] }, mouth: m, loud: z.to(0.25, 1.), rise: 0.09, breath: 0.3 }; sing(&mut o, &mut z, s, true) } level(&mut o, 0.1); rush(&mut z, &mut o, &[(520., 420., 0.9), (1050., 700., 1.), (1900., 1300., 0.7), (3300., 2600., 0.35)], 0.14); level(&mut o, 0.16);
    // whistling through the fingers, here and there
    for _ in 0..9 { let at = (z.f() * LONG as f32) as usize; let n = (z.to(0.3, 0.7) * RATE as f32) as usize; let (a, b) = (z.to(1700., 2300.), z.to(2300., 3100.)); let mut p = 0f32; let g = z.to(0.012, 0.03); for i in 0..n { let u = i as f32 / n as f32; p += TAU * (a + (b - a) * (u * PI).sin()) / RATE as f32; o[(at + i) % LONG] += p.sin() * g * (u * PI).sin() } } o }
fn boo() -> Vec<f32> { let mut z = Dice(909); let mut o = vec![0.; LONG]; for _ in 0..230 { let f = if z.f() < 0.25 { z.to(190., 250.) } else { z.to(100., 175.) }; let s = Sung { at: (z.f() * LONG as f32) as usize, long: z.to(1.4, 2.8), tone: [f * 1.05, f * 1.08, f * 0.86], mouth: if z.f() < 0.8 { OO } else { OH }, loud: z.to(0.4, 1.), rise: 0.16, breath: 0.1 }; sing(&mut o, &mut z, s, true) } level(&mut o, 0.13); rush(&mut z, &mut o, &[(300., 240., 1.), (700., 500., 0.5)], 0.05); level(&mut o, 0.13); o }
fn claps() -> Vec<f32> { let mut z = Dice(31337); let mut o = vec![0.; LONG]; for _ in 0..240 { let every = z.to(0.19, 0.3); let mut t = z.f() * every; let (f, g) = (z.to(850., 2300.), z.to(0.2, 1.)); while t < LONG as f32 / RATE as f32 { let mut r = [Ring::new(f, 500.), Ring::new(f * 1.9, 1100.)]; let at = (t * RATE as f32) as usize; for i in 0..RATE / 40 { let x = z.n() * (-(i as f32) / 90.).exp(); o[(at + i) % LONG] += (r[0].go(x) + r[1].go(x) * 0.5) * g } t += every * z.to(0.9, 1.1) } } level(&mut o, 0.1); o }
fn effects() -> Vec<Vec<f32>> { let mut z = Dice(5150); let s = |t: f32| (t * RATE as f32) as usize; let sec = RATE as f32; let mut all = vec![];
    // the pea in the whistle makes the tone flutter
    for long in [0.42, 1.25f32] { let n = s(long); let (mut p, mut q, mut pea) = (0f32, 0f32, 0f32); let mut air = Ring::new(3000., 900.); let mut o = vec![0.; n]; for (i, x) in o.iter_mut().enumerate() { let t = i as f32 / sec; pea += TAU * (34. + 5. * (t * 21.).sin()) / sec; let up = (t / 0.025).min(1.); let f = 2850. + 150. * up + 110. * pea.sin(); p += TAU * f / sec; q += TAU * f * 1.063 / sec; let e = up * ((long - t) / 0.05).min(1.); *x = (p.sin() + 0.55 * q.sin() + 0.12 * (2. * p).sin()) * (0.62 + 0.38 * (pea + 1.).sin()) * e * 0.5 + air.go(z.n()) * e * 0.5 } peak(&mut o, 0.5); all.push(o) }
    { let mut o = vec![0.; s(0.3)]; let f = 175.; sing(&mut o, &mut z, Sung { at: 0, long: 0.24, tone: [f, f * 1.25, f * 0.9], mouth: UH, loud: 1., rise: 0.012, breath: 0.35 }, false); for i in 0..s(0.02) { let n = z.n(); o[s(0.215) + i] += n * 0.02 * (1. - i as f32 / sec / 0.02) } peak(&mut o, 0.6); all.push(o) }
    // two lines run into each other: a clatter of pads
    { let mut o = vec![0.; s(0.7)]; for k in 0..11 { let at = s(z.to(0.02, 0.26) * if k == 0 { 0. } else { 1. }); knock(&mut o, &mut z, at, z_pick(k), 0.45) } peak(&mut o, 0.6); all.push(o) }
    // a boot under the ball: a dull thump with leather on top
    for (f, d) in [(118., 0.075), (96., 0.095f32)] { let mut o = vec![0.; s(0.4)]; let mut p = 0f32; let mut r = [Ring::new(430., 260.), Ring::new(1500., 900.)]; for (i, x) in o.iter_mut().enumerate() { let t = i as f32 / sec; p += TAU * f * (0.55 + 0.9 * (-t / 0.03).exp()) / sec; let n = z.n() * (-t / 0.007).exp(); *x = p.sin() * (-t / d).exp() * (t / 0.0015).min(1.) + r[0].go(n) * 2.4 + r[1].go(n) * 1.6 } peak(&mut o, 0.95); all.push(o) }
    { let mut o = vec![0.; s(0.14)]; let mut r = [Ring::new(620., 420.), Ring::new(1700., 1200.)]; for (i, x) in o.iter_mut().enumerate() { let t = i as f32 / sec; let n = z.n() * (-t / 0.009).exp(); *x = r[0].go(n) + r[1].go(n) * 0.9 } peak(&mut o, 0.55); all.push(o) }
    for (n, big) in [(4, 1f32), (8, 1.5)] { let mut o = vec![0.; s(0.6)]; let mut p = 0f32; for (i, x) in o.iter_mut().enumerate() { let t = i as f32 / sec; p += TAU * (62. + 60. * (-t / 0.02).exp()) / sec; *x = p.sin() * (-t / (0.07 * big)).exp() * (t / 0.002).min(1.) * 0.8 } for k in 0..n { let at = s(if k == 0 { 0. } else { z.to(0.005, 0.12 * big) }); knock(&mut o, &mut z, at, z_pick(k), if k == 0 { 0.9 } else { 0.4 }) } peak(&mut o, 0.95); all.push(o) }
    { let mut o = vec![0.; s(0.22)]; let mut p = 0f32; let mut r = Ring::new(700., 500.); for (i, x) in o.iter_mut().enumerate() { let t = i as f32 / sec; p += TAU * (150. + 70. * (-t / 0.012).exp()) / sec; *x = p.sin() * (-t / 0.035).exp() * (t / 0.002).min(1.) + r.go(z.n() * (-t / 0.004).exp()) } peak(&mut o, 0.5); all.push(o) }
    // the whole ground at once: a breath drawn, a groan
    for groan in [false, true] { let mut o = vec![0.; s(2.6)]; for _ in 0..90 { let f = if z.f() < 0.35 { z.to(230., 340.) } else { z.to(120., 210.) }; let tone = if groan { [f * 1.12, f * 1.1, f * 0.72] } else { [f * 0.95, f * 1.3, f * 1.02] }; let q = Sung { at: s(z.to(0., 0.24)), long: if groan { z.to(1., 2.1) } else { z.to(0.7, 1.4) }, tone, mouth: if groan { if z.f() < 0.5 { OH } else { UH } } else if z.f() < 0.7 { OO } else { OH }, loud: z.to(0.3, 1.), rise: 0.12, breath: 0.2 }; sing(&mut o, &mut z, q, false) } peak(&mut o, 0.6); all.push(o) }
    // the horn that ends a quarter
    { let n = s(1.5); let mut o = vec![0.; n]; let mut p = [0f32; 4]; let mut r = [Ring::new(500., 300.), Ring::new(1200., 700.)]; for (i, x) in o.iter_mut().enumerate() { let t = i as f32 / sec; let mut v = 0.; for (k, p) in p.iter_mut().enumerate() { *p += [185., 186.3, 233.1, 277.2][k] / sec; *p -= p.floor(); v += *p - 0.5 } let e = (t / 0.03).min(1.) * ((1.5 - t) / 0.12).min(1.); *x = (r[0].go(v) + r[1].go(v) * 0.7) * e } peak(&mut o, 0.5); all.push(o) }
    assert_eq!(all.len(), FX); all }
fn z_pick(k: usize) -> (f32, f32) { [(310., 90.), (780., 130.), (520., 110.), (1250., 170.), (410., 100.), (960., 150.), (640., 120.), (1600., 220.)][k % 8] }
/// one hard shell on another
fn knock(o: &mut [f32], z: &mut Dice, at: usize, f: (f32, f32), g: f32) { let k = z.to(0.85, 1.15); let mut r = [Ring::new(f.0 * k, f.1), Ring::new(f.0 * k * 2.3, f.1 * 3.)]; for i in 0..(RATE / 9).min(o.len() - at) { let n = z.n() * (-(i as f32) / 110.).exp(); o[at + i] += (r[0].go(n) * 1.6 + r[1].go(n)) * g } }

/// a wave that goes through the stands: which loop, how strong, rising, holding, falling (seconds)
#[derive(Clone, Copy)] struct Swell { on: usize, g: f32, t: f32, up: f32, hold: f32, down: f32 }
impl Swell { fn now(&self) -> f32 { if self.t < 0. { 0. } else if self.t < self.up { let u = self.t / self.up; self.g * u * u * (3. - 2. * u) } else { self.g * (-(self.t - self.up - self.hold).max(0.) / self.down).exp() } } }
#[derive(Default)] pub struct Stadium { bank: Option<Arc<Bank>>, wait: Option<Arc<Mutex<Option<Bank>>>>, at: f64, waves: Vec<Swell>, shots: Vec<(usize, f64, f32, f32)>, tense: f32, now: [f32; 4], open: bool, fade: f32, echo: [Vec<f32>; 2], head: usize, dull: [f32; 2], turn: u32 }
impl Stadium {
    /// the voices are made in the background; until they are there it is quiet
    pub fn new() -> Stadium { let w = Arc::new(Mutex::new(None)); let to = w.clone(); let _ = std::thread::Builder::new().name("crowd".into()).spawn(move || { let b = Bank::new(); *to.lock().unwrap() = Some(b) }); Stadium { wait: Some(w), ..Default::default() } }
    pub fn with(b: Arc<Bank>) -> Stadium { Stadium { bank: Some(b), ..Default::default() } }
    pub fn tell(&mut self, c: Cue) { let mut wave = |on: usize, g: f32, late: f32, up: f32, hold: f32, down: f32| { if self.waves.len() > 24 { self.waves.remove(0); } self.waves.push(Swell { on, g, t: -late, up, hold, down }) }; match c {
        Cue::At(f, g, late) => { self.turn = self.turn.wrapping_mul(1103515245).wrapping_add(12345); let side = ((self.turn >> 16) % 100) as f32 / 100. - 0.5; if self.shots.len() < 24 { self.shots.push((f as usize, -(late as f64) * RATE as f64, g, side * 0.5)) } }
        Cue::Joy(j) if j > 0. => { wave(1, 0.2 + j * 0.95, 0.12, 0.35 + 0.3 * (1. - j), 0.3 + j * j * 3.2, 0.6 + j * 2.2); wave(2, 0.15 + j * 0.6, 0.3 + 0.4 * j, 0.5, 0.5 + j * 3.4, 0.7 + j * 1.8) }
        // the few who came with the visitors are pleased, the others murmur
        Cue::Joy(j) => { if j < -0.35 { self.shots.push((Fx::Groan as usize, -0.15 * RATE as f64, -j * 0.8, 0.)) } wave(0, -j * 0.9, 0.5, 0.6, 0.8, 1.6); wave(1, -j * 0.16, 0.3, 0.4, 0.8 - j * 1.6, 1.2) }
        Cue::Boo(g) => { wave(3, g, 0.25, 0.7, 0.9 + g, 1.1) } Cue::Tense(t) => self.tense = t.clamp(0., 1.), Cue::Open(o) => self.open = o,
        Cue::Still => { self.waves.clear(); self.shots.clear(); self.tense = 0. } } }
    /// adds the stadium to `o` (left, right, left ...)
    pub fn mix(&mut self, o: &mut [i16], rate: u32, volume: f32) {
        if self.bank.is_none() { let Some(b) = self.wait.as_ref().and_then(|w| w.try_lock().ok()?.take()) else { return }; self.bank = Some(Arc::new(b)); self.wait = None }
        if volume <= 0. || !self.open && self.fade < 1e-4 { self.shots.clear(); return } let b = self.bank.clone().unwrap(); let step = RATE as f64 / rate.max(1) as f64; let dt = 1. / rate.max(1) as f32; let size = rate as usize; if self.echo[0].len() != size { self.echo = [vec![0.; size], vec![0.; size]]; self.head = 0 }
        let n = o.len() / 2; let part = n as f32 * dt; for w in &mut self.waves { w.t += part } self.waves.retain(|w| w.t < w.up + w.hold + w.down * 6.); let mut to = [0.62 + self.tense * 0.5, self.tense * self.tense * 0.5, self.tense * 0.16, 0f32]; for w in &self.waves { to[w.on] += w.now() } for (i, t) in to.iter_mut().enumerate() { *t = if *t > 1. { 1. + (*t - 1.) * 0.3 } else { *t } * [0.8, 1.35, 0.8, 1.1][i] }
        // the more they shout the less they talk
        to[0] *= 1. - 0.5 * to[1].min(1.);
        let gain = 1. - (-dt / 0.12).exp(); let fade = dt / 0.35; let goal = if self.open { 1. } else { 0. }; let loops = [&b.murmur, &b.cheer, &b.clap, &b.boo]; let taps = [(0.083, 0.127), (0.101, 0.151)].map(|t: (f32, f32)| ((t.0 * rate as f32) as usize, (t.1 * rate as f32) as usize));
        for i in 0..n { self.at += step; if self.at >= LONG as f64 { self.at -= LONG as f64 } self.fade += (goal - self.fade).clamp(-fade, fade); let j = self.at as usize; let u = (self.at - j as f64) as f32; let mut v = [0f32; 2];
            for (k, l) in loops.iter().enumerate() { self.now[k] += (to[k] - self.now[k]) * gain; let g = self.now[k]; if g < 1e-3 { continue } for (e, v) in v.iter_mut().enumerate() { let a = (j + e * LONG * 9 / 20 + k * 7919) % LONG; let c = if a + 1 < LONG { a + 1 } else { 0 }; *v += (l[a] + (l[c] - l[a]) * u) * g } }
            let mut dry = [0f32; 2]; for s in &mut self.shots { s.1 += step; if s.1 < 0. { continue } let f = &b.fx[s.0]; let a = s.1 as usize; if a + 1 >= f.len() { continue } let x = (f[a] + (f[a + 1] - f[a]) * (s.1 - a as f64) as f32) * s.2; dry[0] += x * (1. - s.3); dry[1] += x * (1. + s.3) }
            // the stands throw everything back
            for e in 0..2 { let at = |d: usize| (self.head + size - d) % size; let back = self.echo[e][at(taps[e].0)] * 0.34 + self.echo[1 - e][at(taps[e].1)] * 0.3; self.dull[e] += (back - self.dull[e]) * 0.4; self.echo[e][self.head] = dry[e] * 0.5 + self.dull[e]; v[e] += dry[e] * 0.8 + back * 0.8 } self.head = (self.head + 1) % size;
            for (e, v) in v.iter().enumerate() { let x = v * self.fade * volume * 1.7; let x = if x.abs() < 0.6 { x } else { x.signum() * (0.6 + 0.38 * ((x.abs() - 0.6) / 0.38).tanh()) }; let p = &mut o[i * 2 + e]; *p = (*p as f32 + x * 32000.).clamp(-32767., 32767.) as i16 } }
        self.shots.retain(|s| s.1 < b.fx[s.0].len() as f64);
    }
}

#[cfg(test)] mod tests { use super::*;
    fn loud(o: &[i16]) -> f32 { (o.iter().map(|x| (*x as f32 / 32768.).powi(2)).sum::<f32>() / o.len().max(1) as f32).sqrt() }
    fn run(s: &mut Stadium, t: f32, all: &mut Vec<i16>) -> f32 { let a = all.len(); for _ in 0..(t * 48000. / 256.) as usize { let mut b = [0i16; 512]; s.mix(&mut b, 48000, 0.6); all.extend(b) } loud(&all[a..]) }
    #[test] fn stands() { let t = std::time::Instant::now(); let b = Arc::new(Bank::new()); println!("made in {:?}", t.elapsed()); let mut s = Stadium::with(b.clone()); let mut all = vec![]; assert_eq!(run(&mut s, 0.5, &mut all), 0., "silent before the match");
        s.tell(Cue::Open(true)); run(&mut s, 1., &mut all); let calm = run(&mut s, 2., &mut all); s.tell(Cue::Tense(0.6)); run(&mut s, 0.5, &mut all); let tense = run(&mut s, 2., &mut all); s.tell(Cue::Tense(0.)); s.tell(Cue::Joy(1.)); run(&mut s, 0.8, &mut all); let roar = run(&mut s, 2., &mut all); run(&mut s, 14., &mut all); let after = run(&mut s, 2., &mut all); s.tell(Cue::Joy(-0.9)); let sad = run(&mut s, 1.6, &mut all); run(&mut s, 6., &mut all); s.tell(Cue::Boo(0.9)); run(&mut s, 0.8, &mut all); let boo = run(&mut s, 1.5, &mut all); println!("calm {calm:.3} tense {tense:.3} roar {roar:.3} after {after:.3} sad {sad:.3} boo {boo:.3}");
        assert!(calm > 0.015 && tense > calm * 1.2 && roar > calm * 2.2 && (after / calm - 1.).abs() < 0.3 && sad > calm && boo > calm * 1.1); run(&mut s, 6., &mut all);
        for f in [Fx::Whistle, Fx::Long, Fx::Hut, Fx::Snap, Fx::Kick, Fx::Punt, Fx::Catch, Fx::Hit, Fx::Crash, Fx::Bounce, Fx::Ooh, Fx::Groan, Fx::Horn] { s.tell(Cue::At(f, 1., 0.)); let a = all.len(); run(&mut s, 1.8, &mut all); let top = all[a..].iter().map(|x| x.unsigned_abs()).max().unwrap(); println!("{f:?} peak {:.2}", top as f32 / 32768.); assert!(top > 4000, "{f:?} is not heard") }
        s.tell(Cue::Open(false)); run(&mut s, 0.6, &mut all); assert_eq!(run(&mut s, 0.5, &mut all), 0., "silent in the pause"); let clip = all.iter().filter(|x| x.unsigned_abs() > 32000).count(); assert!(clip < 50, "{clip} too loud");
        for (n, l) in [("murmur", &b.murmur), ("cheer", &b.cheer), ("clap", &b.clap), ("boo", &b.boo)] { let d = |i: usize| (l[(i + 1) % LONG] - l[i % LONG]).abs(); let usual = (0..4000).map(|i| d(i * 80)).fold(0f32, f32::max); assert!(d(LONG - 1) <= usual * 1.5, "{n} clicks when it starts again") }
        if let Ok(p) = std::env::var("WAV") { let mut f = b"RIFF\xff\xff\xff\x7fWAVEfmt \x10\0\0\0\x01\0\x02\0".to_vec(); f.extend(48000u32.to_le_bytes()); f.extend(192000u32.to_le_bytes()); f.extend([4, 0, 16, 0]); f.extend(b"data"); f.extend((all.len() as u32 * 2).to_le_bytes()); f.extend(all.iter().flat_map(|x| x.to_le_bytes())); std::fs::write(p, f).unwrap() } }
}
