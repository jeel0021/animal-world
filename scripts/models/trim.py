"""Remove buried building faces and weld the tiny rings at the tips of palm fruit.
Only applied to the eight inspected sources. Run inspect.sh after rebuilding.
"""
import bmesh
import bpy
import numpy as np

BUILDINGS = {'TileHouseA', 'TileHouseB', 'TileHouseC', 'TileHouseLow', 'Haveli', 'VillageHouse'}
PALMS = {'Nature': 'Palm', 'Wild': 'Coconut'}


def buried_faces(mesh):
    """Only a closed convex shell can hide a triangle on the strength of its three vertices."""
    mesh.faces.ensure_lookup_table()
    vertices = np.array([v.co[:] for v in mesh.verts])
    faces = np.array([[v.index for v in f.verts] for f in mesh.faces])
    remaining = set(mesh.faces)
    hidden = set()
    while remaining:
        shell = set()
        todo = [remaining.pop()]
        while todo:
            face = todo.pop()
            shell.add(face)
            for edge in face.edges:
                for other in edge.link_faces:
                    if other in remaining:
                        remaining.remove(other)
                        todo.append(other)
        if not all(edge.is_contiguous for face in shell for edge in face.edges):
            continue
        ids = [f.index for f in shell]
        points = vertices[faces[ids].ravel()]
        normals = np.array([f.normal[:] for f in shell])
        offsets = (normals*points[::3]).sum(1)
        if (points @ normals.T - offsets).max() > 1e-5:
            continue
        inside = ((vertices >= points.min(0)-1e-6) & (vertices <= points.max(0)+1e-6)).all(1)
        inside[inside] = (vertices[inside] @ normals.T - offsets <= 1e-6).all(1)
        for i in np.flatnonzero(inside[faces].all(1)):
            face = mesh.faces[int(i)]
            if face in shell:
                continue
            gap = vertices[faces[i]].mean(0) @ normals.T - offsets
            # Keep coincident outward faces. Opposing faces meet inside the solid.
            if gap.max() < -1e-5 or np.dot(normals[gap.argmax()], face.normal) < -.999:
                hidden.add(face)
    return hidden


def trim(name):
    if name not in BUILDINGS and name not in PALMS:
        return
    data = bpy.data.objects[PALMS.get(name, 'Body')].data
    mesh = bmesh.new()
    mesh.from_mesh(data)
    if name in PALMS:
        bmesh.ops.remove_doubles(mesh, verts=list(mesh.verts), dist=.0021)
    else:
        hidden = buried_faces(mesh)
        if name == 'TileHouseC':
            # Preserve the long joins at the stair and landing.
            hidden = {f for f in hidden if max(e.calc_length() for e in f.edges) < .45}
        bmesh.ops.delete(mesh, geom=list(hidden), context='FACES')
    mesh.to_mesh(data)
    mesh.free()
