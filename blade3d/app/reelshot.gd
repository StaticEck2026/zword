extends SceneTree
# the viewer and the switch, as a finger would use them
var out: String
func snap(n: String) -> void: await process_frame; await process_frame; root.get_texture().get_image().save_png(out + n + ".png")
func wait(k: int) -> void:
	for i in k: await process_frame
func row_(h: Object, id: String) -> int:
	for i in h.rows.size():
		if h.rows[i][0] == id: return i
	return -1
func _initialize() -> void:
	out = OS.get_cmdline_user_args()[0]; var m: Node = load("res://main.tscn").instantiate(); root.add_child(m); await wait(4); var h: Object = m.play.hud; var s: Object = h.reels
	h.open(true); h.choose(row_(h, "match"), 1); await snap("match"); var was: bool = m.play.r.reel_on(); h.choose(row_(h, "reel"), 1); print("switch ", was, " -> ", m.play.r.reel_on()); h.choose(row_(h, "reel"), 1); h.choose(row_(h, "back"), 1); h.choose(row_(h, "make"), 1); await snap("make")
	h.choose(row_(h, "reels"), 1); await wait(30); await snap("one"); s.press("list", 0, Vector2.ZERO); await snap("list"); s.press("group", 3, Vector2.ZERO); await snap("list2")
	var bad := 0
	for i in s.list_.size(): # every one of them, from beginning to end
		s.pick(i)
		for k in 2:
			s.playing = false; s.f = s.length() * (0.4 + 0.6 * k); s.along = k % 2 == 1; s.run(0.016); var t: Vector3 = h.play.r.place(s.man).origin; if not t.is_finite() or t.length() > 60.0: bad += 1; print("far away ", s.list_[i], t)
	print(s.list_.size(), " moves, wrong: ", bad)
	for w in ["cl icing", "HBRSTACK", "HAYMKR", "CELEBR3"]:
		for i in s.list_.size():
			if s.list_[i][1] == w: s.pick(i); s.along = false; await wait(25); s.playing = false; await snap(w.replace(" ", "_"))
	s.shut(); await wait(5); h.open(false); await wait(30); await snap("after"); quit()
