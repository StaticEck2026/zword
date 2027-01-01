//! Plays the game without a window. Script lines: "beat b0 hex" (buttons), "beat x0 n"/"y0 n" (stick), "beat shot [name]", "beat w8|w16|w32 addr,value", "beat dump name", "beat end".
mod egl;
use hockey::{gfx, gl, screen, snd, sys};
use std::io::Write;
fn main() {
    let a: Vec<String> = std::env::args().collect(); let v = |n: &str, d: i32| std::env::var(n).ok().and_then(|v| v.parse().ok()).unwrap_or(d);
    sys::boot(std::fs::read(&a[1]).unwrap()); let s = sys::sys(); for i in 0..v("PADS", 1) as usize { s.pad[i].on = true }
    let mut ev: Vec<(u64, String, String)> = std::fs::read_to_string(&a[2]).unwrap().lines().flat_map(|l| l.split(';')).filter_map(|l| { let mut w = l.split_whitespace(); Some((w.next()?.parse().ok()?, w.next()?.into(), w.next().unwrap_or("").into())) }).collect(); ev.sort_by_key(|e| e.0);
    let out = a[3].clone(); std::fs::create_dir_all(&out).unwrap(); let every = v("FILM", 0) as u64; let hgt = v("HIGH", 480); let wide = v("WIDE", 100) as f32 / 100.0;
    let g = Box::leak(Box::new(gfx::Gfx::default())) as *mut gfx::Gfx; s.gfx = Some(Box::new(move |s, t| unsafe { (*g).run(s, t, screen::Screen::fill(s)) }));
    { let q = Box::leak(Box::new(snd::Snd::default())) as *mut snd::Snd; s.snd = Some(Box::new(move |s, t| unsafe { (*q).run(s, t) })); }
    if std::env::var("SNDLOG").is_ok() { let mut seen = std::collections::BTreeMap::<String, u32>::new(); let mut k = 0; s.snd = Some(Box::new(move |s, t| { k += 1; let (p, n) = (s.lw(t + 0x30), s.lw(t + 0x34) / 8); for i in 0..n { let (a, b) = (s.lw(p + i * 8), s.lw(p + i * 8 + 4)); let c = a >> 24; let key = match c { 1 | 3 | 5 | 8 | 9 => format!("{c:x} f{:02x}", a >> 16 & 255), 2 | 10 | 12 | 13 => format!("{c:x} {:04x} {:08x}", if c == 12 { 0 } else { a & 0xffff }, b), _ => format!("{c:x}") }; *seen.entry(key).or_default() += 1; if k == 2000 { eprintln!("  {a:08x} {b:08x}") } } if k == 3000 { eprintln!("{seen:?}") } })); }
    let mut wav = std::env::var("WAV").ok().map(|p| std::io::BufWriter::new(std::fs::File::create(p).unwrap()));
    let mut gl = if v("BLIND", 0) == 0 { let get = unsafe { egl::start() }; Some(gl::Gl::new(unsafe { glow::Context::from_loader_function(|n| get(n) as *const _) })) } else { None };
    let flags: Vec<u32> = std::env::var("FLAGS").map(|v| v.split(',').map(|a| u32::from_str_radix(a, 16).unwrap()).collect()).unwrap_or_default(); let mut old = vec![0u32; flags.len()];
    let pak = std::env::var("PAK"); if let Ok(f) = &pak { if let Ok(d) = std::fs::read(f) { s.paks[0] = d } }
    let mut sc = screen::Screen::default(); let mut hand = 0f64; let next = std::env::var("NEXT").is_ok(); let mut page = 0;
    let rate = std::env::var("RATE").is_ok(); let (mut pics, mut at, mut log) = (0u64, 0u64, vec![]); let mut cost = (0f64, 0f64); let end = ev.last().map_or(0, |e| e.0); let t = std::time::Instant::now(); 
    for n in 0..=end {
        let mut shot = vec![]; while ev.first().is_some_and(|e| e.0 <= n) { let (_, c, x) = ev.remove(0); let hex = |t: &str| u32::from_str_radix(t, 16).unwrap(); let two = || { let (a, b) = x.split_once(',').unwrap(); (hex(a), hex(b)) }; let p = c.as_bytes().get(1).map_or(0, |b| (b.wrapping_sub(48) & 3) as usize);
            match c.as_str() { "shot" => shot.push(if x.is_empty() { format!("{n:06}") } else { x }), "end" => {} "dump" => { let d: Vec<u8> = (0..0x80_0000u32 / 4).flat_map(|i| s.lw(i * 4).to_be_bytes()).collect(); std::fs::write(format!("{out}/{x}.bin"), d).unwrap() }
                "w8" => { let (a, b) = two(); s.sb(a, b as u8) } "w16" => { let (a, b) = two(); s.sh(a, b as i16) } "w32" => { let (a, b) = two(); s.sw(a, b) }
                c if c.starts_with('b') => s.pad[p].b = hex(&x) as u16, c if c.starts_with('x') => s.pad[p].x = x.parse().unwrap(), c if c.starts_with('y') => s.pad[p].y = x.parse().unwrap(), _ => panic!("{c}") } }
        if n as i32 == v("STOP", -1) { eprintln!("memory at {:p}", s.m); std::thread::sleep(std::time::Duration::from_secs(8)) }
        // intermissions wait for START
        if next { if sys::half() == 2 && s.lw(0x8004d728) != 0 { page += 1; if page % 240 == 200 { s.pad[0].b = 0x1000 } else if page % 240 == 208 { s.pad[0].b = 0 } } else { page = 0 } }
        let t0 = std::time::Instant::now(); sys::beat(); if rate { let c = t0.elapsed().as_secs_f64() * 1000.; cost.0 += c; cost.1 = cost.1.max(c); let k = unsafe { (*g).f.n }; if k != pics { log.push(((n - at) as u32, sys::half())); pics = k; at = n } if n % 600 == 599 { let mut h = std::collections::BTreeMap::<u32, u32>::new(); for l in &log { *h.entry(l.0).or_default() += 1 } eprintln!("{n}: half {} page {} pictures {} beats between {h:?} ms per beat {:.2} worst {:.2}", sys::half(), s.lw(0x8004d728), log.len(), cost.0 / 600., cost.1); log.clear(); cost = (0., 0.) } } for (i, a) in flags.iter().enumerate() { let x = s.lw(*a); if old[i] != x { eprintln!("{n} {a:08x} {:x} -> {x:x} (buttons {:x}, part {})", old[i], s.pad[0].b, sys::half()); old[i] = x } } if std::env::var("TRACE").is_ok() { let g = unsafe { &mut *g }; for l in g.log.get_or_insert_with(Vec::new).drain(..) { println!("{n} {} {} {:.3} {:.3} {:.2}", l.0 as u8, l.1, l.2, l.3, l.4) } } if let Some(w) = &mut wav { for v in &s.sound { w.write_all(&v[0].to_le_bytes()).unwrap(); w.write_all(&v[1].to_le_bytes()).unwrap() } } let f = unsafe { &mut (*g).f };
        if v("LIST", -1) == n as i32 { for d in &f.d { let k = &d.look; eprintln!("{:?} to {:x} w {} comb {:06x} {:08x} cyc {} mode {:08x} tex {:x} {:x} prim {:08x} env {:08x} clip {:?} view {:?} zv {:?} deep {} n {} first {:?}", d.what, d.to, d.w, k.comb.0, k.comb.1, k.cyc, k.mode, k.tex[0].id, k.tex[1].id, k.prim, k.env, k.clip, k.view, k.zv, k.deep, d.n, f.v.get(d.from)) } }
        if gl.is_none() { f.done(); unsafe { (*g).mid.done() } }
        // every picture is drawn when a film is made or time is measured, else only those round a wanted one
        if let Some(gl) = &mut gl { let all = every > 0 || std::env::var("ALL").is_ok(); let near = all || !shot.is_empty() || ev.iter().any(|e| e.1 == "shot" && e.0 < n + 8); let t1 = std::time::Instant::now(); let at = if near { sc.beat(s, unsafe { &mut *g }, gl, hgt, v("MS", 1), wide) } else { f.v.clear(); f.d.clear(); unsafe { (*g).mid.v.clear(); (*g).mid.d.clear(); f.new.append(&mut (*g).mid.new) } s.fb }; if all { hand += t1.elapsed().as_secs_f64() }
            if every > 0 && n % every == 0 && n >= v("FROM", 0) as u64 { shot.push(format!("f{:06}", n / every)) } for q in shot { let (w, h, d) = gl.read(at); gl.seen(at); egl::png(&format!("{out}/{q}.png"), w as u32, h as u32, &d) } }
    }
    if let Ok(f) = &pak { let _ = std::fs::write(f, &s.paks[0]); }
    if let Some(gl) = &gl { eprintln!("drawn {} pictures ({} in between), {} portions, {:.2} ms each to hand over", sc.n, sc.mid, gl.draws, hand * 1000. / sc.n.max(1) as f64) } eprintln!("hand-overs {}", sys::hands()); eprintln!("in between: jumps {} not found {} of {} tasks", unsafe { (*g).jumps }, unsafe { (*g).lost }, unsafe { (*g).tasks }); eprintln!("{} beats in {:.1} s, tasks {:?}, odd {}, broke {}, half {}", end + 1, t.elapsed().as_secs_f32(), s.tasks, unsafe { (*g).odd }, s.broke, sys::half()); std::process::exit(0)
}
