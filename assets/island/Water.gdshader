shader_type spatial;
// Sea, lake, rivers and wetland. Waves.tga holds one tile of cubic noise (scripts/world/water_noise.py). Layers of it
// at sizes that never line up drift against each other, so the surface changes all the time and shows no pattern.
render_mode diffuse_lambert, cull_disabled;

global uniform float monsoon_night;
global uniform float monsoon_wetness;
uniform sampler2D waves : filter_linear_mipmap, repeat_enable;
uniform sampler2D field : source_color, filter_linear_mipmap, repeat_disable;
uniform vec3 swimmer;  // x, z and how deep the player is in, 0 to 1
uniform vec2 swimmer_way;  // m/s
varying vec2 world_xz;

void vertex() {
	world_xz = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

// Slope along world x and z, and height from -0.5 to 0.5. turn: cosine and sine of the wave direction.
vec3 layer(vec2 p, vec2 turn, float metres, vec2 drift) {
	vec2 at = vec2(dot(p, turn), dot(p, vec2(-turn.y, turn.x))) / metres + drift * TIME;
	vec3 s = texture(waves, at).rgb - vec3(0.5);
	return vec3(turn.x * s.x - turn.y * s.y, turn.y * s.x + turn.x * s.y, s.z);
}

void fragment() {
	// Depth comes from the terrain grid. Neither the waves nor the foam move the water plane through the land.
	float depth = (COLOR.r - 0.25) * 8.0;
	float inland = COLOR.g;
	float rain = clamp(monsoon_wetness, 0.0, 1.0);
	float night = clamp(monsoon_night, 0.0, 1.0);
	float dist = length(VERTEX);
	vec2 p = world_xz;

	// Drifts are whole parts of an hour, when TIME starts again.
	vec3 swell = layer(p, vec2(0.866, 0.5), 83.0, vec2(0.005, 0.0275));
	vec3 cross_swell = layer(p, vec2(0.342, -0.940), 47.0, vec2(-0.0075, 0.03));
	vec3 chop = layer(p, vec2(0.985, -0.174), 13.7, vec2(0.02, -0.065));
	vec3 ripple = layer(p, vec2(-0.574, 0.819), 5.3, vec2(-0.045, 0.12));
	// Gusts and currents: two wide layers, each bending the other.
	float gust = texture(waves, p.yx / 610.0 + vec2(0.0025, -0.0015) * TIME).a;
	float calm = texture(waves, (p + (gust - 0.5) * 60.0) / 173.0 + vec2(-0.0025, 0.005) * TIME).a;
	float wander = gust + calm - 1.0;

	float open = 1.0 - inland;
	float wind = mix(0.7, 1.35, calm) * mix(1.0, 1.35, rain);
	vec2 slope = (swell.xy * 0.20 + cross_swell.xy * 0.20) * mix(1.0, 0.16, inland)
		+ (chop.xy * 0.26 + ripple.xy * 0.20 * (1.0 - smoothstep(60.0, 260.0, dist))) * mix(1.0, 0.42, inland) * wind;
	// Rings and a widening wake around the swimmer.
	float wake = 0.0;
	vec2 apart = p - swimmer.xy;
	float near = length(apart);
	if (swimmer.z > 0.0 && near < 9.0) {
		float pace = length(swimmer_way);
		vec2 ahead = swimmer_way / max(pace, 0.01);
		float go = clamp(pace * 0.4, 0.0, 1.0);
		slope += apart / max(near, 0.05) * sin(near * 8.0 - TIME * 6.283185) * exp(-near * 0.75) * 0.30 * swimmer.z;
		float back = -dot(apart, ahead);
		// Small bubbles, torn at the edges by the waves.
		vec4 fine = texture(waves, p / 2.3 + vec2(0.02, 0.05) * TIME);
		float side = abs(dot(apart, vec2(-ahead.y, ahead.x))) + (chop.z + fine.b - 0.5) * 0.45 * clamp(back, 0.0, 2.0);
		float edge_line = 0.35 + 0.30 * back;
		float trail = step(-0.8, back) * exp(-max(back, 0.0) * 0.62) * go * smoothstep(0.30, 0.72, fine.b);
		wake = trail * max((1.0 - smoothstep(0.0, 0.42, abs(side - edge_line))) * 0.75, 1.0 - smoothstep(0.0, 0.60, side));
		wake = max(wake, (1.0 - smoothstep(0.30, 0.85, near)) * (0.35 + 0.35 * go)) * swimmer.z;
	}
	float high = swell.z * 0.5 + cross_swell.z * 0.32 + chop.z * 0.18;
	// Far away a pixel covers many waves. They become a rough sheet and not a shimmer.
	float far = smoothstep(90.0, 900.0, dist);
	vec3 up = normalize(vec3(-slope.x, 1.0, -slope.y) * vec3(1.0 - 0.7 * far, 1.0, 1.0 - 0.7 * far));
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);

	// Sea: the wet sand shows through the thin edge. Then pale green, turquoise and deep blue, each over many metres.
	float sea_depth = depth + (wander * 1.3 + high * 0.25) * smoothstep(0.1, 2.0, depth);
	vec3 sea_col = mix(vec3(0.38, 0.40, 0.29), vec3(0.27, 0.52, 0.45), smoothstep(0.0, 0.35, sea_depth));
	sea_col = mix(sea_col, vec3(0.10, 0.47, 0.45), smoothstep(0.25, 1.1, sea_depth));
	sea_col = mix(sea_col, vec3(0.022, 0.31, 0.39), smoothstep(0.9, 3.0, sea_depth));
	sea_col = mix(sea_col, vec3(0.010, 0.135, 0.235), smoothstep(2.4, 7.2, sea_depth));
	// Rivers, lake, wetland: the last half metre goes over into the brown-green of the bank.
	vec3 bank = vec3(0.24, 0.27, 0.16);
	vec3 in_col = mix(bank, vec3(0.050, 0.34, 0.36), smoothstep(0.0, 0.48, depth + wander * 0.1));
	in_col = mix(in_col, vec3(0.012, 0.165, 0.250), smoothstep(0.45, 4.2, depth + wander * 0.6));
	vec3 col = mix(sea_col, in_col, inland);
	float marsh = COLOR.a * (1.0 - step(0.001, COLOR.b));
	float pool = smoothstep(0.12, 0.66, UV.x) * marsh;
	vec3 clear = mix(vec3(0.06, 0.42, 0.40), vec3(0.016, 0.175, 0.29), smoothstep(0.0, 3.8, depth));
	clear = mix(bank, clear, smoothstep(0.0, 0.45, depth + wander * 0.1));
	vec3 still = mix(clear, vec3(0.092, 0.37, 0.31), pool * (1.0 - smoothstep(0.14, 1.8, depth)) * 0.8);
	col = mix(col, still, marsh);
	// Light shines through a crest and leaves the trough dark.
	float lift = high * (1.0 - 0.75 * far);
	col *= 1.0 + 0.75 * lift * mix(1.0, 0.4, inland);
	col += vec3(0.02, 0.17, 0.14) * max(lift, 0.0) * open;

	// Every wave mirrors its own part of the sky: pale near the horizon, blue above.
	vec3 mirror = reflect(-VIEW, NORMAL);
	float above = clamp((INV_VIEW_MATRIX * vec4(mirror, 0.0)).y, 0.0, 1.0);
	vec3 sky = mix(vec3(0.74, 0.74, 0.68), vec3(0.14, 0.42, 0.72), sqrt(above));
	sky = mix(sky, mix(vec3(0.50, 0.57, 0.62), vec3(0.28, 0.35, 0.42), above), rain);
	sky = mix(sky, vec3(0.07, 0.11, 0.22), night);
	float fresnel = 0.03 + 0.97 * pow(1.0 - facing, 5.0) * mix(1.0, 0.62, far);
	col = mix(col, sky, clamp(fresnel * mix(1.0, 0.75, inland) * smoothstep(0.0, 0.7, depth + inland), 0.0, 0.72));

	// Shore foam: a front that runs up the sand and back, lace behind it, and lines that roll in from deeper water.
	// White caps only where the wind stands. Terrain.gdshader draws the part of the same swash above the waterline.
	float lace = chop.z + ripple.z + 0.5;  // about 0 to 1
	float along = textureLod(waves, p / 97.0 + vec2(0.0025, 0.00125) * TIME, 1.0).a;
	float swash = 0.08 + 0.13 * sin(TIME * 0.628319 + along * 11.0) + 0.12 * along;
	float edge = depth + high * 0.2;
	float broken = smoothstep(0.25, 0.75, calm + lace * 0.5 - 0.25);
	float foam_in = (1.0 - smoothstep(0.0, 0.08, abs(depth + swash))) * 0.85;
	foam_in = max(foam_in, (1.0 - smoothstep(0.05, 0.55, depth)) * smoothstep(0.48, 0.80, lace) * 0.75);
	float line = sin(edge * 9.0 + TIME * 0.628319 + along * 11.0);
	float foam_out = smoothstep(0.45, 0.98, line) * smoothstep(0.10, 0.30, edge) * (1.0 - smoothstep(0.5, 1.7, edge)) * smoothstep(0.30, 0.75, lace) * (0.35 + 0.65 * broken);
	float caps = smoothstep(0.24, 0.40, high) * smoothstep(0.52, 0.80, lace) * smoothstep(0.55, 0.85, calm) * smoothstep(2.5, 5.0, depth) * (1.0 - far) * 0.55;
	float in_foam = (1.0 - smoothstep(0.02, 0.15, abs(depth))) * broken * 0.2;
	float foam = mix(max(max(foam_in, foam_out), caps), in_foam, inland);
	foam = max(foam, wake);
	vec2 ux = dFdx(UV), uy = dFdy(UV);
	if (COLOR.b > 0.001) {
		// UV.y follows the channel downhill. Two differently scaled flows
		// shear past one another, so no pale band can sit still on a fall.
		vec2 thin = vec2(1.0 / 5.0, 1.0 / 23.0), thick = vec2(1.0 / 11.0, 1.0 / 41.0);
		float quick = textureGrad(waves, UV * thin - vec2(0.0, TIME * 0.36), ux * thin, uy * thin).b;
		float slow = textureGrad(waves, UV * thick + vec2(0.31, -TIME * 0.13), ux * thick, uy * thick).a;
		float streak = smoothstep(0.43, 0.73, quick * 0.68 + slow * 0.32);
		float torn = smoothstep(0.30, 0.66, quick * 0.45 + slow * 0.55);
		float bank_edge = smoothstep(0.0, 1.2, abs(UV.x));
		float sheets = COLOR.a * (0.12 + 0.72 * streak) * (1.0 - 0.35 * bank_edge);
		float spray = COLOR.b * (0.08 + 0.72 * torn);
		foam = max(foam, clamp(max(sheets, spray), 0.0, 0.88));
		// Moving dark troughs separate the white threads, especially on steep faces.
		col = mix(col, vec3(0.018, 0.23, 0.30), COLOR.a * (1.0 - streak) * 0.62);
	}
	vec3 water = mix(col, vec3(0.83, 0.92, 0.94), foam);
	float lilies = 0.0;
	if (pool > 0.001 && depth > 0.06 && depth < 1.6) {
		// Sample the existing lotus tops in irregular colonies. The nearby meshes still show flowers above the water.
		float drift = sin(dot(p, vec2(0.137, 0.095)) + 0.78 * sin(p.y * 0.08))
			+ 0.67 * cos(dot(p, vec2(-0.19, 0.12)) + sin(p.x * 0.14));
		vec2 grid = (p + vec2(0.3 * sin(p.y * 0.17), 0.33 * cos(p.x * 0.19))) / 2.15;
		vec2 cell = floor(grid);
		float flower = step(0.77, fract(dot(cell, vec2(0.318, 0.472))));
		vec2 tile = mix(vec2(5.0, 399.0), vec2(272.0, 399.0), flower);
		vec4 pad = textureGrad(field, (tile + fract(grid) * vec2(116.0, 101.0)) / 1024.0,
			dFdx(grid) * vec2(0.1133, 0.0986), dFdy(grid) * vec2(0.1133, 0.0986));
		lilies = smoothstep(-0.55, 0.18, drift) * pool * smoothstep(0.25, 0.61, pad.a);
		water = mix(water, pad.rgb * vec3(1.12, 1.44, 0.98), lilies);
	}
	ALBEDO = water * (1.0 - 0.55 * night);
	// The sun breaks into sparks on the near waves and into a soft path further out.
	ROUGHNESS = mix(mix(mix(mix(0.16, 0.42, far), 0.45, rain * 0.6), 0.85, foam), 0.84, lilies);
	SPECULAR = mix(0.5, 0.2, max(foam, lilies));
}
