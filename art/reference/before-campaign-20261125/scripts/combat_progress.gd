class_name CombatProgress
extends RefCounted

const SAVE_PATH := "user://ricochet-progress.json"
const VERSION := 2
const DEFAULT_MUSIC_VOLUME := 0.55
const DEFAULT_SOUND_VOLUME := 0.8

static func new_progress() -> Dictionary:
	return {"version": VERSION, "records": {}, "musicVolume": DEFAULT_MUSIC_VOLUME, "soundVolume": DEFAULT_SOUND_VOLUME}

static func record_completion(progress: Dictionary, level_id: int, stars: int, shots: int) -> Dictionary:
	var next: Dictionary = progress.duplicate(true)
	var key := str(level_id)
	if next.records.has(key):
		var previous: Dictionary = next.records[key]
		next.records[key] = {"stars": maxi(stars, int(previous.stars)), "shots": mini(shots, int(previous.shots))}
	else:
		next.records[key] = {"stars": stars, "shots": shots}
	return next

static func load_progress(path: String = SAVE_PATH) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {"data": new_progress()}
	var file: FileAccess = FileAccess.open(path, FileAccess.READ)
	if file == null:
		return {"error": "The battle record could not be opened: " + error_string(FileAccess.get_open_error())}
	var json := JSON.new()
	var error: Error = json.parse(file.get_as_text())
	file.close()
	if error != OK:
		return {"error": "The battle record contains invalid JSON: " + json.get_error_message()}
	var data: Variant = json.data
	var format_error := _format_error(data)
	if not format_error.is_empty():
		return {"error": format_error}
	if data.version == 1:
		# Upgrade once and replace atomically; best scores remain in the same file.
		var upgraded := new_progress()
		upgraded.records = data.records.duplicate(true)
		if data.muted:
			upgraded.musicVolume = 0.0
			upgraded.soundVolume = 0.0
		var migration_error := save_progress(upgraded, path)
		if migration_error != OK:
			return {"error": "The audio preferences could not be migrated: " + error_string(migration_error)}
		return {"data": upgraded}
	return {"data": data}

static func _format_error(data: Variant) -> String:
	if not data is Dictionary or not data.get("records") is Dictionary:
		return "The battle record has an invalid format."
	if data.get("version") == 1:
		if not data.get("muted") is bool:
			return "The legacy audio preference is invalid."
	elif data.get("version") == VERSION:
		for field: String in ["musicVolume", "soundVolume"]:
			var value: Variant = data.get(field)
			if not (value is float or value is int) or not is_finite(float(value)) or value < 0.0 or value > 1.0:
				return "The audio volume is outside the valid range."
	else:
		return "The battle record has an unsupported version."
	for record: Variant in data.records.values():
		if not record is Dictionary or not record.has("stars") or not record.has("shots"):
			return "The battle record contains an invalid score."
		if not (record.stars is float or record.stars is int) or not (record.shots is float or record.shots is int):
			return "The battle score must contain whole numbers."
		if record.stars != int(record.stars) or record.shots != int(record.shots) or record.stars < 1 or record.stars > 3 or record.shots < 1:
			return "The battle score is outside the valid range."
	return ""

static func save_progress(progress: Dictionary, path: String = SAVE_PATH) -> Error:
	# Replace only after writing and flushing the complete record. This prevents
	# interruption during a save from truncating an existing best score.
	var temporary_path := path + ".tmp"
	var file: FileAccess = FileAccess.open(temporary_path, FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(JSON.stringify(progress))
	file.flush()
	var error: Error = file.get_error()
	file.close()
	if error != OK:
		return error
	return DirAccess.rename_absolute(temporary_path, path)
