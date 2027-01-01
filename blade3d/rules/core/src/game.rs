//! Skaters, their buttons and the puck, sixty times a second.
//! Buttons as in the classic. With the puck: A flips it high, B passes, C shoots (hold for a slap shot, the stick picks one of
//! nine places in the goal). Without: A hooks, B takes the skater nearest to the puck (or pokes, if that is you), C is a burst to check with.
use crate::{roster::player, extra::*, tricks::*, law::*, keeper::{Guard, Kind}, math::*, puck::*, rink::*};
use std::f32::consts::{FRAC_PI_4, PI};
pub const TICK: f32 = 1.0 / 60.0;
pub const A: u8 = 1;
pub const B: u8 = 2;
pub const C: u8 = 4;
/// gloves off
pub const F: u8 = 8;
// ---- measured: metres and seconds
pub const FADE: f32 = 0.9375;          // of the speed lost every second while gliding
const BRAKE: f32 = 14.4;           // a hockey stop, besides the fading
const BURST: f32 = 9.6;            // what the burst adds at once
const FAST: f32 = 8.0;             // above this pace turns are twice as wide
const TURN: f32 = 8.84;            // how fast one turns at a crawl; half of it at full speed
const PIVOT: f32 = 11.0;
const PASS: f32 = 23.7;
const WRIST: [(f32, f32); 6] = [(3.0, 17.0), (6.0, 22.4), (10.0, 27.0), (14.0, 31.6), (18.0, 34.4), (22.0, 36.5)]; // held so many ticks: pace of the shot
const DOWN: u16 = 112;             // ticks on the ice after a check
const UP: u16 = 28;
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Act { Free, Stop, Wind, Shot, Pass, Flip, Burst, Poke, Hook, Reel, Down { back: bool }, Rise { back: bool }, Joy, Draw, Hold, Save(Kind),
    /// a check follows through; holding on and being held; staggering round; into the boards; over them; across them on a change; head over heels; hurt; a checker thrown back; a puck slapped down; with the cup; a goalkeeper stretching
    Hit(u8), Grab, /// between his man and the puck
    Shield, /// two at the boards with the puck between their skates; leaning on each other before the goal; his stick under the other's (battle.rs)
    Scrum, Lean, Lift, /// tricks.rs: toe drag, spin-o-rama, left behind for a mate, lifted over a stick, round the goal and tucked in
    Drag, Reverse, Leave, Saucer, Wrap, Tuck, /// down before a shot, flat out after the puck, the hip at the boards, a shot tipped in
    Block, Dive, Hip, Tip, Tug { stick: bool }, Held, Spin, Boards, Over, Vault { out: bool }, Heels, Hurt { out: bool }, Recoil, Swat, Cup, Limber(u8),
    /// in the penalty box; the referee with the puck, and giving a sign
    Boxed, Give, Sign(u8),
    /// at the wheel of the ice machine: `breath` how far he waves, `turning` the wheel
    Drive,
    /// on the bench: `breath` says how far he has got up, `turning` where he looks
    Bench,
    /// sticks and gloves off
    Fight(crate::fight::Blow) }
#[derive(Clone, Copy, Default, Debug, PartialEq)]
pub struct Pad { pub stick: V2, pub held: u8 }
#[derive(Clone, Copy, Debug)]
pub struct Card { pub speed: f32, pub agile: f32, pub aim: f32, pub hands: f32, pub weight: f32, // each 0 to 1, but the weight in kg
    /// how hard he shoots and checks, 1 is usual; how long he lasts and how true he passes, 1 is perfect
    pub power: f32, pub check: f32, pub stay: f32, pub pass: f32,
    /// how readily the computer attacks, defends, breaks the rules and checks with him, 1 is usual
    pub off: f32, pub def: f32, pub rough: f32, pub aggr: f32,
    /// the blade on his right; a goalkeeper: how much better he is high left, high right, low left, low right
    pub right: bool, pub sides: [f32; 4] }
impl Card {
    pub const PLAIN: Card = Card { speed: 0.6, agile: 0.6, aim: 0.6, hands: 0.6, weight: 90.0, power: 1.0, check: 1.0, stay: 1.0, pass: 1.0, off: 1.0, def: 1.0, rough: 1.0, aggr: 1.0, right: false, sides: [0.0; 4] };
    /// on which side the blade is at rest: 1 left, -1 right
    pub fn hand(&self) -> f32 { if self.right { -1.0 } else { 1.0 } }
}
#[derive(Clone)]
pub struct Skater {
    /// `way`: where the goal is that he attacks, 1 or -1; it changes with the periods
    pub team: u8, pub way: f32, pub card: Card, pub p: V2, pub v: V2, pub face: f32, pub was: (V2, f32), pub act: Act, pub t: u16, pub back: bool, pub push: f32, pub turning: f32,
    pub lift: f32, pub wind: u16, pub letgo: bool, pub spot: V2, pub breath: f32, pub rest: u8, pub armed: u8, pub pad: Pad, pub before: u8, pub beat: f32, pub side: f32, pub flash: f32, pub drive: f32,
    /// 0 goalkeeper, 1 left and 2 right defender, 3 left wing, 4 centre, 5 right wing
    pub role: u8, pub guard: Guard,
    /// his place when nobody is missing; sent off
    pub own: u8, pub banned: bool,
    /// which way a move goes; first or second line, how long on the ice, on his way to the bench; a backhand, a shot off balance; not to be held again so soon; where a jump began
    pub kind: u8, pub line: u8, pub known: bool, pub shift: u32, pub leaving: bool, pub hand: bool, pub wobble: bool, pub safe: u16, pub from: V2,
    /// has only just got the puck, or just lost it: no stick takes it off him in the same moment
    pub fresh: u16,
    /// where he keeps the puck, turned away from straight ahead; how long the button is down that lifts it or, held, puts his body before it
    pub screen: f32, pub press: u8,
    /// knocked over: how the blow went, whether it took his legs away, whether the body falls by itself (doll.rs)
    pub blow: V2, pub low: bool, pub limp: bool,
    /// what he has thrown away: 1 the stick, 2 and 4 the gloves; how far the jersey is over his head; how badly off he is
    pub kit: u8, /// what his legs still have, 1 is fresh; who he is busy with; he plays for the goalkeeper
    pub legs: f32, pub tie: Option<usize>, pub extra: bool, /// ticks since his stick broke; the last push his body took (bump.rs); his skates ran away from under him
    pub bare: u16, pub jolt: crate::bump::Jolt, pub rap: crate::bump::Rap, pub slid: bool, pub hood: f32, pub gone: f32,
}
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Tell { Puck(Touch), Shot, Slap, Pass, Flip, Pick, Check, Bump, Fall, Spray, Push, Poke, Miss, Goal(i8), Whistle, Switch, Fake, Save, Caught, Drop, Block, Siren, Shatter, Change, Over, Hold, Arm, Penalty, Offside, Icing, Wash, Back, Dare, Gear, Swing, Punch, Rip, /// a goal comes off its pegs, or only rocks on them
    Goalpost(i8), Frame(i8), /// an edge lets go; a stick breaks
    Slip, Snap, /// a man against the boards or the glass; two sticks knock together
    Against, Clack, /// the goalkeeper comes off for a sixth skater
    Pulled, /// the shoot-out: who is next (his team); in or not
    Next, Tried }
#[derive(Clone)]
pub struct Game {
    pub men: Vec<Skater>, pub puck: Puck, pub puck_was: V3, pub turn_was: M3, /// what of each man the puck can run into, seen from him, as the picture shows him; empty: as he stands
    /// where everybody's shaft is, seen from him; where they were in the rink a moment ago, and how long two of them have been together
    pub rods: Vec<Option<(V3, V3)>>, pub(crate) lay: Vec<Option<(V3, V3)>>, pub(crate) knock_rest: u8,
    pub limbs: Vec<Limbs>, pub holder: Option<usize>, pub you: usize, pub to: Option<usize>, pub last: usize, pub score: [u32; 2], pub told: Vec<(Tell, f32, usize)>, pub dice: Dice, pub pause: u16, pub left: f32, pub tick: u64, touch: Vec<(Touch, f32)>, pub aim: Option<V3>, pub stuck: u16,
    /// a face-off: ticks since they lined up (0: play is on), when the puck is let go, where, and when each side went for it
    pub draw: u16, pub(crate) drop: u16, pub spot: V2, pub full: bool, went: [Option<(u16, V2)>; 2],
    /// counts whatever changes the way of the puck; a shot taken straight from a pass
    pub shot: u32, pub quick: bool, /// the last pass goes through the air: no stick reaches it up there
    pub lofted: u32, /// what they do after a goal (party.rs)
    pub party: Option<crate::party::Party>, pub saves: [u32; 2],
    /// makes every face-off lead to something else
    pub mood: u32,
    pub time: Time, pub law: Law, pub official: Skater,
    /// who sits where on the benches: the empty place, then by the role of the man who rests
    pub seats: [[u8; 6]; 2],
    /// ticks they have been skating up for the face-off; the man in stripes has the puck
    pub walk: u16, pub carry: bool,
    /// nobody holds the buttons: the computer plays your man too
    pub watch: bool,
    /// where the picture is taken from during a fight: nobody gets in its way
    pub eye: Option<V2>,
    /// whoever is knocked over falls by himself (doll.rs)
    pub dolls: bool,
    /// a scene made by hand is played instead of a match (scene.rs)
    pub play: Option<Box<crate::scene::Play>>,
    /// the two goals, the left one first; how easily they come off: 1 is usual; ticks the referee has been busy with one
    pub cage: [crate::cage::Cage; 2], pub pegs: f32, pub(crate) fix: u16, /// the referee pushes it
    pub hands_on: bool, /// what was held down a tick ago, also while play is stopped
    keys: u8, pub(crate) pulls: bool, pub(crate) round: f32,
    /// from the debug mode, 1 is usual: how much a check does, how easily an edge lets go, how easily a stick breaks
    pub weight: f32, pub slips: f32, pub brittle: f32,
    /// how worn the ice is, and where
    pub wear: crate::wear::Wear,
    /// how they think (mind.rs): one bit for each thing, 0 is the old way
    /// how good the goalkeepers are beside what each of them can do: 1 as always, 0 beginners, 2 hardly to be beaten
    pub keen: f32,
    pub wits: u16, pub minds: Vec<crate::mind::Mind>, pub plans: [crate::mind::Plan; 2], pub(crate) bank: crate::mind::Bank, pub(crate) aims: Vec<V2>, pub(crate) way_to: Vec<V2>, pub(crate) seen: (Option<usize>, Option<usize>, u32), pub(crate) team_had: u8, pub scrum: Option<crate::battle::Scrum>,
    /// the home team comes out (parade.rs); everybody has his own way of celebrating (party.rs)
    pub parade: Option<crate::parade::Parade>, pub cheers: bool,
}
/// faster than this nobody takes it on his stick: it comes off it
pub const HARD: f32 = 24.0;
/// blade, both skates, shins and thighs, the trunk and both forearms: kind, from, to, how thick, how it moves; to his left, up, ahead
pub type Limbs = [(Touch, V3, V3, f32, V3); 10];
fn stance() -> &'static Limbs { static S: std::sync::OnceLock<Limbs> = std::sync::OnceLock::new(); S.get_or_init(|| crate::body::Body::new().limbs(None)) }
pub fn reach(s: &Skater) -> V2 { s.p + V2::turned(s.face) * 1.34 + V2::turned(s.face).left() * (0.26 * s.side) }
impl Skater {
    pub fn new(team: u8, p: V2, face: f32, card: Card) -> Skater {
        Skater { legs: 1.0, tie: None, extra: false, bare: 0, jolt: Default::default(), rap: Default::default(), slid: false, blow: v2(0.0, 0.0), low: false, limp: false, team, way: if team == 0 { 1.0 } else { -1.0 }, card, p, v: v2(0.0, 0.0), face, was: (p, face), act: Act::Free, t: 0, back: false, push: 0.0, turning: 0.0, lift: 0.0, wind: 0, letgo: false, spot: v2(0.0, 0.0), breath: 1.0, rest: 0, armed: 0, pad: Pad::default(), before: 0, beat: 0.0, side: card.hand(), flash: 0.0, drive: face, role: 4, own: 4, banned: false, guard: Guard::default(), kind: 0, line: 0, known: false, shift: 0, leaving: false, hand: false, wobble: false, safe: 0, fresh: 0, screen: 0.0, press: 0, from: p, kit: 0, hood: 0.0, gone: 0.0 }
    }
    /// the next one of this place comes on
    pub fn relieve(&mut self) { self.kit = 0; self.bare = 0; self.line ^= 1; self.shift = 0; self.breath = 1.0; if self.known { self.card = player(self.team, self.own, self.line).card(self.own == 0); self.side = self.card.hand(); } }
    pub fn top(&self) -> f32 { let fast = 8.8 + 6.6 * self.card.speed * (0.8 + 0.2 * self.breath); if self.legs < 1.0 { fast * (0.82 + 0.18 * self.legs) } else { fast } }
    pub fn standing(&self) -> bool { !matches!(self.act, Act::Down { .. } | Act::Rise { .. } | Act::Boards | Act::Heels | Act::Hurt { .. } | Act::Dive) && !self.outside() }
    /// beyond the boards or on the way there
    pub fn outside(&self) -> bool { matches!(self.act, Act::Over | Act::Vault { .. } | Act::Boxed) }
    pub fn free(&self) -> bool { matches!(self.act, Act::Free | Act::Stop) }
    pub fn attack(&self) -> f32 { self.way }
    /// which side is his: -1 left, 1 right, 0 the middle
    pub fn lane(&self) -> f32 { let s = match self.role { 1 | 3 => 1.0, 2 | 5 => -1.0, _ => 0.0 }; V2::turned(if self.way > 0.0 { 0.0 } else { PI }).left().y * s }
    pub fn go(&mut self, a: Act) { self.act = a; self.t = 0; }
}
impl Game {
    pub fn new(mates: usize, foes: usize) -> Game {
        let good = Card { speed: 0.76, agile: 0.70, aim: 0.75, hands: 0.75, weight: 92.0, ..Card::PLAIN }; let slow = Card { speed: 0.34, agile: 0.45, aim: 0.5, hands: 0.4, weight: 88.0, ..Card::PLAIN };
        let mut men = vec![Skater::new(0, v2(0.0, 0.0), 0.0, good)];
        for i in 0..mates { men.push(Skater::new(0, v2(0.0, 0.0), 0.0, Card { speed: 0.62 - 0.05 * i as f32, ..good })); }
        for _ in 0..foes { men.push(Skater::new(1, v2(0.0, 0.0), PI, slow)); }
        for team in 0..2 { for (k, m) in men.iter_mut().filter(|m| m.team == team).enumerate() { m.role = [4, 3, 5, 1, 2][k.min(4)]; } } Game::with(men, false)
    }
    /// whole teams: so many skaters a side, with goalkeepers or without. The first of each side is the centre
    pub fn teams(n: usize, m: usize, keepers: bool) -> Game {
        let mut men = vec![]; for (team, n) in [(0u8, n), (1, m)] { let face = if team == 0 { 0.0 } else { PI };
            for k in 0..n.min(5) { let role = if n == 3 { [4, 3, 2][k] } else { [4, 3, 5, 1, 2][k] }; let mut q = Skater::new(team, v2(0.0, 0.0), face, player(team, role, 0).card(false)); q.role = role; q.known = true; men.push(q); }
            if keepers { let mut q = Skater::new(team, v2(0.0, 0.0), face, player(team, 0, 0).card(true)); q.role = 0; q.guard.good = player(team, 0, 0).good(); men.push(q); }
        } let both = n > 0 && m > 0; Game::with(men, both)
    }
    fn with(men: Vec<Skater>, full: bool) -> Game {
        let mut g = Game { parade: None, cheers: false, keen: 1.0, wits: crate::mind::usual(), minds: vec![], plans: Default::default(), bank: crate::mind::RESTED, aims: vec![], way_to: vec![], seen: (None, None, 0), team_had: 0, scrum: None, rods: vec![], lay: vec![], knock_rest: 0, cage: Default::default(), pegs: 1.0, weight: 1.0, slips: 1.0, brittle: 1.0, fix: 0, hands_on: false, keys: 0, pulls: false, round: 0.0, wear: Default::default(), play: None, dolls: false, men, puck: Puck::default(), puck_was: v3(0.0, 0.0, 0.0), turn_was: M3::default(), limbs: vec![], holder: None, you: 0, to: None, last: 0, score: [0, 0], told: vec![], dice: Dice(0x2f6e2b1), pause: 0, left: 0.0, tick: 0, touch: vec![], aim: None, stuck: 0, draw: 0, drop: 0, spot: v2(0.0, 0.0), full, went: [None; 2], shot: 1, quick: false, lofted: 0, party: None, saves: [0, 0], mood: 0, time: Time::default(), law: Law::default(), official: Skater::new(2, v2(0.0, 6.0), 0.0, REFEREE), seats: [[3, 0, 1, 2, 4, 5]; 2], walk: 0, carry: false, watch: false, eye: None };
        for m in g.men.iter_mut() { m.own = m.role; } g.official.role = 8; g.official.own = 8; g.drop_puck(); g
    }
    /// where a side attacks: 1 or -1
    pub fn way(&self, team: u8) -> f32 { let s = if self.time.ends && self.time.period % 2 == 0 { -1.0 } else { 1.0 }; if team == 0 { s } else { -s } }
    /// everybody to his place, the puck in the middle
    pub fn drop_puck(&mut self) {
        if self.wits != 0 { self.part(); self.keeper_in(false); } if self.law.solo.is_some_and(|q| q.t > 0) { self.law.solo = None; } self.law.call = None; if !self.full || self.walk == 0 || !self.ready() { self.whistle_change(); } self.walk = 0; self.fix = 0; self.carry = false; self.line_up(); self.time.chain.clear(); self.party = None; self.mood = (self.dice.next() * 1e9) as u32; self.puck = Puck { luck: Dice((self.dice.next() * 1e9) as u32 | 1), temper: self.puck.temper, ..Puck::default() }; self.peg(); self.turn_was = self.puck.turn; self.holder = None; self.to = None; self.you = self.men.iter().position(|m| m.team == 0 && m.role == 4).unwrap_or(0); self.pause = 0; self.aim = None; self.stuck = 0; self.shot += 1; self.quick = false; self.went = [None; 2]; self.draw = 0;
        if self.full { self.puck.p = v3(self.spot.x, 1.15, self.spot.y); self.draw = 1; self.drop = 66 + (self.dice.next() * 60.0) as u16; } else { self.spot = v2(0.0, 0.0); } self.puck_was = self.puck.p; if self.law.solo.is_some() { self.line_up_alone(); }
    }
    /// where he lines up
    pub fn place_for(&self, i: usize) -> V2 {
        let m = &self.men[i]; let s = m.attack(); if m.role == 0 { return v2(-s * (GOAL - 1.42), 0.0); } let o = match m.role { 4 => v2(-1.52, 0.0), 3 | 5 => v2(-1.0, 5.1 * m.lane()), _ => v2(-5.1, 3.6 * m.lane()) };
        let p = self.spot + v2(o.x * s, o.y); let (d, inw) = wall(p); if d < 1.0 { p + inw * (1.0 - d) } else { p }
    }
    /// everybody stands where he should for the next face-off
    pub fn ready(&self) -> bool { (0..self.men.len()).all(|i| { let m = &self.men[i]; m.role == 0 || if m.banned { m.act == Act::Boxed } else { m.act == Act::Free && (m.p - self.place_for(i)).len() < 0.15 } }) && (self.official.p - self.dot_side()).len() < 0.2 }
    /// the place of the referee at a face-off
    pub(crate) fn dot_side(&self) -> V2 { self.spot + v2(0.0, if self.spot.y > 0.0 { 0.86 } else { -0.86 }) }
    /// after the whistle they come back to the dot by themselves
    pub(crate) fn coming(&self) -> bool { self.full && self.astray().is_none() && self.pause > 0 && self.pause < 45 && self.law.solo.is_none() && !self.time.sudden }
    fn skate_up(&mut self) {
        for i in 0..self.men.len() { let to = self.place_for(i) - self.men[i].p; let m = &mut self.men[i]; if m.role == 0 || m.banned { continue; } m.pad = Pad::default(); if m.act != Act::Free { continue; } let l = to.len();
            if l > 3.6 { m.pad.stick = to * (1.0 / l); } else { let want = to * ((l * 2.1).min(6.5) / l.max(0.01)); m.v = m.v + (want - m.v) * 0.11; } if l > 1.0 && l <= 3.6 { let a = m.v.angle(); m.face = wrap(m.face + wrap(a - m.face).clamp(-0.09, 0.09)); m.drive = m.face; } if l < 1.0 { m.p += to * 0.05; let a = if m.attack() > 0.0 { 0.0 } else { PI }; m.face = wrap(m.face + wrap(a - m.face).clamp(-0.09, 0.09)); m.drive = m.face; } }
    }
    fn line_up(&mut self) {
        let mut n = [0, 0];
        let places: Vec<V2> = (0..self.men.len()).map(|i| self.place_for(i)).collect();
        for (i, m) in self.men.iter_mut().enumerate() {
            let k = n[m.team as usize]; n[m.team as usize] += 1; let s = m.attack();
            m.leaving = false; m.kit = 0; m.bare = 0; m.hood = 0.0; m.gone = 0.0; if m.banned { m.go(Act::Boxed); continue; } m.safe = 0; m.hand = false; m.wobble = false; m.p = if m.role == 0 { v2(-s * (GOAL - 1.42), 0.0) } else if self.full { places[i] } else if m.team == 0 { [v2(-4.0, 0.0), v2(-3.5, -7.5), v2(-3.5, 7.5), v2(-12.0, 0.0)][k.min(3)] } else { [v2(13.0, 1.5), v2(6.0, -7.0), v2(6.0, 7.0)][k.min(2)] };
            m.v = v2(0.0, 0.0); m.face = if s > 0.0 { 0.0 } else { PI }; m.was = (m.p, m.face); m.drive = m.face; m.wind = 0; m.go(if self.full && m.role == 4 { Act::Draw } else { Act::Free }); m.rest = 0; m.armed = 0; m.breath = 1.0; m.back = false; m.push = 0.0; m.side = m.card.hand(); let good = m.guard.good; m.guard = Guard::default(); m.guard.good = good;
        }
        for i in 0..self.men.len() { if self.men[i].act == Act::Boxed { self.seat(i); } }
    }
    /// the goalkeeper keeps it: whistle, and a face-off on the nearest spot
    pub fn frozen(&mut self, i: usize) { let p = self.men[i].p; let s = -self.men[i].attack(); self.again(v2(s * (GOAL - 6.096), if p.y < 0.0 { -6.706 } else { 6.706 }), 75); }
    pub(crate) fn again(&mut self, spot: V2, wait: u16) { if self.pause == 0 { if let Some((who, what, _, _)) = self.law.wait { self.punish(who, what, Some(spot)); return; } self.spot = spot; self.pause = wait; self.walk = 0; self.aim = None; if self.full && !matches!(self.official.act, Act::Sign(_)) { self.official.go(Act::Sign(crate::law::STOP)); } self.say(Tell::Whistle, 1.0, 0); } }
    /// the two centres wait for the puck; who goes for it at the right moment has it, and it goes where his stick points
    fn facing(&mut self) {
        self.draw += 1; let t = self.draw; let mut centre = [None; 2]; for (k, m) in self.men.iter().enumerate() { if m.role == 4 { centre[m.team as usize] = Some(k); } }
        let Some(a) = centre[0] else { self.draw = 0; return; }; let Some(b) = centre[1] else { self.draw = 0; return; }; let land = self.drop + 26;
        let m = &self.men[self.you]; if m.pad.held & !m.before != 0 && self.went[0].is_none() && t > 8 { self.went[0] = Some((t, m.pad.stick)); self.men[a].wind = 1; }
        if t == land - 2 { self.men[b].wind = 1; } for k in [a, b] { if self.men[k].wind > 0 { self.men[k].wind += 1; } }
        if t == self.drop { self.say(Tell::Drop, 1.0, 0); } if t >= self.drop { let h = (t - self.drop) as f32 * TICK; self.puck.p.y = (1.15 - 6.1 * h * h).max(0.0); if self.puck.p.y > 0.0 { self.puck.turn = M3::ry(t as f32 * 0.2) * M3::rx(0.16 * (1.0 - h * 2.0)); } else { self.puck.settle(0.6); } } else { self.puck.p.y = 1.15; }
        if t < land + 9 { return; }
        // the nearer to the drop, the better; too early is as bad as too late
        let miss = |t: u16| { let d = t as f32 - (land as f32 - 3.0); if d < -20.0 { 40.0 } else { d.abs() } }; let mine = self.went[0].map_or(17.0, |q| miss(q.0)) + 3.0 * self.dice.next(); let theirs = 3.0 + 17.0 * self.dice.next(); let (win, lose, team) = if mine < theirs { (a, b, 0usize) } else { (b, a, 1) };
        let s = self.men[win].attack(); let side = if self.dice.next() < 0.5 { -1.0 } else { 1.0 }; let mut to = v2(-s, 0.62 * side); if team == 0 && let Some((_, q)) = self.went[0] && q.len() > 0.3 { to = q; } let to = to.unit();
        self.puck.p.y = 0.0; let v = to * 10.5; self.puck.send(v3(v.x, 0.0, v.y), 14.0); self.last = win; self.draw = 0; self.men[a].wind = 0; self.men[b].wind = 0; self.time.stats[team].draws += 1; self.shot += 1; self.men[win].go(Act::Pass); self.men[win].rest = 24; self.men[lose].go(Act::Free); self.men[lose].rest = 34; self.say(Tell::Pass, 1.0, win);
    }
    pub fn say(&mut self, t: Tell, how: f32, who: usize) { self.told.push((t, how, who)); }
    /// time passes; the picture is drawn `left` ticks after the last whole one
    pub fn run(&mut self, dt: f32, pad: Pad) {
        self.left += (dt / TICK).min(6.0); while self.left >= 1.0 { self.left -= 1.0; self.step(pad); }
    }
    pub fn step(&mut self, pad: Pad) {
        if self.play.is_some() { self.staged(); return; }
        let fresh = pad.held & !self.keys; self.keys = pad.held; self.tick += 1; self.puck_was = self.puck.p; self.turn_was = self.puck.turn;
        for m in self.men.iter_mut() { m.was = (m.p, m.face); m.before = m.pad.held; m.pad = Pad::default(); } self.cages(); if self.parade.is_some() { self.parading(fresh != 0); return; }
        if self.law.fight.is_some() { self.brawl(pad, self.watch); return; } self.referee(); if self.time.stage != Stage::Play { self.between(); return; }
        let you = self.you; self.men[you].pad = pad; if self.law.grudge.is_some() { self.tempers(); if self.law.fight.is_some() { return; } }
        let wits = self.wits != 0; if wits { self.plan(); }
        for i in 0..self.men.len() { if i != you { if self.men[i].role != 0 { self.men[i].pad = crate::bot::think(self, i); if wits { self.human(i); } } } else if wits && self.watch { self.human(i); } }
        if self.pause > 0 { if self.astray().is_some() && self.pause <= 47 { self.fix += 1; if self.full && self.fix < 720 && !(self.fix > 100 && fresh != 0) { self.pause = 47; } else { self.peg(); } } self.pause -= 1; for i in 0..self.men.len() { self.men[i].pad.held = 0; if self.men[i].banned && !self.men[i].outside() { self.men[i].pad.stick = self.sent_off(i); } } if self.pause == 0 && self.full && self.law.solo.is_none() && self.time.duel.is_none() && !self.time.sudden && self.walk < if wits && self.keeper_comes() { 420 } else { 240 } && !(self.walk > 20 && fresh != 0) && !self.ready() { self.pause = 1; self.walk += 1; } if self.party.is_some_and(|q| q.t > 90) && fresh != 0 { self.pause = self.pause.min(49); } if wits { self.give_room(); } self.revel(); if self.coming() { self.skate_up(); } if self.pause == 0 { if self.time.sudden { self.time.sudden = false; self.finish(); return; } if self.time.duel.is_some() { self.next_shot(); return; } self.drop_puck(); self.say(Tell::Whistle, 1.0, 0); return; } }
        if self.draw > 0 { self.facing(); for i in 0..self.men.len() { if self.men[i].role == 0 { crate::keeper::tend(self, i); } else { let m = &mut self.men[i]; m.t = m.t.saturating_add(1); m.v = v2(0.0, 0.0); m.breath = 1.0; } } if self.draw > 0 { return; } }
        if let Some(q) = self.law.solo { for i in 0..self.men.len() { if i != q.who { self.men[i].pad = Pad::default(); } } }
        if self.pause == 0 && self.law.solo.is_none() && self.time.duel.is_none() && self.run_clock() { return; } self.shifts();
        for i in 0..self.men.len() { if wits && self.walks_off(i) { continue; } if self.men[i].role == 0 { crate::keeper::tend(self, i); } else { self.buttons(i); self.skate(i); } } let locked = wits && self.battles();
        self.scratch(); self.edges(); self.bare_hands(); self.rattle(); self.meet(); if !locked { self.puck_moves(); self.sticks(); } self.dives(); self.high_puck(); self.judge();
    }
    // ---------------------------------------------------------------- buttons
    fn buttons(&mut self, i: usize) {
        let (now, was) = (self.men[i].pad.held, self.men[i].before); let hit = now & !was; let has = self.holder == Some(i); let stick = self.men[i].pad.stick; let m = &mut self.men[i];
        m.rest = m.rest.saturating_sub(1); m.armed = m.armed.saturating_sub(1); m.breath = (m.breath + (0.02 - 0.10 * (1.0 - m.card.stay) * m.push.abs().min(1.0)) * TICK).clamp(0.0, 1.0); m.flash = (m.flash - TICK * 4.0).max(0.0);
        if m.act == Act::Wind {
            if stick.len() > 0.3 { m.spot = stick; } else if m.t < 3 { m.spot = v2(0.0, 0.0); }
            if hit & B != 0 && m.t < m.release() { m.go(Act::Free); self.aim = None; self.say(Tell::Fake, 1.0, i); self.pass(i); return; } // a fake shot becomes a pass
            if !m.letgo { if now & C != 0 { m.wind += 1; } else { m.letgo = true; } }
            if m.wind >= 22 { m.letgo = true; }
            let (t, rel) = (m.t, m.release()); if self.men[i].letgo && t >= rel { self.shoot(i); } else if i == self.you && has { self.aim = Some(self.target(i)); }
            return;
        }
        // the puck behind his back, as long as he holds on to it and has the breath
        if !has { self.men[i].press = 0; }
        if self.men[i].act == Act::Shield { let m = &mut self.men[i]; m.breath = (m.breath - 0.16 * TICK).max(0.0); if has && now & (A | F) == 0 && m.kind == 1 && m.t < 10 { m.press = 0; self.drag(i); } else if !has || now & (A | F) == 0 || m.breath < 0.04 { m.press = 0; m.go(Act::Free); } else if hit & (B | C) != 0 { m.act = Act::Free; } }
        // out of a toe drag straight into something else
        if self.men[i].act == Act::Drag { if !has { self.men[i].go(Act::Free); } else if hit & F != 0 && self.men[i].t < 18 { self.reverse(i); return; } else if hit & (B | C) != 0 && self.men[i].t > 5 { self.men[i].act = Act::Free; } }
        if self.men[i].act == Act::Reverse && !has { self.men[i].go(Act::Free); }
        if self.men[i].act == Act::Poke && hit & B != 0 && self.men[i].t < 16 && self.men[i].breath > 0.15 { self.dive(i); return; }
        // on the ice he can do nothing: on with the nearest
        if self.men[i].act == Act::Dive && i == self.you && hit & B != 0 && self.men[i].t > 16 { self.anybody(); let k = self.you; self.you = i; self.take(k); return; }
        // the same button once more while his shot is on its way: hold your blade there, you before the goal
        if self.men[i].act == Act::Shot && i == self.you && hit & C != 0 && self.men[i].letgo && self.last == i && self.holder.is_none() { self.men[i].letgo = false; self.tips(i, true); return; }
        if !self.men[i].free() { return; }
        if has {
            if hit & C != 0 && self.law.solo.is_none() && let Some(e) = self.round(i) { self.wrap_round(i, e); }
            else if hit & C != 0 { let m = &mut self.men[i]; m.go(Act::Wind); m.wind = 1; m.letgo = false; m.hand = m.side * m.card.hand() < -0.72; m.spot = if stick.len() > 0.3 { stick } else { v2(0.0, 0.0) }; }
            else if hit & B != 0 { self.men[i].armed = if now & A != 0 { 1 } else { 0 }; self.men[i].press = 0; self.pass(i); }
            else if hit & F != 0 && self.men[i].breath > 0.12 { self.men[i].kind = 1; self.men[i].go(Act::Shield); }
            else if hit & A != 0 { self.men[i].press = 1; }
            else if self.men[i].press > 0 { let m = &mut self.men[i]; if now & A == 0 { m.press = 0; m.go(Act::Flip); } else { m.press += 1; if m.press > 9 { m.press = 0; if m.breath > 0.12 { m.kind = 0; m.go(Act::Shield); } } } }
            return;
        }
        if hit & C != 0 {
            if self.to == Some(i) && self.holder.is_none() { let m = &mut self.men[i]; m.armed = 90; m.spot = stick; return; } // a one-timer
            // before their goal, one of his own has it: his blade is ready for the shot
            if self.holder.or(Some(self.last)).is_some_and(|h| h != i && self.men[h].team == self.men[i].team) && GOAL - self.men[i].p.x * self.men[i].attack() < 7.0 && self.men[i].p.y.abs() < 3.4 { self.men[i].armed = 90; self.men[i].spot = stick; return; }
            if self.men[i].breath > 0.15 && let Some(h) = self.hip_at(i) { self.throw_hip(i, h); return; }
            let m = &mut self.men[i]; if m.breath < 0.12 { return; }
            m.v += V2::turned(m.face) * (BURST * (0.4 + 0.6 * m.breath)); m.breath -= 0.05; m.kind = m.kind.wrapping_add(1); m.go(Act::Burst); m.back = false; self.say(Tell::Push, 2.0, i);
        } else if hit & B != 0 && i == self.you {
            let p = self.puck.flat(); let team = self.men[i].team; let mut best = i; let mut d = f32::MAX;
            for (k, m) in self.men.iter().enumerate() { if m.team == team && m.role != 0 && m.standing() { let q = (m.p - p).len(); if q < d { d = q; best = k; } } }
            if best != i { self.take(best); } else if let Some(h) = self.lift_at(i) { self.lift(i, h); } else { self.men[i].go(Act::Poke); self.say(Tell::Poke, 1.0, i); }
        } else if hit & B != 0 && let Some(h) = self.lift_at(i) { self.lift(i, h); }
        else if hit & B != 0 { self.men[i].go(Act::Poke); self.say(Tell::Poke, 1.0, i); }
        else if hit & F != 0 { if self.pause == 0 && self.men[i].breath > 0.10 { self.drop_down(i); } }
        else if hit & A != 0 { let near = self.holder.is_some_and(|h| self.men[h].team != self.men[i].team && (self.men[h].p - self.men[i].p).len() < 1.6); self.men[i].go(if near { Act::Grab } else { Act::Hook }); }
    }
    pub(crate) fn hand_over(&mut self, i: usize) { self.take(i); }
    fn take(&mut self, i: usize) { if self.you != i && self.men[i].role != 0 { let b = self.men[self.you].pad.held; self.men[self.you].pad.held = 0; self.you = i; self.men[i].before = b; self.men[i].pad.held = b; self.men[i].flash = 1.0; self.say(Tell::Switch, 1.0, i); } }
    /// where the shot goes: up is high, down along the ice, left and right the posts, nothing the middle
    pub fn target(&self, i: usize) -> V3 {
        let m = &self.men[i]; let s = m.attack(); let q = m.spot; let third = |v: f32| if v > 0.38 { 1.0 } else if v < -0.38 { -1.0 } else { 0.0 };
        v3(s * GOAL, 0.56 + 0.44 * third(q.x * s), 0.70 * third(q.y))
    }
    pub(crate) fn shoot(&mut self, i: usize) {
        self.aim = None; self.quick = false; if self.holder != Some(i) { self.men[i].go(Act::Free); return; }
        let to = self.target(i); let m = &self.men[i]; let off = m.turning.abs() > 2.4 || self.men.iter().any(|o| o.team != m.team && o.role != 0 && o.standing() && (o.p - m.p).len() < 1.35); let pace = along(&WRIST, m.wind as f32) * (0.94 + 0.08 * m.card.aim) * m.card.power * if m.hand { 0.80 } else if off { 0.88 } else { 1.0 }; let from = self.puck.p; let slap = self.men[i].wind > 8 && !self.men[i].hand;
        // fully loaded it bends most, and now and then it does not come back: the puck only dribbles away
        let breaks = slap && self.law.solo.is_none() && self.play.is_none() && self.dice.next() < 0.011 * self.brittle * (self.men[i].wind as f32 / 22.0).min(1.0) * self.men[i].card.power.powi(2); if breaks { self.let_fly(i, from, to, pace * 0.28); self.puck.hop(0.8, 12.0); self.men[i].go(Act::Shot); self.snaps(i); return; }
        self.let_fly(i, from, to, pace); self.men[i].wobble = off && !self.men[i].hand;
        self.men[i].go(Act::Shot); self.say(if slap { Tell::Slap } else { Tell::Shot }, pace, i);
    }
    fn let_fly(&mut self, i: usize, from: V3, to: V3, pace: f32) {
        let m = &self.men[i]; let away = v2(to.x - from.x, to.z - from.z); let mut d = away.len().max(0.5); let aim = m.card.aim;
        // from behind the goal line it goes where he looks
        let dir = if (to.x - from.x) * m.attack() < 0.3 { d = 12.0; V2::turned(m.face) } else { away * (1.0 / away.len().max(1e-4)) };
        let off = (0.026 + 0.032 * (1.0 - aim)) * (0.7 + 0.3 * pace / 36.0) * if d < 7.0 { 0.55 } else { 1.0 } * d.min(26.0); let (a, b) = (self.dice.both(), self.dice.both()); let side = dir.left() * (off * a);
        let goal = v2(from.x, from.z) + dir * d + side; let flat = goal - v2(from.x, from.z); let high = (to.y + off * 0.6 * b).max(0.0);
        // the air slows it on the way, and it still has to come in at that height
        let l = flat.len().max(0.3); let k = AIR * l.min(16.0); let pace = pace * (k.exp() - 1.0) / k; let sag = GRAVITY / (2.0 * AIR * pace * pace) * (((2.0 * AIR * l).exp() - 1.0) / (2.0 * AIR) - l); let up = (high - from.y + sag) * pace / l; let low = high < 0.2 && to.y < 0.2;
        let rough = self.puck.rough(); let v = flat.unit() * pace; self.puck.send(v3(v.x, if low { 0.0 } else { up.clamp(0.0, 9.5) }, v.y), 25.0); if !low { self.puck.hop(0.0, 1.0 + 2.5 * (1.0 - aim) + 14.0 * rough); } self.gone(i); self.men[i].letgo = true; self.tips(i, false);
    }
    pub(crate) fn gone(&mut self, i: usize) { self.puck.luck = Dice((self.dice.0 ^ self.tick as u32).wrapping_mul(0x9e3779b1) | 1); self.holder = None; self.shot += 1; self.last = i; self.to = None; self.men[i].rest = 16; self.stuck = 0; self.sent(i); }
    fn pass(&mut self, i: usize) {
        if self.law.solo.is_some() { return; }
        let m = &self.men[i]; let want = if m.pad.stick.len() > 0.3 { m.pad.stick.unit() } else { V2::turned(m.face) }; let (team, from) = (m.team, self.puck.flat()); let mut best = None; let mut cost = f32::MAX;
        for (k, o) in self.men.iter().enumerate() { if k != i && o.team == team && o.role != 0 && o.standing() && o.kit & 1 == 0 { let d = o.p - from; let turn = wrap(d.angle() - want.angle()).abs(); if turn > 1.0 { continue; } let c = (turn * 14.0).powi(2) + d.dot(d); if c < cost { cost = c; best = Some(k); } } }
        if self.wits != 0 && (i != self.you || self.watch) { if let Some((k, _, air)) = self.best_pass(i) && m.pad.stick.len() > 0.3 && wrap((self.meets(k, from, PASS) - from).angle() - want.angle()).abs() < 0.3 { if air { self.men[i].armed = 1; } self.send(i, Some(k), want); return; } }
        else if self.has(crate::mind::PASSES) && let Some(b) = best { // yours go where you point; of two about equally good ones the free one
            let score = |k: usize| { let d = self.men[k].p - from; let turn = wrap(d.angle() - want.angle()).abs(); (turn * 14.0).powi(2) + d.dot(d) - 30.0 * self.open(from, self.men[k].p, team, None).clamp(-1.0, 1.0) }; let n = (0..self.men.len()).filter(|k| { let o = &self.men[*k]; *k != i && o.team == team && o.role != 0 && o.standing() && !o.leaving && o.kit & 1 == 0 && wrap((o.p - from).angle() - want.angle()).abs() < 0.5 }).min_by(|a, b| score(*a).total_cmp(&score(*b))); if let Some(n) = n && score(n) < score(b) { best = Some(n); } }
        // pulled back while he skates on: left behind for the one who follows
        let m = &self.men[i]; if m.pad.stick.len() > 0.3 && m.v.len() > 2.5 && wrap(m.v.angle() - want.angle()).abs() > 2.0 && let Some(k) = self.follower(i) { self.leave(i, k); return; }
        self.send(i, best, want);
    }
    /// to a mate, where he will be, or just that way
    pub fn send(&mut self, i: usize, best: Option<usize>, want: V2) {
        let own = self.men[i].v; let from = self.puck.flat(); self.quick = false;
        let v = if let Some(k) = best {
            // to where he will be
            if self.has(crate::mind::PASSES) { (self.meets(k, from, PASS) - from).unit() * PASS } else { let o = &self.men[k]; let mut t = 0.0; let mut d = o.p - from; for _ in 0..4 { d = o.p + V2::turned(o.face) * 0.9 + o.v * (t * 0.92) - from; t = (d.len() / PASS).min(2.6); } d.unit() * PASS }
        } else { want * PASS + own * 0.8 };
        let wild = 0.055 * (1.0 - self.men[i].card.pass); let v = if wild > 0.0 { let (a, k) = ((wild * self.dice.both()).sin_cos(), 1.0); v2(v.x * a.1 - v.y * a.0, v.x * a.0 + v.y * a.1) * k } else { v };
        // over a stick or a skate that is in the way it goes through the air and comes down flat
        let over = self.men[i].role != 0 && { let forced = std::mem::take(&mut self.men[i].armed) > 0; let l = best.map_or(9.0, |k| (self.men[k].p - from).len()); l > 3.5 && l < 19.0 && (forced || best.is_some_and(|k| self.barred(i, self.men[k].p))) }; self.lofted = 0;
        if over { let l = best.map_or(9.0, |k| (self.men[k].p - from).len()); let slow = (0.72 + 0.012 * l).min(0.92); let up = (0.5 * GRAVITY * 0.84 * l / (PASS * slow)).clamp(2.1, 4.4); let v = v * slow; self.puck.send(v3(v.x, up, v.y), 38.0); } else { self.puck.send(v3(v.x, 0.0, v.y), 16.0); } self.gone(i); if over { self.lofted = self.shot; } self.to = best; if (i == self.you || self.men[i].role == 0 && self.men[i].team == 0) && let Some(k) = best { self.take(k); }
        self.time.stats[self.men[i].team as usize].passes += 1; self.men[i].go(if over { Act::Saucer } else { Act::Pass }); self.say(Tell::Pass, 1.0, i);
    }
    // ---------------------------------------------------------------- skating
    pub(crate) fn skate(&mut self, i: usize) {
        if self.men[i].outside() { self.across(i); return; } let has = self.holder == Some(i); let puck = self.puck.flat(); let ground = self.wear.at(self.men[i].p); let m = &mut self.men[i]; m.safe = m.safe.saturating_sub(1); m.fresh = m.fresh.saturating_sub(1); m.t = m.t.saturating_add(1); let old = m.face; let stick = m.pad.stick; let mut brake = if m.act == Act::Shield && m.v.len() > 0.66 * m.top() { 5.0 } else { 0.0 }; m.push = 0.0;
        match m.act {
            Act::Free | Act::Stop | Act::Flip | Act::Poke | Act::Hook | Act::Joy | Act::Burst | Act::Hit(_) | Act::Grab | Act::Swat | Act::Recoil | Act::Shield | Act::Drag | Act::Leave | Act::Saucer | Act::Lift => {
                let slow = match m.act { Act::Burst => 0.0, Act::Shield => 0.62, Act::Drag => 0.75, Act::Leave => 0.9, Act::Saucer => 0.2, Act::Flip | Act::Poke | Act::Hook | Act::Hit(_) | Act::Grab | Act::Swat | Act::Recoil => 0.35, _ => 1.0 };
                if stick.len() < 0.3 { if m.act == Act::Stop { m.go(Act::Free); } if m.v.len() < 0.25 { m.v = v2(0.0, 0.0); } }
                else {
                    let want = stick.angle(); let s = m.attack(); let sight = puck - m.p; let home = wrap(want - if s > 0.0 { PI } else { 0.0 }).abs(); let ahead = wrap(sight.angle() - if s > 0.0 { 0.0 } else { PI }).abs();
                    // going home with the puck in front of him he skates backwards
                    m.back = !has && m.act != Act::Burst && if m.back { home < 1.18 && ahead < 1.97 } else { m.p.x * s < 0.0 && home < 0.4 && ahead < 1.18 && (m.v.len() < 0.3 || wrap(m.v.angle() - want).abs() < 1.18) };
                    let want = if m.back { want + PI } else { want }; let off = wrap(want - m.face); let pace = m.v.len(); let along_face = m.v.dot(V2::turned(m.face)) * if m.back { -1.0 } else { 1.0 };
                    let about = off.abs() > 2.65 || (m.act == Act::Stop && off.abs() > 1.9);
                    if about && along_face > pace * 0.38 && pace > 0.4 && slow > 0.9 { if m.act != Act::Stop { m.go(Act::Stop); if pace > 5.0 { self.told.push((Tell::Spray, pace, i)); } } brake = BRAKE; }
                    else {
                        let m = &mut self.men[i]; if m.act == Act::Stop { m.go(Act::Free); }
                        let rate = if pace < 1.6 && off.abs() > 1.0 { PIVOT } else { TURN * (1.0 - 0.5 * (pace / FAST).powi(2).min(1.0)) } * (0.85 + 0.2 * m.card.agile) * if slow < 0.3 { 0.3 } else { 1.0 };
                        m.face += off.clamp(-rate * TICK, rate * TICK); let left = wrap(want - m.face).abs();
                        // the push follows a turn an eighth of a circle at a time: that is what makes it glide out of bends
                        if left < 0.03 || wrap(m.face - m.drive).abs() >= FRAC_PI_4 - 0.01 { m.drive = m.face; }
                        if slow > 0.0 && !(pace < 1.6 && left > 0.9) {
                            let a = (13.4 + 9.8 * m.card.agile) * slow * if stick.len() > 0.75 { 1.0 } else { stick.len() / 0.75 }; let push = V2::turned(m.drive) * if m.back { -1.0 } else { 1.0 }; let n = m.v + push * (a * TICK); let top = m.top() * if m.back { 0.72 } else if m.act == Act::Shield { 0.66 } else { 1.0 };
                            if n.len() <= top || n.len() < pace { m.v = n; } else if pace <= top { m.v = n.unit() * top.min(n.len()); }
                            m.push = slow;
                        }
                    }
                }
            }
            Act::Block => { brake = if m.kind & 1 == 0 { 4.5 } else { 2.4 }; if m.kind & 1 == 0 && m.t < 40 { let a = wrap((puck - m.p).angle() - m.face); m.face = wrap(m.face + a.clamp(-0.03, 0.03)); } }
            Act::Dive => { brake = if m.t < 10 { 0.0 } else { 6.5 }; }
            Act::Down { .. } | Act::Heels | Act::Hurt { .. } => { brake = 5.0; }
            Act::Boards if m.limp => { brake = 5.0; }
            Act::Boards => { brake = 30.0; let (d, inw) = wall(m.p); if d > 0.60 { m.p += inw * -((d - 0.60) * 0.3); } let to = if m.kind & 2 == 0 { (-inw).angle() } else { inw.angle() }; m.face += wrap(to - m.face) * 0.35; }
            _ => { if m.act == Act::Reel { brake = 2.0; } }
        }
        if matches!(self.men[i].act, Act::Drag | Act::Reverse | Act::Wrap | Act::Tip | Act::Hip) { self.trick(i); }
        let m = &mut self.men[i]; let q = m.v.len(); if q > 0.0 { m.v = m.v * ((q - brake * TICK).max(0.0) / q); }
        m.v = m.v * (1.0 - FADE * (1.0 + 0.16 * ground) * TICK); m.p += m.v * TICK; if m.push == 0.0 { m.drive = m.face; } m.face = wrap(m.face); m.turning = mix(m.turning, wrap(m.face - old) / TICK, 0.25);
        if has { let t = m.turning; let own = m.card.hand(); if t.abs() > 1.6 { m.side = mix(m.side, -t.signum(), 0.16); } else if t.abs() < 0.5 && m.side * own < 0.2 { m.side = mix(m.side, own, 0.02); } } else { m.side = mix(m.side, m.card.hand(), 0.05); }
        // the puck goes to the side away from the nearest; right behind him if he shields it
        { let at = self.men[i].p; let team = self.men[i].team; let foe = if has { self.men.iter().filter(|o| o.team != team && o.role != 0 && o.standing()).map(|o| o.p - at).min_by(|a, b| a.len().total_cmp(&b.len())).filter(|d| d.len() < 4.0) } else { None }; let m = &mut self.men[i];
          let want = if m.act != Act::Shield || !has { 0.0 } else if let Some(d) = foe { let a = wrap((-d).angle() - m.face); let a = if a.abs() > 2.5 && a * m.screen < 0.0 { -a } else { a }; a.clamp(-1.9, 1.9) } else if m.screen.abs() > 0.3 { m.screen.signum() * 0.9 } else { m.card.hand() * 0.9 };
          m.screen += ((want - m.screen) * 0.22).clamp(-0.17, 0.17); if m.screen.abs() < 0.01 { m.screen = 0.0; }
          if let Some(d) = foe && m.act == Act::Free && d.len() < 2.4 { let q = wrap(d.angle() - m.face); if (0.25..2.2).contains(&q.abs()) { m.side = mix(m.side, q.signum(), 0.10); } } }
        let m = &mut self.men[i]; let quick = m.v.len(); let b = m.beat; if m.push > 0.0 { m.beat += (0.95 + 0.040 * quick) * TICK * if m.back { 0.8 } else { 1.0 }; } if (b * 2.0) as i64 != (m.beat * 2.0) as i64 && !m.back { self.told.push((Tell::Push, 1.0, i)); }
        let m = &mut self.men[i];
        let (over, next) = match m.act { Act::Shot => (if m.wobble { 40 } else { 22 }, Act::Free), Act::Hit(_) | Act::Recoil => (24, Act::Free), Act::Grab => (30, Act::Free), Act::Tug { .. } | Act::Held => (40, Act::Free), Act::Spin => (32, Act::Free), Act::Boards => (94, Act::Free), Act::Heels => (140, Act::Free), Act::Hurt { out: false } => (240, Act::Rise { back: true }), Act::Swat => (18, Act::Free), Act::Pass => (24, Act::Free), Act::Burst => (26, Act::Free), Act::Poke => (22, Act::Free), Act::Lift => (crate::battle::LIFT, Act::Free), Act::Hook => (30, Act::Free), Act::Reel => (24, Act::Free), Act::Down { back } => (DOWN, Act::Rise { back }), Act::Rise { .. } => (UP, Act::Free), Act::Flip => (26, Act::Free), Act::Joy => (crate::party::lasts(m.kind), Act::Free), Act::Drag => (DRAG, Act::Free), Act::Reverse => (REVERSE, Act::Free), Act::Leave => (LEAVE, Act::Free), Act::Saucer => (SAUCER, Act::Free), Act::Tuck => (TUCK, Act::Free), Act::Hip => (HIP, Act::Free), Act::Dive => (DIVE, Act::Rise { back: false }), Act::Block => if m.kind & 1 == 0 { (block_lasts(0), Act::Free) } else { (block_lasts(1), Act::Rise { back: false }) }, _ => (u16::MAX, Act::Free) };
        if m.t == 5 && m.act == Act::Flip && has { let d = V2::turned(m.face); let v = d * 9.0 + m.v * 0.5; let l = d.left(); self.puck.send(v3(v.x, 8.4, v.y), 9.0); self.puck.w += v3(l.x, 0.0, l.y) * 12.0; self.gone(i); self.say(Tell::Flip, 1.0, i); }
        let m = &mut self.men[i]; if m.t >= over { m.wobble = false; m.go(next); }
        // walls and goals
        let m = &mut self.men[i]; let (d, inw) = wall(m.p); let fat = 0.52; if d < fat { m.p += inw * (fat - d); let into = -m.v.dot(inw); if into > 0.0 { self.against(i, inw, into); } } let m = &mut self.men[i];
        for s in [-1.0f32, 1.0] { let c = self.cage[(s > 0.0) as usize]; if m.p.x * s < GOAL - 4.0 && !c.off { continue; } let mid = crate::cage::Cage::mid(s); let q = c.own(s, m.p) - mid; let e = v2(q.x / 1.02, q.y / 1.42); let l = e.len(); if l < 1.0 && l > 1e-4 { let to = mid + q * (1.0 / l); let n = c.rink(s, to + v2(q.x / 1.04, q.y / 2.0).unit()) - c.rink(s, to); let at = c.rink(s, to); let m = &mut self.men[i]; m.p = at; let into = (c.at(s, at) - m.v).dot(n); if into > 0.0 { m.v += n * into; self.crash(i, s, at, n, into); } break; } }
    }
    // ---------------------------------------------------------------- bodies
    pub(crate) fn meet(&mut self) {
        for i in 0..self.men.len() { for k in i + 1..self.men.len() {
            let (a, b) = (&self.men[i], &self.men[k]); let mates = a.team == b.team; let down = mates && self.party.is_some_and(|q| q.by == i || q.by == k) && (a.act == Act::Joy || b.act == Act::Joy) && a.standing() != b.standing(); if (!a.standing() || !b.standing()) && !down { continue; }
            if matches!((a.act, b.act), (Act::Scrum, Act::Scrum)) || a.act == Act::Lean && a.tie == Some(k) { continue; } let keeper = a.role == 0 || b.role == 0; let d = b.p - a.p; let l = d.len(); let wide = if down { 1.25 } else if self.party.is_some() && mates && (crate::party::close(a) || crate::party::close(b)) { 0.66 } else { 1.12 }; if l >= wide || l < 1e-4 { continue; }
            let n = d * (1.0 / l); let close = (a.v - b.v).dot(n); let (wa, wb) = (a.card.weight, b.card.weight); let foe = a.team != b.team; let w = wb / (wa + wb);
            // after an embrace they come apart, they are not thrown apart
            let off = if mates && self.pause > 0 { (wide - l).min(if down || a.kind == crate::party::K_BELLY || b.kind == crate::party::K_BELLY { 0.09 } else if wide - l > 0.20 { 0.10 } else if wide - l > 0.12 { 0.05 } else { 0.022 }) } else if self.party.is_some() { (wide - l).min(0.06) } else { wide - l }; self.men[i].p += n * (-off * w); self.men[k].p += n * (off * (1.0 - w)); if down { continue; } if foe && !keeper { let low = |m: &Skater| m.act == Act::Hip && m.wind == 0 && (2..24).contains(&m.t); if low(&self.men[i]) { self.hipped(i, k, n, close.max(0.0)); continue; } if low(&self.men[k]) { self.hipped(k, i, -n, close.max(0.0)); continue; } } if close <= 0.0 { continue; }
            self.clash(i, k, n, close);
        } }
        for m in self.men.iter_mut().filter(|m| !m.outside()) { let (d, inw) = wall(m.p); if d < 0.52 { m.p += inw * (0.52 - d); } } // nobody is squeezed through the boards
    }
    pub fn knock(&mut self, i: usize, dir: V2, hard: f32) {
        if self.holder == Some(i) { self.loose(i, dir * 3.0); }
        let m = &mut self.men[i]; let back = dir.dot(V2::turned(m.face)) < 0.0; m.blow = dir * hard; m.low = false; m.slid = false; m.v += dir * (hard * 0.25); m.go(Act::Down { back }); m.push = 0.0; self.how_he_falls(i, dir, hard); if i == self.you { self.aim = None; } self.say(Tell::Fall, hard, i);
    }
    pub fn loose(&mut self, i: usize, push: V2) { let v = self.men[i].v * 0.6 + push + v2(self.dice.both(), self.dice.both()) * 1.6; self.puck.send(v3(v.x, 0.0, v.y), 6.0 * self.dice.both()); self.gone(i); self.men[i].rest = 30; let (a, b) = (self.dice.next(), self.dice.next()); if a < 0.30 * self.puck.temper.wild { self.puck.hop(0.5 + 1.4 * b, 5.0 + 14.0 * b); } }
    // ---------------------------------------------------------------- the puck
    pub fn on_stick(&self, i: usize) -> V2 {
        let m = &self.men[i]; if let Some(q) = carry(m, m.side) { let f = V2::turned(m.face); return m.p + f * q.x + f.left() * q.y; }
        if m.act == Act::Wrap { let s = m.attack(); let e = if m.kind == 0 { 1.0 } else { -1.0 }; let near = ((GOAL + 0.9 - m.p.x * s) / 0.9).clamp(0.0, 1.0); let to = v2(s * (GOAL - 0.22), 1.12 * e) - m.p; let f = V2::turned(m.face); let a = f * 1.35 + f.left() * (0.25 * m.side); return m.p + a.mix(to.unit() * to.len().min(1.55), near); }
        let f = V2::turned(m.face + m.screen); let l = f.left(); let quick = (m.v.len() / 9.0).min(1.0); let k = (m.screen.abs() / 0.8).min(1.0); if k > 0.0 && m.act != Act::Wind { let sway = (m.beat * 2.0 * PI).sin() * 0.10 * quick; return m.p + f * mix(1.48 + 0.06 * quick, 1.16, k) + l * mix(0.30 * m.side, sway, k); }
        if m.act == Act::Wind { return m.p + f * 1.08 + l * (m.card.hand() * if m.hand { -0.42 } else { 0.46 }); }
        let sway = (m.beat * 2.0 * PI).sin() * 0.13 * quick; m.p + f * (1.48 + 0.06 * quick) + l * (0.30 * m.side + sway)
    }
    pub(crate) fn puck_moves(&mut self) {
        if let Some(i) = self.holder && self.men[i].role == 0 { self.puck.p = self.in_glove(i); self.puck.v = v3(0.0, 0.0, 0.0); self.puck.settle(0.3); return; }
        if let Some(i) = self.holder {
            // carried into the goalkeeper
            let at = self.puck.flat(); if let Some(k) = (0..self.men.len()).find(|k| self.men[*k].role == 0 && self.men[*k].team != self.men[i].team && ((self.men[*k].p - at).len() < 0.46 || crate::keeper::in_the_way(&self.men[*k], at))) { let out = (at - self.men[k].p).unit(); self.loose(i, out * 2.5); self.say(Tell::Save, 6.0, k); return; }
            let mut to = self.on_stick(i); let at = self.puck.flat(); { let p = self.men[i].p; if net_between(p, to) { let s = p.x.signum(); if p.y.abs() > 0.96 && p.x * s < GOAL + 1.3 { to.y = 1.0 * p.y.signum(); } else { to.x = s * (GOAL + 1.12); } } } let n = at.mix(to, 0.45) + self.men[i].v * (TICK * 0.55); let mut n = if (n - to).len() > 0.8 { to + (n - to).unit() * 0.8 } else { n };
            let (d, inw) = wall(n); if d < SIZE { n += inw * (SIZE - d); }
            // the net is in the way of a stick as well: from behind or from the side nothing gets in, and nothing comes out through it
            for s in [-1.0f32, 1.0] { let (x, z, x0, z0) = (n.x * s - GOAL, n.y, at.x * s - GOAL, at.y); let aside = if z0.abs() > 0.01 { z0.signum() } else { 1.0 };
                if x > 0.0 && x0 <= 0.0 && z.abs() < 0.97 { if self.men[i].p.x * s > GOAL - 0.25 { n.x = s * (GOAL - 0.02); } }
                else if (0.0..1.08).contains(&x) && z.abs() < 0.97 { if x0 <= 0.0 { } else if z0.abs() >= 0.96 { n.y = 0.98 * aside; } else { n.x = s * (GOAL + 1.09); } }
                else if x0 >= 1.0 && x < 1.08 && z.abs() < 0.97 { n = v2(s * (GOAL + 1.09), z); } }
            if (n - self.men[i].p).len() > 2.3 { self.loose(i, v2(0.0, 0.0)); return; }
            // carried over the line: that counts too
            for s in [-1.0f32, 1.0] { if (n.x * s) > GOAL && (at.x * s) <= GOAL && n.y.abs() < POST - 0.03 { self.puck.p = v3(n.x, 0.0, n.y); self.puck.v = v3(s * 2.0, 0.0, 0.0); self.puck.netted = s as i8; self.gone(i); self.goal(s as i8); return; } }
            let v = (n - at) * (1.0 / TICK); self.puck.p = v3(n.x, self.puck.p.y * 0.6, n.y); self.puck.v = v3(v.x, 0.0, v.y); let by = v.dot(V2::turned(self.men[i].face).left()) * 0.05; self.puck.carried(by);
        } else {
            let was = self.puck.p; let mut t = std::mem::take(&mut self.touch); let things = self.things(); let hit = self.puck.fly(TICK, &things, &mut t); if let Some(s) = hit { self.struck(s); } let scored = self.puck.netted; if scored != 0 && self.pause == 0 { self.puck.netted = 0; } for k in 0..self.men.len() { if self.men[k].role == 0 && self.holder.is_none() { crate::keeper::stop(self, k, was); } } let stopped = self.holder.is_some() || (self.puck.p.x.abs() < GOAL && scored != 0); if !stopped { self.puck.netted = scored; } else { t.retain(|q| !matches!(q.0, Touch::Goal(_))); } for (q, hard) in t.drain(..) { if let Touch::Goal(s) = q { self.goal(s); } else { if q == Touch::Glass { self.crack(hard); } self.told.push((Tell::Puck(q), hard, 0)); } } self.touch = t;
            // nothing happens any more: once more from the middle
            let far = self.men.iter().filter(|m| m.standing()).map(|m| (m.p - self.puck.flat()).len()).fold(99.0, f32::min); if self.puck.p.x.abs() > GOAL && self.puck.v.len() < 0.4 && far > 0.6 && self.pause == 0 { self.stuck += 1; } else { self.stuck = 0; } if self.stuck > 60 * 12 { self.pause = 1; self.spot = v2(0.0, 0.0); self.stuck = 0; }
        }
    }
    /// sticks, skates, legs and men near enough to be in its way in this step
    fn things(&self) -> Vec<Thing> {
        let mut o = vec![]; let at = self.puck.flat(); let pace = self.puck.pace(); let mate = |t: u8| t == self.men[self.last].team;
        for (k, m) in self.men.iter().enumerate() {
            if k == self.last && !(m.role == 0 && m.guard.past == self.shot + 1) || self.to == Some(k) || m.outside() || (m.p - at).len() > 3.2 { continue; } let down = !m.standing(); let quick = (pace - m.v).len();
            // a goalkeeper: what he stops is decided in keeper.rs; whatever is past his front after that still has to get by his pads and his body
            let past = m.role == 0 && (m.guard.past == self.shot + 1 || (at - m.p).dot(V2::turned(m.face)) < 0.24); if m.role == 0 && !past && m.rest == 0 { continue; }
            // a pass does not go through a mate either: he only gets his stick out of its way
            let lets = self.to.is_some() && mate(m.team) || m.rest > 0; if m.role != 0 && !lets && !down && m.takes() && quick < HARD { continue; }
            let f = V2::turned(m.face); let l = f.left(); let set = self.limbs.get(k).unwrap_or(stance()); let own = self.limbs.len() <= k && m.card.right;
            let to = |q: V3| { let x = if own { -q.x } else { q.x }; let p = m.p + l * x + f * q.z; v3(p.x, q.y, p.y) };
            for (kind, a, b, r, w) in set { if *kind == Touch::Blade && lets { continue; } let (kind, r) = if m.role == 0 && *kind == Touch::Leg && *r < 0.09 { (&Touch::Pad, &0.125) } else { (kind, r) }; let w = if self.limbs.len() <= k { m.v } else { m.v + l * w.x + f * w.z }; o.push(Thing { kind: *kind, a: to(*a), b: to(*b), r: *r, v: v3(w.x, 0.0, w.y), who: k }); }
        } o
    }
    /// it has run into somebody
    fn struck(&mut self, s: Struck) {
        let k = s.who; let was = s.was.len(); if self.men[k].role == 0 { crate::keeper::brushed(self, k, s); return; } let mate = self.men[k].team == self.men[self.last].team; self.men[k].rest = 10; self.shot += 1; self.to = None; self.quick = false;
        if mate { self.had(k); self.last = k; } else if self.law.iced { self.law.felt = true; } else { self.law.dump = None; }
        if s.kind == Touch::Trunk && self.puck.p.y > 0.6 && self.men[k].free() && self.men[k].standing() { self.men[k].go(Act::Swat); }
        self.say(match s.kind { Touch::Leg | Touch::Trunk => Tell::Block, q => Tell::Puck(q) }, if matches!(s.kind, Touch::Leg | Touch::Trunk) { was } else { s.hard }, k);
    }
    /// a quick one that he only just reaches: he gets the blade on it and it goes on another way
    fn tipped(&mut self, i: usize, near: f32) -> bool {
        let m = &self.men[i]; let v = self.puck.pace() - m.v; if self.to == Some(i) || m.act == Act::Poke || m.team == self.men[self.last].team || v.len() < 13.0 || near < 0.50 { return false; }
        if self.dice.next() > (0.34 - 0.22 * m.card.hands) * ((near - 0.50) / 0.35).min(1.0) * self.puck.temper.wild { return false; }
        let hard = v.len(); let (a, b) = (self.dice.both(), self.dice.next()); let a = a.signum() * (0.25 + 0.6 * a.abs()); let (s, c) = a.sin_cos(); let p = self.puck.pace() * (0.45 + 0.25 * b); self.puck.v = v3(p.x * c - p.y * s, 0.0, p.x * s + p.y * c); if b > 0.45 { self.puck.hop(0.4 + 1.8 * b, 14.0 * b); }
        self.struck(Struck { kind: Touch::Blade, who: i, hard: hard * 0.5, was: self.puck.v }); true
    }
    pub(crate) fn goal(&mut self, s: i8) {
        if self.pause > 0 || self.cage[(s > 0) as usize].off { return; } if self.time.duel.is_some() { self.say(Tell::Goal(s), -1.0, self.last); self.duel_shot(true); return; } self.spot = v2(0.0, 0.0); let t = if s as f32 * self.way(0) > 0.0 { 0 } else { 1 }; self.score[t] += 1; let more = self.let_out(t); self.log_goal(t, more); self.pause = 200; self.walk = 0; self.aim = None; self.say(Tell::Goal(s), t as f32, self.last);
        for m in self.men.iter_mut() { if m.team == t as u8 && m.standing() && m.role != 0 { m.go(Act::Joy); } }
        self.cheer(t); self.celebrate(t);
    }
    pub(crate) fn catch(&mut self, i: usize) {
        if self.men[i].armed > 0 && self.men[i].free() { // straight on into the goal
            self.had(i); self.holder = Some(i); let to = self.target(i); let from = self.puck.p; self.men[i].wind = 22; self.men[i].armed = 0; let f = v2(to.x, to.z) - self.men[i].p; self.men[i].face = f.angle(); let rough = self.puck.rough(); let whiff = self.has(crate::mind::HUMAN) && { let r = self.dice.next(); r < 0.62 - 0.50 * self.men[i].card.hands }; if whiff { let (y, k) = (to.z * 0.3 + 1.3 * self.dice.both(), 15.0 + 9.0 * self.dice.next()); self.let_fly(i, from, v3(to.x, 0.0, y), k); } else { self.let_fly(i, from, to, 31.0 * (1.0 - 0.25 * rough)); } self.quick = true; self.men[i].go(Act::Shot); self.say(Tell::Slap, 31.0, i); return;
        }
        // one that hops or stands on its edge is not tamed at the first touch every time
        let rough = self.puck.rough(); if rough > 0.15 && !self.law.iced && self.dice.next() < rough * (0.42 - 0.30 * self.men[i].card.hands) * if self.to == Some(i) { 0.6 } else { 1.0 } * self.puck.temper.wild {
            let v = self.men[i].v * 0.75 + self.puck.pace() * 0.12 + v2(self.dice.both(), self.dice.both()) * 1.4; let up = 0.9 * self.dice.next(); self.puck.v = v3(v.x, up, v.y); self.puck.flat = false; self.puck.w = self.puck.w * 0.5; self.puck.hop(up, 7.0); self.shot += 1; self.to = None; self.quick = false; self.men[i].rest = 9; self.say(Tell::Puck(Touch::Blade), 3.0, i); return;
        }
        self.had(i); self.holder = Some(i); self.to = None; self.last = i; self.men[i].back = false; self.men[i].fresh = 20; self.puck.v = v3(0.0, 0.0, 0.0); if self.men[i].act == Act::Stop { self.men[i].go(Act::Free); } self.say(Tell::Pick, 1.0, i); if self.men[i].team == 0 { self.take(i); }
    }
    fn sticks(&mut self) {
        if self.pause > 0 { return; } let at = self.puck.flat();
        if self.holder.is_none() {
            if self.puck.netted != 0 || self.puck.p.y > 1.0 { return; } let high = self.lofted == self.shot && self.puck.p.y > 0.11; let mut best = None; let mut near = f32::MAX;
            for (i, m) in self.men.iter().enumerate() {
                if !m.takes() || net_between(m.p, at) { continue; }
                let d = (at - reach(m)).len().min((at - m.p).len() * 0.8); let mine = self.to == Some(i); if high && !mine { continue; } let pace = (self.puck.pace() - m.v).len(); let r = if mine { 1.5 } else if m.act == Act::Poke { 1.45 } else if pace > HARD { continue } else { 1.05 }; if d < r && d < near { near = d; best = Some(i); }
            }
            if let Some(i) = best { if !self.tipped(i, near) { self.catch(i); } } return;
        }
        let h = self.holder.unwrap(); if self.men[h].role == 0 { return; } let (team, hands, calm) = (self.men[h].team, self.men[h].card.hands, self.men[h].fresh == 0); let firm = self.men[h].act == Act::Shield; let ht = self.men[h].t; let trick = match self.men[h].act { Act::Drag if (2..17).contains(&ht) => 0.10, Act::Drag => 1.6, Act::Reverse if (3..29).contains(&ht) => 0.12, Act::Reverse => 1.0, _ => 1.0 }; let still = trick * if firm { 0.7 } else { along(&[(1.5, 2.6), (5.0, 1.0)], self.men[h].v.len()) }; let hp = self.men[h].p; // one who only stands there is an easy target
        for i in 0..self.men.len() {
            let m = &self.men[i]; if m.team == team || m.role == 0 || !m.standing() || m.rest > 0 { continue; } let d = (at - reach(m)).len(); let body = (self.men[h].p - m.p).len(); let front = wrap((at - m.p).angle() - m.face).abs() < 1.2; let act = m.act; let t = m.t; let skill = m.card.hands; let still = still * { let w = at - m.p; let q = ((hp - m.p).dot(w) / w.dot(w).max(0.01)).clamp(0.0, 1.0); if (m.p + w * q - hp).len() < 0.42 { 0.10 } else { 1.0 } }; // not through his body
            match act {
                Act::Poke if (3..14).contains(&t) && d < 1.35 && front => { if self.dice.next() < (0.060 + 0.050 * (skill - hands)).max(0.02) * still * if calm { 1.0 } else { 0.3 } { let dir = (at - self.men[i].p).unit(); self.loose(h, dir * 3.5); self.men[i].rest = 0; self.say(Tell::Pick, 1.0, i); return; } }
                Act::Poke if t == 13 && body < 1.5 && front => { self.trip(i, h); if self.holder.is_none() { return; } }
                Act::Hook if body < 1.9 && front => { if t == 7 { self.foul(i, h, SLASHING, 0.16); } let m = &mut self.men[h]; m.v = m.v * (1.0 - 3.4 * TICK); if t > 6 && self.dice.next() < 0.012 { self.loose(h, v2(0.0, 0.0)); return; } if t > 6 && self.men[h].safe == 0 && self.dice.next() < 0.030 { self.tangle(i, h, true); return; } }
                Act::Grab if body < 1.45 && front && t > 5 && self.men[h].safe == 0 => { if self.dice.next() < 0.09 { self.tangle(i, h, false); return; } }
                Act::Free if calm && d < 0.62 && front && self.men[h].act != Act::Wind => { if self.dice.next() < (0.022 + 0.03 * (skill - hands)).max(0.006) * still { self.loose(h, v2(0.0, 0.0)); return; } }
                _ => {}
            }
        }
    }
    // ---------------------------------------------------------------- for the picture
    /// the one after the last is the referee
    pub fn man(&self, i: usize) -> &Skater { self.men.get(i).unwrap_or(&self.official) }
    pub fn place(&self, i: usize) -> (V2, f32) { let m = self.man(i); let k = self.left; (m.was.0.mix(m.p, k), m.was.1 + wrap(m.face - m.was.1) * k) }
    pub fn puck_at(&self) -> V3 { if (self.puck.p - self.puck_was).len() > 3.0 { self.puck.p } else { self.puck_was.mix(self.puck.p, self.left) } }
    pub fn quarter(a: f32) -> f32 { (a / FRAC_PI_4).round() * FRAC_PI_4 }
}
impl Skater { /// has his stick free for a loose puck
    pub fn takes(&self) -> bool { self.role != 0 && self.kit & 1 == 0 && self.rest == 0 && self.standing() && !matches!(self.act, Act::Wind | Act::Shot | Act::Pass | Act::Reel | Act::Joy | Act::Spin | Act::Held | Act::Tug { .. } | Act::Recoil | Act::Hit(_) | Act::Leave | Act::Saucer | Act::Block | Act::Hip | Act::Tip | Act::Tuck) }
    pub fn release(&self) -> u16 { if self.wind <= 5 { 4 } else if self.wind <= 11 { 11 } else { (2 * self.wind).saturating_sub(7).min(36) } } }
