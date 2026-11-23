# SPDX-License-Identifier: MIT
"""Build the 수원이 study model: one blended body, flush face decals, a small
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

SKIN = matte("01 · Leaf · BS05", 0x8BC784)
DEEP = matte("02 · Contour leaf · BS05", 0x75A86B)
CREAM = matte("03 · Cream chin · BS05", 0xF2EBA5)
INK = matte("04 · Graphite · BS05", 0x4F4D4D)
BLUSH = matte("05 · Peach · BS05", 0xF7C7B0)
MOUTH = matte("06 · Coral · BS05", 0xE69476)
WHITE = matte("07 · Eggshell eyes", 0xFFFCF4)

HEAD_C = Vector((0.0, 0.015, 1.81))
HEAD_R = Vector((0.951, 0.705, 0.529))
SHOULDER = Vector((0.277, -0.02, 1.172))
WRIST = Vector((0.553, -0.077, 0.812))
parts = []

def head_deform(p):
    q = p.copy()
    zz = (q.z - HEAD_C.z) / HEAD_R.z
    # Round-square brow and jaw: the licensed goods show almost vertical cheek sides
    # and a broad continuous chin, not the previous round ball with eye spheres.
    q.x *= 1 + 0.035 * math.exp(-((zz + 0.43) / 0.40) ** 2)
    if zz > 0.22:
        crown = math.exp(-(q.x / 0.37) ** 4)
        eye_bumps = math.exp(-((abs(q.x) - 0.51) / 0.27) ** 2)
        crest = (max(0, min(1, (zz - 0.22) / 0.78))) ** 1.17
        q.z += crest * (0.088 * eye_bumps - 0.060 * crown)
    if q.y < 0:
        q.y *= 1 + 0.075 * math.exp(-((zz + 0.45) / 0.40) ** 2 - (q.x / 0.76) ** 4)
    return q

parts.append(L.superellipsoid("Head · uninterrupted rounded-square", HEAD_C, HEAD_R, SKIN, coll,
                              112, 56, n=3.45, ny=2.2, deform=head_deform))
parts.append(L.ellipsoid("Body · small pear", (0, 0.015, 0.858), (0.375, 0.308, 0.436), SKIN, coll, 56, 28,
                         deform=lambda p: Vector((p.x * (1 + .15 * max(0, .89 - p.z)),
                                                  p.y * (1 + .14 * max(0, .89 - p.z)), p.z))))
parts.append(L.ellipsoid("Body · continuous neck", (0, 0.009, 1.195), (0.315, 0.269, 0.253),
                         SKIN, coll, 48, 24))
for side in (-1, 1):
    sx = side
    elbow = (0.440 * sx, -0.057, 0.988)
    parts.append(L.tube(f"Arm {side}", [(0.169 * sx, 0.009, 1.211), (0.315 * sx, -0.025, 1.122),
           elbow, (WRIST.x * sx, WRIST.y, WRIST.z)], [0.121, 0.117, 0.099, 0.085], SKIN, coll, 26))
    hand_c = Vector((0.584 * sx, -0.098, 0.758))
    parts.append(L.ellipsoid(f"Palm {side}", hand_c, (0.107, 0.095, 0.104), SKIN, coll, 36, 18,
                  rot=Matrix.Rotation(math.radians(-24 * side), 3, "Y")))
    for digit, spread in enumerate((-1.0, 0.0, 1.0)):
        tip = hand_c + Vector(((0.042 + 0.054 * spread) * sx, -0.03 - 0.025 * abs(spread), -0.065))
        parts.append(L.ellipsoid(f"Soft finger {side}/{digit}", tip, (0.046, 0.056, 0.069),
                                SKIN, coll, 24, 12,
                                rot=Matrix.Rotation(math.radians((-20 - 10 * spread) * side), 3, "Y")))
    leg_c = Vector((0.171 * sx, 0.006, 0.249))
    parts.append(L.ellipsoid(f"Leg {side}", leg_c, (0.119, 0.129, 0.265), SKIN, coll, 40, 22,
                             rot=Matrix.Rotation(math.radians(-5 * side), 3, "Y")))
    foot_c = Vector((0.187 * sx, -0.121, 0.094))
    parts.append(L.ellipsoid(f"Wide frog foot {side}", foot_c, (0.152, 0.197, 0.093), SKIN, coll, 44, 22))
    for k, spread in enumerate((-1.0, 0.0, 1.0)):
        toe = foot_c + Vector((.078 * spread * sx, -.142 + .028 * abs(spread), -.016))
        parts.append(L.ellipsoid(f"Round toe {side}/{k}", toe, (0.062, 0.073, 0.058),
                                 SKIN, coll, 24, 12))

body = L.join(parts, "Suwoni · body")
L.remesh_union(body, voxel=0.0138, smooth_iterations=4, smooth_factor=0.50, mat=SKIN)
print("body verts", len(body.data.vertices))

# ------------------------------------------------------------------ face decals
face_parts = []

# The chin is a continuous broad cream band. A thin green edge restores the
# illustrated definition without placing a heavy stroke around the whole mesh.
def cream_band(u, v):
    t = min(abs(u / 0.749), 1.0)
    return L.ellipse_mask(0.749, 0.238, n=2.9)(u,v) and v < 0.129 + 0.086 * t ** 2

def dark_band(u, v):
    return cream_band(u / 1.018, v / 1.048)

def smile(u, v):
    t = min(abs(u / 0.494), 1.0)
    if t >= 1:
        return False
    # Raised crescent corners, smooth upper edge and deep, broader central smile.
    top = 0.064 + 0.055*t**2
    lower = -0.119 * math.sqrt(1-t*t) + 0.115*t**2
    return lower < v < top

def decal(name, xy, mask, material, lift, steps_theta=104, steps_r=15):
    p = L.project_patch(name, body, xy, mask, material, coll, right=(1,0,0), up=(0,0,1),
                        normal=(0,1,0), steps_theta=steps_theta, steps_r=steps_r, offset=lift)
    if p is None:
        raise RuntimeError("decal failed: " + name)
    return p

face_parts += [
    decal("Jaw · illustrated green definition", (0.0, 1.578), dark_band, DEEP, .0035),
    decal("Jaw · broad cream color field", (0.0, 1.583), cream_band, CREAM, .007),
    decal("Smile · upper crescent cut", (0.0, 1.656), smile, INK, .012),
    decal("Lip · soft coral tongue", (0.0, 1.582),
          lambda u,v:L.ellipse_mask(.221,.071,n=2.0)(u,v)
          and smile(u,v-0.074), MOUTH, .016),
]

def oval(name, x, z, rx, rz, mat, lift, tilt=0, n=2.0):
    e = L.ellipse_mask(rx, rz, n=n)
    c, sn = math.cos(tilt), math.sin(tilt)
    return decal(name, (x,z), lambda u,v:e(c*u+sn*v,-sn*u+c*v), mat, lift, 94, 16)

for side in (-1, 1):
    tag = "L" if side > 0 else "R"
    tilt = math.radians(-9 * side)
    # Eyes are color areas on the soft face volume, never glossy spherical buttons.
    face_parts.append(oval(f"Outer eye {tag}", .483*side, 2.000, .295, .302, DEEP, .0042, tilt, 2.20))
    face_parts.append(oval(f"Sclera {tag}", .483*side, 2.004, .278, .285, WHITE, .008, tilt, 2.20))
    face_parts.append(oval(f"Large oval dark eye {tag}", .473*side, 2.006, .219, .237, INK, .015, tilt, 2.15))
    face_parts.append(oval(f"Eye glint {tag}", .473*side-.055, 2.088,
                          .043,.048,WHITE,.019,math.radians(-19),2.0))
    face_parts.append(oval(f"Peach cheek {tag}", .626*side, 1.677,
                          .095,.089,BLUSH,.0125,math.radians(12*side),2.0))
    face_parts.append(oval(f"Nostril {tag}",.066*side,1.805,.011,.018,INK,.0095,math.radians(-12*side)))

face = L.join(face_parts, "Suwoni · face")

# belly patch: separate object so it follows the torso, not the head
belly = L.project_patch(
    "Belly · cream", body, (0.0, 0.857),
    mask=L.ellipse_mask(0.228, 0.255, n=2.22),
    mat=CREAM, coll=coll,
    right=(1, 0, 0), up=(0, 0, 1), normal=(0, 1, 0), steps_theta=110, steps_r=14, offset=0.0045)

# ------------------------------------------------------------------ rig
bones = [
    ("hips", (0, 0, 0.55), (0, 0, 0.96), None),
    ("spine", (0, 0, 0.96), (0, 0, 1.30), "hips", True),
    ("head", (0, 0, 1.30), (0, 0, 1.865), "spine", True),
    ("arm.L", tuple(SHOULDER), tuple(WRIST), "spine"),
    ("hand.L", tuple(WRIST), (0.655, -0.155, 0.715), "arm.L"),
    ("arm.R", (-SHOULDER.x, SHOULDER.y, SHOULDER.z), (-WRIST.x, WRIST.y, WRIST.z), "spine"),
    ("hand.R", (-WRIST.x, WRIST.y, WRIST.z), (-0.655, -0.155, 0.715), "arm.R"),
    ("leg.L", (0.150, 0, 0.50), (0.18, -0.03, 0.10), "hips"),
    ("leg.R", (-0.150, 0, 0.50), (-0.18, -0.03, 0.10), "hips"),
]
arm = L.build_armature("Suwoni · rig", bones, rig_coll)

L.bind_distance(body, arm, radii={"head": 0.45, "spine": 0.40, "hips": 0.34, "arm.L": 0.31, "arm.R": 0.31,
                                  "hand.L": 0.17, "hand.R": 0.17, "leg.L": 0.26, "leg.R": 0.26},
                zones={"head": (-0.9, 0.9, -0.9, 0.9, 1.45, 3.0), "spine": (-0.45, 0.45, -0.5, 0.5, 0.92, 1.45),
                       "hips": (-0.5, 0.5, -0.5, 0.5, 0.35, 0.92),
                       "arm.L": (0.0, 0.85, -0.55, 0.35, 0.5, 1.38), "arm.R": (-0.85, 0.0, -0.55, 0.35, 0.5, 1.38),
                       "hand.L": (0.0, 0.9, -0.6, 0.3, 0.4, 1.05), "hand.R": (-0.9, 0.0, -0.6, 0.3, 0.4, 1.05),
                       "leg.L": (0.0, 0.45, -0.5, 0.4, 0.0, 0.56), "leg.R": (-0.45, 0.0, -0.5, 0.4, 0.0, 0.56)},
                smooth_iterations=3, smooth_factor=0.3)
L.weight_rigid(face, arm, "head")
L.bind_distance(belly, arm, radii={"head": 0.45, "spine": 0.40, "hips": 0.34, "arm.L": 0.31, "arm.R": 0.31,
                                  "hand.L": 0.17, "hand.R": 0.17, "leg.L": 0.26, "leg.R": 0.26},
                zones={"head": (-0.9, 0.9, -0.9, 0.9, 1.45, 3.0), "spine": (-0.45, 0.45, -0.5, 0.5, 0.92, 1.45),
                       "hips": (-0.5, 0.5, -0.5, 0.5, 0.35, 0.92),
                       "arm.L": (0.0, 0.85, -0.55, 0.35, 0.5, 1.38), "arm.R": (-0.85, 0.0, -0.55, 0.35, 0.5, 1.38),
                       "hand.L": (0.0, 0.9, -0.6, 0.3, 0.4, 1.05), "hand.R": (-0.9, 0.0, -0.6, 0.3, 0.4, 1.05),
                       "leg.L": (0.0, 0.45, -0.5, 0.4, 0.0, 0.56), "leg.R": (-0.45, 0.0, -0.5, 0.4, 0.0, 0.56)},
                smooth_iterations=3, smooth_factor=0.3)

# ------------------------------------------------------------------ animations
anim = L.Animator(arm, scene)

REST_ARM_L = (SHOULDER.x, -0.08, -0.33)
REST_HAND_L = (0.075, -0.09, -0.135)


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
                  "arm.L": {"aim": (0.92, -0.25, -0.55)}, "arm.R": {"aim": (-0.92, -0.25, -0.55)}})
    anim.pose(18, {"hips": {"loc": (0, 0, 0.18)}, "spine": {"scale": (0.95, 0.95, 1.10)}, "head": {"rot": (-8, 0, 0)},
                   "arm.L": {"aim": (0.90, -0.30, -0.05)}, "arm.R": {"aim": (-0.90, -0.30, -0.05)},
                   "hand.L": {"aim": (0.75, -0.55, 0.35)}, "hand.R": {"aim": (-0.75, -0.55, 0.35)}})
    anim.pose(28, {"spine": {"scale": (1.05, 1.05, 0.95)}, "head": {"rot": (3, 0, 3)},
                   "arm.L": {"aim": (0.95, -0.25, -0.45)}, "arm.R": {"aim": (-0.95, -0.25, -0.45)}})
    anim.pose(38, {"hips": {"loc": (0, 0, 0.15)}, "spine": {"scale": (0.96, 0.96, 1.08)}, "head": {"rot": (-7, 0, -3)},
                   "arm.L": {"aim": (0.92, -0.28, -0.02)}, "arm.R": {"aim": (-0.92, -0.28, -0.02)},
                   "hand.L": {"aim": (0.78, -0.5, 0.38)}, "hand.R": {"aim": (-0.78, -0.5, 0.38)}})
    anim.pose(50, {"spine": {"scale": (1.03, 1.03, 0.97)}, "head": {"rot": (2, 0, 0)},
                   "arm.L": {"aim": (0.95, -0.25, -0.5)}, "arm.R": {"aim": (-0.95, -0.25, -0.5)}})
    anim.pose(62, rest)
    return anim.finish(62, "Happy")


def wave():
    anim.start("Wave")
    anim.pose(0, {"arm.L": {"rot": (0, 0, 0)}, "hand.L": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)},
                  "spine": {"rot": (0, 0, 0)}})
    anim.pose(14, {"arm.L": {"aim": (0.88, -0.25, -0.05)}, "hand.L": {"aim": (0.72, -0.45, 0.52)},
                   "head": {"rot": (-2, 5, 5)}, "spine": {"rot": (0, 2, 2)}})
    anim.pose(24, {"arm.L": {"aim": (0.85, -0.25, -0.10)}, "hand.L": {"aim": (0.45, -0.75, 0.48)},
                   "head": {"rot": (-3, 5, 7)}})
    anim.pose(34, {"arm.L": {"aim": (0.92, -0.25, 0.02)}, "hand.L": {"aim": (0.88, -0.35, 0.32)},
                   "head": {"rot": (-2, 5, 4)}})
    anim.pose(44, {"arm.L": {"aim": (0.85, -0.25, -0.10)}, "hand.L": {"aim": (0.45, -0.75, 0.48)},
                   "head": {"rot": (-3, 5, 7)}})
    anim.pose(56, {"arm.L": {"aim": (0.80, -0.25, -0.30)}, "hand.L": {"aim": (0.60, -0.55, -0.20)},
                   "head": {"rot": (-1, 3, 2)}})
    anim.pose(72, {"arm.L": {"rot": (0, 0, 0)}, "hand.L": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)},
                   "spine": {"rot": (0, 0, 0)}})
    return anim.finish(72, "Wave")


def shy():
    anim.start("Shy")
    anim.pose(0, {"head": {"rot": (0, 0, 0)}, "spine": {"rot": (0, 0, 0), "scale": (1, 1, 1)},
                  "arm.L": {"rot": (0, 0, 0)}, "arm.R": {"rot": (0, 0, 0)}, "hips": {"loc": (0, 0, 0)}})
    anim.pose(18, {"head": {"rot": (10, 0, -4)}, "spine": {"rot": (4, 4, 0), "scale": (0.985, 0.985, 0.975)},
                   "arm.L": {"aim": (0.42, -0.80, -0.42)}, "arm.R": {"aim": (-0.42, -0.80, -0.42)},
                   "hips": {"loc": (0, 0, -0.02)}})
    anim.pose(38, {"head": {"rot": (11, 0, 6)}, "spine": {"rot": (5, -4, 0), "scale": (0.98, 0.98, 0.97)},
                   "arm.L": {"aim": (0.36, -0.85, -0.38)}, "arm.R": {"aim": (-0.36, -0.85, -0.38)},
                   "hips": {"loc": (0, 0, -0.025)}})
    anim.pose(58, {"head": {"rot": (10, 0, -4)}, "spine": {"rot": (4, 4, 0), "scale": (0.985, 0.985, 0.975)},
                   "arm.L": {"aim": (0.42, -0.80, -0.42)}, "arm.R": {"aim": (-0.42, -0.80, -0.42)},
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
                   "arm.L": {"aim": (0.85, -0.45, -0.20)}, "arm.R": {"aim": (-0.85, -0.45, -0.20)},
                   "hand.L": {"aim": (0.65, -0.75, 0.10)}, "hand.R": {"aim": (-0.65, -0.75, 0.10)}})
    anim.pose(22, {"hips": {"loc": (0, 0, 0.07)}, "spine": {"scale": (1.0, 1.0, 1.0)}, "head": {"rot": (-6, 0, -4)},
                   "arm.L": {"aim": (0.92, -0.30, -0.25)}, "arm.R": {"aim": (-0.92, -0.30, -0.25)}})
    anim.pose(32, {"hips": {"loc": (0, 0, 0.05)}, "head": {"rot": (-5, 0, 4)},
                   "arm.L": {"aim": (0.95, -0.25, -0.18)}, "arm.R": {"aim": (-0.95, -0.25, -0.18)}})
    anim.pose(46, {"head": {"rot": (0, 0, 0)}, "spine": {"scale": (1, 1, 1)},
                   "arm.L": {"rot": (0, 0, 0)}, "arm.R": {"rot": (0, 0, 0)}, "hand.L": {"rot": (0, 0, 0)},
                   "hand.R": {"rot": (0, 0, 0)}})
    return anim.finish(46, "Surprised")


actions = [idle(), happy(), wave(), shy(), surprised()]
print("actions", [a.name for a in actions])
arm.animation_data.action = actions[0]
scene.frame_set(0)

# ------------------------------------------------------------------ studio + export
studio_coll = L.collection("02 · Studio")
plinth_mat = L.material("Studio / Warm pearl", L.srgb(0xE8E6DD), roughness=0.6)
floor_mat = L.material("Studio / Sage", L.srgb(0xB9C2AE), roughness=0.9)
bpy.ops.mesh.primitive_cylinder_add(vertices=120, radius=1.55, depth=0.17, location=(0, 0, -0.086))
plinth = bpy.context.active_object
plinth.name = "Ceramic display plinth"
for c in plinth.users_collection:
    c.objects.unlink(plinth)
studio_coll.objects.link(plinth)
plinth.data.materials.append(plinth_mat)
bpy.context.view_layer.objects.active = plinth
bpy.ops.object.shade_smooth()

bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -0.172))
floor = bpy.context.active_object
floor.name = "Cyclorama floor"
for c in floor.users_collection:
    c.objects.unlink(floor)
studio_coll.objects.link(floor)
floor.data.materials.append(floor_mat)

scene.render.resolution_x = scene.render.resolution_y = 960
scene.cycles.samples = 48
studio.camera("Hero CAMERA", (0, 0, 1.42), 26, 10, 3.55)
studio.camera("Front CAMERA", (0, 0, 1.32), 0, 0, 3.30)
studio.camera("Side CAMERA", (0, 0, 1.32), 90, 0, 3.30)
studio.camera("Back CAMERA", (0, 0, 1.32), 180, 0, 3.30)
studio.area("Key · silk", (-2.6, -3.4, 4.2), (0, 0, 1.5), 150, 3.0, (1.0, 0.95, 0.88))
studio.area("Fill · sky", (3.4, -2.6, 1.8), (0, 0, 1.4), 45, 4.0, (0.82, 0.88, 1.0))
studio.area("Rim · afternoon", (1.6, 3.6, 3.2), (0, 0, 1.7), 70, 3.0, (1.0, 0.92, 0.86))
scene.camera = bpy.data.objects["Hero CAMERA"]

bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
print("saved", blend_path)

L.export_glb(glb_path, [arm, body, face, belly], with_animation=True)
print("exported", glb_path, glb_path.stat().st_size)
