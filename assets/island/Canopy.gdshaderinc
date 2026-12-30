uniform vec4 reserve = vec4(0.0);

vec2 crown_style(vec2 at) {
	float forest = 1.0 - smoothstep(.67, 1.02, length((at - reserve.xy) / max(reserve.zw, vec2(.001))));
	float grove = .5 + .27*sin(dot(at,vec2(.026,.041))) + .23*cos(dot(at,vec2(-.071,.035)));
	float individual = fract(sin(dot(floor(at * 2.0), vec2(127.1, 311.7))) * 43758.5453);
	return vec2(.38+.48*forest, mix(.77,1.27,individual) * mix(.93,1.08,grove));
}

vec3 shade_crown(vec3 leaf, vec2 style) {
	float sun = dot(leaf, vec3(.22, .69, .09));
	float green_leaf = smoothstep(.53, .89, leaf.g / max(leaf.r, .001));
	vec3 cool = vec3(.40, 1.21, .43) * sun * style.y;
	return mix(leaf, cool, style.x * green_leaf) * vec3(1.04 - .09 * style.y, .91 + .10 * style.y, 1.10 - .15 * style.y);
}

vec3 crown_light(vec3 normal, vec3 light_dir, vec3 view_dir, vec3 light_color, float atten) {
	float ndl = max(dot(normal, light_dir), 0.0);
	float back = pow(max(dot(-light_dir, view_dir), 0.0), 3.0);
	vec3 wrap = vec3(0.08, 0.12, 0.18) * (1.0 - ndl);
	vec3 trans = vec3(1.05, 1.15, 0.65) * back * 0.42;
	return (ndl + wrap + trans) * light_color * atten / PI;  // the engine hands over the light times PI
}

// Which pixels of a tree that is changing show the new version. The other version uses the same pattern the other way round,
// so together they always cover every pixel once.
float weave(vec2 pixel) {
	return fract(52.9829189 * fract(dot(floor(pixel), vec2(0.06711056, 0.00583715))));
}

// 0 while the nearer version is shown, 1 when the further one has taken over at reach.
float handover(float dist, float reach_) {
	float room = min(12.0, reach_ * 0.25);
	return smoothstep(reach_ - room, reach_, dist);
}
