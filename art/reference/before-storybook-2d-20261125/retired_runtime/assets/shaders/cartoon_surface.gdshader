shader_type spatial;
render_mode diffuse_lambert, specular_disabled;

uniform sampler2D albedo_map : source_color, hint_default_white, filter_linear_mipmap_anisotropic;
uniform vec4 base_color : source_color = vec4(1.0);
uniform vec4 emission_color : source_color = vec4(0.0, 0.0, 0.0, 1.0);
uniform float emission_energy = 0.0;
uniform float frozen_amount = 0.0;
uniform float burning_amount = 0.0;
uniform float hit_flash = 0.0;
uniform float sheen_strength = 0.09;
uniform float surface_roughness = 0.9;

vec3 to_linear(vec3 color) {
	return mix(color / 12.92, pow((color + 0.055) / 1.055, vec3(2.4)),
		step(vec3(0.04045), color));
}

vec3 to_srgb(vec3 color) {
	return mix(color * 12.92, 1.055 * pow(color, vec3(1.0 / 2.4)) - 0.055,
		step(vec3(0.0031308), color));
}

void fragment() {
	// Compatibility expects encoded ALBEDO; glTF vertex pigment is linear.
	vec3 paint = to_linear(texture(albedo_map, UV).rgb) * to_linear(base_color.rgb);
	paint *= COLOR.rgb;
	paint = mix(paint, paint * vec3(0.56, 0.89, 1.12) + vec3(0.035, 0.065, 0.07), frozen_amount);
	paint = mix(paint, paint * vec3(1.08, 0.86, 0.73), burning_amount);
	ALBEDO = to_srgb(mix(paint, to_linear(vec3(1.0, 0.9, 0.65)), hit_flash * 0.65));
	ROUGHNESS = surface_roughness;
	EMISSION = to_srgb(to_linear(emission_color.rgb) * emission_energy + to_linear(vec3(1.0, 0.79, 0.46)) * hit_flash * 0.24);
}

void light() {
	float facing = max(dot(NORMAL, LIGHT), 0.0);
	float diffuse_amount = 0.08 + 0.86 * facing;
	// Painted planes and rounded normals carry the forms without hard light steps.
	DIFFUSE_LIGHT += LIGHT_COLOR * diffuse_amount * ATTENUATION / PI;
	vec3 half_direction = normalize(LIGHT + VIEW);
	float highlight = pow(max(dot(NORMAL, half_direction), 0.0), mix(64.0, 16.0, surface_roughness));
	SPECULAR_LIGHT += LIGHT_COLOR * highlight * sheen_strength * ATTENUATION / PI;
}
