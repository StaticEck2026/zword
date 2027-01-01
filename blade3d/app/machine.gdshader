shader_type spatial;
render_mode unshaded, cull_back;
#include "lit.gdshaderinc"
// the ice machine and the man on it: painted with a picture whose last channel says how much it shines; UV2.x = how much of the hall a corner sees
uniform sampler2D look : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D fold_ : filter_linear_mipmap_anisotropic;
uniform bool folds = false;
uniform bool below = false;
uniform float flash = 0.0; // the orange lamp, on or off
uniform vec3 lamp = vec3(0.0, -9.0, 0.0);
varying float open;
varying vec3 wn;
varying vec3 wp;
varying vec3 at;
void vertex(){ open = UV2.x; wn = MODEL_NORMAL_MATRIX * NORMAL; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; at = VERTEX; }
void fragment(){
	vec3 n = normalize(wn); vec3 c; float g; bool plain = UV.x > 1.5;
	if (plain) { c = vec3(0.060, 0.063, 0.070); g = 0.22; } else { vec4 t = texture(look, UV); c = t.rgb; g = t.a; }
	if (folds && !plain && !below) {
		vec3 p1 = dFdx(wp), p2 = dFdy(wp); vec2 u1 = dFdx(UV), u2 = dFdy(UV); float det = u1.x * u2.y - u2.x * u1.y; vec3 f = texture(fold_, UV).xyz * 2.0 - 1.0; f.z = sqrt(max(1.0 - dot(f.xy, f.xy), 0.05));
		if (abs(det) > 1e-14) { vec3 t = (p1 * u2.y - p2 * u1.y) * sign(det); vec3 b = (p2 * u1.x - p1 * u2.x) * sign(det); t -= n * dot(t, n); b -= n * dot(b, n); float lt = dot(t, t), lb = dot(b, b); if (lt > 1e-20 && lb > 1e-20) n = normalize(n * f.z + t * inversesqrt(lt) * f.x + b * inversesqrt(lb) * f.y); } }
	vec3 v = normalize(CAMERA_POSITION_WORLD - wp); vec3 q = wp; if (below) { n.y = -n.y; v.y = -v.y; q.y = -q.y; }
	float ao = mix(0.22, 1.0, smoothstep(0.10, 0.95, open));
	vec3 l = mix(vec3(0.50, 0.56, 0.66), vec3(0.62, 0.66, 0.74), n.y * 0.5 + 0.5) * ao;
	l += vec3(0.80, 0.77, 0.72) * pow(max(dot(n, normalize(vec3(-0.35, 0.80, 0.48))), 0.0), 1.15) * smoothstep(0.15, 0.75, open);
	l += vec3(0.16, 0.20, 0.28) * max(dot(n, normalize(vec3(0.7, 0.25, -0.6))), 0.0) * ao;
	float nv = clamp(dot(n, v), 0.0, 1.0); vec3 r = reflect(-v, n); float fr = 0.05 + 0.95 * pow(1.0 - nv, 5.0);
	// what the paint mirrors: the ice below, the white boards at its height, the dark stands, the lamps under the roof
	float far = q.y + r.y * 14.0; vec3 room = mix(mix(vec3(0.78, 0.84, 0.92), vec3(0.85, 0.87, 0.92), smoothstep(-0.2, 0.1, far)), mix(vec3(0.10, 0.12, 0.20), vec3(0.16, 0.18, 0.26), smoothstep(4.0, 16.0, far)), smoothstep(1.2, 2.2, far));
	vec3 o = c * l + room * fr * g * 1.3 * ao + lamps * vec3(1.0, 0.98, 0.94) * roof(q, r, 1.1) * g * 0.9 * ao;
	o *= mix(1.0, house, 0.8); o += beams(wp.xz) * c * 0.9;
	if (flash >= 0.0) { float d = length(at - lamp); if (d < 0.095) o = mix(c * 1.5, vec3(2.0, 1.05, 0.25) * mix(0.55, 1.0, nv), flash); else o += c * vec3(1.0, 0.45, 0.08) * flash * 0.9 * exp(-d * 1.6); }
	ALBEDO = below ? mix(tone(o), vec3(0.62, 0.69, 0.78), smoothstep(0.0, 2.9, -wp.y) * 0.6) : tone(o);
}
