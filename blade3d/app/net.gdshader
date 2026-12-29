shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
// where a puck pulls at it, which way and how far; the pipes hold it at the top and on the ice
uniform vec3 at = vec3(0.0, -50.0, 0.0);
uniform vec3 way = vec3(1.0, 0.0, 0.0);
uniform float deep = 0.0;
void vertex(){
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; vec3 d = p - at; float k = exp(-dot(d, d) * 5.0) + 0.22 * exp(-dot(d, d) * 1.1);
	float hold = smoothstep(0.02, 0.30, p.y) * (1.0 - 0.75 * smoothstep(1.0, 1.21, p.y)); VERTEX += (inverse(MODEL_MATRIX) * vec4(way * (deep * k * hold), 0.0)).xyz;
}
void fragment(){ vec4 t = texture(tex, UV); ALBEDO = vec3(0.86, 0.89, 0.94); ALPHA = t.a; }
