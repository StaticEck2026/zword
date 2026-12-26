//! Window, loudspeaker, keyboard and controllers for Windows and Linux.
#![windows_subsystem = "windows"]
mod tube;
use asterix_game::{Dof, Host, Input, Screen, Sound, Synth, MOST};
use sdl2::audio::{AudioCallback, AudioSpecDesired};
use sdl2::controller::{Axis, Button, GameController};
use sdl2::event::Event;
use sdl2::keyboard::{Keycode, Mod, Scancode};
use sdl2::pixels::{Color, PixelFormatEnum};
use sdl2::video::FullscreenType;
use std::collections::VecDeque;
use std::sync::mpsc::{sync_channel, Receiver, SyncSender};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

const RATE: i32 = 48000;
/// The European console showed 49.70 pictures per second.
const PICTURE: Duration = Duration::from_nanos(20_120_133);

/// The game runs on its own thread; this carries pictures out and buttons in.
struct Line { out: SyncSender<(Box<[u8; MOST]>, (usize, usize))>, buttons: Receiver<Input>, speaker: Arc<Mutex<VecDeque<Vec<u8>>>>, luck: u32 }
impl Host for Line {
    fn show(&mut self, screen: &mut Screen, sound: &mut Sound) -> Input {
        let mut picture = Box::new([0; MOST]);
        let size = screen.paint_deep(&mut picture);
        self.speaker.lock().unwrap().push_back(std::mem::take(&mut sound.orders));
        if self.out.send((picture, size)).is_ok() {
            if let Ok(i) = self.buttons.recv() { return i }
        }
        // the window is gone: nothing more to do until the program ends
        loop { std::thread::park() }
    }
    fn dice(&mut self) -> u8 {
        self.luck ^= self.luck << 13;
        self.luck ^= self.luck >> 17;
        self.luck ^= self.luck << 5;
        (self.luck >> 8) as u8 & 0x7f
    }
}

struct Speaker { orders: Arc<Mutex<VecDeque<Vec<u8>>>>, synth: Synth, left: f64, started: bool }
impl AudioCallback for Speaker {
    type Channel = f32;
    fn callback(&mut self, out: &mut [f32]) {
        for x in out.iter_mut() {
            if self.left <= 0.0 {
                let mut q = self.orders.lock().unwrap();
                // start with a small reserve; if too much piles up, catch up
                if !self.started && q.len() >= 3 { self.started = true }
                if self.started {
                    let n = if q.len() > 7 { q.len() - 4 } else { 1 };
                    for _ in 0..n {
                        match q.pop_front() { Some(o) => for v in o { self.synth.order(v) }, None => self.started = false }
                    }
                }
                self.left += RATE as f64 * PICTURE.as_secs_f64();
            }
            self.left -= 1.0;
            *x = self.synth.sample();
        }
    }
}

fn main() -> Result<(), String> {
    // --test N FILE: runs N pictures without waiting and writes the last one; with - as FILE it runs at normal speed
    // and writes the seconds it took to the file "seconds". A second file gets the whole window as it looks. For checking a build.
    let args: Vec<String> = std::env::args().collect();
    let test = args.iter().position(|a| a == "--test").map(|i| (args[i + 1].parse::<u32>().unwrap(), args[i + 2].clone()));
    let window_photo = args.iter().position(|a| a == "--test").and_then(|i| args.get(i + 3).cloned()).filter(|a| !a.starts_with("--"));

    sdl2::hint::set("SDL_RENDER_SCALE_QUALITY", "0");
    let sdl = sdl2::init()?;
    let video = sdl.video()?;
    let window = video.window("Asterix", 1280, 768).position_centered().resizable().build().map_err(|e| e.to_string())?;
    let mut canvas = window.into_canvas().build().map_err(|e| e.to_string())?;
    let maker = canvas.texture_creator();
    // the first level is wider than the rest of the game
    let mut both = Vec::new();
    for size in [(256, 192), (320, 180)] { both.push((size, maker.create_texture_streaming(PixelFormatEnum::ARGB8888, size.0 as u32, size.1 as u32).map_err(|e| e.to_string())?)) }
    for t in &mut both { t.1.set_blend_mode(sdl2::render::BlendMode::Blend) }
    // what is far away, a little out of focus: it lies behind the picture, which is empty where one sees through to it. This one is drawn without hard edges.
    sdl2::hint::set("SDL_RENDER_SCALE_QUALITY", "1");
    let mut far = maker.create_texture_streaming(PixelFormatEnum::ARGB8888, 320, 180).map_err(|e| e.to_string())?;
    sdl2::hint::set("SDL_RENDER_SCALE_QUALITY", "0");
    let (mut dof, mut soft) = (Dof::new(), vec![0u32; MOST]);
    sdl.mouse().show_cursor(false);
    // the look of an old television and the soft distance: both off at first; what one chose last is remembered in a small file
    let note = sdl2::filesystem::pref_path("asterix", "asterix").ok().map(|p| std::path::Path::new(&p).join("looks"));
    let kept = note.as_ref().and_then(|n| std::fs::read_to_string(n).ok()).unwrap_or_default();
    let (mut crt, mut blurred) = (kept.contains("tv"), kept.contains("dof"));
    // for checking a build: these win over what is kept
    if let Some(i) = args.iter().position(|a| a == "--look") { (crt, blurred) = (args[i + 1].contains("tv"), args[i + 1].contains("dof")) }
    let mut glass = tube::Tube::new(&maker, canvas.info().flags & sdl2::sys::SDL_RendererFlags::SDL_RENDERER_SOFTWARE as u32 != 0);
    let mut moved: Option<Instant> = Some(Instant::now());   // the mouse pointer shows for a while after the mouse has moved

    let speaker = Arc::new(Mutex::new(VecDeque::new()));
    let (out, pictures) = sync_channel(1);
    let (press, buttons) = sync_channel(1);
    let luck = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.subsec_nanos()).unwrap_or(7) | 1;
    let line = Line { out, buttons, speaker: speaker.clone(), luck };
    std::thread::Builder::new().stack_size(16 << 20).spawn(move || asterix_game::play(Box::new(line))).map_err(|e| e.to_string())?;

    // no loudspeaker is no reason not to play
    let audio = sdl.audio().and_then(|a| {
        let want = AudioSpecDesired { freq: Some(RATE), channels: Some(1), samples: Some(512) };
        a.open_playback(None, &want, |_| Speaker { orders: speaker.clone(), synth: Synth::new(RATE as f64), left: 0.0, started: false })
    }).ok();
    if let Some(a) = &audio { a.resume() }

    let pads = sdl.game_controller()?;
    let mut open: Vec<GameController> = Vec::new();
    let mut events = sdl.event_pump()?;
    let mut due = Instant::now();
    let mut count = 0;
    let began = Instant::now();
    let mut full = false;
    loop {
        let (picture, (wide, high)) = match pictures.recv() { Ok(p) => p, Err(_) => return Ok(()) };
        let texture = &mut both.iter_mut().find(|t| t.0 == (wide, high)).unwrap().1;
        let dots = &picture[..wide * high];
        let see_far = blurred && dof.blur(dots, wide, &mut soft, 16);
        let colour = |c: u8| 0xff00_0000 | (c as u32 & 3) * 85 << 16 | (c as u32 >> 2 & 3) * 85 << 8 | (c as u32 >> 4 & 3) * 85;
        let fill = |t: &mut sdl2::render::Texture, dot: &dyn Fn(usize) -> u32| t.with_lock(None, |to, pitch| {
            for (y, row) in to.chunks_mut(pitch).take(high).enumerate() { for (x, o) in row.chunks_exact_mut(4).take(wide).enumerate() { o.copy_from_slice(&dot(y * wide + x).to_ne_bytes()) } }
        });
        fill(texture, &|i| if see_far && dots[i] > 63 { 0 } else { colour(dots[i]) })?;
        if see_far { fill(&mut far, &|i| soft[i])? }
        let far = see_far.then_some(&far);
        // for a computer without a graphics chip
        let all = |i: usize| if see_far && dots[i] > 63 { soft[i] } else { colour(dots[i]) };
        let (w, h) = canvas.output_size()?;
        let zoom = (w as f32 / wide as f32).min(h as f32 / high as f32);
        // whole dots where there is room for them
        let zoom = if zoom >= 1.0 && !crt { zoom.floor() } else { zoom };
        let (tw, th) = ((wide as f32 * zoom) as u32, (high as f32 * zoom) as u32);
        canvas.set_draw_color(Color::RGB(0, 0, 0));
        canvas.clear();
        let to = sdl2::rect::Rect::new((w as i32 - tw as i32) / 2, (h as i32 - th as i32) / 2, tw, th);
        // a graphics driver that cannot do it: the plain picture
        if crt && glass.draw(&mut canvas, far, texture, &all, wide, high, to).is_err() { crt = false }
        if !crt { if let Some(f) = far { canvas.copy(f, None, to)? } canvas.copy(texture, None, to)? }
        let [crt_at, dof_at] = tube::buttons(w, h, to);
        if moved.is_some_and(|m| m.elapsed() > Duration::from_secs(3)) { moved = None; sdl.mouse().show_cursor(false) }
        tube::draw_button(&mut canvas, crt_at, 0, crt)?;
        tube::draw_button(&mut canvas, dof_at, 1, blurred)?;
        if let Some((file, _)) = window_photo.as_ref().zip(test.as_ref()).filter(|(_, t)| count + 1 == t.0) {
            let p = canvas.read_pixels(None, PixelFormatEnum::RGB24)?;
            let mut o = format!("P6 {w} {h} 255\n").into_bytes(); o.extend(p); std::fs::write(file, o).map_err(|e| e.to_string())?;
        }
        canvas.present();

        count += 1;
        if let Some((n, file)) = &test {
            if count == *n && file == "-" { return std::fs::write("seconds", format!("{:.3}\n", began.elapsed().as_secs_f64())).map_err(|e| e.to_string()) }
            if count == *n {
                let mut o = format!("P6 {wide} {high} 255\n").into_bytes();
                for c in picture[..wide * high].iter() { for i in 0..3 { o.push((c >> (2 * i) & 3) * 85) } }
                std::fs::write(file, o).map_err(|e| e.to_string())?;
                return Ok(());
            }
        }
        if test.as_ref().map_or(true, |t| t.1 == "-") {
            due += PICTURE;
            let now = Instant::now();
            if due > now { std::thread::sleep(due - now) } else if now - due > Duration::from_millis(100) { due = now }
        }
        // the buttons are read last, so that they count for the very next picture
        let mut input = Input::default();
        let was = (crt, blurred);
        for e in events.poll_iter() {
            match e {
                Event::Quit { .. } => return Ok(()),
                Event::KeyDown { keycode: Some(k), keymod, repeat: false, .. } => match k {
                    Keycode::Escape if full => { full = false; canvas.window_mut().set_fullscreen(FullscreenType::Off)? }
                    Keycode::Escape => return Ok(()),
                    Keycode::F11 | Keycode::F => { full = !full; canvas.window_mut().set_fullscreen(if full { FullscreenType::Desktop } else { FullscreenType::Off })? }
                    Keycode::Return if keymod.intersects(Mod::LALTMOD | Mod::RALTMOD) => { full = !full; canvas.window_mut().set_fullscreen(if full { FullscreenType::Desktop } else { FullscreenType::Off })? }
                    Keycode::Return | Keycode::P => input.pause = true,
                    Keycode::R => input.restart = true,
                    Keycode::C => crt = !crt,
                    Keycode::B => blurred = !blurred,
                    _ => {}
                },
                Event::ControllerDeviceAdded { which, .. } => if let Ok(c) = pads.open(which) { open.push(c) },
                Event::ControllerDeviceRemoved { which, .. } => open.retain(|c| c.instance_id() != which),
                Event::ControllerButtonDown { button: Button::Start, .. } => input.pause = true,
                Event::ControllerButtonDown { button: Button::Back, .. } => crt = !crt,
                Event::MouseMotion { .. } => { if moved.is_none() { sdl.mouse().show_cursor(true) } moved = Some(Instant::now()) }
                Event::MouseButtonDown { x, y, .. } => {
                    // the window may count in larger steps than the picture on it
                    let (ww, wh) = canvas.window().size();
                    let at = (x * w as i32 / ww.max(1) as i32, y * h as i32 / wh.max(1) as i32);
                    if crt_at.contains_point(at) { crt = !crt }
                    if dof_at.contains_point(at) { blurred = !blurred }
                    moved = Some(Instant::now());
                }
                _ => {}
            }
        }
        if (crt, blurred) != was { if let Some(n) = &note { let _ = std::fs::write(n, format!("{} {}", if crt { "tv" } else { "-" }, if blurred { "dof" } else { "-" })); } }
        let k = events.keyboard_state();
        let key = |s: &[Scancode]| s.iter().any(|&s| k.is_scancode_pressed(s));
        let pad = |b: Button| open.iter().any(|c| c.button(b));
        let stick = |a: Axis, sign: i32| open.iter().any(|c| c.axis(a) as i32 * sign > 14000);
        input.left = key(&[Scancode::Left, Scancode::A]) || pad(Button::DPadLeft) || stick(Axis::LeftX, -1);
        input.right = key(&[Scancode::Right, Scancode::D]) || pad(Button::DPadRight) || stick(Axis::LeftX, 1);
        input.up = key(&[Scancode::Up, Scancode::W]) || pad(Button::DPadUp) || stick(Axis::LeftY, -1);
        input.down = key(&[Scancode::Down, Scancode::S]) || pad(Button::DPadDown) || stick(Axis::LeftY, 1);
        input.one = key(&[Scancode::Z, Scancode::Y, Scancode::J, Scancode::LCtrl]) || pad(Button::X) || pad(Button::B);
        input.two = key(&[Scancode::X, Scancode::K, Scancode::Space]) || pad(Button::A) || pad(Button::Y);
        // a real pad cannot be pushed both ways at once
        if input.left && input.right { input.left = false; input.right = false }
        if input.up && input.down { input.up = false; input.down = false }
        if test.is_some() { input.one = count % 60 < 3 }
        if press.send(input).is_err() { return Ok(()) }
    }
}
