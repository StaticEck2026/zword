extends SceneTree
# the goalkeeper in each of his saves: godot -s v/saves.gd -- OUT kind:x:h:ticks[:az[:dist[:level]]] ...
func _initialize() -> void:
	var a: Node = load("res://main.tscn").instantiate(); root.add_child(a); await process_frame; await process_frame
	var args := OS.get_cmdline_user_args(); a.process_mode = Node.PROCESS_MODE_DISABLED
	for c in a.find_children("*", "CanvasLayer", true, false): c.visible = false
	var n := 0; var cam: Camera3D = a.cam
	for c in a.get_children():
		if "tracks" in c: c.visible = false
	for w in args.slice(1):
		var q := w.split(":"); var r: Object = ClassDB.instantiate("Rules"); var men := Node3D.new(); men.set_script(load("res://men.gd")); a.add_child(men); r.teams(5, 5, true); men.fill(r)
		if FileAccess.file_exists("res://moves99.bin"): r.reel_load(FileAccess.get_file_as_bytes("res://moves99.bin")); r.reel_switch(true)
		r.look_on(true); for k in 30: r.run(1.0 / 60.0, Vector2.ZERO, 0)
		var who := 0; for i in men.men.size(): if r.team(i) == n % 2 and r.role(i) == 0: who = i
		r.save(who, int(q[0]), float(q[1]), float(q[2])); for k in int(q[3]): r.run(1.0 / 60.0, Vector2.ZERO, 0)
		men.show_men(Vector3.ZERO); var p: Transform3D = men.men[who].node.transform; var b := p.basis.orthonormalized(); var az := float(q[4]) if q.size() > 4 else 0.35; var di := float(q[5]) if q.size() > 5 else 3.6; var at := p.origin + Vector3(0, 0.62, 0) + b * Vector3(0, 0, 0.15)
		cam.position = at + b * Vector3(sin(az), 0, cos(az)) * di + Vector3(0, 0.22 * di, 0); cam.look_at(at); cam.fov = 32.0; men.show_men(cam.position if q.size() < 7 else cam.position + Vector3(float(q[6]), 0, 0)); if n == 0: print("0: ", r.saves(0) if r.has_method("saves") else "")
		for i in men.men.size(): men.men[i].node.visible = i == who
		for k in 3: await process_frame
		root.get_texture().get_image().save_png("%s%02d.png" % [args[0], n]); print("0: ", n, " ", r.act(who), " ", r.act_t(who)); n += 1; men.queue_free(); await process_frame
	quit()
