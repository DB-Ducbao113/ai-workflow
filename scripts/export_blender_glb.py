"""Run inside Blender: blender -b asset.blend --python scripts/export_blender_glb.py -- --output out.glb"""

import argparse
import json
import sys
from pathlib import Path

import bpy


def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    parser.add_argument('--selected-only', action='store_true')
    options = parser.parse_args(args)
    if not bpy.data.filepath:
        parser.error('An existing .blend source is required')
    if not any(obj.type == 'MESH' for obj in bpy.context.scene.objects):
        parser.error('Scene contains no mesh objects')
    output = Path(options.output).expanduser().resolve()
    if output.suffix.lower() != '.glb':
        parser.error('output must use the .glb extension')
    source = Path(bpy.data.filepath).resolve()
    if output == source or (output.exists() and output.samefile(source)):
        parser.error('output must not overwrite the Blender source')
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(output), export_format='GLB',
        use_selection=options.selected_only,
        export_apply=False, export_animations=True,
    )
    if not output.is_file() or output.stat().st_size < 20:
        raise RuntimeError('GLB export did not produce a valid-sized file')
    print('BLENDER_EXPORT ' + json.dumps({'source': bpy.data.filepath, 'output': str(output), 'blender': bpy.app.version_string, 'bytes': output.stat().st_size}))


if __name__ == '__main__':
    main()
