shader_type spatial;
render_mode unshaded, cull_back;
#include "led.gdshaderinc"
uniform sampler2D tex : source_color, filter_linear, repeat_disable;
uniform int kinds[4]; uniform float ps[4];
uniform float power = 1.0; uniform float dots = 1.0; uniform bool below = false; uniform bool door = false;
varying vec3 wp;
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
vec3 lamp(vec2 d, float row){ return texture(tex, vec2(clamp(d.x, 0.5, LED.x - 0.5) / LED.x, (row * LED.y + clamp(d.y, 0.5, LED.y - 0.5)) / (LED.y * 10.0))).rgb; }
void fragment(){
	if (door && abs(wp.z) < 1.99 && wp.x > 30.0) discard;
	float u = UV.x; int s = int(floor(mod(u, 4.0))); vec2 d = vec2(fract(u) * LED.x, (1.0 - UV.y) * LED.y); vec2 f = vec2(fwidth(UV.x) * LED.x, fwidth(UV.y) * LED.y);
	float near = smoothstep(0.45, 0.22, max(f.x, f.y)) * dots; vec2 at = near > 0.0 ? mix(d, floor(d) + 0.5, step(max(f.x, f.y), 0.45)) : d;
	vec4 q = led_at(at, kinds[s], ps[s]); float row = float(s) + (q.z > 0.5 ? 4.0 : 0.0); vec3 c = vec3(0.0);
	// from far off many lamps fall on one point of the picture
	vec2 w = max(f - 1.0, 0.0) * 0.5; for (int i = 0; i < 4; i++) c += lamp(q.xy + vec2((float(i) - 1.5) * 0.5 * w.x, (i == 1 || i == 2 ? 0.5 : -0.5) * w.y), row) * 0.25;
	c = mix(c, vec3(1.0), q.w * 0.85); vec2 o = fract(d) - 0.5; c *= mix(1.0, 0.42 + 0.72 * smoothstep(0.50, 0.30, length(o)), near);
	// a face that shines loses a little when one looks along it
	c *= power * mix(0.80, 1.0, smoothstep(0.0, 0.35, abs(dot(NORMAL, VIEW)))); c = min(c, vec3(1.0));
	float rim = max(smoothstep(0.030, 0.022, UV.y), smoothstep(0.970, 0.978, UV.y)); ALBEDO = mix(c, vec3(0.030, 0.040, 0.065), rim);
}
