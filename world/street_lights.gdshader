shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, fog_disabled;
global uniform float monsoon_wetness;
varying flat float head;
varying flat float fade;
void vertex() {
	head = INSTANCE_CUSTOM.x;
	fade = 1.0 - smoothstep(53.0,82.0,length(MODELVIEW_MATRIX[3].xyz));
	if (head > 0.5) {
		MODELVIEW_MATRIX = mat4(vec4(1.6,0.,0.,0.),vec4(0.,1.6,0.,0.),vec4(0.,0.,1.,0.),MODELVIEW_MATRIX[3]);
	}
}
void fragment() {
	vec2 p = UV*2.0-1.0;
	float r = dot(p,p);
	float light = max(0.0,1.0-r);
	light *= light;
	float pool = light * (0.21 + 0.18*monsoon_wetness);
	ALBEDO = vec3(1.0,0.73,0.36);
	ALPHA = fade * (head > 0.5 ? light*(0.13 + 1.8*max(0.0,1.0-10.0*r)) : pool);
}
