//! Between the game (core/) and Godot: takes the stick and the buttons, gives places, bones and what happened.
use godot::{classes::RenderingServer, prelude::*};
use rink_core::{bot, body::*, extra::*, game::*, math::*, puck::Touch};

struct Rink;
#[gdextension]
unsafe impl ExtensionLibrary for Rink {}

#[derive(GodotClass)]
#[class(base=RefCounted)]
struct Rules { g: Game, bodies: Vec<Body>, joints: Joints, watch: bool, bench: Vec<(Skater, Body)> }
fn vec(v: V3) -> Vector3 { Vector3::new(v.x, v.y, v.z) }
/// from the figure's axes (z up, looking along -y) to Godot's
fn turned_over(v: V3) -> Vector3 { Vector3::new(v.x, v.z, -v.y) }

#[godot_api]
impl IRefCounted for Rules {
    fn init(_b: Base<RefCounted>) -> Self { let g = Game::new(1, 1); let bodies = vec![Body::new(); g.men.len()]; Rules { g, bodies, joints: Joints::new(&POWER), watch: false, bench: vec![] } }
}
#[godot_api]
impl Rules {
    #[func] fn start(&mut self, mates: i64, foes: i64) { let score = self.g.score; self.g = Game::new(mates as usize, foes as usize); if mates < 0 { self.g.score = score; } self.bodies = vec![Body::new(); self.g.men.len()]; }
    /// whole teams, with goalkeepers or without
    #[func] fn teams(&mut self, ours: i64, theirs: i64, keepers: bool) { self.g = Game::teams(ours as usize, theirs as usize, keepers); self.bodies = vec![Body::new(); self.g.men.len()]; }
    #[func] fn role(&self, i: i64) -> i64 { self.g.men[i as usize].role as i64 }
    /// waiting for a face-off
    #[func] fn drawing(&self) -> bool { self.g.draw > 0 }
    #[func] fn saves(&self, t: i64) -> i64 { self.g.saves[t as usize] as i64 }
    /// for pictures: a goalkeeper's save
    #[func] fn save(&mut self, i: i64, kind: i64, x: f64, h: f64) { use rink_core::keeper::Kind::*; let k = [Fly, Kick(1), Kick(-1), Stack(1), Stack(-1), Glove, Block, Body, Stick(1), Stick(-1), Dive][kind as usize]; self.g.men[i as usize].act = Act::Save(k); self.g.men[i as usize].t = 0; self.g.men[i as usize].guard.aim_at(x as f32, h as f32); }
    /// every match its own luck
    #[func] fn luck(&mut self, n: i64) { self.g.dice = Dice((n as u32).wrapping_mul(2654435761) ^ 0x5bd1e995 | 1); for _ in 0..4 { self.g.dice.next(); } if self.g.full { self.g.drop_puck(); } }
    /// a match with a clock: seconds a period, nought for none
    #[func] fn match_of(&mut self, seconds: i64, changes: bool) { self.g.time.changes = changes; self.g.match_of(seconds as u32 * 60); }
    #[func] fn changes(&mut self, on: bool) { self.g.time.changes = on; }
    /// seconds a period lasts
    #[func] fn length(&self) -> i64 { self.g.time.len as i64 / 60 }
    /// 0 play, 1 between two periods, 2 over
    #[func] fn stage(&self) -> i64 { self.g.time.stage as i64 }
    #[func] fn period(&self) -> i64 { self.g.time.period as i64 }
    /// seconds left, less than nought without a clock
    #[func] fn clock(&self) -> f64 { if self.g.time.len == 0 { -1.0 } else { self.g.time.clock as f64 / 60.0 } }
    #[func] fn set_clock(&mut self, seconds: f64) { self.g.time.clock = (seconds * 60.0) as u32; }
    #[func] fn go_on(&mut self) { self.g.go_on(); }
    #[func] fn trophy(&mut self, way: f64) -> i64 { self.g.trophy(way as f32).map_or(-1, |k| k as i64) }
    /// shots on goal, saves, face-offs won, checks, passes, of these to a mate, ticks in the other zone
    #[func] fn stats(&self, t: i64) -> PackedInt32Array { let t = t as usize; let s = &self.g.time.stats[t]; let g = &self.g; [g.score[t] + g.saves[1 - t], g.saves[t], s.draws, s.hits, s.passes, s.made, s.zone].iter().map(|v| *v as i32).collect() }
    /// every goal: team, period, seconds left, then role and line of the scorer and of two helpers (-1 for nobody)
    #[func] fn goals(&self) -> PackedInt32Array { let mut o = PackedInt32Array::new(); for g in &self.g.time.goals { let h = |k: usize| g.help[k].map_or((-1, -1), |q| (q.0 as i32, q.1 as i32)); for v in [g.team as i32, g.period as i32, (g.clock / 60) as i32, g.by.0 as i32, g.by.1 as i32, h(0).0, h(0).1, h(1).0, h(1).1] { o.push(v); } } o }
    #[func] fn line(&self, i: i64) -> i64 { self.g.men[i as usize].line as i64 }
    #[func] fn kind(&self, i: i64) -> i64 { self.g.men[i as usize].kind as i64 }
    #[func] fn set_score(&mut self, a: i64, b: i64) { self.g.score = [a as u32, b as u32]; }
    /// for pictures: any of the moves by name
    #[func] fn show(&mut self, i: i64, what: GString, kind: i64) {
        let k = kind as u8; let g = &mut self.g; g.draw = 0; let m = &mut g.men[i as usize]; m.kind = k; m.wind = 0; m.hand = false; m.wobble = false; m.wind = 16;
        let a = match what.to_string().as_str() { "Hit" => Act::Hit(k), "Grab" => Act::Grab, "Tug" => Act::Tug { stick: k > 0 }, "Held" => Act::Held, "Spin" => Act::Spin, "Boards" => Act::Boards, "Over" => Act::Over, "Vault" => Act::Vault { out: k > 0 }, "Heels" => Act::Heels, "Hurt" => Act::Hurt { out: k > 0 }, "Recoil" => Act::Recoil, "Swat" => Act::Swat, "Joy" => Act::Joy, "Cup" => Act::Cup, "Limber" => Act::Limber(k), "Backhand" => { m.hand = true; Act::Shot } "Wobble" => { m.wobble = true; Act::Shot } "Reel" => Act::Reel, _ => Act::Free };
        if m.act != Act::Free && what.to_string() == "Boards" { m.act = Act::Free; } m.go(a); if m.outside() { m.from = m.p; m.spot = if let Act::Vault { out: true } = a { v2(m.p.x, -12.15) } else { v2(m.p.x, -14.0) }; }
    }
    /// the computer plays your man too: to look on
    #[func] fn look_on(&mut self, on: bool) { self.watch = on; }
    #[func] fn restart(&mut self) { self.g.drop_puck(); }
    /// time passes. stick: x along the rink, y across; held: 1 A, 2 B, 4 C
    #[func] fn run(&mut self, dt: f64, stick: Vector2, held: i64) {
        let pad = if self.watch { bot::think(&self.g, self.g.you) } else { Pad { stick: v2(stick.x, stick.y), held: held as u8 } }; self.g.run(dt as f32, pad);
        for i in 0..self.g.men.len() { let (p, f) = self.g.place(i); let puck = (self.g.holder == Some(i)).then(|| self.g.puck_at()); self.bodies[i].step(&self.g.men[i], p, f, puck, self.g.left, dt as f32, &POWER, &self.joints); }
    }
    #[func] fn count(&self) -> i64 { self.g.men.len() as i64 }
    #[func] fn team(&self, i: i64) -> i64 { self.g.men[i as usize].team as i64 }
    #[func] fn bones(&self) -> i64 { BONES.len() as i64 }
    #[func] fn place(&self, i: i64) -> Transform3D { let (p, f) = self.g.place(i as usize); let (f, l) = (V2::turned(f), V2::turned(f).left()); Transform3D::new(Basis::from_cols(Vector3::new(l.x, 0.0, l.y), Vector3::UP, Vector3::new(f.x, 0.0, f.y)), Vector3::new(p.x, 0.0, p.y)) }
    /// moves the bones of a skater for the picture
    #[func] fn bend(&self, i: i64, skeleton: Rid) {
        self.bones_of(&self.bodies[i as usize], skeleton);
    }
    /// the men on the benches: which team, on which place. Five of each
    #[func] fn sit(&mut self) { self.bench = (0..10).map(|k| { let mut m = self.g.men[0].clone(); m.team = (k / 5) as u8; m.role = 1; m.act = Act::Bench; m.kind = (k * 7 % 10) as u8; m.v = v2(0.0, 0.0); m.push = 0.0; m.breath = 0.0; m.t = 0; let (a, b) = bench(m.team); let x = [0.75, 1.85, 2.85, -1.85, -0.75][k % 5]; m.p = v2(if x > 0.0 { a + x } else { b + x }, -14.29); m.face = std::f32::consts::FRAC_PI_2; (m, Body::new()) }).collect(); }
    /// `up`: how far each team has got up
    #[func] fn bench_run(&mut self, dt: f64, blue: f64, red: f64) { let at = self.g.puck_at(); for (k, (m, b)) in self.bench.iter_mut().enumerate() { let u = if m.team == 0 { blue } else { red } as f32; m.breath = (u * 1.5 - 0.1 * (k * 3 % 5) as f32).clamp(0.0, 1.0); let d = v2(at.x, at.z) - m.p; m.turning = -wrap(d.angle() - m.face).clamp(-0.9, 0.9); let (p, f) = (m.p, m.face); b.step(m, p, f, None, 0.0, dt as f32, &POWER, &self.joints); } }
    #[func] fn bench_place(&self, k: i64) -> Transform3D { let m = &self.bench[k as usize].0; let (f, l) = (V2::turned(m.face), V2::turned(m.face).left()); Transform3D::new(Basis::from_cols(Vector3::new(l.x, 0.0, l.y), Vector3::UP, Vector3::new(f.x, 0.0, f.y)), Vector3::new(m.p.x, 0.2, m.p.y)) }
    #[func] fn bench_bend(&self, k: i64, skeleton: Rid) { self.bones_of(&self.bench[k as usize].1, skeleton); }
    /// between the two hands, for the cup
    #[func] fn hands(&self, i: i64) -> Vector3 { let b = &self.bodies[i as usize].bones; turned_over((b[7].1 + b[10].1) * 0.5) }
    /// where feet, hips, chest, hand and blade are, for the shadow (in the skater's own space)
    #[func] fn marks(&self, i: i64) -> PackedVector3Array {
        let b = &self.bodies[i as usize].bones; let s = b[17]; [b[13].1, b[16].1, b[0].1, b[2].1 + b[2].0 * v3(0.0, 0.0, 0.12), b[4].1, s.1 + s.0 * v3(0.0, 0.0, -0.8), s.1 + s.0 * v3(0.0, -0.18, -1.45)].iter().map(|v| turned_over(*v)).collect()
    }
    #[func] fn puck(&self) -> Transform3D { let p = &self.g.puck; let b = Basis::from_axis_angle(Vector3::UP, p.turned); let b = if p.tilt > 0.02 { Basis::from_axis_angle(Vector3::RIGHT, p.tilt * (p.turned * 0.9).sin()) * b } else { b }; Transform3D::new(b, vec(self.g.puck_at())) }
    #[func] fn puck_speed(&self) -> Vector3 { if let Some(h) = self.g.holder { let v = self.g.men[h].v; Vector3::new(v.x, 0.0, v.y) } else { vec(self.g.puck.v) } }
    #[func] fn you(&self) -> i64 { self.g.you as i64 }
    #[func] fn holder(&self) -> i64 { self.g.holder.map_or(-1, |h| h as i64) }
    #[func] fn score(&self, t: i64) -> i64 { self.g.score[t as usize] as i64 }
    #[func] fn speed(&self, i: i64) -> f64 { self.g.men[i as usize].v.len() as f64 }
    #[func] fn velocity(&self, i: i64) -> Vector3 { let v = self.g.men[i as usize].v; Vector3::new(v.x, 0.0, v.y) }
    #[func] fn act(&self, i: i64) -> GString { GString::from(&format!("{:?}", self.g.men[i as usize].act)) }
    #[func] fn flash(&self, i: i64) -> f64 { self.g.men[i as usize].flash as f64 }
    /// while winding up: how far (0 to 1) and where to
    #[func] fn power(&self) -> f64 { let m = &self.g.men[self.g.you]; if m.act == Act::Wind { (m.wind as f64 / 22.0).min(1.0) } else { -1.0 } }
    #[func] fn aim(&self) -> Vector3 { self.g.aim.map_or(Vector3::ZERO, vec) }
    #[func] fn paused(&self) -> bool { self.g.pause > 0 }
    /// what happened since last asked: kind, how hard, who, and where
    #[func] fn news(&mut self) -> PackedFloat32Array {
        let mut o = PackedFloat32Array::new(); let puck = self.g.puck.p;
        for (t, how, who) in self.g.told.drain(..) {
            let m = &self.g.men[who.min(self.g.men.len() - 1)]; let mut at = v3(m.p.x, 0.0, m.p.y);
            let k = match t { Tell::Puck(q) => { if who == 0 || q != Touch::Board { at = puck; } match q { Touch::Board => 0, Touch::Glass => 1, Touch::Post => 2, Touch::Net => 3, Touch::Ice => 4, Touch::Goal(_) => 5 } } Tell::Shot => 6, Tell::Slap => 7, Tell::Pass => 8, Tell::Flip => 9, Tell::Pick => 10, Tell::Check => 11, Tell::Bump => 12, Tell::Fall => 13, Tell::Spray => 14, Tell::Push => 15, Tell::Poke => 16, Tell::Miss => 17, Tell::Goal(_) => 18, Tell::Whistle => 19, Tell::Switch => 20, Tell::Fake => 21, Tell::Save => 22, Tell::Caught => 23, Tell::Drop => 24, Tell::Block => 25, Tell::Siren => 26, Tell::Shatter => { if who == 0 { at = puck; } 27 } Tell::Change => 28, Tell::Over => 29, Tell::Hold => 30 };
            for v in [k as f32, how, who as f32, at.x, at.y, at.z] { o.push(v); }
        } o
    }
    /// for trying things: puts a skater somewhere
    #[func] fn put(&mut self, i: i64, at: Vector2, face: f64, v: Vector2) { self.g.draw = 0; for m in self.g.men.iter_mut() { if m.act == Act::Draw { m.act = Act::Free; } } let m = &mut self.g.men[i as usize]; m.p = v2(at.x, at.y); m.face = face as f32; m.drive = m.face; m.v = v2(v.x, v.y); m.was = (m.p, m.face); }
    #[func] fn give(&mut self, i: i64) { if i < 0 { self.g.holder = None; self.g.puck.p = v3(28.0, 0.0, 11.0); self.g.puck.v = v3(0.0, 0.0, 0.0); } else { self.g.holder = Some(i as usize); if self.g.men[i as usize].team == 0 { self.g.you = i as usize; } let p = self.g.on_stick(i as usize); self.g.puck.p = v3(p.x, 0.0, p.y); } self.g.puck.netted = 0; self.g.puck_was = self.g.puck.p; }
    #[func] fn fall(&mut self, i: i64, back: bool) { let m = &mut self.g.men[i as usize]; m.act = Act::Down { back }; m.t = 0; }
    #[func] fn stuck_limbs(&self) -> f64 { self.bodies.iter().map(|b| b.short).fold(0.0, f32::max) as f64 }
}
impl Rules {
    fn bones_of(&self, body: &Body, skeleton: Rid) {
        let mut r = RenderingServer::singleton();
        for (k, (m, o)) in body.bones.iter().enumerate() {
            let t = *o - *m * self.joints.at[k]; let b = Basis::from_cols(turned_over(m.0), turned_over(m.2), -turned_over(m.1)); r.skeleton_bone_set_transform(skeleton, k as i32, Transform3D::new(b, turned_over(t)));
        }
    }
}
