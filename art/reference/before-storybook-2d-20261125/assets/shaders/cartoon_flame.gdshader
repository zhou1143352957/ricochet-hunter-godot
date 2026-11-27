shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;

uniform sampler2D painted_map : source_color, filter_linear_mipmap;

void fragment() {
	vec4 paint = texture(painted_map, UV);
	ALBEDO = paint.rgb;
	ALPHA = paint.a * COLOR.a;
}
