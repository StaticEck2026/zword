// The boards round the ice are made of lights: team names, slogans, the score, things nobody
// needs to buy, and GOAL when there is one.
use alloc::{vec, vec::Vec};
pub const LONG: usize = 200; pub const ROWS: usize = 14;
/// Where the game keeps each team; name, short name, what the fans read, colour of the lights.
const TEAMS: [(u32, &str, &str, &str, [u8; 3]); 28] = [
    (0x5330, "DUCKS", "ANH", "QUACK IS BACK", [70, 230, 190]), (0x966, "BRUINS", "BOS", "GRIN AND BEAR IT", [255, 200, 50]), (0xc4c, "SABRES", "BUF", "CUT TO THE NET", [110, 160, 255]),
    (0xf3a, "FLAMES", "CGY", "TOO HOT FOR ICE", [255, 90, 50]), (0x1234, "BLACKHAWKS", "CHI", "THE WINDY SKATERS", [255, 80, 70]), (0x214e, "STARS", "DAL", "WISH UPON US", [80, 230, 130]),
    (0x152e, "RED WINGS", "DET", "JUST WING IT", [255, 70, 70]), (0x1848, "OILERS", "EDM", "SMOOTH AND SLIPPERY", [255, 140, 50]), (0x50e6, "PANTHERS", "FLA", "PAWS AND SCORE", [255, 190, 70]),
    (0x1b44, "WHALERS", "HFD", "HAVING A WHALE OF A TIME", [70, 230, 140]), (0x1e52, "KINGS", "LA", "MIND THE CROWN", [220, 225, 240]), (0x243e, "CANADIENS", "MTL", "BLEU, BLANC, GOAL!", [255, 80, 80]),
    (0x2740, "DEVILS", "NJ", "RAISING HECK", [255, 70, 60]), (0x2a58, "ISLANDERS", "NYI", "NO PUCK IS AN ISLAND", [255, 150, 60]), (0x2d5c, "RANGERS", "NYR", "THE GOALIE NEVER SLEEPS", [110, 150, 255]),
    (0x3054, "SENATORS", "OTW", "VOTE FOR MORE GOALS", [255, 80, 70]), (0x3348, "FLYERS", "PHI", "FLY LIKE YOU MEAN IT", [255, 140, 40]), (0x3646, "PENGUINS", "PIT", "BORN ON THE ICE", [255, 215, 70]),
    (0x393c, "NORDIQUES", "QUE", "TRES, TRES COOL", [120, 180, 255]), (0x3c42, "SHARKS", "SJ", "WE SMELL ICE", [60, 220, 220]), (0x3f30, "BLUES", "STL", "SING IT LOUD", [110, 160, 255]),
    (0x4216, "LIGHTNING", "TB", "WE DO STRIKE TWICE", [130, 190, 255]), (0x4518, "MAPLE LEAFS", "TOR", "TURN OVER A NEW LEAF", [120, 170, 255]), (0x481c, "CANUCKS", "VAN", "SKATE IN THE RAIN", [255, 190, 50]),
    (0x4dfc, "CAPITALS", "WSH", "ALWAYS IN CAPITALS", [255, 80, 80]), (0x4b0a, "JETS", "WPG", "NOW BOARDING", [120, 170, 255]), (0x37e, "ALL STARS EAST", "EAST", "EAST IS BEST", [255, 215, 70]), (0x674, "ALL STARS WEST", "WEST", "BEST IN THE WEST", [255, 140, 60]),
];
const SHOP: [&str; 18] = ["FOAM MOOSE ANTLERS $9", "GENUINE USED ICE $5", "LEFT SOCKS ONLY $3", "SECOND HAND TEETH $1", "INFLATABLE REFEREES $12", "PUCK SHAPED PANCAKES", "GOALIE SCENTED CANDLES", "BOTTLED RINK WATER $7", "HOT DOG FLAVOURED HATS",
    "STICK-ON BEARDS $4", "MULLET WIGS: BUY 1, GET 2", "PENALTY BOX DOLL HOUSE", "SQUEAKY PUCKS FOR DOGS", "GLOW IN THE DARK MUSTARD", "SHIRTS: ONE SIZE FITS NOBODY", "INVISIBLE PUCK, SOLD OUT?", "ICE TRUCK RIDES: 2 MPH!", "HALF A HOCKEY STICK $6"];
const FIRMS: [(&str, [u8; 3]); 12] = [("ZIZZLE COLA: NOW WITH FIZZ", [255, 90, 80]), ("MOOSE TYRES: HUGE GRIP", [255, 210, 60]), ("SNORF SOAP: SMELL LESS", [110, 200, 255]), ("PIP'S PIZZA: MOSTLY ROUND", [100, 230, 130]), ("HONK MOTORS: BEEP BEEP", [255, 110, 100]), ("ZAP-O CELLS: SHOCKING", [255, 230, 80]),
    ("BIG MITT: HANDS DOWN", [255, 150, 70]), ("WOBBLE AIR: NEARLY ON TIME", [130, 220, 255]), ("GLUGG SODA: BURP PROUDLY", [220, 140, 255]), ("KLUNK TOOLS: IT WAS LIKE THAT", [255, 170, 70]), ("ODD SOCKS: PAIRS ARE DULL", [120, 235, 220]), ("DOZY BEDS: ZZZZZZ", [180, 190, 255])];
/// The far one, two on the left, two on the right, the outside of the near one.
pub const EACH: usize = 6;
/// How wide a dot is drawn, how many rows the letters have, and their lowest row.
fn kind(board: usize) -> (i32, usize, usize) { match board { 0 => (1, 7, 3), 5 => (1, 5, 1), _ => (3, 5, 1) } }
/// How long the boards are, seen from either end.
const SIZE: [[i32; EACH]; 2] = [[140, 71, 109, 131, 159, 200], [140, 131, 159, 71, 109, 200]];
#[derive(Clone, Default)] struct Show { turn: u32, x: i32, hold: i32, text: Vec<u8>, wide: i32, colour: [u8; 3] }
pub struct Boards { font: Vec<u8>, shows: Vec<Show>, dice: u32, now: Match }
#[derive(Clone, Copy, Default, PartialEq)] pub struct Match { pub home: u32, pub away: u32, pub goals: [u8; 2], pub scorer: u8, pub cheer: u32 }
fn team(a: u32) -> Option<&'static (u32, &'static str, &'static str, &'static str, [u8; 3])> { TEAMS.iter().find(|t| t.0 == a) }
impl Boards {
    pub fn new(font: &[u8]) -> Boards { Boards { font: font.to_vec(), shows: (0..2 * EACH as u32).map(|i| Show { turn: i * 3 + i / 6, hold: -1, ..Show::default() }).collect(), dice: 0x9e37_79b9, now: Match::default() } }
    /// A sign: its width and its rows from the top.
    fn sign(&self, c: u8, rows: usize) -> &[u8] { let c = if (32..91).contains(&c) { c as usize - 32 } else { 0 }; if rows == 7 { &self.font[c * 8..c * 8 + 8] } else { &self.font[472 + c * 6..478 + c * 6] } }
    fn length(&self, s: &[u8], board: usize) -> i32 { let (k, rows, _) = kind(board); s.iter().map(|c| (self.sign(*c, rows)[0] as i32 + 1) * k).sum::<i32>() - k }
    /// What comes next on a board.
    fn next(&mut self, i: usize) {
        self.dice ^= self.dice << 13; self.dice ^= self.dice >> 17; self.dice ^= self.dice << 5; let any = (self.dice >> 9) as usize;
        let t = self.shows[i].turn; self.shows[i].turn += 1; let (home, away) = (team(self.now.home), team(self.now.away));
        let (mut text, mut colour): (Vec<u8>, [u8; 3]) = (vec![], [255, 176, 50]);
        let mut say = |p: &[&str], c: [u8; 3]| { for s in p { text.extend_from_slice(s.as_bytes()); } colour = c; };
        match (t % 8, home, away) {
            (0, Some(h), _) => say(&["GO ", h.1, "!"], h.4),
            (1 | 5, ..) => say(&[SHOP[any % 18]], [[255, 176, 50], [130, 240, 120], [255, 130, 210]][any / 18 % 3]),
            (2, Some(h), _) => say(&[h.3], h.4),
            (3, ..) => say(&["EA SPORTS"], [255, 255, 255]),
            (4, Some(h), Some(a)) => { let d = |n: u8| [b'0' + n / 10 % 10, b'0' + n % 10]; let (p, q) = (d(self.now.goals[1]), d(self.now.goals[0])); let f = |d: &[u8; 2]| if d[0] == b'0' { 1 } else { 0 };
                say(&[a.2, " ", core::str::from_utf8(&p[f(&p)..]).unwrap_or(""), " - ", h.2, " ", core::str::from_utf8(&q[f(&q)..]).unwrap_or("")], [255, 200, 60]) }
            (6, _, Some(a)) => say(&[a.1, ": ", a.3], a.4),
            _ => { let f = FIRMS[any % 12]; say(&[f.0], f.1) }
        }
        let wide = self.length(&text, i % EACH); let long = SIZE[i / EACH][i % EACH];
        self.shows[i] = Show { turn: t + 1, x: long, hold: if wide <= long - 6 { 170 } else { 0 }, text, wide, colour };
    }
    /// Once for every picture.
    pub fn step(&mut self, now: Match) {
        let new = now.home != self.now.home || now.away != self.now.away; let over = now.cheer == 0 && self.now.cheer > 0; self.now = now;
        for i in 0..self.shows.len() {
            if new || over || self.shows[i].hold < 0 { self.next(i); continue; } if now.cheer > 0 { continue; }
            let long = SIZE[i / EACH][i % EACH]; let s = &mut self.shows[i]; let rest = (long - s.wide) / 2;
            if s.hold > 0 { if s.x > rest { s.x = (s.x - 3).max(rest); } else { s.hold -= 1; } } else { s.x -= if s.wide <= long - 6 { 3 } else { 1 }; }
            if s.x < -s.wide { self.next(i); }
        }
    }
    fn write(&self, to: &mut [[u8; 3]], s: &[u8], mut x: i32, board: usize, c: [u8; 3]) {
        let (k, n, foot) = kind(board);
        for ch in s { let g = self.sign(*ch, n); for r in 0..n { for b in 0..g[0] as i32 * k { if g[1 + r] << (b / k) & 128 != 0 && (0..LONG as i32).contains(&(x + b)) { to[(foot + n - 1 - r) * LONG + (x + b) as usize] = c; } } } x += (g[0] as i32 + 1) * k; }
    }
    /// The lights of one board, rows from the foot up; black is a light that is off.
    pub fn show(&self, view: usize, board: usize) -> Vec<[u8; 3]> {
        let mut to = vec![[0u8; 3]; LONG * ROWS]; let long = SIZE[view][board];
        if self.now.cheer == 0 { let s = &self.shows[view * EACH + board]; self.write(&mut to, &s.text, s.x, board, s.colour); return to; }
        // a goal: the word itself lights up, bright on dark and dark on bright in turn, then who it was
        let p = 420 - self.now.cheer.min(420); let who = team(if self.now.scorer == 0 { self.now.home } else { self.now.away });
        let c = who.map_or([255, 70, 60], |t| t.4); let names = p % 210 >= 140 && who.is_some();
        if names { let t = who.map_or("", |t| t.1).as_bytes(); let wide = self.length(t, board);
            let x = if wide <= long - 4 { (long - wide) / 2 } else { 4 - (p % 210 - 140) as i32 * (wide - long + 8) / 70 }; self.write(&mut to, t, x, board, c); return to; }
        let full = p / 15 & 1 == 0; let (paper, ink) = if full { (c, [16, 14, 24]) } else { ([0; 3], if p / 30 & 1 == 0 { [255, 255, 255] } else { c }) };
        to.fill(paper); let mut t: Vec<u8> = b"GOAL!".to_vec(); while self.length(&t, board) + self.length(b" GOAL!", board) < long - 4 { t.extend_from_slice(b" GOAL!"); }
        if self.length(&t, board) > long - 6 { t.pop(); } let x = (long - self.length(&t, board)) / 2; self.write(&mut to, &t, x, board, ink); to
    }
}
