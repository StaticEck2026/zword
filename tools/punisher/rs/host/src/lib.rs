//! Everything the game expects around it: memory, files, windows, picture, sound, controls.
#![allow(static_mut_refs, clippy::missing_safety_doc, clippy::too_many_arguments)]
pub mod iface;
pub mod mem;
pub mod files;
pub mod os;
pub mod com;
pub mod d3d;
pub mod gpu;
pub mod gl;
pub mod shade;
pub mod input;
pub mod bink;
pub mod binkt;
pub mod binkv;
pub mod sound;
use cpu::*;
use std::collections::HashMap;

pub const IMAGE: u32 = 0x400000;
pub const STACK: (u32, u32) = (0x0180_0000, 0x40_0000);
pub const VT: u32 = 0x0200_0000;
pub const TEB: u32 = 0x7ffd_0000;
pub const BACK: u32 = 0xf000_0000;
pub const IMPORT: u32 = 0xf010_0000;
pub const METHOD: u32 = 0xf100_0000;

pub struct Config { pub log: bool, pub fixed_clock: bool, pub width: u32, pub height: u32, /** breadth to height of the whole picture; the game itself only knows 4:3 */ pub shape: f32 }
pub struct World {
    pub m: *mut u8, pub cfg: Config, pub heap: mem::Heap, pub files: files::Files, pub os: os::Os, pub com: com::Com, pub d3d: d3d::D3d, pub input: input::Input, pub sound: sound::Sound,
    pub imports: Vec<os::Import>, pub seen: HashMap<String, u32>, pub frame: u32, pub busy: bool, pub menu: bool, /** what the game is at: its own number */ pub state: u32, /** a cutscene runs; a notice waits for Enter */ pub film: bool, pub note: bool,
    /// the front end: called with every finished picture
    pub present: Box<dyn FnMut(&mut World)>,
}
impl World {
    /// the menus' pointer straight to a place, both counted 0 to 1 over the picture
    pub fn point(&mut self, x: f32, y: f32) { let x = ((x - 0.5) * self.d3d.gpu.wide.max(1.) + 0.5).clamp(0., 1.); unsafe { let (a, b) = (l32(self.m, 0xcc3274), l32(self.m, 0xcc3270)); if a > 0 && a < 10000 && b > 0 && b < 10000 { s32(self.m, 0xcc31b0, (x * a as f32) as u32); s32(self.m, 0xcc31ac, (y * b as f32) as u32) } } }
}
pub static mut WORLD: *mut World = std::ptr::null_mut();
#[inline(always)] pub fn w() -> &'static mut World { unsafe { &mut *WORLD } }
static mut MAP: Vec<Option<Routine>> = vec![];

/// the values handed to a function from outside, read off the game's stack
pub struct X<'a> { pub c: &'a mut Cpu, pub m: *mut u8, pub at: u32 }
impl X<'_> {
    #[inline(always)] pub fn a(&self, k: u32) -> u32 { unsafe { l32(self.m, self.at + 4 * k) } }
    #[inline(always)] pub fn f(&self, k: u32) -> f32 { f32::from_bits(self.a(k)) }
    #[inline(always)] pub fn r(&self, a: u32) -> u32 { unsafe { l32(self.m, a) } }
    #[inline(always)] pub fn p(&self, a: u32, v: u32) { unsafe { s32(self.m, a, v) } }
    pub fn text(&self, k: u32) -> String { text(self.m, self.a(k)) }
    pub fn bytes(&self, a: u32, n: u32) -> &'static mut [u8] { bytes(self.m, a, n) }
}
pub fn bytes(m: *mut u8, a: u32, n: u32) -> &'static mut [u8] { if n == 0 { return &mut [] } unsafe { std::slice::from_raw_parts_mut(m.add(a as usize), n as usize) } }
pub fn text(m: *mut u8, a: u32) -> String { if a == 0 { return String::new() } let mut v = vec![]; let mut a = a; unsafe { loop { let b = l8(m, a); if b == 0 { break } v.push(b); a += 1 } } v.iter().map(|&b| b as char).collect() }

#[macro_export] macro_rules! say { ($($t:tt)*) => { if $crate::w().cfg.log { eprintln!($($t)*) } } }
/// only the first time
pub fn once(t: String) { let n = w().seen.entry(t.clone()).or_insert(0); *n += 1; if *n == 1 { eprintln!("[{}] {t}", w().frame) } }

/// calls one of the game's own routines from outside
pub unsafe fn guest(c: &mut Cpu, m: *mut u8, f: u32, args: &[u32], pops: bool) -> u32 {
    let keep = (c.eax, c.ecx, c.edx, c.ebx, c.ebp, c.esi, c.edi, c.top, c.esp, c.fsw, c.cw, c.df);
    c.df = false;
    for a in args.iter().rev() { c.esp -= 4; s32(m, c.esp, *a) }
    c.esp -= 4; s32(m, c.esp, BACK);
    call(c, m, f);
    let r = c.eax; let want = if pops { keep.8 } else { keep.8 - 4 * args.len() as u32 };
    if c.esp != want { once(format!("callback {f:x} leaves the stack at {:x} instead of {want:x}", c.esp)) }
    (c.eax, c.ecx, c.edx, c.ebx, c.ebp, c.esi, c.edi, c.top, c.esp, c.fsw, c.cw, c.df) = keep;
    r
}
unsafe fn outside(c: &mut Cpu, m: *mut u8, t: u32) {
    if t & 0xfff0_0000 == IMPORT {
        let i = &w().imports[(t & 0xffff) as usize];
        let at = c.esp + 4;
        let r = (i.run)(&mut X { c, m, at });
        c.eax = r; c.esp = at + 4 * i.args as u32; return
    }
    if t & 0xff00_0000 == METHOD {
        let (k, j) = (t >> 12 & 0xfff, t & 0xfff);
        let at = c.esp + 4; let this = l32(m, at); let id = l32(m, this + 4);
        let n = iface::ALL[k as usize].1[j as usize].1 as u32;
        let r = com::method(&mut X { c, m, at: at + 4 }, k, j, this, id);
        c.eax = r; c.esp = at + 4 + 4 * n; return
    }
    fail(c, m, &format!("jump to {t:x}, where there is no routine"))
}
unsafe fn wrong(c: &mut Cpu, a: u32) { fail(c, w().m, &format!("instruction at {a:x} that was not turned over")) }
pub static mut ONFAIL: Option<fn(&str)> = None;
pub unsafe fn fail(c: &mut Cpu, m: *mut u8, why: &str) -> ! {
    let mut t = format!("STOPPED in picture {}: {why}\neax {:x} ecx {:x} edx {:x} ebx {:x} esp {:x} ebp {:x} esi {:x} edi {:x}\nstack:", w().frame, c.eax, c.ecx, c.edx, c.ebx, c.esp, c.ebp, c.esi, c.edi);
    let mut n = 0; let mut a = c.esp & !3;
    while a < STACK.0 + STACK.1 && n < 40 { let v = l32(m, a); if (0x401000..0x5f5000).contains(&v) && (l8(m, v - 5) == 0xe8 || l8(m, v - 2) == 0xff || l8(m, v - 3) == 0xff || l8(m, v - 6) == 0xff) { t += &format!(" {v:x}"); n += 1 } a += 4 }
    #[cfg(feature = "trail")] { t += &format!("\nfloat stack {}; open:", c.top as isize); for o in (*(&raw const cpu::OPEN)).iter() { t += &format!(" {:x}/{}", o.0, o.2 as isize) } let mut l = (*(&raw const cpu::LEAKS)).clone(); l.sort_by_key(|x| (-x.2, x.1)); t += "\nleft behind:"; for x in l.iter().take(60) { t += &format!(" {:x}×{}:{}", x.0, x.1, x.2) } }
    if c.step > 0 { t += "\ntrail:"; for k in 0..64 { t += &format!(" {:x}", c.trail[(c.step + k) & 63]) } }
    eprintln!("{t}"); if let Some(f) = ONFAIL { f(&t) } std::process::exit(9)
}
fn clock() -> u64 { w().os.micro() * 1000 }
/// who looked after such faults before; a computer's Java makes some of its own (Android's gets them before us)
static mut BEFORE: [Option<libc::sigaction>; 2] = [None; 2];
extern "C" fn crash(s: i32, i: *mut libc::siginfo_t, u: *mut libc::c_void) { unsafe { let a = (*i).si_addr() as usize; if cfg!(not(target_os = "android")) && a.wrapping_sub(w().m as usize) >= 1 << 32 { if let Some(b) = BEFORE[(s == libc::SIGBUS) as usize].as_ref().filter(|b| b.sa_sigaction > 1) { let f: extern "C" fn(i32, *mut libc::siginfo_t, *mut libc::c_void) = std::mem::transmute(b.sa_sigaction); return f(s, i, u) } } libc::signal(libc::SIGSEGV, libc::SIG_DFL); libc::signal(libc::SIGBUS, libc::SIG_DFL); let a = (*i).si_addr() as usize; let c = CPU; let g = a.wrapping_sub(w().m as usize); fail(&mut *c, w().m, &if g < 1 << 32 { format!("the game touched {g:x}") } else { format!("host fault at {a:x}") }) } }
pub static mut CPU: *mut Cpu = std::ptr::null_mut();

/// starts the game; comes back only when it ends
pub unsafe fn run(exe: &[u8], iso: std::fs::File, saves: std::path::PathBuf, cfg: Config, present: Box<dyn FnMut(&mut World)>, begin: Box<dyn FnOnce(&mut World)>) {
    let m = mem::reserve();
    let u = |o: usize| u32::from_le_bytes(exe[o..o + 4].try_into().unwrap());
    let h = u(0x3c) as usize; let size = u(h + 24 + 56); mem::open(m, IMAGE, size + 0x1000);
    for k in 0..(u(h + 6) & 0xffff) as usize { let s = h + 24 + (u(h + 20) & 0xffff) as usize + 40 * k; let (va, rs, ra) = (u(s + 12), u(s + 16), u(s + 20) as usize); let n = rs.min(size - va); bytes(m, IMAGE + va, n).copy_from_slice(&exe[ra..ra + n as usize]) }
    bytes(m, IMAGE, 0x1000).copy_from_slice(&exe[..0x1000]);
    mem::open(m, STACK.0, STACK.1); mem::open(m, VT, 0x20000); mem::open(m, TEB, 0x2000);
    let entry = IMAGE + u(h + 24 + 16);
    let shape = cfg.shape; let mut world = Box::new(World { m, cfg, heap: mem::Heap::new(m), files: files::Files::new(iso, saves), os: os::Os::new(), com: com::Com::default(), d3d: d3d::D3d::new(), input: input::Input::new(), sound: sound::Sound::new(), imports: vec![], seen: HashMap::new(), frame: 0, busy: false, menu: false, state: 0, film: false, note: false, present });
    world.d3d.gpu.wide = (shape / (4. / 3.)).max(1.);
    WORLD = Box::into_raw(world);
    w().os.settings(); begin(w());
    // the outside functions get addresses nobody else has
    let d = u(h + 24 + 104) + IMAGE; let mut k = 0;
    loop {
        let e = d + 20 * k; if l32(m, e + 12) == 0 { break } let dll = text(m, IMAGE + l32(m, e + 12)); let (mut names, mut slot) = (l32(m, e), l32(m, e + 16)); if names == 0 { names = slot }
        loop { let n = l32(m, IMAGE + names); if n == 0 { break } let name = if n >> 31 != 0 { format!("{dll}#{}", n & 0xffff) } else { text(m, IMAGE + n + 2) }; let i = w().imports.len() as u32; w().imports.push(os::find(&name)); s32(m, IMAGE + slot, IMPORT + i); names += 4; slot += 4 }
        k += 1
    }
    com::tables(m);
    MAP = vec![None; 0x200000]; for (a, f) in table::LIST.iter() { MAP[(*a - IMAGE) as usize] = Some(*f) }
    let top = STACK.0 + STACK.1 - 0x100;
    s32(m, TEB, 0xffff_ffff); s32(m, TEB + 4, STACK.0 + STACK.1); s32(m, TEB + 8, STACK.0); s32(m, TEB + 0x18, TEB); s32(m, TEB + 0x30, TEB + 0x1000);
    let c = Box::leak(Box::new(Cpu { eax: 0, ecx: 0, edx: 0, ebx: 0, esp: top, ebp: 0, esi: 0, edi: 0, fsw: 0, cw: 0x27f, fs: TEB, id: 0, df: false, top: 40, st: [0.0; 48], routines: MAP.as_ptr(), first: IMAGE, count: 0x200000, outside, bad: wrong, clock, trail: [0; 64], step: 0, seen: 0 }));
    CPU = c;
    // a fault still has to be able to say where
    let s = libc::mmap(std::ptr::null_mut(), 0x40000, libc::PROT_READ | libc::PROT_WRITE, libc::MAP_PRIVATE | libc::MAP_ANONYMOUS, -1, 0); let st = libc::stack_t { ss_sp: s, ss_flags: 0, ss_size: 0x40000 }; libc::sigaltstack(&st, std::ptr::null_mut());
    let mut sa: libc::sigaction = std::mem::zeroed(); sa.sa_sigaction = crash as *const () as usize; sa.sa_flags = libc::SA_SIGINFO | libc::SA_ONSTACK; for (k, n) in [libc::SIGSEGV, libc::SIGBUS].into_iter().enumerate() { let mut o: libc::sigaction = std::mem::zeroed(); libc::sigaction(n, &sa, &mut o); BEFORE[k] = Some(o) }
    s32(m, c.esp, BACK); call(c, m, entry);
}
