#!/usr/bin/env bash
# Regenerate the committed Python bindings from src/pyfmi_rpr/proto/rpr/v2/.
# Usage: tools/generate_bindings.sh (set PYTHON to choose an interpreter).
set -euo pipefail

cd "$(dirname "$0")/.."
PYTHON="${PYTHON:-python3}"

"$PYTHON" -m grpc_tools.protoc \
  --proto_path=src/pyfmi_rpr/proto \
  --python_out=src/pyfmi_rpr/_proto \
  rpr/v2/entity.proto \
  rpr/v2/spatial.proto \
  rpr/v2/platform.proto
