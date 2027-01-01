extends Node3D
# The evening round the match: the teams come out in the dark, goals are shown again from several sides, the stands sing. All of it can be
# switched off, each part by itself (x0 to x8 in the debug mode) or everything at once (hud.set_.gala): then the game is as it was before.
enum { SOUND, FILMS, TV, CHEERS, SHOW, ICE, CLOTH, DUEL, FEEL }
var play: Node3D
var r: Object
var hud: Control
func on(k: int) -> bool: return hud.set_.get("gala", false) and play.tune.v["x%d" % k] > 0.5
# what the rules have to know of it
func tell() -> void:
	r.film(on(FILMS)); r.gala(on(CHEERS), [1, 2, 0][clampi(hud.set_.get("draw", 0), 0, 2)] if on(DUEL) else 0)
	if not on(SHOW) and showing(): skip()
func busy() -> bool: return filming() or showing()
func restart() -> void:
	tell(); due = -1.0; was = -1; wipe = 9.0; then = Callable(); look = ""; tapping = 0.0; hush = false; middle = false; cuts = []; waits = []; list_ = []
	if on(SHOW) and play.own.is_empty() and play.side < 3 and r.count() == 12 and OS.get_environment("NOSHOW") == "": r.enter(); start_show()
	elif lit: lights_up()

# ---------------------------------------------------------------- shown again
# what is seen: from so many seconds before the goal, to so many after, how fast, from where
const LOOKS := {"sky": [-2.7, 0.55, 0.80, "FROM THE SKY"], "net": [-0.95, 0.55, 0.32, "BEHIND THE NET"], "goal": [-0.85, 0.30, 0.30, "INSIDE THE GOAL"], "corner": [-1.15, 0.60, 0.36, "FROM THE CORNER"], "him": [-1.25, 0.40, 0.36, "THE SCORER"], "top": [-1.0, 0.45, 0.32, "STRAIGHT ABOVE"]}
var due := -1.0 # seconds till it is shown
var was := -1 # who was celebrated a moment ago
var what := -1
var cuts := [] # the looks still to come
var look := ""
var t := 0.0
var end_ := 0.0
var start_ := 0.0
var mark_ := 0.0
var goal_x := 1.0
var hero := -1
var at := Vector3.ZERO # what the camera follows, softly
var eye := Vector3.ZERO
var side_ := 1.0
var wipe := 9.0 # the crest that goes across: seconds since it began
var then := Callable() # what happens behind it
var turn := 0
var big := false
var taps := false
var tried := false
var flash := 9.0
var ran := 0.0 # seconds since the first picture of it
func filming() -> bool: return look != ""
func swipe(f: Callable) -> void: wipe = 0.0; then = f; play.sound("wipe", -11.0)
func scored(x: float) -> void: if on(FILMS): due = 4.2; goal_x = signf(x); tried = false
# a shoot-out: only what decided it
func decided() -> void: if on(FILMS): due = 1.7; tried = true; goal_x = signf(r.puck().origin.x)
func watch(dt: float) -> void:
	var h: int = r.hero(); if h >= 0: what = r.cheering(); hero = h; if due >= 0.0: due = maxf(due, 0.35)
	if due < 0.0: return
	if h < 0: due = minf(due, 0.36 if was >= 0 else due) - dt
	was = h
	if r.drawing() or r.stage() == 2 or hud.sheet or play.scene: due = -1.0; was = -1; return
	if due <= 0.0: due = -1.0; was = -1; if r.film_goal() > 0.0 and not waits_wipe(): swipe(roll)
func waits_wipe() -> bool: return wipe < 0.34 and then.is_valid()
func roll() -> void:
	big = r.period() > 3 or tried or hud.banner == "HAT TRICK!"; var near: Array = [["sky", "net"], ["sky", "corner"], ["him", "goal"], ["sky", "top"], ["corner", "net"], ["sky", "him"]][turn % 6]; turn += 1
	cuts = (["sky", "him", "net"] if turn % 2 == 0 else ["sky", "corner", "goal"]) if big else near.duplicate(); taps = on(CHEERS) and what != 3 and r.period() <= 3 and not tried
	start_ = -minf(3.4, maxf(r.film_long() - r.film_goal() - 0.1, 0.6)); if r.film_begin(-start_, 0.9) <= 0.0: cuts = []; look = ""; return
	hud.down = {}; hud.thumb = -1; hud.knob = Vector2.ZERO; mark_ = r.film_mark(); ran = 0.0; if tried or hero < 0 or hero >= r.count(): hero = nearest()
	next()
func nearest() -> int:
	r.film_at(mark_ - 0.9); var best := 0; var d := INF; var p: Vector3 = r.puck().origin
	for i in r.count(): if r.role(i) != 0 and r.place(i).origin.distance_to(p) < d: d = r.place(i).origin.distance_to(p); best = i
	return best
func next() -> void:
	if cuts.is_empty(): swipe(back); return
	look = cuts.pop_front(); t = mark_ + maxf(LOOKS[look][0], start_); end_ = mark_ + LOOKS[look][1]; r.film_at(t); var p: Vector3 = r.puck().origin; at = p; side_ = signf(p.z) if absf(p.z) > 0.6 else 1.0; flash = 0.0; eye = Vector3.INF; play.settle()
func back() -> void: look = ""; cuts = []; r.film_end(taps); r.film(on(FILMS)); play.settle(); tapping = 5.0 if taps else 0.0; hush = true; fresh_ = true; middle = true; play.joy = 0.0; if taps: play.sound("clap", -13.0); play.crowd.rise(r.team(maxi(r.hero(), 0)), 0.5, 3.0)
func skip() -> void:
	if waits_wipe() or filming() and ran < 0.3: return # the press that ended the cheering does not end this as well
	if filming(): cuts = []; swipe(back)
	elif showing(): swipe(func(): r.enter_done(); lights_up(); play.settle())
# any fresh press while something is shown. True: it was for us
func takes(e: InputEvent) -> bool:
	if not busy() and not waits_wipe(): return false
	if e is InputEventScreenTouch and e.pressed and hud.corner().grow(14).has_point(e.position): return false
	if (e is InputEventScreenTouch and e.pressed) or (e is InputEventJoypadButton and e.pressed and e.button_index != JOY_BUTTON_START) or (e is InputEventKey and e.pressed and not e.echo and not e.physical_keycode in [KEY_ESCAPE]): skip(); return true
	return e is InputEventScreenTouch or e is InputEventScreenDrag
# one picture of the film; false: the match goes on
func run_film(dt: float) -> bool:
	if not filming(): return false
	if play.paused: return true
	flash += dt; ran += dt; var q: Array = LOOKS[look]; var before := t; var pace: float = q[2]
	if look == "sky": pace = lerpf(0.95, 0.5, smoothstep(mark_ - 1.5, mark_ - 0.4, t))
	t += dt * pace; r.film_at(minf(t, end_)); if before < mark_ and t >= mark_: play.beacon.fire(goal_x * 20.0); play.yell("cheer", -15.0); play.sound("net", -10.0, 0.6)
	if t >= end_ and not waits_wipe(): next()
	return filming()
func pace_() -> float: return LOOKS[look][2] if filming() else 1.0
func film_view(dt: float) -> void:
	var p: Vector3 = r.puck().origin; var s := goal_x; var pos: Vector3; var see: Vector3; var fov := 40.0; var k := clampf((t - mark_ + 1.0) / 1.5, 0.0, 1.0); at = at.lerp(p, 1.0 - exp(-dt * 7.0)) if (p - at).length() < 9.0 else p
	match look:
		"sky": pos = Vector3(lerpf(at.x, s * 20.0, 0.45) - s * 9.5, lerpf(9.2, 6.4, k), at.z * 0.55 - side_ * 2.5); see = at.lerp(Vector3(s * 27.0, 0.6, 0.0), lerpf(0.30, 0.75, k)) + Vector3(0, 0.4, 0); fov = lerpf(44.0, 32.0, k)
		"net": pos = Vector3(s * 30.05, 2.05, -side_ * 1.5); see = at.lerp(Vector3(s * 25.5, 0.6, 0.0), 0.35) + Vector3(0, 0.45, 0); fov = lerpf(50.0, 44.0, k)
		"goal": pos = Vector3(s * 27.98, 0.86, side_ * 0.18); see = Vector3(s * 20.0, 0.75, 0.0).lerp(at + Vector3(0, 0.5, 0), 0.72); fov = 66.0
		"corner": pos = Vector3(s * 21.6, 1.25, side_ * 11.9); see = at.lerp(Vector3(s * 27.0, 0.65, 0.0), 0.5) + Vector3(0, 0.35, 0); fov = lerpf(40.0, 30.0, k)
		"top": pos = Vector3(s * 24.6, 8.6, 0.02); see = Vector3(s * lerpf(23.4, 25.4, k), 0.0, at.z * 0.25); fov = 46.0
		"him":
			var h: Transform3D = r.place(hero); var z: float = -signf(h.origin.z) if absf(h.origin.z) > 2.0 else -side_; pos = h.origin + Vector3(s * 2.7, 1.35, z * 3.9); pos.z = clampf(pos.z, -12.2, 12.2); if (pos - Vector3(s * 28.0, 1.0, 0)).length() < 1.9: pos.x = s * 25.6
			see = (h.origin + Vector3(0, 0.95, 0)).lerp(at, 0.22); fov = 38.0
	if eye == Vector3.INF: eye = pos
	eye = eye.lerp(pos, 1.0 - exp(-dt * 6.0)); var c: Camera3D = play.get_parent().cam; c.near = 0.05; c.fov = fov; c.position = eye; var d := see - eye; c.look_at(eye + (d if d.length() > 0.2 else Vector3(-s, 0, 0)), Vector3.UP if look != "top" else Vector3(s, 0, 0))

# ---------------------------------------------------------------- they come out
var lit := false # the hall is dark
var cones := []
var show_t := 0.0
var dim := 1.0
var spots := [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO]
var list_ := [] # who is out already, for the card
var last := 0
var shot := ""
var shot_from := 0.0
var smoke: CPUParticles3D
func showing() -> bool: return r != null and r.entering().x >= 0
func start_show() -> void:
	hud.down = {}; hud.thumb = -1; hud.knob = Vector2.ZERO; lit = true; windows(0.28); show_t = 0.0; dim = 0.22; list_ = []; last = 0; shot = ""; play.interval.gate(0.0); play.leds.say("TONIGHT: BLUE AGAINST RED", "PLEASE WELCOME YOUR TEAM", "BLUE", 20.0, 12, "STICKS");
	if cones.is_empty(): build()
	for c in cones: c.visible = true
	smoke.emitting = true; smoke.visible = true
func lights_up() -> void:
	lit = false; windows(1.0); for c in cones: c.visible = false
	smoke.emitting = false; play.interval.gate(-1.0); for m in play.men.men: m.node.visible = true
	RenderingServer.global_shader_parameter_set("house", play.tune.v.house); RenderingServer.global_shader_parameter_set("beam_col", Vector4(0, 0, 0, 0)); play.leds.say("BLUE", "AGAINST RED - HERE WE GO!", "BLUE", 4.0, 12, "STICKS"); play.sound("cheer", -7.0); play.crowd.rise(0, 0.9, 4.0)
# the boxes and the passages behind the stands are dark as well
func windows(k: float) -> void: var m: Node3D = play.get_parent(); for n in ["suite", "portal", "tube"]: if m.PAINT.has(n): m.material(n).set_shader_parameter("glow", m.PAINT[n][1] * k); m.material(n, true).set_shader_parameter("glow", m.PAINT[n][1] * k)
# cones of light from the roof, and smoke at the gate
func build() -> void:
	for i in 4:
		var m := MeshInstance3D.new(); var q := CylinderMesh.new(); q.top_radius = 0.16; q.bottom_radius = 3.1; q.height = 1.0; q.radial_segments = 40; q.rings = 1; q.cap_top = false; q.cap_bottom = false; m.mesh = q; var s := ShaderMaterial.new(); s.shader = Shader.new()
		s.shader.code = "shader_type spatial; render_mode unshaded, blend_add, depth_draw_never, cull_back; uniform vec3 col; uniform float strong = 1.0; varying vec3 n; varying vec3 w; varying float h; void vertex(){ h = VERTEX.y + 0.5; n = normalize(MODEL_NORMAL_MATRIX * NORMAL); w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; } void fragment(){ vec3 v = normalize(CAMERA_POSITION_WORLD - w); float f = abs(dot(normalize(n), v)); float a = pow(f, 2.4) * mix(0.10, 1.0, pow(h, 1.5)) * strong; ALBEDO = col * a; }"
		m.material_override = s; m.custom_aabb = AABB(Vector3(-4, -1, -4), Vector3(8, 2, 8)); m.visible = false; add_child(m); cones.append(m)
	smoke = CPUParticles3D.new(); smoke.amount = 26; smoke.lifetime = 2.6; smoke.preprocess = 1.5; smoke.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; smoke.emission_box_extents = Vector3(0.6, 0.15, 1.5); smoke.position = Vector3(30.9, 0.3, 0); smoke.direction = Vector3(-1, 0.16, 0); smoke.spread = 24.0; smoke.initial_velocity_min = 0.7; smoke.initial_velocity_max = 2.3; smoke.gravity = Vector3(0, 0.12, 0); smoke.damping_min = 0.3; smoke.damping_max = 0.8; smoke.angle_max = 360.0; smoke.angular_velocity_min = -20.0; smoke.angular_velocity_max = 20.0; smoke.scale_amount_min = 1.0; smoke.scale_amount_max = 2.1
	var g := Gradient.new(); g.offsets = PackedFloat32Array([0.0, 0.25, 1.0]); g.colors = PackedColorArray([Color(0.62, 0.74, 1.0, 0.0), Color(0.62, 0.74, 1.0, 0.20), Color(0.55, 0.68, 1.0, 0.0)]); smoke.color_ramp = g; var b := QuadMesh.new(); b.size = Vector2(1.3, 1.3); b.material = puff(); smoke.mesh = b; smoke.emitting = false; smoke.visible = false; add_child(smoke)
var puff_: StandardMaterial3D
func puff() -> StandardMaterial3D:
	if puff_ != null: return puff_
	var n := 48; var im := Image.create(n, n, false, Image.FORMAT_RGBA8); var f := FastNoiseLite.new(); f.frequency = 0.07; f.seed = 4
	for y in n: for x in n: var d := Vector2(x - n * 0.5 + 0.5, y - n * 0.5 + 0.5).length() / (n * 0.5); im.set_pixel(x, y, Color(1, 1, 1, clampf(pow(maxf(1.0 - d, 0.0), 1.4) * (0.75 + 0.7 * f.get_noise_2d(x, y)), 0.0, 1.0)))
	im.generate_mipmaps(); puff_ = StandardMaterial3D.new(); puff_.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; puff_.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; puff_.vertex_color_use_as_albedo = true; puff_.albedo_texture = ImageTexture.create_from_image(im); puff_.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; puff_.billboard_keep_scale = true; puff_.render_priority = 5; puff_.no_depth_test = false; return puff_
func run_show(dt: float) -> void:
	if not lit: return
	var e: Vector3i = r.entering()
	if e.x < 0: lights_up(); return
	if show_t == 0.0: play.sound("riser", -9.0)
	show_t += dt; var now := e.x / 60.0; var open := smoothstep(1.25, 2.1, now); play.interval.gate(open)
	for i in play.men.men.size(): if i < r.count() and r.team(i) == 0: play.men.men[i].node.visible = r.place(i).origin.x < 36.6
	if e.y != last:
		last = e.y; if e.z >= 0: list_.append(e.z); play.sound("cheer" if e.y == 1 else "push0", -9.0 if e.y == 1 else -12.0); play.crowd.rise(0, 0.55 + 0.05 * e.y, 2.0); play.crowd.snaps = 10.0
	# a light on the visitors, one on the gate, two go along with whoever comes
	var lead: Vector3 = r.place(list_[0]).origin if list_.size() > 0 else Vector3(29.5, 0, 0); var tail: Vector3 = r.place(list_[-1]).origin if list_.size() > 0 else Vector3(29.0, 0, 0); var red := Vector2(7.6 * signf(r.place(6).origin.x), 3.2 * sin(now * 0.9)); var a := now * 1.7; var done: bool = list_.size() == 6 and absf(tail.x) < 9.0 and tail.z > -7.0 and lead.x < 12.0
	var want := [red, Vector2(26.5, 0) if list_.is_empty() else Vector2(tail.x, tail.z), Vector2(lead.x, lead.z) if list_.size() > 0 else Vector2(18.0 + 5.0 * cos(a), 6.5 * sin(a)), Vector2(14.0 * cos(a * 0.6), 7.5 * sin(a * 0.9)) if list_.size() < 3 else Vector2(r.place(list_[list_.size() / 2]).origin.x, r.place(list_[list_.size() / 2]).origin.z)]
	for i in 4: spots[i] = (spots[i] as Vector2).lerp(want[i], 1.0 - exp(-dt * (5.0 if now > 0.1 else 99.0)))
	dim = move_toward(dim, 0.30 if not done else 0.55, dt * 0.35); var k := smoothstep(0.0, 0.5, now)
	RenderingServer.global_shader_parameter_set("house", play.tune.v.house * dim); RenderingServer.global_shader_parameter_set("beam_a", Vector4(spots[0].x, spots[0].y, spots[1].x, spots[1].y)); RenderingServer.global_shader_parameter_set("beam_b", Vector4(spots[2].x, spots[2].y, spots[3].x, spots[3].y)); RenderingServer.global_shader_parameter_set("beam_col", Vector4(0.98, 1.02, 1.12, 0.95 * k))
	for i in 4: cone(cones[i], Vector3([-9.0, 15.0, 9.0, -3.0][i], 17.5, [10.0, -9.0, 10.5, -10.0][i]), Vector3(spots[i].x, 0.0, spots[i].y), [Color(1.0, 0.72, 0.72), Color(0.78, 0.88, 1.0), Color(0.78, 0.88, 1.0), Color(0.78, 0.88, 1.0)][i], k * 0.5)
func cone(m: MeshInstance3D, from: Vector3, to: Vector3, col: Color, strong: float) -> void:
	var d := from - to; var l := d.length(); var y := d / l; var x := y.cross(Vector3(0, 0, 1)).normalized(); m.transform = Transform3D(Basis(x, y * l, x.cross(y)), (from + to) * 0.5); m.material_override.set_shader_parameter("col", Vector3(col.r, col.g, col.b)); m.material_override.set_shader_parameter("strong", strong)
func show_view(dt: float) -> void:
	var now: float = r.entering().x / 60.0; var c: Camera3D = play.get_parent().cam; var n := list_.size(); var pos: Vector3; var see: Vector3; var fov := 44.0; var cut := "hall" if now < 1.5 else ("gate" if n < 4 else ("way" if absf(r.place(list_[0]).origin.x) > 10.0 or r.place(list_[0]).origin.z > -0.5 else "line")); c.near = 0.1
	var fresh := cut != shot; if fresh: shot_from = now
	shot = cut; var lead: Vector3 = r.place(list_[0]).origin if n > 0 else Vector3(30, 0, 0); var s := signf(r.place(6).origin.x); if s == 0.0: s = 1.0
	match cut:
		"hall": pos = Vector3(lerpf(-16.0, -12.0, now / 1.5), lerpf(8.0, 6.2, now / 1.5), 7.0); see = Vector3(14.0, 1.5, -1.0); fov = 50.0
		"gate": # beside the goal, they come right past it
			var k := smoothstep(1.5, 4.2, now); pos = Vector3(lerpf(22.6, 21.2, k), lerpf(1.0, 1.35, k), lerpf(4.2, 3.2, k)); var who: Vector3 = r.place(list_[mini(1, n - 1)]).origin if n > 0 else Vector3(30.4, 0, 0.4); see = Vector3(30.2, 1.35, 0.9).lerp(Vector3(clampf(who.x, 17.0, 30.2), 1.0, who.z), smoothstep(3.0, 3.8, now) * 0.9); fov = 46.0
		"way": # along with the first of them
			var m: Vector3 = lead.lerp(r.place(list_[mini(n - 1, 2)]).origin, 0.12); pos = Vector3(m.x - 3.2, 1.75, clampf(m.z - 6.2, -8.0, 7.0)); see = m + Vector3(0.5, 0.95, 0); fov = 50.0
		"line": # slowly past their faces
			var k: float = clampf((now - shot_from) / 5.5, 0.0, 1.0); pos = Vector3(-s * 3.7, 1.62, lerpf(-6.3, 4.9, k)); see = Vector3(-s * 8.0, 1.12, lerpf(-3.6, 3.6, k)); fov = 50.0
	if fresh: eye = pos; at = see
	var q := 1.0 - exp(-dt * (9.0 if cut == "way" else 3.2)); eye = eye.lerp(pos, q); at = at.lerp(see, q); c.fov = fov; c.position = eye; c.look_at(at)

# ---------------------------------------------------------------- what is heard
var waits := [] # sounds that come a moment later: [seconds, name, db, pitch]
func later(sec: float, n: String, db: float, pitch := 1.0) -> void: waits.append([sec, n, db, pitch])
var heat := 0.0 # how excited they are, 0 to 1
var roar: AudioStreamPlayer
var glide: AudioStreamPlayer
var song := 9.0
var leads := 0 # which team they sing for next
func loop(n: String) -> AudioStreamPlayer: var v := AudioStreamPlayer.new(); var h: AudioStreamWAV = load("res://snd/%s.wav" % n); h.loop_mode = AudioStreamWAV.LOOP_FORWARD; h.loop_end = int(h.get_length() * h.mix_rate); v.stream = h; v.volume_db = -60.0; add_child(v); v.play(); return v
func hear(dt: float) -> void:
	var yes: bool = on(SOUND) and hud.set_.sound; roar.stream_paused = not yes or not play.people(); glide.stream_paused = not yes or busy() or play.paused or play.scene
	if not yes: heat = 0.0; return
	if play.paused: return
	for w in waits: w[0] -= dt; if w[0] <= 0.0: play.sound(w[1], w[2], w[3])
	waits = waits.filter(func(w): return w[0] > 0.0)
	var p: Vector3 = r.puck().origin; var h: int = r.holder(); var want := 0.10; var late: bool = r.period() >= 3 and r.clock() >= 0.0 and r.clock() < 120.0 and absi(r.score(0) - r.score(1)) < 2
	if r.stage() == 0 and not r.paused() and not r.drawing():
		if h >= 0: var x: float = p.x * r.way(r.team(h)); want = 0.16 + 0.55 * smoothstep(8.0, 25.0, x) * (1.0 - 0.45 * smoothstep(5.0, 12.0, absf(p.z)))
		else: want = 0.15 + 0.5 * smoothstep(17.0, 27.0, absf(p.x)) * smoothstep(8.0, 2.0, absf(p.z))
		if late or r.duel() >= 0: want += 0.25
	want = maxf(want, maxf(play.crowd.mood.x, play.crowd.mood.y) * 0.9); if lit: want = 0.35
	heat = lerpf(heat, clampf(want, 0.0, 1.0), 1.0 - exp(-dt * (3.0 if want > heat else 0.7))); roar.volume_db = lerpf(-40.0, -11.0, pow(heat, 0.6)); roar.pitch_scale = 0.94 + 0.12 * heat
	# his own skates
	var y: int = r.you(); var v: float = r.velocity(y).length() if y >= 0 and y < r.count() else 0.0; var g := clampf(v / 9.5, 0.0, 1.0); glide.volume_db = lerpf(glide.volume_db, lerpf(-46.0, -21.0, pow(g, 0.5)) + 5.0 * r.carve(y), 1.0 - exp(-dt * 12.0)); glide.pitch_scale = 0.78 + 0.34 * g + 0.10 * r.carve(y)
# instead of the plain organ: they sing with the play
func sing(dt: float) -> void:
	song -= dt * (1.5 if heat > 0.5 else 1.0); if song > 0.0 or busy() or due >= 0.0: return
	song = randf_range(13.0, 24.0); var d: int = r.score(0) - r.score(1); var short: int = r.on_ice(0) - r.on_ice(1); var n: String
	if short > 0: n = ["charge", "chant_go", "stomp"].pick_random()
	elif short < 0 or r.holder() >= 0 and r.team(r.holder()) == 1 and r.puck().origin.x * r.way(1) > 6.0: n = "chant_def"
	elif r.drawing() or r.paused(): n = ["organ0", "organ1", "organ2", "stomp", "charge"].pick_random()
	elif d < 0: n = ["chant_go", "chant_go", "stomp", "charge"].pick_random()
	else: n = ["chant_go", "chant_hey", "stomp", "organ1", "clap"].pick_random()
	play.sound(n, {"chant_go": -12.0, "chant_def": -12.0, "chant_hey": -14.0, "stomp": -10.0, "charge": -14.0, "clap": -14.0}.get(n, -17.0)); if n in ["stomp", "chant_go", "chant_def"]: play.crowd.rise(0, 0.25, 4.0)
func horn(s: int) -> void:
	if s == 0: play.sound("horn2", -5.0); later(2.3, "goalsong", -9.0)
	else: play.sound("horn", -13.0)

# ---------------------------------------------------------------- what is felt
var beats := [] # [seconds till then, how long, how strong]
func feel(kind: String, strong := 1.0) -> void:
	if not on(FEEL) or not hud.set_.buzz: return
	var p: Array = {"tick": [[0.0, 9, 0.22]], "hit": [[0.0, 45, 1.0], [0.08, 25, 0.4]], "hurt": [[0.0, 90, 1.0], [0.13, 50, 0.6]], "post": [[0.0, 16, 1.0], [0.05, 30, 0.35]], "shot": [[0.0, 22, 0.7]], "slap": [[0.0, 32, 1.0]], "got": [[0.0, 12, 0.35]], "save": [[0.0, 26, 0.6]], "goal": [[0.0, 220, 1.0], [0.32, 90, 0.8], [0.50, 90, 0.8], [0.68, 260, 1.0]], "against": [[0.0, 180, 0.5]], "siren": [[0.0, 320, 0.7]], "punch": [[0.0, 36, 0.9]], "stop": [[0.0, 30, 0.25]], "big": [[0.0, 150, 1.0]]}[kind]
	for q in p: beats.append([q[0], q[1], q[2] * strong])
func pulse(dt: float) -> void:
	if beats.is_empty(): return
	for b in beats: b[0] -= dt
	for b in beats.filter(func(q): return q[0] <= 0.0):
		if hud.pad: for d in Input.get_connected_joypads(): Input.start_joy_vibration(d, 0.7 * b[2], b[2], maxf(b[1], 40) / 1000.0)
		else: Input.vibrate_handheld(b[1], clampf(b[2], 0.05, 1.0))
	beats = beats.filter(func(q): return q[0] > 0.0)

# ---------------------------------------------------------------- breath in the cold
var breaths: MultiMesh
var air := [] # [place, speed, age, size]
var next_ := []
func breathe(dt: float) -> void:
	if not on(CLOTH) or play.scene: if breaths != null: breaths.visible_instance_count = 0
	if not on(CLOTH) or play.scene: air.clear(); return
	if breaths == null:
		breaths = MultiMesh.new(); breaths.transform_format = MultiMesh.TRANSFORM_3D; breaths.use_colors = true; var q := QuadMesh.new(); q.size = Vector2.ONE; var m: StandardMaterial3D = puff().duplicate(); m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; m.billboard_keep_scale = true; q.material = m; breaths.mesh = q; breaths.instance_count = 40; breaths.visible_instance_count = 0; var o := MultiMeshInstance3D.new(); o.multimesh = breaths; o.custom_aabb = AABB(Vector3(-32, 0, -15), Vector3(64, 4, 30)); add_child(o)
	var cam: Vector3 = play.get_parent().cam.position; dt *= pace_(); while next_.size() < r.count() + 1: next_.append(randf() * 2.0)
	for i in r.count() + 1:
		next_[i] -= dt; if next_[i] > 0.0: continue
		var tired: float = 1.0 - r.breath(i) if i < r.count() else 0.3; next_[i] = lerpf(2.5, 1.1, clampf(tired * 1.5, 0.0, 1.0)) * randf_range(0.85, 1.15); var w: Transform3D = r.place(i); if (w.origin - cam).length() > 15.0 or air.size() > 36: continue
		var f: PackedVector3Array = r.marks(i); if f.size() < 5: continue
		var head: Vector3 = w * f[4]; if head.y < 0.5: continue
		var v: Vector3 = r.velocity(i); for k in 2: air.append([head + w.basis.z * 0.17 + Vector3(0, -0.03, 0), v * 0.55 + w.basis.z * (0.75 - 0.25 * k) + Vector3(0, 0.07, 0), -0.10 * k, randf_range(0.85, 1.15)])
	var n := 0
	for a in air:
		a[2] += dt; if a[2] < 0.0: a[0] += r.velocity(0) * 0.0; continue
		a[1] *= exp(-dt * 2.6); a[0] += a[1] * dt; if n >= 40: break
		var k: float = a[2] / 1.05; var s: float = (0.10 + 0.38 * sqrt(k)) * a[3]; breaths.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3(s, s, s)), a[0])); breaths.set_instance_color(n, Color(0.93, 0.97, 1.0, 0.30 * smoothstep(0.0, 0.12, k) * (1.0 - k) * (1.0 - smoothstep(9.0, 15.0, (a[0] - cam).length())))); n += 1
	breaths.visible_instance_count = n; air = air.filter(func(a): return a[2] < 1.05)

func _ready() -> void: r = play.r; hud = play.hud; roar = loop("roar"); glide = loop("glide")
# at the bench afterwards: glove against glove, all along the boards
var tapping := 0.0
var middle := false # shown again and cheered: now everybody goes to the middle, and so does the picture
var hush := false # nothing to press till the next face-off
var fresh_ := false
func bench_view(dt: float) -> void:
	tapping -= dt; if r.drawing() or r.stage() > 0 or tapping < 4.5 and r.hero() < 0: tapping = 0.0
	var i: int = hero if hero >= 0 and hero < r.count() else r.you(); var p: Vector3 = r.place(i).origin; var b := 6.1 if r.team(i) == 0 else -6.1; var pos := Vector3(b + (b - p.x) * 0.10 + 2.4 * signf(b), 1.72, -7.3); var see := Vector3(lerpf(p.x, b, 0.35), 1.12, -12.0); if fresh_: eye = pos; at = see; fresh_ = false
	eye = eye.lerp(pos, 1.0 - exp(-dt * 2.5)); at = at.lerp(see, 1.0 - exp(-dt * 4.0)); var c: Camera3D = play.get_parent().cam; c.near = 0.1; c.fov = 46.0; c.position = eye; c.look_at(at)
func run(dt: float) -> void:
	if hush and (r.drawing() or not r.paused()): hush = false
	wipe += dt; if wipe > 0.34 and then.is_valid(): var f := then; then = Callable(); f.call()
	hear(dt); pulse(dt); breathe(dt)
