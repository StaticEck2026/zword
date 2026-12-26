//! The look of an old television: a curved picture tube, dark lines between the rows of dots, shaded corners, and the buttons that switch this and the soft distance.
//! The idea and the strength of the curve are those of the CRT mode in github.com/GOROman/famicom-rf-hackrf-decoder (MIT licence).
use sdl2::{pixels::{Color, PixelFormatEnum}, rect::Rect, render::{BlendMode, Canvas, Texture, TextureCreator}, sys, video::{Window, WindowContext}};

const CURVE: f64 = 0.055;
const ACROSS: usize = 32;
const DOWN: usize = 18;
/// Where a point of the flat picture (-1 to 1) is seen: this many times as far from the middle.
fn inward(x: f64, y: f64) -> f64 { let mut f = 1.0; for _ in 0..24 { f = 1.0 / (1.0 + CURVE * (x * x + y * y) * f * f) } f }

/// How dark each dot of the screen gets (0 to 255), and which dot of the picture is seen there.
fn shade(w: usize, h: usize, columns: usize, rows: usize) -> (Vec<u8>, Vec<u32>) {
    let wide = columns as f64 / rows as f64;
    let (mut a, mut from) = (vec![0; w * h], vec![0; w * h]);
    let edge = inward(1.0, 0.0);
    // where a row has only two or three dots of the screen, strong lines would shimmer
    let deep = 0.36 * ((h as f64 / rows as f64 - 1.0) / 2.0).clamp(0.0, 1.0);
    let (corner, dot) = (0.07, 2.0 / h as f64);
    for y in 0..h.div_ceil(2) {
        let ny = (2.0 * y as f64 + 1.0 - h as f64) / h as f64 * edge;
        for x in 0..w.div_ceil(2) {
            let nx = (2.0 * x as f64 + 1.0 - w as f64) / w as f64 * edge;
            let r2 = nx * nx + ny * ny;
            let f = 1.0 + CURVE * r2;
            let (sx, sy) = (-nx * f, -ny * f);
            let (qx, qy) = (((sx - 1.0) * wide + corner).max(0.0), (sy - 1.0 + corner).max(0.0));
            let inside = (0.5 - (qx.hypot(qy) - corner) / dot).clamp(0.0, 1.0);
            let row = (1.0 - sy) * 0.5 * rows as f64;
            let z = 2.0 * (row - row.floor() - 0.5).abs();
            let v = (255.5 - 255.0 * (1.0 - deep * z * z) * (1.0 - 0.10 * r2 * r2) * inside) as u8;
            // all four quarters are alike
            let (c, r) = (((((1.0 - sx) * 0.5 * columns as f64).max(0.0)) as usize).min(columns - 1), (row.max(0.0) as usize).min(rows - 1));
            for (yy, r) in [(y, r), (h - 1 - y, rows - 1 - r)] { for (xx, c) in [(x, c), (w - 1 - x, columns - 1 - c)] { a[yy * w + xx] = v; from[yy * w + xx] = (r * columns + c) as u32 } }
        }
    }
    (a, from)
}

pub struct Tube<'a> { maker: &'a TextureCreator<WindowContext>, dark: Option<Texture<'a>>, size: (u32, u32, usize), corners: Vec<i32>, darkness: Vec<u8>, from: Vec<u32>, by_hand: bool }
impl<'a> Tube<'a> {
    /// `by_hand`: there is no graphics chip. SDL's own drawing of curved pictures would lose whole rows of dots then, so every dot is looked up here.
    pub fn new(maker: &'a TextureCreator<WindowContext>, by_hand: bool) -> Tube<'a> {
        let mut corners = Vec::new();
        for y in 0..DOWN { for x in 0..ACROSS { let i = (y * (ACROSS + 1) + x) as i32; let n = ACROSS as i32 + 1; corners.extend([i, i + 1, i + n, i + 1, i + n + 1, i + n]) } }
        Tube { maker, dark: None, size: (0, 0, 0), corners, darkness: Vec::new(), from: Vec::new(), by_hand }
    }
    /// `behind`: what is seen through the empty places of the picture; `dot`: both together, dot by dot
    pub fn draw(&mut self, canvas: &mut Canvas<Window>, behind: Option<&Texture>, picture: &Texture, dot: &dyn Fn(usize) -> u32, wide: usize, high: usize, to: Rect) -> Result<(), String> {
        let (w, h) = to.size();
        if self.size != (w, h, high) || self.dark.is_none() {
            self.dark = None;
            let (a, from) = shade(w as usize, h as usize, wide, high);
            if self.by_hand {
                self.dark = Some(self.maker.create_texture_streaming(PixelFormatEnum::ARGB8888, w, h).map_err(|e| e.to_string())?);
                (self.darkness, self.from) = (a, from);
            } else {
                let mut t = self.maker.create_texture_static(PixelFormatEnum::ARGB8888, w, h).map_err(|e| e.to_string())?;
                let dots: Vec<u8> = a.iter().flat_map(|&v| ((v as u32) << 24).to_ne_bytes()).collect();
                t.update(None, &dots, w as usize * 4).map_err(|e| e.to_string())?;
                t.set_blend_mode(BlendMode::Blend);
                self.dark = Some(t);
            }
            self.size = (w, h, high);
        }
        if self.by_hand {
            let (w, dark, from) = (w as usize, &self.darkness, &self.from);
            let dots: Vec<u32> = (0..wide * high).map(dot).collect();
            let t = self.dark.as_mut().unwrap();
            t.with_lock(None, |out, pitch| {
                for ((line, dark), from) in out.chunks_mut(pitch).zip(dark.chunks(w)).zip(from.chunks(w)) {
                    for ((o, &v), &i) in line.chunks_exact_mut(4).zip(dark).zip(from) {
                        // red and blue at once, green by itself; 256 is all the light
                        let (c, l) = (dots[i as usize], 256 - v as u32 - (v as u32 >> 7));
                        o.copy_from_slice(&(0xff00_0000 | (c & 0xff00ff) * l >> 8 & 0xff00ff | (c & 0xff00) * l >> 8 & 0xff00).to_ne_bytes());
                    }
                }
            })?;
            return canvas.copy(t, None, to);
        }
        let edge = inward(1.0, 0.0);
        let mut net = Vec::with_capacity((ACROSS + 1) * (DOWN + 1));
        for b in 0..=DOWN {
            for a in 0..=ACROSS {
                let (u, v) = (a as f64 / ACROSS as f64, b as f64 / DOWN as f64);
                let (x, y) = (2.0 * u - 1.0, 2.0 * v - 1.0);
                let f = inward(x, y) / edge;
                net.push(sys::SDL_Vertex {
                    position: sys::SDL_FPoint { x: (to.x() as f64 + w as f64 / 2.0 * (1.0 + x * f)) as f32, y: (to.y() as f64 + h as f64 / 2.0 * (1.0 + y * f)) as f32 },
                    color: sys::SDL_Color { r: 255, g: 255, b: 255, a: 255 }, tex_coord: sys::SDL_FPoint { x: u as f32, y: v as f32 },
                });
            }
        }
        // the lists live until the call is over, and every number in `corners` is below net.len()
        for t in behind.into_iter().chain([picture]) {
            let bad = unsafe { sys::SDL_RenderGeometry(canvas.raw(), t.raw(), net.as_ptr(), net.len() as i32, self.corners.as_ptr(), self.corners.len() as i32) };
            if bad != 0 { return Err(sdl2::get_error()) }
        }
        if let Some(t) = &self.dark { canvas.copy(t, None, to)? }
        Ok(())
    }
}

/// Where the buttons CRT and DOF are: in the corner beside the picture, or below the row of figures if they would cover them.
pub fn buttons(w: u32, h: u32, picture: Rect) -> [Rect; 2] {
    let z = (h / 360).max(1) as i32;
    let (bw, bh) = (38 * z, 17 * z);
    let covers = picture.right() > w as i32 - 2 * bw - 12 * z && picture.top() < bh + 6 * z;
    let y = if covers { picture.top() + picture.height() as i32 * 15 / 100 } else { 4 * z };
    [0, 1].map(|k| Rect::new(w as i32 - bw - 5 * z - k * (bw + 4 * z), y, bw as u32, bh as u32))
}
pub fn draw_button(canvas: &mut Canvas<Window>, at: Rect, which: usize, on: bool) -> Result<(), String> {
    let z = at.height() / 17;
    let ink = if on { Color::RGB(184, 255, 214) } else { Color::RGB(200, 194, 220) };
    canvas.set_draw_color(ink);
    canvas.fill_rect(at)?;
    canvas.set_draw_color(if on { Color::RGB(39, 107, 74) } else { Color::RGB(27, 24, 48) });
    canvas.fill_rect(Rect::new(at.x() + z as i32, at.y() + z as i32, at.width() - 2 * z, at.height() - 2 * z))?;
    canvas.set_draw_color(ink);
    const LETTERS: [[u8; 9]; 6] = [[0b11110, 0b11011, 0b11011, 0b11011, 0b11011, 0b11011, 0b11011, 0b11011, 0b11110], [0b01110, 0b11011, 0b11011, 0b11011, 0b11011, 0b11011, 0b11011, 0b11011, 0b01110], [0b11111, 0b11000, 0b11000, 0b11000, 0b11110, 0b11000, 0b11000, 0b11000, 0b11000], [0b01110, 0b11011, 0b11000, 0b11000, 0b11000, 0b11000, 0b11000, 0b11011, 0b01110], [0b11110, 0b11011, 0b11011, 0b11011, 0b11110, 0b11110, 0b11011, 0b11011, 0b11011], [0b11111, 0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100]];
    for (n, l) in [[3, 4, 5], [0, 1, 2]][which].map(|l| &LETTERS[l]).into_iter().enumerate() {
        for (y, row) in l.iter().enumerate() {
            for x in 0..5 { if row >> (4 - x) & 1 != 0 { canvas.fill_rect(Rect::new(at.x() + (13 + n as i32 * 7 + x) * z as i32, at.y() + (4 + y as i32) * z as i32, z, z))? } }
        }
    }
    canvas.fill_rect(Rect::new(at.x() + 5 * z as i32, at.y() + 7 * z as i32, 3 * z, 3 * z))
}
