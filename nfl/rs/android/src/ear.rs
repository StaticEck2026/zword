//! What is to be heard: turns what happens on the field and in the reports into sounds and into the mood of the stands.
use crate::{field::*, kick::{Mark, What}, read::Board, sound::{Cue, Fx}, ui::badge};
#[derive(Default)] pub struct Ear { say: Option<Say>, film: bool, held: f32, home: bool, text: String, still: f32, told: bool, quarter: usize, open: bool, tense: f32, kick: bool, begun: bool, early: bool, loose: bool, down: u32, togo: f32 }
impl Ear {
    /// one round. `text`: the report of the play, `kicked`: a kick's picture is played
    pub fn round(&mut self, f: &mut Field, facts: &Facts, board: Option<&Board>, text: &str, open: bool, kicked: bool, dt: f32) -> Vec<Cue> { let mut o = vec![]; let open = open && board.is_some(); if open != self.open { self.open = open; o.push(Cue::Open(open)) }
        let Some(b) = board else { if self.begun { *self = Ear::default(); o.push(Cue::Still); } f.heard.clear(); return o }; if !open { f.heard.clear(); return o }
        if !self.begun { self.begun = true; self.quarter = b.quarter(); o.push(Cue::Joy(0.75)) }
        // ---- a kick
        let marks = std::mem::take(&mut f.heard); if let Some(c) = &f.scene { self.kick = true; let s = if c.by_home { 1. } else { -1. }; let place = c.rep.place(); let worth = match c.rep.what { What::Goal => 0.8, What::Extra => 0.4, _ => 0.6 };
            for m in marks { match m { Mark::Set => {} Mark::Snap => o.extend([Cue::At(Fx::Hut, 0.5, 0.), Cue::At(Fx::Snap, 0.6, 0.1)]), Mark::Kick => { o.push(Cue::At(if place { Fx::Kick } else { Fx::Punt }, 0.9, 0.)); if matches!(c.rep.what, What::Off | What::Free | What::Squib) { o.push(Cue::Joy(0.22)) } }
                Mark::Drop => o.push(Cue::At(Fx::Ooh, 0.8, 0.1)), Mark::Bounce => o.push(Cue::At(Fx::Bounce, 0.5, 0.)), Mark::Catch => o.push(Cue::At(Fx::Catch, 0.8, 0.)), Mark::Hit => o.push(Cue::At(if c.t as i32 % 3 == 0 { Fx::Crash } else { Fx::Hit }, 0.85, 0.)), Mark::Whistle => o.push(Cue::At(Fx::Whistle, 0.55, 0.05)),
                Mark::Good => o.push(Cue::Joy(if c.rep.end == crate::kick::End::Score { -s } else { s * worth })), Mark::Miss => o.push(Cue::Joy(-s * worth * 0.8)), Mark::Block => o.extend([Cue::At(Fx::Crash, 0.9, 0.), Cue::Joy(-s * 0.7)]) } }
            // the whole ground looks up; a long run back gets them on their feet
            let run = c.gain().unwrap_or(0) as f32; let t = if place { if c.t < c.kick { 0.35 } else if c.t < c.end { 0.6 } else { 0. } } else { (0.12 + run / 45.).min(0.9) }; self.mood(&mut o, t); self.film = false; self.say = None; return o }
        // ---- a play that is seen
        let now = f.says().0; let again = f.again; if f.film { if !self.film { self.held = 0.; self.home = facts.home_ball; self.kick = false; self.down = b.down.parse().unwrap_or(0); self.togo = b.togo.parse().unwrap_or(10.); self.early = false } self.held += dt; if self.say != Some(now) { let soft = if again { 0.35 } else { 1. }; match now { Say::Snap | Say::Back if matches!(self.say, None | Some(Say::Line)) => o.extend([Cue::At(Fx::Hut, 0.55 * soft, 0.), Cue::At(Fx::Snap, 0.7 * soft, 0.12)]), Say::Run if matches!(self.say, Some(Say::Snap)) => o.push(Cue::At(Fx::Hit, 0.3 * soft, 0.)), Say::Catch => o.push(Cue::At(Fx::Catch, 0.85 * soft, 0.)), Say::Turned if !again && f.taken() => { self.early = true; o.extend([Cue::At(Fx::Ooh, 0.7, 0.), Cue::Joy(if self.home { -0.6 } else { 0.75 })]) } _ => {} } self.say = Some(now) }
            if !again { let g = f.gain().unwrap_or(0) as f32; let up = match now { Say::Throw | Say::Aimed => 0.45, Say::Catch | Say::Run => (0.15 + g.max(0.) / 28.).min(0.95), _ => 0.15 }; self.mood(&mut o, if self.home { up } else { up * 0.45 + self.noise(b) }) } }
        else if self.film { let soft = if again { 0.35 } else { 1. }; if self.held > 1. { if matches!(self.say, Some(Say::Throw | Say::Aimed)) { self.loose = !again } else { o.push(Cue::At(if self.held as i32 % 3 == 0 { Fx::Crash } else { Fx::Hit }, 0.9 * soft, 0.)) } o.push(Cue::At(Fx::Whistle, 0.5 * soft, 0.22)) } self.say = None }
        else { self.mood(&mut o, self.noise(b)) }
        self.film = f.film;
        // ---- the report
        if text.is_empty() { self.told = false; self.text.clear(); self.still = 0.; if !f.film && !kicked { self.home = facts.home_ball } } else if text != self.text { self.text = text.into(); self.still = 0. } else { self.still += dt }
        if !self.told && !self.text.is_empty() && self.still > 0.25 && !f.film { self.told = true; if std::mem::take(&mut self.loose) { if self.text.contains("ncomplete") { o.push(Cue::At(Fx::Bounce, 0.45, 0.)) } else { o.extend([Cue::At(Fx::Catch, 0.85, 0.), Cue::At(Fx::Hit, 0.8, 0.12)]) } } let j = self.verdict(); o.extend(j) }
        if b.quarter() != self.quarter { self.quarter = b.quarter(); o.extend([Cue::At(Fx::Long, 0.6, 0.), Cue::At(Fx::Horn, 0.6, 0.5)]) }
        o }
    fn mood(&mut self, o: &mut Vec<Cue>, t: f32) { if (t - self.tense).abs() > 0.04 || t == 0. && self.tense > 0. { self.tense = t; o.push(Cue::Tense(t)) } }
    /// the visitors are to hear nothing of their signals when it matters
    fn noise(&self, b: &Board) -> f32 { if self.home { 0. } else { match &b.down[..] { "3" => 0.35, "4" => 0.5, _ => 0. } } }
    /// how the stands take what the report says
    fn verdict(&mut self) -> Vec<Cue> { let t = &self.text; let s = if self.home { 1. } else { -1. }; if t.contains("enalty") || t.contains("enalties") { let own = t.contains("Holding") && !t.contains("Defensive") || t.contains("Offensive"); let other = t.contains("Defensive") || t.contains("Pass Interference") && !own; let mut o = vec![Cue::At(Fx::Whistle, 0.6, 0.)]; if own && self.home || other && !self.home { o.push(Cue::Boo(0.8)) } else if own || other { o.push(Cue::Joy(0.3)) } return o }
        let (k, _) = badge(t); let n: f32 = k.parse().unwrap_or(0.); let late = self.down >= 3; let j = match &k[..] { "KICK" => return vec![], "GOOD" | "MISS" | "BLOCK" if self.kick => return vec![], "GOOD" => 0.7, "MISS" | "BLOCK" => -0.7, "TD" => if t.contains("ntercept") || t.contains("umble") { -1. } else { 1. }, "SAF" => -0.9, "INT" => if self.early { -0.35 } else { -0.9 }, "FUM" => if t.contains("Turnover") { -0.85 } else { -0.3 }, "INC" => if late { -0.4 } else { -0.16 }, _ if t.contains("Sack") => -0.65, _ => { let first = n >= self.togo && self.togo > 0.; if n >= 20. { 0.85 } else if n >= 10. { 0.6 } else if first { if late { 0.6 } else { 0.4 } } else if late { -0.45 } else if n >= 4. { 0.16 } else if n > 0. { 0.05 } else { -0.2 + n * 0.05 } } };
        // what is good for the visitors is taken quietly
        let j = (j * s).clamp(-1., 1.); let j = if !self.home && j < 0. && k != "TD" { j * 0.65 } else { j }; if j > 0.04 || j < -0.3 { vec![Cue::Joy(j)] } else { vec![] } }
}

#[cfg(test)] mod tests { use super::*;
    fn say(home: bool, down: &str, togo: &str, t: &str) -> f32 { let mut e = Ear::default(); let mut f = Field::new(); let facts = Facts { home_ball: home, ..Default::default() }; let mut b = Board::default(); b.down = down.into(); b.togo = togo.into(); let mut all = e.round(&mut f, &facts, Some(&b), "", true, false, 0.1); assert!(all.contains(&Cue::Open(true))); all.clear(); f.film = true; e.round(&mut f, &facts, Some(&b), "", true, false, 0.1); f.film = false; for _ in 0..8 { all.extend(e.round(&mut f, &facts, Some(&b), t, true, false, 0.1)) } let l: Vec<f32> = all.iter().filter_map(|c| match c { Cue::Joy(j) => Some(*j), Cue::Boo(g) => Some(-10. * g), _ => None }).collect(); assert!(l.len() < 2, "{t}: {l:?}"); l.first().copied().unwrap_or(0.) }
    /// the home crowd is glad of the right things, once for each play
    #[test] fn stands_take_sides() { let td = "Run... Gained 12 yards. Touchdown! Carried by #1, RB A B."; assert!(say(true, "1", "10", td) > 0.9 && say(false, "1", "10", td) < -0.9); let int = "Pass... Interception! Intercepted by #1, DB A B."; assert!(say(true, "1", "10", int) < -0.5 && say(false, "1", "10", int) > 0.5);
        let sack = "Pass... Sack! Lost 7 yards."; assert!(say(true, "2", "8", sack) < -0.4 && say(false, "2", "8", sack) > 0.4); let stop = "Run... Gained 1 yard. Carried by #1, RB A B."; assert!(say(false, "3", "4", stop) > 0.3 && say(false, "1", "10", stop).abs() < 0.1); assert!(say(true, "3", "4", "Pass... Gained 6 yards. First down.") > say(true, "1", "10", "Pass... Gained 6 yards."));
        assert!(say(true, "1", "10", "Penalty, Holding, 10 yards.") < -5. && say(false, "1", "10", "Penalty, Holding, 10 yards.") > 0.); assert_eq!(say(true, "4", "9", "Punt... 40 yards. Touchback."), 0.) }
}
