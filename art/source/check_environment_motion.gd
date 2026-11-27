extends SceneTree

const FRAME_COUNT := 96
const FRAME_INTERVAL := 1.0 / 12.0
const OUTPUT := "res://art/previews/river-wind-frames"
const REGIONS := {
	"river_left": Rect2i(73, 687, 82, 30),
	"river_right": Rect2i(321, 679, 104, 38),
	"leaves_left": Rect2i(0, 20, 17, 65),
	"leaves_right": Rect2i(465, 20, 15, 65),
	"reeds_left": Rect2i(0, 463, 18, 34),
	"reeds_right": Rect2i(463, 468, 17, 33),
	"bridge_planks": Rect2i(199, 664, 12, 12),
}
const MIN_CHANGED_PIXELS := {
	"river_left": 30,
	"river_right": 30,
	"leaves_left": 30,
	"leaves_right": 30,
	"reeds_left": 10,
	"reeds_right": 10,
	"bridge_planks": 0,
}

var _game: Node2D
var _checks := 0
var _failures := 0
var _frames: Array[Dictionary] = []
var _regions: Dictionary = {}


func _initialize() -> void:
	call_deferred("_run")


func _check(condition: bool, message: String) -> void:
	_checks += 1
	if not condition:
		_failures += 1
		push_error(message)


func _image() -> Image:
	await RenderingServer.frame_post_draw
	return root.get_texture().get_image()


func _difference(before: Image, after: Image, region: Rect2i) -> Dictionary:
	var changed := 0
	var total_difference := 0.0
	for y in range(region.position.y, region.end.y):
		for x in range(region.position.x, region.end.x):
			var first := before.get_pixel(x, y)
			var second := after.get_pixel(x, y)
			var delta := absf(first.r - second.r) + absf(first.g - second.g) + absf(first.b - second.b)
			total_difference += delta
			if delta > 1.0 / 255.0:
				changed += 1
	return {"changed_pixels": changed, "mean_channel_difference": total_difference / (region.get_area() * 3.0)}


func _run() -> void:
	if DisplayServer.get_name() == "headless":
		push_error("Environment motion capture requires the native renderer.")
		quit(1)
		return
	root.size = Vector2i(480, 800)
	DirAccess.make_dir_recursive_absolute(OUTPUT)
	DirAccess.make_dir_recursive_absolute("user://qa")
	var scene := load("res://scenes/main.tscn") as PackedScene
	_game = scene.instantiate()
	_game.progress_path = "user://qa/environment-%d.json" % Time.get_ticks_usec()
	root.add_child(_game)
	await create_timer(0.7).timeout
	_check(_game._ui.current_mode == "home", "The animation preview captures the production home scene.")
	var first := await _image()
	_check(first.get_size() == Vector2i(480, 800), "Native frames retain the actual game resolution.")
	var started := Time.get_ticks_msec()
	for index in range(FRAME_COUNT):
		var frame := await _image()
		var path := "%s/frame-%03d.png" % [OUTPUT, index]
		_check(frame.save_png(path) == OK, "The rendered motion frame is saved: %d" % index)
		_frames.append({"path": path, "motion_time": _game._arena._clock})
		var delay := (index + 1) * FRAME_INTERVAL - (Time.get_ticks_msec() - started) / 1000.0
		if delay > 0.0:
			await create_timer(delay).timeout
	var last := await _image()
	for name: String in REGIONS:
		var measured := _difference(first, last, REGIONS[name])
		_regions[name] = {"bounds": [REGIONS[name].position.x, REGIONS[name].position.y, REGIONS[name].size.x, REGIONS[name].size.y],
			"minimum_changed_pixels": MIN_CHANGED_PIXELS[name], "playing": measured}
		if name == "bridge_planks":
			_check(measured.changed_pixels == 0, "The bridge deck remains fixed while the river flows below it.")
		else:
			_check(measured.changed_pixels > MIN_CHANGED_PIXELS[name], "The production region visibly animates: " + name)
	_game._ui.action_requested.emit("start")
	_check(_game._ui.current_mode == "rules", "The real start action opens the rules before capture pause testing.")
	_game._ui.action_requested.emit("rules_confirm")
	_check(_game._ui.current_mode == "playing", "Rule confirmation enters the production battle.")
	_game._ui.action_requested.emit("pause")
	_check(_game._ui.current_mode == "paused", "The production pause action freezes the game scene.")
	await create_timer(0.5).timeout
	var paused_time: float = _game._arena._clock
	var paused_first := await _image()
	await create_timer(0.55).timeout
	var paused_last := await _image()
	_check(_game._arena._clock == paused_time, "The environment clock is unchanged throughout the pause interval.")
	for name: String in REGIONS:
		var measured := _difference(paused_first, paused_last, REGIONS[name])
		_regions[name].paused = measured
		_check(measured.changed_pixels == 0, "The paused render holds every environment pixel in: " + name)
	_game._ui.action_requested.emit("resume")
	_check(_game._ui.current_mode == "playing", "The production resume action restores the battle.")
	var resumed_first := await _image()
	await create_timer(1.0).timeout
	var resumed_last := await _image()
	_check(_game._arena._clock > paused_time + 0.8, "Water and wind advance from the same clock after resuming.")
	for name: String in REGIONS:
		var measured := _difference(resumed_first, resumed_last, REGIONS[name])
		_regions[name].resumed = measured
		if name == "bridge_planks":
			_check(measured.changed_pixels == 0, "The bridge remains fixed after resuming.")
		else:
			_check(measured.changed_pixels > MIN_CHANGED_PIXELS[name], "The resumed region visibly continues animating: " + name)
	var file := FileAccess.open("res://art/previews/river-wind-native-motion.json", FileAccess.WRITE)
	file.store_string(JSON.stringify({"status": "pass" if _failures == 0 else "fail", "checks": _checks,
		"failures": _failures, "renderer": RenderingServer.get_video_adapter_name(), "resolution": [480, 800],
		"frames": _frames, "regions": _regions}, "\t"))
	file.close()
	_game.queue_free()
	await create_timer(0.15).timeout
	print("Native river and wind: %d checks, %d failures" % [_checks, _failures])
	quit(0 if _failures == 0 else 1)
