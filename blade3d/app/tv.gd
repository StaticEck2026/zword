extends RefCounted
# What a broadcast lays over the picture, painted like the boards of the rink: the score with shots and power play, cards for goals,
# penalties, periods and the teams, the marks of a shoot-out, and whatever is said while something is shown again.
var h: Control
var card := {} # kind, team, number, name, top, low, age, till
var fact := {}
var big := {}
var period := -1
var drew := false
var minute := -1
var rest := 0 # face-offs since the last fact
var which := 0
func on() -> bool: return h.play.gala != null and h.play.gala.on(2)
func restart() -> void: card = {}; fact = {}; big = {}; period = -1; drew = false; minute = -1; rest = 0
func quiet() -> bool: return holds() or h.play.gala.hush or h.play.r.duel() == 1 or h.play.gala.tapping > 0.0
func plated() -> bool: return not quiet() and fact.get("kind", "") != "man"
func holds() -> bool: return not card.is_empty() # the buttons make room for it
const NTH := ["", "1ST", "2ND", "3RD", "4TH", "5TH", "6TH", "7TH", "8TH"]
func goal(side: int) -> void:
	var r: Object = h.play.r; var g: PackedInt32Array = r.goals(); var k := g.size() - 9; if k < 0: return
	var n := 0; for i in range(0, g.size(), 9): n += int(g[i] == side and g[i + 3] == g[k + 3] and g[i + 4] == g[k + 4])
	var c: PackedStringArray = h.play.men.card(side, g[k + 3], g[k + 4]); var help := ""
	for j in [5, 7]: if g[k + j] >= 0: help += (" AND " if help != "" else "HELP: ") + h.number(side, g[k + j], g[k + j + 1])
	card = {"team": side, "number": h.shirt(side, g[k + 3], g[k + 4]), "name": c[0], "top": ("POWER-PLAY GOAL" if r.more() else "GOAL") + ("" if n < 2 else " - HIS %s TONIGHT" % NTH[mini(n, 8)]), "low": help if help != "" else "ON HIS OWN", "age": 0.0, "till": 5.0}
func penalty(foul: String, who: int, time: String) -> void:
	var r: Object = h.play.r; var t: int = r.team(who); card = {"team": t, "number": h.shirt(t, r.role(who), r.line(who)), "name": h.play.men.card(t, r.role(who), r.line(who))[0], "top": "PENALTY", "low": foul + (" - " + time if time != "" else ""), "age": 0.0, "till": 4.2}
func shooter(who: int) -> void:
	var r: Object = h.play.r; var t: int = r.team(who); card = {}; fact = {"kind": "man", "team": t, "text": "%d %s" % [h.shirt(t, r.role(who), r.line(who)), h.play.men.card(t, r.role(who), r.line(who))[0]], "top": "%s, ATTEMPT %d" % [["BLUE", "RED"][t], r.tries(t).size() + 1], "age": 0.0, "till": 3.4}
# before a period
func opens() -> void:
	var r: Object = h.play.r; var p: int = r.period(); period = p; var t: String; var low: String
	if r.duel() >= 0: t = "SHOOT-OUT"; low = "THREE EACH, THEN ONE BY ONE"
	elif p > 3: t = "OVERTIME" if p == 4 else "OVERTIME %d" % (p - 3); low = "THE NEXT GOAL WINS"
	else: t = h.NTH[clampi(p, 1, 3)]; var a: PackedInt32Array = r.stats(0); var b: PackedInt32Array = r.stats(1); low = "BLUE AGAINST RED" if p == 1 else "SHOTS %d - %d     CHECKS %d - %d" % [a[0], b[0], a[3], b[3]]
	big = {"text": t, "low": low, "age": 0.0, "till": 2.3}
func facts() -> void:
	var r: Object = h.play.r; var a: PackedInt32Array = r.stats(0); var b: PackedInt32Array = r.stats(1); if a[0] + b[0] < 5: return
	which += 1; var q: Array = [["SHOTS ON GOAL", a[0], b[0]], ["FACE-OFFS WON", a[2], b[2]], ["CHECKS", a[3], b[3]], ["TIME IN ATTACK", a[6] * 100 / maxi(a[6] + b[6], 1), b[6] * 100 / maxi(a[6] + b[6], 1)], ["SAVES", a[1], b[1]]][which % 5]
	fact = {"kind": "two", "top": q[0], "a": q[1], "b": q[2], "unit": "%" if q[0] == "TIME IN ATTACK" else "", "age": 0.0, "till": 4.2}
func run(dt: float) -> void:
	var r: Object = h.play.r; if r == null or h.play.paused: return
	for d: Dictionary in [card, fact, big]: if not d.is_empty(): d.age += dt
	if not card.is_empty() and card.age > card.till: card = {}
	if not card.is_empty() and card.age > 1.0 and r.drawing(): card.till = minf(card.till, card.age + 0.2)
	if not big.is_empty() and not r.drawing() and r.duel() < 0 and not h.play.gala.busy(): big.till = minf(big.till, big.age + 0.2)
	if not fact.is_empty() and fact.age > fact.till: fact = {}
	if not big.is_empty() and big.age > big.till: big = {}
	if not on() or h.sheet or h.play.scene or h.play.gala.busy() or r.stage() != 0: drew = false; return
	if r.drawing() and not drew and r.period() == period and card.is_empty(): rest += 1; if rest >= 2 and r.duel() < 0: rest = 0; facts()
	if r.period() != period and (r.drawing() or r.duel() >= 0) and r.clock() >= 0.0: opens()
	drew = r.drawing(); var s: float = r.clock()
	if s > 0.0 and s <= 60.0 and minute != r.period() and r.length() > 60: minute = r.period(); h.note("LAST MINUTE OF THE %s" % ["", "1ST PERIOD", "2ND PERIOD", "3RD PERIOD", "OVERTIME"][clampi(r.period(), 1, 4)], 3.0)

# ---------------------------------------------------------------- painting
func slab(q: Rect2, c: Color) -> void: h.draw_rect(q.grow(3), h.NAVY); h.draw_rect(q, c)
func crest(t: int, q: Rect2) -> void: h.draw_texture_rect_region(h.crests, q, Rect2(t * 512 + 18, 18, 476, 476))
func marks(r: Object, mid: float, y: float, t: int) -> void:
	var s: PackedByteArray = r.tries(t); var n := maxi(3, s.size() + (1 if r.duel() == t and r.duel_won() < 0 and s.size() >= 3 else 0)); var from := maxi(0, n - 6); var x := mid - (n - from - 1) * 13.5
	for k in range(from, n):
		var at := Vector2(x + (k - from) * 27.0, y); var mine: bool = k == s.size() and r.duel() == t
		h.draw_circle(at, 10.5, h.WHITE if k < s.size() else Color(h.WHITE, 0.28))
		if k < s.size():
			if s[k] == 1: h.draw_circle(at, 8.0, Color("2f9e52"))
			else: for e in [-1.0, 1.0]: h.draw_line(at + Vector2(-5, -5 * e), at + Vector2(5, 5 * e), h.RED, 4.0)
		elif mine and int(h.clock * 4.0) % 2 == 0: h.draw_arc(at, 9.0, 0, TAU, 24, h.YELLOW, 3.0, true)
# the score at the top: shots below it, and how long a side is still one short
func bug(r: Object) -> float:
	var timed: bool = r.clock() >= 0.0; var wide := 302.0 if timed else 222.0; var m := Rect2(h.size.x / 2 - wide, 12, wide * 2, 60); var low := Rect2(h.size.x / 2 - wide + 18, 72, wide * 2 - 36, 27); var duel: bool = r.duel() >= 0
	h.draw_rect(low.grow_individual(3, 0, 3, 3), h.NAVY); h.draw_rect(low, Color("1b2a56")); h.board(m, 7)
	for t in 2:
		var s := -1.0 if t == 0 else 1.0; var x := h.size.x / 2; var off := 104.0 if timed else 32.0; crest(t, Rect2(x + s * (wide - 32) - 22, 20, 44, 44)); h.say(["BLUE", "RED"][t], Vector2(x + s * (off + 74), 42), 27, [h.BLUE, h.RED][t]); h.draw_rect(Rect2(x + s * off - 30, 20, 60, 42), h.NAVY); h.say(str(r.score(t)), Vector2(x + s * off, 42), 45 if r.score(t) < 10 else 38, h.YELLOW)
		if r.duel() == t and not r.drawing(): h.draw_rect(Rect2(x + s * (off + 74) - 30, 58, 60, 3), h.YELLOW)
		if duel: marks(r, x + s * 103, 85, t)
		else: h.say("SHOTS %d" % r.stats(t)[0], Vector2(x + s * (wide - 34), 86), 20, h.WHITE, int(s))
	if timed:
		var late: bool = r.clock() < 10.0 and r.stage() == 0 and not duel; var x := h.size.x / 2; h.draw_rect(Rect2(x - 64, 19, 128, 44), h.NAVY)
		if duel: h.say("SHOOT", Vector2(x, 31), 25, h.YELLOW); h.say("OUT", Vector2(x, 54), 21, h.WHITE)
		else: h.say(h.clock_text(), Vector2(x, 34), 30, h.YELLOW if not late or int(h.clock * 4.0) % 2 == 0 else h.WHITE); h.say(["", "1ST", "2ND", "3RD", "OVERTIME"][clampi(r.period(), 1, 4)], Vector2(x, 55), 15, h.WHITE)
	# one side is short
	var a: int = r.on_ice(0) + int(r.pulled(0)); var b: int = r.on_ice(1) + int(r.pulled(1))
	if a != b and not duel:
		var s: PackedInt32Array = r.serving(); var left := -1; for k in range(0, s.size(), 4): if s[k + 3] == 1 and (left < 0 or s[k + 2] < left): left = s[k + 2]
		var q := Rect2(h.size.x / 2 - 92, 74, 184, 24); h.draw_rect(q, h.YELLOW if left < 0 or left > 5 or int(h.clock * 4.0) % 2 == 0 else h.WHITE); h.say("%d ON %d" % [a, b] + ("   %d:%02d" % [left / 60, left % 60] if left >= 0 else ""), q.get_center() + Vector2(0, 1), 21, h.NAVY)
	return wide
func slide(d: Dictionary) -> float: return smoothstep(0.0, 0.22, d.age) * smoothstep(0.0, 0.22, d.till - d.age)
# number, name and what he did
func draw_card(y: float) -> void:
	if card.is_empty(): return
	var k := slide(card); var name_w: float = h.small.get_string_size(card.name, HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x; var low_w: float = h.small.get_string_size(card.low, HORIZONTAL_ALIGNMENT_LEFT, -1, 23).x; var w: float = maxf(maxf(name_w, low_w) + 214.0, 440.0) * k; if w < 120.0: return
	var q := Rect2(h.size.x / 2 - w / 2, y, w, 104); var c: Color = [h.BLUE, h.RED][card.team]; h.board(q, 8); h.draw_rect(Rect2(q.position + Vector2(0, 8), Vector2(96, 88)), c); if k < 0.98: return
	h.say(str(card.number), q.position + Vector2(48, 53), 62, h.WHITE); h.say(card.top, q.position + Vector2(112, 23), 19, c, -1); h.say(card.name, q.position + Vector2(112, 51), 34, h.NAVY, -1); h.say(card.low, q.position + Vector2(112, 80), 21, Color("44536e"), -1); crest(card.team, Rect2(q.end.x - 82, q.position.y + 20, 66, 66))
func draw_fact() -> void:
	if fact.is_empty(): return
	var k := slide(fact); var w := 384.0; var man_: bool = fact.kind == "man"; var q := Rect2(h.size.x / 2 - w * k / 2, h.size.y - (92 if man_ else 142), w * k, 68 if man_ else 60); if k < 0.1: return
	slab(q, h.WHITE); if k < 0.97: return
	if man_: h.draw_rect(Rect2(q.position, Vector2(10, 68)), [h.BLUE, h.RED][fact.team]); h.say(fact.top, q.position + Vector2(w / 2 + 5, 16), 18, [h.BLUE, h.RED][fact.team]); h.say(fact.text, q.position + Vector2(w / 2 + 5, 45), 30, h.NAVY); return
	h.say(fact.top, q.position + Vector2(w / 2, 17), 21, h.NAVY); var all: float = maxf(fact.a + fact.b, 1.0); var n: float = 226.0; var x := q.position.x + (w - n) / 2; var cut: float = n * fact.a / all * smoothstep(0.2, 0.8, fact.age) + n * 0.5 * (1.0 - smoothstep(0.2, 0.8, fact.age)); h.draw_rect(Rect2(x, q.position.y + 34, cut - 2, 14), h.BLUE); h.draw_rect(Rect2(x + cut + 2, q.position.y + 34, n - cut - 2, 14), h.RED)
	h.say("%d%s" % [fact.a, fact.unit], Vector2(q.position.x + 38, q.position.y + 41), 30, h.BLUE); h.say("%d%s" % [fact.b, fact.unit], Vector2(q.end.x - 38, q.position.y + 41), 30, h.RED)
func draw_big(r: Object) -> void:
	if big.is_empty(): return
	var k := slide(big); var w := 640.0; var q := Rect2(h.size.x / 2 - w / 2, h.size.y * 0.5 - 130 * k - 44, w, 232 * k); if k < 0.1: return
	h.board(q, 12.0 * k); if k < 0.97: return
	h.say(big.text, q.position + Vector2(w / 2, 54), 58, h.RED); h.say(big.low, q.position + Vector2(w / 2, 198), 25, h.NAVY)
	for t in 2: var s := -1.0 if t == 0 else 1.0; crest(t, Rect2(q.position.x + w / 2 + s * 196 - 46, q.position.y + 88, 92, 92)); h.draw_rect(Rect2(q.position.x + w / 2 + s * 70 - 42, q.position.y + 92, 84, 84), h.NAVY); h.say(str(r.score(t)), Vector2(q.position.x + w / 2 + s * 70, q.position.y + 136), 76 if r.score(t) < 10 else 58, h.YELLOW)
# while something is shown
func shown(r: Object) -> void:
	var g: Node3D = h.play.gala
	if g.filming():
		var q := Rect2(24, 20, 196, 54); h.board(q, 7); h.draw_circle(q.position + Vector2(28, 27), 9, h.RED if int(h.clock * 2.5) % 2 == 0 else Color("c9d5e4")); h.say("REPLAY", q.position + Vector2(112, 28), 36, h.NAVY); var t: String = g.LOOKS[g.look][3]; var w: float = h.small.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x + 28; slab(Rect2(30, 84, w, 32), h.YELLOW); h.say(t, Vector2(30 + w / 2, 101), 22, h.NAVY)
		draw_card(h.size.y - 136)
	elif g.showing():
		var n: int = g.list_.size(); var now: float = r.entering().x / 60.0
		if now < 2.4:
			var k := smoothstep(0.15, 0.5, now) * smoothstep(2.4, 2.1, now); var w := 800.0 * k; var q := Rect2(h.size.x / 2 - w / 2, h.size.y * 0.66, w, 128)
			if w > 60: h.board(q, 10)
			if k > 0.97: crest(0, Rect2(q.position + Vector2(24, 18), Vector2(92, 92))); crest(1, Rect2(q.end - Vector2(116, 110), Vector2(92, 92))); h.say("BLUE AGAINST RED", q.position + Vector2(w / 2, 52), 50, h.RED); h.say("TONIGHT IN THE RINK", q.position + Vector2(w / 2, 92), 26, h.NAVY)
		elif n > 0:
			var q := Rect2(28, h.size.y - 352, 440, 320); h.board(q, 9); h.draw_rect(Rect2(q.position + Vector2(0, 9), Vector2(440, 44)), h.BLUE); h.say("THE HOME TEAM", q.position + Vector2(220, 31), 32, h.WHITE)
			for i in n:
				var who: int = g.list_[i]; var y := q.position.y + 75 + i * 39; var c: PackedStringArray = h.play.men.card(0, r.role(who), r.line(who)); if i == n - 1 and n < 6: h.draw_rect(Rect2(q.position.x + 6, y - 18, 428, 37), h.YELLOW)
				h.draw_rect(Rect2(q.position.x + 14, y - 15, 46, 31), h.BLUE); h.say(str(h.shirt(0, r.role(who), r.line(who))), Vector2(q.position.x + 37, y), 25, h.WHITE); h.say(c[0], Vector2(q.position.x + 72, y), 26, h.NAVY, -1); h.say(h.SHORT[r.role(who)], Vector2(q.end.x - 18, y), 23, h.BLUE, 1)
	var t := "PRESS TO GO ON" if h.pad else "TOUCH TO GO ON"; var w: float = h.small.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x + 26; var q := Rect2(h.size.x - w - 26, h.size.y - 54, w, 30); slab(q, h.WHITE); h.say(t, q.get_center() + Vector2(0, 1), 20, h.NAVY)
# a piece of the boards goes across the picture, both crests on it
func wipe() -> void:
	var t: float = h.play.gala.wipe; if t > 0.78: return
	var w: float = h.size.x + 420.0; var x := lerpf(-w - 260.0, h.size.x + 260.0, smoothstep(0.0, 1.0, clampf(t / 0.68, 0.0, 1.0))) if t < 0.68 else h.size.x + 300.0; var lean := 130.0; var tall: float = h.size.y
	var strip := func(a: float, b: float, c: Color) -> void: h.draw_colored_polygon(PackedVector2Array([Vector2(x + a + lean, 0), Vector2(x + b + lean, 0), Vector2(x + b - lean, tall), Vector2(x + a - lean, tall)]), c)
	strip.call(0.0, w, h.NAVY); strip.call(16.0, 70.0, h.YELLOW); strip.call(82.0, w - 82.0, h.WHITE); strip.call(w - 70.0, w - 16.0, h.BLUE); strip.call(w - 130.0, w - 88.0, h.RED); var c := Vector2(x + w / 2, tall / 2); for s in 2: crest(s, Rect2(c + Vector2(-250 if s == 0 else 30, -110), Vector2(220, 220)))
