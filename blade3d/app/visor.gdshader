shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix;
#include "lit.gdshaderinc"
// the clear shield before the eyes and the goalkeeper's throat guard: hardly there, but the lamps shine in it
uniform float glint = 0.0;
varying vec3 wn;
varying vec3 wp;
void vertex(){ wn = MODEL_NORMAL_MATRIX * NORMAL; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	vec3 n = normalize(wn); vec3 v = normalize(CAMERA_POSITION_WORLD - wp); if (dot(n, v) < 0.0) n = -n; float f = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 3.0); vec3 r = reflect(-v, n);
	float s = lamps * roof(wp, r, 1.7) * 1.0 + smoothstep(0.80, 0.95, r.y) * 0.22; float g = glint * smoothstep(0.965, 0.998, dot(r, normalize(vec3(-0.35, 0.72, 0.60 * sign(v.z + 0.001))))); s += g * 1.5; ALBEDO = mix(vec3(0.66, 0.78, 0.92), vec3(1.0), clamp(s, 0.0, 1.0)); ALPHA = clamp(0.10 + 0.40 * f + s * 0.65, 0.0, 0.85) * mix(1.0, house, 0.4);
}
