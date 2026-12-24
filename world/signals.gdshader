shader_type spatial;
render_mode cull_disabled;
uniform sampler2D atlas : source_color, filter_linear_mipmap;
uniform float clock;
uniform float cycle;
uniform float green;
uniform float red;
uniform bool legacy;
varying flat float lamp;
varying vec3 local_pos;
void vertex() {
	local_pos = VERTEX;
	float t = mod(clock + INSTANCE_CUSTOM.x * cycle, cycle);
	lamp = INSTANCE_CUSTOM.y < 0.5 ? -1.0 : (t < green ? 0.0 : (t < red ? 1.0 : 2.0));
}
void fragment() {
	vec4 tex = texture(atlas,UV);
	ALBEDO = tex.rgb;
	ALPHA = tex.a;
	ALPHA_SCISSOR_THRESHOLD = 0.45;
	float slot = round((local_pos.y - 3.64) / 0.53);
	bool lens = slot >= 0.0 && slot <= 2.0 && abs(local_pos.z + 0.002) < 0.004 &&
		length(vec2(local_pos.x,local_pos.y-3.64-slot*0.53)) < 0.196;
	if (!legacy) {
		lens = max(tex.r,tex.g) > 0.17 && tex.b < max(tex.r,tex.g)*0.42;
		slot = tex.g > tex.r*1.25 ? 0.0 : (tex.g > tex.r*0.23 ? 1.0 : 2.0);
	}
	if (lamp >= 0.0 && lens) {
		vec3 tint = slot < 0.5 ? vec3(0.02,1.0,0.12) : (slot < 1.5 ? vec3(1.0,0.4,0.01) : vec3(1.0,0.025,0.005));
		ALBEDO = tint*0.06;
		EMISSION = tint*(slot==lamp ? 1.8 : 0.0);
	}
}
