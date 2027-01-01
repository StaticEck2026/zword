//! Between the game (core/) and Godot: takes the stick and the buttons, gives places, bones and what happened.
use godot::{classes::RenderingServer, prelude::*};
use rink_core::{doll::{self, Feel}, bot, rink, roster, body::*, extra::*, law, game::*, math::*, puck::{Puck, Temper, Touch}};

mod gear;
mod hood;
mod editors;
mod hall;
mod logic;
mod film;

struct Rink;
#[gdextension]
unsafe impl ExtensionLibrary for Rink {}

#[derive(GodotClass)]
#[class(base=RefCounted)]
struct Rules { g: Game, bodies: Vec<Body>, joints: Joints, watch: bool, bench: Vec<(Skater, Body)>, half: bool, driver: Option<(Skater, Body)>, gear: Vec<gear::Gear>, feel: Feel, thuds: Vec<[f32; 6]>, kept: Option<(Game, Vec<Body>)>, reel: editors::Reel, stand: rink_core::edit::Stage, nets: Vec<Option<hall::Net>>, supple: (f32, f32), film: film::Film }
fn vec(v: V3) -> Vector3 { Vector3::new(v.x, v.y, v.z) }
/// from the figure's axes (z up, looking along -y) to Godot's
fn turned_over(v: V3) -> Vector3 { Vector3::new(v.x, v.z, -v.y) }

/// the picture of everybody after the game went on by `dt`; what each of them has in the way of the puck next time
fn follow(g: &mut Game, bodies: &mut [Body], joints: &Joints, feel: &Feel, dt: f32, thuds: &mut Vec<[f32; 6]>) {
    let there = solid::gather((0..=g.men.len()).map(|i| { let (p, f) = g.place(i); (g.man(i), &bodies[i], p, f) }));
    for i in 0..=g.men.len() { let (p, f) = g.place(i); bodies[i].among(i, g.man(i), p, f, &there); let puck = (g.holder == Some(i)).then(|| g.puck_at()); bodies[i].step(g.man(i), p, f, puck, g.left, dt, &MAN, joints); if i < g.men.len() {
        let mut bars = vec![]; if bodies[i].doll().is_some() { for k in 0..g.limbs.len().min(g.men.len()) { let (q, a) = g.place(k); if k != i && (q - p).len() < 2.4 { doll::bars(&g.limbs[k], q, a, g.men[k].v, &mut bars); } } doll::goals(v3(p.x, -p.y, 0.0), &g.cage, &mut bars); }
        bodies[i].limp(g.man(i), p, f, dt, joints, feel, &bars);
        // how he lands: the hardest of what met the ice or the boards in this frame
        if let Some(d) = bodies[i].doll() && let Some(h) = d.hits.iter().max_by(|a, b| a.0.total_cmp(&b.0)) && thuds.len() < 16 { thuds.push([44.0, h.0, i as f32, h.1.x, h.1.z, -h.1.y]); } } }
    let n = g.men.len(); g.rods = (0..n).map(|i| bodies[i].rod_at()).collect(); let was = std::mem::take(&mut g.limbs); g.limbs = (0..n).map(|i| bodies[i].limbs(was.get(i).map(|w| (w, dt)))).collect();
}
#[godot_api]
impl IRefCounted for Rules {
    fn init(_b: Base<RefCounted>) -> Self { let g = Game::new(1, 1); let bodies = vec![Body::new(); g.men.len() + 1]; Rules { g, bodies, joints: Joints::new(&MAN), watch: false, bench: vec![], half: false, driver: None, gear: vec![], feel: Feel::default(), thuds: vec![], kept: None, reel: Default::default(), stand: Default::default(), nets: vec![], supple: (1.0, 1.0), film: Default::default() } }
}
#[godot_api]
impl Rules {
    #[func] fn start(&mut self, mates: i64, foes: i64) { let score = self.g.score; self.g = Game::new(mates as usize, foes as usize); if mates < 0 { self.g.score = score; } self.bodies = vec![Body::new(); self.g.men.len() + 1]; }
    /// whole teams, with goalkeepers or without
    #[func] fn teams(&mut self, ours: i64, theirs: i64, keepers: bool) { self.g = Game::teams(ours as usize, theirs as usize, keepers); self.bodies = vec![Body::new(); self.g.men.len() + 1]; }
    #[func] fn role(&self, i: i64) -> i64 { self.g.man(i as usize).own as i64 }
    /// waiting for a face-off
    #[func] fn drawing(&self) -> bool { self.g.draw > 0 }
    #[func] fn saves(&self, t: i64) -> i64 { self.g.saves[t as usize] as i64 }
    /// for pictures: a goalkeeper's save
    #[func] fn save(&mut self, i: i64, kind: i64, x: f64, h: f64) { use rink_core::keeper::Kind::*; let k = [Fly, Kick(1), Kick(-1), Stack(1), Stack(-1), Glove, Block, Body, Stick(1), Stick(-1), Dive, Spread, Split(1), Split(-1), Slide(1), Slide(-1), Lunge(1), Lunge(-1), Paddle, Post(1), Post(-1)][kind as usize]; self.g.men[i as usize].act = Act::Save(k); self.g.men[i as usize].t = 0; self.g.men[i as usize].guard.aim_at(x as f32, h as f32); }
    /// every match its own luck
    #[func] fn luck(&mut self, n: i64) { self.g.dice = Dice((n as u32).wrapping_mul(2654435761) ^ 0x5bd1e995 | 1); for _ in 0..4 { self.g.dice.next(); } if self.g.full { self.g.drop_puck(); } }
    /// a match with a clock: seconds a period, nought for none
    #[func] fn match_of(&mut self, seconds: i64, changes: bool) { self.g.time.changes = changes; self.g.match_of(seconds as u32 * 60); }
    #[func] fn changes(&mut self, on: bool) { self.g.time.changes = on; }
    /// seconds a period lasts
    #[func] fn length(&self) -> i64 { self.g.time.len as i64 / 60 }
    /// 0 play, 1 between two periods, 2 over
    #[func] fn stage(&self) -> i64 { self.g.time.stage as i64 }
    /// the sides change ends after every period; where one of them attacks, 1 or -1
    #[func] fn ends(&mut self, yes: bool) { self.g.time.ends = yes; }
    #[func] fn way(&self, team: i64) -> f64 { self.g.way(team as u8) as f64 }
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
    /// a player in words and numbers, with | between: name, from, cm, kg, L or R, age, all in all, then his qualities as NAME=0..6
    #[func] fn player(&self, team: i64, place: i64, line: i64) -> GString { let q = roster::player(team as u8, place as u8, line as u8); let names = if place == 0 { &roster::KEEPER } else { &roster::SKATER }; let mut s = format!("{}|{}|{}|{}|{}|{}|{}", q.name, q.from, q.cm, q.kg, if q.right { "R" } else { "L" }, q.age, q.all(place as u8)); for (n, v) in names.iter().zip(q.is) { if !n.is_empty() { s += &format!("|{n}={v}"); } } GString::from(&s) }
    #[func] fn right(&self, i: i64) -> bool { let m = self.g.man(i as usize); m.card.right && m.role != 0 }
    #[func] fn breath(&self, i: i64) -> f64 { self.g.man(i as usize).breath as f64 }
    #[func] fn line(&self, i: i64) -> i64 { self.g.man(i as usize).line as i64 }
    #[func] fn kind(&self, i: i64) -> i64 { self.g.man(i as usize).kind as i64 }
    #[func] fn set_score(&mut self, a: i64, b: i64) { self.g.score = [a as u32, b as u32]; }
    /// for pictures: any of the moves by name
    #[func] fn show(&mut self, i: i64, what: GString, kind: i64) {
        let k = kind as u8; let g = &mut self.g; g.draw = 0; let m = &mut g.men[i as usize]; m.kind = k; m.wind = 0; m.hand = false; m.wobble = false; m.wind = 16;
        let a = match what.to_string().as_str() { "Hit" => Act::Hit(k), "Grab" => Act::Grab, "Tug" => Act::Tug { stick: k > 0 }, "Held" => Act::Held, "Spin" => Act::Spin, "Boards" => Act::Boards, "Over" => Act::Over, "Vault" => Act::Vault { out: k > 0 }, "Heels" => Act::Heels, "Hurt" => Act::Hurt { out: k > 0 }, "Recoil" => Act::Recoil, "Swat" => Act::Swat, "Joy" => Act::Joy, "Cup" => Act::Cup, "Limber" => Act::Limber(k), "Backhand" => { m.hand = true; Act::Shot } "Wobble" => { m.wobble = true; Act::Shot } "Reel" => Act::Reel, "Drag" => Act::Drag, "Reverse" => Act::Reverse, "Leave" => Act::Leave, "Saucer" => Act::Saucer, "Wrap" => Act::Wrap, "Tuck" => Act::Tuck, "Block" => Act::Block, "Dive" => Act::Dive, "Hip" => { m.wind = 1; Act::Hip } "Tip" => { m.wind = 9; m.spot = m.p + V2::turned(m.face) * 1.2 + V2::turned(m.face).left() * 0.5; Act::Tip } _ => Act::Free };
        if m.act != Act::Free && what.to_string() == "Boards" { m.act = Act::Free; } m.go(a); if m.outside() { m.from = m.p; m.spot = if let Act::Vault { out: true } = a { m.from.y = -14.29; m.p.y = -14.29; m.face = std::f32::consts::FRAC_PI_2; v2(m.p.x, -12.0) } else { v2(m.p.x, -14.29) }; }
    }
    // ---- the recorded moves
    #[func] fn reel_load(&mut self, b: PackedByteArray) -> bool { reel::load(b.as_slice()) }

    #[func] fn reel_on(&self) -> bool { reel::on() }
    /// group, name, frames, frames a second, 0 stick 1 goalkeeper 2 bare hands
    #[func] fn reel_list(&self) -> PackedStringArray { reel::clips().iter().map(|c| GString::from(&format!("{}|{}|{}|{}|{}", c.group, c.name, c.p.len(), c.fps.round(), c.kind))).collect() }
    /// man i shows this one at this frame (n below nought: no longer)
    #[func] fn reel_show(&mut self, i: i64, n: i64, f: f64) { self.bodies[i as usize].show = (n >= 0).then_some((n as usize, f as f32)); if let Some(c) = reel::clips().get(n.max(0) as usize) && n >= 0 { let m = &mut self.g.men[i as usize]; m.kit = if c.kind == 2 { 7 } else { 0 }; } }
    /// how far he has gone to his left and back by then, and turned
    #[func] fn reel_way(&self, n: i64, f: f64) -> Vector3 { reel::clips().get(n as usize).map_or(Vector3::ZERO, |c| { let w = c.way(f as f32); Vector3::new(w[0], w[1], w[2]) }) }
    /// the rules of the match
    #[func] fn laws(&mut self, offside: bool, icing: bool, fouls: bool) { self.g.laws(offside, icing, fouls); }
    /// who sits: four numbers each: man, foul, seconds left, whether the clock of the shorter side is his
    #[func] fn serving(&self) -> PackedInt32Array { let g = &self.g; let mut o = PackedInt32Array::new(); for s in &g.law.serving { for v in [s.who as i32, s.foul as i32, s.left.div_ceil(60) as i32, g.short(g.men[s.who].team) as i32] { o.push(v); } } o }
    #[func] fn on_ice(&self, t: i64) -> i64 { self.g.on_ice(t as u8) as i64 }
    /// who is being celebrated just now, or -1; what is on offer on B and C at this moment
    #[func] fn hero(&self) -> i64 { self.g.party.map_or(-1, |q| q.by as i64) }
    #[func] fn cheering(&self) -> i64 { self.g.party.map_or(-1, |q| q.what as i64) }
    /// team t scores now and celebrates like this (-1: the goal just scored), whatever chance would have it do
    #[func] fn cheer(&mut self, t: i64, what: i64) { if t >= 0 { self.g.goal_now(t as usize); } if let Some(q) = self.g.party { self.g.revel_as(what as u8, q.by, q.help); } }
    #[func] fn revel_as(&mut self, what: i64, by: i64, help: i64) { self.g.revel_as(what as u8, by as usize, (help >= 0).then_some(help as usize)); }
    #[func] fn offers(&self) -> Vector2i { let q = self.g.offers(); Vector2i::new(q.0 as i32, q.1 as i32) }
    #[func] fn banned(&self, i: i64) -> bool { self.g.man(i as usize).banned }
    #[func] fn fouls(&self, t: i64) -> i64 { self.g.law.count[t as usize] as i64 }
    #[func] fn power_goals(&self, t: i64) -> i64 { self.g.law.power[t as usize] as i64 }
    /// the last whistle: which sign, and who (-1 for none)
    #[func] fn called(&self) -> Vector2i { self.g.law.call.map_or(Vector2i::new(-1, -1), |q| Vector2i::new(q.0 as i32, q.1 as i32)) }
    /// was the last goal scored with a man more?
    #[func] fn more(&self) -> bool { self.g.time.goals.last().is_some_and(|g| g.more) }
    #[func] fn arm_up(&self) -> bool { self.g.law.wait.is_some() }
    /// one man against the goalkeeper: who
    #[func] fn alone(&self) -> i64 { self.g.law.solo.map_or(-1, |q| q.who as i64) }
    #[func] fn minor(&self) -> i64 { self.g.minor() as i64 / 60 }
    /// for pictures: the referee stands there and shows this
    #[func] fn sign(&mut self, n: i64, at: Vector2, face: f64) { let o = &mut self.g.official; o.p = v2(at.x, at.y); o.face = face as f32; o.drive = o.face; o.was = (o.p, o.face); o.v = v2(0.0, 0.0); o.go(if n < 0 { Act::Give } else { Act::Sign(n as u8) }); self.g.pause = 9999; self.g.draw = 0; }
    /// for trying things: he did it, the arm is up
    /// sends him to the bench at once, for pictures and tests
    #[func] fn change_now(&mut self, who: i64) { let g = &mut self.g; let i = who as usize; let p = g.gate(i); if g.holder == Some(i) { g.holder = None; } let m = &mut g.men[i]; m.p = p; m.from = p; m.was = (p, -1.571); m.face = -1.571; m.spot = v2(p.x, -SEAT); m.v = v2(0.0, 0.0); m.go(Act::Vault { out: false }); }
    #[func] fn accuse(&mut self, who: i64, foul: i64) { self.g.law.wait = Some((who as usize, foul as u8, 0, 0)); }
    #[func] fn alone_now(&mut self, who: i64) { self.g.law.wait = Some((self.g.men.iter().position(|m| m.team != self.g.men[who as usize].team && m.role != 0).unwrap(), law::TRIPPING, 20, who as usize)); self.g.lone(who as usize); }
    /// the computer plays your man too: to look on
    #[func] fn look_on(&mut self, on: bool) { self.watch = on; self.g.watch = on; }
    // ---- fights
    #[func] fn fights(&mut self, on: bool) { self.g.fights(on); }
    /// the picture is taken from here (or from nowhere): keep out of the way
    #[func] fn eye(&mut self, at: Vector3, on: bool) { self.g.eye = on.then(|| rink_core::math::v2(at.x, at.z)); }
    /// whom you could fight with just now, or -1
    #[func] fn dare(&self) -> i64 { self.g.dare().map_or(-1, |k| k as i64) }
    #[func] fn square_up(&mut self, a: i64, b: i64) { self.g.square_up(a as usize, b as usize); }
    /// nothing when nobody fights; else the blue one, the red one, ticks, who is down (-1, 0, 1), how long it has been over, are they holding on, who has the better of it, and of each: what he can still take, breath, blows landed
    #[func] fn fight(&self) -> PackedFloat32Array { let mut o = PackedFloat32Array::new(); if let Some(f) = &self.g.law.fight { for v in [f.men[0] as f32, f.men[1] as f32, f.t as f32, f.down.map_or(-1.0, |k| k as f32), f.over as f32, f.held as u8 as f32, f.tug, f.tough[0], f.wind[0], f.hits[0] as f32, f.tough[1], f.wind[1], f.hits[1] as f32] { o.push(v); } } o }
    /// for the tests: as after a hard check
    #[func] fn rile(&mut self, by: i64, on: i64) { self.g.law.grudge = Some((by as usize, on as usize, 170)); self.g.law.hot = false; }
    #[func] fn bouts(&self, t: i64) -> i64 { self.g.law.bouts[t as usize] as i64 }
    /// what he has thrown away: 1 the stick, 2 the left glove, 4 the right one, as he is seen
    #[func] fn kit(&self, i: i64) -> i64 { let m = self.g.man(i as usize); let k = m.kit; (if m.card.right { k & 1 | (k & 2) << 1 | (k & 4) >> 1 } else { k }) as i64 }
    #[func] fn hood(&self, i: i64) -> f64 { self.g.man(i as usize).hood as f64 }
    /// the jersey over his head: places, then as many directions
    #[func] fn cloth(&self, i: i64) -> PackedVector3Array { let i = i as usize; let m = self.g.man(i); let hand = self.g.law.fight.as_ref().and_then(|f| { let o = if f.men[0] == i { f.men[1] } else { f.men[0] }; let on = self.g.men[o].act == Act::Fight(rink_core::fight::Blow::Pull); on.then(|| { let b = &self.bodies[o].bones; let q = self.place(o as i64) * turned_over((b[7].1 + b[10].1) * 0.5); self.place(i as i64).affine_inverse() * q }) }); hood::cloth(&self.bodies[i].bones, m.hood, hand) }
    #[func] fn cloth_size(&self) -> Vector2i { Vector2i::new(hood::ROWS as i32, hood::ROUND as i32) }
    /// what lies on the ice: whose, which piece (1 stick, 2 and 4 the gloves), where
    #[func] fn gear_count(&self) -> i64 { self.gear.len() as i64 }
    #[func] fn gear_of(&self, k: i64) -> Vector2i { let g = &self.gear[k as usize]; Vector2i::new(g.who as i32, g.what as i32) }
    #[func] fn gear_at(&self, k: i64) -> Transform3D { self.gear[k as usize].t }
    #[func] fn sweep(&mut self) { self.gear.clear(); }
    #[func] fn restart(&mut self) { self.g.drop_puck(); }
    /// time passes. stick: x along the rink, y across; held: 1 A, 2 B, 4 C
    #[func] fn run(&mut self, dt: f64, stick: Vector2, held: i64) {
        let pad = if self.watch { bot::think(&self.g, self.g.you) } else { Pad { stick: v2(stick.x, stick.y), held: held as u8 } }; let was: Vec<_> = self.g.men.iter().map(|m| (m.line, m.act, m.t)).collect(); let kit: Vec<_> = (0..self.g.men.len()).map(|i| self.kit(i as i64)).collect(); self.g.dolls = self.feel.on; for (m, b) in self.g.men.iter_mut().zip(self.bodies.iter_mut()) { b.lead(m); b.nature(self.supple.0, self.supple.1); } self.g.run(dt as f32, pad); self.changing(&was, dt as f32); self.throw(&kit, dt as f32);
        follow(&mut self.g, &mut self.bodies, &self.joints, &self.feel, dt as f32, &mut self.thuds); self.film_keep(dt);
    }
    /// falling by themselves: on or off, how strong the muscles are, how hard blows throw, how well they slide, how heavy, how stiff
    #[func] fn limp(&mut self, on: bool, tone: f64, blow: f64, slide: f64, pull: f64, stiff: f64) { self.feel = Feel { on, tone: tone as f32, blow: blow as f32, slide: slide as f32, pull: pull as f32, stiff: stiff as f32 }; }
    /// knocks one over, for tests and scenes; hard 0: his legs are taken away
    #[func] fn knock(&mut self, i: i64, dir: Vector2, hard: f64) { let i = i as usize; self.g.draw = 0; if hard > 0.0 { self.g.knock(i, v2(dir.x, dir.y), hard as f32); } else { let m = &mut self.g.men[i]; m.blow = v2(0.0, 0.0); m.low = true; m.go(Act::Down { back: false }); } }
    /// one who falls by himself just now
    #[func] fn limp_now(&self, i: i64) -> bool { self.bodies[i as usize].doll().is_some() }
    #[func] fn count(&self) -> i64 { self.g.men.len() as i64 }
    #[func] fn team(&self, i: i64) -> i64 { self.g.man(i as usize).team as i64 }
    #[func] fn bones(&self) -> i64 { BONES.len() as i64 + 2 }
    /// how far his stick is bent, in metres
    #[func] fn flex(&self, i: i64) -> f64 { self.bodies[i as usize].flex() as f64 }
    #[func] fn place(&self, i: i64) -> Transform3D { let (p, f) = self.g.place(i as usize); let (f, l) = (V2::turned(f), V2::turned(f).left()); Transform3D::new(Basis::from_cols(Vector3::new(l.x, 0.0, l.y), Vector3::UP, Vector3::new(f.x, 0.0, f.y)), Vector3::new(p.x, 0.0, p.y)) }
    /// moves the bones of a skater for the picture
    #[func] fn bend(&self, i: i64, skeleton: Rid) {
        self.bones_of(&self.bodies[i as usize], skeleton);
    }
    /// the men on the benches: which team, on which place. Five of each
#[func] fn sit(&mut self) { self.bench = (0..10).map(|k| { let mut m = self.g.men[0].clone(); m.team = (k / 5) as u8; m.role = 1; m.own = (k % 5 + 1) as u8; m.known = true; m.card = roster::player(m.team, m.own, 1).card(false); m.act = Act::Bench; m.kind = (k * 7 % 10) as u8; m.v = v2(0.0, 0.0); m.push = 0.0; m.breath = 0.0; m.t = 0; m.p = v2(seat(m.team, self.g.seats[k / 5][k % 5 + 1]), -SEAT); m.face = std::f32::consts::FRAC_PI_2; (m, Body::new()) }).collect(); }
    /// the man on the ice whose place he takes when they change, or -1
    #[func] fn bench_for(&self, k: i64) -> i64 { let m = &self.bench[k as usize].0; if !self.g.full { return -1; } self.g.men.iter().position(|o| o.team == m.team && o.own == m.own && !o.extra).map_or(-1, |i| i as i64) }
    fn changing(&mut self, was: &[(u8, Act, u16)], dt: f32) {
        // the sixth skater and the goalkeeper take each other's place: he has got up from the bench before, he does not come in the other's stance
        for i in 0..self.g.men.len() { let o = &self.g.men[i]; if (o.extra || o.role == 0) && matches!(o.act, Act::Vault { out: true }) && was[i].1 == (Act::Vault { out: false }) { let mut m = o.clone(); let mut b = Body::new(); for t in 0..=climb::UP { m.t = t; climb::walk(&mut m, true, t as f32); let (p, f) = (m.p, m.face); b.step(&m, p, f, None, 0.0, 1.0 / 60.0, &MAN, &self.joints); } self.bodies[i] = b; } }
        for k in 0..self.bench.len() { let i = self.bench_for(k as i64); if i < 0 { continue; } let i = i as usize; let o = &self.g.men[i]; let (line, _, _) = was[i]; let (m, b) = &mut self.bench[k]; if m.known { m.card = roster::player(m.team, m.own, 1 - o.line).card(false); }
            // feet down on the bench: he and the one who got up change parts
            if o.line != line && matches!(o.act, Act::Vault { out: true }) { std::mem::swap(b, &mut self.bodies[i]); m.act = Act::Vault { out: false }; m.t = climb::OVER; m.from = v2(m.p.x, -(rink::WIDE - 0.6)); m.spot = v2(seat(m.team, self.g.seats[m.team as usize][m.own as usize]), -SEAT); m.from.x = m.spot.x; }
            match (o.act, m.act) {
                (Act::Vault { out: false }, Act::Bench | Act::Vault { out: true }) if o.p.y < 0.0 && o.t >= climb::OVER - climb::UP => { if m.act == Act::Bench { m.act = Act::Vault { out: true }; m.breath = 0.0; m.from = m.p; m.spot = v2(m.p.x, -(rink::WIDE - 0.95)); m.turning = 0.0; } m.t = o.t - (climb::OVER - climb::UP); }
                (_, Act::Vault { out: true }) => { m.act = Act::Bench; m.p = m.from; m.face = std::f32::consts::FRAC_PI_2; }
                (_, Act::Vault { out: false }) => { m.t += (dt * 60.0).round().max(1.0) as u16; if m.t >= climb::IN { m.act = Act::Bench; m.t = 0; m.p = m.spot; m.face = std::f32::consts::FRAC_PI_2; } }
                _ => { m.p.x = seat(m.team, self.g.seats[m.team as usize][m.own as usize]); }
            }
            if let Act::Vault { out } = m.act { let t = m.t as f32; climb::walk(m, out, t); let (p, f) = (m.p, m.face); b.step(m, p, f, None, 0.0, dt, &MAN, &self.joints); } }
    }
    /// `up`: how far each team has got up
    #[func] fn bench_run(&mut self, dt: f64, blue: f64, red: f64) { let at = self.g.puck_at(); self.half = !self.half; let dt = dt * 2.0; let odd = self.half as usize; // they sit: every other time is enough
        for (k, (m, b)) in self.bench.iter_mut().enumerate() { if m.act != Act::Bench || k % 2 != odd { continue; } let u = if m.team == 0 { blue } else { red } as f32; m.breath = (u * 1.5 - 0.1 * (k * 3 % 5) as f32).clamp(0.0, 1.0); let glove = self.g.men.iter().any(|o| o.act == Act::Joy && o.kind == rink_core::party::K_BUMP && o.team == m.team && (o.p.x - m.p.x + o.v.x * 0.10).abs() < 0.85); m.push += (if glove { 1.0 } else { 0.0 } - m.push) * (1.0 - (-dt as f32 * if glove { 14.0 } else { 6.0 }).exp()); let d = v2(at.x, at.z) - m.p; m.turning = -wrap(d.angle() - m.face).clamp(-0.9, 0.9); let (p, f) = (m.p, m.face); b.step(m, p, f, None, 0.0, dt as f32, &MAN, &self.joints); } }
    #[func] fn bench_place(&self, k: i64) -> Transform3D { let m = &self.bench[k as usize].0; let (f, l) = (V2::turned(m.face), V2::turned(m.face).left()); Transform3D::new(Basis::from_cols(Vector3::new(l.x, 0.0, l.y), Vector3::UP, Vector3::new(f.x, 0.0, f.y)), Vector3::new(m.p.x, 0.0, m.p.y)) }
    #[func] fn bench_bend(&self, k: i64, skeleton: Rid) { self.bones_of(&self.bench[k as usize].1, skeleton); }
    /// the man on the ice machine: how far he turns the wheel, where he looks, how far he waves
    #[func] fn drive(&mut self, dt: f64, wheel: f64, look: f64, wave: f64) { if self.driver.is_none() { let mut m = self.g.official.clone(); m.team = 3; m.role = 1; m.go(Act::Drive); m.v = v2(0.0, 0.0); m.p = v2(0.0, 0.0); m.face = 0.0; m.wobble = false; self.driver = Some((m, Body::new())); } let (m, b) = self.driver.as_mut().unwrap(); m.turning = wheel as f32; m.push = look as f32; m.breath = wave as f32; b.step(m, v2(0.0, 0.0), 0.0, None, 0.0, dt as f32, &MAN, &self.joints); }
    #[func] fn drive_bend(&self, skeleton: Rid) { if let Some((_, b)) = &self.driver { self.bones_of(b, skeleton); } }
    /// between the two hands, for the cup
    #[func] fn hands(&self, i: i64) -> Vector3 { let b = &self.bodies[i as usize].bones; turned_over((b[7].1 + b[10].1) * 0.5) }
    /// where feet, hips, chest, hand and blade are, for the shadow (in the skater's own space)
    #[func] fn marks(&self, i: i64) -> PackedVector3Array {
        let b = &self.bodies[i as usize].bones; let s = b[17]; [b[13].1, b[16].1, b[0].1, b[2].1 + b[2].0 * v3(0.0, 0.0, 0.12), b[4].1, s.1 + s.0 * v3(0.0, 0.0, -0.8), s.1 + s.0 * v3(0.0, -0.18, -1.45)].iter().map(|v| turned_over(*v)).collect()
    }
    /// where the puck is and how it lies, between two steps
    #[func] fn puck(&self) -> Transform3D { let q = |m: M3| { let q = Basis::from_cols(vec(m.0), vec(m.1), vec(m.2)).orthonormalized().get_quaternion(); if q.is_normalized() { q } else { let q = q.normalized(); if q.is_normalized() { q } else { Quaternion::default() } } }; let b = Basis::from_quaternion(q(self.g.turn_was).slerp(q(self.g.puck.turn), self.g.left.clamp(0.0, 1.0))); Transform3D::new(b, vec(self.g.puck_at())) }
    /// for the debug mode: how it bounces, how wild it is, how far off the goalkeepers
    /// how good the goalkeepers are: 1 as always
    #[func] fn keen(&mut self, k: f64) { self.g.keen = k.clamp(0.0, 2.0) as f32; }
    #[func] fn keen_now(&self) -> f64 { self.g.keen as f64 }
    #[func] fn temper(&mut self, bounce: f64, wild: f64, rebound: f64) { self.g.puck.temper = Temper { bounce: bounce as f32, wild: wild as f32, rebound: rebound as f32 }; }
    /// for trying things: the puck alone, thrown
    #[func] fn throw_puck(&mut self, at: Vector3, v: Vector3, w: Vector3, lean: f64) { let t = self.g.puck.temper; self.g.holder = None; self.g.to = None; self.g.puck = Puck { p: v3(at.x, at.y, at.z), v: v3(v.x, v.y, v.z), w: v3(w.x, w.y, w.z), turn: M3::rx(lean as f32), flat: false, temper: t, ..Puck::default() }; self.g.puck_was = self.g.puck.p; self.g.turn_was = self.g.puck.turn; }
    #[func] fn puck_speed(&self) -> Vector3 { if let Some(h) = self.g.holder { let v = self.g.men[h].v; Vector3::new(v.x, 0.0, v.y) } else { vec(self.g.puck.v) } }
    #[func] fn you(&self) -> i64 { self.g.you as i64 }
    #[func] fn holder(&self) -> i64 { self.g.holder.map_or(-1, |h| h as i64) }
    #[func] fn score(&self, t: i64) -> i64 { self.g.score[t as usize] as i64 }
    #[func] fn speed(&self, i: i64) -> f64 { self.g.man(i as usize).v.len() as f64 }
    #[func] fn velocity(&self, i: i64) -> Vector3 { let v = self.g.man(i as usize).v; Vector3::new(v.x, 0.0, v.y) }
    #[func] fn act(&self, i: i64) -> GString { GString::from(&format!("{:?}", self.g.man(i as usize).act)) }
    #[func] fn act_t(&self, i: i64) -> i64 { self.g.man(i as usize).t as i64 }
    #[func] fn flash(&self, i: i64) -> f64 { self.g.man(i as usize).flash as f64 }
    /// while winding up: how far (0 to 1) and where to
    #[func] fn power(&self) -> f64 { let m = &self.g.men[self.g.you]; if m.act == Act::Wind { (m.wind as f64 / 22.0).min(1.0) } else { -1.0 } }
    #[func] fn aim(&self) -> Vector3 { self.g.aim.map_or(Vector3::ZERO, vec) }
    #[func] fn paused(&self) -> bool { self.g.pause > 0 }
    /// what happened since last asked: kind, how hard, who, and where
    #[func] fn news(&mut self) -> PackedFloat32Array {
        let mut o = PackedFloat32Array::new(); let puck = self.g.puck.p;
        for (t, how, who) in self.g.told.drain(..) {
            let m = &self.g.men[who.min(self.g.men.len() - 1)]; let mut at = v3(m.p.x, 0.0, m.p.y);
            let k = match t { Tell::Puck(q) => { at = puck; match q { Touch::Board => 0, Touch::Glass => 1, Touch::Post => 2, Touch::Net => 3, Touch::Ice => 4, Touch::Goal(_) => 5, Touch::Blade => 42, Touch::Skate => 43, Touch::Leg | Touch::Trunk | Touch::Pad => 25 } } Tell::Shot => 6, Tell::Slap => 7, Tell::Pass => 8, Tell::Flip => 9, Tell::Pick => 10, Tell::Check => 11, Tell::Bump => 12, Tell::Fall => 13, Tell::Spray => 14, Tell::Push => 15, Tell::Poke => 16, Tell::Miss => 17, Tell::Goal(_) => 18, Tell::Whistle => 19, Tell::Switch => 20, Tell::Fake => 21, Tell::Save => 22, Tell::Caught => 23, Tell::Drop => 24, Tell::Block => 25, Tell::Siren => 26, Tell::Shatter => { if who == 0 { at = puck; } 27 } Tell::Change => 28, Tell::Over => 29, Tell::Hold => 30, Tell::Arm => 31, Tell::Penalty => 32, Tell::Offside => 33, Tell::Icing => 34, Tell::Wash => 35, Tell::Back => 36, Tell::Dare => 37, Tell::Gear => 38, Tell::Swing => 39, Tell::Punch => 40, Tell::Rip => 41, Tell::Goalpost(_) => 45, Tell::Frame(_) => 46, Tell::Slip => 47, Tell::Snap => 48, Tell::Clack => 49, Tell::Pulled => 51, Tell::Next => 52, Tell::Tried => 53, Tell::Against => { let (d, inw) = rink_core::rink::wall(m.p); at = v3(m.p.x - inw.x * d, 1.35, m.p.y - inw.y * d); 50 } };
            for v in [k as f32, how, who as f32, at.x, at.y, at.z] { o.push(v); }
        } for t in self.thuds.drain(..) { for v in t { o.push(v); } } o
    }
    /// for trying things: puts a skater somewhere
    #[func] fn put(&mut self, i: i64, at: Vector2, face: f64, v: Vector2) { self.g.draw = 0; for m in self.g.men.iter_mut() { if m.act == Act::Draw { m.act = Act::Free; } } let m = &mut self.g.men[i as usize]; m.p = v2(at.x, at.y); m.face = face as f32; m.drive = m.face; m.v = v2(v.x, v.y); m.was = (m.p, m.face); }
    #[func] fn give(&mut self, i: i64) { if i < 0 { self.g.holder = None; self.g.puck.p = v3(28.0, 0.0, 11.0); self.g.puck.v = v3(0.0, 0.0, 0.0); } else { self.g.holder = Some(i as usize); if self.g.men[i as usize].team == 0 { self.g.you = i as usize; } let p = self.g.on_stick(i as usize); self.g.puck.p = v3(p.x, 0.0, p.y); } self.g.puck.netted = 0; self.g.puck_was = self.g.puck.p; }
    #[func] fn fall(&mut self, i: i64, back: bool) { let m = &mut self.g.men[i as usize]; m.act = Act::Down { back }; m.t = 0; }
    #[func] fn stuck_limbs(&self) -> f64 { self.bodies.iter().map(|b| b.short).fold(0.0, f32::max) as f64 }
}
impl Rules {
    /// pieces that left the hands in this step begin to fly where they were
    fn throw(&mut self, was: &[i64], dt: f32) {
        for (i, w) in was.iter().enumerate() { let now = self.kit(i as i64); if now == 0 && *w != 0 { self.gear.retain(|g| g.what > 4); } for (bit, bone) in [(1i64, 17usize), (2, 7), (4, 10)] { if now & bit != 0 && w & bit == 0 {
            let (m, o) = self.bodies[i].bones[bone]; let v = self.g.men[i].v; let man = self.place(i as i64); let b = Basis::from_cols(turned_over(m.0), turned_over(m.2), -turned_over(m.1)); let side = man.basis.col_a() * if (bone == 10) != (bone == 17 && !self.g.men[i].card.right) { -1.0 } else { 1.0 };
            if bit == 1 && self.g.men[i].bare > 0 { let at = man * Transform3D::new(b, turned_over(o)); let go = Vector3::new(v.x, 0.0, v.y); let on = man.basis.col_c(); self.gear.push(gear::Gear::new(i, 16, at, go + on * 7.5 + side * 1.6 + Vector3::UP * 1.3, on)); self.gear.push(gear::Gear::new(i, 8, at, go * 0.9 + on * 1.3 + side * 2.3 + Vector3::UP * 0.6, on)); continue; }
            self.gear.push(gear::Gear::new(i, bit as u8, man * Transform3D::new(b, turned_over(o)), Vector3::new(v.x, 0.0, v.y) + side * if bit == 1 { 2.3 } else { 1.7 } + Vector3::UP * if bit == 1 { 0.7 } else { 1.0 }, man.basis.col_c()));
        } } }
        if self.g.draw > 0 && self.g.pause == 0 { self.gear.retain(|g| g.what <= 4); }
        for g in self.gear.iter_mut() { g.run(dt); }
    }
    fn bones_of(&self, body: &Body, skeleton: Rid) {
        let mut r = RenderingServer::singleton();
        let bow = body.bow(); for (k, (m, o)) in body.bones.iter().chain(&bow).enumerate() {
            let t = *o - *m * self.joints.at[k.min(17)]; let b = Basis::from_cols(turned_over(m.0), turned_over(m.2), -turned_over(m.1)); r.skeleton_bone_set_transform(skeleton, k as i32, Transform3D::new(b, turned_over(t)));
        }
    }
}
