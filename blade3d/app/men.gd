extends Node3D
# The skaters as they are drawn: one mesh each, bent by the Rust side, once more upside down for the ice, and a shadow.
const KIND := ["jersey", "jersey2", "red", "navy", "pants", "sock", "helmet", "helmet2", "dark", "skin", "lip", "eye", "iris", "brow", "glove", "glove2", "palm", "boot", "boot2", "lace", "holder", "steel", "shaft", "shaft2", "tape", "tape2", "visor", "number", "crest", "pad", "pad2", "cage", "inner", "felt", "web", "name", "arm", "tape3", "trim", "guard"]
const BLUE := {"jersey": "1c4fb8", "jersey2": "f2f5fa", "red": "d4213a", "navy": "14214a", "pants": "182650", "sock": "1c4fb8", "helmet": "1c4fb8", "helmet2": "173f96", "dark": "10131c", "skin": "d9a07c", "lip": "a85c4c", "eye": "f4f4f0", "iris": "1b2430", "brow": "3c2418", "glove": "1c4fb8", "glove2": "4a2f1e", "palm": "7d6a52", "boot": "14171f", "boot2": "2b303c", "lace": "e9edf2", "holder": "f1f4f8", "steel": "b9c4cf", "shaft": "20242e", "shaft2": "d4213a", "tape": "eceff2", "tape2": "15171c", "visor": "e88a18", "number": "ffffff", "crest": "ffffff", "pad": "eef1f5", "pad2": "1c4fb8", "cage": "c3ccd6", "inner": "262b36", "felt": "c9ced6", "web": "e4dccb", "name": "f2f5fa", "arm": "1c4fb8", "tape3": "f2f5fa", "trim": "c9d3e2", "guard": "20242e"}
const RED := {"jersey": "c21f30", "red": "151a2a", "navy": "8f1423", "pants": "1a1d28", "sock": "c21f30", "helmet": "d2283a", "helmet2": "a81a2a", "glove": "1c202c", "shaft": "c9ccd2", "shaft2": "151a2a", "visor": "9fb6c8", "pad2": "c21f30"}
const REF := {"jersey": "16181d", "jersey2": "f2f5fa", "red": "e8431c", "navy": "16181d", "pants": "17191f", "sock": "17191f", "helmet": "16181d", "helmet2": "16181d", "dark": "0c0d10", "boot": "14161b", "boot2": "14161b", "lace": "d8dce2"}
const GLOSS := {"helmet": 0.9, "helmet2": 0.9, "dark": 0.35, "visor": 1.6, "steel": 1.0, "holder": 0.6, "boot": 0.55, "boot2": 0.6, "skin": 0.16, "eye": 0.8, "iris": 0.9, "shaft": 0.5, "shaft2": 0.5, "jersey": 0.0, "glove": 0.12, "pants": 0.05, "number": 0.03, "pad": 0.1, "pad2": 0.1, "cage": 0.9}
const SKINS := ["dba685", "c98f6d", "e6b797", "8a5a3e", "e0ad8b", "b57b58", "e9bfa0", "6b432e"]
const HAIRS := ["3a2417", "6b4526", "1d1512", "241710", "a87c46", "2a1a12", "8a4a26", "15100e"]
# clean-shaven, a few days old, a full beard
const SHAVEN := [0.0, 0.9, 0.0, 0.28, 0.0, 0.92, 0.25, 0.0, 0.85, 0.0, 0.30]
var rules: Object
var men := []
var three := FileAccess.file_exists("res://player_a.bin") # without them everybody is the one figure of skater.bin
var goalie := FileAccess.file_exists("res://player_g.bin") # likewise the goalkeeper, else keeper.bin
var judge := FileAccess.file_exists("res://player_r.bin") # and the referee, else referee.bin
var fine := [] # the three builds of players: the all-round one, the quick lean one, the big one; each in three finenesses
var keep := []
var third := []
var official := {}
# which number out of the sheet: by role, goalkeeper, left and right defender, left wing, centre, right wing
const NUMBERS := [[[3, 4, 7, 1, 0, 2], [15, 8, 11, 6, 5, 13]], [[3, 16, 17, 18, 19, 20], [15, 21, 22, 23, 24, 25]]] # the first line, the second
const SHIRTS := [17, 9, 24, 31, 4, 88, 12, 77, 5, 16, 27, 44, 66, 71, 3, 20, 6, 26, 14, 19, 91, 22, 55, 10, 18, 13, 28, 37, 21, 29, 47, 33]
var known := {}
# a player: name, from, cm, kg, L or R, age, all in all, then QUALITY=0..6
func card(team: int, role: int, l: int) -> PackedStringArray:
	var k := team * 100 + role * 10 + l; if not known.has(k): known[k] = str(rules.player(team, role, l)).split("|")
	return known[k]
func cell(team: int, role: int, l: int) -> int: return NUMBERS[l][team][role]
var shade: Shader

func row(f: FileAccess, type: int, n: int, size: int) -> Variant:
	var b := PackedByteArray(); b.resize(8); b.encode_u32(0, type); b.encode_u32(4, n); b.append_array(f.get_buffer(n * size)); return bytes_to_var(b)

func meshes(name: String) -> Array:
	var list := []; var f := FileAccess.open("res://" + name, FileAccess.READ)
	for k in f.get_32():
		var n := f.get_32(); var two := n >> 30 == 1; n &= 0x3fffffff; var q := f.get_32(); var a := []; a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = row(f, TYPE_PACKED_VECTOR3_ARRAY, n, 12); a[Mesh.ARRAY_NORMAL] = row(f, TYPE_PACKED_VECTOR3_ARRAY, n, 12); a[Mesh.ARRAY_TEX_UV] = row(f, TYPE_PACKED_VECTOR2_ARRAY, n, 8); if two: a[Mesh.ARRAY_TEX_UV2] = row(f, TYPE_PACKED_VECTOR2_ARRAY, n, 8)
		a[Mesh.ARRAY_COLOR] = row(f, TYPE_PACKED_COLOR_ARRAY, n, 16); a[Mesh.ARRAY_BONES] = f.get_buffer(n * 16).to_int32_array(); a[Mesh.ARRAY_WEIGHTS] = f.get_buffer(n * 16).to_float32_array(); a[Mesh.ARRAY_INDEX] = f.get_buffer(q * 4).to_int32_array()
		mark(a); if bends(name): bendable(a)
		var box := AABB(Vector3(-2.2, -0.2, -2.2), Vector3(4.4, 3.4, 4.4)); var clear_ := PackedInt32Array(); var rest := PackedInt32Array(); var c: PackedColorArray = a[Mesh.ARRAY_COLOR]; var t: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		for i in range(0, t.size(), 3): (clear_ if int(c[t[i]].r * 48.0 + 0.5) == VISOR else rest).append_array(t.slice(i, i + 3))
		a[Mesh.ARRAY_INDEX] = rest; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); m.custom_aabb = box; list.append(m)
		if not clear_.is_empty(): glass[m] = part_of(a, clear_); glass[m].custom_aabb = box
	return list

# the shaft below the lower hand hangs on two more bones, so that it can bend like a bow. A goalkeeper's does not
func bends(name: String) -> bool: return name in ["skater.bin", "player_a.bin", "player_b.bin", "player_c.bin"]
func bendable(a: Array) -> void:
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var b: PackedInt32Array = a[Mesh.ARRAY_BONES]; var w: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
	for i in v.size():
		if b[i * 4] != 17: continue
		var d := -v[i].y; var one := smoothstep(0.40, 0.84, d); var two := smoothstep(0.78, 1.22, d)
		for k in 4: b[i * 4 + k] = 17 + mini(k, 2); w[i * 4 + k] = [1.0 - one, one - one * two, one * two, 0.0][k]
		# the first bone of a corner still says that it belongs to the stick
	a[Mesh.ARRAY_BONES] = b; a[Mesh.ARRAY_WEIGHTS] = w

const VISOR := 26
var glass := {} # what is clear of a figure's mesh, as a mesh of its own
func part_of(a: Array, t: PackedInt32Array) -> ArrayMesh:
	var new := {}; var i2 := PackedInt32Array(); var v := PackedVector3Array(); var n := PackedVector3Array(); var b := PackedInt32Array(); var w := PackedFloat32Array()
	for i in t:
		if not new.has(i): new[i] = v.size(); v.append(a[Mesh.ARRAY_VERTEX][i]); n.append(a[Mesh.ARRAY_NORMAL][i]); b.append_array(a[Mesh.ARRAY_BONES].slice(i * 4, i * 4 + 4)); w.append_array(a[Mesh.ARRAY_WEIGHTS].slice(i * 4, i * 4 + 4))
		i2.append(new[i])
	var o := []; o.resize(Mesh.ARRAY_MAX); o[Mesh.ARRAY_VERTEX] = v; o[Mesh.ARRAY_NORMAL] = n; o[Mesh.ARRAY_BONES] = b; o[Mesh.ARRAY_WEIGHTS] = w; o[Mesh.ARRAY_INDEX] = i2; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, o); return m
var pane_: ShaderMaterial
func pane(node: Node3D) -> MeshInstance3D:
	if pane_ == null: pane_ = ShaderMaterial.new(); pane_.shader = load("res://visor.gdshader"); pane_.render_priority = 1
	var o := MeshInstance3D.new(); o.material_override = pane_; node.add_child(o); return o
func put_pane(o: MeshInstance3D, of: Mesh, bones: RID) -> void:
	o.visible = glass.has(of)
	if o.visible: o.mesh = glass[of]; RenderingServer.instance_attach_skeleton(o.get_instance(), bones)
# his name on his back: the last word of it
const ABC := "ABCDEFGHIJKLMNOPQRSTUVWXYZ-'."
func tag(m: ShaderMaterial, team: int, role: int, l: int) -> void:
	var n: String = card(team, role, l)[0].to_upper().get_slice(" ", card(team, role, l)[0].get_slice_count(" ") - 1); var q := PackedInt32Array(); q.resize(12)
	for i in mini(n.length(), 12): q[i] = maxi(ABC.find(n[i]), 0)
	m.set_shader_parameter("line", q); m.set_shader_parameter("letters", float(mini(n.length(), 12)))

# how high a corner is on the standing figure, and whether it belongs to the left arm (0.22) or hand (0.32), the right arm (0.45) or hand (0.57)
func mark(a: Array) -> void:
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var b: PackedInt32Array = a[Mesh.ARRAY_BONES]; var c: PackedColorArray = a[Mesh.ARRAY_COLOR]
	for i in v.size(): var k := b[i * 4]; c[i] = Color(c[i].r, c[i].g, clampf(v[i].y * 0.5, 0.0, 1.0), 0.32 if k == 7 else (0.57 if k == 10 else (0.22 if k == 5 or k == 6 else (0.45 if k == 8 or k == 9 else 0.0))))
	if a[Mesh.ARRAY_TEX_UV2] != null: # a player with pictures: the whole glove goes with the hand, and nothing else
		for i in v.size():
			var k := int(c[i].r * 48.0 + 0.5); var s := 0.0 if v[i].x > 0.0 else 0.25
			if k == 14 or k == 3 or k == 9 and absf(v[i].x) > 0.3: c[i].a = 0.32 + s
			elif absf(c[i].a - 0.32) < 0.01: c[i].a = 0.22
			elif absf(c[i].a - 0.57) < 0.01: c[i].a = 0.45
	a[Mesh.ARRAY_COLOR] = c
func dress(team: int, number: int, below: bool, body := -1) -> ShaderMaterial:
	if team == 2: body = 4 if judge else -1
	elif not three: body = -1
	var m := ShaderMaterial.new(); m.shader = load("res://man.gdshader" if body < 0 else "res://player.gdshader")
	if body >= 0:
		for k in [["look", "look"], ["painted", "kit"], ["fold_", "fold"]]: m.set_shader_parameter(k[0], load("res://player_%s_%s.png" % ["abcgr"[body], k[1]]))
	var c := PackedColorArray(); var g := PackedFloat32Array()
	for k in 48:
		var n: String = KIND[k] if k < KIND.size() else "dark"; var h: String = REF[n] if team == 2 and REF.has(n) else (RED[n] if team == 1 and RED.has(n) else BLUE[n])
		var face := (number * 5 + team * 3 + number / 8 + (3 if body == 3 and team == 1 else 0)) % 8; var q := Color(h)
		if n == "skin": q = Color(SKINS[face])
		elif n == "brow": q = Color(HAIRS[face])
		elif n == "lip": q = Color(SKINS[face]).lerp(Color("a04438"), 0.42).darkened(0.08)
		elif n == "glove2": q = Color(SKINS[face]).lerp(Color(HAIRS[face]), SHAVEN[(number * 7 + team * 4) % SHAVEN.size()] if team < 2 else 0.0)
		c.append(q); g.append(0.0 if team == 2 and n == "pants" else GLOSS.get(n, 0.0))
	m.set_shader_parameter("kit", c); m.set_shader_parameter("gloss", g); m.set_shader_parameter("numbers", load("res://numbers.png")); m.set_shader_parameter("abc", load("res://abc.png")); m.set_shader_parameter("crests", load("res://crests.png")); m.set_shader_parameter("crest", float(team)); m.set_shader_parameter("shirt", Vector2(number % 4, number / 4)); m.set_shader_parameter("below", below); m.set_shader_parameter("official", team == 2)
	if below: m.render_priority = -3
	return m

# which of the three builds a player has: whoever is heaviest for his height is the big one, the lightest the lean one, so that every line has all of them
var builds := {}
func build(team: int, role: int, l: int) -> int:
	if team < 2 and role == 0 and goalie: return 3
	if team > 1 or role < 1: return -1
	var key := team * 10 + l
	if not builds.has(key):
		var by := []; for k in range(1, 6): var c := card(team, k, l); by.append([float(c[3]) - 90.0 - (float(c[2]) - 186.0) * 0.5 + (4.0 if k < 3 else 0.0), k])
		by.sort(); var o := {}; for k in 5: o[by[k][1]] = [1, 1, 0, 0, 2][k] if (team + l) % 2 == 0 else [1, 0, 0, 2, 2][k]
		builds[key] = o
	return builds[key][role]
# tall and small, light and heavy ones, as it says on his card
func size(team: int, role: int, l: int) -> Vector2:
	if team > 1: return Vector2(1.0, 0.0)
	var c := card(team, role, l); var cm := float(c[2]); return Vector2(clampf(cm / 186.0, 0.955, 1.045), clampf((float(c[3]) - 90.0 - (cm - 186.0) * 0.85) * 0.0011, -0.009, 0.018))
func tall(p: Transform3D, k: float) -> Transform3D: return Transform3D(p.basis.scaled(Vector3(k, k, k)), p.origin)

func hall() -> Node:
	var n := get_parent()
	while not n.has_method("cast"): n = n.get_parent()
	return n
func fill(r: Object) -> void:
	rules = r
	if fine.is_empty():
		if three: fine = [meshes("player_a.bin"), meshes("player_b.bin"), meshes("player_c.bin")]
		else: var old := meshes("skater.bin"); fine = [old, old, old]
		keep = meshes("player_g.bin" if goalie else "keeper.bin"); fine.append(keep); third = meshes("player_r.bin" if judge else "referee.bin")
	for m in men: m.node.queue_free(); RenderingServer.free_rid(m.bones)
	men = []
	if not official.is_empty(): official.node.queue_free(); RenderingServer.free_rid(official.bones); official = {}
	for i in rules.count() + (1 if rules.count() > 9 else 0):
		var t: int = rules.team(i); var node := Node3D.new(); add_child(node); var s := RenderingServer.skeleton_create(); RenderingServer.skeleton_allocate_data(s, rules.bones()); var man := {"node": node, "bones": s, "level": -1, "line": 0, "who": 0, "kind": build(t, rules.role(i), 0)}; man["set"] = keep if rules.role(i) == 0 else (third if t == 2 else fine[man.kind])
		for below in [false, true]:
			var o := MeshInstance3D.new(); o.material_override = dress(t, cell(t, rules.role(i), 0) if t < 2 else 0, below, man.kind); o.mesh = man.set[2 if below else 1]; node.add_child(o)
			if below: o.scale = Vector3(1, -1, 1)
			RenderingServer.instance_attach_skeleton(o.get_instance(), s); man["low" if below else "body"] = o
		man["pane"] = pane(node)
		man["cast"] = []
		for other in [false, true]: var o := MeshInstance3D.new(); o.mesh = dark(man.set); man.cast.append(o); node.add_child(o); hall().cast(o, other); o.extra_cull_margin = 3.0; RenderingServer.instance_attach_skeleton(o.get_instance(), s)
		var sh := MeshInstance3D.new(); sh.mesh = PlaneMesh.new(); sh.mesh.size = Vector2(6.4, 6.4); sh.position.y = 0.006; var q := ShaderMaterial.new(); q.shader = load("res://shade.gdshader"); q.render_priority = 1; sh.material_override = q; node.add_child(sh); man["shadow"] = q
		var z := size(t, rules.role(i), 0); man["tall"] = z.x; for o in [man.body, man.low]:
			o.material_override.set_shader_parameter("bulk", z.y)
			if t < 2: tag(o.material_override, t, rules.role(i), 0)
		if t == 2: official = man
		else: men.append(man)

# the fineness for the usual distance, and the coarse one that only throws shadows, where there are such
func usual(set_: Array) -> int: return 3 if set_.size() > 3 else 1
func dark(set_: Array) -> ArrayMesh: return set_[4] if set_.size() > 4 and set_ != keep else set_[2]
# the same men with the bent blade turned over, for whoever holds it on his right
var other_ := {}
func handed(set_: Array, l: int, right: bool) -> ArrayMesh:
	if not right: return set_[l]
	if not other_.has(set_[l]):
		var a: Array = set_[l].surface_get_arrays(0); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]; var b: PackedInt32Array = a[Mesh.ARRAY_BONES]; var t: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		for i in v.size(): if b[i * 4] >= 17: v[i].x = -v[i].x; n[i].x = -n[i].x
		for i in range(0, t.size(), 3): if b[t[i] * 4] >= 17: var k := t[i + 1]; t[i + 1] = t[i + 2]; t[i + 2] = k
		a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_INDEX] = t; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); m.custom_aabb = set_[l].custom_aabb; other_[set_[l]] = m
	return other_[set_[l]]

# the rest of both teams, on their benches
var bench := []
func sit() -> void:
	rules.sit(); for m in bench: m.node.queue_free(); RenderingServer.free_rid(m.bones)
	bench = []; for i in 10:
		var node := Node3D.new(); add_child(node); node.transform = rules.bench_place(i); var s := RenderingServer.skeleton_create(); RenderingServer.skeleton_allocate_data(s, rules.bones()); var o := MeshInstance3D.new(); o.material_override = dress(i / 5, 26 + i % 6 if i < 5 else 9 + (i % 5) * 2 % 6, false, i % 3); node.add_child(o); bench.append({"node": node, "bones": s, "body": o, "level": -1, "kind": i % 3, "pane": pane(node)})
	rules.bench_run(0.1, 0.0, 0.0); rules.bench_run(0.1, 0.0, 0.0); for i in 10: rules.bench_bend(i, bench[i].bones)
func show_bench(cam: Camera3D, dt: float, up: Vector3) -> void:
	var seen := false; for m in bench: seen = seen or cam.is_position_in_frustum(m.node.position + Vector3(0, 0.9, 0))
	if not seen: return
	rules.bench_run(dt, up.x, up.y); for i in bench.size():
		var w: int = rules.bench_for(i); var n := -1; var in_goal: bool = rules.keeper_sits(i); var role := 0; var l_ := 0
		if w >= 0:
			if not in_goal: role = rules.role(w); l_ = 1 - rules.line(w)
			n = cell(rules.team(w), role, l_)
		if n >= 0 and n != bench[i].get("cell", -1): bench[i].cell = n; bench[i].level = -1; bench[i].right = card(rules.team(w), role, l_)[4] == "R"; bench[i].kind = maxi(build(rules.team(w), role, l_), 0); bench[i].body.material_override = dress(i / 5, n, false, bench[i].kind); var z := size(rules.team(w), role, l_); bench[i].tall = z.x; bench[i].body.material_override.set_shader_parameter("bulk", z.y); tag(bench[i].body.material_override, rules.team(w), role, l_)
		bench[i].node.transform = tall(rules.bench_place(i), bench[i].get("tall", 1.0))
		var m: Dictionary = bench[i]; var far: float = (m.node.position - cam.position).length(); var l := 0 if far < 5.5 else (usual(fine[m.kind]) if far < 9.0 else 2); rules.bench_bend(i, m.bones)
		if l != m.level: m.level = l; m.body.mesh = handed(fine[m.kind], l, m.get("right", false)); put_pane(m.pane, fine[m.kind][l], m.bones); RenderingServer.instance_attach_skeleton(m.body.get_instance(), m.bones)

var cleared := false
var clear := 0.0 # nobody is shown nearer than this to a fight camera
func show_men(eye: Vector3) -> void:
	for i in men.size() + (0 if official.is_empty() else 1):
		var m: Dictionary = men[i] if i < men.size() else official; m.node.transform = tall(rules.place(i), m.tall); rules.bend(i, m.bones); m.shadow.set_shader_parameter("at", rules.marks(i))
		var far: float = (m.node.position - eye).length(); var l := 0 if far < 5.5 else (1 if far < 9.0 else (usual(m.set) if far < 30.0 else 2))
		if clear > 0.0 or cleared: m.node.visible = far > clear
		if i < men.size() and rules.line(i) + (2 if rules.sixth(i) else 0) != m.who: # another man has come over the boards
			m.line = rules.line(i); m.who = m.line + (2 if rules.sixth(i) else 0); m.level = -1; var t: int = rules.team(i); var n := cell(t, rules.role(i), m.line); var z := size(t, rules.role(i), m.line); m.tall = z.x
			m.kind = build(t, rules.role(i), m.line)
			var now: Array = keep if rules.role(i) == 0 else fine[m.kind]
			if m.set != now:
				m.set = now; for o in [m.low] + m.cast: o.mesh = m.set[2] if o == m.low else dark(m.set); RenderingServer.instance_attach_skeleton(o.get_instance(), m.bones)
			for o in [m.low, m.body]: o.material_override = dress(t, n, o == m.low, m.kind); o.material_override.set_shader_parameter("bulk", z.y); tag(o.material_override, t, rules.role(i), m.line)
		if l != m.level: m.level = l; m.body.mesh = handed(m.set, l, rules.right(i)); put_pane(m.pane, m.set[l], m.bones); RenderingServer.instance_attach_skeleton(m.body.get_instance(), m.bones)
	cleared = clear > 0.0
# jerseys move in the wind of their own going, visors catch the lamps; only who is near enough to be seen so
var winds := []
func live(on: bool, dt: float, eye: Vector3) -> void:
	if winds.size() != men.size() + 1: winds = []; for i in men.size() + 1: winds.append([0.0, randf() * 9.0, -1.0])
	if pane_ != null: pane_.set_shader_parameter("glint", 1.0 if on else 0.0)
	for i in men.size() + (0 if official.is_empty() else 1):
		var m: Dictionary = men[i] if i < men.size() else official; var w: Array = winds[i]; var v: float = clampf(rules.velocity(i).length() / 9.5, 0.0, 1.15) if on and (m.node.position - eye).length() < 24.0 else 0.0; w[0] = lerpf(w[0], v, 1.0 - exp(-dt * 6.0)); w[1] = fmod(w[1] + dt * (6.0 + 17.0 * w[0]), TAU * 100.0); var x: float = w[0] if w[0] > 0.04 else 0.0
		if x > 0.0 or w[2] != 0.0: w[2] = x; m.body.material_override.set_shader_parameter("wind", x); m.body.material_override.set_shader_parameter("beat", w[1])
