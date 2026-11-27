extends Node2D

const Rules = preload("res://scripts/combat_rules.gd")
const Tuning = preload("res://scripts/combat_tuning.gd")
const Arena = preload("res://scripts/arena_view.gd")
const Interface = preload("res://scripts/game_ui.gd")
const Audio = preload("res://scripts/game_audio.gd")

@export var initial_seed: int = 27112026

var _state: Dictionary = {}
var _selection: Dictionary = {}
var _arena: ArenaView
var _ui: GameUI
var _audio: GameAudio
var _run_number := 0
var _muted := false


func _ready() -> void:
	_state = Rules.create_run(initial_seed)
	_arena = Arena.new()
	_arena.name = "Arena"
	add_child(_arena)
	_arena.setup()
	_ui = Interface.new()
	_ui.name = "Interface"
	add_child(_ui)
	_ui.action_requested.connect(_on_action)
	_ui.card_selected.connect(_select_card)
	_ui.card_dropped.connect(_drop_card)
	_ui.card_stashed.connect(_stash_card)
	_ui.card_sold.connect(_sell_card)
	_ui.field_input.connect(_on_field_input)
	_audio = Audio.new()
	_audio.name = "Audio"
	add_child(_audio)
	_audio.setup()
	_refresh()


func _physics_process(delta: float) -> void:
	if _state.is_empty() or _state.status != "playing":
		return
	var result: Dictionary = Rules.step(_state, delta)
	_state = result.state
	_dispatch(result.events)
	_arena.advance_visual(delta)
	if _state.status in ["won", "lost"]:
		_selection = {}
	_refresh()


func _process(_delta: float) -> void:
	if not _state.is_empty() and _arena != null:
		_arena.present(_state, _selection, get_global_mouse_position())


func _refresh() -> void:
	_ui.present(_state, _selection)


func _dispatch(events: Array) -> void:
	_arena.play_events(events)
	_audio.play_events(events)


func _apply(result: Dictionary) -> void:
	_state = result.state
	if not result.ok:
		_ui.show_message(result.error)
		return
	_dispatch(result.events)
	_refresh()


func _on_action(action: String) -> void:
	match action:
		"start":
			_apply(Rules.start_run(_state))
		"pull":
			_selection = {}
			_apply(Rules.pull(_state))
		"pause":
			_pause()
		"resume":
			_apply(Rules.resume_run(_state))
			_audio.set_paused(false)
		"restart":
			_run_number += 1
			_selection = {}
			_state = Rules.create_run(initial_seed + _run_number)
			_audio.reset()
			_audio.set_paused(false)
			_arena.clear_visuals()
			_apply(Rules.start_run(_state))
		"mute":
			_muted = not _muted
			_audio.set_muted(_muted)
			_ui.set_muted(_muted)
			_ui.show_message("声音已关闭" if _muted else "声音已开启")


func _pause() -> void:
	if _state.status != "playing":
		return
	_selection = {}
	_apply(Rules.pause_run(_state))
	_audio.set_paused(true)


func _select_card(source: String, index: int) -> void:
	if _state.status != "playing":
		return
	var cards: Array = _state.reels if source == "reel" else _state.hand
	if cards[index].is_empty():
		return
	if _selection.get("source") == source and _selection.get("index") == index:
		_selection = {}
	else:
		_selection = {"source": source, "index": index}
	_refresh()


func _drop_card(source: String, index: int, point: Vector2) -> void:
	var result: Dictionary = Rules.use_card(_state, source, index, point)
	if result.ok:
		_selection = {}
	_apply(result)


func _stash_card(reel_index: int) -> void:
	var result: Dictionary = Rules.store_card(_state, reel_index)
	if result.ok:
		_selection = {}
	_apply(result)


func _sell_card(source: String, index: int) -> void:
	var result: Dictionary = Rules.sell_card(_state, source, index)
	if result.ok and _selection.get("source") == source and _selection.get("index") == index:
		_selection = {}
	_apply(result)


func _on_field_input(event: InputEvent, point: Vector2) -> void:
	if not event is InputEventMouseButton:
		return
	var mouse := event as InputEventMouseButton
	if not mouse.pressed:
		return
	if mouse.button_index == MOUSE_BUTTON_RIGHT:
		_selection = {}
		_refresh()
	elif mouse.button_index == MOUSE_BUTTON_LEFT and not _selection.is_empty():
		_drop_card(_selection.source, _selection.index, point)


func _unhandled_key_input(event: InputEvent) -> void:
	if not event is InputEventKey:
		return
	var key := event as InputEventKey
	if not key.pressed or key.echo:
		return
	match key.keycode:
		KEY_SPACE:
			_on_action("start" if _state.status == "ready" else "pull")
		KEY_ESCAPE:
			if _state.status == "playing":
				_pause()
			elif _state.status == "paused":
				_on_action("resume")
		KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6:
			_select_card("hand", int(key.keycode) - KEY_1)
		_:
			return
	get_viewport().set_input_as_handled()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and not _state.is_empty() and _ui != null:
		_pause()
