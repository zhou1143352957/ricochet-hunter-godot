extends SceneTree

const Aim = preload("res://scripts/aim_input.gd")
const Geometry = preload("res://scripts/game_geometry.gd")
const Tuning = preload("res://scripts/combat_tuning.gd")
const Progress = preload("res://scripts/combat_progress.gd")

var assertions := 0
var failures := 0
var _ready_for_launch := true
var _launches: Array[Dictionary] = []
var _elements: Array[String] = []
var _pause_count := 0
var _test_path := "user://input-progress-test-%d-%d.json" % [OS.get_process_id(), Time.get_ticks_usec()]

func check(condition: bool, message: String) -> void:
	assertions += 1
	if not condition:
		failures += 1
		printerr("FAIL: ", message)

func _is_ready() -> bool:
	return _ready_for_launch

func _record_launch(angle: float, power: float) -> void:
	_launches.append({"angle": angle, "power": power})

func _select_element(element: String) -> void:
	_elements.append(element)

func _record_pause() -> void:
	_pause_count += 1

func new_input() -> Aim:
	_ready_for_launch = true
	_launches.clear()
	_elements.clear()
	_pause_count = 0
	return Aim.new(_is_ready, _record_launch, _select_element, _record_pause)

func mouse_button(pressed: bool, button: int = MOUSE_BUTTON_LEFT, device: int = 0) -> InputEventMouseButton:
	var event := InputEventMouseButton.new()
	event.pressed = pressed
	event.button_index = button
	event.device = device
	return event

func mouse_motion(device: int = 0) -> InputEventMouseMotion:
	var event := InputEventMouseMotion.new()
	event.device = device
	return event

func touch(pressed: bool, index: int, canceled: bool = false) -> InputEventScreenTouch:
	var event := InputEventScreenTouch.new()
	event.pressed = pressed
	event.index = index
	event.canceled = canceled
	return event

func touch_drag(index: int) -> InputEventScreenDrag:
	var event := InputEventScreenDrag.new()
	event.index = index
	return event

func key(code: int, pressed: bool = true, echo: bool = false) -> InputEventKey:
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = pressed
	event.echo = echo
	return event

func _initialize() -> void:
	_test_mouse()
	_test_touch()
	_test_availability_and_reset()
	_test_keys()
	_test_charge_timing()
	_test_keyboard_ownership()
	_test_charge_cancellation()
	_test_progress_records()
	_test_progress_files()
	print("INPUT / PROGRESS TESTS: ", assertions - failures, "/", assertions, " assertions passed")
	quit(1 if failures > 0 else 0)

func _test_mouse() -> void:
	var input := new_input()
	var start := Vector2(320.0, 480.0)
	var finish := Vector2(180.0, 420.0)
	check(not input.is_dragging() and not input.is_charging() and not input.has_preview() and input.power == 0.0, "Idle input has no aim or stored charge")
	input.handle_pointer(mouse_button(true), start)
	check(input.is_dragging() and input.is_charging() and input.has_preview(), "A real left press begins aiming and charging")
	check(input.power == 0.25 and _launches.is_empty(), "A mouse press starts at twenty-five percent without launching")
	check(absf(input.angle - Geometry.aim_angle_for(start).angle) < 0.000001, "Mouse aim uses simulation geometry")
	input.advance_charge(0.3)
	check(is_equal_approx(input.power, 0.5), "Holding a mouse for three tenths of a second reaches half power")
	input.handle_pointer(mouse_button(true), finish)
	check(is_equal_approx(input.power, 0.5) and is_equal_approx(input.angle, Geometry.aim_angle_for(start).angle), "Another mouse press cannot reset an owned charge or change its aim")
	input.handle_pointer(mouse_motion(), finish)
	check(absf(input.angle - Geometry.aim_angle_for(finish).angle) < 0.000001, "Mouse motion changes only the active aim")
	check(is_equal_approx(input.power, 0.5), "Aiming motion does not change elapsed charge")
	input.handle_pointer(mouse_button(false, MOUSE_BUTTON_RIGHT), finish)
	check(input.is_dragging() and _launches.is_empty(), "A right release cannot end a left drag")
	input.handle_pointer(mouse_button(false, MOUSE_BUTTON_LEFT, InputEvent.DEVICE_ID_EMULATION), finish)
	check(input.is_dragging() and _launches.is_empty(), "An emulated release cannot end a real mouse drag")
	input.handle_pointer(mouse_button(false), finish)
	check(not input.is_dragging() and not input.is_charging() and not input.has_preview() and input.power == 0.0, "A left release clears the gesture, preview and power")
	check(_launches.size() == 1 and is_equal_approx(_launches[0].angle, Geometry.aim_angle_for(finish).angle) and is_equal_approx(_launches[0].power, 0.5), "A left release launches its final aim and held power exactly once")
	input.handle_pointer(mouse_button(false), finish)
	check(_launches.size() == 1, "A duplicate mouse release does not launch again")
	var stored: float = input.angle
	input.handle_pointer(mouse_motion(), start)
	check(input.angle == stored, "Hover motion cannot move an idle aim")
	input = new_input()
	input.handle_pointer(mouse_button(true, MOUSE_BUTTON_RIGHT), start)
	check(not input.is_dragging(), "Right presses are ignored")
	input.handle_pointer(mouse_button(true, MOUSE_BUTTON_LEFT, InputEvent.DEVICE_ID_EMULATION), start)
	check(not input.is_dragging(), "Touch-emulated mouse presses are ignored")
	input.handle_pointer(mouse_button(true), start)
	stored = input.angle
	input.handle_pointer(mouse_motion(InputEvent.DEVICE_ID_EMULATION), finish)
	check(input.angle == stored, "Touch-emulated mouse motion cannot alter a real drag")
	input.handle_pointer(mouse_motion(), Vector2(240.0, 680.0))
	check(input.angle == stored, "Moving below the launch area keeps the last legal preview")
	input.handle_pointer(mouse_button(false), Vector2(240.0, 680.0))
	check(not input.is_dragging() and not input.is_charging() and input.power == 0.0 and _launches.is_empty(), "An invalid release clears charge without firing")
	input.handle_pointer(mouse_button(true), Vector2(240.0, Tuning.LAUNCH_Y - 23.0))
	check(not input.is_dragging(), "A press below the aim boundary is ignored")
	input.handle_pointer(mouse_button(true), Vector2(240.0, Tuning.LAUNCH_Y - 24.0))
	check(input.is_dragging(), "The exact authored aim boundary remains usable")
	input.reset()

func _test_touch() -> void:
	var input := new_input()
	var start := Vector2(300.0, 440.0)
	var finish := Vector2(160.0, 380.0)
	input.handle_pointer(touch(true, 3), start)
	check(input.is_dragging() and input.is_charging() and input.has_preview() and _launches.is_empty(), "A native touch claims its charging pointer without firing")
	input.advance_charge(0.45)
	check(is_equal_approx(input.power, 0.625), "A half-duration touch hold reaches sixty-two-and-a-half percent")
	var claimed: float = input.angle
	input.handle_pointer(touch(true, 4), finish)
	input.handle_pointer(touch_drag(4), finish)
	input.handle_pointer(touch(false, 4), finish)
	check(input.angle == claimed and input.is_dragging() and _launches.is_empty(), "A second touch cannot move or release the claimed pointer")
	input.handle_pointer(mouse_motion(), finish)
	input.handle_pointer(mouse_button(true), finish)
	input.handle_pointer(mouse_button(false), finish)
	check(input.angle == claimed and input.is_dragging() and is_equal_approx(input.power, 0.625), "Mouse events cannot hijack or reset a touch charge")
	check(not input.handle_key(key(KEY_SPACE)) and not input.handle_key(key(KEY_LEFT)), "Keyboard charging and aim cannot hijack an owned touch")
	input.handle_key(key(KEY_SPACE, false))
	check(input.is_dragging() and _launches.is_empty(), "An unrelated keyboard release leaves a touch charge owned")
	input.handle_pointer(touch_drag(3), finish)
	check(absf(input.angle - Geometry.aim_angle_for(finish).angle) < 0.000001, "The claimed touch moves the aim")
	input.handle_pointer(touch(false, 3), finish)
	check(_launches.size() == 1 and not input.is_dragging() and input.power == 0.0 and is_equal_approx(_launches[0].power, 0.625) and is_equal_approx(_launches[0].angle, Geometry.aim_angle_for(finish).angle), "The claimed touch releases its held power and final aim once")
	input.handle_pointer(touch(false, 3), finish)
	check(_launches.size() == 1, "Duplicate touch release does not launch again")
	input = new_input()
	input.handle_pointer(touch(true, 1), start)
	input.advance_charge(0.7)
	input.handle_pointer(touch(false, 1, true), finish)
	check(_launches.is_empty() and not input.is_dragging() and not input.is_charging() and not input.has_preview() and input.power == 0.0, "A canceled OS touch clears stored charge without launching")
	input.handle_pointer(touch_drag(1), finish)
	check(not input.is_dragging(), "A touch drag without a press cannot claim an aim")
	input.handle_pointer(touch(true, 2), start)
	check(input.power == 0.25, "A new touch after cancellation starts from minimum power")
	input.advance_charge(0.5)
	input.reset()
	input.handle_pointer(touch(false, 2), finish)
	check(_launches.is_empty(), "Reset prevents a stale touch release from launching")

func _test_availability_and_reset() -> void:
	var input := new_input()
	var point := Vector2(320.0, 430.0)
	_ready_for_launch = false
	input.handle_pointer(mouse_button(true), point)
	check(not input.is_dragging(), "A non-aiming game cannot begin a mouse drag")
	input.handle_pointer(touch(true, 0), point)
	check(not input.is_dragging(), "A non-aiming game cannot begin a touch drag")
	check(not input.handle_key(key(KEY_SPACE)) and not input.handle_key(key(KEY_RIGHT)), "Launch and direction keys respect game availability")
	_ready_for_launch = true
	input.handle_pointer(mouse_button(true), point)
	input.advance_charge(0.45)
	_ready_for_launch = false
	check(not input.has_preview(), "Losing launch availability hides an active preview")
	input.handle_pointer(mouse_button(false), point)
	check(_launches.is_empty() and not input.is_dragging() and not input.is_charging() and input.power == 0.0, "Losing readiness before mouse release clears its charge")
	_ready_for_launch = true
	input.handle_pointer(touch(true, 8), point)
	input.advance_charge(0.45)
	_ready_for_launch = false
	check(not input.has_preview(), "Losing readiness hides a touch preview")
	input.handle_pointer(touch(false, 8), point)
	check(_launches.is_empty() and not input.is_charging() and input.power == 0.0, "Losing readiness before touch release cancels its charge")
	_ready_for_launch = true
	input.handle_key(key(KEY_LEFT))
	var changed: float = input.angle
	check(input.has_preview(), "A direction key enables a keyboard preview")
	input.reset()
	check(not input.has_preview() and input.angle == changed, "Reset clears previews while retaining the chosen angle")
	input.reset(true)
	check(input.angle == -PI / 2.0, "A fresh level can reset the aim angle")
	input.handle_pointer(mouse_button(true), point)
	input.advance_charge(0.8)
	input.reset()
	input.handle_pointer(mouse_button(false), point)
	check(_launches.is_empty() and input.power == 0.0, "Reset invalidates stale mouse charge and release")

func _test_keys() -> void:
	var input := new_input()
	check(input.handle_key(key(KEY_SPACE)), "Space press is a handled charge input")
	check(input.is_charging() and input.has_preview() and not input.is_dragging() and input.power == 0.25 and _launches.is_empty(), "Space press begins a keyboard charge without launching")
	input.advance_charge(0.3)
	input.handle_key(key(KEY_SPACE, true, true))
	input.handle_key(key(KEY_SPACE))
	check(_launches.is_empty() and is_equal_approx(input.power, 0.5), "Space echo and repeated presses neither fire nor restart the charge")
	check(input.handle_key(key(KEY_SPACE, false)), "Releasing a keyboard charge is handled")
	check(_launches.size() == 1 and _launches[0].angle == -PI / 2.0 and is_equal_approx(_launches[0].power, 0.5), "Space release launches its charged power exactly once")
	check(not input.is_charging() and not input.has_preview() and input.power == 0.0, "Space release clears keyboard charge and preview")
	check(not input.handle_key(key(KEY_SPACE, false)) and _launches.size() == 1, "A duplicate Space release cannot launch again")
	input.handle_key(key(KEY_SPACE, true, true))
	check(not input.is_charging() and _launches.size() == 1, "A stale Space echo cannot create another charge")
	input = new_input()
	check(input.handle_key(key(KEY_LEFT)), "Left is a handled aim input")
	check(absf(input.angle - (-PI / 2.0 - Tuning.AIM_STEP)) < 0.000001, "Left moves the aim by its authored step")
	input.handle_key(key(KEY_LEFT, true, true))
	check(absf(input.angle - (-PI / 2.0 - 2.0 * Tuning.AIM_STEP)) < 0.000001, "Holding one direction continues the aim")
	input.handle_key(key(KEY_LEFT, false))
	input = new_input()
	input.handle_key(key(KEY_LEFT))
	input.handle_key(key(KEY_RIGHT))
	var simultaneous: float = input.angle
	input.handle_key(key(KEY_LEFT, true, true))
	input.handle_key(key(KEY_RIGHT, true, true))
	check(input.angle == simultaneous, "Opposing held directions suppress echo movement")
	input.handle_key(key(KEY_RIGHT, false))
	input.handle_key(key(KEY_LEFT, true, true))
	check(absf(input.angle - (simultaneous - Tuning.AIM_STEP)) < 0.000001, "Releasing one direction restores the remaining held direction")
	input.reset(true)
	for _repeat in range(100):
		input.handle_key(key(KEY_RIGHT, true, true))
	check(input.angle == -PI / 2.0 + Tuning.AIM_LIMIT, "Right aim clamps to the authored limit")
	input.handle_key(key(KEY_RIGHT, false))
	for _repeat in range(100):
		input.handle_key(key(KEY_LEFT, true, true))
	check(input.angle == -PI / 2.0 - Tuning.AIM_LIMIT, "Left aim clamps to the authored limit")
	input = new_input()
	for code: int in [KEY_1, KEY_2, KEY_3]:
		check(input.handle_key(key(code)), "An element key is handled")
		input.handle_key(key(code, true, true))
	check(_elements == ["fire", "ice", "storm"], "Element selection maps to real elements and ignores echo")
	input.handle_key(key(KEY_ESCAPE))
	input.handle_key(key(KEY_ESCAPE, true, true))
	check(_pause_count == 1, "Escape toggles pause exactly once per press")
	input.handle_pointer(mouse_button(true), Vector2(300.0, 440.0))
	var dragged: float = input.angle
	check(not input.handle_key(key(KEY_SPACE)) and not input.handle_key(key(KEY_LEFT)), "Keyboard cannot launch or alter an active pointer drag")
	check(input.angle == dragged and _launches.is_empty(), "A pointer gesture owns its launch angle")
	check(not input.handle_key(key(KEY_A)), "Unbound keys remain unhandled")
	input.reset(true)
	input.handle_key(key(KEY_RIGHT))
	input.reset(true)
	input.handle_key(key(KEY_LEFT, true, true))
	check(absf(input.angle - (-PI / 2.0 - Tuning.AIM_STEP)) < 0.000001, "Reset clears remembered held keys")

func _test_charge_timing() -> void:
	var input := new_input()
	check(Tuning.MIN_LAUNCH_POWER == 0.25 and Tuning.CHARGE_DURATION == 0.9, "The authored charge spans twenty-five to one hundred percent in nine tenths of a second")
	input.advance_charge(1.0)
	check(input.power == 0.0 and not input.is_charging(), "Elapsed time alone cannot create a charge")
	input.handle_key(key(KEY_SPACE))
	input.advance_charge(0.0)
	check(input.power == 0.25, "A zero-time hold retains the minimum launch power")
	input.advance_charge(0.225)
	check(is_equal_approx(input.power, 0.4375), "A quarter-duration hold reaches the first authored power point")
	input.advance_charge(0.225)
	check(is_equal_approx(input.power, 0.625), "A half-duration hold reaches the middle power point")
	input.advance_charge(0.225)
	check(is_equal_approx(input.power, 0.8125), "A three-quarter-duration hold reaches the upper power point")
	input.advance_charge(0.225)
	check(input.power == 1.0 and _launches.is_empty(), "A full-duration hold reaches full power without auto-firing")
	for _frame in range(20):
		input.advance_charge(0.3)
	check(input.power == 1.0 and input.is_charging() and _launches.is_empty(), "Holding beyond the limit keeps full power without extra launches")
	input.handle_key(key(KEY_SPACE, false))
	check(_launches.size() == 1 and _launches[0].power == 1.0 and input.power == 0.0, "Releasing an overheld charge launches the capped power once")
	input.handle_key(key(KEY_SPACE))
	input.handle_key(key(KEY_SPACE, false))
	check(_launches.size() == 2 and _launches[1].power == 0.25, "A quick tap after a full charge starts again at minimum power")
	for frame_count: int in [1, 6, 60]:
		input = new_input()
		input.handle_key(key(KEY_SPACE))
		for _frame in range(frame_count):
			input.advance_charge(0.3 / frame_count)
		check(is_equal_approx(input.power, 0.5), "The same hold time produces the same power across frame subdivisions")
		input.handle_key(key(KEY_SPACE, false))
		check(_launches.size() == 1 and is_equal_approx(_launches[0].power, 0.5), "Frame subdivisions preserve the released launch power")

func _test_keyboard_ownership() -> void:
	var input := new_input()
	var point := Vector2(320.0, 430.0)
	input.handle_key(key(KEY_RIGHT))
	var selected: float = input.angle
	input.handle_key(key(KEY_SPACE))
	input.advance_charge(0.3)
	input.handle_pointer(mouse_button(true), point)
	input.handle_pointer(mouse_motion(), point)
	input.handle_pointer(mouse_button(false), point)
	input.handle_pointer(touch(true, 5), point)
	input.handle_pointer(touch_drag(5), point)
	input.handle_pointer(touch(false, 5), point)
	check(input.is_charging() and not input.is_dragging() and input.angle == selected and is_equal_approx(input.power, 0.5) and _launches.is_empty(), "Mouse and touch cannot hijack a keyboard charge")
	input.handle_key(key(KEY_LEFT))
	check(is_equal_approx(input.angle, selected - Tuning.AIM_STEP) and is_equal_approx(input.power, 0.5), "Keyboard aim can adjust its own charged angle without resetting power")
	var released_angle: float = input.angle
	input.handle_key(key(KEY_SPACE, false))
	check(_launches.size() == 1 and _launches[0].angle == released_angle and is_equal_approx(_launches[0].power, 0.5), "Only the owning keyboard release fires its current angle and power")
	input = new_input()
	input.handle_key(key(KEY_LEFT))
	check(input.has_preview() and not input.is_charging(), "Keyboard preview alone does not own a charge")
	input.handle_pointer(mouse_button(true), point)
	check(input.is_dragging() and input.power == 0.25 and is_equal_approx(input.angle, Geometry.aim_angle_for(point).angle), "A real pointer can take over an uncharged keyboard preview")
	input.handle_key(key(KEY_SPACE, false))
	check(input.is_dragging() and _launches.is_empty(), "An unrelated Space release cannot fire a pointer-owned charge")
	input.handle_pointer(mouse_button(false), point)
	check(_launches.size() == 1 and _launches[0].power == 0.25, "The pointer owner still launches its own fresh minimum charge")

func _test_charge_cancellation() -> void:
	var input := new_input()
	input.handle_key(key(KEY_RIGHT))
	var retained_angle: float = input.angle
	input.handle_key(key(KEY_SPACE))
	input.advance_charge(0.8)
	input.reset()
	check(input.power == 0.0 and not input.is_charging() and not input.has_preview() and input.angle == retained_angle, "Reset cancels keyboard charge while retaining the selected angle")
	input.advance_charge(0.9)
	input.handle_key(key(KEY_SPACE, false))
	input.handle_key(key(KEY_SPACE, true, true))
	check(_launches.is_empty() and input.power == 0.0 and not input.is_charging(), "Stale release, elapsed time and echo cannot resurrect a reset charge")
	input.handle_key(key(KEY_SPACE))
	check(input.power == 0.25, "A fresh press after reset starts from minimum power")
	input.handle_key(key(KEY_SPACE, false))
	check(_launches.size() == 1 and _launches[0].power == 0.25, "Reset discards the previous power before the next valid launch")
	input = new_input()
	input.handle_key(key(KEY_SPACE))
	input.advance_charge(0.6)
	_ready_for_launch = false
	check(not input.has_preview(), "Losing readiness hides a keyboard charge preview")
	input.handle_key(key(KEY_SPACE, false))
	check(_launches.is_empty() and input.power == 0.0 and not input.is_charging(), "A keyboard release after losing readiness clears power without firing")
	_ready_for_launch = true
	input.handle_key(key(KEY_SPACE))
	input.handle_key(key(KEY_SPACE, false))
	check(_launches.size() == 1 and _launches[0].power == 0.25, "Restoring readiness starts a fresh charge instead of releasing the canceled one")
	input = new_input()
	input.handle_key(key(KEY_SPACE))
	input.advance_charge(0.6)
	input.handle_key(key(KEY_ESCAPE))
	input.handle_key(key(KEY_ESCAPE, true, true))
	check(_pause_count == 1, "Escape delegates one pause request while a keyboard charge is held")
	# Main owns cancellation in its pause callback; the controller delegates it.
	input.reset()
	_ready_for_launch = false
	input.handle_key(key(KEY_SPACE, false))
	check(_launches.is_empty() and input.power == 0.0 and not input.is_charging(), "The pause reset prevents a later Space release from firing")

func _test_progress_records() -> void:
	var initial: Dictionary = Progress.new_progress()
	check(initial == {"version": 2, "records": {}, "musicVolume": 0.55, "soundVolume": 0.8}, "New progress has the current independent audio schema")
	var untouched: Dictionary = initial.duplicate(true)
	var first: Dictionary = Progress.record_completion(initial, 1, 2, 6)
	check(initial == untouched, "Recording a completion cannot mutate the caller's progress")
	check(first.records["1"] == {"stars": 2, "shots": 6}, "A first completion records its actual score")
	var first_copy: Dictionary = first.duplicate(true)
	var stars: Dictionary = Progress.record_completion(first, 1, 3, 8)
	check(first == first_copy, "Updating a prior score returns a new record")
	check(stars.records["1"] == {"stars": 3, "shots": 6}, "Better stars preserve the lower historical shot count")
	var shots: Dictionary = Progress.record_completion(stars, 1, 1, 4)
	check(shots.records["1"] == {"stars": 3, "shots": 4}, "Fewer shots preserve the higher historical star count")
	var repeated: Dictionary = Progress.record_completion(shots, 1, 2, 9)
	check(repeated == shots, "A worse completion does not lower either best score")
	var second: Dictionary = Progress.record_completion(repeated, 2, 1, 10)
	check(second.records.size() == 2 and second.records["1"] == repeated.records["1"], "Different levels keep independent best records")
	second.musicVolume = 0.0
	second.soundVolume = 0.37
	var mixed: Dictionary = Progress.record_completion(second, 3, 3, 3)
	check(mixed.musicVolume == 0.0 and mixed.soundVolume == 0.37 and mixed.records.size() == 3, "Recording scores preserves distinct music and game sound preferences")

func _write_text(text: String) -> void:
	var file: FileAccess = FileAccess.open(_test_path, FileAccess.WRITE)
	check(file != null, "The isolated test record can be opened")
	if file == null:
		return
	file.store_string(text)
	file.close()

func same_progress(actual: Dictionary, expected: Dictionary) -> bool:
	# JSON numbers are floats; compare the integer-valued save contract explicitly.
	if actual.version != expected.version or not is_equal_approx(actual.musicVolume, expected.musicVolume) or not is_equal_approx(actual.soundVolume, expected.soundVolume) or actual.records.size() != expected.records.size():
		return false
	for level_id: String in expected.records:
		if not actual.records.has(level_id):
			return false
		var score: Dictionary = actual.records[level_id]
		var reference: Dictionary = expected.records[level_id]
		if score.stars != reference.stars or score.shots != reference.shots:
			return false
	return true

func _test_progress_files() -> void:
	var missing: Dictionary = Progress.load_progress(_test_path)
	check(missing.has("data") and missing.data == Progress.new_progress(), "A missing record creates new progress")
	var progress: Dictionary = Progress.record_completion(Progress.new_progress(), 1, 2, 6)
	progress = Progress.record_completion(progress, 2, 3, 4)
	progress.musicVolume = 0.17
	progress.soundVolume = 0.83
	check(Progress.save_progress(progress, _test_path) == OK, "A real record writes successfully")
	check(FileAccess.file_exists(_test_path) and not FileAccess.file_exists(_test_path + ".tmp"), "Saving replaces the record and leaves no temporary file")
	var loaded: Dictionary = Progress.load_progress(_test_path)
	check(loaded.has("data") and same_progress(loaded.data, progress), "Scores and two independent volumes survive a real file roundtrip")
	var updated: Dictionary = Progress.record_completion(progress, 1, 3, 5)
	check(Progress.save_progress(updated, _test_path) == OK, "A second save replaces the original record")
	var replaced: Dictionary = Progress.load_progress(_test_path)
	check(replaced.has("data") and same_progress(replaced.data, updated), "Loading reads the replaced best score")
	_write_text("{ invalid JSON")
	check(Progress.load_progress(_test_path).has("error"), "Malformed JSON reports an error instead of resetting progress")
	var invalid_records: Array = [
		[],
		{"version": 3, "records": {}, "musicVolume": 0.5, "soundVolume": 0.5},
		{"version": 2, "records": [], "musicVolume": 0.5, "soundVolume": 0.5},
		{"version": 2, "records": {}, "musicVolume": "0.5", "soundVolume": 0.5},
		{"version": 2, "records": {}, "musicVolume": 0.5},
	]
	for invalid: Variant in invalid_records:
		_write_text(JSON.stringify(invalid))
		check(Progress.load_progress(_test_path).has("error"), "Invalid save structure remains a visible error")
	var invalid_scores: Array = [
		[],
		{"shots": 1},
		{"stars": 1},
		{"stars": "3", "shots": 1},
		{"stars": true, "shots": 1},
		{"stars": 2, "shots": "1"},
		{"stars": 1.5, "shots": 1},
		{"stars": 0, "shots": 1},
		{"stars": 4, "shots": 1},
		{"stars": 1, "shots": 0},
		{"stars": 1, "shots": 1.5},
	]
	for invalid: Variant in invalid_scores:
		_write_text(JSON.stringify({"version": 2, "records": {"1": invalid}, "musicVolume": 0.55, "soundVolume": 0.8}))
		check(Progress.load_progress(_test_path).has("error"), "Invalid score values remain a visible error")
	check(Progress.save_progress(progress, _test_path + "-missing/record.json") != OK, "An unavailable save destination reports its I/O error")
	check(DirAccess.remove_absolute(_test_path) == OK, "The test removes only its own isolated record")
	check(not FileAccess.file_exists(_test_path), "The isolated test record is fully cleaned up")
