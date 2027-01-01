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
var set_ := {"touch": 0, "swap": false, "sound": true, "eight": true, "view": 0, "side": 0, "keepers": true, "buzz": true, "time": 1, "ends": true, "change": true, "crowd": 0, "fouls": true, "offside": true, "icing": true, "shine": true, "fights": true, "reel": true, "logic": true, "gala": true, "draw": 0}
var pad := false
var lab := preload("res://lab.gd").new()
var signs := preload("res://signs.gd").new()
var moves := preload("res://moves.gd").new() # the animation editor
var scenes := preload("res://scenes.gd").new() # the scenario editor
var reels := preload("res://reels.gd").new() # looking at the recorded moves
var tv := preload("res://tv.gd").new() # what a broadcast lays over the picture
var studio: RefCounted # whichever of the two is open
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
var born := 0.0
var speed := 0.0
var speed_t := 0.0
var clock := 0.0
const MINUTES := [2, 5, 10, 20, 0]
const FOULS := ["OFFSIDE", "ICING", "", "", "", "HOOKING", "HOLDING", "TRIPPING", "SLASHING", "CROSS-CHECKING", "ELBOWING", "HIGH-STICKING", "BOARDING", "CHARGING", "INTERFERENCE", "ROUGHING", "PENALTY SHOT", "", "FIGHTING"]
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
	lab.h = self; signs.h = self; moves.h = self; scenes.h = self; reels.h = self; tv.h = self; if play.tune.view >= 0: set_.view = play.tune.view
	if c.load("user://settings.cfg") == OK: for k in set_: set_[k] = c.get_value("game", k, set_[k])
	set_.view = clampi(set_.view, 0, 7)
	play.view = set_.view; play.side = clampi(set_.side, 0, 3); play.keepers = set_.keepers; pad = not Input.get_connected_joypads().is_empty(); Input.joy_connection_changed.connect(func(_d, on): pad = on; queue_redraw())

# the tablet's back key, or another app coming in front
func _notification(what: int) -> void:
	if play == null or play.r == null or not is_inside_tree(): return
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		if studio != null: studio.escape()
		elif play.get_parent().looking: play.get_parent().looking = false; open(true)
		elif lab.on: lab.open(false)
		elif page == "signs": signs.shut()
		else: open(not menu)
	elif what == NOTIFICATION_APPLICATION_PAUSED and studio != null: studio.playing = false; studio.keep()
	elif what == NOTIFICATION_APPLICATION_PAUSED and not menu and not play.get_parent().looking: open(true)

func keep() -> void:
	var c := ConfigFile.new(); for k in set_: c.set_value("game", k, set_[k])
	c.save("user://settings.cfg")
func buzz(ms: int, old := true) -> void:
	if set_.buzz and not (old and play.gala != null and play.gala.on(8)):
		if pad: for d in Input.get_connected_joypads(): Input.start_joy_vibration(d, 0.4, 0.7, ms / 1000.0)
		else: Input.vibrate_handheld(ms)
func shirt(team: int, role: int, l: int) -> int: return play.men.SHIRTS[play.men.cell(team, role, l)]
func number(team: int, role: int, l: int) -> String: return "%d %s" % [shirt(team, role, l), str(play.men.card(team, role, l)[0]).get_slice(" ", 1)]
func goal(s: int) -> void:
	banner = "HAT TRICK!" if play.hats(s) else "GOAL!"; show_ = 1.6; born = clock; var g: PackedInt32Array = play.r.goals(); if g.size() < 9: return
	var k := g.size() - 9; strip = "%s %s: %s" % [["BLUE", "RED"][s], "POWER-PLAY GOAL" if play.r.more() else "GOAL", number(g[k], g[k + 3], g[k + 4])]; if g[k + 5] >= 0: strip += "   HELP: " + number(g[k], g[k + 5], g[k + 6]) + ((" AND " + number(g[k], g[k + 7], g[k + 8])) if g[k + 7] >= 0 else "")
	strip_t = 5.5; if tv.on(): strip_t = 0.0; tv.goal(s)
func note(t: String, sec := 3.0) -> void: strip = t; strip_t = sec
func man(i: int) -> String: return "%s %s" % [["BLUE", "RED"][play.r.team(i)], number(play.r.team(i), play.r.role(i), play.r.line(i))]
func minutes(times := 1.0) -> String: var s := int(play.r.minor() * times); return "%d:%02d MINUTES" % [s / 60, s % 60] if s % 60 != 0 and s > 60 else "%d MINUTES" % (s / 60) if s % 60 == 0 and s > 60 else ("1 MINUTE" if s == 60 else "%d SECONDS" % s)
func penalty(foul: int, who: int) -> void:
	if tv.on() and foul != 18: call_out(FOULS[foul], 3.6); tv.penalty("FOR " + FOULS[foul] if foul != 16 else "FOR A FOUL ON A BREAKAWAY", who, "" if foul == 16 else minutes()); strip_t = 0.0; return
	call_out(FOULS[foul], 3.6); if foul == 16: note("%s FOR %s" % ["PENALTY SHOT", ["RED", "BLUE"][play.r.team(who)]], 3.6)
	elif foul == 18: note("%s EACH: %s" % [minutes(2.5), " / ".join(sent)], 3.6)
	else: note("%s: %s" % [man(who), minutes()], 3.6)
var sent := []
func call_out(t: String, sec := 2.2) -> void: banner = t; show_ = sec; born = clock
# between periods and at the end
func summary(on: bool) -> void: sheet = on; show_ = 0.0; strip_t = 0.0; ready_ = 0.0; down = {}; thumb = -1; knob = Vector2.ZERO
func clock_text() -> String: var s: float = play.r.clock(); return "%d:%02d" % [int(ceilf(s)) / 60, int(ceilf(s)) % 60] if s >= 10.0 else "%.1f" % maxf(s, 0.0)
func shot(kmh: float) -> void: speed = kmh; speed_t = 1.8

# ---------------------------------------------------------------- what is pressed
func stick() -> Vector2:
	if thumb >= 0: return soft() if feel() else (knob / 62.0 if knob.length() > 12.0 else Vector2.ZERO)
	var s := Vector2(Input.get_axis("ui_left", "ui_right"), Input.get_axis("ui_up", "ui_down"))
	for d in Input.get_connected_joypads():
		var a := Vector2(Input.get_joy_axis(d, JOY_AXIS_LEFT_X), Input.get_joy_axis(d, JOY_AXIS_LEFT_Y))
		if a.length() > s.length(): s = a
	return s
# the thumb on glass: a small dead zone that is not felt as a step, and what trembles is smoothed out without making it late
func feel() -> bool: return play.gala != null and play.gala.on(8)
var smooth := Vector2.ZERO
func soft() -> Vector2: var l := smooth.length(); return smooth / l * clampf((l - 9.0) / 46.0, 0.0, 1.0) if l > 9.0 else Vector2.ZERO
func held() -> int:
	var b := 0; var on := [false, false, false, false]
	for i in 4: on[i] = down.values().has(i)
	for d in Input.get_connected_joypads():
		on[0] = on[0] or Input.is_joy_button_pressed(d, JOY_BUTTON_X); on[1] = on[1] or Input.is_joy_button_pressed(d, JOY_BUTTON_A); on[2] = on[2] or Input.is_joy_button_pressed(d, JOY_BUTTON_B); on[3] = on[3] or Input.is_joy_button_pressed(d, JOY_BUTTON_RIGHT_SHOULDER) or Input.is_joy_button_pressed(d, JOY_BUTTON_LEFT_SHOULDER)
	for q in [[KEY_Z, 0], [KEY_X, 1], [KEY_C, 2], [KEY_F, 3]]: on[q[1]] = on[q[1]] or Input.is_physical_key_pressed(q[0])
	if set_.swap: var t: bool = on[1]; on[1] = on[2]; on[2] = t
	for i in 4: if on[i]: b |= 1 << i
	return b
func spots() -> Array: # A, B, C in a rising row, as on the old pad
	var s := size; return [[Vector2(s.x - 384, s.y - 112), 62.0], [Vector2(s.x - 240, s.y - 172), 70.0], [Vector2(s.x - 102, s.y - 262), 76.0], [Vector2(s.x - 262, s.y - 340), 60.0]]
func touch_on() -> bool: return set_.touch < 2 and not pad
func corner() -> Rect2: return Rect2(size.x - 96, 18, 74, 62)

func _input(e: InputEvent) -> void:
	if e.device == InputEvent.DEVICE_ID_EMULATION: return
	if e is InputEventJoypadButton or (e is InputEventJoypadMotion and absf(e.axis_value) > 0.5): pad = true
	if e is InputEventScreenTouch and e.pressed: pad = false
	if studio != null: studio.input(e); return
	var main := play.get_parent(); if menu and page == "signs": signs.input(e); return
	if main.looking:
		if (e is InputEventScreenTouch and e.pressed and corner().grow(14).has_point(e.position)) or e.is_action_pressed("ui_cancel") or (e is InputEventJoypadButton and e.pressed): main.looking = false; open(true); get_viewport().set_input_as_handled()
		return
	if not lab.on and (e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_START) or not lab.on and (e is InputEventKey and e.pressed and not e.echo and e.physical_keycode in [KEY_ESCAPE, KEY_ENTER] and not menu): open(not menu); return
	if menu: in_menu(e); return
	if lab.on and lab.input(e): get_viewport().set_input_as_handled(); return
	if play.gala != null and play.gala.takes(e):
		if e is InputEventScreenTouch: down.erase(e.index); if e.index == thumb: thumb = -1; knob = Vector2.ZERO
		return
	if play.waiting():
		if (e is InputEventScreenTouch and e.pressed and not corner().grow(14).has_point(e.position)) or (e is InputEventJoypadButton and e.pressed) or (e is InputEventKey and e.pressed and not e.echo): play.press_on(); return
	if e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_Y or (e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_V): look(1); return
	if e is InputEventScreenTouch:
		if e.pressed:
			if corner().grow(14).has_point(e.position) and not lab.on: open(true); return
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
# with the puck the fourth button puts his body before it
func shields() -> bool: return play.boxing.is_empty() and not play.r.drawing()
# what a button does just now, if it is something special
func offer(r: Object, names: Array) -> void:
	var o: Vector2i = r.offers(); names[1] = ["", "DIVE", "DROP"][o.x] if o.x > 0 else names[1]; names[2] = ["", "WRAP", "TIP", "HIP"][o.y] if o.y > 0 else names[2]
func press(finger: int, at: Vector2) -> void:
	var best := -1; var near := 2.05 if feel() else 1.75; var s := spots()
	for i in 4:
		if set_.touch == 1 and i == 0 and play.boxing.is_empty() or i == 3 and play.r.dare() < 0 and not shields(): continue
		var d: float = (at - s[i][0]).length() / s[i][1]; if d < near: near = d; best = i
	if best >= 0 and feel() and down.get(finger, -1) != best: play.gala.feel("tick")
	if best >= 0: down[finger] = best
	else: down.erase(finger)
const TURN := [0, 1, 2, 3, 7] # those one can play with
func look(n: int) -> void: set_.view = TURN[posmod(TURN.find(set_.view) + n, 5)] if set_.view in TURN else 0; play.view = set_.view; keep()

# ---------------------------------------------------------------- menu
func open(on: bool) -> void:
	if page == "signs": signs.shut()
	menu = on; page = ""; play.paused = on; down = {}; thumb = -1; knob = Vector2.ZERO; line = 0; list(); if play.r: play.sound("click", -10.0)
func list() -> void:
	match page:
		"match": rows = [["logic", "PLAYER LOGIC", "NEW" if set_.logic else "CLASSIC"], ["gala", "PRESENTATION", "NEW" if set_.get("gala", false) else "CLASSIC"], ["draw", "IF IT IS A DRAW", ["SHOOT-OUT", "PLAY UNTIL A GOAL", "IT STAYS A DRAW"][set_.get("draw", 0)] if set_.get("gala", false) else "AS BEFORE"], ["periods", "PERIODS", "%d MINUTES" % MINUTES[set_.time] if MINUTES[set_.time] else "NO CLOCK"], ["players", "PLAYERS", play.SIDES[play.side][0]], ["keepers", "GOALKEEPERS", "ON" if set_.keepers else "OFF"], ["ends", "CHANGE ENDS", "ON" if set_.ends else "OFF"], ["change", "CHANGE PLAYERS", "ON" if set_.change else "OFF"], ["crowd", "CROWD", ["FULL HOUSE", "HALF FULL", "NOBODY"][set_.crowd]], ["rules", "THE RULES", ">"], ["reel", "MOVES", "NHL 99" if set_.reel else "RINK 3D'S OWN"], ["duel", "SHOOT-OUT NOW", ""], ["back", "BACK", ""]]
		"rules": rows = [["fouls", "PENALTIES", "ON" if set_.fouls else "OFF"], ["offside", "OFFSIDE", "ON" if set_.offside else "OFF"], ["icing", "ICING", "ON" if set_.icing else "OFF"], ["fights", "FIGHTS", "ON" if set_.fights else "OFF"], ["scrap", "START A FIGHT NOW", ""], ["back", "BACK", ""]]
		"make": rows = [["moves", "ANIMATION EDITOR", ">"], ["reels", "ALL NHL 99 MOVES", ">"], ["scenes", "SCENARIO EDITOR", ">"], ["signs", "LED BOARDS", ">"], ["back", "BACK", ""]]
		"controls": rows = [["touch", "TOUCH BUTTONS", ["A B C", "B C ONLY", "OFF"][set_.touch]], ["swap", "B AND C", "SWAPPED" if set_.swap else "NORMAL"], ["eight", "STICK", "8 WAYS" if set_.eight else "FREE"], ["buzz", "SHAKING", "ON" if set_.buzz else "OFF"], ["tricks", "HOW TO DO THE MOVES", ">"], ["back", "BACK", ""]]
		"tricks":
			var k := ["X", "A", "B", "R1"] if pad else ["A", "B", "C", "D"]; if set_.swap: k = [k[0], k[2], k[1], k[3]]
			rows = [["", "SHIELD THE PUCK", "HOLD " + k[3]], ["", "TOE DRAG", "TAP " + k[3]], ["", "SPIN-O-RAMA", "TAP %s TWICE" % k[3]], ["", "DROP PASS", "PULL BACK, " + k[1]], ["", "SAUCER PASS", "HOLD %s, %s" % [k[0], k[1]]], ["", "WRAPAROUND", k[2] + " BEHIND THE GOAL"], ["", "TIP A SHOT IN", "%s, %s AGAIN" % [k[2], k[2]]], ["", "BLOCK A SHOT", k[3]], ["", "DIVING POKE CHECK", k[1] + " TWICE"], ["", "HIP CHECK", k[2] + " AT THE BOARDS"], ["", "LIFT HIS STICK", k[1] + " BESIDE HIM"], ["", "BOARD BATTLE", "TAP ANY BUTTON"], ["", "SKIP A CELEBRATION", "ANY BUTTON"], ["back", "BACK", ""]]
		_: rows = [["on", "PLAY ON", ""], ["new", "NEW MATCH", ""], ["match", "THE MATCH", ">"], ["controls", "CONTROLS", ">"], ["view", "CAMERA", play.CAMS[set_.view]], ["sound", "SOUND", "ON" if set_.sound else "OFF"], ["shine", "REFLECTIONS", "ON" if set_.shine else "OFF"], ["look", "LOOK ROUND THE ARENA", ""], ["teams", "TEAMS AND PLAYERS", ">"], ["make", "EDITORS", ">"], ["lab", "DEBUG MODE", ">"]]
	if play.r.reel_list().is_empty(): rows = rows.filter(func(q): return not q[0] in ["reel", "reels"]) # a game without the recorded moves
func choose(i: int, step: int) -> void:
	play.sound("click", -10.0); var again := false
	match rows[i][0]:
		"on": open(false); return
		"new": play.begin(); open(false); return
		"match", "controls", "make", "tricks", "rules": page = rows[i][0]; line = 0
		"moves": menu = false; moves.open(); return
		"scenes": menu = false; scenes.open(); return
		"reels": menu = false; reels.open(); return
		"": return
		"back":
			if page == "tricks": page = "controls"; line = 4
			elif page == "rules": page = "match"; line = 9
			else: line = {"match": 2, "controls": 3, "make": 9}[page]; page = ""
		"teams": page = "teams"; line = 0; rows = [["back", "", ""]]; return
		"signs": page = "signs"; signs.open(); return
		"view": look(step)
		"lab": open(false); lab.open(true); return
		"periods": set_.time = (set_.time + step + 5) % 5; again = true
		"players": set_.side = (play.side + step + 4) % 4; play.side = set_.side; again = true
		"keepers": set_.keepers = not set_.keepers; play.keepers = set_.keepers; again = true
		"logic": set_.logic = not set_.logic; play.tune.think()
		"gala": set_.gala = not set_.get("gala", false); play.gala.tell()
		"draw": if set_.get("gala", false): set_.draw = (set_.get("draw", 0) + step + 3) % 3; play.gala.tell()
		"duel":
			if play.duel_now(): open(false); return
		"ends": set_.ends = not set_.ends
		"change": set_.change = not set_.change; play.r.changes(set_.change)
		"crowd": set_.crowd = (set_.crowd + step + 3) % 3; play.house()
		"shine": set_.shine = not set_.shine; play.get_parent().shine(set_.shine)
		"fights": set_.fights = not set_.fights; play.r.fights(set_.fights)
		"reel": set_.reel = not set_.reel; play.r.reel_switch(set_.reel)
		"scrap":
			if play.fight_now(): open(false); return
		"fouls", "offside", "icing": set_[rows[i][0]] = not set_[rows[i][0]]; play.r.laws(set_.offside, set_.icing, set_.fouls)
		"touch": set_.touch = (set_.touch + step + 3) % 3
		"swap": set_.swap = not set_.swap
		"eight": set_.eight = not set_.eight
		"sound": set_.sound = not set_.sound
		"buzz": set_.buzz = not set_.buzz; buzz(80, false)
		"look": menu = false; var m := play.get_parent(); m.looking = true; m.pick(6); return
	if again: play.begin()
	keep(); list()
func step() -> float: return minf(48.0, (size.y - 122.0) / maxf(rows.size(), 1.0)) # a long page moves closer together
func panel() -> Rect2: var h := 118.0 + rows.size() * step(); return Rect2((size.x - 640) / 2, (size.y - h) / 2, 640, h)
func in_menu(e: InputEvent) -> void:
	if page == "teams": in_teams(e); return
	var p := panel()
	if e is InputEventScreenTouch and e.pressed:
		var i := floori((e.position.y - p.position.y - 88) / step())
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
	smooth = knob if smooth.distance_to(knob) > 46.0 or thumb < 0 else smooth.lerp(knob, 1.0 - exp(-dt * 38.0)); tv.run(dt); clock += dt; show_ = maxf(show_ - dt, 0.0); speed_t = maxf(speed_t - dt, 0.0); strip_t = maxf(strip_t - dt, 0.0); ready_ += dt; queue_redraw()
func _draw() -> void:
	if trouble != "": board(Rect2(size.x / 2 - 460, size.y / 2 - 50, 920, 100)); say(trouble, size / 2, 32, RED); return
	var main := play.get_parent(); var c := corner()
	if main.looking: board(c, 6); say("X", c.get_center(), 34, NAVY); return
	var r: Object = play.r; if r == null: return
	if studio != null:
		studio.draw(); if show_ > 0.0: say(banner, Vector2(size.x / 2 - 150, 150), 84, RED, 0, 4.0)
		return
	if play.gala != null and play.gala.busy() and not menu: # something is shown: no buttons, no score
		board(c, 6); for k in 2: draw_rect(Rect2(c.get_center().x - 13 + k * 17, c.get_center().y - 13, 9, 26), NAVY)
		tv.shown(r); tv.wipe(); return
	# the score, and the clock between
	var timed: bool = r.clock() >= 0.0; var wide := 270.0 if timed else 205.0; var off := 98.0 if timed else 34.0
	if not sheet and tv.on(): wide = tv.bug(r)
	elif not sheet:
		var m := Rect2(size.x / 2 - wide, 14, wide * 2, 82); board(m)
		for t in 2:
			var s := -1.0 if t == 0 else 1.0; var x := size.x / 2 + s * (wide - 35); draw_texture_rect_region(crests, Rect2(x - 27, 28, 54, 54), Rect2(t * 512 + 18, 18, 476, 476)); say(["BLUE", "RED"][t], Vector2(size.x / 2 + s * (off + 67), 55), 26, [BLUE, RED][t]); draw_rect(Rect2(size.x / 2 + s * off - 29, 28, 58, 54), NAVY); say(str(r.score(t)), Vector2(size.x / 2 + s * off, 55), 48 if r.score(t) < 10 else 40, YELLOW)
		if timed:
			var late: bool = r.clock() < 10.0 and r.stage() == 0; draw_rect(Rect2(size.x / 2 - 62, 26, 124, 58), NAVY); say(clock_text(), Vector2(size.x / 2, 45), 34, YELLOW if not late or int(clock * 4.0) % 2 == 0 else WHITE); say(["", "1ST", "2ND", "3RD", "OVERTIME"][clampi(r.period(), 1, 4)], Vector2(size.x / 2, 73), 17, WHITE)
	if not sheet and not play.scene: chips(r, wide)
	if strip_t > 0.0 and (show_ < 1.2 or not banner in ["GOAL!", "HAT TRICK!"]) and not sheet and not menu: var w := small.get_string_size(strip, HORIZONTAL_ALIGNMENT_LEFT, -1, 27).x + 40; var q := Rect2(size.x / 2 - w / 2, (size.y * 0.80 + 50.0 if play.close() else size.y * 0.27 + 92.0) if show_ > 0.0 else 106.0, w, 44); draw_rect(q.grow(3), NAVY); draw_rect(q, WHITE); draw_rect(Rect2(q.position, Vector2(8, 44)), BLUE if strip.begins_with("BLUE") else RED); say(strip, q.get_center() + Vector2(4, 0), 27, NAVY)
	if not lab.on: board(c, 6)
	if not lab.on: for k in 2: draw_rect(Rect2(c.get_center().x - 13 + k * 17, c.get_center().y - 13, 9, 26), NAVY)
	var cam := Rect2(22, 18, maxf(142.0, small.get_string_size(play.CAMS[set_.view], HORIZONTAL_ALIGNMENT_LEFT, -1, 23).x + 28.0), 56); board(cam, 6); say(play.CAMS[set_.view], cam.get_center(), 23, NAVY)
	if speed_t > 0.0 and show_ <= 0.0 and strip_t <= 0.0: var a := clampf(speed_t * 3.0, 0.0, 1.0); var q := Rect2(size.x / 2 - 105, 104, 210, 40); draw_rect(q.grow(3), Color(NAVY, a)); draw_rect(q, Color(YELLOW, a)); say("%d KM/H" % roundi(speed), q.get_center(), 32, Color(NAVY, a))
	if r.drawing() and show_ <= 0.0 and strip_t <= 0.0 and not menu and not sheet: # what to do at a face-off
		var q := Rect2(size.x / 2 - 310, 106, 620, 44); draw_rect(q.grow(3), NAVY); draw_rect(q, YELLOW); say("STICK + ANY BUTTON AS THE PUCK DROPS", q.get_center(), 25, NAVY)
	if not menu and not sheet and not play.close(): battle(r)
	if tv.on() and not menu and not sheet and not play.scene: tv.draw_big(r); tv.draw_card(size.y - 136.0); tv.draw_fact()
	if show_ > 0.0:
		var k := clampf((clock - born) * 5.0, 0.0, 1.0); var pop := 1.0 + 0.35 * pow(1.0 - k, 2.0); var blink := int(clock * 5.0) % 2 == 0; var ring: bool = not play.boxing.is_empty() and not play.close(); say(banner, Vector2(size.x * (0.47 if ring else 0.5), size.y * (0.89 if ring else (0.80 if play.close() else 0.27))), (62.0 if ring else 84.0 if play.close() else (140.0 if banner.length() < 11 else 104.0)) * pop, YELLOW if blink else WHITE, 0, 9.0)
	told(r)
	if not play.boxing.is_empty() and not menu: corners(r)
	elif not sheet and not play.scene and not menu and not play.close() and r.stage() == 0 and r.count() > 9 and tv.plated(): plate(r)
	if lab.on and not menu: lab.draw(get_process_delta_time())
	if touch_on() and not menu and not play.close() and r.stage() == 0 and not tv.quiet():
		var has: bool = r.holder() == r.you(); var s := spots(); var names := ["DRAW", "DRAW", "DRAW"] if r.drawing() else (boxing_names() if not play.boxing.is_empty() else ["FLIP", "PASS", "SHOOT"] if has else ["HOOK", "LIFT" if r.can_lift() else "SWITCH", "CHECK"]); if in_scrum(r): names = ["TAP", "TAP", "TAP"]
		elif not r.drawing() and play.boxing.is_empty(): offer(r, names)
		var h := held(); var real := [0, 2, 1] if set_.swap else [0, 1, 2]
		for i in 3: if not (set_.touch == 1 and i == 0 and play.boxing.is_empty()) and (not lab.on or lab.small_): dot(s[i][0], s[i][1], h >> real[i] & 1 == 1, "ABC"[i], names[real[i]], [BLUE, BLUE, RED][i])
		if r.dare() >= 0: dot(s[3][0], s[3][1] + 3.0 * sin(clock * 9.0), h >> 3 & 1 == 1, "!", "FIGHT", Color("e08a00"))
		elif shields() and (not lab.on or lab.small_): dot(s[3][0], s[3][1], h >> 3 & 1 == 1, "D", "SHIELD" if has else "BLOCK", Color("1b8f5a"))
		# the stick: a puck in a face-off circle
		var o := home if thumb >= 0 else Vector2(176, size.y - 196); var al := 1.0 if thumb >= 0 else 0.62; draw_circle(o, 96, Color(WHITE, 0.20 * al)); draw_arc(o, 94, 0, TAU, 64, Color(RED, 0.85 * al), 7.0, true)
		for q in 4: var d := Vector2.from_angle(q * PI / 2); draw_line(o + d * 94, o + d * 110, Color(RED, 0.85 * al), 7.0)
		var p := o + knob; draw_circle(p + Vector2(0, 9), 41, Color(0.02, 0.03, 0.06, al)); draw_circle(p, 41, Color(0.10, 0.11, 0.15, al)); draw_arc(p, 33, 0, TAU, 40, Color(0.26, 0.29, 0.37, al), 4.0, true)
	if play.scene and not sheet and not menu: hint()
	if play.gala != null and not menu: tv.wipe()
	if sheet and not menu: paper(r)
	if menu and page == "teams": teams(); return
	if menu and page == "signs": signs.draw(get_process_delta_time()); return
	if menu:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.06, 0.16, 0.55)); var p := panel(); board(p, 12); draw_texture_rect_region(crests, Rect2(p.position + Vector2(26, 24), Vector2(58, 58)), Rect2(18, 18, 476, 476)); draw_texture_rect_region(crests, Rect2(p.end.x - 84, p.position.y + 24, 58, 58), Rect2(530, 18, 476, 476)); say({"match": "THE MATCH", "controls": "CONTROLS", "tricks": "THE MOVES", "rules": "THE RULES", "make": "EDITORS"}.get(page, "TIME OUT"), Vector2(size.x / 2, p.position.y + 52), 58, RED)
		for i in rows.size():
			var y := p.position.y + 88 + i * step() + (step() - 48.0) / 2.0; var on := i == line
			if on: draw_rect(Rect2(p.position.x + 14, y + 3, p.size.x - 28, 42), BLUE); draw_rect(Rect2(p.position.x + 14, y + 3, 8, 42), YELLOW)
			say(rows[i][1], Vector2(p.position.x + 40, y + 24), 29, WHITE if on else NAVY, -1); if rows[i][2] != "": say(rows[i][2], Vector2(p.end.x - 40, y + 24), 29, YELLOW if on else BLUE, 1)

# two at the boards with the puck between them: which way it goes, and what to do
func in_scrum(r: Object) -> bool: var s: PackedFloat32Array = r.scrum(); return not s.is_empty() and r.you() in [int(s[0]), int(s[1])] and not r.look_on_now()
func battle(r: Object) -> void:
	var s: PackedFloat32Array = r.scrum(); if s.is_empty() or show_ > 0.0: return
	var mine := in_scrum(r); var w := 340.0 if touch_on() else 420.0; var q := Rect2(size.x / 2 - w / 2 - (110.0 if lab.on and not lab.small_ else 0.0), size.y - (118.0 if not pad else 160.0), w, 22); var k := clampf(s[2] * (1.0 if r.team(int(s[0])) == 0 else -1.0), -1.0, 1.0); var x := q.position.x + w * (0.5 + 0.5 * k)
	draw_rect(q.grow(3), NAVY); draw_rect(Rect2(q.position, Vector2(x - q.position.x, 22)), BLUE); draw_rect(Rect2(x, q.position.y, q.end.x - x, 22), RED); draw_rect(Rect2(q.get_center().x - 1, q.position.y, 2, 22), Color(WHITE, 0.5)); draw_rect(Rect2(x - 4, q.position.y - 5, 8, 32), YELLOW)
	if mine: say("TAP TO WIN THE PUCK!", q.position + Vector2(w / 2, -20), 29 if int(clock * 6.0) % 2 == 0 else 31, YELLOW, 0, 5.0)

# with a controller there are no buttons to read it from; the shield is only told a few seconds in all
var hinted := 0.0
func near_foe() -> bool:
	var p: Vector3 = play.r.place(play.r.you()).origin
	for i in play.r.count(): if play.r.team(i) == 1 and play.r.role(i) != 0 and play.r.place(i).origin.distance_to(p) < 3.5: return true
	return false
func told(r: Object) -> void:
	if not pad or menu or sheet or show_ > 0.0: return
	var t := ""
	if not play.boxing.is_empty(): var n := boxing_names(); t = "X: %s   A: %s   B: %s" % [n[0], n[2 if set_.swap else 1], n[1 if set_.swap else 2]]
	elif r.dare() >= 0: t = "R1: FIGHT!"
	elif shields() and r.holder() == r.you() and hinted < 6.0 and near_foe(): t = "HOLD R1: SHIELD THE PUCK"; hinted += get_process_delta_time()
	if t != "": var w := small.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x + 40; var q := Rect2(size.x / 2 - w / 2, size.y - 108, w, 42); draw_rect(q.grow(3), NAVY); draw_rect(q, YELLOW); say(t, q.get_center(), 26, NAVY)
# who fights whom: what each can still take, and below it his breath
func boxing_names() -> Array: return ["THROW", "JERSEY", "PUNCH"] if play.boxing[5] > 0.0 else ["GRAB", "JAB", "HOOK"]
func corners(r: Object) -> void:
	var f: Array = play.boxing; var w := 372.0
	for t in 2:
		var i := int(f[t]); var q := Rect2(size.x / 2 + (-w - 12 if t == 0 else 12.0), 106, w, 66); var c: Color = [BLUE, RED][t]; var l: int = r.line(i); var name_: String = play.men.card(t, r.role(i), l)[0]; draw_rect(q.grow(3), NAVY); draw_rect(q, WHITE); var x := q.position.x if t == 0 else q.end.x - 54
		draw_rect(Rect2(x, q.position.y, 54, 66), c); say(str(shirt(t, r.role(i), l)), Vector2(x + 27, q.position.y + 33), 32, WHITE); var e := q.position.x + 64 if t == 0 else q.end.x - 64; say(name_, Vector2(e, q.position.y + 17), 25, NAVY, -1 if t == 0 else 1)
		var full := w - 74.0; var n := 14; var one := (full - 3.0 * (n - 1)) / n; var life: float = f[7 + t * 3]
		for k in n: var at := (e + k * (one + 3)) if t == 0 else (e - (k + 1) * one - k * 3); draw_rect(Rect2(at, q.position.y + 33, one, 15), (Color("2f9e52") if life > 0.55 else (YELLOW if life > 0.27 else RED)) if life * n > k + 0.02 else Color("c4cedb"))
		var air: float = f[8 + t * 3] * full; draw_rect(Rect2(e if t == 0 else e - full, q.position.y + 53, full, 6), Color("c4cedb")); draw_rect(Rect2(e if t == 0 else e - air, q.position.y + 53, air, 6), Color("4f8fd6"))
# the one you steer: number, name, where he is from, how much breath he has left
func plate(r: Object) -> void:
	var i: int = r.you(); var t: int = r.team(i); var c: PackedStringArray = play.men.card(t, r.role(i), r.line(i)); var w := small.get_string_size(c[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x; var q := Rect2(size.x / 2 - (w + 72) / 2 - (110 if lab.on and not lab.small_ else 0), size.y - 62, w + 72, 46)
	draw_rect(q.grow(3), NAVY); draw_rect(q, WHITE); draw_rect(Rect2(q.position, Vector2(48, 46)), [BLUE, RED][t]); say(str(shirt(t, r.role(i), r.line(i))), q.position + Vector2(24, 23), 28, WHITE); say(c[0], q.position + Vector2(60, 16), 24, NAVY, -1)
	var b: float = r.breath(i); var n := 12; var one := (w - 2.0 * (n - 1)) / n; for k in n: draw_rect(Rect2(q.position.x + 60 + k * (one + 2), q.position.y + 30, one, 8), (Color("2f9e52") if b > 0.5 else (YELLOW if b > 0.22 else RED)) if b * n > k + 0.02 else Color("c4cedb"))
	if r.wits() & 16: var l: float = r.legs(i); draw_rect(Rect2(q.position.x + 60, q.position.y + 42, w, 3), Color("c4cedb")); draw_rect(Rect2(q.position.x + 60, q.position.y + 42, w * l, 3), Color("4f8fd6") if l > 0.45 else RED) # how fresh his legs are

# both teams with everything about each player
const PLACES := ["GOALKEEPER", "LEFT DEFENCE", "RIGHT DEFENCE", "LEFT WING", "CENTRE", "RIGHT WING"]
const SHORT := ["G", "LD", "RD", "LW", "C", "RW"]
const LANDS := {"FINLAND": "FIN", "CANADA": "CAN", "CZECHIA": "CZE", "NORWAY": "NOR", "GERMANY": "GER", "SWEDEN": "SWE", "DENMARK": "DEN", "RUSSIA": "RUS", "SLOVAKIA": "SVK", "LATVIA": "LAT", "SWITZERLAND": "SUI"}
var team_ := 0
func people() -> Array: # place, line
	var a := [[0, 0]]; for l in 2: for p in [3, 4, 5, 1, 2]: a.append([p, l])
	return a
func team_row(i: int) -> Rect2: return Rect2(size.x / 2 - 548, size.y / 2 - 222 + i * 45, 560, 42)
func in_teams(e: InputEvent) -> void:
	var y := 0; var other := false; var away: bool = e.is_action_pressed("ui_cancel")
	if e is InputEventScreenTouch and e.pressed:
		for i in 11: if team_row(i).has_point(e.position): line = i; play.sound("click", -14.0)
		for t in 2: if Rect2(size.x / 2 - 548 + t * 190, size.y / 2 - 296, 180, 60).has_point(e.position) and t != team_: other = true
		away = Rect2(size.x / 2 + 430, size.y / 2 - 296, 130, 60).has_point(e.position) or corner().has_point(e.position)
	if e.is_action_pressed("ui_down"): y = 1
	if e.is_action_pressed("ui_up"): y = -1
	if e.is_action_pressed("ui_left") or e.is_action_pressed("ui_right"): other = true
	if y: line = (line + y + 11) % 11; play.sound("click", -18.0)
	if other: team_ = 1 - team_; play.sound("click", -10.0)
	if away: page = ""; line = 8; list(); play.sound("click", -10.0)
func teams() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.06, 0.16, 0.62)); var m := size / 2; var c: Color = [BLUE, RED][team_]; board(Rect2(m.x - 572, m.y - 316, 1144, 632), 12)
	for t in 2: var q := Rect2(m.x - 548 + t * 190, m.y - 290, 180, 52); draw_rect(q, [BLUE, RED][t] if t == team_ else Color("dfe8f4")); say(["BLUE", "RED"][t], q.get_center(), 36, WHITE if t == team_ else NAVY)
	var x := Rect2(m.x + 436, m.y - 290, 112, 48); draw_rect(x, NAVY); say("BACK", x.get_center(), 28, WHITE); var a := people()
	for i in 11:
		var q := team_row(i); var p: int = a[i][0]; var l: int = a[i][1]; var d: PackedStringArray = play.men.card(team_, p, l); var on := i == line; if on: draw_rect(q, NAVY)
		elif i % 2 == 0: draw_rect(q, Color("e6edf6"))
		var k := WHITE if on else NAVY; var y := q.position.y + 21; draw_rect(Rect2(q.position, Vector2(46, 42)), c); say(str(shirt(team_, p, l)), Vector2(q.position.x + 23, y), 27, WHITE); say(SHORT[p], Vector2(q.position.x + 72, y), 22, YELLOW if on else c); say(d[0], Vector2(q.position.x + 98, y), 25, k, -1); say(LANDS.get(d[1], d[1]), Vector2(q.position.x + 478, y), 21, k, 1); say(d[6], Vector2(q.end.x - 26, y), 28, YELLOW if on else c)
	# the one who is chosen
	var p: int = a[line][0]; var l: int = a[line][1]; var d: PackedStringArray = play.men.card(team_, p, l); var o := Vector2(m.x + 34, m.y - 222); draw_rect(Rect2(o, Vector2(514, 124)), c); say(str(shirt(team_, p, l)), o + Vector2(54, 62), 68, WHITE); say(d[6], o + Vector2(470, 50), 52, YELLOW); say("ALL IN ALL", o + Vector2(470, 80), 13, WHITE)
	say(d[0], o + Vector2(108, 26), 28, WHITE, -1); say("%s - %s" % [PLACES[p], "FIRST LINE" if l == 0 else "SECOND LINE"] if p else PLACES[p], o + Vector2(108, 54), 19, WHITE, -1); say("%s - AGE %s" % [d[1], d[5]], o + Vector2(108, 78), 19, WHITE, -1); say("%s CM - %s KG - %s" % [d[2], d[3], ("CATCHES LEFT" if p == 0 else ("SHOOTS RIGHT" if d[4] == "R" else "SHOOTS LEFT"))], o + Vector2(108, 102), 19, WHITE, -1)
	for i in range(7, d.size()):
		var y := o.y + 146 + (i - 7) * 28.4; var v := int(d[i].get_slice("=", 1)); say(d[i].get_slice("=", 0), Vector2(o.x + 4, y), 23, NAVY, -1)
		for k in 6: draw_rect(Rect2(o.x + 246 + k * 38, y - 9, 34, 18), (c if v < 5 else Color("e0a500")) if k < v else Color("d3dcE8"))
		say(str(v), Vector2(o.x + 500, y), 25, NAVY, 1)
	if p: var y := o.y + 146 + (d.size() - 7) * 28.4; draw_rect(Rect2(o.x, y - 7, 514, 28), c); say("PLAYS AS: " + play.r.type_on(team_, p, l), Vector2(o.x + 257, y + 7), 23, YELLOW)

# while the machine is out
func hint() -> void:
	if int(clock * 1.4) % 4 == 3: return
	var q := Rect2(size.x / 2 - 190, size.y - 66, 380, 40); draw_rect(q.grow(3), NAVY); draw_rect(q, WHITE); say("PRESS FOR THE NUMBERS", q.get_center(), 25, NAVY)
# who sits in the box, and for how long: beside the score, on the side of his team
func chips(r: Object, wide: float) -> void:
	var s: PackedInt32Array = r.serving(); var n := [0, 0]
	for k in range(0, s.size(), 4):
		var t: int = r.team(s[k]); var w := 176.0; var x: float = size.x / 2 - wide - 14 - w if t == 0 else size.x / 2 + wide + 14; var under := 70.0 if t == 0 and x < 22 + maxf(142.0, small.get_string_size(play.CAMS[set_.view], HORIZONTAL_ALIGNMENT_LEFT, -1, 23).x + 28.0) + 8 else 0.0; var q := Rect2(x, 14 + under + n[t] * 44, w, 38); n[t] += 1; var c: Color = [BLUE, RED][t]; var last: bool = s[k + 2] <= 5 and int(clock * 4.0) % 2 == 0
		draw_rect(q.grow(3), NAVY); draw_rect(q, WHITE); draw_rect(Rect2(q.position, Vector2(80, 38)), c); say(str(shirt(t, r.role(s[k]), r.line(s[k]))), q.position + Vector2(40, 19), 27, WHITE); say("%d:%02d" % [s[k + 2] / 60, s[k + 2] % 60], q.position + Vector2(128, 19), 29, c if last else NAVY)
	var a: int = r.on_ice(0) + int(r.pulled(0)); var b: int = r.on_ice(1) + int(r.pulled(1)); if a == b or tv.on(): return
	var q := Rect2(size.x / 2 - 58, 104, 116, 30); if show_ > 0.0 or strip_t > 0.0 or speed_t > 0.0 or r.drawing(): return
	draw_rect(q.grow(3), NAVY); draw_rect(q, YELLOW); say("%d ON %d" % [a, b], q.get_center(), 25, NAVY)

# the match on one sheet: score, numbers, and who scored when
func paper(r: Object) -> void:
	var over: bool = r.stage() == 2; var a: PackedInt32Array = r.stats(0); var b: PackedInt32Array = r.stats(1); var q := Rect2(size.x / 2 - 520, size.y / 2 - 292, 1040, 540); draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.06, 0.16, 0.42)); board(q, 12); var x := size.x / 2; var y := q.position.y
	var won := "BLUE WINS" if a[0] >= 0 and r.score(0) > r.score(1) else "RED WINS"; if r.score(0) == r.score(1): won = "A DRAW"
	say(won if over else ["", "END OF THE 1ST PERIOD", "END OF THE 2ND PERIOD", "END OF THE 3RD PERIOD", "STILL NO WINNER"][clampi(r.period(), 1, 4)], Vector2(x, y + 52), 50, (BLUE if won == "BLUE WINS" else (RED if won == "RED WINS" else NAVY)) if over else NAVY)
	for t in 2:
		var s := -1.0 if t == 0 else 1.0; draw_texture_rect_region(crests, Rect2(x + s * 190 - 52, y + 84, 104, 104), Rect2(t * 512 + 18, 18, 476, 476)); draw_rect(Rect2(x + s * 76 - 44, y + 90, 88, 92), NAVY); say(str(r.score(t)), Vector2(x + s * 76, y + 136), 84 if r.score(t) < 10 else 62, YELLOW)
		# goals down the side
		var g: PackedInt32Array = r.goals(); var n := 0; var left: float = q.position.x + 34 if t == 0 else q.end.x - 34; var mine := []
		for k in range(0, g.size(), 9): if g[k] == t: mine.append(k)
		say("GOALS", Vector2(left, y + 106), 24, [BLUE, RED][t], int(s)); if mine.is_empty(): say("NONE", Vector2(left, y + 136), 23, Color("7b8798"), int(s))
		for k in mine.slice(maxi(0, mine.size() - 11)): var len_: int = r.length() if g[k + 1] < 4 else mini(r.length(), 300); var at: int = len_ - g[k + 2]; say("%s  %d:%02d  %s" % [["", "1ST", "2ND", "3RD", "OT"][clampi(g[k + 1], 1, 4)], at / 60, at % 60, number(t, g[k + 3], g[k + 4])], Vector2(left, y + 136 + n * 29), 23, NAVY, int(s)); n += 1
	var all := maxi(a[6] + b[6], 1); var i := 0
	for l in [["SHOTS ON GOAL", str(a[0]), str(b[0])], ["SAVES", str(a[1]), str(b[1])], ["FACE-OFFS WON", str(a[2]), str(b[2])], ["CHECKS", str(a[3]), str(b[3])], ["PASSES", "%d%%" % (a[5] * 100 / maxi(a[4], 1)), "%d%%" % (b[5] * 100 / maxi(b[4], 1))], ["TIME IN ATTACK", "%d%%" % (a[6] * 100 / all), "%d%%" % (b[6] * 100 / all)], ["PENALTIES", str(r.fouls(0)), str(r.fouls(1))], ["POWER-PLAY GOALS", str(r.power_goals(0)), str(r.power_goals(1))]]:
		var h := y + 214 + i * 32; if i % 2 == 0: draw_rect(Rect2(x - 238, h - 15, 476, 31), Color("dfe8f4"))
		say(l[0], Vector2(x, h), 25, NAVY); say(l[1], Vector2(x - 222, h), 28, BLUE, -1); say(l[2], Vector2(x + 222, h), 28, RED, 1); i += 1
	if ready_ > 1.0 and int(clock * 2.0) % 3 != 0: var w := 470.0; var k := Rect2(x - w / 2, q.end.y - 66, w, 40); draw_rect(k, BLUE); say(("PRESS FOR A NEW MATCH" if over else ("PRESS FOR OVERTIME" if r.period() == 3 else "PRESS FOR THE SHOOT-OUT" if r.period() == 4 and set_.get("draw", 0) == 0 else "PRESS FOR MORE OVERTIME" if r.period() > 3 else "PRESS FOR THE NEXT PERIOD")), k.get_center(), 27, WHITE)
