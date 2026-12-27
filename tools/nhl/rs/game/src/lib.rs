// The game: its own rules turned into Rust, with the picture and pads around them.
#![no_std]
extern crate alloc;
pub mod look; pub mod led;
pub mod machine; pub mod own; pub mod calls; pub mod video; pub mod sound;
pub mod p0; pub mod p1; pub mod p2; pub mod p3; pub mod p4; pub mod p5; pub mod p6; pub mod p7;
pub use machine::*; pub use calls::*;
pub use p0::*; pub use p1::*; pub use p2::*; pub use p3::*; pub use p4::*; pub use p5::*; pub use p6::*; pub use p7::*;
