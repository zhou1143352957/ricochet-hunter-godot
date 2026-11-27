shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;

uniform vec4 flame_color : source_color = vec4(1.0, 0.576, 0.275, 1.0);
uniform vec4 core_color : source_color = vec4(1.0, 0.914, 0.627, 1.0);
uniform vec4 edge_color : source_color = vec4(0.663, 0.231, 0.235, 1.0);

void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y * 2.0);
	float width = mix(0.53, 0.10, smoothstep(-0.35, 0.95, p.y));
	float bend = 0.20 * smoothstep(-0.2, 0.85, p.y);
	float shape = length(vec2((p.x + bend) / width, (p.y + 0.15) / 0.9));
	float outline = 1.0 - smoothstep(0.98, 1.05, shape);
	float fill = 1.0 - smoothstep(0.79, 0.88, shape);
	float inner = 1.0 - smoothstep(0.72, 1.0, length(vec2(p.x / 0.21, (p.y + 0.42) / 0.43)));
	ALBEDO = mix(edge_color.rgb, flame_color.rgb, fill);
	ALBEDO = mix(ALBEDO, core_color.rgb, inner);
	ALPHA = outline * COLOR.a;
}
