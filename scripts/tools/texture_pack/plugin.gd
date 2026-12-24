@tool
extends EditorPlugin

class AndroidTextures extends EditorExportPlugin:
	var count := 0
	var saved := 0

	func _get_name() -> String:
		return "AndroidTextures"

	func _export_begin(_features: PackedStringArray, _debug: bool, _path: String, _flags: int) -> void:
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tmp"))
		count = 0
		saved = 0

	func _export_file(path: String, _type: String, features: PackedStringArray) -> void:
		if not "android" in features or path.get_extension() not in ["jpg", "webp"]:
			return
		var config := ConfigFile.new()
		if config.load(path + ".import") != OK or not config.has_section_key("remap", "path.etc2"):
			return
		var source: String = config.get_value("remap", "path.etc2")
		var data := FileAccess.get_file_as_bytes(source)
		if data.size() < 52 or data.slice(0,4).get_string_from_ascii() != "GST2":
			return
		var width := data.decode_u16(40)
		var height := data.decode_u16(42)
		var levels := data.decode_u32(44)
		var format := data.decode_u32(48)
		if data.decode_u32(4) != 1 or data.decode_u32(36) != 0 or format not in [Image.FORMAT_ETC2_RGB8, Image.FORMAT_ETC2_RGBA8]:
			return
		if data.decode_u32(8) != width or data.decode_u32(12) != height:
			return
		var image := Image.create_from_data(width, height, levels > 0, format as Image.Format, data.slice(52))
		if image == null or image.get_mipmap_count() != levels:
			return
		var tmp := "res://tmp/texture_pack_%d.res" % OS.get_process_id()
		var texture := ImageTexture.create_from_image(image)
		if ResourceSaver.save(texture, tmp, ResourceSaver.FLAG_COMPRESS) != OK:
			push_error("Texture export failed for " + path)
			return
		var packed := _blocks(FileAccess.get_file_as_bytes(tmp))
		DirAccess.remove_absolute(ProjectSettings.globalize_path(tmp))
		if packed.is_empty() or packed.size() >= data.size():
			return
		add_file(path + ".res", packed, true)
		count += 1
		saved += data.size() - packed.size()

	# Godot 4 compressed resource container. Longer Zstandard blocks use the
	# repeated texels in neighbouring rows. Keep the reader's working set small.
	const BLOCK := 65536

	func _blocks(source: PackedByteArray) -> PackedByteArray:
		if source.slice(0,4).get_string_from_ascii() != "RSCC" or source.decode_u32(4) != FileAccess.COMPRESSION_ZSTD:
			return source
		var small := source.decode_u32(8)
		var length := source.decode_u32(12)
		if small != 4096 or length % small == 0:
			return source
		var pieces := floori(length / float(small)) + 1
		var pos := 16 + pieces*4
		var raw := PackedByteArray()
		for i in pieces:
			var size := source.decode_u32(16+i*4)
			raw.append_array(source.slice(pos,pos+size).decompress(mini(small, length-i*small), FileAccess.COMPRESSION_ZSTD))
			pos += size
		if raw.size() != length:
			return source
		var chunks := floori(length / float(BLOCK)) + 1
		var result := "RSCC".to_ascii_buffer()
		result.resize(16 + chunks * 4)
		result.encode_u32(4, FileAccess.COMPRESSION_ZSTD)
		result.encode_u32(8, BLOCK)
		result.encode_u32(12, length)
		for i in chunks:
			var block := raw.slice(BLOCK*i, BLOCK*(i+1)).compress(FileAccess.COMPRESSION_ZSTD)
			result.encode_u32(16 + i*4, block.size())
			result.append_array(block)
		result.append_array("RSCC".to_ascii_buffer())
		return result

	func _export_end() -> void:
		print("AndroidTextures packed ", count, " saved ", saved, " bytes")


var textures := AndroidTextures.new()


func _enter_tree() -> void:
	add_export_plugin(textures)


func _exit_tree() -> void:
	remove_export_plugin(textures)
