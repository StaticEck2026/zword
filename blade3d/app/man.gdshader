shader_type spatial;
render_mode unshaded, cull_back;
#include "lit.gdshaderinc"
// a skater: every corner knows the number of its colour and how open it lies to the light
uniform vec3 kit[32] : source_color;
uniform float gloss[32];
uniform sampler2D numbers : filter_linear_mipmap_anisotropic;
uniform sampler2D crests : source_color, filter_linear_mipmap_anisotropic;
uniform vec2 shirt = vec2(0.0);
uniform float crest = 0.0;
uniform bool below = false;
uniform bool official = false; // striped, UV.x counts the stripes
uniform int bare = 0; // which hands are without a glove: 2 the left, 4 the right one
uniform float bulk = 0.0; // how much heavier or lighter than most he is, in metres round the body
uniform bool fists = false; // this mesh is the bare hands
uniform float pulled = 0.0; // how far the jersey has gone up: below it his undershirt
varying flat int cls;
varying float open;
varying vec3 wn;
varying vec3 wp;
varying float high;
varying flat float part;
void vertex(){ cls = int(COLOR.r * 32.0 + 0.5); open = COLOR.g; wn = MODEL_NORMAL_MATRIX * NORMAL; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	high = COLOR.b * 2.0; part = COLOR.a; bool hand = part > 0.52 || part > 0.28 && part < 0.37; bool off = (bare & (part > 0.37 ? 4 : 2)) != 0 && part > 0.12;
	if (cls < 6 || cls == 27 || cls == 28) VERTEX += NORMAL * bulk;
	if (hand && off && !fists || fists && !off) VERTEX = vec3(0.0, 1.0, 0.0); }
void fragment(){
	vec3 c = kit[cls]; float g = gloss[cls];
	if (cls == 27 && official) { float w = max(fwidth(UV.x), 0.02); float q = abs(fract(UV.x) - 0.5) * 2.0; c = mix(kit[0], kit[1], smoothstep(0.5 - w, 0.5 + w, q)); c = mix(c, mix(kit[0], kit[1], 0.45), smoothstep(0.25, 0.7, w)); }
	else if (cls == 27) { vec4 m = texture(numbers, (UV + shirt) * vec2(0.25, 0.125)); c = mix(kit[0], kit[2], m.r); c = mix(c, kit[1], m.g); }
	if (cls == 28) { vec3 t = texture(crests, vec2((UV.x + crest) * 0.5, UV.y)).rgb; float r = length(UV - 0.5); c = mix(t, kit[0], smoothstep(0.462, 0.470, r)); }
	if (pulled > 0.02 && part < 0.12 && (cls < 4 || cls == 27 || cls == 28) && high < mix(0.88, 1.50, pulled)) { c = mix(vec3(0.60, 0.64, 0.70), vec3(0.46, 0.50, 0.57), smoothstep(0.35, 0.5, abs(fract(high * 14.0) - 0.5))); g = 0.0; }
	vec3 n = normalize(wn); if (below) n.y = -n.y; vec3 v = normalize(CAMERA_POSITION_WORLD - wp); if (below) v.y = -v.y;
	float ao = mix(0.30, 1.0, smoothstep(0.12, 0.95, open));
	// lamps all along the roof, a stronger bank to one side, and the bright ice from below
	vec3 l = mix(vec3(0.44, 0.50, 0.60), vec3(0.62, 0.66, 0.74), n.y * 0.5 + 0.5) * ao;
	l += vec3(0.80, 0.77, 0.72) * pow(max(dot(n, normalize(vec3(-0.35, 0.80, 0.48))), 0.0), 1.15) * smoothstep(0.15, 0.75, open);
	l += vec3(0.16, 0.20, 0.28) * max(dot(n, normalize(vec3(0.7, 0.25, -0.6))), 0.0) * ao;
	float nv = clamp(dot(n, v), 0.0, 1.0); vec3 h = normalize(v + normalize(vec3(-0.35, 0.80, 0.48)));
	vec3 s = vec3(1.0, 0.98, 0.94) * g * (pow(max(dot(n, h), 0.0), 38.0) * 0.9 + 0.35 * smoothstep(0.86, 0.93, reflect(-v, n).y)) * ao;
	vec3 o = c * l + s + (0.05 + 0.25 * g) * pow(1.0 - nv, 4.0) * vec3(0.75, 0.85, 1.0) * ao;
	s = lamps * vec3(1.0, 0.98, 0.94) * (roof(wp * vec3(1.0, below ? -1.0 : 1.0, 1.0), reflect(-v, n), 1.5) * (0.010 + 1.1 * g)) * ao; o = (o + s) * mix(1.0, house, 0.55) + beams(wp.xz) * c * 0.9;
	ALBEDO = below ? mix(tone(o), vec3(0.62, 0.69, 0.78), smoothstep(0.0, 2.6, -wp.y) * 0.6) : tone(o);
}
