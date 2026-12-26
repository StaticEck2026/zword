#include <stdint.h>
typedef uint8_t u8;typedef uint16_t u16;typedef uint32_t u32;typedef union{struct{u8 lo,hi;}half;u16 w;}pair;
pair r_bc,r_de,r_hl,r_ix,r_iy,s_bc,s_de,s_hl;u8 a,zf,cf,sf,pf,s_a,s_f[3];u16 sp;int skip_caller;
u8 ram[0x2000],grom[0x80000],orig[0x80000],bank_now=2,vram[0x4000],cram[32],vreg[16],vstatus,vlatch,vfirst,vcode,vbuf;u16 vaddr;u8 pad1=0xff,pad2=0xff;int interrupts_on;
void(*on_sound)(u8);void(*on_wait)(void),(*on_line)(void),(*on_access)(void);int(*vcounter)(void);u8(*dice)(void);
