shader_type spatial;

// Only the occupied vehicle opens its painted driver windows.
uniform sampler2D paint : source_color, filter_linear_mipmap;
uniform sampler2D rma : filter_linear_mipmap;
uniform vec3 lower;
uniform vec3 upper;
varying vec3 local;

void vertex() {
	local = VERTEX;
}

void fragment() {
	if (local.y > lower.y && local.y < upper.y && local.z > upper.z) {
		discard;
	}
	ALBEDO = texture(paint,UV).rgb;
	vec3 surface = texture(rma,UV).rgb;
	ROUGHNESS = surface.r;
	METALLIC = surface.g;
}
