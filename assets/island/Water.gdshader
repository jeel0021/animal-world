shader_type spatial;
// Sea, lake and streams. On steep streams it turns into white falling water.
render_mode diffuse_lambert, cull_disabled;

global uniform float monsoon_night;
uniform vec3 deep : source_color = vec3(0.02, 0.21, 0.36);
uniform vec3 pale : source_color = vec3(0.16, 0.52, 0.60);
uniform float flow = 0.0;

varying vec3 place;
varying float steep;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	steep = 1.0 - NORMAL.y;
}

void fragment() {
	vec2 p = place.xz;
	float t = TIME;
	float near = clamp(1.3 - length(VERTEX) / 260.0, 0.0, 1.0);
	float a = sin(p.x * 0.55 + t * 1.1 + sin(p.y * 0.23)) + sin(p.y * 0.71 - t * 0.9 + sin(p.x * 0.31) * 1.5) + 0.6 * sin((p.x + p.y) * 1.3 + t * 1.7);
	float b = sin(p.y * 0.62 + t * 0.8 + sin(p.x * 0.27)) + sin((p.x - p.y) * 0.83 + t * 1.3);
	vec3 up = normalize(vec3(a * 0.045 * near, 1.0, b * 0.045 * near));
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	vec3 col = mix(deep, pale, clamp(0.28 + 0.05 * a * near + rim * 0.6, 0.0, 1.0));
	if (flow > 0.5) {
		float run = sin(UV.y * 1.7 - t * 6.0 + sin(UV.x * 2.1) * 1.4) * sin(UV.x * 3.3 + sin(UV.y * 0.6 - t * 3.0));
		float white = clamp(steep * 7.0 - 0.4, 0.0, 1.0);
		col = mix(col, vec3(0.86, 0.93, 0.96), white * (0.72 + 0.28 * run) + 0.10 * smoothstep(0.5, 0.9, run));
	}
	ALBEDO = col * (1.0 - 0.55 * monsoon_night);
	ROUGHNESS = 0.22;
	SPECULAR = 0.5;
}
