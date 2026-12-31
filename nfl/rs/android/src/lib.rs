//! NFL Challenge for Android: the converted game (crate nfl) with a surface made for touch and controllers.
pub mod app; pub mod book; pub mod crew; pub mod field; pub mod game; pub mod gfx; pub mod gles; pub mod kick; pub mod sound; pub mod scout; pub mod ear; pub mod pix; pub mod read; pub mod scan; pub mod season; pub mod leap; pub mod ui; mod java;
#[cfg(target_os = "android")] mod leftover;
#[cfg(feature = "desk")] #[path = "../desk/egl.rs"] pub mod egl;
/// year, month, day, second of the day, by the tablet's clock
pub fn now() -> (u32, u32, u32, u32) { unsafe { let mut t = 0; libc::time(&mut t); let mut m: libc::tm = std::mem::zeroed(); libc::localtime_r(&t, &mut m); (m.tm_year as u32 + 1900, m.tm_mon as u32 + 1, m.tm_mday as u32, (m.tm_hour * 3600 + m.tm_min * 60 + m.tm_sec) as u32) } }
/// how much faster than life a trial on a computer goes
#[cfg(feature = "desk")] pub fn pace() -> f64 { std::env::var("PACE").ok().and_then(|v| v.parse().ok()).unwrap_or(1.) }
