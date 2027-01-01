shader_type spatial;
render_mode unshaded, cull_disabled;
// the threads; where they hang is worked out in Rust
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
void fragment(){ vec4 t = texture(tex, UV); ALBEDO = vec3(0.86, 0.89, 0.94); ALPHA = t.a; }
