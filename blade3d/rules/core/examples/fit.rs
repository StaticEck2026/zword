//! fit PLACES OUT: what moves99.py worked out -> the moves as the game plays them
use rink_core::{body::{fit::*, *}, math::*};
fn main() {
    let a: Vec<String> = std::env::args().collect(); let d = std::fs::read(&a[1]).unwrap(); let u = |o: usize| u32::from_le_bytes(d[o..o + 4].try_into().unwrap()); let f = |o: usize| f32::from_le_bytes(d[o..o + 4].try_into().unwrap());
    let mut o = 4; let mut l = vec![]; for _ in 0..u(0) { let (kind, n) = (u(o + 36), u(o + 40) as usize); l.push((o, kind, n)); o += 44 + n * 4 * 81; } assert_eq!(o, d.len());
    let next = std::sync::atomic::AtomicUsize::new(0); let done = std::sync::Mutex::new(vec![]);
    std::thread::scope(|s| for _ in 0..4 { s.spawn(|| { let j = Joints::new(&MAN); loop { let i = next.fetch_add(1, std::sync::atomic::Ordering::Relaxed); if i >= l.len() { break; } let (o, kind, n) = l[i]; let mut out = d[o..o + 36].to_vec(); out.extend(kind.to_le_bytes()); out.extend((n as u32).to_le_bytes()); let mut sum = [0.0f32; 6];
        let row = |k: usize, c: usize| f(o + 44 + 4 * (81 * k + c)); let p3 = |k: usize, c: usize| v3(row(k, c), row(k, c + 1), row(k, c + 2)); let mut ps: Vec<Pose> = vec![];
        for k in 0..n { let w = Was { at: std::array::from_fn(|q| p3(k, 3 * q)), turned: std::array::from_fn(|q| row(k, 54 + q)), skates: std::array::from_fn(|q| row(k, 63 + q)), blade: p3(k, 69), off: row(k, 72), down: row(k, 73) }; let (p, e) = fit(kind, &w, &MAN, &j, ps.last()); for q in 0..6 { sum[q] += e[q] / n as f32; } ps.push(p); }
        for _ in 0..2 { let was = ps.clone(); for k in 0..n { for i in [37, 38] { ps[k][i] = was[k][i] * 0.5 + (was[k.saturating_sub(1)][i] + was[(k + 1).min(n - 1)][i]) * 0.25; } } }
        for k in 0..n { for v in ps[k] { out.extend(((v * 3000.0).clamp(-32767.0, 32767.0) as i16).to_le_bytes()); } for c in 74..80 { out.extend(((row(k, c) * 1000.0) as i16).to_le_bytes()); } out.extend((row(k, 80) as i16).to_le_bytes()); }
        done.lock().unwrap().push((i, out, sum)); } }); });
    let mut r = done.into_inner().unwrap(); r.sort_by_key(|q| q.0); let name = |v: &[u8]| String::from_utf8_lossy(v).trim_end_matches('\0').to_string(); let mut b = (r.len() as u32).to_le_bytes().to_vec(); let mut t = [0.0f32; 6];
    for (_, v, e) in &r { b.extend(v); for q in 0..6 { t[q] += e[q] / r.len() as f32; } if e[0] > 0.05 || e[1] > 0.10 || e[2] > 0.10 || e[3] > 0.06 || e[4] > 0.09 { println!("{:9} {:9} hips {:.2} hands {:.2} elbows {:.2} skates {:.2} knees {:.2} head {:.2}", name(&v[..16]), name(&v[16..32]), e[0], e[1], e[2], e[3], e[4], e[5]); } }
    println!("{} moves, {} bytes; on average hips {:.3} hands {:.3} elbows {:.3} skates {:.3} knees {:.3} head {:.3}", r.len(), b.len(), t[0], t[1], t[2], t[3], t[4], t[5]); std::fs::write(&a[2], b).unwrap();
}
