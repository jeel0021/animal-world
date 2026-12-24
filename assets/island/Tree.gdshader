shader_type spatial;
// A tree or plant near the player. It sways a little, and gives way to its picture beyond reach.
render_mode cull_disabled, diffuse_lambert, specular_disabled;

#include "res://assets/island/Canopy.gdshaderinc"
global uniform vec2 monsoon_wind;
uniform sampler2D paint : source_color, filter_linear_mipmap, repeat_disable;
uniform float min_reach = 0.0;
uniform float reach = 60.0;
varying vec2 canopy;

void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	float dist = distance(at.xz, CAMERA_POSITION_WORLD.xz);
	canopy = crown_style(at.xz) * vec2(smoothstep(1.5, 4.0, VERTEX.y),1.0);
	if (dist > reach || dist <= min_reach) {
		VERTEX = vec3(0.0);
	} else {
		// Uncoloured meshes arrive with A = 1.0; coloured plants keep A in [0.05, 0.90].
		float active = step(COLOR.a, 0.95);
		float wind_len = length(monsoon_wind);
		vec2 wdir = wind_len > 0.001 ? monsoon_wind / wind_len : vec2(1.0, 0.0);
		float strength = 0.25 + wind_len;
		float gust = 0.65 + 0.35 * sin(TIME * 0.7 - dot(at.xz, wdir) * 0.08);
		float phase = dot(at.xz, vec2(0.13, 0.17)) + COLOR.a * 6.28318;

		// Whole-plant slow sway, branch/frond sway, quick leaf flutter.
		float trunk = COLOR.r * gust * strength * 0.18;
		float branch = COLOR.g * gust * strength * 0.09;
		float leaf = COLOR.b * strength * 0.035;
		vec2 trunk_sway = wdir * sin(TIME * 1.15 + dot(at.xz, vec2(0.07, 0.09))) * trunk * active;
		vec2 branch_sway = vec2(sin(TIME * 2.1 + phase), cos(TIME * 1.9 + phase)) * branch * active;
		vec2 leaf_sway = vec2(sin(TIME * 4.7 + phase + VERTEX.x * 2.0), cos(TIME * 4.3 + phase + VERTEX.z * 2.0)) * leaf * active;

		// Preserve trunk length for whole-plant sway; keep frond sway small (< 0.1% length change on 3.6 m).
		VERTEX.xz += trunk_sway + branch_sway + leaf_sway;
		VERTEX.y -= 0.5 * dot(trunk_sway, trunk_sway) / max(VERTEX.y, 0.5);
	}
}

void fragment() {
	vec4 c = texture(paint, UV);
	if (c.a < 0.45) discard;
	ALBEDO = shade_crown(c.rgb, canopy);
}

void light() {
	DIFFUSE_LIGHT += crown_light(NORMAL, LIGHT, VIEW, LIGHT_COLOR, ATTENUATION);
}
