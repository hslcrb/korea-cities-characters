# SPDX-License-Identifier: MIT
"""Build the 수원이 study model: one blended body, authored surface paint, a small
rig and five emotion clips. Everything is authored from primitives; no official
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

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
blend_path = Path(argv[0] if argv else "suwoni-private-study.blend").resolve()
glb_path = Path(argv[1] if len(argv) > 1 else "suwon.glb").resolve()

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
arms = {
 "R": [(-.080,.033,1.425),(-.349,.036,1.521),(-.670,.012,1.684),(-.918,-.026,1.902),(-1.052,-.066,2.155),(-1.076,-.076,2.327)],
 "L": [(.312,.039,1.444),(.438,.035,1.373),(.466,-.004,1.178),(.508,-.045,.964),(.628,-.092,.786),(.778,-.123,.721)],
}
legs = {
 "R": [(-.030,.029,.890),(-.130,-.065,.669),(-.274,-.164,.504),(-.504,-.242,.419)],
 "L": [(.204,.019,.916),(.254,.039,.641),(.319,.043,.422),(.366,.003,.238)],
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
        ("forearm."+side,path[3],path[5],"arm."+side,True),
        ("hand."+side,path[5],tip,"forearm."+side,True),
        ("leg."+side,legs[side][0],legs[side][-1],"hips"),
    ])
arm=L.build_armature("Suwoni · adult gesture rig",bones,rig_coll)
zones={"head":(-1.02,1.16,-.82,.68,1.54,2.53),
       "spine":(-.30,.44,-.30,.30,1.03,1.56),
       "hips":(-.32,.43,-.30,.30,.68,1.15),
       "arm.R":(-1.10,.02,-.3,.27,1.34,2.33),
       "forearm.R":(-1.18,-.82,-.3,.3,1.8,2.45),
       "hand.R":(-1.28,-.96,-.3,.3,2.29,2.56),
       "arm.L":(.30,.72,-.3,.27,.92,1.58),
       "forearm.L":(.45,.87,-.3,.27,.65,1.01),
       "hand.L":(.65,.99,-.3,.3,.58,.83),
       "leg.L":(.1,.63,-.35,.35,.08,1.01),
       "leg.R":(-.68,.08,-.39,.28,.30,1.01)}
L.bind_distance(body,arm,radii={"head":.55,"spine":.30,"hips":.26},
                zones=zones,smooth_iterations=6,smooth_factor=.45)
# Lock the orbital/hindhead core to the head before relaxing the transition.
# The raised arm runs close to the left cheek in this pose but must not drive it.
def ease(start, end, v):
    t=max(0.0,min(1.0,(v-start)/(end-start)))
    return t*t*(3-2*t)

invroll=ROLL.inverted()
head_group=body.vertex_groups["head"]
for v in body.data.vertices:
    x,y,z=invroll @ (v.co-HEAD_C)
    t=(1-ease(.73,.97,abs(x)))*ease(-.48,-.26,z)
    if t < 1e-5:
        continue
    weights=[(body.vertex_groups[g.group],g.weight) for g in v.groups]
    own=sum(w for g,w in weights if g==head_group)
    for g,w in weights:
        if g!=head_group:
            if t>0.99999:
                g.remove([v.index])
            else:
                g.add([v.index],w*(1-t),"REPLACE")
    head_group.add([v.index],t+(1-t)*own,"REPLACE")
bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
bpy.ops.object.vertex_group_smooth(group_select_mode="ALL", factor=.54, repeat=16)
bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL",limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL",lock_active=False)
bpy.ops.object.mode_set(mode="OBJECT")
# ------------------------------------------------------------------ animations
anim = L.Animator(arm, scene)



def idle():
    anim.start("Idle")
    rest = {"hips": {"scale": (1, 1, 1)}, "spine": {"scale": (1, 1, 1), "rot": (0, 0, 0)},
            "head": {"rot": (0, 0, 0)}, "arm.L": {"rot": (0, 0, 0)}, "arm.R": {"rot": (0, 0, 0)},
            "hand.L": {"rot": (0, 0, 0)}, "hand.R": {"rot": (0, 0, 0)}}
    anim.pose(0, rest)
    anim.pose(26, {"hips": {"loc": (0, 0, 0.014)}, "spine": {"scale": (1.012, 1.012, 1.026)},
                   "head": {"rot": (-2.0, 1.5, 2.0)}, "arm.L": {"rot": (0, 0, 3.0)}, "arm.R": {"rot": (0, 0, -3.0)}})
    anim.pose(56, {"hips": {"loc": (0, 0, -0.008)}, "spine": {"scale": (0.996, 0.996, 0.988)},
                   "head": {"rot": (1.6, -1.5, -1.8)}, "arm.L": {"rot": (0, 0, -2.0)}, "arm.R": {"rot": (0, 0, 2.0)}})
    anim.pose(80, {"hips": {"loc": (0, 0, 0.008)}, "spine": {"scale": (1.005, 1.005, 1.014)},
                   "head": {"rot": (-1.0, 0.8, 1.0)}})
    anim.pose(100, rest)
    return anim.finish(100, "Idle")


def happy():
    anim.start("Happy")
    rest = {"spine": {"scale": (1, 1, 1)}, "head": {"rot": (0, 0, 0)},
            "arm.L": {"rot": (0, 0, 0)}, "arm.R": {"rot": (0, 0, 0)}}
    anim.pose(0, rest)
    anim.pose(8, {"hips": {"loc": (0, 0, -0.025)}, "spine": {"scale": (1.06, 1.06, 0.93)}, "head": {"rot": (5, 0, 0)},
                  "arm.L": {"rot": (-4.25, -4.08, 5.52)}, "arm.R": {"rot": (-4.25, 4.08, -5.52)}})
    anim.pose(18, {"hips": {"loc": (0, 0, 0.18)}, "spine": {"scale": (0.95, 0.95, 1.10)}, "head": {"rot": (-8, 0, 0)},
                   "arm.L": {"rot": (-5.10, 7.92, 5.40)}, "arm.R": {"rot": (-5.10, -7.92, -5.40)},
                   "hand.L": {"rot": (-9.35, 17.52, 4.50)}, "hand.R": {"rot": (-9.35, -17.52, -4.50)}})
    anim.pose(28, {"spine": {"scale": (1.05, 1.05, 0.95)}, "head": {"rot": (3, 0, 3)},
                   "arm.L": {"rot": (-4.25, -1.68, 5.70)}, "arm.R": {"rot": (-4.25, 1.68, -5.70)}})
    anim.pose(38, {"hips": {"loc": (0, 0, 0.15)}, "spine": {"scale": (0.96, 0.96, 1.08)}, "head": {"rot": (-7, 0, -3)},
                   "arm.L": {"rot": (-4.76, 8.64, 5.52)}, "arm.R": {"rot": (-4.76, -8.64, -5.52)},
                   "hand.L": {"rot": (-8.50, 18.24, 4.68)}, "hand.R": {"rot": (-8.50, -18.24, -4.68)}})
    anim.pose(50, {"spine": {"scale": (1.03, 1.03, 0.97)}, "head": {"rot": (2, 0, 0)},
                   "arm.L": {"rot": (-4.25, -2.88, 5.70)}, "arm.R": {"rot": (-4.25, 2.88, -5.70)}})
    anim.pose(62, rest)
    return anim.finish(62, "Happy")


def wave():
    anim.start("Wave")
    for frame, y, roll in ((0,0,0),(12,-8,4),(23,13,-5),(33,-11,7),(44,12,-4),(56,0,0),(72,0,0)):
        anim.pose(frame, {"arm.R":{"rot":(0,y*.24,0)},
                          "forearm.R":{"rot":(0,y*.48,0)},
                          "hand.R":{"rot":(0,y,roll)},
                          "head":{"rot":(0,roll*.25,roll*.30)}})
    return anim.finish(72, "Wave")


def shy():
    anim.start("Shy")
    anim.pose(0, {"head": {"rot": (0, 0, 0)}, "spine": {"rot": (0, 0, 0), "scale": (1, 1, 1)},
                  "arm.L": {"rot": (0, 0, 0)}, "arm.R": {"rot": (0, 0, 0)}, "hips": {"loc": (0, 0, 0)}})
    anim.pose(18, {"head": {"rot": (10, 0, -4)}, "spine": {"rot": (4, 4, 0), "scale": (0.985, 0.985, 0.975)},
                   "arm.L": {"rot": (-13.60, -0.96, 2.52)}, "arm.R": {"rot": (-13.60, 0.96, -2.52)},
                   "hips": {"loc": (0, 0, -0.02)}})
    anim.pose(38, {"head": {"rot": (11, 0, 6)}, "spine": {"rot": (5, -4, 0), "scale": (0.98, 0.98, 0.97)},
                   "arm.L": {"rot": (-14.45, 0.00, 2.16)}, "arm.R": {"rot": (-14.45, -0.00, -2.16)},
                   "hips": {"loc": (0, 0, -0.025)}})
    anim.pose(58, {"head": {"rot": (10, 0, -4)}, "spine": {"rot": (4, 4, 0), "scale": (0.985, 0.985, 0.975)},
                   "arm.L": {"rot": (-13.60, -0.96, 2.52)}, "arm.R": {"rot": (-13.60, 0.96, -2.52)},
                   "hips": {"loc": (0, 0, -0.02)}})
    anim.pose(80, {"head": {"rot": (0, 0, 0)}, "spine": {"rot": (0, 0, 0), "scale": (1, 1, 1)},
                   "arm.L": {"rot": (0, 0, 0)}, "arm.R": {"rot": (0, 0, 0)}, "hips": {"loc": (0, 0, 0)}})
    return anim.finish(80, "Shy")


def surprised():
    anim.start("Surprised")
    anim.pose(0, {"head": {"rot": (0, 0, 0)}, "spine": {"scale": (1, 1, 1)},
                  "arm.L": {"rot": (0, 0, 0)}, "arm.R": {"rot": (0, 0, 0)}, "hand.L": {"rot": (0, 0, 0)},
                  "hand.R": {"rot": (0, 0, 0)}})
    anim.pose(4, {"hips": {"loc": (0, 0, -0.03)}, "spine": {"scale": (1.07, 1.07, 0.92)}, "head": {"rot": (7, 0, 0)}})
    anim.pose(12, {"hips": {"loc": (0, 0, 0.23)}, "spine": {"scale": (0.92, 0.92, 1.12)}, "head": {"rot": (-15, 0, 0)},
                   "arm.L": {"rot": (-7.65, 4.32, 5.10)}, "arm.R": {"rot": (-7.65, -4.32, -5.10)},
                   "hand.L": {"rot": (-12.75, 11.52, 3.90)}, "hand.R": {"rot": (-12.75, -11.52, -3.90)}})
    anim.pose(22, {"hips": {"loc": (0, 0, 0.07)}, "spine": {"scale": (1.0, 1.0, 1.0)}, "head": {"rot": (-6, 0, -4)},
                   "arm.L": {"rot": (-5.10, 3.12, 5.52)}, "arm.R": {"rot": (-5.10, -3.12, -5.52)}})
    anim.pose(32, {"hips": {"loc": (0, 0, 0.05)}, "head": {"rot": (-5, 0, 4)},
                   "arm.L": {"rot": (-4.25, 4.80, 5.70)}, "arm.R": {"rot": (-4.25, -4.80, -5.70)}})
    anim.pose(46, {"head": {"rot": (0, 0, 0)}, "spine": {"scale": (1, 1, 1)},
                   "arm.L": {"rot": (0, 0, 0)}, "arm.R": {"rot": (0, 0, 0)}, "hand.L": {"rot": (0, 0, 0)},
                   "hand.R": {"rot": (0, 0, 0)}})
    return anim.finish(46, "Surprised")


actions = [idle(), happy(), wave(), shy(), surprised()]
print("actions", [a.name for a in actions])
arm.animation_data.action = actions[0]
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

L.export_glb(glb_path, [arm, body], with_animation=True, with_texcoords=True)
print("exported", glb_path, glb_path.stat().st_size)
