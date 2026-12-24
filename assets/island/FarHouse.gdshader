shader_type spatial;
// The light copy of a building. It vanishes where the real one is drawn.
// UV2: the place of the building. COLOR: its shade, and in a the distance of the real one in km.
render_mode diffuse_lambert, specular_disabled;

uniform sampler2D paint : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D stone : source_color, filter_linear_mipmap, repeat_disable;
varying vec3 place;
varying vec3 face;
uniform float share = 1.0;  // of that distance at this quality, see island.gd

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	face = NORMAL;
	bool real = distance(UV2, CAMERA_POSITION_WORLD.xz) < COLOR.a * 1000.0 * share;
	vec4 seen = MODELVIEW_MATRIX * vec4(real ? vec3(0.0) : VERTEX, 1.0);
	POSITION = PROJECTION_MATRIX * seen;
	// For a few metres the real house and this copy are both there. The copy lies 2 m deeper, so they never flicker.
	vec4 deeper = PROJECTION_MATRIX * vec4(seen.xy, seen.z - 2.0, 1.0);
	POSITION.z = deeper.z / deeper.w * POSITION.w;
}

void fragment() {
	if (UV.x < -1.5) {
		float across = abs(face.z) > abs(face.x) ? place.x : place.z;
		vec2 uv = vec2(across,place.y) / 4.0;
		ALBEDO = textureGrad(stone, (vec2(1552.0,1040.0) + fract(uv) * 480.0) / 2048.0,
			dFdx(uv) * .234375, dFdy(uv) * .234375).rgb;
	} else {
		ALBEDO = (UV.x < 0.0 ? vec3(1.0) : texture(paint, UV).rgb) * COLOR.rgb;
	}
}
