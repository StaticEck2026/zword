//! Falls that nobody drew: thrown about in every way, the body stays whole, comes to rest on something and gets up again.
use rink_core::{body::*, doll::*, game::*, math::*, rink::*};
struct Case { g: Game, b: Vec<Body>, j: Joints, feel: Feel }
impl Case {
    fn new() -> Case { let mut g = Game::new(1, 1); g.dolls = true; Case { b: vec![Body::new(); g.men.len()], g, j: Joints::new(&MAN), feel: Feel::default() } }
    fn step(&mut self, only: usize) { let dt = 1.0 / 60.0; for (m, b) in self.g.men.iter_mut().zip(self.b.iter_mut()) { b.lead(m); } self.g.run(dt, Pad::default());
        for i in 0..=only { let (p, f) = self.g.place(i); self.b[i].step(self.g.man(i), p, f, None, self.g.left, dt, &MAN, &self.j); let mut bars = vec![]; goals(v3(p.x, -p.y, 0.0), &self.g.cage, &mut bars); self.b[i].limp(self.g.man(i), p, f, dt, &self.j, &self.feel, &bars); } }
    fn world(&self, i: usize) -> Stand { let (p, f) = self.g.place(i); stand(&self.b[i].bones, p, f) }
}
fn lowest(s: &Stand) -> f32 { (0..17).filter(|k| *k != 13 && *k != 16).map(|k| s[k].1.z).fold(9.0, f32::min) }
#[test]
fn every_way_down_and_up_again() {
    let mut d = Dice(7171); let (mut gap, mut low, mut leap, mut slow, mut over, mut far, mut turn) = (0.0f32, 9.0f32, 0.0f32, 0, 0, 0.0f32, 0.0f32); let mut kinds = std::collections::BTreeMap::new();
    for n in 0..140 {
        let mut c = Case::new(); let edge = n % 3 == 0; let place = if edge { let x = 6.1 + d.both(); v2(x, -(WIDE - 0.7 - 1.2 * d.next())) } else { v2(d.both() * 26.0, d.both() * 11.0) }; let face = d.both() * 3.1; let go = V2::turned(face) * (9.0 * d.next()); let m = &mut c.g.men[0]; m.p = place; m.face = face; m.v = go; m.was = (place, face); c.g.men[1].p = v2(-28.0, 9.0); c.g.pause = 0; c.g.draw = 0;
        for _ in 0..12 { c.step(0); c.g.men[0].v = go; }
        let dir = if edge { v2(0.3 * d.both(), -1.0).unit() } else { V2::turned(d.both() * 3.1) }; let hard = 6.0 + 14.0 * d.next(); if n % 7 == 6 { let m = &mut c.g.men[0]; m.blow = v2(0.0, 0.0); m.low = true; m.go(Act::Down { back: false }); } else { c.g.knock(0, dir, hard); }
        let act = format!("{:?}", c.g.men[0].act); *kinds.entry(act.split(' ').next().unwrap().to_string()).or_insert(0) += 1; let was_over = c.g.men[0].act == Act::Over; let mut was = c.world(0); let mut t = 0; let mut calm = 0; let mut quiet = 0;
        while t < 460 {
            c.step(0); t += 1; let s = c.world(0); if let Some(q) = c.b[0].doll() { if q.gap() > 0.05 && std::env::var("SAY").is_ok() { println!("gap {:.3} case {n} t {t} {:?} {:?}", q.gap(), c.g.men[0].act, q.widest()); } gap = gap.max(q.gap()); assert!(q.hips().0.z < 3.0 && q.hips().1.len() < 16.0, "thrown to the roof {n}"); if q.t > 0.7 { quiet += 1; if q.hips().1.len() > 2.5 { slow += 1; } } }
            for k in 0..17 { assert!(s[k].1.z.is_finite(), "lost {n}"); let l = (s[k].1 - was[k].1).len(); if l > leap { leap = l; } if l > 0.33 && std::env::var("SAY").is_ok() { println!("leap {l:.2} case {n} t {t} bone {k} {:?} {} doll {} edge {edge} p {:?}", c.g.men[0].act, c.g.men[0].t, c.b[0].doll().is_some(), c.g.men[0].p); break; } } if lowest(&s) < -0.015 && std::env::var("SAY").is_ok() { let k = (0..17).filter(|k| *k != 13 && *k != 16).min_by(|a, b| s[*a].1.z.total_cmp(&s[*b].1.z)).unwrap(); let b = &c.b[0].pose; println!("under {:.3} case {n} t {t} bone {k} {:?} {} doll {} T {:.2?} F {:.2?} own {:.2?}", lowest(&s), c.g.men[0].act, c.g.men[0].t, c.b[0].doll().is_some(), &b[24..27], &b[31..34], &b[0..6]); } low = low.min(lowest(&s)); if !was_over { let (w, _) = wall(v2(s[0].1.x, -s[0].1.y)); far = far.max(-w); }
            if n == 138 && (112..124).contains(&t) && std::env::var("SAY").is_ok() { let b = &c.b[0]; println!("138: {t} whole {:.2?} hip {:.2?} legs {:.2?} knee {:.2?} R {:.2?} {:.2?} {:.2?} short {:.2}", c.g.men[0].face, &b.pose[0..6], &b.pose[12..24], b.bones[1].1, b.bones[9].1, b.bones[10].1, b.bones[11].1, b.short); }
            if n == 9 && (133..142).contains(&t) && std::env::var("SAY").is_ok() { let b = &c.b[0]; println!("9: {t} {:?} {} hz {:.2} fx {:.2} {:.2} {:.2} gr {:.2} | {:.2?} {:.2?} {:.2?}", c.g.men[0].act, c.g.men[0].t, b.pose[2], b.pose[31], b.pose[32], b.pose[33], b.pose[30], b.bones[5].1, b.bones[6].1, b.bones[7].1); }
            turn = turn.max(s[0].0.by(was[0].0.back()).turn().len()); was = s; if c.g.men[0].act == Act::Free { calm += 1; if calm > 30 { break; } }
        }
        assert!(calm > 30, "never up again: {n} {:?}", c.g.men[0].act); assert!(s_up(&was), "does not stand {n}"); if was_over { over += 1; } let _ = quiet;
    }
    println!("ways {kinds:?}; widest gap at a joint {:.1} mm, lowest joint {:.0} mm, furthest in a frame {:.2} m, turned in a frame {:.2}, still quick after 0.7 s {slow}, over the boards {over}, hips beyond the boards {far:.2}", gap * 1000.0, low * 1000.0, leap, turn);
    assert!(gap < 0.045 && low > -0.02 && leap < 0.38 && over >= 10 && far < 0.05);
}
#[test]
fn whole_with_every_slider_at_its_end() {
    let mut d = Dice(4242); let mut worst = 0.0f32;
    for n in 0..64usize {
        let mut c = Case::new(); let e = |b: usize, lo: f32, hi: f32| if n >> b & 1 == 0 { lo } else { hi }; c.feel = Feel { on: true, tone: e(0, 0.0, 3.0), blow: e(1, 0.0, 3.0), slide: e(2, 0.25, 5.0), pull: e(3, 0.3, 2.0), stiff: e(4, 0.0, 3.0) }; let edge = n >> 5 == 1;
        let place = if edge { v2(6.1 + d.both(), -(WIDE - 0.9)) } else { v2(d.both() * 26.0, d.both() * 11.0) }; let m = &mut c.g.men[0]; m.p = place; m.was = (place, m.face); m.v = v2(6.0 * d.both(), 6.0 * d.both()); c.g.men[1].p = v2(-28.0, 9.0); c.g.pause = 0; c.g.draw = 0;
        for _ in 0..6 { c.step(0); } c.g.knock(0, if edge { v2(0.1, -1.0) } else { V2::turned(d.both() * 3.1) }, 16.0); let mut up = 0;
        for _ in 0..600 { c.step(0); let s = c.world(0); if let Some(q) = c.b[0].doll() { worst = worst.max(q.gap()); } for k in 0..17 { assert!(s[k].1.z.is_finite() && s[k].1.z < 5.5 && s[k].1.z > -0.15, "case {n} bone {k} at {:?} {:?}", s[k].1, c.feel); } if c.g.men[0].act == Act::Free { up += 1; if up > 20 { break; } } }
        assert!(up > 20, "never up again {n} {:?} {:?}", c.g.men[0].act, c.feel);
    }
    println!("ends of the sliders: widest gap {:.0} mm", worst * 1000.0); assert!(worst < 0.10);
}
fn s_up(s: &Stand) -> bool { s[4].1.z > 1.0 && s[0].1.z > 0.5 }
#[test]
fn no_strength_from_nowhere() {
    let j = Joints::new(&MAN); let mut d = Dice(99); let mut worst = 0.0f32; let mut rest = 0.0f32;
    for _ in 0..40 {
        let b = Body::new(); let p = v2(d.both() * 20.0, d.both() * 8.0); let mut s = stand(&b.bones, p, d.both() * 3.0); for q in s.iter_mut() { q.1.z += 0.8; } let v = v3(d.both() * 8.0, d.both() * 8.0, d.both() * 3.0); let mut q = Doll::new(&j, &s, &[v; 18], true, false); q.blow(v3(d.both() * 4.0, d.both() * 4.0, 1.0), v3(0.0, 0.0, 0.0), v3(d.both() * 4.0, 0.0, 0.0), v3(d.both() * 5.0, d.both() * 5.0, d.both() * 2.0));
        let to = s; let mut was = q.energy(9.81); let first = was; for _ in 0..240 { q.step(1.0 / 60.0, &to, 0.0, &Feel::default(), &[]); let e = q.energy(9.81); if (e - was) / first > 0.02 && std::env::var("SAY").is_ok() { println!("won {:.3} t {:.2} hips {:?} v {:.1}", (e - was) / first, q.t, q.hips().0, q.hips().1.len()); } worst = worst.max((e - was) / first); was = e; } rest = rest.max(q.hips().1.len());
    }
    println!("most energy won in a frame {:.4} of what there was; hips still move {rest:.3} m/s after 4 s", worst); assert!(worst < 0.02 && rest < 0.35);
}
