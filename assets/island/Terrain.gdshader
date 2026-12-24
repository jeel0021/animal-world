shader_type spatial;
// The ground of the island. The height map lifts a flat grid, the surface map says what lies at every 10 m.
render_mode diffuse_lambert;

global uniform float monsoon_wetness;
uniform sampler2D paint : source_color, repeat_disable, filter_linear_mipmap;
uniform sampler2D heights : filter_nearest, repeat_disable;
uniform sampler2D surfaces : filter_nearest, repeat_disable;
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
	float hold = min(1.0, 8.0 / max(fast, 0.001));
	return textureGrad(paint, (vec2(ivec2(kind % 4, kind / 4)) * 512.0 + 16.0) / 2048.0 + fract(uv) * scale, dx * hold, dy * hold).rgb;
}

vec3 coat(int kind, vec2 uv, vec2 dx, vec2 dy, float near) {
	if (near <= 0.0) return mean[kind];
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
	// Warp the sample grid in world space so the border crosses tile seams continuously.
	vec2 ground = place.xz;
	g += 0.26 * sin(vec2(dot(ground, vec2(0.13, 0.19)), dot(ground, vec2(0.17, -0.11))));
	g += 0.12 * sin(vec2(dot(ground, vec2(0.81, -0.64)), dot(ground, vec2(0.67, 0.88))));
	vec2 c = floor(g);
	vec2 f = smoothstep(0.06, 0.94, g - c);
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
	if (a == b && a == d && a == e) {
		col = coat(a, uv, ux, uy, near);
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
		float worn = 0.65 * smoothstep(0.23, 0.49, min(greens, stones));
		if (worn > 0.0) {
			col = mix(col, coat(7, uv, ux, uy, near), worn);
		}
	}
	float patch_ = 0.5 + 0.25 * sin(place.x * 0.043 + sin(place.z * 0.031) * 2.0) * sin(place.z * 0.037) + 0.25 * sin(place.x * 0.0093 + 1.3 * sin(place.z * 0.0071)) * sin(place.z * 0.0117 + place.x * 0.004);
	col *= mix(vec3(0.94, 0.80, 0.74), vec3(1.02, 1.0, 1.0), patch_);
	ALBEDO = col * (1.0 - 0.28 * monsoon_wetness);
	ROUGHNESS = mix(0.95, 0.6, monsoon_wetness);
	SPECULAR = 0.25;
}
