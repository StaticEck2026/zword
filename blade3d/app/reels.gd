extends "res://studio.gd"
# All recorded moves to look at, one after the other: one man alone, slower, frame by frame, from every side.
const CALLED := {"skate": "SKATING", "puckh": "STICK AND PUCK", "pl_act": "PLAYERS", "pl_fall": "FALLS", "interfer": "CHECKS", "fight": "FIGHTING", "cup": "THE CUP", "g_saves": "SAVES", "g_buterf": "BUTTERFLY", "g_ambi": "GOALIE WAITS", "g_puck": "GOALIE PUCK", "g_skate": "GOALIE SKATES", "g_action": "GOALIE MOVES", "refskate": "REF SKATES", "refcalls": "REF SIGNALS", "refambi": "REF WAITS"}
const GREEN := Color("1b8f5a")
var list_ := [] # [group, name, frames, frames a second]
var groups := []
var n := 0
var group := "skate"
var along := false # he goes where the move takes him
var round_ := true
var row := false # one move after the other
var man := 0

func length() -> int: return maxi(1, roundi((list_[n][2] - 1) * 60.0 / list_[n][3]))
func at() -> float: return f * list_[n][3] / 60.0
func fill() -> void:
	if not list_.is_empty(): return
	var all: PackedStringArray = r().reel_list()
	for g: String in CALLED:
		for i in all.size():
			var w := all[i].split("|"); if w[0] == g: list_.append([w[0], w[1].replace("_", " "), int(w[2]), float(w[3]), i]); if not g in groups: groups.append(g)
func open() -> void:
	fill(); if list_.is_empty(): h.menu = true; h.page = "make"; h.list(); return
	super.open(); mid = Vector3(0, 0.85, 0); yaw = 1.05; pitch = 0.16; dist = 4.7; playing = true; tell("ONE FINGER TURNS HIM, TWO ZOOM. THE NAME OPENS THE LIST.", 7.0)
func pick(k: int) -> void: n = posmod(k, list_.size()); group = list_[n][0]; f = 0.0; over = ""; playing = true; mid = Vector3(0, 0.85, 0)
func run(dt: float) -> void:
	super.run(dt)
	if playing and f > length() + (0.0 if list_[n][2] < 3 or not row else 20.0):
		if row: pick(n + 1)
		elif round_: f = fposmod(f, length())
		else: f = length(); playing = false
	man = r().reel_look(list_[n][4], clampf(at(), 0, list_[n][2] - 1), along)
	if along: var t: Node3D = (h.play.men.men[man] if man < h.play.men.men.size() else h.play.men.official).node; mid = mid.lerp(Vector3(t.position.x, 0.85, t.position.z), 1.0 - exp(-dt * 6.0))
func press(id: String, k: int, _at: Vector2) -> void:
	match id:
		"next": pick(n + k)
		"list": over = "" if over == "list" else "list"; group = list_[n][0]
		"pick": pick(k)
		"group": group = groups[k]
		"along": along = not along; mid = Vector3(0, 0.85, 0)
		"round": round_ = not round_; row = false
		"row": row = not row; playing = true
func draw() -> void:
	hits = []; var b := panel(); b.size.y = minf(b.size.y, 372.0); plate(b); var x := b.position.x + 14; var w := b.size.x - 28; var q: Array = list_[n]
	h.say(q[1], Vector2(b.get_center().x, b.position.y + 42), 36, h.RED); h.say(CALLED.get(q[0], q[0].to_upper()), Vector2(b.get_center().x, b.position.y + 76), 20, h.NAVY); h.say("A SINGLE POSE" if q[2] < 2 else "%d FRAMES RECORDED, %.1f SECONDS" % [q[2], (q[2] - 1) / q[3]], Vector2(b.get_center().x, b.position.y + 104), 16, Color("5d6f88"))
	var y := b.position.y + 126; var half := (w - 8) / 2.0
	btn(Rect2(x, y, half, 50), "< BEFORE", "next", -1, h.NAVY, 22); btn(Rect2(x + half + 8, y, half, 50), "NEXT >", "next", 1, h.NAVY, 22); y += 58
	btn(Rect2(x, y, w, 50), "LIST OF ALL %d" % list_.size(), "list", 0, h.BLUE, 24); y += 58
	btn(Rect2(x, y, half, 50), "MOVES ALONG" if along else "STAYS HERE", "along", 0, GREEN if along else h.NAVY, 20); btn(Rect2(x + half + 8, y, half, 50), "AGAIN, AGAIN" if round_ else "ONLY ONCE", "round", 0, GREEN if round_ else h.NAVY, 20); y += 58
	btn(Rect2(x, y, w, 50), "ONE AFTER THE OTHER: " + ("ON" if row else "OFF"), "row", 0, GREEN if row else h.NAVY, 20)
	transport(20.0); ruler(); hand(); bar_(); h.say("%s   %d OF %d" % [CALLED.get(q[0], q[0].to_upper()), n + 1, list_.size()], Vector2(74, 82), 17, h.WHITE, -1, 2.0); say_it()
	if over == "list": choose()
func bar_() -> void:
	btn(Rect2(16, 16, 48, 50), "<", "next", -1, h.NAVY, 30); var q := Rect2(70, 16, 300, 50); btn(q, list_[n][1], "list", 0, h.WHITE, 26); h.draw_rect(Rect2(q.position.x, q.end.y - 5, q.size.x, 5), h.YELLOW); btn(Rect2(376, 16, 48, 50), ">", "next", 1, h.NAVY, 30); btn(Rect2(h.size.x - 136, 16, 120, 50), "DONE", "done", 0, GREEN, 21)
func choose() -> void:
	h.draw_rect(Rect2(Vector2.ZERO, h.size), Color(0.03, 0.06, 0.16, 0.78)); hits.append([Rect2(Vector2.ZERO, h.size), "close", 0]); var w: float = (h.size.x - 40.0) / 8.0
	for i in groups.size(): btn(Rect2(20 + (i % 8) * w, 18 + (i / 8) * 50, w - 8, 42), CALLED.get(groups[i], groups[i].to_upper()), "group", i, h.YELLOW if groups[i] == group else h.NAVY, 15)
	var mine := range(list_.size()).filter(func(i): return list_[i][0] == group); var cols := 7; w = (h.size.x - 40.0) / cols; var rows := maxi(ceili(mine.size() / float(cols)), 1); var high := minf(54.0, (h.size.y - 146.0) / rows)
	for k in mine.size(): btn(Rect2(20 + (k % cols) * w, 130 + (k / cols) * high, w - 8, high - 7), list_[mine[k]][1], "pick", mine[k], h.RED if mine[k] == n else h.BLUE, 20)
