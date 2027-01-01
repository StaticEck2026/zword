//! The new way of thinking, for the picture side: what is switched on, who leans on whom, how tired they are.
use super::*;
use rink_core::mind;
#[godot_api(secondary)]
impl Rules {
    /// which of the ten parts of the new way of thinking are on, one bit each; 0: the classic game
    #[func] fn think_with(&mut self, bits: i64) { self.g.think_with(bits as u16); }
    #[func] fn wits(&self) -> i64 { self.g.wits as i64 }
    #[func] fn wit_names(&self) -> PackedStringArray { mind::NAMES.iter().map(|n| GString::from(*n)).collect() }
    /// for pictures
    #[func] fn pin(&mut self, a: i64, b: i64) { self.g.draw = 0; self.g.pause = 0; self.g.pin(a as usize, b as usize); }
    #[func] fn tie(&mut self, defender: i64, attacker: i64) { self.g.draw = 0; self.g.lean_on(defender as usize, attacker as usize); }
    #[func] fn raise(&mut self, who: i64, on: i64) { self.g.raise(who as usize, on as usize); }
    /// two at the boards: who, who, how far it is won for the first (-1 to 1), how long already; empty if there is none
    #[func] fn scrum(&self) -> PackedFloat32Array { self.g.scrum.map_or(PackedFloat32Array::new(), |q| [q.a as f32, q.b as f32, q.pull, q.t as f32].into_iter().collect()) }
    #[func] fn legs(&self, i: i64) -> f64 { self.g.man(i as usize).legs as f64 }
    #[func] fn look_on_now(&self) -> bool { self.g.watch }
    /// what kind of player he is, as he stands on the ice and on the team sheet
    #[func] fn type_of(&self, i: i64) -> GString { let m = self.g.man(i as usize); if m.team > 1 { return GString::new(); } GString::from(mind::Kind::of(m.own, &roster::player(m.team, m.own, m.line).is).name(m.own)) }
    #[func] fn type_on(&self, team: i64, place: i64, line: i64) -> GString { GString::from(mind::Kind::of(place as u8, &roster::player(team as u8, place as u8, line as u8).is).name(place as u8)) }
    /// what a team is doing, for debug mode
    #[func] fn plan(&self, t: i64) -> GString { if self.g.wits == 0 { return GString::from("CLASSIC"); } let p = &self.g.plans[t as usize]; GString::from(&format!("{:?}  {}  {}", p.phase, p.shape.name(), if p.push > 0.3 { "PRESSING" } else if p.push < -0.3 { "SITTING BACK" } else { "" })) }
    /// a skater in the goalkeeper's place: the goalkeeper is on the bench
    #[func] fn sixth(&self, i: i64) -> bool { self.g.man(i as usize).extra }
    #[func] fn pulled(&self, t: i64) -> bool { self.g.plans[t as usize].pulled == 2 }
    /// while a sixth skater is out, the goalkeeper sits in that man's place
    #[func] fn keeper_sits(&self, k: i64) -> bool { let m = &self.bench[k as usize].0; self.g.full && m.own == 4 && self.g.men.iter().any(|o| o.team == m.team && o.extra) }
    /// he could get under the other's stick now
    #[func] fn can_lift(&self) -> bool { self.g.can_lift(self.g.you) }
}
