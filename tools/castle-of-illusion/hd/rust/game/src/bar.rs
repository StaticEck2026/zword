//! What stands on the signs at the top.
use crate::{plates::*, wide::*};
impl Wide {
    pub(crate) fn bar(&mut self, p: &mut Paper, m: &[u8; 0x2000], hall: bool) {
        let number = |p: &mut Paper, value: u32, digits: u32, x: i32, y: i32, c: (u8, u8)| {
            for pass in 0..2 {
                for k in 0..digits {
                    for (j, row) in figure((value >> (4 * (digits - 1 - k)) & 15) as usize).iter().enumerate() {
                        for (i, _) in row.bytes().enumerate().filter(|b| b.1 == b'x') {
                            let (px, py) = (x + k as i32 * 8 + i as i32, y + j as i32);
                            if pass == 1 { p.dot(px, py, if j < 5 { c.0 } else { c.1 }) } else { for d in 0..9 { p.dot(px + d % 3 - 1, py + d / 3 - 1, rgb(0x550000)) } p.dot(px + 1, py + 2, rgb(0x550000)) }
                        }
                    }
                }
            }
        };
        let (white, cream, shine, gold) = (rgb(0xFFFFFF), rgb(0xFFFFAA), rgb(0xFFFF55), rgb(0xFFAA00));
        // in the halls of the castle nobody counts the time or the power
        let (world, power, most, tries) = (if hall { 10 } else { m[0x6d] as usize }, m[0xbd] as i32, if hall { 0 } else { (m[0xc1] as i32).clamp(1, 5) }, m[0xc8] as u32);
        let score = (m[0x8a] as u32) << 16 | (m[0x89] as u32) << 8 | m[0x88] as u32;
        let left = (m[0x1c01] as u32 & 15) << 8 | m[0x1c00] as u32;
        // what has just changed catches the eye for a moment
        let t = self.time();
        let since = |k: usize, v: u32, better: bool, seen: &mut [(u32, i32); 3]| { if v != seen[k].0 { let more = (v > seen[k].0) == better; seen[k] = (v, if more { t } else { -99 }) } (t - seen[k].1) as u32 };
        let points = since(0, score, true, &mut self.seen);
        let hurt = since(1, power as u32, false, &mut self.seen);
        let more = since(2, tries, true, &mut self.seen);
        let many = if m[0xc5] & 1 != 0 { 3 } else { 5 };
        let at = Places::new(world, tries > 9, most, many);
        self.plates.draw(&mut p.dots[..], at);
        if let Some(b) = self.objects.first(0xfffe) { p.put(b, 4.0, 4.0) }
        let (y, c) = (if more < 6 { 7 } else { 8 }, if more < 12 { (white, shine) } else { (white, cream) });
        if tries > 9 { number(p, tries, 2, 34, y, c) } else { number(p, tries, 1, 34, y, c) }
        for k in 0..most {
            // the last star flickers; one that has just been lost blinks
            let whole = k < power || k == power && hurt < 40 && hurt / 5 % 2 == 0;
            let big = power == 1 && k == 0 && matches!(t as u32 % 44, 0..=5 | 10..=15) || t % 260 == k * 5 && k < power;
            p.put(&star(whole, big), (at.stars + 6 + STEP * k) as f32, 6.0)
        }
        for k in 0..many { p.put(&gem(k as usize, m[0xc4] >> k & 1 != 0, t / 2 % 150 - k * 6), (at.gems + 3 + 11 * k) as f32, 7.0) }
        number(p, score, 6, at.score + 5, if points < 5 { 6 } else { 7 }, if points < 10 { (white, shine) } else { (shine, gold) });
        if hall { return }
        let value = (left >> 8) * 100 + (left >> 4 & 15) * 10 + (left & 15);
        p.put(&hourglass(value, t), (CLOCK + 6) as f32, 6.0);
        number(p, left, 3, CLOCK + 18, 8, if value < 50 && t / 12 % 2 == 0 { (rgb(0xFF5555), rgb(0xFF0000)) } else { (white, cream) });
    }
}
