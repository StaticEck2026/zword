extends "res://try.gd"
# is the view of every fight free? and what happens in it: godot --headless -s view.gd -- FIRST LAST
func _initialize() -> void:
	var a_ := OS.get_cmdline_user_args(); main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(2); play = main.play; hud = play.hud; r = play.r; hud.pad = false; hud.set_.touch = 2; hud.set_.sound = false; hud.set_.fights = true; hud.set_.crowd = 2; var all := 0; var bad_ := 0
	for luck in range(int(a_[0]), int(a_[1]) + 1):
		play.own = []; play.side = 0; play.keepers = true; play.luck = luck; play.step = 1.0 / 60.0; play.view = 3; hud.set_.view = 3; play.begin(); r.look_on(true); for i in 300: r.run(1.0 / 60.0, Vector2.ZERO, 0)
		while not play.fight_now(): r.run(1.0 / 60.0, Vector2.ZERO, 0)
		r.news(); play.settle(); var t := 0; var o := ""; var was := ["", ""]; var shut := 0; var who := {}; var first := -1; await process_frame
		while not play.boxing.is_empty() and t < 2500:
			for k in 2: var n: String = r.act(play.both[k]).replace("Fight(", "").trim_suffix(")"); o += " %d%s%s" % [t, "br"[k], n] if n != was[k] and n in ["Pull", "Swing", "Shove", "Upper", "Floor", "Pin"] else ""; was[k] = n
			var c: Vector3 = main.cam.position; var hid := false
			if t > 75:
				for b in 2:
					var to: Vector3 = r.place(play.both[b]).origin; var u := Vector2(to.x - c.x, to.z - c.z); var l := u.length()
					for i in r.count() + 1:
						if i in play.both or not (play.men.men[i] if i < r.count() else play.men.official).node.visible: continue
						var p: Vector3 = r.place(i).origin; var d := Vector2(p.x - c.x, p.z - c.z); var on := d.dot(u / l); if on > 0.2 and on < l - 0.3 and absf(d.cross(u / l)) < 0.45: hid = true; who[i] = who.get(i, 0) + 1; if who[i] == 40: print("  L%d t%d man %d role %d act %s at %s cam %s pair %s" % [luck, t, i, r.role(i) if i < r.count() else 9, r.act(i) if i < r.count() else "ref", p, c, to])
				all += 1
			if hid: shut += 1; bad_ += 1; if first < 0: first = t
			await process_frame; t += 1
		print("L%d end %d hidden %d (from %d):%s" % [luck, t, shut, first, o])
	print("hidden %d of %d frames" % [bad_, all]); quit()
