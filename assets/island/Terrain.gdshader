shader_type spatial;
// The ground of the island. The height map lifts a flat grid, the surface map says what lies at every 10 m.
render_mode diffuse_lambert;

global uniform float monsoon_wetness;
uniform sampler2D paint : source_color, repeat_disable, filter_linear_mipmap;
uniform sampler2D heights : filter_nearest, repeat_disable;
uniform sampler2D surfaces : filter_nearest, repeat_disable;
uniform sampler2D waves : filter_linear_mipmap, repeat_enable;  // the same noise as the water
uniform vec4 frame;  // origin x and z, step, and 1 for the far mesh
uniform vec4 hole;  // the far mesh sinks where near tiles lie
uniform float size[16];  // metres one picture covers
uniform vec3 mean[16] : source_color;  // its average colour, for far away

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

vec3 coat(int kind, vec2 uv, vec2 dx, vec2 dy, float near) {
	if (near <= 0.0) return mean[kind];
	if (kind == 10 || kind == 11) {
		// Laid by hand: the rows bend gently and never make a straight grid.
		uv += vec2(0.55 * sin(uv.y * 0.21 + sin(uv.x * 0.09)), 0.55 * sin(uv.x * 0.17 + cos(uv.y * 0.07)));
	}
	float k = 1.0 / size[kind];
	return mix(mean[kind], sheet_coat(kind, uv * k, dx * k, dy * k), near);
}

// Surface IDs follow SURFACES in scripts/world/island.py.
float green_cover(int kind) {
	return (kind == 0 || kind == 2 || kind == 5 || (kind >= 13 && kind <= 15)) ? 1.0 : 0.0;
}

float stone_cover(int kind) {
	return (kind == 4 || kind == 6 || (kind >= 9 && kind <= 11)) ? 1.0 : 0.0;
}

float relief(vec3 color, int kind) {
	vec3 luma = vec3(0.2126, 0.7152, 0.0722);
	float average = dot(mean[kind], luma);
	return clamp(dot(color, luma) / max(average, 0.02) - 1.0, -0.65, 0.65);
}

void fragment() {
	vec2 g = (place.xz - frame.xy) / frame.z;
	// Warp the sample grid in world space so borders cross tile seams in a wide 1-3 m broken band.
	vec2 ground = place.xz;
	g += 0.34 * sin(vec2(dot(ground, vec2(0.13, 0.19)), dot(ground, vec2(0.17, -0.11))));
	g += 0.16 * sin(vec2(dot(ground, vec2(0.81, -0.64)), dot(ground, vec2(0.67, 0.88))));
	vec2 c = floor(g);
	vec2 f = smoothstep(0.02, 0.98, g - c);
	float near = (1.0 - frame.w) * clamp(1.6 - length(VERTEX) / 170.0, 0.0, 1.0);
	vec3 side = abs(facing);
	vec3 dx = dFdx(place), dy = dFdy(place);
	bool flat_ = side.y > 0.72;
	bool east = side.x > side.z;
	vec2 uv = flat_ ? place.xz : (east ? place.zy : place.xy) * vec2(1.0, -1.0);
	vec2 ux = flat_ ? dx.xz : (east ? dx.zy : dx.xy) * vec2(1.0, -1.0);
	vec2 uy = flat_ ? dy.xz : (east ? dy.zy : dy.xy) * vec2(1.0, -1.0);
	ivec2 i = ivec2(c);
	int a = surface(i), b = surface(i + ivec2(1, 0)), d = surface(i + ivec2(0, 1)), e = surface(i + ivec2(1, 1));
	vec3 col;
	float green_amt;
	float soil_amt;
	float crop_amt;
	float sand_amt;
	if (a == b && a == d && a == e) {
		col = coat(a, uv, ux, uy, near);
		green_amt = green_cover(a);
		soil_amt = (a == 3 || a == 7) ? 1.0 : 0.0;
		sand_amt = a == 1 ? 1.0 : 0.0;
		crop_amt = (a == 12 || a == 13 || a == 14) ? 1.0 : 0.0;
	} else {
		vec4 w = vec4((1.0 - f.x) * (1.0 - f.y), f.x * (1.0 - f.y), (1.0 - f.x) * f.y, f.x * f.y);
		if (b == a) { w.x += w.y; w.y = 0.0; }
		if (d == a) { w.x += w.z; w.z = 0.0; } else if (d == b) { w.y += w.z; w.z = 0.0; }
		if (e == a) { w.x += w.w; w.w = 0.0; } else if (e == b) { w.y += w.w; w.w = 0.0; } else if (e == d) { w.z += w.w; w.w = 0.0; }
		vec3 ca = w.x > 0.0 ? coat(a, uv, ux, uy, near) : mean[a];
		vec3 cb = w.y > 0.0 ? coat(b, uv, ux, uy, near) : mean[b];
		vec3 cd = w.z > 0.0 ? coat(d, uv, ux, uy, near) : mean[d];
		vec3 ce = w.w > 0.0 ? coat(e, uv, ux, uy, near) : mean[e];

		// Relative brightness lets raised detail win locally without favoring a lighter material.
		vec4 detail = vec4(relief(ca, a), relief(cb, b), relief(cd, d), relief(ce, e));
		w *= 0.65 + w + 0.85 * detail;
		w /= dot(w, vec4(1.0));
		col = w.x * ca + w.y * cb + w.z * cd + w.w * ce;

		float greens = dot(w, vec4(green_cover(a), green_cover(b), green_cover(d), green_cover(e)));
		float stones = dot(w, vec4(stone_cover(a), stone_cover(b), stone_cover(d), stone_cover(e)));
		float worn = 0.35 * smoothstep(0.12, 0.52, min(greens, stones));
		if (worn > 0.0) {
			col = mix(col, coat(7, uv, ux, uy, near), worn);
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

	// Calm overly bright/neon grass and crop, then shift cool green -> warm yellow-green.
	float luma = dot(col, vec3(0.2126, 0.7152, 0.0722));
	float calm = clamp(green_amt * 0.18 + crop_amt * 0.24, 0.0, 0.30);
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
	ROUGHNESS = mix(mix(0.95, 0.45, damp), 0.6, monsoon_wetness);
	SPECULAR = 0.25;
}
