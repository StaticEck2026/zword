shader_type spatial;
render_mode unshaded, cull_back;
#include "lit.gdshaderinc"
// the jumbotron; the corners say what a face is: 0 plain, 1 screen, 2 ring, 3 the screen that looks down, 4 white light
uniform sampler2D wall : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D ring : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D floor_ : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float run = 0.0;
uniform bool below = false;
uniform float clear = 0.75; // below the ice: how far it stands out from the dark hall round it
varying flat int kind;
varying vec3 wn;
void vertex(){ kind = int(COLOR.a * 8.0 + 0.5); wn = NORMAL; }
// single lamps when one comes close
float dots(vec2 p){ float k = max(fwidth(p.x), fwidth(p.y)); vec2 q = abs(fract(p) - 0.5); return mix(1.0, 1.25 * smoothstep(0.52, 0.28, length(q)) + 0.18, smoothstep(0.35, 0.12, k)); }
void fragment(){
	vec3 o;
	if (kind == 1) o = texture(wall, UV).rgb * dots(UV * vec2(384.0, 224.0));
	else if (kind == 2) o = texture(ring, vec2(UV.x * 2.0 + run, UV.y)).rgb * dots(UV * vec2(1536.0, 32.0));
	else if (kind == 3) o = texture(floor_, UV).rgb * dots(UV * 256.0);
	else if (kind == 4) o = vec3(1.0);
	else o = tone(COLOR.rgb * (vec3(0.62, 0.66, 0.76) + 0.35 * max(-wn.y, 0.0) + 0.25 * abs(wn.z)) * 1.15) * mix(1.0, house, 0.6);
	ALBEDO = below ? mix(vec3(0.07, 0.09, 0.15), mix(o, vec3(0.62, 0.69, 0.78), 0.06), clear) : o;
}
