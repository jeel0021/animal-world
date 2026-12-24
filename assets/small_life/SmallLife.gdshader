shader_type spatial;
render_mode diffuse_lambert, specular_disabled;

uniform sampler2D atlas : source_color, filter_linear_mipmap, repeat_disable;

// Custom data holds phase, angular frequency, flight blend and wingspan.
// UV2 holds wing reach and the part tag (head .5, tail .75, feet 1).
void vertex() {
	float t = TIME * INSTANCE_CUSTOM.y + INSTANCE_CUSTOM.x;
	float fly = INSTANCE_CUSTOM.z;
	float span = INSTANCE_CUSTOM.w;
	float beat = sin(t);
	float wing = UV2.x;
	float part = UV2.y;
	float glide = smoothstep(0.2, 0.7, sin(t * 0.071));
	float angle = beat * (0.91 - glide * 0.82);
	if (wing > 0.01) {
		float reach = abs(VERTEX.x);
		float outwards = reach * cos(angle);
		VERTEX.x = sign(VERTEX.x) * mix(span * (0.104 - 0.05 * wing), outwards, fly);
		float folded = VERTEX.y * (0.97 - 0.49 * wing);
		VERTEX.y = mix(folded, VERTEX.y + reach * sin(angle), fly);
		VERTEX.z -= (1.0 - fly) * span * wing * 0.19;
	} else if (part > 0.9) {
		VERTEX.y += span * fly * 0.135;
		VERTEX.z -= span * fly * 0.10;
	} else if (part > 0.65) {
		VERTEX.x += span * 0.045 * sin(t * 0.48) * fly;
		VERTEX.y += span * 0.045 * fly;
	} else if (part > 0.58) {
		// The string and both bows share the same bend at each height.
		VERTEX.x += max(0.0, 0.4 - VERTEX.y) * 0.28 * sin(t);
	} else if (part > 0.47) {
		float peck = pow(max(0.0, sin(t * 0.39)), 6.0);
		VERTEX.y -= span * mix(peck * 0.28, 0.108, fly);
		VERTEX.z += span * mix(peck * 0.09, 0.045, fly);
	}
	VERTEX.y += span * fly * 0.012 * beat;
}

void fragment() {
	ALBEDO = texture(atlas, UV).rgb;
	ROUGHNESS = 0.88;
}
