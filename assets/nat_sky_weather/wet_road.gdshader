shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform vec4 albedo_tint : source_color = vec4(1.0);
global uniform float monsoon_wetness;
global uniform float monsoon_night;

varying vec3 world_pos;

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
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
}

void fragment() {
	vec3 base = texture(albedo_tex, UV).rgb * albedo_tint.rgb;
	float w = clamp(monsoon_wetness, 0.0, 1.0);

	// Cheap world-space puddle mask (no planar reflection, Compatibility-safe).
	float n1 = vnoise(world_pos.xz * 0.12);
	float n2 = vnoise(world_pos.xz * 0.41 + vec2(13.7, 7.1));
	float puddle = smoothstep(0.46, 0.72, n1 * 0.7 + n2 * 0.3) * w;

	// Subtle darkening and glossy sheen when monsoon rain hits the road.
	float wet_film = w * 0.55 + puddle * 0.45;
	base *= mix(1.0, 0.48, wet_film);

	// Gentle sky tint reflection fake inside puddles.
	vec3 sky_fake = mix(vec3(0.48, 0.54, 0.60), vec3(0.16, 0.20, 0.30), monsoon_night);
	float fresnel = pow(1.0 - max(dot(NORMAL, VIEW), 0.0), 3.0);
	float ripple = 0.0;
	if (puddle > 0.08) {
		float rt = sin(length(fract(world_pos.xz * 0.65) - 0.5) * 28.0 - TIME * 7.5);
		ripple = max(0.0, rt) * 0.05 * puddle;
	}

	ALBEDO = mix(base, sky_fake, clamp(puddle * (0.16 + 0.38 * fresnel) + ripple, 0.0, 0.52));
	ROUGHNESS = mix(0.90, 0.11, clamp(wet_film * 0.85 + puddle * 0.35, 0.0, 1.0));
	METALLIC = 0.0;
	SPECULAR = mix(0.45, 0.85, wet_film);
}
