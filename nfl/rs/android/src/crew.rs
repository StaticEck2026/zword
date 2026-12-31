//! Plays games between computer coaches out of sight, with the real engine, several at a time.
use crate::game::{Game, Pack}; use std::{fs, path::{Path, PathBuf}, sync::{atomic::{AtomicBool, AtomicUsize, Ordering::Relaxed}, Arc, Mutex}, time::{Duration, Instant}};

/// one game to be played: its number, who is at home, who visits (short names)
pub type Pair = (usize, String, String);
#[derive(Default)] struct Desk { todo: Mutex<Vec<Pair>>, done: Mutex<Vec<(usize, Option<String>)>>, stop: AtomicBool, left: AtomicUsize }
pub struct Crew { desk: Arc<Desk>, pub all: usize }
impl Crew {
    /// `root`: a folder of its own; `teams`: the clubs' files; `tune`: the rules
    pub fn start(pack: &Pack, root: &Path, teams: &[(String, Vec<u8>)], tune: &dyn Fn(&str) -> String, pairs: Vec<Pair>, year: i32, seed: u32) -> std::io::Result<Crew> {
        let all = pairs.len(); let hands = std::thread::available_parallelism().map(|n| n.get()).unwrap_or(2).saturating_sub(1).clamp(1, 4).min(all); let desk = Arc::new(Desk { todo: Mutex::new(pairs.into_iter().rev().collect()), left: AtomicUsize::new(all), ..Default::default() });
        for h in 0..hands { let dir = root.join(format!("x{h}")); pack.place(&dir, teams, tune)?; let desk = desk.clone(); let plays = root.join("plays"); let _ = fs::create_dir_all(&plays); std::thread::Builder::new().name("other games".into()).spawn(move || { loop { if desk.stop.load(Relaxed) { return } let Some(p) = desk.todo.lock().unwrap().pop() else { return };
            // a game that comes to nothing is tried again before it is given up
            let mut r = None; for t in 0..3 { r = play(&dir, &p, seed.wrapping_mul(7919).wrapping_add((p.0 * 4 + t) as u32), &desk.stop); if r.is_some() || desk.stop.load(Relaxed) { break } } if r.is_some() { let _ = fs::copy(dir.join("PLAYB.LOG"), plays.join(format!("{year}-{}.txt", p.0))); } desk.done.lock().unwrap().push((p.0, r)); desk.left.fetch_sub(1, Relaxed); } })?; }
        Ok(Crew { desk, all }) }
    /// box scores that have come in since the last time
    pub fn take(&self) -> Vec<(usize, Option<String>)> { std::mem::take(&mut *self.desk.done.lock().unwrap()) }
    pub fn left(&self) -> usize { self.desk.left.load(Relaxed) }
}
impl Drop for Crew { fn drop(&mut self) { self.desk.stop.store(true, Relaxed) } }

/// what the game writes down about its games
pub fn sheet(dir: &Path) -> Option<String> { fs::read(dir.join("STATS.LOG")).ok().map(|b| b.iter().map(|c| if *c < 128 { *c as char } else { '-' }).collect::<String>()).map(|t| match t.rfind("Results from") { Some(i) => t[i..].to_string(), None => t }) }
/// the moment a game begins. The game shakes its dice by the time of day, so no two may begin at the same second
fn moment(seed: u32) -> (u32, u32, u32, u32) { (1986 + seed % 90, 1 + seed / 90 % 12, 1 + seed / 1080 % 28, (seed % 79200) * 7919 % 79200) }
#[cfg(test)] #[test] fn moments() { let s: std::collections::HashSet<u32> = (0..400).map(|i| moment(5_000_000 + i).3).collect(); assert_eq!(s.len(), 400) }
fn play(dir: &PathBuf, p: &Pair, seed: u32, stop: &AtomicBool) -> Option<String> {
    let _ = fs::remove_file(dir.join("STATS.LOG")); let _ = fs::remove_file(dir.join("PLAYB.LOG")); let _ = fs::write(dir.join("SEASON.NFL"), format!("1\r\n{} {}\r\n", p.1, p.2)); let now = moment(seed); let g = Game::start(dir.clone(), " /s", now, 1e7); let t = Instant::now(); let mut sent = false;
    loop { std::thread::sleep(Duration::from_millis(4)); if stop.load(Relaxed) { g.stop(); return None } if g.fate.ended.load(Relaxed) { break } if t.elapsed() > Duration::from_secs(150) { g.stop(); return None }
        if !sent { let f = g.port.frame.lock().unwrap(); if f.text && f.chars.len() == 4000 && (40..70).any(|c| f.chars[c * 2] == b'T' && f.chars[c * 2 + 2] == b'i' && f.chars[c * 2 + 4] == b'm') { drop(f); g.key(0, 0x12); sent = true } } }
    #[cfg(feature = "desk")] if std::env::var("SEE").is_ok() { let f = g.port.frame.lock().unwrap(); eprintln!("text {} why {:?}", f.text, g.fate.why.lock().unwrap()); for r in f.chars.chunks(160) { eprintln!("|{}", r.iter().step_by(2).map(|c| if (32..127).contains(c) { *c as char } else { ' ' }).collect::<String>().trim_end()) } }
    if g.fate.why.lock().unwrap().is_some() { return None } sheet(dir).filter(|s| s.contains("Results from") && s.contains("Scoring Summary")) }
