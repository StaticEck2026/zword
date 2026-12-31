//! Puts the game's files in place, runs it on a thread of its own and makes the speaker's tone.
use nfl::{core::M, sys::{Exit, Port, Sys}};
use std::{cell::RefCell, collections::VecDeque, fs, path::{Path, PathBuf}, sync::{atomic::{AtomicBool, Ordering::Relaxed}, Arc, Mutex, Once}};

/// the game's own files as pack.py lists them: "ALL/..." and one folder for each set of teams
pub struct Pack { files: Vec<(String, Vec<u8>)> }
impl Pack {
    pub fn new(d: &[u8]) -> Option<Pack> { if d.get(..4)? != b"NFL1" { return None } let n = u32::from_le_bytes(d.get(4..8)?.try_into().ok()?) as usize; let (mut p, mut files) = (8, vec![]);
        for _ in 0..n { let a = u16::from_le_bytes(d.get(p..p + 2)?.try_into().ok()?) as usize; let b = u32::from_le_bytes(d.get(p + 2..p + 6)?.try_into().ok()?) as usize; p += 6; let name = String::from_utf8(d.get(p..p + a)?.to_vec()).ok()?; p += a; files.push((name, d.get(p..p + b)?.to_vec())); p += b } Some(Pack { files }) }
    pub fn get(&self, n: &str) -> &[u8] { self.files.iter().find(|f| f.0 == n).map(|f| &f.1[..]).unwrap_or(&[]) }
    /// a folder with everything the game needs for one set of teams; saved games in it stay
    pub fn install(&self, root: &Path, set: &str, tune: &dyn Fn(&str) -> String) -> std::io::Result<PathBuf> {
        let dir = root.join(set); for (n, d) in &self.files { let Some((s, f)) = n.split_once('/') else { continue }; if s != "ALL" && s != set { continue } let p = dir.join(f); if fs::metadata(&p).is_ok_and(|m| m.len() == d.len() as u64) && !f.starts_with("NFLTUNE") { continue } fs::create_dir_all(p.parent().unwrap())?; fs::write(&p, d)? }
        fs::write(dir.join("NFLTUNE.NFL"), tune(&String::from_utf8_lossy(self.get("ALL/NFLTUNE.NFL"))))?; keep_plays(&dir); for f in ["PLAYB.LOG", "SEASON.NFL", "STATS.LOG", "XNOR.INT"] { let _ = fs::remove_file(dir.join(f)); } Ok(dir) }
    /// the same with club files of one's own
    pub fn place(&self, dir: &Path, teams: &[(String, Vec<u8>)], tune: &dyn Fn(&str) -> String) -> std::io::Result<()> {
        fs::create_dir_all(dir)?; for (n, d) in &self.files { let Some(f) = n.strip_prefix("ALL/") else { continue }; let p = dir.join(f); if fs::metadata(&p).is_ok_and(|m| m.len() == d.len() as u64) && !f.starts_with("NFLTUNE") { continue } fs::create_dir_all(p.parent().unwrap())?; fs::write(&p, d)? }
        for (n, d) in teams { fs::write(dir.join(n), d)? } fs::write(dir.join("NFLTUNE.NFL"), tune(&String::from_utf8_lossy(self.get("ALL/NFLTUNE.NFL"))))?; if dir.ends_with("own") { keep_plays(dir) } for f in ["PLAYB.LOG", "SEASON.NFL", "STATS.LOG"] { let _ = fs::remove_file(dir.join(f)); } Ok(()) }
    /// the league as a career takes it over: names and file of every club
    pub fn roll(&self, set: &str) -> Vec<(String, String, Vec<u8>)> { let t = self.teams(set); self.league().into_iter().map(|(full, short)| { let n = format!("{}.NFL", short.to_uppercase()); let f = t.iter().rev().find(|f| f.0 == n).map(|f| f.1.clone()).unwrap_or_default(); (full, short, f) }).collect() }
    /// the files a career's games are played with
    pub fn career(&self, s: &crate::season::Season) -> Vec<(String, Vec<u8>)> { let mut t = self.teams(["84", "89", "GREATS"][s.set.min(2)]); for c in 0..crate::season::CLUBS { let n = format!("{}.NFL", s.call(c).to_uppercase()); t.retain(|f| f.0 != n); t.push((n, s.file(c))) } t }
    /// the clubs' files of one set
    pub fn teams(&self, set: &str) -> Vec<(String, Vec<u8>)> { self.files.iter().filter_map(|(n, d)| n.strip_prefix(set).and_then(|n| n.strip_prefix('/')).map(|n| (n.to_string(), d.clone()))).collect() }
    /// the clubs as the game calls them in its files
    pub fn clubs(&self) -> Vec<String> { self.league().into_iter().map(|c| c.1).collect() }
    fn league(&self) -> Vec<(String, String)> { let s = String::from_utf8_lossy(self.get("ALL/LEAGUE.NFL")).to_string(); let l: Vec<&str> = s.lines().map(|l| l.trim()).collect(); let n: usize = l.first().and_then(|v| v.parse().ok()).unwrap_or(0); (0..n).filter_map(|i| Some((l.get(1 + i * 2)?.to_string(), l.get(2 + i * 2)?.to_string()))).collect() }
    /// the clubs with their players in one set of teams
    pub fn squads(&self, set: &str) -> Vec<crate::read::Club> { let text = |s: &str, n: &str| { let n = format!("{s}/{}.NFL", n.to_uppercase()); self.files.iter().rev().find(|f| f.0 == n).map(|f| String::from_utf8_lossy(&f.1).to_string()).unwrap_or_default() }; self.league().iter().map(|(full, short)| crate::read::club(full, short, &text(set, short), &text("84", short))).collect() }
    /// a week in which every club plays once, drawn by lot
    pub fn week(&self, dir: &Path, seed: u32) { let mut c = self.clubs(); let mut r = seed | 1; for i in (1..c.len()).rev() { r = r.wrapping_mul(1664525).wrapping_add(1013904223); c.swap(i, (r >> 8) as usize % (i + 1)) } let mut s = format!("{}\r\n", c.len() / 2); for p in c.chunks_exact(2) { s += &format!("{} {}\r\n", p[0], p[1]) } let _ = fs::write(dir.join("SEASON.NFL"), s); let _ = fs::remove_file(dir.join("STATS.LOG")); }
}
fn text(p: PathBuf) -> String { fs::read(p).map(|b| String::from_utf8_lossy(&b).to_string()).unwrap_or_default() }
/// the record of plays goes to those of earlier matches, of which the last forty or so are kept
pub fn keep_plays(dir: &Path) { let new = fresh(dir); let _ = fs::remove_file(dir.join("SPOTS.LOG")); if !new.contains("| Q1") && !new.contains("| Q") { return } let mut all = text(dir.join("SEEN.LOG")) + "\r\n" + &new; if all.len() > 600_000 { let cut = all.char_indices().map(|c| c.0).find(|i| *i >= all.len() - 600_000).unwrap_or(0); all = all[cut..].to_string(); if let Some(i) = all.find("======== ") { all = all[i..].to_string() } } let _ = fs::write(dir.join("SEEN.LOG"), all); }
/// every play recorded in this folder, the last match at the end
pub fn plays(dir: &Path) -> String { text(dir.join("SEEN.LOG")) + "\r\n" + &fresh(dir) }
/// the record of the last start with the places the game left out
fn fresh(dir: &Path) -> String { crate::scout::mend(&text(dir.join("PLAYB.LOG")), &text(dir.join("SPOTS.LOG"))) }
/// notes places to it
pub fn note_spots(dir: &Path, l: &[String]) { use std::io::Write; if let Ok(mut f) = fs::OpenOptions::new().create(true).append(true).open(dir.join("SPOTS.LOG")) { let _ = f.write_all((l.join("\n") + "\n").as_bytes()); } }
/// the saved games in a folder: number, text, seconds since then. The game itself knows the first nine
pub fn kept(dir: &Path) -> Vec<(u32, String, u64)> { (0..10).filter_map(|n| { let p = dir.join(format!("GAME.{n}")); let t = String::from_utf8_lossy(&fs::read(&p).ok()?).to_string(); Some((n, t, fs::metadata(&p).and_then(|m| m.modified()).ok().and_then(|m| m.elapsed().ok()).map(|d| d.as_secs()).unwrap_or(0))) }).collect() }
pub fn saves(dir: &Path) -> usize { fs::read_dir(dir).map(|d| d.filter_map(|e| e.ok()).filter(|e| { let n = e.file_name().to_string_lossy().to_uppercase(); n.starts_with("GAME.") && n[5..].parse::<u32>().is_ok() }).count()).unwrap_or(0) }

#[derive(Default)] pub struct Fate { pub ended: AtomicBool, pub why: Mutex<Option<String>> }
thread_local! { static MINE: RefCell<Option<Arc<Fate>>> = const { RefCell::new(None) }; }
pub struct Game { pub port: Arc<Port>, pub fate: Arc<Fate>, pub dir: PathBuf }
impl Game {
    /// `pace`: how much faster than the old machine; `now`: year, month, day, second of the day
    pub fn start(dir: PathBuf, args: &str, now: (u32, u32, u32, u32), pace: f64) -> Game {
        // The game ends in the middle of its own calls. From there it leaps back to its thread's first call, which gives everything back.
        static ONCE: Once = Once::new(); ONCE.call_once(|| { let old = std::panic::take_hook(); std::panic::set_hook(Box::new(move |i| { let mine = MINE.try_with(|m| m.try_borrow().ok().and_then(|m| m.clone())).ok().flatten(); let Some(f) = mine else { return old(i) };
            if !i.payload().is::<Exit>() { eprintln!("{i}"); if let Ok(mut w) = f.why.lock() { *w = Some(format!("{i}")) } } f.ended.store(true, Relaxed); crate::leap::out() })) });
        let (port, fate, args) = (Port::new(), Arc::new(Fate::default()), args.to_string()); let g = Game { port: port.clone(), fate: fate.clone(), dir: dir.clone() };
        let _ = std::thread::Builder::new().name("the game".into()).stack_size(32 << 20).spawn(move || { MINE.with(|m| *m.borrow_mut() = Some(fate)); let exe = fs::read(dir.join("NFL.EXE")).expect("the game's file"); let mut s = Sys::new(dir, port); s.real = true; s.dark = true; #[cfg(feature = "desk")] { s.pace = crate::pace() } s.pace *= pace; s.epoch = now; let mut m = Box::new(M::new(s)); m.load(&exe, &args); crate::leap::ride(&mut *m, |m| { m.run(); panic!("the game has come to its end") }); drop(m) });
        g }
    pub fn key(&self, a: u8, s: u8) { let mut k = self.port.keys.lock().unwrap(); if k.len() < 12 { k.push_back((a, s)) } }
    pub fn stop(&self) { self.port.stop.store(true, Relaxed) }
    pub fn rest(&self, on: bool) { self.port.rest.store(on, Relaxed) }
    /// goes quickly, or as quickly as it can
    pub fn haste(&self, on: bool, most: bool) { self.port.haste.store(if most { 60 } else if on { 12 } else { 1 }, Relaxed) }
    /// takes over a new picture; false if there is none
    pub fn look(&self, s: &mut crate::ui::Shot) -> bool { let f = self.port.frame.lock().unwrap(); if f.n == s.n || f.chars.len() != 4000 && f.text { return false } s.n = f.n; s.text = f.text; if s.text { s.chars.copy_from_slice(&f.chars) } s.flags = f.coach; s.live.clone_from(&f.live); true }
}

/// The little speaker: a rectangular wave whose pitch the game changes at certain moments of its own time.
#[derive(Default)] pub struct Speaker { port: Option<Arc<Port>>, line: VecDeque<(u64, f32)>, at: f64, freq: f32, phase: f32, loud: f32, low: [f32; 2] }
impl Speaker {
    pub fn to(&mut self, p: Option<Arc<Port>>) { *self = Speaker { loud: self.loud, low: self.low, port: p, ..Default::default() } }
    pub fn mix(&mut self, o: &mut [i16], rate: u32, volume: f32) {
        let rest = if let Some(p) = &self.port { self.line.extend(p.tone.lock().unwrap().drain(..)); let now = p.now.load(Relaxed) as f64; let want = now - 60_000.; if (want - self.at).abs() > 250_000. { self.at = want } p.rest.load(Relaxed) || p.stop.load(Relaxed) } else { true };
        let now = self.port.as_ref().map(|p| p.now.load(Relaxed) as f64).unwrap_or(0.); let bend = (1. + (now - 60_000. - self.at) / 2e6).clamp(0.95, 1.05); let step = 1e6 / rate as f64 * bend; let soft = 1. - (-std::f32::consts::TAU * 4200. / rate as f32).exp();
        for q in o.chunks_exact_mut(2) {
            if !rest { self.at += step; while self.line.front().is_some_and(|e| e.0 as f64 <= self.at) { self.freq = self.line.pop_front().unwrap().1 } }
            let on = !rest && self.freq > 20. && self.freq < rate as f32 * 0.4; self.loud += (if on { 1. } else { 0. } - self.loud) * 0.02; let d = self.freq / rate as f32; let mut v = 0.;
            if self.loud > 1e-4 && d > 0. && d < 0.5 { self.phase = (self.phase + d).fract(); let edge = |t: f32| if t < d { let t = t / d; t + t - t * t - 1. } else if t > 1. - d { let t = (t - 1.) / d; t * t + t + t + 1. } else { 0. }; v = if self.phase < 0.5 { 1. } else { -1. }; v += edge(self.phase) - edge((self.phase + 0.5).fract()); }
            self.low[0] += (v * self.loud - self.low[0]) * soft; self.low[1] += (self.low[0] - self.low[1]) * soft; let s = (self.low[1] * volume * 7000.) as i16; q[0] = s; q[1] = s;
        }
    }
}
#[cfg(test)] mod tests { use super::*;
    /// a tone the game switches on for a tenth of a second is heard that long, and at its pitch
    #[test] fn tone() { let p = Port::new(); let mut s = Speaker::default(); s.to(Some(p.clone())); let mut all = vec![]; { let mut t = p.tone.lock().unwrap(); t.push_back((100_000, 1000.)); t.push_back((200_000, 0.)); }
        for i in 0..60u64 { p.now.store(i * 16_667, Relaxed); let mut o = vec![0i16; 1600]; s.mix(&mut o, 48000, 1.); all.extend(o.chunks(2).map(|c| c[0])) } let loud = all.iter().filter(|v| v.abs() > 1500).count(); let ups = all.windows(2).filter(|w| w[0] < 0 && w[1] >= 0).count(); println!("{loud} {ups}"); assert!((3000..5400).contains(&loud)); assert!((90..112).contains(&ups)) } }
