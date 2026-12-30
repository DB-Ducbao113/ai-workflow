#!/usr/bin/env bash
set -euo pipefail
if [[ $# -ne 2 ]]; then
  echo 'Usage: scripts/optimize-glb-web.sh input.glb output.glb' >&2
  exit 2
fi
input="$1"
output="$2"
if [[ ! -f "$input" || "$input" == "$output" ]]; then
  echo 'Input must exist and output must differ from input' >&2
  exit 2
fi
python3 - "$input" "$output" <<'PY'
from pathlib import Path
import sys
source, output = (Path(value).resolve() for value in sys.argv[1:])
if source == output or (output.exists() and output.samefile(source)):
    raise SystemExit('Output must not overwrite the source asset')
PY
if ! command -v npm >/dev/null; then
  echo 'npm is required; install a reviewed, pinned @gltf-transform/cli first' >&2
  exit 2
fi
# Explicitly pinned package. No global installation or unreviewed latest tag.
npm exec --yes --package=@gltf-transform/cli@4.2.1 -- gltf-transform optimize "$input" "$output"
python3 "$(dirname "$0")/glb-asset-qa.py" "$output"
