"""Procedurally authored Suwoni ink on the real curved, continuous body mesh."""
import math
import struct
import tempfile
import zlib
from pathlib import Path
import bpy
import numpy as np

from suwoni_face import MOUTH_Z

N = 1536
X0, X1 = -1.39, 1.13
Z0, Z1 = -.07, 2.62
U0, U1 = 16 / N, (N - 32) / N
PALETTE = dict(skin=(83,168,83), jade=(43,148,104), lime=(113,170,74), cream=(226,214,110),
               warm=(227,185,76), iris=(94,76,56), ink=(54,44,37), rim=(176,191,110), white=(240,236,220), highlight=(255,255,252), mouth=(85,70,39), tongue=(169,98,72))

def png_chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

def ink_texture():
    u = (np.arange(N, dtype=np.float32) + .5) / N
    x = (X0 + (u - U0) * (X1-X0) / (U1-U0))[None, :]
    z = (Z1 - (np.arange(N, dtype=np.float32) + .5) * (Z1-Z0) / N)[:, None]
    rgba = np.empty((N, N, 3), dtype=np.float32)
    level = np.clip((z-1.62)/.54,0,1)[...,None]
    body_level = np.clip((z-.23)/1.35,0,1)[...,None]
    low=np.asarray(PALETTE['jade'])+(np.asarray(PALETTE['skin'])-np.asarray(PALETTE['jade']))*body_level*.64
    rgba[:] = low*(1-level)+np.asarray(PALETTE['lime'])*level

    def paint(key, distance, feather=.0033, strength=1.):
        # One to two texels of analytic anti-aliasing preserves clean curves.
        alpha = np.clip(.5 - distance / feather, 0, 1)[..., None]
        alpha *= strength
        rgba[:] = rgba * (1-alpha) + np.asarray(PALETTE[key]) * alpha

    def oval(cx, cz, rx, rz, tilt=0, exp=2):
        a,b = x-cx,z-cz
        c,s = math.cos(tilt),math.sin(tilt)
        return ((np.abs((c*a+s*b)/rx)**exp+np.abs((-s*a+c*b)/rz)**exp)**(1/exp)-1) * min(rx,rz)

    # Head texture uses original local X/Z, after inverse geometric roll.
    # The jaw attaches to the cheek contour but excludes the reverse gutter.
    taper = np.minimum(np.abs(x/.90),1)
    jaw_center = 1.915 - .202 + .027*taper**3
    jd=((np.abs(x/.875)**3 + np.abs((z-jaw_center)/.176)**2.7)**(1/2.7)-1)*.18
    # Broad bean-shaped lower jaw: warm sides, soft lemon center.
    paint('cream',jd,.014)
    # A warm blush lives inside the jaw, rather than a second hard-edged disc.
    for side in (-1,1):
        shade = np.exp(-((x-.749*side)/.142)**2 - ((z-(jaw_center+.023))/.093)**2)
        inside = np.clip(-jd/.026,0,1)
        paint('warm',jd,.013,strength=(.83*shade*inside)[...,None])
    # A narrow mouth mark belongs to the same uninterrupted skin atlas.
    # Morphs open this lens rather than swapping textures or adding a plate.
    mx = x/.245
    lip_z = MOUTH_Z + .031*np.minimum((x/.25)**2,1.8)
    mouth = (np.sqrt(mx*mx + ((z-lip_z)/.024)**2)-1)*.022
    paint('mouth',mouth,.006)
    tongue = ((x/.103)**2+((z-(lip_z-.012))/.0075)**2-1)*.008
    paint('tongue',np.maximum(tongue,mouth+.002),.003)
    for side in (-1,1):
        # Real brow protrusion persists from the side; these masks only color it.
        tilt=math.radians(-8)
        cx=.553*side
        paint('rim',oval(cx,2.035,.312,.286,tilt,2.08),.026)
        paint('white',oval(cx,2.035,.292,.273,tilt,2.08),.024)
        px=cx+.067; pz=2.043
        paint('iris',oval(px,pz,.158,.194,tilt,2.02),.011)
        paint('ink',oval(px+.015,pz+.013,.112,.156,tilt),.015)
        paint('highlight',oval(px-.042,pz+.088,.035,.045,tilt))
        paint('highlight',oval(px+.066,pz-.068,.009,.012,tilt))
        paint('jade',oval(.050*side,1.971,.013,.020,math.radians(-12*side)))
    paint('cream',oval(.012,1.059,.212,.243,math.radians(-24),2.15),.032)
    rgb = np.round(rgba).astype(np.uint8)
    data = zlib.compress(b''.join(b'\0'+row.tobytes() for row in rgb), 8)
    payload = b'\x89PNG\r\n\x1a\n'+png_chunk(b'IHDR',struct.pack('>2I5B',N,N,8,2,0,0,0))+png_chunk(b'IDAT',data)+png_chunk(b'IEND',b'')
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'suwoni-authored-colors.png'
        path.write_bytes(payload)
        image = bpy.data.images.load(str(path))
        image.name = 'Suwoni authored surface colors'
        image.colorspace_settings.name = 'sRGB'
        image.pack()
        image.filepath = '//suwoni-authored-colors.png'
        return image

def apply_surface(obj, mat, head_center, head_roll):
    """Place color on the body mesh itself, with no floating decal geometry."""
    mesh = obj.data
    uv = mesh.uv_layers.new(name='Continuous mascot paint').data
    inv = head_roll.inverted()
    for poly in mesh.polygons:
        mid = poly.center
        pos = inv @ (mid-head_center)
        head = (pos.z > -.46 and abs(pos.x)<.97 and mid.z>1.47)
        front = mid.y < -.13 if head else mid.y < -.045 and mid.z < 1.42
        for i in poly.loop_indices:
            co=mesh.vertices[mesh.loops[i].vertex_index].co
            x,z=co.x,co.z
            if head:
                loc = inv @ (co-head_center)
                x,z=loc.x,head_center.z+loc.z
                if z > 1.805:
                    # Lateral projection expands radially around each painted
                    # eye (never slides a green brow across the eye artwork).
                    sign=math.copysign(1,x)
                    fade=max(0, min(1, (z-1.805)/.105))
                    depth=max(0, min(1, (co.y+.425)/.29))
                    magnify=1+1.38*depth**1.50*fade
                    x=sign*max(.005,.553+(abs(x)-.553)*magnify)
                    z=2.035+(z-2.035)*magnify
                original_z = head_center.z + loc.z
                # Resolve the jaw colour before the polygon-based rear chart
                # begins. Otherwise a still-yellow texel ends at a zigzag row
                # of faces. This warp is continuous in surface coordinates.
                depth = max(0., min(1., (co.y + .38) / .245))
                depth = depth * depth * (3 - 2 * depth)
                influence = max(0., min(1., (1.91 - original_z) / .13))
                influence = influence * influence * (3 - 2 * influence)
                f = depth * influence
                dz = original_z - (1.713 + .027 * min(abs(loc.x) / .90, 1.) ** 3)
                x += loc.x * .46 * f
                underside = max(0., min(1., (1.74 - original_z) / .12))
                if f > 0:
                    # Stop in the empty atlas band, before reaching belly ink.
                    z = max(1.40, z + (min(0., dz) * 1.35 - .22 * underside) * f)
            if not front:
                z = co.z  # Same underlying skin gradient at the neck and shoulder.
            u=U0+(U1-U0)*(x-X0)/(X1-X0) if front else 1-12/N
            v=(z-Z0)/(Z1-Z0)
            uv[i].uv=(max(0,min(1,u)),max(0,min(1,v)))
    nodes=mat.node_tree.nodes
    base=nodes.get('Principled BSDF')
    image=nodes.new('ShaderNodeTexImage')
    image.label='Curved continuous-face paint'
    image.image=ink_texture()
    image.extension='EXTEND'
    mat.node_tree.links.new(image.outputs['Color'],base.inputs['Base Color'])
    base.inputs['Emission Strength'].default_value=0
