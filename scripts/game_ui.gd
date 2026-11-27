class_name GameUI
extends CanvasLayer

signal action_requested(action: String)
signal card_selected(source: String, index: int)
signal card_dropped(source: String, index: int, point: Vector2)
signal card_stashed(reel_index: int)
signal card_sold(source: String, index: int)
signal field_input(event: InputEvent, point: Vector2)

const Tuning = preload("res://scripts/combat_tuning.gd")
const BODY = preload("res://assets/fonts/NotoSansSC-Regular.ttf")
const BOLD = preload("res://assets/fonts/NotoSansSC-Semibold.ttf")
const DISPLAY = preload("res://assets/fonts/NotoSerifSC-Semibold.ttf")
const HAND_RECT := Rect2(592, 706, 150, 177)
const HAND_GAP := 12.0
const MACHINE_BOX := Rect2(16, 550, 550, 348)
const MESSAGE_DURATION := 2.8

class CardSlot extends Button:
	var source: String
	var index: int
	var card: Dictionary = {}
	var portrait: TextureRect
	var frame: TextureRect
	var caption: Label
	var selection_ring: Panel
	var art_texture: Texture2D
	var frame_texture: Texture2D

	func _get_drag_data(_at_position: Vector2) -> Variant:
		if disabled or card.is_empty():
			return null
		var preview := Control.new()
		preview.size = Vector2(126, 150)
		preview.modulate.a = 0.86
		var preview_frame := TextureRect.new()
		preview_frame.texture = frame_texture
		preview_frame.position = -preview.size * 0.5
		preview_frame.size = preview.size
		preview_frame.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		preview_frame.stretch_mode = TextureRect.STRETCH_SCALE
		preview.add_child(preview_frame)
		var preview_art := TextureRect.new()
		preview_art.texture = art_texture
		preview_art.position = preview_frame.position + Vector2(10, 10)
		preview_art.size = Vector2(106, 128)
		preview_art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		preview_art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		preview.add_child(preview_art)
		set_drag_preview(preview)
		return {"source": source, "index": index}

class BattleFieldControl extends Control:
	signal drop_requested(source: String, index: int, point: Vector2)
	var can_drop := false

	func _can_drop_data(_at_position: Vector2, data: Variant) -> bool:
		return can_drop and data is Dictionary and data.has("source") and data.has("index")

	func _drop_data(at_position: Vector2, data: Variant) -> void:
		drop_requested.emit(data.source, data.index, at_position + position)

var root_control: Control
var current_mode := "ready"
var _art: Dictionary
var _palette: Dictionary
var _portraits: Dictionary = {}
var _frame_texture: Texture2D
var _field: BattleFieldControl
var _reels: Array[CardSlot] = []
var _hand: Array[CardSlot] = []
var _stash: Array[Button] = []
var _pull: Button
var _pause: Button
var _mute: Button
var _camp_label: Label
var _camp_bar: ProgressBar
var _wave_label: Label
var _wave_pips: Array[Label] = []
var _chips_label: Label
var _kills_label: Label
var _draw_label: Label
var _selection_label: Label
var _modal: Control
var _modal_title: Label
var _modal_detail: Label
var _start: Button
var _resume: Button
var _restart: Button
var _message: Label
var _message_time := 0.0


func _ready() -> void:
	layer = 20
	_art = JSON.parse_string(FileAccess.get_file_as_string("res://assets/nightmarket/art.json"))
	for color_name: String in _art.palette:
		_palette[color_name] = Color(_art.palette[color_name])
	_frame_texture = load(_art.card_frame.path) as Texture2D
	for kind: String in _art.portraits:
		_portraits[kind] = load(_art.portraits[kind]) as Texture2D
	root_control = _control(self, "Interface", Rect2(Vector2.ZERO, Tuning.CANVAS_SIZE))
	var theme := Theme.new()
	theme.default_font = BODY
	theme.default_font_size = 17
	var tooltip_box := _box(_palette.ink, _palette.gold, 1, 5)
	tooltip_box.set_content_margin_all(12)
	theme.set_stylebox("panel", "TooltipPanel", tooltip_box)
	theme.set_font("font", "TooltipLabel", BODY)
	theme.set_font_size("font_size", "TooltipLabel", 16)
	theme.set_color("font_color", "TooltipLabel", _palette.paper)
	root_control.theme = theme
	_build_field()
	_build_hud()
	_build_hand()
	_build_machine()
	_build_modal()
	_message = _label(root_control, "", Rect2(506, 620, 594, 36), 18, _palette.paper, BOLD, HORIZONTAL_ALIGNMENT_CENTER)
	_message.name = "ActionMessage"
	_message.add_theme_color_override("font_shadow_color", _palette.ink)
	_message.add_theme_constant_override("shadow_offset_y", 2)
	_message.hide()


func _process(delta: float) -> void:
	if _message_time <= 0.0:
		return
	_message_time = maxf(0.0, _message_time - delta)
	_message.modulate.a = minf(1.0, _message_time / 0.35)
	_message.visible = _message_time > 0.0


func _build_field() -> void:
	_field = BattleFieldControl.new()
	_field.name = "BattleField"
	_field.position = Tuning.FIELD.position
	_field.size = Tuning.FIELD.size
	_field.focus_mode = Control.FOCUS_NONE
	_field.mouse_filter = Control.MOUSE_FILTER_STOP
	root_control.add_child(_field)
	_field.gui_input.connect(_on_field_input)
	_field.drop_requested.connect(func(source: String, index: int, point: Vector2) -> void:
		card_dropped.emit(source, index, point)
	)


func _on_field_input(event: InputEvent) -> void:
	if current_mode != "playing" or get_viewport().gui_is_dragging():
		return
	if event is InputEventMouseButton or event is InputEventMouseMotion or event is InputEventScreenTouch or event is InputEventScreenDrag:
		field_input.emit(event, event.position + _field.position)
		_field.accept_event()


func _build_hud() -> void:
	var camp := _panel(root_control, "CampLedger", Rect2(28, 22, 338, 56), _palette.ink, _palette.gold)
	_camp_label = _label(camp, "营地", Rect2(17, 6, 106, 42), 23, _palette.paper, DISPLAY)
	_camp_bar = ProgressBar.new()
	_camp_bar.name = "CampHealth"
	_camp_bar.position = Vector2(124, 21)
	_camp_bar.size = Vector2(190, 14)
	_camp_bar.show_percentage = false
	_camp_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_camp_bar.add_theme_stylebox_override("background", _box(Color("392c26"), Color("806344"), 1, 5))
	_camp_bar.add_theme_stylebox_override("fill", _box(_palette.jade, Color.TRANSPARENT, 0, 4))
	camp.add_child(_camp_bar)
	var wave := _panel(root_control, "WaveLedger", Rect2(659, 22, 276, 56), _palette.ink, _palette.gold)
	_wave_label = _label(wave, "第 1 波", Rect2(14, 4, 114, 46), 25, _palette.paper, DISPLAY)
	for index in range(Tuning.MAX_WAVES):
		var pip := _label(wave, "●", Rect2(132 + index * 21, 15, 20, 28), 13, _palette.gold, BOLD, HORIZONTAL_ALIGNMENT_CENTER)
		_wave_pips.append(pip)
	_kills_label = _label(root_control, "", Rect2(1080, 26, 252, 38), 19, _palette.paper, BOLD, HORIZONTAL_ALIGNMENT_RIGHT)
	_kills_label.add_theme_color_override("font_shadow_color", _palette.ink)
	_kills_label.add_theme_constant_override("shadow_offset_y", 2)
	_mute = _button(root_control, "声音开", Rect2(1354, 22, 102, 48), "mute")
	_pause = _button(root_control, "暂停", Rect2(1470, 22, 102, 48), "pause")


func _build_hand() -> void:
	_panel(root_control, "HandTray", Rect2(577, 697, 999, 200), _palette.ink.darkened(0.07), _palette.gold)
	_selection_label = _label(root_control, "选牌后点击战场，或直接拖入", Rect2(591, 666, 640, 29), 17, _palette.paper, BODY)
	_selection_label.add_theme_color_override("font_shadow_color", _palette.ink)
	_selection_label.add_theme_constant_override("shadow_offset_y", 2)
	for index in range(6):
		var rect := HAND_RECT
		rect.position.x += index * (HAND_RECT.size.x + HAND_GAP)
		var slot := _card_slot(root_control, "hand", index, rect, 18)
		_hand.append(slot)
		var key_label := _label(slot, str(index + 1), Rect2(9, 7, 22, 25), 14, _palette.ink, BOLD, HORIZONTAL_ALIGNMENT_CENTER)
		key_label.name = "Shortcut"


func _build_machine() -> void:
	var spec: Dictionary = _art.machine
	var source_size := Vector2(spec.size[0], spec.size[1])
	var scale_value := minf(MACHINE_BOX.size.x / source_size.x, MACHINE_BOX.size.y / source_size.y)
	var machine_size := source_size * scale_value
	var machine_position := Vector2(MACHINE_BOX.position.x, MACHINE_BOX.end.y - machine_size.y)
	var holder := _control(root_control, "SlotMachine", Rect2(machine_position, machine_size))
	holder.mouse_filter = Control.MOUSE_FILTER_STOP
	for index in range(3):
		var source_rect: Array = spec.reels[index]
		var rect := Rect2(Vector2(source_rect[0], source_rect[1]) * scale_value, Vector2(source_rect[2], source_rect[3]) * scale_value)
		var slot := _card_slot(holder, "reel", index, rect, 13)
		_reels.append(slot)
	var frame := _texture(holder, load(spec.path) as Texture2D, Rect2(Vector2.ZERO, machine_size))
	frame.name = "CarvedBronzeAndLacquer"
	for index in range(3):
		var slot := _reels[index]
		var stash_button := _button(holder, "收牌", Rect2(slot.position + Vector2(4, slot.size.y + 3), Vector2(slot.size.x - 8, 27)), "")
		stash_button.name = "Stash_reel_%d" % index
		stash_button.tooltip_text = "收进手牌"
		stash_button.add_theme_font_size_override("font_size", 12)
		stash_button.pressed.connect(func() -> void: card_stashed.emit(index))
		_stash.append(stash_button)
	var lever: Array = spec.lever
	_pull = _button(holder, "", Rect2(Vector2(lever[0], lever[1]) * scale_value, Vector2(lever[2], lever[3]) * scale_value), "pull")
	_pull.tooltip_text = "拉杆 / 空格 · %d 筹码" % Tuning.PULL_COST
	for style_name in ["normal", "pressed", "disabled", "focus"]:
		_pull.add_theme_stylebox_override(style_name, StyleBoxEmpty.new())
	_pull.add_theme_stylebox_override("hover", _box(Color(0.9, 0.72, 0.33, 0.10), Color.TRANSPARENT, 0, 18))
	var ledger: Array = spec.ledger
	_chips_label = _label(holder, "", Rect2(Vector2(ledger[0], ledger[1]) * scale_value, Vector2(ledger[2], ledger[3]) * scale_value), 19, _palette.paper, DISPLAY, HORIZONTAL_ALIGNMENT_CENTER)
	_draw_label = _label(root_control, "", Rect2(1240, 666, 309, 29), 16, _palette.paper, BODY, HORIZONTAL_ALIGNMENT_RIGHT)
	_draw_label.add_theme_color_override("font_shadow_color", _palette.ink)
	_draw_label.add_theme_constant_override("shadow_offset_y", 2)


func _build_modal() -> void:
	_modal = _control(root_control, "RunMenu", Rect2(Vector2.ZERO, Tuning.CANVAS_SIZE))
	_modal.mouse_filter = Control.MOUSE_FILTER_STOP
	var shade := ColorRect.new()
	shade.size = Tuning.CANVAS_SIZE
	shade.color = Color(0.05, 0.04, 0.08, 0.60)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_modal.add_child(shade)
	var panel := _panel(_modal, "MenuPlaque", Rect2(506, 253, 588, 330), _palette.ink, _palette.gold)
	_modal_title = _label(panel, "百鬼夜市", Rect2(30, 27, 528, 66), 43, _palette.paper, DISPLAY, HORIZONTAL_ALIGNMENT_CENTER)
	_modal_detail = _label(panel, "", Rect2(36, 106, 516, 70), 20, _palette.paper.darkened(0.15), BODY, HORIZONTAL_ALIGNMENT_CENTER)
	_start = _button(panel, "开场迎敌", Rect2(171, 219, 246, 57), "start", true)
	_resume = _button(panel, "继续迎敌", Rect2(171, 184, 246, 57), "resume", true)
	_restart = _button(panel, "重新开场", Rect2(171, 254, 246, 46), "restart")
	var controls := _label(panel, "空格拉杆   ·   1–6 选牌   ·   右键出售   ·   Esc 暂停", Rect2(26, 300, 536, 23), 12, _palette.paper.darkened(0.30), BODY, HORIZONTAL_ALIGNMENT_CENTER)
	controls.name = "MenuControls"


func present(state: Dictionary, selection: Dictionary) -> void:
	current_mode = state.status
	_field.can_drop = current_mode == "playing"
	_pause.disabled = current_mode != "playing"
	_camp_label.text = "营地 %d" % ceili(state.camp_hp)
	_camp_bar.max_value = state.camp_max_hp
	_camp_bar.value = state.camp_hp
	_wave_label.text = "第 %d 波" % maxi(1, state.wave)
	for index in range(_wave_pips.size()):
		_wave_pips[index].modulate.a = 1.0 if index < state.wave else 0.30
	_kills_label.text = "击退 %d" % state.kills
	_chips_label.text = "◉  筹码 %d" % state.chips
	var reel_sale := 0
	for card: Dictionary in state.reels:
		if not card.is_empty():
			reel_sale += Tuning.SALE_VALUE
	_pull.disabled = current_mode != "playing" or state.drawing or state.chips + reel_sale < Tuning.PULL_COST
	_draw_label.text = "开奖中…" if state.drawing else "空格拉杆 · %d 筹码" % Tuning.PULL_COST
	_pull.tooltip_text = "拉杆 / 空格 · %d 筹码" % Tuning.PULL_COST
	if reel_sale > 0:
		_draw_label.text = "拉杆 · 余牌售回 %d 筹码" % reel_sale
		_pull.tooltip_text += "\n未使用的转轴卡将出售，返还 %d 筹码" % reel_sale
	var kinds: Array = Tuning.CARDS.keys()
	for index in range(_reels.size()):
		_present_card(_reels[index], state.reels[index], selection, state.status == "playing" and not state.drawing)
		_stash[index].disabled = current_mode != "playing" or state.drawing or state.reels[index].is_empty()
		if state.drawing:
			var spin_index := int(sqrt(state.draw_progress) * 54.0 + index * 7) % kinds.size()
			_reels[index].portrait.texture = _portraits[kinds[spin_index]]
			_reels[index].portrait.position.y = 7.0 + sin(state.draw_progress * 78.0 + index) * 7.0
			_reels[index].portrait.show()
			_reels[index].caption.text = ""
	for index in range(_hand.size()):
		_present_card(_hand[index], state.hand[index], selection, state.status == "playing")
	_present_selection(state, selection)
	_present_menu(state)


func _present_card(slot: CardSlot, card: Dictionary, selection: Dictionary, playable: bool) -> void:
	var changed := slot.card != card
	slot.card = card
	slot.disabled = not playable or card.is_empty()
	slot.portrait.position.y = 7.0
	slot.portrait.visible = not card.is_empty()
	slot.caption.visible = not card.is_empty() and slot.source == "hand"
	if not card.is_empty():
		slot.art_texture = _portraits[card.kind]
		slot.portrait.texture = slot.art_texture
		slot.caption.text = Tuning.CARDS[card.kind].name
		slot.tooltip_text = "%s\n%s\n右键出售 · 返还 %d 筹码" % [Tuning.CARDS[card.kind].name, Tuning.CARDS[card.kind].description, Tuning.SALE_VALUE]
	elif changed:
		slot.tooltip_text = "空手牌" if slot.source == "hand" else "拉杆抽取打手与法术"
	var selected: bool = not selection.is_empty() and selection.source == slot.source and selection.index == slot.index
	slot.selection_ring.visible = selected
	slot.frame.modulate = Color.WHITE if not card.is_empty() else Color(0.65, 0.59, 0.51, 0.60)


func _present_selection(state: Dictionary, selection: Dictionary) -> void:
	if selection.is_empty():
		_selection_label.text = "选牌后点击战场，或直接拖入 · 打手会主动寻敌厮杀"
		return
	var cards: Array = state.reels if selection.source == "reel" else state.hand
	var card: Dictionary = cards[selection.index]
	if card.is_empty():
		_selection_label.text = "选牌后点击战场，或直接拖入"
		return
	var definition: Dictionary = Tuning.CARDS[card.kind]
	_selection_label.text = "%s · %s" % [definition.name, definition.description]


func _present_menu(state: Dictionary) -> void:
	_modal.visible = state.status != "playing"
	_start.visible = state.status == "ready"
	_resume.visible = state.status == "paused"
	_restart.visible = state.status in ["paused", "won", "lost"]
	match state.status:
		"ready":
			_modal_title.text = "百鬼夜市"
			_modal_detail.text = "拉杆抽取打手与法术\n自由混战，守住营地"
		"paused":
			_modal_title.text = "夜市暂歇"
			_modal_detail.text = "第 %d 波 · 击退 %d\n牌与筹码都会保留" % [state.wave, state.kills]
		"won":
			_modal_title.text = "守住夜市"
			_modal_detail.text = "击退 %d · 剩余营地 %d\n%d 波百鬼已尽退" % [state.kills, ceili(state.camp_hp), Tuning.MAX_WAVES]
		"lost":
			_modal_title.text = "营地失守"
			_modal_detail.text = "坚持至第 %d 波 · 击退 %d\n换一套打手与法术，再战一场" % [state.wave, state.kills]


func show_message(message: String) -> void:
	_message.text = message
	_message_time = MESSAGE_DURATION
	_message.modulate.a = 1.0
	_message.show()


func _card_slot(parent: Control, source: String, index: int, rect: Rect2, font_size: int) -> CardSlot:
	var slot := CardSlot.new()
	slot.name = "Card_%s_%d" % [source, index]
	slot.source = source
	slot.index = index
	slot.position = rect.position
	slot.size = rect.size
	slot.focus_mode = Control.FOCUS_NONE
	slot.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	slot.clip_contents = true
	slot.set_meta("source", source)
	slot.set_meta("index", index)
	for style_name in ["normal", "pressed", "disabled", "focus"]:
		slot.add_theme_stylebox_override(style_name, StyleBoxEmpty.new())
	slot.add_theme_stylebox_override("hover", _box(Color(0.90, 0.72, 0.34, 0.10), _palette.gold, 2, 5))
	parent.add_child(slot)
	slot.frame_texture = _frame_texture
	slot.frame = _texture(slot, _frame_texture, Rect2(Vector2.ZERO, rect.size))
	slot.portrait = _texture(slot, null, Rect2(7, 7, rect.size.x - 14, rect.size.y - 35))
	if source == "reel":
		slot.portrait.size.y = rect.size.y - 14
	slot.portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	slot.caption = _label(slot, "", Rect2(4, rect.size.y - 30, rect.size.x - 8, 25), font_size, _palette.ink, DISPLAY, HORIZONTAL_ALIGNMENT_CENTER)
	slot.selection_ring = _panel(slot, "SelectedCard", Rect2(Vector2.ZERO, rect.size), Color.TRANSPARENT, _palette.jade)
	slot.selection_ring.hide()
	slot.gui_input.connect(_on_card_input.bind(slot))
	return slot


func _on_card_input(event: InputEvent, slot: CardSlot) -> void:
	if slot.disabled:
		return
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_LEFT:
			card_selected.emit(slot.source, slot.index)
		elif event.button_index == MOUSE_BUTTON_RIGHT:
			card_sold.emit(slot.source, slot.index)
			slot.accept_event()
	elif event is InputEventScreenTouch and event.pressed:
		card_selected.emit(slot.source, slot.index)


func _request_action(action: String) -> void:
	action_requested.emit(action)


func set_muted(muted: bool) -> void:
	_mute.text = "声音关" if muted else "声音开"


func _control(parent: Node, node_name: String, rect: Rect2) -> Control:
	var control := Control.new()
	control.name = node_name
	control.position = rect.position
	control.size = rect.size
	control.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(control)
	return control


func _panel(parent: Node, node_name: String, rect: Rect2, fill: Color, border: Color) -> Panel:
	var panel := Panel.new()
	panel.name = node_name
	panel.position = rect.position
	panel.size = rect.size
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_theme_stylebox_override("panel", _box(fill, border, 2, 7))
	parent.add_child(panel)
	return panel


func _texture(parent: Control, texture: Texture2D, rect: Rect2) -> TextureRect:
	var control := TextureRect.new()
	control.texture = texture
	control.position = rect.position
	control.size = rect.size
	control.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	control.stretch_mode = TextureRect.STRETCH_SCALE
	control.mouse_filter = Control.MOUSE_FILTER_IGNORE
	control.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	parent.add_child(control)
	return control


func _label(parent: Control, text: String, rect: Rect2, font_size: int, color: Color, font: Font, alignment: HorizontalAlignment = HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var label := Label.new()
	label.text = text
	label.position = rect.position
	label.size = rect.size
	label.horizontal_alignment = alignment
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.add_theme_font_override("font", font)
	label.add_theme_font_size_override("font_size", font_size)
	label.add_theme_color_override("font_color", color)
	parent.add_child(label)
	return label


func _button(parent: Control, text: String, rect: Rect2, action: String, primary: bool = false) -> Button:
	var button := Button.new()
	button.name = "Action_" + action if not action.is_empty() else "Button"
	button.text = text
	button.position = rect.position
	button.size = rect.size
	button.focus_mode = Control.FOCUS_NONE
	button.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	button.add_theme_font_override("font", DISPLAY)
	button.add_theme_font_size_override("font_size", 22 if primary else 19)
	button.add_theme_color_override("font_color", _palette.paper)
	button.add_theme_color_override("font_hover_color", _palette.paper)
	button.add_theme_color_override("font_pressed_color", _palette.paper)
	button.add_theme_color_override("font_disabled_color", _palette.paper.darkened(0.45))
	var fill: Color = _palette.lacquer if primary else _palette.ink
	button.add_theme_stylebox_override("normal", _box(fill, _palette.gold, 2, 5))
	button.add_theme_stylebox_override("hover", _box(fill.lightened(0.15), _palette.gold.lightened(0.20), 2, 5))
	button.add_theme_stylebox_override("pressed", _box(fill.darkened(0.13), _palette.gold, 2, 5))
	button.add_theme_stylebox_override("disabled", _box(fill.darkened(0.15), _palette.gold.darkened(0.42), 1, 5))
	button.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	parent.add_child(button)
	if not action.is_empty():
		button.pressed.connect(_request_action.bind(action))
	return button


func _box(fill: Color, border: Color, border_size: int, radius: int) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = fill
	box.border_color = border
	box.set_border_width_all(border_size)
	box.set_corner_radius_all(radius)
	box.set_content_margin_all(0)
	return box
