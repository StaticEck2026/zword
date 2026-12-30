//! What the running game knows and its old screens hardly show: where the men are during a play, who they are, how good they are.
use crate::core::M;
/// one man of a squad; `rate`: height in inches, weight, years, speed over 40 yards in tenths, run, receive, block, pass, kick
#[derive(Clone, Default, PartialEq, Debug)] pub struct Man { pub no: u8, pub pos: u8, pub rate: [u16; 9], pub name: String }
/// a squad with who starts where (`base`, in the order of SPOTS) and the eleven of this play (`now`)
#[derive(Clone, Default, PartialEq, Debug)] pub struct Side { pub short: String, pub full: String, pub men: Vec<Man>, pub base: Vec<u8>, pub now: Vec<u8> }
/// `dist` yards to the goal the offence plays towards, `togo` to a first down; `men`: offence (kind 0), defence (1), ball (2) with their place on the old field picture; `line` where the play began in it
#[derive(Clone, Default, PartialEq, Debug)] pub struct Live { pub men: Vec<[i16; 3]>, pub line: i16, pub dist: i16, pub togo: i16, pub sides: [Side; 2], raw: Vec<u8> }
pub const POS: [&str; 11] = ["OL", "C", "TE", "WR", "RB", "QB", "DL", "LB", "DB", "P", "K"];
pub const SPOTS: [&str; 34] = ["LT", "LG", "C", "RG", "RT", "TE", "SE", "FL", "FB", "HB", "QB", "TE2", "TE3", "WR3", "RE", "NT", "DT", "LE", "ROLB", "RILB", "MLB", "LOLB", "RCB", "LCB", "SS", "FS", "NB", "DB", "", "", "P", "K", "PR", "KR"];
const DATA: usize = 0x25860; const FIELD: usize = DATA + 0xa492; const LINE: usize = DATA + 0x8755; const SQUADS: usize = 0x2a9cc; const SQUAD: usize = 782; const NAMES: [usize; 2] = [0x2dc2f, 0x2dc60];
impl Live {
    /// the home team comes first
    pub fn take(&mut self, m: &[u8]) {
        let w = |a: usize| i16::from_le_bytes([m[a], m[a + 1]]); self.men.clear(); self.men.extend((0..23).map(|i| [w(FIELD + i * 6), w(FIELD + i * 6 + 2), w(FIELD + i * 6 + 4)])); self.line = w(LINE); self.dist = w(0x2c3a5); self.togo = w(0x2c3a7);
        let raw = &m[SQUADS..SQUADS + 2 * SQUAD]; let names = &m[NAMES[0]..NAMES[1] + 40]; if self.raw.len() == raw.len() + names.len() && self.raw[..raw.len()] == *raw && self.raw[raw.len()..] == *names { return } self.raw.clear(); self.raw.extend_from_slice(raw); self.raw.extend_from_slice(names);
        let word = |a: usize, n: usize| -> String { m[a.min(m.len() - n)..].iter().take(n).take_while(|c| (32..127).contains(*c)).map(|c| *c as char).collect() };
        for t in 0..2 { let b = SQUADS + t * SQUAD; let s = &mut self.sides[t]; s.short = word(NAMES[t], 15); s.full = word(NAMES[t] + 16, 28);
            s.men = (0..49).map(|i| { let r = &m[b + i * 15..b + i * 15 + 15]; let a = ((r[13] as usize) | (r[14] as usize) << 8) * 16 + (r[11] as usize | (r[12] as usize) << 8); let mut rate = [0u16; 9]; for (k, v) in rate.iter_mut().enumerate() { *v = r[2 + k] as u16 } rate[1] += 150; Man { no: r[0], pos: r[1], rate, name: if a > 0x20000 && a < 0xa0000 { word(a, 30) } else { String::new() } } }).collect();
            s.base = m[b + 735..b + 769].to_vec(); s.now = m[b + 769..b + 780].to_vec(); }
    }
}
impl M { pub fn live(&self, l: &mut Live) { l.take(&self.mem) } }
