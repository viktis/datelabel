#!/bin/sh
# SPDX-License-Identifier: CC-BY-NC-SA-4.0
set -eu
cd "$(dirname "$0")/.."
docker compose --env-file .env.example -f compose.public.yaml config -q
sed -n '/^<script>$/,/^<\/script>/p' index.html | sed '1d;$d' | node --check
docker build -t datelabel:smoke .
docker run --rm --network none -v "$PWD/tests/smoke.py:/app/smoke.py:ro" datelabel:smoke python smoke.py
