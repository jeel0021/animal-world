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
	bool inside_wall = distance(place.xz,vec2(32.0,-23.0)) < 227.0;
	if (UV.x < -1.5 || (inside_wall && UV.x < 0.0)) {
		float across = abs(face.z) > abs(face.x) ? place.x : place.z;
		bool plaster = UV.x < -2.5 && abs(face.y)<.67;
		vec2 uv = (abs(face.y)<.67 ? vec2(across,place.y) : place.xz) / 4.0;
		vec2 tile = plaster ? vec2(528.0,1040.0) : vec2(1552.0,1040.0);
		vec3 tex = textureGrad(stone, (tile + fract(uv) * 480.0) / 2048.0,
			dFdx(uv) * .234375, dFdy(uv) * .234375).rgb;
		if (plaster) {
			vec2 finish_uv = vec2(across,place.y) / 1.6;
			float grain = textureGrad(stone, (vec2(528.0,1040.0) + fract(finish_uv)*480.0)/2048.0,
				dFdx(finish_uv)*.234375, dFdy(finish_uv)*.234375).r;
			float joint = smoothstep(.026,.065,abs(fract(place.y / 2.9 + .29) - .5));
			ALBEDO = COLOR.rgb*(.55+.52*tex.r+.24*grain)*mix(.82,1.0,joint);
		} else {
			ALBEDO = tex;
		}
	} else {
		bool terrace = UV.y > 1.5 && UV.x >= 0.0;
		vec2 uv = vec2(UV.x, terrace ? mod(UV.y, 2.0) : UV.y);
		vec3 baked = UV.x < 0.0 ? vec3(1.0) : texture(paint, uv).rgb;
		if (terrace && abs(face.y) < 0.6) {
			int palette = int(UV.y * .5) - 1;
			vec3 paint_tint = palette == 0 ? vec3(.91,.80,.63)
				: palette == 1 ? vec3(.82,.58,.31)
				: palette == 2 ? vec3(.89,.64,.57) : vec3(.62,.72,.75);
			float value = dot(baked, vec3(.24,.65,.11));
			float plaster = smoothstep(.22,.70,value) * .65;
			vec2 grain_uv = vec2(abs(face.z)>abs(face.x)?place.x:place.z,place.y) / 1.9;
			vec3 grain = textureGrad(stone, (vec2(528.0,1040.0) + fract(grain_uv)*480.0)/2048.0,
				dFdx(grain_uv)*.234375,dFdy(grain_uv)*.234375).rgb;
			baked = mix(baked,paint_tint*(.39+.68*value),plaster) * (.93 + .13*grain.r);
			ALBEDO = baked;
		} else if (terrace) {
			vec2 roof_uv = place.xz / 3.1;
			float grain = textureGrad(stone, (vec2(528.0,1040.0) + fract(roof_uv)*480.0)/2048.0,
				dFdx(roof_uv)*.234375, dFdy(roof_uv)*.234375).r;
			ALBEDO = baked * COLOR.rgb * (.76 + .47*grain);
		} else {
			ALBEDO = baked * COLOR.rgb;
		}
	}
}
