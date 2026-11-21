"""Export only the character, excluding cameras, lights and plinth."""
from pathlib import Path
import sys
import bpy

dst=Path(sys.argv[sys.argv.index("--")+1]).resolve()
asset=next(c for c in bpy.context.scene.collection.children if c.name.startswith("01 ·"))
bpy.ops.object.select_all(action="DESELECT")
for o in tuple(asset.all_objects):
    bpy.context.view_layer.objects.active=o
    o.select_set(True)
    if o.type=="CURVE":
        bpy.ops.object.convert(target="MESH")
    bpy.ops.object.select_all(action="DESELECT")
for o in asset.all_objects:
    if o.type=="MESH":
        o.select_set(True)
        for mod in list(o.modifiers):
            if mod.type=="WEIGHTED_NORMAL":
                o.modifiers.remove(mod)
bpy.ops.export_scene.gltf(filepath=str(dst),export_format="GLB",use_selection=True,export_apply=True,
    export_animations=False,export_texcoords=False,export_cameras=False,export_lights=False)
