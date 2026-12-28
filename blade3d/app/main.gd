extends Node3D
# The arena, and a way to walk about in it. Everything stands where arena.py put it; one unit is one metre.

const SEAT := {"seatA": Color("1f55c4"), "seatB": Color("1b4bb0"), "seatC": Color("d0273c")}
# colours and what is special about each material of the model
const PAINT := {
	"board": ["f3f6fa", 0.0, 0.25], "kick": ["f5c21a", 0.0, 0.2], "cap": ["1c50b4", 0.0, 0.3], "capred": ["d02238", 0.0, 0.3], "seam": ["9aa8bc"], "boardback": ["b8c2d0"], "latch": ["5a6474"],
	"post": ["aeb8c6"], "concrete": ["747c8c"], "riser": ["4c5464"], "stair": ["99a2b2"], "nose": ["f0c83c"], "rail": ["c4ccd8"], "rubber": ["343e54"], "wall": ["1e2c54"], "wall2": ["2c3e72"],
	"dark": ["0c1020"], "roof": ["141a2c"], "truss": ["59647c"], "duct": ["8d98aa"], "bench": ["a86e3a"], "benchleg": ["3a4458"], "table": ["e8ecf2"], "pipe": ["d81e34", 0.0, 0.3], "pad": ["f4f6fa"],
	"suite": ["ffc27c", 0.9], "frame": ["10162a"], "lamp": ["f4f8ff", 3.0], "portal": ["f0bc84", 0.75], "tube": ["ffe8c8", 2.0], "exit": ["30e080", 1.6], "screen": ["ffffff", 1.5], "ribbon": ["ffffff", 1.3], "silver": ["c6ced8", 0.0, 1.3], "gold": ["e0a92c", 0.0, 1.0], "wood": ["2a1a14", 0.0, 0.4], "shell": ["161c2e", 0.0, 0.2],
	"flagr": ["c4203a"], "flagb": ["1e4cae"], "flagw": ["eef2f8"], "seatA": ["1f55c4"], "seatB": ["1b4bb0"], "seatC": ["d0273c"], "seatleg": ["2a3142"]}
const VIEWS := [["TV", Vector3(0, 15.5, 31), Vector3(0, 1.0, -2.5), 46.0], ["ICE", Vector3(-23.5, 1.6, 8.5), Vector3(3, 3.4, -4), 62.0], ["GOAL", Vector3(-21.5, 1.7, 4.8), Vector3(-28.0, 0.7, -0.4), 48.0],
	["BENCH", Vector3(-9, 3.2, -2.5), Vector3(4, 1.6, -16), 58.0], ["SEAT", Vector3(21, 8.4, -24), Vector3(-6, 1, 4), 64.0], ["HIGH", Vector3(-37, 14.6, 24.5), Vector3(6, 2.5, -3), 62.0]]
var cam: Camera3D
var mats := {}
var more := {}
var target := Vector3.ZERO
var yaw := 0.0
var pitch := 0.0
var pos := Vector3.ZERO
var fov := 50.0
var tween: Tween
var tour := true
var clock := 0.0
var fingers := {}
var play: Node3D
var tune: Node
var looking := false
var wall := SubViewport.new() # the picture on the big screen
var paper: Control
var told := ""
# the big screen shows the match: painted again when something has changed
func tell(r: Object, hud: Control) -> void:
	var goal: bool = hud.show_ > 0.0 and hud.banner in ["GOAL!", "HAT TRICK!"]; var t: float = r.clock(); var s := "%d %d %d %d %s" % [r.score(0), r.score(1), int(ceilf(t)), r.period(), str(int(hud.clock * 6.0)) if goal else ""]
	if s == told: return
	told = s; paper.r = r; paper.hud = hud; paper.goal = goal; paper.queue_redraw(); wall.render_target_update_mode = SubViewport.UPDATE_ONCE
var broken := 0.0 # how long a pane stays out
func crack(p: Vector3) -> void: broken = 9.0; for m in mats.values(): if m.shader.resource_path.ends_with("glass.gdshader"): m.set_shader_parameter("hole", Vector3(p.x, p.y, p.z))

var above: SubViewport # everybody pressed flat on the ice: the shadows
var b0: Node3D
var throw := []
var clear_: ShaderMaterial
func cast(o: GeometryInstance3D, other: bool) -> void:
	if throw.is_empty(): for q in [false, true]: var m := shader("cast"); m.set_shader_parameter("other", q); throw.append(m)
	o.layers = 1 << 19
	if o is MeshInstance3D and o.has_meta("only"): o.set_surface_override_material(o.get_meta("only"), throw[1 if other else 0])
	else: o.material_override = throw[1 if other else 0]
func hide_all_but(o: MeshInstance3D, name_: String) -> void:
	if clear_ == null: clear_ = ShaderMaterial.new(); clear_.shader = Shader.new(); clear_.shader.code = "shader_type spatial; render_mode unshaded; void vertex(){ VERTEX = vec3(0.0); }"
	for i in o.mesh.get_surface_count():
		if o.mesh.surface_get_material(i).resource_name == name_: o.set_meta("only", i)
		else: o.set_surface_override_material(i, clear_)
# everything that shines, or the plain picture for a slow tablet
func shine(on: bool) -> void:
	RenderingServer.global_shader_parameter_set("lamps", 1.0 if on else 0.0); material("ice").set_shader_parameter("casts", on); material("ice").set_shader_parameter("cast", above.get_texture()); above.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED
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
		"ice": m = shader("ice"); m.set_shader_parameter("tex", load("res://ice.png")); m.set_shader_parameter("frost", load("res://frost.png")); m.render_priority = -1
		_:
			var p: Array = PAINT.get(n, more.get(n, ["ff00ff"])); m = shader("solid"); m.set_shader_parameter("col", Color(p[0]))
			if p.size() > 1: m.set_shader_parameter("glow", p[1])
			if p.size() > 2: m.set_shader_parameter("gloss", p[2])
			if n in ["screen", "ribbon"]: m.set_shader_parameter("pic", true); m.set_shader_parameter("tex", load("res://ribbon.png") if n == "ribbon" else wall.get_texture())
	if below: m.set_shader_parameter("below", true); m.render_priority = -3
	mats[key] = m; return m

func dress(node: Node, below: bool) -> void:
	for c in node.get_children(): dress(c, below)
	if node is MeshInstance3D:
		if below and String(node.name) in ["Ice", "Walk", "SafetyNet", "Benches"]: node.visible = false; return
		if below or String(node.name).begins_with("Glass") or node.name == "SafetyNet": node.layers = 2 # not in the picture of the distances
		for i in node.mesh.get_surface_count():
			node.set_surface_override_material(i, material(node.mesh.surface_get_material(i).resource_name, below))

func seats(taken: PackedByteArray) -> void:
	for c in get_children(): if c.has_meta("seat"): c.queue_free()
	var f := FileAccess.open("res://seats.bin", FileAccess.READ); var n := f.get_32(); var kinds := [[], [], []]
	for i in n:
		var v := []; for k in 7: v.append(f.get_float())
		var step := f.get_8(); var row := f.get_8(); f.get_8(); f.get_8()
		if taken[i] == 0: kinds[2 if (row == 0 or row == (13 if step == 0 else 11)) else step].append(v)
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
				o.set_meta("seat", true); o.layers = 2; add_child(o)

func _ready() -> void:
	var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; e.environment.background_color = Color("0a0f20"); e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.environment.ambient_light_color = Color(0.72, 0.8, 0.95); e.environment.ambient_light_energy = 0.62; add_child(e)
	wall.size = Vector2i(768, 432); wall.render_target_update_mode = SubViewport.UPDATE_ONCE; wall.disable_3d = true; add_child(wall); paper = Control.new(); paper.set_script(load("res://screen.gd")); paper.size = Vector2(768, 432); wall.add_child(paper)
	var a: Node3D = load("res://arena.glb").instantiate(); add_child(a); dress(a, false)
	var b: Node3D = load("res://arena.glb").instantiate(); b.scale = Vector3(1, -1, 1); b.position.y = -0.004; add_child(b); dress(b, true)
	for k in [a, b]: k.find_child("BigScreen").position.y += 3.0 # the camera of the game flies under it
	above = SubViewport.new(); above.size = Vector2i(2048, 870); above.render_target_update_mode = SubViewport.UPDATE_ALWAYS; above.positional_shadow_atlas_size = 0; add_child(above); var c := Camera3D.new(); c.projection = Camera3D.PROJECTION_ORTHOGONAL; c.keep_aspect = Camera3D.KEEP_WIDTH; c.size = 60.96; c.near = 0.5; c.far = 80.0; c.position = Vector3(0, 60, 0); c.rotation.x = -PI / 2; c.cull_mask = 1 << 19; c.environment = Environment.new(); c.environment.background_mode = Environment.BG_COLOR; c.environment.background_color = Color.BLACK; above.add_child(c); c.make_current()
	for g in ["GoalLeft", "GoalRight"]: for i in 2: var o: MeshInstance3D = a.find_child(g).duplicate(); a.find_child(g).get_parent().add_child(o); o.name = g + "Cast%d" % i; hide_all_but(o, "pipe"); cast(o, i == 1)
	b0 = b; cam = Camera3D.new(); cam.cull_mask = ~(1 << 19 | 1 << 17) & 0xFFFFF; cam.near = 0.1; cam.far = 220.0; add_child(cam); go(0, true); tune = Node.new(); tune.set_script(load("res://tune.gd")); add_child(tune); tune.start(self); play = Node3D.new(); play.set_script(load("res://play.gd")); play.name = "Play"; add_child(play)

func pick(i: int) -> void:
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
	if broken > 0.0:
		broken -= dt; if broken <= 0.0: for m in mats.values(): if m.shader.resource_path.ends_with("glass.gdshader"): m.set_shader_parameter("hole", Vector3(0, -99, 0))
	if not looking: return
	if tour: clock += dt; ride(clock)
	cam.position = pos; cam.rotation = Vector3(pitch, yaw, 0); cam.fov = fov; tune.follow(cam, play.r.puck().origin if play.r else Vector3.ZERO, dt)

func _unhandled_input(e: InputEvent) -> void:
	if not looking or e.device == InputEvent.DEVICE_ID_EMULATION: return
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
	yaw += r.x * 0.0028; pitch = clampf(pitch + r.y * 0.0028, -1.4, 1.4)
func walk(z: float, side: Vector2) -> void:
	var b := Basis.from_euler(Vector3(pitch, yaw, 0)); pos += -b.z * z - b.x * side.x + b.y * side.y
	pos = Vector3(clampf(pos.x, -52, 52), clampf(pos.y, 0.4, 23.0), clampf(pos.z, -35, 35))
