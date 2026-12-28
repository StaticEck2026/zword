shader_type spatial;
render_mode unshaded, cull_back;
#include "lit.gdshaderinc"
// a spectator: UV.x says what a corner belongs to, UV.y how open it lies to the light, UV2.x whether it is on the arms (0.5) or the head (1)
// CUSTOM0: the way to the same corner when he has jumped up with the arms in the air
uniform float now = 0.0;
uniform vec3 mood = vec3(0.0); // how wild it is among those for blue, for red, for nobody
uniform vec3 puck = vec3(0.0);
uniform vec3 shirts[12] : source_color;
uniform vec3 trims[12] : source_color;
uniform vec3 skins[5] : source_color;
uniform vec3 hairs[6] : source_color;
uniform vec3 seats[3] : source_color;
varying flat vec3 dye;
varying float open;
void vertex(){
	int c = int(UV.x + 0.5); float ph = INSTANCE_CUSTOM.x; int k = int(INSTANCE_CUSTOM.y * 12.0 + 0.01); float mix_ = INSTANCE_CUSTOM.z; int code = int(INSTANCE_CUSTOM.w * 16.0 + 0.5); int side = code % 3;
	float wild = side == 0 ? mood.x : (side == 1 ? mood.y : mood.z);
	// some are quicker up than others; now and then one gets up by himself
	float s = smoothstep(ph * 0.75, ph * 0.75 + 0.25, wild); float own = step(0.988, fract(sin(floor(now / 6.0 + ph * 17.0) * 12.9 + ph * 78.2) * 43758.5)); float w6 = fract(now / 6.0 + ph * 17.0); s = max(s, own * smoothstep(0.0, 0.12, w6) * smoothstep(1.0, 0.88, w6) * 0.9);
	float part = UV2.x; float arms = 0.5 + 0.5 * sin(now * (6.5 + ph * 3.0) + ph * 60.0); float a = part > 0.4 && part < 0.6 ? s * mix(1.0, arms, 0.55 * step(0.35, fract(ph * 7.0))) * (own > 0.5 && wild < 0.2 ? 0.25 : 1.0) : s;
	vec3 at = VERTEX; vec3 far_ = CUSTOM0.xyz;
	// which head: short hair, long hair, a cap, a woollen hat; a foam hand for a few
	int head = int(mix_ * 10.0); bool off = false; if (c == 5) off = head > 5; if (c == 6) off = head < 3 || head > 5; if (c == 7) off = head != 6 && head != 7; if (c == 9) off = head != 8; if (c == 8) off = fract(mix_ * 977.0) > 0.035 || side == 2;
	if (head == 9 && c == 5) off = true;
	if (off) { at = vec3(0.0, 0.6, 0.0); far_ = vec3(0.0); }
	mat3 turn = mat3(1.0);
	if (part > 0.9 && !off) { // they follow the puck
		vec3 d = transpose(mat3(MODEL_MATRIX)) * (puck - MODEL_MATRIX[3].xyz); float g = clamp(atan(d.z, -d.x), -1.0, 1.0) * (0.55 + 0.45 * fract(ph * 31.0)); g += 0.35 * sin(now * 0.35 + ph * 90.0) * step(0.7, fract(ph * 13.0));
		vec2 q = at.xz - vec2(0.03, 0.0); at.xz = vec2(q.x * cos(g) + q.y * sin(g), -q.x * sin(g) + q.y * cos(g)) + vec2(0.03, 0.0);
	}
	if (c == 11) { dye = seats[code / 3]; } else { at += far_ * a; at.y += s * wild * abs(sin(now * (4.6 + ph * 1.6) + ph * 40.0)) * 0.11; at.x += sin(now * 0.7 + ph * 50.0) * 0.018 * at.y; at.z += sin(now * (0.5 + 1.8 * s) + ph * 70.0) * (0.015 + 0.03 * s) * at.y; }
	VERTEX = at;
	vec3 skin = skins[int(fract(mix_ * 91.0) * 5.0)]; vec3 hair = hairs[int(fract(mix_ * 57.0) * 6.0)];
	if (c != 11) dye = c == 0 ? skin : c == 1 ? shirts[k] : c == 2 ? trims[k] : c == 3 ? (fract(ph * 23.0) < 0.6 ? vec3(0.035, 0.055, 0.13) : vec3(0.05, 0.05, 0.06)) : c == 4 ? vec3(0.03) : c == 5 || c == 6 ? hair : c == 10 ? vec3(0.02) : c == 8 ? (side == 0 ? vec3(0.04, 0.16, 0.66) : vec3(0.70, 0.03, 0.06)) : shirts[k];
	open = UV.y;
}
void fragment(){ vec3 n = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz; float up = clamp(n.y * 0.32 + 0.74, 0.0, 1.1) * mix(0.42, 1.0, open); ALBEDO = tone(dye * (COLOR.rgb * 2.1 + vec3(0.12, 0.13, 0.16)) * up) * house; }
