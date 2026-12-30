shader_type spatial;
// The ground of the island. The height map lifts a flat grid, the surface map says what lies at every 10 m.
render_mode diffuse_lambert;

global uniform float monsoon_wetness;
uniform sampler2D paint : source_color, repeat_disable, filter_linear_mipmap;
uniform sampler2D heights : filter_nearest, repeat_disable;
uniform sampler2D waves : filter_linear_mipmap, repeat_enable;  // the same noise as the water
uniform vec4 hole;  // the far mesh sinks where near tiles lie
uniform vec3 mean[16] : source_color;  // its average colour, for far away
#include "Ground.gdshaderinc"

varying vec3 place;
varying vec3 facing;

float level(vec2 g) {
	return texelFetch(heights, ivec2(clamp(g + 0.5, vec2(0.0), vec2(textureSize(heights, 0) - 1))), 0).r;
}

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 g = (place.xz - frame.xy) / frame.z;
	float skirt = VERTEX.y;
	place.y = level(g);
	facing = normalize(vec3(level(g - vec2(1.0, 0.0)) - level(g + vec2(1.0, 0.0)), 2.0 * frame.z, level(g - vec2(0.0, 1.0)) - level(g + vec2(0.0, 1.0))));
	place.y += skirt;
	if (frame.w > 0.5) {
		vec2 in_hole = step(hole.xy + 1.0, place.xz) * step(place.xz, hole.zw - 1.0);
		place.y -= 40.0 * in_hole.x * in_hole.y;
	}
	VERTEX.y = place.y;
	NORMAL = facing;
}

void fragment() {
	float near = (1.0 - frame.w) * clamp(1.6 - length(VERTEX) / 170.0, 0.0, 1.0);
	vec3 detail_normal;
	float detail_rough;
	vec3 col = ground_colour(place, facing, dFdx(place), dFdy(place), near, length(VERTEX), detail_normal, detail_rough);
	if (cheap_ground && near > 0.0) {
		vec3 world_normal = normalize(facing + vec3(detail_normal.x, 0.0, detail_normal.z) * 0.8);
		NORMAL = normalize((VIEW_MATRIX * vec4(world_normal, 0.0)).xyz);
	}
	// The sea washes up the beach and runs back. Water.gdshader goes on with the same swash below the waterline.
	float above = place.y + 3.0;
	float damp = 0.0;
	if (above < 1.1 && above > -0.4 && facing.y > 0.9) {
		float along = textureLod(waves, place.xz / 97.0 + vec2(0.0025, 0.00125) * TIME, 1.0).a;
		float lace = textureLod(waves, place.zx / 7.0 + vec2(0.005, 0.0025) * TIME, clamp(length(VERTEX) / 60.0, 0.0, 6.0)).b;
		float swash = 0.08 + 0.13 * sin(TIME * 0.628319 + along * 11.0) + 0.12 * along;
		damp = 1.0 - smoothstep(0.12, 0.62, above - 0.25 * along - 0.08 * lace);
		col *= mix(vec3(1.0), vec3(0.62, 0.59, 0.54), damp);
		float film = smoothstep(-0.01, 0.10, swash - above);
		col = mix(col, vec3(0.20, 0.44, 0.40), film * 0.35);
		float froth = (1.0 - smoothstep(0.0, 0.055, abs(above - swash + 0.03 * lace))) * smoothstep(0.15, 0.6, lace + 0.25);
		froth = max(froth, film * smoothstep(0.50, 0.72, lace) * 0.6);
		col = mix(col, vec3(0.86, 0.91, 0.90), froth * 0.85);
	}
	ALBEDO = col * (1.0 - 0.28 * monsoon_wetness);
	ROUGHNESS = mix(mix(detail_rough, 0.45, damp), 0.6, monsoon_wetness);
	SPECULAR = 0.25;
}
