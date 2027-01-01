extends SceneTree
# the referee giving each of his signs: godot -s v/signs.gd -- OUT sign:ticks[:az[:dist[:height[:level]]]] ...   sign -1 drops the puck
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
		r.sign(int(q[0]), Vector2(-6, 2), 0.0); for k in int(q[1]): r.run(1.0 / 60.0, Vector2.ZERO, 0)
		men.show_men(Vector3.ZERO); var p: Transform3D = men.official.node.transform; var b := p.basis.orthonormalized(); var az := float(q[2]) if q.size() > 2 else 0.35; var di := float(q[3]) if q.size() > 3 else 3.9; var h := float(q[4]) if q.size() > 4 else 1.0; var at := p.origin + Vector3(0, h, 0)
		cam.position = at + b * Vector3(sin(az), 0, cos(az)) * di + Vector3(0, 0.10 * di, 0); cam.look_at(at); cam.fov = 34.0; men.show_men(cam.position if q.size() < 6 else cam.position + Vector3(float(q[5]), 0, 0))
		for i in men.men.size(): men.men[i].node.visible = false
		for k in 3: await process_frame
		root.get_texture().get_image().save_png("%s%02d.png" % [args[0], n]); n += 1; men.queue_free(); await process_frame
	quit()
