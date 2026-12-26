/* stands in for Android's Java side: loads libasterix.so and plays, comparing with the desktop version's picture */
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
static uint32_t dots[256*192];static int16_t snd[8192];static int count,want;static const char*out;static double loud,worst;static struct timespec t0;
static void*cls(void*e,void*o){return (void*)1;}
static void*mid(void*e,void*c,const char*n,const char*s){return !strcmp(n,"show")&&!strcmp(s,"(I)I")?(void*)2:0;}
static uint8_t chk(void*e){return 0;}
static void*addr(void*e,void*b){return b;}
static int32_t show(void*e,void*o,void*m,const uint64_t*v){int n=(int)v[0];if(n!=(int)NS)printf("samples %d\n",n);for(int i=0;i<n;i++)loud+=abs(snd[i]);
 {static struct timespec p;struct timespec q;clock_gettime(CLOCK_MONOTONIC,&q);if(count>5){double m=(q.tv_sec-p.tv_sec)*1e3+(q.tv_nsec-p.tv_nsec)/1e6;if(m>worst)worst=m;}p=q;}
 if(++count==want){printf("slowest picture %.2f ms of 20.12; ",worst);struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);FILE*f=fopen(out,"wb");fprintf(f,"P6 256 192 255\n");for(int i=0;i<256*192;i++){uint8_t c[3]={dots[i],dots[i]>>8,dots[i]>>16};fwrite(c,1,3,f);}fclose(f);
  printf("%d-bit: %d pictures, %.2f ms each, mean loudness %.0f\n",(int)sizeof(void*)*8,count,((t.tv_sec-t0.tv_sec)*1e3+(t.tv_nsec-t0.tv_nsec)/1e6)/count,loud/count/NS);fflush(stdout);_exit(0);}
 return NS<<16|(count%60<3?16:0);}
void _exit(int);
int main(int c,char**v){void*h=dlopen(v[1],RTLD_NOW);if(!h){puts(dlerror());return 1;}want=atoi(v[2]);out=v[3];static void*tab[235];tab[31]=cls;tab[33]=mid;tab[51]=show;tab[230]=addr;tab[228]=chk;void*env=tab;void**e=(void**)&env;
 void(*play)(void*,void*,void*,void*,int,int,int,uint8_t)=dlsym(h,"Java_asterix_game_Game_play");clock_gettime(CLOCK_MONOTONIC,&t0);play(e,(void*)3,dots,snd,8192,48000,7,0);return 2;}
