shader_type spatial;
// The light column over the next goal of a mission.
render_mode unshaded, blend_mix, depth_draw_never;

void fragment() {
	ALBEDO = vec3(1.0, 0.44, 0.025);
	ALPHA = smoothstep(0.0, 1.0, UV.y) * 0.48;
}
