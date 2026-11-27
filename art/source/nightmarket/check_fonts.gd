extends SceneTree

func _initialize() -> void:
	var characters: Dictionary = {}
	var failed := false
	for file_name in DirAccess.get_files_at("res://scripts"):
		if file_name.ends_with(".gd"):
			for character in FileAccess.get_file_as_string("res://scripts/" + file_name):
				if character.unicode_at(0) > 127:
					characters[character] = true
	for file_name in ["NotoSansSC-Regular.ttf", "NotoSansSC-Semibold.ttf", "NotoSerifSC-Semibold.ttf"]:
		var font := load("res://assets/fonts/" + file_name) as FontFile
		var missing := ""
		for character: String in characters:
			if not font.has_char(character.unicode_at(0)):
				missing += character
		print(file_name, " missing: ", missing)
		failed = failed or not missing.is_empty()
	quit(1 if failed else 0)
