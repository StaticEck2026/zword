extends SceneTree
func _initialize() -> void:
	var r: Object = ClassDB.instantiate("Rules"); var o := ""
	for s in range(1, 41):
		r.teams(5, 5, true); r.luck(s); r.match_of(300, true); r.laws(true, true, true); r.fights(true); r.look_on(true); o = "%d:" % s
		var ex := {}
		for i in 5200:
			r.run(1.0 / 60.0, Vector2.ZERO, 0); var n: PackedFloat32Array = r.news()
			for k in range(0, n.size(), 6): if int(n[k]) in [18, 27, 29, 32, 33, 34, 36]: o += " %s@%d" % [{18: "goal%d" % int(n[k + 1]), 27: "GLASS", 29: "OVER", 32: "FOUL%d" % int(n[k + 1]), 33: "offside", 34: "icing", 36: "back"}[int(n[k])], i]
			for m in 12: var a: String = r.act(m); if a == "Heels" or OS.has_environment("SAVES") and (a.begins_with("Save(Sp") or a.begins_with("Save(Lu") or a.begins_with("Save(Pad") or a.begins_with("Save(St") or a.begins_with("Save(Dive") or a.begins_with("Save(Slide")): if not ex.has([m, a]) or i - ex[[m, a]] > 200: o += " %s@%d" % [a, i]; ex[[m, a]] = i
		print(o)
	quit()
