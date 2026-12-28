extends Node3D
# The skaters as they are drawn: one mesh each, bent by the Rust side, once more upside down for the ice, and a shadow.
const KIND := ["jersey", "jersey2", "red", "navy", "pants", "sock", "helmet", "helmet2", "dark", "skin", "lip", "eye", "iris", "brow", "glove", "glove2", "palm", "boot", "boot2", "lace", "holder", "steel", "shaft", "shaft2", "tape", "tape2", "visor", "number", "crest", "pad", "pad2", "cage"]
const BLUE := {"jersey": "1c4fb8", "jersey2": "f2f5fa", "red": "d4213a", "navy": "14214a", "pants": "182650", "sock": "1c4fb8", "helmet": "1c4fb8", "helmet2": "173f96", "dark": "10131c", "skin": "d9a07c", "lip": "a85c4c", "eye": "f4f4f0", "iris": "1b2430", "brow": "3c2418", "glove": "1c4fb8", "glove2": "f2f5fa", "palm": "b9a68a", "boot": "14171f", "boot2": "2b303c", "lace": "e9edf2", "holder": "f1f4f8", "steel": "b9c4cf", "shaft": "20242e", "shaft2": "d4213a", "tape": "eceff2", "tape2": "15171c", "visor": "e88a18", "number": "ffffff", "crest": "ffffff", "pad": "eef1f5", "pad2": "1c4fb8", "cage": "c3ccd6"}
const RED := {"jersey": "c21f30", "red": "151a2a", "navy": "8f1423", "pants": "1a1d28", "sock": "c21f30", "helmet": "d2283a", "helmet2": "a81a2a", "glove": "1c202c", "shaft": "c9ccd2", "shaft2": "151a2a", "visor": "9fb6c8", "pad2": "c21f30"}
const GLOSS := {"helmet": 0.9, "helmet2": 0.9, "dark": 0.35, "visor": 1.6, "steel": 1.0, "holder": 0.6, "boot": 0.55, "boot2": 0.6, "skin": 0.16, "eye": 0.8, "iris": 0.9, "shaft": 0.5, "shaft2": 0.5, "jersey": 0.0, "glove": 0.12, "pants": 0.05, "number": 0.03, "pad": 0.1, "pad2": 0.1, "cage": 0.9}
const SKINS := ["d9a07c", "b97a5a", "8a5638", "e2b08e"]
var rules: Object
var men := []
var fine := []
var keep := []
# which number out of the sheet: by role, goalkeeper, left and right defender, left wing, centre, right wing
const NUMBERS := [[[3, 4, 7, 1, 0, 2], [15, 8, 11, 6, 5, 13]], [[3, 16, 17, 18, 19, 20], [15, 21, 22, 23, 24, 25]]] # the first line, the second
const SHIRTS := [17, 9, 24, 31, 4, 88, 12, 77, 5, 16, 27, 44, 66, 71, 3, 20, 6, 26, 14, 19, 91, 22, 55, 10, 18, 13, 28, 37, 21, 29, 47, 33]
func cell(team: int, role: int, l: int) -> int: return NUMBERS[l][team][role]
var shade: Shader

func row(f: FileAccess, type: int, n: int, size: int) -> Variant:
	var b := PackedByteArray(); b.resize(8); b.encode_u32(0, type); b.encode_u32(4, n); b.append_array(f.get_buffer(n * size)); return bytes_to_var(b)

func meshes(name: String) -> Array:
	var list := []; var f := FileAccess.open("res://" + name, FileAccess.READ)
	for k in f.get_32():
		var n := f.get_32(); var q := f.get_32(); var a := []; a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = row(f, TYPE_PACKED_VECTOR3_ARRAY, n, 12); a[Mesh.ARRAY_NORMAL] = row(f, TYPE_PACKED_VECTOR3_ARRAY, n, 12); a[Mesh.ARRAY_TEX_UV] = row(f, TYPE_PACKED_VECTOR2_ARRAY, n, 8); a[Mesh.ARRAY_COLOR] = row(f, TYPE_PACKED_COLOR_ARRAY, n, 16); a[Mesh.ARRAY_BONES] = f.get_buffer(n * 16).to_int32_array(); a[Mesh.ARRAY_WEIGHTS] = f.get_buffer(n * 16).to_float32_array(); a[Mesh.ARRAY_INDEX] = f.get_buffer(q * 4).to_int32_array()
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); m.custom_aabb = AABB(Vector3(-2.2, -0.2, -2.2), Vector3(4.4, 3.4, 4.4)); list.append(m)
	return list

func dress(team: int, number: int, below: bool) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://man.gdshader"); var c := PackedColorArray(); var g := PackedFloat32Array()
	for k in 32:
		var n: String = KIND[k] if k < KIND.size() else "dark"; var h: String = RED[n] if team == 1 and RED.has(n) else BLUE[n]
		if n == "skin": h = SKINS[number % 4]
		c.append(Color(h)); g.append(GLOSS.get(n, 0.0))
	m.set_shader_parameter("kit", c); m.set_shader_parameter("gloss", g); m.set_shader_parameter("numbers", load("res://numbers.png")); m.set_shader_parameter("crests", load("res://crests.png")); m.set_shader_parameter("crest", float(team)); m.set_shader_parameter("shirt", Vector2(number % 4, number / 4)); m.set_shader_parameter("below", below)
	if below: m.render_priority = -3
	return m

func fill(r: Object) -> void:
	rules = r
	if fine.is_empty(): fine = meshes("skater.bin"); keep = meshes("keeper.bin")
	for m in men: m.node.queue_free(); RenderingServer.free_rid(m.bones)
	men = []
	for i in rules.count():
		var t: int = rules.team(i); var node := Node3D.new(); add_child(node); var s := RenderingServer.skeleton_create(); RenderingServer.skeleton_allocate_data(s, rules.bones()); var man := {"node": node, "bones": s, "level": -1, "line": 0, "set": keep if rules.role(i) == 0 else fine}
		for below in [false, true]:
			var o := MeshInstance3D.new(); o.material_override = dress(t, cell(t, rules.role(i), 0), below); o.mesh = man.set[2 if below else 1]; node.add_child(o)
			if below: o.scale = Vector3(1, -1, 1)
			RenderingServer.instance_attach_skeleton(o.get_instance(), s); man["low" if below else "body"] = o
		var sh := MeshInstance3D.new(); sh.mesh = PlaneMesh.new(); sh.mesh.size = Vector2(6.4, 6.4); sh.position.y = 0.006; var q := ShaderMaterial.new(); q.shader = load("res://shade.gdshader"); q.render_priority = 1; sh.material_override = q; node.add_child(sh); man["shadow"] = q; men.append(man)

# the rest of both teams, on their benches
var bench := []
func sit() -> void:
	rules.sit(); for m in bench: m.node.queue_free(); RenderingServer.free_rid(m.bones)
	bench = []; for i in 10:
		var node := Node3D.new(); add_child(node); node.transform = rules.bench_place(i); var s := RenderingServer.skeleton_create(); RenderingServer.skeleton_allocate_data(s, rules.bones()); var o := MeshInstance3D.new(); o.material_override = dress(i / 5, 26 + i % 6 if i < 5 else 9 + (i % 5) * 2 % 6, false); node.add_child(o); bench.append({"node": node, "bones": s, "body": o, "level": -1})
	rules.bench_run(0.1, 0.0, 0.0); for i in 10: rules.bench_bend(i, bench[i].bones)
func show_bench(cam: Camera3D, dt: float, up: Vector3) -> void:
	var seen := false; for m in bench: seen = seen or cam.is_position_in_frustum(m.node.position + Vector3(0, 0.9, 0))
	if not seen: return
	rules.bench_run(dt, up.x, up.y); for i in bench.size():
		var m: Dictionary = bench[i]; var far: float = (m.node.position - cam.position).length(); var l := 0 if far < 5.5 else (1 if far < 9.0 else 2); rules.bench_bend(i, m.bones)
		if l != m.level: m.level = l; m.body.mesh = fine[l]; RenderingServer.instance_attach_skeleton(m.body.get_instance(), m.bones)

func show_men(eye: Vector3) -> void:
	for i in men.size():
		var m: Dictionary = men[i]; m.node.transform = rules.place(i); rules.bend(i, m.bones); m.shadow.set_shader_parameter("at", rules.marks(i))
		var far: float = (m.node.position - eye).length(); var l := 0 if far < 5.5 else (1 if far < 26.0 else 2)
		if rules.line(i) != m.line: # another man has come over the boards
			m.line = rules.line(i); var t: int = rules.team(i); var n := cell(t, rules.role(i), m.line); for o in [m.low, m.body]: o.material_override = dress(t, n, o == m.low)
		if l != m.level: m.level = l; m.body.mesh = m.set[l]; RenderingServer.instance_attach_skeleton(m.body.get_instance(), m.bones)
