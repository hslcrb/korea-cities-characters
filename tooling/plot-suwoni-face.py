# SPDX-License-Identifier: MIT
"""Draw the actual glTF facial weight curves; no Blender or browser required."""
import html
import json
import struct
import sys
from pathlib import Path

glb, output = map(Path, sys.argv[1:])
raw = glb.read_bytes()
magic, version, size, n_json, tag = struct.unpack_from("<5I", raw)
assert (magic, version, size, tag) == (0x46546c67, 2, len(raw), 0x4e4f534a)
data = json.loads(raw[20:20+n_json])
assert raw[24+n_json:28+n_json] == b'BIN\0'
bin_chunk = memoryview(raw)[28+n_json:]
names = data["meshes"][0]["extras"]["targetNames"]
colors = dict(Smile="#176949",Gasp="#bd443b",Bashful="#744c9c",Focus="#196bb0",Blink="#936012")


def floats(i):
    accessor = data["accessors"][i]
    assert accessor["type"] == "SCALAR" and accessor["componentType"] == 5126 and "sparse" not in accessor
    view = data["bufferViews"][accessor["bufferView"]]
    assert view.get("byteStride",4) == 4
    return struct.unpack_from("<"+"f"*accessor["count"], bin_chunk,
                              view.get("byteOffset",0)+accessor.get("byteOffset",0))


out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 460" role="img" aria-labelledby="title desc">',
       '<title id="title">Suwoni: actual GLB facial weights</title><desc id="desc">Sampled face animation curves for Idle, Happy, and Surprised. X is the animation time in seconds; Y is morph weight from zero to one.</desc>',
       '<rect width="840" height="460" rx="14" fill="#f4f6f1"/>',
       '<g font-family="system-ui,sans-serif" fill="#23342c">',
       '<text x="25" y="35" font-size="23" font-weight="700">SUWONI · FACE TIMELINES</text>',
       '<text x="25" y="55" font-size="13">Sampled from the exported GLB, not hand-drawn curves</text>']
for i,name in enumerate(names):
    x = 28+i*156
    out.append(f'<path d="M{x} 77h22" stroke="{colors[name]}" stroke-width="3"/><text x="{x+29}" y="82" font-size="13">{html.escape(name)}</text>')
for row,clip in enumerate(("Idle","Happy","Surprised")):
    y=101+row*112
    anim=next(a for a in data["animations"] if a["name"]==clip)
    c=next(c for c in anim["channels"] if c["target"]["path"]=="weights")
    sampler=anim["samplers"][c["sampler"]]
    assert sampler.get("interpolation","LINEAR") in ("LINEAR","STEP")
    times=floats(sampler["input"]); values=floats(sampler["output"])
    assert len(values)==len(times)*len(names) and times[-1]>times[0]
    x0,x1=128,800
    out += [f'<rect x="23" y="{y}" width="795" height="101" rx="8" fill="white"/>',
            f'<text x="37" y="{y+43}" font-size="14" font-weight="700">{clip}</text>']
    for level in (0,0.5,1):
        yy=y+70-53*level
        out += [f'<path d="M{x0} {yy}H{x1}" stroke="#d4ddd2"/>',
                f'<text x="104" y="{yy+4}" font-size="10">{level:g}</text>']
    for tick in range(5):
        x=x0+(x1-x0)*tick/4
        out.append(f'<text x="{x}" y="{y+87}" font-size="10" text-anchor="middle">{(times[-1]-times[0])*tick/4:.2f}s</text>')
    for j,name in enumerate(names):
        w=values[j::len(names)]
        if max(w)<.02:
            continue
        xy=" ".join(f"{x0+(x1-x0)*(t-times[0])/(times[-1]-times[0]):.2f},{y+70-53*v:.2f}" for t,v in zip(times,w))
        out.append(f'<polyline points="{xy}" fill="none" stroke="{colors[name]}" stroke-width="2.7" stroke-linejoin="round"/>')
out.append("</g></svg>")
output.write_text("\n".join(out)+"\n",encoding="utf-8")
