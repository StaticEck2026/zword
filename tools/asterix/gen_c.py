import sys,os
from z2c import *
out=sys.argv[1];os.makedirs(out,exist_ok=True)
SEC=[(0,0x4000,"bank_00_main.c","starting up, game states, title and story scenes, world map, levels, player and ground"),(0x4000,0x8000,"bank_01_game.c","blocks, objects, doors, collisions, scenes between rounds"),(0x8000,0xc000,"bank_02_sound.c","music and sound effects"),(0x24000,0x28000,"bank_09_enemies_2.c","enemies and objects of the later worlds"),(0x2c000,0x30000,"bank_11_player.c","how Asterix and Obelix move"),(0x38000,0x3c000,"bank_14_figures.c","helper for digits"),(0x3c000,0x40000,"bank_15_enemies_1.c","enemies, bosses and other objects")]
H='''/* Asterix (Sega Master System, 1991): the game code as C.
   Registers of the original processor are plain variables, memory is M(address). */
#ifndef ASTERIX_H
#define ASTERIX_H
#include <stdint.h>
typedef uint8_t u8; typedef int8_t s8; typedef uint16_t u16; typedef uint32_t u32;
typedef union { struct { u8 lo, hi; } half; u16 w; } pair;
extern pair r_bc, r_de, r_hl, r_ix, r_iy;
extern u8 a, zf, cf, sf, pf;      /* accumulator; last result was zero / had a carry / was negative / overflowed (16 bit only) */
extern u16 sp;
extern int skip_caller;           /* >0: the routine that called this one has to stop as well */
#define bc r_bc.w
#define b  r_bc.half.hi
#define c  r_bc.half.lo
#define de r_de.w
#define d  r_de.half.hi
#define e  r_de.half.lo
#define hl r_hl.w
#define h  r_hl.half.hi
#define l  r_hl.half.lo
#define ix r_ix.w
#define iy r_iy.w
u8 *mem(u16 address);
#define M(address) (*mem((u16)(address)))     /* one byte */
u16 R(u16 address);                           /* two bytes, read */
void W(u16 address, u16 value);               /* two bytes, write */
void select_bank(u8 n);                       /* which 16 KB of the cartridge is seen at 0x8000 */
void out(u8 port, u8 value); u8 in(u8 port); void interrupts(int on);
void push(u16 v); u16 pop(void); void push_af(void); void pop_af(void);
void swap_de_hl(void); void swap_af(void); void swap_registers(void);
void copy_byte(void); void copy_byte_down(void); void copy_bytes(void); void copy_bytes_down(void);
u8 add_carry(u8 x, u8 y); u8 sub_carry(u8 x, u8 y); u16 add_carry16(u16 x, u16 y); u16 sub_carry16(u16 x, u16 y);
u8 add_decimal(u8 x, u8 y, u8 carry); u8 sub_decimal(u8 x, u8 y, u8 carry);
u8 rotate_left_carry(u8 x); u8 rotate_right_carry(u8 x); void rotate_digits_left(void);
void send_bytes(int n);                        /* n bytes from (hl) to port c, counted down in b */
void call_address(u16 address);
u8 refresh_counter(void);                     /* a number that is always different: the game's dice */
void wait_for_interrupt(void);                /* the screen has been drawn once more */
void wait_for_line(void);                     /* the status bar at the top has been drawn */
void swap_hl_with_stack(void); void rotate_digits_right(void);
'''
txt={}
callers=collections.defaultdict(set)
for p in I:
    if I[p][2] in("call","callc","rst","jp","jpc","jr","jrc") and tgt(p) in ent and OWN.get(p)!=tgt(p):callers[tgt(p)].add(OWN[p])
rows=[]
for lo,hi,fn,what in SEC:
    o=["/* %s: %s */"%(fn,what),'#include "asterix.h"',""]
    for e_ in E_:
        if lo<=e_<hi:
            F_=func(e_);by=sorted(nm(x) for x in callers[e_])
            o.append("/* ROM 0x%05X%s */"%(e_,"" if not by else ", used by "+", ".join(by[:4])+(" and %d more"%(len(by)-4) if len(by)>4 else "")))
            if e_ in DEAD:o.append("/* nothing in the game uses this routine */")
            o+=F_+[""]
            rows.append([nm(e_),"0x%05X"%e_,"%d:%04X"%(e_>>14,lg(e_)),len(BODY[e_]),sum(I[p][0] for p in BODY[e_]),len(callers[e_]),"yes" if cov[e_]&1 else "no",fn])
    open(out+"/"+fn,"w").write("\n".join(o))
H+="\n".join("void %s(void);"%nm(e_) for e_ in E_)+"\n#endif\n"
open(out+"/asterix.h","w").write(H)
o=['/* jumps through tables: which routine belongs to an address */','#include "asterix.h"',"#include <stdio.h>","extern u8 bank_now;","void call_address(u16 address) {","    u32 p = address < 0x8000 ? address : bank_now * 0x4000 + (address & 0x3fff);","    if (p >= 0x100 && p < 0x600) { send_bytes((0x600 - p) / 2); return; }","    switch (p) {"]
for e_ in E_:
    if e_ in POOL or e_>=0x8000 or e_<0x8000 and e_ in ent:o.append("    case 0x%05x: %s(); return;"%(e_,nm(e_)))
o+=["    default: { extern void unknown_address(u32); unknown_address(p); }","    }","}"]
open(out+"/table_jumps.c","w").write("\n".join(o)+"\n")
R_='''/* The machine around the game: memory, stack, arithmetic helpers, and a plain model of the video and sound chips. */
#include "asterix.h"
#include <string.h>
pair r_bc, r_de, r_hl, r_ix, r_iy, s_bc, s_de, s_hl; u8 a, zf, cf, sf, pf, s_a, s_f[3]; u16 sp; int skip_caller;
u8 ram[0x2000], rom[0x80000], bank_now = 2;
u8 vram[0x4000], cram[32], vreg[16], vstatus; u8 vlatch, vfirst, vcode, vbuf; u16 vaddr;
u8 pad1 = 0xff, pad2 = 0xff; int interrupts_on;
void (*on_sound)(u8); void (*on_wait)(void), (*on_line)(void), (*on_access)(void); int (*vcounter)(void);
static u8 spare[16]; static unsigned nspare;
u8 *mem(u16 x) {
    if (x >= 0xc000) { if (on_access) on_access(); return &ram[x & 0x1fff]; }
    u8 *q = &spare[nspare++ & 15];              /* a copy, so that the cartridge cannot be written to */
    *q = x < 0x8000 ? rom[x] : rom[bank_now * 0x4000 + (x & 0x3fff)];
    return q;
}
u16 R(u16 x) { return M(x) | M(x + 1) << 8; }
void W(u16 x, u16 v) { M(x) = v; M(x + 1) = v >> 8; }
u8 (*dice)(void); static u8 count;
u8 refresh_counter(void) { return dice ? dice() : (count += 7) & 0x7f; }
void wait_for_interrupt(void) { if (on_wait) on_wait(); }
void wait_for_line(void) { if (on_line) on_line(); }
void select_bank(u8 n) { bank_now = n & 31; ram[0x1fff] = n; }
void interrupts(int on) { interrupts_on = on; }
void push(u16 v) { sp -= 2; W(sp, v); }
u16 pop(void) { u16 v = R(sp); sp += 2; return v; }
void push_af(void) { push(a << 8 | sf << 7 | zf << 6 | cf); }
void pop_af(void) { u16 v = pop(); a = v >> 8; sf = v >> 7 & 1; zf = v >> 6 & 1; cf = v & 1; }
void swap_de_hl(void) { u16 t = de; de = hl; hl = t; }
void swap_af(void) { u8 t[4] = { a, zf, cf, sf }; a = s_a; zf = s_f[0]; cf = s_f[1]; sf = s_f[2]; s_a = t[0]; memcpy(s_f, t + 1, 3); }
void swap_registers(void) { pair t; t = r_bc; r_bc = s_bc; s_bc = t; t = r_de; r_de = s_de; s_de = t; t = r_hl; r_hl = s_hl; s_hl = t; }
void copy_byte(void) { M(de) = M(hl); hl++; de++; bc--; }
void copy_byte_down(void) { M(de) = M(hl); hl--; de--; bc--; }
void copy_bytes(void) { do copy_byte(); while (bc); }
void copy_bytes_down(void) { do copy_byte_down(); while (bc); }
u8 add_carry(u8 x, u8 y) { int t = x + y + cf; cf = t > 0xff; return t; }
u8 sub_carry(u8 x, u8 y) { int t = x - y - cf; cf = t < 0; return t; }
u16 add_carry16(u16 x, u16 y) { u32 t = x + y + cf; cf = t > 0xffff; zf = (u16)t == 0; sf = t >> 15 & 1; return t; }
u16 sub_carry16(u16 x, u16 y) { int t = x - y - cf; cf = t < 0; pf = ((x ^ y) & (x ^ t)) >> 15 & 1; zf = (u16)t == 0; sf = t >> 15 & 1; return t; }
static u8 decimal(int t, int half, int carry, int minus) {
    u8 x = t, fix = 0;
    if (half || (x & 15) > 9) fix = 6;
    if (carry || x > 0x99) { fix |= 0x60; carry = 1; }
    x = minus ? x - fix : x + fix; cf = carry; zf = x == 0; sf = x >> 7; return x;
}
u8 add_decimal(u8 x, u8 y, u8 k) { int t = x + y + k; return decimal(t, ((x ^ y ^ t) & 16) != 0, t > 0xff, 0); }
u8 sub_decimal(u8 x, u8 y, u8 k) { int t = x - y - k; return decimal(t, ((x ^ y ^ t) & 16) != 0, t < 0, 1); }
u8 rotate_left_carry(u8 x) { u8 t = x << 1 | cf; cf = x >> 7; return t; }
u8 rotate_right_carry(u8 x) { u8 t = x >> 1 | cf << 7; cf = x & 1; return t; }
void swap_hl_with_stack(void) { u16 t = pop(); push(hl); hl = t; }
void rotate_digits_right(void) { u8 v = M(hl); M(hl) = a << 4 | v >> 4; a = (a & 0xf0) | (v & 15); }
void rotate_digits_left(void) { u8 v = M(hl); M(hl) = v << 4 | (a & 15); a = (a & 0xf0) | v >> 4; }
/* video chip: ports 0xBE (data) and 0xBF (control); sound chip: port 0x7F */
u8 in(u8 port) {
    if (on_access) on_access();
    if (port < 0x40) return 0xff;
    if (port < 0x80) return vcounter ? vcounter() : 0;           /* 0x7E: line being drawn */
    if (port < 0xc0) port = port & 1 ? 0xbf : 0xbe;
    if (port == 0xbf) { u8 v = vstatus | 0x1f; vstatus = 0; vlatch = 0; return v; }
    if (port == 0xbe) { u8 v = vbuf; vlatch = 0; vbuf = vram[vaddr++ & 0x3fff]; return v; }
    return port & 1 ? pad2 : pad1;                              /* 0xDC, 0xDD */
}
void send_bytes(int n) { while (n--) { out(c, M(hl)); hl++; b--; } }
void out(u8 port, u8 v) {
    if (port < 0x40 || port >= 0xc0) return;
    if (port < 0x80) { if (on_sound) on_sound(v); return; }
    if (port & 1) {
        if (!vlatch) { vfirst = v; vaddr = (vaddr & 0x3f00) | v; vlatch = 1; return; }
        vlatch = 0; vcode = v >> 6; vaddr = (v & 63) << 8 | vfirst;
        if (vcode == 0) vbuf = vram[vaddr++ & 0x3fff];
        if (vcode == 2) vreg[v & 15] = vfirst;
    } else {
        vlatch = 0; vbuf = v;
        if (vcode == 3) cram[vaddr & 31] = v; else vram[vaddr & 0x3fff] = v;
        vaddr++;
    }
}
'''
open(out+"/machine.c","w").write(R_)
import pickle;pickle.dump((rows,{e_:nm(e_) for e_ in E_}),open("funcs.pkl","wb"))
print("Z",len(rows))
