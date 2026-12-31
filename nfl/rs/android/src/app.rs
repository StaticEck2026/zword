//! Holds the pieces together: what the players do goes to the surface, its orders to the game, the pictures to the window.
use crate::{crew::{self, Crew}, game::*, season::Season, gles::Gles, ui::*}; use std::{path::PathBuf, sync::{atomic::{AtomicI32, Ordering::Relaxed}, Mutex}};
pub static SPEAKER: Mutex<Option<Speaker>> = Mutex::new(None);
/// loudness in percent
pub static LOUD: AtomicI32 = AtomicI32::new(60);
/// the same of the old speaker
pub static BEEP: AtomicI32 = AtomicI32::new(0);
pub static STADIUM: Mutex<Option<crate::sound::Stadium>> = Mutex::new(None);
/// fills one piece of what goes to the loudspeakers
pub fn mix(o: &mut [i16], rate: u32) { if let Some(s) = SPEAKER.lock().unwrap().as_mut() { s.mix(o, rate, BEEP.load(Relaxed) as f32 / 100.) } if let Some(s) = STADIUM.lock().unwrap().as_mut() { s.mix(o, rate, LOUD.load(Relaxed) as f32 / 100.) } }
pub struct App { pub ui: Ui, pub shot: Shot, pub game: Option<Game>, pack: Pack, crew: Option<Crew>, root: PathBuf, set: &'static str, pub time: fn() -> (u32, u32, u32, u32), pub why: Option<String> }
impl App {
    pub fn new(pack: Pack, root: PathBuf, time: fn() -> (u32, u32, u32, u32)) -> App { let _ = std::fs::create_dir_all(&root); let o = Opt::read(&std::fs::read_to_string(root.join("options.txt")).unwrap_or_default()); LOUD.store(o.loud as i32 * 10, Relaxed); BEEP.store(o.beep as i32 * 10, Relaxed); STADIUM.lock().unwrap().get_or_insert_with(crate::sound::Stadium::new); SPEAKER.lock().unwrap().get_or_insert_default(); let mut a = App { ui: Ui::new(o), shot: Shot::new(), game: None, pack, crew: None, root, set: "", time, why: None }; a.ui.book = crate::book::Book::new(&String::from_utf8_lossy(a.pack.get("MAP/BOOK"))); a.count(); a.slots(); a }
    fn count(&mut self) { let s = SETS[self.ui.opt.set].0; if self.set != s { self.set = s; self.ui.clubs = self.pack.squads(s) } self.ui.saves = saves(&self.root.join(SETS[self.ui.opt.set].0)) }
    // ---- careers: each has a folder with its file, the reports of its games and the game's own files
    fn home(&self) -> PathBuf { self.root.join(format!("career{}", self.ui.off.slot + 1)) }
    fn slots(&mut self) { self.ui.off.slots = (0..3).map(|i| { let s = Season::read(&std::fs::read_to_string(self.root.join(format!("career{}/career.txt", i + 1))).ok()?)?; let c = s.own.iter().position(|b| *b).unwrap_or(0); let r = s.rows(); let n = s.own.iter().filter(|b| **b).count(); Some((c, s.full(c).to_string(), format!("{}, {}{}{}", s.year, if s.stage == crate::season::Stage::Play { s.week_name(s.week).to_lowercase() } else { "after the season".into() }, if r[c].played() > 0 { format!(", {}", r[c].wlt()) } else { String::new() }, if n > 1 { format!(", {n} clubs") } else { String::new() }))) }).collect() }
    fn keep(&mut self) { let Some(s) = &self.ui.season else { return }; let d = self.home(); let r = std::fs::create_dir_all(&d).and_then(|_| std::fs::write(d.join("career.new"), s.write())).and_then(|_| std::fs::rename(d.join("career.new"), d.join("career.txt"))); if let Err(e) = r { self.why = Some(format!("The career could not be saved: {e}")) } self.slots() }
    fn report(&self, gi: usize) -> PathBuf { self.home().join(format!("box/{}-{gi}.txt", self.ui.season.as_ref().map(|s| s.year).unwrap_or(0))) }
    fn note(&self, gi: usize, t: &str) { let p = self.report(gi); let _ = p.parent().map(std::fs::create_dir_all); let _ = std::fs::write(p, t); }
    /// matches saved half way
    fn halves(&self, away: bool) { if let Ok(d) = std::fs::read_dir(self.home().join("own")) { for e in d.flatten() { let n = e.file_name().to_string_lossy().to_uppercase(); if n == "WHICH.TXT" || n.starts_with("GAME.") && n[5..].parse::<u32>().is_ok() { if away { let _ = std::fs::remove_file(e.path()); } } } } }
    fn half(&mut self) { let d = self.home().join("own"); self.ui.off.halves = saves(&d); self.ui.off.saved = self.ui.season.as_ref().and_then(|s| { let t = std::fs::read_to_string(d.join("which.txt")).ok()?; let (y, g) = t.trim().split_once(' ')?; let g: usize = g.parse().ok()?; if saves(&d) > 0 && y.parse() == Ok(s.year) && s.games.get(g).is_some_and(|g| !g.done) { Some(g) } else { None } }) }
    fn career(&mut self, j: Job) { match j {
        Job::Keep => self.keep(), Job::Halt => self.crew = None, Job::Open(n) => { self.crew = None; self.ui.off.slot = n; let s = std::fs::read_to_string(self.home().join("career.txt")).ok().and_then(|t| Season::read(&t)); if s.is_none() { self.why = Some("This career could not be read.".into()) } self.ui.opened(s); self.half() }
        Job::Drop(n) => { let d = self.root.join(format!("career{}", n + 1)); let _ = std::fs::remove_dir_all(d); self.slots() }
        Job::Report(gi) => self.ui.off.text = std::fs::read_to_string(self.report(gi)).unwrap_or_default(),
        Job::Games(l) => { let Some(s) = &self.ui.season else { return }; let p = l.iter().map(|i| (*i, s.call(s.games[*i].home).to_string(), s.call(s.games[*i].away).to_string())).collect(); let o = self.ui.opt.clone(); let now = (self.time)(); match Crew::start(&self.pack, &self.home(), &self.pack.career(s), &|t| o.tune(t), p, s.year, now.3.wrapping_add(now.2 * 86400).wrapping_add(s.week as u32 * 7)) { Ok(k) => self.crew = Some(k), Err(e) => { self.ui.off.running = None; self.why = Some(format!("The other games could not begin: {e}")) } } }
        Job::Meet(gi, a) => { let Some(s) = &self.ui.season else { return }; let year = s.year; let d = self.home().join("own"); let o = self.ui.opt.clone(); let again = a.contains(" /r"); let teams = self.pack.career(s); if !again { self.halves(true) } match self.pack.place(&d, &teams, &|t| o.tune(t)) { Ok(()) => { let _ = std::fs::write(d.join("which.txt"), format!("{year} {gi}")); self.shot = Shot::new(); self.game = Some(Game::start(d, &a, (self.time)(), 1.)); self.voice() } Err(e) => self.why = Some(format!("The game's files could not be written: {e}")) } } } }
    /// what the games out of sight have brought
    fn crew(&mut self) { let Some(k) = &self.crew else { return }; let left = k.left(); let l = k.take(); self.ui.off.running = Some((k.all - left, k.all)); for (gi, t) in l { if self.ui.report_of(gi, t.as_deref()) { self.note(gi, t.as_deref().unwrap_or("")) } } if left == 0 { self.crew = None; self.ui.all_in() } }
    /// After the last whistle the program writes its report and then goes straight on to a new match, back at the coaches and the coin.
    fn whistle(&self) -> bool { let Some(g) = &self.game else { return false }; if self.ui.weekly() || !self.shot.text || self.shot.chars.len() != 4000 { return false } let rows: Vec<String> = self.shot.chars.chunks(160).map(|r| r.iter().step_by(2).map(|c| *c as char).collect()).collect(); let has = |s: &str| rows.iter().any(|r| r.contains(s)); (has("Coach:") && has("Keypad:") || has("Loading the team")) && crew::sheet(&g.dir).is_some_and(|t| t.contains("At-Cm")) }
    fn over(&mut self, r: Option<String>) { self.voice(); self.shot = Shot::new(); if self.ui.off.mine.is_some() { let t = r.clone().unwrap_or_default(); self.ui.ended(None); if let Some(gi) = self.ui.met(r.as_deref()) { self.note(gi, &t); self.record(gi); self.halves(true) } self.half() } else { self.ui.ended(r) } self.count() }
    // ---- what is known about the plays
    fn plays(&self, gi: usize) -> PathBuf { self.home().join(format!("plays/{}-{gi}.txt", self.ui.season.as_ref().map(|s| s.year).unwrap_or(0))) }
    /// the plays of one's own match go to those of the league; what is older than last year is thrown away
    fn record(&self, gi: usize) { let d = self.home(); let t = plays(&d.join("own")); let p = self.plays(gi); let _ = p.parent().map(std::fs::create_dir_all); let l = crate::scout::matches(&t); let Some(m) = l.last() else { return }; let mark = format!("======== {} vs {} ========", m.two[0], m.two[1]);
        // a match taken up again has several beginnings
        let mut from = t.rfind(&mark).unwrap_or(0); while !t[from..].lines().find(|l| l.starts_with("--- ")).is_some_and(|l| l.contains("| Q1 15:00")) { let Some(i) = t[..from].rfind("======== ").and_then(|i| t[..i].rfind("======== ")) else { break }; if !t[i..].starts_with(&mark) { break } from = i } let _ = std::fs::write(p, &t[from..]); for f in ["PLAYB.LOG", "SEEN.LOG"] { let _ = std::fs::remove_file(d.join("own").join(f)); }
        let year = self.ui.season.as_ref().map(|s| s.year).unwrap_or(0); if let Ok(l) = std::fs::read_dir(d.join("plays")) { for e in l.flatten() { if e.file_name().to_string_lossy().split('-').next().and_then(|y| y.parse::<i32>().ok()).is_some_and(|y| y < year - 1) { let _ = std::fs::remove_file(e.path()); } } } }
    fn scout(&mut self, a: Ask) { use crate::scout::matches; let club = |ui: &Ui, n: &str| ui.clubs.iter().position(|c| c.short == n); let folder = self.root.join(SETS[self.ui.opt.set].0);
        // all matches of these clubs in this season
        let league = |v: &[usize]| -> Vec<crate::scout::Match> { let Some(s) = &self.ui.season else { return vec![] }; let mut l: Vec<(usize, usize)> = (0..s.games.len()).filter(|i| s.games[*i].done && v.iter().any(|c| s.games[*i].has(*c))).map(|i| (s.games[i].week, i)).collect(); l.sort(); l.into_iter().filter_map(|(_, i)| std::fs::read(self.plays(i)).ok()).flat_map(|b| matches(&String::from_utf8_lossy(&b))).collect() };
        let (two, now, all) = match a {
            Ask::Now => { let Some(g) = &self.game else { return }; let l = matches(&plays(&g.dir)); let b = self.ui.playing(); let now = l.last().filter(|m| b.iter().all(|c| m.two.contains(c))).cloned(); let two = [club(&self.ui, &b[0]).unwrap_or(0), club(&self.ui, &b[1]).unwrap_or(1)]; let mut all = if self.ui.off.mine.is_some() { league(&two) } else { let mut l = l; if now.is_some() { l.pop(); } l }; all.extend(now.clone()); (two, Some(now.unwrap_or_default()), all) }
            Ask::Pair(h, v) => ([h, v], None, league(&[h, v])),
            Ask::Past(gi) => { let Some(g) = self.ui.season.as_ref().and_then(|s| s.games.get(gi)) else { return }; let two = [g.home, g.away]; let now = matches(&String::from_utf8_lossy(&std::fs::read(self.plays(gi)).unwrap_or_default())).pop(); (two, Some(now.unwrap_or_default()), league(&two)) }
            Ask::Last => { let l = matches(&plays(&folder)); let Some(m) = l.last().cloned() else { self.ui.found([self.ui.opt.home, self.ui.opt.away], None, vec![]); return }; ([club(&self.ui, &m.two[0]).unwrap_or(0), club(&self.ui, &m.two[1]).unwrap_or(1)], Some(m), l) }
            Ask::Club(k) => ([k, k], None, matches(&plays(&folder))) }; self.ui.found(two, now, all) }
    /// one round; false when the players leave the app
    pub fn round(&mut self, dt: f32) -> bool {
        if let Some(g) = &self.game { g.look(&mut self.shot); g.haste(self.ui.haste || self.ui.rush(), self.ui.dull());
            if g.fate.ended.load(Relaxed) { let why = g.fate.why.lock().unwrap().take(); if why.is_some() { self.why = why } let r = crew::sheet(&g.dir); self.game = None; self.over(r) } }
        if self.whistle() { if let Some(g) = self.game.take() { g.rest(false); g.stop(); let r = crew::sheet(&g.dir); self.over(r) } }
        self.crew();
        self.ui.step(&self.shot, dt); if !self.ui.spots.is_empty() { if let Some(g) = &self.game { note_spots(&g.dir, &std::mem::take(&mut self.ui.spots)) } }
        if !self.ui.cues.is_empty() { if let Some(s) = STADIUM.lock().unwrap().as_mut() { for c in &self.ui.cues { s.tell(*c) } } #[cfg(feature = "desk")] if std::env::var("EARS").is_ok() { for c in &self.ui.cues { println!("EAR {:7.2} {c:?}", self.ui.clock()) } } self.ui.cues.clear() }
        for c in std::mem::take(&mut self.ui.cmd) { match c {
            Cmd::Start(a) => { #[cfg(feature = "desk")] let a = a + &std::env::var("ARGS").unwrap_or_default(); let o = self.ui.opt.clone(); let now = (self.time)(); match self.pack.install(&self.root, SETS[o.set].0, &|s| o.tune(s)) { Ok(d) => { if self.ui.weekly() { self.pack.week(&d, now.3 ^ now.2 << 20) } self.shot = Shot::new(); self.game = Some(Game::start(d, &a, now, if self.ui.weekly() { 60. } else { 1. })); self.voice() } Err(e) => self.why = Some(format!("The game's files could not be written: {e}")) } }
            Cmd::Stop => { if let Some(g) = self.game.take() { g.rest(false); g.stop() } self.voice(); self.shot = Shot::new(); if self.ui.off.mine.is_some() { self.ui.met(None); self.half() } self.count() }
            Cmd::Office(j) => self.career(j), Cmd::Begin { slot, set, weeks, hurts, own } => { let now = (self.time)(); let seed = (now.0 as u64 * 400 + now.1 as u64 * 31 + now.2 as u64) * 86400 + now.3 as u64; let s = Season::new(&self.pack.roll(SETS[set].0), set, [1984, 1989, 1989][set], weeks, hurts, own, seed); self.ui.off.slot = slot; self.ui.opened(Some(s)); self.keep(); self.half() }
            Cmd::Key(a, s) => if let Some(g) = &self.game { g.key(a, s) }, Cmd::Pause(on) => if let Some(g) = &self.game { g.rest(on) },
            Cmd::Save => { let _ = std::fs::write(self.root.join("options.txt"), self.ui.opt.write()); LOUD.store(self.ui.opt.loud as i32 * 10, Relaxed); BEEP.store(self.ui.opt.beep as i32 * 10, Relaxed); self.count(); if self.ui.page != Page::Game { if let Some(g) = &self.game { g.rest(true) } } }
            Cmd::Scout(a) => self.scout(a),
            Cmd::Leave => return false } } if self.ui.kicking() { if let Some(g) = &self.game { g.rest(true) } } true }
    fn voice(&self) { if let Some(s) = SPEAKER.lock().unwrap().as_mut() { s.to(self.game.as_ref().filter(|_| !self.ui.weekly()).map(|g| g.port.clone())) } }
    pub unsafe fn draw(&mut self, g: &mut Gles, w: i32, h: i32) { if let Some(d) = &mut self.ui.d { g.show(d, w, h) } }
}
