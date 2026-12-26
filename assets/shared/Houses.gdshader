shader_type spatial;
// The one material of every building. A building brings only a small paint and a small sheet of shine and metal.
// The fine grain, the soil at its foot, rain, lit windows and the slow focus are shared.
#include "res://world/focus.gdshaderinc"
uniform sampler2D paint : source_color, filter_linear_mipmap;
uniform sampler2D rma : filter_linear_mipmap;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;  // see scripts/tools/wall_grain.py
uniform vec3 kind = vec3(1.0, 0.0, 0.0);  // how much plaster, wood, stone
uniform float soil_band = 1.0;  // 0 for towers, ships and planes
uniform int panes = 0;  // windows with light at night: 1 cool glass in warm plaster, 2 the village house
global uniform float monsoon_wetness;
global uniform float monsoon_night;
const float GRAIN_SIZE = 1.3;  // metres of wall for one tile of grain
const float GRAIN = 0.55;
varying vec3 at;
varying vec3 facing;
varying float up;
varying flat float shade;
varying flat float seed;
varying flat float soft;

void vertex() {
	soft = softness(MODEL_MATRIX[3].xyz, CAMERA_POSITION_WORLD);
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// The grain lies on the building, so it turns with it.
	facing = abs(NORMAL);
	// Undersides of window frames, eaves and balconies lie in shade. Bright, they drew thin light lines on far walls.
	shade = 1.0 - 0.6 * smoothstep(0.6, 0.9, -NORMAL.y);
	up = VERTEX.y;
	seed = fract(dot(MODEL_MATRIX[3].xz, vec2(0.138, 0.231)));
	UV2 = facing.y > max(facing.x, facing.z) ? VERTEX.xz : vec2(facing.x > facing.z ? VERTEX.z : VERTEX.x, VERTEX.y);
	UV2 = UV2 * vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz)) / GRAIN_SIZE;
}

void fragment() {
	// Thin edges seen from the side already use small sizes, more would paint them with their neighbours.
	float blur = smoothstep(0.1, 0.5, abs(dot(NORMAL, VIEW))) * blur_of(soft, -VERTEX.z, VIEWPORT_SIZE.y, PROJECTION_MATRIX[1][1]);
	vec3 colour = texture(paint, UV, blur).rgb;
	vec2 surface = texture(rma, UV, blur).rg;
	float metal = smoothstep(0.15, 0.55, surface.g);
	float near = 1.0 - smoothstep(9.0, 24.0, -VERTEX.z);
	vec3 fine = texture(grain, UV2).rgb - 0.5;
	colour *= 1.0 + mix(dot(fine, kind), fine.g * 0.5, metal) * GRAIN * near;
	vec3 seen = colour;
	colour *= COLOR.rgb;  // the wash of a house in a row, else white

	// Soil and damp climb unevenly from the ground.
	float along = at.x + at.z;
	float w = 0.5 + 0.30 * sin(along * 1.43 + seed * 19.1) + 0.20 * sin(along * 3.17 - seed * 11.3);
	float band = mix(0.30, 0.60, clamp(w, 0.0, 1.0));
	float high = max(up, 0.0);
	float wall = (1.0 - smoothstep(0.5, 0.8, facing.y)) * soil_band * (1.0 - metal) * (1.0 - soft);
	float dirt = (1.0 - smoothstep(0.0, band, high)) * wall;
	float damp = (1.0 - smoothstep(0.0, band * 0.42, high)) * wall;
	colour = mix(colour, vec3(0.32, 0.23, 0.14), dirt * 0.52) * (1.0 - damp * 0.24);

	// Rain: walls drink it and turn dark, metal only shines.
	float wet = monsoon_wetness * (1.0 - soft);
	ALBEDO = colour * shade * (1.0 - wet * mix(0.22, 0.08, metal));
	ROUGHNESS = mix(mix(surface.r, 0.92, dirt * 0.7), 0.45, wet * 0.5);
	METALLIC = surface.g * (1.0 - soft);
	SPECULAR = 0.5 - 0.5 * soft;  // the copy has no shine

	if (panes > 0 && monsoon_night > 0.5) {
		// These two sheets have cool glass against warm plaster. In the village sheet only its three rows of barred windows count.
		vec2 p = UV * 320.0;
		bool pane = seen.g > seen.r && seen.g < 0.37;
		if (panes == 2) {
			pane = (p.y > 164.0 && p.y < 186.0 && (abs(p.x - 48.0) < 8.0 || abs(p.x - 143.0) < 8.0))
				|| (abs(p.y - 165.0) < 9.0 && abs(p.x - 249.0) < 7.0)
				|| (abs(p.y - 274.0) < 9.0 && abs(p.x - 37.0) < 7.0)
				|| (abs(p.y - 267.0) < 7.0 && (abs(p.x - 135.0) < 7.0 || abs(p.x - 187.0) < 6.0));
		}
		if (pane) EMISSION = vec3(1.0, 0.54, 0.18) * min(seen.g * 2.5, 0.4) * step(0.36, fract(seed + floor(p.y / 32.0) * 0.62));
	}
}
