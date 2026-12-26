shader_type spatial;
// The shared material. A small painted sheet says what the thing is, the mask says what each place is made of,
// and one grain sheet for the whole game gives cloth, hair and wear. Rain, water and dust change it while the game runs.
// Costumes work as in assets/skins/Skin.gdshader. Change them together.
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
#include "res://assets/shared/Substances.gdshaderinc"

uniform sampler2D paint : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D mask : hint_default_black, filter_linear_mipmap, repeat_disable;
uniform sampler2D grain : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D print_tile : hint_default_black, filter_linear_mipmap, repeat_enable;
global uniform float monsoon_wetness;
uniform vec4 tint[4];
uniform vec2 old[4];
uniform vec4 print_colour : source_color = vec4(0.0);
uniform vec2 print_on = vec2(1.0, 0.0);
uniform float print_size = 10.0;
uniform float shine = 0.0;
uniform float glow = 0.0;
uniform float grain_size = 8.0;
// 0 to 1. Water and dust that stay on the body after leaving the water or the dirt road.
uniform float soaked = 0.0;
uniform float dust = 0.0;
uniform vec4 dust_colour : source_color = vec4(0.55, 0.40, 0.26, 1.0);

varying vec2 sheet;
varying float face;
varying float high;

void vertex() {
	face = step(max(UV.x, UV.y), 0.5);
	// Same numbers as in scripts/hero/shared_sheet.py.
	bool full = UV.y < (UV.x < 0.502 ? 0.5054 : 0.4531);
	sheet = vec2(UV.x, full ? UV.y * 1.333333 : 0.674479 + (UV.y - 0.453125) * 0.672043);
	high = VERTEX.y;
}

void fragment() {
	vec3 first = texture(paint, sheet).rgb;
	vec3 m = texture(mask, UV).rgb;
	vec3 g = texture(grain, UV * grain_size).rgb - 0.5;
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
	float cloth = min(part.x + part.y, 1.0);
	float gold = part.z;
	float hair = max(part.w, 0.5 * (1.0 - cloth - gold)) * (1.0 - 0.85 * face);
	colour *= 1.0 + g.r * cloth * 0.45 + g.g * hair * 1.1 + g.b * (cloth * 0.12 + gold * 0.25);
	float rough = 0.82 + g.r * cloth * 0.2 - gold * 0.42 - shine * cloth * 0.6;
	// Dust climbs from the feet and stays in the hollows, water washes it off.
	float wet = surface_wetness(soaked, monsoon_wetness);
	float dirt = dust * (1.0 - wet) * smoothstep(1.15, 0.0, high - g.b * 0.7) * (1.0 - 0.6 * gold);
	colour = mix(colour, dust_colour.rgb * (1.0 + g.b), clamp(dirt, 0.0, 0.8));
	colour *= 1.0 - wet * (0.52 * cloth + 0.24 * gold + 0.42 * hair + 0.16 * face);
	ALBEDO = colour;
	ROUGHNESS = clamp(mix(rough, 0.46 + g.b * 0.2, wet * 0.75) + dirt * 0.3, 0.1, 1.0);
	METALLIC = gold * 0.55 * (1.0 - dirt);
	EMISSION = colour * glow * gold;
}
