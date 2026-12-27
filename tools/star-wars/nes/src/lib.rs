//! A small console for comparisons: 6502, MMC3, picture and sound registers.
//! Two clocks: `real` (cycle counts, the program can be late) and `ideal` (the program is always ready in time).
#[derive(Clone)]
pub struct Nes {
    pub prg: Vec<u8>, pub chr: Vec<u8>,
    pub ram: [u8; 0x800], pub wram: [u8; 0x2000],
    pub a: u8, pub x: u8, pub y: u8, pub s: u8, pub p: u8, pub pc: u16,
    // MMC3
    pub sel: u8, pub bank: [u8; 8], pub mirror: u8, pub latch: u8, pub count: u8, pub reload: bool, pub irq_on: bool, pub irq: bool,
    // picture
    pub ctrl: u8, pub mask: u8, pub status: u8, pub v: u16, pub t: u16, pub fx: u8, pub w: bool, pub buf: u8,
    pub nt: [u8; 0x800], pub pal: [u8; 32], pub oam: [u8; 256], pub oama: u8,
    // sound
    pub snd: Vec<(u64, u8, u8)>, pub len: [u8; 4], pub halt: [bool; 4], pub en: u8,
    pub pad: [u8; 2], sh: [u8; 2], strobe: bool,
    pub cyc: u64, pub dot: i64, pub line: i32, pub frame: u32, pub nmi: bool,
    pub ideal: bool, pub pic: Vec<u8>, pub split: Vec<(u8, u8, u8, u16, u8, [u8; 6])>,
    // what is noted
    pub cov: Vec<u8>, pub wrote: bool, spin: (u16, u8, u8, u8, u8), pub spins: std::collections::BTreeMap<(u8, u16), u32>, pub jam: u16,
    pub early: bool, pub padn: u8, pub laps: u32, pub inner: u32, pub calls: std::collections::BTreeSet<(u32, u32)>, pub watch: u32, pub hits: Vec<(u32, u32, u8)>, pub steps: u64,
}
const LEN: [u8; 32] = [10, 254, 20, 2, 40, 4, 80, 6, 160, 8, 60, 10, 14, 12, 26, 14, 12, 16, 24, 18, 48, 20, 96, 22, 192, 24, 72, 26, 16, 28, 32, 30];
const CYC: [u8; 256] = [
7,6,2,8,3,3,5,5,3,2,2,2,4,4,6,6, 2,5,2,8,4,4,6,6,2,4,2,7,4,4,7,7, 6,6,2,8,3,3,5,5,4,2,2,2,4,4,6,6, 2,5,2,8,4,4,6,6,2,4,2,7,4,4,7,7,
6,6,2,8,3,3,5,5,3,2,2,2,3,4,6,6, 2,5,2,8,4,4,6,6,2,4,2,7,4,4,7,7, 6,6,2,8,3,3,5,5,4,2,2,2,5,4,6,6, 2,5,2,8,4,4,6,6,2,4,2,7,4,4,7,7,
2,6,2,6,3,3,3,3,2,2,2,2,4,4,4,4, 2,6,2,6,4,4,4,4,2,5,2,5,5,5,5,5, 2,6,2,6,3,3,3,3,2,2,2,2,4,4,4,4, 2,5,2,5,4,4,4,4,2,4,2,4,4,4,4,4,
2,6,2,8,3,3,5,5,2,2,2,2,4,4,6,6, 2,5,2,8,4,4,6,6,2,4,2,7,4,4,7,7, 2,6,2,8,3,3,5,5,2,2,2,2,4,4,6,6, 2,5,2,8,4,4,6,6,2,4,2,7,4,4,7,7];
impl Nes {
    pub fn new(rom: &[u8]) -> Nes {
        let n = rom[4] as usize * 16384;
        let mut m = Nes { prg: rom[16..16 + n].to_vec(), chr: rom[16 + n..].to_vec(), ram: [0; 0x800], wram: [0; 0x2000], a: 0, x: 0, y: 0, s: 0xfd, p: 0x24, pc: 0,
            sel: 0, bank: [0, 2, 4, 5, 6, 7, 0, 1], mirror: 0, latch: 0, count: 0, reload: false, irq_on: false, irq: false,
            ctrl: 0, mask: 0, status: 0, v: 0, t: 0, fx: 0, w: false, buf: 0, nt: [0; 0x800], pal: [0; 32], oam: [0; 256], oama: 0,
            snd: vec![], len: [0; 4], halt: [false; 4], en: 0, pad: [0; 2], sh: [0; 2], strobe: false,
            cyc: 0, dot: 0, line: 0, frame: 0, nmi: false, ideal: false, pic: vec![0x0f; 256 * 240], split: vec![],
            cov: vec![0; n + 0x2000], wrote: false, spin: (0, 0, 0, 0, 0), spins: Default::default(), jam: 0, early: false, padn: 0, laps: 0, inner: 0, calls: Default::default(), watch: !0, hits: vec![], steps: 0 };
        m.pc = m.rd16(0xfffc);
        m
    }
    /// place in the cartridge (or 0x20000.. for its memory)
    pub fn place(&self, a: u16) -> u32 {
        let last = (self.prg.len() / 0x2000 - 1) as u32;
        match a >> 13 {
            3 => self.prg.len() as u32 + (a & 0x1fff) as u32,
            s @ 4..=7 => {
                let hi = self.sel & 0x40 != 0;
                let b = match (s, hi) { (4, false) | (6, true) => self.bank[6] as u32 & last, (4, true) | (6, false) => last - 1, (5, _) => self.bank[7] as u32 & last, _ => last };
                b * 0x2000 + (a & 0x1fff) as u32
            }
            _ => !0,
        }
    }
    pub fn chr_at(&self, a: u16) -> usize {
        let a = if self.sel & 0x80 != 0 { a ^ 0x1000 } else { a } as usize;
        let b = match a >> 10 { 0 => self.bank[0] as usize & 254, 1 => self.bank[0] as usize | 1, 2 => self.bank[1] as usize & 254, 3 => self.bank[1] as usize | 1, k => self.bank[k - 2] as usize };
        (b * 1024 + (a & 1023)) % self.chr.len()
    }
    pub fn nt_at(&self, a: u16) -> usize { let a = a as usize & 0xfff; if self.mirror & 1 == 0 { a & 0x7ff } else { a & 0x3ff | (a >> 1) & 0x400 } }
    fn vget(&mut self, a: u16) -> u8 {
        let a = a & 0x3fff;
        if a >= 0x3f00 { let i = a as usize & 31; return self.pal[if i & 3 == 0 { i & 15 } else { i }] }
        if a >= 0x2000 { self.nt[self.nt_at(a)] } else { self.chr[self.chr_at(a)] }
    }
    pub fn peek(&self, a: u16) -> u8 {
        match a { 0..=0x1fff => self.ram[a as usize & 0x7ff], 0x6000..=0x7fff => self.wram[a as usize & 0x1fff], 0x8000..=0xffff => self.prg[self.place(a) as usize], _ => 0 }
    }
    pub fn rd16(&self, a: u16) -> u16 { self.peek(a) as u16 | (self.peek(a.wrapping_add(1)) as u16) << 8 }
    pub fn rd(&mut self, a: u16) -> u8 {
        if a >= 0x6000 { let p = self.place(a) as usize; self.cov[p] |= 2; return self.peek(a) }
        match a {
            0..=0x1fff => self.ram[a as usize & 0x7ff],
            0x2000..=0x3fff => match a & 7 {
                2 => { let r = self.status; self.status &= 0x7f; self.w = false; r }
                4 => self.oam[self.oama as usize],
                7 => { let a = self.v; let r = self.vget(a); let o = if a & 0x3fff >= 0x3f00 { r } else { self.buf }; self.buf = r; self.v = self.v.wrapping_add(if self.ctrl & 4 != 0 { 32 } else { 1 }); o }
                _ => 0,
            },
            0x4015 => (0..4).map(|i| ((self.len[i] > 0) as u8) << i).sum(),
            0x4016 | 0x4017 => { let i = (a & 1) as usize; if self.strobe { self.sh[i] = self.pad[i] } let r = self.sh[i] & 1; self.sh[i] = self.sh[i] >> 1 | 0x80; r | 0x40 }
            _ => 0,
        }
    }
    pub fn wr(&mut self, a: u16, v: u8) {
        self.wrote = true;
        match a {
            0..=0x1fff => self.ram[a as usize & 0x7ff] = v,
            0x6000..=0x7fff => { let p = self.place(a) as usize; self.cov[p] |= 4; self.wram[a as usize & 0x1fff] = v }
            0x2000..=0x3fff => match a & 7 {
                0 => { if self.ctrl & 0x80 == 0 && v & 0x80 != 0 && self.status & 0x80 != 0 && !self.ideal { self.nmi = true } self.ctrl = v; self.t = self.t & 0x73ff | (v as u16 & 3) << 10 }
                1 => self.mask = v,
                3 => self.oama = v,
                4 => { self.oam[self.oama as usize] = v; self.oama = self.oama.wrapping_add(1) }
                5 => { if !self.w { self.t = self.t & 0x7fe0 | v as u16 >> 3; self.fx = v & 7 } else { self.t = self.t & 0xc1f | (v as u16 & 0xf8) << 2 | (v as u16 & 7) << 12 } self.w = !self.w }
                6 => { if !self.w { self.t = self.t & 0xff | (v as u16 & 0x3f) << 8 } else { self.t = self.t & 0x7f00 | v as u16; self.v = self.t } self.w = !self.w }
                7 => {
                    let a = self.v & 0x3fff;
                    if a >= 0x3f00 { let i = a as usize & 31; self.pal[if i & 3 == 0 { i & 15 } else { i }] = v & 63 }
                    else if a >= 0x2000 { let q = self.nt_at(a); self.nt[q] = v }
                    self.v = self.v.wrapping_add(if self.ctrl & 4 != 0 { 32 } else { 1 })
                }
                _ => {}
            },
            0x4014 => { for i in 0..256u16 { self.oam[(self.oama as usize + i as usize) & 255] = self.peek((v as u16) << 8 | i) } self.cyc += 513 }
            0x4016 => { self.strobe = v & 1 != 0; if self.strobe { self.sh = self.pad } }
            0x4000..=0x4017 => {
                let r = (a - 0x4000) as u8;
                self.snd.push((self.cyc, r, v));
                let i = (r >> 2) as usize;
                if r < 16 { match r & 3 { 0 => self.halt[i] = if i == 2 { v & 0x80 != 0 } else { v & 0x20 != 0 }, 3 => if self.en >> i & 1 != 0 { self.len[i] = LEN[v as usize >> 3] }, _ => {} } }
                if r == 0x15 { self.en = v; for i in 0..4 { if v >> i & 1 == 0 { self.len[i] = 0 } } }
                if r == 0x17 && v & 0x80 != 0 { self.half() }
            }
            0x8000..=0xffff => match (a >> 13, a & 1) {
                (4, 0) => self.sel = v, (4, 1) => self.bank[self.sel as usize & 7] = v,
                (5, 0) => self.mirror = v, (5, _) => {}
                (6, 0) => self.latch = v, (6, _) => { self.reload = true; self.count = 0 }
                (7, 0) => { self.irq_on = false; self.irq = false } _ => self.irq_on = true,
            },
            _ => {}
        }
    }
    fn half(&mut self) { for i in 0..4 { if self.len[i] > 0 && !self.halt[i] { self.len[i] -= 1 } } }
    fn push(&mut self, v: u8) { self.ram[0x100 + self.s as usize] = v; self.s = self.s.wrapping_sub(1) }
    fn pull(&mut self) -> u8 { self.s = self.s.wrapping_add(1); self.ram[0x100 + self.s as usize] }
    fn nz(&mut self, v: u8) { self.p = self.p & 0x7d | v & 0x80 | ((v == 0) as u8) << 1 }
    pub fn interrupt(&mut self, vec: u16) { self.push((self.pc >> 8) as u8); self.push(self.pc as u8); self.push(self.p & 0xef | 0x20); self.p |= 4; self.pc = self.rd16(vec); self.cyc += 7 }
    pub fn step(&mut self) {
        self.steps += 1;
        let pc0 = self.pc;
        let pl = self.place(pc0);
        if pl != !0 { self.cov[pl as usize] |= 1 } else if pc0 >= 0x800 { self.jam = pc0; return }
        let o = self.peek(pc0);
        let c0 = self.cyc;
        self.pc = self.pc.wrapping_add(1);
        self.cyc += CYC[o as usize] as u64;
        macro_rules! imm { () => {{ let a = self.pc; self.pc = self.pc.wrapping_add(1); a }} }
        macro_rules! b { () => {{ let a = imm!(); self.peek(a) }} }
        macro_rules! w { () => {{ let l = b!() as u16; l | (b!() as u16) << 8 }} }
        let st = o >> 5 == 4 || (o & 3 == 2 && o >> 5 != 5);
        macro_rules! idx { ($b:expr, $i:expr) => {{ let b: u16 = $b; let a = b.wrapping_add($i as u16); if !st && a >> 8 != b >> 8 { self.cyc += 1 } a }} }
        macro_rules! adr { ($m:expr) => { match $m {
            0 => { let z = b!().wrapping_add(self.x); self.ram[z as usize] as u16 | (self.ram[z.wrapping_add(1) as usize] as u16) << 8 }
            1 => b!() as u16, 2 => imm!(), 3 => w!(),
            4 => { let z = b!(); let q = self.ram[z as usize] as u16 | (self.ram[z.wrapping_add(1) as usize] as u16) << 8; idx!(q, self.y) }
            5 => b!().wrapping_add(self.x) as u16, 6 => { let q = w!(); idx!(q, self.y) } _ => { let q = w!(); idx!(q, self.x) }
        } } }
        let m = (o >> 2) & 7;
        match (o & 3, o) {
            (_, 0x00) => { self.jam = pc0; self.pc = pc0 }
            (_, 0x20) => { let t = w!(); let r = self.pc.wrapping_sub(1); self.push((r >> 8) as u8); self.push(r as u8); self.pc = t; let q = self.place(t); if q != !0 { self.calls.insert((pl, q)); } }
            (_, 0x4c) => { let t = w!(); self.pc = t; if t <= pc0 { self.back(t) } }
            (_, 0x6c) => { let q = w!(); let l = self.peek(q); let h = self.peek(q & 0xff00 | (q + 1) & 0xff); self.pc = l as u16 | (h as u16) << 8; let t = self.place(self.pc); self.calls.insert((pl, t)); }
            (_, 0x60) => { let l = self.pull(); let h = self.pull(); self.pc = (l as u16 | (h as u16) << 8).wrapping_add(1) }
            (_, 0x40) => { self.p = self.pull(); let l = self.pull(); let h = self.pull(); self.pc = l as u16 | (h as u16) << 8 }
            (_, 0x08) => { let p = self.p | 0x30; self.push(p) } (_, 0x28) => self.p = self.pull(),
            (_, 0x48) => { let v = self.a; self.push(v) } (_, 0x68) => { self.a = self.pull(); self.nz(self.a) }
            (_, 0x18) => self.p &= 0xfe, (_, 0x38) => self.p |= 1, (_, 0x58) => self.p &= 0xfb, (_, 0x78) => self.p |= 4,
            (_, 0xb8) => self.p &= 0xbf, (_, 0xd8) => self.p &= 0xf7, (_, 0xf8) => self.p |= 8, (_, 0xea) => {}
            (_, 0x88) => { self.y = self.y.wrapping_sub(1); self.nz(self.y) } (_, 0xc8) => { self.y = self.y.wrapping_add(1); self.nz(self.y) }
            (_, 0xca) => { self.x = self.x.wrapping_sub(1); self.nz(self.x) } (_, 0xe8) => { self.x = self.x.wrapping_add(1); self.nz(self.x) }
            (_, 0xaa) => { self.x = self.a; self.nz(self.x) } (_, 0xa8) => { self.y = self.a; self.nz(self.y) }
            (_, 0x8a) => { self.a = self.x; self.nz(self.a) } (_, 0x98) => { self.a = self.y; self.nz(self.a) }
            (_, 0xba) => { self.x = self.s; self.nz(self.x) } (_, 0x9a) => self.s = self.x,
            (0, _) if o & 0x1f == 0x10 => {
                let f = [0x80, 0x40, 1, 2][o as usize >> 6];
                let d = b!() as i8;
                if (self.p & f != 0) == (o & 0x20 != 0) {
                    let t = self.pc.wrapping_add(d as u16); self.cyc += 1 + (t >> 8 != self.pc >> 8) as u64; self.pc = t;
                    if t <= pc0 { self.back(t) }
                }
            }
            (1, _) => {
                let a = adr!(m);
                if o >> 5 == 4 { let v = self.a; self.wr(a, v) } else {
                    let v = if m == 2 { self.peek(a) } else { self.rd(a) };
                    match o >> 5 {
                        0 => { self.a |= v; self.nz(self.a) } 1 => { self.a &= v; self.nz(self.a) } 2 => { self.a ^= v; self.nz(self.a) }
                        3 | 7 => { let v = if o >> 5 == 7 { !v } else { v }; let t = self.a as u16 + v as u16 + (self.p & 1) as u16; let r = t as u8;
                            self.p = self.p & 0xbe | (t >> 8) as u8 | (((!(self.a ^ v) & (self.a ^ r)) >> 7) << 6); self.a = r; self.nz(r) }
                        5 => { self.a = v; self.nz(v) }
                        _ => { let r = self.a.wrapping_sub(v); self.p = self.p & 0xfe | (self.a >= v) as u8; self.nz(r) }
                    }
                }
            }
            (2, _) => {
                let k = o >> 5;
                if k < 4 || k > 5 {
                    let acc = m == 2;
                    let a = if acc { 0 } else { match m { 1 => adr!(1), 3 => adr!(3), 5 => adr!(5), 7 => adr!(7), _ => { self.jam = pc0; 0 } } };
                    let v = if acc { self.a } else { self.rd(a) };
                    let c = self.p & 1;
                    let r = match k { 0 => { self.p = self.p & 0xfe | v >> 7; v << 1 } 1 => { self.p = self.p & 0xfe | v >> 7; v << 1 | c }
                        2 => { self.p = self.p & 0xfe | v & 1; v >> 1 } 3 => { self.p = self.p & 0xfe | v & 1; v >> 1 | c << 7 }
                        6 => v.wrapping_sub(1), _ => v.wrapping_add(1) };
                    self.nz(r);
                    if acc { self.a = r } else { self.wr(a, r) }
                } else {
                    let a = match m { 0 => imm!(), 1 => b!() as u16, 3 => w!(), 5 => b!().wrapping_add(self.y) as u16, 7 => { let q = w!(); idx!(q, self.y) } _ => { self.jam = pc0; 0 } };
                    if k == 4 { let v = self.x; self.wr(a, v) } else { self.x = if m == 0 { self.peek(a) } else { self.rd(a) }; self.nz(self.x) }
                }
            }
            (0, _) => {
                let a = match m { 0 => imm!(), 1 => b!() as u16, 3 => w!(), 5 => b!().wrapping_add(self.x) as u16, 7 => { let q = w!(); idx!(q, self.x) } _ => { self.jam = pc0; 0 } };
                match o >> 5 {
                    1 => { let v = self.rd(a); self.p = self.p & 0x3d | v & 0xc0 | ((v & self.a == 0) as u8) << 1 }
                    4 => { let v = self.y; self.wr(a, v) }
                    5 => { self.y = if m == 0 { self.peek(a) } else { self.rd(a) }; self.nz(self.y) }
                    k @ (6 | 7) => { let v = if m == 0 { self.peek(a) } else { self.rd(a) }; let q = if k == 6 { self.y } else { self.x }; self.p = self.p & 0xfe | (q >= v) as u8; self.nz(q.wrapping_sub(v)) }
                    _ => self.jam = pc0,
                }
            }
            _ => self.jam = pc0,
        }
        if self.watch != !0 { let q = self.peek(self.watch as u16); if self.hits.last().map(|h| h.2) != Some(q) { self.hits.push((pl, self.frame, q)) } }
        self.dot += ((self.cyc - c0) * 3) as i64;
    }
    fn back(&mut self, t: u16) { let k = (t, self.a, self.x, self.y, self.s); if self.spin == k && !self.wrote { *self.spins.entry(((self.place(t) >> 13) as u8, t)).or_insert(0) += 1; self.laps += 1; self.inner = 1 } self.spin = k; self.wrote = false }
    fn on(&self) -> bool { self.mask & 0x18 != 0 }
    /// draw one line with everything as it is now
    pub fn draw(&mut self, l: usize) {
        let mut bg = [0u8; 256];
        let on = self.on();
        self.split.push((self.ctrl, self.mask, self.fx, self.v, self.sel, [self.bank[0], self.bank[1], self.bank[2], self.bank[3], self.bank[4], self.bank[5]]));
        if self.mask & 8 != 0 {
            let fy = self.v >> 12 & 7;
            let base = (self.ctrl as u16 & 0x10) << 8;
            let mut v = self.v;
            let mut x = -(self.fx as i32);
            for _ in 0..33 {
                let n = self.nt[self.nt_at(0x2000 | v & 0xfff)] as u16;
                let at = self.nt[self.nt_at(0x23c0 | v & 0xc00 | v >> 4 & 0x38 | v >> 2 & 7)] >> ((v >> 4 & 4) | (v & 2)) & 3;
                let c = self.chr_at(base + n * 16 + fy);
                let (p, q) = (self.chr[c], self.chr[c + 8]);
                for i in 0..8 { let k = p >> (7 - i) & 1 | (q >> (7 - i) & 1) << 1; let xx = x + i; if (0..256).contains(&xx) && k != 0 && (self.mask & 2 != 0 || xx >= 8) { bg[xx as usize] = at << 2 | k } }
                x += 8;
                if v & 31 == 31 { v = v & !31 ^ 0x400 } else { v += 1 }
            }
        }
        let mut out = [self.pal[0]; 256];
        for x in 0..256 { if bg[x] != 0 { out[x] = self.pal[bg[x] as usize] } }
        if self.mask & 16 != 0 {
            let h = if self.ctrl & 0x20 != 0 { 16 } else { 8 };
            let mut n = 0;
            let mut done = [false; 256];
            for i in 0..64 {
                let s = &self.oam[i * 4..i * 4 + 4];
                let y = s[0] as i32 + 1;
                let d = l as i32 - y;
                if d < 0 || d >= h { continue }
                n += 1; if n > 8 { self.status |= 0x20; break }
                let d = if s[2] & 0x80 != 0 { h - 1 - d } else { d } as u16;
                let a = if h == 16 { (s[1] as u16 & 1) << 12 | (s[1] as u16 & 0xfe) << 4 | (d & 8) << 1 | d & 7 } else { (self.ctrl as u16 & 8) << 9 | (s[1] as u16) << 4 | d };
                let c = self.chr_at(a);
                let (p, q) = (self.chr[c], self.chr[c + 8]);
                for j in 0..8 {
                    let b = if s[2] & 0x40 != 0 { j } else { 7 - j };
                    let k = p >> b & 1 | (q >> b & 1) << 1;
                    let x = s[3] as usize + j;
                    if k == 0 || x > 255 || done[x] || (self.mask & 4 == 0 && x < 8) { continue }
                    done[x] = true;
                    if i == 0 && bg[x] != 0 && x < 255 { self.status |= 0x40 }
                    if s[2] & 0x20 == 0 || bg[x] == 0 { out[x] = self.pal[0x10 | ((s[2] & 3) << 2 | k) as usize] }
                }
            }
        }
        self.pic[l * 256..l * 256 + 256].copy_from_slice(&out);
        if on {
            if self.v & 0x7000 != 0x7000 { self.v += 0x1000 } else { self.v &= 0xfff; match self.v >> 5 & 31 { 29 => self.v = self.v & !0x3e0 ^ 0x800, 31 => self.v &= !0x3e0, _ => self.v += 32 } }
            self.v = self.v & 0x7be0 | self.t & 0x41f;
        }
    }
    fn clock_irq(&mut self) { if !self.on() { return } if self.count == 0 || self.reload { self.count = self.latch; self.reload = false } else { self.count -= 1 } if self.count == 0 && self.irq_on { self.irq = true } }
    /// one picture with the real clock
    pub fn real(&mut self) {
        self.split.clear();
        loop {
            if self.nmi { self.nmi = false; self.interrupt(0xfffa); self.dot += 21 }
            else if self.irq && self.p & 4 == 0 { self.interrupt(0xfffe); self.dot += 21 }
            else { let d0 = self.dot;
                let late = if self.line == 240 && d0 + 9 >= 339 && d0 + 9 < 361 && self.rd16(self.pc.wrapping_add(1)) == 0x2002 && matches!(self.peek(self.pc), 0xad | 0x2c | 0xae | 0xac) { self.status |= 0x80; true } else { false };
                self.step(); if late { self.early = true } if self.jam != 0 { return } let l0 = d0; if l0 < 260 && self.dot >= 260 && (self.line < 240 || self.line == 261) { if self.line < 240 { let l = self.line as usize; self.draw(l) } self.clock_irq() } }
            if self.dot >= 341 {
                self.dot -= 341; self.line += 1;
                if self.line == 241 { if !self.early { self.status |= 0x80 } self.early = false; if self.ctrl & 0x80 != 0 { self.nmi = true } self.half(); self.half(); self.frame += 1; return }
                if self.line == 262 { self.line = 0 }
                if self.line == 261 { self.status &= 0x1f; self.irq_line() }
            }
        }
    }
    fn irq_line(&mut self) { if self.on() { self.v = self.t } }
    fn handler(&mut self, vec: u16) -> bool {
        let keep = (self.spin, self.wrote);
        self.interrupt(vec); let s = self.s; let mut n = 0u32;
        while self.s <= s { self.step(); n += 1; if self.jam != 0 || n > 3_000_000 { if self.jam == 0 { self.jam = self.pc } return false } }
        self.spin = keep.0; self.wrote = keep.1;
        true
    }
    /// everything between two rounds of the main program: the once-per-picture work, then the picture with its splits
    pub fn tick(&mut self) -> bool {
        self.split.clear();
        self.status |= 0x80;
        if self.ctrl & 0x80 != 0 && !self.handler(0xfffa) { return false }
        self.half(); self.half();
        self.status &= 0x1f;
        if self.on() { self.v = self.t }
        self.dot = 0;
        for l in 0..240usize {
            self.draw(l);
            self.clock_irq();
            if self.irq && self.p & 4 == 0 { let c = self.cyc; if !self.handler(0xfffe) { return false } let _ = c; }
        }
        let q = self.spin.0; if self.rd16(q.wrapping_add(1)) == 0x2002 { self.status |= 0x80 } // a program that asks for it sees that the picture is over
        self.frame += 1;
        true
    }
    /// runs the main program until it waits for the next picture; the tick itself comes at the start of the next call
    pub fn ideal(&mut self) -> bool {
        let mut n = 0u32;
        self.inner = 0;
        self.padn = 0;
        while self.inner == 0 {
            if self.pc == 0xfd07 { if self.padn >= 2 { break } self.padn += 1 }
            self.step(); n += 1; if self.jam != 0 { return false } if n > 40_000_000 { self.jam = 1; return false } }
        true
    }
}
mod ffi {
    use super::*;
    type P = *mut Nes;
    #[no_mangle] pub unsafe extern "C" fn n_new(p: *const u8, n: usize) -> P { Box::into_raw(Box::new(Nes::new(std::slice::from_raw_parts(p, n)))) }
    #[no_mangle] pub unsafe extern "C" fn n_clone(p: P) -> P { Box::into_raw(Box::new((*p).clone())) }
    #[no_mangle] pub unsafe extern "C" fn n_step(p: P) { (*p).step() }
    #[no_mangle] pub unsafe extern "C" fn n_free(p: P) { drop(Box::from_raw(p)) }
    #[no_mangle] pub unsafe extern "C" fn n_real(p: P, pad: u8) { (*p).pad[0] = pad; (*p).real() }
    #[no_mangle] pub unsafe extern "C" fn n_ideal(p: P, pad: u8) -> i32 { (*p).pad[0] = pad; if !(*p).ideal { (*p).ideal = true } else if !(*p).tick() { return -1 } if (*p).ideal() { 0 } else { -2 } }
    #[no_mangle] pub unsafe extern "C" fn n_mem(p: P, k: i32) -> *mut u8 { let n = &mut *p; match k { 0 => n.ram.as_mut_ptr(), 1 => n.wram.as_mut_ptr(), 2 => n.nt.as_mut_ptr(), 3 => n.pal.as_mut_ptr(), 4 => n.oam.as_mut_ptr(), 5 => n.pic.as_mut_ptr(), 6 => n.cov.as_mut_ptr(), 7 => n.bank.as_mut_ptr(), 8 => n.chr.as_mut_ptr(), _ => n.prg.as_mut_ptr() } }
    #[no_mangle] pub unsafe extern "C" fn n_get(p: P, k: i32) -> i64 { let n = &*p; (match k { 0 => n.pc as u64, 1 => n.jam as u64, 2 => n.frame as u64, 3 => n.laps as u64, 4 => n.ctrl as u64, 5 => n.mask as u64, 6 => n.v as u64, 7 => n.t as u64, 8 => n.fx as u64, 9 => n.steps, 10 => n.cyc, 11 => n.line as u64, 12 => n.a as u64, 13 => n.x as u64, 14 => n.y as u64, 15 => n.s as u64, 16 => n.snd.len() as u64, _ => n.place(n.pc) as u64 }) as i64 }
    #[no_mangle] pub unsafe extern "C" fn n_watch(p: P, a: u32) { (*p).watch = a; (*p).hits.clear() }
    #[no_mangle] pub unsafe extern "C" fn n_text(p: P, k: i32, o: *mut u8, m: usize) -> usize {
        let n = &mut *p;
        let s = match k { 0 => format!("{:?}", n.spins), 1 => format!("{:?}", n.calls), 2 => { let s = format!("{:?}", n.snd); n.snd.clear(); s } 3 => format!("{:?}", n.split), _ => format!("{:?}", n.hits) };
        let b = s.as_bytes(); let l = b.len().min(m); std::ptr::copy_nonoverlapping(b.as_ptr(), o, l); b.len()
    }
}
