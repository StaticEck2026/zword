shader_type spatial;
render_mode unshaded, cull_back;
#include "lit.gdshaderinc"
// a player with pictures: look = light and dark of the cloth and his own colours, painted = which colour of the team, fold = which way the cloth turns
uniform vec3 kit[48] : source_color;
uniform float gloss[48];
uniform sampler2D numbers : filter_linear_mipmap_anisotropic;
uniform sampler2D look : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D painted : filter_linear_mipmap_anisotropic;
uniform sampler2D fold_ : filter_linear_mipmap_anisotropic;
uniform sampler2D crests : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D abc : filter_linear_mipmap_anisotropic;
uniform int line[12]; // his name, letter by letter
uniform float letters = 0.0;
uniform vec2 shirt = vec2(0.0);
uniform float crest = 0.0;
uniform bool below = false;
uniform float cloth = 0.76; // the pictures come as they are, not turned into light first
uniform float depth = 1.0; // how strongly the folds are seen
uniform vec3 shape = vec3(0.142, 1.112, 1.362); // where the number sits: half as wide, from, to
uniform vec3 tagged = vec3(0.150, 1.370, 1.424); // the name
uniform vec3 badge = vec3(0.095, 1.215, 1.405); // the crest
uniform vec3 sleeve = vec3(0.056, 0.108, 0.206); // the numbers on the sleeves
uniform int bare = 0; // which hands are without a glove: 2 the left, 4 the right one
uniform bool official = false; // the referee: his stripes are counted at the corners of the shirt (print_), the mask says where they run
uniform float bulk = 0.0; // how much heavier or lighter than most he is, in metres round the body
uniform float pulled = 0.0; // how far the jersey has gone up: below it his undershirt
uniform float wind = 0.0; // how fast he goes, 0 to 1: the cloth lives
uniform float beat = 0.0;
varying flat int cls;
varying float open;
varying vec3 wn;
varying vec3 wp;
varying float high;
varying flat float part;
varying vec2 print_;
// one picture out of a sheet laid on the cloth: 0..1 across and down
vec2 on(float half_, float low, float top, float turn){ return vec2(0.5 + turn * print_.x / (2.0 * half_), (top - print_.y) / (top - low)); }
bool inside(vec2 q){ return q.x > 0.0 && q.x < 1.0 && q.y > 0.0 && q.y < 1.0; }
void vertex(){ cls = int(COLOR.r * 48.0 + 0.5); open = COLOR.g; print_ = UV2; wn = MODEL_NORMAL_MATRIX * NORMAL; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	high = COLOR.b * 2.0; part = COLOR.a; bool hand = part > 0.52 || part > 0.28 && part < 0.37; bool off = (bare & (part > 0.37 ? 4 : 2)) != 0 && part > 0.12;
	if (cls < 6 || cls == 27 || cls == 28 || cls > 34 && cls < 37) VERTEX += NORMAL * bulk;
	if (wind > 0.01 && (cls < 3 || cls == 27 || cls == 28 || cls > 34 && cls < 37)) { // loosest at the hem, at the back and at the elbows
		float loose = part < 0.12 ? smoothstep(1.34, 0.92, high) : 0.55; vec3 w_ = VERTEX; float q = w_.y * 22.0 + w_.x * 9.0; vec3 to = vec3(sin(w_.y * 31.0 + w_.z * 13.0 - beat * 0.7), 0.35 * sin(q * 0.7 - beat * 1.1), sin(q - beat)); VERTEX += wind * loose * (0.0070 * to + 0.0038 * sin(w_.zxy * 47.0 + to.zxy - beat * 1.63)); } // by the place alone: both sides of a seam go together
	if (hand && off ) VERTEX = vec3(0.0, 1.0, 0.0); }
void fragment(){
	vec3 c; float g; vec3 n = normalize(wn); 
	if (print_.x > 15.0) { c = kit[cls]; g = gloss[cls]; }
	else {
		vec3 own = texture(look, UV).rgb * 2.0; vec4 k = smoothstep(0.22, 0.78, texture(painted, UV)); int main_ = cls == 27 || cls == 28 || cls == 36 ? 0 : cls; g = gloss[main_] * (cls == 6 ? 0.55 : (cls == 17 ? 0.7 : 1.0));
		if (!below) { // the finer lie of the cloth, without tangents in the mesh
			vec3 p1 = dFdx(wp), p2 = dFdy(wp); vec2 u1 = dFdx(UV), u2 = dFdy(UV); float det = u1.x * u2.y - u2.x * u1.y; vec3 f = texture(fold_, UV).xyz * 2.0 - 1.0; f.z = sqrt(max(1.0 - dot(f.xy, f.xy), 0.05)); float dp = depth * (cls == 17 ? 0.35 : (cls == 6 ? 0.25 : (cls == 9 ? 0.6 : 1.0)));
			if (abs(det) > 1e-14) { vec3 t = (p1 * u2.y - p2 * u1.y) * sign(det); vec3 b = (p2 * u1.x - p1 * u2.x) * sign(det); t -= n * dot(t, n); b -= n * dot(b, n); float lt = dot(t, t), lb = dot(b, b); if (lt > 1e-20 && lb > 1e-20) n = normalize(n * f.z + t * inversesqrt(lt) * f.x * dp + b * inversesqrt(lb) * f.y * dp); } }
		if (official && cls == 9) c = mix(own * 1.03 * mix(vec3(0.71, 0.55, 0.46), kit[9], smoothstep(0.1, 0.45, k.a)), kit[6] * own * cloth, k.r);
		else if (official && cls == 0) { float u = k.a > 0.5 ? print_.y : print_.x; float w = max(k.a > 0.5 ? fwidth(print_.y) : fwidth(print_.x), 0.004); float e = abs(fract(u + 0.5) - 0.5);
			float black = mix(smoothstep(0.21 + w * 0.6, 0.21 - w * 0.6, e), 0.42, smoothstep(0.5, 1.2, w)); c = (kit[0] * k.r + mix(kit[1], kit[0], black) * k.g + kit[2] * k.b) / max(k.r + k.g + k.b, 0.01) * own * cloth; }
		else if (cls == 9) { float t = k.r + k.a; c = own * 1.03 * mix(vec3(0.71, 0.55, 0.46), (kit[13] * k.r + kit[9] * k.a) / max(t, 0.01), smoothstep(0.1, 0.45, t)); }
		else { float t = k.r + k.g + k.b; c = mix(vec3(1.0), (kit[main_] * k.r + kit[1] * k.g + kit[2] * k.b) / max(t, 0.01), smoothstep(0.1, 0.45, t));
			if (cls == 27) { vec2 q = on(shape.x, shape.y, shape.z, -1.0); vec2 w = on(tagged.x, tagged.y, tagged.z, -1.0);
				if (inside(q)) { vec4 m = texture(numbers, (q + shirt) * vec2(0.25, 0.125)); c = mix(c, kit[2], m.r); c = mix(c, kit[1], m.g); }
				else if (inside(w)) { float adv = min(0.0290, 0.285 / max(letters, 1.0)); float x = (w.x - 0.5) * 0.300 / adv + letters * 0.5;
					if (x > 0.0 && x < letters) { int g_ = line[int(x)]; vec2 kk = vec2(0.300 / adv, 1.0) * vec2(44.0, 64.0); float lod = clamp(log2(max(length(fwidth(w) * kk) * 0.7, 1.0)), 0.0, 3.0); vec2 e = vec2(0.5 * exp2(ceil(lod))) / vec2(44.0, 64.0); c = mix(c, kit[1], textureLod(abc, (vec2(float(g_ % 8), float(g_ / 8)) + clamp(vec2(fract(x), w.y), e, 1.0 - e)) / vec2(8.0, 4.0), lod).r); } } }
			else if (cls == 28) { vec2 q = on(badge.x, badge.y, badge.z, 1.0); if (inside(q)) { vec3 t = texture(crests, vec2((q.x + crest) * 0.5, q.y)).rgb; c = mix(t, c, smoothstep(0.462, 0.470, length(q - 0.5))); } }
			else if (cls == 36) { vec2 q = vec2(0.5 + print_.x / (2.0 * sleeve.x), (print_.y - sleeve.y) / (sleeve.z - sleeve.y)); if (inside(q)) { vec4 m = texture(numbers, (q + shirt) * vec2(0.25, 0.125)); c = mix(c, kit[2], m.r); c = mix(c, kit[1], m.g); } }
			c *= own * cloth; } }
	if (pulled > 0.02 && part < 0.12 && (cls < 4 || cls == 27 || cls == 28 || cls == 35 || cls == 36) && high < mix(0.88, 1.50, pulled)) { c = mix(vec3(0.60, 0.64, 0.70), vec3(0.46, 0.50, 0.57), smoothstep(0.35, 0.5, abs(fract(high * 14.0) - 0.5))); g = 0.0; }
	if (below) n.y = -n.y; vec3 v = normalize(CAMERA_POSITION_WORLD - wp); if (below) v.y = -v.y;
	float ao = mix(0.30, 1.0, smoothstep(0.12, 0.95, open));
	// lamps all along the roof, a stronger bank to one side, and the bright ice from below
	vec3 l = mix(vec3(0.44, 0.50, 0.60), vec3(0.62, 0.66, 0.74), n.y * 0.5 + 0.5) * ao;
	l += vec3(0.80, 0.77, 0.72) * pow(max(dot(n, normalize(vec3(-0.35, 0.80, 0.48))), 0.0), 1.15) * smoothstep(0.15, 0.75, open);
	l += vec3(0.16, 0.20, 0.28) * max(dot(n, normalize(vec3(0.7, 0.25, -0.6))), 0.0) * ao;
	float nv = clamp(dot(n, v), 0.0, 1.0); vec3 h = normalize(v + normalize(vec3(-0.35, 0.80, 0.48)));
	vec3 s = vec3(1.0, 0.98, 0.94) * g * (pow(max(dot(n, h), 0.0), 38.0) * 0.9 + 0.35 * smoothstep(0.86, 0.93, reflect(-v, n).y)) * ao;
	vec3 o = c * l + s + (0.08 + 0.36 * g) * pow(1.0 - nv, 3.5) * vec3(0.75, 0.85, 1.0) * ao;
	s = lamps * vec3(1.0, 0.98, 0.94) * (roof(wp * vec3(1.0, below ? -1.0 : 1.0, 1.0), reflect(-v, n), 1.5) * (0.018 + 1.55 * g)) * ao; o = (o + s) * mix(1.0, house, 0.55) + beams(wp.xz) * c * 0.9;
	ALBEDO = below ? mix(tone(o), vec3(0.62, 0.69, 0.78), smoothstep(0.0, 2.6, -wp.y) * 0.42) : tone(o);
}
