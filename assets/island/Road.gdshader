shader_type spatial;
// Roads and bridges. UV: metres across and along. UV2.x: road width. UV2.y: 0 for the road, else a surface number for walls and banks.
render_mode diffuse_lambert, cull_disabled;

global uniform float monsoon_wetness;
uniform sampler2D paint : source_color, repeat_disable, filter_linear_mipmap;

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
	float hold = min(1.0, 8.0 / max(fast, 0.001));
	return textureGrad(paint, (vec2(ivec2(kind % 4, kind / 4)) * 512.0 + 16.0) / 2048.0 + fract(uv) * scale, dx * hold, dy * hold).rgb;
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
	float wear = 0.08 * sin(UV.y * 5.1) + 0.055 * sin(UV.y * 13.7 + UV.x);
	if (UV2.y > 40.5) {
		vec3 stone = coat(9,UV/4.0,dx/4.0,dy/4.0) * vec3(1.28,1.21,1.06);
		float stripes = step(0.46,fract((UV.x+.25)/.7))*step(abs(UV.x),UV2.x*.5-.24);
		float crossing = stripes * step(.55,UV.y) * step(UV.y,3.0);
		float edge = line(length(UV),UV2.x+.42,.09);
		float mark = UV2.y > 44.5 ? 0.0 : UV2.y > 43.5 ? .7*line(fract(UV.y/.65),0.08,.09) :
			UV2.y > 42.5 ? crossing : UV2.y < 41.5 ? edge : 0.0;
		if (UV2.y > 44.5) {
			float edge_drain = smoothstep(.78, .91, abs(UV.x - 1.0));
			vec2 slab_uv = UV / vec2(2.8, 3.2);
			stone = coat(11, slab_uv, dFdx(slab_uv), dFdy(slab_uv)) * vec3(1.80, 1.60, 1.31);
			stone *= mix(1.0, .64, edge_drain);
		}
		ALBEDO = mix(stone,vec3(.94,.89,.79),mark);
		ROUGHNESS = mix(.91,.42,monsoon_wetness);
	} else if (UV2.y > 35.5) {
		vec3 tarmac = coat(8,UV/5.0,dx/5.0,dy/5.0);
		if (UV2.y > 38.5) {
			float ring = line(length(UV),UV2.x+.42,.09);
			ALBEDO = mix(tarmac*1.25,vec3(.91,.86,.72),ring);
		} else if (UV2.y > 37.5) {
			// Three parallel bays with a clear through lane along the road.
			float stripe = line(mod(UV.y+4.0,8.0),0.0,.11)*step(3.45,UV.x);
			float mark = max(stripe,line(UV.x,3.45,.08))*step(abs(UV.y),12.1);
			ALBEDO = mix(tarmac*1.15,vec3(.97,.9,.7),mark);
		} else if (UV2.y < 36.5) {
			ALBEDO = mix(tarmac,vec3(.94,.92,.83),runway(UV)*.94);
		} else {
			float mark = max(line(UV.x,0.0,.14),line(abs(UV.x),UV2.x*.5-.48,.08));
			ALBEDO = mix(tarmac*1.45,vec3(.98,.65,.055),mark);
		}
		ROUGHNESS = mix(.91,.42,monsoon_wetness);
	} else if (UV2.y > 32.5) {
		vec3 road = coat(8, UV / 5.0, dx / 5.0, dy / 5.0) * 1.25;
		if (UV2.y > 34.5) {
			float median = abs(UV.x);
			vec3 grass = coat(0, UV / 3.0, dx / 3.0, dy / 3.0);
			road = mix(road, vec3(0.82,0.74,0.52), line(median, 0.83, 0.09));
			ALBEDO = mix(road, grass, 1.0 - smoothstep(0.69, 0.76, median));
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
			ALBEDO = mix(road, vec3(0.84,0.82,0.74), max(bars,stop)*0.87);
		}
		ROUGHNESS = 0.86;
	} else if (UV2.y > 31.5) {
		float stone = mod(floor(UV.y / 0.85), 2.0);
		vec3 paint_col = mix(vec3(0.028), vec3(0.95, 0.63, 0.05), stone);
		ALBEDO = paint_col * (0.58 + coat(10, UV / 2.0, dx / 2.0, dy / 2.0));
		ROUGHNESS = 0.86;
	} else if (UV2.y > 15.5) {
		vec3 earth = coat(int(UV2.y - 15.5), UV / 4.0, dx / 4.0, dy / 4.0);
		vec3 gravel = coat(6, UV / 3.0, dx / 3.0, dy / 3.0);
		ALBEDO = mix(gravel, earth, smoothstep(1.03, 2.1, UV.x + wear));
		ROUGHNESS = 0.95;
	} else if (UV2.y > 0.5) {
		ALBEDO = coat(int(UV2.y + 0.5), UV / 4.0, dx / 4.0, dy / 4.0);
		ROUGHNESS = 0.95;
	} else {
		float x = abs(UV.x), edge = UV2.x * 0.5;
		vec3 col = coat(8, UV / 5.0, dx / 5.0, dy / 5.0) * 1.25;
		col = mix(col, coat(6, UV / 3.0, dx / 3.0, dy / 3.0), smoothstep(edge - 0.25, edge + 0.05, x + wear));
		bool strip = UV2.x > 30.0;
		float mark = line(x, edge - (strip ? 2.0 : 0.55), strip ? 0.45 : 0.08);
		float part = strip ? 60.0 : 9.0;
		mark = max(mark, line(UV.x, 0.0, strip ? 0.45 : 0.08) * step(fract(UV.y / part), 0.45));
		float fade = clamp(1.4 - length(VERTEX) / 260.0, 0.0, 1.0);
		ALBEDO = mix(col, vec3(0.80, 0.77, 0.68), mark * 0.8 * fade) * (1.0 - 0.3 * monsoon_wetness);
		ROUGHNESS = mix(0.92, 0.35, monsoon_wetness);
	}
	SPECULAR = 0.3;
}
