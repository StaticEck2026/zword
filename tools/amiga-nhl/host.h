typedef unsigned char u8; typedef unsigned short u16; typedef unsigned long u32; typedef short s16; typedef long s32; typedef signed char s8;
typedef volatile u16 vu16; typedef volatile u8 vu8; typedef volatile u32 vu32;
#define CUSTOM(o) (*(vu16*)(0xdff000+(o)))
#define CUSTOML(o) (*(vu32*)(0xdff000+(o)))
#define CIAA(r) (*(vu8*)(0xbfe001+(r)*0x100))
#define CIAB(r) (*(vu8*)(0xbfd000+(r)*0x100))
/* the game's own variables: cartridge RAM address with the top bit off */
#define GW(a) (*(vu16*)((a)-0x8000))
#define GS(a) (*(volatile s16*)((a)-0x8000))
#define GB(a) (*(vu8*)((a)-0x8000))
#define GL(a) (*(vu32*)((a)-0x8000))
/* chip memory */
#define RSTR 64
#define RINK 0x100000                   /* background: three planes, then the shared plane twice and its clean copy */
#define RPL 0xaa00
#define SKB 0x140000                    /* player planes, two buffers */
#define SKSIZE 0xa800
#define TBM 0x140000                    /* text and picture screens share that memory: 7 planes of 40 bytes */
#define TSTR 280
extern u8 rom0[],tiles0[],lmap0[];           /* these move to fast memory when there is some */
#define ROM ((u32)rom0)
#define TILES ((u32*)tiles0)
#define LMAP ((u16*)lmap0)
#define COPB 0x16a000
#define COPSZ 0x1000
#define HUDS 0x16d000
#define HUDSZ 0xe10
#define NOISE 0x174100u                 /* the crowd: 4096 random dots, then silence */
#define SNDBASE 0x1acc00u               /* songs, drums, instruments; loaded at 0x100000 and moved here at the start */
#include "crowd.h"
#define SRAM ((u8*)0x176000)
#define FRONT ((u8*)0x178000)           /* glass in front of the players */
#define FRSTR 48                       /* its rows, each four times over: one for every plane of the players */
#define CHAINB 0x17c200                 /* the copper's per-band lists, one per buffer */
#define CHSZ 0x3800
#define FIGBASE (CHAINB+2*CHSZ)         /* background of the face-off window */
#define CACHE0 (FIGBASE+0x1400)
#ifndef CACHE1
#define CACHE1 0x1a3400                  /* then the tables of the moving spectators (match.c), up to the sound */
#endif
/* the blitter's list, where the interrupt can reach it with short addresses (text in the cartridge's header) */
#define bqget (*(struct Blit*volatile*)0x120)
#define bqend (*(struct Blit*volatile*)0x124)
#define bqidle (*(vu16*)0x128)
#define hold (*(vu16*)0x12a)            /* only write things down, start nothing */
#define bq (*(struct Blit**)0x12c)
#define rget (*(struct Blit**)0x130)
#define rend (*(struct Blit**)0x134)
#define clget (*(u32**)0x138)
#define clend (*(u32**)0x13c)
typedef struct{u32 d[8],a[7];}Regs;
/* plain divisions: the compiler's short cut for these uses a multiplication that the 68060 does not have */
static inline s32 dv(s32 a,s32 b){asm("divs.l %1,%0":"+d"(a):"d"(b):"cc");return a;}
static inline void bwait(void){CUSTOM(0x02);while(CUSTOM(0x02)&0x4000);}
