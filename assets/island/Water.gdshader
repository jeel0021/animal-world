shader_type spatial;
render_mode diffuse_lambert, cull_disabled;

global uniform float monsoon_night;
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
	vec3 still = mix(vec3(.092,.294,.166),vec3(.025,.111,.073),smoothstep(0.0,3.8,depth));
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
	ALBEDO = mix(col,vec3(.83,.94,.96),foam)*(1.0-.55*monsoon_night);
	ROUGHNESS = mix(.32,.8,foam);
	SPECULAR = .32;
}
