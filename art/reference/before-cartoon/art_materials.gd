class_name ArtMaterials
extends RefCounted


static func prepare_actor(root: Node3D) -> Array:
	var records: Array = []
	for node: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mesh_node := node as MeshInstance3D
		for index in range(mesh_node.mesh.get_surface_count()):
			var source := mesh_node.get_active_material(index) as StandardMaterial3D
			var pigment := source.duplicate() as StandardMaterial3D
			pigment.vertex_color_use_as_albedo = true
			pigment.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
			pigment.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
			pigment.roughness = 0.95
			mesh_node.set_surface_override_material(index, pigment)
			records.append({"material": pigment, "albedo": pigment.albedo_color,
				"emission": pigment.emission, "emission_energy": pigment.emission_energy_multiplier,
				"core": "Core" in source.resource_name})
	return records


static func pose(records: Array, frozen: bool, burning: bool, flash: float, charge: int) -> void:
	for record: Dictionary in records:
		var pigment: StandardMaterial3D = record.material
		var tint: Color = record.albedo
		if frozen:
			tint *= Color(0.61, 0.91, 1.0)
		elif burning:
			tint *= Color(1.0, 0.96, 0.85)
		pigment.albedo_color = tint
		pigment.emission_enabled = record.emission_energy > 0.0 or flash > 0.001 or (record.core and charge > 0)
		pigment.emission = record.emission.lerp(Color(1.0, 0.94, 0.70), minf(1.0, flash * 3.0))
		pigment.emission_energy_multiplier = record.emission_energy + flash * 1.6 + (0.35 * charge if record.core else 0.0)
