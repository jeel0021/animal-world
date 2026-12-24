shader_type spatial;
// A tree or plant near the player. It sways a little, and gives way to its picture beyond reach.
render_mode cull_disabled, diffuse_lambert, specular_disabled;

#include "res://assets/island/Canopy.gdshaderinc"
global uniform vec2 monsoon_wind;
uniform sampler2D paint : source_color, filter_linear_mipmap, repeat_disable;
uniform float reach = 60.0;
varying vec2 canopy;

void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	canopy = crown_style(at.xz) * vec2(smoothstep(1.5, 4.0, VERTEX.y),1.0);
	if (distance(at.xz, CAMERA_POSITION_WORLD.xz) > reach) {
		VERTEX = vec3(0.0);
	} else {
		float loose = max(VERTEX.y - 1.0, 0.0) * 0.006 + length(VERTEX.xz) * 0.006;
		VERTEX.xz += vec2(sin(TIME * 1.3 + at.x + VERTEX.y * 0.4), cos(TIME * 1.1 + at.z + VERTEX.x)) * loose * (1.0 + length(monsoon_wind));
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
