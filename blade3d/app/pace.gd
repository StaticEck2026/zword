extends "res://try.gd"
# how long a picture takes, and what is in it: with the reflections and without
func _initialize() -> void:
	Engine.max_fps = 0; main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(3); play = main.play; hud = play.hud; r = play.r; hud.pad = false
	hud.set_.crowd = 0; hud.set_.view = 0; hud.set_.sound = false; play.view = 0; play.luck = 5; play.house(); play.begin(); r.look_on(true); await wait(5)
	for on in [true, false]:
		if main.has_method("shine"): main.shine(on)
		play.paused = false; play.focus = Vector2(20, 0); await wait(3); play.paused = true; await wait(2); var t := Time.get_ticks_usec(); for i in 10: await process_frame
		print("reflections ", on, ": ", (Time.get_ticks_usec() - t) / 10000, " ms, triangles ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " calls ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	quit()
