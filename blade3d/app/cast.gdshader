shader_type spatial;
render_mode unshaded, blend_add, depth_test_disabled, depth_draw_never, cull_disabled;
// a body pressed flat on the ice along the light, seen from above: red the strong lamps of one side, green the others
uniform bool other = false;
void vertex(){ vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float h = max(w.y, 0.0); w.xz += (other ? vec2(-0.42, 0.34) : vec2(0.40, -0.55)) * h; w.y = 1.0; POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0); }
void fragment(){ ALBEDO = other ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0); }
