extends SceneTree

var assertions: int = 0
var failures: int = 0
var capture: bool = "--capture" in OS.get_cmdline_user_args()


func _initialize() -> void:
	call_deferred("_run")


func check(condition: bool, message: String) -> bool:
	assertions += 1
	if not condition:
		failures += 1
		push_error(message)
	return condition


func _run() -> void:
	root.size = Vector2i(480, 800)
	var ui_script = load("res://scripts/game_ui.gd")
	if not check(ui_script != null and ui_script.can_instantiate(), "The UI script must parse and its artwork must be imported."):
		quit(1)
		return
	var ui = ui_script.new()
	root.add_child(ui)
	await process_frame
	var levels: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/levels.json"))
	var level: Dictionary = levels[0]
	var state := {"hp": 3, "shots": 0, "bestCombo": 0, "combo": 0, "element": "fire", "enemies": level.enemies, "status": "aiming", "continues": 0}
	ui.show_home(level)
	ui.update_state(level, state, 0.55, 0.8)
	await process_frame
	check(ui.current_mode == "home", "Home state is explicit.")
	check(not ui._field.visible, "Home controls block aim input.")
	check(ui._hud.find_child("Chapter", true, false) == null, "The battle HUD does not retain a chapter banner.")
	check(not ui._power_meter.visible, "Home does not display a power meter.")
	var actions: Array = []
	ui.action_requested.connect(func(action): actions.append(action))
	var start: Button = ui._home.get_node("Action_start")
	check(start.position == Vector2(91, 522) and start.size == Vector2(298, 59), "The illustrated start button uses the reviewed home layout.")
	check(ui._sound_button.position == Vector2(357, 20) and ui._sound_button.size == Vector2(48, 48), "The sound skin preserves its edge HUD hit rectangle.")
	check(ui._pause_button.position == Vector2(415, 20) and ui._pause_button.size == Vector2(48, 48), "The pause skin preserves its edge HUD hit rectangle.")
	for heart in ui._hearts:
		check(heart.size == Vector2(25, 25), "Heart illustrations retain the authored HUD size.")
	check(ui._sound_icon.size == Vector2(28, 28), "Sound artwork fits its 48 pixel button.")
	for button in ui._element_buttons.values():
		check(button.size.y >= 48, "Element hit targets are at least 48 design pixels.")
		check(not button.disabled, "Home allows element selection.")
		check(button.size == Vector2(142, 58), "The element skin does not enlarge its mobile hit rectangle.")
		check(button.get_child(0).size == Vector2(46, 46), "Element medallions fit their authored button bounds.")
	await capture_ui("home")
	var selections: Array = []
	ui.element_selected.connect(func(element): selections.append(element))
	var fire: Button = ui._element_buttons["fire"]
	var badge: TextureRect = fire.get_child(0)
	var badge_origin := badge.position
	var fire_rect := fire.get_rect()
	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	press.position = Vector2(88, 757)
	root.push_input(press, true)
	check(badge.position == badge_origin + Vector2(0, 3), "Real button input depresses the element artwork with the face.")
	check(fire.get_rect() == fire_rect, "Press feedback leaves the button hit rectangle stationary.")
	press = press.duplicate() as InputEventMouseButton
	press.pressed = false
	root.push_input(press, true)
	check(badge.position == badge_origin, "Releasing a button returns its artwork to the authored position.")
	check(selections == ["fire"], "A pressed and released element button emits its original selection contract once.")
	ui.show_playing()
	ui.update_state(level, state, 0.55, 0.8)
	check(ui._field.visible and not ui._pause_button.disabled, "Aiming enables the aim field and pause control.")
	check(root.gui_get_focus_owner() == null, "Starting play releases menu button focus.")
	ui.set_aim_power(0.63, true)
	check(ui._power_meter.visible and is_equal_approx(ui._power_bar.value, 0.63), "Charge is presented as the actual continuous value.")
	check(ui._power_label.text == "力度 63%", "The aiming display labels the authored power percentage.")
	await capture_ui("power")
	ui.set_aim_power(0.0, false)
	check(not ui._power_meter.visible, "Releasing aim removes the power meter.")
	await capture_ui("playing")
	var field_events: Array = []
	ui.field_input.connect(func(event, point): field_events.append({"event": event, "point": point}))
	ui._sound_button.grab_focus()
	var down := InputEventMouseButton.new()
	down.button_index = MOUSE_BUTTON_LEFT
	down.pressed = true
	down.position = Vector2(100, 345)
	root.push_input(down, true)
	check(field_events.size() == 1, "Viewport mouse input reaches the field once.")
	check(field_events[0].point == Vector2(100, 345), "Field points use the 480 by 800 design coordinate system.")
	check(root.gui_get_focus_owner() == null, "Field pointer input releases sound button focus.")
	var up := down.duplicate() as InputEventMouseButton
	up.pressed = false
	root.push_input(up, true)
	var count_before_touch := field_events.size()
	var touch := InputEventScreenTouch.new()
	touch.index = 0
	touch.position = Vector2(250, 400)
	touch.pressed = true
	root.push_input(touch, true)
	check(field_events.size() == count_before_touch + 1, "Viewport native touch reaches the field once.")
	check(field_events[-1].event is InputEventScreenTouch, "Field touch keeps its native event type.")
	check(field_events[-1].point == touch.position, "Touch points use the same design coordinates as mouse input.")
	touch = touch.duplicate() as InputEventScreenTouch
	touch.pressed = false
	root.push_input(touch, true)
	var count_before_modal := field_events.size()
	ui.show_rules()
	check(ui.current_mode == "rules" and not ui._field.visible, "Rules use their own modal state and block aiming.")
	check_modal_field_input(field_events, "rules")
	root.push_input(down, true)
	check(field_events.size() == count_before_modal, "Rules prevent viewport field input.")
	var actions_before_rules_sound := actions.size()
	click_at(ui._sound_button.get_global_rect().get_center())
	check(actions.size() == actions_before_rules_sound, "Rules keep the edge sound control disabled.")
	var confirm: Button = ui._modal.find_child("Action_rules_confirm", true, false)
	check(confirm != null and confirm.size == Vector2(342, 54), "Rules offer the explicit start action with a mobile-sized target.")
	await capture_ui("rules")
	click_at(confirm.get_global_rect().get_center())
	check(actions[-1] == "rules_confirm", "The rules confirmation emits its actual action once.")
	var mixes: Array = []
	ui.audio_settings_changed.connect(func(music, sound): mixes.append(Vector2(music, sound)))
	ui.show_audio_settings(0.55, 0.8)
	check(ui.current_mode == "audio_settings" and not ui._field.visible, "Audio settings have an explicit modal state.")
	check_modal_field_input(field_events, "audio settings")
	check(is_equal_approx(ui._music_slider.value, 0.55) and is_equal_approx(ui._sound_slider.value, 0.8), "Audio sliders open at the stored independent values.")
	check(mixes.is_empty(), "Constructing audio controls does not write preferences.")
	await create_timer(0.25).timeout
	var music_rect: Rect2 = ui._music_slider.get_global_rect()
	click_at(Vector2(music_rect.position.x + music_rect.size.x * 0.25, music_rect.get_center().y))
	check(not mixes.is_empty() and mixes[-1].x < 0.3 and mixes[-1].x > 0.2, "Actual viewport slider input changes music immediately.")
	check(is_equal_approx(mixes[-1].y, 0.8), "Changing music preserves the independent game-sound volume.")
	ui._sound_slider.value = 0.0
	check(is_equal_approx(mixes[-1].x, ui._music_slider.value) and mixes[-1].y == 0.0, "The game-sound control reaches zero without altering music.")
	check(ui._sound_value.text == "0%", "Volume labels follow real slider values.")
	root.push_input(down, true)
	check(field_events.size() == count_before_modal, "Audio settings do not leak pointer input into combat.")
	await capture_ui("audio")
	click_at(ui._modal.find_child("Action_audio_close", true, false).get_global_rect().get_center())
	check(actions[-1] == "audio_close", "Completing audio settings emits the close action.")
	ui.show_playing()
	ui.update_state(level, state, 0.55, 0.8)
	var count_before_pause := field_events.size()
	state.status = "shooting"
	ui.update_state(level, state, 0.55, 0.8)
	state.status = "complete"
	ui.update_state(level, state, 0.55, 0.8)
	check(ui.current_mode == "playing" and ui._pause_button.disabled and not ui._power_meter.visible, "The completion delay removes the power display and disables pause.")
	state.status = "failed"
	ui.update_state(level, state, 0.55, 0.8)
	check(ui.current_mode == "playing" and ui._pause_button.disabled and not ui._power_meter.visible, "The failure delay removes the power display and disables pause.")
	state.status = "shooting"
	ui.update_state(level, state, 0.55, 0.8)
	for button in ui._element_buttons.values():
		check(button.disabled and not ui._pause_button.disabled, "Returning to shooting restores pause and disables element switches.")
	ui.show_pause(level)
	check(ui.current_mode == "paused", "Pause state is explicit.")
	check(ui._modal.find_child("Action_levels", true, false) != null, "Level selection remains reachable from pause without a battle banner.")
	ui.update_state(level, state, 0.55, 0.8)
	check_modal_field_input(field_events, "pause")
	root.push_input(down, true)
	check(field_events.size() == count_before_pause, "Paused UI blocks viewport aim input.")
	var actions_before_pause_sound := actions.size()
	click_at(ui._sound_button.get_global_rect().get_center())
	check(actions.size() == actions_before_pause_sound + 1 and actions[-1] == "audio_settings", "Actual viewport input reaches the existing edge sound button through the pause backdrop.")
	await capture_ui("pause")
	ui.show_levels(levels, 1, {"1": {"stars": 3, "shots": 1}, "2": {"stars": 3, "shots": 2}})
	check(ui.current_mode == "levels", "Level selection state is explicit.")
	check_modal_field_input(field_events, "level selection")
	check(ui._modal.find_child("Level_3", true, false) != null, "All three authored levels are reachable.")
	for index in range(3):
		var row: Button = ui._modal.find_child("Level_%d" % (index + 1), true, false)
		check(row.position == Vector2(23, 128 + index * 133) and row.size == Vector2(386, 119), "Level card bevels preserve the authored selection targets.")
	await capture_ui("levels")
	state.shots = 4
	state.bestCombo = 19
	state.status = "complete"
	ui.show_complete(levels[2], state, true, 3)
	check(ui.current_mode == "complete", "Completion state is explicit.")
	check_modal_field_input(field_events, "completion")
	check(ui._modal.find_child("Action_next", true, false).text == "再玩第一关", "Boss completion offers the next playable route.")
	check(ui._modal.find_child("Action_next", true, false).size == Vector2(342, 55), "The larger sans heading and primary style preserve the completion action size.")
	await capture_ui("complete")
	state.status = "failed"
	state.hp = 0
	ui.show_failure(state)
	ui.update_state(level, state, 0.55, 0.8)
	check_modal_field_input(field_events, "failure")
	check(ui._modal.find_child("Action_continue", true, false) != null, "The first failure exposes one free demo continuation.")
	await capture_ui("failure")
	state.continues = 1
	ui.show_failure(state)
	check(ui._modal.find_child("Action_continue", true, false) == null, "A used continuation is removed from the failure flow.")
	state.status = "complete"
	state.hp = 2
	ui.show_complete(levels[2], state, true, 1)
	ui.update_state(levels[2], state, 0.55, 0.8)
	check(ui._modal.find_child("ResultNote", true, false).text == "本局续命已使用 · 通关最多 1 星。", "Continued completions explain their actual one-star cap.")
	await capture_ui("complete-continued")
	ui.show_error("成绩记录无法保存。\n\nUnable to open the save file.")
	check(ui.current_mode == "error", "Errors use an explicit blocking UI state.")
	check_modal_field_input(field_events, "error")
	check(ui._modal.find_child("Action_quit", true, false) != null, "Errors expose a real exit action.")
	root.push_input(down, true)
	check(field_events.size() == count_before_pause, "Error UI blocks viewport aim input.")
	await capture_ui("error")
	var body: Font = load("res://assets/fonts/NotoSansSC-Regular.ttf")
	var source := FileAccess.get_file_as_string("res://assets/levels.json")
	for script_name in DirAccess.get_files_at("res://scripts"):
		if script_name.ends_with(".gd"):
			source += FileAccess.get_file_as_string("res://scripts/" + script_name)
	var characters: Dictionary = {}
	for character in source:
		var codepoint := character.unicode_at(0)
		if codepoint >= 0x3000 and codepoint <= 0x9fff:
			characters[codepoint] = character
	for codepoint in characters:
		check(body.has_char(codepoint), "The shared CJK font contains the runtime character %s." % characters[codepoint])
	print("Godot UI checks: %d assertions, %d failures." % [assertions, failures])
	ui.queue_free()
	await process_frame
	quit(0 if failures == 0 else 1)


func check_modal_field_input(field_events: Array, screen: String) -> void:
	var events_before := field_events.size()
	var point := Vector2(475, 500)
	click_at(point)
	var touch := InputEventScreenTouch.new()
	touch.index = 0
	touch.position = point
	touch.pressed = true
	root.push_input(touch, true)
	touch = touch.duplicate() as InputEventScreenTouch
	touch.pressed = false
	root.push_input(touch, true)
	check(field_events.size() == events_before, "The %s modal blocks real mouse and touch outside its panel." % screen)


func capture_ui(screen: String) -> void:
	if not capture:
		return
	await create_timer(0.3).timeout
	await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	var path := "res://art/previews/ui-%s.png" % screen
	check(image.save_png(path) == OK, "The %s UI screenshot is saved." % screen)


func click_at(point: Vector2) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.position = point
	event.pressed = true
	root.push_input(event, true)
	event = event.duplicate() as InputEventMouseButton
	event.pressed = false
	root.push_input(event, true)
