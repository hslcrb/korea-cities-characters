# SPDX-License-Identifier: MIT
"""Build the 고양고양이 study model: a seated white cat with flush face
decals, forehead and back stripes, jelly paw pads, a curled tail with a yellow
ribbon, a small rig and five emotion clips. All geometry is authored from
primitives; no official artwork is traced or embedded.

Run: blender -b --python tooling/build-goyangi.py -- [out.blend] [out.glb]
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
blend_path = Path(argv[0] if argv else "goyang-goyangi-private-study.blend").resolve()
glb_path = Path(argv[1] if len(argv) > 1 else "goyang.glb").resolve()

scene = L.reset_scene()
coll = L.collection("01 · 고양고양이 / Goyangi")
rig_coll = L.collection("02 · Rig")

FUR = L.material("01 / Snow", L.srgb(0xFFFDF8), roughness=0.52)
SHADE = L.material("02 / Cream shade", L.srgb(0xEFDFCB), roughness=0.55, subsurface=0.03)
INK = L.material("03 / Ink", L.srgb(0x454242), roughness=0.38)
PINK = L.material("04 / Blossom", L.srgb(0xF3B9C6), roughness=0.5, subsurface=0.05)
DEEPPINK = L.material("05 / Jelly", L.srgb(0xE890A4), roughness=0.42, subsurface=0.06)
RIBBON = L.material("06 / Buttercup", L.srgb(0xF2C64E), roughness=0.45)
WHITE = L.material("07 / Glint", L.srgb(0xFFFFFF), roughness=0.15, coat=0.35)

# ------------------------------------------------------------------ proportions
HEAD_C = Vector((0.0, -0.08, 1.30))
HEAD_R = Vector((0.60, 0.56, 0.50))
CHEEK_C = Vector((0.225, -0.52, 1.10))

parts = []


def head_deform(p):
    """Widen the lower cheeks, flatten the back a touch."""
    q = p.copy()
    t = max(0.0, min(1.0, (HEAD_C.z + 0.15 - q.z) / 0.45))
    q.x *= 1.0 + 0.04 * t
    if q.y > 0.1:
        q.y *= 0.96
    return q


# head with full cheeks
parts.append(L.superellipsoid("Head · round", HEAD_C, HEAD_R, FUR, coll, 72, 36, n=2.3, ny=2.2, deform=head_deform))
for side in (-1, 1):
    parts.append(L.ellipsoid(f"Cheek {side}", CHEEK_C * Vector((side, 1, 1)), (0.26, 0.20, 0.22), FUR, coll, 40, 20))
    parts.append(L.ellipsoid(f"Brow {side}", Vector((0.24 * side, -0.30, 1.62)), (0.22, 0.16, 0.14), FUR, coll, 32, 16))
    # ears: squashed cones leaning outward
    ear_c = Vector((0.40 * side, -0.02, 1.74))
    ear = L.ellipsoid(f"Ear {'L' if side > 0 else 'R'}", ear_c, (0.155, 0.10, 0.215), FUR, coll, 36, 18,
                      rot=Matrix.Rotation(math.radians(-14 * side), 3, "Y") @ Matrix.Rotation(math.radians(-9 * side), 3, "X"))
    parts.append(ear)
    inner_c = ear_c + Vector((0.028 * side, -0.075, -0.015))
    parts.append(L.ellipsoid(f"Ear inner {'L' if side > 0 else 'R'}", inner_c, (0.095, 0.055, 0.145), PINK, coll, 28, 14,
                             rot=Matrix.Rotation(math.radians(-14 * side), 3, "Y") @ Matrix.Rotation(math.radians(-9 * side), 3, "X")))

# body: seated pear, deep haunches, narrower chest
parts.append(L.ellipsoid("Body · haunches", (0, 0.06, 0.40), (0.46, 0.42, 0.36), FUR, coll, 56, 28,
                         deform=lambda p: Vector((p.x * (1 + 0.06 * max(0.0, (0.5 - p.z))),
                                                  p.y * (1 + 0.05 * max(0.0, (0.5 - p.z))), p.z))))
parts.append(L.ellipsoid("Body · chest", (0, -0.02, 0.80), (0.33, 0.30, 0.28), FUR, coll, 48, 24))
parts.append(L.ellipsoid("Body · rump", (0, 0.10, 0.20), (0.42, 0.40, 0.22), FUR, coll, 48, 24))

# front legs: straight, close together
for side in (-1, 1):
    sx = side
    pts = [(0.155 * sx, -0.20, 0.62), (0.165 * sx, -0.235, 0.36), (0.17 * sx, -0.25, 0.16)]
    parts.append(L.tube(f"Front leg {'L' if side > 0 else 'R'}", pts, [0.105, 0.098, 0.092], FUR, coll, 20))
    paw_c = Vector((0.175 * sx, -0.30, 0.095))
    parts.append(L.ellipsoid(f"Paw {'L' if side > 0 else 'R'}", paw_c, (0.125, 0.155, 0.085), FUR, coll, 32, 16))
    for k, spread in enumerate((-0.7, 0.0, 0.7)):
        a = paw_c + Vector((0.055 * spread * sx, -0.085, -0.005))
        b = paw_c + Vector((0.075 * spread * sx, -0.155, -0.008))
        parts.append(L.tube(f"Front toe {side}/{k}", [a, b], [0.048, 0.040], FUR, coll, 12))

# hind feet peeking beside the haunches
for side in (-1, 1):
    sx = side
    foot_c = Vector((0.34 * sx, -0.16, 0.105))
    parts.append(L.ellipsoid(f"Hind foot {'L' if side > 0 else 'R'}", foot_c, (0.145, 0.235, 0.09), FUR, coll, 32, 16))
    for k, spread in enumerate((-0.7, 0.0, 0.7)):
        a = foot_c + Vector((0.06 * spread * sx, -0.10, -0.005))
        b = foot_c + Vector((0.085 * spread * sx, -0.22, -0.008))
        parts.append(L.tube(f"Hind toe {side}/{k}", [a, b], [0.05, 0.042], FUR, coll, 12))

# tail: curls up behind the back
tail_pts = [(0.0, 0.44, 0.26), (0.0, 0.55, 0.44), (0.0, 0.56, 0.68), (0.02, 0.47, 0.88), (0.05, 0.36, 1.00)]
parts.append(L.tube("Tail", tail_pts, [0.085, 0.085, 0.078, 0.066, 0.052], FUR, coll, 20, cap_start=True, cap_end=True))
# dark tail tip
parts.append(L.ellipsoid("Tail tip", Vector(tail_pts[-1]) + Vector((0.005, -0.09, 0.09)), (0.052, 0.052, 0.052), INK, coll, 24, 12))

body = L.join(parts, "Goyangi · body")
L.remesh_union(body, voxel=0.0145, smooth_iterations=2, smooth_factor=0.45, mat=FUR)
print("body verts", len(body.data.vertices))

# ------------------------------------------------------------------ face decals
face_parts = []


def sticker(name, x, y, z, rx, rz, mat, offset=0.003, thick=0.014, direction=(0, 1, 0)):
    origin = Vector((x, y * 3.0, z))
    axis = Vector(direction).normalized()
    ok, loc, nor, idx = body.ray_cast(origin, axis, distance=6.0)
    if not ok:
        raise RuntimeError(f"sticker {name} missed")
    nor = nor.normalized()
    ref = Vector((0, 0, 1)) if abs(nor.z) < 0.9 else Vector((0, 1, 0))
    side = nor.cross(ref).normalized()
    up = side.cross(nor).normalized()
    verts, faces = L.sphere_mesh(40, 20)
    out = []
    for v in verts:
        p = side * (v.x * rx) + up * (v.z * rz) + nor * (v.y * thick)
        out.append(loc + nor * offset + p)
    return L.mesh_object(name, out, faces, mat, coll)


# eyes: big, dark, wide apart
for side in (-1, 1):
    tag = "L" if side > 0 else "R"
    face_parts.append(sticker(f"Eye {tag}", 0.255 * side, -1.0, 1.335, 0.115, 0.14, INK, 0.004, 0.02))
    face_parts.append(sticker(f"Eye glint {tag}", 0.30 * side, -1.0, 1.395, 0.034, 0.038, WHITE, 0.024, 0.009))

# pink nose and w mouth
face_parts.append(sticker("Nose", 0.0, -1.0, 1.215, 0.03, 0.023, DEEPPINK, 0.006, 0.009))
for side in (-1, 1):
    face_parts.append(L.project_patch(
        f"Mouth {'L' if side > 0 else 'R'}", body, (0.068 * side, 1.16),
        mask=lambda u, v: L.ellipse_mask(0.058, 0.034, n=2.0)(u, v),
        mat=INK, coll=coll,
        right=(1, 0, 0), up=(0, 0, 1), normal=(0, 1, 0), steps_theta=72, steps_r=6, offset=0.0045))

# pink cheeks
for side in (-1, 1):
    face_parts.append(sticker(f"Cheek blush {side}", 0.43 * side, -1.0, 1.135, 0.105, 0.085, PINK, 0.004, 0.014))

# forehead stripes: two tapered dark bands
for k, (x0, w) in enumerate(((-0.10, 0.042), (0.10, 0.042))):
    face_parts.append(L.project_patch(
        f"Brow stripe {k}", body, (x0, 1.665),
        mask=lambda u, v, x0=x0, w=w: L.ellipse_mask(w, 0.095, n=2.6)(u - x0, v),
        mat=INK, coll=coll,
        right=(1, 0, 0), up=(0, 0, 1), normal=(0, 1, 0), steps_theta=64, steps_r=9, offset=0.004))

face = L.join(face_parts, "Goyangi · face")

# back stripes follow the spine of the haunches and chest
back_parts = []
for k, zc in enumerate((0.30, 0.52, 0.74)):
    back_parts.append(L.project_patch(
        f"Back stripe {k}", body, (0.0, zc),
        mask=lambda u, v, zc=zc: L.ellipse_mask(0.115 - 0.012 * k, 0.10, n=2.2)(u, v - zc + zc) and True,
        mat=INK, coll=coll,
        right=(1, 0, 0), up=(0, 0, 1), normal=(0, -1, 0), steps_theta=72, steps_r=8, offset=0.0035))
back = L.join(back_parts, "Goyangi · back stripes")

# paw jelly pads: pink ovals on the paw fronts
pad_parts = []
for side in (-1, 1):
    tag = "L" if side > 0 else "R"
    for k, (dx, dz) in enumerate(((0.0, -0.035), (-0.062, 0.02), (0.0, 0.03), (0.062, 0.02))):
        pad_parts.append(sticker(f"Pad {tag} {k}", (0.175 + dx) * side, -1.0, 0.095 + dz,
                                 0.030, 0.026, DEEPPINK, 0.003, 0.007))
pads = L.join(pad_parts, "Goyangi · paw pads")

# ------------------------------------------------------------------ ribbon
ribbon_parts = []
knot_c = Vector((0.02, 0.505, 0.60))
ribbon_parts.append(L.ellipsoid("Ribbon · knot", knot_c, (0.055, 0.05, 0.05), RIBBON, coll, 24, 12))
for side in (-1, 1):
    loop_c = knot_c + Vector((0.075 * side, -0.01, 0.045))
    ribbon_parts.append(L.ellipsoid(f"Ribbon · loop {side}", loop_c, (0.055, 0.035, 0.075), RIBBON, coll, 28, 14,
                                    rot=Matrix.Rotation(math.radians(24 * side), 3, "Y")))
    ribbon_parts.append(L.ellipsoid(f"Ribbon · drop {side}", knot_c + Vector((0.05 * side, -0.02, -0.10)),
                                    (0.038, 0.028, 0.085), RIBBON, coll, 24, 12,
                                    rot=Matrix.Rotation(math.radians(10 * side), 3, "X")))
ribbon = L.join(ribbon_parts, "Goyangi · ribbon")

# ------------------------------------------------------------------ rig
bones = [
    ("hips", (0, 0.05, 0.30), (0, 0.05, 0.62), None),
    ("spine", (0, 0.0, 0.55), (0, 0.0, 0.98), "hips"),
    ("head", (0, -0.05, 1.02), (0, -0.08, 1.45), "spine", True),
    ("leg.L", (0.155, -0.20, 0.62), (0.17, -0.25, 0.16), "spine"),
    ("paw.L", (0.17, -0.25, 0.16), (0.175, -0.34, 0.06), "leg.L"),
    ("leg.R", (-0.155, -0.20, 0.62), (-0.17, -0.25, 0.16), "spine"),
    ("paw.R", (-0.17, -0.25, 0.16), (-0.175, -0.34, 0.06), "leg.R"),
    ("tail.base", (0, 0.44, 0.26), (0, 0.55, 0.44), "hips"),
    ("tail.tip", (0, 0.55, 0.44), (0.03, 0.45, 0.95), "tail.base", True),
]
arm = L.build_armature("Goyangi · rig", bones, rig_coll)

radii = {"head": 0.50, "spine": 0.36, "hips": 0.34, "leg.L": 0.23, "leg.R": 0.23,
         "paw.L": 0.13, "paw.R": 0.13, "tail.base": 0.14, "tail.tip": 0.12}
zones = {"head": (-0.8, 0.8, -0.8, 0.8, 1.02, 3.0), "spine": (-0.5, 0.5, -0.6, 0.6, 0.58, 1.02),
         "hips": (-0.6, 0.6, -0.5, 0.6, 0.18, 0.58),
         "leg.L": (0.02, 0.34, -0.65, 0.05, 0.0, 0.66), "leg.R": (-0.34, -0.02, -0.65, 0.05, 0.0, 0.66),
         "paw.L": (0.0, 0.34, -0.65, 0.05, 0.0, 0.3), "paw.R": (-0.34, 0.0, -0.65, 0.05, 0.0, 0.3),
         "tail.base": (-0.2, 0.2, 0.2, 0.8, 0.15, 0.55), "tail.tip": (-0.2, 0.2, 0.15, 0.8, 0.5, 1.2)}
L.bind_distance(body, arm, radii=radii, zones=zones, smooth_iterations=3, smooth_factor=0.3)
L.weight_rigid(face, arm, "head")
L.bind_distance(back, arm, radii=radii, zones=zones, smooth_iterations=3, smooth_factor=0.3)
L.bind_distance(pads, arm, radii=radii, zones=zones, smooth_iterations=2, smooth_factor=0.25)
L.weight_rigid(ribbon, arm, "tail.base")

# ------------------------------------------------------------------ animations
anim = L.Animator(arm, scene)


def idle():
    anim.start("Idle")
    rest = {"spine": {"scale": (1, 1, 1), "rot": (0, 0, 0)},
            "head": {"rot": (0, 0, 0)}, "tail.base": {"rot": (0, 0, 0)}, "tail.tip": {"rot": (0, 0, 0)},
            "leg.L": {"rot": (0, 0, 0)}, "leg.R": {"rot": (0, 0, 0)}}
    anim.pose(0, rest)
    anim.pose(26, {"spine": {"scale": (1.015, 1.015, 1.03)}, "head": {"rot": (-3, 2, 4)},
                   "tail.base": {"rot": (0, 0, 6)}, "tail.tip": {"rot": (0, 4, 10)}})
    anim.pose(52, {"spine": {"scale": (0.995, 0.995, 0.99)}, "head": {"rot": (2, -2, -4)},
                   "tail.base": {"rot": (0, 0, -6)}, "tail.tip": {"rot": (0, -4, -10)}})
    anim.pose(78, {"spine": {"scale": (1.008, 1.008, 1.016)}, "head": {"rot": (-1, 1, 2)},
                   "tail.base": {"rot": (0, 0, 3)}, "tail.tip": {"rot": (0, 2, 5)}})
    anim.pose(100, rest)
    return anim.finish(100, "Idle")


def happy():
    anim.start("Happy")
    rest = {"spine": {"scale": (1, 1, 1)}, "head": {"rot": (0, 0, 0)},
            "tail.base": {"rot": (0, 0, 0)}, "tail.tip": {"rot": (0, 0, 0)}}
    anim.pose(0, rest)
    anim.pose(8, {"hips": {"loc": (0, 0, -0.025)}, "spine": {"scale": (1.05, 1.05, 0.94)},
                  "head": {"rot": (4, 0, 0)}, "tail.base": {"rot": (0, 0, -14)}, "tail.tip": {"rot": (0, 0, -18)}})
    anim.pose(18, {"hips": {"loc": (0, 0, 0.14)}, "spine": {"scale": (0.96, 0.96, 1.08)},
                   "head": {"rot": (-7, 0, 0)}, "tail.base": {"rot": (0, 0, 16)}, "tail.tip": {"rot": (0, 0, 20)}})
    anim.pose(28, {"spine": {"scale": (1.04, 1.04, 0.96)},
                   "head": {"rot": (3, 0, 3)}, "tail.base": {"rot": (0, 0, -16)}, "tail.tip": {"rot": (0, 0, -20)}})
    anim.pose(38, {"hips": {"loc": (0, 0, 0.12)}, "spine": {"scale": (0.97, 0.97, 1.06)},
                   "head": {"rot": (-6, 0, -3)}, "tail.base": {"rot": (0, 0, 16)}, "tail.tip": {"rot": (0, 0, 20)}})
    anim.pose(50, rest)
    return anim.finish(50, "Happy")


def wave():
    anim.start("Wave")
    anim.pose(0, {"leg.L": {"rot": (0, 0, 0)}, "paw.L": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)},
                  "tail.base": {"rot": (0, 0, 0)}})
    anim.pose(12, {"leg.L": {"aim": (0.45, -0.88, 0.14)}, "paw.L": {"aim": (0.38, -0.92, 0.14)},
                   "head": {"rot": (-3, 6, 6)}, "tail.base": {"rot": (0, 0, 8)}, "tail.tip": {"rot": (0, 0, 10)}})
    anim.pose(24, {"leg.L": {"aim": (0.42, -0.88, 0.20)}, "paw.L": {"aim": (0.2, -0.96, 0.16)},
                   "head": {"rot": (-3, 6, 8)}})
    anim.pose(36, {"leg.L": {"aim": (0.50, -0.85, 0.06)}, "paw.L": {"aim": (0.52, -0.84, 0.14)},
                   "head": {"rot": (-3, 6, 5)}, "tail.base": {"rot": (0, 0, -8)}, "tail.tip": {"rot": (0, 0, -10)}})
    anim.pose(48, {"leg.L": {"aim": (0.42, -0.88, 0.20)}, "paw.L": {"aim": (0.2, -0.96, 0.16)},
                   "head": {"rot": (-3, 6, 8)}})
    anim.pose(60, {"leg.L": {"aim": (0.55, -0.8, 0.02)}, "paw.L": {"aim": (0.45, -0.88, 0.05)},
                   "head": {"rot": (-1, 3, 3)}})
    anim.pose(76, {"leg.L": {"rot": (0, 0, 0)}, "paw.L": {"rot": (0, 0, 0)}, "head": {"rot": (0, 0, 0)},
                   "tail.base": {"rot": (0, 0, 0)}})
    return anim.finish(76, "Wave")


def shy():
    anim.start("Shy")
    anim.pose(0, {"head": {"rot": (0, 0, 0)}, "spine": {"rot": (0, 0, 0), "scale": (1, 1, 1)},
                  "tail.base": {"rot": (0, 0, 0)}, "tail.tip": {"rot": (0, 0, 0)}})
    anim.pose(20, {"head": {"rot": (13, 0, -5)}, "spine": {"rot": (4, 4, 0), "scale": (0.985, 0.985, 0.975)},
                   "hips": {"loc": (0, 0, -0.02)}, "tail.base": {"rot": (0, 0, -6)}, "tail.tip": {"rot": (0, 6, -8)}})
    anim.pose(42, {"head": {"rot": (15, 0, 6)}, "spine": {"rot": (5, -4, 0), "scale": (0.98, 0.98, 0.97)},
                   "hips": {"loc": (0, 0, -0.025)}, "tail.base": {"rot": (0, 0, 6)}, "tail.tip": {"rot": (0, -6, 8)}})
    anim.pose(62, {"head": {"rot": (13, 0, -5)}, "spine": {"rot": (4, 4, 0), "scale": (0.985, 0.985, 0.975)},
                   "hips": {"loc": (0, 0, -0.02)}, "tail.base": {"rot": (0, 0, -6)}, "tail.tip": {"rot": (0, 6, -8)}})
    anim.pose(84, {"head": {"rot": (0, 0, 0)}, "spine": {"rot": (0, 0, 0), "scale": (1, 1, 1)},
                   "tail.base": {"rot": (0, 0, 0)}, "tail.tip": {"rot": (0, 0, 0)}})
    return anim.finish(84, "Shy")


def surprised():
    anim.start("Surprised")
    rest = {"spine": {"scale": (1, 1, 1)}, "head": {"rot": (0, 0, 0)},
            "tail.base": {"rot": (0, 0, 0)}, "tail.tip": {"rot": (0, 0, 0)}}
    anim.pose(0, rest)
    anim.pose(4, {"hips": {"loc": (0, 0, -0.03)}, "spine": {"scale": (1.06, 1.06, 0.93)}, "head": {"rot": (6, 0, 0)},
                  "tail.base": {"rot": (0, 0, 0)}, "tail.tip": {"rot": (0, 0, 0)}})
    anim.pose(12, {"hips": {"loc": (0, 0, 0.18)}, "spine": {"scale": (0.94, 0.94, 1.10)}, "head": {"rot": (-13, 0, 0)},
                   "tail.base": {"rot": (0, -10, 0)}, "tail.tip": {"rot": (0, 8, 0)}})
    anim.pose(22, {"hips": {"loc": (0, 0, 0.05)}, "spine": {"scale": (1.0, 1.0, 1.0)}, "head": {"rot": (-6, 0, -4)},
                   "tail.base": {"rot": (0, 4, 0)}, "tail.tip": {"rot": (0, -4, 0)}})
    anim.pose(32, {"hips": {"loc": (0, 0, 0.04)}, "head": {"rot": (-5, 0, 4)},
                   "tail.base": {"rot": (0, 3, 0)}, "tail.tip": {"rot": (0, -3, 0)}})
    anim.pose(46, rest)
    return anim.finish(46, "Surprised")


actions = [idle(), happy(), wave(), shy(), surprised()]
print("actions", [a.name for a in actions])
arm.animation_data.action = actions[0]

# ------------------------------------------------------------------ studio + export
studio_coll = L.collection("02 · Studio")
plinth_mat = L.material("Studio / Warm pearl", L.srgb(0xE8E6DD), roughness=0.6)
floor_mat = L.material("Studio / Lilac", L.srgb(0xC4BACE), roughness=0.9)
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
studio.camera("Hero CAMERA", (0, 0, 1.05), 24, 10, 3.2)
studio.camera("Front CAMERA", (0, 0, 0.95), 0, 0, 3.0)
studio.camera("Side CAMERA", (0, 0, 0.95), 90, 0, 3.0)
studio.camera("Back CAMERA", (0, 0, 0.95), 180, 0, 3.0)
studio.area("Key · silk", (-2.6, -3.4, 4.0), (0, 0, 1.2), 150, 3.0, (1.0, 0.95, 0.88))
studio.area("Fill · sky", (3.4, -2.6, 1.6), (0, 0, 1.1), 45, 4.0, (0.82, 0.88, 1.0))
studio.area("Rim · afternoon", (1.6, 3.6, 3.0), (0, 0, 1.3), 70, 3.0, (1.0, 0.92, 0.86))
scene.camera = bpy.data.objects["Hero CAMERA"]

bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
print("saved", blend_path)

L.export_glb(glb_path, [arm, body, face, back, pads, ribbon], with_animation=True)
print("exported", glb_path, glb_path.stat().st_size)
