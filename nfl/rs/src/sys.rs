//! The parts of the machine the game talks to: files, memory blocks, clock, keyboard, speaker.
use crate::core::*;
use crate::video::*;
use std::collections::VecDeque;
use std::fs::{File, OpenOptions};
use std::io::{Read, Seek, SeekFrom, Write};
use std::path::PathBuf;
use std::sync::{Arc, Condvar, Mutex};

/// What the outside (screen, touch keys, sound) shares with the running game.
pub struct Port { pub frame: Mutex<Frame>, pub keys: Mutex<VecDeque<(u8, u8)>>, pub wake: Condvar, pub tone: Mutex<VecDeque<(u64, f32)>>, pub stop: std::sync::atomic::AtomicBool, pub mods: std::sync::atomic::AtomicU8, pub waiting: std::sync::atomic::AtomicBool, pub rest: std::sync::atomic::AtomicBool, pub haste: std::sync::atomic::AtomicBool, pub now: std::sync::atomic::AtomicU64 }
impl Port { pub fn new() -> Arc<Port> { Arc::new(Port { frame: Mutex::new(Frame::default()), keys: Mutex::new(VecDeque::new()), wake: Condvar::new(), tone: Mutex::new(VecDeque::new()), stop: Default::default(), mods: Default::default(), waiting: Default::default(), rest: Default::default(), haste: Default::default(), now: Default::default() }) } }
struct Fh { f: File, name: String }
struct Block { seg: u16, size: u16, used: bool }
pub struct Exit(pub u8);

pub struct Sys {
    pub v: Video, pub dirty: bool, pub root: PathBuf, pub port: Arc<Port>, pub ips: u64, pub real: bool, pub dark: bool, quick: bool,
    files: Vec<Option<Fh>>, blocks: Vec<Block>, strat: u16, pub psp: u16, pub dta: (u16, u16), find: Vec<PathBuf>,
    pub next_tick: u64, pub next_frame: u64, film: (u64, bool), pub pit: u32, pit_lo: Option<u8>, pub ch2: u32, ch2_lo: Option<u8>, pub p61: u8, pub t0: Option<std::time::Instant>, clk0: u64, pub epoch: (u32, u32, u32, u32),
    pub notes: std::collections::BTreeMap<String, u32>, pub script: VecDeque<(u64, u8, u8)>, pub on_idle: Option<Box<dyn FnMut(&mut Vec<(u8, u8)>, &str) -> bool + Send>>, pub out: Vec<u8>, pub ov: Option<(u16, u16)>, pub irq: bool, pub stop_at: u64, pub texts: Option<(File, Vec<u8>)>, hold: u64, pub pace: f64, pub trace: bool, pub shots: Vec<(u64, String)>, pub parts: Vec<(usize, usize, usize, u32)>, pub log: Option<(std::io::BufWriter<File>, u64)>, pub fine: (u64, u64),
}

impl Sys {
    pub fn new(root: PathBuf, port: Arc<Port>) -> Sys {
        Sys { v: Video::new(), texts: None, hold: 0, pace: 1.0, dirty: true, root, port, ips: 5_000_000, real: false, dark: false, quick: false, files: (0..5).map(|_| None).collect(), blocks: vec![], strat: 0, psp: 0x1a0, dta: (0x1a0, 0x80), find: vec![], next_tick: 0, next_frame: 0, film: (0, false), pit: 65536, pit_lo: None, ch2: 65536, ch2_lo: None, p61: 0, t0: None, clk0: 0, epoch: (1986, 1, 26, 15 * 3600), notes: Default::default(), script: VecDeque::new(), on_idle: None, out: vec![], ov: None, irq: false, stop_at: u64::MAX, trace: false, shots: vec![], parts: vec![], log: None, fine: (u64::MAX, 0) }
    }
    pub fn note(&mut self, s: String) { *self.notes.entry(s).or_insert(0) += 1; }
    fn find_path(&self, name: &str) -> Option<PathBuf> {
        let n = name.replace('\\', "/"); let n = n.rsplit(':').next().unwrap_or(""); let mut p = self.root.clone();
        let parts: Vec<&str> = n.split('/').filter(|s| !s.is_empty() && *s != ".").collect();
        for (i, part) in parts.iter().enumerate() {
            if *part == ".." { return None; }
            let hit = std::fs::read_dir(&p).ok()?.filter_map(|e| e.ok()).find(|e| e.file_name().to_string_lossy().eq_ignore_ascii_case(part)).map(|e| e.path());
            match hit { Some(h) => p = h, None if i + 1 == parts.len() => p = p.join(part.to_ascii_uppercase()), None => return None }
        }
        Some(p)
    }
}

pub fn ticks_of(sys: &Sys, clk: u64) -> f64 { clk as f64 / sys.ips as f64 }

impl Sys {
    /// a stretch of a file was read into memory: from now on that part of the program is there
    pub fn placed(&mut self, a: usize, n: usize, pos: u32) {
        let mut v = vec![]; for &(s, l, u, o) in &self.parts { if s + l <= a || s >= a + n { v.push((s, l, u, o)); } else { if s < a { v.push((s, a - s, u, o)); } if s + l > a + n { v.push((a + n, s + l - a - n, u, o + (a + n - s) as u32)); } } }
        #[cfg(not(feature = "reference"))] for (i, p) in crate::gen::PARTS.iter().enumerate() { if pos == u32::MAX { break; } let (lo, hi) = (pos.max(p.0), (pos + n as u32).min(p.0 + p.1)); if lo < hi { v.push((a + (lo - pos) as usize, (hi - lo) as usize, i, lo - p.0)); } } self.parts = v; }
}
impl M {
    pub fn new(sys: Sys) -> M { let mut m = M { r: [0; 8], s: [0; 6], ip: 0, cf: false, pf: false, af: false, zf: false, sf: false, of: false, df: false, iflag: true, clk: 0, due: 0, mem: vec![0; 0x110010], sys }; m.boot(); m }
    fn boot(&mut self) {
        for i in 0..256usize { self.q16(i * 4, i as u16 * 4); self.q16(i * 4 + 2, 0xf000); }
        self.q16(0x410, 0x0d26 | 0x40); self.q16(0x413, 640); self.q16(0x41a, 0x1e); self.q16(0x41c, 0x1e); self.q16(0x480, 0x1e); self.q16(0x482, 0x3e);
        for (o, f) in [(0xc1000usize, &crate::font::F8[..]), (0xc2000, &crate::font::F14[..]), (0xc3000, &crate::font::F16[..])] { self.mem[o..o + f.len()].copy_from_slice(f); } let hi = crate::font::F8[1024..].to_vec(); self.mem[0xc1400..0xc1800].copy_from_slice(&hi); let lo = crate::font::F8[..1024].to_vec(); self.mem[0xffa6e..0xffa6e + 1024].copy_from_slice(&lo);
        self.mem[0xffffe] = 0xfc; let t = self.sys.epoch.3 as f64 * 18.2065; self.q32(0x46c, t as u32); self.set_mode(3, true);
    }
    /// Puts the program into memory the way DOS does; returns the paragraph it was loaded at.
    pub fn load(&mut self, exe: &[u8], args: &str) -> u16 {
        let w = |o: usize| u16::from_le_bytes([exe[o], exe[o + 1]]); let psp = self.sys.psp; let seg = psp + 0x10; let hdr = w(8) as usize * 16; let end = (w(4) as usize - 1) * 512 + if w(2) == 0 { 512 } else { w(2) as usize };
        let a = (seg as usize) << 4; self.mem[a..a + end - hdr].copy_from_slice(&exe[hdr..end]);
        for i in 0..w(6) as usize { let r = w(0x18) as usize + i * 4; let t = ((seg as usize + w(r + 2) as usize) << 4) + w(r) as usize; let v = self.p16(t); self.q16(t, v.wrapping_add(seg)); }
        let env = psp - 0x20; let e = (env as usize) << 4; let s = b"PATH=C:\\\0COMSPEC=C:\\COMMAND.COM\0\0\x01\0C:\\NFL.EXE\0"; self.mem[e..e + s.len()].copy_from_slice(s);
        let p = (psp as usize) << 4; self.q16(p, 0x20cd); self.q16(p + 2, 0x9fff); self.q16(p + 0x2c, env); self.mem[p + 0x80] = args.len() as u8; self.mem[p + 0x81..p + 0x81 + args.len()].copy_from_slice(args.as_bytes()); self.mem[p + 0x81 + args.len()] = 13; self.mem[p + 0x18..p + 0x2c].fill(255); self.mem[p + 0x18..p + 0x1d].copy_from_slice(&[1, 1, 1, 0, 2]);
        self.sys.blocks = vec![Block { seg: psp, size: 0x9fff - psp, used: true }]; self.headers(); self.sys.parts.clear(); self.sys.placed(a, end - hdr, hdr as u32);
        self.s = [psp, seg + w(0x16), seg + w(0x0e), psp, 0, 0]; self.sw(SP, w(0x10)); self.ip = w(0x14); self.sys.dta = (psp, 0x80); seg
    }
    fn cstr(&mut self, s: usize, o: u16) -> String { let mut v = vec![]; let mut a = self.lin(s, o); while self.mem[a] != 0 && v.len() < 128 { v.push(self.mem[a]); a += 1; } String::from_utf8_lossy(&v).into_owned() }
    fn alloc(&mut self, n: u16) -> Result<u16, u16> {
        let b = &mut self.sys.blocks; let mut c: Vec<usize> = (0..b.len()).filter(|&i| !b[i].used && b[i].size >= n).collect();
        if c.is_empty() { return Err(b.iter().filter(|x| !x.used).map(|x| x.size).max().unwrap_or(0)); }
        match self.sys.strat & 3 { 1 => c.sort_by_key(|&i| b[i].size), 2 => c.reverse(), _ => {} } let i = c[0];
        if b[i].size > n { let rest = b[i].size - n - 1; if self.sys.strat & 3 == 2 { let s = b[i].seg + b[i].size - n; b[i].size = rest; b.insert(i + 1, Block { seg: s, size: n, used: true }); return Ok(s); } let s = b[i].seg; b.insert(i + 1, Block { seg: s + n + 1, size: rest, used: false }); b[i].size = n; }
        b[i].used = true; Ok(b[i].seg)
    }
    fn merge(&mut self) { let b = &mut self.sys.blocks; let mut i = 0; while i + 1 < b.len() { if !b[i].used && !b[i + 1].used { b[i].size += b[i + 1].size + 1; b.remove(i + 1); } else { i += 1; } } }
    fn resize(&mut self, seg: u16, n: u16) -> Result<(), u16> { self.merge(); let b = &mut self.sys.blocks; let Some(i) = b.iter().position(|x| x.seg == seg) else { return Err(9) }; let mut max = b[i].size; if i + 1 < b.len() && !b[i + 1].used { max += b[i + 1].size + 1; } if n > max { return Err(max); }
        if i + 1 < b.len() && !b[i + 1].used { b.remove(i + 1); } b[i].size = n; if n < max { b.insert(i + 1, Block { seg: seg + n + 1, size: max - n - 1, used: false }); } Ok(()) }
    fn err(&mut self, e: u16) { self.sw(AX, e); self.cf = true; }

    pub fn int21(&mut self) {
        let ah = self.b(4); let al = self.b(0); let dx = self.w(DX);
        match ah {
            0x02 | 0x06 if ah == 2 || self.b(2) != 255 => { let c = self.b(2); self.sys.out.push(c); self.tty(c, 7); }
            0x06 => { if let Some((a, s)) = self.key(true) { self.sb(0, a); self.zf = false; let _ = s; } else { self.sb(0, 0); self.zf = true; } }
            0x01 | 0x07 | 0x08 => { let k = self.wait_key(); self.sb(0, k.0); }
            0x09 => { let mut a = self.lin(DS, dx); while self.mem[a] != b'$' { let c = self.mem[a]; self.sys.out.push(c); self.tty(c, 7); a += 1; } }
            0x0b => { let k = self.key_ready(); self.sb(0, if k { 255 } else { 0 }); }
            0x0d | 0x0e => self.sb(0, 5), 0x19 => self.sb(0, 2), 0x1a => self.sys.dta = (self.s[DS], dx), 0x2f => { let d = self.sys.dta; self.s[ES] = d.0; self.sw(BX, d.1); }
            0x25 => { self.q16(al as usize * 4, dx); let d = self.s[DS]; self.q16(al as usize * 4 + 2, d); if self.sys.trace { self.sys.note(format!("vector {:02x} set", al)); } }
            0x35 => { let o = self.p16(al as usize * 4); let s = self.p16(al as usize * 4 + 2); self.sw(BX, o); self.s[ES] = s; }
            0x2a => { let e = self.sys.epoch; self.sw(CX, e.0 as u16); self.sb(6, e.1 as u8); self.sb(2, e.2 as u8); self.sb(0, 0); }
            0x2c => { let t = self.p32(0x46c) as f64 / 18.2065; self.sb(5, (t / 3600.0) as u8); self.sb(1, ((t / 60.0) as u32 % 60) as u8); self.sb(6, (t as u32 % 60) as u8); self.sb(2, (t.fract() * 100.0) as u8); }
            0x2b | 0x2d => self.sb(0, 0), 0x30 => { self.sw(AX, 5); self.sw(BX, 0); self.sw(CX, 0); } 0x33 => self.sb(2, 0), 0x44 => { if al == 0 { let h = self.w(BX); self.sw(DX, if h < 5 { 0x80d3 } else { 2 }); self.cf = false; } else { self.err(1) } }
            0x3b => self.cf = false, 0x47 => { let a = self.lin(DS, self.w(SI)); self.mem[a] = 0; self.cf = false; }
            0x36 => { self.sw(AX, 8); self.sw(BX, 0x7fff); self.sw(CX, 512); self.sw(DX, 0x7fff); }
            0x3c | 0x3d | 0x5b => { let n = self.cstr(DS, dx); let p = self.sys.find_path(&n);
                let f = p.and_then(|p| if ah == 0x3d { if p.is_file() { OpenOptions::new().read(true).write(al & 3 != 0).open(&p).ok() } else { None } } else { OpenOptions::new().read(true).write(true).create(true).truncate(true).open(&p).ok() });
                if self.sys.trace { eprintln!("[{:.2}s] open {:?} ah={:02x} al={:02x} -> {}", self.clk as f64 / self.sys.ips as f64, n, ah, al, f.is_some()); }
                match f { Some(f) => { let i = match self.sys.files.iter().skip(5).position(|x| x.is_none()) { Some(i) => i + 5, None => { self.sys.files.push(None); self.sys.files.len() - 1 } }; self.sys.files[i] = Some(Fh { f, name: n }); self.sw(AX, i as u16); self.cf = false; } None => self.err(2) } }
            0x3e => { let h = self.w(BX) as usize; if h < self.sys.files.len() { self.sys.files[h] = None; } self.cf = false; }
            0x3f => { let h = self.w(BX) as usize; let n = self.w(CX) as usize; let a = self.lin(DS, dx);
                if h < 5 { self.sw(AX, 0); self.cf = false; return; }
                let mut b = vec![0; n]; let mut got = 0; match self.sys.files.get_mut(h) { Some(Some(f)) => while got < n { match f.f.read(&mut b[got..]) { Ok(0) | Err(_) => break, Ok(k) => got += k } }, _ => return self.err(6) }
                #[cfg(not(feature = "reference"))] { let f = self.sys.files[h].as_mut().unwrap(); let p = f.f.stream_position().unwrap() as u32 - got as u32; let n = f.name.to_ascii_uppercase(); let p = if n.ends_with("NFL.EXE") { p } else if n.ends_with("XNOR.INT") { p + 0x1000000 } else { u32::MAX }; self.sys.placed(a, got, p); }
                #[cfg(feature = "reference")] { let f = self.sys.files[h].as_mut().unwrap(); let p = f.f.stream_position().unwrap() as u32 - got as u32; let t = p + if f.name.to_ascii_uppercase().ends_with("NFL.EXE") { 0 } else if f.name.to_ascii_uppercase().ends_with("XNOR.INT") { 0x1000000 } else { 0x2000000 }; crate::interp::cov().load(a, got, t); } if a & 0xe0000 == 0xa0000 { for i in 0..got { self.q8(a + i, b[i]); } } else { self.mem[a..a + got].copy_from_slice(&b[..got]); } self.sw(AX, got as u16); self.cf = false; }
            0x40 => { let h = self.w(BX) as usize; let n = self.w(CX) as usize; let a = self.lin(DS, dx); let b = self.mem[a..a + n].to_vec();
                if h < 5 { for &c in &b { self.sys.out.push(c); self.tty(c, 7); } self.sw(AX, n as u16); self.cf = false; return; }
                match self.sys.files.get_mut(h) { Some(Some(f)) => { let ok = if n == 0 { f.f.stream_position().and_then(|p| f.f.set_len(p)).is_ok() } else { f.f.write_all(&b).is_ok() }; if ok { self.sw(AX, n as u16); self.cf = false; } else { self.err(5) } } _ => self.err(6) } }
            0x42 => { let h = self.w(BX) as usize; let o = ((self.w(CX) as u32) << 16 | dx as u32) as i32 as i64; match self.sys.files.get_mut(h) { Some(Some(f)) => { let r = f.f.seek(match al { 0 => SeekFrom::Start(o as u32 as u64), 1 => SeekFrom::Current(o), _ => SeekFrom::End(o) }); match r { Ok(p) => { self.sw(AX, p as u16); self.sw(DX, (p >> 16) as u16); self.cf = false; } Err(_) => self.err(25) } } _ => self.err(6) } }
            0x41 => { let n = self.cstr(DS, dx); match self.sys.find_path(&n) { Some(p) if p.is_file() && std::fs::remove_file(&p).is_ok() => self.cf = false, _ => self.err(2) } }
            0x43 => { let n = self.cstr(DS, dx); match self.sys.find_path(&n) { Some(p) if p.exists() => { self.sw(CX, 0x20); self.cf = false; } _ => self.err(2) } }
            0x56 => { let a = self.cstr(DS, dx); let b = self.cstr(ES, self.w(DI)); match (self.sys.find_path(&a), self.sys.find_path(&b)) { (Some(a), Some(b)) if a.exists() && !b.exists() && std::fs::rename(&a, &b).is_ok() => self.cf = false, _ => self.err(2) } }
            0x57 => { self.sw(CX, 0); self.sw(DX, 0x21); self.cf = false; }
            0x48 => { self.merge(); match self.alloc(self.w(BX)) { Ok(s) => { self.sw(AX, s); self.cf = false; } Err(m) => { self.sw(BX, m); self.err(8); } } self.headers(); }
            0x49 => { let s = self.s[ES]; if let Some(b) = self.sys.blocks.iter_mut().find(|b| b.seg == s) { b.used = false; self.cf = false; } else { self.err(9) } self.merge2(); self.headers(); }
            0x4a => { let s = self.s[ES]; match self.resize(s, self.w(BX)) { Ok(()) => self.cf = false, Err(m) => { self.sw(BX, m); self.err(8); } } self.headers(); }
            0x4c | 0x00 => std::panic::panic_any(Exit(al)),
            0x4e | 0x4f => { if ah == 0x4e { let n = self.cstr(DS, dx); let n = n.replace('\\', "/"); let (d, pat) = match n.rsplit_once('/') { Some((d, p)) => (d.to_string(), p.to_string()), None => (String::new(), n.clone()) }; let dir = self.sys.find_path(&d).unwrap_or(self.sys.root.clone()); let mut l: Vec<PathBuf> = std::fs::read_dir(dir).map(|r| r.filter_map(|e| e.ok()).map(|e| e.path()).filter(|p| p.is_file() && wild(&pat.to_ascii_uppercase(), &p.file_name().unwrap().to_string_lossy().to_ascii_uppercase())).collect()).unwrap_or_default(); l.sort(); l.reverse(); self.sys.find = l; }
                match self.sys.find.pop() { Some(p) => { let (s, o) = self.sys.dta; let a = ((s as usize) << 4) + o as usize; let len = p.metadata().map(|m| m.len()).unwrap_or(0) as u32; self.mem[a + 21] = 0x20; self.q32(a + 26, len); let n = p.file_name().unwrap().to_string_lossy().to_ascii_uppercase(); for i in 0..13 { self.mem[a + 30 + i] = *n.as_bytes().get(i).unwrap_or(&0); } self.cf = false; self.sw(AX, 0); } None => self.err(18) } }
            0x58 => { match al { 0 => { let s = self.sys.strat; self.sw(AX, s); } 1 => self.sys.strat = self.w(BX), 2 => self.sb(0, 0), _ => {} } self.cf = false; }
            0x62 | 0x51 => { let p = self.sys.psp; self.sw(BX, p); } 0x37 => self.sb(2, b'/'),
            0x29 => { self.sb(0, 0); }
            _ => { let s = format!("int21 ax={:04x}", self.w(AX)); self.sys.note(s); self.err(1); }
        }
    }
    fn merge2(&mut self) { self.merge() }
    /// Block headers as the operating system keeps them in memory (the intro looks at its own).
    fn headers(&mut self) { let n = self.sys.blocks.len(); for i in 0..n { let (sg, sz, u) = { let b = &self.sys.blocks[i]; (b.seg, b.size, b.used) }; let a = (sg as usize - 1) << 4; self.mem[a] = if i + 1 == n { b'Z' } else { b'M' }; let o = if u { self.sys.psp } else { 0 }; self.q16(a + 1, o); self.q16(a + 3, sz); } }

    // keyboard: the PC's own 16-place queue at 40:1e
    pub fn key_ready(&mut self) -> bool { self.p16(0x41a) != self.p16(0x41c) }
    pub fn key(&mut self, take: bool) -> Option<(u8, u8)> { if !self.key_ready() { return None; } let h = self.p16(0x41a) as usize; let v = self.p16(0x400 + h); if take { let n = if h + 2 >= 0x3e { 0x1e } else { h + 2 }; self.q16(0x41a, n as u16); } Some((v as u8, (v >> 8) as u8)) }
    fn put_key(&mut self, a: u8, s: u8) -> bool { let t = self.p16(0x41c) as usize; let n = if t + 2 >= 0x3e { 0x1e } else { t + 2 }; if n as u16 == self.p16(0x41a) { return false; } self.q16(0x400 + t, a as u16 | (s as u16) << 8); self.q16(0x41c, n as u16); true }
    pub fn wait_key(&mut self) -> (u8, u8) { loop { if let Some(k) = self.key(true) { return k; } self.idle(); } }
    /// nothing to do until the next clock event
    pub fn idle(&mut self) { if self.sys.real { self.sys.port.waiting.store(true, std::sync::atomic::Ordering::Relaxed); } self.clk = self.clk.max(self.due); self.service(); }
    pub fn int16(&mut self) {
        match self.b(4) & 0xef { 0 => { let (a, s) = self.wait_key(); /* a letter without a character came with Alt, which stays down a little */ self.sys.hold = if a == 0 && (0x10..=0x32).contains(&s) { self.clk + self.sys.ips / 5 } else { 0 }; self.sw(AX, a as u16 | (s as u16) << 8); }
            1 => { self.clk += self.sys.ips / 200_000; match self.key(false) { Some((a, s)) => { self.sw(AX, a as u16 | (s as u16) << 8); self.zf = false; } None => { self.zf = true; if self.clk >= self.due { self.service(); } } } }
            2 => { let f = self.mem[0x417] | if self.clk < self.sys.hold { 8 } else { 0 }; self.sb(0, f); } 3 => {} 5 => { let (c, s) = (self.b(1), self.b(5)); let ok = self.put_key(c, s); self.sb(0, !ok as u8); } _ => { let s = format!("int16 ax={:04x}", self.w(AX)); self.sys.note(s); } }
    }
    /// services answered natively instead of by a BIOS or DOS
    pub fn native(&mut self, n: u8) {
        match n { 0x10 => self.int10(), 0x16 => self.int16(), 0x21 => self.int21(), 0x11 => { let v = self.p16(0x410); self.sw(AX, v); } 0x12 => self.sw(AX, 640),
            0x1a => match self.b(4) { 0 => { let t = self.p32(0x46c); self.sw(DX, t as u16); self.sw(CX, (t >> 16) as u16); self.sb(0, 0); } 1 => { let v = self.w(DX) as u32 | (self.w(CX) as u32) << 16; self.q32(0x46c, v); } _ => self.cf = true },
            8 => { let t = self.p32(0x46c) + 1; self.q32(0x46c, if t >= 0x1800b0 { 0 } else { t }); self.sys.irq = true; self.int(0x1c); }
            0x20 => std::panic::panic_any(Exit(0)), 0x1c | 0x23 | 0x24 | 0x1b | 9 | 0x2a | 0x28 | 0x29 => {} 0x2f => self.sb(0, 0), 0x33 => self.sw(AX, 0), 0x15 => { self.cf = true; self.sb(4, 0x86); }
            _ => { let s = format!("int {:02x} ax={:04x} from {:04x}:{:04x}", n, self.w(AX), self.s[CS], self.ip); self.sys.note(s); } }
    }
    pub fn inb(&mut self, p: u16) -> u8 {
        self.clk += self.sys.ips / 1_000_000;
        match p { 0x3da | 0x3ba => { self.sys.v.aflip = false; let line = self.clk as f64 / self.sys.ips as f64 * 31468.75; let l = line as u64 % 449; let x = line.fract(); (if l >= 412 && l < 414 { 8 } else { 0 }) | (if l >= 400 || x > 0.8 { 1 } else { 0 }) }
            0x3b0..=0x3df => self.sys.v.inp(p),
            0x40 => { let r = (self.clk as f64 / self.sys.ips as f64 * 1193182.0) as u64; let c = self.sys.pit as u64; let v = (c - 1 - r % c) as u16; match self.sys.pit_lo.take() { None => { self.sys.pit_lo = Some((v >> 8) as u8); v as u8 } Some(h) => h } }
            0x42 => { let r = (self.clk as f64 / self.sys.ips as f64 * 1193182.0) as u64; let c = self.sys.ch2 as u64; (c - 1 - r % c) as u8 }
            0x61 => { let t = (self.clk as f64 / self.sys.ips as f64 * 66_000.0) as u64; self.sys.p61 | ((t & 1) << 4) as u8 } 0x60 => 0, 0x64 => 0x14, 0x20 | 0x21 => 0, 0x201 => 0xff,
            _ => { self.sys.note(format!("in {:03x}", p)); 255 } }
    }
    pub fn inw(&mut self, p: u16) -> u16 { self.inb(p) as u16 | (self.inb(p + 1) as u16) << 8 }
    fn tone(&mut self) { let f = if self.sys.p61 & 3 == 3 { 1193182.0 / self.sys.ch2 as f32 } else { 0.0 }; let us = (self.clk as f64 / self.sys.ips as f64 * 1e6) as u64; let mut t = self.sys.port.tone.lock().unwrap(); if t.back().map(|x| x.1) != Some(f) { t.push_back((us, f)); if t.len() > 4096 { t.pop_front(); } } }
    pub fn outb(&mut self, p: u16, v: u8) {
        self.clk += self.sys.ips / 1_000_000;
        match p { 0x3b0..=0x3df => { self.sys.v.out(p, v); self.sys.dirty = true; }
            0x42 => match self.sys.ch2_lo.take() { None => self.sys.ch2_lo = Some(v), Some(l) => { let n = l as u32 | (v as u32) << 8; self.sys.ch2 = if n == 0 { 65536 } else { n }; self.tone(); } },
            0x43 => { self.sys.pit_lo = None; self.sys.ch2_lo = None; } 0x40 => match self.sys.pit_lo.take() { None => self.sys.pit_lo = Some(v), Some(l) => { let n = l as u32 | (v as u32) << 8; self.sys.pit = if n == 0 { 65536 } else { n }; } },
            0x61 => { self.sys.p61 = v & 0xf; self.tone(); } 0x20 | 0x21 | 0x80 => {} _ => self.sys.note(format!("out {:03x},{:02x}", p, v)) }
    }
    pub fn outw(&mut self, p: u16, v: u16) { self.outb(p, v as u8); self.outb(p + 1, (v >> 8) as u8); }

    /// A line per event with the state, to compare two runs.
    fn note_state(&mut self) { if self.sys.log.is_none() { return; } let mut h = 0xcbf29ce484222325u64; let (_, n) = self.sys.log.as_ref().unwrap(); let full = n % 32 == 0;
        if full { for c in self.mem[..0xa0000].chunks_exact(8) { h = (h ^ u64::from_le_bytes(c.try_into().unwrap())).wrapping_mul(0x100000001b3).rotate_left(5); } }
        let l = format!("{} {:04x}:{:04x} {:x?} {:x?} {:x}\n", self.clk, self.s[CS], self.ip, self.r, self.s, if full { h } else { 0 }); let g = self.sys.log.as_mut().unwrap(); g.1 += 1; g.0.write_all(l.as_bytes()).unwrap(); }
    /// Called whenever the game's own clock passes the next event: keys, timer tick, picture, pace.
    pub fn service(&mut self) {
        self.note_state();
        if self.clk >= self.sys.stop_at { std::panic::panic_any(Exit(254)); }
        let ips = self.sys.ips;
        if self.sys.real {
            if self.sys.port.stop.load(std::sync::atomic::Ordering::Relaxed) { std::panic::panic_any(Exit(255)); }
            while self.sys.port.rest.load(std::sync::atomic::Ordering::Relaxed) { std::thread::sleep(std::time::Duration::from_millis(15)); if self.sys.port.stop.load(std::sync::atomic::Ordering::Relaxed) { std::panic::panic_any(Exit(255)); } }
            self.sys.port.now.store((self.clk as f64 / ips as f64 * 1e6) as u64, std::sync::atomic::Ordering::Relaxed);
            let quick = self.sys.port.haste.load(std::sync::atomic::Ordering::Relaxed); if quick != self.sys.quick { self.sys.quick = quick; self.sys.t0 = None; self.sys.clk0 = self.clk } let t0 = *self.sys.t0.get_or_insert_with(|| { std::time::Instant::now() }); let want = (self.clk - self.sys.clk0) as f64 / ips as f64 / (self.sys.pace * if quick { 12. } else { 1. }); let have = t0.elapsed().as_secs_f64();
            if want > have + 0.002 { std::thread::sleep(std::time::Duration::from_secs_f64((want - have).min(0.05))); } else if have > want + 0.25 { self.sys.t0 = Some(std::time::Instant::now()); self.sys.clk0 = self.clk; }
            let f = self.sys.port.mods.load(std::sync::atomic::Ordering::Relaxed); self.mem[0x417] = self.mem[0x417] & 0xf0 | f & 15;
        }
        // a tap that was meant for the page before must not skip the play that begins now
        if self.sys.real { let film = self.sys.v.mode != 3; if film && !self.sys.film.1 { self.sys.film.0 = self.clk + 3 * ips / 2; let t = self.p16(0x41c); self.q16(0x41a, t) } self.sys.film.1 = film; if film && self.clk < self.sys.film.0 { self.sys.port.keys.lock().unwrap().retain(|k| k.1 == 1) } }
        loop { let k = self.sys.port.keys.lock().unwrap().front().copied(); match k { Some((a, s)) => { if !self.put_key(a, s) { break; } self.sys.port.keys.lock().unwrap().pop_front(); } None => break } }
        while let Some(&(t, a, s)) = self.sys.script.front() { if t > self.clk || !self.put_key(a, s) { break; } self.sys.script.pop_front(); }
        if self.clk >= self.sys.next_frame {
            if let Some((f, last)) = self.sys.texts.as_mut() { if matches!(self.sys.v.mode, 3) && self.clk % (ips / 4) < ips / 60 { let t = self.mem[0xb8000..0xb8000 + 4000].to_vec(); if t != *last { f.write_all(&t).unwrap(); *last = t; } } }
            #[cfg(feature = "watch")] { use std::io::Write as _; static OUT: std::sync::OnceLock<Option<Mutex<File>>> = std::sync::OnceLock::new(); if let Some(f) = OUT.get_or_init(|| std::env::var("LIVE").ok().map(|n| Mutex::new(File::create(n).unwrap()))) { if self.clk % (ips / 20) < ips / 60 { let mut o = vec![self.sys.v.mode as u8, 0, 0, 0]; o.extend((self.clk as f32 / ips as f32).to_le_bytes()); o.extend(&self.mem[0x25860 + 0xa492..0x25860 + 0xa492 + 138]); o.extend(&self.mem[0x25860 + 0x8740..0x25860 + 0x87c0]); o.extend(&self.mem[0x2c341..0x2c441]); o.extend(&self.mem[0x2dc1b..0x2dc2f]); o.extend(&self.mem[0xb8000..0xb8000 + 4000]); o.resize(4608, 0); f.lock().unwrap().write_all(&o).unwrap(); } } }
            self.sys.next_frame = self.clk + ips / 60;
            let blink = (self.clk * 4 / ips) & 1 == 0; let mut f = self.sys.port.frame.lock().unwrap();
            if self.sys.real { if self.sys.dark { f.n += 1 } else { self.sys.v.render(&self.mem, blink, &mut f) } self.sys.dirty = false; f.text = self.sys.v.mode == 3; if f.text { f.chars.clear(); f.chars.extend_from_slice(&self.mem[0xb8000..0xb8000 + 4000]); } f.coach = [self.mem[0x2dc2b], self.mem[0x2dc5c], self.mem[0x2c121]]; f.live.take(&self.mem); }
            else if self.sys.shots.first().map_or(false, |s| self.clk >= s.0) { self.sys.v.render(&self.mem, true, &mut f); let (_, n) = self.sys.shots.remove(0); let mut o = format!("P6 {} {} 255\n", f.w, f.h).into_bytes(); for p in &f.px { o.extend([(p >> 16) as u8, (p >> 8) as u8, *p as u8]); } std::fs::write(n, o).ok(); }
        }
        let per = (ips as f64 * self.sys.pit as f64 / 1193182.0) as u64;
        if self.clk >= self.sys.next_tick && self.iflag && !self.sys.irq { self.sys.next_tick = if self.sys.next_tick + 8 * per < self.clk { self.clk + per } else { self.sys.next_tick + per }; self.due = self.sys.next_tick.min(self.sys.next_frame); let e = (self.r, self.s, self.ip); self.sys.irq = true; self.int(8); self.sys.irq = false; debug_assert!(e.1 == self.s); self.ip = e.2; let _ = e.0; }
        self.due = self.sys.next_tick.max(if self.iflag { 0 } else { self.clk + per / 8 }).min(self.sys.next_frame); if let Some(s) = self.sys.script.front() { self.due = self.due.min(s.0.max(self.clk + 1)); }
        if self.due <= self.clk { self.due = self.clk + per / 64 + 1; }
        if self.clk < self.sys.fine.1 { self.due = self.due.min(self.sys.fine.0.max(self.clk + 1)); }
    }
}
fn wild(p: &str, n: &str) -> bool { let s = |x: &str| -> (String, String) { match x.rsplit_once('.') { Some((a, b)) => (a.into(), b.into()), None => (x.into(), String::new()) } }; let (pa, pb) = s(p); let (na, nb) = s(n); let one = |p: &str, n: &str| { let (p, n): (Vec<char>, Vec<char>) = (p.chars().collect(), n.chars().collect()); let mut i = 0; loop { match p.get(i) { Some('*') => return true, Some('?') => {} Some(c) => if n.get(i) != Some(c) { return false; }, None => return n.len() <= i } i += 1; } }; one(&pa, &na) && one(&pb, &nb) }
