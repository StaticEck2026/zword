#include <stdint.h>
/* returns bytes of input used, or -1 */
int unlz(const uint8_t*s,int n,uint8_t*o,int cap){
 uint32_t sz=(uint32_t)s[0]<<24|s[1]<<16|s[2]<<8|s[3];int p=4;uint32_t f=0;int t=0;if((int)sz>cap||(int)sz<0)return -1;
 while(t<(int)sz){f>>=1;if(!(f&0x100)){if(p>=n)return -2;f=s[p++]|0xff00;}
  if(f&1){if(p>=n)return -2;o[t++]=s[p++];}
  else{if(p+1>=n)return -2;int a=s[p],b=s[p+1];p+=2;int v=((a|(b&0xf0)<<4)+0x12)&0xfff,l=(b&15)+3;v-=t&0xfff;if(v>=0)v-=0x1000;
   while(l--){if(t<cap+32)o[t]=t+v<0?0:o[t+v];t++;}}}
 return p;}
