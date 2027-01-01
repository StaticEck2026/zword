extends RefCounted
# The debug mode: a board at the side with sliders, the match goes on beside it or stands still. Painted by the hud.
var h: Control # the hud
var on := false
var small_ := false # only a strip, the picture is free
var page := 0
var hold := {} # finger -> name of the slider, "orbit"
var said := ""
var said_t := 0.0
var row_ := 0
var ask_ := 0.0 # back to the standard has to be pressed twice
const FILES := ["SAVE AS MY STANDARD", "EXPORT A TEXT FILE", "OPEN A TEXT FILE", "COPY AS TEXT", "PASTE TEXT", "BACK TO THE FIRST STANDARD"]
func tune() -> Node: return h.play.get_parent().tune
func open(yes: bool) -> void: on = yes; small_ = false; hold = {}; said = ""; ask_ = 0.0; h.play.paused = false; if not yes: tune().v.only = 0.0; tune().use()
func box() -> Rect2: return Rect2(h.size.x - 512, 16, 496, h.size.y - 32) if not small_ else Rect2(h.size.x - 236, 16, 220, 60)
func names() -> Array:
	var n := [] if page != 0 else ["view"]
	for k in tune().LIST: if tune().LIST[k][0] == tune().PAGES[page]: n.append(k)
	if tune().PAGES[page] == "RAGDOLL": n.append("knock")
	if switches(): n.push_front(whole())
	return n
func row(i: int) -> Rect2: var b := box(); var n := maxi(names().size(), 6); var q := minf(74.0, (b.size.y - 212) / n); return Rect2(b.position.x + 14, b.position.y + 136 + i * q, b.size.x - 28, q - 6)
func last() -> int: return tune().PAGES.size() - 1 # the page with the files
func tab(i: int) -> Rect2: var b := box(); return Rect2(b.position.x + 10 + (i % 5) * 95.5, b.position.y + 14 + (i / 5) * 40, 92, 36) # in three rows
func whole() -> String: return "logic" if tune().PAGES[page] == "LOGIC" else "gala" # the switch for all of a page
func switches() -> bool: return tune().PAGES[page] in ["LOGIC", "EXTRAS"] # only on and off there, one line each
func track(q: Rect2) -> Rect2: return Rect2(q.position.x + 52, q.position.y + q.size.y * 0.56, q.size.x - 104, q.size.y * 0.40)
func foot(i: int) -> Rect2: var b := box(); return Rect2(b.position.x + 14 + i * 158, b.end.y - 62, 152, 40)
func tell(t: String, sec := 9.0) -> void: said = t; said_t = sec; h.play.sound("click", -10.0)
func set_(k: String, x: float) -> void: tune().v[k] = tune().round_(k, x); tune().use()
func view(n: int) -> void: h.set_.view = n; h.play.view = n; h.keep()
func file(i: int) -> void:
	var t := tune(); var w: int = h.play.view
	match i:
		0: tell("SAVED. THE GAME STARTS WITH THESE SETTINGS FROM NOW ON." if t.save(w) else "THAT COULD NOT BE SAVED!")
		1:
			var p: String = t.export_(w)
			if p != "": tell("WRITTEN: " + p, 30.0)
			else: DisplayServer.clipboard_set(t.write(w)); tell("NO FILE COULD BE WRITTEN HERE. THE TEXT IS COPIED INSTEAD: PASTE IT INTO A NOTE OR A MAIL.", 20.0)
		2:
			if not DisplayServer.has_feature(DisplayServer.FEATURE_NATIVE_DIALOG_FILE): tell("NO FILE WINDOW ON THIS DEVICE. OPEN THE FILE ELSEWHERE - COPY THE TEXT - THEN PRESS PASTE TEXT.", 20.0); return
			DisplayServer.file_dialog_show("Open", OS.get_system_dir(OS.SYSTEM_DIR_DOWNLOADS), "", false, DisplayServer.FILE_DIALOG_MODE_OPEN_FILE, PackedStringArray(["*.txt;Text;text/plain"]), func(ok: bool, paths: PackedStringArray, _k: int): chosen.call_deferred(ok, paths))
		3: DisplayServer.clipboard_set(t.write(w)); tell("COPIED. IT CAN BE PASTED INTO A NOTE OR A MAIL.")
		4: take(DisplayServer.clipboard_get(), "THERE ARE NO SETTINGS IN WHAT WAS COPIED.")
		5:
			if ask_ <= 0.0: ask_ = 4.0; tell("PRESS ONCE MORE: ALL SLIDERS GO BACK TO THE STANDARD OF THE GAME.", 4.0); return
			ask_ = 0.0; t.standard(); if FileAccess.file_exists("res://tuning.txt"): t.read(FileAccess.get_file_as_string("res://tuning.txt"))
			t.use(); tell("BACK TO THE FIRST STANDARD. PRESS SAVE TO KEEP IT.")
func chosen(ok: bool, paths: PackedStringArray) -> void:
	if not ok or paths.is_empty(): tell("NO FILE CHOSEN."); return
	var f := FileAccess.open(paths[0], FileAccess.READ); if f == null: tell("ANDROID DOES NOT LET THE GAME READ THAT FILE. OPEN IT YOURSELF - COPY THE TEXT - THEN PRESS PASTE TEXT.", 20.0); return
	take(f.get_as_text(), "THERE ARE NO SETTINGS IN THIS FILE.")
func take(text: String, none: String) -> void:
	var t := tune(); var more := 0
	if text.length() < 2000000 and "move =" in text: more += h.moves.take(text); h.moves.keep()
	if text.length() < 2000000 and "scene =" in text: more += h.scenes.take(text); h.scenes.keep()
	if text.length() > 60000 and more == 0 or t.read(text) == 0:
		tell(none if more == 0 else "TAKEN OVER AND SAVED: MOVES OR SCENES OF THE EDITORS."); return
	t.use(); if t.view >= 0: view(t.view)
	tell(("TAKEN OVER AND SAVED: " if t.save(h.play.view) else "TAKEN OVER: ") + "THIS IS THE STANDARD OF THE GAME NOW.")
func slide(k: String, x: float, i: int) -> void:
	var q: Array = tune().LIST[k]; var r := track(row(i)); set_(k, lerpf(q[2], q[3], clampf((x - r.position.x - 12) / (r.size.x - 24), 0.0, 1.0)))
func logic(k: String) -> void: h.set_[k] = not h.set_.get(k, false); h.keep(); tune().think(); h.play.gala.tell(); h.play.sound("click", -10.0)
func flip(k: String) -> void:
	if not h.set_.get(whole(), false): tell("%s IS ON CLASSIC. SET IT TO NEW FIRST." % ("PLAYER LOGIC" if whole() == "logic" else "PRESENTATION"), 4.0); return
	set_(k, 0.0 if tune().v[k] > 0.5 else 1.0); h.play.sound("click", -10.0)
# for trying it out: the one with the puck goes down, or the one you have
func knock() -> void:
	var r: RefCounted = h.play.r; var i: int = r.holder(); if i < 0 or r.role(i) == 0: i = r.you()
	if h.play.paused: tell("FROZEN - PRESS GO ON FIRST.", 3.0)
	else: r.knock(i, Vector2.from_angle(randf() * TAU), randf_range(9.0, 18.0))
func nudge(k: String, d: float) -> void:
	if k == "knock": knock(); return
	if k in ["logic", "gala"]: logic(k); return
	if switches(): flip(k); return
	if k == "view": view((h.play.view + int(d) + tune().VIEWS.size()) % tune().VIEWS.size()); return
	var q: Array = tune().LIST[k]; set_(k, tune().v[k] + d * maxf(q[5], snappedf((q[3] - q[2]) / 60.0, q[5])))
# true: the event was for the board
func input(e: InputEvent) -> bool:
	if e is InputEventScreenTouch:
		if not e.pressed: var had := hold.has(e.index); hold.erase(e.index); return had
		var b := box(); var p: Vector2 = e.position
		if not b.has_point(p):
			if h.play.paused: hold[e.index] = "orbit"; return true
			return p.x > h.size.x * 0.5 and not small_
		hold[e.index] = ""
		if small_: small_ = false; return true
		if p.y < b.position.y + 132: for i in last() + 1: if tab(i).grow(2).has_point(p): page = i; row_ = 0; ask_ = 0.0; h.play.sound("click", -14.0)
		if p.y < b.position.y + 132: return true
		for i in 3: if foot(i).grow(6).has_point(p): bottom(i); return true
		var n := names()
		for i in maxi(n.size(), 6 if page == last() else 0):
			var r := row(i); if not r.has_point(p): continue
			row_ = i; if page == last(): file(i); return true
			if n[i] == "knock": knock(); return true
			if switches(): nudge(n[i], 1.0); return true
			if p.x < r.position.x + 50 and p.y > r.position.y + r.size.y * 0.42: nudge(n[i], -1.0)
			elif p.x > r.end.x - 50 and p.y > r.position.y + r.size.y * 0.42: nudge(n[i], 1.0)
			elif n[i] == "view": nudge("view", 1.0)
			elif p.y < r.position.y + r.size.y * 0.42:
				if p.x > r.end.x - 130: set_(n[i], tune().LIST[n[i]][4])
			else: hold[e.index] = n[i]; slide(n[i], p.x, i)
		return true
	if e is InputEventScreenDrag and hold.has(e.index):
		if hold[e.index] == "orbit": set_("turn", wrapf(tune().v.turn - e.relative.x * 0.25, -180.0, 180.0)); tune().v.high = clampf(tune().v.high + e.relative.y * 0.03, -11.0, 12.0)
		elif hold[e.index] != "": slide(hold[e.index], e.position.x, names().find(hold[e.index]))
		return true
	if e is InputEventJoypadButton and e.pressed:
		match e.button_index:
			JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_SHOULDER: page = (page + (1 if e.button_index == JOY_BUTTON_RIGHT_SHOULDER else last())) % (last() + 1); row_ = 0
			JOY_BUTTON_DPAD_UP: row_ = maxi(0, row_ - 1)
			JOY_BUTTON_DPAD_DOWN: row_ = mini((6 if page == last() else names().size()) - 1, row_ + 1)
			JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_DPAD_RIGHT:
				if page < last(): nudge(names()[row_], 1.0 if e.button_index == JOY_BUTTON_DPAD_RIGHT else -1.0)
				else: file(row_)
			JOY_BUTTON_Y: bottom(0)
			JOY_BUTTON_BACK: bottom(1)
			JOY_BUTTON_START: bottom(2)
			_: return false
		return true
	if e.is_action_pressed("ui_cancel"): bottom(2); return true
	return false
func bottom(i: int) -> void:
	h.play.sound("click", -10.0)
	match i:
		0: h.play.paused = not h.play.paused
		1: small_ = not small_
		2: open(false)
func draw(dt: float) -> void:
	said_t -= dt; ask_ -= dt; var b := box(); var navy: Color = h.NAVY; h.board(b, 6 if small_ else 9)
	if small_: h.say("DEBUG", b.get_center(), 30, navy); return
	for i in last() + 1: var q := tab(i); h.draw_rect(q, h.BLUE if i == page else Color("dfe8f4")); h.say(tune().PAGES[i], q.get_center(), 18, h.WHITE if i == page else navy)
	var n := names()
	if page == last():
		for i in 6: var q := row(i); q.size.y = minf(q.size.y, 56.0); h.draw_rect(q, h.YELLOW if i == row_ and h.pad else (h.BLUE if i < 3 else Color("dfe8f4"))); h.say(FILES[i], q.get_center(), 27, navy if i > 2 or i == row_ and h.pad else h.WHITE)
	for i in n.size():
		var q := row(i); var k: String = n[i]; if i % 2 == 0: h.draw_rect(q, Color("e6edf6"))
		if i == row_ and h.pad: h.draw_rect(Rect2(q.position, Vector2(5, q.size.y)), h.RED)
		if k == "knock": var w := q.grow(-6); h.draw_rect(w, h.YELLOW if i == row_ and h.pad else h.RED); h.say("KNOCK ONE OVER", w.get_center(), 27, navy if i == row_ and h.pad else h.WHITE); continue
		if k in ["logic", "gala"]: var w := q.grow(-2); var new_: bool = h.set_.get(k, false); h.draw_rect(w, h.BLUE if new_ else h.RED); h.say("%s:  %s" % ["PLAYER LOGIC" if k == "logic" else "PRESENTATION", "NEW" if new_ else "CLASSIC"], w.get_center(), 27, h.YELLOW); continue
		if switches():
			var yes: bool = tune().v[k] > 0.5; var w := Rect2(q.end.x - 74, q.position.y + 4, 66, q.size.y - 8); var live: bool = h.set_.get(whole(), false); h.say(tune().LIST[k][1], Vector2(q.position.x + 12, q.get_center().y), 23, navy if live else Color("8b97a8"), -1); h.draw_rect(w, Color("b9c4d2") if not live else (Color("2f9e52") if yes else h.RED)); h.say("ON" if yes else "OFF", w.get_center(), 24, h.WHITE); continue
		var y := q.position.y + q.size.y * 0.27; var t := track(q); h.say("POINT OF VIEW" if k == "view" else tune().LIST[k][1], Vector2(q.position.x + 12, y), 21, navy, -1)
		for s in 2: var c := Rect2(q.position.x + 6 if s == 0 else q.end.x - 44, t.position.y, 38, t.size.y); h.draw_rect(c, h.BLUE); h.say(("<" if s == 0 else ">") if k == "view" else ("-" if s == 0 else "+"), c.get_center(), 26, h.WHITE)
		if k == "view": h.draw_rect(t, navy); h.say(tune().VIEWS[h.play.view], t.get_center(), 25, h.YELLOW); continue
		var l: Array = tune().LIST[k]; var x: float = tune().v[k]; var std := is_equal_approx(x, l[4]); var u: float = inverse_lerp(l[2], l[3], x); var z: float = inverse_lerp(l[2], l[3], l[4]); var mid := t.get_center().y
		h.say(("ON" if x > 0.5 else "OFF") if l[5] == 1.0 and l[3] == 1.0 else String.num(x, 2), Vector2(q.end.x - 12, y), 24, navy if std else h.RED, 1)
		h.draw_rect(Rect2(t.position.x + 12, mid - 3, t.size.x - 24, 6), Color("9fb0c6")); h.draw_rect(Rect2(t.position.x + 11 + z * (t.size.x - 24), mid - 9, 2, 18), navy); h.draw_circle(Vector2(t.position.x + 12 + u * (t.size.x - 24), mid), 12, navy); h.draw_circle(Vector2(t.position.x + 12 + u * (t.size.x - 24), mid), 9, h.RED if not std else h.YELLOW)
	if tune().PAGES[page] == "GOALIES": # what the numbers mean, as measured over many matches
		var y := row(0).end.y + 34; for l in [["0", "ABOUT THREE TIMES THE GOALS"], ["0.5", "ABOUT TWICE THE GOALS"], ["1", "AS IT HAS ALWAYS BEEN"], ["2", "LESS THAN HALF THE GOALS"]]: h.say(l[0], Vector2(b.position.x + 64, y), 24, h.RED, 1); h.say(l[1], Vector2(b.position.x + 82, y), 22, navy, -1); y += 36
	for i in 3: var q := foot(i); h.draw_rect(q, navy if i > 0 or not h.play.paused else h.RED); h.say([("GO ON" if h.play.paused else "FREEZE"), "HIDE", "CLOSE"][i], q.get_center(), 26, h.WHITE)
	if switches() and whole() == "logic" and said_t <= 0.0: # what both teams are up to
		for t in 2: var w := Rect2(22, 92 + t * 42, 470, 36); h.draw_rect(w.grow(3), navy); h.draw_rect(w, h.WHITE); h.draw_rect(Rect2(w.position, Vector2(78, 36)), [h.BLUE, h.RED][t]); h.say(["BLUE", "RED"][t], w.position + Vector2(39, 18), 24, h.WHITE); h.say(h.play.r.plan(t).to_upper(), w.position + Vector2(92, 18), 23, navy, -1)
	if said_t > 0.0: # in lines, over the picture
		var lines := []; var line := ""
		for w in said.to_upper().split(" "):
			if h.small.get_string_size(line + " " + w, HORIZONTAL_ALIGNMENT_LEFT, -1, 23).x > 560 and line != "": lines.append(line); line = w
			else: line = (line + " " + w).strip_edges()
		lines.append(line); var q := Rect2(b.position.x - 640, h.size.y - 40 - lines.size() * 30, 616, 24 + lines.size() * 30); h.draw_rect(q.grow(3), navy); h.draw_rect(q, h.YELLOW); for i in lines.size(): h.say(lines[i], Vector2(q.get_center().x, q.position.y + 27 + i * 30), 23, navy)
