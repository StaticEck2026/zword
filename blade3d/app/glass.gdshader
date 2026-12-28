shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
uniform vec4 col : source_color;
uniform float shine = 0.0;
void fragment(){ float f = pow(1.0 - abs(dot(normalize(NORMAL), VIEW)), 3.0); ALBEDO = mix(col.rgb, vec3(0.86, 0.94, 1.0), f * shine); ALPHA = clamp(col.a + f * 0.28 * shine, 0.0, 1.0); }
