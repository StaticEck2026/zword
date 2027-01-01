extends Node3D
# The game as it is seen and heard. What happens is decided in Rust (rules/); here it gets a camera, a sound and some snow.
const CAMS := ["CLASSIC", "SIDE ON", "CLOSE UP", "CABLE", "HIS EYES", "GOALKEEPER", "REFEREE", "SKY CAM"]
const SIDES := [["5 ON 5", 5, 5], ["4 ON 4", 4, 4], ["3 ON 3", 3, 3], ["YOU ALONE", 1, 0]]
const TRACKS := 2400
var r: Object
var hud: Control
var men: Node3D
var floor_: Node3D # net, goals, glass, wear
var puck: MeshInstance3D
var below: MeshInstance3D
var spot: MeshInstance3D
var ring: MeshInstance3D
var cross: MeshInstance3D
var trail: MeshInstance3D
var view := 0
var tune: Node
var line_look: ShaderMaterial
var cable := [] # the camera on the ropes: place, speed, what it looks at, its own clock, how far round
var held_yaw := 0.0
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
var scene := false # the machine is on the ice
var interval: Node3D
var closeup := 0.0 # the referee fills the picture
var closed := 9.0
var show_t := 0.0 # coloured lights after a goal
var show_s := 0
var show_x := 0.0
var caps: MultiMesh
var flying := []
const TOP := 3.52 # upper edge of the glass behind the goals
var beacon: Node3D
var leds: Node3D
var gala: Node3D # the evening round the match
var scars: Node # what the skates leave for good

func flat(code: String, size: Vector2, prio := 1) -> MeshInstance3D:
	var m := MeshInstance3D.new(); m.mesh = PlaneMesh.new(); m.mesh.size = size; var s := ShaderMaterial.new(); s.shader = Shader.new(); s.shader.code = "shader_type spatial; render_mode unshaded, depth_draw_never; " + code; s.render_priority = prio; m.material_override = s; add_child(m); return m

func _ready() -> void:
	tune = get_parent().tune
	var layer := CanvasLayer.new(); add_child(layer); hud = Control.new(); hud.set_script(load("res://hud.gd")); hud.play = self; layer.add_child(hud)
	if not ClassDB.class_exists("Rules"): hud.trouble = "THE RUST PART DOES NOT RUN ON THIS DEVICE"; return
	r = ClassDB.instantiate("Rules")
	if FileAccess.file_exists("res://moves99.bin"): r.reel_load(FileAccess.get_file_as_bytes("res://moves99.bin"))
	floor_ = Node3D.new(); floor_.set_script(load("res://rink.gd")); add_child(floor_); floor_.start(get_parent(), r)
	men = Node3D.new(); men.set_script(load("res://men.gd")); add_child(men); scrap = Node3D.new(); scrap.set_script(load("res://scrap.gd")); add_child(scrap); sky = Node3D.new(); sky.set_script(load("res://skycam.gd")); add_child(sky)
	for under in [false, true]:
		var p := MeshInstance3D.new(); p.mesh = CylinderMesh.new(); p.mesh.top_radius = 0.088; p.mesh.bottom_radius = 0.088; p.mesh.height = 0.046; p.mesh.radial_segments = 28; p.mesh.rings = 1; var m := ShaderMaterial.new(); m.shader = Shader.new()
		m.shader.code = "shader_type spatial; render_mode unshaded; uniform float lift; varying vec3 n; varying vec3 o; varying float top; void vertex(){ n = MODEL_NORMAL_MATRIX * NORMAL; o = VERTEX; top = abs(NORMAL.y); } void fragment(){ vec3 q = normalize(n); float d = length(o.xz) / 0.088; float w = fwidth(d); float light = clamp(0.30 + 0.70 * max(q.y, 0.0) + 0.25 * q.x, 0.0, 1.0); float e = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5); vec3 c = vec3(0.020, 0.022, 0.028) + vec3(0.050, 0.054, 0.066) * light + 0.10 * e; if (top > 0.5) { float a = atan(o.z, o.x); c += vec3(0.055) * smoothstep(0.84 - w, 0.90 + w, d) + vec3(0.20, 0.215, 0.24) * (smoothstep(0.50 - w, 0.50 + w, d) - smoothstep(0.60 - w, 0.60 + w, d)) * step(0.35, abs(sin(a * 1.5))); } else { c += vec3(0.045) * step(0.5, fract(atan(o.z, o.x) * 9.0)) * smoothstep(0.06, 0.0, w); } ALBEDO = mix(c, vec3(0.5, 0.56, 0.64), lift); }"; m.set_shader_parameter("lift", 0.45 if under else 0.0)
		if under: m.render_priority = -3
		p.material_override = m; add_child(p)
		if under: below = p
		else: puck = p
	spot = flat("uniform float high; void fragment(){ float d = length(UV - 0.5) * 2.0; ALBEDO = vec3(0.04, 0.07, 0.16); ALPHA = mix(0.75, 0.30, clamp(high * 0.5, 0.0, 1.0)) * smoothstep(1.0, 0.25, d); }", Vector2(0.42, 0.42))
	# the ring under the one you steer; it fills while a shot is loaded
	ring = flat("uniform float t; uniform float power = -1.0; uniform float hit; void fragment(){ vec2 p = UV - 0.5; float d = length(p) * 2.0; float a = atan(p.x, -p.y) / 6.28318; float w = fwidth(d); float band = smoothstep(0.76 - w, 0.76, d) * smoothstep(0.93 + w, 0.93, d); float k = fract((a + t * 0.12) * 8.0); float dash = smoothstep(0.0, 0.06, k) * smoothstep(0.70, 0.64, k); vec3 c = mix(vec3(1.0, 0.80, 0.08), vec3(1.0), hit); float al = band * dash * 0.95; if (power >= 0.0) { float on = step(fract(a + 1.0), power); c = mix(vec3(0.75, 0.80, 0.9), mix(vec3(1.0, 0.8, 0.08), vec3(0.9, 0.08, 0.12), power), on); al = band * mix(0.45, 1.0, on); } float edge = smoothstep(0.70 - w, 0.74, d) * smoothstep(0.99 + w, 0.95, d); ALBEDO = mix(vec3(0.05, 0.10, 0.28), c, clamp(al * 1.4, 0.0, 1.0)); ALPHA = max(al, edge * 0.22); }", Vector2(1.9, 1.9), 2)
	cross = flat("uniform float t; void vertex(){ MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[2], -INV_VIEW_MATRIX[1], MODEL_MATRIX[3]); } void fragment(){ vec2 p = UV - 0.5; float d = length(p) * 2.0; float w = fwidth(d); float o = smoothstep(0.62 - w, 0.62, d) * smoothstep(0.82 + w, 0.82, d); o = max(o, smoothstep(0.17 + w, 0.17, d)); o = max(o, step(0.72, d) * step(d, 1.0) * step(min(abs(p.x), abs(p.y)), 0.03)); ALBEDO = vec3(0.92, 0.10, 0.14); ALPHA = o * 0.92; }", Vector2(0.5, 0.5), 3)
	trail = flat("uniform float strong; void fragment(){ float s = 1.0 - UV.y; ALBEDO = vec3(0.10, 0.16, 0.34); ALPHA = strong * pow(s, 1.6) * smoothstep(0.5, 0.15, abs(UV.x - 0.5)); }", Vector2(0.16, 1.0)); trail.mesh.center_offset = Vector3(0, 0, 0.5)
	tracks = MultiMesh.new(); tracks.transform_format = MultiMesh.TRANSFORM_3D; tracks.use_colors = true; var q := PlaneMesh.new(); q.size = Vector2(0.022, 1.0); line_look = ShaderMaterial.new(); line_look.shader = Shader.new(); line_look.shader.code = "shader_type spatial; render_mode unshaded, depth_draw_never; uniform float strong = 1.0; uniform float wide = 1.0; uniform float dark = 0.5; void vertex(){ VERTEX.x *= wide; } void fragment(){ vec3 c = dark > 0.5 ? mix(COLOR.rgb, vec3(0.010, 0.024, 0.095), dark * 2.0 - 1.0) : mix(vec3(0.97, 0.99, 1.0), COLOR.rgb, dark * 2.0); ALBEDO = c; ALPHA = clamp(COLOR.a * strong, 0.0, 1.0); }"; q.material = line_look; tracks.mesh = q; tracks.instance_count = TRACKS
	for i in TRACKS: tracks.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ZERO), Vector3.ZERO)); tracks.set_instance_color(i, Color(0, 0, 0, 0))
	var tm := MultiMeshInstance3D.new(); tm.multimesh = tracks; tm.position.y = 0.003; tm.custom_aabb = AABB(Vector3(-32, -1, -14), Vector3(64, 2, 28)); add_child(tm)
	for n in ["push0", "push1", "push2", "spray", "pass", "slap", "shot", "pick", "board", "glass", "post", "net", "ice", "check", "fall", "whistle", "horn", "hall", "click", "pad", "catch", "drop", "siren", "alarm", "shatter", "crowd", "cheer", "ooh", "boo", "clap", "organ0", "organ1", "organ2", "punch0", "punch1", "thump", "whoosh", "stick", "glove", "rip", "blade", "skate", "clack", "snap", "rattle", "frame", "slip", "chant_go", "chant_def", "chant_hey", "stomp", "charge", "horn2", "goalsong", "riser", "wipe", "ping"]: snd[n] = load("res://snd/%s.wav" % n)
	for i in 7: # where a sound comes from, from the left to the right
		if AudioServer.get_bus_index("Pan%d" % i) < 0: AudioServer.add_bus(); var b_ := AudioServer.bus_count - 1; AudioServer.set_bus_name(b_, "Pan%d" % i); var e_ := AudioEffectPanner.new(); e_.pan = (i - 3) * 0.24; AudioServer.add_bus_effect(b_, e_)
	for i in 14: var v := AudioStreamPlayer.new(); add_child(v); voices.append(v)
	hall = AudioStreamPlayer.new(); var h: AudioStreamWAV = snd["hall"]; h.loop_mode = AudioStreamWAV.LOOP_FORWARD; h.loop_end = int(h.get_length() * h.mix_rate); hall.stream = h; hall.volume_db = -22.0; add_child(hall); hall.play()
	murmur = AudioStreamPlayer.new(); h = snd["crowd"]; h.loop_mode = AudioStreamWAV.LOOP_FORWARD; h.loop_end = int(h.get_length() * h.mix_rate); murmur.stream = h; murmur.volume_db = -20.0; add_child(murmur); murmur.play()
	cup = load("res://cup.glb").instantiate(); add_child(cup); get_parent().dress(cup, false); cup.visible = false
	leds = Node3D.new(); leds.set_script(load("res://leds.gd")); add_child(leds); leds.start(get_parent(), hud); tune.leds = leds; hud.moves.load_all(); hud.scenes.load_all(); if not tune.early.is_empty(): leds.take(tune.early)
	if FileAccess.file_exists(leds.OWN): leds.take(FileAccess.get_file_as_string(leds.OWN).split("\n"))
	beacon = Node3D.new(); beacon.set_script(load("res://beacon.gd")); add_child(beacon); crowd = Node3D.new(); crowd.set_script(load("res://crowd.gd")); add_child(crowd); house(); scars = Node.new(); scars.set_script(load("res://scars.gd")); add_child(scars); scars.start(get_parent()); interval = Node3D.new(); interval.set_script(load("res://interval.gd")); interval.play = self; add_child(interval); gala = Node3D.new(); gala.set_script(load("res://gala.gd")); gala.play = self; add_child(gala); begin(); get_parent().shine(hud.set_.shine)
# the boards after a goal: who it was, his how manieth, who helped, how it stands
func told_boards(side_: int) -> void:
	var g: PackedInt32Array = r.goals(); var k := g.size() - 9; if k < 0: return
	var n := 0; for i in range(0, g.size(), 9): n += int(g[i] == side_ and g[i + 3] == g[k + 3] and g[i + 4] == g[k + 4])
	var help := ""; for j in [5, 7]: if g[k + j] >= 0: help += (" AND " if help != "" else "") + hud.number(side_, g[k + j], g[k + j + 1])
	leds.goal(side_, hud.number(side_, g[k + 3], g[k + 4]), n, help, "BLUE %d - RED %d" % [r.score(0), r.score(1)], hud.banner == "HAT TRICK!"); get_parent().cube.goal(side_, hud.number(side_, g[k + 3], g[k + 4]), n, "BLUE %d - RED %d" % [r.score(0), r.score(1)], hud.banner == "HAT TRICK!")
func house() -> void: get_parent().seats(crowd.fill(hud.set_.crowd))
func people() -> bool: return hud.set_.crowd < 2
func waiting() -> bool: return r != null and r.stage() > 0 and not paused and not get_parent().looking
func press_on() -> void:
	if r.stage() == 1:
		if not hud.sheet: hud.summary(true)
		elif hud.ready_ > 0.8: hud.summary(false); recess(false); r.ends(hud.set_.ends); r.go_on(); after = 0.0; settle(); sound("whistle", -8.0)
	elif hud.sheet:
		if hud.ready_ > 0.8: begin()
	elif after > 1.0: party = -2; hud.summary(true)
# from the menu: you and the nearest of the others
func fight_now() -> bool:
	if r.stage() > 0 or r.count() < 10 or not boxing.is_empty() or not r.serving().is_empty(): return false
	var y: int = r.you(); var best := -1; var near := INF
	for i in r.count():
		if r.team(i) == 1 and r.role(i) != 0 and r.act(i) in ["Free", "Stop", "Draw"]: var d: float = (r.place(i).origin - r.place(y).origin).length(); if d < near: near = d; best = i
	if best < 0 or not r.act(y) in ["Free", "Stop", "Draw"]: return false
	r.square_up(y, best); return true
func settle() -> void:
	if sky: sky.fresh = true
	focus = Vector2.ZERO; lead = 0.0; for f in feet: f[0] = Vector3.INF; f[1] = Vector3.INF
func recess(yes: bool) -> void:
	scene = yes
	if interval == null: return
	if yes: hud.show_ = 0.0; interval.begin()
	else: interval.end()
# after the siren: they run out, then the sheet; at the end of the match first the cup for the winners
func aftermath(dt: float) -> void:
	after += dt
	if r.stage() == 1:
		if after > 2.6 and not scene and not hud.sheet: recess(true)
		elif scene and interval.over() and not hud.sheet: hud.summary(true)
	elif party == -1 and after > 3.0:
		party = r.trophy(1.0); scene_t = 0.0; hud.show_ = 0.0; settle()
		if party < 0: party = -2; hud.summary(true)
		else: sound("cheer", -4.0); crowd.rise(2, 1.0, 9.0)
	elif party >= 0:
		scene_t += dt; crowd.snaps = 30.0
		if scene_t > 9.0 and not hud.sheet: hud.summary(true)

# figures, snow and lines for everybody who is there now
func fit() -> void:
	scrap.clear(); boxing = []; men.fill(r); if scrap.men == null: scrap.start(men)
	feet = []
	if men.bench.is_empty() or own.is_empty(): men.sit()
	for s in snow: s.queue_free()
	snow = []
	for i in r.count() + 1:
		feet.append([Vector3.INF, Vector3.INF]); var s := CPUParticles3D.new(); s.amount = 130; s.lifetime = 0.46; s.emitting = false; s.local_coords = false; s.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; s.emission_box_extents = Vector3(0.05, 0.015, 0.34); s.gravity = Vector3(0, -7.5, 0); s.flatness = 0.72; s.spread = 13.0; s.randomness = 0.6; s.damping_min = 2.0; s.damping_max = 7.0; s.angle_max = 360.0
		var b := QuadMesh.new(); b.size = Vector2(0.15, 0.15); var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; m.billboard_keep_scale = true; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.vertex_color_use_as_albedo = true; m.render_priority = 4; m.albedo_texture = crumbs(); b.material = m; s.mesh = b; var g := Gradient.new(); g.set_color(0, Color(0.97, 0.99, 1.0, 0.95)); g.set_color(1, Color(0.90, 0.95, 1.0, 0.0)); s.color_ramp = g; add_child(s); snow.append(s)
# dust with crumbs of ice in it, drawn once
var dust: ImageTexture
func crumbs() -> ImageTexture:
	if dust != null: return dust
	var n := 64; var g := RandomNumberGenerator.new(); g.seed = 5; var a := PackedFloat32Array(); a.resize(n * n)
	for y in n: for x in n: var d := Vector2(x - n * 0.5 + 0.5, y - n * 0.5 + 0.5).length() / (n * 0.5); a[y * n + x] = 0.20 * pow(maxf(1.0 - d, 0.0), 1.6)
	for i in 46:
		var q := Vector2.from_angle(g.randf() * TAU) * (pow(g.randf(), 0.7) * n * 0.42) + Vector2(n, n) * 0.5; var s := g.randf_range(0.8, 2.6)
		for y in range(maxi(int(q.y - 4), 0), mini(int(q.y + 5), n)): for x in range(maxi(int(q.x - 4), 0), mini(int(q.x + 5), n)): a[y * n + x] = maxf(a[y * n + x], clampf(s + 0.5 - (Vector2(x, y) - q).length(), 0.0, 1.0) * g.randf_range(0.85, 1.0))
	var b := PackedByteArray(); for v in a: b.append_array([255, 255, 255, int(clampf(v, 0.0, 1.0) * 255.0)])
	var im := Image.create_from_data(n, n, false, Image.FORMAT_RGBA8, b); im.generate_mipmaps(); dust = ImageTexture.create_from_image(im); return dust
func begin() -> void:
	recess(false); leds.restart(); leds.say("BLUE", "AGAINST RED - HERE WE GO!", "BLUE", 4.0, 12, "STICKS"); flying = []; beacon.off(); show_t = minf(show_t, 0.01)
	if own.size() == 2: r.start(own[0], own[1])
	else: r.teams(SIDES[side][1], SIDES[side][2], keepers)
	r.temper(tune.v.bounce, tune.v.wild, tune.v.rebound); tune.limp(); r.luck(randi() if luck < 0 else luck); var min_: int = hud.MINUTES[hud.set_.time]; r.ends(hud.set_.ends); r.changes(hud.set_.change); after = 0.0; party = -1; hud.summary(false); hud.strip_t = 0.0; hud.show_ = 0.0
	if own.is_empty() and side < 3 and min_ > 0: r.match_of(min_ * 60, hud.set_.change)
	tune.nature(); tune.think(); r.laws(hud.set_.offside, hud.set_.icing, hud.set_.fouls); r.fights(hud.set_.fights); r.reel_switch(hud.set_.reel); boxing = []; fit()
	focus = Vector2(-2, 0); lead = 0.0; scars.clean(); hud.tv.restart(); gala.restart(); if not gala.showing(): sound("whistle", -8.0)

var pan_ := "Master"
func sound(n: String, db := 0.0, pitch := 1.0) -> void:
	if not hud.set_.sound: return
	for v in voices:
		if not v.playing: v.bus = pan_; v.stream = snd[n]; v.volume_db = db; v.pitch_scale = pitch; v.play(); return

# the stick as it lies on the screen, turned the way the camera looks; eight ways like the pad of the old console
var eighth := INF
func steer(s: Vector2) -> Vector2:
	if s.length() < 0.32: eighth = INF; return Vector2.ZERO
	if hud.set_.eight:
		var a := s.angle(); if not hud.feel() or eighth == INF or absf(wrapf(a - eighth, -PI, PI)) > PI / 8 + 0.09: eighth = roundf(a / (PI / 4)) * PI / 4 # near the border between two ways it does not flicker
		s = Vector2.from_angle(eighth)
	if view < 3 and tune.v.turn == 0.0 and boxing.is_empty(): return (s if view == 1 else Vector2(-s.y, s.x))
	# any other camera: up on the stick is away from it; while it turns the way you go turns after it slowly
	var f := Vector2(cos(held_yaw), sin(held_yaw)); return f * -s.y + f.orthogonal() * -s.x

func _process(dt: float) -> void:
	if r == null: return
	dt = minf(dt, 0.1) if step == 0.0 else step; var main := get_parent(); hall.stream_paused = not hud.set_.sound
	if hud.studio != null: at_studio(dt); return
	if not paused and not main.looking: gala.run(dt)
	if gala.filming(): gala.run_film(dt); beacon_only(dt)
	elif not paused and not main.looking:
		r.run(dt * tune.v.time, steer(hud.stick()), hud.held()); boxing = r.fight(); if not boxing.is_empty(): both = [int(boxing[0]), int(boxing[1])]
		hear()
		gala.watch(dt); if not main.looking: gala.run_show(dt)
		if r.stage() > 0: aftermath(dt)
		else: life(dt)
	crowd.skin.set_shader_parameter("puck", r.puck().origin); murmur.stream_paused = not hud.set_.sound or not people(); murmur.volume_db = -21.0 + 9.0 * maxf(crowd.mood.x, crowd.mood.y)
	draw_all(dt)
	if main.looking: return
	camera(dt); var c: Camera3D = main.cam; var a := -c.global_transform.basis.z; var y := Vector2(a.x, a.z).angle(); held_yaw = held_yaw + wrapf(y - held_yaw, -PI, PI) * (1.0 if hud.stick() == Vector2.ZERO or view == 4 else 1.0 - exp(-dt * 1.2)); tune.follow(c, r.puck().origin, dt)
	for k in [["strong", "lines"], ["wide", "wide"], ["dark", "dark"]]: line_look.set_shader_parameter(k[0], tune.v[k[1]])

# one of the editors is open: it says which frame is seen and from where
func at_studio(dt: float) -> void:
	var s: RefCounted = hud.studio; paused = not s.playing; s.run(dt); if hud.studio == null: return
	if s.playing: var p: Vector3 = r.puck().origin; focus = Vector2(clampf(p.x, -24.0, 24.0), clampf(p.z, -7.0, 7.0)); hear()
	else: r.news()
	if not s.lines(): for q in feet: q[0] = Vector3.INF; q[1] = Vector3.INF
	crowd.skin.set_shader_parameter("puck", r.puck().origin); murmur.stream_paused = not hud.set_.sound or not people(); draw_all(dt); ring.visible = false; cross.visible = false; s.look(dt); tune.follow(get_parent().cam, r.puck().origin, dt)

func beacon_only(_dt: float) -> void: r.news(); boxing = []
# from the menu: three shots each, just like that
func duel_now() -> bool:
	if r.count() < 12 or r.stage() > 0 or not boxing.is_empty() or gala.busy(): return false
	r.duel_now(); settle(); hud.tv.restart(); return true
var thud := 0.0 # till the next one can be heard
func hear() -> void:
	thud -= get_process_delta_time()
	var loud: bool = gala.on(0); var n: PackedFloat32Array = r.news(); var cam := Vector3(focus.x, 0, focus.y)
	for i in range(0, n.size(), 6):
		var k := int(n[i]); var how := n[i + 1]; var who := int(n[i + 2]); var at := Vector3(n[i + 3], n[i + 4], n[i + 5]); var far := -clampf(((at - cam).length() - 9.0) * 0.8, 0.0, 16.0); var you: bool = who == r.you(); var p := randf_range(0.94, 1.07)
		if loud: var c_: Camera3D = get_parent().cam; var d_ := at - c_.position; pan_ = "Pan%d" % clampi(roundi(3.0 + 3.4 * clampf(c_.global_transform.basis.x.dot(d_) / maxf(d_.length(), 4.0) * 1.5, -1.0, 1.0)), 0, 6)
		match k:
			0:
				sound("board", far + clampf(how * 0.8 - 16.0, -18.0, 0.0), p); shake = maxf(shake, how * 0.004)
				if how > 9.0: chip(at, how * 0.2)
			1: sound("glass", far + clampf(how * 0.8 - 15.0, -16.0, 0.0), p); shake = maxf(shake, how * 0.006); floor_.hit(at, clampf(how * 0.0006, 0.0, 0.018) * tune.v.pane, 11.0)
			2:
				sound("post", far + clampf(how - 18.0, -12.0, 0.0), p)
				if loud and how > 7.0: sound("ping", far + clampf(how - 20.0, -12.0, 1.0), p)
				if how > 12.0: yell("ooh", -5.0); crowd.rise(2, 0.4, 1.0)
				r.net_knock(int(at.x > 0.0), Vector3(how * 0.03 * signf(at.x), 0.0, 0.0))
			3: sound("net", far - 6.0, p)
			4:
				sound("ice", far + clampf(how * 2.6 - 17.0, -17.0, -2.0), p * clampf(1.12 - how * 0.03, 0.9, 1.1))
				if how > 1.6: chip(at, how)
			5: sound("net", far)
			45: # the goal comes off
				sound("frame", far, p * 0.9); sound("check", far - 3.0, 0.8); shake = maxf(shake, 0.14); hud.call_out("THE NET IS OFF!", 1.9); yell("ooh", -6.0); crowd.rise(2, 0.45, 1.6); hud.buzz(70)
			46: sound("frame", far + clampf(how * 1.3 - 14.0, -16.0, -3.0), p * 1.08)
			47: # lost an edge
				sound("slip", far - 1.0, p); spill(who, 1.0); if you: hud.buzz(40)
			48: # the stick breaks
				sound("snap", far, p); hud.note("%s BREAKS THE STICK" % hud.man(who), 2.4); yell("ooh", -9.0); if you: hud.buzz(50)
			49: sound("clack", far + clampf(how * 0.9 - 13.0, -12.0, -3.0), p * randf_range(0.92, 1.1))
			50: # somebody against the boards and the glass
				sound("rattle", far + clampf(how * 1.6 - 15.0, -15.0, 0.0), p * clampf(1.1 - how * 0.012, 0.9, 1.1)); shake = maxf(shake, minf(how * 0.010, 0.13)); floor_.hit(Vector3(at.x, 1.9, at.z), clampf(how * 0.0085, 0.006, 0.075) * tune.v.pane, 4.6)
			51: # the goalkeeper leaves for one more skater
				hud.note(("%s PULL THEIR GOALKEEPER: ONE MORE SKATER" if how > 0.5 else "%s: EXTRA SKATER UNTIL THE WHISTLE") % ["BLUE", "RED"][r.team(who)], 3.2)
				if how > 0.5: yell("cheer", -10.0); crowd.rise(r.team(who), 0.5, 3.0)
			42: sound("blade", far + clampf(how * 0.7 - 11.0, -11.0, -1.0), p); if how > 6.0: chip(at, how * 0.4)
			44:
				if how > 22.0 and thud <= 0.0: thud = 0.09; sound("fall", far + clampf(how * 0.08 - 16.0, -14.0, -2.0), p * 0.86); shake = maxf(shake, minf(how, 160.0) * 0.0004); chip(at, minf(how * 0.03, 5.0))
			43: sound("skate", far + clampf(how * 0.6 - 10.0, -10.0, -2.0), p)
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
			18:
				var t_: int = int(how) if how >= 0.0 else r.team(who); show_t = 4.2; show_s = t_; show_x = r.puck().origin.x; pan_ = "Master"
				if loud: gala.horn(t_)
				else: sound("horn", -8.0)
				sound("alarm", -10.0); beacon.fire(show_x); crowd.rise(t_, 1.0, 4.5); crowd.snaps = 26.0; yell("cheer", -3.0 if t_ == 0 else -9.0); if t_ == 1: yell("boo", -10.0)
				if how < 0.0: hud.call_out("IT IS IN!", 1.6)
				else: hud.goal(t_); told_boards(t_); hud.buzz(250); gala.scored(show_x)
			52: if hud.tv.on(): hud.tv.shooter(who)
			53:
				if how < 0.5: hud.call_out("NO GOAL!", 1.5); yell("ooh", -6.0); crowd.rise(1 - r.team(who), 0.6, 2.0)
				if r.duel_won() >= 0: hud.call_out("%s WINS!" % ["BLUE", "RED"][r.duel_won()], 2.6); yell("cheer", -3.0); crowd.rise(r.duel_won(), 1.0, 5.0); gala.decided()
			19: sound("whistle", -9.0)
			20: sound("click", -16.0)
			26: sound("siren", -6.0); hud.call_out(["", "END OF THE 1ST", "END OF THE 2ND", "END OF THE 3RD", "ALL OVER"][r.period()] if r.stage() == 1 else "FINAL SIREN", 2.4); leds.say("THAT IS THE %s!" % (["", "1ST PERIOD", "2ND PERIOD", "3RD PERIOD", "OVERTIME"][clampi(r.period(), 1, 4)]) if r.stage() == 1 else "FINAL SIREN!", "BLUE %d - RED %d" % [r.score(0), r.score(1)], "YELLOW", 7.0, 13, "PUCK", false); hud.buzz(200); yell("cheer", -9.0); crowd.rise(2, 0.6, 3.0)
			27: sound("shatter", -4.0); burst(at); hud.call_out("THE GLASS!", 2.2); yell("ooh", -4.0); crowd.rise(2, 0.55, 2.0); shake = maxf(shake, 0.25); hud.buzz(160)
			28: sound("push%d" % (randi() % 3), far - 6.0, 0.8)
			29: sound("fall", far, 0.8); sound("board", far - 2.0, 0.8); yell("ooh", -4.0); crowd.rise(2, 0.7, 2.5)
			30: sound("fall", far - 14.0, 1.3)
			22: sound("pad", far + clampf(how * 0.4 - 12.0, -12.0, -1.0), p); if you: hud.buzz(20)
			23: sound("catch", far - 2.0, p)
			24: sound("drop", -6.0)
			25: sound("pad", far - 3.0, p * 1.15)
			31: hud.note("PENALTY COMING: %s" % ["BLUE", "RED"][r.team(who)], 2.6)
			32:
				if int(how) == 18: hud.sent = [hud.man(both[0]), hud.man(both[1])]
				hud.penalty(int(how), who); leds.say(hud.FOULS[int(how)], hud.man(who), "WHITE-" + ["BLUE", "RED"][r.team(who)], 4.5, 7, "STICKS", false); closeup = 0.0; closed = 0.0; yell("clap" if int(how) == 18 else "boo" if r.team(who) == 0 else "clap", -9.0); if r.team(who) == 1: crowd.rise(0, 0.5, 2.0)
			33: hud.call_out("OFFSIDE", 1.9)
			34: hud.call_out("ICING", 1.9)
			37:
				if how < 0.5: yell("ooh", -5.0); crowd.rise(2, 0.7, 3.0)
				else: hud.call_out("GLOVES OFF!", 1.9); yell("cheer", -6.0); crowd.rise(2, 1.0, 5.0); crowd.snaps = 14.0; hud.buzz(120)
			38: sound("stick" if int(how) == 1 else "glove", far - (3.0 if int(how) == 1 else 5.0), p)
			39: sound("whoosh", far - 12.0 + how * 2.0, p)
			40:
				sound("punch%d" % (randi() % 2) if how > 0.5 else "thump", far + clampf(how * 5.0 - 7.0, -6.0, 0.0), p); shake = maxf(shake, minf(how, 1.6) * 0.035); jolt = maxf(jolt, how); crowd.rise(2, 0.8, 1.6); if you: hud.buzz(40)
				if how > 0.9 and randf() < 0.55: yell("ooh", -7.0)
			41:
				sound("rip", far - (3.0 if how > 0.5 else 9.0), p)
				if how > 0.5: hud.call_out("JERSEY!", 1.5); yell("cheer", -8.0)
			36: hud.note("%s IS BACK" % hud.man(who), 2.4); sound("push0", far - 5.0, 0.8)
		if k in [6, 7] and r.team(who) == 0: hud.shot(how * 3.6)
		if gala.on(8): felt(k, how, who, you)
	pan_ = "Master"
# the same in the hands
func felt(k: int, how: float, who: int, you: bool) -> void:
	match k:
		2: if how > 5.0: gala.feel("post", clampf(how / 18.0, 0.4, 1.0))
		6: if you: gala.feel("shot")
		7: if you: gala.feel("slap")
		10: if you: gala.feel("got")
		11:
			if you: gala.feel("hit", clampf(how / 8.0, 0.55, 1.0))
			elif String(r.act(r.you())).begins_with("Down"): gala.feel("hurt")
		14: if you: gala.feel("stop")
		18: gala.feel("goal" if (r.team(who) if how < 0.0 else int(how)) == 0 else "against")
		22, 23, 25: if you or r.team(who) == 1: gala.feel("save", 0.6 if k == 25 else 1.0)
		24: gala.feel("tick", 1.6)
		26: gala.feel("siren")
		27, 29, 45: gala.feel("big")
		37: if how > 0.5: gala.feel("hit")
		40: if you: gala.feel("punch", clampf(how, 0.5, 1.0))
		47, 48: if you: gala.feel("hurt", 0.6)

func draw_all(dt: float) -> void:
	var cam: Camera3D = get_parent().cam; turn += dt; if not scene: men.show_men(cam.position); men.live(gala.on(6), 0.0 if paused else dt * gala.pace_(), cam.position); scrap.show_scrap(); men.show_bench(cam, dt, crowd.mood if r.score(0) + r.score(1) > 0 else Vector3.ZERO); cup.visible = party >= 0 and r.act(maxi(party, 0)) == "Cup"
	lights(dt); beacon.run(0.0 if paused else dt); leds.run(dt if not paused or hud.menu else 0.0)
	if tune.fog != null and tune.fog.visible: tune.fog.run(0.0 if paused else dt * tune.v.time, tune.v)
	if scene: trail.visible = false; cross.visible = false; return
	fall_of_hats(dt)
	if cup.visible: var at_: Transform3D = r.place(party); cup.transform = Transform3D(at_.basis, at_ * (r.hands(party) + Vector3(0, -0.04, 0)))
	var p: Transform3D = r.puck(); var high := p.origin.y; var at := p.origin; puck.transform = Transform3D(p.basis, at + Vector3(0, 0.024, 0)); floor_.run(0.0 if paused else dt * tune.v.time * gala.pace_(), interval != null and interval.on); below.transform = Transform3D(Basis.from_scale(Vector3(1, -1, 1)) * p.basis, Vector3(at.x, -high - 0.030, at.z)); spot.position = Vector3(at.x + high * 0.10, 0.007, at.z - high * 0.12); var u_ := p.basis.y; var thin := lerpf(0.42, 1.0, absf(u_.y)); spot.rotation.y = atan2(-u_.z, u_.x) if absf(u_.y) < 0.98 else 0.0; spot.scale = Vector3(thin, 1.0, 1.0) * (1.0 + high * 0.45); spot.material_override.set_shader_parameter("high", high)
	var v: Vector3 = r.puck_speed(); swift = maxf(v.length(), swift - 60.0 * dt); var fast: float = v.length() if r.holder() < 0 else 0.0; trail.visible = fast > 13.0
	if trail.visible: var back := -v.normalized(); trail.position = Vector3(at.x, maxf(0.012, high + 0.02), at.z); trail.look_at(trail.position - back, Vector3.UP); trail.scale = Vector3(1, 1, clampf(fast * 0.045, 0.3, 1.6)); trail.material_override.set_shader_parameter("strong", clampf((fast - 13.0) / 18.0, 0.0, 0.6))
	var y: int = r.you(); var w: Transform3D = r.place(y); ring.position = Vector3(w.origin.x, 0.009, w.origin.z); ring.visible = r.hero() < 0 and not gala.busy(); ring.material_override.set_shader_parameter("t", turn); ring.material_override.set_shader_parameter("power", r.power()); ring.material_override.set_shader_parameter("hit", r.flash(y)); ring.scale = Vector3.ONE * (1.0 + 0.7 * r.flash(y)); var a: Vector3 = r.aim(); cross.visible = a != Vector3.ZERO and not gala.busy(); cross.position = a - Vector3(signf(a.x) * 0.25, 0, 0)
	var film_: bool = gala.filming(); var seen: float = gala.pace_(); var iced: bool = gala.on(5) and not film_
	for i in r.count() + (0 if men.official.is_empty() else 1):
		var act: String = r.act(i); var vel: Vector3 = r.velocity(i); var pace := vel.length(); var pl: Transform3D = r.place(i); var down := act.begins_with("Down"); var bite: float = 0.0 if paused else clampf(pace * 0.16, 0.0, 1.0) if act == "Stop" and pace > 1.2 else clampf(pace * 0.06, 0.0, 0.5) if down and pace > 2.0 else clampf((r.carve(i) - 0.42) * 1.3, 0.0, 0.42)
		if spilt.size() > i and spilt[i] > 0.0: spilt[i] -= dt; bite = maxf(bite, 0.8)
		var s: CPUParticles3D = snow[i]; var k_: float = bite * tune.v.snow; s.emitting = k_ > 0.03
		if s.emitting: # a fan from the whole length of the blades, the way he was going
			var d := vel / maxf(pace, 0.01); var turn_: bool = not down and act != "Stop"; var out := d
			if turn_: var right := Vector3(-d.z, 0, d.x); out = (d * 0.55 + right * (-1.0 if r.bent(i) > 0.0 else 1.0) * 0.85).normalized() # out of the bend
			s.transform = Transform3D(Basis(out, Vector3.UP, out.cross(Vector3.UP)), pl.origin + out * (0.20 if turn_ else 0.30) + Vector3(0, 0.03, 0)); s.direction = Vector3(1.0, lerpf(0.10, 0.17, bite), 0.0); s.initial_velocity_min = 0.6 + pace * lerpf(0.5, 0.95, bite); s.initial_velocity_max = 1.4 + pace * lerpf(0.9, 1.5, bite); s.scale_amount_min = 0.40 * k_ + 0.40; s.scale_amount_max = 1.2 * k_ + 0.95; s.color = Color(1, 1, 1, clampf(0.55 + bite, 0.0, 1.0))
		if seen != s.speed_scale: s.speed_scale = seen
		if iced and bite > 0.25 and not paused and randf() < dt * 40.0: var w_ := Vector3(-vel.z, 0, vel.x).normalized(); scars.heap(pl.origin + vel * (0.05 + 0.05 * randf()) + w_ * randf_range(-0.3, 0.3), randf_range(0.10, 0.26), 0.10 + 0.13 * bite, Vector2(w_.x, w_.z), randf_range(1.0, 2.2))
		if down: continue
		if film_: continue
		var f: PackedVector3Array = r.marks(i)
		for k in 2:
			var q: Vector3 = pl * f[k]; var was: Vector3 = feet[i][k]
			if f[k].y > 0.245: feet[i][k] = Vector3.INF; continue
			q.y = 0.0; if was == Vector3.INF or (q - was).length() > 2.5: feet[i][k] = q; continue
			var d := q - was; var l := d.length()
			if l > 0.24:
				tracks.set_instance_transform(mark, Transform3D(Basis(Vector3(d.z / l * (3.4 if act == "Stop" else 1.0 + 1.6 * clampf(r.carve(i) - 0.35, 0.0, 1.0)), 0, -d.x / l), Vector3.UP, d), (q + was) * 0.5)); tracks.set_instance_color(mark, Color(0.52, 0.63, 0.80, 0.42)); mark = (mark + 1) % maxi(12, int(TRACKS * tune.v.long)); feet[i][k] = q
				if iced: scars.cut(was, q, 2.6 if act == "Stop" else 1.0 + 0.8 * clampf(r.carve(i), 0.0, 1.0), 0.20 if act == "Stop" else 0.15)
	scars.run(dt, gala.on(5), 1.0 - exp(-scars.skated / 5200.0))

# the measured way of the old camera: a sixteenth of the way nearer every tick, a quiet zone round the middle, looking ahead towards the goal under attack
func camera(dt: float) -> void:
	var at: Vector3 = r.puck().origin; var h: int = r.holder(); var v: Vector3 = r.puck_speed(); var ahead := 0.0
	if h >= 0: ahead = (2.6 if r.team(h) == 0 else 2.0) * r.way(r.team(h)) * tune.v.ahead
	if gala.filming(): gala.film_view(dt); return
	if gala.showing() and gala.lit: gala.show_view(dt); return
	var w: float = r.way(0); if party >= 0: ceremony(dt); return
	if gala.tapping > 0.0 and not scene: gala.bench_view(dt); return
	if scene: interval.view(dt); return
	# a penalty: the referee shows what it was for
	closed += dt; if close():
		var o: Transform3D = r.place(r.count()); var f := o.basis.z; var k := clampf((closed - 0.55) / 2.7, 0.0, 1.0); var u := (f * 4.7 + f.cross(Vector3.UP) * lerpf(1.3, 0.4, k)) * lerpf(1.0, 0.92, k); while not on_ice(o.origin + u, 0.7) and u.length() > 2.2: u *= 0.95
		var e := o.origin + u; var c_: Camera3D = get_parent().cam; c_.fov = 38.0; c_.position = Vector3(e.x, 1.72, e.z); c_.look_at(o.origin + Vector3(0, 1.12, 0)); return
	if not boxing.is_empty() and boxing[2] > 0.0 and view != 4 and view != 6: ringside(dt); men.clear = 2.2; r.eye(get_parent().cam.position, true); return
	men.clear = 0.0; r.eye(Vector3.ZERO, false)
	if not from_.is_empty() and closed < 0.6 and r.paused(): return # until the referee shows it, stay there
	var hero: int = r.hero(); if hero >= 0 and view != 4 and view != 6: at = r.place(hero).origin; v = Vector3.ZERO; ahead = 0.0 # after a goal it is he one wants to see
	if gala.middle: if not r.paused(): gala.middle = false
	if gala.middle and hero < 0: at = Vector3.ZERO; v = Vector3.ZERO; ahead = 0.0
	joy = move_toward(joy, 1.0 if hero >= 0 else 0.0, dt * 0.9); from_ = []; lead = move_toward(lead, ahead, 12.0 * dt); var to := Vector2(at.x + lead + clampf(v.x, -14.0, 14.0) * 0.30 * tune.v.ahead, at.z); var d := to - focus; var quiet := Vector2(0.7, 1.6 if view != 1 else 0.7); d.x = signf(d.x) * maxf(absf(d.x) - quiet.x, 0.0); d.y = signf(d.y) * maxf(absf(d.y) - quiet.y, 0.0)
	focus += d * (1.0 - pow(15.0 / 16.0, 60.0 * dt * tune.v.quick)); focus.x = clampf(focus.x, -24.0, 24.5); focus.y = clampf(focus.y, -7.0, 7.0); var main := get_parent(); var c: Camera3D = main.cam; shake = move_toward(shake, 0.0, dt * 0.45 + shake * dt * 5.0); var j: Vector3 = Vector3(sin(turn * 71.0), sin(turn * 83.0 + 1.0), sin(turn * 64.0 + 2.0)) * shake * tune.v.shake; # the arena always lies the same way: only the sides change ends
	var pos: Vector3; var see: Vector3; var fov: float; var wire: Array = [] if paused else sky.run(dt, at, v, r.paused() or r.drawing() or hero >= 0, tune.v)
	if wire.is_empty(): wire = sky_
	sky_ = wire; sky.visible = view != 7
	match view:
		0: pos = Vector3(focus.x - 16.3, 12.2, focus.y * 0.90); see = Vector3(focus.x + 1.0, 0.5, focus.y * 0.95); fov = 36.0
		1: pos = Vector3(focus.x * 0.93, 12.4, 21.5); see = Vector3(focus.x * 0.97, 0.4, focus.y * 0.42 - 1.0); fov = 34.0
		2:
			var u: Vector3 = r.place(r.you()).origin.lerp(at, 0.25); pos = Vector3(maxf(u.x - 6.6, -29.0), 3.5, u.z * 0.94); see = Vector3(u.x + 3.2, 0.9, u.z); fov = 48.0
			if w < 0.0: pos = Vector3(maxf(u.x - 12.0, -34.0), 5.4, u.z * 0.94); see = Vector3(u.x - 1.6, 0.6, u.z) # you come towards it: from further away, so that you see where you skate
			if fly.is_empty(): fly = [pos, see]
			var k := 1.0 - exp(-dt * 7.0 * tune.v.quick); fly[0] = fly[0].lerp(pos, k); fly[1] = fly[1].lerp(see, k); pos = fly[0]; see = fly[1]
		3: var q := ropes(dt, at, v, 1.0); pos = q[0]; see = q[1]; fov = 50.0
		4: # through the eyes of the one you steer
			var u: Transform3D = r.place(r.you()); pos = u * (r.marks(r.you())[4] as Vector3) + u.basis.z * 0.46 + Vector3(0, 0.13, 0); see = pos + (u.basis.z * 6.0).lerp((at - pos).normalized() * 6.0, 0.45) + Vector3(0, -0.5, 0); fov = 74.0
			if fly.is_empty(): fly = [pos, see]
			if (fly[0] - pos).length() > 2.0: fly = [pos, see] # another man: a cut
			fly[0] = fly[0].lerp(pos, 1.0 - exp(-dt * 26.0)); fly[1] = fly[1].lerp(see, 1.0 - exp(-dt * 9.0)); pos = fly[0]; see = fly[1]
		5: pos = Vector3(-29.1 * w, 2.35, 0.0); see = Vector3(maxf(focus.x * w, -26.0) * w, 0.5, focus.y * 0.9); fov = 58.0 # behind your goalkeeper, wherever he is
		6:
			var u: Vector3 = r.place(r.count()).origin if not men.official.is_empty() else Vector3(0, 0, 8); if not men.official.is_empty(): u = r.place(r.count()) * (r.marks(r.count())[4] as Vector3) - Vector3(0, 1.66, 0)
			pos = u + Vector3(0, 1.80, 0); see = at + Vector3(0, 0.6, 0); if (see - pos).length() < 1.6: see = pos + (see - pos).normalized() * 1.6
			if fly.is_empty(): fly = [pos, see]
			fly[0] = fly[0].lerp(pos, 1.0 - exp(-dt * 12.0)); fly[1] = fly[1].lerp(see, 1.0 - exp(-dt * 6.0)); var d_: Vector3 = (fly[1] - fly[0]); d_.y = 0.0; pos = fly[0] + d_.normalized() * 0.50; see = fly[1]; fov = 64.0
		7: if wire.size(): pos = wire[0]; see = wire[1]; fov = wire[2]
	if view in [0, 1, 3, 5, 7]: fly = []
	if view != 3: cable = []
	if joy > 0.0 and view in [0, 1, 3, 7]: var k := smoothstep(0.0, 1.0, joy); see = see.lerp(at + Vector3(0, 0.9, 0), k * 0.94); fov = lerpf(fov, fov * 0.58, k)
	place(c, pos, see, fov, j)

# at a fight every camera comes down to them and goes round them slowly, on the side where there is room
var joy := 0.0
var boxing := []
var sky: Node3D
var sky_ := []
var both := [0, 0]
var scrap: Node3D
var from_ := []
var side_yaw := 0.0
var jolt := 0.0
func ringside(dt: float) -> void:
	var c: Camera3D = get_parent().cam; var a: Vector3 = r.place(int(boxing[0])).origin; var b: Vector3 = r.place(int(boxing[1])).origin; var mid := (a + b) * 0.5; var line := Vector2(b.x - a.x, b.z - a.z); var down: bool = boxing[3] >= 0.0
	var home := Vector2(-mid.x, -mid.z * 1.6 + 0.5); var side := line.orthogonal(); if side.dot(home) < 0.0: side = -side
	if from_.is_empty(): # a goalkeeper stays where he is: then from the other flank
		var there := func(s_: Vector2) -> bool: return range(r.count()).any(func(i): return r.role(i) == 0 and not i in both and Geometry2D.get_closest_point_to_segment(Vector2(r.place(i).origin.x, r.place(i).origin.z), Vector2(mid.x, mid.z), Vector2(mid.x, mid.z) + s_.normalized() * 4.6).distance_to(Vector2(r.place(i).origin.x, r.place(i).origin.z)) < 1.3)
		if there.call(side) and not there.call(-side) and on_ice(mid - Vector3(side.normalized().x, 0, side.normalized().y) * 3.6, 0.45): side = -side
	if from_.is_empty(): from_ = [c.position, c.global_transform.basis.get_rotation_quaternion(), c.fov, 0.0, mid, 4.4]; side_yaw = side.angle()
	elif side.dot(Vector2.from_angle(side_yaw)) < 0.0: side = -side # whichever flank is nearer: when they turn it goes with them, never through them
	from_[3] += dt; side_yaw += clampf(wrapf(side.angle() + 0.30 * sin(from_[3] * 0.5) - side_yaw, -PI, PI), -1.0, 1.0) * (1.0 - exp(-dt * 4.5)); jolt = move_toward(jolt, 0.0, dt * 5.0)
	from_[4] = (from_[4] as Vector3).lerp(mid, 1.0 - exp(-dt * 5.0)); from_[5] = lerpf(from_[5], (5.0 if down else (3.5 if boxing[5] > 0.0 else 3.9)) - jolt * 0.12, 1.0 - exp(-dt * 2.2)); var d: Vector2 = Vector2.from_angle(side_yaw) * from_[5]; var at: Vector3 = from_[4] + Vector3(d.x, 0, d.y); var n := 0
	while not on_ice(at, 0.45) and n < 30: d = d.rotated(0.06 * (1.0 if d.cross(home) > 0.0 else -1.0)); at = from_[4] + Vector3(d.x, 0, d.y); n += 1
	var pos := Vector3(at.x, 1.95 if down else 1.62, at.z); var see: Vector3 = from_[4] + Vector3(0, 0.92 if down else 1.12, 0); var j: Vector3 = Vector3(sin(turn * 71.0), sin(turn * 83.0 + 1.0), 0) * shake * tune.v.shake; shake = move_toward(shake, 0.0, dt * 0.45 + shake * dt * 5.0); place(c, pos, see, 40.0, j)
	var k := smoothstep(0.0, 1.15, from_[3])
	if k < 1.0: var q := c.global_transform.basis.get_rotation_quaternion(); var p := c.position; var f := c.fov; c.transform = Transform3D(Basis((from_[1] as Quaternion).slerp(q, k)), (from_[0] as Vector3).lerp(p, k)); c.fov = lerpf(from_[2], f, k)
# what the debug mode adds to every camera
func place(c: Camera3D, pos: Vector3, see: Vector3, fov: float, j: Vector3) -> void:
	var t: Dictionary = tune.v; var d := pos - see; var f := clampf(fov * t.persp, 4.0, 130.0); d *= t.far * tan(deg_to_rad(fov) * 0.5) / tan(deg_to_rad(f) * 0.5)
	if t.turn != 0.0: d = d.rotated(Vector3.UP, deg_to_rad(t.turn))
	pos = see + d + Vector3(0, t.high, 0); pos.y = clampf(pos.y, 0.25, 20.5); if d.length() > 0.1 and (pos - see).cross(Vector3.UP).length() < 0.02: pos.x -= 0.05
	c.near = 0.34 if view in [4, 6] and t.far <= 1.3 else 0.1; c.fov = clampf(rad_to_deg(2.0 * atan(tan(deg_to_rad(f) * 0.5) / t.zoom)), 2.0, 140.0); c.position = pos + j; c.look_at(see + j); if t.tilt != 0.0: c.rotate_object_local(Vector3.RIGHT, deg_to_rad(t.tilt))
	if view == 3 and not cable.is_empty(): c.rotate_object_local(Vector3.BACK, cable[5])
	if view == 7 and sky.visible == false: c.rotate_object_local(Vector3.BACK, sky.lean)
# the camera on four ropes: it flies after the play, dips and swings, and goes round while they wait for the puck
func ropes(dt: float, at: Vector3, v: Vector3, w: float) -> Array:
	var still: bool = r.paused() or r.drawing(); if cable.is_empty(): cable = [Vector3(at.x - 13.0 * w, 7.0, at.z), Vector3.ZERO, at, 0.0, 0.0, 0.0, Vector3.ZERO]
	if paused: return [cable[0], cable[2]]
	cable[3] += dt; var t: float = cable[3]; if still: cable[4] += dt * 0.42
	else: cable[4] = wrapf(cable[4], -PI, PI) * exp(-dt * 0.9)
	var x := at.x * w; var deep := smoothstep(12.0, 24.0, x); var a: float = 0.50 * sin(t * 0.21) + 0.16 * sin(t * 0.53 + 1.0) - at.z * w * 0.035 + cable[4]; var far := 13.0 + 1.8 * sin(t * 0.17 + 2.0) - 2.6 * deep; var high := 6.6 + 1.7 * sin(t * 0.29) - 2.1 * deep + 0.05 * minf(v.length(), 20.0)
	if still: far = lerpf(far, 10.0, 0.7); high = lerpf(high, 3.7, 0.7)
	var ahead: Vector3 = Vector3(clampf(v.x, -15, 15) * 0.30, 0, clampf(v.z, -15, 15) * 0.16) * tune.v.ahead; var to: Vector3 = at + ahead * 0.5 + Vector3(-cos(a) * w * far, 0, -sin(a) * w * far); to.x = clampf(to.x, -35.0, 35.0); to.z = clampf(to.z, -14.5, 14.5); to.y = maxf(high, 4.6 if absf(to.x) > 28.5 or absf(to.z) > 11.8 else 2.6)
	# heavy and soft, like something that hangs
	var q: float = 2.1 * tune.v.quick; var n := maxi(1, ceili(dt * 120.0)); var h := dt / n
	for i in n: cable[1] += ((to - cable[0]) * q * q - cable[1] * 2.0 * q).limit_length(66.0) * h; cable[1] = cable[1].limit_length(17.0); cable[0] += cable[1] * h
	var see: Vector3 = at + ahead + Vector3(0, 0.6, 0); see.x = clampf(see.x, -28.5, 28.5); var e: float = 6.5 * tune.v.quick
	for i in n: cable[6] += ((see - cable[2]) * e * e - cable[6] * 2.0 * e) * h; cable[2] += cable[6] * h
	# when it passes close over the play it does not whip round
	var f: Vector3 = (cable[2] - cable[0]).normalized(); var long: float = cable[2].distance_to(cable[0]); if cable.size() > 7: var by: float = cable[7].angle_to(f); var most := 2.6 * dt; if by > most and by < 3.1: f = cable[7].slerp(f, most / by)
	if cable.size() < 8: cable.append(f)
	cable[7] = f; cable[5] = lerpf(cable[5], clampf(cable[1].dot(f.cross(Vector3.UP)) * -0.011, -0.11, 0.11), 1.0 - exp(-dt * 3.0)); return [cable[0], cable[0] + f * long]

func close() -> bool: return closed > 0.55 and closed < 3.3 and r.paused() and not men.official.is_empty() and r.called().x > 4 and party < 0
func on_ice(p: Vector3, gap: float) -> bool: var x := absf(p.x) - (30.48 - 8.53); var z := absf(p.z) - (12.95 - 8.53); return maxf(x, z) < 8.53 - gap and (x < 0.0 or z < 0.0 or Vector2(x, z).length() < 8.53 - gap)
func yell(n: String, db: float) -> void: if people(): sound(n, db, randf_range(0.96, 1.04))
# between whistles: the organ, clapping, a flash here and there, and they rise when a man of theirs breaks through
func life(dt: float) -> void:
	if not people(): return
	organ -= dt; var h: int = r.holder(); var sung: bool = gala.on(0); if sung: gala.sing(dt); organ = maxf(organ, 1.0)
	if organ < 0.0: organ = randf_range(16.0, 34.0); sound(["organ0", "organ1", "organ2", "clap", "clap"][randi() % 5], -17.0)
	if r.drawing(): crowd.snaps = maxf(crowd.snaps, 1.5)
	if h >= 0: var t: int = r.team(h); var x: float = r.puck().origin.x * r.way(t); if x > 14.0: crowd.rise(t, clampf((x - 14.0) * 0.035, 0.0, 0.32), 0.4)
# a man's third goal: the hats of the house come down on the ice
func hats(side_: int) -> bool:
	var g: PackedInt32Array = r.goals(); var k := g.size() - 9; if k < 0 or not people(): return false
	var n := 0; for i in range(0, g.size(), 9): n += int(g[i] == side_ and g[i + 3] == g[k + 3] and g[i + 4] == g[k + 4])
	if n != 3: return false
	hats_now(); return true
func hats_now() -> void:
	var c := clampf(r.puck().origin.x, -20.0, 20.0); flying = []
	for i in 46: flying.append([Vector3(clampf(c + randf_range(-13, 13), -24.0, 24.0), randf_range(3.5, 7.5), (13.5 + randf() * 5.0) * (1.0 if randf() < 0.5 else -1.0)), Vector3.ZERO, randf_range(0.2, 2.6), Vector3(randf_range(-6, 6), randf_range(-9, 9), randf_range(-6, 6)), Vector3(randf() * TAU, 0, 0), [Color("c21f30"), Color("1c4fb8"), Color("f2f5fa"), Color("20242e"), Color("e0a92c")][randi() % 5]])
	for f in flying: var to := Vector3(clampf(f[0].x + randf_range(-5, 5), -26.0, 26.0), 0.0, randf_range(-9, 9)); var t := randf_range(1.1, 1.7); f[1] = Vector3((to.x - f[0].x) / t, (0.0 - f[0].y) / t + 4.9 * t, (to.z - f[0].z) / t)
	yell("cheer", -2.0)
func lights(dt: float) -> void:
	if show_t <= 0.0: return
	if not paused: show_t -= dt
	var k := smoothstep(0.0, 0.7, show_t) * smoothstep(4.2, 3.8, show_t); var t := show_t * 1.9; var c := Vector2(clampf(show_x, -19.0, 19.0), 0.0); var p := []
	for i in 4: var a := t * (1.0 if i % 2 == 0 else -0.8) + i * PI / 2; p.append(c + Vector2(cos(a) * 9.0, sin(a * 1.3 + i) * 7.0))
	var col: Color = [Color(0.10, 0.36, 1.0), Color(1.0, 0.10, 0.12)][show_s]; var on: bool = hud.set_.shine
	RenderingServer.global_shader_parameter_set("house", tune.v.house * (1.0 - (0.42 * k * minf(tune.v.show, 1.0) if on else 0.0))); RenderingServer.global_shader_parameter_set("beam_a", Vector4(p[0].x, p[0].y, p[1].x, p[1].y)); RenderingServer.global_shader_parameter_set("beam_b", Vector4(p[2].x, p[2].y, p[3].x, p[3].y)); RenderingServer.global_shader_parameter_set("beam_col", Vector4(col.r, col.g, col.b, 0.62 * k * tune.v.show if on else 0.0))
func fall_of_hats(dt: float) -> void:
	if flying.is_empty(): if caps != null and caps.visible_instance_count > 0: caps.visible_instance_count = 0
	if flying.is_empty(): return
	if caps == null:
		caps = MultiMesh.new(); caps.transform_format = MultiMesh.TRANSFORM_3D; caps.use_colors = true; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var top := []; var ring_ := []
		for i in 10: var a := i * TAU / 10; ring_.append(Vector3(cos(a) * 0.15, 0, sin(a) * 0.17)); top.append(Vector3(cos(a) * 0.12, 0.11, sin(a) * 0.13))
		var quad := func(a, b, c, d, l): for v in [a, b, c, a, c, d]: st.set_color(Color(l, l, l)); st.add_vertex(v)
		for i in 10: var j := (i + 1) % 10; quad.call(ring_[i], top[i], top[j], ring_[j], 0.62 + 0.25 * cos(i * TAU / 10)); quad.call(top[i], Vector3(0, 0.155, 0), Vector3(0, 0.155, 0), top[j], 0.95)
		for i in 4: var a := PI * 0.18 + i * PI * 0.16; var b := a + PI * 0.16; quad.call(Vector3(cos(a) * 0.15, 0.012, sin(a) * 0.17), Vector3(cos(b) * 0.15, 0.012, sin(b) * 0.17), Vector3(cos(b) * 0.20, 0.0, sin(b) * 0.30), Vector3(cos(a) * 0.20, 0.0, sin(a) * 0.30), 0.5)
		caps.mesh = st.commit(); var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.vertex_color_use_as_albedo = true; m.cull_mode = BaseMaterial3D.CULL_DISABLED; caps.mesh.surface_set_material(0, m); caps.instance_count = 60; var o := MultiMeshInstance3D.new(); o.multimesh = caps; o.custom_aabb = AABB(Vector3(-32, 0, -20), Vector3(64, 12, 40)); add_child(o)
	caps.visible_instance_count = flying.size(); var i := 0; var gone: bool = r.drawing()
	for f in flying:
		if not paused:
			f[2] -= dt
			if f[2] < 0.0 and f[0].y > 0.0:
				f[1].y -= 9.8 * dt; f[0] += f[1] * dt; f[4] += f[3] * dt
				if f[0].y <= 0.0: f[0].y = 0.0; f[1] = Vector3(f[1].x, 0, f[1].z) * 0.35; f[4] = Vector3(0, f[4].y, 0)
			elif f[0].y <= 0.0: f[0] += f[1] * dt; f[1] = f[1].move_toward(Vector3.ZERO, 5.0 * dt)
		caps.set_instance_transform(i, Transform3D(Basis.from_euler(f[4]).scaled(Vector3.ONE * (1.25 if f[2] < 0.0 else 0.0)), f[0])); caps.set_instance_color(i, f[5]); i += 1
	if gone: flying = []
# a pane bursts
var spilt := [] # who throws up snow for a moment, and how long yet
func spill(who: int, how: float) -> void:
	if spilt.size() != snow.size(): spilt = []; for i in snow.size(): spilt.append(0.0)
	if who < spilt.size(): spilt[who] = 0.22 * how
# a few crumbs of ice where the puck lands or is struck
var chips := []
func chip(at: Vector3, how: float) -> void:
	if tune.v.snow <= 0.0 or at.y > 0.4: return
	if chips.is_empty():
		for i in 5: var s := CPUParticles3D.new(); s.amount = 14; s.lifetime = 0.42; s.one_shot = true; s.emitting = false; s.explosiveness = 0.96; s.gravity = Vector3(0, -8.0, 0); s.direction = Vector3.UP; s.spread = 62.0; s.scale_amount_min = 0.35; s.mesh = snow[0].mesh; s.material_override = snow[0].material_override; s.color = snow[0].color; s.color_ramp = snow[0].color_ramp; add_child(s); chips.append(s)
	var c: CPUParticles3D = chips.pop_front(); chips.append(c); c.position = Vector3(at.x, 0.02, at.z); var k := clampf(how * 0.12, 0.2, 1.0); c.scale_amount_max = 0.9 * tune.v.snow * k + 0.3; c.initial_velocity_min = 0.4; c.initial_velocity_max = 0.8 + 2.2 * k; c.restart()
var swift := 0.0 # how fast the puck was just now
func burst(at: Vector3) -> void:
	var p := Vector3(clampf(at.x, -30.4, 30.4), 1.9, clampf(at.z, -12.9, 12.9)); var main := get_parent(); main.crack(p)
	var s := CPUParticles3D.new(); s.amount = 130; s.lifetime = 1.5; s.one_shot = true; s.explosiveness = 0.97; s.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; s.emission_box_extents = Vector3(0.9, 0.8, 0.12) if absf(p.z) > 12.0 else Vector3(0.12, 0.8, 0.9); s.gravity = Vector3(0, -9.0, 0); s.direction = Vector3(-signf(p.x) if absf(p.x) > 29.0 else 0.0, 0.25, -signf(p.z) if absf(p.z) > 11.0 else 0.0); s.spread = 65.0; s.initial_velocity_min = 0.6; s.initial_velocity_max = 5.0; s.angular_velocity_min = -500.0; s.angular_velocity_max = 500.0; s.angle_max = 360.0; s.particle_flag_rotate_y = true; s.scale_amount_min = 0.4; s.scale_amount_max = 1.6
	var tri := PrismMesh.new(); tri.size = Vector3(0.10, 0.13, 0.008); var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_color = Color(0.84, 0.95, 1.0, 0.75); tri.material = m; s.mesh = tri; s.position = p; add_child(s); s.emitting = true; get_tree().create_timer(3.0).timeout.connect(s.queue_free)
# the winners round their captain, the cup in the air
func ceremony(dt: float) -> void:
	var c: Camera3D = get_parent().cam; var k := 1.0 - pow(1.0 - clampf(scene_t / 7.0, 0.0, 1.0), 2.0); var a := lerpf(-0.42, 0.20, k); var far := lerpf(8.6, 5.9, k); c.fov = 44.0; c.position = Vector3(1.0 + cos(a) * far, lerpf(1.2, 1.9, k), sin(a) * far); c.look_at(Vector3(0.7, 1.55, 0.0))
