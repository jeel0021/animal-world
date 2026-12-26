shader_type spatial;
// A tree far away: its picture on one square that turns to the camera. It vanishes where the real tree is drawn.
render_mode world_vertex_coords, cull_disabled, diffuse_lambert, specular_disabled;

#include "res://assets/island/Canopy.gdshaderinc"
uniform sampler2D paint : source_color, filter_linear_mipmap, repeat_disable;
uniform float reach = 60.0;
varying vec2 canopy;
varying float change;

void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	vec3 to = CAMERA_POSITION_WORLD - at;
	float far = length(to.xz);
	vec2 back = far > .01 ? to.xz / far : vec2(0.0, 1.0);
	float wide = length(MODEL_MATRIX[0].xyz), high = length(MODEL_MATRIX[1].xyz);
	float overhead = smoothstep(.25,1.2,to.y/max(far,.1));
	vec3 right = vec3(back.y,0.0,-back.x);
	vec3 upright = at + right*(UV.x-.5)*wide + vec3(0.0,(1.0-UV.y)*high,0.0);
	// Reuse the upper part of the same cutout as a crown when looking
	// down. An upright plane otherwise vanishes in the overhead view.
	vec3 crown = at + right*(UV.x-.5)*wide + vec3(back.x,.0,back.y)*(UV.y-.5)*wide*.83;
	crown.y += high*.78;
	change = handover(far, reach);
	VERTEX = change <= 0.0 ? at : mix(upright,crown,overhead);
	vec2 uv = vec2(UV.x,UV.y*mix(1.0,.58,overhead));
	canopy = crown_style(at.xz)*vec2(smoothstep(1.5,4.0,(1.0-uv.y)*high),1.0);
	NORMAL = normalize(vec3(back.x * .35*(1.0-overhead), 1.0, back.y * .35*(1.0-overhead)));
	UV = mix(INSTANCE_CUSTOM.xy, INSTANCE_CUSTOM.zw, uv);
}

void fragment() {
	vec4 c = texture(paint, UV);
	if (c.a < 0.4 || weave(FRAGCOORD.xy) >= change) discard;
	ALBEDO = shade_crown(c.rgb, canopy) * COLOR.rgb;
}

void light() {
	DIFFUSE_LIGHT += crown_light(NORMAL, LIGHT, VIEW, LIGHT_COLOR, ATTENUATION);
}
