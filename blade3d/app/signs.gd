extends RefCounted
# The editor for the LED boards: the list on the left, everything about one text on the right, on top how it looks.
var h: Control # the hud
var at := 0 # the text that is open
var top := 0 # the first one in the list that is seen
var hold := -1
var from_ := 0.0
var moved := false
var pen: LineEdit
var which := "" # what is being written: text, small
var ask_ := 0.0
var said := ""
var said_t := 0.0
var line := 0 # for a controller
var show_: ColorRect
const SEEN := 10
const KEYS := ["text", "small", "anim", "col", "pic", "sec", "on"]
const NAMES := {"text": "BIG TEXT", "small": "SMALL TEXT", "anim": "ANIMATION", "col": "COLOUR", "pic": "PICTURE", "sec": "SECONDS", "on": "IS SHOWN"}
const DO := ["NEW TEXT", "COPY", "UP", "DOWN", "DELETE"]
const FILES := ["EXPORT FILE", "OPEN FILE", "FIRST TEXTS", "DONE"]
func leds() -> Node3D: return h.play.leds
func ad() -> Dictionary: return leds().ads[at]
func box() -> Rect2: return Rect2(h.size.x / 2 - 600, h.size.y / 2 - 344, 1200, 688)
func screen() -> Rect2: var b := box(); return Rect2(b.position.x + 24, b.position.y + 66, b.size.x - 48, 42)
func row(i: int) -> Rect2: var b := box(); return Rect2(b.position.x + 24, b.position.y + 128 + i * 45, 470, 42)
func arrow(i: int) -> Rect2: var b := box(); return Rect2(b.position.x + 24 + i * 239, b.position.y + 582, 231, 40)
func field(i: int) -> Rect2: var b := box(); return Rect2(b.position.x + 520, b.position.y + 128 + i * 57, 656, 51)
func do_(i: int) -> Rect2: var b := box(); return Rect2(b.position.x + 520 + i * 132.5, b.position.y + 536, 126, 50)
func file(i: int) -> Rect2: var b := box(); return Rect2(b.position.x + 520 + i * 165.5, b.position.y + 602, 159, 50)
func tell(t: String, sec := 7.0) -> void: said = t; said_t = sec
func open() -> void:
	at = 0; top = 0; line = 0; said_t = 0.0; ask_ = 0.0; which = ""; leds().try_ = 0; leds().try_t = 0.0
	if show_ == null: show_ = ColorRect.new(); show_.mouse_filter = Control.MOUSE_FILTER_IGNORE; var m := ShaderMaterial.new(); m.shader = Shader.new(); m.shader.code = "shader_type canvas_item;\n#include \"res://led.gdshaderinc\"\nuniform sampler2D pic : filter_linear; uniform int kind; uniform float p; void fragment(){ vec2 d = UV * LED; vec4 q = led_at(d, kind, p); float row = q.z > 0.5 ? 9.0 : 8.0; vec3 c = texture(pic, vec2(q.x / LED.x, (row * LED.y + clamp(q.y, 0.5, 47.5)) / (LED.y * 10.0))).rgb; COLOR = vec4(mix(c, vec3(1.0), q.w * 0.85), 1.0); }"; m.set_shader_parameter("pic", leds().box.get_texture()); show_.material = m; h.add_child(show_)
	show_.visible = true
func shut() -> void: write_down(); leds().try_ = -1; show_.visible = false; leds().keep(); leds().restart(); h.page = "make"; h.list(); h.line = 0; for i in h.rows.size(): if h.rows[i][0] == "signs": h.line = i
func change() -> void: leds().keep()
func pick(i: int) -> void: write_down(); at = clampi(i, 0, leds().ads.size() - 1); top = clampi(top, maxi(0, at - SEEN + 1), at); leds().try_ = at; leds().try_t = 0.0; ask_ = 0.0
# ---------------------------------------------------------------- writing
func write(k: String) -> void:
	write_down(); which = k; var q := field(KEYS.find(k)); pen = LineEdit.new(); pen.text = ad()[k]; pen.max_length = 90; pen.position = q.position + Vector2(168, 4); pen.size = Vector2(q.size.x - 172, q.size.y - 8); pen.add_theme_font_override("font", h.small); pen.add_theme_font_size_override("font_size", 25); pen.add_theme_color_override("font_color", h.NAVY); pen.add_theme_color_override("caret_color", h.RED); pen.caret_blink = true; pen.context_menu_enabled = false
	for s in ["normal", "focus"]: var b := StyleBoxFlat.new(); b.bg_color = Color("fff6cf"); b.border_color = h.RED; b.set_border_width_all(3); b.content_margin_left = 10; b.content_margin_right = 10; pen.add_theme_stylebox_override(s, b)
	h.add_child(pen); pen.grab_focus(); pen.caret_column = pen.text.length(); pen.text_changed.connect(func(t: String): ad()[k] = leds().clean(t)); pen.text_submitted.connect(func(_t): write_down.call_deferred())
func write_down() -> void:
	if pen == null: return
	var t: String = leds().clean(pen.text); var o: String = "small" if which == "text" else "text"; if t == "" and ad()[o] == "": t = "NEW TEXT"
	ad()[which] = t; pen.queue_free(); pen = null; which = ""; DisplayServer.virtual_keyboard_hide() if DisplayServer.has_feature(DisplayServer.FEATURE_VIRTUAL_KEYBOARD) else null; leds().try_t = 0.0; change()
func step(k: String, d: int) -> void:
	var a := ad(); var l := leds()
	match k:
		"text", "small": write(k); return
		"anim": a.anim = posmod(a.anim + d, l.ANIMS.size())
		"col": var c: Array = l.COLOURS.keys(); a.col = c[posmod(c.find(a.col) + d, c.size())]
		"pic": a.pic = l.PICTURES[posmod(l.PICTURES.find(a.pic) + d, l.PICTURES.size())]
		"sec": a.sec = clampf(a.sec + d, 2.0, 30.0)
		"on": a.on = not a.on
	if k != "sec" and k != "on": l.try_t = 0.0
	change()
func act(i: int) -> void:
	var l: Array = leds().ads; write_down()
	match i:
		0, 1:
			if l.size() >= leds().MOST: tell("%d TEXTS ARE AS MANY AS IT TAKES." % leds().MOST); return
			var a: Dictionary = ad().duplicate(); if i == 0: a = {"on": true, "text": "NEW TEXT", "small": "", "anim": randi() % leds().ANIMS.size(), "col": "WHITE-BLUE", "pic": "PUCK", "sec": 6.0}
			l.insert(at + 1, a); pick(at + 1); change(); if i == 0: write("text")
		2: if at > 0: var a: Dictionary = l[at]; l.remove_at(at); l.insert(at - 1, a); pick(at - 1); change()
		3: if at < l.size() - 1: var a: Dictionary = l[at]; l.remove_at(at); l.insert(at + 1, a); pick(at + 1); change()
		4:
			if l.size() < 2: tell("ONE TEXT HAS TO STAY. SWITCH IT OFF INSTEAD."); return
			if ask_ <= 0.0: ask_ = 4.0; tell("PRESS DELETE ONCE MORE TO TAKE THIS TEXT AWAY.", 4.0); return
			l.remove_at(at); pick(mini(at, l.size() - 1)); change(); said_t = 0.0
func files(i: int) -> void:
	write_down(); var lab: RefCounted = h.lab
	match i:
		0: lab.file(1); tell(lab.said, 30.0)
		1: lab.file(2); if lab.said.begins_with("NO FILE WINDOW"): tell(lab.said, 20.0)
		2:
			if ask_ > -1.0 and ask_ <= 0.0 or not said.begins_with("PRESS FIRST"): ask_ = 4.0; tell("PRESS FIRST TEXTS ONCE MORE: YOUR TEXTS ARE REPLACED BY THE FIRST ONES.", 4.0); return
			leds().first(); pick(0); change(); tell("THE FIRST TEXTS ARE BACK.")
		3: shut()
# ---------------------------------------------------------------- finger, controller, keys
func input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		var p: Vector2 = e.position
		if not e.pressed:
			if e.index == hold and not moved: for i in SEEN: if row(i).has_point(p) and top + i < leds().ads.size():
				if p.x > row(i).end.x - 62: leds().ads[top + i].on = not leds().ads[top + i].on; change()
				pick(top + i); h.play.sound("click", -14.0)
			if e.index == hold: hold = -1
			return
		if pen != null: if pen.get_rect().has_point(p): return
		h.play.sound("click", -14.0)
		if row(0).merge(row(SEEN - 1)).has_point(p): hold = e.index; from_ = p.y; moved = false; return
		for i in 2: if arrow(i).has_point(p): write_down(); top = clampi(top + (SEEN if i else -SEEN), 0, maxi(0, leds().ads.size() - SEEN)); return
		for i in KEYS.size():
			var q := field(i); if not q.has_point(p): continue
			line = i; step(KEYS[i], -1 if p.x < q.position.x + 226 and p.x > q.position.x + 160 and i > 1 else 1); return
		for i in 5: if do_(i).has_point(p): act(i); return
		for i in 4: if file(i).has_point(p): files(i); return
		if not box().has_point(p): if pen != null: write_down()
		return
	if e is InputEventScreenDrag and e.index == hold: if absf(e.position.y - from_) > 40.0: moved = true; top = clampi(top - int(signf(e.position.y - from_)), 0, maxi(0, leds().ads.size() - SEEN)); from_ = e.position.y
	if pen != null: if e.is_action_pressed("ui_cancel"): write_down(); h.get_viewport().set_input_as_handled()
	if pen != null or e is InputEventScreenDrag: return
	if e is InputEventJoypadButton and e.pressed and e.button_index in [JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_SHOULDER]: pick(at + (1 if e.button_index == JOY_BUTTON_RIGHT_SHOULDER else -1)); return
	var n := KEYS.size() + 9
	if e.is_action_pressed("ui_down"): line = (line + 1) % n
	elif e.is_action_pressed("ui_up"): line = (line + n - 1) % n
	elif e.is_action_pressed("ui_cancel"): shut()
	elif e.is_action_pressed("ui_left") or e.is_action_pressed("ui_right"): if line < KEYS.size() and line > 1: step(KEYS[line], 1 if e.is_action_pressed("ui_right") else -1)
	elif e.is_action_pressed("ui_accept"):
		if line < KEYS.size(): step(KEYS[line], 1)
		elif line < KEYS.size() + 5: act(line - KEYS.size())
		else: files(line - KEYS.size() - 5)
func cut(t: String, px: int, w: float) -> String:
	if h.small.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x <= w: return t
	while t.length() > 1 and h.small.get_string_size(t + "..", HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > w: t = t.left(-1)
	return t.strip_edges() + ".."
func draw(dt: float) -> void:
	said_t -= dt; ask_ -= dt; var l := leds(); var navy: Color = h.NAVY; at = clampi(at, 0, l.ads.size() - 1); l.try_ = at; var b := box(); h.draw_rect(Rect2(Vector2.ZERO, h.size), Color(0.03, 0.06, 0.16, 0.62)); h.board(b, 12)
	h.say("LED BOARDS", Vector2(b.position.x + 28, b.position.y + 40), 40, h.RED, -1); h.say("%d TEXTS, %d SHOWN" % [l.ads.size(), l.live().size()], Vector2(b.end.x - 28, b.position.y + 40), 25, navy, 1)
	var s := screen(); h.draw_rect(s.grow(5), Color("0b1020")); show_.position = s.position; show_.size = s.size; var a := ad(); var p: Array = l.part(a, l.try_t); show_.material.set_shader_parameter("kind", p[0]); show_.material.set_shader_parameter("p", p[1])
	for i in SEEN:
		var q := row(i); var k := top + i; if k >= l.ads.size(): break
		var d: Dictionary = l.ads[k]; var on := k == at; h.draw_rect(q, h.BLUE if on else (Color("e6edf6") if i % 2 == 0 else Color("f4f7fb"))); h.draw_rect(Rect2(q.position, Vector2(12, q.size.y)), Color(l.COLOURS[d.col][1] if d.col.begins_with("WHITE") or d.col == "ICE BLUE" else l.COLOURS[d.col][0])); h.say(cut(d.text + (" / " + d.small if d.small != "" else ""), 23, q.size.x - 96), Vector2(q.position.x + 24, q.get_center().y), 23, h.WHITE if on else (navy if d.on else Color("8793a6")), -1); h.say("ON" if d.on else "OFF", Vector2(q.end.x - 32, q.get_center().y), 22, h.YELLOW if on else (Color("2f9e52") if d.on else Color("8793a6")))
	for i in 2: var q := arrow(i); h.draw_rect(q, navy); h.say(["EARLIER", "MORE"][i], q.get_center(), 23, h.WHITE if (top > 0 if i == 0 else top + SEEN < l.ads.size()) else Color("6c7890"))
	for i in KEYS.size():
		var q := field(i); var k: String = KEYS[i]; if i % 2 == 0: h.draw_rect(q, Color("e6edf6"))
		if h.pad and line == i: h.draw_rect(Rect2(q.position, Vector2(6, q.size.y)), h.RED)
		h.say(NAMES[k], Vector2(q.position.x + 14, q.get_center().y), 20, navy, -1); var f := Rect2(q.position.x + 168, q.position.y + 5, q.size.x - 172, q.size.y - 10); if k == which: continue
		if i < 2: h.draw_rect(f, h.WHITE); h.draw_rect(f, Color("9fb0c6"), false, 2.0); h.say(cut(a[k], 25, f.size.x - 100) if a[k] != "" else "NOTHING", Vector2(f.position.x + 12, f.get_center().y), 25, navy if a[k] != "" else Color("9aa6b8"), -1); h.say("CHANGE", Vector2(f.end.x - 10, f.get_center().y), 17, h.BLUE, 1); continue
		var t: String = {"anim": l.ANIMS[a.anim], "col": a.col, "pic": a.pic, "sec": str(roundi(a.sec)), "on": "ON" if a.on else "OFF"}[k]; h.draw_rect(f, navy); for e in 2: var c := Rect2(f.position.x if e == 0 else f.end.x - 56, f.position.y, 56, f.size.y); h.draw_rect(c, h.BLUE); h.say("<" if e == 0 else ">", c.get_center(), 27, h.WHITE)
		h.say(t, f.get_center(), 27, h.YELLOW); if k == "anim": h.say("%d OF %d" % [a.anim + 1, l.ANIMS.size()], Vector2(f.end.x - 68, f.get_center().y), 15, h.ICE, 1)
		if k == "col": for e in 3: h.draw_rect(Rect2(f.position.x + 70 + e * 20, f.get_center().y - 9, 18, 18), Color(l.COLOURS[a.col][[0, 1, 3][e]]))
	for i in 5: var q := do_(i); h.draw_rect(q, h.YELLOW if h.pad and line == 7 + i else (h.RED if i == 4 else h.BLUE)); h.say(DO[i], q.get_center(), 20, navy if h.pad and line == 7 + i else h.WHITE)
	for i in 4: var q := file(i); h.draw_rect(q, h.YELLOW if h.pad and line == 12 + i else (navy if i < 3 else Color("1b8f5a"))); h.say(FILES[i], q.get_center(), 20, navy if h.pad and line == 12 + i else h.WHITE)
	if said_t > 0.0: var q := Rect2(b.position.x + 24, b.end.y - 60, 470, 34); h.draw_rect(Rect2(b.position.x + 24, b.position.y + 626, 1152, 42).grow(3), navy); q = Rect2(b.position.x + 24, b.position.y + 626, 1152, 42); h.draw_rect(q, h.YELLOW); h.say(cut(said.to_upper(), 21, 1130), q.get_center(), 21, navy)
