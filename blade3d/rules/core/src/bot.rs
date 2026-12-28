//! What the others do. Where each position stands for a puck so far up the ice was read off the classic (metres from his own goal line);
//! the nearest goes to the puck, the rest keep their places, look for free ice or stay with a man.
use crate::{game::*, law::BLUE, math::*, rink::*};
//                     puck at:    3     15    24    30    39    51
const OWN: [[f32; 6]; 3] = [[5.0, 8.0, 14.0, 19.0, 25.0, 34.5], [13.0, 21.0, 28.0, 32.5, 39.0, 49.5], [13.0, 18.0, 23.5, 28.0, 34.0, 43.5]]; // we have it: defence, wings, centre
const THEIRS: [[f32; 6]; 3] = [[4.0, 8.0, 13.0, 19.0, 24.0, 32.0], [11.0, 18.0, 24.0, 28.0, 36.0, 47.0], [8.0, 14.0, 21.0, 25.0, 32.0, 44.0]];
const AT: [f32; 6] = [3.0, 15.0, 24.0, 30.0, 39.0, 51.0];
fn row(t: &[f32; 6], x: f32) -> f32 { let l: Vec<(f32, f32)> = AT.iter().copied().zip(t.iter().copied()).collect(); along(&l, x) }
/// a number between 0 and 1 that stays the same for `every` ticks
fn chance(g: &Game, i: usize, every: u64, salt: u32) -> f32 { let mut d = Dice(((g.tick / every) as u32).wrapping_mul(2654435761) ^ (i as u32 + 1).wrapping_mul(40503) ^ salt.wrapping_mul(69069) ^ g.mood.wrapping_mul(747796405) | 1); d.next(); d.next(); d.next() }
fn place(g: &Game, i: usize, ours: bool) -> V2 {
    let m = &g.men[i]; let s = m.attack(); let puck = g.puck.flat(); let up = (puck.x * s + GOAL).clamp(0.0, 2.0 * GOAL); let kind = match m.role { 1 | 2 => 0, 3 | 5 => 1, _ => 2 }; let t = if ours { &OWN } else { &THEIRS }; let mut x = row(&t[kind], up) - GOAL; let lane = m.lane(); let deep = up > 36.0; let near = puck.y * lane > 0.0;
    let mut y = match (kind, ours) { (0, true) => lane * if deep { 5.5 } else { 4.5 } + puck.y * 0.15, (0, false) => lane * 2.6 + puck.y * 0.38, (1, true) => lane * if deep && !near { 2.2 } else if deep { 7.0 } else { 7.6 }, (1, false) => lane * 5.0 + puck.y * 0.25, (_, true) => if deep { -puck.y.signum() * 2.0 } else { puck.y * -0.3 }, _ => puck.y * 0.45 };
    if ours { y += 1.6 * ((g.tick as f32 * 0.011) + i as f32 * 2.1).sin(); x += 1.2 * ((g.tick as f32 * 0.007) + i as f32 * 1.3).sin();
        // nobody crosses the blue line before the puck does
        if puck.x * s < BLUE + 0.3 && kind != 0 { x = x.min(BLUE - 0.7); } }
    v2(x * s, y)
}
pub fn think(g: &Game, i: usize) -> Pad {
    let m = &g.men[i]; let s = m.attack(); let puck = g.puck.flat(); let mut p = Pad::default(); if g.draw > 0 && i == g.you && m.role == 4 && g.draw as f32 > g.drop as f32 + 6.0 + 22.0 * chance(g, i, 400, 21) && g.draw % 2 == 0 { p.stick = v2(-s, 0.8); p.held = B; return p; } if g.pause > 0 || g.draw > 0 || m.outside() { return p; }
    let had = g.holder.map(|h| g.men[h].team == m.team); let mate = |k: usize, o: &Skater| k != i && o.team == m.team && o.role != 0 && o.standing(); let foe = |o: &Skater| o.team != m.team && o.role != 0 && o.standing(); let gap = |q: V2| g.men.iter().filter(|o| foe(o)).map(|o| (o.p - q).len()).fold(99.0, f32::min);
    let mut to; let mut near; let mut hurry = 1.0f32;
    if g.holder == Some(i) {
        let goal = v2(s * GOAL, 0.0); let d = goal - m.p; let l = d.len(); let ahead = V2::turned(m.face); let pressed = g.men.iter().filter(|o| foe(o)).map(|o| { let q = o.p - m.p; let c = q.dot(ahead); if c < -0.8 { 9.0 } else { q.len() } }).fold(9.0, f32::min);
        // alone with the goalkeeper: in from one side, and then a hard one early, or across in front of him and in behind him
        if g.law.solo.is_some_and(|q| q.who == i) {
            let kind = g.mood % 10; let side = if g.mood % 2 == 0 { 1.0 } else { -1.0 }; let depth = GOAL - m.p.x * s; let deke = kind < 5;
            if m.act == Act::Wind { let k = chance(g, i, 90, 3); let y = if deke { -side } else if k < 0.6 { side } else { -side }; let high = if chance(g, i, 90, 4) < if deke { 0.9 } else { 0.2 } { 1.0 } else { -1.0 }; p.stick = v2(high * s, y); if m.wind < if deke { 3 } else { 12 } { p.held = C; } return p; }
            let some = |n: u32| (g.mood / 7 * (n * 2 + 3) % 1000) as f32 / 1000.0 - 0.5; let turn = if deke { 5.6 + some(1) } else { 5.5 + 3.0 * some(1) }; let to = if depth > turn { v2(s * (GOAL - turn + 2.0), side * (if deke { 1.2 } else { 3.9 } + 2.0 * some(2))) } else if deke { v2(m.p.x + s * 0.6, -side * 6.0) } else { goal };
            if depth < turn && (!deke || (puck.y - g.men.iter().find(|o| o.role == 0 && o.team != m.team).map_or(0.0, |o| o.p.y)) * -side > 0.2) || depth < if deke { 2.5 } else { 1.3 } { p.held = C; p.stick = v2(s, -side * 0.6); return p; }
            p.stick = (to - m.p).unit() * if depth < 14.0 && depth > turn - 1.0 && m.v.len() > if deke { 10.8 } else { 10.6 } { 0.0 } else { 1.0 }; return p;
        }
        if m.act == Act::Wind {
            // a corner, mostly the one the goalkeeper leaves open
            let k = chance(g, i, 90, 3); let open = g.men.iter().find(|o| o.role == 0 && o.team != m.team).map_or(0.0, |o| -(o.p.y - m.p.y * 0.1)); let y = if open.abs() > 0.35 && k < 0.7 { open.signum() } else if k < 0.5 { 1.0 } else { -1.0 }; let high = if chance(g, i, 90, 4) < 0.5 { 1.0 } else { -1.0 };
            p.stick = v2(high * s, y * 0.9); let hold = if l > 9.0 && gap(m.p) > 3.5 { 13 } else { 4 + (6.0 * chance(g, i, 90, 5)) as u16 }; if m.wind < hold { p.held = C; } return p;
        }
        // come in from his own side, then across the front of the goal
        let lane = if m.lane() != 0.0 { m.lane() } else if chance(g, i, 240, 1) < 0.5 { 1.0 } else { -1.0 }; let up = m.p.x * s;
        to = if up < BLUE { v2(s * (BLUE + 4.0), lane * 6.0) } else if up < GOAL - 7.0 { v2(s * (GOAL - 4.5), lane * 3.2) } else { v2(s * (GOAL - 2.6), -m.p.y.signum() * 2.4) }; if up > GOAL - 0.8 { to = v2(s * (GOAL + 1.6 - 3.5 * (m.p.y.abs() / 6.0).min(1.0)), if m.p.y.abs() > 3.5 { m.p.y.signum() * 2.6 } else { -m.p.y.signum() * 4.5 }); }
        for o in g.men.iter().filter(|o| foe(o)) { let q = o.p - m.p; if q.len() < 5.5 && q.dot(to - m.p) > 0.0 { let l = (to - m.p).unit().left(); let k = 1.0 - q.len() / 7.0; to += l * (if q.dot(l) > 0.0 { -7.5 } else { 7.5 } * k); } }
        let depth = GOAL - m.p.x * s; if depth > 1.4 && l < 15.0 && m.p.y.abs() < depth * 1.5 + 1.0 && wrap(d.angle() - m.face).abs() < 1.5 {
            let eager = if l < 5.0 { 0.10 } else if l < 9.0 { 0.035 } else { 0.012 } * if pressed < 2.5 { 1.8 } else { 1.0 } * m.card.off; if chance(g, i, 1, 7) < eager { p.held = C; p.stick = d.unit(); return p; }
        }
        // not over the blue line while one of his own is still behind it
        let early = g.law.offside && g.law.solo.is_none() && puck.x * s < BLUE + 0.1 && g.men.iter().enumerate().any(|(k, o)| mate(k, o) && { let t = ((BLUE - puck.x * s) / (m.v.x * s).max(3.0)).min(1.5); (o.p.x + o.v.x.clamp(-7.0, 7.0) * t * 0.8) * s > BLUE + 0.1 }); if early { let go = m.v.x * s; let soon = up + 1.2 + if go > 0.0 { go * go / 15.0 } else { 0.0 }; to.x = s * (to.x * s).min(BLUE - 2.5); if soon > BLUE - 0.3 { let w = if m.v.y.abs() > 1.5 { m.v.y.signum() } else { -m.p.y.signum() }; let w = if (m.p.y + 4.0 * w).abs() > WIDE - 1.5 { -w } else { w }; to = v2(m.p.x - s * (soon - BLUE + 0.3).min(4.0), m.p.y + 4.0 * w); } }
        // a man short, he just gets it out
        if g.short(m.team) && up < -4.0 && wrap(ahead.angle() - if s > 0.0 { 0.0 } else { std::f32::consts::PI }).abs() < 0.8 && m.act == Act::Free && chance(g, i, 1, 15) < if pressed < 4.5 { 0.08 } else { 0.015 } { p.held = A; return p; }
        // a pass, when somebody is in the way or somebody else is much better placed
        let want = if g.law.solo.is_some() { 0.0 } else if early { 0.05 } else if pressed < 3.2 { 0.07 } else if pressed < 5.0 { 0.025 } else { 0.008 }; if chance(g, i, 1, 9) < want {
            let mut best = None; let mut most = if pressed < 3.2 { -1.0 } else { 2.5 };
            for (k, o) in g.men.iter().enumerate() { if !mate(k, o) { continue; } let q = o.p + o.v * 0.4 - m.p; let l = q.len(); if !(3.0..23.0).contains(&l) || wrap(q.angle() - m.face).abs() > 2.0 { continue; } let u = q.unit();
                let lane = g.men.iter().filter(|e| foe(e)).map(|e| { let w = e.p - m.p; let t = w.dot(u); if t < 0.6 || t > l { 9.0 } else { (w - u * t).len() } }).fold(4.0, f32::min); if lane < 1.1 { continue; }
                if o.p.x * s > BLUE + 0.4 && puck.x * s < BLUE { continue; } // he would be offside
                let v = q.x * s * 0.22 + gap(o.p).min(6.0) * 0.6 + lane * 0.5 - l * 0.06 - 2.0; if v > most { most = v; best = Some(u); } }
            if let Some(u) = best { p.stick = u; p.held = B; return p; }
        }
        near = 0.3;
    } else if had == Some(true) { to = place(g, i, true); near = 1.4; hurry = 0.9; }
    else if let Some(h) = g.holder {
        let h = &g.men[h]; let home = v2(-s * GOAL, 0.0);
        if h.role == 0 { to = place(g, i, false); to.x = if s > 0.0 { to.x.min(GOAL - 7.0) } else { to.x.max(-GOAL + 7.0) }; near = 1.5; hurry = 0.8; }
        else {
            // who goes to him: the nearest, but one between him and the goal counts for more
            let cost = |o: &Skater| (o.p - h.p).len() + if (o.p.x - h.p.x) * s > 0.5 { 4.0 } else { 0.0 }; let mine = cost(m); let ahead = g.men.iter().enumerate().filter(|(k, o)| mate(*k, o) && cost(o) < mine).count(); let d = (h.p - m.p).len();
            let idle = h.v.len() < 3.5; let at_him = d < 3.6 || ahead == 0 && d < 5.0 && idle;
            if at_him && (ahead == 0 || ahead == 1 && idle) {
                // close: to the puck itself, round the one who shields it
                let q = puck + h.v * 0.12; let w = q - m.p; let l = w.len().max(0.01); let u = w * (1.0 / l); let c = h.p - m.p; let t = c.dot(u); let off = c - u * t; to = q - u * 0.75; near = 0.15;
                if t > 0.0 && t < l + 0.3 && off.len() < 1.0 { let side = if off.dot(u.left()) > 0.0 { -1.0 } else { 1.0 }; to = h.p + u.left() * (side * 1.75) + h.v * 0.12; }
                let front = wrap((puck - m.p).angle() - m.face).abs() < 1.1; if !front && (to - m.p).len() < 0.3 { to = puck; } if m.act == Act::Free && front && (puck - m.p).len() < 2.3 && chance(g, i, 1, 11) < 0.05 * m.card.def { p.held = B; }
                if m.act == Act::Free && d < 1.7 && h.v.len() > 3.0 && h.safe == 0 && chance(g, i, 1, 13) < 0.009 * m.card.rough { p.held = A; }
                if d > 1.3 && d < 3.2 && wrap((h.p - m.p).angle() - m.face).abs() < 0.45 && chance(g, i, 1, 12) < m.card.aggr * if idle { 0.03 } else if wall(h.p).0 < 2.0 { 0.06 } else { 0.028 } { p.held = C; }
            }
            else if ahead == 0 { let lead = h.p + h.v * (d / 16.0).min(0.6); let back = (home - lead).unit(); to = lead + back * (d * 0.35).min(2.6); near = 0.3;
            }
            else if ahead == 1 && matches!(m.role, 1 | 2 | 4) { to = h.p.mix(home, 0.5) + v2(0.0, m.lane() * 0.8); near = 0.5; }
            else {
                // his place, but close to whoever is free there
                to = place(g, i, false); let mut best = 5.5; for o in g.men.iter().filter(|o| foe(o) && !std::ptr::eq(*o, h)) { let q = o.p + (home - o.p).unit() * 1.5; let l = (q - to).len(); if l < best && !g.men.iter().enumerate().any(|(k, e)| mate(k, e) && (e.p - o.p).len() < (m.p - o.p).len() - 0.3) { best = l; to = to.mix(q, 0.7); } } near = 0.8; }
        }
    } else {
        let v = g.puck.pace(); let when = |o: &Skater| { let d = (puck - o.p).len(); let t = (d / 12.0).min(1.2); (puck + v * (t * 0.85) - o.p).len() }; let mine = g.to == Some(i); let d = when(m); let first = !g.men.iter().enumerate().any(|(k, o)| mate(k, o) && when(o) < d); let taken = g.to.is_some_and(|k| g.men[k].team == m.team);
        if mine || first && !taken { let t = ((puck - m.p).len() / 13.0).min(1.2); to = puck + v * (t * 0.85); near = 0.1; let (d, inw) = wall(to); if d < 0.8 { to += inw * (0.8 - d); } } else { to = place(g, i, g.men[g.last.min(g.men.len() - 1)].team == m.team); near = 1.2; }
    }
    if m.leaving && g.holder != Some(i) { to = g.gate(i); near = 0.05; hurry = 1.0; }
    // not on top of each other
    if g.holder != Some(i) { for (k, o) in g.men.iter().enumerate() { if mate(k, o) && !m.leaving { let q = m.p - o.p; let l = q.len(); if l < 2.6 && l > 0.01 && near > 0.45 { to += q * ((2.6 - l) / l); } } } }
    // the others wait at the blue line, and those who are beyond it come back
    if g.law.offside && g.holder != Some(i) && g.law.solo.is_none() && puck.x * s < BLUE + 0.3 && (had == Some(true) || had.is_none() && g.men[g.last.min(g.men.len() - 1)].team == m.team) {
        let line = (puck.x * s + 0.5).clamp(BLUE - 4.0, BLUE - 1.0); to.x = s * (to.x * s).min(line); let go = m.v.x * s; let soon = m.p.x * s + if go > 0.0 { go * go / 15.0 } else { 0.0 };
        // too fast: he curls along the line; too far in: straight back
        if m.p.x * s > BLUE - 0.4 { to = v2(s * (BLUE - 4.0), m.p.y); near = 0.1; hurry = 1.0; } else if soon > BLUE - 0.6 { let w = if m.v.y.abs() > 1.5 { m.v.y.signum() } else { -m.p.y.signum() }; let w = if (m.p.y + 4.0 * w).abs() > WIDE - 1.5 { -w } else { w }; to = v2(m.p.x - s * (soon - BLUE + 0.6).min(4.0), m.p.y + 4.0 * w); near = 0.1; hurry = 1.0; }
    }
    to.x = to.x.clamp(-LONG + 1.2, LONG - 1.2); to.y = to.y.clamp(-WIDE + 1.1, WIDE - 1.1); 
    // round the goals, not through them
    for q in [-1.0f32, 1.0] { let c = v2(q * (GOAL + 0.42), 0.0); let w = to - m.p; let l = w.len(); if l > 1.0 { let u = w * (1.0 / l); let t = (c - m.p).dot(u); if t > 0.0 && t < l { let off = m.p + u * t - c; if off.len() < 1.6 { to = c + (if off.len() > 0.05 { off.unit() } else { u.left() }) * 2.4; } } } }
    let d = to - m.p; let l = d.len();
    if l > near { let calm = ((l - near) / 2.0).clamp(0.45, 1.0) * hurry.max(0.45); p.stick = d.unit() * calm; if m.v.len() * 0.55 > l && l < 3.0 && near > 0.35 { p.stick = v2(0.0, 0.0); } } p
}
