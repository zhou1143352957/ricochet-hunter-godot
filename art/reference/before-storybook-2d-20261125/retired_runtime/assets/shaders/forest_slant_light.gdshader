shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, fog_disabled;

uniform float flow_clock = 0.0;

void fragment() {
	float width_fade = pow(max(0.0, sin(UV.x * 3.14159265)), 3.5);
	float length_fade = smoothstep(0.0, 0.24, UV.y) * (1.0 - smoothstep(0.84, 1.0, UV.y));
	ALBEDO = vec3(1.0, 0.91, 0.72);
	ALPHA = width_fade * length_fade * (0.062 + sin(flow_clock * 0.31) * 0.003);
}
