shader_type spatial;
// The light copy of a building. It vanishes where the real one is drawn.
// UV2: the place of the building. COLOR: its shade, and in a the distance of the real one in km.
render_mode diffuse_lambert, specular_disabled;

uniform sampler2D paint : source_color, filter_linear_mipmap, repeat_disable;
uniform float share = 1.0;  // of that distance at this quality, see island.gd

void vertex() {
	bool real = distance(UV2, CAMERA_POSITION_WORLD.xz) < COLOR.a * 1000.0 * share;
	vec4 seen = MODELVIEW_MATRIX * vec4(real ? vec3(0.0) : VERTEX, 1.0);
	POSITION = PROJECTION_MATRIX * seen;
	// For a few metres the real house and this copy are both there. The copy lies 2 m deeper, so they never flicker.
	vec4 deeper = PROJECTION_MATRIX * vec4(seen.xy, seen.z - 2.0, 1.0);
	POSITION.z = deeper.z / deeper.w * POSITION.w;
}

void fragment() {
	ALBEDO = (UV.x < 0.0 ? vec3(1.0) : texture(paint, UV).rgb) * COLOR.rgb;
}
