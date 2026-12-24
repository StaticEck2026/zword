/* The rink. Eight bitplanes: 1,3,5,7 hold the players and stay fixed to the screen (two buffers); 2,4,6,8 hold the rink and are
   scrolled by the hardware. The copper reloads the rink's sixteen colours every four lines. Players are drawn by the blitter. The
   score panels are the eight hardware sprites, joined in pairs to 256 dots of fifteen colours. */
#define PW 48                    /* one player plane row: 384 dots, 64 spare at each side */
#define SROW (PW*4)
extern const u8 band_tab[],logo_tab[];extern const s8 box_tab[][4];          /* per band: 16 palette numbers, then palette number -> slot */
#define NB 170
static u8 slotidx[16];
static s32 rcam;static volatile u8 fready;static volatile u8 bbuf;static u16 rinkgen,rinkrev=9,tnzok;
static u8 tnz[85][48];static u16 glassy;
static u8 lutc[2][2][16];                       /* [team half][palette row][colour] -> player colour */
static u8 hudl[4][16],hdirty[28*32];static u16 hudq[28*32],nhud;static u8 hudon;
#define CHAIN(b) ((u16*)(CHAINB+(b)*CHSZ))
#define MAINL(b) ((u16*)(COPB+(b)*0x400))
#define NULLSPR (HUDS+8*HUDSZ)
static u16 choff[NB+1];static u16 cmpos[1700];static u8 cmidx[1700];static u16 ncm;static s16 lastend[2]={-1,-1},lastx[2];static u32 lastw[2];
typedef struct{u16*slot;u32 bytes;u8 w,T,mixed,h;s16 xo,yo;u32 key;u16 pw,W2;u32 mko,pad;}Ent;    /* then h rows of 4 planes of w words, then the outline laid out the same way */
u16 sktab[846*4],sptab[846*4];static u16 mktab[8],htab[512];    /* handles: (address-CACHE0)/8 */
#define ENT(h) ((h)?(Ent*)(CACHE0+((u32)(h)<<3)):(Ent*)0)
static u32 cbase,cend;
/* the rink picture is 256 dots wide; its first dot at 0xa1 would be the exact middle of the screen; one
   dot further on, the camera's resting places (0, 64, 128) are among the fast ones below. The fetch begins at 0x81 (any
   earlier and it takes the sprites' turn), so only 33 dots can be hidden for smooth scrolling. With 64-bit fetches that is enough
   for half of the camera positions; the others need 32-bit fetches, which take more of the memory's time (see copper_frame).
   FMODE has two kinds of 32-bit fetch: use BPL32 (1). BPAGEM alone (2) gives doubled, broken pictures on newer emulators */
#define LEFT 0xa2
static u32 chead,ctail,cmark;u32 st_w[8];u32 st_comp,st_obj,st_slow,st_late,st_kick;
static s32 camx,camy;static u16 acol[64];static s16 lastcam[2];
static u32 cd(u16 a,u16 b){s32 r=((a>>1)&7)-((b>>1)&7),g=((a>>5)&7)-((b>>5)&7),l=((a>>9)&7)-((b>>9)&7);return r*r*6+g*g*11+l*l*3;}
u32 match_view(void){return GL(0xb03a)==0x15d9a&&!(GB(0xc2ec)&0x80);}
extern u32 tn[];
static u16 slpos[NB+1];static u16*sused[2][16];static u8 nsused[2];static u16*mspr[2];
static void sput(u16*w,u32 p,u32 a0,u32 a1,s32 y0,s32 y1,s32 x){u32 r=0x120+p*8,c=0x140+p*16,vs=top+y0,ve=top+y1,hs=LEFT-1+x,pos=(vs&255)<<8|((hs>>1)&255),ctl=(ve&255)<<8|(vs>>8)<<2|(ve>>8)<<1|(hs&1);
 u32*q=(u32*)w;pos|=c<<16;
 q[0]=r<<16|a0>>16;q[1]=(r+2)<<16|(u16)a0;q[2]=(r+4)<<16|a1>>16;q[3]=(r+6)<<16|(u16)a1;q[4]=pos;q[5]=(c+2)<<16|(u16)ctl;q[6]=pos+0x80000;q[7]=(c+10)<<16|(u16)ctl|0x80;}
/* ---- score panels */
static u8 hudhas[2048];
static void hud_cell(u32 o){hudhas[LMAP[o]&0x7ff]=1;u32 w=GW(0xb006),x=o&((1<<w)-1),y=o>>w;if(x<32&&y<28){o=y*32+x;if(!hdirty[o]){hdirty[o]=1;hudq[nhud++]=o;}}}
static void hud_all(void){u32 i;for(i=0;i<2048;i++)hudhas[i]=0;for(i=0;i<4096;i++)hudhas[LMAP[i]&0x7ff]=1;for(i=0;i<28*32;i++)hdirty[i]=0;nhud=0;for(i=0;i<28*32;i++){hdirty[i]=1;hudq[nhud++]=i;}}
static u16 hudtop;static u8 cellnz[28*32],rowc[28];
typedef struct{s16 x,y;u16 t,a;}Pc;
/* small figures inside the referee window: drawn into the panel itself, over the window's cells */
typedef struct{s16 f;u16 a;}Fig;static Fig figs[3];static s16 figx,figy;static u8 figon,figredo;
/* the window: its background is kept ready in FIGBASE; the blitter puts background and figures together in FIGW and then copies the
   result into the panel, so it is never seen half drawn. both areas: 80 rows of 4 planes x 16 bytes */
#define FIGW (COPB+0x800)
static s16 figcx,figcy;static u8 figpend,figcopy;static u32 hudt[4][256];     /* two dots at a time: 2 bits of each of 4 planes -> the same in panel colours */
static inline u32 two(u32 v,const u32*t){u32 q=0,k,x;for(k=4;k--;v<<=2){x=v>>6&0x03030303;x|=x>>6;x|=x>>12;q=q<<2|t[x&255];}return q;}
static void hudt_init(void){u32 r,i,k;for(r=0;r<4;r++)for(i=0;i<256;i++){u32 q=0;for(k=2;k--;){u32 px=(i>>(6+k)&1)|(i>>(4+k)&1)<<1|(i>>(2+k)&1)<<2|(i>>k&1)<<3,c=hudl[r][px];
  q=q<<1|(c&1)<<24|(c&2)<<15|(c&4)<<6|c>>3;}hudt[r][i]=q;}}
static void cellpix(u32 o,u8*e,u32 st,u32 p1,u32 p2,u32 p3){u32 c=LMAP[((o>>5)<<GW(0xb006))+(o&31)],t=c&0x7ff,k,v,q,lv=0,lq=0;const u32*tb=hudt[c>>13&3],*p=TILES+t*8;s32 up=1;
 if(tblank[t]){for(k=8;k--;e+=st)e[0]=e[p1]=e[p2]=e[p3]=0;return;}
 if(c&0x1000){p+=7;up=-1;}
 for(k=8;k--;e+=st,p+=up){v=*p;if(v!=lv){lv=v;if(c&0x800)v=rev[v>>24]<<24|rev[v>>16&255]<<16|rev[v>>8&255]<<8|rev[v&255];lq=two(v,tb);}q=lq;e[p3]=q;q>>=8;e[p2]=q;q>>=8;e[p1]=q;e[0]=q>>8;}}
#define INFIG(x,y) ((x)>=figcx&&(x)<figcx+14&&(y)>=figcy&&(y)<figcy+10)
static void fig_check(void){u32 i,on=!(GB(0xc2ec)&1)&&(GB(0xbf78)&0x10),mv=on!=figon||GS(0xb032)!=figx||GS(0xb034)!=figy;const vu16*q=&GW(0xbda8);s32 x,y;
 if(on)for(i=0;i<3;i++)if((s16)q[i*2]!=figs[i].f||q[i*2+1]!=figs[i].a){figredo|=1;figs[i].f=q[i*2];figs[i].a=q[i*2+1];}
 if(!mv)return;
 if(figon)for(y=figcy;y<figcy+10;y++)for(x=figcx;x<figcx+14;x++)if(x>=0&&x<32&&y>=0&&y<28){u32 o=y*32+x;if(!hdirty[o]){hdirty[o]=1;hudq[nhud++]=o;}}
 figon=on;figx=GS(0xb032);figy=GS(0xb034);figcx=((figx-48)>>3)&~1;figcy=(figy-64)>>3;figredo=on?3:0;}
static void hud_draw(void){u32 k,n=nhud;
#ifndef OLDPEND
 if(figcopy){figcopy=0;while(!bqidle);}         /* the last picture's copy of the window may still be on its way into these cells */
#endif
 for(k=0;k<n;k++){u32 o=hudq[k],x=o&31,y=o>>5,t=LMAP[(y<<GW(0xb006))+x]&0x7ff;hdirty[o]=0;
  {u8 z=!tblank[t];if(z!=cellnz[o]){cellnz[o]=z;if(z)rowc[y]++;else rowc[y]--;}}
  if(figon&&INFIG((s32)x,(s32)y)){if(!(figredo&2)){while(!bqidle);cellpix(o,(u8*)FIGBASE+(y-figcy)*512+x-figcx,64,16,32,48);}figredo|=1;continue;}
  cellpix(o,(u8*)HUDS+(x>>3)*2*HUDSZ+16+y*128+(x&7),16,8,HUDSZ,HUDSZ+8);}
 nhud=0;for(k=0;k<28&&!rowc[k];k++);hudtop=k*8;}
static void hud_changed(u32 a,u32 b){u32 i,w=GW(0xb006);
#ifndef NOHAS
 for(i=a;i<b&&!hudhas[i];i++);if(i>=b)return;
#endif
 for(i=0;i<28*32;i++){u32 t=LMAP[((i>>5)<<w)+(i&31)]&0x7ff;if(t>=a&&t<b&&!hdirty[i]){hdirty[i]=1;hudq[nhud++]=i;}}}
/* ---- colours */
static u8 hudsrc[15];static u16*mpal[2];
#define HUDCOP(b) ((u16*)(COPB+(b)*0x400+0x280))
static u16 palbuf[256];static u8 ptab[256];static volatile u8 palgo;extern void pal_burst(const u16*);extern u16 topcol(u32,u32);
static __attribute__((cold,noinline,section(".low2"))) void ptab_init(void){u32 i;for(i=1;i<256;i++){u32 c=(i&1)|(i>>1&2)|(i>>2&4)|(i>>3&8),r=(i>>1&1)|(i>>2&2)|(i>>3&4),p;if(!c)continue;
  if(c==1)p=i<128||r<4?7:r==4?1:r==5?12:r==6?3:14;else p=(i<128?32:48)+c;ptab[i]=p;}
 for(i=1;i<16;i++)ptab[0xb0+i]=i==1?7:48+i;}                     /* 0xb0-0xbf: the sprites' colours */
static void match_palette(void){u32 i,b=99;
#ifdef CHKCOP
 if(!mpal[0]){str("PAL BEFORE LISTS\n");}
#endif
for(i=0;i<64;i++)acol[i]=amicol(curpal[i]);
 for(i=0;i<256;i++)palbuf[i]=acol[ptab[i]];for(i=0;i<16;i++)palbuf[slotidx[i]]=acol[topcol(bbuf^1,i)];palgo=1;
 for(b=0;b<2;b++){u16*c=CHAIN(b);for(i=0;i<ncm;i++)c[cmpos[i]]=acol[cmidx[i]];for(i=0;i<15;i++){HUDCOP(b)[i*2+3]=acol[hudsrc[i]];mpal[b][i*2+1]=acol[ptab[0xb1+i]];}}
 for(b=0;b<2;b++){u16*c=MAINL(b);extern u16 topcol(u32,u32);u32 k;static const u8 at[16]={1,2,3,4,6,7,8,9,11,12,13,14,16,17,18,19};for(i=0;i<16;i++){k=topcol(b,i);c[1+2*(32+at[i])+2]=acol[k];}}}
static const u8*bandp(u32 k){return band_tab+(rinkrev==1?NB*80:0)+k*80;}
static const u8*logop;
static const u8*bnd(u32 k){return k>=88&&k<96&&logop?logop+(k-88)*80:bandp(k);}
static u16 topband[2],topk[2]={~0,~0};
u16 topcol(u32 b,u32 s){return bnd(topband[b])[s];}
/* in every band there is room for eleven copper instructions: three, then eight that load a sprite pair. Nobody needs them in most bands:
   then the first three are a jump to the next band, which leaves the bus to the processor */
#define SLOT 22
static void sl_free(u16*w){u32 a=(u32)(w+SLOT);w[0]=0x84;w[1]=a>>16;w[2]=0x86;w[3]=a;w[4]=0x8a;w[5]=0;}
extern void asm_waits(const u16*off,u16*list,u32 wait,u32 n);
static __attribute__((cold,noinline)) void chains(void){u32 b,k,s;u16*c=CHAIN(0);ncm=0;
 for(k=0;k<NB;k++){const u8*p=k?bnd(k-1):0,*q=bnd(k);u32 bk=99;choff[k]=c-CHAIN(0);*c++=0x1fe;*c++=0;*c++=0xffff;*c++=0xfffe;
  if(k)for(s=0;s<16;s++)if(q[s]!=p[s]){u32 i=slotidx[s];if(i>>5!=bk){bk=i>>5;*c++=0x106;*c++=bk<<13|0xc20;}*c++=0x180+(i&31)*2;cmpos[ncm]=c-CHAIN(0);cmidx[ncm++]=q[s];*c++=0;}
  slpos[k]=c-CHAIN(0);sl_free(c);for(s=0;s<8;s++){c[6+s*2]=0x1fe;c[7+s*2]=0;}c+=SLOT;}
 choff[NB]=c-CHAIN(0);*c++=0xffff;*c++=0xfffe;*c++=0xffff;*c++=0xfffe;
 nsused[0]=nsused[1]=0;if((u32)c>(u32)CHAIN(1)||ncm>1700){str("chain too long ");hex((u32)c);}
 for(s=0;s<c-CHAIN(0);s++)CHAIN(1)[s]=CHAIN(0)[s];for(k=0;k<NB;k++)sl_free(CHAIN(1)+slpos[k]);lastend[0]=lastend[1]=-1;lastx[0]=lastx[1]=0;topk[0]=topk[1]=~0;}
static void copper_frame(u32 b){u16*c=MAINL(b);u32 i,q,x=camx+64,d=(33-x)&63,f,k=camy>>2,wide=d<34;s32 l;
 if(!wide)d-=32;q=RINK+camy*RSTR+((s32)(x-33+d)>>3);f=(d&15)|((d&0x30)<<6);
 topband[b]=k;
 /* fixed part was written once; patch what moves */
 c[1+2*0]=f<<4|(wide?0x801:1);                 /* the players' planes have 64 dots to spare on the left: skip them and wait 33, or skip 32 and wait 1 */
 {u32 e=SKB+b*SKSIZE+(wide?8:4),n=wide?40:36;for(i=0;i<4;i++)c[1+2*(10+2*i)]=e+i*PW;c[1+2*24]=SROW-n;c[1+2*25]=RSTR-n;c[1+2*27]=wide?0xf:0xd;}
 {static const u8 bp[8]={1,0,3,1,5,2,7,3};(void)bp;}
 {u32 e=SKB+b*SKSIZE;(void)e;for(i=0;i<3;i++){u32 a=q+i*RPL;c[1+2*(1+2*i)]=a>>16;c[1+2*(2+2*i)]=a;}
  {u32 a=q+(3+b)*RPL;c[1+2*7]=a>>16;c[1+2*8]=a;}}
 if(topk[b]!=k){const u8*p=bnd(k);topk[b]=k;static const u8 at[16]={1,2,3,4,6,7,8,9,11,12,13,14,16,17,18,19};for(i=0;i<16;i++)c[1+2*(32+at[i])+2]=acol[p[i]];}
 {u32 a=(u32)(CHAIN(b)+choff[k+1]);c[1+2*53]=a>>16;c[1+2*54]=a;}
 /* move the waits */
 if(lastend[b]<0||lastcam[b]!=camy){u16*z=CHAIN(b);u16*w;s32 y=(s32)(k+1)*4-camy;l=top+y-1;
  if(lastx[b]){*(u32*)(z+choff[lastx[b]])=0x1fe0000;lastx[b]=0;}       /* only the band that begins below line 255 needs the first of its two waits */
  if(lastend[b]>=0)*(u32*)(z+choff[lastend[b]])=0x1fe0000;
  i=k+1+((227-y)>>2);asm_waits(choff+k+1,z,l<<24|0xdffffe,i-k-1);
  {u32 j=(259-l)>>2;y+=j*4;if(y>=4&&y<224){j+=k+1;*(u32*)(z+choff[j])=0xffdffffe;lastx[b]=j;}}
  *(u32*)(z+choff[i])=0xfffffffe;lastend[b]=i;lastcam[b]=camy;}}
static __attribute__((cold,noinline)) void main_lists(void){u32 b,i;for(b=0;b<2;b++){u16*c=MAINL(b);u32 e=SKB+b*SKSIZE;
#define M2(r,v) (*c++=(r),*c++=(v))
  M2(0x102,0);for(i=0;i<4;i++){M2(0xe4+i*8,0);M2(0xe6+i*8,0);}                    /* 0..8 */
  for(i=0;i<4;i++){u32 a=e+i*PW;M2(0xe0+i*8,a>>16);M2(0xe2+i*8,a);}              /* 9..16 */
  M2(0x100,0x0211);M2(0x104,0x224);M2(0x8e,top<<8|LEFT);M2(0x90,((top+224)&255)<<8|(LEFT+256&255));M2(0x1e4,0x2000|((top+224)>>8)<<8);M2(0x92,0x38);M2(0x94,0xb8);
  M2(0x108,SROW-40);M2(0x10a,RSTR-40);M2(0x10c,0xbb);M2(0x1fc,0xf);M2(0x180,0);M2(0x180,0);M2(0x180,0);M2(0x180,0);  /* 17..31 */
  M2(0x180,0);
  for(i=0;i<4;i++){u32 s;M2(0x106,(slotidx[i*4]>>5)<<13|0xc20);for(s=0;s<4;s++)M2(0x180+(slotidx[i*4+s]&31)*2,0);}       /* 33..52 */
  M2(0x84,0);M2(0x86,0);                                                         /* 53,54 */
  for(i=0;i<8;i++){u32 a=NULLSPR;M2(0x120+i*4,a>>16);M2(0x122+i*4,a);}
  M2(0x106,0xac20);mpal[b]=c;for(i=1;i<16;i++)M2(0x1a0+i*2,0);
  {u16*h=HUDCOP(b);*h++=0x106;*h++=0xac20;for(i=1;i<16;i++){*h++=0x1a0+i*2;*h++=0;}*h++=0x84;*h++=0;*h++=0x86;*h++=0;*h++=0x8a;*h++=0;*h++=0xffff;*h++=0xfffe;}
  *c++=(top-4)<<8|1;*c++=0xfffe;mspr[b]=c;for(i=0;i<4;i++){sput(c,i,NULLSPR,NULLSPR,0,0,0);c+=16;}
  M2(0x8a,0);*c++=0xffff;*c++=0xfffe;}}
/* ---- rink bitmap */
static u32 teamlogo(void){return GW(0xc330);}
/* scratch while the rink is built: cells already converted in this band, and how to split two dots */
typedef struct{u32 tag,q[4];u8 z[4];}Memo;
#define MEMO ((Memo*)(COPB+0x800))
#define DIST ((u16*)SKB)                    /* how far apart the picture's 64 colours are; the player planes are cleared afterwards */
#define SPLIT ((u8*)(COPB+0x800+128*sizeof(Memo)))
static u32 fz[11];           /* which 16-dot columns of FRONT have anything in them, for every eight lines */
static __attribute__((cold,noinline)) void build_rink(void){for(u32 i=0;i<11;i++)fz[i]=0;u32 ex[64];while(!bqidle);for(u32 i=33;i<64;i++)for(u32 j=0;j<64;j++)DIST[i<<6|j]=cd(GW(0xbd28+i*2),GW(0xbd28+j*2));for(u32 i=0;i<256;i++)SPLIT[i]=(i>>7&1)<<4|(i>>5&1)<<5|(i>>3&1)<<6|(i>>1&1)<<7|(i>>6&1)|(i>>4&1)<<1|(i>>2&1)<<2|(i&1)<<3;for(u32 i=0;i<128;i++)MEMO[i].tag=~0;
 u32 rv=(GB(0xc2f4)>>4)&1,x,y,k,i;const u16*m;u32 mw,tb=0;static u8 lut[64];u8 plain=0;
 rinkrev=rv;logop=logo_tab+(rv*28+teamlogo())*640;
 {u32 b=rv?(ROM+0xb5180u):(ROM+0x5605au);m=(const u16*)(b+*(u32*)(b+4));mw=m[0];m+=2;}
 for(x=0;x<88*4*FRSTR/4;x++)((u32*)FRONT)[x]=0;
 for(y=0;y<85;y++)for(x=0;x<48;x++)tnz[y][x]=0;
 for(k=0;k<NB;k++){const u8*p=bnd(k),*l=p+16;u32 cy=k>>1,any=0;const u16*r=m+cy*mw;u32 lastc=~0,lo[4];
  for(i=0;i<64;i++)lut[i]=l[i];
  for(x=0;x<48;x++)if((r[x]>>13&3)>=2)any=1;
  if(any&&!(k>=88&&k<96)){u32 used=0;for(x=0;x<48;x++)used|=1<<(r[x]>>13&3);for(i=(used&4)?33:49;i<((used&8)?64:48);i++){const u16*D=DIST+(i<<6);u32 s,bd=~0,bs=0;for(s=0;s<16&&bd;s++){u32 d=D[p[s]];if(d<bd){bd=d;bs=s;}}lut[i]=bs;}}
  for(i=0;i<64;i++){u32 w=lut[i&15?i:0];ex[i]=(w&1)<<24|(w&2)<<15|(w&4)<<6|w>>3;}
  for(x=0;x<48;x++){u32 c=r[x],t=(c&0x7ff)+tb,j,row=(c>>13&3)*16;u32 a=RINK+k*4*RSTR+8+x;
   if(k>=88&&k<96&&row>=32&&!(x>=21&&x<27))row=0;
   Memo*M=&MEMO[(c^c>>5)&127];u32 tag=k<<20|(row>>4)<<16|(c&0xffff);
   if(M->tag!=tag){M->tag=tag;for(j=0;j<4;j++){u32 yy=(k&1)*4+j,v=TILES[t*8+(c&0x1000?7-yy:yy)],q=0,z=0;const u32*E=ex+row;
     if(c&0x800)v=rev[v>>24]<<24|rev[v>>16&255]<<16|rev[v>>8&255]<<8|rev[v&255];
     if(!v){u32 w=lut[row];q=((w&1?0xff000000:0)|(w&2?0xff0000:0)|(w&4?0xff00:0)|(w&8?0xff:0));}
     else{z=v|v>>16;z=(z|z>>8)&255;for(i=4;i--;v<<=2){u32 u=v>>6&0x03030303;u|=u>>6;u|=u>>12;u=SPLIT[u&255];q=q<<2|E[u>>4]<<1|E[u&15];}}
     M->q[j]=q;M->z[j]=z;}}
   for(j=0;j<4;j++,a+=RSTR){u32 yy=(k&1)*4+j,q=M->q[j],z=M->z[j];
    *(u8*)a=q>>24;*(u8*)(a+RPL)=q>>16;*(u8*)(a+2*RPL)=q>>8;*(u8*)(a+3*RPL)=*(u8*)(a+4*RPL)=*(u8*)(a+5*RPL)=q;if(q&255)tnz[cy][x]=1;
    if((c&0x8000)&&z){s32 g=cy==52||cy==53?cy-52:cy==59||cy==60?cy-57:cy>=78?cy-74:-1;if(g>=0){u8*f=FRONT+(g*8+yy)*4*FRSTR+x;f[0]=f[FRSTR]=f[2*FRSTR]=f[3*FRSTR]=z;fz[g]|=1u<<(x>>1);}}}}}
 for(y=0;y<88;y++){tn[y]=0;if(y<85)for(x=0;x<48;x++)if(tnz[y][x])tn[y]|=1u<<(x>>1);}}
/* ---- picture cache */
static void ckill(u32 a){Ent*e=(Ent*)a;if(*e->slot==(a-CACHE0)>>3)*e->slot=0;}
static void cflush(void){u32 i;for(i=0;i<846*4;i++)sktab[i]=sptab[i]=0;for(i=0;i<8;i++)mktab[i]=0;for(i=0;i<512;i++)htab[i]=0;chead=cbase;ctail=cbase;cmark=cbase;}
u32 pic=10;static u16 cnone=0;                         /* pictures counted: what is drawn in this one may not be overwritten */
static u32 calloc_(u32 n,u16*slot){u32 a;Ent*t;
 n=(n+31)&~31;                 /* a gap left in front of a picture that is in use must hold at least a header (32 bytes) */
again:
 if(chead+n>cend){while(ctail<cmark&&ctail>=chead){ckill(ctail);ctail+=((Ent*)ctail)->bytes;}cmark=chead;chead=cbase;ctail=cbase;}
 while(ctail<cmark&&ctail<chead+n&&ctail>=chead){t=(Ent*)ctail;
  if(pic-t->pad<3){               /* the last two may still be on their way to the screen */
   if(ctail>chead){t=(Ent*)chead;t->bytes=ctail-chead;t->slot=&cnone;t->pad=0;}ctail+=((Ent*)ctail)->bytes;chead=ctail;goto again;}
  ckill(ctail);ctail+=t->bytes;}
 a=chead;chead+=n;if(cmark<chead)cmark=chead;if(ctail<chead)ctail=chead;
 if(*slot)*slot=0;
 ((Ent*)a)->slot=slot;((Ent*)a)->bytes=n;((Ent*)a)->pad=0;*slot=(a-CACHE0)>>3;return a;}

extern void zero_l(void*,u32),mask4(void*,u32,u32);extern void tcomp(const u32*t,u8*d,u8*m,u32 W2,u32 sh,s32 st,u32 lines1),tcompf(const u32*t,u8*d,u8*m,u32 W2,u32 sh,s32 st,u32 lines1);
static const u32*skt;
static u32 (*rlt)[256];                 /* lutc for two dots at a time, in the head of the cache area */
static void relut(const u32*t,u32*tmp,const u8*lu){const u32*b=rlt[(lu-lutc[0][0])>>4];u32 k,v,lv=0,lq=0;for(k=8;k--;){v=*t++;if(v!=lv){lv=v;lq=two(v,b);}*tmp++=lq;}}
static __attribute__((cold,noinline,section(".low2"))) void rlt_init(void){u32 r,i,k;for(r=0;r<4;r++)for(i=0;i<256;i++){u32 q=0;for(k=2;k--;){u32 px=(i>>(6+k)&1)|(i>>(4+k)&1)<<1|(i>>(2+k)&1)<<2|(i>>k&1)<<3,c=px?lutc[r>>1][r&1][px]:0;
  q=q<<1|(c&1)<<24|(c&2)<<15|(c&4)<<6|c>>3;}rlt[r][i]=q;}}
static void relut0(const u32*t,u32*tmp,const u8*lu){u32 k,i;for(k=0;k<8;k++){u32 v=t[k],z=0;if(v)for(i=0;i<8;i++){u32 px=((v>>31)|((v>>22)&2)|((v>>13)&4)|((v>>4)&8));v=(v<<1)&0xfefefefe;px=px?lu[px]:0;z=(z<<1)&0xfefefefe;z|=(px&1)<<24|(px&2)<<15|(px&4)<<6|(px>>3);}tmp[k]=z;}}
static const u32(*hlut)[256];
/* most pieces of a pose lie on one grid of eight dots: a picture that starts on it is put together much faster */
static s32 grid(const Pc*p,u32 n,u32 at,s32 x0){u32 bw=0;s32 g=x0;for(;n--;p++){u32 z=((p->a>>2&3)+1)*((p->a&3)+1);if(z>bw){bw=z;g=at&0x800?-p->x:p->x;}}return x0-((x0-g)&7);}
static Ent*compose(u16*slot,const Pc*p,u32 n,const u32*tiles,u32 base,u32 at,u32 T,s16 shift,u32 shn,u32 gl,const s8*bxp){  /* gl: first two pieces come from the text store */
 s32 x0=999,y0=999,x1=-999,y1=-999;u32 i,w,h,row2=0,rowx=0,sz,nn=n;Ent*e;u8*im,*mk;u32 W2,R4;
 st_comp++;
 for(i=0;i<n;i++){s32 a=p[i].x,b=p[i].y,pw=((p[i].a>>2&3)+1)*8,ph=((p[i].a&3)+1)*8;if(at&0x800)a=-a-pw;if(at&0x1000)b=-b-ph;if(i<shn)a+=shift;
  if(a<x0)x0=a;if(b<y0)y0=b;if(a+pw>x1)x1=a+pw;if(b+ph>y1)y1=b+ph;{u32 r=((p[i].a^at)>>13)&3;if(r>=2){row2=1;if(r==3)T=1;}else rowx=1;}}
 if(!row2)T=0;
 if(bxp){s32 a=bxp[0],b=bxp[1],c=bxp[2],d=bxp[3];if(at&0x800){s32 q=-c;c=-a;a=q;}if(at&0x1000){s32 q=-d;d=-b;b=q;}x0=a;y0=b;x1=c;y1=d;a=grid(p,n,at,x0);if((x1-a+15)>>4==(x1-x0+15)>>4)x0=a;}
 w=(x1-x0+15)>>4;h=y1-y0;sz=sizeof(Ent)+w*h*16;if(w>40||h>250||sz>30000)return 0;
 e=(Ent*)calloc_((sz+7)&~7,slot);e->w=w;e->h=h;e->T=T;e->mixed=(row2&&rowx)|(row2?2:0);e->pw=x1-x0;e->W2=w*2;e->mko=w*h*8;e->xo=x0;e->yo=y0;
 im=(u8*)(e+1);W2=w*2;R4=w*8;mk=im+h*R4;zero_l(im,w*h*4);
 while(nn--){const Pc*q=p+nn;s32 a=q->x,b=q->y;u32 cw=(q->a>>2&3)+1,ch=(q->a&3)+1,fl=(q->a^at),r=(fl>>13)&3,ci,cj;const u32*tl=tiles+((q->t&0x7fff)+base)*8;const u8*lu=r>=2?0:lutc[T][r];
  if(gl&&nn<2)tl=TILES+(gl-1+nn*2)*8;
  if(at&0x800)a=-a-(s32)cw*8;if(at&0x1000)b=-b-(s32)ch*8;if(nn<shn)a+=shift;a-=x0;b-=y0;
  if(!lu&&!hlut){for(ci=0;ci<cw;ci++){const u32*t=tl+((fl&0x800)?cw-1-ci:ci)*ch*8;s32 X=a+(s32)ci*8,o=b*(s32)R4+(X>>3);if(fl&0x1000)t+=ch*8-1;      /* a column at a time */
    if(fl&0x800)tcompf(t,im+o,mk+o,W2,8-(X&7),fl&0x1000?-4:4,ch*8-1);else tcomp(t,im+o,mk+o,W2,8-(X&7),fl&0x1000?-4:4,ch*8-1);}continue;}
  for(ci=0;ci<cw;ci++)for(cj=0;cj<ch;cj++){const u32*t=tl+(((fl&0x800)?cw-1-ci:ci)*ch+((fl&0x1000)?ch-1-cj:cj))*8;s32 X=a+(s32)ci*8,Y=b+(s32)cj*8,o=Y*(s32)R4+(X>>3);u32 tmp[8];
   if(hlut){u32 k;for(k=0;k<8;k++)tmp[k]=t[k]?two(t[k],hlut[r]):0;t=tmp;}
   else if(lu){relut(t,tmp,lu);t=tmp;}
   if(fl&0x1000)t+=7;
   if(fl&0x800)tcompf(t,im+o,mk+o,W2,8-(X&7),fl&0x1000?-4:4,7);else tcomp(t,im+o,mk+o,W2,8-(X&7),fl&0x1000?-4:4,7);}}
 mask4(mk,h,w);
 return e;}
/* a pose laid out for a pair of 64-dot hardware sprites: planes 0+1 by rows, an empty row that ends the sprite, planes 2+3 the same way,
   then the outline, which is only needed when the blitter has to draw the player after all */
extern void tcomps(const u32*t,u8*d,u8*m,u32 B,u32 sh,s32 st,u32 lines1),tcompsf(const u32*t,u8*d,u8*m,u32 B,u32 sh,s32 st,u32 lines1);
#define SPRK 8
static Ent*composes(u16*slot,const Pc*p,u32 n,u32 at,const s8*bxp){s32 x0=bxp[0],y0=bxp[1],x1=bxp[2],y1=bxp[3];u32 h,B;Ent*e;u8*im,*mk;
 if(at&0x800){s32 q=-x1;x1=-x0;x0=q;}if(at&0x1000){s32 q=-y1;y1=-y0;y0=q;}if(x1-x0>64)return 0;{s32 g=grid(p,n,at,x0);if(x1-g<=64)x0=g;}
 st_comp++;
 h=y1-y0;B=(h+1)*16;e=(Ent*)calloc_((sizeof(Ent)+B*2+h*8+7)&~7,slot);e->w=4;e->h=h;e->T=1;e->mixed=SPRK;e->pw=x1-x0;e->W2=8;e->mko=B*2;e->xo=x0;e->yo=y0;
 im=(u8*)(e+1);mk=im+B*2;zero_l(im,(B*2+h*8)>>2);
 while(n--){const Pc*q=p+n;s32 a=q->x,b=q->y;u32 cw=(q->a>>2&3)+1,ch=(q->a&3)+1,fl=(q->a^at),r=(fl>>13)&3,ci,cj;const u32*tl=skt+(q->t&0x7fff)*8;const u8*lu=r>=2?0:lutc[1][r];
  if(at&0x800)a=-a-(s32)cw*8;if(at&0x1000)b=-b-(s32)ch*8;a-=x0;b-=y0;
  if(!lu){for(ci=0;ci<cw;ci++){const u32*t=tl+((fl&0x800)?cw-1-ci:ci)*ch*8;s32 X=a+(s32)ci*8,o=b*16+(X>>3),z=b*8+(X>>3);if(fl&0x1000)t+=ch*8-1;
    if(fl&0x800)tcompsf(t,im+o,mk+z,B,8-(X&7),fl&0x1000?-4:4,ch*8-1);else tcomps(t,im+o,mk+z,B,8-(X&7),fl&0x1000?-4:4,ch*8-1);}continue;}
  for(ci=0;ci<cw;ci++)for(cj=0;cj<ch;cj++){const u32*t=tl+(((fl&0x800)?cw-1-ci:ci)*ch+((fl&0x1000)?ch-1-cj:cj))*8;s32 X=a+(s32)ci*8,Y=b+(s32)cj*8;u32 tmp[8];
   if(lu){relut(t,tmp,lu);t=tmp;}
   if(fl&0x1000)t+=7;
   if(fl&0x800)tcompsf(t,im+Y*16+(X>>3),mk+Y*8+(X>>3),B,8-(X&7),fl&0x1000?-4:4,7);else tcomps(t,im+Y*16+(X>>3),mk+Y*8+(X>>3),B,8-(X&7),fl&0x1000?-4:4,7);}}
 return e;}
/* ---- blitter: a frame's work is written down as a list; the blitter interrupt walks through it while the game goes on */
typedef struct Blit{u32 con,masks,c,b,a,d,modcb,modad,size;}Blit;
#define MAXO 64
Blit blq[200];Blit tq[4][MAXO];      /* this picture's players; what the next picture in each buffer must take away from the shared plane first */
extern void blit_kick(void),asm_rest(void);
/* until the interrupt has worked through its list the blitter is not ours */
static void blits_end(void){while(!bqidle);bwait();}
static u8 mstart;static u8 nb,rdone;static u16 ntq[2];static u8 egen[2];        /* two lists per buffer: one being used up while the next is written */
/* what is to be drawn, back to front, and the same after clipping (see low.S) */
typedef struct{Ent*e;s16 x,y;u16 T,id;}Item;Item items[MAXO+1];u16 nit;
typedef struct{u8*im;u32 d;Ent*e;u16 sh,wd,h;u8 T,over;s16 x,y;u16 pw,lw;u8 tov,near,spr,cut;u16 id,xw,r2,r3;}Rec;Rec recs[MAXO+1];
extern u32 occ[32],occT[32];u32 tn[88];                    /* which 16x8 cells of the screen are taken; which cells of the rink use the shared plane */
extern u32 asm_clip(u32 n,u32 base);extern void asm_occ(u32 n);extern void asm_blits(u32 n),asm_skaters(void);extern u32 asm_shared(u32 n,Blit*er,u32 plane,u32 cxy);
static inline void blit(u32 con,u32 masks,u32 c,u32 b_,u32 a,u32 d,u32 mc,u32 mb,u32 ma,u32 md,u32 h,u32 w){Blit*q=bq;if(q>=blq+199)return;bq=q+1;
 q->con=con;q->masks=masks;q->c=c;q->b=b_;q->a=a;q->d=d;q->modcb=mc<<16|(u16)mb;q->modad=ma<<16|(u16)md;q->size=h<<16|w;}
static void blits_init(void){u32 b,i;for(b=0;b<4;b++)for(i=0;i<MAXO;i++){Blit*q=&tq[b][i];q->con=0x9f00000;q->masks=0xffffffff;q->c=q->b=q->modcb=0;}}
#ifndef LATE
#define LATE 400
#endif
u32 st_race;extern void race_say(void);extern volatile u32 vblanks;static u32 flipvb,tlast;static u16 curid;
static inline void draw(Ent*e,s32 x,s32 y,u32 T){Item*q;if(nit>=MAXO)return;
#ifdef HALFB
 if(T)return;
#endif
q=&items[nit++];q->e=e;e->pad=pic;q->x=x;q->y=y;q->T=T;q->id=curid;}
static void glass(u32);
/* a player in sprite layout that has to be blitted: one blit per plane */
void blit_pose(Rec*R){Ent*e=R->e;u32 i,sh=R->sh,wd=R->wd,ms=0xffff0000|R->lw,B=e->mko>>1,mk=(u32)R->im+e->mko-R->cut*8;
 for(i=0;i<4;i++){u32 im=(u32)R->im+(i&1)*8+(i>>1)*B,d=R->d+i*PW;
  if(R->over)blit(sh<<28|0xfca0000|sh<<12,ms,d,im,mk,d,SROW-2*wd,16-2*wd,8-2*wd,SROW-2*wd,R->h,wd);
  else blit(sh<<28|0x9f00000,ms,0,0,im,d,0,0,16-2*wd,SROW-2*wd,R->h,wd);}}
/* ---- hardware sprites: four pairs of 64 dots, handed out from the front of the scene to the back; the copper loads the second player
   of a pair, and then the score panel, on the way down the screen */
static struct{u8 n;s16 s2,sh;Rec*r[2];}pr[4];static u8 sbusy[(NB+12)&~3] __attribute__((aligned(4)));u32 st_spr;
static s32 sfind(s32 lo,s32 hi,s32 dn){s32 a=(lo+camy+3)>>2,b=(hi+camy)>>2;if(a<1)a=1;if(b>=NB)b=NB-1;   /* a free place among the bands that start on lines lo..hi */
 if(dn){for(;b>=a;b--)if(!sbusy[b])return b;}else for(;a<=b;a++)if(!sbusy[a])return a;return -1;}
static void sobj(u16*w,u32 p,Rec*R){u32 a=(u32)R->im;sput(w,p,a,a+(R->e->mko>>1),R->y,R->y+R->h,R->x);}
static void shud(u16*w,u32 p){u32 a=HUDS+p*2*HUDSZ+16+hudtop*16;sput(w,p,a,a+HUDSZ,hudtop,224,p*64);}
/* is there any glass in front of this one? */
static u32 glassat(Rec*R,u32 j){static const s16 rg[3][3]={{416,432,0},{472,488,2},{624,680,4}};s32 a=R->y+camy-rg[j][0],z=a+R->h-1,x=(R->x>>4)*16+camx;u32 cs,m=0;
 if(a<0)a=0;if(z>=rg[j][1]-rg[j][0])z=rg[j][1]-rg[j][0]-1;if(x<0)return 1;cs=((2u<<R->wd)-1)<<(x>>4);for(a>>=3,z>>=3;a<=z;a++)m|=fz[a+rg[j][2]];return m&cs;}
u32 spst[10];
static void spr_check(void){
#ifdef CHKCOP
 {static u8 sv;static u32 v0[16];u32 q;u16*h=HUDCOP(bbuf);if(!v0[2])for(q=2;q<16;q++)v0[q]=((vu32*)0)[q];
  if(!sv)for(q=2;q<16;q++)if(((vu32*)0)[q]!=v0[q]){sv=1;str("BADVEC ");hex(q);hex(((vu32*)0)[q]);str("\n");break;}
  if(!sv&&(h[0]!=0x106||h[32]!=0x84||h[34]!=0x86||h[36]!=0x8a)){sv=1;str("BADHUDCOP ");hex(bbuf);hex(steps);hex(h[0]);hex(h[32]);hex(h[36]);str("\n");}
  if(!sv&&(MAINL(bbuf)[0]!=0x102||mspr[bbuf][64]!=0x8a)){sv=1;str("BADMAIN ");hex((u32)mspr[bbuf]);hex(mspr[bbuf][64]);str("\n");}}
 {static u8 said;u32 q;u16*z=CHAIN(bbuf);if(!said)for(q=0;q<nsused[bbuf];q++){u16*w=(u16*)((u32)sused[bbuf][q]&~1);if(w<z||w>z+CHSZ/2-16){said=1;str("BADSLOT ");hex(q);hex((u32)w);hex(bbuf);hex(hudtop);hex(camy);str("\n");}}
  if(!said&&camy!=lastcam[bbuf]){extern u32 now(void);for(q=0;q<NB;q++){u16*w=z+slpos[q];u32 k;for(k=0;k<22;k+=2)if(w[k]!=0x1fe&&!(w[k]>=0x120&&w[k]<0x180)&&w[k]!=0x84&&w[k]!=0x86&&w[k]!=0x8a){said=1;str("BADCOP ");hex(q);hex(k);hex(w[k]);hex(w[k+1]);hex(hudtop);str("\n");break;}if(said)break;}}}
#endif
}
/* who gets one: only thinking, nothing is written to the lists yet */
static void spr_pick(u32 n){s32 i,j,p;static const s16 rg[3][2]={{416,432},{472,488},{624,680}};
 {u32*q=(u32*)(sbusy+(camy>>4)*4),*e=q+16;if(e>(u32*)(sbusy+sizeof sbusy))e=(u32*)(sbusy+sizeof sbusy);while(q<e)*q++=0;}
 for(p=0;p<4;p++){pr[p].n=0;pr[p].s2=pr[p].sh=-1;}
#ifdef SPST
#define WHY(k) spst[k]++
 {static u32 c;extern void str(const char*);if(++c%400==0){str("SPR ");for(i=0;i<10;i++)hex(spst[i]);str("\n");}}
#else
#define WHY(k) 0
#endif
 for(i=n;i--;){Rec*R=&recs[i],*Q;s32 y0,y1,x0,x1,mp=0;WHY(0);if(R->id<1||R->id>16)WHY(8);if(R->e->mixed!=SPRK)continue;WHY(1);
  y0=R->y;y1=y0+R->h;x0=R->x;x1=x0+R->pw;if(y1>hudtop-9){WHY(2);goto no;}if(R->h+R->cut!=R->e->h||((u32)R->im&7)){WHY(3);goto no;}
  if(glassy)for(j=rinkrev?2:0;j<3;j++)if(y0+camy<rg[j][1]&&y1+camy>rg[j][0]&&glassat(R,j)){WHY(4);goto no;}
  for(Q=R+1;Q<recs+n;Q++)if(Q->x<x1&&Q->x+(s16)Q->pw>x0&&Q->y<y1&&Q->y+(s16)Q->h>y0){if(!Q->spr){WHY(5);goto no;}if(Q->spr>mp)mp=Q->spr;}
  for(p=mp;p<4;p++){s32 s,z;
   if(!pr[p].n){if(hudtop<224){s=sfind(y1+1,hudtop-1,1);if(s<0)continue;sbusy[s]=1;pr[p].sh=s;}pr[p].n=1;pr[p].r[0]=R;break;}
   if(pr[p].n==1){Rec*O=pr[p].r[0];s32 a=O->y,e=a+O->h;
    if(y1+6<=a){s=sfind(y1+1,a-1,0);if(s<0)continue;sbusy[s]=1;pr[p].s2=s;pr[p].r[1]=O;pr[p].r[0]=R;pr[p].n=2;break;}
    if(e+6<=y0){s=sfind(e+1,y0-1,0);if(s<0)continue;sbusy[s]=1;if(hudtop<224){z=pr[p].sh;sbusy[z]=0;z=sfind(y1+1,hudtop-1,1);if(z<0){sbusy[s]=0;sbusy[pr[p].sh]=1;continue;}sbusy[z]=1;pr[p].sh=z;}
     pr[p].s2=s;pr[p].r[1]=R;pr[p].n=2;break;}}}
  if(p<4){R->spr=p+1;st_spr++;WHY(6);}else WHY(7);
  no:;}
}
static void spr_put(void){s32 i,p;u32 b=bbuf;u16*c=CHAIN(b);spr_check();
 for(i=0;i<nsused[b];i++)sl_free(sused[b][i]);nsused[b]=0;
 for(p=0;p<4;p++){u16*m=mspr[b]+p*16,*w;
  if(pr[p].n)sobj(m,p,pr[p].r[0]);else if(hudtop<224)shud(m,p);else sput(m,p,NULLSPR,NULLSPR,0,0,0);
  if(pr[p].n==2){w=c+slpos[pr[p].s2];w[0]=w[2]=w[4]=0x1fe;sobj(w+6,p,pr[p].r[1]);sused[b][nsused[b]++]=w;}
  if(pr[p].n&&hudtop<224){w=c+slpos[pr[p].sh];w[0]=w[2]=w[4]=0x1fe;shud(w+6,p);sused[b][nsused[b]++]=w;}}
 if(hudtop<224){u16*w;i=(hudtop+camy)>>2;if(i<1)i=1;if(i>=NB)i=NB-1;if(i<=camy>>2)i=(camy>>2)+1;w=c+slpos[i];{u32 h=(u32)HUDCOP(b),a=(u32)(w+(w[0]==0x1fe?6:SLOT));w[0]=0x84;w[1]=h>>16;w[2]=0x86;w[3]=h;w[4]=0x8a;w[5]=0;((u16*)h)[33]=a>>16;((u16*)h)[35]=a;}sused[b][nsused[b]++]=w;}}
u32 op[2][11],hist[2][7];
/* what was drawn into each buffer, so that only the part the new picture does not cover has to be erased */
typedef struct{u16 id;s16 xw;u16 wd,h;s16 y,pad;}Old;static Old oldp[2][MAXO],olds[2][MAXO];static u16 nop[2],nos[2];
u8 sprok[848];static u8 byid[64];
u32 clq[MAXO*4*3];           /* hold: only write things down, start nothing */
static inline void clear1(u32 d,u32 h,u32 w){u32 z=(h*4)<<16|w;w=PW-2*w;
#ifdef CHKCOP
 if(!h||h>224||(z&0xffff)>24||!(z&0xffff)||d<SKB||d+h*SROW>SKB+2*SKSIZE+64){str("BADCLEAR ");hex(d);hex(z);hex(steps);str("\n");return;}
#endif
 if(hold){blit(0x1000000,0xffffffff,0,0,0,d,0,0,0,w,z>>16,z&0xffff);return;}
 {u32*q=clend;q[0]=d;q[1]=w;q[2]=z;clend=q+3;q=clget;
  if(!(CUSTOM(2)&0x4000)){CUSTOML(0x54)=q[0];CUSTOM(0x66)=q[1];CUSTOML(0x5c)=q[2];clget=q+3;}}}
/* each rectangle is started as soon as the blitter is free; those that are left are started between the players in asm_blits */
static void clears(u32 b,u32 n){Old*o=oldp[b];u32 i,k=nop[b],base=SKB+8+(b?SKSIZE:0);
#define CL(Y,H,X,W) clear1(base+(Y)*SROW+(X)*2,H,W)
 clget=clend=clq;if(!hold){bwait();CUSTOML(0x40)=0x1000000;}
 while(k--){s32 x0=o->xw,x1=x0+o->wd,y0=o->y,y1=y0+o->h;i=o->id?byid[o->id]:0;o++;
  if(i){Rec*R=&recs[i-1];s32 nx0=R->xw,nx1=nx0+(s16)R->wd,ny0=R->y,ny1=ny0+(s16)R->h;
   if(!R->over&&nx0<x1&&nx1>x0&&ny0<y1&&ny1>y0){
    if(y0<ny0){CL(y0,ny0-y0,x0,x1-x0);y0=ny0;}if(y1>ny1){CL(ny1,y1-ny1,x0,x1-x0);y1=ny1;}
    if(x0<nx0)CL(y0,y1-y0,x0,nx0-x0);if(x1>nx1)CL(y0,y1-y0,nx1,x1-nx1);continue;}}
  CL(y0,y1-y0,x0,x1-x0);}}
static void fig_blits(void);
/* from here on the hidden buffer is written: the last picture must have been finished and shown */
static void fans(u32 b);
static void showwait(void){
#ifdef DET
 extern void detwait(void),detgo(void);detwait();
#endif
#ifdef OLDPEND
 while(GB(0xbf78)&1);while(!bqidle);
#else
 while(fready&&GB(0xbf78)&1);while(!bqidle);fready=0;
#endif
#ifdef CHKCOP
 if(nb!=bbuf){str("BADBUF ");hex(steps);hex(nb);hex(mstart);hex(GW(0xbf78));hex(vblanks-flipvb);hex(mode);hex(fready);hex(GL(0xb03a));str("\n");}
#endif
#ifdef DET
 detgo();
#endif
}
/* everything that can be worked out while the buffer to draw into is still on the screen */
static __attribute__((noinline)) void lists1(u32 n){spr_pick(n);asm_occ(n);}
static __attribute__((noinline)) void lists2(u32 b,u32 n){u32 i;bq=blq;bqget=bqend=blq;
 {Rec*R=recs;for(i=1;i<=n;i++,R++)if(!R->spr)byid[R->id]=i;byid[0]=0;}
#ifndef NOBLIT
 clears(b,n);asm_blits(n);
 while(clget!=clend){u32*q=clget;bwait();CUSTOML(0x54)=q[0];CUSTOM(0x66)=q[1];CUSTOML(0x5c)=q[2];clget=q+3;}
 if(glassy)glass(n);
 if(figpend){figpend=0;figcopy=1;fig_blits();}
#endif
}
static void draw_all(u32 b){u32 n,i,k,early=0;Old*o;
 n=asm_clip(nit,SKB+8+(b?SKSIZE:0));
#ifndef NOEARLY
 while(fready&&GB(0xbf78)&1)if(bqidle){hold=1;lists1(n);lists2(b,n);hold=0;early=1;break;}
#endif
 showwait();
#ifndef NOBLIT
 if(!rdone)rend=rget+ntq[b];
#endif
 copper_frame(b);if(!early)lists1(n);spr_put();
#ifndef NOBLIT
 asm_rest();
 fans(b);
 ntq[b]=asm_shared(n,tq[b*2+egen[b]],b,camy<<16|(u16)camx);
#endif
 if(!early)lists2(b,n);
#ifndef NOBLIT
 if(bq!=bqend)blit_kick();
#endif
 {Rec*R=recs;for(i=n,o=oldp[b];i--;R++){byid[R->id]=0;if(R->spr)continue;*(u32*)&o->id=(u32)R->id<<16|(u16)R->xw;*(u32*)&o->wd=*(u32*)&R->wd;o->y=R->y;o++;}nop[b]=o-oldp[b];}
#ifdef STATS
 {Blit*q;u32 h=hudtop<0xb0,z;for(q=blq;q<bq;q++){z=(q->size>>16&0x7fff)*(q->size&0xffff);op[h][2+((q->con>>24&15)==9?1:2)]+=z;op[h][7]++;}
  for(i=0;i<ntq[b];i++){q=&tq[b*2+egen[b]][i];z=(q->size>>16)*(q->size&0xffff);op[h][5]+=z;op[h][6]+=z;op[h][7]+=2;}}
 {static u32 ls,lh;op[lh][0]++;{u32 dd=steps-ls;if(dd>6)dd=dd>90?0:6;hist[lh][dd]++;}op[lh][1]+=steps-ls>12?0:steps-ls;ls=steps;lh=hudtop<0xb0;op[lh][8]+=n;for(i=0;i<n;i++)if(recs[i].spr)op[lh][9]++;}
#endif
#ifdef CHKCOP
 {Blit*q;static u8 said;u32 l;if(bq>blq+190){str("LISTLEN ");hex(bq-blq);}
  for(l=0;l<2&&said<6;l++)for(q=l?tq[b*2+egen[b]]:blq;q<(l?tq[b*2+egen[b]]+ntq[b]:bq);q++){u32 w=q->size&0xffff,h=q->size>>16&0x7fff,e=q->d+(h-1)*(w*2+(s16)q->modad)+w*2;
   if(!w||w>32||!h||h>1000||q->d<0x100000||e>0x174000||(e>0x155000&&q->d<0x16a800)||(q->d&1)){u32 z;said++;str("BADBLIT list ");hex(l);for(z=0;z<9;z++)hex(((u32*)q)[z]);hex(steps);hex(n);hex(nit);hex(camx<<16|camy);str("\n");
    for(z=0;z<n;z++){u32 y;str(" r ");for(y=0;y<10;y++)hex(((u32*)&recs[z])[y]);for(y=0;y<8;y++)hex(((u32*)recs[z].e)[y]);str("\n");}break;}}}
#endif
}
static void glass(u32 n){static const s16 rg[3][3]={{416,432,0},{472,488,2},{624,680,4}};Rec*R=recs;
 for(;n--;R++){s32 w0,w1;u32 k,cs;if(R->spr)continue;w0=R->y+camy;w1=w0+R->h;if(w1<=(rinkrev?624:416)||w0>=680)continue;
  {s32 mx=((R->x>>4)<<4)+camx;if(mx<0)continue;cs=((2u<<R->wd)-1)<<(mx>>4);
  for(k=rinkrev?2:0;k<3;k++){s32 a=rg[k][0],z=rg[k][1],h;const u32*f=fz+rg[k][2];u32 sh,A,off,ww,d,p,q;if(w1<=a||w0>=z)continue;
   p=w0>a?(w0-a)>>3:0;q=((w1<z?w1:z)-1-a)>>3;while(p<=q&&!(f[p]&cs))p++;if(p>q)continue;while(!(f[q]&cs))q--;     /* only the lines where there is glass in front of this player */
   {s32 y0=a+p*8,y1=a+q*8+8;if(y0<w0)y0=w0;if(y1>w1)y1=w1;h=y1-y0;
   A=(u32)FRONT+(y0-a+rg[k][2]*8)*4*FRSTR+(mx>>4)*2;off=y0*RSTR+8+(mx>>4)*2;
   sh=(16-(mx&15))&15;ww=R->wd+(sh?1:0);d=SKB+nb*SKSIZE+(y0-camy)*SROW+8+((R->x>>4)-(sh?1:0))*2;
   blit(sh<<28|0xb0a0000,0xffffffff,d,0,A,d,PW-2*ww,0,FRSTR-2*ww,PW-2*ww,h*4,ww);
   ww=R->wd+1;blit(0xfca0000,0xffffffff,RINK+(3+nb)*RPL+off,RINK+5*RPL+off,A,RINK+(3+nb)*RPL+off,RSTR-2*ww,RSTR-2*ww,4*FRSTR-2*ww,RSTR-2*ww,h,ww);}}}}}
/* ---- game objects */
static const u16*skf;
u16 cbud;struct{u16 k,rb;u8 T;}lastp[32];   /* at most one new pose is prepared per picture; the others keep their pose for one more */
u16 spron=1;           /* a window is open: the sprites are taken, so the players had better be laid out for the blitter */
void skater(u32 fr,u32 at,s32 x,s32 y,u32 id){curid=id<16?id+1:id==30?30:0;{u32 f=fr&0x7ff,k,T=at&1,rb;u16*s,*tab;Ent*e;if(!f||f>845)return;at^=fr&0xf800;k=f*4+(at>>11&3);rb=at&0x6000;
 tab=T&&id<16&&sprok[f]&&spron?sptab:sktab;s=&tab[k];e=ENT(*s);
 if(!e||(e->mixed==3&&e->T!=T)||e->key!=rb){
  if(!cbud&&lastp[id].T==T&&lastp[id].rb==rb&&(e=ENT(tab[lastp[id].k]))&&e->key==rb&&!(e->mixed==3&&e->T!=T)){draw(e,x,y,e->mixed==2?T:e->T);return;}
  {u32 a=skf[f],b=skf[f+1];const Pc*p=(const Pc*)((u32)skf+a);if(cbud)cbud--;
   if(tab==sptab)e=composes(s,p,(b-a)>>3,at&0x7800,box_tab[f]);else e=compose(s,p,(b-a)>>3,skt,0,at&0x7800,T,0,0,0,box_tab[f]);if(!e)return;e->key=rb;}}
 lastp[id].k=k;lastp[id].rb=rb;lastp[id].T=T;draw(e,x,y,e->mixed==2?T:e->T);}}
/* the spectators who move (pictures 1 to 18 of the first set) sit on the rink's own grid and seldom change, so they are not drawn with
   the players: whoever is in view is painted into the rink's bitmap, and only when a new picture is due. It scrolls by itself */
#define FANF 18
#define FANC 264                          /* cells of the rink that ever change; pieces of 8x8 dots that ever go there */
#define FANP 464
#define FANM CACHE1                       /* what is needed often, taken off the end of the picture cache: pieces (outline, 4 planes), the bare rink */
#define FPIC(i) ((u8*)FANM+(i)*40)
#define FBARE(i) ((u8*)FANM+FANP*40+(i)*32)
#define FMAP ((u16*)(FANM+FANP*40+FANC*32))        /* [picture, 0 is none][cell]: piece+1 or 0 */
static u8 fcx[FANC+2],fcy[FANC+2];static u16 fcur[FANC],frow[86];
#define fpt (FMAP+(FANF+1)*FANC)
#define fpk (fpt+FANP)
static u8 fpok[FANP],fbok[FANC];static u16 nfc,nfp;static u8 fanok,fanwait;static u16 fanbase,fant0=~0,fant1;static u32 fanwas;
static void fan_reset(void){u32 i;fanbase=0;for(i=0;i<FANC;i++)fcur[i]=fbok[i]=0;for(i=0;i<FANP;i++)fpok[i]=0;fanwas=~0;fanwait=1;}
/* once: which cells and pieces there are */
static __attribute__((cold,noinline)) void fan_init(void){const u16*b=(const u16*)((ROM+0xa4b54u)+*(u32*)(ROM+0xa4b58u));u32 f,i,k,pass;u8(*at)[48]=(u8(*)[48])SKB;u32 u,v;for(i=0;i<85*48;i++)at[0][i]=0;       /* (the player planes are cleared after this) */
 for(f=1;f<=FANF;f++)for(i=b[f];i<b[f+1];i+=8){const Pc*p=(const Pc*)((u32)b+i);for(u=0;u<(p->a>>2&3)+1u;u++)for(v=0;v<(p->a&3)+1u;v++)at[(p->y>>3)+v][(p->x>>3)+u]=1;}
 nfc=nfp=0;for(v=0;v<85;v++){frow[v]=nfc;for(u=0;u<48;u++)if(at[v][u]&&nfc<FANC){fcx[nfc]=u;fcy[nfc++]=v;}}frow[85]=nfc;
 for(i=0;i<(FANF+1)*FANC;i++)FMAP[i]=0;
 for(f=1;f<=FANF;f++)for(i=b[f];i<b[f+1];i+=8){const Pc*p=(const Pc*)((u32)b+i);u32 w=(p->a>>2&3)+1,h=(p->a&3)+1;
  for(u=0;u<w;u++)for(v=0;v<h;v++){u32 y=(p->y>>3)+v,x=(p->x>>3)+u,t=(p->t+(p->a&0x800?w-1-u:u)*h+(p->a&0x1000?h-1-v:v)),c;
   k=y<<8|(p->a>>11&3);
   for(c=0;c<nfp&&(fpt[c]!=t||fpk[c]!=k);c++);if(c==nfp){if(nfp>=FANP)continue;fpt[c]=t;fpk[c]=k;nfp++;if(t<fant0)fant0=t;if(t>fant1)fant1=t;}
   for(pass=frow[y];pass<frow[y+1];pass++)if(fcx[pass]==x)FMAP[f*FANC+pass]=c+1;}}
 fanok=1;}
static void fan_piece(u32 i){u32 y=fpk[i]>>8,fl=fpk[i]&3,j,h;const u32*t=TILES+(u32)(fpt[i]+fanbase)*8;u8*o=FPIC(i);s32 st=1;if(fl&2){t+=7;st=-1;}
 for(h=0;h<2;h++){const u8*l=bnd(y*2+h)+16+16;u32 p=0,q=0,r=0,z=0,m=0,a=0,b=0,c=0,d=0,k;     /* 32 dots at a time, plane by plane, colour by colour */
  for(j=0;j<4;j++,t+=st){u32 w=*t;p=p<<8|w>>24;q=q<<8|(w>>16&255);r=r<<8|(w>>8&255);z=z<<8|(w&255);}
  if(fl&1){
#define MIRROR(v) v=(v>>4&0x0f0f0f0f)|(v&0x0f0f0f0f)<<4;v=(v>>2&0x33333333)|(v&0x33333333)<<2;v=(v>>1&0x55555555)|(v&0x55555555)<<1
   MIRROR(p);MIRROR(q);MIRROR(r);MIRROR(z);}
  m=p|q|r|z;
  if(m)for(k=1;k<16;k++){u32 e=(k&1?p:~p)&(k&2?q:~q)&(k&4?r:~r)&(k&8?z:~z);if(e){u32 v=l[k];if(v&1)a|=e;if(v&2)b|=e;if(v&4)c|=e;if(v&8)d|=e;}}
  for(j=0;j<4;j++,o+=5){o[0]=m>>24;m<<=8;o[1]=a>>24;a<<=8;o[2]=b>>24;b<<=8;o[3]=c>>24;c<<=8;o[4]=d>>24;d<<=8;}}
 fpok[i]=1;}
/* is a player on the screen, who shares a plane with the rink, on this cell? then it has to wait */
static u32 fan_busy(u32 b,u32 a){Blit*q=tq[b*2+egen[b]],*e=q+ntq[b];for(;q<e;q++){s32 r=a-(q->d&~63),x=(a&63)-(q->d&63);u32 h=q->size>>16;if(r>-512&&r<(s32)h*64&&x>=-1&&x<(s32)(q->size&0xffff)*2)return 1;}return 0;}
static void fan_put(u32 c,u32 v){u32 x=fcx[c],y=fcy[c],j,d=RINK+y*8*RSTR+8+x;u8*s=FBARE(c);const u8*p;u8 any=0;
 if(!fbok[c]){vu8*r=(vu8*)d;fbok[c]=1;for(j=0;j<8;j++,r+=RSTR){s[j*4]=r[0];s[j*4+1]=r[RPL];s[j*4+2]=r[2*RPL];s[j*4+3]=r[5*RPL];}}
 if(!v){for(j=0;j<8;j++,s+=4,d+=RSTR){vu8*r=(vu8*)d;r[0]=s[0];r[RPL]=s[1];r[2*RPL]=s[2];r[3*RPL]=r[4*RPL]=r[5*RPL]=s[3];}}
 else{s32 g=y==52||y==53?(s32)y-52:y==59||y==60?(s32)y-57:y>=78?(s32)y-74:-1;const u8*f=g>=0?FRONT+g*8*4*FRSTR+x:0;
  if(!fpok[v-1])fan_piece(v-1);p=FPIC(v-1);
  for(j=0;j<8;j++,s+=4,p+=5,d+=RSTR){vu8*r=(vu8*)d;u32 m=p[0],n,q;if(f){m&=~*f;f+=4*FRSTR;}n=~m;
   r[0]=(s[0]&n)|(p[1]&m);r[RPL]=(s[1]&n)|(p[2]&m);r[2*RPL]=(s[2]&n)|(p[3]&m);q=(s[3]&n)|(p[4]&m);any|=q;r[3*RPL]=r[4*RPL]=r[5*RPL]=q;}
  if(any){tnz[y][x]=1;tn[y]|=1u<<(x>>1);}}
 fcur[c]=v;}
extern u32 fan_scan(const u16*want,const u16*have,const u8*x,u32 pairs,u32 x0,u32 dx,u16*list);
#ifndef FANN
#define FANN 8
#endif
/* called when the hidden buffer has been cleaned and nothing is drawn yet */
static u16 fanf;u32 st_fan[3];
static void fans(u32 b){u32 f=fanf<=FANF?fanf:0,x0=camx>>3,x1=(camx+255)>>3,y0=camy>>3,y1=(camy+223)>>3,c,e,n,now;const u16*m=&FMAP[f*FANC];static u16 l[FANN];
 now=f<<24|x0<<16|y0<<8|((x1-x0)&1)<<1|((y1-y0)&1);if(now==fanwas&&!fanwait)return;fanwas=now;fanwait=0;if(y1>84)y1=84;bwait();st_fan[0]++;
 c=frow[y0];n=(frow[y1+1]-c+1)>>1;if(!n)return;n=fan_scan(m+c,fcur+c,fcx+c,n,x0,x1-x0,l);if(n>=FANN-1)fanwait=1;
 for(e=0;e<n;e++){u32 k=c+l[e];
#ifdef CHKCOP
 if(k>=nfc||fcy[k]>84||fcx[k]>47||m[k]>nfp||n>FANN){str("BADFAN ");hex(k);hex(m[k]);hex(n);hex(steps);str("\n");continue;}
#endif
 if(fan_busy(b^1,RINK+(3+(b^1))*RPL+fcy[k]*8*RSTR+8+fcx[k])){fanwait=1;continue;}fan_put(k,m[k]);st_fan[1]++;}
#ifdef FLOG
 if(st_fan[0]%256==0){str("FAN ");hex(pic);hex(st_fan[0]);hex(st_fan[1]);hex(st_comp);str("\n");}
#endif
}
static u32 project(volatile s16*o,s32*x,s32*y){s32 X=o[0]-GS(0xbd1c),Y=o[10]-GS(0xbd18),z=o[12];if(z<0)return 0;if(X>0x90||X<-0x90)return 0;Y+=z+(z>>1);if(Y>0x90||Y<-0x90)return 0;*x=X+128;*y=112-Y;return 1;}
static void frameat(u32 cont,u32 f,u32 base,u32 at,s32 x,s32 y){const u16*b=(const u16*)(cont+*(u32*)(cont+4));u32 a=b[f],z=b[f+1],key=cont<<8^f<<2^base<<20^at>>11,h=(key^key>>9^key>>18)&511;Ent*e=ENT(htab[h]);
 if(!e||e->key!=key){e=compose(&htab[h],(const Pc*)((u32)b+a),(z-a)>>3,TILES,base,at&0x7800,0,0,0,0,0);if(!e)return;e->key=key;}draw(e,x,y,e->T);}
static Ent*fige[3];
static void fig_prep(void){const u16*b=(const u16*)((ROM+0xa78aeu) +*(u32*)((ROM+0xa78aeu) +4));u32 k,base=GW(0xb01c);s32 x,y;
 if(figredo&2){while(!bqidle);for(y=0;y<10;y++)for(x=0;x<14;x++){s32 X=x+figcx,Y=y+figcy;if(X>=0&&X<32&&Y>=0&&Y<28)cellpix(Y*32+X,(u8*)FIGBASE+y*512+x,64,16,32,48);}}
 for(k=0;k<3;k++){s32 f=figs[k].f;u32 at=figs[k].a&0x7800,key=0x5a000000|f<<20|base<<4|at>>11,h=(key^key>>9^key>>18)&511;Ent*e;fige[k]=0;if(f<=0||f>10)continue;
  e=ENT(htab[h]);if(!e||e->key!=key){hlut=hudt;e=compose(&htab[h],(const Pc*)((u32)b+b[f]),(b[f+1]-b[f])>>3,TILES,base,at,0,0,0,0,0);hlut=0;if(!e)continue;e->key=key;}
  e->pad=pic;fige[k]=e;}
 figredo=0;figpend=1;}
static void fig_blits(void){u32 k,p;s32 g,y0=0,y1=80;
 blit(0x9f00000,0xffffffff,0,0,FIGBASE,FIGW,0,0,2,2,320,7);
 for(k=3;k--;){Ent*e=fige[k];s32 x,y,h,w,cut=0;u32 sh,a,d;if(!e)continue;x=e->xo+figx-figcx*8;y=e->yo+figy-figcy*8;h=e->h;if(x<0||x>=112)continue;if(y<0){cut=-y;h+=y;y=0;}if(y+h>80)h=80-y;if(h<=0)continue;
  sh=x&15;w=e->w+(sh?1:0);if((x>>4)+w>8)w=8-(x>>4);a=(u32)(e+1)+cut*e->w*8;d=FIGW+y*64+(x>>4)*2;
  blit(sh<<28|0xfca0000|sh<<12,sh&&w>e->w?0xffff0000:0xffffffff,d,a,a+e->mko,d,16-2*w,e->w*2-2*w,e->w*2-2*w,16-2*w,h*4,w);}
 if(figcy<0)y0=-figcy*8;if(figcy*8+80>224)y1=224-figcy*8;if(y1<=y0)return;
 for(g=0;g<4;g++){s32 a=g*8,z=a+8;if(a<figcx)a=figcx;if(z>figcx+14)z=figcx+14;if(a>=z)continue;
  for(p=0;p<4;p++)blit(0x9f00000,0xffffffff,0,0,FIGW+y0*64+p*16+a-figcx,HUDS+(g*2+(p>>1))*HUDSZ+16+(figcy*8+y0)*16+(p&1)*8+(a&7),0,0,64-(z-a),16-(z-a),y1-y0,(z-a)>>1);}}
extern u32 asm_crowd(const Pc*p,u32 n,u32 cam);
static void crowd(u32 cont,s32 f,u32 base){const u16*b;const Pc*p;u32 n;if(f<=0||!cont)return;b=(const u16*)(cont+*(u32*)(cont+4));p=(const Pc*)((u32)b+b[f]);n=(b[f+1]-b[f])>>3;
 while((n=asm_crowd(p,n,camy<<16|(u16)camx))!=~0u){s32 x=p[n].x-camx,y=p[n].y-camy;{Pc q=p[n];u32 key=(u32)(q.t+base)<<16|q.a,h=(key>>16^key^key>>9)&511;Ent*e=ENT(htab[h]);q.x=q.y=0;
   if(!e||e->key!=key){e=compose(&htab[h],&q,1,TILES,base,0,0,0,0,0,0);if(!e)continue;e->key=key;}draw(e,x,y,e->T);}}}
static void arrow(u32 oa,u32 fr){volatile s16*o=(volatile s16*)(oa-0x8000);static const u8 dir[16]={0,1,2,0,4,0,0,0,3};s32 x,y;u32 d=0,i;static const s16 tb[8][4]={{0,0x64,0,0},{0x74,0x64,1,0},{0x74,0,2,0},{0x74,-100,1,0x1000},{0,-100,0,0x1000},{-116,-100,1,0x1800},{-116,0,2,0x800},{-116,0x64,1,0x800}};
 if(o[12]<0)return;x=o[0];if((GB(0xc2fa)&1)||(GB(0xc2ee)&8)||(GB(0xc2f2)&4)){s32 a=x<0?-x:x;if(a>=0xa6)return;}
 x-=GS(0xbd1c);y=o[10]-GS(0xbd18);if(x>=0x74)d|=8;if(x<=-0x74)d|=4;if(y>=0x64)d|=1;if(y<=-0x64)d|=2;if(!d)return;(void)dir;
 i=((u8*)(ROM+0x113c0u))[d]&7;if(tb[i][0])x=tb[i][0];if(tb[i][1])y=tb[i][1];skater(fr+tb[i][2],tb[i][3],x+128,112-y,31);}
/* ---- one picture */
static void luts(void){u32 T,r,i,c;for(T=0;T<2;T++)for(r=0;r<2;r++)for(i=0;i<16;i++){u32 bd=~0,bc=2,v=GW(0xbd28+(r*16+i)*2);for(c=T?2:1;c<16;c++){u32 d=cd(v,c==1?0x444:GW(0xbd28+(32+T*16+c)*2));if(d<bd){bd=d;bc=c;}}lutc[T][r][i]=bc;}
 {static const u16 want[12]={0,0x222,0x444,0x666,0xaaa,0xccc,0xeee,0x2ac,0x48c,0x66a,0x04a,0xeec};u32 k,q;        /* black, greys, yellow, orange, skin, ice; then what sets the teams apart */
  for(k=0;k<15;k++){u32 bd=k<12?~0:0,bi=0;for(i=0;i<64;i++){u32 v=GW(0xbd28+i*2),d;if(!(i&15))continue;if(k<12){d=cd(v,want[k]);if(d<bd){bd=d;bi=i;}}
     else{u32 m=~0;if(i<35||(i&15)<3||(i&15)>13)continue;for(q=0;q<k;q++){d=cd(v,GW(0xbd28+hudsrc[q]*2));if(d<m)m=d;}if(m>bd){bd=m;bi=i;}}}
   hudsrc[k]=bi?bi:1;}
  for(r=0;r<4;r++)for(i=0;i<16;i++){u32 bd=~0,bc=1;for(k=0;k<15;k++){u32 d=cd(GW(0xbd28+(r*16+i)*2),GW(0xbd28+hudsrc[k]*2));if(d<bd){bd=d;bc=k+1;}}hudl[r][i]=i?bc:0;}}
}
/* one plane of the rink also carries half of a team: take what is left of the players out of both copies */
static __attribute__((cold,noinline,section(".low2"))) void rink_wipe(void){u32*a=(u32*)(RINK+5*RPL),*b=(u32*)(RINK+3*RPL),*c=(u32*)(RINK+4*RPL),n=RPL/16;while(!bqidle);
 while(n--){u32 v=*a++;*b++=v;*c++=v;v=*a++;*b++=v;*c++=v;v=*a++;*b++=v;*c++=v;v=*a++;*b++=v;*c++=v;}}
/* the text screens leave the rink's bitmap alone, so after an interval it only needs building again if the rink or its colours differ */
static u16 rkey[66];static u8 rbuilt;
static u32 rink_same(void){u32 i,k=rbuilt;u16 v;for(i=0;i<66;i++){v=i<64?GW(0xbd28+i*2):i==64?GB(0xc2f4)>>4&1:teamlogo();if(rkey[i]!=v){rkey[i]=v;k=0;}}rbuilt=1;return k;}
static __attribute__((cold,noinline)) void enter(void){u32 i;vu32*z;blits_end();CUSTOM(0x96)=0x01a0;rinkok=1;
#ifdef TRLOG
 {u32 q=now(),same=rink_same();hex(same);if(same)rink_wipe();else build_rink();str("rink ");hex((now()-q)&0xffff);
#else
 {u32 same=rink_same();if(same)rink_wipe();else{build_rink();if(!fanok)fan_init();fan_reset();}
#endif
 bwait();for(z=(vu32*)SKB;(u32)z<SKB+2*SKSIZE;)*z++=0;

 if(!same){luts();hudt_init();rlt_init();}}
 cflush();figon=figredo=0;hud_all();main_lists();chains();nop[0]=nop[1]=ntq[0]=ntq[1]=0;blits_init();fready=0;gflush=0;
 for(i=0;i<8;i++){vu16*s=(vu16*)(HUDS+i*HUDSZ);u32 h=LEFT-1+(i>>1)*64,e=top+224;s[0]=((top&255)<<8)|((h>>1)&255);s[4]=((e&255)<<8)|(i&1?0x80:0)|((e>>8)<<1)|(h&1);}
 tshown=0;tgo=0;bbuf=0;}

void match_frame(void){u32 i;u32 t0;
#ifdef STATS
 t0=now();
#endif
 if(!mode||!rinkok||rinkrev!=((GB(0xc2f4)>>4)&1)){while(GB(0xbf78)&1);mode=0;fready=0;while(rendering);CUSTOM(0x9a)=0x20;
#ifdef TRLOG
 {u32 q=now();str("ENTER ");hex(steps);hex(mode);hex(rinkok);hex(rinkrev);hex(GB(0xc2f4));enter();str("took ");hex((now()-q)&0xffff);str("\n");}
#else
 enter();
#endif
 mode=1;CUSTOM(0x9a)=0x8020;mstart=1;}
 /* queued text: last in, first out, as the game expects */
 {u32 q=qend;while(q>0x38b4){q-=8;upload(*(const u8**)q,*(u16*)(q+4),*(u16*)(q+6));}}
 if(gflush){gflush=0;if(fan_hit){fan_hit=0;for(i=0;i<FANP;i++)fpok[i]=0;}for(i=0;i<512;i++)htab[i]=0;}
 if(tchg1){hud_changed(tchg0,tchg1);tchg0=4096;tchg1=0;}
 camx=64+GS(0xbd1c);camy=256-GS(0xbd18);if(camx<0)camx=0;if(camx>128)camx=128;if(camy<0)camy=0;if(camy>456)camy=456;
#ifdef NODRAW
 if(steps>3400){fready=1;return;}
#endif
 nit=0;{static u8 held;u32 q=vblanks*262+((CUSTOML(4)>>8)&0x1ff),late=q-tlast;tlast=q;if(late>LATE&&held<2){cbud=0;held++;}else{cbud=1;held=0;}}curid=0;pic++;
 glassy=rinkrev?camy>400:camy>192;

 fanf=0;fig_check();if(nhud)hud_draw();spron=hudtop>=0xb0;if(figon&&figredo)fig_prep();
 if(!(GB(0xc2f4)&0x10)){
  {s32 f=(s8)GB(0xb89b);u32 q=GW(0xb01a);if(q!=fanbase){fanbase=q;fanlo=(q+fant0)*32;fanhi=(q+fant1+1)*32;for(i=0;i<FANP;i++)fpok[i]=0;fanwas=~0;}fanf=0;if(f>0&&f<=FANF)fanf=f;else crowd((ROM+0xa4b54u),f,q);}crowd((ROM+0xa4b54u),(s8)GB(0xb89a),GW(0xb01a));
  {u32 v=GB(0xc3ea),k,f;k=(v>>4)&15;if(k>3)k=3;for(f=0;f<k;f++)crowd((ROM+0xa4b54u),0x1d+f,GW(0xb01a));k=v&15;if(k>3)k=3;for(f=0;f<k;f++)crowd((ROM+0xa4b54u),0x1a+f,GW(0xb01a));}
  if(GS(0xd6b4)>=0&&GL(0xd6ba)&&!(GB(0xc2ee)&8))crowd(GL(0xd6ba),(s8)GW(0xd6ae),GW(0xd6ac));}
 if(GS(0xb8ac)>=0){s32 x=GW(0xb8ac)>>2;u32 b=GW(0xb026);if(GW(0xc6da)>GW(0xca3e)){static const u8 k3[13]={5,6,7,8,7,8,7,8,7,8,7,6,5};s32 q=x-0xda;if(q<0)q=0;q>>=2;if(q>12)q=12;frameat((ROM+0xa8922u),k3[q],b,0,x-128,0x12a-128);}
  frameat((ROM+0xa8922u),2+((x>>1)-dv(x>>1,3)*3),b,0,x-128,0x12a-128);frameat((ROM+0xa8922u),1,b,0,x-128,0x12a-128);}
 for(i=7;i--;){volatile s16*o=(volatile s16*)(0xbdb4-0x8000+i*0x1c);s32 x,y;if(!project(o,&x,&y))continue;
  if(i==6)skater(o[3],o[2],x,y,30);
  else{u32 f=(u16)o[3],key,at=(u16)o[2]^(f&0xf800);Ent*e=ENT(mktab[i]);f&=0x7ff;if(!f||f>845)continue;key=(u32)GW(0xbe7a+i*2)<<16^f^at<<3^(u32)(u16)o[1]<<24;
   if(!e||e->key!=key){u32 a=skf[f],b=skf[f+1];e=compose(&mktab[i],(const Pc*)((u32)skf+a),(b-a)>>3,skt,0,at&0x7800,0,o[1],2,(u16)o[9]+1,0);if(!e)continue;e->key=key;}
   curid=17+i;draw(e,x,y,e->T);}}
#ifdef OLDPEND
#define PEND (GB(0xbf78)&1)
#else
#define PEND (fready&&GB(0xbf78)&1)       /* the bit alone is not enough: the game saves and restores that word around waits */
#endif
 {u32 p,w;do{p=PEND;nb=bbuf^p;}while(p!=PEND);        /* the buffer that will be hidden */
  w=egen[nb]^=1;rget=rend=tq[nb*2+(w^1)];rdone=0;if(!p&&bqidle){rend+=ntq[nb];rdone=1;}asm_skaters();}
 if(GW(0xc32e)&&GW(0xc32c))arrow(0xbe40,0x349);if(GW(0xc32c))arrow(0xbe24,0x346);arrow(0xbdec,0x183);arrow(0xbdd0,0x180);
 draw_all(nb);
 rcam=camy;fready=1;
#ifdef CHKRACE
 race_say();
#endif

#ifdef STATS
 {extern u32 tdraw,ndraw,mdraw;u32 d=(now()-t0)&0xffff;op[hudtop<0xb0][10]+=d;tdraw+=d;ndraw++;if(d>mdraw)mdraw=d;}
#endif
 }
/* called by the frame interrupt when the game says a picture is complete */
#ifdef CHKCOP
void chkdump(void){u32 b,i;str("cop2 ");for(b=0;b<2;b++){u16*h=HUDCOP(b);hex(MAINL(b)[1+2*53]<<16|MAINL(b)[1+2*54]);hex(h[33]<<16|h[35]);hex(nsused[b]);for(i=0;i<nsused[b];i++)hex((u32)sused[b][i]);hex(lastend[b]);hex(lastcam[b]);}hex(hudtop);hex(camy);hex(bbuf);hex(mstart);str("\n");}
#endif
/* the last blit was finished too late for the start of the frame, but the beam has not reached the picture: show it now, not a frame later */
/* a picture that is ready just after the start of a frame: the beam has not come to the visible part, so it can still go up in this one */
static u32 race(void);static u8 raceok;
static inline u32 beam(void){return(CUSTOML(4)>>8)&0x1ff;}
u32 c_now(void){return mode&&fready&&!(GB(0xbf78)&4)&&((CUSTOML(4)>>8)&0x1ff)<top-9u&&GL(0xb03a)==0x15d9a&&(bqidle||(raceok=race()));}
u32 c_late(void){return mode&&fready&&((CUSTOML(4)>>8)&0x1ff)<top-9u&&GL(0xb03a)==0x15d9a;}
/* The players are drawn from the top of the screen to the bottom, and so is the picture itself: if only the lowest are missing, it may
   go up at once, provided every blit still to come is over before the beam gets to its first line. Reckoned with 85 of the 227 slots in
   a line, a whole line lost for each blit and four to spare; one that might not make it, or goes elsewhere, and the picture waits */
static u32 race(void){Blit*q=bqget,*e=bqend;u32 c=0,s0=SKB+bbuf*SKSIZE,s1=RINK+(3+bbuf)*RPL;s32 l=((CUSTOML(4)>>8)&0x1ff)+4-(s32)top;
 for(q=q>blq?q-1:q;q<e;q++){u32 o=q->d-s0;s32 t;c+=(q->size>>16)*(u16)q->size*((q->con>>24&15)==9?2:4)+85;t=l+(c>>7)+(c>>8);
  if(o<SKSIZE){if(t*(s32)SROW>(s32)o)return 0;}else{o=q->d-s1;if(o>=RPL||(t+rcam)*RSTR>(s32)o)return 0;}}
 return 1;}
#ifdef CHKRACE
static u32 nlate,maxl,rs0,rs1,rn,rl0,nbad,rmin=999,bad[8];static s32 rc0;static Blit*re0,*rq0;     /* writes down, says nothing: talking takes ten lines */
void race_chk(Blit*q){s32 l,y;u32 o;if(!rs0)return;l=((CUSTOML(4)>>8)&0x1ff)-(s32)top;if(q<=rq0-1||q>re0){rs0=0;return;}q--;if(flipvb!=vblanks)l+=262;
 o=q->d-rs0;y=o<SKSIZE?(s32)(o/SROW):(s32)((q->d-rs1)/RSTR)-rc0;rn++;if(q+1==re0)rs0=0;
 if(l>=y){if(!nbad){bad[0]=l;bad[1]=y;bad[2]=q->size;bad[3]=q->con;bad[4]=rl0;bad[5]=re0-rq0;bad[6]=q-rq0;bad[7]=steps;}nbad++;}else if((u32)(y-l)<rmin)rmin=y-l;}
void race_say(void){static u32 sb;u32 i;if(rs0||st_race-sb<100)return;sb=st_race;str("RACES ");hex(st_race);hex(rn);hex(nbad);hex(rmin);hex(st_late);hex(pic);str("strobe ");hex(nlate);hex(maxl);if(nbad){str(" BADRACE ");for(i=0;i<8;i++)hex(bad[i]);}str("\n");}
#endif
u32 c_flip(void){u32 r;if(!mode||!fready)return 0;(void)CUSTOM(2);r=raceok;raceok=0;if(!r&&!bqidle)r=race();
 /* the copper needs three lines to set everything up and must be done four lines above the picture, where the sprites are
    set up: so look at the clock last of all */
 if(!mstart&&beam()>=top-9u){GB(0xbf78)|=1;st_late++;return 1;}
 if(!bqidle&&r){st_race++;
#ifdef CHKRACE
 asm volatile("move.w #0x2700,%%sr":::"cc");flipvb=vblanks;rq0=bqget;re0=bqend;rs1=RINK+(3+bbuf)*RPL;rc0=rcam;rl0=((CUSTOML(4)>>8)&0x1ff);rs0=bqidle?0:SKB+bbuf*SKSIZE;asm volatile("move.w #0x2200,%%sr":::"cc");
#endif
 }else if(!bqidle||CUSTOM(2)&0x4000){
#ifdef CHKRACE
 rs0=0;
#endif
 GB(0xbf78)|=1;st_late++;return 1;}fready=0;flipvb=vblanks;CUSTOML(0x80)=(u32)MAINL(bbuf);CUSTOM(0x88)=0;
#ifdef CHKRACE
 {u32 l=beam();if(!mstart&&l>top-7u)nlate++;if(!mstart&&l>maxl)maxl=l;}
#endif
 bbuf^=1;if(mstart){
#ifdef TRLOG
 str("SHOWN ");hex(steps);str("\n");
#endif
 mstart=0;CUSTOM(0x96)=0x81a0;CUSTOM(0x88)=0;paldirty=1;}return 1;}
static __attribute__((cold,noinline,section(".low2"))) void match_init(void){{u32 f;const u16*q=(const u16*)((ROM+0x5de7au)+*(u32*)(ROM+0x5de7eu));for(f=0;f<846;f++)sprok[f]=q[f+1]!=q[f]&&box_tab[f][2]-box_tab[f][0]<=64;}ptab_init();bqidle=1;u32 s;for(s=0;s<16;s++)slotidx[s]=(s&1)<<1|(s&2)<<2|(s&4)<<3|(s&8)<<4;rlt=(void*)(CACHE0+32);cbase=CACHE0+32+4096;cend=CACHE1;skf=(const u16*)((ROM+0x5de7au)+*(u32*)(ROM+0x5de7eu));skt=(const u32*)(ROM+0x5de84u);cflush();}
