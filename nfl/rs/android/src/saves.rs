//! Saved games: one list of all of them whatever squads they were played with, and the way into and out of the game's own windows for them.
use super::*;

/// a saved game. `n`: the number the game knows it by; clubs and points: at home, visiting; `age`: seconds since it was saved
#[derive(Clone, Debug, PartialEq, Default)] pub struct Kept { pub set: usize, pub n: u32, pub home: String, pub away: String, pub score: [i32; 2], pub quarter: usize, pub clock: String, pub age: u64 }
impl Kept { pub fn read(set: usize, n: u32, t: &str, age: u64) -> Option<Kept> { let l: Vec<&str> = t.lines().map(|l| l.trim()).collect();
    // coach, side of the keyboard, short name, whole name
    let name = |i: usize| -> Option<String> { let w: Vec<&str> = l.get(i)?.split_whitespace().skip(2).collect(); if w.len() < 2 { return None } Some(w[1..].join(" ")) }; let at = |s: &str| l.iter().position(|l| l.starts_with(s)); let mut q = l.get(at("Quarter and time")? + 1)?.split_whitespace(); let quarter = q.next()?.parse().ok()?; let clock = q.next()?.to_string();
    // the points of four quarters, of extra time, then the time outs left; the visitors come first
    let i = at("Visitor/Home score")?; let sum = |i: usize| -> Option<i32> { let v: Vec<i32> = l.get(i)?.split_whitespace().filter_map(|w| w.parse().ok()).collect(); if v.len() < 2 { None } else { Some(v[..v.len() - 1].iter().sum()) } }; Some(Kept { set, n, home: name(1)?, away: name(2)?, score: [sum(i + 2)?, sum(i + 1)?], quarter, clock, age }) }
    fn when(&self) -> String { let m = self.age / 60; let s = |n: u64, w: &str| format!("{n} {w}{} ago", if n == 1 { "" } else { "s" }); match m { 0..=1 => "just now".into(), 2..=59 => s(m, "minute"), 60..=1439 => s(m / 60, "hour"), _ => s(m / 1440, "day") } }
    fn stands(&self) -> String { format!("{}, {}", match self.quarter { 1 => "1st quarter", 2 => "2nd quarter", 3 => "3rd quarter", 4 => "4th quarter", _ => "Overtime" }, self.clock) } }

const ROWS: usize = 7;
/// what the app does in the game's own windows for saved games
#[derive(Clone, Copy, Debug, PartialEq, Default)] pub enum Store { #[default] Idle, /** this one is to be opened; wait, tries left */ Open(u32, f32, u32), /** it has been chosen and is being read */ Opening(f32) }

impl Ui {
    pub(super) fn saves_id(&mut self, id: u32) { match id { 390 => { self.page = Page::Saves(0); self.sel = 0 } 391 => if let Page::Saves(p) = self.page { if (p + 1) * ROWS * 2 < self.saved.len() { self.page = Page::Saves(p + 1); self.sel = 0 } }, 392 => if let Page::Saves(p) = self.page { self.page = Page::Saves(p.saturating_sub(1)); self.sel = 0 },
        _ => if let Some(k) = self.saved.get(id as usize - 400).cloned() { if self.opt.set != k.set { self.opt.set = k.set; self.cmd.push(Cmd::Save) } self.start(" /r"); self.store = Store::Open(k.n, 0., 30); self.named = Some([k.home, k.away]) } } }
    /// opens the saved game that was asked for, brings the coaches straight back to their plays, and saves as soon as the game allows it
    pub(super) fn stores(&mut self, shot: &Shot, dt: f32) { if !shot.text { return } let rows: Vec<String> = (0..25).map(|r| row(&shot.chars, r)).collect();
        match self.store { Store::Open(n, w, left) => if self.seen.arrows == Arrows::Saves { let w = w - dt; self.store = Store::Open(n, w, left); if w <= 0. { let now = rows.iter().find_map(|l| l.split("restore game").nth(1).and_then(|s| s.split(|c: char| !c.is_ascii_digit()).find(|s| !s.is_empty()).and_then(|s| s.parse::<u32>().ok()))); if now == Some(n) { self.say(&ENTER); self.store = Store::Opening(8.) } else if left == 0 { self.store = Store::Idle } else { self.say(&DOWN); self.store = Store::Open(n, 0.3, left - 1) } } } else if self.board.is_some() { self.store = Store::Idle },
            Store::Opening(w) => self.store = if self.board.is_some() || w <= 0. { Store::Idle } else { Store::Opening(w - dt) }, _ => {} }
        let lists = self.seen.groups.iter().any(|g| matches!(g.kind, Kind::Plays | Kind::Groups));
        if self.view.toast.contains("Game restored") && self.rejoin.is_none() { self.rejoin = Some(0.1) }
        if let Some(w) = self.rejoin { if lists { self.rejoin = None } else { let w = w - dt; self.rejoin = Some(w); if w <= 0. { let l: Vec<Do> = self.seen.groups.iter().flat_map(|g| &g.items).filter(|i| i.label == "Start game").map(|i| i.act.clone()).collect(); if !l.is_empty() { self.rejoin = Some(0.6) } for a in l { self.say(&a) } } } }
        if let Some(w) = self.saving { if rows.iter().any(|l| l.contains("SAVE GAME") || l.contains("Can't save")) { self.saving = None; return } let w = (w - dt).max(0.); let may = lists || !self.human.contains(&true); self.saving = Some(if w <= 0. && may { self.say(&alt('s')); 0.4 } else { w }) } }
    /// the game is reading a saved game which the players have chosen already
    pub(super) fn opening(&self) -> bool { self.store != Store::Idle }

    pub(super) fn saves_page(&self, d: &mut Draw, hot: &mut Vec<Hot>, p: usize) { let g = 14.; let n = self.saved.len(); d.text(g + 10., 134., F::Head, 34., c(INK), "Saved games", 0.); d.text(d.w - g - 6., 132., F::Slim, 23., c(DIM), if n == 0 { "none yet" } else { "tap one to go on with it" }, 1.); let w = (d.w - 3. * g) / 2.; let h = (892. - 156.) / ROWS as f32;
        for (i, k) in self.saved.iter().enumerate().skip(p * ROWS * 2).take(ROWS * 2) { let j = i - p * ROWS * 2; let q = r(g + (j % 2) as f32 * (w + g), 156. + (j / 2) as f32 * h, w, h - 10.); let on = self.marked(hot.len()); let two = [self.club(&k.home), self.club(&k.away)]; d.fill(q, 5., if on { c(0xf3f5f9) } else { c(PANEL) }); d.fill(r(q.x, q.y, 7., q.h), 0., c(two[0].col)); let (hi, lo) = if on { (c(0x151a22), c(0x4a5365)) } else { (c(INK), c(DIM)) }; let m = q.mid().1; self.crest(d, q.x + 54., m, 34., &two[0]); self.crest(d, q.x + 130., m, 34., &two[1]);
            let right = 178.; let z = d.fit(F::Head, 28., &format!("{} – {}", k.home, k.away), q.w - 184. - right); d.text(q.x + 184., m - 6., F::Head, z, hi, &format!("{} – {}", k.home, k.away), 0.); let s = format!("{} · {} · {}", k.stands(), if k.set == 2 { "all-time greats".into() } else { format!("squads of {}", SETS[k.set].1) }, k.when()); let z = d.fit(F::Text, 20., &s, q.w - 184. - right); d.text(q.x + 184., m + 26., F::Text, z, lo, &s, 0.); d.text(q.right() - 90., m + 13., F::Head, 38., hi, &format!("{} – {}", k.score[0], k.score[1]), 0.5);
            hot.push(Hot { r: q, label: format!("Saved {}", i + 1), act: Do::App(400 + i as u32), tool: false }) }
        let k = self.clubs.get(self.opt.home).map(|c| c.col).unwrap_or(0x3060e0); if n > ROWS * 2 { self.pick(d, hot, r(g, 908., 160., 78.), "▲", Do::App(392), Tone::Plain); self.pick(d, hot, r(g + 174., 908., 160., 78.), "▼", Do::App(391), Tone::Plain) } self.pick(d, hot, r(d.w - g - 280., 908., 280., 78.), "DONE", Do::App(28), Tone::Main(k)) }
}

#[cfg(test)] mod tests { use super::*;
    #[test] fn a_saved_game() { let t = "Coach, Keypad, Team (Home and Visitor); Coin toss results\r\n1 1 Reds  Upper Town Reds\r\n2 -1 Blues Lower Town Blues\r\n2 1\r\nQuarter and time\r\n3 4:07\r\nVisitor/Home score by periods & timeouts remaining\r\n7  0  3  0  0  2\r\n0  14  0  0  0  3\r\n"; let k = Kept::read(1, 4, t, 7300).unwrap();
        assert_eq!((&k.home[..], &k.away[..], k.score, k.stands(), k.when()), ("Upper Town Reds", "Lower Town Blues", [14, 10], "3rd quarter, 4:07".to_string(), "2 hours ago".to_string())); assert!(Kept::read(0, 1, "", 0).is_none() && Kept::read(0, 1, &t[..90], 0).is_none()) }
}
