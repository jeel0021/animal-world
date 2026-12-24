shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back;

// Soft ground contact shade and worn soil patch.
// No textures: procedural broken edge keeps memory tiny on 1 GB phones.
// COLOR.rgb = worn soil colour; COLOR.a = contact strength.
// INSTANCE_CUSTOM: x = seed, y = rim in metres around a square foot (0 = round), z = soil ring (0..1), w = edge noise (0..1).
// Patches baked into one mesh (Old City, stunt park) have no custom data: w is 0 there.

varying vec4 v_custom;
varying vec2 v_half;  // half the patch in metres
varying float v_near;
varying vec2 v_world;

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
	v_half = 0.5 * vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[2].xyz));
	float away = distance(CAMERA_POSITION_WORLD, MODEL_MATRIX[3].xyz) - max(v_half.x, v_half.y);
	v_near = 1.0 - smoothstep(40.0, 55.0, away);
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
	if (INSTANCE_CUSTOM.w == 0.0) {
		v_custom = vec4(0.0, 0.0, 0.85, 0.65);
		v_half = vec2(0.0);  // marks a baked patch
		v_near = 1.0;
	} else if (away > 55.0) {
		VERTEX = vec3(0.0);  // nothing to paint
	}
}

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float seed = v_custom.x;
	float rim = v_custom.y;
	float soil_amt = v_custom.z;
	float rough = v_custom.w;

	// Square feet (houses, benches, stalls): metres outside the foot, so the rim is as wide at a hut as at a tower.
	float d = length(p);
	if (rim > 0.0) {
		d = length(max(abs(p) * v_half - (v_half - vec2(rim)), vec2(0.0))) / rim;
	}

	// Broken, irregular edge. A big patch gets as fine an edge as a small one.
	vec2 grain = v_half.x == 0.0 ? v_world : (rim > 0.0 ? p * v_half : p);
	float n1 = vnoise(grain * 3.2 + vec2(seed * 17.3, seed * 9.1));
	float n2 = vnoise(grain * 7.5 - vec2(seed * 5.7, seed * 13.4));
	float edge_n = ((n1 * 0.65 + n2 * 0.35) - 0.5) * rough * 0.48;
	d += edge_n;

	float strength = COLOR.a;
	// Tight dark contact shade under the foot fading smoothly outward.
	// Always pass the smaller edge first to smoothstep (undefined otherwise on phones).
	float contact = (1.0 - smoothstep(0.12, 0.66, d)) * strength;
	// Subtle worn-soil transition ring around static objects.
	float soil = (1.0 - smoothstep(0.36, 0.98, d)) * soil_amt * 0.48;

	// Nothing is left at the border of the square itself.
	vec2 inside = rim > 0.0 ? (vec2(1.0) - abs(p)) * v_half / rim : vec2(1.0) - abs(p);
	float fade = smoothstep(0.0, 0.16, min(inside.x, inside.y)) * v_near;
	contact *= fade;
	soil *= fade;

	float alpha = clamp(max(contact, soil), 0.0, 0.88);

	float shade_mix = clamp(contact / max(alpha, 0.001), 0.0, 1.0);
	vec3 dark_shade = vec3(0.015, 0.012, 0.009);
	ALBEDO = mix(COLOR.rgb, dark_shade, shade_mix * 0.85);
	ALPHA = alpha;
}
