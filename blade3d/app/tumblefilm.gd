extends "res://tumble.gd"
# the same as a film: godot --write-movie X.avi -s tumblefilm.gd -- FRAMES "case" ...   says at which frame each case begins
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(2); play = main.play; hud = play.hud; r = play.r; hud.pad = false; hud.visible = false; var eye := Eye.new(); eye.cam = main.cam; eye.process_priority = 1000; root.add_child(eye)
	hud.set_.touch = 2; hud.set_.crowd = 2; play.house(); play.own = []; play.side = 0; play.keepers = true; play.step = 1.0 / 60.0
	for c in range(1, a.size()):
		var v := Array(a[c].split(",")).map(func(x): return float(x)); play.luck = c; play.begin(); r.look_on(true); for i in 60: r.run(1.0 / 60.0, Vector2.ZERO, 0)
		while r.drawing() or r.paused(): r.run(1.0 / 60.0, Vector2.ZERO, 0)
		var who := 2; var foe := 7; var at := Vector3(v[0], 0, v[1]); var d := Vector2(v[5], v[6]).normalized(); var side := Vector2(-d.y, d.x)
		for i in r.count(): if i != who and i != foe and r.place(i).origin.distance_to(at) < 5.0: r.put(i, Vector2(-v[0], 9.0 - i), 0.0, Vector2.ZERO)
		r.news(); play.settle(); var go := Vector2(v[3], v[4]); var p0 := Vector2(v[0], v[1]); var n := 0; var begun := Engine.get_process_frames(); print("BEGINS ", c, " ", begun)
		for i in 16:
			r.put(who, p0 - go * (16 - i) / 60.0, v[2], go); if v[7] > 0.0: r.put(foe, p0 - d * (0.75 + (16 - i) * 0.11), d.angle(), d * 6.6)
			eye.view = look(at, v); await process_frame
		r.knock(who, d, v[7])
		for i in int(a[0]): var p: Vector3 = r.place(who).origin; at = at.lerp(p, 0.10); eye.view = look(at, v); await process_frame
	print("BEGINS 0 ", Engine.get_process_frames()); quit()
func look(at: Vector3, v: Array) -> Array:
	var from := Vector3(at.x + 1.8, 2.6, at.z + 4.2) if v[1] < -8.0 else Vector3(at.x + 2.8, 1.7, at.z + 4.0); from.z = minf(from.z, 12.0); var d := (Vector3(at.x, 0.62, at.z) - from).normalized(); return [from, atan2(-d.x, -d.z), asin(d.y)]
