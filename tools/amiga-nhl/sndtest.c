/* runs the Amiga player on the PC with a small model of Paula and writes a wav: sndtest id seconds out.wav [crowd] */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint8_t u8;typedef int8_t s8;typedef uint16_t u16;typedef int16_t s16;typedef uint32_t u32;typedef int32_t s32;typedef volatile u8 vu8;typedef volatile u16 vu16;
#define SNDTEST
static struct{u32 ptr;u16 len,per,vol;int on;u32 cp;u32 cl;double ph;}P[4];
static void w16(u32 r,u32 v){if(r==0x96){for(int i=0;i<4;i++)if(v&1<<i){if(v&0x8000){if(!P[i].on){P[i].on=1;P[i].cp=P[i].ptr;P[i].cl=P[i].len*2;P[i].ph=0;}}else P[i].on=0;}return;}
 int i=(r-0xa0)>>4;switch(r&15){case 4:P[i].len=v;break;case 6:P[i].per=v;break;case 8:P[i].vol=v;break;}}
static void w32(u32 r,u32 v){P[(r-0xa0)>>4].ptr=v;}
#define PW16 w16
#define PW32 w32
#define PWAIT()
#define PWAIT2()

#include <sys/mman.h>
#define NOISE 0x20100000u
#define SNDI 0x20200000u
#define SNDD 0x20300000u
#define SNDH 0x20000000u
#include "crowd.h"
#include "sound.c"
static void load(const char*f,u32 a){FILE*p=fopen(f,"rb");fread((void*)(uintptr_t)a,1,0x100000,p);fclose(p);}
int main(int c,char**v){int id=atoi(v[1]),n=atof(v[2])*59.9227,i,k,t;FILE*o=fopen(v[3],"wb");double pos=0,cc=0;short*b=malloc(400000000);long m=0;
 mmap((void*)0x20000000,0x400000,3,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED,-1,0);
 load("../out/snd_le.bin",SNDH);load("../out/snd_d.bin",SNDD);load("../out/snd_i.bin",SNDI);sound_setup(SNDH);if(c>4)crowdvol=atoi(v[4]);
 if(id==-2){for(id=0;id<123;id++){long ev=0;int mx=0;for(i=0;i<8;i++)trk[i].on=0;for(i=0;i<4;i++)voc[i].on=0;song_play(id);for(t=0;t<12000;t++){const u8*q=0;for(k=0;k<8;k++)if(trk[k].on)q=trk[k].p;tick();int d=0;for(k=0;k<8;k++)if(trk[k].on&&q)d=trk[k].p-q;if(d/4>mx)mx=d/4;for(k=0,i=0;i<8;i++)k+=trk[i].on;if(!k)break;}int v=0;for(i=0;i<4;i++)v+=voc[i].on;printf("%d:%d%s ev%d v%d  ",id,t,t==12000?"!!":"",mx,v);}printf("\n");return 0;}
 if(id>=0)song_play(id);int maxv=0;
 for(t=0;t<n;t++){tick();k=0;for(i=0;i<4;i++)k+=voc[i].on;if(k>maxv)maxv=k;
  for(pos+=44100/59.9227;pos>=1;pos--){double s=0;for(i=0;i<4;i++)if(P[i].on){double ad=0,st=3579545/44100./P[i].per;int q=0;double a=P[i].ph,e=a+st,w=0;
     /* average the held samples over the output step */
     while(w<st){double fr=1-P[i].ph,u=fr<st-w?fr:st-w;ad+=u*((s8*)(uintptr_t)P[i].cp)[0];w+=u;P[i].ph+=u;if(P[i].ph>=.999999999){P[i].ph=0;P[i].cp++;if(!--P[i].cl){P[i].cp=P[i].ptr;P[i].cl=P[i].len*2;}}}
     s+=ad/st*P[i].vol/64.;}
   b[m++]=s*(2771/127.);}}
 u32 h[11]={0x46464952,36+m*2,0x45564157,0x20746d66,16,0x10001,44100,88200,0x100002,0x61746164,m*2};fwrite(h,4,11,o);fwrite(b,2,m,o);fclose(o);printf("%d voices at most\n",maxv);return 0;}
