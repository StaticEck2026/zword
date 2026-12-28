extends Control
# Score, lettering, the three buttons and the menu: painted like the boards of the rink. Touch, pad and keys.
const BLUE := Color("1c4fb8")
const RED := Color("c21f30")
const NAVY := Color("101b3c")
const WHITE := Color("f4f7fb")
const YELLOW := Color("f5c21a")
const ICE := Color("d7e6f3")
var play: Node3D
var big: FontFile
var small: FontFile
var crests: Texture2D
var trouble := ""
var set_ := {"touch": 0, "swap": false, "sound": true, "eight": true, "view": 0, "side": 0, "keepers": true, "buzz": true, "time": 1, "ends": true, "change": true, "crowd": 0}
var pad := false
var fingers := {}
var home := Vector2.ZERO
var knob := Vector2.ZERO
var thumb := -1
var down := {}
var menu := false
var line := 0
var rows := []
var banner := ""
var under := ""
var show_ := 0.0
var speed := 0.0
var speed_t := 0.0
var clock := 0.0
const MINUTES := [2, 5, 10, 20, 0]
const NTH := ["", "1ST PERIOD", "2ND PERIOD", "3RD PERIOD", "OVERTIME"]
var page := ""
var sheet := false # the summary after a period
var ready_ := 0.0
var strip := ""
var strip_t := 0.0

func _ready() -> void:
	size = get_viewport_rect().size; get_viewport().size_changed.connect(func(): size = get_viewport_rect().size); mouse_filter = Control.MOUSE_FILTER_IGNORE; texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	big = load("res://letters.fnt"); small = load("res://small.fnt"); crests = load("res://crests.png")
	for f in [big, small]: f.fixed_size_scale_mode = TextServer.FIXED_SIZE_SCALE_ENABLED
	var c := ConfigFile.new()
	if c.load("user://settings.cfg") == OK: for k in set_: set_[k] = c.get_value("game", k, set_[k])
	play.view = set_.view; play.side = clampi(set_.side, 0, 3); play.keepers = set_.keepers; pad = not Input.get_connected_joypads().is_empty(); Input.joy_connection_changed.connect(func(_d, on): pad = on; queue_redraw())

# the tablet's back key, or another app coming in front
func _notification(what: int) -> void:
	if play == null or play.r == null or not is_inside_tree(): return
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		if play.get_parent().looking: play.get_parent().looking = false; open(true)
		else: open(not menu)
	elif what == NOTIFICATION_APPLICATION_PAUSED and not menu and not play.get_parent().looking: open(true)

func keep() -> void:
	var c := ConfigFile.new(); for k in set_: c.set_value("game", k, set_[k])
	c.save("user://settings.cfg")
func buzz(ms: int) -> void:
	if set_.buzz:
		if pad: for d in Input.get_connected_joypads(): Input.start_joy_vibration(d, 0.4, 0.7, ms / 1000.0)
		else: Input.vibrate_handheld(ms)
func number(team: int, role: int, l: int) -> String: return "NO. %d" % play.men.SHIRTS[play.men.cell(team, role, l)]
func goal(s: int) -> void:
	banner = "GOAL!"; show_ = 3.0; var g: PackedInt32Array = play.r.goals(); if g.size() < 9: return
	var k := g.size() - 9; strip = "%s GOAL: %s" % [["BLUE", "RED"][s], number(g[k], g[k + 3], g[k + 4])]; if g[k + 5] >= 0: strip += "   HELP: " + number(g[k], g[k + 5], g[k + 6]) + ((" AND " + number(g[k], g[k + 7], g[k + 8])) if g[k + 7] >= 0 else "")
	strip_t = 5.5
func call_out(t: String, sec := 2.2) -> void: banner = t; show_ = sec
# between periods and at the end
func summary(on: bool) -> void: sheet = on; show_ = 0.0; strip_t = 0.0; ready_ = 0.0; down = {}; thumb = -1; knob = Vector2.ZERO
func clock_text() -> String: var s: float = play.r.clock(); return "%d:%02d" % [int(ceilf(s)) / 60, int(ceilf(s)) % 60] if s >= 10.0 else "%.1f" % maxf(s, 0.0)
func shot(kmh: float) -> void: speed = kmh; speed_t = 1.8

# ---------------------------------------------------------------- what is pressed
func stick() -> Vector2:
	if thumb >= 0: return knob / 62.0 if knob.length() > 12.0 else Vector2.ZERO
	var s := Vector2(Input.get_axis("ui_left", "ui_right"), Input.get_axis("ui_up", "ui_down"))
	for d in Input.get_connected_joypads():
		var a := Vector2(Input.get_joy_axis(d, JOY_AXIS_LEFT_X), Input.get_joy_axis(d, JOY_AXIS_LEFT_Y))
		if a.length() > s.length(): s = a
	return s
func held() -> int:
	var b := 0; var on := [false, false, false]
	for i in 3: on[i] = down.values().has(i)
	for d in Input.get_connected_joypads():
		on[0] = on[0] or Input.is_joy_button_pressed(d, JOY_BUTTON_X); on[1] = on[1] or Input.is_joy_button_pressed(d, JOY_BUTTON_A); on[2] = on[2] or Input.is_joy_button_pressed(d, JOY_BUTTON_B)
	for q in [[KEY_Z, 0], [KEY_X, 1], [KEY_C, 2]]: on[q[1]] = on[q[1]] or Input.is_physical_key_pressed(q[0])
	if set_.swap: var t: bool = on[1]; on[1] = on[2]; on[2] = t
	for i in 3: if on[i]: b |= 1 << i
	return b
func spots() -> Array: # A, B, C in a rising row, as on the old pad
	var s := size; return [[Vector2(s.x - 384, s.y - 112), 62.0], [Vector2(s.x - 240, s.y - 172), 70.0], [Vector2(s.x - 102, s.y - 262), 76.0]]
func touch_on() -> bool: return set_.touch < 2 and not pad
func corner() -> Rect2: return Rect2(size.x - 96, 18, 74, 62)

func _input(e: InputEvent) -> void:
	if e.device == InputEvent.DEVICE_ID_EMULATION: return
	if e is InputEventJoypadButton or (e is InputEventJoypadMotion and absf(e.axis_value) > 0.5): pad = true
	if e is InputEventScreenTouch and e.pressed: pad = false
	var main := play.get_parent()
	if main.looking:
		if (e is InputEventScreenTouch and e.pressed and corner().grow(14).has_point(e.position)) or e.is_action_pressed("ui_cancel") or (e is InputEventJoypadButton and e.pressed): main.looking = false; open(true); get_viewport().set_input_as_handled()
		return
	if (e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_START) or (e is InputEventKey and e.pressed and not e.echo and e.physical_keycode in [KEY_ESCAPE, KEY_ENTER] and not menu): open(not menu); return
	if menu: in_menu(e); return
	if play.waiting():
		if (e is InputEventScreenTouch and e.pressed and not corner().grow(14).has_point(e.position)) or (e is InputEventJoypadButton and e.pressed) or (e is InputEventKey and e.pressed and not e.echo): play.press_on(); return
	if e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_Y or (e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_V): look(1); return
	if e is InputEventScreenTouch:
		if e.pressed:
			if corner().grow(14).has_point(e.position): open(true); return
			if Rect2(18, 14, 150, 66).has_point(e.position): look(1); return
			if not touch_on(): return
			if e.position.x < size.x * 0.5:
				if thumb < 0: thumb = e.index; home = e.position; home.x = clampf(home.x, 110, size.x * 0.4); home.y = clampf(home.y, 180, size.y - 110); knob = e.position - home
			else: press(e.index, e.position)
		else:
			down.erase(e.index)
			if e.index == thumb: thumb = -1; knob = Vector2.ZERO
	elif e is InputEventScreenDrag:
		if e.index == thumb:
			knob = e.position - home
			if knob.length() > 78.0: home += knob.normalized() * (knob.length() - 78.0); knob = knob.limit_length(78.0)
		elif down.has(e.index): press(e.index, e.position)
func press(finger: int, at: Vector2) -> void:
	var best := -1; var near := 1.75; var s := spots()
	for i in 3:
		if set_.touch == 1 and i == 0: continue
		var d: float = (at - s[i][0]).length() / s[i][1]; if d < near: near = d; best = i
	if best >= 0: down[finger] = best
	else: down.erase(finger)
func look(n: int) -> void: set_.view = (set_.view + n + 3) % 3; play.view = set_.view; keep()

# ---------------------------------------------------------------- menu
func open(on: bool) -> void:
	menu = on; page = ""; play.paused = on; down = {}; thumb = -1; knob = Vector2.ZERO; line = 0; list(); if play.r: play.sound("click", -10.0)
func list() -> void:
	match page:
		"match": rows = [["periods", "PERIODS", "%d MINUTES" % MINUTES[set_.time] if MINUTES[set_.time] else "NO CLOCK"], ["players", "PLAYERS", play.SIDES[play.side][0]], ["keepers", "GOALKEEPERS", "ON" if set_.keepers else "OFF"], ["ends", "CHANGE ENDS", "ON" if set_.ends else "OFF"], ["change", "CHANGE PLAYERS", "ON" if set_.change else "OFF"], ["crowd", "CROWD", ["FULL HOUSE", "HALF FULL", "NOBODY"][set_.crowd]], ["back", "BACK", ""]]
		"controls": rows = [["touch", "TOUCH BUTTONS", ["A B C", "B C ONLY", "OFF"][set_.touch]], ["swap", "B AND C", "SWAPPED" if set_.swap else "NORMAL"], ["eight", "STICK", "8 WAYS" if set_.eight else "FREE"], ["buzz", "SHAKING", "ON" if set_.buzz else "OFF"], ["back", "BACK", ""]]
		_: rows = [["on", "PLAY ON", ""], ["new", "NEW MATCH", ""], ["match", "THE MATCH", ">"], ["controls", "CONTROLS", ">"], ["view", "CAMERA", play.CAMS[set_.view]], ["sound", "SOUND", "ON" if set_.sound else "OFF"], ["look", "LOOK ROUND THE ARENA", ""]]
func choose(i: int, step: int) -> void:
	play.sound("click", -10.0); var again := false
	match rows[i][0]:
		"on": open(false); return
		"new": play.begin(); open(false); return
		"match", "controls": page = rows[i][0]; line = 0
		"back": line = 2 if page == "match" else 3; page = ""
		"view": look(step)
		"periods": set_.time = (set_.time + step + 5) % 5; again = true
		"players": set_.side = (play.side + step + 4) % 4; play.side = set_.side; again = true
		"keepers": set_.keepers = not set_.keepers; play.keepers = set_.keepers; again = true
		"ends": set_.ends = not set_.ends
		"change": set_.change = not set_.change; play.r.changes(set_.change)
		"crowd": set_.crowd = (set_.crowd + step + 3) % 3; play.house()
		"touch": set_.touch = (set_.touch + step + 3) % 3
		"swap": set_.swap = not set_.swap
		"eight": set_.eight = not set_.eight
		"sound": set_.sound = not set_.sound
		"buzz": set_.buzz = not set_.buzz; buzz(80)
		"look": menu = false; var m := play.get_parent(); m.looking = true; m.pick(6); return
	if again: play.begin()
	keep(); list()
func panel() -> Rect2: var h := 118.0 + rows.size() * 48.0; return Rect2((size.x - 640) / 2, (size.y - h) / 2, 640, h)
func in_menu(e: InputEvent) -> void:
	var p := panel()
	if e is InputEventScreenTouch and e.pressed:
		var i := floori((e.position.y - p.position.y - 88) / 48.0)
		if p.has_point(e.position) and i >= 0 and i < rows.size(): line = i; choose(i, 1)
		elif corner().grow(14).has_point(e.position): open(false)
		return
	var y := 0; var x := 0
	if e.is_action_pressed("ui_down"): y = 1
	if e.is_action_pressed("ui_up"): y = -1
	if e.is_action_pressed("ui_right"): x = 1
	if e.is_action_pressed("ui_left"): x = -1
	if y: line = (line + y + rows.size()) % rows.size(); play.sound("click", -18.0)
	elif x and rows[line][2] not in ["", ">"]: choose(line, x)
	elif e.is_action_pressed("ui_accept"): choose(line, 1)
	elif e.is_action_pressed("ui_cancel"):
		if page != "": choose(rows.size() - 1, 1)
		else: open(false)

# ---------------------------------------------------------------- painting
func say(t: String, at: Vector2, px: float, c: Color, side := 0, dark := 0.0) -> float:
	var f := big if px > 44.0 else small; var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px)).x; var p := at - Vector2(w * 0.5 if side == 0 else (w if side > 0 else 0.0), -px * 0.38)
	if dark > 0.0: for o in [Vector2(0, dark), Vector2(dark, dark), Vector2(-dark * 0.6, 0), Vector2(dark * 0.6, -dark * 0.4)]: draw_string(f, p + o, t, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px), NAVY)
	draw_string(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px), c); return w
# a piece of the boards: blue cap, white face with its joints, yellow kick plate
func board(q: Rect2, cap := 9.0) -> void:
	draw_rect(q.grow(4), NAVY); draw_rect(q, WHITE); draw_rect(Rect2(q.position + Vector2(0, cap), Vector2(q.size.x, 3)), Color("c9d5e4")); draw_rect(Rect2(q.position, Vector2(q.size.x, cap)), BLUE); draw_rect(Rect2(q.position, Vector2(q.size.x, 3)), Color("5b8bf0")); draw_rect(Rect2(q.position + Vector2(0, q.size.y - cap), Vector2(q.size.x, cap)), YELLOW); draw_rect(Rect2(q.position + Vector2(0, q.size.y - cap), Vector2(q.size.x, 2)), Color("c89608"))
	for x in [q.position.x + 7, q.end.x - 11]: for y in [q.position.y + cap + 8, q.end.y - cap - 12]: draw_rect(Rect2(x, y, 4, 4), Color("aab8ca"))
func dot(at: Vector2, rad: float, on: bool, name_: String, what: String, c: Color) -> void: # a button like a face-off dot
	draw_circle(at, rad + 5, Color(NAVY, 0.55)); draw_circle(at, rad, Color(WHITE, 0.92 if on else 0.62)); draw_arc(at, rad - 5, 0, TAU, 48, Color(c, 1.0 if on else 0.85), 7.0, true); draw_circle(at, rad - 15, Color(c, 1.0 if on else 0.80))
	say(name_, at + Vector2(0, -3), rad * 0.95, WHITE); var w := small.get_string_size(what, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x; var q := Rect2(at.x - w / 2 - 8, at.y + rad - 7, w + 16, 28); draw_rect(q.grow(2), NAVY); draw_rect(q, YELLOW if on else WHITE); say(what, q.get_center() + Vector2(0, 0), 24, NAVY)

func _process(dt: float) -> void:
	clock += dt; show_ = maxf(show_ - dt, 0.0); speed_t = maxf(speed_t - dt, 0.0); strip_t = maxf(strip_t - dt, 0.0); ready_ += dt; queue_redraw()
func _draw() -> void:
	if trouble != "": board(Rect2(size.x / 2 - 460, size.y / 2 - 50, 920, 100)); say(trouble, size / 2, 32, RED); return
	var main := play.get_parent(); var c := corner()
	if main.looking: board(c, 6); say("X", c.get_center(), 34, NAVY); return
	var r: Object = play.r; if r == null: return
	# the score, and the clock between
	var timed: bool = r.clock() >= 0.0; var wide := 270.0 if timed else 205.0; var off := 98.0 if timed else 34.0
	if not sheet:
		var m := Rect2(size.x / 2 - wide, 14, wide * 2, 82); board(m)
		for t in 2:
			var s := -1.0 if t == 0 else 1.0; var x := size.x / 2 + s * (wide - 35); draw_texture_rect_region(crests, Rect2(x - 27, 28, 54, 54), Rect2(t * 512 + 18, 18, 476, 476)); say(["BLUE", "RED"][t], Vector2(size.x / 2 + s * (off + 67), 55), 26, [BLUE, RED][t]); draw_rect(Rect2(size.x / 2 + s * off - 29, 28, 58, 54), NAVY); say(str(r.score(t)), Vector2(size.x / 2 + s * off, 55), 48 if r.score(t) < 10 else 40, YELLOW)
		if timed:
			var late: bool = r.clock() < 10.0 and r.stage() == 0; draw_rect(Rect2(size.x / 2 - 62, 26, 124, 58), NAVY); say(clock_text(), Vector2(size.x / 2, 45), 34, YELLOW if not late or int(clock * 4.0) % 2 == 0 else WHITE); say(["", "1ST", "2ND", "3RD", "OVERTIME"][clampi(r.period(), 1, 4)], Vector2(size.x / 2, 73), 17, WHITE)
	if strip_t > 0.0 and show_ < 2.2 and not sheet and not menu: var w := small.get_string_size(strip, HORIZONTAL_ALIGNMENT_LEFT, -1, 27).x + 40; var q := Rect2(size.x / 2 - w / 2, size.y * 0.27 + 92.0 if show_ > 0.0 else 106.0, w, 44); draw_rect(q.grow(3), NAVY); draw_rect(q, WHITE); draw_rect(Rect2(q.position, Vector2(8, 44)), BLUE if strip.begins_with("BLUE") else RED); say(strip, q.get_center() + Vector2(4, 0), 27, NAVY)
	board(c, 6); for k in 2: draw_rect(Rect2(c.get_center().x - 13 + k * 17, c.get_center().y - 13, 9, 26), NAVY)
	var cam := Rect2(22, 18, 142, 56); board(cam, 6); say(play.CAMS[set_.view], cam.get_center(), 23, NAVY)
	if speed_t > 0.0 and show_ <= 0.0 and strip_t <= 0.0: var a := clampf(speed_t * 3.0, 0.0, 1.0); var q := Rect2(size.x / 2 - 105, 104, 210, 40); draw_rect(q.grow(3), Color(NAVY, a)); draw_rect(q, Color(YELLOW, a)); say("%d KM/H" % roundi(speed), q.get_center(), 32, Color(NAVY, a))
	if r.drawing() and show_ <= 0.0 and strip_t <= 0.0 and not menu and not sheet: # what to do at a face-off
		var q := Rect2(size.x / 2 - 310, 106, 620, 44); draw_rect(q.grow(3), NAVY); draw_rect(q, YELLOW); say("STICK + ANY BUTTON AS THE PUCK DROPS", q.get_center(), 25, NAVY)
	if show_ > 0.0:
		var k := clampf((3.0 - show_) * 5.0, 0.0, 1.0); var pop := 1.0 + 0.35 * pow(1.0 - k, 2.0); var blink := int(clock * 5.0) % 2 == 0; say(banner, Vector2(size.x / 2, size.y * 0.27), 140 * pop, YELLOW if blink else WHITE, 0, 9.0)
	if touch_on() and not menu and r.stage() == 0:
		var has: bool = r.holder() == r.you(); var s := spots(); var names := ["DRAW", "DRAW", "DRAW"] if r.drawing() else (["FLIP", "PASS", "SHOOT"] if has else ["HOOK", "SWITCH", "CHECK"]); var h := held(); var real := [0, 2, 1] if set_.swap else [0, 1, 2]
		for i in 3: if not (set_.touch == 1 and i == 0): dot(s[i][0], s[i][1], h >> real[i] & 1 == 1, "ABC"[i], names[real[i]], [BLUE, BLUE, RED][i])
		# the stick: a puck in a face-off circle
		var o := home if thumb >= 0 else Vector2(176, size.y - 196); var al := 1.0 if thumb >= 0 else 0.62; draw_circle(o, 96, Color(WHITE, 0.20 * al)); draw_arc(o, 94, 0, TAU, 64, Color(RED, 0.85 * al), 7.0, true)
		for q in 4: var d := Vector2.from_angle(q * PI / 2); draw_line(o + d * 94, o + d * 110, Color(RED, 0.85 * al), 7.0)
		var p := o + knob; draw_circle(p + Vector2(0, 9), 41, Color(0.02, 0.03, 0.06, al)); draw_circle(p, 41, Color(0.10, 0.11, 0.15, al)); draw_arc(p, 33, 0, TAU, 40, Color(0.26, 0.29, 0.37, al), 4.0, true)
	if sheet and not menu: paper(r)
	if menu:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.06, 0.16, 0.55)); var p := panel(); board(p, 12); draw_texture_rect_region(crests, Rect2(p.position + Vector2(26, 24), Vector2(58, 58)), Rect2(18, 18, 476, 476)); draw_texture_rect_region(crests, Rect2(p.end.x - 84, p.position.y + 24, 58, 58), Rect2(530, 18, 476, 476)); say({"match": "THE MATCH", "controls": "CONTROLS"}.get(page, "TIME OUT"), Vector2(size.x / 2, p.position.y + 52), 58, RED)
		for i in rows.size():
			var y := p.position.y + 88 + i * 48; var on := i == line
			if on: draw_rect(Rect2(p.position.x + 14, y + 3, p.size.x - 28, 42), BLUE); draw_rect(Rect2(p.position.x + 14, y + 3, 8, 42), YELLOW)
			say(rows[i][1], Vector2(p.position.x + 40, y + 24), 29, WHITE if on else NAVY, -1); if rows[i][2] != "": say(rows[i][2], Vector2(p.end.x - 40, y + 24), 29, YELLOW if on else BLUE, 1)

# the match on one sheet: score, numbers, and who scored when
func paper(r: Object) -> void:
	var over: bool = r.stage() == 2; var a: PackedInt32Array = r.stats(0); var b: PackedInt32Array = r.stats(1); var q := Rect2(size.x / 2 - 520, size.y / 2 - 292, 1040, 540); draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.06, 0.16, 0.42)); board(q, 12); var x := size.x / 2; var y := q.position.y
	var won := "BLUE WINS" if a[0] >= 0 and r.score(0) > r.score(1) else "RED WINS"; if r.score(0) == r.score(1): won = "A DRAW"
	say(won if over else ["", "END OF THE 1ST PERIOD", "END OF THE 2ND PERIOD", "END OF THE 3RD PERIOD", ""][clampi(r.period(), 1, 4)], Vector2(x, y + 52), 50, (BLUE if won == "BLUE WINS" else (RED if won == "RED WINS" else NAVY)) if over else NAVY)
	for t in 2:
		var s := -1.0 if t == 0 else 1.0; draw_texture_rect_region(crests, Rect2(x + s * 190 - 52, y + 84, 104, 104), Rect2(t * 512 + 18, 18, 476, 476)); draw_rect(Rect2(x + s * 76 - 44, y + 90, 88, 92), NAVY); say(str(r.score(t)), Vector2(x + s * 76, y + 136), 84 if r.score(t) < 10 else 62, YELLOW)
		# goals down the side
		var g: PackedInt32Array = r.goals(); var n := 0; var left: float = q.position.x + 34 if t == 0 else q.end.x - 34; var mine := []
		for k in range(0, g.size(), 9): if g[k] == t: mine.append(k)
		say("GOALS", Vector2(left, y + 106), 24, [BLUE, RED][t], int(s)); if mine.is_empty(): say("NONE", Vector2(left, y + 136), 23, Color("7b8798"), int(s))
		for k in mine.slice(maxi(0, mine.size() - 11)): var len_: int = r.length() if g[k + 1] < 4 else mini(r.length(), 300); var at: int = len_ - g[k + 2]; say("%s  %d:%02d  %s" % [["", "1ST", "2ND", "3RD", "OT"][clampi(g[k + 1], 1, 4)], at / 60, at % 60, number(t, g[k + 3], g[k + 4])], Vector2(left, y + 136 + n * 29), 23, NAVY, int(s)); n += 1
	var all := maxi(a[6] + b[6], 1); var i := 0
	for l in [["SHOTS ON GOAL", str(a[0]), str(b[0])], ["SAVES", str(a[1]), str(b[1])], ["FACE-OFFS WON", str(a[2]), str(b[2])], ["CHECKS", str(a[3]), str(b[3])], ["PASSES", "%d%%" % (a[5] * 100 / maxi(a[4], 1)), "%d%%" % (b[5] * 100 / maxi(b[4], 1))], ["TIME IN ATTACK", "%d%%" % (a[6] * 100 / all), "%d%%" % (b[6] * 100 / all)]]:
		var h := y + 222 + i * 38; if i % 2 == 0: draw_rect(Rect2(x - 238, h - 17, 476, 36), Color("dfe8f4"))
		say(l[0], Vector2(x, h), 25, NAVY); say(l[1], Vector2(x - 222, h), 28, BLUE, -1); say(l[2], Vector2(x + 222, h), 28, RED, 1); i += 1
	if ready_ > 1.0 and int(clock * 2.0) % 3 != 0: var w := 470.0; var k := Rect2(x - w / 2, q.end.y - 66, w, 40); draw_rect(k, BLUE); say(("PRESS FOR A NEW MATCH" if over else ("PRESS FOR OVERTIME" if r.period() == 3 else "PRESS FOR THE NEXT PERIOD")), k.get_center(), 27, WHITE)
