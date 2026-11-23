# SPDX-License-Identifier: MIT
"""Check the exported bow is one connected cloth mesh (UV splits welded for QA).

Run: blender -b --python-exit-code 1 --python tooling/check-bow.py -- goyang.glb
"""
import sys
from pathlib import Path

import bmesh
import bpy

path = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(path))
bow = next(o for o in bpy.context.scene.objects if o.type == "MESH" and "golden bow" in o.name)
mesh = bmesh.new()
try:
    mesh.from_mesh(bow.data)
    bmesh.ops.remove_doubles(mesh, verts=list(mesh.verts), dist=1e-6)
    visited = set()
    pending = [next(iter(mesh.verts))]
    while pending:
        vertex = pending.pop()
        if vertex not in visited:
            visited.add(vertex)
            pending.extend(edge.other_vert(vertex) for edge in vertex.link_edges)
    assert len(visited) == len(mesh.verts), f"Disconnected ribbon: {len(visited)} of {len(mesh.verts)} vertices"
    assert all(edge.is_manifold for edge in mesh.edges), "Ribbon must be a closed cloth volume"
    print(f"Connected manifold ribbon: {len(visited)} welded vertices")
finally:
    mesh.free()
