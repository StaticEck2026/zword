//! For the comparison with a real emulator: one routine, given registers and memory.
use cpu::*;
static mut MAP: Vec<Option<Routine>> = vec![];
unsafe fn outside(_c: &mut Cpu, _m: *mut u8, t: u32) { eprintln!("outside {t:x}"); std::process::exit(7) }
unsafe fn wrong(_c: &mut Cpu, a: u32) { eprintln!("bad {a:x}"); std::process::exit(8) }
fn clock() -> u64 { 0 }
#[no_mangle] pub unsafe extern "C" fn run(at: u32, r: *mut u32, fp: *mut f64, m: *mut u8) -> u32 {
    #[allow(static_mut_refs)] if MAP.is_empty() { MAP = vec![None; 0x200000]; for (a, f) in table::LIST.iter() { MAP[(*a - 0x400000) as usize] = Some(*f) } }
    let r = std::slice::from_raw_parts_mut(r, 8);
    #[allow(static_mut_refs)] let mut c = Cpu { eax: r[0], ecx: r[1], edx: r[2], ebx: r[3], esp: r[4], ebp: r[5], esi: r[6], edi: r[7], fsw: 0, cw: 0x27f, fs: 0x7ff00000, id: 0, df: false, top: 24, st: [0.0; 48], routines: MAP.as_ptr(), first: 0x400000, count: 0x200000, outside, bad: wrong, clock, trail: [0; 64], step: 0, seen: 0 };
    let Some(f) = MAP[(at - 0x400000) as usize] else { return 1 };
    f(&mut c, m);
    r.copy_from_slice(&[c.eax, c.ecx, c.edx, c.ebx, c.esp, c.ebp, c.esi, c.edi]);
    for k in 0..4 { *fp.add(k) = c.st[c.top + k] } (24 - c.top as i32) as u32
}
