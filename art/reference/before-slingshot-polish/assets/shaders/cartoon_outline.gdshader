shader_type spatial;
render_mode unshaded, cull_front, depth_draw_opaque, shadows_disabled;

uniform vec4 line_color : source_color = vec4(0.208, 0.271, 0.302, 1.0);
uniform float line_width = 0.65;

void vertex() {
	vec4 clip_position = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	vec3 view_normal = normalize(MODELVIEW_NORMAL_MATRIX * NORMAL);
	vec2 projected_normal = (PROJECTION_MATRIX * vec4(view_normal, 0.0)).xy;
	vec2 direction = projected_normal / max(length(projected_normal), 0.001);
	float width = line_width * VIEWPORT_SIZE.y / 800.0;
	clip_position.xy += direction * width * 2.0 / VIEWPORT_SIZE * clip_position.w;
	POSITION = clip_position;
}

void fragment() {
	ALBEDO = line_color.rgb;
}
