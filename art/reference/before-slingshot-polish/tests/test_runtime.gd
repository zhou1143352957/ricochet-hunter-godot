extends SceneTree

const Rules = preload("res://scripts/combat_rules.gd")
const Progress = preload("res://scripts/combat_progress.gd")
const Tuning = preload("res://scripts/combat_tuning.gd")

var _game: Node3D
var _checks := 0
var _failures := 0
var _capture := "--capture" in OS.get_cmdline_user_args()
var _captured: Dictionary = {}
var _metrics: Array = []


func _initialize() -> void:
	call_deferred("_run")


func _check(condition: bool, message: String) -> void:
	_checks += 1
	if not condition:
		_failures += 1
		push_error(message)
		quit(1)


func _run() -> void:
	root.size = Vector2i(480, 800)
	var scene := load("res://scenes/main.tscn") as PackedScene
	_game = scene.instantiate()
	var qa_directory := "user://qa"
	DirAccess.make_dir_recursive_absolute(qa_directory)
	_game.progress_path = qa_directory + "/runtime-%d.json" % Time.get_ticks_usec()
	root.add_child(_game)
	await process_frame
	if _capture:
		# Let native window activation finish while the home screen is still idle.
		await create_timer(0.5).timeout
	process_frame.connect(_sample_metrics)
	_check(_game._ui.current_mode == "home", "The complete project starts on its real home screen.")
	await _screenshot("game-home")
	_click(_game._ui._sound_button)
	_check(_game._progress.muted, "The actual sound button changes the mute preference.")
	var stored := Progress.load_progress(_game.progress_path)
	_check(stored.has("data") and stored.data.muted, "The mute preference reaches persistent storage.")
	_click(_game._ui._sound_button)
	_click(_game._ui._home.get_node("Action_start"))
	_check(_game._ui.current_mode == "playing", "The actual start button opens the playfield.")
	_check(root.gui_get_focus_owner() == null, "Menu focus is released before aiming.")
	var first := _aim_point(-0.91)
	_pointer(first, true)
	await process_frame
	_check(_game._aim.has_preview(), "Held field input drives the computed ricochet preview.")
	await _screenshot("game-aim")
	_pointer(first, false)
	_check(_game._state.status == "shooting" and _game._state.shots == 1, "Releasing the pointer launches exactly one volley.")
	for _frame in range(12):
		await physics_frame
	_click(_game._ui._pause_button)
	_check(_game._state.status == "paused" and _game._ui.current_mode == "paused", "The actual pause button freezes a moving volley.")
	var position: float = _game._state.projectiles[0].x
	var life: float = _game._state.projectiles[0].life
	var effect_clock: float = _game._effects._clock
	await create_timer(0.16).timeout
	_check(_game._state.projectiles[0].x == position and _game._state.projectiles[0].life == life, "Paused physics preserves projectile coordinates and lifetime.")
	_check(_game._effects._clock == effect_clock, "Paused rendering preserves the effects clock.")
	await _screenshot("game-pause")
	_key(KEY_ESCAPE)
	_check(_game._state.status == "shooting" and _game._ui.current_mode == "playing", "Escape resumes the same moving volley.")
	await _wait_volley()
	_check(_game._state.status == "aiming", "The first mouse volley returns control after its actual ricochets.")
	await _shoot_at("fire", Vector2(340.0, 374.0))
	await _wait_result()
	_check(_game._state.status == "complete" and _game._state.hp == 3, "The real first-level input route clears the field with full life.")
	_check(_game._state.shots == 2 and Rules.stars_for(_game._level(), _game._state) == 3, "The actual mouse route completes within the three-star target.")
	await _screenshot("game-complete")
	_click(_game._ui._modal.find_child("Action_next", true, false))
	_check(_game._selected == 1 and _game._ui.current_mode == "playing", "The completion button starts the second level.")
	await _shoot_keys("ice", 4)
	_check(_game._state.status == "aiming", "The ice volley returns control for the next element.")
	_check(_game._state.enemies.any(func(enemy: Dictionary) -> bool: return enemy.hp > 0 and enemy.frozen > 0), "Ice reaches actual frozen enemy state.")
	await _screenshot("game-ice")
	await _shoot_keys("storm", -7)
	await _wait_result()
	_check(_game._state.status == "complete" and _game._state.shots == 2 and _game._state.hp == 3, "The ice-then-storm route clears level two through the actual UI.")
	_click(_game._ui._modal.find_child("Action_next", true, false))
	_check(_game._selected == 2, "The next-level flow reaches the boss arena.")
	await _screenshot("game-boss")
	await _shoot_keys("ice", 1)
	await _shoot_keys("ice", 18)
	await _shoot_keys("ice", -37)
	await _shoot_keys("fire", 0)
	await _wait_result()
	_check(_game._state.status == "complete" and _game._state.shots == 4 and _game._state.hp == 3, "The boss input route preserves the four-volley, full-life result.")
	_check(_game._progress.records.size() == 3, "All three completions are recorded in the same storage path.")
	stored = Progress.load_progress(_game.progress_path)
	for key: String in ["1", "2", "3"]:
		_check(stored.data.records[key].stars == 3, "Best stars persist for level " + key)
	await _screenshot("game-boss-complete")
	_click(_game._ui._modal.find_child("Action_retry", true, false))
	for _turn in range(5):
		await _shoot("fire", 1.3)
	await _wait_result()
	_check(_game._state.status == "failed" and _game._state.hp == 0, "Five poor volleys reproduce the real boss failure path.")
	var shots_before: int = _game._state.shots
	var boss_hp_before: int = _game._state.enemies[0].hp
	await _screenshot("game-failure")
	_click(_game._ui._modal.find_child("Action_continue", true, false))
	_check(_game._state.status == "aiming" and _game._state.hp == 2 and _game._state.continues == 1, "The actual continuation button restores two life points exactly once.")
	_check(_game._state.shots == shots_before and _game._state.enemies[0].hp == boss_hp_before, "Continuation preserves the battle's shots and enemy damage.")
	_click(_game._ui._chapter)
	_check(_game._ui.current_mode == "levels", "The actual chapter button opens level selection.")
	await _screenshot("game-levels")
	_click(_game._ui._modal.find_child("Level_1", true, false))
	_check(_game._selected == 0, "Selecting a row changes the chosen level.")
	_click(_game._ui._modal.find_child("Action_start", true, false))
	_check(_game._state.status == "aiming" and _game._state.shots == 0 and _game._state.continues == 0, "Starting from selection clears the previous battle presentation and rules state.")
	_key(KEY_ESCAPE)
	_click(_game._ui._modal.find_child("Action_home", true, false))
	_check(_game._ui.current_mode == "home", "Pause-to-home completes the return route.")
	_write_metrics()
	process_frame.disconnect(_sample_metrics)
	_game.queue_free()
	await create_timer(0.15).timeout
	print("Runtime: %d checks, %d failures" % [_checks, _failures])
	quit(0 if _failures == 0 else 1)


func _click(control: Control) -> void:
	assert(control != null and control.is_visible_in_tree(), "The expected UI action is visible.")
	var rect := control.get_global_rect()
	var point := rect.get_center()
	_pointer(point, true)
	_pointer(point, false)


func _pointer(point: Vector2, pressed: bool) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.position = point
	event.pressed = pressed
	root.push_input(event, true)


func _key(code: Key) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = true
	root.push_input(event, true)
	event = event.duplicate()
	event.pressed = false
	root.push_input(event, true)


func _aim_point(offset: float) -> Vector2:
	var angle := -PI / 2.0 + offset
	return Vector2(Tuning.LAUNCH_X, Tuning.LAUNCH_Y) + Vector2(cos(angle), sin(angle)) * 200.0


func _shoot(element: String, offset: float) -> void:
	await _shoot_at(element, _aim_point(offset))


func _shoot_at(element: String, point: Vector2) -> void:
	_check(_game._state.status == "aiming", "A volley starts only when control has returned.")
	_click(_game._ui._element_buttons[element])
	_check(_game._state.element == element, "The actual skill button selects " + element)
	_pointer(point, true)
	_pointer(point, false)
	await _wait_volley()


func _shoot_keys(element: String, steps: int) -> void:
	_check(_game._state.status == "aiming", "A keyboard volley starts after control returns.")
	_click(_game._ui._element_buttons[element])
	for _step in range(absi(steps)):
		_key(KEY_LEFT if steps < 0 else KEY_RIGHT)
	_key(KEY_SPACE)
	_check(_game._state.status == "shooting" and _game._state.element == element, "Space launches the selected element through the keyboard input route.")
	await _wait_volley()


func _wait_volley() -> void:
	var frames := 0
	while _game._state.status == "shooting" and frames < 600:
		await physics_frame
		frames += 1
		if _capture and _game._state.element == "storm" and not _captured.has("game-storm") and _game._effects._strokes.any(func(stroke: Dictionary) -> bool: return stroke.kind == "line"):
			await _screenshot("game-storm")
		if _capture and _game._state.element == "fire" and not _captured.has("game-fire") and _game._effects._pools.ember.particles.size() > 30:
			await _screenshot("game-fire")
	_check(frames < 600, "The complete volley returns within its real simulation lifetime.")


func _wait_result() -> void:
	var frames := 0
	while _game._ui.current_mode == "playing" and frames < 100:
		await process_frame
		frames += 1
	_check(_game._ui.current_mode in ["complete", "failed"], "The result presentation reaches a visible terminal panel.")


func _screenshot(name: String) -> void:
	if not _capture:
		return
	var transition: Tween = _game._ui._modal_tween
	if transition != null and transition.is_running():
		await transition.finished
	await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	_check(image.save_png("res://art/previews/%s.png" % name) == OK, "A native rendered screenshot is saved: " + name)
	_captured[name] = true


func _sample_metrics() -> void:
	if not _capture or not is_instance_valid(_game) or _game._state.is_empty() or _game._state.status != "shooting":
		return
	var fps := Engine.get_frames_per_second()
	if fps <= 0:
		return
	_metrics.append({"fps": fps, "frame_ms": _game.get_process_delta_time() * 1000.0,
		"draw_calls": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		"primitives": Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)})


func _write_metrics() -> void:
	if not _capture:
		return
	var file := FileAccess.open("res://art/previews/native-runtime.json", FileAccess.WRITE)
	file.store_string(JSON.stringify({"renderer": RenderingServer.get_video_adapter_name(), "resolution": [root.size.x, root.size.y], "samples": _metrics}, "\t"))
	file.close()
