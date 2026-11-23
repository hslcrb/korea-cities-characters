"""Procedurally authored Suwoni ink on the real curved, continuous body mesh."""
import math
import struct
import tempfile
import zlib
from pathlib import Path
import bpy
import numpy as np

N = 1536
X0, X1 = -1.16, 1.16
Z0, Z1 = -0.09, 2.51
U0, U1 = 16 / N, (N - 32) / N
PALETTE = dict(skin=(139,199,132), deep=(117,168,107), cream=(242,235,165),
               ink=(79,77,77), blush=(247,199,176), coral=(230,148,118), white=(255,252,244))

def png_chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

def ink_texture():
    u = (np.arange(N, dtype=np.float32) + .5) / N
    x = (X0 + (u - U0) * (X1-X0) / (U1-U0))[None, :]
    z = (Z1 - (np.arange(N, dtype=np.float32) + .5) * (Z1-Z0) / N)[:, None]
    rgba = np.empty((N, N, 3), dtype=np.float32)
    rgba[:] = PALETTE['skin']

    def paint(key, distance):
        # One to two texels of analytic anti-aliasing preserves clean curves.
        alpha = np.clip(.5 - distance / .0033, 0, 1)[..., None]
        rgba[:] = rgba * (1-alpha) + np.asarray(PALETTE[key]) * alpha

    def oval(cx, cz, rx, rz, tilt=0, exp=2):
        a,b = x-cx,z-cz
        c,s = math.cos(tilt),math.sin(tilt)
        return ((np.abs((c*a+s*b)/rx)**exp+np.abs((-s*a+c*b)/rz)**exp)**(1/exp)-1) * min(rx,rz)

    def jaw(rx, rz, cz):
        t = np.minimum(np.abs(x/rx),1)
        return np.maximum(oval(0,cz,rx,rz,exp=2.9),z-cz-.132-.086*t*t)

    paint('deep', jaw(.746,.242,1.573))
    paint('cream', jaw(.733,.232,1.580))
    t = np.minimum(np.abs(x/.479),1)
    ms = z-1.649
    smile = np.maximum(np.maximum(ms-(.064+.046*t*t),(-.118*np.sqrt(1-t*t)+.103*t*t)-ms),np.abs(x)-.479)
    paint('ink', smile)
    paint('coral',np.maximum(oval(0,1.579,.208,.070), smile))

    for side in (-1,1):
        tilt = math.radians(-9*side)
        paint('deep',oval(.466*side,2.002,.284,.300,tilt,2.20))
        paint('white',oval(.466*side,2.006,.272,.286,tilt,2.20))
        paint('ink',oval(.459*side,2.008,.217,.241,tilt,2.15))
        paint('white',oval(.459*side-.061,2.106,.043,.049,math.radians(-19)))
        paint('blush',oval(.609*side,1.678,.094,.082,math.radians(12*side)))
        paint('ink',oval(.063*side,1.802,.011,.017,math.radians(-12*side)))
    paint('cream',oval(0,.857,.228,.255,exp=2.22))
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

def apply_surface(obj, mat):
    """Place color on the body mesh itself, with no floating decal geometry."""
    mesh = obj.data
    uv = mesh.uv_layers.new(name='Continuous mascot paint').data
    for poly in mesh.polygons:
        # Both charts share the same green at the seam. The outer gutter is
        # reserved for the reverse side; no front markings can mirror onto it.
        front = poly.center.y < 0
        for i in poly.loop_indices:
            co=mesh.vertices[mesh.loops[i].vertex_index].co
            u=U0+(U1-U0)*(co.x-X0)/(X1-X0) if front else 1-12/N
            v=(co.z-Z0)/(Z1-Z0)
            uv[i].uv=(max(0,min(1,u)),max(0,min(1,v)))
    nodes=mat.node_tree.nodes
    base=nodes.get('Principled BSDF')
    image=nodes.new('ShaderNodeTexImage')
    image.label='Curved continuous-face paint'
    image.image=ink_texture()
    image.extension='EXTEND'
    mat.node_tree.links.new(image.outputs['Color'],base.inputs['Base Color'])
    base.inputs['Emission Strength'].default_value=0
