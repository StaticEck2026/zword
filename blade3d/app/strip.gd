extends "res://try.gd"
# a fight as a row of small pictures: godot -s strip.gd -- OUT LUCK FROM TO EVERY [ticks of play before]
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(2); play = main.play; hud = play.hud; r = play.r; hud.pad = false
	hud.set_.touch = 2; hud.set_.sound = false; hud.set_.crowd = 2; hud.set_.fights = true; play.house(); play.own = []; play.side = 0; play.keepers = true; play.luck = int(a[1]); play.step = 1.0 / 60.0; play.begin(); r.look_on(true); for i in (int(a[5]) if a.size() > 5 else 300): r.run(1.0 / 60.0, Vector2.ZERO, 0)
	r.news(); play.settle(); while not play.fight_now(): r.run(1.0 / 60.0, Vector2.ZERO, 0)
	if a[2] == "acts": # the first time each of them comes, NAME@TICK; + after the name: with the jersey over a head
		RenderingServer.render_loop_enabled = false; var want := Array(a[3].split(",")); var names := want.duplicate(); var rounds := 0; var calm := 0
		while not want.is_empty() and rounds < 9:
			await process_frame; calm = calm + 1 if play.boxing.is_empty() else 0
			if calm > 200:
				rounds += 1; calm = 0; play.luck += 1; play.begin(); r.look_on(true); for i in 300: r.run(1.0 / 60.0, Vector2.ZERO, 0)
				r.news(); play.settle(); while not play.fight_now(): r.run(1.0 / 60.0, Vector2.ZERO, 0)
			if play.boxing.is_empty() or play.boxing[2] == 0: continue
			for k in 2:
				var i: int = play.both[k]; var h: bool = r.hood(play.both[1 - k]) > 0.6 or r.hood(i) > 0.6; var now: String = r.act(i).replace("Fight(", "").trim_suffix(")") + ("+" if h else "") + "@%d" % r.act_t(i)
				if now in want: want.erase(now); RenderingServer.render_loop_enabled = true; await process_frame; await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s%02d.png" % [a[0], names.find(now)]); RenderingServer.render_loop_enabled = false
		print("0: not seen ", want); quit(); return
	RenderingServer.render_loop_enabled = false; var n := 0; var t := 0; var from := int(a[2]); var to := int(a[3]); var every := int(a[4]); var told := ""
	while t <= to:
		var draw := t >= from and (t - from) % every == 0; if draw: RenderingServer.render_loop_enabled = true
		await process_frame
		if draw:
			await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s%02d.png" % [a[0], n]); RenderingServer.render_loop_enabled = false; var f: PackedFloat32Array = r.fight(); told += "%d:%s%s/%s%s " % [n, r.act(play.both[0]).replace("Fight", ""), "h" if r.hood(play.both[0]) > 0.5 else "", r.act(play.both[1]).replace("Fight", ""), "h" if r.hood(play.both[1]) > 0.5 else ""]; n += 1
		t += 1
	print(told); quit()
