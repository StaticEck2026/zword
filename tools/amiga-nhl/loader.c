typedef unsigned char u8;typedef unsigned short u16;typedef unsigned long u32;typedef long s32;
#define FASTN 510
#define EXEC (*(void**)4)
extern u32 oscall(void*base,s32 ofs,u32 d0,u32 d1,u32 d2,u32 d3,u32 a1);extern u8 mover[],mover_end[];
u32*mv_mem;static void*dos;
static void say(const char*s){u32 n=0,o=oscall(dos,-60,0,0,0,0,0);while(s[n])n++;if(o)oscall(dos,-48,0,o,(u32)s,n,0);}
static void ser(const char*s){while(*s){u32 n=0;*(volatile u16*)0xdff032=30;*(volatile u16*)0xdff030=0x100|*s++;while(!(*(volatile u16*)0xdff018&0x2000)&&++n<20000);}}
static void num(u32 v){static char b[12];s32 i;for(i=0;i<8;i++)b[i]="0123456789abcdef"[(v>>(28-4*i))&15];b[8]=' ';b[9]=0;ser(b);}
static u32 al(u32 n,u32 f){return oscall(EXEC,-198,n,f,0,0,0);}
static u32 pg[PAGES];static u32 blk[256][2];
#ifdef FLOPPY
#include "unpack.h"
#define MAGIC 0x4e484c32
#else
#define MAGIC 0x4e484c31
#endif
s32 load_files(void){u32 h,n=0,nb=0,i,hd[4],big;u16 at;
 dos=(void*)oscall(EXEC,-552,0,0,0,0,(u32)"dos.library");if(!dos)return 1;
 at=*(u16*)((u8*)EXEC+296);if(!(at&2)||((*(volatile u16*)0xdff004>>8)&0x7f)<0x22){say("This game needs an Amiga 1200 or 4000 (68020 and AGA chips).\n");return 1;}
 ser("NHL loader chip free ");num(oscall(EXEC,-216,0,2,0,0,0));num(oscall(EXEC,-216,0,0x20002,0,0,0));num(oscall(EXEC,-216,0,0,0,0,0));
 h=oscall(dos,-30,0,(u32)"PROGDIR:NHL94.dat",1005,0,0);if(!h){say("NHL94.dat was not found next to the program.\n");return 1;}
 if(oscall(dos,-42,0,h,(u32)hd,16,0)!=16||hd[0]!=MAGIC){say("NHL94.dat is damaged.\n");goto bad;}
 /* table, page mover and stack: must be out of the way of the first megabyte */
 mv_mem=(u32*)al(4096,0x50002);if(!mv_mem||(u32)mv_mem<PAGES*4096){say("Not enough free memory at the top of chip RAM.\n");goto bad;}
 say("NHL '94 for the Amiga 1200 - loading...\n");
 mv_mem[510]=al(0x202000,4);      /* an accelerator board: 2 MB of its fast memory for the program */
 say(mv_mem[510]?"Fast memory found: using the fast memory version.\n":"No fast memory (2 MB in one piece): using the standard A1200 version.\n");
#ifdef FLOPPY
 Z=(struct unp*)al(sizeof(struct unp),0x40000);if(!Z){say("Not enough free memory.\n");goto bad;}      /* from the top, out of the way */
#endif
 mv_mem[511]=at&0x88?0x80008000:at&4?0x909:9;mv_mem[509]=at&0x88;
 while(n<PAGES){u32 p,q,k;big=oscall(EXEC,-216,0,0x20000,0,0,0);if(big>(PAGES-n)*4096+4096)big=(PAGES-n)*4096+4096;big&=~7;
  if(big<8192||nb>=256||!(p=al(big,0))){say("Not enough free memory. The game needs about 1.4 MB: close other programs, or start it without Workbench.\n");goto bad;}
  blk[nb][0]=p;blk[nb++][1]=big;q=(p+4095)&~4095;for(k=0;q+4096<=p+big&&n<PAGES;q+=4096)pg[n++]=q;}
#ifdef FLOPPY
 {u32 sum=0;if(unpack(h)){say("\nThe disk could not be read.\n");goto bad;}say("\n");
  for(i=0;i<PAGES;i++){u32*p=(u32*)pg[i],k;for(k=1024;k;k--)sum=(sum<<1|sum>>31)^*p++;}if(sum!=hd[2]){say("NHL94.dat is damaged.\n");goto bad;}
  oscall(EXEC,-210,sizeof(struct unp),0,0,0,(u32)Z);Z=0;}
#else
 for(i=0;i<PAGES;){u32 k=1;while(i+k<PAGES&&pg[i+k]==pg[i]+k*4096)k++;if(oscall(dos,-42,0,h,pg[i],k*4096,0)!=k*4096){say("NHL94.dat is damaged.\n");goto bad;}i+=k;}
#endif
 oscall(dos,-36,0,h,0,0,0);
 for(i=0;i<PAGES;i++)mv_mem[i]=pg[i];
 {u8*d=(u8*)mv_mem+2048,*s=mover;while(s<mover_end)*d++=*s++;}
 ser("loaded, top at ");num((u32)mv_mem);ser("\n");
 return 0;
bad:
#ifdef FLOPPY
 if(Z)oscall(EXEC,-210,sizeof(struct unp),0,0,0,(u32)Z);
#endif
 if(mv_mem&&mv_mem[510])oscall(EXEC,-210,0x202000,0,0,0,mv_mem[510]);while(nb--)oscall(EXEC,-210,blk[nb][1],0,0,0,blk[nb][0]);if(mv_mem)oscall(EXEC,-210,4096,0,0,0,(u32)mv_mem);oscall(dos,-36,0,h,0,0,0);return 1;}
