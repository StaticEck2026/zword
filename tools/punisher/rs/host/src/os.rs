//! The parts of Windows the game asks for.
use crate::*;
use std::time::Instant;
pub struct Import { pub name: String, pub args: u8, pub run: fn(&mut X) -> u32 }
pub struct Timer { id: u32, every: u64, next: u64, f: u32, user: u32, again: bool }
pub struct Mmio { pub data: std::borrow::Cow<'static, [u8]>, pub pos: usize, pub buf: u32, pub blen: u32, pub start: usize }
pub struct Os {
    start: Instant, fast: Option<Instant>, pub fake: u64, pub error: u32, pub keys: BTreeMapS, pub reg: HashMap<u32, String>, tls: Vec<Option<u32>>, pub timers: Vec<Timer>, next: u32,
    pub proc_: u32, pub queue: std::collections::VecDeque<(u32, u32, u32)>, cmd: u32, env: u32, pub mmio: HashMap<u32, Mmio>, pub acm: HashMap<u32, sound::Acm>,
}
pub type BTreeMapS = std::collections::BTreeMap<String, (u32, Vec<u8>)>;
pub const HWND: u32 = 0x1234;
impl Os {
    pub fn new() -> Os {
        let mut keys = BTreeMapS::new(); let s = |t: &str| (1, [t.as_bytes(), b"\0"].concat());
        for r in ["HKLM", "HKCU"] { let k = format!("{r}\\SOFTWARE\\THQ\\THE PUNISHER\\"); keys.insert(k.clone() + "INSTALL_ROOT", s("C:\\PUN\\")); keys.insert(k.clone() + "VERSION", (4, 0x0100_0000u32.to_le_bytes().to_vec())); keys.insert(k + "DISPLAYVERSION", s("1.00.0000")); }
        Os { start: Instant::now(), fast: None, fake: 0, error: 0, keys, reg: HashMap::new(), tls: vec![], timers: vec![], next: 0x100, proc_: 0, queue: Default::default(), cmd: 0, env: 0, mmio: HashMap::new(), acm: HashMap::new() }
    }
    /// the clock runs three times as fast from now on, or as usual again
    pub fn haste(&mut self, on: bool) { if let Some(t) = self.fast.take() { if let Some(s) = self.start.checked_sub(t.elapsed() * 2) { self.start = s } } if on { self.fast = Some(std::time::Instant::now()) } }
    /// time the app was away does not count
    pub fn rest(&mut self, d: std::time::Duration) { if d.as_millis() > 200 { self.start += d } }
    pub fn micro(&mut self) -> u64 { if w().cfg.fixed_clock { self.fake += 5; self.fake } else { (self.start.elapsed() + self.fast.map_or(std::time::Duration::ZERO, |t| t.elapsed() * 2)).as_micros() as u64 } }
    pub fn id(&mut self) -> u32 { self.next += 4; self.next }
    pub fn settings(&mut self) { if let Some(v) = std::fs::read(w().files.saves_dir().join("registry.txt")).ok() { for l in String::from_utf8_lossy(&v).lines() { let p: Vec<&str> = l.split('\t').collect(); if p.len() == 3 { let b = (0..p[2].len() / 2).filter_map(|k| u8::from_str_radix(&p[2][2 * k..2 * k + 2], 16).ok()).collect(); self.keys.insert(p[0].into(), (p[1].parse().unwrap_or(1), b)); } } } }
    fn keep(&self) { let t: String = self.keys.iter().map(|(k, (t, v))| format!("{k}\t{t}\t{}\n", v.iter().map(|b| format!("{b:02x}")).collect::<String>())).collect(); let _ = std::fs::write(w().files.saves_dir().join("registry.txt"), t); }
}
/// the clock ticks the game asked for; called only where it cannot surprise it
pub fn tick(x: &mut X) {
    if w().busy { return } let now = w().os.micro(); let mut k = 0;
    while k < w().os.timers.len() { let t = &mut w().os.timers[k]; if now >= t.next { let (id, f, u, again) = (t.id, t.f, t.user, t.again); if again { t.next = (t.next + t.every).max(now.saturating_sub(100_000)) } w().busy = true; unsafe { guest(x.c, x.m, f, &[id, 0, u, 0, 0], true); } w().busy = false; if !again { w().os.timers.retain(|t| t.id != id); continue } if w().os.timers.get(k).is_some_and(|t| t.id == id && now >= t.next) { continue } } k += 1 }
}
fn send(x: &mut X, msg: u32, wp: u32, lp: u32) -> u32 { let p = w().os.proc_; if p == 0 { return 0 } unsafe { guest(x.c, x.m, p, &[HWND, msg, wp, lp], true) } }
fn date(us: u64) -> [u16; 8] { let s = us / 1_000_000; let d = s / 86400; let z = d as i64 + 719468; let era = z / 146097; let doe = z % 146097; let yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365; let doy = doe - (365 * yoe + yoe / 4 - yoe / 100); let mp = (5 * doy + 2) / 153; let day = doy - (153 * mp + 2) / 5 + 1; let mo = if mp < 10 { mp + 3 } else { mp - 9 }; let y = yoe + era * 400 + (mo <= 2) as i64; [y as u16, mo as u16, ((d + 4) % 7) as u16, day as u16, (s / 3600 % 24) as u16, (s / 60 % 60) as u16, (s % 60) as u16, (us / 1000 % 1000) as u16] }
fn today() -> u64 { if w().cfg.fixed_clock { 1_110_000_000_000_000 + w().os.micro() } else { std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_micros() as u64).unwrap_or(0) } }
fn root(h: u32) -> String { match h { 0x8000_0001 => "HKCU".into(), 0x8000_0002 => "HKLM".into(), h => w().os.reg.get(&h).cloned().unwrap_or_default() } }
fn wide(x: &X, a: u32, n: i32) -> Vec<u16> { let mut v = vec![]; let mut k = 0; loop { if n >= 0 && k >= n { break } let c = unsafe { l16(x.m, a + 2 * k as u32) }; v.push(c); if n < 0 && c == 0 { break } k += 1 } v }
fn narrow(x: &X, a: u32, n: i32) -> Vec<u8> { let mut v = vec![]; let mut k = 0; loop { if n >= 0 && k >= n { break } let c = unsafe { l8(x.m, a + k as u32) }; v.push(c); if n < 0 && c == 0 { break } k += 1 } v }
fn error(e: u32) { w().os.error = e }
fn compare(a: Vec<u16>, b: Vec<u16>, how: u32) -> u32 { let up = |v: Vec<u16>| -> Vec<u16> { v.into_iter().take_while(|&c| c != 0).map(|c| if how & 1 != 0 && (97..123).contains(&c) { c - 32 } else { c }).collect() }; match up(a).cmp(&up(b)) { std::cmp::Ordering::Less => 1, std::cmp::Ordering::Equal => 2, _ => 3 } }
fn kinds(c: u16) -> u16 { let c = c as u8 as char; let mut t = 0; if c.is_ascii_uppercase() { t |= 1 } if c.is_ascii_lowercase() { t |= 2 } if c.is_ascii_digit() { t |= 4 } if c == ' ' || ('\t'..='\r').contains(&c) { t |= 8 } if c.is_ascii_punctuation() { t |= 16 } if c.is_ascii_control() { t |= 32 } if c == ' ' || c == '\t' { t |= 64 } if c.is_ascii_hexdigit() { t |= 128 } if c.is_ascii_alphabetic() { t |= 256 } t }
fn found(x: &mut X, h: u32, d: u32) -> bool { let Some(l) = w().files.finds.get_mut(&h) else { return false }; let Some((n, s, dir)) = l.pop() else { error(18); return false }; let b = x.bytes(d, 320); b.fill(0); b[0] = if dir { 0x10 } else { 0x80 }; for k in [4, 12, 20] { b[k..k + 8].copy_from_slice(&(127_500_000_000_000_000u64).to_le_bytes()) } b[32..36].copy_from_slice(&(s as u32).to_le_bytes()); let n = n.as_bytes(); b[44..44 + n.len()].copy_from_slice(n); true }

macro_rules! table { ($($n:literal $a:literal $f:expr;)*) => { const TABLE: &[(&str, u8, fn(&mut X) -> u32)] = &[$(($n, $a, $f)),*]; } }
table! {
"IsBadCodePtr" 1 |x| (x.a(0) < 0x10000) as u32;
"IsBadReadPtr" 2 |x| (x.a(0) < 0x10000) as u32;
"IsBadWritePtr" 2 |x| (x.a(0) < 0x10000) as u32;
"SetUnhandledExceptionFilter" 1 |_| 0;
"UnhandledExceptionFilter" 1 |_| 1;
"GetTimeZoneInformation" 1 |x| { x.bytes(x.a(0), 172).fill(0); 0 };
"GetEnvironmentStringsW" 0 |_| 0;
"FreeEnvironmentStringsW" 1 |_| 1;
"GetEnvironmentStrings" 0 |_| { let o = &mut w().os; if o.env == 0 { o.env = w().heap.get(64, true) } o.env };
"FreeEnvironmentStringsA" 1 |_| 1;
"SetEnvironmentVariableA" 2 |_| 1;
"CreateDirectoryA" 2 |x| { let e = w().files.make(&x.text(0)); error(e); (e == 0) as u32 };
"DeleteFileA" 1 |x| { let r = w().files.remove(&x.text(0)); if !r { error(2) } r as u32 };
"SetFileAttributesA" 2 |_| 1;
"GetFileAttributesA" 1 |x| { let r = w().files.kind(&x.text(0)); if r == u32::MAX { error(2) } r };
"InterlockedExchange" 2 |x| { let o = x.r(x.a(0)); x.p(x.a(0), x.a(1)); o };
"GetModuleHandleA" 1 |x| { if x.a(0) == 0 { IMAGE } else { let t = x.text(0).to_uppercase(); say!("module {t}"); if t.contains("KERNEL32") { 0x7700_0000 } else { 0 } } };
"LoadLibraryA" 1 |x| { if x.text(0).eq_ignore_ascii_case("msacm32.dll") { return 0x0ac0_0000 } once(format!("library {}", x.text(0))); 0 };
"FreeLibrary" 1 |_| 1;
"GetProcAddress" 2 |x| { say!("wants {}", x.text(1)); 0 };
"Sleep" 1 |x| { let ms = x.a(0); if w().cfg.fixed_clock { w().os.fake += ms as u64 * 1000 + 100 } else { std::thread::sleep(std::time::Duration::from_micros(if ms == 0 { 50 } else { ms as u64 * if w().os.fast.is_some() { 333 } else { 1000 } })) } tick(x); 0 };
"CloseHandle" 1 |x| { w().files.open.remove(&x.a(0)); 1 };
"GetLastError" 0 |_| w().os.error;
"SetLastError" 1 |x| { error(x.a(0)); 0 };
"CreateMutexA" 3 |_| { error(0); w().os.id() };
"InitializeCriticalSection" 1 |x| { x.bytes(x.a(0), 24).fill(0); 0 };
"DeleteCriticalSection" 1 |_| 0;
"EnterCriticalSection" 1 |_| 0;
"LeaveCriticalSection" 1 |_| 0;
"QueryPerformanceCounter" 1 |x| { let t = w().os.micro(); unsafe { s64(x.m, x.a(0), t) } 1 };
"QueryPerformanceFrequency" 1 |x| { unsafe { s64(x.m, x.a(0), 1_000_000) } 1 };
"GetVersionExA" 1 |x| { let a = x.a(0); for (k, v) in [(4, 5), (8, 1), (12, 2600), (16, 2)] { x.p(a + k, v) } x.bytes(a + 20, 128).fill(0); 1 };
"lstrcpyA" 2 |x| { let v = narrow(x, x.a(1), -1); x.bytes(x.a(0), v.len() as u32).copy_from_slice(&v); x.a(0) };
"OutputDebugStringA" 1 |x| { eprint!("[{}] says: {}\n", w().frame, x.text(0).trim_end()); 0 };
"VirtualQuery" 3 |x| { let (a, b) = (x.a(0), x.a(1)); let (s, n, p) = if (STACK.0..STACK.0 + STACK.1).contains(&a) { (STACK.0, STACK.1, 4) } else if a >= IMAGE && a < IMAGE + 0x1200000 { (IMAGE, 0x1200000, 0x40) } else { (a & !0xffff, 0x10000, 4) }; for (k, v) in [(0, a & !0xfff), (4, s), (8, p), (12, s + n - (a & !0xfff)), (16, 0x1000), (20, p), (24, 0x20000)] { x.p(b + k, v) } 28 };
"VirtualProtect" 4 |x| { x.p(x.a(3), 4); 1 };
"VirtualAlloc" 4 |x| { if x.a(0) != 0 { return x.a(0) } let r = w().heap.pages(x.a(1)); say!("pages {:x} → {r:x}", x.a(1)); r };
"VirtualFree" 3 |x| { if x.a(2) & 0x8000 != 0 { w().heap.put(x.a(0)); } 1 };
"HeapCreate" 3 |_| 0x7000_0010;
"HeapDestroy" 1 |_| 1;
"HeapAlloc" 3 |x| { let r = w().heap.get(x.a(2), x.a(1) & 8 != 0); if r == 0 { once(format!("no room for {:x}", x.a(2))) } r };
"HeapFree" 3 |x| w().heap.put(x.a(2)) as u32;
"HeapSize" 3 |x| w().heap.size.get(&x.a(2)).copied().unwrap_or(u32::MAX);
"HeapReAlloc" 4 |x| { if x.a(1) & 16 != 0 { let o = w().heap.size.get(&x.a(2)).copied().unwrap_or(0); return if x.a(3) <= (o + 15) & !15 { w().heap.size.insert(x.a(2), x.a(3)); x.a(2) } else { 0 } } w().heap.change(x.a(2), x.a(3), x.a(1) & 8 != 0) };
"GetCurrentProcess" 0 |_| u32::MAX;
"GetCurrentProcessId" 0 |_| 77;
"GetCurrentThreadId" 0 |_| 78;
"TerminateProcess" 2 |x| unsafe { fail(x.c, x.m, "the game ended itself") };
"ExitProcess" 1 |x| { eprintln!("the game ends ({}) in picture {}", x.a(0), w().frame); unsafe { if let Some(f) = ONFAIL { f("") } } std::process::exit(0) };
"RaiseException" 4 |x| unsafe { fail(x.c, x.m, &format!("exception {:x}", x.a(0))) };
"RtlUnwind" 4 |x| unsafe { fail(x.c, x.m, "unwinding") };
"WideCharToMultiByte" 8 |x| { let v: Vec<u8> = wide(x, x.a(2), x.a(3) as i32).iter().map(|&c| if c < 256 { c as u8 } else { b'?' }).collect(); if x.a(5) == 0 { return v.len() as u32 } if v.len() as u32 > x.a(5) { error(122); return 0 } x.bytes(x.a(4), v.len() as u32).copy_from_slice(&v); v.len() as u32 };
"MultiByteToWideChar" 6 |x| { let v = narrow(x, x.a(2), x.a(3) as i32); if x.a(5) == 0 { return v.len() as u32 } if v.len() as u32 > x.a(5) { error(122); return 0 } for (k, &b) in v.iter().enumerate() { unsafe { s16(x.m, x.a(4) + 2 * k as u32, b as u16) } } v.len() as u32 };
"GetACP" 0 |_| 1252;
"GetOEMCP" 0 |_| 437;
"GetCPInfo" 2 |x| { x.bytes(x.a(1), 20).fill(0); x.p(x.a(1), 1); unsafe { s8(x.m, x.a(1) + 4, b'?') } 1 };
"GetLocaleInfoA" 4 |x| { let t: &[u8] = match x.a(1) & 0xffff { 0x1004 => b"1252\0", 0xb => b"437\0", 0xe => b".\0", 0xf => b",\0", 0x1001 => b"English\0", 0x1002 => b"United States\0", 3 => b"ENU\0", _ => b"1\0" }; if x.a(3) != 0 { x.bytes(x.a(2), t.len() as u32).copy_from_slice(t) } t.len() as u32 };
"LCMapStringW" 6 |x| { let v = wide(x, x.a(2), x.a(3) as i32); if x.a(5) != 0 { for (k, &c) in v.iter().enumerate() { let c = if x.a(1) & 0x100 != 0 && (65..91).contains(&c) { c + 32 } else if x.a(1) & 0x200 != 0 && (97..123).contains(&c) { c - 32 } else { c }; unsafe { s16(x.m, x.a(4) + 2 * k as u32, c) } } } v.len() as u32 };
"LCMapStringA" 6 |x| { let v = narrow(x, x.a(2), x.a(3) as i32); if x.a(5) != 0 { for (k, &c) in v.iter().enumerate() { let c = if x.a(1) & 0x100 != 0 { c.to_ascii_lowercase() } else if x.a(1) & 0x200 != 0 { c.to_ascii_uppercase() } else { c }; unsafe { s8(x.m, x.a(4) + k as u32, c) } } } v.len() as u32 };
"GetStringTypeA" 5 |x| { let v = narrow(x, x.a(2), x.a(3) as i32); for (k, &c) in v.iter().enumerate() { unsafe { s16(x.m, x.a(4) + 2 * k as u32, if x.a(1) == 1 { kinds(c as u16) } else { 0 }) } } 1 };
"GetStringTypeW" 4 |x| { let v = wide(x, x.a(1), x.a(2) as i32); for (k, &c) in v.iter().enumerate() { unsafe { s16(x.m, x.a(3) + 2 * k as u32, if x.a(0) == 1 { kinds(c) } else { 0 }) } } 1 };
"CompareStringA" 6 |x| compare(narrow(x, x.a(2), x.a(3) as i32).iter().map(|&b| b as u16).collect(), narrow(x, x.a(4), x.a(5) as i32).iter().map(|&b| b as u16).collect(), x.a(1));
"CompareStringW" 6 |x| compare(wide(x, x.a(2), x.a(3) as i32), wide(x, x.a(4), x.a(5) as i32), x.a(1));
"CreateFileA" 7 |x| { let n = x.text(0); match w().files.open(&n, x.a(1) & 0x4000_0000 != 0, x.a(4)) { Ok(h) => { error(0); say!("file {n} → {h:x}"); h } Err(e) => { once(format!("no file {n} ({e})")); error(e); u32::MAX } } };
"FlushFileBuffers" 1 |_| 1;
"GetStdHandle" 1 |x| 0x10 + (x.a(0) & 3);
"SetStdHandle" 2 |_| 1;
"SetHandleCount" 1 |x| x.a(0);
"GetFileType" 1 |x| if x.a(0) < 0x20 { 2 } else { 1 };
"SetFilePointer" 4 |x| { let hi = if x.a(2) != 0 { (x.r(x.a(2)) as i64) << 32 | x.a(1) as i64 } else { x.a(1) as i32 as i64 }; match w().files.seek(x.a(0), hi, x.a(3)) { Some(p) => { if x.a(2) != 0 { x.p(x.a(2), (p >> 32) as u32) } error(0); p as u32 } None => { error(6); u32::MAX } } };
"SetEndOfFile" 1 |x| w().files.cut(x.a(0)) as u32;
"ReadFile" 5 |x| { let n = w().files.read(x.a(0), x.bytes(x.a(1), x.a(2))); if x.a(3) != 0 { x.p(x.a(3), n.unwrap_or(0)) } if x.a(4) != 0 { once("overlapped reading".into()) } n.is_some() as u32 };
"WriteFile" 5 |x| { let b = x.bytes(x.a(1), x.a(2)); if x.a(0) < 0x20 { eprint!("{}", String::from_utf8_lossy(b)); x.p(x.a(3), x.a(2)); return 1 } let r = w().files.write(x.a(0), b); if x.a(3) != 0 { x.p(x.a(3), if r { x.a(2) } else { 0 }) } r as u32 };
"FindFirstFileA" 2 |x| { let n = x.text(0); match w().files.find(&n) { Some(h) => { found(x, h, x.a(1)); h } None => { say!("nothing like {n}"); error(2); u32::MAX } } };
"FindNextFileA" 2 |x| found(x, x.a(0), x.a(1)) as u32;
"FindClose" 1 |x| { w().files.finds.remove(&x.a(0)); 1 };
"FileTimeToLocalFileTime" 2 |x| { let v = unsafe { l64(x.m, x.a(0)) }; unsafe { s64(x.m, x.a(1), v) } 1 };
"FileTimeToSystemTime" 2 |x| { let v = unsafe { l64(x.m, x.a(0)) } / 10; for (k, d) in date(v.saturating_sub(11_644_473_600_000_000)).iter().enumerate() { unsafe { s16(x.m, x.a(1) + 2 * k as u32, *d) } } 1 };
"GetLocalTime" 1 |x| { for (k, d) in date(today()).iter().enumerate() { unsafe { s16(x.m, x.a(0) + 2 * k as u32, *d) } } 0 };
"GetSystemTimeAsFileTime" 1 |x| { unsafe { s64(x.m, x.a(0), (today() + 11_644_473_600_000_000) * 10) } 0 };
"GetTickCount" 0 |x| { tick(x); (w().os.micro() / 1000) as u32 + 100_000 };
"timeGetTime" 0 |x| { tick(x); (w().os.micro() / 1000) as u32 + 100_000 };
"timeBeginPeriod" 1 |_| 0;
"timeEndPeriod" 1 |_| 0;
"timeSetEvent" 5 |x| { let n = w().os.micro(); let id = w().os.id(); let e = x.a(0).max(1) as u64 * 1000; once(format!("timer of {} ms for {:x} kind {:x}", x.a(0), x.a(2), x.a(4))); w().os.timers.push(Timer { id, every: e, next: n + e, f: x.a(2), user: x.a(3), again: x.a(4) & 1 != 0 }); id };
"timeKillEvent" 1 |x| { let i = x.a(0); w().os.timers.retain(|t| t.id != i); 0 };
"TlsAlloc" 0 |_| { w().os.tls.push(None); w().os.tls.len() as u32 - 1 };
"TlsGetValue" 1 |x| { error(0); w().os.tls.get(x.a(0) as usize).copied().flatten().unwrap_or(0) };
"TlsSetValue" 2 |x| { let k = x.a(0) as usize; if k < w().os.tls.len() { w().os.tls[k] = Some(x.a(1)) } 1 };
"TlsFree" 1 |_| 1;
"GetModuleFileNameA" 3 |x| { let t = b"C:\\PUN\\PUN.EXE\0"; x.bytes(x.a(1), 15).copy_from_slice(t); 14 };
"GetSystemInfo" 1 |x| { let a = x.a(0); for (k, v) in [(0, 0), (4, 4096), (8, 0x10000), (12, 0x7ffe_ffff), (16, 1), (20, 1), (24, 586), (28, 0x10000), (32, 6)] { x.p(a + k, v) } 0 };
"GetCommandLineA" 0 |x| { let o = &mut w().os; if o.cmd == 0 { o.cmd = w().heap.get(64, true); x.bytes(o.cmd, 17).copy_from_slice(b"\"C:\\PUN\\PUN.EXE\"\0") } o.cmd };
"GetStartupInfoA" 1 |x| { x.bytes(x.a(0), 68).fill(0); x.p(x.a(0), 68); 0 };
"RegCreateKeyExA" 9 |x| { let k = format!("{}\\{}", root(x.a(0)), x.text(1).to_uppercase()); let h = w().os.id(); w().os.reg.insert(h, k); x.p(x.a(7), h); if x.a(8) != 0 { x.p(x.a(8), 2) } 0 };
"RegOpenKeyExA" 5 |x| { let k = format!("{}\\{}", root(x.a(0)), x.text(1).to_uppercase()); let p = k.clone() + "\\"; if !w().os.keys.keys().any(|q| q.starts_with(&p)) { say!("no key {k}"); return 2 } let h = w().os.id(); w().os.reg.insert(h, k); x.p(x.a(4), h); 0 };
"RegQueryValueExA" 6 |x| { let k = format!("{}\\{}", root(x.a(0)), x.text(1).to_uppercase());
    // the size of the picture is the app's business, not the game's
    if let Some(n) = k.strip_prefix("HKCU\\SOFTWARE\\THQ\\THE PUNISHER\\RESOLUTION ") { let v = match n { "WIDTH" => w().cfg.width, "HEIGHT" => w().cfg.height, _ => 32u32 }; w().os.keys.insert(k.clone(), (4, v.to_le_bytes().to_vec())); } let Some((t, v)) = w().os.keys.get(&k) else { once(format!("no setting {k}")); return 2 }; if x.a(3) != 0 { x.p(x.a(3), *t) } let n = if x.a(5) != 0 { x.r(x.a(5)) } else { 0 }; if x.a(5) != 0 { x.p(x.a(5), v.len() as u32) } if x.a(4) != 0 { if n < v.len() as u32 { return 234 } x.bytes(x.a(4), v.len() as u32).copy_from_slice(v) } 0 };
"RegSetValueExA" 6 |x| { let k = format!("{}\\{}", root(x.a(0)), x.text(1).to_uppercase()); let v = x.bytes(x.a(4), x.a(5)).to_vec(); w().os.keys.insert(k, (x.a(3), v)); w().os.keep(); 0 };
"RegCloseKey" 1 |x| { w().os.reg.remove(&x.a(0)); 0 };
"GetStockObject" 1 |_| 0x99;
"FindWindowA" 2 |_| 0;
"MessageBoxA" 4 |x| { eprintln!("[{}] MESSAGE {}: {}", w().frame, x.text(2), x.text(1)); 1 };
"DefWindowProcA" 4 |_| 0;
"SetForegroundWindow" 1 |_| 1;
"SetActiveWindow" 1 |_| HWND;
"GetMessageTime" 0 |_| (w().os.micro() / 1000) as u32 + 100_000;
"SetKeyboardState" 1 |_| 1;
"GetKeyboardState" 1 |x| { x.bytes(x.a(0), 256).fill(0); 1 };
"PostMessageA" 4 |x| { w().os.queue.push_back((x.a(1), x.a(2), x.a(3))); 1 };
"UnregisterClassA" 2 |_| 1;
"PeekMessageA" 5 |x| { tick(x); let q = &mut w().os.queue; let Some(&(m, a, b)) = q.front() else { return 0 }; if x.a(4) & 1 != 0 { q.pop_front(); } let p = x.a(0); for (k, v) in [(0, HWND), (4, m), (8, a), (12, b), (16, 0), (20, 0), (24, 0)] { x.p(p + k, v) } 1 };
"TranslateMessage" 1 |_| 1;
"DispatchMessageA" 1 |x| { let a = x.a(0); let (m, p, q) = (x.r(a + 4), x.r(a + 8), x.r(a + 12)); send(x, m, p, q) };
"LoadIconA" 2 |_| 0x55;
"RegisterClassExA" 1 |x| { w().os.proc_ = x.r(x.a(0) + 8); say!("window routine {:x}", w().os.proc_); 0xc001 };
"GetMonitorInfoA" 2 |x| { let (a, b, c) = (x.a(1), w().cfg.width, w().cfg.height); for (k, v) in [(4, 0), (8, 0), (12, b), (16, c), (20, 0), (24, 0), (28, b), (32, c), (36, 1)] { x.p(a + k, v) } 1 };
"GetSystemMetrics" 1 |x| match x.a(0) { 0 => w().cfg.width, 1 => w().cfg.height, _ => 0 };
"SystemParametersInfoA" 4 |_| 1;
"AdjustWindowRect" 3 |_| 1;
"CreateWindowExA" 12 |x| { say!("window {} {}×{}", x.text(2), x.a(6), x.a(7)); let l = w().heap.get(48, true); for (k, i) in [(0, 11), (4, 10), (16, 7), (20, 6), (24, 5), (28, 4), (32, 3)] { x.p(l + k, x.a(i)) } send(x, 0x81, 0, l); send(x, 1, 0, l); HWND };
"ShowCursor" 1 |_| 0;
"ClipCursor" 1 |_| 1;
"ShowWindow" 2 |x| { if x.a(1) != 0 { send(x, 0x1c, 1, 0); send(x, 6, 1, 0); send(x, 7, 0, 0); } 1 };
"CoInitialize" 1 |_| 0;
"CoUninitialize" 0 |_| 0;
"CoCreateInstance" 5 |x| com::create(x);
"Direct3DCreate8" 1 |x| com::new(x.m, iface::I_D3D8, 1);
"DirectInput8Create" 5 |x| { let o = com::new(x.m, iface::I_DINPUT8, 1); x.p(x.a(3), o); 0 };
"_BinkOpen@8" 2 |x| bink::open(x);
"_BinkNextFrame@4" 1 |x| bink::next(x);
"_BinkCopyToBufferRect@44" 11 |x| bink::copy(x);
"_BinkDoFrame@4" 1 |x| bink::frame(x);
"_BinkWait@4" 1 |x| bink::wait(x);
"_BinkClose@4" 1 |x| bink::close(x);
"_BinkSetVolume@12" 3 |_| 0;
"_BinkSetSoundSystem@8" 2 |_| 1;
"_BinkOpenDirectSound@4" 1 |_| 0;
"_BinkSetMemory@8" 2 |_| 0;
"_BinkSetSoundTrack@8" 2 |_| 0;
"mmioOpenA" 3 |x| sound::mm_open(x);
"mmioClose" 2 |x| { if let Some(o) = w().os.mmio.remove(&x.a(0)) { if o.blen == 0x4000 && o.buf != 0 { w().heap.put(o.buf); } } 0 };
"mmioSeek" 3 |x| sound::mm_seek(x);
"mmioRead" 3 |x| sound::mm_read(x);
"mmioDescend" 4 |x| sound::mm_descend(x);
"mmioAscend" 3 |x| sound::mm_ascend(x);
"mmioGetInfo" 3 |x| sound::mm_get(x);
"mmioSetInfo" 3 |x| sound::mm_set(x);
"mmioAdvance" 3 |x| sound::mm_advance(x);
"acmGetVersion" 0 |_| 0x0400_0000;
"acmMetrics" 3 |x| sound::acm_metrics(x);
"acmDriverEnum" 3 |x| sound::acm_enum(x);
"acmDriverDetailsA" 3 |x| sound::acm_details(x);
"acmDriverOpen" 3 |x| { x.p(x.a(0), 0x4242); 0 };
"acmDriverClose" 2 |_| 0;
"acmDriverPriority" 3 |_| 0;
"acmStreamOpen" 8 |x| sound::acm_open(x);
"acmStreamSize" 4 |x| sound::acm_size(x);
"acmStreamPrepareHeader" 3 |x| { let a = x.a(1); x.p(a + 4, x.r(a + 4) | 0x20000); 0 };
"acmStreamUnprepareHeader" 3 |x| { let a = x.a(1); x.p(a + 4, x.r(a + 4) & !0x20000); 0 };
"acmStreamConvert" 3 |x| sound::acm_convert(x);
"acmStreamClose" 2 |x| { w().os.acm.remove(&x.a(0)); 0 };
}
pub fn find(n: &str) -> Import { match TABLE.iter().find(|t| t.0 == n) { Some(&(_, args, run)) => Import { name: n.into(), args, run }, None => { eprintln!("not there: {n}"); Import { name: n.into(), args: 0, run: |x| unsafe { fail(x.c, x.m, "a missing function") } } } } }
/// a key goes down or up: the window gets told, as Windows would
pub fn key(k: u8, down: bool) {
    let rows: [(u8, &[u8]); 4] = [(2, b"1234567890"), (16, b"QWERTYUIOP"), (30, b"ASDFGHJKL"), (44, b"ZXCVBNM")]; let mut v = 0u32; for (s, t) in rows { if k >= s && ((k - s) as usize) < t.len() { v = t[(k - s) as usize] as u32 } }
    if v == 0 { v = match k { 1 => 27, 12 => 189, 13 => 187, 14 => 8, 15 => 9, 26 => 219, 27 => 221, 28 | 156 => 13, 29 | 157 => 17, 39 => 186, 40 => 222, 41 => 192, 42 => 16, 54 => 16, 51 => 188, 52 => 190, 53 => 191, 56 | 184 => 18, 57 => 32, 58 => 20, 59..=68 => 112 + k as u32 - 59, 87 => 122, 88 => 123, 200 => 38, 203 => 37, 205 => 39, 208 => 40, 199 => 36, 201 => 33, 207 => 35, 209 => 34, 210 => 45, 211 => 46, 71 => 103, 72 => 104, 73 => 105, 75 => 100, 76 => 101, 77 => 102, 79 => 97, 80 => 98, 81 => 99, 82 => 96, 74 => 109, 78 => 107, 55 => 106, _ => 0 } }
    let l = 1 | (k as u32 & 127) << 16 | (k as u32 >> 7) << 24; let q = &mut w().os.queue; q.push_back((if down { 0x100 } else { 0x101 }, v, if down { l } else { l | 3 << 30 }));
    let c = match v { 65..=90 => if w().input.keys[42] || w().input.keys[54] { v } else { v + 32 }, 48..=57 | 32 | 13 | 8 | 27 => v, _ => 0 }; if down && c != 0 && k < 128 { q.push_back((0x102, c, l)) }
}
