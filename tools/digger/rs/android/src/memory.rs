//! What a C library would otherwise bring along: memory for boxes and lists, and copying.
use core::alloc::{GlobalAlloc, Layout};
use core::cell::UnsafeCell;

/// The game needs about 60 MB with its scenery and only one thread asks for it. Pieces are handed out in sizes of 2, 4, 8 ...
/// and a piece that is given back waits in the list for its size.
const ROOM: usize = 192 << 20;
#[repr(align(4096))]
struct Heap(UnsafeCell<[u8; ROOM]>, UnsafeCell<usize>, UnsafeCell<[*mut u8; 32]>);
unsafe impl Sync for Heap {}
#[global_allocator]
static HEAP: Heap = Heap(UnsafeCell::new([0; ROOM]), UnsafeCell::new(0), UnsafeCell::new([core::ptr::null_mut(); 32]));

/// How much was ever in use at once, for the test bench.
#[allow(dead_code)]
pub fn used() -> usize { unsafe { *HEAP.1.get() } }

fn size(l: &Layout) -> usize { l.size().max(l.align()).max(16).next_power_of_two() }
unsafe impl GlobalAlloc for Heap {
    unsafe fn alloc(&self, l: Layout) -> *mut u8 {
        let n = size(&l);
        let list = (self.2.get() as *mut *mut u8).add(n.trailing_zeros() as usize);
        if !(*list).is_null() {
            let p = *list;
            *list = *(p as *mut *mut u8);
            return p;
        }
        let used = &mut *self.1.get();
        let at = (*used + l.align() - 1 & !(l.align() - 1)).next_multiple_of(16);
        if l.align() > 4096 || at + n > ROOM { return core::ptr::null_mut() }
        *used = at + n;
        (self.0.get() as *mut u8).add(at)
    }
    unsafe fn dealloc(&self, p: *mut u8, l: Layout) {
        let list = (self.2.get() as *mut *mut u8).add(size(&l).trailing_zeros() as usize);
        *(p as *mut *mut u8) = *list;
        *list = p;
    }
}
