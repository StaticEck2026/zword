extends SceneTree
# godot -s shot.gd -- OUT view,view   or   -- OUT tour FIRST COUNT STEP
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); var m: Node = load("res://main.tscn").instantiate(); root.add_child(m); await process_frame; m.set_process(false); m.bar.visible = "ui" in a; m.fps.visible = false
	var one := func(n: String) -> void:
		m.cam.position = m.pos; m.cam.rotation = Vector3(m.pitch, m.yaw, 0); m.cam.fov = m.fov; await process_frame; await process_frame; root.get_texture().get_image().save_png("%s_%s.png" % [a[0], n])
	if a[1] == "tour":
		for i in int(a[3]): m.ride((int(a[2]) + i) * float(a[4])); await one.call("%04d" % (int(a[2]) + i))
	else:
		for n in a[1].split(","): m.go(int(n), true); await one.call(n)
	quit()
