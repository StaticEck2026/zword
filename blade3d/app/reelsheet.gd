extends SceneTree
# the recorded moves on our own figure: godot -s reelsheet.gd -- OUT name... ; eight moments each, AZ the angle
func _initialize() -> void:
	var a: Node = load("res://main.tscn").instantiate(); root.add_child(a); await process_frame; await process_frame
	var args := OS.get_cmdline_user_args(); var r: Object = ClassDB.instantiate("Rules"); a.process_mode = Node.PROCESS_MODE_DISABLED
	for c in a.find_children("*", "CanvasLayer", true, false): c.visible = false
	if "men" in a and a.men: a.men.visible = false
	var men := Node3D.new(); men.set_script(load("res://men.gd")); a.add_child(men); r.reel_load(FileAccess.get_file_as_bytes("res://moves99.bin")); var l: PackedStringArray = r.reel_list(); var cam: Camera3D = a.cam
	var rows := args.size() - 1; var sheet := Image.create(8 * 170, rows * 170, false, Image.FORMAT_RGB8); var az := float(OS.get_environment("AZ")) if OS.has_environment("AZ") else 0.7
	for w in rows:
		var n := -1; for i in l.size(): if l[i].get_slice("|", 1) == args[w + 1]: n = i
		if n < 0: print("no ", args[w + 1]); continue
		var q := l[n].split("|"); if q[4] == "1": r.teams(0, 0, true)
		else: r.start(0, 0)
		men.fill(r); r.put(0, Vector2(-8, 0), 0.0, Vector2.ZERO); r.give(-1); var frames := int(q[2])
		for k in 8:
			var f := (frames - 1) * k / 7.0; r.reel_show(0, n, f)
			for t in 24: r.run(1.0 / 60.0, Vector2.ZERO, 0)
			r.put(0, Vector2(-8, 0), 0.0, Vector2.ZERO); r.run(0.001, Vector2.ZERO, 0)
			var p: Vector3 = r.place(0).origin + Vector3(0, 0.95, 0); cam.position = p + Vector3(cos(az), 0.25, sin(az)) * 4.6; cam.look_at(p); cam.fov = 36.0; men.show_men(cam.position); await process_frame; await process_frame
			var im := root.get_texture().get_image(); im.convert(Image.FORMAT_RGB8); var h := im.get_height(); im = im.get_region(Rect2i((im.get_width() - h) / 2, 0, h, h)); im.resize(170, 170, Image.INTERPOLATE_LANCZOS); sheet.blit_rect(im, Rect2i(0, 0, 170, 170), Vector2i(k * 170, w * 170))
	sheet.save_png(args[0]); quit()
