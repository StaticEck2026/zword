shader_type spatial;
render_mode unshaded, cull_back;
#include "lit.gdshaderinc"
// one of four spectators. UV2.x: 0 body, 1 head, 2 the seat; UV2.y: how much a corner goes along with the arm, left or right (the seat: how open it lies)
// CUSTOM0, 1, 2: the way to the same corner getting up, up with the arms in the air, clapping, each with its normal in w; CUSTOM3: place on the crest, how much head (below 0: how much in front), where the neck is
uniform float now = 0.0;
uniform vec3 mood = vec3(0.0); // how wild it is among those for blue, for red, for nobody
uniform vec3 puck = vec3(0.0);
uniform vec3 shirts[12] : source_color;
uniform vec3 trims[12] : source_color;
uniform vec3 skins[5] : source_color;
uniform vec3 hairs[6] : source_color;
uniform vec3 seats[3] : source_color;
uniform vec3 legs[6] : source_color;
uniform sampler2D look : filter_linear_mipmap; // light and dark of whatever is dyed, the rest as it is; a: skin
uniform sampler2D kit : filter_linear_mipmap; // shirt, trim, trousers, hair
uniform sampler2D crests : source_color, filter_linear_mipmap;
varying flat vec3 shirt; varying flat vec3 trim; varying flat vec3 leg; varying flat vec3 hair; varying flat vec3 skin;
varying flat float team; // 0 blue, 1 red, 2 no crest, 3 a seat
varying vec3 badge;
varying float open;
vec3 way(float w){ vec2 e = vec2(floor(w / 256.0), mod(w, 256.0)) / 127.5 - 1.0; vec3 n = vec3(e.x, 1.0 - abs(e.x) - abs(e.y), e.y); if (n.y < 0.0) n.xz = (1.0 - abs(n.zx)) * vec2(n.x >= 0.0 ? 1.0 : -1.0, n.z >= 0.0 ? 1.0 : -1.0); return normalize(n); }
void vertex(){
	float ph = INSTANCE_CUSTOM.x; int k = int(INSTANCE_CUSTOM.y * 12.0 + 0.01); int kind = int(INSTANCE_CUSTOM.z * 4.0); float mix_ = fract(INSTANCE_CUSTOM.z * 4.0); int code = int(INSTANCE_CUSTOM.w * 16.0 + 0.5); int side = code % 3; int part = int(UV2.x + 0.5);
	if (part == 2) { shirt = seats[code / 3]; trim = shirt; leg = shirt; hair = shirt; skin = shirt; team = 3.0; open = UV2.y; badge = vec3(9.0); }
	else {
		float wild = side == 0 ? mood.x : (side == 1 ? mood.y : mood.z);
		// some are quicker up than others; now and then one gets up by himself
		float s = smoothstep(ph * 0.75, ph * 0.75 + 0.25, wild); float own = step(0.988, fract(sin(floor(now / 6.0 + ph * 17.0) * 12.9 + ph * 78.2) * 43758.5)); float w6 = fract(now / 6.0 + ph * 17.0); float self = own * smoothstep(0.0, 0.12, w6) * smoothstep(1.0, 0.88, w6) * 0.94;
		bool claps = fract(ph * 7.0) < 0.42 || self > s; s = max(s, self);
		vec3 up = claps ? CUSTOM2.xyz : CUSTOM1.xyz; vec3 at = VERTEX; vec3 n = NORMAL;
		if (part == 1 || CUSTOM3.z > 0.01) { // they follow the puck
			vec3 d = transpose(mat3(MODEL_MATRIX)) * (puck - MODEL_MATRIX[3].xyz); float g = clamp(atan(d.z, -d.x), -1.0, 1.0) * (0.55 + 0.45 * fract(ph * 31.0)); g += 0.35 * sin(now * 0.35 + ph * 90.0) * step(0.7, fract(ph * 13.0)); g *= CUSTOM3.z;
			mat2 m = mat2(vec2(cos(g), -sin(g)), vec2(sin(g), cos(g))); at.xz = m * (at.xz - vec2(CUSTOM3.w, 0.0)) + vec2(CUSTOM3.w, 0.0); n.xz = m * n.xz;
		}
		// over the half way pose, so that nobody shrinks on his way up
		at += 2.0 * s * (1.0 - s) * (2.0 * CUSTOM0.xyz - 0.5 * up) + s * s * up; n = normalize(mix(n, way(claps ? CUSTOM2.w : CUSTOM1.w), s));
		float beat = sin(now * (claps ? 15.0 + ph * 5.0 : 5.0 + ph * 3.0) + ph * 60.0);
		at.z -= UV2.y * s * (claps ? 0.055 * beat - 0.035 : 0.13 * beat); at.y -= abs(UV2.y) * s * (claps ? 0.0 : 0.05 * beat * beat);
		at.y += s * wild * abs(sin(now * (4.6 + ph * 1.6) + ph * 40.0)) * (claps ? 0.03 : 0.10); at.x += sin(now * 0.7 + ph * 50.0) * 0.018 * at.y; at.z += sin(now * (0.5 + 1.8 * s) + ph * 70.0) * (0.015 + 0.03 * s) * at.y;
		VERTEX = at; NORMAL = n; open = 1.0; badge = vec3(CUSTOM3.xy, -CUSTOM3.z); team = side < 2 && k < 6 && kind != 1 ? float(side) : 2.0;
		int c = int(fract(mix_ * 7.3) * 5.0); skin = skins[c]; int h = int(fract(mix_ * 23.0) * 6.0); if (c > 2) h = h < 3 ? 0 : 4; if (kind == 1 && fract(mix_ * 11.0) < 0.55) h = 5; if (kind == 3 && h == 5) h = 3; hair = hairs[h]; shirt = shirts[k]; trim = trims[k]; leg = legs[int(fract(ph * 23.0) * 6.0)];
	}
}
void fragment(){
	vec3 n = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz; vec3 c = shirt;
	if (team < 2.5) {
		vec4 a = texture(look, UV); vec4 m = texture(kit, UV); float t = m.r + m.g + m.b + m.a + a.a;
		vec3 d = shirt * m.r + trim * m.g + leg * m.b + hair * m.a + skin * a.a;
		if (team < 1.5) { vec2 q = badge.xy; if (badge.z > 0.35 && max(abs(q.x - 0.5), abs(q.y - 0.5)) < 0.5) { vec3 e = texture(crests, vec2((q.x + team) * 0.5, q.y)).rgb; d = mix(e * t, d, smoothstep(0.455, 0.475, length(q - 0.5))); } }
		c = a.rgb * (d * 2.0 + max(1.0 - t, 0.0));
	}
	float up = clamp(n.y * 0.34 + 0.76, 0.0, 1.12) * mix(0.42, 1.0, open); ALBEDO = tone(c * (COLOR.rgb * 2.1 + vec3(0.12, 0.13, 0.16)) * up) * house;
}
