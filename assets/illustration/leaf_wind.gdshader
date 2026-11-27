shader_type canvas_item;
render_mode unshaded;

uniform float motion_time = 0.0;
uniform float wind_phase = 0.0;
uniform float bend_pixels = 3.0;
uniform vec2 source_size = vec2(64.0, 112.0);
uniform vec2 root_uv = vec2(0.5, 0.92);
uniform vec4 foliage_color : source_color = vec4(0.46, 0.67, 0.38, 1.0);

varying vec4 sprite_tint;

void vertex() {
    sprite_tint = COLOR;
}

void fragment() {
    vec2 from_root = UV - root_uv;
    float flex = smoothstep(0.02, 0.34, length(from_root));
    float breeze = sin(motion_time * 0.72 + wind_phase) * 0.72;
    breeze += sin(motion_time * 1.43 + wind_phase * 0.61) * 0.28;
    float flutter = sin(motion_time * 2.1 + UV.y * 5.2 + wind_phase) * 0.23;
    vec2 bend = vec2(breeze + flutter, sin(motion_time * 0.95 + UV.x * 4.0 + wind_phase) * 0.14);
    vec2 paint_uv = UV - bend * bend_pixels / source_size * flex;
    vec4 paint = texture(TEXTURE, paint_uv);
    float value = dot(paint.rgb, vec3(0.299, 0.587, 0.114));
    float leaf_pigment = smoothstep(0.16, 0.44, value);
    vec3 tinted = foliage_color.rgb * (value / 0.54);
    tinted = mix(tinted, vec3(value), smoothstep(0.82, 0.97, value) * 0.55);
    COLOR = vec4(mix(paint.rgb, tinted, leaf_pigment * 0.88), paint.a) * sprite_tint;
}
