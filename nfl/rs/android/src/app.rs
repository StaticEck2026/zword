//! Holds the pieces together: what the players do goes to the surface, its orders to the game, the pictures to the window.
use crate::{game::*, gles::Gles, ui::*}; use std::{path::PathBuf, sync::{atomic::{AtomicI32, Ordering::Relaxed}, Mutex}};
pub static SPEAKER: Mutex<Option<Speaker>> = Mutex::new(None);
/// loudness in percent
pub static LOUD: AtomicI32 = AtomicI32::new(60);
pub struct App { pub ui: Ui, pub shot: Shot, pub game: Option<Game>, pack: Pack, root: PathBuf, fresh: bool, seen: [Vec<u32>; 3], pub time: fn() -> (u32, u32, u32, u32), pub why: Option<String> }
impl App {
    pub fn new(pack: Pack, root: PathBuf, time: fn() -> (u32, u32, u32, u32)) -> App { let _ = std::fs::create_dir_all(&root); let o = Opt::read(&std::fs::read_to_string(root.join("options.txt")).unwrap_or_default()); LOUD.store(o.loud as i32 * 10, Relaxed); SPEAKER.lock().unwrap().get_or_insert_default(); let mut a = App { ui: Ui::new(o), shot: Shot::new(), game: None, pack, root, fresh: true, seen: Default::default(), time, why: None }; a.count(); a }
    fn count(&mut self) { self.ui.saves = saves(&self.root.join(SETS[self.ui.opt.set].0)) }
    /// one round; false when the players leave the app
    pub fn round(&mut self, dt: f32) -> bool {
        if let Some(g) = &self.game { if g.look(&mut self.shot) { self.fresh = true }
            if g.fate.ended.load(Relaxed) { let why = g.fate.why.lock().unwrap().take(); if why.is_some() { self.why = why } let r = std::fs::read(g.dir.join("STATS.LOG")).ok().map(|b| b.iter().map(|c| if *c < 128 { *c as char } else { '-' }).collect()); self.game = None; self.voice(); self.ui.ended(r); self.count() } }
        self.ui.step(&self.shot, dt);
        for c in std::mem::take(&mut self.ui.cmd) { match c {
            Cmd::Start(a) => { let o = self.ui.opt.clone(); let now = (self.time)(); match self.pack.install(&self.root, SETS[o.set].0, &|s| o.tune(s)) { Ok(d) => { if self.ui.weekly() { self.pack.week(&d, now.3 ^ now.2 << 20) } self.shot = Shot::new(); self.game = Some(Game::start(d, &a, now, if self.ui.weekly() { 60. } else { 1. })); self.voice() } Err(e) => self.why = Some(format!("The game's files could not be written: {e}")) } }
            Cmd::Stop => { if let Some(g) = self.game.take() { g.rest(false); g.stop() } self.voice(); self.shot = Shot::new(); self.count() }
            Cmd::Key(a, s) => if let Some(g) = &self.game { g.key(a, s) }, Cmd::Pause(on) => if let Some(g) = &self.game { g.rest(on) },
            Cmd::Save => { let _ = std::fs::write(self.root.join("options.txt"), self.ui.opt.write()); LOUD.store(self.ui.opt.loud as i32 * 10, Relaxed); self.count(); if self.ui.page != Page::Game { if let Some(g) = &self.game { g.rest(true) } } }
            Cmd::Leave => return false } } true }
    fn voice(&self) { if let Some(s) = SPEAKER.lock().unwrap().as_mut() { s.to(self.game.as_ref().filter(|_| !self.ui.weekly()).map(|g| g.port.clone())) } }
    pub unsafe fn draw(&mut self, g: &mut Gles, w: i32, h: i32) {
        self.ui.layout(w as f32, h as f32); let u = &self.ui; if self.fresh { self.fresh = false; g.load(0, self.shot.w as i32, self.shot.h as i32, &self.shot.px) }
        for (i, p) in [&u.over, &u.left.pix, &u.right.pix].into_iter().enumerate() { if self.seen[i] != p.px { self.seen[i].clear(); self.seen[i].extend_from_slice(&p.px); g.load_pix(i + 1, p) } }
        g.clear(w, h); g.draw(2, u.left.at, (w, h), false); g.draw(3, u.right.at, (w, h), false); if u.page == Page::Game && self.shot.w > 0 { g.draw(0, u.pic, (w, h), false) } g.draw(1, u.pic, (w, h), true); if u.opt.crt { g.tube(u.pic, (w, h)) } }
}
