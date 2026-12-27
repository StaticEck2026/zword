//! Direct3D 8's fixed ways of lighting and mixing textures, and its small programs, as GLSL.
use std::fmt::Write;
#[derive(Clone, PartialEq, Eq, Hash, Default, Debug)]
pub struct Stage { pub color: [u32; 4], pub alpha: [u32; 4], pub temp: bool, pub coord: u32, pub gen: u32, pub ttf: u32, pub kind: u8, pub bias: bool }
#[derive(Clone, PartialEq, Eq, Hash, Default, Debug)]
pub struct Key {
    pub vs: u32, pub ps: u32, pub fvf: u32, pub stages: Vec<Stage>, pub kinds: [u8; 4], pub lights: Vec<u8>, pub lit: bool, pub specular: bool, pub sources: [u32; 4], pub normalize: bool, pub local: bool, pub fog: u32, pub fogv: u32, pub ranged: bool, pub test: u32, pub flat: bool, pub sprite: bool, pub points: bool, pub blend: u32, pub oned: u32,
}
/// where things are in a vertex of a given kind: (attribute, place, how many numbers, kind: 0 float, 1 colour)
pub fn layout(fvf: u32) -> (Vec<(u32, u32, i32, u32)>, u32) {
    let mut v = vec![]; let mut o = 0;
    match fvf & 0xe { 2 => { v.push((0, 0, 3, 0)); o = 12 } 4 => { v.push((0, 0, 4, 0)); o = 16 } k if k >= 6 => { let n = (k - 4) / 2; v.push((0, 0, 3, 0)); let ind = fvf & 0x1000 != 0; let f = if ind { n - 1 } else { n }; if f > 0 { v.push((1, 12, f.min(4) as i32, 0)) } if ind { v.push((9, 12 + 4 * f, 4, 2)) } o = 12 + 4 * n } _ => {} }
    if fvf & 0x10 != 0 { v.push((2, o, 3, 0)); o += 12 } if fvf & 0x20 != 0 { v.push((10, o, 1, 0)); o += 4 } if fvf & 0x40 != 0 { v.push((3, o, 4, 1)); o += 4 } if fvf & 0x80 != 0 { v.push((4, o, 4, 1)); o += 4 }
    for k in 0..(fvf >> 8 & 15) { let n = [2, 3, 4, 1][(fvf >> (16 + 2 * k) & 3) as usize]; if k < 4 { v.push((5 + k, o, n, 0)) } o += 4 * n as u32 } (v, o)
}
pub const HEAD: &str = "#version 300 es\nprecision highp float;precision highp int;\n";
fn varyings(k: &Key, dir: &str) -> String { format!("{0}{dir} vec4 c0;{0}{dir} vec4 c1;{dir} vec4 t0;{dir} vec4 t1;{dir} vec4 t2;{dir} vec4 t3;{dir} float fg;\n", if k.flat { "flat " } else { "" }) }
/// u: 0-3 world·view·projection, 4-7 world·view, 8-23 texture matrices, 24-27 material diffuse ambient specular glow, 28 power, 29 ambient light, 30 screen, 31 fog, 32 fog colour, 33 factor, 34 test, half a pixel, 35 point size, 36.. lights
pub fn vertex(k: &Key) -> String {
    let mut s = String::from(HEAD); s += &varyings(k, "out"); s += "uniform vec4 u[84];\n";
    let has = |b: u32| k.fvf & b != 0; let rhw = k.fvf & 0xe == 4;
    s += "layout(location=0) in vec4 aP;layout(location=1) in vec4 aB;layout(location=2) in vec3 aN;layout(location=3) in vec4 aC;layout(location=4) in vec4 aS;layout(location=5) in vec4 aT0;layout(location=6) in vec4 aT1;layout(location=7) in vec4 aT2;layout(location=8) in vec4 aT3;layout(location=9) in vec4 aI;layout(location=10) in float aZ;\n";
    if k.blend > 0 { s += "uniform vec4 w[12];\n" }
    s += "void main(){\n";
    if rhw { s += "float iw=aP.w!=0.0?1.0/aP.w:1.0;vec4 p=vec4((aP.x+0.5)*u[30].x-1.0+u[34].w,(aP.y+0.5)*u[30].y-1.0,aP.z*2.0-1.0,1.0);gl_Position=p*iw;vec3 e=vec3(0.0,0.0,iw);vec3 n=vec3(0.0);\n" }
    else {
        s += "vec4 q=vec4(aP.xyz,1.0);\nvec3 e=vec3(dot(q,u[4]),dot(q,u[5]),dot(q,u[6]));vec4 h=vec4(dot(q,u[0]),dot(q,u[1]),dot(q,u[2]),dot(q,u[3]));\n";
        s += if has(0x10) { "vec3 n=vec3(dot(aN,u[4].xyz),dot(aN,u[5].xyz),dot(aN,u[6].xyz));\n" } else { "vec3 n=vec3(0.0);\n" };
        if k.blend > 0 { // more than one bone: w holds the further world·view matrices, u[0..3] then only the projection
            s += "float left=1.0;vec3 e2=vec3(0.0);vec3 n2=vec3(0.0);\n"; for b in 0..k.blend { let c = ["x", "y", "z"][b as usize]; let m = |r: u32| if b == 0 { format!("u[{}]", 4 + r) } else { format!("w[{}]", 3 * (b - 1) + r) }; write!(s, "left-=aB.{c};e2+=aB.{c}*vec3(dot(q,{0}),dot(q,{1}),dot(q,{2}));n2+=aB.{c}*vec3(dot(aN,{0}.xyz),dot(aN,{1}.xyz),dot(aN,{2}.xyz));\n", m(0), m(1), m(2)).unwrap() }
            let m = |r: u32| format!("w[{}]", 3 * (k.blend - 1) + r); write!(s, "e2+=left*vec3(dot(q,{0}),dot(q,{1}),dot(q,{2}));n2+=left*vec3(dot(aN,{0}.xyz),dot(aN,{1}.xyz),dot(aN,{2}.xyz));e=e2;n=n2;vec4 eq=vec4(e,1.0);h=vec4(dot(eq,u[0]),dot(eq,u[1]),dot(eq,u[2]),dot(eq,u[3]));\n", m(0), m(1), m(2)).unwrap()
        }
        if k.normalize { s += "n=dot(n,n)>0.0?normalize(n):n;\n" }
        s += "gl_Position=vec4(h.x+h.w*u[34].y,-h.y+h.w*u[34].z,2.0*h.z-h.w,h.w);\n";
    }
    s += if has(0x40) { "vec4 cd=aC.zyxw;" } else { "vec4 cd=vec4(1.0);" }; s += if has(0x80) { "vec4 cs=aS.zyxw;\n" } else { "vec4 cs=vec4(0.0);\n" };
    if k.lit && !rhw {
        let src = |v: u32, m: &str| match v { 1 if has(0x40) => "cd".to_string(), 2 if has(0x80) => "cs".to_string(), _ => m.to_string() };
        write!(s, "vec4 md={};vec4 ma={};vec4 ms={};vec4 me={};vec3 la=u[29].rgb;vec3 ld=vec3(0.0);vec3 ls=vec3(0.0);\n", src(k.sources[0], "u[24]"), src(k.sources[1], "u[25]"), src(k.sources[2], "u[26]"), src(k.sources[3], "u[27]")).unwrap();
        s += if k.local { "vec3 v=normalize(-e);\n" } else { "vec3 v=vec3(0.0,0.0,-1.0);\n" };
        for (i, t) in k.lights.iter().enumerate() {
            let b = 36 + 6 * i; s += "{";
            if *t == 3 { write!(s, "vec3 l=-u[{}].xyz;float at=1.0;", b + 4).unwrap() } else {
                write!(s, "vec3 l=u[{}].xyz-e;float d=length(l);l/=max(d,1e-6);float at=d>u[{}].w?0.0:1.0/max(u[{}].x+u[{2}].y*d+u[{2}].z*d*d,1e-6);", b + 3, b + 3, b + 5).unwrap();
                if *t == 2 { write!(s, "float r=dot(-l,u[{}].xyz);at*=r<=u[{}].y?0.0:r>=u[{1}].x?1.0:pow(clamp((r-u[{1}].y)/(u[{1}].x-u[{1}].y),0.0,1.0),u[{0}].w);", b + 4, 10000).unwrap(); let t = s.replace("u[10000].x", &format!("u[{b}].w")).replace("u[10000].y", &format!("u[{}].w", b + 1)); s = t }
            }
            write!(s, "la+=at*u[{}].rgb;float nl=max(dot(n,l),0.0);ld+=at*nl*u[{}].rgb;", b + 2, b).unwrap();
            if k.specular { write!(s, "if(nl>0.0){{vec3 hv=normalize(l+v);float nh=max(dot(n,hv),0.0);ls+=at*pow(nh,max(u[28].x,1e-4))*u[{}].rgb;}}", b + 1).unwrap() } s += "}\n";
        }
        s += "c0=clamp(vec4(me.rgb+ma.rgb*la+md.rgb*ld,md.a),0.0,1.0);c1=clamp(vec4(ms.rgb*ls,cs.a),0.0,1.0);\n";
    } else { s += "c0=cd;c1=cs;\n" }
    for j in 0..4 {
        let Some(g) = k.stages.get(j) else { write!(s, "t{j}={};", if j < 4 && k.ps != 0 { format!("aT{j}") } else { "vec4(0.0,0.0,0.0,1.0)".into() }).unwrap(); continue };
        let n = if (g.coord as usize) < 4 && g.coord < (k.fvf >> 8 & 15) { [2, 3, 4, 1][(k.fvf >> (16 + 2 * g.coord) & 3) as usize] } else { 0 };
        let base = match g.gen { 1 => "vec4(n,1.0)".to_string(), 2 => "vec4(e,1.0)".into(), 3 => "vec4(reflect(normalize(e),n),1.0)".into(), _ => match n { 0 => "vec4(0.0,0.0,0.0,1.0)".into(), 1 => format!("vec4(aT{}.x,1.0,0.0,0.0)", g.coord), 2 => format!("vec4(aT{}.xy,1.0,0.0)", g.coord), 3 => format!("vec4(aT{}.xyz,1.0)", g.coord), _ => format!("aT{}", g.coord) } };
        if g.ttf & 0xff != 0 && !rhw { let b = 8 + 4 * j; write!(s, "{{vec4 x={base};t{j}=vec4(dot(x,u[{b}]),dot(x,u[{}]),dot(x,u[{}]),dot(x,u[{}]));}}", b + 1, b + 2, b + 3).unwrap() } else { write!(s, "t{j}={base};").unwrap() }
        if g.ttf & 0x100 != 0 { let c = match g.ttf & 0xff { 2 => "y", 3 => "z", 4 => "w", _ => match n { 3 => "z", 4 => "w", _ => "w" } }; write!(s, "t{j}.w=t{j}.{c};").unwrap() } else { write!(s, "t{j}.w=1.0;").unwrap() }
    }
    if k.fog == 0 && k.fogv != 0 && !rhw { write!(s, "float fd={};fg=clamp({},0.0,1.0);\n", if k.ranged { "length(e)" } else { "abs(e.z)" }, curve(k.fogv, "fd")).unwrap() } else if k.fog != 0 { s += "fg=abs(e.z);\n" } else { s += "fg=cs.a;\n" }
    if k.points { s += if has(0x20) { "gl_PointSize=aZ" } else { "gl_PointSize=u[35].x" }; s += "*(u[35].w>0.0?u[30].w*sqrt(1.0/max(u[31].w+u[35].y*length(e)+u[35].z*dot(e,e),1e-6)):1.0);\n" }
    s + "}\n"
}
fn curve(m: u32, d: &str) -> String { match m { 1 => format!("exp(-{d}*u[31].z)"), 2 => format!("exp(-({d}*u[31].z)*({d}*u[31].z))"), _ => format!("(u[31].y-{d})/(u[31].y-u[31].x)") } }
fn ending(k: &Key) -> String {
    let mut s = String::new();
    match k.test { 0 | 8 => {} 1 => s += "discard;", t => { let c = ["", "", ">=", "!=", ">", "<=", "==", "<"][t as usize]; write!(s, "if(floor(cur.a*255.0+0.5){c}u[34].x)discard;").unwrap() } }
    if k.fog != 0 { write!(s, "cur.rgb=mix(u[32].rgb,cur.rgb,clamp({},0.0,1.0));", curve(k.fog, "fg")).unwrap() } else if k.fogv != 0 { s += "cur.rgb=mix(u[32].rgb,cur.rgb,clamp(fg,0.0,1.0));" }
    if let Ok(v) = std::env::var("SHOW") { s += &v }
    s + "o=cur;}\n"
}
fn sampler(k: &[u8]) -> String { k.iter().enumerate().filter(|x| *x.1 != 0).map(|(i, t)| format!("uniform sampler{} s{i};", if *t == 2 { "Cube" } else { "2D" })).collect() }
pub fn fragment(k: &Key) -> String {
    let mut s = String::from(HEAD); s += &varyings(k, "in"); s += "uniform vec4 u[84];uniform vec4 b[4];out vec4 o;\n"; let kinds: Vec<u8> = k.stages.iter().map(|x| x.kind).collect(); s += &sampler(&kinds);
    s += "void main(){vec4 cur=c0;vec4 tmp=vec4(0.0);vec2 bump=vec2(0.0);\n";
    for (j, g) in k.stages.iter().enumerate() {
        let c = if k.sprite { "gl_PointCoord".to_string() } else if g.ttf & 0x100 != 0 && g.kind == 1 { format!("(t{j}.xy/t{j}.w)") } else { format!("t{j}.xy") };
        match g.kind { 0 => write!(s, "vec4 x{j}=vec4(0.0,0.0,0.0,1.0);").unwrap(), 2 => write!(s, "vec4 x{j}=texture(s{j},t{j}.xyz);").unwrap(), _ => write!(s, "vec4 x{j}=texture(s{j},{c}+bump{});", if g.bias { format!(",b[{j}].z") } else { String::new() }).unwrap() }
        s += "bump=vec2(0.0);";
        if g.color[0] == 22 || g.color[0] == 23 { write!(s, "bump=vec2(dot(x{j}.xy,b[{j}].xy),0.0);\n").unwrap(); continue }
        let arg = |a: u32| { let b = match a & 15 { 0 => "c0".to_string(), 1 => "cur".into(), 2 => format!("x{j}"), 3 => "u[33]".into(), 4 => "c1".into(), _ => "tmp".into() }; let b = if a & 0x20 != 0 { format!("{b}.aaaa") } else { b }; if a & 0x10 != 0 { format!("(1.0-{b})") } else { b } };
        let op = |v: &[u32; 4], alpha: bool| { let (a, b, z) = (arg(v[1]), arg(v[2]), arg(v[3])); let m = |f: String| format!("mix({b},{a},{f})"); match v[0] { 2 => a, 3 => b, 4 => format!("{a}*{b}"), 5 => format!("{a}*{b}*2.0"), 6 => format!("{a}*{b}*4.0"), 7 => format!("{a}+{b}"), 8 => format!("{a}+{b}-0.5"), 9 => format!("({a}+{b}-0.5)*2.0"), 10 => format!("{a}-{b}"), 11 => format!("{a}+{b}-{a}*{b}"), 12 => m("c0.a".into()), 13 => m(format!("x{j}.a")), 14 => m("u[33].a".into()), 15 => format!("{a}+{b}*(1.0-x{j}.a)"), 16 => m("cur.a".into()), 18 => format!("{a}+{a}.a*{b}"), 19 => format!("{a}*{b}+{a}.a"), 20 => format!("(1.0-{a}.a)*{b}+{a}"), 21 => format!("(1.0-{a})*{b}+{a}.a"), 24 => format!("vec4(dot({a}.rgb-0.5,{b}.rgb-0.5)*4.0)"), 25 => format!("{z}+{a}*{b}"), 26 => format!("mix({b},{a},{z})"), _ => if alpha { "cur".into() } else { a } } };
        // a stage that wants a texture where there is none lets through what it was given
        let lacks = |v: &[u32; 4]| g.kind == 0 && { let t = |k: usize| v[k] & 15 == 2; match v[0] { 2 => t(1), 3 => t(2), 13 | 15 => true, 25 | 26 => t(1) || t(2) || t(3), _ => t(1) || t(2) } };
        let op = |v: &[u32; 4], alpha: bool| if lacks(v) { "cur".to_string() } else { op(v, alpha) };
        let (x, y) = (op(&g.color, false), if g.color[0] == 24 { String::new() } else { op(&g.alpha, true) }); let to = if g.temp { "tmp" } else { "cur" };
        if y.is_empty() { write!(s, "{to}=clamp({x},0.0,1.0);\n").unwrap() } else if g.alpha[0] == 1 { write!(s, "{to}.rgb=clamp(({x}).rgb,0.0,1.0);\n").unwrap() } else { write!(s, "{{vec4 r=clamp({x},0.0,1.0);float al=clamp(({y}).a,0.0,1.0);{to}=vec4(r.rgb,al);}}\n").unwrap() }
    }
    if k.specular { s += "cur.rgb=clamp(cur.rgb+c1.rgb,0.0,1.0);" }
    s + &ending(k)
}
fn mask(t: u32) -> String { let m = t >> 16 & 15; if m == 15 || m == 0 { String::new() } else { ".".to_string() + &"xyzw".chars().enumerate().filter(|(i, _)| m >> i & 1 != 0).map(|x| x.1).collect::<String>() } }
fn swizzle(t: u32) -> String { let w = t >> 16 & 255; if w == 0xe4 { String::new() } else { ".".to_string() + &(0..4).map(|i| ['x', 'y', 'z', 'w'][(w >> (2 * i) & 3) as usize]).collect::<String>() } }
fn modified(t: u32, b: String) -> String { let b = format!("{b}{}", swizzle(t)); match t >> 24 & 15 { 1 => format!("(-{b})"), 2 => format!("({b}-0.5)"), 3 => format!("(0.5-{b})"), 4 => format!("(2.0*{b}-1.0)"), 5 => format!("(1.0-2.0*{b})"), 6 => format!("(1.0-{b})"), 7 => format!("(2.0*{b})"), 8 => format!("(-2.0*{b})"), _ => b } }
fn operands(op: u32) -> usize { match op { 1 | 6 | 7 | 14..=16 | 19 | 66..=70 | 78 | 79 => 2, 4 | 18 | 80 | 88 => 4, 81 => 5, 0 | 64 | 65 => 1, _ => 3 } }
/// a pixel program (version 1.1 to 1.3)
pub fn pixel(code: &[u32], k: &Key) -> String {
    let mut s = String::from(HEAD); s += &varyings(k, "in"); s += "uniform vec4 u[84];uniform vec4 b[4];uniform vec4 pc[8];out vec4 o;\n"; s += &sampler(&k.kinds);
    let mut defs = std::collections::HashMap::new(); let mut body = String::new(); let mut i = 1;
    while i < code.len() {
        let t = code[i]; if t == 0xffff { break } if t & 0xffff == 0xfffe { i += 1 + (t >> 16) as usize; continue }
        let op = t & 0xffff; let n = if op == 66 { 1 } else { operands(op) }; let a = &code[i + 1..(i + 1 + n).min(code.len())]; i += 1 + n; let d = (a.first().copied().unwrap_or(0) & 0x7ff) as usize;
        let src = |k: usize| { let t = a[k]; let r = t & 0x7ff; modified(t, match t >> 28 & 7 { 0 => format!("r{r}"), 1 => format!("c{r}"), 2 => format!("k{r}"), _ => format!("x{r}") }) };
        if op == 81 { defs.insert(d, format!("vec4({:?},{:?},{:?},{:?})", f32::from_bits(a[1]), f32::from_bits(a[2]), f32::from_bits(a[3]), f32::from_bits(a[4]))); continue }
        let tex = |d: usize, c: String| match k.kinds[d] { 0 => "vec4(0.0,0.0,0.0,1.0)".into(), 2 => format!("texture(s{d},t{d}.xyz)"), _ => format!("texture(s{d},{c})") };
        if (64..80).contains(&op) && op < 78 { let v = match op { 64 => format!("vec4(clamp(t{d}.xyz,0.0,1.0),1.0)"), 66 => tex(d, format!("t{d}.xy")), 67 | 68 => { let q = a[1] & 7; tex(d, format!("t{d}.xy+vec2(b[{d}].x*x{q}.x+b[{d}].w*x{q}.y,b[{d}].y*x{q}.x+b[{d}].z*x{q}.y)")) } 69 => tex(d, format!("x{}.wx", a[1] & 7)), 70 => tex(d, format!("x{}.yz", a[1] & 7)), 65 => { write!(body, "if(any(lessThan(t{d}.xyz,vec3(0.0))))discard;").unwrap(); continue } _ => { eprintln!("pixel program: {op} not known"); "vec4(1.0,0.0,1.0,1.0)".into() } }; write!(body, "x{d}={v};\n").unwrap(); continue }
        if op == 0 { continue }
        let e = match op { 1 => src(1), 2 => format!("{}+{}", src(1), src(2)), 3 => format!("{}-{}", src(1), src(2)), 4 => format!("{}*{}+{}", src(1), src(2), src(3)), 5 => format!("{}*{}", src(1), src(2)), 8 => format!("vec4(dot({}.xyz,{}.xyz))", paren(src(1)), paren(src(2))), 9 => format!("vec4(dot({},{}))", src(1), src(2)), 18 => format!("mix({},{},{})", src(3), src(2), src(1)), 80 => format!("mix({},{},step(0.5000001,{}))", src(3), src(2), src(1)), 88 => format!("mix({},{},step(0.0,{}))", src(3), src(2), src(1)), _ => { eprintln!("pixel program: {op} not known"); "vec4(1.0,0.0,1.0,1.0)".into() } };
        let sh = a[0] >> 24 & 15; let e = match sh { 1 => format!("({e})*2.0"), 2 => format!("({e})*4.0"), 15 => format!("({e})*0.5"), 14 => format!("({e})*0.25"), _ => e }; let e = if a[0] >> 20 & 1 != 0 { format!("clamp({e},0.0,1.0)") } else { format!("({e})") };
        let to = format!("{}{d}", if a[0] >> 28 & 7 == 3 { "x" } else { "r" }); let mk = mask(a[0]); write!(body, "{to}{mk}={};\n", if mk.is_empty() { e } else { format!("{e}{mk}") }).unwrap();
    }
    s += "void main(){vec4 r0=vec4(0.0),r1=vec4(0.0),x0=vec4(0.0),x1=vec4(0.0),x2=vec4(0.0),x3=vec4(0.0);"; for j in 0..8 { write!(s, "vec4 k{j}={};", defs.get(&j).cloned().unwrap_or(format!("pc[{j}]"))).unwrap() }
    s += &body; s += "vec4 cur=clamp(r0,0.0,1.0);\n"; s + &ending(k)
}
fn paren(s: String) -> String { if s.contains('.') && !s.starts_with('(') { format!("({s})") } else { s } }
/// a vertex program (version 1.0 and 1.1)
pub fn program(code: &[u32], regs: &[(u32, u32)], k: &Key) -> String {
    let mut s = String::from(HEAD); s += &varyings(k, "out"); s += "uniform vec4 u[84];uniform vec4 vc[96];\n"; for (r, t) in regs { write!(s, "layout(location={r}) in vec4 a{r};{}", if *t == 4 { format!("\n#define v{r} a{r}.zyxw\n") } else { format!("\n#define v{r} a{r}\n") }).unwrap() }
    s += "void main(){vec4 r0=vec4(0.0),r1=r0,r2=r0,r3=r0,r4=r0,r5=r0,r6=r0,r7=r0,r8=r0,r9=r0,r10=r0,r11=r0;vec4 P=vec4(0.0),D0=vec4(1.0),D1=vec4(0.0),T0=vec4(0.0,0.0,0.0,1.0),T1=T0,T2=T0,T3=T0,T4=T0,T5=T0,T6=T0,T7=T0;float F=1.0,Z=1.0;int A=0;\n"; let mut i = 1; let mut fog = false;
    while i < code.len() {
        let t = code[i]; if t == 0xffff { break } if t & 0xffff == 0xfffe { i += 1 + (t >> 16) as usize; continue } let op = t & 0xffff; let n = operands(op); let a = &code[i + 1..(i + 1 + n).min(code.len())]; i += 1 + n; if op == 0 || a.is_empty() { continue }
        if op == 81 { write!(s, "/* constant {} */", a[0] & 0x7ff).unwrap(); continue }
        let raw = |t: u32, off: u32| { let r = (t & 0x7ff) + off; match t >> 28 & 7 { 0 => format!("r{r}"), 1 => format!("v{r}"), 2 => if t >> 13 & 1 != 0 { format!("vc[clamp(A+{r},0,95)]") } else { format!("vc[{r}]") }, _ => "vec4(float(A))".into() } }; let src = |k: usize| modified(a[k], format!("({})", raw(a[k], 0)));
        let row = |k: usize, o: u32| modified(a[k], format!("({})", raw(a[k], o))); let x = |k: usize| format!("({}).x", src(k)); let w = |k: usize| format!("({}).w", src(k));
        let e = match op { 1 => src(1), 2 => format!("{}+{}", src(1), src(2)), 3 => format!("{}-{}", src(1), src(2)), 4 => format!("{}*{}+{}", src(1), src(2), src(3)), 5 => format!("{}*{}", src(1), src(2)), 6 => format!("vec4({0}==0.0?1e30:1.0/{0})", w(1).replace(").w", ").x")), 7 => format!("vec4(inversesqrt(max(abs({}),1e-30)))", x(1)), 8 => format!("vec4(dot(({}).xyz,({}).xyz))", src(1), src(2)), 9 => format!("vec4(dot({},{}))", src(1), src(2)), 10 => format!("min({},{})", src(1), src(2)), 11 => format!("max({},{})", src(1), src(2)), 12 => format!("vec4(lessThan({},{}))", src(1), src(2)), 13 => format!("vec4(greaterThanEqual({},{}))", src(1), src(2)), 14 | 78 => format!("vec4(exp2(floor({0})),fract({0}),exp2({0}),1.0)", x(1)), 15 | 79 => format!("vec4(log2(max(abs({}),1e-30)))", x(1)), 16 => format!("vec4(1.0,max({0},0.0),{0}>0.0?pow(max(({1}).y,0.0),clamp(({1}).w,-127.9,127.9)):0.0,1.0)", x(1), src(1)), 17 => format!("vec4(1.0,({0}).y*({1}).y,({0}).z,({1}).w)", src(1), src(2)), 18 => format!("mix({},{},{})", src(3), src(2), src(1)), 19 => format!("fract({})", src(1)),
            20..=24 => { let (c, r) = [(4, 4), (4, 3), (3, 4), (3, 3), (3, 2)][op as usize - 20]; let v: Vec<String> = (0..4).map(|j| if j < r { if c == 4 { format!("dot({},{})", src(1), row(2, j)) } else { format!("dot(({}).xyz,({}).xyz)", src(1), row(2, j)) } } else { "0.0".into() }).collect(); format!("vec4({})", v.join(",")) } _ => { eprintln!("vertex program: {op} not known"); "vec4(0.0)".into() } };
        let (kind, r) = (a[0] >> 28 & 7, a[0] & 0x7ff); if kind == 3 { write!(s, "A=int(floor(({e}).x));\n").unwrap(); continue } if kind == 4 && r > 0 { if r == 1 { fog = true } write!(s, "{}=({e}).x;\n", if r == 1 { "F" } else { "Z" }).unwrap(); continue }
        let to = match kind { 0 => format!("r{r}"), 4 => "P".into(), 5 => format!("D{r}"), _ => format!("T{r}") }; let m = mask(a[0]); write!(s, "{to}{m}={};\n", if m.is_empty() { e } else { format!("({e}){m}") }).unwrap();
    }
    s += "gl_Position=vec4(P.x+P.w*u[34].y,-P.y+P.w*u[34].z,2.0*P.z-P.w,P.w);c0=clamp(D0,0.0,1.0);c1=clamp(D1,0.0,1.0);t0=T0;t1=T1;t2=T2;t3=T3;t0.w=t1.w=t2.w=t3.w=1.0;"; s += if k.fog != 0 { "fg=P.w;" } else if fog { "fg=F;" } else { "fg=1.0;" }; if k.points { s += "gl_PointSize=Z;" } s + "}\n"
}
