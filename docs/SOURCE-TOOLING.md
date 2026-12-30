# Offline source tooling

The core CI retains its repository, registry, link, README and full unittest
checks, plus the pinned Archify runtime check. The source-tooling-runtime job
also exercises the document converter and Blender-to-GLB tools below. The
existing optional media/browser jobs retain their workflow_dispatch trigger.

## Document conversion

Use a dedicated Python environment and install the pinned engine:

```bash
python3 -m venv /tmp/workflow-document-tools
/tmp/workflow-document-tools/bin/python -m pip install -r tooling/document-conversion/requirements.txt
/tmp/workflow-document-tools/bin/python scripts/convert-to-markdown.py /path/to/documents /path/to/markdown
/tmp/workflow-document-tools/bin/python scripts/test-document-conversion.py
```

Source and output directories must be separate. Existing outputs and symlinked
inputs are skipped. A symlink at the output root or below it cannot redirect
writes into source or another directory. Conversion uses local files, preserves
originals and returns a failure if an attempted conversion fails.

CI executes a real HTML-to-Markdown conversion and verifies source and edited
output preservation. The base engine does not include every format-specific
dependency. Other advertised extensions require the corresponding MarkItDown
extras and real format fixtures before their conversion can be certified.
Published source-safety tests use a deterministic engine stub to test filesystem
boundaries; they do not substitute for the real-engine CI check.

## Blender and GLB

Install Blender and Node.js through your normal package management. Install
the locked Khronos validator locally to this checkout:

```bash
npm ci --prefix tooling/gltf-validator --ignore-scripts
python3 scripts/test-glb-asset-qa.py
python3 scripts/test-blender-glb-pipeline.py
python3 scripts/test-khronos-rigged-glb.py
```

The integration checks author temporary Blender scenes, export real GLB files,
inspect their structure and run Khronos conformance. The animated fixture also
measures multi-bone skin deformation and rejects a truncated negative control.
All fixtures are temporary and require no remote media or model provider.

Export output must use the .glb extension. Structural manifests and optimized
outputs must not alias the source, including symlink and hardlink aliases.
The optimizer invokes the explicitly pinned glTF Transform CLI. Its alias
regressions use a dependency stub to prove rejection before dependency
execution; they are not an actual optimization performance benchmark.

These checks establish offline tool behavior. They do not certify artistic
quality, browser rendering, touch-device performance or remote provider access.
