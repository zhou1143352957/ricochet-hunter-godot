extends SceneTree
func _initialize() -> void:
	for property: Dictionary in ProjectSettings.get_property_list():
		var name: String = property.name
		if name.begins_with("rendering/renderer/rendering_method") or name.begins_with("rendering/rendering_device/driver") or name.begins_with("display/window/vsync"):
			print(name, " = ", ProjectSettings.get_setting(name))
	quit()
