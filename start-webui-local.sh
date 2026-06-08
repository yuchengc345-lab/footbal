#!/usr/bin/env bash
set -euo pipefail

cd web

if command -v npm >/dev/null 2>&1; then
  npm run dev
elif [ -f /private/tmp/npm-package/bin/npm-cli.js ]; then
  /Users/woshiyiduoyun/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node /private/tmp/npm-package/bin/npm-cli.js run dev
else
  echo "npm is required to start the Web UI." >&2
  exit 127
fi
