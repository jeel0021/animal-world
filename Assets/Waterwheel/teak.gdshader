shader_type spatial;
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic, repeat_disable;

void fragment() {
 vec4 trim = texture(atlas, UV);
 ALBEDO = trim.rgb;
 METALLIC = step(0.5, trim.a);
 ROUGHNESS = clamp(2.0 * trim.a - METALLIC, 0.0, 1.0);
 // Match the Blender colour-driven bump in surface space.
 float height = dot(trim.rgb, vec3(0.2126, 0.7152, 0.0722)) * 0.00832;
 vec3 rx = cross(dFdy(VERTEX), NORMAL);
 vec3 ry = cross(NORMAL, dFdx(VERTEX));
 float det = dot(dFdx(VERTEX), rx);
 vec3 gradient = dFdx(height) * rx + dFdy(height) * ry;
 NORMAL = normalize(NORMAL - gradient * sign(det) / max(abs(det), 1e-10));
}
