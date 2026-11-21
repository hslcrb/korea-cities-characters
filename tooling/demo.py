# SPDX-License-Identifier: MIT
"""Render an original cobalt test object; it does not depict any mascot."""
import argparse
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import area, camera, configure


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="build/studio-demo")
    parser.add_argument("--quick", action="store_true", help="256px at 6 samples")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    out = Path(args.output).resolve()
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("Studio Background")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.24
    bpy.ops.mesh.primitive_plane_add(size=100, location=(0, 0, 0))
    bpy.ops.mesh.primitive_torus_add(location=(0, 0, 1.17), major_radius=.80, minor_radius=.24)
    sample = bpy.context.object
    sample.name = "Original cobalt calibration ring"
    sample.rotation_euler = (.72, .32, .13)
    material = bpy.data.materials.new("Cobalt enamel")
    material.use_nodes = True
    bsdf = material.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (.020, .090, .52, 1)
    bsdf.inputs["Roughness"].default_value = .28
    bsdf.inputs["Metallic"].default_value = .22
    sample.data.materials.append(material)
    for polygon in sample.data.polygons:
        polygon.use_smooth = True
    focus = (0, 0, 1)
    area("Key", (-3, -5, 6), focus, 630, 4, (1, .88, .76))
    area("Fill", (3, -3, 3), focus, 310, 4, (.75, .85, 1))
    area("Rim", (1, 3, 4), focus, 660, 3, (1, 1, 1))
    configure(scene, 256 if args.quick else 720, 6 if args.quick else 48)
    cams = [(name, camera(name, focus, azimuth, elevation, 3.2))
            for name, azimuth, elevation in [("hero", 28, 13), ("front", 0, 0), ("side", 90, 0), ("back", 180, 0)]]
    scene.camera = cams[0][1]
    scene.render.filepath = "//hero.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "studio-demo.blend"), compress=True)
    for name, cam in cams:
        scene.camera = cam
        scene.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
