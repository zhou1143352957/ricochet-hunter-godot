shader_type canvas_item;
render_mode unshaded;

uniform float frozen : hint_range(0.0, 1.0) = 0.0;
uniform float burning : hint_range(0.0, 1.0) = 0.0;
uniform float hit_flash : hint_range(0.0, 1.0) = 0.0;
uniform float core_charge : hint_range(0.0, 1.0) = 0.0;

varying vec4 sprite_tint;

void vertex() {
    sprite_tint = COLOR;
}

void fragment() {
    vec4 paint = texture(TEXTURE, UV);
    vec3 ink = paint.rgb;
    vec3 ice_pigment = mix(ink * vec3(0.78, 0.91, 1.0), vec3(0.64, 0.83, 0.89), 0.25);
    ink = mix(ink, ice_pigment, frozen);
    ink = mix(ink, mix(ink, vec3(0.80, 0.40, 0.26), 0.25), burning);
    float core = 1.0 - smoothstep(0.09, 0.24, length((UV - vec2(0.5, 0.64)) * vec2(1.0, 1.4)));
    ink = mix(ink, vec3(1.0, 0.83, 0.48), core * core_charge * 0.25);
    ink = mix(ink, vec3(1.0, 0.96, 0.82), hit_flash * 0.65);
    COLOR = vec4(ink, paint.a) * sprite_tint;
}
