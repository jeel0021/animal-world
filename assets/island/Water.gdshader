shader_type spatial;
render_mode diffuse_lambert, cull_disabled;

global uniform float monsoon_night;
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
	float t = TIME * mix(.63,.29,inland);
	vec2 p = world_xz;
	float wave = sin(dot(p,vec2(.33,.19))-t);
	float cross_wave = sin(dot(p,vec2(-.14,.41))+t+wave*.6);
	float near_wave = clamp(1.4-length(VERTEX)/340.0,0.0,1.0);
	float strength = near_wave*mix(.058,.021,inland);
	vec3 up = normalize(vec3(wave*strength,1.0,cross_wave*strength));
	NORMAL = normalize((VIEW_MATRIX * vec4(up,0.0)).xyz);
	float rim = 1.0-clamp(dot(NORMAL,VIEW),0.0,1.0);
	vec3 deep = mix(vec3(.011,.103,.235),vec3(.022,.157,.221),inland);
	vec3 shallow = mix(vec3(.07,.60,.58),vec3(.086,.34,.32),inland);
	vec3 col = mix(shallow,deep,smoothstep(0.0,4.8,depth));
	float marsh = COLOR.a * (1.0 - step(.001, COLOR.b));
	float pool = smoothstep(.12,.66,UV.x)*marsh;
	vec3 clear = mix(vec3(.063,.52,.49),vec3(.016,.198,.355),smoothstep(0.0,3.8,depth));
	vec3 still = mix(clear,vec3(.092,.41,.35),pool*(1.0-smoothstep(.14,1.8,depth))*.8);
	col = mix(col,still,marsh);
	col += .09*rim*rim+.012*near_wave*cross_wave;
	float edge = depth+(.038*wave+.029*cross_wave)*near_wave;
	float foam = (1.0-smoothstep(.035,.20,abs(edge)))*mix(.85,.24,inland);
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
	ALBEDO = water*(1.0-.55*monsoon_night);
	ROUGHNESS = mix(mix(.32,.8,foam),.84,lilies);
	SPECULAR = .32;
}
