extends "res://try.gd"
# what each part of the picture costs in triangles and calls: everything is hidden in turn
func _initialize() -> void:
	main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(3); play = main.play; hud = play.hud; r = play.r; hud.pad = false
	hud.set_.crowd = 0; hud.set_.sound = false; play.view = 0; play.luck = 5; play.house(); play.begin(); r.look_on(true); await wait(5)
	var n := func() -> Vector2i: await wait(3); return Vector2i(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	if OS.get_environment("ALL") == "1":
		for v in 8: for x in [0.0, 22.0]: play.paused = false; play.view = v; play.focus = Vector2(x, 0); hud.set_.view = v; await wait(4); play.paused = true; print("VIEW %d at %d: %s" % [v, x, await n.call()])
		quit(); return
	for at in [[0, Vector2(0, 0)], [0, Vector2(20, 0)], [1, Vector2(0, 0)], [3, Vector2(0, 0)], [7, Vector2(0, 0)]]:
		play.paused = false; play.view = at[0]; play.focus = at[1]; hud.set_.view = at[0]; await wait(3); play.paused = true; var all: Vector2i = await n.call(); var s := "VIEW %d %s: %s |" % [at[0], at[1], all]
		var list := [["crowd", play.crowd]]; for c in play.get_children() + main.get_children(): if c is Node3D and c != play and c != play.crowd and c.visible and not c is Camera3D and not c.has_meta("seat"): list.append([String(c.name) if c.get_script() == null else c.get_script().resource_path.get_file(), c])
		for q in list: if q[1] == null: continue
		else: q[1].visible = false; var w: Vector2i = await n.call(); q[1].visible = true; if all.x - w.x > 1500 or all.y - w.y > 6: s += " %s %d/%d" % [q[0], all.x - w.x, all.y - w.y]
		var seats := main.get_children().filter(func(c): return c.has_meta("seat")); for c in seats: c.visible = false
		var w_: Vector2i = await n.call(); for c in seats: c.visible = true
		s += " seats %d/%d" % [all.x - w_.x, all.y - w_.y]
		print(s)
	quit()
