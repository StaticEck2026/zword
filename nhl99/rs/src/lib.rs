//! NHL 99, native: the game's own rules as Rust, everything around them written by hand.
pub use cpu;
pub mod sys;
pub mod gfx;
pub mod gl; pub mod hall; pub mod screen;
pub mod snd;
pub use game as code;
