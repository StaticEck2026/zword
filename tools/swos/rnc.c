/* RNC ProPack, methods 1 and 2: unpacks a file and checks both checksums */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8;typedef unsigned u32;
static u8*s,*e,*d,*dst;static u32 bits,nb;static u32 olen;
static u32 crc(const u8*p,u32 n){static u32 t[256];u32 i,j,c;if(!t[1])for(i=0;i<256;i++){c=i;for(j=0;j<8;j++)c=c&1?c>>1^0xa001:c>>1;t[i]=c;}for(c=0;n--;)c=c>>8^t[(c^*p++)&255];return c;}
static void die(const char*m){fprintf(stderr,"%s\n",m);exit(1);}
static u8 by(void){if(s>=e+4)die("ran past the end");return s<e?*s++:(s++,0);}
static void put(u8 v){if(d-dst>=olen)die("output too long");*d++=v;}
static void copy(u32 o,u32 n){if(o>d-dst||!o)die("bad distance");while(n--)put(d[-(long)o]);}
/* method 1: little-endian 16-bit words, lowest bit first; the word after the bit buffer is where raw bytes come from */
static unsigned long long bb;static int bc;
static void fill1(void){while(bc<=16){u32 w=(s<e?s[0]:0)|(s+1<e?s[1]:0)<<8;/* peek only */ bb|=(unsigned long long)w<<bc;bc+=16;s+=2;}}
typedef struct{u32 n;u32 code[32];u8 len[32];}Tab;
static u32 b0;static int n0;                      /* classic form: 16 valid bits + look-ahead word */
static void init1(void){b0=s[0]|s[1]<<8;s+=2;n0=16;b0|=((s<e?s[0]:0)|(s+1<e?s[1]:0)<<8)<<16;}
static u32 get1(int n){u32 v=b0&((1u<<n)-1);
  if(n0<n){b0>>=n0;n-=n0;s+=2;{u32 w=(s<e?s[0]:0)|(s+1<e?s[1]:0)<<8;b0=(b0&0xffff)|w<<16;}n0=16;}
  b0>>=n;n0-=n;return v;}
static void fix1(void){u32 w=((s<e?s[0]:0)|(s+1<e?s[1]:0)<<8|(s+2<e?s[2]:0)<<16);b0&=(1u<<n0)-1;b0|=w<<n0;}
static u32 rev(u32 v,int n){u32 r=0;while(n--){r=r<<1|(v&1);v>>=1;}return r;}
static void tab(Tab*t){u32 i,l,c=0;t->n=get1(5);for(i=0;i<t->n;i++)t->len[i]=get1(4);for(l=1;l<=16;l++){for(i=0;i<t->n;i++)if(t->len[i]==l)t->code[i]=rev(c++,l);c<<=1;}}
static u32 val(Tab*t){u32 i;for(i=0;i<t->n;i++)if(t->len[i]&&(b0&((1u<<t->len[i])-1))==t->code[i]){get1(t->len[i]);if(i<2)return i;return get1(i-1)|1u<<(i-1);}die("bad code");return 0;}
static void un1(void){Tab r,o,l;init1();get1(2);while(d-dst<olen){u32 n;tab(&r);tab(&o);tab(&l);n=get1(16);
  while(n--){u32 k=val(&r);if(k){while(k--){if(s>=e)die("ran out");put(*s++);}fix1();}if(n){u32 a=val(&o)+1,b=val(&l)+2;copy(a,b);}}}}
/* method 2: bytes, highest bit first */
static u32 bit(void){u32 r;if(!nb){bits=by();nb=8;}r=bits>>7&1;bits<<=1;nb--;return r;}
static u32 dist(void){u32 v=0;if(bit()){v=bit();if(bit()){v=v<<1|4|bit();if(!bit())v=v<<1|bit();}else if(!v)v=bit()+2;}return (v<<8|by())+1;}
static void un2(void){bit();bit();for(;;){if(!bit()){put(by());continue;}
  if(!bit()){u32 n=4+bit();if(bit()){n=(n-1)<<1|bit();if(n==9){n=0;n=bit();n=n<<1|bit();n=n<<1|bit();n=n<<1|bit();n=(n+3)*4;while(n--)put(by());continue;}}copy(dist(),n);continue;}
  if(!bit()){copy(by()+1,2);continue;}
  if(!bit()){copy(dist(),3);continue;}
  {u32 n=by();if(n){copy(dist(),n+8);continue;}}
  if(!bit())break;}}
int main(int c,char**v){static u8 in[1<<21];FILE*f=fopen(v[1],"rb");u32 n=fread(in,1,sizeof in,f),pl;fclose(f);
  if(memcmp(in,"RNC",3)||in[3]<1||in[3]>2){f=fopen(v[2],"wb");fwrite(in,1,n,f);printf("%s: not packed, %u\n",v[1],n);return 0;}
  olen=in[4]<<24|in[5]<<16|in[6]<<8|in[7];pl=in[8]<<24|in[9]<<16|in[10]<<8|in[11];s=in+18;e=s+pl;if(crc(s,pl)!=(in[14]<<8|in[15]))die("packed checksum wrong");
  dst=d=malloc(olen+16);if(in[3]==1)un1();else un2();
  if(d-dst!=olen||crc(dst,olen)!=(in[12]<<8|in[13])){fprintf(stderr,"%s: UNPACKED CHECKSUM WRONG %ld of %u\n",v[1],(long)(d-dst),olen);return 1;}
  f=fopen(v[2],"wb");fwrite(dst,1,olen,f);fclose(f);printf("%s: method %d, %u -> %u ok\n",v[1],in[3],n,olen);return 0;}
