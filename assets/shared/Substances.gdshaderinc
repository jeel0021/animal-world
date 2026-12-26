// Surface properties shared by the painted object shader and hero wetness.
const vec4 SURFACE[16] = vec4[16](
	vec4(0.82, 0.00, 0.08, 0.52), // cloth
	vec4(0.91, 0.00, 0.13, 0.42), // fur
	vec4(0.46, 0.52, 0.03, 0.24), // painted metal
	vec4(0.31, 0.88, 0.02, 0.20), // bare metal
	vec4(0.92, 0.00, 0.02, 0.14), // rubber
	vec4(0.78, 0.00, 0.09, 0.34), // wood
	vec4(0.92, 0.00, 0.10, 0.38), // plaster
	vec4(0.87, 0.00, 0.09, 0.36), // brick
	vec4(0.88, 0.00, 0.12, 0.25), // stone
	vec4(0.12, 0.00, 0.00, 0.04), // glass-like opaque only
	vec4(0.76, 0.00, 0.09, 0.36), // leaf
	vec4(0.81, 0.00, 0.04, 0.25), // skin
	vec4(0.73, 0.00, 0.05, 0.26), // leather
	vec4(0.78, 0.00, 0.07, 0.28), // paper
	vec4(0.67, 0.00, 0.10, 0.24), // soil
	vec4(0.76, 0.00, 0.07, 0.20)  // ceramic
);

vec4 substance_properties(int index) {
	return SURFACE[clamp(index, 0, 15)];
}

float surface_wetness(float soaked_value, float rain_value) {
	return max(soaked_value, rain_value * 0.8);
}
