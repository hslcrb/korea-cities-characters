# SPDX-License-Identifier: MIT
"""Render 10 poses directly from the exported viewer GLB (not the authoring rig).

blender -b -t 6 --python-exit-code 1 --python tooling/check-suwoni-poses.py -- suwon.glb /tmp/suwoni-poses
"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio
import character_lib as L

model, output = (Path(v).resolve() for v in sys.argv[sys.argv.index("--")+1:])
output.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(model))
scene = bpy.context.scene
body = next(o for o in scene.objects if o.type == "MESH" and o.visible_get())
floor_z = min((body.matrix_world @ v.co).z for v in body.data.vertices)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,floor_z-.008))
floor = bpy.context.object
floor.name = "Ground contact preview"
floor.data.materials.append(L.material("Warm ground",(.29,.32,.27),roughness=.98))
arm = next(o for o in scene.objects if o.type == "ARMATURE")
tracks = {track.name: track for track in arm.animation_data.nla_tracks}
studio.configure(scene, resolution=640, samples=30)
scene.cycles.device = "CPU"
scene.cycles.max_bounces = 2
scene.world = bpy.data.worlds.new("Pale grey world")
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes.get("Background")
sky.inputs[0].default_value = (.44, .48, .43, 1)
sky.inputs[1].default_value = .65
pivot = (.075, 0, 1.44)
studio.area("Key",(-2.5,-3,4.5),pivot,185,2.6,(1.,.97,.89))
studio.area("Fill",(2.3,-1.5,2.3),pivot,100,3.3,(.86,.94,1.))
studio.area("Rim",(-.1,2.5,3.4),pivot,145,2.7,(1.,.96,.90))
poses = {
    "Idle": (0.00, 16), "Wave": (0.30, -10), "Happy": (0.28, 17),
    "Shy": (0.32, 21), "Surprised": (0.29, 18), "Walk": (0.50, 40),
    "Run": (0.50, 59), "Jump": (0.46, 23), "Crouch": (0.27, 25),
    "Bow": (0.38, 57),
}
assert set(poses) == set(tracks), tuple(tracks)
arm.animation_data.action = None
for name,(phase,azimuth) in poses.items():
    track = tracks[name]
    for candidate in tracks.values():
        candidate.mute = candidate != track
    strip = track.strips[0]
    frame = strip.frame_start + (strip.frame_end - strip.frame_start)*phase
    scene.frame_set(int(frame), subframe=frame-int(frame))
    scene.camera = studio.camera(name, pivot, azimuth, 8, 3.32)
    scene.render.filepath = str(output / (name + ".png"))
    bpy.ops.render.render(write_still=True)
