//! Reads the game's text screen: what can be chosen there, where it stands and which key it needs.
use crate::pix::{rect, uncp, Rect};
pub type Chars = [u8; 4000];
#[derive(Clone, PartialEq, Debug)] pub enum Do { Key(u8, u8), Team(usize, usize), App(u32) }
#[derive(Clone, PartialEq, Debug)] pub struct Item { pub label: String, pub cell: Rect, pub act: Do }
#[derive(Clone, Copy, PartialEq, Debug)] pub enum Kind { Plays, Groups, Coach, Toggles, Teams, Answers, Men }
/// things that belong together; `area` in letters (column, row, breadth, height) is what is shown larger
#[derive(Clone, PartialEq, Debug)] pub struct Group { pub kind: Kind, pub left: bool, pub area: Rect, pub items: Vec<Item> }
#[derive(Clone, Copy, PartialEq, Debug, Default)] pub enum Arrows { #[default] No, Teams, Roster(bool), Pages, Saves }
#[derive(Clone, PartialEq, Debug, Default)] pub struct Seen { pub groups: Vec<Group>, pub arrows: Arrows, pub press: bool, pub keypad: bool }

pub fn row(t: &Chars, r: usize) -> String { (0..80).map(|c| uncp(t[(r * 80 + c) * 2])).collect() }
fn at(t: &Chars, c: usize, r: usize) -> u8 { t[(r * 80 + c) * 2] }
/// the keys the two coaches have: function keys on the left, the number pad on the right
pub fn number(left: bool, n: usize) -> Do { if left { Do::Key(0, 0x3a + n as u8) } else { let n = n % 10; Do::Key(b'0' + n as u8, [0x52, 0x4f, 0x50, 0x51, 0x4b, 0x4c, 0x4d, 0x47, 0x48, 0x49][n]) } }
pub fn letter(c: char) -> Do { let k = c.to_ascii_lowercase() as u8; let s = b"\0\x1b1234567890-=\x08\tqwertyuiop[]\r\0asdfghjkl;'`\0\\zxcvbnm,./".iter().position(|&x| x == k).unwrap_or(0x39) as u8; Do::Key(k, s) }
/// Alt with a letter
pub fn alt(c: char) -> Do { let Do::Key(_, s) = letter(c) else { unreachable!() }; Do::Key(0, s) }
pub const NEXT: Do = Do::Key(32, 0x39); pub const ENTER: Do = Do::Key(13, 0x1c); pub const ESC: Do = Do::Key(27, 1); pub const UP: Do = Do::Key(0, 0x48); pub const DOWN: Do = Do::Key(0, 0x50); pub const LEFT: Do = Do::Key(0, 0x4b); pub const RIGHT: Do = Do::Key(0, 0x4d); pub const PGUP: Do = Do::Key(0, 0x49); pub const PGDN: Do = Do::Key(0, 0x51);
/// one step back in a coach's play lists
pub fn back(left: bool) -> Do { if left { ESC } else { Do::Key(b'-', 0x4a) } }
pub fn coach(left: bool) -> Do { if left { Do::Key(b'\\', 0x2b) } else { Do::Key(b'/', 0x35) } }
pub fn timeout(left: bool) -> Do { if left { Do::Key(b'|', 0x2b) } else { Do::Key(b'?', 0x35) } }

/// keys of a roster window: up, down, left, right, page up, page down, pick, close
pub fn roster(left: bool) -> [Do; 8] { if left { [Do::Key(0, 0x3b), Do::Key(0, 0x3f), Do::Key(0, 0x3d), Do::Key(0, 0x3e), Do::Key(0, 0x3c), Do::Key(0, 0x40), Do::Key(9, 15), ESC] } else { [number(false, 8), number(false, 2), number(false, 4), number(false, 6), number(false, 9), number(false, 3), ENTER, back(false)] } }

/// Whether the home team has the left side: the windows of the two coaches bear their team's name; the score names the visitors first. None if no such window is open.
pub fn home_left(t: &Chars) -> Option<bool> {
    let n: Vec<String> = [1, 2].iter().map(|r| (9..19).map(|c| uncp(at(t, c, *r))).collect::<String>().trim().to_string()).collect(); if !(43..70).any(|c| uncp(at(t, c, 0)) == 'T' && uncp(at(t, c + 1, 0)) == 'i') || n[0].len() < 3 || n[1].len() < 3 { return None }
    for r in 3..24 { let l: Vec<char> = (0..80).map(|c| uncp(at(t, c, r))).collect(); for (i, n) in n.iter().enumerate() { let w: Vec<char> = n.chars().collect(); for c in 1..80 - w.len() { if l[c..c + w.len()] != w[..] { continue }
        let raw = |c: usize| if c < 80 { at(t, c, r) } else { 0 }; let line = |c: usize| matches!(raw(c), 196 | 205); let mut b = c - 1; if l[..c].ends_with(&"Coach: ".chars().collect::<Vec<_>>()) { b = c - 8 } let title = l[b] == ' ' && b > 0 && line(b - 1) && raw(c + w.len()) == 32 && line(c + w.len() + 1);
        if title { return Some((c < 40) == (i == 1)) } } } } None }

/// the upper left corner of an open roster
fn roster_at(t: &Chars) -> Option<(usize, usize)> { for r in 3..9 { for c in (0..3).chain(38..50) { if matches!(at(t, c, r), 201 | 218 | 213 | 214) { let s: String = (c..(c + 38).min(80)).map(|i| uncp(at(t, i, r + 2))).collect(); if s.contains("No. Pos") && s.contains("Strt") { return Some((c, r)) } } } } None }
/// the man an open roster points at
pub fn marked_man(t: &Chars) -> Option<(usize, usize)> { let (c, r) = roster_at(t)?; (r + 4..24).find(|y| (c + 1..c + 3).any(|x| at(t, x, *y) == 16)).map(|y| (c, y)) }

/// numbered lines between two upright borders, from row `r` on; column of the left border
fn numbered(t: &Chars, c: usize, r: usize) -> Option<(usize, Vec<(usize, String)>)> {
    let mut v = vec![]; let mut w = 0;
    for k in 1..=10usize { let y = r + k - 1; if y > 24 || at(t, c, y) != 186 { break }
        let e = (c + 4..80.min(c + 34)).find(|&x| at(t, x, y) == 186)?; if w == 0 { w = e - c + 1 } else if w != e - c + 1 { break }
        let s: String = (c + 1..e).map(|x| uncp(at(t, x, y))).collect(); let s = s.trim(); let d: String = s.chars().take_while(|c| c.is_ascii_digit()).collect(); if d.parse() != Ok(k) && !(k == 10 && d == "0") { break } let s = s[d.len()..].to_string(); if !s.starts_with(' ') { break } v.push((y, s.trim().to_string())) }
    if v.is_empty() { None } else { Some((w, v)) }
}
fn answers(s: &str) -> Vec<(char, String)> {
    let l = s.to_ascii_lowercase(); if l.contains("(y/n)") || l.contains("press y or n") { return vec![('y', "YES".into()), ('n', "NO".into())] }
    // "Press C for Computer coach, H for Human coach", "press K to Kick or R to Receive:"
    let Some(p) = l.find("press ") else { return vec![] }; let mut v = vec![]; let w: Vec<&str> = s[p + 6..].split_whitespace().collect(); let mut i = 0;
    while i + 2 < w.len() { let k = w[i]; if k.len() == 1 && k.chars().all(|c| c.is_ascii_uppercase()) && matches!(w[i + 1], "for" | "to") { let mut n = vec![]; i += 2; while i < w.len() && !(w[i].len() == 1 || w[i] == "or") { let e = w[i].ends_with([',', ':', '.']); n.push(w[i].trim_end_matches([',', ':', '.'])); i += 1; if e { break } } if w.get(i) == Some(&"or") { i += 1 } let n = n.join(" ").replace("go ", "").replace(" coach", "").replace(" keypad", ""); v.push((k.chars().next().unwrap(), n.to_ascii_uppercase())) } else { i += 1 } }
    if v.len() < 2 { v.clear() } v
}

/// `human`: whether a person coaches on the left and on the right
pub fn scan(t: &Chars, human: [bool; 2]) -> Seen {
    let mut o = Seen::default(); let l: Vec<String> = (0..25).map(|r| row(t, r)).collect(); let any = |s: &str| l.iter().any(|x| x.contains(s));
    if any("Choose the home team") || any("Choose the visiting team") {
        o.arrows = Arrows::Teams; let mut items = vec![];
        for r in 2..25 { for (c, x) in [12usize, 40].into_iter().enumerate() { if at(t, x, r) == 186 && at(t, x + 24, r) == 186 { let s: String = (x + 2..x + 24).map(|i| uncp(at(t, i, r))).collect(); items.push(Item { label: s.trim().to_string(), cell: rect(x as i32 + 1, r as i32, 23, 1), act: Do::Team(c, r) }) } } }
        if !items.is_empty() { o.groups.push(Group { kind: Kind::Teams, left: false, area: rect(12, 2, 53, 23), items }) } return o;
    }
    if any("RESTORE GAME") && any("Press enter to restore") { o.arrows = Arrows::Saves; o.groups.push(Group { kind: Kind::Answers, left: false, area: rect(14, 4, 51, 9), items: vec![Item { label: "PLAY THIS GAME".into(), cell: Rect::default(), act: ENTER }, Item { label: "CANCEL".into(), cell: Rect::default(), act: NEXT }] }); return o }
    if any("exit NFL Challenge") && any("continue this game") { o.groups.push(Group { kind: Kind::Answers, left: false, area: rect(14, 7, 51, 12), items: vec![Item { label: "PLAY ON".into(), cell: Rect::default(), act: NEXT }, Item { label: "OPEN ANOTHER".into(), cell: Rect::default(), act: letter('r') }, Item { label: "STOP HERE".into(), cell: Rect::default(), act: letter('x') }] }); return o }
    if any("toggle coach") { let mut items = vec![]; for r in 4..24 { let s = &l[r]; if let Some(p) = s.find("==") { let k: Vec<char> = s[..p].trim_end().chars().collect(); let b: Vec<u8> = k[k.len().saturating_sub(2)..].iter().map(|c| if c.is_ascii() { *c as u8 } else { 0 }).collect(); if b.len() == 2 && b[0] == b'F' && (b'1'..=b'4').contains(&b[1]) { let n = (b[1] - b'0') as usize; let what: String = s[p + 2..].split("==").next().unwrap_or("").trim().to_string();
            items.push(Item { label: format!("LEFT TEAM: {what}"), cell: rect(17, r as i32, 22, 1), act: number(true, n) }); items.push(Item { label: format!("RIGHT TEAM: {what}"), cell: rect(39, r as i32, 22, 1), act: number(false, n) }) } } }
        if !items.is_empty() { o.groups.push(Group { kind: Kind::Toggles, left: false, area: rect(16, 5, 47, 13), items }); o.press = true; return o } }
    if any("Use PgUp and PgDn") { o.arrows = Arrows::Pages; o.press = true; return o }
    if let Some((c, r)) = roster_at(t) { let left = c < 40; if !human[!left as usize] { return o } o.arrows = Arrows::Roster(left);
        let items: Vec<Item> = (r + 4..24).take_while(|y| matches!(at(t, c, *y), 179 | 186)).filter(|y| at(t, c + 3, *y).is_ascii_digit() || at(t, c + 2, *y).is_ascii_digit()).map(|y| { let s: String = (c + 2..c + 25).map(|i| uncp(at(t, i, y))).collect(); Item { label: s.split_whitespace().collect::<Vec<_>>().join(" "), cell: rect(c as i32 + 1, y as i32, 36, 1), act: Do::Team(c, y) } }).collect();
        if !items.is_empty() { o.groups.push(Group { kind: Kind::Men, left, area: rect(c as i32, r as i32, 38, 20), items }) } }
    if any("1 - PAT") && any("2 - Go for two") { o.groups.push(Group { kind: Kind::Answers, left: false, area: rect(24, 13, 32, 6), items: vec![Item { label: "PAT".into(), cell: Rect::default(), act: letter('1') }, Item { label: "GO FOR TWO".into(), cell: Rect::default(), act: letter('2') }] }); return o }
    // questions
    for (r, s) in l.iter().enumerate() { let a = answers(s); if a.is_empty() { continue } if s.contains("Right keypad") { o.keypad = true; return o }
        o.groups.push(Group { kind: Kind::Answers, left: false, area: rect(0, r as i32, 80, 1), items: a.into_iter().map(|(k, n)| Item { label: n, cell: Rect::default(), act: letter(k) }).collect() }); return o }
    // "1 to accept, 2 to decline" and the like, on the side of the coach who is asked
    for r in 3..23 { if let Some(p) = l[r].find("1 to ") { let c = l[r][..p].chars().count(); if at(t, c, r + 1) != b'2' { continue } let left = c < 40; if !human[!left as usize] { continue }
        let word = |y: usize| -> String { (c + 5..80).map(|x| at(t, x, y)).take_while(|b| (32..127).contains(b)).map(|b| b as char).collect::<String>().trim().to_ascii_uppercase() }; let mut items = vec![]; let mut y = r; while y < 24 && at(t, c, y) == b'1' + (y - r) as u8 { items.push(Item { label: word(y), cell: Rect::default(), act: number(left, y - r + 1) }); y += 1 }
        o.groups.push(Group { kind: Kind::Answers, left, area: rect(0, 2, 80, 1), items }); return o } }
    // a coach's own window lies above everything else of that side; a coach who is ready waits for the other one
    let mut busy = [false; 2]; for g in &o.groups { busy[!g.left as usize] = true }
    for r in 3..24 { for c in 0..60 { let left = c < 40; if busy[!left as usize] || at(t, c, r) != 201 || !l[r].chars().skip(c).take(30).collect::<String>().contains("Coach:") { continue } let Some((w, v)) = numbered(t, c, r + 1) else { continue };
        busy[!left as usize] = true; let last = v.last().map(|x| x.0).unwrap_or(r); if l.get(last + 1).is_some_and(|s| s.chars().skip(c).take(30).collect::<String>().contains("Ready")) { continue }
        o.groups.push(Group { kind: Kind::Coach, left, area: rect(c as i32, r as i32, w as i32, v.len() as i32 + 2), items: v.into_iter().enumerate().map(|(i, (y, s))| Item { label: s, cell: rect(c as i32 + 1, y as i32, w as i32 - 2, 1), act: number(left, i + 1) }).collect() }) } }
    // the play lists: the upper one of a side is the one that listens
    for (side, c) in [(0usize, 0usize), (1, 58)] { if !human[side] || busy[side] { continue } let mut lists = 0; let mut first = None;
        for r in 3..25 { if at(t, c, r) == 186 && at(t, c, r - 1) != 186 { if let Some(x) = numbered(t, c, r) { lists += 1; if first.is_none() { first = Some((r, x)) } } } }
        if let Some((r, (w, v))) = first { let up = r > 0 && at(t, c + 1, r - 1) == 205; o.groups.push(Group { kind: if lists > 1 { Kind::Plays } else { Kind::Groups }, left: side == 0, area: rect(c as i32, r as i32 - up as i32, w as i32, v.len() as i32 + 1 + up as i32), items: v.into_iter().enumerate().map(|(i, (y, s))| Item { label: s, cell: rect(c as i32 + 1, y as i32, w as i32 - 2, 1), act: number(side == 0, i + 1) }).collect() }) } }
    if any("ress any key") || any("any other key") { o.press = true } o
}
/// where the game's own pointer stands in the lists of teams
pub fn pointer(t: &Chars) -> Option<(usize, usize)> { for r in 2..25 { for (c, x) in [12usize, 40].into_iter().enumerate() { if at(t, x, r) == 186 && (x + 1..x + 4).any(|i| at(t, i, r) == 16) { return Some((c, r)) } } } None }

#[cfg(test)] mod tests {
    use super::*;
    fn put(t: &mut Chars, c: usize, r: usize, s: &str) { for (i, x) in s.chars().enumerate() { t[(r * 80 + c + i) * 2] = crate::pix::cp(x) } }
    #[test] fn questions() { assert_eq!(answers("  Press C for Computer coach, H for Human coach "), vec![('C', "COMPUTER".into()), ('H', "HUMAN".into())]); assert_eq!(answers("Bills, press K to Kick or R to Receive:"), vec![('K', "KICK".into()), ('R', "RECEIVE".into())]); assert_eq!(answers(" Press H for Heads or T for Tails ").len(), 2); assert_eq!(answers("Exit (y/n)?").len(), 2); assert!(answers("Game Frozen, Press any key to continue").is_empty()) }
    #[test] fn lists() { let mut t = [0u8; 4000]; for i in 0..2000 { t[i * 2] = 32 }
        put(&mut t, 58, 10, "╔═════ Bengals ════╗"); for (i, s) in ["Short yardage", "3-4 Normal", "4-3 Normal", "Long yardage"].iter().enumerate() { put(&mut t, 58, 11 + i, &format!("║ {} {:<17}║", i + 1, s)) } put(&mut t, 58, 15, "╚══════════════════╝");
        let s = scan(&t, [false, true]); assert_eq!(s.groups.len(), 1); assert_eq!(s.groups[0].kind, Kind::Groups); assert_eq!(s.groups[0].items[1].label, "3-4 Normal"); assert_eq!(s.groups[0].items[3].act, Do::Key(b'4', 0x4b)); assert!(scan(&t, [true, false]).groups.is_empty()) }
    /// the tenth play has the number 0
    #[test] fn tenth() { let mut t = [0u8; 4000]; for i in 0..2000 { t[i * 2] = 32 } put(&mut t, 58, 3, "╔══════════════════╗"); for i in 0..10 { put(&mut t, 58, 4 + i, &format!("║ {} {:<15}║", (i + 1) % 10, format!("Play {i}."))) } put(&mut t, 58, 14, "╚══════════════════╝");
        let s = scan(&t, [false, true]); assert_eq!(s.groups[0].items.len(), 10); assert_eq!(s.groups[0].items[9].act, Do::Key(b'0', 0x52)) }
}
