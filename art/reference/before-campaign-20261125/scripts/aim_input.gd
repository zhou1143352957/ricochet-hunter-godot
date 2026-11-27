class_name AimInput
extends RefCounted

const Tuning = preload("res://scripts/combat_tuning.gd")
const Geometry = preload("res://scripts/game_geometry.gd")

var angle := -PI / 2.0
var power := 0.0
var _pointer_kind := ""
var _pointer_id := -1
var _keyboard_aim := false
var _keyboard_charge := false
var _charge_elapsed := 0.0
var _keys: Dictionary = {}
var _ready: Callable
var _launch: Callable
var _select_element: Callable
var _pause: Callable

func _init(ready: Callable, launch: Callable, select_element: Callable, pause: Callable) -> void:
	_ready = ready
	_launch = launch
	_select_element = select_element
	_pause = pause

func is_dragging() -> bool:
	return not _pointer_kind.is_empty()

func is_charging() -> bool:
	return is_dragging() or _keyboard_charge

func has_preview() -> bool:
	return _ready.call() and (is_charging() or _keyboard_aim)

func advance_charge(delta: float) -> void:
	if not is_charging():
		return
	_charge_elapsed = minf(Tuning.CHARGE_DURATION, _charge_elapsed + delta)
	power = lerpf(Tuning.MIN_LAUNCH_POWER, 1.0, _charge_elapsed / Tuning.CHARGE_DURATION)

func _start_charge() -> void:
	_charge_elapsed = 0.0
	power = Tuning.MIN_LAUNCH_POWER

func reset(clear_angle: bool = false) -> void:
	_pointer_kind = ""
	_pointer_id = -1
	_keyboard_aim = false
	_keyboard_charge = false
	_charge_elapsed = 0.0
	power = 0.0
	_keys.clear()
	if clear_angle:
		angle = -PI / 2.0

func _begin(kind: String, pointer_id: int, position: Vector2) -> void:
	if not _ready.call() or is_charging():
		return
	var aim: Dictionary = Geometry.aim_angle_for(position)
	if not aim.valid:
		return
	_pointer_kind = kind
	_pointer_id = pointer_id
	angle = aim.angle
	_keyboard_aim = false
	_start_charge()

func _move(kind: String, pointer_id: int, position: Vector2) -> void:
	if kind != _pointer_kind or pointer_id != _pointer_id:
		return
	var aim: Dictionary = Geometry.aim_angle_for(position)
	if aim.valid:
		angle = aim.angle

func _end(kind: String, pointer_id: int, position: Vector2, canceled: bool = false) -> void:
	if kind != _pointer_kind or pointer_id != _pointer_id:
		return
	var aim: Dictionary = Geometry.aim_angle_for(position)
	var ready: bool = _ready.call()
	var released_power := power
	reset()
	if ready and aim.valid and not canceled:
		angle = aim.angle
		_launch.call(angle, released_power)

func handle_pointer(event: InputEvent, position: Vector2) -> void:
	if event is InputEventMouseButton:
		# Touch is handled once through its native pointer; emulated mouse still
		# remains available to Godot's regular UI buttons.
		if event.device == InputEvent.DEVICE_ID_EMULATION or event.button_index != MOUSE_BUTTON_LEFT:
			return
		if event.pressed:
			_begin("mouse", 0, position)
		else:
			_end("mouse", 0, position)
	elif event is InputEventMouseMotion:
		if event.device != InputEvent.DEVICE_ID_EMULATION:
			_move("mouse", 0, position)
	elif event is InputEventScreenTouch:
		if event.pressed:
			_begin("touch", event.index, position)
		else:
			_end("touch", event.index, position, event.canceled)
	elif event is InputEventScreenDrag:
		_move("touch", event.index, position)

func handle_key(event: InputEventKey) -> bool:
	var key: int = event.keycode
	if not event.pressed:
		_keys.erase(key)
		if key == KEY_SPACE and _keyboard_charge:
			var ready: bool = _ready.call()
			var released_power := power
			reset()
			if ready:
				_launch.call(angle, released_power)
			return true
		return false
	if key == KEY_ESCAPE:
		if not event.echo:
			_pause.call()
		return true
	if key in [KEY_1, KEY_2, KEY_3]:
		if not event.echo:
			_select_element.call({KEY_1: "fire", KEY_2: "ice", KEY_3: "storm"}[key])
		return true
	if not _ready.call() or is_dragging():
		return false
	if key == KEY_SPACE:
		if not event.echo and not _keyboard_charge:
			_keyboard_charge = true
			_keyboard_aim = true
			_start_charge()
		return true
	if key not in [KEY_LEFT, KEY_RIGHT]:
		return false
	_keys[key] = true
	if event.echo and _keys.has(KEY_LEFT) and _keys.has(KEY_RIGHT):
		return true
	angle = clampf(angle + (-Tuning.AIM_STEP if key == KEY_LEFT else Tuning.AIM_STEP), -PI / 2.0 - Tuning.AIM_LIMIT, -PI / 2.0 + Tuning.AIM_LIMIT)
	_keyboard_aim = true
	return true

