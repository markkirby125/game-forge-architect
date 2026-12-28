#!/usr/bin/env python3
"""Headless Blender 5.1+ GLB/GLTF QA inspector for Game Forge Architect (v2.3).

Run headlessly (no GUI, no MCP, clean factory startup):
    blender --background --factory-startup --python scripts/blender_inspect_glb.py -- \\
        path/to/asset.glb [--max-tris 75000] [--max-tex 2048] [--max-mb 20] [--out report.json] [--strict]

Emits a machine-readable JSON report (via --out for guaranteed stdout-clean JSON, and to stdout) checking:
- Total triangle & mesh counts vs budget
- File size in MB vs optional portal budget
- World bounding box dimensions (meters), min-Z grounding offset, and local/world/negative scales
- Presence of UV layers (required for normal maps / AO)
- Image texture resolutions, missing/zero-size images, and Linear vs sRGB color-space hygiene
"""
import argparse
import json
import re
import sys
from pathlib import Path

LINEAR_NAME_RE = re.compile(
    r"(?:^|[_\-\.\s])(norm|normal|nrm|rough|roughness|metal|metallic|metalness|orm|arm|ao|occl|occlusion|bump|disp|displacement|height)(?:$|[_\-\.\s0-9])",
    re.IGNORECASE,
)


def parse_args() -> argparse.Namespace:
    argv = sys.argv
    if "--" not in argv:
        print(
            json.dumps(
                {
                    "error": "Missing '--' separator before script arguments.",
                    "usage": "blender --background --factory-startup --python scripts/blender_inspect_glb.py -- <file.glb> [--out report.json] [--strict]",
                },
                indent=2,
            )
        )
        sys.exit(2)
    script_args = argv[argv.index("--") + 1 :]
    parser = argparse.ArgumentParser(description="Headless Blender GLB asset QA inspector.")
    parser.add_argument("glb_path", type=Path, help="Path to .glb or .gltf asset")
    parser.add_argument("--max-tris", type=int, default=75000, help="Triangle budget warning threshold")
    parser.add_argument("--max-tex", type=int, default=2048, help="Max texture dimension warning threshold")
    parser.add_argument("--max-mb", type=float, default=0.0, help="Optional file size warning cap in MB (0 = disabled)")
    parser.add_argument("--out", type=Path, default=None, help="Write clean JSON report to this path (avoids Blender stdout noise)")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 if any QA warnings are triggered")
    return parser.parse_args(script_args)


def main() -> None:
    try:
        import bpy
        from mathutils import Vector
    except ImportError as exc:
        print(
            json.dumps(
                {
                    "error": "Run this script inside Blender headless: blender --background --factory-startup --python scripts/blender_inspect_glb.py -- <file.glb>",
                    "details": str(exc),
                },
                indent=2,
            )
        )
        sys.exit(2)

    args = parse_args()
    target = args.glb_path.expanduser().resolve()
    if not target.exists():
        print(json.dumps({"error": f"File not found: {target}"}, indent=2))
        sys.exit(1)

    file_size_mb = round(target.stat().st_size / (1024 * 1024), 3)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(target))

    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    total_tris = 0
    missing_uvs: list[str] = []
    unapplied_scales: list[str] = []
    negative_scales: list[str] = []

    min_v = Vector((float("inf"), float("inf"), float("inf")))
    max_v = Vector((float("-inf"), float("-inf"), float("-inf")))

    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in meshes:
        eval_obj = obj.evaluated_get(depsgraph)
        me = eval_obj.to_mesh()
        me.calc_loop_triangles()
        total_tris += len(me.loop_triangles)
        if len(me.uv_layers) == 0:
            missing_uvs.append(obj.name)

        world_scale = obj.matrix_world.to_scale()
        local_scale = obj.scale
        if any(s < 0.0 for s in (*local_scale, *world_scale)):
            negative_scales.append(obj.name)
        elif any(abs(s - 1.0) > 1e-3 for s in (*local_scale, *world_scale)):
            unapplied_scales.append(
                f"{obj.name} (local={[round(v, 3) for v in local_scale]}, world={[round(v, 3) for v in world_scale]})"
            )

        for corner in obj.bound_box:
            world_pt = obj.matrix_world @ Vector(corner)
            min_v.x = min(min_v.x, world_pt.x)
            min_v.y = min(min_v.y, world_pt.y)
            min_v.z = min(min_v.z, world_pt.z)
            max_v.x = max(max_v.x, world_pt.x)
            max_v.y = max(max_v.y, world_pt.y)
            max_v.z = max(max_v.z, world_pt.z)
        eval_obj.to_mesh_clear()

    dims = (
        [round(max_v.x - min_v.x, 4), round(max_v.y - min_v.y, 4), round(max_v.z - min_v.z, 4)]
        if meshes
        else [0.0, 0.0, 0.0]
    )
    min_z = round(min_v.z, 4) if meshes else 0.0

    textures = []
    oversized_textures: list[str] = []
    zero_size_textures: list[str] = []
    colorspace_suspects: list[str] = []

    for img in bpy.data.images:
        w, h = img.size[0], img.size[1]
        cs = img.colorspace_settings.name
        textures.append({"name": img.name, "width": w, "height": h, "colorspace": cs})
        if w == 0 or h == 0:
            zero_size_textures.append(img.name)
        elif max(w, h) > args.max_tex:
            oversized_textures.append(f"{img.name} ({w}x{h})")
        if LINEAR_NAME_RE.search(img.name) and cs.lower() != "non-color":
            colorspace_suspects.append(f"{img.name} (tagged '{cs}', expected 'Non-Color')")

    warnings: list[str] = []
    if not meshes:
        warnings.append("No MESH objects found in asset.")
    if total_tris > args.max_tris:
        warnings.append(f"Triangle count {total_tris} exceeds budget {args.max_tris}; decimate in Blender before import.")
    if args.max_mb > 0 and file_size_mb > args.max_mb:
        warnings.append(f"File size {file_size_mb} MB exceeds budget {args.max_mb} MB.")
    if missing_uvs:
        warnings.append(f"Missing UV layers on meshes: {missing_uvs}")
    if negative_scales:
        warnings.append(f"Negative/mirrored scale on objects (inverted normals risk): {negative_scales}")
    if unapplied_scales:
        warnings.append(f"Unapplied non-unit local or parent world scale: {unapplied_scales}")
    if zero_size_textures:
        warnings.append(f"Unloaded or zero-size texture images: {zero_size_textures}")
    if oversized_textures:
        warnings.append(f"Textures exceed {args.max_tex}px cap: {oversized_textures}")
    if colorspace_suspects:
        warnings.append(f"Data maps appear tagged non-linear: {colorspace_suspects}")

    report = {
        "file": str(target),
        "file_size_mb": file_size_mb,
        "blender_version": bpy.app.version_string,
        "mesh_objects": len(meshes),
        "total_triangles": total_tris,
        "dimensions_meters_xyz": dims,
        "min_z_meters": min_z,
        "textures": textures,
        "warnings": warnings,
        "passed": len(warnings) == 0,
    }
    rendered = json.dumps(report, indent=2)
    if args.out is not None:
        out_path = args.out.expanduser().resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)

    if args.strict and not report["passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
