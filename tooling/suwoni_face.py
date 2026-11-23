# SPDX-License-Identifier: MIT
"""Pose the facial surface itself; no floating eyes or second facial mesh."""
from math import exp
from mathutils import Vector


def smooth(low, high, value):
    t = min(1., max(0., (value-low)/(high-low)))
    return t*t*(3-2*t)


KEYS = ("Smile", "Gasp", "Bashful", "Focus", "Blink")
MOUTH_Z = 1.714
# Timings are fractions of the existing full-body action. Each row has one
# principal expression, so concurrent targets never pinch the same vertices.
EXPRESSIONS = {
    "Idle": [(0, {}),(.412, {}),(.455, {"Blink":1}),(.505, {}),(1, {})],
    "Wave": [(0, {"Smile":.56}),(.25, {"Smile":.83}),(.59, {"Smile":.69}),
             (.65, {"Blink":.83}),(.70, {"Smile":.64}),(1, {"Smile":.56})],
    "Happy": [(0, {}),(.25, {"Smile":1}),(.41, {"Smile":.70}),(.55, {"Smile":.98}),(1, {})],
    "Shy": [(0, {"Bashful":.63}),(.30, {"Bashful":.95}),(.60, {"Bashful":.77}),(1, {"Bashful":.63})],
    "Surprised": [(0, {}),(.095, {"Blink":.61}),(.26, {"Gasp":1}),
                  (.44, {"Gasp":.82}),(.70, {"Gasp":.40}),(1, {})],
    "Walk": [(0, {"Smile":.21}),(.43, {"Smile":.21}),(.47, {"Blink":.85}),
             (.51, {"Smile":.21}),(1, {"Smile":.21})],
    "Run": [(0, {"Focus":.63}),(.28, {"Focus":.83}),(.60, {"Focus":.72}),(1, {"Focus":.63})],
    "Jump": [(0, {}),(.20, {"Focus":.60}),(.41, {"Gasp":.66}),
             (.58, {"Smile":.64}),(.76, {"Blink":.64}),(1, {})],
    "Crouch": [(0, {"Focus":.37}),(.25, {"Focus":.50}),(.63, {"Focus":.42}),(1, {"Focus":.37})],
    "Bow": [(0, {}),(.23, {"Bashful":.73}),(.44, {"Bashful":.83}),(.74, {"Smile":.28}),(1, {})],
}


def add_face_keys(body, center, roll):
    inv = roll.inverted()
    basis = body.shape_key_add(name="Basis")
    keys = {name: body.shape_key_add(name=name) for name in KEYS}
    for i, vertex in enumerate(basis.data):
        rest = vertex.co
        q = inv @ (rest-center)
        x,y,z = q.x,q.y,q.z+center.z
        front = 1-smooth(-.48,-.26,y)
        if front < 1e-5:
            continue
        side = -1 if x<0 else 1
        dx = x-side*.553
        ez = z-2.045
        orbit = (front * (1-smooth(.27,.40,abs(dx))) * (1-smooth(.260,.43,abs(ez))) *
                 smooth(.21,.37,abs(x)) * smooth(1.73,1.85,z))
        # Curved central lip is inked into the same atlas. A narrow centre
        # band can open without pulling the whole head or changing topology.
        lip = MOUTH_Z + .031*min((x/.25)**2,1.8)
        mz = z-lip
        support = front * (1-smooth(.22,.43,abs(x)))
        # Differentiate smoothly across neighbouring rows of the voxel mesh.
        # A narrow linear ramp stretched triangles across the printed lip.
        t = mz/.046
        lip_dir = t*exp(.5-.5*t*t)*(1-smooth(.12,.18,abs(mz)))
        lip_band = abs(lip_dir)
        for name in KEYS:
            vx, vy, vz = x,y,q.z
            if name == "Smile":
                vz += orbit*(-.30*ez + .021) + support*(.036*lip_dir+.014*min((x/.24)**2,1)*(1-smooth(.045,.13,abs(mz))))
                vx += .15*x*support*(1-smooth(.031,.14,abs(mz)))
                vy += .013*support*lip_band
            elif name == "Gasp":
                vz += orbit*(.105*ez+.019) + support*.060*lip_dir
                vx -= .39*x*support*(1-smooth(.027,.14,abs(mz)))
                vy += .012*support*lip_band
            elif name == "Bashful":
                vz += orbit*(-(.43 if side<0 else .30)*ez-.031) - support*.028*lip_dir
                vx += .016*support*(1-smooth(.022,.11,abs(mz)))
            elif name == "Focus":
                vz += orbit*(-.39*ez+side*.095*dx-.017) - support*.020*lip_dir
                vx += .022*orbit
            elif name == "Blink":
                # Follow both halves of the eye through closure. In a short
                # blink the lower white must not hang below the pupil slit.
                lid_center = z-2.018
                radius = ((dx/.37)**2+(lid_center/.355)**2)**.5
                lid = front*(1-smooth(.80,1.43,radius))*smooth(1.722,1.815,z)
                # Protect the smile arc where the two eye masks approach the
                # cheek; the 2D mask has no narrow, vertical cut line.
                lid *= 1 - (1-smooth(.195,.40,abs(x)))*(1-smooth(1.79,1.90,z))
                vz += lid*(-.785*lid_center-.027)
                vy -= .013*lid*exp(-((z-2.02)/.16)**2)
            if abs(vx-x)+abs(vy-y)+abs(vz-q.z)>1e-7:
                keys[name].data[i].co = center + roll @ Vector((vx,vy,vz))
    return keys


def track(data, name, action):
    nla = data.nla_tracks.new()
    nla.name = name
    strip = nla.strips.new(action.name, 0, action)
    strip.extrapolation = "NOTHING"
    return nla


def add_expression_tracks(arm, body, body_actions, keys):
    """Same-name NLA strips are exported as one glTF clip per motion."""
    arm.animation_data.action = None
    face = body.data.shape_keys
    data = face.animation_data_create()
    for body_action in body_actions:
        name = body_action.name
        assert name in EXPRESSIONS
        track(arm.animation_data,name,body_action)
        for phase, weights in EXPRESSIONS[name]:
            for key_name, block in keys.items():
                block.value = weights.get(key_name,0.)
                block.keyframe_insert("value", frame=phase*body_action.frame_range[1])
        action = data.action
        action.name = f"{name} · face"
        action.use_fake_user = True
        for fc in action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = "BEZIER"
                k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
        data.action = None
        track(data,name,action)
    for block in keys.values():
        block.value = 0.


def preview_idle(arm, body):
    for data in (arm.animation_data,body.data.shape_keys.animation_data):
        for nla in data.nla_tracks:
            nla.mute = nla.name != "Idle"
