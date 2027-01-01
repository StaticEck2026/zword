extends Node3D
# Between the periods: the gate behind the goal swings open, the machine drives its rounds and the ice behind it is wet and
# shining, without a scratch. Cut into a few shots; the numbers of the period can be called up at any time.
const PAINT := {"mblue": ["1c50b4", 0.0, 0.5], "mwhite": ["f2f5fa", 0.0, 0.4], "mred": ["d4213a", 0.0, 0.4], "mdark": ["1b1f2b", 0.0, 0.3], "msilver": ["b9c3cf", 0.0, 1.0], "mback": ["d81e34", 1.2], "mlamp": ["fff4d8", 2.2], "mseat": ["2a2f3c", 0.0, 0.2], "mcloth": ["c9b48a"], "mtyre": ["15171c", 0.0, 0.1], "mbeacon": ["ff9a1c", 1.6]}
const COAT := {"jersey": "1d3a66", "jersey2": "f0d63c", "red": "c21f30", "pants": "2c3344", "helmet": "c21f30", "helmet2": "9c1424", "boot": "2a2019", "boot2": "2a2019", "brow": "b4b2ac", "dark": "10131c", "skin": "e0a482", "jersey0": "1d3a66"}
const SHOTS := [[0.0, 7.0, 5.0], [84.0, 6.0, 5.0], [262.0, 6.0, 5.0], [-1.0, 4.5, 0.0], [422.0, 7.0, 5.0], [614.0, 5.5, 5.0], [-2.0, 8.5, 5.0]] # where on the way, how long, how fast
const WAIT := 2.0
# the machine made of pictures; without its files the plain one drives
var fine := FileAccess.file_exists("res://ice_machine.bin")
var skins := [] # what it is painted with: itself, its mirror image, the driver, his
var seat := Vector3(-1.25, 0.80, 0)
var wheel_r := 0.365
func grid(f: FileAccess, boned: bool) -> ArrayMesh:
	var n := f.get_32(); var q := f.get_32(); var a := []; a.resize(Mesh.ARRAY_MAX); var m: Node = play.men
	a[Mesh.ARRAY_VERTEX] = m.row(f, TYPE_PACKED_VECTOR3_ARRAY, n, 12); a[Mesh.ARRAY_NORMAL] = m.row(f, TYPE_PACKED_VECTOR3_ARRAY, n, 12); a[Mesh.ARRAY_TEX_UV] = m.row(f, TYPE_PACKED_VECTOR2_ARRAY, n, 8)
	var open := f.get_buffer(n * 4).to_float32_array(); var two := PackedVector2Array(); two.resize(n); for i in n: two[i] = Vector2(open[i], 0.0)
	a[Mesh.ARRAY_TEX_UV2] = two
	if boned: a[Mesh.ARRAY_BONES] = f.get_buffer(n * 16).to_int32_array(); a[Mesh.ARRAY_WEIGHTS] = f.get_buffer(n * 16).to_float32_array()
	a[Mesh.ARRAY_INDEX] = f.get_buffer(q * 4).to_int32_array(); var o := ArrayMesh.new(); o.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	if boned: o.custom_aabb = AABB(Vector3(-1.5, -0.5, -1.5), Vector3(3, 3, 3))
	return o
func paint_(look: String, folds: bool, below: bool) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://machine.gdshader"); m.set_shader_parameter("look", load("res://" + look)); m.set_shader_parameter("below", below); m.set_shader_parameter("folds", folds)
	if folds: m.set_shader_parameter("fold_", load("res://ice_machine_fold.png"))
	if below: m.render_priority = -3
	skins.append(m); return m
func put_in(to: Node3D, mesh: Mesh, skin: Material, at_ := Vector3.ZERO, turned := Basis()) -> MeshInstance3D:
	var m := MeshInstance3D.new(); m.mesh = mesh; m.material_override = skin; m.transform = Transform3D(turned, at_); to.add_child(m); return m
func assemble() -> void:
	var f := FileAccess.open("res://ice_machine.bin", FileAccess.READ); var h := f.get_buffer(60).to_float32_array(); wheel_r = h[4]; var hub := Vector3(h[5], h[6], h[7]); seat = Vector3(h[9], h[10], h[11]); level = Basis(Vector3(0, 0, 1), h[8]); var kinds := [[], []]
	for l in 2: for i in 4: kinds[l].append(grid(f, false))
	body = Node3D.new(); low = Node3D.new(); add_child(body); add_child(low)
	for l in 2:
		var q: Node3D = [body, low][l]; var skin := paint_("ice_machine_look.png", true, l == 1); skin.set_shader_parameter("lamp", Vector3(h[12], h[13], h[14])); put_in(q, kinds[l][0], skin); put_in(q, kinds[l][3], skin)
		for x in [0, 2]: for side in [1.0, -1.0]: var w := put_in(q, kinds[l][1], skin, Vector3(h[x], h[x + 1], 0)); w.set_meta("turned", Basis(Vector3.UP, 0.0 if side < 0.0 else PI)); wheels.append(w)
		var s_ := put_in(q, kinds[l][2], skin, hub, level); if l == 0: steer = s_
	bones = RenderingServer.skeleton_create(); RenderingServer.skeleton_allocate_data(bones, play.r.bones()); f = FileAccess.open("res://ice_driver.bin", FileAccess.READ)
	for l in 2: var d := put_in([body, low][l], grid(f, true), paint_("ice_driver_look.png", false, l == 1), seat, Basis(Vector3(0, 0, -1), Vector3.UP, Vector3(1, 0, 0))); RenderingServer.instance_attach_skeleton(d.get_instance(), bones); if l == 0: man = d
var play: Node3D
var main: Node3D
var on := false
var way := PackedVector2Array()
var s := 0.0
var shot := 0
var t := 0.0
var all := 0.0
var body: Node3D
var low: Node3D
var wheels := []
var steer: Node3D
var level: Basis
var man: MeshInstance3D
var bones: RID
var leaves := []
var shade: MeshInstance3D
var wet: Image
var film: ImageTexture
var laid := 0.0
var hum: AudioStreamPlayer
var roll := 0.0
var tune := 3.0
var spin := 0.0
var swept := 0.0

func line(a: Vector2, b: Vector2) -> void: var n := maxi(1, int((b - a).length() / 0.25)); for i in n: way.append(a.lerp(b, float(i) / n))
func arc(c: Vector2, r: float, a0: float, a1: float) -> void: var n := int(absf(a1 - a0) * r / 0.25); for i in n: way.append(c + Vector2.from_angle(lerpf(a0, a1, float(i) / n)) * r)
func ease_(a: Vector2, b: Vector2, dir: float) -> void: var k := (b.x - a.x) * 0.5; var n := int((b - a).length() / 0.24); for i in n: way.append(a.bezier_interpolate(a + Vector2(k, 0), b - Vector2(k, 0), b, float(i) / n))
# in through the gate, once along the boards, then long loops that move on by one width each
func plan() -> void:
	var x := 29.05; var y := 11.55; var r := 7.2; line(Vector2(38, 0), Vector2(25, 0)); ease_(Vector2(25, 0), Vector2(8, y), -1.0); line(Vector2(8, y), Vector2(-x + r, y)); arc(Vector2(-x + r, y - r), r, PI / 2, PI); line(Vector2(-x, y - r), Vector2(-x, -y + r)); arc(Vector2(-x + r, -y + r), r, PI, PI * 1.5); line(Vector2(-x + r, -y), Vector2(x - r, -y)); arc(Vector2(x - r, -y + r), r, -PI / 2, 0); line(Vector2(x, -y + r), Vector2(x, y - r)); arc(Vector2(x - r, y - r), r, 0, PI / 2); line(Vector2(x - r, y), Vector2(14, y)); ease_(Vector2(14, y), Vector2(-4, 9.8), -1.0)
	var a := 9.8; var from := -4.0
	for k in 6:
		line(Vector2(from, a), Vector2(-24.1, a)); arc(Vector2(-24.1, a - 4.95), 4.95, PI / 2, PI * 1.5); var b := a - 9.9
		if k == 5: line(Vector2(-24.1, b), Vector2(4, b)); ease_(Vector2(4, b), Vector2(24, 0), 1.0); line(Vector2(24, 0), Vector2(38, 0)); break
		line(Vector2(-24.1, b), Vector2(24.6, b)); arc(Vector2(24.6, b + 4.0), 4.0, -PI / 2, PI / 2); a -= 1.9; from = 24.6
func at(d: float) -> Vector2: var k := clampf(d / 0.25, 0.0, way.size() - 1.001); return way[int(k)].lerp(way[int(k) + 1], fposmod(k, 1.0))
func long() -> float: return (way.size() - 1) * 0.25

func paint(n: Node, below: bool) -> void:
	for c in n.get_children(): paint(c, below)
	if n is MeshInstance3D: for i in n.mesh.get_surface_count(): n.set_surface_override_material(i, main.material(n.mesh.surface_get_material(i).resource_name, below))
func _ready() -> void:
	main = play.get_parent(); main.more.merge(PAINT); plan()
	if fine: assemble()
	else: plain()
	for q in [1.0, -1.0]: leaves.append(leaf(q))
	shade = play.flat("void fragment(){ vec2 p = abs(UV - 0.5) * 2.0; float d = length(max(p - vec2(0.62, 0.45), 0.0) / vec2(0.38, 0.55)); ALBEDO = vec3(0.10, 0.15, 0.28); ALPHA = 0.55 * smoothstep(1.0, 0.0, d); }", Vector2(5.6, 3.3))
	wet = Image.create(244, 104, false, Image.FORMAT_R8); film = ImageTexture.create_from_image(wet); main.material("ice").set_shader_parameter("wet", film)
	hum = AudioStreamPlayer.new(); var h: AudioStreamWAV = load("res://snd/machine.wav"); h.loop_mode = AudioStreamWAV.LOOP_FORWARD; h.loop_end = int(h.get_length() * h.mix_rate); hum.stream = h; add_child(hum); show_all(false)
func plain() -> void:
	body = load("res://machine.glb").instantiate(); low = load("res://machine.glb").instantiate(); add_child(body); add_child(low); paint(body, false); paint(low, true)
	for q in [body, low]: for i in 4: wheels.append(q.find_child("Wheel%d" % i))
	steer = body.find_child("Steer"); level = steer.basis
	man = MeshInstance3D.new(); man.mesh = play.men.meshes("driver.bin")[0]; man.material_override = play.men.dress(0, 0, false); var c: PackedColorArray = man.material_override.get_shader_parameter("kit"); for k in play.men.KIND.size(): if COAT.has(play.men.KIND[k]): c[k] = Color(COAT[play.men.KIND[k]])
	man.material_override.set_shader_parameter("kit", c); bones = RenderingServer.skeleton_create(); RenderingServer.skeleton_allocate_data(bones, play.r.bones()); man.transform = Transform3D(Basis(Vector3(0, 0, -1), Vector3.UP, Vector3(1, 0, 0)), seat); body.add_child(man); RenderingServer.instance_attach_skeleton(man.get_instance(), bones)
# half of the gate: a piece of the boards with its glass, hung at the side
func leaf(q: float) -> Node3D:
	var n := Node3D.new(); n.position = Vector3(30.48, 0, 2.0 * q); add_child(n)
	for p in [[Vector3(0.10, 0.80, 1.96), Vector3(0.05, 0.60, -0.99), "8a8e94"], [Vector3(0.105, 0.20, 1.96), Vector3(0.05, 0.10, -0.99), "8c7010"], [Vector3(0.14, 0.07, 1.98), Vector3(0.05, 1.035, -0.99), "123472"], [Vector3(0.05, 1.37, 0.05), Vector3(0.05, 1.755, -0.03), "646b76"], [Vector3(0.05, 1.37, 0.05), Vector3(0.05, 1.755, -1.95), "646b76"], [Vector3(0.05, 0.05, 1.96), Vector3(0.05, 2.42, -0.99), "646b76"]]:
		var m := MeshInstance3D.new(); m.mesh = BoxMesh.new(); m.mesh.size = p[0]; m.position = Vector3(p[1].x, p[1].y, p[1].z * q); var c := ShaderMaterial.new(); c.shader = load("res://solid.gdshader"); c.set_shader_parameter("col", Color(p[2])); m.material_override = c; n.add_child(m)
	var g := MeshInstance3D.new(); g.mesh = QuadMesh.new(); g.mesh.size = Vector2(1.94, 1.34); g.position = Vector3(0.05, 1.75, -0.99 * q); g.rotation.y = PI / 2; g.material_override = main.material("glass"); n.add_child(g); return n
func show_all(yes: bool) -> void:
	visible = yes; shade.visible = yes; for n in main.find_children("Goal*", "MeshInstance3D", true, false): n.visible = not yes
	for m in main.mats.values(): if m.shader.resource_path.get_file() in ["solid.gdshader", "glass.gdshader"]: m.set_shader_parameter("door", yes)
	if play.leds: play.leds.door(yes)
	for k in leaves: k.find_children("*", "MeshInstance3D", true, false).map(func(x): if x.material_override.shader.resource_path.ends_with("solid.gdshader"): x.material_override.set_shader_parameter("door", false))
	for m in play.men.men + play.men.bench + ([play.men.official] if not play.men.official.is_empty() else []): m.node.visible = not yes
	for n in [play.puck, play.below, play.spot, play.ring]: n.visible = not yes
	if yes: hum.play()
	else: hum.stop()

# before the match: only the gate, 0 shut to 1 wide open; less than nought puts the boards back
var gated := false
func gate(open: float) -> void:
	if on: return
	if gated != (open >= 0.0):
		gated = open >= 0.0; visible = gated; body.visible = not gated; low.visible = not gated
		for m in main.mats.values(): if m.shader.resource_path.get_file() in ["solid.gdshader", "glass.gdshader"]: m.set_shader_parameter("door", gated)
		play.leds.door(gated); for k in leaves: k.find_children("*", "MeshInstance3D", true, false).map(func(x): if x.material_override.shader.resource_path.ends_with("solid.gdshader"): x.material_override.set_shader_parameter("door", false))
	leaves[0].rotation.y = 1.75 * maxf(open, 0.0); leaves[1].rotation.y = -1.75 * maxf(open, 0.0)
func begin() -> void:
	gate(-1.0)
	on = true; shot = 0; t = 0.0; all = 0.0; s = 0.0; swept = 0.0; tune = 3.0; wet.fill(Color.BLACK); film.update(wet); show_all(true); put(0.0); view(0.0)
func end() -> void:
	if not on: return
	on = false; show_all(false); play.scars.clean(); wet.fill(Color.BLACK); film.update(wet); main.material("ice").set_shader_parameter("now", 1.0)
	for i in play.TRACKS: play.tracks.set_instance_color(i, Color(0, 0, 0, 0))
# the water: when it was laid, in the red of a small picture of the rink
func lay(from: float, to: float) -> void:
	var v := Color(clampf((20.0 + all) / 255.0, 0.0, 1.0), 0, 0); var d := maxf(from, 8.0)
	while d < to:
		var p := at(d); var f := (at(d + 0.5) - at(d - 0.5)).normalized(); var n := Vector2(-f.y, f.x); d += 0.22
		for i in range(-5, 6): var q := p - f * 1.9 + n * (i * 0.215); if absf(q.x) < 30.3 and absf(q.y) < 12.8: wet.set_pixel(int((q.x + 30.48) * 4.0), int((q.y + 12.95) * 4.0), v)
func sweep() -> void:
	for i in play.TRACKS:
		var o: Vector3 = play.tracks.get_instance_transform(i).origin; if absf(o.x) < 30.3 and absf(o.z) < 12.8 and wet.get_pixel(int((o.x + 30.48) * 4.0), int((o.z + 12.95) * 4.0)).r > 0.0: play.tracks.set_instance_color(i, Color(0, 0, 0, 0))
func drive(to: float) -> void: to = minf(to, long()); if to > s: lay(s, to); s = to
func put(dt: float) -> void:
	var f := (at(s + 1.0) - at(s - 1.0)).normalized(); var g := (at(s + 2.6) - at(s + 0.6)).normalized() if s + 2.6 < long() else f; var p := at(s); var b := Basis(Vector3(f.x, 0, f.y), Vector3.UP, Vector3(-f.y, 0, f.x)); var shake := Vector3(0, 0.006 * sin(all * 41.0), 0)
	body.transform = Transform3D(b, Vector3(p.x, 0.0, p.y) + shake); low.transform = Transform3D(b * Basis.from_scale(Vector3(1, -1, 1)), Vector3(p.x, -0.006, p.y)); shade.position = Vector3(p.x, 0.008, p.y); shade.basis = b
	if fine:
		for w in wheels: w.basis = Basis(Vector3(0, 0, 1), -roll) * w.get_meta("turned")
	else:
		for w in wheels: w.rotation = Vector3(0, w.rotation.y, 0); w.basis = Basis(Vector3(0, 0, 1), -roll) * w.basis
	spin = lerpf(spin, clampf(f.angle_to(g) * 6.0, -1.6, 1.6), 1.0 - exp(-dt * 5.0)); steer.basis = level * Basis(Vector3.UP, -spin)
	var wave := 0.0; var look := 0.0
	if shot in [0, 5]: var o := 1.3 if shot == 0 else 0.0; wave = smoothstep(2.6 - o, 3.1 - o, t) * smoothstep(5.6 - o, 5.1 - o, t) # while one sees his face
	if shot in [0, 1, 5, 6]: var c: Vector3 = body.transform.affine_inverse() * main.cam.position - seat - Vector3(0, 1.4, 0); look = clampf(atan2(-c.z, c.x), -1.1, 1.1) * (1.0 if shot in [0, 5] else 0.6 * smoothstep(1.0, 2.0, t))
	play.r.drive(dt, spin, look, wave); play.r.drive_bend(bones)
	var open := smoothstep(0.2, 1.9, all) if shot == 0 else (1.0 if shot < 6 else smoothstep(0.0, 1.2, t) * (1.0 - smoothstep(6.4, 8.0, t))); if shot in [1, 2, 3, 4, 5]: open = 0.0
	leaves[0].rotation.y = 1.75 * open; leaves[1].rotation.y = -1.75 * open
	main.material("ice").set_shader_parameter("now", (20.0 + all) / 255.0); main.material("mbeacon").set_shader_parameter("glow", 2.6 if fmod(all, 0.9) < 0.45 else 0.5)
	for m in skins: m.set_shader_parameter("flash", 1.0 if fmod(all, 0.9) < 0.45 else 0.0)
func _process(dt: float) -> void:
	if not on or play.paused: return
	if play.step > 0.0: dt = play.step
	dt = minf(dt, 0.1); t += dt; all += dt; hum.stream_paused = not play.hud.set_.sound; hum.volume_db = -13.0 if shot != 3 else -22.0
	var q: Array = SHOTS[shot]; var was := s; if q[2] > 0.0 and (shot > 0 or all > WAIT): drive(s + q[2] * dt)
	roll += (s - was) / wheel_r; swept += dt; film.update(wet)
	if swept > 0.4: swept = 0.0; sweep()
	tune -= dt; if tune < 0.0: tune = randf_range(7.0, 11.0); play.sound("organ%d" % (randi() % 3), -13.0)
	if t > q[1] and shot < SHOTS.size() - 1:
		shot += 1; t = 0.0; var n: float = SHOTS[shot][0]; if n > s: drive(n)
		elif n == -2.0: drive(long() - 34.0)
		if shot == 3: play.crowd.rise(2, 0.85, 4.4); play.yell("cheer", -9.0); play.yell("clap", -8.0)
	put(dt)
func over() -> bool: return shot == SHOTS.size() - 1 and t > SHOTS[shot][1]
func view(_dt: float) -> void:
	var c: Camera3D = main.cam; var p := at(s); var o := Vector3(p.x, 0, p.y); var f := body.basis.x; var side := body.basis.z; var k: float = clampf(t / SHOTS[shot][1], 0.0, 1.0)
	match shot:
		0: c.fov = 40.0; c.position = Vector3(16.0, 1.7, -3.2); c.look_at(Vector3(31.0, 1.35, 0.0).lerp(o + Vector3(0, 1.35, 0), smoothstep(0.30, 0.52, k)))
		1: c.fov = 42.0; c.position = o + f * lerpf(7.6, 6.2, k) - side * lerpf(-3.4, -4.6, k) + Vector3(0, 1.25, 0); c.look_at(o + Vector3(0, 1.30, 0))
		2: c.fov = 46.0; c.position = o - f * lerpf(6.2, 8.4, k) + side * lerpf(1.2, 2.6, k) + Vector3(0, lerpf(1.0, 2.0, k), 0); c.look_at(o + f * 0.5 + Vector3(0, 0.85, 0))
		3: c.fov = 40.0; var a := lerpf(-0.55, 0.30, k); c.position = Vector3(a * 12.0, 4.6, 4.0); c.look_at(Vector3(a * 26.0, 5.0, -19.0))
		4: c.fov = 52.0; c.position = Vector3(lerpf(-27.0, -22.0, k), 15.0, 17.0); c.look_at(Vector3(lerpf(-3.0, 0.0, k), 0.0, -0.5))
		5: c.fov = 40.0; c.position = o + f * lerpf(3.0, 1.4, k) + side * 3.9 * (1.0 if side.dot(o) < 0.0 else -1.0) + Vector3(0, 2.15, 0); c.look_at(o - f * 0.75 + Vector3(0, 1.95, 0))
		6: c.fov = 44.0; c.position = Vector3(16.5, 2.3, -5.4); c.look_at(Vector3(lerpf(24.0, 31.0, smoothstep(0.0, 0.6, k)), 1.2, lerpf(-1.5, 0.0, k)))
