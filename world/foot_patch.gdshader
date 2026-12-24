shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back;

// Soft ground contact shade and worn soil patch.
// No textures: procedural broken edge keeps memory tiny on 1 GB phones.
// COLOR.rgb = worn soil colour; COLOR.a = contact strength.
// INSTANCE_CUSTOM: x = seed, y = shape (0 round, 1 rounded rect), z = soil ring (0..1), w = edge noise (0..1).

varying vec4 v_custom;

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
	v_custom = INSTANCE_CUSTOM;
}

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float seed = v_custom.x;
	float shape = v_custom.y;
	float soil_amt = v_custom.z;
	float rough = v_custom.w;

	// Rounded-rect distance for long objects (houses, benches, stalls) vs oval for round ones (trunks, poles).
	vec2 q = max(abs(p) - vec2(0.42), vec2(0.0));
	float d_rect = (length(q) + min(max(abs(p.x) - 0.42, abs(p.y) - 0.42), 0.0)) / 0.58;
	float d_round = length(p);
	float d = mix(d_round, max(d_rect, 0.0), clamp(shape, 0.0, 1.0));

	// Broken, irregular edge from cheap two-octave noise.
	float n1 = vnoise(p * 3.2 + vec2(seed * 17.3, seed * 9.1));
	float n2 = vnoise(p * 7.5 - vec2(seed * 5.7, seed * 13.4));
	float edge_n = ((n1 * 0.65 + n2 * 0.35) - 0.5) * rough * 0.48;
	d += edge_n;

	float strength = COLOR.a;
	// Tight dark contact shade under the foot fading smoothly outward.
	// Always pass the smaller edge first to smoothstep (undefined otherwise on phones).
	float contact = (1.0 - smoothstep(0.12, 0.66, d)) * strength;
	// Subtle worn-soil transition ring around static objects.
	float soil = (1.0 - smoothstep(0.36, 0.98, d)) * soil_amt * 0.48;

	// Keep edges strictly zero inside the quad so no square border ever shows.
	float box_fade = 1.0 - smoothstep(0.84, 1.0, max(abs(p.x), abs(p.y)));
	contact *= box_fade;
	soil *= box_fade;

	float alpha = clamp(max(contact, soil), 0.0, 0.88);
	if (alpha < 0.005) {
		discard;
	}

	float shade_mix = clamp(contact / max(alpha, 0.001), 0.0, 1.0);
	vec3 dark_shade = vec3(0.015, 0.012, 0.009);
	ALBEDO = mix(COLOR.rgb, dark_shade, shade_mix * 0.85);
	ALPHA = alpha;
}
