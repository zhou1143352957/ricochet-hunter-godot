extends SceneTree

const Tuning = preload("res://scripts/combat_tuning.gd")
const OUTPUT := "res://art/previews/flight-animation-native"
const ELEMENTS := ["fire", "ice", "storm"]
const FRAME_SIZE := Vector2i(96, 60)
const FIXED_POINT := Vector2(72, 30)
const FRAME_COUNT := 12
const FRAME_INTERVAL := 1.0 / 18.0
const PIXEL_THRESHOLD := 1.5 / 255.0


# Only the draw-layer selection differs; animation state and body drawing are production code.
class FlightBodyProbe:
	extends "res://scripts/combat_effects.gd"

	func _draw() -> void:
		for projectile: Dictionary in _projectiles:
			_draw_projectile(projectile)


var _viewport: SubViewport
var _effects: FlightBodyProbe
var _checks := 0
var _failures: Array[String] = []
var _elements: Array[Dictionary] = []
var _atlas_instances: Dictionary = {}


func _initialize() -> void:
	call_deferred("_run")


func _check(condition: bool, message: String) -> bool:
	_checks += 1
	if not condition:
		_failures.append(message)
		push_error(message)
	return condition


func _capture(name: String) -> Image:
	await RenderingServer.frame_post_draw
	var image := _viewport.get_texture().get_image()
	_check(image.get_size() == FRAME_SIZE, "The native body capture preserves the 96 x 60 production base display size.")
	_check(image.save_png("%s/%s.png" % [OUTPUT, name]) == OK, "The native animation frame is saved: " + name)
	return image


func _measure(image: Image) -> Dictionary:
	var visible_pixels := 0
	var edge_pixels := 0
	for y in range(FRAME_SIZE.y):
		for x in range(FRAME_SIZE.x):
			if image.get_pixel(x, y).a <= PIXEL_THRESHOLD:
				continue
			visible_pixels += 1
			if x == 0 or y == 0 or x == FRAME_SIZE.x - 1 or y == FRAME_SIZE.y - 1:
				edge_pixels += 1
	return {"visible_pixels": visible_pixels, "edge_pixels": edge_pixels}


func _difference(before: Image, after: Image) -> Dictionary:
	var changed_pixels := 0
	var total_difference := 0.0
	var maximum_difference := 0.0
	for y in range(FRAME_SIZE.y):
		for x in range(FRAME_SIZE.x):
			var first := before.get_pixel(x, y)
			var second := after.get_pixel(x, y)
			if first.a <= PIXEL_THRESHOLD and second.a <= PIXEL_THRESHOLD:
				continue
			var red := absf(first.r - second.r)
			var green := absf(first.g - second.g)
			var blue := absf(first.b - second.b)
			var alpha := absf(first.a - second.a)
			var difference := maxf(maxf(red, green), maxf(blue, alpha))
			if difference > PIXEL_THRESHOLD:
				changed_pixels += 1
			total_difference += red + green + blue + alpha
			maximum_difference = maxf(maximum_difference, difference)
	return {"changed_pixels": changed_pixels,
		"mean_channel_difference": total_difference / (float(FRAME_SIZE.x * FRAME_SIZE.y) * 4.0),
		"maximum_channel_difference": maximum_difference}


func _capture_element(element: String) -> void:
	_effects.reset()
	# This velocity makes the production speed stretch exactly 1, preserving the base display size.
	var speed := Tuning.MIN_PROJECTILE_SPEED + (Tuning.MAX_PROJECTILE_SPEED - Tuning.MIN_PROJECTILE_SPEED) * 3.0 / 7.0
	var state := {"element": element, "enemies": [], "projectiles": [
		{"id": 1, "element": element, "x": FIXED_POINT.x, "y": FIXED_POINT.y, "vx": speed, "vy": 0.0}]}
	var texture: Texture2D = _effects._flight_textures[element]
	_check(texture.get_size() == Vector2(1536, 720), "The native renderer imports the complete 1536 x 720 atlas: " + element)
	_effects.render_state(state, FRAME_INTERVAL * 0.5)
	var first_index := int(_effects._projectiles[0].frame_index)
	var images: Array[Image] = []
	var pixel_frames: Array[PackedByteArray] = []
	var frame_indices: Array[int] = []
	var frames: Array[Dictionary] = []
	for index in range(FRAME_COUNT + 1):
		if index > 0:
			_effects.render_state(state, FRAME_INTERVAL)
		var projectile: Dictionary = _effects._projectiles[0]
		var name := "%s-%02d" % [element, index]
		var image := await _capture(name)
		var measurement := _measure(image)
		_check(projectile.point == FIXED_POINT and state.projectiles[0].x == FIXED_POINT.x and state.projectiles[0].y == FIXED_POINT.y,
			"The native animation sample keeps the projectile coordinate fixed: " + name)
		_check(is_equal_approx(float(projectile.age), FRAME_INTERVAL * (float(index) + 0.5)),
			"Only presentation time advances the production animation age: " + name)
		_check(int(projectile.frame_index) == (first_index + index) % FRAME_COUNT,
			"The production selector advances one authored frame per sample: " + name)
		_check(measurement.visible_pixels > 0, "The skill body is visible at its actual display size: " + name)
		_check(measurement.edge_pixels == 0, "Transparent frame margins prevent clipping or adjacent-atlas bleed: " + name)
		var record := {"screenshot": "%s/%s.png" % [OUTPUT, name], "sample": index,
			"frame_index": int(projectile.frame_index), "age": float(projectile.age),
			"position": [projectile.point.x, projectile.point.y], "measurement": measurement}
		if index > 0:
			var difference := _difference(images[index - 1], image)
			record.difference_from_previous = difference
			_check(difference.changed_pixels > 0, "The production body itself changes pixels between authored frames: " + name)
		if index < FRAME_COUNT:
			if int(projectile.frame_index) not in frame_indices:
				frame_indices.append(int(projectile.frame_index))
			var pixels := image.get_data()
			if not pixel_frames.any(func(previous: PackedByteArray) -> bool: return previous == pixels):
				pixel_frames.append(pixels)
		images.append(image)
		frames.append(record)
	_check(frame_indices.size() == FRAME_COUNT,
		"The native capture visits all twelve production frame indices: " + element)
	_check(pixel_frames.size() == FRAME_COUNT, "All twelve body frames have distinct native pixel output: " + element)
	var loop_difference := _difference(images[0], images[FRAME_COUNT])
	_check(images[0].get_data() == images[FRAME_COUNT].get_data(), "The full animation cycle returns to the identical first body frame: " + element)

	var paused_projectiles: Array = _effects._projectiles.duplicate(true)
	var paused_trails: Dictionary = _effects._trails.duplicate(true)
	var paused_particles: Dictionary = _effects._pools.duplicate(true)
	for _iteration in range(4):
		_effects.render_state(state, 0.0)
	var paused_image := await _capture(element + "-paused")
	_check(_effects._projectiles == paused_projectiles and _effects._trails == paused_trails and _effects._pools == paused_particles,
		"A zero presentation delta freezes the production animation, trails and particles: " + element)
	_check(paused_image.get_data() == images[FRAME_COUNT].get_data(), "The paused native body remains pixel-identical: " + element)
	_effects.render_state(state, FRAME_INTERVAL)
	var resumed_image := await _capture(element + "-resumed")
	var resumed_difference := _difference(paused_image, resumed_image)
	_check(resumed_difference.changed_pixels > 0, "The native body animation continues after presentation resumes: " + element)
	for cached_element: String in ELEMENTS:
		_check(_effects._flight_textures[cached_element].get_instance_id() == _atlas_instances[cached_element],
			"Native capture and reset reuse the existing atlas texture: %s/%s" % [element, cached_element])
	_elements.append({"element": element, "atlas": texture.resource_path,
		"atlas_size": [int(texture.get_width()), int(texture.get_height())], "atlas_instance": texture.get_instance_id(),
		"position": [FIXED_POINT.x, FIXED_POINT.y], "velocity": [speed, 0.0],
		"unique_frame_indices": frame_indices.size(), "unique_pixel_frames": pixel_frames.size(),
		"frames": frames, "loop_difference": loop_difference,
		"pause": {"screenshot": "%s/%s-paused.png" % [OUTPUT, element],
			"age": float(paused_projectiles[0].age), "frame_index": int(paused_projectiles[0].frame_index),
			"pixel_identical": paused_image.get_data() == images[FRAME_COUNT].get_data()},
		"resume": {"screenshot": "%s/%s-resumed.png" % [OUTPUT, element], "difference": resumed_difference}})


func _write_report() -> void:
	var file := FileAccess.open(OUTPUT + "/report.json", FileAccess.WRITE)
	if not _check(file != null, "The isolated native animation report can be written."):
		return
	var report := {"status": "pass" if _failures.is_empty() else "fail", "checks": _checks, "failures": _failures,
		"scope": "Isolated production CombatEffects body rendering; fixed test projectiles, no gameplay simulation.",
		"component": "res://scripts/combat_effects.gd",
		"presentation": "Production setup, render_state and inherited _draw_projectile; the probe draw layer excludes trails and particles.",
		"renderer": RenderingServer.get_video_adapter_name(), "engine": Engine.get_version_info().string,
		"viewport": [FRAME_SIZE.x, FRAME_SIZE.y], "frame_interval": FRAME_INTERVAL,
		"atlas_instances": _atlas_instances, "elements": _elements}
	file.store_string(JSON.stringify(report, "\t"))
	file.close()


func _run() -> void:
	if DisplayServer.get_name() == "headless":
		push_error("Flight animation pixel capture requires the native renderer.")
		quit(1)
		return
	if not _check(DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUTPUT)) == OK,
		"The native flight animation output directory is available."):
		quit(1)
		return
	_viewport = SubViewport.new()
	_viewport.size = FRAME_SIZE
	_viewport.transparent_bg = true
	_viewport.disable_3d = true
	_viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(_viewport)
	_effects = FlightBodyProbe.new()
	_viewport.add_child(_effects)
	_effects.setup()
	_check(_effects._flight_textures.size() == ELEMENTS.size(), "The production component retains exactly one atlas per element.")
	for element: String in ELEMENTS:
		_atlas_instances[element] = _effects._flight_textures[element].get_instance_id()
	for element: String in ELEMENTS:
		await _capture_element(element)
	_write_report()
	_viewport.queue_free()
	await process_frame
	print("Native flight animation: %d checks, %d failures, %d elements" % [_checks, _failures.size(), _elements.size()])
	quit(0 if _failures.is_empty() else 1)
