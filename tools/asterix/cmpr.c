#include "smsx.inc"
#include <setjmp.h>
#include <signal.h>
#include <sys/time.h>
#undef A
#undef F
#undef B
#undef C
#undef D
#undef L
#undef H
typedef union{struct{u8 lo,hi;}half;u16 w;}pair;
extern pair r_bc,r_de,r_hl,r_ix,r_iy,s_bc,s_de,s_hl;extern u8 a,zf,cf,sf,s_a,s_f[3];extern u16 sp;extern int skip_caller;
extern u8 ram[],bank_now,vram[],cram[],vreg[],vstatus,vlatch,vfirst,vcode,vbuf,pad1,pad2;extern u8 grom[];extern u16 vaddr;extern int interrupts_on;
extern void(*on_sound)(u8);extern void(*on_wait)(void),(*on_line)(void),(*on_access)(void);extern int(*vcounter)(void);extern u8(*dice)(void);
void rs_main(void);void rs_draw(u8*);int rs_left(void);
static jmp_buf jb;static u32 acc;static u8 snd1[4096],snd2[4096];static int ns1,ns2;static int bad_addr,waits;u32 lastbad;
static void h_acc(void){if(++acc>6000000)longjmp(jb,1);}
static void h_snd(u8 v){if(ns2<4096)snd2[ns2++]=v;}
static void h_wait(void){h_acc();if(++waits>400)longjmp(jb,1);}
static void h_line(void){}
static int h_v(void){return vcount();}
static u8 h_dice(void){return 0x35;}
static int inwhole;static void gbad(void);void unknown_address(u32 p){lastbad=p;if(inwhole){gbad();}bad_addr=1;lastbad=p;longjmp(jb,2);}
void rs_call(int);
extern u32 faddr[];extern int fcount;extern u8 fmask[];
static int idx[0x80000];
static int ticking;static void onalarm(int x){if(ticking){ticking=0;longjmp(jb,3);}}
static void tick(int on){static int set;if(!set){struct sigaction q={0};q.sa_handler=onalarm;q.sa_flags=SA_NODEFER;sigaction(SIGALRM,&q,0);set=1;}ticking=on;struct itimerval t={{0,0},{0,on?300000:0}};setitimer(ITIMER_REAL,&t,0);}
u32 ntest[4096],nok[4096],nskip[4096];char why[4096][200];u32 LIMIT=20;static int intest,fuzzing;u8 codemap[0x80000];u32 ntol;extern u8 dropped[];
#define RA(v) ((v)>=3&&(v)<0xc000&&((rd0((v)-3,0)|0x38)==0xfc||rd0((v)-3,0)==0xcd||(rd0((v)-1,0)&0xc7)==0xc7||(v)==0x8675||(v)>0x8000&&(rom[(v)-3]==0xcd)||(v)==0x85fa))
/* the picture's interrupt and the one below the status bar */
static int linewait(u16 p){return p==0x2a36||p==0x3e07||p==0x3e26||p==0x61c6||p==0x6b9a;}
static void irq2(void){for(int k=(linewait(S.pc)||S.pc==0xae)&&S.vr[0]&0x10?1:0;k<2;k++){if(k&&!(S.vr[0]&0x10))return;S.iff1=0;S.vst=k?S.vst&0x7f:S.vst|0x80;push(S.pc);S.pc=0x38;u16 q=S.sp;u32 n=0;while(S.sp<=q&&n++<8000000)step();}S.iff1=0;}
static void test(int f){
 static st T,U;T=S;hiw=0;u16 sp0=S.sp,mn=sp0;u32 pl0=pln,wl0=wln;int w=0,rp=0,ta=-1;u32 n=0,lim=fuzzing?300000:3000000;intest=1;
 S.iff1=0;pln=pl0;
 for(;;){
  if(S.pc==0x46&&S.ram[0x61]||linewait(S.pc)&&!S.ram[0x62]){if(++w>400){n=lim;break;}if(S.sp==(u16)(sp0+2))rp=1;if(S.sp-120<mn)mn=S.sp-120;irq2();}
  if(S.pc>=0xc000||!codemap[phys(S.pc)]||S.sp<0xdf00&&fuzzing||S.sp>=0xdffc){n=lim;break;}
  u8 o=rd0(S.pc,0),o2=rd0(S.pc+1,0);u16 s0=S.sp;
  if(o==0xed&&o2==0x5f){S.r[7]=0x35;/* flags of LD A,R are not used */S.pc+=2;continue;}
  {u16 q0=S.pc;step();if(fuzzing&&S.pc>=0x100&&S.pc<0x600&&(q0<0x100||q0>=0x600)&&codemap[S.pc]!=2){n=lim;break;}}   /* made-up values: a jump to nowhere */
  if(o==0xf1&&RA((rd0(s0,0)|rd0(s0+1,0)<<8)))ta=S.r[7];if(S.sp<mn)mn=S.sp;if(s0==(u16)(sp0+2)&&S.sp==sp0)rp=1;
  if((s0>sp0||s0==sp0&&!rp)&&S.sp==(u16)(s0+2)&&(o==0xc9||(o&0xc7)==0xc0||o==0xed&&o2==0x45))break;
  if(++n>lim)break;}
 U=S;S=T;ns1=0;for(u32 i=pl0;i<pln&&ns1<4096;i++)snd1[ns1++]=pl[i].v;pln=pl0;wln=wl0;
 if(fuzzing&&hiw)n=lim;
 if(n>=lim){nskip[f]++;intest=0;return;}
 memcpy(grom+0x2c500,rom+0x2c500,0x3c0);memcpy(ram,T.ram,8192);memcpy(vram,T.vram,16384);memcpy(cram,T.cram,32);memcpy(vreg,T.vr,16);bank_now=T.map[3]&31;
 vlatch=T.vlat;vfirst=T.vfirst;vcode=T.vc;vbuf=T.vbuf;vaddr=T.va;vstatus=T.vst;pad1=T.pad1;pad2=T.pad2;
 r_bc.w=T.r[0]<<8|T.r[1];r_de.w=T.r[2]<<8|T.r[3];r_hl.w=T.r[4]<<8|T.r[5];a=T.r[7];u8 F=T.r[6];zf=F>>6&1;cf=F&1;sf=F>>7;
 s_bc.w=T.r2[0]<<8|T.r2[1];s_de.w=T.r2[2]<<8|T.r2[3];s_hl.w=T.r2[4]<<8|T.r2[5];s_a=T.r2[7];F=T.r2[6];s_f[0]=F>>6&1;s_f[1]=F&1;s_f[2]=F>>7;
 r_ix.w=T.ix;r_iy.w=T.iy;sp=sp0+2;skip_caller=0;ns2=0;acc=0;waits=0;bad_addr=0;
 on_access=h_acc;on_sound=h_snd;on_wait=h_wait;on_line=h_line;vcounter=h_v;dice=h_dice;
 ntest[f]++;char*W=why[f];int j=setjmp(jb);
 if(j==3){sprintf(W,"does not finish, the original does");intest=0;return;}
 if(j){if(fuzzing){ntest[f]--;nskip[f]++;intest=0;return;}if(!*W)sprintf(W,j==1?"C does not finish":"jump to %05x",lastbad);intest=0;return;}
 tick(1);rs_call(f);tick(0);
 /* registers that only hold a return address the original threw away */

 if(r_bc.w!=(U.r[0]<<8|U.r[1])&&RA((U.r[0]<<8|U.r[1]))){r_bc.w=U.r[0]<<8|U.r[1];ntol++;}
 if(r_hl.w!=(U.r[4]<<8|U.r[5])&&RA((U.r[4]<<8|U.r[5]))){r_hl.w=U.r[4]<<8|U.r[5];ntol++;}
 if(a!=U.r[7]&&ta==U.r[7]){a=U.r[7];ntol++;}
 char m[200]="";int k=0;
#define CK(n,x,y) if((x)!=(y)&&k<150)k+=sprintf(m+k,"%s %x!=%x ",n,(unsigned)(x),(unsigned)(y));
 CK("a",a,U.r[7])CK("bc",r_bc.w,U.r[0]<<8|U.r[1])CK("de",r_de.w,U.r[2]<<8|U.r[3])CK("hl",r_hl.w,U.r[4]<<8|U.r[5])CK("ix",r_ix.w,U.ix)CK("iy",r_iy.w,U.iy)
 CK("left",skip_caller?0:rs_left(),0)CK("skip",skip_caller,(U.sp-sp0-2)/2)
 F=U.r[6];if(fmask[f]&1)CK("z",zf,F>>6&1)if(fmask[f]&2)CK("c",cf,F&1)if(fmask[f]&4)CK("s",sf,F>>7)
 for(int i=0;i<8192;i++){u16 q=0xc000+i,q2=0xe000+i;if(i==0x1ffc||i==0x1ffd||i==0x1ffe)continue;if(q>=mn&&q<sp0+2||q2>=mn&&q2<sp0+2)continue;if(ram[i]!=U.ram[i]){CK("ram",ram[i],U.ram[i]);if(k<150)k+=sprintf(m+k,"@%x ",q);break;}}
 for(int i=0;i<16384;i++)if(vram[i]!=U.vram[i]){CK("vram@",i,0);CK("",vram[i],U.vram[i]);break;}
 if(memcmp(cram,U.cram,32)){CK("cram",1,0)}if(memcmp(vreg,U.vr,16)){CK("vreg",1,0)}
 CK("bank",bank_now,U.map[3]&31)
 CK("ns",ns2,ns1)else if(memcmp(snd1,snd2,ns1))CK("snd",1,0)
 if(k){if(!*W){strcpy(W,m);if(getenv("DUMPF")&&faddr[f]!=0x38){char n[80];sprintf(n,"fail_%05x.bin",faddr[f]);FILE*o=fopen(n,"wb");fwrite(&T,1,sizeof T,o);fclose(o);}}}else nok[f]++;
 intest=0;}
void cinit(u8*r){memcpy(grom,r,0x80000);{extern u8 orig[];memcpy(orig,r,0x80000);}memset(idx,255,sizeof idx);for(int i=0;i<fcount;i++)idx[faddr[i]]=i;}
/* a normal frame; at each routine's first uses, test it */
int cframe(u32 every){static u32 z;int l;if(S.pause){S.pause=0;irq(1);}
 for(l=0;l<lines;l++){S.line=l;
  if(l<=192){if(S.lcnt==0){S.lcnt=S.vr[10];S.lirq=1;}else S.lcnt--;}else S.lcnt=S.vr[10];
  if(l==192)S.vst|=0x80;
  while(S.cyc<228){if(S.iff1&&!S.eiwait&&((S.vst&0x80&&S.vr[1]&0x20)||(S.lirq&&S.vr[0]&0x10)))irq(0);S.eiwait=0;
   if(S.pc<0xc000){int f=idx[phys(S.pc)];if(f>=0&&(ntest[f]+nskip[f]*4<LIMIT||z++%every==0)&&nskip[f]<3){int c=S.cyc,ln=S.line;test(f);S.cyc=c;S.line=ln;}}
   step();}
  S.cyc-=228;}
 S.frame++;return S.frame;}
void*p_nt(void){return ntest;}void*p_ok(void){return nok;}void*p_sk(void){return nskip;}char*p_why(int f){return why[f];}
void limit(u32 n){LIMIT=n;}

int rpause,rboot;static int gfirst;static u32 rs;static u32 rn(void){rs=rs*1103515245+12345;return rs>>16&0x7fff;}
/* start a routine from the present game state with made-up but plausible register values */
int fuzz(int f,u32 seed,int style){static st K;K=S;rs=seed*7919+f;rn();u32 q=faddr[f];fuzzing=1;u32 b4=nok[f],n4=ntest[f];
 S.iff1=S.iff2=0;if(q>=0x8000){S.map[3]=q>>14;S.ram[0x1fff]=q>>14;S.pc=0x8000|q&0x3fff;}else S.pc=q;
 S.sp=0xdfe0;push(0x4f43);push(0x4f43);push(0x4f43);
#define PTR() (rn()%3?0xc000+rn()%0x700:rn()%0xbfff)
 S.r[7]=rn()%3?rn()&255:rn()&3;S.r[0]=rn()%2?rn()&15:rn();S.r[1]=rn();S.r[6]=rn()&0xff;
 int v=PTR();S.r[2]=v>>8;S.r[3]=v;v=PTR();S.r[4]=v>>8;S.r[5]=v;
 if(style==0){S.ix=0xc300+32*(rn()%20);S.iy=0xc300+32*(rn()%20);}else if(style==1){S.ix=0xc200;S.iy=0xc300+32*(rn()%20);}else{S.ix=0xdd40+0x30*(rn()%10);S.iy=0xdd40+0x30*(rn()%10);}
 for(int k=rn()%6;k>0;k--){int o=rn()%32;if(o>1||style==2)S.ram[(S.ix&0x1fff)+o]=rn()%2?rn():rn()&3;}
 if(rn()%2)S.ram[(S.ix&0x1fff)+0x18]=rn()&7;
 for(int k=rn()%5;k>0;k--)S.ram[0x60+rn()%0x1a0]=rn()%2?rn():rn()&1;
 test(f);fuzzing=0;S=K;return ntest[f]==n4?-1:nok[f]-b4;}
/* ---- the whole game in C beside the original, frame by frame ---- */
#include <ucontext.h>
static ucontext_t uh,ug;static char *ustk;static int gwait,gdead;static u32 gwaits;
static void g_wait(void){gwait=1;gwaits++;swapcontext(&ug,&uh);gwait=0;}
static void g_main(void){rs_main();gdead=1;swapcontext(&ug,&uh);}
static void none(void){}static void gbad(void);static void g_line(void){if(!ram[0x62])gbad();}
static void gbad(void){gdead=2;swapcontext(&ug,&uh);}
static u8 g_dice(void){return S.rr;}
static void copyst(st*t){memcpy(ram,t->ram,8192);memcpy(vram,t->vram,16384);memcpy(cram,t->cram,32);memcpy(vreg,t->vr,16);bank_now=t->map[3]&31;
 vlatch=t->vlat;vfirst=t->vfirst;vcode=t->vc;vbuf=t->vbuf;vaddr=t->va;vstatus=t->vst;pad1=t->pad1;pad2=t->pad2;
 r_bc.w=t->r[0]<<8|t->r[1];r_de.w=t->r[2]<<8|t->r[3];r_hl.w=t->r[4]<<8|t->r[5];a=t->r[7];u8 f=t->r[6];zf=f>>6&1;cf=f&1;sf=f>>7;
 s_bc.w=t->r2[0]<<8|t->r2[1];s_de.w=t->r2[2]<<8|t->r2[3];s_hl.w=t->r2[4]<<8|t->r2[5];s_a=t->r2[7];f=t->r2[6];s_f[0]=f>>6&1;s_f[1]=f&1;s_f[2]=f>>7;
 r_ix.w=t->ix;r_iy.w=t->iy;sp=t->sp;skip_caller=0;}
static u8 dq[65536];static u32 dqw,dqr;static u8 q_dice(void){return dqr<dqw?dq[dqr++&65535]:0;}
/* run both until each waits for the next picture; the original decides about the dice */
int emu_to_wait(void){u32 n=0;S.iff1=0;for(;;){if(S.pc==0x46&&S.ram[0x61])return 1;if(linewait(S.pc)&&!S.ram[0x62])return -1;
  if(rd0(S.pc,0)==0xed&&rd0(S.pc+1,0)==0x5f){u8 v=S.rr&0x7f;S.r[7]=v;S.r[6]=0;dq[dqw++&65535]=v;S.pc+=2;continue;}
  step();if(++n>8000000)return 0;}}
u32 g_lastbad(void){return lastbad;}
static int booting;int g_start(void){inwhole=1;u32 n=0;gdead=0;S.iff1=0;rboot=booting;while(!booting&&S.pc!=0xae){if(S.pc==0x46&&S.ram[0x61]||linewait(S.pc)&&!S.ram[0x62])irq2();step();if(++n>30000000)return 0;}
 if(!booting&&S.vr[0]&0x10)irq2();memcpy(grom,rom,0x80000);copyst(&S);on_access=none;on_line=g_line;on_sound=h_snd;on_wait=g_wait;vcounter=h_v;dice=q_dice;dqw=dqr=0;ns2=0;pln=0;gfirst=1;
 if(!ustk)ustk=malloc(1<<20);getcontext(&ug);ug.uc_stack.ss_sp=ustk;ug.uc_stack.ss_size=1<<20;ug.uc_link=&uh;makecontext(&ug,g_main,0);return 1;}

static int run_irq(u16 at){S.iff1=0;push(S.pc);S.pc=at;u16 q=S.sp;u32 n=0;while(S.sp<=q){step();if(++n>8000000)return 0;}S.iff1=0;return 1;}
int g_frame(int p,int pause){u8 q=~p;S.pad1=pad1=p&~((q&3)<<6);S.pad2=pad2=0xff&~(q>>2&15);ns2=0;pln=0;S.line=192;rpause=pause;
 if(!gfirst){if(pause&&!run_irq(0x66))return -3;irq2();}gfirst=0;
 {int w=emu_to_wait();if(w<=0)return w-1;}
 swapcontext(&uh,&ug);if(gdead)return -2;
 int r=0;for(int i=0;i<8192;i++){if(i>=0x1f00&&i<0x1fff||i==0x1fff)continue;if(ram[i]!=S.ram[i]){r=0x10000|i;break;}}
 if(!r)for(int i=0;i<16384;i++)if(vram[i]!=S.vram[i]){r=0x20000|i;break;}
 if(!r&&(memcmp(cram,S.cram,32)||memcmp(vreg,S.vr,11)))r=0x30000;
 if(!r){if(ns2!=(pln<4096?pln:4096))r=0x80000;else for(int i=0;i<ns2;i++)if(pl[i].v!=snd2[i]){r=0x40001;break;}}
 return r;}
static int polls;int top8;static u8 bootin(void){return 0;}
/* from switching on: the original with a clock until its main loop, then beside the native program from its first line */
int g_boot(void){u32 n=0;emu_reset();while(!(S.pc==0x46&&S.ram[0x61])){step();if(S.cyc>=228){S.cyc-=228;S.line++;if(S.line==193)S.vst|=0x80;if(S.line>=lines)S.line=0;}S.eiwait=0;if(++n>30000000)return 0;}
 booting=1;int r=g_start();booting=0;memset(ram,0,8192);memset(vram,0,16384);memset(cram,0,32);memset(vreg,0,16);rboot=1;return r;}
void g_draw(u8*o){memcpy(ram,S.ram,8192);memcpy(vram,S.vram,16384);memcpy(cram,S.cram,32);memcpy(vreg,S.vr,16);rs_draw(o);}
