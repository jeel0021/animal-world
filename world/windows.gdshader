shader_type spatial;
// Same two texture reads as the opaque house paint. Keep the dark bars
// in the original panes and vary occupancy by building and floor.
uniform sampler2D paint : source_color, filter_linear_mipmap;
uniform sampler2D rma : filter_linear_mipmap;
global uniform float monsoon_night;
uniform bool village;
varying float occupied;
void vertex() {
	occupied = fract(dot(MODEL_MATRIX[3].xz,vec2(0.138,0.231)));
}
void fragment() {
	vec3 color = texture(paint,UV).rgb;
	vec2 surface = texture(rma,UV).rg;
	ALBEDO = color;
	ROUGHNESS = surface.r;
	METALLIC = surface.g;
	if (monsoon_night > 0.5) {
		// These two sheets have cool glass against warm plaster. Restrict
		// the village atlas to its three rows of barred windows.
		vec2 p = UV * 320.0;
		bool pane = color.g > color.r && color.g < 0.37;
		if (village) {
			pane = (p.y > 164.0 && p.y < 186.0 && (abs(p.x-48.0)<8.0 || abs(p.x-143.0)<8.0))
				|| (abs(p.y-165.0)<9.0 && abs(p.x-249.0)<7.0)
				|| (abs(p.y-274.0)<9.0 && abs(p.x-37.0)<7.0)
				|| (abs(p.y-267.0)<7.0 && (abs(p.x-135.0)<7.0 || abs(p.x-187.0)<6.0));
		}
		float lit = step(0.36,fract(occupied + floor(p.y/32.0)*0.62));
		if (pane) EMISSION = vec3(1.0,0.54,0.18)*min(color.g*2.5,0.4)*lit;
	}
}
