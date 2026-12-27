//! The game's own 4 GB of addresses, of which only the parts in use are really there.
use std::collections::{BTreeMap, HashMap};
pub unsafe fn reserve() -> *mut u8 { let p = libc::mmap(std::ptr::null_mut(), (1usize << 32) + 0x10000, libc::PROT_NONE, libc::MAP_PRIVATE | libc::MAP_ANONYMOUS | libc::MAP_NORESERVE, -1, 0); assert!(p != libc::MAP_FAILED, "no room for addresses"); p as *mut u8 }
pub unsafe fn open(m: *mut u8, a: u32, n: u32) { let e = (a as usize + n as usize + 0x3fff) & !0x3fff; let a = a as usize & !0x3fff; assert_eq!(libc::mprotect(m.add(a) as _, e - a, libc::PROT_READ | libc::PROT_WRITE), 0) }
pub const HEAP: (u32, u32) = (0x1000_0000, 0x6000_0000);
/// room for the game's data: small pieces by size, large ones by place
pub struct Heap { m: *mut u8, bins: Vec<Vec<u32>>, free: BTreeMap<u32, u32>, pub size: HashMap<u32, u32>, next: u32, end: u32, pub used: usize }
const SMALL: u32 = 4096;
impl Heap {
    pub fn new(m: *mut u8) -> Heap { unsafe { open(m, HEAP.0, HEAP.1) } Heap { m, bins: vec![vec![]; (SMALL / 16 + 1) as usize], free: [(HEAP.0, HEAP.1)].into(), size: HashMap::new(), next: 0, end: 0, used: 0 } }
    fn large(&mut self, n: u32, align: u32) -> u32 {
        let mut hit = None;
        for (&a, &k) in &self.free { let b = (a + align - 1) & !(align - 1); if k >= n + (b - a) { hit = Some((a, k, b)); break } }
        let Some((a, k, b)) = hit else { return 0 };
        self.free.remove(&a); if b > a { self.free.insert(a, b - a); } if a + k > b + n { self.free.insert(b + n, a + k - b - n); } b
    }
    pub fn get(&mut self, n: u32, zero: bool) -> u32 {
        let k = (n.max(1) + 15) & !15; if k > 0x5000_0000 { return 0 }
        let a = if k <= SMALL { if let Some(a) = self.bins[(k / 16) as usize].pop() { a } else { if self.next + k > self.end { let b = self.large(0x10000, 0x10000); if b == 0 { return 0 } self.next = b; self.end = b + 0x10000 } let a = self.next; self.next += k; a } } else { self.large((k + 0xfff) & !0xfff, 0x1000) };
        if a == 0 { return 0 } self.size.insert(a, n); self.used += k as usize;
        if zero { unsafe { std::ptr::write_bytes(self.m.add(a as usize), 0, k as usize) } } a
    }
    pub fn pages(&mut self, n: u32) -> u32 { let k = (n + 0xffff) & !0xffff; let a = self.large(k, 0x10000); if a != 0 { self.size.insert(a, k); self.used += k as usize; unsafe { std::ptr::write_bytes(self.m.add(a as usize), 0, k as usize) } } a }
    pub fn put(&mut self, a: u32) -> bool {
        let Some(n) = self.size.remove(&a) else { return false }; let k = (n.max(1) + 15) & !15; self.used -= k as usize;
        if k <= SMALL { self.bins[(k / 16) as usize].push(a); return true }
        let mut a = a; let mut k = (k + 0xfff) & !0xfff;
        if let Some((&b, &j)) = self.free.range(..a).next_back() { if b + j == a { self.free.remove(&b); a = b; k += j } }
        if let Some(&j) = self.free.get(&(a + k)) { self.free.remove(&(a + k)); k += j }
        self.free.insert(a, k); true
    }
    pub fn change(&mut self, a: u32, n: u32, zero: bool) -> u32 { if a == 0 { return self.get(n, zero) } let Some(&o) = self.size.get(&a) else { return 0 }; if (o.max(1) + 15) & !15 >= n && o <= n * 2 + 64 { self.size.insert(a, n); let (x, y) = ((o.max(1) + 15) & !15, (n.max(1) + 15) & !15); if x == y { return a } self.size.insert(a, o); } let b = self.get(n, zero); if b != 0 { unsafe { std::ptr::copy_nonoverlapping(self.m.add(a as usize), self.m.add(b as usize), o.min(n) as usize) } self.put(a); } b }
}
