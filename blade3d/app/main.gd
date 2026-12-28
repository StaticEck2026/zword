extends Node3D
# The arena, to walk about in. Everything stands where out/arena.py put it; one unit is one metre.

const SEAT := {"seatA": Color("1f55c4"), "seatB": Color("1b4bb0"), "seatC": Color("d0273c")}
# colours and what is special about each material of the model
const PAINT := {
	"board": ["f3f6fa", 0.0, 0.25], "kick": ["f5c21a", 0.0, 0.2], "cap": ["1c50b4", 0.0, 0.3], "capred": ["d02238", 0.0, 0.3], "seam": ["9aa8bc"], "boardback": ["b8c2d0"], "latch": ["5a6474"],
	"post": ["aeb8c6"], "concrete": ["747c8c"], "riser": ["4c5464"], "stair": ["99a2b2"], "nose": ["f0c83c"], "rail": ["c4ccd8"], "rubber": ["343e54"], "wall": ["1e2c54"], "wall2": ["2c3e72"],
	"dark": ["0c1020"], "roof": ["141a2c"], "truss": ["59647c"], "duct": ["8d98aa"], "bench": ["a86e3a"], "benchleg": ["3a4458"], "table": ["e8ecf2"], "pipe": ["d81e34", 0.0, 0.3], "pad": ["f4f6fa"],
	"suite": ["ffc27c", 0.9], "frame": ["10162a"], "lamp": ["f4f8ff", 3.0], "portal": ["f0bc84", 0.75], "tube": ["ffe8c8", 2.0], "exit": ["30e080", 1.6], "screen": ["ffffff", 1.5], "ribbon": ["ffffff", 1.3], "shell": ["161c2e", 0.0, 0.2],
	"flagr": ["c4203a"], "flagb": ["1e4cae"], "flagw": ["eef2f8"], "seatA": ["1f55c4"], "seatB": ["1b4bb0"], "seatC": ["d0273c"], "seatleg": ["2a3142"]}
const VIEWS := [["TV", Vector3(0, 15.5, 31), Vector3(0, 1.0, -2.5), 46.0], ["ICE", Vector3(-23.5, 1.6, 8.5), Vector3(3, 3.4, -4), 62.0], ["GOAL", Vector3(-21.5, 1.7, 4.8), Vector3(-28.0, 0.7, -0.4), 48.0],
	["BENCH", Vector3(-9, 3.2, -2.5), Vector3(4, 1.6, -16), 58.0], ["SEAT", Vector3(21, 8.4, -24), Vector3(-6, 1, 4), 64.0], ["HIGH", Vector3(-37, 14.6, 24.5), Vector3(6, 2.5, -3), 62.0]]
var cam: Camera3D
var mats := {}
var target := Vector3.ZERO
var yaw := 0.0
var pitch := 0.0
var pos := Vector3.ZERO
var fov := 50.0
var tween: Tween
var tour := true
var clock := 0.0
var fingers := {}
var fps: Label
var bar: HBoxContainer
var men: Node3D
var row: HBoxContainer
var who: Label
var rules: Object
var round_it := false
var az := 0.45
var up := 0.10
var far := 3.6

func shader(n: String) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://%s.gdshader" % n); return m

func material(n: String, below := false) -> Material:
	var key := n + ("_" if below else "")
	if mats.has(key): return mats[key]
	var m: ShaderMaterial
	match n:
		"net": m = shader("net"); m.set_shader_parameter("tex", load("res://net.png"))
		"glass": m = shader("glass"); m.set_shader_parameter("col", Color(0.62, 0.80, 0.88, 0.055)); m.set_shader_parameter("shine", 1.0); m.render_priority = 2
		"glassedge": m = shader("glass"); m.set_shader_parameter("col", Color(0.72, 0.90, 0.95, 0.6)); m.render_priority = 2
		"safety": m = shader("glass"); m.set_shader_parameter("col", Color(0.70, 0.76, 0.85, 0.045)); m.render_priority = 1
		"ice": m = shader("ice"); m.set_shader_parameter("tex", load("res://ice.png")); m.render_priority = -1
		_:
			var p: Array = PAINT.get(n, ["ff00ff"]); m = shader("solid"); m.set_shader_parameter("col", Color(p[0]))
			if p.size() > 1: m.set_shader_parameter("glow", p[1])
			if p.size() > 2: m.set_shader_parameter("gloss", p[2])
			if n in ["screen", "ribbon"]: m.set_shader_parameter("pic", true); m.set_shader_parameter("tex", load("res://%s.png" % n))
	if below: m.set_shader_parameter("below", true); m.render_priority = -3
	mats[key] = m; return m

func dress(node: Node, below: bool) -> void:
	for c in node.get_children(): dress(c, below)
	if node is MeshInstance3D:
		if below and String(node.name) in ["Ice", "Walk", "SafetyNet", "Benches"]: node.visible = false; return
		for i in node.mesh.get_surface_count():
			node.set_surface_override_material(i, material(node.mesh.surface_get_material(i).resource_name, below))

func seats() -> void:
	var f := FileAccess.open("res://seats.bin", FileAccess.READ); var n := f.get_32(); var kinds := [[], [], []]
	for i in n:
		var v := []; for k in 7: v.append(f.get_float())
		var step := f.get_8(); var row := f.get_8(); f.get_8(); f.get_8()
		kinds[2 if (row == 0 or row == (13 if step == 0 else 11)) else step].append(v)
	# close by the whole seat, further off a simple one; by blocks, so that what is out of view is not drawn
	for far in [false, true]:
		var s: Node = load("res://seatfar.glb" if far else "res://seat.glb").instantiate(); var shape: ArrayMesh = s.find_children("*", "MeshInstance3D")[0].mesh; s.queue_free()
		for k in 3:
			var mesh: ArrayMesh = shape.duplicate()
			for q in mesh.get_surface_count():
				var leg: bool = shape.surface_get_material(q).resource_name == "seatleg"; var m := shader("seat"); m.set_shader_parameter("col", Color("3a4358") if leg else SEAT[["seatA", "seatB", "seatC"][k]]); mesh.surface_set_material(q, m)
			var blocks := {}
			for v in kinds[k]:
				var b := Vector2i(floori(v[0] / 12.0), floori(v[1] / 12.0)); if not blocks.has(b): blocks[b] = []
				blocks[b].append(v)
			for b in blocks:
				var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = mesh; mm.instance_count = blocks[b].size(); var i := 0
				for v in blocks[b]:
					mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, v[3]), Vector3(v[0], v[2], -v[1]))); mm.set_instance_color(i, Color(v[4] / 2.0, v[5] / 2.0, v[6] / 2.0)); i += 1
				var o := MultiMeshInstance3D.new(); o.multimesh = mm
				if far: o.visibility_range_begin = 24.0
				else: o.visibility_range_end = 24.0
				add_child(o)

func _ready() -> void:
	var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; e.environment.background_color = Color("0a0f20"); e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.environment.ambient_light_color = Color(0.72, 0.8, 0.95); e.environment.ambient_light_energy = 0.62; add_child(e)
	var a: Node3D = load("res://arena.glb").instantiate(); add_child(a); dress(a, false)
	var b: Node3D = load("res://arena.glb").instantiate(); b.scale = Vector3(1, -1, 1); b.position.y = -0.004; add_child(b); dress(b, true)
	seats(); men = Node3D.new(); men.set_script(load("res://skaters.gd")); add_child(men); cam = Camera3D.new(); cam.near = 0.1; cam.far = 220.0; add_child(cam); ui(); go(0, true); meet(0)

func ui() -> void:
	var l := CanvasLayer.new(); add_child(l); var root := Control.new(); root.set_anchors_preset(Control.PRESET_FULL_RECT); root.mouse_filter = Control.MOUSE_FILTER_IGNORE; l.add_child(root)
	bar = HBoxContainer.new(); bar.set_anchors_preset(Control.PRESET_BOTTOM_WIDE); bar.offset_top = -84; bar.offset_bottom = -22; bar.alignment = BoxContainer.ALIGNMENT_CENTER; bar.add_theme_constant_override("separation", 12); bar.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(bar)
	row = HBoxContainer.new(); row.set_anchors_preset(Control.PRESET_TOP_WIDE); row.offset_top = 18; row.offset_bottom = 80; row.alignment = BoxContainer.ALIGNMENT_CENTER; row.add_theme_constant_override("separation", 12); row.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(row)
	for i in VIEWS.size() + 1: button("TOUR" if i == VIEWS.size() else VIEWS[i][0], bar, 118).pressed.connect(pick.bind(i))
	for i in 3: button(men.NAMES[i], row, 150).pressed.connect(meet.bind(i))
	button("STANCE", row, 150).pressed.connect(func(): men.strike(men.stance + 1); meet(men.now))
	who = Label.new(); who.set_anchors_preset(Control.PRESET_TOP_WIDE); who.offset_top = 90; who.offset_bottom = 120; who.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; who.add_theme_font_size_override("font_size", 20); who.add_theme_color_override("font_outline_color", Color("0a0f20")); who.add_theme_constant_override("outline_size", 8); root.add_child(who)
	# the rules of the game are a Rust library; until there is a game, the corner says whether this device runs them
	if ClassDB.class_exists("Rules"): rules = ClassDB.instantiate("Rules")
	var note := Label.new(); note.name = "Note"; note.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT); note.offset_left = -324; note.offset_right = -24; note.offset_top = -44; note.offset_bottom = -14; note.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; note.add_theme_font_size_override("font_size", 18); note.add_theme_color_override("font_outline_color", Color("0a0f20")); note.add_theme_constant_override("outline_size", 6)
	note.text = "RUST RULES: OK" if rules != null and rules.tick() == 1 else "RUST RULES: NOT RUNNING"; root.add_child(note)
	fps = Label.new(); fps.position = Vector2(24, 16); fps.add_theme_font_size_override("font_size", 20); fps.add_theme_color_override("font_color", Color(1, 1, 1, 0.75)); root.add_child(fps)

func button(text: String, into: Control, wide: int) -> Button:
	var t := Button.new(); t.text = text; t.custom_minimum_size = Vector2(wide, 62); t.focus_mode = Control.FOCUS_NONE; t.add_theme_font_size_override("font_size", 22)
	for q in [["normal", Color(0.05, 0.09, 0.2, 0.82), Color("3f74e0")], ["hover", Color(0.05, 0.09, 0.2, 0.82), Color("3f74e0")], ["pressed", Color("1f55c4"), Color.WHITE]]:
		var s := StyleBoxFlat.new(); s.bg_color = q[1]; s.border_color = q[2]; s.border_width_bottom = 4; s.set_corner_radius_all(6); t.add_theme_stylebox_override(q[0], s)
	into.add_child(t); return t

# close to a skater: a finger turns round him, two fingers come nearer
func meet(i: int) -> void:
	if tween: tween.kill()
	men.pick(i); tour = false; round_it = true; who.text = men.NAMES[i].substr(3) + "  ·  " + men.STANCES[men.stance]; fov = 38.0; orbit()

func orbit() -> void:
	var c := Vector3(0, lerpf(1.34, 0.88, clampf((far - 1.2) / 2.2, 0.0, 1.0)), lerpf(0.45, 0.1, clampf((far - 1.2) / 2.2, 0.0, 1.0))); pos = c + Vector3(sin(az) * cos(up), sin(up), cos(az) * cos(up)) * far; var d := (c - pos).normalized(); yaw = atan2(-d.x, -d.z); pitch = asin(d.y)

func pick(i: int) -> void:
	round_it = false; who.text = ""
	if i < VIEWS.size(): go(i); return
	if tween: tween.kill()
	tour = true; clock = 0.0

func go(i: int, now := false) -> void:
	tour = false; var v: Array = VIEWS[i]; var d: Vector3 = (v[2] - v[1]).normalized(); var y := atan2(-d.x, -d.z); var p := asin(d.y); y = yaw + wrapf(y - yaw, -PI, PI)
	if tween: tween.kill()
	if now: pos = v[1]; yaw = y; pitch = p; fov = v[3]; return
	tween = create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	for q in [["pos", v[1]], ["yaw", y], ["pitch", p], ["fov", v[3]]]: tween.tween_property(self, q[0], q[1], 1.6)

# the tour: a slow round over the ice, down to it and up again
func ride(t: float) -> void:
	var a := t * 0.16 + PI / 2; var h := 7.5 + 5.5 * cos(t * 0.21); var r := 0.62 + 0.24 * cos(t * 0.21)
	pos = Vector3(cos(a) * 30.0 * r, h, sin(a) * 25.0 * r); var to := Vector3(-cos(a) * 9.0, 2.6, -sin(a) * 6.0); var d := (to - pos).normalized(); yaw = atan2(-d.x, -d.z); pitch = asin(d.y); fov = 62.0

func _process(dt: float) -> void:
	if tour: clock += dt; ride(clock)
	cam.position = pos; cam.rotation = Vector3(pitch, yaw, 0); cam.fov = fov; fps.text = "%d fps" % Engine.get_frames_per_second()

func _unhandled_input(e: InputEvent) -> void:
	if e.device == InputEvent.DEVICE_ID_EMULATION: return
	if e is InputEventScreenTouch:
		if e.pressed: fingers[e.index] = e.position
		else: fingers.erase(e.index)
	elif e is InputEventScreenDrag and fingers.has(e.index):
		tour = false
		if tween: tween.kill()
		if fingers.size() == 1: turn(e.relative)
		elif fingers.size() == 2:
			var o: Vector2; for k in fingers: if k != e.index: o = fingers[k]
			var z: float = (e.position - o).length() - (fingers[e.index] - o).length(); walk(z * 0.03, e.relative * 0.008)
		fingers[e.index] = e.position
	elif e is InputEventMouseMotion and e.button_mask & 1: tour = false; turn(e.relative)
	elif e is InputEventMouseButton and e.pressed and e.button_index in [4, 5]: tour = false; walk(1.0 if e.button_index == 4 else -1.0, Vector2.ZERO)

func turn(r: Vector2) -> void:
	if round_it: az -= r.x * 0.007; up = clampf(up + r.y * 0.004, -0.05, 1.2); orbit(); return
	yaw += r.x * 0.0028; pitch = clampf(pitch + r.y * 0.0028, -1.4, 1.4)
func walk(z: float, side: Vector2) -> void:
	if round_it: far = clampf(far - z * 0.25, 1.1, 9.0); orbit(); return
	var b := Basis.from_euler(Vector3(pitch, yaw, 0)); pos += -b.z * z - b.x * side.x + b.y * side.y
	pos = Vector3(clampf(pos.x, -52, 52), clampf(pos.y, 0.4, 23.0), clampf(pos.z, -35, 35))
