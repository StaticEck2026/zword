/* run rom script outdir : script lines "frame cmd args" ; cmds: b<port> hex | shot name | dump name | w32 addr val | w16 | end | every n name addr len */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <dlfcn.h>
#include "m64p_types.h"
#include "m64p_frontend.h"
#include "m64p_config.h"
#include "m64p_common.h"
#include "m64p_debugger.h"
#include "m64p_plugin.h"
static void*C;static ptr_CoreDoCommand cmd;static ptr_DebugMemGetPointer mem;static volatile unsigned*btn;static unsigned char*rd;static const char*od;
typedef struct{int f;char c[16];char a[80];unsigned x,y;}Ev;static Ev ev[20000];static int ne,pe;static struct{int n;FILE*f;unsigned a,l;int s,e;}L[16];static int nl;
static void dbg(void*c,int l,const char*m){if(l<=2)fprintf(stderr,"[%s] %s\n",(char*)c,m);}
static void dump(const char*n){char p[300];snprintf(p,300,"%s/%s.bin",od,n);FILE*f=fopen(p,"wb");unsigned*q=(unsigned*)rd;for(int i=0;i<0x100000;i++){unsigned v=__builtin_bswap32(q[i]);fwrite(&v,4,1,f);}fclose(f);}
static void frame(unsigned n){
 if(!rd)rd=mem(M64P_DBG_PTR_RDRAM);
 for(;pe<ne&&ev[pe].f<=(int)n;pe++){Ev*e=ev+pe;
  if(e->c[0]=='b')btn[e->c[1]-'0']=strtoul(e->a,0,16);
  else if(!strcmp(e->c,"shot")){cmd(M64CMD_TAKE_NEXT_SCREENSHOT,0,0);}
  else if(!strcmp(e->c,"dump"))dump(e->a);
  else if(!strcmp(e->c,"w32")){unsigned a,v;sscanf(e->a,"%x,%x",&a,&v);*(unsigned*)(rd+(a&0x7fffff))=v;}
  else if(!strcmp(e->c,"w16")){unsigned a,v;sscanf(e->a,"%x,%x",&a,&v);*(unsigned short*)(rd+((a&0x7fffff)^2))=v;}
  else if(!strcmp(e->c,"w8")){unsigned a,v;sscanf(e->a,"%x,%x",&a,&v);rd[(a&0x7fffff)^3]=v;}
  else if(!strcmp(e->c,"log")){char nm[40];unsigned a,l,q;sscanf(e->a,"%39[^,],%x,%x,%d",nm,&a,&l,&q);char p[300];snprintf(p,300,"%s/%s.log",od,nm);L[nl].f=fopen(p,"wb");L[nl].a=a&0x7fffff;L[nl].l=l;L[nl].n=1;L[nl].e=n+q;nl++;}
  else if(!strcmp(e->c,"end"))cmd(M64CMD_STOP,0,0);}
 for(int i=0;i<nl;i++)if(L[i].f&&(int)n<=L[i].e){for(unsigned k=0;k<L[i].l;k+=4){unsigned v=__builtin_bswap32(*(unsigned*)(rd+L[i].a+k));fwrite(&v,4,1,L[i].f);}if((int)n==L[i].e){fclose(L[i].f);L[i].f=0;}}}
int main(int c,char**v){od=v[3];FILE*s=fopen(v[2],"r");char ln[200];while(fgets(ln,200,s)){Ev*e=ev+ne;e->a[0]=0;if(sscanf(ln,"%d %15s %79s",&e->f,e->c,e->a)>=2)ne++;}
 C=dlopen("libmupen64plus.so.2",RTLD_NOW|RTLD_GLOBAL);if(!C){puts(dlerror());return 1;}
 ptr_CoreStartup st=dlsym(C,"CoreStartup");cmd=dlsym(C,"CoreDoCommand");mem=dlsym(C,"DebugMemGetPointer");ptr_CoreAttachPlugin at=dlsym(C,"CoreAttachPlugin");
 ptr_ConfigOpenSection co=dlsym(C,"ConfigOpenSection");ptr_ConfigSetParameter cs=dlsym(C,"ConfigSetParameter");
 int e=st(0x020001,od,"/usr/share/games/mupen64plus",(void*)"core",dbg,0,0);if(e){printf("start %d\n",e);return 1;}
 m64p_handle h;co("Core",&h);int z=0,o=1,em=atoi(getenv("EM")?getenv("EM"):"2");cs(h,"OnScreenDisplay",M64TYPE_BOOL,&z);char dd[300];snprintf(dd,300,"mkdir -p %s/wcw_",od);system(dd);cs(h,"R4300Emulator",M64TYPE_INT,&em);cs(h,"ScreenshotPath",M64TYPE_STRING,od);cs(h,"DisableExtraMem",M64TYPE_BOOL,&z);
 co("Video-General",&h);int W=640,H=480;cs(h,"ScreenWidth",M64TYPE_INT,&W);cs(h,"ScreenHeight",M64TYPE_INT,&H);cs(h,"VerticalSync",M64TYPE_BOOL,&z);
 FILE*f=fopen(v[1],"rb");fseek(f,0,2);long n=ftell(f);rewind(f);void*b=malloc(n);fread(b,1,n,f);fclose(f);
 if((e=cmd(M64CMD_ROM_OPEN,n,b))){printf("open %d\n",e);return 1;}
 const char*P[4]={getenv("GFX")?getenv("GFX"):"/usr/lib/x86_64-linux-gnu/mupen64plus/mupen64plus-video-glide64mk2.so",0,"INP","/usr/lib/x86_64-linux-gnu/mupen64plus/mupen64plus-rsp-hle.so"};P[2]=getenv("INP");m64p_plugin_type T[4]={M64PLUGIN_GFX,M64PLUGIN_AUDIO,M64PLUGIN_INPUT,M64PLUGIN_RSP};
 void*D[4];for(int i=0;i<4;i++){D[i]=0;if(P[i]){D[i]=dlopen(P[i],RTLD_NOW);if(!D[i]){puts(dlerror());return 1;}ptr_PluginStartup ps=dlsym(D[i],"PluginStartup");ps(C,(void*)"plug",dbg);}}
 btn=dlsym(D[2],"g_btn");for(int i=0;i<4;i++)if((e=at(T[i],D[i])))printf("attach %d %d\n",i,e);
 int lim=0;cmd(M64CMD_CORE_STATE_SET,M64CORE_SPEED_LIMITER,&lim);cmd(M64CMD_SET_FRAME_CALLBACK,0,(void*)frame);
 e=cmd(M64CMD_EXECUTE,0,0);printf("done %d\n",e);return 0;}
