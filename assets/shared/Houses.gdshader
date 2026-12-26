shader_type spatial;
// One material for every kind of house in a row. The kinds lie side by side in one ordinary sheet, because some phones show compressed layered sheets black.
// The paint is half size. The mask names the material of each spot, and that gives its grain, shine and how it takes rain.
#include "res://assets/shared/Substances.gdshaderinc"
#include "res://world/focus.gdshaderinc"
uniform sampler2D paintings : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D masks : filter_nearest, repeat_disable;
uniform sampler2DArray grain : filter_linear_mipmap, repeat_enable;
global uniform float monsoon_wetness;
const float KINDS = 2.0;
const float GRAIN_SIZE = 0.9;  // metres of wall for one tile of grain
const float GRAIN = 0.28;
varying vec3 at;
varying vec3 facing;
varying float up;
varying vec2 sheet;
varying flat float seed;
varying float soft;

void vertex() {
	soft = softness(MODEL_MATRIX[3].xyz, CAMERA_POSITION_WORLD);
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing = abs(normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz));
	up = max(VERTEX.y, 0.0);
	sheet = vec2((clamp(UV.x, 0.002, 0.998) + floor(INSTANCE_CUSTOM.x * 8.0 + 0.5)) / KINDS, UV.y);  // each house knows its kind
	seed = fract(dot(MODEL_MATRIX[3].xz, vec2(0.138, 0.231)));
}

void fragment() {
	float blur = smoothstep(0.1, 0.5, abs(dot(NORMAL, VIEW))) * blur_of(soft, -VERTEX.z, VIEWPORT_SIZE.y, PROJECTION_MATRIX[1][1]);
	vec3 colour = texture(paintings, sheet, blur).rgb * COLOR.rgb;
	int substance = int(texture(masks, sheet).r * 15.94);
	vec4 kind = substance_properties(substance);
	vec2 spot = facing.y > max(facing.x, facing.z) ? at.xz : facing.x > facing.z ? at.zy : at.xy;
	float near = 1.0 - smoothstep(8.0, 22.0, -VERTEX.z);
	colour *= 1.0 + (texture(grain, vec3(spot / GRAIN_SIZE, float(substance))).r - 0.5) * GRAIN * near;
	// Soil and damp climb unevenly from the ground, as on every other house.
	float along = at.x + at.z;
	float w = 0.5 + 0.30 * sin(along * 1.43 + seed * 19.1) + 0.20 * sin(along * 3.17 - seed * 11.3);
	float band = mix(0.30, 0.60, clamp(w, 0.0, 1.0));
	float wall = (1.0 - smoothstep(0.5, 0.8, facing.y)) * (1.0 - smoothstep(0.15, 0.55, kind.y));
	float dirt = (1.0 - smoothstep(0.0, band, up)) * wall * (1.0 - soft);
	float damp = (1.0 - smoothstep(0.0, band * 0.42, up)) * wall * (1.0 - soft);
	float wet = surface_wetness(0.0, monsoon_wetness);
	colour = mix(colour, vec3(0.32, 0.23, 0.14), dirt * 0.52) * (1.0 - damp * 0.24);
	ALBEDO = colour * (1.0 - wet * kind.w);
	ROUGHNESS = mix(mix(kind.x, 0.42, wet * 0.65), 0.92, dirt * 0.7 * (1.0 - wet));
	METALLIC = kind.y * (1.0 - soft);
	SPECULAR = 0.5 - 0.5 * soft;  // the copy has no shine
}
