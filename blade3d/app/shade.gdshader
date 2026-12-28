shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never;
// what a body keeps from the light of the ice below it: soft patches under skates, hips, chest, head and stick
uniform vec3 at[7];
global uniform float shadow;
uniform float strong = 1.0;
varying vec2 p;
float patch_(vec3 a, float r, float k){ float w = r + a.y * 0.42; vec2 d = (p - a.xz - vec2(0.10, -0.12) * a.y) / w; return k * r / w * exp(-dot(d, d) * 1.7); }
void vertex(){ p = VERTEX.xz; }
void fragment(){
	float s = patch_(at[0] - vec3(0.0, 0.16, 0.0), 0.17, 0.62) + patch_(at[1] - vec3(0.0, 0.16, 0.0), 0.17, 0.62);
	s = 1.0 - (1.0 - min(s, 0.8)) * (1.0 - patch_(at[2], 0.34, 0.75)) * (1.0 - patch_(at[3], 0.40, 0.70)) * (1.0 - patch_(at[4], 0.18, 0.4)) * (1.0 - patch_(at[5], 0.07, 0.4)) * (1.0 - patch_(at[6], 0.11, 0.5));
	ALBEDO = vec3(0.07, 0.11, 0.24); ALPHA = clamp(s * 0.62 * strong * shadow, 0.0, 0.85);
}
