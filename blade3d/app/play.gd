extends Node3D
# The game as it is seen and heard. What happens is decided in Rust (rules/); here it gets a camera, a sound and some snow.
const CAMS := ["CLASSIC", "SIDE ON", "CLOSE UP"]
const SIDES := [["5 ON 5", 5, 5], ["4 ON 4", 4, 4], ["3 ON 3", 3, 3], ["YOU ALONE", 1, 0]]
const TRACKS := 2400
var r: Object
var hud: Control
var men: Node3D
var puck: MeshInstance3D
var below: MeshInstance3D
var spot: MeshInstance3D
var ring: MeshInstance3D
var cross: MeshInstance3D
var trail: MeshInstance3D
var view := 0
var focus := Vector2.ZERO
var lead := 0.0
var shake := 0.0
var turn := 0.0
var tracks: MultiMesh
var mark := 0
var feet := []
var snow := []
var voices := []
var snd := {}
var hall: AudioStreamPlayer
var side := 0 # which of SIDES
var keepers := true
var step := 0.0 # exact steps for films
var luck := -1 # the same match again, for tests and films
var own := [] # so many mates and opponents instead, for tests and films
var paused := false
var fly := []
var crowd: Node3D
var after := 0.0 # since the siren
var party := -1 # who lifts the cup
var scene_t := 0.0
var cup: Node3D
var murmur: AudioStreamPlayer
var organ := 6.0

func flat(code: String, size: Vector2, prio := 1) -> MeshInstance3D:
	var m := MeshInstance3D.new(); m.mesh = PlaneMesh.new(); m.mesh.size = size; var s := ShaderMaterial.new(); s.shader = Shader.new(); s.shader.code = "shader_type spatial; render_mode unshaded, depth_draw_never; " + code; s.render_priority = prio; m.material_override = s; add_child(m); return m

func _ready() -> void:
	var layer := CanvasLayer.new(); add_child(layer); hud = Control.new(); hud.set_script(load("res://hud.gd")); hud.play = self; layer.add_child(hud)
	if not ClassDB.class_exists("Rules"): hud.trouble = "THE RUST PART DOES NOT RUN ON THIS DEVICE"; return
	r = ClassDB.instantiate("Rules"); men = Node3D.new(); men.set_script(load("res://men.gd")); add_child(men)
	for under in [false, true]:
		var p := MeshInstance3D.new(); p.mesh = CylinderMesh.new(); p.mesh.top_radius = 0.088; p.mesh.bottom_radius = 0.088; p.mesh.height = 0.046; p.mesh.radial_segments = 20; p.mesh.rings = 1; var m := ShaderMaterial.new(); m.shader = Shader.new()
		m.shader.code = "shader_type spatial; render_mode unshaded; uniform float lift; varying vec3 n; void vertex(){ n = MODEL_NORMAL_MATRIX * NORMAL; } void fragment(){ vec3 q = normalize(n); float l = 0.5 + 0.5 * abs(q.y); float e = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0); ALBEDO = mix(vec3(0.022, 0.024, 0.03) * l + 0.10 * e, vec3(0.5, 0.56, 0.64), lift); }"; m.set_shader_parameter("lift", 0.45 if under else 0.0)
		if under: m.render_priority = -3
		p.material_override = m; add_child(p)
		if under: below = p
		else: puck = p
	spot = flat("uniform float high; void fragment(){ float d = length(UV - 0.5) * 2.0; ALBEDO = vec3(0.04, 0.07, 0.16); ALPHA = mix(0.75, 0.30, clamp(high * 0.5, 0.0, 1.0)) * smoothstep(1.0, 0.25, d); }", Vector2(0.42, 0.42))
	# the ring under the one you steer; it fills while a shot is loaded
	ring = flat("uniform float t; uniform float power = -1.0; uniform float hit; void fragment(){ vec2 p = UV - 0.5; float d = length(p) * 2.0; float a = atan(p.x, -p.y) / 6.28318; float w = fwidth(d); float band = smoothstep(0.76 - w, 0.76, d) * smoothstep(0.93 + w, 0.93, d); float k = fract((a + t * 0.12) * 8.0); float dash = smoothstep(0.0, 0.06, k) * smoothstep(0.70, 0.64, k); vec3 c = mix(vec3(1.0, 0.80, 0.08), vec3(1.0), hit); float al = band * dash * 0.95; if (power >= 0.0) { float on = step(fract(a + 1.0), power); c = mix(vec3(0.75, 0.80, 0.9), mix(vec3(1.0, 0.8, 0.08), vec3(0.9, 0.08, 0.12), power), on); al = band * mix(0.45, 1.0, on); } float edge = smoothstep(0.70 - w, 0.74, d) * smoothstep(0.99 + w, 0.95, d); ALBEDO = mix(vec3(0.05, 0.10, 0.28), c, clamp(al * 1.4, 0.0, 1.0)); ALPHA = max(al, edge * 0.22); }", Vector2(1.9, 1.9), 2)
	cross = flat("uniform float t; void vertex(){ MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[2], -INV_VIEW_MATRIX[1], MODEL_MATRIX[3]); } void fragment(){ vec2 p = UV - 0.5; float d = length(p) * 2.0; float w = fwidth(d); float o = smoothstep(0.62 - w, 0.62, d) * smoothstep(0.82 + w, 0.82, d); o = max(o, smoothstep(0.17 + w, 0.17, d)); o = max(o, step(0.72, d) * step(d, 1.0) * step(min(abs(p.x), abs(p.y)), 0.03)); ALBEDO = vec3(0.92, 0.10, 0.14); ALPHA = o * 0.92; }", Vector2(0.5, 0.5), 3)
	trail = flat("uniform float strong; void fragment(){ float s = 1.0 - UV.y; ALBEDO = vec3(0.10, 0.16, 0.34); ALPHA = strong * pow(s, 1.6) * smoothstep(0.5, 0.15, abs(UV.x - 0.5)); }", Vector2(0.16, 1.0)); trail.mesh.center_offset = Vector3(0, 0, 0.5)
	tracks = MultiMesh.new(); tracks.transform_format = MultiMesh.TRANSFORM_3D; tracks.use_colors = true; var q := PlaneMesh.new(); q.size = Vector2(0.022, 1.0); var qm := StandardMaterial3D.new(); qm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; qm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; qm.vertex_color_use_as_albedo = true; q.material = qm; tracks.mesh = q; tracks.instance_count = TRACKS
	for i in TRACKS: tracks.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ZERO), Vector3.ZERO)); tracks.set_instance_color(i, Color(0, 0, 0, 0))
	var tm := MultiMeshInstance3D.new(); tm.multimesh = tracks; tm.position.y = 0.003; tm.custom_aabb = AABB(Vector3(-32, -1, -14), Vector3(64, 2, 28)); add_child(tm)
	for n in ["push0", "push1", "push2", "spray", "pass", "slap", "shot", "pick", "board", "glass", "post", "net", "ice", "check", "fall", "whistle", "horn", "hall", "click", "pad", "catch", "drop", "siren", "shatter", "crowd", "cheer", "ooh", "boo", "clap", "organ0", "organ1", "organ2"]: snd[n] = load("res://snd/%s.wav" % n)
	for i in 14: var v := AudioStreamPlayer.new(); add_child(v); voices.append(v)
	hall = AudioStreamPlayer.new(); var h: AudioStreamWAV = snd["hall"]; h.loop_mode = AudioStreamWAV.LOOP_FORWARD; h.loop_end = int(h.get_length() * h.mix_rate); hall.stream = h; hall.volume_db = -22.0; add_child(hall); hall.play()
	murmur = AudioStreamPlayer.new(); h = snd["crowd"]; h.loop_mode = AudioStreamWAV.LOOP_FORWARD; h.loop_end = int(h.get_length() * h.mix_rate); murmur.stream = h; murmur.volume_db = -20.0; add_child(murmur); murmur.play()
	cup = load("res://cup.glb").instantiate(); add_child(cup); get_parent().dress(cup, false); cup.visible = false
	crowd = Node3D.new(); crowd.set_script(load("res://crowd.gd")); add_child(crowd); house(); begin()
func house() -> void: get_parent().seats(crowd.fill(hud.set_.crowd))
func people() -> bool: return hud.set_.crowd < 2
# they stand in every other period on the other side, as on the console; close up the camera always stands behind you
func way() -> float: return -1.0 if hud.set_.ends and r.period() % 2 == 0 and view != 2 else 1.0
func waiting() -> bool: return r != null and r.stage() > 0 and not paused and not get_parent().looking
func press_on() -> void:
	if r.stage() == 1:
		if not hud.sheet: hud.summary(true)
		elif hud.ready_ > 0.8: hud.summary(false); r.go_on(); after = 0.0; settle(); sound("whistle", -8.0)
	elif hud.sheet:
		if hud.ready_ > 0.8: begin()
	elif after > 1.0: party = -2; hud.summary(true)
func settle() -> void: focus = Vector2.ZERO; lead = 0.0; for f in feet: f[0] = Vector3.INF; f[1] = Vector3.INF
# after the siren: they run out, then the sheet; at the end of the match first the cup for the winners
func aftermath(dt: float) -> void:
	after += dt
	if r.stage() == 1:
		if after > 2.6 and not hud.sheet: hud.summary(true)
	elif party == -1 and after > 3.0:
		party = r.trophy(1.0); scene_t = 0.0; hud.show_ = 0.0; settle()
		if party < 0: party = -2; hud.summary(true)
		else: sound("cheer", -4.0); crowd.rise(2, 1.0, 9.0)
	elif party >= 0:
		scene_t += dt; crowd.snaps = 30.0
		if scene_t > 9.0 and not hud.sheet: hud.summary(true)

func begin() -> void:
	if own.size() == 2: r.start(own[0], own[1])
	else: r.teams(SIDES[side][1], SIDES[side][2], keepers)
	r.luck(randi() if luck < 0 else luck); var min_: int = hud.MINUTES[hud.set_.time]; r.changes(hud.set_.change); after = 0.0; party = -1; hud.summary(false); hud.strip_t = 0.0; hud.show_ = 0.0
	if own.is_empty() and side < 3 and min_ > 0: r.match_of(min_ * 60, hud.set_.change)
	men.fill(r); feet = []
	if men.bench.is_empty() or own.is_empty(): men.sit()
	for s in snow: s.queue_free()
	snow = []
	for i in r.count():
		feet.append([Vector3.INF, Vector3.INF]); var s := CPUParticles3D.new(); s.amount = 70; s.lifetime = 0.55; s.emitting = false; s.local_coords = false; s.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; s.emission_box_extents = Vector3(0.35, 0.02, 0.35); s.gravity = Vector3(0, -7, 0); s.spread = 24.0; s.scale_amount_min = 0.5; s.scale_amount_max = 1.5; s.randomness = 0.6
		var b := QuadMesh.new(); b.size = Vector2(0.10, 0.10); var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.vertex_color_use_as_albedo = true; m.render_priority = 4; var gt := GradientTexture2D.new(); gt.gradient = Gradient.new(); gt.gradient.set_color(0, Color.WHITE); gt.gradient.set_color(1, Color(1, 1, 1, 0)); gt.fill = GradientTexture2D.FILL_RADIAL; gt.fill_from = Vector2(0.5, 0.5); gt.fill_to = Vector2(1.0, 0.5); gt.width = 32; gt.height = 32; m.albedo_texture = gt; b.material = m; s.mesh = b; var g := Gradient.new(); g.set_color(0, Color(0.97, 0.99, 1.0, 0.95)); g.set_color(1, Color(0.90, 0.95, 1.0, 0.0)); s.color_ramp = g; add_child(s); snow.append(s)
	focus = Vector2(-2, 0); lead = 0.0; sound("whistle", -8.0)

func sound(n: String, db := 0.0, pitch := 1.0) -> void:
	if not hud.set_.sound: return
	for v in voices:
		if not v.playing: v.stream = snd[n]; v.volume_db = db; v.pitch_scale = pitch; v.play(); return

# the stick as it lies on the screen, turned the way the camera looks; eight ways like the pad of the old console
func steer(s: Vector2) -> Vector2:
	if s.length() < 0.32: return Vector2.ZERO
	if hud.set_.eight: s = Vector2.from_angle(roundf(s.angle() / (PI / 4)) * PI / 4)
	return (s if view == 1 else Vector2(-s.y, s.x)) * way()

func _process(dt: float) -> void:
	if r == null: return
	dt = minf(dt, 0.1) if step == 0.0 else step; var main := get_parent(); hall.stream_paused = not hud.set_.sound
	if not paused and not main.looking:
		r.run(dt, steer(hud.stick()), hud.held()); hear()
		if r.stage() > 0: aftermath(dt)
		else: life(dt)
	crowd.skin.set_shader_parameter("puck", r.puck().origin); murmur.stream_paused = not hud.set_.sound or not people(); murmur.volume_db = -21.0 + 9.0 * maxf(crowd.mood.x, crowd.mood.y)
	draw_all(dt)
	if not main.looking: camera(dt)

func hear() -> void:
	var n: PackedFloat32Array = r.news(); var cam := Vector3(focus.x, 0, focus.y)
	for i in range(0, n.size(), 6):
		var k := int(n[i]); var how := n[i + 1]; var who := int(n[i + 2]); var at := Vector3(n[i + 3], n[i + 4], n[i + 5]); var far := -clampf(((at - cam).length() - 9.0) * 0.8, 0.0, 16.0); var you: bool = who == r.you(); var p := randf_range(0.94, 1.07)
		match k:
			0: sound("board", far + clampf(how * 0.8 - 16.0, -18.0, 0.0), p); shake = maxf(shake, how * 0.004)
			1: sound("glass", far + clampf(how * 0.8 - 15.0, -16.0, 0.0), p); shake = maxf(shake, how * 0.006)
			2:
				sound("post", far + clampf(how - 18.0, -12.0, 0.0), p)
				if how > 12.0: yell("ooh", -5.0); crowd.rise(2, 0.4, 1.0)
			3: sound("net", far - 6.0, p)
			4: sound("ice", far + clampf(how * 2.0 - 14.0, -14.0, -2.0), p)
			5: sound("net", far)
			6: sound("shot", far - 2.0, p)
			7: sound("slap", far, p); shake = maxf(shake, 0.04)
			8: sound("pass", far - 5.0, p)
			9: sound("pass", far - 7.0, 1.2)
			10: sound("pick", far - 9.0, p)
			11: sound("check", far, p); shake = maxf(shake, 0.16); hud.buzz(60); if how > 7.0 and randf() < 0.4: yell("ooh", -12.0)
			12: sound("check", far + clampf(how - 18.0, -20.0, -8.0), 1.25)
			13: sound("fall", far - 4.0, p)
			14: sound("spray", far - 5.0, p)
			15: sound("push%d" % (randi() % 3), far - (14.0 if you else 20.0) + how, p)
			16: sound("pick", far - 12.0, 0.8)
			18: sound("horn", -7.0); hud.goal(int(how)); hud.buzz(250); crowd.rise(int(how), 1.0, 4.5); crowd.snaps = 26.0; yell("cheer", -3.0 if int(how) == 0 else -9.0); if int(how) == 1: yell("boo", -10.0)
			19: sound("whistle", -9.0)
			20: sound("click", -16.0)
			26: sound("siren", -6.0); hud.call_out(["", "END OF THE 1ST", "END OF THE 2ND", "END OF THE 3RD", "THAT'S IT!"][r.period()] if r.stage() == 1 else "FINAL SIREN", 2.4); hud.buzz(200); yell("cheer", -9.0); crowd.rise(2, 0.6, 3.0)
			27: sound("shatter", -4.0); burst(at); hud.call_out("THE GLASS!", 2.2); yell("ooh", -4.0); crowd.rise(2, 0.55, 2.0); shake = maxf(shake, 0.25); hud.buzz(160)
			28: sound("push%d" % (randi() % 3), far - 6.0, 0.8)
			29: sound("fall", far, 0.8); sound("board", far - 2.0, 0.8); yell("ooh", -4.0); crowd.rise(2, 0.7, 2.5)
			30: sound("fall", far - 14.0, 1.3)
			22: sound("pad", far + clampf(how * 0.4 - 12.0, -12.0, -1.0), p); if you: hud.buzz(20)
			23: sound("catch", far - 2.0, p)
			24: sound("drop", -6.0)
			25: sound("pad", far - 3.0, p * 1.15)
		if k in [6, 7] and r.team(who) == 0: hud.shot(how * 3.6)

func draw_all(dt: float) -> void:
	var cam: Camera3D = get_parent().cam; turn += dt; men.show_men(cam.position); men.show_bench(cam, dt, crowd.mood if r.score(0) + r.score(1) > 0 else Vector3.ZERO); get_parent().tell(r, hud); cup.visible = party >= 0 and r.act(maxi(party, 0)) == "Cup"
	if cup.visible: var at_: Transform3D = r.place(party); cup.transform = Transform3D(at_.basis, at_ * (r.hands(party) + Vector3(0, -0.04, 0)))
	var p: Transform3D = r.puck(); var high := p.origin.y; var at := p.origin; puck.transform = Transform3D(p.basis, at + Vector3(0, 0.024, 0)); below.transform = Transform3D(Basis.from_scale(Vector3(1, -1, 1)) * p.basis, Vector3(at.x, -high - 0.030, at.z)); spot.position = Vector3(at.x + high * 0.10, 0.007, at.z - high * 0.12); spot.scale = Vector3.ONE * (1.0 + high * 0.45); spot.material_override.set_shader_parameter("high", high)
	var v: Vector3 = r.puck_speed(); var fast: float = v.length() if r.holder() < 0 else 0.0; trail.visible = fast > 13.0
	if trail.visible: var back := -v.normalized(); trail.position = Vector3(at.x, maxf(0.012, high + 0.02), at.z); trail.look_at(trail.position - back, Vector3.UP); trail.scale = Vector3(1, 1, clampf(fast * 0.045, 0.3, 1.6)); trail.material_override.set_shader_parameter("strong", clampf((fast - 13.0) / 18.0, 0.0, 0.6))
	var y: int = r.you(); var w: Transform3D = r.place(y); ring.position = Vector3(w.origin.x, 0.009, w.origin.z); ring.material_override.set_shader_parameter("t", turn); ring.material_override.set_shader_parameter("power", r.power()); ring.material_override.set_shader_parameter("hit", r.flash(y)); ring.scale = Vector3.ONE * (1.0 + 0.7 * r.flash(y)); var a: Vector3 = r.aim(); cross.visible = a != Vector3.ZERO; cross.position = a - Vector3(signf(a.x) * 0.25, 0, 0)
	for i in r.count():
		var act: String = r.act(i); var vel: Vector3 = r.velocity(i); var pace := vel.length(); var hard: bool = not paused and pace > 2.2 and (act == "Stop" or act.begins_with("Down")); var s: CPUParticles3D = snow[i]; s.emitting = hard
		var pl: Transform3D = r.place(i)
		if hard: s.position = pl.origin + vel.normalized() * 0.35 + Vector3(0, 0.05, 0); s.direction = (vel.normalized() + Vector3(0, 0.55, 0)).normalized(); s.initial_velocity_min = pace * 0.35 + 1.0; s.initial_velocity_max = pace * 0.7 + 2.0
		if act.begins_with("Down"): continue
		var f: PackedVector3Array = r.marks(i)
		for k in 2:
			var q: Vector3 = pl * f[k]; var was: Vector3 = feet[i][k]
			if f[k].y > 0.245: feet[i][k] = Vector3.INF; continue
			q.y = 0.0; if was == Vector3.INF or (q - was).length() > 2.5: feet[i][k] = q; continue
			var d := q - was; var l := d.length()
			if l > 0.24:
				tracks.set_instance_transform(mark, Transform3D(Basis(Vector3(d.z / l * (2.6 if act == "Stop" else 1.0), 0, -d.x / l), Vector3.UP, d), (q + was) * 0.5)); tracks.set_instance_color(mark, Color(0.52, 0.63, 0.80, 0.42)); mark = (mark + 1) % TRACKS; feet[i][k] = q

# the measured way of the old camera: a sixteenth of the way nearer every tick, a quiet zone round the middle, looking ahead towards the goal under attack
func camera(dt: float) -> void:
	var at: Vector3 = r.puck().origin; var h: int = r.holder(); var v: Vector3 = r.puck_speed(); var ahead := 0.0
	if h >= 0: ahead = 2.6 if r.team(h) == 0 else -2.0
	var w := way(); if party >= 0: ceremony(dt); return
	lead = move_toward(lead, ahead, 12.0 * dt); var to := Vector2(at.x + lead + clampf(v.x, -14.0, 14.0) * 0.30, at.z); var d := to - focus; var quiet := Vector2(0.7, 1.6 if view != 1 else 0.7); d.x = signf(d.x) * maxf(absf(d.x) - quiet.x, 0.0); d.y = signf(d.y) * maxf(absf(d.y) - quiet.y, 0.0)
	focus += d * (1.0 - pow(15.0 / 16.0, 60.0 * dt)); focus.x = clampf(focus.x, -24.0, 24.5); focus.y = clampf(focus.y, -7.0, 7.0); var main := get_parent(); var c: Camera3D = main.cam; shake = move_toward(shake, 0.0, dt * 0.45 + shake * dt * 5.0); var j := Vector3(sin(turn * 71.0), sin(turn * 83.0 + 1.0), sin(turn * 64.0 + 2.0)) * shake; var pos: Vector3; var see: Vector3; var fov: float; var foc := focus * w
	match view:
		0: pos = Vector3(foc.x - 16.3, 12.2, foc.y * 0.90); see = Vector3(foc.x + 1.0, 0.5, foc.y * 0.95); fov = 36.0
		1: pos = Vector3(foc.x * 0.93, 12.4, 21.5); see = Vector3(foc.x * 0.97, 0.4, foc.y * 0.42 - 1.0); fov = 34.0
		2:
			var u: Vector3 = r.place(r.you()).origin.lerp(at, 0.25); pos = Vector3(maxf(u.x - 6.6, -29.0), 3.5, u.z * 0.94); see = Vector3(u.x + 3.2, 0.9, u.z); fov = 48.0
			if fly.is_empty(): fly = [pos, see]
			var k := 1.0 - exp(-dt * 7.0); fly[0] = fly[0].lerp(pos, k); fly[1] = fly[1].lerp(see, k); pos = fly[0]; see = fly[1]
	if view != 2: fly = []
	if w < 0.0: pos = Vector3(-pos.x, pos.y, -pos.z); see = Vector3(-see.x, see.y, -see.z)
	c.fov = fov; c.position = pos + j; c.look_at(see + j)

func yell(n: String, db: float) -> void: if people(): sound(n, db, randf_range(0.96, 1.04))
# between whistles: the organ, clapping, a flash here and there, and they rise when a man of theirs breaks through
func life(dt: float) -> void:
	if not people(): return
	organ -= dt; var h: int = r.holder()
	if organ < 0.0: organ = randf_range(16.0, 34.0); sound(["organ0", "organ1", "organ2", "clap", "clap"][randi() % 5], -17.0)
	if r.drawing(): crowd.snaps = maxf(crowd.snaps, 1.5)
	if h >= 0: var t: int = r.team(h); var x: float = r.puck().origin.x * (1.0 if t == 0 else -1.0); if x > 14.0: crowd.rise(t, clampf((x - 14.0) * 0.035, 0.0, 0.32), 0.4)
# a pane bursts
func burst(at: Vector3) -> void:
	var p := Vector3(clampf(at.x, -30.4, 30.4), 1.9, clampf(at.z, -12.9, 12.9)); var main := get_parent(); main.crack(p)
	var s := CPUParticles3D.new(); s.amount = 130; s.lifetime = 1.5; s.one_shot = true; s.explosiveness = 0.97; s.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; s.emission_box_extents = Vector3(0.9, 0.8, 0.12) if absf(p.z) > 12.0 else Vector3(0.12, 0.8, 0.9); s.gravity = Vector3(0, -9.0, 0); s.direction = Vector3(-signf(p.x) if absf(p.x) > 29.0 else 0.0, 0.25, -signf(p.z) if absf(p.z) > 11.0 else 0.0); s.spread = 65.0; s.initial_velocity_min = 0.6; s.initial_velocity_max = 5.0; s.angular_velocity_min = -500.0; s.angular_velocity_max = 500.0; s.angle_max = 360.0; s.particle_flag_rotate_y = true; s.scale_amount_min = 0.4; s.scale_amount_max = 1.6
	var tri := PrismMesh.new(); tri.size = Vector3(0.10, 0.13, 0.008); var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_color = Color(0.84, 0.95, 1.0, 0.75); tri.material = m; s.mesh = tri; s.position = p; add_child(s); s.emitting = true; get_tree().create_timer(3.0).timeout.connect(s.queue_free)
# the winners round their captain, the cup in the air
func ceremony(dt: float) -> void:
	var c: Camera3D = get_parent().cam; var k := 1.0 - pow(1.0 - clampf(scene_t / 7.0, 0.0, 1.0), 2.0); var a := lerpf(-0.42, 0.20, k); var far := lerpf(8.6, 5.9, k); c.fov = 44.0; c.position = Vector3(1.0 + cos(a) * far, lerpf(1.2, 1.9, k), sin(a) * far); c.look_at(Vector3(0.7, 1.55, 0.0))
