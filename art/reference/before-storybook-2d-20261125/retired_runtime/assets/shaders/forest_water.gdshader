shader_type spatial;
render_mode unshaded, cull_disabled;

uniform sampler2D albedo_map : source_color, filter_linear_mipmap;
uniform vec4 atlas_rect = vec4(0.305176, 0.078613, 0.139648, 0.202148);
uniform float flow_clock = 0.0;

void fragment() {
	vec2 channel = (UV - atlas_rect.xy) / atlas_rect.zw;
	vec3 pigment = texture(albedo_map, UV).rgb;
	float bend = sin(channel.y * 13.0 - flow_clock * 0.34) * 0.045;
	float bank = 1.0 - smoothstep(0.018, 0.075, min(channel.x + bend, 1.0 - channel.x - bend));
	float crest = pow(0.5 + 0.5 * sin(channel.y * 38.0 - flow_clock * 1.55 + sin(channel.x * 4.0)), 20.0);
	crest *= smoothstep(0.10, 0.34, channel.x) * (1.0 - smoothstep(0.74, 0.93, channel.x));
	float sheen = sin(channel.y * 10.0 - flow_clock * 0.62 + channel.x * 5.0) * 0.018;
	ALBEDO = mix(pigment + vec3(sheen), vec3(0.83, 0.91, 0.82), bank * 0.42 + crest * 0.43);
}
