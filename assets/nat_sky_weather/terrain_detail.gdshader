shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform float detail_strength = 0.18;
global uniform float monsoon_wetness;

varying vec3 world_pos;
varying float view_dist;

float hash21(vec2 p) {
	p = fract(p * vec2(127.1, 311.7));
	p += dot(p, p + 34.23);
	return fract(p.x * p.y);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = hash21(i);
	float b = hash21(i + vec2(1.0, 0.0));
	float c = hash21(i + vec2(0.0, 1.0));
	float d = hash21(i + vec2(1.0, 1.0));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	view_dist = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
}

void fragment() {
	vec3 base = texture(albedo_tex, UV).rgb;
	// Mid-scale breakup near camera; skip fine noise beyond 38 m for mobile GPU speed.
	float n_mid = vnoise(world_pos.xz * 0.22);
	float micro = n_mid - 0.5;
	if (view_dist < 38.0) {
		float fade = 1.0 - smoothstep(22.0, 38.0, view_dist);
		float n_fine = vnoise(world_pos.xz * 1.45);
		micro = mix(micro, (n_mid * 0.6 + n_fine * 0.4) - 0.5, fade);
	}
	vec3 tint = mix(vec3(0.84, 0.80, 0.68), vec3(0.88, 0.96, 0.72), n_mid);
	vec3 col = base * 0.68 * (1.0 + micro * detail_strength * 2.0) * mix(vec3(1.0), tint, 0.45);

	float w = clamp(monsoon_wetness, 0.0, 1.0);
	if (w > 0.01) {
		col *= mix(1.0, 0.72, w);
		ROUGHNESS = mix(0.92, 0.62, w);
		SPECULAR = mix(0.32, 0.52, w);
	} else {
		ROUGHNESS = 0.92;
		SPECULAR = 0.32;
	}
	ALBEDO = col;
	METALLIC = 0.0;
}
