extends "res://try.gd"
# how long a picture takes, and what is in it
func _initialize() -> void:
	Engine.max_fps = 0; main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(3); play = main.play; hud = play.hud; r = play.r; hud.pad = false
	for c in [2, 0]:
		hud.set_ = {"touch": 0, "swap": false, "sound": false, "eight": true, "view": 0, "side": 0, "keepers": true, "buzz": false, "time": 1, "ends": true, "change": true, "crowd": c}; play.view = 0; play.luck = 5; play.house(); play.begin(); r.look_on(true); await wait(5)
		for p in [1, 2]:
			if p == 2: r.set_clock(0.02); for i in 400: r.run(1.0 / 60.0, Vector2.ZERO, 0)
			if r.stage() == 1: r.go_on(); play.settle()
			for x in [-20.0, 20.0]:
				play.paused = false; play.focus = Vector2(x, 0); await wait(3); play.paused = true; play.focus = Vector2(x, 0); await wait(2); var t := Time.get_ticks_usec(); var cpu := 0.0; for i in 12: await process_frame; cpu += Performance.get_monitor(Performance.TIME_PROCESS)
				print("crowd ", c, " period ", p, " at ", x, ": ", (Time.get_ticks_usec() - t) / 12000, " ms, scripts ", snappedf(cpu / 12 * 1000, 0.1), " ms, triangles ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " calls ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	quit()
