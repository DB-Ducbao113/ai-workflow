#!/usr/bin/env python3
"""Regression tests for GLB structural gate; no external dependencies."""
import json
import struct
import tempfile
import unittest
from pathlib import Path
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader

loader = SourceFileLoader('glb_asset_qa', str(Path(__file__).with_name('glb-asset-qa.py')))
spec = spec_from_loader(loader.name, loader)
qa = module_from_spec(spec)
loader.exec_module(qa)


def make_glb(path, doc, binary=b''):
    raw = json.dumps(doc).encode()
    raw += b' ' * (-len(raw) % 4)
    chunks = struct.pack('<I4s', len(raw), b'JSON') + raw
    if binary:
        binary += b'\0' * (-len(binary) % 4)
        chunks += struct.pack('<I4s', len(binary), b'BIN\0') + binary
    path.write_bytes(b'glTF' + struct.pack('<II', 2, len(chunks) + 12) + chunks)


class GLBChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'asset.glb'
        self.doc = {
            'asset': {'version': '2.0'},
            'buffers': [{'byteLength': 36}],
            'bufferViews': [{'buffer': 0, 'byteLength': 36}],
            'accessors': [{'bufferView': 0, 'componentType': 5126, 'count': 3, 'type': 'VEC3'}],
            'meshes': [{'primitives': [{'attributes': {'POSITION': 0}}]}],
        }
        self.binary = struct.pack('<9f', 0, 0, 0, 1, 0, 0, 0, 1, 0)

    def check_invalid(self):
        make_glb(self.path, self.doc, self.binary)
        with self.assertRaises(ValueError):
            qa.inspect(self.path)

    def test_valid_triangle(self):
        make_glb(self.path, self.doc, self.binary)
        self.assertEqual(qa.inspect(self.path)['primitives'], 1)

    def test_empty_primitive(self):
        self.doc['meshes'][0]['primitives'] = [{}]
        self.check_invalid()

    def test_missing_position(self):
        self.doc['meshes'][0]['primitives'] = [{'attributes': {'NORMAL': 0}}]
        self.check_invalid()

    def test_bad_accessor_index(self):
        self.doc['meshes'][0]['primitives'][0]['attributes']['POSITION'] = 999
        self.check_invalid()

    def test_truncated_binary(self):
        self.binary = b'\0' * 12
        self.check_invalid()

    def test_bad_skin_joint(self):
        self.doc['nodes'] = [{'mesh': 0, 'skin': 0}]
        self.doc['skins'] = [{'joints': [99]}]
        self.check_invalid()

    def test_bad_animation_sampler(self):
        self.doc['animations'] = [{'samplers': [], 'channels': [{'sampler': 0, 'target': {'node': 0, 'path': 'rotation'}}]}]
        self.check_invalid()


if __name__ == '__main__':
    unittest.main()
