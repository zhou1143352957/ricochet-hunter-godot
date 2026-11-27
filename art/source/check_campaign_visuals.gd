extends SceneTree

const Tuning = preload("res://scripts/combat_tuning.gd")
const OUTPUT := "res://art/previews/campaign-native"
const REPORT := "res://art/previews/campaign-native-visuals.json"
const THEMES := ["forest", "bamboo", "meadow", "ruins", "autumn", "canyon", "marsh", "cavern", "snow", "sanctuary"]
const ELEMENTS := ["fire", "ice", "storm"]
const FLIGHT_FRAMES := 16
const FLIGHT_INTERVAL := 1.0 / 20.0

var _game: Node2D
var _checks := 0
var _failures: Array[String] = []
var _chapters: Array[Dictionary] = []
var _flights: Array[Dictionary] = []
var _baseline: Dictionary = {}
var _background_paths: Array[String] = []
var _foreground_paths: Array[String] = []
var _progress_path := ""


func _initialize() -> void:
	call_deferred("_run")


func _check(condition: bool, message: String) -> bool:
	_checks += 1
	if not condition:
		_failures.append(message)
		push_error(message)
	return condition


func _image() -> Image:
	await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	_check(image.get_size() == Vector2i(480, 800), "Native captures preserve the production 480 x 800 viewport.")
	return image


func _capture(name: String) -> String:
	var image := await _image()
	var path := "%s/%s.png" % [OUTPUT, name]
	_check(image.save_png(path) == OK, "The real game frame is saved: " + name)
	return path


func _pool_signature() -> Dictionary:
	var prop_ids: Array[int] = []
	for sprite: Sprite2D in _game._arena._props:
		prop_ids.append(sprite.get_instance_id())
	var foliage_ids: Array[int] = []
	for plant: Dictionary in _game._arena._foliage:
		foliage_ids.append(plant.node.get_instance_id())
	var texture_ids: Dictionary = {}
	for kind: String in _game._arena._prop_textures:
		texture_ids[kind] = _game._arena._prop_textures[kind].get_instance_id()
	return {"stage": _game._arena._stage.get_instance_id(),
		"background": _game._arena._environment.get_instance_id(),
		"foreground": _game._arena._foreground.get_instance_id(),
		"river": _game._arena._river.get_instance_id(),
		"bridge": _game._arena._bridge.get_instance_id(),
		"props_root": _game._arena._props_root.get_instance_id(),
		"props": prop_ids, "foliage": foliage_ids, "prop_textures": texture_ids}


func _observe_theme(theme_id: String) -> Dictionary:
	var arena: Node2D = _game._arena
	var spec: Dictionary = arena._manifest.environment.themes[theme_id]
	var signature := _pool_signature()
	_check(signature == _baseline, "Landscape, foreground, river, bridge, foliage and prop instances are reused for " + theme_id)
	_check(arena._current_theme == theme_id, "The real arena selects chapter theme: " + theme_id)
	var background_path: String = arena._environment.texture.resource_path
	_check(background_path == spec.background, "The chapter renders its declared background: " + theme_id)
	_check(arena._environment.scale == Vector2.ONE / float(spec.background_raster_scale), "The chapter background uses the declared source scale: " + theme_id)
	var foreground_path: String = arena._foreground.texture.resource_path
	_check(foreground_path == spec.foreground, "The chapter renders its own declared foreground: " + theme_id)
	_check(arena._foreground.scale == Vector2.ONE / float(spec.foreground_raster_scale), "The chapter foreground uses the declared source scale: " + theme_id)
	_check(arena._foreground.material == null, "The chapter foreground preserves its authored colors without a shared tint: " + theme_id)
	_check(arena._props_root.get_child_count() == _baseline.props.size(), "The environment prop pool retains its fixed capacity: " + theme_id)
	var visible := 0
	var records: Array[Dictionary] = []
	for index in range(arena._props.size()):
		var sprite: Sprite2D = arena._props[index]
		_check(sprite.visible == (index < spec.props.size()), "Prop visibility matches the theme placement count: %s/%d" % [theme_id, index])
		if not sprite.visible:
			continue
		visible += 1
		var placement: Dictionary = spec.props[index]
		var asset: Dictionary = arena._manifest.environment.prop_assets[placement.kind]
		_check(sprite.texture.resource_path == asset.path, "The pooled prop uses its authored texture: %s/%d" % [theme_id, index])
		_check(sprite.get_meta("kind") == placement.kind, "The pooled prop retains its active placement kind: %s/%d" % [theme_id, index])
		_check(sprite.position == Vector2(placement.position[0], placement.position[1]), "The pooled prop reaches its chapter anchor: %s/%d" % [theme_id, index])
		records.append({"index": index, "kind": placement.kind, "instance": sprite.get_instance_id(),
			"texture": sprite.texture.resource_path, "position": [sprite.position.x, sprite.position.y]})
	_check(visible == spec.props.size(), "The real scene displays every chapter prop: " + theme_id)
	_check(arena._river_material.get_shader_parameter("water_color") == Color(spec.palette.water), "The chapter water palette reaches the live shader: " + theme_id)
	var visible_foliage: Array[Dictionary] = []
	for index in range(arena._foliage.size()):
		var plant: Dictionary = arena._foliage[index]
		var expected_visible: bool = plant.kind in spec.foliage_kinds
		_check(plant.node.visible == expected_visible, "The chapter displays its declared wind foliage kinds: %s/%d" % [theme_id, index])
		_check(plant.material.get_shader_parameter("foliage_color") == Color(spec.palette.foliage), "The chapter leaf palette reaches the live wind shader: " + theme_id)
		if plant.node.visible:
			visible_foliage.append({"index": index, "kind": plant.kind, "instance": plant.node.get_instance_id()})
	var expected_drifting: bool = "bough_left" in spec.foliage_kinds or "bough_right" in spec.foliage_kinds
	_check(arena._show_drifting_leaves == expected_drifting, "Drifting leaves follow the active chapter's broadleaf branches: " + theme_id)
	_background_paths.append(background_path)
	_foreground_paths.append(foreground_path)
	return {"theme": theme_id, "level_id": _game._level().id, "background": background_path, "foreground": foreground_path,
		"visible_props": visible, "expected_props": spec.props.size(), "prop_pool_capacity": arena._props.size(),
		"foliage_kinds": spec.foliage_kinds, "visible_foliage": visible_foliage, "drifting_leaves": arena._show_drifting_leaves,
		"reused_instances": signature == _baseline, "instances": signature, "props": records}


func _capture_chapters() -> void:
	for chapter in range(THEMES.size()):
		var index := chapter * 10
		if chapter > 0:
			_game._select_level(index)
			_check(_game._ui.current_mode == "levels", "The real level-selection method opens the production selector.")
			_game._start_run()
		await create_timer(0.18).timeout
		_check(_game._selected == index and int(_game._level().id) == index + 1, "The chapter screenshot uses its real starting level.")
		_check(_game._level().theme == THEMES[chapter], "The campaign data selects the expected ten-level chapter theme.")
		_check(_game._ui.current_mode == "playing" and _game._state.status == "aiming", "The chapter screenshot records the real battle entrance.")
		var screenshot := await _capture("level-%03d-%s" % [index + 1, THEMES[chapter]])
		var record := _observe_theme(THEMES[chapter])
		record.screenshot = screenshot
		_chapters.append(record)
	_check(_background_paths.size() == 10 and _background_paths.all(func(path: String) -> bool: return _background_paths.count(path) == 1), "All ten chapters render distinct authored background resources.")
	_check(_foreground_paths.size() == 10 and _foreground_paths.all(func(path: String) -> bool: return _foreground_paths.count(path) == 1), "All ten chapters render distinct authored foreground resources.")


func _mouse(point: Vector2, pressed: bool) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.position = point
	event.pressed = pressed
	root.push_input(event, true)


func _flight_state() -> Dictionary:
	var projectiles: Array[Dictionary] = []
	for projectile: Dictionary in _game._state.projectiles:
		projectiles.append({"id": projectile.id, "element": projectile.element,
			"position": [projectile.x, projectile.y], "velocity": [projectile.vx, projectile.vy]})
	var animated_projectiles: Array[Dictionary] = []
	for projectile: Dictionary in _game._effects._projectiles:
		var animation: Dictionary = _game._effects._flight_animations[projectile.element]
		animated_projectiles.append({"id": projectile.id, "element": projectile.element,
			"position": [projectile.point.x, projectile.point.y], "direction": projectile.direction,
			"age": projectile.age, "frame_index": projectile.frame_index,
			"atlas": _game._effects._flight_textures[projectile.element].resource_path,
			"frame_count": animation.frame_count, "fps": animation.fps})
	var trails: Dictionary = {}
	for id: Variant in _game._effects._trails:
		trails[str(id)] = _game._effects._trails[id].points.size()
	var particles: Dictionary = {}
	for kind: String in _game._effects._pools:
		particles[kind] = _game._effects._pools[kind].particles.size()
	return {"simulation_time": _game._state.elapsed, "presentation_time": _game._effects._clock,
		"projectiles": projectiles, "rendered_projectiles": _game._effects._projectiles.size(),
		"animated_projectiles": animated_projectiles,
		"trail_points": trails, "particles": particles}


func _capture_element(element: String) -> void:
	_game._select_level(0)
	_game._start_run()
	await create_timer(0.12).timeout
	var button: Button = _game._ui._element_buttons[element]
	var button_point := button.get_global_rect().get_center()
	_mouse(button_point, true)
	_mouse(button_point, false)
	await process_frame
	_check(_game._state.element == element and _game._can_aim(), "The real skill button selects the launch element: " + element)
	var aim_point := Vector2(Tuning.LAUNCH_X, 480)
	_mouse(aim_point, true)
	await create_timer(Tuning.CHARGE_DURATION + 0.07).timeout
	_check(_game._aim.is_charging() and _game._aim.has_preview(), "A real held pointer activates the slingshot preview: " + element)
	_check(_game._aim.power > 0.99, "The production charge controller reaches full force: " + element)
	var charge_path := await _capture("charge-" + element)
	var power: float = _game._aim.power
	_mouse(aim_point, false)
	_check(_game._state.status == "shooting" and _game._state.element == element and _game._state.shots == 1, "A real pointer release enters the production volley: " + element)
	var frames: Array[Dictionary] = []
	var animation_samples: Dictionary = {}
	var changed_direction := false
	for index in range(FLIGHT_FRAMES):
		await create_timer(FLIGHT_INTERVAL).timeout
		var path := await _capture("flight-%s-%02d" % [element, index])
		var frame := _flight_state()
		frame.screenshot = path
		frames.append(frame)
		_check(frame.rendered_projectiles > 0 and not frame.projectiles.is_empty(), "The production effect renderer tracks real projectiles: %s/%d" % [element, index])
		_check(not frame.trail_points.is_empty(), "The continuous flight leaves a live effect trail: %s/%d" % [element, index])
		for rendered: Dictionary in frame.animated_projectiles:
			var matching: Array = frame.projectiles.filter(func(item: Dictionary) -> bool: return item.id == rendered.id)
			_check(matching.size() == 1, "Each animated projectile has one live production projectile: %s/%d" % [element, index])
			if matching.size() != 1:
				continue
			var actual: Dictionary = matching[0]
			var rendered_point := Vector2(rendered.position[0], rendered.position[1])
			var actual_point := Vector2(actual.position[0], actual.position[1])
			_check(rendered_point == actual_point and rendered.element == actual.element, "The animated core remains anchored to the real projectile in Godot drawing coordinates: %s/%d" % [element, index])
			var velocity := Vector2(actual.velocity[0], actual.velocity[1])
			_check(is_equal_approx(float(rendered.direction), velocity.angle()), "The animation follows the real flight and reflection direction: %s/%d" % [element, index])
			_check(rendered.atlas == _game._effects._flight_animations[element].path and int(rendered.frame_index) >= 0 and int(rendered.frame_index) < int(rendered.frame_count), "The native draw uses a valid frame from its authored elemental atlas: %s/%d" % [element, index])
			if not animation_samples.has(rendered.id):
				animation_samples[rendered.id] = []
			var samples: Array = animation_samples[rendered.id]
			if not samples.is_empty():
				_check(float(rendered.age) > float(samples[-1].age), "The animation age advances continuously for a live projectile: %s/%d" % [element, index])
				changed_direction = changed_direction or not is_equal_approx(float(rendered.direction), float(samples[-1].direction))
			samples.append({"age": rendered.age, "frame_index": rendered.frame_index, "direction": rendered.direction})
	var maximum_distinct_frames := 0
	for samples: Array in animation_samples.values():
		var distinct_frames: Array[int] = []
		for sample: Dictionary in samples:
			if int(sample.frame_index) not in distinct_frames:
				distinct_frames.append(int(sample.frame_index))
		maximum_distinct_frames = maxi(maximum_distinct_frames, distinct_frames.size())
	_check(maximum_distinct_frames >= 8, "A real launched projectile displays at least eight different body-animation frames: " + element)
	_flights.append({"element": element, "charge_screenshot": charge_path, "launch_power": power,
		"launch_angle": _game._state.launchAngle, "maximum_distinct_body_frames": maximum_distinct_frames,
		"observed_reflection": changed_direction, "frames": frames})


func _write_report() -> void:
	var report := {"status": "pass" if _failures.is_empty() else "fail", "checks": _checks,
		"failures": _failures, "renderer": RenderingServer.get_video_adapter_name(),
		"engine": Engine.get_version_info().string, "viewport": [480, 800], "progress_path": _progress_path,
		"entry": {"scene": "res://scenes/main.tscn", "rules_confirmed": _game._rules_seen,
			"chapter_selection": "main._select_level + main._start_run", "flight_input": "production pointer press, charge and release"},
		"baseline_instances": _baseline, "chapters": _chapters, "flights": _flights}
	var file := FileAccess.open(REPORT, FileAccess.WRITE)
	if _check(file != null, "The native campaign report can be written."):
		file.store_string(JSON.stringify(report, "\t"))
		file.close()
	var index := FileAccess.open(OUTPUT + "/index.json", FileAccess.WRITE)
	if _check(index != null, "The native screenshot index can be written."):
		index.store_string(JSON.stringify({"chapters": _chapters, "flights": _flights}, "\t"))
		index.close()


func _run() -> void:
	if DisplayServer.get_name() == "headless":
		push_error("Campaign visual capture requires the native renderer.")
		quit(1)
		return
	root.size = Vector2i(480, 800)
	_check(DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUTPUT)) == OK, "The native screenshot directory is available.")
	_check(DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://qa")) == OK, "QA progress remains isolated from the player's save.")
	var scene := load("res://scenes/main.tscn") as PackedScene
	_game = scene.instantiate()
	_progress_path = "user://qa/campaign-visuals-%d.json" % Time.get_ticks_usec()
	_game.progress_path = _progress_path
	root.add_child(_game)
	await create_timer(0.25).timeout
	_check(_game._levels.size() == 100, "The native main scene loads the complete 100-level campaign.")
	_check(_game._ui.current_mode == "home", "The visual audit starts in the real production home scene.")
	_baseline = _pool_signature()
	await _capture("home")
	_game._ui.action_requested.emit("start")
	_check(_game._ui.current_mode == "rules", "The real start action opens game rules before entering the first level.")
	await _capture("rules")
	_game._ui.action_requested.emit("rules_confirm")
	_check(_game._ui.current_mode == "playing" and _game._rules_seen, "The real rule confirmation enters the production game.")
	await _capture_chapters()
	for element: String in ELEMENTS:
		await _capture_element(element)
	_write_report()
	_game.queue_free()
	await process_frame
	print("Native campaign visuals: %d checks, %d failures, %d chapters, %d element flights" % [_checks, _failures.size(), _chapters.size(), _flights.size()])
	quit(0 if _failures.is_empty() else 1)
