class_name CombatProgress
extends RefCounted

const SAVE_PATH := "user://ricochet-progress.json"

static func new_progress() -> Dictionary:
	return {"version": 1, "records": {}, "muted": false}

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
	if not data is Dictionary or data.get("version") != 1 or not data.get("records") is Dictionary or not data.get("muted") is bool:
		return {"error": "The battle record has an invalid format."}
	for record: Variant in data.records.values():
		if not record is Dictionary or not record.has("stars") or not record.has("shots"):
			return {"error": "The battle record contains an invalid score."}
		if not (record.stars is float or record.stars is int) or not (record.shots is float or record.shots is int):
			return {"error": "The battle score must contain whole numbers."}
		if record.stars != int(record.stars) or record.shots != int(record.shots) or record.stars < 1 or record.stars > 3 or record.shots < 1:
			return {"error": "The battle score is outside the valid range."}
	return {"data": data}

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
