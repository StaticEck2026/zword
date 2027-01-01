shader_type spatial;
render_mode unshaded, depth_draw_opaque;
#include "lit.gdshaderinc"
// The building stands upside down below; the flatter one looks at the ice, the more of it shows. On top of that the lamps
// shine in it, broken by the scratches, and everybody throws his shadow.
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D wet : filter_linear, repeat_disable, hint_default_black; // when water was laid there, a 255th for a second
uniform sampler2D frost : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D cast : filter_linear, repeat_disable, hint_default_black;
uniform sampler2D worn : filter_linear, repeat_disable, hint_default_black; // how chewed up it is
uniform sampler2D chewed : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_black; // and what that looks like
uniform sampler2D scars : filter_linear, repeat_disable, hint_default_black; // every single cut and heap since the machine was here
uniform float scarred = 0.0;
uniform float drift = 0.0; // what has gathered along the boards
uniform float cuts = 1.0;
uniform bool casts = false;
uniform float now = 1.0;
// from the debug mode, 1 is the standard
uniform float mirror = 1.0; uniform float low = 1.0; uniform float sheen = 1.0; uniform float scratch = 1.0; uniform float bright = 1.0; uniform float damp = 0.0; uniform float only = 0.0; uniform float cube = 0.17;
varying vec3 wp;
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	vec2 uv = vec2((wp.x + 30.48) / 60.96, (wp.z + 12.95) / 25.9);
	float edge = min(30.48 - abs(wp.x), 12.95 - abs(wp.z)); vec3 v = normalize(CAMERA_POSITION_WORLD - wp); float nv = clamp(v.y, 0.0, 1.0);
	float t = texture(wet, uv).r; float w = t > 0.02 ? exp(-max(now - t, 0.0) * 255.0 / 60.0) * smoothstep(0.02, 0.06, t) : 0.0; w = max(w, damp);
	// what the skates did, gone where the machine has been
	float old = texture(worn, vec2((wp.x + 30.48) / 61.0, (wp.z + 12.95) / 26.0)).r * cuts * (1.0 - step(0.02, t)); vec3 cut = texture(chewed, wp.xz * 0.125).rgb; float snowy = cut.b * smoothstep(0.10, 0.90, old); float lines = min(cut.r * smoothstep(0.0, 0.25, old) + cut.g * smoothstep(0.12, 0.75, old), 1.0);
	float rut = 0.0;
	if (scarred > 0.5) {
		float here = 1.0 - step(0.02, t); vec3 fine = texture(chewed, wp.zx * 0.31 + 0.2).rgb; vec2 k = texture(scars, uv).rg * here; float round_ = edge; vec2 cq = abs(wp.xz) - vec2(21.95, 4.42); if (cq.x > 0.0 && cq.y > 0.0) round_ = 8.53 - length(cq);
		lines = min(lines + k.r * (0.75 + 0.55 * fine.r), 1.35); rut = k.r * (1.0 - k.r * 0.5); float bank = drift * here * smoothstep(0.62, 0.03, round_ + (fine.b - 0.35) * 0.30); snowy = min(snowy + smoothstep(0.10, 0.75, k.g * (0.70 + 0.75 * fine.b)) * 0.95 + bank * 0.9, 1.35); }
	// under the lamps it is brighter than along the boards
	vec2 q = wp.xz / vec2(30.48, 12.95); float l = mix(0.86, 0.985, exp(-dot(q, q) * 0.75)) + 0.030 * cos(wp.x * 1.1424) * cos(wp.z * 0.62) + 0.04 * smoothstep(3.0, 0.0, edge);
	vec3 c = texture(tex, uv).rgb * l * bright * mix(vec3(1.0), vec3(0.80, 0.90, 0.98), w);
	c = mix(c, vec3(0.93, 0.955, 0.985) * l * bright, clamp(lines * 0.50 + snowy * 0.42, 0.0, 0.75)); c *= 1.0 - vec3(0.20, 0.13, 0.06) * rut;
	if (casts) {
		vec2 s = vec2(0.0); vec2 e = vec2(1.0 / 60.96, 1.0 / 25.9) * 0.035;
		s += texture(cast, uv).rg * 0.28 + (texture(cast, uv + e * vec2(1.0, 0.4)).rg + texture(cast, uv + e * vec2(-0.4, 1.0)).rg + texture(cast, uv + e * vec2(-1.0, -0.4)).rg + texture(cast, uv + e * vec2(0.4, -1.0)).rg) * 0.18;
		c *= mix(vec3(1.0), vec3(0.50, 0.60, 0.78), min(s.r * shadow, 1.4)) * mix(vec3(1.0), vec3(0.76, 0.82, 0.91), s.g * shadow);
	}
	c = c * house + beams(wp.xz) * c; vec3 lg = max(ledglow.rgb - 0.82 * min(ledglow.r, min(ledglow.g, ledglow.b)), 0.0); c += c * lg * ledglow.a * (0.55 * exp(-max(edge, 0.0) * 0.55) + 0.05); c *= 1.0 - 0.10 * ledglow.a * exp(-max(edge, 0.0) * 0.55) * clamp(max(lg.r, max(lg.g, lg.b)), 0.0, 1.0);
	// the lamps
	vec4 f1 = texture(frost, wp.xz * 0.115); vec4 f2 = texture(frost, wp.zx * 0.37 + 0.3); vec2 lean = (f1.rg - 0.5) * 0.050 + (f2.rg - 0.5) * 0.034; lean *= scratch * (1.0 - 0.75 * w) * (1.0 + 0.9 * old);
	vec3 r = reflect(-v, normalize(vec3(lean.x, 1.0, lean.y))); float shine = sheen * lamps * (roof(wp, r, 0.55) * 0.55 + roof(wp, r, 1.75) * 0.20) * (0.55 + 0.45 * f1.b + 0.35 * w) * (1.0 - 0.35 * snowy);
	float fr = pow(1.0 - nv, 2.2); float back = clamp((0.150 + 0.56 * fr * low + w * (0.10 + 0.20 * fr)) * mirror, 0.0, 0.92); back *= 1.0 - 0.30 * lines - 0.38 * snowy;
	// what shines up there itself is mirrored more clearly than the dim hall round it
	vec3 m = reflect(-v, normalize(vec3(lean.x * 0.10, 1.0, lean.y * 0.10))); vec4 o4 = vec4(wp.x, wp.z, wp.x + wp.z, wp.x - wp.z); vec4 m4 = vec4(m.x, m.z, m.x + m.z, m.x - m.z); m4 += vec4(lessThan(abs(m4), vec4(1e-4))) * 1e-4; vec4 h4 = vec4(4.35, 4.35, 7.8, 7.8);
	vec4 a = (-h4 - o4) / m4, b = (h4 - o4) / m4; vec4 k0 = min(a, b), k1 = max(a, b); float into = max(max(max(k0.x, k0.y), max(k0.z, k0.w)), 6.0 / max(m.y, 0.05)), off = min(min(min(k1.x, k1.y), min(k1.z, k1.w)), 12.4 / max(m.y, 0.05)); back = clamp(back + cube * mirror * smoothstep(0.0, 0.5, off - into), 0.0, 0.92);
	c *= 1.0 - only;
	ALBEDO = c + vec3(1.0, 0.985, 0.95) * shine * house / (1.0 - back); ALPHA = 1.0 - back;
}
