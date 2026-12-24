shader_type spatial;
render_mode diffuse_lambert, cull_disabled;

global uniform float monsoon_night;
global uniform float monsoon_wetness;
uniform sampler2D field : source_color, filter_linear_mipmap, repeat_disable;
varying vec2 world_xz;

void vertex() {
	world_xz = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	// Depth comes from the terrain grid. Neither the wave normals nor
	// the foam move the water plane through the land.
	float depth = (COLOR.r-.25)*8.0;
	float inland = COLOR.g;
	float rain = clamp(monsoon_wetness, 0.0, 1.0);
	float night = clamp(monsoon_night, 0.0, 1.0);
	float dist = length(VERTEX);
	float t = TIME * mix(.63,.29,inland);
	vec2 p = world_xz;
	float wave = sin(dot(p,vec2(.33,.19))-t);
	float cross_wave = sin(dot(p,vec2(-.14,.41))+t+wave*.6);
	float wander = sin(dot(p,vec2(.071,.043))+.8*sin(dot(p,vec2(-.037,.061))))
		+.5*cos(dot(p,vec2(-.092,.053))+.6*sin(p.x*.031));
	float near_wave = clamp(1.4-dist/340.0,0.0,1.0);
	float strength = near_wave*mix(.058,.021,inland);
	vec3 up = normalize(vec3(wave*strength,1.0,cross_wave*strength));
	NORMAL = normalize((VIEW_MATRIX * vec4(up,0.0)).xyz);
	float rim = 1.0-clamp(dot(NORMAL,VIEW),0.0,1.0);
	// Sea: clear thin edge over sand -> turquoise -> deep blue over a wide wandering distance.
	float sea_depth = depth + wander*.55;
	vec3 sea_sand = vec3(.54,.50,.36);
	vec3 sea_shallow = vec3(.08,.63,.59);
	vec3 sea_mid = vec3(.04,.46,.53);
	vec3 sea_deep = vec3(.011,.103,.235);
	vec3 sea_col = mix(sea_sand, sea_shallow, smoothstep(.0, .65, sea_depth));
	sea_col = mix(sea_col, sea_mid, smoothstep(.55, 2.8, sea_depth));
	sea_col = mix(sea_col, sea_deep, smoothstep(2.4, 7.2, sea_depth));
	// Inland (river, lake, wetland): last 0.3-0.5 m blends into bank brown-green.
	vec3 bank = vec3(.24,.27,.16);
	vec3 in_shallow = vec3(.086,.34,.32);
	vec3 in_deep = vec3(.022,.157,.221);
	vec3 in_col = mix(bank, in_shallow, smoothstep(.0, .48, depth + wander*.08));
	in_col = mix(in_col, in_deep, smoothstep(.45, 4.2, depth));
	vec3 col = mix(sea_col, in_col, inland);
	float marsh = COLOR.a * (1.0 - step(.001, COLOR.b));
	float pool = smoothstep(.12,.66,UV.x)*marsh;
	vec3 clear = mix(vec3(.063,.52,.49),vec3(.016,.198,.355),smoothstep(0.0,3.8,depth));
	clear = mix(bank, clear, smoothstep(.0, .45, depth + wander*.07));
	vec3 still = mix(clear,vec3(.092,.41,.35),pool*(1.0-smoothstep(.14,1.8,depth))*.8);
	col = mix(col,still,marsh);
	// Sky colour at a flat view (soft Fresnel, no mirror look).
	vec3 sky_col = mix(vec3(.42,.68,.88), vec3(.32,.39,.44), rain);
	sky_col = mix(sky_col, vec3(.07,.11,.22), night);
	float fresnel = pow(rim, 3.0) * mix(.40, .24, rain);
	col = mix(col, sky_col, clamp(fresnel, 0.0, .48));
	col += .012*near_wave*cross_wave;
	// Broken shore foam: two slow wandering lines at the sea, thin partial edge inland.
	float edge = depth+(.06*wave+.04*cross_wave)*near_wave+wander*.12;
	float break_mask = smoothstep(-.35, .55, sin(dot(p,vec2(.11,-.08))+t*.35+wander));
	float sea_foam_in = (1.0-smoothstep(.02,.22,abs(edge-.08))) * (.35+.65*break_mask);
	float sea_wave_line = sin(edge*2.6 - t*1.1 + wander*.7);
	float sea_foam_out = smoothstep(.78,.97,sea_wave_line) * smoothstep(.05,.35,edge) * (1.0-smoothstep(.85,1.65,edge)) * break_mask * .55;
	float in_foam = (1.0-smoothstep(.02,.15,abs(edge))) * smoothstep(.15,.75,break_mask) * .22;
	float foam = mix(max(sea_foam_in, sea_foam_out), in_foam, inland);
	if (COLOR.b>.001) {
		// UV.y is cumulative downhill distance, continuous through pools.
		float streak = sin(UV.x*3.4+sin(UV.y*.27-TIME*2.1));
		float rush = sin(UV.y*1.45-TIME*8.5+2.2*streak);
		float sheets = COLOR.a*(.77+.16*streak+.07*rush);
		float spray = COLOR.b*(.59+.24*wave+.16*rush);
		foam = max(foam,max(sheets,spray));
	}
	vec3 water = mix(col,vec3(.83,.94,.96),foam);
	float lilies = 0.0;
	if (pool > .001 && depth > .06 && depth < 1.6) {
		// Sample the existing lotus tops in irregular colonies. The
		// nearby meshes still show flowers above the water.
		float drift = sin(dot(p,vec2(.137,.095))+.78*sin(p.y*.08))
			+ .67*cos(dot(p,vec2(-.19,.12))+sin(p.x*.14));
		vec2 grid = (p + vec2(.3*sin(p.y*.17), .33*cos(p.x*.19)))/2.15;
		vec2 cell = floor(grid);
		float flower = step(.77,fract(dot(cell,vec2(.318,.472))));
		vec2 tile = mix(vec2(5.0,399.0),vec2(272.0,399.0),flower);
		vec4 pad = textureGrad(field, (tile + fract(grid)*vec2(116.0,101.0))/1024.0,
			dFdx(grid)*vec2(.1133,.0986), dFdy(grid)*vec2(.1133,.0986));
		lilies = smoothstep(-.55,.18,drift) * pool * smoothstep(.25,.61,pad.a);
		water = mix(water, pad.rgb*vec3(1.12,1.44,.98), lilies);
	}
	// Small broken glitter sparkles close to the player; softer in rain, moonlight at night.
	float glitter_fade = (1.0 - smoothstep(18.0, 140.0, dist)) * (1.0 - foam) * (1.0 - lilies);
	float sparkle = sin(dot(p, vec2(1.73, 1.19)) - TIME * 1.4 + wave * 1.5)
		* cos(dot(p, vec2(-1.31, 1.87)) + TIME * 1.1 + cross_wave * 1.5);
	float glitter = smoothstep(.76, .97, sparkle) * glitter_fade * (.28 + .72 * rim) * mix(1.0, .35, rain);
	vec3 glitter_col = mix(vec3(1.0,.88,.62), vec3(.68,.78,1.0), night);
	water = water*(1.0-.55*night) + glitter_col * glitter * .28;
	ALBEDO = water;
	ROUGHNESS = mix(mix(mix(.30,.42,rain),.8,foam),.84,lilies);
	SPECULAR = .32;
}
