# SPDX-License-Identifier: MIT
"""Build the 고양고양이 study model: an upright white cat with flush face
color, forehead stripes, hanging limbs, a side tail with a yellow
ribbon, a small rig and five emotion clips. Visual proportions follow the
standing reference; geometry and atlas are generated independently.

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

FUR = L.material("01 / Snow", L.srgb(0xFEFDFD), roughness=0.72)
RIBBON = L.material("06 / Buttercup", L.srgb(0xF2C540), roughness=0.45)

# ------------------------------------------------------------------ proportions
HEAD_C = Vector((0.0, -.052, 1.735))
HEAD_R = Vector((.925, .645, .720))
parts = []

def head_deform(p):
    q = p.copy()
    t = (q.z - HEAD_C.z) / HEAD_R.z
    q.x *= 1 - .14 * max(t, 0) + .11 * max(-t, 0)
    # Volume belongs to the head itself: more occiput and cheek depth, with a
    # small smooth center relief on the anterior surface instead of lobes.
    if q.y > HEAD_C.y:
        q.y += .067 * ((q.y - HEAD_C.y) / HEAD_R.y) * math.exp(-((q.z-1.82)/.46)**2)
    else:
        anterior = min(1, (HEAD_C.y-q.y) / .44)
        q.y -= anterior * (.033 * math.exp(-((q.z-1.40)/.135)**2-(q.x/.22)**2))
    return q

# A single wide cheek-to-chin silhouette, not a stack of facial objects.
parts.append(L.superellipsoid("Wide rounded head", HEAD_C, HEAD_R, FUR, coll,
                              96, 48, n=2.30, ny=2.08, deform=head_deform))
for side in (-1, 1):
    cx, cz = .674 * side, 2.290
    def shape_ear(v, side=side, cx=cx):
        q = v.copy()
        t = np.clip((q.z - 2.04) / .58, 0, 1)
        q.x = cx + (q.x - cx) * (1.34 - .88 * t) + side * .071 * t
        q.y -= .04 * t
        return q
    parts.append(L.ellipsoid(f"Outer ear {side}", (cx, -.10, cz), (.212, .215, .332), FUR, coll, 48, 24, deform=shape_ear))

parts.append(L.ellipsoid("Upright torso", (0, .018, .685), (.290, .233, .542), FUR, coll, 64, 32))
parts.append(L.ellipsoid("Hip transition", (0, .018, .375), (.245, .222, .262), FUR, coll, 48, 24))
for side in (-1, 1):
    parts.append(L.tube(f"Relaxed arm {side}", [(.183*side,.015,.984), (.290*side,.005,.815),
        (.361*side,-.012,.601), (.382*side,-.027,.446)], [.094,.090,.075,.062], FUR, coll, 24))
    parts.append(L.ellipsoid(f"Hand {side}", (.379*side,-.027,.422), (.081,.080,.105), FUR, coll, 32, 20))
    parts.append(L.tube(f"Upright leg {side}", [(.121*side,.020,.425), (.137*side,.008,.252),
        (.145*side,-.023,.111)], [.119,.102,.090], FUR, coll, 24))
    parts.append(L.ellipsoid(f"Foot {side}", (.145*side,-.071,.094), (.117,.154,.091), FUR, coll, 36, 20))

# The upright design's bow is mounted at the end of its angled side tail.
tail_pts = [(.10,.18,.42),(.31,.30,.47),(.52,.27,.575),(.72,.24,.669),(.91,.22,.71),(1.003,.19,.713)]
parts.append(L.tube("Tail", tail_pts, [.087,.078,.071,.064,.056,.048], FUR, coll, 30))
parts.append(L.ellipsoid("Tail tip", tail_pts[-1], (.051,.050,.050), FUR, coll, 24, 16))
body = L.join(parts, "Goyangi · standing body")
L.remesh_union(body, voxel=.0145, smooth_iterations=2, smooth_factor=.46, mat=FUR)
L.decimate(body,.70)

# ------------------------------------------------------------------ flush surface paint
# Rasterize the same authored x/z shapes before the neutral pose transform. Each
# polygon occupies one half of a front/back atlas, so color does not bleed to
# the far side of an ear or disappear into the curved muzzle as a decal could.
def paint_surface(surface, material):
    n = 1024
    x = -1.16 + (np.arange(n, dtype=np.float32)[None, :] + .5) * 2.32 / n
    z = -.05 + (np.arange(n, dtype=np.float32)[:, None] + .5) * 2.79 / n
    atlas = np.empty((n, n * 2, 4), dtype=np.float32)
    atlas[:] = (254 / 255, 253 / 255, 253 / 255, 1.0)
    front, rear = atlas[:, :n], atlas[:, n:]
    theta = -np.pi + (np.arange(n, dtype=np.float32)[None,:] + .5) * 2*np.pi/n
    def edge(field, falloff=.006):
        return np.clip(.5 - field / falloff, 0, 1)
    def tint(area, mask, tone):
        rgb = np.array([(tone >> shift & 255) / 255 for shift in (16, 8, 0)], dtype=np.float32)
        alpha = mask[:, :, None]
        area[:, :, :3] = area[:, :, :3] * (1 - alpha) + rgb * alpha
    def ellipse(u, v, rx, rz):
        return (np.square(u / rx) + np.square(v / rz))**.5 - 1
    def stroke(points, radius):
        # Nearest clamped segment gives rounded caps and continuous dark ink.
        distance = np.full((n,n), 99., dtype=np.float32)
        for (x0,z0), (x1,z1) in zip(points, points[1:]):
            dx, dz = x1-x0, z1-z0
            t = np.clip(((x-x0)*dx + (z-z0)*dz) / (dx*dx+dz*dz), 0, 1)
            np.minimum(distance, np.square(x-x0-t*dx)+np.square(z-z0-t*dz), out=distance)
        return edge(np.sqrt(distance)-radius, .005)

    for side in (-1, 1):
        tint(front, edge(ellipse(x - .495*side,z-1.678,.143,.150),.033),0x0F0B12)
        tint(front, edge(ellipse(x - (.495*side-.049),z-1.738,.047,.048),.065),0xFFFFFF)
        tint(front, edge(ellipse(x - .676*side,z-1.425,.132,.068),.28),0xF5E0DC)
        u, v = x*side, z
        inner_t = np.clip((v-2.211)/.317,0,1)
        bottom = 2.213 + .52*np.maximum(.681-u,0)
        ear = np.maximum(np.maximum(bottom-v,v-2.528),
                         np.abs(u-(.679+.068*inner_t))-(.127*(1-inner_t)**.72+.009))
        tint(front, edge(ear,.006),0xF5C9D8)
        stripe_t = np.clip((z-2.116)/.345,0,1)
        stripe = np.maximum(2.116-z, np.abs(x*side-(.089+.055*stripe_t))
                            -(.002+.071*stripe_t**.69))
        tint(front, edge(stripe,.007),0x19111A)

        # Mark fingers on the coat without adding overlapping toy-like spheres.
        for k in range(2):
            cx=(.351+k*.041)*side
            tint(front,stroke([(cx,.333),(cx+.007*side,.366)],.004),0x9D9397)
            cx=(.129+k*.040)*side
            tint(front,stroke([(cx,.026),(cx+.006*side,.051)],.004),0x9D9397)

    # A graphic black W mouth with a tiny blush-colored opening.
    left = [(-.218,1.411),(-.207,1.371),(-.181,1.347),(-.143,1.336),
            (-.105,1.338),(-.069,1.349),(-.041,1.365),(-.014,1.390),(0,1.411)]
    right = [(-px,pz) for px,pz in reversed(left)]
    opening = ellipse(x,z-1.337,.091,.061)
    tint(front, edge(opening,.075),0x1A1119)
    tongue = ellipse(x,z-1.320,.056,.021)
    tint(front,edge(tongue,.12),0xF4C0D2)
    tint(front,stroke(left+right[1:],.012),0x1A1119)
    # Reference curls show transverse coat stripes, not a column of dots.
    # Cylindrical UV around the trunk preserves continuous, tapered wraps.
    for center, span, width, sweep in ((.548,1.29,.030,.069),
                                       (.729,1.43,.037,.078),
                                       (.909,1.30,.034,.067)):
        turn = np.abs(theta)/span
        progress = np.minimum(turn,1)
        arc = center - sweep * progress**1.35
        thickness = width * np.maximum(0,1-progress**2)**.82
        band = np.maximum(np.abs(z-arc)-thickness, (turn-1)*.15)
        tint(rear,edge(band,.005),0x26202A)
    # Separate chart island for the underside of both hind paws. Keep it
    # outside the rear coat stripes so pink never appears on the ankles.
    pad_x = .12 * (theta / (2*np.pi) - .381) / .089
    pad_y = (z - .122) / .63
    tint(rear,edge(ellipse(pad_x,pad_y-.006,.039,.037),.12),0xEAB6C5)
    for toe in (-1,0,1):
        tint(rear,edge(ellipse(pad_x-toe*.032,pad_y+.047,.011,.013),.16),0xEAB6C5)
    image = bpy.data.images.new("Goyangi · original surface colors", width=2*n, height=n, alpha=False)
    image.colorspace_settings.name = "sRGB"
    image.pixels.foreach_set(atlas.ravel())
    image.update()
    image.pack()
    uv = surface.data.uv_layers.new(name="Goyangi · face and wrapped coat")
    loops, verts = surface.data.loops, surface.data.vertices
    for polygon in surface.data.polygons:
        center = polygon.center
        ear_patch = center.z > 2.21 and abs(center.x) > .49
        if ear_patch:
            front_facing = polygon.normal.y < -.025 and center.y < -.07
        else:
            front_facing = center.y < -.08
        half = 0 if front_facing else 1
        c = polygon.center
        body_width = .292 * math.sqrt(max(.08,1-((c.z-.68)/.54)**2))
        trunk = (.415 < c.z < 1.00 and c.y > .025 and polygon.normal.y > -.02
                 and abs(c.x) <= body_width + .018
                 and (c.x < .25 or c.y < .34))
        sole = (center.z < .075 and center.y < -.015 and
                .034 < abs(center.x) < .265 and polygon.normal.z < -.43)
        if sole:
            foot_side = math.copysign(1, center.x)
        for index in polygon.loop_indices:
            co = verts[loops[index].vertex_index].co
            h = half
            u = (co.x + 1.16) / 2.32
            v = (co.z + .05) / 2.79
            if sole:
                h = 1
                u = .881 + (co.x*foot_side-.145)*(.089/.12)
                v = (.172 + (co.y+.088)*.63) / 2.79
            elif trunk:
                h = 1
                theta_co = math.atan2(co.x, (co.y-.018)*1.22)
                u = (theta_co+math.pi)/(2*math.pi)
            elif h == 1:
                # The cylindrical band island is used only by the torso.
                u = .014
            u_coord = max(1 / n, min(1 - 1 / n, u))
            v_coord = max(1 / n, min(1 - 1 / n, v))
            uv.data[index].uv = ((u_coord + h) * .5, v_coord)
    tree = material.node_tree
    paint = tree.nodes.new("ShaderNodeTexImage")
    paint.label = "Hand-authored colors on the actual surface"
    paint.image, paint.extension = image, "EXTEND"
    coordinates = tree.nodes.new("ShaderNodeUVMap")
    coordinates.uv_map = uv.name
    tree.links.new(coordinates.outputs["UV"], paint.inputs["Vector"])
    tree.links.new(paint.outputs["Color"], tree.nodes["Principled BSDF"].inputs["Base Color"])


paint_surface(body, FUR)

# Tail runs through the band. Tapered closed folds meet at the cloth knot,
# rather than reading as four separate teardrops floating near the tip.
ribbon_parts = []
knot_c = Vector((.855,.223,.738))
ribbon_parts.append(L.ellipsoid("Ribbon knot", knot_c, (.073,.060,.047), RIBBON, coll, 28, 16))
ribbon_parts.append(L.ellipsoid("Wrapped ribbon band", (.861,.225,.695),
                                (.063,.067,.069), RIBBON, coll, 32, 18))
for side in (-1,1):
    r = Matrix.Rotation(math.radians(39*side),3,"Y")
    loop_c = knot_c + Vector((.085*side,-.007,.057))
    def fold(q):
        v = r.inverted() @ (q - loop_c)
        v.x *= .72 + .36 * (v.z/.096 + 1)
        return loop_c + r @ v
    ribbon_parts.append(L.ellipsoid(f"Folded loop {side}", loop_c,
        (.057,.035,.096), RIBBON, coll, 36, 20, rot=r, deform=fold))
    ribbon_parts.append(L.ellipsoid(f"Short ribbon end {side}", knot_c+Vector((.040*side,-.017,-.058)),
        (.026,.024,.071), RIBBON, coll, 28, 14, rot=r.inverted()))
ribbon=L.join(ribbon_parts,"Goyangi · golden bow")
L.remesh_union(ribbon, voxel=.0045, smooth_iterations=2, smooth_factor=.41, mat=RIBBON)
L.decimate(ribbon,.58)

bones=[
 ("hips",(0,0,.30),(0,0,.54),None),
 ("spine",(0,0,.51),(0,0,.98),"hips"),
 ("head",(0,0,1.02),(0,-.05,1.75),"spine",True),
 ("leg.L",(.19,.01,.98),(.35,-.01,.61),"spine"),
 ("paw.L",(.35,-.01,.61),(.38,-.027,.409),"leg.L"),
 ("leg.R",(-.19,.01,.98),(-.35,-.01,.61),"spine"),
 ("paw.R",(-.35,-.01,.61),(-.38,-.027,.409),"leg.R"),
 ("tail.base",(.10,.18,.42),(.55,.26,.59),"hips"),
 ("tail.tip",(.55,.26,.59),(1.003,.19,.713),"tail.base",True),
 ("foot.L",(.121,.02,.41),(.145,-.035,.075),"hips"),
 ("foot.R",(-.121,.02,.41),(-.145,-.035,.075),"hips"),
]
arm=L.build_armature("Goyangi · rig",bones,rig_coll)
radii={"head":.48,"spine":.29,"hips":.25,"leg.L":.103,"leg.R":.103,"paw.L":.106,"paw.R":.106,
       "tail.base":.12,"tail.tip":.11,"foot.L":.16,"foot.R":.16}
zones={"head":(-1.1,1.1,-.79,.72,1.02,3),
       "spine":(-.25,.25,-.26,.27,.43,1.09), "hips":(-.31,.31,-.25,.27,.24,.64),
       "leg.L":(.195,.47,-.15,.13,.51,1.03), "leg.R":(-.47,-.195,-.15,.13,.51,1.03),
       "paw.L":(.282,.52,-.16,.14,.275,.69), "paw.R":(-.52,-.282,-.16,.14,.275,.69),
       "tail.base":(.053,.62,.17,.43,.32,.71), "tail.tip":(.5,1.15,.11,.37,.47,.87),
       "foot.L":(.008,.29,-.24,.21,0,.46), "foot.R":(-.29,-.008,-.24,.21,0,.46)}
L.bind_distance(body,arm,radii=radii,zones=zones,smooth_iterations=3,smooth_factor=.28)
L.weight_rigid(ribbon,arm,"tail.tip")

# ------------------------------------------------------------------ animations
class NeutralLoops(L.Animator):
    """Prevent unkeyed channels from inheriting poses from the prior clip."""
    def neutral(self, frame):
        for bone in self.arm.pose.bones:
            bone.location = (0,0,0)
            bone.rotation_quaternion = (1,0,0,0)
            bone.scale = (1,1,1)
            for channel in ("location", "rotation_quaternion", "scale"):
                bone.keyframe_insert(channel,frame=frame)
    def start(self, name):
        action = super().start(name)
        self.neutral(0)
        return action
    def finish(self, frame_end, name):
        self.neutral(frame_end)
        return super().finish(frame_end,name)


anim = NeutralLoops(arm, scene)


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
scene.frame_set(0)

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
studio.camera("Hero CAMERA", (0, 0, 1.31), 24, 8, 3.4)
studio.camera("Front CAMERA", (0, 0, 1.31), 0, 0, 3.2)
studio.camera("Side CAMERA", (0, 0, 1.31), 90, 0, 3.2)
studio.camera("Back CAMERA", (0, 0, 1.31), 180, 0, 3.2)
studio.area("Key · silk", (-2.6, -3.4, 4.0), (0, 0, 1.2), 150, 3.0, (1.0, 0.95, 0.88))
studio.area("Fill · sky", (3.4, -2.6, 1.6), (0, 0, 1.1), 45, 4.0, (0.82, 0.88, 1.0))
studio.area("Rim · afternoon", (1.6, 3.6, 3.0), (0, 0, 1.3), 70, 3.0, (1.0, 0.92, 0.86))
scene.camera = bpy.data.objects["Hero CAMERA"]

bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)
print("saved", blend_path)

L.export_glb(glb_path, [arm, body, ribbon], with_animation=True, with_texcoords=True)
print("exported", glb_path, glb_path.stat().st_size)
