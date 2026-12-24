/* Text and picture screens. The game asks for pictures, frames and lines of text; they are kept as rows of 8x8 cells in
   three layers and drawn straight into the bitmap, only where something changed. */
#define LA 0
#define LB 1
#define LW 2
extern volatile u32 vblanks;static volatile u8 tgo;static u32 scrchg;                /* when screen data last changed */
static u8 tblank[2048],dirty[28][40];static volatile u16 ndirty;static u16 posadr;
static u32 c2p[256];static u8 rev[256];u32 rep4[256];
static s16 lhs[2],lvs[2];static u8 lwin,lwide;
typedef struct{s16 x,y;u8 w,h;u16 t;}Spr;static Spr spl[80],spd[80];static volatile u16 nsp;static u16 nspd;static volatile u8 spnew;
static void tables(void){u32 i,k;for(i=0;i<256;i++){u32 v=0,r=0;for(k=0;k<8;k++)if(i>>k&1)r|=0x80>>k;rev[i]=r;rep4[i]=i*0x1010101;
  for(k=0;k<4;k++){if(i>>(4+k)&1)v|=2<<(24-8*k);if(i>>k&1)v|=1<<(24-8*k);}c2p[i]=v;}}
static u32 toplanar(const u8*s){return c2p[s[0]]<<6|c2p[s[1]]<<4|c2p[s[2]]<<2|c2p[s[3]];}
static void ch_layer(u32 l,u32 x,u32 y){             /* a cell changed: which part of the screen shows it? */
 s32 px,py;u32 i,j;
 if(l==LW){if(y<lwin&&x<40){dirty[y][x]=1;ndirty++;}return;}
 px=(s32)((x<<3)+lhs[l]);py=(s32)((y<<3)-lvs[l])&255;px&=(8<<GW(0xb006+l*4))-1;
 for(j=0;j<2;j++)for(i=0;i<2;i++){u32 a=((px+i*7)&((8<<GW(0xb006+l*4))-1))>>3,b=((py+j*7)&255)>>3;if(a<40&&b<28){dirty[b][a]=1;ndirty++;}}}
static void blits_end(void);static void hud_cell(u32 i);static void hud_all(void);static void tile_all(void);static volatile u8 tshown;static u16 rinkok;static volatile u8 gflush;
static void cell_write(u32 adr,u32 v){scrchg=vblanks;u32 l;
 for(l=0;l<3;l++){u32 sh=GW(0xb006+l*4),o=adr-GW(0xb004+l*4);if(o<(64u<<sh)){o>>=1;
#ifdef CHKCOP
   if(l*4096+o>=10240&&l!=2){str("CELL OUT ");hex(l);hex(sh);hex(adr);hex(v);hex(steps);str("\n");}
#endif
   if(l==2&&o>=2048)return;
   if(LMAP[l*4096+o]!=v){LMAP[l*4096+o]=v;if(l==LA)hud_cell(o);if(!mode)ch_layer(l,o&((1<<sh)-1),o>>sh);}return;}}}
void putcell(u32 v){cell_write(posadr,v);posadr+=2;}
void c_setpos(Regs*r){u32 l=0xb004+GS(0xb02e);posadr=GW(l)+(((GW(0xb02a)<<GW(l+2))+GW(0xb028))<<1);r->a[0]=(u32)mbox;}
void c_setadr(Regs*r){u32 a=r->d[0]&0xffff;posadr=a;r->a[0]=(u32)mbox;
 if(a==GW(0xb002)){nsp=0;spnew=1;}
 else if(a==GW(0xb000))r->a[0]=(u32)hscr;else if(a==GW(0xb000)+2)r->a[0]=(u32)(hscr+1);}
void c_cell3(Regs*r){(void)r;}
static void setsprites(const u16*s,u32 n){u32 i,k=0;Spr*p=spl;for(i=0;i<80&&i*4+3<n;i++){const u16*e=s+i*4;
  if(e[0]==0&&e[3]==0)break;p->y=(e[0]&0x3ff)-128;p->x=(e[3]&0x1ff)-128;p->w=(e[1]>>10&3)+1;p->h=(e[1]>>8&3)+1;p->t=e[2];p++;k++;if(!(e[1]&0x7f))break;}
 nsp=k;spnew=1;}
static void tile_changed(u32 t){u32 v=0,i;u32*p=TILES+t*8;for(i=0;i<8;i++)v|=p[i];tblank[t]=!v;}
static u32 tchg0=4096,tchg1,fanlo,fanhi;static volatile u8 fan_hit;
static void upload(const u8*s,u32 words,u32 d){scrchg=vblanks;u32 n;if(words>16)gflush=1;      /* pictures arrive as rows of 4-bit pixels */
 if(d<GW(0xb000)+4&&d>=GW(0xb000)&&words<=4)return;
 if(d>=GW(0xb002)&&d<GW(0xb002)+640u){setsprites((const u16*)s,words);return;}
 {u32 l;for(l=0;l<3;l++)if(d-GW(0xb004+l*4)<(64u<<GW(0xb006+l*4))){const u16*w=(const u16*)s;while(words--){cell_write(d,*w++);d+=2;}return;}}
 if(d-GW(0xb000)<0x380&&GW(0xb000)>=0x4000)return;      /* line shifts of the title screen */
 n=words>>1;
 if(d<fanhi&&d+words*2>fanlo)fan_hit=1;                   /* pictures of the spectators */
#ifdef CHKCOP
 if(d+words*2>0x10000){str("UPLOAD OUT ");hex(d);hex(words);hex((u32)s);hex(steps);str("\n");}
#endif
 {u32*p=TILES+(d>>2),t=d>>5,e=(d+words*2+31)>>5;
  if((u32)s>=(ROM+0x5de84u)&&(u32)s<(ROM+0x9e6a4u)){const u32*q=(const u32*)s;while(n--)*p++=*q++;}
  else while(n--){*p++=toplanar(s);s+=4;}
  if(e>2048)e=2048;if(t<tchg0)tchg0=t;if(e>tchg1)tchg1=e;for(;t<e;t++)tile_changed(t);}}
void c_dma(Regs*r){upload((const u8*)r->a[0],r->d[0]&0xffff,r->d[1]&0xffff);}
void c_remap(Regs*r){const u8*s=(const u8*)r->a[0],*m=(const u8*)r->a[1];u32 n=(r->d[0]&0xffff)>>1,d=r->d[1]&0xffff;u32*p=TILES+(d>>2),t=d>>5,e=(d+n*4+31)>>5;
 static u8 lut[256];u32 i;for(i=0;i<16;i++){u32 v=m[i>>1];v=i&1?v&15:v>>4;lut[i]=v;}for(i=255;i<256;i--)lut[i]=lut[i>>4]<<4|lut[i&15];

#ifdef CHKCOP
 if(d+n*4>0x10000){str("REMAP OUT ");hex(d);hex(n);str("\n");}
#endif
 while(n--){u8 b[4];b[0]=lut[s[0]];b[1]=lut[s[1]];b[2]=lut[s[2]];b[3]=lut[s[3]];*p++=toplanar(b);s+=4;}
 if(e>2048)e=2048;if(t<tchg0)tchg0=t;if(e>tchg1)tchg1=e;for(;t<e;t++)tile_changed(t);}
void c_vcopy(Regs*r){u32 n=r->d[0]&0xffff,d=r->d[1]&0xffff,s=r->d[2]&0xffff,l;            /* copies inside picture memory */
 for(l=0;l<2;l++){u32 o=s-GW(0xb004+l*4);if(o<(64u<<GW(0xb006+l*4))){for(n=(n+1)>>1;n--;s+=2,d+=2)cell_write(d,LMAP[l*4096+((s-GW(0xb004+l*4))>>1)]);return;}}

#ifdef CHKCOP
 if(d+n>0x10000){str("VCOPY OUT ");hex(d);hex(s);hex(n);str("\n");}
#endif
 {u32*p=TILES+(d>>2),*q=TILES+(s>>2),t=d>>5,e=(d+n+31)>>5;for(n>>=2;n--;)*p++=*q++;for(;t<e;t++)tile_changed(t);}}
void c_fill(Regs*r){u32 n=r->d[0]&0xffff,d=r->d[1]&0xffff;while(n--){cell_write(d,r->d[2]&0xffff);d+=2;}}
void c_clear(Regs*r){u32 i;(void)r;blits_end();
#ifdef TRLOG
 str("CLEAR ");hex(steps);hex(mode);hex(*(u32*)(r+1));str("\n");
#endif
 mode=0;tshown=0;tgo=0;rinkok=0;for(i=0;i<2*4096+2048;i++)LMAP[i]=0;for(i=0;i<0x4000;i++)TILES[i]=0;for(i=0;i<2048;i++)tblank[i]=1;
 nsp=0;spnew=1;hscr[0]=hscr[1]=0;vscrA[0]=vscrB[0]=0;winbox[2]=0x9200;tile_all();hud_all();
 mode=0;tshown=0;rinkok=0;}      /* again: a picture may have been started from the frame interrupt meanwhile */
static u32 posof(void){u32 l=0xb004+GS(0xb02e);return GW(l)+(((GW(0xb02a)<<GW(l+2))+GW(0xb028))<<1);}
void c_drawmap(Regs*r){u8*p=(u8*)r->a[0];u8*d=(u8*)0x3d28;u16*m=(u16*)r->a[1];u32 k=r->d[5]&0xffff,i,w=r->d[2]&0xffff,h=r->d[3]&0xffff,mw=m[0],at=GW(0xb02c)&0xf800,y0=GW(0xb02a);
 for(;k;k>>=1,p+=32,d+=32)if(k&1)for(i=0;i<32;i++)d[i]=p[i];
 {u16*s=m+2+(r->d[1]&0xffff)*mw+(r->d[0]&0xffff);
 while(h--){u32 a=posof();for(i=0;i<w;i++,a+=2)cell_write(a,((s[i]+r->d[4])^at)&0xffff);GW(0xb02a)++;s+=mw;}}
 GW(0xb02a)=y0;}
void c_rect(Regs*r){u32 w=r->d[0]&0xffff,h=r->d[1]&0xffff,i;while(h--){u32 a=posof();for(i=0;i<w;i++,a+=2)cell_write(a,r->d[2]&0xffff);GW(0xb02a)=(GW(0xb02a)+1)&31;}}
void c_box(Regs*r){u32 w=r->d[0]&0xffff,h=r->d[1]&0xffff,i,j,b=(GW(0xb02c)+GW(0xb01e))&0xffff;u16*m=(u16*)((ROM+0x55b7eu) +*(u32*)(ROM+0x55b82u))+2;
 for(j=0;j<h;j++){u16*t=m+(j==0?0:j==h-1?6:3);u32 a=posof();for(i=0;i<w;i++,a+=2)cell_write(a,(t[i==0?0:i==w-1?2:1]+b)&0xffff);GW(0xb02a)++;}}
/* a layer moved: only cells that show something of it, before or after, have to be drawn again */
static void layer_dirty(u32 l){u32 sh=GW(0xb006+l*4),i,n=32u<<sh,m=(1<<sh)-1;const u16*p=LMAP+l*4096;for(i=0;i<n;i++)if(!tblank[p[i]&0x7ff])ch_layer(l,i&m,i>>sh);}
/* ---- drawing. Cells under a moving picture are put together out of sight and copied over in one go */
#define TOFF (TBM+TSTR*224)              /* room for ten rows of cells */
static u32 tbase=TBM;static s32 tcy0=0,tcy1=224;
static void tile_all(void){u32 i;u32*d=(u32*)dirty;for(i=0;i<280;i++)d[i]=0x1010101;ndirty=1;}
static void tile_init(void){u32 i;for(i=0;i<2048;i++)tblank[i]=1;winbox[2]=0x9200;tile_all();}
/* eight rows of one layer at a pixel position: lo = four planes, hi = palette bits, priority, solid pixels */
static inline u32 solid(u32 v){v|=v>>16;v|=v>>8;return v&255;}
static u32 tile8(u32 c,u32*lo,u32*hi){u32 t=c&0x7ff,i,k;const u32*q;s32 st=1;if(tblank[t])return 0;q=TILES+t*8;if(c&0x1000){q+=7;st=-1;}
 k=(c&0x2000?0xff000000:0)|(c&0x4000?0xff0000:0)|(c&0x8000?0xff00:0);
 if(c&0x800)for(i=0;i<8;i++,q+=st){u32 v=*q;if(v)v=rev[v>>24]<<24|rev[v>>16&255]<<16|rev[v>>8&255]<<8|rev[v&255];lo[i]=v;hi[i]=v;}
 else for(i=0;i<8;i++,q+=st)lo[i]=hi[i]=*q;
 for(i=0;i<8;i++){u32 h=hi[i];if(!h)continue;h|=h>>16;h|=h>>8;h&=255;hi[i]=rep4[h]&(k|255);}
 return 1;}
static u32 cellrow(u32 l,s32 x,s32 y,u32*lo,u32*hi){u32 sh=GW(0xb006+l*4),wm=(1<<sh)-1,fx=x&7,cx=x>>3,i;u16*M=LMAP+l*4096;
 if(!((x|y)&7))return tile8(M[(((y&255)>>3)<<sh)+(cx&wm)],lo,hi);
 for(i=0;i<8;i++,y++){u32 yy=y&255,c=M[((yy>>3)<<sh)+(cx&wm)],v=0,h=0,t=c&0x7ff;
  if(!tblank[t]){v=TILES[t*8+((c&0x1000)?7-(yy&7):yy&7)];if(c&0x800)v=rev[v>>24]<<24|rev[v>>16&255]<<16|rev[v>>8&255]<<8|rev[v&255];h=solid(v);h|=(c&0x2000?h<<24:0)|(c&0x4000?h<<16:0)|(c&0x8000?h<<8:0);}
  if(fx){u32 c2=M[((yy>>3)<<sh)+((cx+1)&wm)],v2=0,h2=0;t=c2&0x7ff;
   if(!tblank[t]){v2=TILES[t*8+((c2&0x1000)?7-(yy&7):yy&7)];if(c2&0x800)v2=rev[v2>>24]<<24|rev[v2>>16&255]<<16|rev[v2>>8&255]<<8|rev[v2&255];h2=solid(v2);h2|=(c2&0x2000?h2<<24:0)|(c2&0x4000?h2<<16:0)|(c2&0x8000?h2<<8:0);}
   {u32 ml=(0xff<<fx&255)*0x1010101,mr=~ml;v=((v<<fx)&ml)|((v2>>(8-fx))&mr);h=((h<<fx)&ml)|((h2>>(8-fx))&mr);}}
  lo[i]=v;hi[i]=h;}return 1;}
static void cell_draw(u32 cx,u32 cy){u32 al[8],ah[8],bl[8],bh[8],i,A,B,x=cx*8,y=cy*8;u8*d=(u8*)tbase+(y-tcy0)*TSTR+cx+(lwide?0:4);
 if(cy<lwin)A=tile8(LMAP[2*4096+(cy<<GW(0xb00e))+cx],al,ah);else A=cellrow(LA,(s32)x-lhs[0],(s32)y+lvs[0],al,ah);
 B=cellrow(LB,(s32)x-lhs[1],(s32)y+lvs[1],bl,bh);
 if(!A||!B){u32*pl=A?al:bl,*ph=A?ah:bh;if(!A&&!B){for(i=0;i<8;i++,d+=TSTR){d[0]=d[40]=d[80]=d[120]=d[160]=d[200]=d[240]=0;}return;}
  for(i=0;i<8;i++,d+=TSTR){u32 v=pl[i],h=ph[i];d[120]=v;v>>=8;d[80]=v;v>>=8;d[40]=v;v>>=8;d[0]=v;h>>=8;d[240]=h;h>>=8;d[200]=h;h>>=8;d[160]=h;}return;}
 for(i=0;i<8;i++,d+=TSTR){u32 a=ah[i]&255,s,v,h;
  if(a==0xff&&!(bh[i]&0xff00)){v=al[i];h=ah[i];}
  else{s=a&~((bh[i]>>8)&~(ah[i]>>8))&255;s=rep4[s];v=(al[i]&s)|(bl[i]&~s);h=(ah[i]&s)|(bh[i]&~s);}
  d[0]=v>>24;d[40]=v>>16;d[80]=v>>8;d[120]=v;d[160]=h>>24;d[200]=h>>16;d[240]=h>>8;}}
static void spr_draw(Spr*s){u32 i,j,r;s32 xo=lwide?0:32,wid=lwide?320:256;
 for(i=0;i<s->w;i++)for(j=0;j<s->h;j++){u32 t=(s->t+(s->t&0x800?s->w-1-i:i)*s->h+(s->t&0x1000?s->h-1-j:j))&0x7ff;s32 x=s->x+(s32)i*8,y=s->y+(s32)j*8;
  if(x<=-8||x>=wid||y+8<=tcy0||y>=tcy1||tblank[t])continue;
  for(r=0;r<8;r++,y++){u32 v,m,sh,p,c=s->t;u16 mk;u8*d;s32 px=x+xo;if(y<tcy0||y>=tcy1)continue;
   v=TILES[t*8+(c&0x1000?7-r:r)];if(!v)continue;if(c&0x800)v=rev[v>>24]<<24|rev[v>>16&255]<<16|rev[v>>8&255]<<8|rev[v&255];
   m=solid(v);sh=8-(px&7);mk=m<<sh;
   if(x<0)mk&=0xffff>>((-x)&7)>>0&(x<0?0xffff>>((8-((-x)&7))&7):0xffff);
   d=(u8*)tbase+(y-tcy0)*TSTR+(px>>3);if(px<0)continue;
   {u16 pr=((u16)d[240]<<8)|d[241];if(!(c&0x8000))mk&=~pr;}
   if(!mk)continue;
   for(p=0;p<6;p++,d+=40){u16 b=p<4?(u16)((v>>(24-8*p)&255)<<sh):(c&(p==4?0x2000:0x4000))?0xffff:0;u16 o=((u16)d[0]<<8)|d[1];o=(o&~mk)|(b&mk);d[0]=o>>8;d[1]=o;}}}}
static u8 rowspr[28];
static void spr_cells(Spr*s,u32 all){s32 x0=s->x>>3,x1=(s->x+s->w*8-1)>>3,y0=s->y>>3,y1=(s->y+s->h*8-1)>>3,x,y,w=lwide?40:32;
 if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=w)x1=w-1;if(y1>27)y1=27;x0&=~1;x1|=1;for(y=y0;y<=y1;y++)for(x=x0;x<=x1;x+=2)if(all||dirty[y][x]||dirty[y][x+1]){dirty[y][x]=dirty[y][x+1]=2;rowspr[y]=1;}}
static void spr_rows(u32 w){u32 y,x,i,y1;
 for(y=0;y<28;y=y1){y1=y+1;if(!rowspr[y])continue;while(y1<28&&y1<y+10&&rowspr[y1])y1++;
  tbase=TOFF;tcy0=y*8;tcy1=y1*8;
  {u32 r;for(r=y;r<y1;r++)for(x=0;x<w;x++)if(dirty[r][x]==2)cell_draw(x,r);
   for(i=nspd;i--;)spr_draw(spd+i);
   bwait();CUSTOML(0x40)=0x9f00000;CUSTOML(0x44)=0xffffffff;
   for(r=y;r<y1;r++){rowspr[r]=0;for(x=0;x<w;x++)if(dirty[r][x]==2){u32 n=x,o;while(x<w&&dirty[r][x]==2)dirty[r][x++]=0;o=n+(lwide?0:4);n=x-n;
     bwait();CUSTOML(0x50)=TOFF+(r-y)*8*TSTR+o;CUSTOML(0x54)=TBM+r*8*TSTR+o;CUSTOM(0x64)=CUSTOM(0x66)=40-n;CUSTOM(0x58)=56<<6|n>>1;}}
   bwait();}}
 tbase=TBM;tcy0=0;tcy1=224;}

static u16 tcop=0;
static void tile_copper(void){u16*c=(u16*)(COPB+2*COPSZ);u32 i,x0=lwide?0x81:0xa1,x1=lwide?0xc1:0xa1;
#define MV(r,v) (*c++=(r),*c++=(v))
 MV(0x1fc,0xf);MV(0x100,0x6201);MV(0x102,0);MV(0x104,0x224);MV(0x8e,top<<8|x0);MV(0x90,((top+224)&255)<<8|x1);MV(0x1e4,0x2000|((top+224)>>8)<<8);MV(0x92,0x38);MV(0x94,0xb8);MV(0x108,TSTR-40);MV(0x10a,TSTR-40);
 for(i=0;i<8;i++){MV(0x120+i*4,(HUDS+8*HUDSZ)>>16);MV(0x122+i*4,(u16)(HUDS+8*HUDSZ));}
 for(i=0;i<6;i++){u32 q=TBM+i*40;MV(0xe0+i*4,q>>16);MV(0xe2+i*4,(u16)q);}
 *c++=0xffff;*c++=0xfffe;(void)tcop;}
static u8 palblack=1;
static void tile_palette(void){u32 i,v=0;for(i=0;i<64;i++)v|=curpal[i];palblack=!v;for(i=0;i<64;i++){if(!(i&31))CUSTOM(0x106)=(i>>5)<<13|0xc20;CUSTOM(0x180+(i&31)*2)=amicol(curpal[i]);}}
static u32 tile_pending(void){if(!tshown||ndirty||spnew||hscr[0]!=(u16)lhs[0]||hscr[1]!=(u16)lhs[1]||vscrA[0]!=(u16)lvs[0]||vscrB[0]!=(u16)lvs[1]||(winbox[2]&31)!=lwin||(!(GB(0xbf78)&2))!=lwide)return 1;return tchg1!=0;}
static u8 tuse[2048];
void tile_render(void){u32 x,y,w,i;blits_end();
 if((!(GB(0xbf78)&2))!=lwide||!tshown){lwide=!(GB(0xbf78)&2);tile_all();for(i=0;i<TSTR*224/4;i++)((u32*)TBM)[i]=0;tile_copper();}
 if((winbox[2]&31)!=lwin){lwin=winbox[2]&31;tile_all();}
 for(i=0;i<2;i++){s16 h=hscr[i]&0x3ff,v=i?vscrB[0]:vscrA[0];if(h&0x200)h|=0xfc00;hscr[i]=h;if(h!=lhs[i]||v!=lvs[i]){layer_dirty(i);lhs[i]=h;lvs[i]=v;layer_dirty(i);}}
 w=lwide?40:32;
 if(tchg1){u32 a=tchg0,b=tchg1,l;tchg0=4096;tchg1=0;              /* pictures replaced under cells already on screen */
  for(l=0;l<3;l++){u32 sh=GW(0xb006+l*4);u16*m=LMAP+l*4096;for(i=0;i<(32u<<sh);i++){u32 t=m[i];if((t&0x7ff)-a<b-a&&t)ch_layer(l,i&((1<<sh)-1),i>>sh);}}}
 if(spnew||nspd){u32 n;Spr t[80];for(i=0;i<nspd;i++)spr_cells(spd+i,1);spnew=0;n=nsp;for(i=0;i<n;i++)spd[i]=spl[i];nspd=n;for(i=0;i<n;i++)spr_cells(spd+i,1);(void)t;}
 ndirty=0;for(i=0;i<nspd;i++)spr_cells(spd+i,0);
 for(y=0;y<28;y++){u8*d=dirty[y];for(x=0;x<w;x++)if(!(x&3)&&!*(u32*)(d+x))x+=3;else if(d[x]==1){d[x]=0;cell_draw(x,y);}}
 spr_rows(w);
 (void)tuse;
 if(!mode&&!tshown){tgo=1;tshown=1;paldirty=1;}                      /* the frame interrupt switches the picture on */}
