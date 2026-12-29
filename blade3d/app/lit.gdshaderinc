// the light was worked out in Blender and lies in the corners of the faces, half as strong as it is
vec3 tone(vec3 c){ float m=max(c.r,max(c.g,c.b)); if(m<0.76)return c; float d=1.0-0.76; float n=1.0-d*d/(m+d-0.76); return mix(c*n/m,vec3(n),1.0-1.0/(0.15*(m-n)+1.0)); }
global uniform float house; // how bright the hall is: 1, less while the coloured lights go round
global uniform vec4 beam_a; // two pairs of coloured lights on the ice: x z of each
global uniform vec4 beam_b;
global uniform vec4 beam_col; // their colour, and how strong
global uniform vec4 alarm; // the red light behind a goal: where, how strong, which way it looks
global uniform float shadow; // how dark the shadows are, 1 is the standard
global uniform vec4 ledglow; // the colour of the boards round the rink, and how strong
global uniform float lamps; // the lamps shine in whatever is smooth: 1 or 0
// what a mirror at p shows of the lamps under the roof when it looks along r
float roof(vec3 p, vec3 r, float soft){
	if (r.y < 0.04) return 0.0;
	vec2 h = p.xz + r.xz * ((21.34 - p.y) / r.y); float cx = clamp(round(h.x / 5.5), -5.0, 5.0); float ay = abs(h.y); float cy = ay < 10.75 ? 6.5 : 15.0;
	if (abs(cx) < 0.5 || (abs(cx) < 1.5 && cy < 8.0)) return 0.0;
	vec2 d = max(abs(vec2(h.x - cx * 5.5, ay - cy)) - vec2(0.68, 0.28), 0.0); return exp(-dot(d, d) / (soft * soft));
}
float pool(vec2 p, vec2 c){ vec2 d = p - c; float l = length(d); return smoothstep(3.7, 2.7, l) * (0.75 + 0.25 * smoothstep(0.0, 2.7, l)); }
vec3 turning(vec2 p){ if (alarm.y < 0.01) return vec3(0.0); vec2 d = p - vec2(alarm.x, 0.0); float l = length(d); float s = abs(dot(d / max(l, 0.1), vec2(cos(alarm.z), sin(alarm.z)))); return vec3(1.25, 0.05, 0.04) * alarm.y * (0.16 + 1.0 * pow(s, 9.0)) * exp(-l * 0.085); }
vec3 beams(vec2 p){ if (beam_col.a < 0.01) return turning(p); return turning(p) + (beam_col.rgb - vec3(0.24)) * beam_col.a * (pool(p, beam_a.xy) + pool(p, beam_a.zw) + pool(p, beam_b.xy) + pool(p, beam_b.zw)); }
