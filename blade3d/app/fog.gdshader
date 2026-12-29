shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
#include "lit.gdshaderinc"
// Cold air over the ice: thin sheets one above the other, each as thick as the way of the eye through it. It drifts in
// swathes and takes the light of whatever shines there: the hall, the coloured lights, the red lamp, the LED boards.
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float thick = 1.0; uniform float high = 1.0; uniform float patchy = 0.7; uniform float light = 1.0; uniform float cold = 0.4; uniform float sheets = 12.0;
uniform float now = 0.0; // drifts on with the game, stands still with it
varying vec3 wp; varying flat float up;
void vertex(){
	float n = floor(UV2.x * 24.0 + 0.5); up = (n + 0.5) / sheets; VERTEX.y = up * high + 0.012; if (n >= sheets) VERTEX = vec3(0.0, -50.0, 0.0);
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment(){
	vec2 k = max(abs(wp.xz) - vec2(21.95, 4.42), 0.0); vec2 b = abs(wp.xz) - vec2(21.95, 4.42); float edge = 8.53 - (b.x > 0.0 && b.y > 0.0 ? length(k) : max(b.x, b.y)); if (edge < 0.0) discard;
	vec3 eye = wp - CAMERA_POSITION_WORLD; float l = length(eye); vec3 v = eye / l;
	float a = texture(noise, wp.xz * 0.036 + vec2(now * 0.0110, now * 0.0046) + up * vec2(0.05, 0.09)).r; float c = texture(noise, wp.zx * 0.105 + vec2(-now * 0.0170, now * 0.0130) - up * vec2(0.16, 0.07)).r;
	float m = smoothstep(0.36, 0.68, a * 0.62 + c * 0.38); float d = thick * mix(0.55, m * 1.25, patchy) * exp(-up * 1.7) * smoothstep(1.0, 0.45, up + (0.52 - c) * 1.1 * patchy);
	d *= mix(1.0, 1.35, exp(-edge * 0.5)); // it gathers along the boards
	float w = high / sheets / max(abs(v.y), 0.10); ALPHA = clamp((1.0 - exp(-d * w * 1.75)) * smoothstep(0.4, 2.2, l), 0.0, 1.0);
	// more towards the lamps, as fog does
	vec2 q = wp.xz / vec2(30.48, 12.95); float roofs = mix(0.80, 1.0, exp(-dot(q, q) * 0.75)) + 0.05 * cos(wp.x * 1.1424) * cos(wp.z * 0.62); // lit from above: the crests are white, what lies deep and thin is blue and grey, so that one sees it on white ice too
	float a2 = texture(noise, wp.xz * 0.036 + vec2(now * 0.0110, now * 0.0046) + (up + 0.35) * vec2(0.05, 0.09) + vec2(0.012, -0.010)).r; float top = clamp(0.42 + up * 0.75 + (a - a2) * 3.2 + (c - 0.5) * 0.7, 0.0, 1.0);
	vec3 base = mix(mix(vec3(0.66, 0.70, 0.75), vec3(0.50, 0.64, 0.81), cold), mix(vec3(0.97, 0.98, 1.0), vec3(0.84, 0.94, 1.0), cold), top) * roofs;
	vec3 o = base * mix(1.0, house, min(light, 1.0)) + beams(wp.xz) * light * 0.95 * (0.7 + 0.6 * a);
	vec3 lg = max(ledglow.rgb - 0.70 * min(ledglow.r, min(ledglow.g, ledglow.b)), 0.0); o += lg * ledglow.a * light * 0.60 * exp(-edge * 0.42);
	ALBEDO = max(o, vec3(0.0));
}
