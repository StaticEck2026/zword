#include <stdint.h>
#include <math.h>
// SN76489 (Sega variant: 16-bit noise register, taps 0 and 3), averaged down from the chip clock/16
static int per[4],vol[4],cnt[4],out[4],lat;static unsigned lf;static double lp,hp,px;
void reset(void){for(int i=0;i<4;i++){per[i]=0;vol[i]=15;cnt[i]=0;out[i]=1;}lf=0x8000;lat=0;lp=hp=px=0;}
void wr(int v){if(v&0x80){lat=v>>4&7;int c=lat>>1;if(lat&1)vol[c]=v&15;else if(c==3){per[3]=v&7;lf=0x8000;}else per[c]=(per[c]&0x3f0)|(v&15);}
 else{int c=lat>>1;if(lat&1)vol[c]=v&15;else if(c==3){per[3]=v&7;lf=0x8000;}else per[c]=(per[c]&15)|(v&63)<<4;}}
void gen(int16_t*o,int n,double*phase,double clk,double rate){double step=clk/16/rate;static float V[16];if(V[0]==0)for(int i=0;i<16;i++)V[i]=i==15?0:pow(10,-0.1*i);
 for(int i=0;i<n;i++){*phase+=step;int k=(int)*phase;*phase-=k;double a=0;for(int j=0;j<k;j++){for(int c=0;c<3;c++){if(per[c]<2)out[c]=1;else if(--cnt[c]<=0){cnt[c]=per[c];out[c]^=1;}a+=(out[c]?1:-1)*V[vol[c]];}
   if(--cnt[3]<=0){int r=per[3]&3;cnt[3]=r==3?(per[2]?per[2]:1):16<<r;out[3]^=1;if(out[3]){int fb=per[3]&4?((lf^lf>>3)&1):(lf&1);lf=lf>>1|fb<<15;}}a+=((lf&1)?1:-1)*V[vol[3]];}
  if(k)a/=k;double y=a-px+0.9985*hp;px=a;hp=y;double v=y*6500;o[i]=v>32767?32767:v<-32768?-32768:v;}}
