/* Floppy version: NHL94.dat is packed (one LZ4 block) and unpacked while it is read. The 64 KB window goes out to the scattered pages whenever it is full. */
#define WIN 65536
#ifndef INB
#define INB 22528          /* two cylinders of a floppy */
#endif
struct unp{u8 win[WIN],in[INB];};
static struct unp*Z;static u32 zh,zpos,zout,zdot,zover;static u8*zp,*ze;
static void refill(void){s32 n=oscall(dos,-42,0,zh,(u32)Z->in,INB,0);zp=Z->in;if(n<=0){zover=1;*zp=0;n=1;}ze=zp+n;}
static inline u32 get(void){if(zp==ze)refill();return *zp++;}
static u32 flush(void){u32 o=0;                                   /* the window to the pages */
 while(o<zpos){u32 a=zout&4095,k=4096-a,i;u32*s=(u32*)(Z->win+o),*d;if(k>zpos-o)k=zpos-o;if(zout>=PAGES*4096)return 1;
  d=(u32*)(pg[zout>>12]+a);for(i=(k+3)>>2;i;i--)*d++=*s++;o+=k;zout+=k;}
 zpos=0;while(zdot<zout){zdot+=PAGES*4096/20;say(".");}return 0;}
static inline void copy(u8*d,const u8*s,u32 k){while(k>=4){*(u32*)d=*(const u32*)s;d+=4;s+=4;k-=4;}while(k){*d++=*s++;k--;}}
static u32 unpack(u32 h){u8*w=Z->win;zh=h;zpos=zout=zdot=zover=0;zp=ze=0;
 for(;;){u32 t=get(),n=t>>4,c,d,q;if(zover)return 1;
  if(n==15)do{c=get();n+=c;}while(c==255);
  while(n){u32 k;if(zp==ze)refill();if(zover)return 1;k=ze-zp;if(k>n)k=n;if(k>WIN-zpos)k=WIN-zpos;copy(w+zpos,zp,k);zp+=k;zpos+=k;n-=k;if(zpos==WIN&&flush())return 1;}
  if(zout+zpos>=PAGES*4096)break;
  d=get();d|=get()<<8;if(!d||d>zout+zpos)return 1;
  n=t&15;if(n==15)do{c=get();n+=c;}while(c==255);n+=4;q=(zpos-d)&(WIN-1);
  while(n){u32 k=WIN-(q>zpos?q:zpos);if(k>n)k=n;n-=k;
   if(d>=4)copy(w+zpos,w+q,k);else{u8*a=w+zpos,*b=w+q,*e=a+k;do*a++=*b++;while(a<e);}
   zpos+=k;q=(q+k)&(WIN-1);if(zpos==WIN&&flush())return 1;}}
 return flush()||zout!=PAGES*4096;}
