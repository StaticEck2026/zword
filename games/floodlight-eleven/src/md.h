#pragma once
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32; typedef long s32;
#include "art.h"
#define V_SMALL 1
#define V_FONT 16
#define V_FONT2 800	/* the same letters on a dark panel */
#define V_RADAR 144
#define V_PLAYER 216
#define V_TITLE 160
#define PLANE_A 0xC000
#define PLANE_B 0xE000
#define HSCROLL 0xB800
#define SPRITES 0xBC00
#define T_BALL (V_SMALL)
#define T_SHADOW (V_SMALL + 4)
#define T_MARK1 (V_SMALL + 5)
#define T_MARK2 (V_SMALL + 6)
#define T_DARK (V_SMALL + 7)
#define T_BAR (V_SMALL + 8)
#define T_SHADE (V_SMALL + 9)
#define ATTR(pal, prio) ((prio) << 15 | (pal) << 13)
#define VDP_D (*(volatile u16 *)0xC00000)
#define VDP_DL (*(volatile u32 *)0xC00000)
#define VDP_C (*(volatile u16 *)0xC00004)
#define VDP_CL (*(volatile u32 *)0xC00004)
extern const u8 ground_t[], title_t[], font_t[], small_t[], players_t[]; extern const u16 ground_m[], title_m[], pal_ground[], pal_title[];
enum { UP = 1, DOWN = 2, LEFT = 4, RIGHT = 8, B_ = 16, C_ = 32, A_ = 64, START = 128 };
extern volatile u16 vcount; extern u16 lagged, frames; extern u8 pad[2], hit[2];
extern u16 pal[64]; extern s16 scroll_x, scroll_y; extern u8 rnd_auto;
typedef struct { u16 y, size, tile, x; } Spr; extern Spr spr[80]; extern u8 nspr;
void md_init(void); void frame(void); void screen(u8 on); void vaddr(u16 a);
void load(u16 tile, const void *src, u16 tiles);
u8 dma(const void *src, u16 dst, u16 words, u16 inc); extern u16 dma_words;
void text(u8 x, u8 y, const char *s, u16 attr); void clear_a(void); void box(u8 x, u8 y, u8 w, u8 h, u16 cell);
void sprite(s16 x, s16 y, u16 size, u16 tile);
void fade(u8 in); extern u16 pal_to[64];
u16 rnd(void); static inline u16 rn(u16 n) { return (u32)rnd() * n >> 16; }
static inline s16 divs(s32 a, s16 b) { __asm__("divs.w %1,%0" : "+d"(a) : "d"(b) : "cc"); return (s16)a; }
/* whole pixels of an 8-bit fraction; kept away from the compiler, which would read a word at an odd address */
static inline s16 px8(s32 v) { __asm__("asr.l #8,%0" : "+d"(v) : : "cc"); return (s16)v; }
static inline s16 iabs(s16 a) { return a < 0 ? -a : a; }
char *num(char *p, u16 v);
/* sound */
enum { S_KICK, S_PASS, S_WHISTLE, S_WHISTLE3, S_POST, S_SAVE, S_MOVE, S_OK, S_TACKLE, S_NET };
void snd_init(void); void snd_tick(void); void sfx(u8 n); void music(u8 n); void crowd(u8 level); void cheer(u8 size);
