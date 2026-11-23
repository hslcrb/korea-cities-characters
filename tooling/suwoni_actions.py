# SPDX-License-Identifier: MIT
"""Full-body interpretations for the 2016 Suwoni, authored in Blender axes.

+Z is up and -Y is toward the viewer. Foot contacts are evaluated on the skin
at every authored ground key, not inferred from the end of a bone.
"""
from math import cos, pi
import bpy
from mathutils import Vector

REST = {"rot": (0, 0, 0), "scale": (1, 1, 1), "loc": (0, 0, 0)}
DOWN_ARM = {"arm": (.23, -.06, -.97), "forearm": (.01, -.18, -.98), "hand": (-.02, -.23, -.97)}
NEUTRAL_LEG = {"leg": (.19, -.18, -.96), "shin": (.12, -.16, -.98), "foot": (.03, -.78, -.62)}


def limbs(pose, side, aims):
    sign = 1 if side == "L" else -1
    for joint, (x,y,z) in aims.items():
        pose[f"{joint}.{side}"] = {**REST, "aim": (x * sign, y, z)}
    return pose


def expression(anim, torso=(0,0,0), head=(0,0,0)):
    pose = {p.name: dict(REST) for p in anim.arm.pose.bones}
    pose["spine"]["rot"] = torso
    pose["head"]["rot"] = head
    return pose


def build_actions(anim, body):
    view = bpy.context.view_layer

    def lowest_z():
        mesh = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        return min(v.co.z for v in mesh.vertices)

    anim.scene.frame_set(0)
    view.update()
    floor_z = lowest_z()

    def record(frame, pose, lift=0.):
        # Evaluate this key at its exact frame before offsetting the root.
        anim.pose(frame, pose)
        anim.scene.frame_set(frame)
        view.update()
        dh = floor_z + lift - lowest_z()
        hips = anim.arm.pose.bones["hips"]
        hips.location += hips.bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, dh))
        hips.keyframe_insert("location", frame=frame)

    def clip(name, entries):
        anim.start(name)
        for args in entries:
            record(*args)
        return anim.finish(entries[-1][0], name)

    def standing(t=0):
        return expression(anim, head=(0, .55*t, 1.6*t))

    idle = clip("Idle", [(0,standing()), (25,standing(1)), (50,standing(0)),
                         (75,standing(-1)), (100,standing())])

    def waving(phase):
        # Open to the side first; upright wrist oscillates independently.
        p = expression(anim, torso=(0, -2, -3), head=(0, -2, phase*3))
        limbs(p,"R", {"arm": (.92,-.24,.32), "forearm": (.67,-.42,.70),
                     "hand": (.36+phase*.24,-.32,.88)})
        # The illustrated greeting uses a deliberately elongated reach.
        # Extend along the posed axes so fingers clear the head in front view.
        p["forearm.R"]["loc"] = (-.116,-.030,.039)
        p["hand.R"]["loc"] = (-.048,-.030,.048)
        limbs(p,"L", {"arm": (.49,.10,-.86), "forearm": (.54,.07,-.85), "hand": (.52,-.2,-.83)})
        limbs(p,"R", {"leg": (.52,-.38,-.76), "shin": (.54,-.50,-.66), "foot": (.55,-.64,-.54)})
        return p

    wave = clip("Wave", [(f,waving(t)) for f,t in ((0,0),(10,-1),(22,1),(34,-1),(46,1),(58,0),(72,0))])

    def gait(t, running):
        pace = 1.0 if running else .57
        p = expression(anim, torso=(15 if running else 5,0,-5*t), head=(-7 if running else -3,0,3*t))
        for side, swing in (("L",t),("R",-t)):
            limbs(p,side,{"leg":(.09,-.83*pace*swing,-.70),
                           "shin":(.09,-.65*pace*swing + .52*max(0,-swing),-.81),
                           "foot":(.03,-.78,-.62)})
            limbs(p,side,{"arm":(.29,.75*pace*swing,-.71),
                           "forearm":(.19,.63*pace*swing-.28,-.67 if not running else -.40),
                           "hand":(.17,.45*pace*swing-.28,-.78)})
        return p

    def make_gait(name, period, running):
        values = []
        for i in range(9):
            theta = 2*pi*i/8
            phase = cos(theta)
            lift = .115*(1-phase*phase) if running else 0
            values.append((period*i//8,gait(phase,running),lift))
        return clip(name, values)

    walk = make_gait("Walk", 48, False)
    run = make_gait("Run", 32, True)

    def jump_pose(load, spread):
        p = expression(anim,(10*load,0,0),(-9*load,0,0))
        for side in ("L","R"):
            limbs(p,side,{"leg": (.19,-.95*load,-.93), "shin": (.12,.83*load,-.89),
                           "foot": (.03,-.78,-.62)})
            limbs(p,side,{"arm": (.23+spread,.04,-.97+1.6*spread),
                           "forearm": (.15+spread,-.18,-.91+1.8*spread),
                           "hand": (.09+spread,-.22,-.97+1.9*spread)})
        return p

    jump = clip("Jump", [(0,standing()),(10,jump_pose(.70,.13)),
                        (17,jump_pose(.08,.72),.34),(22,jump_pose(.34,.92),.48),
                        (30,jump_pose(.40,.51),.21),(36,jump_pose(.84,.21)),
                        (48,standing())])
    happy = clip("Happy", [(0,standing()),(8,jump_pose(.33,.25)),
                           (17,jump_pose(.08,1.03),.17),(25,jump_pose(.55,.42)),
                           (34,jump_pose(.12,.93),.14),(46,standing()),(62,standing())])

    def spread(t):
        p = expression(anim,(-6*t,0,0),(-13*t,0,0))
        for side in ("L","R"):
            limbs(p,side,{"arm":(.32+.66*t,-.18,-.91+.87*t),
                          "forearm":(.28+.55*t,-.22,-.91+1.23*t),
                          "hand":(.27+.47*t,-.19,-.93+1.41*t)})
        return p

    surprise = clip("Surprised", [(0,standing()),(7,spread(.90),.09),
                                 (14,spread(1),.18),(23,spread(.66)),
                                 (37,spread(.19)),(48,standing())])

    def sit(t):
        p = expression(anim,(11,0,0),(-9,t*4,0))
        for side in ("L","R"):
            limbs(p,side,{"leg":(.71,-.78,-.49), "shin":(.26,.08,-.95), "foot":(.13,-.86,-.51)})
            limbs(p,side,{"arm":(.40,-.32,-.94), "forearm":(.23,-.34,-.95), "hand":(.13,-.15,-.96)})
        return p

    crouch = clip("Crouch", [(0,sit(0)), (27,sit(1)), (52,sit(0)), (78,sit(-1)), (104,sit(0))])

    def bashful(t):
        p = expression(anim,(8,0,t*3),(11,t*3,-6))
        for side in ("L","R"):
            limbs(p,side,{"arm":(.24,-.22,-.95),"forearm":(-.59,-.77,-.08),"hand":(-.61,-.77,-.03)})
        return p
    shy = clip("Shy", [(0,bashful(0)), (24,bashful(1)), (52,bashful(-1)), (80,bashful(0))])

    def bow(t):
        p = expression(anim,(29*t,0,0),(7*t,0,0))
        for side in ("L","R"):
            limbs(p,side,DOWN_ARM)
            limbs(p,side,NEUTRAL_LEG)
        return p
    salute = clip("Bow", [(0,standing()),(18,bow(1)),(29,bow(1)),(48,standing()),(66,standing())])

    return [idle, wave, happy, shy, surprise, walk, run, jump, crouch, salute]
