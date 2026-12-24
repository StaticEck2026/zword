/* FM and PSG sound, driven once a frame by the 68000. Tune, instruments and effects are original. */
#include "md.h"
#define YA0 (*(volatile u8 *)0xA04000)
#define YD0 (*(volatile u8 *)0xA04001)
#define YA1 (*(volatile u8 *)0xA04002)
#define YD1 (*(volatile u8 *)0xA04003)
#define PSG (*(volatile u8 *)0xC00011)
static void yw(u8 part, u8 r, u8 v) { while (YA0 & 0x80) ; if (part) { YA1 = r; while (YA0 & 0x80) ; YD1 = v; } else { YA0 = r; while (YA0 & 0x80) ; YD0 = v; } }
/* algorithm|feedback, then for each operator: detune/multiple, level, attack, decay, sustain rate, sustain/release */
static const u8 INS[][25] = {
	{ 0x3A, 0x01,0x1E,0x1F,0x0E,0x04,0x37, 0x02,0x28,0x1F,0x0C,0x04,0x37, 0x01,0x26,0x1F,0x0A,0x04,0x37, 0x01,0x06,0x1F,0x08,0x03,0x28 },	/* bass */
	{ 0x34, 0x01,0x20,0x1F,0x08,0x02,0x26, 0x01,0x08,0x1F,0x06,0x02,0x27, 0x02,0x24,0x1F,0x08,0x02,0x26, 0x01,0x0A,0x1F,0x06,0x02,0x27 },	/* lead */
	{ 0x2C, 0x31,0x2C,0x12,0x04,0x01,0x24, 0x01,0x12,0x12,0x04,0x01,0x26, 0x72,0x2C,0x12,0x04,0x01,0x24, 0x01,0x14,0x12,0x04,0x01,0x26 },	/* pad */
	{ 0x3C, 0x04,0x1C,0x1F,0x12,0x08,0x48, 0x01,0x08,0x1F,0x0E,0x08,0x48, 0x08,0x26,0x1F,0x14,0x08,0x48, 0x01,0x0C,0x1F,0x0E,0x08,0x48 },	/* pluck */
	{ 0x38, 0x00,0x10,0x1F,0x18,0x10,0x4A, 0x01,0x20,0x1F,0x16,0x10,0x4A, 0x00,0x18,0x1F,0x14,0x10,0x4A, 0x00,0x00,0x1F,0x13,0x10,0x3A },	/* thump */
	{ 0x34, 0x06,0x18,0x1F,0x00,0x00,0x0F, 0x04,0x0A,0x1F,0x00,0x00,0x0F, 0x07,0x20,0x1F,0x00,0x00,0x0F, 0x04,0x10,0x1F,0x00,0x00,0x0F },	/* whistle */
};
static void ins(u8 ch, u8 n) {
	const u8 *p = INS[n]; u8 pt = ch > 2, c = ch % 3; static const u8 op[4] = { 0, 8, 4, 12 };
	yw(pt, 0xB0 + c, *p++); yw(pt, 0xB4 + c, 0xC0);
	for (u8 i = 0; i < 4; i++) for (u8 k = 0; k < 6; k++) yw(pt, 0x30 + k * 16 + op[i] + c, *p++);
}
static const u16 FN[12] = { 644, 682, 723, 766, 811, 859, 910, 965, 1022, 1083, 1147, 1215 };
static void key(u8 ch, u8 on) { yw(0, 0x28, (on ? 0xF0 : 0) | (ch > 2 ? ch + 1 : ch)); }
static void note(u8 ch, u8 n) { u8 c = ch % 3, pt = ch > 2; u16 f = FN[n % 12] | (u16)(n / 12) << 11; key(ch, 0); yw(pt, 0xA4 + c, f >> 8); yw(pt, 0xA0 + c, f); key(ch, 1); }
static void psg_vol(u8 c, u8 v) { PSG = 0x90 | c << 5 | v; }
static void psg_tone(u8 c, u16 d) { PSG = 0x80 | c << 5 | (d & 15); PSG = d >> 4 & 63; }
/* the tune: 8 bars, 16 steps each. 0 = hold, 1 = stop. Notes count semitones, 48 = C4 */
static const u8 BASSR[8] = { 28, 28, 31, 33, 28, 24, 26, 26 };		/* one root for each bar */
static const u8 BPAT[16] = { 1, 0, 0, 1, 0, 0, 13, 0, 1, 0, 1, 0, 13, 0, 8, 0 };
static const u8 CH[8][3] = { { 52, 55, 59 }, { 52, 55, 59 }, { 50, 55, 59 }, { 52, 57, 60 }, { 52, 55, 59 }, { 52, 55, 60 }, { 50, 54, 57 }, { 51, 54, 57 } };
static const u8 LEAD[2][8][16] = { {
	{ 64,0,0,0, 67,0,0,66, 0,0,64,0, 59,0,0,0 }, { 0,0,1,0, 59,0,62,0, 64,0,0,62, 0,0,59,0 }, { 67,0,0,0, 71,0,0,69, 0,0,67,0, 62,0,0,0 }, { 69,0,0,67, 0,0,64,0, 60,0,64,0, 69,0,0,0 },
	{ 71,0,0,0, 67,0,0,69, 0,0,71,0, 76,0,0,0 }, { 74,0,72,0, 0,0,67,0, 64,0,0,0, 67,0,72,0 }, { 69,0,0,0, 66,0,0,62, 0,0,66,0, 69,0,0,0 }, { 71,0,0,0, 0,0,69,0, 66,0,63,0, 1,0,0,0 } }, {
	{ 1,0,0,0, 0,0,0,0, 76,0,75,0, 76,0,71,0 }, { 0,0,0,0, 67,0,0,0, 64,0,0,0, 1,0,0,0 }, { 0,0,0,0, 0,0,0,0, 74,0,71,0, 74,0,67,0 }, { 0,0,0,0, 72,0,0,0, 69,0,0,0, 1,0,0,0 },
	{ 64,0,67,0, 71,0,76,0, 0,0,0,0, 74,0,71,0 }, { 72,0,0,0, 0,0,0,0, 67,0,64,0, 60,0,0,0 }, { 62,0,66,0, 69,0,74,0, 0,0,0,0, 72,0,69,0 }, { 71,0,0,0, 0,0,0,0, 75,0,0,0, 78,0,0,0 } } };
static u8 mus, step, bar, tick, hat, snare; static u8 fxn, fxt, cr, crt, crn; static u16 cheert; static volatile u8 want = 255, wantm = 255;
static void quiet(void) { for (u8 c = 0; c < 6; c++) key(c, 0); for (u8 c = 0; c < 4; c++) psg_vol(c, 15); }
void snd_init(void) { yw(0, 0x22, 0); yw(0, 0x27, 0); yw(0, 0x2B, 0); quiet(); }
void sfx(u8 n) { want = n; }
void music(u8 n) { wantm = n; }
void crowd(u8 l) { cr = l; }
void cheer(u8 s) { if (s > cheert >> 1 || !cheert) cheert = (u16)s * 2; }
static void song(void) {
	if (++tick < 7) { if (tick == 5) psg_vol(3, 15); goto drums; } tick = 0;
	u8 s = step, r = BASSR[bar & 7], b = BPAT[s], sec = bar >> 3 & 1;
	if (b) note(0, r + b - 1);
	u8 l = LEAD[sec][bar & 7][s]; if (l == 1) key(1, 0); else if (l) note(1, l);
	if (!s) { note(2, CH[bar & 7][0]); note(3, CH[bar & 7][1]); }
	if (!(s & 1)) note(4, CH[bar & 7][(s >> 1) % 3] + 12);
	if (!(s & 7) || s == 10) note(5, 24);
	if ((s & 7) == 4) snare = 9; else hat = 1;
	if (++step == 16) { step = 0; bar++; }
drums:	if (snare) { PSG = 0xE5; psg_vol(3, 11 - snare); snare--; } else if (hat) { PSG = 0xE4; psg_vol(3, step & 1 ? 8 : 11); hat = 0; }
}
static void effects(void) {
	u8 w = want; if (w != 255) {
		want = 255; fxn = w; fxt = 0; psg_vol(0, 15); psg_vol(1, 15);
		if (w == S_KICK || w == S_PASS || w == S_SAVE || w == S_TACKLE || w == S_NET) { ins(5, 4); note(5, w == S_KICK ? 40 : w == S_PASS ? 48 : w == S_TACKLE ? 31 : 28); }
		if (w == S_WHISTLE || w == S_WHISTLE3) { ins(4, 5); note(4, 71); }
		if (w == S_POST) { ins(5, 3); note(5, 88); }
	}
	if (fxn == 255) return; u8 t = fxt++;
	switch (fxn) {
	case S_WHISTLE: if (t == 22) { key(4, 0); fxn = 255; } else yw(1, 0xA1, t & 2 ? 0x20 : 0x60); break;	/* the pea rattling */
	case S_WHISTLE3: if (t == 14 || t == 32) key(4, 0); else if (t == 20 || t == 38) note(4, 71); else if (t == 75) { key(4, 0); fxn = 255; } else yw(1, 0xA1, t & 2 ? 0x20 : 0x60); break;
	case S_MOVE: psg_tone(0, 220); psg_vol(0, 4 + t * 3); if (t == 3) { psg_vol(0, 15); fxn = 255; } break;
	case S_OK: psg_tone(0, t < 4 ? 200 : 134); psg_vol(0, 3 + t); if (t == 11) { psg_vol(0, 15); fxn = 255; } break;
	default: if (t > 12) fxn = 255;
	}
}
void snd_tick(void) {
	if (wantm != 255) { mus = wantm; wantm = 255; quiet(); step = bar = tick = 0; fxn = 255; snare = hat = 0; if (mus) { ins(0, 0); ins(1, 1); ins(2, 2); ins(3, 2); ins(4, 3); ins(5, 4); tick = 6; } }
	if (mus) { if (want == S_MOVE || want == S_OK || fxn == S_MOVE || fxn == S_OK) effects(); song(); }
	else {
		effects();
		if (cheert) cheert--; if (!(++crt & 3)) {	/* a crowd is noise that never sits still */
			crn = rnd() & 1; s16 v = 13 - cr + crn - (cheert > 160 ? 8 : cheert > 80 ? 6 : cheert > 30 ? 4 : cheert ? 2 : 0); if (!cr && !cheert) v = 15; if (v < 3) v = 3; if (v > 15) v = 15;
			PSG = cheert ? 0xE5 : 0xE6; psg_vol(3, v);
		}
	}
}
