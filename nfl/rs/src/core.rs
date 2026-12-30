//! Registers, memory and arithmetic shared by all converted routines.
use crate::sys::Sys;
pub const AX: usize = 0; pub const CX: usize = 1; pub const DX: usize = 2; pub const BX: usize = 3;
pub const SP: usize = 4; pub const BP: usize = 5; pub const SI: usize = 6; pub const DI: usize = 7;
pub const ES: usize = 0; pub const CS: usize = 1; pub const SS: usize = 2; pub const DS: usize = 3; pub const FS: usize = 4; pub const GS: usize = 5;

pub struct M {
    pub r: [u32; 8],
    pub s: [u16; 6],
    pub ip: u16,
    pub cf: bool, pub pf: bool, pub af: bool, pub zf: bool, pub sf: bool, pub of: bool,
    pub df: bool, pub iflag: bool,
    pub clk: u64,
    pub due: u64,
    pub mem: Vec<u8>,
    pub sys: Sys,
}

macro_rules! alu { ($add:ident,$adc:ident,$sub:ident,$sbb:ident,$logic:ident,$inc:ident,$dec:ident,$neg:ident,
    $shl:ident,$shr:ident,$sar:ident,$rol:ident,$ror:ident,$rcl:ident,$rcr:ident,$t:ty,$w:ty,$it:ty,$bits:expr) => {
    #[inline(always)] pub fn $logic(&mut self, r: $t) -> $t { self.cf = false; self.of = false; self.af = false; self.zf = r == 0; self.sf = (r as $it) < 0; self.pf = (r as u8).count_ones() & 1 == 0; r }
    #[inline(always)] pub fn $adc(&mut self, a: $t, b: $t, c: bool) -> $t {
        let w = a as $w + b as $w + c as $w; let r = w as $t;
        self.cf = w >> $bits != 0; self.of = ((a ^ r) & (b ^ r)) >> ($bits - 1) != 0; self.af = (a ^ b ^ r) & 16 != 0;
        self.zf = r == 0; self.sf = (r as $it) < 0; self.pf = (r as u8).count_ones() & 1 == 0; r }
    #[inline(always)] pub fn $add(&mut self, a: $t, b: $t) -> $t { self.$adc(a, b, false) }
    #[inline(always)] pub fn $sbb(&mut self, a: $t, b: $t, c: bool) -> $t {
        let r = a.wrapping_sub(b).wrapping_sub(c as $t);
        self.cf = (a as $w) < b as $w + c as $w; self.of = ((a ^ b) & (a ^ r)) >> ($bits - 1) != 0; self.af = (a ^ b ^ r) & 16 != 0;
        self.zf = r == 0; self.sf = (r as $it) < 0; self.pf = (r as u8).count_ones() & 1 == 0; r }
    #[inline(always)] pub fn $sub(&mut self, a: $t, b: $t) -> $t { self.$sbb(a, b, false) }
    #[inline(always)] pub fn $inc(&mut self, a: $t) -> $t { let c = self.cf; let r = self.$add(a, 1); self.cf = c; r }
    #[inline(always)] pub fn $dec(&mut self, a: $t) -> $t { let c = self.cf; let r = self.$sub(a, 1); self.cf = c; r }
    #[inline(always)] pub fn $neg(&mut self, a: $t) -> $t { self.$sub(0, a) }
    pub fn $shl(&mut self, a: $t, n: u8) -> $t { let n = n & 31; if n == 0 { return a; }
        let w = if n as u32 > $bits { 0 } else { (a as u64) << n }; let r = w as $t;
        self.cf = (w >> $bits) & 1 != 0; self.of = ((r >> ($bits - 1)) & 1 != 0) != self.cf; self.zf = r == 0; self.sf = (r as $it) < 0; self.pf = (r as u8).count_ones() & 1 == 0; self.af = false; r }
    pub fn $shr(&mut self, a: $t, n: u8) -> $t { let n = n & 31; if n == 0 { return a; }
        let r = ((a as u64) >> n) as $t; self.cf = ((a as u64) >> (n - 1)) & 1 != 0; self.of = (a >> ($bits - 1)) != 0;
        self.zf = r == 0; self.sf = (r as $it) < 0; self.pf = (r as u8).count_ones() & 1 == 0; self.af = false; r }
    pub fn $sar(&mut self, a: $t, n: u8) -> $t { let n = n & 31; if n == 0 { return a; }
        let x = a as $it as i64; let r = (x >> n) as $t; self.cf = (x >> (n - 1)) & 1 != 0; self.of = false;
        self.zf = r == 0; self.sf = (r as $it) < 0; self.pf = (r as u8).count_ones() & 1 == 0; self.af = false; r }
    pub fn $rol(&mut self, a: $t, n: u8) -> $t { let n = n & 31; if n == 0 { return a; } let r = a.rotate_left(n as u32 % $bits);
        self.cf = r & 1 != 0; self.of = (r >> ($bits - 1) != 0) != self.cf; r }
    pub fn $ror(&mut self, a: $t, n: u8) -> $t { let n = n & 31; if n == 0 { return a; } let r = a.rotate_right(n as u32 % $bits);
        self.cf = r >> ($bits - 1) != 0; self.of = ((r >> ($bits - 1)) ^ (r >> ($bits - 2))) & 1 != 0; r }
    pub fn $rcl(&mut self, a: $t, n: u8) -> $t { let n = n & 31; let mut r = a; for _ in 0..n { let c = r >> ($bits - 1) != 0; r = r << 1 | self.cf as $t; self.cf = c; }
        if n != 0 { self.of = (r >> ($bits - 1) != 0) != self.cf; } r }
    pub fn $rcr(&mut self, a: $t, n: u8) -> $t { let n = n & 31; let mut r = a; for _ in 0..n { let c = r & 1 != 0; r = r >> 1 | (self.cf as $t) << ($bits - 1); self.cf = c; }
        if n != 0 { self.of = ((r >> ($bits - 1)) ^ (r >> ($bits - 2))) & 1 != 0; } r }
} }

impl M {
    alu!(add8, adc8, sub8, sbb8, log8, inc8, dec8, neg8, shl8, shr8, sar8, rol8, ror8, rcl8, rcr8, u8, u16, i8, 8);
    alu!(add16, adc16, sub16, sbb16, log16, inc16, dec16, neg16, shl16, shr16, sar16, rol16, ror16, rcl16, rcr16, u16, u32, i16, 16);
    alu!(add32, adc32, sub32, sbb32, log32, inc32, dec32, neg32, shl32, shr32, sar32, rol32, ror32, rcl32, rcr32, u32, u64, i32, 32);

    #[inline(always)] pub fn w(&self, i: usize) -> u16 { self.r[i] as u16 }
    #[inline(always)] pub fn sw(&mut self, i: usize, v: u16) { self.r[i] = self.r[i] & 0xffff0000 | v as u32; }
    /// byte registers: al cl dl bl ah ch dh bh
    #[inline(always)] pub fn b(&self, i: usize) -> u8 { if i < 4 { self.r[i] as u8 } else { (self.r[i - 4] >> 8) as u8 } }
    #[inline(always)] pub fn sb(&mut self, i: usize, v: u8) { if i < 4 { self.r[i] = self.r[i] & 0xffffff00 | v as u32 } else { self.r[i - 4] = self.r[i - 4] & 0xffff00ff | (v as u32) << 8 } }
    #[inline(always)] pub fn lin(&self, s: usize, o: u16) -> usize { ((self.s[s] as usize) << 4) + o as usize }

    #[inline(always)] pub fn p8(&mut self, a: usize) -> u8 { if a & 0xe0000 == 0xa0000 { return self.vread(a); } self.mem[a] }
    #[inline(always)] pub fn p16(&mut self, a: usize) -> u16 { if a & 0xe0000 == 0xa0000 { return self.vread(a) as u16 | (self.vread(a + 1) as u16) << 8; } u16::from_le_bytes([self.mem[a], self.mem[a + 1]]) }
    #[inline(always)] pub fn p32(&mut self, a: usize) -> u32 { self.p16(a) as u32 | (self.p16(a + 2) as u32) << 16 }
    #[inline(always)] pub fn q8(&mut self, a: usize, v: u8) { if a & 0xe0000 == 0xa0000 { return self.vwrite(a, v); } self.mem[a] = v; }
    #[inline(always)] pub fn q16(&mut self, a: usize, v: u16) { if a & 0xe0000 == 0xa0000 { self.vwrite(a, v as u8); return self.vwrite(a + 1, (v >> 8) as u8); } let b = v.to_le_bytes(); self.mem[a] = b[0]; self.mem[a + 1] = b[1]; }
    #[inline(always)] pub fn q32(&mut self, a: usize, v: u32) { self.q16(a, v as u16); self.q16(a + 2, (v >> 16) as u16); }
    #[inline(always)] pub fn l8(&mut self, s: usize, o: u16) -> u8 { let a = self.lin(s, o); self.p8(a) }
    #[inline(always)] pub fn l16(&mut self, s: usize, o: u16) -> u16 { let a = self.lin(s, o); self.p16(a) }
    #[inline(always)] pub fn l32(&mut self, s: usize, o: u16) -> u32 { let a = self.lin(s, o); self.p32(a) }
    #[inline(always)] pub fn s8(&mut self, s: usize, o: u16, v: u8) { let a = self.lin(s, o); self.q8(a, v) }
    #[inline(always)] pub fn s16(&mut self, s: usize, o: u16, v: u16) { let a = self.lin(s, o); self.q16(a, v) }
    #[inline(always)] pub fn s32(&mut self, s: usize, o: u16, v: u32) { let a = self.lin(s, o); self.q32(a, v) }
    #[inline(always)] pub fn push(&mut self, v: u16) { let sp = self.w(SP).wrapping_sub(2); self.sw(SP, sp); self.s16(SS, sp, v); }
    #[inline(always)] pub fn pop(&mut self) -> u16 { let sp = self.w(SP); let v = self.l16(SS, sp); self.sw(SP, sp.wrapping_add(2)); v }
    pub fn push32(&mut self, v: u32) { self.push((v >> 16) as u16); self.push(v as u16); }
    pub fn pop32(&mut self) -> u32 { let l = self.pop() as u32; l | (self.pop() as u32) << 16 }
    pub fn pusha(&mut self) { let sp = self.w(SP); for i in 0..8 { let v = if i == 4 { sp } else { self.w(i) }; self.push(v); } }
    pub fn popa(&mut self) { for i in (0..8).rev() { let v = self.pop(); if i != 4 { self.sw(i, v); } } }
    pub fn pushad(&mut self) { let sp = self.r[SP]; for i in 0..8 { let v = if i == 4 { sp } else { self.r[i] }; self.push32(v); } }
    pub fn popad(&mut self) { for i in (0..8).rev() { let v = self.pop32(); if i != 4 { self.r[i] = v; } } }
    pub fn flags(&self) -> u16 { 0x2 | self.cf as u16 | (self.pf as u16) << 2 | (self.af as u16) << 4 | (self.zf as u16) << 6 | (self.sf as u16) << 7 | (self.iflag as u16) << 9 | (self.df as u16) << 10 | (self.of as u16) << 11 }
    pub fn set_flags(&mut self, f: u16) { self.cf = f & 1 != 0; self.pf = f & 4 != 0; self.af = f & 16 != 0; self.zf = f & 64 != 0; self.sf = f & 128 != 0; self.iflag = f & 512 != 0; self.df = f & 1024 != 0; self.of = f & 2048 != 0; }
    pub fn lahf(&mut self) { let f = self.flags() as u8; self.sb(4, f); }
    pub fn sahf(&mut self) { let f = self.b(4) as u16; let k = self.flags() & 0xff00; self.set_flags(k | f); }

    pub fn mul8(&mut self, v: u8) { let r = self.b(0) as u16 * v as u16; self.sw(AX, r); self.cf = r > 255; self.of = self.cf; }
    pub fn mul16(&mut self, v: u16) { let r = self.w(AX) as u32 * v as u32; self.sw(AX, r as u16); self.sw(DX, (r >> 16) as u16); self.cf = r > 0xffff; self.of = self.cf; }
    pub fn mul32(&mut self, v: u32) { let r = self.r[AX] as u64 * v as u64; self.r[AX] = r as u32; self.r[DX] = (r >> 32) as u32; self.cf = r >> 32 != 0; self.of = self.cf; }
    pub fn imul8(&mut self, v: u8) { let r = self.b(0) as i8 as i16 * v as i8 as i16; self.sw(AX, r as u16); self.cf = r != r as i8 as i16; self.of = self.cf; }
    pub fn imul16(&mut self, v: u16) { let r = self.w(AX) as i16 as i32 * v as i16 as i32; self.sw(AX, r as u16); self.sw(DX, (r >> 16) as u16); self.cf = r != r as i16 as i32; self.of = self.cf; }
    pub fn imul32(&mut self, v: u32) { let r = self.r[AX] as i32 as i64 * v as i32 as i64; self.r[AX] = r as u32; self.r[DX] = (r >> 32) as u32; self.cf = r != r as i32 as i64; self.of = self.cf; }
    pub fn imul2(&mut self, a: u16, b: u16) -> u16 { let r = a as i16 as i32 * b as i16 as i32; self.cf = r != r as i16 as i32; self.of = self.cf; r as u16 }
    pub fn imul2l(&mut self, a: u32, b: u32) -> u32 { let r = a as i32 as i64 * b as i32 as i64; self.cf = r != r as i32 as i64; self.of = self.cf; r as u32 }
    pub fn div8(&mut self, v: u8) { let a = self.w(AX); if v == 0 || a / v as u16 > 255 { return self.div_error(); } self.sb(0, (a / v as u16) as u8); self.sb(4, (a % v as u16) as u8); }
    pub fn div16(&mut self, v: u16) { let a = (self.w(DX) as u32) << 16 | self.w(AX) as u32; if v == 0 || a / v as u32 > 0xffff { return self.div_error(); } self.sw(AX, (a / v as u32) as u16); self.sw(DX, (a % v as u32) as u16); }
    pub fn div32(&mut self, v: u32) { let a = (self.r[DX] as u64) << 32 | self.r[AX] as u64; if v == 0 || a / v as u64 > 0xffffffff { return self.div_error(); } self.r[AX] = (a / v as u64) as u32; self.r[DX] = (a % v as u64) as u32; }
    pub fn idiv8(&mut self, v: u8) { let a = self.w(AX) as i16 as i32; let v = v as i8 as i32; if v == 0 || a / v > 127 || a / v < -128 { return self.div_error(); } self.sb(0, (a / v) as u8); self.sb(4, (a % v) as u8); }
    pub fn idiv16(&mut self, v: u16) { let a = ((self.w(DX) as u32) << 16 | self.w(AX) as u32) as i32 as i64; let v = v as i16 as i64; if v == 0 || a / v > 32767 || a / v < -32768 { return self.div_error(); } self.sw(AX, (a / v) as u16); self.sw(DX, (a % v) as u16); }
    pub fn idiv32(&mut self, v: u32) { let a = ((self.r[DX] as u64) << 32 | self.r[AX] as u64) as i64 as i128; let v = v as i32 as i128; if v == 0 || a / v > i32::MAX as i128 || a / v < i32::MIN as i128 { return self.div_error(); } self.r[AX] = (a / v) as u32; self.r[DX] = (a % v) as u32; }
    fn div_error(&mut self) { panic!("divide error at {:04x}:{:04x} clk {}", self.s[CS], self.ip, self.clk); }
    pub fn aam(&mut self, n: u8) { let a = self.b(0); self.sb(4, a / n); let r = self.log8(a % n); self.sb(0, r); }
    pub fn aad(&mut self, n: u8) { let r = self.b(0).wrapping_add(self.b(4).wrapping_mul(n)); let r = self.log8(r); self.sw(AX, r as u16); }
    pub fn daa(&mut self) { let old = self.b(0); let c = self.cf; let mut a = old; let mut nc = false;
        if old & 15 > 9 || self.af { nc = c || old > 0xf9; a = a.wrapping_add(6); self.af = true; } else { self.af = false; }
        if old > 0x99 || c { a = a.wrapping_add(0x60); nc = true; }
        let af = self.af; let a = self.log8(a); self.af = af; self.cf = nc; self.sb(0, a); }
    pub fn cond(&self, c: u8) -> bool { let r = match c >> 1 { 0 => self.of, 1 => self.cf, 2 => self.zf, 3 => self.cf || self.zf, 4 => self.sf, 5 => self.pf, 6 => self.sf != self.of, _ => self.zf || self.sf != self.of }; r != (c & 1 != 0) }

    // string operations; sz 1, 2 or 4
    #[inline] pub fn dstep(&self, sz: u16) -> u16 { if self.df { 0u16.wrapping_sub(sz) } else { sz } }
    pub fn movs(&mut self, seg: usize, sz: u16) { let (s, d) = (self.w(SI), self.w(DI)); for i in 0..sz { let v = self.l8(seg, s.wrapping_add(i)); self.s8(ES, d.wrapping_add(i), v); } let k = self.dstep(sz); self.sw(SI, s.wrapping_add(k)); self.sw(DI, d.wrapping_add(k)); }
    pub fn stos(&mut self, sz: u16) { let d = self.w(DI); match sz { 1 => { let v = self.b(0); self.s8(ES, d, v) } 2 => { let v = self.w(AX); self.s16(ES, d, v) } _ => { let v = self.r[AX]; self.s32(ES, d, v) } } let k = self.dstep(sz); self.sw(DI, d.wrapping_add(k)); }
    pub fn lods(&mut self, seg: usize, sz: u16) { let s = self.w(SI); match sz { 1 => { let v = self.l8(seg, s); self.sb(0, v) } 2 => { let v = self.l16(seg, s); self.sw(AX, v) } _ => { let v = self.l32(seg, s); self.r[AX] = v } } let k = self.dstep(sz); self.sw(SI, s.wrapping_add(k)); }
    pub fn scas(&mut self, sz: u16) { let d = self.w(DI); if sz == 1 { let v = self.l8(ES, d); let a = self.b(0); self.sub8(a, v); } else { let v = self.l16(ES, d); let a = self.w(AX); self.sub16(a, v); } let k = self.dstep(sz); self.sw(DI, d.wrapping_add(k)); }
    pub fn cmps(&mut self, seg: usize, sz: u16) { let (s, d) = (self.w(SI), self.w(DI)); if sz == 1 { let a = self.l8(seg, s); let b = self.l8(ES, d); self.sub8(a, b); } else { let a = self.l16(seg, s); let b = self.l16(ES, d); self.sub16(a, b); } let k = self.dstep(sz); self.sw(SI, s.wrapping_add(k)); self.sw(DI, d.wrapping_add(k)); }
    pub fn rep_movs(&mut self, seg: usize, sz: u16) { let mut n = self.w(CX); while n != 0 { self.movs(seg, sz); n -= 1; } self.sw(CX, 0); }
    pub fn rep_stos(&mut self, sz: u16) { let mut n = self.w(CX); while n != 0 { self.stos(sz); n -= 1; } self.sw(CX, 0); }
    pub fn rep_scas(&mut self, sz: u16, z: bool) { while self.w(CX) != 0 { let n = self.w(CX) - 1; self.sw(CX, n); self.scas(sz); if self.zf != z { break; } } }
    pub fn rep_cmps(&mut self, seg: usize, sz: u16, z: bool) { while self.w(CX) != 0 { let n = self.w(CX) - 1; self.sw(CX, n); self.cmps(seg, sz); if self.zf != z { break; } } }
}
