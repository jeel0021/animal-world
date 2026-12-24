shader_type spatial;
// A tree far away: its picture on one square that turns to the camera. It vanishes where the real tree is drawn.
render_mode world_vertex_coords, cull_disabled, diffuse_lambert, specular_disabled;

#include "res://assets/island/Canopy.gdshaderinc"
uniform sampler2D paint : source_color, filter_linear_mipmap, repeat_disable;
uniform float reach = 60.0;
varying float canopy_colour;

void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	vec3 to = CAMERA_POSITION_WORLD - at;
	float far = length(to.xz);
	vec2 back = to.xz / max(far, 0.01);
	float wide = length(MODEL_MATRIX[0].xyz), high = length(MODEL_MATRIX[1].xyz);
	canopy_colour = reserve_colour(at.xz) * smoothstep(1.5, 4.0, (1.0 - UV.y) * high);
	VERTEX = far < reach ? at : at + vec3(back.y, 0.0, -back.x) * (UV.x - 0.5) * wide + vec3(0.0, (1.0 - UV.y) * high, 0.0);
	NORMAL = normalize(vec3(back.x * 0.35, 1.0, back.y * 0.35));
	UV = mix(INSTANCE_CUSTOM.xy, INSTANCE_CUSTOM.zw, UV);
}

void fragment() {
	vec4 c = texture(paint, UV);
	if (c.a < 0.4) discard;
	ALBEDO = shade_crown(c.rgb, canopy_colour) * COLOR.rgb;
}
