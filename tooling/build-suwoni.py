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

SKIN = L.material("01 / Spring leaf", L.srgb(0x8BC784), roughness=0.5, subsurface=0.04)
DEEP = L.material("02 / Deep leaf", L.srgb(0x6FA35F), roughness=0.5, subsurface=0.03)
CREAM = L.material("03 / Butter yellow", L.srgb(0xF2EBA5), roughness=0.5, subsurface=0.04)
INK = L.material("04 / Graphite", L.srgb(0x3A3939), roughness=0.36)
BLUSH = L.material("05 / Peach blush", L.srgb(0xF0AE93), roughness=0.52, subsurface=0.06)
MOUTH = L.material("06 / Strawberry", L.srgb(0xE69476), roughness=0.42)
WHITE = L.material("07 / Ivory", L.srgb(0xFFFDF6), roughness=0.18, coat=0.3)

# ------------------------------------------------------------------ proportions
HEAD_C = Vector((0.0, 0.0, 1.85))
HEAD_R = Vector((0.930, 0.840, 0.545))
EYE_R = 0.40
EYE_C = Vector((0.468, -0.455, 2.095))
SHOULDER = Vector((0.285, -0.015, 1.185))
WRIST = Vector((0.585, -0.095, 0.855))

parts = []


def head_deform(p):
    q = p.copy()
    # jaw keeps its width down to the chin
    t = max(0.0, min(1.0, (HEAD_C.z - 0.42 - q.z) / 0.55))
    q.x *= 1.0 + 0.03 * t
    # crown dip between the eye domes
    if q.z > HEAD_C.z + 0.26 and abs(q.x) < 0.56:
        k = 1.0 - (abs(q.x) / 0.56) ** 2
        q.z -= 0.045 * k * k
    # gentle cheek fullness
    if q.y < 0 and q.z < HEAD_C.z:
        q.y *= 1.02
    return q


parts.append(L.superellipsoid("Head · crown and eye ridges", HEAD_C, HEAD_R, SKIN, coll, 80, 40, n=2.15, ny=2.0,
                              deform=head_deform))
for side in (-1, 1):
    parts.append(L.ellipsoid(f"Eye dome {side}", EYE_C * Vector((side, 1, 1)), (EYE_R, EYE_R, EYE_R),
                             SKIN, coll, 48, 24))

# muzzle volume: the frog's soft lower face, a little proud of the head
parts.append(L.ellipsoid("Muzzle · soft volume", (0, -0.73, 1.50), (0.62, 0.105, 0.30), SKIN, coll, 56, 28))

# torso: soft pear, wider at the hips
parts.append(L.ellipsoid("Body · pear", (0, 0, 0.93), (0.375, 0.345, 0.46), SKIN, coll, 56, 28,
                         deform=lambda p: Vector((p.x * (1 + 0.10 * max(0.0, (0.96 - p.z))),
                                                  p.y * (1 + 0.10 * max(0.0, (0.96 - p.z))), p.z))))
parts.append(L.ellipsoid("Body · shoulders", (0, 0, 1.225), (0.305, 0.295, 0.215), SKIN, coll, 44, 22))

# arms: short and thick, angled out and down
for side in (-1, 1):
    sx = side
    pts = [(SHOULDER.x * sx, SHOULDER.y, SHOULDER.z), (0.46 * sx, -0.05, 1.02), (WRIST.x * sx, WRIST.y, WRIST.z)]
    parts.append(L.tube(f"Arm {'L' if side > 0 else 'R'}", pts, [0.150, 0.122, 0.100], SKIN, coll, 24))
    hand_c = Vector((0.625 * sx, -0.115, 0.785))
    parts.append(L.ellipsoid(f"Palm {'L' if side > 0 else 'R'}", hand_c, (0.115, 0.13, 0.105), SKIN, coll, 32, 16))
    for k, spread in enumerate((-1.0, 0.0, 1.0)):
        base = hand_c + Vector((0.05 * spread * sx, -0.02, -0.055))
        mid = hand_c + Vector((0.09 * spread * sx, -0.10, -0.115))
        tip = hand_c + Vector((0.115 * spread * sx + 0.015 * sx, -0.165, -0.175))
        parts.append(L.tube(f"Finger {side}/{k}", [base, mid, tip], [0.052, 0.046, 0.038], SKIN, coll, 14))

# legs and feet, feet pointing forward with three toes
for side in (-1, 1):
    sx = side
    pts = [(0.150 * sx, 0.0, 0.50), (0.170 * sx, -0.01, 0.27), (0.180 * sx, -0.03, 0.115)]
    parts.append(L.tube(f"Leg {'L' if side > 0 else 'R'}", pts, [0.155, 0.140, 0.118], SKIN, coll, 24))
    foot_c = Vector((0.185 * sx, -0.10, 0.070))
    parts.append(L.ellipsoid(f"Foot {'L' if side > 0 else 'R'}", foot_c, (0.150, 0.225, 0.070), SKIN, coll, 36, 18))
    for k, spread in enumerate((-0.9, 0.0, 0.9)):
        a = foot_c + Vector((0.08 * spread * sx, -0.075, -0.004))
        b = foot_c + Vector((0.115 * spread * sx, -0.21, -0.010))
        parts.append(L.tube(f"Toe {side}/{k}", [a, b], [0.056, 0.046], SKIN, coll, 12))

body = L.join(parts, "Suwoni · body")
L.remesh_union(body, voxel=0.015, smooth_iterations=2, smooth_factor=0.45, mat=SKIN)
print("body verts", len(body.data.vertices))

# ------------------------------------------------------------------ face decals
face_parts = []

# cream muzzle field: wide, hugging the jaw, top edge a soft wave below the eyes
face_parts.append(L.project_patch(
    "Muzzle · cream field", body, (0.0, 1.55),
    mask=lambda u, v: L.ellipse_mask(0.555, 0.24, n=2.4)(u, v) and v < 0.208 + 0.03 * (u / 0.555) ** 2,
    mat=CREAM, coll=coll,
    right=(1, 0, 0), up=(0, 0, 1), normal=(0, 1, 0), steps_theta=150, steps_r=18, offset=0.0045))

# open smile
face_parts.append(L.project_patch(
    "Smile · dark mouth", body, (0.0, 1.465),
    mask=L.smile_mask(0.355, 0.128, curve=0.035, n=2.2),
    mat=INK, coll=coll,
    right=(1, 0, 0), up=(0, 0, 1), normal=(0, 1, 0), steps_theta=120, steps_r=10, offset=0.0058))

# tongue inside the mouth
face_parts.append(L.project_patch(
    "Smile · tongue", body, (0.0, 1.41),
    mask=L.ellipse_mask(0.165, 0.062, n=2.0),
    mat=MOUTH, coll=coll,
    right=(1, 0, 0), up=(0, 0, 1), normal=(0, 1, 0), steps_theta=96, steps_r=8, offset=0.0078))


def sticker(name, x, z, rx, rz, mat, offset=0.003, thick=0.016):
    """A flattened lens stuck to the surface along its own normal."""
    origin = Vector((x, -3.0, z))
    ok, loc, nor, idx = body.ray_cast(origin, Vector((0, 1, 0)), distance=6.0)
    if not ok:
        raise RuntimeError(f"sticker {name} missed")
    axis = nor.normalized()
    ref = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((0, 1, 0))
    side = axis.cross(ref).normalized()
    up = side.cross(axis).normalized()
    verts, faces = L.sphere_mesh(40, 20)
    out = []
    for v in verts:
        p = side * (v.x * rx) + up * (v.z * rz) + axis * (v.y * thick)
        out.append(loc + axis * offset + p)
    return L.mesh_object(name, out, faces, mat, coll)


# cheeks and nostrils
for side in (-1, 1):
    face_parts.append(sticker(f"Blush {'L' if side > 0 else 'R'}", 0.565 * side, 1.60, 0.105, 0.088, BLUSH, 0.003, 0.012))
    face_parts.append(sticker(f"Nostril {'L' if side > 0 else 'R'}", 0.070 * side, 1.745, 0.015, 0.020, INK, 0.0025, 0.006))

# eyes: caps sharing the dome centre so they sit perfectly flush
for side in (-1, 1):
    tag = "L" if side > 0 else "R"
    c = EYE_C * Vector((side, 1, 1))
    look = Vector((0.18 * side, -1.0, 0.03)).normalized()
    face_parts.append(L.sphere_cap(f"Sclera {tag}", c, EYE_R + 0.006, look, math.radians(66), WHITE, coll, 64, 16))
    face_parts.append(L.sphere_cap(f"Pupil {tag}", c, EYE_R + 0.014, look, math.radians(40), INK, coll, 56, 12))
    glint_axis = (look + Vector((0.36 * side, 0, 0.34))).normalized()
    gpos = c + glint_axis * (EYE_R + 0.020)
    face_parts.append(L.ellipsoid(f"Catchlight {tag}", gpos, (0.048, 0.028, 0.040), WHITE, coll, 24, 12,
                                  rot=Matrix.Rotation(math.radians(96), 3, "X")))

face = L.join(face_parts, "Suwoni · face")

# belly patch: separate object so it follows the torso, not the head
belly = L.project_patch(
    "Belly · cream", body, (0.0, 0.95),
    mask=L.ellipse_mask(0.205, 0.28, n=2.1),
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
