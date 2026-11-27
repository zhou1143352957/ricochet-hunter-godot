class_name ArtMaterials
extends RefCounted

const SURFACE_SHADER = preload("res://assets/shaders/cartoon_surface.gdshader")
const CHARACTER_OUTLINE = preload("res://assets/materials/character_outline.tres")
const ENVIRONMENT_OUTLINE = preload("res://assets/materials/environment_outline.tres")
const SHEEN_SCALE = 0.18
const OUTLINED_ENVIRONMENT_PREFIXES = ["ENV_Frame", "ENV_Architecture", "ENV_Building", "ENV_Roof"]


static func prepare_actor(root: Node3D) -> Array:
	var records: Array = []
	for node: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mesh_node := node as MeshInstance3D
		for index in range(mesh_node.mesh.get_surface_count()):
			var source := mesh_node.get_active_material(index) as StandardMaterial3D
			var pigment := _make_pigment(source, false)
			mesh_node.set_surface_override_material(index, pigment)
			records.append({"material": pigment,
				"emission_energy": source.emission_energy_multiplier if source.emission_enabled else 0.0,
				"core": "Core" in source.resource_name})
	return records


static func prepare_environment(root: Node3D) -> void:
	var pigments: Dictionary = {}
	for node: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mesh_node := node as MeshInstance3D
		for index in range(mesh_node.mesh.get_surface_count()):
			var source := mesh_node.get_active_material(index) as StandardMaterial3D
			var source_id := source.get_instance_id()
			if not pigments.has(source_id):
				pigments[source_id] = _make_pigment(source, true)
			mesh_node.set_surface_override_material(index, pigments[source_id])


static func _make_pigment(source: StandardMaterial3D, environment: bool) -> ShaderMaterial:
	var pigment := ShaderMaterial.new()
	pigment.resource_name = source.resource_name
	pigment.shader = SURFACE_SHADER
	pigment.set_shader_parameter("base_color", source.albedo_color)
	pigment.set_shader_parameter("albedo_map", source.albedo_texture)
	pigment.set_shader_parameter("emission_color", source.emission)
	pigment.set_shader_parameter("emission_energy", source.emission_energy_multiplier if source.emission_enabled else 0.0)
	var name := source.resource_name
	var detail := "EyeSurface" in name or "DetailInk" in name
	var architecture := OUTLINED_ENVIRONMENT_PREFIXES.any(func(prefix: String) -> bool: return name.begins_with(prefix))
	pigment.set_shader_parameter("sheen_strength", (1.0 - source.roughness) * SHEEN_SCALE)
	pigment.set_shader_parameter("surface_roughness", source.roughness)
	if not detail and (not environment or architecture):
		pigment.next_pass = ENVIRONMENT_OUTLINE if environment else CHARACTER_OUTLINE
	return pigment


static func pose(records: Array, frozen: bool, burning: bool, flash: float, charge: int) -> void:
	for record: Dictionary in records:
		var pigment: ShaderMaterial = record.material
		pigment.set_shader_parameter("frozen_amount", 0.42 if frozen else 0.0)
		pigment.set_shader_parameter("burning_amount", 0.18 if burning else 0.0)
		pigment.set_shader_parameter("hit_flash", minf(1.0, flash * 6.0))
		pigment.set_shader_parameter("emission_energy", record.emission_energy + (0.32 * charge if record.core else 0.0))
