# SPDX-License-Identifier: MIT
"""Build the 고양고양이 study model: a seated white cat with flush face
color, forehead and back stripes, jelly paw pads, a curled tail with a yellow
ribbon, a small rig and five emotion clips. All geometry is authored from
primitives; no official artwork is traced or embedded.

Run: blender -b --python tooling/build-goyangi.py -- [out.blend] [out.glb]
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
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

FUR = L.material("01 / Snow", L.srgb(0xFEFAF9), roughness=0.52)
SHADE = L.material("02 / Cream shade", L.srgb(0xEFDFCB), roughness=0.55, subsurface=0.03)
INK = L.material("03 / Ink", L.srgb(0x241B1E), roughness=0.76)
PINK = L.material("04 / Blossom", L.srgb(0xE6A3CA), roughness=0.5, subsurface=0.05)
DEEPPINK = L.material("05 / Jelly", L.srgb(0xE890A4), roughness=0.42, subsurface=0.06)
RIBBON = L.material("06 / Buttercup", L.srgb(0xF2C540), roughness=0.45)
MOUTH_SHADE = L.material("07 / Muzzle crease", L.srgb(0xAA9A9D), roughness=0.88)

# ------------------------------------------------------------------ proportions
HEAD_C = Vector((0.0, -0.092, 1.375))
HEAD_R = Vector((0.693, 0.509, 0.490))

parts = []


def head_deform(p):
    """Widen the lower cheeks, flatten the back a touch."""
    q = p.copy()
    t = max(0.0, min(1.0, (HEAD_C.z + 0.15 - q.z) / 0.45))
    q.x *= 1.0 + 0.125 * t
    if q.y < HEAD_C.y:
        q.y += (q.y - HEAD_C.y) * .05 * t
    if q.z > HEAD_C.z:
        q.x *= 1.0 - 0.18 * (q.z - HEAD_C.z) / HEAD_R.z
    if q.y > 0.1:
        q.y *= 0.96
    return q


# head with full cheeks
parts.append(L.superellipsoid("Head · round", HEAD_C, HEAD_R, FUR, coll, 72, 36, n=2.05, ny=2.08, deform=head_deform))
for side in (-1, 1):
    # Pointed outer ear: broad root, off-axis tapered apex; the pink is applied after fusion.
    cx, cz = 0.46 * side, 1.796
    def shape_ear(v, side=side, cx=cx, cz=cz):
        q = v.copy()
        t = max(0.0, min(1.0, (q.z - cz + .21) / .42))
        q.x = cx + (q.x - cx) * (1.15 - 0.69 * t) + side * 0.080 * t
        q.y -= .053 * t
        return q
    parts.append(L.ellipsoid(f"Ear {side}", (cx, -.14, cz), (.205, .129, .230), FUR, coll, 44, 22, deform=shape_ear))

# Two restrained white muzzle lobes form the expression, without an ink mouth.
for side in (-1, 1):
    parts.append(L.ellipsoid(f"Muzzle lobe {side}", (.084 * side, -.658, 1.224),
                             (.119, .130, .090), FUR, coll, 48, 24))

# body: seated pear, deep haunches, narrower chest
parts.append(L.ellipsoid("Body · haunches", (0, 0.06, 0.40), (0.370, 0.389, 0.366), FUR, coll, 56, 28,
                         deform=lambda p: Vector((p.x * (1 + 0.06 * max(0.0, (0.5 - p.z))),
                                                  p.y * (1 + 0.05 * max(0.0, (0.5 - p.z))), p.z))))
parts.append(L.ellipsoid("Body · chest", (0, -0.03, 0.730), (0.223, 0.266, 0.463), FUR, coll, 48, 24))
parts.append(L.ellipsoid("Body · rump", (0, 0.10, 0.20), (0.353, 0.369, 0.253), FUR, coll, 48, 24))

# front legs: straight, close together
for side in (-1, 1):
    sx = side
    pts = [(0.155 * sx, -0.20, 0.62), (0.165 * sx, -0.300, 0.36), (0.17 * sx, -0.366, 0.16)]
    parts.append(L.tube(f"Front leg {'L' if side > 0 else 'R'}", pts, [0.105, 0.098, 0.092], FUR, coll, 20))
    paw_c = Vector((0.151 * sx, -0.435, 0.092))
    parts.append(L.ellipsoid(f"Paw {'L' if side > 0 else 'R'}", paw_c, (0.109, 0.145, 0.097), FUR, coll, 32, 16))
    for k, spread in enumerate((-0.7, 0.0, 0.7)):
        a = paw_c + Vector((0.055 * spread * sx, -0.085, -0.005))
        b = paw_c + Vector((0.075 * spread * sx, -0.155, -0.008))
        parts.append(L.tube(f"Front toe {side}/{k}", [a, b], [0.048, 0.040], FUR, coll, 12))

# hind feet peeking beside the haunches
for side in (-1, 1):
    sx = side
    foot_c = Vector((0.29 * sx, -0.143, 0.105))
    parts.append(L.ellipsoid(f"Hind foot {'L' if side > 0 else 'R'}", foot_c, (0.126, 0.216, 0.100), FUR, coll, 32, 16))
    for k, spread in enumerate((-0.7, 0.0, 0.7)):
        a = foot_c + Vector((0.06 * spread * sx, -0.10, -0.005))
        b = foot_c + Vector((0.085 * spread * sx, -0.22, -0.008))
        parts.append(L.tube(f"Hind toe {side}/{k}", [a, b], [0.05, 0.042], FUR, coll, 12))

# tail: curls up behind the back
tail_pts = [(0.0, 0.38, 0.27), (0.18, 0.48, 0.34), (0.43, 0.45, 0.42),
            (0.59, 0.30, 0.53), (0.63, 0.23, 0.68), (0.579, 0.19, 0.81)]
parts.append(L.tube("Tail", tail_pts, [0.090, 0.086, 0.081, 0.075, 0.067, 0.053], FUR, coll, 28, cap_start=True, cap_end=True))
parts.append(L.ellipsoid("Tail · rounded tip", tail_pts[-1], (.052, .052, .052), FUR, coll, 28, 16))

body = L.join(parts, "Goyangi · body")
L.remesh_union(body, voxel=0.0145, smooth_iterations=2, smooth_factor=0.45, mat=FUR)
print("body verts", len(body.data.vertices))

# ------------------------------------------------------------------ flush surface paint
# Rasterize the same authored x/z shapes before the neutral pose transform. Each
# polygon occupies one half of a front/back atlas, so color does not bleed to
# the far side of an ear or disappear into the curved muzzle as a decal could.
def paint_surface(surface, material):
    n = 1024
    x = -.83 + (np.arange(n, dtype=np.float32)[None, :] + .5) * 1.66 / n
    z = -.08 + (np.arange(n, dtype=np.float32)[:, None] + .5) * 2.20 / n
    atlas = np.empty((n, n * 2, 4), dtype=np.float32)
    atlas[:] = (254 / 255, 250 / 255, 249 / 255, 1.0)
    front, rear = atlas[:, :n], atlas[:, n:]
    def edge(field, falloff):
        return np.clip(.5 - field / falloff, 0, 1)
    def tint(area, mask, tone):
        rgb = np.array([(tone >> shift & 255) / 255 for shift in (16, 8, 0)], dtype=np.float32)
        alpha = mask[:, :, None]
        area[:, :, :3] = area[:, :, :3] * (1 - alpha) + rgb * alpha
    def ellipse(u, v, rx, rz, exponent=2.0):
        return (np.abs(u / rx)**exponent + np.abs(v / rz)**exponent)**(1 / exponent) - 1
    for side in (-1, 1):
        tint(front, edge(ellipse(x - .361 * side, z - 1.405, .105, .109), .020), 0x241B1E)
        tint(front, edge(ellipse(x - .499 * side, z - 1.254, .091, .040), .036), 0xE6A3CA)
        u, v = x - .472 * side, z - 1.816
        t = np.clip((v + .10) / .205, 0, 1)
        boundary = np.maximum(np.abs(v) - .105, np.abs(u - side * .052 * (t - .36)) - .115 * (1 - .70 * t))
        tint(front, edge(boundary, .004), 0xE6A3CA)
        u, v = x - .086 * side, z - 1.755
        t = (v + .102) / .193
        width = (.013 + .045 * t) * np.maximum(0, np.minimum(1, np.minimum((1 - t) * 20, t * 8)))
        boundary = np.maximum(np.maximum(-t, t - 1) * .193, np.abs(u - side * .042 * (t - .5)) - width)
        tint(front, edge(boundary, .004), 0x241B1E)
    tint(front, edge(ellipse(x, z - 1.193, .010, .021, 1.35), .18), 0xAA9A9D)
    t = np.clip(np.abs(x) / .128, 0, 1)
    crease = np.abs(z - 1.158 - (.026 * t * t - .006 * np.sin(np.pi * t))) - .006 * (1 - t)**.65
    tint(front, edge(np.maximum(np.abs(x) - .128, crease), .0025), 0xAA9A9D)
    for k, center in enumerate((.30, .52, .74)):
        tint(rear, edge(ellipse(x, z - center, .115 - .012 * k, .10, 2.2), .019), 0x241B1E)

    image = bpy.data.images.new("Goyangi · original surface colors", width=2*n, height=n, alpha=False)
    image.colorspace_settings.name = "sRGB"
    image.pixels.foreach_set(atlas.ravel())
    image.update()
    image.pack()
    uv = surface.data.uv_layers.new(name="Goyangi · front and back atlas")
    loops, verts = surface.data.loops, surface.data.vertices
    for polygon in surface.data.polygons:
        center = polygon.center
        ear_patch = center.z > 1.69 and abs(center.x) > .34
        if ear_patch:
            front_facing = polygon.normal.y < -.025 and center.y < -.13
        else:
            front_facing = center.y < -.08
        half = 0 if front_facing else 1
        for index in polygon.loop_indices:
            co = verts[loops[index].vertex_index].co
            u_coord = max(1 / n, min(1 - 1 / n, (co.x + .83) / 1.66))
            v_coord = max(1 / n, min(1 - 1 / n, (co.z + .08) / 2.20))
            uv.data[index].uv = ((u_coord + half) * .5, v_coord)
    tree = material.node_tree
    paint = tree.nodes.new("ShaderNodeTexImage")
    paint.label = "Hand-authored colors on the actual surface"
    paint.image, paint.extension = image, "EXTEND"
    coordinates = tree.nodes.new("ShaderNodeUVMap")
    coordinates.uv_map = uv.name
    tree.links.new(coordinates.outputs["UV"], paint.inputs["Vector"])
    tree.links.new(paint.outputs["Color"], tree.nodes["Principled BSDF"].inputs["Base Color"])


paint_surface(body, FUR)

# Paw pads remain small raised forms intentionally.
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


# Hind paws tip forward with pink pads; the paired front paws are white.
pad_parts = []
for side in (-1, 1):
    tag = "L" if side > 0 else "R"
    for k, (dx, dz) in enumerate(((0.0, -.024), (-.047, .013), (0.0, .029), (.048, .01))):
        pad_parts.append(sticker(f"Hind pad {tag} {k}", (.305 + dx) * side, -1.0, .112 + dz,
                                 .025, .028, DEEPPINK, .004, .008))

pads = L.join(pad_parts, "Goyangi · paw pads")

# ------------------------------------------------------------------ ribbon
ribbon_parts = []
knot_c = Vector((0.615, 0.199, 0.705))
ribbon_parts.append(L.ellipsoid("Ribbon · knot", knot_c, (0.055, 0.05, 0.05), RIBBON, coll, 24, 12))
for side in (-1, 1):
    loop_c = knot_c + Vector((0.075 * side, -0.01, 0.045))
    ribbon_parts.append(L.ellipsoid(f"Ribbon · loop {side}", loop_c, (0.055, 0.035, 0.075), RIBBON, coll, 28, 14,
                                    rot=Matrix.Rotation(math.radians(24 * side), 3, "Y")))
    ribbon_parts.append(L.ellipsoid(f"Ribbon · drop {side}", knot_c + Vector((0.05 * side, -0.02, -0.10)),
                                    (0.038, 0.028, 0.085), RIBBON, coll, 24, 12,
                                    rot=Matrix.Rotation(math.radians(-18 * side), 3, "Y")))
ribbon = L.join(ribbon_parts, "Goyangi · ribbon")

# ------------------------------------------------------------------ rig
bones = [
    ("hips", (0, 0.05, 0.30), (0, 0.05, 0.62), None),
    ("spine", (0, 0.0, 0.55), (0, 0.0, 0.98), "hips"),
    ("head", (0, -0.05, 1.02), (0, -0.08, 1.45), "spine", True),
    ("leg.L", (0.155, -0.20, 0.62), (0.17, -0.366, 0.16), "spine"),
    ("paw.L", (0.17, -0.366, 0.16), (0.151, -0.49, 0.06), "leg.L"),
    ("leg.R", (-0.155, -0.20, 0.62), (-0.17, -0.366, 0.16), "spine"),
    ("paw.R", (-0.17, -0.366, 0.16), (-0.151, -0.49, 0.06), "leg.R"),
    ("tail.base", (0, 0.38, 0.27), (0.37, 0.445, 0.40), "hips"),
    ("tail.tip", (0.37, 0.445, 0.40), (0.579, 0.19, 0.81), "tail.base", True),
]
def pose_shape(co):
    x, y, z = co
    shoulder = min(1, max(0, (z - .48) / .62))
    return (x * (1.0 - .105 * shoulder), y, z * .55 if z <= 1.02 else z - .459)

for obj in (body, pads, ribbon):
    for v in obj.data.vertices:
        v.co = pose_shape(v.co)
    obj.data.update()

def shaped_bone(bone):
    name, start, end, *rest = bone
    return name, pose_shape(start), pose_shape(end), *rest

arm = L.build_armature("Goyangi · rig", [shaped_bone(b) for b in bones], rig_coll)

radii = {"head": 0.50, "spine": 0.36, "hips": 0.34, "leg.L": 0.23, "leg.R": 0.23,
         "paw.L": 0.13, "paw.R": 0.13, "tail.base": 0.14, "tail.tip": 0.12}
zones = {"head": (-0.95, 0.95, -0.85, 0.85, 0.98, 3.0), "spine": (-0.5, 0.5, -0.6, 0.6, 0.58, 1.02),
         "hips": (-0.6, 0.6, -0.5, 0.6, 0.18, 0.58),
         "leg.L": (0.02, 0.34, -0.65, 0.05, 0.0, 0.66), "leg.R": (-0.34, -0.02, -0.65, 0.05, 0.0, 0.66),
         "paw.L": (0.0, 0.34, -0.65, 0.05, 0.0, 0.3), "paw.R": (-0.34, 0.0, -0.65, 0.05, 0.0, 0.3),
         "tail.base": (-0.18, 0.50, 0.29, 0.65, 0.18, 0.56), "tail.tip": (0.43, 0.76, 0.102, 0.51, 0.31, 0.94)}
radii = {name: val * .77 for name, val in radii.items()}
zones = {key:(x0,x1,y0,y1,pose_shape((0,0,z0))[2],pose_shape((0,0,z1))[2])
         for key,(x0,x1,y0,y1,z0,z1) in zones.items()}
L.bind_distance(body, arm, radii=radii, zones=zones, smooth_iterations=3, smooth_factor=0.3)
L.bind_distance(pads, arm, radii=radii, zones=zones, smooth_iterations=2, smooth_factor=0.25)
L.weight_rigid(ribbon, arm, "tail.tip")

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
scene.cycles.use_denoising = False
studio.camera("Hero CAMERA", (0, 0, .79), 24, 8, 2.45)
studio.camera("Front CAMERA", (0, 0, .75), 0, 0, 2.25)
studio.camera("Side CAMERA", (0, 0, .75), 90, 0, 2.25)
studio.camera("Back CAMERA", (0, 0, .75), 180, 0, 2.25)
studio.area("Key · silk", (-2.6, -3.4, 4.0), (0, 0, 1.2), 150, 3.0, (1.0, 0.95, 0.88))
studio.area("Fill · sky", (3.4, -2.6, 1.6), (0, 0, 1.1), 45, 4.0, (0.82, 0.88, 1.0))
studio.area("Rim · afternoon", (1.6, 3.6, 3.0), (0, 0, 1.3), 70, 3.0, (1.0, 0.92, 0.86))
scene.camera = bpy.data.objects["Hero CAMERA"]

bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)
print("saved", blend_path)

L.export_glb(glb_path, [arm, body, pads, ribbon], with_animation=True, with_texcoords=True)
print("exported", glb_path, glb_path.stat().st_size)
