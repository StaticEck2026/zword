extends SceneTree
func _initialize() -> void:
	var r: Object = ClassDB.instantiate("Rules"); print("rust ", r != null and r.tick() == 1 and r.tick() == 2); quit()
