shader_type spatial;
render_mode cull_disabled;
varying vec2 cloth;

// Local coordinates follow the folds of the original one-metre banner.
void vertex() {
 cloth = vec2(VERTEX.x, VERTEX.y);
}

float edge(float distance_to_edge, float aa) {
 return 1.0 - smoothstep(-aa, aa, distance_to_edge);
}

void fragment() {
 if (!FRONT_FACING) NORMAL = -NORMAL;
 vec2 p = (cloth - vec2(0.0,-0.725)) / 0.78;
 float x = abs(p.x);
 float aa = max(fwidth(p.x),fwidth(p.y)) * 0.55;
 vec3 ink = vec3(0.004,0.009,0.017);
 vec3 blue = vec3(0.0,0.52,1.0);
 vec3 fabric = vec3(0.91,0.93,0.92);
 // Cyan edge on the left stem and cyan inner stroke on the right.
 float accent = p.x < 0.0 ? max(x-0.5,0.405-x) : max(x-0.344,0.22-x);
 float cutoff = p.x < 0.0 ? 0.33 : x-0.195;
 float cyan = edge(max(accent,max(-0.39-p.y,p.y-cutoff)),aa);
 fabric = mix(fabric,blue,cyan);
 float stem = max(x-0.442,0.336-x);
 float diagonal = max(p.y-x+0.045,x-0.231-p.y);
 float mark = max(min(stem,max(x-0.442,diagonal)),max(-0.39-p.y,p.y-x+0.045));
 fabric = mix(fabric,ink,edge(mark,aa));
 float inset = max(max(p.x+0.012,-0.30-p.x),max(p.y+p.x+0.276,-0.384-p.y-p.x));
 fabric = mix(fabric,ink,edge(inset,aa));
 // The second palette row belongs to the mounting bar and finials.
 bool bar = UV.y > 0.625;
 float hem = edge(0.456-abs(cloth.x),aa);
 ALBEDO = bar ? vec3(0.16,0.095,0.036) : mix(fabric,ink,hem);
 ROUGHNESS = bar ? 0.54 : 0.89;
 METALLIC = bar ? 0.55 : 0.0;
}
