shader_type canvas_item;
render_mode unshaded;

uniform sampler2D flow_coordinates : filter_linear, repeat_disable;
uniform sampler2D reflection_paint : filter_linear, repeat_enable;
uniform float motion_time = 0.0;
uniform float flow_length = 1.0;
uniform float flow_speed = 18.0;
uniform vec4 water_color : source_color = vec4(0.36, 0.68, 0.72, 1.0);

varying vec4 sprite_tint;

void vertex() {
    sprite_tint = COLOR;
}

void fragment() {
    vec4 bank_paint = texture(TEXTURE, UV);
    vec3 coordinates = texture(flow_coordinates, UV).rgb;
    float along = (coordinates.r * 65280.0 + coordinates.g * 255.0) / 65535.0;
    float distance = along * flow_length;
    float across = coordinates.b;
    vec2 current = vec2((distance - motion_time * flow_speed) / 168.0, across);
    current.y += sin(distance * 0.031 - motion_time * 1.2) * 0.022;
    vec4 ripples = texture(reflection_paint, current);
    vec4 undertow = texture(reflection_paint, vec2(current.x * 0.63 - motion_time * 0.024, across * 1.35 + 0.29));
    vec3 paint = mix(bank_paint.rgb, undertow.rgb, undertow.a * 0.20);
    paint = mix(paint, ripples.rgb, ripples.a * 0.72);
    float value = dot(paint, vec3(0.299, 0.587, 0.114));
    vec3 pigment = water_color.rgb * (value / 0.62);
    pigment = mix(pigment, vec3(value), smoothstep(0.78, 0.95, value) * 0.70);
    paint = mix(paint, pigment, 0.86);
    COLOR = vec4(paint, bank_paint.a) * sprite_tint;
}
