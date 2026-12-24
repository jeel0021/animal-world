uniform vec4 reserve = vec4(0.0);

vec2 crown_style(vec2 at) {
	float forest = 1.0 - smoothstep(.67, 1.02, length((at - reserve.xy) / max(reserve.zw, vec2(.001))));
	float grove = .5 + .27*sin(dot(at,vec2(.026,.041))) + .23*cos(dot(at,vec2(-.071,.035)));
	return vec2(.38+.48*forest, mix(.87,1.16,grove));
}

vec3 shade_crown(vec3 leaf, vec2 style) {
	float sun = dot(leaf, vec3(.22, .69, .09));
	float green_leaf = smoothstep(.53, .89, leaf.g / max(leaf.r, .001));
	vec3 cool = vec3(.40, 1.21, .43) * sun * style.y;
	return mix(leaf, cool, style.x * green_leaf);
}
