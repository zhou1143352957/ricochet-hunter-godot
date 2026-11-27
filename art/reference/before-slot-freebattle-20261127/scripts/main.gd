extends Node2D

const Rules = preload("res://scripts/combat_rules.gd")
const Tuning = preload("res://scripts/combat_tuning.gd")
const Progress = preload("res://scripts/combat_progress.gd")
const InputController = preload("res://scripts/aim_input.gd")
const Arena = preload("res://scripts/arena_view.gd")
const Interface = preload("res://scripts/game_ui.gd")
const Effects = preload("res://scripts/combat_effects.gd")
const Audio = preload("res://scripts/game_audio.gd")
const RESULT_PRESENTATION_TIME := 0.75

@export var progress_path: String = Progress.SAVE_PATH

var _levels: Array = []
var _selected := 0
var _level_page := 0
var _state: Dictionary = {}
var _progress: Dictionary = {}
var _arena: ArenaView
var _ui: GameUI
var _effects: CombatEffects
var _audio: GameAudio
var _aim: AimInput
var _result_delay := -1.0
var _rules_seen := false
var _audio_return_mode := ""


func _ready() -> void:
	Engine.max_fps = 60
	_ui = Interface.new()
	add_child(_ui)
	_ui.action_requested.connect(_on_action)
	_ui.level_selected.connect(_select_level)
	_ui.element_selected.connect(_select_element)
	_ui.field_input.connect(_on_field_input)
	_ui.audio_settings_changed.connect(_on_audio_settings_changed)
	var content := JSON.new()
	var error: Error = content.parse(FileAccess.get_file_as_string("res://assets/levels.json"))
	if error != OK:
		_fail("关卡数据无法读取。", content.get_error_message())
		return
	_levels = content.data
	_state = Rules.create_run(_level())
	var stored: Dictionary = Progress.load_progress(progress_path)
	if stored.has("error"):
		_fail("成绩记录无法读取。", stored.error)
		return
	_progress = stored.data
	_arena = Arena.new()
	add_child(_arena)
	_arena.setup(_level(), _state)
	_effects = Effects.new()
	_arena.get_stage().add_child(_effects)
	_effects.z_index = 10
	_effects.setup()
	_audio = Audio.new()
	add_child(_audio)
	_audio.setup(float(_progress.musicVolume), float(_progress.soundVolume))
	_aim = InputController.new(_can_aim, _launch, _select_element, _toggle_pause)
	_show_home()


func _level() -> Dictionary:
	return _levels[_selected]


func _can_aim() -> bool:
	return _ui.current_mode == "playing" and _state.status == "aiming"


func _on_field_input(event: InputEvent, point: Vector2) -> void:
	_aim.handle_pointer(event, point)


func _unhandled_key_input(event: InputEvent) -> void:
	if _ui.current_mode == "error" or _aim == null:
		return
	if _aim.handle_key(event as InputEventKey):
		get_viewport().set_input_as_handled()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and _aim != null:
		_aim.reset()
		if _ui.current_mode == "playing":
			_pause()


func _reset_presentation() -> void:
	_aim.reset(true)
	_effects.reset()
	_arena.reset_presentation()
	_audio.reset()
	_result_delay = -1.0


func _start_run() -> void:
	var element: String = _state.element
	_reset_presentation()
	_state = Rules.create_run(_level())
	_state.element = element
	_audio.set_paused(false)
	_ui.show_playing()
	_update_ui()


func _launch(angle: float, power: float) -> void:
	if not _can_aim():
		return
	var result: Dictionary = Rules.launch_run(_state, angle, _state.element, power)
	if result.has("error"):
		_fail("这一发无法发射。", result.error)
		return
	_state = result.state
	_aim.reset()
	_dispatch_events(result.events)
	_update_ui()


func _select_element(element: String) -> void:
	if not (_ui.current_mode == "home" or _can_aim()):
		return
	_state.element = element
	_update_ui()


func _toggle_pause() -> void:
	match _ui.current_mode:
		"playing":
			_pause()
		"paused":
			_resume()
		"levels":
			_show_home()
		"rules":
			_show_home()
		"audio_settings":
			_close_audio_settings()


func _pause() -> void:
	if _state.status not in ["aiming", "shooting"]:
		return
	_aim.reset()
	_state = Rules.pause_run(_state)
	_audio.set_paused(true)
	_ui.show_pause(_level())
	_update_ui()


func _resume() -> void:
	_aim.reset()
	_state = Rules.resume_run(_state)
	_audio.set_paused(false)
	_ui.show_playing()
	_update_ui()


func _continue_run() -> void:
	var result: Dictionary = Rules.continue_run(_state)
	if result.has("error"):
		_fail("本局无法继续续命。", result.error)
		return
	_reset_presentation()
	_state = result.state
	_audio.set_paused(false)
	_ui.show_playing()
	_update_ui()


func _show_home() -> void:
	var element: String = _state.element
	_reset_presentation()
	_state = Rules.create_run(_level())
	_state.element = element
	_audio.set_paused(true)
	_ui.show_home(_level())
	_update_ui()


func _show_levels() -> void:
	_aim.reset()
	_state = Rules.pause_run(_state)
	_audio.set_paused(true)
	_level_page = _selected / Interface.LEVELS_PER_PAGE
	_ui.show_levels(_levels, _selected, _progress.records, _level_page)
	_update_ui()


func _select_level(index: int) -> void:
	var element: String = _state.element
	_selected = index
	_level_page = index / Interface.LEVELS_PER_PAGE
	_reset_presentation()
	_state = Rules.create_run(_level())
	_state.element = element
	_ui.show_levels(_levels, _selected, _progress.records, _level_page)


func _turn_level_page(direction: int) -> void:
	var last_page := (_levels.size() - 1) / Interface.LEVELS_PER_PAGE
	_level_page = clampi(_level_page + direction, 0, last_page)
	_ui.show_levels(_levels, _selected, _progress.records, _level_page)
	_update_ui()


func _next_level() -> void:
	_selected = (_selected + 1) % _levels.size()
	_start_run()


func _commit_progress(next: Dictionary) -> bool:
	var error: Error = Progress.save_progress(next, progress_path)
	if error != OK:
		_fail("成绩记录无法保存。", error_string(error))
		return false
	_progress = next
	return true


func _request_start() -> void:
	if _rules_seen:
		_start_run()
		return
	_aim.reset()
	_audio.set_paused(true)
	_ui.show_rules()
	_update_ui()


func _confirm_rules() -> void:
	if _ui.current_mode != "rules":
		return
	_rules_seen = true
	_start_run()


func _open_audio_settings() -> void:
	_audio_return_mode = _ui.current_mode
	_aim.reset()
	if _audio_return_mode == "playing":
		_state = Rules.pause_run(_state)
	_audio.set_paused(true)
	_ui.show_audio_settings(float(_progress.musicVolume), float(_progress.soundVolume))
	_update_ui()


func _close_audio_settings() -> void:
	var return_mode := _audio_return_mode
	_audio_return_mode = ""
	match return_mode:
		"playing":
			_resume()
		"home":
			_ui.show_home(_level())
			_update_ui()
		"paused":
			_ui.show_pause(_level())
			_update_ui()


func _on_audio_settings_changed(music_volume: float, sound_volume: float) -> void:
	var next: Dictionary = _progress.duplicate(true)
	next.musicVolume = music_volume
	next.soundVolume = sound_volume
	if not _commit_progress(next):
		return
	_audio.set_music_volume(music_volume)
	_audio.set_sound_volume(sound_volume)
	_update_ui()


func _on_action(action: String) -> void:
	if action == "quit":
		get_tree().quit()
		return
	if _ui.current_mode == "error":
		return
	match action:
		"start":
			_request_start()
		"rules_confirm":
			_confirm_rules()
		"retry":
			_start_run()
		"pause":
			_pause()
		"resume":
			_resume()
		"continue":
			_continue_run()
		"next":
			_next_level()
		"home":
			_show_home()
		"levels":
			_show_levels()
		"levels_prev":
			_turn_level_page(-1)
		"levels_next":
			_turn_level_page(1)
		"audio_settings":
			_open_audio_settings()
		"audio_close":
			_close_audio_settings()


func _physics_process(_delta: float) -> void:
	if _ui.current_mode != "playing" or _state.status != "shooting":
		return
	var previous_status: String = _state.status
	var result: Dictionary = Rules.step_run(_level(), _state, Tuning.FIXED_STEP)
	if result.has("error"):
		_fail("弹丸碰撞计算失败。", result.error)
		return
	_state = result.state
	_dispatch_events(result.events)
	if _state.status != previous_status:
		_update_ui()


func _dispatch_events(events: Array) -> void:
	_arena.play_events(events)
	_effects.play_events(events, _state)
	_audio.play_events(events)
	for event: Dictionary in events:
		if event.kind not in ["complete", "failed"]:
			continue
		_aim.reset()
		if event.kind == "complete":
			var next := Progress.record_completion(_progress, int(_level().id), Rules.stars_for(_level(), _state), int(_state.shots))
			if not _commit_progress(next):
				return
		_result_delay = RESULT_PRESENTATION_TIME


func _process(delta: float) -> void:
	if _ui.current_mode == "error" or _state.is_empty():
		return
	if _can_aim():
		_aim.advance_charge(delta)
	# Menus freeze the world while their own interface transitions stay responsive.
	var presentation_delta := delta if _ui.current_mode in ["home", "playing"] else 0.0
	_arena.render_state(_level(), _state, _aim.angle, _aim.has_preview(), _ui.current_mode == "home", presentation_delta, _aim.power)
	_effects.render_state(_state, presentation_delta, _aim.has_preview())
	if _result_delay >= 0.0 and _ui.current_mode == "playing":
		_result_delay -= delta
		if _result_delay <= 0.0:
			_result_delay = -1.0
			if _state.status == "complete":
				_ui.show_complete(_level(), _state, _selected == _levels.size() - 1, Rules.stars_for(_level(), _state))
			else:
				_ui.show_failure(_state)
	_update_ui()


func _update_ui() -> void:
	_ui.update_state(_level(), _state, float(_progress.musicVolume), float(_progress.soundVolume))
	_ui.set_aim_power(_aim.power, _aim.is_charging() and _can_aim())


func _fail(message: String, detail: String) -> void:
	push_error(detail)
	if _aim != null:
		_aim.reset()
	if _audio != null:
		_audio.set_paused(true)
	_ui.show_error(message + "\n\n" + detail)
