//! Two clubs meet fifty times, both led by computer coaches, out of sight: who wins how often, and what a usual game between them looks like.
use super::*; use crate::season::{self, add, Line, CA, CT, CY, G as GAMES, IN, N, PA, PC, PI, PT, PY, RA, RT, RY, SK};

pub const MEETINGS: usize = 50;
/// what is counted for a side in every game: its name, and how it is written
const ROWS: [(&str, Kind); 12] = [("Points", Kind::Plain), ("First downs", Kind::Plain), ("Third downs made", Kind::Share), ("Total yards", Kind::Plain), ("Yards on the ground", Kind::Plain), ("Yards through the air", Kind::Plain), ("Yards per play", Kind::Tenth), ("Time with the ball", Kind::Clock), ("Turnovers", Kind::Plain), ("Times sacked", Kind::Plain), ("Punts", Kind::Plain), ("Penalty yards", Kind::Plain)];
#[derive(Clone, Copy, PartialEq)] enum Kind { Plain, Tenth, Share, Clock }
/// one game. `v`: for each side what is counted; `part`: for the shares, how many of how many
#[derive(Clone, Debug, PartialEq, Default)] pub struct Duel { pub score: [i32; 2], v: [[f32; 12]; 2], part: [[[f32; 2]; 2]; 2], men: Vec<(usize, u32, String, Line)> }
impl Duel { pub fn read(t: &str) -> Option<Duel> { let s = season::sheet(t)?; let mut o = Duel { score: s.score, ..Default::default() };
    let num = |w: &str| if let Some((a, b)) = w.split_once(':') { Some(a.parse::<f32>().ok()? * 60. + b.parse::<f32>().ok()?) } else { w.trim_end_matches('%').parse::<f32>().ok() };
    let lines: Vec<&str> = t.lines().take_while(|l| !l.contains("Individual Statistical")).map(|l| l.trim()).collect();
    // the numbers behind a name, the home club's and the visitors'
    let of = |n: &str| -> Option<[Vec<f32>; 2]> { let v: Vec<f32> = lines.iter().find_map(|l| l.strip_prefix(n))?.split_whitespace().filter_map(num).collect(); if v.is_empty() || v.len() % 2 > 0 { return None } let (a, b) = v.split_at(v.len() / 2); Some([a.to_vec(), b.to_vec()]) };
    let (first, third, time, plays, sacks, punts, flags) = (of("First Downs")?, of("3rd Down Conv")?, of("Time of poss")?, of("Plays - Avg")?, of("Sacks - Yards")?, of("Punts - Avg")?, of("Penalty - Yards")?);
    for e in 0..2 { let net = s.t[e]; let share = |a: f32, b: f32| if b > 0. { a / b } else { 0. }; let (a, b) = (third[e][0], *third[e].get(1)?); let n = plays[e][0]; o.part[e] = [[a, b], [net[0] as f32, n]];
        o.v[e] = [s.score[e] as f32, first[e][0], share(a, b) * 100., net[0] as f32, net[1] as f32, net[2] as f32, share(net[0] as f32, n), time[e][0], net[4] as f32, sacks[e][0], punts[e][0], *flags[e].get(1)?] }
    o.men = s.men; Some(o) } }
/// lowest, usual, highest
#[derive(Clone, Copy, Debug, PartialEq, Default)] struct Span { low: f32, avg: f32, top: f32 }

/// a row of games between two clubs
#[derive(Default)] pub struct Runs { /** clubs at home and visiting, players of, rules of */ pub what: [usize; 4], /** the reports */ pub text: Vec<Option<String>>, pub games: Vec<Option<Duel>>, pub on: bool, /** games that came to nothing */ pub lost: usize, view: usize, /** the report of one game is being looked at */ pub back: bool }
impl Runs {
    pub fn new(what: [usize; 4]) -> Runs { Runs { what, text: vec![None; MEETINGS], games: vec![None; MEETINGS], ..Default::default() } }
    pub fn put(&mut self, i: usize, t: Option<String>) { let g = t.as_deref().and_then(Duel::read); if i >= self.games.len() { return } if g.is_none() { self.lost += 1; return } self.games[i] = g; self.text[i] = t }
    pub fn open(&self) -> Vec<usize> { (0..self.games.len()).filter(|i| self.games[*i].is_none()).collect() }
    fn done(&self) -> Vec<&Duel> { self.games.iter().flatten().collect() }
    pub fn count(&self) -> usize { self.games.iter().flatten().count() }
    /// won by the home club, by the visitors, drawn
    pub fn won(&self) -> [usize; 3] { let mut o = [0; 3]; for g in self.done() { o[match g.score[0].cmp(&g.score[1]) { std::cmp::Ordering::Greater => 0, std::cmp::Ordering::Less => 1, _ => 2 }] += 1 } o }
    fn span(&self, e: usize, k: usize) -> Span { let l = self.done(); if l.is_empty() { return Span::default() } let v: Vec<f32> = l.iter().map(|g| g.v[e][k]).collect(); let avg = match k { 2 | 6 => { let j = (k == 6) as usize; let (a, b) = l.iter().fold((0., 0.), |s, g| (s.0 + g.part[e][j][0], s.1 + g.part[e][j][1])); if b > 0. { a / b * if k == 2 { 100. } else { 1. } } else { 0. } } _ => v.iter().sum::<f32>() / v.len() as f32 }; Span { low: v.iter().copied().fold(f32::MAX, f32::min), avg, top: v.iter().copied().fold(f32::MIN, f32::max) } }
    /// everybody of one side with what he did in all games together
    fn men(&self, e: usize) -> Vec<(String, Line)> { let mut o: Vec<(u32, String, Line)> = vec![]; for g in self.done() { for (s, no, n, l) in &g.men { if *s != e || n.is_empty() { continue } let k = o.iter().position(|m| m.0 == *no && m.1 == *n).unwrap_or_else(|| { o.push((*no, n.clone(), [0; N])); o.len() - 1 }); add(&mut o[k].2, l); o[k].2[GAMES] += 1 } } o.into_iter().map(|m| (m.1, m.2)).collect() }
    /// as it is kept between two visits
    pub fn write(&self) -> String { let mut o = format!("fifty\t{}\t{}\t{}\t{}\n", self.what[0], self.what[1], self.what[2], self.what[3]); for (i, t) in self.text.iter().enumerate() { if let Some(t) = t { o += &format!("\x0c{i}\n{t}") } } o }
    pub fn read(s: &str) -> Option<Runs> { let mut p = s.split('\x0c'); let h: Vec<usize> = p.next()?.trim().strip_prefix("fifty\t")?.split('\t').filter_map(|v| v.parse().ok()).collect(); if h.len() != 4 || h[0] >= season::CLUBS || h[1] >= season::CLUBS { return None } let mut o = Runs::new([h[0], h[1], h[2].min(2), h[3].min(6)]); for g in p { let (i, t) = g.split_once('\n')?; o.put(i.trim().parse().ok()?, Some(t.to_string())) } o.lost = 0; Some(o) }
}
fn tell(k: Kind, v: f32, avg: bool) -> String { match k { Kind::Clock => { let s = v.round() as i32; format!("{}:{:02}", s / 60, s % 60) } Kind::Share => format!("{v:.0}%"), Kind::Tenth => format!("{v:.1}"), Kind::Plain => if avg { format!("{v:.1}") } else { format!("{v:.0}") } } }

impl Ui {
    fn asked_for(&self) -> [usize; 4] { [self.opt.home, self.opt.away, self.opt.set, self.opt.era] }
    /// the button on the start page: what is under way or was asked before is shown, anything else begins
    pub(super) fn runs_id(&mut self, id: u32) { match id {
        300 => { self.page = Page::Fifty; self.sel = 0; if self.runs.on { return } if self.runs.what != self.asked_for() || self.runs.count() == 0 { self.runs = Runs::new(self.asked_for()); self.runs_id(301) } }
        301 => { if self.runs.open().is_empty() { self.runs = Runs::new(self.runs.what) } self.runs.on = true; self.runs.lost = 0; self.cmd.push(Cmd::Fifty(true)) }
        302 => { self.runs.on = false; self.cmd.push(Cmd::Fifty(false)) }
        303..=305 => self.runs.view = id as usize - 303,
        310..=359 => { let i = id as usize - 310; if let (Some(Some(t)), Some(Some(g))) = (self.runs.text.get(i), self.runs.games.get(i)) { self.results = t.lines().map(|l| if l.starts_with("Results from Game") { format!("Results from Game {} of {MEETINGS}", i + 1) } else { l.trim_end().to_string() }).collect(); let n = |u: &Ui, e: usize| u.clubs[u.runs.what[e]].short.clone(); self.tables = vec![[(n(self, 1), g.score[1]), (n(self, 0), g.score[0])]]; self.runs.back = true; self.page = Page::Results(1); self.sel = 0 } }
        _ => {} } }
    pub(super) fn runs_turn(&mut self, d: i32) { self.runs.view = (self.runs.view as i32 + d).rem_euclid(3) as usize; self.sel = 0 }
    pub(super) fn runs_name(&self) -> String { if self.runs.on { format!("50 games: {} played", self.runs.count()) } else { "These two play 50 games".into() } }

    pub(super) fn runs_page(&self, d: &mut Draw, hot: &mut Vec<Hot>) { let u = &self.runs; if self.clubs.len() < season::CLUBS { return } let k = [&self.clubs[u.what[0]], &self.clubs[u.what[1]]]; let g = 14.; let n = u.count(); let won = u.won();
        // how it stands
        let q = r(g, 96., d.w - 2. * g, 190.); d.fill(q, 0., c(PANEL)); let m = q.mid().0;
        for e in 0..2 { let s = if e == 0 { -1. } else { 1. }; let edge = if e == 0 { q.x } else { q.right() }; d.fill(r(if e == 0 { q.x } else { q.right() - 8. }, q.y, 8., q.h), 0., c(k[e].col)); self.crest(d, edge - s * 80., q.y + 76., 50., k[e]); let a = e as f32; let x = edge - s * 150.; let z = d.fit(F::Head, 38., &k[e].full, q.w / 2. - 400.); d.text(x, q.y + 66., F::Head, z, c(INK), &k[e].full, a); let p = u.span(e, 0).avg; let t = if n > 0 { format!("{} · {p:.1} points a game", ["at home", "visiting"][e]) } else { ["at home", "visiting"][e].into() }; d.text(x, q.y + 100., F::Text, 21., c(DIM), &t, a); d.text(m + s * 100., q.y + 88., F::Head, 78., c(if won[e] >= won[1 - e] { INK } else { DIM }), &won[e].to_string(), 0.5) ; d.text(m + s * 100., q.y + 118., F::Slim, 20., c(DIM), if won[e] == 1 { "win" } else { "wins" }, 0.5); }
        d.text(m, q.y + 74., F::Head, 40., c(LINE), "–", 0.5); if won[2] > 0 { d.text(m, q.y + 118., F::Slim, 20., c(DIM), &format!("{} drawn", won[2]), 0.5); }
        // one box for every game, in the colours of the winner
        let bw = (q.w - 40.) / MEETINGS as f32; for i in 0..MEETINGS { let b = r(q.x + 20. + i as f32 * bw, q.y + 146., bw - 3., 24.); match &u.games[i.min(u.games.len().max(1) - 1)] { Some(a) => { let (x, y) = (a.score[0], a.score[1]); let near = |v: u32| (v >> 16 & 255) + (v >> 8 & 255) + (v & 255) < 150; d.fill(b, 2., if x == y { c(DIM) } else { let k = k[(y > x) as usize]; if near(k.col) { c(k.col).mix(c(0xffffff), 0.28) } else { c(k.col) } }); if y > x { d.fill(r(b.x, b.low() - 7., b.w, 7.), 0., c(k[1].pale)) } } None => d.fill(b, 2., c(0x171b23)) } }
        let set = SETS[u.what[2]].1; let era = ERAS[u.what[3]].1; let mut y = 300.;
        if n == 0 { let t = if u.on { "The computer coaches are getting ready" } else if u.lost > 0 { "None of the games could be played to the end" } else { "No games yet" }; d.mid(r(0., 420., d.w, 60.), F::Slim, 30., c(DIM), t) } else {
            let col = k[if won[1] > won[0] { 1 } else { 0 }].col; let w = (d.w * 0.44).min(660.); self.seg(d, hot, r(g, y, w, 58.), &[("Averages", 303, u.view == 0), ("Players", 304, u.view == 1), ("Every game", 305, u.view == 2)], col); d.text(d.w - g - 6., y + 38., F::Slim, 22., c(DIM), &format!("{} · rules: {era}", if u.what[2] == 2 { "All-time greats".to_string() } else { format!("Squads of {set}") }), 1.); y += 70.;
            let q = r(g, y, d.w - 2. * g, 896. - y); match u.view { 0 => self.runs_sums(d, q, k), 1 => self.runs_men(d, q, k), _ => self.runs_list(d, hot, q, k) } }
        // what can be done
        let w = 280.; let y = 908.; let s = if u.on { format!("{n} of {MEETINGS} played") } else if u.lost > 0 && n < MEETINGS { format!("{n} games counted, {} broke off", u.lost) } else { format!("{n} games") }; d.text(g + 10., y + 48., F::Head, 27., c(INK), &s, 0.);
        self.pick(d, hot, r(d.w - g - w, y, w, 78.), "DONE", Do::App(28), Tone::Main(k[0].col)); self.pick(d, hot, r(d.w - 2. * (g + w), y, w, 78.), if u.on { "STOP" } else if n < MEETINGS { "PLAY THE REST" } else { "PLAY 50 AGAIN" }, Do::App(if u.on { 302 } else { 301 }), Tone::Plain) }

    fn runs_sums(&self, d: &mut Draw, q: R, k: [&Club; 2]) { d.fill(q, 0., c(PANEL)); let m = q.mid().0; let w = q.w / 2. - 150.; let rh = (q.h - 44.) / 12.; let at = |e: usize, i: usize| { let s = if e == 0 { -1. } else { 1. }; m + s * (150. + w * [0.16, 0.52, 0.82][i]) };
        for e in 0..2 { d.fill(r(if e == 0 { q.x } else { m }, q.y, q.w / 2., 4.), 0., c(k[e].col)); for (i, s) in ["average", "lowest", "highest"].iter().enumerate() { d.text(at(e, i), q.y + 32., F::Text, 19., c(DIM), s, 0.5); } }
        for (i, (s, kind)) in ROWS.iter().enumerate() { let y = q.y + 42. + i as f32 * rh; if i & 1 == 0 { d.fill(r(q.x, y, q.w, rh), 0., c(ROW)) } let b = y + rh / 2. + 9.; d.text(m, b, F::Slim, 24., c(DIM), s, 0.5); let v = [self.runs.span(0, i), self.runs.span(1, i)]; for e in 0..2 { let less = matches!(i, 8..=11); let best = v[0].avg != v[1].avg && (v[e].avg > v[1 - e].avg) != less; d.text(at(e, 0), b + 1., F::Head, 28., c(if best { INK } else { DIM }), &tell(*kind, v[e].avg, true), 0.5); d.text(at(e, 1), b, F::Slim, 23., c(DIM), &tell(*kind, v[e].low, false), 0.5); d.text(at(e, 2), b, F::Slim, 23., c(DIM), &tell(*kind, v[e].top, false), 0.5); } } }

    /// the men who did most, by what they do in one game
    fn runs_men(&self, d: &mut Draw, q: R, k: [&Club; 2]) { let n = self.runs.count().max(1) as f32; let w = (q.w - 14.) / 2.; type Part = (&'static str, usize, usize, [&'static str; 4], [usize; 4]); let parts: [Part; 4] = [("Passing", PY, 2, ["thrown", "caught", "yards", "TD – INT"], [PA, PC, PY, PT]), ("Running", RY, 3, ["", "carries", "yards", "TD"], [N, RA, RY, RT]), ("Catching", CY, 4, ["", "catches", "yards", "TD"], [N, CA, CY, CT]), ("Defence", SK, 3, ["", "", "sacks", "picks"], [N, N, SK, IN])]; let rows = 12. + 4. * 0.95; let rh = (q.h - 8.) / rows;
        for e in 0..2 { let p = r(q.x + e as f32 * (w + 14.), q.y, w, q.h); d.fill(p, 0., c(PANEL)); d.fill(r(p.x, p.y, p.w, 4.), 0., c(k[e].col)); let men = self.runs.men(e); let mut y = p.y + 6.; let col = |i: usize| p.right() - 50. - (3 - i) as f32 * 92.;
            for (name, by, many, heads, what) in parts { d.fill(r(p.x, y, p.w, rh * 0.95), 0., c(0x1d222d)); d.text(p.x + 20., y + rh * 0.95 / 2. + 8., F::Head, 23., c(INK), name, 0.); for i in 0..4 { d.text(col(i), y + rh * 0.95 / 2. + 7., F::Text, 18., c(DIM), heads[i], 0.5); } y += rh * 0.95; let mut l: Vec<&(String, Line)> = men.iter().filter(|m| if by == SK { m.1[SK] + m.1[IN] > 0 } else { m.1[what[1]] > 0 }).collect(); l.sort_by_key(|m| std::cmp::Reverse(if by == SK { m.1[SK] + m.1[IN] } else { m.1[by] }));
                for j in 0..many { let b = y + rh / 2. + 8.; if j & 1 == 0 { d.fill(r(p.x, y, p.w, rh), 0., c(ROW)) } y += rh; let Some(m) = l.get(j) else { continue }; let z = d.fit(F::Slim, 23., &m.0, col(if by == PY { 0 } else if by == SK { 2 } else { 1 }) - p.x - 70.); d.text(p.x + 20., b, F::Slim, z, c(INK), &m.0, 0.); for i in 0..4 { if what[i] == N { continue } let v = m.1[what[i]] as f32 / n; let s = if what[i] == PT { format!("{v:.1} – {:.1}", m.1[PI] as f32 / n) } else { format!("{v:.1}") }; d.text(col(i), b, if i == 2 { F::Head } else { F::Slim }, 23., c(if i == 2 { INK } else { DIM }), &s, 0.5); } } } } }

    /// every score; a touch opens that game's report
    fn runs_list(&self, d: &mut Draw, hot: &mut Vec<Hot>, q: R, k: [&Club; 2]) { let (w, h) = (q.w / 5., q.h / 10.); for i in 0..MEETINGS { let b = r(q.x + (i / 10) as f32 * w, q.y + (i % 10) as f32 * h, w - 6., h - 6.); let Some(Some(g)) = self.runs.games.get(i) else { d.fill(b, 4., c(0x1d222d)); d.text(b.x + 18., b.mid().1 + 7., F::Text, 18., c(LINE), &(i + 1).to_string(), 0.); continue }; let on = self.marked(hot.len()); d.fill(b, 4., if on { c(0xf3f5f9) } else { c(PANEL) }); let (hi, lo) = if on { (c(0x151a22), c(0x4a5365)) } else { (c(INK), c(DIM)) }; let m = b.mid(); d.text(b.x + 18., m.1 + 7., F::Text, 18., lo, &(i + 1).to_string(), 0.); let x = b.x + b.w * 0.56; d.text(x, m.1 + 9., F::Slim, 25., lo, "–", 0.5);
        for e in 0..2 { let s = if e == 0 { -1. } else { 1. }; let win = g.score[e] > g.score[1 - e]; d.text(x + s * 34., m.1 + 10., if win { F::Head } else { F::Slim }, 27., if win { hi } else { lo }, &g.score[e].to_string(), 0.5); self.crest(d, x + s * 84., m.1, (h * 0.32).min(20.), k[e]); } hot.push(Hot { r: b, label: format!("Game {}", i + 1), act: Do::App(310 + i as u32), tool: false }) } }
}

#[cfg(test)] mod tests { use super::*;
    fn report(a: i32, b: i32) -> String { format!("Results from Game 1\r\n----------------1----2----3----4----Total---\r\n Visitors       0    6    3    0       {b}\r\n Homers         0    0    3    7      {a}\r\n--------------------------------------------\r\n\r\nFirst Downs       15             20\r\n  Run-Pass-Pen    5 - 9 - 1      7 - 13 - 0\r\n3rd Down Conv     5 - 10 - 50.0%  6 - 12 - 50.0%\r\nTime of poss      27:43          32:17\r\nTotal Net Yards   200            420\r\n  Plays - Avg     50 - 4.0       70 - 6.0\r\nNet Yards Rush    -5             136\r\n  R Plays - Avg   29 - 2.4       30 - 4.5\r\nNet Yards Pass    205            284\r\n  Sacks - Yards   4 - 31         1 - 5\r\nPunts - Avg       6 - 41.8       4 - 35.5\r\nPenalty - Yards   5 - 42         12 - 115\r\nFumbles - Lost    1 - 0          3 - 2\r\n\r\n Individual Statistical Results\r\n\r\n Homers   - Rushers\r\n No. Pos   Att  Yds   Avg   Lg  TD\r\n 34  RB     10   40   4.0    9   1       Test Runner\r\n") }
    #[test] fn fifty() { let mut u = Runs::new([1, 2, 0, 3]); for (i, (a, b)) in [(20, 10), (7, 13), (14, 14), (31, 0)].into_iter().enumerate() { u.put(i * 2, Some(report(a, b))) } u.put(9, Some("nothing".into())); u.put(11, None);
        assert_eq!((u.count(), u.won(), u.lost, u.open().len()), (4, [2, 1, 1], 2, 46)); assert_eq!(u.span(0, 0), Span { low: 7., avg: 18., top: 31. }); assert_eq!(u.span(1, 2).avg, 50.); assert_eq!(u.span(0, 4).avg, -5.); assert_eq!(u.span(1, 6).avg, 6.); assert_eq!(tell(Kind::Clock, u.span(0, 7).avg, true), "27:43"); assert_eq!([8, 9, 10, 11].map(|k| u.span(1, k).avg), [2., 1., 4., 115.]);
        let m = u.men(0); assert_eq!((m.len(), &m[0].0[..], m[0].1[RY], m[0].1[RT], m[0].1[GAMES]), (1, "Test Runner", 160, 4, 4)); let v = Runs::read(&u.write()).unwrap(); assert_eq!((v.what, &v.games, v.lost), (u.what, &u.games, 0)); assert!(Runs::read("fifty\t99\t0\t0\t0\n").is_none() && Runs::read("").is_none()) }
}
