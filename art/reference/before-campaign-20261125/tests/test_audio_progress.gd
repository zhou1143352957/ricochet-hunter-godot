extends SceneTree

const Progress = preload("res://scripts/combat_progress.gd")
var assertions := 0
var failures := 0
var _directory := "user://qa/audio-progress-%d-%d" % [OS.get_process_id(), Time.get_ticks_usec()]
var _path: String

func check(condition: bool, message: String) -> void:
	assertions += 1
	if not condition:
		failures += 1
		printerr("FAIL: ", message)

func write_text(text: String) -> void:
	var file := FileAccess.open(_path, FileAccess.WRITE)
	assert(file != null, "The isolated test record must be writable.")
	file.store_string(text)
	file.close()

func write_record(record: Variant) -> void:
	write_text(JSON.stringify(record))

func stored_record() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(_path))

func _initialize() -> void:
	_path = _directory + "/records.json"
	check(DirAccess.make_dir_recursive_absolute(_directory) == OK, "The test creates only its own isolated record directory")
	_test_current_preferences()
	_test_legacy_migration()
	_test_invalid_records()
	check(DirAccess.remove_absolute(_path) == OK, "The test removes its own record")
	check(DirAccess.remove_absolute(_directory) == OK, "The test removes its own empty directory")
	print("AUDIO PROGRESS TESTS: ", assertions - failures, "/", assertions, " assertions passed")
	quit(1 if failures else 0)

func _test_current_preferences() -> void:
	var initial := Progress.new_progress()
	check(initial == {"version": 2, "records": {}, "musicVolume": 0.55, "soundVolume": 0.8}, "New records contain exactly the current independent volume schema")
	var missing := Progress.load_progress(_path)
	check(missing.has("data") and missing.data == initial, "A first launch uses the supplied music and game sound defaults")
	var edited := initial.duplicate(true)
	edited.musicVolume = 0.23
	edited.soundVolume = 0.71
	var scored := Progress.record_completion(edited, 1, 3, 4)
	check(edited.records.is_empty() and initial.musicVolume == 0.55, "Recording scores preserves caller data")
	check(scored.musicVolume == 0.23 and scored.soundVolume == 0.71, "Recording scores preserves both independent audio preferences")
	check(Progress.save_progress(scored, _path) == OK, "The new score and slider values save atomically")
	var loaded := Progress.load_progress(_path)
	check(loaded.has("data") and loaded.data.version == 2, "Loading accepts the current version")
	check(loaded.data.musicVolume == 0.23 and loaded.data.soundVolume == 0.71, "The real file roundtrip retains distinct slider values")
	check(loaded.data.records["1"].stars == 3 and loaded.data.records["1"].shots == 4, "The real file roundtrip retains the best score")
	check(not loaded.data.has("muted") and not FileAccess.file_exists(_path + ".tmp"), "The current state has no legacy mute flag or pending replacement")
	scored.musicVolume = 0.0
	scored.soundVolume = 1.0
	check(Progress.save_progress(scored, _path) == OK, "The exact slider endpoints save")
	loaded = Progress.load_progress(_path)
	check(loaded.has("data") and loaded.data.musicVolume == 0.0 and loaded.data.soundVolume == 1.0, "Silent music and full game sound remain independent after restart")

func _test_legacy_migration() -> void:
	var scores := {"1": {"stars": 3, "shots": 4}, "2": {"stars": 2, "shots": 6}}
	write_record({"version": 1, "records": scores, "muted": false})
	var loaded := Progress.load_progress(_path)
	check(loaded.has("data") and loaded.data.version == 2, "The existing record upgrades on its first new-version load")
	check(loaded.data.musicVolume == 0.55 and loaded.data.soundVolume == 0.8, "An audible old preference maps to the intended starting mix")
	check(loaded.data.records["1"].stars == 3 and loaded.data.records["2"].shots == 6, "Migration retains both previous best scores")
	var stored := stored_record()
	check(stored.version == 2 and not stored.has("muted"), "Migration replaces the on-disk schema immediately")
	check(not FileAccess.file_exists(_path + ".tmp"), "Successful migration leaves no pending replacement file")
	stored.musicVolume = 0.16
	stored.soundVolume = 0.93
	check(Progress.save_progress(stored, _path) == OK, "Migrated preferences can subsequently change independently")
	var before := FileAccess.get_file_as_string(_path)
	loaded = Progress.load_progress(_path)
	check(loaded.data.musicVolume == 0.16 and loaded.data.soundVolume == 0.93, "A later load does not reapply migration defaults")
	check(FileAccess.get_file_as_string(_path) == before, "Reading the current format does not rewrite the saved record")
	write_record({"version": 1, "records": scores, "muted": true})
	loaded = Progress.load_progress(_path)
	check(loaded.has("data") and loaded.data.musicVolume == 0.0 and loaded.data.soundVolume == 0.0, "A previously silent record stays silent after migration")
	check(loaded.data.records["1"].stars == 3 and loaded.data.records["2"].shots == 6, "Migrating silence does not change achievements")
	check(stored_record().version == 2 and not stored_record().has("muted"), "The silent migration also retires the legacy mute field")
	write_record({"version": 1, "records": scores, "muted": false})
	before = FileAccess.get_file_as_string(_path)
	check(DirAccess.make_dir_absolute(_path + ".tmp") == OK, "The test creates an explicit replacement I/O failure")
	var blocked := Progress.load_progress(_path)
	check(blocked.has("error") and not blocked.has("data"), "Migration failure remains visible instead of returning mock success")
	check(FileAccess.get_file_as_string(_path) == before, "Failed migration preserves the original record exactly")
	check(DirAccess.remove_absolute(_path + ".tmp") == OK, "The test removes its own blocking directory")
	loaded = Progress.load_progress(_path)
	check(loaded.has("data") and loaded.data.records["1"].stars == 3, "The unchanged legacy record migrates when the destination is writable")

func _test_invalid_records() -> void:
	var invalid_records: Array = [
		[],
		{"version": 2, "records": {}},
		{"version": 2, "records": [], "musicVolume": 0.5, "soundVolume": 0.5},
		{"version": 2, "records": {}, "musicVolume": "0.5", "soundVolume": 0.5},
		{"version": 2, "records": {}, "musicVolume": true, "soundVolume": 0.5},
		{"version": 2, "records": {}, "musicVolume": 0.5, "soundVolume": -0.1},
		{"version": 2, "records": {}, "musicVolume": 1.1, "soundVolume": 0.5},
		{"version": 3, "records": {}, "musicVolume": 0.5, "soundVolume": 0.5},
		{"version": 1, "records": {}, "muted": "false"},
	]
	for record: Variant in invalid_records:
		write_record(record)
		var before := FileAccess.get_file_as_string(_path)
		check(Progress.load_progress(_path).has("error"), "Invalid format and slider values remain a visible load error")
		check(FileAccess.get_file_as_string(_path) == before, "Invalid preferences never overwrite the existing file")
	for score: Dictionary in [{"stars": 0, "shots": 1}, {"stars": 4, "shots": 1}, {"stars": 2, "shots": 0}, {"stars": 2, "shots": 1.5}]:
		write_record({"version": 1, "records": {"1": score}, "muted": false})
		var before := FileAccess.get_file_as_string(_path)
		check(Progress.load_progress(_path).has("error"), "Migration validates the original best score before writing")
		check(FileAccess.get_file_as_string(_path) == before, "An invalid old score remains untouched for inspection")
	write_text('{"version":2,"records":{},"musicVolume":1e309,"soundVolume":0.5}')
	check(Progress.load_progress(_path).has("error"), "An unbounded numeric volume cannot enter the mixer")
	write_text("{ invalid JSON")
	check(Progress.load_progress(_path).has("error"), "Malformed JSON remains a visible error")
	check(FileAccess.get_file_as_string(_path) == "{ invalid JSON", "Malformed JSON is never replaced by defaults")
	check(Progress.save_progress(Progress.new_progress(), _directory + "/missing/record.json") != OK, "An unavailable destination reports a real save error")
