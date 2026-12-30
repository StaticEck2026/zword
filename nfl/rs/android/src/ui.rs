//! Everything round the game: start page, options, the buttons at the sides, enlarged play lists, touch and controller.
//! Knows nothing of Android; it is told what is touched and says what should happen.
use crate::{pix::*, scan::{self, *}};
use std::collections::VecDeque;

/// what the game shows just now
#[derive(Clone)] pub struct Shot { pub w: usize, pub h: usize, pub px: Vec<u32>, pub chars: Chars, pub text: bool, pub n: u64, pub flags: [u8; 3] }
impl Shot { pub fn new() -> Shot { Shot { w: 0, h: 0, px: vec![], chars: [0; 4000], text: false, n: 0, flags: [0; 3] } }
    /// who coaches: a person on the left, on the right
    pub fn human(&self, home_left: bool) -> [bool; 2] { let (home, away) = (self.flags[0] == 1, self.flags[1] == 1); if home_left { [home, away] } else { [away, home] } } }

#[derive(Clone, PartialEq, Debug)] pub enum Cmd { Start(String), Stop, Key(u8, u8), Leave, Save, Pause(bool) }
#[derive(Clone, Copy, PartialEq, Debug)] pub enum Page { Front, Rules, Look, Help(usize), Results(usize), Game }

/// kept between games: which, how it is written in the file, what it can be
pub const SETS: [(&str, &str); 3] = [("84", "1984 SEASON"), ("89", "1989 SEASON"), ("GREATS", "ALL-TIME GREATS")];
pub const ERAS: [(&str, &str); 7] = [("", "COMMUNITY UPDATE"), ("STOCK", "ORIGINAL 1985"), ("1960NFL", "1960s NFL"), ("1960AFL", "1960s AFL"), ("1970_73", "1970-73"), ("1974_79", "1974-79"), ("1980S", "1980s")];
#[derive(Clone, PartialEq, Debug)] pub struct Opt { pub set: usize, pub era: usize, pub two: usize, pub spot: bool, pub replay: bool, pub vga: bool, pub sight: bool, pub crt: bool, pub wide: bool, pub big: bool, pub keys: bool, pub loud: usize, pub swap: bool }
impl Default for Opt { fn default() -> Opt { Opt { set: 0, era: 0, two: 0, spot: false, replay: false, vga: true, sight: false, crt: false, wide: false, big: true, keys: true, loud: 6, swap: false } } }
impl Opt {
    pub fn write(&self) -> String { format!("set={}\nera={}\ntwo={}\nspot={}\nreplay={}\nvga={}\nsight={}\ncrt={}\nwide={}\nbig={}\nkeys={}\nloud={}\nswap={}\n", self.set, self.era, self.two, self.spot as u8, self.replay as u8, self.vga as u8, self.sight as u8, self.crt as u8, self.wide as u8, self.big as u8, self.keys as u8, self.loud, self.swap as u8) }
    pub fn read(s: &str) -> Opt { let mut o = Opt::default(); for l in s.lines() { let Some((k, v)) = l.split_once('=') else { continue }; let Ok(n) = v.trim().parse::<usize>() else { continue }; match k { "set" => o.set = n.min(2), "era" => o.era = n.min(6), "two" => o.two = n.min(2), "spot" => o.spot = n > 0, "replay" => o.replay = n > 0, "vga" => o.vga = n > 0, "sight" => o.sight = n > 0, "crt" => o.crt = n > 0, "wide" => o.wide = n > 0, "big" => o.big = n > 0, "keys" => o.keys = n > 0, "loud" => o.loud = n.min(10), "swap" => o.swap = n > 0, _ => {} } } o }
    /// the game's own settings file with these choices in it
    pub fn tune(&self, s: &str) -> String { let mut o = String::new(); for l in s.lines() { let k = l.split('=').next().unwrap_or(""); if !["VGA", "SIGHTFIX", "PRESET", "TWOPOINT", "DPIREAL", "SEED", "PLAYBYPLAY"].contains(&k.trim()) { o += l.trim_end(); o += "\r\n" } }
        let on = |b| if b { "ON" } else { "OFF" }; o += &format!("PLAYBYPLAY=ON\r\nSEED=0\r\nVGA={}\r\nSIGHTFIX={}\r\n", on(self.vga), on(self.sight)); if self.era > 0 { o += &format!("PRESET=PRESETS\\{}.NFL\r\n", ERAS[self.era].0) } if self.two > 0 { o += &format!("TWOPOINT={}\r\n", on(self.two == 1)) } if self.spot { o += "DPIREAL=ON\r\n" } o }
}

/// one line of a page
struct Line { label: String, value: Option<String>, id: u32 }
#[derive(Clone, PartialEq, Debug)] struct Btn { r: Rect, left: bool, name: &'static str, act: Do, tone: u8 }
/// something on the picture that can be picked: where (in 640 by 400), what
#[derive(Clone, PartialEq, Debug)] struct Hot { r: Rect, label: String, act: Do, zoom: bool, tile: bool }

pub struct Panel { pub pix: Pix, pub at: [f32; 4] }
pub struct Ui {
    pub opt: Opt, pub page: Page, pub cmd: Vec<Cmd>, pub saves: usize, pub results: Vec<String>,
    /// what lies over the game's picture, 640 by 400; empty dots let it through
    pub over: Pix, pub left: Panel, pub right: Panel, pub pic: [f32; 4], win: (f32, f32),
    hot: Vec<Hot>, btn: Vec<Btn>, sel: usize, sig: Vec<Hot>, menu: bool, seen: Seen, seen_n: u64, tabs: Vec<Hot>,
    /// the fingers: which, on what button, on what choice, whether on the picture
    touch: Vec<(i32, Option<usize>, Option<usize>, bool)>, pub pad: bool, goal: Option<(usize, usize, f32, Option<(usize, usize)>)>, asked: f32, time: f32, week: bool, sent: VecDeque<(f32, Do)>, top: usize, on: bool, hurry: bool, home_left: Option<bool>,
}
const GOLD: u32 = 0xffffc72c; const DARK: u32 = 0xff10160f; const TURF: u32 = 0xff1f6b2b; const TURF2: u32 = 0xff1a5d25; const CREAM: u32 = 0xffece5cf; const NIGHT: u32 = 0xff0b1430;
pub const PH: i32 = 600;

impl Ui {
    pub fn new(opt: Opt) -> Ui { Ui { opt, page: Page::Front, cmd: vec![], saves: 0, results: vec![], over: Pix::new(640, 400), left: Panel { pix: Pix::new(1, 1), at: [0.; 4] }, right: Panel { pix: Pix::new(1, 1), at: [0.; 4] }, pic: [0.; 4], win: (0., 0.), hot: vec![], btn: vec![], sel: 0, sig: vec![], menu: false, seen: Seen::default(), seen_n: u64::MAX, tabs: vec![], touch: vec![], pad: false, goal: None, asked: 0., time: 0., week: false, sent: VecDeque::new(), top: 0, on: false, hurry: false, home_left: None } }

    /// where the picture and the two sides go in a window of this size
    pub fn layout(&mut self, w: f32, h: f32) {
        let keys = self.opt.keys && !self.pad; let least = if keys { h * 76. / PH as f32 } else { 0. }; let room = w - 2. * least;
        let (mut pw, mut ph) = if self.opt.wide { (room.min(h * 1.9), h) } else { (h * 4. / 3., h) }; if pw > room { pw = room; ph = (pw * 0.75).min(h) }
        let side = (w - pw) / 2.; self.pic = [side, (h - ph) / 2., pw, ph]; self.win = (w, h);
        let vw = ((side * PH as f32 / h).round() as i32).max(1); for (i, p) in [&mut self.left, &mut self.right].into_iter().enumerate() { if p.pix.w != vw { p.pix = Pix::new(vw, PH) } p.at = [if i == 0 { 0. } else { w - side }, 0., side, h] }
    }
    fn say(&mut self, d: &Do) { match d { Do::Key(a, s) => self.cmd.push(Cmd::Key(*a, *s)), Do::Team(c, r) => self.goal = Some((*c, *r, 0., None)), Do::App(n) => self.app(*n) } }

    // ---- pages
    fn yes(b: bool) -> Option<String> { Some(if b { "ON" } else { "OFF" }.into()) }
    fn lines(&self) -> Vec<Line> { let l = |s: &str, v: Option<String>, id| Line { label: s.into(), value: v, id }; let o = &self.opt;
        if self.menu { return vec![l("BACK TO THE GAME", None, 1), l("STATISTICS", None, 2), l("CHANGE COACHES", None, 3), l("PICK SUBSTITUTES YOURSELF", None, 4), l("LEARN MODE (NO TIME LIMIT)", None, 5), l("FAST GAME ON / OFF", None, 6), l("INSTANT REPLAY ON / OFF", None, 7), l("PLAY NAMES ON / OFF", None, 8), l("SHORT / FULL COMMENTARY", None, 9), l("TAKE THE LAST PLAY BACK", None, 10), l("SAVE THE GAME", None, 11), l("PICTURE AND SOUND", None, 30), l("LEAVE THE GAME", None, 12)] }
        match self.page {
            Page::Front => { let mut v = vec![l("KICK OFF", None, 20)]; if self.saves > 0 { v.push(l("CONTINUE A SAVED GAME", Some(self.saves.to_string()), 21)) } v.push(l("TEAMS", Some(SETS[o.set].1.into()), 22)); v.push(l("ERA", Some(ERAS[o.era].1.into()), 23)); v.push(l("COMPUTER PLAYS A WEEK", None, 24)); v.push(l("RULES AND GAME", Some("►".into()), 25)); v.push(l("PICTURE AND SOUND", Some("►".into()), 30)); v.push(l("HOW TO PLAY", Some("►".into()), 26)); v }
            Page::Rules => vec![l("TWO-POINT TRY", Some(["AS IN THE ERA", "ON", "OFF"][o.two].into()), 40), l("INTERFERENCE AT THE SPOT OF THE FOUL", Self::yes(o.spot), 41), l("INSTANT REPLAY FROM THE START", Self::yes(o.replay), 42), l("CORRECTED LINE OF SIGHT IN THE FILM", Self::yes(o.sight), 43), l("FIELD IN VGA COLOURS", Self::yes(o.vga), 44), l("BACK", None, 1)],
            Page::Look => vec![l("OLD TUBE SCREEN", Self::yes(o.crt), 50), l("PICTURE", Some(if o.wide { "WIDE" } else { "4 : 3" }.into()), 51), l("LARGE PLAY LISTS", Self::yes(o.big), 52), l("BUTTONS AT THE SIDES", Self::yes(o.keys), 53), l("SWAP CONTROLLER BUTTONS A / B", Self::yes(o.swap), 55), l("LOUDNESS", Some(if o.loud == 0 { "OFF".into() } else { format!("{} OF 10", o.loud) }), 54), l("BACK", None, 1)],
            _ => vec![] }
    }
    fn app(&mut self, id: u32) { let k = |u: &mut Ui, d: Do| { u.menu = false; u.cmd.push(Cmd::Pause(false)); u.sent.push_back((0.15, d)) }; let o = &mut self.opt; let mut keep = true;
        match id {
            1 => { keep = false; if self.menu { self.menu = false; self.cmd.push(Cmd::Pause(false)) } else if self.page == Page::Look && self.week_back() { self.page = Page::Game; self.menu = true } else { self.page = Page::Front } }
            2 => k(self, letter('r')), 3 => k(self, letter('c')), 4 => k(self, letter('m')), 5 => k(self, letter('l')), 6 => k(self, letter('e')), 7 => k(self, letter('i')), 8 => k(self, letter('p')), 9 => k(self, letter('v')), 10 => k(self, letter('u')), 11 => k(self, alt('s')),
            12 => { self.leave(); keep = false }
            20 => { self.start(""); keep = false } 21 => { self.start(" /r"); keep = false } 24 => { self.week = true; self.start(" /s"); keep = false }
            22 => { o.set = (o.set + 1) % 3 } 23 => o.era = (o.era + 1) % 7, 25 => self.page = Page::Rules, 26 => self.page = Page::Help(0), 30 => { if self.page == Page::Game { self.top = 1 } else { self.top = 0 } self.menu = false; self.page = Page::Look }
            40 => o.two = (o.two + 1) % 3, 41 => o.spot = !o.spot, 42 => o.replay = !o.replay, 43 => o.sight = !o.sight, 44 => o.vga = !o.vga,
            50 => o.crt = !o.crt, 51 => o.wide = !o.wide, 52 => o.big = !o.big, 53 => o.keys = !o.keys, 54 => o.loud = (o.loud + 2) % 12, 55 => o.swap = !o.swap,
            60 => { self.menu = true; self.cmd.push(Cmd::Pause(true)); keep = false }
            61 => { if let Page::Help(n) = self.page { self.page = if n + 1 < HELP.len() { Page::Help(n + 1) } else { Page::Front } } }
            62 => if let Page::Results(n) = self.page { self.page = Page::Results((n + 20).min(self.results.len().saturating_sub(1))) }, 63 => if let Page::Results(n) = self.page { self.page = Page::Results(n.saturating_sub(20)) },
            64 => self.page = Page::Front, _ => {} }
        if keep && (22..60).contains(&id) { self.cmd.push(Cmd::Save) }
    }
    /// the picture page was opened from a running game
    fn week_back(&mut self) -> bool { std::mem::take(&mut self.top) == 1 }
    fn start(&mut self, a: &str) { let a = format!("{a}{}", if self.opt.replay { " /i" } else { "" }); self.page = Page::Game; self.menu = false; self.goal = None; self.home_left = None; self.seen = Seen::default(); self.seen_n = u64::MAX; self.sent.clear(); self.on = false; self.hurry = self.week; self.cmd.push(Cmd::Start(a)) }
    fn leave(&mut self) { self.menu = false; self.week = false; self.page = Page::Front; self.sel = 0; self.cmd.push(Cmd::Stop) }
    /// the game has ended by itself; `results`: what the computer's week brought
    pub fn ended(&mut self, results: Option<String>) { let week = self.week; self.leave(); self.cmd.pop(); if let (true, Some(r)) = (week, results) { self.results = r.lines().map(|l| l.trim_end().replace('\u{c}', "").to_string()).collect(); let mut top = vec!["THE WEEK'S RESULTS".to_string(), String::new()]; for (i, l) in self.results.iter().enumerate() { if !l.contains("--1--") { continue } let q: Vec<Vec<&str>> = self.results.iter().skip(i + 1).take(2).map(|l| l.split_whitespace().collect()).collect(); if q.len() == 2 && q.iter().all(|q| q.len() > 4) { let n = |q: &Vec<&str>| q[q.len() - 1].parse::<i32>().unwrap_or(0); top.push(format!("{} {:<12}{:>4}     at   {} {:<12}{:>4}", if n(&q[0]) > n(&q[1]) { '►' } else { ' ' }, q[0][0], n(&q[0]), if n(&q[1]) > n(&q[0]) { '►' } else { ' ' }, q[1][0], n(&q[1]))) } } while top.len() % 20 > 0 { top.push(String::new()) } top.append(&mut self.results); self.results = top; if self.results.len() > 25 { self.page = Page::Results(0) } } }
    pub fn weekly(&self) -> bool { self.week }
    pub fn stopped(&self) -> bool { self.page != Page::Game || self.menu }

    // ---- what the players do
    fn hit_btn(&self, x: f32, y: f32) -> Option<usize> { let k = PH as f32 / self.win.1.max(1.); let mut best = None;
        for (i, b) in self.btn.iter().enumerate() { let x0 = if b.left { 0. } else { self.right.at[0] }; let d = b.r.far(((x - x0) * k) as i32, (y * k) as i32); if d < 7 && best.is_none_or(|(_, e)| d < e) { best = Some((i, d)) } } best.map(|b| b.0) }
    fn hit_hot(&self, x: f32, y: f32) -> Option<usize> { let (px, py) = (((x - self.pic[0]) * 640. / self.pic[2].max(1.)) as i32, ((y - self.pic[1]) * 400. / self.pic[3].max(1.)) as i32); let mut best = None;
        for (i, h) in self.hot.iter().enumerate() { let d = h.r.far(px, py); if d < 9 && best.is_none_or(|(_, e)| d < e) { best = Some((i, d)) } } best.map(|b| b.0) }
    /// `kind` 0 finger down, 1 it moves, 2 up, 3 taken away
    pub fn finger(&mut self, kind: i32, id: i32, x: f32, y: f32) {
        if kind == 0 { self.pad = false; self.touch.retain(|t| t.0 != id); if self.touch.len() < 4 { let b = self.hit_btn(x, y); let h = if b.is_none() { self.hit_hot(x, y) } else { None }; self.touch.push((id, b, h, x >= self.pic[0] && x < self.pic[0] + self.pic[2])) } return }
        let Some(at) = self.touch.iter().position(|t| t.0 == id) else { return }; let (_, b, h, on) = self.touch[at];
        match kind { 1 => { if b.is_none() { let n = self.hit_hot(x, y); self.touch[at].2 = n } }
            2 => { self.touch.remove(at); if let Some(b) = b { if self.hit_btn(x, y) == Some(b) { let a = self.btn[b].act.clone(); self.say(&a) } } else if let Some(h) = self.hit_hot(x, y) { let a = self.hot[h].act.clone(); self.sel = h; self.say(&a) }
                else if on && h.is_none() { match self.page { Page::Game if !self.menu && self.hot.is_empty() && matches!(self.seen.arrows, Arrows::No | Arrows::Pages) => self.say(&NEXT), Page::Help(_) => self.app(61), _ => {} } } }
            _ => { self.touch.remove(at); } }
    }
    /// controller: 0 up 1 down 2 left 3 right 4 A 5 B 6 X 7 Y 8 L 9 R 10 start 11 select; 12 the tablet's own back key
    pub fn button(&mut self, b: i32) {
        if b == 12 { if self.menu || matches!(self.page, Page::Rules | Page::Look) { self.app(1) } else { match self.page { Page::Front => self.cmd.push(Cmd::Leave), Page::Game => self.app(60), _ => self.page = Page::Front } } return }
        if !self.pad { self.pad = true; self.touch.clear(); if b < 4 { return } } let b = if self.opt.swap { match b { 4 => 5, 5 => 4, b => b } } else { b };
        let play = self.page == Page::Game && !self.menu; let ar = if play { self.seen.arrows } else { Arrows::No };
        match (b, ar) {
            (0..=3, Arrows::Teams | Arrows::Saves) => self.say(&[UP, DOWN, LEFT, RIGHT][b as usize]), (0..=3, Arrows::Roster(l)) => { let k = roster(l)[b as usize].clone(); self.say(&k) } (0..=3, Arrows::Pages) => self.say(&[PGUP, PGDN, PGUP, PGDN][b as usize]),
            (8 | 9, Arrows::Roster(l)) => { let k = roster(l)[b as usize - 4].clone(); self.say(&k) } (4, Arrows::Teams | Arrows::Saves) => self.say(&ENTER), (4, Arrows::Roster(l)) => { let k = roster(l)[6].clone(); self.say(&k) } (5, Arrows::Roster(l)) => { let k = roster(l)[7].clone(); self.say(&k) } (5, Arrows::Saves) => self.say(&NEXT),
            (0..=3, _) => { if let Page::Results(_) = self.page { self.app(if b & 1 == 1 { 62 } else { 63 }) } else { self.move_to(b) } }
            (4, _) => if let Page::Help(_) = self.page { self.app(61) } else if let Page::Results(_) = self.page { self.app(62) } else if let Some(h) = self.hot.get(self.sel) { let a = h.act.clone(); self.say(&a) } else if play { self.say(&NEXT) },
            (5, _) => if play { let l = self.hot.get(self.sel).map(|h| h.r.x < 320).unwrap_or(false); if let Some(g) = self.seen.groups.iter().find(|g| matches!(g.kind, Kind::Plays | Kind::Coach) && g.left == l) { let k = back(g.left); self.say(&k) } } else { self.button(12) },
            (6 | 7, Arrows::No) if play && self.seen.groups.iter().any(|g| matches!(g.kind, Kind::Plays | Kind::Groups)) => { let l = self.hot.get(self.sel).map(|h| h.r.x < 320).unwrap_or(false); let k = if b == 6 { coach(l) } else { timeout(l) }; self.say(&k) }
            (8, Arrows::No) if play => self.say(&letter('r')), (9, Arrows::No) if play => self.say(&letter('d')), (10, _) => { if play { self.app(60) } else if self.menu { self.app(1) } } (11, _) => { self.opt.crt = !self.opt.crt; self.cmd.push(Cmd::Save) }
            _ => {} }
    }
    /// from the marked thing to the next in that direction
    fn move_to(&mut self, dir: i32) { if self.hot.is_empty() { return } let c = self.hot[self.sel.min(self.hot.len() - 1)].r.mid(); let mut best: Option<(i32, usize)> = None;
        for (i, h) in self.hot.iter().enumerate() { let m = h.r.mid(); let (dx, dy) = (m.0 - c.0, m.1 - c.1); let (a, s) = match dir { 0 => (-dy, dx), 1 => (dy, dx), 2 => (-dx, dy), _ => (dx, dy) }; if a > 4 { let d = a + s.abs() * 3; if best.is_none_or(|b| d < b.0) { best = Some((d, i)) } } }
        if best.is_none() && dir < 2 { // round again from the other end
            for (i, h) in self.hot.iter().enumerate() { let m = h.r.mid(); if (m.0 - c.0).abs() < 60 { let a = if dir == 0 { -m.1 } else { m.1 }; if best.is_none_or(|b| a < b.0) { best = Some((a, i)) } } } }
        if let Some((_, i)) = best { self.sel = i }
    }
    /// where something with this name can be touched just now (for trials)
    pub fn find(&self, n: &str) -> Option<(f32, f32)> { let k = self.win.1 / PH as f32; if let Some(b) = self.btn.iter().find(|b| b.name == n) { let m = b.r.mid(); let x0 = if b.left { 0. } else { self.right.at[0] }; return Some((x0 + m.0 as f32 * k, m.1 as f32 * k)) } let h = self.hot.iter().find(|h| h.label == n || n.strip_suffix('*').is_some_and(|n| h.label.starts_with(n)))?; let m = h.r.mid(); Some((self.pic[0] + m.0 as f32 * self.pic[2] / 640., self.pic[1] + m.1 as f32 * self.pic[3] / 400.)) }
    pub fn names(&self) -> Vec<String> { self.hot.iter().map(|h| h.label.clone()).chain(self.btn.iter().map(|b| format!("[{}]", b.name))).collect() }
    /// a key of a real keyboard
    pub fn typed(&mut self, a: u8, s: u8) { if self.page == Page::Game && !self.menu { self.cmd.push(Cmd::Key(a, s)) } }

    // ---- one round
    pub fn step(&mut self, shot: &Shot, dt: f32) {
        self.time += dt; let game = self.page == Page::Game;
        if game && !self.menu {
            if shot.n != self.seen_n { self.seen_n = shot.n; if shot.text { if let Some(l) = scan::home_left(&shot.chars) { self.home_left = Some(l) } } let hl = self.home_left.unwrap_or(shot.flags[0] != 1 && shot.flags[1] == 1); self.seen = if shot.text { scan::scan(&shot.chars, shot.human(hl)) } else { Seen::default() }; if shot.text { self.on = (40..70).any(|c| shot.chars[c * 2] == b'T' && shot.chars[c * 2 + 2] == b'i' && shot.chars[c * 2 + 4] == b'm') } }
            if self.on && self.hurry && shot.text { self.hurry = false; self.sent.push_back((0.01, alt('e'))) }
            // the side of the keyboard means nothing here; the first coach gets the right one
            self.asked -= dt; if self.seen.keypad && self.asked <= 0. { self.asked = 1.; self.cmd.push(Cmd::Key(b'r', 0x13)) }
            if let Some((c, r, wait, last)) = self.goal { let men = if let Arrows::Roster(l) = self.seen.arrows { Some(roster(l)) } else { None }; if self.seen.arrows != Arrows::Teams && men.is_none() { self.goal = None } else { let p = if men.is_some() { scan::marked_man(&shot.chars) } else { scan::pointer(&shot.chars) }; let wait = wait - dt; if p.is_some() && (p != last || wait <= 0.) { let (pc, pr) = p.unwrap(); let k = if (pc, pr) == (c, r) { ENTER } else if pc != c { if c > pc { RIGHT } else { LEFT } } else if r > pr { DOWN } else { UP }; let end = k == ENTER; let k = if let Some(m) = &men { if end { m[6].clone() } else if r > pr { m[1].clone() } else { m[0].clone() } } else { k }; self.say(&k); self.goal = if end { None } else { Some((c, r, 0.5, p)) } } else { self.goal = Some((c, r, wait, last)) } } }
            if let Some(f) = self.sent.front_mut() { f.0 -= dt; if f.0 <= 0. { let (_, d) = self.sent.pop_front().unwrap(); self.say(&d) } }
        }
        self.draw(shot);
    }
    fn draw(&mut self, shot: &Shot) {
        let mut hot = vec![]; let mut p = std::mem::replace(&mut self.over, Pix::new(0, 0)); p.clear(NONE); let game = self.page == Page::Game;
        if !game { self.stadium(&mut p) }
        match self.page { Page::Help(n) => self.help(&mut p, n), Page::Results(n) => self.box_score(&mut p, n, &mut hot), Page::Game if !self.menu => self.choices(&mut p, shot, &mut hot), _ => self.list(&mut p, &mut hot) }
        if hot.iter().map(|h| &h.label).ne(self.sig.iter().map(|h| &h.label)) { let keep = !game || self.menu; let same = hot.get(self.sel).map(|h| &h.label) == self.sig.get(self.sel).map(|h| &h.label) && hot.len().abs_diff(self.sig.len()) < 2; if !(same || keep && hot.len() == self.sig.len()) { self.sel = 0; for t in &mut self.touch { t.2 = None } } self.sig = hot.clone() } self.hot = hot; if self.sel >= self.hot.len() { self.sel = 0 }
        self.over = p; self.sides();
    }
    /// is this one marked: under the finger or by the controller
    fn marked(&self, i: usize) -> bool { if self.touch.is_empty() { self.pad && self.sel == i } else { self.touch.iter().any(|t| t.2 == Some(i)) } }

    /// night sky, floodlights, a scoreboard and the field in front
    fn stadium(&self, p: &mut Pix) {
        for y in 0..400 { let c = if y < 40 { 0xff070c1f } else if y < 90 { NIGHT } else { 0xff101c42 }; p.fill(rect(0, y, 640, 1), c); if y == 39 || y == 89 { for x in 0..320 { p.dot(x * 2, y, if y == 39 { NIGHT } else { 0xff101c42 }) } } }
        let mut r = 7u32; for _ in 0..70 { r = r.wrapping_mul(1103515245).wrapping_add(12345); let (x, y) = ((r >> 8) as i32 % 640, (r >> 20) as i32 % 90); p.dot(x, y, if r & 64 != 0 { 0xff8fa0d0 } else { 0xff5a6aa0 }) }
        // the crowd's stand behind the board, each person two dots; now and then someone takes a picture
        for y in (232..318).step_by(4) { for x in (0..640).step_by(4) { r = r.wrapping_mul(1103515245).wrapping_add(12345); let c = [0xff2a2f4a, 0xff3a3350, 0xff4a2a35, 0xff24384a, 0xff55503a, 0xff303030][(r >> 16) as usize % 6]; p.fill(rect(x + (y / 4 & 1) * 2, y, 3, 3), c); if (r >> 9) % 997 == (self.time * 9.) as u32 % 997 { p.fill(rect(x, y, 4, 4), 0xffffffff) } } }
        p.fill(rect(0, 316, 640, 6), 0xffd8d8d8); p.fill(rect(0, 320, 640, 2), 0xff808080);
        // the field: stripes and yard lines running towards the viewer
        for y in 322..400 { let z = (y - 300) as f32 / 100.; for x in 0..640 { let u = (x as f32 - 320.) / z / 64. + 100.; let f = u.fract(); let line = z > 0.42 && f < 0.05 / z.min(1.) * 0.6; let u = if z > 0.42 { u } else { (y / 3) as f32 }; p.dot(x, y, if line { 0xffe8efe0 } else if u as i32 & 1 == 0 { TURF } else { TURF2 }) } }
        for (x, d) in [(28, 1), (612, -1)] { p.fill(rect(x - 3, 60, 6, 260), 0xff3a4152); p.fill(rect(x - 1, 60, 1, 260), 0xff6a7288); p.fill(rect(x - 24, 24, 48, 38), 0xff2a3040); for j in 0..3 { for i in 0..4 { let (a, b) = (x - 21 + i * 11, 27 + j * 11); p.fill(rect(a, b, 9, 9), 0xfffff2b0); p.fill(rect(a + 2, b + 2, 5, 5), 0xffffffff) } } let _ = d; }
    }
    fn board(&self, p: &mut Pix, r: Rect) { p.fill(r, 0xff06170b); p.frame(r, 4, 0xff39424f); p.frame(rect(r.x + 1, r.y + 1, r.w - 2, r.h - 2), 1, 0xff8b96a8); let n = r.w / 14; for i in 0..=n { for y in [r.y + 1, r.y + r.h - 3] { let on = (i + (self.time * 4.) as i32) % 3 == 0; p.fill(rect(r.x + 4 + i * (r.w - 10) / n, y, 2, 2), if on { 0xffffe680 } else { 0xff7a5a10 }) } } }
    fn list(&self, p: &mut Pix, hot: &mut Vec<Hot>) {
        let l = self.lines(); let small = l.len() > 9; let step = if small { 24 } else if l.len() > 7 { 28 } else { 30 }; let front = self.page == Page::Front && !self.menu; let h = l.len() as i32 * step + if front { 86 } else { 48 }; let w = 480; let r = rect((640 - w) / 2, if front { 10 } else { (400 - h) / 2 }, w, h);
        if self.menu { p.dim(rect(0, 0, 640, 400), 0xff000000) } if front { for x in [170, 460] { p.fill(rect(x, r.y + r.h, 10, 330 - r.y - r.h), 0xff39424f); p.fill(rect(x + 2, r.y + r.h, 2, 330 - r.y - r.h), 0xff8b96a8) } }
        self.board(p, r); let y0;
        if front { p.lamps(r.x + 32, r.y + 14, "NFL CHALLENGE", 0xffffb020, 0xff2a2410, 4); p.mid(rect(r.x, r.y + 52, w, 16), "THE COACH'S GAME · XOR 1985 · IN RUST", 0xff7fb08a, 1); y0 = r.y + 76 }
        else { p.mid(rect(r.x, r.y + 12, w, 16), if self.menu { "TIME OUT" } else if self.page == Page::Rules { "RULES AND GAME" } else { "PICTURE AND SOUND" }, GOLD, 1); p.fill(rect(r.x + 16, r.y + 32, w - 32, 1), 0xff39624a); y0 = r.y + 38 }
        for (i, q) in l.iter().enumerate() { let b = rect(r.x + 14, y0 + i as i32 * step, w - 28, step - 2); let on = self.marked(i); if on { p.fill(b, GOLD) } let c = if on { DARK } else if i == 0 && front { 0xffffffff } else { CREAM }; let ty = b.y + (b.h - 16) / 2;
            p.text(b.x + 10, ty, &q.label, c, 1); if let Some(v) = &q.value { let n = v.chars().count() as i32; p.text(b.x + b.w - 10 - n * 8, ty, v, if on { DARK } else { 0xffffb020 }, 1) } if !on && i + 1 < l.len() { for x in (b.x + 10..b.x + b.w - 10).step_by(4) { p.dot(x, b.y + step - 2, 0xff24452f) } }
            hot.push(Hot { r: b, label: q.label.clone(), act: Do::App(q.id), zoom: false, tile: false }) }
    }
    fn help(&self, p: &mut Pix, n: usize) { let r = rect(30, 14, 580, 372); self.board(p, r); let (t, s) = HELP[n.min(HELP.len() - 1)]; p.mid(rect(r.x, r.y + 14, r.w, 16), t, GOLD, 1); p.fill(rect(r.x + 16, r.y + 36, r.w - 32, 1), 0xff39624a); for (i, l) in s.lines().enumerate() { let y = r.y + 46 + i as i32 * 18; if let Some((a, b)) = l.split_once('|') { p.text(r.x + 24, y, a, 0xffffb020, 1); p.text(r.x + 24 + 17 * 8, y, b, CREAM, 1) } else { p.text(r.x + 24, y, l, CREAM, 1) } } p.mid(rect(r.x, r.y + r.h - 26, r.w, 16), &format!("{} / {}     TAP TO GO ON", n + 1, HELP.len()), 0xff7fb08a, 1) }
    fn box_score(&self, p: &mut Pix, n: usize, hot: &mut Vec<Hot>) { let r = rect(4, 2, 632, 396); self.board(p, r); for (i, l) in self.results.iter().skip(n).take(20).enumerate() { p.text(r.x + 24, r.y + 10 + i as i32 * 17, &l.chars().take(72).collect::<String>(), if l.starts_with("THE WEEK") || l.contains("Results from") || l.contains("--1--") { GOLD } else { CREAM }, 1) }
        for (i, (s, id)) in [("◄ UP", 63), ("DOWN ►", 62), ("DONE", 64)].into_iter().enumerate() { let b = rect(130 + i as i32 * 130, 360, 120, 30); let on = self.marked(i); p.fill(b, if on { GOLD } else { 0xff1d3a26 }); p.frame(b, 1, 0xff8b96a8); p.mid(b, s, if on { DARK } else { CREAM }, 1); hot.push(Hot { r: b, label: s.into(), act: Do::App(id), zoom: false, tile: false }) } }

    /// what can be chosen in the game's own picture
    fn choices(&mut self, p: &mut Pix, shot: &Shot, hot: &mut Vec<Hot>) {
        let s = self.seen.clone(); let both = s.groups.iter().filter(|g| matches!(g.kind, Kind::Plays | Kind::Groups | Kind::Coach | Kind::Men)).count() > 1; self.tabs.clear();
        for g in &s.groups { match g.kind {
            Kind::Answers => { let n = g.items.len() as i32; let k = if n > 2 { 1 } else { 2 }; let w = g.items.iter().map(|i| i.label.chars().count() as i32 * 8 * k + 48).max().unwrap_or(100).max(150); let all = n * w + (n - 1) * 24; let y = if g.area.y == 2 { 112 } else if g.area.y >= 19 { 180 } else { 316 };
                for (i, it) in g.items.iter().enumerate() { let b = rect(320 - all / 2 + i as i32 * (w + 24), y, w, 62); let on = self.marked(hot.len()); self.key(p, b, &it.label, k, on, if i == 0 { 1 } else { 0 }); hot.push(Hot { r: b, label: it.label.clone(), act: it.act.clone(), zoom: false, tile: true }) } }
            Kind::Teams | Kind::Toggles | Kind::Men => for it in &g.items { let b = rect(it.cell.x * 8, it.cell.y * 16, it.cell.w * 8, 16); let i = hot.len(); let on = self.marked(i) && (g.kind == Kind::Toggles || !self.pad); if on { p.frame(b, 2, GOLD); if !self.touch.is_empty() && g.kind == Kind::Teams { let q = &it.label; let w = q.chars().count() as i32 * 16 + 40; let c = rect((320 - w / 2).max(4), if b.y > 200 { 40 } else { 300 }, w, 48); p.fill(c, DARK); p.frame(c, 3, GOLD); p.mid(c, q, 0xffffffff, 2) } } hot.push(Hot { r: b, label: it.label.clone(), act: it.act.clone(), zoom: false, tile: false }) },
            Kind::Plays | Kind::Groups | Kind::Coach => { let head = g.area.y < g.items[0].cell.y && g.kind != Kind::Plays; let n = g.items.len() as i32; let big = self.opt.big; if !big { for it in &g.items { let b = rect(it.cell.x * 8, it.cell.y * 16, it.cell.w * 8, 16); if self.marked(hot.len()) { p.frame(b, 2, GOLD) } hot.push(Hot { r: b, label: it.label.clone(), act: it.act.clone(), zoom: false, tile: false }) } continue }
                let cw = if both { 20 } else { 22 }; let wide = g.items.iter().map(|i| i.label.chars().count() as i32 + 3).max().unwrap_or(16).max(cw - 2).max(18); let k = 2.min(620 / (wide * 8)); let w = wide * 8 * k + 12; let tab = if g.kind != Kind::Groups { 44 } else { 0 }; let k = if both && w + tab > 316 { 1 } else { k }; let w = if k == 1 { wide * 8 + 40 } else { w };
                let rows = n + head as i32; let line = (332 / rows).min(38); let y0 = (388 - rows * line).min(g.area.y * 16).max(56); let line = ((388 - y0) / rows).min(if g.kind == Kind::Plays { 84 } else { 52 }).max(line); let h = rows * line + 8; let x0 = if g.left { 4 } else { 636 - w };
                // the colours are the ones the game gave its window
                let at = |c: i32, r: i32| shot.chars[((r * 80 + c) * 2 + 1) as usize]; let bg = C16[(at(g.items[0].cell.x + 4, g.items[0].cell.y) >> 4 & 7) as usize]; let e = at(g.area.x, g.items[0].cell.y); let edge = C16[(e & 15) as usize];
                let b = rect(x0, y0, w, h); p.fill(rect(b.x + 6, b.y + 6, b.w, b.h), 0xff000000); p.fill(b, bg); p.frame(b, 3, edge); let mut y = y0 + 4;
                if head { let t: String = (g.area.x + 1..g.area.x + g.area.w - 1).map(|c| uncp(shot.chars[((g.area.y * 80 + c) * 2) as usize])).collect(); let t = t.trim().to_uppercase(); p.mid(rect(x0, y, w, line), &t, GOLD, k); p.fill(rect(x0 + 8, y + line - 2, w - 16, 1), edge); y += line }
                for (i, it) in g.items.iter().enumerate() { let q = rect(x0 + 3, y, w - 6, line); let on = self.marked(hot.len()); if on { p.fill(q, GOLD) } let c = if on { DARK } else { C16[(at(it.cell.x + 4, it.cell.y) & 15) as usize] }; let ty = y + (line - 16 * k) / 2; let num = if i == 9 { "0".into() } else { (i + 1).to_string() }; if i > 0 && line > 40 { p.fill(rect(x0 + 8, y - 1, w - 16, 1), 0xff303030) } p.text(x0 + 8, ty, &num, if on { DARK } else { GOLD }, k); p.text(x0 + 8 + 16 * k, ty, &it.label, c, k); hot.push(Hot { r: q, label: it.label.clone(), act: it.act.clone(), zoom: true, tile: false }); y += line }
                if tab > 0 { let q = rect(if g.left { x0 + w + 6 } else { x0 - tab - 2 }, y0 + h - 100, tab - 4, 100); self.tabs.push(Hot { r: q, label: "◄".into(), act: back(g.left), zoom: false, tile: true }) } }
        } }
        // the way back stands beside the list; the controller has a button of its own for it
        for t in self.tabs.clone() { let on = self.marked(hot.len()); if !self.pad { self.key(p, t.r, "◄", 2, on, 2); hot.push(t) } }
    }
    /// a chunky key like those of the machine the game was made for
    fn key(&self, p: &mut Pix, r: Rect, s: &str, k: i32, down: bool, tone: u8) {
        let (face, light, dark, ink) = match tone { 1 => (0xffd9a520, 0xfff6d56a, 0xff8a6410, DARK), 2 => (0xff8f8b80, 0xffb9b5a8, 0xff55524a, DARK), 3 => (0xffb03a2e, 0xffdf7466, 0xff6d1e16, 0xffffffff), 4 => (0xff2f7d3c, 0xff62b26e, 0xff184a22, 0xffffffff), _ => (CREAM, 0xfffffdf2, 0xff9d977f, DARK) };
        let d = if down { 4 } else { 0 }; p.fill(rect(r.x - 2, r.y - 2, r.w + 4, r.h + 6), 0xff0a0d0a); p.fill(rect(r.x, r.y + 5, r.w, r.h - 3), dark); let t = rect(r.x + 1, r.y + d, r.w - 2, r.h - 7); p.fill(t, face); p.fill(rect(t.x, t.y, t.w, 2), light); p.fill(rect(t.x, t.y, 2, t.h), light); p.fill(rect(t.x + t.w - 2, t.y + 1, 2, t.h - 1), dark);
        for (x, y) in [(t.x, t.y), (t.x + t.w - 1, t.y)] { p.dot(x, y, dark) }
        let w: Vec<&str> = s.split(' ').collect(); let fits = |s: &str| s.chars().count() as i32 * 8 * k <= t.w - 4; if fits(s) || w.len() == 1 { let k = if fits(s) { k } else { 1 }; p.mid(t, s, ink, k) } else { let h = 16 * k + 1; let y = t.y + (t.h - h * w.len() as i32) / 2; for (i, x) in w.iter().enumerate() { p.mid(rect(t.x, y + i as i32 * h, t.w, h), x, ink, k) } }
    }
    fn sides(&mut self) {
        let play = self.page == Page::Game && !self.menu; let show = self.opt.keys && !self.pad; let w = self.left.pix.w; let mut b = vec![]; let (x, n) = (4.max((w - 110) / 2), (w - 8).min(110)); let mut add = |left: bool, y: i32, h: i32, name: &'static str, act: Do, tone: u8| b.push(Btn { r: rect(x, y, n, h), left, name, act, tone });
        if show && w >= 60 {
            add(false, 10, 44, if self.opt.crt { "CRT ON" } else { "CRT" }, Do::App(50), if self.opt.crt { 4 } else { 2 });
            if play { add(true, 10, 72, "MENU", Do::App(60), 2);
                match self.seen.arrows { Arrows::No => { if self.on { add(true, 134, 72, "STATS", letter('r'), 0); add(true, 218, 72, "SPEED", letter('d'), 0); add(true, 302, 72, "FREEZE", letter('f'), 0) }
                        let list = |l: bool| self.seen.groups.iter().any(|g| g.left == l && matches!(g.kind, Kind::Plays | Kind::Groups)); let (l, r) = (list(true), list(false)); for (is, left) in [(l, true), (r, false)] { if is { let y = if left { 420 } else { 134 }; add(left, y, 80, "COACH", coach(left), 1); add(left, y + 92, 80, "TIME OUT", timeout(left), 3) } }
                        if self.seen.groups.is_empty() || self.seen.press { add(false, 420, 168, "NEXT", NEXT, 1) } }
                    Arrows::Pages => { add(true, 300, 90, "▲", PGUP, 0); add(true, 402, 90, "▼", PGDN, 0); add(false, 420, 168, "NEXT", NEXT, 1) }
                    Arrows::Teams | Arrows::Saves => { for (i, (s, d)) in [("▲", UP), ("▼", DOWN), ("◄", LEFT), ("►", RIGHT)].into_iter().enumerate() { add(true, 216 + i as i32 * 94, 86, s, d, 0) } add(false, 420, 168, "OK", ENTER, 1) }
                    Arrows::Roster(l) => { let k = roster(l); for (i, s) in ["▲", "▼", "SKILL", "NAMES"].into_iter().enumerate() { let j = [0, 1, 3, 2][i]; add(true, 216 + i as i32 * 94, 86, s, k[j].clone(), 0) } add(false, 100, 80, "PAGE ▲", k[4].clone(), 0); add(false, 192, 80, "PAGE ▼", k[5].clone(), 0); add(false, 310, 110, "PICK", k[6].clone(), 1); add(false, 440, 140, "CLOSE", k[7].clone(), 2) } } }
            else if self.menu || matches!(self.page, Page::Rules | Page::Look) { add(true, 10, 72, "BACK", Do::App(1), 2) } else if matches!(self.page, Page::Help(_) | Page::Results(_)) { add(true, 10, 72, "BACK", Do::App(64), 2) } }
        let down: Vec<usize> = self.touch.iter().filter_map(|t| t.1).collect();
        for left in [true, false] { let mut p = std::mem::replace(if left { &mut self.left.pix } else { &mut self.right.pix }, Pix::new(0, 0));
            // the sideline: turf, the white border towards the picture, the yard marks
            for y in 0..PH { let c = if y / 60 & 1 == 0 { TURF } else { TURF2 }; p.fill(rect(0, y, p.w, 1), c) } let mut r = 3u32; for _ in 0..p.w * 8 { r = r.wrapping_mul(1103515245).wrapping_add(12345); p.dot((r >> 7) as i32 % p.w, (r >> 18) as i32 % PH, if r & 32 != 0 { 0xff2a7a37 } else { 0xff154d1d }) }
            let e = if left { p.w - 5 } else { 0 }; p.fill(rect(e, 0, 5, PH), 0xffe8efe0); for i in 0..50 { let q = if left { p.w - 13 } else { 5 }; p.fill(rect(q, i * 12 + 5, 8, 2), 0xffb9c9b4) }
            for (i, q) in b.iter().enumerate() { if q.left == left { self.key(&mut p, q.r, q.name, if q.name.chars().count() < 3 { 2 } else { 1 }, down.contains(&i), q.tone) } }
            if left { self.left.pix = p } else { self.right.pix = p } }
        self.btn = b;
    }
}

const HELP: [(&str, &str); 4] = [
    ("YOU ARE THE COACH", "You call the plays, the players do the rest.\n\nKICK OFF|starts a game.\n1.|Pick the home team, then the visitors.\n2.|For each team: computer or human coach.\n|Two people can play on one tablet: one team\n|has its lists on the left, one on the right.\n3.|Call the toss and START GAME.\n\nOn offence you pick a group of plays, then a play.\nOn defence you pick the alignment. The defence has\nten seconds; LEARN MODE in the menu stops the clock."),
    ("ON THE TABLET", "Tap a line|picks it. Keep the finger down and slide\n|to be sure, it counts when you let go.\n◄|goes back to the groups of plays.\nCOACH|roster, two-minute drill. To substitute, tap\n|a player, then the one who comes in for him.\nTIME OUT|stops the clock, three in each half.\nNEXT|goes on. Tapping the picture does too.\nSTATS|the statistics of the game so far.\nSPEED|how long the reports stay: slow to fast.\nFREEZE|holds the game.\nMENU|everything else."),
    ("WITH A CONTROLLER", "Cross|moves the mark.\nA|picks, and goes on.\nB|goes back.\nX|coach, Y takes a time out.\nL|statistics, R changes the speed.\nSTART|menu.\nSELECT|old tube screen on or off.\n\nThe buttons at the sides hide by themselves\nwhile a controller is in use."),
    ("TEAMS, ERAS, SAVED GAMES", "TEAMS|the rosters of 1984 and 1989, or each\n|club's all-time greats.\nERA|how the game was played at that time:\n|passing, kicking, penalties, rules.\n\nSAVE THE GAME|in the menu while a play is being picked,\n|up to ten games. Then CONTINUE A SAVED GAME.\n\nCOMPUTER PLAYS A WEEK: 14 games in a row between\ncomputer coaches, then the box scores of them all."),
];
