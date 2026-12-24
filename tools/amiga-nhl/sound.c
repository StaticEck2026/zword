/* Paula music player. The songs are lists of short events (delay, what, value, value); every note is one of the four Paula channels
   playing a sampled instrument: attack once, then the loop, with the level following a stored curve frame by frame. */
#ifndef SNDTEST
#define PW16(r,v) CUSTOM(r)=(v)
#define PW32(r,v) CUSTOML(r)=(v)
static void PWAIT(void){u32 n=5;while(n--){u16 l=CUSTOM(6)>>8;while(CUSTOM(6)>>8==l);}}   /* a stopped channel needs a moment */
static void PWAIT2(void){u32 n=2;while(n--){u16 l=CUSTOM(6)>>8;while(CUSTOM(6)>>8==l);}}
#endif
typedef struct{u8 prog,lo,hi,n;u32 per,off;u16 len,loop,cur,rel;}Zone;
typedef struct{u32 n;u16 pw[192];u8 tl[32],br[32];u32 song[123];Zone z[1];}SndHead;
typedef struct{u32 off,n;}Drum;
typedef struct{const u8*p;s16 wait;u8 id,on;u8 prog[8],vel[8];s16 bend[8];}Track;
typedef struct{u8 on,prio,tr,ch,note,prog,restart,drum;u16 t,rt;s16 dur;u16 gain,base,lvl;const Zone*z;const u8*cur,*rel;u32 smp,lsmp,per16;u16 len,llen,per,age,life;}Voc;
static SndHead*sh;static const Drum*drums;static const u8*curves,*songd;static Track trk[8];static Voc voc[4];static u16 vage;static u8 crowdon;
volatile u8 crowdvol;static u8 quiet;       /* quiet: no tune, no note; at most the crowd */
vu16 lastsnd;static u32 loopw[4];static u16 loopl[4];
static const u8 TL[16]={0x1a,0x18,0x16,0x14,0x12,0x10,14,12,10,8,6,4,3,2,1,0},frac8[8]={128,140,152,166,181,197,215,235};
static const u8 cvol[16]={0,CROWD(1),CROWD(2),CROWD(3),CROWD(4),CROWD(5),CROWD(6),CROWD(7),CROWD(8),CROWD(9),CROWD(10),CROWD(11),CROWD(12),CROWD(13),CROWD(14),CROWD(15)};
static u16 pitch(Voc*v){s32 p=(s32)trk[v->tr].bend[v->ch],k,o=0;u32 r;p=v->drum?0:(p*sh->br[v->prog])>>9;p+=((s32)v->note-(v->z?v->z->n:72))*16;
 k=p;while(k<0){k+=192;o++;}while(k>=192){k-=192;o--;}r=(v->per16*sh->pw[k])>>15;r=o>=0?r<<o:r>>-o;r=(r+8)>>4;return r<124?124:r>65535?65535:r;}
static void note_on(u32 t,u32 ch,u32 note,s32 dur){Track*T=&trk[t];u32 pr=T->prog[ch],i,best=9,bs=99999,prio=T->id<48?3:pr>=0x60?2:1;Voc*v;const Zone*z=0;
 if(pr>=0x60){if(pr>=0x6f||!drums[pr-0x60].n)return;}
 else{for(i=0,z=sh->z;i<sh->n;i++,z++)if(z->prog==pr&&note>=z->lo&&note<=z->hi)break;if(i==sh->n)return;}
 for(i=0;i<4;i++){u32 s;v=&voc[i];if(!v->on)s=(i==3&&crowdvol)?50:i;else if(v->prio==0)s=50;else if(v->dur<0&&v->prio<=prio)s=100+(255-(v->lvl&255));else if(v->prio<=prio)s=1000*v->prio+500-(u16)(vage-v->age>400?400:vage-v->age);else continue;
  if(v->on&&v->tr==t&&v->ch==ch&&v->note==note)s=10;if(s<bs){bs=s;best=i;}}
 if(best>3)return;v=&voc[best];v->on=1;v->prio=prio;v->tr=t;v->ch=ch;v->note=note;v->prog=pr;v->t=v->rt=0;v->dur=dur;v->age=++vage;v->restart=1;v->z=z;v->drum=pr>=0x60;
 if(z){s32 d=(s32)sh->tl[pr]-TL[(T->vel[ch]*127>>7)>>3];u32 g=frac8[d&7];d>>=3;v->gain=d>=0?g<<d:g>>-d;v->cur=curves+z->cur;v->rel=curves+z->rel;v->smp=SNDI+z->off;v->len=z->len;v->per16=z->per;
  if(z->loop!=0xffff){v->lsmp=v->smp+z->loop*2;v->llen=z->len-z->loop;}else v->llen=0;}
 else{u32 k=(T->vel[ch]*127>>7)>>2;if(k<3)k=3;v->gain=64*8/(39-k);v->smp=SNDD+drums[pr-0x60].off;v->len=drums[pr-0x60].n;v->per16=DRUMPER;v->llen=0;}
 v->per=pitch(v);v->life=v->llen?0xffff:(u32)dv((u32)v->len*2*v->per,59667)+1;}
static void tick(void){u32 i,j;u16 off=0,on=0;u8 q=1;
 if(quiet&&!crowdvol==!voc[3].on){if(crowdvol)PW16(0xd8,cvol[crowdvol&15]);return;}
 for(i=0;i<8;i++){Track*T=&trk[i];u32 guard=200;if(!T->on)continue;
  while(T->on&&T->wait<=0&&guard--){const u8*p=T->p;u32 c=p[1],ch=c&7;T->p=p+4;
   switch(c>>4){case 0:note_on(i,ch,p[2],p[3]);break;case 4:note_on(i,ch,p[2],p[3]*8);break;
    case 1:T->prog[ch]=p[2];break;case 3:T->vel[ch]=p[2];break;
    case 2:T->bend[ch]=(p[2]<<8|p[3])-0x2000;for(j=0;j<4;j++)if(voc[j].on&&voc[j].prio&&voc[j].tr==i&&voc[j].ch==ch)voc[j].per=pitch(&voc[j]);break;
    case 15:if(ch==0)T->on=0;else T->p=songd+sh->song[T->id]+((p[2]<<8|p[3])<<2);break;}
   if(T->on){if(c==0xf1){T->wait=1;}else T->wait+=T->p[0];}}
  if(T->on)q=0;T->wait--;}
 for(i=0;i<4;i++){Voc*v=&voc[i];u32 r=0xa0+i*16,l;
  if(!v->on||!v->prio){
   if(i==3&&crowdvol){if(!v->on){off|=8;on|=8;v->on=1;v->prio=0;PW32(r,NOISE);PW16(r+4,2048);loopw[3]=NOISE;loopl[3]=2048;PW16(r+6,768);}PW16(r+8,cvol[crowdvol&15]);}
   else if(v->on){v->on=0;PW16(r+8,0);off|=1<<i;}
   continue;}
  if(v->restart){v->restart=0;off|=1<<i;on|=1<<i;loopw[i]=v->llen?v->lsmp:NOISE+4096;loopl[i]=v->llen?v->llen:1;v->base=0;}
  if(v->drum){l=v->gain;if(v->dur>=0&&--v->dur<0)v->rt=0;if(v->t++>=v->life)l=v->on=0;}
  else{const u8*c=v->cur;u32 n=c[0];if(v->t<n)l=c[1+v->t++];else if(n>=150){v->t=n-59;l=c[1+v->t++];}else l=c[n];
   if(v->dur>=0){if(--v->dur<0){v->rt=0;v->base=l;}}
   if(v->dur<0){const u8*q=v->rel;if(v->rt<q[0])l=v->base*q[1+v->rt++]>>8;else l=v->rt++<q[0]+40&&q[q[0]]?dv((v->base*q[q[0]]>>8)*(q[0]+40-v->rt),40):0;if(!l)v->on=0;}
   if(!v->llen&&!v->life--)l=v->on=0;
   l=l*v->gain>>7;}
  if(l>64)l=64;v->lvl=l;
  if(on&1<<i){PW32(r,v->smp);PW16(r+4,v->len);}
  if(!v->on&&!l){PW16(r+8,0);off|=1<<i;on&=~(1<<i);continue;}
  q=0;PW16(r+6,v->per);PW16(r+8,l);}
 quiet=q;
 if(off)PW16(0x96,off);
 if(on){PWAIT();PW16(0x96,0x8000|on);PWAIT2();for(i=0;i<4;i++)if(on&1<<i){PW32(0xa0+i*16,loopw[i]);PW16(0xa4+i*16,loopl[i]);}}}
static void track_quiet(u32 t){u32 j;trk[t].on=0;for(j=0;j<4;j++)if(voc[j].on&&voc[j].prio&&voc[j].tr==t&&voc[j].dur>=0){voc[j].dur=0;}}
static void song_stop(void){u32 i;for(i=0;i<8;i++)if(trk[i].on&&trk[i].id>=48)track_quiet(i);}
static void sound_off(void){u32 i;for(i=0;i<8;i++)track_quiet(i);}
static void song_play(u32 id){u32 i,b=0;Track*T;u32 bo=0;if(!sh||id>0x7a)return;if(id>=0x30)song_stop();
 for(i=0;i<8;i++)if(!trk[i].on){b=i;goto got;}else if(trk[i].id<48)b=i;
got:quiet=0;T=&trk[b];T->on=0;T->id=id;T->p=songd+sh->song[id];T->wait=T->p[0];for(i=0;i<8;i++){T->prog[i]=11;T->vel[i]=127;T->bend[i]=0;}T->on=1;(void)bo;}
static void sound_setup(u32 head){u32 i,r=0x1234567;vu8*n=(vu8*)NOISE;sh=(SndHead*)head;drums=(const Drum*)&sh->z[sh->n];{const u32*c=(const u32*)(drums+15);curves=(const u8*)(c+1);songd=curves+*c;}
 for(i=0;i<4096;i++){r^=r<<13;r^=r>>17;r^=r<<5;n[i]=r&0x100?32:-32;}n[4096]=n[4097]=0;}
#ifndef SNDTEST
void c_sndtick(Regs*r){(void)r;pads();GB(0xd180)=0;
#ifdef STATS
 {extern u32 sndt,sndm,sndc[4];u32 t=now(),k=0,i;tick();t=(now()-t)&0xffff;sndt+=t;if(t>sndm)sndm=t;for(i=0;i<8;i++)if(trk[i].on)k++;sndc[0]=k;}
#else
 tick();
#endif
 }
void c_sndstop(Regs*r){(void)r;sound_off();}
void c_tunestop(Regs*r){(void)r;song_stop();}
void c_sndplay(Regs*r){lastsnd=r->d[0];song_play((u16)r->d[0]);}
void c_quiet(Regs*r){(void)r;crowdvol=0;}
void c_crowd(void){crowdvol=GB(0xb044);}
void audio_irq(void){CUSTOM(0x9c)=0x780;CUSTOM(0x9c)=0x780;}
static void sound_move(void){u32*d=(u32*)SNDBASE,*s=(u32*)0x100000,n=SNDLEN/4;while(n--)*d++=*s++;}
static void sound_init(void){sound_setup(SNDH);CUSTOM(0x9e)=0x00ff;CIAA(0)|=2;}
static void audio_start(void){}
#endif
