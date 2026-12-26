// A real house comes into focus slowly. Where it takes over from its light copy its paint is as soft as the copy,
// and it sharpens a little with every step towards it. No holes and no discard, which would be slow on phones.
uniform float reach = 86.0;       // metres at which the copy takes over, at full share, see near_house() in island.gd
global uniform float house_share; // of that distance at this quality
uniform float copy = 3.3;         // dots for a metre in the sheet of its light copy

// How much of the copy is still in the look of a house: 1 where it takes over, 0 when it is sharp.
// The real one already covers the copy some metres before the copy goes, so this starts a little beyond its reach.
float softness(vec3 home, vec3 eye) {
	return smoothstep(0.7, 1.1, distance(home.xz, eye.xz) / max(reach * house_share, 1.0));
}

// Thin edges seen from the side already use small sizes, more would paint them black: see the callers.
// Steps down the smaller sizes of the paint that match that softness. The lens is negative on some phones.
float blur_of(float soft, float away, float high, float lens) {
	return soft * max(0.0, log2(high * 0.5 * abs(lens) / (max(away, 1.0) * copy)));
}
