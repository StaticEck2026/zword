#include <stdint.h>
#include <math.h>
#include <string.h>
#include <stdlib.h>
/* tri: 3 verts of x,y,z,u,v,r,g,b (screen px, z bigger=nearer) + tex index ; tex: w,h(pow2), flags, offset in atlas */
typedef struct{int w,h,ms,mt,off;}Tex;
void ras(int n,const float*V,const int*ti,const Tex*T,const uint8_t*A,int W,int H,uint8_t*out,float*zb){
 for(int i=0;i<n;i++){const float*a=V+i*24,*b=a+8,*c=a+16;
  float ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(fabsf(ar)<1e-6)continue;
  int x0=floorf(fminf(a[0],fminf(b[0],c[0]))),x1=ceilf(fmaxf(a[0],fmaxf(b[0],c[0]))),y0=floorf(fminf(a[1],fminf(b[1],c[1]))),y1=ceilf(fmaxf(a[1],fmaxf(b[1],c[1])));
  if(x0<0)x0=0;if(y0<0)y0=0;if(x1>W)x1=W;if(y1>H)y1=H;const Tex*t=ti[i]>=0?T+ti[i]:0;float ia=1/ar;
  for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){float px=x+.5f,py=y+.5f;
   float w0=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))*ia,w1=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))*ia,w2=1-w0-w1;
   if(w0<-1e-5||w1<-1e-5||w2<-1e-5)continue;float z=w0*a[2]+w1*b[2]+w2*c[2];if(z<=zb[y*W+x])continue;
   float C[3];for(int k=0;k<3;k++)C[k]=w0*a[5+k]+w1*b[5+k]+w2*c[5+k];
   if(t){int u=floorf(w0*a[3]+w1*b[3]+w2*c[3]),v=floorf(w0*a[4]+w1*b[4]+w2*c[4]);
    if(t->ms&2)u=u<0?0:u>=t->w?t->w-1:u;else{if((t->ms&1)&&(u&t->w))u=~u;u&=t->w-1;}
    if(t->mt&2)v=v<0?0:v>=t->h?t->h-1:v;else{if((t->mt&1)&&(v&t->h))v=~v;v&=t->h-1;}
    const uint8_t*p=A+t->off+4*(v*t->w+u);if(p[3]<128)continue;for(int k=0;k<3;k++)C[k]*=p[k];}
   else for(int k=0;k<3;k++)C[k]*=255;
   uint8_t*o=out+4*(y*W+x);for(int k=0;k<3;k++)o[k]=C[k]<0?0:C[k]>255?255:C[k];o[3]=255;zb[y*W+x]=z;}}}
