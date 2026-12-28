extends Control
# what the big screen over the ice shows
var r: Object
var hud: Control
var goal := false
func say(t: String, at: Vector2, px: float, c: Color) -> void: var f: FontFile = hud.big if px > 44.0 else hud.small; draw_string(f, at - Vector2(f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px)).x * 0.5, -px * 0.38), t, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px), c)
func _draw() -> void:
	var z := size; draw_rect(Rect2(Vector2.ZERO, z), Color("0a1230")); if r == null: return
	if goal:
		var on := int(hud.clock * 6.0) % 2 == 0; var c := [Color("1c4fb8"), Color("c21f30")]; var g: PackedInt32Array = r.goals(); var t: int = g[g.size() - 9] if g.size() else 0
		for i in 9: var x := z.x * (i / 8.0 * 1.4 - 0.3) + (0.0 if on else 48.0); draw_colored_polygon(PackedVector2Array([Vector2(x, 0), Vector2(x + 48, 0), Vector2(x - 60, z.y), Vector2(x - 108, z.y)]), c[t])
		say("GOAL!", z / 2, 230, Color("f5c21a") if on else Color.WHITE); return
	for t in 2:
		var x := z.x * (0.22 if t == 0 else 0.78); draw_rect(Rect2(z.x * 0.5 * t, 0, z.x * 0.5, 14), [Color("1c4fb8"), Color("c21f30")][t]); draw_texture_rect_region(hud.crests, Rect2(x - 62, 34, 124, 124), Rect2(t * 512 + 18, 18, 476, 476)); say(str(r.score(t)), Vector2(x, 262), 190, Color("f5c21a")); say(["BLUE", "RED"][t], Vector2(x, 382), 60, Color.WHITE)
	if r.clock() >= 0.0: say(hud.clock_text() if r.clock() >= 10.0 else str(int(ceilf(r.clock()))), Vector2(z.x / 2, 220), 74, Color.WHITE); say(["", "1ST", "2ND", "3RD", "OT"][clampi(r.period(), 1, 4)], Vector2(z.x / 2, 300), 50, Color("9fc0ff"))
	draw_rect(Rect2(0, z.y - 12, z.x, 12), Color("f5c21a"))
