//! Entering routines, interrupts and returning from them.
use crate::core::*;
impl M {
    /// software interrupt or timer tick
    pub fn int(&mut self, n: u8) {
        let o = self.p16(n as usize * 4); let s = self.p16(n as usize * 4 + 2);
        if s == 0xf000 { return self.native((o / 4) as u8); }
        let f = self.flags(); self.push(f); let (c, i) = (self.s[CS], self.ip); self.push(c); self.push(i); let sp = self.w(SP);
        self.iflag = false; self.s[CS] = s; self.ip = o; self.go(c, i, sp.wrapping_add(6));
    }
    /// a jump that lands in the BIOS (old interrupt handler kept by the game)
    pub fn bios(&mut self) { let n = (self.ip / 4) as u8; self.native(n); let i = self.pop(); let c = self.pop(); let f = self.pop(); let (cf, zf) = (self.cf, self.zf); self.set_flags(f); if n != 8 && n != 0x1c { self.cf = cf; self.zf = zf; } self.ip = i; self.s[CS] = c; }

    /// a block of a routine begins: keep the place and the game's own clock
    #[inline(always)] pub fn at(&mut self, ip: u16, n: u64) { self.ip = ip; self.clk += n; if self.clk >= self.due { self.service(); } }
    /// constants that the tuning file may have changed are read where the program keeps them
    #[inline] pub fn k8(&self, o: u16) -> u8 { self.mem[((self.s[CS] as usize) << 4) + o as usize] }
    #[inline] pub fn k16(&self, o: u16) -> u16 { self.k8(o) as u16 | (self.k8(o.wrapping_add(1)) as u16) << 8 }
    #[inline] pub fn k32(&self, o: u16) -> u32 { self.k16(o) as u32 | (self.k16(o.wrapping_add(2)) as u32) << 16 }
    pub fn lost(&self, ip: u16) -> ! { panic!("no way on at {:04x}:{:04x}", self.s[CS], ip) }
    #[inline(always)] pub fn spot(&self) -> (u16, u16, u16) { (self.s[CS], self.s[SS], self.w(SP)) }
    pub fn shld16(&mut self, a: u16, b: u16, n: u8) -> u16 { let v = a << n | b >> (16 - n); self.log16(v); self.cf = a >> (16 - n) & 1 != 0; v }
    pub fn shrd16(&mut self, a: u16, b: u16, n: u8) -> u16 { let v = a >> n | b << (16 - n); self.log16(v); self.cf = a >> (n - 1) & 1 != 0; v }
    pub fn shld32(&mut self, a: u32, b: u32, n: u8) -> u32 { let v = a << n | b >> (32 - n); self.log32(v); self.cf = a >> (32 - n) & 1 != 0; v }
    pub fn shrd32(&mut self, a: u32, b: u32, n: u8) -> u32 { let v = a >> n | b << (32 - n); self.log32(v); self.cf = a >> (n - 1) & 1 != 0; v }
}
#[cfg(not(feature = "reference"))]
impl M {
    /// After a call: false when the routine came back here. A routine may also have left by a jump
    /// (then that is followed) or have gone further up (true: this one ends too).
    #[inline(always)] pub fn back(&mut self, q: (u16, u16, u16), ret: u16) -> bool { if self.ip == ret && self.s[CS] == q.0 { return false; } self.back2(q, ret) }
    #[inline(never)] fn back2(&mut self, q: (u16, u16, u16), ret: u16) -> bool { loop { if self.ip == ret && self.s[CS] == q.0 { return false; } if self.s[SS] == q.1 && (self.w(SP).wrapping_sub(q.2) as i16) > 0 { return true; } self.dispatch(); } }
    /// go on at cs:ip
    pub fn dispatch(&mut self) {
        let (cs, ip) = (self.s[CS], self.ip); if cs == 0xf000 { return self.bios(); }
        let a = ((cs as usize) << 4) + ip as usize;
        for &(s, l, u, o) in &self.sys.parts { if a >= s && a < s + l { let off = (a - s) as u32 + o; let t = crate::gen::PARTS[u].2; let mut i = t.partition_point(|e| e.0 < off);
            while i < t.len() && t[i].0 == off { let e = &t[i]; if e.1 == cs && (e.2 == 255 || self.mem[a + e.2 as usize] == e.3) { return e.4(self, e.5); } i += 1; }
            panic!("no routine for {:04x}:{:04x}, part {} {:x}, bytes {:02x?}", cs, ip, u, off, &self.mem[a..a + 12]); } }
        panic!("no program part at {:04x}:{:04x}", cs, ip);
    }
    pub fn go(&mut self, c: u16, i: u16, sp: u16) { while !(self.s[CS] == c && self.ip == i && self.w(SP) == sp) { self.dispatch(); } }
    pub fn run(&mut self) { loop { self.dispatch(); } }
    /// software interrupt inside a routine; true: it went further up
    pub fn sint(&mut self, n: u8, ret: u16) -> bool {
        let (o, s) = (self.p16(n as usize * 4), self.p16(n as usize * 4 + 2)); if s == 0xf000 { self.native((o / 4) as u8); return false; }
        let q = self.spot(); let f = self.flags(); self.push(f); self.push(q.0); self.push(ret); self.iflag = false; self.s[CS] = s; self.ip = o; self.dispatch(); self.back(q, ret)
    }
    pub fn check(&mut self, ip: u16, b: &[u8], var: &[usize]) { let a = ((self.s[CS] as usize) << 4) + ip as usize; for (i, x) in b.iter().enumerate() { if self.mem[a + i] != *x && !var.contains(&i) { panic!("changed code at {:04x}:{:04x}+{}: {:02x} not {:02x}", self.s[CS], ip, i, self.mem[a + i], x); } } }
}
