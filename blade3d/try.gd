extends SceneTree
func press(p: Vector2, i := 0) -> void:
	for d in [true, false]:
		var e := InputEventScreenTouch.new(); e.index = i; e.pressed = d; e.position = root.get_final_transform() * p; Input.parse_input_event(e); await process_frame
func _initialize() -> void:
	var m: Node = load("res://main.tscn").instantiate(); root.add_child(m); for i in 6: await process_frame
	var s := root.get_visible_rect().size; var ok := true
	print("note ", m.find_child("Note", true, false).text)
	print("starts with a skater ", m.round_it, " ", m.men.now == 0)
	for i in 3:
		await press(m.row.get_child(i).get_global_rect().get_center()); var good: bool = m.men.now == i and m.men.pairs[i][0][0].visible and not m.men.pairs[(i + 1) % 3][0][0].visible; ok = ok and good; print("skater ", i + 1, " ", good)
	for i in 4:
		await press(m.row.get_child(3).get_global_rect().get_center()); var want: float = (i + 1) % 4 * 10.0 / 24.0
		for k in 60:
			if absf(m.men.at - want) < 0.001: break
			await process_frame
		var good: bool = absf(m.men.at - want) < 0.001; ok = ok and good; print("stance ", m.men.STANCES[m.men.stance], " ", good)
	var a0: float = m.az; var d0: float = m.far; m.turn(Vector2(100, 0)); m.walk(2.0, Vector2.ZERO); print("round and nearer ", m.az != a0 and m.far < d0)
	for q in ["drawn faces ", "draw calls "]: print(q, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME if q[5] == " " or q.begins_with("drawn") else RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	root.get_texture().get_image().save_png(OS.get_cmdline_user_args()[0])
	for i in 6:
		await press(m.bar.get_child(i).get_global_rect().get_center())
		for k in 45:
			if m.pos.distance_to(m.VIEWS[i][1]) < 0.01: break
			await process_frame
		var good: bool = m.pos.distance_to(m.VIEWS[i][1]) < 0.01 and not m.tour; ok = ok and good; print(m.VIEWS[i][0], " ", good, " faces ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " calls ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	var y0: float = m.yaw; var p0: Vector3 = m.pos
	var t := InputEventScreenTouch.new(); t.pressed = true; t.position = s / 2; Input.parse_input_event(t); await process_frame
	var g := InputEventScreenDrag.new(); g.position = s / 2 + Vector2(100, 0); g.relative = Vector2(100, 0); Input.parse_input_event(g); await process_frame; await process_frame; print("drag turns ", m.yaw != y0)
	var t2 := InputEventScreenTouch.new(); t2.index = 1; t2.pressed = true; t2.position = s / 2 - Vector2(100, 0); Input.parse_input_event(t2); await process_frame
	var g2 := InputEventScreenDrag.new(); g2.index = 1; g2.position = s / 2 - Vector2(200, 0); g2.relative = Vector2(-100, 0); Input.parse_input_event(g2); await process_frame; await process_frame; print("pinch walks ", m.pos != p0)
	for i in 2: var u := InputEventScreenTouch.new(); u.index = i; Input.parse_input_event(u)
	await process_frame; await press(m.bar.get_child(6).get_global_rect().get_center()); print("tour again ", m.tour, " all views ", ok); quit()
