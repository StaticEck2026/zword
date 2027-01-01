//! The arena of the remix: modelled in Blender (`arena/`), loaded into the chip once and drawn there. Nothing of it is
//! taken from the game. It stands where the game's own stands stood and uses the game's own view.
use glow::*;
pub type M = [[f32; 4]; 4];
/// what the arena looks like at one moment: the view, the time in beats, the home team's two colours, how wild the crowd is, a goal just scored
#[derive(Clone, Copy)] pub struct Hall { pub m: M, pub eye: [f32; 3], pub up: [f32; 3], pub time: f32, pub shirt: [f32; 3], pub trim: [f32; 3], pub wild: f32, pub goal: bool, /** roof and cube, not the stands */ pub top: bool, /** home and away */ pub score: [i16; 2], /** seconds */ pub clock: i16, pub period: i16, pub names: [[u8; 4]; 2] }
/// where the eye is for a view: the point that is nowhere on the screen
pub fn eye(m: &M) -> [f32; 3] {
    let r = |j: usize| [m[0][j], m[1][j], m[2][j], -m[3][j]]; let (a, b, c) = (r(0), r(1), r(3)); let det = |x: [f32; 3], y: [f32; 3], z: [f32; 3]| x[0] * (y[1] * z[2] - y[2] * z[1]) - x[1] * (y[0] * z[2] - y[2] * z[0]) + x[2] * (y[0] * z[1] - y[1] * z[0]);
    let col = |i: usize| [a[i], b[i], c[i]]; let (x, y, z, w) = (col(0), col(1), col(2), col(3)); let d = det(x, y, z); if d == 0.0 { [0.0; 3] } else { [det(w, y, z) / d, det(x, w, z) / d, det(x, y, w) / d] }
}
const HEAD: &str = "#version 300 es\nprecision highp float;precision highp int;precision highp sampler2DArray;uniform mat4 m;uniform vec4 wide;uniform vec3 eye,up,shirt,trim;uniform vec4 now;\n";
/// nothing of the stands may ever hide the ice from the eye: a look that would reach the rink goes through
const OPEN: &str = "void clear(vec3 p){if(now.w>0.5)return;vec3 d=p-eye;if(d.y<0.0){float k=-eye.y/d.y;if(k>1.0){vec2 q=max(abs((eye+d*k).xz)-vec2(1076.0,3836.0),0.0);if(dot(q,q)<921600.0)discard;}}}\n";
const WV: &str = "layout(location=0) in vec3 p;layout(location=1) in float t;layout(location=2) in vec2 u;layout(location=3) in float k;out vec2 uv;out float li;out vec3 at;flat out int tile;void main(){uv=u;li=k;at=p;tile=int(t+0.5);gl_Position=m*vec4(p,1.0);gl_Position.xy=gl_Position.xy*wide.xy+wide.zw*gl_Position.w;}";
const WF: &str = "in vec2 uv;in float li;in vec3 at;flat in int tile;out vec4 o;uniform sampler2DArray s;uniform sampler2D light,live;uniform int x[26];
float letter(vec2 q){ivec2 c=ivec2(floor(q));int n=x[clamp(c.x,0,12)+clamp(c.y,0,1)*13];if(n<0)return 0.0;vec2 g=(vec2(float(n%32),float(14+n/32))+clamp(fract(q),0.03,0.97))/vec2(32.0,16.0);return textureGrad(light,g,dFdx(q)/vec2(32.0,16.0),dFdy(q)/vec2(32.0,16.0)).r;}
void main(){clear(at);
if(tile<20){vec4 c=texture(s,vec3(uv,float(tile)));if(tile==12||tile==10){if(c.a<0.04)discard;}else{if(c.a<0.5)discard;c.a=1.0;}
 if(tile==2||tile==3){vec3 q=mix(shirt,vec3(dot(shirt,vec3(0.33))),0.15);c.rgb=dot(c.rgb,vec3(0.5,0.45,0.25))*(q*1.5+0.10);}
 o=vec4(c.rgb*li,c.a);return;}
if(tile==20){float time=now.x/60.0;float n=floor(time/6.0),f=fract(time/6.0);vec2 q=uv;if(now.w<0.5)q.x=-q.x;float row=mod(n,12.0),old=mod(n+11.0,12.0);float e=smoothstep(0.0,0.16,f);float kind=mod(n,4.0);
 float y=q.y;bool first=kind<1.0?fract(q.x*8.0)<e:kind<2.0?y<e:kind<3.0?fract(q.x)<e:abs(fract(q.x*4.0)-0.5)*2.0<e;if(kind>=1.0&&kind<2.0)y=first?y+1.0-e:y-e;if(kind>=2.0)q.x+=(1.0-e)*0.02;
 float r=first?row:old;if(now.z>0.5)r=mod(floor(time*4.0),2.0)+12.0;
 vec2 g=vec2(fract(q.x),(r+clamp(y,0.02,0.98))/16.0);vec3 c=textureGrad(light,g,dFdx(uv)*vec2(1.0,0.0625),dFdy(uv)*vec2(1.0,0.0625)).rgb;if(now.z>0.5)c=mix(c,trim*c.r+vec3(c.g),0.35);
 vec2 dot2=uv*vec2(1024.0,32.0);float fine=max(fwidth(dot2.x),fwidth(dot2.y));vec2 h=abs(fract(dot2)-0.5);float grid=mix(smoothstep(0.52,0.36,max(h.x,h.y))*0.35+0.65,0.92,clamp(fine*1.6,0.0,1.0));o=vec4(c*grid*1.06*li,1.0);return;}
vec2 e=vec2(1.0-uv.x,uv.y),b=min(e,1.0-e);if(min(b.x,b.y*0.6)<0.012){o=vec4(0.5,0.52,0.56,1.0);return;}
vec3 c;vec2 dd=e*vec2(320.0,200.0);float fine=max(fwidth(dd.x),fwidth(dd.y));
if(e.y>0.70){vec2 q=vec2((e.x-0.03)/0.94*13.0,(e.y-0.715)/0.265*2.0);float l=letter(q);vec3 ink=q.y<1.0?(abs(q.x-6.5)<2.5?vec3(1.0,0.86,0.3):vec3(0.96)):vec3(0.55,0.85,1.0);vec3 back=q.y<1.0&&abs(q.x-6.5)>3.0?(q.x<6.5?shirt*0.55:vec3(0.16,0.18,0.24)):vec3(0.03,0.035,0.05);c=mix(back,ink,l);}
else if(now.z>0.5&&fract(now.x/50.0)<0.5){vec2 q=vec2(e.x,e.y/0.70);c=texture(light,vec2((q.x*0.96+0.02)/8.0,(12.0+clamp((q.y-0.5)*1.3+0.5,0.03,0.97))/16.0)).rgb;c=mix(c,shirt,c.r-c.g);}
else{c=now.y<0.0?mix(shirt,vec3(0.02),e.y):texture(live,vec2(e.x*0.86+0.07,0.98-e.y/0.70*0.96)).rgb*1.12;}
vec2 h=abs(fract(dd)-0.5);o=vec4(c*mix(smoothstep(0.55,0.3,max(h.x,h.y))*0.4+0.6,0.9,clamp(fine*1.6,0.0,1.0)),1.0);}";
const PV: &str = "layout(location=0) in vec3 p;layout(location=1) in vec2 a;layout(location=2) in float k;out vec2 uv;out float li;out vec3 at;
void main(){vec2 c=vec2(float(gl_VertexID&1),float(gl_VertexID>>1));float t=now.x/60.0,r=a.y/256.0,r2=fract(r*7.13),w=now.y;
 float beat=t*(1.6+r2*1.3)+r*40.0;bool lively=r2<w;float pose=lively?(r<0.35+w*0.5?3.0:2.0):(fract(t*0.07+r*9.0)<0.3?1.0:0.0);float hop=lively?abs(sin(beat*3.1))*16.0*w:max(0.0,sin(t*0.9+r*50.0)-0.9)*14.0;float sway=sin(t*(0.5+r2)+r*30.0)*(lively?5.0:1.6);
 vec3 f=eye-p;f.y=0.0;f=normalize(f);vec3 side=vec3(f.z,0.0,-f.x);vec3 rise=normalize(vec3(0.0,1.0,0.0)+up*0.45);float size=3.93*(0.95+0.1*fract(r*13.7));
 at=p+side*((c.x-0.5)*40.0*size+sway*c.y)+rise*(c.y*88.0*size+hop)+f*6.0;uv=vec2((a.x+c.x)/40.0,(pose+1.0-c.y)/4.0);li=k*(0.76+0.2*fract(r*5.7));gl_Position=m*vec4(at,1.0);gl_Position.xy=gl_Position.xy*wide.xy+wide.zw*gl_Position.w;}";
const PF: &str = "in vec2 uv;in float li;in vec3 at;out vec4 o;uniform sampler2D s;void main(){clear(at);vec4 c=texture(s,uv);if(c.a<0.5)discard;if(c.a<0.86)c.rgb*=mix(shirt*1.1+0.02,vec3(0.5),0.06);o=vec4(c.rgb*li,1.0);}";
struct Prog { p: Program, u: Vec<Option<UniformLocation>> }
const U: [&str; 11] = ["m", "wide", "eye", "up", "shirt", "trim", "now", "s", "light", "live", "x[0]"];
pub struct Arena { wall: Prog, man: Prog, va: [VertexArray; 3], n: [i32; 3], tiles: Texture, people: Texture, light: Texture }
impl Arena {
    pub fn new(g: &Context, build: unsafe fn(&Context, &str, &str) -> Program) -> Arena { unsafe {
        let d = miniz_oxide::inflate::decompress_to_vec_zlib(include_bytes!("hall.bin")).unwrap(); let n = |i: usize| u32::from_le_bytes(d[i * 4..][..4].try_into().unwrap()) as usize; let mut p = 24; let mut part = vec![]; for i in 0..6 { part.push(&d[p..p + n(i)]); p += n(i) }
        let prog = |v: &str, f: &str| { let p = build(g, &format!("{HEAD}{v}"), &format!("{HEAD}{OPEN}{f}")); let u = U.iter().map(|n| g.get_uniform_location(p, n)).collect::<Vec<_>>(); g.use_program(Some(p)); for (i, k) in [(7, 0), (8, 1), (9, 2)] { g.uniform_1_i32(u[i].as_ref(), k) } Prog { p, u } };
        let (wall, man) = (prog(WV, WF), prog(PV, PF)); let mut va = vec![]; let mut count = [0; 3];
        for i in 0..3 {
            let a = g.create_vertex_array().unwrap(); g.bind_vertex_array(Some(a)); let b = g.create_buffer().unwrap(); g.bind_buffer(ARRAY_BUFFER, Some(b)); g.buffer_data_u8_slice(ARRAY_BUFFER, part[i], STATIC_DRAW); for k in 0..if i < 2 { 4 } else { 3 } { g.enable_vertex_attrib_array(k) }
            if i < 2 {
                g.vertex_attrib_pointer_f32(0, 3, SHORT, false, 20, 0); g.vertex_attrib_pointer_f32(1, 1, SHORT, false, 20, 6); g.vertex_attrib_pointer_f32(2, 2, FLOAT, false, 20, 8); g.vertex_attrib_pointer_f32(3, 1, FLOAT, false, 20, 16);
                let q = part[i].len() / 80; let x: Vec<u8> = (0..q as u32).flat_map(|k| [0, 1, 2, 0, 2, 3].map(|j| k * 4 + j)).flat_map(|k| k.to_le_bytes()).collect(); let e = g.create_buffer().unwrap(); g.bind_buffer(ELEMENT_ARRAY_BUFFER, Some(e)); g.buffer_data_u8_slice(ELEMENT_ARRAY_BUFFER, &x, STATIC_DRAW); count[i] = q as i32 * 6
            } else { g.vertex_attrib_pointer_f32(0, 3, SHORT, false, 12, 0); g.vertex_attrib_pointer_f32(1, 2, UNSIGNED_BYTE, false, 12, 6); g.vertex_attrib_pointer_f32(2, 1, FLOAT, false, 12, 8); for k in 0..3 { g.vertex_attrib_divisor(k, 1) } count[i] = part[i].len() as i32 / 12 }
            va.push(a)
        }
        g.bind_vertex_array(None);
        let tex = |kind: u32, w: i32, h: i32, deep: i32, d: &[u8]| { let t = g.create_texture().unwrap(); g.bind_texture(kind, Some(t)); let px = PixelUnpackData::Slice(Some(d)); if deep > 0 { g.tex_image_3d(kind, 0, RGBA8 as i32, w, h, deep, 0, RGBA, UNSIGNED_BYTE, px) } else { g.tex_image_2d(kind, 0, RGBA8 as i32, w, h, 0, RGBA, UNSIGNED_BYTE, px) } g.generate_mipmap(kind); for (k, v) in [(TEXTURE_MIN_FILTER, LINEAR_MIPMAP_LINEAR), (TEXTURE_MAG_FILTER, LINEAR)] { g.tex_parameter_i32(kind, k, v as i32) } t };
        let (tiles, people, light) = (tex(TEXTURE_2D_ARRAY, 128, 128, 15, part[3]), tex(TEXTURE_2D, 1600, 352, 0, part[4]), tex(TEXTURE_2D, 1024, 512, 0, part[5])); g.bind_texture(TEXTURE_2D, Some(people)); g.tex_parameter_i32(TEXTURE_2D, TEXTURE_MAX_LEVEL, 3); for t in [people, light] { g.bind_texture(TEXTURE_2D, Some(t)); g.tex_parameter_i32(TEXTURE_2D, TEXTURE_WRAP_T, CLAMP_TO_EDGE as i32) }
        g.bind_texture(TEXTURE_2D, None); g.bind_texture(TEXTURE_2D_ARRAY, None); Arena { wall, man, va: [va[0], va[1], va[2]], n: count, tiles, people, light }
    } }
    /// into the picture that is being drawn; `live` is what the screens of the cube show
    pub fn draw(&self, g: &Context, h: &Hall, wide: [f32; 4], live: Option<Texture>) { unsafe {
        // two lines of thirteen letters for the cube: teams and goals, the third and the clock
        let c = h.clock.max(0) as i32; let n = |t: [u8; 4]| String::from_utf8_lossy(&t[..3]).to_string(); let g2 = |a: i16| if a > 9 { a.min(99).to_string() } else { format!(" {a}") };
        let line = format!("{:3} {:>2}-{:<2} {:3}{:<4}   {:>6}", n(h.names[0]), g2(h.score[0]), h.score[1], n(h.names[1]), ["1ST", "2ND", "3RD", "OT"][h.period.clamp(0, 3) as usize], format!("{}:{:02}", c / 60, c % 60));
        let mut text = [-1i32; 26]; for (o, b) in text.iter_mut().zip(line.bytes()) { *o = match b { b'0'..=b'9' => b as i32 - 48, b':' => 10, b'-' => 11, b'A'..=b'Z' => b as i32 - 53, _ => -1 } }
        g.disable(BLEND); g.disable(POLYGON_OFFSET_FILL); g.depth_range_f32(0.0, 1.0); g.depth_mask(true); g.clear_depth_f32(1.0); g.clear(DEPTH_BUFFER_BIT); g.enable(DEPTH_TEST); g.depth_func(LEQUAL);
        let set = |q: &Prog| { g.use_program(Some(q.p)); let u = |i: usize| q.u[i].as_ref(); g.uniform_matrix_4_f32_slice(u(0), false, &h.m.concat()); g.uniform_4_f32_slice(u(1), &wide); g.uniform_3_f32_slice(u(2), &h.eye); g.uniform_3_f32_slice(u(3), &h.up); g.uniform_3_f32_slice(u(4), &h.shirt); g.uniform_3_f32_slice(u(5), &h.trim); g.uniform_1_i32_slice(u(10), &text); g.uniform_4_f32(u(6), h.time, if live.is_none() { -1.0 } else { h.wild }, h.goal as u32 as f32, h.top as u32 as f32) };
        for i in 0..3 { g.active_texture(TEXTURE0 + i); g.bind_sampler(i, None) }
        g.active_texture(TEXTURE1); g.bind_texture(TEXTURE_2D, Some(self.light)); g.active_texture(TEXTURE2); g.bind_texture(TEXTURE_2D, live.or(Some(self.light))); g.active_texture(TEXTURE0); g.bind_texture(TEXTURE_2D_ARRAY, Some(self.tiles));
        if !h.top { set(&self.man); g.bind_texture(TEXTURE_2D, Some(self.people)); g.bind_vertex_array(Some(self.va[2])); g.draw_arrays_instanced(TRIANGLE_STRIP, 0, 4, self.n[2]) }
        set(&self.wall); g.enable(BLEND); g.blend_func(SRC_ALPHA, ONE_MINUS_SRC_ALPHA); let i = h.top as usize; g.bind_vertex_array(Some(self.va[i])); g.draw_elements(TRIANGLES, self.n[i], UNSIGNED_INT, 0);
        g.disable(BLEND); g.clear(DEPTH_BUFFER_BIT); for i in 0..3 { g.active_texture(TEXTURE0 + i); g.bind_texture(TEXTURE_2D, None); } g.bind_texture(TEXTURE_2D_ARRAY, None); g.active_texture(TEXTURE0);
    } }
}
