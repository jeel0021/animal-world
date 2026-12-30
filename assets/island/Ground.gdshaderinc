// The paint of the open ground, for the land itself and for everything that must run into it without a line.
uniform sampler2D surfaces : filter_nearest, repeat_disable;
uniform sampler2D ground_relief : filter_linear_mipmap, repeat_disable;
uniform vec4 frame;  // origin x and z, step, and 1 for the far mesh
uniform float size[16];  // metres one picture covers
uniform bool cheap_ground = false;

int surface(ivec2 c) {
	return int(texelFetch(surfaces, clamp(c, ivec2(0), textureSize(surfaces, 0) - 1), 0).r * 255.0 + 0.5) & 127;  // the top bit marks the lake
}

// One surface from the sheet of 4 x 4, repeated without a visible join. dx, dy: how fast uv changes on the screen.
vec3 sheet_coat(int kind, vec2 uv, vec2 dx, vec2 dy) {
	vec2 scale = vec2(480.0 / 2048.0);
	dx *= scale;
	dy *= scale;
	float fast = max(length(dx), length(dy)) * 2048.0;  // stop at the third mip, the rim is not wider
	float hold = min(1.0, (kind == 10 || kind == 11 ? 12.0 : 8.0) / max(fast, 0.001));
	// Fine stones are thinner than a pixel far away. Go over to their average colour, or they flicker.
	float seen = kind == 10 || kind == 11 ? 1.0 - 0.85 * smoothstep(24.0, 110.0, fast) : 1.0;
	vec3 close = textureGrad(paint, (vec2(ivec2(kind % 4, kind / 4)) * 512.0 + 16.0) / 2048.0 + fract(uv) * scale, dx * hold, dy * hold).rgb;
	return mix(mean[kind], close, seen);
}

vec3 laid(int kind, vec2 uv, vec2 dx, vec2 dy, float near) {
	if (near <= 0.0) return mean[kind];
	if (kind == 10 || kind == 11) {
		// Laid by hand: the rows bend gently and never make a straight grid.
		uv += vec2(0.55 * sin(uv.y * 0.21 + sin(uv.x * 0.09)), 0.55 * sin(uv.x * 0.17 + cos(uv.y * 0.07)));
	}
	float k = 1.0 / size[kind];
	return mix(mean[kind], sheet_coat(kind, uv * k, dx * k, dy * k), near);
}

// A picture laid on a steep face from the sides, so it is not drawn out into streaks.
vec3 cliff_coat(int kind, vec3 place, vec3 facing, vec3 dx, vec3 dy, float metres) {
	vec2 w = facing.xz * facing.xz + 0.02;
	w = w * w;
	w /= w.x + w.y;
	float k = 1.0 / metres;
	vec3 col = vec3(0.0);
	if (w.x > 0.22) col += w.x * sheet_coat(kind, vec2(place.z, -place.y) * k, vec2(dx.z, -dx.y) * k, vec2(dy.z, -dy.y) * k);
	if (w.y > 0.22) col += w.y * sheet_coat(kind, vec2(place.x, -place.y) * k, vec2(dx.x, -dx.y) * k, vec2(dy.x, -dy.y) * k);
	return col / (step(0.22, w.x) * w.x + step(0.22, w.y) * w.y);
}

// The soil picture is a ploughed field with straight furrows. Bare earth on a hill is loose gravel instead.
int natural(int kind, float height) {
	return kind == 7 && height > 8.0 ? 6 : kind;
}

// Average colour of a surface on Low. Stone is warm and sunlit, not slate.
vec3 tone(int kind) {
	return kind == 4 || kind == 6 ? mean[kind] * vec3(1.18, 1.08, 0.88) : mean[kind];
}

// Random patches that never come round again, unlike waves. 0 to 1.
float spot(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	vec4 h = fract(vec4(i.x, i.x + 1.0, i.x, i.x + 1.0) * 0.1031 + vec4(i.y, i.y, i.y + 1.0, i.y + 1.0) * 0.11369);
	h *= h + 33.33;
	h = fract(h * (h + h));
	return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}

// Surface IDs follow SURFACES in scripts/world/island.py.
float green_cover(int kind) {
	return (kind == 0 || kind == 2 || kind == 5 || (kind >= 13 && kind <= 15)) ? 1.0 : 0.0;
}

float stone_cover(int kind) {
	return (kind == 4 || kind == 6 || (kind >= 9 && kind <= 11)) ? 1.0 : 0.0;
}

// Fresh sunlit green, as in the painting of the island.
vec3 lush(vec3 color, float green) {
	float luma = dot(color, vec3(0.2126, 0.7152, 0.0722));
	color = max(mix(vec3(luma), color, 1.0 + 0.05 * green), vec3(0.0));
	return color * mix(vec3(1.03), vec3(1.02, 1.03, 0.93), green);
}

float relief(vec3 color, int kind) {
	vec3 luma = vec3(0.2126, 0.7152, 0.0722);
	float average = dot(mean[kind], luma);
	return clamp(dot(color, luma) / max(average, 0.02) - 1.0, -0.65, 0.65);
}

// place: point in the world, dx, dy: how fast it changes on the screen, near: 0 for the average colours of far land,
// away: metres from the eye.
vec3 ground_colour(vec3 place, vec3 facing, vec3 dx, vec3 dy, float near, float away, out vec3 detail_normal, out float detail_rough) {
	detail_normal = vec3(0.0, 1.0, 0.0);
	detail_rough = 0.9;
	if (cheap_ground) {
		vec2 ground = place.xz + 2.8 * sin(place.zx * vec2(0.035, 0.041));
		vec2 ground_dx = dFdx(ground);
		vec2 ground_dy = dFdy(ground);
		vec2 grid = (ground - frame.xy) / frame.z;
		ivec2 cell = ivec2(floor(grid));
		int kind = natural(surface(cell), place.y);
		vec2 blend = smoothstep(vec2(0.15), vec2(0.85), fract(grid));
		// The same footprint and capped mip as the colour sample: one relief read near the eye.
		if (near > 0.0 && away < 38.0 && facing.y > 0.80) {
			float k = 1.0 / size[kind];
			vec2 uv = ground * k;
			vec2 scale = vec2(240.0 / 1024.0);
			vec2 ux = ground_dx * k * scale;
			vec2 uy = ground_dy * k * scale;
			float fast = max(length(ux), length(uy)) * 1024.0;
			float hold = min(1.0, 8.0 / max(fast, 0.001));
			vec4 relief_tex = textureGrad(ground_relief,
				(vec2(ivec2(kind % 4, kind / 4)) * 256.0 + 8.0) / 1024.0 + fract(uv) * scale,
				ux * hold, uy * hold);
			float fade = (1.0 - smoothstep(22.0, 38.0, away)) * near;
			vec2 slope = (relief_tex.rg * 2.0 - 1.0) * fade;
			detail_normal = normalize(vec3(slope.x, 1.0, slope.y));
			detail_rough = mix(0.9, relief_tex.a, fade);
			// Height moves the cell edge in opposite directions around its center.
			vec2 edge = fract(grid) + vec2((relief_tex.b - 0.5) * 0.27);
			blend = smoothstep(vec2(0.15), vec2(0.85), edge);
		}
		vec3 col = mix(mix(tone(kind), tone(natural(surface(cell + ivec2(1, 0)), place.y)), blend.x),
			mix(tone(natural(surface(cell + ivec2(0, 1)), place.y)), tone(natural(surface(cell + ivec2(1, 1)), place.y)), blend.x), blend.y);
		// The colours of the cells run softly into each other. A picture only adds its light and dark, so no square shows.
		float weight = 0.85 * near * smoothstep(0.70, 0.86, facing.y) * (kind == 7 || kind >= 12 ? 0.25 : 1.0);
		if (weight > 0.0) {
			vec3 luma = vec3(0.2126, 0.7152, 0.0722);
			float detail = dot(laid(kind, ground, ground_dx, ground_dy, near), luma) / max(dot(mean[kind], luma), 0.02);
			col *= mix(1.0, clamp(detail, 0.5, 1.6), weight);
		}
		// Uneven ground: clumps a few steps wide, dry or damp patches many steps wide.
		vec2 turned = vec2(place.x * 0.80 - place.z * 0.60, place.x * 0.60 + place.z * 0.80);
		float clump = spot(turned / 2.6);
		float patch_ = spot(place.xz / 11.0 + 7.3);
		float wide = spot(turned / 41.0 + 19.1);
		float fine_fade = 1.0 - smoothstep(40.0, 120.0, away);
		col *= 1.0 + (clump - 0.5) * 0.30 * fine_fade + (patch_ - 0.5) * 0.22;
		float dry = smoothstep(0.52, 0.80, 0.6 * wide + 0.4 * patch_);
		col = mix(col, col * vec3(1.30, 1.06, 0.72), dry * 0.55);
		col *= mix(vec3(1.0), vec3(0.80, 0.90, 0.84), smoothstep(0.55, 0.85, 1.0 - wide) * patch_);
		// A low steep bank: loose earth and pebbles with tufts hanging on. Only random patches, no waves and no
		// cell colours, so nothing runs down it in teeth or stripes.
		if (place.y <= 6.0 && facing.y < 0.97) {
			float bank = smoothstep(0.03, 0.12, 1.0 - facing.y + (clump - 0.5) * 0.05);
			vec3 shore = mix(mean[6] * vec3(0.95, 0.90, 0.80), mean[4] * vec3(1.05, 0.95, 0.80), patch_);
			shore *= 0.80 + 0.40 * clump;
			float tuft = smoothstep(0.50, 0.68, spot(turned / 5.0 + 3.1)) * smoothstep(-1.5, 2.5, place.y);
			shore = mix(shore, mean[0] * (0.75 + 0.45 * clump), tuft);
			shore *= mix(0.62, 1.0, smoothstep(-2.9, -2.0, place.y + (patch_ - 0.5)));  // wet at the waterline
			col = mix(col, shore, bank);
		}
		// Preserve the rocky silhouette and its broad colour changes with one atlas sample.
		if (place.y > 6.0 && facing.y < 0.93 && kind != 9 && kind != 10 && kind != 11) {
			float rock = smoothstep(0.07, 0.30, 1.0 - facing.y);
			bool east = abs(facing.x) > abs(facing.z);
			vec2 uv = east ? place.zy : place.xy;
			vec2 ux = east ? dx.zy : dx.xy;
			vec2 uy = east ? dy.zy : dy.xy;
			float gullies = sin(place.x * 0.085 + sin(place.z * 0.057) * 2.1) * sin(place.z * 0.073 - place.y * 0.052);
			float strata = 0.5 + 0.5 * sin(place.y * (0.26 + 0.07 * gullies) + sin(place.x * 0.14 + place.z * 0.09) * 2.3);
			float shelf = smoothstep(0.68, 0.92, strata) * smoothstep(0.56, 0.80, facing.y);
			vec2 rock_uv = uv / 19.0 + vec2(spot(uv / 23.0), spot(uv / 31.0 + 4.7)) * 0.35;
			vec3 stone = mix(mean[4], sheet_coat(4, rock_uv, ux / 19.0, uy / 19.0), 0.78);
			stone *= mix(vec3(0.76, 0.78, 0.74), vec3(1.30, 1.13, 0.91), strata);
			stone *= 1.0 - 0.19 * smoothstep(0.35, 0.82, gullies);
			stone *= 0.72 + 0.56 * mix(patch_, clump, 0.4);  // broken faces: no two stretches alike
			// Green lies on the shoulders in broad uneven patches.
			float patchy = 0.5 + 0.5 * sin(place.x * 0.061 + sin(place.z * 0.047) * 2.1) * sin(place.z * 0.053 + sin(place.y * 0.09));
			float moss = smoothstep(0.50, 0.84, facing.y) * smoothstep(0.25, 0.70, patchy);
			stone = mix(stone, mean[0] * vec3(1.05, 1.18, 0.70), max(moss * 0.75, shelf * 0.32));
			col = mix(col, stone, rock);
		}
		return lush(col, green_cover(kind));
	}
	vec2 g = (place.xz - frame.xy) / frame.z;
	// Warp the sample grid in world space so borders cross tile seams in a wide 1-3 m broken band.
	vec2 ground = place.xz;
	g += 0.34 * sin(vec2(dot(ground, vec2(0.13, 0.19)), dot(ground, vec2(0.17, -0.11))));
	g += 0.16 * sin(vec2(dot(ground, vec2(0.81, -0.64)), dot(ground, vec2(0.67, 0.88))));
	vec2 c = floor(g);
	vec2 f = smoothstep(0.02, 0.98, g - c);
	vec3 side = abs(facing);
	bool flat_ = side.y > 0.72;
	bool east = side.x > side.z;
	vec2 uv = flat_ ? place.xz : (east ? place.zy : place.xy) * vec2(1.0, -1.0);
	vec2 ux = flat_ ? dx.xz : (east ? dx.zy : dx.xy) * vec2(1.0, -1.0);
	vec2 uy = flat_ ? dy.xz : (east ? dy.zy : dy.xy) * vec2(1.0, -1.0);
	ivec2 i = ivec2(c);
	int a = natural(surface(i), place.y), b = natural(surface(i + ivec2(1, 0)), place.y), d = natural(surface(i + ivec2(0, 1)), place.y), e = natural(surface(i + ivec2(1, 1)), place.y);
	vec3 col;
	float green_amt;
	float soil_amt;
	float crop_amt;
	float sand_amt;
	if (a == b && a == d && a == e) {
		col = laid(a, uv, ux, uy, near);
		green_amt = green_cover(a);
		soil_amt = (a == 3 || a == 7) ? 1.0 : 0.0;
		sand_amt = a == 1 ? 1.0 : 0.0;
		crop_amt = (a == 12 || a == 13 || a == 14) ? 1.0 : 0.0;
	} else {
		vec4 w = vec4((1.0 - f.x) * (1.0 - f.y), f.x * (1.0 - f.y), (1.0 - f.x) * f.y, f.x * f.y);
		if (b == a) { w.x += w.y; w.y = 0.0; }
		if (d == a) { w.x += w.z; w.z = 0.0; } else if (d == b) { w.y += w.z; w.z = 0.0; }
		if (e == a) { w.x += w.w; w.w = 0.0; } else if (e == b) { w.y += w.w; w.w = 0.0; } else if (e == d) { w.z += w.w; w.w = 0.0; }
		vec3 ca = w.x > 0.0 ? laid(a, uv, ux, uy, near) : mean[a];
		vec3 cb = w.y > 0.0 ? laid(b, uv, ux, uy, near) : mean[b];
		vec3 cd = w.z > 0.0 ? laid(d, uv, ux, uy, near) : mean[d];
		vec3 ce = w.w > 0.0 ? laid(e, uv, ux, uy, near) : mean[e];

		// Relative brightness lets raised detail win locally without favoring a lighter material.
		vec4 detail = vec4(relief(ca, a), relief(cb, b), relief(cd, d), relief(ce, e));
		w *= 0.65 + w + 0.85 * detail;
		w /= dot(w, vec4(1.0));
		col = w.x * ca + w.y * cb + w.z * cd + w.w * ce;

		float greens = dot(w, vec4(green_cover(a), green_cover(b), green_cover(d), green_cover(e)));
		float stones = dot(w, vec4(stone_cover(a), stone_cover(b), stone_cover(d), stone_cover(e)));
		float worn = 0.35 * smoothstep(0.12, 0.52, min(greens, stones));
		if (worn > 0.0) {
			col = mix(col, laid(7, uv, ux, uy, near), worn);
		}
		green_amt = greens * (1.0 - worn);
		vec4 soil_mask = vec4(
			(a == 3 || a == 7) ? 1.0 : 0.0,
			(b == 3 || b == 7) ? 1.0 : 0.0,
			(d == 3 || d == 7) ? 1.0 : 0.0,
			(e == 3 || e == 7) ? 1.0 : 0.0
		);
		soil_amt = clamp(dot(w, soil_mask) + worn, 0.0, 1.0);
		sand_amt = dot(w, vec4(a == 1 ? 1.0 : 0.0, b == 1 ? 1.0 : 0.0, d == 1 ? 1.0 : 0.0, e == 1 ? 1.0 : 0.0)) * (1.0 - worn);
		vec4 crop_mask = vec4(
			(a == 12 || a == 13 || a == 14) ? 1.0 : 0.0,
			(b == 12 || b == 13 || b == 14) ? 1.0 : 0.0,
			(d == 12 || d == 13 || d == 14) ? 1.0 : 0.0,
			(e == 12 || e == 13 || e == 14) ? 1.0 : 0.0
		);
		crop_amt = dot(w, crop_mask) * (1.0 - worn);
	}
	// Slow 15-120 m hue and brightness gradients so large fields and soil never read flat.
	float wave_mid = 0.5 + 0.5 * sin(place.x * 0.11 + sin(place.z * 0.07) * 1.6) * cos(place.z * 0.093 - place.x * 0.041);
	float wave_far = 0.5 + 0.5 * sin(place.x * 0.027 + cos(place.z * 0.019) * 1.8) * sin(place.z * 0.023 + place.x * 0.013);
	float grad = mix(wave_mid, wave_far, 0.55);
	float height_f = clamp(place.y / 65.0, 0.0, 1.0);
	float slope_f = clamp((1.0 - facing.y) * 2.8, 0.0, 1.0);
	// Mountain sides: rock seen from the side it faces, in two sizes, with moss on its
	// shoulders, rubble below the walls and grass on the benches.
	if (place.y > 6.0 && facing.y < 0.93 && (a == 0 || a == 2 || a == 4 || a == 5 || a == 6 || a == 7 || (a == 1 && facing.y < 0.82))) {
		float wander = 0.5 * sin(place.x * 0.043 + sin(place.z * 0.029) * 2.3 + sin(place.y * 0.11))
			+ 0.5 * sin(place.z * 0.057 - place.x * 0.021 + sin(place.y * 0.067 + place.x * 0.013) * 1.7);
		float fine = sin(place.x * 0.19 + sin(place.z * 0.13) * 1.9) * sin(place.z * 0.17 + sin(place.y * 0.23));
		float tilt = 1.0 - facing.y;
		float cliff = smoothstep(0.13, 0.30, tilt + 0.06 * wander + 0.04 * fine);
		float broken = smoothstep(0.05, 0.16, tilt + 0.05 * fine) * (1.0 - cliff);
		vec3 stone = cliff_coat(4, place, facing, dx, dy, 17.0);
		vec3 great = cliff_coat(4, place + vec3(31.0, 12.0, 7.0), facing, dx, dy, 61.0);
		float light = dot(great, vec3(0.333)) / max(dot(mean[4], vec3(0.333)), 0.05);
		stone *= clamp(0.35 + 0.68 * light, 0.55, 1.45);   // the big cracks and faces of the wall
		stone *= mix(vec3(0.90, 0.93, 1.00), vec3(1.34, 1.14, 0.90), smoothstep(-0.5, 0.6, wander));
		float mossy = smoothstep(0.05, 0.55, -wander + 0.35 * fine + (facing.y - 0.62) * 1.6);
		if (mossy > 0.0) stone = mix(stone, cliff_coat(5, place, facing, dx, dy, 21.0) * vec3(1.02, 0.96, 0.80), mossy * 0.85);
		vec3 rubble = sheet_coat(6, place.xz / 9.0, dx.xz / 9.0, dy.xz / 9.0);
		vec3 turf = sheet_coat(0, place.xz / 6.0, dx.xz / 6.0, dy.xz / 6.0) * vec3(0.92, 0.82, 0.70);
		col = mix(col, mix(turf, rubble, smoothstep(-0.25, 0.35, wander + 0.4 * fine)), broken);
		col = mix(col, stone, cliff);
		green_amt *= 1.0 - max(cliff, broken);
		soil_amt *= 1.0 - max(cliff, broken);
	}

	// Calm overly bright/neon grass and crop, then shift cool green -> warm yellow-green.
	float luma = dot(col, vec3(0.2126, 0.7152, 0.0722));
	float calm = clamp(crop_amt * 0.16, 0.0, 0.20);
	col = mix(col, vec3(luma), calm);
	vec3 green_shift = mix(vec3(0.88, 0.99, 0.96), vec3(1.06, 1.02, 0.84), grad);
	col *= mix(vec3(1.0), green_shift, clamp(green_amt + crop_amt * 0.5, 0.0, 1.0));

	// Shift soil slowly between ochre and red-brown.
	vec3 soil_shift = mix(vec3(1.06, 0.97, 0.82), vec3(0.96, 0.80, 0.72), grad);
	col *= mix(vec3(1.0), soil_shift, soil_amt);

	// Beach sand is pale and cream, not orange.
	col *= mix(vec3(1.0), mix(vec3(1.02, 1.03, 1.18), vec3(1.0, 1.04, 1.32), grad), sand_amt);

	// Subtle relief by height and slope.
	col *= mix(0.95, 1.06, height_f) * mix(1.0, 0.88, slope_f);
	float patch_ = 0.5 + 0.25 * sin(place.x * 0.043 + sin(place.z * 0.031) * 2.0) * sin(place.z * 0.037) + 0.25 * sin(place.x * 0.0093 + 1.3 * sin(place.z * 0.0071)) * sin(place.z * 0.0117 + place.x * 0.004);
	col *= mix(vec3(0.94, 0.84, 0.78), vec3(1.02, 1.0, 0.98), patch_);
	// Where the blades of world/grass.gd thin out, the land takes over the colour of their tips and their loose clumps.
	float blades = smoothstep(7.0, 45.0, away);
	float ripe = clamp(crop_amt - green_amt, 0.0, 1.0);
	float clumps = sin(place.x * 2.3 + sin(place.z * 1.7) * 1.4) * sin(place.z * 2.9 + sin(place.x * 1.3) * 1.6) + 0.6 * sin(place.x * 5.9 + place.z * 2.1) * sin(place.z * 6.7 - place.x * 1.9);
	clumps *= 1.0 - smoothstep(45.0, 130.0, away);
	vec3 tips = mix(vec3(0.51, 0.63, 0.14), vec3(0.72, 0.50, 0.12), ripe);
	col = mix(col, tips, clamp(green_amt + ripe, 0.0, 1.0) * blades * (0.27 + 0.10 * clumps));
	return lush(col, green_amt);
}

vec3 ground_colour(vec3 place, vec3 facing, vec3 dx, vec3 dy, float near, float away) {
	vec3 unused_normal;
	float unused_rough;
	return ground_colour(place, facing, dx, dy, near, away, unused_normal, unused_rough);
}
