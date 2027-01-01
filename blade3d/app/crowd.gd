extends Node3D
# The people in the seats, by blocks; the shader makes them sit, look after the puck, jump up, wave and clap.
# crowd4.bin: a young man, a big one, a woman and a child, each in three finenesses; without it everybody is the one figure of crowd.bin
const SHIRTS := ["1c4fb8", "f2f5fa", "14214a", "c21f30", "f2f5fa", "1a1d28", "6b7484", "2f6b52", "a8883a", "8a4a34", "3a4358", "b9c2cf"]
const TRIMS := ["f2f5fa", "1c4fb8", "d4213a", "151a2a", "c21f30", "c21f30", "6b7484", "2f6b52", "a8883a", "8a4a34", "586078", "b9c2cf"]
const SKINS := ["e2b08e", "d9a07c", "b97a5a", "8a5638", "5e3a28"]
const HAIRS := ["2a1a12", "4a2e1c", "7a5230", "c49a58", "151518", "8a8a8c"]
const KINDS := [0.38, 0.60, 0.88] # how many are young men, big men, women; the rest are children
const LEGS := ["23262e", "1c2a4a", "3a4252", "5a5144", "2c4468", "15161a"]
var four := FileAccess.file_exists("res://crowd4.bin")
var skins := []
var skin: ShaderMaterial
var mood := Vector3.ZERO
var want := Vector3.ZERO
var hold := Vector3.ZERO
var now := 0.0
var spots := PackedVector3Array()
var stars: MultiMesh
var lit := []
var FAR := [0.0, 13.0, 27.0, 0.0]
var snaps := 0.0 # flashes in a second

func meshes() -> Array: # by fineness, or by kind and fineness
	var f := FileAccess.open("res://crowd4.bin" if four else "res://crowd.bin", FileAccess.READ); var list := []; var men: GDScript = load("res://men.gd"); var h: Object = men.new()
	for k in f.get_32():
		var n := f.get_32(); var q := f.get_32(); var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = h.row(f, TYPE_PACKED_VECTOR3_ARRAY, n, 12); a[Mesh.ARRAY_NORMAL] = h.row(f, TYPE_PACKED_VECTOR3_ARRAY, n, 12); a[Mesh.ARRAY_TEX_UV] = h.row(f, TYPE_PACKED_VECTOR2_ARRAY, n, 8); a[Mesh.ARRAY_TEX_UV2] = h.row(f, TYPE_PACKED_VECTOR2_ARRAY, n, 8); var how := 0
		for c in 4 if four else 1: a[Mesh.ARRAY_CUSTOM0 + c] = f.get_buffer(n * 16).to_float32_array(); how |= Mesh.ARRAY_CUSTOM_RGBA_FLOAT << (Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT + c * Mesh.ARRAY_FORMAT_CUSTOM_BITS)
		a[Mesh.ARRAY_INDEX] = f.get_buffer(q * 4).to_int32_array()
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, how); m.surface_set_material(0, skins[k % skins.size()]); list.append(m)
	h.free(); return list

func _ready() -> void:
	for l in 3 if four else 1:
		skin = ShaderMaterial.new(); skin.shader = load("res://fan4.gdshader" if four else "res://fan.gdshader"); skins.append(skin)
		for q in [["shirts", SHIRTS], ["trims", TRIMS], ["skins", SKINS], ["hairs", HAIRS], ["seats", ["1f55c4", "1b4bb0", "d0273c"]]] + ([["legs", LEGS]] if four else []): var c := PackedColorArray(); for v in q[1]: c.append(Color(v)); skin.set_shader_parameter(q[0], c)
		if four: skin.set_shader_parameter("look", load("res://fans%d_look.png" % l)); skin.set_shader_parameter("kit", load("res://fans%d_kit.png" % l)); skin.set_shader_parameter("crests", load("res://crests.png"))
	stars = MultiMesh.new(); stars.transform_format = MultiMesh.TRANSFORM_3D; stars.use_colors = true; var quad := QuadMesh.new(); quad.size = Vector2(1.5, 1.5); var m := ShaderMaterial.new(); m.shader = Shader.new()
	m.shader.code = "shader_type spatial; render_mode unshaded, blend_add, depth_draw_never; void vertex(){ MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]); } void fragment(){ vec2 p = abs(UV - 0.5) * 2.0; float r = length(p); float a = smoothstep(0.30, 0.0, r) + 0.9 * smoothstep(1.0, 0.0, r) * smoothstep(0.05, 0.0, min(p.x, p.y)) + 0.22 * smoothstep(0.8, 0.0, r); ALBEDO = vec3(0.92, 0.96, 1.0) * a * COLOR.r; }"
	quad.material = m; stars.mesh = quad; stars.instance_count = 24; for i in 24: stars.set_instance_transform(i, Transform3D(Basis(), Vector3(0, -50, 0))); stars.set_instance_color(i, Color.BLACK); lit.append(0.0)
	var o := MultiMeshInstance3D.new(); o.multimesh = stars; o.custom_aabb = AABB(Vector3(-60, -60, -42), Vector3(120, 90, 84)); o.layers = 2; add_child(o)

# how: 0 a full house, 1 half full, 2 nobody
func fill(how: int) -> PackedByteArray: # which seats are taken
	var taken := PackedByteArray(); taken.resize(20000)
	for c in get_children(): if c.has_meta("block"): c.queue_free()
	spots = PackedVector3Array(); if how == 2: return taken
	var f := FileAccess.open("res://seats.bin", FileAccess.READ); var n := f.get_32(); var dice := RandomNumberGenerator.new(); dice.seed = 94; var sort := RandomNumberGenerator.new(); sort.seed = 21; var blocks := {}; var shapes := meshes(); var empty := 0.07 if how == 0 else 0.52; var gap := 0
	for i in n:
		var v := []; for k in 7: v.append(f.get_float())
		var step := f.get_8(); var row := f.get_8(); f.get_16(); if gap > 0: gap -= 1; continue
		if dice.randf() < empty * 0.6: gap = dice.randi() % 3 if dice.randf() < 0.4 else 0; continue
		# the guests' corner is red, a few of them sit elsewhere; most wear something of their team
		var guest: bool = (v[0] < -14.0 and v[1] < -8.0) != (dice.randf() < 0.07); var own := dice.randf(); var k := 6 + dice.randi() % 6; var side := 2
		if own < 0.74: side = 1 if guest else 0; k = side * 3 + (0 if own < 0.42 else (1 if own < 0.62 else 2))
		elif own < 0.92: side = 1 if guest else 0
		var kind := 0; var s_ := sort.randf(); if four: while kind < 3 and s_ > KINDS[kind]: kind += 1
		var b := Vector3i(floori(v[0] / (11.0 if four else 9.0)), floori(v[1] / (11.0 if four else 9.0)), kind); if not blocks.has(b): blocks[b] = []
		var g: float = v[3] + dice.randf_range(-0.10, 0.10); var big := dice.randf_range(0.93, 1.09)
		blocks[b].append([Transform3D(Basis(Vector3.UP, g).scaled(Vector3.ONE * big), Vector3(v[0], v[2], -v[1])), Color(v[4] / 2.0, v[5] / 2.0, v[6] / 2.0), Color(dice.randf(), k / 12.0, (kind + dice.randf_range(0.01, 0.99)) / 4.0 if four else dice.randf_range(0.0, 0.999), (side + 3 * (2 if (row == 0 or row == (13 if step == 0 else 11)) else step)) / 16.0)]); taken[i] = 1
		if i % 9 == 0: spots.append(Vector3(v[0], v[2] + 1.35, -v[1]))
	for l in 3:
		for b in blocks:
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = shapes[b.z * 3 + l]; mm.instance_count = blocks[b].size(); var i := 0
			for q in blocks[b]: mm.set_instance_transform(i, q[0]); mm.set_instance_color(i, q[1]); mm.set_instance_custom_data(i, q[2]); i += 1
			var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.set_meta("block", true); o.visibility_range_begin = FAR[l]; o.visibility_range_end = FAR[l + 1]; o.extra_cull_margin = 0.8; o.layers = 2; add_child(o)
	return taken

# they get wild: side 0 blue, 1 red, 2 all; how much, how long
func rise(side: int, much: float, sec: float) -> void:
	for k in 3: if side == 2 or k == side or k == 2: var m := much if side == 2 or k == side else much * 0.45; if m >= want[k]: want[k] = m; hold[k] = sec
func _process(dt: float) -> void:
	now += dt; for k in 3:
		hold[k] = maxf(hold[k] - dt, 0.0); if hold[k] == 0.0: want[k] = 0.0
		mood[k] = move_toward(mood[k], want[k], dt * (2.6 if want[k] > mood[k] else 0.45))
	for s in skins: s.set_shader_parameter("now", now); s.set_shader_parameter("mood", mood); if s != skin: s.set_shader_parameter("puck", skin.get_shader_parameter("puck"))
	snaps = maxf(snaps - dt * 3.0, 0.0)
	for i in 24:
		if lit[i] > 0.0: lit[i] -= dt; var k: float = maxf(lit[i], 0.0) / 0.13; stars.set_instance_color(i, Color(k, k, k) if lit[i] > 0.0 else Color.BLACK)
		elif not spots.is_empty() and randf() < (snaps / 24.0 + 0.012) * dt * 1.0: lit[i] = 0.13; stars.set_instance_transform(i, Transform3D(Basis(), spots[randi() % spots.size()]))
