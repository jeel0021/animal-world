shader_type spatial;
render_mode cull_disabled, depth_draw_opaque;
// Fade.gdshader for paint with holes. Marks on the road come in dot by dot, everything else grows.

uniform sampler2D paint : source_color, filter_linear_mipmap;
uniform sampler2D rma : filter_linear_mipmap;
uniform vec4 tint : source_color = vec4(1.0);
uniform float roughness_scale = 1.0;
uniform float metallic_scale = 1.0;
uniform float specular_scale = 0.5;
uniform float reach = 60.0;
uniform bool joined = false; // many things in one mesh: CUSTOM0 is the way from each thing's own origin
uniform bool rail = false; // fences and railings rise from the ground, so the row stays closed
uniform float cut = 0.45;
uniform bool ground_mark = false;
varying float arrival;

float weave(vec2 pixel) {
	return fract(52.9829189 * fract(dot(floor(pixel), vec2(0.06711056, 0.00583715))));
}

void vertex() {
	vec3 arm = joined ? CUSTOM0.xyz : VERTEX;
	float away = distance((MODEL_MATRIX * vec4(VERTEX - arm, 1.0)).xyz, CAMERA_POSITION_WORLD);
	float size = 1.0 - smoothstep(reach * 0.85, reach, away);
	arrival = size;
	if (!ground_mark) VERTEX -= arm * (1.0 - size) * (rail ? vec3(0.0, 1.0, 0.0) : vec3(1.0));
}

void fragment() {
	vec4 color = texture(paint, UV) * tint;
	vec4 packed = texture(rma, UV);
	ALBEDO = color.rgb;
	ROUGHNESS = packed.r * roughness_scale;
	METALLIC = packed.g * metallic_scale;
	SPECULAR = specular_scale;
	ALPHA_SCISSOR_THRESHOLD = cut;
	ALPHA = ground_mark && weave(FRAGCOORD.xy) >= arrival ? 0.0 : color.a;
}
