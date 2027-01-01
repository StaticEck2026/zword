shader_type spatial;
render_mode unshaded, cull_back;
#include "lit.gdshaderinc"
// a spectator from further off: one small picture of him turned to the camera, and the back of his seat. UV2.x: 0 he, 2 the seat
// the pictures: two heights of four people in eight poses (sitting, head left, right, getting up, two with the arms up, two clapping) from seven sides
uniform float now = 0.0;
uniform vec3 mood = vec3(0.0);
uniform vec3 puck = vec3(0.0);
uniform vec3 shirts[12] : source_color;
uniform vec3 trims[12] : source_color;
uniform vec3 skins[5] : source_color;
uniform vec3 hairs[6] : source_color;
uniform vec3 seats[3] : source_color;
uniform vec3 legs[6] : source_color;
uniform vec4 box[16]; // half as wide, from, to: how much of the world a picture shows
uniform sampler2D look : filter_linear_mipmap;
uniform sampler2D kit : filter_linear_mipmap;
varying flat vec3 shirt; varying flat vec3 trim; varying flat vec3 leg; varying flat vec3 hair; varying flat vec3 skin;
varying flat float seat;
varying float up;
void vertex(){
	float ph = INSTANCE_CUSTOM.x; int k = int(INSTANCE_CUSTOM.y * 12.0 + 0.01); int kind = int(INSTANCE_CUSTOM.z * 4.0); float mix_ = fract(INSTANCE_CUSTOM.z * 4.0); int code = int(INSTANCE_CUSTOM.w * 16.0 + 0.5); int side = code % 3;
	if (UV2.x > 1.5) { shirt = seats[code / 3]; trim = shirt; leg = shirt; hair = shirt; skin = shirt; seat = 1.0; up = clamp((MODEL_NORMAL_MATRIX * NORMAL).y * 0.34 + 0.76, 0.0, 1.12) * mix(0.42, 1.0, UV2.y); }
	else {
		float wild = side == 0 ? mood.x : (side == 1 ? mood.y : mood.z);
		float s = smoothstep(ph * 0.75, ph * 0.75 + 0.25, wild); float own = step(0.988, fract(sin(floor(now / 6.0 + ph * 17.0) * 12.9 + ph * 78.2) * 43758.5)); float w6 = fract(now / 6.0 + ph * 17.0); float self = own * smoothstep(0.0, 0.12, w6) * smoothstep(1.0, 0.88, w6) * 0.94;
		bool claps = fract(ph * 7.0) < 0.42 || self > s; s = max(s, self); float beat = sin(now * (claps ? 15.0 + ph * 5.0 : 5.0 + ph * 3.0) + ph * 60.0);
		mat3 m = mat3(MODEL_MATRIX); float big = length(m[1]); vec3 d = transpose(m) * (CAMERA_POSITION_WORLD - (MODEL_MATRIX * vec4(0.0, 0.62, 0.0, 1.0)).xyz); d = normalize(d); float az = atan(d.z, -d.x); bool over = az < 0.0; float el = asin(clamp(d.y, -0.99, 0.99)); int e = el > 0.375 ? 1 : 0;
		vec3 p = transpose(m) * (puck - MODEL_MATRIX[3].xyz); float g = atan(p.z, -p.x) + 0.35 * sin(now * 0.35 + ph * 90.0) * step(0.7, fract(ph * 13.0)); if (over) g = -g;
		int pose = s < 0.2 ? (g > 0.42 ? 1 : (g < -0.42 ? 2 : 0)) : (s < 0.6 ? 3 : (claps ? 6 : 4) + (beat > 0.0 ? 0 : 1));
		float a = clamp(floor(abs(az) / 0.5235988 + 0.5 + (ph - 0.5) * 0.3), 0.0, 6.0); vec4 b = box[e * 8 + pose]; vec3 r = normalize(vec3(d.z, 0.0, -d.x)); el = clamp(el, -0.2, 0.8); vec3 f = normalize(vec3(d.x, 0.0, d.z)); vec3 t = f * -sin(el) + vec3(0.0, cos(el), 0.0);
		vec3 at = vec3(-0.14, 0.62, 0.0) + r * VERTEX.x * b.x + t * mix(b.y, b.z, VERTEX.y) + f * 0.16;
		float h = max(at.y, 0.0); at.y += s * wild * abs(sin(now * (4.6 + ph * 1.6) + ph * 40.0)) * (claps ? 0.03 : 0.10); at.x += sin(now * 0.7 + ph * 50.0) * 0.018 * h; at.z += sin(now * (0.5 + 1.8 * s) + ph * 70.0) * (0.015 + 0.03 * s) * h; VERTEX = at;
		vec2 c0 = vec2(a + 7.0 * float(pose % 4), float(e * 8 + kind * 2 + pose / 4)); vec2 in_ = UV; if (over) in_.x = 1.0 - in_.x; UV = (c0 * vec2(73.0, 128.0) + 3.0 + in_ * vec2(67.0, 122.0)) / 2048.0;
		seat = 0.0; up = 1.0; int c = int(fract(mix_ * 7.3) * 5.0); skin = skins[c]; int h_ = int(fract(mix_ * 23.0) * 6.0); if (c > 2) h_ = h_ < 3 ? 0 : 4; if (kind == 1 && fract(mix_ * 11.0) < 0.55) h_ = 5; if (kind == 3 && h_ == 5) h_ = 3; hair = hairs[h_]; shirt = shirts[k]; trim = trims[k]; leg = legs[int(fract(ph * 23.0) * 6.0)];
	}
}
void fragment(){
	vec3 c = shirt;
	if (seat < 0.5) { vec4 a = texture(look, UV); if (a.a < 0.26) discard; vec4 m = texture(kit, UV); float k = clamp(a.a * 2.0 - 1.0, 0.0, 1.0); float t = m.r + m.g + m.b + m.a + k; c = a.rgb * ((shirt * m.r + trim * m.g + leg * m.b + hair * m.a + skin * k) * 2.0 + max(1.0 - t, 0.0)); }
	ALBEDO = tone(c * (COLOR.rgb * 2.1 + vec3(0.12, 0.13, 0.16)) * up) * house;
}
