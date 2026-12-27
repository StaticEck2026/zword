//! Digger T. Rock with a new picture: what the game remembers, drawn anew. Needs no system library.
#![no_std]
extern crate alloc;
pub mod art;
pub mod cave;
pub mod view;
pub mod figures;
pub mod life;
pub mod hud;
pub mod pads;
pub mod pages;
pub mod soft;
pub use digger_game::{play, Figure, Host, Input, Screen, Sound, Synth};
pub(crate) mod prelude {
    pub use alloc::{format, string::{String, ToString}, vec, vec::Vec};
    /// what numbers with a point can do without a system library
    #[allow(dead_code)]
    pub trait Sums { fn sin(self) -> f32; fn cos(self) -> f32; fn sqrt(self) -> f32; fn round(self) -> f32; fn floor(self) -> f32; fn ceil(self) -> f32; fn fract(self) -> f32; fn powi(self, n: i32) -> f32; fn rem_euclid(self, o: f32) -> f32; }
    impl Sums for f32 {
        fn sin(self) -> f32 { libm::sinf(self) }
        fn cos(self) -> f32 { libm::cosf(self) }
        fn sqrt(self) -> f32 { libm::sqrtf(self) }
        fn round(self) -> f32 { libm::roundf(self) }
        fn floor(self) -> f32 { libm::floorf(self) }
        fn ceil(self) -> f32 { libm::ceilf(self) }
        fn fract(self) -> f32 { self - libm::truncf(self) }
        fn powi(self, n: i32) -> f32 { (0..n).fold(1.0, |v, _| v * self) }
        fn rem_euclid(self, o: f32) -> f32 { let r = self % o; if r < 0.0 { r + o } else { r } }
    }
}
