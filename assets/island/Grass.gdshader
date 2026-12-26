shader_type spatial;
// Blades without a picture: thin at any distance and cheap. UV: how far up the blade, and its own shade. UV2.x: 1 on an ear of grain.
// The instance colour is the ground under the clump. Every blade starts in it, so the grass grows out of the land without a line.
render_mode cull_disabled, diffuse_lambert, specular_disabled, shadows_disabled;

global uniform vec2 monsoon_wind;
uniform vec2 viewer;
uniform float range = 20.0;
uniform float inner = 0.0;  // the broad far blades begin here
uniform vec3 tip : source_color = vec3(0.70, 0.78, 0.38);
uniform vec3 ear : source_color = vec3(0.90, 0.72, 0.36);
varying vec3 shade;

void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	float up = UV.x;
	// Every clump sinks into the ground at its own distance, so the field thins out and never ends in a ring.
	float away = distance(at.xz, viewer);
	float last = range * (0.66 + 0.34 * fract(sin(dot(at.xz, vec2(12.9898, 78.233))) * 43758.5453));
	float grown = (1.0 - smoothstep(last * 0.7, last, away)) * (inner > 0.0 ? smoothstep(inner, inner * 1.7, away) : 1.0);
	VERTEX.y = VERTEX.y * grown - 0.03;
	float gust = sin(TIME * 1.7 + dot(at.xz, vec2(0.19, 0.13)) + UV.y * 2.0);
	vec2 sway = (monsoon_wind * 0.05 + vec2(gust, sin(TIME * 1.3 + at.x * 0.13)) * 0.02) * up * up;
	VERTEX += vec3(sway.x, 0.0, sway.y) * mat3(MODEL_MATRIX);
	vec3 top = mix(tip, ear, UV2.x) * (0.78 + 0.34 * UV.y);
	// Far off the roots follow the land, which turns to the colour of the tips there, and the single blade stands out less.
	float far = smoothstep(7.0, 45.0, away);
	vec3 root = mix(COLOR.rgb, tip, 0.27 * far + 0.12 * step(0.001, inner));
	shade = mix(root, top, up * (0.6 + 0.35 * grown) * (1.0 - 0.45 * far));
	NORMAL = normalize(vec3(0.0, 1.0, 0.0) * mat3(MODEL_MATRIX));  // lit like the ground it stands on
}

void fragment() {
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	ALBEDO = shade;
	ROUGHNESS = 0.95;
}
