#!/usr/bin/env python3
"""Non-invasive 3D integration checks. Never print credential values."""
import importlib.util
import json
import os
import shutil
import socket
import subprocess
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1]
    home = Path.home()
    blender = shutil.which('blender')
    result = {
        'blender': {'installed': bool(blender)},
        'node': {'installed': bool(shutil.which('node'))},
        'npm': {'installed': bool(shutil.which('npm'))},
        'uvx': {'installed': bool(shutil.which('uvx'))},
        'tripo': {'credential_present': bool(os.environ.get('TRIPO_API_KEY'))},
        'meshy': {'credential_present': bool(os.environ.get('MESHY_API_KEY'))},
        'gltf_validator': {
            'cli_installed': bool(shutil.which('gltf-validator')),
            'pinned_library_installed': (root / 'tooling/gltf-validator/node_modules/gltf-validator').is_dir(),
            'gate_script_present': (root / 'scripts/validate-glb-khronos.cjs').is_file(),
        },
        'blender_mcp': {'python_module_installed': importlib.util.find_spec('blender_mcp') is not None},
        'local_pipeline': {'export_script': (root / 'scripts/export_blender_glb.py').is_file(), 'qa_script': (root / 'scripts/glb-asset-qa.py').is_file()},
    }
    if blender:
        try:
            process = subprocess.run([blender, '-b', '--factory-startup', '--python-expr', 'import bpy; print("BLENDER_VERSION=" + bpy.app.version_string)'], capture_output=True, text=True, timeout=30)
            result['blender']['version'] = next((line.split('=', 1)[1] for line in process.stdout.splitlines() if line.startswith('BLENDER_VERSION=')), None)
            result['blender']['headless_ok'] = process.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            result['blender']['headless_ok'] = False
    addon_root = home / 'Library/Application Support/Blender'
    addon_paths = sorted(addon_root.glob('*/scripts/addons/blender_mcp.py')) if addon_root.exists() else []
    result['blender_mcp']['addon_files_present'] = bool(addon_paths)
    result['blender_mcp']['addon_versions'] = [p.parts[-4] for p in addon_paths]
    try:
        with socket.create_connection(('127.0.0.1', 9876), timeout=0.4):
            result['blender_mcp']['local_socket_listening'] = True
    except OSError:
        result['blender_mcp']['local_socket_listening'] = False
    # Do not read MCP configuration: it may contain API keys and unrelated accounts.
    result['blender_mcp']['mcp_handshake'] = 'NOT_TESTED'
    result['tripo']['api_reachable'] = 'NOT_TESTED'
    result['meshy']['api_reachable'] = 'NOT_TESTED'
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
