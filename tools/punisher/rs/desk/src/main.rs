//! desk ISO SAVES [frames=N] [shot=EVERY or a,b,c] [out=DIR] [keys=FRAME:CODE:LENGTH,…] [trace=FRAME] [size=WxH] [nogl] [log]: the game without a screen, for trying things out
use host::*;
mod egl;
fn main() {
    let a: Vec<String> = std::env::args().collect(); let has = |k: &str| a.iter().any(|x| x == k); let val = |k: &str| a.iter().find_map(|x| x.strip_prefix(&format!("{k}=")).map(|v| v.to_string()));
    let iso = std::fs::File::open(&a[1]).unwrap(); let (_, exe) = files::program(&iso).unwrap(); let num = |k: &str, d: u32| val(k).and_then(|v| v.parse().ok()).unwrap_or(d); let frames = num("frames", 60); let log = has("log"); let saves = a[2].clone(); let nogl = has("nogl"); let trace = num("trace", u32::MAX); let out = val("out").unwrap_or("out".into()); let _ = std::fs::create_dir_all(&out);
    let from = num("from", 0); let shape: f32 = val("shape").and_then(|v| v.parse().ok()).unwrap_or(1.3333334); let scale: f32 = val("scale").and_then(|v| v.parse().ok()).unwrap_or(1.); let menus = has("menus"); let dumps: Vec<u32> = val("dump").unwrap_or_default().split(',').filter_map(|v| v.parse().ok()).collect(); let all = has("all");
    let shot = val("shot").unwrap_or_default(); let every: u32 = if shot.contains(',') { 0 } else { shot.parse().unwrap_or(0) }; let at: Vec<u32> = shot.split(',').filter_map(|v| v.parse().ok()).collect(); let size = val("size").unwrap_or("640x480".into()); let (wi, h) = size.split_once('x').unwrap(); let (wi, h): (u32, u32) = (wi.parse().unwrap(), h.parse().unwrap());
    // keyboard codes as DirectInput numbers them; m1 m2 the mouse buttons; mX/Y a movement
    let keys: Vec<(u32, String, u32)> = val("keys").unwrap_or_default().split(',').filter_map(|k| { let p: Vec<&str> = k.split(':').collect(); if p.len() < 2 { return None } Some((p[0].parse().unwrap(), p[1].into(), p.get(2).and_then(|v| v.parse().ok()).unwrap_or(4))) }).collect(); let began = std::time::Instant::now();
    let t = std::thread::Builder::new().stack_size(256 << 20).spawn(move || unsafe {
        let mut snd: Vec<u8> = vec![]; let rec = has_rec(); let mut first = true; let mut last = false; let mut mixbuf = vec![0f32; 735 * 2];
        run(&exe, iso, saves.into(), Config { log, fixed_clock: true, width: wi, height: h, shape }, Box::new(move |w| {
            let f = w.frame; if first { first = false; eprintln!("first picture after {:.2} s", began.elapsed().as_secs_f32()) }
            if let Some(m) = sound::MIX.lock().unwrap().as_mut() { m.render(&mut mixbuf, 44100); if rec { for v in &mixbuf { snd.extend(((v * 32000.) as i16).to_le_bytes()) } } }
            if !nogl && (every > 0 && f % every == 0 || at.contains(&f)) { let (a, b, d) = w.d3d.gpu.grab(); egl::png(&format!("{out}/{f:05}.png"), a, b, &d) }
            w.d3d.gpu.mute = f < from || !all && !(f..f + 3).any(|f| every > 0 && f % every == 0 || at.contains(&f) || f == trace);
            if menus && w.menu != last { last = w.menu; eprintln!("[{f}] menu {last}") }
            if dumps.contains(&f) { let v = std::slice::from_raw_parts(w.m.add(0x61e000), 0xae6154); std::fs::write(format!("{out}/{f:05}.mem"), v).unwrap() }
            if f == trace { for s in w.d3d.gpu.shots.drain(..) { eprintln!("{s}") } w.d3d.gpu.trace = false } if f + 1 == trace { w.d3d.gpu.trace = true }
            for (at, k, n) in &keys { let on = f == *at; let off = f == at + n; if !on && !off { continue } if let Some(b) = k.strip_prefix('b') { w.input.button(b.parse().unwrap(), on) } else if let Some(p) = k.strip_prefix('p') { let (a, b) = p.split_once('/').unwrap(); if on { w.point(a.parse::<f32>().unwrap() / 100., b.parse::<f32>().unwrap() / 100.) } } else if let Some(p) = k.strip_prefix('m') { if on { let (x, y) = p.split_once('/').unwrap(); w.input.motion(x.parse().unwrap(), y.parse().unwrap(), 0) } } else { w.input.key(k.parse().unwrap(), on) } }
            if f % 100 == 0 && w.cfg.log { eprintln!("[{f}] {:.1} s, {} draws in {} calls, {} triangles, heap {} MB", began.elapsed().as_secs_f32(), w.d3d.gpu.draws, w.d3d.gpu.calls, w.d3d.gpu.triangles, w.heap.used >> 20) } w.d3d.gpu.draws = 0; w.d3d.gpu.calls = 0; w.d3d.gpu.triangles = 0;
            if f >= frames { if rec { std::fs::write(format!("{out}/sound.raw"), &snd).unwrap() } eprintln!("{f} pictures in {:.1} s", began.elapsed().as_secs_f32()); std::process::exit(0) }
        }), Box::new(move |w| { if !nogl { let f = egl::start(); w.d3d.gpu.scale = scale; w.d3d.gpu.start(gl::Gl::load(&f)) } }));
    }).unwrap(); t.join().unwrap();
}
fn has_rec() -> bool { std::env::args().any(|x| x == "sound") }
