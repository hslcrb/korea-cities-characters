# SPDX-License-Identifier: MIT
"""Inspect the shipped GLB in paint and clay under identical grazing light.

blender -b -t 6 --python-exit-code 1 --python tooling/check-macro.py -- suwon.glb /tmp/macros
"""
import json
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio

model, directory = (Path(p).resolve() for p in sys.argv[sys.argv.index("--") + 1:])
output = directory / model.stem
output.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(model))
scene = bpy.context.scene
meshes = [obj for obj in scene.objects if obj.type == "MESH" and obj.visible_get()]


def topology(obj):
    # Attribute splits at GLB UV seams are expected. Audit welded positions.
    mesh = bmesh.new()
    try:
        mesh.from_mesh(obj.data)
        raw = len(mesh.verts)
        bmesh.ops.remove_doubles(mesh, verts=list(mesh.verts), dist=1e-6)
        todo = set(mesh.verts)
        sizes = []
        while todo:
            queue = [todo.pop()]
            count = 0
            while queue:
                vertex = queue.pop()
                count += 1
                for edge in vertex.link_edges:
                    other = edge.other_vert(vertex)
                    if other in todo:
                        todo.remove(other)
                        queue.append(other)
            sizes.append(count)
        return dict(raw=raw, components=sorted(sizes, reverse=True),
                    boundary_edges=sum(e.is_boundary for e in mesh.edges),
                    non_manifold_edges=sum(not e.is_manifold for e in mesh.edges))
    finally:
        mesh.free()


report = {obj.name: topology(obj) for obj in meshes}
(output / "topology.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
print(report)
required = {
    "suwon": ("Suwoni · continuous adult asymmetrical body",),
    "goyang": ("Goyangi · standing body", "Goyangi · golden bow"),
}
assert set(report) == set(required[model.stem]), tuple(report)
for name, stats in report.items():
    assert len(stats["components"]) == 1 and stats["non_manifold_edges"] == 0, name

studio.configure(scene, resolution=768, samples=28)
scene.cycles.use_denoising = False
scene.cycles.device = "CPU"
scene.cycles.max_bounces = 2
scene.world = bpy.data.worlds.new("Neutral macro backdrop")
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (.23, .23, .23, 1)
bg.inputs[1].default_value = .4
clay = bpy.data.materials.new("Neutral clay")
clay.diffuse_color = (.55, .55, .55, 1)
clay.use_nodes = True
shader = clay.node_tree.nodes.get("Principled BSDF")
shader.inputs["Base Color"].default_value = clay.diffuse_color
shader.inputs["Roughness"].default_value = .58
layer = bpy.context.view_layer

shots = {
    "suwon": [
        ("face-front", (.075, 0, 1.98), 0, 3, 2.07),
        ("jaw-oblique", (.08, -.24, 1.83), 51, -15, 1.88),
        ("fingers", (-1.08, -.08, 2.41), -27, 10, .40),
        ("back-neck", (.08, .05, 1.45), 157, 12, 1.25),
    ],
    "goyang": [
        ("face-front", (0, -.20, 1.88), 0, 4, 2.08),
        ("ear-oblique", (.53, -.10, 2.18), 54, 15, 1.28),
        ("ribbon", (.89, .23, .70), 109, 8, .52),
        ("paw-underside", (0, -.06, .10), 5, -73, .64),
    ],
}
for name, pivot, az, el, scale in shots[model.stem]:
    center = Vector(pivot)
    cam = studio.camera(name, pivot, az, el, scale, distance=5.0)
    scene.camera = cam
    rotation = cam.rotation_euler.to_matrix()
    lights = [
        studio.area("Grazing key", center + rotation @ Vector((-2.2, .78, .72)), center, 245, 1.3, (1, 1, 1)),
        studio.area("Soft fill", center + rotation @ Vector((1.5, .18, 2.2)), center, 64, 2.8, (1, 1, 1)),
    ]
    for label, material in (("paint", None), ("clay", clay)):
        layer.material_override = material
        scene.render.filepath = str(output / f"{name}-{label}.png")
        bpy.ops.render.render(write_still=True)
    for light in lights:
        bpy.data.objects.remove(light, do_unlink=True)
