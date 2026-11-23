# SPDX-License-Identifier: MIT
"""Fingerprint a single source or all scenes in the assembled archive.

Run once for each source to produce JSON, then for the archive, and compare
each archive scene's fingerprint with the corresponding one-scene source.
"""
from array import array
from hashlib import sha256
import json
from pathlib import Path
import sys

import bpy

output = Path(sys.argv[sys.argv.index("--")+1])


def hashed_rows(rows):
    return sha256(json.dumps(rows,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()


def packed(sequence,n,attr):
    file = array("f",[0.])*len(sequence)*n
    sequence.foreach_get(attr,file)
    return sha256(file.tobytes()).hexdigest()


def fingerprint_action(action):
    curves=[]
    for fc in sorted(action.fcurves,key=lambda c:(c.data_path,c.array_index)):
        keys=[(list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation,
               k.handle_left_type,k.handle_right_type) for k in fc.keyframe_points]
        curves.append((fc.data_path,fc.array_index,keys))
    return hashed_rows(curves)


def action_name(action):
    return action.get("archive_source_action",action.name)


def bindings(data):
    if not data:
        return None
    return {
        "action": action_name(data.action) if data.action else None,
        "nla_tracks": [(t.name,t.mute,[(action_name(s.action),s.frame_start,s.frame_end,
                                      s.blend_type,s.extrapolation) for s in t.strips])
                        for t in data.nla_tracks],
    }


def authored_transform(o):
    return (list(o.location),list(o.rotation_euler),list(o.scale),o.rotation_mode)


def fingerprint_scene(scene):
    bpy.context.window.scene = scene
    scene.frame_set(scene.frame_current)
    bpy.context.view_layer.update()
    rig, = [o for o in scene.objects if o.type=="ARMATURE"]
    body, = [o for o in scene.objects if o.type=="MESH" and
             any(m.type=="ARMATURE" and m.object==rig for m in o.modifiers)]
    mesh=body.data
    tex = [n.image for m in mesh.materials for n in m.node_tree.nodes
           if n.type=="TEX_IMAGE" and n.image]
    assert tex and all(img.packed_file for img in tex), "Missing packed texture"
    keys = mesh.shape_keys
    if keys:
        assert keys.library is None
    assert all(o.library is None and (o.data is None or o.data.library is None)
               for o in scene.objects)
    assert all(img.library is None for img in tex)
    prefix = scene.get("archive_source_sha256")
    actions={action_name(a):fingerprint_action(a) for a in bpy.data.actions
             if not prefix or a.get("archive_source_sha256") == prefix}
    return {
        "mesh": {
            "vertices": len(mesh.vertices), "polygons":len(mesh.polygons),
            "positions":packed(mesh.vertices,3,"co"),
            "faces":hashed_rows([tuple(f.vertices) for f in mesh.polygons]),
            "uv": [packed(uv.data,2,"uv") for uv in mesh.uv_layers],
            "weights":hashed_rows([[(g.group,g.weight) for g in v.groups] for v in mesh.vertices]),
        },
        "bones": {bone.name: [list(row) for row in bone.matrix_local] for bone in rig.data.bones},
        "textures": [sha256(img.packed_file.data).hexdigest() for img in tex],
        "studio": [(o.type,authored_transform(o)) for o in
                   sorted(scene.objects,key=lambda o:o.name) if o.type in ("CAMERA","LIGHT")],
        "active_camera": authored_transform(scene.camera),
        "shape_keys": [(k.name,packed(k.data,3,"co")) for k in keys.key_blocks] if keys else [],
        "rig_animation":bindings(rig.animation_data),
        "face_animation":bindings(keys.animation_data) if keys else None,
        "actions": actions,
    }


result = {"active":bpy.context.scene.name,
          "scenes":{scene.name:fingerprint_scene(scene) for scene in bpy.data.scenes}}
output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
print(result["active"],[(name,len(spec["bones"]),len(spec["actions"]),len(spec["shape_keys"]))
                        for name,spec in result["scenes"].items()])
