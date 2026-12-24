uniform vec4 reserve = vec4(0.0);

float reserve_colour(vec2 at) {
	return 1.0 - smoothstep(.67, 1.02, length((at - reserve.xy) / max(reserve.zw, vec2(.001))));
}

vec3 shade_crown(vec3 leaf, float weight) {
	float sun = dot(leaf, vec3(.22, .69, .09));
	float green_leaf = smoothstep(.57, .84, leaf.g / max(leaf.r, .001));
	vec3 cool = vec3(.34, 1.12, .46) * sun;
	return mix(leaf, cool, weight * green_leaf * .78);
}
