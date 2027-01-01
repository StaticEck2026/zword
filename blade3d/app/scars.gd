extends Node
# Every cut of a skate and every heap of snow stays where it was made till the machine comes: a picture of the whole ice, three
# centimetres to the point, that is only ever painted further. Red: cuts, green: snow.
const WIDE := 2048
const TALL := 870
var port: SubViewport
var hand: Node2D
var cuts := [] # from, to, how wide, how strong
var heaps := [] # where, how wide, how strong, which way, how long
var since := 0.0
var puff: ImageTexture
var main: Node3D
var used := false
func at(p: Vector3) -> Vector2: return Vector2((p.x + 30.48) / 60.96 * WIDE, (p.z + 12.95) / 25.9 * TALL)
func start(m: Node3D) -> void:
	main = m; port = SubViewport.new(); port.size = Vector2i(WIDE, TALL); port.disable_3d = true; port.transparent_bg = false; port.render_target_clear_mode = SubViewport.CLEAR_MODE_ONCE; port.render_target_update_mode = SubViewport.UPDATE_ONCE; port.msaa_2d = Viewport.MSAA_DISABLED; add_child(port)
	var b := ColorRect.new(); b.color = Color.BLACK; b.size = Vector2(WIDE, TALL); b.visible = true; port.add_child(b); b.name = "Clear"
	hand = Node2D.new(); var a := CanvasItemMaterial.new(); a.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD; hand.material = a; hand.draw.connect(paint); port.add_child(hand)
	var n := 32; var im := Image.create(n, n, false, Image.FORMAT_RGBA8); var g := RandomNumberGenerator.new(); g.seed = 3
	for y in n: for x in n: var d := Vector2(x - n * 0.5 + 0.5, y - n * 0.5 + 0.5).length() / (n * 0.5); im.set_pixel(x, y, Color(1, 1, 1, clampf(pow(maxf(1.0 - d, 0.0), 1.2) * g.randf_range(0.35, 1.25), 0.0, 1.0)))
	puff = ImageTexture.create_from_image(im); var ice: ShaderMaterial = main.material("ice"); ice.set_shader_parameter("scars", port.get_texture())
var skated := 0.0 # metres since the machine was here
func clean() -> void: skated = 0.0; cuts.clear(); heaps.clear(); since = 9.0; fresh = true; used = false
var fresh := true
func less() -> float: return 1.0 / (1.0 + pow(skated / 45000.0, 2.0)) # where all is cut up already it can hardly get worse
func cut(a: Vector3, b: Vector3, wide: float, strong: float) -> void: skated += (b - a).length(); if cuts.size() < 900: cuts.append([at(a), at(b), wide, strong * less()])
func heap(p: Vector3, wide: float, strong: float, way := Vector2.RIGHT, long := 1.0) -> void: if heaps.size() < 300: heaps.append([at(p), wide * WIDE / 60.96, strong * less(), way.angle(), long])
func paint() -> void:
	for c in cuts: hand.draw_line(c[0], c[1], Color(c[3], 0, 0, 1), c[2], false)
	for p in heaps: hand.draw_set_transform(p[0], p[3], Vector2(p[4], 1.0)); hand.draw_texture_rect(puff, Rect2(-p[1], -p[1], p[1] * 2.0, p[1] * 2.0), false, Color(0, 1, 0, p[2]))
	hand.draw_set_transform(Vector2.ZERO)
func run(dt: float, on: bool, worn: float) -> void:
	main.material("ice").set_shader_parameter("scarred", 1.0 if on else 0.0); main.material("ice").set_shader_parameter("drift", worn if on else 0.0)
	since += dt; if not on: cuts.clear(); heaps.clear(); return
	if since < 0.10 or cuts.is_empty() and heaps.is_empty() and not fresh: return
	since = 0.0; (port.get_node("Clear") as ColorRect).visible = fresh; fresh = false; hand.queue_redraw(); port.render_target_clear_mode = SubViewport.CLEAR_MODE_NEVER; port.render_target_update_mode = SubViewport.UPDATE_ONCE; used = true; if not waiting: waiting = true; later()
var waiting := false
func later() -> void: await RenderingServer.frame_post_draw; cuts.clear(); heaps.clear(); waiting = false
