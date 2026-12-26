shader_type spatial;
#include "res://world/focus.gdshaderinc"
// Same two texture reads as the opaque house paint. Keep the dark bars
// in the original panes and vary occupancy by building and floor.
uniform sampler2D paint : source_color, filter_linear_mipmap;
uniform sampler2D rma : filter_linear_mipmap;
global uniform float monsoon_night;
uniform bool village;
varying float occupied;
varying vec3 local_pos;
varying vec3 world_pos;
varying float wall_face;
varying float soft;

void vertex() {
	soft = softness(MODEL_MATRIX[3].xyz, CAMERA_POSITION_WORLD);
	occupied = fract(dot(MODEL_MATRIX[3].xz,vec2(0.138,0.231)));
	local_pos = VERTEX;
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 world_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	wall_face = 1.0 - smoothstep(0.5, 0.8, abs(world_n.y));
}
void fragment() {
	float blur = smoothstep(0.1, 0.5, abs(dot(NORMAL, VIEW))) * blur_of(soft, -VERTEX.z, VIEWPORT_SIZE.y, PROJECTION_MATRIX[1][1]);
	vec3 color = texture(paint, UV, blur).rgb;
	vec2 surface = texture(rma, UV, blur).rg;
	float along = world_pos.x + world_pos.z;
	float w = 0.5 + 0.30 * sin(along * 1.43 + occupied * 19.1)
	              + 0.20 * sin(along * 3.17 - occupied * 11.3);
	float band_h = mix(0.30, 0.60, clamp(w, 0.0, 1.0));
	float h = max(local_pos.y, 0.0);
	float non_metal = 1.0 - smoothstep(0.15, 0.55, surface.g);
	float dirt = (1.0 - smoothstep(0.0, band_h, h)) * wall_face * non_metal * (1.0 - soft);
	float damp = (1.0 - smoothstep(0.0, band_h * 0.42, h)) * wall_face * non_metal * (1.0 - soft);
	vec3 soil = vec3(0.32, 0.23, 0.14);
	ALBEDO = mix(color, soil, dirt * 0.52) * (1.0 - damp * 0.24);
	ROUGHNESS = mix(surface.r, 0.92, dirt * 0.7);
	METALLIC = surface.g * (1.0 - soft);
	SPECULAR = 0.5 - 0.5 * soft;  // the copy has no shine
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
