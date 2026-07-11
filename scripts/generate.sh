#!/usr/bin/env bash
# Regenerate the api/ + models/ from the vendored OpenAPI spec (single source).
# Preserves the hand-written helpers (client.py, webhook.py, __init__ additions).
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf .generated plutopay/api plutopay/models
npx --yes @openapitools/openapi-generator-cli generate \
  -i openapi.yaml -g python -o .generated \
  --additional-properties=packageName=plutopay
cp -r .generated/plutopay/api plutopay/api
cp -r .generated/plutopay/models plutopay/models
rm -rf .generated
echo "Regenerated plutopay/api + plutopay/models from openapi.yaml"
