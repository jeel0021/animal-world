shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;

uniform sampler2D paint : source_color, filter_linear_mipmap, repeat_disable;
varying flat float rock_seed;
varying vec3 rock_world;
varying vec3 rock_origin;
varying vec3 rock_normal;

float hash21(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void vertex() {
	rock_origin = MODEL_MATRIX[3].xyz;
	vec3 base = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	rock_seed = hash21(floor(rock_origin.xz * 2.0));
	float seed = rock_seed;
	vec3 p = base * 0.67 + vec3(seed * 17.0, seed * 11.0, seed * 23.0);
	float irregular = sin(p.x * 1.8 + sin(p.z * 1.3)) * cos(p.y * 1.15 + p.z * 1.4);
	float exposed = smoothstep(0.12, 1.2, VERTEX.y);
	// Each stack has its own outline: waists and bulges at other heights, its own height and lean. The foot stays.
	float other = fract(seed * 7.31);
	float third = fract(seed * 13.77);
	VERTEX.x *= 1.0 + exposed * 0.17 * sin(VERTEX.y * (0.7 + other) + seed * 6.28);
	VERTEX.z *= 1.0 + exposed * 0.17 * sin(VERTEX.y * (0.9 + third) + other * 6.28);
	VERTEX.y *= 0.82 + 0.36 * third;
	VERTEX.x += VERTEX.y * (other - 0.5) * 0.14;
	VERTEX += NORMAL * irregular * 0.07 * exposed;
	rock_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	rock_normal = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

void fragment() {
	vec4 baked = texture(paint, UV);
	if (baked.a < 0.45) discard;
	float seed = rock_seed;
	float broad = sin(rock_world.x * 0.31 + seed * 13.0) * cos(rock_world.z * 0.27 - seed * 9.0);
	float patches = sin(rock_world.x * 1.35 + seed * 17.0) * cos(rock_world.z * 1.18 + rock_world.y * 0.24);
	float up = smoothstep(0.22, 0.7, rock_normal.y);
	float moss = up * smoothstep(0.13, 0.62, broad * 0.55 + patches * 0.45);
	float base_damp = 1.0 - smoothstep(0.2, 2.6, rock_world.y - rock_origin.y);
	float strata = sin(rock_world.y * 1.8 + broad * 1.4 + seed * 6.0);
	float warm = seed * 0.23 + broad * 0.08;
	vec3 stone = baked.rgb * mix(vec3(0.77, 0.88, 1.04), vec3(1.14, 1.02, 0.83), warm + 0.35);
	stone *= 0.9 + 0.10 * strata;
	stone = mix(stone, stone * vec3(0.49, 0.76, 0.38), moss * 0.48);
	ALBEDO = stone * (1.0 - 0.25 * base_damp);
	ROUGHNESS = 0.92;
}
