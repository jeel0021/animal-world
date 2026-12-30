shader_type sky;

uniform vec3 zenith : source_color = vec3(0.12, 0.31, 0.53);
uniform vec3 horizon : source_color = vec3(0.91, 0.66, 0.48);
uniform vec3 lower : source_color = vec3(0.47, 0.57, 0.59);
uniform vec3 cloud_color : source_color = vec3(1.0, 0.83, 0.65);
uniform float cloud_amount = 0.7;
uniform float sun_glow = 1.0;
uniform sampler2D puffs : filter_linear, repeat_enable;

void sky() {
	float height = EYEDIR.y;
	float rise = smoothstep(0.0, 0.24, height);
	vec3 color = mix(horizon, zenith, rise);
	color = mix(lower, color, smoothstep(-0.02, 0.10, height));
	// Heaped clouds from two looks at one noise picture: no ray marching and no screen pass.
	if (height > 0.02 && cloud_amount > 0.0) {
		vec2 p = EYEDIR.xz / (height + 0.22);
		// The two layers slide at their own speeds, so the clouds travel and change shape.
		// Whole turns per 3600 s: TIME starts again there and nothing may jump.
		vec2 wind = vec2(TIME / 3600.0);
		float body = texture(puffs, p * 0.22 + wind * vec2(15.0, 5.0)).r * 0.72
			+ texture(puffs, p * 0.83 + vec2(0.37, 0.11) + wind * vec2(-11.0, 23.0)).r * 0.28;
		// Some minutes are clearer than others.
		float more = 0.045 * sin(TIME * 6.283185 * 7.0 / 3600.0);
		float cover = smoothstep(0.50, 0.66, body + more) * smoothstep(0.02, 0.14, height) * cloud_amount;
		// Bright rims, shaded hearts.
		vec3 heap = mix(cloud_color, mix(cloud_color, zenith, 0.38), smoothstep(0.66, 0.84, body));
		color = mix(color, heap, clamp(cover, 0.0, 1.0));
	}
	float sun = max(dot(EYEDIR, LIGHT0_DIRECTION), 0.0);
	color += vec3(1.0, 0.56, 0.24) * pow(sun, 14.0) * 0.28 * sun_glow;
	color += vec3(1.0, 0.82, 0.61) * pow(sun, 900.0) * 1.5 * sun_glow;
	COLOR = color;
}
