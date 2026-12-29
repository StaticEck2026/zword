extends RefCounted
# What the two editors have in common: buttons, time line, camera, undo, files. The match waits aside meanwhile.
var h: Control # the hud
var hits := [] # what was painted last and can be pressed: [where, name, number]
var fingers := {} # finger -> where it is
var mode := "" # what the finger does: orbit, time, slide, dot
var lead := -1 # the finger that does it
var began := Vector2.ZERO
var moved := false
var held_ := 0.0
var f := 0.0 # the frame that is shown
var playing := false
var slow := 0
const SPEEDS := [["SPEED 1", 1.0], ["SPEED 1/2", 0.5], ["SPEED 1/4", 0.25], ["SPEED 1/10", 0.1]]
var yaw := 0.6
var pitch := 0.25
var dist := 4.0
var mid := Vector3.ZERO
var over := "" # a sheet over everything: files, list
var top := 0
var said := ""
var said_t := 0.0
var ask_ := 0.0
var asked := ""
var past := [] # texts to go back to
var pen: LineEdit
var pen_done: Callable
var wide_ := 380.0
const FILES := [["export", "EXPORT A TEXT FILE", "INTO YOUR DOWNLOADS"], ["import", "OPEN A TEXT FILE", "ONE YOU EXPORTED OR WERE SENT"], ["copy_", "COPY AS TEXT", "FOR A NOTE OR A MAIL"], ["paste_", "PASTE TEXT", "WHAT WAS COPIED LAST"], ["first", "THE FIRST ONES AGAIN", "AS THE GAME CAME"], ["close", "BACK", ""]]

func play() -> Node3D: return h.play
func r() -> RefCounted: return h.play.r
func cam() -> Camera3D: return h.play.get_parent().cam
func length() -> int: return 60
func frame() -> int: return clampi(roundi(f), 0, length())
func tell(t: String, sec := 6.0) -> void: said = t; said_t = sec
func open() -> void:
	h.page = ""; h.studio = self; hits = []; fingers = {}; mode = ""; over = ""; playing = false; past = []; f = 0.0; said_t = 0.0; h.summary(false); h.strip_t = 0.0; h.show_ = 0.0
	r().aside(true); play().fit(); play().boxing = []; play().settle()
func shut() -> void:
	pen_down(); playing = false; keep(); r().aside(false); h.studio = null; play().fit(); play().settle(); play().fly = []; cam().near = 0.1
	h.menu = true; h.play.paused = true; h.page = "make"; h.list(); h.line = 0
func keep() -> void: pass # writes everything down
func text() -> String: return ""
func take(_t: String) -> int: return 0
func press(_id: String, _n: int, _at: Vector2) -> void: pass
func touch(_at: Vector2) -> bool: return false # a finger on the picture: true, if it took hold of something
func pull(_at: Vector2) -> void: pass
func tap(_at: Vector2) -> void: pass
func let_go() -> void: pass
func slide(_id: String, _n: int, _k: float) -> void: pass
func remember() -> void:
	var t := text(); if past.is_empty() or past[-1] != t: past.append(t)
	if past.size() > 60: past.pop_front()
func back() -> void:
	var now := text()
	while not past.is_empty():
		var t: String = past.pop_back(); if t != now: restore(t); return
	tell("THERE IS NOTHING TO UNDO.", 2.0)
func restore(t: String) -> void: take(t)
func sure(what: String, t: String) -> bool: # has to be pressed twice
	if asked == what and ask_ > 0.0: ask_ = 0.0; said_t = 0.0; return true
	asked = what; ask_ = 4.0; tell(t, 4.0); return false

# ---------------------------------------------------------------- time and camera
func run(dt: float) -> void:
	held_ += dt; said_t -= dt; ask_ -= dt
	if playing: f += dt * 60.0 * SPEEDS[slow][1]
func look(_dt: float) -> void: put(yaw, pitch, dist, mid, 40.0)
func put(y: float, p: float, d: float, m: Vector3, fov: float) -> void:
	var c := cam(); var a := Vector3(cos(y) * cos(p), sin(p), sin(y) * cos(p)); c.fov = fov; c.position = m + a * d; c.position.y = maxf(c.position.y, 0.12); c.near = maxf(0.05, d - 6.0) if p > 1.3 else 0.08
	if p > 1.3: c.basis = Basis.looking_at(-a, Vector3(-cos(y), 0, -sin(y)))
	else: c.look_at(m)
	# what is covered by the boards at the side does not count: the middle of the free part is the middle
	c.h_offset = d * tan(deg_to_rad(fov) * 0.5) * (wide_ / h.size.y); c.v_offset = -d * tan(deg_to_rad(fov) * 0.5) * (0.17 if p < 1.3 else 0.08)
func world(at: Vector2, high := 0.0) -> Vector3: # where a finger points on the ice
	var c := cam(); var o := c.project_ray_origin(at); var d := c.project_ray_normal(at); if d.y > -0.01: return Vector3.INF
	return o + d * ((high - o.y) / d.y)
func seen(p: Vector3) -> Vector2: return Vector2(-9999, -9999) if cam().is_position_behind(p) else cam().unproject_position(p)

# ---------------------------------------------------------------- finger, controller, keys
func input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed:
			if pen != null: if pen.get_global_rect().has_point(e.position): return
			else: pen_down()
			fingers[e.index] = e.position; if fingers.size() > 1: if mode in ["orbit", "tap"]: mode = "pinch"
			if fingers.size() > 1: return
			lead = e.index; began = e.position; moved = false; held_ = 0.0
			for i in range(hits.size() - 1, -1, -1):
				var q: Array = hits[i]; if not q[0].has_point(e.position): continue
				play().sound("click", -14.0)
				if q[1] == "time": mode = "time"; playing = false; scrub(e.position); return
				if q[1].begins_with("s:"): remember(); mode = q[1]; move_slide(q, e.position); return
				mode = "button"; if q[1] != "": do_(q[1], q[2], e.position)
				return
			if over != "": over = ""; return
			mode = "dot" if touch(e.position) else "tap"
		else:
			fingers.erase(e.index); if e.index != lead: return
			var was := mode; mode = ""; if was == "tap" and not moved and held_ < 0.5: tap(e.position)
			elif was == "dot" or was.begins_with("s:"): let_go()
			lead = -1
	elif e is InputEventScreenDrag:
		var was: Vector2 = fingers.get(e.index, e.position); fingers[e.index] = e.position; if e.position.distance_to(began) > 12.0: moved = true
		if over == "list" and mode == "button": return
		if mode == "pinch" and fingers.size() >= 2:
			var k: Array = fingers.keys(); var o: Vector2 = fingers[k[1] if e.index == k[0] else k[0]]; var a := was.distance_to(o); var b: float = e.position.distance_to(o); if a > 20.0 and b > 20.0: zoom(a / b)
			shift((e.position - was) * 0.5); return
		if e.index != lead: return
		if mode == "tap" and moved: mode = "orbit"
		if mode == "time": scrub(e.position)
		elif mode == "dot": pull(e.position)
		elif mode == "orbit": orbit(e.position - was)
		elif mode.begins_with("s:"): for q in hits: if q[1] == mode: move_slide(q, e.position); break
	elif e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]: zoom(0.9 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1.1)
	elif pen != null: if e.is_action_pressed("ui_cancel"): pen_down()
	elif e.is_action_pressed("ui_cancel"): escape()
	elif e.is_action_pressed("ui_left", true): do_("step", -1, Vector2.ZERO)
	elif e.is_action_pressed("ui_right", true): do_("step", 1, Vector2.ZERO)
	elif e.is_action_pressed("ui_accept"): do_("play", 0, Vector2.ZERO)
func escape() -> void:
	if over != "": over = ""
	else: shut()
func orbit(d: Vector2) -> void: yaw = wrapf(yaw + d.x * 0.007, -PI, PI); pitch = clampf(pitch + d.y * 0.006, 0.02, 1.25)
func zoom(k: float) -> void: dist = clampf(dist * k, 1.2, 85.0)
func shift(d: Vector2) -> void: var c := cam(); var k := dist * 0.0011; mid -= (c.basis.x * d.x - c.basis.y * d.y) * k; mid.y = clampf(mid.y, 0.0, 2.5); mid.x = clampf(mid.x, -31.0, 31.0); mid.z = clampf(mid.z, -16.0, 16.0)
func move_slide(q: Array, at: Vector2) -> void: slide(q[1].substr(2), q[2], clampf((at.x - q[0].position.x - 10.0) / (q[0].size.x - 20.0), 0.0, 1.0))
func do_(id: String, n: int, at: Vector2) -> void:
	match id:
		"play":
			playing = not playing
			if playing and frame() >= length(): f = 0.0
		"step": playing = false; f = clampf(frame() + n, 0, length())
		"slow": slow = (slow + 1) % SPEEDS.size()
		"undo": pen_down(); back()
		"done": shut()
		"files": over = "" if over == "files" else "files"
		"close": over = ""
		"more": top = maxi(top + n, 0)
		"export":
			var p := export_(); over = ""
			if p != "": tell("WRITTEN: " + p, 25.0)
			else: DisplayServer.clipboard_set(whole()); tell("NO FILE COULD BE WRITTEN HERE. THE TEXT IS COPIED INSTEAD: PASTE IT INTO A NOTE OR A MAIL.", 15.0)
		"import":
			over = ""; if not DisplayServer.has_feature(DisplayServer.FEATURE_NATIVE_DIALOG_FILE): tell("NO FILE WINDOW ON THIS DEVICE. OPEN THE FILE ELSEWHERE - COPY THE TEXT - THEN PRESS PASTE TEXT.", 15.0); return
			DisplayServer.file_dialog_show("Open", OS.get_system_dir(OS.SYSTEM_DIR_DOWNLOADS), "", false, DisplayServer.FILE_DIALOG_MODE_OPEN_FILE, PackedStringArray(["*.txt;Text;text/plain"]), func(ok: bool, paths: PackedStringArray, _k: int): chosen.call_deferred(ok, paths))
		"copy_": DisplayServer.clipboard_set(whole()); over = ""; tell("COPIED. IT CAN BE PASTED INTO A NOTE OR A MAIL.")
		"paste_": over = ""; bring(DisplayServer.clipboard_get(), "THERE IS NOTHING FOR THIS EDITOR IN WHAT WAS COPIED.")
		"first": if sure("first", "PRESS ONCE MORE: EVERYTHING HERE GOES BACK TO HOW THE GAME CAME."): remember(); first(); over = ""; tell("AS THE GAME CAME. UNDO BRINGS YOURS BACK.")
		_: press(id, n, at)
func first() -> void: pass
func whole() -> String: return text()
func called() -> String: return "rink3d"
func export_() -> String:
	var t: Node = play().tune
	for dir: String in t.folders if not t.folders.is_empty() else [OS.get_system_dir(OS.SYSTEM_DIR_DOWNLOADS), OS.get_system_dir(OS.SYSTEM_DIR_DOCUMENTS)]:
		if dir == "": continue
		var p := dir.path_join("%s-%s.txt" % [called(), Time.get_datetime_string_from_system().replace(":", "").replace("T", "-")]); var o := FileAccess.open(p, FileAccess.WRITE)
		if o == null: continue
		o.store_string(whole()); o.close(); if FileAccess.file_exists(p): return p
	return ""
func chosen(ok: bool, paths: PackedStringArray) -> void:
	if not ok or paths.is_empty(): tell("NO FILE CHOSEN."); return
	var o := FileAccess.open(paths[0], FileAccess.READ); if o == null: tell("ANDROID DOES NOT LET THE GAME READ THAT FILE. OPEN IT YOURSELF - COPY THE TEXT - THEN PRESS PASTE TEXT.", 15.0); return
	bring(o.get_as_text(), "THERE IS NOTHING FOR THIS EDITOR IN THIS FILE.")
func bring(t: String, none: String) -> void:
	remember(); var n := 0 if t.length() > 2000000 else take(t); if n > 0: keep(); tell("TAKEN OVER AND SAVED: %d LINES." % n)
	else: tell(none)

# ---------------------------------------------------------------- writing
func write(t: String, q: Rect2, done: Callable) -> void:
	pen_down(); pen_done = done; pen = LineEdit.new(); pen.text = t; pen.max_length = 28; pen.position = q.position; pen.size = q.size; pen.add_theme_font_override("font", h.small); pen.add_theme_font_size_override("font_size", 26); pen.add_theme_color_override("font_color", h.NAVY); pen.add_theme_color_override("caret_color", h.RED); pen.caret_blink = true
	for s in ["normal", "focus"]: var b := StyleBoxFlat.new(); b.bg_color = Color("fff6cf"); b.border_color = h.RED; b.set_border_width_all(3); b.content_margin_left = 10; b.content_margin_right = 10; pen.add_theme_stylebox_override(s, b)
	h.add_child(pen); pen.grab_focus(); pen.select_all(); pen.text_submitted.connect(func(_t): pen_down.call_deferred())
func lines() -> bool: return false # whether skates leave lines just now
func pen_down() -> void:
	if pen == null: return
	var t := pen.text; pen.queue_free(); pen = null; pen_done.call(t); if DisplayServer.has_feature(DisplayServer.FEATURE_VIRTUAL_KEYBOARD): DisplayServer.virtual_keyboard_hide()

# ---------------------------------------------------------------- painting
func cut(t: String, px: float, w: float) -> String:
	if h.small.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px)).x <= w: return t
	while t.length() > 1 and h.small.get_string_size(t + "..", HORIZONTAL_ALIGNMENT_LEFT, -1, int(px)).x > w: t = t.left(-1)
	return t.strip_edges() + ".."
func btn(q: Rect2, t: String, id: String, n := 0, c: Color = h.BLUE, px := 20.0) -> void:
	var light: bool = c == h.YELLOW or c == h.WHITE; h.draw_rect(q.grow(2), h.NAVY); h.draw_rect(q, c); h.draw_rect(Rect2(q.position, Vector2(q.size.x, 3)), Color(1, 1, 1, 0.22)); h.say(cut(t, px, q.size.x - 8), q.get_center(), px, h.NAVY if light else h.WHITE); hits.append([q, id, n])
func plate(q: Rect2) -> void: h.board(q, 7); hits.append([q.grow(6), "", 0])
func bar(q: Rect2, id: String, n: int, k: float, zero: float) -> void: # a slider: how far, and where nothing is changed
	h.draw_rect(q, Color("cdd8e6")); var x := q.position.x + 10 + (q.size.x - 20) * clampf(k, 0, 1); var o := q.position.x + 10 + (q.size.x - 20) * zero; h.draw_rect(Rect2(minf(x, o), q.position.y + 5, absf(x - o), q.size.y - 10), h.BLUE); h.draw_rect(Rect2(o - 1, q.position.y, 2, q.size.y), h.NAVY); h.draw_rect(Rect2(x - 7, q.position.y - 2, 14, q.size.y + 4), h.NAVY); h.draw_rect(Rect2(x - 5, q.position.y, 10, q.size.y), h.YELLOW); hits.append([q.grow_individual(0, 5, 0, 5), "s:" + id, n])
func panel() -> Rect2: return Rect2(h.size.x - wide_ - 10, 78, wide_, h.size.y - 78 - 158)
func line() -> Rect2: return Rect2(20, h.size.y - 82, h.size.x - 40, 64)
func x_of(k: float) -> float: var q := line(); return q.position.x + 16 + (q.size.x - 32) * k / maxf(length(), 1)
func near_marks() -> Array: return [] # frames the finger likes to stop at
func scrub(at: Vector2) -> void:
	var q := line(); f = clampf(roundf((at.x - q.position.x - 16) / (q.size.x - 32) * length()), 0, length()); if not moved: for k in near_marks(): if absf(x_of(k) - at.x) < 11.0: f = k
func ruler() -> void:
	var q := line(); h.draw_rect(q.grow(4), h.NAVY); h.draw_rect(q, Color("eef3f9")); hits.append([q.grow_individual(8, 6, 8, 14), "time", 0]); var n := length(); var s := 10 if n <= 240 else (30 if n <= 700 else 60)
	for i in n + 1:
		if i % s != 0 and not (n <= 90 and true): continue
		var big: bool = i % (s * (1 if n <= 90 else 2)) == 0 or i % s == 0 and n <= 90; var x := x_of(i); h.draw_rect(Rect2(x, q.position.y + (4 if big else 8), 1.5 if big else 1.0, 12 if big else 6), Color("8fa1b8"))
		if big: h.say(str(i), Vector2(x, q.position.y + 24), 14, Color("5d6f88"))
func hand() -> void: # where one is
	var q := line(); var x := x_of(f); h.draw_rect(Rect2(x - 2, q.position.y - 8, 4, q.size.y + 12), h.RED); var w := Rect2(x - 24, q.position.y - 14, 48, 22); h.draw_rect(w.grow(2), h.NAVY); h.draw_rect(w, h.RED); h.say(str(frame()), w.get_center(), 18, h.WHITE)
func transport(x: float) -> float: # play and single steps; returns where there is room again
	var y: float = h.size.y - 146; btn(Rect2(x, y, 104, 46), "STOP" if playing else "PLAY", "play", 0, h.RED if playing else Color("1b8f5a"), 24); x += 110
	for q in [["-10", -10], ["-1", -1], ["+1", 1], ["+10", 10]]: btn(Rect2(x, y, 54, 46), q[0], "step", q[1], h.NAVY, 22); x += 60
	btn(Rect2(x, y, 122, 46), SPEEDS[slow][0], "slow", 0, h.NAVY, 18); return x + 128
func say_it() -> void:
	if said_t <= 0.0: return
	var t := cut(said.to_upper(), 21, h.size.x - wide_ - 90); var w: float = h.small.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x + 30; var q := Rect2(20, h.size.y - 196, w, 36); h.draw_rect(q.grow(3), h.NAVY); h.draw_rect(q, h.YELLOW); h.say(t, q.get_center(), 21, h.NAVY)
func file_sheet(title: String) -> void:
	h.draw_rect(Rect2(Vector2.ZERO, h.size), Color(0.03, 0.06, 0.16, 0.62)); hits.append([Rect2(Vector2.ZERO, h.size), "close", 0]); var b := Rect2(h.size.x / 2 - 340, h.size.y / 2 - 250, 680, 500); h.board(b, 12); hits.append([b, "", 0]); h.say(title, Vector2(h.size.x / 2, b.position.y + 46), 38, h.RED)
	for i in FILES.size(): var q := Rect2(b.position.x + 30, b.position.y + 84 + i * 66, 620, 56); btn(q, "", FILES[i][0], 0, h.BLUE if i < 4 else (h.RED if i == 4 else Color("1b8f5a"))); h.say(FILES[i][1], Vector2(q.position.x + 18, q.get_center().y), 25, h.WHITE, -1); h.say(FILES[i][2], Vector2(q.end.x - 16, q.get_center().y), 17, h.ICE, 1)
func top_bar(name_: String, id: String, more: Array) -> void: # back and forth, the name, at the right undo, files, done
	btn(Rect2(16, 16, 48, 50), "<", "next", -1, h.NAVY, 30); var w := minf(430.0, h.size.x - 850.0); var q := Rect2(70, 16, w, 50); btn(q, name_, id, 0, h.WHITE, 26); h.draw_rect(Rect2(q.position.x, q.end.y - 5, q.size.x, 5), h.YELLOW); btn(Rect2(76 + w, 16, 48, 50), ">", "next", 1, h.NAVY, 30)
	var x: float = h.size.x - 16; for k in [["DONE", "done", Color("1b8f5a"), 104], ["FILES", "files", h.BLUE, 104], ["UNDO", "undo", h.NAVY if not past.is_empty() else Color("6c7890"), 96]] + more: x -= k[3]; btn(Rect2(x, 16, k[3], 50), k[0], k[1], 0, k[2], 21); x -= 6
func draw() -> void: pass
