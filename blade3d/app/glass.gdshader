shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
#include "lit.gdshaderinc"
uniform vec4 col : source_color;
uniform float shine = 0.0;
uniform vec3 hole = vec3(0.0, -99.0, 0.0); // where a pane has burst
uniform bool door = false;
// up to three panes that swing: where they were hit, how far out they are just now
uniform vec4 bend0 = vec4(0.0); uniform vec4 bend1 = vec4(0.0); uniform vec4 bend2 = vec4(0.0);
varying vec3 wp; varying vec2 lean;
float out_(vec4 b, vec3 p){ if (b.w == 0.0) return 0.0; vec3 d = (p - b.xyz) * vec3(1.0, 0.45, 1.0); return b.w * exp(-dot(d, d) * 0.85); }
void vertex(){
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; lean = vec2(0.0); float a = out_(bend0, VERTEX) + out_(bend1, VERTEX) + out_(bend2, VERTEX);
	if (a != 0.0) { // held by the boards below and the posts at its sides, free at the top
		vec2 o = sign(VERTEX.xz) * max(abs(VERTEX.xz) - vec2(21.95, 4.42), 0.0); o /= max(length(o), 0.001); float s = 3.14159 * UV2.x; float h = pow(max(UV2.y, 0.0), 1.3); float w = 0.05 + 0.95 * sin(s);
		vec3 n = vec3(o.x, 0.0, o.y) - vec3(-o.y, 0.0, o.x) * (a * h * 0.95 * cos(s) * 2.6) - vec3(0.0, a * w * 0.65, 0.0); VERTEX.xz += o * (a * h * w); lean = vec2(a * h * cos(s) * 2.6, a * w * (0.35 + 0.65 * UV2.y)); float k = dot(NORMAL, vec3(o.x, 0.0, o.y)); if (abs(k) > 0.5) NORMAL = normalize(n) * sign(k);
	}
}
void fragment(){
	if (door && abs(wp.z) < 1.99 && wp.x > 30.3 && wp.x < 30.95 && abs(wp.y) < 2.6) discard;
	float f = pow(1.0 - abs(dot(normalize(NORMAL), VIEW)), 3.0); ALBEDO = mix(col.rgb, vec3(0.86, 0.94, 1.0), f * shine); ALPHA = clamp(col.a + f * 0.28 * shine, 0.0, 1.0);
	if (lamps > 0.0 && shine > 0.0) { vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 v = normalize(CAMERA_POSITION_WORLD - wp); n.y += 0.05 * sin(wp.x * 2.1 + wp.z * 1.7); float s = roof(wp, reflect(-v, normalize(n)), 1.1) * smoothstep(0.12, 0.45, house); ALBEDO = mix(ALBEDO, vec3(1.0), s); ALPHA = clamp(ALPHA + 0.55 * s, 0.0, 1.0); }
	if (shine > 0.0) { float g = 9.0 * abs(lean.x) + 7.0 * abs(lean.y); float line = 0.55 + 0.45 * sin(wp.y * 3.5 + (wp.x + wp.z) * 4.0 + lean.x * 14.0); g = clamp(g * line, 0.0, 0.42); ALBEDO = mix(ALBEDO, vec3(0.93, 0.97, 1.0), g); ALPHA = clamp(ALPHA + g * 0.75, 0.0, 1.0); } // a pane that is bent catches the lamps
	if (hole.y > -50.0) { vec2 q = vec2(length(wp.xz - hole.xz), wp.y - hole.y); float a = atan(q.y, dot(wp.xz - hole.xz, vec2(1.0, 0.7))); float r = 1.02 + 0.20 * abs(fract(a * 2.3) - 0.5) * 2.0 + 0.16 * abs(fract(a * 5.7 + 0.3) - 0.5) * 2.0; float d = length(q) - r; if (d < 0.0) discard; ALPHA = max(ALPHA, 0.75 * smoothstep(0.07, 0.0, d)); }
}
