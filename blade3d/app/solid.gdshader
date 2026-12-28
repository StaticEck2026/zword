shader_type spatial;
render_mode unshaded, cull_back;
#include "lit.gdshaderinc"
uniform vec3 col : source_color = vec3(1.0);
uniform float glow = 0.0;
uniform float gloss = 0.0;
uniform bool pic = false;
uniform bool below = false;
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying float deep;
void vertex(){ deep = -(MODEL_MATRIX * vec4(VERTEX, 1.0)).y; }
void fragment(){
	vec3 c = pic ? texture(tex, UV).rgb : col;
	vec3 l = pow(COLOR.rgb * 2.0, vec3(0.85)) + vec3(0.07, 0.08, 0.11);
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
	vec3 o = glow > 0.0 ? tone(c * glow * (0.8 + 0.25 * min(l, vec3(1.5)))) : tone(c * l + gloss * f * l * 0.5);
	// in the ice things fade with their height, as on a floor that is not quite a mirror
	ALBEDO = below ? mix(o, vec3(0.62, 0.69, 0.78), smoothstep(0.5, 13.0, deep) * 0.85) : o;
}
