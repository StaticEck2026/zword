extends Node3D
# What of the rink itself moves: the netting, the goals on their pegs, the panes of the glass, and how worn the ice is.
# All of it is worked out in Rust (rules/src/hall.rs); here it only gets into the picture.
var r: Object
var main: Node3D
var goals := [[], []] # everything that shows a goal: above, below the ice, both shadows
var nets := [null, null]
var hits := [] # panes that swing: where, how far, how fast, its own pace
var worn: ImageTexture
var since := 9.0
var glass := [] # its materials
var moved := [false, false]

func start(m: Node3D, rules: Object) -> void:
	main = m; r = rules; var fine := {}
	for k in 2:
		var n: String = ["GoalLeft", "GoalRight"][k]
		for o in main.find_children(n + "*", "MeshInstance3D", true, false): goals[k].append(o)
		var mesh: Mesh = goals[k][0].mesh; var s := -1
		for i in mesh.get_surface_count(): if mesh.surface_get_material(i).resource_name == "net": s = i
		var a: Array = mesh.surface_get_arrays(s); var q: Array = r.net_make(k, a[Mesh.ARRAY_VERTEX], a[Mesh.ARRAY_TEX_UV], a[Mesh.ARRAY_INDEX])
		var b := []; b.resize(Mesh.ARRAY_MAX); b[Mesh.ARRAY_VERTEX] = q[0]; b[Mesh.ARRAY_TEX_UV] = q[1]; b[Mesh.ARRAY_INDEX] = q[2]; var cloth := ArrayMesh.new(); cloth.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b, [], {}, Mesh.ARRAY_FLAG_USE_DYNAMIC_UPDATE); var box := mesh.get_aabb().grow(0.7); cloth.custom_aabb = box; nets[k] = cloth
		# the picture of the model goes, the cloth comes in its place, the same one in the reflection
		for o in goals[k]:
			if o.has_meta("only"): continue
			o.set_surface_override_material(s, main.nothing()); var c := MeshInstance3D.new(); c.mesh = cloth; c.layers = o.layers; c.material_override = main.material("net", main.b0.is_ancestor_of(o)); o.add_child(c)
		for z in [-0.915, 0.915]: peg(Vector3((1.0 if k == 1 else -1.0) * 27.127, 0.0, z))
	for o in main.find_children("Glass", "MeshInstance3D", true, false):
		if fine.is_empty():
			var a: Array = o.mesh.surface_get_arrays(0); var b: Array = o.mesh.surface_get_arrays(1); var q: Array = r.panes(a[Mesh.ARRAY_VERTEX], a[Mesh.ARRAY_NORMAL], a[Mesh.ARRAY_INDEX], b[Mesh.ARRAY_VERTEX], b[Mesh.ARRAY_NORMAL], b[Mesh.ARRAY_INDEX]); var mesh := ArrayMesh.new()
			for i in 2: var w := []; w.resize(Mesh.ARRAY_MAX); w[Mesh.ARRAY_VERTEX] = q[i][0]; w[Mesh.ARRAY_NORMAL] = q[i][1]; w[Mesh.ARRAY_TEX_UV2] = q[i][2]; w[Mesh.ARRAY_INDEX] = q[i][3]; mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, w)
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, o.mesh.surface_get_arrays(2)); for i in 3: mesh.surface_set_material(i, o.mesh.surface_get_material(i))
			mesh.custom_aabb = o.mesh.get_aabb().grow(0.2); fine = {"mesh": mesh, "panes": q[2]}
		if main.b0.is_ancestor_of(o): continue # in the ice nobody sees it bend
		var was := []; for i in 3: was.append(o.get_surface_override_material(i))
		o.mesh = fine.mesh; for i in 3: o.set_surface_override_material(i, was[i]); if i < 2 and not glass.has(was[i]): glass.append(was[i])
	var z: Vector2i = r.wear_size(); worn = ImageTexture.create_from_image(Image.create(z.x, z.y, false, Image.FORMAT_R8)); var ice: ShaderMaterial = main.material("ice"); ice.set_shader_parameter("worn", worn); ice.set_shader_parameter("chewed", load("res://chewed.png"))

# what the goal stood on: seen when it has gone
var pegs := []
func peg(at: Vector3) -> void:
	for low in [false, true]:
		var o := MeshInstance3D.new(); o.mesh = CylinderMesh.new(); o.mesh.top_radius = 0.014; o.mesh.bottom_radius = 0.017; o.mesh.height = 0.055; o.mesh.radial_segments = 8; o.mesh.rings = 1; var m: ShaderMaterial = main.shader("solid"); m.set_shader_parameter("col", Color("b8d22c")); if low: m.set_shader_parameter("below", true); m.render_priority = -3
		o.material_override = m; o.position = at + Vector3(0, -0.0275 if low else 0.0275, 0); o.layers = 2; o.visible = false; add_child(o); pegs.append(o)

# a man against a pane bends it, a puck makes it ring
func hit(at: Vector3, far: float, pace: float) -> void:
	for h in hits: if h[3] == pace and Vector2(h[0].x - at.x, h[0].z - at.z).length() < 0.9: h[2] = maxf(h[2], far * TAU * pace); return
	if hits.size() > 2: hits.pop_front()
	hits.append([at, 0.0, far * TAU * pace, pace])
func swing(dt: float) -> void:
	if hits.is_empty(): return
	for h in hits:
		var w: float = TAU * h[3]; var n := 4; var s := dt / n
		for i in n: h[2] += (-w * w * h[1] - 2.0 * 0.085 * w * h[2]) * s; h[1] += h[2] * s
	hits = hits.filter(func(h: Array) -> bool: return absf(h[1]) > 0.0006 or absf(h[2]) > 0.02)
	for m in glass: for i in 3: var h: Array = hits[i] if i < hits.size() else [Vector3.ZERO, 0.0]; m.set_shader_parameter("bend%d" % i, Vector4(h[0].x, h[0].y, h[0].z, h[1]))

func run(dt: float, cleaning: bool) -> void:
	for k in 2:
		var t: Transform3D = r.goal_at(k); var off: bool = t != Transform3D.IDENTITY
		if off or moved[k]: for o in goals[k]: o.transform = t
		if off != moved[k]: for i in 4: pegs[k * 4 + i].visible = off
		moved[k] = off
		if dt > 0.0: var p: PackedVector3Array = r.net_step(k, dt); if not p.is_empty(): nets[k].surface_update_vertex_region(0, 0, p.to_byte_array())
	swing(dt); since += dt
	if since > 0.7 and not cleaning: since = 0.0; show_ice()
func show_ice() -> void: var z: Vector2i = r.wear_size(); worn.update(Image.create_from_data(z.x, z.y, false, Image.FORMAT_R8, r.wear_map()))
