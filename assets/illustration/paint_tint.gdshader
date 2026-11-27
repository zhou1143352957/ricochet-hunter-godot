shader_type canvas_item;
render_mode unshaded;

uniform vec4 paint_color : source_color = vec4(0.6, 0.7, 0.6, 1.0);

varying vec4 sprite_tint;

void vertex() {
    sprite_tint = COLOR;
}

void fragment() {
    vec4 paint = texture(TEXTURE, UV);
    float value = dot(paint.rgb, vec3(0.299, 0.587, 0.114));
    float pigment = smoothstep(0.18, 0.42, value);
    vec3 tinted = paint_color.rgb * (value / 0.58);
    tinted = mix(tinted, vec3(value), smoothstep(0.80, 0.96, value) * 0.55);
    COLOR = vec4(mix(paint.rgb, tinted, pigment * 0.78), paint.a) * sprite_tint;
}
