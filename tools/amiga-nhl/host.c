/* NHL '94 for the Amiga 1200: native engine. The hockey itself is the original 68000 code; everything that is seen, heard
   or pressed goes through here and drives the Amiga's own chips. */
#include "host.h"
extern void set_cacr(u32),irq_none(void),irq_l2(void),irq_l3(void),irq_l4(void),irq_l6(void),irq_crash(void),trap_d0(void),trap_d3(void),trap_a1(void);
extern vu32 vsteps,qend;extern vu16 rendering;
void*vectors[64];
u16 mbox[16],vscrB[4],vscrA[4],winbox[4],hscr[4],winbox2[4],zerow;
#ifndef PROFN
#define PROFN 8000
#endif
#ifndef PCOND
#define PCOND !mode||steps<2000||hudtop<0xb0
#endif
vu32 vblanks,steps;static u8 pal50;static u16 top;
static u16 curpal[64];static volatile u8 paldirty,mode;    /* mode: 0 text and pictures, 1 rink */
/* ---- serial report, for testing */
static void ser(u8 c){CUSTOM(0x32)=30;CUSTOM(0x30)=0x100|c;{u32 n=0;while(!(CUSTOM(0x18)&0x2000)&&++n<20000);}}
void str(const char*s){while(*s)ser(*s++);}
void hex(u32 v){s32 i;for(i=28;i>=0;i-=4)ser("0123456789abcdef"[(v>>i)&15]);ser(' ');}
void crash(u32*r){u32 i;u16*f=(u16*)(r+16);str("\nCRASH vector ");hex(f[3]);str("sr ");hex(f[0]);str("pc ");hex(*(u32*)(f+1));str("\nregs ");for(i=0;i<16;i++)hex(r[i]);str("\nbelow ");{u32*q=(u32*)(f+4);for(i=60;i>16+4;i--)hex(q[-(s32)i-0]);}
#ifdef STATS
 str("\ncalls ");{extern u32 tri;extern u32 tring[];for(i=0;i<32;i++){u32 k=((tri>>3)+1+i)&31;hex(tring[k*2]);hex(tring[k*2+1]);str("; ");}}
#endif
 {u32 p=*(u32*)(f+1);if(p>=16&&p<0x200000&&!(p&1)){str("\ncode ");for(i=0;i<8;i++)hex(((u32*)(p-16))[i]);}}
 str("\nstack ");for(i=0;i<24;i++)hex(((u32*)(f+4))[i]);str("\n");CUSTOM(0x96)=0x7fff;CUSTOM(0x180)=0xf00;}
#if defined(STATS)||defined(PROFILE)
u32 now(void){u32 a,b;do{a=CIAB(8)|CIAB(9)<<8;b=CIAB(8)|CIAB(9)<<8;}while(a!=b);return b&0xffff;}
u32 tdraw,ndraw,mdraw,frm0;
#endif
#ifdef SHOT0
void hold(void){static u32 next=SHOT0,n;if(steps>=next){next+=SHOTN;str("HOLD ");hex(steps);while(!(CUSTOM(0x18)&0x4000));CUSTOM(0x9c)=0x800;if(++n>=SHOTS)str("DONE");}}
#endif
/* ---- controls */
static volatile u8 key[128];
void level2(void){u8 i=CIAA(13);CUSTOM(0x9c)=8;CUSTOM(0x9c)=8;if(i&8){u8 k=CIAA(12);CIAA(14)|=0x40;k=~((k>>1)|(k<<7));key[k&127]=!(k&128);
 for(i=0;i<3;i++){u8 l=*(vu8*)0xdff006;while(*(vu8*)0xdff006==l);}CIAA(14)&=~0x40;}}
/* bits as the game wants them: up down left right B C A start */
static u16 cdpad(u32 n){u32 i,r=0,fir=n?0x80:0x40,dat=n?0x4000:0x400;   /* CD32 pad: seven buttons shifted out */
 CIAA(2)|=fir;CIAA(0)&=~fir;CUSTOM(0x34)=n?0x2f00:0xf200;
 for(i=0;i<9;i++){u32 k;for(k=0;k<4;k++)(void)CIAA(0);if(!(CUSTOM(0x16)&dat))r|=1<<i;CIAA(0)|=fir;CIAA(0)&=~fir;}
 CIAA(2)&=~fir;CUSTOM(0x34)=0xff00;return r;}
static u32 joy(u32 n){u16 d=CUSTOM(n?0x0c:0x0a),c;u32 r=0;
 if((d^(d>>1))&1)r|=2;if(((d>>8)^(d>>9))&1)r|=1;if(d&0x200)r|=4;if(d&2)r|=8;
 {static u8 there[2],wt[2];c=0;if(there[n]||!wt[n]){c=cdpad(n);there[n]=(c&0x180)==0x80;wt[n]=60;}else wt[n]--;}   /* look for a CD32 pad once a second */
 if((c&0x180)==0x80){if(c&2)r|=0x10;if(c&1)r|=0x20;if(c&12)r|=0x40;if(c&0x40)r|=0x80;}   /* a real CD32 pad ends with this pattern */
 else{if(!(CIAA(0)&(n?0x80:0x40)))r|=0x10;if(!(CUSTOM(0x16)&(n?0x4000:0x400)))r|=0x20;}
 return r;}
#ifdef AUTOPLAY
static u32 rnd(void){static u32 r=AUTOPLAY;r=r*1103515245+12345;return r>>16;}
static u32 autop(void){static u32 h,off=300;u32 t=steps;      /* Start until a match is on, then play at random */
 if(mode)off=0;else off++;
 if(off>=300)return t%150<8?0x80:0;
 if(!mode)return 0;
 if(t%11==0){h=(rnd()&15);if((h&3)==3)h&=~3;if((h&12)==12)h&=~12;if(rnd()&1)h|=0x10<<(rnd()%3);}return h;}
#endif
#ifdef SCRIPT
static const u16 script[]={SCRIPT,0xffff};       /* time, buttons */
static u32 autop(void){u32 i;for(i=0;script[i]!=0xffff;i+=2)if(steps>=script[i]&&steps<script[i]+8)return script[i+1];return 0;}
#endif
static void pads(void){u32 a=joy(1),b=joy(0);
 if(key[0x4c])a|=1;if(key[0x4d])a|=2;if(key[0x4f])a|=4;if(key[0x4e])a|=8;                 /* cursor keys */
 if(key[0x31])a|=0x40;if(key[0x32])a|=0x10;if(key[0x33])a|=0x20;if(key[0x44]||key[0x40])a|=0x80;    /* Z X C, Return or space */
 if(key[0x11])b|=1;if(key[0x21])b|=2;if(key[0x20])b|=4;if(key[0x22])b|=8;                 /* W S A D */
 if(key[0x24])b|=0x40;if(key[0x25])b|=0x10;if(key[0x26])b|=0x20;if(key[0x41])b|=0x80;     /* G H J, backspace */
#if defined(AUTOPLAY)||defined(SCRIPT)
 a|=autop();
#endif
 if((a&3)==3)a&=~3;if((a&12)==12)a&=~12;if((b&3)==3)b&=~3;if((b&12)==12)b&=~12;
 GB(0xbef6)=~a;GB(0xbef7)=~b;GB(0xbef8)=0xff;GB(0xbef9)=0xff;}
/* ---- palette */
static u16 amicol(u16 w){return ((w&15)<<8)|(w&0xf0)|((w>>8)&15);}
static u8 fadech;
void c_fade(Regs*r){s16 f=GS(0xbd26);u32 c,i,sh;(void)r;
 if(f<0)return;
 if(f==0x64){for(i=0;i<64;i++)curpal[i]=GW(0xbd28+i*2)&0xeee;GB(0xbd26)=0xff;paldirty=1;return;}
 f--;GW(0xbd26)=f;if(f<0||f>0x18)return;
 sh=(f%3)*4;c=0xe<<sh;
 for(i=0;i<64;i++){u16 a=curpal[i]&c,b=GW(0xbd28+i*2)&c;if(a!=b){curpal[i]+=a<b?2<<sh:-(2<<sh);fadech=1;}}
 if(!sh&&fadech){fadech=0;paldirty=1;}}      /* blue, green and red take turns; they are shown together */
void c_palnow(Regs*r){u32 i;(void)r;for(i=0;i<64;i++)curpal[i]=GW(0xbd28+i*2)&0xeee;GB(0xbd26)=0xff;paldirty=1;}
#include "tile.c"
#include "match.c"
#include "sound.c"
#ifdef PROFILE
#define ph ((u16*)0x1e8000)
static u32 pn;                     /* samples: 0-7167 host per 16 bytes, 7168-8191 game per 128 */
u32 pcalls;void prof(u32 pc){u32 i;pcalls++;(void)CIAB(13);CUSTOM(0x9c)=0x2000;CUSTOM(0x9c)=0x2000;if(PCOND)return;if(!pn++)for(i=0;i<8192;i++)ph[i]=0;
 i=pc<0x20000?7168+(pc>>7):pc>=0x2e000&&pc<0x4a000?(pc-0x2e000)>>4:pc>=0xf6000&&pc<0x100000?7168+512+((pc-0xf6000)>>7):7168;ph[i]++;
 if(pn>=PROFN){CUSTOM(0x9a)=0x2000;for(i=0;i<8192;i++)if(ph[i]){str("P ");hex(i<7168?0x2e000+(i<<4):i<7680?(i-7168)<<7:0xf6000+((i-7680)<<7));hex(ph[i]);str("\n");}str("DONE");}}
#endif
/* ---- frame interrupt */
u32 sndt,sndm,sndc[4];
u32 vbl_pre(void){u32 n=1;static u32 acc;vblanks++;
#ifdef PROFILE
 {static u32 lp;if(pcalls==lp){(void)CIAB(13);CIAB(13)=0x81;CUSTOM(0x9c)=0x2000;CUSTOM(0x9a)=0xa000;CIAB(14)=0x11;}lp=pcalls;}
#endif

 if(palgo&&mode){palgo=0;while(((CUSTOML(4)>>8)&0x1ff)<3);pal_burst(palbuf);}        /* the copper is idle here, so the colour banks are ours */

 if(!mode){                                          /* the beam is above the picture: show a new screen, change colours */
  if(tgo){tgo=0;CUSTOML(0x80)=COPB+2*COPSZ;CUSTOM(0x88)=0;CUSTOM(0x96)=0x81a0;}
  if(paldirty){static u8 held;                       /* coming out of black: wait until the picture is finished */
   if(palblack&&held<60&&(rendering||tile_pending()))held++;else{held=0;paldirty=0;tile_palette();}}}
 if(pal50){acc+=1;if(acc>=5){acc=0;n=2;}}           /* 50 pictures, 60 game steps a second */
 steps+=n;return n;}
u32 vbl_post(void){
#ifdef SHOT0
 if(!rendering)hold();
#endif
#ifdef STATS
 {static u32 n,lf,st;extern u32 st_comp,st_obj,st_slow,st_late,st_kick;if(++n>=120){u32 f=GW(0xb03e);n=0;str("t ");hex(steps);
#ifdef PROFILE
 str("prof ");hex(pcalls);hex(pn);
#endif
 hex(mode);str("draw/pic ");hex(ndraw);hex(ndraw?tdraw/ndraw:0);hex(mdraw);str("obj ");hex(st_obj);hex(st_slow);hex(st_comp);hex(st_late);hex(st_kick);{extern u32 lastpc;str("pc ");hex(lastpc);}{extern u32 sndt,sndm,sndc[4];str("snd ");hex(sndt/120);hex(sndm);hex(sndc[0]);hex(lastsnd);sndt=sndm=0;}str("hnd ");hex(GL(0xb03a));hex(GW(0xbf78)<<16|GW(0xc2ec));{extern u32 op[2][11],hist[2][7];u32 i;str("OP");for(i=0;i<22;i++)hex(((u32*)op)[i]);str(" HI");for(i=0;i<14;i++)hex(((u32*)hist)[i]);}str("\n");tdraw=ndraw=mdraw=st_obj=st_slow=st_comp=st_late=st_kick=0;}}
#endif
#ifdef CHKCOP
 {static u8 sd;static u32 lb;extern void chkdump(void);u32 d=CUSTOM(2)&0x3ff,e=CUSTOM(0x1c);if(mode&&!mstart&&!sd&&vblanks>1200){if(!lb&&(d&0x3a0)==0x3a0)lb=e;if(lb&&((d&0x3e0)!=0x3e0&&(d&0x3e0)!=0x3a0||e!=lb)){sd=1;str("BADDMA ");hex(d);hex(e);hex(lb);hex(steps);chkdump();}}}
#endif
#ifdef QUICK
 if(mode&&GW(0xc468)>QUICK)GW(0xc468)=QUICK;       /* test: short periods */
#endif
 {static u16 wait;if(!mode||match_view())wait=0;else if(wait<600)wait++;       /* new graphics are being unpacked and the rink was not cleared: the last picture stays */
 if(mode&&!match_view()&&(!rinkok||GL(0xb03a)!=0x15e4c||wait>=300))if(!(GB(0xbf78)&1)){
#ifdef TRLOG
 str("LEAVE ");hex(steps);hex(GL(0xb03a));str("\n");
#endif
 mode=0;tile_all();}}
 if(paldirty&&mode){paldirty=0;match_palette();}
 if(mode)return 0;
 if(rendering)return 0;
 if(vblanks-scrchg<5){u32 i,v=0;for(i=0;i<64;i++)v|=curpal[i];if(!v)return 0;}      /* faded to black and still loading: drawing can wait */
 if(!tile_pending())return 0;
 rendering=1;return 1;}
/* ---- saved data: 8 K that the game treats as battery memory */
void c_sramw(Regs*r){u8*s=(u8*)r->a[0],*d=SRAM+(u16)r->d[0];u32 n=r->d[1];while(n--)*d++=*s++;}
void c_sramr(Regs*r){u8*d=(u8*)r->a[0],*s=SRAM+(u16)r->d[0];u32 n=r->d[1];while(n--)*d++=*s++;}
void host_main(void){
 sound_move();                              /* first of all: it was loaded where the pictures go */u32 i;vu32*z;
 CUSTOM(0x9a)=0x7fff;CUSTOM(0x9c)=0x7fff;CUSTOM(0x96)=0x7fff;
 for(i=0;i<64;i++)vectors[i]=irq_crash;
 for(i=24;i<32;i++)vectors[i]=irq_none;vectors[26]=irq_l2;vectors[27]=irq_l3;vectors[28]=irq_l4;
#ifdef PROFILE
 vectors[30]=irq_l6;
#endif
 vectors[33]=trap_d0;vectors[34]=trap_d3;vectors[35]=trap_a1;
 for(z=(vu32*)0x2f00;(u32)z<0x7600;)*z++=0;
 for(z=(vu32*)RINK;(u32)z<CACHE0;)*z++=0;
 for(i=0;i<64;i++)curpal[i]=0;
 CIAA(13)=0x7f;(void)CIAA(13);CIAA(14)=0;CIAA(13)=0x88;CIAA(2)=3;
 {extern u32 cacrv;set_cacr(cacrv);}
#ifdef FORCE50
 pal50=1;
#else
 pal50=0;if(!(CIAA(0)&0x40))pal50=1;
#endif
                /* hold the left mouse button while loading for a 50 Hz picture */
 CUSTOM(0x1dc)=pal50?0x20:0;top=pal50?0x30:0x1e;
 tables();tile_init();match_init();sound_init();
 str("NHL host up ");hex(pal50);hex(ROM);str("\n");
 CUSTOM(0x96)=0x8640;                       /* the blitter; the picture is switched on with the first finished screen */
 CUSTOM(0x9c)=0x7fff;CUSTOM(0x9c)=0x7fff;CUSTOM(0x9a)=0xc028;audio_start();
#ifdef BENCH
 {extern void bench1(void),bench2(void),bench3(void),bench4(void);void(*f[4])(void)={bench1,bench2,bench3,bench4};u32 q,t;CUSTOM(0x9a)=0x7fff;
  for(q=0;q<4;q++){while(CUSTOML(4)&0x1ff00);while(!(CUSTOML(4)&0x1ff00));t=(CUSTOML(4)>>8)&0x1ff;f[q]();t=((CUSTOML(4)>>8)&0x1ff)-t;str("BENCH ");hex(q+1);hex(t);str("\n");}str("DONE");for(;;);}
#endif
#ifdef PROFILE
 CIAB(13)=0x7f;(void)CIAB(13);CIAB(4)=997&255;CIAB(5)=997>>8;CUSTOM(0x9c)=0x2000;CUSTOM(0x9a)=0xa000;CIAB(13)=0x81;CIAB(14)=0x11;
#endif
}
void*memcpy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;while(n--)*a++=*b++;return d;}
void*memset(void*d,int v,u32 n){u8*a=d;while(n--)*a++=v;return d;}
