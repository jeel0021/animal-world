extends RefCounted

const SOLID := preload("res://assets/shared/Fade.gdshader")
const HOLES := preload("res://assets/shared/Fade_holes.gdshader")


## The fading twin of a prop paint, kept on the paint itself so both leave memory together.
static func paint(original: Material, reach: float, joined := false, rail := false) -> Material:
	if not original is StandardMaterial3D:
		return original
	var source := original as StandardMaterial3D
	if source.emission_enabled or source.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED and source.transparency != BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR:
		return original
	if source.albedo_texture == null or source.roughness_texture == null or source.roughness_texture != source.metallic_texture:
		return original
	if source.roughness_texture_channel != BaseMaterial3D.TEXTURE_CHANNEL_RED or source.metallic_texture_channel != BaseMaterial3D.TEXTURE_CHANNEL_GREEN:
		return original
	if source.cull_mode != BaseMaterial3D.CULL_BACK and source.cull_mode != BaseMaterial3D.CULL_DISABLED:
		return original
	var holes := source.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	if holes != (source.cull_mode == BaseMaterial3D.CULL_DISABLED):
		return original
	var key := StringName("fade_%d%s%s" % [roundi(reach * 10.0), "_joined" if joined else "", "_rail" if rail else ""])
	if source.has_meta(key):
		return source.get_meta(key)
	var result := ShaderMaterial.new()
	result.shader = HOLES if holes else SOLID
	result.set_shader_parameter("paint", source.albedo_texture)
	result.set_shader_parameter("rma", source.roughness_texture)
	result.set_shader_parameter("tint", source.albedo_color)
	result.set_shader_parameter("roughness_scale", source.roughness)
	result.set_shader_parameter("metallic_scale", source.metallic)
	result.set_shader_parameter("specular_scale", source.metallic_specular)
	result.set_shader_parameter("reach", reach)
	result.set_shader_parameter("joined", joined)
	result.set_shader_parameter("rail", rail)
	if holes:
		result.set_shader_parameter("cut", source.alpha_scissor_threshold)
		result.set_shader_parameter("ground_mark", "RoadMarks" in source.resource_path)
	source.set_meta(key, result)
	return result
