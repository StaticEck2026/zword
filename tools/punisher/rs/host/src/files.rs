//! The game's files straight from the disc image, and what it writes in a folder of the app.
use std::{collections::*, fs::*, io::*, os::unix::fs::FileExt, path::PathBuf};
pub enum Open { Disc { at: u64, size: u64, pos: u64 }, Save { file: File } }
pub struct Files { iso: File, map: Option<&'static [u8]>, pub disc: BTreeMap<String, (u64, u64)>, saves: PathBuf, pub open: HashMap<u32, Open>, next: u32, pub finds: HashMap<u32, Vec<(String, u64, bool)>> }
/// C:\PUN\Data\x → DATA/X
pub fn plain(p: &str) -> String {
    let p = p.replace('\\', "/").to_uppercase(); let p = p.strip_prefix("//?/").unwrap_or(&p).to_string(); let p = if p.as_bytes().get(1) == Some(&b':') { p[2..].to_string() } else { p };
    let mut v: Vec<&str> = vec![]; for s in p.split('/') { match s { "" | "." => {} ".." => { v.pop(); } s => v.push(s) } } if v.first() == Some(&"PUN") { v.remove(0); } v.join("/")
}
pub fn iso_files(f: &File) -> BTreeMap<String, (u64, u64)> {
    fn walk(f: &File, at: u64, n: usize, pre: &str, o: &mut BTreeMap<String, (u64, u64)>, deep: u32) {
        let mut d = vec![0; n]; if deep > 12 || f.read_exact_at(&mut d, at).is_err() { return } let mut i = 0;
        while i < n { let k = d[i] as usize; if k == 0 { i = (i / 2048 + 1) * 2048; continue } let e = &d[i..(i + k).min(n)]; i += k; if e.len() < 34 { break } let l = e[32] as usize; let name = &e[33..33 + l]; if name == [0] || name == [1] { continue }
            let u = |o: usize| u32::from_le_bytes(e[o..o + 4].try_into().unwrap()) as u64; let q = format!("{pre}{}", String::from_utf8_lossy(name).split(';').next().unwrap().trim_end_matches('.').to_uppercase());
            if e[25] & 2 != 0 { walk(f, u(2) * 2048, u(10) as usize, &(q + "/"), o, deep + 1) } else { o.insert(q, (u(2) * 2048, u(10))); } }
    }
    let mut o = BTreeMap::new(); let mut v = [0u8; 2048]; if f.read_exact_at(&mut v, 16 * 2048).is_err() || &v[1..6] != b"CD001" { return o }
    let u = |k: usize| u32::from_le_bytes(v[k..k + 4].try_into().unwrap()) as u64; walk(f, u(158) * 2048, u(166) as usize, "", &mut o, 0); o
}
/// the folder on the disc with the program in it, and the program itself
pub fn program(f: &File) -> Option<(String, Vec<u8>)> { let d = iso_files(f); let (k, &(a, n)) = d.iter().find(|(k, _)| k.ends_with("PUN.EXE"))?; let mut v = vec![0; n as usize]; f.read_exact_at(&mut v, a).ok()?; Some((k[..k.len() - 7].to_string(), v)) }
impl Files {
    pub fn new(iso: File, saves: PathBuf) -> Files { let all = iso_files(&iso); let root = all.keys().find(|k| k.ends_with("PUN.EXE")).map(|k| k[..k.len() - 7].to_string()).unwrap_or_default(); let disc = all.into_iter().filter_map(|(k, v)| k.strip_prefix(&root).map(|k| (k.to_string(), v))).collect(); let _ = create_dir_all(&saves); Files { iso, map: None, disc, saves, open: HashMap::new(), next: 0x100, finds: HashMap::new() } }
    pub fn saves_dir(&self) -> &PathBuf { &self.saves }
    fn save(&self, p: &str) -> PathBuf { self.saves.join(p) }
    /// a file of the disc without reading it in, where the system can show the image as memory
    pub fn view(&mut self, p: &str) -> Option<std::borrow::Cow<'static, [u8]>> {
        let &(a, n) = self.disc.get(p)?; if self.map.is_none() { use std::os::fd::AsRawFd; let len = self.iso.metadata().map(|m| m.len()).unwrap_or(0) as usize; let q = unsafe { libc::mmap(std::ptr::null_mut(), len.max(1), libc::PROT_READ, libc::MAP_SHARED, self.iso.as_raw_fd(), 0) }; self.map = Some(if q == libc::MAP_FAILED { &[] } else { unsafe { std::slice::from_raw_parts(q as *const u8, len) } }) }
        match self.map.unwrap().get(a as usize..(a + n) as usize) { Some(v) => Some(v.into()), None => self.whole(p).map(|v| v.into()) }
    }
    pub fn whole(&self, p: &str) -> Option<Vec<u8>> { let &(a, n) = self.disc.get(p)?; let mut v = vec![0; n as usize]; self.iso.read_exact_at(&mut v, a).ok()?; Some(v) }
    /// how: 1 new, 2 always new, 3 existing, 4 open or new, 5 cut to nothing. gives the handle or an error number
    pub fn open(&mut self, path: &str, write: bool, how: u32) -> std::result::Result<u32, u32> {
        let p = plain(path); let s = self.save(&p); let there = s.is_file(); let disc = self.disc.get(&p).copied();
        let o = if there || write || matches!(how, 1 | 2 | 5) {
            if how == 1 && there { return Err(80) } if matches!(how, 3 | 5) && !there { if let (Some((a, n)), 3) = (disc, how) { let mut v = vec![0; n as usize]; let _ = self.iso.read_exact_at(&mut v, a); if let Some(d) = s.parent() { let _ = create_dir_all(d); } let _ = write_(&s, &v); } else { return Err(2) } }
            if let Some(d) = s.parent() { if !d.is_dir() { return Err(3) } }
            match OpenOptions::new().read(true).write(true).create(how != 3 && how != 5).truncate(how == 2 || how == 5).open(&s) { Ok(file) => Open::Save { file }, Err(_) => return Err(5) }
        } else if let Some((at, size)) = disc { Open::Disc { at, size, pos: 0 } } else { return Err(if p.contains('/') && !self.folder(&p[..p.rfind('/').unwrap()]) { 3 } else { 2 }) };
        self.next += 4; self.open.insert(self.next, o); Ok(self.next)
    }
    pub fn folder(&self, p: &str) -> bool { p.is_empty() || self.save(p).is_dir() || { let q = format!("{p}/"); self.disc.range(q.clone()..).next().is_some_and(|(k, _)| k.starts_with(&q)) } }
    pub fn make(&mut self, p: &str) -> u32 { let p = plain(p); if self.folder(&p) { return 183 } match create_dir_all(self.save(&p)) { Ok(_) => 0, _ => 3 } }
    pub fn remove(&mut self, p: &str) -> bool { remove_file(self.save(&plain(p))).is_ok() }
    pub fn kind(&self, p: &str) -> u32 { let p = plain(p); if self.save(&p).is_file() || self.disc.contains_key(&p) { 0x80 } else if self.folder(&p) { 0x10 } else { u32::MAX } }
    pub fn read(&mut self, h: u32, b: &mut [u8]) -> Option<u32> { match self.open.get_mut(&h)? { Open::Disc { at, size, pos } => { let n = (b.len() as u64).min(size.saturating_sub(*pos)); self.iso.read_exact_at(&mut b[..n as usize], *at + *pos).ok()?; *pos += n; Some(n as u32) } Open::Save { file } => { let mut n = 0; while n < b.len() { match file.read(&mut b[n..]) { Ok(0) | Err(_) => break, Ok(k) => n += k } } Some(n as u32) } } }
    pub fn write(&mut self, h: u32, b: &[u8]) -> bool { match self.open.get_mut(&h) { Some(Open::Save { file }) => file.write_all(b).is_ok(), _ => false } }
    pub fn seek(&mut self, h: u32, to: i64, from: u32) -> Option<u64> { match self.open.get_mut(&h)? { Open::Disc { size, pos, .. } => { let b = match from { 0 => 0, 1 => *pos as i64, _ => *size as i64 }; if b + to < 0 { return None } *pos = (b + to) as u64; Some(*pos) } Open::Save { file } => file.seek(match from { 0 => SeekFrom::Start(to as u64), 1 => SeekFrom::Current(to), _ => SeekFrom::End(to) }).ok() } }
    pub fn cut(&mut self, h: u32) -> bool { match self.open.get_mut(&h) { Some(Open::Save { file }) => { let p = file.stream_position().unwrap_or(0); file.set_len(p).is_ok() } _ => false } }
    /// everything that fits a pattern such as Profiles\*.pun
    pub fn find(&mut self, p: &str) -> Option<u32> {
        let p = plain(p); let (d, pat) = match p.rfind('/') { Some(k) => (p[..k + 1].to_string(), p[k + 1..].to_string()), None => (String::new(), p) };
        let mut v: BTreeMap<String, (u64, bool)> = BTreeMap::new();
        for (k, &(_, n)) in self.disc.range(d.clone()..) { let Some(r) = k.strip_prefix(&d) else { break }; match r.find('/') { Some(i) => { v.insert(r[..i].into(), (0, true)); } None => { v.insert(r.into(), (n, false)); } } }
        if let Ok(r) = read_dir(self.save(&d)) { for e in r.flatten() { let n = e.file_name().to_string_lossy().to_string(); let t = e.metadata().ok()?; v.insert(n, (t.len(), t.is_dir())); } }
        let mut l: Vec<_> = v.into_iter().filter(|(k, _)| fits(&pat, k)).map(|(k, (n, d))| (k, n, d)).collect(); if l.is_empty() { return None } l.reverse(); self.next += 4; self.finds.insert(self.next, l); Some(self.next)
    }
}
fn write_(p: &std::path::Path, b: &[u8]) -> std::io::Result<()> { std::fs::write(p, b) }
fn fits(p: &str, n: &str) -> bool { if p == "*.*" || p == "*" { return true } fn go(p: &[u8], n: &[u8]) -> bool { match p.first() { None => n.is_empty(), Some(b'*') => (0..=n.len()).any(|k| go(&p[1..], &n[k..])), Some(b'?') => !n.is_empty() && go(&p[1..], &n[1..]), Some(c) => n.first() == Some(c) && go(&p[1..], &n[1..]) } } go(p.as_bytes(), n.as_bytes()) }
