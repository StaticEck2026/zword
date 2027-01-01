extends SceneTree
# what one sixtieth of a second costs the processor: the rules, the poses, the whole game without the picture
func _initialize() -> void:
	var main: Node = load("res://main.tscn").instantiate(); root.add_child(main); for i in 3: await process_frame
	var play: Node = main.play; var hud: Control = play.hud; var r: Object = play.r; hud.pad = false; hud.set_.sound = false; play.view = 0; play.luck = 5; play.house(); play.begin(); r.look_on(true); for i in 5: await process_frame
	RenderingServer.render_loop_enabled = false
	for w in 3:
		var t := Time.get_ticks_usec(); for i in 600: r.run(1.0 / 60.0, Vector2.ZERO, 0)
		var a := Time.get_ticks_usec() - t; t = Time.get_ticks_usec(); for i in 600: play.men.show_men(main.cam.position)
		var b := Time.get_ticks_usec() - t; t = Time.get_ticks_usec(); for i in 300: play._process(1.0 / 60.0)
		var c := Time.get_ticks_usec() - t; t = Time.get_ticks_usec(); for i in 300: play.crowd._process(1.0 / 60.0); main._process(1.0 / 60.0)
		print("VIEW rules %.2f ms, men %.2f ms, all of play %.2f ms, rest %.2f" % [a / 600000.0, b / 600000.0, c / 300000.0, (Time.get_ticks_usec() - t) / 300000.0])
	var t := 0
	for q in [["bench", func(): play.men.show_bench(main.cam, 1.0 / 60.0, Vector3.ZERO)], ["scrap", func(): play.scrap.show_scrap()], ["camera", func(): play.camera(1.0 / 60.0)], ["run", func(): r.run(1.0 / 60.0, Vector2.ZERO, 0)], ["hud", func(): play.hud._process(1.0 / 60.0)], ["life", func(): play.life(1.0 / 60.0)], ["sky", func(): play.sky.run(1.0/60.0, Vector3.ZERO, Vector3.ZERO, false, play.tune.v)], ["play", func(): play._process(1.0/60.0)], ["paused", func(): play.paused = true; play._process(1.0/60.0); play.paused = false]]:
			t = Time.get_ticks_usec(); for i in 200: q[1].call()
			print("VIEW    %s %.3f ms" % [q[0], (Time.get_ticks_usec() - t) / 200000.0])
	quit()
