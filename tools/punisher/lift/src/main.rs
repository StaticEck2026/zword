//! lift EXE OUTDIR [extra.txt]: turns the game's own 32 bit program into Rust, one function for each of its routines.
mod emit;
mod flow;
use iced_x86::*;
use std::collections::*;
use std::fmt::Write;

pub const TRAP: &str = "trap";
pub struct Exe { pub base: u32, pub image: Vec<u8>, pub text: (u32, u32), pub data: (u32, u32), pub entry: u32 }
impl Exe {
    fn read(path: &str) -> Exe {
        let d = std::fs::read(path).unwrap();
        let u = |o: usize| u32::from_le_bytes(d[o..o + 4].try_into().unwrap());
        let h = u(0x3c) as usize;
        let (n, opt) = (u(h + 6) as usize & 0xffff, u(h + 20) as usize & 0xffff);
        let (entry, base, size) = (u(h + 24 + 16), u(h + 24 + 28), u(h + 24 + 56));
        let mut image = vec![0; size as usize];
        let mut text = (0, 0);
        for k in 0..n {
            let s = h + 24 + opt + 40 * k;
            let (vs, va, rs, ra) = (u(s + 8) as usize, u(s + 12) as usize, u(s + 16) as usize, u(s + 20) as usize);
            let m = rs.min(vs.max(1) + 0xfff);
            image[va..va + m.min(size as usize - va)].copy_from_slice(&d[ra..ra + m.min(size as usize - va)]);
            if k == 0 { text = (base + va as u32, base + va as u32 + vs as u32) }
        }
        Exe { base, data: (text.1, base + size), image, text, entry: base + entry }
    }
    pub fn u32(&self, a: u32) -> u32 { let o = (a - self.base) as usize; if o + 4 > self.image.len() { 0 } else { u32::from_le_bytes(self.image[o..o + 4].try_into().unwrap()) } }
    pub fn in_text(&self, a: u32) -> bool { a >= self.text.0 && a < self.text.1 }
    fn decode(&self, a: u32) -> Instruction {
        let o = (a - self.base) as usize;
        Decoder::with_ip(32, &self.image[o..(o + 16).min(self.image.len())], a as u64, DecoderOptions::NONE).decode()
    }
}

#[derive(Clone, Debug)]
pub enum End { Jump(u32), Cond(u32, u32), Table(Vec<u32>), Leave }
pub struct Block { pub at: u32, pub code: Vec<Instruction>, pub end: End }
pub struct Func { pub at: u32, pub blocks: Vec<Block>, pub index: HashMap<u32, usize> }

/// where a jump over a table can go
fn table(x: &Exe, i: &Instruction) -> Vec<u32> {
    let mut r = vec![];
    if i.memory_index() == Register::None || i.memory_index_scale() != 4 { return r }
    let t = i.memory_displacement32();
    if !(t >= x.base && t < x.data.1) { return r }
    for k in 0..4096 { let v = x.u32(t + 4 * k); if !x.in_text(v) { break } r.push(v) }
    // tables counted from the end or from one (copying memory)
    if r.is_empty() { for k in -8i32..8 { let v = x.u32((t as i32 + 4 * k) as u32); if v.abs_diff(i.ip32()) < 0x400 { r.push(v) } } }
    r
}

fn function(x: &Exe, at: u32, starts: &HashSet<u32>) -> Func {
    let mut code: BTreeMap<u32, Instruction> = BTreeMap::new();
    let mut heads: BTreeSet<u32> = [at].into();
    let mut todo = vec![at];
    let mut tables: HashMap<u32, Vec<u32>> = HashMap::new();
    while let Some(mut a) = todo.pop() {
        loop {
            if code.contains_key(&a) || !x.in_text(a) { break }
            let i = x.decode(a);
            code.insert(a, i);
            if i.is_invalid() { break }
            let n = i.next_ip32();
            match i.flow_control() {
                FlowControl::Next | FlowControl::Call | FlowControl::IndirectCall => a = n,
                FlowControl::ConditionalBranch => {
                    let t = i.near_branch32();
                    heads.insert(n); heads.insert(t); todo.push(t); a = n
                }
                FlowControl::UnconditionalBranch => {
                    let t = i.near_branch32();
                    if t != at && starts.contains(&t) { break }
                    heads.insert(t); a = t
                }
                FlowControl::IndirectBranch => {
                    let t = table(x, &i);
                    for &v in &t { heads.insert(v); todo.push(v) }
                    tables.insert(a, t);
                    break
                }
                _ => break,
            }
        }
    }
    // into blocks
    let mut blocks = vec![];
    let mut order: Vec<u32> = heads.iter().copied().filter(|h| code.contains_key(h)).collect();
    order.retain(|&h| h != at); order.insert(0, at);
    let mut index = HashMap::new();
    for h in order {
        let mut v = vec![]; let mut a = h;
        let end = loop {
            let i = code[&a]; let n = i.next_ip32();
            if i.is_invalid() { v.push(i); break End::Leave }
            match i.flow_control() {
                FlowControl::Next | FlowControl::Call | FlowControl::IndirectCall => {
                    v.push(i);
                    if !code.contains_key(&n) { break End::Leave }
                    if heads.contains(&n) { break End::Jump(n) }
                    a = n
                }
                FlowControl::ConditionalBranch => { v.push(i); break End::Cond(i.near_branch32(), n) }
                FlowControl::UnconditionalBranch => {
                    let t = i.near_branch32();
                    if t != at && starts.contains(&t) { v.push(i); break End::Leave }
                    break End::Jump(t)
                }
                FlowControl::IndirectBranch => { v.push(i); let t = tables[&a].clone(); break if t.is_empty() { End::Leave } else { End::Table(t) } }
                _ => { v.push(i); break End::Leave }
            }
        };
        index.insert(h, blocks.len());
        blocks.push(Block { at: h, code: v, end });
    }
    // a branch out of the program
    let mut missing = vec![];
    for b in &blocks { let t: Vec<u32> = match &b.end { End::Jump(a) => vec![*a], End::Cond(a, b) => vec![*a, *b], End::Table(t) => t.clone(), End::Leave => vec![] }; for a in t { if !index.contains_key(&a) { missing.push(a) } } }
    for a in missing { if !index.contains_key(&a) { index.insert(a, blocks.len()); blocks.push(Block { at: a, code: vec![], end: End::Leave }) } }
    Func { at, blocks, index }
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let x = Exe::read(&a[1]);
    let out = &a[2];
    // ------------------------------------------------ every place where a routine starts
    let mut starts: HashSet<u32> = [x.entry].into();
    let looks = |v: u32| {
        if !x.in_text(v) || v == x.text.0 && false { return false }
        let o = (v - x.base) as usize;
        let before = x.image[o - 1];
        if !(v % 16 == 0 || matches!(before, 0xcc | 0x90 | 0xc3) || before == 0 && x.image[o - 3] == 0xc2) { return false }
        // the first few instructions have to make sense
        let mut a = v;
        for _ in 0..6 { let i = x.decode(a); if i.is_invalid() || i.is_privileged() { return false } if !matches!(i.flow_control(), FlowControl::Next | FlowControl::Call | FlowControl::IndirectCall | FlowControl::ConditionalBranch) { break } a = i.next_ip32(); if !x.in_text(a) { return false } }
        x.image[o] != 0xcc && !(x.image[o] == 0 && x.image[o + 1] == 0)
    };
    let mut o = x.data.0;
    while o + 4 <= x.data.1 { let v = x.u32(o); if looks(v) { starts.insert(v); } o += 4 }
    if let Some(f) = a.get(3) { for l in std::fs::read_to_string(f).unwrap_or_default().lines() { if let Ok(v) = u32::from_str_radix(l.trim().trim_start_matches("0x"), 16) { starts.insert(v); } } }
    let mut seen: HashSet<u32> = HashSet::new();
    let mut known: HashSet<u32> = HashSet::new(); let mut loose: HashSet<u32> = HashSet::new();
    loop {
        let mut new: Vec<u32> = starts.iter().copied().filter(|a| !seen.contains(a)).collect();
        if new.is_empty() {
            // whatever else in the data could be a routine: not in the middle of an instruction we know
            let mut inside: HashSet<u32> = HashSet::new();
            for &a in &known { for k in 1..x.decode(a).len() as u32 { inside.insert(a + k); } }
            let good = |v: u32| {
                if !x.in_text(v) || inside.contains(&v) || starts.contains(&v) { return false }
                let mut a = v; let mut n = 0;
                loop { let i = x.decode(a); if i.is_invalid() || i.is_privileged() || matches!(i.mnemonic(), Mnemonic::Int3 | Mnemonic::Les | Mnemonic::Lds | Mnemonic::Aaa | Mnemonic::Das | Mnemonic::Daa | Mnemonic::Aas | Mnemonic::Arpl | Mnemonic::Bound) || x.u32(a) == 0 { return false } if inside.contains(&a) { return false } n += 1; if known.contains(&a) && a != v || n > 40 { return true } match i.flow_control() { FlowControl::Next | FlowControl::Call | FlowControl::IndirectCall | FlowControl::ConditionalBranch => {} _ => return true } a = i.next_ip32(); if !x.in_text(a) { return false } }
            };
            let mut o = x.data.0; while o + 4 <= x.data.1 { let v = x.u32(o); if good(v) { new.push(v) } o += 4 }
            for v in &loose { if good(*v) { new.push(*v) } }
            new.sort(); new.dedup(); println!("{} more from data", new.len()); starts.extend(&new);
            if new.is_empty() { break }
        }
        for f in new {
            seen.insert(f);
            let mut todo = vec![f];
            while let Some(mut a) = todo.pop() {
                while x.in_text(a) && known.insert(a) {
                    let i = x.decode(a);
                    if i.is_invalid() { break }
                    for k in 0..i.op_count() {
                        if i.op_kind(k) == OpKind::Immediate32 && x.in_text(i.immediate32()) { if matches!(i.mnemonic(), Mnemonic::Push | Mnemonic::Mov) && looks(i.immediate32()) { starts.insert(i.immediate32()); } else { loose.insert(i.immediate32()); } }
                    }
                    let n = i.next_ip32();
                    match i.flow_control() {
                        FlowControl::Next | FlowControl::IndirectCall => a = n,
                        FlowControl::Call => { if x.in_text(i.near_branch32()) { starts.insert(i.near_branch32()); } a = n }
                        FlowControl::ConditionalBranch => { todo.push(i.near_branch32()); a = n }
                        FlowControl::UnconditionalBranch => a = i.near_branch32(),
                        FlowControl::IndirectBranch => { todo.extend(table(&x, &i)); break }
                        _ => break,
                    }
                }
            }
        }
    }
    let mut list: Vec<u32> = starts.iter().copied().collect(); list.sort();
    // ------------------------------------------------ and out
    let mut total = 0; let mut texts = vec![]; let mut stat = emit::Stat::default();
    for &f in &list {
        let g = function(&x, f, &starts);
        total += g.blocks.iter().map(|b| b.code.len()).sum::<usize>();
        let mut calls = BTreeSet::new();
        let t = emit::function(&x, &g, &starts, &mut calls, &mut stat);
        texts.push((f, t, calls));
    }
    println!("{} routines, {} instructions ({} different), {} not reducible, {} bytes of Rust", list.len(), total, known.len(), stat.tangled, texts.iter().map(|t| t.1.len()).sum::<usize>());
    let mut u: Vec<_> = stat.unknown.iter().collect(); u.sort_by_key(|x| std::cmp::Reverse(x.1.0)); println!("not known: {:?}", u);
    const PARTS: usize = 16;
    let all: usize = texts.iter().map(|t| t.1.len()).sum();
    let mut k = 0; let mut i = 0;
    let write = |p: String, t: String| { if std::fs::read_to_string(&p).ok().as_deref() != Some(&t) { std::fs::create_dir_all(std::path::Path::new(&p).parent().unwrap()).unwrap(); std::fs::write(p, t).unwrap() } };
    while i < texts.len() {
        let mut n = 0; let from = i;
        while i < texts.len() && (n < all / PARTS + 1 || k == PARTS - 1) { n += texts[i].1.len(); i += 1 }
        let mine: HashSet<u32> = texts[from..i].iter().map(|t| t.0).collect();
        let mut others = BTreeSet::new();
        for t in &texts[from..i] { for c in &t.2 { if !mine.contains(c) { others.insert(*c); } } }
        let mut s = String::from("#![allow(warnings, arithmetic_overflow, unconditional_panic, unconditional_recursion)]\nuse cpu::*;\nextern \"Rust\" {\n");
        for o in others { writeln!(s, "fn f_{o:06x}(c: &mut Cpu, m: *mut u8);").unwrap() }
        s += "}\n";
        for t in &texts[from..i] { s += &t.1 }
        write(format!("{out}/code{k:02}/src/lib.rs"), s);
        write(format!("{out}/code{k:02}/Cargo.toml"), format!("[package]\nname = \"code{k:02}\"\nversion = \"0.1.0\"\nedition = \"2021\"\n[dependencies]\ncpu = {{ path = \"../../cpu\" }}\n"));
        k += 1;
    }
    let mut s = String::from("#![allow(warnings)]\nuse cpu::*;\nextern \"Rust\" {\n");
    for f in &list { writeln!(s, "fn f_{f:06x}(c: &mut Cpu, m: *mut u8);").unwrap() }
    s += "}\n"; for j in 0..k { writeln!(s, "extern crate code{j:02};").unwrap() }
    writeln!(s, "pub static LIST: [(u32, Routine); {}] = [", list.len()).unwrap();
    for f in &list { writeln!(s, "(0x{f:x}, f_{f:06x}),").unwrap() }
    s += "];\n";
    write(format!("{out}/table/src/lib.rs"), s);
    let mut t = String::from("[package]\nname = \"table\"\nversion = \"0.1.0\"\nedition = \"2021\"\n[dependencies]\ncpu = { path = \"../../cpu\" }\n");
    for j in 0..k { writeln!(t, "code{j:02} = {{ path = \"../code{j:02}\" }}").unwrap() }
    write(format!("{out}/table/Cargo.toml"), t);
}
