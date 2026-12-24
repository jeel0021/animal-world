shader_type spatial;
render_mode depth_draw_never;

// Thin glass follows the original shell where the occupied cab has windows.
uniform vec3 lower;
uniform vec3 upper;
varying vec3 local;

void vertex() {
	local = VERTEX;
}

void fragment() {
	if (local.y <= lower.y || local.y >= upper.y || local.z <= upper.z) {
		discard;
	}
	ALBEDO = vec3(.31,.40,.43);
	ROUGHNESS = .15;
	SPECULAR = .4;
	ALPHA = .17;
}
