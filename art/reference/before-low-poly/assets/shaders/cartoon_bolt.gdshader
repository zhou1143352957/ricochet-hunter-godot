shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;

uniform vec4 bolt_color : source_color = vec4(0.733, 0.604, 0.949, 1.0);
uniform vec4 edge_color : source_color = vec4(0.27, 0.227, 0.424, 1.0);

float segment_distance(vec2 point, vec2 a, vec2 b) {
	vec2 along = b - a;
	float t = clamp(dot(point - a, along) / dot(along, along), 0.0, 1.0);
	return length(point - a - along * t);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float shape = segment_distance(p, vec2(0.14, -0.74), vec2(-0.22, -0.02));
	shape = min(shape, segment_distance(p, vec2(-0.22, -0.02), vec2(0.21, -0.09)));
	shape = min(shape, segment_distance(p, vec2(0.21, -0.09), vec2(-0.16, 0.74)));
	float outline = 1.0 - smoothstep(0.125, 0.15, shape);
	float body = 1.0 - smoothstep(0.085, 0.1, shape);
	float core = 1.0 - smoothstep(0.025, 0.05, shape);
	ALBEDO = mix(edge_color.rgb, bolt_color.rgb, body);
	ALBEDO = mix(ALBEDO, vec3(1.0, 0.94, 1.0), core);
	ALPHA = outline * COLOR.a;
}
