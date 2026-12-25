shader_type spatial;
// The painted body with some parts in other colours. scripts/skins.gd fills this in, see doc/skins.md.
// Folds, seams and hair come from the first paint: only the colour under them changes.
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D paint : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D rma : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D mask : hint_default_black, filter_linear_mipmap, repeat_enable;
uniform sampler2D print_tile : hint_default_black, filter_linear_mipmap, repeat_enable;
// In the order main cloth, second cloth, trim, fur. a is 1 when the part gets a new colour.
uniform vec4 tint[4];
// x: average light of the first paint, y: how strongly its folds show on the new colour.
uniform vec2 old[4];
uniform vec4 print_colour : source_color = vec4(0.0);
uniform vec2 print_on = vec2(1.0, 0.0);
uniform float print_size = 10.0;
uniform float shine = 0.0;
uniform float glow = 0.0;

void fragment() {
	vec3 first = texture(paint, UV).rgb;
	vec3 m = texture(mask, UV).rgb;
	float fur = min(m.r, min(m.g, m.b));
	vec4 part = vec4(m - fur, fur);
	vec4 on = part * vec4(tint[0].a, tint[1].a, tint[2].a, tint[3].a);
	float all = on.x + on.y + on.z + on.w;
	vec3 colour = first;
	if (all > 0.004) {
		vec3 fresh = (tint[0].rgb * on.x + tint[1].rgb * on.y + tint[2].rgb * on.z + tint[3].rgb * on.w) / all;
		vec2 was = (old[0] * on.x + old[1] * on.y + old[2] * on.z + old[3] * on.w) / all;
		float fold = pow(max(dot(first, vec3(0.2126, 0.7152, 0.0722)), 0.0005) / was.x, was.y);
		if (print_colour.a > 0.0) {
			float dots = texture(print_tile, UV * print_size).r * print_colour.a * dot(on.xy, print_on) / all;
			fresh = mix(fresh, print_colour.rgb, dots);
		}
		colour = mix(first, fresh * min(fold, 2.6), min(all, 1.0));
	}
	vec3 r = texture(rma, UV).rgb;
	ALBEDO = colour;
	ROUGHNESS = r.r * (1.0 - shine * min(on.x + on.y, 1.0));
	METALLIC = r.g;
	EMISSION = colour * glow * part.z;
}
