shader_type spatial;
#include "res://world/focus.gdshaderinc"
// Shared near-house wall shader: keeps the original albedo and RMA textures,
// and blends an uneven warm soil/damp band up from the house's own ground (y=0).
uniform sampler2D paint : source_color, filter_linear_mipmap;
uniform sampler2D rma : filter_linear_mipmap;
uniform float soil_band = 1.0;  // 0 for towers, ships and planes
varying vec3 local_pos;
varying vec3 world_pos;
varying float wall_face;
varying float house_seed;
varying float soft;

void vertex() {
	soft = softness(MODEL_MATRIX[3].xyz, CAMERA_POSITION_WORLD);
	local_pos = VERTEX;
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 world_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	wall_face = 1.0 - smoothstep(0.5, 0.8, abs(world_n.y));
	house_seed = fract(dot(MODEL_MATRIX[3].xz, vec2(0.138, 0.231)));
}

void fragment() {
	float blur = smoothstep(0.1, 0.5, abs(dot(NORMAL, VIEW))) * blur_of(soft, -VERTEX.z, VIEWPORT_SIZE.y, PROJECTION_MATRIX[1][1]);
	vec3 color = texture(paint, UV, blur).rgb * COLOR.rgb;  // the wash of a house in a row, else white
	vec2 surface = texture(rma, UV, blur).rg;
	float along = world_pos.x + world_pos.z;
	float w = 0.5 + 0.30 * sin(along * 1.43 + house_seed * 19.1)
	              + 0.20 * sin(along * 3.17 - house_seed * 11.3);
	float band_h = mix(0.30, 0.60, clamp(w, 0.0, 1.0));
	float h = max(local_pos.y, 0.0);
	float non_metal = soil_band - soil_band * smoothstep(0.15, 0.55, surface.g);
	float dirt = (1.0 - smoothstep(0.0, band_h, h)) * wall_face * non_metal * (1.0 - soft);
	float damp = (1.0 - smoothstep(0.0, band_h * 0.42, h)) * wall_face * non_metal * (1.0 - soft);
	vec3 soil = vec3(0.32, 0.23, 0.14);
	ALBEDO = mix(color, soil, dirt * 0.52) * (1.0 - damp * 0.24);
	ROUGHNESS = mix(surface.r, 0.92, dirt * 0.7);
	METALLIC = surface.g * (1.0 - soft);
	SPECULAR = 0.5 - 0.5 * soft;  // the copy has no shine
}
