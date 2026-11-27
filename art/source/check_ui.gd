extends SceneTree

const LEVEL_COLUMNS := [21, 121, 221, 321]
const LEVEL_ROWS := [116, 193, 270, 347, 424]

var assertions: int = 0
var failures: int = 0
var capture: bool = "--capture" in OS.get_cmdline_user_args()
var rendered_text: String = ""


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
	check(levels.size() == 100, "Level selection uses the actual 100-level campaign.")
	var level: Dictionary = levels[0]
	var state := {"hp": 3, "shots": 0, "bestCombo": 0, "combo": 0, "element": "fire", "enemies": level.enemies, "status": "aiming", "continues": 0}
	ui.show_home(level)
	ui.update_state(level, state, 0.55, 0.8)
	await process_frame
	check(ui.current_mode == "home", "Home state is explicit.")
	check(not ui._field.visible, "Home controls block aim input.")
	check(ui._hud.find_child("Chapter", true, false) == null, "The battle HUD does not retain a chapter banner.")
	check_no_titles(ui._home, level, "home")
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
	check(ui._field.get_rect() == Rect2(0, 90, 480, 630), "The enlarged aim field fills the 480 by 630 battle region.")
	check(root.gui_get_focus_owner() == null, "Starting play releases menu button focus.")
	ui.set_aim_power(0.63, true)
	check(ui._power_meter.get_rect() == Rect2(195, 20, 150, 48), "The power display occupies its reviewed top HUD rectangle.")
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
	touch.position = Vector2(250, 705)
	touch.pressed = true
	root.push_input(touch, true)
	check(field_events.size() == count_before_touch + 1, "Viewport native touch reaches the enlarged lower battle region once.")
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
	await check_level_pages(ui, levels, {"1": {"stars": 3, "shots": 1}, "2": {"stars": 3, "shots": 2}}, actions)
	check_modal_field_input(field_events, "level selection")
	await capture_ui("levels")
	state.shots = 4
	state.bestCombo = 19
	state.status = "complete"
	ui.show_complete(levels[9], state, false, 3)
	check(ui._modal.find_child("Action_next", true, false).text == "挑战下一关", "A chapter boss continues to the next campaign level.")
	check_no_titles(ui._modal, levels[9], "chapter completion")
	ui.show_complete(levels[-1], state, true, 3)
	check(ui.current_mode == "complete", "Completion state is explicit.")
	check_modal_field_input(field_events, "completion")
	check(ui._modal.find_child("Action_next", true, false).text == "再玩第一关", "The final campaign completion offers replay from level one.")
	check(ui._modal.find_child("Action_next", true, false).size == Vector2(342, 55), "The larger sans heading and primary style preserve the completion action size.")
	check_no_titles(ui._modal, levels[-1], "campaign completion")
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
	ui.show_complete(levels[-1], state, true, 1)
	ui.update_state(levels[-1], state, 0.55, 0.8)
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
	var characters: Dictionary = {}
	for character in rendered_text:
		var codepoint := character.unicode_at(0)
		if codepoint >= 0x3000 and codepoint <= 0x9fff:
			characters[codepoint] = character
	for codepoint in characters:
		check(body.has_char(codepoint), "The shared CJK font contains the runtime character %s." % characters[codepoint])
	print("Godot UI checks: %d assertions, %d failures." % [assertions, failures])
	ui.queue_free()
	await process_frame
	quit(0 if failures == 0 else 1)


func check_level_pages(ui, levels: Array, records: Dictionary, actions: Array) -> void:
	var chosen: Array = []
	ui.level_selected.connect(func(index): chosen.append(index))
	for page in range(5):
		var first := page * 20
		var end := first + 20
		ui.show_levels(levels, first, records, page)
		await create_timer(0.25).timeout
		check(ui.current_mode == "levels", "Page %d retains the explicit level selection state." % (page + 1))
		var panel: Control = ui._modal.get_node("DialogPanel")
		check(panel.get_rect() == Rect2(24, 87, 432, 635), "The level grid stays within the reviewed dialog rectangle.")
		var tiles: Array[Node] = panel.find_children("Level_*", "Button", true, false)
		check(tiles.size() == 20, "Each campaign page exposes exactly twenty level targets.")
		var copy := collect_text(panel)
		check(copy.contains("%02d–%02d · 共 100 关" % [first + 1, end]), "The page range identifies its real campaign bounds.")
		check(copy.contains("%d / 5" % (page + 1)), "The page indicator identifies all five campaign pages.")
		for index in range(first, end):
			var entry: Dictionary = levels[index]
			var tile: Button = panel.get_node("Level_%d" % int(entry.id))
			var slot := index - first
			var row := int(slot / 4)
			check(tile.get_rect() == Rect2(LEVEL_COLUMNS[slot % 4], LEVEL_ROWS[row], 90, 64), "Level %d keeps its reviewed four-column, five-row target." % int(entry.id))
			check(not tile.disabled, "Campaign level %d remains selectable." % int(entry.id))
			var number: Label = tile.get_child(0)
			check(number.text == "%02d" % int(entry.id), "Each tile presents its campaign number, including level one hundred.")
			var boss_badges := 0
			var stars := 0
			for child in tile.get_children():
				if child is TextureRect:
					var path: String = child.texture.resource_path
					boss_badges += 1 if path.ends_with("/emblem.svg") else 0
					stars += 1 if path.ends_with("/star.svg") else 0
			var has_boss: bool = entry.enemies.any(func(enemy: Dictionary) -> bool: return enemy.kind == "boss")
			check(boss_badges == int(has_boss), "Level %d displays a boss badge exactly when it contains a boss." % int(entry.id))
			check(stars == 3, "Every campaign number retains its three result star slots.")
			check(not copy.contains(str(entry.name)), "Level selection does not expose authored map names.")
		var first_tile: Button = panel.get_node("Level_%d" % (first + 1))
		var last_tile: Button = panel.get_node("Level_%d" % end)
		var selections_before := chosen.size()
		click_at(first_tile.get_global_rect().get_center())
		check(chosen.size() == selections_before + 1 and chosen[-1] == first, "The first target on page %d emits its actual zero-based level once." % (page + 1))
		click_at(last_tile.get_global_rect().get_center())
		check(chosen.size() == selections_before + 2 and chosen[-1] == end - 1, "The last target on page %d emits its actual zero-based level once." % (page + 1))
		var previous: Button = panel.get_node("Action_levels_prev")
		var next: Button = panel.get_node("Action_levels_next")
		check(previous.disabled == (page == 0), "Previous-page input is disabled only at the campaign start.")
		check(next.disabled == (page == 4), "Next-page input is disabled only at the campaign end.")
		var actions_before := actions.size()
		click_at(previous.get_global_rect().get_center())
		if page == 0:
			check(actions.size() == actions_before, "The disabled first-page previous button emits no action.")
		else:
			check(actions.size() == actions_before + 1 and actions[-1] == "levels_prev", "Real previous-page input emits its original action once.")
		actions_before = actions.size()
		click_at(next.get_global_rect().get_center())
		if page == 4:
			check(actions.size() == actions_before, "The disabled final-page next button emits no action.")
		else:
			check(actions.size() == actions_before + 1 and actions[-1] == "levels_next", "Real next-page input emits its original action once.")
		check_no_titles(panel, levels[first], "level selection page %d" % (page + 1))
		if page in [0, 4]:
			await capture_ui("levels-first" if page == 0 else "levels-last")


func collect_text(parent: Node) -> String:
	var result := ""
	if parent is Label or parent is Button or parent is RichTextLabel:
		result += parent.text + "\n"
	for child in parent.get_children():
		result += collect_text(child)
	return result


func check_no_titles(parent: Node, level: Dictionary, screen: String) -> void:
	var copy := collect_text(parent)
	check(not copy.contains("弹射猎人") and not copy.contains("Ricochet Hunter"), "The %s surface contains no game title." % screen)
	check(not copy.contains(str(level.name)), "The %s surface contains no authored level name." % screen)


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
	rendered_text += collect_text(root.find_child("Interface", true, false))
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
