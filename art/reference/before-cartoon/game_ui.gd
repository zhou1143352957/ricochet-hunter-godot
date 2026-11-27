class_name GameUI
extends CanvasLayer

signal action_requested(action: String)
signal level_selected(index: int)
signal element_selected(element: String)
signal field_input(event: InputEvent, point: Vector2)

const BODY = preload("res://assets/fonts/NotoSansSC-Regular.ttf")
const BOLD = preload("res://assets/fonts/NotoSansSC-Semibold.ttf")
const DISPLAY = preload("res://assets/fonts/NotoSerifSC-Semibold.ttf")
const SOUND_ICON = preload("res://assets/ui/sound.svg")
const MUTE_ICON = preload("res://assets/ui/mute.svg")
const INK = Color("244b3e")
const PAPER = Color("f5ecd5")
const GOLD = Color("d0ae68")
const MUTED_INK = Color("728074")
const CORAL = Color("c96d50")
const ELEMENTS = {
	"fire": {"title": "火焰", "note": "灼烧 · 溅射", "color": Color("c47550")},
	"ice": {"title": "冰冻", "note": "控制 · 融爆", "color": Color("6ba2a9")},
	"storm": {"title": "雷电", "note": "连锁 · 碎冰", "color": Color("b99b54")},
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
var _chapter: Button
var _metrics: Label
var _hint: Label
var _aim_hint: Label
var _element_buttons: Dictionary = {}
var _element_presentation: String = ""
var _last_muted: bool = false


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
	_panel(_hud, Rect2(17, 20, 170, 48), Color("24483b"), GOLD, 17)
	_label(_hud, "生命", Rect2(30, 25, 37, 37), 12, Color("e7dabc"), BOLD)
	for index in range(3):
		_hearts.append(_texture(_hud, "heart", Rect2(73 + index * 33, 30, 25, 25)))
	_sound_button = _icon_button(_hud, "sound", Rect2(357, 20, 48, 48), "mute", "关闭声音")
	_sound_icon = _sound_button.get_child(0) as TextureRect
	_pause_button = _icon_button(_hud, "pause", Rect2(415, 20, 48, 48), "pause", "暂停挑战")
	_chapter = _button(_hud, "", Rect2(21, 90, 266, 38), "levels", false)
	_chapter.name = "Chapter"
	_chapter.alignment = HORIZONTAL_ALIGNMENT_LEFT
	_chapter.add_theme_font_size_override("font_size", 17)
	_chapter.add_theme_color_override("font_color", PAPER)
	_chapter.add_theme_color_override("font_hover_color", Color("fff4cb"))
	_chapter.add_theme_color_override("font_outline_color", Color("102d25"))
	_chapter.add_theme_constant_override("outline_size", 4)
	for style_name in ["normal", "hover", "pressed", "disabled"]:
		_chapter.add_theme_stylebox_override(style_name, StyleBoxEmpty.new())
	_metrics = _label(_hud, "", Rect2(266, 96, 193, 27), 12, Color("f0dec0"), BOLD, HORIZONTAL_ALIGNMENT_RIGHT)
	_metrics.add_theme_color_override("font_outline_color", Color("163b30"))
	_metrics.add_theme_constant_override("outline_size", 3)
	_hint = _label(_hud, "", Rect2(25, 128, 430, 20), 11, Color("ded5b6"))
	_hint.add_theme_color_override("font_outline_color", Color("163b30"))
	_hint.add_theme_constant_override("outline_size", 3)
	_aim_hint = _label(_hud, "", Rect2(28, 658, 148, 35), 11, Color("e9e0c8"))
	_aim_hint.add_theme_color_override("font_outline_color", Color("163b30"))
	_aim_hint.add_theme_constant_override("outline_size", 3)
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
		button.add_theme_font_size_override("font_size", 15)
		button.add_theme_color_override("font_color", INK)
		button.add_theme_color_override("font_hover_color", INK)
		button.add_theme_color_override("font_pressed_color", INK)
		button.add_theme_color_override("font_disabled_color", Color("798675"))
		_hud.add_child(button)
		_texture(button, element, Rect2(6, 6, 46, 46))
		_label(button, data.note, Rect2(56, 33, 82, 15), 10, MUTED_INK)
		button.pressed.connect(_select_element.bind(element, button))
		_element_buttons[element] = button


func _build_home() -> void:
	_home = _control(root_control, "Home", Rect2(0, 0, 480, 800))
	var title := _label(_home, "弹射猎人", Rect2(42, 77, 396, 56), 43, Color("f9edc7"), DISPLAY, HORIZONTAL_ALIGNMENT_CENTER)
	title.add_theme_color_override("font_outline_color", Color("153b2d"))
	title.add_theme_constant_override("outline_size", 6)
	title.add_theme_color_override("font_shadow_color", Color(0.04, 0.14, 0.1, 0.9))
	title.add_theme_constant_override("shadow_offset_y", 4)
	_texture(_home, "flourish", Rect2(100, 137, 280, 15))
	var subtitle := _label(_home, "回 响 遗 迹", Rect2(125, 152, 230, 25), 14, Color("efd9a4"), BOLD, HORIZONTAL_ALIGNMENT_CENTER)
	subtitle.add_theme_color_override("font_outline_color", Color("183c2f"))
	subtitle.add_theme_constant_override("outline_size", 3)
	_button(_home, "开始挑战", Rect2(91, 539, 298, 59), "start", true)
	var instruction := _label(_home, "按住瞄准，松手发射", Rect2(110, 608, 260, 25), 14, Color("f1e5c8"), BODY, HORIZONTAL_ALIGNMENT_CENTER)
	instruction.add_theme_color_override("font_outline_color", Color("183c2f"))
	instruction.add_theme_constant_override("outline_size", 3)
	var levels_button := _button(_home, "选择关卡", Rect2(148, 633, 184, 48), "levels", false)
	levels_button.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	levels_button.add_theme_color_override("font_color", Color("f3e0b1"))
	levels_button.add_theme_color_override("font_outline_color", Color("183c2f"))
	levels_button.add_theme_constant_override("outline_size", 3)


func _mode(value: String) -> void:
	current_mode = value
	_home.visible = value == "home"
	_field.visible = value == "playing"
	_modal.visible = value not in ["home", "playing"]
	_chapter.visible = value == "playing"
	_metrics.visible = value == "playing"
	_hint.visible = value == "playing"
	_aim_hint.visible = value == "playing"
	_pause_button.disabled = value != "playing"
	if value == "playing":
		_release_ui_focus()


func show_home(level: Dictionary) -> void:
	_mode("home")
	_chapter.text = "%02d · %s" % [int(level.id), str(level.name)]
	_home.get_node("Action_start").grab_focus()


func show_playing() -> void:
	_mode("playing")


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


func show_pause(level: Dictionary) -> void:
	_mode("paused")
	var panel := _dialog(Rect2(35, 206, 410, 417))
	_dialog_heading(panel, "%02d · %s" % [int(level.id), str(level.name)], "休息一下")
	_texture(panel, "emblem", Rect2(159, 112, 92, 92))
	_label(panel, "弹丸、敌人和蓄力都已暂停。", Rect2(34, 204, 342, 33), 14, MUTED_INK, BODY, HORIZONTAL_ALIGNMENT_CENTER)
	var resume_button := _button(panel, "继续挑战", Rect2(34, 250, 342, 56), "resume", true)
	_button(panel, "重新开始", Rect2(34, 320, 166, 48), "retry", false)
	_button(panel, "返回首页", Rect2(210, 320, 166, 48), "home", false)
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
		var box := _box(Color("e6eddb"), Color("b5c49c"), 12)
		box.content_margin_bottom = 22
		continue_button.add_theme_stylebox_override("normal", box)
		_label(continue_button, "每局一次 · 敌人后退 · 通关最多 1 星", Rect2(14, 38, 314, 16), 10, MUTED_INK, BODY, HORIZONTAL_ALIGNMENT_CENTER)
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
		star.modulate = Color.WHITE if index < stars else Color(0.52, 0.57, 0.48, 0.4)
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
		row.add_theme_stylebox_override("normal", _box(Color("e1e8d4") if index == selected else Color("efe5ce"), GOLD if index == selected else Color("d8cbb0"), 12))
		row.add_theme_stylebox_override("hover", _box(Color("e1e8d4"), GOLD, 12))
		row.add_theme_stylebox_override("pressed", _box(Color("d4e0c7"), GOLD, 12))
		row.add_theme_stylebox_override("focus", _focus_box())
		panel.add_child(row)
		_label(row, "%02d" % int(level.id), Rect2(18, 14, 59, 52), 31, Color("a38d57"), DISPLAY, HORIZONTAL_ALIGNMENT_CENTER)
		_label(row, str(level.name), Rect2(92, 15, 272, 30), 20, INK, BOLD)
		var record: Dictionary = records.get(str(int(level.id)), {})
		var description: String = "最好 %d 发完成" % int(record.shots) if not record.is_empty() else str(level.description)
		_label(row, description, Rect2(94, 52, 270, 39), 12, MUTED_INK)
		for star_index in range(3):
			var star := _texture(row, "star", Rect2(19 + star_index * 20, 76, 19, 19))
			star.modulate = Color.WHITE if star_index < int(record.get("stars", 0)) else Color(0.58, 0.62, 0.48, 0.35)
		row.pressed.connect(_choose_level.bind(index))
	var start_button := _button(panel, "开始第 %d 关" % (selected + 1), Rect2(46, 555, 340, 56), "start", true)
	start_button.grab_focus()


func _choose_level(index: int) -> void:
	level_selected.emit(index)


func _select_element(element: String, button: Button) -> void:
	button.release_focus()
	element_selected.emit(element)


func update_state(level: Dictionary, state: Dictionary, muted: bool) -> void:
	for index in range(_hearts.size()):
		_hearts[index].modulate = Color.WHITE if index < int(state.hp) else Color(0.5, 0.6, 0.5, 0.3)
	if muted != _last_muted:
		_sound_icon.texture = MUTE_ICON if muted else SOUND_ICON
		_last_muted = muted
	_sound_button.tooltip_text = "开启声音" if muted else "关闭声音"
	_chapter.text = "%02d · %s" % [int(level.id), str(level.name)]
	var remaining := 0
	for enemy in state.enemies:
		if int(enemy.hp) > 0 and str(enemy.kind) != "barrel":
			remaining += 1
	_metrics.text = "%d 发 · 剩 %d 怪" % [int(state.shots), remaining]
	if int(state.combo) > 1:
		_metrics.text += " · %d 连击" % int(state.combo)
	_hint.text = str(level.hint)
	var status := str(state.status)
	if current_mode == "playing":
		_pause_button.disabled = status in ["complete", "failed"]
	if status == "complete":
		_aim_hint.text = "清场成功"
	elif status == "failed":
		_aim_hint.text = "再来一发"
	else:
		_aim_hint.text = "反弹中 · 等待弹丸返回" if status == "shooting" else ("按住瞄准 · 松手发射" if int(state.shots) == 0 else "下一发 · 继续连锁")
	var enabled: bool = current_mode == "home" or (current_mode == "playing" and str(state.status) == "aiming")
	var presentation := str(state.element) + str(enabled)
	if presentation == _element_presentation:
		return
	_element_presentation = presentation
	for element in _element_buttons:
		var button: Button = _element_buttons[element]
		var selected: bool = str(state.element) == element
		var data: Dictionary = ELEMENTS[element]
		var normal := _box(Color("f4ecd6") if selected else Color("e3e1cd"), data.color if selected else Color("aeb9a2"), 13)
		normal.content_margin_left = 56
		normal.content_margin_right = 8
		normal.content_margin_bottom = 20
		button.add_theme_stylebox_override("normal", normal)
		var hover := normal.duplicate() as StyleBoxFlat
		hover.bg_color = Color("faf2dc")
		button.add_theme_stylebox_override("hover", hover)
		var pressed := normal.duplicate() as StyleBoxFlat
		pressed.bg_color = Color("dce4cf")
		button.add_theme_stylebox_override("pressed", pressed)
		var disabled := normal.duplicate() as StyleBoxFlat
		disabled.bg_color.a = 0.7
		button.add_theme_stylebox_override("disabled", disabled)
		button.add_theme_stylebox_override("focus", _focus_box())
		button.disabled = not enabled
		button.modulate = Color.WHITE if selected or not button.disabled else Color(0.9, 0.94, 0.87, 0.8)


func _dialog(rect: Rect2) -> Control:
	if _modal_tween != null and _modal_tween.is_running():
		_modal_tween.kill()
	for child in _modal.get_children():
		_modal.remove_child(child)
		child.queue_free()
	var dim := ColorRect.new()
	dim.size = Vector2(480, 800)
	dim.color = Color(0.025, 0.075, 0.055, 0.63)
	_modal.add_child(dim)
	var panel := _panel(_modal, rect, PAPER, GOLD, 18)
	panel.name = "DialogPanel"
	_texture(panel, "flourish", Rect2(20, 8, rect.size.x - 40, 22))
	_texture(panel, "flourish", Rect2(20, rect.size.y - 30, rect.size.x - 40, 22))
	panel.modulate.a = 0.0
	panel.position.y += 10
	_modal_tween = create_tween().set_parallel(true)
	_modal_tween.tween_property(panel, "modulate:a", 1.0, 0.18)
	_modal_tween.tween_property(panel, "position:y", rect.position.y, 0.2).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	return panel


func _dialog_heading(panel: Control, eyebrow: String, heading: String) -> void:
	_label(panel, eyebrow, Rect2(29, 37, panel.size.x - 58, 24), 12, Color("9a7a4e"), BOLD, HORIZONTAL_ALIGNMENT_CENTER)
	_label(panel, heading, Rect2(24, 67, panel.size.x - 48, 47), 32, INK, DISPLAY, HORIZONTAL_ALIGNMENT_CENTER)


func _control(parent: Node, node_name: String, rect: Rect2) -> Control:
	var control := Control.new()
	control.name = node_name
	control.position = rect.position
	control.size = rect.size
	control.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(control)
	return control


func _panel(parent: Node, rect: Rect2, color: Color, border: Color, radius: int) -> Panel:
	var panel := Panel.new()
	panel.position = rect.position
	panel.size = rect.size
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_theme_stylebox_override("panel", _box(color, border, radius))
	parent.add_child(panel)
	return panel


func _box(color: Color, border: Color, radius: int) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = color
	style.border_color = border
	style.set_border_width_all(1)
	style.set_corner_radius_all(radius)
	style.content_margin_left = 14
	style.content_margin_right = 14
	style.content_margin_top = 6
	style.content_margin_bottom = 6
	style.shadow_color = Color(0.02, 0.08, 0.055, 0.2)
	style.shadow_size = 4
	style.shadow_offset = Vector2(0, 3)
	return style


func _focus_box() -> StyleBoxFlat:
	var style := _box(Color(0, 0, 0, 0), Color("f1d28c"), 12)
	style.set_border_width_all(2)
	style.shadow_size = 0
	return style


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
	return texture


func _button(parent: Node, text: String, rect: Rect2, action: String, primary: bool) -> Button:
	var button := Button.new()
	button.name = "Action_" + action
	button.text = text
	button.position = rect.position
	button.size = rect.size
	button.add_theme_font_override("font", BOLD)
	button.add_theme_font_size_override("font_size", 20 if primary else 14)
	button.add_theme_color_override("font_color", Color("fff1d1") if primary else INK)
	button.add_theme_color_override("font_hover_color", Color("fff8e2") if primary else INK)
	button.add_theme_color_override("font_pressed_color", Color("fff1d1") if primary else INK)
	button.add_theme_color_override("font_disabled_color", MUTED_INK)
	var base := CORAL if primary else Color("e9e4cf")
	button.add_theme_stylebox_override("normal", _box(base, GOLD if primary else Color("d4c8a8"), 12))
	button.add_theme_stylebox_override("hover", _box(base.lightened(0.08), Color("eed4a0"), 12))
	button.add_theme_stylebox_override("pressed", _box(base.darkened(0.06), GOLD, 12))
	button.add_theme_stylebox_override("disabled", _box(Color("d3d5c5"), Color("b6bda6"), 12))
	button.add_theme_stylebox_override("focus", _focus_box())
	parent.add_child(button)
	button.pressed.connect(func(): action_requested.emit(action))
	return button


func _icon_button(parent: Node, asset: String, rect: Rect2, action: String, hint: String) -> Button:
	var button := _button(parent, "", rect, action, false)
	button.tooltip_text = hint
	for style_name in ["normal", "hover", "pressed", "disabled"]:
		button.add_theme_stylebox_override(style_name, _box(Color("24483b"), GOLD, 17))
	_texture(button, asset, Rect2(10, 10, rect.size.x - 20, rect.size.y - 20))
	return button
