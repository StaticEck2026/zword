extends SceneTree
func _initialize() -> void:
	var r: Object = ClassDB.instantiate("Rules"); var o := ""
	for s in range(1, 41):
		r.teams(5, 5, true); r.luck(s); r.match_of(300, true); r.look_on(true); o = "%d:" % s
		var ex := {}
		for i in 5200:
			r.run(1.0 / 60.0, Vector2.ZERO, 0); var n: PackedFloat32Array = r.news()
			for k in range(0, n.size(), 6): if int(n[k]) in [18, 27, 29]: o += " %s@%d" % [{18: "goal%d" % int(n[k + 1]), 27: "GLASS", 29: "OVER"}[int(n[k])], i]
			for m in 12: var a: String = r.act(m); if a in ["Heels", "Boards", "Swat", "Recoil"] or a.begins_with("Hurt"): if not ex.has([m, a]) or i - ex[[m, a]] > 200: o += " %s@%d" % [a, i]; ex[[m, a]] = i
		print(o)
	quit()
