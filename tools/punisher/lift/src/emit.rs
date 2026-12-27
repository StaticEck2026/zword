use crate::*;
use crate::flow::*;
#[derive(Default)]
pub struct Stat { pub tangled: usize, pub unknown: HashMap<String, (usize, u32)> }
pub const C: u8 = 1; pub const Z: u8 = 2; pub const S: u8 = 4; pub const O: u8 = 8; pub const P: u8 = 16; pub const L: u8 = 32;
const ALL: u8 = 63;

fn cond_reads(c: ConditionCode) -> u8 { use ConditionCode::*; match c { o | no => O, b | ae => C, e | ne => Z, be | a => C | Z, s | ns => S, p | np => P, l | ge => L, le | g => L | Z, _ => 0 } }
fn cond(c: ConditionCode) -> &'static str { use ConditionCode::*; match c { o => "of", no => "!of", b => "cf", ae => "!cf", e => "zf", ne => "!zf", be => "(cf|zf)", a => "!(cf|zf)", s => "sf", ns => "!sf", p => "pf", np => "!pf", l => "lf", ge => "!lf", le => "(lf|zf)", g => "!(lf|zf)", _ => "true" } }
fn reads(i: &Instruction) -> u8 {
    use Mnemonic::*;
    if i.condition_code() != ConditionCode::None { return cond_reads(i.condition_code()) }
    let r = i.rflags_read(); let mut v = 0;
    if r & RflagsBits::CF != 0 { v |= C } if r & RflagsBits::ZF != 0 { v |= Z } if r & RflagsBits::SF != 0 { v |= S } if r & RflagsBits::OF != 0 { v |= O } if r & RflagsBits::PF != 0 { v |= P }
    if matches!(i.mnemonic(), Pushfd) { v = ALL & !L }
    v
}
fn writes(i: &Instruction) -> u8 {
    let r = i.rflags_modified(); let mut v = 0;
    if r & RflagsBits::CF != 0 { v |= C } if r & RflagsBits::ZF != 0 { v |= Z } if r & RflagsBits::SF != 0 { v |= S | L } if r & RflagsBits::OF != 0 { v |= O | L } if r & RflagsBits::PF != 0 { v |= P }
    v
}
/// flags surely new after it
fn kills(i: &Instruction) -> u8 {
    use Mnemonic::*;
    if matches!(i.mnemonic(), Shl | Shr | Sar | Sal | Rol | Ror | Rcl | Rcr | Shld | Shrd) && i.op_kind(i.op_count() - 1) == OpKind::Register { return 0 }
    if i.has_rep_prefix() || i.has_repne_prefix() { return 0 }
    if matches!(i.mnemonic(), Rcl | Rcr | Rol | Ror) { return C | O }
    if matches!(i.mnemonic(), Shld | Shrd) { return writes(i) }
    writes(i)
}

fn full(r: Register) -> &'static str { match r.full_register32() { Register::EAX => "c.eax", Register::EBX => "c.ebx", Register::ECX => "c.ecx", Register::EDX => "c.edx", Register::ESI => "c.esi", Register::EDI => "c.edi", Register::EBP => "c.ebp", Register::ESP => "c.esp", x => panic!("{x:?}") } }
fn high(r: Register) -> bool { matches!(r, Register::AH | Register::BH | Register::CH | Register::DH) }
fn reg(r: Register) -> String {
    match r.size() { 4 => full(r).into(), 2 if r.is_segment_register() => "0u16".into(), 2 => format!("({} as u16)", full(r)), 1 if high(r) => format!("(({}>>8) as u8)", full(r)), 1 => format!("({} as u8)", full(r)), _ => panic!("{r:?}") }
}
fn set(r: Register, v: &str) -> String {
    let f = full(r);
    match r.size() { 4 => format!("{f}={v};"), 2 => format!("{f}={f}&0xffff0000|({v}) as u32;"), 1 if high(r) => format!("{f}={f}&0xffff00ff|(({v}) as u32)<<8;"), _ => format!("{f}={f}&0xffffff00|({v}) as u32;") }
}
fn ea(i: &Instruction) -> String {
    let mut s = String::new();
    if i.memory_segment() == Register::FS { s += "c.fs" }
    let plus = |s: &mut String, t: &str| { if !s.is_empty() { s.push('+') } s.push_str(t) };
    let small = i.memory_base().size() == 2 || i.memory_index().size() == 2;
    if i.memory_base() != Register::None { plus(&mut s, full(i.memory_base())) }
    if i.memory_index() != Register::None { let k = i.memory_index_scale(); plus(&mut s, &if k == 1 { full(i.memory_index()).to_string() } else { format!("{}*{k}", full(i.memory_index())) }) }
    let d = i.memory_displacement32();
    if s.is_empty() { s = format!("0x{d:x}u32") } else if d != 0 { if (d as i32) < 0 && d as i32 > -0x100000 { write!(s, "-0x{:x}", (d as i32).wrapping_neg()).unwrap() } else { write!(s, "+0x{d:x}").unwrap() } }
    if small { format!("(({s})&0xffff)") } else { s }
}
fn wide(i: &Instruction, k: u32) -> usize { match i.op_kind(k) { OpKind::Register => i.op_register(k).size(), OpKind::Memory => i.memory_size().size(), _ => 0 } }
fn get(i: &Instruction, k: u32, w: usize) -> String {
    match i.op_kind(k) {
        OpKind::Register => reg(i.op_register(k)),
        OpKind::Memory => format!("l{}(m,{})", w * 8, ea(i)),
        _ => { let v = i.immediate(k); match w { 1 => format!("0x{:x}u8", v as u8), 2 => format!("0x{:x}u16", v as u16), _ => format!("0x{:x}u32", v as u32) } }
    }
}
fn put(i: &Instruction, k: u32, w: usize, v: &str) -> String {
    match i.op_kind(k) { OpKind::Register => set(i.op_register(k), v), OpKind::Memory => format!("s{}(m,{},{v});", w * 8, ea(i)), _ => panic!() }
}
fn it(w: usize) -> &'static str { match w { 1 => "i8", 2 => "i16", _ => "i32" } }
fn ut(w: usize) -> &'static str { match w { 1 => "u8", 2 => "u16", _ => "u32" } }
/// sign, zero and parity of r
fn szp(l: u8, w: usize) -> String {
    let mut s = String::new();
    if l & Z != 0 { s += "zf=r==0;" } if l & S != 0 { write!(s, "sf=(r as {})<0;", it(w)).unwrap() } if l & P != 0 { s += "pf=even(r as u8);" } s
}
fn f_sub(l: u8, w: usize) -> String { let t = it(w); let mut s = szp(l, w); if l & C != 0 { s += "cf=a<b;" } if l & O != 0 { write!(s, "of=(((a^b)&(a^r)) as {t})<0;").unwrap() } if l & L != 0 { write!(s, "lf=(a as {t})<(b as {t});").unwrap() } s }
fn f_add(l: u8, w: usize) -> String { let t = it(w); let mut s = szp(l, w); if l & C != 0 { s += "cf=r<a;" } if l & O != 0 { write!(s, "of=(((a^r)&(b^r)) as {t})<0;").unwrap() } if l & L != 0 { write!(s, "lf=(a as {t} as i64)+(b as {t} as i64)<0;").unwrap() } s }
fn f_and(l: u8, w: usize) -> String { let t = it(w); let mut s = szp(l, w); if l & C != 0 { s += "cf=false;" } if l & O != 0 { s += "of=false;" } if l & L != 0 { write!(s, "lf=(r as {t})<0;").unwrap() } s }

/// one instruction; l = the flags that somebody still wants to know afterwards
fn one(x: &Exe, i: &Instruction, l: u8, starts: &HashSet<u32>, calls: &mut BTreeSet<u32>, stat: &mut Stat) -> String {
    use Mnemonic::*;
    let n = i.op_count();
    let w = if n > 0 { wide(i, 0) } else { 0 };
    let same = n == 2 && i.op_kind(0) == OpKind::Register && i.op_kind(1) == OpKind::Register && i.op_register(0) == i.op_register(1);
    let fl = l & writes(i);
    if i.is_invalid() { return format!("bad(c,0x{:x});", i.ip32()) }
    match i.mnemonic() {
        Nop | Wait | Fnclex | Fclex | Prefetchnta | Prefetcht0 | Emms | Femms | Sfence => String::new(),
        Mov => { let w = if w == 0 { 4 } else { w }; if i.op_kind(0) == OpKind::Register && i.op_register(0).is_segment_register() { return String::new() } put(i, 0, w, &get(i, 1, w)) }
        Lea => set(i.op_register(0), &if i.op_register(0).size() == 2 { format!("({}) as u16", ea(i)) } else { ea(i) }),
        Movzx => put(i, 0, w, &format!("{} as {}", get(i, 1, wide(i, 1)), ut(w))),
        Movsx => { let v = wide(i, 1); put(i, 0, w, &format!("{} as {} as {} as {}", get(i, 1, v), it(v), it(w), ut(w))) }
        Push => { let v = if w == 2 && i.op_kind(0) != OpKind::Register { 2 } else { 4 }; if v == 2 { return format!("{{let v={};c.esp-=2;s16(m,c.esp,v);}}", get(i, 0, 2)) }
            let v = if w == 2 { if i.op_register(0).is_segment_register() { "0u32".into() } else { return format!("{{let v={};c.esp-=2;s16(m,c.esp,v);}}", get(i, 0, 2)) } } else { get(i, 0, 4) };
            if i.op_kind(0) == OpKind::Register && i.op_register(0) != Register::ESP || !matches!(i.op_kind(0), OpKind::Register | OpKind::Memory) { format!("c.esp-=4;s32(m,c.esp,{v});") } else { format!("{{let v={v};c.esp-=4;s32(m,c.esp,v);}}") } }
        Pop => { if i.op_kind(0) == OpKind::Register && i.op_register(0).is_segment_register() { return "c.esp+=4;".into() } if w == 2 { return format!("{{let v=l16(m,c.esp);c.esp+=2;{}}}", put(i, 0, 2, "v")) } format!("{{let v=l32(m,c.esp);c.esp+=4;{}}}", put(i, 0, 4, "v")) }
        Pushad => "{let v=c.esp;for r in [c.eax,c.ecx,c.edx,c.ebx,v,c.ebp,c.esi,c.edi]{c.esp-=4;s32(m,c.esp,r);}}".into(),
        Popad => "{let e=c.esp;c.edi=l32(m,e);c.esi=l32(m,e+4);c.ebp=l32(m,e+8);c.ebx=l32(m,e+16);c.edx=l32(m,e+20);c.ecx=l32(m,e+24);c.eax=l32(m,e+28);c.esp=e+32;}".into(),
        Pushfd => "c.esp-=4;s32(m,c.esp,0x202|cf as u32|(pf as u32)<<2|(zf as u32)<<6|(sf as u32)<<7|(of as u32)<<11|c.id);".into(),
        Popfd => { let mut s = String::from("{let v=l32(m,c.esp);c.esp+=4;c.id=v&0x200000;"); for (b, n, k) in [(C, "cf", 0), (P, "pf", 2), (Z, "zf", 6), (S, "sf", 7), (O, "of", 11)] { if fl & b != 0 { write!(s, "{n}=v>>{k}&1!=0;").unwrap() } } if fl & L != 0 { s += "lf=(v>>7^v>>11)&1!=0;" } s + "}" }
        Leave => "c.esp=c.ebp+4;c.ebp=l32(m,c.ebp);".into(),
        Add | Sub | Cmp | And | Or | Xor | Test => {
            let m = i.mnemonic();
            if same && matches!(m, Xor | Sub) { let mut s = set(i.op_register(0), if w == 4 { "0" } else { "0u8" }); if fl != 0 { write!(s, "{{let r=0u32;{}}}", f_and(fl, 4)).unwrap() } return s }
            let (a, b) = (get(i, 0, w), get(i, 1, w));
            let op = match m { Add => "+", Sub | Cmp => "-", And | Test => "&", Or => "|", _ => "^" };
            if matches!(m, Cmp | Test) && fl == 0 { return String::new() }
            if fl == 0 { if i.op_kind(0) == OpKind::Memory { return format!("{{let e={};s{}(m,e,l{}(m,e){op}{b});}}", ea(i), w * 8, w * 8) } return put(i, 0, w, &format!("{a}{op}{b}")) }
            let f = match m { Add => f_add(fl, w), Sub | Cmp => f_sub(fl, w), _ => f_and(fl, w) };
            if matches!(m, Cmp | Test) { let r = if f.contains("r==") || f.contains("(r") || f.contains("^r") { format!("let r=a{op}b;") } else { String::new() }; return format!("{{let a={a};let b={b};{r}{f}}}") }
            if i.op_kind(0) == OpKind::Memory { format!("{{let e={};let a=l{}(m,e);let b={b};let r=a{op}b;s{}(m,e,r);{f}}}", ea(i), w * 8, w * 8) } else { format!("{{let a={a};let b={b};let r=a{op}b;{}{f}}}", put(i, 0, w, "r")) }
        }
        Adc | Sbb => {
            let (a, b) = (get(i, 0, w), get(i, 1, w)); let (t, u) = (it(w), ut(w)); let k = w * 8;
            let mut s = format!("{{let a={a};let b={b};let q=cf as {u};");
            if i.mnemonic() == Adc { s += "let r=a+b+q;"; } else { s += "let r=a-b-q;" }
            s += &put(i, 0, w, "r"); s += &szp(fl, w);
            if i.mnemonic() == Adc { if fl & C != 0 { write!(s, "cf=(a as u64+b as u64+q as u64)>>{k}!=0;").unwrap() } if fl & O != 0 { write!(s, "of=(((a^r)&(b^r)) as {t})<0;").unwrap() } if fl & L != 0 { write!(s, "lf=(a as {t} as i64)+(b as {t} as i64)+(q as i64)<0;").unwrap() } }
            else { if fl & C != 0 { s += "cf=(a as u64)<(b as u64)+(q as u64);" } if fl & O != 0 { write!(s, "of=(((a^b)&(a^r)) as {t})<0;").unwrap() } if fl & L != 0 { write!(s, "lf=(a as {t} as i64)-(b as {t} as i64)-(q as i64)<0;").unwrap() } }
            s + "}"
        }
        Inc | Dec => {
            let a = get(i, 0, w); let t = it(w); let up = i.mnemonic() == Inc; let op = if up { "+" } else { "-" };
            if fl == 0 { return put(i, 0, w, &format!("{a}{op}1")) }
            let mut s = format!("{{let a={a};let r=a{op}1;{}{}", put(i, 0, w, "r"), szp(fl, w));
            if fl & O != 0 { write!(s, "of=r as {t}=={t}::{};", if up { "MIN" } else { "MAX" }).unwrap() } if fl & L != 0 { write!(s, "lf=(a as {t} as i64){op}1<0;").unwrap() } s + "}"
        }
        Neg => { let a = get(i, 0, w); if fl == 0 { return put(i, 0, w, &format!("0-{a}")) } format!("{{let a=0{};let b={a};let r=a-b;{}{}}}", ut(w), put(i, 0, w, "r"), f_sub(fl, w).replace("cf=a<b;", "cf=b!=0;")) }
        Not => put(i, 0, w, &format!("!{}", get(i, 0, w))),
        Shl | Sal | Shr | Sar => {
            let k = w * 8; let t = it(w); let a = get(i, 0, w); let m = i.mnemonic(); let fixed = i.op_kind(1) != OpKind::Register;
            let nn = if fixed { format!("{}u32", i.immediate(1) as u32 & 31) } else { "(c.ecx&31)".into() };
            if fixed && i.immediate(1) as u32 & 31 == 0 { return String::new() }
            let v = match m { Sar => format!("(a as {t} as i32>>n) as {}", ut(w)), Shr => "a>>n".into(), _ => if w == 4 { "a<<n".into() } else { format!("((a as u32)<<n) as {}", ut(w)) } };
            let v = if w < 4 && m == Shr { format!("(a as u32>>n) as {}", ut(w)) } else { v };
            if fl == 0 { return format!("{{let n={nn};let a={a};{}}}", put(i, 0, w, &format!("({v})"))) }
            let mut s = String::new();
            if fl & (C | O | L) != 0 { match m { Sar => { s += "let k=(a as "; s += t; s += " as i32>>n-1)&1!=0;let v=false;" } Shr => { s += "let k=(a as u32>>n-1)&1!=0;let v=(a as "; s += t; s += ")<0;" } _ => { write!(s, "let k=(a as u64)<<n>>{k}&1!=0;let v=((r as {t})<0)!=k;").unwrap() } } }
            if fl & C != 0 { s += "cf=k;" } if fl & O != 0 { s += "of=v;" } s += &szp(fl, w); if fl & L != 0 { write!(s, "lf=((r as {t})<0)!=v;").unwrap() }
            let body = format!("let a={a};let r={v};{}{s}", put(i, 0, w, "r"));
            if fixed { format!("{{let n={nn};{body}}}") } else { format!("{{let n={nn};if n!=0{{{body}}}}}") }
        }
        Rol | Ror => {
            let a = get(i, 0, w); let k = w * 8; let nn = if i.op_kind(1) == OpKind::Register { "(c.ecx&31)".to_string() } else { format!("{}u32", i.immediate(1) as u32 & 31) };
            let left = i.mnemonic() == Rol; let mut s = format!("{{let n={nn};let r={a}.rotate_{}(n%{k});{}", if left { "left" } else { "right" }, put(i, 0, w, "r"));
            if fl & C != 0 { write!(s, "if n!=0{{cf={};}}", if left { "r&1!=0".into() } else { format!("(r as {})<0", it(w)) }).unwrap() } if fl & (O | L) != 0 { s += "bad(c,0);" } s + "}"
        }
        Rcl | Rcr => {
            let a = get(i, 0, w); let k = w * 8; let nn = if i.op_kind(1) == OpKind::Register { "(c.ecx&31)".to_string() } else { format!("{}u32", i.immediate(1) as u32 & 31) };
            let step = if i.mnemonic() == Rcl { format!("let q=r>>{}&1!=0;r=r<<1|g as {};g=q;", k - 1, ut(w)) } else { format!("let q=r&1!=0;r=r>>1|(g as {})<<{};g=q;", ut(w), k - 1) };
            format!("{{let mut r={a};let mut g=cf;for _ in 0..{nn}{{{step}}}{}{}}}", put(i, 0, w, "r"), if fl & C != 0 { "cf=g;" } else { "" })
        }
        Shld | Shrd => {
            let (a, b) = (get(i, 0, w), get(i, 1, w)); if w != 4 { return unknown(i, stat) }
            let nn = if i.op_kind(2) == OpKind::Register { "(c.ecx&31)".to_string() } else { format!("{}u32", i.immediate(2) as u32 & 31) };
            let left = i.mnemonic() == Shld; let (r, k) = if left { ("a<<n|b>>32-n", "a>>32-n&1!=0") } else { ("a>>n|b<<32-n", "a>>n-1&1!=0") };
            format!("{{let n={nn};if n!=0{{let a={a};let b={b};let r={r};{}{}{}}}}}", put(i, 0, 4, "r"), szp(fl, 4), if fl & C != 0 { format!("cf={k};") } else { String::new() })
        }
        Imul => {
            if n == 1 { return match w { 4 => format!("{{let r=(c.eax as i32 as i64)*({} as i32 as i64);c.eax=r as u32;c.edx=(r>>32) as u32;{}}}", get(i, 0, 4), ovf(fl, "r!=r as i32 as i64")), 2 => format!("{{let r=(c.eax as i16 as i32)*({} as i16 as i32);c.eax=c.eax&0xffff0000|r as u16 as u32;c.edx=c.edx&0xffff0000|(r>>16) as u16 as u32;{}}}", get(i, 0, 2), ovf(fl, "r!=r as i16 as i32")), _ => format!("{{let r=(c.eax as i8 as i32)*({} as i8 as i32);c.eax=c.eax&0xffff0000|r as u16 as u32;{}}}", get(i, 0, 1), ovf(fl, "r!=r as i8 as i32")) } }
            let (a, b) = if n == 2 { (get(i, 0, w), get(i, 1, w)) } else { (get(i, 1, w), get(i, 2, w)) };
            if fl == 0 { return put(i, 0, w, &format!("{a}*{b}")) }
            format!("{{let r=({a} as {t} as i64)*({b} as {t} as i64);{}{}}}", put(i, 0, w, &format!("r as {}", ut(w))), ovf(fl, &format!("r!=r as {} as i64", it(w))), t = it(w))
        }
        Mul => match w { 4 => format!("{{let r=(c.eax as u64)*({} as u64);c.eax=r as u32;c.edx=(r>>32) as u32;{}}}", get(i, 0, 4), ovf(fl, "r>>32!=0")), 2 => format!("{{let r=(c.eax as u16 as u32)*({} as u32);c.eax=c.eax&0xffff0000|r&0xffff;c.edx=c.edx&0xffff0000|r>>16;{}}}", get(i, 0, 2), ovf(fl, "r>>16!=0")), _ => format!("{{let r=(c.eax as u8 as u32)*({} as u32);c.eax=c.eax&0xffff0000|r;{}}}", get(i, 0, 1), ovf(fl, "r>>8!=0")) },
        Div => match w { 4 => format!("{{let v={};div32(c,v);}}", get(i, 0, 4)), 2 => format!("{{let v={} as u32;let a=c.eax&0xffff|c.edx<<16;if v==0{{bad(c,0);}}c.eax=c.eax&0xffff0000|a/v&0xffff;c.edx=c.edx&0xffff0000|a%v;}}", get(i, 0, 2)), _ => format!("{{let v={} as u32;let a=c.eax&0xffff;if v==0{{bad(c,0);}}c.eax=c.eax&0xffff0000|a/v&0xff|a%v<<8;}}", get(i, 0, 1)) },
        Idiv => match w { 4 => format!("{{let v={};idiv32(c,v);}}", get(i, 0, 4)), 2 => format!("{{let v={} as i16 as i32;let a=(c.eax&0xffff|c.edx<<16) as i32;if v==0{{bad(c,0);}}c.eax=c.eax&0xffff0000|(a/v) as u32&0xffff;c.edx=c.edx&0xffff0000|(a%v) as u32&0xffff;}}", get(i, 0, 2)), _ => format!("{{let v={} as i8 as i32;let a=c.eax as i16 as i32;if v==0{{bad(c,0);}}c.eax=c.eax&0xffff0000|(a/v) as u32&0xff|((a%v) as u32&0xff)<<8;}}", get(i, 0, 1)) },
        Cdq => "c.edx=(c.eax as i32>>31) as u32;".into(), Cwde => "c.eax=c.eax as i16 as i32 as u32;".into(), Cbw => "c.eax=c.eax&0xffff0000|c.eax as i8 as i16 as u16 as u32;".into(), Cwd => "c.edx=c.edx&0xffff0000|((c.eax as i16)>>15) as u16 as u32;".into(),
        Xchg => { if same { return String::new() } format!("{{let a={};let b={};{}{}}}", get(i, 0, w), get(i, 1, w), if i.op_kind(0) == OpKind::Memory { put(i, 0, w, "b") } else { put(i, 1, w, "a") }, if i.op_kind(0) == OpKind::Memory { put(i, 1, w, "a") } else { put(i, 0, w, "b") }) }
        Xadd => format!("{{let a={};let b={};let r=a+b;{}{}{}}}", get(i, 0, w), get(i, 1, w), put(i, 0, w, "r"), put(i, 1, w, "a"), f_add(fl, w)),
        Cmpxchg => format!("{{let b={};let a={};let r=a-b;{}if a==b{{let v={};{}}}else{{{}}}}}", get(i, 0, w), reg(match w { 4 => Register::EAX, 2 => Register::AX, _ => Register::AL }), f_sub(fl, w), get(i, 1, w), put(i, 0, w, "v"), set(match w { 4 => Register::EAX, 2 => Register::AX, _ => Register::AL }, "b")),
        Bswap => format!("{0}={0}.swap_bytes();", full(i.op_register(0))),
        Bt | Bts | Btr | Btc => { if i.op_kind(0) == OpKind::Memory && i.op_kind(1) == OpKind::Register { return unknown(i, stat) } let mut s = format!("{{let a={};let k=1<<({}&{});", get(i, 0, w), get(i, 1, w), w * 8 - 1); if fl & C != 0 { s += "cf=a&k!=0;" } match i.mnemonic() { Bts => s += &put(i, 0, w, "a|k"), Btr => s += &put(i, 0, w, "a&!k"), Btc => s += &put(i, 0, w, "a^k"), _ => {} } s + "}" }
        Bsf | Bsr => format!("{{let a={} as u32;{}if a!=0{{{}}}}}", get(i, 1, w), if fl & Z != 0 { "zf=a==0;" } else { "" }, put(i, 0, w, &format!("({}) as {}", if i.mnemonic() == Bsf { "a.trailing_zeros()" } else { "31-a.leading_zeros()" }, ut(w)))),
        Cld => "c.df=false;".into(), Std => "c.df=true;".into(), Clc => if fl & C != 0 { "cf=false;".into() } else { String::new() }, Stc => if fl & C != 0 { "cf=true;".into() } else { String::new() }, Cmc => if fl & C != 0 { "cf=!cf;".into() } else { String::new() },
        Sahf => { let mut s = String::from("{let v=c.eax>>8;"); for (b, n, k) in [(C, "cf", 0), (P, "pf", 2), (Z, "zf", 6), (S, "sf", 7)] { if fl & b != 0 { write!(s, "{n}=v>>{k}&1!=0;").unwrap() } } if fl & L != 0 { s += "bad(c,0);" } s + "}" }
        Lahf => "c.eax=c.eax&0xffff00ff|(2|cf as u32|(pf as u32)<<2|(zf as u32)<<6|(sf as u32)<<7)<<8;".into(),
        Movsb | Movsd | Movsw if i.is_string_instruction() => format!("movs(c,m,{},{});", match i.mnemonic() { Movsb => 1, Movsw => 2, _ => 4 }, i.has_rep_prefix() || i.has_repne_prefix()),
        Stosb | Stosw | Stosd => format!("stos(c,m,{},{});", match i.mnemonic() { Stosb => 1, Stosw => 2, _ => 4 }, i.has_rep_prefix()),
        Lodsb | Lodsw | Lodsd => format!("lods(c,m,{});", match i.mnemonic() { Lodsb => 1, Lodsw => 2, _ => 4 }),
        Cmpsb | Cmpsw | Cmpsd | Scasb | Scasw | Scasd => {
            let z = match i.mnemonic() { Cmpsb | Scasb => 1, Cmpsw | Scasw => 2, _ => 4 }; let f = if matches!(i.mnemonic(), Cmpsb | Cmpsw | Cmpsd) { "cmps" } else { "scas" };
            format!("if let Some((a,b))={f}(c,m,{z},{}){{let a=a as {u};let b=b as {u};let r=a-b;{}}}", if i.has_repne_prefix() { 2 } else if i.has_rep_prefix() { 1 } else { 0 }, f_sub(fl, z), u = ut(z))
        }
        Xlatb => "c.eax=c.eax&0xffffff00|l8(m,c.ebx+(c.eax&0xff)) as u32;".into(),
        Cpuid => "cpuid(c);".into(), Rdtsc => "rdtsc(c);".into(),
        Call => {
            let ret = i.next_ip32();
            if i.op_kind(0) == OpKind::NearBranch32 { let t = i.near_branch32();
                if t == ret { return format!("c.esp-=4;s32(m,c.esp,0x{ret:x});") }
                if !starts.contains(&t) { return format!("bad(c,0x{t:x});") }
                calls.insert(t); format!("c.esp-=4;s32(m,c.esp,0x{ret:x});f_{t:06x}(c,m);") }
            else { format!("{{let t={};c.esp-=4;s32(m,c.esp,0x{ret:x});call(c,m,t);}}", get(i, 0, 4)) }
        }
        Jmp => {
            if i.op_kind(0) == OpKind::NearBranch32 { let t = i.near_branch32(); if !starts.contains(&t) { return format!("bad(c,0x{t:x});") } calls.insert(t); format!("return f_{t:06x}(c,m);") }
            else { format!("{{let t={};return call(c,m,t);}}", get(i, 0, 4)) }
        }
        Ret => { let k = 4 + if n > 0 { i.immediate16() as u32 } else { 0 }; format!("c.esp+={k};return;") }
        Int3 | Int | Hlt | Ud2 | Into | Bound => format!("bad(c,0x{:x});", i.ip32()),
        _ if i.condition_code() != ConditionCode::None && i.mnemonic() >= Seta && i.mnemonic() <= Sets => put(i, 0, 1, &format!("{} as u8", cond(i.condition_code()))),
        _ if i.condition_code() != ConditionCode::None && format!("{:?}", i.mnemonic()).starts_with("Cmov") => format!("if {}{{{}}}", cond(i.condition_code()), put(i, 0, w, &get(i, 1, w))),
        _ if format!("{:?}", i.mnemonic()).starts_with('F') => float(i, fl, stat),
        _ => unknown(i, stat),
    }
}
fn ovf(l: u8, t: &str) -> String { let mut s = String::new(); if l & C != 0 { write!(s, "cf={t};").unwrap() } if l & O != 0 { write!(s, "of={t};").unwrap() } if l & (Z | S | P | L) != 0 { s += "bad(c,0);" } s }
fn unknown(i: &Instruction, stat: &mut Stat) -> String { let e = stat.unknown.entry(format!("{:?}", i.code())).or_insert((0, i.ip32())); e.0 += 1; format!("bad(c,0x{:x});", i.ip32()) }

fn float(i: &Instruction, fl: u8, stat: &mut Stat) -> String {
    use Mnemonic::*;
    let st = |k: u32| i.op_register(k) as usize - Register::ST0 as usize;
    let mem = i.op_count() > 0 && i.op_kind(0) == OpKind::Memory;
    let val = || match i.memory_size() { MemorySize::Float32 => format!("(lf32(m,{}) as f64)", ea(i)), MemorySize::Float64 => format!("lf64(m,{})", ea(i)), MemorySize::Float80 => format!("lf80(m,{})", ea(i)), MemorySize::Int16 => format!("(l16(m,{}) as i16 as f64)", ea(i)), MemorySize::Int32 => format!("(l32(m,{}) as i32 as f64)", ea(i)), MemorySize::Int64 => format!("(l64(m,{}) as i64 as f64)", ea(i)), x => format!("bad{x:?}") };
    let arith = |op: &str, rev: bool| {
        let pop = matches!(i.mnemonic(), Faddp | Fmulp | Fsubp | Fsubrp | Fdivp | Fdivrp);
        if mem { let v = val(); return if rev { format!("*st(c,0)={v}{op} *st(c,0);") } else { format!("*st(c,0)=*st(c,0){op}{v};") } }
        let (d, s) = if i.op_count() == 2 { (st(0), st(1)) } else { (1, 0) };
        format!("*st(c,{d})={};{}", if rev { format!("*st(c,{s}){op} *st(c,{d})") } else { format!("*st(c,{d}){op} *st(c,{s})") }, if pop { "c.top+=1;" } else { "" })
    };
    let push = |v: &str| format!("push(c,{v});");
    match i.mnemonic() {
        Fld => if mem { push(&val()) } else { format!("{{let v=*st(c,{});push(c,v);}}", st(i.op_count() - 1)) },
        Fild => push(&val()),
        Fst | Fstp => { let p = if i.mnemonic() == Fstp { "c.top+=1;" } else { "" }; if mem { let v = match i.memory_size() { MemorySize::Float32 => format!("sf32(m,{},*st(c,0) as f32);", ea(i)), MemorySize::Float64 => format!("sf64(m,{},*st(c,0));", ea(i)), _ => format!("sf80(m,{},*st(c,0));", ea(i)) }; v + p } else { let d = st(0); if d == 0 { p.into() } else { format!("*st(c,{d})=*st(c,0);{p}") } } }
        Fist | Fistp | Fisttp => { let p = if i.mnemonic() == Fist { "" } else { "c.top+=1;" }; let r = if i.mnemonic() == Fisttp { "st(c,0).trunc()" } else { "round0(c)" }; match i.memory_size() { MemorySize::Int16 => format!("{{let v=to16({r});s16(m,{},v);{p}}}", ea(i)), MemorySize::Int32 => format!("{{let v=to32({r});s32(m,{},v);{p}}}", ea(i)), _ => format!("{{let v=to64({r});s64(m,{},v);{p}}}", ea(i)) } }
        Fadd | Faddp | Fiadd => arith("+", false), Fmul | Fmulp | Fimul => arith("*", false), Fsub | Fsubp | Fisub => arith("-", false), Fsubr | Fsubrp | Fisubr => arith("-", true), Fdiv | Fdivp | Fidiv => arith("/", false), Fdivr | Fdivrp | Fidivr => arith("/", true),
        Fchs => "*st(c,0)=-*st(c,0);".into(), Fabs => "*st(c,0)=st(c,0).abs();".into(), Fsqrt => "*st(c,0)=st(c,0).sqrt();".into(),
        Fsin => "*st(c,0)=sin(*st(c,0));c.fsw=0;".into(), Fcos => "*st(c,0)=cos(*st(c,0));c.fsw=0;".into(), Fsincos => "{let v=*st(c,0);*st(c,0)=sin(v);push(c,cos(v));c.fsw=0;}".into(), Fptan => "{let v=*st(c,0);*st(c,0)=v.tan();push(c,1.0);c.fsw=0;}".into(),
        Fpatan => "{let v=st(c,1).atan2(*st(c,0));*st(c,1)=v;c.top+=1;}".into(), Fprem => "fprem(c,false);".into(), Fprem1 => "fprem(c,true);".into(), Frndint => "*st(c,0)=round0(c);".into(), Fscale => "*st(c,0)=scale(*st(c,0),*st(c,1));".into(), F2xm1 => "*st(c,0)=(*st(c,0)*core::f64::consts::LN_2).exp_m1();".into(), Fyl2x => "{let v=*st(c,1)*st(c,0).log2();*st(c,1)=v;c.top+=1;}".into(), Fyl2xp1 => "{let v=*st(c,1)*st(c,0).ln_1p()*core::f64::consts::LOG2_E;*st(c,1)=v;c.top+=1;}".into(), Fxtract => "fxtract(c);".into(),
        Fld1 => push("1.0"), Fldz => push("0.0"), Fldpi => push("core::f64::consts::PI"), Fldl2e => push("core::f64::consts::LOG2_E"), Fldln2 => push("core::f64::consts::LN_2"), Fldlg2 => push("core::f64::consts::LOG10_2"), Fldl2t => push("core::f64::consts::LOG2_10"),
        Fxch => { let k = st(i.op_count() - 1); format!("{{let v=*st(c,0);*st(c,0)=*st(c,{k});*st(c,{k})=v;}}") }
        Fcom | Fcomp | Fucom | Fucomp | Ficom | Ficomp => format!("c.fsw=compare(*st(c,0),{});{}", if mem { val() } else { format!("*st(c,{})", if i.op_count() == 0 { 1 } else { st(i.op_count() - 1) }) }, if matches!(i.mnemonic(), Fcomp | Fucomp | Ficomp) { "c.top+=1;" } else { "" }),
        Fcompp | Fucompp => "c.fsw=compare(*st(c,0),*st(c,1));c.top+=2;".into(), Ftst => "c.fsw=compare(*st(c,0),0.0);".into(), Fxam => "fxam(c);".into(),
        Fcomi | Fcomip | Fucomi | Fucomip => { let mut s = format!("{{let a=*st(c,0);let b=*st(c,{});let u=a.is_nan()|b.is_nan();", st(1)); if fl & C != 0 { s += "cf=a<b||u;" } if fl & Z != 0 { s += "zf=a==b||u;" } if fl & P != 0 { s += "pf=u;" } if fl & (S | O | L) != 0 { s += "bad(c,0);" } if matches!(i.mnemonic(), Fcomip | Fucomip) { s += "c.top+=1;" } s + "}" }
        Fnstsw | Fstsw => if mem { format!("s16(m,{},c.fsw as u16);", ea(i)) } else { "c.eax=c.eax&0xffff0000|c.fsw;".into() },
        Fnstcw | Fstcw => format!("s16(m,{},c.cw as u16);", ea(i)), Fldcw => format!("c.cw=l16(m,{}) as u32;", ea(i)),
        Fninit | Finit => "c.cw=0x37f;c.top=24;".into(), Ffree => "c.top+=1;".into(), Fincstp => "c.top+=1;".into(), Fdecstp => "c.top-=1;".into(),
        _ => unknown(i, stat),
    }
}

pub fn function(x: &Exe, f: &Func, starts: &HashSet<u32>, calls: &mut BTreeSet<u32>, stat: &mut Stat) -> String {
    let n = f.blocks.len(); let succ: Vec<Vec<usize>> = (0..n).map(|b| next(f, b)).collect();
    // which flags are still wanted at the start of each block
    let mut live = vec![0u8; n];
    loop { let mut change = false; for b in (0..n).rev() { let mut l = succ[b].iter().fold(0, |a, &s| a | live[s]); for i in f.blocks[b].code.iter().rev() { l = l & !kills(i) | reads(i) } if l != live[b] { live[b] = l; change = true } } if !change { break } }
    let s = shape(f);
    let mut body: Vec<String> = Vec::with_capacity(n);
    for b in 0..n {
        let mut l = succ[b].iter().fold(0, |a, &s| a | live[s]); let mut v = vec![];
        for i in f.blocks[b].code.iter().rev() { if i.flow_control() != FlowControl::ConditionalBranch && !(i.flow_control() == FlowControl::IndirectBranch && matches!(f.blocks[b].end, End::Table(_))) { v.push(one(x, i, l, starts, calls, stat)) } l = l & !kills(i) | reads(i) }
        v.reverse(); let mut t = v.concat(); t.push('\n'); body.push(t);
    }
    let mut o = format!("#[no_mangle] pub unsafe fn f_{:06x}(c: &mut Cpu, m: *mut u8) {{\n", f.at);
    let all = body.concat() + &f.blocks.iter().filter_map(|b| b.code.last()).map(|i| cond(i.condition_code())).collect::<String>();
    for v in ["cf", "zf", "sf", "of", "pf", "lf"] { if all.contains(v) { write!(o, "let mut {v}=false;").unwrap() } }
    write!(o, "\nenter(c,0x{:x});\n", f.at).unwrap();
    // routines the layer around the game wants to know about: the first gives the pointer's place and only menus ask for it, the second sets the camera
    if let Some(k) = [0x5350c0, 0x515890].iter().position(|a| *a == f.at) { write!(o, "c.seen|={};\n", 1 << k).unwrap() }
    let test = |b: usize| -> String { let i = f.blocks[b].code.last().unwrap(); match i.mnemonic() { Mnemonic::Jecxz => "c.ecx==0".into(), Mnemonic::Loop => "{c.ecx-=1;c.ecx!=0}".into(), Mnemonic::Loope => "{c.ecx-=1;c.ecx!=0&&zf}".into(), Mnemonic::Loopne => "{c.ecx-=1;c.ecx!=0&&!zf}".into(), _ => cond(i.condition_code()).into() } };
    let through = |b: usize| -> String { let i = f.blocks[b].code.last().unwrap(); format!("l32(m,{})", ea(i)) };
    if s.tangled || depth(&s) > 400 {
        stat.tangled += 1;
        o += "let mut at=0u32;loop{match at{\n";
        for &b in &s.order {
            write!(o, "{b}=>{{{}", body[b]).unwrap();
            match &f.blocks[b].end { End::Jump(a) => write!(o, "at={};", f.index[a]).unwrap(), End::Cond(a, e) => write!(o, "at=if {}{{{}}}else{{{}}};", test(b), f.index[a], f.index[e]).unwrap(), End::Table(t) => { write!(o, "at=match {}{{", through(b)).unwrap(); let mut d = HashSet::new(); for a in t { if d.insert(*a) { write!(o, "0x{a:x}=>{},", f.index[a]).unwrap() } } o += "v=>{bad(c,v);return}};" } End::Leave => o += "return;" }
            o += "}\n";
        }
        o += "_=>return}}}\n"; return o;
    }
    struct G<'a> { f: &'a Func, s: &'a Shape, body: &'a [String], test: &'a dyn Fn(usize) -> String, through: &'a dyn Fn(usize) -> String }
    fn tree(g: &G, b: usize, o: &mut String) {
        let mut y: Vec<usize> = g.s.children[b].iter().copied().filter(|&k| g.s.merge[k]).collect(); y.sort_by_key(|&k| std::cmp::Reverse(g.s.number[k]));
        if g.s.header[b] { write!(o, "'l{b}:loop{{\n").unwrap(); within(g, b, &y, o); *o += "}\n" } else { within(g, b, &y, o) }
    }
    fn within(g: &G, b: usize, y: &[usize], o: &mut String) {
        if let Some((&k, rest)) = y.split_first() { write!(o, "'b{k}:{{\n").unwrap(); within(g, b, rest, o); *o += "}\n"; tree(g, k, o); return }
        *o += &g.body[b];
        match &g.f.blocks[b].end {
            End::Leave => *o += "return;\n",
            End::Jump(a) => go(g, b, g.f.index[a], o),
            End::Cond(a, e) => { let (a, e) = (g.f.index[a], g.f.index[e]); if a == e { go(g, b, a, o); return } write!(o, "if {}{{", (g.test)(b)).unwrap(); go(g, b, a, o); *o += "}else{"; go(g, b, e, o); *o += "}\n" }
            End::Table(t) => {
                write!(o, "match {}{{\n", (g.through)(b)).unwrap(); let mut by: Vec<(usize, Vec<u32>)> = vec![];
                for &a in t { let k = g.f.index[&a]; if let Some(e) = by.iter_mut().find(|e| e.0 == k) { if !e.1.contains(&a) { e.1.push(a) } } else { by.push((k, vec![a])) } }
                for (k, v) in by { *o += &v.iter().map(|a| format!("0x{a:x}")).collect::<Vec<_>>().join("|"); *o += "=>{"; go(g, b, k, o); *o += "}\n" }
                *o += "v=>{bad(c,v);return;}}\n"
            }
        }
    }
    fn go(g: &G, from: usize, to: usize, o: &mut String) {
        if g.s.number[to] <= g.s.number[from] { write!(o, "continue 'l{to};").unwrap() } else if g.s.merge[to] { write!(o, "break 'b{to};").unwrap() } else { tree(g, to, o) }
    }
    tree(&G { f, s: &s, body: &body, test: &test, through: &through }, 0, &mut o);
    o += "}\n"; o
}
fn depth(s: &Shape) -> usize {
    let mut d = vec![0usize; s.number.len()]; let mut most = 0;
    for &b in &s.order { let m = s.children[b].iter().filter(|&&k| s.merge[k]).count(); for &k in &s.children[b] { d[k] = d[b] + 1 + m; most = most.max(d[k]) } } most
}
