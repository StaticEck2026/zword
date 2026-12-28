shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
#include "lit.gdshaderinc"
uniform vec4 col : source_color;
uniform float shine = 0.0;
uniform vec3 hole = vec3(0.0, -99.0, 0.0); // where a pane has burst
uniform bool door = false;
varying vec3 wp;
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	if (door && abs(wp.z) < 1.99 && wp.x > 30.3 && wp.x < 30.95 && abs(wp.y) < 2.6) discard;
	float f = pow(1.0 - abs(dot(normalize(NORMAL), VIEW)), 3.0); ALBEDO = mix(col.rgb, vec3(0.86, 0.94, 1.0), f * shine); ALPHA = clamp(col.a + f * 0.28 * shine, 0.0, 1.0);
	if (lamps > 0.0 && shine > 0.0) { vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 v = normalize(CAMERA_POSITION_WORLD - wp); n.y += 0.05 * sin(wp.x * 2.1 + wp.z * 1.7); float s = roof(wp, reflect(-v, normalize(n)), 1.1); ALBEDO = mix(ALBEDO, vec3(1.0), s); ALPHA = clamp(ALPHA + 0.55 * s, 0.0, 1.0); }
	if (hole.y > -50.0) { vec2 q = vec2(length(wp.xz - hole.xz), wp.y - hole.y); float a = atan(q.y, dot(wp.xz - hole.xz, vec2(1.0, 0.7))); float r = 1.02 + 0.20 * abs(fract(a * 2.3) - 0.5) * 2.0 + 0.16 * abs(fract(a * 5.7 + 0.3) - 0.5) * 2.0; float d = length(q) - r; if (d < 0.0) discard; ALPHA = max(ALPHA, 0.75 * smoothstep(0.07, 0.0, d)); }
}
