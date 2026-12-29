// the picture of the LED boards: ten rows in one texture. A section of the wall shows the row it had or the one that comes;
// which of the two at which lamp, that is the transition.
const vec2 LED = vec2(1328.0, 48.0);
float led_r(vec2 p){ return fract(sin(dot(floor(p), vec2(12.9898, 78.233))) * 43758.5453); }
// d: lamp counted from the left and from above; gives the place in that row, and in z 0 the old, 1 the new; w: a bright edge
vec4 led_at(vec2 d, int kind, float p){
	float e = p * p * (3.0 - 2.0 * p); if (kind == 0 || p >= 1.0) return vec4(d, 1.0, 0.0);
	if (kind == 1) { float o = (1.0 - e) * LED.x; return d.x > o ? vec4(d.x - o, d.y, 1.0, 0.0) : vec4(d.x + LED.x - o, d.y, 0.0, 0.0); }
	if (kind == 2) { float o = (1.0 - e) * LED.y; return d.y > o ? vec4(d.x, d.y - o, 1.0, 0.0) : vec4(d.x, d.y + LED.y - o, 0.0, 0.0); }
	float on = 0.0; float edge = 0.0;
	if (kind == 3) on = step(d.x, p * (LED.x + 160.0));
	else if (kind == 4) { float a = abs(d.x - LED.x * 0.5); float r = e * (LED.x * 0.5 + 8.0); on = step(a, r); edge = step(r, a) * step(a, r + 5.0); }
	else if (kind == 5) { float s = clamp(p * 1.8 - d.x / LED.x * 0.8, 0.0, 1.0); on = step(fract(d.x / 41.5), s); }
	else if (kind == 6) { vec2 c = floor(d / 12.0); float s = c.x / 111.0 * 0.6 + led_r(c) * 0.25 + mod(c.x + c.y, 2.0) * 0.12; on = step(s, p); edge = step(s - 0.03, p) * (1.0 - on); }
	else if (kind == 7) on = step(led_r(floor(d / 2.0)) * 0.7 + (1.0 - d.y / LED.y) * 0.3, p);
	else if (kind == 8) { // ice that breaks: splinters from the middle outwards
		vec2 g = d / vec2(34.0, 24.0); vec2 b = vec2(0.0); float m1 = 9.0; float m2 = 9.0;
		for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 c = floor(g) + vec2(float(x), float(y)); vec2 o = c + vec2(led_r(c), led_r(c + 7.3)); float l = distance(g, o); if (l < m1) { m2 = m1; m1 = l; b = c; } else if (l < m2) m2 = l; }
		float s = abs(b.x * 34.0 - LED.x * 0.5) / (LED.x * 0.5) * 0.65 + led_r(b + 3.1) * 0.30; on = step(s, p - 0.05); edge = step(m2 - m1, 0.10) * step(s, p + 0.18) * (1.0 - smoothstep(0.75, 1.0, p)); }
	else if (kind == 9) on = step(fract((d.x + d.y) / 96.0), e * 1.02);
	else if (kind == 10) { float a = abs(d.y - 24.0); on = step(a, e * 25.0); edge = step(e * 25.0, a) * step(a, e * 25.0 + 2.0); }
	else if (kind == 11) { float a = length(vec2(mod(d.x, 83.0) - 41.5, d.y - 24.0)); on = step(a, e * 50.0); edge = step(e * 50.0, a) * step(a, e * 50.0 + 2.0); }
	else if (kind == 12) on = step(led_r(d), p);
	return vec4(d, on, edge);
}
