# SPDX-License-Identifier: MIT
"""Character-agnostic Blender cameras and lighting. No municipality assets."""
from math import cos, radians, sin

import bpy
from mathutils import Vector


def aimed(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    return obj


def camera(name, target, azimuth, elevation, size, distance=9.0):
    az, el = radians(azimuth), radians(elevation)
    x, y, z = target
    location = (x + distance * sin(az) * cos(el), y - distance * cos(az) * cos(el), z + distance * sin(el))
    data = bpy.data.cameras.new(name)
    data.type = "ORTHO"
    data.ortho_scale = size
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    return aimed(obj, target)


def area(name, location, target, power, size, color):
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.shape, data.size, data.color = power, "DISK", size, color
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    return aimed(obj, target)


def configure(scene, resolution=960, samples=48):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.resolution_x = scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
