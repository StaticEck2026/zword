shader_type canvas_item;
// what is not in focus runs into soft discs; what is sharp does not bleed into them
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;
uniform sampler2D far : repeat_disable, filter_linear;
uniform float dof = 0.0;
uniform float edge = 0.0;
uniform float colour = 1.0;
uniform float contrast = 1.0;
void fragment(){
	vec3 c = texture(screen, SCREEN_UV).rgb;
	if (dof > 0.0) {
		vec2 asp = vec2(SCREEN_PIXEL_SIZE.x / SCREEN_PIXEL_SIZE.y, 1.0) * 0.020 * dof; float me = texture(far, SCREEN_UV).r; vec3 sum = c; float all = 1.0; float a0 = fract(sin(dot(floor(FRAGCOORD.xy), vec2(12.9898, 78.233))) * 43758.5453) * 0.9;
		for (int i = 1; i <= 24; i++) {
			float r = sqrt(float(i) / 24.0); float a = float(i) * 2.399963 + a0; vec2 uv = SCREEN_UV + vec2(cos(a), sin(a)) * asp * r; vec2 q = texture(far, uv).rg;
			// a sample counts when its own disc reaches this far; things behind only over things as unsharp
			float b = q.g > 0.5 ? min(q.r, me) : q.r; float w = smoothstep(r - 0.12, r + 0.12, b + 0.02) * (q.g > 0.5 ? 1.0 : 1.0); sum += texture(screen, uv).rgb * w; all += w;
		}
		c = sum / all;
	}
	float l = dot(c, vec3(0.299, 0.587, 0.114)); c = mix(vec3(l), c, colour); c = (c - 0.5) * contrast + 0.5;
	vec2 e = (UV - 0.5) * vec2(1.15, 1.0); c *= 1.0 - edge * smoothstep(0.30, 0.85, length(e)) * 0.95;
	COLOR = vec4(clamp(c, 0.0, 1.0), 1.0);
}
