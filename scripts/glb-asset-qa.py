#!/usr/bin/env python3
"""Offline GLB structural gate and reproducible manifest. Standard library only."""

import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path


def inspect(path):
    data = path.read_bytes()
    if len(data) < 20 or data[:4] != b'glTF':
        raise ValueError('Not a GLB file')
    version, declared = struct.unpack_from('<II', data, 4)
    if version != 2 or declared != len(data):
        raise ValueError('Unsupported GLB version or invalid declared length')
    offset, chunks = 12, []
    while offset < len(data):
        if offset + 8 > len(data):
            raise ValueError('Truncated GLB chunk header')
        size, kind = struct.unpack_from('<I4s', data, offset)
        offset += 8
        if size % 4 or offset + size > len(data):
            raise ValueError('Invalid GLB chunk length')
        chunks.append((kind, data[offset:offset + size]))
        offset += size
    if not chunks or chunks[0][0] != b'JSON':
        raise ValueError('Missing first JSON chunk')
    if len(chunks) > 2 or any(kind != b'BIN\x00' for kind, _ in chunks[1:]):
        raise ValueError('Unexpected GLB chunks')
    if len(chunks) == 2 and len(chunks[1][1]) == 0:
        raise ValueError('Empty binary chunk')
    doc = json.loads(chunks[0][1].decode('utf-8'))
    if not isinstance(doc, dict):
        raise ValueError('glTF JSON root must be an object')
    if doc.get('asset', {}).get('version') != '2.0':
        raise ValueError('Invalid glTF asset version')
    meshes = doc.get('meshes', [])
    primitives = [p for mesh in meshes for p in mesh.get('primitives', [])]
    if not primitives:
        raise ValueError('No mesh primitives: not a 3D asset')
    accessors = doc.get('accessors', [])
    views = doc.get('bufferViews', [])
    buffers = doc.get('buffers', [])
    binary_size = len(chunks[1][1]) if len(chunks) == 2 else 0

    def index(value, items, label):
        if type(value) is not int or not 0 <= value < len(items):
            raise ValueError(f'Invalid {label} index: {value}')
        return items[value]

    for i, buffer in enumerate(buffers):
        size = buffer.get('byteLength')
        if type(size) is not int or size < 0:
            raise ValueError(f'Invalid buffer {i} byteLength')
        if i == 0 and 'uri' not in buffer and size > binary_size:
            raise ValueError('Truncated binary buffer')
        if 'uri' in buffer:
            raise ValueError('External buffer URI is not supported in GLB QA')
        if i > 0:
            raise ValueError('GLB QA expects a single embedded buffer')
    for i, view in enumerate(views):
        buffer = index(view.get('buffer'), buffers, 'buffer')
        start, size = view.get('byteOffset', 0), view.get('byteLength')
        if any(type(n) is not int or n < 0 for n in (start, size)) or start + size > buffer['byteLength']:
            raise ValueError(f'Invalid bufferView {i} bounds')
    component_sizes = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
    components = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT2': 4, 'MAT3': 9, 'MAT4': 16}
    for i, accessor in enumerate(accessors):
        count = accessor.get('count')
        component = accessor.get('componentType')
        shape = accessor.get('type')
        if type(count) is not int or count < 1 or component not in component_sizes or shape not in components:
            raise ValueError(f'Invalid accessor {i} metadata')
        if 'bufferView' not in accessor:
            if 'sparse' not in accessor:
                raise ValueError(f'Accessor {i} has no data')
            continue
        view = index(accessor['bufferView'], views, 'bufferView')
        stride = view.get('byteStride', component_sizes[component] * components[shape])
        offset = accessor.get('byteOffset', 0)
        element_size = component_sizes[component] * components[shape]
        if type(stride) is not int or stride < element_size or type(offset) is not int or offset < 0 or offset + (count - 1) * stride + element_size > view['byteLength']:
            raise ValueError(f'Accessor {i} exceeds bufferView bounds')
    for primitive in primitives:
        attrs = primitive.get('attributes')
        if not isinstance(attrs, dict) or 'POSITION' not in attrs:
            raise ValueError('Mesh primitive missing POSITION attribute')
        position = index(attrs['POSITION'], accessors, 'POSITION accessor')
        if position.get('type') != 'VEC3' or position.get('componentType') != 5126:
            raise ValueError('POSITION must be VEC3 float')
        for name, accessor_id in attrs.items():
            index(accessor_id, accessors, f'{name} accessor')
        if 'indices' in primitive:
            indices = index(primitive['indices'], accessors, 'indices accessor')
            if indices.get('type') != 'SCALAR' or indices.get('componentType') not in (5121, 5123, 5125):
                raise ValueError('Invalid mesh index accessor')
        if 'material' in primitive:
            index(primitive['material'], doc.get('materials', []), 'material')
    for node in doc.get('nodes', []):
        for field, collection in (('mesh', meshes), ('skin', doc.get('skins', [])), ('camera', doc.get('cameras', []))):
            if field in node:
                index(node[field], collection, field)
        for child in node.get('children', []):
            index(child, doc.get('nodes', []), 'child node')
    for skin in doc.get('skins', []):
        if not skin.get('joints'):
            raise ValueError('Skin has no joints')
        for joint in skin['joints']:
            index(joint, doc.get('nodes', []), 'skin joint')
        if 'inverseBindMatrices' in skin:
            index(skin['inverseBindMatrices'], accessors, 'inverse bind matrices')
    for animation in doc.get('animations', []):
        samplers = animation.get('samplers', [])
        if not animation.get('channels'):
            raise ValueError('Animation has no channels')
        for sampler in samplers:
            index(sampler.get('input'), accessors, 'animation input')
            index(sampler.get('output'), accessors, 'animation output')
        for channel in animation['channels']:
            index(channel.get('sampler'), samplers, 'animation sampler')
            target = channel.get('target', {})
            if 'node' in target:
                index(target['node'], doc.get('nodes', []), 'animation target node')
    extensions = sorted(set(doc.get('extensionsUsed', [])))
    required = sorted(set(doc.get('extensionsRequired', [])))
    if not set(required).issubset(extensions):
        raise ValueError('Required extension missing from extensionsUsed')
    decoder_map = {'EXT_meshopt_compression': 'MeshoptDecoder', 'KHR_draco_mesh_compression': 'DRACOLoader', 'KHR_texture_basisu': 'KTX2Loader'}
    return {
        'path': str(path), 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data),
        'meshes': len(meshes), 'primitives': len(primitives), 'nodes': len(doc.get('nodes', [])),
        'materials': len(doc.get('materials', [])), 'textures': len(doc.get('textures', [])),
        'animations': len(doc.get('animations', [])), 'extensions_used': extensions,
        'extensions_required': required,
        'threejs_decoders': sorted(v for k, v in decoder_map.items() if k in extensions),
        'warning': 'Structural check only; run Khronos glTF Validator and browser/mobile visual QA separately',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('glb', type=Path)
    parser.add_argument('--manifest', type=Path)
    parser.add_argument('--max-bytes', type=int)
    args = parser.parse_args()
    try:
        if args.manifest:
            source, manifest = args.glb.resolve(), args.manifest.resolve()
            if manifest == source or (manifest.exists() and manifest.samefile(source)):
                raise ValueError('Manifest must not overwrite the source asset')
        result = inspect(args.glb.resolve())
        if args.max_bytes is not None and result['bytes'] > args.max_bytes:
            raise ValueError(f"Asset exceeds byte budget: {result['bytes']} > {args.max_bytes}")
        rendered = json.dumps(result, indent=2, ensure_ascii=False) + '\n'
        if args.manifest:
            args.manifest.parent.mkdir(parents=True, exist_ok=True)
            args.manifest.write_text(rendered, encoding='utf-8')
        print(rendered, end='')
    except (OSError, ValueError, json.JSONDecodeError, struct.error) as exc:
        print(f'GLB_QA_FAIL: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
