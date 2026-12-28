//! The fight with more to it. Punch: a jab, with the pad forward a cross, down a hook to the body, up an uppercut, away a haymaker.
//! Block: high, with down low. Both buttons, or block with the pad forward, takes hold of him. Holding each other: punch
//! is a short punch, block again and again pulls his shirt until it is over his head, away and punch pushes him off. Who has the shirt
//! over his head sees nothing until he has worked himself out of it. Only plays with the new skating; the old fight stays as it was.
use crate::{code::*, course::*, fights::*, state::Game};
pub const STANCE: u8 = 0; pub const GLOVES: u8 = 1; pub const STEP: u8 = 2; pub const JAB: u8 = 3; pub const CROSS: u8 = 4; pub const HOOK: u8 = 5; pub const UPPER: u8 = 6; pub const HAY: u8 = 7; pub const HIGH: u8 = 8;
pub const LOW: u8 = 9; pub const BACK: u8 = 10; pub const FACE: u8 = 11; pub const GUT: u8 = 12; pub const STAGGER: u8 = 13; pub const GRAB: u8 = 14; pub const HOLD: u8 = 15; pub const SHORT: u8 = 16; pub const PULL: u8 = 17; pub const BLIND: u8 = 18;
pub const SHOVE: u8 = 19; pub const OUT: u8 = 20; pub const WIN: u8 = 21; pub const UP: u8 = 22; pub const FREE: u8 = 23;
/// pictures each lasts; 0: goes round
const LONG: [u16; 24] = [0, 44, 0, 15, 22, 20, 26, 36, 0, 0, 18, 18, 20, 35, 19, 0, 15, 30, 0, 22, 0, 0, 18, 14];
/// picture of the blow, how far it reaches, what it costs him, high or low
const BLOW: [(u16, f32, i8, bool); 5] = [(6, 38.0, 1, true), (8, 42.0, 2, true), (8, 39.0, 2, false), (12, 35.0, 3, true), (20, 45.0, 4, true)];
pub const LIFE: i8 = 15;
#[derive(Clone, Copy, Default, Debug)]
pub struct Man { pub act: u8, pub t: u16, pub x: f32, v: f32, pub life: i8, was: u8, wait: u16, next: u8, aim: u8, blind: i16, struck: bool }
#[derive(Clone, Copy, Default, Debug)]
pub struct Brawl { pub on: bool, pub men: [Man; 2], /** the shirts: 1 the left man has the right one's nearly over his head, -1 the other way round */ pub tug: f32, hold: u16, dice: u32, over: u16,
    /** the last blow: where, how hard (0 blocked), how long ago */ pub hit: (f32, f32, u8, u16), pub hits: u16 }
impl Brawl { fn chance(&mut self) -> f32 { let mut d = self.dice | 1; d ^= d << 13; d ^= d >> 17; d ^= d << 5; self.dice = d; (d >> 8 & 0xffff) as f32 / 65536.0 } }
fn begin(m: &mut Man, act: u8) { m.act = act; m.t = 0; m.struck = false; m.next = 0 }
fn noise(g: &mut Game, n: u8) { g.a = n; sound(g) }
pub fn wanted(g: &Game) -> bool { g.fixes && g.smooth }
fn easy(a: u8) -> bool { matches!(a, STANCE | STEP | HIGH | LOW) }
/// one picture of the fight
pub fn round(g: &mut Game) {
    if !g.brawl.on {
        let dice = (g.ram[0x1b] as u32) << 8 | (g.ram[0x608] as u32) << 16 | g.luck | 1; let mut b = Brawl { on: true, dice, ..Default::default() };
        for (i, m) in b.men.iter_mut().enumerate() { m.x = [102.0, 150.0][i]; m.life = LIFE; m.act = GLOVES; m.wait = 20; m.t = 0 }
        g.brawl = b; g.ram[0x648] = 5; g.ram[0x649] = 5
    }
    for s in 0..2 { g.ram[0x5aa + s] = 0; g.ram[0x5ac + s] = 0 }
    let mut b = g.brawl; let keys = [read(g, &mut b, 0), read(g, &mut b, 1)];
    if b.over > 0 { finish(g, &mut b); g.brawl = b; return }
    // who holds whom is one thing the two do together
    if b.men[0].act == HOLD || b.men[1].act == HOLD || b.men.iter().any(|m| matches!(m.act, SHORT | PULL)) { together(g, &mut b, keys) }
    else { for i in 0..2 { alone(g, &mut b, i, keys[i]) } }
    for m in &mut b.men { m.t += 1; if LONG[m.act as usize] > 0 && m.t >= LONG[m.act as usize] && !matches!(m.act, PULL | SHORT | UP) { let next = m.next; begin(m, STANCE); m.next = next } }
    b.hit.3 = b.hit.3.saturating_add(1); slide(&mut b); g.brawl = b;
}
/// nobody through anybody, nobody out of the picture
fn slide(b: &mut Brawl) {
    for m in &mut b.men { m.x += m.v; m.v *= 0.84 }
    let near = if b.men.iter().any(|m| matches!(m.act, OUT | WIN)) { 0.0 } else { 27.0 }; let d = b.men[1].x - b.men[0].x; if d < near { b.men[0].x -= (near - d) / 2.0; b.men[1].x += (near - d) / 2.0 }
    let (lo, hi) = (44.0 - b.men[0].x, b.men[1].x - 212.0); if lo > 0.0 { b.men[0].x += lo; b.men[1].x = b.men[1].x.max(b.men[0].x + near) } if hi > 0.0 { b.men[1].x -= hi; b.men[0].x = b.men[0].x.min(b.men[1].x - near) }
}
/// held buttons in the way the man sees them: 1 forward, 2 back, 4 down, 8 up, 0x40 punch, 0x80 block; the new ones shifted by eight
fn read(g: &Game, b: &mut Brawl, i: usize) -> u16 {
    let own = g.ram[0x1c] == 0 && (i == 0 || g.ram[0x1d] != 0);
    let k = if own { let k = g.ram[0xf1 + i]; if i == 1 { k & !3 | (k & 1) << 1 | (k & 2) >> 1 } else { k } } else { think(g, b, i) };
    let new = k & !b.men[i].was; b.men[i].was = k; k as u16 | (new as u16) << 8
}
/// what the computer presses
fn think(g: &Game, b: &mut Brawl, i: usize) -> u8 {
    let level = (g.ram[0x28] as usize).min(2); let (me, he) = (b.men[i], b.men[1 - i]); let d = b.men[1].x - b.men[0].x; let c = b.chance(); let up = me.was & 0xc0 == 0;
    match me.act {
        HOLD | PULL => { if !up { return 0 } let q = [(0.05, 0.022), (0.075, 0.03), (0.105, 0.04)][level]; if c < q.0 { 0x80 } else if c < q.0 + q.1 { 0x40 } else if c > 0.997 { 0x42 } else { 0 } }
        SHORT => 0,
        BLIND => if up && c < [0.06, 0.09, 0.13][level] { 0x40 } else { 0 },
        _ => {
            if he.act == BLIND { return if d > 34.0 { 1 } else if up && c < [0.05, 0.07, 0.1][level] { 0x40 } else { 0 } }
            // he swings: block in time, or not
            if (JAB..=HAY).contains(&he.act) && he.t == 3 && c < [0.2, 0.3, 0.46][level] { b.men[i].aim = if he.act == HOOK { 0x84 } else if he.act >= UPPER && c < 0.15 { 2 } else { 0x80 }; b.men[i].wait = 14 + BLOW[(he.act - JAB) as usize].0; return b.men[i].aim }
            if b.men[i].wait > 0 { b.men[i].wait -= 1; let a = b.men[i].aim; return if a & 0xc0 == 0x40 && me.act != STANCE && me.act != STEP { 0 } else if a & 0xc0 == 0x40 || a == 0x81 { 0 } else { a } }
            let c = b.chance(); let r = b.chance(); let rest = [44.0, 36.0, 26.0][level];
            let (a, w) = if d > 44.0 { (1, 8.0) } else if c < 0.3 { (0x40, rest * r) } else if c < 0.46 { (0x41, rest * r) } else if c < 0.6 { (0x44, rest * r) } else if c < 0.68 { (0x48, rest * r) } else if c < 0.74 { (0x42, rest) } else if c < 0.86 { (0x81, 12.0) } else if c < 0.92 { (2, 14.0) } else { (0, rest) };
            b.men[i].aim = a; b.men[i].wait = 6 + w as u16; a
        }
    }
}
fn swing(k: u16) -> u8 { if k & 4 != 0 { HOOK } else if k & 8 != 0 { UPPER } else if k & 1 != 0 { CROSS } else if k & 2 != 0 { HAY } else { JAB } }
fn alone(g: &mut Game, b: &mut Brawl, i: usize, k: u16) {
    let to = [1.0, -1.0][i]; let d = b.men[1].x - b.men[0].x; let he = b.men[1 - i]; let punch = k & 0x4000 != 0; let block = k & 0x80 != 0;
    let m = &mut b.men[i];
    if m.act == BLIND { m.blind -= if k & 0xff00 != 0 { 7 } else { 1 }; m.v += to * if m.t / 40 & 1 == 0 { 0.03 } else { -0.05 }; if m.blind <= 0 { begin(m, FREE); if d < 40.0 && easy(he.act) { begin(&mut b.men[1 - i], BACK); b.men[1 - i].v = to * 1.6 } } return }
    if matches!(m.act, OUT | WIN | GLOVES | UP | FREE) { return }
    // both buttons, one a little after the other, is the hold too
    let grab = punch && block || k & 0x8000 != 0 && k & 1 != 0 || k & 0x8000 != 0 && k & 0x40 != 0 && (m.act == JAB || m.act == CROSS) && m.t < 6;
    if easy(m.act) || grab && (JAB..=CROSS).contains(&m.act) && m.t < 6 {
        if grab { begin(m, GRAB) }
        else if punch || m.next != 0 { let a = if punch { swing(k) } else { m.next }; let a = if a == JAB && he.act == BLIND { CROSS } else { a }; begin(m, a) }
        else if block { let a = if k & 4 != 0 { LOW } else { HIGH }; if m.act != a { begin(m, a) } }
        else if k & 1 != 0 && d > 30.0 { if m.act != STEP { begin(m, STEP) } m.x += to * 0.85 }
        else if k & 2 != 0 { if (JAB..=HAY).contains(&he.act) && he.t < BLOW[(he.act - JAB) as usize].0 { begin(m, BACK) } else { if m.act != STEP { begin(m, STEP) } m.x -= to * 0.7 } }
        else if m.act != STANCE { begin(m, STANCE) }
        return
    }
    if punch && m.t > 5 && m.next == 0 && (JAB..=HAY).contains(&m.act) { let a = swing(k); m.next = if a == JAB && m.act == JAB { CROSS } else { a } }
    let t = m.t; let act = m.act;
    if (JAB..=HAY).contains(&act) || act == GRAB {
        let (when, reach, cost, high) = if act == GRAB { (8, 41.0, 0, true) } else { BLOW[(act - JAB) as usize] };
        // he goes after his fist
        if t + 5 >= when && t < when && d > 31.0 && d < reach + 14.0 { m.x += to * 2.2 }
        if t != when || d > reach { return }
        if act == GRAB { if matches!(he.act, BACK | BLIND | OUT | STAGGER) || (JAB..=HAY).contains(&he.act) && he.t + 2 >= BLOW[(he.act - JAB) as usize].0 { return } b.tug = 0.0; b.hold = 0; for m in &mut b.men { begin(m, HOLD); m.v = 0.0 } noise(g, 0x12); return }
        blow(g, b, i, cost, high, act)
    }
}
/// a blow arrives
fn blow(g: &mut Game, b: &mut Brawl, i: usize, cost: i8, high: bool, act: u8) {
    let to = [1.0, -1.0][i]; let j = 1 - i; let he = b.men[j].act; if matches!(he, STAGGER | OUT | FREE) || he == BACK && high && b.men[j].t < 14 { return }
    let at = b.men[j].x - to * 4.0;
    if he == if high { HIGH } else { LOW } { b.men[j].v += to * 0.9; b.men[i].v -= to * 0.5; b.hit = (at - to * 6.0, if high { 123.0 } else { 136.0 }, 0, 0); b.hits += 1; if act != HAY { return } hurt(g, b, j, 1); return }
    b.hit = (at, if high { 122.0 } else { 137.0 }, cost as u8, 0); b.hits += 1; hurt(g, b, j, cost); noise(g, 0x11); if b.over > 0 { return }
    let m = &mut b.men[j]; m.v += to * (0.7 + cost as f32 * 0.35); if he == BLIND { m.blind -= 14; return } begin(m, if act >= UPPER { STAGGER } else if high { FACE } else { GUT })
}
fn hurt(g: &mut Game, b: &mut Brawl, j: usize, cost: i8) {
    let m = &mut b.men[j]; m.life = (m.life - cost).max(0); let left = ((m.life + 2) / 3) as u8;
    while g.ram[0x648 + j] > left { g.ram[0x648 + j] -= 1; g.x = j as u8; e_a72d(g) }
    if b.men[j].life == 0 { begin(&mut b.men[j], OUT); begin(&mut b.men[1 - j], WIN); b.men[j].v = [-1.2, 1.2][j]; b.over = 1; h_c340(g); noise(g, 0x16) }
}
/// the two hold each other
fn together(g: &mut Game, b: &mut Brawl, keys: [u16; 2]) {
    b.hold += 1; let mid = (b.men[0].x + b.men[1].x) / 2.0; let push = keys.map(|k| if k & 1 != 0 { 0.3 } else if k & 2 != 0 { -0.25 } else { 0.0 }); let go = push[0] - push[1] + libm::sinf(b.hold as f32 * 0.07) * 0.12;
    let (a, z) = (mid - 14.5 + go, mid + 14.5 + go); b.men[0].x += (a - b.men[0].x) * 0.35; b.men[1].x += (z - b.men[1].x) * 0.35;
    for i in 0..2 {
        let (k, j, s) = (keys[i], 1 - i, [1.0, -1.0][i]);
        match b.men[i].act {
            // over it goes: he feels it halfway through
            PULL => { if b.men[i].t == 8 { begin(&mut b.men[j], UP) } if b.men[i].t + 1 >= LONG[PULL as usize] { begin(&mut b.men[i], STANCE); begin(&mut b.men[j], BLIND); b.men[j].blind = 150; b.tug = 0.0 } return }
            SHORT => { let t = b.men[i].t; if t == 7 { let to = s; b.hit = (b.men[j].x - to * 4.0, 122.0, 1, 0); b.hits += 1; noise(g, 0x11); hurt(g, b, j, 1); if b.over > 0 { return } b.tug = (b.tug + s * 0.06).clamp(-1.0, 1.0) } if t + 1 >= LONG[SHORT as usize] { begin(&mut b.men[i], HOLD) } }
            HOLD => {
                if k & 0x4000 != 0 { if k & 2 != 0 { begin(&mut b.men[i], SHOVE); b.men[i].v = -s * 0.6; begin(&mut b.men[j], BACK); b.men[j].v = s * 2.6; return } begin(&mut b.men[i], SHORT) }
                else if k & 0x8000 != 0 { b.tug += s * 0.13; if b.tug * s >= 1.0 { begin(&mut b.men[i], PULL); if b.men[j].act != HOLD { begin(&mut b.men[j], HOLD) } noise(g, 0x12); return } }
            }
            _ => {}
        }
    }
    b.tug *= 0.996; if b.hold > 420 { for i in 0..2 { begin(&mut b.men[i], if i == 0 { SHOVE } else { BACK }); b.men[i].v = [-1.8, 1.8][i] } }
}
/// one lies down, one is happy; then on as the game always went on
fn finish(g: &mut Game, b: &mut Brawl) {
    b.over += 1; let lost = if b.men[0].act == OUT { 0 } else { 1 }; if b.over == 30 { noise(g, 0x4f + lost) }
    for m in &mut b.men { m.t = m.t.saturating_add(1) } b.hit.3 = b.hit.3.saturating_add(1); slide(b);
    if b.over > 150 { g.ram[0x82] = 0; g.ram[0x81] = lost; g.ram[0x80] = 3 }
}
