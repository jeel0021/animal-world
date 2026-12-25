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
	// A copy without a real house stays where it is, or it would hide whoever stands in front of it.
	if (COLOR.a > 0.0) {
		vec4 deeper = PROJECTION_MATRIX * vec4(seen.xy, seen.z - 2.0, 1.0);
		POSITION.z = deeper.z / deeper.w * POSITION.w;
	}
}

void fragment() {
	bool inside_wall = distance(place.xz,vec2(32.0,-23.0)) < 227.0;
	if (UV.x < -1.5 || (inside_wall && UV.x < 0.0)) {
		float across = abs(face.z) > abs(face.x) ? place.x : place.z;
		vec2 uv = (abs(face.y)<.67 ? vec2(across,place.y) : place.xz) / 4.0;
		vec3 stone_col = textureGrad(stone, (vec2(1552.0,1040.0) + fract(uv) * 480.0) / 2048.0,
			dFdx(uv) * .234375, dFdy(uv) * .234375).rgb;
		ALBEDO = mix(stone_col, vec3(0.32, 0.23, 0.14), UV.x < -1.5 ? 0.35 : 0.0);
	} else {
		vec3 baked = UV.x < 0.0 ? vec3(1.0) : texture(paint, UV).rgb;
		// Tiled slopes: courses of clay tiles, fading out before they are thinner than a pixel.
		if (UV.x >= 0.0 && face.y > 0.5 && face.y < 0.95 && baked.r > baked.b * 2.2) {
			float across = abs(face.z) > abs(face.x) ? place.x : place.z;
			vec2 tile = vec2(across / 0.24, place.y / 0.19);
			vec2 fine = 1.0 - smoothstep(0.25, 0.9, fwidth(tile));
			float shade = 1.0 - fine.y * 0.42 * smoothstep(0.55, 1.0, fract(tile.y)) - fine.x * 0.24 * (0.5 + 0.5 * cos(tile.x * TAU));
			float old = 0.5 + 0.3 * sin(across * 1.7 + place.y * 2.3) + 0.2 * sin(across * 4.1 - place.y * 5.7);
			baked *= shade * mix(0.68, 0.94, old);
		}
		ALBEDO = baked * COLOR.rgb;
	}
}
