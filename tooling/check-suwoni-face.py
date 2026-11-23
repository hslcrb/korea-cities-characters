# SPDX-License-Identifier: MIT
"""Render face close-ups by replaying the final, paired GLB tracks in Blender.

blender -b -t 8 --python-exit-code 1 --python tooling/check-suwoni-face.py -- suwon.glb /tmp/suwoni-face
"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import studio

args = sys.argv[sys.argv.index("--")+1:]
model, output = (Path(v).resolve() for v in args[:2])
motion = args[2:] == ["--motion"]
assert not args[2:] or motion, args
output.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(model))
scene = bpy.context.scene
arm = next(obj for obj in scene.objects if obj.type == "ARMATURE")
mesh = next(obj for obj in scene.objects if obj.type == "MESH" and obj.visible_get())
keys = mesh.data.shape_keys
face_tracks = {track.name:track for track in keys.animation_data.nla_tracks}
body_tracks = {track.name:track for track in arm.animation_data.nla_tracks}
assert set(face_tracks) == set(body_tracks)
studio.configure(scene,resolution=352 if motion else 700,samples=14 if motion else 28)
scene.cycles.device = "CPU"
scene.cycles.max_bounces = 2
scene.world = bpy.data.worlds.new("Suwoni face studio")
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes.get("Background")
sky.inputs[0].default_value = (.37,.44,.39,1)
sky.inputs[1].default_value = .65
pivot = (.075,-.02,1.92)
studio.area("Key",(-2.4,-3.5,4.4),pivot,185,2.45,(1.,.96,.87))
studio.area("Fill",(2.2,-2.5,2.6),pivot,108,2.8,(.85,.94,1.))
studio.area("Rim",(1.,2.4,3.5),pivot,122,3.0,(1.,.96,.89))
camera = studio.camera("Face",pivot,8,3,2.08)
scene.camera = camera
camera_base = camera.location.copy()
poses = {
    "neutral": ("Idle",.16,{}), "blink": ("Idle",.455,{"Blink":.9}),
    "greeting": ("Wave",.25,{"Smile":.72}), "smile": ("Happy",.25,{"Smile":.91}),
    "bashful": ("Shy",.30,{"Bashful":.9}), "gasp": ("Surprised",.26,{"Gasp":.9}),
    "focus": ("Run",.28,{"Focus":.78}), "jump": ("Jump",.41,{"Gasp":.59}),
}
if motion:
    poses = {
        f"{name.lower()}-{i:02d}": (name,start+(end-start)*i/10,None)
        for name,start,end in (("Idle",.36,.57),("Happy",.02,.53),("Surprised",.01,.62))
        for i in range(11)
    }
bone = arm.pose.bones["head"]
anchor = arm.matrix_world @ bone.head
for label,(name,phase,expected) in poses.items():
    for data, tracks in ((arm.animation_data,body_tracks),(keys.animation_data,face_tracks)):
        data.action = None
        for key,track in tracks.items():
            track.mute = key != name
    strip = body_tracks[name].strips[0]
    frame = strip.frame_start + (strip.frame_end-strip.frame_start)*phase
    scene.frame_set(int(frame),subframe=frame-int(frame))
    evaluated = {block.name:round(block.value,4) for block in keys.key_blocks if block.name!="Basis"}
    if expected is not None:
        assert all(evaluated[key]>=goal for key,goal in expected.items()), (label,evaluated)
        if not expected:
            assert max(evaluated.values()) < .01, (label,evaluated)
    print(label,evaluated,flush=True)
    camera.location = camera_base + (arm.matrix_world @ bone.head - anchor)
    scene.render.filepath = str(output / (label + ".png"))
    bpy.ops.render.render(write_still=True)
