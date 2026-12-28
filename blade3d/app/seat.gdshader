shader_type spatial;
render_mode unshaded, cull_back;
#include "lit.gdshaderinc"
uniform vec3 col : source_color = vec3(1.0);
void fragment(){ float up = clamp((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y * 0.35 + 0.75, 0.0, 1.1); ALBEDO = tone(col * (COLOR.rgb * 2.25 + vec3(0.10, 0.11, 0.14)) * up) * house; }
