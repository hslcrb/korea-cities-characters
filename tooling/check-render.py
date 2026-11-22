# SPDX-License-Identifier: MIT
"""Render turntable / emotion check frames from a character .blend.

Usage: blender -b file.blend --python tooling/check-render.py -- outdir [engine] [samples]
Renders front, three-quarter, side, back and, when actions exist, one frame per action.
"""
import sys
from math import radians, sin, cos
from pathlib import Path

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
outdir = Path(argv[0]).resolve() if argv else Path("build/check")
engine = argv[1] if len(argv) > 1 else "CYCLES"
samples = int(argv[2]) if len(argv) > 2 else 24
outdir.mkdir(parents=True, exist_ok=True)

scene = bpy.context.scene
scene.render.engine = engine
scene.render.resolution_x = scene.render.resolution_y = 560
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.file_format = "PNG"
if engine == "CYCLES":
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.cycles.device = "CPU"
    scene.cycles.max_bounces = 2
    scene.render.use_persistent_data = False

# world background
world = scene.world or bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.93, 0.94, 0.92, 1)
    bg.inputs[1].default_value = 0.7

# subject bounds: meshes in the first character collection only
subject = []
for coll in scene.collection.children:
    if coll.name.startswith("01"):
        subject += [o for o in coll.all_objects if o.type == "MESH"]
if not subject:
    subject = [o for o in scene.objects if o.type == "MESH"]
pts = []
for o in subject:
    for c in o.bound_box:
        pts.append(o.matrix_world @ Vector(c))
if pts:
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    center = (lo + hi) / 2
    size = max(hi - lo)
else:
    center, size = Vector((0, 0, 1)), 2.6
print("subject bounds", lo, hi, "size", size)

cam_data = bpy.data.cameras.new("CheckCam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = size * 1.18
cam = bpy.data.objects.new("CheckCam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

key = bpy.data.lights.new("CheckKey", "AREA")
key.energy = 150
key.size = 3.2
key_obj = bpy.data.objects.new("CheckKey", key)
key_obj.location = center + Vector((-2.4, -3.0, 3.4))
scene.collection.objects.link(key_obj)
key_obj.rotation_euler = (center - key_obj.location).to_track_quat("-Z", "Y").to_euler()

fill = bpy.data.lights.new("CheckFill", "AREA")
fill.energy = 45
fill.size = 4.0
fill_obj = bpy.data.objects.new("CheckFill", fill)
fill_obj.location = center + Vector((3.2, -2.2, 1.4))
scene.collection.objects.link(fill_obj)
fill_obj.rotation_euler = (center - fill_obj.location).to_track_quat("-Z", "Y").to_euler()

rim = bpy.data.lights.new("CheckRim", "AREA")
rim.energy = 70
rim.size = 3.0
rim_obj = bpy.data.objects.new("CheckRim", rim)
rim_obj.location = center + Vector((1.0, 3.2, 2.6))
scene.collection.objects.link(rim_obj)
rim_obj.rotation_euler = (center - rim_obj.location).to_track_quat("-Z", "Y").to_euler()


def shot(name, azimuth, elevation=6.0):
    az, el = radians(azimuth), radians(elevation)
    d = size * 2.6
    cam.location = center + Vector((d * sin(az) * cos(el), -d * cos(az) * cos(el), d * sin(el)))
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    import time
    scene.render.filepath = str(outdir / f"{name}-{int(time.time())}.png")
    bpy.ops.render.render(write_still=True)
    print("rendered", scene.render.filepath)


for label, az in (("front", 0), ("threequarter", 34), ("side", 90), ("back", 180)):
    shot(label, az)

# animations: one frame per action at its middle
armatures = [o for o in scene.objects if o.type == "ARMATURE"]
if armatures and bpy.data.actions:
    arm = armatures[0]
    if not arm.animation_data:
        arm.animation_data_create()
    for action in bpy.data.actions:
        arm.animation_data.action = action
        start, end = action.frame_range
        scene.frame_set(int(start + (end - start) * 0.45))
        shot("action-" + action.name.split("|")[-1].strip(), 30)
    arm.animation_data.action = None
