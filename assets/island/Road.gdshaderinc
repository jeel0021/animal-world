// Roads and bridges, for Road.gdshader and Lane.gdshader. UV: metres across and along. UV2.x: road width. UV2.y: 0 for the road, else a surface number for walls and banks.
render_mode diffuse_lambert, cull_disabled;

global uniform float monsoon_wetness;
uniform sampler2D paint : source_color, repeat_disable, filter_linear_mipmap;
uniform vec3 mean[16] : source_color;  // average colour of each surface, for far away
varying vec3 world_pos;

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float line(float x, float at, float half_wide) {
	float soft = max(fwidth(x), 0.01);
	return 1.0 - smoothstep(half_wide, half_wide + soft, abs(x - at));
}

// One surface from the sheet of 4 x 4, repeated without a visible join. dx, dy: how fast uv changes on the screen.
vec3 coat(int kind, vec2 uv, vec2 dx, vec2 dy) {
	vec2 scale = vec2(480.0 / 2048.0);
	dx *= scale;
	dy *= scale;
	float fast = max(length(dx), length(dy)) * 2048.0;  // stop at the third mip, the rim is not wider
	float hold = min(1.0, (kind == 10 || kind == 11 ? 12.0 : 8.0) / max(fast, 0.001));
	// Fine stones are thinner than a pixel far away. Go over to their average colour, or they flicker.
	float seen = kind == 10 || kind == 11 ? 1.0 - 0.85 * smoothstep(24.0, 110.0, fast) : 1.0;
	vec3 close = textureGrad(paint, (vec2(ivec2(kind % 4, kind / 4)) * 512.0 + 16.0) / 2048.0 + fract(uv) * scale, dx * hold, dy * hold).rgb;
	return mix(mean[kind], close, seen);
}

// How much of a lane is left at this point. outer: 0 in the middle, 1 at the rim. The joints wear away before the
// stones, so the paving breaks up into the ground and never ends in a line.
float worn(vec3 stone, float outer, float noise) {
	float gone = smoothstep(0.50, 1.0, outer + noise);
	float high = clamp(dot(stone, vec3(0.45, 0.45, 0.45)) * 1.6, 0.0, 1.0);
	return smoothstep(gone * 1.35 - 0.35, gone * 1.35, high + 0.001);
}

// Seven painted bars in the runway plane. Bits run from the top clockwise,
// then the middle. The white paint is part of the deck, with no decals.
float numeral(vec2 p, int bars) {
	float ink = 0.0;
	if ((bars & 1) != 0) ink = max(ink, line(p.y, 5.0, .54)*step(abs(p.x),3.0));
	if ((bars & 8) != 0) ink = max(ink, line(p.y,-5.0, .54)*step(abs(p.x),3.0));
	if ((bars & 64) != 0) ink = max(ink, line(p.y,0.0, .54)*step(abs(p.x),3.0));
	int left_bar = p.y > 0.0 ? 32 : 16;
	int right_bar = p.y > 0.0 ? 2 : 4;
	if ((bars & left_bar) != 0) ink = max(ink, line(p.x,-2.5,.5)*step(abs(p.y),5.0));
	if ((bars & right_bar) != 0) ink = max(ink, line(p.x,2.5,.5)*step(abs(p.y),5.0));
	return ink;
}

float runway(vec2 p) {
	float x = abs(p.x);
	float d = min(p.y,720.0-p.y);
	float ink = line(x,22.0,.32);
	if (d<23.0) {
		float stripes = step(4.0,d)*step(d,20.0)*step(2.0,x)*step(x,20.0);
		ink = max(ink,stripes*step(mod(x-2.0,3.0),1.72));
	} else if (d<45.0) {
		bool eastbound = p.y<360.0;
		vec2 q = vec2(eastbound ? p.x : -p.x,d-33.0);
		ink = max(ink,numeral(q+vec2(4.1,0.0),eastbound ? 63 : 91));
		ink = max(ink,numeral(q-vec2(4.1,0.0),eastbound ? 111 : 7));
	} else {
		ink = max(ink,line(x,0.0,.4)*step(mod(d-45.0,29.0),16.0));
		ink = max(ink,line(x,11.0,2.2)*step(abs(d-108.0),11.0));
		ink = max(ink,line(x,9.0,.7)*step(abs(d-65.0),6.0));
		ink = max(ink,line(x,12.0,.7)*step(abs(d-65.0),6.0));
		ink = max(ink,line(x,9.0,.7)*step(abs(d-155.0),6.0));
	}
	return ink;
}

void fragment() {
	if (!FRONT_FACING) NORMAL = -NORMAL;  // both sides of a piece carry the same light
	vec2 dx = dFdx(UV), dy = dFdy(UV);
	vec2 wp = world_pos.xz;
	vec2 wdx = dFdx(wp), wdy = dFdy(wp);
	float wear = 0.08 * sin(wp.y * 5.1) + 0.055 * sin(wp.y * 13.7 + wp.x);
	float edge_noise = 0.22 * sin(wp.y * 1.15 + sin(wp.x * 0.72)) + 0.14 * sin(wp.y * 3.7 + wp.x * 2.1) + 0.07 * cos(wp.y * 9.3 - wp.x * 5.7);
	float slow_var = 0.5 + 0.28 * sin(wp.y * 0.085 + sin(wp.x * 0.07) * 1.4) + 0.22 * cos(wp.y * 0.031 - wp.x * 0.043);
	float stain = smoothstep(0.58, 0.90, 0.5 + 0.3 * sin(wp.y * 0.41 + wp.x * 0.53) + 0.25 * cos(wp.y * 0.19 - wp.x * 0.87));
	vec3 dust_col = vec3(0.32, 0.24, 0.15);
	vec3 grass_tint = vec3(0.16, 0.24, 0.09);
	// Shared world-space tarmac sample so normal road, crossing, and junction pieces never show a seam.
	vec3 shared_tarmac = coat(8, wp / 5.0, wdx / 5.0, wdy / 5.0) * 1.25;
	shared_tarmac *= mix(vec3(0.95, 0.94, 0.91), vec3(1.05, 1.03, 0.99), slow_var);
	shared_tarmac *= mix(1.0, 0.90, stain * 0.35);
	float tarmac_rough = mix(0.92, 0.35, monsoon_wetness);
	if (UV2.y > 40.5) {
		vec3 stone = UV2.y > 43.5 ? coat(11, UV / 1.5, dx / 1.5, dy / 1.5) * 1.5 : coat(9,wp/3.0,wdx/3.0,wdy/3.0) * vec3(1.28,1.21,1.06);
		float stripes = step(0.46,fract((UV.x+.25)/.7))*step(abs(UV.x),UV2.x*.5-.24);
		float crossing = stripes * step(.55,UV.y) * step(UV.y,3.0);
		float edge = line(length(UV),UV2.x+.42,.09);
		float mark = UV2.y > 44.5 ? 0.0 : UV2.y > 43.5 ? .7*line(fract(UV.y/.65),0.08,.09) :
			UV2.y > 42.5 ? crossing : UV2.y < 41.5 ? edge : 0.0;
		if (UV2.y > 44.5) {
			float outer = abs(UV.x - 1.0);
			float edge_drain = smoothstep(.78, .91, outer);
			// Setts of 0.6 m, laid along the lane so the rows follow its curves.
			stone = coat(11, UV / 1.5, dx / 1.5, dy / 1.5) * vec3(1.52, 1.40, 1.20);
			// Slow colour change and stains. The joints are in the picture.
			stone *= mix(vec3(0.95, 0.93, 0.88), vec3(1.05, 1.02, 0.97), slow_var);
			stone *= mix(1.0, 0.86, stain * 0.65);
			stone *= mix(1.0, .64, edge_drain);
			// Dust, soil and grass creep over the outer edge with a broken border.
			float creep = smoothstep(0.56, 0.96, outer + edge_noise);
			float green_patch = smoothstep(0.45, 0.82, 0.5 + 0.5 * sin(wp.y * 0.67 + wp.x * 1.4));
#ifdef SOFT_EDGE
			ALPHA = worn(stone, outer, edge_noise * 0.55);
			creep *= 0.45;
#endif
			stone = mix(stone, mix(dust_col, grass_tint, green_patch * 0.65), creep * 0.78);
		} else {
			stone *= mix(vec3(0.96, 0.94, 0.90), vec3(1.04, 1.02, 0.98), slow_var);
			stone *= mix(1.0, 0.89, stain * 0.45);
		}
		ALBEDO = mix(stone,vec3(.94,.89,.79),mark);
		ROUGHNESS = mix(.91,.42,monsoon_wetness);
	} else if (UV2.y > 35.5) {
		if (UV2.y > 38.5) {
			float ring = line(length(UV),UV2.x+.42,.09);
			ALBEDO = mix(shared_tarmac,vec3(.91,.86,.72),ring) * (1.0 - 0.3 * monsoon_wetness);
		} else if (UV2.y > 37.5) {
			// Three parallel bays with a clear through lane along the road.
			float stripe = line(mod(UV.y+4.0,8.0),0.0,.11)*step(3.45,UV.x);
			float mark = max(stripe,line(UV.x,3.45,.08))*step(abs(UV.y),12.1);
			ALBEDO = mix(shared_tarmac,vec3(.97,.9,.7),mark) * (1.0 - 0.3 * monsoon_wetness);
		} else if (UV2.y < 36.5) {
			vec3 runway_col = coat(8,UV/5.0,dx/5.0,dy/5.0) * 1.25;
			ALBEDO = mix(runway_col,vec3(.94,.92,.83),runway(UV)*.94) * (1.0 - 0.3 * monsoon_wetness);
		} else {
			float mark = max(line(UV.x,0.0,.14),line(abs(UV.x),UV2.x*.5-.48,.08));
			ALBEDO = mix(shared_tarmac,vec3(.98,.65,.055),mark) * (1.0 - 0.3 * monsoon_wetness);
		}
		ROUGHNESS = tarmac_rough;
	} else if (UV2.y > 32.5) {
		if (UV2.y > 34.5) {
			float median = abs(UV.x);
			vec3 grass = coat(0, wp / 3.0, wdx / 3.0, wdy / 3.0);
			vec3 road = mix(shared_tarmac, vec3(0.82,0.74,0.52), line(median, 0.83, 0.09));
			ALBEDO = mix(road, grass, 1.0 - smoothstep(0.69, 0.76, median)) * (1.0 - 0.3 * monsoon_wetness);
		} else {
			float s = mod(UV.y, 4.0);
			if (UV2.y > 33.5) s = 4.0 - s;
			float bars = step(0.35,s)*step(s,2.20)*step(fract(UV.x/0.94),0.54);
			float stop = line(s,3.34,0.14)*step(0.0,UV.x*(UV2.y>33.5 ? -1.0 : 1.0));
			if (fract(UV2.y) > .1) {
				// Two broken give-way lines on the incoming half only.
				stop = max(stop, line(s,2.87,.12)*step(0.0,UV.x*(UV2.y>33.5 ? -1.0 : 1.0)));
				stop *= step(fract(abs(UV.x)/.96),.63);
			}
			ALBEDO = mix(shared_tarmac, vec3(0.84,0.82,0.74), max(bars,stop)*0.87) * (1.0 - 0.3 * monsoon_wetness);
		}
		ROUGHNESS = tarmac_rough;
	} else if (UV2.y > 31.5) {
		float stone = mod(floor(UV.y / 0.85), 2.0);
		vec3 paint_col = mix(vec3(0.028), vec3(0.95, 0.63, 0.05), stone);
		vec3 block = paint_col * (0.58 + coat(9, UV / 3.0, dx / 3.0, dy / 3.0));
		// Worn paint chips and dust collected along the foot of the kerb.
		float chip = smoothstep(0.62, 0.90, 0.5 + 0.3 * sin(wp.x * 7.1 + wp.y * 5.3) + 0.2 * cos(wp.y * 13.7 - wp.x * 9.1));
		block = mix(block, vec3(0.38, 0.34, 0.28), chip * 0.32);
		float kerb_foot = 1.0 - smoothstep(0.0, 0.14, abs(UV.x));
		block = mix(block, dust_col, kerb_foot * 0.48);
		ALBEDO = block * mix(0.93, 1.04, slow_var);
		ROUGHNESS = 0.88;
	} else if (UV2.y > 15.5) {
		// Use world-space UVs so the sloped outer bank never stretches into a bright strip.
		vec3 earth = coat(int(UV2.y - 15.5), wp / 4.0, wdx / 4.0, wdy / 4.0);
		vec3 gravel = coat(6, wp / 3.0, wdx / 3.0, wdy / 3.0);
		float bank_mix = smoothstep(0.55, 2.35, UV.x + wear + edge_noise * 1.4);
		vec3 col = mix(gravel, earth, bank_mix);
		float rim = 1.0 - smoothstep(0.0, 0.40, abs(bank_mix - 0.5));
		col = mix(col, dust_col, rim * 0.28);
		ALBEDO = col * mix(0.92, 1.04, slow_var);
		ROUGHNESS = 0.95;
	} else if (UV2.y > 9.5 && UV2.y < 10.5) {
		// Footpath paving: dust, soil and grass creep over the outer 0.4-0.7 m with a broken edge.
		vec3 pave = coat(10, UV.yx / 1.2, dx.yx / 1.2, dy.yx / 1.2);  // long side along the path
		pave *= mix(vec3(0.94, 0.91, 0.86), vec3(1.05, 1.02, 0.96), slow_var);
		pave *= mix(1.0, 0.84, stain * 0.55);
		float creep = smoothstep(1.50, 2.25, UV.x + edge_noise * 0.85);
		float green_patch = smoothstep(0.42, 0.82, 0.5 + 0.5 * sin(wp.y * 0.58 + wp.x * 1.15));
		vec3 edge_cover = mix(dust_col, grass_tint, green_patch * 0.55);
		pave = mix(pave, edge_cover, creep * 0.82);
		ALBEDO = pave;
		ROUGHNESS = mix(0.93, 0.52, monsoon_wetness);
	} else if (UV2.y > 0.5) {
		// Flat ground is sampled in the world. Upright faces keep their own UV, or they stretch.
		bool tarmac = UV2.y > 7.5 && UV2.y < 8.5;
		bool verge = UV2.y > 5.5 && UV2.y < 6.5;
		float pic = UV2.y > 10.5 ? 1.5 : 4.0;
		vec3 wall = tarmac ? shared_tarmac : verge
				? coat(6, wp / 3.0, wdx / 3.0, wdy / 3.0)
				: coat(int(UV2.y + 0.5), UV / pic, dx / pic, dy / pic);
		wall *= mix(vec3(0.94, 0.92, 0.88), vec3(1.05, 1.03, 0.98), slow_var);
#ifdef SOFT_EDGE
		ALPHA = worn(wall, abs(UV.x - 1.0), edge_noise * 0.55);
#endif
		ALBEDO = wall;
		ROUGHNESS = 0.95;
	} else {
		float x = abs(UV.x), edge = UV2.x * 0.5;
		vec3 col = shared_tarmac;
		float shoulder = smoothstep(edge - 0.45, edge + 0.08, x + wear + edge_noise * 0.85);
		vec3 gravel = coat(6, wp / 3.0, wdx / 3.0, wdy / 3.0);
		col = mix(col, gravel, shoulder);
		// Dust, soil and faint grass creep over the outer edge without covering lane marks.
		float creep = smoothstep(edge - 0.38, edge + 0.14, x + edge_noise * 1.15);
		float green_patch = smoothstep(0.52, 0.86, 0.5 + 0.5 * sin(wp.y * 0.55 + wp.x * 0.9));
		col = mix(col, mix(dust_col, grass_tint, green_patch * 0.55), creep * 0.65);
		bool strip = UV2.x > 30.0;
		float mark = line(x, edge - (strip ? 2.0 : 0.55), strip ? 0.45 : 0.08);
		float part = strip ? 60.0 : 9.0;
		mark = max(mark, line(UV.x, 0.0, strip ? 0.45 : 0.08) * step(fract(UV.y / part), 0.45));
		float fade = clamp(1.4 - length(VERTEX) / 260.0, 0.0, 1.0);
		ALBEDO = mix(col, vec3(0.80, 0.77, 0.68), mark * 0.8 * fade) * (1.0 - 0.3 * monsoon_wetness);
		ROUGHNESS = tarmac_rough;
	}
	SPECULAR = 0.3;
}
