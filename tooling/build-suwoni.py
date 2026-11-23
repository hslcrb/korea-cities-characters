# SPDX-License-Identifier: MIT
"""Build the 수원이 study model: one blended body, authored surface paint, a small
rig and distinct full-body pose clips. Everything is authored from primitives; no official
artwork is traced or embedded.

Run: blender -b --python tooling/build-suwoni.py -- [out.blend] [out.glb]
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import character_lib as L  # noqa: E402
import studio  # noqa: E402
from suwoni_surface import apply_surface  # noqa: E402
from suwoni_actions import build_actions  # noqa: E402
from suwoni_face import add_face_keys, add_expression_tracks, preview_idle  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
blend_path = Path(argv[0] if argv else "build/suwoni-expressions.blend").resolve()
glb_path = Path(argv[1] if len(argv) > 1 else "build/suwoni-expressions.glb").resolve()

blend_path.parent.mkdir(parents=True, exist_ok=True)
glb_path.parent.mkdir(parents=True, exist_ok=True)
scene = L.reset_scene()
coll = L.collection("01 · 수원이 / Suwoni")
rig_coll = L.collection("02 · Rig")

# Flat-color identity palette, with a matte clay response rather than glossy toy plastic.
def matte(name, hexrgb, roughness=0.83):
    color = L.srgb(hexrgb)
    material = L.material(name, color, roughness=roughness)
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Specular IOR Level"].default_value = 0.21
    shader.inputs["Emission Color"].default_value = (*color, 1.0)
    shader.inputs["Emission Strength"].default_value = 0.09
    return material

SKIN = matte("Suwoni · authored adult palette", 0x55A84E)

HEAD_C = Vector((0.075, 0, 1.915))
ROLL = Matrix.Rotation(math.radians(12), 3, "Y")
HEAD_R = (.89, .455, .418)
parts = []

def head_pos(p):
    p=Vector(p)
    # Pull only the posterior surface in; the eye-to-cheek depth remains intact.
    if p.y > -.05:
        p.y = -.05 + (p.y+.05)*.75
    return HEAD_C + ROLL @ p

# Big raised orbital lobes actually change the outer contour; they are remeshed
# into the cheek and brow and the whites are painted on the resulting surface.
parts.append(L.superellipsoid("Head · wide low adult silhouette", (0, 0, 0), HEAD_R, SKIN, coll,
                               112, 56, n=2.58, ny=2.30, deform=head_pos))
for side in (-1, 1):
    cx=.535*side
    parts.append(L.ellipsoid(f"Integrated orbit {side}", (cx,-.276,.141), (.355,.320,.319),
                             SKIN, coll, 72, 38,
                             deform=head_pos))
parts.append(L.ellipsoid("Wrapped wide lower jaw", (0,-.084,-.200), (.851,.421,.247),
                         SKIN, coll, 84, 42, deform=head_pos))

parts.append(L.ellipsoid("Body · tapered adult torso", (.086,.028,1.160), (.335,.254,.477), SKIN, coll, 64, 34,
                         deform=lambda p: Vector((p.x + .14*(p.z-1.15), p.y, p.z))))
parts.append(L.ellipsoid("Body · short broad neck", (.116,.034,1.48), (.283,.259,.247),
                         SKIN, coll, 48, 26))
# Sculpt the neutral silhouette before posing: arms never merge with the cheek.
# Path indices are shared by the skin and skeleton, including elbows and knees.
arms = {
 "R": [(-.155,.016,1.439),(-.288,.006,1.401),(-.414,-.005,1.244),(-.461,-.015,1.066),(-.499,-.049,.858),(-.492,-.089,.686)],
 "L": [(.329,.016,1.439),(.462,.006,1.398),(.567,-.005,1.244),(.628,-.014,1.065),(.660,-.048,.856),(.647,-.087,.687)],
}
legs = {
 "R": [(-.049,.025,.916),(-.102,-.024,.641),(-.133,.018,.417),(-.167,-.083,.226)],
 "L": [(.218,.025,.916),(.271,-.024,.641),(.298,.018,.417),(.327,-.083,.226)],
}

def extremity(name, path, pads, radius, fan, angles):
    wrist=Vector(path[-1])
    axis=(wrist-Vector(path[-2])).normalized()
    across=axis.cross(Vector((0,1,0))).normalized()
    center=wrist+axis*.017
    parts.append(L.ellipsoid(name+" · palm", center, pads, SKIN, coll, 36, 22))
    for i, angle in enumerate(angles):
        t=math.radians(angle)
        d=axis*math.cos(t)+across*math.sin(t)
        base=center+across*(angle/70)*fan*.46+axis*.014
        tip=center+d*(fan + .010*(1-abs(angle)/65)) + Vector((0,-.022,0))
        mid=base.lerp(tip,.53)+Vector((0,-.011,0))
        parts.append(L.tube(f"{name} · digit {i}", (base,mid,tip), (radius,radius*.82,radius*.61), SKIN, coll, 20))
        parts.append(L.ellipsoid(f"{name} · toe pad {i}",tip,(radius*.86,radius*.71,radius*.86),SKIN,coll,18,12))

for side,path in arms.items():
    parts.append(L.tube("Long arm "+side,path,[.091,.086,.069,.055,.045,.036],SKIN,coll,32))
    extremity("Hand "+side,path,(.052,.036,.061),.024,.112,(-58,-20,14,51))
for side,path in legs.items():
    parts.append(L.tube("Long leg "+side,path,[.113,.093,.061,.042],SKIN,coll,32))
    extremity("Foot "+side,path,(.064,.045,.055),.026,.115,(-58,-24,11,49))

body = L.join(parts, "Suwoni · continuous adult asymmetrical body")
L.remesh_union(body, voxel=.012, smooth_iterations=8, smooth_factor=.51, mat=SKIN)
print("body verts",len(body.data.vertices))
apply_surface(body,SKIN,HEAD_C,ROLL)

# Rig follows the authored asymmetrical silhouette, rather than sculpting a
# horizontal T-pose or forcing a symmetric figure onto the reference.
bones = [("hips",(0,0,.70),(.085,.025,1.04),None),
         ("spine",(.085,.025,1.04),(.10,.029,1.45),"hips",True),
         ("head",(.10,.029,1.45),(.075,0,2.12),"spine",True)]
for side in ("L","R"):
    path=arms[side]
    tip=Vector(path[-1])+(Vector(path[-1])-Vector(path[-2])).normalized()*.11
    bones.extend([
        ("arm."+side,path[0],path[3],"spine"),
        ("forearm."+side,path[3],path[5],"arm."+side),
        ("hand."+side,path[5],tip,"forearm."+side),
        ("leg."+side,legs[side][0],legs[side][1],"hips"),
        ("shin."+side,legs[side][1],legs[side][3],"leg."+side,True),
        ("foot."+side,legs[side][3],Vector(legs[side][3])+Vector((0,-.10,-.08)),"shin."+side,True),
    ])
arm=L.build_armature("Suwoni · adult gesture rig",bones,rig_coll)
# Heat follows the connected skin cavities instead of Euclidean shortcuts
# through the air gap from a lowered wrist to the torso.
L.bind(body,arm)
assert all(v.groups for v in body.data.vertices), "Bone heat left unweighted skin"
bpy.context.view_layer.objects.active = body
# Lock the orbital/hindhead core to the head before relaxing the transition.
# The face core must keep its authored shape through the large gesture poses.
def ease(start, end, v):
    t=max(0.0,min(1.0,(v-start)/(end-start)))
    return t*t*(3-2*t)

invroll=ROLL.inverted()
head_group=body.vertex_groups["head"]
spine_group=body.vertex_groups["spine"]
hips_group=body.vertex_groups["hips"]

def blend_weights(vertex, amount, targets):
    if amount < 1e-5:
        return
    weights = {body.vertex_groups[g.group]: g.weight for g in vertex.groups}
    for g in weights.keys() | targets.keys():
        w = (1-amount)*weights.get(g,0.) + amount*targets.get(g,0.)
        if w < 1e-6:
            g.remove([vertex.index])
        else:
            g.add([vertex.index],w,"REPLACE")

for v in body.data.vertices:
    co = v.co
    # The belly is a two-bone torso blend, not collateral damage from raising
    # an arm or lifting a thigh. Let the heat field govern the side creases.
    waist = ease(.81,.94,co.z)*(1-ease(.252,.382,abs(co.x-.086)))*(1-ease(1.35,1.52,co.z))
    spine_weight = ease(.90,1.24,co.z)
    blend_weights(v, waist, {spine_group:spine_weight,hips_group:1-spine_weight})
    x,y,z=invroll @ (co-HEAD_C)
    # The full facial rim (not just the center) follows the head. The new
    # rest arms hang below the chin, so there is no need for a lateral cutout.
    cut = -.456 - .075*ease(.30,.58,abs(x))
    blend_weights(v, ease(cut,cut+.065,z)*ease(1.37,1.46,co.z), {head_group:1.})
bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
bpy.ops.object.vertex_group_smooth(group_select_mode="ALL", factor=.36, repeat=4)
bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL",limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL",lock_active=False)
bpy.ops.object.mode_set(mode="OBJECT")
# ------------------------------------------------------------------ animations
actions = build_actions(L.Animator(arm, scene), body)
print("actions", [a.name for a in actions])
facial_keys = add_face_keys(body, HEAD_C, ROLL)
add_expression_tracks(arm, body, actions, facial_keys)
preview_idle(arm, body)
scene.frame_set(0)

# ------------------------------------------------------------------ studio + export
studio_coll = L.collection("03 · Studio")
plinth_mat = L.material("Studio / Warm pearl", L.srgb(0xE8E6DD), roughness=0.6)
floor_mat = L.material("Studio / Sage", L.srgb(0xB9C2AE), roughness=0.9)
bpy.ops.mesh.primitive_cylinder_add(vertices=120, radius=1.55, depth=0.17, location=(0, 0, 0.042))
plinth = bpy.context.active_object
plinth.name = "Ceramic display plinth"
for c in plinth.users_collection:
    c.objects.unlink(plinth)
studio_coll.objects.link(plinth)
plinth.data.materials.append(plinth_mat)
bpy.context.view_layer.objects.active = plinth
bpy.ops.object.shade_smooth()

bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -0.044))
floor = bpy.context.active_object
floor.name = "Cyclorama floor"
for c in floor.users_collection:
    c.objects.unlink(floor)
studio_coll.objects.link(floor)
floor.data.materials.append(floor_mat)

scene.render.resolution_x = scene.render.resolution_y = 960
scene.cycles.samples = 48
studio.camera("Hero CAMERA", (-.12, 0, 1.30), -11, 3, 3.10)
studio.camera("Front CAMERA", (-.12, 0, 1.30), 0, 0, 3.10)
studio.camera("Side CAMERA", (0, 0, 1.32), 90, 0, 3.30)
studio.camera("Back CAMERA", (0, 0, 1.32), 180, 0, 3.30)
studio.area("Key · silk", (-2.6, -3.4, 4.2), (0, 0, 1.5), 150, 3.0, (1.0, 0.95, 0.88))
studio.area("Fill · sky", (3.4, -2.6, 1.8), (0, 0, 1.4), 45, 4.0, (0.82, 0.88, 1.0))
studio.area("Rim · afternoon", (1.6, 3.6, 3.2), (0, 0, 1.7), 70, 3.0, (1.0, 0.92, 0.86))
scene.camera = bpy.data.objects["Hero CAMERA"]

bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)
print("saved", blend_path)

arm.animation_data.action = None
for pose_bone in arm.pose.bones:
    pose_bone.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
# glTF has one animation per named body+face NLA pair.
L.export_glb(glb_path, [arm, body], with_animation=True, with_texcoords=True,
             animation_mode="NLA_TRACKS", morph_normals=True)
print("exported", glb_path, glb_path.stat().st_size)
