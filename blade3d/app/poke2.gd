extends "res://try.gd"
# a match at full length: how often is a blade on the wrong side of the boards?
func wall(p: Vector3) -> float:
	var q := Vector2(absf(p.x) - 21.95, absf(p.z) - 4.42); if q.x > 0 and q.y > 0: return 8.53 - q.length()
	return minf(8.53 - q.x, 8.53 - q.y)
func _initialize() -> void:
	main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(2); play = main.play; hud = play.hud; r = play.r; hud.pad = false; hud.set_.sound = false; hud.set_.crowd = 2; play.luck = int(OS.get_cmdline_user_args()[0]); play.house(); play.begin(); r.look_on(true); main.looking = true; main.tour = false
	RenderingServer.render_loop_enabled = false; var near := {}; var bad := {}; var deep := {}; var eg := {}; var age := {}; var hist := {}; var one := {}
	for t in 14000:
		r.run(1.0 / 60.0, Vector2.ZERO, 0); r.news(); await process_frame
		for i in play.men.men.size():
			var m: Dictionary = play.men.men[i]; if r.role(i) == 0 or not m.node.visible: continue
			var tr: Transform3D = m.node.transform; var own := wall(tr.origin); if absf(own) > 2.2 or absf(own) < 0.25: continue
			var a: String = str(r.act(i)); near[a] = near.get(a, 0) + 1; if age.get(i, ["", 0])[0] != a: age[i] = [a, 0]
			age[i][1] += 1; var tip: Vector3 = tr * (RenderingServer.skeleton_bone_get_transform(m.bones, 17) * Vector3(0, 0.0, 0.0)); var st := tr * RenderingServer.skeleton_bone_get_transform(m.bones, 17); tip = st * Vector3(0, -1.41, 0); var d := wall(tip) * signf(own)
			if d < -0.03 and tip.y < 1.0:
				bad[a] = bad.get(a, 0) + 1
				if a.begins_with("Vault"): hist[age[i][1]] = hist.get(age[i][1], 0) + 1; one["%d %d" % [i, t - age[i][1]]] = str(one.get("%d %d" % [i, t - age[i][1]], "")) + " %d:%.2f/%.2f/%.2f" % [age[i][1], own, d, tip.y]
				if -d > deep.get(a, 0.0): deep[a] = -d; eg[a] = "%d t%d own %.2f h %.2f" % [i, t, own, tip.y]
	for a in bad: print("poke ", a, " ", bad[a], " of ", near[a], " deepest ", deep[a], " ", eg[a])
	var ks := hist.keys(); ks.sort(); for k in ks: print("poke tick ", k, " ", hist[k])
	for k in one.keys().slice(0, 5): print("poke one ", k, one[k])
	print("poke end ", near); quit()
