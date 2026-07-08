#!/usr/bin/env bash
set -euo pipefail

python3 -m compileall -q src
python3 -m pytest
docker compose config >/dev/null
git diff --check
