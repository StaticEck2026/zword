extends SceneTree
# pictures of one skater doing things: godot -s sheet.gd -- OUT what...
var a: Node; var r: Object; var men: Node3D; var cam: Camera3D; var puck: MeshInstance3D
var Z := int(OS.get_environment("CELL")) if OS.has_environment("CELL") else 320
var near := float(OS.get_environment("NEAR")) if OS.has_environment("NEAR") else 1.0
const D := 1.0 / 60.0
const MOVES := {"Hit": 24, "Grab": 30, "Tug": 40, "Held": 40, "Spin": 32, "Boards": 94, "Over": 166, "Vault": 72, "Heels": 140, "Fast": 40, "Hurt": 240, "Recoil": 24, "Swat": 18, "Joy": 170, "Drag": 26, "Reverse": 34, "Leave": 22, "Saucer": 26, "Wrap": 30, "Tuck": 26, "Block": 86, "Dive": 74, "Hip": 36, "Tip": 20, "Cup": 40, "Limber": 49, "Backhand": 24, "Wobble": 40}
func say(what: String) -> Array: # stick, buttons by tick, how many ticks, every how many a picture, from where, start speed, has puck
	var u := Vector2(1, 0); var z := Vector2.ZERO
	match what:
		"go": return [func(_t): return [u, 0], 40, 4, 1.2, 9.0, false, 60]
		"puck": return [func(_t): return [u, 0], 40, 4, 0.5, 9.0, true, 60]
		"side": return [func(_t): return [u, 0], 40, 4, -1.4, 9.0, true, 60]
		"front": return [func(_t): return [u, 0], 40, 4, 0.0, 9.0, true, 60]
		"start": return [func(_t): return [u, 0], 40, 4, 1.2, 0.0, false, 0]
		"right": return [func(_t): return [Vector2(0, 1), 0], 40, 4, 0.3, 12.0, true, 40]
		"left": return [func(_t): return [Vector2(0, -1), 0], 40, 4, 0.3, 12.0, false, 40]
		"stop": return [func(_t): return [-u, 0], 60, 6, 1.0, 12.0, false, 40]
		"slap": return [func(t): return [z, 4 if t < 30 else 0], 70, 7, -0.7, 3.0, true, 0]
		"wrist": return [func(t): return [z, 4 if t < 3 else 0], 30, 3, -0.7, 5.0, true, 0]
		"pass": return [func(t): return [z, 2 if t < 3 else 0], 30, 3, -0.7, 5.0, true, 0]
		"flip": return [func(t): return [z, 1 if t < 3 else 0], 30, 3, -0.7, 5.0, true, 0]
		"burst": return [func(t): return [u, 4 if t < 3 else 0], 30, 3, 1.2, 8.0, false, 20]
		"poke": return [func(t): return [z, 2 if t < 3 else 0], 30, 3, 0.8, 5.0, false, 0]
		"hook": return [func(t): return [z, 1 if t < 3 else 0], 30, 3, 0.8, 5.0, false, 0]
		"back": return [func(_t): return [-u, 0], 60, 6, 0.6, 0.0, false, 40]
		"fallback": return [func(_t): return [z, 0], 150, 15, 1.2, 2.0, false, 0]
		"fallfront": return [func(_t): return [z, 0], 150, 15, 1.2, 2.0, false, 0]
		"stand": return [func(_t): return [z, 0], 40, 4, 0.5, 0.0, true, 20]
		"kready": return [func(_t): return [z, 0], 60, 6, 0.35, 0.0, false, 0]
		"draw": return [func(_t): return [z, 0], 60, 6, 0.9, 0.0, false, 0]
	if what.begins_with("sign"): return [func(_t): return [z, 0], 120, 12, float(what.get_slice("@", 1)) if "@" in what else 0.35, 0.0, false, 0]
	var mv := what.get_slice("@", 0).split(":"); if MOVES.has(mv[0]): var l: int = MOVES[mv[0]]; return [func(_t): return [z, 0], l, maxi(1, ceili(l / 10.0)), float(what.get_slice("@", 1)) if "@" in what else 0.7, 0.0, false, 0]
	if what.begins_with("shield"): return [func(_t): return [Vector2(0.7, 0), 8], 60, 6, float(what.get_slice("@", 1)) if "@" in what else 0.6, 3.0, true, 0]
	if what[0] == "k": return [func(_t): return [z, 0], 40, 4, float(what.get_slice("@", 1)) if "@" in what else 0.35, 0.0, false, 0]
	return []
const SAVES := {"kfly": [0, 0.3, 0.1], "kkickl": [1, 0.8, 0.2], "kkickr": [2, -0.8, 0.2], "kstackl": [3, 1.2, 0.2], "kstackr": [4, -1.2, 0.2], "kglove": [5, 0.95, 1.2], "kglove2": [5, 0.6, 0.7], "kblock": [6, -0.9, 1.15], "kbody": [7, 0.0, 1.0], "kstickl": [8, 0.6, 0.0], "kstickr": [9, -0.6, 0.0], "kdive": [10, 0.0, 0.0], "kspread": [11, 0.0, 0.0], "ksplitl": [12, 1.1, 0.4], "ksplitr": [13, -1.1, 0.4], "kslidel": [14, 0.0, 0.0], "kslider": [15, 0.0, 0.0], "klungel": [16, 1.4, 0.7], "klunger": [17, -1.4, 0.3], "kpaddle": [18, 0.0, 0.0], "kpostl": [19, 0.0, 0.0], "kpostr": [20, 0.0, 0.0]}
func _initialize() -> void:
	a = load("res://main.tscn").instantiate(); root.add_child(a); await process_frame; await process_frame
	var args := OS.get_cmdline_user_args(); var out := args[0]; r = ClassDB.instantiate("Rules"); if not OS.has_environment("OWN"): r.reel_load(FileAccess.get_file_as_bytes("res://moves99.bin"))
	a.process_mode = Node.PROCESS_MODE_DISABLED
	for c in a.get_children():
		if "tracks" in c: c.visible = false
	# if "men" in a and a.men: a.men.visible = false
	for c in a.find_children("*", "CanvasLayer", true, false): c.visible = false
	men = Node3D.new(); men.set_script(load("res://men.gd")); a.add_child(men)
	if OS.has_environment("BODY"): var o := {}; for k in range(1, 6): o[k] = int(OS.get_environment("BODY")); men.builds = {0: o, 1: o, 10: o, 11: o}
	cam = a.cam; puck = MeshInstance3D.new(); puck.mesh = CylinderMesh.new(); puck.mesh.top_radius = 0.052; puck.mesh.bottom_radius = 0.052; puck.mesh.height = 0.04; a.add_child(puck); var pm := StandardMaterial3D.new(); pm.albedo_color = Color(0.05, 0.05, 0.06); puck.material_override = pm
	for w in args.slice(1):
		var s := say(w); var mv: PackedStringArray = w.get_slice("@", 0).split(":"); var mine: bool = MOVES.has(mv[0])
		if w[0] == "k" or mv[0] == "Limber": r.teams(0, 0, true)
		elif w == "draw" or mv[0] == "sign": r.teams(5, 5, true)
		else: r.start(0, 0)
		men.fill(r); var back := w == "back"; if mv[0] == "sign": r.sign(int(mv[1]), Vector2(-14, 7), 0.0)
		elif w[0] != "k" and w != "draw": r.put(0, Vector2(-16 if back else -8, 0), 0.0, Vector2(s[4], 0)); if s[5]: r.give(0)
		elif w != "draw" and mv[0] != "sign": r.give(-1)
		if w.begins_with("shield"): r.start(0, 1); men.fill(r); r.put(0, Vector2(-8, 0), 0.0, Vector2(3, 0)); r.give(0)
		if w == "stand": pass
		for t in s[6]: r.run(D, Vector2(1, 0) if s[4] > 0 else (Vector2(-1, 0) if back else Vector2.ZERO), 0)
		if w[0] == "k":
			for t in 30: r.run(D, Vector2.ZERO, 0)
		if SAVES.has(w.get_slice("@", 0)): var q: Array = SAVES[w.get_slice("@", 0)]; r.save(0, q[0], q[1], q[2])
		if mine:
			var by := mv[0] in ["Boards", "Over", "Vault"]; var kind := int(mv[1]) if mv.size() > 1 else 0
			if mv[0] != "Limber": r.put(0, Vector2(5.0, -12.3) if by else Vector2(-8, 0), (-PI / 2 if not (mv[0] == "Boards" and kind > 1) else PI / 2) if by else 0.0, Vector2(4 if mv[0] in ["Hit", "Spin", "Heels", "Joy", "Block", "Dive", "Hip"] else (6 if mv[0] in ["Drag", "Reverse", "Wrap"] else 0), 0)); r.give(0 if mv[0] in ["Drag", "Reverse", "Wrap", "Leave"] else -1)
			r.show(0, mv[0], kind)
		if w.begins_with("fall"): r.fall(0, w == "fallback")
		var sheet := Image.create(5 * Z, 2 * Z, false, Image.FORMAT_RGB8); var n := 0; var worst := 0.0
		for t in s[1]:
			var q: Array = s[0].call(t)
			if w.begins_with("shield"): var a_: float = {"shieldl": -1.6, "shieldr": 1.6, "shieldb": 3.0, "shieldf": 0.3}[w.get_slice("@", 0)]; var o_: Vector3 = r.place(0).origin; r.put(1, Vector2(o_.x, o_.z) + Vector2.from_angle(a_) * 1.4, a_ + PI, Vector2.ZERO)
			r.run(D, q[0], q[1]); worst = maxf(worst, r.stuck_limbs())
			if t % s[2] == 0 and n < 10:
				var p: Vector3 = r.place(12 if mv[0] == "sign" or w == "draw" else 0).origin + Vector3(0, 0.85, 0); var az: float = float(OS.get_environment("AZ")) if OS.has_environment("AZ") else s[3]; cam.position = p + Vector3(cos(az), 0.28, sin(az)) * 4.6 * near; cam.look_at(p); cam.fov = 36.0; men.show_men(cam.position); puck.transform = r.puck(); puck.position.y += 0.022; await process_frame; await process_frame
				var im := root.get_texture().get_image(); im.convert(Image.FORMAT_RGB8); var h := im.get_height(); im = im.get_region(Rect2i((im.get_width() - h) / 2, 0, h, h)); im.resize(Z, Z, Image.INTERPOLATE_LANCZOS); sheet.blit_rect(im, Rect2i(0, 0, Z, Z), Vector2i(n % 5 * Z, n / 5 * Z)); n += 1
		sheet.save_png("%s%s_%s.png" % [out, OS.get_environment("BODY"), w.replace(":", "")]); print(w, " limbs short by ", snappedf(worst, 0.001))
	quit()
