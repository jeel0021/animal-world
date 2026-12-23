shader_type spatial;
// The light copy of a building. It vanishes where the real one is drawn.
// UV2: the place of the building. COLOR: its shade, and in a the distance of the real one in km.
render_mode diffuse_lambert, specular_disabled;

uniform sampler2D paint : source_color, filter_linear_mipmap, repeat_disable;
uniform float share = 1.0;  // of that distance at this quality, see island.gd

void vertex() {
	if (distance(UV2, CAMERA_POSITION_WORLD.xz) < COLOR.a * 1000.0 * share) VERTEX = vec3(0.0);
}

void fragment() {
	ALBEDO = (UV.x < 0.0 ? vec3(1.0) : texture(paint, UV).rgb) * COLOR.rgb;
}
