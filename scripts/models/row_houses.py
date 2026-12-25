"""Light bodies of the houses that fill whole streets. Same UV, same paint, far fewer triangles.
Small blocks under the eaves at the sides and back go first. The base, the ledges, the roof and its rim stay as they are, the rest is thinned.

    blender -b --factory-startup --python-exit-code 1 -P scripts/models/row_houses.py
"""
from pathlib import Path

import bmesh
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ROWS = {'tile_house_a': ('TileHouseA', 0, 0), 'shop_house': ('ShopHouse', 345, 26)}  # thinned to so many triangles, and up to how many a large part stays whole. 0: never thinned


def islands(mesh):
    left = set(mesh.faces)
    while left:
        todo, found = [left.pop()], []
        while todo:
            face = todo.pop()
            found.append(face)
            for edge in face.edges:
                for near in edge.link_faces:
                    if near in left:
                        left.remove(near)
                        todo.append(near)
        yield found


def panel(mesh, part):
    """One flat panel in place of a wall with carved windows. The paint already shows them, and nothing can slit."""
    mesh.normal_update()
    uv = mesh.loops.layers.uv.active
    points = [loop.vert.co for face in part for loop in face.loops]
    back = points[0].y > 1
    y = (max if back else min)(p.y for p in points)
    flat = [(l.vert.co.x, l.vert.co.z, 1, *l[uv].uv) for f in part if abs(f.normal.y) > .99
            for l in f.loops if abs(l.vert.co.y - y) < .004]
    table = np.array(flat)
    turn, *_ = np.linalg.lstsq(table[:, :3], table[:, 3:], rcond=None)
    assert np.abs(table[:, :3] @ turn - table[:, 3:]).max() < .004, 'the wall is not painted flat'
    x0, x1 = min(p.x for p in points), max(p.x for p in points)
    z0, z1 = min(p.z for p in points), max(p.z for p in points)
    deep = (min if back else max)(p.y for p in points)
    way = -1 if back else 1
    rims = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    front, inner = [[mesh.verts.new((x, at, z)) for x, z in rims] for at in (y, deep)]
    faces = [mesh.faces.new(front[::way])]
    for k in range(4):  # the edges of the panel, back to the wall behind it
        n = (k + 1) % 4
        faces.append(mesh.faces.new([front[n], front[k], inner[k], inner[n]][::way]))
    for face in faces:
        for loop in face.loops:
            at = loop.vert.co
            loop[uv].uv = np.array((at.x - np.sign(at.x) * abs(at.y - y), at.z, 1)) @ turn
    return faces


for folder, (name, most, whole) in ROWS.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / f'assets/{folder}/{name}.glb'))
    body = next(o for o in bpy.data.objects if o.type == 'MESH' and 'col' not in o.name)
    before = [tuple(corner) for corner in (body.bound_box[0], body.bound_box[6])]
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=.002)
    gone, plain, walls = [], [], []
    for part in islands(mesh):
        points = [v.co for f in part for v in f.verts]
        sizes = sorted(max(p[a] for p in points) - min(p[a] for p in points) for a in range(3))
        size = sizes[2]
        if name == 'TileHouseA':
            sill = 1.3 < size < 1.5 and sizes[1] < .2
            if size < .26 or sill and points[0].y > 1:
                gone += part
            elif len(part) > 100:
                walls.append(part)
            else:
                plain += part
        elif size < .45 and min(p.y for p in points) > .15:  # eaves blocks and the round drain
            gone += part
        elif size > 4 and (len(part) <= whole or sizes[1] < .3 and len(part) <= 26):
            plain += part
    for part in walls:
        plain += panel(mesh, part)
        gone += part
    bmesh.ops.delete(mesh, geom=gone, context='FACES')
    kept = body.copy()
    kept.data = body.data.copy()
    bpy.context.collection.objects.link(kept)
    stay = {f for f in plain}
    both = mesh.copy()
    marks = [f in stay for f in mesh.faces]
    both.faces.ensure_lookup_table()
    bmesh.ops.delete(both, geom=[f for f, m in zip(both.faces, marks) if not m], context='FACES')
    both.to_mesh(kept.data)
    both.free()
    bmesh.ops.delete(mesh, geom=plain, context='FACES')
    mesh.to_mesh(body.data)
    most -= len(kept.data.polygons)
    count = len(mesh.faces)
    mesh.free()
    bpy.context.view_layer.objects.active = body
    if most > 0:
        less = body.modifiers.new('Less', 'DECIMATE')
        less.ratio = most / count
        less.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier='Less')
    bpy.ops.object.select_all(action='DESELECT')
    kept.select_set(True)
    body.select_set(True)
    bpy.ops.object.join()
    for point in body.data.vertices:  # stand on the ground again
        if point.co.z < .1:
            point.co.z = 0
    if body.data.has_custom_normals:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    body.data.shade_flat()
    after = [tuple(corner) for corner in (body.bound_box[0], body.bound_box[6])]
    assert all(abs(a - b) < .12 for p, q in zip(before, after) for a, b in zip(p, q)), (before, after)
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    body.name = body.data.name = name + '_Row'
    bpy.ops.export_scene.gltf(filepath=str(ROOT / f'assets/{folder}/{name}_Row.glb'), use_selection=True,
                              export_materials='NONE', export_yup=True)
    print('ROW', name, len(body.data.polygons), 'triangles,', len(gone), 'hidden ones gone')
