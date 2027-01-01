extends Node3D
# What a fight needs besides the men: bare fists on their arms, sticks and gloves on the ice, the jersey over somebody's head.
var men: Node3D
var hands: ArrayMesh
var pieces := {} # the stick and both gloves by themselves, right-handed ones too
var fists := {} # man -> [above, below the ice]
var lying := []
var cloth := []
var bared := {}
var worn := {}

func start(m: Node3D) -> void: men = m; hands = men.meshes("fists.bin")[0]
func clear() -> void:
	for k in fists: for o in fists[k]: o.queue_free()
	for o in lying: o.queue_free()
	for o in cloth: o.visible = false
	fists = {}; lying = []; bared = {}; worn = {}

func piece(what: int, right: bool, kind: int) -> ArrayMesh:
	var key := kind * 10 + what * 2 + int(right and what in [1, 8, 16])
	if not pieces.has(key):
		var bone: int = {1: 17, 2: 7, 4: 10, 8: 17, 16: 17}[what]; var a: Array = men.handed(men.fine[kind], 1, right and what in [1, 8, 16]).surface_get_arrays(0); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]; var c: PackedColorArray = a[Mesh.ARRAY_COLOR]; var u: PackedVector2Array = a[Mesh.ARRAY_TEX_UV] if a[Mesh.ARRAY_TEX_UV] != null else PackedVector2Array(); var u2: PackedVector2Array = a[Mesh.ARRAY_TEX_UV2] if a[Mesh.ARRAY_TEX_UV2] != null else PackedVector2Array(); var o2 := PackedVector2Array(); var b: PackedInt32Array = a[Mesh.ARRAY_BONES]; var t: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var at := Vector3.ZERO if what in [1, 8, 16] else Vector3(0.522 * (1 if what == 2 else -1), 1.080, 0.235)
		var o := [PackedVector3Array(), PackedVector3Array(), PackedColorArray(), PackedVector2Array(), PackedInt32Array()]; var seen := {}
		for i in range(0, t.size(), 3):
			var all := true
			for k in 3: var j := t[i + k]; var cls := int(c[j].r * 48.0 + 0.5); all = all and (b[j * 4] >= bone and (what == 1 or (v[j].y > -0.83) == (what == 8)) if what in [1, 8, 16] else cls in [3, 14] and b[j * 4] == bone and (v[j].x > 0.0) == (what == 2))
			if not all: continue
			for k in 3:
				var j := t[i + k]
				if not seen.has(j): seen[j] = o[0].size(); o[0].append(v[j] - at); o[1].append(n[j]); o[2].append(Color(c[j].r, c[j].g, 0.9, 0.0)); o[3].append(u[j] if not u.is_empty() else Vector2.ZERO); o2.append(u2[j] if not u2.is_empty() else Vector2.ZERO)
				o[4].append(seen[j])
		var q := []; q.resize(Mesh.ARRAY_MAX); q[Mesh.ARRAY_VERTEX] = o[0]; q[Mesh.ARRAY_NORMAL] = o[1]; q[Mesh.ARRAY_COLOR] = o[2]; q[Mesh.ARRAY_TEX_UV] = o[3]; q[Mesh.ARRAY_TEX_UV2] = o2; q[Mesh.ARRAY_INDEX] = o[4]; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, q); pieces[key] = m
	return pieces[key]

func skin(i: int, below: bool, kind := -1) -> ShaderMaterial: var r: Object = men.rules; return men.dress(r.team(i), men.cell(r.team(i), r.role(i), r.line(i)), below, kind)
func show_scrap() -> void:
	var r: Object = men.rules
	for i in men.men.size():
		var kit: int = r.kit(i); var h: float = r.hood(i); var m: Dictionary = men.men[i]
		if kit & 6 != 0 and not fists.has(i):
			fists[i] = []
			for low in [false, true]:
				var o := MeshInstance3D.new(); var s := skin(i, low); s.set_shader_parameter("fists", true); o.material_override = s; o.mesh = hands; m.node.add_child(o); if low: o.scale = Vector3(1, -1, 1)
				RenderingServer.instance_attach_skeleton(o.get_instance(), m.bones); fists[i].append(o)
		elif kit == 0 and fists.has(i):
			for o in fists[i]: o.queue_free()
			fists.erase(i)
		# another dress may have been put on meanwhile
		var now := [kit, m.body.material_override.get_instance_id()]
		if kit != 0 or bared.has(i):
			if bared.get(i, []) != now:
				bared[i] = now; for o in [m.body, m.low]: o.material_override.set_shader_parameter("bare", kit & 6)
				if fists.has(i): for o in fists[i]: o.material_override.set_shader_parameter("bare", kit & 6)
				if kit == 0: bared.erase(i)
		var up := clampf(h * 1.4, 0.0, 1.0)
		if up != worn.get(i, 0.0):
			worn[i] = up; for o in [m.body, m.low]: o.material_override.set_shader_parameter("pulled", up)
	over_head(r); on_ice(r)

func over_head(r: Object) -> void:
	var who := -1; for i in men.men.size(): if r.hood(i) > 0.04: who = i
	if who < 0: for o in cloth: o.visible = false
	if who < 0: return
	if cloth.is_empty(): for low in [false, true]: var o := MeshInstance3D.new(); o.mesh = ArrayMesh.new(); o.set_meta("of", -1); add_child(o); cloth.append(o); if low: o.scale = Vector3(1, -1, 1)
	var p: PackedVector3Array = r.cloth(who); var size: Vector2i = r.cloth_size(); var n := size.x * size.y; var a := []; a.resize(Mesh.ARRAY_MAX); var v := PackedVector3Array(); var w := PackedVector3Array(); var c := PackedColorArray(); var t := PackedInt32Array()
	# every ring of cloth has corners of its own, so that the stripes at the hem stay sharp; the inside too, where one looks into it
	for inside in 2: for j in size.x - 1:
		var cls: float = 0.0 if inside == 1 else {size.x - 3: 1.0, size.x - 4: 2.0, size.x - 5: 1.0}.get(j, 0.0); var first := v.size()
		for e in 2: for i in size.y: var q := (j + e) * size.y + i; var o := p[n + q]; v.append(p[q]); w.append(-o if inside == 1 else o); c.append(Color(cls / 48.0, 0.34 if inside == 1 else 0.72 + 0.25 * o.y, 1.0, 0.25))
		for i in size.y:
			var q := first + i; var e := first + (i + 1) % size.y; var u := q + size.y; var x := e + size.y
			t.append_array([q, e, u, e, x, u] if inside == 1 else [q, u, e, e, u, x])
	a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = w; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_INDEX] = t
	var at: Transform3D = r.place(who)
	for k in 2:
		var o: MeshInstance3D = cloth[k]; if o.get_meta("of") != who: o.set_meta("of", who); o.material_override = skin(who, k == 1)
		o.mesh.clear_surfaces(); o.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); o.visible = true; o.transform = at if k == 0 else Transform3D(Basis.from_scale(Vector3(1, -1, 1)), Vector3.ZERO) * at

func on_ice(r: Object) -> void:
	var n: int = r.gear_count()
	if n < lying.size() / 2: for o in lying: o.queue_free()
	if n < lying.size() / 2: lying = []
	for k in range(lying.size() / 2, n):
		var g: Vector2i = r.gear_of(k)
		for low in [false, true]: var o := MeshInstance3D.new(); var kind: int = maxi(men.men[g.x].kind, 0); o.mesh = piece(g.y, r.right(g.x), kind); o.material_override = skin(g.x, low, kind); add_child(o); lying.append(o)
	for k in n: var t: Transform3D = r.gear_at(k); lying[k * 2].transform = t; lying[k * 2 + 1].transform = Transform3D(Basis.from_scale(Vector3(1, -1, 1)), Vector3.ZERO) * t
