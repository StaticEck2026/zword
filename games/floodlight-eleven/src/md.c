/* video, controllers, frame pacing */
#include "md.h"
volatile u16 vcount; u16 lagged, frames; u8 pad[2], hit[2]; u16 pal[64], pal_to[64]; s16 scroll_x, scroll_y; Spr spr[80]; u8 nspr;
static volatile u8 ready; static u8 last[2];
typedef struct { u32 src; u16 dst, words, inc; } Dma; static Dma q[40]; static u8 nq; u16 dma_words;
static u8 shown; static u16 seed = 0x5a31;
u16 rnd(void) { u16 s = seed; s ^= s << 7; s ^= s >> 9; s ^= s << 8; return seed = s; }
static void reg(u8 r, u8 v) { VDP_C = 0x8000 | r << 8 | v; }
void vaddr(u16 a) { VDP_CL = 0x40000000UL | (u32)(a & 0x3fff) << 16 | a >> 14; }
static void dma_now(u32 s, u16 dst, u16 words, u16 inc, u32 cmd) {
	reg(15, inc); s >>= 1;
	VDP_C = 0x9300 | (words & 255); VDP_C = 0x9400 | words >> 8; VDP_C = 0x9500 | (s & 255); VDP_C = 0x9600 | (s >> 8 & 255); VDP_C = 0x9700 | (s >> 16 & 127);
	volatile u32 c = cmd | (u32)(dst & 0x3fff) << 16 | dst >> 14; VDP_C = c >> 16; VDP_C = (u16)c;
}
u8 dma(const void *src, u16 dst, u16 words, u16 inc) {	/* queued for the next vertical blank; split where the chip would wrap at 128 KB */
	u32 s = (u32)src; u16 left = (0x20000UL - (s & 0x1ffff)) >> 1; if (nq > 37) return 0;
	if (!(s & 0x1ffff)) left = 0xffff;
	dma_words += words;
	if (left < words) { q[nq].src = s; q[nq].dst = dst; q[nq].words = left; q[nq++].inc = inc; s += (u32)left * 2; dst += left * inc; words -= left; }
	q[nq].src = s; q[nq].dst = dst; q[nq].words = words; q[nq++].inc = inc; return 1;
}
void load(u16 tile, const void *src, u16 tiles) { const u32 *p = src; u16 n = tiles << 3; reg(15, 2); vaddr(tile << 5); while (n--) VDP_DL = *p++; }
static void pads(void) {
	for (u8 i = 0; i < 2; i++) {
		volatile u8 *d = (volatile u8 *)0xA10003 + i * 2; u8 a, b;
		*d = 0x40; __asm__ volatile("nop\n nop\n nop\n nop"); a = *d; *d = 0; __asm__ volatile("nop\n nop\n nop\n nop"); b = *d; *d = 0x40;
		u8 v = ~((a & 0x3f) | (b & 0x30) << 2); if ((b & 0x0c)) v &= 0x3f;	/* no controller */
		hit[i] = v & ~last[i]; last[i] = pad[i] = v;
	}
}
void vblank(void) {
	vcount++; (void)VDP_C;
	if (ready) {
		u8 i; for (i = 0; i < nq; i++) dma_now(q[i].src, q[i].dst, q[i].words, q[i].inc, 0x40000080UL);
		dma_now((u32)spr & 0xffffff, SPRITES, nspr ? nspr * 4 : 4, 2, 0x40000080UL);
		dma_now((u32)pal & 0xffffff, 0, 64, 2, 0xC0000080UL); reg(15, 2);
		vaddr(HSCROLL); VDP_D = 0; VDP_D = -scroll_x; VDP_CL = 0x40000010UL; VDP_D = 0; VDP_D = scroll_y;
		nq = 0; dma_words = 0; ready = 0;
	}
	snd_tick();
}
void frame(void) {
	u8 i; if (!nspr) { spr[0].y = 0; spr[0].x = 0; spr[0].size = 0; spr[0].tile = 0; nspr = 1; }
	for (i = 0; i < nspr; i++) spr[i].size = (spr[i].size & 0xff00) | (i + 1 < nspr ? i + 1 : 0);
	static u16 lastv; if (vcount != lastv && frames) { if (shown) lagged += vcount - lastv; }
	ready = 1; while (ready) ; lastv = vcount; frames++; nspr = 0; pads(); rnd();
	if (pad[0] | pad[1]) rnd();
}
void screen(u8 on) { while (ready) ; shown = on; reg(1, on ? 0x74 : 0x34); }
void sprite(s16 x, s16 y, u16 size, u16 tile) {
	if (nspr > 79 || x <= -32 || x >= 320 || y <= -32 || y >= 224) return;
	Spr *s = &spr[nspr++]; s->x = x + 128; s->y = y + 128; s->size = size << 8; s->tile = tile;
}
static u16 blank;	/* what a space shows: nothing, or the panel it stands on */
static u16 cellv(u8 x, u8 y) { return PLANE_A + ((u16)y << 7) + (x << 1); }
/* text goes straight to the plane; short strings only, safe at any time because interrupts are held off */
void text(u8 x, u8 y, const char *s, u16 attr) {
	__asm__ volatile("move.w #0x2700,%sr"); vaddr(cellv(x, y));
	for (; *s; s++) VDP_D = *s == ' ' ? blank : attr + (blank ? V_FONT2 : V_FONT) + (*s - 32);
	__asm__ volatile("move.w #0x2000,%sr");
}
void box(u8 x, u8 y, u8 w, u8 h, u16 cell) {
	if (!cell || (cell & 0x7ff) == T_DARK) blank = cell;
	for (; h--; y++) { __asm__ volatile("move.w #0x2700,%sr"); vaddr(cellv(x, y)); for (u8 i = 0; i < w; i++) VDP_D = cell; __asm__ volatile("move.w #0x2000,%sr"); }
}
void clear_a(void) { box(0, 0, 40, 28, 0); }
char *num(char *p, u16 v) { char b[6]; u8 n = 0; do { b[n++] = '0' + v % 10; v /= 10; } while (v); while (n) *p++ = b[--n]; *p = 0; return p; }
void fade(u8 in) {
	for (s16 k = 0; k <= 7; k++) {
		u16 m = in ? k : 7 - k;
		for (u8 i = 0; i < 64; i++) { u16 c = pal_to[i], r = (u16)((c & 14) * m * 37) >> 8, g = (u16)((c >> 4 & 14) * m * 37) >> 8, b = (u16)((c >> 8 & 14) * m * 37) >> 8; pal[i] = (r & 14) | (g & 14) << 4 | (b & 14) << 8; }
		frame(); frame();
	}
}
void md_init(void) {
	static const u8 r[] = { 0x04, 0x34, PLANE_A >> 10, 0, PLANE_B >> 13, SPRITES >> 9, 0, 0, 0, 0, 0xff, 0, 0x81, HSCROLL >> 10, 0, 2, 0x11, 0, 0 };
	for (u8 i = 0; i < sizeof r; i++) reg(i, r[i]);
	vaddr(0); for (u16 i = 0; i < 0x4000; i++) VDP_DL = 0;
	*(volatile u8 *)0xA10009 = 0x40; *(volatile u8 *)0xA1000B = 0x40;
	load(V_SMALL, small_t, 10); load(V_FONT, font_t, 128); vaddr(V_FONT2 << 5); for (u16 i = 0; i < 4096; i++) { static u8 w; u8 v = font_t[i]; if (!(v & 0xf0)) v |= 0x10; if (!(v & 15)) v |= 1; if (i & 1) VDP_D = w << 8 | v; else w = v; } snd_init();
	__asm__ volatile("move.w #0x2000,%sr");
}
