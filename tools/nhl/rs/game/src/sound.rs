// Music and effects: six voices built from four sine waves each, and one voice that plays recordings.
use alloc::vec::Vec;
const DT: [[u8; 4]; 32] = [[0,0,1,2],[0,0,1,2],[0,0,1,2],[0,0,1,2],[0,1,2,2],[0,1,2,3],[0,1,2,3],[0,1,2,3],[0,1,2,4],[0,1,3,4],[0,1,3,4],[0,1,3,5],[0,2,4,5],[0,2,4,6],[0,2,4,6],[0,2,5,7],
    [0,2,5,8],[0,3,6,8],[0,3,6,9],[0,3,7,10],[0,4,8,11],[0,4,8,12],[0,4,9,13],[0,5,10,14],[0,5,11,16],[0,6,12,17],[0,6,13,19],[0,7,14,20],[0,8,16,22],[0,8,16,22],[0,8,16,22],[0,8,16,22]];
const PM: [[u8; 8]; 8] = [[0x77;8],[0x77,0x77,0x77,0x77,0x72,0x72,0x72,0x72],[0x77,0x77,0x77,0x72,0x72,0x72,0x17,0x17],[0x77,0x77,0x72,0x72,0x17,0x17,0x12,0x12],
    [0x77,0x77,0x72,0x17,0x17,0x17,0x12,0x07],[0x77,0x77,0x17,0x12,0x07,0x07,0x02,0x01],[0x77,0x77,0x17,0x12,0x07,0x07,0x02,0x01],[0x77,0x77,0x17,0x12,0x07,0x07,0x02,0x01]];
const INC: [u32; 4] = [0x10101010, 0x10111010, 0x11101110, 0x11111110]; // steps of the envelope
#[derive(Clone, Copy, PartialEq)] enum Stage { Rise, Fall, Hold, Off }
#[derive(Clone, Copy)] struct Wave { r: [u8; 7], phase: u32, step: u32, key: u32, level: i32, stage: Stage, on: bool }
#[derive(Clone, Copy)] struct Voice { w: [Wave; 4], fnum: u32, block: u32, hi: u8, alg: u8, fb: u8, pan: u8, back: [i32; 2], late: i32 }
/// The rate the waves are worked out at, a second.
pub const RATE: f64 = 7670454.0 / 144.0;
const TAPE: f64 = 3579545.0 / 120.3; // recordings, a second
pub struct Sound {
    v: [Voice; 6], sin: Vec<u16>, exp: Vec<u16>, count: u32, third: u32, lfo: u32, lfo_n: u32, lfo_on: bool,
    pub tape_on: bool, at: u32, frac: u32, step: u8, tape_t: f64, tape: i32, page: u8, again: u32,
    pos: f64, near: [[f32; 2]; 4], rest: [f32; 2],
}
impl Sound {
    pub fn new() -> Sound {
        let w = Wave { r: [0; 7], phase: 0, step: 0, key: 0, level: 0x3ff, stage: Stage::Off, on: false };
        let v = Voice { w: [w; 4], fnum: 0, block: 0, hi: 0, alg: 0, fb: 0, pan: 0xc0, back: [0; 2], late: 0 };
        let (sin, exp) = (SIN.to_vec(), EXP.to_vec());
        Sound { v: [v; 6], sin, exp, count: 0, third: 0, lfo: 0, lfo_n: 0, lfo_on: true, tape_on: true, at: 0, frac: 0, step: 0, tape_t: 0.0, tape: 0, page: 0x1f, again: 0, pos: 0.0, near: [[0.0; 2]; 4], rest: [0.0; 2] }
    }
    /// What the game asks for: s is its list of changes, kind says whether it is notes or a recording.
    pub fn ask(&mut self, s: &[u8], rom: &[u8], kind: u8) {
        let ch = |b: usize| if b > 3 { b - 1 } else { b };
        if kind == 0x29 { self.tape_on = true; self.lfo_on = true; self.tape = 0; self.at = (s[0x23] as u32) << 16 | (s[0x24] as u32) << 8 | s[0x25] as u32; self.again = (s[0x26] as u32) << 16 | (s[0x27] as u32) << 8 | s[0x28] as u32; self.frac = 0; return; }
        let each = |m: u8| (0..7usize).filter(move |b| *b != 3 && m >> b & 1 != 0);
        for b in each(s[2]) { self.key(ch(b), false); }
        for b in each(s[6]) {
            let k = 0x2c248 + s[0x1c + b] as usize * 32; let v = &mut self.v[ch(b)];
            for g in 0..7 { for o in 0..4 { v.w[o].r[g] = rom[k + g * 4 + o]; } }
            v.alg = rom[k + 28] & 7; v.fb = rom[k + 28] >> 3 & 7; v.pan = rom[k + 29]; self.tune(ch(b));
        }
        for b in each(s[5]) { let v = &mut self.v[ch(b)]; let h = s[0xe + b * 2]; v.block = h as u32 >> 3 & 7; v.fnum = (h as u32 & 7) << 8 | s[0xf + b * 2] as u32; self.tune(ch(b)); }
        for b in each(s[4]) { // loudness goes to the waves that are heard
            let a = rom[0x2c248 + s[0x1c + b] as usize * 32 + 28] & 7; let n = match a { 0..=3 => 1, 4 => 2, 5 | 6 => 3, _ => 4 };
            for o in 0..n { self.v[ch(b)].w[3 - o].r[1] = s[7 + b]; }
        }
        if s[3] & 0x40 != 0 { self.tape_on = false; }
        for b in each(s[3]) { self.key(ch(b), true); }
    }
    fn key(&mut self, c: usize, on: bool) {
        for i in 0..4 {
            let r = self.v[c].w[i].r[2]; let w = &mut self.v[c].w[i]; if w.on == on { continue; } w.on = on;
            if on { w.phase = 0; w.stage = Stage::Rise; if Self::rate(r as u32 & 31, r as u32 >> 6, w.key) >= 62 { w.level = 0; w.stage = Stage::Fall; } } else { w.stage = Stage::Off; }
        }
    }
    fn rate(r: u32, ks: u32, key: u32) -> u32 { if r == 0 { 0 } else { (r * 2 + (key >> (3 - ks))).min(63) } }
    fn tune(&mut self, c: usize) { let v = &mut self.v[c]; for i in 0..4 { Self::pitch(&mut v.w[i], v.fnum << 1, v.fnum, v.block); } }
    fn pitch(w: &mut Wave, f: u32, fnum: u32, block: u32) {
        let b = |n: u32| fnum >> n & 1; let n3 = if b(10) == 1 { b(9) | b(8) | b(7) } else { b(9) & b(8) & b(7) };
        w.key = block << 2 | b(10) << 1 | n3;
        let d = w.r[0]; let t = DT[w.key as usize][d as usize >> 4 & 3] as u32;
        let mut s = ((f & 0xfff) << block) >> 2; s = if d & 0x40 != 0 { s.wrapping_sub(t) } else { s + t } & 0x1ffff;
        let m = d as u32 & 15; w.step = if m == 0 { s >> 1 } else { s * m };
    }
    fn envelope(w: &mut Wave, count: u32) {
        let (r, base) = match w.stage {
            Stage::Rise => (w.r[2] as u32 & 31, w.r[2] as u32 >> 6), Stage::Fall => (w.r[3] as u32 & 31, w.r[2] as u32 >> 6),
            Stage::Hold => (w.r[4] as u32 & 31, w.r[2] as u32 >> 6), Stage::Off => ((w.r[5] as u32 & 15) * 2 + 1, w.r[2] as u32 >> 6),
        };
        let rate = Self::rate(r, base, w.key); if rate < 2 { return; }
        let sh = 11u32.saturating_sub(rate >> 2); if count & ((1 << sh) - 1) != 0 { return; }
        let i = count >> sh & 7;
        let n = if rate < 48 { INC[if rate < 8 { (rate & 2) as usize } else { rate as usize & 3 }] >> (i * 4) & 15 }
            else if rate >= 60 { 8 } else { (1 + ([0x00000000u32, 0x10001000, 0x10101010, 0x11101110][rate as usize & 3] >> (i * 4) & 15)) << ((rate >> 2) - 12) } as u32;
        let n = n as i32;
        match w.stage {
            Stage::Rise => { if rate < 62 { w.level += (!w.level * n) >> 4; } if w.level <= 0 { w.level = 0; w.stage = Stage::Fall; } }
            Stage::Fall => { w.level += n; let s = w.r[5] as i32 >> 4; let s = if s == 15 { 0x3e0 } else { s << 5 }; if w.level >= s { w.stage = Stage::Hold; } }
            _ => w.level += n,
        }
        w.level = w.level.min(0x3ff);
        if w.stage == Stage::Fall { let s = w.r[5] as i32 >> 4; if w.level >= if s == 15 { 0x3e0 } else { s << 5 } { w.stage = Stage::Hold; } }
    }
    fn wave(&self, w: &Wave, push: i32, am: i32) -> i32 {
        let p = ((w.phase >> 10) as i32 + push) as u32 & 0x3ff;
        let l = (w.level + ((w.r[1] as i32 & 0x7f) << 3) + if w.r[3] & 0x80 != 0 { am } else { 0 }).min(0x3ff);
        let i = if p & 0x100 != 0 { !p & 255 } else { p & 255 } as usize;
        let a = self.sin[i] as u32 + ((l as u32) << 2); let s = a >> 8; if s > 12 { return 0; }
        let o = ((self.exp[(a & 255) as usize] as i32) << 2) >> s; if p & 0x200 != 0 { -o } else { o }
    }
    fn tick(&mut self, s: &[u8], rom: &[u8]) -> [f32; 2] {
        if self.lfo_on { self.lfo_n += 1; if self.lfo_n >= 63 { self.lfo_n = 0; self.lfo = (self.lfo + 1) & 127; } }
        let raw = { let p = self.lfo >> 2 & 7; if self.lfo & 32 != 0 { 7 - p } else { p } };
        let trem = { let a = self.lfo & 63; (if self.lfo & 64 == 0 { a ^ 63 } else { a }) << 1 } as i32;
        self.third += 1; let env = self.third == 3; if env { self.third = 0; self.count = self.count.wrapping_add(1); if self.count & 0xfff == 0 { self.count = 1; } }
        self.tape_t += TAPE / RATE;
        while self.tape_t >= 1.0 {
            self.tape_t -= 1.0; if !self.tape_on { continue; }
            let v = s[(self.page as usize) << 8 & 0x1f00 | *rom.get(self.at as usize & 0xfffff).unwrap_or(&0) as usize];
            if v == 0 { self.at = self.again; self.frac = 0; } else {
                self.tape = (v as i32 - 128) << 6; self.frac += self.step as u32; self.at = self.at.wrapping_add(self.frac >> 8); self.frac &= 255;
            }
        }
        let mut out = [0i32; 2];
        for c in 0..6 {
            let mut v = self.v[c];
            let pms = v.pan as usize & 7; let am = trem >> [31, 3, 1, 0][v.pan as usize >> 4 & 3];
            for i in 0..4 {
                if env { Self::envelope(&mut v.w[i], self.count); }
                if pms != 0 {
                    let b = v.fnum >> 4; let sh = PM[pms][raw as usize]; let k = |n: u8| if n == 7 { 0 } else { b >> n };
                    let mut a = k(sh & 15) + k(sh >> 4); if pms > 5 { a <<= pms - 5; } a >>= 2;
                    let f = if self.lfo & 64 != 0 { (v.fnum << 1).wrapping_sub(a) } else { (v.fnum << 1) + a }; Self::pitch(&mut v.w[i], f, v.fnum, v.block);
                }
            }
            // waves 0 1 2 3 are the chip's 1 3 2 4
            let fb = if v.fb > 0 { (v.back[0] + v.back[1]) >> (10 - v.fb) } else { 0 };
            let o1 = v.back[1]; let n1 = self.wave(&v.w[0], fb, am); v.back = [v.back[1], n1];
            let half = |x: i32| x >> 1; let (w2, w3, w4) = (v.w[2], v.w[1], v.w[3]);
            let (m2, m3, m4);
            let o2l = v.late;
            let s = match v.alg {
                0 => { m2 = half(n1); let o2 = self.wave(&w2, m2, am); m3 = half(o2l); let o3 = self.wave(&w3, m3, am); m4 = half(o3); v.late = o2; self.wave(&w4, m4, am) }
                1 => { let o2 = self.wave(&w2, 0, am); m3 = half(o1 + o2l); let o3 = self.wave(&w3, m3, am); v.late = o2; self.wave(&w4, half(o3), am) }
                2 => { let o2 = self.wave(&w2, 0, am); let o3 = self.wave(&w3, half(o2l), am); v.late = o2; self.wave(&w4, half(n1 + o3), am) }
                3 => { let o2 = self.wave(&w2, half(n1), am); let o3 = self.wave(&w3, 0, am); let r = self.wave(&w4, half(o2l + o3), am); v.late = o2; r }
                4 => { let o2 = self.wave(&w2, half(n1), am); let o3 = self.wave(&w3, 0, am); o2 + self.wave(&w4, half(o3), am) }
                5 => { let o2 = self.wave(&w2, half(n1), am); let o3 = self.wave(&w3, half(o1), am); o2 + o3 + self.wave(&w4, half(n1), am) }
                6 => { let o2 = self.wave(&w2, half(n1), am); o2 + self.wave(&w3, 0, am) + self.wave(&w4, 0, am) }
                _ => n1 + self.wave(&w2, 0, am) + self.wave(&w3, 0, am) + self.wave(&w4, 0, am),
            }.clamp(-8192, 8191);
            for w in &mut v.w { w.phase = (w.phase + w.step) & 0xfffff; }
            self.v[c] = v;
            let s = if c == 5 && self.tape_on { self.tape } else { s };
            if v.pan & 0x80 != 0 { out[0] += s; } if v.pan & 0x40 != 0 { out[1] += s; }
        }
        [out[0] as f32, out[1] as f32]
    }
    /// The next stretch of sound at the given rate, left and right in turn.
    pub fn fill(&mut self, s: &[u8], rom: &[u8], rate: f64, out: &mut [i16]) {
        self.page = s[0x83]; self.step = s[0x8e]; let d = RATE / rate; let slow = (core::f64::consts::TAU * 10.0 / rate) as f32;
        for o in out.chunks_exact_mut(2) {
            self.pos += d;
            while self.pos >= 1.0 { self.pos -= 1.0; let n = self.tick(s, rom); self.near = [self.near[1], self.near[2], self.near[3], n]; }
            let t = self.pos as f32;
            for k in 0..2 {
                let [a, b, c, e] = [self.near[0][k], self.near[1][k], self.near[2][k], self.near[3][k]];
                let y = b + 0.5 * t * (c - a + t * (2.0 * a - 5.0 * b + 4.0 * c - e + t * (3.0 * (b - c) + e - a)));
                self.rest[k] += (y - self.rest[k]) * slow; let y = y - self.rest[k]; // a level that only stands still is no sound: the console's way out lets it drain off
                o[k] = (y * 0.8).clamp(-32768.0, 32767.0) as i16;
            }
        }
    }
}

// a quarter of a sine wave as logarithms, and the way back
const SIN: [u16; 256] = [2137, 1731, 1543, 1419, 1326, 1252, 1190, 1137, 1091, 1050, 1013, 979, 949, 920, 894, 869, 846, 825, 804, 785, 767, 749, 732, 717, 701, 687, 672, 659, 646, 633, 621, 609, 598, 587, 576, 566, 556, 546, 536, 527, 518, 509, 501, 492, 484, 476, 468, 461, 453, 446, 439, 432, 425, 418, 411, 405, 399, 392, 386, 380, 375, 369, 363, 358, 352, 347, 341, 336, 331, 326, 321, 316, 311, 307, 302, 297, 293, 289, 284, 280, 276, 271, 267, 263, 259, 255, 251, 248, 244, 240, 236, 233, 229, 226, 222, 219, 215, 212, 209, 205, 202, 199, 196, 193, 190, 187, 184, 181, 178, 175, 172, 169, 167, 164, 161, 159, 156, 153, 151, 148, 146, 143, 141, 138, 136, 134, 131, 129, 127, 125, 122, 120, 118, 116, 114, 112, 110, 108, 106, 104, 102, 100, 98, 96, 94, 92, 91, 89, 87, 85, 83, 82, 80, 78, 77, 75, 74, 72, 70, 69, 67, 66, 64, 63, 62, 60, 59, 57, 56, 55, 53, 52, 51, 49, 48, 47, 46, 45, 43, 42, 41, 40, 39, 38, 37, 36, 35, 34, 33, 32, 31, 30, 29, 28, 27, 26, 25, 24, 23, 23, 22, 21, 20, 20, 19, 18, 17, 17, 16, 15, 15, 14, 13, 13, 12, 12, 11, 10, 10, 9, 9, 8, 8, 7, 7, 7, 6, 6, 5, 5, 5, 4, 4, 4, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0];
const EXP: [u16; 256] = [2042, 2037, 2031, 2026, 2020, 2015, 2010, 2004, 1999, 1993, 1988, 1983, 1977, 1972, 1966, 1961, 1956, 1951, 1945, 1940, 1935, 1930, 1924, 1919, 1914, 1909, 1904, 1898, 1893, 1888, 1883, 1878, 1873, 1868, 1863, 1858, 1853, 1848, 1843, 1838, 1833, 1828, 1823, 1818, 1813, 1808, 1803, 1798, 1794, 1789, 1784, 1779, 1774, 1769, 1765, 1760, 1755, 1750, 1746, 1741, 1736, 1732, 1727, 1722, 1717, 1713, 1708, 1704, 1699, 1694, 1690, 1685, 1681, 1676, 1672, 1667, 1663, 1658, 1654, 1649, 1645, 1640, 1636, 1631, 1627, 1623, 1618, 1614, 1609, 1605, 1601, 1596, 1592, 1588, 1584, 1579, 1575, 1571, 1566, 1562, 1558, 1554, 1550, 1545, 1541, 1537, 1533, 1529, 1525, 1520, 1516, 1512, 1508, 1504, 1500, 1496, 1492, 1488, 1484, 1480, 1476, 1472, 1468, 1464, 1460, 1456, 1452, 1448, 1444, 1440, 1436, 1433, 1429, 1425, 1421, 1417, 1413, 1409, 1406, 1402, 1398, 1394, 1391, 1387, 1383, 1379, 1376, 1372, 1368, 1364, 1361, 1357, 1353, 1350, 1346, 1342, 1339, 1335, 1332, 1328, 1324, 1321, 1317, 1314, 1310, 1307, 1303, 1300, 1296, 1292, 1289, 1286, 1282, 1279, 1275, 1272, 1268, 1265, 1261, 1258, 1255, 1251, 1248, 1244, 1241, 1238, 1234, 1231, 1228, 1224, 1221, 1218, 1214, 1211, 1208, 1205, 1201, 1198, 1195, 1192, 1188, 1185, 1182, 1179, 1176, 1172, 1169, 1166, 1163, 1160, 1157, 1154, 1150, 1147, 1144, 1141, 1138, 1135, 1132, 1129, 1126, 1123, 1120, 1117, 1114, 1111, 1108, 1105, 1102, 1099, 1096, 1093, 1090, 1087, 1084, 1081, 1078, 1075, 1072, 1069, 1066, 1064, 1061, 1058, 1055, 1052, 1049, 1046, 1044, 1041, 1038, 1035, 1032, 1030, 1027, 1024];
