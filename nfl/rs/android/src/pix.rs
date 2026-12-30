//! Places on the game's text screen and its letters.
#[derive(Clone, Copy, PartialEq, Debug, Default)] pub struct Rect { pub x: i32, pub y: i32, pub w: i32, pub h: i32 }
pub fn rect(x: i32, y: i32, w: i32, h: i32) -> Rect { Rect { x, y, w, h } }
/// the sixteen colours of the text screen, softened for a dark background
pub const C16: [u32; 16] = [0x20262e, 0x4d7de0, 0x35b36a, 0x2fb5c4, 0xe0554d, 0xb86ad9, 0xe08a35, 0xc6ced8, 0x7d8794, 0x7ba2ff, 0x5fe08f, 0x6fe3f0, 0xff8077, 0xe08cff, 0xffd84d, 0xffffff];
/// from the letters of the text screen to those of the program and back
pub fn cp(c: char) -> u8 { match c { '\0'..='~' => c as u8, '¢' => 155, '½' => 171, '║' => 186, '═' => 205, '╔' => 201, '╗' => 187, '╚' => 200, '╝' => 188, _ => b'?' } }
pub fn uncp(b: u8) -> char { match b { 32..=126 => b as char, 155 => '¢', 171 => '½', _ => ' ' } }
