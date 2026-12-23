shader_type spatial;
// Simple far trees. They vanish where the real tree is drawn.
render_mode diffuse_lambert;

uniform float reach = 120.0;

void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	if (distance(at.xz, CAMERA_POSITION_WORLD.xz) < reach) VERTEX = vec3(0.0);
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
