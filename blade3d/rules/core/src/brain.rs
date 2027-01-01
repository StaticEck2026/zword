//! What one man does with his buttons, seen with the plan of his team and his own mind (mind.rs). Nothing here knows more than the eye can see,
//! and it only presses the same buttons as you do.
use crate::{battle, bot, game::*, keeper, law::*, math::*, mind::*, rink::*};
use std::f32::consts::PI;
fn chance(g: &Game, i: usize, every: u64, salt: u32) -> f32 { let mut d = Dice(((g.tick / every) as u32).wrapping_mul(2654435761) ^ (i as u32 + 1).wrapping_mul(40503) ^ salt.wrapping_mul(69069) ^ g.mood.wrapping_mul(747796405) | 1); d.next(); d.next(); d.next() }
fn foe<'a>(g: &'a Game, team: u8) -> impl Iterator<Item = (usize, &'a Skater)> + 'a { g.men.iter().enumerate().filter(move |(_, o)| o.team != team && o.role != 0 && o.standing()) }
fn gap(g: &Game, team: u8, q: V2) -> f32 { foe(g, team).map(|(_, o)| (o.p - q).len()).fold(12.0, f32::min) }
/// what it is worth to have the puck there
fn worth(p: V2, s: f32) -> f32 { 0.06 + 0.22 * ((p.x * s + GOAL) / (2.0 * GOAL)).clamp(0.0, 1.0) + 0.10 * ((p.x * s - BLUE) * 0.7).clamp(0.0, 1.0) + 0.62 * threat(p, s) }
/// how likely a pass with so much room arrives
fn arrives(room: f32) -> f32 { along(&[(-0.9, 0.04), (-0.2, 0.28), (0.3, 0.62), (1.0, 0.88), (2.0, 0.97)], room) }
impl Game {
    /// where a mate will be when the puck gets to him: he slows down where he wants to be
    pub(crate) fn meets(&self, k: usize, from: V2, pace: f32) -> V2 {
        let o = &self.men[k]; let aim = self.minds.get(k).map_or(o.p, |q| q.to); let mut t = 0.0; let mut p = o.p; let v = o.v.len(); let left = (aim - o.p).len(); let there = v > 0.5 && (aim - o.p).dot(o.v) > 0.0; for _ in 0..4 { let go = if there && k != self.you { (v * t).min(left + 0.6) } else { v * t * 0.92 }; p = o.p + o.v.unit() * go; let b = p + V2::turned(o.face) * 0.9; t = ((b - from).len() / pace).min(2.6); p = b; } p
    }
    /// to whom, how good it is, and whether it has to go through the air
    pub(crate) fn best_pass(&self, i: usize) -> Option<(usize, f32, bool)> {
        let m = &self.men[i]; let s = m.attack(); let from = self.puck.flat(); let here = from.x * s > BLUE; let mut best: Option<(usize, f32, bool)> = None; let me = &self.minds[i]; let maker = self.has(ROLES) && me.kind == Kind::Playmaker; let keep = self.men.iter().find(|o| o.role == 0 && o.team != m.team).map(|o| o.p);
        for (k, o) in self.men.iter().enumerate() { if k == i || o.team != m.team || o.role == 0 || !o.standing() || o.leaving || o.kit & 1 != 0 || matches!(o.act, Act::Lean | Act::Scrum | Act::Wind | Act::Reel | Act::Spin) { continue; }
            let to = self.meets(k, from, 23.7); let d = to - from; let l = d.len(); if !(2.2..27.0).contains(&l) { continue; } let there = to.x * s > BLUE - 0.3; if self.law.offside && there && !here || to.x * s > GOAL + 2.8 { continue; } let turn = wrap(d.angle() - m.face).abs(); if turn > 2.5 { continue; }
            let room = self.open(from, to, m.team, Some(i)); let air = l > 4.5 && l < 18.0 && self.drops(from, to, m.team); let skill = 0.80 + 0.20 * m.card.pass; let (ok, up) = { let a = arrives(room); let b = if air { 0.54 + 0.15 * m.card.pass } else { 0.0 }; if b > a + 0.08 { (b, true) } else { (a, false) } }; let ok = if from.x * s > GOAL - 0.5 && threat(to, s) > 0.3 { ok * 0.62 } else { ok } * skill * along(&[(3.0, 1.0), (14.0, 0.95), (26.0, 0.72)], l) * if turn > 1.9 { 0.8 } else { 1.0 };
            let free = (gap(self, m.team, to) / 3.0).clamp(0.25, 1.0); let mut v = worth(to, s) * mix(0.62, 1.0, free);
            // across the front of the goal: the goalkeeper has to come over
            if let Some(q) = keep && threat(to, s) > 0.12 && (to.y - q.y).abs() > 1.6 && (to.y - from.y).abs() > 3.0 { v *= 1.16; } if self.has(ROLES) && self.minds[k].kind == Kind::Sniper && there { v *= 1.15; }
            // what becomes of it if it does not arrive
            let lost = 0.30 * (1.0 - ok) * (1.0 - ((to.x.min(from.x * s) * s + GOAL) / (2.0 * GOAL)).clamp(0.0, 1.0)); let v = v * ok - lost + if maker { 0.02 } else { 0.0 }; if best.is_none_or(|b| v > b.1) { best = Some((k, v, up)); } } best
    }
    /// over their sticks: is there room where it comes down?
    fn drops(&self, a: V2, b: V2, team: u8) -> bool { foe(self, team).all(|(_, o)| { let w = b - a; let t = ((o.p + o.v * 0.4 - a).dot(w) / w.dot(w).max(0.1)).clamp(0.0, 1.0); let off = (o.p + o.v * 0.4 - a - w * t).len(); off > if t > 0.66 { 1.9 } else if t < 0.10 { 1.2 } else { 0.0 } }) }
}
/// where he shoots: he looks where the goalkeeper is not; the better he aims, the more often
fn corner(g: &Game, i: usize) -> V2 {
    let m = &g.men[i]; let s = m.attack(); let (a, b, c) = (chance(g, i, 90, 3), chance(g, i, 90, 4), chance(g, i, 90, 5)); let k = g.men.iter().find(|o| o.role == 0 && o.team != m.team); let from = g.puck.flat(); let Some(k) = k else { return v2(-s, 0.0); };
    // how far he stands beside the line from the puck to the middle of the goal
    let u = (v2(s * GOAL, 0.0) - from).unit(); let off = (k.p - from).dot(u.left()) * u.left().y.signum(); let down = matches!(k.act, Act::Save(_)); let sniper = g.has(ROLES) && g.minds[i].kind == Kind::Sniper; let sure = 0.28 + 0.44 * m.card.aim + if sniper { 0.10 } else { 0.0 };
    let y = if a > sure { 0.0 } else if off.abs() > 0.18 && c < 0.72 { -off.signum() } else if c < 0.5 { 1.0 } else { -1.0 }; let high = if a > sure { [0.0, -1.0, 1.0][(b * 3.0) as usize % 3] } else if b < if down { 0.85 } else { 0.5 } { 1.0 } else { -1.0 }; v2(high * s, y * 0.9)
}
/// round the goals, not through them
fn past_goals(from: V2, mut to: V2) -> V2 { for q in [-1.0f32, 1.0] { let c = v2(q * (GOAL + 0.42), 0.0); let w = to - from; let l = w.len(); if l > 1.0 { let u = w * (1.0 / l); let t = (c - from).dot(u); if t > 0.0 && t < l { let off = from + u * t - c; if off.len() < 1.6 { to = c + (if off.len() > 0.05 { off.unit() } else { u.left() }) * 2.4; } } } } to }
/// over the line he has to slow down or curl along it
fn curl(m: &Skater, s: f32, line: f32, room: f32) -> Option<V2> { let go = m.v.x * s; let soon = m.p.x * s + room + if go > 0.0 { go * go / 15.0 } else { 0.0 }; if soon <= line { return None; } let w = if m.v.y.abs() > 1.5 { m.v.y.signum() } else { -m.p.y.signum() }; let w = if (m.p.y + 4.0 * w).abs() > WIDE - 1.5 { -w } else { w }; Some(v2(m.p.x - s * (soon - line).min(4.0), m.p.y + 4.0 * w)) }

pub fn think(g: &Game, i: usize) -> Pad {
    let m = &g.men[i]; let mut p = Pad::default(); if g.pause > 0 || g.draw > 0 || g.law.solo.is_some() || g.minds.len() != g.men.len() || g.law.fight.is_some() { return bot::old(g, i); } if m.outside() { return p; }
    if matches!(m.act, Act::Scrum | Act::Lean) { return battle::struggle(g, i); }
    let s = m.attack(); let puck = g.puck.flat(); let t = m.team as usize; let plan = &g.plans[t]; let me = &g.minds[i]; if g.holder == Some(i) { return carries(g, i); }
    let mate = |k: usize, o: &Skater| k != i && o.team == m.team && o.role != 0 && o.standing(); let ours = g.holder.map(|h| g.men[h].team == m.team); let mut to = me.to; let mut near = me.near; let mut hurry = me.hurry; let chases = plan.chase == Some(i); let nobody = !g.men.iter().any(|o| o.role == 0 && o.team != m.team);
    if let Some(h) = g.holder && ours == Some(false) && g.men[h].role != 0 {
        let o = &g.men[h]; let home = v2(-s * GOAL, 0.0); let d = (o.p - m.p).len(); let rough = if !g.has(ROLES) { 1.0 } else { match me.kind { Kind::Enforcer => 1.7, Kind::Grinder => 1.35, Kind::Sniper | Kind::Playmaker => 0.55, _ => 1.0 } }; let careful = if g.has(RULES) { (if g.short(m.team) { 0.25 } else { 0.8 }) * if o.p.x * s < -BLUE { 0.8 } else { 0.6 } } else { 1.0 };
        // down before the shot; if he is through, whatever there is
        if m.act == Act::Free && o.act == Act::Wind && o.wind > 6 && (o.p.x * -s) > BLUE - 2.0 { let w = home - puck; let l = w.len(); let u = w * (1.0 / l.max(0.1)); let q = m.p - puck; let t = q.dot(u); let brave = if g.short(m.team) || plan.push < -0.4 { 1.7 } else { 1.0 }; if (1.7..7.0).contains(&t) && t < l - 2.5 && (q - u * t).len() < 0.95 && chance(g, i, 70, 61) < 0.28 * m.card.def * brave { p.held = F; return p; } }
        let gone = o.p.x * -s > 3.0 && !g.men.iter().any(|q| q.team == m.team && q.role != 0 && q.standing() && q.p.x * s < o.p.x * s - 0.6); let q = puck + o.v * 0.12 - m.p; let l = q.len(); let before = wrap(q.angle() - m.face).abs() < 0.6;
        if gone && before && (1.5..3.1).contains(&l) { if m.act == Act::Poke && (4..13).contains(&m.t) && m.before & B == 0 && chance(g, i, 1, 62) < 0.18 { p.held = B; return p; } if m.act == Act::Free && chance(g, i, 1, 63) < 0.030 * m.card.def { p.held = B; return p; } }
        if chases || d < 1.9 && me.job != Job::Net {
            // behind him everything is covered? otherwise he keeps him before himself and gives way
            let behind = g.men.iter().enumerate().filter(|(k, q)| mate(*k, q) && (q.p.x - o.p.x) * s < -1.0).count(); let idle = o.v.len() < 3.5; let rush = (o.v.x * -s) > 3.5 && (o.p.x - m.p.x) * s > -0.5;
            if d < 3.4 || idle && d < 5.0 {
                let q = puck + o.v * 0.12; let w = q - m.p; let l = w.len().max(0.01); let u = w * (1.0 / l); let c = o.p - m.p; let t = c.dot(u); let off = c - u * t; to = q - u * 0.75; near = 0.15;
                if t > 0.0 && t < l + 0.3 && off.len() < 1.0 && wall(o.p).0 > 1.3 { let side = if off.dot(u.left()) > 0.0 { -1.0 } else { 1.0 }; to = o.p + u.left() * (side * 1.75) + o.v * 0.12; }
                if rush && behind == 0 && d > 1.5 { let back = (home - o.p).unit(); to = o.p + o.v * 0.35 + back * 2.0; } // the last man
                let front = wrap((puck - m.p).angle() - m.face).abs() < 1.1; if !front && (to - m.p).len() < 0.3 { to = puck; } let back = wrap((m.p - o.p).angle() - o.face).abs() > 1.25;
                if m.act == Act::Free && front && (puck - m.p).len() < 2.3 && chance(g, i, 1, 11) < if idle { 0.040 } else if back && g.has(BATTLES) { 0.016 } else { 0.018 } * m.card.def * (0.6 + 0.4 * me.iq) { p.held = B; }
                if m.act == Act::Free && m.before & B == 0 && g.lift_at(i).is_some() && chance(g, i, 1, 14) < 0.07 * (0.6 + 0.4 * me.iq) { p.held = B; } // near enough to get under his stick
                if m.act == Act::Free && d < 1.7 && o.v.len() > 3.0 && o.safe == 0 && chance(g, i, 1, 13) < 0.007 * m.card.rough * careful * if back && m.legs < 0.5 { 2.0 } else { 1.0 } { p.held = A; } // beaten and tired: the hook
                if d > 1.3 && d < 3.2 && wrap((o.p - m.p).angle() - m.face).abs() < 0.50 && (behind > 0 || wall(o.p).0 < 2.6) && chance(g, i, 1, 12) < m.card.aggr * rough * (0.5 + 0.5 * careful) * if o.p.y < 3.4 - WIDE && (o.p.x.abs() - 6.1).abs() < 3.3 { 0.12 } else if wall(o.p).0 < 2.6 { 0.085 } else { 0.032 } { p.held = C; }
            } else if chases {
                // not where he is but where he will be, and so that he is pushed to the boards
                let lead = o.p + o.v * (d / 15.0).min(0.9); let back = (home - lead).unit(); let in_ = v2(0.0, -lead.y.signum() * if lead.y.abs() > 3.0 { 1.0 } else { 0.0 }); to = lead + back * (d * 0.30).min(2.2) + in_ * (d * 0.12).min(1.2); near = 0.3;
                if rush && behind < 1 && (o.p.x - m.p.x) * s > 0.0 { let keep = 3.4; to = o.p + o.v * 0.45 + back * keep; }
            }
        }
    } else if g.holder.is_some_and(|h| g.men[h].role == 0 && g.men[h].team != m.team) { if (to.x - s * (GOAL - 6.5)) * s > 0.0 { to.x = s * (GOAL - 6.5); } hurry = 0.85; }
    else if g.holder.is_none() {
        let v = g.puck.pace(); let mine = g.to == Some(i);
        // it comes to him before the goal: he hits it as it comes
        let d = (puck - m.p).len(); if mine && m.armed == 0 && m.act == Act::Free && m.p.x * s < GOAL - 1.0 && m.p.x * s > BLUE && d < 14.0 && g.tick % 2 == 0 && me.wait == 0 { let good = threat(m.p, s) + if g.has(ROLES) && me.kind == Kind::Sniper { 0.15 } else { 0.0 }; if chance(g, i, 120, 28) < (0.15 + 0.70 * good) * (0.48 + 0.45 * m.card.hands) || nobody { p.held = C; p.stick = corner(g, i); return p; } }
        if mine { let t = (d / 13.0).min(1.2); to = puck + v * (t * 0.85); near = 0.1; let (d, inw) = wall(to); if d < 0.8 { to += inw * (0.8 - d); } hurry = 1.0; }
        else if chases {
            // the first place where he can be as soon as the puck
            to = puck; for k in 0..12 { let t = k as f32 * 0.16; let q = puck + v * (t * (1.0 - 0.06 * t)); let (w, inw) = wall(q); let q = if w < 0.75 { q + inw * (0.75 - w) } else { q }; to = q; if (q - m.p).len() - 1.2 < t * (6.0 + 0.6 * m.v.len()) { break; } } near = 0.1; hurry = 1.0;
        } else if plan.help == Some(i) { let back = (v2(-s * GOAL, 0.0) - puck).unit(); to = puck + back * 1.7; near = 0.3; hurry = 1.0; }
    } else if g.holder.is_some_and(|h| g.men[h].role != 0) && me.job == Job::Net && g.has(MOVES) && plan.phase == Phase::Attack { // his stick ready for a shot from behind
        if m.act == Act::Free && m.armed == 0 && GOAL - m.p.x * s < 6.5 && m.p.y.abs() < 3.0 && g.holder.is_some_and(|h| g.men[h].act == Act::Wind) && chance(g, i, 60, 71) < 0.25 + 0.5 * m.card.hands && g.tick % 8 == 0 { p.held = C; }
        near = 0.35;
    }
    if m.leaving { to = g.gate(i); near = 0.05; hurry = 1.0; if !g.may_climb(i) { to += v2(0.0, 2.2); near = 0.5; } p.held = 0; }
    if !chases && !m.leaving { for (k, o) in g.men.iter().enumerate() { if mate(k, o) { let q = m.p - o.p; let l = q.len(); if l < 3.0 && l > 0.01 { to += q * ((3.0 - l) * 1.1 / l); } } } }
    // the blue line: with them waiting for it, or back over it while the arm is up
    let team_has = ours == Some(true) || ours.is_none() && g.men[g.last.min(g.men.len() - 1)].team == m.team; let late = g.law.late.is_some_and(|q| q == m.team);
    if g.law.offside && (late || puck.x * s < BLUE + 0.3 && team_has) { let line = if late { BLUE - 1.5 } else { (puck.x * s + 0.5).clamp(BLUE - 4.0, BLUE - 1.0) }; to.x = s * (to.x * s).min(line); if m.p.x * s > BLUE - 0.4 { to = v2(s * (BLUE - 3.0), m.p.y * 0.9); near = 0.1; hurry = 1.0; } else if let Some(q) = curl(m, s, BLUE - 0.6, 0.0) { to = q; near = 0.1; hurry = 1.0; } }
    p.stick = steer(g, m, to, near, hurry); p
}
fn steer(_g: &Game, m: &Skater, mut to: V2, near: f32, hurry: f32) -> V2 {
    to.x = to.x.clamp(-LONG + 1.2, LONG - 1.2); to.y = to.y.clamp(-WIDE + 1.1, WIDE - 1.1); let to = past_goals(m.p, to); let d = to - m.p; let l = d.len(); if l <= near { return v2(0.0, 0.0); } if m.v.len() * 0.55 > l && l < 3.0 && near > 0.3 { return v2(0.0, 0.0); } eased(m, d.unit()) * (((l - near) / 2.0).clamp(0.45, 1.0) * hurry.max(0.45))
}
/// he sees the boards coming and turns along them instead of running into them
fn eased(m: &Skater, u: V2) -> V2 { let (d, inw) = wall(m.p + m.v * 0.10); let hit = -m.v.dot(inw); if hit > 2.2 && (d - 0.55).max(0.0) < hit * hit / 22.0 { let l = inw.left(); let e = if m.v.dot(l) < 0.0 { -1.0 } else { 1.0 }; (u * 0.35 + inw * 0.75 + l * (e * 0.5)).unit() } else { u } }
/// with the puck: shoot, pass, carry it on, get rid of it
fn carries(g: &Game, i: usize) -> Pad {
    let m = &g.men[i]; let s = m.attack(); let puck = g.puck.flat(); let me = &g.minds[i]; let plan = &g.plans[m.team as usize]; let mut p = Pad::default(); let up = m.p.x * s; let goal = v2(s * GOAL, 0.0); let d = goal - m.p; let l = d.len(); let depth = GOAL - up; let kind = if g.has(ROLES) { me.kind } else { Kind::Allround }; let keeper = g.men.iter().find(|o| o.role == 0 && o.team != m.team);
    if m.act == Act::Wind { p.stick = corner(g, i); let tight = gap(g, m.team, m.p) < 2.5; let hold = ((l / 0.82).min(20.0) * if tight { 0.55 } else if kind == Kind::Sniper { 0.9 } else { 1.0 }) as u16; if m.wind < hold { p.held = C; }
        // the lane is shut before he gets it away: a pass out of it
        if g.has(PASSES) && m.wind == 7 && m.t < 12 && shut(g, i, d) && chance(g, i, 30, 91) < 0.5 * me.iq && let Some((k, v, _)) = g.best_pass(i) && v > 0.16 { p.held = C | B; p.stick = (g.men[k].p - puck).unit(); } return p; }
    let ahead = V2::turned(m.face); let pressed = foe(g, m.team).map(|(_, o)| { let q = o.p + o.v * 0.2 - m.p; if q.dot(ahead) < -0.9 { q.len() + 1.5 } else { q.len() } }).fold(9.0, f32::min); let tight = pressed < 2.6;
    let clear = up > BLUE - 2.0 && !foe(g, m.team).any(|(_, o)| o.p.x * s > up - 0.5 && (o.p.y - m.p.y * 0.5).abs() < 7.0); let beat = (9.0 + 5.0 * (1.0 - me.iq)) as u64; let now = (g.tick + i as u64 * 3) % beat == 0 && me.wait == 0 && m.fresh < 12; let forward = wrap(ahead.angle() - if s > 0.0 { 0.0 } else { PI }).abs();
    // ---- nobody in the goal
    if keeper.is_none() && m.act == Act::Free && up > -16.0 && wrap(d.angle() - m.face).abs() < 0.9 && l > 3.0 && now && !shut(g, i, d) && (up > 0.0 || tight || plan.push < 0.0) && g.open(puck, goal, m.team, None) > 0.1 { p.held = C; p.stick = d.unit(); return p; }
    // ---- where he goes: in from his side, then whatever the moment offers
    let lane = if m.lane() != 0.0 { m.lane() } else if m.p.y.abs() > 2.0 { m.p.y.signum() } else if chance(g, i, 240, 1) < 0.5 { 1.0 } else { -1.0 }; let back = matches!(m.role, 1 | 2); let whim = chance(g, i, 150, 81);
    let (to, across) = if up < -GOAL + 0.3 { (v2(-s * (GOAL - 4.0), if m.p.y.abs() > 1.6 { m.p.y.signum() * 6.5 } else { lane * 6.5 }), false) } else if up < BLUE { (v2(s * (BLUE + 4.0), if m.p.y.abs() > 7.5 { m.p.y * 0.8 } else { mix(m.p.y, lane * 6.0, 0.4) }), false) }
        else if back && !clear && up < 14.0 { if whim < if kind == Kind::Rover { 0.55 } else { 0.25 } + 0.3 * plan.push.max(0.0) { (v2(s * (GOAL - 7.0), m.p.y * 0.6), false) } else { (v2(s * (BLUE + 2.2), -m.p.y.signum() * 5.0), true) } } // along the line until something opens
        else if clear || up > GOAL - 9.0 && m.p.y.abs() < 5.0 && depth > 1.0 { let e = if m.v.y.abs() > 1.0 { m.v.y.signum() } else { -m.p.y.signum() }; (v2(s * (GOAL - if depth < 5.0 { 3.0 } else { 4.2 }), if depth < 7.0 { e * 2.6 } else { m.p.y * 0.35 }), true) }
        else if up > GOAL - 0.6 { if whim < 0.55 { (v2(s * (GOAL + 1.7), -m.p.y.signum() * 5.0), true) } else { (v2(s * (GOAL - 4.0), m.p.y.signum() * 4.6), false) } } // round behind it, or out on the same side
        else if m.p.y.abs() > 6.0 && up > 15.0 { if whim < if matches!(kind, Kind::Grinder | Kind::Enforcer | Kind::Sniper) { 0.50 } else { 0.30 } { (v2(s * (GOAL - 4.0), m.p.y.signum() * 1.5), false) } else if whim < 0.72 { (v2(s * (GOAL + 1.6), m.p.y.signum() * 4.5), false) } else { (v2(s * (BLUE + 4.5), m.p.y.signum() * 7.5), true) } } // to the net, deeper, or back up along the boards
        else { (v2(s * (GOAL - 4.5), lane * 3.0 * if kind == Kind::Playmaker { 1.7 } else { 1.0 }), false) };
    let mut to = to;
    // ---- a shot
    let danger = threat(puck, s); if depth > 1.2 && m.p.y.abs() < depth * 1.6 + 1.0 && up > BLUE - 1.0 && wrap(d.angle() - m.face).abs() < 1.5 {
        let u = d.unit(); let aside = keeper.map_or(2.0, |k| (k.p - puck).dot(u.left()).abs()); let down = keeper.is_some_and(|k| matches!(k.act, Act::Save(q) if matches!(q, keeper::Kind::Stack(_) | keeper::Kind::Dive | keeper::Kind::Lunge(_) | keeper::Kind::Split(_)))); let blocked = shut(g, i, d); let screen = g.men.iter().enumerate().any(|(k, o)| k != i && o.team == m.team && o.role != 0 && GOAL - o.p.x * s < 4.5 && o.p.y.abs() < 1.8);
        let mut v = danger * if blocked { 0.42 } else { 1.0 } + 0.20 * (aside - 0.25).clamp(0.0, 1.0) * danger.sqrt() + if down { 0.22 * danger.sqrt() } else { 0.0 } + if screen && l < 20.0 && !blocked { 0.045 } else { 0.0 }; if back && !blocked && (11.0..19.5).contains(&l) { v = v.max(if screen { 0.24 } else { 0.11 }); }
        v *= match kind { Kind::Sniper => 1.35, Kind::Playmaker => 0.78, _ => 1.0 } * (0.75 + 0.25 * m.card.off); if plan.push > 0.5 { v *= 1.2; }
        // alone before him: how near he lets it come first
        let alone = if chance(g, i, 600, 23) < 0.70 { 6.5 + 4.5 * chance(g, i, 600, 24) } else { 3.6 }; if clear && l > alone { v = 0.0; } else if clear { v = v.max(0.9); } let better = if g.has(PASSES) && !clear { g.best_pass(i).map_or(0.0, |q| q.1) } else { 0.0 };
        if now && v + 0.03 > better * 0.9 && chance(g, i, 1, 7) < v * if clear { 1.0 } else { 0.62 } { p.held = C; p.stick = u; return p; }
    }
    // ---- not over the line while one of his own is still behind it
    let early = g.law.offside && puck.x * s < BLUE + 0.1 && g.men.iter().enumerate().any(|(k, o)| k != i && o.team == m.team && o.role != 0 && !o.outside() && { let t = ((BLUE - puck.x * s) / (m.v.x * s).max(3.0)).min(1.5); (o.p.x + o.v.x.clamp(-7.0, 7.0) * t * 0.8) * s > BLUE + 0.1 }); let mut bound = false; if early { to.x = s * (to.x * s).min(BLUE - 2.5); if let Some(q) = curl(m, s, BLUE - 0.3, 1.2) { to = q; bound = true; } }
    // ---- a pass: better than keeping it?
    if now && !clear && (m.act == Act::Free || m.act == Act::Shield || m.act == Act::Stop) { let here = worth(puck, s) * along(&[(1.2, 0.45), (2.6, 0.72), (5.0, 1.0)], pressed) * if m.legs < 0.45 { 0.9 } else { 1.0 }; let need = match kind { Kind::Playmaker => -0.015, Kind::Sniper => if up > BLUE { 0.045 } else { 0.0 }, _ => 0.012 } + 0.035 * (chance(g, i, 1, 9) - 0.35) * (1.6 - me.iq) + if m.t < 30 && m.fresh > 0 { 0.03 } else { 0.0 };
        if g.has(PASSES) { if let Some((k, v, _)) = g.best_pass(i) && v > here + need && chance(g, i, 1, 92) < if tight || early { 0.85 } else { 0.50 } { p.stick = (g.meets(k, puck, 23.7) - puck).unit(); p.held = B; return p; } }
        else if chance(g, i, 1, 9) < if tight { 0.5 } else { 0.25 } { let k = g.men.iter().enumerate().filter(|(k, o)| *k != i && o.team == m.team && o.role != 0 && o.standing()).nth((chance(g, i, 1, 25) * 6.0) as usize); if let Some((_, o)) = k && g.open(puck, o.p, m.team, None) > 0.0 && (o.p.x * s > BLUE) == (up > BLUE) { p.stick = (o.p - m.p).unit(); p.held = B; return p; } } }
    // ---- left behind for the one who follows: at the line, along the boards
    if now && g.has(MOVES) && m.act == Act::Free && up > 2.0 && chance(g, i, 1, 54) < if wall(m.p).0 < 3.0 && up > BLUE { 0.14 } else { 0.07 } && (tight || up > 14.0) && let Some(k) = g.follower(i) && g.men[k].v.dot(m.v) > 0.0 && gap(g, m.team, m.p - m.v.unit() * 2.0) > 2.2 { p.stick = -m.v.unit(); p.held = B; return p; }
    if now && m.act == Act::Free && up > GOAL + 0.1 && let Some(e) = g.round(i) && m.v.y * e > 1.5 { let there = keeper.map_or(-1.0, |o| o.p.y * e); if chance(g, i, 1, 56) < if there < 0.2 { 0.08 } else { 0.02 } { p.held = C; p.stick = v2(0.0, e); return p; } }
    // ---- get rid of it: out of the own end, or deep into theirs and after it
    if now && m.act == Act::Free && forward < 0.8 { let wallup = foe(g, m.team).filter(|(_, o)| { let q = o.p - m.p; q.x * s > 0.0 && q.len() < 6.5 }).count(); let tired = g.has(LEGS) && m.legs < 0.5; let own = up < -BLUE + 1.0; let less = g.has(RULES) && g.short(m.team); let odds = if own { if less { if pressed < 4.5 { 0.55 } else { 0.10 } } else if pressed < 2.4 { 0.10 + 0.12 * (-plan.push).max(0.0) } else { 0.0 } } else if up > 0.6 && up < BLUE - 0.5 { (if wallup >= 2 && tight { 0.22 } else { 0.0 }) + if tired { 0.22 } else { 0.0 } + if plan.push < -0.5 && wallup >= 1 { 0.25 } else { 0.0 } } else if less && up < BLUE { 0.15 } else { 0.0 }; if odds > 0.0 && chance(g, i, 1, 16) < odds { p.held = A; return p; } }
    // ---- round the one before him, or the body before the puck
    if up < GOAL - 4.0 && matches!(m.act, Act::Free | Act::Shield | Act::Drag) && m.v.len() > 3.0 && m.breath > 0.3 && !bound && let Some((_, o)) = foe(g, m.team).min_by(|a, b| (a.1.p - m.p).len().total_cmp(&(b.1.p - m.p).len())) { let q = o.p - m.p; let a = wrap(q.angle() - m.face).abs(); let beat = g.tick % 50; let c = chance(g, i, 50, 51); let hands = m.card.hands * if matches!(kind, Kind::Sniper | Kind::Playmaker) { 1.35 } else { 1.0 }; let spin = c < 0.045 * hands + 0.005; if q.len() < 3.0 && a < 1.1 && beat < 12 && c < 0.02 + 0.14 * hands && up > -14.0 { p.stick = m.v.unit(); if beat < 3 && m.act != Act::Drag || spin && (7..10).contains(&beat) { p.held = F; } return p; } }
    let mut shield = false; if !clear && m.breath > 0.25 && let Some((_, o)) = foe(g, m.team).min_by(|a, b| (a.1.p - m.p).len().total_cmp(&(b.1.p - m.p).len())) { let w = m.p - o.p; let l = w.len(); let on = m.act == Act::Shield; if l < if on { 2.9 } else { 2.1 } && (on || m.act == Act::Free) && chance(g, i, 55, 41) < 0.40 + 0.35 * m.card.hands { p.held = F; shield = true; to = to.mix(m.p + w.unit() * 5.0, 0.45); } }
    // ---- the way: whichever direction leaves him most room
    to = past_goals(m.p, to); let want = (to - m.p).unit(); let was = if m.v.len() > 1.0 { m.v.unit() } else { ahead }; let mut best = (f32::MIN, want);
    if !bound { for n in -6i32..=6 { let a = n as f32 * 0.26; let (sn, c) = a.sin_cos(); let u = v2(want.x * c - want.y * sn, want.x * sn + want.y * c); let mut v = u.dot(want) * 1.25 + u.dot(was) * 0.45; for t in [0.30f32, 0.60, 0.95] { let q = m.p + m.v * (t * 0.45) + u * (t * 4.6); let (w, _) = wall(q); v -= (1.0 - w).max(0.0) * 0.8; for (_, o) in foe(g, m.team) { let far = (o.p + o.v * (t * 0.7) - q).len(); v -= (1.0 - far / 2.9).max(0.0).powi(2) * if t < 0.5 { 1.5 } else { 1.0 }; } if let Some(k) = keeper && (k.p - q).len() < 1.4 { v -= 0.6; } } if v > best.0 { best = (v, u); } } }
    p.stick = past_goals(m.p, m.p + best.1 * 3.0) - m.p; p.stick = eased(m, p.stick.unit()) * if across && !tight && !shield && up > BLUE && !clear { 0.72 } else { 1.0 }; if (to - m.p).len() < 0.6 && !tight { p.stick = v2(0.0, 0.0); } p
}
/// somebody stands in the way of his shot
fn shut(g: &Game, i: usize, d: V2) -> bool { let m = &g.men[i]; let s = m.attack(); let puck = g.puck.flat(); let u = d.unit(); foe(g, m.team).any(|(_, o)| { let q = o.p - puck; let t = q.dot(u); t > 0.3 && t < 7.0 && (q - u * t).len() < 0.62 && (o.p.x - m.p.x) * s > 0.0 }) }
