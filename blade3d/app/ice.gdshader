shader_type spatial;
render_mode unshaded, depth_draw_opaque;
#include "lit.gdshaderinc"
// the building stands upside down below; the flatter one looks at the ice, the more of it shows
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
varying vec3 wp;
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	vec2 uv = vec2((wp.x + 30.48) / 60.96, (wp.z + 12.95) / 25.9);
	float edge = min(30.48 - abs(wp.x), 12.95 - abs(wp.z));
	float l = 0.97 + 0.05 * smoothstep(0.0, 5.0, edge);
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	ALBEDO = texture(tex, uv).rgb * l; ALPHA = 1.0 - (0.03 + 0.40 * f);
}
