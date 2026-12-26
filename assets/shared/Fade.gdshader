shader_type spatial;
render_mode cull_back, depth_draw_opaque;
// A small thing grows from its own origin over the last part of its reach, so it never jumps into the picture.

uniform sampler2D paint : source_color, filter_linear_mipmap;
uniform sampler2D rma : filter_linear_mipmap;
uniform vec4 tint : source_color = vec4(1.0);
uniform float roughness_scale = 1.0;
uniform float metallic_scale = 1.0;
uniform float specular_scale = 0.5;
uniform float reach = 60.0;
uniform bool joined = false; // many things in one mesh: CUSTOM0 is the way from each thing's own origin
uniform bool rail = false; // fences and railings rise from the ground, so the row stays closed

void vertex() {
	vec3 arm = joined ? CUSTOM0.xyz : VERTEX;
	float away = distance((MODEL_MATRIX * vec4(VERTEX - arm, 1.0)).xyz, CAMERA_POSITION_WORLD);
	float size = 1.0 - smoothstep(reach * 0.85, reach, away);
	VERTEX -= arm * (1.0 - size) * (rail ? vec3(0.0, 1.0, 0.0) : vec3(1.0));
}

void fragment() {
	vec4 color = texture(paint, UV) * tint;
	vec4 packed = texture(rma, UV);
	ALBEDO = color.rgb;
	ROUGHNESS = packed.r * roughness_scale;
	METALLIC = packed.g * metallic_scale;
	SPECULAR = specular_scale;
}
