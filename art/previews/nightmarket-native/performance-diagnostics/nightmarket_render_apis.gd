extends SceneTree
func _initialize() -> void:
	for method: Dictionary in ClassDB.class_get_method_list("RenderingServer"):
		var name: String = method.name
		if name.contains("current_rendering"):
			print(JSON.stringify(method))
	quit()
