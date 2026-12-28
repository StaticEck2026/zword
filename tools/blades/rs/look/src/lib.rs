//! Blades of Steel with a new picture: what the game remembers, drawn anew. Needs no system library.
#![no_std]
extern crate alloc;
pub mod art;
pub mod rink;
pub mod men;
pub mod doll;
pub mod pix;
pub mod keeper;
pub mod boards;
pub mod led;
pub mod net;
pub mod sky;
pub mod lines;
pub mod show;
pub mod body;
pub mod brawl;
pub mod room;
pub mod layers;
pub mod moves;
pub mod board;
pub mod view;
pub mod scene;
pub use blades_game::{Event, play, play_as, Figure, Host, Input, Screen, Sound, Synth};
pub(crate) mod prelude {
    pub use alloc::{format, string::{String, ToString}, vec, vec::Vec};
    /// what numbers with a point can do without a system library
    #[allow(dead_code)]
    pub trait Sums { fn sin(self) -> f32; fn cos(self) -> f32; fn sqrt(self) -> f32; fn round(self) -> f32; fn floor(self) -> f32; fn atan2(self, x: f32) -> f32; fn ceil(self) -> f32; fn fract(self) -> f32; fn powi(self, n: i32) -> f32; fn rem_euclid(self, o: f32) -> f32; }
    impl Sums for f32 {
        fn sin(self) -> f32 { libm::sinf(self) }
        fn cos(self) -> f32 { libm::cosf(self) }
        fn sqrt(self) -> f32 { libm::sqrtf(self) }
        fn round(self) -> f32 { libm::roundf(self) }
        fn atan2(self, x: f32) -> f32 { libm::atan2f(self, x) }
        fn floor(self) -> f32 { libm::floorf(self) }
        fn ceil(self) -> f32 { libm::ceilf(self) }
        fn fract(self) -> f32 { self - libm::truncf(self) }
        fn powi(self, n: i32) -> f32 { (0..n).fold(1.0, |v, _| v * self) }
        fn rem_euclid(self, o: f32) -> f32 { let r = self % o; if r < 0.0 { r + o } else { r } }
    }
}
