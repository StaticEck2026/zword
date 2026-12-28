extends SceneTree
# godot -s shot.gd -- OUT view,view   or   -- OUT tour FIRST COUNT STEP
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); var m: Node = load("res://main.tscn").instantiate(); root.add_child(m); await process_frame; m.set_process(false); m.bar.visible = "ui" in a; m.fps.visible = false
	var one := func(n: String) -> void:
		m.cam.position = m.pos; m.cam.rotation = Vector3(m.pitch, m.yaw, 0); m.cam.fov = m.fov; await process_frame; await process_frame; root.get_texture().get_image().save_png("%s_%s.png" % [a[0], n])
	if a[1] == "men":
		for i in 12: m.az = 0.45 + (PI if i % 4 == 1 else -1.2 if i % 4 == 2 else 0.0); m.far = 1.7 if i % 4 == 3 else 3.6; m.meet(i / 4); m.men.at = (i % 4 % 3) * 10.0 / 24.0; m.orbit(); m.fov = 38.0; m.who.text = ''; await one.call("m%d" % i)
	elif a[1] == "tour":
		for i in int(a[3]): m.ride((int(a[2]) + i) * float(a[4])); await one.call("%04d" % (int(a[2]) + i))
	else:
		for n in a[1].split(","): m.go(int(n), true); await one.call(n)
	quit()
