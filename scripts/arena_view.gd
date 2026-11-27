class_name ArenaView
extends Node2D

const Tuning = preload("res://scripts/combat_tuning.gd")
const FONT = preload("res://assets/fonts/NotoSansSC-Semibold.ttf")
const PROJECTILE_HEIGHT := Vector2(0, -38)
const PROJECTILE_COLORS := {
	"bullet": Color("f7c76a"),
	"talisman": Color("9be5bf"),
	"bomb": Color("e46d39"),
	"hex": Color("ce99d5"),
}
const SPELL_COLORS := {
	"ice": Color("a4def2"),
	"lightning": Color("f8df90"),
	"blast": Color("f28b49"),
	"heal": Color("95e0b4"),
	"barrier": Color("d7ca86"),
	"repel": Color("b8ead4"),
}
const STATE_SHADER_CODE := """
shader_type canvas_item;
uniform float hit_flash = 0.0;
uniform float frozen = 0.0;
void fragment() {
	// COLOR already includes the texture and CanvasItem modulation.
	vec4 source = COLOR;
	source.rgb = mix(source.rgb, vec3(0.59, 0.83, 0.95), frozen * 0.57);
	source.rgb = mix(source.rgb, vec3(1.0, 0.89, 0.68), hit_flash);
	COLOR = source;
}
"""

var _art: Dictionary
var _rigs: Dictionary
var _palette: Dictionary
var _textures: Dictionary = {}
var _actors: Dictionary = {}
var _state: Dictionary = {}
var _selection: Dictionary = {}
var _pointer := Vector2.ZERO
var _stage: Node2D
var _actors_root: Node2D
var _ground: Node2D
var _overlay: Node2D
var _state_shader: Shader
var _effects: Array[Dictionary] = []
var _numbers: Array[Dictionary] = []
var _clock := 0.0
var _shake_time := 0.0


func setup() -> void:
	_art = JSON.parse_string(FileAccess.get_file_as_string("res://assets/nightmarket/art.json"))
	var rig_file: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/nightmarket/rigs.json"))
	_rigs = rig_file.actors
	for color_name: String in _art.palette:
		_palette[color_name] = Color(_art.palette[color_name])
	for kind: String in _art.actors:
		_textures[kind] = load(_art.actors[kind].path) as Texture2D
	_state_shader = Shader.new()
	_state_shader.code = STATE_SHADER_CODE
	_stage = Node2D.new()
	_stage.name = "NightmarketStage"
	add_child(_stage)
	var background := Sprite2D.new()
	background.name = "PaintedNightmarketPlaza"
	background.centered = false
	background.texture = load(_art.background.path) as Texture2D
	background.scale = Tuning.CANVAS_SIZE / background.texture.get_size()
	background.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	background.z_index = -20
	_stage.add_child(background)
	_ground = Node2D.new()
	_ground.name = "ContactShadows"
	_ground.z_index = -2
	_stage.add_child(_ground)
	_ground.draw.connect(_draw_ground)
	_actors_root = Node2D.new()
	_actors_root.name = "OpenBattleActors"
	_actors_root.y_sort_enabled = true
	_stage.add_child(_actors_root)
	_overlay = Node2D.new()
	_overlay.name = "BattleEffectsAndTarget"
	_overlay.z_index = 4
	_stage.add_child(_overlay)
	_overlay.draw.connect(_draw_overlay)


func present(state: Dictionary, selection: Dictionary, pointer: Vector2) -> void:
	_state = state
	_selection = selection
	_pointer = pointer
	var live_ids: Dictionary = {}
	for actor: Dictionary in state.actors:
		live_ids[actor.id] = true
		if not _actors.has(actor.id):
			_actors[actor.id] = _make_actor(actor.id, actor.kind)
		_present_actor(_actors[actor.id], actor, state.time)
	for actor_id: int in _actors.keys():
		if not live_ids.has(actor_id):
			_actors[actor_id].holder.free()
			_actors.erase(actor_id)
	_ground.queue_redraw()
	_overlay.queue_redraw()


func clear_visuals() -> void:
	for actor: Dictionary in _actors.values():
		actor.holder.free()
	_actors.clear()
	_effects.clear()
	_numbers.clear()
	_state = {}
	_selection = {}
	_clock = 0.0
	_shake_time = 0.0
	_stage.position = Vector2.ZERO
	_ground.queue_redraw()
	_overlay.queue_redraw()


func _make_actor(actor_id: int, kind: String) -> Dictionary:
	var spec: Dictionary = _art.actors[kind]
	var rig: Dictionary = _rigs[kind]
	var holder := Node2D.new()
	holder.name = "Actor_%d" % actor_id
	holder.set_meta("actor_id", actor_id)
	holder.set_meta("kind", kind)
	_actors_root.add_child(holder)
	var model := Node2D.new()
	model.name = "PaintedRig"
	var display_scale: float = float(spec.display_height) / float(spec.size[1])
	model.scale = Vector2.ONE * display_scale
	holder.add_child(model)
	var skeleton := Skeleton2D.new()
	skeleton.name = "Skeleton"
	model.add_child(skeleton)
	var bones: Dictionary = {}
	for bone_spec: Dictionary in rig.bones:
		var bone := Bone2D.new()
		bone.name = bone_spec.name
		bone.set_autocalculate_length_and_angle(false)
		bone.set_length(bone_spec.length)
		bone.rest = Transform2D(0.0, Vector2(bone_spec.position[0], bone_spec.position[1]))
		bone.transform = bone.rest
		bones[bone_spec.name] = bone
	for bone_spec: Dictionary in rig.bones:
		var bone: Bone2D = bones[bone_spec.name]
		if bone_spec.parent.is_empty():
			skeleton.add_child(bone)
		else:
			bones[bone_spec.parent].add_child(bone)
	var mesh := Polygon2D.new()
	mesh.name = "SkinnedPaintedBody"
	mesh.texture = _textures[kind]
	mesh.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	mesh.antialiased = false
	var vertices := PackedVector2Array()
	for vertex: Array in rig.vertices:
		vertices.append(Vector2(vertex[0], vertex[1]))
	var uvs := PackedVector2Array()
	for uv: Array in rig.uvs:
		uvs.append(Vector2(uv[0], uv[1]))
	var triangles: Array[PackedInt32Array] = []
	for triangle: Array in rig.triangles:
		triangles.append(PackedInt32Array(triangle))
	mesh.polygon = vertices
	mesh.uv = uvs
	mesh.polygons = triangles
	model.add_child(mesh)
	mesh.skeleton = mesh.get_path_to(skeleton)
	for bone_spec: Dictionary in rig.bones:
		mesh.add_bone(skeleton.get_path_to(bones[bone_spec.name]), PackedFloat32Array(rig.weights[bone_spec.name]))
	var material := ShaderMaterial.new()
	material.shader = _state_shader
	mesh.material = material
	return {"holder": holder, "model": model, "skeleton": skeleton, "bones": bones, "mesh": mesh, "rig": rig, "material": material, "scale": display_scale}


func _present_actor(view: Dictionary, actor: Dictionary, simulation_time: float) -> void:
	view.holder.position = actor.p
	view.model.scale = Vector2(view.scale * actor.facing, view.scale)
	var clip: Dictionary = view.rig.clips[actor.action]
	var animation_time: float = actor.action_age
	var frozen: bool = actor.frozen_until > simulation_time
	if frozen:
		animation_time = 0.0
	_sample_pose(view, clip, animation_time)
	view.material.set_shader_parameter("hit_flash", clampf(actor.hit_flash / 0.14, 0.0, 1.0))
	view.material.set_shader_parameter("frozen", 1.0 if frozen else 0.0)
	view.mesh.modulate.a = 1.0
	if actor.action == "death":
		view.mesh.modulate.a = clampf((clip.duration - actor.action_age) / (clip.duration * 0.62), 0.0, 1.0)


func _sample_pose(view: Dictionary, clip: Dictionary, age: float) -> void:
	var animation_time := fmod(age, float(clip.duration)) if clip.loop else minf(age, clip.duration)
	var key_a: Dictionary = clip.keys[0]
	var key_b: Dictionary = key_a
	for key: Dictionary in clip.keys:
		if key.time <= animation_time:
			key_a = key
		if key.time >= animation_time:
			key_b = key
			break
	var blend := 0.0
	if key_b.time > key_a.time:
		blend = (animation_time - key_a.time) / (key_b.time - key_a.time)
	for index in range(view.rig.bones.size()):
		var bone_name: String = view.rig.bones[index].name
		var bone: Bone2D = view.bones[bone_name]
		bone.rotation = lerpf(key_a.angles[index], key_b.angles[index], blend)
	var offset_a := Vector2(key_a.offset[0], key_a.offset[1])
	var offset_b := Vector2(key_b.offset[0], key_b.offset[1])
	view.skeleton.position = offset_a.lerp(offset_b, blend)


func play_events(events: Array) -> void:
	for event: Dictionary in events:
		match event.kind:
			"summon":
				_add_effect("summon", event.p, _palette.jade, 38.0, 0.65)
			"attack":
				var ranged: bool = Tuning.ACTORS[event.actor_kind].ranged
				var attack_color: Color = _palette.gold if event.side == "ally" else Color("cc7361")
				_add_effect("muzzle" if ranged else "slash", event.p + Vector2(16, -38), attack_color, 23.0, 0.22)
			"hit":
				_add_effect("hit", event.p + Vector2(0, -35), _palette.gold, 12.0, 0.20)
				_numbers.append({"p": event.p + Vector2(0, -68), "age": 0.0, "duration": 0.72, "amount": event.amount, "blocked": event.blocked, "side": event.side})
			"death":
				_add_effect("dust", event.p, Color("9d897c"), 27.0, 0.48)
			"projectile_hit":
				_add_effect("hit", event.p + PROJECTILE_HEIGHT, PROJECTILE_COLORS[event.projectile_kind], 16.0, 0.22)
			"spell":
				_add_effect(event.spell, event.p, SPELL_COLORS[event.spell], event.radius, 0.85 if event.spell == "ice" else 0.66)
			"camp_hit":
				_add_effect("camp", event.p, Color("e47c68"), 64.0, 0.62)
				_shake_time = 0.25
			"wave":
				_effects.append({"kind": "wave", "p": Vector2(Tuning.FIELD.get_center().x, 122), "color": _palette.paper, "radius": 0.0, "age": 0.0, "duration": 2.1, "number": event.number})


func _add_effect(kind: String, point: Vector2, color: Color, radius: float, duration: float) -> void:
	_effects.append({"kind": kind, "p": point, "color": color, "radius": radius, "age": 0.0, "duration": duration})


func advance_visual(delta: float) -> void:
	_clock += delta
	_shake_time = maxf(0.0, _shake_time - delta)
	_stage.position = Vector2(sin(_clock * 71.0), cos(_clock * 62.0)) * (_shake_time / 0.25) * 2.7
	for effect: Dictionary in _effects:
		effect.age += delta
	_effects = _effects.filter(func(effect: Dictionary) -> bool: return effect.age < effect.duration)
	for number: Dictionary in _numbers:
		number.age += delta
	_numbers = _numbers.filter(func(number: Dictionary) -> bool: return number.age < number.duration)
	_ground.queue_redraw()
	_overlay.queue_redraw()


func _draw_ground() -> void:
	if _state.is_empty():
		return
	for actor: Dictionary in _state.actors:
		var alpha := 0.27
		if actor.action == "death":
			alpha *= clampf(1.0 - actor.action_age / Tuning.DEATH_DURATION, 0.0, 1.0)
		_ellipse(_ground, actor.p + Vector2(0, 3), Vector2(actor.radius * 0.90, actor.radius * 0.25), Color(0.08, 0.06, 0.09, alpha))
		if actor.shield > 0.0 and actor.action != "death":
			_ground.draw_arc(actor.p, actor.radius + 6.0, 0.0, TAU, 32, Color(0.86, 0.80, 0.52, 0.65), 2.0, true)


func _draw_overlay() -> void:
	if _state.is_empty():
		return
	_draw_target()
	for projectile: Dictionary in _state.projectiles:
		var color: Color = PROJECTILE_COLORS[projectile.kind]
		var direction: Vector2 = projectile.v.normalized()
		var point: Vector2 = projectile.p + PROJECTILE_HEIGHT
		_overlay.draw_line(point - direction * 18.0, point, Color(color, 0.45), 3.0, true)
		if projectile.kind == "talisman" or projectile.kind == "hex":
			var perpendicular := direction.orthogonal()
			var paper := PackedVector2Array([point + direction * 7.0, point + perpendicular * 4.0, point - direction * 7.0, point - perpendicular * 4.0])
			_overlay.draw_colored_polygon(paper, color)
		else:
			_overlay.draw_circle(point, 3.8 if projectile.kind == "bullet" else 5.5, color, true, -1.0, true)
	for actor: Dictionary in _state.actors:
		_draw_actor_status(actor)
	for effect: Dictionary in _effects:
		_draw_effect(effect)
	for number: Dictionary in _numbers:
		var color: Color = _palette.paper if number.side == "enemy" else _palette.gold
		color.a = minf(1.0, (number.duration - number.age) / 0.22)
		var point: Vector2 = number.p + Vector2(0, -number.age * 37.0)
		var text := "挡" if number.blocked else str(roundi(number.amount))
		_overlay.draw_string(FONT, point + Vector2(-10, 0), text, HORIZONTAL_ALIGNMENT_LEFT, -1.0, 17, color)


func _draw_target() -> void:
	if _selection.is_empty() or _state.status != "playing" or not Tuning.FIELD.has_point(_pointer):
		return
	var cards: Array = _state.reels if _selection.source == "reel" else _state.hand
	var card: Dictionary = cards[_selection.index]
	if card.is_empty():
		return
	var definition: Dictionary = Tuning.CARDS[card.kind]
	var valid: bool = definition.category == "spell" or Tuning.SUMMON_AREA.has_point(_pointer)
	var color: Color = _palette.jade if valid else Color("dd826e")
	var radius: float = definition.radius
	_overlay.draw_circle(_pointer, radius, Color(color, 0.10), true, -1.0, true)
	_overlay.draw_arc(_pointer, radius, 0.0, TAU, 56, Color(color, 0.88), 2.0, true)
	_overlay.draw_line(_pointer - Vector2(6, 0), _pointer + Vector2(6, 0), color, 1.5, true)
	_overlay.draw_line(_pointer - Vector2(0, 6), _pointer + Vector2(0, 6), color, 1.5, true)


func _draw_actor_status(actor: Dictionary) -> void:
	if actor.action == "death":
		return
	var spec: Dictionary = _art.actors[actor.kind]
	var top: Vector2 = actor.p - Vector2(0, float(spec.display_height) * float(spec.anchor[1]) / float(spec.size[1]) + 9.0)
	if actor.health < actor.max_health or actor.side == "ally" or actor.kind == "boss":
		var width := 54.0 if actor.kind == "boss" else 32.0
		var rect := Rect2(top - Vector2(width * 0.5, 0), Vector2(width, 4))
		_overlay.draw_rect(rect.grow(1.0), Color(0.09, 0.06, 0.09, 0.82))
		var health_color: Color = _palette.jade if actor.side == "ally" else Color("d67d66")
		_overlay.draw_rect(Rect2(rect.position, Vector2(width * actor.health / actor.max_health, 4)), health_color)
	if actor.frozen_until > _state.time:
		for index in range(3):
			var crystal_base: Vector2 = actor.p + Vector2((index - 1) * 11.0, 5.0)
			var crystal := PackedVector2Array([crystal_base - Vector2(5, 0), crystal_base - Vector2(0, 19 + index * 4), crystal_base + Vector2(5, 0)])
			_overlay.draw_colored_polygon(crystal, Color(0.63, 0.87, 0.95, 0.55))


func _draw_effect(effect: Dictionary) -> void:
	var progress: float = effect.age / effect.duration
	var color: Color = effect.color
	color.a = (1.0 - progress) * 0.85
	var point: Vector2 = effect.p
	var radius: float = effect.radius
	match effect.kind:
		"summon", "heal", "barrier", "repel", "camp":
			var ring_radius := radius * (0.5 + progress * 0.55)
			_overlay.draw_arc(point, ring_radius, 0.0, TAU, 56, color, 2.5, true)
			_overlay.draw_arc(point, ring_radius * 0.78, -progress * TAU, TAU * 0.65 - progress * TAU, 36, Color(color, color.a * 0.60), 1.5, true)
			for index in range(8):
				var direction := Vector2.from_angle(index * TAU / 8.0)
				_overlay.draw_line(point + direction * ring_radius, point + direction * (ring_radius + 7.0), color, 1.5, true)
		"ice":
			_overlay.draw_arc(point, radius * (0.7 + progress * 0.3), 0.0, TAU, 56, color, 2.0, true)
			for index in range(11):
				var direction := Vector2.from_angle(index * 2.399)
				var base: Vector2 = point + direction * radius * (0.23 + fmod(index * 0.173, 0.63))
				var height := (23.0 + fmod(index * 19.0, 30.0)) * sin(minf(progress * 3.5, PI * 0.5))
				var shard := PackedVector2Array([base + Vector2(-9, 5), base + Vector2(-3, -height), base + Vector2(4, -height * 0.74), base + Vector2(10, 4)])
				_overlay.draw_colored_polygon(shard, Color(color, color.a * 0.72))
				_overlay.draw_polyline(shard, color, 1.4, true)
		"lightning":
			var bolt := PackedVector2Array([point + Vector2(-14, -195), point + Vector2(13, -126), point + Vector2(-20, -97), point + Vector2(12, -50), point])
			_overlay.draw_polyline(bolt, Color(color, color.a * 0.32), 13.0, true)
			_overlay.draw_polyline(bolt, color, 4.0, true)
			_overlay.draw_arc(point, radius * (0.3 + progress * 0.7), 0.0, TAU, 52, color, 2.0, true)
		"blast":
			_overlay.draw_circle(point, radius * (0.22 + progress * 0.65), Color(color, color.a * 0.18), true, -1.0, true)
			_overlay.draw_arc(point, radius * (0.22 + progress * 0.90), 0.0, TAU, 48, color, 3.0, true)
			_sparks(point, radius * progress, color, 16, 8.0)
		"slash":
			_overlay.draw_arc(point, radius, -0.8 + progress * 0.9, 1.25 + progress * 0.9, 16, color, 3.0 * (1.0 - progress) + 1.0, true)
		"muzzle":
			_sparks(point, 4.0 + progress * radius, color, 5, 11.0)
		"hit":
			_sparks(point, 3.0 + progress * radius, color, 6, 5.0)
		"dust":
			for index in range(5):
				var dust_point: Vector2 = point + Vector2((index - 2) * 7.0 * (1.0 + progress), sin(index * 3.1) * 5.0 - progress * 9.0)
				_overlay.draw_circle(dust_point, 3.0 + progress * 4.0, Color(color, color.a * 0.22), true, -1.0, true)
		"wave":
			var text := "第 %d 波 · 百鬼来袭" % effect.number
			var text_width := FONT.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1.0, 27).x
			_overlay.draw_string(FONT, point - Vector2(text_width * 0.5, 0), text, HORIZONTAL_ALIGNMENT_LEFT, -1.0, 27, color)


func _sparks(point: Vector2, radius: float, color: Color, count: int, length: float) -> void:
	for index in range(count):
		var direction := Vector2.from_angle(index * TAU / count + 0.22)
		_overlay.draw_line(point + direction * radius, point + direction * (radius + length), color, 1.7, true)


func _ellipse(canvas: Node2D, point: Vector2, size: Vector2, color: Color) -> void:
	var polygon := PackedVector2Array()
	for index in range(24):
		polygon.append(point + Vector2.from_angle(index * TAU / 24.0) * size)
	canvas.draw_colored_polygon(polygon, color)
