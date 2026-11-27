class_name GameUI
extends CanvasLayer

signal action_requested(action: String)
signal level_selected(index: int)
signal element_selected(element: String)
signal field_input(event: InputEvent, point: Vector2)
signal audio_settings_changed(music_volume: float, sound_volume: float)

const BODY = preload("res://assets/fonts/NotoSansSC-Regular.ttf")
const BOLD = preload("res://assets/fonts/NotoSansSC-Semibold.ttf")
const DISPLAY = BOLD
const SOUND_ICON = preload("res://assets/ui/sound.svg")
const MUTE_ICON = preload("res://assets/ui/mute.svg")
const INK = Color("423429")
const PAPER = Color("fff0cc")
const MUTED_INK = Color("76644b")
const ELEMENTS = {
	"fire": {"title": "火焰"},
	"ice": {"title": "冰冻"},
	"storm": {"title": "雷电"},
}

var current_mode: String = "home"
var root_control: Control
var _field: Control
var _hud: Control
var _home: Control
var _modal: Control
var _modal_tween: Tween
var _hearts: Array[TextureRect] = []
var _sound_button: Button
var _sound_icon: TextureRect
var _pause_button: Button
var _metrics: Label
var _power_meter: Control
var _power_label: Label
var _power_bar: ProgressBar
var _music_slider: HSlider
var _sound_slider: HSlider
var _music_value: Label
var _sound_value: Label
var _element_buttons: Dictionary = {}
var _element_presentation: String = ""
var _last_silent: bool = false


func _ready() -> void:
	root_control = Control.new()
	root_control.name = "Interface"
	root_control.size = Vector2(480, 800)
	root_control.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root_control)
	_build_field()
	_build_hud()
	_build_home()
	_modal = Control.new()
	_modal.name = "Modal"
	_modal.size = Vector2(480, 800)
	_modal.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root_control.add_child(_modal)
	_modal.hide()
	_mode("home")


func _build_field() -> void:
	_field = Control.new()
	_field.name = "AimField"
	_field.position = Vector2(0, 145)
	_field.size = Vector2(480, 570)
	_field.focus_mode = Control.FOCUS_NONE
	root_control.add_child(_field)
	_field.gui_input.connect(_on_field_input)


func _on_field_input(event: InputEvent) -> void:
	if current_mode != "playing":
		return
	if not (event is InputEventMouseButton or event is InputEventMouseMotion or event is InputEventScreenTouch or event is InputEventScreenDrag):
		return
	if (event is InputEventMouseButton and event.pressed) or (event is InputEventScreenTouch and event.pressed):
		_release_ui_focus()
	var point: Vector2 = event.position + _field.position
	field_input.emit(event, point)
	_field.accept_event()


func _release_ui_focus() -> void:
	var focused := get_viewport().gui_get_focus_owner()
	if focused != null:
		focused.release_focus()


func _build_hud() -> void:
	_hud = _control(root_control, "HUD", Rect2(0, 0, 480, 800))
	_panel(_hud, Rect2(17, 20, 170, 48), "hud")
	_label(_hud, "生命", Rect2(30, 25, 37, 37), 12, PAPER, BOLD)
	for index in range(3):
		_hearts.append(_texture(_hud, "heart", Rect2(73 + index * 33, 30, 25, 25)))
	_sound_button = _icon_button(_hud, "sound", Rect2(357, 20, 48, 48), "audio_settings", "声音设置")
	_sound_icon = _sound_button.get_child(0) as TextureRect
	_pause_button = _icon_button(_hud, "pause", Rect2(415, 20, 48, 48), "pause", "暂停挑战")
	_metrics = _label(_hud, "", Rect2(243, 79, 214, 25), 12, PAPER, BOLD, HORIZONTAL_ALIGNMENT_RIGHT)
	_metrics.add_theme_color_override("font_outline_color", INK)
	_metrics.add_theme_constant_override("outline_size", 1)
	_power_meter = _control(_hud, "AimPower", Rect2(25, 654, 150, 58))
	_panel(_power_meter, Rect2(0, 0, 150, 58), "hud")
	_power_label = _label(_power_meter, "力度 0%", Rect2(13, 6, 124, 23), 12, PAPER, BOLD)
	_power_bar = ProgressBar.new()
	_power_bar.position = Vector2(14, 32)
	_power_bar.size = Vector2(121, 12)
	_power_bar.max_value = 1.0
	_power_bar.show_percentage = false
	_power_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_power_bar.add_theme_stylebox_override("background", _track_box(Color("483b2c")))
	_power_bar.add_theme_stylebox_override("fill", _track_box(Color("f3ba58")))
	_power_meter.add_child(_power_bar)
	_power_meter.hide()
	for index in range(3):
		var element: String = ["fire", "ice", "storm"][index]
		var data: Dictionary = ELEMENTS[element]
		var button := Button.new()
		button.name = "Element_" + element
		button.position = Vector2(17 + index * 152, 730)
		button.size = Vector2(142, 58)
		button.text = data.title
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.add_theme_font_override("font", BOLD)
		button.add_theme_font_size_override("font_size", 18)
		button.add_theme_color_override("font_color", PAPER)
		button.add_theme_color_override("font_hover_color", PAPER)
		button.add_theme_color_override("font_pressed_color", PAPER)
		button.add_theme_color_override("font_outline_color", INK)
		button.add_theme_constant_override("outline_size", 1)
		button.add_theme_color_override("font_disabled_color", MUTED_INK)
		_hud.add_child(button)
		_texture(button, element, Rect2(6, 6, 46, 46))
		button.pressed.connect(_select_element.bind(element, button))
		_element_buttons[element] = button


func _build_home() -> void:
	_home = _control(root_control, "Home", Rect2(0, 0, 480, 800))
	var title := _label(_home, "弹射猎人", Rect2(42, 77, 396, 56), 43, PAPER, DISPLAY, HORIZONTAL_ALIGNMENT_CENTER)
	title.add_theme_color_override("font_outline_color", INK)
	title.add_theme_constant_override("outline_size", 1)
	title.add_theme_color_override("font_shadow_color", Color("304b5488"))
	title.add_theme_constant_override("shadow_offset_y", 2)
	_texture(_home, "flourish", Rect2(100, 137, 280, 15))
	var subtitle := _label(_home, "回 响 遗 迹", Rect2(125, 152, 230, 25), 14, INK, BOLD, HORIZONTAL_ALIGNMENT_CENTER)
	subtitle.add_theme_color_override("font_outline_color", PAPER)
	subtitle.add_theme_constant_override("outline_size", 1)
	_button(_home, "开始挑战", Rect2(91, 539, 298, 59), "start", true)
	var levels_button := _button(_home, "选择关卡", Rect2(148, 633, 184, 48), "levels", false)
	for style_name in ["normal", "hover", "pressed", "disabled"]:
		levels_button.add_theme_stylebox_override(style_name, StyleBoxEmpty.new())
	levels_button.add_theme_color_override("font_color", INK)
	levels_button.add_theme_color_override("font_hover_color", Color("98603c"))
	levels_button.add_theme_color_override("font_pressed_color", Color("734b3a"))
	levels_button.add_theme_color_override("font_outline_color", PAPER)
	levels_button.add_theme_constant_override("outline_size", 1)


func _mode(value: String) -> void:
	current_mode = value
	_home.visible = value == "home"
	_field.visible = value == "playing"
	_modal.visible = value not in ["home", "playing"]
	_metrics.visible = value == "playing"
	if value != "playing":
		_power_meter.hide()
	_pause_button.disabled = value != "playing"
	_sound_button.disabled = value not in ["home", "playing", "paused"]
	if value == "playing":
		_release_ui_focus()


func show_home(_level: Dictionary) -> void:
	_mode("home")
	_home.get_node("Action_start").grab_focus()


func show_playing() -> void:
	_mode("playing")


func show_rules() -> void:
	_mode("rules")
	var panel := _dialog(Rect2(35, 151, 410, 505))
	_label(panel, "游戏规则", Rect2(30, 30, 350, 45), 30, INK, BOLD, HORIZONTAL_ALIGNMENT_CENTER)
	_label(panel, "按住瞄准，蓄力后松手发射", Rect2(32, 88, 346, 32), 17, INK, BOLD, HORIZONTAL_ALIGNMENT_CENTER)
	_label(panel, "按住越久，力度越大。\n低力度飞得近，满力度能多次反弹。", Rect2(36, 130, 338, 56), 15, MUTED_INK, BODY, HORIZONTAL_ALIGNMENT_CENTER)
	for index in range(3):
		var element: String = ["fire", "ice", "storm"][index]
		_texture(panel, element, Rect2(38, 204 + index * 51, 39, 39))
		_label(panel, {"fire": "火焰：灼烧、溅射；接冰触发融爆。", "ice": "冰冻：减缓敌人，打断岩王蓄力。", "storm": "雷电：连锁攻击；接冰触发碎冰。"}[element], Rect2(89, 204 + index * 51, 281, 40), 14, INK)
	_label(panel, "清除敌人即可通关，生命耗尽则失败。\n左右键调整角度，按住空格蓄力，松开发射。", Rect2(34, 365, 342, 51), 13, MUTED_INK, BODY, HORIZONTAL_ALIGNMENT_CENTER)
	var confirm := _button(panel, "开始挑战", Rect2(34, 435, 342, 54), "rules_confirm", true)
	confirm.grab_focus()


func show_audio_settings(music: float, sound: float) -> void:
	_mode("audio_settings")
	var panel := _dialog(Rect2(35, 223, 410, 354))
	_label(panel, "声音设置", Rect2(30, 29, 350, 44), 30, INK, BOLD, HORIZONTAL_ALIGNMENT_CENTER)
	_label(panel, "背景音乐", Rect2(34, 99, 257, 28), 17, INK, BOLD)
	_music_value = _label(panel, "", Rect2(296, 99, 80, 28), 15, MUTED_INK, BOLD, HORIZONTAL_ALIGNMENT_RIGHT)
	_music_slider = _volume_slider(panel, "MusicVolume", Vector2(34, 136), music)
	_label(panel, "游戏声音", Rect2(34, 188, 257, 28), 17, INK, BOLD)
	_sound_value = _label(panel, "", Rect2(296, 188, 80, 28), 15, MUTED_INK, BOLD, HORIZONTAL_ALIGNMENT_RIGHT)
	_sound_slider = _volume_slider(panel, "SoundVolume", Vector2(34, 225), sound)
	_music_slider.value_changed.connect(_on_volume_changed)
	_sound_slider.value_changed.connect(_on_volume_changed)
	_update_volume_labels()
	var close := _button(panel, "完成", Rect2(34, 282, 342, 54), "audio_close", true)
	close.grab_focus()


func _volume_slider(parent: Control, node_name: String, position: Vector2, value: float) -> HSlider:
	var slider := HSlider.new()
	slider.name = node_name
	slider.position = position
	slider.size = Vector2(342, 30)
	slider.min_value = 0.0
	slider.max_value = 1.0
	slider.step = 0.01
	slider.value = value
	slider.add_theme_stylebox_override("slider", _track_box(Color("958569")))
	slider.add_theme_stylebox_override("grabber_area", _track_box(Color("d3a751")))
	slider.add_theme_stylebox_override("grabber_area_highlight", _track_box(Color("f0c46f")))
	slider.add_theme_icon_override("grabber", load("res://assets/ui/slider_knob.svg"))
	slider.add_theme_icon_override("grabber_highlight", load("res://assets/ui/slider_knob.svg"))
	parent.add_child(slider)
	return slider


func _track_box(color: Color) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = color
	style.set_corner_radius_all(6)
	style.set_content_margin_all(5)
	return style


func _on_volume_changed(_value: float) -> void:
	_update_volume_labels()
	audio_settings_changed.emit(_music_slider.value, _sound_slider.value)


func _update_volume_labels() -> void:
	_music_value.text = "%d%%" % roundi(_music_slider.value * 100.0)
	_sound_value.text = "%d%%" % roundi(_sound_slider.value * 100.0)


func set_aim_power(power: float, charging: bool) -> void:
	_power_meter.visible = current_mode == "playing" and charging
	_power_bar.value = power
	_power_label.text = "力度 %d%%" % roundi(power * 100.0)


func show_error(message: String) -> void:
	_mode("error")
	var panel := _dialog(Rect2(35, 215, 410, 370))
	_dialog_heading(panel, "本次操作未完成", "出现错误")
	var detail := RichTextLabel.new()
	detail.position = Vector2(34, 122)
	detail.size = Vector2(342, 136)
	detail.text = message
	detail.selection_enabled = true
	detail.add_theme_font_override("normal_font", BODY)
	detail.add_theme_font_size_override("normal_font_size", 15)
	detail.add_theme_color_override("default_color", MUTED_INK)
	panel.add_child(detail)
	var quit_button := _button(panel, "退出游戏", Rect2(34, 281, 342, 55), "quit", true)
	quit_button.grab_focus()


func show_pause(_level: Dictionary) -> void:
	_mode("paused")
	var panel := _dialog(Rect2(35, 206, 410, 417))
	_label(panel, "休息一下", Rect2(24, 48, 362, 47), 32, INK, DISPLAY, HORIZONTAL_ALIGNMENT_CENTER)
	_texture(panel, "emblem", Rect2(159, 112, 92, 92))
	var resume_button := _button(panel, "继续挑战", Rect2(34, 250, 342, 56), "resume", true)
	_button(panel, "重新开始", Rect2(34, 320, 166, 48), "retry", false)
	_button(panel, "返回首页", Rect2(210, 320, 166, 48), "home", false)
	_button(panel, "选择关卡", Rect2(96, 375, 218, 31), "levels", false)
	resume_button.grab_focus()


func show_failure(state: Dictionary) -> void:
	_mode("failed")
	var panel := _dialog(Rect2(35, 198, 410, 433))
	_dialog_heading(panel, "遗迹仍在等待你的下一发", "再来一发")
	_label(panel, "第 %d 发 · 最高 %d 连击" % [int(state.shots), int(state.bestCombo)], Rect2(36, 113, 338, 32), 15, INK, BOLD, HORIZONTAL_ALIGNMENT_CENTER)
	_label(panel, "用冰冻稳住敌人，\n或借墙壁绕到他们背后。", Rect2(35, 152, 340, 59), 14, MUTED_INK, BODY, HORIZONTAL_ALIGNMENT_CENTER)
	var retry := _button(panel, "重新挑战", Rect2(34, 226, 342, 54), "retry", true)
	if int(state.continues) == 0:
		var continue_button := _button(panel, "试玩续命 · 恢复 2 点生命", Rect2(34, 293, 342, 65), "continue", false)
		continue_button.add_theme_font_size_override("font_size", 15)
		var box := _surface("ice")
		box.content_margin_bottom = 22
		continue_button.add_theme_stylebox_override("normal", box)
		var hover := _surface("ice_hover")
		hover.content_margin_bottom = 22
		continue_button.add_theme_stylebox_override("hover", hover)
		var pressed := _surface("ice_pressed", true)
		pressed.content_margin_bottom = 19
		continue_button.add_theme_stylebox_override("pressed", pressed)
		_label(continue_button, "每局一次 · 敌人后退 · 通关最多 1 星", Rect2(14, 31, 314, 16), 10, MUTED_INK, BODY, HORIZONTAL_ALIGNMENT_CENTER)
	else:
		_label(panel, "本局续命已使用", Rect2(34, 295, 342, 43), 13, MUTED_INK, BODY, HORIZONTAL_ALIGNMENT_CENTER)
	_button(panel, "选择关卡", Rect2(34, 370, 166, 48), "levels", false)
	_button(panel, "返回首页", Rect2(210, 370, 166, 48), "home", false)
	retry.grab_focus()


func show_complete(level: Dictionary, state: Dictionary, last: bool, stars: int) -> void:
	_mode("complete")
	var panel := _dialog(Rect2(35, 186, 410, 467))
	_dialog_heading(panel, "%02d · %s" % [int(level.id), str(level.name)], "岩王已击败" if last else "清场成功")
	for index in range(3):
		var star := _texture(panel, "star", Rect2(109 + index * 66, 111, 60, 60))
		star.modulate = Color.WHITE if index < stars else Color(0.56, 0.64, 0.59, 0.36)
	var values := [int(state.shots), int(state.bestCombo), int(state.hp)]
	var captions := ["发完成", "最高连击", "剩余生命"]
	for index in range(3):
		_label(panel, str(values[index]), Rect2(39 + index * 113, 187, 106, 54), 36, INK, DISPLAY, HORIZONTAL_ALIGNMENT_CENTER)
		_label(panel, captions[index], Rect2(39 + index * 113, 239, 106, 23), 11, MUTED_INK, BODY, HORIZONTAL_ALIGNMENT_CENTER)
	var note: String
	if int(state.continues) > 0:
		note = "本局续命已使用 · 通关最多 1 星。"
	elif stars == 3:
		note = "漂亮的反弹！试试另一种元素组合。"
	else:
		note = "保留 2 点生命，在 %d 发内完成可获 3 星。" % int(level.parShots)
	var result_note := _label(panel, note, Rect2(32, 278, 346, 49), 13, MUTED_INK, BODY, HORIZONTAL_ALIGNMENT_CENTER)
	result_note.name = "ResultNote"
	var next_button := _button(panel, "再玩第一关" if last else "挑战下一关", Rect2(34, 337, 342, 55), "next", true)
	_button(panel, "再挑战一次", Rect2(34, 406, 166, 48), "retry", false)
	_button(panel, "选择关卡", Rect2(210, 406, 166, 48), "levels", false)
	next_button.grab_focus()


func show_levels(levels: Array, selected: int, records: Dictionary) -> void:
	_mode("levels")
	var panel := _dialog(Rect2(24, 87, 432, 635))
	_icon_button(panel, "back", Rect2(18, 19, 48, 48), "home", "返回首页")
	_label(panel, "选一场挑战", Rect2(87, 25, 317, 46), 29, INK, DISPLAY)
	_label(panel, "反弹、元素配合，再到岩王决战。", Rect2(26, 84, 380, 28), 13, MUTED_INK)
	for index in range(levels.size()):
		var level: Dictionary = levels[index]
		var row := Button.new()
		row.name = "Level_%d" % (index + 1)
		row.position = Vector2(23, 128 + index * 133)
		row.size = Vector2(386, 119)
		_apply_button_skin(row, "row_selected" if index == selected else "row")
		panel.add_child(row)
		_panel(row, Rect2(12, 12, 70, 56), "number")
		var number := _label(row, "%02d" % int(level.id), Rect2(18, 14, 59, 52), 31, PAPER, DISPLAY, HORIZONTAL_ALIGNMENT_CENTER)
		number.add_theme_color_override("font_outline_color", INK)
		number.add_theme_constant_override("outline_size", 1)
		_label(row, str(level.name), Rect2(92, 15, 272, 30), 20, INK, BOLD)
		var record: Dictionary = records.get(str(int(level.id)), {})
		var description: String = "最好 %d 发完成" % int(record.shots) if not record.is_empty() else str(level.description)
		_label(row, description, Rect2(94, 52, 270, 39), 12, MUTED_INK)
		for star_index in range(3):
			var star := _texture(row, "star", Rect2(19 + star_index * 20, 76, 19, 19))
			star.modulate = Color.WHITE if star_index < int(record.get("stars", 0)) else Color(0.56, 0.64, 0.59, 0.36)
		row.pressed.connect(_choose_level.bind(index))
	var start_button := _button(panel, "开始第 %d 关" % (selected + 1), Rect2(46, 555, 340, 56), "start", true)
	start_button.grab_focus()


func _choose_level(index: int) -> void:
	level_selected.emit(index)


func _select_element(element: String, button: Button) -> void:
	button.release_focus()
	element_selected.emit(element)


func update_state(_level: Dictionary, state: Dictionary, music_volume: float, sound_volume: float) -> void:
	for index in range(_hearts.size()):
		_hearts[index].modulate = Color.WHITE if index < int(state.hp) else Color(0.55, 0.64, 0.62, 0.32)
	var silent := music_volume == 0.0 and sound_volume == 0.0
	if silent != _last_silent:
		_sound_icon.texture = MUTE_ICON if silent else SOUND_ICON
		_last_silent = silent
	var remaining := 0
	for enemy in state.enemies:
		if int(enemy.hp) > 0 and str(enemy.kind) != "barrel":
			remaining += 1
	_metrics.text = "%d 发 · 剩 %d 怪" % [int(state.shots), remaining]
	if int(state.combo) > 1:
		_metrics.text += " · %d 连击" % int(state.combo)
	var status := str(state.status)
	if current_mode == "playing":
		_pause_button.disabled = status in ["complete", "failed"]
		_sound_button.disabled = status in ["complete", "failed"]
	if status != "aiming":
		_power_meter.hide()
	var enabled: bool = current_mode == "home" or (current_mode == "playing" and str(state.status) == "aiming")
	var presentation := str(state.element) + str(enabled)
	if presentation == _element_presentation:
		return
	_element_presentation = presentation
	for element in _element_buttons:
		var button: Button = _element_buttons[element]
		var selected: bool = str(state.element) == element
		for style_name in ["normal", "hover", "pressed", "disabled"]:
			var skin: String = element if selected else element + "_quiet"
			if style_name != "normal":
				skin = "disabled" if style_name == "disabled" else element + "_" + style_name
			var style := _surface(skin, style_name == "pressed")
			style.content_margin_left = 56
			style.content_margin_right = 8
			style.content_margin_bottom = 9 if style_name == "pressed" else 12
			button.add_theme_stylebox_override(style_name, style)
		button.add_theme_stylebox_override("focus", _focus_box())
		button.disabled = not enabled
		var badge := button.get_child(0) as TextureRect
		badge.modulate = Color.WHITE if selected or enabled else Color(0.70, 0.78, 0.75)


func _dialog(rect: Rect2) -> Control:
	if _modal_tween != null and _modal_tween.is_running():
		_modal_tween.kill()
	for child in _modal.get_children():
		_modal.remove_child(child)
		child.queue_free()
	var dim := ColorRect.new()
	dim.size = Vector2(480, 800)
	dim.color = Color(0.07, 0.11, 0.11, 0.52)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_modal.add_child(dim)
	var panel := _panel(_modal, rect, "panel", 24)
	panel.name = "DialogPanel"
	panel.modulate.a = 0.0
	panel.position.y += 10
	_modal_tween = create_tween().set_parallel(true)
	_modal_tween.tween_property(panel, "modulate:a", 1.0, 0.18)
	_modal_tween.tween_property(panel, "position:y", rect.position.y, 0.2).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	return panel


func _dialog_heading(panel: Control, eyebrow: String, heading: String) -> void:
	_label(panel, eyebrow, Rect2(29, 37, panel.size.x - 58, 24), 12, MUTED_INK, BOLD, HORIZONTAL_ALIGNMENT_CENTER)
	_label(panel, heading, Rect2(24, 67, panel.size.x - 48, 47), 32, INK, DISPLAY, HORIZONTAL_ALIGNMENT_CENTER)


func _control(parent: Node, node_name: String, rect: Rect2) -> Control:
	var control := Control.new()
	control.name = node_name
	control.position = rect.position
	control.size = rect.size
	control.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(control)
	return control


func _panel(parent: Node, rect: Rect2, skin: String, margin: float = 18.0) -> Panel:
	var panel := Panel.new()
	panel.position = rect.position
	panel.size = rect.size
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_theme_stylebox_override("panel", _surface(skin, false, margin))
	parent.add_child(panel)
	_bind_press_art(parent, panel)
	return panel


func _surface(skin: String, pressed: bool = false, margin: float = 18.0) -> StyleBoxTexture:
	var style := StyleBoxTexture.new()
	style.texture = load("res://assets/ui/surface_%s.svg" % skin)
	for side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
		style.set_texture_margin(side, margin)
	style.content_margin_left = 14
	style.content_margin_right = 14
	style.content_margin_top = 11 if pressed else 8
	style.content_margin_bottom = 9 if pressed else 12
	return style


func _focus_box() -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0, 0, 0, 0)
	style.border_color = Color("a5ceaf")
	style.set_border_width_all(2)
	style.set_corner_radius_all(16)
	style.set_expand_margin_all(2)
	return style


func _apply_button_skin(button: Button, skin: String) -> void:
	for style_name in ["normal", "hover", "pressed", "disabled"]:
		var asset: String = skin if style_name == "normal" else skin + "_" + style_name
		if style_name == "disabled":
			asset = "disabled"
		button.add_theme_stylebox_override(style_name, _surface(asset, style_name == "pressed"))
	button.add_theme_stylebox_override("focus", _focus_box())


func _bind_press_art(parent: Node, artwork: Control) -> void:
	if not (parent is Button):
		return
	var button := parent as Button
	var origin := artwork.position
	button.button_down.connect(func(): artwork.position = origin + Vector2(0, 3))
	button.button_up.connect(func(): artwork.position = origin)


func _label(parent: Node, text: String, rect: Rect2, font_size: int, color: Color, font: Font = BODY, align: HorizontalAlignment = HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var label := Label.new()
	label.text = text
	label.position = rect.position
	label.size = rect.size
	label.horizontal_alignment = align
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_override("font", font)
	label.add_theme_font_size_override("font_size", font_size)
	label.add_theme_color_override("font_color", color)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(label)
	_bind_press_art(parent, label)
	return label


func _texture(parent: Node, asset_name: String, rect: Rect2) -> TextureRect:
	var texture := TextureRect.new()
	texture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	texture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	texture.texture = load("res://assets/ui/%s.svg" % asset_name)
	texture.position = rect.position
	texture.size = rect.size
	texture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(texture)
	_bind_press_art(parent, texture)
	return texture


func _button(parent: Node, text: String, rect: Rect2, action: String, primary: bool, skin: String = "secondary") -> Button:
	var button := Button.new()
	button.name = "Action_" + action
	button.text = text
	button.position = rect.position
	button.size = rect.size
	button.add_theme_font_override("font", BOLD)
	button.add_theme_font_size_override("font_size", 22 if primary else 15)
	button.add_theme_color_override("font_color", PAPER if primary else INK)
	button.add_theme_color_override("font_hover_color", PAPER if primary else INK)
	button.add_theme_color_override("font_pressed_color", PAPER if primary else INK)
	button.add_theme_color_override("font_disabled_color", MUTED_INK)
	button.add_theme_color_override("font_outline_color", INK)
	button.add_theme_constant_override("outline_size", 1 if primary else 0)
	_apply_button_skin(button, "primary" if primary else skin)
	parent.add_child(button)
	button.pressed.connect(func(): action_requested.emit(action))
	return button


func _icon_button(parent: Node, asset: String, rect: Rect2, action: String, hint: String) -> Button:
	var button := _button(parent, "", rect, action, false, "icon")
	button.tooltip_text = hint
	_texture(button, asset, Rect2(10, 10, rect.size.x - 20, rect.size.y - 20))
	return button
