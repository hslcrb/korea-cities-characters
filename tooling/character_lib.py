# SPDX-License-Identifier: MIT
"""Shared procedural helpers for the city character studies.

Every shape here is authored from scratch in Blender: no bitmaps, no traced
official artwork. The helpers cover smooth blended volumes (voxel union),
surface decals projected on a finished mesh, tapered limbs, simple rigs,
and pose based actions exported as glTF animation clips.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

TAU = math.pi * 2


# --------------------------------------------------------------------------- scene

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.unit_settings.system = "METRIC"
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = False
    scene.cycles.device = "CPU"
    scene.view_settings.view_transform = "Standard"
    return scene


def material(name, color, roughness=0.52, subsurface=0.0, metallic=0.0, coat=0.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if subsurface:
        bsdf.inputs["Subsurface Weight"].default_value = subsurface
        if "Subsurface Radius" in bsdf.inputs:
            bsdf.inputs["Subsurface Radius"].default_value = (0.12, 0.09, 0.07)
        if "Subsurface Scale" in bsdf.inputs:
            bsdf.inputs["Subsurface Scale"].default_value = 0.06
    mat.diffuse_color = (*color, 1.0)
    return mat


def srgb(hex_value):
    """0xRRGGBB to linear-ish float triple for Principled base colour."""
    r = ((hex_value >> 16) & 255) / 255
    g = ((hex_value >> 8) & 255) / 255
    b = (hex_value & 255) / 255

    def to_linear(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (to_linear(r), to_linear(g), to_linear(b))


def collection(name):
    coll = bpy.data.collections.get(name)
    if coll is None:
        coll = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(coll)
    return coll


# --------------------------------------------------------------------------- meshes

def mesh_object(name, verts, faces, mat, coll, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate(verbose=False)
    me.update()
    if smooth:
        for poly in me.polygons:
            poly.use_smooth = True
    obj = bpy.data.objects.new(name, me)
    coll.objects.link(obj)
    if mat:
        me.materials.append(mat)
    return obj


def sphere_mesh(segs, rings):
    """Unit UV sphere: top pole, rings-1 latitude rings, bottom pole."""
    verts = [Vector((0, 0, 1))]
    for j in range(1, rings):
        phi = math.pi * j / rings
        sp, cp = math.sin(phi), math.cos(phi)
        for i in range(segs):
            th = TAU * i / segs
            verts.append(Vector((sp * math.cos(th), sp * math.sin(th), cp)))
    verts.append(Vector((0, 0, -1)))
    faces = []
    for i in range(segs):
        faces.append((0, 1 + (i + 1) % segs, 1 + i))
    for j in range(rings - 2):
        a = 1 + j * segs
        b = a + segs
        for i in range(segs):
            i2 = (i + 1) % segs
            faces.append((a + i, a + i2, b + i2, b + i))
    last = 1 + (rings - 2) * segs
    bottom = len(verts) - 1
    for i in range(segs):
        faces.append((last + i, last + (i + 1) % segs, bottom))
    return verts, faces


def ellipsoid(name, center, radii, mat, coll, segs=56, rings=28, rot=None, deform=None):
    verts, faces = sphere_mesh(segs, rings)
    out = []
    rmat = Matrix.Identity(3) if rot is None else rot
    for v in verts:
        p = Vector((v.x * radii[0], v.y * radii[1], v.z * radii[2]))
        p = rmat @ p + Vector(center)
        if deform:
            p = deform(p)
        out.append(p)
    return mesh_object(name, out, faces, mat, coll)


def superellipsoid(name, center, radii, mat, coll, segs=64, rings=32, n=2.4, ny=None, deform=None):
    """Rounded box: sphere pushed onto a superellipsoid (wide faces, soft corners)."""
    ny = n if ny is None else ny
    verts, faces = sphere_mesh(segs, rings)

    def f(c, e):
        return math.copysign(abs(c) ** (2.0 / e), c)

    out = []
    for v in verts:
        p = Vector((f(v.x, n) * radii[0], f(v.y, ny) * radii[1], f(v.z, n) * radii[2])) + Vector(center)
        if deform:
            p = deform(p)
        out.append(p)
    return mesh_object(name, out, faces, mat, coll)


def tube(name, points, radii, mat, coll, segs=20, cap_start=True, cap_end=True):
    """Sweep a circle along a polyline with parallel transport frames."""
    pts = [Vector(p) for p in points]
    if isinstance(radii, (int, float)):
        radii = [float(radii)] * len(pts)
    tangents = []
    for i in range(len(pts)):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == len(pts) - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        tangents.append(t.normalized())
    # initial frame
    up = Vector((0, 0, 1))
    if abs(tangents[0].dot(up)) > 0.95:
        up = Vector((0, 1, 0))
    side = tangents[0].cross(up).normalized()
    up = side.cross(tangents[0]).normalized()
    frames = [(side, up)]
    for i in range(1, len(pts)):
        prev_t, t = tangents[i - 1], tangents[i]
        axis = prev_t.cross(t)
        side, up = frames[-1]
        if axis.length > 1e-6:
            ang = prev_t.angle(t)
            rot = Matrix.Rotation(ang, 3, axis.normalized())
            side, up = rot @ side, rot @ up
        frames.append((side, up))
    verts, faces = [], []
    for i, p in enumerate(pts):
        s, u = frames[i]
        for k in range(segs):
            a = TAU * k / segs
            verts.append(p + s * (math.cos(a) * radii[i]) + u * (math.sin(a) * radii[i]))
    for i in range(len(pts) - 1):
        a = i * segs
        b = a + segs
        for k in range(segs):
            k2 = (k + 1) % segs
            faces.append((a + k, a + k2, b + k2, b + k))
    if cap_start:
        verts.append(pts[0])
        tip = len(verts) - 1
        for k in range(segs):
            faces.append((tip, (k + 1) % segs, k))
    if cap_end:
        verts.append(pts[-1])
        tip = len(verts) - 1
        base = (len(pts) - 1) * segs
        for k in range(segs):
            faces.append((tip, base + k, base + (k + 1) % segs))
    return mesh_object(name, verts, faces, mat, coll)


def sphere_cap(name, center, radius, axis, half_angle, mat, coll, segs=48, rings=14, bulge=1.0):
    """Cap of a sphere around `axis`, flush with a sphere of the same centre."""
    axis = Vector(axis).normalized() if isinstance(axis, (tuple, list, Vector)) else axis
    # frame
    ref = Vector((0, 1, 0)) if abs(axis.y) < 0.9 else Vector((0, 0, 1))
    s = axis.cross(ref).normalized()
    u = s.cross(axis).normalized()
    verts = [Vector(center) + axis * radius * bulge]
    for j in range(1, rings + 1):
        ang = half_angle * j / rings
        for i in range(segs):
            th = TAU * i / segs
            d = (axis * math.cos(ang) + (s * math.cos(th) + u * math.sin(th)) * math.sin(ang)).normalized()
            verts.append(Vector(center) + d * radius * bulge)
    faces = []
    for i in range(segs):
        faces.append((0, 1 + (i + 1) % segs, 1 + i))
    for j in range(rings - 1):
        a = 1 + j * segs
        b = a + segs
        for i in range(segs):
            i2 = (i + 1) % segs
            faces.append((a + i, a + i2, b + i2, b + i))
    return mesh_object(name, verts, faces, mat, coll)


def box_rounded(name, center, size, mat, coll, radius=0.06, segs=12):
    """Rounded box via a subdivided cube pushed onto a superellipsoid."""
    sx, sy, sz = (s * 0.5 for s in size)
    verts, faces = sphere_mesh(segs * 3, segs * 2)
    out = []
    n = 2.6
    for v in verts:
        p = Vector((
            math.copysign(abs(v.x) ** (2 / n), v.x) * sx,
            math.copysign(abs(v.y) ** (2 / n), v.y) * sy,
            math.copysign(abs(v.z) ** (2 / n), v.z) * sz,
        ))
        out.append(p + Vector(center))
    return mesh_object(name, out, faces, mat, coll)


# --------------------------------------------------------------------------- joins

def join(objects, name=None):
    objects = [o for o in objects if o]
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    if name:
        obj.name = name
        obj.data.name = name
    return obj


def apply_transforms(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def remesh_union(obj, voxel=0.018, smooth_iterations=2, smooth_factor=0.55, mat=None):
    apply_transforms(obj)
    if mat:
        obj.data.materials.clear()
        obj.data.materials.append(mat)
    mod = obj.modifiers.new("Union remesh", "REMESH")
    mod.mode = "VOXEL"
    mod.voxel_size = voxel
    mod.use_smooth_shade = True
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    if smooth_iterations:
        sm = obj.modifiers.new("Relax", "SMOOTH")
        sm.factor = smooth_factor
        sm.iterations = smooth_iterations
        bpy.ops.object.modifier_apply(modifier=sm.name)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def decimate(obj, ratio):
    mod = obj.modifiers.new("Reduce", "DECIMATE")
    mod.ratio = ratio
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


# --------------------------------------------------------------------------- decals

def project_patch(name, target, center2d, mask, mat, coll, right, up, normal,
                  steps_theta=120, steps_r=12, offset=0.004, reach=3.0, max_radius=2.0, quiet=False):
    """Star shaped 2D outline projected onto `target` along -normal."""
    right = Vector(right).normalized()
    up = Vector(up).normalized()
    normal = Vector(normal).normalized()
    c2 = Vector((center2d[0], center2d[1]))

    def hit(u, v):
        origin = right * u + up * v - normal * reach
        ok, loc, nor, idx = target.ray_cast(origin, normal, distance=reach * 2.2)
        if not ok:
            if not quiet:
                print("  decal miss", name, round(u, 3), round(v, 3))
            return None
        return loc, nor

    def radius_at(theta):
        d = Vector((math.cos(theta), math.sin(theta)))
        lo, hi = 0.0005, max_radius
        if mask(d.x * hi, d.y * hi):
            return hi
        for _ in range(28):
            mid = (lo + hi) * 0.5
            if mask(d.x * mid, d.y * mid):
                lo = mid
            else:
                hi = mid
        return lo

    verts, faces = [], []
    center_hit = hit(c2.x, c2.y)
    if center_hit is None:
        raise RuntimeError("decal centre missed the surface")
    verts.append(center_hit[0] + center_hit[1] * offset)
    ring_start = []
    for j in range(1, steps_r + 1):
        frac = j / steps_r
        ring_start.append(len(verts))
        for i in range(steps_theta):
            th = TAU * i / steps_theta
            r = frac * radius_at(th)
            u = c2.x + math.cos(th) * r
            v = c2.y + math.sin(th) * r
            h = hit(u, v)
            tries = 0
            while h is None and tries < 10:
                r *= 0.86
                u = c2.x + math.cos(th) * r
                v = c2.y + math.sin(th) * r
                h = hit(u, v)
                tries += 1
            if h is None:
                return None
            loc, nor = h
            verts.append(loc + nor * offset)
    # centre fan
    first = ring_start[0]
    for i in range(steps_theta):
        faces.append((0, first + i, first + (i + 1) % steps_theta))
    for j in range(steps_r - 1):
        a, b = ring_start[j], ring_start[j + 1]
        for i in range(steps_theta):
            i2 = (i + 1) % steps_theta
            faces.append((a + i, b + i, b + i2, a + i2))
    return mesh_object(name, verts, faces, mat, coll)


def ellipse_mask(a, b, n=2.0):
    def inside(u, v):
        return (abs(u / a) ** n + abs(v / b) ** n) <= 1.0
    return inside


def smile_mask(a, b, curve=0.0, n=2.0):
    """Wide lens; `curve` lifts the ends of the mouth line upward."""
    def inside(u, v):
        vv = v - curve * (u / a) ** 2
        return (abs(u / a) ** n + abs(vv / b) ** n) <= 1.0
    return inside


# --------------------------------------------------------------------------- rig

def build_armature(name, bones, coll):
    """bones: list of (name, head, tail, parent, connected, roll_hint)"""
    data = bpy.data.armatures.new(name)
    obj = bpy.data.objects.new(name, data)
    coll.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    created = {}
    for spec in bones:
        bname, head, tail, parent = spec[0], spec[1], spec[2], spec[3]
        eb = data.edit_bones.new(bname)
        eb.head = Vector(head)
        eb.tail = Vector(tail)
        if parent:
            eb.parent = created[parent]
            eb.use_connect = bool(spec[4]) if len(spec) > 4 else False
        created[bname] = eb
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in obj.pose.bones:
        pb.rotation_mode = "XYZ"
    return obj


def bind(mesh_obj, arm_obj):
    """Parent with automatic (bone heat) weights."""
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    mod = next(m for m in mesh_obj.modifiers if m.type == "ARMATURE")
    mod.use_deform_preserve_volume = True
    return mesh_obj


def bind_distance(mesh_obj, arm_obj, radii=None, zones=None, smooth_iterations=14, smooth_factor=0.5):
    """Assign every vertex to its nearest bone (scaled by a per-bone radius).
    `zones` maps bone name to (xmin, xmax, ymin, ymax, zmin, zmax) in rest
    space; vertices outside a bone's box are penalised so a bone cannot steal
    a neighbouring part (the head the chest, a front leg the hind foot), and
    the weight field is relaxed across the surface for soft joints."""
    radii = radii or {}
    zones = zones or {}
    bones = [b for b in arm_obj.data.bones if b.use_deform]
    for vg in list(mesh_obj.vertex_groups):
        mesh_obj.vertex_groups.remove(vg)
    groups = {b.name: mesh_obj.vertex_groups.new(name=b.name) for b in bones}

    def seg_distance(p, a, b):
        ab = b - a
        t = 0.0 if ab.length_squared == 0 else max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
        return (p - (a + ab * t)).length

    for v in mesh_obj.data.vertices:
        p = v.co
        best, best_d = None, 1e9
        for b in bones:
            d = seg_distance(p, b.head_local, b.tail_local) / radii.get(b.name, 0.3)
            box = zones.get(b.name)
            if box and not (box[0] <= p.x <= box[1] and box[2] <= p.y <= box[3] and box[4] <= p.z <= box[5]):
                d *= 4.0
            if d < best_d:
                best, best_d = b, d
        groups[best.name].add([v.index], 1.0, "REPLACE")

    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
    bpy.ops.object.vertex_group_smooth(group_select_mode="ALL", factor=smooth_factor, repeat=smooth_iterations)
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
    bpy.ops.object.mode_set(mode="OBJECT")

    mod = mesh_obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm_obj
    mesh_obj.parent = arm_obj
    return mesh_obj


def weight_rigid(mesh_obj, arm_obj, bone, falloff_bone=None, axis=None):
    """Give every vertex full weight to one bone (face decals, ribbons)."""
    for vg in list(mesh_obj.vertex_groups):
        mesh_obj.vertex_groups.remove(vg)
    vg = mesh_obj.vertex_groups.new(name=bone)
    vg.add([v.index for v in mesh_obj.data.vertices], 1.0, "REPLACE")
    if falloff_bone:
        other = mesh_obj.vertex_groups.new(name=falloff_bone)
        origin = arm_obj.data.bones[bone].head_local
        direction = Vector(axis).normalized()
        for v in mesh_obj.data.vertices:
            t = (v.co - origin).dot(direction)
            w = max(0.0, min(1.0, t / 0.12))
            if w > 0:
                other.add([v.index], 1.0 - w, "REPLACE")
                vg.add([v.index], w, "REPLACE")
    mod = mesh_obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm_obj
    mesh_obj.parent = arm_obj
    return mesh_obj


# --------------------------------------------------------------------------- animation

class Animator:
    """Pose helper: rotations are given in armature space and converted into
    each bone's local space, so authoring stays readable."""

    def __init__(self, arm, scene):
        self.arm = arm
        self.scene = scene
        if arm.animation_data is None:
            arm.animation_data_create()
        for pb in arm.pose.bones:
            pb.rotation_mode = "QUATERNION"

    def _rest(self, bone):
        return self.arm.data.bones[bone].matrix_local.to_3x3()

    def _rel(self, bone):
        b = self.arm.data.bones[bone]
        if b.parent is None:
            return self._rest(bone)
        return b.parent.matrix_local.to_3x3().inverted() @ self._rest(bone)

    def _parent_rest(self, bone):
        b = self.arm.data.bones[bone]
        return b.parent.matrix_local.to_3x3() if b.parent else Matrix.Identity(3)

    def local_rot(self, bone, rot_deg, parent_world=None):
        """Armature-space Euler rotation converted into the bone's local space,
        taking the already-posed parent into account."""
        from mathutils import Euler
        R = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix()
        base = (parent_world if parent_world is not None else self._parent_rest(bone)) @ self._rel(bone)
        return (base.inverted() @ R @ base).to_quaternion()

    def local_aim(self, bone, direction, parent_world=None):
        """Point the bone's Y axis at an armature-space direction. The rotation
        is computed against where the bone currently points (parent pose
        included), so children follow their posed parent correctly."""
        from mathutils import Quaternion
        b = self.arm.data.bones[bone]
        base = (parent_world if parent_world is not None else self._parent_rest(bone)) @ self._rel(bone)
        current = (base @ Vector((0, 1, 0))).normalized()
        target = Vector(direction).normalized()
        R = current.rotation_difference(target).to_matrix()
        return (base.inverted() @ R @ base).to_quaternion()

    def start(self, name):
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        self.arm.animation_data.action = act
        self.action = act
        self._prev_q = {}
        return act

    def _continuous(self, bone, q):
        """Keep quaternion sign continuous between keys: fcurves interpolate
        componentwise, so a flipped sign would sweep through a degenerate
        half-turn and smear the mesh."""
        prev = self._prev_q.get(bone)
        if prev is not None and prev.dot(q) < 0:
            q = q.copy()
            q.negate()
        self._prev_q[bone] = q
        return q

    def pose(self, frame, bones):
        # hierarchy order so parent poses are known when children convert
        order = list(bones.keys())
        order.sort(key=lambda n: len(self.arm.data.bones[n].parent_recursive))
        posed = {}
        for bname in order:
            if bname not in bones:
                continue
            props = bones[bname]
            pb = self.arm.pose.bones[bname]
            parent_world = None
            par = self.arm.data.bones[bname].parent
            if par is not None and par.name in posed:
                parent_world = posed[par.name]
            base = (parent_world if parent_world is not None else self._parent_rest(bname)) @ self._rel(bname)
            if "aim" in props:
                q = self._continuous(bname, self.local_aim(bname, props["aim"], parent_world))
                pb.rotation_quaternion = q
                pb.keyframe_insert("rotation_quaternion", frame=frame)
                posed[bname] = base @ q.to_matrix()
            elif "rot" in props:
                q = self._continuous(bname, self.local_rot(bname, props["rot"], parent_world))
                pb.rotation_quaternion = q
                pb.keyframe_insert("rotation_quaternion", frame=frame)
                posed[bname] = base @ q.to_matrix()
            else:
                posed[bname] = base
            if "loc" in props:
                pb.location = base.inverted() @ Vector(props["loc"])
                pb.keyframe_insert("location", frame=frame)
            if "scale" in props:
                pb.scale = Vector(props["scale"])
                pb.keyframe_insert("scale", frame=frame)

    def finish(self, frame_end, name):
        act = self.action
        act.frame_start = 0
        act.frame_end = frame_end
        for fc in act.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
        self.arm.animation_data.action = None
        return act


def export_glb(path, objects, with_animation=True, with_texcoords=False,
               animation_mode="ACTIONS", morph_normals=True):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    kwargs = dict(
        filepath=str(path),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
        export_texcoords=with_texcoords,
        export_normals=True,
        export_materials="EXPORT",
        export_animations=with_animation,
        export_optimize_animation_size=True,
    )
    if with_animation:
        kwargs.update(
            export_animation_mode=animation_mode,
            export_morph_normal=morph_normals,
            export_bake_animation=False,
            export_anim_single_armature=True,
            export_anim_slide_to_zero=True,
            export_frame_range=False,
            export_force_sampling=True,
            export_optimize_animation_keep_anim_armature=True,
        )
    bpy.ops.export_scene.gltf(**kwargs)
