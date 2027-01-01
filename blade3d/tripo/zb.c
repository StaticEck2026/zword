// triangles (x,y right/down in pixels, z towards the eye) into a picture of which triangle is seen and where in it
#include <math.h>
void zb(const float*v,int n,int w,int h,int*id,float*ba,float*zz){for(int i=0;i<w*h;i++){id[i]=-1;zz[i]=-1e9;}
 for(int t=0;t<n;t++){const float*a=v+t*9,*b=a+3,*c=a+6;float d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(fabsf(d)<1e-9)continue;
  int x0=floorf(fminf(a[0],fminf(b[0],c[0]))),x1=ceilf(fmaxf(a[0],fmaxf(b[0],c[0]))),y0=floorf(fminf(a[1],fminf(b[1],c[1]))),y1=ceilf(fmaxf(a[1],fmaxf(b[1],c[1])));
  if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=w)x1=w-1;if(y1>=h)y1=h-1;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f-a[0],py=y+.5f-a[1];float u=(px*(c[1]-a[1])-py*(c[0]-a[0]))/d,s=(py*(b[0]-a[0])-px*(b[1]-a[1]))/d;if(u<0||s<0||u+s>1)continue;float z=a[2]+u*(b[2]-a[2])+s*(c[2]-a[2]);int i=y*w+x;if(z>zz[i]){zz[i]=z;id[i]=t;ba[2*i]=u;ba[2*i+1]=s;}}}}
