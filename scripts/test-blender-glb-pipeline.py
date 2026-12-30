#!/usr/bin/env python3
"""Offline Blender-to-GLB integration smoke test; keeps all outputs temporary."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    blender = shutil.which('blender')
    if not blender:
        print('BLOCKED: blender is not installed', file=sys.stderr)
        return 2
    root = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix='blender-glb-smoke-') as temp:
        temp = Path(temp)
        source = temp / 'triangle.blend'
        target = temp / 'triangle.glb'
        author = temp / 'author.py'
        author.write_text(
            "import bpy\n"
            "bpy.ops.object.select_all(action='SELECT')\n"
            "bpy.ops.object.delete(use_global=False)\n"
            "mesh=bpy.data.meshes.new('Triangle')\n"
            "mesh.from_pydata([(0,0,0),(1,0,0),(0,1,0)], [], [(0,1,2)])\n"
            "mesh.update()\n"
            "obj=bpy.data.objects.new('Triangle',mesh)\n"
            "bpy.context.collection.objects.link(obj)\n"
            f"bpy.ops.wm.save_as_mainfile(filepath={str(source)!r})\n",
            encoding='utf-8',
        )
        subprocess.run([blender, '-b', '--factory-startup', '--python-exit-code', '1', '--python', str(author)], check=True, capture_output=True, text=True, timeout=90)
        original = source.read_bytes()
        alias = temp / 'source-alias.glb'
        os.link(source, alias)
        for invalid_target in (source, alias):
            invalid = subprocess.run([blender, '-b', str(source), '--python-exit-code', '1', '--python', str(root / 'export_blender_glb.py'), '--', '--output', str(invalid_target)], capture_output=True, text=True, timeout=90)
            if invalid.returncode == 0 or source.read_bytes() != original:
                raise RuntimeError('Exporter must reject invalid output aliases without changing source')
        subprocess.run([blender, '-b', str(source), '--python-exit-code', '1', '--python', str(root / 'export_blender_glb.py'), '--', '--output', str(target)], check=True, capture_output=True, text=True, timeout=90)
        result = subprocess.run([sys.executable, str(root / 'glb-asset-qa.py'), str(target)], check=True, capture_output=True, text=True, timeout=30)
        report = json.loads(result.stdout)
        if report['meshes'] != 1 or report['primitives'] != 1:
            raise RuntimeError('Unexpected Blender GLB geometry')
        node = shutil.which('node')
        if not node:
            raise RuntimeError('Node.js is required for Khronos validation')
        conformance = subprocess.run([node, str(root / 'validate-glb-khronos.cjs'), str(target)], check=True, capture_output=True, text=True, timeout=45)
        validated = json.loads(conformance.stdout)
        if validated['status'] != 'PASS':
            raise RuntimeError('Khronos validation failed')
        print(json.dumps({'result': 'PASS', 'blender_export': True, 'rejects_non_glb_output': True, 'rejects_source_hardlink': True, 'source_preserved': True, 'structural_qa': True, 'khronos_qa': True, 'meshes': report['meshes'], 'primitives': report['primitives']}))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, RuntimeError) as exc:
        print(f'FAIL: {exc}', file=sys.stderr)
        sys.exit(1)
