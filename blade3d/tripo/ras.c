#include <math.h>
#include <string.h>
// every texel gets the triangle that covers its middle, and where in it
void ras(const float*uv,int nt,int N,int*id,float*b){ for(int i=0;i<N*N;i++)id[i]=-1;
 for(int t=0;t<nt;t++){ const float*p=uv+6*t; double x0=p[0]*N-.5,y0=p[1]*N-.5,x1=p[2]*N-.5,y1=p[3]*N-.5,x2=p[4]*N-.5,y2=p[5]*N-.5; double d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); if(fabs(d)<1e-9)continue;
  int a=floor(fmin(x0,fmin(x1,x2))),c=ceil(fmax(x0,fmax(x1,x2))),e=floor(fmin(y0,fmin(y1,y2))),f=ceil(fmax(y0,fmax(y1,y2))); if(a<0)a=0;if(e<0)e=0;if(c>N-1)c=N-1;if(f>N-1)f=N-1;
  for(int y=e;y<=f;y++)for(int x=a;x<=c;x++){ double u=((x-x0)*(y2-y0)-(x2-x0)*(y-y0))/d,v=((x1-x0)*(y-y0)-(x-x0)*(y1-y0))/d; double m=-.02; if(u<m||v<m||u+v>1-m)continue; int i=y*N+x; if(id[i]>=0&&(u<0||v<0||u+v>1))continue; id[i]=t;b[2*i]=u;b[2*i+1]=v; } } }
