/* A small Master System for tracing: Z80, VDP mode 4, PSG log. Everything lives in one struct, so a state is a plain copy. */
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <stdio.h>
typedef uint8_t u8;typedef uint16_t u16;typedef uint32_t u32;typedef int8_t s8;typedef uint64_t u64;
#define MAXBP 64
typedef struct{u32 frame,cyc;u8 v;u8 pad[3];}psgev;
typedef struct{u32 frame;u16 pc,af,bc,de,hl,ix,iy,sp;u16 bank;u16 ret;u16 x[6];}bpev;
typedef struct{
 u8 r[8];u8 r2[8];u16 ix,iy,sp,pc;u8 i,rr,iff1,iff2,im,halt,eiwait;
 u8 ram[8192],map[4],cart[32768];
 u8 vram[16384],cram[32],vr[16];u16 va;u8 vc,vlat,vbuf,vfirst,vst,lcnt,lirq,hlat;int line,cyc;u32 frame;u64 total;
 u8 pad1,pad2,pause;u8 sx;
}st;
static st S;static u8*rom;static u32 romn;
u8 fb[192*256];u32 fbrgb[192*256];
u8*cov;u32*rdpc;u8*vsrc;            /* cov: 1 opcode 2 operand 4 data read; rdpc: who read it first */
u32 vw[16384];                      /* pc that last wrote each vram byte */
u32 ramw[8192];                     /* pc that last wrote each ram byte */
static psgev*pl;static u32 pln,plm;static bpev*bl;static u32 bln,blm;static u32 bp[MAXBP];static int nbp;static u8 bpmap[65536];
static u32 wlo=1,whi=0;typedef struct{u32 frame;u32 pc;u16 a;u8 v,o;}wev;static wev*wl;static u32 wln,wlm;
static u32 curpc;static int opf;
int lines=313;                       /* 313: Europe (50 Hz), 262: 60 Hz */
u8*slots;                            /* per ROM byte: bits 0-2 run in slot 0-2, bits 4-6 read as data through that slot */
typedef struct{u32 from,to,n;}edge;edge*ed_;u32 edn;   /* where jumps, calls and returns went, as places in the ROM */
static void addedge(u32 a,u32 b){u32 h=(a*2654435761u^b*40503u*65537u)>>12&0xfffff;while(ed_[h].n&&!(ed_[h].from==a&&ed_[h].to==b))h=(h+1)&0xfffff;if(!ed_[h].n){ed_[h].from=a;ed_[h].to=b;edn++;}ed_[h].n++;}
int stp;
#define A S.r[7]
#define F S.r[6]
#define B S.r[0]
#define C S.r[1]
#define D S.r[2]
#define E_ S.r[3]
#define H S.r[4]
#define L S.r[5]
#define HL (H<<8|L)
#define BC (B<<8|C)
#define DE (D<<8|E_)
static inline u32 phys(u16 a){u32 b;if(a<0x400)return a;if(a<0x4000)b=S.map[1];else if(a<0x8000)b=S.map[2];else b=S.map[3];return((b*16384u)%romn)+(a&0x3fff);}
static u8 rd0(u16 a,int k){if(a>=0xc000)return S.ram[a&8191];if(a>=0x8000&&(S.map[0]&8))return S.cart[a&0x3fff|(S.map[0]&4?0x4000:0)];
 u32 p=phys(a);cov[p]|=k;slots[p]|=(k==4?16:1)<<(a>>14);if(k==4){if(!rdpc[p])rdpc[p]=curpc|0x80000000;}return rom[p];}
int hiw;u32 hipc[64];static u8 rd(u16 a){if(a>=0xdf00&&a!=0xffff){hipc[hiw&63]=curpc;hiw++;}return rd0(a,4);}
static void wr(u16 a,u8 v){if(a>=0xc000){if(a>=0xdf00&&(a!=0xffff||rom[curpc&0x7ffff]!=0x32))hiw++;u16 o=a&8191;if(o>=wlo&&o<=whi&&wln<wlm){wl[wln++]=(wev){S.frame,curpc,a,v,S.ram[o]};}S.ram[o]=v;ramw[o]=curpc;if(a>=0xfffc)S.map[a&3]=v;}else if(a>=0x8000&&(S.map[0]&8))S.cart[a&0x3fff|(S.map[0]&4?0x4000:0)]=v;}
static u8 ft(void){u8 v=rd0(S.pc,opf?2:1);opf=1;S.pc++;return v;}
static u16 ft2(void){u16 a=ft();return a|ft()<<8;}
static u16 rd2(u16 a){u16 v=rd(a);return v|rd(a+1)<<8;}
static void wr2(u16 a,u16 v){wr(a,v);wr(a+1,v>>8);}
static u8 vcount(void){int l=S.line;return lines==262?(l<=0xda?l:l-6):(l<=0xf2?l:l-57);}
static u8 in(u8 p){S.cyc+=0;if(p<0x40)return 0xff;if(p<0x80)return p&1?(S.cyc*3/4)&255:vcount();
 if(p<0xc0){if(p&1){u8 v=S.vst|0x1f;S.vst=0;S.vlat=0;S.lirq=0;return v;}{u8 v=S.vbuf;S.vlat=0;S.vbuf=S.vram[S.va&0x3fff];S.va++;return v;}}
 if(p&1)return S.pad2;return S.pad1;}
static void out(u8 p,u8 v){if(p<0x40)return;if(p<0x80){if(pln<plm)pl[pln++]=(psgev){S.frame,S.line*228+S.cyc,v};return;}
 if(p<0xc0){if(p&1){if(!S.vlat){S.vfirst=v;S.va=S.va&0x3f00|v;S.vlat=1;}else{S.vlat=0;S.vc=v>>6;S.va=(v&63)<<8|S.vfirst;if(S.vc==0){S.vbuf=S.vram[S.va&0x3fff];S.va++;}else if(S.vc==2)S.vr[v&15]=S.vfirst;}}
  else{S.vlat=0;S.vbuf=v;if(S.vc==3)S.cram[S.va&31]=v;else{S.vram[S.va&0x3fff]=v;vw[S.va&0x3fff]=curpc;}S.va++;}}}
#define SF 128
#define ZF 64
#define HF 16
#define PF 4
#define NF 2
#define CF 1
static u8 par[256],szp[256];
static u8 ctl[256];
static void init(void){for(int o=0;o<256;o++)ctl[o]=o==0xdd||o==0xfd?9:(o==0xe9||(o&0xc7)==0xc7||(o&0xc7)==0xc0||o==0xc9)?1:(o==0x18||(o&0xe7)==0x20||o==0x10)?2:((o&0xc7)==0xc2||o==0xc3||(o&0xc7)==0xc4||o==0xcd)?3:0;for(int i=0;i<256;i++){int p=0;for(int k=0;k<8;k++)p^=i>>k&1;par[i]=p?0:PF;szp[i]=(i&0xa8)|(i?0:ZF)|par[i];}}
static u8 sz(u8 v){return(v&0xa8)|(v?0:ZF);}
static void alu(int o,u8 v){u8 a=A;int r;switch(o){
 case 0:case 1:r=a+v+(o==1?F&1:0);F=sz(r)|((a^v^r)&HF)|((~(a^v)&(a^r)&0x80)>>5)|(r>>8&1);A=r;break;
 case 2:case 3:case 7:r=a-v-(o==3?F&1:0);F=sz(r)|((a^v^r)&HF)|(((a^v)&(a^r)&0x80)>>5)|(r>>8&1)|NF;if(o!=7)A=r;else F=F&~0x28|v&0x28;break;
 case 4:A&=v;F=szp[A]|HF;break;case 5:A^=v;F=szp[A];break;case 6:A|=v;F=szp[A];break;}}
static u8 inc8(u8 v){u8 r=v+1;F=F&1|sz(r)|((r&15)?0:HF)|(r==0x80?PF:0);return r;}
static u8 dec8(u8 v){u8 r=v-1;F=F&1|sz(r)|((v&15)?0:HF)|(v==0x80?PF:0)|NF;return r;}
static u8 rot(int o,u8 v){u8 r,c;switch(o){case 0:c=v>>7;r=v<<1|c;break;case 1:c=v&1;r=v>>1|c<<7;break;case 2:c=v>>7;r=v<<1|(F&1);break;case 3:c=v&1;r=v>>1|(F&1)<<7;break;
 case 4:c=v>>7;r=v<<1;break;case 5:c=v&1;r=v>>1|(v&128);break;case 6:c=v>>7;r=v<<1|1;break;default:c=v&1;r=v>>1;}F=szp[r]|c;return r;}
static void push(u16 v){int k=hiw;S.sp-=2;wr2(S.sp,v);hiw=k;}
static u16 pop(void){int k=hiw;u16 v=rd2(S.sp);hiw=k;S.sp+=2;return v;}
static int cc(int y){switch(y){case 0:return!(F&ZF);case 1:return F&ZF;case 2:return!(F&CF);case 3:return F&CF;case 4:return!(F&PF);case 5:return F&PF;case 6:return!(F&SF);default:return F&SF;}}
static u16 ix16;static int px;   /* prefix: 0 none 1 ix 2 iy */
static u16 hl(void){return px==0?HL:px==1?S.ix:S.iy;}
static void shl(u16 v){if(px==0){H=v>>8;L=v;}else if(px==1)S.ix=v;else S.iy=v;}
static u16 ea(void){if(!px)return HL;S.cyc+=8;return hl()+(s8)ft();}
static u8 g8(int z){if(z==6)return rd(ea());if(px&&z==4)return hl()>>8;if(px&&z==5)return hl();return z==7?A:S.r[z];}
static void p8(int z,u8 v){if(z==6)wr(ea(),v);else if(px&&z==4)shl(hl()&255|v<<8);else if(px&&z==5)shl(hl()&0xff00|v);else if(z==7)A=v;else S.r[z]=v;}
static u16 rp(int p){return p==0?BC:p==1?DE:p==2?hl():S.sp;}
static void srp(int p,u16 v){if(p==0){B=v>>8;C=v;}else if(p==1){D=v>>8;E_=v;}else if(p==2)shl(v);else S.sp=v;}
static void add16(u16 v){u16 a=hl();u32 r=a+v;F=F&0xc4|(r>>16&1)|((a^v^r)>>8&HF)|(r>>8&0x28);shl(r);}
static const u8 cy[256]={4,10,7,6,4,4,7,4,4,11,7,6,4,4,7,4,8,10,7,6,4,4,7,4,12,11,7,6,4,4,7,4,7,10,16,6,4,4,7,4,7,11,16,6,4,4,7,4,7,10,13,6,11,11,10,4,7,11,13,6,4,4,7,4,
#define R8 4,4,4,4,4,4,7,4
R8,R8,R8,R8,R8,R8,7,7,7,7,7,7,4,7,R8,R8,R8,R8,R8,R8,R8,R8,R8,
5,10,10,10,10,11,7,11,5,10,10,0,10,17,7,11,5,10,10,11,10,11,7,11,5,4,10,11,10,0,7,11,5,10,10,19,10,11,7,11,5,4,10,4,10,0,7,11,5,10,10,4,10,11,7,11,5,6,10,4,10,0,7,11};
static void cb(void){u16 a=0;int m=px;if(m)a=ea()+0,S.cyc+=-8+15;u8 o=ft();S.rr++;int x=o>>6,y=o>>3&7,z=o&7;px=0;u8 v;int mem=m||z==6;if(!m){a=HL;S.cyc+=z==6?(x==1?12:15):8;}else S.cyc+=x==1?5:8;
 v=mem?rd(a):(z==7?A:S.r[z]);
 if(x==0)v=rot(y,v);else if(x==1){F=F&1|HF|((v>>y&1)?(y==7?SF:0):ZF|PF)|v&0x28;return;}else if(x==2)v&=~(1<<y);else v|=1<<y;
 if(mem){wr(a,v);if(m&&z!=6){if(z==7)A=v;else S.r[z]=v;}}else if(z==7)A=v;else S.r[z]=v;}
static void ed(void){u8 o=ft();S.rr++;px=0;int x=o>>6,y=o>>3&7,z=o&7,p=y>>1,q=y&1;S.cyc+=8;
 if(x==1)switch(z){
  case 0:{u8 v=in(C);F=F&1|szp[v];if(y!=6)p8(y,v);S.cyc+=4;break;}
  case 1:out(C,y==6?0:g8(y));S.cyc+=4;break;
  case 2:{u16 a=HL,v=rp(p);u32 r;if(q){r=a+v+(F&1);F=(r>>8&0xa8)|((r&0xffff)?0:ZF)|((a^v^r)>>8&HF)|((~(a^v)&(a^r)&0x8000)>>13)|(r>>16&1);}else{r=a-v-(F&1);F=(r>>8&0xa8)|((r&0xffff)?0:ZF)|((a^v^r)>>8&HF)|(((a^v)&(a^r)&0x8000)>>13)|(r>>16&1)|NF;}H=r>>8;L=r;S.cyc+=7;break;}
  case 3:{u16 a=ft2();if(q)srp(p,rd2(a));else wr2(a,rp(p));S.cyc+=12;break;}
  case 4:{u8 v=A;A=0;alu(2,v);break;}
  case 5:S.pc=pop();S.iff1=S.iff2;S.cyc+=6;break;
  case 6:{static const u8 m[8]={0,0,1,2,0,0,1,2};S.im=m[y];break;}
  case 7:switch(y){case 0:S.i=A;S.cyc++;break;case 1:S.rr=A;S.cyc++;break;case 2:A=S.i;F=F&1|sz(A)|(S.iff2?PF:0);S.cyc++;break;case 3:A=S.rr&0x7f;F=F&1|sz(A)|(S.iff2?PF:0);S.cyc++;break;
   case 4:{u8 v=rd(HL);wr(HL,A<<4|v>>4);A=A&0xf0|v&15;F=F&1|szp[A];S.cyc+=10;break;}case 5:{u8 v=rd(HL);wr(HL,v<<4|A&15);A=A&0xf0|v>>4;F=F&1|szp[A];S.cyc+=10;break;}}break;}
 else if(x==2&&y>=4&&z<4){int d=y&1?-1:1,rep=y>=6;u16 h=HL,b;S.cyc+=8;
  if(z==0){u8 v=rd(h);wr(DE,v);u16 e=DE+d;D=e>>8;E_=e;h+=d;H=h>>8;L=h;b=BC-1;B=b>>8;C=b;F=F&0xc1|(b?PF:0);if(rep&&b){S.pc-=2;S.cyc+=5;}}
  else if(z==1){u8 v=rd(h),r=A-v;h+=d;H=h>>8;L=h;b=BC-1;B=b>>8;C=b;F=F&1|NF|sz(r)|((A^v^r)&HF)|(b?PF:0);if(rep&&b&&r){S.pc-=2;S.cyc+=5;}}
  else if(z==2){u8 v=in(C);wr(h,v);h+=d;H=h>>8;L=h;B--;F=sz(B)|NF;if(rep&&B){S.pc-=2;S.cyc+=5;}}
  else{u8 v=rd(h);B--;out(C,v);h+=d;H=h>>8;L=h;F=sz(B)|NF;if(rep&&B){S.pc-=2;S.cyc+=5;}}}}
static u8 ctl[256];static void step1(void);
static u8 ctl[256];   /* length of the instructions that can jump */
static void step(void){u16 p0=S.pc;if(S.halt||p0>=0xc000){step1();return;}u32 a=phys(p0);u8 o=rom[a];int n=ctl[o];if(n==9){if(rom[phys(p0+1)]!=0xe9){step1();return;}n=2;}if(!n){step1();return;}
 step1();if(S.pc!=(u16)(p0+n))addedge(a,S.pc>=0xc000?0x1000000|S.pc:phys(S.pc));}
static void step1(void){
 u8 o;int x,y,z,p,q;px=0;opf=0;curpc=S.pc>=0xc000?0x1000000|S.pc:phys(S.pc)|(u32)(S.pc>>14)<<24|0;
 if(bpmap[S.pc]&&S.pc<0xc000){for(int k=0;k<nbp;k++)if((bp[k]&0xffff)==S.pc&&((bp[k]>>16)==0xff||(bp[k]>>16)==(phys(S.pc)>>14))&&bln<blm){bpev*e=&bl[bln++];*e=(bpev){S.frame,S.pc,A<<8|F,BC,DE,HL,S.ix,S.iy,S.sp,S.map[3],0};e->ret=S.ram[S.sp&8191]|S.ram[S.sp+1&8191]<<8;}}
 if(S.halt){S.cyc+=4;return;}
 o=ft();S.rr++;
 while(o==0xdd||o==0xfd){px=o==0xdd?1:2;S.cyc+=4;opf=0;o=ft();}
 x=o>>6;y=o>>3&7;z=o&7;p=y>>1;q=y&1;S.cyc+=cy[o];
 if(x==1){if(o==0x76){S.halt=1;return;}if(z==6||y==6){int m=px;if(z==6){u8 v=g8(6);px=0;p8(y,v);}else{px=0;u8 v=g8(z);px=m;p8(6,v);}}else p8(y,g8(z));return;}
 if(x==2){alu(y,g8(z));return;}
 if(x==0)switch(z){
  case 0:if(y==0);else if(y==1){u8 t=A;A=S.r2[7];S.r2[7]=t;t=F;F=S.r2[6];S.r2[6]=t;}else{s8 d=ft();if(y==2){if(--B){S.pc+=d;S.cyc+=5;}}else if(y==3)S.pc+=d;else if(cc(y-4)){S.pc+=d;S.cyc+=5;}}break;
  case 1:if(q)add16(rp(p));else srp(p,ft2());break;
  case 2:if(q)switch(p){case 0:A=rd(BC);break;case 1:A=rd(DE);break;case 2:shl(rd2(ft2()));break;case 3:A=rd(ft2());}else switch(p){case 0:wr(BC,A);break;case 1:wr(DE,A);break;case 2:wr2(ft2(),hl());break;case 3:wr(ft2(),A);}break;
  case 3:srp(p,rp(p)+(q?-1:1));break;
  case 4:case 5:if(y==6){u16 a=ea();wr(a,z==4?inc8(rd(a)):dec8(rd(a)));}else p8(y,z==4?inc8(g8(y)):dec8(g8(y)));break;
  case 6:if(y==6&&px){u16 a=hl()+(s8)ft();wr(a,ft());S.cyc+=5;}else p8(y,ft());break;
  case 7:switch(y){case 0:{u8 c=A>>7;A=A<<1|c;F=F&0xc4|c|A&0x28;break;}case 1:{u8 c=A&1;A=A>>1|c<<7;F=F&0xc4|c|A&0x28;break;}case 2:{u8 c=A>>7;A=A<<1|(F&1);F=F&0xc4|c|A&0x28;break;}case 3:{u8 c=A&1;A=A>>1|(F&1)<<7;F=F&0xc4|c|A&0x28;break;}
   case 4:{u8 a=A,d=0,c=F&1;if((F&HF)||(a&15)>9)d=6;if(c||a>0x99){d|=0x60;c=1;}A=F&NF?a-d:a+d;F=szp[A]|F&NF|c|((a^A)&HF);break;}
   case 5:A=~A;F=F&0xc5|HF|NF|A&0x28;break;case 6:F=F&0xc4|1|A&0x28;break;case 7:F=F&0xc4|(F&1?HF:1)|A&0x28;break;}break;}
 else switch(z){
  case 0:if(cc(y)){S.pc=pop();S.cyc+=6;}break;
  case 1:if(!q){u16 v=pop();if(p==3){A=v>>8;F=v;}else srp(p,v);}else switch(p){case 0:S.pc=pop();break;case 1:{u8 t[6];memcpy(t,S.r,6);memcpy(S.r,S.r2,6);memcpy(S.r2,t,6);break;}case 2:S.pc=hl();break;case 3:S.sp=hl();}break;
  case 2:{u16 a=ft2();if(cc(y))S.pc=a;break;}
  case 3:switch(y){case 0:S.pc=ft2();break;case 1:cb();break;case 2:out(ft(),A);break;case 3:A=in(ft());break;case 4:{u16 v=rd2(S.sp);wr2(S.sp,hl());shl(v);break;}case 5:{u8 t=D;D=H;H=t;t=E_;E_=L;L=t;break;}case 6:S.iff1=S.iff2=0;break;case 7:S.iff1=S.iff2=1;S.eiwait=1;}break;
  case 4:{u16 a=ft2();if(cc(y)){push(S.pc);S.pc=a;S.cyc+=7;}break;}
  case 5:if(!q)push(p==3?A<<8|F:rp(p));else if(p==0){u16 a=ft2();push(S.pc);S.pc=a;}else if(p==2)ed();break;
  case 6:alu(y,ft());break;
  case 7:push(S.pc);S.pc=y*8;}}
static void irq(int nmi){if(S.halt)S.halt=0;S.iff1=0;if(!nmi)S.iff2=0;push(S.pc);S.pc=nmi?0x66:0x38;S.cyc+=13;}
u8 spov[192];
static void drawline(int l){u8 pri[256],*o=fb+l*256;u32 nt=(S.vr[2]&0xe)<<10;int hs=(l<16&&S.vr[0]&0x40)?0:S.vr[8],x;memset(pri,0,256);
 if(!(S.vr[1]&0x40)){memset(o,16+(S.vr[7]&15),256);return;}
 for(x=0;x<256;x++){int vs=(x>=192&&S.vr[0]&0x80)?0:S.vr[9],yy=(l+vs)%224,xx=(x-hs)&255;u8*e=S.vram+nt+(yy>>3)*64+(xx>>3)*2;int t=e[0]|(e[1]&1)<<8,fy=e[1]&4?7-(yy&7):yy&7,fx=e[1]&2?xx&7:7-(xx&7);u8*g=S.vram+t*32+fy*4;int c=(g[0]>>fx&1)|(g[1]>>fx&1)<<1|(g[2]>>fx&1)<<2|(g[3]>>fx&1)<<3;o[x]=c+(e[1]&8?16:0);pri[x]=(e[1]&16&&c)?1:0;}
 {u8*s=S.vram+((S.vr[5]&0x7e)<<7);int h=S.vr[1]&2?16:8,big=S.vr[1]&1,n=0,k;u8 used[256];memset(used,0,256);int hh=h<<big;
  for(k=0;k<64;k++){int y=s[k];if(y==0xd0)break;y++;if(y>240)y-=256;if(l<y||l>=y+hh)continue;if(++n>8){S.vst|=0x40;spov[l]=1;break;}
   int X=s[128+k*2]-(S.vr[0]&8?8:0),t=s[129+k*2]|(S.vr[6]&4?256:0);if(h==16)t&=~1;int r=(l-y)>>big;u8*g=S.vram+((t*32+r*4)&0x3fff);
   for(int i=0;i<8<<big;i++){int c,b=7-(i>>big),q=X+i;if(q<0||q>255)continue;c=(g[0]>>b&1)|(g[1]>>b&1)<<1|(g[2]>>b&1)<<2|(g[3]>>b&1)<<3;if(!c)continue;if(used[q]){S.vst|=0x20;continue;}used[q]=1;if(!pri[q])o[q]=16+c;}}}
 if(S.vr[0]&0x20)memset(o,16+(S.vr[7]&15),8);}
static u32 col(u8 c){u32 r=(c&3)*85,g=(c>>2&3)*85,b=(c>>4&3)*85;return r<<16|g<<8|b;}
/* one frame; draw!=0 makes the picture */
int runframe(int draw){int l;memset(spov,0,192);if(S.pause){S.pause=0;irq(1);}
 for(l=0;l<lines;l++){S.line=l;
  if(l<192&&draw){drawline(l);for(int x=0;x<256;x++)fbrgb[l*256+x]=col(S.cram[fb[l*256+x]]);}
  if(l<=192){if(S.lcnt==0){S.lcnt=S.vr[10];S.lirq=1;}else S.lcnt--;}else S.lcnt=S.vr[10];
  if(l==192)S.vst|=0x80;
  while(S.cyc<228){if(S.iff1&&!S.eiwait&&((S.vst&0x80&&S.vr[1]&0x20)||(S.lirq&&S.vr[0]&0x10)))irq(0);S.eiwait=0;step();}
  S.cyc-=228;}
 S.frame++;return S.frame;}
void setup(u8*r,u32 n){init();rom=r;romn=n;cov=calloc(n,1);slots=calloc(n,1);ed_=calloc(1<<20,sizeof*ed_);rdpc=calloc(n,4);plm=4000000;pl=malloc(plm*sizeof*pl);blm=2000000;bl=malloc(blm*sizeof*bl);wlm=2000000;wl=malloc(wlm*sizeof*wl);}
void reset(void){memset(&S,0,sizeof S);S.map[1]=0;S.map[2]=1;S.map[3]=2;S.ram[0x1ffd]=0;S.ram[0x1ffe]=1;S.ram[0x1fff]=2;S.sp=0xdff0;S.pad1=S.pad2=0xff;S.vr[0]=0x36;S.vr[1]=0x80;S.vr[2]=S.vr[3]=S.vr[4]=S.vr[5]=0xff;S.vr[6]=0xfb;S.vr[10]=0xff;}
void pads(u8 a,u8 b){S.pad1=a;S.pad2=b;}void pausebtn(void){S.pause=1;}
u32 ssize(void){return sizeof S;}void sget(void*d){memcpy(d,&S,sizeof S);}void sput(void*s){memcpy(&S,s,sizeof S);}
u8*p_ram(void){return S.ram;}u8*p_vram(void){return S.vram;}u8*p_cram(void){return S.cram;}u8*p_vr(void){return S.vr;}u8*p_map(void){return S.map;}
u8*p_cov(void){return cov;}u8*p_slots(void){return slots;}void*p_ed(void){return ed_;}u32*p_rdpc(void){return rdpc;}
void*p_psg(void){return pl;}u32 n_psg(void){return pln;}void c_psg(void){pln=0;}
void*p_bp(void){return bl;}u32 n_bp(void){return bln;}void c_bp(void){bln=0;}
void setbp(u32*b,int n){memset(bpmap,0,65536);nbp=n;for(int i=0;i<n;i++){bp[i]=b[i];bpmap[b[i]&0xffff]=1;}}
void watch(u32 a,u32 b){wlo=a&8191;whi=b&8191;wln=0;}void unwatch(void){wlo=1;whi=0;}void*p_w(void){return wl;}u32 n_w(void){return wln;}void c_w(void){wln=0;}
/* call a routine: fake return address, run until it comes back */
int call(u16 a,u16 af,u16 bc,u16 de,u16 h,u16 ix,u16 iy,u32 maxc){u16 sp=S.sp;u32 n=0;S.iff1=S.iff2=0;S.halt=0;A=af>>8;F=af;B=bc>>8;C=bc;D=de>>8;E_=de;H=h>>8;L=h;S.ix=ix;S.iy=iy;push(0xdfe0);S.pc=a;while(!(S.pc==0xdfe0&&S.sp==sp)){step();if(++n>maxc)return -1;}S.cyc=0;return n;}
void regs(u16*o){o[0]=A<<8|F;o[1]=BC;o[2]=DE;o[3]=HL;o[4]=S.ix;o[5]=S.iy;o[6]=S.sp;o[7]=S.pc;}
