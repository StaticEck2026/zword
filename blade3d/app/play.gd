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
	for n in ["push0", "push1", "push2", "spray", "pass", "slap", "shot", "pick", "board", "glass", "post", "net", "ice", "check", "fall", "whistle", "horn", "hall", "click", "pad", "catch", "drop"]: snd[n] = load("res://snd/%s.wav" % n)
	for i in 14: var v := AudioStreamPlayer.new(); add_child(v); voices.append(v)
	hall = AudioStreamPlayer.new(); var h: AudioStreamWAV = snd["hall"]; h.loop_mode = AudioStreamWAV.LOOP_FORWARD; h.loop_end = int(h.get_length() * h.mix_rate); hall.stream = h; hall.volume_db = -22.0; add_child(hall); hall.play(); begin()

func begin() -> void:
	if own.size() == 2: r.start(own[0], own[1])
	else: r.teams(SIDES[side][1], SIDES[side][2], keepers)
	r.luck(randi() if luck < 0 else luck)
	men.fill(r); feet = []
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
	return s if view == 1 else Vector2(-s.y, s.x)

func _process(dt: float) -> void:
	if r == null: return
	dt = minf(dt, 0.1) if step == 0.0 else step; var main := get_parent(); hall.stream_paused = not hud.set_.sound
	if not paused and not main.looking:
		r.run(dt, steer(hud.stick()), hud.held()); hear()
	draw_all(dt)
	if not main.looking: camera(dt)

func hear() -> void:
	var n: PackedFloat32Array = r.news(); var cam := Vector3(focus.x, 0, focus.y)
	for i in range(0, n.size(), 6):
		var k := int(n[i]); var how := n[i + 1]; var who := int(n[i + 2]); var at := Vector3(n[i + 3], n[i + 4], n[i + 5]); var far := -clampf(((at - cam).length() - 9.0) * 0.8, 0.0, 16.0); var you: bool = who == r.you(); var p := randf_range(0.94, 1.07)
		match k:
			0: sound("board", far + clampf(how * 0.8 - 16.0, -18.0, 0.0), p); shake = maxf(shake, how * 0.004)
			1: sound("glass", far + clampf(how * 0.8 - 15.0, -16.0, 0.0), p); shake = maxf(shake, how * 0.006)
			2: sound("post", far + clampf(how - 18.0, -12.0, 0.0), p)
			3: sound("net", far - 6.0, p)
			4: sound("ice", far + clampf(how * 2.0 - 14.0, -14.0, -2.0), p)
			5: sound("net", far)
			6: sound("shot", far - 2.0, p)
			7: sound("slap", far, p); shake = maxf(shake, 0.04)
			8: sound("pass", far - 5.0, p)
			9: sound("pass", far - 7.0, 1.2)
			10: sound("pick", far - 9.0, p)
			11: sound("check", far, p); shake = maxf(shake, 0.16); hud.buzz(60)
			12: sound("check", far + clampf(how - 18.0, -20.0, -8.0), 1.25)
			13: sound("fall", far - 4.0, p)
			14: sound("spray", far - 5.0, p)
			15: sound("push%d" % (randi() % 3), far - (14.0 if you else 20.0) + how, p)
			16: sound("pick", far - 12.0, 0.8)
			18: sound("horn", -7.0); hud.goal(int(how) if r.score(0) + r.score(1) > 0 else 0); hud.buzz(250)
			19: sound("whistle", -9.0)
			20: sound("click", -16.0)
			22: sound("pad", far + clampf(how * 0.4 - 12.0, -12.0, -1.0), p); if you: hud.buzz(20)
			23: sound("catch", far - 2.0, p)
			24: sound("drop", -6.0)
			25: sound("pad", far - 3.0, p * 1.15)
		if k in [6, 7] and r.team(who) == 0: hud.shot(how * 3.6)

func draw_all(dt: float) -> void:
	var cam: Camera3D = get_parent().cam; turn += dt; men.show_men(cam.position); var p: Transform3D = r.puck(); var high := p.origin.y; var at := p.origin; puck.transform = Transform3D(p.basis, at + Vector3(0, 0.024, 0)); below.transform = Transform3D(Basis.from_scale(Vector3(1, -1, 1)) * p.basis, Vector3(at.x, -high - 0.030, at.z)); spot.position = Vector3(at.x + high * 0.10, 0.007, at.z - high * 0.12); spot.scale = Vector3.ONE * (1.0 + high * 0.45); spot.material_override.set_shader_parameter("high", high)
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
	lead = move_toward(lead, ahead, 12.0 * dt); var to := Vector2(at.x + lead + clampf(v.x, -14.0, 14.0) * 0.30, at.z); var d := to - focus; var quiet := Vector2(0.7, 1.6 if view != 1 else 0.7); d.x = signf(d.x) * maxf(absf(d.x) - quiet.x, 0.0); d.y = signf(d.y) * maxf(absf(d.y) - quiet.y, 0.0)
	focus += d * (1.0 - pow(15.0 / 16.0, 60.0 * dt)); focus.x = clampf(focus.x, -24.0, 24.5); focus.y = clampf(focus.y, -7.0, 7.0); var main := get_parent(); var c: Camera3D = main.cam; shake = move_toward(shake, 0.0, dt * 0.45 + shake * dt * 5.0); var j := Vector3(sin(turn * 71.0), sin(turn * 83.0 + 1.0), sin(turn * 64.0 + 2.0)) * shake; var pos: Vector3; var see: Vector3; var fov: float
	match view:
		0: pos = Vector3(focus.x - 16.3, 12.2, focus.y * 0.90); see = Vector3(focus.x + 1.0, 0.5, focus.y * 0.95); fov = 36.0
		1: pos = Vector3(focus.x * 0.93, 12.4, 21.5); see = Vector3(focus.x * 0.97, 0.4, focus.y * 0.42 - 1.0); fov = 34.0
		2:
			var w: Vector3 = r.place(r.you()).origin.lerp(at, 0.25); pos = Vector3(maxf(w.x - 6.6, -29.0), 3.5, w.z * 0.94); see = Vector3(w.x + 3.2, 0.9, w.z); fov = 48.0
			if fly.is_empty(): fly = [pos, see]
			var k := 1.0 - exp(-dt * 7.0); fly[0] = fly[0].lerp(pos, k); fly[1] = fly[1].lerp(see, k); pos = fly[0]; see = fly[1]
	if view != 2: fly = []
	c.fov = fov; c.position = pos + j; c.look_at(see + j)
