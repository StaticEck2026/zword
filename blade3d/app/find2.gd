extends SceneTree
# goals of the blues within the first period, luck by luck
func _initialize() -> void:
	var main = load("res://main.tscn").instantiate(); root.add_child(main); await process_frame; await process_frame; var play = main.play; var hud = play.hud; var r = play.r; var a := OS.get_cmdline_user_args()
	hud.set_ = {"touch": 2, "swap": false, "sound": false, "eight": true, "view": 0, "side": 0, "keepers": true, "buzz": false, "time": 1, "ends": true, "change": true, "crowd": 0, "fouls": true, "offside": true, "icing": true, "shine": true, "fights": false}; play.own = []; play.side = 0; play.keepers = true; play.step = 1.0 / 60.0
	for s in range(int(a[0]), int(a[1])):
		play.luck = s; play.begin(); r.look_on(true); var n := 0; var was := false
		while n < 14000 and r.stage() == 0:
			r.run(1.0 / 60.0, Vector2.ZERO, 0); n += 1; var h: int = r.hero()
			if h >= 0 and not was and r.team(h) == 0: var o: Vector3 = r.place(h).origin; print("luck ", s, " tick ", n, " by ", h, " at %.1f %.1f" % [o.x, o.z], " goals ", r.goals(), " kind ", r.cheering())
			was = h >= 0
	quit()
