"""One 16-bit instruction -> Rust statements, with its flow, its constants' places and the flags it uses and sets."""
R16=['AX','CX','DX','BX','SP','BP','SI','DI'];SEG=['ES','CS','SS','DS','FS','GS']
ALL=frozenset('cpazso');COND=['o','c','z','cz','s','p','so','zso']
ALU=['add','or','adc','sbb','and','sub','xor','cmp']
class Bad(Exception):pass
def h(v):return str(v) if v<10 else '0x%x'%v
class Ins:
    __slots__='ip b size flow tgt far cond var live use de emit name jc'.split()
def decode(b,ip):
    """emit(live) gives the statements; var(offset) says whether the constant there changes at run time."""
    I=Ins();I.ip=ip;I.flow=None;I.tgt=None;I.far=None;I.var=set();I.live=None;I.use=frozenset();I.de=frozenset();I.jc=None
    p=0;seg=None;o32=False;rep=0
    P={0x26:'ES',0x2e:'CS',0x36:'SS',0x3e:'DS',0x64:'FS',0x65:'GS'}
    def need(n):
        if p+n>len(b):raise Bad('end')
    while True:
        need(1);c=b[p];p+=1
        if c in P:seg=P[c]
        elif c==0x66:o32=True
        elif c==0xf2:rep=2
        elif c==0xf3:rep=1
        elif c in(0xf0,0x67):raise Bad('prefix')
        else:break
        if p>4:raise Bad('prefixes')
    op=c;const=[]
    def imm(n,signed=False,to=None):
        nonlocal p
        need(n);o=p;v=int.from_bytes(b[p:p+n],'little');p+=n;const.append((o,n));to=to or n*8
        if signed and v>>(n*8-1):v|=(1<<to)-(1<<n*8);v&=(1<<to)-1
        def f():
            if any(o+i in I.var for i in range(n)):
                a='m.k%d(0x%x)'%(n*8,(ip+o)&0xffff)
                return a if to==n*8 else '%s as i8 as i%d as u%d'%(a,to,to) if signed else a
            return h(v)
        f.v=v;return f
    def rm():
        nonlocal p
        need(1);mb=b[p];p+=1;md,g,r=mb>>6,mb>>3&7,mb&7
        if md==3:return ('r',r),g
        base=['m.w(BX).wrapping_add(m.w(SI))','m.w(BX).wrapping_add(m.w(DI))','m.w(BP).wrapping_add(m.w(SI))','m.w(BP).wrapping_add(m.w(DI))','m.w(SI)','m.w(DI)','m.w(BP)','m.w(BX)'][r]
        s=seg or('SS' if r in(2,3) or r==6 and md else 'DS')
        if md==0:
            if r==6:d=imm(2);return ('m',s,lambda:d()),g
            return ('m',s,lambda:base),g
        d=imm(1,True,16) if md==1 else imm(2)
        def f():
            x=d()
            if x=='0':return base
            if md==1 and d.v>0x7fff and x[0]!='m':return base+'.wrapping_sub(%s)'%h(0x10000-d.v)
            return base+'.wrapping_add(%s)'%x
        return ('m',s,f),g
    # helpers producing text
    def rd(n,v,o='o'):   # read register n of size v
        return {8:'m.b(%d)',16:'m.w(%s)',32:'m.r[%s]'}[v]%(n if v==8 else R16[n])
    def wr(n,v,x):return {8:'m.sb(%d, %s);',16:'m.sw(%s, %s);',32:'m.r[%s] = %s;'}[v]%(n if v==8 else R16[n],x)
    def ld(m,v):return rd(m[1],v) if m[0]=='r' else 'm.l%d(%s, o)'%(v,m[1])
    def st(m,v,x):return wr(m[1],v,x) if m[0]=='r' else 'm.s%d(%s, o, %s);'%(v,m[1],x)
    def ea(m):return '' if m[0]=='r' else 'let o = %s; '%m[2]()
    def full(kind,v,a='a',c='c'):
        return {'add':'m.add%d(a, c)','or':'m.log%d(a | c)','and':'m.log%d(a & c)','xor':'m.log%d(a ^ c)','sub':'m.sub%d(a, c)','cmp':'m.sub%d(a, c)','adc':'{ let f = m.cf; m.adc%d(a, c, f) }','sbb':'{ let f = m.cf; m.sbb%d(a, c, f) }','test':'m.log%d(a & c)'}[kind]%v
    def plain(kind,v):
        return {'add':'a.wrapping_add(c)','or':'a | c','and':'a & c','xor':'a ^ c','sub':'a.wrapping_sub(c)','adc':'a.wrapping_add(c).wrapping_add(m.cf as u%d)'%v,'sbb':'a.wrapping_sub(c).wrapping_sub(m.cf as u%d)'%v}[kind]
    def alu(kind,v,pre,a,c,dst):
        I.de=ALL
        if kind in('adc','sbb'):I.use=frozenset('c')
        nw=kind in('cmp','test')
        def e(live):
            dead=not(live&ALL)
            if nw:
                if dead:return ''
                return '{ %slet a = %s; let c = %s; %s; }'%(pre(),a(),c(),full(kind,v))
            if kind in('xor','sub') and a()==c() and 'l%d'%v not in a():
                if dead:return dst('0')
                return '{ let r = m.log%d(0); %s }'%(v,dst('r'))
            return '{ %slet a = %s; let c = %s; let r = %s; %s }'%(pre(),a(),c(),plain(kind,v) if dead else full(kind,v),dst('r'))
        I.emit=e
    def simple(f):I.emit=lambda live:f() if callable(f) else f
    V=lambda:8 if op&1==0 else 32 if o32 else 16
    W=32 if o32 else 16
    nx=lambda:(ip+p)&0xffff
    I.name='%02x'%op
    if op<0x40 and op&7<6:
        k=ALU[op>>3];v=V();q=op&7
        if q<4:
            m,g=rm()
            if q<2:alu(k,v,lambda:ea(m),lambda:ld(m,v),lambda:rd(g,v),lambda x:st(m,v,x))
            else:alu(k,v,lambda:ea(m),lambda:rd(g,v),lambda:ld(m,v),lambda x:wr(g,v,x))
        else:
            i=imm(v//8);alu(k,v,lambda:'',lambda:rd(0,v),i,lambda x:wr(0,v,x))
    elif op in(6,0xe,0x16,0x1e):s=SEG[op>>3];simple('{ let v = m.s[%s]; m.push(v); }'%s)
    elif op in(7,0x17,0x1f):s=SEG[op>>3];simple('m.s[%s] = m.pop();'%s)
    elif op==0x27:I.use=ALL;simple('m.daa();')
    elif op==0x0f:
        need(1);o2=b[p];p+=1;I.name='0f%02x'%o2
        if 0x80<=o2<=0x8f:
            d=imm(2);const.pop();I.flow='jcc';I.jc=o2&15;I.tgt=(nx()+d.v)&0xffff;I.use=frozenset(COND[I.jc>>1]);I.emit=lambda l:''
        elif 0x90<=o2<=0x9f:
            m,g=rm();I.use=frozenset(COND[(o2&15)>>1]);simple(lambda:'{ %slet v = m.cond(%d) as u8; %s }'%(ea(m),o2&15,st(m,8,'v')))
        elif o2 in(0xb6,0xbe,0xb7,0xbf):
            m,g=rm();z=8 if o2 in(0xb6,0xbe) else 16;sg=o2>=0xbe
            simple(lambda:'{ %slet v = %s%s as u%d; %s }'%(ea(m),ld(m,z),' as i%d as i%d'%(z,W) if sg else '',W,wr(g,W,'v')))
        elif o2==0xaf:
            m,g=rm();I.de=frozenset('co');simple(lambda:'{ %slet c = %s; let a = %s; let v = m.imul2%s(a, c); %s }'%(ea(m),ld(m,W),rd(g,W),'l' if o32 else '',wr(g,W,'v')))
        elif o2 in(0xa0,0xa8):simple('{ let v = m.s[%s]; m.push(v); }'%('FS' if o2==0xa0 else 'GS'))
        elif o2 in(0xa1,0xa9):simple('m.s[%s] = m.pop();'%('FS' if o2==0xa1 else 'GS'))
        elif o2 in(0xa4,0xa5,0xac,0xad):
            m,g=rm();n=imm(1) if o2&1==0 else None;left=o2<0xa8;I.use=ALL
            simple(lambda:'{ %slet n = %s & 31; if n != 0 { let a = %s; let c = %s; let v = m.sh%sd%d(a, c, n); %s } }'%(ea(m),n() if n else 'm.b(1)',ld(m,W),rd(g,W),'l' if left else 'r',W,st(m,W,'v')))
        elif o2 in(0xb2,0xb4,0xb5):
            m,g=rm()
            if m[0]=='r':raise Bad('lss')
            s={0xb2:'SS',0xb4:'FS',0xb5:'GS'}[o2];simple(lambda:'{ %slet v = m.l16(%s, o); let s = m.l16(%s, o.wrapping_add(2)); m.sw(%s, v); m.s[%s] = s; }'%(ea(m),m[1],m[1],R16[g],s))
        else:raise Bad('0f%02x'%o2)
    elif 0x40<=op<0x50:
        r=op&7;k='inc' if op<0x48 else 'dec';I.de=ALL-{'c'}
        I.emit=lambda l:'{ let a = %s; let r = %s; %s }'%(rd(r,W),'m.%s%d(a)'%(k,W) if l&I.de else 'a.wrapping_%s(1)'%('add' if k=='inc' else 'sub'),wr(r,W,'r'))
    elif 0x50<=op<0x58:r=op&7;simple('{ let v = %s; m.push%s(v); }'%(rd(r,W),'32' if o32 else ''))
    elif 0x58<=op<0x60:r=op&7;simple('{ let v = m.pop%s(); %s }'%('32' if o32 else '',wr(r,W,'v')))
    elif op==0x60:simple('m.pusha%s();'%('d' if o32 else ''))
    elif op==0x61:simple('m.popa%s();'%('d' if o32 else ''))
    elif op==0x68:i=imm(W//8);simple(lambda:'{ let v = %s; m.push%s(v); }'%(i(),'32' if o32 else ''))
    elif op==0x6a:i=imm(1,True,W);simple(lambda:'{ let v = %s; m.push%s(v); }'%(i(),'32' if o32 else ''))
    elif op in(0x69,0x6b):
        m,g=rm();i=imm(W//8) if op==0x69 else imm(1,True,W);I.de=frozenset('co')
        simple(lambda:'{ %slet a = %s; let c = %s; let v = m.imul2%s(a, c); %s }'%(ea(m),ld(m,W),i(),'l' if o32 else '',wr(g,W,'v')))
    elif 0x70<=op<0x80:
        d=imm(1,True,16);const.pop();I.flow='jcc';I.jc=op&15;I.tgt=(nx()+d.v)&0xffff;I.use=frozenset(COND[I.jc>>1]);I.emit=lambda l:''
    elif op in(0x80,0x81,0x82,0x83):
        m,g=rm();v=V();i=imm(v//8) if op!=0x83 else imm(1,True,v);alu(ALU[g],v,lambda:ea(m),lambda:ld(m,v),i,lambda x:st(m,v,x))
    elif op in(0x84,0x85):m,g=rm();v=V();alu('test',v,lambda:ea(m),lambda:ld(m,v),lambda:rd(g,v),None)
    elif op in(0x86,0x87):m,g=rm();v=V();simple(lambda:'{ %slet a = %s; let c = %s; %s %s }'%(ea(m),ld(m,v),rd(g,v),wr(g,v,'a'),st(m,v,'c')))
    elif op in(0x88,0x89):m,g=rm();v=V();simple(lambda:'{ %slet v = %s; %s }'%(ea(m),rd(g,v),st(m,v,'v')))
    elif op in(0x8a,0x8b):m,g=rm();v=V();simple(lambda:'{ %slet v = %s; %s }'%(ea(m),ld(m,v),wr(g,v,'v')))
    elif op==0x8c:
        m,g=rm()
        if g>5:raise Bad('seg')
        simple(lambda:'{ %slet v = m.s[%s]; %s }'%(ea(m),SEG[g],st(m,16,'v')))
    elif op==0x8e:
        m,g=rm()
        if g>5 or g==1:raise Bad('seg')
        simple(lambda:'{ %sm.s[%s] = %s; }'%(ea(m),SEG[g],ld(m,16)))
    elif op==0x8d:
        m,g=rm()
        if m[0]=='r':raise Bad('lea')
        simple(lambda:'{ %s%s }'%(ea(m),wr(g,W,'o as u32' if o32 else 'o')))
    elif op==0x8f:
        m,g=rm()
        if g:raise Bad('8f')
        simple(lambda:'{ let v = m.pop%s(); %s%s }'%('32' if o32 else '',ea(m),st(m,W,'v')))
    elif op==0x90 or op==0x9b:simple('')
    elif 0x91<=op<0x98:r=op&7;simple('{ let a = %s; let c = %s; %s %s }'%(rd(0,W),rd(r,W),wr(0,W,'c'),wr(r,W,'a')))
    elif op==0x98:simple('m.r[AX] = m.w(AX) as i16 as i32 as u32;' if o32 else '{ let v = m.b(0) as i8 as u16; m.sw(AX, v); }')
    elif op==0x99:simple('m.r[DX] = ((m.r[AX] as i32) >> 31) as u32;' if o32 else '{ let v = ((m.w(AX) as i16) >> 15) as u16; m.sw(DX, v); }')
    elif op==0x9a or op==0xea:
        o=imm(2);s=imm(2);const.clear();I.flow='lcall' if op==0x9a else 'ljmp';I.far=(s.v,o.v);I.use=ALL;I.emit=lambda l:''
    elif op==0x9c:I.use=ALL;simple('{ let f = m.flags()%s; m.push%s(f); }'%(' as u32' if o32 else '','32' if o32 else ''))
    elif op==0x9d:I.de=ALL;simple('{ let f = m.pop%s; m.set_flags(f); }'%('32() as u16' if o32 else '()'))
    elif op==0x9e:I.use=frozenset('o');I.de=ALL-{'o'};simple('m.sahf();')
    elif op==0x9f:I.use=ALL;simple('m.lahf();')
    elif op in(0xa0,0xa1):v=V();i=imm(2);s=seg or 'DS';simple(lambda:'{ let v = m.l%d(%s, %s); %s }'%(v,s,i(),wr(0,v,'v')))
    elif op in(0xa2,0xa3):v=V();i=imm(2);s=seg or 'DS';simple(lambda:'{ let v = %s; m.s%d(%s, %s, v); }'%(rd(0,v),v,s,i()))
    elif op in(0xa4,0xa5,0xaa,0xab,0xac,0xad,0xa6,0xa7,0xae,0xaf):
        z=1 if op&1==0 else 4 if o32 else 2;s=seg or 'DS';n={0xa4:'movs',0xa6:'cmps',0xaa:'stos',0xac:'lods',0xae:'scas'}[op&0xfe];a=[]
        if n in('movs','cmps','lods'):a.append(s)
        a.append(str(z))
        if n in('cmps','scas'):
            if z==4:raise Bad('cmpsd')
            if rep:a.append('true' if rep==1 else 'false');I.use=ALL
            else:I.de=ALL
        if rep and n=='lods':raise Bad('rep lods')
        simple(('m.clk += m.w(CX) as u64; ' if rep and n in('movs','stos') else '')+'m.%s%s(%s);'%('rep_' if rep else '',n,', '.join(a)))
    elif op in(0xa8,0xa9):v=V();i=imm(v//8);alu('test',v,lambda:'',lambda:rd(0,v),i,None)
    elif 0xb0<=op<0xb8:i=imm(1);r=op&7;simple(lambda:wr(r,8,i()) if i()[0]!='m' else '{ let v = %s; %s }'%(i(),wr(r,8,'v')))
    elif 0xb8<=op<0xc0:i=imm(W//8);r=op&7;simple(lambda:wr(r,W,i()) if i()[0]!='m' else '{ let v = %s; %s }'%(i(),wr(r,W,'v')))
    elif op in(0xc0,0xc1,0xd0,0xd1,0xd2,0xd3):
        m,g=rm();v=V();n=imm(1) if op<0xd0 else None;k=['rol','ror','rcl','rcr','shl','shr','shl','sar'][g]
        cnt=1 if op in(0xd0,0xd1) else n.v&31 if n else None
        if k in('rcl','rcr'):I.use=frozenset('c')
        if cnt:I.de=ALL if k[0]=='s' else frozenset('co')
        elif cnt is None:I.use=ALL
        def e(live):
            c='1' if op in(0xd0,0xd1) else n() if n else 'm.b(1)'
            if k[0]=='s' and cnt and cnt<v and not live and c[0]!='m':
                x={'shl':'a << %s'%c,'shr':'a >> %s'%c,'sar':'((a as i%d) >> %s) as u%d'%(v,c,v)}[k]
                return '{ %slet a = %s; let r = %s; %s }'%(ea(m),ld(m,v),x,st(m,v,'r'))
            return '{ %slet a = %s; let n = %s; let r = m.%s%d(a, n); %s }'%(ea(m),ld(m,v),c,k,v,st(m,v,'r'))
        I.emit=e
    elif op in(0xc2,0xc3,0xca,0xcb,0xcf):
        I.flow='ret';I.use=ALL;n=imm(2) if op in(0xc2,0xca) else None
        x={0xc2:'m.ip = m.pop();',0xc3:'m.ip = m.pop();',0xca:'m.ip = m.pop(); m.s[CS] = m.pop();',0xcb:'m.ip = m.pop(); m.s[CS] = m.pop();',0xcf:'m.ip = m.pop(); m.s[CS] = m.pop(); let f = m.pop(); m.set_flags(f);'}[op]
        simple(lambda:x+(' let s = m.w(SP).wrapping_add(%s); m.sw(SP, s);'%n() if n else ''))
    elif op in(0xc4,0xc5):
        m,g=rm()
        if m[0]=='r':raise Bad('les')
        simple(lambda:'{ %slet v = m.l16(%s, o); let s = m.l16(%s, o.wrapping_add(2)); m.sw(%s, v); m.s[%s] = s; }'%(ea(m),m[1],m[1],R16[g],'ES' if op==0xc4 else 'DS'))
    elif op in(0xc6,0xc7):
        m,g=rm()
        if g:raise Bad('c6')
        v=V();i=imm(v//8);simple(lambda:'{ %slet v = %s; %s }'%(ea(m),i(),st(m,v,'v')))
    elif op==0xc8:
        n=imm(2);l=imm(1)
        if l.v:raise Bad('enter')
        simple(lambda:'{ let b = m.w(BP); m.push(b); let s = m.w(SP); m.sw(BP, s); m.sw(SP, s.wrapping_sub(%s)); }'%n())
    elif op==0xc9:simple('{ let b = m.w(BP); m.sw(SP, b); let v = m.pop(); m.sw(BP, v); }')
    elif op==0xcd:n=imm(1);I.flow='int';I.use=ALL;simple(lambda:'m.ip = 0x%x; { let n = %s; m.int(n); }'%(nx(),n()))
    elif op==0xd4:n=imm(1);I.de=ALL;simple(lambda:'{ let n = %s; m.aam(n); }'%n())
    elif op==0xd5:n=imm(1);I.de=ALL;simple(lambda:'{ let n = %s; m.aad(n); }'%n())
    elif op==0xd7:s=seg or 'DS';simple('{ let o = m.w(BX).wrapping_add(m.b(0) as u16); let v = m.l8(%s, o); m.sb(0, v); }'%s)
    elif op==0xdb:
        need(1)
        if b[p]!=0xe3:raise Bad('fpu')
        p+=1;simple('')
    elif op in(0xe0,0xe1,0xe2,0xe3):
        d=imm(1,True,16);const.pop();I.flow='loop';I.jc=op;I.tgt=(nx()+d.v)&0xffff;I.use=frozenset('z') if op<0xe2 else frozenset();I.emit=lambda l:''
    elif op==0xe4:n=imm(1);simple(lambda:'{ let v = m.inb(%s as u16); m.sb(0, v); }'%n())
    elif op==0xe6:n=imm(1);simple(lambda:'{ let v = m.b(0); m.outb(%s as u16, v); }'%n())
    elif op==0xec:simple('{ let p = m.w(DX); let v = m.inb(p); m.sb(0, v); }')
    elif op==0xed:simple('{ let p = m.w(DX); let v = m.inw(p); m.sw(AX, v); }')
    elif op==0xee:simple('{ let p = m.w(DX); let v = m.b(0); m.outb(p, v); }')
    elif op==0xef:simple('{ let p = m.w(DX); let v = m.w(AX); m.outw(p, v); }')
    elif op==0xe8:d=imm(2);const.pop();I.flow='call';I.tgt=(nx()+d.v)&0xffff;I.use=ALL;I.emit=lambda l:''
    elif op==0xe9:d=imm(2);const.pop();I.flow='jmp';I.tgt=(nx()+d.v)&0xffff;I.emit=lambda l:''
    elif op==0xeb:d=imm(1,True,16);const.pop();I.flow='jmp';I.tgt=(nx()+d.v)&0xffff;I.emit=lambda l:''
    elif op==0xf5:I.use=I.de=frozenset('c');simple('m.cf = !m.cf;')
    elif op in(0xf8,0xf9):I.de=frozenset('c');simple('m.cf = %s;'%('true' if op&1 else 'false'))
    elif op in(0xfa,0xfb):simple('m.iflag = %s;'%('true' if op&1 else 'false'))
    elif op in(0xfc,0xfd):simple('m.df = %s;'%('true' if op&1 else 'false'))
    elif op in(0xf6,0xf7):
        m,g=rm();v=V()
        if g<2:i=imm(v//8);alu('test',v,lambda:ea(m),lambda:ld(m,v),i,None)
        elif g==2:simple(lambda:'{ %slet a = %s; %s }'%(ea(m),ld(m,v),st(m,v,'!a')))
        elif g==3:
            I.de=ALL;I.emit=lambda l:'{ %slet a = %s; let r = %s; %s }'%(ea(m),ld(m,v),'m.neg%d(a)'%v if l else 'a.wrapping_neg()',st(m,v,'r'))
        else:
            if g<6:I.de=frozenset('co')
            simple(lambda:'%s{ %slet a = %s; m.%s%d(a); }'%('m.ip = 0x%x; '%ip if g>5 else '',ea(m),ld(m,v),['mul','imul','div','idiv'][g-4],v))
    elif op==0xfe or op==0xff and b[p]>>3&7<2:
        m,g=rm();v=V()
        if g>1:raise Bad('fe')
        k='inc' if g==0 else 'dec';I.de=ALL-{'c'}
        I.emit=lambda l:'{ %slet a = %s; let r = %s; %s }'%(ea(m),ld(m,v),'m.%s%d(a)'%(k,v) if l&I.de else 'a.wrapping_%s(1)'%('add' if g==0 else 'sub'),st(m,v,'r'))
    elif op==0xff:
        m,g=rm()
        if g==6:simple(lambda:'{ %slet v = %s; m.push%s(v); }'%(ea(m),ld(m,W),'32' if o32 else ''))
        elif g in(2,4):
            I.flow='icall' if g==2 else 'ijmp';I.use=ALL;simple(lambda:'let t = { %s%s };'%(ea(m),ld(m,16)))
        elif g in(3,5) and m[0]=='m':
            I.flow='ilcall' if g==3 else 'iljmp';I.use=ALL;simple(lambda:'let (t, s) = { %slet t = m.l16(%s, o); (t, m.l16(%s, o.wrapping_add(2))) };'%(ea(m),m[1],m[1]))
        else:raise Bad('ff')
    else:raise Bad('%02x'%op)
    I.size=p;I.b=bytes(b[:p]);I.live=None
    I.name=(I.name,frozenset(o+i for o,n in const for i in range(n)))   # changeable places
    return I
