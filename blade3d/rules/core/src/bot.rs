//! What the others do. Simple company for practice.
use crate::{game::*, math::*, rink::*};
pub fn think(g: &Game, i: usize) -> Pad {
    let m = &g.men[i]; let s = m.attack(); let puck = g.puck.flat(); let mut p = Pad::default(); let mut to; let mut near = 0.7;
    let had = g.holder.map(|h| g.men[h].team == m.team);
    if g.pause > 0 { return p; }
    if g.holder == Some(i) {
        // towards the goal, round whoever is in the way
        to = v2(s * (GOAL - 4.0), 3.0 * (i as f32 * 2.0).sin()); let d = v2(s * GOAL, 0.0) - m.p;
        for o in &g.men { if o.team != m.team && o.standing() { let q = o.p - m.p; if q.len() < 5.0 && q.dot(to - m.p) > 0.0 { let l = (to - m.p).unit().left(); to = to + l * (if q.dot(l) > 0.0 { -6.0 } else { 6.0 }); } } }
        if d.len() < 13.0 && d.x * s > 2.0 && (g.tick + i as u64 * 7) % 40 < 7 && m.act != Act::Wind { p.held = C; } if m.act == Act::Wind && m.t < 6 { p.held = C; }
    } else if had == Some(true) {
        // free for a pass: ahead of the puck, on the other side
        let side = if puck.y > 1.5 { -1.0 } else if puck.y < -1.5 { 1.0 } else if i % 2 == 0 { 1.0 } else { -1.0 }; let x = (puck.x * s + 6.0).min(GOAL - 4.5); to = v2(x * s, side * if x > 14.0 { 4.2 } else { 6.5 }); near = 1.8;
    } else if had == Some(false) {
        let h = &g.men[g.holder.unwrap()]; let home = v2(-s * GOAL, 0.0); let d = (h.p - m.p).len(); let first = !g.men.iter().enumerate().any(|(k, o)| k != i && o.team == m.team && o.standing() && (o.p - h.p).len() < d);
        to = if first { let gap = (d * 0.55).min(4.5); let ahead = h.p + h.v * 0.35; ahead + (home - ahead).unit() * gap } else { h.p.mix(home, 0.45) + v2(0.0, 2.0) }; near = 0.4;
        if d < 2.3 && m.act == Act::Free && (g.tick + i as u64 * 31) % 70 == 0 { p.held = B; } if d > 1.6 && d < 3.2 && h.v.len() > 6.0 && (g.tick + i as u64 * 17) % 190 == 0 { p.held = C; }
    } else {
        let d = (puck - m.p).len(); let first = !g.men.iter().enumerate().any(|(k, o)| k != i && o.team == m.team && o.standing() && (o.p - puck).len() < d); let mine = g.to == Some(i);
        if first || mine || g.to.is_none() && d < 5.0 { let t = (d / 14.0).min(1.0); to = puck + g.puck.pace() * t; near = 0.1; } else { to = v2((puck.x - s * 3.0) * 0.8, if puck.y > 0.0 { -5.0 } else { 5.0 }); near = 1.5; }
    }
    to.x = to.x.clamp(-LONG + 1.2, LONG - 1.2); to.y = to.y.clamp(-WIDE + 1.1, WIDE - 1.1); let d = to - m.p; let l = d.len();
    if l > near { let calm = ((l - near) / 2.0).clamp(0.45, 1.0); p.stick = d.unit() * calm; if m.v.len() * 0.55 > l && l < 3.0 && near > 0.3 { p.stick = v2(0.0, 0.0); } } p
}
